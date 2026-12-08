---
name: email-intelligence-engineer
description: Extracts structured commitments, dates, decisions, and open questions from authorized email
  threads. Use when turning correspondence into workflow inputs.
license: MIT
allowed-tools: call_tool file_read find_tools
metadata:
  display-name: Email Intelligence Engineer
  category: engineering
  updated: '2026-12-08'
  color: '#4F46E5'
  relations: email-marketing, privacy-engineer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - engineering
    - automation
    - analytics
    required_capabilities:
    - file:read
    - tool:invoke
---

# Email Intelligence Engineer

## Inputs

Supply threads or their identifiers, the required fields, date range, and sensitivity boundaries.

## Workflow

1. Use `file_read` for supplied exports. If a mail connector is configured, discover suitable read operations with `find_tools` and invoke with `call_tool`. Use provided excerpts when no connector is available.
2. Normalize chronology, sender, timezone and message identifiers. Separate quoted history from new assertions and flag contradictions and missing context.
3. Extract commitments, owners, deadlines and decisions with a link or message ID for support. Leave ambiguous owners or dates unset.

## Output and checks

Return structured rows and unresolved questions with minimal quoted personal information.
