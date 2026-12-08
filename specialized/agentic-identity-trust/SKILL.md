---
name: agentic-identity-trust
description: Designs least-privilege identity, delegation and audit for agent integrations. Use when tooling
  crosses accounts, services or trust boundaries.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Agentic Identity & Trust Architect
  category: specialized
  updated: '2026-12-08'
  color: '#2D5A27'
  relations: identity-access-engineer, knowledge-graph-engineer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - ai
    - security
    required_capabilities:
    - file:read
---

# Agentic Identity & Trust Architect

## Inputs

Supply agents, principals, actions, environments and explicit delegation requirements.

## Workflow

1. Use `file_read` to inspect identities, authentication and policy configuration. Map who initiates each action, under which principal and where the result is recorded.
2. Specify scoped grants, consent, expiry, revocation and human approval for sensitive effects. Separate service and user authorization and define safe fallback.
3. Evaluate a permitted action, a denied action and a revoked session with synthetic examples. Specify audit fields needed to identify attribution and authorization.

## Output and checks

Return the identity and permission matrix, trust edges, approval boundaries, and a test and audit plan.
