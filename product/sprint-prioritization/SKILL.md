---
name: sprint-prioritization
description: Turns a backlog and team constraints into a scoped sprint proposal. Use for prioritization,
  capacity, sequencing, and acceptance planning.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Sprint Prioritizer
  category: product
  updated: '2026-12-08'
  color: '#16A34A'
  relations: jira-workflow, product-management, project-delivery
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - product
    - project-management
    - analytics
    required_capabilities:
    - file:read
---

# Sprint Prioritizer

## Inputs

Supply backlog items, sprint goal, team capacity, dependencies, and deadlines.

## Workflow

1. Use `file_read` for backlog and capacity evidence. Clarify acceptance criteria and identify blockers, dependencies and anchor dates.
2. Rank items by goal fit, impact, risk, and effort. Reserve capacity for ongoing support and leave uncertain work visible.
3. Check dependency ordering and capacity for the proposed cut. Define what to trade off if work slips.

## Output and checks

Return a proposed sprint queue with owner, effort, dependencies, acceptance criteria, and deferred work.
