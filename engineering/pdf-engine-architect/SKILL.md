---
name: pdf-engine-architect
description: Designs predictable HTML-to-PDF rendering and verifies pagination and font behavior. Use
  for document engines, PDF regressions, or programmatic reports.
license: MIT
allowed-tools: apply_patch file_read shell_exec
metadata:
  display-name: PDF Engine Architect
  category: engineering
  updated: '2026-12-08'
  color: '#DC2626'
  relations: document-generator
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - engineering
    - docs
    - frontend
    required_capabilities:
    - code:execute
    - file:read
    - file:write
---

# PDF Engine Architect

## Inputs

Supply template, example inputs, page size, rendering engine and minimum supported environments.

## Workflow

1. Use `file_read` to inspect semantic HTML, CSS, fonts, assets and render settings. Identify page-boundary behavior and missing fonts or resources.
2. Use `shell_exec` with the existing local renderer to test empty, typical, long, and multilingual documents. Inspect headers, page breaks, overflow, and whether text is selectable.
3. Use `apply_patch` if asked to correct structure. Compare representative outputs at the intended size and record renderer version and input set.

## Output and checks

Return the render contract, observed defects or revised configuration, and checks performed on representative PDFs.
