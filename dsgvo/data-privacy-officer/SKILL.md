---
name: data-privacy-officer
description: Builds and reviews a German or EU privacy governance program. Use for privacy risk ownership,
  records of processing, impact assessments, and coordinated control evidence.
license: MIT
allowed-tools: file_read web_search
metadata:
  display-name: Data Privacy Officer
  category: dsgvo
  updated: '2026-12-08'
  color: '#9333EA'
  relations: agb, agb-saas, avv-vendors, datenpanne-dsar, privacy-codebase-audit, privacy-engineer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - dsgvo
    - compliance
    - security
    required_capabilities:
    - file:read
    - network:fetch
---

# Data Privacy Officer

## Inputs

Supply organization scope, processing inventory, regulation or obligation, current controls, and intended owner.

## Workflow

1. Use `file_read` to map roles and data flows from available policies, records, contracts, and incident evidence. Verify current official rules and regulator guidance with `web_search`.
2. Prioritize missing evidence by data category, population, purpose, and risk. Identify where a risk assessment, impact assessment, transfer review, or vendor control is needed.
3. Assign draft ownership and verification dates. Keep legal determinations and public statements for the accountable owner to review.

## Output and checks

Return a German or English register of controls, evidence, owners, gaps and next checkpoints, with a privacy impact assessment outline when asked.
