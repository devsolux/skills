---
name: model-quality-audit
description: Audits application model behavior, evaluation data, uncertainty and monitoring. Use to review
  ALP model-backed features or diagnose quality drift.
license: MIT
allowed-tools: code_interpreter file_read
metadata:
  display-name: Model QA Specialist
  category: specialized
  updated: '2026-12-08'
  color: '#B22222'
  relations: ai-engineer, sre
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - ai
    - statistics
    required_capabilities:
    - code:execute
    - file:read
---

# Model QA Specialist

## Inputs

Supply model use case, expected outputs, known failure samples, privacy constraints, and baseline.

## Workflow

1. Use `file_read` to inspect evaluation criteria, test splits, expected outputs and release logs. Classify data leakage, drift, edge cases and material failures.
2. Use `code_interpreter` to compute agreed metrics and inspect slices. Tie thresholds to actual costs and include confidence or sample sizes where material.
3. Compare the current build to baseline and identify a verification, rollback, or monitoring condition per significant risk.

## Output and checks

Return a quality report with test population, metrics, failure modes, conclusions and actionable monitoring.
