"""Quellen: holt öffentliche Meldungen und gibt sie als einheitliche Liste zurück.

Jede Funktion liefert eine Liste von dicts:
    {"key": eindeutige ID, "title": Text, "link": URL, "published": Datum/Zeit-Text}
"""
import datetime as _dt
import html
import json
import re
import ssl
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

TIMEOUT = 25
_SSL = ssl.create_default_context()

ADHOC_FEED_DE = "https://www.finanznachrichten.de/rss-aktien-adhoc"
PRESS_FEED_US = "https://www.prnewswire.com/rss/news-releases-list.rss"


def _get(url, headers=None):
    h = {"User-Agent": "Mozilla/5.0 (Fruehwarnsystem; private Nutzung)", "Accept-Encoding": "identity"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=TIMEOUT, context=_SSL) as r:
        return r.read()


def _sec_headers(settings):
    contact = (settings.get("sec_contact") or "").strip() or "kontakt@example.com"
    # Die SEC verlangt einen User-Agent mit Kontaktangabe (Fair-Access-Regeln).
    return {"User-Agent": f"Fruehwarnsystem-Privat {contact}"}


def _strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", " ", s or "")).strip()


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def parse_feed(data):
    """Liest RSS 2.0 oder Atom."""
    root = ET.fromstring(data)
    items = []
    for el in root.iter():
        name = _local(el.tag)
        if name not in ("item", "entry"):
            continue
        d = {}
        for c in el:
            n = _local(c.tag)
            if n == "link":
                d["link"] = c.attrib.get("href") or (c.text or "").strip()
            elif n in ("title", "guid", "id", "pubDate", "published", "updated", "description", "summary", "isin"):
                d[n] = (c.text or "").strip()
        title = _strip_tags(d.get("title", ""))
        link = d.get("link", "")
        key = d.get("guid") or d.get("id") or link or title
        published = d.get("pubDate") or d.get("published") or d.get("updated") or ""
        summary = _strip_tags(d.get("description") or d.get("summary") or "")[:400]
        if title or link:
            items.append({"key": key, "title": title, "link": link, "published": published, "summary": summary,
                          "isin": d.get("isin", "")})
    return items


# ---------------------------------------------------------------- Quelltypen

def fetch_rss(src, settings):
    return parse_feed(_get(src["url"]))


def google_news_url(query):
    q = urllib.parse.quote_plus(query)
    return f"https://news.google.com/rss/search?q={q}&hl=de&gl=DE&ceid=DE:de"


def fetch_google_news(src, settings):
    return parse_feed(_get(google_news_url(src["query"])))


def fetch_adhoc_de(src, settings):
    return parse_feed(_get(ADHOC_FEED_DE))


def fetch_press_us(src, settings):
    return parse_feed(_get(PRESS_FEED_US))


def fetch_sec_company(src, settings):
    cik = re.sub(r"\D", "", src["cik"]).zfill(10)
    url = (f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}"
           f"&type=&dateb=&owner=include&count=40&output=atom")
    root = ET.fromstring(_get(url, _sec_headers(settings)))
    company = ""
    for el in root.iter():
        if _local(el.tag) == "conformed-name":
            company = (el.text or "").strip()
            break
    items = []
    for entry in root.iter():
        if _local(entry.tag) != "entry":
            continue
        f = {}
        for c in entry.iter():
            f[_local(c.tag)] = (c.text or "").strip() if c.text else c.attrib.get("href", "")
        form = f.get("filing-type", "")
        name = f.get("form-name", "")
        items.append({
            "key": f.get("accession-number") or f.get("id"),
            "title": f"{form} – {name}".strip(" –"),
            "link": f.get("filing-href", ""),
            "published": f.get("filing-date", ""),
            "summary": "",
            "company": company,
        })
    return items


def fetch_sec_fulltext(src, settings):
    """US-Pflichtmeldungen (aller Firmen), in denen ein Begriff vorkommt – z. B. "SpaceX"."""
    end = _dt.date.today()
    days = max(1, int(float(settings.get("max_age_days") or 14)))
    start = end - _dt.timedelta(days=days)
    params = {"q": src["query"], "dateRange": "custom",
              "startdt": start.isoformat(), "enddt": end.isoformat()}
    if src.get("forms"):
        params["forms"] = src["forms"]
    url = "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(params)
    data = json.loads(_get(url, _sec_headers(settings)))
    items = []
    for h in data.get("hits", {}).get("hits", []):
        s = h.get("_source", {})
        adsh = s.get("adsh", "")
        fname = h.get("_id", "").split(":", 1)[-1]
        cik = (s.get("ciks") or ["0"])[0].lstrip("0")
        disp = (s.get("display_names") or ["?"])[0]
        firm = re.sub(r"\s*\(CIK.*$", "", disp)
        tick = re.search(r"\(([A-Z.\-]{1,6})(?:,[^)]*)?\)\s*\(CIK", disp)
        firm = re.sub(r"\s*\([A-Z.,\s\-]+\)\s*$", "", firm).strip()
        items.append({
            "key": h.get("_id"),
            "title": f"{s.get('form', '')} von {firm} erwähnt {src['query']}",
            "link": f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}/{fname}",
            "published": s.get("file_date", ""),
            "summary": s.get("file_description") or "",
            "company": firm,
            "ticker": tick.group(1) if tick else "",
        })
    return items


def fetch_webpage(src, settings):
    """Beobachtet eine normale Webseite (z. B. Presse-/IR-Seite): jeder neue Link = neue Meldung."""
    from html.parser import HTMLParser

    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.links, self._href, self._text = [], None, []

        def handle_starttag(self, tag, attrs):
            if tag == "a":
                self._href = dict(attrs).get("href")
                self._text = []

        def handle_data(self, data):
            if self._href is not None:
                self._text.append(data)

        def handle_endtag(self, tag):
            if tag == "a" and self._href:
                self.links.append((self._href, " ".join("".join(self._text).split())))
                self._href = None

    p = P()
    p.feed(_get(src["url"]).decode("utf-8", "replace"))
    seen, items = set(), []
    for href, text in p.links:
        if len(text) < 20 or href.startswith(("#", "mailto:", "javascript:")):
            continue
        full = urllib.parse.urljoin(src["url"], href)
        if full in seen:
            continue
        seen.add(full)
        items.append({"key": full, "title": text[:200], "link": full, "published": "", "summary": ""})
    return items


def fetch_x_user(src, settings):
    token = (settings.get("x_bearer_token") or "").strip()
    if not token:
        raise RuntimeError("Kein X-API-Schlüssel eingetragen (Einstellungen). Quelle ist kostenpflichtig.")
    h = {"Authorization": f"Bearer {token}"}
    user = src["username"].lstrip("@")
    u = json.loads(_get(f"https://api.x.com/2/users/by/username/{user}", h))
    uid = u["data"]["id"]
    t = json.loads(_get(f"https://api.x.com/2/users/{uid}/tweets?max_results=10&tweet.fields=created_at", h))
    return [{"key": tw["id"], "title": tw["text"][:280],
             "link": f"https://x.com/{user}/status/{tw['id']}",
             "published": tw.get("created_at", ""), "summary": ""} for tw in t.get("data", [])]


FETCHERS = {
    "google_news": fetch_google_news,
    "adhoc_de": fetch_adhoc_de,
    "press_us": fetch_press_us,
    "rss": fetch_rss,
    "sec_company": fetch_sec_company,
    "sec_fulltext": fetch_sec_fulltext,
    "webpage": fetch_webpage,
    "x_user": fetch_x_user,
}

# Quelltypen, bei denen nur Meldungen mit einem Stichwort der Watchlist-Person zählen
KEYWORD_FILTERED = {"adhoc_de", "press_us"}


def fetch(src, settings):
    return FETCHERS[src["type"]](src, settings)
