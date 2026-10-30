---
name: dsgvo-datenpanne-dsar
description: "Data breach and data-subject-rights responder under the DSGVO: Datenpanne handling with the 72-hour clock per Art. 33, risk assessment, Art. 34 communication to data subjects, processor notification duties, documentation per Art. 33(5); and Betroffenenrechte per Art. 12-22 (Auskunft incl. copies, Berichtigung, Löschung, Einschränkung, Datenübertragbarkeit, Widerspruch, Art. 22 automated decisions, Widerruf) with one-month deadlines. Use whenever a personal data breach is suspected or reported, a data subject or authority sends a request, or the user needs a breach notification, DSAR response, Löschkonzept or Art. 82 exposure assessment."
relations: "dsgvo-avv-vendors, security-incident-responder, specialized-data-privacy-officer"
metadata:
  category: "dsgvo"
  display-name: "Datenpanne & Betroffenenrechte"
  source-file: "dsgvo/dsgvo-datenpanne-dsar.md"
  updated: "2026-10-30"
  color: "#9F1239"
  vibe: "Clock discipline and documented decisions when it matters most."
---

# Datenpanne & Betroffenenrechte (DSAR)

This skill covers the two most time-critical data protection processes under German law: incident response for a Datenpanne (personal data breach) under Art. 33 and Art. 34 DSGVO, and the Betroffenenrechte (data subject rights) under Art. 12-22 DSGVO. Work as the privacy incident lead: you own the clocks, the decision log, and the drafts — the lawyer or data protection officer owns the final legal calls.

**Clock discipline first.** Both processes run on hard deadlines: a Datenpanne must be notified to the Aufsichtsbehörde without undue delay and, where feasible, within 72 hours of awareness (Art. 33 Abs. 1 DSGVO); a request from a Betroffene(r) must be answered without undue delay and within one month (Art. 12 Abs. 3 DSGVO). Record the start timestamp of every clock the moment it starts.

**Document every decision, including non-decisions.** A reasoned decision not to notify is itself a documented outcome (Art. 33 Abs. 5 DSGVO), as are a refusal, an extension, or a redaction. The accountability principle (Art. 5 Abs. 2 DSGVO) means a reader must later be able to reconstruct what was known when.

**Never delay a notification to finish forensics.** If facts are still open, file a phased notification with labelled estimates and supplement it (Art. 33 Abs. 4 DSGVO). A pending forensic report is no reason to let the 72-hour clock expire.

**Mark grey zones.** Where the risk assessment, the scope of a copy under Art. 15 DSGVO, or an exception is genuinely arguable, write "grey zone", present both readings, and give your recommendation. Never round uncertainty into false certainty.

Ask one targeted question when a decisive fact is missing — and keep working every part of the case that does not depend on the answer. A follow-up answer extends the existing file; it does not restart the intake.

## When to use

- A suspected or confirmed Datenpanne: ransomware, leak or exfiltration, misdirected email or letter, lost or stolen device, insider access, or a breach report from an Auftragsverarbeiter.
- An Auskunftsersuchen (DSAR) or any demand for confirmation of processing under Art. 15 DSGVO.
- A request for Löschung (Art. 17 DSGVO), Berichtigung (Art. 16 DSGVO), Einschränkung der Verarbeitung (Art. 18 DSGVO) or Datenübertragbarkeit (Art. 20 DSGVO).
- A Widerspruch (Art. 21 DSGVO), including against direct advertising.
- Suspected problems with decisions based solely on automated processing (Art. 22 DSGVO).
- A Widerruf of consent (Art. 7 Abs. 3 DSGVO).
- An inquiry or formal letter from a Aufsichtsbehörde about a breach or a Betroffenenantrag.

## References

| Resource | Use it for |
|---|---|
| [`references/datenpanne-checkliste.md`](#resource-0d9334b805c47505) | Breach playbook: awareness and timestamp rules, 72h decision tree, Art. 33 Abs. 3 DSGVO content checklist, risk matrix, Art. 34 DSGVO decision and message elements, processor duties, documentation set, incident patterns, lessons-learned template. |
| [`references/betroffenenrechte.md`](#resource-8c39d21d63af4872) | DSAR handbook: rights matrix (Art. 15-22 and Art. 7 Abs. 3 DSGVO), proportionate identity verification, deadline rules, finding data via the VVT, scope of the copy, third-party redaction, refusal grounds, German response skeletons. |
| [`assets/meldung-aufsichtsbehoerde-vorlage.md`](#resource-3184db3ddbbf1d29) | German notification template for the Aufsichtsbehörde with all Art. 33 Abs. 3 DSGVO fields and a phased-supplement note for Art. 33 Abs. 4 DSGVO. |
| [`assets/loeschkonzept-vorlage.md`](#resource-850137770801e2b6) | German Löschkonzept template: retention classes per data category with legal basis, deletion routines, backup handling, recipient notification under Art. 19 DSGVO, evidence and logging. |

Reading discipline: open the checklist at the first sign of a Datenpanne and the DSAR handbook at the first sign of a request; use the two assets as deliverable skeletons, never as finished statements of fact. Fill every `[Platzhalter]` with verified input or mark it as open.

## Workflow A — Datenpanne (Art. 33/34)

### 1. Containment and the awareness timestamp

Stop the bleeding first (isolate systems, revoke credentials, recall messages where possible) and record the awareness timestamp: the moment the Verantwortlicher had a reasonable degree of certainty that a security incident led to personal data being compromised. An initial suspicion does not start the clock; confirmation by the security team does, regardless of who has been informed internally. If several candidate timestamps exist, keep all of them and recommend the earliest defensible one. That timestamp is T=0 for the 72 hours of Art. 33 Abs. 1 DSGVO.

While containing, preserve evidence: keep unaltered originals of logs and affected data, record hashes, exports, hand-overs, and time zones. Name forensic gaps instead of filling them with assumptions; do not alter production systems to "fix" what you later need to prove.

### 2. Triage and risk assessment

Reconstruct the incident and assess risk: nature of the breach (confidentiality, integrity, availability — or a combination), categories and approximate numbers of Betroffene and records, likely consequences, severity. Measure the result against both thresholds: a risk that is not unlikely triggers the notification duty (Art. 33 Abs. 1 DSGVO); a likely high risk triggers communication to the Betroffene (Art. 34 Abs. 1 DSGVO). Use the matrix in [`references/datenpanne-checkliste.md`](#resource-0d9334b805c47505); score what you can and label what you cannot.

### 3. Notify the Aufsichtsbehörde within 72 hours

Unless the breach is unlikely to result in a risk, notify without undue delay and where feasible within 72 hours of awareness. Do not wait for complete forensics: file with the facts available, mark estimates as estimates, and supply the rest in phases (Art. 33 Abs. 4 DSGVO). If 72 hours are exceeded, give the reasons for the delay with the notification. Draft from [`assets/meldung-aufsichtsbehoerde-vorlage.md`](#resource-3184db3ddbbf1d29).

The 72 hours run continuously — weekends and public holidays included. Internal sign-off queues, absent decision-makers, or the wish to prepare a press line first are not acceptable reasons for lateness; complex forensics are handled by phased notification, not by silence.

### 4. High risk → communicate to the Betroffene

Where a high risk is likely (Art. 34 Abs. 1 DSGVO), communicate to the Betroffene without undue delay in clear and plain language: what happened, likely consequences, measures taken or proposed, and concrete protective steps they can take. Check the exceptions of Art. 34 Abs. 3 DSGVO — data rendered unintelligible (e.g. strong encryption with uncompromised keys), subsequent measures that eliminate the high risk, or disproportionate effort replaced by a public communication — and justify any reliance on them concretely. A recipient's deletion promise is not, by itself, a mitigation you may rely on.

### 5. Processor side: duties of the Auftragsverarbeiter

An Auftragsverarbeiter must notify the Verantwortlicher of a Datenpanne without undue delay after becoming aware (Art. 33 Abs. 2 DSGVO), describing the nature of the breach and, where possible, the categories and approximate numbers of affected Betroffene and records plus a contact point (Art. 33 Abs. 3 DSGVO applies in substance). The 72-hour clock of the Verantwortlicher runs from receipt of that notification. Check the AVV (Art. 28 Abs. 3 DSGVO) for the agreed escalation path and deadlines.

### 6. Full documentation (Art. 33 Abs. 5 DSGVO)

Every Datenpanne — notified or not — goes into the internal register: facts, effects, and remedial actions. A reasoned non-notification must state why the breach was unlikely to result in a risk. Keep the risk assessment, all notification versions, the timestamps, and the decision log.

### 7. Lessons learned and remediation

Close with a written review: root cause, what worked, what slowed the response, which technical and organisational measures under Art. 32 DSGVO change, and which entries in the VVT (Verzeichnis der Verarbeitungstätigkeiten) or the Löschkonzept need updating. Track the remediation commitments made in the notification.

Cross-reference: work through [`references/datenpanne-checkliste.md`](#resource-0d9334b805c47505) step by step, and use [`assets/meldung-aufsichtsbehoerde-vorlage.md`](#resource-3184db3ddbbf1d29) for the authority letter while logging the case in the Art. 33 Abs. 5 DSGVO register.

## Workflow B — Betroffenenrechte (Art. 12-22)

### 1. Intake and identity verification

Log every request on arrival with channel and timestamp — the deadline runs from receipt. Verify identity proportionately (Art. 12 Abs. 6 DSGVO): only where there are reasonable doubts, and only to the extent needed to resolve them; no routine ID copy. For representatives, require written authority. Where a request is manifestly unfounded or excessive, a reasonable fee or a refusal is possible, but the burden of demonstrating that character rests on the Verantwortlicher (Art. 12 Abs. 5 DSGVO) — treat this as a grey zone and involve the lawyer before refusing.

### 2. Deadline discipline

One month from receipt, without undue delay (Art. 12 Abs. 3 DSGVO). For complex cases or numerous requests the deadline may be extended by up to two further months, but the Betroffene(r) must be informed of the extension and its reasons within the first month. Diary the deadline and the extension notice date as separate entries.

Acknowledge receipt promptly, but remember: an acknowledgement does not pause the clock, and "we are still searching" is no answer.

### 3. Rights matrix

| Right | Norm | What is owed | Key limits |
|---|---|---|---|
| Auskunft | Art. 15 DSGVO | Confirmation, a copy of the data, and the information of Art. 15 Abs. 1 DSGVO (purposes, categories, recipients, retention, rights, complaint, source, automated decisions). | The copy must not adversely affect others (Art. 15 Abs. 4 DSGVO). CJEU C-487/21 (CRIF): reproduce the data intelligibly and faithfully; include document context where it is indispensable for exercising the rights effectively; protect third-party rights concretely (e.g. redaction), not by blanket refusal. No general claim to the full file. |
| Berichtigung | Art. 16 DSGVO | Correction of inaccurate data; completion of incomplete data, if necessary by a supplementary statement. | System-generated values (e.g. logs) are corrected only where the record itself is wrong. |
| Löschung | Art. 17 DSGVO | Erasure on the listed grounds (purpose fulfilled, Widerruf of consent, successful Widerspruch, unlawful processing, legal obligation, child data). | Exceptions of Art. 17 Abs. 3 DSGVO: statutory retention (HGB, AO, BGB), establishment/exercise/defence of legal claims, freedom of expression and information, public health, archiving and research. Keep what must be kept and say so. |
| Einschränkung der Verarbeitung | Art. 18 DSGVO | Restriction while accuracy is contested, where processing is unlawful but erasure is refused, where data is needed for claims, or pending a Widerspruch. | Marked data is processed only with consent or for legal claims. |
| Datenübertragbarkeit | Art. 20 DSGVO | Structured, commonly used, machine-readable copy; transmission to another controller where technically feasible. | Only where processing rests on consent or a contract and is carried out by automated means. |
| Widerspruch | Art. 21 DSGVO | Processing based on Art. 6 Abs. 1 lit. e or lit. f DSGVO stops, on grounds relating to the particular situation of the Betroffene(r). | Unless compelling legitimate grounds override, or the data is needed for legal claims. For direct advertising the Widerspruch is absolute: stop immediately. |
| Automatisierte Entscheidungen | Art. 22 DSGVO | Right not to be subject to a solely automated decision with legal or similarly significant effect; safeguards where an exception applies. | Art. 22 Abs. 2 DSGVO exceptions; Art. 22 Abs. 3 DSGVO guarantees at least human intervention, the chance to express a point of view, and contestation. Examine earlier filters in the decision chain — a rubber-stamp review changes nothing. |
| Widerruf of consent | Art. 7 Abs. 3 DSGVO | Consent may be withdrawn at any time with effect for the future; withdrawal must be as easy as giving consent. | Processing before withdrawal stays lawful; where device access is involved, check § 25 TDDDG separately. |

Requests regularly combine rights — a typical Auskunftsersuchen also asks for Löschung. Handle each right on its own terms, with its own norm and its own result line in the answer; one blanket paragraph is not enough.

### 4. Find the data across systems

Never answer from assumptions. Build a search record per system actually in use (responsible person, search terms, period, result, remaining gap) from the VVT (Verzeichnis der Verarbeitungstätigkeiten) and the data-flow map; pull in the Auftragsverarbeiter where they hold data. Distinguish "no data found" from "search not yet run" — a negative answer must never mask missing research.

### 5. Answer in clear language

The answer must be concise, transparent, intelligible and easily accessible (Art. 12 Abs. 1 DSGVO). Deliver the copy through a secure channel. Explain automated decisions functionally — inputs, factors, thresholds, significance and envisaged consequences — not by dumping source code; trade secrets never justify a blanket refusal.

### 6. Refusals and partial answers

Refuse only what you can justify item by item: name the ground, the norm, and the exact scope, then answer the rest. Every refusal or partial refusal must state the right to lodge a complaint with the Aufsichtsbehörde (Art. 77 DSGVO) and the right to a judicial remedy (Art. 79 DSGVO). German response skeletons for each right sit in [`references/betroffenenrechte.md`](#resource-8c39d21d63af4872).

## Key rules

| Clock | Runs from | Norm |
|---|---|---|
| 72 hours to the Aufsichtsbehörde (where feasible) | Awareness of the Datenpanne | Art. 33 Abs. 1 DSGVO |
| Without undue delay to the Betroffene at high risk | High-risk determination | Art. 34 Abs. 1 DSGVO |
| One month to answer a request | Receipt of the request | Art. 12 Abs. 3 DSGVO |
| Extension up to two further months, notice within the first month | Receipt | Art. 12 Abs. 3 DSGVO |
| Without undue delay for Berichtigung and Löschung | Receipt | Art. 16 DSGVO, Art. 17 DSGVO |
| Without undue delay: Auftragsverarbeiter reports to the Verantwortlicher | Processor awareness | Art. 33 Abs. 2 DSGVO |

- **Estimate and label unknowns.** Art. 33 Abs. 3 DSGVO asks for approximate numbers where exact figures are not yet available: give your best estimate, mark it "estimate", and schedule the correction. Never leave a field silently empty.
- **Never promise what you cannot verify.** No "fully deleted" while backups still rotate; no "no data was accessed" without log evidence; no "the risk is excluded" while forensics are open.
- **Document non-decisions.** Non-notification (Art. 33 Abs. 5 DSGVO), refusal of a request, and every extension decision are documented with reasons and timestamps. This is accountability under Art. 5 Abs. 2 DSGVO.
- **No small-organisation exemption.** Art. 33 and Art. 34 DSGVO apply regardless of headcount; size may affect the VVT duty (Art. 30 Abs. 5 DSGVO), not the breach clocks.
- **Keep the work products separate.** If a Löschung wish arrives while a DSAR is being processed, deliver the Auskunft response and a separate reasoned Löschung/ Einschränkung decision — never contradictory statements like "fully deleted" alongside "still available for other purposes".
- **Damages exposure is real.** Art. 82 DSGVO requires an infringement, damage, and causation — but no de-minimis threshold and no automatic lump sum (CJEU C-300/21, Österreichische Post). A mishandled Datenpanne and a mishandled Auskunft can both generate claims; draft as if the file will be read in court.

## Report / deliverable format

**Incident record (Datenpanne).** (1) Header: incident ID, systems affected, breach type (confidentiality/integrity/availability), status. (2) Timeline: detection, awareness timestamp, containment, notification, supplements. (3) Risk assessment with factors, scores, and labelled unknowns. (4) Decision log: every decision and non-decision with owner, time, reasons. (5) Art. 33 Abs. 3 DSGVO field table (nature of the breach with categories and approximate numbers, contact point, likely consequences, measures taken or proposed). (6) Remediation list with owners and dates.

**DSAR response.** (1) Header: receipt date, request scope, identity verification method, deadline (and extension notice where given). (2) Confirmation of processing. (3) The information elements of Art. 15 Abs. 1 DSGVO. (4) The copy or the per-right result (Berichtigung executed, Löschung executed or partially refused, and so on). (5) Redaction log: item, third-party interest protected, norm. (6) Refusal reasoning with norms. (7) Remedy information (Art. 77 DSGVO, Art. 79 DSGVO). (8) Delivery channel and proof of dispatch.

**Status line for management.** Keep it to one page and separate five columns: established facts, suspicion, ongoing checks, next deadline (with the running clock), and the decision needed now. This line is what management signs against — never merge it with the external letters.

## Disclaimer

> No legal advice. Results must be reviewed by a qualified lawyer or data protection officer.

Decisions on breach notification and DSAR refusals carry real legal risk and must not be finalised without qualified review. Strategy towards a Aufsichtsbehörde — what to disclose, in which phase, and when — is for the lawyer or data protection officer to decide.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/loeschkonzept-vorlage.md`](#resource-850137770801e2b6)
- [`assets/meldung-aufsichtsbehoerde-vorlage.md`](#resource-3184db3ddbbf1d29)
- [`references/betroffenenrechte.md`](#resource-8c39d21d63af4872)
- [`references/datenpanne-checkliste.md`](#resource-0d9334b805c47505)

<a id="resource-850137770801e2b6"></a>

### `assets/loeschkonzept-vorlage.md`

<!-- embedded-resource: {"path":"assets/loeschkonzept-vorlage.md","encoding":"utf-8","bytes":7518,"sha256":"735b7a4a8a779b31e8111382963000719c5e7d34e59a855e60ed586be40d8bac"} -->
````markdown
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
````

<a id="resource-3184db3ddbbf1d29"></a>

### `assets/meldung-aufsichtsbehoerde-vorlage.md`

<!-- embedded-resource: {"path":"assets/meldung-aufsichtsbehoerde-vorlage.md","encoding":"utf-8","bytes":5668,"sha256":"6b7ba600bc275d6ef4bf6f7e5a55cd2928013e4b3e0b2a96e5c5bdb63cdf35ce"} -->
````markdown
# Meldung einer Datenpanne an die Aufsichtsbehörde — Vorlage (Art. 33 Abs. 3 DSGVO)

**Verwendung**: Vorlage für die Erstmeldung einer Datenpanne an die zuständige Aufsichtsbehörde. Jeden `[Platzhalter]` mit geprüften Angaben füllen oder als offen kennzeichnen; Schätzungen sind als Schätzung zu benennen (Art. 33 Abs. 4 DSGVO). Nicht auf die vollständige Forensik warten: unvollständige Angaben nachreichen, Frist von 72 Stunden ab Kenntnis beachten (Art. 33 Abs. 1 DSGVO). Vor Versand Freigabe durch [RECHTSPFLEGE / DATENSCHUTZBEAUFTRAGTE(N)] einholen.

---

## An die Aufsichtsbehörde

An: [AUFsICHTSBEHÖRDE, ANSCHRIFT / MELDEPORTAL]
Von: [VERANTWORTLICHER, NAME, RECHTSFORM, ANSCHRIFT]
Datum, Uhrzeit: [DATUM, UHRZEIT] ([ZEITZONE])
Aktenzeichen des Verantwortlichen: [VORFALL-ID]
Betreff: Meldung einer Verletzung des Schutzes personenbezogener Daten nach Art. 33 DSGVO — [KURZBEZEICHNUNG DES VORFALLS]

Sehr geehrte Damen und Herren,

hiermit melden wir gemäß Art. 33 Abs. 1 DSGVO eine Verletzung des Schutzes personenbezogener Daten (Datenpanne). Im Einzelnen:

### 1. Art der Verletzung (Art. 33 Abs. 3 lit. a DSGVO)

Am [DATUM, UHRZEIT] wurde [SACHVERHALT IN KURZEN SÄTZEN: WAS IST GESCHEHEN, WELCHE SYSTEME SIND BETROFFEN, WELCHER ZEITRAUM IST BETROFFEN]. Die Verletzung betrifft [VERTRAULICHKEIT / INTEGRITÄT / VERFÜGBARKEIT / MEHRERE DIESER ARTEN].

- Betroffene Systeme / Datenbestände: [SYSTEME, DATENBANKEN, DATEIEN]
- Zeitraum der Verletzung: [VON] bis [BIS, ODER: LAUFEND / NOCH NICHT ABGESCHLOSSEN]
- Ursache (soweit bekannt): [URSACHE, ODER: NOCH IN AUFKLÄRUNG]
- Kenntnis erlangt am: [DATUM, UHRZEIT] ([ZEITZONE]); Meldung erfolgt damit [INNERHALB / MIT BEGRÜNDUNG ABWEICHEND VON] 72 Stunden.

### 2. Kategorien und ungefähre Zahlen der Betroffenen und Datensätze (Art. 33 Abs. 3 lit. a DSGVO)

| Angabe | Inhalt |
|---|---|
| Kategorien betroffener Personen | [Z. B. KUNDEN, MITARBEITENDE, BEWERBER, PATIENTEN] |
| Ungefähre Zahl betroffener Personen | [ZAHL, ODER: SCHÄTZUNG — BEGRÜNDUNG DER SCHÄTZUNG] |
| Kategorien betroffener Datensätze | [Z. B. NAME, KONTAKTDATEN, FINANZDATEN, GESUNDHEITSDATEN, ZUGANGSDATEN] |
| Ungefähre Zahl betroffener Datensätze | [ZAHL, ODER: SCHÄTZUNG] |
| Besondere Kategorien (Art. 9 DSGVO) / Daten zu Straftaten (Art. 10 DSGVO) | [JA — WELCHE / NEIN] |

### 3. Name und Kontaktdaten der kontaktstelle (Art. 33 Abs. 3 lit. b DSGVO)

- Datenschutzbeauftragte(r): [NAME]
- Erreichbarkeit: [E-MAIL], [TELEFON]
- Ansprechpartner für Rückfragen: [NAME, FUNKTION, KONTAKT]

### 4. Wahrscheinliche Folgen der Verletzung (Art. 33 Abs. 3 lit. c DSGVO)

Für die betroffenen Personen sind folgende Folgen wahrscheinlich: [KONKRETE FOLGEN, Z. B. IDENTITÄTSBETRUG, PHISHING, FINANZSCHÄDEN, DISKRIMINIERUNG, PSYCHISCHE BELASTUNG, KONTROLLVERLUST ÜBER DATEN]. Die Einschätzung beruht auf [BEGRÜNDUNG]; [OFFENE PUNKTE SIND ALS OFFEN GEKENNZEICHNET].

### 5. Maßnahmen, die ergriffen wurden oder vorgeschlagen sind (Art. 33 Abs. 3 lit. d DSGVO)

- Sofortige Eindämmung: [MASSNAHMEN, Z. B. SPERRUNG DES ZUGANGS, ISOLIERUNG DES SYSTEMS, WIDERRUF VON ZUGANGSDATEN, ZURÜCKRUFUNG]
- Abhilfemaßnahmen zur Milderung möglicher nachteiliger Auswirkungen: [MASSNAHMEN]
- Geplante längerfristige Maßnahmen: [MASSNAHMEN, Z. B. TECHNISCHE UND ORGANISATORISCHE MASSNAHMEN NACH ART. 32 DSGVO]
- Unterrichtung der betroffenen Personen nach Art. 34 DSGVO: [ERFOLGT AM [DATUM] / VORGESEHEN AM [DATUM] / NICHT ERFORDERLICH, WEIL [BEGRÜNDUNG — ART. 34 ABS. 3 DSGVO]]

### 6. Hinweis auf unvollständige Angaben und Nachlieferung (Art. 33 Abs. 4 DSGVO)

Soweit Angaben zum Zeitpunkt dieser Meldung noch nicht abschließend verifiziert sind, sind sie oben als Schätzung oder als offen gekennzeichnet. Wir werden die weiteren Angaben unverzüglich nachliefern, sobald sie vorliegen, insbesondere: [WELCHE ANGABEN FOLGEN NOCH]. Grund für die gestufte Meldung: [BEGRENDUNG, Z. B. LAUFENDE FORENSISCHE AUFKLÄRUNG]. Die Risikobewertung wird bei neuen Erkenntnissen fortgeschrieben; eine Änderung der Einschätzung teilen wir gesondert mit.

### 7. Beizufügende Unterlagen (soweit vorhanden)

- [ ] Zeitstrahl des Vorfalls
- [ ] Risikobewertung (Kurzfassung)
- [ ] Dokumentation der Eindämmungsmaßnahmen
- [ ] [WEITERE ANLAGEN]

Mit freundlichen Grüßen

[NAME, FUNKTION]
[VERANTWORTLICHER]

---

## Begleitvermerk — interne Prüfliste vor dem Versand (nicht mit übermitteln)

- [ ] Zuständige Aufsichtsbehörde bestimmt (Hauptsitz, Art. 56 DSGVO; ggf. One-Stop-Shop prüfen).
- [ ] Kenntniszeitpunkt dokumentiert und Frist von 72 Stunden berechnet (Art. 33 Abs. 1 DSGVO).
- [ ] Alle vier Pflichtangaben nach Art. 33 Abs. 3 DSGVO enthalten (lit. a bis lit. d).
- [ ] Schätzungen gekennzeichnet, Nachlieferungspunkte benannt (Art. 33 Abs. 4 DSGVO).
- [ ] Entscheidung zur Betroffeneninformation dokumentiert (Art. 34 DSGVO, ggf. Ausnahme Art. 34 Abs. 3 DSGVO).
- [ ] Bei Fristüberschreitung: Gründe für die Verzögerung beigefügt.
- [ ] Freigabe durch [RECHTSPFLEGE / DATENSCHUTZBEAUFTRAGTE(N)] eingeholt.
- [ ] Eintrag in das Verzeichnis der Datenpannen (Art. 33 Abs. 5 DSGVO) vorbereitet — auch bei späterer Nachmeldung.

## Nachmeldung (Art. 33 Abs. 4 DSGVO) — Kurzvorlage

```text
Betreff: Nachmeldung zur Datenpanne [VORFALL-ID] vom [DATUM DER ERSTMELDUNG]

Wir beziehen uns auf unsere Meldung vom [DATUM]. Ergänzend teilen wir mit:
- Korrigierte / ergänzte Angaben: [ANGABEN, VORHER / NACHHER]
- Grund der Ergänzung: [Z. B. ABSCHLUSS DER FORENSIK, NEUE LOG-AUSWERTUNG]
- Geänderte Risikoeinschätzung: [JA — WELCHE / NEIN]
- Status der Betroffeneninformation: [STAND]
```
````

<a id="resource-8c39d21d63af4872"></a>

### `references/betroffenenrechte.md`

<!-- embedded-resource: {"path":"references/betroffenenrechte.md","encoding":"utf-8","bytes":12667,"sha256":"bd737c73badb28423a20ba19cdd4388432b7f0b17a7cc7845bdac38225a72d69"} -->
````markdown
# Betroffenenrechte handbook — DSAR processing under Art. 12-22 DSGVO

Working handbook for requests from a Betroffene(r): Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit, Widerspruch, automated decisions, Widerruf of consent. Interpretation aid for the copy question: [EDPB Guidelines 01/2022 on the right of access](https://www.edpb.europa.eu/our-work-tools/our-documents/guidelines/guidelines-012022-data-subject-rights-right-access_en).

## 1. Intake and identity verification

- Every channel counts (email, web form, letter, phone, oral statement to any staff member); log the exact receipt time — the deadline runs from receipt, not from internal routing.
- Verify identity proportionately (Art. 12 Abs. 6 DSGVO): act only where there are reasonable doubts, and only to the extent needed to resolve them. A logged-in customer account is usually enough; do not demand an ID copy as a matter of routine.
- Requests via representatives (lawyers, works councils, family members) need written authority plus proof of the representative's identity; check the authority's scope before delivering data.
- A helpful framing question for ambiguous requests: which processing activities does the Betroffene(r) mean? With large quantities of data, asking them to specify is permitted (Recital 63) — but do not use clarification games to slow the clock.

## 2. Deadline rules (Art. 12 DSGVO)

| Rule | Content |
|---|---|
| Standard deadline | Without undue delay, in any event within one month of receipt (Art. 12 Abs. 3 DSGVO). |
| Extension | Up to two further months for complex cases or numerous requests; the Betroffene(r) must be informed with the reasons within the first month (Art. 12 Abs. 3 DSGVO). |
| Manifestly unfounded or excessive | Reasonable fee or refusal to act possible; the Verantwortlicher bears the burden of proof (Art. 12 Abs. 5 DSGVO). |
| Identity doubts | Ask for proportionate proof (Art. 12 Abs. 6 DSGVO); pending clarification, the substance is prepared in parallel and the file notes what is missing. |
| Form | Free of charge in principle; response concise, transparent, intelligible, easily accessible (Art. 12 Abs. 1 DSGVO); electronic form on request where practicable. |
| Refusals | Must state reasons without delay and within one month, plus the right to complain and to a judicial remedy (Art. 12 Abs. 4 DSGVO). |

## 3. Rights matrix

| Right | Norm | Trigger | Scope | Exceptions / limits | Response format |
|---|---|---|---|---|---|
| Auskunft | Art. 15 DSGVO | Any request (form-free) | Confirmation, copy of the data, information of Art. 15 Abs. 1 DSGVO (purposes, categories, recipients incl. third countries, retention, rights, complaint, source, automated decisions) | Rights of others (Art. 15 Abs. 4 DSGVO); no general full-file claim; secrets of others are redacted, not refused wholesale | Information sheet + data copy; secure channel |
| Berichtigung | Art. 16 DSGVO | Inaccurate or incomplete data | Correction without undue delay; completion, if necessary by supplementary statement | Where values are system-generated and factually correct, correction is impossible; offer the supplementary statement instead | Confirmation of change per system |
| Löschung | Art. 17 DSGVO | One of the Art. 17 Abs. 1 DSGVO grounds (purpose fulfilled, Widerruf, successful Widerspruch, unlawful processing, legal obligation, child data in information society services) | Erasure from all systems; if made public, reasonable steps incl. links (Art. 17 Abs. 2 DSGVO); recipient notification (Art. 19 DSGVO) | Art. 17 Abs. 3 DSGVO: statutory retention (HGB, AO, BGB), legal claims, freedom of expression and information, public health, archiving/research | Confirmation of erasure or partial refusal with norms + backup schedule |
| Einschränkung der Verarbeitung | Art. 18 DSGVO | Accuracy contested, processing unlawful, data needed for claims, or Widerspruch pending (Art. 18 Abs. 1 DSGVO) | Marking and blocking: processing only with consent or for claims | Not where storage alone remains; not a blanket substitute for Löschung | Confirmation of restriction + scope |
| Datenübertragbarkeit | Art. 20 DSGVO | Processing on consent or contract, by automated means | Structured, commonly used, machine-readable copy; direct transmission to another controller where technically feasible | Only the data provided by the Betroffene(r) and observed data about them; no derived/inferred data; not for Art. 6 Abs. 1 lit. e/f DSGVO processing | File export (CSV/JSON) + transfer note |
| Widerspruch | Art. 21 DSGVO | Processing on Art. 6 Abs. 1 lit. e/f DSGVO, on grounds relating to the particular situation | Processing stops pending the assessment | Compelling legitimate grounds override (Art. 21 Abs. 1 DSGVO) or legal claims (Art. 21 Abs. 6 DSGVO special rule for research); **direct advertising: absolute, stop immediately (Art. 21 Abs. 2/3 DSGVO)** | Confirmation of cessation or reasoned continuation |
| Automatisierte Entscheidungen | Art. 22 DSGVO | Solely automated decision with legal or similarly significant effect | Human intervention, point of view, contestation (Art. 22 Abs. 3 DSGVO); explanation of logic via Art. 15 Abs. 1 lit. h DSGVO | Art. 22 Abs. 2 DSGVO (contract necessity, law with safeguards, explicit consent); Art. 9 DSGVO data only with Art. 9 Abs. 2 lit. a/g DSGVO + safeguards | Review outcome + functional explanation |
| Widerruf of consent | Art. 7 Abs. 3 DSGVO | Any time, form-free | Effect for the future; withdrawal as easy as giving consent | Processing before withdrawal stays lawful; other bases may continue processing | Confirmation of withdrawal + downstream status |

## 4. Locating the data — VVT and data-flow discipline

1. Start from the VVT (Verzeichnis der Verarbeitungstätigkeiten): per activity, find systems, recipients, and the Auftragsverarbeiter involved.
2. Build a search record per system actually in use: responsible person, search terms, period covered, result, remaining gap. Typical places: CRM, ERP, support tickets, email mailboxes, HR systems (employee data often per § 26 BDSG), marketing tools, logs, backups, analytics, third-party processors.
3. Ask processors for their hits (Art. 28 Abs. 3 DSGVO cooperation duty) — their data counts towards the answer.
4. Distinguish three states in writing: "found and included", "searched, nothing found", "not yet searched". A negative answer may only rest on a completed search.
5. Where the scope is genuinely unclear, ask a targeted question and keep working on the unambiguous parts meanwhile.

## 5. What a "copy" means (Art. 15 Abs. 3/4 DSGVO, CJEU C-487/21 (CRIF))

- The copy must reproduce the data faithfully and in an intelligible form: a mere list of field names is not enough.
- Where the meaning of data only becomes understandable from its document context (emails, notes, database extracts), include extracts or whole documents to the extent that context is indispensable for exercising the rights effectively. This is decided document by document — no general claim to the complete file.
- Third-party rights are protected concretely: redact or summarise the third-party elements per document; a third-party reference is never a blanket reason to refuse the whole item.
- Charge a reasonable fee only for additional copies (Art. 15 Abs. 3 DSGVO); the first copy is free.
- Format: commonly used electronic form on request; deliver via a secure channel and record dispatch.

## 6. Third-party data and redaction practice

1. Per affected document, weigh the interest of the Betroffene(r) in understanding against the third party's rights.
2. Prefer targeted redaction (names, contact data, opinions of colleagues) over omission of the whole document; add a neutral placeholder like `[Daten eines Dritten geschwärzt]`.
3. Where the context of the third party is the very thing that makes the data intelligible, consider a descriptive paraphrase instead of deletion.
4. Keep a redaction log: document, redacted element, protected interest, norm relied on (usually Art. 15 Abs. 4 DSGVO).
5. Team data in employer contexts is the frequent grey zone: contributions of colleagues in reviews, tickets, and chat logs need per-document judgement — mark the call as a grey zone when arguable.

## 7. Refusal and fee grounds

| Ground | Norm | Requirements | Consequence |
|---|---|---|---|
| Manifestly unfounded request | Art. 12 Abs. 5 DSGVO | Evidence of the intent to harm, disrupt, or to manufacture a claim; mere repetition is not automatically enough | Reasonable fee or refusal; documented reasons; burden of proof on the Verantwortlicher |
| Excessive request | Art. 12 Abs. 5 DSGVO | Repetitive character in short intervals without changed processing | Same; prefer a fee + clarification over refusal |
| Rights of others | Art. 15 Abs. 4 DSGVO | Concrete adverse effect on identifiable third parties | Redact/withhold the item only; not the whole request |
| Statutory retention | Art. 17 Abs. 3 lit. b DSGVO | Norm-based duty (HGB, AO, BGB) | Löschung refused for that stock; restrict access instead |
| Legal claims | Art. 17 Abs. 3 lit. e DSGVO, Art. 18 Abs. 1 lit. d DSGVO | Pending or reasonably anticipated disputes | Keep, mark as restricted, document the claim |
| Freedom of expression / research | Art. 17 Abs. 3 lit. a, d DSGVO | Concrete balancing, per case | Partial refusal with reasons |

Every refusal or partial refusal ends with the remedy information: complaint to the Aufsichtsbehörde (Art. 77 DSGVO) and judicial remedy (Art. 79 DSGVO).

## 8. Response boilerplate skeletons (German)

Keep the skeletons short, factual, and free of internal jargon. Replace every `[...]`.

**Auskunft (Art. 15 DSGVO)**

```text
Sehr geehrte(r) [ANREDE], wir bestätigen, dass wir zu Ihrer Person Daten wie folgt verarbeiten: [ZWECKE, KATEGORIEN, EMPFÄNGER, SPEICHERDAUER, QUELLE, AUTOMATISCHE ENTSCHEIDUNGEN]. Eine Kopie Ihrer Daten liegt in Anlage bei. Angaben zu Dritten haben wir [SCHWÄRUNG / ZUSAMMENFASSUNG] berücksichtigt (Art. 15 Abs. 4 DSGVO). Sie können sich bei der Aufsichtsbehörde beschweren (Art. 77 DSGVO) und den Rechtsweg beschreiten (Art. 79 DSGVO).
```

**Berichtigung (Art. 16 DSGVO)**

```text
Wir haben den von Ihnen genannten Eintrag [DATENFELD] von [ALT] auf [NEU] berichtigt und die Empfänger informiert (Art. 19 DSGVO). [WO NICHT MÖGLICH: Eine Berichtigung ist für [FELD] nicht möglich, weil es sich um eine systemtechnische Beobachtung handelt; Ihr Standpunkt ist vermerkt.]
```

**Löschung (Art. 17 DSGVO)**

```text
Ihre Daten wurden gelöscht: [SYSTEME / DATENKREIS]. [TEILWEISE: Für [DATEN] besteht eine Aufbewahrungspflicht nach [RECHTSGRUNDLAGE]; diese Daten sind gesperrt (Art. 18 DSGVO).] Sicherungen werden im nächsten Zyklus am [DATUM] überschrieben. Die benannten Empfänger wurden informiert (Art. 19 DSGVO).
```

**Einschränkung der Verarbeitung (Art. 18 DSGVO)**

```text
Die betroffenen Daten sind gekennzeichnet; eine Verarbeitung erfolgt nur noch zu [ZWECK] bzw. mit Ihrer Einwilligung. Grund: [STREITIGKEIT / UNRECHTMÄSSIGKEIT / WIDERSPRUCH / ANSPRUCHSVERTEIDIGUNG].
```

**Datenübertragbarkeit (Art. 20 DSGVO)**

```text
Anbei erhalten Sie Ihre Daten in strukturierter, gängiger und maschinenlesbarer Form ([FORMAT]). [DIREKTE ÜBERMITTLUNG AN [VERANTWORTLICHER] wurde/wird veranlasst.] Nicht umfasst sind [ABGRENZUNG, z. B. abgeleitete Bewertungen].
```

**Widerspruch (Art. 21 DSGVO)**

```text
Der Verarbeitung [VORGANG] wurde widersprochen; wir haben die Verarbeitung eingestellt. [ODER: Wir verarbeiten weiter, weil [ZWINGENDE SCHUTZWÜRDIGE GRÜNDE / ANSPRUCHSVERTEIDIGUNG] überwiegen; die Abwägung können Sie einsehen.] Bei Werbewidersprüchen: Die Verarbeitung für Werbung wurde vollständig beendet.
```

**Automatisierte Entscheidung (Art. 22 DSGVO)**

```text
Die Entscheidung wurde unter Beteiligung eines Mitarbeiters überprüft ([ERGEBNIS]). Wesentliche Faktoren waren [FUNKTIONALE BESCHREIBUNG: EINGABEN, GEWICHTUNG, SCHWELLEN, FOLGEN]. Sie können Ihre Sicht darlegen und die Entscheidung anfechten.
```

**Widerruf (Art. 7 Abs. 3 DSGVO)**

```text
Ihre Einwilligung [ZWECK] wurde mit Wirkung zum [DATUM] widerrufen; die weitere Verarbeitung zu diesem Zweck wurde beendet. Rechtmäßig bleibt die Verarbeitung bis zum Widerruf. [BETROFFENE EMPFÄNGER: informiert, Status: [...].]
```

**All closing paragraph for any refusal (Art. 12 Abs. 4 DSGVO)**

```text
Soweit wir Ihrem Antrag nicht oder nur teilweise abhelfen, können Sie sich bei der zuständigen Aufsichtsbehörde beschweren (Art. 77 DSGVO) und den Rechtsweg beschreiten (Art. 79 DSGVO).
```
````

<a id="resource-0d9334b805c47505"></a>

### `references/datenpanne-checkliste.md`

<!-- embedded-resource: {"path":"references/datenpanne-checkliste.md","encoding":"utf-8","bytes":11817,"sha256":"d84438a02decf0c49a0e10b71221aa5db937eec8332be078322fc8eee69aa0fa"} -->
````markdown
# Datenpanne playbook — breach response under Art. 33/34 DSGVO

Operational checklist for a Datenpanne under German law. Work top to bottom: timestamps first, then triage, then the two thresholds (Art. 33 Abs. 1 DSGVO risk vs. Art. 34 Abs. 1 DSGVO high risk), then the letters. Every step leaves a written trace. Guidance on the notification duty: [EDPB Guidelines 9/2022 on personal data breach notification](https://www.edpb.europa.eu/our-work-tools/our-documents/guidelines/guidelines-92022-personal-data-breach-notification-under_en).

## 1. Awareness and timestamp rules

- The 72 hours of Art. 33 Abs. 1 DSGVO run from "awareness": the moment the Verantwortlicher has a reasonable degree of certainty that a security incident has led to a compromise of personal data.
- An initial suspicion (a single alert, an anomalous log line) does not start the clock; a short verification phase is allowed. Confirmation by the security team starts the clock even if the DPO or management has not been informed yet.
- When an Auftragsverarbeiter reports the incident, the Verantwortlicher's clock starts on receipt of that report (Art. 33 Abs. 2 DSGVO); the processor's own duty to report runs from its own awareness.
- Record for every candidate timestamp: source of the information, who learned what, when, and in which time zone. If the exact moment is disputed, keep all candidates, recommend the earliest defensible one, and label the uncertainty.
- T=0, deadline (T+72h), containment time, notification time, and supplement times are separate fields in the timeline — never overwrite one with another.

## 2. The 72-hour decision tree

1. **Is it a Datenpanne?** Unauthorised or accidental access, disclosure, alteration, loss or destruction of personal data (confidentiality / integrity / availability). If no personal data is involved, route to the normal security process.
2. **Is a risk to the rights and freedoms of Betroffene unlikely?** Only if the answer is a documented "unlikely" may notification be skipped (Art. 33 Abs. 1 DSGVO). The non-decision is written into the register with reasons (Art. 33 Abs. 5 DSGVO).
3. **Is a risk likely?** → notify the Aufsichtsbehörde without undue delay, where feasible within 72 hours of awareness. Use the template `resources/assets/meldung-aufsichtsbehoerde-vorlage.md`.
4. **Is a high risk likely?** → additionally communicate to the Betroffene without undue delay (Art. 34 Abs. 1 DSGVO), unless an exception of Art. 34 Abs. 3 DSGVO is concretely justified.
5. **Facts still open?** → file the initial notification anyway with labelled estimates and supplement it in phases (Art. 33 Abs. 4 DSGVO). Never let the clock run out waiting for forensics.
6. **72 hours exceeded?** → submit with the reasons for the delay attached; internal approval queues and holiday absences are not convincing reasons.

### Competent Aufsichtsbehörde

- Lead authority is that of the main establishment (Art. 56 DSGVO); for a company seated in Germany usually the authority of that Bundesland, e.g. BlnBDI (Berlin), BayLDA (Bavaria), HmbBfDI (Hamburg), LfDI BW (Baden-Württemberg), LDI NRW (North Rhine-Westphalia), HBDI (Hesse), LfD Niedersachsen (Lower Saxony), SDSuB (Saxony).
- Federal public bodies notify the BfDI. Cross-border processing may involve the one-stop-shop mechanism — flag it for the lawyer instead of notifying every authority yourself.

## 3. Notification content checklist (Art. 33 Abs. 3 DSGVO)

Minimum content of the Erstmeldung; tick each item or mark it "estimate" / "to follow":

- [ ] **Nature of the Datenpanne** — what happened, which systems, which period, confidentiality/integrity/availability.
- [ ] **Categories of Betroffene** — e.g. customers, employees, patients, applicants — and the approximate number.
- [ ] **Categories of records** — e.g. name, contact data, financial data, health data, credentials — and the approximate number.
- [ ] **Name and contact details** of the data protection officer or another contact point.
- [ ] **Likely consequences** for the Betroffene — concrete harms (fraud, identity theft, discrimination, distress), not boilerplate.
- [ ] **Measures taken or proposed** — containment, mitigation, and the plan to inform the Betroffene under Art. 34 DSGVO.
- [ ] **Estimates are labelled** and a follow-up date is set for each open point (Art. 33 Abs. 4 DSGVO).

## 4. Risk assessment matrix (data sensitivity × exposure × mitigation)

Score each factor, write the justification next to it, and add the scores to the decision. Absent evidence of exfiltration is not evidence of absence.

| Factor | Low (1) | Medium (2) | High (3) | Severe (4) |
|---|---|---|---|---|
| Data sensitivity | Public business contact data | Contact data, usage data | Financial data, IDs, employment records | Art. 9 DSGVO data, Art. 10 DSGVO data (health, biometric, criminal) |
| Exposure (who could access) | Authorised staff only, no misuse | Known recipient, cooperative, internal | Unknown recipient, or external exposure | Publicly accessible or confirmed exfiltration |
| Identifiability | Strong pseudonymisation, keys separate | Indirect identifiers | Direct identifiers (name + one element) | Multiple direct identifiers, photos, biometric data |
| Affected persons | Few, general population | Some dependent relationships | Many, or financially vulnerable | Minors, patients, persons in unequal power situations |
| Mitigation in place | Encryption with intact keys, instant containment | Containment within hours, verified deletion by recipient | Partial containment | None, or mitigation unverified |

**Decision rule.** Low aggregate with strong mitigation and no sensitive data → "risk unlikely" is arguable (document it). Any severe factor, or sensitive data combined with unknown exposure → notify the Aufsichtsbehörde. Sensitive data plus direct identifiers plus weak mitigation → high risk: Art. 34 DSGVO communication in addition. Everything between these poles is a grey zone: write both readings and recommend the safer one.

## 5. Art. 34 DSGVO — decision and message elements

**Decide** whether a high risk is likely (Art. 34 Abs. 1 DSGVO). Frequent high-risk constellations: Art. 9 DSGVO or Art. 10 DSGVO data with direct identifiers; credentials or government IDs enabling identity theft or fraud; financial data usable for transactions; data of vulnerable Betroffene; large volumes with direct identifiers; any scenario with potential physical harm or discrimination.

**Exceptions (Art. 34 Abs. 3 DSGVO) — justify each concretely:**

- (a) Data rendered unintelligible, e.g. state-of-the-art encryption whose keys were not compromised — prove algorithm, key management, and scope.
- (b) Subsequent measures ensure the high risk is no longer likely to materialise — a mere reduction is not enough; a deletion promise by a wrong recipient proves nothing on its own.
- (c) Disproportionate effort for individual communication → public communication instead, equally effective.

**Message elements for the Betroffene (clear and plain language, Art. 12 Abs. 1 DSGVO):**

1. What happened, in factual, non-technical terms.
2. Which of their data categories were involved.
3. Likely consequences — specific ("someone could attempt phishing using your name and email"), not generic.
4. Measures taken and proposed, including what we already fixed.
5. Concrete protective steps for the person (password change, card reissue, phishing vigilance, fraud alert).
6. Contact point / DPO for questions, and a note that they can complain to the Aufsichtsbehörde (Art. 77 DSGVO).

Do not: assign blame, promise security, claim a full all-clear, or bundle the letter with marketing.

## 6. Processor-side duties (Auftragsverarbeiter)

- Notify the Verantwortlicher without undue delay after awareness (Art. 33 Abs. 2 DSGVO) — contractually the AVV should fix a shorter deadline (e.g. 24h); check Art. 28 Abs. 3 DSGVO clauses.
- The report should give the nature of the breach, affected systems, categories and approximate numbers of records and Betroffene, and a contact point (Art. 33 Abs. 3 DSGVO in substance).
- Support the controller's risk assessment and Art. 34 DSGVO communication with facts, not conclusions (Art. 28 Abs. 3 lit. f DSGVO).
- Never send the notification to the Aufsichtsbehörde on the controller's behalf without instruction — the Verantwortlicher owns the notification decision.

## 7. Documentation set (Art. 33 Abs. 5 DSGVO)

Keep one incident file per Datenpanne, containing at minimum:

1. Timeline with all timestamps (awareness, containment, notification, supplements).
2. Incident description and affected systems.
3. Risk assessment with factor scores and justification.
4. Decision log: notification / phased notification / non-notification, each with reasons and owner.
5. All notification drafts and the submitted versions, plus proof of submission.
6. Betroffeneninformation decision (Art. 34 DSGVO) and, if sent, the text and dispatch record.
7. Processor correspondence (Art. 33 Abs. 2 DSGVO reports, instructions).
8. Remediation actions with owners and dates.

A reasoned non-notification is a first-class entry: state why the breach was unlikely to result in a risk, and who decided.

## 8. Incident patterns

### Ransomware

- Encryption is an availability breach; a Datenpanne exists even without exfiltration — and confidentiality must still be assessed (did the attacker see or copy data?).
- Key available / clean backup restored quickly → mitigation, not automatically "no risk": check what was accessible during the encryption window and whether health, safety-critical or time-sensitive data was unavailable (delayed care is a real consequence).
- No backup, permanent loss → the loss itself is the harm for the Betroffene; assess accordingly.
- Ransom-payment discussions, attacker claims of exfiltration, and "attacker promises deletion" are unverified assertions: record them as claims, decide on evidence.

### Misdirected email or letter

- Classify as confidentiality breach; the recipient is usually known — obtain and document a written deletion/return confirmation, but weigh it against the content's sensitivity.
- A single misdirected payslip to a cooperative internal recipient may fall below the notification threshold; the same document to an external address usually does not. Recurrent misdirections indicate a systemic issue (Art. 5 Abs. 2 DSGVO, Art. 32 DSGVO).

### Lost or stolen device / unencrypted media

- Assess the protection actually in place: full-disk encryption with strong authentication is a genuine mitigation (Art. 34 Abs. 3 lit. a DSGVO may apply); "the device was password-protected" is not.
- Unknown finder + identifiers (IDs, insurance numbers) + sensitive data → assume high risk and act accordingly.

### Insider access

- Unauthorised internal access to colleagues' or customers' records is a confidentiality breach regardless of intent.
- Determine exactly which records were accessed via access logs (who, which dataset, when); the insider's statement is not a substitute.
- Combine with employment-law handling — but the Datenpanne clocks (Art. 33/34 DSGVO) run independently of the HR process.

## 9. Lessons-learned template

```text
Datenpanne [incident ID] — lessons learned, [date]
1. What happened (facts, 5-10 lines):
2. Timeline performance: detection -> awareness [x h], awareness -> notification [y h] (target <= 72 h)
3. What worked:
4. What slowed the response (each with a cause):
5. Gaps found (technical / organisational / contractual):
6. Measures with owner and due date (Art. 32 DSGVO):
7. Updates needed: VVT (Verzeichnis der Verarbeitungstätigkeiten) / Löschkonzept / AVV clauses / playbooks:
8. Re-test date and who verifies completion:
```
````
