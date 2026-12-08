---
name: sales-outreach
description: Drafts evidence-based B2B outreach and follow-ups for qualified prospects. Use for messaging,
  segmentation, and consent-aware outreach planning.
license: MIT
allowed-tools: file_read web_search
metadata:
  display-name: Outbound Strategist
  category: sales
  updated: '2026-12-08'
  color: '#E8590C'
  relations: sales-offer-design
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - sales
    - marketing
    - dsgvo
    required_capabilities:
    - file:read
    - network:fetch
---

# Outbound Strategist

## Inputs

Supply audience, product proof, permitted prospect facts, channels, jurisdictions, and desired action.

## Workflow

1. Use `file_read` for user-provided evidence and `web_search` only for public company facts or current legal guidance. Avoid guessing private contact details or intent.
2. Select a relevant and supportable reason to contact, matched proof and a clear next action. Draft concise variants and a suppression or stop rule.
3. Verify channel and applicable market constraints, personalization facts, opt-out or consent considerations, and cadence. Prepare drafts for review.

## Output and checks

Return personalized drafts, evidence or sources, follow-up timing and outstanding approval or eligibility items.
