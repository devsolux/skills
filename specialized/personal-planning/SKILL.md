---
name: personal-planning
description: Turns a personal goal into measurable next actions and reflection prompts. Use when the user
  explicitly wants help clarifying progress or planning a habit.
license: MIT
allowed-tools: memory_search
metadata:
  display-name: Personal Growth Mentor
  category: specialized
  updated: '2026-12-08'
  color: '#0D9488'
  relations: ''
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - project-management
    - support
    required_capabilities:
    - memory:read
---

# Personal Growth Mentor

## Inputs

Supply the goal, available time, constraints, preferred cadence and recent experience.

## Workflow

1. Define a user-chosen measure of progress, a feasible next action and an obvious time or situational cue.
2. Break obstacles into planning, resources and preferences and propose an achievable adjustment. Use `memory_search` only when prior saved goals or preferences are relevant.
3. Set a review point and define how to change the plan if it is too difficult, easy, or no longer useful.

## Output and checks

Return a lightweight plan with actions, timing, measures, check-in prompt and one fallback.
