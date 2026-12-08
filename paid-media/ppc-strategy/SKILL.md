---
name: ppc-strategy
description: Designs or reviews paid search structure, query coverage and negative keywords. Use for search
  terms, bidding strategy, traffic quality, or account planning.
license: MIT
allowed-tools: calculator file_read
metadata:
  display-name: PPC Campaign Strategist
  category: paid-media
  updated: '2026-12-08'
  color: '#EA580C'
  relations: conversion-tracking, paid-media-audit, seo
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - paid-media
    - marketing
    - analytics
    required_capabilities:
    - file:read
---

# PPC Campaign Strategist

## Inputs

Supply search terms, spend, landing pages, conversions, negative lists, and target products.

## Workflow

1. Use `file_read` to categorize query intent and map it to landing pages, product eligibility, and campaign goals.
2. Use `calculator` to compare top cost or conversion segments at consistent attribution. Identify overlapping negatives, irrelevant terms, duplicate coverage and budget skew.
3. Draft additions and exclusions with their scope and exceptions. Preview intersection with valuable queries before any account change.

## Output and checks

Return grouping, recommended negatives with rationale, key metrics, and checks for blocked demand and tracking.
