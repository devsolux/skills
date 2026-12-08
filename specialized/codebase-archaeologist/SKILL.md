---
name: codebase-archaeologist
description: Traces a codebase's entry points, history, and drift between behavior and documentation.
  Use for onboarding, unexplained regressions, or inherited repositories.
license: MIT
allowed-tools: file_read git_diff git_log git_status shell_exec
metadata:
  display-name: Codebase Archaeologist
  category: specialized
  updated: '2026-12-08'
  color: '#D97706'
  relations: lsp-index-engineer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - engineering
    - git
    required_capabilities:
    - code:execute
    - file:read
---

# Codebase Archaeologist

## Inputs

Supply repository, target behavior or area, revision window and working-tree constraints.

## Workflow

1. Use `git_status`, `git_log` and `git_diff` to establish active work and relevant history. Use `shell_exec` for local file search if needed.
2. Use `file_read` to map entry points, important data and decisions, and the actual runtime path. Link claims to code or commits and distinguish defaults from deployment overrides.
3. Locate contradictions among code, tests, docs and history. Rank material drift by user or maintenance impact and suggest precise checks.

## Output and checks

Return a source-linked architecture or drift summary with paths, reproduction of ordinary paths where verified, and open questions.
