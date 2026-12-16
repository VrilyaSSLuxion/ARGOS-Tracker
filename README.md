<p align="center"><img src="app/web/argos_logo.svg" width="150" alt="ARGOS-Tracker-Logo"></p>

<h1 align="center">ARGOS-Tracker</h1>
<p align="center"><b>Augur · Radar · Gold · Omen · Signal</b><br>
Frühwarnsystem für öffentliche Investitions-Signale – meldet sich, <b>bevor</b> die großen Medien berichten.</p>

<p align="center">
<a href="https://vrilyassluxion.github.io/ARGOS-Tracker/live/"><b>▶ Online-Version</b></a> ·
<a href="https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/latest"><b>⬇ Setup.exe (neueste Version)</b></a> ·
<a href="https://vrilyassluxion.github.io/ARGOS-Tracker/">Info-Seite</a> ·
<a href="CHAT-ZUSAMMENFASSUNG.md">Wie es gebaut wurde</a> ·
<a href="GEPLANT.md">Geplant</a> ·
<a href="README.en.md">English</a>
</p>

---

## Was das Programm macht

Am 10.11.2026 um 19:51 meldete **Singulus Technologies** per Ad-hoc-Mitteilung einen Auftrag von **SpaceX** – am nächsten Tag hatte sich die Aktie verdoppelt, lange bevor die Tagesschau darüber berichtete. Der ARGOS-Tracker soll genau solche Meldungen **früh** finden.

- **Prüft alle paar Minuten öffentliche Quellen** zu einer eigenen Watchlist (Start: Elon Musk / SpaceX / Tesla): SEC-Pflichtmeldungen (8-K, Form 4 …), deutsche Ad-hoc-Meldungen (EQS/DGAP), Google News u. a.
- **Alarm** mit wählbarem Ton, eigene **Leiste über der Windows-Taskleiste** (wie ABEM Vault), Symbol neben der Uhr, optional **Telegram, ntfy oder E-Mail** aufs Handy.
- **Jeder Hinweis einfach erklärt:** Aktie, Kürzel, ISIN/WKN, Börsen, wo kaufen, Knopf zum Chart auf TradingView, Art der Meldung (z. B. „8-K = wichtiges Ereignis“).
- **„Genau prüfen“:** ist das wirklich neu oder eine alte Geschichte? Folgeartikel lösen keinen zweiten Alarm aus.
- Archiv mit Volltextsuche, CSV-Export, Set-Files (Einstellungs-Speicherplätze), Einrichtungs-Assistent, **Deutsch/Englisch vollständig**, Design Schwarz · Gold · Violett.

> **Nur öffentliche Daten. Keine Anlageberatung.** Das Programm überwacht keine Privatpersonen.

## Online-Version (läuft rund um die Uhr)

**https://vrilyassluxion.github.io/ARGOS-Tracker/live/** – im Browser am PC, Handy, Mac oder iPhone, auch wenn der PC aus ist. GitHub prüft dieselben Quellen. Geplant ist alle 5 Minuten, GitHub lässt geplante Läufe aber oft aus. Darum stößt zusätzlich der PC die Prüfung alle 5 Minuten an, solange er an ist (`online/pc/Online-Anstoss-einschalten.bat`, aus: `…-ausschalten.bat`). Ist der PC aus, prüft GitHub nur unregelmäßig (`.github/workflows/online.yml`, Prüf-Code `online/run.py` = derselbe wie im Programm). Mit „Ton an“ klingelt es bei neuen Hinweisen, solange die Seite offen ist; „A+“ macht die Schrift größer. Zugangsdaten (SEC-Kontakt, später Telegram/ntfy) liegen nur verschlüsselt als GitHub-Secrets.

| Online am PC | Online am Handy |
|---|---|
| ![Online am PC](vorschau/online-pc.png) | ![Online am Handy](vorschau/online-handy.png) |

## Vorschau

| Hinweise | Leiste über der Taskleiste |
|---|---|
| ![Hinweise](vorschau/hinweise.png) | ![Leiste](vorschau/leiste.png)<br>![Leiste eingeklappt](vorschau/leiste-mini.png) |

| Geplant | Ähnliche Programme |
|---|---|
| ![Geplant](vorschau/geplant.png) | ![Ähnliche Programme](vorschau/aehnliche.png) |

| Einstellungen | Änderungen | Über ARGOS |
|---|---|---|
| ![Einstellungen](vorschau/einstellungen.png) | ![Änderungen](vorschau/aenderungen.png) | ![Über](vorschau/ueber.png) |

## Versionen

Alle Versionen bleiben erhalten. Die Setup-Dateien liegen unter **[Releases](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases)**.

| Version | Datum | Download | Wichtigste Änderungen |
|---|---|---|---|
| **v14** | 14.12.2026 | [Setup.exe](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/tag/v14) | Leiste schiebt verdeckte Fenster (TradingView, Firefox …) automatisch darüber; Online-Version · [alle](Versionen/v14/AENDERUNGEN_v14.md) |
| v13 | 21.11.2026 | [Setup.exe](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/tag/v13) | Leiste mit Fund-/Veröffentlichungszeit, 🔍 Prüfen und ✕; Aktien-Kasten mit TradingView; Hinweise sortierbar; „Geplant“ sortierbar · [alle](Versionen/v13/AENDERUNGEN_v13.md) |
| v12 | 20.11.2026 | [Setup.exe](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/tag/v12) | Eingeklappte Leiste wie Vault, pulsierende Ampel-Punkte, Assistent mit „Schritt überspringen“ · [alle](Versionen/v12/AENDERUNGEN_v12.md) |
| v11 | 20.11.2026 | [Setup.exe](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/tag/v11) | Einstellungsfenster 1:1 wie ABEM Vault, Einrichtungs-Assistent, ⓘ-Info-Kasten, Archiv, Set-Files, Englisch komplett · [alle](Versionen/v11/AENDERUNGEN_v11.md) |
| v10 | 19.11.2026 | [Setup.exe](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/tag/v10) | Englische Übersetzung, Zeitfilter, Leisten-Stile · [alle](Versionen/v10/AENDERUNGEN_v10.md) |
| v9 | 19.11.2026 | [Setup.exe](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/tag/v9) | ARGOS-Leiste über der Windows-Taskleiste · [alle](Versionen/v9/AENDERUNGEN_v9.md) |
| v8 | 19.11.2026 | [Setup.exe](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/tag/v8) | Alarme wie ABEM Vault (eigene Töne), Seite „Über ARGOS-Tracker“ · [alle](Versionen/v8/AENDERUNGEN_v8.md) |
| v7 | 18.11.2026 | [Setup.exe](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/tag/v7) | Logo mit Vault-Schriftgrößen, Titelleisten-Knöpfe · [alle](Versionen/v7/AENDERUNGEN_v7.md) |
| v6 | 18.11.2026 | [Setup.exe](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/tag/v6) | Erstes echtes Windows-Programm mit Setup.exe · [alle](Versionen/v6/AENDERUNGEN_v6.md) |
| v5 | 18.11.2026 | – | Name ARGOS-Tracker und Logo · [alle](Versionen/v5/AENDERUNGEN_v5.md) |
| v4 | 18.11.2026 | – | Reiter „Ähnliche Programme“, animiertes Radar · [alle](Versionen/v4/AENDERUNGEN_v4.md) |
| v3 | 18.11.2026 | – | Reiter „Geplant“ · [alle](Versionen/v3/AENDERUNGEN_v3.md) |
| v2 | 18.11.2026 | – | Design Schwarz · Gold · Violett, Alarmtöne, Aktien-Infos · [alle](Versionen/v2/AENDERUNGEN_v2.md) |
| v1 | 18.11.2026 | – | Erster Prototyp (SEC, Ad-hoc, Google News; Telegram, E-Mail, ntfy) · [alle](Versionen/v1/AENDERUNGEN_v1.md) |

v1–v5 waren Vorstufen im Browser (Start über `Start.bat`); eine Setup.exe gibt es ab v6. Der Quellcode hier im Repository ist der Stand **v14**.

## Benutzen

1. Unter [Releases](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/latest) die Datei `ARGOS-Tracker_v14_Setup.exe` herunterladen und doppelklicken.
2. Windows warnt eventuell („Der Computer wurde durch Windows geschützt“), weil das Programm nicht signiert ist: **Weitere Informationen → Trotzdem ausführen**.
3. Im Assistenten Ordner, Desktop-Symbol, Startmenü und Autostart wählen. Danach startet der Einrichtungs-Assistent im Programm.

> **Datenschutz:** Einstellungen und Zugangsdaten (Telegram, E-Mail) liegen nur auf deinem PC im Ordner `daten` neben dem Programm. Sie sind **nicht** in der Setup.exe und nicht in diesem Repository.
> **Grenze:** Alarme gibt es, solange der PC an ist. Ein Betrieb rund um die Uhr über GitHub ist geplant.

## Wie geht es weiter?

Siehe **[GEPLANT.md](GEPLANT.md)** (wird aus `app/geplant.json` erzeugt) und den Abschnitt „Offen und geplant“ in der [Chat-Zusammenfassung](CHAT-ZUSAMMENFASSUNG.md). Als Nächstes: grafischer Rückblick (Kursverlauf seit der Meldung), Kurse beim Hinweis, einfacher Modus für Ältere, Politiker-Tracking (US-Kongress), Betrieb rund um die Uhr.

## Für Entwickler

Windows, Python 3.12, `pip install pywebview pystray pillow pyinstaller`.

```
Start.bat                    Programm ohne Installation starten (Browser, http://127.0.0.1:8765)
python app\main.py           dasselbe
python installer\build.py    Setup.exe bauen → Versionen\v<N>\ARGOS-Tracker_v<N>_Setup.exe
```

Neue Version: `VERSION` und `VERSION_DATE` in `app/main.py` erhöhen, Eintrag in `CHANGES` (`app/web/index.html`) und `ARGOS_CHANGES_EN` (`app/web/lang_en.js`) ergänzen.

```
app/
  main.py                  Hintergrund-Dienst: Quellen prüfen, Hinweise speichern (SQLite), Oberfläche auf 127.0.0.1:8765
  sources.py, stockinfo.py Quellen (SEC, Ad-hoc, Google News …) und Aktien-Infos
  alerts.py, sounds.py     Telegram, E-Mail, ntfy, Alarmtöne
  desktop.py, appbar.py    Programmfenster, Leiste über der Taskleiste, Symbol neben der Uhr
  extras.py                Archiv, Set-Files, „Genau prüfen“
  web/index.html           alle Reiter; Liste „Änderungen“ in CHANGES
  web/bar.html             die Leiste
  web/lang_en.js           englische Texte
  geplant.json             Liste „Geplant“ (daraus entsteht GEPLANT.md)
  aehnliche_programme.json, namen.json   Tabellen „Ähnliche Programme“, „Programmname“
installer/                 Bau-Skript (PyInstaller) und eigener Installer (tkinter), LIES_MICH_Entwickler.md
Versionen/                 Änderungen jeder Version (v1 … v13)
vorschau/                  Vorschaubilder
docs/                      Info-Seite (GitHub Pages)
online/                    Online-Version: run.py (eine Prüfung auf GitHub), index.html (Seite /live/)
.github/workflows/         online.yml – alle 5 Min. prüfen und Seite veröffentlichen
```

Ausführlicher: [installer/LIES_MICH_Entwickler.md](installer/LIES_MICH_Entwickler.md) und [ANLEITUNG.md](ANLEITUNG.md).

---
Gebaut mit [Claude Code](https://claude.com/claude-code) – siehe [CHAT-ZUSAMMENFASSUNG.md](CHAT-ZUSAMMENFASSUNG.md).
