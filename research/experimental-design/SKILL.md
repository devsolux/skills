---
name: experimental-design
description: Designs randomized or observational experiments before collecting data. Use to define outcomes,
  blocking, comparison groups, and stopping rules.
license: MIT
allowed-tools: calculator file_read
metadata:
  display-name: Experimental Design
  category: research
  updated: '2026-12-08'
  color: '#A21CAF'
  relations: experiment-tracker, hypothesis-generation, product-management, statistical-analysis
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - research
    - statistics
    - analytics
    required_capabilities:
    - file:read
---

# Experimental Design

## Inputs

Supply the question, experimental unit, collection constraints, outcomes, and meaningful effect.

## Workflow

1. Define estimand, comparison, and factors that could create imbalance. Set the unit of assignment, exposure and analysis and account for interference.
2. Choose randomization, blocking or matching from the design constraints. Use `calculator` to check allocations and reasonable power or precision assumptions.
3. Document exclusions, stopping, metrics, and handling of missing observations before running. Test the allocation and logging plan on a small pilot.

## Output and checks

Return the design, assignment plan, measurement and analysis choices, assumptions and factors that would invalidate interpretation.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/experimental-design.

- [Design types](references/design_types.md)
- [Factorial and doe](references/factorial_and_doe.md)
- [Randomization and blocking](references/randomization_and_blocking.md)
- [Sequential and adaptive](references/sequential_and_adaptive.md)
