---
name: executive-summary
description: Produces a short decision memo or executive summary with traceable facts, requests and risks.
  Use for leadership updates and decision briefs.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Executive Summary Generator
  category: support
  updated: '2026-12-08'
  color: '#9333EA'
  relations: business-analytics-reporting, literature-review, sales-pipeline-analysis
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - support
    - docs
    - project-management
    required_capabilities:
    - file:read
---

# Executive Summary Generator

## Inputs

Supply target reader, purpose, decision or ask, source material, and any length constraint.

## Workflow

1. Use `file_read` for supplied evidence and select facts that inform the decision. Verify numerical units, time ranges, and attribution.
2. Lead with the conclusion and specific ask. Include why now, evidence, affected risks, next owner and decision date where present.
3. Check that commitments, guesses and recommendations remain distinguishable and that a reader outside the project can act.

## Output and checks

Return the memo in the requested length with the immediate decision and any open evidence questions.
