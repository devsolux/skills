# Cookie & Consent Audit Checklist (German law)

Work through every group. Record one status per line — critical / high / medium / OK / unknown — with a one-line reason and an evidence reference (file:line, scan state, HAR entry). Lines marked (R) are conservative deployment rules, stricter than the statutory minimum; mark them as such in the report. Keep German legal terms as written (DSGVO, TDDDG, Einwilligung, Betroffene(r), Aufsichtsbehörde).

## 1. Storage and identifier inventory

- [ ] Every cookie listed with name, setter (own origin / third party), purpose, lifetime, and first-write timing (before or after consent).
- [ ] `localStorage`, `sessionStorage`, IndexedDB and cache entries enumerated — § 25 Abs. 1 TDDDG covers them exactly like cookies.
- [ ] `Set-Cookie` headers checked on API responses and redirects, not only on the HTML document.
- [ ] Pixels and beacons recorded (1x1 images, `navigator.sendBeacon`, fetch keepalive).
- [ ] URL parameters carrying identifiers named and justified (`utm_*`, `fbclid`, `gclid`, click IDs, order or patient references in URLs).
- [ ] Fingerprinting surfaces noted (canvas/WebGL, `hardwareConcurrency`, `deviceMemory`, font enumeration).
- [ ] Cookie lifetimes stated precisely — "persistent" or "as long as necessary" is not a duration.
- [ ] Cookies set on parent domains (`.example.de`) identified, because they are shared with sibling subdomains.
- [ ] Third-party origins contacted by the browser listed completely, per page type (home, contact, booking, checkout, login).

## 2. § 25 TDDDG classification

- [ ] Each storage access classified: strictly necessary (§ 25 Abs. 2 Nr. 2 TDDDG) or consent-required (§ 25 Abs. 1 TDDDG), with a one-line justification.
- [ ] Two-part test applied to every exemption claim: strictly necessary *and* serving the service the user explicitly requested — not the operator's convenience or business model.
- [ ] Consent storage itself, session/login cookies, CSRF tokens, shopping cart and load-balancing cookies documented as exempt (session scope, minimal lifetime).
- [ ] Persistent preference cookies (language, currency, "don't show again") treated as consent-required, not as necessary.
- [ ] Analytics, marketing and session recording never classified as strictly necessary.
- [ ] Grey-zone items (bot management, fraud detection, CDN routing) flagged as grey zones; default to consent when in doubt (R).
- [ ] Loading a third-party script/font/frame assessed separately: the IP transfer to the vendor is an Art. 6 DSGVO issue even when § 25 TDDDG is not the operative norm.
- [ ] Legitimate interest never used as the basis for the device access itself.

## 3. Consent UX (Art. 4 Nr. 11, Art. 7 DSGVO + DSK-Orientierungshilfe Telemedien)

- [ ] Nothing non-essential stored, read or requested before an active consent act (runtime evidence, not just code).
- [ ] No pre-ticked boxes or pre-selected toggles for optional purposes (EuGH C-673/17).
- [ ] "Reject all" / "Nur notwendige" on the first layer, equally prominent, same number of clicks as accept.
- [ ] Labels are meaningful: "Weiter", "OK", "Verstanden" or a close-X counted as acceptance are not consent.
- [ ] Purposes granular and separately toggleable (Statistik / Marketing / Externe Medien) — no all-or-nothing.
- [ ] Each purpose explained in plain language: what is stored, which provider, which third country, what happens.
- [ ] DSE and Impressum reachable from the banner without consenting; the banner does not cover them.
- [ ] No dark patterns: no misleading colour weighting, no countdowns, no nag loops, no "Weniger Datenschutz" framing for reject.
- [ ] No cookie wall blocking essential content behind consent (Art. 7 Abs. 4 DSGVO).
- [ ] Re-prompt after rejection only after a reasonable period or on genuinely new purposes; consent state carries version and timestamp.
- [ ] CMP itself loads from the own origin or an EU host; no foreign request before consent besides the consent storage (§ 25 Abs. 2 Nr. 2 TDDDG).
- [ ] Consent decision logged with time, version and purposes, provable per Art. 7 Abs. 1 DSGVO; log location and retention stated.
- [ ] Banner mentions the device access and, where applicable, the third-country transfer (§ 25 Abs. 1 TDDDG; informed consent per Art. 49 Abs. 1 lit. a DSGVO for transfers).

## 4. Withdrawal UX (Art. 7 Abs. 3 DSGVO)

- [ ] Persistent "Cookie-Einstellungen" link in the footer on every page; opens the settings with the current state.
- [ ] Withdrawal possible without login, without contacting support, without a form with unnecessary fields.
- [ ] Click count for withdrawal ≤ click count for giving consent (equal-ease test; DSK symmetry principle).
- [ ] Withdrawal effective immediately: no further non-essential loads, consent state updated, first-party service cookies deleted where technically possible.
- [ ] User told when already-loaded scripts only stop at the next page load — and code that keeps a script alive after withdrawal (a cookie read on load, a tag-manager rule) named precisely or ruled out by evidence.
- [ ] After "Ablehnen", no new third-party requests — including autocapture events recording the reject click itself.
- [ ] Newsletter unsubscribe equally simple: one-click link in every mail plus `List-Unsubscribe` header (Art. 21 Abs. 2/3 DSGVO).
- [ ] Withdrawal documented in the consent record (granted → withdrawn → re-granted audit trail).
- [ ] No penalty or functionality hostage after withdrawal (Art. 7 Abs. 4 DSGVO; grey zone for pay-or-consent models — flag, do not bless).

## 5. Google Consent Mode v2 and TCF

- [ ] Consent defaults set to `denied` for `ad_storage`, `ad_user_data`, `ad_personalization`, `analytics_storage` before any Google snippet loads.
- [ ] Google tags themselves gated behind consent — Consent Mode settings inside a snippet that already loaded violate the load-gating rule.
- [ ] Consent update fired on every banner interaction (accept, reject, per-purpose change, withdrawal).
- [ ] `ad_user_data` and `ad_personalization` both wired (omitting them counts as denied but leaves gaps in remarketing consent handling).
- [ ] Cookieless pings evaluated honestly: "advanced" mode with pre-consent requests still sends device data before a choice — treat as a finding, not as "consent-free".
- [ ] TCF: consent string covers only vendors and purposes actually shown to the user before the choice.
- [ ] No tag firing on "reject all" in the CMP, GTM or the TC string evaluation; per-tag consent conditions verified (GTM container export).
- [ ] Behavioural/conversion modelling claims in reports not mistaken for lawful consent coverage.

## 6. Server-side tracking

- [ ] Server-side tag endpoints and CAPI/serverside forwarding listed as recipients with role (usually Auftragsverarbeiter, Art. 28 DSGVO) and signed AVV.
- [ ] Server-side forwarding receives data only for consented purposes — the same consent gate applies as client-side.
- [ ] IP/user-agent truncation or hashing documented; "IP anonymisation" claims verified against what is actually sent.
- [ ] Region of the tagging server pinned and named (EU preferred); edge middleware global execution disclosed.
- [ ] Consent state propagated to the server (cookie/first-party), not only to the browser SDK.
- [ ] Server logs and event stores: no raw PII in tracking payloads; retention defined.
- [ ] Third-country transfer of the tagging path named with mechanism (DPF entity verified on the official list with date, or SCC + TIA).

## 7. Common violations with norms

| Violation | Norm | Typical severity |
|---|---|---|
| Analytics/pixel fires before consent | § 25 Abs. 1 TDDDG; Art. 6(1)(a) DSGVO | critical |
| No reject option on the first layer | Art. 4 Nr. 11 DSGVO; Art. 7 Abs. 3 DSGVO; DSK criteria | high |
| Pre-ticked optional boxes | EuGH C-673/17 (Planet49) | critical |
| "Weiter"/"OK"/X counted as consent | Art. 4 Nr. 11 DSGVO | high |
| Fonts, icons or CDN assets loaded from a foreign origin before consent | Art. 6(1) DSGVO (IP transfer); LG München I, 3 O 17493/20 | high |
| Withdrawal harder than consent or only via email | Art. 7 Abs. 3 DSGVO | high |
| Consent nudging, cookie wall for essential content | Art. 7 Abs. 4 DSGVO | high |
| Consent not logged / not provable | Art. 7 Abs. 1 DSGVO | medium |
| Cookie banner names services that do not exist; DSE hides ones that do | Art. 5(1)(a), Art. 13 DSGVO | high |
| Google Consent Mode "advanced" pings before consent | § 25 Abs. 1 TDDDG; Art. 6(1) DSGVO | high |
| US service in the data path without named transfer mechanism | Art. 44 ff. DSGVO | high |
| Processor without signed AVV | Art. 28 Abs. 3 DSGVO | critical |
| Session recording without masking, without consent, without DSFA check | § 25 Abs. 1 TDDDG; Art. 35 DSGVO | high |
| Vague retention ("as long as necessary") in DSE/banner | Art. 13(2)(a) DSGVO | medium |
| Dead EU OS-Plattform link in banner/footer texts | § 5 UWG (misleading; platform shut down 20.07.2025) | medium |