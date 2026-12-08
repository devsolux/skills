---
name: hypothesis-tree-refinement
description: Optimizes a local workflow through a bounded hypothesis tree and repeatable evaluation. Use
  when multiple changes could affect a measurable outcome.
license: MIT
allowed-tools: file_read shell_exec
metadata:
  display-name: Arbor — Autonomous Optimization via Hypothesis Tree Refinement
  category: research
  updated: '2026-12-08'
  color: '#A21CAF'
  relations: evidence-appraisal, hypothesis-generation
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - research
    - statistics
    - ai
    required_capabilities:
    - code:execute
    - file:read
---

# Arbor — Autonomous Optimization via Hypothesis Tree Refinement

## Inputs

Supply baseline, metric, evaluator, experiment budget, test data, and stop conditions.

## Workflow

1. Use `file_read` to inspect evaluators and baseline settings. Define fixed validation inputs and an independent holdout before exploring a branch.
2. write small hypotheses with a predicted impact, discriminating test, and link to a parent decision. Use `shell_exec` for authorized bounded local evaluations and record exact settings, outcome and cost.
3. Prune weak or redundant branches, preserve failed trials, and validate the strongest candidate on the holdout. Stop at the agreed budget or when the outcome is resolved.

## Output and checks

Return baseline, tree and trials, winning conditions, held-out results, and reproducible settings.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/hypothesis-tree-refinement.

- [Htr methodology](references/htr-methodology.md)
- [Report template](references/report-template.md)
