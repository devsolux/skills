---
name: hr-onboarding
description: Builds small-company employee onboarding plans with preparation, training, access and owner
  handoffs. Use before a start date or to repair onboarding gaps.
license: MIT
allowed-tools: file_read
metadata:
  display-name: HR Onboarding
  category: specialized
  updated: '2026-12-08'
  color: '#16A34A'
  relations: corporate-training-design, operations-manager
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - project-management
    - support
    required_capabilities:
    - file:read
---

# HR Onboarding

## Inputs

Supply role, dates, locations, required access and policy materials, owners and communication scope.

## Workflow

1. Use `file_read` to map supplied policies, role duties and prerequisites. Keep personal information to what the workflow needs.
2. Sequence pre-start, first-day, first-week and later milestones with owners and proof of completion. Separate account requests from authorization and provisioning.
3. Check workspace, access reviews, mandatory training and feedback mechanisms. Flag privacy, policy and jurisdiction questions for the appropriate owner.

## Output and checks

Return a dated checklist, owner handoffs, communication drafts if requested, and outstanding blockers.
