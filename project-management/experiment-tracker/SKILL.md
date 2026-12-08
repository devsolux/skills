---
name: experiment-tracker
description: Maintains an experiment register from hypothesis through result and rollout decision. Use
  for A/B tests, feature trials, and retrospective experiment review.
license: MIT
allowed-tools: calculator file_read
metadata:
  display-name: Experiment Tracker
  category: project-management
  updated: '2026-12-08'
  color: '#9333EA'
  relations: experimental-design, product-management
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - project-management
    - product
    - statistics
    required_capabilities:
    - file:read
---

# Experiment Tracker

## Inputs

Supply experiment goal, baseline, population, dates, variations, metrics and available results.

## Workflow

1. Use `file_read` to review the plan and data definition. Record owner, hypothesis, eligible units, assignment, decision threshold and guardrails before interpreting results.
2. Use `calculator` to reconcile counts and denominators. Check missing exposures, experiment overlap and selective metric reporting.
3. Record material departures from the plan, uncertainty, and decision ownership. Distinguish stopping, repeating and scaling.

## Output and checks

Return a dated experiment entry with evidence, checks, outcome, and recommended next decision.
