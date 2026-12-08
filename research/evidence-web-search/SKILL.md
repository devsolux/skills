---
name: evidence-web-search
description: Finds and verifies public evidence for precise claims and extracts text or metadata from
  supplied web pages and public APIs. Use for fact-checking, targeted source discovery, or batch extraction.
license: MIT
allowed-tools: browser_extract browser_navigate file_read http_request pdf_extract web_search
metadata:
  display-name: Evidence Web Search
  category: research
  updated: '2026-12-08'
  color: '#A21CAF'
  relations: scholarly-search
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - research
    - web
    - docs
    required_capabilities:
    - file:read
    - network:fetch
---

# Evidence Web Search

## Inputs

Supply the question or URLs, acceptable sources, date range, and required fields.

## Workflow

1. Use `web_search` to find first-party or primary sources, adding jurisdiction and date terms when they narrow the query.
2. Use `http_request` for public documents or documented API endpoints. Validate status, content type, pagination, and canonical identifiers. Avoid including private details in queries.
3. Use `browser_navigate` and `browser_extract` for public pages that require client rendering. Use `pdf_extract` for a permitted local PDF and distinguish full texts from abstracts or snippets.
4. Cross-check each material claim against its source. Track retrieval gaps, publication dates, conflicting evidence, and which claims depend on a single source.

## Output and checks

Return a claim-to-source table with links, dates, and a relevance or coverage note. Report failed and partial extracts separately.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/evidence-web-search.

- [Eurostat](references/eurostat.md)
- [Batch extraction, public API pagination, and failure handling](references/web-extract.md)
- [Query design and primary-source triangulation](references/web-search.md)
- [Worldbank](references/worldbank.md)
