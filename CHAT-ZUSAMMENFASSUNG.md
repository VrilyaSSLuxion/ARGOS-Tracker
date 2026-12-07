# Wie der ARGOS-Tracker entstanden ist – Zusammenfassung des Chats mit Claude

Der ARGOS-Tracker wurde vom **18. bis 21.11.2026** in einem einzigen langen Chat mit **Claude Code** (Desktop-App, Windows) gebaut – von der Idee bis zur Version 13. Diese Datei fasst den ganzen Weg zusammen, damit man jederzeit (auch mit einer anderen KI oder auf einem anderen PC) **genau dort weiterarbeiten** kann, wo aufgehört wurde.

Der vollständige Chat-Verlauf wird bewusst **nicht** veröffentlicht: Er enthält persönliche Pfade, Ordnernamen und Kontodaten. Alles Inhaltliche steht hier, in [GEPLANT.md](GEPLANT.md), in den [Änderungen je Version](Versionen/) und im Programm selbst (Reiter „Änderungen“, „Geplant“).

## 1. Die Idee
Am **10.11.2026 um 19:51** veröffentlichte Singulus Technologies eine Ad-hoc-Mitteilung über einen Auftrag von SpaceX. Am nächsten Tag hatte sich die Aktie **verdoppelt** – die großen Medien berichteten erst Stunden später. Ziel: ein kostenloses Programm, das solche **öffentlichen** Meldungen zur eigenen Watchlist sofort findet und Alarm gibt – für den Nutzer und seinen Vater (Jahrgang 1948, Mac/iPhone).

Grundregeln von Anfang an: nur öffentliche Daten, keine Überwachung von Privatpersonen, keine Anlageberatung, alles kostenlos.

## 2. Feste Arbeitsregeln im Chat
- **Kleine Schritte**, verständlich erklärt (der Nutzer programmiert nicht selbst).
- Für jede Version **erst Vorschaubilder**, gebaut wird erst nach „OK“.
- **Jede Änderung** im Reiter „Änderungen“ (Deutsch **und** Englisch) eintragen, Geplantes in `app/geplant.json` (daraus entsteht GEPLANT.md und der Reiter „Geplant“, mit Spalte „Idee von“).
- Aussehen und Bedienung **wie die ABEM Vault** (das andere Programm des Nutzers): Leiste, Titelleiste, Set-Files, ⓘ-Info-Kreise, DE/EN-Menü.
- **Englisch vollständig**: jeder Text, auch Tabelleninhalte (`*_en`-Felder in den JSON-Dateien, Wörterbuch `lang_en.js`).
- **Nie etwas löschen, ohne vorher zu fragen**; früh warnen, wenn auf C: der Platz knapp wird. **Nie Versionen löschen.**
- Tests nie im echten `daten`-Ordner, sondern in einer Kopie (Port über `ARGOS_PORT`, z. B. 8799).

## 3. Der Weg durch die Versionen
| Tag | Versionen | Was passierte |
|---|---|---|
| 18.11. | v1 – v5 | Prototyp im Browser (`Start.bat`): Quellen SEC, Ad-hoc, Google News; Telegram/E-Mail/ntfy. Design Schwarz · Gold · Violett, Alarmtöne, Aktien-Infos. Reiter „Geplant“ und „Ähnliche Programme“ (32 Programme verglichen, auch als Excel). Namenssuche → **ARGOS** (Augur · Radar · Gold · Omen · Signal), Logo = Symbol der ABEM Vault mit neuer Ringschrift. Machbarkeitsstudie mit Singulus und Sunrun. |
| 18.11. | v6 – v7 | **Echtes Windows-Programm**: Setup.exe mit eigenem Assistenten (in Python/tkinter gebaut, weil das Starten von NSIS blockiert war), eigene Titelleiste, Symbol neben der Uhr, Reiter „Konten & Links“. Logo in exakt den Vault-Schriftgrößen. |
| 19.11. | v8 – v10 | Alarme wie in der Vault (eigene Tondatei, Dauer, „Jetzt stoppen“), Seite „Über ARGOS-Tracker“, **Leiste über der Windows-Taskleiste** (Platz wird reserviert), Leisten-Stile, englische Übersetzung, Zeitfilter gegen alte Meldungen. |
| 20.11. | v11 – v12 | Einstellungsfenster **1:1 wie ABEM Vault v13**, Einrichtungs-Assistent, großer ⓘ-Info-Kasten, Reiter „Blöcke“, Archiv mit Volltextsuche, Set-Files, Geschichten-Filter + „Genau prüfen“, eingeklappte Leiste wie in der Vault, pulsierende Ampel-Punkte. |
| 21.11. | v13 | Leiste zeigt Fund- **und** Veröffentlichungszeit, Knöpfe 🔍 Prüfen und ✕ (aus der Leiste nehmen), Hinweise sortierbar, einfacher Aktien-Kasten (Ticker, ISIN, wo kaufen, TradingView-Chart, finanzen.net), Meldungsart erklärt (8-K, Form 4 …), „Geplant“ sortierbar, Spalte „Umsetzung“ in „Ähnliche Programme“, keine Silbentrennung in Tabellen. Quellcode-ZIP für einen Freund zum Weiterbauen. |

Einzelheiten: [Versionen/](Versionen/) (eine Datei je Version) und Reiter „Änderungen“ im Programm.

## 4. Wichtige Entscheidungen
- **Technik:** Python (nur Standardbibliothek für den Dienst) + HTML/JS-Oberfläche im eigenen Fenster (pywebview), Leiste als Windows-AppBar, Symbol über pystray, Daten in SQLite (`daten/treffer.db`) und `daten/einstellungen.json`. Installer: PyInstaller-Ordner als `payload.zip` in einem eigenen tkinter-Setup.
- **Private Daten** (Telegram-Token, E-Mail-App-Passwort, SEC-Kontakt) stehen im Klartext in `daten/einstellungen.json` → dieser Ordner kommt **nie** in die Setup.exe, nie in ein ZIP, nie auf GitHub. Set-Files speichern ohne Geheimnisse.
- **Ideen für die ABEM Vault** wurden gesammelt ([Ideen_fuer_ABEM_Vault.md](Ideen_fuer_ABEM_Vault.md)) und in Vault v14 übernommen.
- **iPhone/Mac-App** verschoben (Apple-Gebühr 99 $/Jahr); der Vater bekommt Alarme über **Telegram**.
- **GitHub:** zuerst öffentlich (der Vater soll ohne Anmeldung schauen können); Zugangsdaten nur als verschlüsselte GitHub-Secrets. Private Variante (alle 30 Min.) als Alternative notiert.

## 5. Offen und geplant (Stand 21.11.2026)
Vollständige Liste: [GEPLANT.md](GEPLANT.md). Die wichtigsten Punkte in der gewünschten Reihenfolge:
1. **Grafischer Rückblick**: Kursverlauf seit der Meldung (Linie/Balken), Wochenrückblick, Blasen-Ansicht wie Crypto Bubbles, Signal-Kalender, „Was wäre, wenn man X nach der Meldung gekauft hätte“ – **Zeitraum frei einstellbar** (1 Std., 5 Std., 10 Std., 1 Tag, 1 Woche …).
2. **Kurse beim Hinweis**: Kurs bei Veröffentlichung, beim Fund und jetzt (± %), bei Börsengängen Ausgabepreis/erster Kurs, dazu Google Trends.
3. **Einfacher Modus für Ältere** (große Schrift, nur das Wichtigste).
4. **Politiker-Tracking** (US-Kongress, z. B. Nancy Pelosi): Gruppen-Signal, Trefferquote je Person, Hinweis auf die 45-Tage-Meldefrist, Rücksuche.
5. **Betrieb rund um die Uhr über GitHub Actions** und Hinweis-Liste als Seite auf vrilyassluxion.github.io (Knopf neben Fear & Greed und Heatmap).
6. Telegram für den Vater einrichten, wiederholte Erinnerung, Alarm bei ungewöhnlichem Handelsvolumen (Singulus: ca. 5-fach vor der Meldung), Google-Suchtrends.

Kleinere offene Punkte: Farbe des Tray-Symbols bei neuen Hinweisen, Leiste auf mehreren Bildschirmen, Info-Kasten in der Mini-Leiste.

## 6. So arbeitest du weiter
1. Repository herunterladen (grüner Knopf **Code → Download ZIP**) oder `git clone https://github.com/VrilyaSSLuxion/ARGOS-Tracker`.
2. Ordner mit Claude Code (oder einer anderen KI) öffnen und sagen: *„Lies README.md, CHAT-ZUSAMMENFASSUNG.md und GEPLANT.md. Wir machen mit Version 14 weiter: …“*
3. Die Arbeitsregeln aus Abschnitt 2 gelten weiter. Neue Version bauen: `python installer\build.py`, danach die Setup.exe als neues Release (v14) hochladen und die Tabelle „Versionen“ in README.md ergänzen.
