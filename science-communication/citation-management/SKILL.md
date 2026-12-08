---
name: citation-management
description: Validates and formats bibliographic records, identifiers and references. Use to deduplicate
  citations, check metadata, or plan a Zotero import or export.
license: MIT
allowed-tools: call_tool file_read find_tools http_request web_search
metadata:
  display-name: Citation Management
  category: science-communication
  updated: '2026-12-08'
  color: '#0F766E'
  relations: literature-review, research-writing, scholarly-search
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
    - tool:invoke
---

# Citation Management

## Inputs

Supply citation list or export, output style, identifiers, and authority to access any reference library.

## Workflow

1. Use `file_read` for local records and `web_search` or `http_request` for publisher and registry metadata. Identify DOI and publication version before reconciling author, title, venue and date.
2. Distinguish preprints, corrections, retractions and final publications. When connected, use `find_tools` and `call_tool` for library reads, or use supplied exports when unavailable.
3. Deduplicate by canonical identifier or strong metadata match. Validate required fields and style, and keep unresolved records clearly marked.

## Output and checks

Return the corrected bibliography or import draft and a ledger of changes, evidence and unresolved citations.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/citation-management.

- [Bibtex template](assets/bibtex_template.bib)
- [Citation checklist](assets/citation_checklist.md)
- [Bibtex formatting](references/bibtex_formatting.md)
- [Citation validation](references/citation_validation.md)
- [Exports](references/exports.md)
- [Metadata extraction](references/metadata_extraction.md)
