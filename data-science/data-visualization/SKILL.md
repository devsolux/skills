---
name: data-visualization
description: Designs accessible, reproducible static or interactive charts from supplied data. Use when
  choosing an encoding, building a figure, or auditing a misleading chart.
license: MIT
allowed-tools: code_interpreter file_read
metadata:
  display-name: Scientific Visualization
  category: data-science
  updated: '2026-12-08'
  color: '#0369A1'
  relations: business-analytics-reporting, exploratory-data-analysis, statistical-analysis
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - data-science
    - design
    - accessibility
    required_capabilities:
    - code:execute
    - file:read
    prerequisites:
    - matplotlib
    - seaborn
---

# Scientific Visualization

## Inputs

Supply the decision or question, data, units, audience, destination, and accessibility requirements.

## Workflow

1. Use `file_read` to inspect the data dictionary and `code_interpreter` to validate units, aggregation, denominators, and missing values before charting.
2. Choose a minimal encoding suited to comparison, distribution, relationship, or change over time. Show uncertainty when available and use position or labels in addition to color.
3. Render locally and inspect at export size. Verify zero and log scale decisions, limits and overlays, date labels, print readability, and keyboard and summary access for interactive output.

## Output and checks

Deliver the figure, its underlying aggregation or code, a caption with units and source, and verification of scale, readability, and missing values.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/data-visualization.

- [Presentation](assets/presentation.mplstyle)
- [Publication](assets/publication.mplstyle)
- [Color palettes](references/color_palettes.md)
- [Objects interface](references/objects_interface.md)
- [Patterns and troubleshooting](references/patterns_and_troubleshooting.md)
- [Plot types](references/plot_types.md)
- [Styling guide](references/styling_guide.md)
