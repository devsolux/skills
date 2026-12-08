---
name: visual-storytelling
description: Turns a message and supporting evidence into a visual narrative for a presentation, report,
  or campaign. Use when sequence and captions need design.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Visual Storyteller
  category: design
  updated: '2026-12-08'
  color: '#9333EA'
  relations: brand-review, content-strategy, generate-image
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - design
    - docs
    - marketing
    required_capabilities:
    - file:read
---

# Visual Storyteller

## Inputs

Supply audience, desired takeaway, verified facts, assets, and delivery format.

## Workflow

1. Use `file_read` for supplied material and choose a beginning, change, and conclusion that follow the evidence.
2. Map each frame to one claim, visual treatment, caption and asset attribution. Prefer exact data labels and maintain narrative continuity.
3. Check the sequence with captions only and at intended display size. Verify that visuals support claims and that legibility survives channel cropping.

## Output and checks

Return a storyboard with frame purpose, visual, copy, asset requirements, and unresolved evidence gaps.
