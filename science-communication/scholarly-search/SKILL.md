---
name: scholarly-search
description: Finds papers, preprints, and scholarly records via public search and metadata. Use for DOI
  lookups, reproducible queries, source discovery, and canonical links.
license: MIT
allowed-tools: file_read http_request web_search
metadata:
  display-name: Paper Lookup
  category: science-communication
  updated: '2026-12-08'
  color: '#0F766E'
  relations: citation-management, document-to-markdown, evidence-appraisal, evidence-web-search, literature-review,
    research-writing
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

# Paper Lookup

## Inputs

Supply research topic or identifier, date range, inclusion scope, output fields and access constraints.

## Workflow

1. Use `web_search` and `http_request` to find and verify records in publishers or public scholarly indexes. Record exact terms, filters and retrieval dates.
2. Deduplicate by DOI or stable identifiers and cross-check author, title, publication status, venue and links. Keep legitimate access controls and note gaps.
3. Distinguish title and abstract evidence from full text and verify whether each item meets the inclusion criteria.

## Output and checks

Return deduplicated records with links, source type, relevant scope, query log and limitations.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/scholarly-search.

- [Arxiv](references/arxiv.md)
- [Crossref](references/crossref.md)
- [Doaj](references/doaj.md)
- [Openalex](references/openalex.md)
- [Opencitations](references/opencitations.md)
- [Zenodo](references/zenodo.md)
