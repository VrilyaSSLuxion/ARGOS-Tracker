"""Baut den Installer:  python installer\\build.py
Ergebnis: Versionen\\v<VERSION>\\ARGOS-Tracker_v<VERSION>_Setup.exe

Ablauf: Logo → Icon, Programm mit PyInstaller packen (ARGOS-Tracker.exe), als payload.zip in den
Installations-Assistenten (setup.py) einbetten. Braucht: Python, PyInstaller, pywebview, pystray, Pillow, Microsoft Edge.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.join(ROOT, "app")
INST = os.path.join(ROOT, "installer")
VERSION = re.search(r'VERSION = "(\d+)"', open(os.path.join(APP_DIR, "main.py"), encoding="utf-8").read()).group(1)
WORK = os.path.join(tempfile.gettempdir(), f"argos_build_{os.getpid()}")  # jedes Mal frisch
OUT = os.path.join(ROOT, "Versionen", f"v{VERSION}")
EDGE = next(p for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p))
SEP = ";"


def step(t):
    print(f"\n=== {t} ===", flush=True)


def run(cmd, **kw):
    print(" ".join(cmd[:4]), "…", flush=True)
    subprocess.run(cmd, check=True, **kw)


def make_icons():
    step("Icon aus dem Logo")
    from PIL import Image
    svg = os.path.join(APP_DIR, "web", "argos_logo.svg")
    png = os.path.join(tempfile.gettempdir(), f"argos_logo_{os.getpid()}.png")
    url = "file:///" + svg.replace("\\", "/").replace(" ", "%20")
    for attempt in range(3):
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=512,512",
                        "--default-background-color=00000000",
                        f"--user-data-dir={os.path.join(tempfile.gettempdir(), f'argos_edge_{os.getpid()}_{attempt}')}",
                        f"--screenshot={png}", url], capture_output=True, timeout=120)
        if os.path.exists(png):
            break
    if not os.path.exists(png):
        # Rückfall: zuletzt erzeugtes Icon weiterverwenden
        print("Logo konnte nicht neu gerendert werden – nehme installer/argos.ico")
        im = Image.open(os.path.join(INST, "argos.ico"))
        im.size = max(im.ico.sizes())
        im = im.convert("RGBA")
    else:
        im = Image.open(png).convert("RGBA")
    im.save(os.path.join(WORK, "argos.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    im.resize((128, 128), Image.LANCZOS).save(os.path.join(WORK, "argos_128.png"))
    shutil.copy2(os.path.join(WORK, "argos.ico"), os.path.join(INST, "argos.ico"))


def build_app():
    step(f"Programm packen (ARGOS-Tracker.exe, Version {VERSION})")
    data = [(os.path.join(APP_DIR, "web"), "web"), (os.path.join(WORK, "argos.ico"), ".")]
    for f in ("geplant.json", "aehnliche_programme.json", "namen.json"):
        data.append((os.path.join(APP_DIR, f), "."))
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--name", "ARGOS-Tracker",
           "--icon", os.path.join(WORK, "argos.ico"), "--paths", APP_DIR,
           "--distpath", os.path.join(WORK, "dist"), "--workpath", os.path.join(WORK, "build"),
           "--specpath", WORK, "--collect-all", "webview", "--hidden-import", "pystray._win32"]
    for src, dst in data:
        cmd += ["--add-data", f"{src}{SEP}{dst}"]
    run(cmd + [os.path.join(APP_DIR, "desktop.py")])


def make_payload():
    step("Programmdateien zusammenpacken")
    src = os.path.join(WORK, "dist", "ARGOS-Tracker")
    payload = os.path.join(WORK, "payload.zip")
    with zipfile.ZipFile(payload, "w", zipfile.ZIP_DEFLATED) as z:
        for folder, _, files in os.walk(src):
            for f in files:
                full = os.path.join(folder, f)
                z.write(full, os.path.relpath(full, src))
    print(f"payload.zip: {os.path.getsize(payload) / 1e6:.1f} MB")


def build_setup():
    step("Installations-Assistent bauen")
    setup_src = os.path.join(WORK, "setup.py")
    s = open(os.path.join(INST, "setup.py"), encoding="utf-8").read()
    s = re.sub(r'VERSION = "\d+"', f'VERSION = "{VERSION}"', s)
    open(setup_src, "w", encoding="utf-8").write(s)
    name = f"ARGOS-Tracker_v{VERSION}_Setup"
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed", "--name", name,
           "--icon", os.path.join(WORK, "argos.ico"), "--distpath", OUT,
           "--workpath", os.path.join(WORK, "build_setup"), "--specpath", WORK]
    for f in ("payload.zip", "argos.ico", "argos_128.png"):
        cmd += ["--add-data", f"{os.path.join(WORK, f)}{SEP}."]
    run(cmd + [setup_src])
    print("\nFERTIG:", os.path.join(OUT, name + ".exe"))


if __name__ == "__main__":
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    make_icons()
    build_app()
    make_payload()
    build_setup()

