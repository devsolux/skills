---
name: evidence-appraisal
description: Evaluates the quality of evidence supporting a supplied claim. Use for study validity, statistical
  interpretation, contradictory findings, or evidence grading.
license: MIT
allowed-tools: file_read pdf_extract web_search
metadata:
  display-name: Scientific Critical Thinking
  category: research
  updated: '2026-12-08'
  color: '#A21CAF'
  relations: hypothesis-generation, hypothesis-tree-refinement, literature-review, manuscript-review,
    scholarly-search
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - research
    - statistics
    - analytics
    required_capabilities:
    - file:read
    - network:fetch
---

# Scientific Critical Thinking

## Inputs

Supply the exact claim, sources or links, required population and context, and intended use.

## Workflow

1. Use `file_read`, `pdf_extract`, or `web_search` as appropriate to retrieve supporting sources. Separate study design, measurements, and reported results from authors' interpretation.
2. Check population and sampling, bias, confounding, comparisons, multiplicity, and uncertainty. Distinguish realistic threats from speculative limitations.
3. Use directness, replication, and evidence quality to weight conflicting results. Identify what new observation would materially change the conclusion.

## Output and checks

Return a claim-by-claim evidence matrix, confidence rationale, gaps and a calibrated summary.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/evidence-appraisal.

- [Common biases](references/common_biases.md)
- [Evidence hierarchy](references/evidence_hierarchy.md)
- [Review sources](references/review_sources.md)
- [Statistical pitfalls](references/statistical_pitfalls.md)
