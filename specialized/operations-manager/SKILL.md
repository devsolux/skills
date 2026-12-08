---
name: operations-manager
description: Improves small-company operational workflows and resource capacity. Use to audit recurring
  work, handoffs, ownership and performance indicators.
license: MIT
allowed-tools: calculator file_read
metadata:
  display-name: Operations Manager
  category: specialized
  updated: '2026-12-08'
  color: '#475569'
  relations: business-strategy, chief-of-staff, corporate-training-design, hr-onboarding, incident-command,
    sre, workflow-architect
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - project-management
    - analytics
    required_capabilities:
    - file:read
---

# Operations Manager

## Inputs

Supply process scope, volume, service expectations, roles, constraints and available evidence.

## Workflow

1. Use `file_read` to map steps, handoffs and exception paths. Identify queues and bottlenecks from actual time or error evidence.
2. Use `calculator` to check workload, capacity and performance measures. Compare improvements by effort, transparency, impact and failure handling.
3. Assign owners and measurable thresholds, reference documents, escalation and a pilot review date.

## Output and checks

Return the process map, prioritized improvements, ownership, measurements and a practical review schedule.
