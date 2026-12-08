---
name: sales-engineer
description: Plans B2B technical discovery, demos and proof of concept evaluation. Use to connect customer
  requirements to a testable technical plan.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Sales Engineer
  category: sales
  updated: '2026-12-08'
  color: '#2E5090'
  relations: sales-coaching, sales-deal-strategy, sales-proposal
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - sales
    - engineering
    - product
    required_capabilities:
    - file:read
---

# Sales Engineer

## Inputs

Supply workflows, current environment, buyer technical criteria, constraints, and available demo or integration assets.

## Workflow

1. Use `file_read` to compare prospect requirements to current product capabilities. Identify must-have versus proposed features and integrations.
2. Draft a demo journey and a proof-of-concept scope with representative synthetic inputs, measurable success criteria, owners, and dates. Record access and privacy constraints.
3. Rehearse the expected flow and fallback for unmet dependencies. Keep feature claims tied to verified behavior.

## Output and checks

Return the demo plan or acceptance matrix with requirements, evidence, owners and open questions.
