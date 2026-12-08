---
name: workflow-architect
description: Maps business and agent workflows as states, branches, recovery, and owner handoffs. Use
  to design a process a person or agent can execute and verify.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Workflow Architect
  category: specialized
  updated: '2026-12-08'
  color: '#EA580C'
  relations: automation-governance, operations-manager
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - automation
    - architecture
    required_capabilities:
    - file:read
---

# Workflow Architect

## Inputs

Supply workflow goal, triggers, actors, systems, inputs and outputs, and known failure cases.

## Workflow

1. Use `file_read` to verify current process and identify entry points, happy path, exit and approval conditions.
2. Specify branches for invalid inputs, timeouts, retries and partial completion, with an owner and observable state for each. Model idempotency and escalation where effects can repeat.
3. Walk representative scenarios against the map. Define how to prove a transition occurred and which actions require explicit authorization.

## Output and checks

Return a workflow map, state and transition table, open constraints and concrete acceptance checks.
