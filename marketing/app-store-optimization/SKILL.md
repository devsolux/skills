---
name: app-store-optimization
description: Reviews or drafts a macOS application listing and store experiments. Use for title, metadata,
  screenshots, discoverability, or conversion diagnostics.
license: MIT
allowed-tools: file_read web_search
metadata:
  display-name: App Store Optimizer
  category: marketing
  updated: '2026-12-08'
  color: '#2563EB'
  relations: growth-experiments
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - marketing
    - apple
    - growth
    required_capabilities:
    - file:read
    - network:fetch
---

# App Store Optimizer

## Inputs

Supply current listing, storefronts, product benefits, assets, and available time-series metrics.

## Workflow

1. Use `file_read` for supplied listing, localization and exports. Map factual product promises to the audiences and search intents each storefront can support.
2. Use `web_search` to verify current official listing requirements where needed. Check copy, screenshots, localization, and proof against feature availability and consent.
3. Design one measured metadata or screenshot experiment with baseline, duration and selection bias risks.

## Output and checks

Return localized draft fields and screenshot direction with supporting evidence, validation and experiment plan.
