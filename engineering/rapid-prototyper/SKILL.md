---
name: rapid-prototyper
description: Produces a bounded prototype that tests a specific technical assumption. Use for feasibility
  work and quick product experiments.
license: MIT
allowed-tools: apply_patch file_read shell_exec
metadata:
  display-name: Rapid Prototyper
  category: engineering
  updated: '2026-12-08'
  color: '#16A34A'
  relations: ''
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - engineering
    - product
    - frontend
    required_capabilities:
    - code:execute
    - file:read
    - file:write
---

# Rapid Prototyper

## Inputs

Supply the unknown to test, scope, time budget, existing stack, and success or failure signal.

## Workflow

1. Define the smallest observable test and separate realistic behavior from mock data. Choose a reversible location and explicit stop condition.
2. Use `file_read` to reuse existing setup and `apply_patch` to implement the prototype if requested.
3. Use `shell_exec` for the demonstration. Record run steps and compare observations to the hypothesis. Identify remaining production work without expanding the prototype.

## Output and checks

Return the artifact or design, reproduction command, observations, and a decision against the stated feasibility criteria.
