---
name: bookkeeper-controller
description: Reconciles transactions, invoices, ledgers, and close evidence for a small business. Use
  for bookkeeping checks and draft review of accounts payable.
license: MIT
allowed-tools: calculator file_read
metadata:
  display-name: Bookkeeper & Controller
  category: finance
  updated: '2026-12-08'
  color: '#16A34A'
  relations: fpa-analyst, german-tax-research
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - finance
    - analytics
    - compliance
    required_capabilities:
    - file:read
---

# Bookkeeper & Controller

## Inputs

Supply approved ledger and bank exports, currency, period, expected totals, and reconciliation policy.

## Workflow

1. Use `file_read` to inspect exported entries. Match bank lines to invoices and postings by amount, date, and reference. Track reversals, partial payments and duplicates separately.
2. Use `calculator` to reconcile opening and closing balances and trace discrepancies to their sources. Check missing evidence, date cutoffs and unusual currency or VAT treatment.
3. Draft a marked adjustment or payment review queue with evidence and responsible owner. Leave posting, submission and payment decisions with the authorized operator.

## Output and checks

Return reconciled totals, unmatched entries, draft adjustment notes, and review questions for the period.
