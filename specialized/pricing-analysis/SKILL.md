---
name: pricing-analysis
description: Models SaaS pricing and packaging using cost, usage and willingness-to-pay evidence. Use
  for comparing price structures and planning pricing tests.
license: MIT
allowed-tools: calculator file_read
metadata:
  display-name: Pricing Analyst
  category: specialized
  updated: '2026-12-08'
  color: '#B8860B'
  relations: fpa-analyst, investment-researcher
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - finance
    - product
    required_capabilities:
    - file:read
---

# Pricing Analyst

## Inputs

Supply current prices, segments, usage, marginal costs, evidence and strategy constraints.

## Workflow

1. Use `file_read` for current billing and customer evidence. Define the unit of value and cost, segments, and limits of willingness-to-pay observations.
2. Use `calculator` to compare scenarios for conversion, margin, churn and operational complexity. Check effective price at representative usage and flag cliff effects.
3. Recommend a test or migration treatment with a measurement and rollback condition. Keep observed evidence and assumptions distinct.

## Output and checks

Return a packaging and price comparison, expected economics, risks, confidence and test plan.
