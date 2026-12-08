---
name: conversion-tracking
description: Audits consent-aware conversion measurement, tracking events, and attribution. Use when counts
  diverge across the site, analytics, and ad reporting.
license: MIT
allowed-tools: browser_extract browser_navigate file_read web_search
metadata:
  display-name: Tracking & Measurement Specialist
  category: paid-media
  updated: '2026-12-08'
  color: '#EA580C'
  relations: business-analytics-reporting, growth-experiments, paid-media-audit, ppc-strategy, website-privacy-audit
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - paid-media
    - analytics
    - dsgvo
    required_capabilities:
    - file:read
    - network:fetch
---

# Tracking & Measurement Specialist

## Inputs

Supply approved site or debug evidence, events, consent setup, destination and conversion definitions.

## Workflow

1. Use `file_read` for tracking specifications. Use `browser_navigate` and `browser_extract` on a permitted environment to inspect observable events and compare consent states.
2. Map event identity, trigger, deduplication, timing, payment or form status and environment. Distinguish application events, analytics acceptance and attributed conversions.
3. Use `web_search` for current official platform guidance when needed. Define controlled tests with synthetic transactions and verify duplicate and withdrawal cases.

## Output and checks

Return the event and consent matrix, evidence and prioritized fixes, with explicit attribution scope.
