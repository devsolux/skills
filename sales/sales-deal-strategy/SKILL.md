---
name: sales-deal-strategy
description: Qualifies complex B2B opportunities and documents decision process, risks, stakeholders and
  next actions. Use for opportunity reviews and win plans.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Deal Strategist
  category: sales
  updated: '2026-12-08'
  color: '#1B4D3E'
  relations: sales-account-strategy, sales-engineer, sales-pipeline-analysis, sales-proposal
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - sales
    - analytics
    - product
    required_capabilities:
    - file:read
---

# Deal Strategist

## Inputs

Supply offer, stage, account and buyer evidence, constraints, deadlines and competition if known.

## Workflow

1. Use `file_read` to extract verified and inferred deal facts. Map problem, business impact, decision criteria, authority and procurement path.
2. Identify gaps, untested champions, blockers and alternative buyers. Define actionable discovery questions and an exit condition for each stage.
3. Construct a mutual plan from dates and owners only where supported, and record confidence on major dependencies.

## Output and checks

Return a qualification matrix, risks with evidence, questions for the next conversation, and prioritized actions.
