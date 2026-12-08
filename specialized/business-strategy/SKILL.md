---
name: business-strategy
description: Compares small-company business models, market entry, and growth options for a defined decision.
  Use for strategic analysis, investment of effort, or business cases.
license: MIT
allowed-tools: calculator file_read web_search
metadata:
  display-name: Business Strategist
  category: specialized
  updated: '2026-12-08'
  color: '#4F46E5'
  relations: chief-of-staff, implementation-planning, market-research, operations-manager, product-management
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - finance
    - product
    required_capabilities:
    - file:read
    - network:fetch
---

# Business Strategist

## Inputs

Supply company objective, options, constraints, timeline, market and existing evidence.

## Workflow

1. Use `file_read` for supplied facts and `web_search` for material market or competitor assumptions. Separate internal data from estimates.
2. Compare alternatives by customer value, cost, risk, feasibility, and what must be true. Use `calculator` for transparent unit economics or sensitivity values.
3. Make the trade-offs and decision owners explicit. Propose a small test that reduces the most consequential uncertainty.

## Output and checks

Return a decision memo with alternatives, assumptions, evidence, metrics, and the next decision threshold.
