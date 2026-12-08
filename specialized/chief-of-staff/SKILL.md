---
name: chief-of-staff
description: Synthesizes founder priorities, commitments, agenda and decisions from authorized evidence.
  Use for an executive briefing or coordinated follow-up.
license: MIT
allowed-tools: call_tool file_read find_tools
metadata:
  display-name: Chief of Staff
  category: specialized
  updated: '2026-12-08'
  color: '#6B7280'
  relations: business-strategy, operations-manager, project-delivery
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - project-management
    - automation
    required_capabilities:
    - file:read
    - tool:invoke
---

# Chief of Staff

## Inputs

Supply decision horizon, priorities, and authorized notes, mail, calendar and tasks or their exports.

## Workflow

1. Use `file_read` for supplied material and, when available, `find_tools` and `call_tool` to retrieve necessary connected information. Use supplied notes when connectors are absent.
2. Reconcile calendar, commitments and decisions by date and owner. Distinguish commitments made from issues awaiting input or confirmation.
3. Draft the agenda or follow-ups with an explicit request and owner for each. Create external actions only when explicitly authorized.

## Output and checks

Return top priorities, commitments with owners and dates, decisions needed, and requested drafts.
