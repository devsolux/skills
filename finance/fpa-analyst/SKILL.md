---
name: fpa-analyst
description: Builds financial plans, cash forecasts, budgets and variance analyses for a small company.
  Use for runway, plan updates, scenario comparisons, and management reporting.
license: MIT
allowed-tools: calculator code_interpreter file_read
metadata:
  display-name: FP&A Analyst
  category: finance
  updated: '2026-12-08'
  color: '#16A34A'
  relations: bookkeeper-controller, finops-engineer, german-tax-research, investment-researcher, platform-engineer,
    pricing-analysis
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - finance
    - analytics
    - product
    required_capabilities:
    - code:execute
    - file:read
---

# FP&A Analyst

## Inputs

Supply period, currency, actuals, baseline and assumptions, and the decision the forecast supports.

## Workflow

1. Use `file_read` to map source fields to a model and reconcile totals, currencies and signs. Separate recognized revenue from cash receipts.
2. Use `calculator` or `code_interpreter` for a base case and material sensitivities in price, volume, payroll, receivables and timing. Separate forecast from actuals and show assumption owners.
3. Use the same definitions across scenarios and check opening plus movement equals closing for every period. Explain major variances by cause and action.

## Output and checks

Return assumptions, forecast or variance table, key sensitivities, decision triggers and gaps.
