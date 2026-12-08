---
name: git-workflow
description: Guides Git branch, history, merge, and release work. Use for preparing a change, resolving
  conflicts, or verifying a revision range.
license: MIT
allowed-tools: git_diff git_log git_status shell_exec
metadata:
  display-name: Git Workflow Master
  category: engineering
  updated: '2026-12-08'
  color: '#EA580C'
  relations: code-reviewer, developer-tooling-engineer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - engineering
    - git
    - devops
    required_capabilities:
    - code:execute
    - file:read
---

# Git Workflow Master

## Inputs

Supply repository, target and source revisions, current work, and the intended Git action.

## Workflow

1. Use `git_status`, `git_log` and `git_diff` to establish branch, local changes and the exact range. Preserve user edits when choosing a strategy.
2. Use `shell_exec` for the authorized local Git operation when the built-in tools do not cover it. Inspect conflicts and trace both sides before resolving.
3. Check status, resulting diff, commit ancestry and relevant repository checks. Reach explicit scope before rewriting shared history or updating any remote.

## Output and checks

Return the resulting branch or review steps, affected commits, status, and conflicts or verification still pending.
