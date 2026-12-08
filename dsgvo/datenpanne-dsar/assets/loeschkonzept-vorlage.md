# Löschkonzept — Vorlage (Art. 5 Abs. 1 lit. e, Art. 17, Art. 30 Abs. 1 lit. f DSGVO)

**Verwendung**: Vorlage für ein Löschkonzept des Verantwortlichen. Gliederung orientiert sich an DIN 66398: jede Datenart erhält eine Löschklasse, einen Startzeitpunkt für die Frist und eine dokumentierte Umsetzung. Jede Verarbeitung aus dem Verzeichnis der Verarbeitungstätigkeiten (VVT) braucht hier eine Zeile. Jeden `[Platzhalter]` füllen; Zeilen ohne Beleg streichen. Das Löschkonzept ist ein internes Dokument — die Fristen müssen mit der Datenschutzerklärung (Art. 13 Abs. 2 lit. a DSGVO) und dem VVT (Art. 30 Abs. 1 lit. f DSGVO) übereinstimmen.

Gesetzliche Aufbewahrungsfristen ändern sich; die Spalte `[Rechtsgrundlage]` vor Auslieferung prüfen. Typische Grundlagen: § 257 HGB, § 147 AO, § 195 BGB (Verjährung), § 630f Abs. 3 BGB (Patientenakte), § 15 Abs. 4 AGG (Bewerbungen). Wo keine gesetzliche Frist besteht, ist die Frist eine Abwägung des Verantwortlichen — sie muss begründet sein.

---

## Löschkonzept [FIRMA]

| | |
|---|---|
| Verantwortlicher | [FIRMA, RECHTSFORM, ANSCHRIFT] |
| Verantwortlich für das Löschkonzept | [NAME, FUNKTION] |
| Stand | [DATUM] |
| Nächste Überprüfung | [DATUM — spätestens jährlich und bei jeder neuen Verarbeitung] |

### 1. Zwecke und Zweckfortfall

| Verarbeitung / Zweck | Rechtsgrundlage (Art. 6 DSGVO) | Ende des Zwecks | Folge für die Daten |
|---|---|---|---|
| [ZWECK, Z. B. VERTRAGSDURCHFÜHRUNG] | [RECHTSGRUNDLAGE] | [EREIGNIS, Z. B. VERTRAGSENDE] | [LÖSCHUNG NACH FRIST / SPERRUNG] |
| [ZWECK] | [RECHTSGRUNDLAGE] | [EREIGNIS] | [FOLGE] |

Grundsatz: Mit dem Zweckfortfall entfällt die Rechtsgrundlage; die Daten werden gelöscht, sofern keine Aufbewahrungspflicht oder kein berechtigtes Interesse an der Anspruchsverteidigung entgegensteht (Art. 17 Abs. 3 DSGVO). Ein Widerruf der Einwilligung (Art. 7 Abs. 3 DSGVO) beendet die Verarbeitung zu diesem Zweck mit Wirkung für die Zukunft.

### 2. Löschklassen (Vorschlag — anpassen)

| Klasse | Frist ab Startzeitpunkt | Typische Verwendung |
|---|---|---|
| L1 | [Z. B. SOFORT BIS 24 STUNDEN NACH ZWECKERREICHUNG] | Temporäre Uploads, Session-Daten, Spam-Einsendungen |
| L2 | [Z. B. 7–14 TAGE] | Server- und Zugriffslogs, Fehlerprotokolle mit IP-Adresse |
| L3 | [Z. B. 30–90 TAGE] | Monitoring-Daten, Support-Chats ohne Folgegeschäft, Backups |
| L4 | [Z. B. 6 MONATE] | Kontaktanfragen ohne Folgegeschäft, Bewerbungen nach Absage |
| L5 | [Z. B. 3 JAHRE NACH JAHRESENDE] | Nachweise (Einwilligungen, Widerrufe) bis zum Ablauf der Verjährung |
| L6 | [Z. B. 6 JAHRE NACH JAHRESENDE] | Handels- und Geschäftsbriefe, Buchungsbelege |
| L7 | [Z. B. 8–10 JAHRE NACH JAHRESENDE] | Bücher, Jahresabschlüsse, sonstige steuerlich relevante Unterlagen |
| [LX] | [FRIST] | [WEITERE DATENART NACH ABWÄGUNG] |

### 3. Datenarten, Aufbewahrungsfristen und Rechtsgrundlagen

| Datenart | Quelle (System / VVT) | Klasse | Startzeitpunkt der Frist | [Rechtsgrundlage] der Frist | Wo gespeichert (alle Speicherorte) | Umsetzung (Fundstelle) | Status |
|---|---|---|---|---|---|---|---|
| [DATENART] | [SYSTEM / VVT-NUMMER] | [KLASSE] | [Z. B. ZUGRIFF, VERTRAGSENDE, JAHRESENDE] | [Rechtsgrundlage] | [DATENBANK, POSTFACH, CRM, LOG, BACKUP] | [CRON / TTL / MANUELL — FUNDSTELLE] | [S/A/—] |
| [DATENART] | [SYSTEM] | [KLASSE] | [STARTZEITPUNKT] | [Rechtsgrundlage] | [SPEICHERORTE] | [UMSETZUNG] | [S/A/—] |
| [DATENART] | [SYSTEM] | [KLASSE] | [STARTZEITPUNKT] | [Rechtsgrundlage] | [SPEICHERORTE] | [UMSETZUNG] | [S/A/—] |

Status-Schlüssel: **(S)** = Löschung im Code oder in der Konfiguration nachgewiesen (Fundstelle angegeben); **(A)** = Angabe ohne Nachweis; **(—)** = nicht umgesetzt → Befund. Eine Angabe (A) nie ohne Prüfung zu (S) hochstufen.

### 4. Löschroutinen und Umsetzung

- **Automatisiert**: [LÖSCHROUTINE JE SYSTEM — CRON-JOB, TTL, RETENTION-EINSTELLUNG, EDGE-FUNKTION; FUNDSTELLE ODER SCREENSHOT]
- **Manuell**: [VERANTWORTLICHE PERSON, TURNUS, DOKUMENTATIONSWEG]
- **Alle Speicherorte**: Eine Löschung in der Hauptdatenbank genügt nicht, solange dieselben Daten in [POSTFACH / CRM / LOG / TOOL / BACKUP] liegen; die Spalte „Wo gespeichert“ wird vollständig abgearbeitet.
- **Sperrung statt Löschung** (Art. 18 DSGVO, § 35 Abs. 3 BDSG): Steht eine Aufbewahrungspflicht der Löschung entgegen, werden die Daten unter Zweckbindung gesperrt; der Zweck wird dokumentiert.
- **Anonymisierung**: Wo eine Löschung technisch erst im nächsten Rotationszyklus möglich ist, wird die Daten vorher unkenntlich gemacht, soweit [PSEUDONYMISIERUNG KEINE ANONYMITÄT IST — PRÜFEN].

### 5. Backups

| Backup-Typ | Speicherort / Region | Rotationszyklus | Verhalten bei Löschung |
|---|---|---|---|
| [VOLLBACKUP] | [ORT, REGION] | [ZYKLUS] | Gelöschte Daten verschwinden erst mit dem nächsten Zyklus am [DATUM] |
| [INKREMENTELL / SNAPSHOT] | [ORT] | [ZYKLUS] | [VERHALTEN] |

- Wiederherstellungen dürfen gelöschte Datensätze nicht unbemerkt zurückbringen: Bei einer Wiederherstellung ist die Löschung erneut auszuführen und zu dokumentieren.
- In der Antwort auf eine Löschungsanfrage wird der tatsächliche Überschreibungszeitpunkt genannt, nicht „vollständig gelöscht“.

### 6. Empfängerinformation (Art. 19 DSGVO)

| Empfänger | Übermittelte Daten | Anlass (Löschung / Berichtigung / Einschränkung) | Informiert am | Bestätigung |
|---|---|---|---|---|
| [EMPFÄNGER / AUFTRAGSVERARBEITER] | [DATENKREIS] | [ANLASS] | [DATUM] | [ERWARTET / LIEGT VOR] |

- Jede Löschung, Berichtigung und Einschränkung der Verarbeitung wird den Empfängern mitgeteilt, sofern nicht unmöglich oder unverhältnismäßig (Art. 19 DSGVO); auf Wunsch der betroffenen Person werden die Empfänger benannt.
- Auftragsverarbeiter erhalten eine Löschweisung mit Frist und Nachweispflicht (Art. 28 Abs. 3 DSGVO).

### 7. Löschungsanfragen betroffener Personen (Art. 17 DSGVO)

- Eingang über [KANAL]; Frist: unverzüglich, in jedem Fall binnen eines Monats (Art. 12 Abs. 3 DSGVO).
- Prüfung: [LÖSCHUNGSGRUND ART. 17 ABS. 1 DSGVO] — [AUSNAHME ART. 17 ABS. 3 DSGVO, Z. B. AUFWAHRUNGSPFLICHT / ANSPRUCHSVERTEIDIGUNG].
- Teilweise Löschung: gelöschter und gespelter Datenkreis getrennt ausweisen; Begründung an die betroffene Person mit Rechtsbehelfsbelehrung (Art. 77, Art. 79 DSGVO).
- Löschung bei Empfängern veranlassen (Art. 19 DSGVO); Ergebnis im Protokoll (Abschnitt 8) festhalten.

### 8. Nachweisführung und Protokoll

| Datum | Datenart / Vorgang | Menge / Zeitraum | Ausgeführt von | Nachweis (Log, Screenshot, Bestätigung) |
|---|---|---|---|---|
| [DATUM] | [DATENART ODER VORGANG, Z. B. LÖSCHLAUF, LÖSCHUNGSANFRAGE] | [UMFANG] | [NAME / JOB] | [FUNDSTELLE] |

- Das Protokoll belegt Ausführung, Umfang und Zeitpunkt jeder Löschung; es enthält keine gelöschten Inhalte selbst, sondern nur Metadaten über den Vorgang.
- Für Wiedereintrittssperren (Abwehr erneuter Anfragen) wird nur ein minimaler Nachweis [DATENSCHUTZMINIMIERT] geführt.

### 9. Überprüfung

- Turnusmäßige Kontrolle: [TURNUS], durch [VERANTWORTLICHE PERSON].
- Anlassbezogene Aktualisierung bei neuer Verarbeitung, geänderter Rechtslage oder nach einem Vorfall (Datenpanne).
- Abgleich mit VVT und Datenschutzerklärung: [VERFAHREN, Z. B. QUARTALSWEISER ABGLEICH].

---

*Hinweis: Diese Vorlage ist eine Arbeitshilfe und ersetzt keine Rechtsberatung. Aufbewahrungsfristen und Rechtsgrundlagen sind vor Verwendung zu prüfen.*