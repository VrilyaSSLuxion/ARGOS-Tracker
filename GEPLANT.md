# Geplant für später

Automatisch erzeugt aus `app/geplant.json` – bitte dort ändern. Im Programm: Reiter „Geplant“.

## Als Nächstes

| Funktion | Beschreibung | Status | Idee von |
|---|---|---|---|
| Grafischer Rückblick: Kursverlauf seit der Meldung | Neuer Reiter mit Grafiken zu vergangenen Signalen (z. B. Singulus/SpaceX, Sunrun/Tesla): Kursveränderung seit dem Zeitpunkt der Meldung als Linie (Zeit/Kurs) und als Balken je Aktie, Wochenrückblick (diese Woche, Woche davor, seit der Meldung), Blasen-Ansicht wie bei Crypto Bubbles (Größe/Farbe = Prozent-Veränderung), Kalender mit Punkten für die Signale und eine Beispielrechnung „Was wäre gewesen, wenn man X nach der Meldung gekauft hätte“ – der Zeitraum ist frei einstellbar (z. B. 1 Stunde, 5 Stunden, 10 Stunden, 1 Tag, 1 Woche) (nur rückblickend, keine Anlageberatung). | Als Nächstes | Nutzer |
| Kurse beim Hinweis (einfach erklärt) | Beim Hinweis und in der Leiste: Aktienkurs zum Zeitpunkt der Veröffentlichung, zum Zeitpunkt, als der Tracker sie gefunden hat, und jetzt – mit Veränderung in Prozent (grün = gestiegen, rot = gefallen). Bei Börsengängen (IPO, z. B. Anthropic): Ausgabepreis, erster Kurs, Kurs jetzt. Dazu die Google-Suchhäufigkeit (Google Trends). Kommt zusammen mit dem Grafik-Reiter, weil beide dieselben Kursdaten brauchen. | Als Nächstes | Nutzer |
| Einfacher Modus für Ältere | Umschaltbare Ansicht mit großer Schrift: pro Hinweis nur Aktie, Kürzel, Kurs, wo kaufen und ein großer Knopf zum Chart – ohne Fachbegriffe. | Als Nächstes | Nutzer |
| Politiker-Tracking (US-Kongress) | Handelsmeldungen (PTR) von Repräsentantenhaus und Senat aus den offiziellen Quellen lesen. Bestimmte Personen verfolgen, z. B. Nancy Pelosi. Getestet: Das Repräsentantenhaus stellt die Meldungen kostenlos bereit (2026 bisher 473 Handelsmeldungen). | Als Nächstes | Nutzer |
| Gruppen-Signal Politiker | Alarm, wenn z. B. 3 von 10 Politikern (oder X % aller) innerhalb von 30 Tagen dieselbe Aktie kaufen. Regel einstellbar. | Als Nächstes | Nutzer |
| Hinweis: 45-Tage-Meldefrist | Politiker dürfen Käufe bis zu 45 Tage später melden (STOCK Act). Politiker-Signale sind daher Nachzieh-Signale, keine Frühwarnung. Das steht bei jedem Politiker-Hinweis dabei. | Als Nächstes | Claude |
| Trefferquote je Politiker / Person | Über längere Zeit messen: Wie schnell meldet jemand (Tage zwischen Kauf und Meldung)? Wie oft stieg die Aktie danach (z. B. 8 von 10 Käufe im Plus, Ø +x % nach 30/90 Tagen)? Daraus eine Bewertung von 'gut' bis 'schlecht', die mit der Zeit immer genauer wird. | Als Nächstes | Nutzer |
| Rücksuche / Backtest bei Politikern | Vergangene Käufe nachrechnen (Kurs am Kaufdatum, Meldedatum und danach). Singulus: Keine Meldung, dass ein Politiker oder Fonds vor dem SpaceX-Auftrag gekauft hat (Stand 18.11.2026). US-Politiker handeln deutsche Nebenwerte selten. | Als Nächstes | Nutzer |
| Betrieb rund um die Uhr über GitHub (öffentlich, alle 5 Min.) | Entscheidung des Nutzers: zuerst ÖFFENTLICHES Repository, damit der Vater die Seite ohne Anmeldung öffnen kann (wie Fear-and-Greed und Heatmap). Prüfung alle 5 Min. Das ist das kürzeste, was GitHub erlaubt, und GitHub startet die Prüfung oft einige Minuten später. Zugangsdaten (Telegram-Token, E-Mail-App-Passwort) liegen verschlüsselt als GitHub-„Secrets“. Sie sind nie sichtbar, auch nicht in öffentlichen Repositories. Persönliche Passwörter (GitHub-, Google-Konto usw.) kommen nie ins Programm. Der PC kann aus sein. Wer schneller sein will: Das PC-Programm kann jede Minute prüfen. | Als Nächstes | Nutzer |
| Tracker auf vrilyassluxion.github.io | Eigenes Repository für den Tracker. Auf der Übersichtsseite vrilyassluxion.github.io kommt ein eigener Knopf direkt neben Fear-and-Greed-Index und Heatmap. Dann kann der Vater den Tracker ohne App im Browser am Handy, Tablet und Mac öffnen, genau wie die anderen Seiten. Vorschlag: Das Programm (Code, Zugangsdaten) bleibt in einem privaten Repository mit Prüfung alle 30 Min. Nur die fertige Hinweis-Liste wird auf die öffentliche Seite übertragen. | Als Nächstes | Nutzer |
| Windows-App mit richtigem Installer (.exe) | Setup.exe mit Doppelklick: Installations-Assistent Schritt für Schritt, Installationsordner frei wählbar, Startmenü- und Desktop-Symbol, Deinstallation über Windows. Technik wie bei der ABEM Vault (Electron + Installer). Danach ist kein Python mehr nötig, Start.bat entfällt. Umgesetzt in v6: ARGOS-Tracker_v6_Setup.exe mit Assistent, wählbarem Ordner und Bestandteilen (Programm, Desktop, Startmenü, Autostart). Eintrag in „Apps & Features“, Deinstallieren.exe. Der Assistent ist selbst in Python gebaut, weil das Starten des heruntergeladenen NSIS blockiert war. | Erledigt (v6) | Nutzer |
| Titelleiste wie ABEM Vault | Eigene Titelleiste im Windows-Programm mit Knöpfen: Im Vordergrund halten (Stecknadel), Minimieren, Maximieren, Schließen (rot). | Erledigt (v6) | Nutzer |
| Sprachauswahl Deutsch / Englisch | Knopf „DE ▾“ mit Kürzeln wie in der Vault, Standard Deutsch. Seit v11 ist wirklich alles übersetzt: alle Texte, Auswahllisten, Info-Texte (ⓘ), die Leiste und auch die Inhalte der Tabellen „Geplant“, „Ähnliche Programme“, „Funktions-Fahrplan“, „Änderungen“ und „Programmname“. Nur Meldungstitel aus den Quellen bleiben in ihrer Originalsprache. | Erledigt (v11) | Nutzer |
| Tracker-Leiste über der Windows-Taskleiste | Leiste wie bei der ABEM Vault: auf Wunsch immer sichtbar über der Taskleiste, auch beim Surfen. Volle Breite oder auf breiten Bildschirmen mittig (z. B. halbe Breite). Zeigt Status (läuft / neue Hinweise), Anzahl neuer Hinweise, letzte Prüfung und Knöpfe (Jetzt prüfen, Pause, Programm öffnen). Einstellbar wie in der Vault: Position, Höhe, Breite, immer im Vordergrund, bei Vollbild zurücktreten. Umgesetzt in v9: Leiste mit Radar, Logo, Status, letzter/nächster Prüfung, neuestem Hinweis mit Ticker/ISIN und den Knöpfen Prüfen, Pause, Alarm aus, Öffnen, Leiste, Ausblenden. Platz wird reserviert wie bei der Taskleiste. Reiter „Leiste“: anzeigen, Aufteilung, Position, Höhe, Platz reservieren, immer im Vordergrund. | Erledigt (v9) | Nutzer |
| Leiste: restliche Vault-Einstellungen | v10: Stil (volle Breite / runde Ecken / schwebend mit Rand), eigene Höhe, Schriftgrößen, Knopfform, Mini-Leiste. v11: Transparenz, automatisch ausblenden (dünne Goldlinie), bei Vollbild zurücktreten, Versionsnummer, Mit Windows starten, ⓘ an den Knöpfen mit großem Info-Kasten, Reiter „Blöcke“. Noch offen: mehrere Bildschirme. | Erledigt (v11) | Nutzer |
| Symbol unten rechts in der Taskleiste (Infobereich) | Tracker-Symbol neben der Uhr. Ein Klick blendet die Leiste ein oder aus bzw. öffnet das Programm. Das Symbol färbt sich bei neuen Hinweisen. Rechtsklick-Menü: Jetzt prüfen, Pause, Beenden. v6: Symbol mit Menü (Öffnen, Jetzt prüfen, Beenden). v9: „Leiste ein/aus“ und „Alarm stoppen“ im Menü. Noch offen: Farbe des Symbols bei neuen Hinweisen. | Teilweise (v6) | Nutzer |
| Telegram für den Vater einrichten | Telegram auf dem iPhone installieren, gemeinsame Gruppe mit dem Bot, große Schrift. Kurze bebilderte Anleitung für ihn. Danach auch für die Online-Version: Bot-Token und Chat-ID als verschlüsselte GitHub-Secrets (TELEGRAM_TOKEN, TELEGRAM_CHAT_ID) eintragen – dann kommen Alarme aufs Handy, auch wenn die Seite zu ist und der PC aus ist. Wartet, bis der Nutzer ein Telegram-Konto hat (Stand 14.12.2026). | Als Nächstes | Nutzer |
| Wiederholte Erinnerung an Alarme | Auf Wunsch wird derselbe Alarm mehrmals gemeldet, bis man ihn als „gesehen“ markiert, z. B. alle 10 Min., höchstens 5×. Einstellbar: an/aus, Abstand, Anzahl. Gilt für PC-Ton, Telegram und ntfy. In Telegram gibt es einen Knopf „Gesehen“ unter der Nachricht. | Als Nächstes | Nutzer |
| Ungewöhnliches Handelsvolumen | Alarm, wenn eine Aktie plötzlich ein Vielfaches ihres normalen Handelsvolumens hat. Einstellbar: Faktor (z. B. 3×, 5×), Zeitraum (z. B. letzte 12 Stunden) und Vergleichsbasis (z. B. Ø der letzten 30 Tage). Vorbild Singulus: Am 10.11.2026 wurden schon vor der Meldung ca. 134.000 statt Ø 27.600 Aktien gehandelt, also etwa das Fünffache. | Als Nächstes | Claude + Nutzer |
| Google-Suchtrends (Google Trends) | Beobachten, wie oft Stichwörter oder Firmennamen gerade bei Google gesucht werden. Alarm bei plötzlichem Anstieg, z. B. Suche nach 'Singulus' x-fach über normal. Zusätzlich als Stimmungsanzeige wie bei Bitcoin: viele Suchen = überhitzter Markt, wenige = ruhiger oder Bärenmarkt. Hinweis: Google Trends hat keine offizielle kostenlose Schnittstelle. Die Daten kommen verzögert und gerundet. | Als Nächstes | Nutzer |
| Programmname: ARGOS-Tracker (gewählt) | Gewählt: ARGOS-Tracker = Augur (lat. Zeichendeuter) · Radar · Gold · Omen (lat. Vorzeichen) · Signal. Logo: Symbol der ABEM Vault mit neuer Schrift. Alle anderen Vorschläge stehen im Reiter „Programmname“ (Datei app/namen.json). | Erledigt | Nutzer |

## Später

| Funktion | Beschreibung | Status | Idee von |
|---|---|---|---|
| Besucher-Statistik mit Ländern (GoatCounter) | Genauere Statistik für alle Webseiten: Besucher je Seite, Land, Handy oder PC. Kostenlos und ohne Cookies, braucht aber ein Konto auf goatcounter.com, das der Nutzer selbst anlegt. Bis dahin zählt der eigene Zähler (nur die Anzahl, ohne Länder). | Später | Nutzer |
| Private Variante (nur Telegram, alle 30 Min.) | Alles privat: keine öffentliche Seite, Hinweise nur per Telegram. NACHTEIL: Bei privaten Repositories gibt GitHub nur 2.000 freie Minuten im Monat, daher nur alle 30 Min. statt alle 5 Min. Eine private Webseite ginge kostenlos über Cloudflare Pages mit Anmeldung. | Später | Nutzer |
| Mac-App | Mac-Version für den Vater. Lässt sich über GitHub Actions auf einem Mac-Server bauen. Ohne Apple-Konto warnt der Mac beim ersten Öffnen (Rechtsklick → Öffnen). | Später | Nutzer |
| Eigene Android-App | Einfache App (Hinweise + Alarm mit eigenem Ton), direkt installiert, ohne Play Store. Bis dahin: Telegram oder ntfy plus Webseiten-Symbol auf dem Startbildschirm. | Später | Nutzer |
| iPhone-/iPad-App | Braucht ein Apple-Entwicklerkonto (99 $ pro Jahr) und die Prüfung durch Apple. Zurückgestellt, bis Budget da ist. Bis dahin: Telegram. | Später (kostet) | Nutzer |
| Linux-App | Wird derzeit nicht gebraucht. Python läuft dort aber schon so. | Später | Nutzer |
| Weitere Sprachen (5 Weltsprachen) | Nach Deutsch und Englisch: Spanisch, Französisch, Chinesisch, Arabisch/Hindi o. ä., wie bei der ABEM Vault geplant. | Später | Nutzer |
| Großer Info-Kasten auch beim ⓘ im Mini-Modus | In der eingeklappten Mini-Leiste haben die Knöpfe noch keinen Info-Kasten. | Später | Claude |

## Funktionen

| Funktion | Beschreibung | Status | Idee von |
|---|---|---|---|
| Directors' Dealings (Deutschland) | Pflichtmeldungen über Käufe von Vorständen und Aufsichtsräten deutscher Firmen (Art. 19 MAR). Das Gegenstück zu Form 4 in den USA. | Geplant | Claude |
| Meldung vorlesen am PC | Windows-Sprachausgabe liest neue Hinweise vor (wie der Audio-Squawk bei Benzinga Pro). Kostenlos. | Geplant | Excel-Vergleich |
| Live-Kurs + Kursalarm | Kurs zum Treffer anzeigen und Alarm bei z. B. +10 % in 15 Min. (Finnhub, kostenloser Schlüssel). | Geplant | Excel-Vergleich |
| Weitere Alarm-Kanäle | Discord, Pushover, Signal, Slack über den Baustein Apprise. | Geplant | Excel-Vergleich |
| 8-K auf Deutsch erklärt | US-Meldungspunkte übersetzen, z. B. 'Item 1.01 = wichtiger Vertrag abgeschlossen'. | Geplant | Excel-Vergleich |
| Insider-Käufe ab Betrag X | Nur Form-4-KÄUFE ab einer Mindestsumme melden (Vorbild OpenInsider). | Geplant | Excel-Vergleich |
| 13F-Vergleich (Buffett) | Vierteljährlich: Was hat Berkshire Hathaway gekauft oder verkauft? | Geplant | Excel-Vergleich |
| Warnung Kapitalerhöhung | Rote Warnstufe bei Verwässerung (Kapitalerhöhung, Wandelanleihe). | Geplant | Excel-Vergleich |
| KI-Kurzbewertung | Jede Meldung kurz einordnen (wichtig? positiv/negativ?). Kostet wenig über die Claude-API. Optional. | Idee | Excel-Vergleich |
| X-Posts von Elon Musk | Ist vorbereitet, braucht aber die kostenpflichtige X-API. Als günstigere Alternative RSS.app prüfen. | Vorbereitet | Nutzer |
| Telefonanruf bei sehr wichtigen Meldungen | z. B. über Twilio, kostenpflichtig. | Idee (kostet) | Excel-Vergleich |

## Webseiten zum Selbst-Anschauen

| Funktion | Beschreibung | Status | Idee von |
|---|---|---|---|
| Capitol Trades | capitoltrades.com: kostenlos, Politiker-Trades nach Person, Aktie und Ausschuss durchsuchen. Kein Datenexport. | Info | Recherche |
| Quiver Quantitative | quiverquant.com: Politiker-Trades, Insider, Lobbying. Kostenloser Web-Teil, API ab ca. 30 $/Monat. | Info | Recherche |
| Offizielle Kongress-Meldungen | disclosures-clerk.house.gov (Repräsentantenhaus) und efdsearch.senate.gov (Senat): Originalberichte, kostenlos. | Info | Recherche |
| OpenInsider / WhaleWisdom | openinsider.com (Insider-Käufe USA), whalewisdom.com (13F-Depots großer Investoren). | Info | Recherche |
| Unusual Whales | unusualwhales.com: Politiker-Trades und Optionsfluss. Kostenpflichtig. | Info | Recherche |
| Excel-Vergleich | Aehnliche_Programme_Vergleich.xlsx im Programmordner: 32 ähnliche Programme mit Funktions-Fahrplan. | Info | Claude |

## Erledigt in v8

| Funktion | Beschreibung | Status | Idee von |
|---|---|---|---|
| Alarme wie ABEM Vault | Je Anlass (Neuer Hinweis, Quelle gestört): an/aus, Ton oder eigene Datei (MP3, WAV, OGG), Dauer (einmal bis dauerhaft), eigene Nachricht, Test, „Jetzt stoppen“. Dazu: alle Alarme pausieren, Lautstärke, Höchstgröße eigener Töne. | Erledigt (v8) | Nutzer |
| Seite „Über ARGOS-Tracker“ | Geschichte (Singulus, 10.11.2026, 19:51 Uhr), Ziel, Quellen mit Tempo, Grundsätze, Version und Erstellungsdatum. | Erledigt (v8) | Nutzer |
| Goldrahmen, Stecknadel wählbar, Versionsdatum | Goldener Rahmen ums Fenster wie ABEM Vault. Stecknadel rot oder wie in der Vault (Einstellungen → Aussehen). Links unten steht „Version 8 · erstellt 19.11.2026“. | Erledigt (v8) | Nutzer |

## Erledigt in v11

| Funktion | Beschreibung | Status | Idee von |
|---|---|---|---|
| Englisch für Daten-Tabellen | Tabellen „Geplant“ und „Ähnliche Programme“ sowie die Namenserklärungen zusätzlich auf Englisch. | Erledigt (v11) | Claude |
| Fenster und Leiste wie ABEM Vault | Fenster verschieben und in der Größe ändern, Reiter-Knöpfe 1:1 wie in der Vault, „Logos ▾“, Hintergrund-Zeichen, Leiste im Vault-Stil mit Radar-Punkt, Reihenfolge mehrerer Leisten mit „Jetzt über andere Leisten setzen“. | Erledigt (v11) | Nutzer |
| Geschichten-Filter | Folgeartikel über schon bekannte Meldungen lösen keinen Alarm aus. „Genau prüfen“ sucht die erste Meldung zur Geschichte, „Thema stummschalten“ blendet ein Thema dauerhaft aus. | Erledigt (v11) | Nutzer |
| Archiv, Set-Files, Ersteinrichtung | Archiv aller Hinweise mit Volltextsuche und Export als Tabelle; Set-Files mit 3 Speicherplätzen und „Alles auf Standard zurücksetzen“; Ersteinrichtung beim ersten Start. | Erledigt (v11) | Nutzer |

## Erledigt in v10

| Funktion | Beschreibung | Status | Idee von |
|---|---|---|---|
| Zeitfilter für Meldungen | Ältere Meldungen (Standard: älter als 3 Tage nach Veröffentlichungsdatum) lösen keinen Alarm mehr aus und werden in „Hinweise“ ausgeblendet. Einstellbar: 24 Std., 3, 7, 30 Tage oder alle. Die SEC-Volltextsuche fragt nur noch diesen Zeitraum ab. | Erledigt (v10) | Nutzer |
| Tabelle „Ähnliche Programme“ lesbar | Nutzt die ganze Fensterbreite, Text bricht in den Zellen um, Bildlauf nach rechts und unten immer sichtbar. | Erledigt (v10) | Nutzer |
