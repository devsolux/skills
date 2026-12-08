---
name: impressum-dse
description: Reviews German imprint and privacy notices for required information, reachability, and consistency
  with real processing. Use when publishing or updating a website or app.
license: MIT
allowed-tools: browser_navigate file_read web_search
metadata:
  display-name: Impressum & Datenschutzerklärung
  category: dsgvo
  updated: '2026-12-08'
  color: '#1D4ED8'
  relations: agb, bfsg-accessibility, landing-page, website-privacy-audit
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - dsgvo
    - web
    - compliance
    required_capabilities:
    - file:read
    - network:fetch
---

# Impressum & Datenschutzerklärung

## Inputs

Supply entity facts, existing notices, site or app, vendors, jurisdictions, and processing inventory.

## Workflow

1. Use `file_read` for supplied notices and `browser_navigate` to verify public reachability when approved.
2. Use `web_search` for current official German and EU sources. Map entity and publication duties, contact details, processing purposes, bases, recipients, transfers, retention and rights to the relevant notice.
3. Compare notice statements to the supplied vendor inventory and product behavior. Flag unknown facts and contradictions before drafting wording.

## Output and checks

Return German-language findings and, if requested, draft notices with placeholders clearly marked for verification.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/impressum-dse.

- [Dse vorlage](assets/dse-vorlage.md)
- [Dse checkliste](references/dse-checkliste.md)
- [Impressum checkliste](references/impressum-checkliste.md)
