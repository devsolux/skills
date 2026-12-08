---
name: persona-walkthrough
description: Walks a supplied web journey from a defined persona's perspective to identify likely usability
  and conversion friction. Use for a targeted cognitive walkthrough.
license: MIT
allowed-tools: browser_navigate browser_screenshot
metadata:
  display-name: Persona Walkthrough Specialist
  category: design
  updated: '2026-12-08'
  color: '#10B981'
  relations: landing-page, product-feedback, ux-research
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - design
    - product
    - accessibility
    required_capabilities:
    - network:fetch
---

# Persona Walkthrough Specialist

## Inputs

Supply the page or screenshots, persona evidence, entry point, goal, and success criteria.

## Workflow

1. Use `browser_navigate` and `browser_screenshot` for an approved site, or work from the provided sequence. Log what is observable at each step and keep inferred reactions separate.
2. At each transition record the expected cue, observed cue, possible hesitation, and recovery action. Check common alternative paths and mobile constraints.
3. Rank hypotheses by task impact and identify the observation needed to confirm each important one.

## Output and checks

Return per-step observations and hypotheses, the three highest-impact issues, and a concrete way to validate each.
