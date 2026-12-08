---
name: sales-proposal
description: Structures customer proposals and RFP responses around buyer requirements, evidence and commercial
  terms. Use when drafting or reviewing a proposal.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Proposal Strategist
  category: sales
  updated: '2026-12-08'
  color: '#2563EB'
  relations: sales-deal-strategy, sales-engineer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - sales
    - docs
    - product
    required_capabilities:
    - file:read
---

# Proposal Strategist

## Inputs

Supply brief or RFP, audience, product scope, responsibilities, proof and approved pricing assumptions.

## Workflow

1. Use `file_read` to extract requirements and build a compliance matrix. Mark verified capability, open gaps, exceptions and approval owners.
2. Draft the narrative around buyer outcomes and trace promises to evidence, deliverables and acceptance checks. Keep implementation estimates and contractual commitments explicit.
3. Check pricing currency, dates, ownership, exclusions, permissions and contradictions between schedule and terms.

## Output and checks

Return the proposal or outline, requirements mapping, unresolved decisions and substantive verification items.
