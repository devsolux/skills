---
name: exploratory-data-analysis
description: Profiles local tabular data for schema, missingness, anomalies, and potential leakage. Use
  before modeling, migration, or a decision that relies on data quality.
license: MIT
allowed-tools: code_interpreter file_read
metadata:
  display-name: Exploratory Data Analysis
  category: data-science
  updated: '2026-12-08'
  color: '#0369A1'
  relations: data-visualization, statistical-analysis
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - data-science
    - analytics
    - statistics
    required_capabilities:
    - code:execute
    - file:read
---

# Exploratory Data Analysis

## Inputs

Supply candidate files, intended row meaning and keys, expected fields, and any sensitivity constraints.

## Workflow

1. Use `file_read` to inspect metadata and a bounded preview, or `code_interpreter` to profile a permitted table locally. Detect separator, encoding, null representation, types, key uniqueness, and time coverage.
2. Quantify missing, malformed, duplicate, and extreme values by relevant slice. Check whether a field was created after the expected prediction or decision time.
3. Compare source totals to loaded totals. Retain the source unchanged and describe any proposed coercion, filtering, or imputation with affected counts.

## Output and checks

Return a redacted data dictionary, reproducible profile, prioritized issues, and questions for the data owner. Include rows seen and sampling limitations.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/exploratory-data-analysis.

- [Report template](assets/report_template.md)
