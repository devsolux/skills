---
name: document-to-markdown
description: Converts approved local documents into usable Markdown and highlights extraction issues.
  Use for PDF, Office, HTML, and scanned document ingestion.
license: MIT
allowed-tools: file_read file_write pdf_extract shell_exec
metadata:
  display-name: MarkItDown
  category: science-communication
  updated: '2026-12-08'
  color: '#0F766E'
  relations: document-generator, scholarly-search
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - science-communication
    - docs
    - knowledge
    required_capabilities:
    - code:execute
    - file:read
    - file:write
    prerequisites:
    - markitdown
    - LibreOffice
---

# Microsoft document-to-Markdown converter

## Inputs

Supply local file or approved source, layout and OCR needs, destination, and sensitivity boundaries.

## Workflow

1. Use `pdf_extract` for local PDFs or `file_read` for plain text and approved metadata. Identify image-only pages, tables, reading order, and unusual encodings.
2. Use `shell_exec` with a vetted local converter such as the installed Microsoft document-to-Markdown converter package or an approved Office converter if the built-ins cannot decode it. Use local OCR when needed. Avoid running macros and keep private inputs local.
3. Compare representative headers, tables and pages to the original and identify uncertain characters, missing graphics and any preserved links. Use `file_write` only for a requested output file.

## Output and checks

Return the Markdown or output path with coverage, warnings, and any fields that require human verification.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/document-to-markdown.

- [Choosing a parser](references/choosing_a_parser.md)
- [File formats](references/file_formats.md)
- [Ocr and formats](references/ocr_and_formats.md)
- [Workflows](references/workflows.md)
