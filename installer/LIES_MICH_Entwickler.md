# ARGOS-Tracker – Quellcode zum Weiterbauen

Das ist der komplette Bauplan des ARGOS-Trackers. Mit der Setup.exe kann man das Programm nur installieren. Weiterbauen kann man nur mit diesem Quellcode.

## So arbeitest du mit deiner KI daran weiter
1. Entpacke die ZIP-Datei in einen eigenen Ordner.
2. Öffne den Ordner mit deiner KI, zum Beispiel mit Claude Code im Ordner.
3. Sag ihr, was sie ändern soll. Die wichtigsten Dateien stehen unten.

## Voraussetzungen (alles kostenlos)
- Windows und Python 3.12 (python.org)
- Pakete installieren: `pip install pywebview pystray pillow pyinstaller`

## Starten und Bauen
- Programm testen, ohne es zu installieren: `Start.bat` doppelklicken. Die Alternative ist `python app\main.py`.
- Installer bauen: `python installer\build.py`. Danach liegt die fertige Setup.exe in `Versionen\vN\`.
- Die Versionsnummer steht in `app\main.py` (`VERSION`).

## Wo steht was?
| Datei | Inhalt |
|---|---|
| `app/main.py` | Hintergrund-Dienst: prüft die Quellen, speichert die Hinweise (SQLite) und stellt die Oberfläche auf 127.0.0.1:8765 bereit |
| `app/sources.py`, `app/stockinfo.py` | Quellen abfragen (SEC, Ad-hoc, Google News …) und Aktien-Infos ermitteln |
| `app/alerts.py`, `app/sounds.py` | Benachrichtigungen (Telegram, E-Mail …) und Alarmtöne |
| `app/desktop.py`, `app/appbar.py` | Programmfenster, Leiste am Bildschirmrand und Symbol neben der Uhr (Windows) |
| `app/extras.py` | Archiv, Set-Files, „Genau prüfen“ |
| `app/web/index.html` | Programmfenster: alle Reiter. Die Liste „Änderungen“ steht in `CHANGES`. |
| `app/web/bar.html` | Die Leiste |
| `app/web/lang_en.js` | Englische Texte |
| `app/geplant.json` | Liste „Geplant“. Daraus entsteht GEPLANT.md. |
| `app/aehnliche_programme.json`, `app/namen.json` | Tabellen „Ähnliche Programme“ und „Programmname“ |
| `installer/` | Bau-Skript und eigener Installer |

## Wichtig
- Persönliche Einstellungen und Zugangsdaten sind **nicht** im Paket. Dazu gehören der Telegram-Bot, die E-Mail-Adresse und die Hinweise. Sie entstehen beim ersten Start im Ordner `daten`.
- Gib den Ordner `daten` nie weiter.
- Es werden nur öffentliche Daten verwendet. Das Programm ist keine Anlageberatung.
