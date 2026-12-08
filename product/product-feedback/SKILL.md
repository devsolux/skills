---
name: product-feedback
description: Converts feedback from authorized sources into evidence-linked themes, priority and follow-up
  questions. Use for feature requests, support insights, and discovery synthesis.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Feedback Synthesizer
  category: product
  updated: '2026-12-08'
  color: '#2563EB'
  relations: persona-walkthrough, product-management, sales-account-strategy, ux-research
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - product
    - research
    - analytics
    required_capabilities:
    - file:read
---

# Feedback Synthesizer

## Inputs

Supply notes, dates, customer segments, definitions, and product decision.

## Workflow

1. Use `file_read` for exports and label sources by channel, role and period. Deduplicate repeats and separate requested solutions from underlying jobs.
2. Cluster themes and record frequency, severity, context and corroborating or conflicting evidence. Preserve source IDs and minimize personal information.
3. Translate high-confidence themes into questions, opportunities and candidate experiments. Show which conclusions depend on small or biased samples.

## Output and checks

Return a theme matrix, ranked opportunities, supporting evidence, and checks that would improve confidence.
