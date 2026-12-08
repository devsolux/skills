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