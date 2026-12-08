# Third-Party Services — Catalog for German Audits

Per service: what data flows to the provider, whether an Einwilligung is required (§ 25 Abs. 1 TDDDG device access plus the Art. 6 DSGVO basis for the processing), the third-country transfer risk, and the compliant setup. Rule of thumb for every entry: if the browser opens a connection to a foreign origin before consent, that is a finding — critical when the use is not strictly necessary (§ 25 Abs. 2 Nr. 2 TDDDG), medium with written justification when it is. Vendor facts (region, DPA, DPF status) move; verify at the provider's own documentation and cite the date, otherwise mark the fact "zu prüfen".

## Tag management and analytics

| Service | Data flows | Consent | Transfer risk | Compliant setup |
|---|---|---|---|---|
| Google Tag Manager | Loads further third-party tags; every request carries IP, UA, referrer | Yes — container load itself is device access + third-party code | US provider (Google Ireland → Google LLC) | Gate the whole container behind consent; obtain the container export and review every tag; wire Consent Mode v2; without export the tracking section stays "unklar" |
| Google Analytics 4 | IP, device data, clickstream, user IDs if set | Yes (§ 25 Abs. 1 TDDDG); basis Art. 6(1)(a) DSGVO | US; DPF status of the specific Google entity to verify on the official list (date the check) | Consent Mode v2 default denied; AVV with the provider; minimal retention; disable Signals/ad personalisation; prefer an EU alternative |
| Matomo (self-hosted) | First-party, IP truncatable | Not required if cookieless/IP-truncated and strictly limited to the operator's own audience measurement — German practice is stricter than some foreign DPAs; mark as grey zone and document the balancing | None (own server) | Document the § 25 classification argument; disclose in DSE regardless; keep no cross-site linking |
| Plausible / Umami / Pirsch (EU or self-hosted) | Aggregated page views, no cross-site IDs | Usually no device consent when cookieless; grey zone, document the reasoning | EU/DE | AVV, DSE module, opt-out mention; keep truly cookieless |
| A/B testing & optimisation tools (Optimizely, VWO) | Variant assignment, behaviour, persistent IDs | Yes (§ 25 Abs. 1 TDDDG; Art. 6(1)(a) DSGVO) | Often US | Consent-gate; prefer server-side variant assignment without device identifiers |
| Surveys & feedback widgets | IP, answers, sometimes email | Yes for the widget script; the answers rest on Art. 6(1)(a)/(f) DSGVO | Varies | Load on click or embed first-party; no free-text health data in survey tools without Art. 9 basis |
| Server log analytics | IP, UA, referrer in own logs | No consent; log processing is Art. 6(1)(f) DSGVO | None if hosted in DE/EU | Short log retention (≤ 7 days or justified), disclosed in DSE, no PII in log drains |

## Advertising and marketing tags

| Service | Data flows | Consent | Transfer risk | Compliant setup |
|---|---|---|---|---|
| Meta Pixel / Conversions API | Browser ID, click IDs, custom events, sometimes email hashes | Yes, both pixel and server-side CAPI; joint controllership with the provider (Art. 26 DSGVO) | US | Consent-gate the load; Art. 26 agreement; AVV for CAPI; do not send Art. 9 data in events |
| LinkedIn Insight Tag / TikTok Pixel | IP, device, page and conversion events | Yes | US | Same pattern as Meta: consent first, agreement, no special-category parameters in events |
| Google Ads / Floodlight / remarketing | `gcl`/`IDE` cookies, conversion data | Yes (§ 25 Abs. 1 TDDDG; Art. 6(1)(a) DSGVO) | US | Consent Mode v2 with `ad_storage`, `ad_user_data`, `ad_personalization` denied by default; tag consent conditions verified |
| Affiliate / tracking pixels (Awin, CJ, etc.) | Order value, click IDs | Yes | Varies (EU providers available) | Consent-gate; disclose as recipient with purpose "Provisionsmessung" |

## Session recording, heatmaps, error tracking

| Service | Data flows | Consent | Transfer risk | Compliant setup |
|---|---|---|---|---|
| Hotjar / Microsoft Clarity / FullStory | Session replay, clicks, form input, sometimes keystrokes | Yes; high risk — check Art. 35 DSGVO (DSFA) | US/IL providers | Consent-gate; mandatory input masking; no Art. 9 fields ever captured; retention short |
| Sentry / error monitoring | Stack traces, request context, sometimes PII in payloads | No consent for error data itself (Art. 6(1)(f) DSGVO), but scrubbing is mandatory | EU region available | EU DSN, `sendDefaultPii: false`, scrubbing, session replay only with consent |

## Embeds and widgets (two-click pattern)

| Service | Data flows | Consent | Transfer risk | Compliant setup |
|---|---|---|---|---|
| YouTube embed | IP, device data, Google account linkage | Yes | US | Two-click placeholder with provider and country named; `youtube-nocookie.com` *plus* placeholder (nocookie alone still loads from the provider) |
| Vimeo embed | IP, device data | Yes | US | Two-click placeholder; `dnt=1`; or link out instead of embedding |
| Google Maps (embed/JS) | IP, location data on interaction | Yes | US | Two-click placeholder, or static map image + link, or self-hosted OpenStreetMap tiles |
| Social feeds / post embeds (Instagram, TikTok, Facebook) | IP, device, behavioural data | Yes | US | Two-click, screenshot + link, or server-side cached rendering as own HTML |
| Review widgets (Google Reviews, Trustpilot) | IP, device | Yes when loaded from the vendor | Varies | Server-side cache and serve as own markup — then no device access to the vendor |
| Chat widgets (Intercom, Crisp, HubSpot, WhatsApp widget) | IP, chat content, device | Yes for the widget script | US/FR | Load only on user click; a plain WhatsApp link button is unproblematic |

## Fonts, captcha, forms, booking

| Service | Data flows | Consent | Transfer risk | Compliant setup |
|---|---|---|---|---|
| Google Fonts (CDN) | IP address on every font request | Not a § 25 case (no storage) but an Art. 6(1) DSGVO transfer without basis before consent; LG München I, 3 O 17493/20 | US | Self-host (`woff2` + `@font-face` or build-time bundling); (R) treat any vendor font/CDN load as a finding |
| Adobe Fonts / icon kits / cdnjs / jsDelivr / unpkg | IP per asset request | Same as fonts | US | Self-host after licence check; drop `preconnect`/`dns-prefetch` to those origins |
| Google reCAPTCHA | Cookies, device fingerprint, interaction data | Yes; fingerprinting risk | US | Replace: honeypot + time trap + rate limit first; then EU captcha (e.g. Friendly Captcha), or Cloudflare Turnstile with AVV + DSE module |
| hCaptcha | Cookies, device data | Yes | US | Consent-gate or replace |
| Cloudflare Turnstile | Script + IP; no cookies | Grey zone (no storage, but US-company processing); (R) consent or documented justification | US company | AVV, DSE module, transfer named; prefer honeypot first |
| Form SaaS (Formspree, Tally, Typeform, Google Forms) | Entire form payload | Basis Art. 6(1)(b)/(f) DSGVO; (R) critical if Art. 9 data goes there | US | Prefer an own backend; if SaaS: AVV, transfer mechanism, minimise fields |
| Calendly / booking tools | Name, email, appointment data, IP | Embed: yes; plain link: no device access | US | Link instead of embedded widget; (R) critical for health practices — appointment reasons are Art. 9 data |
| EU booking tools (Doctolib, jameda, samedi) | Booking data, in practices health context | Widget: yes; link: no | EU hosting typical | Link/button integration; sort roles first (Auftragsverarbeiter for practice data, own Verantwortlicher for the patient account) and name them correctly in the DSE |

## Newsletter, mail, payment, CRM

| Service | Data flows | Consent | Transfer risk | Compliant setup |
|---|---|---|---|---|
| Newsletter tools (Brevo, CleverReach, Rapidmail) | Email, name, proof data (IP, timestamp) | Double opt-in + Art. 6(1)(a) DSGVO; § 7 Abs. 2 Nr. 2 UWG proof duty | EU/DE providers available | AVV, DOI protocol, unsubscribe link + `List-Unsubscribe` header, no open tracking without consent |
| Mailchimp & US ESPs | Email, engagement events | Same | US | Prefer EU providers; otherwise AVV + named transfer mechanism |
| Transactional mail (Resend, Postmark, SendGrid, SES) | Recipient address, mail content, metadata | Art. 6(1)(b)/(f) DSGVO — no device consent | US providers, "EU region" often covers only the sending path — verify what it covers | AVV; open/click tracking off; no Art. 9 content in the mail body |
| Mailbox providers (Microsoft 365, Google Workspace) | Every form inquiry ends here | Art. 6(1)(b)/(f) DSGVO | US company with EU data residency options | The most-forgotten Auftragsverarbeiter: AVV, EU residency, DSE as recipient, mailbox retention concept |
| Payment (Stripe, PayPal, Mollie) | Payment data processed by the provider; the shop gets status + transaction ID | Art. 6(1)(b) DSGVO; no consent for the payment itself | US (Stripe/PayPal) / NL (Mollie) | Load payment scripts only on the checkout page (§ 25 Abs. 2 Nr. 2 TDDDG can cover a strictly necessary checkout frame); name the provider's role (own Verantwortlicher); AVV where it processes on your behalf |
| CRM (HubSpot, Pipedrive) | Contact data, form and mail history | Art. 6(1)(b)/(f) DSGVO; widget scripts need consent | US / EU options | AVV, region, retention concept; marketing automation only with consent |
| Automation (Zapier, Make, n8n) | Whatever the zap forwards | Follows the underlying purpose | US / EU; self-hosted n8n avoids the transfer | Additional Auftragsverarbeiter — AVV or self-host; list as recipient |
| Social login (Google, Apple, Microsoft, GitHub) | Profile data (name, email, avatar); the provider learns of the visit | Art. 6(1)(b) DSGVO for the login itself; the provider's own tracking is a separate consent question | Mostly US | Minimal scopes, own DSE module naming the provider as recipient, always offer an email/password alternative |

## AI APIs and infrastructure

| Service | Data flows | Consent | Transfer risk | Compliant setup |
|---|---|---|---|---|
| LLM APIs (OpenAI, Anthropic, Gemini, Mistral, Azure) | Prompts, context, metadata; sometimes logs retained | User-initiated chat: Art. 6(1)(b) DSGVO; background triage: Art. 6(1)(f); anything beyond the purpose: consent | Mostly US; EU endpoints emerging | AVV with API terms, no-training clause, retention period, region; own DSE module; label a chatbot as AI (Art. 50 KI-VO); Art. 22 DSGVO check if it decides; no Art. 9 input to a US endpoint (R) |
| Hosting (Hetzner, IONOS, netcup) | All site data, server logs | No device consent | DE | Standard AVV; log retention in DSE |
| PaaS/edge (Vercel, Netlify, Cloudflare) | Requests, IPs, logs; edge runs globally | No device consent | US company, EU region selectable | DPA/AVV, pin regions, disclose edge processing, check log drains |
| CDN (own assets via Cloudflare/Bunny/Fastly) | IP per asset request | No consent if it serves your own essential assets under AVV | Varies | AVV, EU points of presence, list as recipient |
| Database-as-a-service (Supabase, Neon, Firebase) | Account and app data | No device consent | EU region selectable; Firebase Analytics needs consent | Region at creation, RLS on every PII table, private buckets, AVV, auth-log disclosure |

Transfer mechanism note: for any US recipient, name the mechanism — DPF certification of the exact entity (verify on the official DPF list, cite the date; if you cannot open the list, write both branches: "listed → DPF; not listed → SCC + TIA") or Standard Contractual Clauses per Art. 46(2)(c) DSGVO with a transfer impact assessment. The DPF remains valid until a court says otherwise; a pending appeal does not change the daily work, but the report should say the status was checked, not assumed.