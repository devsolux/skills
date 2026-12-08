---
name: german-tax-research
description: Organizes German and EU tax questions and verifies official sources for a small software
  business. Use for VAT, documentation, or accountant briefings.
license: MIT
allowed-tools: calculator file_read web_search
metadata:
  display-name: German Tax Research
  category: finance
  updated: '2026-12-08'
  color: '#16A34A'
  relations: bookkeeper-controller, fpa-analyst
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - finance
    - compliance
    - research
    required_capabilities:
    - file:read
    - network:fetch
---

# German Tax Research

## Inputs

Supply entity type, residence, period, transaction facts, and the specific tax question.

## Workflow

1. Use `file_read` to inspect supplied contracts or invoice examples and build a facts and assumptions list. Identify jurisdiction, dates, counterparty and tax treatment questions.
2. Use `web_search` for current official tax law, ministry, authority or court material. Confirm the effective date and cite the controlling provision or guidance.
3. Show alternative treatments and the facts that would distinguish them. Use `calculator` for illustrative calculations with transparent assumptions.

## Output and checks

Return a sourced issue brief and an evidence checklist for an accountant, with dates, uncertainties and explicit treatment assumptions.
