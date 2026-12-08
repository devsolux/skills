---
name: ui-design-system
description: Designs component contracts, layout foundations, and tokens for a reusable interface. Use
  to start or evolve a React, Tauri, or web design system.
license: MIT
allowed-tools: apply_patch file_read
metadata:
  display-name: UI Designer
  category: design
  updated: '2026-12-08'
  color: '#9333EA'
  relations: apple-design-review, frontend-developer, interface-review, landing-page, product-management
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
---

# UI Designer

## Inputs

Supply representative screens, existing components, brand constraints, and target sizes or input modes.

## Workflow

1. Use `file_read` to inventory tokens and implementations. Identify shared semantic roles and variants needed across tasks.
2. Specify tokens, states, labels, focus, motion, and layout bounds. Define responsive behavior and component APIs before adding variants.
3. Check high contrast, keyboard use, content expansion, disabled and async states. Use `apply_patch` if asked to implement components or change tokens.

## Output and checks

Return component and token specifications, usage examples, and release checks. Identify supported variants from product evidence.
