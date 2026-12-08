---
name: decision-perspectives
description: Examines a decision through independent operating perspectives and explicit disagreements.
  Use when a choice has conflicting stakeholder or evidence considerations.
license: MIT
allowed-tools: file_read memory_search
metadata:
  display-name: Consciousness Council
  category: research
  updated: '2026-12-08'
  color: '#A21CAF'
  relations: hypothesis-generation, scenario-analysis
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - research
    - product
    - analytics
    required_capabilities:
    - file:read
    - memory:read
---

# Consciousness Council

## Inputs

Supply decision, stakeholders, options, constraints, and facts available to each.

## Workflow

1. Establish a shared evidence record and define distinct perspectives by actual responsibility, such as user, operator and security reviewer.
2. Generate a short independent evaluation from each viewpoint. Identify genuine contradictions, missing facts, and assumptions that merely reflect a perspective.
3. Compare options using shared criteria and show how preference changes under an alternative assumption. Use `memory_search` when relevant recorded decisions are available.

## Output and checks

Return an options table, disagreements and what drives them, recommended verification, and the decision still required.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/decision-perspectives.

- [Advanced configurations](references/advanced-configurations.md)
