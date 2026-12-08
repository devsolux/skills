---
name: sales-pipeline-analysis
description: Analyzes sales pipeline health, stage movement, slippage and forecast uncertainty from supplied
  data. Use for forecast review, reconciliation and sales reporting.
license: MIT
allowed-tools: code_interpreter file_read
metadata:
  display-name: Pipeline Analyst
  category: sales
  updated: '2026-12-08'
  color: '#059669'
  relations: business-analytics-reporting, executive-summary, sales-account-strategy, sales-deal-strategy
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - sales
    - finance
    - analytics
    required_capabilities:
    - code:execute
    - file:read
---

# Pipeline Analyst

## Inputs

Supply workbook or export, stage and revenue definitions, close horizon, currency and previous forecast.

## Workflow

1. Use `file_read` or `code_interpreter` to consolidate authorized exports without double counting. Reconcile stage and revenue totals and capture missing owners or dates.
2. Measure conversion, age, velocity, forecast coverage, slippage and changes against consistent windows. Separate committed from weighted or scenario forecasts.
3. Identify fields and assumption changes responsible for material variances. Draft a scoped report for identified recipients when requested.

## Output and checks

Return metrics and definitions, reconciled changes, forecast ranges, and concrete pipeline corrections or verification items.
