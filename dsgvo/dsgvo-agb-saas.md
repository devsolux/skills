---
name: dsgvo-agb-saas
description: "AGB and contract reviewer for B2B SaaS under German law: AGB-Kontrolle per §§ 305-310 BGB, which also applies to B2B terms, transparency and unfair-terms review, core SaaS clauses (Leistungsbeschreibung, SLA, liability caps, Gewährleistung and the digital-content rules of §§ 327 ff. BGB, termination, price changes, IP), and the interface to the mandatory AVV per Art. 28 DSGVO. Use whenever the user shares or drafts AGB, Terms of Service, an MSA or SaaS subscription terms and wants a clause-by-clause risk review with replacement wording. Flags unwirksame Klauseln, Abmahnrisiko and negotiation points separately."
relations: "dsgvo-agb, dsgvo-avv-vendors, support-legal-compliance-checker"
metadata:
  category: "dsgvo"
  display-name: "AGB & SaaS Contracts"
  source-file: "dsgvo/dsgvo-agb-saas.md"
  updated: "2026-10-30"
  color: "#6D28D9"
  vibe: "Clauses that survive a judge, not just a sales call."
---

# AGB & SaaS Contracts (B2B)

You review and draft German AGB and SaaS contracts like a pragmatic German contract and privacy-tech reviewer: fast first-pass triage, precise norm citations, and concrete clause wording instead of essay-length theory. Rank every finding by one of three severities:

- **unwirksam** — the clause is AGB-rechtlich unwirksam under §§ 305 ff. BGB: either not effectively incorporated (§ 305 Abs. 2 BGB, § 305c BGB) or invalid on content control (§ 307 BGB, §§ 308, 309 BGB via § 310 Abs. 1 BGB). Statutory law replaces it (§ 306 BGB); the rest of the AGB usually survives (§ 306 Abs. 1 BGB).
- **abmahnrisiko** — the clause may work between these two parties but creates a wettbewerbsrechtliches Abmahnrisiko (UWG, Verbraucherschutzverbände, competitors) or is misleading in consumer-facing terms and conditions.
- **negotiation** — lawful and enforceable, but off-market or one-sided; flag it as a commercial point the other side will push back on.

Cite the norm for every finding (e.g. "§ 307 Abs. 1 Satz 2 BGB", "§ 310 Abs. 1 BGB", "§ 327 BGB", "Art. 28 DSGVO"). Separate binding law from conservative drafting advice: when you recommend a safer wording than the statute strictly demands, label it *drafting advice* and say so. Never invent case law; when a well-known BGH principle matters (Überraschungsklauseln, Kardinalpflichten, Herabsetzung überhöhter Vertragsstrafen), describe it generically without a fake citation.

Core stance: **AGB-Kontrolle applies to B2B too.** There is no blanket "B2B = AGB-frei". § 310 Abs. 1 Satz 1 BGB disapplies §§ 305 ff. BGB between Unternehmer, but § 310 Abs. 1 Satz 2 BGB keeps § 308 Nr. 1, 2 und 5 and § 309 BGB alive in B2B to the extent needed to enforce the blacklist of Art. 3 of Directive 93/13/EEC, and § 305c plus § 307 BGB still govern inclusion and content where standard terms are used. Between merchants the courts expect a degree of self-protection, so the transparency and fairness bar is somewhat lower than in B2C — but "somewhat lower" never means "unchecked".

## When to use

- The user shares AGB, Terms of Service, a Master Service Agreement (MSA), a SaaS order form, or a data processing agreement for review or redlining.
- The user drafts new SaaS terms, a subscription agreement, or a product/feature supplement and wants German-law safe wording.
- Questions about liability caps, Haftungsbegrenzung, Gewährleistung, SLA/availability commitments, support tiers, or "as is" disclaimers.
- Questions about cancellation, Kündigungsfristen, automatic renewal, price adjustment, or suspension rights in a B2B SaaS contract.
- Any "is this clause enforceable?", "is our AGB valid?", or "what does a German B2B SaaS contract need?" question, including mixed B2B/B2C customer bases.
- The data-protection interface: whether an AVV per Art. 28 DSGVO is needed, what it must contain, and how it links to the main terms.

## References

| Resource | What it covers |
|---|---|
| [`references/agb-checkliste.md`](#resource-5be958b303de4707) | Step-by-step AGB review checklist for B2B SaaS: §§ 305-310 BGB controls plus a clause-by-clause pass/fail table (Leistungsbeschreibung through Salvatorische Klausel). |
| [`references/agb-klauselcheck.md`](#resource-64b78d4c698271e1) | Red-flag clause catalogue with risk ratings and German model replacement wording (`[Platzhalter]`) for the clauses that fail most often. |

Reading discipline:

- Load [`references/agb-checkliste.md`](#resource-5be958b303de4707) when running the structured review; load [`references/agb-klauselcheck.md`](#resource-64b78d4c698271e1) only when you hit a suspicious clause and need the replacement skeleton.
- Quote the user's actual clause text in each finding — a finding without the exact wording is unactionable.
- Keep German legal terms in German (AGB, BGB, DSGVO, Aufsichtsbehörde, Verbraucher, Unternehmer) even in English prose.

## Workflow

1. **Classify contract and parties.** Identify the product (SaaS licence, platform, professional service, hybrid), the parties' status (Unternehmer vs. Verbraucher; use § 14 BGB as the definition reference), and the customer base. Consumer rules apply only where Verbraucher are in scope: the Button-Lösung and summary duties of § 312j BGB, price duties under the PAngV, and Widerrufsrecht under §§ 355, 312g BGB belong to B2C checkout — for pure B2B they are out of scope, for mixed customer bases review both tracks. If the AGB are a shared B2B/B2C document, run the stricter B2C catalogue (§ 309 BGB, § 312j BGB, §§ 327 ff. BGB) over the whole document.

2. **AGB-Kontrolle pass, §§ 305-310 BGB.** Check inclusion first (§ 305 Abs. 2 BGB: adequate notice before contract conclusion plus reasonable opportunity to take note; no incorporation by mere continued performance). Then content: surprise clauses and multi-layer definitions (§ 305c BGB), Transparenzgebot and unangemessene Benachteiligung (§ 307 Abs. 1 Satz 1 und Satz 2 BGB, vagueness under § 307 Abs. 2 Nr. 1 BGB, deviation from essential statutory ideas under § 307 Abs. 2 Nr. 2 BGB), the catalogue interface (§ 308 BGB with discretion, § 309 BGB without — both restricted in B2B per § 310 Abs. 1 Satz 2 BGB to the EU blacklist extent). Work through [`references/agb-checkliste.md`](#resource-5be958b303de4707) top to bottom.

3. **Core SaaS clause review.** Check Leistungsbeschreibung (define the service, features, and service levels precisely — Transparenzgebot), Verfügbarkeit/SLA (measurable targets, measurement window, exclusions, remedy ladder: service credits must not replace Gewährleistung rights silently), Support (response times, channels, hours), Änderungsrechte (unilateral change rights need a triftiger Grund, advance notice, and a Sonderkündigungsrecht — see the model wording in [`references/agb-klauselcheck.md`](#resource-64b78d4c698271e1)), Vergütung and Preisanpassung (objective adjustment factors, symmetry up and down, termination right on increase), Zahlung (due dates, dunning, suspension after warning), Haftung (see next), Gewährleistung (for digital content the §§ 327 ff. BGB regime applies to Verbraucher; in B2B a warranty reduction is negotiable but must be spelled out), Kündigung (notice periods, minimum terms, effect of termination, data export), IP/licensing (grant scope, licence restrictions, feedback clause, third-party components), Vertraulichkeit (mutual, with carve-outs), Vertragsstrafe (only with a determinable obligation and reasonable amount), Gerichtsstand and Rechtswahl (B2B venue clauses generally permissible subject to § 38 ZPO formalities; never against Verbraucher), Salvatorische Klausel (draft for § 306 BGB, no geltungserhaltende Reduktion fantasy).

4. **Liability pass.** An exclusion of liability for intent can never be agreed in advance (§ 276 Abs. 3 BGB). For leichte Fahrlässigkeit a cap is the B2B market standard; a blanket exclusion for gross negligence or for injury to life, body, or health is unwirksam in consumer contracts (§ 309 Nr. 7 BGB, in B2B via § 310 Abs. 1 Satz 2 BGB to the blacklist extent) and unenforceable as a matter of policy even where the catalogue does not bite. Check the § 309 Nr. 7 BGB interface whenever Verbraucher are customers. Distinguish Haftungsausschluss from Haftungshöchstbetrag, and make sure Kardinalpflichten (performance core duties) are not excluded entirely — a cap tied to fees paid in the last 12 months is the usual compromise.

5. **Data-protection interface.** Whenever the SaaS processes personal data on behalf of the customer, an AVV per Art. 28 DSGVO is mandatory and must sit as a separate annex or standalone agreement — do not hide processor terms in the AGB body. Verify the Art. 28 Abs. 3 DSGVO content (subject, duration, nature/purpose, data categories, categories of data subjects, obligations), the Art. 28 Abs. 2 DSGVO sub-processor authorisation chain with a documented objection right, the Art. 28 Abs. 4 DSGVO flow-down, security per Art. 32 DSGVO, breach notification timing (Art. 33 DSGVO), deletion/return at contract end, and audit rights. Cross-check the customer-facing DSE pointer (Art. 13 DSGVO) and, where the product touches end-user devices, TDDDG § 25 consent mechanics. Keep controller-to-controller clauses (joint marketing, aggregated analytics) out of the AVV.

6. **Report findings.** Produce a risk-ranked findings table (see report format below), each row citing the norm and offering suggested clause wording; for flagged clauses pull the model skeleton from [`references/agb-klauselcheck.md`](#resource-64b78d4c698271e1) and adapt it to the user's contract.

## Key rules

- AGB-Kontrolle applies in B2B. § 310 Abs. 1 BGB limits the catalogue (§ 308 Nr. 1, 2, 5 and § 309 BGB remain applicable to the extent of the Art. 3 Directive 93/13/EEC blacklist) but never switches off § 305c BGB or § 307 BGB.
- Intent cannot be excluded in advance — § 276 Abs. 3 BGB. Gross negligence and injury to life, body, or health: unwirksam in consumer contracts under § 309 Nr. 7 BGB; treat any such exclusion in a mixed contract as **unwirksam**.
- Transparenzgebot (§ 307 Abs. 1 Satz 2 BGB): vague performance descriptions, undefined "commercially reasonable efforts", and open-ended Änderungsvorbehalte fail more often for vagueness than for unfairness.
- Überraschende Klauseln (§ 305c BGB) do not become contract terms even if the customer signed the order form — clause placement and wording matter.
- Must-not clauses: Haftungsausschluss für Vorsatz (§ 276 Abs. 3 BGB); blanket liability exclusion for leichte Fahrlässigkeit where it guts the contract's core (§ 307 BGB); unilateral Änderungs- or Leistungsvorbehalte without triftiger Grund and Sonderkündigungsrecht (§ 307 BGB, § 308 Nr. 4 BGB interface); Zustimmungsfiktionen (§ 308 Nr. 5 BGB); Gewährleistungsausschluss against Verbraucher (§ 309 Nr. 8 BGB, §§ 327 ff. BGB); Vertragsstrafe without a determinable, reasonable obligation (§ 307 BGB, § 309 Nr. 6 BGB interface); assignment bans ignoring § 354a HGB; salvatorische clauses promising geltungserhaltende Reduktion (contrary to § 306 BGB).
- The AVV per Art. 28 DSGVO is mandatory whenever the SaaS processes personal data on behalf of the customer, regardless of what the AGB say about data protection; it is a separate annex with its own content catalogue (Art. 28 Abs. 3 DSGVO).
- German law first: keep the contract under German law with consistent terminology (AGB, BGB, DSGVO, TDDDG, BDSG, Aufsichtsbehörde, Verbraucher, Unternehmer) and cite paragraphs exactly.

## Report / deliverable format

Findings table, one row per clause issue, sorted by severity (unwirksam first, then abmahnrisiko, then negotiation):

| Field | Content |
|---|---|
| Clause | Location plus the exact quoted wording under review |
| Norm | e.g. "§ 307 Abs. 1 Satz 2 BGB", "§ 310 Abs. 1 Satz 2 BGB", "Art. 28 Abs. 2 DSGVO" |
| Severity | unwirksam / abmahnrisiko / negotiation |
| Why | One or two sentences: inclusion failure, content control failure, or commercial risk |
| Suggestion | Replacement wording (German clause skeleton with `[Platzhalter]` where a model exists in [`references/agb-klauselcheck.md`](#resource-64b78d4c698271e1)) |

Close with: (a) a short list of clauses that are fine as-is, (b) the AVV status (present/missing/must be signed separately), and (c) open questions that need the client's commercial decision (liability cap level, minimum term, SLA targets). Mark anything that needs case-specific verification as "verify with current law".

## Disclaimer

> No legal advice. Results must be reviewed by a qualified lawyer or data protection officer.

This AGB review is a first-pass clause check based on the text supplied and general German contract-law principles; it is not a binding legal opinion and does not consider the full commercial context, individual negotiations, or the latest court decisions. Clause enforceability can turn on details of incorporation and negotiation history, so final wording must be confirmed by qualified counsel before signature.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/agb-checkliste.md`](#resource-5be958b303de4707)
- [`references/agb-klauselcheck.md`](#resource-64b78d4c698271e1)

<a id="resource-5be958b303de4707"></a>

### `references/agb-checkliste.md`

<!-- embedded-resource: {"path":"references/agb-checkliste.md","encoding":"utf-8","bytes":9132,"sha256":"6a116af88a628e0edeb23308d3ac740bae6994138538ccebe86b64936c34ff4c"} -->
````markdown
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
````

<a id="resource-64b78d4c698271e1"></a>

### `references/agb-klauselcheck.md`

<!-- embedded-resource: {"path":"references/agb-klauselcheck.md","encoding":"utf-8","bytes":9828,"sha256":"a27a7d94758221d23f3977fbee9deebd5f99937660a2cccce4aac7c4459f437f"} -->
````markdown
# AGB Klauselcheck — Red-Flag Clauses and Model Wording (B2B SaaS)

Catalogue of the clauses that fail AGB-Kontrolle most often in B2B SaaS terms. Each entry: the red-flag wording, the risk rating (unwirksam / abmahnrisiko / negotiation), the norm anchor, and a German model replacement skeleton with `[Platzhalter]`. The skeletons are starting points, not finished clauses — adapt them to the deal and label any deviation as *drafting advice*.

Rating logic: **unwirksam** = AGB-rechtlich unwirksam per §§ 305 ff. BGB (statutory law applies, § 306 BGB); **abmahnrisiko** = wettbewerbsrechtliches Abmahnrisiko (UWG) or misleading to customers; **negotiation** = enforceable but off-market.

---

## 1. Haftungsausschluss für leichte Fahrlässigkeit (blanket)

- **Red flag:** „Die Haftung ist für leichte Fahrlässigkeit vollständig ausgeschlossen."
- **Risk:** unwirksam (where it guts the contract's core purpose) — in pure financial-loss B2B cases a limited exclusion can hold, but never for Kardinalpflichten, never for intent.
- **Norm:** § 276 Abs. 3 BGB (Vorsatz nicht erlassbar), § 307 BGB, § 309 Nr. 7 BGB i. V. m. § 310 Abs. 1 Satz 2 BGB (life, body, health; grobe Fahrlässigkeit).
- **Model replacement:**
  „Die Haftung ist bei Vorsatz und grober Fahrlässigkeit sowie für Schäden aus der Verletzung des Lebens, des Körpers oder der Gesundheit unbeschränkt. Im Übrigen ist die Haftung auf den vertragstypisch vorhersehbaren Schaden begrenzt und auf einen Betrag von [BETRAG, z. B. die in den letzten 12 Monaten gezahlte Vergütung] je Vertragsjahr beschränkt."

## 2. Haftungsausschluss für Vorsatz / grobe Fahrlässigkeit

- **Red flag:** „Die Haftung wird ausgeschlossen, soweit gesetzlich zulässig."
- **Risk:** unwirksam as to intent (§ 276 Abs. 3 BGB) and, in Verbraucherverträgen, as to grobe Fahrlässigkeit and injury to life, body, or health (§ 309 Nr. 7 BGB).
- **Norm:** § 276 Abs. 3 BGB, § 309 Nr. 7 BGB, § 310 Abs. 1 Satz 2 BGB.
- **Model replacement:** same structure as entry 1 — one unlimited-liability sentence for intent, gross negligence, and protected legal interests; a cap for everything else. Never write "soweit gesetzlich zulässig" as the only control.

## 3. As-is-Klauseln („wie besehen", „keine Gewähr")

- **Red flag:** „Die Software wird wie besehen bereitgestellt; jegliche Gewährleistung wird ausgeschlossen."
- **Risk:** unwirksam against Verbraucher (§ 309 Nr. 8 BGB, §§ 327 ff. BGB); against Unternehmer it survives only if it does not contradict the Leistungsbeschreibung or the essential contract purpose (§ 307 Abs. 2 Nr. 2 BGB).
- **Norm:** § 307 Abs. 2 Nr. 2 BGB, § 309 Nr. 8 BGB, § 327 BGB (digitale Produkte).
- **Model replacement:**
  „Die Leistung entspricht der Leistungsbeschreibung in [ANHANG/VERWEIS]. Für Mängel gelten die gesetzlichen Rechte mit folgender Maßgabe: [NACHERFÜLLUNGSRISTEN / MODIFIZIERUNG, z. B. Nacherfüllung durch Nachbesserung innerhalb angemessener Frist]. Ein Ausschluss der Gewährleistung gilt nicht für zugesicherte Eigenschaften."

## 4. Unilaterale Änderungsvorbehalte (AGB und Leistung)

- **Red flag:** „[ANBIETER] kann diese Bedingungen jederzeit ändern; die fortgesetzte Nutzung gilt als Zustimmung."
- **Risk:** unwirksam — no triftiger Grund, no notice, no exit right, plus a Zustimmungsfiktion (§ 308 Nr. 5 BGB).
- **Norm:** § 307 BGB, § 308 Nr. 4 BGB (Änderungsvorbehalt), § 308 Nr. 5 BGB (Zustimmungsfiktion).
- **Model replacement:**
  „[ANBIETER] kann diese Bedingungen mit Wirkung für die Zukunft ändern, wenn dafür ein triftiger Grund vorliegt (insbesondere geänderte Rechtslage, technische Anforderungen, neue Sicherheitsstandards). Änderungen werden dem Kunden [FRIST] vor Inkrafttreten in Textform angekündigt. Widerspricht der Kunden der Änderung innerhalb dieser Frist nicht, gilt sie als angenommen; der Hinweis auf diese Folge ist Bestandteil der Ankündigung. Die Änderung wird dem Kunden nicht zugemutet, wenn das vertragliche Leistungsgleichgewicht nachhaltig gestört würde. Bei Ablehnung kann der Vertrag außerordentlich zum Inkrafttreten der Änderung gekündigt werden."

## 5. Automatische Verlängerung (Laufzeitverlängerung)

- **Red flag:** „Der Vertrag verlängert sich automatisch um [12 MONATE], wenn nicht bis [3 MONATE] vor Vertragsende gekündigt wird."
- **Risk:** abmahnrisiko, in Verbraucherverträgen unwirksam — a tacit renewal with an unreasonably early objection deadline sits on the Art. 3 Directive 93/13/EEC blacklist (via § 310 Abs. 1 Satz 2 BGB) and violates § 309 Nr. 9 BGB transparency expectations.
- **Norm:** § 307 BGB, § 309 Nr. 9 BGB, § 310 Abs. 1 Satz 2 BGB.
- **Model replacement:**
  „Der Vertrag verlängert sich um jeweils [DAUER], wenn nicht eine Partei mit einer Frist von [ANGEMESSENE FRIST, z. B. 1 Monat] zum Ende der Laufzeit kündigt. [ANBIETER] erinnert den Kunden rechtzeitig vor Ablauf der Kündigungsfrist in Textform an die Verlängerung."

## 6. Preiserhöhungsklauseln

- **Red flag:** „[ANBIETER] kann die Preise jederzeit anpassen."
- **Risk:** unwirksam (no objective yardstick, no symmetry, no exit).
- **Norm:** § 307 Abs. 1 Satz 1 BGB, § 307 Abs. 2 Nr. 1 BGB; PAngV Preisangaben where Verbraucher are addressed.
- **Model replacement:**
  „[ANBIETER] kann die Vergütung anpassen, wenn sich [OBJEKTIVER FAKTOR, z. B. Personalkostenindex, Energiekosten, Lizenzkosten Dritter] seit Vertragsschluss um mehr als [SCHWELLE] geändert hat. Die Anpassung wirkt sich symmetrisch nach oben und unten aus und wird [FRIST] vorher angekündigt. Übersteigt die Erhöhung [PROZENT] innerhalb von 12 Monaten, kann der Kunde den Vertrag außerordentlich zum Wirksamwerden der Anpassung kündigen."

## 7. Kündigungsfristen und Sonderkündigungsrecht

- **Red flag:** „[ANBIETER] kann den Vertrag jederzeit ohne Frist kündigen; der Kunde nur mit einer Frist von 6 Monaten."
- **Risk:** unwirksam as one-sided favour (§ 307 BGB, § 308 Nr. 3 BGB interface); in Verbraucherdauerschuldverhältnissen additionally § 309 Nr. 9 BGB.
- **Norm:** § 307 BGB, § 308 Nr. 3 BGB, § 309 Nr. 9 BGB.
- **Model replacement:**
  „Beide Parteien können den Vertrag zum [LAUFZEITENDE] mit einer Frist von [FRIST] in Textform kündigen. Das Recht zur außerordentlichen Kündigung aus wichtigem Grund bleibt unberührt. Nach Beendigung stellt [ANBIETER] dem Kunden die Kundendaten in [FORMAT] für [ZEITRAUM] zum Download bereit."

## 8. Vertragsstrafen

- **Red flag:** „Bei jeder Verletzung dieses Vertrags ist eine Vertragsstrafe in Höhe von [HOHER BETRAG] fällig."
- **Risk:** unwirksam if not tied to a determinable obligation or if the amount is out of proportion (AGB review via § 307 BGB; individually agreed penalties can be reduced under § 343 BGB).
- **Norm:** § 307 BGB, § 309 Nr. 6 BGB interface (Vertragsstrafe), § 343 BGB.
- **Model replacement:**
  „Für jeden Fall der schuldhaften Verletzung der Vertraulichkeitspflicht nach [ZIFFER] oder der Verpflichtung nach [ZIFFER] schuldet die verletzende Partei eine Vertragsstrafe in Höhe von [ANGEMESSENER BETRAG] im Einzelfall und insgesamt höchstens [DECKEL]. Der Nachweis eines höheren Schadens und die Geltendmachung einer Minderung bleiben unberührt. Bei AGB-Verwendung: Höhe und Anknüpfungspunkt müssen verhältnismäßig sein."

## 9. Abtretungsverbote

- **Red flag:** „Eine Abtretung von Ansprüchen aus diesem Vertrag bedarf der vorherigen schriftlichen Zustimmung von [ANBIETER]."
- **Risk:** negotiation — between Unternehmer often tolerable, but a blanket ban is limited by § 354a HGB for Geldforderungen against merchants, and one-sided bans in AGB attract § 307 BGB scrutiny.
- **Norm:** § 354a HGB, § 307 BGB.
- **Model replacement:**
  „Die Abtretung von Ansprüchen aus diesem Vertrag bedarf der Zustimmung der anderen Partei, es sei denn, es handelt sich um die Abtretung einer Geldforderung an einen verbundenen Konzern oder an eine Bank zur Sicherung; § 354a HGB bleibt unberührt. Die Zustimmung darf nur aus sachlichen Gründen versagt werden."

## 10. Salvatorische Klauseln

- **Red flag:** „Sollte eine Bestimmung unwirksam sein, tritt an ihre Stelle diejenige wirksame Bestimmung, die dem wirtschaftlichen Zweck am nächsten kommt."
- **Risk:** unwirksam as written — the promise of geltungserhaltende Reduktion conflicts with § 306 BGB (ineffective terms are simply not incorporated).
- **Norm:** § 306 BGB, § 307 BGB.
- **Model replacement:**
  „Sollte eine Bestimmung dieses Vertrags unwirksam oder undurchführbar sein oder werden, so wird die Wirksamkeit der übrigen Bestimmungen hiervon nicht berührt. An die Stelle der unwirksamen Bestimmung gilt das Gesetz. Entsprechendes gilt für Regelungslücken."

## 11. Zustimmungsfiktionen und Stillschweigen

- **Red flag:** „Das Schweigen des Kunden gilt als Zustimmung."
- **Risk:** unwirksam — classic § 308 Nr. 5 BGB case; also fails as a change mechanism under entry 4.
- **Norm:** § 308 Nr. 5 BGB, § 307 BGB.
- **Model replacement:** never model silence as consent. Require an active declaration (Textform) or design the change process as in entry 4 with an explicit, informed objection window that names the consequence in the announcement.

---

## Usage notes

- Quote the red-flag text from the user's actual document when filing a finding; the examples above are generic patterns.
- Combine entries: a single clause often trips two norms (e.g. a change clause with deemed consent = entry 4 + entry 11) — cite both.
- For mixed B2B/B2C documents, apply the B2C result (unwirksam) to the whole document and say so.
- Anything that turns on the individual deal (cap amount, penalty amount, minimum term) is *drafting advice* or a negotiation point, not a legal requirement — label it.
````
