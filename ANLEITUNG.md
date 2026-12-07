# Frühwarnsystem – Anleitung

Ein kleines Programm für deinen eigenen Rechner. Es prüft alle paar Minuten öffentliche Pflichtmitteilungen und Nachrichten zu deiner Watchlist (zum Start: Elon Musk) und meldet sich, sobald etwas Neues auftaucht.

**Nur öffentliche Informationen. Keine Anlageberatung.**

---

## 1. Starten (ohne Programmierkenntnisse)

1. **Python** ist auf diesem Rechner schon installiert (Version 3.12). Auf einem anderen Rechner: Python von python.org installieren und beim Installieren das Häkchen **„Add python.exe to PATH“** setzen.
2. Doppelklick auf **`Start.bat`**.
3. Der Browser öffnet sich mit der Oberfläche (Adresse `http://127.0.0.1:8765`). Die Seite läuft nur auf deinem Rechner und ist nicht im Internet erreichbar.
4. Du kannst den Browser-Tab schließen, das Programm läuft im Hintergrund weiter. Mit `Start.bat` öffnest du die Oberfläche wieder. **Beenden** geht oben rechts über den Knopf „Beenden“.

**Damit es immer läuft:** Doppelklick auf `Autostart-einschalten.bat`. Danach startet das Programm bei jedem Hochfahren unsichtbar mit. Mit `Autostart-ausschalten.bat` machst du das wieder rückgängig.

> Wichtig: Alarme gibt es nur, solange der Rechner an ist. Für einen Betrieb rund um die Uhr: später einen Raspberry Pi oder kleinen Cloud-Server verwenden (siehe Abschnitt 6).

## 2. Einrichten (5 Minuten)

1. **Einstellungen:** Trag deine E-Mail-Adresse als „Kontakt für die SEC“ ein. Die US-Börsenaufsicht verlangt das bei automatischen Abrufen. Die Adresse geht nur an sec.gov. Hier kannst du auch den Prüf-Takt ändern (5 Minuten, 60 Minuten usw.) und dem Tool einen Namen geben.
2. **Benachrichtigungen:** Telegram einrichten (Anleitung steht direkt in der App), dann **Test senden**.
3. **Watchlist:** Elon Musk ist eingeschaltet. Warren Buffett, Anthropic und Google sind schon vorbereitet und lassen sich per Schalter einschalten. Mit „Person oder Firma hinzufügen“ legst du neue Einträge an.

**Erster Abruf:** Beim ersten Abruf jeder Quelle merkt sich das Programm nur den aktuellen Stand und schickt keinen Alarm. Ab dem zweiten Durchlauf meldet es jede neue Meldung.

## 3. Die Quellen beim Start

| Quelle | Was sie findet | Kosten |
|---|---|---|
| **Deutsche Ad-hoc-Mitteilungen** (Feed von finanznachrichten.de), gefiltert nach Stichwörtern wie *SpaceX, Tesla, Musk, Starlink, xAI* | Eine deutsche Firma meldet einen Auftrag oder eine Partnerschaft mit einer Musk-Firma, also **genau der Singulus-Fall** | kostenlos |
| **SEC-Volltextsuche:** US-Pflichtmeldungen (8-K) *aller* Firmen, die „SpaceX“ erwähnen | Eine US-Firma meldet einen SpaceX-Deal | kostenlos |
| **SEC: eigene Meldungen** von SpaceX, Tesla und Elon Musk persönlich (Form 4, 13D/G) | Offizielle Firmenmeldungen, Insider-Käufe und -Verkäufe | kostenlos |
| **Google News** (deutsche und englische Suche) | Presseberichte, meist etwas später | kostenlos |
| **X-Posts von @elonmusk** (vorbereitet, ausgeschaltet) | Musks eigene Ankündigungen | kostenpflichtige X-API, Token unter Einstellungen eintragen |

Alle Quellen wurden am 18.11.2026 getestet und liefern Daten.

**Weitere Quellen hinzufügen:** In der Watchlist auf „+ Quelle hinzufügen“ klicken. Möglich sind ein RSS-Feed (zum Beispiel von RSS.app), eine Webseite (etwa eine Presse- oder IR-Seite, bei der jeder neue Link als Hinweis zählt), eine Google-News-Suche, eine SEC-Firma über ihre CIK-Nummer oder die SEC-Volltextsuche.

**Hinweis zu IR-Seiten:** Manche Firmenseiten blockieren automatische Abrufe oder werden erst im Browser per JavaScript aufgebaut. Tesla und SpaceX gehören dazu. Deren offizielle Meldungen kommen aber ohnehin über die SEC, und deutsche Pflichtmeldungen über den Ad-hoc-Feed. Bei der Singulus-Webseite gab es auf diesem Rechner einen Zertifikatsfehler. Das Programm zeigt solche Fehler unter „Zustand der Quellen“ an und läuft mit den anderen Quellen weiter.

## 4. Benachrichtigungen: alle Möglichkeiten

| Kanal | Aufwand | Kosten | Bewertung |
|---|---|---|---|
| **Telegram-Bot** | 3 Minuten | kostenlos | ⭐ **Empfehlung.** Kommt sofort aufs Handy. Mit einer Gruppe bekommen du und dein Vater dieselben Alarme. |
| **E-Mail** | 5 Minuten (App-Passwort nötig) | kostenlos | Gut als zweiter Kanal und Archiv, aber oft langsamer bemerkt |
| **ntfy** (Push-App) | 2 Minuten, kein Konto | kostenlos | Sehr einfach. Der Themenname muss geheim bleiben. |
| **Dashboard** (diese App) | schon da | kostenlos | Zeigt immer alles, aber nur, wenn man hineinschaut |
| Pushover | 5 Minuten | einmalig ca. 5 $ | Zuverlässig, noch nicht eingebaut |
| Discord | 5 Minuten | kostenlos | Möglich, noch nicht eingebaut |
| WhatsApp | aufwendig | meist kostenpflichtig (Business-API) | Für den Start nicht empfohlen |

**Empfehlung:** Telegram als Hauptkanal, E-Mail zusätzlich. Im Dashboard siehst du die ganze Liste.

## 5. Machbarkeitsstudie: Rücksuche

### Singulus Technologies und SpaceX (November 2026)

| Zeitpunkt | Was passierte | Quelle |
|---|---|---|
| **10.11.2026, 19:51 Uhr** (nach Xetra-Schluss) | **Ad-hoc-Mitteilung (PTA-Adhoc)**, ISIN DE000A1681X5, WKN A1681X, Ticker SNG.DE von Singulus: „Großauftrag von SpaceX für Produktionsanlagen zur Herstellung fortschrittlicher HJT-Solarzellen“, Wert über 60 Mio. € | Pflichtmitteilung (pressetext / Ad-hoc-Feeds) |
| 10.11.2026, Schlusskurs | ca. 12,70 € (Börse hatte es noch nicht verarbeitet) | Kursberichte |
| 11.11.2026 | Aktie etwa **verdoppelt**, Berichte nennen einen Schlusskurs von ca. 26,50 € | Finanzpresse |
| 12.11.2026 | Breite Berichterstattung, z. B. FOCUS online, Berliner Morgenpost. Beim Test der App kamen genau diese Artikel über Google News herein. | Google News |

**Ergebnis:** Die Ad-hoc-Meldung erschien am Vorabend, als die Börse schon geschlossen war, und ihr Titel enthielt das Wort „SpaceX“. Die Quelle „Deutsche Ad-hoc-Mitteilungen“ mit dem Stichwort *SpaceX* hätte also **am 10.11. abends** Alarm gegeben, also vor dem Kurssprung am nächsten Morgen und rund zwei Tage vor der breiten Presse. Genau dafür ist das Tool gebaut.

Die Zahlen stammen aus Presseberichten (siehe Quellen unten) und weichen je nach Quelle etwas voneinander ab.

### Sunrun

Der Fall betraf **Tesla**, nicht SpaceX.

| Zeitpunkt | Was passierte | Quelle |
|---|---|---|
| **24.06.2026** (Mittwoch) | Pressemitteilung über GlobeNewswire: Sunrun, Renew Home und **Tesla** bilden ein virtuelles Kraftwerk mit über 16 Gigawatt | Sunrun-Investorenseite, GlobeNewswire |
| 24.06.2026, mittags | Aktie Sunrun (Ticker **RUN**, NASDAQ) ca. **+25 %** | Finanzpresse |
| 25.06.2026 | Breite Fachpresse (z. B. CleanTechnica) | Presse |

**Ergebnis:** Zu diesem Tag gab es **keine SEC-Pflichtmeldung (8-K)** von Sunrun, die letzte davor stammt vom 01.06.2026. Die früheste Quelle war die Pressemitteilung selbst. GlobeNewswire sperrt automatische Abrufe. Das Programm hätte den Fall am selben Tag über die Google-News-Suche und die US-Pressemitteilungen erkannt, wenn dort „Tesla“ als Stichwort und „Tesla Partnerschaft“ als Suche eingetragen ist. Wahrscheinlich wäre das aber erst nach Handelsbeginn gewesen. Eine genaue Uhrzeit der Mitteilung war nicht zu finden.

Quellen: [Sunrun-Pressemitteilung](https://investors.sunrun.com/news-events/press-releases/detail/372/sunrun-renew-home-and-tesla-team-up-to-deliver-more-than), [GuruFocus](https://www.gurufocus.com/news/8931201/sunrun-stock-explodes-after-landmark-tesla-energy-deal), [CleanTechnica](https://cleantechnica.com/2026/06/25/sunrun-renew-home-tesla-team-up-to-deliver-more-than-16-gigawatts-of-fast-flexible-power-for-data-centers-and-large-loads/)

### Was die Studie zeigt

1. **Pflichtmitteilungen sind die früheste Quelle.** Ad-hoc-Meldungen in Deutschland und 8-K-Meldungen in den USA kommen vor der Presse.
2. Die Meldung kam **abends**. Ein Takt von 5 Minuten ist also mehr als ausreichend, entscheidend ist, dass der Rechner läuft.
3. Google News ist nützlich zur Bestätigung, kommt aber eher später.

**Quellen der Recherche:**
- [pressetext: Großauftrag von SpaceX (Singulus-Mitteilung)](https://www.pressetext.com/news/20261110034)
- [Stuttgarter Zeitung: Was steckt hinter dem 60-Millionen-Auftrag?](https://www.stuttgarter-zeitung.de/wirtschaft/singulus-und-spacex-was-steckt-wirklich-hinter-dem-60-millionen-euro-auftrag-79691241.html)
- [FOCUS Money: Singulus-Aktie, SpaceX-Deal verdoppelt den Kurs](https://www.focusplus.de/finanzen/singulus-aktie-spacex-deal-verdoppelt-kurs-lohnt-einstieg-19924)
- [FourWeekMBA: Singulus shares double on SpaceX order](https://fourweekmba.com/ai-singulus-shares-double-on-spacex-order-adding-123-million/)

## 5b. Neu in Version 2

- **Design:** Schwarz, Gold und Violett, mit Seitenleiste wie bei der ABEM Vault. Unter Einstellungen → Aussehen kannst du auch „Gold · Grau“ oder „Klassisch hell“ wählen.
- **Alarmtöne:** 9 Töne, Lautstärke, Wiederholung und pro Watchlist-Eintrag ein eigener Ton (Musk = Fanfare, Buffett = Gong). Der Ton spielt am PC, auch wenn der Browser zu ist.
- **Aktien-Infos in jedem Hinweis:** Firma, Ticker, ISIN, WKN, Börsenplätze und ein Broker-Hinweis. Dazu Links zur Originalmeldung, zur Börse Frankfurt, zu onvista, finanzen.net, Yahoo Finance und weiteren Nachrichten. Das steht auch in Telegram, E-Mail und ntfy. Bei ntfy öffnet ein Tippen auf die Nachricht direkt die Originalmeldung.
- **Neue Quelle:** US-Pressemitteilungen von PR Newswire, gefiltert nach Stichwort.
- **Vergleich:** `Aehnliche_Programme_Vergleich.xlsx` mit 32 ähnlichen Programmen und einem Fahrplan, welche ihrer Funktionen ins Frühwarnsystem kommen.

## 6. Für später notiert

**Kostenpflichtige oder weitere Quellen:**
- **X API v2:** für Musks Posts in Echtzeit. Preise ändern sich oft, bitte aktuell prüfen. Die Quelle ist in der App schon vorbereitet, es fehlt nur der Token.
- **Dealroom.co:** Startup- und Funding-Alerts, Preis auf Anfrage.
- **FundzWatch:** Funding- und M&A-Alerts. Die Sandbox ist kostenlos (500 Aufrufe im Monat), danach ca. 199 $ im Monat.
- **Finnhub** (kostenlos, mit Schlüssel): Kurse und Insider-Transaktionen. Lässt sich zum Beispiel für die Meldung „Aktie +10 % in 15 Minuten“ ergänzen.
- **Polygon.io** (kostenlos, 15 Minuten verzögert), **Apify**, **edgrapi**, **WhaleSignals**: weitere Wege zur SEC-Überwachung. Diese Funktion ist aber schon direkt über die SEC eingebaut.

**Betrieb rund um die Uhr:** Raspberry Pi (ca. 60–80 € einmalig) oder ein kleiner Cloud-Server (ca. 4–6 € im Monat). Das Programm braucht nur Python und läuft dort unverändert.

## 7. Recht und Datenschutz

- Es werden nur öffentliche Firmenmeldungen, Behördenmeldungen und Nachrichten abgerufen. Das Programm verarbeitet keine privaten Daten, macht keine Standortverfolgung und speichert keine Fotos.
- Die Abrufe sind gering (wenige pro Prüfung). Die SEC-Regeln (Kontaktangabe, höchstens 10 Abrufe pro Sekunde) werden eingehalten.
- Wenn du neue Webseiten als Quelle hinzufügst, prüfe bitte deren Nutzungsbedingungen. Wo es angeboten wird, ist ein RSS-Feed besser.
- Alle Daten bleiben im Ordner `daten` auf deinem Rechner. Passwörter und Tokens stehen dort im Klartext in `einstellungen.json`, gib diesen Ordner also nicht weiter.

## 8. Wenn etwas nicht geht

- **„Programm nicht erreichbar“** im Browser: `Start.bat` erneut doppelklicken.
- **Quelle zeigt „Fehler“**: Die Webseite ist gerade nicht erreichbar oder hat sich geändert. Die anderen Quellen laufen weiter.
- **Protokoll**: `daten/protokoll.txt` enthält jede Prüfung mit Uhrzeit.
