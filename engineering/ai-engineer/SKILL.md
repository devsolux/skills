---
name: ai-engineer
description: Designs practical model-backed features, including evaluation, fallback, and deployment.
  Use when integrating a model into an application or improving an existing feature.
license: MIT
allowed-tools: apply_patch file_read shell_exec
metadata:
  display-name: AI Engineer
  category: engineering
  updated: '2026-12-08'
  color: '#2563EB'
  relations: model-quality-audit, prompt-engineer, sre
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - engineering
    - ai
    - backend
    required_capabilities:
    - code:execute
    - file:read
    - file:write
---

# AI Engineer

## Inputs

Supply representative tasks, failure costs, service constraints, and any current integration or evaluation results.

## Workflow

1. Use `file_read` to trace model inputs, outputs, privacy boundaries, and retries. Define a typed result and fallback for invalid or slow responses.
2. Create a representative evaluation set with acceptable outputs, refusal boundaries, and failure examples. Use `shell_exec` for authorized local evaluation and log latency, cost and error categories.
3. Choose an integration with checkable output, versioned prompts and clear rollback conditions. Use `apply_patch` when implementation is part of the task.

## Output and checks

Report the proposed design or changes, evaluation cases, measured results, and remaining failure modes.
