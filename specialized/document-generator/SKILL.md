---
name: document-generator
description: Creates and verifies formatted PDF, DOCX, PPTX, or XLSX documents from supplied content.
  Use for reports, handouts, slides, or spreadsheets.
license: MIT
allowed-tools: file_read file_write shell_exec
metadata:
  display-name: Document Generator
  category: specialized
  updated: '2026-12-08'
  color: '#2563EB'
  relations: document-to-markdown, pdf-engine-architect
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - docs
    - design
    required_capabilities:
    - code:execute
    - file:read
    - file:write
    prerequisites:
    - python-docx
    - python-pptx
    - openpyxl
    - reportlab
---

# Document Generator

## Inputs

Supply approved content, format, destination, branding, audience and any editable template.

## Workflow

1. Use `file_read` to inspect content and constraints. Choose a document schema with exact fields, hierarchy and page, slide, or sheet behavior.
2. Use `shell_exec` with installed local libraries appropriate to the selected format. For a requested deliverable, use `file_write` where it is sufficient. Keep source facts and calculations traceable.
3. Reopen the output, check expected text, sheets or pages, inspect clipping and accessible layout, and verify values and filename.

## Output and checks

Return the artifact path, format, verification performed, and any rendering or editability limits.
