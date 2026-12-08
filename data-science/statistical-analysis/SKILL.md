---
name: statistical-analysis
description: Selects, fits, and diagnoses statistical models, including effect sizes, uncertainty, and
  sample size planning. Use for comparisons, experiments, and inference from supplied data.
license: MIT
allowed-tools: code_interpreter file_read
metadata:
  display-name: Statistical Analysis
  category: data-science
  updated: '2026-12-08'
  color: '#0369A1'
  relations: data-visualization, experimental-design, exploratory-data-analysis, hypothesis-generation
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - data-science
    - statistics
    - research
    required_capabilities:
    - code:execute
    - file:read
    prerequisites:
    - statsmodels
    - scipy
---

# Statistical Analysis

## Inputs

Supply the question, outcome, unit, design, data, meaningful effect, and any missingness or repeated measurements.

## Workflow

1. Define the estimand and identify clustering, dependence, censoring, and possible confounding before choosing a test or model.
2. Use `file_read` for supplied data notes and `code_interpreter` for local calculations. Check distributional and model assumptions, missingness strategy, diagnostics, and evidence for subgroup claims.
3. Where planning sample size, state effect, variance, error rate and design, then show how power or precision varies with plausible alternatives.
4. Report effect and interval alongside any test result. Include the model specification, sensitivity to assumptions, and limitations that affect interpretation.

## Output and checks

Return a reproducible analysis summary with estimates, intervals, diagnostics, caveats, and the observations included.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/statistical-analysis.

- [Assumptions and diagnostics](references/assumptions_and_diagnostics.md)
- [Closed form recipes](references/closed_form_recipes.md)
- [Effect sizes and power](references/effect_sizes_and_power.md)
- [Glm](references/glm.md)
- [Linear models](references/linear_models.md)
- [Stats diagnostics](references/stats_diagnostics.md)
- [Test selection guide](references/test_selection_guide.md)
