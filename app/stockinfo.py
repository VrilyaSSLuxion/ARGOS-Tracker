"""Aktien-Infos zu einem Treffer: Firma, Ticker, ISIN, WKN, Börsen, Links zum Nachlesen."""
import json
import re
import ssl
import urllib.parse
import urllib.request

TIMEOUT = 15
_UA = {"User-Agent": "Mozilla/5.0 (Fruehwarnsystem; private Nutzung)", "Accept-Encoding": "identity"}
_cache = {}

BROKER_HINT = ("Handelbar meist über Neobroker und Banken, z. B. Trade Republic, Scalable Capital, "
               "comdirect, ING, Consorsbank, flatex/finanzen.net zero – dort nach ISIN oder WKN suchen. "
               "(Bison handelt nur Kryptowährungen, keine Aktien.)")


def _get(url):
    req = urllib.request.Request(url, headers=_UA)
    with urllib.request.urlopen(req, timeout=TIMEOUT, context=ssl.create_default_context()) as r:
        return r.read().decode("utf-8", "replace")


def company_from_title(title):
    """'EQS-Adhoc: Singulus Technologies AG: Großauftrag …' -> 'Singulus Technologies AG'"""
    m = re.match(r"^\s*(?:EQS|PTA|DGAP|IRW|PTA-Adhoc|EQS-Adhoc|DGAP-Adhoc)[\w\-]*:\s*([^:]{3,80}):", title or "")
    return m.group(1).strip() if m else ""


def yahoo_lookup(query):
    """Sucht Börsenkürzel über die öffentliche Yahoo-Finance-Suche (inoffiziell, kann ausfallen)."""
    if not query:
        return {}
    if query in _cache:
        return _cache[query]
    info = {}
    try:
        url = ("https://query2.finance.yahoo.com/v1/finance/search?"
               + urllib.parse.urlencode({"q": query, "quotesCount": 6, "newsCount": 0}))
        quotes = [q for q in json.loads(_get(url)).get("quotes", []) if q.get("quoteType") == "EQUITY"]
        # deutsche Börse (Xetra) bevorzugen, sonst erstes Ergebnis
        pick = next((q for q in quotes if q.get("exchDisp") == "XETRA"), None) or (quotes[0] if quotes else None)
        if pick:
            info = {"ticker": pick.get("symbol", ""), "exchange": pick.get("exchDisp", ""),
                    "name": pick.get("longname") or pick.get("shortname", "")}
            others = sorted({q.get("exchDisp", "") for q in quotes if q.get("exchDisp")})
            if others:
                info["exchanges"] = others
    except Exception:  # noqa: BLE001
        info = {}
    _cache[query] = info
    return info


def fetch_wkn(article_url):
    try:
        html = _get(article_url)
    except Exception:  # noqa: BLE001
        return "", ""
    wkn = re.search(r"WKN:?\s*([A-Z0-9]{6})\b", html)
    isin = re.search(r"ISIN:?\s*([A-Z]{2}[A-Z0-9]{9}\d)\b", html)
    return (wkn.group(1) if wkn else ""), (isin.group(1) if isin else "")


def enrich(item, src):
    """Gibt ein dict mit Aktien-Infos und Links zurück (best effort, nie Fehler)."""
    title = item.get("title", "")
    company = item.get("company") or company_from_title(title) or src.get("company", "")
    isin = item.get("isin", "")
    ticker = item.get("ticker") or src.get("ticker", "")
    wkn = ""
    if "finanznachrichten.de" in (item.get("link") or ""):
        wkn, isin2 = fetch_wkn(item["link"])
        isin = isin or isin2
    look = yahoo_lookup(isin or company or ticker) if (isin or company or ticker) else {}
    if not look and company and isin:
        look = yahoo_lookup(company)
    company = company or look.get("name", "")
    yticker = look.get("ticker", "")
    info = {"company": company, "isin": isin, "wkn": wkn,
            "ticker": ticker or yticker, "yahoo_ticker": yticker,
            "exchange": look.get("exchange", ""), "exchanges": look.get("exchanges", [])}

    links = []
    if item.get("link"):
        links.append(["Originalmeldung lesen", item["link"]])
    key = isin or company or ticker
    if isin:
        links.append(["Kurs & Handelsplätze (Börse Frankfurt)", f"https://www.boerse-frankfurt.de/aktie/{isin}"])
    if key:
        q = urllib.parse.quote_plus(key)
        links.append(["onvista", f"https://www.onvista.de/suche/?searchValue={q}"])
        links.append(["finanzen.net", f"https://www.finanzen.net/suchergebnis.asp?_search={q}"])
    if yticker:
        links.append(["Yahoo Finance", f"https://finance.yahoo.com/quote/{urllib.parse.quote(yticker)}"])
    if company:
        links.append(["Weitere Nachrichten", "https://news.google.com/search?"
                      + urllib.parse.urlencode({"q": company, "hl": "de", "gl": "DE", "ceid": "DE:de"})])
    info["links"] = links

    if isin.startswith("DE") or info["exchange"] == "XETRA":
        info["venues"] = "Xetra, Tradegate, Börse Frankfurt, Lang & Schwarz (u. a.)"
    elif isin.startswith("US") or (ticker and "." not in ticker):
        info["venues"] = "NASDAQ/NYSE; in Deutschland meist auch über Tradegate, Lang & Schwarz, gettex, Frankfurt"
    else:
        info["venues"] = ", ".join(info["exchanges"]) if info["exchanges"] else ""
    info["brokers"] = BROKER_HINT if (isin or ticker or company) else ""
    return info
