"""Benachrichtigungen: Telegram, E-Mail, ntfy (Handy-Push) – jeweils mit anklickbaren Links."""
import html
import json
import smtplib
import ssl
import urllib.parse
import urllib.request
from email.message import EmailMessage

TIMEOUT = 20
MAX_SINGLE = 8  # so viele Treffer werden einzeln gemeldet, der Rest gesammelt
DISCLAIMER = "Automatisch erzeugt aus öffentlichen Quellen – keine Anlageberatung."


def _post(url, data, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST")
    with urllib.request.urlopen(req, timeout=TIMEOUT, context=ssl.create_default_context()) as r:
        return r.read()


# ------------------------------------------------------------------ Textbausteine

def _stock_line(info):
    parts = []
    if info.get("company"):
        parts.append(info["company"])
    if info.get("ticker"):
        parts.append(f"Ticker {info['ticker']}" + (f" ({info['exchange']})" if info.get("exchange") else ""))
    if info.get("isin"):
        parts.append(f"ISIN {info['isin']}")
    if info.get("wkn"):
        parts.append(f"WKN {info['wkn']}")
    return " · ".join(parts)


def plain_hit(h):
    info = h.get("info") or {}
    lines = [f"🚨 [{h['entity']}] {h['title']}"]
    if _stock_line(info):
        lines.append(f"Aktie: {_stock_line(info)}")
    if info.get("venues"):
        lines.append(f"Börsen: {info['venues']}")
    lines.append(f"Quelle: {h['source']}" + (f" · Stichwort: {h['matched']}" if h.get("matched") else ""))
    if h.get("published"):
        lines.append(f"Veröffentlicht: {h['published']}")
    for label, url in info.get("links") or ([["Originalmeldung", h["link"]]] if h.get("link") else []):
        lines.append(f"{label}: {url}")
    return "\n".join(lines)


def html_hit(h):
    e = html.escape
    info = h.get("info") or {}
    out = [f"🚨 <b>Neuer Hinweis – {e(h['entity'])}</b>", f"<b>{e(h['title'])}</b>", ""]
    if _stock_line(info):
        out.append(f"📈 <b>Aktie:</b> {e(_stock_line(info))}")
    if info.get("venues"):
        out.append(f"🏛 <b>Börsen:</b> {e(info['venues'])}")
    out.append(f"🔎 <b>Quelle:</b> {e(h['source'])}" + (f" · Stichwort <b>{e(h['matched'])}</b>" if h.get("matched") else ""))
    if h.get("published"):
        out.append(f"🕒 {e(h['published'])}")
    links = info.get("links") or ([["Originalmeldung lesen", h["link"]]] if h.get("link") else [])
    if links:
        out.append("")
        out.append("🔗 " + " | ".join(f'<a href="{e(u, quote=True)}">{e(lbl)}</a>' for lbl, u in links))
    if info.get("brokers"):
        out.append(f"\n🛒 <i>{e(info['brokers'])}</i>")
    out.append(f"\n<i>{e(DISCLAIMER)}</i>")
    return "\n".join(out)


# ------------------------------------------------------------------ Kanäle

def send_telegram(settings, title, text, html_text=None):
    token = settings.get("telegram_token", "").strip()
    chat = settings.get("telegram_chat_id", "").strip()
    if not token or not chat:
        raise RuntimeError("Telegram: Bot-Token oder Chat-ID fehlt.")
    params = {"chat_id": chat, "disable_web_page_preview": "true"}
    if html_text:
        params.update(text=html_text[:4000], parse_mode="HTML")
    else:
        params["text"] = f"{title}\n\n{text}"[:4000]
    if settings.get("telegram_silent"):
        params["disable_notification"] = "true"
    _post(f"https://api.telegram.org/bot{token}/sendMessage", urllib.parse.urlencode(params).encode())


def telegram_find_chat_id(token):
    """Liest die letzte Nachricht an den Bot und gibt die Chat-ID zurück."""
    with urllib.request.urlopen(f"https://api.telegram.org/bot{token.strip()}/getUpdates", timeout=TIMEOUT) as r:
        data = json.loads(r.read())
    for upd in reversed(data.get("result", [])):
        msg = upd.get("message") or upd.get("channel_post") or {}
        chat = msg.get("chat", {})
        if "id" in chat:
            return str(chat["id"])
    raise RuntimeError("Keine Nachricht gefunden. Bitte zuerst in Telegram dem Bot eine Nachricht schreiben (z. B. 'Hallo').")


def send_email(settings, title, text, html_text=None):
    host = settings.get("smtp_host", "").strip()
    port = int(settings.get("smtp_port") or 587)
    user = settings.get("smtp_user", "").strip()
    pw = settings.get("smtp_password", "")
    to = settings.get("email_to", "").strip() or user
    if not host or not user or not to:
        raise RuntimeError("E-Mail: Server, Benutzer oder Empfänger fehlt.")
    m = EmailMessage()
    m["Subject"] = title
    m["From"] = user
    m["To"] = to
    m.set_content(text)
    if html_text:
        body = html_text.replace("\n", "<br>")
        m.add_alternative(
            f'<div style="font-family:Segoe UI,Arial,sans-serif;font-size:15px;line-height:1.5;color:#1b1b1f">{body}</div>',
            subtype="html")
    ctx = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=TIMEOUT, context=ctx) as s:
            s.login(user, pw)
            s.send_message(m)
    else:
        with smtplib.SMTP(host, port, timeout=TIMEOUT) as s:
            s.starttls(context=ctx)
            s.login(user, pw)
            s.send_message(m)


def send_ntfy(settings, title, text, links=None):
    topic = settings.get("ntfy_topic", "").strip()
    if not topic:
        raise RuntimeError("ntfy: Kein Thema (Topic) eingetragen.")
    server = (settings.get("ntfy_server") or "https://ntfy.sh").rstrip("/")
    headers = {"Title": _hdr(title),
               "Priority": str(settings.get("ntfy_priority") or 4), "Tags": "rotating_light"}
    if links:
        headers["Click"] = links[0][1]  # Tippen auf die Nachricht öffnet die Originalmeldung
        acts = [f"view, {_ascii(lbl.split('(')[0]).replace(',', ' ').strip()}, {url}" for lbl, url in links[:3]]
        headers["Actions"] = "; ".join(acts)
    _post(f"{server}/{urllib.parse.quote(topic)}", text[:3500].encode("utf-8"), headers)


def _ascii(t):
    for x, y in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue"), ("ß", "ss"), ("–", "-")):
        t = t.replace(x, y)
    return t.encode("ascii", "replace").decode()


def _hdr(t):
    """HTTP-Header dürfen nur ASCII enthalten – Umlaute nach RFC 2047 kodieren (ntfy versteht das)."""
    import base64
    if t.isascii():
        return t
    return "=?UTF-8?B?" + base64.b64encode(t.encode("utf-8")).decode() + "?="


CHANNELS = ("telegram", "email", "ntfy")


def send_test(settings, channel):
    demo = {"entity": "Test", "title": "Testmeldung – so sieht ein Alarm aus",
            "source": "Frühwarnsystem", "matched": "SpaceX", "published": "",
            "link": "https://www.finanznachrichten.de/rss-aktien-adhoc",
            "info": {"company": "Beispiel AG", "ticker": "SNG.DE", "exchange": "XETRA", "isin": "DE000A1681X5",
                     "wkn": "A1681X", "venues": "Xetra, Tradegate, Börse Frankfurt",
                     "links": [["Originalmeldung lesen", "https://www.finanznachrichten.de/rss-aktien-adhoc"],
                               ["Börse Frankfurt", "https://www.boerse-frankfurt.de/aktie/DE000A1681X5"]],
                     "brokers": "Nur ein Test."}}
    send_hits(settings, "Frühwarnsystem: Test", [demo], only=channel, raise_errors=True)


def send_hits(settings, app_name, hits, only=None, raise_errors=False):
    """Meldet Treffer an alle eingeschalteten Kanäle. Gibt {kanal: 'ok' | Fehlertext} zurück."""
    result = {}
    for ch in CHANNELS:
        if only and ch != only:
            continue
        if not only and not settings.get(f"{ch}_enabled"):
            continue
        try:
            single, rest = hits[:MAX_SINGLE], hits[MAX_SINGLE:]
            if ch == "email":
                subj = f"{app_name}: {len(hits)} neue Hinweise" if len(hits) > 1 else f"{app_name}: {hits[0]['title'][:90]}"
                send_email(settings, subj, "\n\n".join(plain_hit(h) for h in hits) + f"\n\n{DISCLAIMER}",
                           "<hr>".join(html_hit(h) for h in hits))
            else:
                for h in single:
                    if ch == "telegram":
                        send_telegram(settings, "", "", html_hit(h))
                    else:
                        info = h.get("info") or {}
                        links = info.get("links") or ([["Originalmeldung", h["link"]]] if h.get("link") else [])
                        send_ntfy(settings, f"{app_name}: {h['entity']}", plain_hit(h), links)
                if rest:
                    txt = f"... und {len(rest)} weitere Hinweise – siehe Programm."
                    if ch == "telegram":
                        send_telegram(settings, app_name, txt)
                    else:
                        send_ntfy(settings, app_name, txt)
            result[ch] = "ok"
        except Exception as e:  # noqa: BLE001
            if raise_errors:
                raise
            result[ch] = f"Fehler: {e}"
    return result


def send_text(settings, title, text):
    """Einfache Textnachricht (z. B. 'Nichts Neues') an alle eingeschalteten Kanäle."""
    for ch in CHANNELS:
        if not settings.get(f"{ch}_enabled"):
            continue
        try:
            {"telegram": send_telegram, "email": send_email, "ntfy": send_ntfy}[ch](settings, title, text)
        except Exception:  # noqa: BLE001
            pass
