---
name: jira-workflow
description: Connects issues, branches, reviews and releases for traceable delivery. Use for Jira-linked
  Git work or status review from supplied tickets.
license: MIT
allowed-tools: call_tool file_read find_tools git_diff git_log git_status
metadata:
  display-name: Jira Workflow Steward
  category: project-management
  updated: '2026-12-08'
  color: '#EA580C'
  relations: project-delivery, sprint-prioritization
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - project-management
    - engineering
    - git
    required_capabilities:
    - file:read
    - tool:invoke
---

# Jira Workflow Steward

## Inputs

Supply tickets or export, repository, branch conventions, and expected release evidence.

## Workflow

1. Use `file_read` for supplied ticket material or `find_tools` and `call_tool` for configured issue access. Use supplied ticket details when no connector is available.
2. Use `git_status`, `git_log` and `git_diff` to map the issue to the actual work, commits and tests. Identify blocked or ambiguous acceptance criteria.
3. Draft the issue update or review description with evidence and next owner. Keep writes to the tracker within explicit scope.

## Output and checks

Return a traceable issue summary, review or release checklist and any unresolved dependency or validation.
