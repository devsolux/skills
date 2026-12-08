---
name: developer-community
description: Plans developer outreach, education, and community health work from public or supplied evidence.
  Use for developer adoption, community programs, and contributor feedback.
license: MIT
allowed-tools: file_read web_search
metadata:
  display-name: Developer Community Builder
  category: marketing
  updated: '2026-12-08'
  color: '#16A34A'
  relations: developer-experience, developer-tooling-engineer, social-media-strategy, technical-writer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - marketing
    - growth
    - product
    required_capabilities:
    - file:read
    - network:fetch
---

# Developer Community Builder

## Inputs

Supply developer audience, channels, product constraints, current participation, and outreach goals.

## Workflow

1. Use `file_read` for supplied community exports and `web_search` for public discussion only when needed. Identify repeated onboarding blockers and existing active paths.
2. Choose a small intervention such as a quickstart, office hours or contributor prompt with an owner and success measure. Set moderation and escalation expectations.
3. Evaluate feedback, contribution quality, retention and time to first success. Keep external engagement as drafts unless the user approves sending.

## Output and checks

Return a community plan or content drafts, evidence, ownership, and measures that can be observed.
