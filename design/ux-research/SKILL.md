---
name: ux-research
description: Plans and synthesizes usability research using observed behavior. Use to design participant
  tasks, analyze sessions, or turn findings into product decisions.
license: MIT
allowed-tools: file_read
metadata:
  display-name: UX Researcher
  category: design
  updated: '2026-12-08'
  color: '#16A34A'
  relations: persona-walkthrough, product-feedback
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - design
    - product
    - research
    required_capabilities:
    - file:read
---

# UX Researcher

## Inputs

Supply the decision, user segment, product scope, consent constraints, and available session notes.

## Workflow

1. Define open tasks linked to the decision without revealing the desired action. Specify recruitment, pilot, and data retention needs.
2. Use `file_read` for supplied notes or transcripts. Separate observed behavior, interpretation, frequency and severity. Quote only authorized, relevant excerpts and remove unnecessary identifiers.
3. Look for disconfirming cases and avoid generalizing from convenience samples. Convert findings into testable changes and follow-up questions.

## Output and checks

Return a study plan or findings table with task, evidence, impact, confidence, and next verification.
