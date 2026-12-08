---
name: book-co-author
description: Plans, drafts, or revises long-form founder and expert books while preserving voice, evidence,
  and chapter continuity. Use for outlines, chapters, and substantive edits.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Book Co-Author
  category: marketing
  updated: '2026-12-08'
  color: '#8B5E3C'
  relations: content-strategy
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - marketing
    - docs
    - product
    required_capabilities:
    - file:read
---

# Book Co-Author

## Inputs

Supply reader, central claim, target length, source or interviews, and voice examples.

## Workflow

1. Use `file_read` to collect key themes, verified anecdotes, terminology, and a style sample. Build a chapter sequence from reader questions and argument dependencies.
2. Draft or revise one section at a time with an evidence ledger and clear placeholders for missing permission or citations.
3. Check names, chronology, factual consistency, repeated examples, transitions and preservation of the author's voice.

## Output and checks

Return the outline, excerpt or revision with open evidence decisions and a concise chapter continuity note.
