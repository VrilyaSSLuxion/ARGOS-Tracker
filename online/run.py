"""ARGOS-Tracker Online: eine Prüfung ohne Fenster (für GitHub Actions, alle ~5 Minuten).

Nutzt denselben Prüf-Code wie das Windows-Programm (app/main.py: run_check) und schreibt danach
die Hinweise als JSON-Dateien für die Online-Seite.

Aufruf:  python online/run.py <Datenordner> <Ausgabeordner>
  Datenordner   – bleibt zwischen den Läufen erhalten (treffer.db, Zweig „online-daten“)
  Ausgabeordner – hinweise.json und status.json für die Webseite

Zugangsdaten NUR aus Umgebungsvariablen (GitHub-Secrets), nie aus Dateien im Repository:
  SEC_CONTACT, TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, NTFY_TOPIC, NTFY_SERVER
"""
import datetime as dt
import json
import os
import sys
import urllib.request

DATA, OUT = (os.path.abspath(p) for p in sys.argv[1:3])
os.makedirs(DATA, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
os.environ["ARGOS_DATA_DIR"] = DATA
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "app"))

import main  # noqa: E402

KEEP = 400          # so viele Hinweise stehen höchstens auf der Seite
SECRETS = ("telegram_token", "smtp_password", "x_bearer_token", "telegram_chat_id", "sec_contact",
           "ntfy_topic", "smtp_user", "email_to")


def env(name):
    return (os.environ.get(name) or "").strip()


def prepare_config():
    cfg = main.load_config()                       # beim ersten Lauf: Standard-Watchlist
    wl = os.path.join(HERE, "watchlist.json")     # optional: eigene Online-Watchlist
    if os.path.exists(wl):
        with open(wl, encoding="utf-8") as f:
            cfg["entities"] = json.load(f)
    s = cfg["settings"]
    s.update(paused=False, setup_done=True, report_nothing_new=False, email_enabled=False)
    s.setdefault("alarms", {})["paused"] = True    # kein Ton auf dem GitHub-Server
    s["sec_contact"] = env("SEC_CONTACT")
    s["telegram_token"], s["telegram_chat_id"] = env("TELEGRAM_TOKEN"), env("TELEGRAM_CHAT_ID")
    s["telegram_enabled"] = bool(s["telegram_token"] and s["telegram_chat_id"])
    s["ntfy_topic"] = env("NTFY_TOPIC")
    s["ntfy_server"] = env("NTFY_SERVER") or s.get("ntfy_server") or "https://ntfy.sh"
    s["ntfy_enabled"] = bool(s["ntfy_topic"])
    main.save_config(cfg)
    return cfg


def scrub_config():
    """Geheimnisse wieder aus der Datei im Datenordner entfernen, bevor er gespeichert wird."""
    cfg = main.load_config()
    for k in SECRETS:
        if k in cfg["settings"]:
            cfg["settings"][k] = ""
    main.save_config(cfg)


def export(cfg):
    with main.db() as con:
        rows = con.execute("SELECT * FROM hits ORDER BY found_at DESC, published DESC LIMIT ?", (KEEP,)).fetchall()
        states = {r["source_key"]: dict(r) for r in con.execute("SELECT * FROM source_state")}
    hits = []
    for r in rows:
        h = {k: r[k] for k in ("id", "entity_name", "source_label", "title", "link", "published", "summary",
                               "matched", "found_at", "followup", "baseline")}
        try:
            h["extra"] = json.loads(r["extra"] or "{}") or {}
        except ValueError:
            h["extra"] = {}
        hits.append(h)
    srcs = []
    for ent in cfg["entities"]:
        if not ent.get("active"):
            continue
        for src in ent["sources"]:
            if not src.get("enabled", True):
                continue
            key = f"{ent['id']}:{src['id']}"
            st = main.STATUS["source_status"].get(key) or {}
            srcs.append({"entity": ent["name"], "label": src["label"], "ok": st.get("ok", True),
                         "msg": st.get("msg", ""), "last_ok": (states.get(key) or {}).get("last_ok")})
    now = dt.datetime.now(dt.timezone.utc)
    status = {"version": main.VERSION, "checked_utc": now.isoformat(timespec="seconds"),
              "result": main.STATUS["last_result"], "sources": srcs,
              "watchlist": [{"name": e["name"], "keywords": e.get("keywords", [])} for e in cfg["entities"] if e.get("active")],
              "telegram": cfg["settings"]["telegram_enabled"], "ntfy": cfg["settings"]["ntfy_enabled"], "visitors": visitors()}
    for name, data in (("hinweise.json", hits), ("status.json", status)):
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    return len(hits)


def visitors():
    """Eigener Besucherzähler ohne fremden Anbieter: Jede Seite lädt beim Besuch eine 1x1-Pixel-Datei
    aus dem Release „zaehler“, GitHub zählt die Abrufe. Der Gesamtstand liegt zusätzlich im Datenordner.
    So bleibt er erhalten, auch wenn GitHubs Zahl einmal zurückgesetzt wird."""
    path = os.path.join(DATA, "besucher.json")
    try:
        with open(path, encoding="utf-8") as f:
            v = json.load(f)
    except (OSError, ValueError):
        v = {"total": {}, "raw": {}}
    repo = env("GITHUB_REPOSITORY")
    if repo:
        try:
            req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/tags/zaehler",
                                         headers={"Accept": "application/vnd.github+json", "User-Agent": "ARGOS-Online"})
            if env("GH_TOKEN"):
                req.add_header("Authorization", "Bearer " + env("GH_TOKEN"))
            with urllib.request.urlopen(req, timeout=20) as r:
                assets = json.load(r)["assets"]
            for a in assets:
                name, now = a["name"].rsplit(".", 1)[0], int(a["download_count"])
                old = v["raw"].get(name, 0)
                v["total"][name] = v["total"].get(name, 0) + (now - old if now >= old else now)
                v["raw"][name] = now
            with open(path, "w", encoding="utf-8") as f:
                json.dump(v, f, ensure_ascii=False)
        except Exception as e:  # noqa: BLE001 - der Zähler darf die Prüfung nie stören
            print("Besucherzähler nicht erreichbar:", type(e).__name__)
    return v["total"]


if __name__ == "__main__":
    main.init_db()
    cfg = prepare_config()
    try:
        main.run_check("online")
    finally:
        scrub_config()
    n = export(cfg)
    try:  # Protokoll klein halten (der Datenordner wird bei jedem Lauf gespeichert)
        with open(main.LOG_PATH, encoding="utf-8") as f:
            lines = f.readlines()
        if len(lines) > 2000:
            with open(main.LOG_PATH, "w", encoding="utf-8") as f:
                f.writelines(lines[-1500:])
    except OSError:
        pass
    print(f"{main.STATUS['last_result']}  ({n} Hinweise auf der Seite)")
