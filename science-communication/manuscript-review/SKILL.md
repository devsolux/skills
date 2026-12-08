---
name: manuscript-review
description: Reviews an authorized manuscript or technical study for evidence, methods and presentation.
  Use when preparing an editorial or peer-review draft.
license: MIT
allowed-tools: file_read pdf_extract
metadata:
  display-name: Peer Review
  category: science-communication
  updated: '2026-12-08'
  color: '#0F766E'
  relations: evidence-appraisal, research-writing
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - science-communication
    - research
    - statistics
    required_capabilities:
    - file:read
---

# Peer Review

## Inputs

Supply manuscript and available appendices, venue criteria if known, review remit, and confidentiality constraints.

## Workflow

1. Use `file_read` or `pdf_extract` on the authorized materials. Map key claims to supporting evidence, reported scope, statistical analysis, and known missing information.
2. Assess study design, reporting and interpretability. Separate serious flaws from clarity improvements and give specific locations and constructive requests.
3. Check for inconsistency across text, figures, numbering and conclusions. Keep unpublished content local unless authorized for external processing.

## Output and checks

Return a review summary, major and minor findings with evidence and priorities, and unresolved items for editor or authors.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/manuscript-review.

- [Claim evidence matrix template](assets/claim_evidence_matrix_template.csv)
- [Reporting checklist template](assets/reporting_checklist_template.csv)
- [Review scaffold template](assets/review_scaffold_template.md)
- [Common issues](references/common_issues.md)
- [Ethical review practice](references/ethical_review_practice.md)
- [Reporting standards](references/reporting_standards.md)
