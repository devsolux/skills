---
name: seo
description: Diagnoses technical and content issues affecting organic search. Use for indexability, migration
  review, content briefs, or search performance.
license: MIT
allowed-tools: browser_extract browser_navigate http_request web_search
metadata:
  display-name: SEO Specialist
  category: marketing
  updated: '2026-12-08'
  color: '#4285F4'
  relations: agentic-search-optimizer, answer-engine-optimization, landing-page, ppc-strategy
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - marketing
    - web
    - growth
    required_capabilities:
    - network:fetch
---

# SEO Specialist

## Inputs

Supply site scope, target queries and locales, known crawl issues, and relevant exports.

## Workflow

1. Use `http_request` to inspect status, canonical links and public crawl instructions. Use `browser_navigate` and `browser_extract` for rendered headings and internal links.
2. Use `web_search` to compare official guidance and the apparent search intent. Check redirects, duplicate routes, structured data and migration coverage.
3. Rank changes by scope and observable impact. Check localized equivalents and define how search and crawl data will confirm the result.

## Output and checks

Return prioritized findings with URLs, supporting evidence, fixes and validation steps.
