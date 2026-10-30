## Optional: payment providers (only if the project uses them)

Skip this section entirely if the project processes no payments.

If payments are planned but no provider is chosen yet, keep an open row in the vendor register and close it before go-live — the role classification below only works per concrete provider.

Payments pull third parties into the data-flow map, and their roles differ — classify before you contract:

- **Paddle** — Merchant of Record: Paddle is the contractual seller and a separate Verantwortlicher; typically no AVV as mere processor, but DSE disclosure and a case-by-case Widerruf/Impressum/AGB check.
- **Stripe** — PSP/Auftragsverarbeiter: AVV/DPA available from Stripe, sub-processor list published; Elements/Checkout keep card data off the merchant's systems.
- **PayPal** — mixed role: controller for its own payment services (its own DSE governs); merchant-side processing/AVV scope is limited — verify what applies to the concrete integration.

Open [`references/payment-prozessoren.md`](#resource-6886bb252e86c27e) before you answer any payment question — it holds the per-provider role classification, data flows, transfer basis and checkout/consent notes.

Read it per concrete provider in the project, not per brand name; "verify with current provider docs" marks the points the provider can change unilaterally.

Minimum checks once a provider is in the project:

- **DSE (Art. 13 DSGVO):** name each payment provider as recipient with its role (separate Verantwortlicher vs. Auftragsverarbeiter) and the categories of data shared — "Zahlungsdienstleister" without names is a finding.
- **Hosted checkout only:** card data must never transit or persist on merchant systems (PCI-DSS); secret keys stay server-side in env vars; webhook handlers verify signatures and are idempotent; amounts are resolved server-side from configured Price IDs.
- **Transfer tool per provider verified:** SCCs and/or EU-US Data Privacy Framework status checked in the *current* provider docs, documented per entity in the VVT (Art. 30 Abs. 1 lit. e DSGVO), with the third-country scope actually listed.

Two habits keep the vendor register honest:

- record the DPA/AVV version and date per provider — they change silently, and a stale entry is worse than none;
- split retention — invoice data kept for HGB/AO duties (exact periods **[verify]**) separated from deleted user profiles, with provider-side erasure run through the provider API where offered (Art. 17 DSGVO).

For subscriptions, cancellation must stay as easy as sign-up (Art. 7 Abs. 3 DSGVO; § 312k BGB Kündigungsbutton for consumer Dauerschuldverhältnisse), with failed-payment handling and access until period end.
