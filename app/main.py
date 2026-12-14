"""Frühwarnsystem – lokale Web-App.

Start: Doppelklick auf "Start.bat" im Hauptordner. Die Oberfläche öffnet sich im Browser
unter http://127.0.0.1:8765 . Alle Daten bleiben auf diesem Rechner (Ordner "daten").
"""
import copy
import datetime as dt
import hashlib
import json
import os
import socket
import sqlite3
import sys
import threading
import time
import traceback
import urllib.parse
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alerts  # noqa: E402
import extras  # noqa: E402
import sounds  # noqa: E402
import sources  # noqa: E402
import stockinfo  # noqa: E402

VERSION = "14"
VERSION_DATE = "14.12.2026"
HOST, PORT = "127.0.0.1", int(os.environ.get("ARGOS_PORT", "8765"))  # ARGOS_PORT nur für Tests
if getattr(sys, "frozen", False):
    # Installierte Version (ARGOS-Tracker.exe): Daten liegen neben der .exe im Installationsordner
    BASE = os.path.dirname(sys.executable)
else:
    BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get("ARGOS_DATA_DIR") or os.path.join(BASE, "daten")   # ARGOS_DATA_DIR: Online-Version/Tests
CONFIG_PATH = os.path.join(DATA_DIR, "einstellungen.json")
DB_PATH = os.path.join(DATA_DIR, "treffer.db")
LOG_PATH = os.path.join(DATA_DIR, "protokoll.txt")
WEB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")

PLAN_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geplant.json")


def load_planned():
    with open(PLAN_PATH, encoding="utf-8") as f:
        return json.load(f)["eintraege"]


def write_planned_md():
    """Schreibt GEPLANT.md aus geplant.json, damit beide immer gleich sind."""
    try:
        items = load_planned()
        out = ["# Geplant für später", "",
               "Automatisch erzeugt aus `app/geplant.json` – bitte dort ändern. Im Programm: Reiter „Geplant“.", ""]
        for area in dict.fromkeys(i["bereich"] for i in items):
            out += [f"## {area}", "", "| Funktion | Beschreibung | Status | Idee von |", "|---|---|---|---|"]
            for i in items:
                if i["bereich"] == area:
                    out.append(f"| {i['funktion']} | {i['beschreibung']} | {i['status']} | {i['idee_von']} |")
            out.append("")
        with open(os.path.join(BASE, "GEPLANT.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(out))
    except Exception:  # noqa: BLE001
        log("GEPLANT.md konnte nicht geschrieben werden:\n" + traceback.format_exc())


SECRET_FIELDS = ("telegram_token", "smtp_password", "x_bearer_token")


def _src(type_, label, **kw):
    d = {"id": uuid.uuid4().hex[:8], "type": type_, "label": label, "enabled": True}
    d.update(kw)
    return d


def default_config():
    return {
        "settings": {
            "app_name": "ARGOS-Tracker",
            "interval_minutes": 5,
            "theme": "gold_violett", "logo_animated": True,
            "max_age_days": 3, "info_mode": "alle", "setup_done": False,
            "story_filter": True, "story_days": 60, "muted_stories": [],   # ältere Meldungen lösen keinen Alarm aus
            # Leiste über der Windows-Taskleiste (wie ABEM Vault)
            "bar": {"visible": True, "layout": "kompakt-mitte", "edge": "unten", "height": "eigen",
                    "custom_height": 62, "style": "vollrund", "margin": 15, "reserve": True, "fit_windows": True, "on_top": True,
                    "compact_width": 70, "button_shape": "breit", "button_font": 14, "text_font": 14,
                    "button_style": "vault", "separator_style": "vault", "brand_style": "vault",
                    "collapse_mode": "mini", "collapsed": False,
                    "transparency": 0, "auto_hide": False, "auto_hide_delay": 1, "hide_fullscreen": True,
                    "show_version": False, "pulse_status": True, "pulse_sources": True, "hit_hours": 0, "order": "ueber",
                    "blocks": {"brand": True, "status": True, "sources": True, "hit": True, "buttons": True}},
            "sound_enabled": True, "sound_default": "kasse", "sound_volume": 80, "sound_repeat": 1,
            "telegram_silent": False, "ntfy_priority": 4,
            "paused": False,
            "report_nothing_new": False,
            "sec_contact": "",
            "telegram_enabled": False, "telegram_token": "", "telegram_chat_id": "",
            "email_enabled": False, "smtp_host": "", "smtp_port": 587, "smtp_user": "",
            "smtp_password": "", "email_to": "",
            "ntfy_enabled": False, "ntfy_server": "https://ntfy.sh", "ntfy_topic": "",
            "x_bearer_token": "",
            # Konten & Links – wie in der ABEM Vault (nur öffentliche Profil-Adressen, keine Passwörter)
            "links": {
                "githubUser": "VrilyaSSLuxion",
                "website": "https://vrilyassluxion.github.io",
                "repoUrl": "",
                "redditProfile": "https://www.reddit.com/user/VrilyaSS/",
                "redditUrl": "https://www.reddit.com/r/BuildWithClaude/comments/1xyszce/i_accidentally_deleted_a_claude_chat_so_i_built/",
                "redditUrl2": "", "forumUrl": "", "xProfile": "", "xUrl": "",
                "youtube1": "https://www.youtube.com/@VrilyaSS",
                "youtube2": "https://www.youtube.com/@neuberlintourist",
                "telegram": "",
                "tradingview": "https://de.tradingview.com/u/VrilyaSS/",
            },
        },
        "entities": [
            {
                "id": "musk", "name": "Elon Musk", "active": True, "sound": "fanfare",
                "keywords": ["SpaceX", "Elon Musk", "Tesla", "Starlink", "xAI", "Neuralink", "Boring Company"],
                "sources": [
                    _src("adhoc_de", "Deutsche Ad-hoc-Pflichtmitteilungen (nur mit Stichwort)"),
                    _src("sec_fulltext", "US-Pflichtmeldungen (8-K) aller Firmen, die SpaceX erwähnen",
                         query="\"SpaceX\"", forms="8-K"),
                    _src("sec_fulltext", "US-Pflichtmeldungen (8-K) aller Firmen, die Tesla erwähnen",
                         query="\"Tesla\" contract", forms="8-K", enabled=False),
                    _src("press_us", "US-Pressemitteilungen (PR Newswire, nur mit Stichwort)"),
                    _src("sec_company", "SpaceX – eigene SEC-Meldungen", cik="0001181412", ticker="SPCX"),
                    _src("sec_company", "Tesla – eigene SEC-Meldungen", cik="0001318605", ticker="TSLA"),
                    _src("sec_company", "Elon Musk persönlich – Insider-/Beteiligungsmeldungen", cik="0001494730"),
                    _src("google_news", "Google News: SpaceX-Aufträge", query="SpaceX Auftrag OR Großauftrag"),
                    _src("google_news", "Google News (EN): SpaceX contract / order",
                         query="SpaceX \"contract\" OR \"order\" supplier"),
                    _src("google_news", "Google News (EN): Tesla-Partnerschaften (Sunrun-Fall)",
                         query="Tesla partnership OR \"teams up with Tesla\" OR \"deal with Tesla\""),
                    _src("x_user", "X-Posts von @elonmusk (kostenpflichtige X-API nötig)",
                         username="elonmusk", enabled=False),
                ],
            },
            {
                "id": "buffett", "name": "Warren Buffett", "active": False, "sound": "gong",
                "keywords": ["Berkshire Hathaway", "Warren Buffett"],
                "sources": [
                    _src("sec_company", "Berkshire Hathaway – SEC-Meldungen (13F, 13D, Form 4)", cik="0001067983",
                         ticker="BRK-B"),
                    _src("adhoc_de", "Deutsche Ad-hoc-Pflichtmitteilungen (nur mit Stichwort)"),
                    _src("google_news", "Google News: Berkshire kauft", query="Berkshire Hathaway Beteiligung OR stake"),
                ],
            },
            {
                "id": "anthropic", "name": "Anthropic", "active": False,
                "keywords": ["Anthropic", "Claude"],
                "sources": [
                    _src("adhoc_de", "Deutsche Ad-hoc-Pflichtmitteilungen (nur mit Stichwort)"),
                    _src("sec_fulltext", "US-Pflichtmeldungen (8-K), die Anthropic erwähnen",
                         query="\"Anthropic\"", forms="8-K"),
                    _src("google_news", "Google News: Anthropic Partnerschaft",
                         query="Anthropic Partnerschaft OR Auftrag OR Investition"),
                ],
            },
            {
                "id": "google", "name": "Google / Alphabet", "active": False,
                "keywords": ["Google", "Alphabet"],
                "sources": [
                    _src("sec_company", "Alphabet – SEC-Meldungen", cik="0001652044", ticker="GOOGL"),
                    _src("adhoc_de", "Deutsche Ad-hoc-Pflichtmitteilungen (nur mit Stichwort)"),
                ],
            },
        ],
    }


# ------------------------------------------------------------------ Speicher

_lock = threading.RLock()
STATUS = {"running": False, "last_run": None, "last_result": "Noch keine Prüfung.",
          "next_run": None, "source_status": {}}
_wake = threading.Event()


def log(msg):
    line = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def load_config():
    with _lock:
        if not os.path.exists(CONFIG_PATH):
            save_config(default_config())
        with open(CONFIG_PATH, encoding="utf-8") as f:
            cfg = json.load(f)
        # neue Standard-Einstellungen ergänzen (nach Updates)
        for k, v in default_config()["settings"].items():
            cfg["settings"].setdefault(k, v)
        return cfg


def save_config(cfg):
    with _lock:
        tmp = CONFIG_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        os.replace(tmp, CONFIG_PATH)


def db():
    con = sqlite3.connect(DB_PATH, timeout=30)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS hits (
            id TEXT PRIMARY KEY, entity_id TEXT, entity_name TEXT, source_id TEXT, source_label TEXT,
            title TEXT, link TEXT, published TEXT, summary TEXT, matched TEXT,
            found_at TEXT, baseline INTEGER DEFAULT 0, read INTEGER DEFAULT 0);
        CREATE INDEX IF NOT EXISTS hits_found ON hits(found_at);
        CREATE TABLE IF NOT EXISTS source_state (
            source_key TEXT PRIMARY KEY, first_ok TEXT, last_ok TEXT, last_error TEXT, last_count INTEGER);
        """)
        cols = [r[1] for r in con.execute("PRAGMA table_info(hits)")]
        if "extra" not in cols:
            con.execute("ALTER TABLE hits ADD COLUMN extra TEXT")
        if "followup" not in cols:
            con.execute("ALTER TABLE hits ADD COLUMN followup TEXT")


# ------------------------------------------------------------------ Prüfen

def item_age_days(published):
    """Alter einer Meldung in Tagen aus dem Veröffentlichungsdatum (RSS-, ISO- oder Datumsformat). None = unbekannt."""
    import email.utils
    p = (published or "").strip()
    if not p:
        return None
    when = None
    try:
        when = email.utils.parsedate_to_datetime(p)
    except (TypeError, ValueError, IndexError):
        try:
            when = dt.datetime.fromisoformat(p.replace("Z", "+00:00"))
        except ValueError:
            return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=dt.timezone.utc)
    return (dt.datetime.now(dt.timezone.utc) - when).total_seconds() / 86400


def _matches(item, keywords):
    text = f"{item.get('title', '')} {item.get('summary', '')}".lower()
    return [k for k in keywords if k.strip() and k.lower() in text]


# ------------------------------------------------------------------ Alarme (wie ABEM Vault)

ALARM_HOOK = None        # das Windows-Programm (desktop.py) spielt Alarme selbst ab
ALARM_STOP_HOOK = None
SHOW_HOOK = None         # zweiter Start: vorhandenes Fenster zeigen
SHUTDOWN_HOOK = None     # vor dem Beenden aufräumen (Leiste)
REORDER_HOOK = None      # Leiste neu einreihen (über andere Leisten)
SOUND_EXT = {".mp3": "audio/mpeg", ".wav": "audio/wav", ".ogg": "audio/ogg"}
DURATIONS = [["einmal", "einmal"], ["3", "3 Sekunden"], ["5", "5 Sekunden"], ["10", "10 Sekunden"],
             ["30", "30 Sekunden"], ["60", "1 Minute"], ["dauer", "dauerhaft, bis ich stoppe"]]
ALARM_SCENARIOS = {
    "hinweis": {"name": "Neuer Hinweis", "on": True, "tone": "kasse", "file": "", "duration": "5",
                "message": "Achtung: neuer ARGOS-Hinweis!"},
    "fehler": {"name": "Quelle gestört", "on": False, "tone": "sanft", "file": "", "duration": "einmal",
               "message": "Eine Quelle ist gerade nicht erreichbar."},
}
EIGENE_DIR = os.path.join(DATA_DIR, "toene", "eigene")


def alarm_cfg(settings):
    a = copy.deepcopy(settings.get("alarms") or {})
    a.setdefault("paused", False)
    a.setdefault("volume", 80)
    a.setdefault("max_mb", 5)
    sc = a.setdefault("scenarios", {})
    for k, v in ALARM_SCENARIOS.items():
        cur = sc.setdefault(k, {})
        for kk, vv in v.items():
            if kk != "name":
                cur.setdefault(kk, vv)
    return a


def trigger_alarm(scenario, tone_override=None, detail="", test=False):
    s = load_config()["settings"]
    a = alarm_cfg(s)
    sc = a["scenarios"][scenario]
    if not test and (a["paused"] or not sc["on"]):
        return
    tone = sc["tone"]
    if tone_override and tone != "datei":
        tone = tone_override          # eigener Ton des Watchlist-Eintrags
    url = None
    if tone == "datei" and sc.get("file") and os.path.exists(os.path.join(EIGENE_DIR, sc["file"])):
        url = "/sound/eigene/" + urllib.parse.quote(sc["file"])
    if not url:
        tone = tone if tone in sounds.SOUNDS else "kasse"
        url = f"/sound/{tone}.wav"
    payload = {"id": uuid.uuid4().hex[:8], "scenario": scenario, "url": url, "tone": tone,
               "volume": a["volume"], "duration": sc["duration"], "message": sc["message"], "detail": detail}
    STATUS["alarm"] = payload
    if ALARM_HOOK:
        try:
            ALARM_HOOK(payload)
            return
        except Exception:  # noqa: BLE001
            log("Alarm über Fenster fehlgeschlagen:\n" + traceback.format_exc())
    # Ohne Fenster (Start.bat): mitgelieferte Töne direkt abspielen
    reps = {"einmal": 1, "3": 1, "5": 2, "10": 4, "30": 10, "60": 20, "dauer": 30}.get(sc["duration"], 1)
    sounds.play(DATA_DIR, tone if tone in sounds.SOUNDS else "kasse", a["volume"], reps)


def stop_alarm():
    STATUS["alarm"] = None
    if ALARM_STOP_HOOK:
        try:
            ALARM_STOP_HOOK()
        except Exception:  # noqa: BLE001
            pass
    sounds.stop()


def run_check(reason="automatisch"):
    with _lock:
        if STATUS["running"]:
            return
        STATUS["running"] = True
    try:
        cfg = load_config()
        settings = cfg["settings"]
        new_hits, errors = [], []
        now = dt.datetime.now().isoformat(timespec="seconds")
        for ent in cfg["entities"]:
            if not ent.get("active"):
                continue
            for src in ent["sources"]:
                if not src.get("enabled", True):
                    continue
                skey = f"{ent['id']}:{src['id']}"
                try:
                    items = sources.fetch(src, settings)
                except Exception as e:  # noqa: BLE001
                    msg = f"{type(e).__name__}: {e}"
                    errors.append(f"{ent['name']} / {src['label']}: {msg}")
                    STATUS["source_status"][skey] = {"ok": False, "msg": msg, "at": now}
                    with db() as con:
                        con.execute("INSERT INTO source_state(source_key,last_error) VALUES(?,?) "
                                    "ON CONFLICT(source_key) DO UPDATE SET last_error=excluded.last_error",
                                    (skey, msg))
                    continue
                with db() as con:
                    st = con.execute("SELECT first_ok FROM source_state WHERE source_key=?", (skey,)).fetchone()
                    baseline = not (st and st["first_ok"])
                    count_new = count_old = count_follow = 0
                    max_age = float(settings.get("max_age_days") or 0)
                    for it in items:
                        matched = _matches(it, ent.get("keywords", []))
                        if (src["type"] in sources.KEYWORD_FILTERED or src.get("only_keywords")) and not matched:
                            continue
                        # Zu alte Meldungen (z. B. Google-News-Artikel von Juni) still ablegen, kein Alarm
                        age = item_age_days(it.get("published", ""))
                        too_old = bool(max_age and age is not None and age > max_age)
                        silent = baseline or too_old
                        follow = ""
                        if not silent and not con.execute("SELECT 1 FROM hits WHERE id=?",
                                                          (hashlib.sha1(f"{skey}|{it['key']}".encode()).hexdigest(),)).fetchone():
                            # Geschichten-Filter: neuer Artikel über eine schon bekannte Meldung → kein Alarm
                            muted, follow = extras.story_check(con, ent["id"], it.get("title", ""), settings, now)
                            silent = muted
                        hid = hashlib.sha1(f"{skey}|{it['key']}".encode()).hexdigest()
                        cur = con.execute(
                            "INSERT OR IGNORE INTO hits(id,entity_id,entity_name,source_id,source_label,title,link,"
                            "published,summary,matched,found_at,baseline,read) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                            (hid, ent["id"], ent["name"], src["id"], src["label"], it["title"], it["link"],
                             it.get("published", ""), it.get("summary", ""), ", ".join(matched), now,
                             1 if silent else 0, 1 if silent else 0))
                        if cur.rowcount and follow:
                            con.execute("UPDATE hits SET followup=?, read=1 WHERE id=?", (follow, hid))
                            count_follow += 1
                        if cur.rowcount and too_old and not baseline:
                            count_old += 1
                        if cur.rowcount and not silent and not follow:
                            count_new += 1
                            new_hits.append({**it, "id": hid, "entity": ent["name"], "source": src["label"],
                                             "matched": ", ".join(matched), "_src": src, "_ent": ent})
                    con.execute(
                        "INSERT INTO source_state(source_key,first_ok,last_ok,last_error,last_count) "
                        "VALUES(?,?,?,NULL,?) ON CONFLICT(source_key) DO UPDATE SET "
                        "first_ok=COALESCE(source_state.first_ok, excluded.first_ok), last_ok=excluded.last_ok, "
                        "last_error=NULL, last_count=excluded.last_count",
                        (skey, now, now, len(items)))
                info = f"{len(items)} Einträge gelesen"
                if baseline:
                    info += " (erster Abruf: Grundstand gespeichert, kein Alarm)"
                elif count_new:
                    info += f", {count_new} neu"
                if count_follow:
                    info += f", {count_follow} Folgeartikel (Geschichte schon bekannt, kein Alarm)"
                if count_old:
                    info += f", {count_old} zu alt (älter als {settings.get('max_age_days')} Tage, kein Alarm)"
                STATUS["source_status"][skey] = {"ok": True, "msg": info, "at": now}

        name = settings.get("app_name") or "Frühwarnsystem"
        if new_hits:
            # Aktien-Infos ergänzen (Ticker, ISIN, WKN, Börsen, Links)
            for h in new_hits[:20]:
                h["info"] = stockinfo.enrich(h, h["_src"])
                with db() as con:
                    con.execute("UPDATE hits SET extra=? WHERE id=?", (json.dumps(h["info"], ensure_ascii=False), h["id"]))
            trigger_alarm("hinweis", tone_override=new_hits[0]["_ent"].get("sound"),
                          detail=f"{len(new_hits)} neue Hinweise – zuerst: {new_hits[0]['title'][:120]}")
            clean = [{k: v for k, v in h.items() if not k.startswith("_")} for h in new_hits]
            res = alerts.send_hits(settings, name, clean)
            summary = f"Achtung: {len(new_hits)} neue Hinweise."
            if res:
                summary += " Benachrichtigt: " + ", ".join(f"{k} ({v})" for k, v in res.items())
        else:
            summary = "Nichts Neues."
            if settings.get("report_nothing_new"):
                alerts.send_text(settings, f"{name}: Nichts Neues", f"Prüfung {now}: keine neuen Hinweise.")
        if errors:
            summary += f" {len(errors)} Quelle(n) mit Fehler."
            if not new_hits:
                trigger_alarm("fehler", detail=errors[0][:160])
        STATUS["last_result"] = summary
        STATUS["last_run"] = now
        log(f"Prüfung ({reason}): {summary}" + ("".join("\n    " + e for e in errors)))
    except Exception:  # noqa: BLE001
        STATUS["last_result"] = "Interner Fehler – siehe daten/protokoll.txt"
        log(traceback.format_exc())
    finally:
        STATUS["running"] = False


def scheduler():
    while True:
        cfg = load_config()
        s = cfg["settings"]
        if not s.get("paused"):
            run_check()
        minutes = max(1, int(s.get("interval_minutes") or 5))
        STATUS["next_run"] = (dt.datetime.now() + dt.timedelta(minutes=minutes)).isoformat(timespec="seconds")
        _wake.wait(minutes * 60)
        _wake.clear()


# ------------------------------------------------------------------ Web-Server

def public_config():
    cfg = copy.deepcopy(load_config())
    for f in SECRET_FIELDS:
        cfg["settings"][f + "_set"] = bool(cfg["settings"].get(f))
        cfg["settings"][f] = ""
    return cfg


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if not isinstance(body, (bytes, bytearray)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def _local_only(self):
        # Schutz: nur Anfragen von dieser Oberfläche annehmen
        origin = self.headers.get("Origin")
        return origin in (None, f"http://{HOST}:{PORT}", f"http://localhost:{PORT}")

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            with open(os.path.join(WEB_DIR, "index.html"), "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if path == "/lang_en.js":
            with open(os.path.join(WEB_DIR, "lang_en.js"), "rb") as f:
                return self._send(200, f.read(), "application/javascript; charset=utf-8")
        if path == "/bar":
            with open(os.path.join(WEB_DIR, "bar.html"), "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if path == "/api/state":
            pc = public_config()
            pc["settings"]["alarms"] = alarm_cfg(pc["settings"])
            pc["settings"]["bar"] = {**default_config()["settings"]["bar"], **(pc["settings"].get("bar") or {})}
            eigene = sorted(f for f in os.listdir(EIGENE_DIR)) if os.path.isdir(EIGENE_DIR) else []
            return self._send(200, {"config": pc, "status": STATUS, "sounds": sounds.choices(),
                                    "version": VERSION, "version_date": VERSION_DATE, "durations": DURATIONS,
                                    "scenario_names": {k: v["name"] for k, v in ALARM_SCENARIOS.items()},
                                    "own_sounds": eigene})
        if path.startswith("/sound/eigene/"):
            name = os.path.basename(urllib.parse.unquote(path[len("/sound/eigene/"):]))
            p = os.path.join(EIGENE_DIR, name)
            ext = os.path.splitext(name)[1].lower()
            if ext in SOUND_EXT and os.path.isfile(p):
                with open(p, "rb") as f:
                    return self._send(200, f.read(), SOUND_EXT[ext])
            return self._send(404, {"error": "Ton nicht gefunden"})
        if path.startswith("/sound/") and path.endswith(".wav"):
            name = path[len("/sound/"):-4]
            if name in sounds.SOUNDS:
                with open(sounds.sound_path(DATA_DIR, name, 100), "rb") as f:
                    return self._send(200, f.read(), "audio/wav")
            return self._send(404, {"error": "Ton nicht gefunden"})
        if path == "/api/names":
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "namen.json"), encoding="utf-8") as f:
                return self._send(200, json.load(f))
        if path == "/zeichen.svg":
            with open(os.path.join(WEB_DIR, "zeichen.svg"), "rb") as f:
                return self._send(200, f.read(), "image/svg+xml")
        if path in ("/logo.svg", "/favicon.ico"):
            with open(os.path.join(WEB_DIR, "argos_logo.svg"), "rb") as f:
                return self._send(200, f.read(), "image/svg+xml")
        if path == "/api/similar":
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "aehnliche_programme.json"),
                      encoding="utf-8") as f:
                return self._send(200, json.load(f))
        if path == "/api/planned":
            return self._send(200, load_planned())
        if path == "/api/sets":
            return self._send(200, {"sets": extras.sets_list(DATA_DIR), "autostart": extras.autostart_state(),
                                    "frozen": bool(getattr(sys, "frozen", False))})
        if path == "/api/archive":
            from urllib.parse import parse_qs, urlparse
            q = parse_qs(urlparse(self.path).query).get("q", [""])[0]
            with db() as con:
                return self._send(200, extras.archive(con, q))
        if path == "/api/hits":
            from urllib.parse import parse_qs, urlparse
            q = parse_qs(urlparse(self.path).query)
            show_base = q.get("baseline", ["0"])[0] == "1"
            with db() as con:
                rows = con.execute(
                    "SELECT * FROM hits " + ("" if show_base else "WHERE baseline=0 ")
                    + "ORDER BY found_at DESC, rowid DESC LIMIT 300").fetchall()
            out = []
            for r in rows:
                d = dict(r)
                try:
                    d["extra"] = json.loads(d.get("extra") or "null")
                except ValueError:
                    d["extra"] = None
                out.append(d)
            return self._send(200, out)
        self._send(404, {"error": "nicht gefunden"})

    def do_POST(self):
        if not self._local_only():
            return self._send(403, {"error": "verboten"})
        path = self.path
        try:
            data = self._body()
            if path == "/api/settings":
                cfg = load_config()
                for k, v in data.items():
                    if k in SECRET_FIELDS and not v:
                        continue  # leer = unverändert lassen
                    if k.endswith("_set"):
                        continue
                    cfg["settings"][k] = v
                save_config(cfg)
                _wake.set()
                return self._send(200, {"ok": True})
            if path == "/api/entities":
                cfg = load_config()
                ents = data["entities"]
                for e in ents:
                    e.setdefault("id", uuid.uuid4().hex[:8])
                    for s in e.get("sources", []):
                        s.setdefault("id", uuid.uuid4().hex[:8])
                        s.setdefault("enabled", True)
                cfg["entities"] = ents
                save_config(cfg)
                return self._send(200, {"ok": True})
            if path == "/api/check-now":
                threading.Thread(target=run_check, args=("von Hand",), daemon=True).start()
                return self._send(200, {"ok": True})
            if path == "/api/test-alert":
                cfg = load_config()
                ch = data["channel"]
                alerts.send_test(cfg["settings"], ch)
                return self._send(200, {"ok": True})
            if path == "/api/test-sound":
                a = alarm_cfg(load_config()["settings"])
                name = data.get("name") or "kasse"
                payload = {"id": uuid.uuid4().hex[:8], "scenario": "test", "url": f"/sound/{name}.wav", "tone": name,
                           "volume": data.get("volume", a["volume"]), "duration": "einmal", "message": "", "detail": ""}
                if ALARM_HOOK:
                    ALARM_HOOK(payload)
                else:
                    sounds.play(DATA_DIR, name, payload["volume"], 1)
                return self._send(200, {"ok": True})
            if path == "/api/test-alarm":
                trigger_alarm(data["scenario"], detail="Das ist ein Test.", test=True)
                return self._send(200, {"ok": True})
            # ---------- v11: Set-Files, Zurücksetzen, Archiv, Geschichten-Filter, Autostart, Leiste
            if path == "/api/sets/save":
                extras.sets_save(DATA_DIR, load_config(), data["slot"], data.get("name", ""), SECRET_FIELDS)
                return self._send(200, {"ok": True})
            if path == "/api/sets/load":
                save_config(extras.sets_load(DATA_DIR, load_config(), data["slot"]))
                _wake.set()
                return self._send(200, {"ok": True})
            if path == "/api/sets/export":
                return self._send(200, {"ok": True, "file": extras.sets_export(DATA_DIR, data["slot"])})
            if path == "/api/sets/import":
                extras.sets_import(DATA_DIR, data["slot"], data["text"])
                return self._send(200, {"ok": True})
            if path == "/api/reset-settings":
                save_config(extras.reset_settings(load_config(), default_config()))
                _wake.set()
                return self._send(200, {"ok": True})
            if path == "/api/archive-export":
                with db() as con:
                    p, n = extras.archive_export(con, DATA_DIR, data.get("q", ""))
                return self._send(200, {"ok": True, "file": p, "count": n})
            if path == "/api/deep-check":
                with db() as con:
                    row = con.execute("SELECT * FROM hits WHERE id=?", (data["id"],)).fetchone()
                if not row:
                    raise ValueError("Hinweis nicht gefunden.")
                res = extras.deep_check(row["title"], load_config()["settings"])
                with db() as con:
                    ex = json.loads(row["extra"] or "{}") if row["extra"] else {}
                    ex["deep"] = res
                    con.execute("UPDATE hits SET extra=? WHERE id=?", (json.dumps(ex, ensure_ascii=False), data["id"]))
                return self._send(200, res)
            if path == "/api/mute-story":
                with db() as con:
                    row = con.execute("SELECT title FROM hits WHERE id=?", (data["id"],)).fetchone()
                cfg = load_config()
                cfg["settings"].setdefault("muted_stories", []).append(
                    {"title": row["title"], "tokens": extras.tokens(row["title"]),
                     "since": dt.datetime.now().strftime("%d.%m.%Y")})
                save_config(cfg)
                return self._send(200, {"ok": True})
            if path == "/api/unmute-story":
                cfg = load_config()
                ms = cfg["settings"].get("muted_stories") or []
                if 0 <= int(data["index"]) < len(ms):
                    ms.pop(int(data["index"]))
                save_config(cfg)
                return self._send(200, {"ok": True})
            if path == "/api/autostart":
                return self._send(200, {"ok": True, "on": extras.autostart_set(bool(data.get("on")))})
            if path == "/api/bar-reorder":
                if REORDER_HOOK:
                    REORDER_HOOK()
                return self._send(200, {"ok": True})
            if path == "/api/show-window":
                if SHOW_HOOK:
                    SHOW_HOOK()
                return self._send(200, {"ok": True})
            if path == "/api/stop-alarm":
                stop_alarm()
                return self._send(200, {"ok": True})
            if path == "/api/upload-sound":
                import base64
                a = alarm_cfg(load_config()["settings"])
                name = os.path.basename(data["filename"]).replace("..", "")
                ext = os.path.splitext(name)[1].lower()
                if ext not in SOUND_EXT:
                    raise ValueError("Erlaubt sind nur MP3, WAV und OGG.")
                raw = base64.b64decode(data["data"])
                if len(raw) > a["max_mb"] * 1024 * 1024:
                    raise ValueError(f"Die Datei ist größer als {a['max_mb']} MB (einstellbar unter Alarmtöne).")
                os.makedirs(EIGENE_DIR, exist_ok=True)
                with open(os.path.join(EIGENE_DIR, name), "wb") as f:
                    f.write(raw)
                return self._send(200, {"ok": True, "file": name})
            if path == "/api/telegram-chatid":
                cfg = load_config()
                token = data.get("token") or cfg["settings"].get("telegram_token", "")
                chat = alerts.telegram_find_chat_id(token)
                cfg["settings"]["telegram_chat_id"] = chat
                if data.get("token"):
                    cfg["settings"]["telegram_token"] = data["token"]
                save_config(cfg)
                return self._send(200, {"ok": True, "chat_id": chat})
            if path == "/api/bar-dismiss":
                # Hinweis aus der Leiste nehmen (bleibt im Programm unter „Hinweise“ und im Archiv)
                with db() as con:
                    row = con.execute("SELECT extra FROM hits WHERE id=?", (data["id"],)).fetchone()
                    if row is None:
                        raise ValueError("Hinweis nicht gefunden.")
                    ex = json.loads(row["extra"] or "{}") or {}
                    ex["bar_hidden"] = not data.get("undo")
                    con.execute("UPDATE hits SET extra=?, read=1 WHERE id=?", (json.dumps(ex, ensure_ascii=False), data["id"]))
                return self._send(200, {"ok": True})
            if path == "/api/mark-read":
                with db() as con:
                    con.execute("UPDATE hits SET read=1")
                return self._send(200, {"ok": True})
            if path == "/api/shutdown":
                if SHUTDOWN_HOOK:
                    try:
                        SHUTDOWN_HOOK()   # z. B. Platz der Leiste an Windows zurückgeben
                    except Exception:  # noqa: BLE001
                        pass
                self._send(200, {"ok": True})
                threading.Thread(target=lambda: (time.sleep(0.5), os._exit(0)), daemon=True).start()
                return None
            self._send(404, {"error": "nicht gefunden"})
        except Exception as e:  # noqa: BLE001
            self._send(400, {"error": str(e)})


def already_running():
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex((HOST, PORT)) == 0


def start_backend():
    """Startet Prüf-Schleife und Web-Server im Hintergrund. False, wenn schon eine Instanz läuft."""
    if already_running():
        return False
    os.makedirs(DATA_DIR, exist_ok=True)
    load_config()
    init_db()
    write_planned_md()
    log(f"Programm gestartet (Version {VERSION}).")
    threading.Thread(target=scheduler, daemon=True).start()
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return True


def main():
    url = f"http://{HOST}:{PORT}"
    if not start_backend():
        webbrowser.open(url)
        return
    if "--no-browser" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()
