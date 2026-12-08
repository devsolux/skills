---
name: agb-saas
description: Reviews German B2B SaaS terms for general terms control, service description, liability,
  and operational consistency. Use for an AGB draft, change, or clause checklist.
license: MIT
allowed-tools: file_read web_search
metadata:
  display-name: AGB & SaaS Contracts
  category: dsgvo
  updated: '2026-12-08'
  color: '#6D28D9'
  relations: agb, avv-vendors, data-privacy-officer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - dsgvo
    - compliance
    - finance
    required_capabilities:
    - file:read
    - network:fetch
---

# AGB & saaS Contracts

## Inputs

Supply the terms, customer type, contract hierarchy, service description, and any SLA, AVV, or cancellation policies.

## Workflow

1. Use `file_read` to map clauses, annexes, and order forms to actual service behavior. Flag gaps in precedence, scope, SLAs, suspension, fees, renewal, termination, export, and deletion.
2. Use `web_search` to verify applicable current German law and authoritative sources. Distinguish mandatory duties, clause risks, and commercial choices.
3. Check liability carve-outs, warranty language, variation methods, and AVV dependencies for consistency with the promised service.

## Output and checks

Return a German-language clause matrix with location, issue, risk, drafting options, source, and questions for counsel.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/agb-saas.

- [Agb checkliste](references/agb-checkliste.md)
- [Agb klauselcheck](references/agb-klauselcheck.md)
