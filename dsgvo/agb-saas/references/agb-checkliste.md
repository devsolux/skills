# AGB Review Checklist — B2B SaaS

Structured first-pass review of German AGB and SaaS contract terms against §§ 305-310 BGB and the data-protection interface. Work top to bottom; each block produces findings with the exact clause wording, the norm, and a severity (unwirksam / abmahnrisiko / negotiation). German legal terms stay in German throughout.

---

## Phase 0 — Classify before you check

| Question | Why it matters |
|---|---|
| Who are the parties? Unternehmer or Verbraucher (§ 14 BGB)? | Consumer rules (§ 309 BGB, § 312j BGB, §§ 327 ff. BGB) only bite where Verbraucher are customers. |
| Shared AGB for B2B and B2C? | Then the stricter B2C catalogue governs the whole document — one bad clause hits all customers. |
| Pure B2B SaaS? | § 310 Abs. 1 Satz 1 BGB disapplies parts of the catalogue, but § 305c BGB and § 307 BGB still apply. |
| Signed contract with individual negotiation? | Individually negotiated clauses escape AGB control; a clause buried in the AGB that was "negotiated" needs proof of actual negotiation. |
| Software as Dienstleistung or digital content? | For Verbraucher, §§ 327 ff. BGB apply to digital products; SLA and Gewährleistung design differs accordingly. |

---

## Block 1 — Inclusion of the AGB (§ 305 Abs. 2 BGB)

- [ ] Adequate notice of the AGB before contract conclusion (a link or reference at the order/signature step, not only in a footer).
- [ ] Reasonable possibility to take note of the exact version (accessible text, downloadable, no login wall).
- [ ] The AGB version used is identifiable (date/version stamp; archive the incorporated version).
- [ ] No incorporation by "continued performance counts as acceptance" — that is not valid inclusion (§ 305 Abs. 2 BGB).
- [ ] Order of precedence stated: individually negotiated terms beat the AGB (otherwise surprises accumulate under § 305c BGB).

Pass criterion: notice + access + version identity, all before the contract is concluded.

## Block 2 — Surprise and transparency (§ 305c BGB, § 307 Abs. 1 Satz 2 BGB)

- [ ] No überraschende Klauseln: unusual terms (e.g. unilateral Änderungsvorbehalt hidden in a "support" section, Vertragsstrafe in a confidentiality clause) are not where a customer would look for them.
- [ ] No multi-layer definitions: a term defined differently in two sections fails § 305c Abs. 1 BGB and § 307 Abs. 1 Satz 2 BGB.
- [ ] Performance scope is measurable: "SLA as specified on our website" = incorporation of a unilaterally changeable document = **unwirksam** risk (§ 307 Abs. 1 Satz 2 BGB).
- [ ] Defined terms and deadlines are unambiguous (response times, maintenance windows, cure periods).

Pass criterion: a competent business reader can determine rights and obligations without a lawyer and without a second document the vendor controls.

## Block 3 — Content control pipeline (§ 307, §§ 308, 309 BGB)

Order of operations for every clause:

1. Inclusion (Block 1) and § 305c BGB — if a clause is surprising, stop: it never became a term.
2. § 307 Abs. 1 Satz 1 BGB — unangemessene Benachteiligung; balance both sides' interests.
3. § 307 Abs. 1 Satz 2 BGB — clarity and determinateness.
4. § 307 Abs. 2 Nr. 1 BGB — vague statutory escape words ("wenn erforderlich", "im angemessenen Umfang") without criteria.
5. § 307 Abs. 2 Nr. 2 BGB — deviation from the essential idea of the underlying statutory regime (e.g. gutting Nacherfüllung for digital content under §§ 327 ff. BGB).
6. Catalogue check: § 308 BGB (Ermessensspielraum items — clauses merely "ineffective unless reasonable"), § 309 BGB (blacklist without discretion).
7. B2B overlay: per § 310 Abs. 1 Satz 2 BGB only § 308 Nr. 1, 2, 5 and § 309 BGB apply between Unternehmer, and only to the extent required to enforce the blacklist of Art. 3 Directive 93/13/EEC — the rest is § 305c/§ 307 review only.

---

## Clause-by-clause review table

| Clause | Norm anchor | Pass criteria | Fail triggers (→ severity) |
|---|---|---|---|
| Leistungsbeschreibung | § 307 Abs. 1 Satz 2 BGB | Functions, modules, scope of use (seats, volume), support content defined and versioned | "as we determine from time to time"; scope defined only on a changeable web page (**unwirksam** risk) |
| Verfügbarkeit / SLA | § 307 Abs. 1 BGB | Measurable uptime figure, measurement window, exclusions (force majeure, announced maintenance), remedy ladder | Vague "best effort" as sole commitment; SLA credits that silently replace Gewährleistung rights (**negotiation**, sometimes **unwirksam**) |
| Support | § 307 Abs. 1 Satz 2 BGB | Response times, channels, service hours, severity levels | "Support at our discretion"; zero-hour commitments that contradict marketing claims (**abmahnrisiko** if advertised elsewhere) |
| Änderungen (service & terms) | § 307 BGB, § 308 Nr. 4 BGB interface | Changes only for triftiger Grund, announced in advance, Sonderkündigungsrecht on adverse change | Free-standing "we may modify the service at any time" (**unwirksam** risk) |
| Preise | § 307 BGB; PAngV only where Verbraucher see prices | Gross price or net + VAT statement clear; price adjustment tied to objective factors, symmetric, with exit right | Unilateral index-free increases mid-term (**unwirksam** risk) |
| Zahlung | § 307 BGB | Due date, dunning steps, right to suspend after warning, interest rate statutory | Suspension or termination without prior notice; set-off ban ignoring § 309 Nr. 3 BGB scope (**negotiation**/**unwirksam** in B2C) |
| Haftung | § 276 Abs. 3 BGB, § 309 Nr. 7 BGB, § 310 Abs. 1 BGB | Cap for leichte Fahrlässigkeit (e.g. 12 months' fees), carve-ins for Kardinalpflichten, no exclusion of intent | Blanket exclusion incl. gross negligence or injury to life/body/health (**unwirksam**); no cap at all (**negotiation**) |
| Gewährleistung | §§ 327 ff. BGB for Verbraucher, § 307 Abs. 2 Nr. 2 BGB | Nacherfüllung described; minor/major defect escalation defined | "as is" for core functionality; total exclusion against Verbraucher (**unwirksam**, § 309 Nr. 8 BGB) |
| Kündigung / Laufzeit | § 307 BGB, § 309 Nr. 9 BGB interface | Term, notice period, extraordinary termination, data export after termination | Evergreen renewal with unreasonably early objection deadline (**abmahnrisiko**/**unwirksam** via § 310 Abs. 1 Satz 2 BGB); termination for convenience only on one side (**negotiation**) |
| Vertragsstrafe | § 307 BGB, § 309 Nr. 6 BGB interface | Tied to a specific determinable obligation (e.g. confidentiality, exit deadline), reasonable amount | Flat penalties for "any breach" or amounts unrelated to typical harm (**unwirksam** risk) |
| Gerichtsstand | § 38 ZPO, § 307 BGB | Between Unternehmer: provider's seat generally workable with § 38 ZPO formal compliance | Venue clause against Verbraucher outside their place of residence (**unwirksam**, § 307 BGB) |
| Rechtswahl | Art. 3 Rom I-VO | German law named consistently | Mandatory consumer law of the customer's country ignored in mixed contracts (**abmahnrisiko**) |
| Salvatorische Klausel | § 306 BGB | Simple clause: ineffective term replaced by statutory law; rest survives | Promise of "geltungserhaltende Reduktion" to the nearest valid term (**unwirksam** as written) |

---

## Block 4 — Data-protection interface (Art. 28 DSGVO)

- [ ] AVV present as a separate annex or standalone agreement whenever the SaaS processes personal data on behalf of the customer (Art. 28 Abs. 3 DSGVO) — never only a clause in the AGB body.
- [ ] AVV covers all Art. 28 Abs. 3 DSGVO items: subject matter, duration, nature and purpose, type of personal data, categories of data subjects, obligations and rights of the controller.
- [ ] Sub-prozessoren: prior general authorisation with named list plus objection right, or case-by-case approval (Art. 28 Abs. 2 Satz 2 DSGVO); flow-down per Art. 28 Abs. 4 DSGVO.
- [ ] TOMs described at a level that survives comparison with the marketing site (Art. 32 DSGVO).
- [ ] Breach notification to the customer "without undue delay" with a concrete hour count (Art. 33 DSGVO interface).
- [ ] Deletion/return at contract end, including backups, with a defined timeline (Art. 28 Abs. 3 Satz 2 lit. g DSGVO duties).
- [ ] Audit rights defined (documentation first, on-site with cause) — Art. 28 Abs. 3 Satz 2 lit. h DSGVO.
- [ ] Transfers outside the EEA flagged with the transfer mechanism (Art. 46 Abs. 2 lit. c DSGVO SCCs or adequacy) — both in the AVV and the DSE pointer (Art. 13 DSGVO).
- [ ] Product-side consent mechanics (TDDDG § 25) documented separately from the AVV — device access is not covered by the contract.

---

## Block 5 — Final pass

- [ ] Every finding quotes the clause text and cites the norm.
- [ ] severities assigned: unwirksam / abmahnrisiko / negotiation — no unlabelled "risk".
- [ ] Suggested wording offered for every unwirksam finding (German skeleton, `[Platzhalter]` markers).
- [ ] Open commercial questions listed (cap level, minimum term, SLA numbers) rather than silently decided.
- [ ] Items needing case-specific checks marked "verify with current law".