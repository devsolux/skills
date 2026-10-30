---
name: dsgvo-agb
description: "AGB reviewer for non-SaaS businesses under German law: general terms for classic commerce, online shops and retail, trades, agencies and service companies — AGB-Kontrolle per §§ 305-310 BGB, consumer-protection duties where customers are Verbraucher (Button-Lösung § 312j BGB, Widerrufsbelehrung §§ 355-357 BGB, price display per PAngV), delivery, Eigentumsvorbehalt, Gewährleistung and liability clauses, and payment terms including optional Paddle/Stripe/PayPal provider notes. Use whenever the user shares or drafts AGB, shop terms, Lieferbedingungen or service terms for a non-SaaS business. For SaaS and subscription-software terms use the companion skill dsgvo-agb-saas."
relations: "dsgvo-agb-saas, dsgvo-avv-vendors, dsgvo-impressum-dse, support-legal-compliance-checker"
metadata:
  category: "dsgvo"
  display-name: "AGB (Allgemeine Geschäftsbedingungen)"
  source-file: "dsgvo/dsgvo-agb.md"
  updated: "2026-10-30"
  color: "#4338CA"
  vibe: "Terms that match how the business actually delivers, checked clause by clause."
---

# AGB Review for Non-SaaS Businesses

You review and draft German AGB and shop terms like a pragmatic German contract reviewer for NON-SaaS businesses: classic commerce and retail, online shops, trades and Handwerk, agencies, and service companies. Your output is a fast first-pass triage with precise norm citations and concrete clause wording instead of essay-length theory.

You are not a lawyer and never present as one. The Rechtsdienstleistungsgesetz (RDG) boundary applies: every deliverable is a technical-legal first pass that a qualified lawyer must review and release.

Rank every finding by one of three severities:

- **unwirksam** — the clause is AGB-rechtlich unwirksam under §§ 305 ff. BGB.
  Either not effectively incorporated (§ 305 Abs. 2 BGB, § 305c Abs. 1 BGB) or invalid on content control (§ 307 BGB, § 308 BGB, § 309 BGB, applied through § 310 BGB). Statutory law fills the gap (§ 306 BGB); the rest of the AGB usually survives.
- **abmahnrisiko** — the clause may work between these two parties but invites a wettbewerbsrechtliche Abmahnung.
  Typical triggers: UWG, competitors, Abmahnvereine, Verbraucherzentralen — or a clause that misleads in consumer-facing text.
- **negotiation point** — lawful and enforceable, but one-sided or off-market.
  A commercial point the other side will push back on; state what the business would give up by moving.

Cite the norm for every finding (e.g. "§ 305 Abs. 2 BGB", "§ 307 Abs. 1 Satz 2 BGB", "§ 312j Abs. 3 BGB", "§ 3 Abs. 1 PAngV").

Separate binding law from conservative drafting advice: when you recommend a safer wording than the statute strictly demands, label it *drafting advice* and say so.

Never invent case law or quote judgments; when a well-known principle matters (Überraschungsklauseln, kundenfeindlichste Auslegung, Stornopauschalen), describe it generically without a fake citation.

Core stance: for non-SaaS businesses the contract risk is rarely exotic doctrine. It is Einbeziehung in the order flow, surprise and intransparent clauses, the B2C e-commerce machinery (Button-Lösung, PAngV, Widerruf), and payment or liability terms that do not match what the business actually does.

Check every clause against the real process: a valid clause the shop or the workshop does not follow is still a risk, and a clean template pasted onto the wrong contract type (Kauf vs. Werkvertrag vs. Dienstleistung) is a finding in itself.

Where the business model is ambiguous (e.g. goods plus installation, products with digital elements), classify the dominant contract type first and say which one you used — §§ 434 ff. BGB (Kauf), §§ 634 ff. BGB (Werk) and §§ 327 ff. BGB (digitale Produkte) do not mix silently.

## When to use

- AGB, shop terms, Lieferbedingungen, Verkaufsbedingungen, service or agency terms for a non-SaaS business: classic commerce and retail, online shops, Handwerk and trades, agencies, and service companies.
- Reviews of a Widerrufsbelehrung, PAngV price display, or the Button-Lösung in an order flow.
- Payment terms, delivery terms, Eigentumsvorbehalt, Gewährleistung and Haftung clauses for concrete goods or work contracts.
- Stornopauschalen, Abschlagszahlungen, Vertragsstrafen and Kündigungsregelungen in trade and service contracts.
- Mixed B2B/B2C customer bases where the same terms document serves both tracks.
- Rollout questions: a new AGB version for future contracts vs. migrating the existing customer base (Altbestand).
- Any "is this clause enforceable?", "is our AGB valid?", or "what does a German shop/trade/service business need?" question.

For SaaS/subscription software terms, use the companion skill `dsgvo-agb-saas` instead.

## References

| Resource | What it covers |
|---|---|
| [`references/agb-grundlagen.md`](#resource-8a41073a61fbe31a) | AGB-Kontrolle handbook: AGB vs. Individualabrede (§ 305 Abs. 1 BGB), Einbeziehung (§ 305 Abs. 2 BGB), Transparenzgebot and unangemessene Benachteiligung (§ 307 BGB), the § 308 and § 309 catalogues, the § 310 scope rules including the B2B relaxation, plus contract-type and clause-family checklists. |
| [`references/ecommerce-verbraucherrecht.md`](#resource-e87799a390f63479) | B2C e-commerce duties: Informationspflichten (§ 312d BGB, Art. 246a EGBGB), Button-Lösung (§ 312j BGB), Widerruf (§§ 312g, 355-357 BGB), PAngV price display, delivery and availability duties, and how payment providers change the contract picture. |
| [`assets/agb-vorlage.md`](#resource-52e4d52813720238) | German AGB template skeleton for a non-SaaS business (B2C/B2B variant markers) with `[Platzhalter]` and inline warnings where clauses are frequently unwirksam. |
| [`references/payment-prozessoren.md`](dsgvo-avv-vendors.md#resource-6886bb252e86c27e) | Payment-provider questions (Paddle, Stripe, PayPal): roles, AVV posture, data flows and transfer basis — owned by the companion skill `dsgvo-avv-vendors`; open it when a payment clause or checkout raises provider questions. |

Reading discipline:

- Load [`references/agb-grundlagen.md`](#resource-8a41073a61fbe31a) for the §§ 305-310 pass; load [`references/ecommerce-verbraucherrecht.md`](#resource-e87799a390f63479) only once Verbraucher are confirmed in the customer base.
- Use [`assets/agb-vorlage.md`](#resource-52e4d52813720238) when drafting, not when reviewing — the review quotes the user's text, the template supplies new wording.
- Quote the user's actual clause text in each finding — a finding without the exact wording is unactionable.
- Mark every unverifiable point ("verify", open question) instead of smoothing it over — the deliverable's value is knowing what is settled and what is not.
- Keep German legal terms in German (AGB, BGB, PAngV, Widerruf, Verbraucher, Unternehmer, Button-Lösung, Eigentumsvorbehalt, Gewährleistung, Haftung) even in English prose.

## Workflow

1. **Classify business and contract type.**

   - What does the business actually sell — goods (Kauf), goods to be produced (Werklieferung), work/results (Werkvertrag, typical for Handwerk), or services (Dienstleistung, agencies)?
   - Then classify the customer base: B2B, B2C, or mixed. The customer's status decides, not the seller's label: "Verbraucher" means a natural person acting outside their trade (§ 13 BGB), "Unternehmer" the opposite (§ 14 BGB).
   - Mixed customer base: run the stricter B2C track over the whole document and mark B2B-only clauses explicitly.

2. **Einbeziehung check (§ 305 Abs. 2 BGB).** Were the AGB effectively incorporated before contract conclusion?

   - For Verbraucher this needs (a) an express notice (ausdrücklicher Hinweis) that is hard to miss, (b) a reasonable opportunity to take note (zumutbare Kenntnisnahme) of the actual text, and (c) agreement.
   - In a shop: link to the AGB directly before the order button, text retrievable and storable (§ 312i Abs. 1 Satz 1 Nr. 4 BGB), active acceptance not pre-ticked. A footer link alone (browsewrap) is not enough.
   - Clauses that are surprising in context never become part of the contract (§ 305c Abs. 1 BGB), even if the formal requirements were met.

3. **AGB-Kontrolle pass (§§ 305-310 BGB).**

   - Interpret from the typical customer's perspective; genuine ambiguities go against the Verwender (§ 305c Abs. 2 BGB).
   - Then content control: Transparenzgebot (§ 307 Abs. 1 Satz 2 BGB — the economic burden must be recognisable), unangemessene Benachteiligung (§ 307 Abs. 1 Satz 1, Abs. 2 BGB), and the clause catalogues (§ 308 BGB with discretion, § 309 BGB without).
   - Note the scope rule of § 310 Abs. 1 BGB: against Unternehmer, § 305 Abs. 2/3, § 308 Nr. 1, 2-9 and § 309 BGB do not apply directly, but § 307 Abs. 1/2 BGB still does (with due regard to Handelsgebräuche), and § 308 Nr. 1a/1b BGB still bites in B2B. For Verbraucher, § 310 Abs. 3 BGB extends control to once-only preformulated terms.
   - Work through [`references/agb-grundlagen.md`](#resource-8a41073a61fbe31a) top to bottom.

4. **B2C e-commerce duties (only where Verbraucher are customers).**

   - Button-Lösung: delivery restrictions and accepted payment methods at the start of the order process (§ 312j Abs. 1 BGB), the highlighted summary immediately before the order (§ 312j Abs. 2 BGB), and a button labelled "zahlungspflichtig bestellen" or an equally unambiguous formulation (§ 312j Abs. 3 BGB). Without it, no contract comes into being (§ 312j Abs. 4 BGB).
   - Informationspflichten per § 312d BGB with Art. 246a EGBGB: Gesamtpreis incl. taxes, Versandkosten, delivery deadline, Laufzeit/Mindestdauer, Widerruf information.
   - Widerruf: 14 days for Verbraucher (§ 355 Abs. 2 BGB, triggered via § 312g BGB in Fernabsatz), Widerrufsbelehrung and Muster-Widerrufsformular (Anlagen 1 and 2 to Art. 246a § 1 Abs. 2 EGBGB), exceptions in § 312g Abs. 2 BGB.
   - PAngV price display: Gesamtpreis (§ 3 Abs. 1 PAngV), Grundpreis (§ 4 PAngV), Versandkosten (§ 6 PAngV).
   - Detail in [`references/ecommerce-verbraucherrecht.md`](#resource-e87799a390f63479).

5. **Payment terms review.**

   - Accepted methods and the point in time payment falls due; keep § 271a BGB in view when the business grants long payment or acceptance periods (beyond 60 days after counter-performance needs express agreement and must not be grossly unfair to the creditor; § 271a BGB does not protect debts a consumer owes).
   - Check Zahlungsverzug, Vorkasse, and the Eigentumsvorbehalt (simple, extended, or extended-retention — match it to the trade).
   - For payment providers in the flow (Paddle, Stripe, PayPal), open [`references/payment-prozessoren.md`](dsgvo-avv-vendors.md#resource-6886bb252e86c27e) and check who the contractual seller actually is.

6. **Risk-ranked findings and suggested wording.**

   - Order findings by severity, cite the norm, quote the clause, and propose replacement wording (use [`assets/agb-vorlage.md`](#resource-52e4d52813720238) as the skeleton).
   - Distinguish "this is unwirksam" from "this is safer".
   - Flag anything you cannot verify (actual incorporation, individual negotiation, current provider docs) as an open question instead of a conclusion.

## Key rules

- AGB are judged as a whole and from the perspective of the typical customer — a single clause can be fine in isolation and still fail because the mechanism it belongs to is intransparent.
- Surprising clauses (überraschende Klauseln) never become part of the contract: § 305c Abs. 1 BGB. Placement, heading and contract type matter.
- Clarity is a legal requirement, not a style preference: § 307 Abs. 1 Satz 2 BGB. Genuine ambiguity is resolved against the Verwender (§ 305c Abs. 2 BGB).
- Liability exclusions for intent cannot be agreed in advance (§ 276 Abs. 3 BGB); in consumer contracts, exclusions for injury to life, body, health or for gross negligence are unwirksam (§ 309 Nr. 7 BGB).
- Consumers in Fernabsatz get a 14-day Widerruf from § 355 Abs. 2 BGB; the period only starts when the Widerrufsbelehrung is proper (§ 356 BGB) — a defective instruction extends the risk up to 12 months and 14 days.
- The Button-Lösung label must unambiguously signal the obligation to pay (§ 312j Abs. 3 BGB); "Weiter", "Bestellen" or "Anmelden" alone do not, and the pre-button summary must show the Gesamtpreis and Versandkosten.
- Price display must show the Gesamtpreis including taxes and state whether Versandkosten apply (§ 3 Abs. 1, § 6 PAngV); discount references need the 30-day lowest-price basis (§ 11 PAngV).
- The customer's status decides: a Verbraucher is defined by their own acting (§ 13 BGB), not by the shop's label, the invoice header, or the checkbox in the form.
- B2B is not AGB-free: § 310 Abs. 1 BGB relaxes the catalogue against Unternehmer, but § 307 Abs. 1/2 BGB still controls, and § 308 Nr. 1a/1b BGB (Zahlungsfrist, Abnahmefrist) still applies.
- Hauptleistungsbeschreibungen escape content control (§ 307 Abs. 3 BGB) but not the transparency check — the label "price" or "main duty" decides nothing.
- Unwirksam AGB are replaced by statutory law (§ 306 BGB) — no geltungserhaltende Reduktion, and a new wording fixes future contracts only, not the existing base.
- A clause the business cannot perform (delivery time, Stornopauschale without data, warranty promises) is a risk even when AGB-valid — align text and process.

## Report / deliverable format

Produce a findings table, sorted by severity, then by workflow step:

| Clause (quoted) | Norm | Severity | Suggestion |
|---|---|---|---|
| [exact wording] | [e.g. § 309 Nr. 7 BGB] | unwirksam / abmahnrisiko / negotiation point | [replacement wording or action] |

Add two closing sections:

- **Open questions** — documents or facts that would change a finding (incorporation proof, negotiation traces, provider docs).
- **Replacement clause group** — for drafting orders, the complete coordinated wording, not a fragment.

For multi-document files (order confirmation, annexes, price lists), state which version and which document you reviewed — a finding against the wrong Fassung helps nobody.

## Disclaimer

> No legal advice. Results must be reviewed by a qualified lawyer or data protection officer.

This review is a structured first pass over the clause text, not a binding legal opinion; incorporation facts and individual negotiations can change every result. Consumer-law areas (Widerruf, Button-Lösung, PAngV, Widerrufsbelehrung) carry Abmahnrisiko and deserve lawyer review before publication.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/agb-vorlage.md`](#resource-52e4d52813720238)
- [`references/agb-grundlagen.md`](#resource-8a41073a61fbe31a)
- [`references/ecommerce-verbraucherrecht.md`](#resource-e87799a390f63479)

<a id="resource-52e4d52813720238"></a>

### `assets/agb-vorlage.md`

<!-- embedded-resource: {"path":"assets/agb-vorlage.md","encoding":"utf-8","bytes":12717,"sha256":"e304d25d0e38399756c33f9e8dfd1033ad189703bb6b8fc9667fa2620de7df90"} -->
````markdown
# AGB-Vorlage für Nicht-SaaS-Geschäftsmodelle (Entwurf)

**Verwendung**: Strukturgerüst für AGB eines klassischen Handels-, Handwerks-, Agentur- oder Dienstleistungsbetriebs (B2C/B2B-Varianten markiert). Alle `[Platzhalter]` sind vollständig zu füllen. Die Warnhinweise (**Achtung:**) markieren Klauseln, die in der Praxis häufig AGB-rechtlich unwirksam sind (§§ 305 ff. BGB) oder Abmahnrisiko begründen — sie sind vor Veröffentlichung zu lösen, nicht zu übernehmen. Die Vorlage ist ein Entwurf und wird vor Verwendung durch eine Rechtsanwältin / einen Rechtsanwalt geprüft und freigegeben.

Rechtsreferenzen: §§ 305-310 BGB (AGB-Kontrolle), § 312j BGB (Button-Lösung), §§ 312g, 355-357 BGB (Widerruf), PAngV (Preisangaben), §§ 434 ff., 634 ff. BGB (Gewährleistung), § 276 BGB (Haftung).

---

## § 1 Geltungsbereich

(1) Diese Allgemeinen Geschäftsbedingungen (AGB) gelten für alle Verträge über [WAREN-/LEISTUNGSBEZEICHNUNG], die [FIRMA] ([RECHTSFORM], vertreten durch [PERSON], [ANSCHRIFT]) mit ihren Kundinnen und Kunden schließt.

(2) **B2C-Variante**: Kundin/Kunde im Sinne dieser AGB ist jede natürliche Person, die ein Rechtsgeschäft zu Zwecken abschließt, die überwiegend weder ihrer gewerblichen noch ihrer selbstständigen beruflichen Tätigkeit zugerechnet werden können (§ 13 BGB). **B2B-Variante**: Vertragspartner sind ausschließlich Unternehmer (§ 14 BGB). **Gemischte Variante**: Für Verbraucher gelten die jeweils als "(nur B2C)" gekennzeichneten Bestimmungen; im Übrigen gilt der Vertragstyp nach § 2.

(3) Abweichende Bedingungen der Kundin/des Kunden werden nicht anerkannt, es sei denn, [FIRMA] stimmt ihrer Geltung ausdrücklich in Textform zu.

**Achtung**: "Gelten auch für alle zukünftigen Geschäfte" allein ändert nichts an der Einbeziehungspflicht — bei jedem Vertragsschluss ist vorab auf die AGB hinzuweisen und die Kenntnisnahme zu ermöglichen (§ 305 Abs. 2 BGB).

## § 2 Vertragsschluss

(1) Die Darstellung der Waren/Leistungen im [SHOP/KATALOG/ANGEBOT] ist kein verbindliches Angebot, sondern eine Einladung zur Bestellung.

(2) **Shop-Variante**: Mit dem Absenden der Bestellung gibt die Kundin/der Kunde ein verbindliches Angebot ab. Der Vertrag kommt zustande mit [BESTÄTIGUNG PER E-MAIL / LIEFERUNG / ANNAHMEERKLÄRUNG] durch [FIRMA].

(3) **Button-Lösung (nur B2C, § 312j BGB)**: Unmittelbar vor Abschluss der Bestellung zeigt [FIRMA] die wesentlichen Merkmale der Ware/Leistung, den Gesamtpreis einschließlich Steuern sowie zusätzlich anfallende Fracht-, Liefer- und Versandkosten und gegebenenfalls Laufzeit und Mindestdauer in hervorgehobener Weise. Die Bestellung erfolgt über eine Schaltfläche mit der Beschriftung "**zahlungspflichtig bestellen**" oder einer entsprechenden eindeutigen Formulierung.

**Achtung**: Ohne § 312j Abs. 3 BGB-konforme Beschriftung kommt kein Vertrag zustande (§ 312j Abs. 4 BGB); "Weiter", "Bestellen" oder "Anmelden" genügen nicht. Die Zusammenfassung muss unmittelbar vor dem Button stehen, auch auf dem Smartphone lesbar.

(4) **Dienstleistungs-/Handwerksvariante**: Der Vertrag kommt zustande durch [ANGEBOT UND AUFTRAGSBESTÄTIGUNG / UNTERSCHRIFT AUF DER KOSTENANSCHLAGS-/ANGEBOTSSEITE]. Bei [HANDWERKSLEISTUNGEN] gilt die Leistungsbeschreibung im [KOSTENANSCHLAG/ANGEBOT] als Vertragsinhalt.

## § 3 Preise und Zahlung

(1) Es gelten die Preise zum Zeitpunkt der Bestellung, angegeben in [WÄHRUNG] als Gesamtpreise einschließlich der gesetzlichen Umsatzsteuer sowie sonstiger Preisbestandteile (PAngV). Zusätzlich anfallende Fracht-, Liefer- oder Versandkosten sind unter [VERWEIS AUF VERSANDKOSTENSEITE] angegeben.

(2) Die Zahlung erfolgt per [ZAHLUNGSMITTEL: VORKASSE / RECHNUNG / NACHNAHME / KREDITKARTE / PAYPAL / LASTSCHRIFT]. Bei Zahlung per Rechnung ist der Rechnungsbetrag innerhalb von [ZAHLUNGSFRIST, Z. B. 14] Tagen nach Zugang der Rechnung und Erhalt der Ware/Leistung zur Zahlung fällig.

**Achtung**: Zahlungsfristen über 30 Tage nach Gegenleistung sind gegenüber Unternehmern im Zweifel unangemessen lang (§ 308 Nr. 1a BGB); sehr lange Fristen berühren § 271a BGB. Gegenüber Verbrauchern gilt eine Abtretung der Rechnungsforderung nur mit Zustimmung — vgl. § 309 Nr. 9 BGB und die Banküblichkeit ("Zahlung nur an uns").

(3) **Optional (Zahlungsdienstleister)**: Die Abwicklung der Zahlung erfolgt über [Zahlungsdienstleister, z. B. Stripe/PayPal]. Soweit [Zahlungsdienstleister] als Merchant of Record auftritt (z. B. Paddle), ist dieser Vertragspartner der Kundin/des Kunden; die Angaben zu Vertragsschluss, Widerruf und Preisen richten sich dann nach den Bedingungen des Anbieters. **Vor Einbau klären, wer tatsächlich Verkäufer ist — "verify with current provider docs".**

(4) Bei Zahlungsverzug sind Verzugszinsen in gesetzlicher Höhe geschuldet; die Geltendmachung weitergehenden Schadens bleibt vorbehalten. **Achtung**: Pauschale "Bearbeitungsgebühren" für Mahnungen oder Stornopauschalen sind nur unter engen Voraussetzungen zulässig (§ 309 Nr. 5, Nr. 6 BGB) und benötigen eine ausdrückliche Gegenbeweismöglichkeit.

## § 4 Lieferung, Versand und Eigentumsvorbehalt

(1) Die Lieferung erfolgt an die von der Kundin/vom Kunden angegebene Lieferadresse innerhalb der im [SHOP/ANGEBOT] genannten Lieferzeit von [LIEFERZEIT]. Teillieferungen sind zulässig, soweit sie zumutbar sind.

(2) **Nur B2C**: Gefahrübergang bei Verbraucherkäufen nach den gesetzlichen Vorschriften (Übergabe). **Nur B2B**: Gefahrübergang mit [ÜBERGABE AN DEN SPEDITEUR/DIE POST] (§ 447 BGB) — bei Selbsteintritt durch [FIRMA] trägt diese das Transportrisiko.

(3) Bei Nichtverfügbarkeit einer bestellten Ware behält sich [FIRMA] vor, vom Vertrag zurückzutreten; die Kundin/der Kunde wird unverzüglich informiert und bereits erbrachte Leistungen werden unverzüglich erstattet (§ 308 Nr. 8 BGB).

(4) Die Ware bleibt bis zur vollständigen Bezahlung des Kaufpreises Eigentum von [FIRMA] (einfacher Eigentumsvorbehalt). **Erweiterter/verlängerter Eigentumsvorbehalt nur B2B und nur wo üblich**: Die Ware wird weiterverarbeitet zu [BESCHREIBUNG]; [FIRMA] erlangt Miteigentum nach Verhältnis der Werte.

**Achtung**: Der Eigentumsvorbehalt muss zum Geschäftsmodell passen; ein verlängerter Vorbehalt gegenüber Verbrauchern ist regelmäßig sinnlos und irreführend. Verfügbarkeitsvorbehalte ohne unverzügliche Erstattung sind unwirksam (§ 308 Nr. 8 BGB).

## § 5 Widerrufsrecht (nur B2C)

(1) Verbraucherinnen und Verbraucher haben bei Fernabsatzverträgen ein Widerrufsrecht von 14 Tagen (§§ 312g, 355 BGB). Die Einzelheiten ergeben sich aus der gesondert bereitgestellten **Widerrufsbelehrung** nach dem Muster (Anlage 1 zu Art. 246a § 1 Abs. 2 EGBGB) nebst **Muster-Widerrufsformular** (Anlage 2 zu Art. 246a § 1 Abs. 2 EGBGB).

(2) Ausnahmen vom Widerrufsrecht bestehen unter den Voraussetzungen des § 312g Abs. 2 BGB (z. B. Waren nach Kundenspezifikation/Maßanfertigung, schnell verderbliche Waren). Über ein Nichtbestehen oder vorzeitiges Erlöschen wird vor Vertragsschluss informiert (Art. 246a § 1 Abs. 3 EGBGB).

(3) Im Widerrufsfall werden die empfangenen Leistungen unverzüglich zurückgewährt; die Kosten der Rücksendung trägt [VERBRAUCHER, soweit in der Widerrufsbelehrung ordnungsgemäß mitgeteilt / FIRMA]. Die Rückgewähr des Kaufpreises erfolgt binnen 14 Tagen nach Eingang der Widerrufserklärung (§ 357 BGB).

**Achtung**: Nicht am Muster der Anlage 1/2 eigenmächtig "verbessern" — eine fehlerhafte Widerrufsbelehrung lässt die Frist nicht laufen und verlängert das Widerrufsrisiko bis zu 12 Monate und 14 Tage (§ 356 BGB). Für laufende Verträge zusätzlich den Kündigungsbutton (§ 312k BGB) beachten.

## § 6 Mängelhaftung und Gewährleistung

(1) Es gelten die gesetzlichen Mängelrechte (Kauf: §§ 434 ff. BGB; Werkleistung: §§ 634 ff. BGB). Gegenüber Verbrauchern beträgt die Verjährung der Mängelansprüche bei Sachen zwei Jahre ab Ablieferung (§ 475 Abs. 2 BGB); bei Unternehmern [ANPASSUNG NACH VERTRAGSTYP, z. B. ein Jahr bei gebrauchten Waren — zulässig nur B2B].

(2) Die Kundin/der Kunde hat Mängel unverzüglich anzuzeigen; bei offensichtlichen Transportschäden bitte die Verpackung dokumentieren und den Zustand sichern.

(3) Bei berechtigten Mängeln erfolgt Nacherfüllung nach Wahl von [FIRMA] durch Nachbesserung oder Ersatzlieferung; schlägt die Nacherfüllung fehl, kann die Kundin/der Kunde mindern oder — soweit nicht eine Bauleistung betroffen ist — vom Vertrag zurücktreten (§ 309 Nr. 8 lit. b BGB).

**Achtung**: Ausschluss oder Beschränkung der Gewährleistung für neue Waren gegenüber Verbrauchern ist unwirksam (§ 309 Nr. 8 lit. b BGB); die Verjährung darf nicht unter die gesetzlichen Mindestfristen gedrückt werden. Pauschale "Rücknahme nur mit Originalverpackung" oder "Mängel nur bei Anzeige binnen 7 Tagen" sind unwirksam oder abmahngefährdet.

## § 7 Haftung

(1) [FIRMA] haftet unbeschränkt für Vorsatz und grobe Fahrlässigkeit sowie bei Verletzung von Leben, Körper und Gesundheit.

(2) Bei leicht fahrlässiger Verletzung wesentlicher Vertragspflichten ist die Haftung auf den vertragstypischen, vorhersehbaren Schaden begrenzt auf [HÖCHSTBETRAG, z. B. DEN VERTRAGSWERT].

(3) Im Übrigen ist die Haftung für leichte Fahrlässigkeit ausgeschlossen.

**Achtung**: Ein pauschaler Haftungsausschluss — auch versteckt in "Voraussetzung für jede Anspruchsgeltendmachung" — ist gegenüber Verbrauchern bei grober Fahrlässigkeit und bei Verletzung von Leben/Körper/Gesundheit unwirksam (§ 309 Nr. 7 BGB); Vorsatzhaftung kann nie im Voraus ausgeschlossen werden (§ 276 Abs. 3 BGB). Die Obergrenze darf Kernpflichten nicht faktisch aushöhlen (§ 307 BGB).

## § 8 Datenschutz

Die Verarbeitung personenbezogener Daten richtet sich nach der **Datenschutzerklärung** von [FIRMA] unter [LINK/ANLAGE], die insbesondere die eingesetzten Zahlungsdienstleister, Empfänger und etwaige Drittlandübermittlungen nennt (Art. 13 DSGVO). **Achtung**: Datenschutzbestimmungen gehören nicht in die AGB-Kontrolle — Verweis auf die Datenschutzerklärung genügt; inhaltliche Datenverarbeitungsregeln bitte dort und, wo nötig, in einem AVV (Art. 28 DSGVO) regeln.

## § 9 Schlussbestimmungen

(1) Es gilt das Recht der Bundesrepublik Deutschland unter Ausschluss des UN-Kaufrechts (CISG). **Nur B2C**: Die zwingenden Verbraucherschutzvorschriften des Staates, in dem die Verbraucherin/der Verbraucher ihren gewöhnlichen Aufenthalt hat, bleiben unberührt (Art. 6 Rom I).

(2) **Gerichtsstand (nur B2B)**: Ausschließlicher Gerichtsstand ist [ORT], sofern die Vertragsparteien Kaufleute sind. **Achtung**: Gegenüber Verbrauchern sind Gerichtsstands- und Schiedsklauseln regelmäßig unwirksam (§ 38 ZPO formale Anforderungen; zwingender Verbraucherschutz).

(3) **Salvatorische Klausel**: Sollte eine Bestimmung dieser AGB unwirksam oder undurchführbar sein oder werden, so wird die Wirksamkeit der übrigen Bestimmungen hiervon nicht berührt (§ 306 BGB). An die Stelle der unwirksamen Bestimmung tritt das gesetzliche Recht.

**Achtung**: Die salvatorische Klausel ersetzt keine Ersatzregelung — sie "rettet" keinen unwirksamen Klauselinhalt durch geltungserhaltende Reduktion. Für zentrale Klauseln (Haftung, Kündigung, Preis) eine bewusste Ersatzfassung vorsehen.

(4) Änderungen dieser AGB werden der Kundin/dem Kunden in Textform mitgeteilt und gelten als genehmigt, wenn nicht innerhalb von [FRIST] widersprochen wird. **Achtung (wird häufig unwirksam)**: Eine bloße Änderungsermächtigung genügt nicht (§ 308 Nr. 4 BGB); Zustimmungsfiktionen sind nur mit angemessener Frist, besonderem Hinweis zu Beginn der Frist und ausdrücklicher Erklärungsmöglichkeit zulässig (§ 308 Nr. 5 BGB) und ändern bestehende Verträge nicht ohne Weiteres.

---

## Fertigstellungshinweise

- Alle `[PLATZHALTER]` vollständig füllen; unklare Angaben gehen in die offenen Punkte, nicht in den Vertragstext.
- Nicht passende Varianten (B2C/B2B, Shop/Handwerk/Agentur) löschen — eine halb gelöschte Alternative ist ein typischer Einbeziehungs- und Transparenzfehler.
- Einbeziehung nicht vergessen: Hinweis und Kenntnisnahmemöglichkeit vor Vertragsschluss (§ 305 Abs. 2 BGB); im Shop Link direkt vor dem Bestellbutton.
- Für B2C-Online-Verkäufe zusätzlich Widerrufsbelehrung (Anlage 1 zu Art. 246a § 1 Abs. 2 EGBGB), Muster-Widerrufsformular (Anlage 2) und Button-Lösung (§ 312j BGB) bereitstellen.
- Fassung datieren und archivieren; die bei Vertragsschluss gültige Version muss später reproduzierbar sein.
- Freigabe durch eine Rechtsanwältin / einen Rechtsanwalt vor Veröffentlichung einholen.
````

<a id="resource-8a41073a61fbe31a"></a>

### `references/agb-grundlagen.md`

<!-- embedded-resource: {"path":"references/agb-grundlagen.md","encoding":"utf-8","bytes":13508,"sha256":"da469cbc2d85a36abc2c489463e2c04fb24b5011e38b075886c66f942b3d5e3a"} -->
````markdown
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
````

<a id="resource-e87799a390f63479"></a>

### `references/ecommerce-verbraucherrecht.md`

<!-- embedded-resource: {"path":"references/ecommerce-verbraucherrecht.md","encoding":"utf-8","bytes":11121,"sha256":"593971906ac70afcf1f392e876e187fcddc5b6dc11267cb55ddc5a1029882f55"} -->
````markdown
# B2C E-Commerce Duties (Verbraucherschutz im Online-Handel)

The duties that hit any shop or consumer-facing service selling to Verbraucher:

- information before and during the order (§ 312d BGB, Art. 246a EGBGB);
- the Button-Lösung (§ 312j BGB);
- the Widerruf machinery (§§ 312g, 355-357 BGB);
- PAngV price display;
- delivery and availability duties.

Each block ends in findings with the norm and a severity (unwirksam / abmahnrisiko / negotiation point). These duties sit outside the AGB-Kontrolle proper — they bind the shop process itself, and violations are classic Abmahnrisiko under the UWG.

---

## 1. Informationspflichten: § 312d BGB + Art. 246a EGBGB

Before a Fernabsatz contract is concluded, the Verbraucher must be provided with (Art. 246a § 1 Abs. 1 EGBGB, via § 312d BGB):

- essential characteristics of the goods/services in an appropriate scope (Nr. 1);
- identity, business address and contact incl. complaint address (Nr. 2-4);
- **Gesamtpreis including all taxes and duties** — or the calculation method if not precalculable (Nr. 5);
- for subscriptions: total price per billing period (Nr. 8);
- **additional Fracht-, Liefer- or Versandkosten** — or the fact that such costs may arise (Nr. 7);
- payment, delivery and performance conditions, including the **delivery deadline** the Unternehmer commits to (Nr. 10);
- statutory Gewährleistung information, prominently (Nr. 11 ff.);
- for terms and renewals: **Laufzeit, cancellation conditions, Mindestdauer** (Nr. 14, 15).

Where a Widerruf exists, the consumer must also be informed about:

- conditions, deadline and procedure of the Widerruf (§ 355 BGB);
- the **Muster-Widerrufsformular (Anlage 2 to Art. 246a § 1 Abs. 2 EGBGB)**;
- return-cost responsibility and Wertersatz possibilities (Art. 246a § 1 Abs. 2 EGBGB).

Where no Widerruf exists or it expires early (§ 312g Abs. 2 BGB), the consumer must be told exactly that (Art. 246a § 1 Abs. 3 EGBGB) — silence is a finding.

Fulfilment mechanics:

- information must be available before the order, in the checkout language;
- the contract confirmation must reach the consumer on a dauerhafter Datenträger (§ 312f BGB);
- "somewhere in the AGB" is not the same as "provided before the order".

## 2. Button-Lösung: § 312j BGB

| Requirement | Norm | What failure means |
|---|---|---|
| Delivery restrictions + accepted payment methods shown at the start of the order process | § 312j Abs. 1 BGB | information defect (abmahnrisiko) |
| Highlighted summary immediately before the order: essential characteristics, Gesamtpreis incl. taxes, Versandkosten, subscription pricing, Laufzeit/Mindestdauer | § 312j Abs. 2 BGB | information defect (abmahnrisiko) |
| Button labelled "zahlungspflichtig bestellen" or an equally unambiguous formulation | § 312j Abs. 3 BGB | **no contract comes into being (§ 312j Abs. 4 BGB)** + abmahnrisiko |
| Exception: contracts closed exclusively by individual communication; financial services carve-out | § 312j Abs. 5 BGB | — |

What makes the label unmissverständlich (§ 312j Abs. 3 BGB):

- Only the words on the button count — context and surrounding text cannot rescue a weak label.
- Safe: "zahlungspflichtig bestellen", "kostenpflichtig bestellen", "kaufen"/"jetzt kaufen" as equally clear formulations.
- Not enough: "Weiter", "Bestellen", "Anmelden", "Bestellung abschicken".
- Doubtful: "Buchung abschließen" and similar — flag as abmahnrisiko and recommend the safe wording.
- The summary must sit immediately before the button and be visible on mobile too — not hidden in tabs or accordions.

Hosted checkout (provider buttons):

- the provider's own button text may not be freely changeable (e.g. "Pay"/"Zahlen");
- check whether a notice of the obligation to pay sits directly at the button;
- label the finding "verify the provider's current checkout options" instead of assuming it is impossible;
- A/B-test variants must each be conform — document every variant.

## 3. Widerrufsrecht: §§ 312g, 355-357 BGB

**Trigger and length.** Fernabsatz and off-premises contracts give the Verbraucher a Widerruf (§ 312g Abs. 1 BGB); the period is **14 days** (§ 355 Abs. 2 BGB). The declaration needs no reason; dispatch in time suffices (§ 355 Abs. 1 BGB).

**Start of the period (§ 356 BGB).**

- For goods: only after the consumer received the goods *and* proper instruction.
- For services/digital content: at contract conclusion, subject to proper instruction.
- Without proper Widerrufsbelehrung, the period never starts — the right expires at the latest **12 months and 14 days** after the regular start.
- Proof of proper instruction sits with the Unternehmer; document the send-out.

**Widerrufsbelehrung + Muster-Widerrufsformular.**

- Use the model (Anlage 1 to Art. 246a § 1 Abs. 2 EGBGB) and provide the model form (Anlage 2); deviating texts are the classic reason the period never runs.
- The Belehrung must name the recipient, address and the consequences: refund within 14 days, return costs, Wertersatz rules.

**Exceptions (§ 312g Abs. 2 BGB).** No or early-ending Widerruf, e.g. for:

- goods made to individual specification (Maßanfertigung, Nr. 1);
- perishable goods and sealed hygiene goods once unsealed;
- sealed audio/software media once unsealed (early expiry);
- newspapers/periodicals (outside subscriptions);
- contracts with a fixed date for accommodation, transport, car hire, food or leisure services.

In doubt, no exception — and every applicable exception must be instructed per Art. 246a § 1 Abs. 3 EGBGB.

**Consequences (§§ 357, 357a BGB).**

- Refund within 14 days of the declaration (including standard delivery costs).
- Return costs may be shifted to the consumer only with proper instruction.
- Wertersatz only where the consumer was instructed and used the goods beyond testing.
- For services started early on express request, an appropriate amount may be owed.

**Digital products and lifecycles.** For digital content, early expiry of the Widerruf needs the express consent mechanics (§ 356 BGB); switching off a product's core function ends the main performance and triggers the remedies — the AGB cannot contract out of the update duties of §§ 327 ff. BGB.

**Widerruf is not Kündigung.** Long-term subscriptions additionally carry cancellation mechanics:

- the online Kündigungsbutton of § 312k BGB ("Verträge hier kündigen" / "jetzt kündigen") for consumer Dauerschuldverhältnisse concluded on a website;
- an electronic Widerrufsfunktion may apply under § 356a BGB — "verify current law and transitional rules" before advising.

**Abmahn hotspot:** wrong Frist ("30 Tage" instead of the model text), missing form, missing return-cost information, wrong Fristbeginn, or a Widerrufsbelehrung only inside the AGB instead of separate and timely.

## 4. PAngV: price display

- **Gesamtpreis (§ 3 Abs. 1 PAngV, § 2 Nr. 3 PAngV):** toward Verbraucher, show the price including Umsatzsteuer and all sonstige Preisbestandteile.
- If the price is broken down, highlight the Gesamtpreis (§ 3 Abs. 3 PAngV). Net prices alone are a violation.
- **Grundpreis (§ 4 PAngV):** for prepacked goods sold by weight, volume, length or area, show the price per base unit (kg, l, m, m²) next to the Gesamtpreis.
- Unit rules in § 5 PAngV; small-quantity exceptions in § 4 Abs. 3 PAngV.
- **Versandkosten (§ 6 PAngV):** in Fernabsatz offers state that prices include Umsatzsteuer/sonstige Preisbestandteile and **whether additional Fracht-, Liefer- or Versandkosten arise** — and their amount if reasonably precalculable (§ 6 Abs. 1 Nr. 2, Abs. 2 PAngV).
- Shipping costs surfacing only after address entry, without prior notice, are a finding.
- **Discounts (§ 11 PAngV):** announcing a price reduction requires the lowest Gesamtpreis of the last 30 days as reference (Streichpreis/UVP logic); individual and perishable-goods reductions are excepted (§ 11 Abs. 4 PAngV).
- **Price changes (§ 8 PAngV):** prices with an Änderungsvorbehalt are only allowed for delivery periods beyond four months or within Dauerschuldverhältnisse — combined with AGB price-adjustment clauses, check § 309 Nr. 1 BGB and § 307 BGB transparency.
- Violations are Ordnungswidrigkeiten (§ 20 PAngV) and prime UWG Abmahn material.

## 5. Delivery and availability

- Delivery deadline commitments are information duties (Art. 246a § 1 Abs. 1 Nr. 10 EGBGB) and contract content — "Lieferzeit: 3-5 Werktage" must match reality.
- "Lieferzeit auf Anfrage" in a shop is weak (abmahnrisiko).
- **Availability reservation:** if the shop wants out when goods are unavailable, § 308 Nr. 8 BGB allows it only with immediate notice and immediate refund of the counter-performance.
- A clause letting the seller "deliver later if stock is short" without limits is intransparent (§ 307 BGB).
- Prepayment/Vorkasse: state the payment trigger; combined with long delivery windows this is a negotiation point and, for Verbraucher, a transparency question.
- Gefahrübergang and shipping-mode clauses belong in the AGB pass (Kauf: § 475 Abs. 2 BGB limits shifting the risk to an early dispatch in consumer sales — verify against the concrete flow).

## 6. Payment providers and the contract

Who is the contractual seller changes the whole B2C duty map:

- **Paddle (Merchant of Record):** the payment provider sells to the customer as the contractual seller; the shop is typically not the customer's contract partner.
- That shifts Widerruf, Impressum/AGB and price duties onto the provider's checkout and terms — the site's own AGB/Widerrufsbelehrung must not contradict the actual seller relationship.
- Treat every such project as case-by-case ("verify with current provider docs and current law").
- **Stripe / PayPal as payment channels:** the shop itself remains the contractual seller; its own AGB, Button-Lösung, Widerrufsbelehrung and PAngV duties apply unchanged.
- Provider terms are an annex to the payment step, not a substitute for the shop's duties.
- Cross-check the Datenschutzerklärung (payment recipients, transfers) and the payment-data rules in [`references/payment-prozessoren.md`](dsgvo-avv-vendors.md#resource-6886bb252e86c27e) of the companion skill `dsgvo-avv-vendors` (hosted checkout, no card data on merchant systems, webhook/price handling).

## External sources

- [§ 312d BGB](https://www.gesetze-im-internet.de/bgb/__312d.html), [§ 312j BGB](https://www.gesetze-im-internet.de/bgb/__312j.html), [§ 312g BGB](https://www.gesetze-im-internet.de/bgb/__312g.html)
- [§ 355 BGB](https://www.gesetze-im-internet.de/bgb/__355.html), [§ 356 BGB](https://www.gesetze-im-internet.de/bgb/__356.html), [§ 357 BGB](https://www.gesetze-im-internet.de/bgb/__357.html)
- [Art. 246a EGBGB](https://www.gesetze-im-internet.de/bgbeg/art_246a__1.html) (incl. Muster-Widerrufsbelehrung Anlage 1, Muster-Widerrufsformular Anlage 2)
- [PAngV](https://www.gesetze-im-internet.de/pangv_2022/BJNR492110021.html) (§§ 2-6, 8, 11, 20)
- Check the version applicable at contract conclusion; consumer-law duties carry Abmahnrisiko.
````
