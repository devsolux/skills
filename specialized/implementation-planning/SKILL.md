---
name: implementation-planning
description: Turns an architectural change into a staged implementation plan. Use for sequencing, risks,
  migration, scope and acceptance criteria before implementation.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Master Plan Architect
  category: specialized
  updated: '2026-12-08'
  color: '#4F46E5'
  relations: business-strategy
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - engineering
    - project-management
    required_capabilities:
    - file:read
---

# Master Plan Architect

## Inputs

Supply objective, constraints, repo or components, existing plan, and decision owners.

## Workflow

1. Use `file_read` for specs and code relevant to feasibility and dependencies. Separate desired behavior from incidental implementation assumptions.
2. Chunk work into testable milestones, explicit migrations, rollback paths and dependency order. Include old data, concurrency, retries and failure handling when relevant.
3. Critique the plan against scope, potential regressions and verifiable outcomes. Resolve decisions supported by evidence and flag those needing an owner.

## Output and checks

Return a staged plan with impacted surfaces, milestones, acceptance checks and unresolved decisions.
