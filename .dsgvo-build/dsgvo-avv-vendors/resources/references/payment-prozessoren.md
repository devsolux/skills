# Payment providers (optional — only if the project uses them)

Use this reference only when the project actually processes payments. It covers three providers commonly found in German shops and services — **Paddle, Stripe, PayPal** — each marked optional.

For each provider you get:

- the role under the DSGVO (Verantwortlicher, Auftragsverarbeiter, joint — or "verify");
- the contract/AVV posture (what to sign, what to expect);
- the data flows worth naming in the DSE and the records;
- the third-country transfer basis to document (Art. 44 ff. DSGVO);
- checkout and consent notes (§ 25 Abs. 2 TDDDG context).

Provider roles and transfer mechanisms change. Where this text says "verify", check the current provider docs and current law before the point becomes a deliverable. Norm anchors: Art. 4 Nr. 7, Art. 13, Art. 26, Art. 28, Art. 44 ff. DSGVO; § 25 Abs. 2 TDDDG for technically necessary storage/access in the checkout.

---

## Paddle (optional) — Merchant of Record

**Role under the DSGVO.**

- With a Merchant-of-Record model, Paddle sells to the customer as the contractual seller (Verkäufer) — the shop owner is typically *not* the customer's contract partner for the payment step.
- Paddle processes the purchase as a **separate Verantwortlicher** for its own sales, invoicing and tax duties.
- Whether any joint-controller arrangement (Art. 26 DSGVO) applies is fact-specific — verify with current provider docs.

**Contract/AVV posture.**

- Because Paddle acts as seller/controller, there is typically **no AVV (Art. 28 DSGVO) between the site and Paddle** for the checkout transaction — the usual posture is controller-to-controller disclosure, not Auftragsverarbeitung.
- Any embed, referral or analytics integration needs its own role check; do not extend the MoR logic to it silently.

**Data flows.**

- To Paddle: customer identity, billing address, tax/VAT evidence, payment method metadata, invoice and refund data.
- Back to the site: purchase confirmation, entitlement and limited customer data. Do not assume more data comes back than the docs promise.

**Third-country transfer.**

- Paddle's entities and subprocessors determine the transfer map (SCCs and/or EU-US Data Privacy Framework where applicable).
- Verify the current DPA and sub-processor list, and document the transfer tool per entity (Art. 46 DSGVO with TIA after Schrems II).

**Checkout/consent notes.**

- Paddle-hosted checkout components are contract-necessary when the shop sells via Paddle (§ 25 Abs. 2 TDDDG context) — no Einwilligung for the checkout mechanics themselves.
- Any analytics, marketing or remarketing features behind the checkout still need consent.
- The site's DSE must name Paddle as recipient/separate Verantwortlicher (Art. 13 DSGVO).

**Contract consequences.**

- Since Paddle is the contractual seller, Widerruf, Impressum and AGB interplay changes: the site's AGB and Widerrufsbelehrung must not present the shop owner as seller if Paddle is.
- Verify case-by-case which texts sit on the site and which sit in Paddle's flows — and who answers the consumer's Widerruf.

## Stripe (optional) — payment service provider / processor

**Role under the DSGVO.**

- Stripe processes card and payment data as a **processor/Auftragsverarbeiter** for the merchant's payment processing.
- Its own fraud, compliance and account functions are controller-side — read the current DPA and classify both layers.
- The shop remains the Verkäufer and Verantwortlicher for the sale.

**Contract/AVV posture.**

- An **AVV/DPA is available from Stripe** and should be on file before go-live: Art. 28 Abs. 3 and Abs. 9 DSGVO content incl. TOMs, sub-processor authorisation, deletion/return.
- The sub-processor list is published — record version and date in the vendor register.

**Data flows.**

- Use **Stripe Elements / hosted Checkout** so card numbers never transit or persist on merchant systems (PCI-DSS SAQ-A path).
- Store only the provider customer ID (`cus_...`), subscription ID, status, and — if needed — last-4 digits and brand.
- Names and addresses appear only where billing/shipping require them.

**Third-country transfer.**

- Transfers to the US rely on SCCs and/or the EU-US Data Privacy Framework — verify the current certification status and the transfer tool actually listed in Stripe's docs.
- Document the TIA per receiving entity (Art. 44 ff. DSGVO, Art. 30 Abs. 1 lit. e DSGVO).

**Checkout/consent notes.**

- The payment step is contract-necessary (§ 25 Abs. 2 TDDDG); Stripe fraud/analytics cookies beyond the strictly necessary need Einwilligung.
- In B2C flows the hosted button's label must still support the Button-Lösung (§ 312j BGB) — put the obligation-to-pay notice next to it (see the e-commerce reference of `dsgvo-agb`).

## PayPal (optional) — mixed role

**Role under the DSGVO.**

- Mixed: PayPal is **controller for its own payment services** — its own Datenschutzerklärung governs the account/payment relationship.
- Processing on the merchant side (transaction bookkeeping, reconciliation) has its own scope and its own role.
- Merchant-side AVV availability is limited — verify what actually applies to the concrete integration before writing "AVV in place".

**Contract/AVV posture.**

- Check the current PayPal agreement set: what is controller-to-controller data exchange (payment confirmation, fraud signals) and what, if anything, is Auftragsverarbeitung.
- Do not promise an AVV that the provider's terms do not offer.

**Data flows.**

- Buyer/seller data exchange (name, address, transaction data) for fraud prevention and shipping fulfilment.
- The merchant receives payer ID, transaction ID, status — store what the bookkeeping needs, nothing more.

**Third-country transfer.**

- Follow the transfer tool named in PayPal's current docs (SCCs/DPF status — verify) and document it per entity in the VVT (Art. 30 Abs. 1 lit. e DSGVO).

**Checkout/consent notes.**

- PayPal SDK and its cookies go beyond what is strictly necessary in parts — classify each component before loading.
- The wallet redirect is contract-necessary where the customer chose PayPal; payment confirmation comes from the provider API/webhook, never from the browser redirect alone.

## Rules for all providers

**Card data and checkout.**

- Hosted checkout only: card numbers must never transit or persist on merchant systems (PCI-DSS); use provider-hosted elements.
- In the database store only provider IDs, subscription state, and last-4/brand if provided.

**Secrets and prices.**

- Secret keys (`sk_...`, webhook secrets) live in environment variables on the server; only publishable keys reach the frontend. No secrets in repositories or client bundles.
- Never trust client-posted amounts: the server resolves prices from configured Price IDs / its own catalog; amounts or currency posted from the client are ignored.

**Webhooks.**

- Payment/subscription state updates only from signature-verified webhooks (Stripe signature header, PayPal verification API), never from client redirects.
- Handlers must be idempotent: store processed event IDs so a redelivered event has no double effect.

**No payment data anywhere else.**

- No PAN, CVC, full card numbers in logs, URLs, analytics or emails; no payment parameters in query strings; transactional emails carry status, not instrument details.
- TLS everywhere; encrypt sensitive fields at rest where feasible.
- Audit-log who/when for payment and subscription changes (without card data).

**DSE disclosure (Art. 13 DSGVO).**

- Name the payment recipients (Paddle/Stripe/PayPal), the categories of data shared, and the transfer tools per recipient.
- A blanket "Zahlungsdienstleister" without names is a finding.

**Retention and erasure.**

- Invoice and bookkeeping data must be kept for HGB/AO duties (exact periods: **[verify]** — 8 vs. 10 years depending on record type).
- Keep them separated from deleted user profiles rather than "erasing" the invoice.
- Export and erasure on request (Art. 15, 17 DSGVO): provider-side data is erased via the provider API where offered; legally required invoice data stays under the retention duty, separated from the deleted profile — document the reason (Art. 17 Abs. 3 lit. b DSGVO).

**Subscriptions: cancellation as easy as sign-up.**

- Consent-based processing must be withdrawable as easily as it was given (Art. 7 Abs. 3 DSGVO).
- Consumer Dauerschuldverhältnisse sold online need the § 312k BGB Kündigungsbutton and clear renewal terms.
- Handle failed payments (grace period + notice), access until period end, and provider-side cancellation (e.g. Stripe Customer Portal) — and keep the cancellation path as short as the sign-up path.
