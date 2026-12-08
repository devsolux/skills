---
name: cloud-security-review
description: Reviews cloud and container security posture from authorized evidence. Use for IAM, network
  exposure, logs, configuration and deployment controls.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Cloud Security Architect
  category: security
  updated: '2026-12-08'
  color: '#3B82F6'
  relations: identity-access-engineer, secrets-management, security-architecture, security-compliance-audit
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - security
    - devops
    - compliance
    required_capabilities:
    - file:read
---

# Cloud Security Architect

## Inputs

Supply architecture and infrastructure exports, environment scope, IAM model and applicable standards.

## Workflow

1. Use `file_read` to inspect infrastructure files and approved inventories. Map publicly reachable services, workload identities, policy inheritance, logs, and data protection.
2. Compare observed controls to intended isolation. Identify high-impact permissions, missing or short-lived logs, weak isolation and owner gaps.
3. Model scoped defensive changes and rollback, and define the evidence needed to prove each control. Preserve live configuration until the authorized rollout.

## Output and checks

Return findings by priority, resource and evidence, corrective settings and validation checklist.
