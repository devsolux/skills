# AGB-Kontrolle Handbook (§§ 305-310 BGB)

Working reference for reviewing German AGB of non-SaaS businesses: what counts as AGB, how terms are incorporated, how content control works, and which clause families to check per contract type. Every step produces findings with the exact clause wording, the norm, and a severity (unwirksam / abmahnrisiko / negotiation point). German legal terms stay in German throughout.

---

## 1. What counts as AGB, and what is an individual agreement

- **AGB (§ 305 Abs. 1 BGB)** are preformulated contract terms for a multitude of contracts that one party (the Verwender) *stellt* (puts on the table) at contract conclusion. Two elements matter: preformulation for repeated use, and one-sided setting without real negotiation.
- **No AGB where genuinely negotiated (Aushandeln, § 305 Abs. 1 BGB).** The burden of proving that a clause was actually negotiated sits with the Verwender. A signature, a legal review, or choosing between preformulated variants does not count as Aushandeln. Look for negotiation traces: marked-up drafts, change requests, minutes.
- **Once-only preformulated terms can still be AGB**: in Verbraucherverträgen, preformulated terms are controlled even if meant for single use, as long as the Verbraucher could not influence the content (§ 310 Abs. 3 Nr. 2 BGB).
- **Individual agreements win (§ 305b BGB).** A genuinely individually agreed term overrides AGB on the same subject. Record which single term was agreed and which AGB scope remains.
- **Battle of Forms.** When Einkaufsbedingungen and Verkaufsbedingungen collide, do not assume the later-sent document governs. Establish contract conclusion (offer, counter-offer, confirmation, actual performance) and analyse the contradicting clauses separately.

## 2. Einbeziehung: the clause must become part of the contract

For Verbraucher, § 305 Abs. 2 BGB requires three separate findings:

1. **Ausdrücklicher Hinweis** at contract conclusion — visible in the normal run of events, not hidden behind a link wall or posted at a closed gate.
2. **Zumutbare Kenntnisnahme** of the actual text — readable font, accessible language, technically retrievable.
3. **Einverständnis** of the other side — express or through knowing conduct.

Online check (shop order flow):

- Link to the AGB directly before the order button; the text must be retrievable and storable/reproducible (§ 312i Abs. 1 Satz 1 Nr. 4 BGB).
- Active acceptance (checkbox, not pre-ticked) before the binding declaration.
- A bare footer link (browsewrap) is regularly insufficient; "the confirmed booking counts as acceptance" (§ 305 Abs. 2 BGB) is not an incorporation mechanism.
- The AGB version used at contract conclusion must remain provable afterwards — archive the version and its availability.

Against Unternehmer, § 305 Abs. 2/3 BGB does not apply directly (§ 310 Abs. 1 BGB), but that is no licence to incorporate anything: the concrete agreement must still be proven, and surprise clauses remain excluded (§ 305c Abs. 1 BGB).

**Überraschungsklauseln (§ 305c Abs. 1 BGB):** a clause whose content is so unusual in context that the partner need not expect it never becomes part of the contract — even if the incorporation formalities were met. Check placement, heading, highlighting, contract type and legitimate expectation at the actual document. Economic burden alone does not make a clause surprising; hidden placement can.

## 3. Auslegung and Transparenzgebot

- Read each clause as part of its mechanism: definition, trigger, exception, calculation, consequence. Often only the interaction (e.g. Bestellannahme + Verfügbarkeitsvorbehalt + extension) shows the real burden.
- Interpret from the typical customer's perspective; where two readings survive, the customer-hostile reading governs the check, and genuine ambiguity is resolved against the Verwender (§ 305c Abs. 2 BGB). Do not manufacture a far-fetched reading just to sink the clause.
- **Transparenzgebot (§ 307 Abs. 1 Satz 2 BGB):** the clause must be clear and understandable; the economic disadvantages must be recognisable for an attentive typical partner of the relevant group. A merely improvable wording is not automatically unwirksam — but a material contradiction (e.g. conflicting term and cancellation rules) is intransparent, not "style".
- **References to other documents** (price lists, technical docs, usage rules): version, access and priority must be determinable. A static reference to a named annex is different from an authorisation to change its content unilaterally — the latter can be intransparent or too wide.
- Where a clause is already not incorporated (Step 2), treat content control as a subsidiary check — do not both deny incorporation and enforce the customer duty.

## 4. Unangemessene Benachteiligung (§ 307 BGB)

- § 307 Abs. 1 Satz 1 BGB: invalid if the clause disadvantages the partner contrary to Treu und Glauben. § 307 Abs. 2 Nr. 1 BGB: presumed if it conflicts with the essential statutory idea being deviated from; Nr. 2: presumed if it restricts essential rights or duties so far that the contract purpose is endangered.
- **Hauptleistungsbeschreibung (§ 307 Abs. 3 BGB):** core price/performance descriptions escape content control but not the transparency check. The label "price" or "main duty" decides nothing — ask whether the clause describes the core exchange or shifts/limits statutory duties.
- Justify claimed business interests concretely (capacity planning, prepayment risk, misuse prevention) against the exact burden; "market standard" is no substitute for content control, and milder means must be considered.

## 5. § 308 BGB — prohibitions with discretion (Ermessensspielräume)

Check the specific catalogue entry and its exceptions before judging:

| Nr. | Concern | Anchor for the review |
|---|---|---|
| 1 | Annahme- und Leistungsfristen | Unreasonably long or indefinite acceptance/performance periods reserved by the Verwender. |
| 1a | Zahlungsfrist | Payment period: in doubt, more than 30 days after counter-performance (or invoice) is unreasonably long. |
| 1b | Überprüfungs- und Abnahmefrist | Acceptance/review period: in doubt, more than 15 days is unreasonably long. |
| 2 | Nachfrist | Self-granted extension periods deviating from statute. |
| 3 | Rücktrittsvorbehalt | Withdrawal right without a factual, contractually stated ground; not for Dauerschuldverhältnisse. |
| 4 | Änderungsvorbehalt | Performance change/deviation only if acceptable for the other side considering the Verwender's interests. |
| 5 | Fingierte Erklärungen | Deemed declarations only with an appropriate period for an express declaration plus a special notice at the start of the period. |
| 6 | Fiktion des Zugangs | Deemed receipt of important declarations. |
| 7 | Abwicklung von Verträgen | Stornopauschale/usage compensation after withdrawal or termination: not unreasonably high. |
| 8 | Nichtverfügbarkeit der Leistung | Availability reservation only with immediate notice and immediate refund of counter-performance. |
| 9 | Abtretungsausschluss | Assignment bans limited: money claims and other rights protected unless a worthy interest outweighs. |

A Stornopauschale is checked by function (Schadensersatz, Vergütung or Vertragsstrafe), not by name; a "Bearbeitungsgebühr" label decides nothing.

## 6. § 309 BGB — prohibitions without discretion

Blacklist highlights for non-SaaS businesses (Verbraucher contracts; see § 310 for B2B scope):

- **Nr. 1** — short-term price increases for goods/services to be delivered within four months (exception for Dauerschuldverhältnisse does not exempt from § 307 BGB).
- **Nr. 2, 3, 4** — restricting the partner's Leistungsverweigerungsrecht/Rückbehaltungsrecht, banning Aufrechnung with undisputed or final claims, dropping the duty to mahnen or set a deadline.
- **Nr. 5** — pauschalierte Schadensersatzansprüche: unwirksam if the flat amount exceeds the typically expected damage *or* if the partner is not expressly allowed to prove that no or substantially less damage occurred. The counter-evidence clause belongs in the text.
- **Nr. 6** — Vertragsstrafe for non-acceptance, late acceptance, payment default or exit.
- **Nr. 7** — exclusion/limitation of Haftung for injury to life, body, health (negligent breach) or for gross negligence (incl. representatives/Erfüllungsgehilfen).
- **Nr. 8** — Mängelrechtsbeschränkungen for newly produced goods and Werkleistungen: total exclusion of Gewährleistung, restriction to Nacherfüllung without Minderung/Rücktritt, cutting the Verwender's Nacherfüllung cost duty, demanding full payment before Nacherfüllung, short notice periods for non-obvious defects, easing Verjährung below the statutory floor.
- **Nr. 9** — recurring supply/service contracts: binding terms longer than two years, tacit renewal (with narrow exception), notice periods longer than one month against the partner.
- **Nr. 10-15** — swapping the contracting partner, liability of the closing agent, Beweislastumkehr, stricter form requirements for notices, forced pre-litigation conciliation, disproportionate Abschlagszahlungen/Sicherheitsleistung in Werkverträgen.

## 7. § 310 BGB — scope, and the B2B relaxation

- **Against Unternehmer** (and public-law bodies), § 305 Abs. 2/3 BGB, § 308 Nr. 1, 2-9 BGB and § 309 BGB do not apply (§ 310 Abs. 1 BGB). But § 307 Abs. 1/2 BGB still applies — and can invalidate the very clauses the catalogue would have caught — with due regard to Handelsgebräuche. B2B is neither control-free nor equal to B2C.
- **§ 308 Nr. 1a and 1b BGB (Zahlungsfrist, Abnahmefrist) are outside that relaxation** and remain relevant in B2B; so does § 271a BGB for very long payment/acceptance periods (express agreement; no gross unfairness toward the creditor; the protection does not extend to debts a consumer owes).
- **Verbraucherverträge (§ 310 Abs. 3 BGB):** terms are presumed to have been supplied by the Unternehmer; once-only preformulated terms without influence are controlled too; the circumstances of conclusion count in the fairness assessment.
- Special regimes (Arbeitsverträge with labour-law adjustments, Tarifverträge/Betriebsvereinbarungen excluded — § 310 Abs. 4 BGB, VOB/B in construction) need their own standard; do not transfer wholesale.

## 8. Contract-type clause checklist matrix

| Clause family | Kauf (goods) | Werklieferung | Werkvertrag / Handwerk | Dienstleistung / Agentur |
|---|---|---|---|---|
| Geltungsbereich, Rangfolge, Versionierung | check inclusion § 305 Abs. 2 | same | same | same |
| Leistung / Leistungsumfang | product description, condition | specification + result | work result, Bau-/Handwerksleistung | scope, milestones, Mitwirkung |
| Preis, Zahlung, Verzug | Gesamtpreis, due date | same | Abschlagszahlungen (§ 632a BGB; Bauleistungen: § 650m BGB), Schlussrechnung | fee model, expenses |
| Lieferung / Abnahme | delivery period, Gefahrübergang | Abnahme with Kaufmängelrecht | Abnahme formalities | acceptance of work results |
| Eigentumsvorbehalt | simple/extended — match the trade | over produced goods | rare; check interim ownership | not applicable |
| Gewährleistung / Mängel | §§ 434 ff. BGB, 2-year floor for Verbraucher | §§ 434 ff. + Werkrecht | §§ 634 ff. BGB, Nacherfüllung | result conformity |
| Haftung | § 309 Nr. 7/8 interface | same | same, incl. Bauleistungen | same |
| Kündigung / Laufzeit | mostly one-shot | one-shot | § 648 BGB free termination of the besteller (Vergütung minus saved expenses) | notice patterns of § 621 BGB — verify against the concrete service |
| Schlussbestimmungen | Gerichtsstand B2B-only (§ 38 ZPO formalities) | same | same | same |

## 9. Clause-family checklist (review order)

1. **Material:** clause wording, version, location, incorporation path, contract conclusion, addressee group.
2. **AGB character:** preformulated, one-sidedly set, repeated use intended; no genuine Individualabrede.
3. **Einbeziehung:** notice, knowledge opportunity, agreement; digital provability; Battle of Forms.
4. **Auslegung:** objective recipient perspective, customer-hostile reading, § 305c Abs. 2 BGB.
5. **Control:** surprise (§ 305c Abs. 1), transparency (§ 307 Abs. 1 Satz 2), § 307 BGB, then the specific § 308/§ 309 entry with its exceptions; B2B scope via § 310 BGB.
6. **Rechtsfolge:** clause falls away, statutory law applies (§ 306 BGB), contract survives; no geltungserhaltende Reduktion.
7. **Consequences:** refund claims, Unterlassung/UKlaG risk, rollout correction, legacy versions, Abmahnrisiko.
8. **Rewrite:** safe version first, balanced or aggressive version only with a warning label; always state what the clause does, when it applies, and which rights the other side keeps.

## External sources

- [§ 305 BGB](https://www.gesetze-im-internet.de/bgb/__305.html) (Einbeziehung), [§ 305c BGB](https://www.gesetze-im-internet.de/bgb/__305c.html), [§ 306 BGB](https://www.gesetze-im-internet.de/bgb/__306.html), [§ 307 BGB](https://www.gesetze-im-internet.de/bgb/__307.html)
- [§ 308 BGB](https://www.gesetze-im-internet.de/bgb/__308.html), [§ 309 BGB](https://www.gesetze-im-internet.de/bgb/__309.html), [§ 310 BGB](https://www.gesetze-im-internet.de/bgb/__310.html), [§ 271a BGB](https://www.gesetze-im-internet.de/bgb/__271a.html)
- Check the version applicable at contract conclusion; transitional rules can differ.
