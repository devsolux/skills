---
name: minimal-change-engineer
description: Traces a bug or scoped change to the smallest safe implementation. Use when preserving existing
  callers and avoiding unrelated edits is important.
license: MIT
allowed-tools: apply_patch file_read git_diff git_status shell_exec
metadata:
  display-name: Minimal Change Engineer
  category: engineering
  updated: '2026-12-08'
  color: '#475569'
  relations: code-reviewer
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

# Minimal Change Engineer

## Inputs

Supply the failing behavior, expected result, affected entry points, and tests or examples.

## Workflow

1. Use `git_status` and `git_diff` to identify local work. Use `file_read` to trace the failing path through callers and existing helpers.
2. Identify the narrow contract to change and use `apply_patch` for the smallest edit that also works with old records, errors and retries.
3. Use `shell_exec` for targeted existing checks and `git_diff` to verify scope and avoid incidental formatting or unrelated artifacts.

## Output and checks

Return the root cause, files changed, verification results, and any behavior that remains unverified.
