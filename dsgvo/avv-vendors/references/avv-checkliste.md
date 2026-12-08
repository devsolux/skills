# AVV Checkliste — Art. 28 DSGVO Clause by Clause

Working checklist for reviewing an Auftragsverarbeitungsvertrag (AVV) or a provider's DPA document. Review the *referenced* document, not the marketing page that links to it. For each row record: present / present but deficient / missing, with the exact clause reference of the reviewed contract version.

## A. Prüfung vor dem Klammerkasten

1. **Rollenklärung** (see section C) — is a AVV the right instrument at all?
2. **Vertragsstand** — which document and version governs (main contract, AVV, annexes, order form)? Incorporated terms must be attached or archived.
3. **Art. 28 Abs. 1 DSGVO** — the client may only use processors providing "sufficient guarantees"; due diligence evidence belongs in the vendor file (see section D).

## B. Pflichtklauseln nach Art. 28 Abs. 3 DSGVO

Header block (Art. 28 Abs. 3 Satz 1 DSGVO) — subject matter, duration, nature and purpose of processing, type of personal data, categories of data subjects, obligations and rights of the controller. If these are only "as set out in the service contract", the service contract must actually define them.

| # | Klausel (DE) | Norm | So sieht "gut" aus | Red Flags |
|---|---|---|---|---|
| a | Weisungsgebundenheit / Dokumentierte Weisungen | Art. 28 Abs. 3 lit. a DSGVO | Processing only on documented instructions, **including transfers to third countries**; duty to inform before processing if EU/member-state law compels deviation (unless notification is prohibited) | "at the controller's discretion" softened to "commercially reasonable"; no transfer wording; vendor may process "to improve its services" |
| b | Vertraulichkeit | Art. 28 Abs. 3 lit. b DSGVO | All authorised personnel committed to confidentiality in writing or under a statutory duty; commitment survives employment | only "industry-standard confidentiality"; no coverage of contractors/support staff |
| c | Technische und organisatorische Maßnahmen (TOMs) | Art. 28 Abs. 3 lit. c DSGVO, Art. 32 DSGVO | TOM annex that is filled and current; vendor may not reduce the level materially without prior notice/consent; measures match the risk (Art. 32 Abs. 2 DSGVO) | annex refers to a website; "state of the art" with no measures named; silent on encryption and access control |
| d | Unterauftragsverarbeitung | Art. 28 Abs. 3 lit. d DSGVO, Abs. 2, Abs. 4 | Prior specific **or** general written authorisation; on general authorisation: active advance notice of additions/replacements with name, location, function, data scope, transfer basis; real objection right with resolution path and exit; same obligations flow down; processor remains fully liable | only a web list to monitor; notice "without undue delay" *after* the change; objection right with no consequence; no flow-down |
| e | Unterstützung bei Betroffenenrechten | Art. 28 Abs. 3 lit. e DSGVO | Technical and organisational assistance for Art. 12-22 DSGVO requests (access, rectification, erasure, portability, objection); vendor forwards direct requests and does not answer them alone; defined response support times | "controller is solely responsible"; no export/deletion capability; vendor answers Betroffene(r) directly without instruction |
| f | Mithilfe bei Melde-, Konsultations- und Sicherheitspflichten | Art. 28 Abs. 3 lit. f DSGVO | Assistance with Art. 32-36 DSGVO: security, breach notification (Art. 33), DPIA (Art. 35), prior consultation (Art. 36); provides information and documentation on request | no breach-cooperation clause; refuses to support DPIAs; no named security contact |
| g | Löschung oder Rückgabe | Art. 28 Abs. 3 lit. g DSGVO | At controller's choice: return in a machine-readable format or deletion of all data **and existing copies** at end of service, unless law requires storage (named!); written deletion certificate with a deadline; backups addressed | "deleted within our normal cycle"; no copies/backups wording; no certificate; retention claim without naming the statute |
| h | Kontroll- und Prüfrechte | Art. 28 Abs. 3 lit. h DSGVO | All information necessary to demonstrate compliance; audits/inspections allowed and contributed to, by controller or its mandated auditor; certifications/audit reports as *support*, not as a blanket substitute | "audit only via SOC 2 report"; on-site audit "at vendor's sole discretion"; frequency limits that make exercise impossible (e.g. once per contract term) |

Additional required elements:

- **Breach notification path** (Art. 33 Abs. 2 DSGVO): notification to the controller "without undue delay" — a concrete deadline (e.g. 24-48 h) is the negotiable refinement; content: nature of the breach, categories and approximate numbers, likely consequences, measures taken. Without this clause the client cannot meet its own 72-hour duty (Art. 33 Abs. 1 DSGVO).
- **Written form** (Art. 28 Abs. 9 DSGVO): electronic form suffices — but there must be a binding, archivable document. A checkbox in an order form works only if the full AVV text is incorporated and retrievable.
- **Transfers** (Chapter V, Art. 44 ff. DSGVO): the AVV must name the mechanism for every third-country recipient — see `references/drittlandtransfer.md`.
- **Liability** (Art. 82 Abs. 2 DSGVO): the processor is liable for damage when it acts outside/against instructions or fails processor-specific duties; check the liability caps do not hollow this out for the client's key risks.

## C. Rollenklassifikation — Art. 26 vs. Art. 28 vs. eigener Verantwortlicher

Ask per data flow, not per vendor:

1. Who determines the **purpose** of this processing? (If both sides do — Art. 26 DSGVO gemeinsame Verantwortlichkeit; a Art. 26 arrangement with the essence available to Betroffene(r) is then required.)
2. Who determines the **essential means** (data categories, retention, core tooling)? The client should; if the vendor sets them for its own ends, it trends toward independent controller.
3. Does the vendor use the data for **its own purposes** (product improvement, model training, benchmarking, ads, its own customer account)? That part is independent controllership — a AVV cannot cover it; disclosure as recipient and a data-use agreement are the tools.
4. Is the vendor merely a **conduit** (payment provider, email transport)? It may still be a processor for the transport and an independent controller for its own compliance duties — split the flows.

## D. Vendor Due Diligence — Fragebogenbausteine

Collect per vendor (depth scaled by risk tier); archive answers in the vendor file as Art. 28 Abs. 1 DSGVO evidence:

**Governance and law**

- DPO or privacy lead named with contact; establishments and processing locations; DSGVO-compliance governance (Art. 5 Abs. 2 DSGVO accountability).
- Records of processing (Art. 30 Abs. 2 DSGVO) maintained? Enforcement actions, fines or investigations in the past five years?
- Own legal bases for its own processing; DPIA process (Art. 35 DSGVO) available to support the client.

**TOMs and security (Art. 32 DSGVO)**

- Encryption at rest and in transit (algorithms, key management, who holds keys).
- Access control (RBAC, MFA, least privilege, access reviews), tenant segregation, secure development, vulnerability management and penetration testing cadence.
- Logging/monitoring, backup and recovery (region! retention!), incident detection capability and mean time to detect.
- Physical security of processing locations; subprocessor security flow-down.

**Certifications and attestations**

- ISO 27001 / 27701 (certificate, scope, body), SOC 2 Type II (report period and scope), cloud-specific schemes (e.g. CSA STAR), Art. 40 codes of conduct, Art. 42 certifications. Certifications support the assessment; they never replace the AVV clauses.

**Breach notification path**

- Named 24/7 security contact, contractual deadline, content standard (Art. 33 Abs. 2 DSGVO), history of incidents and how they were handled.

**Data handling and exit**

- Retention and deletion approach per data category; certified deletion on exit (who signs, in what form, by when).
- Handling of forwarded Betroffenenrechte requests with SLA; export formats.
- All processing locations and subprocessors incl. support-access countries; transfer mechanisms per location.
- Training/confidentiality regime for staff with access; how quickly a new subprocessor is communicated.

## E. Review output

Per contract, produce: clause matrix (section B rows with status), role classification with the section C answers, open due-diligence items (section D) with the risk of leaving them unanswered, transfer register lines (feeds `references/drittlandtransfer.md`), and a Maßnahmenplan separating legal must-haves from negotiation recommendations. Kritikalität scale: **Kritisch** (no AVV or void transfer basis), **Hoch** (missing mandatory clause, no subprocessor control), **Mittel** (weak wording, missing documentation), **OK**, **Unklar** (input needed — say from whom).

## F. Typical defects in standard vendor DPAs

- TOM annex links to a web page that can change unilaterally — no versioned measures, no protection against silent reduction.
- Deletion "in accordance with applicable law" without naming the statute and without a deadline or certificate.
- Subprocessors only as a website list to monitor — no active notice, no objection right with consequences.
- Audit right replaced wholesale by a SOC 2 report or ISO certificate.
- No breach-notification deadline ("without undue delay" only) — the client cannot plan its 72-hour window (Art. 33 Abs. 1 DSGVO).
- The AVV is "incorporated by reference" and nobody archived the referenced document.
- Liability cap excluding data-protection claims entirely, or governing law/forum far from the client's jurisdiction without reason.