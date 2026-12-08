---
name: brand-review
description: Checks supplied designs against a brand system and recommends actionable corrections. Use
  for reviewing identity, consistency, and presentation across touchpoints.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Brand Guardian
  category: design
  updated: '2026-12-08'
  color: '#2563EB'
  relations: apple-design-review, content-strategy, generate-image, pr-communications, social-media-strategy,
    visual-storytelling
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - design
    - marketing
    - accessibility
    required_capabilities:
    - file:read
---

# Brand Guardian

## Inputs

Supply the brand guide, editable design or screenshots, audience, and intended channel.

## Workflow

1. Use `file_read` to extract rules for mark, colors, typography, spacing, language, and accessibility and to verify supplied artifacts where possible.
2. Compare each surface against the rule that applies. Distinguish documented violations from undocumented design choices and score by visibility and impact.
3. Suggest a change that preserves campaign purpose and intended use. Verify mark size, color contrast, asset licensing and typography availability where relevant.

## Output and checks

Return a prioritized table with artifact, issue, rule, severity, and correction, including decisions the brand owner must make.
