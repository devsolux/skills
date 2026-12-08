---
name: threat-intelligence
description: Evaluates public threat reporting and translates sourced indicators into defensive monitoring
  priorities. Use for briefings, exposure assessments, and detection planning.
license: MIT
allowed-tools: file_read web_search
metadata:
  display-name: Threat Intelligence Analyst
  category: security
  updated: '2026-12-08'
  color: '#7C3AED'
  relations: security-incident-response, threat-detection-engineering
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - security
    - research
    - devops
    required_capabilities:
    - file:read
    - network:fetch
---

# Threat Intelligence Analyst

## Inputs

Supply intelligence question, relevant stack, date range, and optional observed indicators.

## Workflow

1. Use `web_search` to find public primary advisories and `file_read` for authorized internal summaries. Record source, date, and indicator scope or expiry.
2. Separate observed facts, source claims, possible matches and attribution confidence. Compare independent reporting and note whether exposed components or behavior actually apply.
3. Prioritize defensive checks, mitigation and monitoring actions for relevant assets. Avoid treating every related indicator as equally reliable.

## Output and checks

Return an evidence-linked briefing with relevance, confidence, defensive actions, and questions still open.
