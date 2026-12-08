---
name: website-privacy-audit
description: Audits German website cookie consent and tracking against actual browser behavior. Use for
  consent banners, tag managers, embeds, analytics, or regional differences.
license: MIT
allowed-tools: browser_click browser_extract browser_navigate file_read web_search
metadata:
  display-name: Website DSGVO Audit
  category: dsgvo
  updated: '2026-12-08'
  color: '#0F766E'
  relations: conversion-tracking, frontend-developer, impressum-dse, privacy-codebase-audit
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - dsgvo
    - web
    - security
    required_capabilities:
    - file:read
    - network:fetch
---

# Website DSGVO Audit

## Inputs

Supply authorized URLs, environments, consent regions, vendor inventory, and any test data.

## Workflow

1. Use `browser_navigate` and `browser_extract` to inspect pre-consent UI and observable tracking signals. Compare fresh sessions with accept, reject, and withdraw flows using `browser_click` where appropriate.
2. Use `web_search` for current official TDDDG and DSGVO guidance. Map storage, requests, identifiers, vendors, and timing against purpose, consent and withdrawal behavior.
3. Check whether configuration, inventory, and notice match. Record limits of the browser evidence and flag anything that needs an authorized network trace or production evidence.

## Output and checks

Return a German-language vendor and consent matrix with observed conditions, discrepancies, legal sources, and prioritized fixes.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/website-privacy-audit.

- [Cookie banner texte](assets/cookie-banner-texte.md)
- [Cookie consent checkliste](references/cookie-consent-checkliste.md)
- [Tracking services](references/tracking-services.md)
