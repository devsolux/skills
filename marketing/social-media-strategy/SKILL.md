---
name: social-media-strategy
description: Plans organic social content, channel adaptations, and public listening across professional
  and consumer networks. Use for posts, carousels, and campaign calendars.
license: MIT
allowed-tools: call_tool file_read find_tools web_search
metadata:
  display-name: Social Media Strategist
  category: marketing
  updated: '2026-12-08'
  color: '#2563EB'
  relations: brand-review, content-strategy, developer-community, pr-communications, short-video-editing,
    youtube-optimization
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - marketing
    - growth
    - web
    required_capabilities:
    - file:read
    - network:fetch
    - tool:invoke
---

# Social Media Strategist

## Inputs

Supply audience, verified claims, tone, channels, current metrics, and publishing or monitoring scope.

## Workflow

1. Use `file_read` for briefs and exports. Use `web_search` for public channel context or `find_tools` and `call_tool` for configured read-only connectors. Use supplied examples if no connector is available.
2. Adapt core messages to each channel's norms, format and content rules. Specify accessible media, claim evidence, preview layout, and response tone.
3. Separate publishing from draft work. Use consistent labels and metrics to compare formats and note platform-specific definitions.

## Output and checks

Return channel choices and rationale, draft calendar or posts, and a measurement and response plan.
