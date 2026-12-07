"""ARGOS-Tracker – Installations-Assistent (wird zu ARGOS-Tracker_vX_Setup.exe gebaut).

Schritte: Willkommen → Installationsordner → Bestandteile → Installieren → Fertig.
Dieselbe Datei dient als Deinstallationsprogramm („Deinstallieren.exe“ im Installationsordner).
"""
import json
import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
import winreg
import zipfile
from tkinter import filedialog, messagebox, ttk

APP = "ARGOS-Tracker"
EXE = "ARGOS-Tracker.exe"
VERSION = "6"
DEFAULT_DIR = r"C:\ARGOS-Tracker"
UNINSTALL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\ARGOS-Tracker"
HERE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))

BG, CARD, LINE, GOLD, TEXT, MUTED, VIOLET = "#09090c", "#14141a", "#6b5418", "#e3b23c", "#ecebf2", "#9a99a8", "#9b4dff"

COMPONENTS = [
    ("app", "ARGOS-Tracker (Programm)", "Das Programm selbst. Wird immer installiert.", True, True),
    ("desktop", "Verknüpfung auf dem Desktop", "Symbol auf dem Desktop zum Starten.", True, False),
    ("startmenu", "Eintrag im Startmenü", "ARGOS-Tracker im Windows-Startmenü.", True, False),
    ("autostart", "Mit Windows starten", "Startet nach dem Hochfahren unsichtbar im Hintergrund (Symbol unten rechts), damit kein Alarm verpasst wird.", True, False),
]


def special_folder(name):
    ps = f"[Environment]::GetFolderPath('{name}')"
    return subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True,
                          creationflags=0x08000000).stdout.strip()


def make_shortcut(lnk, target, args="", workdir="", icon=""):
    os.makedirs(os.path.dirname(lnk), exist_ok=True)
    ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:L);$s.TargetPath=$env:T;$s.Arguments=$env:A;"
          "$s.WorkingDirectory=$env:W;$s.IconLocation=$env:I;$s.Save()")
    env = dict(os.environ, L=lnk, T=target, A=args, W=workdir, I=icon or target)
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], env=env, creationflags=0x08000000, check=True)


def stop_running():
    subprocess.run(["taskkill", "/F", "/IM", EXE], capture_output=True, creationflags=0x08000000)


def shortcut_paths():
    programs = special_folder("Programs")
    return {"desktop": os.path.join(special_folder("Desktop"), f"{APP}.lnk"),
            "startmenu": os.path.join(programs, APP, f"{APP}.lnk"),
            "startmenu_dir": os.path.join(programs, APP),
            "autostart": os.path.join(special_folder("Startup"), f"{APP}.lnk")}


# ------------------------------------------------------------------ Oberfläche

class FramedButton(tk.Frame):
    """Knopf mit deutlichem 2-px-Rand (Gold; ausgegraut = dunkles Gold). Ein Rahmen ringsum statt des
    Windows-Knopfrands, der je nach Zustand grau und unscheinbar aussah."""

    def __init__(self, parent, text, cmd, ghost):
        super().__init__(parent, bg=GOLD, padx=2, pady=2)
        self.ghost = ghost
        self.btn = tk.Button(self, text=text, command=cmd, font=("Segoe UI", 10, "bold"), relief="flat", bd=0,
                             cursor="hand2", highlightthickness=0, padx=16, pady=6,
                             activebackground="#f5cf6a", activeforeground="#141008")
        self.btn.pack()
        self._paint("normal")

    def _paint(self, state):
        on = state != "disabled"
        if self.ghost:
            self.btn.configure(bg=BG, fg=GOLD, disabledforeground="#6f6e78")
        else:
            self.btn.configure(bg=GOLD if on else "#3a3220", fg="#141008", disabledforeground="#8a8478")
        self.configure(bg="#f5cf6a" if (on and not self.ghost) else GOLD if on else "#7a6224")

    def configure(self, **kw):
        if "state" in kw:
            self.btn.configure(state=kw["state"])
            self._paint(kw["state"])
        rest = {k: v for k, v in kw.items() if k in ("text", "command")}
        if rest:
            self.btn.configure(**rest)
        frame_kw = {k: v for k, v in kw.items() if k not in ("state", "text", "command")}
        if frame_kw:
            super().configure(**frame_kw)

    config = configure


class Wizard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP} {VERSION} – Installation")
        self.configure(bg=BG)
        self.geometry("720x500")
        self.resizable(False, False)
        try:
            self.iconbitmap(os.path.join(HERE, "argos.ico"))
        except tk.TclError:
            pass
        self.dir = tk.StringVar(value=self.previous_dir() or DEFAULT_DIR)
        self.sel = {k: tk.BooleanVar(value=d) for k, _, _, d, _ in COMPONENTS}
        self.run_after = tk.BooleanVar(value=True)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Gold.Horizontal.TProgressbar", troughcolor=CARD, background=GOLD, bordercolor=LINE)
        self.logo = None
        try:
            self.logo = tk.PhotoImage(file=os.path.join(HERE, "argos_128.png"))
        except tk.TclError:
            pass
        self.body = tk.Frame(self, bg=BG)
        self.body.pack(fill="both", expand=True, padx=28, pady=(22, 0))
        self.nav = tk.Frame(self, bg=BG)
        self.nav.pack(fill="x", padx=28, pady=18)
        self.back_btn = self.button(self.nav, "◀ Zurück", self.back, ghost=True)
        self.next_btn = self.button(self.nav, "Weiter ▶", self.next)
        self.cancel_btn = self.button(self.nav, "Abbrechen", self.destroy, ghost=True)
        self.cancel_btn.pack(side="left")
        self.next_btn.pack(side="right")
        self.back_btn.pack(side="right", padx=8)
        self.steps = [self.page_welcome, self.page_dir, self.page_components, self.page_install, self.page_done]
        self.i = 0
        self.show()

    # Bausteine
    def button(self, parent, text, cmd, ghost=False):
        return FramedButton(parent, text, cmd, ghost)

    def heading(self, text, sub=""):
        tk.Label(self.body, text=text, bg=BG, fg=GOLD, font=("Segoe UI", 17, "bold"), anchor="w").pack(fill="x")
        if sub:
            tk.Label(self.body, text=sub, bg=BG, fg=MUTED, font=("Segoe UI", 10), anchor="w", justify="left",
                     wraplength=660).pack(fill="x", pady=(4, 14))

    def clear(self):
        for w in self.body.winfo_children():
            w.destroy()

    def show(self):
        self.clear()
        self.steps[self.i]()
        self.back_btn.configure(state="normal" if 0 < self.i < 3 else "disabled")

    def next(self):
        if self.i == 1 and not self.check_dir():
            return
        if self.i == 4:
            self.finish()
            return
        self.i += 1
        self.show()

    def back(self):
        self.i -= 1
        self.show()

    # Seiten
    def page_welcome(self):
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill="x")
        if self.logo:
            tk.Label(row, image=self.logo, bg=BG).pack(side="left", padx=(0, 18))
        box = tk.Frame(row, bg=BG)
        box.pack(side="left", fill="x", expand=True)
        tk.Label(box, text=f"Willkommen bei {APP}", bg=BG, fg=GOLD, font=("Segoe UI", 18, "bold"), anchor="w").pack(fill="x")
        tk.Label(box, text="Augur · Radar · Gold · Omen · Signal", bg=BG, fg=VIOLET, font=("Segoe UI", 11, "bold"),
                 anchor="w").pack(fill="x", pady=(2, 10))
        tk.Label(box, text=("Dieser Assistent installiert den ARGOS-Tracker – dein Frühwarnsystem für öffentliche "
                            "Investitionssignale (Pflichtmitteilungen, SEC-Meldungen, Nachrichten).\n\n"
                            "Im nächsten Schritt wählst du den Installationsordner, danach die Bestandteile. "
                            "Standard: alles wird installiert.\n\nNur öffentliche Daten. Keine Anlageberatung."),
                 bg=BG, fg=TEXT, font=("Segoe UI", 10), justify="left", wraplength=480, anchor="w").pack(fill="x")
        self.next_btn.configure(text="Weiter ▶")

    def page_dir(self):
        self.heading("Installationsordner", "Wohin soll der ARGOS-Tracker installiert werden? Deine Einstellungen und "
                     "Hinweise liegen später im Unterordner „daten“.")
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill="x")
        e = tk.Entry(row, textvariable=self.dir, font=("Segoe UI", 11), bg=CARD, fg=TEXT, insertbackground=GOLD,
                     relief="flat", highlightthickness=1, highlightbackground=LINE, highlightcolor=GOLD)
        e.pack(side="left", fill="x", expand=True, ipady=6)
        self.button(row, "Durchsuchen …", self.browse, ghost=True).pack(side="left", padx=(8, 0))
        tk.Label(self.body, text="Tipp: Der Standard C:\\ARGOS-Tracker funktioniert ohne Administratorrechte.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9), anchor="w").pack(fill="x", pady=(10, 0))

    def browse(self):
        d = filedialog.askdirectory(initialdir=self.dir.get() or "C:\\", title="Installationsordner wählen")
        if d:
            d = os.path.normpath(d)
            if os.path.basename(d).lower() != APP.lower():
                d = os.path.join(d, APP)
            self.dir.set(d)

    def check_dir(self):
        d = self.dir.get().strip()
        if not d or not os.path.isabs(d):
            messagebox.showerror(APP, "Bitte einen vollständigen Ordner angeben, z. B. C:\\ARGOS-Tracker")
            return False
        try:
            os.makedirs(d, exist_ok=True)
            test = os.path.join(d, ".schreibtest")
            open(test, "w").close()
            os.remove(test)
        except OSError:
            messagebox.showerror(APP, "In diesen Ordner kann nicht geschrieben werden. Bitte einen anderen wählen "
                                      "(z. B. C:\\ARGOS-Tracker).")
            return False
        return True

    def page_components(self):
        self.heading("Bestandteile auswählen", "Was soll installiert werden? Standard: alles (empfohlen).")
        for key, label, info, _, required in COMPONENTS:
            f = tk.Frame(self.body, bg=CARD, highlightthickness=1, highlightbackground=LINE)
            f.pack(fill="x", pady=4)
            cb = tk.Checkbutton(f, text=label, variable=self.sel[key], bg=CARD, fg=TEXT, selectcolor=BG,
                                activebackground=CARD, activeforeground=GOLD, font=("Segoe UI", 11, "bold"),
                                anchor="w", state="disabled" if required else "normal")
            cb.pack(fill="x", padx=10, pady=(6, 0))
            tk.Label(f, text=info, bg=CARD, fg=MUTED, font=("Segoe UI", 9), anchor="w", justify="left",
                     wraplength=580).pack(fill="x", padx=36, pady=(0, 6))
        self.next_btn.configure(text="Installieren ▶")

    def page_install(self):
        self.heading("Installation läuft …", f"Ziel: {self.dir.get()}")
        self.bar = ttk.Progressbar(self.body, style="Gold.Horizontal.TProgressbar", length=640, mode="determinate")
        self.bar.pack(fill="x", pady=8)
        self.status = tk.Label(self.body, text="", bg=BG, fg=MUTED, font=("Segoe UI", 9), anchor="w")
        self.status.pack(fill="x")
        self.next_btn.configure(state="disabled")
        self.cancel_btn.configure(state="disabled")
        threading.Thread(target=self.install, daemon=True).start()

    def page_done(self):
        self.heading("Installation abgeschlossen", f"{APP} ist installiert in: {self.dir.get()}")
        tk.Label(self.body, text=("Beim ersten Start merkt sich das Programm nur den aktuellen Stand der Quellen. "
                                  "Alarme kommen ab der nächsten neuen Meldung.\n\nSchließen (X) blendet das Fenster "
                                  "nur aus – die Überwachung läuft unten rechts neben der Uhr weiter."),
                 bg=BG, fg=TEXT, font=("Segoe UI", 10), justify="left", wraplength=660, anchor="w").pack(fill="x")
        tk.Checkbutton(self.body, text=f"{APP} jetzt starten", variable=self.run_after, bg=BG, fg=GOLD,
                       selectcolor=BG, activebackground=BG, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=14)
        self.next_btn.configure(text="Fertigstellen", state="normal")
        self.cancel_btn.configure(state="disabled")

    # Arbeit
    def set_status(self, text, value):
        self.after(0, lambda: (self.status.configure(text=text), self.bar.configure(value=value)))

    def install(self):
        try:
            d = self.dir.get().strip()
            self.set_status("Laufendes Programm wird beendet …", 3)
            stop_running()
            payload = os.path.join(HERE, "payload.zip")
            with zipfile.ZipFile(payload) as z:
                names = z.namelist()
                for n, name in enumerate(names, 1):
                    z.extract(name, d)
                    if n % 25 == 0 or n == len(names):
                        self.set_status(f"Dateien kopieren … {n}/{len(names)}", 5 + 75 * n / len(names))
            self.set_status("Deinstallationsprogramm …", 82)
            shutil.copy2(sys.executable, os.path.join(d, "Deinstallieren.exe"))
            exe = os.path.join(d, EXE)
            paths = shortcut_paths()
            chosen = {k: v.get() for k, v in self.sel.items()}
            self.set_status("Verknüpfungen …", 88)
            for key in ("desktop", "startmenu", "autostart"):
                if os.path.exists(paths[key]):
                    os.remove(paths[key])
            if chosen["desktop"]:
                make_shortcut(paths["desktop"], exe, "", d)
            if chosen["startmenu"]:
                make_shortcut(paths["startmenu"], exe, "", d)
                make_shortcut(os.path.join(paths["startmenu_dir"], f"{APP} deinstallieren.lnk"),
                              os.path.join(d, "Deinstallieren.exe"), "--uninstall", d, exe)
            if chosen["autostart"]:
                make_shortcut(paths["autostart"], exe, "--hintergrund", d)
            self.set_status("In Windows eintragen (Apps & Features) …", 95)
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY) as k:
                for name, val in (("DisplayName", APP), ("DisplayVersion", VERSION), ("Publisher", "VrilyaSS"),
                                  ("DisplayIcon", exe), ("InstallLocation", d),
                                  ("UninstallString", f'"{os.path.join(d, "Deinstallieren.exe")}" --uninstall')):
                    winreg.SetValueEx(k, name, 0, winreg.REG_SZ, val)
                winreg.SetValueEx(k, "NoModify", 0, winreg.REG_DWORD, 1)
                winreg.SetValueEx(k, "NoRepair", 0, winreg.REG_DWORD, 1)
                winreg.SetValueEx(k, "Components", 0, winreg.REG_SZ, json.dumps(chosen))
            self.set_status("Fertig.", 100)
            self.after(400, lambda: (setattr(self, "i", 4), self.show()))
        except Exception as e:  # noqa: BLE001
            self.after(0, lambda: messagebox.showerror(APP, f"Die Installation ist fehlgeschlagen:\n{e}"))
            self.after(0, self.destroy)

    def finish(self):
        if self.run_after.get():
            exe = os.path.join(self.dir.get().strip(), EXE)
            subprocess.Popen([exe], cwd=os.path.dirname(exe), creationflags=0x00000008)
        self.destroy()

    @staticmethod
    def previous_dir():
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY) as k:
                return winreg.QueryValueEx(k, "InstallLocation")[0]
        except OSError:
            return ""


# ------------------------------------------------------------------ Deinstallation

def uninstall():
    root = tk.Tk()
    root.withdraw()
    d = os.path.dirname(sys.executable)
    if not messagebox.askyesno(APP, f"{APP} wirklich deinstallieren?\n\nOrdner: {d}"):
        return
    keep = not messagebox.askyesno(APP, "Auch deine Einstellungen und gespeicherten Hinweise (Ordner „daten“) löschen?\n\n"
                                        "Nein = behalten (empfohlen, falls du später neu installierst).")
    stop_running()
    for p in shortcut_paths().values():
        try:
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
        except OSError:
            pass
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, UNINSTALL_KEY)
    except OSError:
        pass
    for name in os.listdir(d):
        p = os.path.join(d, name)
        if name in ("Deinstallieren.exe",) or (keep and name == "daten"):
            continue
        try:
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
        except OSError:
            pass
    # sich selbst (und den Ordner, falls leer) nach dem Beenden löschen
    cmd = f'ping 127.0.0.1 -n 3 >nul & del /f /q "{sys.executable}" & rmdir "{d}"'
    subprocess.Popen(["cmd", "/c", cmd], creationflags=0x08000000)
    messagebox.showinfo(APP, f"{APP} wurde deinstalliert." + ("\nDer Ordner „daten“ wurde behalten." if keep else ""))


if __name__ == "__main__":
    if "--uninstall" in sys.argv or os.path.basename(sys.executable).lower().startswith("deinstall"):
        uninstall()
    else:
        Wizard().mainloop()
