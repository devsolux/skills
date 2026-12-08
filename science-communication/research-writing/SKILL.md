---
name: research-writing
description: Drafts or revises research reports and manuscripts with traceable claims and reporting checks.
  Use for outlines, summaries, sections or substantive editing.
license: MIT
allowed-tools: file_read file_write
metadata:
  display-name: Scientific Writing
  category: science-communication
  updated: '2026-12-08'
  color: '#0F766E'
  relations: citation-management, manuscript-review, scholarly-search
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - science-communication
    - research
    - docs
    required_capabilities:
    - file:read
    - file:write
---

# Scientific Writing

## Inputs

Supply study purpose, evidence and methods, intended audience or venue, and required content.

## Workflow

1. Use `file_read` for source material. Outline the narrative around verified evidence and record which claim belongs in methods, results or discussion.
2. Draft claims at the support level their evidence permits. Keep observed values distinct from interpretation and cite original sources and data where authorized.
3. Verify labels, dates, units, numerical consistency, citations and authorship facts. Use `file_write` only when asked to create a deliverable.

## Output and checks

Return the draft, claim or source ledger where warranted, and explicit missing evidence or verification items.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/research-writing.

- [Claim evidence template](assets/claim_evidence_template.csv)
- [Manuscript scaffold](assets/manuscript_scaffold.md)
- [Authorship ai confidentiality](references/authorship_ai_confidentiality.md)
- [Citation styles](references/citation_styles.md)
