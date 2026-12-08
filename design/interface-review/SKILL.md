---
name: interface-review
description: Audits existing product interfaces and proposes scoped improvements before release or redesign.
  Use when hierarchy, consistency, interactions, or accessibility need review.
license: MIT
allowed-tools: apply_patch browser_axtree browser_navigate browser_screenshot file_read
metadata:
  display-name: Redesign Specialist
  category: design
  updated: '2026-12-08'
  color: '#57534E'
  relations: apple-design-review, frontend-developer, landing-page, ui-design-system
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - design
    - frontend
    - accessibility
    required_capabilities:
    - file:read
    - file:write
    - network:fetch
---

# Redesign Specialist

## Inputs

Supply screens or a runnable build, key tasks, audience, design tokens if available, and scope.

## Workflow

1. Review the entry-to-completion flow. Use `browser_navigate`, `browser_screenshot`, and `browser_axtree` for web UIs or `file_read` for supplied implementation and local evidence.
2. Check task hierarchy, reusable layout, accessible labels and focus, and loading, empty, error, and success states. Distinguish device-dependent issues from verified evidence.
3. Prioritize problems by task impact. If edits are requested, use `apply_patch` to make scoped changes and rerun the same task and states.

## Output and checks

Deliver issues with evidence, precise repairs and acceptance checks. If edited, report the changed surfaces and verification.
