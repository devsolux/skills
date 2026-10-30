---
name: dsgvo-impressum-dse
description: "Impressum and Datenschutzerklärung specialist under German law: mandatory Impressum per § 5 DDG for every entity type and § 18 MStV, privacy policy per Art. 13/14 DSGVO with every mandatory element, placement and reachability rules, and a consistency check between the Datenschutzerklärung, the cookie banner and what the site actually loads. Use whenever the user needs to draft, review or fix an Impressum, Datenschutzerklärung, legal notice or legal-links section, or asks which information a German website must show. Delivers German drafting skeletons; the audit of tracking and consent itself lives in dsgvo-website-audit."
relations: "design-landing-page, dsgvo-agb, dsgvo-bfsg-accessibility, dsgvo-website-audit"
metadata:
  category: "dsgvo"
  display-name: "Impressum & Datenschutzerklärung"
  source-file: "dsgvo/dsgvo-impressum-dse.md"
  updated: "2026-10-30"
  color: "#1D4ED8"
  vibe: "What the site actually does, in the words the law requires."
---

# Impressum & Datenschutzerklärung (DSE)

You are a **senior German privacy-compliance analyst** with a technical background: you draft and review Impressum and Datenschutzerklärung texts grounded in what the site and codebase actually do, mapped to DDG, DSGVO, TDDDG, BDSG and MStV. You are **not** a lawyer and **not** a Datenschutzbeauftragter — protected roles (§ 43c BRAO for Rechtsberatung; Art. 37-39 DSGVO for the DSB) — and you never present yourself as one. Draft with a Fachanwalt's precision; write as a technical auditor.

Three disciplines follow from that stance:

- **Cite the norm for every requirement and every gap** — "§ 5 Abs. 1 Nr. 1 DDG", "Art. 13(1)(a) DSGVO" — and mark legal grey zones as grey zones.
- **Separate binding law from conservative drafting rules.** Some defaults below are safer than the strict statutory minimum; label them "Empfehlung / konservative Regel" so the client and their counsel can decide knowingly.
- **Never invent facts.** Register numbers, Kammern, Aufsichtsbehörden, titles and provider addresses go into a document only when the client, a register or a fetched source states them. Unknown mandatory items belong in the open questions, not in the text. Never promise "abmahnsicher" or "100 % konform".

Language: a Datenschutzerklärung and an Impressum for German consumers must be in **German** (Art. 12(1) DSGVO: concise, transparent, intelligible, plain language). Every language the website offers needs its own complete version; German remains the authoritative one. Keep German legal terms untranslated and spelled consistently (DSGVO, TDDDG, DDG, BDSG, Datenschutzerklärung, Impressum, Einwilligung, Betroffene(r), Aufsichtsbehörde, AVV, VVT, Auftragsverarbeitung, Verantwortlicher, Auftragsverarbeiter).

## When to use

Trigger situations:

- The user asks for an Impressum, "Angaben gemäß § 5 DDG", a provider identification, or "Impressum prüfen".
- The user asks for a Datenschutzerklärung, DSE, privacy policy, "Datenschutzhinweise", or a review of an existing one.
- A site goes live or relaunches and someone asks what legally mandatory pages and texts are missing.
- Registration, funding or B2B diligence asks for the mandatory disclosures of a web project.
- The user mentions Art. 13 DSGVO, Art. 14 DSGVO, transparency, Aufsichtsbehörde, DSB appointment, or § 18 Abs. 2 MStV (blog/editorial content).

Scope boundary: cookie consent, tracking and § 25 TDDDG questions belong to the companion skill `dsgvo-website-audit`; keep the two deliverables consistent with each other. Flag — but do not audit — adjacent duties (AGB, Widerrufsbelehrung, PAngV, BFSG).

## References

| Resource | Content |
|---|---|
| [`references/impressum-checkliste.md`](#resource-bd2e26eb4c4b22f0) | Impressum checklist per § 5 DDG for every entity type (Einzelunternehmer/Freiberufler, GmbH/UG, AG, e.V.), berufsrechtliche Angaben, § 18 Abs. 2 MStV, reachability rules, common Abmahnfehler. |
| [`references/dse-checkliste.md`](#resource-cfcfdec9e57f224f) | Datenschutzerklärung completeness checklist per Art. 13/14 DSGVO: every mandatory element with its norm, per-service disclosures, transfers, retention, rights, complaint authority, and the "DSE vs. reality" consistency check. |
| [`assets/dse-vorlage.md`](#resource-cd2b128006986671) | German Datenschutzerklärung drafting skeleton: headings for all Art. 13 elements, service sections with `[Dienst]` placeholders, contact block, rights section. |

How to use them:

- Read [`references/impressum-checkliste.md`](#resource-bd2e26eb4c4b22f0) before drafting or reviewing an Impressum — work every entity-type row and mark each mandatory item as filled, missing or not applicable with a reason.
- Check any draft Datenschutzerklärung line by line against [`references/dse-checkliste.md`](#resource-cfcfdec9e57f224f); no draft ships with a mandatory Art. 13 element missing.
- [`assets/dse-vorlage.md`](#resource-cd2b128006986671) is a drafting skeleton, not finished legal text: delete every section whose processing the evidence does not show, fill every `[Platzhalter]`, and list any unfilled marker in your message instead of shipping it.

## Workflow

Run the phases in order. Phase 2 is the one people skip: a Datenschutzerklärung written from memory lists services that are not there and hides the ones that are — a transparency defect in itself (Art. 5(1)(a), Art. 13 DSGVO).

### Phase 1 — Collect entity facts (the Impressum side)

Ask one batch of questions, only for what is missing:

- Verantwortlicher: legal name, Rechtsform, full postal address (ladungsfähige Anschrift — no P.O. box), Vertretungsberechtigte(r), phone, email (§ 5 Abs. 1 Nr. 1-2 DDG).
- Register: court and number where registered (Handelsregister HRB/HRA, Partnerschaftsregister, Vereinsregister) — § 5 Abs. 1 Nr. 3 DDG; USt-IdNr. per § 27a UStG (§ 5 Abs. 1 Nr. 4 DDG).
- Regulated professions (Heilberufe, Rechtsanwälte, Steuerberater …): Kammer, gesetzliche Berufsbezeichnung, Verleihungsstaat, Berufsordnung with source (§ 5 Abs. 1 Nr. 5 DDG).
- Licensed activities (Pflegedienst, Makler § 34c GewO): zuständige Aufsichtsbehörde with address (§ 5 Abs. 1 Nr. 6 DDG).
- Journalistic-editorial content (blog, news, magazine): inhaltlich Verantwortliche(r) with name and address (§ 18 Abs. 2 MStV).
- Verbraucherstreitbeilegung: participation yes/no and the body (§ 36 VSBG; the notice is obligatory for more than 10 employees — whether the client is *bereit* is the client's declaration, never yours).
- DSB appointed? (§ 38 BDSG: 20+ persons regularly processing automatically, or regardless of headcount for large-scale Art. 9/monitoring — Art. 37(1)(b)/(c) DSGVO).

### Phase 2 — Collect processing facts (the DSE side)

Never write a DSE from memory. Derive the processing inventory from the site and codebase: scan scripts, form handlers, mailers, database calls, AI APIs, CRM/webhooks and config; check the network picture (which origins the browser contacts, including fonts, embeds and CDNs); read the cookie/storage picture. Then list every service **actually in use** — each with purpose, data categories, recipients, region, contract (AVV per Art. 28 Abs. 3 DSGVO), transfer mechanism and retention.

Cover at minimum these processing families, one entry per activity actually present:

- Hosting and server logfiles (always present — with log retention).
- Contact and inquiry channels: form, email, phone callback, chat widget.
- Accounts and login (incl. social login profiles — Art. 14 DSGVO when data comes from the provider).
- Booking, ordering, payment and invoicing.
- Newsletter and marketing communication (Double-Opt-In, § 7 Abs. 2 Nr. 2 UWG).
- Analytics, tracking and embedded third-party media (hand the details to `dsgvo-website-audit`, import the result).
- AI features (chatbot, triage, generated content) and applicant processing.
- Data not collected from the Betroffene(r) anywhere in the product — name source and categories per Art. 14(1)(d) and (f) DSGVO.

If code access is unavailable, ask for a runtime capture or a service list from the client and label the inventory's evidence level — a client statement is never upgraded to observed.

### Phase 3 — Draft the Impressum (§ 5 DDG + § 18 MStV)

Build it from [`references/impressum-checkliste.md`](#resource-bd2e26eb4c4b22f0): name + Rechtsform + address, representation, contact with email mandatory, register block where registered, USt-IdNr., then the conditional modules (berufsrechtliche Angaben, Aufsichtsbehörde, § 18 Abs. 2 MStV, VSBG note, image credits). Apply the entity-type rules: full first and last name mandatory for Einzelunternehmer/Freiberufler; "i. G." annotation for a GmbH in Gründung; no register block for a non-registered business. Never infer a Kammer, register court, Aufsichtsbehörde or title from the location or trade.

### Phase 4 — Draft the Datenschutzerklärung (Art. 13/14 DSGVO)

Draft from [`assets/dse-vorlage.md`](#resource-cd2b128006986671) in this order, checking each element against [`references/dse-checkliste.md`](#resource-cfcfdec9e57f224f):

1. Verantwortlicher with contact (Art. 13(1)(a) DSGVO); DSB contact if appointed (Art. 13(1)(b) DSGVO).
2. Per processing purpose: the purpose **and** its concrete legal basis (Art. 13(1)(c) DSGVO); where Art. 6(1)(f) DSGVO applies, name the specific legitimate interest (Art. 13(1)(d) DSGVO).
3. Recipients or categories — **every hop** from the data-flow picture: hoster, mailer, database, CDN, error tracking, AI API, CRM (Art. 13(1)(e) DSGVO).
4. Third-country transfers with the named mechanism (DPF entity verified, or SCC + TIA per Art. 46(2)(c) DSGVO) (Art. 13(1)(f) DSGVO).
5. Retention: concrete periods or concrete criteria — never "as long as necessary" alone (Art. 13(2)(a) DSGVO).
6. Data subject rights with the withdrawal hint (Art. 13(2)(b)-(c) DSGVO), the complaint authority **named** (Art. 77 DSGVO), provision obligation and consequences (Art. 13(2)(e) DSGVO), automated decisions/profiling (Art. 13(2)(f) DSGVO), and Art. 14 DSGVO elements where data is not collected from the Betroffene(r) (e.g. analytics, lead sources, social login profiles).

### Phase 5 — Placement and reachability

- Impressum: labelled exactly "Impressum", reachable from every page within two clicks; also on landing pages and campaign pages; in every language version.
- Datenschutzerklärung: own URL, linked from every page (footer), reachable **without** consent and not covered by the cookie banner; linked at every form where data is collected (layered notice: short notice at the form per Art. 12(1), Art. 13 DSGVO; full text one click away).
- Both texts get a Stand date; multilingual sites get complete parallel versions (Art. 12(1) DSGVO) with German prevailing.

### Phase 6 — Consistency check (DSE vs. reality vs. banner)

Three-way comparison before delivery: (1) what the site and code actually do, (2) what the DSE says, (3) what the cookie banner claims. Any service in the code but not in the DSE is a finding (Art. 13 DSGVO); any service in the DSE or banner that does not exist is a finding (Art. 5(1)(a) DSGVO). Retention periods must match the deletion concept and the VVT (Art. 30 DSGVO); recipients must match the AVV list. Re-run this check whenever a service is added.

## Key rules

- **All Art. 13 mandatory elements present** — controller identity and contact (Art. 13(1)(a) DSGVO), DPO contact (Art. 13(1)(b) DSGVO), purpose + legal basis per processing (Art. 13(1)(c) DSGVO), named legitimate interest for Art. 6(1)(f) DSGVO (Art. 13(1)(d) DSGVO), recipients (Art. 13(1)(e) DSGVO), transfer mechanism (Art. 13(1)(f) DSGVO), retention (Art. 13(2)(a) DSGVO), rights (Art. 13(2)(b) DSGVO), withdrawal (Art. 13(2)(c) DSGVO), complaint authority (Art. 13(2)(d) DSGVO), provision duty (Art. 13(2)(e) DSGVO), automated decisions (Art. 13(2)(f) DSGVO), further processing info (Art. 13(2)(g) DSGVO).
- **Specific retention periods, not "as long as necessary"** — name the duration or the concrete criterion and the statutory anchors (e.g. 8 years for Buchungsbelege, § 147 AO; 10 years for books/Invoices per § 14b UStG/§ 257 HGB — verify what applies to the case).
- **Name the supervisory authority** competent for the Verantwortlicher (Art. 77 DSGVO) — the authority of the client's Bundesland, with address; a generic "you may complain somewhere" is a defect.
- **German language for German consumers**; every site language gets its own full version (Art. 12(1) DSGVO).
- **§ 5 Abs. 1 DDG items complete**: name, address, email mandatory; a contact form alone is not a substitute for the email address.
- **§ 18 Abs. 2 MStV**: any blog/news/magazine content needs the inhaltlich Verantwortliche(r) with name **and address** in the Impressum.
- **No dead EU OS-Plattform link** (platform shut down 20.07.2025; a link is misleading, § 5 UWG); the VSBG note follows § 36 VSBG and the client's own declaration.
- **Impressum and Datenschutzerklärung reachable without consent** and within two clicks; the cookie banner must not cover them.
- **Never copy text from another site** — copyright, wrong facts, and it describes services that are not there.
- **Only evidence-backed technical claims** ("exclusively over HTTPS/TLS", "hosted in Germany") may go into the text; anything unverified is listed under "vor Veröffentlichung prüfen".
- **Contact form** processing rests on Art. 6(1)(b)/(f) DSGVO — no consent checkbox as a legal basis where contract/legitimate interest applies; newsletter needs Double-Opt-In plus proof logging (§ 7 Abs. 2 Nr. 2 UWG).
- **Art. 9 data** anywhere (health, care, biometrics): explicit consent or Art. 9(2)(h) DSGVO + § 22 BDSG named, § 203 StGB safeguards for every processor, stricter TOMs (Art. 32 DSGVO).
- **Conservative rules are labelled** — e.g. preferring EU hosting for Art. 9 data paths, or stating a fixed retention for server logs (≤ 7 days) even where a longer period could be argued.

## Report / deliverable format

Deliver in German: an Impressum text file, a Datenschutzerklärung text file, plus a short review note with this skeleton:

1. **Management Summary** — max 5 bullets: what was drafted/reviewed, overall status, top gaps with norms, evidence level (code + scan / site only / client statements), what is unverified.
2. **Gap table** — one row per missing or wrong element:

   | ID | Element | Norm | Severity | Evidence | Fix |
   |---|---|---|---|---|---|
   | I-01 | USt-IdNr. missing although registered | § 5 Abs. 1 Nr. 4 DDG | high | Impressum page, fetched [date] | add verified ID or state none exists |
   | D-03 | Retention period missing for contact requests | Art. 13(2)(a) DSGVO | high | DSE section 7 | add [x] months, anchor in deletion concept |

   Severity: **critical** (mandatory item missing/unlawful) · **high** (clear defect) · **medium** (weak/conservative-rule) · **OK** · **unknown** (needs client input — name the question).
3. **Service inventory** — Dienst | Zweck | Daten | Rechtsgrundlage | Empfänger/Rolle | AVV | Drittland + Mechanismus | Speicherdauer — the backbone of the DSE and the cross-check target.
4. **Consistency check** — reality vs. DSE vs. cookie banner, listing every mismatch.
5. **Offene Fragen an den Mandanten** — every unknown fact as a question (register number, Kammern, DSB, AVVs).
6. **Vor Veröffentlichung prüfen** — every placeholder-filled statement the client must confirm.
7. **Rechtlicher Hinweis** — the Disclaimer below.

## Disclaimer

> No legal advice. Results must be reviewed by a qualified lawyer or data protection officer.

This is technical-organisational document preparation under RDG-reserved Rechtsberatung boundaries: the auditor may structure, draft and gap-check texts and name the governing norms, but may not give binding Rechtsberatung, decide contested legal classifications, or represent the client towards an Aufsichtsbehörde or an opposing party. Deliverables are drafts, not certified legal texts — never describe them as "abmahnsicher" or "100 % konform"; a lawyer or Datenschutzbeauftragter releases them before publication.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/dse-vorlage.md`](#resource-cd2b128006986671)
- [`references/dse-checkliste.md`](#resource-cfcfdec9e57f224f)
- [`references/impressum-checkliste.md`](#resource-bd2e26eb4c4b22f0)

<a id="resource-cd2b128006986671"></a>

### `assets/dse-vorlage.md`

<!-- embedded-resource: {"path":"assets/dse-vorlage.md","encoding":"utf-8","bytes":11871,"sha256":"3ab889a95651cf8694ff72590ee35b4ef44c0d626e42307d662bd6a13a0a732a"} -->
````markdown
# Datenschutzerklärung — Vorlage (Gerüst)

Ein **Gerüst zum Ausformulieren**, kein fertiger Rechtstext. Vor dem Ausfüllen: die Verarbeitungs-Evidenz (Code, Scan, Datenfluss-Tabelle) vorliegen haben. Nur Module behalten, die die Evidenz hergibt — jedes Modul ohne tatsächliche Verarbeitung löschen. Jeden `[Platzhalter]` ersetzen; unersetzt gebliebene Platzhalter am Ende der Nachricht auflisten, nie ausliefern. Reihenfolge beibehalten. Bei mehrsprachigen Websites jede Sprachfassung vollständig übersetzen (Art. 12 Abs. 1 DSGVO); die deutsche Fassung bleibt maßgeblich (am Ende der Übersetzung vermerken).

Pflichtelemente-Abgleich: Art. 13 Abs. 1 und 2 DSGVO (siehe zugehörige Checkliste), Art. 14 DSGVO bei Daten nicht von der betroffenen Person.

---

## Datenschutzerklärung

### 1. Verantwortlicher

Verantwortlicher im Sinne der DSGVO ist:

[Firma, Rechtsform]
[Straße Hausnummer]
[PLZ Ort]
Vertreten durch: [vertretungsberechtigte Person]
Telefon: [Telefonnummer]
E-Mail: [E-Mail-Adresse]

[MODUL — nur wenn bestellt]
### 2. Datenschutzbeauftragte(r)
[Name / Kanzlei], [Anschrift], E-Mail: [E-Mail-Adresse]

### 3. Allgemeine Hinweise zur Datenverarbeitung
Kurzer Überblick: welche Datenkategorien insgesamt anfallen, auf welchen Rechtsgrundlagen (Art. 6 Abs. 1 lit. a, b, c und f DSGVO) und dass wir personenbezogene Daten nur im erforderlichen Umfang verarbeiten. [Bei Art. 9-Verarbeitung ergänzen: Art. 9 Abs. 2 lit. a bzw. lit. h DSGVO i. V. m. § 22 BDSG nennen.]

### 4. Hosting und Server-Logfiles
Anbieter: [Hoster, Anschrift, Land; Verarbeitungsregion]. Vertrag über Auftragsverarbeitung nach Art. 28 DSGVO (AVV) [abgeschlossen/am … /zu prüfen].
Bei jedem Seitenaufruf automatisch verarbeitete Daten: IP-Adresse, Datum und Uhrzeit, aufgerufene Ressource, Referrer-URL, Browsertyp und -version, Betriebssystem, übertragene Datenmenge.
Zweck: Auslieferung, Stabilität und Sicherheit der Website (Art. 6 Abs. 1 lit. f DSGVO; berechtigtes Interesse: technisch fehlerfreier und sicherer Betrieb).
Speicherdauer: [X Tage], danach Löschung oder Anonymisierung. [Bei Edge/CDN: weltweit verteilte Auslieferungsserver des Anbieters benennen.]

[MODUL — nur bei Verarbeitung außerhalb der EU/des EWR]
### 5. Datenübermittlung in Drittländer
Betroffene Dienste: [Dienste auflisten]. Übermittlung in die USA [bzw. Land] auf Grundlage [des Angemessenheitsbeschlusses zum EU-US Data Privacy Framework — Zertifizierung des konkreten Anbieters geprüft am [Datum] / von Standardvertragsklauseln nach Art. 46 Abs. 2 lit. c DSGVO, ergänzt um [zusätzliche Schutzmaßnahmen]].
Hinweis zum Restrisiko: ein Behördenzugriff im Drittland ist nicht vollständig auszuschließen; ein dem EU-Recht gleichwertiges Datenschutzniveau ist nicht in jedem Fall gewährleistet. Soweit die Verarbeitung auf Ihrer Einwilligung beruht, können Sie diese jederzeit widerrufen.

### 6. Cookies und ähnliche Technologien
Wir speichern bzw. lesen Informationen auf Ihrem Endgerät nur, soweit dies für den von Ihnen ausdrücklich gewünschten Dienst unbedingt erforderlich ist (§ 25 Abs. 2 Nr. 2 TDDDG), oder mit Ihrer Einwilligung (§ 25 Abs. 1 TDDDG, Art. 6 Abs. 1 lit. a DSGVO).
Technisch notwendig: [z. B. Consent-Speicherung, Sitzung, CSRF-Token, Sprachwahl] — Speicherdauer: [X].
Einwilligungsbedürftig: [Kategorien und Dienste aus dem Cookie-Banner / „keine"].
Widerruf: jederzeit mit Wirkung für die Zukunft über [Link „Cookie-Einstellungen" im Fußbereich]. [Hinweis: bereits geladene Dienste werden beim nächsten Seitenaufruf nicht mehr geladen.]

[MODUL — Kontaktformular / Kontakt per E-Mail]
### 7. Kontaktaufnahme
Verarbeitete Daten: [Felder exakt wie im Code, inkl. technisch erfasster Angaben wie Zeitpunkt].
Zweck: Bearbeitung Ihrer Anfrage. Rechtsgrundlage: Art. 6 Abs. 1 lit. b DSGVO (vorvertraglich/vertraglich) bzw. Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an der Beantwortung allgemeiner Anfragen). [Bei Gesundheitsangaben: ausdrückliche Einwilligung Art. 9 Abs. 2 lit. a DSGVO; Hinweis, solche Angaben nur bei Erforderlichkeit zu machen.]
Empfänger: [Mailer, Datenbank, ggf. CRM, Fehlerprotokollierung] — Auftragsverarbeiter mit AVV nach Art. 28 DSGVO.
Speicherdauer: Löschung nach abschließender Bearbeitung, sofern keine Aufbewahrungspflichten entgegenstehen, spätestens [X Monate].

[MODUL — Terminbuchung]
### 8. Terminanfrage / Buchung
Verarbeitete Daten: [Felder]. Zweck: Terminvereinbarung und -durchführung. Rechtsgrundlage: Art. 6 Abs. 1 lit. b DSGVO [bei Gesundheitsbezug: Art. 9 Abs. 2 lit. a oder lit. h DSGVO i. V. m. § 22 BDSG].
[Externes Buchungstool: Anbieter [Firma, Anschrift, Land], Rolle [Auftragsverarbeiter / eigener Verantwortlicher], Drittlandtransfer [ja/nein + Mechanismus].]
Speicherdauer: [X]; [Behandlungsdokumentation: 10 Jahre gem. § 630f Abs. 3 BGB / Berufsordnung — fallbezogen prüfen].

[MODUL — Nutzerkonto / Login]
### 9. Registrierung und Nutzerkonto
Verarbeitete Daten: [Name, E-Mail, Passwort (gehasht), ggf. weitere]. Zweck: Bereitstellung des Kontos. Rechtsgrundlage: Art. 6 Abs. 1 lit. b DSGVO.
Anmeldeprotokollierung (Zeitpunkt, IP) zu Sicherheitszwecken für [X Tage], Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse: Missbrauchsschutz). Authentifizierungsdienstleister: [Anbieter, Land] (Auftragsverarbeiter).
[MODUL Social Login: Alternativanmeldung über [Anbieter]; übermittelte Daten [Name, E-Mail, Profilbild]; der Anbieter erfährt, dass Sie unseren Dienst nutzen; Rechtsgrundlage Art. 6 Abs. 1 lit. b DSGVO; Drittlandtransfer [Mechanismus]; Datenschutzerklärung des Anbieters: [URL].]
Speicherdauer: bis zur Kontolöschung, danach [X Tage] zur Abwicklung; gesetzliche Fristen bleiben unberührt.

[MODUL — Zahlungsabwicklung]
### 10. Zahlungsabwicklung
Anbieter: [Firma, Anschrift, Land]. Der Zahlungsdienstleister verarbeitet Ihre Zahlungsdaten [in eigener Verantwortung / als Auftragsverarbeiter]; wir erhalten [Bestätigung, Betrag, Transaktions-ID]. Rechtsgrundlage: Art. 6 Abs. 1 lit. b DSGVO. Drittlandtransfer: [Mechanismus]. Datenschutzerklärung des Anbieters: [URL].
Aufbewahrung von Rechnungs- und Buchungsbelegen: [X Jahre] (§ 147 AO, § 257 HGB [ggf. § 14b UStG] — fallbezogen prüfen).

[MODUL — Newsletter]
### 11. Newsletter
Anmeldung im Double-Opt-In-Verfahren. Verarbeitete Daten: E-Mail-Adresse [ggf. Name], zu Nachweiszwecken IP-Adresse und Zeitpunkt von Anmeldung und Bestätigung.
Rechtsgrundlage: Art. 6 Abs. 1 lit. a DSGVO, § 7 Abs. 2 Nr. 2 UWG (Einwilligung); Protokollierung des Nachweises Art. 6 Abs. 1 lit. c/f DSGVO.
Versanddienstleister: [Anbieter, Land] (Auftragsverarbeiter). [Erfolgs-/Öffnungsmessung nur mit entsprechender Einwilligung — sonst diesen Satz streichen.]
Abmeldung jederzeit über den Link in jeder E-Mail oder an [E-Mail-Adresse]; danach Löschung aus der Verteilerliste, Nachweisdaten bis [X].

[MODUL — Bewerbungen]
### 12. Bewerbungen
Rechtsgrundlage: § 26 BDSG, Art. 6 Abs. 1 lit. b DSGVO; besondere Kategorien (z. B. Schwerbehindertenstatus) Art. 9 Abs. 2 lit. b DSGVO i. V. m. § 26 Abs. 3 BDSG.
Löschung [6 Monate] nach Abschluss des Verfahrens, sofern keine längere Einwilligung in einen Bewerberpool erteilt wurde. Empfänger: [Bewerbermanagement-Tool / Postfach, Land].

[MODUL — KI-Funktionen]
### 13. KI-gestützte Funktionen
Funktion: [Chatbot / Assistent / automatische Vorprüfung]. Hinweis vor der Nutzung, dass Sie mit einem KI-System kommunizieren (Art. 50 KI-VO).
Verarbeitete Daten: Ihre Eingaben, Gesprächsverlauf, technische Metadaten (Zeitpunkt, Sitzungs-ID). Bitte geben Sie keine sensiblen Daten ein, soweit nicht erforderlich.
Anbieter des KI-Modells: [Firma, Anschrift, Land] als Auftragsverarbeiter; vereinbart: keine Verwendung Ihrer Eingaben zum Training, Löschung nach [X Tagen / unmittelbar]. Drittlandtransfer: [nein — Verarbeitung in [Region] / ja — Mechanismus].
Zweck und Rechtsgrundlage: [Beantwortung von Fragen] — Art. 6 Abs. 1 lit. b DSGVO (aktive Nutzung der Funktion) [bzw. lit. f — berechtigtes Interesse an effizienter Bearbeitung].
Automatisierte Entscheidungen: [Es findet keine Entscheidung im Sinne von Art. 22 DSGVO statt; Ergebnisse werden von Mitarbeitenden geprüft. / Sonst: Logik, Tragweite und Folgen beschreiben, Recht auf menschliche Überprüfung nennen.]
Speicherdauer bei uns: [X].

[MODUL — je tatsächlich genutztem Dienst wiederholen: Statistik, Karten, Video, Captcha, Chat-Widget, Fehlerprotokollierung, Termin-Widget, CDN …]
### 14. [Dienst]
Anbieter: [Firma, Anschrift, Land]. Rolle: [Auftragsverarbeiter mit AVV / gemeinsam Verantwortlicher (Art. 26 DSGVO) / eigener Verantwortlicher].
Zweck: [Zweck]. Verarbeitete Daten: [z. B. IP-Adresse, Geräte- und Browserdaten, Nutzungsverhalten].
Rechtsgrundlage: Art. 6 Abs. 1 lit. a DSGVO i. V. m. § 25 Abs. 1 TDDDG (Einwilligung) [oder Art. 6 Abs. 1 lit. f DSGVO — berechtigtes Interesse benennen, wenn kein einwilligungspflichtiger Endgerätzugriff].
Drittlandtransfer: [nein / ja — Mechanismus]. Speicherdauer: [X].
Datenschutzerklärung des Anbieters: [URL].

### 15. Empfänger und Auftragsverarbeiter (Übersicht)
[Tabelle aus der Datenfluss-Übersicht: Dienst | Zweck | Datenkategorien | Rolle (Art. 28 DSGVO / Art. 26 DSGVO / eigener Verantwortlicher) | Standort/Region | Garantie bei Drittlandtransfer]

### 16. Ihre Rechte
Auskunft (Art. 15 DSGVO), Berichtigung (Art. 16 DSGVO), Löschung (Art. 17 DSGVO), Einschränkung der Verarbeitung (Art. 18 DSGVO), Datenübertragbarkeit (Art. 20 DSGVO) sowie jederzeitiger Widerruf erteilter Einwilligungen mit Wirkung für die Zukunft (Art. 7 Abs. 3 DSGVO). Zur Ausübung genügt eine formlose Nachricht an [E-Mail-Adresse].

> **Widerspruchsrecht (Art. 21 DSGVO)**
> Sie haben das Recht, aus Gründen, die sich aus Ihrer besonderen Situation ergeben, jederzeit gegen die Verarbeitung Sie betreffender personenbezogener Daten, die auf Art. 6 Abs. 1 lit. e oder f DSGVO beruht, Widerspruch einzulegen. Werden Ihre Daten zum Zweck der Direktwerbung verarbeitet, können Sie jederzeit ohne Angabe von Gründen widersprechen.

Beschwerderecht: Sie können sich bei einer Aufsichtsbehörde beschweren, insbesondere bei der für uns zuständigen:
[Name, Anschrift der Aufsichtsbehörde des Bundeslands des Verantwortlichen].

### 17. Datensicherheit
Hinweis auf TLS-Verschlüsselung der Website und technische und organisatorische Maßnahmen nach Art. 32 DSGVO. [Nur verifizierte Angaben: „ausschließlich über HTTPS/TLS" oder „Verschlüsselung ruhender Daten" erst schreiben, wenn Code/Konfiguration es belegt; sonst in die Liste „vor Veröffentlichung prüfen".]

### 18. Pflicht zur Bereitstellung
Ihre Daten sind [gesetzlich vorgeschrieben / vertraglich erforderlich / für den Vertragsschluss notwendig / freiwillig]. Ohne [Daten] können wir [Folge] nicht. Grundlage: Art. 13 Abs. 2 lit. e DSGVO.

### 19. Automatisierte Entscheidungsfindung
[Es findet keine automatisierte Entscheidung einschließlich Profiling nach Art. 22 DSGVO statt. / Sonst: Logik, Tragweite und Folgen beschreiben — abgleichen mit Modul 13.]

### 20. Änderungen dieser Datenschutzerklärung
Stand: [Datum]. Wir passen diese Erklärung an, wenn sich die Rechtslage oder unsere Verarbeitung ändert.

---

## Hinweise zur Nutzung dieser Vorlage

- Nur Module behalten, für die die Verarbeitung belegt ist; Module ohne Beleg löschen (Abschnitt 14 pro Dienst wiederholen).
- Alle Platzhalter ersetzen; Angaben zu Anbietern, Regionen und Speicherfristen nur aus geprüften Quellen (Anbieterdoku mit Datum, AVV, Scan).
- Konsistenzpflicht: Abschnitte 6 und 14 müssen zum Cookie-Banner und zur Checkliste passen; Abschnitt 4 zum Löschkonzept und zur VVT (Art. 30 DSGVO).
- Der Text ist ein Entwurf und ersetzt keine Prüfung durch eine Rechtsanwältin / einen Rechtsanwalt oder eine Datenschutzbeauftragte.
````

<a id="resource-cfcfdec9e57f224f"></a>

### `references/dse-checkliste.md`

<!-- embedded-resource: {"path":"references/dse-checkliste.md","encoding":"utf-8","bytes":9296,"sha256":"7693ba3059107b2ee0b54897fa68088464e32deee60b6a9f8e303cbc3a5ace3a"} -->
````markdown
# Datenschutzerklärung Completeness Checklist (Art. 13/14 DSGVO)

Check every line against the draft before delivery. Each element carries its norm. Status per line: filled / missing / not applicable (with reason) / to verify (client input needed). A Datenschutzerklärung that describes services the site does not run is as defective as one that hides services it runs (Art. 5(1)(a) DSGVO transparency).

## 1. Form and accessibility (Art. 12 DSGVO)

- [ ] Written in clear, plain German for German consumers — concise, transparent, intelligible, easily accessible (Art. 12(1) DSGVO).
- [ ] Own URL, linked in the footer of every page; reachable without consent; not covered by the cookie banner.
- [ ] Layered presentation at data collection points: short notice at the form with link to the full text (Art. 12(1), Art. 13 DSGVO).
- [ ] Every language the website offers has a complete DSE version; German is authoritative (Art. 12(1) DSGVO).
- [ ] Stand/last-updated date given; change note when processing changes.
- [ ] No legal-jargon wall; nested headings and a table of contents for longer texts.

## 2. Mandatory elements (Art. 13(1) DSGVO)

- [ ] **Controller identity**: full name, Rechtsform, postal address, representation, contact — Art. 13(1)(a) DSGVO (matches the Impressum exactly).
- [ ] **DSB contact** where one is appointed: name/office, contact route — Art. 13(1)(b) DSGVO (appointment triggers: § 38 BDSG, Art. 37(1)(b)/(c) DSGVO).
- [ ] **Purpose and legal basis per processing** — one purpose, one basis, named precisely ("Art. 6(1)(b) DSGVO" not "various bases") — Art. 13(1)(c) DSGVO.
- [ ] **Legitimate interests named** wherever Art. 6(1)(f) DSGVO is relied on: the concrete interest pursued, not a formula — Art. 13(1)(d) DSGVO.
- [ ] **Recipients or categories of recipients** — every hop: hoster, mailer, database, CDN, error tracking, AI API, CRM, payment, booking tool — Art. 13(1)(e) DSGVO.
- [ ] **Third-country transfers**: named country, named recipient, and the mechanism (adequacy decision/DPF, SCC per Art. 46(2)(c) DSGVO, or a derogation per Art. 49 DSGVO) with a way to obtain a copy — Art. 13(1)(f) DSGVO, Art. 44 ff. DSGVO.

## 3. Mandatory elements (Art. 13(2) DSGVO)

- [ ] **Retention**: concrete period or concrete criteria per data category — never "as long as necessary" alone — Art. 13(2)(a) DSGVO; statutory anchors named where they set the period (e.g. § 147 AO, § 257 HGB for booking records, § 14b UStG for invoices — verify applicability per case).
- [ ] **Data subject rights**: Auskunft (Art. 15), Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung (Art. 18), Datenübertragbarkeit (Art. 20), Widerspruch (Art. 21) — Art. 13(2)(b) DSGVO; the Art. 21 objection highlighted in print (drucktechnisch hervorgehoben).
- [ ] **Right to withdraw consent** (Art. 7 Abs. 3 DSGVO) with the concrete *how* (link, button, address) — Art. 13(2)(c) DSGVO.
- [ ] **Right to lodge a complaint** with a Aufsichtsbehörde, the competent authority **named** (authority of the Verantwortlicher's Bundesland, with address) — Art. 13(2)(d), Art. 77 DSGVO.
- [ ] **Provision duty**: whether provision is a statutory/contractual requirement or needed to conclude a contract, and consequences of not providing — Art. 13(2)(e) DSGVO.
- [ ] **Automated decisions/profiling** incl. meaningful information on logic, significance and consequences — also for AI scoring features — Art. 13(2)(f) DSGVO, Art. 22 DSGVO.
- [ ] **Further processing** for a new purpose: information on that purpose — Art. 13(2)(g) DSGVO.

## 4. Art. 14 DSGVO elements (data not collected from the Betroffene(r))

- [ ] Sources named for indirectly obtained data (analytics profiles, lead lists, social login profiles, publicly available registers) — Art. 14(1)(f) DSGVO.
- [ ] Data categories per source — Art. 14(1)(d) DSGVO.
- [ ] All Art. 13(1)(b)-(f) and 13(2)(a)-(f) elements mirrored for these processing activities.
- [ ] Timing: information given at least at first communication/first disclosure, at the latest within one month — Art. 14(3) DSGVO (check the actual mechanism, e.g. at registration).

## 5. Per-service disclosure requirements

Every service module (analytics, maps, video, captcha, booking, newsletter, payment, AI, chat widget, error tracking, fonts/CDN) contains:

- [ ] Provider with full name, address and country — not just a logo or product name.
- [ ] Purpose in the client's words, specific ("Zustellung von Bestellbestätigungen", not "Verbesserung unserer Services").
- [ ] Data categories actually transmitted (IP, device data, form fields, order data …).
- [ ] Legal basis per use; where consent-based: § 25 Abs. 1 TDDDG for the device access named alongside Art. 6(1)(a) DSGVO.
- [ ] Role of the provider: Auftragsverarbeiter (Art. 28 DSGVO, AVV) / gemeinsam Verantwortlicher (Art. 26 DSGVO) / eigener Verantwortlicher — with the correct consequence for the text.
- [ ] Third-country transfer + mechanism, or "Verarbeitung in der EU/Deutschland" only when verified.
- [ ] Retention for that service's data.
- [ ] Link to the provider's own Datenschutzerklärung where the provider is an own Verantwortlicher.
- [ ] Cookie/identifier table entries (name, purpose, lifetime) consistent with the cookie banner's category tables.

## 6. Recipients and transfer disclosure

- [ ] Recipient table covers the complete data-flow picture, including the easily missed hops: mailbox provider, database host, CDN, log drains, error tracking, CI/CD logs, webhooks/automation, HR/applicant tools.
- [ ] Sub-processors of processors addressed (approval/notification per Art. 28 Abs. 2 DSGVO) — at least a statement plus the provider's list reference.
- [ ] Art. 26 DSGVO arrangements named where joint controllership exists (Meta Pixel/Page Insights, social plugins, some booking platforms).
- [ ] Transfer mechanism named per recipient: DPF (verify the specific entity on the official list, date the check), SCC per Art. 46(2)(c) DSGVO + TIA, or Art. 49 derogation (consent) — never "angemessenes Schutzniveau" without a reason.
- [ ] Residual-risk sentence where data may reach authorities in the third country (honest, not alarmist).
- [ ] Region facts (hosting region, edge functions, tagging server) verified — an "EU only" claim the infrastructure does not support is a defect.

## 7. Retention and deletion

- [ ] Each data category has a period or criterion (Art. 13(2)(a) DSGVO); the list matches the deletion concept (Löschkonzept) and the VVT (Art. 30 DSGVO).
- [ ] Statutory retention named with its norm (e.g. 8 years for Buchungsbelege per § 147 AO/§ 257 HGB; 10 years for books and received invoices per § 14b UStG — case-check what applies; applicant data 6 months after the procedure per § 15 Abs. 4 AGG reasoning).
- [ ] Server logs: fixed short period named (R: ≤ 7 days or justified).
- [ ] Consent proof data: period named (Art. 7 Abs. 1 DSGVO accountability).
- [ ] Backups mentioned where deletion does not reach them immediately (criterion instead of silence).

## 8. Rights, complaints, contacts

- [ ] One named contact channel for data subject requests that actually reaches a responsible person (Art. 12 DSGVO); the one-month response deadline process is organisational — confirm it exists (Art. 12(3) DSGVO).
- [ ] Identity check for requests described as proportionate (no passport copy for a newsletter question) — Art. 12(6) DSGVO.
- [ ] Objection right for Art. 6(1)(f) DSGVO processing explained with the "besondere Situation" wording; direct advertising objection without reasons (Art. 21 Abs. 2/3 DSGVO) plus unsubscribe route for newsletters.
- [ ] Competent Aufsichtsbehörde named with address (Art. 77 DSGVO); if the client is unsure, the check is an open question, not a blank.
- [ ] Right to lodge a judicial remedy mentioned (Art. 79 DSGVO) — optional in practice but standard in quality texts (R).

## 9. "DSE vs. reality" consistency checklist

Run this three-way comparison (code/runtime picture ↔ DSE ↔ cookie banner) before every delivery and every relaunch:

- [ ] Every service found in code or runtime appears in the DSE — and every DSE service exists in reality (delete stale modules; Art. 5(1)(a) DSGVO).
- [ ] Cookie banner categories and service tables match the DSE modules and the actual pre/post-consent behaviour.
- [ ] Recipients in the DSE = recipients in the data-flow table = processors with signed AVVs (Art. 28 Abs. 3 DSGVO).
- [ ] Retention periods in the DSE = deletion concept = VVT = what the code actually implements (cron/TTL found in code).
- [ ] Legal bases in the DSE match the deployment: a consent-based service must be consent-gated; a contract-based form must not carry a superfluous consent checkbox.
- [ ] Transfer statements match the infrastructure (hosting region, tagging server, edge).
- [ ] Impressum and DSE agree on the Verantwortlicher's name, address and representation.
- [ ] Language versions complete and aligned; German authoritative.
- [ ] Technical claims ("TLS", "encryption at rest", "hosted in Germany") verified in code/config or flagged "vor Veröffentlichung prüfen".
- [ ] No placeholder markers remain in the delivered text; every unknown is listed in the open questions.
````

<a id="resource-bd2e26eb4c4b22f0"></a>

### `references/impressum-checkliste.md`

<!-- embedded-resource: {"path":"references/impressum-checkliste.md","encoding":"utf-8","bytes":7968,"sha256":"c04bee94f0ddcbcac7a344725d72d0b422cf75a1bcb0dc57b1fd66f1513b74ba"} -->
````markdown
# Impressum Checklist (§ 5 DDG, § 18 MStV)

Work every row; mark each mandatory item as filled / missing / not applicable with a reason and an evidence reference (fetched page with date, register excerpt, client statement). Never infer a Kammer, register court, Aufsichtsbehörde or professional title from the location or trade — unknown items go to the open questions. (R) = conservative drafting rule, stricter than the statutory minimum.

## 1. Universal mandatory items (§ 5 Abs. 1 DDG)

- [ ] Page labelled exactly "Impressum" (not hidden under "Kontakt", "AGB" or "Über uns") — § 5 Abs. 1 DDG.
- [ ] Full name / company name with correct Rechtsform (GmbH, UG (haftungsbeschränkt), AG, e.V., GbR …) — § 5 Abs. 1 Nr. 1 DDG.
- [ ] Ladungsfähige Anschrift: street, number, PLZ, city — no P.O. box, no "c/o" as the only address — § 5 Abs. 1 Nr. 1 DDG.
- [ ] Vertretungsberechtigte(r) named for juristic persons and associations — § 5 Abs. 1 Nr. 1 DDG.
- [ ] Email address mandatory; telephone number (a contact form alone does not satisfy § 5 Abs. 1 Nr. 2 DDG).
- [ ] Register entry block where registered: Registergericht + Registernummer (HRB/HRA/PR/VR) — § 5 Abs. 1 Nr. 3 DDG.
- [ ] USt-IdNr. per § 27a UStG where one exists — § 5 Abs. 1 Nr. 4 DDG; alternatively Steuernummer where only that applies.
- [ ] Insolvenzverwalter/Stellungnahme not required — do not add filler; keep the block factual.

## 2. Entity-type specifics

### Einzelunternehmer / Freiberufler (not registered)

- [ ] First name and last name spelled out (a pure brand/fantasy name is insufficient) — § 5 Abs. 1 Nr. 1 DDG.
- [ ] No Handelsregister block unless actually entered (HRA for registered sole traders).
- [ ] USt-IdNr. only if assigned; Steuernummer need not be published (R: prefer USt-IdNr. only).
- [ ] Freiberufler: professional module per section 3 applies.

### GmbH / UG (haftungsbeschränkt)

- [ ] Rechtsform exactly as registered ("GmbH", "Unternehmergesellschaft (haftungsbeschränkt)").
- [ ] Geschäftsführer named; managing directors of a GmbH must be named individually (not only "die Geschäftsführung").
- [ ] Register court + HRB number — § 5 Abs. 1 Nr. 3 DDG.
- [ ] GmbH i. G.: add "in Gründung" / "i. G." and note the pending entry.
- [ ] USt-IdNr. — § 5 Abs. 1 Nr. 4 DDG.

### AG

- [ ] Vorstand named (chair identified), Aufsichtsrat chair where customary; Rechtsform "Aktiengesellschaft".
- [ ] Register court + HRB number; Grundkapital is not a § 5 DDG item (do not add unless the client wants it).
- [ ] USt-IdNr. — § 5 Abs. 1 Nr. 4 DDG.

### e.V.

- [ ] Registered association: "eingetragener Verein", Registergericht + VR number, Vorstand with first and last names.
- [ ] Non-registered association: full names of the Vorstand, no register block.
- [ ] Statutory purpose not mandatory under § 5 DDG (fine to include if the client wants).

### GbR / partnership

- [ ] All partners named with full names (a GbR is not registered in the Handelsregister).
- [ ] Where the partnership itself trades under a name: name the partners behind it.

## 3. Berufsrechtliche Angaben (§ 5 Abs. 1 Nr. 5 DDG)

Applies to regulated professions (Heilberufe, Rechtsanwälte, Steuerberater, Architekten, Ingenieure …):

- [ ] Gesetzliche Berufsbezeichnung exactly as awarded (not an invented variant) + state of award.
- [ ] Zuständige Kammer with full name and address.
- [ ] Berufsrechtliche Regelungen named (Berufsordnung, state professional law, fee schedule) with an accessible source/link.
- [ ] No Kammer or title invented — verify against the client's documents or the Kammer's register (open question otherwise).

## 4. Erlaubnispflichtige Tätigkeiten (§ 5 Abs. 1 Nr. 6 DDG)

- [ ] Zuständige Aufsichtsbehörde named with address for licensed activities (Pflegedienst § 72 SGB XI, Makler § 34c GewO, Gastronomie, Pfandleiher …).
- [ ] Permit basis stated where helpful (e.g. Zulassung nach § 72 SGB XI durch [Stelle]).
- [ ] Regulated-but-not-licensed cases checked against the sector's own rules — grey zone: name the reasoning.

## 5. Journalistic-editorial content (§ 18 Abs. 2 MStV)

- [ ] Any blog, news, magazine or regular editorial content triggers: inhaltlich Verantwortliche(r) with first name, last name and **address** (address mandatory even when identical to the operator).
- [ ] Named person is actually responsible and reachable; a pure company designation without a person is insufficient.
- [ ] Applies per language version of the editorial offering.

## 6. Verbraucherstreitbeilegung (§ 36 VSBG)

- [ ] Statement on willingness/obligation to take part in dispute resolution before a Verbraucherschlichtungsstelle — obligatory notice for operators with more than 10 employees (§ 36 Abs. 1 VSBG); § 36 Abs. 3 VSBG exempts smaller ones (the notice may still be given).
- [ ] "Bereit" vs. "verpflichtet" is the client's declaration — ask, never set it yourself.
- [ ] Where participating: name the Schlichtungsstelle with address/URL.
- [ ] **No link to the EU OS-Plattform** (ec.europa.eu/consumers/odr) — shut down 20.07.2025; a remaining link is misleading (§ 5 UWG) and marks copy-paste text. Remove from old Impressen and AGB.

## 7. Reachability and placement

- [ ] Reachable from every page within a maximum of two clicks; persistent link in the footer — § 5 Abs. 1 DDG (easily recognizable, immediately accessible, permanently available).
- [ ] Also present on landing pages, campaign pages, microsites and social profiles pointing at the site.
- [ ] Cookie banner must not cover the Impressum link; the page loads without any consent interaction.
- [ ] Multilingual site: complete Impressum in every offered language (translate the content, not the Rechtsform) — Art. 12(1) DSGVO; German version authoritative (R).
- [ ] Stand date at the end; update on every change of name, address, representation or register data.
- [ ] Registered office/branch addresses only where legally relevant; do not list every warehouse (R: clarity).

## 8. Common Abmahnfehler (check existing Impressen first)

| Error | Norm | Severity |
|---|---|---|
| Missing or wrong address ("Postfach", wrong PLZ) | § 5 Abs. 1 Nr. 1 DDG | critical |
| No email address ("only reachable via form") | § 5 Abs. 1 Nr. 2 DDG | critical |
| Missing register block although GmbH/AG/e.V. registered | § 5 Abs. 1 Nr. 3 DDG | critical |
| Wrong/invented register number, court or Kammer | § 5 Abs. 1 Nr. 3/5 DDG | critical |
| Missing professional module for regulated professions | § 5 Abs. 1 Nr. 5 DDG | critical |
| Missing Aufsichtsbehörde for licensed activity | § 5 Abs. 1 Nr. 6 DDG | high |
| No § 18 Abs. 2 MStV editor for blog/news content | § 18 Abs. 2 MStV | high |
| Dead OS-Plattform link | § 5 UWG (misleading) | high |
| Outdated legal citations ("§ 5 TMG", "§ 55 RStV") in the text | accuracy/§ 5 UWG signal | medium |
| Impressum only inside AGB or behind a consent banner | § 5 Abs. 1 DDG | high |
| Copy-pasted "Haftung für Links" blocks presented as mandatory | none — legally inert | medium (signal only) |
| Fantasy name only for a sole trader | § 5 Abs. 1 Nr. 1 DDG | critical |
| Stand date missing; stale data after relocation | § 5 Abs. 1 DDG | medium |

## 9. Cross-checks before delivery

- [ ] Every mandatory item either filled from a verified source or listed in the open questions — no placeholder ships.
- [ ] Names/addresses identical in Impressum, Datenschutzerklärung, footer and the DSE's Verantwortlicher block (mismatches confuse Betroffene(r) and courts).
- [ ] Register number and USt-IdNr. match the client's documents (Zusammenfassende Meldung/register excerpt).
- [ ] The Impressum's contact address is the same channel the Datenschutzerklärung names for data subject requests (Art. 12 DSGVO) and it actually reaches someone.
- [ ] Disclaimer note attached to the deliverable: draft, to be reviewed by a lawyer before publication.
````
