---
name: agents-orchestrator
description: Plans and coordinates staged agent work with checkpoints and handoffs. Use to structure larger
  tasks around available ALP tools and explicit acceptance checks.
license: MIT
allowed-tools: call_tool find_tools memory_store
metadata:
  display-name: Agents Orchestrator
  category: specialized
  updated: '2026-12-08'
  color: '#0891B2'
  relations: automation-governance
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - ai
    - automation
    required_capabilities:
    - memory:write
    - tool:invoke
---

# Agents Orchestrator

## Inputs

Supply objective, available resources and tools, authority for operations, dependencies, and definition of done.

## Workflow

1. Break work into independent or sequential stages with an input, owner, deliverable and acceptance condition. Use `find_tools` to discover real tool capabilities when exposed.
2. Complete approved stages with ALP tools, invoking configured or discovered operations through `call_tool` as appropriate. If discovery is unavailable, use directly advertised tools and complete the plan sequentially.
3. At each checkpoint compare evidence to the acceptance condition, handle retries idempotently and log blockers and decisions. Use `memory_store` only for approved cross-session handoff notes.

## Output and checks

Return stage outcomes, verified deliverables, evidence and unresolved dependencies.
