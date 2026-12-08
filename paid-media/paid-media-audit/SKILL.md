---
name: paid-media-audit
description: Audits paid ad accounts from supplied exports for spend, account structure, conversion tracking,
  and performance. Use for account reviews and budget planning.
license: MIT
allowed-tools: calculator file_read
metadata:
  display-name: Paid Media Auditor
  category: paid-media
  updated: '2026-12-08'
  color: '#EA580C'
  relations: conversion-tracking, ppc-strategy
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - paid-media
    - analytics
    - growth
    required_capabilities:
    - file:read
---

# Paid Media Auditor

## Inputs

Supply account exports, spend window, currency, attribution scope, targets and conversion definitions.

## Workflow

1. Use `file_read` to map account, campaign, ad and conversion dimensions and reconcile spend. Compare metrics at comparable attribution windows.
2. Use `calculator` to segment major cost and conversion differences by campaign, geography, device or intent. Identify inactive, overlapping, and undermeasured segments.
3. Prioritize issues by impact and confidence. Spot tracking gaps before relying on efficiency metrics.

## Output and checks

Return an evidence-linked audit with metric definitions, scope, remediation, and a verification plan.
