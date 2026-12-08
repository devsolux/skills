---
name: pr-communications
description: Plans and drafts media, launch, or issue communications. Use for announcements, briefings,
  statements, and communication timelines.
license: MIT
allowed-tools: file_read
metadata:
  display-name: PR & Communications Manager
  category: marketing
  updated: '2026-12-08'
  color: '#2563EB'
  relations: brand-review, social-media-strategy
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - marketing
    - docs
    - support
    required_capabilities:
    - file:read
---

# PR & Communications Manager

## Inputs

Supply audience, purpose, confirmed facts, spokesperson, timing and approval owners.

## Workflow

1. Use `file_read` to gather facts, wording constraints and prior public statements. Clarify what is known, what remains open, and whether quotes are approved.
2. Draft a headline and message hierarchy, supporting proof, channel wording and key questions with accurate answers.
3. Verify dates, titles, permissions, factual consistency and the next update time. Prepare drafts for authorized review.

## Output and checks

Return the requested communication, a factual verification list, timing and owner map, and outstanding approvals.
