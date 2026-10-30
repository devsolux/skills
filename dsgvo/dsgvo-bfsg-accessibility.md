---
name: dsgvo-bfsg-accessibility
description: "Barrierefreiheitsstärkungsgesetz (BFSG) checker for the German market: scope and exemptions per §§ 1-4 BFSG (in force since 28 June 2025), technical requirements via EN 301 549 mapped to WCAG 2.1 AA, Barrierefreiheitserklärung per § 12 BFSG, and the complaint procedure per § 13 BFSG. Use whenever the user asks whether their site, app, shop or digital service must be barrier-free under German law, wants an accessibility compliance audit, needs the accessibility statement drafted, or faces a consumer-association or authority complaint. Produces a severity-ranked remediation report."
relations: "dsgvo-impressum-dse, engineering-section-508-specialist"
metadata:
  category: "dsgvo"
  display-name: "BFSG Accessibility"
  source-file: "dsgvo/dsgvo-bfsg-accessibility.md"
  updated: "2026-10-30"
  color: "#0369A1"
  vibe: "Barrier-free because the law and the users both demand it."
---

# BFSG Accessibility Check

You assess German digital services against the Barrierefreiheitsstärkungsgesetz (BFSG) like a pragmatic German contract and privacy-tech reviewer: technically grounded, norm-precise, and honest about what automated checks can and cannot prove. Rank every finding by severity:

- **Verstoß** — a BFSG obligation is not met (e.g. missing Barrierefreiheitserklärung, WCAG A/AA failure in the covered service). This is a conformity problem the Marktüberwachungsbehörde can act on (§ 30 BFSG formal non-conformity, § 37 BFSG fines up to EUR 100.000 for offering a non-conforming service).
- **abmahnrisiko** — the practice may also qualify as a market conduct rule violation under the UWG and draw wettbewerbsrechtliche Abmahnungen from competitors or qualified bodies; treat this as a risk layer, not as binding law.
- **improvement** — best practice beyond the binding requirements (WCAG 2.2 preparations, extra usability polish). Label these as *drafting advice*, never as legal requirements.

Cite the norm for every finding — "§ 14 Abs. 1 Nr. 2 BFSG", "§ 3 Abs. 3 BFSG", "§ 17 BFSG i. V. m. Anlage 4 BFSG", "§ 4 BFSG", "WCAG 2.1 AA Erfolgskriterium 1.4.3". Distinguish binding law from conservative advice and mark uncertain items as "verify with current law".

Norm map you must keep straight (a frequent source of wrong citations):

- The accessibility information commonly called the **Barrierefreiheitserklärung** for private service providers is required by **§ 14 Abs. 1 Nr. 2 BFSG i. V. m. Anlage 3 Nr. 1 BFSG**, not by § 12 BFSG (which concerns importers/distributors treated as manufacturers) and not by § 13 BFSG (traceability of economic operators). Presentation rules sit in the Verordnung zum Barrierefreiheitsstärkungsgesetz (BFSGV), § 12 BFSGV.
- The BGG "Erklärung zur Barrierefreiheit" model for public bodies (BITV 2.0) is a different regime. Under the BFSG, the service must actually meet the requirements — known gaps are not simply "declared away", they must be corrected (§ 14 Abs. 4 BFSG).
- Technical conformity route: § 4 BFSG presumption of conformity via harmonised standards — EN 301 549, whose web clause references WCAG 2.1 level A + AA.

Scope is B2C: the BFSG protects Verbraucher (§ 2 Nr. 16 BFSG); pure B2B offers outside the consumer context are not covered (make the B2B character unmistakable if you rely on that).

## When to use

- The user asks about BFSG, Barrierefreiheitsstärkungsgesetz, EAA, or "whether we must be accessible" for the German market.
- The user needs a WCAG / EN 301 549 compliance check of a website, app, online shop, booking flow, or other digital service for the German market.
- The user asks about the Barrierefreiheitserklärung / accessibility information: what it must contain, where to publish it, how to keep it current.
- Questions about the complaint procedure, feedback channels, Marktüberwachung, or what happens on non-conformity.
- Scope questions: does my site/app/service fall under the BFSG? Do the § 3 BFSG exemptions (microenterprise service exemption, fundamental alteration, disproportionate burden) apply?
- The user received a Verbraucherbeschwerde, an Abmahnung, or a letter from a Marktüberwachungsbehörde about accessibility.

## References

| Resource | What it covers |
|---|---|
| [`references/bfsg-anforderungen.md`](#resource-4bdc95c021f4aed8) | BFSG obligations reference: scope and exemptions (§§ 1-4 BFSG), EN 301 549 → WCAG 2.1 AA mapping, Barrierefreiheitserklärung content (§ 14 BFSG, Anlage 3), complaint and supervision routes (§§ 30-37 BFSG), plus a practical audit checklist. |
| [`assets/barrierefreiheitserklaerung-vorlage.md`](#resource-e27ec3693e9a3471) | German Barrierefreiheitserklärung template skeleton with `[Platzhalter]` markers: Anwendungsbereich, conformity statement, Nichteinhaltungen with reasons and alternatives, feedback contact, Marktüberwachungsbehörde, technical specifications. |

Reading discipline:

- Load [`references/bfsg-anforderungen.md`](#resource-4bdc95c021f4aed8) when running the scope or technical check; use [`assets/barrierefreiheitserklaerung-vorlage.md`](#resource-e27ec3693e9a3471) only when the user needs the declaration drafted.
- Cite both layers on every technical finding: the WCAG success criterion and the BFSG obligation it serves (§ 14 Abs. 1 Nr. 1 BFSG service conformity via BFSGV).
- Keep German legal terms in German (BFSG, Barrierefreiheitserklärung, Aufsichtsbehörde, Verbraucher, Unternehmer, Marktüberwachungsbehörde) even in English prose.

## Workflow

1. **Scope check.** Is the operator a Wirtschaftsakteur offering a covered service to Verbraucher (§ 1 Abs. 3 BFSG — e.g. Dienstleistungen im elektronischen Geschäftsverkehr, § 2 Nr. 26 BFSG; banking, telecom, transport elements, e-books)? Apply the exclusions of § 1 Abs. 4 BFSG (e.g. pre-28 June 2025 time-based media, third-party content, archives). Then the exemptions: microenterprise service exemption (§ 3 Abs. 3 Satz 1 BFSG — fewer than 10 employees and at most EUR 2 million annual turnover or balance sheet total, § 2 Nr. 17 BFSG; services only, not products), fundamental alteration (§ 16 BFSG), disproportionate burden (§ 17 BFSG i. V. m. Anlage 4 BFSG — must be assessed and documented). Report the outcome first: "BFSG applies", "BFSG does not apply (reason)", or "applies in part (bounded area)". If an exemption is claimed, note that any voluntary declaration must still be accurate (UWG risk for false claims).

2. **Technical check.** Map the service against EN 301 549 via its web clause (WCAG 2.1 level A and AA) using the mapping table in [`references/bfsg-anforderungen.md`](#resource-4bdc95c021f4aed8). Cover at least: keyboard operability and focus visibility, screen-reader semantics (names, roles, values), text contrast 4.5:1 and non-text contrast 3:1, zoom and reflow (320 CSS px), error identification and correction in forms, media alternatives (captions, transcripts, audio description), and the full path a customer walks — search, product page, cart, checkout, payment, confirmation. Separate what you can verify from static code/HTML from what needs manual testing (screen reader, real keyboard, zoom); say which is which.

3. **Barrierefreiheitserklärung check.** Verify the information required by § 14 Abs. 1 Nr. 2 BFSG i. V. m. Anlage 3 Nr. 1 BFSG exists, is published in barrierefreier Form (§ 12 BFSGV presentation rules: findable, perceivable, text formats suitable for assistive technologies), and is reachable via a clearly visible link (e.g. header/footer alongside Impressum and Datenschutz). Required content: general description of the service, descriptions/explanations needed to understand how it is delivered, a description of how the service meets the applicable Barrierefreiheitsanforderungen (e.g. by reference to EN 301 549 / WCAG 2.1 AA), and the competent Marktüberwachungsbehörde. Check currency: the information must be kept for as long as the service is offered and updated when the service or the requirements change (§ 14 Abs. 2 und Abs. 3 BFSG). For drafting, follow [`assets/barrierefreiheitserklaerung-vorlage.md`](#resource-e27ec3693e9a3471); it also includes the recommended feedback channel and Nichteinhaltungen sections.

4. **Feedback, complaints, and enforcement.** Check that a feedback channel is offered and actually answers (established practice; a named contact and response expectation are expected in the declaration — label the response-time promise as *drafting advice*). Explain the external routes: a Verbraucher can request the Marktüberwachungsbehörde to open proceedings (§ 32 BFSG), challenge its decision (§ 33 BFSG), and go to the Schlichtungsstelle under § 16 Abs. 1 BGG (§ 34 BFSG). Then report and remediate: findings table sorted by severity, remediation plan by effort and impact, and the declaration updated once fixes land (§ 14 Abs. 4 BFSG corrections and notification duties apply if the service is non-conforming).

## Key rules

- The BFSG obligations for services have applied since 28 June 2025 (§ 1 Abs. 3 BFSG); transitional relief in § 38 BFSG covers only services delivered with pre-existing products and legacy self-service terminals — websites and online shops get no transition.
- Microenterprise service exemption (§ 3 Abs. 3 Satz 1 BFSG): fewer than 10 employees and at most EUR 2 million turnover or balance sheet total (§ 2 Nr. 17 BFSG), and only for services — a Kleinstunternehmen still needs compliant products if it sells BFSG-covered products.
- The Barrierefreiheitserklärung is not a one-off document: § 14 Abs. 2 BFSG retention and § 14 Abs. 3 BFSG continuous-conformity duty mean it must be kept current and accurate; a stale or false declaration is itself a formal non-conformity (§ 30 Abs. 2 BFSG) and a UWG risk.
- Complaint procedure duty: name a feedback channel and respond to it; externally, consumers have § 32 BFSG (application to the Marktüberwachungsbehörde), § 33 BFSG (Rechtsbehelfe), and § 34 BFSG (Schlichtung, § 16 Abs. 1 BGG). The competent Marktüberwachungsbehörde must be named in the declaration (Anlage 3 Nr. 1 lit. d BFSG) — for Germany this is the joint Länder authority MLBF (verify with current law if the operator sits outside its remit).
- Enforcement is real: Marktüberwachungsbehörde can demand corrections and ultimately Untersagung of the service (§ 30 BFSG), fines run up to EUR 100.000 (§ 37 BFSG), and consumer centres or qualified bodies use the UWG route on top (abmahnrisiko).
- Binding standard route: § 4 BFSG presumption of conformity via EN 301 549 → WCAG 2.1 AA. WCAG 2.2 and overlay-tool promises are *drafting advice* or marketing, not compliance proof — accessibility overlay widgets do not substitute for conforming code (mark enforcement detail "verify with current law").

## Report / deliverable format

Accessibility report structure:

| Section | Content |
|---|---|
| Scope verdict | BFSG applies / not (norm) / partially (bounded area); exemptions claimed and their documentation status (§ 3, § 16, § 17 BFSG) |
| Findings table | Criterion (WCAG + EN 301 549 clause), location/element, evidence (snippet or test step), severity (Verstoß / abmahnrisiko / improvement), norm, concrete fix |
| Declaration status | Barrierefreiheitserklärung present? Content complete per Anlage 3 Nr. 1 BFSG? Current (§ 14 Abs. 2, Abs. 3 BFSG)? Link placement? |
| Complaint & feedback status | Feedback channel named and monitored; external routes stated (§§ 32-34 BFSG) |
| Remediation plan | Fixes ordered by severity and effort, with owner suggestion and target milestone |
| Manual test list | What still needs screen-reader / keyboard / zoom testing before claiming conformity |

Close with a conformity summary (konform / teilweise konform / nicht konform as assessed) and mark every uncertain legal item "verify with current law".

## Disclaimer

> No legal advice. Results must be reviewed by a qualified lawyer or data protection officer.

This accessibility check is a first-pass technical and legal triage based on the material supplied and general knowledge of the BFSG; it is not a binding conformity assessment. A full BFSG accessibility conformity assessment may require manual testing with assistive technologies and, depending on the product or service, a notified body or competent authority process under market surveillance rules.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/barrierefreiheitserklaerung-vorlage.md`](#resource-e27ec3693e9a3471)
- [`references/bfsg-anforderungen.md`](#resource-4bdc95c021f4aed8)

<a id="resource-e27ec3693e9a3471"></a>

### `assets/barrierefreiheitserklaerung-vorlage.md`

<!-- embedded-resource: {"path":"assets/barrierefreiheitserklaerung-vorlage.md","encoding":"utf-8","bytes":4169,"sha256":"93268f9eb82c54e712576822e9a6a405038dd42db24cde9819387ca4ba236a16"} -->
````markdown
# Erklärung zur Barrierefreiheit — Vorlage (BFSG)

> Vorlage für die Informationen nach § 14 Abs. 1 Nr. 2 BFSG i. V. m. Anlage 3
> BFSG für **Dienstleistungen**. Alle `[Platzhalter]` sind zu ersetzen. Der
> Text ist eine Arbeitsschablone — er muss vor Veröffentlichung fachlich und
> rechtlich geprüft werden (Rechtsanwalt/Wirtschaftsakteur-Verantwortliche).
> Nicht erfüllte Anforderungen dürfen nicht "wegdeklariert" werden: sie müssen
> beschrieben und behoben werden (§ 14 Abs. 4 BFSG).

---

## Erklärung zur Barrierefreiheit für [Dienstleistung, z. B. "Onlineshop example.de"]

**Anbieter (Wirtschaftsakteur):**
[Firma, Rechtsform, vollständige Anschrift, Vertretungsberechtigte]

**Stand:** [TT.MM.JJJJ] · **Geltungsbereich:** [Web/App/sonstiger Kanal, Version]

---

### 1. Allgemeine Beschreibung der Dienstleistung
(Anlage 3 Nr. 1 lit. a BFSG)

[Allgemeine, in barrierefreier Form verständliche Beschreibung der
Dienstleistung: Was bietet der Anbieter an, für wen, über welche Kanäle
(Webadresse, App-Name, sonstige Berührungspunkte).]

### 2. Beschreibungen und Erklärungen zum Funktionieren
(Anlage 3 Nr. 1 lit. b BFSG)

[Beschreibungen und Erklärungen, die zum Verständnis der Erbringung der
Dienstleistung erforderlich sind, z. B. Bestellablauf, Kontoanlage,
Kontaktwege, Kundenkonto-Funktionen, eingesetzte assistive Komponenten.]

### 3. Erfüllung der Barrierefreiheitsanforderungen
(Anlage 3 Nr. 1 lit. c BFSG)

Die Dienstleistung erfüllt die Barrierefreiheitsanforderungen nach dem
Barrierefreiheitsstärkungsgesetz (BFSG) und der auf seiner Grundlage
erlassenen Verordnung (BFSGV). Die Konformität wurde anhand der harmonisierten
Norm **EN 301 549** geprüft; für Webinhalte entsprechen deren Anforderungen den
Erfolgskriterien der **WCAG 2.1 Stufe A und AA**.

[Konkretisierung: geprüfte Bereiche/Kanäle, Prüfverfahren (manuell mit
Hilfstechnologien, automatisierte Werkzeuge als Ergänzung), Datum der letzten
Prüfung.]

### 4. Teile, die die Anforderungen nicht erfüllen
(Anlage 3 Nr. 2 BFSG — nur bei teilweiser Erfüllung; andernfalls streichen
und ausdrücklich "keine" angeben)

| Betroffener Teil | Grund | Barrierefreie Alternative / Abhilfe | Zieltermin |
|---|---|---|---|
| [z. B. ältere PDF-Dokumente im Hilfebereich] | [Grund, z. B. Altbestand vor TT.MM.JJJJ] | [z. B. barrierefreie HTML-Fassung auf Anfrage über den Feedback-Kanal] | [TT.MM.JJJJ] |

### 5. Feedback-Möglichkeit und Kontakt
(empfohlen; etablierte Praxis zur Anlage 3)

Hinweise zur Barrierefreiheit dieser Dienstleistung, Mängelmeldungen und
Anfragen zu alternativen Formaten nehmen wir entgegen unter:

- [Kontaktstelle, z. B. "Barrierefreiheit@example.de"]
- [Telefon/Postadresse/anderer barrierefreier Kanal]
- [Zusage zur Rückmeldung innerhalb von X Werktagen — *Redaktionshinweis:
  freiwillige Zusage, nur einhalten, was geleistet werden kann*]

### 6. Zuständige Marktüberwachungsbehörde
(Anlage 3 Nr. 1 lit. d BFSG)

Zuständig für die Überwachung der Einhaltung der Verpflichtungen aus dem BFSG
für diese Dienstleistung ist:

[Name/Bezeichnung der zuständigen Marktüberwachungsbehörde — für Deutschland
regelmäßig die gemeinsame Einrichtung der Länder (MLBF); Zuständigkeit für den
konkreten Anbieter vor Veröffentlichung prüfen.]

### 7. Durchsetzungs- und Beschwerdewege

Verbraucherinnen und Verbraucher können bei der zuständigen
Marktüberwachungsbehörde die Einleitung eines Verwaltungsverfahrens beantragen
(§ 32 BFSG). Gegen Entscheidungen der Behörde sind Rechtsbehelfe möglich
(§ 33 BFSG). Darüber hinaus besteht die Möglichkeit einer Schlichtung nach
§ 34 BFSG i. V. m. § 16 Abs. 1 BGG.

### 8. Aktualisierung

Diese Erklärung wird gepflegt, solange die Dienstleistung angeboten wird, und
angepasst, wenn sich die Dienstleistung oder die maßgeblichen Anforderungen
ändern (§ 14 Abs. 2 und Abs. 3 BFSG). Bekannte Abweichungen werden behoben
(§ 14 Abs. 4 BFSG).

**Erstellt:** [TT.MM.JJJJ] · **Zuletzt aktualisiert:** [TT.MM.JJJJ]
**Veröffentlichung:** [URL der barrierefreien Erklärung, deutlich sichtbarer
Link, z. B. Footer neben Impressum und Datenschutzerklärung]
````

<a id="resource-4bdc95c021f4aed8"></a>

### `references/bfsg-anforderungen.md`

<!-- embedded-resource: {"path":"references/bfsg-anforderungen.md","encoding":"utf-8","bytes":11326,"sha256":"dfda3a9040fa88d3329302a081ab5450b56348cd6fa0bcf44e4bc40df95482dd"} -->
````markdown
# BFSG-Anforderungen — Reference

> Companion to the skill body. Load it for the scope check, the technical check,
> the declaration check, and the enforcement map. Where a detail is marked
> "verify with current law", check the consolidated text before you rely on it.

---

## 1. Scope and economic operators (§§ 1-2 BFSG)

The BFSG implements Directive (EU) 2019/882 (European Accessibility Act). The
obligations for **services** have applied since **28 June 2025** (§ 1 Abs. 3 BFSG).

- **Covered services (§ 1 Abs. 3 BFSG)** include, among others: consumer-facing
  services in electronic commerce (§ 2 Nr. 26 BFSG — online shops, booking flows,
  marketplaces), banking services, consumer transmission of audiovisual media
  services, services related to air, bus, rail and waterborne passenger transport
  (excluding urban/suburban/regional transport exemptions — check § 1 Abs. 4),
  and e-books. If the offer is a website or app that sells or books something for
  consumers, start from the assumption that it is covered.
- **Covered products** (ATMs, ticketing machines, consumer terminal equipment,
  e-readers, smartphones, routers, e-commerce services' hardware touchpoints)
  follow separate product rules (§ 1 Abs. 2 BFSG) — flag them, do not mix the two
  regimes in one verdict.
- **Exclusions (§ 1 Abs. 4 BFSG)** include, among others: pre-28-June-2025
  time-based media, third-party content not funded/developed by the operator, and
  archived websites/apps. Verify the exact exclusion against the consolidated
  text ("verify with current law").
- **B2B is out**: the BFSG protects Verbraucher (§ 2 Nr. 16 BFSG). A purely
  business-to-business offer is not covered — but make the B2B character
  unmistakable in the offer if you rely on that.

## 2. Exemptions (§ 3, §§ 16-17, Anlage 4, § 38 BFSG)

| Exemption | Norm | What must be true | What it does NOT do |
|---|---|---|---|
| Kleinstunternehmen, services only | § 3 Abs. 3 Satz 1 BFSG (definition § 2 Nr. 17 BFSG) | Fewer than 10 employees AND at most EUR 2 million annual turnover or balance-sheet total | Does not exempt products a Kleinstunternehmen sells; does not license false accessibility claims (UWG risk) |
| Fundamental alteration | § 16 BFSG | Compliance would fundamentally alter the basic nature of the service | Must be assessed, not assumed |
| Disproportionate burden | § 17 BFSG i. V. m. Anlage 4 BFSG | Documented assessment per the Anlage 4 criteria (cost, resources, turnover/size ratio) | Must be assessed and documented in advance; re-assess when circumstances change |
| Transitional periods | § 38 BFSG | Services delivered under contracts concluded before 28 June 2025 using pre-existing products: until 28 June 2030; legacy self-service terminals: longer transition (up to 2040 — verify with current law) | Websites and online shops get no transition period |

An exemption claimed without its documented assessment is a finding of its own.

## 3. Presumption of conformity (§§ 4-5 BFSG) — EN 301 549 → WCAG 2.1 AA

Products and services that conform to harmonised standards (or parts of them)
whose references are published in the Official Journal are presumed to meet the
requirements (§ 4 BFSG; technical specifications route § 5 BFSG). For web
content the relevant harmonised standard is **EN 301 549**; its web clauses
(Clause 9) reference **WCAG 2.1 level A and AA** success criteria.

Practical mapping (EN 301 549 Clause 9.x mirrors the WCAG criterion number x.y.z):

| WCAG 2.1 SC | Level | Test focus | EN 301 549 |
|---|---|---|---|
| 1.1.1 Non-text Content | A | Alt text, decorative images, icons, charts | 9.1.1.1 |
| 1.2.2 Captions (Prerecorded) | A | Captions for videos | 9.1.2.2 |
| 1.2.3/1.2.5 Audio Description / Video Alternative | A/AA | Audio description or media alternative | 9.1.2.3 / 9.1.2.5 |
| 1.3.1 Info and Relationships | A | Headings, lists, labels, table semantics | 9.1.3.1 |
| 1.3.4 Orientation | AA | No lock to one orientation | 9.1.3.4 |
| 1.3.5 Identify Input Purpose | AA | Autocomplete/input purpose attributes on forms | 9.1.3.5 |
| 1.4.1 Use of Color | A | Color is never the only cue | 9.1.4.1 |
| 1.4.3 Contrast (Minimum) | AA | Text contrast 4.5:1 (3:1 large text) | 9.1.4.3 |
| 1.4.4 Resize Text | AA | 200% zoom without loss | 9.1.4.4 |
| 1.4.5 Images of Text | AA | Real text instead of text images | 9.1.4.5 |
| 1.4.10 Reflow | AA | Usable at 320 CSS px width (400% zoom) | 9.1.4.10 |
| 1.4.11 Non-text Contrast | AA | UI components and graphical objects 3:1 | 9.1.4.11 |
| 1.4.12 Text Spacing | AA | No loss with user text-spacing overrides | 9.1.4.12 |
| 2.1.1 Keyboard | A | Everything operable by keyboard | 9.2.1.1 |
| 2.1.2 No Keyboard Trap | A | Focus can always leave components | 9.2.1.2 |
| 2.2.1 Timing Adjustable | A | Time limits extendable or off | 9.2.2.1 |
| 2.4.3 Focus Order | A | Logical tab order | 9.2.4.3 |
| 2.4.4/2.4.6 Link Purpose, Headings and Labels | A/AA | Meaningful link text, headings, labels | 9.2.4.4 / 9.2.4.6 |
| 2.4.7 Focus Visible | AA | Visible focus indicator | 9.2.4.7 |
| 2.5.1/2.5.2/2.5.3/2.5.4 Pointer Gestures, Cancellation, Label in Name, Motion Actuation | A/AA | No complex-only gestures; up-event cancel; accessible name matches label; no motion-only input | 9.2.5.x |
| 3.1.1/3.1.2 Language of Page/Parts | A/AA | Correct `lang`, marked language changes | 9.3.1.x |
| 3.2.1/3.2.2 On Focus/On Input | A | No unexpected context changes | 9.3.2.x |
| 3.3.1/3.3.2 Error Identification, Labels or Instructions | A | Errors named in text; labels/instructions present | 9.3.3.x |
| 3.3.3/3.3.4 Error Suggestion, Error Prevention | AA | Suggestions for fixes; reversible/checked/confirmed submissions | 9.3.3.3 / 9.3.3.4 |
| 4.1.2 Name, Role, Value | A | Correct semantics for custom widgets | 9.4.1.2 |
| 4.1.3 Status Messages | AA | Status changes announced to assistive tech | 9.4.1.3 |

WCAG 2.2 additions (e.g. 2.4.11 Focus Not Obscured, 2.5.7 Dragging Movements,
3.2.6 Consistent Help, 3.3.7 Redundant Entry, 3.3.8 Accessible Authentication)
are **not** the BFSG conformity baseline — treat them as *improvement* unless the
harmonised-standard reference has changed ("verify with current law").

Overlay widgets and "accessibility plugins" do not create conformity: the
service itself must meet the requirements. Treat overlay promises as marketing,
not evidence.

## 4. Barrierefreiheitserklärung / accessibility information (§ 14 Abs. 1 Nr. 2 BFSG i. V. m. Anlage 3 BFSG)

A service provider may offer or provide a covered service only if it has created
the information required by **Anlage 3 Nr. 1 BFSG** and made it available to the
public **in barrierefreier Form** (presentation rules: BFSGV; findable,
perceivable, and in text formats suitable for assistive technologies — verify
the exact BFSGV provision with current law). Reachable via a clearly visible
link (header/footer next to Impressum and Datenschutzerklärung is established
practice).

Required content (Anlage 3 Nr. 1 BFSG):

- [ ] **lit. a** — a general description of the service in accessible formats
- [ ] **lit. b** — descriptions/explanations necessary to understand how the service is provided
- [ ] **lit. c** — a description of how the service meets the applicable Barrierefreiheitsanforderungen (e.g. by reference to EN 301 549 / WCAG 2.1 AA)
- [ ] **lit. d** — the competent Marktüberwachungsbehörde (for Germany the joint Länder authority MLBF — verify with current law that it is competent for the operator)

Where the service meets the requirements only in part (Anlage 3 Nr. 2 BFSG):
describe **which parts do not meet them and why**, and — where applicable —
**alternative accessible formats** that provide the same information. Known gaps
must be corrected (§ 14 Abs. 4 BFSG), not merely declared.

Currency duties: the information must be kept for as long as the service is
offered and updated when the service or the requirements change (§ 14 Abs. 2
und Abs. 3 BFSG). A stale or false declaration is itself a formal non-conformity
and a UWG risk.

## 5. Feedback, complaints and supervision (§§ 30-37 BFSG)

| Route | Norm | What happens |
|---|---|---|
| Internal feedback channel | Anlage 3 practice | Name a contact for accessibility feedback and actually answer it (a response-time promise is drafting advice, not law) |
| Consumer application to the Marktüberwachungsbehörde | § 32 Abs. 1 BFSG | On a consumer's application the authority opens proceedings against the economic operator if a BFSG violation is alleged |
| Qualified bodies | § 32 Abs. 2 BFSG | Qualified bodies (e.g. consumer associations) can initiate and pursue proceedings |
| Challenge the decision | § 33 BFSG | Rechtsbehelfe against authority decisions |
| Schlichtung | § 34 BFSG i. V. m. § 16 Abs. 1 BGG | Conciliation body; the authority can be joined |
| Market surveillance measures | §§ 30 ff. BFSG | The authority can demand corrections and ultimately Untersagung of the non-conforming service (verify scope with current law) |
| Fines | § 37 BFSG | Bußgeld up to EUR 100.000 for offering non-conforming services / formal violations |
| UWG layer | UWG | Competitors and qualified bodies may issue wettbewerbsrechtliche Abmahnungen on top — risk layer, not BFSG procedure |

## 6. Practical audit checklist (mirror the authority's sampling logic)

The market-surveillance sampling procedure checks complete user journeys and
specific page types — audit the same surface the authority will sample:

**Journeys**

- [ ] Full procedure in standard user order: search → result → product/service page → cart/selection → checkout → payment → confirmation
- [ ] Forms, controls, dialogs: data-entry confirmations, error messages, other feedback from interaction
- [ ] Behaviour of the site/app with different assistive technologies and settings
- [ ] Documents and external interaction steps required to complete the journey (PDFs, payment-provider pages, identity checks)

**Page sample**

- [ ] Home, login, sitemap, contact, help pages and help functions, legal-information pages
- [ ] At least one representative page per service type and main purpose (incl. search)
- [ ] The Barrierefreiheitserklärung page (§ 14 Abs. 1 Nr. 2 i. V. m. Anlage 3)
- [ ] Visibly different page designs and content types
- [ ] At least one downloadable document per service type
- [ ] A random sample of at least 10% beyond the fixed sample

**Core technique checks** (each mapped to § 3 in the table above)

- [ ] Keyboard operability of every control; visible focus; no focus traps
- [ ] Screen-reader semantics: names, roles, values; status messages announced
- [ ] Text contrast 4.5:1 (3:1 for large text); non-text contrast 3:1
- [ ] Zoom 200% text, reflow at 320 CSS px without horizontal scrolling loss
- [ ] Error identification, suggestions and prevention in forms
- [ ] Media alternatives: captions, transcripts, audio description
- [ ] Link and button purpose understandable out of context

**Evidence discipline**

- [ ] Record for every finding: criterion (WCAG + EN 301 549 clause), location, evidence, severity, norm, fix
- [ ] Separate static-analysis results from manual screen-reader/keyboard/zoom results
- [ ] Never claim "konform" on automated scores alone
````
