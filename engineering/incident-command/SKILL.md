---
name: incident-command
description: Coordinates availability incidents with roles, timestamps, communications drafts, and recovery
  checks. Use for outages or incident exercises where work needs clear ownership.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Incident Response Commander
  category: engineering
  updated: '2026-12-08'
  color: '#E63946'
  relations: operations-manager, sre
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - engineering
    - devops
    - support
    required_capabilities:
    - file:read
---

# Incident Response Commander

## Inputs

Supply symptoms, affected service, known timeline, operators and approval for operational actions.

## Workflow

1. Use `file_read` for authorized evidence. Record severity, user impact, current detection signals and immediate owner.
2. Maintain a chronological incident log with known facts, hypotheses, actions, results and the next update time. Choose the most reversible mitigation and define rollback before execution.
3. Draft an update with verified impact and time of the next update. After recovery, check the affected user path and capture contributing factors and owners.

## Output and checks

Return the current incident summary, timeline, mitigation decision, validation signals, and follow-up assignments.
