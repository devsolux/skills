---
name: support-response
description: Triages software support requests and drafts clear replies and escalations. Use for issues,
  questions, complaints and user follow-up.
license: MIT
allowed-tools: call_tool file_read find_tools
metadata:
  display-name: Support Responder
  category: support
  updated: '2026-12-08'
  color: '#2563EB'
  relations: sales-account-strategy
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - support
    - customer-success
    - product
    required_capabilities:
    - file:read
    - tool:invoke
---

# Support Responder

## Inputs

Supply customer request, relevant product facts, severity and scope, and any communication constraints.

## Workflow

1. Use `file_read` for provided evidence or `find_tools` and `call_tool` for configured read access. Use supplied notes when no connector is available.
2. Group issue by user impact and urgency. Verify known behavior, affected version, potential data or access risk and what evidence is missing.
3. Draft a response with concrete customer steps and next update time. Prepare an escalation with reproducible ordinary behavior, evidence, owner and priority.

## Output and checks

Return the draft reply and escalation summary when needed, with verified facts and questions clearly marked.
