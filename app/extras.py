"""Zusatzfunktionen ab Version 11:
- Geschichten-Filter (Folgeartikel über eine schon bekannte Meldung erkennen) + „Genau prüfen“ + Thema stummschalten
- Set-Files (3 Speicherplätze für Einstellungen) + „Alles auf Standard zurücksetzen“
- Archiv aller Hinweise mit Volltextsuche und CSV-Export
- „Mit Windows starten“ (Verknüpfung im Autostart-Ordner)
"""
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.parse

import sources

STOP = set("""
der die das und oder aber mit von für fur bei auf aus nach über uber unter einem einer eines eine ein den dem des
ist sind wird werden wurde hat haben nicht auch noch mehr sehr nur schon jetzt heute seine ihre ihr sein als wie
zum zur vom beim durch gegen ohne bis seit dass weil wenn dann doch alle neue neuen neuer erste ersten mio millionen
milliarden euro dollar prozent aktie aktien kurs börse borse news the and for with from that this into over after
about will has have are was were its their new says said report reports deal order orders company inc corp ltd group
""".split())


def tokens(title):
    """Wichtige Wörter einer Überschrift (ohne Quelle „– Zeitung XY“ und Füllwörter)."""
    t = re.split(r"\s[-–|]\s(?=[^-–|]*$)", title or "")[0]     # Google News: „Titel - Quelle“
    words = re.findall(r"[A-Za-zÄÖÜäöüß0-9]+", t.lower())
    return sorted({w for w in words if len(w) >= 4 and w not in STOP and not w.isdigit()})


def similar(a, b):
    a, b = set(a), set(b)
    if not a or not b:
        return False
    common = len(a & b)
    return common >= 3 and common / min(len(a), len(b)) >= 0.5


def story_check(con, entity_id, title, settings, now_iso):
    """Prüft, ob eine neue Meldung nur ein Folgeartikel ist. Gibt (stumm?, Erklärung) zurück."""
    tk = tokens(title)
    for muted in settings.get("muted_stories") or []:
        if similar(tk, muted.get("tokens", [])):
            return True, f"Thema stummgeschaltet: „{muted.get('title', '')[:80]}“"
    if not settings.get("story_filter", True):
        return False, ""
    days = int(settings.get("story_days") or 60)
    since = (dt.datetime.fromisoformat(now_iso) - dt.timedelta(days=days)).isoformat(timespec="seconds")
    rows = con.execute("SELECT title, found_at, published FROM hits WHERE entity_id=? AND found_at>=? "
                       "ORDER BY found_at ASC LIMIT 3000", (entity_id, since)).fetchall()
    for r in rows:
        if similar(tk, tokens(r["title"])):
            when = (r["published"] or r["found_at"] or "")[:25]
            return True, f"Folgeartikel – dieselbe Geschichte war schon bekannt: „{r['title'][:90]}“ ({when})"
    return False, ""


def deep_check(title, settings):
    """„Genau prüfen“: sucht in Google News nach derselben Geschichte und findet die früheste Meldung."""
    import email.utils
    tk = tokens(title)
    key = sorted(tk, key=len, reverse=True)[:6]
    if len(key) < 2:
        return {"ok": False, "msg": "Zu wenige aussagekräftige Wörter in der Überschrift."}
    items = sources.fetch({"type": "google_news", "query": " ".join(key)}, settings)
    found = []
    for it in items:
        if not similar(tk, tokens(it.get("title", ""))):
            continue
        try:
            when = email.utils.parsedate_to_datetime(it.get("published", ""))
        except (TypeError, ValueError, IndexError):
            continue
        found.append((when, it))
    if not found:
        return {"ok": True, "verdict": "unklar", "count": 0,
                "msg": "Keine weiteren Artikel zur selben Geschichte gefunden – vermutlich wirklich neu."}
    found.sort(key=lambda x: x[0])
    first_when, first = found[0]
    age = (dt.datetime.now(dt.timezone.utc) - first_when).total_seconds() / 86400
    max_age = float(settings.get("max_age_days") or 3)
    verdict = "alt" if age > max_age else "neu"
    return {"ok": True, "verdict": verdict, "count": len(found), "first_date": first_when.strftime("%d.%m.%Y %H:%M"),
            "first_title": first.get("title", ""), "first_link": first.get("link", ""), "age_days": round(age, 1),
            "msg": (f"Erste Meldung am {first_when:%d.%m.%Y} – vor {age:.0f} Tagen. "
                    + ("Die Geschichte ist schon gelaufen." if verdict == "alt" else "Die Geschichte ist frisch.")
                    + f" ({len(found)} Artikel gefunden)")}


# ------------------------------------------------------------------ Set-Files

def _sets_dir(data_dir):
    d = os.path.join(data_dir, "Set-Files")
    os.makedirs(d, exist_ok=True)
    return d


def sets_list(data_dir):
    out = []
    for slot in (1, 2, 3):
        p = os.path.join(_sets_dir(data_dir), f"slot{slot}.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            out.append({"slot": slot, "name": d.get("name", f"Platz {slot}"), "saved_at": d.get("saved_at", ""), "used": True})
        else:
            out.append({"slot": slot, "name": f"Platz {slot}", "saved_at": "", "used": False})
    return out


def _strip(settings, secret_fields):
    s = dict(settings)
    for k in list(s):
        if k in secret_fields or k in ("links", "sec_contact", "telegram_chat_id", "smtp_user", "email_to",
                                       "smtp_host", "ntfy_topic"):
            s.pop(k, None)
    return s


def sets_save(data_dir, cfg, slot, name, secret_fields):
    d = {"name": name or f"Platz {slot}", "saved_at": dt.datetime.now().strftime("%d.%m.%Y %H:%M"),
         "settings": _strip(cfg["settings"], secret_fields), "entities": cfg["entities"]}
    with open(os.path.join(_sets_dir(data_dir), f"slot{int(slot)}.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def sets_load(data_dir, cfg, slot):
    """Lädt einen Speicherplatz. Zugangsdaten und Konten & Links werden nie überschrieben."""
    with open(os.path.join(_sets_dir(data_dir), f"slot{int(slot)}.json"), encoding="utf-8") as f:
        d = json.load(f)
    cfg["settings"].update(d.get("settings") or {})
    if d.get("entities"):
        cfg["entities"] = d["entities"]
    return cfg


def sets_export(data_dir, slot):
    src = os.path.join(_sets_dir(data_dir), f"slot{int(slot)}.json")
    exp = os.path.join(data_dir, "Export")
    os.makedirs(exp, exist_ok=True)
    dst = os.path.join(exp, f"ARGOS-Set-File_Platz{int(slot)}_{dt.datetime.now():%Y-%m-%d_%H-%M}.json")
    with open(src, encoding="utf-8") as a, open(dst, "w", encoding="utf-8") as b:
        b.write(a.read())
    open_folder(exp)
    return dst


def sets_import(data_dir, slot, text):
    d = json.loads(text)
    if "settings" not in d:
        raise ValueError("Das ist keine ARGOS-Set-File-Datei.")
    with open(os.path.join(_sets_dir(data_dir), f"slot{int(slot)}.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


KEEP_ON_RESET = ("telegram_enabled", "telegram_token", "telegram_chat_id", "email_enabled", "smtp_host", "smtp_port",
                 "smtp_user", "smtp_password", "email_to", "ntfy_enabled", "ntfy_server", "ntfy_topic", "x_bearer_token",
                 "sec_contact", "links", "language", "setup_done", "muted_stories")


def reset_settings(cfg, defaults):
    """Alle Einstellungen auf Standard – Zugangsdaten, Konten & Links, Watchlist und Hinweise bleiben."""
    keep = {k: cfg["settings"][k] for k in KEEP_ON_RESET if k in cfg["settings"]}
    cfg["settings"] = dict(defaults["settings"])
    cfg["settings"].update(keep)
    return cfg


# ------------------------------------------------------------------ Archiv

def archive(con, q="", limit=2000):
    sql = "SELECT * FROM hits"
    args = []
    if q:
        sql += " WHERE (title LIKE ? OR summary LIKE ? OR source_label LIKE ? OR entity_name LIKE ? OR matched LIKE ? OR extra LIKE ?)"
        args = [f"%{q}%"] * 6
    sql += " ORDER BY found_at DESC, rowid DESC LIMIT ?"
    args.append(int(limit))
    return [dict(r) for r in con.execute(sql, args).fetchall()]


def archive_export(con, data_dir, q=""):
    rows = archive(con, q, 100000)
    exp = os.path.join(data_dir, "Export")
    os.makedirs(exp, exist_ok=True)
    p = os.path.join(exp, f"ARGOS-Hinweise_{dt.datetime.now():%Y-%m-%d_%H-%M}.csv")
    cols = ["found_at", "published", "entity_name", "source_label", "title", "link", "matched", "summary"]
    with open(p, "w", encoding="utf-8-sig", newline="") as f:      # utf-8-sig: Excel zeigt Umlaute richtig
        w = csv.writer(f, delimiter=";")
        w.writerow(["Gefunden", "Veröffentlicht", "Watchlist", "Quelle", "Titel", "Link", "Stichwort", "Text"])
        for r in rows:
            w.writerow([r.get(c, "") for c in cols])
    open_folder(exp)
    return p, len(rows)


def open_folder(path):
    try:
        os.startfile(path)  # noqa: S606 – öffnet den Ordner im Explorer
    except Exception:  # noqa: BLE001
        pass


# ------------------------------------------------------------------ Mit Windows starten

def _startup_lnk():
    return os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs\Startup",
                        "ARGOS-Tracker.lnk")


def autostart_state():
    return os.path.exists(_startup_lnk())


def autostart_set(on):
    lnk = _startup_lnk()
    if not on:
        if os.path.exists(lnk):
            os.remove(lnk)
        return False
    if getattr(sys, "frozen", False):
        target, args = sys.executable, "--hintergrund"
    else:
        target = sys.executable.replace("python.exe", "pythonw.exe")
        args = f'"{os.path.join(os.path.dirname(os.path.abspath(__file__)), "desktop.py")}" --hintergrund'
    ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:L);$s.TargetPath=$env:T;$s.Arguments=$env:A;"
          "$s.WorkingDirectory=$env:W;$s.Save()")
    env = dict(os.environ, L=lnk, T=target, A=args, W=os.path.dirname(target))
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], env=env, creationflags=0x08000000, check=True)
    return True


def google_news_link(title):
    return "https://news.google.com/search?" + urllib.parse.urlencode({"q": " ".join(tokens(title)[:6]), "hl": "de"})
