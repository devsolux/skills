---
name: market-research
description: Produces source-traceable market sizing, competitor analysis, and forecasts. Use for entry
  decisions, market briefs, and assumption-driven scenarios.
license: MIT
allowed-tools: calculator file_read web_search
metadata:
  display-name: Market Research Reports
  category: research
  updated: '2026-12-08'
  color: '#A21CAF'
  relations: business-strategy, literature-review, product-management
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - research
    - sales
    - analytics
    required_capabilities:
    - file:read
    - network:fetch
---

# Market Research Reports

## Inputs

Supply market, buyers, geography, time base, currency, intended decision and data constraints.

## Workflow

1. Use `web_search` for primary datasets and filings, including official German and EU sources when applicable. Use `file_read` for supplied evidence. Maintain claim and source ledgers with dates and definitions.
2. Define segments and units before estimating demand. Use `calculator` for independent top-down and bottom-up estimates, price and volume breakdowns, and ranges for uncertain inputs.
3. Compare competing sources, address overlap and incompatible market definitions, and vary material assumptions. Mark estimates separately from observed values.

## Output and checks

Return the market definition, evidence-backed sizing and competitors, scenarios, gaps, and citations for each important claim.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/market-research.

- [Claims ledger template](assets/claims_ledger_template.csv)
- [Competitor feature matrix template](assets/competitor_feature_matrix_template.csv)
- [Source ledger template](assets/source_ledger_template.csv)
- [Data analysis patterns](references/data_analysis_patterns.md)
- [Evidence model](references/evidence_model.md)
