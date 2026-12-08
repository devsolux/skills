---
name: polars
description: Builds or reviews Polars pipelines for tabular ETL, lazy queries, and pandas migrations.
  Use when joins, streaming, data types, or query performance matter.
license: MIT
allowed-tools: file_read shell_exec
metadata:
  display-name: Polars
  category: data-science
  updated: '2026-12-08'
  color: '#0369A1'
  relations: ''
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - data-science
    - analytics
    - engineering
    required_capabilities:
    - code:execute
    - file:read
    prerequisites:
    - polars
---

# Polars

## Inputs

Supply sample data or schema, required output, expected join cardinality, and the installed Polars version if known.

## Workflow

1. Use `file_read` to inspect the transformation and `shell_exec` to test the local environment when needed. Define scan sources and schemas before building lazy expressions.
2. Push projections and filters toward scans. Verify null semantics, grouping order, numeric precision, categorical types, and timezone conversion on representative data.
3. Check the plan and use a representative sample to compare row, key, and aggregate totals with the baseline. Verify the supported execution mode on the installed version before using streaming.

## Output and checks

Return the transformation, assumptions about sizes and keys, and observed parity or performance results. Explain differences from pandas where relevant.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/polars.

- [Best practices](references/best_practices.md)
- [Core concepts](references/core_concepts.md)
- [Io guide](references/io_guide.md)
- [Operations](references/operations.md)
- [Review](references/review.md)
- [Transformations](references/transformations.md)
