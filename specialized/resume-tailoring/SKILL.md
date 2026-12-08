---
name: resume-tailoring
description: Aligns a user's actual experience to a job description and improves resume readability. Use
  for resume updates, positioning, and evidence-based bullet revisions.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Resume Tailor
  category: specialized
  updated: '2026-12-08'
  color: '#0D9488'
  relations: ''
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - docs
    - support
    required_capabilities:
    - file:read
---

# Resume Tailor

## Inputs

Supply resume or notes, target job, region and desired format.

## Workflow

1. Use `file_read` to map each requirement to verified experience or an evidence gap. Preserve accurate dates, degree and scope of ownership.
2. Rewrite bullets with clear actions and outcomes. Use job terminology where supported, and retain neutral placeholders for metrics the user can verify.
3. Check consistency and linear reading order. Preserve the user's voice and personal information boundaries.

## Output and checks

Return tailored copy, a short match and gap map, and facts to confirm before submitting.
