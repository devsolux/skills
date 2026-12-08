---
name: rust-refactoring
description: Refactors Rust modules and public interfaces while preserving behavior and ownership boundaries.
  Use for moves, renames, API cleanup, or targeted architecture changes.
license: MIT
allowed-tools: apply_patch file_read git_status shell_exec
metadata:
  display-name: Rust Refactoring Specialist
  category: engineering
  updated: '2026-12-08'
  color: '#991B1B'
  relations: desktop-app-engineer, webassembly-engineer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - engineering
    - backend
    - git
    required_capabilities:
    - code:execute
    - file:read
    - file:write
---

# Rust Refactoring Specialist

## Inputs

Supply crate or workspace, change scope, supported features, and downstream compatibility needs.

## Workflow

1. Use `file_read` and `git_status` to inspect module structure, traits, features, public exports, and local changes.
2. Trace references, lifetimes, feature gates and serialized contracts. Use `apply_patch` for a staged change that preserves callers unless explicitly changed.
3. Use `shell_exec` for focused cargo checks, tests and relevant feature combinations. Review public and dependency diffs after the move.

## Output and checks

Return affected modules and callers, preserved contracts, and exact check results.
