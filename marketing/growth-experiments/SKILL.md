---
name: growth-experiments
description: Prioritizes small-company acquisition and activation experiments. Use when choosing tests
  or interpreting funnel results.
license: MIT
allowed-tools: calculator file_read
metadata:
  display-name: Growth Hacker
  category: marketing
  updated: '2026-12-08'
  color: '#16A34A'
  relations: app-store-optimization, business-analytics-reporting, conversion-tracking, email-marketing,
    sales-offer-design
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - marketing
    - analytics
    - growth
    required_capabilities:
    - file:read
---

# Growth Hacker

## Inputs

Supply funnel baseline with time window, target segment, acquisition constraints, channel costs, and decision.

## Workflow

1. Use `file_read` to check event definitions and funnel data. Select the most specific measurable bottleneck and note tracking gaps.
2. Define hypothesis, leading indicator, primary metric, guardrails, owner, effort, duration and stop rule. Use `calculator` to sanity-check volume and costs.
3. Compare alternatives against impact and uncertainty. Separate evidence-supported improvement from artifacts of seasonality, exposure or selection.

## Output and checks

Return a ranked backlog and a one-page design for the strongest experiment with interpretation rules.
