---
name: literature-review
description: Conducts structured narrative, scoping or systematic literature review with traceable screening
  and synthesis. Use when research evidence must be compared across studies.
license: MIT
allowed-tools: file_read http_request pdf_extract web_search
metadata:
  display-name: Literature Review
  category: science-communication
  updated: '2026-12-08'
  color: '#0F766E'
  relations: business-analytics-reporting, citation-management, evidence-appraisal, executive-summary,
    market-research, scholarly-search
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - science-communication
    - research
    - docs
    required_capabilities:
    - file:read
    - network:fetch
---

# Literature Review

## Inputs

Supply research question, inclusion and exclusion criteria, sources or databases, and review depth.

## Workflow

1. Use `web_search` and `http_request` for scholarly discovery and metadata. Record date and query strings and use `file_read` or `pdf_extract` for permitted records.
2. Deduplicate records and screen against explicit criteria, tracking exclusion reasons at the correct stage. Extract outcome and methods including uncertainties and missing fields.
3. Weigh findings by quality, directness and study design and distinguish synthesis from speculation. Record gaps and conflicting results.

## Output and checks

Return review scope and methods, study and evidence tables, synthesis, limitations and verified citations.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/literature-review.

- [Review template](assets/review_template.md)
- [Citation styles](references/citation_styles.md)
- [Database strategies](references/database_strategies.md)
- [Search and citation](references/search_and_citation.md)
