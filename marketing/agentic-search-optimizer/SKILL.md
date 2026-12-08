---
name: agentic-search-optimizer
description: Reviews whether public site tasks are discoverable and usable by tool-capable assistants.
  Use to audit navigation, machine-readable actions, and browser tool integration readiness.
license: MIT
allowed-tools: browser_axtree browser_navigate file_read
metadata:
  display-name: Agentic Search Optimizer
  category: marketing
  updated: '2026-12-08'
  color: '#0891B2'
  relations: answer-engine-optimization, seo
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - marketing
    - web
    - accessibility
    required_capabilities:
    - file:read
    - network:fetch
---

# Agentic Search Optimizer

## Inputs

Supply authorized public or local site, representative tasks, supported clients, and permission scope.

## Workflow

1. Use `browser_navigate` and `browser_axtree` to follow representative flows by accessible labels. Record where semantics, state, or error reporting make completion ambiguous.
2. Use `file_read` when source is available to inspect published action contracts, validation and confirmation boundaries. Map each action to its human goal and check that public discovery exposes appropriate information only.
3. Prioritize fixes by completion impact and propose a validation script or manual checklist that avoids live submissions.

## Output and checks

Return task coverage, evidence, contract and accessibility issues, and ranked fixes and checks.
