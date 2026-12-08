---
name: security-compliance-audit
description: Plans and reviews security assurance evidence, such as ISO 27001 readiness. Use for control
  ownership, internal review or evidence preparation.
license: MIT
allowed-tools: file_read web_search
metadata:
  display-name: Compliance Auditor
  category: security
  updated: '2026-12-08'
  color: '#EA580C'
  relations: cloud-security-review, security-architecture
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - security
    - compliance
    - dsgvo
    required_capabilities:
    - file:read
    - network:fetch
---

# Compliance Auditor

## Inputs

Supply framework, audit scope, control claims, evidence and assessment period.

## Workflow

1. Use `file_read` to inventory controls and operational evidence. Use `web_search` for applicable official requirements or scheme updates and cite authorized source versions.
2. Map claims to policies, records, samples, owners and dates. Distinguish design from actual operation and gaps from explicit exclusions.
3. Propose evidence collection, remediation priority, and accountable owners. Record decisions requiring formal review.

## Output and checks

Return the control and evidence matrix, risk and open gaps, and an actionable collection or remediation plan.
