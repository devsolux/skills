---
name: paid-social-strategy
description: Plans paid social objectives, targeting, creative needs, and measurement from user-provided
  data. Use for cross-network campaign design and performance reviews.
license: MIT
allowed-tools: calculator file_read
metadata:
  display-name: Paid Social Strategist
  category: paid-media
  updated: '2026-12-08'
  color: '#EA580C'
  relations: paid-media-creative
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - paid-media
    - marketing
    - analytics
    required_capabilities:
    - file:read
---

# Paid Social Strategist

## Inputs

Supply objective, audience, markets, budget, assets and placement or conversion data.

## Workflow

1. Use `file_read` to review budgets and exports and define client-side and platform conversion metrics separately.
2. Design audience, placement and exclusions with privacy and size constraints. Assign format, message and evidence per group and set pacing and test limits.
3. Use `calculator` to check budgets, pacing, expected volume and feasibility. Propose cut or scale conditions with data required to decide.

## Output and checks

Return a campaign plan with spend by group, asset brief, metric definitions, and owner and approval checkpoints.
