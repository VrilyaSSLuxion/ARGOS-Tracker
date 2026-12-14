"""Leiste über der Windows-Taskleiste: Platz reservieren (wie die Taskleiste selbst / ABEM Vault).

Nutzt die Windows-Funktion SHAppBarMessage. Mit „Platz reservieren“ hält Windows den Streifen frei,
maximierte Fenster gehen dann nicht mehr darüber.
"""
import ctypes
from ctypes import wintypes

user32 = ctypes.windll.user32
shell32 = ctypes.windll.shell32
# Typen festlegen (wichtig unter 64-Bit-Windows, sonst werden Fenster-Handles abgeschnitten)
user32.FindWindowW.restype = wintypes.HWND
user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                wintypes.UINT]
user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
user32.GetDpiForWindow.argtypes = [wintypes.HWND]
shell32.SHAppBarMessage.restype = ctypes.c_size_t

ABM_NEW, ABM_REMOVE, ABM_QUERYPOS, ABM_SETPOS = 0, 1, 2, 3
ABE_TOP, ABE_BOTTOM = 1, 3
GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW, WS_EX_APPWINDOW, WS_EX_NOACTIVATE = 0x80, 0x40000, 0x08000000
HWND_TOPMOST, HWND_NOTOPMOST = -1, -2
SWP_NOACTIVATE, SWP_SHOWWINDOW = 0x10, 0x40
SPI_GETWORKAREA = 0x30


class APPBARDATA(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("hWnd", wintypes.HWND), ("uCallbackMessage", wintypes.UINT),
                ("uEdge", wintypes.UINT), ("rc", wintypes.RECT), ("lParam", wintypes.LPARAM)]


def set_dpi_aware():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:  # noqa: BLE001
        try:
            user32.SetProcessDPIAware()
        except Exception:  # noqa: BLE001
            pass


def find_window(title):
    """Sucht ein Fenster mit diesem Titel – nur in DIESEM Programm (nicht z. B. in einer zweiten installierten Version)."""
    import os as _os
    pid = _os.getpid()
    found = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def cb(h, _):
        q = wintypes.DWORD()
        user32.GetWindowThreadProcessId(h, ctypes.byref(q))
        if q.value == pid:
            b = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(h, b, 256)
            if b.value == title:
                found.append(h)
                return False
        return True

    user32.EnumWindows(cb, 0)
    return found[0] if found else None


def dpi_scale(hwnd):
    try:
        return user32.GetDpiForWindow(hwnd) / 96.0
    except Exception:  # noqa: BLE001
        return 1.0


def make_toolwindow(hwnd):
    """Nicht in der Taskleiste und nicht bei Alt+Tab anzeigen."""
    style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, (style | WS_EX_TOOLWINDOW) & ~WS_EX_APPWINDOW)


# ------------------------------------------------------------------ Fenster verschieben / Größe ändern (rahmenlose Fenster)

WM_NCLBUTTONDOWN = 0xA1
HT = {"move": 2, "left": 10, "right": 11, "top": 12, "topleft": 13, "topright": 14, "bottom": 15,
      "bottomleft": 16, "bottomright": 17}
user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
user32.MonitorFromWindow.restype = wintypes.HMONITOR


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT),
                ("dwFlags", wintypes.DWORD)]


user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(MONITORINFO)]


def native_drag(hwnd, what="move", min_w=820, min_h=560):
    """Verschieben (Titelleiste) bzw. Größe ändern (Rand/Ecke): Solange die linke Maustaste gedrückt ist,
    folgt das Fenster der Maus. (Der eingebaute Browser hält die Maus fest, deshalb nicht über Windows-Nachrichten.)"""
    import time as _t
    r = window_rect(hwnd)
    x0, y0 = cursor_pos()
    L, T, R, B = r.left, r.top, r.right, r.bottom
    while user32.GetAsyncKeyState(0x01) & 0x8000:
        x, y = cursor_pos()
        dx, dy = x - x0, y - y0
        nl, nt, nr, nb = L, T, R, B
        if what == "move":
            nl, nt, nr, nb = L + dx, T + dy, R + dx, B + dy
        else:
            if "left" in what:
                nl = min(L + dx, R - min_w)
            if "right" in what:
                nr = max(R + dx, L + min_w)
            if "top" in what:
                nt = min(T + dy, B - min_h)
            if "bottom" in what:
                nb = max(B + dy, T + min_h)
        user32.SetWindowPos(hwnd, None, nl, nt, nr - nl, nb - nt, 0x0004 | SWP_NOACTIVATE)   # SWP_NOZORDER
        _t.sleep(0.012)


def window_rect(hwnd):
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    return r


def cursor_pos():
    p = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(p))
    return p.x, p.y


def work_area():
    wa = wintypes.RECT()
    user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(wa), 0)
    return wa


def foreground_is_fullscreen(own=()):
    """True, wenn gerade ein anderes Programm im Vollbild läuft (Video, Spiel, Präsentation)."""
    fg = user32.GetForegroundWindow()
    if not fg or fg in own:
        return False
    cls = ctypes.create_unicode_buffer(64)
    user32.GetClassNameW(fg, cls, 64)
    if cls.value in ("Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd"):
        return False
    r = window_rect(fg)
    mi = MONITORINFO()
    mi.cbSize = ctypes.sizeof(MONITORINFO)
    user32.GetMonitorInfoW(user32.MonitorFromWindow(fg, 2), ctypes.byref(mi))
    m = mi.rcMonitor
    return r.left <= m.left and r.top <= m.top and r.right >= m.right and r.bottom >= m.bottom


def set_topmost(hwnd, on):
    user32.SetWindowPos(hwnd, HWND_TOPMOST if on else HWND_NOTOPMOST, 0, 0, 0, 0, 0x0001 | 0x0002 | SWP_NOACTIVATE)


def show_noactivate(hwnd, x, y, w, h):
    user32.SetWindowPos(hwnd, HWND_TOPMOST, x, y, w, h, SWP_NOACTIVATE | SWP_SHOWWINDOW)


def hide_window(hwnd):
    user32.ShowWindow(hwnd, 0)


class AppBar:
    def __init__(self):
        self.hwnd = None
        self.registered = False

    def _abd(self):
        abd = APPBARDATA()
        abd.cbSize = ctypes.sizeof(APPBARDATA)
        abd.hWnd = self.hwnd
        return abd

    def remove(self):
        if self.registered and self.hwnd:
            shell32.SHAppBarMessage(ABM_REMOVE, ctypes.byref(self._abd()))
        self.registered = False

    def reregister(self):
        """Neu bei Windows anmelden: die Leiste reiht sich dann über allen anderen Leisten ein."""
        self.remove()

    def place(self, hwnd, height_css, edge="unten", layout="auto", compact_pct=70, reserve=True, on_top=True,
              content_css_width=1400, reserve_css=None):
        """Positioniert die Leiste. height_css/content_css_width in CSS-Pixeln (werden mit der DPI skaliert)."""
        self.hwnd = hwnd
        scale = dpi_scale(hwnd)
        h = int(round(height_css * scale))
        sw, sh = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
        top_edge = edge == "oben"

        if reserve:
            abd = self._abd()
            if not self.registered:
                abd.uCallbackMessage = user32.RegisterWindowMessageW("ARGOSAppBar")
                shell32.SHAppBarMessage(ABM_NEW, ctypes.byref(abd))
                self.registered = True
            abd.uEdge = ABE_TOP if top_edge else ABE_BOTTOM
            abd.rc = wintypes.RECT(0, 0 if top_edge else sh - h, sw, h if top_edge else sh)
            shell32.SHAppBarMessage(ABM_QUERYPOS, ctypes.byref(abd))   # Windows schiebt über die Taskleiste
            if top_edge:
                abd.rc.bottom = abd.rc.top + h
            else:
                abd.rc.top = abd.rc.bottom - h
            shell32.SHAppBarMessage(ABM_SETPOS, ctypes.byref(abd))
            rc = abd.rc
            x0, y0, x1 = rc.left, rc.top, rc.right
        else:
            self.remove()
            wa = wintypes.RECT()
            user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(wa), 0)
            x0, x1 = wa.left, wa.right
            y0 = wa.top if top_edge else wa.bottom - h

        full_w = x1 - x0
        need = int(content_css_width * scale)
        if layout == "fuellen":
            w = full_w
        elif layout == "kompakt-mitte":
            w = min(full_w, max(need, int(full_w * 0.5)))
        else:  # auto: auf sehr breiten Bildschirmen kompakt mittig
            w = full_w if need > full_w * compact_pct / 100 else max(need, int(full_w * 0.55))
        x = x0 + (full_w - w) // 2
        user32.SetWindowPos(hwnd, HWND_TOPMOST if on_top else HWND_NOTOPMOST, x, y0, w, h,
                            SWP_NOACTIVATE | SWP_SHOWWINDOW)


# ------------------------------------------------------------------ v14: andere Fenster anpassen
# Windows rückt nur MAXIMIERTE Fenster über eine reservierte Leiste. Eingerastete (Win + Pfeil)
# oder von Hand große Fenster (z. B. TradingView) bleiben darunter. Diese Fenster werden hier
# so verkleinert/verschoben, dass ihre Unterkante (bzw. Oberkante) an der Leiste endet.

class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT),
                ("dwFlags", wintypes.DWORD)]


_dwm = ctypes.windll.dwmapi
user32.MonitorFromWindow.restype = wintypes.HMONITOR
user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(MONITORINFO)]
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetWindow.restype = wintypes.HWND
user32.GetWindow.argtypes = [wintypes.HWND, wintypes.UINT]
user32.IsIconic.argtypes = user32.IsZoomed.argtypes = user32.IsWindowVisible.argtypes = [wintypes.HWND]
_dwm.DwmGetWindowAttribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
GWL_STYLE, WS_THICKFRAME, WS_CAPTION, GW_OWNER = -16, 0x40000, 0xC00000, 4
DWMWA_EXTENDED_FRAME_BOUNDS, DWMWA_CLOAKED = 9, 14
MIN_H = 200          # kleiner wird kein Fenster gemacht – stattdessen nach oben geschoben


def monitor_info(hwnd):
    mi = MONITORINFO()
    mi.cbSize = ctypes.sizeof(MONITORINFO)
    user32.GetMonitorInfoW(user32.MonitorFromWindow(hwnd, 2), ctypes.byref(mi))
    return mi


def _frame(hwnd):
    """Sichtbarer Rahmen ohne die unsichtbaren Ränder von Windows 10/11."""
    r = wintypes.RECT()
    if _dwm.DwmGetWindowAttribute(hwnd, DWMWA_EXTENDED_FRAME_BOUNDS, ctypes.byref(r), ctypes.sizeof(r)) != 0:
        user32.GetWindowRect(hwnd, ctypes.byref(r))
    return r


def _cloaked(hwnd):
    v = wintypes.DWORD()
    return _dwm.DwmGetWindowAttribute(hwnd, DWMWA_CLOAKED, ctypes.byref(v), ctypes.sizeof(v)) == 0 and v.value != 0


def fit_windows(bar_hwnd, own=(), top_edge=False):
    """Schiebt sichtbare Fenster auf dem Bildschirm der Leiste aus dem reservierten Streifen.
    Gibt die Anzahl angepasster Fenster zurück. Nicht während die linke Maustaste gedrückt ist
    (sonst würde ein Fenster beim Ziehen „festgehalten“)."""
    if user32.GetAsyncKeyState(0x01) & 0x8000:
        return 0
    mi = monitor_info(bar_hwnd)
    wa, mon = mi.rcWork, mi.rcMonitor
    bar_mon = user32.MonitorFromWindow(bar_hwnd, 2)
    skip = {bar_hwnd, *own}
    found = []

    def cb(h, _):
        if h in skip or not user32.IsWindowVisible(h) or user32.IsIconic(h) or user32.GetWindow(h, GW_OWNER):
            return True
        ex, st = user32.GetWindowLongW(h, GWL_EXSTYLE), user32.GetWindowLongW(h, GWL_STYLE)
        if ex & (WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE) or not st & (WS_THICKFRAME | WS_CAPTION) or _cloaked(h):
            return True
        if user32.MonitorFromWindow(h, 2) != bar_mon:
            return True
        found.append(h)
        return True

    user32.EnumWindows(ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)(cb), 0)
    fixed = 0
    for h in found:
        f, r = _frame(h), wintypes.RECT()
        user32.GetWindowRect(h, ctypes.byref(r))
        if (f.left, f.top, f.right, f.bottom) == (mon.left, mon.top, mon.right, mon.bottom):
            continue                                   # Vollbild (Video, Spiel): nicht anfassen
        top, bottom = f.top, f.bottom
        if not top_edge and bottom > wa.bottom and top < wa.bottom:
            bottom = wa.bottom
            if bottom - top < MIN_H:                   # zu klein → stattdessen nach oben schieben
                top, bottom = max(wa.top, wa.bottom - (f.bottom - f.top)), wa.bottom
        elif top_edge and top < wa.top and bottom > wa.top:
            top = wa.top
            if bottom - top < MIN_H:
                top, bottom = wa.top, min(wa.bottom, wa.top + (f.bottom - f.top))
        else:
            continue
        # unsichtbare Ränder wieder dazurechnen
        nt, nb = top - (f.top - r.top), bottom + (r.bottom - f.bottom)
        if user32.SetWindowPos(h, None, r.left, nt, r.right - r.left, nb - nt, 0x0004 | 0x0200 | SWP_NOACTIVATE):
            fixed += 1
    return fixed
