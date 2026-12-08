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