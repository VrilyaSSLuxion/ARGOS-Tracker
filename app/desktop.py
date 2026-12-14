"""ARGOS-Tracker als Windows-Programm: eigenes Fenster mit Titelleiste (wie ABEM Vault), Leiste über der Taskleiste
und Symbol unten rechts.

Start:  ARGOS-Tracker.exe               -> Fenster öffnet sich
        ARGOS-Tracker.exe --hintergrund -> nur Leiste + Symbol unten rechts (für den Autostart)
Schließen (X) blendet das Fenster nur aus – die Überwachung läuft weiter. Ganz beenden: Symbol unten rechts → Beenden.
"""
import json
import os
import sys
import threading
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appbar  # noqa: E402
import main  # noqa: E402

appbar.set_dpi_aware()
import webview  # noqa: E402

URL = f"http://{main.HOST}:{main.PORT}/?desktop=1"
URL_BAR = f"http://{main.HOST}:{main.PORT}/bar"
# Eindeutige Fenstertitel (das Symbol unten rechts legt intern ein unsichtbares Fenster „ARGOS-Tracker“ an)
MAIN_TITLE, BAR_TITLE, TIP_TITLE = "ARGOS-Tracker · Einstellungen", "ARGOS-Leiste", "ARGOS-Info"
BAR_HEIGHTS = {"klein": 44, "normal": 64, "gross": 92}
BAR_MINI = 28        # eingeklappt: eine schmale Zeile
BAR_LINE = 5         # automatisch ausgeblendet: nur eine dünne Goldlinie
BAR_DEFAULTS = main.default_config()["settings"]["bar"]

window = bar_window = tip_window = None
tray = None
bar = appbar.AppBar()
STATE = {"key": None, "hidden_line": False, "left_at": None, "fullscreen": False, "reorder": False}

TIP_HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#0d0d11;color:#e8e6e3;font:13.5px/1.45 'Segoe UI',Arial,sans-serif;overflow:hidden;user-select:none}
#t{border:1.5px solid #d4a017;border-radius:10px;padding:10px 13px;white-space:pre-line;height:100vh;box-sizing:border-box}
</style></head><body><div id="t"></div><script>window.setTip=t=>{document.getElementById('t').textContent=t}</script></body></html>"""


def hwnd_of(title):
    for _ in range(25):
        h = appbar.find_window(title)
        if h:
            return h
        time.sleep(0.2)
    return None


# ------------------------------------------------------------------ Leiste über der Taskleiste

def bar_settings():
    b = dict(BAR_DEFAULTS)
    b.update(main.load_config()["settings"].get("bar") or {})
    return b


def bar_height(b):
    if b.get("collapsed"):
        return BAR_MINI
    if b.get("height") == "eigen":
        return max(30, min(200, int(b.get("custom_height") or 62)))
    return BAR_HEIGHTS.get(b.get("height"), 62)


def apply_bar(force=False):
    b = bar_settings()
    key = json.dumps(b, sort_keys=True) + str(STATE["hidden_line"]) + str(STATE["fullscreen"])
    if not force and key == STATE["key"]:
        return
    STATE["key"] = key
    if not bar_window:
        return
    if not b["visible"]:
        bar.remove()
        bar_window.hide()
        return
    bar_window.show()
    hwnd = hwnd_of(BAR_TITLE)
    if not hwnd:
        return
    appbar.make_toolwindow(hwnd)
    tf = float(b.get("text_font") or 14)
    need = (900 if b.get("collapsed") else 1350) * tf / 13
    auto = bool(b.get("auto_hide"))
    h = BAR_LINE if (auto and STATE["hidden_line"]) else bar_height(b)
    # Automatisch ausblenden: kein Platz reservieren (wie bei der Taskleiste mit „automatisch ausblenden“)
    bar.place(hwnd, h, b["edge"], b["layout"], int(b["compact_width"]), bool(b["reserve"]) and not auto,
              bool(b["on_top"]) and not STATE["fullscreen"], content_css_width=need)


def set_bar(**changes):
    cfg = main.load_config()
    cfg["settings"].setdefault("bar", dict(BAR_DEFAULTS)).update(changes)
    main.save_config(cfg)
    apply_bar()


def reorder_bar():
    """„Jetzt neu einreihen“: ab- und wieder anmelden → die ARGOS-Leiste sitzt danach über allen anderen Leisten."""
    bar.reregister()
    time.sleep(0.6)
    apply_bar(force=True)


def bar_watcher():
    """Übernimmt Einstellungen, blendet automatisch aus/ein und tritt bei Vollbild-Programmen zurück."""
    time.sleep(1.5)
    b = bar_settings()
    # Autostart + „über anderen Leisten“: kurz warten, damit z. B. die ABEM-Vault-Leiste zuerst ihren Platz bekommt
    if "--hintergrund" in sys.argv and b.get("order", "ueber") == "ueber":
        time.sleep(8)
    apply_bar(force=True)
    tick = 0
    while True:
        time.sleep(0.15)
        tick += 1
        try:
            b = bar_settings() if tick % 10 == 0 else b
            hwnd = appbar.find_window(BAR_TITLE)
            if b.get("visible") and hwnd:
                # Vollbild (Video, Spiel): Leiste tritt zurück
                fs = bool(b.get("hide_fullscreen", True)) and appbar.foreground_is_fullscreen(
                    own=tuple(h for h in (hwnd, appbar.find_window(MAIN_TITLE)) if h))
                if fs != STATE["fullscreen"]:
                    STATE["fullscreen"] = fs
                    appbar.set_topmost(hwnd, not fs and b.get("on_top", True))
                # Automatisch ausblenden wie die Taskleiste
                if b.get("auto_hide") and not b.get("collapsed"):
                    x, y = appbar.cursor_pos()
                    r = appbar.window_rect(hwnd)
                    inside = r.left - 2 <= x <= r.right + 2 and r.top - 2 <= y <= r.bottom + 2
                    if inside:
                        STATE["left_at"] = None
                        if STATE["hidden_line"]:
                            STATE["hidden_line"] = False
                            apply_bar()
                    elif not STATE["hidden_line"]:
                        STATE["left_at"] = STATE["left_at"] or time.time()
                        if time.time() - STATE["left_at"] >= float(b.get("auto_hide_delay") or 1):
                            STATE["hidden_line"] = True
                            STATE["left_at"] = None
                            hide_tip()
                            apply_bar()
                elif STATE["hidden_line"]:
                    STATE["hidden_line"] = False
            if tick % 13 == 0:
                apply_bar()
            # v14: Fenster, die unter der Leiste liegen, darüber schieben (Windows macht das nur bei maximierten)
            if (tick % 7 == 0 and hwnd and b.get("visible") and b.get("reserve", True) and b.get("fit_windows", True)
                    and not b.get("auto_hide") and not STATE["fullscreen"]):
                own = tuple(h for h in (appbar.find_window(MAIN_TITLE), appbar.find_window(TIP_TITLE)) if h)
                appbar.fit_windows(hwnd, own, top_edge=b.get("edge") == "oben")
        except Exception:  # noqa: BLE001
            main.log("Leiste: " + main.traceback.format_exc())
            time.sleep(2)


# ------------------------------------------------------------------ großer Info-Kasten über der Leiste (wie Vault)

def show_tip(text, x_css=0):
    if os.environ.get("ARGOS_DEBUG"):
        main.log(f"Info-Kasten angefordert: {text[:40]!r} x={x_css}")
    try:
        _show_tip(text, x_css)
    except Exception:  # noqa: BLE001
        main.log("Info-Kasten: " + main.traceback.format_exc())


def _show_tip(text, x_css=0):
    if not tip_window or not text:
        return
    bh = appbar.find_window(BAR_TITLE)
    th = appbar.find_window(TIP_TITLE)
    if not bh or not th:
        return
    scale = appbar.dpi_scale(bh)
    r = appbar.window_rect(bh)
    lines = sum(max(1, len(p) // 52 + 1) for p in text.split("\n"))
    w, h = int(400 * scale), int((24 + 20 * lines) * scale)
    x = max(r.left, min(r.left + int(float(x_css) * scale) - w // 2, r.right - w))
    edge_top = bar_settings().get("edge") == "oben"
    y = r.bottom + 6 if edge_top else r.top - h - 6
    if not STATE.get("tip_shown"):
        tip_window.show()                 # beim ersten Mal über pywebview zeigen, damit der Inhalt gezeichnet wird
        STATE["tip_shown"] = True
    tip_window.evaluate_js(f"document.getElementById('t').textContent={json.dumps(text)}")
    appbar.show_noactivate(th, x, y, w, h)


def hide_tip():
    th = appbar.find_window(TIP_TITLE)
    if th:
        appbar.hide_window(th)


class BarApi:
    """Wird aus der Leiste (JavaScript) aufgerufen."""

    def open_main(self, tab="hits"):
        show_window()
        if window:
            window.evaluate_js(f"window.showTab && showTab({tab!r})")

    def hide_bar(self):
        set_bar(visible=False)

    def collapse(self, collapsed=True):
        """Einklappen wie bei der Vault: Mini-Leiste oder ganz ausblenden (Einstellung „Beim Einklappen“)."""
        b = bar_settings()
        if collapsed and b.get("collapse_mode") == "tray":
            set_bar(visible=False, collapsed=False)
        else:
            set_bar(collapsed=bool(collapsed))

    def tip(self, text, x_css=0):
        show_tip(text, x_css)

    def tip_hide(self):
        hide_tip()


# ------------------------------------------------------------------ Programmfenster

class Api:
    """Wird aus der Titelleiste (JavaScript) aufgerufen."""

    def __init__(self):
        self._max = False
        self._top = False

    def minimize(self):
        window.minimize()

    def toggle_max(self):
        if self._max:
            window.restore()
        else:
            window.maximize()
        self._max = not self._max
        return self._max

    def drag(self, what="move"):
        """Fenster an der Titelleiste verschieben bzw. am Rand in der Größe ändern – wie bei der ABEM Vault."""
        h = appbar.find_window(MAIN_TITLE)
        if not h:
            return
        if self._max:                     # aus maximiert heraus ziehen: erst auf normale Größe
            if what != "move":
                return
            window.restore()
            self._max = False
            time.sleep(0.15)
        threading.Thread(target=appbar.native_drag, args=(h, what), daemon=True).start()

    def close(self):
        window.hide()  # Überwachung läuft weiter, Symbol bleibt unten rechts
        try:
            tray.notify("Der ARGOS-Tracker läuft im Hintergrund weiter. Öffnen oder Beenden: Symbol hier unten rechts.",
                        "ARGOS-Tracker läuft weiter")
        except Exception:  # noqa: BLE001
            pass

    def toggle_top(self):
        self._top = not self._top
        window.on_top = self._top
        return self._top

    def quit(self):
        quit_app()


def show_window():
    if window:
        window.show()
        window.restore()


def quit_app(*_):
    bar.remove()  # reservierten Platz an Windows zurückgeben
    try:
        urllib.request.urlopen(urllib.request.Request(
            f"http://{main.HOST}:{main.PORT}/api/shutdown", data=b"{}", method="POST"), timeout=2)
    except Exception:  # noqa: BLE001
        pass
    os._exit(0)


def check_now(*_):
    try:
        urllib.request.urlopen(urllib.request.Request(
            f"http://{main.HOST}:{main.PORT}/api/check-now", data=b"{}", method="POST"), timeout=5)
    except Exception:  # noqa: BLE001
        pass


def icon_image():
    from PIL import Image
    here = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    for p in (os.path.join(here, "argos.ico"), os.path.join(here, "web", "argos.ico")):
        if os.path.exists(p):
            return Image.open(p)
    return Image.new("RGB", (64, 64), (212, 160, 23))


def run_tray():
    global tray
    import pystray
    tray = pystray.Icon("ARGOS-Tracker", icon_image(), "ARGOS-Tracker – Überwachung läuft", menu=pystray.Menu(
        pystray.MenuItem("Öffnen", lambda *_: show_window(), default=True),
        pystray.MenuItem("Jetzt prüfen", check_now),
        pystray.MenuItem("Alarm stoppen", lambda *_: main.stop_alarm()),
        pystray.MenuItem("Leiste ein/aus", lambda *_: set_bar(visible=not bar_settings()["visible"])),
        pystray.MenuItem("Leiste über andere Leisten setzen", lambda *_: reorder_bar()),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Beenden", quit_app),
    ))
    tray.run()


def play_alarm(payload):
    """Alarm im Fenster abspielen (auch wenn es ausgeblendet ist) + Windows-Meldung."""
    if window:
        window.evaluate_js(f"window.argosAlarm && argosAlarm({json.dumps(payload)})")
    if payload.get("message") and tray:
        try:
            tray.notify(payload.get("detail") or " ", payload["message"])
        except Exception:  # noqa: BLE001
            pass


def stop_alarm_ui():
    if window:
        window.evaluate_js("window.argosStop && argosStop()")


def start_size():
    """So groß öffnen, dass links alle Reiter ohne Bildlauf Platz haben (wie die Vault)."""
    try:
        wa = appbar.work_area()
        scale = 1.0
        h = int((wa.bottom - wa.top) / scale) - 40
        w = int((wa.right - wa.left) / scale) - 80
        return min(1340, w), max(700, min(1170, h))
    except Exception:  # noqa: BLE001
        return 1300, 980


def run():
    global window, bar_window, tip_window
    import atexit
    atexit.register(bar.remove)
    # Töne ohne vorherigen Klick abspielen dürfen (sonst blockiert der eingebaute Browser den Alarm)
    os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = "--autoplay-policy=no-user-gesture-required"
    main.ALARM_HOOK = play_alarm
    main.ALARM_STOP_HOOK = stop_alarm_ui
    main.SHOW_HOOK = show_window
    main.SHUTDOWN_HOOK = bar.remove
    main.REORDER_HOOK = lambda: threading.Thread(target=reorder_bar, daemon=True).start()
    if not main.start_backend():
        # Läuft schon: dort nur das Fenster zeigen, keine zweite Leiste/kein zweites Symbol
        try:
            urllib.request.urlopen(urllib.request.Request(
                f"http://{main.HOST}:{main.PORT}/api/show-window", data=b"{}", method="POST"), timeout=3)
        except Exception:  # noqa: BLE001
            pass
        os._exit(0)
    threading.Thread(target=run_tray, daemon=True).start()
    hidden = "--hintergrund" in sys.argv
    w, h = start_size()
    window = webview.create_window(MAIN_TITLE, URL, js_api=Api(), frameless=True, easy_drag=False, resizable=True,
                                   width=w, height=h, min_size=(820, 560), hidden=hidden, background_color="#16161b")
    window.events.closing += lambda: False if window.hide() is None else False  # X der Taskleiste: nur ausblenden
    bar_window = webview.create_window(BAR_TITLE, URL_BAR, js_api=BarApi(), frameless=True, easy_drag=False,
                                       on_top=True, width=1200, height=62, min_size=(200, 4), hidden=True, focus=False,
                                       transparent=False, background_color="#16161b")
    bar_window.events.closing += lambda: False if set_bar(visible=False) is None else False
    tip_window = webview.create_window(TIP_TITLE, html=TIP_HTML, frameless=True, easy_drag=False, on_top=True,
                                       width=400, height=80, min_size=(100, 30), hidden=True, focus=False,
                                       background_color="#0d0d11")

    def after_start():
        threading.Thread(target=bar_watcher, daemon=True).start()
        th = hwnd_of(TIP_TITLE)
        if th:
            appbar.make_toolwindow(th)

    webview.start(func=after_start, private_mode=False, storage_path=os.path.join(main.DATA_DIR, "fenster"))


if __name__ == "__main__":
    run()
