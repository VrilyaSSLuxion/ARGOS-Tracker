"""Alarmtöne am PC. Die Töne werden beim ersten Start als WAV-Dateien erzeugt (keine Downloads)."""
import math
import os
import struct
import threading
import wave

RATE = 22050

# Name -> Liste von (Frequenz Hz oder 0 = Pause, Dauer s, Hüllkurve)
SOUNDS = {
    "gong": ("Gong (tief, edel)", [((196, 392, 588), 2.2, "bell")]),
    "glocke": ("Glocke (hell)", [((880, 1760, 2640), 1.2, "bell")]),
    "doppelglocke": ("Doppel-Glocke", [((988, 1976), .5, "bell"), (0, .08, ""), ((1319, 2638), .9, "bell")]),
    "kasse": ("Kasse – Kling-Kling", [((1568, 3136), .18, "bell"), (0, .04, ""), ((2093, 4186), .7, "bell")]),
    "fanfare": ("Fanfare (Börsen-Erfolg)", [((523,), .14, "flat"), ((659,), .14, "flat"), ((784,), .14, "flat"),
                                             ((1047,), .55, "flat")]),
    "sirene": ("Sirene (sehr auffällig)", [("sweep", 1.6, "flat")]),
    "piep": ("Piep-Piep-Piep", [((1200,), .12, "flat"), (0, .08, ""), ((1200,), .12, "flat"), (0, .08, ""),
                               ((1200,), .12, "flat")]),
    "sonar": ("Sonar / Radar", [((1046,), .9, "ping"), (0, .3, ""), ((1046,), .9, "ping")]),
    "sanft": ("Sanfter Hinweis", [((660,), .25, "soft"), ((880,), .45, "soft")]),
}


def _render(spec, volume):
    out = []
    for freqs, dur, env in spec:
        n = int(RATE * dur)
        for i in range(n):
            t = i / RATE
            if freqs == 0:
                out.append(0.0)
                continue
            if freqs == "sweep":
                # Frequenz pendelt 200–1100 Hz; Phase integriert für sauberen Klang
                v = math.sin(2 * math.pi * (650 * t - 450 / (2 * math.pi * 1.25) * math.cos(2 * math.pi * 1.25 * t)))
            else:
                v = sum(math.sin(2 * math.pi * f * t) / (k + 1) for k, f in enumerate(freqs))
                v /= sum(1 / (k + 1) for k in range(len(freqs)))
            if env == "bell":
                a = math.exp(-3.2 * t / dur) * min(1, t / 0.005)
            elif env == "ping":
                a = math.exp(-5 * t / dur) * min(1, t / 0.003)
            elif env == "soft":
                a = math.sin(math.pi * t / dur)
            else:  # flat mit kurzen Rampen gegen Knacken
                a = min(1, t / 0.01, (dur - t) / 0.02)
            out.append(v * a)
    return [max(-1, min(1, s * volume)) for s in out]


def sound_path(data_dir, name, volume):
    vol = max(5, min(100, int(volume)))
    folder = os.path.join(data_dir, "toene")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{name}_{vol}.wav")
    if not os.path.exists(path):
        samples = _render(SOUNDS[name][1], vol / 100 * 0.9)
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(b"".join(struct.pack("<h", int(s * 32767)) for s in samples))
    return path


def play(data_dir, name, volume=80, repeat=1):
    """Spielt den Ton im Hintergrund ab (nur Windows). Name 'aus' = still."""
    if not name or name == "aus" or name not in SOUNDS:
        return

    def run():
        try:
            import winsound
            p = sound_path(data_dir, name, volume)
            for _ in range(max(1, min(10, int(repeat)))):
                winsound.PlaySound(p, winsound.SND_FILENAME)
        except Exception:  # noqa: BLE001
            pass

    threading.Thread(target=run, daemon=True).start()


def stop():
    try:
        import winsound
        winsound.PlaySound(None, 0)
    except Exception:  # noqa: BLE001
        pass


def choices():
    return [["aus", "Kein Ton"]] + [[k, v[0]] for k, v in SOUNDS.items()]
