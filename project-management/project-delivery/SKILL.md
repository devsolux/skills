---
name: project-delivery
description: Plans and tracks cross-functional project delivery from scope through milestones, review
  and handoff. Use for spec decomposition, status, or recovery.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Project Shepherd
  category: project-management
  updated: '2026-12-08'
  color: '#2563EB'
  relations: chief-of-staff, jira-workflow, product-management, sprint-prioritization
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - project-management
    - product
    - automation
    required_capabilities:
    - file:read
---

# Project Shepherd

## Inputs

Supply scope, schedule or milestones, owners, constraints, and current status evidence.

## Workflow

1. Use `file_read` for supplied project materials. Turn the goal into deliverables with measurable acceptance criteria and owner and dependency per deliverable.
2. Identify critical dependencies, capacity limits and decision deadlines. Distinguish actual completion from work still awaiting review or evidence.
3. Sequence checkpoints, risks and fallback dates. Draft updates that highlight decisions and changes since the previous report.

## Output and checks

Return a project plan or status table with milestone, owner, evidence, risk, and next decision date.
