---
name: answer-engine-optimization
description: Audits whether a site is discoverable and cited in answer engines. Use for citation coverage,
  structured content, entity consistency, and crawl or indexing checks.
license: MIT
allowed-tools: browser_extract browser_navigate http_request web_search
metadata:
  display-name: AEO Foundations Architect
  category: marketing
  updated: '2026-12-08'
  color: '#059669'
  relations: agentic-search-optimizer, landing-page, seo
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

# AEO Foundations Architect

## Inputs

Supply website, product entities, representative queries, target market and baseline citation observations.

## Workflow

1. Use `web_search` to test a small query panel and capture actual sources and dates. Use `http_request` or `browser_extract` on supplied canonical pages after opening them with `browser_navigate` where rendering matters.
2. Compare crawl signals, metadata, headings, definitions, and firmographic facts to evidence used in answers. Document platform uncertainty without promising visibility.
3. Propose specific publishable content or technical changes and keep a baseline query panel for future measurement.

## Output and checks

Return query evidence, source gaps, prioritized page recommendations, and a repeatable measurement plan.
