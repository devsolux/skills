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