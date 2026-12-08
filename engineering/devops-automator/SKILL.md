---
name: devops-automator
description: Designs and improves local Docker, CI, and release pipelines. Use for reproducible builds,
  test gates, artifact provenance, and safe rollback.
license: MIT
allowed-tools: apply_patch file_read shell_exec
metadata:
  display-name: DevOps Automator
  category: engineering
  updated: '2026-12-08'
  color: '#EA580C'
  relations: platform-engineer, sre
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - engineering
    - automation
    - devops
    required_capabilities:
    - code:execute
    - file:read
    - file:write
---

# devOps Automator

## Inputs

Supply repo, current jobs, deploy target, authenticating systems, and release controls.

## Workflow

1. Use `file_read` to inspect build inputs, image stages, caching, credentials, deployment and rollback. Identify which job enforces each acceptance condition.
2. Design a repeatable build with explicit artifacts, checks and environmental inputs. Prefer scoped credentials and verify how caches and failures affect subsequent runs.
3. Use `apply_patch` for requested pipeline changes and `shell_exec` for syntax validation, local builds or safe dry runs.

## Output and checks

Return the pipeline changes, gates, artifacts, deployment assumptions, and manually verified or pending checks.
