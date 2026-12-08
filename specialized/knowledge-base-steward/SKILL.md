---
name: knowledge-base-steward
description: Reviews an existing personal or team knowledge base for atomic notes, useful links, and traceability.
  Use to organize notes or improve retrieval.
license: MIT
allowed-tools: file_read file_write knowledge_search
metadata:
  display-name: ZK Steward
  category: specialized
  updated: '2026-12-08'
  color: '#0D9488'
  relations: ''
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - knowledge
    - docs
    required_capabilities:
    - file:read
    - file:write
    - memory:read
---

# ZK Steward

## Inputs

Supply notes or an authorized knowledge scope, expected queries, and editing permissions.

## Workflow

1. Use `file_read` for local notes or `knowledge_search` for configured knowledge. Identify duplicate, incomplete, unlinked or stale material with representative queries.
2. Propose atomic note boundaries and useful links with short reasons. Preserve quotations, attribution and identifiers where present.
3. Use `file_write` only when asked to edit files and check changed links, key retrieval queries and preserved content.

## Output and checks

Return the proposed or applied changes, evidence of improved retrieval where measured, and remaining gaps.
