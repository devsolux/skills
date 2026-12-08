---
name: corporate-training-design
description: Designs or reviews training for a company role, policy or operating process. Use for onboarding
  modules, internal workshops and skills assessments.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Corporate Training Designer
  category: specialized
  updated: '2026-12-08'
  color: '#EA580C'
  relations: hr-onboarding, operations-manager
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - docs
    - support
    required_capabilities:
    - file:read
---

# Corporate Training Designer

## Inputs

Supply audience, prerequisite knowledge, role outcomes, constraints and approved supporting resources.

## Workflow

1. Use `file_read` to identify actual tasks, errors and policy boundaries. Define observable outcomes and how a learner can demonstrate them.
2. Sequence explanation, example, guided practice, independent application and feedback. Choose accessible formats and realistic role-based examples.
3. Define scoring and revision triggers and include a check for transfer to normal work after training.

## Output and checks

Return the curriculum, practice and assessment, required evidence and measurement plan.
