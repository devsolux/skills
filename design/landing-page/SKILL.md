---
name: landing-page
description: Plans or builds a focused landing page around one offer and audience. Use for product launches,
  trials, event signups, and landing page conversion work.
license: MIT
allowed-tools: apply_patch browser_axtree browser_navigate file_read
metadata:
  display-name: Landing Page Designer
  category: design
  updated: '2026-12-08'
  color: '#0284C7'
  relations: answer-engine-optimization, frontend-developer, impressum-dse, interface-review, paid-media-creative,
    persona-walkthrough, seo, ui-design-system
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - design
    - frontend
    - growth
    required_capabilities:
    - file:read
    - file:write
    - network:fetch
---

# Landing Page Designer

## Inputs

Supply audience, offer, desired action, available proof, brand assets, and implementation scope.

## Workflow

1. Map the visitor's immediate question to hero, evidence, objections, and the next action. Use only supplied or verifiable claims and assets.
2. Draft responsive content and states for form success, loading, and error. Verify labels, keyboard interaction, consent wording and mobile layout.
3. When code changes are authorized, use `file_read` for existing conventions and `apply_patch` for implementation. Use `browser_navigate` and `browser_axtree` if an accessible build is available.

## Output and checks

Return the page or brief, evidence behind claims, tested states, and a measurement plan for the primary action.
