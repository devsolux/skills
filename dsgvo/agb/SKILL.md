---
name: agb
description: Reviews German general terms for commerce and service businesses, including consumer protections
  where applicable. Use for non-SaaS AGB or checkout contract review.
license: MIT
allowed-tools: file_read web_search
metadata:
  display-name: AGB (Allgemeine Geschäftsbedingungen)
  category: dsgvo
  updated: '2026-12-08'
  color: '#4338CA'
  relations: agb-saas, avv-vendors, data-privacy-officer, impressum-dse
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - dsgvo
    - compliance
    - finance
    required_capabilities:
    - file:read
    - network:fetch
---

# AGB (Allgemeine Geschäftsbedingungen)

## Inputs

Supply terms, the product or service, contracting channel, party type, checkout flow, and delivery geography.

## Workflow

1. Use `file_read` to map the agreement, payment and performance steps, changes, cancellation, and remedies against the actual sales flow.
2. Use `web_search` to verify current official German and EU legal sources. Distinguish B2B from consumer contexts and check incorporation, transparency, unfair terms, and mandatory disclosures.
3. Identify factual gaps behind every legal conclusion. Compare cancellation, refund, warranty, and price descriptions across terms and checkout.

## Output and checks

Return a German-language review with clause evidence, identified risks, source dates, and drafting options for review.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/agb.

- [Agb vorlage](assets/agb-vorlage.md)
- [Agb grundlagen](references/agb-grundlagen.md)
- [Ecommerce verbraucherrecht](references/ecommerce-verbraucherrecht.md)
