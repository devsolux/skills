---
name: scenario-analysis
description: Compares plausible future scenarios and decision triggers under uncertainty. Use for research
  plans, business contingencies, and adverse or favorable changes.
license: MIT
allowed-tools: calculator file_read
metadata:
  display-name: What-If Oracle — Research Scenario Planning
  category: research
  updated: '2026-12-08'
  color: '#A21CAF'
  relations: decision-perspectives, hypothesis-generation
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - research
    - analytics
    - project-management
    required_capabilities:
    - file:read
---

# What-If Oracle — Research Scenario Planning

## Inputs

Supply baseline, decision horizon, plausible drivers, constraints, and data.

## Workflow

1. Use `file_read` to capture baseline assumptions and identify independent and linked drivers. Create a reference, favorable and adverse case using explicit changes.
2. Use `calculator` to compare effects on the decision and test thresholds, constraints and interacting assumptions. Avoid invented probabilities without evidence.
3. State the trigger for each response and what can be done now. Identify signals, owner, and review date.

## Output and checks

Return scenario outcomes, uncertainty and sensitivity, triggers and a small set of reversible actions.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/scenario-analysis.

- [Scenario templates](references/scenario-templates.md)
