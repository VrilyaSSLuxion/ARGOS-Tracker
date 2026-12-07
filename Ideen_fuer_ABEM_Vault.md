# Ideen für die ABEM Vault – aus dem ARGOS-Tracker übernehmen

Gesammelt beim Vergleich der beiden Programme (20.11.2026). Für die nächste Vault-Version.
Vorlage: ARGOS-Tracker ab Version 11 (Quellcode `app\web\index.html`).

## Vom Nutzer gewünscht
1. **„Ähnliche Programme“ – Spalte „Art“ in verschiedenen Farben** wie im Tracker (Open Source violett, kostenlos grün, Freemium orange, kostenpflichtig rot). Der deutliche Rahmen der Vault bleibt.
2. **Knopf „Programm beenden“** unten in der Reiterspalte, gleich groß wie die Reiter, mit Rückfrage („Programm ganz beenden?“).
3. **Version mit Datum links unten** im Einstellungsfenster, z. B. „Version 13 · erstellt 19.11.2026“ – ohne erst „Über“ öffnen zu müssen.
4. **„Ähnliche Programme“: Spalte „Nr.“** immer so breit, dass **2 Ziffern** nebeneinander passen, ohne Umbruch („19“ statt „1“ über „9“) – aber auch nicht breiter als nötig.
5. **Kopfbereich über den Reitern** im Einstellungsfenster wie im Tracker: oben links das Radar-Symbol mit dem Programmnamen und der Bedeutung der Buchstaben (beim Tracker „ARGOS-Tracker / Augur · Radar · Gold · Omen · Signal“, bei der Vault „ABEM Vault / Aeternum · Blackbox · Echo · Mnemos · Vault“), darunter das große Logo, erst darunter die Reiter. Bisher beginnt die Vault direkt mit den Reitern („Leiste“, „Blöcke“ …).
6. **Englisch wirklich vollständig**: Beim Umschalten auf EN muss **jeder** Text englisch werden – nicht nur Überschriften und Beschreibungen. Bisher bleibt in der Vault z. B. im Reiter **„Alarme“** und in **„Änderungen“** einiges deutsch. Dazu gehören auch Auswahllisten, Knöpfe, Info-Texte (ⓘ), Rückfragen, Meldungen und alle **Tabelleninhalte** („Geplant“, „Ähnliche Programme“, „Änderungen“ usw.). Lösung im Tracker: englische Felder in den Daten (`*_en`) plus Wörterbuch `lang_en.js`; Tabellen werden beim Sprachwechsel neu gezeichnet.
7. **Trennstriche zwischen allen Spalten** in den Tabellen („Geplant“, „Ähnliche Programme“), damit es wie eine richtige Tabelle aussieht – falls sie in der Vault fehlen.
8. **Eingeklappte Leiste nur so breit wie nötig**: Wenn man die Vault-Leiste einklappt, geht sie bisher über die **ganze Bildschirmbreite**. Sie soll – wie die eingeklappte Leiste im Tracker – nur so breit sein, wie ihr Inhalt Platz braucht, **mittig** sitzen und links und rechts Abstand lassen.
- **A. Keine Silbentrennung in Tabellen**: Wörter wie „Kostenpflichtig“ nie als „Kostenpflicht-“ / „ig“ umbrechen, auch nicht bei schmalem Fenster. Umbruch nur zwischen ganzen Wörtern („Freemium“ / „(API)“ ist okay). Lösung im Tracker: `hyphens:manual` statt `auto`, Art-Kennzeichen mit `white-space:nowrap`.
- **B. „Geplant“ sortierbar**: Klick auf eine Spaltenüberschrift (Funktion, Beschreibung, Status, Idee von) sortiert wie im Windows-Explorer, zweiter Klick umgekehrt, Pfeil ▲/▼ zeigt die Richtung.
- **C. „Ähnliche Programme“ – Spalte „Umsetzung“** hinter „Idee für mein Programm“: grün „✔ Eingebaut“, orange „Noch einbauen“, „Geplant“, „Für später“ oder „– (keine Idee)“.

## Beim Vergleich aufgefallen (Vorschläge – bitte erst abstimmen)
9. **Sortieren per Klick auf die Spaltenüberschrift** (wie im Windows-Explorer, 2. Klick umgekehrt) in „Ähnliche Programme“, „Geplant“ und im Chat-Archiv.
10. **Benachrichtigung aufs Handy** für Vault-Alarme (Limit wieder frei, Claude wartet auf dich, Claude ist fertig) über **Telegram** oder **ntfy** – wie im Tracker.
11. **Hinweis beim Schließen**: „Fenster schließen – das Programm läuft unten rechts weiter“ mit „Nicht mehr fragen“.
12. **Farbwelten wählbar** (Schwarz-Gold-Violett / Gold-Grau / Klassisch hell) wie im Tracker unter Einstellungen → Aussehen.
13. **„Geplant“ zusätzlich als Datei** GEPLANT.md im Programmordner, automatisch aus einer Liste erzeugt – praktisch zum Weitergeben.
14. **Tabelle „Ähnliche Programme“ zusätzlich als Excel-Datei** (wie Aehnliche_Programme_Vergleich.xlsx beim Tracker).
15. **Reihenfolge mehrerer Leisten**: Hinweis im ⓘ (wer zuerst startet, sitzt unten) und Knopf „Jetzt über andere Leisten setzen“ – im Tracker v11.
16. **Info-Kreise (ⓘ) getrennt abschaltbar**: überall / nur Leiste aus / nur Einstellungen aus / überall aus – im Tracker v11.
