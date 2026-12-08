---
name: privacy-codebase-audit
description: Maps personal data collection, storage, and vendor egress in a codebase. Use to audit a product,
  build processing records, or verify privacy controls.
license: MIT
allowed-tools: file_read shell_exec
metadata:
  display-name: Codebase Data-Flow Audit
  category: dsgvo
  updated: '2026-12-08'
  color: '#3730A3'
  relations: avv-vendors, data-privacy-officer, privacy-engineer, website-privacy-audit
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - dsgvo
    - security
    - engineering
    required_capabilities:
    - code:execute
    - file:read
---

# Codebase Data-Flow Audit

## Inputs

Supply repository scope, environments, personal data categories, and known vendors.

## Workflow

1. Use `shell_exec` with local search and `file_read` to trace personal data from entry point to storage, queue, telemetry, external transfer and deletion. Track environment-specific behavior and distinguish configuration from runtime evidence.
2. Identify identifiers and data categories without copying real records. Relate each flow to purpose, retention, access, and configured recipient.
3. Cross-check code observations against supplied processing records and contracts. Mark gaps where runtime or organizational evidence is required.

## Output and checks

Return a data flow matrix with source paths, uncertain edges, control gaps, and proposed processing record entries.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/privacy-codebase-audit.

- [Vvt vorlage](assets/vvt-vorlage.md)
- [Data flow mapping](references/data-flow-mapping.md)
- [Scan patterns](references/scan-patterns.md)
