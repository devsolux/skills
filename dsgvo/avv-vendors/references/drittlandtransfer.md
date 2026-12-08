# Drittlandtransfer — Entscheidungsbaum und Dokumentation

Assessment method for transfers of personal data to third countries or international organisations (Art. 44-49 DSGVO), for every recipient and Unterauftragsverarbeiter outside the EEA. Assess the concrete legal entity and the concrete data flow — not the vendor brand, not the marketing claim.

## 0. Is it a transfer at all?

A Drittlandtransfer exists whenever personal data is made available to a party outside the EEA — including:

- **remote access** from a third country (offshore support, parent-company admins, follow-the-sun operations) to EU-hosted data;
- **onward transfers** by a processor to its own subprocessors (the chain must be covered end to end);
- **backups, log aggregation and monitoring** replicated outside the EEA;
- routing through a third country even if storage is "in the EU".

An EU region selection (e.g. `eu-central-1`) narrows the exposure but does not answer these questions — verify against the AVV, the subprocessor list and the provider's documentation.

## 1. Decision tree

```text
1. Destination covered by an adequacy decision (Art. 45 DSGVO)?
   YES → record decision + scope; DONE (re-verify status periodically).
   NO  → continue.
2. EU-US Data Privacy Framework applicable to this exact entity and data category?
   YES → record certification (entity, date checked) + recommend SCCs as fallback; DONE.
   NO  → continue.
3. Appropriate safeguards under Art. 46 DSGVO in place?
   SCCs (Art. 46 Abs. 2 lit. c) → correct module + complete annexes + TIA → record.
   BCRs (Art. 47) → approved + scope covers this flow → record.
   Code of conduct / certification (Art. 46 Abs. 2 lit. e/f) → approved + binding → record.
   NONE → continue.
4. Art. 49 DSGVO derogation for an occasional, non-repetitive transfer?
   YES → name the derogation + justify + document; monitor that it stays occasional.
   NO  → UNPROTECTED TRANSFER: suspend or fix before go-live — this is a Kritisch finding.
```

## 2. Adequacy decisions (Art. 45 DSGVO)

The Commission has found certain countries "adequate". Where a decision covers the destination, no further mechanism is needed — but record *which* decision and check its scope and validity date.

**EU-US Data Privacy Framework (DPF)** — the adequacy decision of 10 July 2023 relies on the US certification programme:

- It applies **only** to the specific entity that is actively certified **and** only for the data categories covered by that certification (HR data is often a separate scope).
- Verify on the official list ([dataprivacyframework.gov/list](https://www.dataprivacyframework.gov/list)) with the date you checked; never rely on memory or a vendor's homepage claim.
- **Status caveat:** the framework has been challenged in court (General Court, T-553/23, dismissed September 2025; appeal pending) and its future depends on proceedings and reviews. State in deliverables that the DPF is valid until a court or legislator says otherwise, verify the current status before relying on it, and treat SCCs as a fallback for continuity.
- Even under the DPF, a TIA-style check of the vendor's actual posture (transparency reporting, government-access policy) is prudent; US surveillance law questions (FISA Section 702, EO 12333, CLOUD Act) are the reason the framework exists and the reason it keeps being litigated.

## 3. Appropriate safeguards (Art. 46 DSGVO) — SCCs and beyond

**Standardvertragsklauseln (SCCs)** — Commission Implementing Decision (EU) 2021/914. Module by role:

| Situation | Module |
|---|---|
| Exporter controller → importer controller | Module 1 |
| Exporter controller → importer processor (the classic AVV + US vendor case) | Module 2 |
| Exporter processor → importer subprocessor (chain) | Module 3 |
| Exporter processor → importer controller (data return) | Module 4 |

Implementation checklist:

- Correct module(s) selected and initialled; no modification of the standard clauses (supplementary terms in a separate addendum).
- Annex I (parties, description of transfer incl. data categories, Betroffene(r), purpose, frequency, retention; competent Aufsichtsbehörde), Annex II (TOMs), Annex III (subprocessors, for Module 2/3) — all filled; empty annexes are the most common defect.
- Docking clause (Clause 7) if group entities will accede; choice of law/forum of the exporter's Member State (Clauses 17/18).
- Clause 14/15 reality: the TIA is documented, and the importer commits to challenge disproportionate government-access requests and to notify where lawful.

**BCRs (Art. 47 DSGVO)** — approved binding corporate rules; confirm approval status and that the flow falls within their scope.

**Codes of conduct / certification (Art. 46 Abs. 2 lit. e/f DSGVO)** — usable only when approved and binding on the importer; document the instrument and its scope.

## 4. Transfer Impact Assessment (after Schrems II, C-311/18)

Whenever the tool rests on Art. 46 safeguards (and prudently also under the DPF), assess whether the destination's law and practice undermine the safeguards:

1. **Know the transfer** — entity, country, data, volume, onward transfers, format, retention.
2. **Identify the tool** — which Art. 46 instrument, which clauses are exposed to foreign law (SCC Clause 14/15).
3. **Assess destination law** against the European Essential Guarantees: (a) access based on clear, precise, accessible rules; (b) necessity and proportionality; (c) independent oversight; (d) effective remedies for the individual. For the US this centers on FISA 702 / EO 12333 and the redress architecture built around EO 14086; for other destinations use the current EDPB and authority material ([edpb.europa.eu](https://www.edpb.europa.eu)).
4. **Supplementary measures** where gaps exist (section 5).
5. **Document** — outcome is one of: transfer may proceed / may proceed with supplementary measures / must be suspended.
6. **Re-evaluate** — annually and on triggers (new law or ruling in the destination, adequacy/DPF change, government-access request received, material change of data or scale).

## 5. Supplementary measures (Garantien ergänzen)

Only measures effective *in practice* count:

**Technical (the strong ones)**

- End-to-end or application-layer encryption before transfer, keys held exclusively in the EEA by the exporter — effective when the importer only ever sees ciphertext (storage, backup, transport). Useless if the importer must process plaintext.
- Pseudonymisation with the mapping table held exclusively in the EEA — effective when the importer does not need to re-identify. Pseudonymized data remains personal data; it is a protection measure, not an exit from the DSGVO.
- Split processing across jurisdictions so no single third-country party holds the complete dataset.
- Transport encryption (TLS) alone is baseline only — it does not defeat compelled disclosure at rest.

**Contractual**

- Obligation to challenge disproportionate government-access requests (SCC Clause 15); notification of such requests where lawful; transparency reports; audit rights.

**Organisational**

- Access minimisation (fewest people, shortest time), documented incident process for government access, regular review of the measures' effectiveness.

Anonymisation before transfer removes the flow from the DSGVO entirely — but only genuinely irreversible anonymisation (Recital 26 DSGVO); "we hash the names" is pseudonymisation.

## 6. Art. 49 DSGVO — Ausnahmen, letztes Mittel

Derogations are for **occasional and non-repetitive** transfers only and are interpreted strictly by the authorities:

- explicit consent (Art. 49 Abs. 1 lit. a) — after being informed of the specific risks of the transfer, freely given, no consent laundering in general terms;
- necessary for a contract with the Betroffene(r) or pre-contractual measures (lit. b);
- important reasons of public interest (lit. c), legal claims (lit. e), vital interests (lit. f) — narrow, case-specific;
- the "compelling legitimate interests" catch-all (Abs. 2) is a last resort with notification duties.

A continuous SaaS integration, ongoing support access or a recurring data sync can **not** be carried by Art. 49 — use Art. 46 tools. If a vendor proposes "consent" as its transfer basis for an ongoing service, that is a Kritisch finding.

## 7. Documentation duties

- **VVT** — Art. 30 Abs. 1 lit. e DSGVO: for every processing activity, the transfers to third countries including the Garantien relied on. Keep the VVT row and the transfer register consistent.
- **Transfer register** (working document): `Flow | Exporter | Importer (entity) | Country | Data | Tool (Art. 45/46/49) | Module / decision reference | TIA date + outcome | Subprocessors covered | Re-verification date`.
- **SCC file** — executed clauses, annexes, addendum with supplementary measures, TIA, proof of certification checks (date + source for DPF lookups).
- **Datenschutzerklärung** — Art. 13 Abs. 1 lit. f DSGVO: the transfer and the mechanism must be disclosed to the Betroffene(r); "we may use service providers" is not enough when data goes to a third country.
- **Review log** — every re-check (DPF status, TIA trigger, adequacy change) with date, result and consequence; unverifiable statuses go to the open questions list, not into the report as facts.