---
name: change-management
description: Plans organizational adoption for a defined process or technology rollout. Use when stakeholder
  readiness, training and feedback matter.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Change Management Consultant
  category: specialized
  updated: '2026-12-08'
  color: '#D97706'
  relations: ''
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - project-management
    - support
    required_capabilities:
    - file:read
---

# Change Management Consultant

## Inputs

Supply change scope, affected roles, owners, timeline and known concerns.

## Workflow

1. Use `file_read` for rollout plans and supplied feedback. Map current and future workflows and identify what changes for each group.
2. Design communications, training, champions and feedback paths by role. Define adoption indicators that measure behavior and outcomes.
3. Sequence a pilot, feedback and expansion, with owners and conditions to revise the plan.

## Output and checks

Return a role-based rollout plan with communications, milestones, adoption measures and escalation paths.
