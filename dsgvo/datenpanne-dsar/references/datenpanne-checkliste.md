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