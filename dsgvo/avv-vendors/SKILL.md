---
name: avv-vendors
description: Reviews processor agreements and vendor handling under the DSGVO. Use for Article 28 AVV
  review, subprocessor oversight, or cross-border transfer assessment.
license: MIT
allowed-tools: file_read web_search
metadata:
  display-name: AVV & Vendor Management
  category: dsgvo
  updated: '2026-12-08'
  color: '#B45309'
  relations: agb, agb-saas, data-privacy-officer, datenpanne-dsar, privacy-codebase-audit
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

# AVV & Vendor Management

## Inputs

Supply processing purpose, parties, services, AVV, technical and organizational measures, subprocessors, and transfer locations.

## Workflow

1. Use `file_read` to classify roles and map the instruction chain by processing purpose and country. Mark unclear joint or independent responsibilities.
2. Use `web_search` to verify official Article 28 and transfer requirements. Map required clause coverage to actual terms and evidence on security, assistance, deletion, audits, subprocessor changes, and notifications.
3. Check transfer instruments, entity and region mappings, and evidence dates. Flag gaps that require a vendor response or legal decision.

## Output and checks

Return a German-language clause and transfer matrix with evidence, material gaps, and questions for owners and counsel.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/avv-vendors.

- [Avv vorlage](assets/avv-vorlage.md)
- [Avv checkliste](references/avv-checkliste.md)
- [Drittlandtransfer](references/drittlandtransfer.md)
- [Payment prozessoren](references/payment-prozessoren.md)
