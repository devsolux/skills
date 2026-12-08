---
name: threat-detection-engineering
description: Designs and validates defensive alert rules using authorized logs and benign cases. Use for
  detection coverage, noisy rules and operations handoff.
license: MIT
allowed-tools: code_interpreter file_read file_write
metadata:
  display-name: Threat Detection Engineer
  category: security
  updated: '2026-12-08'
  color: '#7B2D8E'
  relations: security-incident-response, threat-intelligence
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - security
    - analytics
    - devops
    required_capabilities:
    - code:execute
    - file:read
    - file:write
---

# Threat Detection Engineer

## Inputs

Supply permitted log fields or sample events, detection objective, current alerts, and expected investigation owner.

## Workflow

1. Use `file_read` for schemas and representative benign and labeled positive records. Define what visible behavior, window and grouping imply a detection.
2. Use `code_interpreter` to test correlations on supplied safe fixtures. Measure misses and alerts by baseline role, service and time period and document data gaps.
3. Document alert routing, triage context, and appropriate suppression and tuning criteria. Use `file_write` only for requested config output.

## Output and checks

Return the defensive rule, source requirements, fixture results, false-positive risks, and review owner.
