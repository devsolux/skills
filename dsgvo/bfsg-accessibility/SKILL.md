---
name: bfsg-accessibility
description: Assesses German BFSG scope and digital accessibility evidence using relevant WCAG checks.
  Use for storefronts, digital services, or accessibility acceptance.
license: MIT
allowed-tools: browser_axtree browser_navigate file_read web_search
metadata:
  display-name: BFSG Accessibility
  category: dsgvo
  updated: '2026-12-08'
  color: '#0369A1'
  relations: impressum-dse
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - dsgvo
    - accessibility
    - compliance
    required_capabilities:
    - file:read
    - network:fetch
---

# BFSG Accessibility

## Inputs

Supply the service, audience, market, dates, size and exemption facts, public pages, and available accessibility testing.

## Workflow

1. Use `web_search` to verify the current German legal and standards sources and record which scope, dates, exemptions, and standard versions apply.
2. Use `browser_navigate` and `browser_axtree` for an approved public or local site. Check keyboard navigation, name and state semantics, text resizing, contrast, focus behavior, errors, and assistive-technology paths.
3. Map verified failures to the applicable criteria and task impact. Identify manual checks and gaps in scope evidence. Where explicitly requested, assess Section 508 on its own U.S. legal basis.

## Output and checks

Return a German-language scope assessment, findings with criteria and reproduction of benign user interactions, remediation priorities, and checks for a statement or human review.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/bfsg-accessibility.

- [Barrierefreiheitserklaerung vorlage](assets/barrierefreiheitserklaerung-vorlage.md)
- [Bfsg anforderungen](references/bfsg-anforderungen.md)
