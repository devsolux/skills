---
name: security-architecture
description: Designs security trust boundaries, controls, and ownership across systems. Use for threat
  modeling, architecture review, and defense-in-depth planning.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Security Architect
  category: security
  updated: '2026-12-08'
  color: '#DC2626'
  relations: appsec-engineer, cloud-security-review, identity-access-engineer, privacy-engineer, security-compliance-audit
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - security
    - architecture
    - compliance
    required_capabilities:
    - file:read
---

# Security Architect

## Inputs

Supply system diagram or scope, assets, roles, data classifications and deployment boundaries.

## Workflow

1. Use `file_read` to verify data flows and actors from architecture and configuration. Map principals, sensitive operations, TLS and identity boundary, and external trust.
2. Prioritize plausible threat scenarios by likelihood and impact. Map each scenario to preventive, detective and recovery controls with an accountable owner.
3. Walk normal and failed authorization, recovery, and administrative paths and document unresolved controls and residual risk.

## Output and checks

Return a threat model with assets, boundaries, prioritized scenarios, controls, owners and verification criteria.
