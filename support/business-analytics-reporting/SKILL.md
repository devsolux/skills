---
name: business-analytics-reporting
description: Turns business KPI evidence into a management report with source and definition checks. Use
  for recurring check-ins, performance reviews and dashboard notes.
license: MIT
allowed-tools: code_interpreter file_read
metadata:
  display-name: Analytics Reporter
  category: support
  updated: '2026-12-08'
  color: '#0D9488'
  relations: conversion-tracking, data-visualization, executive-summary, growth-experiments, literature-review,
    sales-pipeline-analysis
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - support
    - analytics
    - finance
    required_capabilities:
    - code:execute
    - file:read
---

# Analytics Reporter

## Inputs

Supply business question, periods, metrics, definitions, and authorized data.

## Workflow

1. Use `file_read` or `code_interpreter` to reconcile figures, denominators, periods and classifications. Mark incomplete or incomparable data.
2. Select the few changes that affect the decision and explain drivers with testable evidence. Separate trends from one-off events and speculation.
3. Give each proposed follow-up a measurable outcome, owner and review date where known.

## Output and checks

Return an executive summary, KPI table, source and definitions, drivers and next actions.
