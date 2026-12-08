---
name: datenpanne-dsar
description: Triages possible DSGVO personal data breaches and data subject requests. Use for notification
  timelines, evidence logs, rights requests, and documented next actions.
license: MIT
allowed-tools: file_read web_search
metadata:
  display-name: Datenpanne & Betroffenenrechte
  category: dsgvo
  updated: '2026-12-08'
  color: '#9F1239'
  relations: avv-vendors, data-privacy-officer, security-incident-response
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - dsgvo
    - security
    - compliance
    required_capabilities:
    - file:read
    - network:fetch
---

# Datenpanne & Betroffenenrechte

## Inputs

Supply known dates, affected processing, the request or incident, evidence, recipients, and responsible contacts.

## Workflow

1. Use `file_read` to build a dated chronology and preserve minimal evidence. Identify controller or processor role and when awareness or intake began.
2. Use `web_search` for current official DSGVO and regulator guidance. In breach work assess scope, likelihood and severity and identify notification decisions. In request work record verification, applicable rights, systems to search, and response deadlines.
3. Draft proposed actions and wording from verified facts. Route decisions and external communications through the authorized owner.

## Output and checks

Return a German-language timeline, evidence register, deadline calculation, outstanding questions, and drafts when requested.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/datenpanne-dsar.

- [Loeschkonzept vorlage](assets/loeschkonzept-vorlage.md)
- [Meldung aufsichtsbehoerde vorlage](assets/meldung-aufsichtsbehoerde-vorlage.md)
- [Betroffenenrechte](references/betroffenenrechte.md)
- [Datenpanne checkliste](references/datenpanne-checkliste.md)
