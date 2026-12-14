<p align="center"><img src="app/web/argos_logo.svg" width="150" alt="ARGOS-Tracker logo"></p>

<h1 align="center">ARGOS-Tracker</h1>
<p align="center"><b>Augur · Radar · Gold · Omen · Signal</b><br>
Early-warning system for public investment signals – it alerts you <b>before</b> the big media report.</p>

<p align="center">
<a href="https://vrilyassluxion.github.io/ARGOS-Tracker/live/"><b>▶ Online version</b></a> ·
<a href="https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/latest"><b>⬇ Setup.exe (latest)</b></a> ·
<a href="https://vrilyassluxion.github.io/ARGOS-Tracker/">Info page</a> ·
<a href="CHAT-ZUSAMMENFASSUNG.md">How it was built (German)</a> ·
<a href="README.md">Deutsch</a>
</p>

---

## What it does
On 10 Nov 2026 at 19:51 **Singulus Technologies** published an ad-hoc notice about an order from **SpaceX**; the next day the share price had doubled – hours before mainstream news. ARGOS-Tracker is meant to catch such notices **early**.

- Checks **public sources** every few minutes for your own watchlist: SEC filings (8-K, Form 4 …), German ad-hoc notices (EQS/DGAP), Google News and more.
- **Alarm** with selectable sound, its own **bar above the Windows taskbar**, tray icon, optional **Telegram, ntfy or e-mail** to your phone.
- Every hit explained simply: share, ticker, ISIN/WKN, exchanges, where to buy, TradingView chart button, type of filing.
- **“Check closely”**: really new or an old story? Follow-up articles don't trigger a second alarm.
- Archive with full-text search, CSV export, set files, setup wizard, **complete German/English**, black · gold · violet design.

> **Public data only. Not investment advice.**

**Online version:** https://vrilyassluxion.github.io/ARGOS-Tracker/live/ – runs around the clock on GitHub (checks every ~5 min), works on PC, phone, Mac and iPhone.

![Hits](vorschau/hinweise.png)
![Bar](vorschau/leiste.png)

## Versions
All versions are kept. Installers (v6–v14) are under **[Releases](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases)**; v1–v5 were browser prototypes without an installer. Change lists in German and English: [Versionen/](Versionen/). The source code in this repository is version **14**.

## Install
Download `ARGOS-Tracker_v14_Setup.exe` from [Releases](https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/latest) and double-click it. If Windows SmartScreen warns (the program is not signed): **More info → Run anyway**.

Settings and credentials stay on your PC in the `daten` folder next to the program – never in the installer or this repository.

## Developers
Windows, Python 3.12, `pip install pywebview pystray pillow pyinstaller`. Run `Start.bat` (or `python app\main.py`) to start without installing; `python installer\build.py` builds the Setup.exe. See [installer/LIES_MICH_Entwickler.md](installer/LIES_MICH_Entwickler.md).

---
Built with [Claude Code](https://claude.com/claude-code).
