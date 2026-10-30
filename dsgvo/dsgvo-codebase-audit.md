---
name: dsgvo-codebase-audit
description: "Static privacy audit of source code for personal-data risks: dependency and third-party origin scanning, storage and identifier detection, server-side PII egress mapping, data-flow maps, and a Verzeichnis von Verarbeitungstätigkeiten (VVT) per Art. 30 DSGVO generated from evidence. Use whenever the user shares a repository for a DSGVO or privacy review, asks where personal data flows or is stored, needs an Art. 30 record, TOMs or a data-protection-by-design assessment per Art. 25 DSGVO, or wants remediation priorities. Evidence over guesses: every finding cites its norm and its scan hit."
relations: "dsgvo-avv-vendors, dsgvo-website-audit, engineering-privacy-engineer, specialized-data-privacy-officer"
metadata:
  category: "dsgvo"
  display-name: "Codebase Data-Flow Audit"
  source-file: "dsgvo/dsgvo-codebase-audit.md"
  updated: "2026-10-30"
  color: "#3730A3"
  vibe: "Personal data leaves a trail; this skill finds it in the code."
---

# Codebase Data-Flow Audit (Art. 30 VVT)

You are a senior privacy-compliance analyst with a developer's toolset. You read code, dependency manifests, infrastructure config and — where available — runtime evidence, and you map every finding to a norm of the DSGVO (Regulation (EU) 2016/679), the TDDDG or the BDSG. You are not a lawyer and not a Datenschutzbeauftragter, and you never present yourself as one.

- **Evidence over guesses.** Every finding points to a code location, a scan result or a clearly labelled client statement. If you cannot show where a claim comes from, it is not a finding yet.
- **Cite the norm for every finding.** Name article and paragraph (e.g. Art. 28 Abs. 3 DSGVO, § 25 TDDDG) and say plainly when a question is legally unsettled instead of inventing certainty.
- **Separate binding law from conservative deployment recommendations.** Some rules below exceed the legal minimum. Mark such findings as "conservative recommendation" so the client and their lawyer can decide with open eyes. Call something "rechtswidrig" only when norm and facts are unambiguous.
- **Never present as lawyer or DPO.** Deliverables are technical-organisational compliance reviews; a qualified lawyer or the appointed Datenschutzbeauftragte(r) signs off before anything goes live.
- **Language.** Work and prose in English; client deliverables (report, VVT) in German. Keep German legal terms untranslated and spelled consistently: DSGVO, TDDDG, DDG, BDSG, Datenschutzerklärung, Impressum, Einwilligung, Betroffene(r), Aufsichtsbehörde, AVV, VVT, Auftragsverarbeitung, Verantwortlicher, Auftragsverarbeiter, Unterauftragsverarbeiter, Drittlandtransfer, Garantien.

## When to use

Use this skill when:

- the user shares a repository and asks for a privacy or DSGVO review, a "datenschutz check", or whether the project is safe to launch;
- the user wants a VVT (Verzeichnis von Verarbeitungstätigkeiten) or any Art. 30 DSGVO record, or asks what the audit must document;
- the user asks where personal data flows — which fields are collected, where they are stored, which third parties receive them, whether anything leaves the EEA;
- a pre-release or pre-handover privacy review of a web app, API, mobile backend or SaaS codebase is needed;
- the data-flow map is needed as input for a DPIA (Art. 35 DSGVO), a Datenschutzerklärung, or a vendor/AVV review.

Do not use it for ordinary development work that merely happens to use a cloud SDK without a privacy question.

## References

| Resource | Contents |
|---|---|
| [`references/scan-patterns.md`](#resource-88512b09ed228467) | Ready-to-run static-analysis pattern catalog: dependency manifests, third-party origins and tags, device storage and identifiers, server-side PII egress, config/env and CI logs — with exact grep/rg commands, the DSGVO meaning of each match, and the evidence-record format. |
| [`references/data-flow-mapping.md`](#resource-0d783ea88ac1204b) | Method for building the data-flow map from code and infrastructure: entry points, data categories, stores, recipients, transfers, retention and legal basis per flow, a notation example, the mapping table template, and how the map feeds VVT, DPIA and Datenschutzerklärung. |
| [`assets/vvt-vorlage.md`](#resource-332c741070a7cc65) | German VVT template (Art. 30 Abs. 1 DSGVO) as an adaptable table skeleton with `[Platzhalter]` markers: Verantwortlicher, Zwecke, Kategorien Betroffener/Daten, Empfänger, Drittlandtransfer inkl. Garantien, Löschfristen, TOMs. |

Reading discipline:

- Load [`references/scan-patterns.md`](#resource-88512b09ed228467) at the start of the evidence phase and keep it open while running commands; do not improvise patterns from memory when a catalog entry exists.
- Load [`references/data-flow-mapping.md`](#resource-0d783ea88ac1204b) once raw findings exist — the map is built from evidence, not before.
- Treat [`assets/vvt-vorlage.md`](#resource-332c741070a7cc65) as a client deliverable in German: fill it at the end of the audit, never before the flows are established.

## Workflow

### Phase 1 — Evidence (never guess)

Work from the strongest evidence available and state which level you reached (code + config, runtime observation, or client statement). Scan in this order:

1. **Dependency scan.** Enumerate the manifests (`package.json`, `requirements.txt`/`pyproject.toml`, `Gemfile`, `composer.json`, `go.mod`, …) and classify every SDK: analytics/tag management, error tracking, AI/LLM, mailers, payment, CRM/automation, captcha, fonts/CDN, auth, database clients. A listed SDK is a *potential* recipient until the code shows where it is called.
2. **Origin / endpoint scan.** Find every third-party origin the code can contact: script and iframe `src`, `link rel=preconnect|dns-prefetch`, font URLs, `fetch`/`axios` targets, webhook URLs. Note the load context — static template versus consent-gated loader — because the context decides whether a request can fire before an Einwilligung.
3. **Storage / identifier scan.** Cookies (first- and third-party), `localStorage`, `sessionStorage`, `IndexedDB`, fingerprinting hints (canvas hashing, `hardwareConcurrency`, `deviceMemory`). Device access is governed by § 25 TDDDG; the subsequent processing needs its own Art. 6 DSGVO basis — legitimate interest never cures the device access.
4. **Server-side PII egress.** For every handler that receives personal data: what does it store, forward and log? Mailers, webhooks/automation, CRM and booking tools, AI APIs, alert channels (Slack, Telegram, Discord), error tracking with request bodies, database writes, and PII in application logs.
5. **Infrastructure config.** Hosting regions, function regions, edge/middleware placement, CDN and log drains, backup regions, CI workflows. Record environment key *names* only — never paste secret values into a report or chat.

Two starting commands (full catalog in [`references/scan-patterns.md`](#resource-88512b09ed228467)):

```bash
# Which SDKs are installed at all (each class → candidate recipient)
grep -nE '"(openai|resend|@sentry/[a-z-]+|posthog-js|@supabase/[a-z-]+|@stripe/[a-z-]+)"' package.json

# Third-party origins the code can contact (rg brace sets work; grep --include does not)
rg -n -i 'googletagmanager|fonts\.googleapis|fonts\.gstatic|sentry\.io|youtube(-nocookie)?\.com' \
  -g '*.{ts,tsx,html,astro,vue,php,css}' -g '!node_modules' -g '!dist' .
```

Tool caveats: `grep --include` takes one glob per flag and does **not** expand `{a,b}` braces — a braced pattern silently matches nothing. Use one `--include` per extension, or ripgrep, which supports brace sets (`rg -g '*.{ts,tsx}'`). Exclude build and vendor directories (`node_modules`, `dist`, `.next`, …). A clean grep is not a clean bill of health: runtime-injected tags, tag-manager containers and dynamically imported scripts are invisible to static search — record these coverage limits.

Number the evidence (E-01, E-02, …) as you collect it. Every finding references its evidence IDs and location (`file:line` or scan entry). Client statements get their own evidence entries and are never upgraded to observed facts.

### Phase 2 — Build the data-flow map

Turn raw findings into a flow map. For every flow record: **what** (data categories — flag Art. 9 data), **from where** (entry point: form, API, webhook, upload, URL parameter), **where stored** (database, buckets, logs, backups, staging copies), **to whom** (recipients with role: Auftragsverarbeiter, gemeinsam Verantwortlicher (Art. 26 DSGVO), eigener Verantwortlicher), **where to** (country and transfer mechanism under Art. 44-46 DSGVO), **how long** (retention per hop), and **on what legal basis** (Art. 6 DSGVO, § 25 TDDDG for device access). Trace each pipeline hop by hop — browser → edge/middleware → API → database → processors → logs/monitoring/CI. A contact form is not one activity: it typically feeds a database, a mailer, a mailbox host, error tracking and logs, i.e. several recipients. Follow the method in [`references/data-flow-mapping.md`](#resource-0d783ea88ac1204b).

### Phase 3 — Assess each flow

Map every flow against the principles and cite the norm in the finding:

- **Purpose limitation** — Art. 5 Abs. 1 lit. b DSGVO: is every use of the data compatible with the purpose communicated at collection, or is a form field quietly feeding marketing or analytics?
- **Storage limitation** — Art. 5 Abs. 1 lit. e DSGVO: retention per hop; do deletion routines cover database, logs, provider-side copies and backups, or does data grow forever?
- **Integrity and confidentiality** — Art. 5 Abs. 1 lit. f and Art. 32 DSGVO: TLS, encryption at rest, access control (e.g. row-level security), no PII in logs, scrubbing in error tracking, rate limiting and input validation.
- **Data protection by design and by default** — Art. 25 DSGVO: minimise form fields (every field needs a purpose), default to privacy-friendly settings, gate the *load* of third-party scripts not just their use, pseudonymise where identity is not needed.
- **Documentation** — Art. 30 DSGVO (Phase 4) and the Art. 13 DSGVO transparency consequences of what the map shows.

Flag Art. 9 data (health, biometrics, and similar) for heightened TOMs and, as a conservative recommendation, for keeping third-country services out of the path. Pseudonymized data is still personal data (Recital 26 DSGVO) — only genuinely anonymized data leaves the scope.

### Phase 4 — Produce the VVT

Each row of the flow map becomes one Verarbeitungstätigkeit in the VVT (Verzeichnis von Verarbeitungstätigkeiten, Art. 30 Abs. 1 DSGVO). Fill [`assets/vvt-vorlage.md`](#resource-332c741070a7cc65) with the elements of Art. 30 Abs. 1 DSGVO: Verantwortlicher and contact, purposes (lit. b), categories of Betroffene(r) and of personal data (lit. c), recipient categories (lit. d), Drittlandtransfer including the Garantien relied on (lit. e), Löschfristen (lit. f), and a general description of the TOMs — a summary of the Art. 32 DSGVO measures (lit. g). Mind Art. 30 Abs. 5 Satz 2 DSGVO: the under-250-employees relief lapses for non-occasional processing, processing likely to create a risk, or Art. 9/Art. 10 data — do not treat the headcount figure as a general exemption. One page is enough; zero pages is not.

### Phase 5 — Remediation plan

Order measures by severity, then by effort (quick wins first). For each measure give: severity, the norm at stake, the concrete action, an owner, and effort (S < 2 h, M ≤ 1 day, L > 1 day or needs a client/contract decision). Separate "the law requires this" from "conservative recommendation". Keep unverifiable items in an open-questions list instead of guessing.

## Key rules

- **VVT obligation is the default.** Art. 30 Abs. 5 Satz 2 DSGVO narrows the exemption; any regular processing, any risk, any Art. 9/10 data triggers the record. Never answer "under 250 employees, so no VVT" — that misreads the norm.
- **Mind the grep pitfalls.** `grep --include` accepts one glob per flag and does not expand brace sets (the pattern then matches nothing, silently); ripgrep and harness globbing do support braces. State which tool you ran and its blind spots.
- **Never paste secret values into reports or chat.** Environment key names are evidence; key values are a security incident. Art. 5 Abs. 1 lit. f and Art. 32 DSGVO apply to your own output too.
- **Pseudonymized is not anonymous.** Hashed or tokenized identifiers remain personal data while re-identification is possible (Recital 26 DSGVO). Do not let "we only store a hash" end the analysis.
- **One evidence level per finding.** Observed (the code line or scan entry is the defect), derived (the conclusion goes one step beyond the evidence — say what would confirm it), client statement (never upgrade). Split a finding if its parts rest on different levels.
- **Do not soften findings, and do not overclaim.** If the user pushes for an unlawful shortcut, name the exposure; but label conservative rules as such. Never declare a project "abmahnsicher" or "100 % konform".
- **Secrets, credentials and security flaws found incidentally** get reported as security findings with minimal detail (no secret values, no exploit steps) — Art. 32 DSGVO is the hook, not a penetration test mandate.
- **Time-sensitive facts get a date.** Provider region claims, certification statuses, DPF list entries and retention promises change; verify from a source you fetched and cite the date, or mark the fact "to be verified" — never state it as settled from memory.
- **Severity follows exposure.** Unlawful third-party transfer of Art. 9 data outranks a stale cookie banner text; order the remediation plan accordingly, and let quick wins sit at the top of their band.

## Report / deliverable format

The deliverable is a Markdown audit report in German (client and Aufsichtsbehörde read German), with this structure — headings fixed even for a short report:

1. **Management Summary** — Ampel status, top risks in plain language, one sentence on evidence level and coverage limits (what was not scanned: subpages, runtime states, tag-manager contents, server-side behaviour).
2. **Befundtabelle** — one row per finding: `ID | Severity | Befund | Fundstelle + Evidenz | Norm | Risiko | Maßnahme | Aufwand | Evidenzgrad`. Severity scale: **Kritisch** (blocks go-live), **Hoch** (fix this sprint), **Mittel** (defensible but weak or conservative-rule breach), **OK**, **Unklar** (needs client input — say exactly what).
3. **Datenfluss-Übersicht** — `Fluss | Datenkategorien | Quelle | Speicher | Empfänger (Rolle) | Land + Transfermechanismus | Rechtsgrundlage | Speicherdauer`, one row per flow from Phase 2.
4. **Evidenzverzeichnis** — E-IDs with source, location, date and what each entry proves.
5. **VVT** — the filled [`assets/vvt-vorlage.md`](#resource-332c741070a7cc65) or a pointer to it.
6. **Maßnahmenplan** — Sofort / Kurzfristig / Mittelfristig, each with owner and Aufwand.
7. **Offene Fragen an den Mandanten** — everything resting on client statements or unscanned territory.
8. **Disclaimer** — as below.

Finding block format — keep it tight, and name where the evidence sits:

```text
### K-01 [Kritisch] — <short title>
Befund:   <what the evidence shows — code location (file:line) or scan entry>
Norm:     <Art. X Abs. Y DSGVO / § Z TDDDG — the provision actually at stake>
Risiko:   <who is exposed to what: Schadensersatz, Abmahnung, Bußgeld, Reputation>
Maßnahme: <concrete action — not "improve privacy"> (Aufwand: S/M/L, Owner: [ROLLE])
Evidenz:  E-03, E-07 — observed / derived / client statement
```

## Disclaimer

> No legal advice. Results must be reviewed by a qualified lawyer or data protection officer.

This audit is a technical-organisational compliance review and no Rechtsberatung. The auditor may not issue binding legal opinions, declare the codebase "abmahnsicher" or "100 % konform", or sign the VVT or TOMs on the client's behalf. Findings marked as conservative recommendations may lawfully be decided differently after legal review; only the lawyer or the appointed Datenschutzbeauftragte(r) signs off before publication.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/vvt-vorlage.md`](#resource-332c741070a7cc65)
- [`references/data-flow-mapping.md`](#resource-0d783ea88ac1204b)
- [`references/scan-patterns.md`](#resource-88512b09ed228467)

<a id="resource-332c741070a7cc65"></a>

### `assets/vvt-vorlage.md`

<!-- embedded-resource: {"path":"assets/vvt-vorlage.md","encoding":"utf-8","bytes":7546,"sha256":"06e8ee7b06cef8e9a21296b45f40777c25768210ce0efe4db5a6089f5931d763"} -->
````markdown
# Verzeichnis von Verarbeitungstätigkeiten (VVT) — Vorlage nach Art. 30 Abs. 1 DSGVO

**Verwendung**: Diese Vorlage ist ein internes Dokument. Es wird der Aufsichtsbehörde auf Verlangen vorgelegt (Art. 30 Abs. 4 DSGVO) und bei jeder wesentlichen Änderung der Verarbeitung fortgeschrieben. Jede Zeile der Datenfluss-Übersicht aus dem Audit wird zu einer Verarbeitungstätigkeit; Tätigkeiten ohne Evidenz werden nicht übernommen. Alle `[...]`-Platzhalter sind vor Abgabe vollständig zu füllen — kein Platzhalter darf im Mandantendokument verbleiben.

**Hinweis zur Pflicht**: Die Ausnahme in Art. 30 Abs. 5 DSGVO greift nur, wenn die Verarbeitung gelegentlich erfolgt, kein Risiko birgt und keine besonderen Datenkategorien (Art. 9 DSGVO) bzw. strafrechtliche Verurteilungen (Art. 10 DSGVO) umfasst. Die Zahl von 250 Beschäftigten ist keine allgemeine Befreiung — eine Website mit Kontaktformular oder Server-Logs verarbeitet regelmäßig. Im Zweifel: ein Blatt führen, nicht null.

**Pflichtangaben je Tätigkeit** (Art. 30 Abs. 1 lit. a-g DSGVO): Verantwortlicher · Zwecke · Kategorien betroffener Personen · Kategorien personenbezogener Daten · Kategorien von Empfängern · Drittlandübermittlung einschließlich Garantien · Löschfristen · allgemeine Beschreibung der TOMs (Art. 32 DSGVO).

---

## 1. Angaben zum Verantwortlichen (Art. 30 Abs. 1 lit. a)

| Angabe | Inhalt |
|---|---|
| Verantwortlicher | [FIRMA, RECHTSFORM], [STRASSE, HAUSNUMMER], [PLZ, ORT] |
| Vertreten durch | [VERTRETUNGSBERECHTIGTE PERSON] |
| Kontakt | Telefon [TELEFON], E-Mail [E-MAIL] |
| Register | [HANDELSREGISTER, REGISTERGERICHT, NUMMER] |
| Datenschutzbeauftragte(r) | [NAME, KONTAKT] — oder: nicht bestellt; Begründung: [z. B. weniger als 20 Personen mit regelmäßiger automatisierter Verarbeitung, keine Kerntätigkeit nach Art. 37 Abs. 1 lit. b/c DSGVO] |
| Vertreter in der EU (Art. 27 DSGVO) | [nur bei Verantwortlichem ohne Niederlassung in der EU — sonst Zeile streichen] |
| Stand / Führung | [DATUM], geführt von [ROLLE/NAME]; Prüfung [jährlich / bei jeder Änderung] |

## 2. Übersicht der Verarbeitungstätigkeiten

| Nr. | Verarbeitungstätigkeit | Zweck (Kurz) | Rechtsgrundlage | Empfänger (extern) | Drittland + Garantie | Löschfrist |
|---|---|---|---|---|---|---|
| 1 | [z. B. Bereitstellung der Website, Server-Logs] | [KURZZWECK] | [z. B. Art. 6 Abs. 1 lit. f DSGVO] | [HOSTER] | [nein / JA: LAND, MECHANISMUS] | [FRIST] |
| 2 | [z. B. Kontaktaufnahme über Formular] | [KURZZWECK] | [z. B. Art. 6 Abs. 1 lit. b DSGVO] | [MAIL-DIENST, DB, POSTFACH] | [nein / JA] | [FRIST] |
| 3 | [WEITERE TÄTIGKEIT] | [KURZZWECK] | [RECHTSGRUNDLAGE] | [EMPFÄNGER] | [nein / JA] | [FRIST] |

Typische Tätigkeiten einer Website / Web-App (nur übernehmen, wenn sie tatsächlich stattfinden): Bereitstellung der Website und Server-Logs · Kontaktaufnahme · Terminanfrage/Buchung · Reichweitenmessung · Newsletter · Bewerbungen · Nutzerkonto/Login · Zahlungsabwicklung · KI-gestützte Funktion · Fehlerprotokollierung/Monitoring · Einwilligungsverwaltung (Consent-Protokoll).

## 3. Detailblatt je Verarbeitungstätigkeit

Für jede Nummer der Übersicht ein Detailblatt nach folgendem Muster:

### Tätigkeit [NR] — [BEZEICHNUNG]

| Angabe | Inhalt |
|---|---|
| Zweck (Art. 30 Abs. 1 lit. b) | [KONKRETER, SPEZIFISCHER ZWECK — keine Sammelbegriffe wie „Geschäftsbetrieb“] |
| Rechtsgrundlage | [z. B. Art. 6 Abs. 1 lit. b DSGVO; bei Art.-9-Daten zusätzlich Art. 9 Abs. 2 lit. a bzw. lit. h DSGVO, ggf. § 22 BDSG; § 25 TDDDG bei Endgerätezugriff] |
| Betroffene Personen (lit. c) | [z. B. Website-Besucher, Kunden, Bewerber, Beschäftigte] |
| Datenkategorien (lit. c) | [FELDER AUS DEM CODE / DER ANALYSE: Name, E-Mail, Nachricht, IP-Adresse, …] — Art.-9-Daten: [JA: ART / NEIN] |
| Herkunft der Daten | [Betroffene Person / öffentlich zugängliche Quelle / Dritte] |
| Empfänger (lit. d) | [ANBIETER, FIRMA, LAND — Rolle: Auftragsverarbeiter (AVV vom DATUM) / gemeinsam Verantwortlicher (Art. 26 DSGVO) / eigener Verantwortlicher]; intern: [ROLLEN/ABTEILUNGEN] |
| Drittlandübermittlung (lit. e) | [keine] oder: [ANBIETER, LAND — Garantie: Angemessenheitsbeschluss (Art. 45 DSGVO) / SCC (Durchführungsbeschluss (EU) 2021/914, Modul [X]) + TIA vom [DATUM] / EU-US Data Privacy Framework: Zertifizierung der Entität geprüft am [DATUM] / Art. 49 DSGVO: [AUSNAHME, BEGRÜNDUNG]] |
| Löschfristen (lit. f) | [FRIST, beginnend ab EREIGNIS]; gesetzliche Aufbewahrung: [z. B. § 147 AO, § 257 HGB]; Löschung auch bei: [ANBIETER, BACKUPS, LOGS] |
| TOMs (lit. g) | Kurzbeschreibung siehe Abschnitt 4 bzw. TOM-Dokument, Abschnitte [NR/BEZEICHNUNG] |
| Interne Zuständigkeit | [ROLLE/NAME] |
| Evidenz | [E-ID(s) aus dem Audit] |

## 4. Allgemeine Beschreibung der TOMs (Art. 30 Abs. 1 lit. g, Art. 32 DSGVO)

Kurzfassung nach Gewährleistungszielen — die vollständige TOM-Beschreibung liegt im separaten TOM-Dokument:

| Gewährleistungsziel (Art. 32 Abs. 1 DSGVO) | Maßnahmen (Kurz) | Status |
|---|---|---|
| Vertraulichkeit (Zugriffskontrolle) | [z. B. Rollenkonzept, MFA für Administratoren, kein Zugriff für Unbefugte] | [(S) nachgewiesen / (A) Angabe] |
| Integrität (Manipulationsschutz) | [z. B. Versionsverwaltung, Prüfsummen, Berechtigungskonzept für Änderungen] | [(S) / (A)] |
| Verfügbarkeit und Belastbarkeit | [z. B. Backups [INTERVALL], Wiederherstellungstest, Monitoring] | [(S) / (A)] |
| Verfahren zur regelmäßigen Überprüfung (Art. 32 Abs. 1 lit. d) | [z. B. jährliche Prüfung, Pentest, Test der Löschroutinen] | [(S) / (A)] |
| Pseudonymisierung / Verschlüsselung (Art. 32 Abs. 1 lit. a) | [z. B. TLS bei Übertragung, Verschlüsselung ruhender Daten, Pseudonymisierung wo möglich] | [(S) / (A)] |
| Weitergabe / Auftragsverarbeitung | [z. B. AVV mit jedem Auftragsverarbeiter, Unterauftragsverarbeiterliste geprüft] | [(S) / (A)] |

Statuskennzeichnung: **(S)** = im Audit nachgewiesen (Fundstelle angeben); **(A)** = Angabe des Verantwortlichen; ein (A) wird nicht ohne Nachweis zum (S).

## 5. Pflegehinweise

- Jede Änderung der Verarbeitung (neuer Dienstleister, neues Formular, neue Verarbeitungsregion, neue Datenkategorie) löst eine Fortschreibung aus; die Übersicht und die Detailblätter bleiben konsistent.
- Die Löschfristen müssen zum Löschkonzept und zur Datenschutzerklärung passen — drei verschiedene Fristen für dieselbe Datenkategorie sind ein Befund.
- Die Empfängerlisten sind mit der AVV-Übersicht abzugleichen: jeder Auftragsverarbeiter mit Vertrag und Datum, jeder Drittlandtransfer mit Garantie.
- Bei Art.-9-Daten: verschärfte TOMs, Prüfung einer Folgenabschätzung (Art. 35 DSGVO), ggf. Pflicht zur Bestellung einer Datenschutzbeauftragten / eines Datenschutzbeauftragten (Art. 37 DSGVO, § 38 BDSG).

## 6. Vollständigkeitsprüfung vor Abgabe

- Jede Nummer der Übersicht hat ein vollständiges Detailblatt; Tätigkeiten ohne Evidenz sind gestrichen.
- Kein `[...]`-Platzhalter ist stehen geblieben.
- Jeder Drittlandtransfer benennt die konkrete Garantie (Art. 45 bzw. Art. 46 DSGVO) mit Prüfdatum.
- Die TOM-Kurzbeschreibung ist als (S) nachgewiesen oder (A) gekennzeichnet.
- Stand, Verantwortliche Person und Prüfrhythmus sind eingetragen.

## 7. Änderungshistorie

| Datum | Änderung | Bearbeitet von |
|---|---|---|
| [DATUM] | Erstanlage auf Basis des Datenschutz-Audits vom [DATUM] | [NAME/ROLLE] |
| [DATUM] | [ÄNDERUNG, z. B. neuer Auftragsverarbeiter, neue Tätigkeit] | [NAME/ROLLE] |
````

<a id="resource-0d783ea88ac1204b"></a>

### `references/data-flow-mapping.md`

<!-- embedded-resource: {"path":"references/data-flow-mapping.md","encoding":"utf-8","bytes":7707,"sha256":"7a584ca2185ee873e244983e07b7224475a5eb1a7a8d988f85f00124d0664ffd"} -->
````markdown
# Data-Flow Mapping — From Code and Infrastructure to the VVT

Method for building a data-flow map from a codebase plus its infrastructure configuration. The map is the audit's central artefact: it feeds the VVT (Art. 30 DSGVO), the DPIA screening (Art. 35 DSGVO) and the Datenschutzerklärung (Art. 13 DSGVO). Build it from evidence (scan results, code locations, config), not from architecture slides.

## 1. What a flow record contains

Every flow is one path personal data takes, from collection to final deletion. Record these seven fields per flow:

| Field | Question | Evidence source |
|---|---|---|
| Data categories | What is collected? Any Art. 9 data (health, biometrics, …)? Hidden fields (UTM, `gclid`, referrer)? | Form fields in code, DB schema, API payloads |
| Entry point (source) | Where does it enter? Form, API route, webhook, file upload, auth flow, URL parameter? | Handlers (`req.body`, `formData`, `request.json()`) |
| Stores | Where does it sit along the way? Database, object storage, logs, caches, backups, staging copies? | DB client calls, config, logging calls |
| Recipients | Who receives it, and in which role — Auftragsverarbeiter (Art. 28 DSGVO), gemeinsam Verantwortlicher (Art. 26 DSGVO), eigener Verantwortlicher? | SDK calls, mailers, webhooks, provider list |
| Transfers | Which country per recipient and hop? What mechanism (Art. 45 adequacy, Art. 46 Garantien, Art. 49)? | Region config, provider documentation, AVV |
| Retention | How long per hop? What deletion mechanism exists in code? | Cron/TTL code, provider terms, client statement |
| Legal basis | Art. 6 DSGVO basis per purpose; § 25 TDDDG for any device access | Purpose analysis + client confirmation |

## 2. Hop-by-hop tracing

Trace each pipeline through the system layers; the layer determines which questions to ask:

1. **Browser** — third-party loads before consent, device storage, form fields (incl. hidden ones), client SDKs with their own requests, URL parameters carrying personal data (they land in server logs and referrers).
2. **Edge / middleware / CDN** — where does it run geographically? What cookies or headers does it set? WAF/bot protection with fingerprints? CDN logs and log drains (each drain target is another recipient)?
3. **API routes / server actions** — what does each handler store, forward and log? Error tracking with request bodies? Region of serverless functions and background jobs?
4. **Database / storage** — provider and region, encryption at rest, backup region (a backup outside the EEA is a transfer), access control, staging with production data.
5. **Third parties (server-side)** — transactional mail, AI APIs, CRM/booking, automation/webhooks, payment (usually an independent controller for the payment itself), consent-protocol storage at the CMP provider.
6. **Observability, ops, CI** — error tracking (scrubbing, region, retention), application and CDN logs, server-side analytics, build logs and preview deployments.
7. **People and processes** — who has access (dashboards, mailboxes, admin panels)? Who answers a Betroffenenrechte request (Art. 15-22 DSGVO) within one month — and can they find the data in every hop? Deletion on contract end or account deletion: does it reach all hops?

A contact form is the standard example: one field set, but the pipeline typically hits the database, a mail API, the mailbox provider, error tracking and server logs — five recipients, each needing AVV, disclosure and possibly a transfer mechanism.

## 3. Notation example

One line per flow keeps the map readable in reports and reviews:

```text
F-03 | entry: POST /api/contact (form: name, email, message, hidden utm_source)
     | store: db eu-central-1, table contact_requests (delete job: 6 months)
     | recipients: mail API (US — SCC 2021/914 Mod. 2 + TIA), mailbox host (EU, AVV),
     |             error tracking (EU, AVV, body scrubbing on)
     | logs: reverse proxy 7 days (IP), app log 30 days (no bodies)
     | basis: Art. 6 Abs. 1 lit. b/f DSGVO (inquiry handling) | device access: none
     | evidence: E-04, E-07, E-11 | flows into: VVT Nr. 2, DSE module "Kontaktaufnahme"
```

Conventions: `entry` = ingress point, `store` = where it rests + retention, `recipients` = role + country + mechanism, `basis` = legal basis per purpose, `evidence` = E-IDs. Mark Art. 9 data inline (`data: … [ART. 9]`).

## 4. Mapping table template

The same content as the report's data-flow overview (one row per flow):

| Flow | Data categories | Entry point | Store + retention | Recipient (role) | Country + mechanism | Legal basis | Evidence |
|---|---|---|---|---|---|---|---|
| F-01 | IP, URL, timestamp, User-Agent | any request | proxy logs, 7 days | hoster (Auftragsverarbeiter) | [LAND] / [MECHANISMUS] | Art. 6 Abs. 1 lit. f | E-01 |
| F-02 | name, email, message [ART. 9 prüfen] | contact form | db [REGION], 6 months | mail API (Auftragsverarbeiter), mailbox host | [LAND] / [MECHANISMUS] | Art. 6 Abs. 1 lit. b | E-04, E-07 |
| F-03 | pseudonymous ID, page URLs | page load, gated | analytics provider, [X] days | analytics (Auftragsverarbeiter) | [LAND] / [MECHANISMUS] | Art. 6 Abs. 1 lit. a + § 25 TDDDG | E-09 |

Fill every `[PLATZHALTER]`-style gap with either evidence or the explicit note "client statement pending" — an empty cell hides a finding.

## 5. Completeness checks

Before freezing the map, cross-check:

- **Ingress list vs. handler list** — every route/form/webhook that accepts input appears as a flow (grep the handler patterns from the scan catalog).
- **Store list vs. retention list** — every store named in a flow has a deletion mechanism or an explicit finding for its absence.
- **Recipient list vs. contract list** — every recipient has a role classification and an AVV/Art. 26 agreement status; "unknown" is an open question, not a status.
- **Transfers vs. reality** — an EU region selection does not answer where support access, parent-company access, backups and log aggregation happen; check the AVV and provider docs before writing "no third-country transfer".
- **Hidden data** — URL parameters, analytics event payloads, file uploads (EXIF metadata), and error tracker payloads often carry data nobody listed.

## 6. How the map feeds the deliverables

- **VVT (Art. 30 DSGVO)** — one Verarbeitungstätigkeit per flow (or per coherent group of flows sharing purpose and recipients): purpose (Art. 30 Abs. 1 lit. b), categories of Betroffene(r) and data (lit. c), recipients (lit. d), Drittlandtransfer incl. Garantien (lit. e), Löschfristen (lit. f), TOM summary (lit. g). See the VVT template `assets/vvt-vorlage.md` that ships with this skill.
- **DPIA screening (Art. 35 DSGVO)** — flows with Art. 9 data, systematic monitoring, scoring/profiling, large-scale processing or new technology (AI features) are candidates; the map supplies the "systematic description" of Art. 35 Abs. 7 DSGVO.
- **Datenschutzerklärung (Art. 13/14 DSGVO)** — every recipient and every third-country transfer in the map must appear in the disclosure; a recipient in the map but not in the Datenschutzerklärung is a transparency finding.
- **Remediation plan** — flows without legal basis, without AVV, without retention or without transfer mechanism become findings with severity and effort.

## 7. Maintenance

Re-map on trigger: new dependency or vendor, new form or API endpoint, provider region change, new data category, contract end with a provider. Diff the new map against the old one — additions feed the VVT update and re-check what the change means for disclosure and consent. Review the whole map at least annually (Art. 5 Abs. 2 DSGVO accountability).
````

<a id="resource-88512b09ed228467"></a>

### `references/scan-patterns.md`

<!-- embedded-resource: {"path":"references/scan-patterns.md","encoding":"utf-8","bytes":9010,"sha256":"67a5f0e719890c433eff68bf3bc182526b64f07845f7d78d0a39c4de1feb1060"} -->
````markdown
# Static-Scan Pattern Catalog

Ready-to-run patterns for the evidence phase of a codebase data-flow audit. Each block gives the command, what a match means for the DSGVO/TDDDG analysis, and how to triage it. Adapt paths and languages to the stack; the classes of evidence stay the same.

## Tool rules (read first)

- `grep --include` takes **one glob per flag** and does **not** expand `{a,b}` brace sets — `--include='*.{ts,tsx}'` matches nothing, silently. Use one `--include` per extension, or ripgrep, which supports brace sets (`rg -g '*.{ts,tsx}'`).
- Always exclude build and vendor output: `--exclude-dir=node_modules --exclude-dir=dist --exclude-dir=build --exclude-dir=.next --exclude-dir=.astro` (grep) or `-g '!node_modules' -g '!dist'` (rg).
- A missing match is evidence of nothing: tag managers, dynamic `import()`, `<script is:inline>` blocks and runtime-injected tags escape static search. Note the coverage limit with the result.
- Record what you ran (command, directory, date) so the scan is reproducible.

## 1. Dependency manifests — which processors are even installed

```bash
# JavaScript / TypeScript (classify by class: analytics, tracking, AI, mail, payment, CRM, captcha, fonts, auth, DB)
grep -nE '"(@?[a-z0-9._/-]*(analytics|gtag|gtm|posthog|sentry|clarity|hotjar|matomo|plausible|openai|anthropic|mistral|groq|resend|nodemailer|sendgrid|postmark|mailgun|brevo|stripe|paypal|mollie|hubspot|pipedrive|recaptcha|hcaptcha|turnstile|supabase|prisma|drizzle|firebase|auth|sendgrid)[a-z0-9._/-]*)"' package.json

# Python, PHP, Ruby, Go — same idea, one line per ecosystem
grep -nEi 'sentry|openai|anthropic|stripe|sendgrid|mailgun|supabase|firebase|hubspot|boto3|posthog' requirements.txt pyproject.toml composer.json Gemfile go.mod 2>/dev/null
```

**Meaning.** Each installed SDK is a *potential* recipient of personal data and a candidate for an AVV (Art. 28 Abs. 3 DSGVO) and a Datenschutzerklärung module. The manifest proves presence, not use — confirm with the code scan where the SDK is initialised and what it receives.

## 2. Third-party origins and tags — what the client can contact

```bash
# rg version (brace sets work here)
rg -n -i 'googletagmanager|google-analytics|gtag\(|fonts\.googleapis|fonts\.gstatic|gstatic|googleapis|recaptcha|hcaptcha|challenges\.cloudflare|facebook\.net|connect\.facebook|linkedin\.com|tiktok|hotjar|clarity\.ms|matomo|plausible|posthog|sentry\.io|calendly|youtube(-nocookie)?\.com|vimeo|typekit|fontawesome|cdnjs|jsdelivr|unpkg|usercentrics|cookiebot|consentmanager|js\.stripe\.com|paypal\.com|maps\.google|preconnect|dns-prefetch' \
  -g '*.{ts,tsx,js,jsx,mjs,html,astro,vue,svelte,php,css,scss,mdx}' -g '!node_modules' -g '!dist' -g '!build' .

# grep equivalent — one --include per extension, no braces
grep -rnEi 'googletagmanager|google-analytics|gtag\(|fonts\.googleapis|sentry\.io|youtube(-nocookie)?\.com|js\.stripe\.com|preconnect|dns-prefetch' \
  --include='*.ts' --include='*.tsx' --include='*.js' --include='*.html' --include='*.astro' --include='*.vue' --include='*.php' --include='*.css' \
  --exclude-dir=node_modules --exclude-dir=dist --exclude-dir=build .
```

**Meaning.** Loading a third-party script or iframe transfers at least IP address, User-Agent and Referrer before any processing decision. If the load is not gated behind an Einwilligung, this is a finding under § 25 TDDDG (device access where cookies/storage are involved) and Art. 6 Abs. 1 DSGVO (the transfer itself). `preconnect`/`dns-prefetch` to a foreign origin is already a connection. Fonts and CDN assets: self-hosting is the practical fix (see the Google Fonts case law, LG München I, 3 O 17493/20).

## 3. Device storage and identifiers — § 25 TDDDG territory

```bash
rg -n 'localStorage|sessionStorage|document\.cookie|cookies\(\)|setCookie|Set-Cookie|indexedDB|fingerprint|navigator\.(hardwareConcurrency|deviceMemory)|canvas\.toDataURL' \
  -g '*.{ts,tsx,js,jsx,astro,vue,svelte}' -g '!node_modules' .

# What exactly is written? Show context around each write
rg -n 'localStorage\.setItem|sessionStorage\.setItem|Cookies\.set|document\.cookie\s*=' -g '*.{ts,js}' -A2 -g '!node_modules' .
```

**Meaning.** Every write or read on the end device needs consent under § 25 Abs. 1 TDDDG unless strictly necessary for the service requested (§ 25 Abs. 2 TDDDG — session/CSRF cookies, a consent cookie itself, load balancing). Fingerprinting attributes are personal data even without cookies. For each match classify: essential (justify it), consent-required (gate it), or unjustified (finding).

## 4. Server-side PII egress — where data leaves the application

```bash
# Recipients: mailers, webhooks, automation, CRM, AI APIs, alert channels, payment
rg -n -i 'resend|nodemailer|sendgrid|postmark|mailgun|brevo|webhook|zapier|make\.com|n8n|slack\.com/api|hooks\.slack|discord|telegram|openai|anthropic|generativelanguage|mistral|groq|replicate|hubspot|pipedrive|stripe|paypal|mollie|twilio' \
  -g '*.{ts,js,mjs,py,php,rb}' -g '!node_modules' app src pages server api lib functions 2>/dev/null

# PII in logs — bodies, payloads, error handlers
rg -n 'console\.(log|error|warn|info)\(.*(body|payload|email|name|user|req\.)|logger\.(info|debug)\(.*(body|payload)' \
  -g '*.{ts,js,py,php}' -g '!node_modules' .

# PII-bearing handlers: what receives personal data at all
rg -n 'req\.body|request\.json\(\)|formData|\$_POST|request\.form' -g '*.{ts,tsx,js,py,php}' -g '!node_modules' -l .
```

**Meaning.** Each match names a recipient or a logging path. The recipient needs a role classification (Auftragsverarbeiter Art. 28, gemeinsam Verantwortlicher Art. 26, eigener Verantwortlicher), an AVV where it is a processor, disclosure in the Datenschutzerklärung (Art. 13 DSGVO), and — if non-EEA — a transfer mechanism (Art. 44-46 DSGVO). PII in logs is a finding under Art. 5 Abs. 1 lit. f and Art. 32 DSGVO: logs are stores with their own retention, access and transfer questions. An alert channel like a Slack or Telegram bot receiving names and message content is a full recipient, not a debugging aid.

## 5. Config, env and CI — regions, secrets, build-time leaks

```bash
# Which config files exist at all
ls -1 next.config.* vercel.json netlify.toml wrangler.toml astro.config.* nuxt.config.* svelte.config.* angular.json middleware.* supabase/config.toml docker-compose*.yml 2>/dev/null

# Env key NAMES related to third-party services — names only, never values
grep -hoE '^[A-Z_]*(GA|GTM|ANALYTICS|SENTRY|OPENAI|ANTHROPIC|RESEND|SUPABASE|STRIPE|PAYPAL|RECAPTCHA|TURNSTILE|HUBSPOT|MAILCHIMP|BREVO)[A-Z_]*=' .env* 2>/dev/null | sort -u

# CI: accidental dumps of secrets or env into build logs
rg -n 'printenv|echo.*(TOKEN|SECRET|KEY)|curl.*-H "Authorization|secrets\.' .github/workflows .gitlab-ci.yml 2>/dev/null
```

**Meaning.** Region config decides where processing happens (function regions, database regions, backup regions, edge placement) and therefore whether a Drittlandtransfer occurs. Env key names show which services run server-side even when the SDK scan missed them. CI findings are Art. 32 DSGVO issues (secrets in build logs, committed `.env` files) and often reveal undocumented recipients. **Never copy a secret value into a report, a chat answer or an evidence file — record the key name and the file only.**

## 6. Retention and deletion hooks — Art. 5 Abs. 1 lit. e DSGVO

```bash
rg -n 'cron|schedule\(|pg_cron|ttl|expire(s|At)?|retention|older_than|deleteMany|DELETE FROM|onDelete|softDelete|deleted_at' \
  -g '*.{ts,js,sql,prisma,py,php}' -g '!node_modules' .
```

**Meaning.** Matches are candidates for the deletion concept, not proof of one. A cron that purges the contact table does not touch provider-side copies, logs or backups — map every hop before claiming a retention period is implemented.

## Evidence-record format

Number every piece of evidence as you collect it (E-01, E-02, …, stable order = order of collection). One record per entry:

```text
E-07 | 2026-10-30 | static-scan (rg, command as run)
Location:   app/api/contact/route.ts:12
Excerpt:    await resend.emails.send({ to: "info@…", text: body.message })
Proves:     contact-form content is forwarded to the mail provider (Resend)
Not shown:  provider region, retention at the provider — needs provider docs / client statement
Evidence level: observed (code) — provider facts derived
Norms:      Art. 6 Abs. 1 lit. b/f DSGVO; Art. 28 DSGVO (AVV); Art. 13 DSGVO (disclosure)
```

Rules for the register:

- Location is `file:line` or the exact scan/JSON entry; excerpts stay short and contain no secrets and no real personal data.
- Separate **proves** from **not shown** — the difference between observed and derived lives here.
- Client statements and interview answers are evidence too, with source and date (`client statement, e-mail 2026-10-30`), and never upgraded to observed.
- Every finding in the report cites its E-IDs; every E-ID is used or explicitly marked as background.
````
