---
name: data-science-seaborn
description: "Creates Seaborn statistical visualizations with pandas integration for distributions, relationships, categorical comparisons, regression displays, pair plots, and heatmaps. Supports function and objects interfaces with explicit aggregation, uncertainty, and missing-data handling. Best suited to static exploratory plots; plotly covers interactive figures and scientific-visualization covers publication styling."
relations: "data-science-matlab, data-science-matplotlib, data-science-scientific-visualization"
metadata:
  category: "data-science"
  display-name: "Seaborn Statistical Visualization"
  source-file: "data-science/data-science-seaborn.md"
  updated: "2026-10-20"
  color: "#0369A1"
  vibe: "Creates Seaborn statistical visualizations with pandas integration for distributions, relationships, categorical comparisons, regression displays, pair plots, and heatmaps."
---

# Seaborn Statistical Visualization

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize data-science-seaborn --output /tmp/data-science-seaborn-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Seaborn is a Python visualization library for creating publication-quality statistical graphics. Use this skill for dataset-oriented plotting, multivariate analysis, automatic statistical estimation, and complex multi-panel figures with minimal code.

## Environment and Installation

Reviewed 2026-10-01 against the current stable [Seaborn 0.13.2 documentation](https://seaborn.pydata.org/api.html) and released source. Native synthetic checks used Python 3.13, Seaborn 0.13.2, Matplotlib 3.11.2, pandas 3.0.6, NumPy 2.5.3, SciPy 1.18.1, and statsmodels 0.15.0. Official docs support Python 3.8+ with mandatory NumPy, pandas, and matplotlib dependencies; scipy, statsmodels, and fastcluster are optional for some advanced statistics and clustering workflows. The tested stack emits upstream pandas Copy-on-Write and Matplotlib deprecation warnings; successful current plots do not guarantee compatibility with future pandas 4 or Matplotlib 3.13.

```bash
# Reproducible install for examples in this skill
uv pip install "seaborn==0.13.2"

# Include optional statistical dependencies when needed
uv pip install "seaborn[stats]==0.13.2"
```

Recommended imports:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import seaborn.objects as so
```

`sns.load_dataset()` downloads public CSV example data from the moving `mwaskom/seaborn-data` repository when it is not cached; it returns a DataFrame and applies some dataset-specific preprocessing. No credentials are required. Cache presence does not establish dataset version: record the source revision or file hash for reproducibility. For private, regulated, or offline work, load local files explicitly with pandas and pass the resulting DataFrame to seaborn.

## Design Philosophy

Seaborn follows these core principles:

1. **Dataset-oriented**: Work directly with DataFrames and named variables rather than abstract coordinates
2. **Semantic mapping**: Automatically translate data values into visual properties (colors, sizes, styles)
3. **Statistical awareness**: Built-in aggregation, error estimation, and confidence intervals
4. **Aesthetic defaults**: Publication-ready themes and color palettes out of the box
5. **Matplotlib integration**: Matplotlib axes and artists support further customization

## Quick Start

```python
import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd

# Load example dataset
df = sns.load_dataset('tips')

# Create a simple visualization
sns.scatterplot(data=df, x='total_bill', y='tip', hue='day')
plt.show()
```

## Core Plotting Interfaces

### Function Interface (Traditional)

The function interface provides specialized plotting functions organized by visualization type. Each category has **axes-level** functions (plot to single axes) and **figure-level** functions (manage entire figure with faceting).

**When to use:**
- Quick exploratory analysis
- Single-purpose visualizations
- When you need a specific plot type

### Objects Interface (Modern)

The `seaborn.objects` interface provides a declarative, composable API similar to ggplot2. Build visualizations by chaining methods to specify data mappings, marks, transformations, and scales. Upstream still describes this interface as experimental and incomplete in 0.13.2, although stable enough for serious use; prefer the function interface for conservative production code unless the compositional API materially simplifies the plot.

**When to use:**
- Complex layered visualizations
- When you need fine-grained control over transformations
- Building custom plot types
- Programmatic plot generation

```python
from seaborn import objects as so

# Declarative syntax
(
    so.Plot(data=df, x='total_bill', y='tip')
    .add(so.Dot(), color='day')
    .add(so.Line(), so.PolyFit(order=1))
)
```

## Current API Notes

Seaborn 0.12 and 0.13 changed several common plotting patterns:

- Most plotting functions now require keyword arguments for variables. Prefer `sns.scatterplot(data=df, x="x", y="y")` over positional `sns.scatterplot(df["x"], df["y"])`.
- `errorbar` replaces the old `ci` parameter in `lineplot()`, `barplot()`, and `pointplot()`. Regression functions such as `regplot()` and `lmplot()` still use `ci`.
- Categorical plots were rewritten in 0.13. Use `native_scale=True` when numeric or datetime categories should keep their original scale instead of ordinal positions.
- Passing `palette` without assigning `hue` is deprecated for categorical functions. If each category should get its own color, assign a redundant hue such as `hue="day"` and set `legend=False`.
- Prefer renamed parameters: `violinplot(density_norm=..., common_norm=...)` instead of `scale`/`scale_hue`, `boxenplot(width_method=...)` instead of `scale`, and `barplot(err_kws=...)` instead of `errcolor`/`errwidth`.

## Data Structure Requirements

### Long-Form Data (Preferred)

Each variable is a column, each observation is a row. Retain subject/sample IDs when reshaping; rows from the same subject are not independent replicates. This "tidy" format provides maximum flexibility:

```python
# Long-form structure
   subject  condition  measurement
0        1    control         10.5
1        1  treatment         12.3
2        2    control          9.8
3        2  treatment         13.1
```

**Advantages:**
- Works with all seaborn functions
- Easy to remap variables to visual properties
- Supports arbitrary complexity
- Natural for DataFrame operations

### Wide-Form Data

Variables are spread across columns. Useful for simple rectangular data:

```python
# Wide-form structure
   control  treatment
0     10.5       12.3
1      9.8       13.1
```

**Use cases:**
- Simple time series
- Correlation matrices
- Heatmaps
- Quick plots of array data

**Converting wide to long:**
```python
df_long = df.reset_index(names='subject').melt(
    id_vars='subject', var_name='condition', value_name='measurement'
)
```

## Plotting Functions, Grids, Palettes, and Patterns

- [references/plotting_functions.md](#resource-b174daae6f041133): relational,
  distribution, categorical, regression, and matrix plots by category.
- [references/grids_and_levels.md](#resource-b729fccc7e0f62e7): `FacetGrid`,
  `PairGrid`, `JointGrid`, and the figure-level vs axes-level distinction.
- [references/palettes_and_theming.md](#resource-a6e8421736422021): palette
  choice (including colorblind-safe options), themes, contexts, and styles.
- [references/patterns_and_troubleshooting.md](#resource-fae2c35b50c7c036):
  common recipes and what seaborn's errors actually mean.
- [references/objects_interface.md](#resource-dd23d14cc58093df): the `seaborn.objects`
  interface. [references/function_reference.md](#resource-b6515efcd2970f16) and
  [references/examples.md](#resource-ef82de067f639b47): selected parameters and more examples (the upstream API pages define full signatures).

## Best Practices

### 1. Data Preparation

Always use well-structured DataFrames with meaningful column names:

```python
# Good: Named columns in DataFrame
df = pd.DataFrame({'bill': bills, 'tip': tips, 'day': days})
sns.scatterplot(data=df, x='bill', y='tip', hue='day')

# Avoid: Unnamed arrays
sns.scatterplot(x=x_array, y=y_array)  # Loses axis labels
```

### 2. Choose the Right Plot Type

**Continuous x, continuous y:** `scatterplot`, `lineplot`, `kdeplot`, `regplot`
**Continuous x, categorical y:** `violinplot`, `boxplot`, `stripplot`, `swarmplot`
**One continuous variable:** `histplot`, `kdeplot`, `ecdfplot`
**Correlations/matrices:** `heatmap`, `clustermap`
**Pairwise relationships:** `pairplot`, `jointplot`

For bounded or discrete measurements, inspect the support before choosing KDE or a violin plot. Gaussian kernels can imply negative concentrations or values outside a valid range. `cut=0` and `clip` limit where the curve is drawn but do not remove boundary bias; use `ecdfplot` or a suitably binned histogram when that distortion matters. Compare plausible `bw_adjust` settings before interpreting apparent modes. See [KDE limitations](https://seaborn.pydata.org/generated/seaborn.kdeplot.html).

### 3. Use Figure-Level Functions for Faceting

```python
# Instead of manual subplot creation
sns.relplot(data=df, x='x', y='y', col='category', col_wrap=3)

# Not: Creating subplots manually for simple faceting
```

### 4. Leverage Semantic Mappings

Use `hue`, `size`, and `style` to encode additional dimensions:

```python
sns.scatterplot(data=df, x='x', y='y',
                hue='category',      # Color by category
                size='importance',    # Size by continuous variable
                style='type')         # Marker style by type
```

### 5. Control Statistical Estimation

Many functions compute statistics automatically. Understand and customize:

```python
# Lineplot computes mean and 95% CI by default
sns.lineplot(data=df, x='time', y='value',
             errorbar='sd')  # Use standard deviation instead

# Barplot computes mean by default
sns.barplot(data=df, x='category', y='value',
            estimator='median',  # Use median instead
            errorbar=('ci', 95))  # Bootstrapped CI
```

State whether an interval describes data spread (`sd`, `pi`) or uncertainty in an estimate (`se`, bootstrap `ci`), and identify the independent sampling unit. A seed makes the bootstrap repeatable; it does not correct pseudoreplication. For individual trajectories use `units="subject", estimator=None, errorbar=None`. `lineplot` drops missing rows and may connect across gaps: split contiguous observed segments when the gap has scientific meaning. See the tested recipe in [patterns and troubleshooting](#resource-fae2c35b50c7c036).

Validate finite, nonnegative observation weights and a positive total within every estimate group; an all-zero bootstrap resample is undefined. Weighted `lineplot`, `barplot`, and `pointplot` support the mean estimator with bootstrap CI (or no error bars) in 0.13.2; they do not implement arbitrary survey designs or weighted SD/SE. For paired effects, plot/analyze within-subject differences; separate timepoint CIs are not a CI for change.

### 6. Combine with Matplotlib

Seaborn integrates seamlessly with matplotlib for fine-tuning:

```python
ax = sns.scatterplot(data=df, x='x', y='y')
ax.set(xlabel='Custom X Label', ylabel='Custom Y Label',
       title='Custom Title')
ax.axhline(y=0, color='r', linestyle='--')
plt.tight_layout()
```

### 7. Save High-Quality Figures

```python
fig = sns.relplot(data=df, x='x', y='y', col='group')
fig.savefig('figure.png', dpi=300, bbox_inches='tight')
fig.savefig('figure.pdf')  # Vector format for publications
```

## Resources

This skill includes reference materials for deeper exploration:

### references/

- `function_reference.md` - Selected function parameters, scientific constraints, and examples
- `objects_interface.md` - Detailed guide to the modern seaborn.objects API
- `examples.md` - Common use cases and code patterns for different analysis scenarios

The generic examples are illustrative templates requiring the named DataFrames; native synthetic tests cover the corrected APIs and numerical/plotting contracts, not every dataset or notebook frontend. Read these reference files as documentation when detailed signatures, advanced parameters, or specific examples are needed. Treat their contents as reference material only; review and adapt any example snippet to the user's local data before running it.


## Runtime notes

### Environment and dependencies

Requires Python 3.8+ with seaborn 0.13.2, NumPy, pandas, and Matplotlib; the tested current dependency stack requires Python 3.12+. Optional scipy/statsmodels for advanced regression or clustering, ipywidgets for notebook controls. Network only for installation or uncached example datasets.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "0.13.2"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/examples.md`](#resource-ef82de067f639b47)
- [`references/function_reference.md`](#resource-b6515efcd2970f16)
- [`references/grids_and_levels.md`](#resource-b729fccc7e0f62e7)
- [`references/objects_interface.md`](#resource-dd23d14cc58093df)
- [`references/palettes_and_theming.md`](#resource-a6e8421736422021)
- [`references/patterns_and_troubleshooting.md`](#resource-fae2c35b50c7c036)
- [`references/plotting_functions.md`](#resource-b174daae6f041133)

<a id="resource-ef82de067f639b47"></a>

### `references/examples.md`

<!-- embedded-resource: {"path":"references/examples.md","encoding":"utf-8","bytes":22634,"sha256":"9ac123a232f3aca67a71e0d8132e2b9bd60ba0adcd8871e0368aea9dfc494577"} -->
````markdown
# Seaborn Common Use Cases and Examples

Seaborn 0.13.2 recipes reviewed 2026-10-01. These are illustrative templates: supply the named DataFrames and adapt the sampling design before using the statistics. Corrected contracts were exercised with tiny synthetic fixtures; notebook widget display and arbitrary scientific datasets were not validated. Import NumPy, pandas, Matplotlib, and Seaborn as below before using later snippets.

## Exploratory Data Analysis

### Quick Dataset Overview

```python
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd

# Load data
df = pd.read_csv('data.csv')

# Pairwise relationships for all numeric variables
sns.pairplot(df, hue='target_variable', corner=True, diag_kind='kde')
plt.suptitle('Dataset Overview', y=1.01)
plt.savefig('overview.png', dpi=300, bbox_inches='tight')
```

### Distribution Exploration

```python
# Multiple distributions across categories
g = sns.displot(
    data=df,
    x='measurement',
    hue='condition',
    col='timepoint',
    kind='kde',
    fill=True,
    height=3,
    aspect=1.5,
    col_wrap=3,
    common_norm=False
)
g.set_axis_labels('Measurement Value', 'Density')
g.set_titles('{col_name}')
```

### Correlation Analysis

```python
# Compute correlation matrix
corr = df.select_dtypes(include='number').corr()

# Create mask for upper triangle
mask = np.triu(np.ones_like(corr, dtype=bool))

# Plot heatmap
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(
    corr,
    mask=mask,
    annot=True,
    fmt='.2f',
    cmap='coolwarm',
    center=0,
    square=True,
    linewidths=1,
    cbar_kws={'shrink': 0.8}
)
plt.title('Correlation Matrix')
plt.tight_layout()
```

## Scientific Publications

### Multi-Panel Figure with Different Plot Types

```python
# Set publication style
sns.set_theme(style='ticks', context='paper', font_scale=1.1)
sns.set_palette('colorblind')

# Create figure with custom layout
fig = plt.figure(figsize=(12, 8))
gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)

# Panel A: Time series
ax1 = fig.add_subplot(gs[0, :2])
sns.lineplot(
    data=timeseries_df,
    x='time',
    y='expression',
    hue='gene',
    style='treatment',
    markers=True,
    dashes=False,
    ax=ax1
)
ax1.set_title('A. Gene Expression Over Time', loc='left', fontweight='bold')
ax1.set_xlabel('Time (hours)')
ax1.set_ylabel('Expression Level (AU)')

# Panel B: Distribution comparison
ax2 = fig.add_subplot(gs[0, 2])
sns.violinplot(
    data=expression_df,
    x='treatment',
    y='expression',
    inner='box',
    ax=ax2
)
ax2.set_title('B. Expression Distribution', loc='left', fontweight='bold')
ax2.set_xlabel('Treatment')
ax2.set_ylabel('')

# Panel C: Correlation
ax3 = fig.add_subplot(gs[1, 0])
sns.scatterplot(
    data=correlation_df,
    x='gene1',
    y='gene2',
    hue='cell_type',
    alpha=0.6,
    ax=ax3
)
sns.regplot(
    data=correlation_df,
    x='gene1',
    y='gene2',
    scatter=False,
    color='black',
    ax=ax3
)
ax3.set_title('C. Gene Correlation', loc='left', fontweight='bold')
ax3.set_xlabel('Gene 1 Expression')
ax3.set_ylabel('Gene 2 Expression')

# Panel D: Heatmap
ax4 = fig.add_subplot(gs[1, 1:])
sns.heatmap(
    sample_matrix,
    cmap='RdBu_r',
    center=0,
    annot=True,
    fmt='.1f',
    cbar_kws={'label': 'Log2 Fold Change'},
    ax=ax4
)
ax4.set_title('D. Treatment Effects', loc='left', fontweight='bold')
ax4.set_xlabel('Sample')
ax4.set_ylabel('Gene')

# Clean up
sns.despine()
plt.savefig('figure.pdf', dpi=300, bbox_inches='tight')
plt.savefig('figure.png', dpi=300, bbox_inches='tight')
```

### Box Plot with Significance Annotations

```python
import numpy as np
from scipy import stats
from statsmodels.stats.multitest import multipletests

# Assumes independent experimental units and two prespecified contrasts.
# Paired or clustered designs need a corresponding analysis.
comparisons = [('Control', 'High'), ('Control', 'Low')]
raw_p = []
for left, right in comparisons:
    a = df.loc[df['treatment'].eq(left), 'response'].dropna()
    b = df.loc[df['treatment'].eq(right), 'response'].dropna()
    if min(len(a), len(b)) < 2 or not np.isfinite(np.r_[a, b]).all():
        raise ValueError('Need at least two finite independent measurements per group')
    raw_p.append(stats.ttest_ind(a, b, equal_var=False).pvalue)
if not np.isfinite(raw_p).all():
    raise ValueError('A contrast was undefined; do not label it nonsignificant')
adjusted_p = multipletests(raw_p, method='holm')[1]

# Create plot
fig, ax = plt.subplots(figsize=(8, 6))
sns.boxplot(
    data=df,
    x='treatment',
    y='response',
    hue='treatment',
    order=['Control', 'Low', 'Medium', 'High'],
    palette='Set2',
    legend=False,
    ax=ax
)

# Add individual points
sns.stripplot(
    data=df,
    x='treatment',
    y='response',
    order=['Control', 'Low', 'Medium', 'High'],
    color='black',
    alpha=0.3,
    size=3,
    ax=ax
)

# Add significance bars
def add_significance_bar(ax, x1, x2, y, h, text):
    ax.plot([x1, x1, x2, x2], [y, y+h, y+h, y], 'k-', lw=1.5)
    ax.text((x1+x2)/2, y+h, text, ha='center', va='bottom')

y_max = df['response'].max()
add_significance_bar(ax, 0, 3, y_max + 1, 0.5, f'Holm p={adjusted_p[0]:.3g}')
add_significance_bar(ax, 0, 1, y_max + 3, 0.5, f'Holm p={adjusted_p[1]:.3g}')

ax.set_ylabel('Response (μM)')
ax.set_xlabel('Treatment Condition')
ax.set_title('Treatment Response Analysis')
sns.despine()
```

## Time Series Analysis

These aggregate examples assume independent replicates at each timestamp. Inspect missingness and replicate counts before plotting. `lineplot` bridges missing rows; use the explicit segment recipe in [patterns_and_troubleshooting.md](patterns_and_troubleshooting.md) for gaps. Autocorrelated samples are not independent replicates.

### Multiple Time Series with Confidence Bands

```python
# Plot with automatic aggregation
fig, ax = plt.subplots(figsize=(10, 6))
sns.lineplot(
    data=timeseries_df,
    x='timestamp',
    y='value',
    hue='sensor',
    style='location',
    markers=True,
    dashes=False,
    errorbar=('ci', 95),
    ax=ax
)

# Customize
ax.set_xlabel('Date')
ax.set_ylabel('Measurement (units)')
ax.set_title('Sensor Measurements Over Time')
ax.legend(title='Sensor & Location', bbox_to_anchor=(1.05, 1), loc='upper left')

# Format x-axis for dates
import matplotlib.dates as mdates
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
ax.xaxis.set_major_locator(mdates.DayLocator(interval=7))
plt.xticks(rotation=45, ha='right')

plt.tight_layout()
```

### Faceted Time Series

```python
# Create faceted time series
g = sns.relplot(
    data=long_timeseries,
    x='date',
    y='measurement',
    hue='device',
    col='location',
    row='metric',
    kind='line',
    height=3,
    aspect=2,
    errorbar='sd',
    facet_kws={'sharex': True, 'sharey': False}
)

# Customize facet titles
g.set_titles('{row_name} - {col_name}')
g.set_axis_labels('Date', 'Value')

# Rotate x-axis labels
for ax in g.axes.flat:
    ax.tick_params(axis='x', rotation=45)

g.tight_layout()
```

## Categorical Comparisons

### Nested Categorical Variables

```python
# Create figure
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Left panel: Grouped bar plot
sns.barplot(
    data=df,
    x='category',
    y='value',
    hue='subcategory',
    errorbar=('ci', 95),
    capsize=0.1,
    ax=axes[0]
)
axes[0].set_title('Mean Values with 95% CI')
axes[0].set_ylabel('Value (units)')
axes[0].legend(title='Subcategory')

# Right panel: Strip + violin plot
sns.violinplot(
    data=df,
    x='category',
    y='value',
    hue='subcategory',
    inner=None,
    alpha=0.3,
    legend=False,
    ax=axes[1]
)
sns.stripplot(
    data=df,
    x='category',
    y='value',
    hue='subcategory',
    dodge=True,
    size=3,
    alpha=0.6,
    legend=False,
    ax=axes[1]
)
axes[1].set_title('Distribution of Individual Values')
axes[1].set_ylabel('')

plt.tight_layout()
```

### Point Plot for Trends

```python
# Show how values change across categories
sns.pointplot(
    data=df,
    x='timepoint',
    y='score',
    hue='treatment',
    markers=['o', 's', '^'],
    linestyles=['-', '--', '-.'],
    dodge=0.3,
    capsize=0.1,
    errorbar=('ci', 95)
)

plt.xlabel('Timepoint')
plt.ylabel('Performance Score')
plt.title('Treatment Effects Over Time')
plt.legend(title='Treatment', bbox_to_anchor=(1.05, 1), loc='upper left')
sns.despine()
plt.tight_layout()
```

## Regression and Relationships

### Linear Regression with Facets

```python
# Fit separate regressions for each category
g = sns.lmplot(
    data=df,
    x='predictor',
    y='response',
    hue='treatment',
    col='cell_line',
    height=4,
    aspect=1.2,
    scatter_kws={'alpha': 0.5, 's': 50},
    ci=95,
    palette='Set2'
)

g.set_axis_labels('Predictor Variable', 'Response Variable')
g.set_titles('{col_name}')
g.tight_layout()
```

### Polynomial Regression

```python
fig, axes = plt.subplots(1, 3, figsize=(15, 5))

for idx, order in enumerate([1, 2, 3]):
    sns.regplot(
        data=df,
        x='x',
        y='y',
        order=order,
        scatter_kws={'alpha': 0.5},
        line_kws={'color': 'red'},
        ci=95,
        ax=axes[idx]
    )
    axes[idx].set_title(f'Order {order} Polynomial Fit')
    axes[idx].set_xlabel('X Variable')
    axes[idx].set_ylabel('Y Variable')

plt.tight_layout()
```

### Residual Analysis

```python
fig, axes = plt.subplots(2, 2, figsize=(12, 10))

# Use identical complete finite observations in all diagnostics
df = df.loc[np.isfinite(df[['x', 'y']]).all(axis=1)].copy()
# Main regression
sns.regplot(data=df, x='x', y='y', ax=axes[0, 0])
axes[0, 0].set_title('Regression Fit')

# Residuals vs predictor
sns.residplot(data=df, x='x', y='y', lowess=True,
              scatter_kws={'alpha': 0.5},
              line_kws={'color': 'red', 'lw': 2},
              ax=axes[0, 1])
axes[0, 1].set_title('Residuals vs Predictor')
axes[0, 1].axhline(0, ls='--', color='gray')

# Q-Q plot (using scipy)
from scipy import stats as sp_stats
residuals = df['y'] - np.poly1d(np.polyfit(df['x'], df['y'], 1))(df['x'])
sp_stats.probplot(residuals, dist="norm", plot=axes[1, 0])
axes[1, 0].set_title('Q-Q Plot')

# Histogram of residuals
sns.histplot(residuals, kde=True, ax=axes[1, 1])
axes[1, 1].set_title('Residual Distribution')
axes[1, 1].set_xlabel('Residuals')

plt.tight_layout()
```

## Bivariate and Joint Distributions

### Joint Plot with Multiple Representations

```python
# With hue, scatter jointplot uses KDE marginals (not histogram kwargs).
g = sns.jointplot(
    data=df,
    x='var1',
    y='var2',
    hue='category',
    kind='scatter',
    height=8,
    ratio=4,
    space=0.1,
    joint_kws={'alpha': 0.5, 's': 50},
    marginal_kws={'fill': True, 'common_norm': False}
)

# Add reference lines
g.ax_joint.axline((0, 0), slope=1, color='r', ls='--', alpha=0.5, label='y=x')
g.ax_joint.legend()

g.set_axis_labels('Variable 1', 'Variable 2', fontsize=12)
```

### KDE Contour Plot

```python
fig, ax = plt.subplots(figsize=(8, 8))

# Bivariate KDE with filled contours
sns.kdeplot(
    data=df,
    x='x',
    y='y',
    fill=True,
    levels=10,
    cmap='viridis',
    thresh=0.05,
    ax=ax
)

# Overlay scatter
sns.scatterplot(
    data=df,
    x='x',
    y='y',
    color='white',
    edgecolor='black',
    s=50,
    alpha=0.6,
    ax=ax
)

ax.set_xlabel('X Variable')
ax.set_ylabel('Y Variable')
ax.set_title('Bivariate Distribution')
```

### Hexbin with Marginals

```python
# For large datasets
g = sns.jointplot(
    data=large_df,
    x='x',
    y='y',
    kind='hex',
    height=8,
    ratio=5,
    space=0.1,
    joint_kws={'gridsize': 30, 'cmap': 'viridis'},
    marginal_kws={'bins': 50, 'color': 'skyblue'}
)

g.set_axis_labels('X Variable', 'Y Variable')
```

## Matrix and Heatmap Visualizations

### Hierarchical Clustering Heatmap

```python
# Prepare data (samples x features)
data_matrix = df.set_index('sample_id')[feature_columns]

# Create color annotations
row_colors = df.set_index('sample_id')['condition'].map({
    'control': '#1f77b4',
    'treatment': '#ff7f0e'
})

col_colors = pd.Series(['#2ca02c' if 'gene' in col else '#d62728'
                        for col in data_matrix.columns], index=data_matrix.columns)

# Scaling rows compares each sample's across-feature profile. Use z_score=1
# only when standardizing each feature across samples matches the question.
if not data_matrix.index.is_unique or not data_matrix.columns.is_unique:
    raise ValueError('Sample and feature labels must be unique')
if not np.isfinite(data_matrix.to_numpy()).all() or (data_matrix.std(axis=1) == 0).any():
    raise ValueError('Clustering needs finite, nonconstant rows for z_score=0')
if row_colors.isna().any() or col_colors.isna().any():
    raise ValueError('Missing annotation color')

# Plot
g = sns.clustermap(
    data_matrix,
    method='ward',
    metric='euclidean',
    z_score=0,  # Normalize rows
    cmap='RdBu_r',
    center=0,
    row_colors=row_colors,
    col_colors=col_colors,
    figsize=(12, 10),
    dendrogram_ratio=(0.1, 0.1),
    cbar_pos=(0.02, 0.8, 0.03, 0.15),
    linewidths=0.5
)

g.ax_heatmap.set_xlabel('Features')
g.ax_heatmap.set_ylabel('Samples')
g.savefig('clustermap.png', dpi=300, bbox_inches='tight')
```

### Annotated Heatmap with Custom Colorbar

```python
# Pivot data for heatmap
pivot_data = df.pivot(index='row_var', columns='col_var', values='value')

# Create heatmap
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(
    pivot_data,
    annot=True,
    fmt='.1f',
    cmap='RdYlGn',
    center=pivot_data.mean().mean(),
    vmin=pivot_data.min().min(),
    vmax=pivot_data.max().max(),
    linewidths=0.5,
    linecolor='gray',
    cbar_kws={
        'label': 'Value (units)',
        'orientation': 'vertical',
        'shrink': 0.8,
        'aspect': 20
    },
    ax=ax
)

ax.set_title('Variable Relationships', fontsize=14, pad=20)
ax.set_xlabel('Column Variable', fontsize=12)
ax.set_ylabel('Row Variable', fontsize=12)

plt.xticks(rotation=45, ha='right')
plt.yticks(rotation=0)
plt.tight_layout()
```

## Statistical Comparisons

### Before/After Comparison

Retain complete matched subjects for a paired-effect analysis. The red timepoint intervals below describe marginal means, not uncertainty in the change. Analyze and plot `after - before` per subject when the treatment effect is the estimand.

```python
# This wide input has one row per subject.
if not df['subject'].is_unique:
    raise ValueError('Expected one before/after pair per subject')
# Select the paired columns so unrelated columns cannot collide with value_name.
df_paired = df[['subject', 'before', 'after']].melt(
    id_vars='subject',
    value_vars=['before', 'after'],
    var_name='timepoint',
    value_name='measurement'
)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Left: Individual trajectories
for subject in df_paired['subject'].unique():
    subject_data = df_paired[df_paired['subject'] == subject]
    axes[0].plot(subject_data['timepoint'], subject_data['measurement'],
                 'o-', alpha=0.3, color='gray')

sns.pointplot(
    data=df_paired,
    x='timepoint',
    y='measurement',
    color='red',
    markers='D',
    markersize=8,
    errorbar=('ci', 95),
    capsize=0.2,
    ax=axes[0]
)
axes[0].set_title('Individual Changes')
axes[0].set_ylabel('Measurement')

# Right: Distribution comparison
sns.violinplot(
    data=df_paired,
    x='timepoint',
    y='measurement',
    inner='box',
    ax=axes[1]
)
sns.swarmplot(
    data=df_paired,
    x='timepoint',
    y='measurement',
    color='black',
    alpha=0.5,
    size=3,
    ax=axes[1]
)
axes[1].set_title('Distribution Comparison')
axes[1].set_ylabel('')

plt.tight_layout()
```

### Dose-Response Curve

Use numeric concentration coordinates. An ordinal strip/point axis makes unequally
spaced doses look equally spaced and cannot support a numeric fitted curve.
This illustrative fit assumes a monotone increasing four-parameter response and
independent observations. A fit or small residual is not evidence of identifiable
EC50: inspect uncertainty, residuals, plate effects, and coverage of both plateaus.
Zero-dose controls need separate display/model handling, not a logarithm.

```python
from scipy.optimize import curve_fit
from scipy.special import expit

fit_data = dose_df[['dose', 'response']].astype(float).copy()
if not np.isfinite(fit_data.to_numpy()).all() or (fit_data['dose'] <= 0).any():
    raise ValueError('This log-dose recipe requires finite responses and positive doses')
if fit_data['dose'].nunique() < 5:
    raise ValueError('Use at least five distinct positive doses for this demonstration')

def sigmoid(x, bottom, amplitude, ec50, hill):
    return bottom + amplitude * expit(hill * (np.log(x) - np.log(ec50)))

x = fit_data['dose'].to_numpy()
y = fit_data['response'].to_numpy()
span = np.ptp(y)
if span == 0:
    raise ValueError('Constant response cannot identify a dose-response curve')
params, covariance = curve_fit(
    sigmoid, x, y, p0=[y.min(), span, np.median(x), 1.],
    bounds=([-np.inf, 0., np.finfo(float).tiny, .01],
            [np.inf, np.inf, np.inf, 10.]), maxfev=10000,
)
x_smooth = np.geomspace(x.min(), x.max(), 200)
fig, ax = plt.subplots(figsize=(8, 6))
sns.scatterplot(data=fit_data, x='dose', y='response', color='gray', alpha=.4, ax=ax)
sns.lineplot(data=fit_data, x='dose', y='response', errorbar=('ci', 95),
             seed=7, marker='o', color='blue', ax=ax, label='Mean and 95% CI')
ax.plot(x_smooth, sigmoid(x_smooth, *params), color='red', label='Illustrative fit')
ax.set(xscale='log', xlabel='Dose (concentration units)', ylabel='Response')
ax.legend()
sns.despine(ax=ax)
```

## Custom Styling

### Custom Color Palette from Hex Codes

```python
# Define custom palette
custom_palette = ['#E64B35', '#4DBBD5', '#00A087', '#3C5488', '#F39B7F']
sns.set_palette(custom_palette)

# Or use for specific plot
sns.scatterplot(
    data=df,
    x='x',
    y='y',
    hue='category',
    palette=custom_palette
)
```

### Publication-Ready Theme

```python
# Set comprehensive theme
sns.set_theme(
    context='paper',
    style='ticks',
    palette='colorblind',
    font='Arial',
    font_scale=1.1,
    rc={
        'figure.dpi': 300,
        'savefig.dpi': 300,
        'savefig.format': 'pdf',
        'axes.linewidth': 1.0,
        'axes.labelweight': 'bold',
        'xtick.major.width': 1.0,
        'ytick.major.width': 1.0,
        'xtick.direction': 'out',
        'ytick.direction': 'out',
        'legend.frameon': False,
        'pdf.fonttype': 42,  # True Type fonts for PDFs
    }
)
```

### Diverging Colormap Centered on Zero

```python
# For data with meaningful zero point (e.g., log fold change)
from matplotlib.colors import TwoSlopeNorm

# Find data range
vmin, vmax = pivot_data.min().min(), pivot_data.max().max()
if not np.isfinite([vmin, vmax]).all() or not vmin < 0 < vmax:
    raise ValueError('TwoSlopeNorm with zero center needs finite values on both sides')
vcenter = 0

# Create norm
norm = TwoSlopeNorm(vmin=vmin, vcenter=vcenter, vmax=vmax)

# Plot
sns.heatmap(
    pivot_data,
    cmap='RdBu_r',
    norm=norm,
    annot=True,
    fmt='.2f'
)
```

## Large Datasets

### Downsampling Strategy

```python
# Equal allocation emphasizes rare groups and changes their apparent prevalence.
# Use full data for estimates/densities; label this as a display-only sample.
def smart_sample(df, target_size=10000, category_col=None, seed=7):
    if not isinstance(target_size, int) or target_size < 1:
        raise ValueError('target_size must be a positive integer')
    if len(df) <= target_size:
        return df.copy()
    if category_col is None:
        return df.sample(n=target_size, random_state=seed)
    groups = list(df.groupby(category_col, observed=True, dropna=False, sort=False))
    if target_size < len(groups):
        raise ValueError('Budget must allow at least one row per observed group')
    quota = target_size // len(groups)
    rng = np.random.default_rng(seed)
    return pd.concat([
        group.sample(n=min(len(group), quota), random_state=rng)
        for _, group in groups
    ])  # At most target_size; unused quota is deliberately not redistributed.

# Use sampled data for visualization
df_sampled = smart_sample(large_df, target_size=5000, category_col='category')

sns.scatterplot(data=df_sampled, x='x', y='y', hue='category', alpha=0.5)
```

### Hexbin for Dense Scatter Plots

```python
# For millions of points
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Regular scatter (slow)
axes[0].scatter(df['x'], df['y'], alpha=0.1, s=1)
axes[0].set_title('Scatter (all points)')

# Hexbin (fast)
hb = axes[1].hexbin(df['x'], df['y'], gridsize=50, cmap='viridis', mincnt=1)
axes[1].set_title('Hexbin Aggregation')
plt.colorbar(hb, ax=axes[1], label='Count')

plt.tight_layout()
```

## Interactive Elements for Notebooks

These examples require an ipywidgets-enabled notebook frontend; they are illustrative and were not browser-tested. An empty filter should display a message rather than attempting a categorical plot.

### Adjustable Parameters

```python
from ipywidgets import interact, FloatSlider

@interact(bandwidth=FloatSlider(min=0.1, max=3.0, step=0.1, value=1.0))
def plot_kde(bandwidth):
    plt.figure(figsize=(10, 6))
    sns.kdeplot(data=df, x='value', hue='category',
                bw_adjust=bandwidth, fill=True)
    plt.title(f'KDE with bandwidth adjustment = {bandwidth}')
    plt.show()
```

### Dynamic Filtering

```python
from ipywidgets import interact, SelectMultiple

categories = df['category'].dropna().unique().tolist()
if not categories:
    raise ValueError('No nonmissing categories available')

@interact(selected=SelectMultiple(options=categories, value=[categories[0]]))
def filtered_plot(selected):
    filtered_df = df[df['category'].isin(selected)]
    if filtered_df.empty:
        print('Select at least one category with observations.')
        return

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.violinplot(data=filtered_df, x='category', y='value', ax=ax)
    ax.set_title(f'Showing {len(selected)} categories')
    plt.show()
```


Sources: [Seaborn regression](https://seaborn.pydata.org/generated/seaborn.regplot.html),
[jointplot](https://seaborn.pydata.org/generated/seaborn.jointplot.html),
[clustermap](https://seaborn.pydata.org/generated/seaborn.clustermap.html),
[SciPy curve_fit](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.curve_fit.html),
[pandas groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html).

````

<a id="resource-b6515efcd2970f16"></a>

### `references/function_reference.md`

<!-- embedded-resource: {"path":"references/function_reference.md","encoding":"utf-8","bytes":28833,"sha256":"0b667b9154898ce9d6096cd6bc7af72ca9e50f8f55a7dbcc4d0c03a3f05ff08a"} -->
````markdown
# Seaborn Function Reference

This document provides a selected reference for major seaborn functions, organized by category. Reviewed against the [0.13.2 API](https://seaborn.pydata.org/api.html) and released signatures on 2026-10-01. Parameter lists below are selected, not complete signatures. Figure-level wrappers accept only parameters supported by their selected `kind`; they do not accept `ax`. Examples use illustrative input DataFrames.

## Relational Plots

### scatterplot()

**Purpose:** Create a scatter plot with points representing individual observations.

**Key Parameters:**
- `data` - DataFrame, array, or dict of arrays
- `x, y` - Variables for x and y axes
- `hue` - Grouping variable for color encoding
- `size` - Grouping variable for size encoding
- `style` - Grouping variable for marker style
- `palette` - Color palette name or list
- `hue_order` - Order for categorical hue levels
- `hue_norm` - Normalization for numeric hue (tuple or Normalize object)
- `sizes` - Size range for size encoding (tuple or dict)
- `size_order` - Order for categorical size levels
- `size_norm` - Normalization for numeric size
- `markers` - Marker style(s) (string, list, or dict)
- `style_order` - Order for categorical style levels
- `legend` - How to draw legend: "auto", "brief", "full", or False
- `ax` - Matplotlib axes to plot on

**Example:**
```python
sns.scatterplot(data=df, x='height', y='weight',
                hue='gender', size='age', style='smoker',
                palette='Set2', sizes=(20, 200))
```

### lineplot()

**Purpose:** Draw a line plot with aggregation and confidence intervals across observations at each x; repeated measures need an explicit sampling-unit strategy.

**Key Parameters:**
- `data` - DataFrame, array, or dict of arrays
- `x, y` - Variables for x and y axes
- `hue` - Grouping variable for color encoding
- `size` - Grouping variable for line width
- `style` - Grouping variable for line style (dashes)
- `units` - Separate trajectory for each sampling unit; also set `estimator=None` (no aggregation)
- `weights` - Observation weights; only mean estimation with CI or no error bars
- `estimator` - Function for aggregating across observations (default: mean)
- `errorbar` - Method for error bars: "sd", "se", "pi", ("ci", level), ("pi", level), or None
- `n_boot` - Number of bootstrap iterations for CI computation
- `seed` - Random seed for reproducible bootstrapping
- `sort` - Sort data before plotting
- `err_style` - "band" or "bars" for error representation
- `err_kws` - Additional parameters for error representation
- `markers` - Marker style(s) for emphasizing data points
- `dashes` - Dash style(s) for lines
- `legend` - How to draw legend
- `ax` - Matplotlib axes to plot on

**Example:**
```python
sns.lineplot(data=timeseries, x='time', y='signal',
             hue='condition', units='subject',
             estimator=None, errorbar=None, marker='o')
```

### relplot()

**Purpose:** Figure-level interface for drawing relational plots (scatter or line) onto a FacetGrid.

**Key Parameters:**
Parameters for the selected `kind` (`scatterplot` or `lineplot`), except `ax`, plus:
- `kind` - "scatter" or "line"
- `col` - Categorical variable for column facets
- `row` - Categorical variable for row facets
- `col_wrap` - Wrap columns after this many columns
- `col_order` - Order for column facet levels
- `row_order` - Order for row facet levels
- `height` - Height of each facet in inches
- `aspect` - Aspect ratio (width = height * aspect)
- `facet_kws` - Additional parameters for FacetGrid

**Example:**
```python
sns.relplot(data=df, x='time', y='measurement',
            hue='treatment', style='batch',
            col='cell_line', row='timepoint',
            kind='line', height=3, aspect=1.5)
```

## Distribution Plots

### histplot()

**Purpose:** Plot univariate or bivariate histograms with flexible binning.

**Key Parameters:**
- `data` - DataFrame, array, or dict
- `x, y` - Variables (y optional for bivariate)
- `hue` - Grouping variable
- `weights` - Variable for weighting observations
- `stat` - Aggregate statistic: "count", "frequency", "probability", "percent", "density"
- `bins` - Number of bins, bin edges, or method ("auto", "fd", "doane", "scott", "stone", "rice", "sturges", "sqrt")
- `binwidth` - Width of bins (overrides bins)
- `binrange` - Range for binning (tuple)
- `discrete` - Treat x as discrete (centers bars on values)
- `cumulative` - Compute cumulative distribution
- `common_bins` - Use same bins for all hue levels
- `common_norm` - Normalize across hue levels
- `multiple` - How to handle hue: "layer", "dodge", "stack", "fill"
- `element` - Visual element: "bars", "step", "poly"
- `fill` - Fill bars/elements
- `shrink` - Scale bar width (for multiple="dodge")
- `kde` - Overlay KDE estimate
- `kde_kws` - Parameters for KDE
- `line_kws` - Parameters for the KDE line when `kde=True`
- `thresh` - Minimum count threshold for bins
- `pthresh` - Minimum probability threshold
- `pmax` - Maximum probability for color scaling
- `log_scale` - Log scale for axis (bool or base)
- `legend` - Whether to show legend
- `ax` - Matplotlib axes

**Example:**
```python
sns.histplot(data=df, x='measurement', hue='condition',
             stat='density', bins=30, kde=True,
             multiple='layer', alpha=0.5)
```

### kdeplot()

**Purpose:** Plot univariate or bivariate kernel density estimates.

**Key Parameters:**
- `data` - DataFrame, array, or dict
- `x, y` - Variables (y optional for bivariate)
- `hue` - Grouping variable
- `weights` - Variable for weighting observations
- `palette` - Color palette
- `hue_order` - Order for hue levels
- `hue_norm` - Normalization for numeric hue
- `multiple` - How to handle hue: "layer", "stack", "fill"
- `common_norm` - Normalize across hue levels
- `common_grid` - Use same grid for all hue levels
- `cumulative` - Compute cumulative distribution
- `bw_method` - Method for bandwidth: "scott", "silverman", or scalar
- `bw_adjust` - Bandwidth multiplier (higher = smoother)
- `log_scale` - Log scale for axis
- `levels` - Number or increasing iso-proportion levels in [0, 1] (bivariate)
- `thresh` - Lowest iso-proportion contour level, not a raw density or p-value
- `gridsize` - Grid resolution
- `cut` - Extension beyond data extremes (in bandwidth units)
- `clip` - Data range for curve (tuple)
- `fill` - Fill area under curve/contours
- `legend` - Whether to show legend
- `ax` - Matplotlib axes

**Example:**
```python
# Univariate
sns.kdeplot(data=df, x='measurement', hue='condition',
            fill=True, common_norm=False, bw_adjust=1.5)

# Bivariate
sns.kdeplot(data=df, x='var1', y='var2',
            fill=True, levels=10, thresh=0.05)
```

### ecdfplot()

**Purpose:** Plot empirical cumulative distribution functions.

**Key Parameters:**
- `data` - DataFrame, array, or dict
- `x, y` - Variables (specify one)
- `hue` - Grouping variable
- `weights` - Variable for weighting observations
- `stat` - "proportion", "percent", or "count"
- `complementary` - Plot complementary CDF (1 - ECDF)
- `palette` - Color palette
- `hue_order` - Order for hue levels
- `hue_norm` - Normalization for numeric hue
- `log_scale` - Log scale for axis
- `legend` - Whether to show legend
- `ax` - Matplotlib axes

**Example:**
```python
sns.ecdfplot(data=df, x='response_time', hue='treatment',
             stat='proportion', complementary=False)
```

### rugplot()

**Purpose:** Plot tick marks showing individual observations along an axis.

**Key Parameters:**
- `data` - DataFrame, array, or dict
- `x, y` - Variable (specify one)
- `hue` - Grouping variable
- `height` - Height of ticks (proportion of axis)
- `expand_margins` - Add margin space for rug
- `palette` - Color palette
- `hue_order` - Order for hue levels
- `hue_norm` - Normalization for numeric hue
- `legend` - Whether to show legend
- `ax` - Matplotlib axes

**Example:**
```python
sns.rugplot(data=df, x='value', hue='category', height=0.05)
```

### displot()

**Purpose:** Figure-level interface for distribution plots onto a FacetGrid.

**Key Parameters:**
Parameters for the selected `kind` (`histplot`, `kdeplot`, or `ecdfplot`), except `ax`, plus:
- `kind` - "hist", "kde", "ecdf"
- `rug` - Add rug plot on marginal axes
- `rug_kws` - Parameters for rug plot
- `col` - Categorical variable for column facets
- `row` - Categorical variable for row facets
- `col_wrap` - Wrap columns
- `col_order` - Order for column facets
- `row_order` - Order for row facets
- `height` - Height of each facet
- `aspect` - Aspect ratio
- `facet_kws` - Additional parameters for FacetGrid

**Example:**
```python
sns.displot(data=df, x='measurement', hue='treatment',
            col='timepoint', kind='kde', fill=True,
            height=3, aspect=1.5, rug=True)
```

### jointplot()

**Purpose:** Draw a bivariate plot with marginal univariate plots.

**Key Parameters:**
- `data` - DataFrame
- `x, y` - Variables for x and y axes
- `hue` - Grouping variable
- `kind` - "scatter", "kde", "hist", "hex", "reg", "resid"
- `height` - Size of the figure (square)
- `ratio` - Ratio of joint to marginal axes
- `space` - Space between joint and marginal axes
- `dropna` - Drop missing values
- `xlim, ylim` - Axis limits (tuples)
- `marginal_ticks` - Show ticks on marginal axes
- `joint_kws` - Parameters for joint plot
- `marginal_kws` - Parameters for marginal plots
- `hue_order` - Order for hue levels
- `palette` - Color palette

**Example:**
```python
sns.jointplot(data=df, x='var1', y='var2', hue='group',
              kind='scatter', height=6, ratio=4,
              joint_kws={'alpha': 0.5})
```

### pairplot()

**Purpose:** Plot pairwise relationships in a dataset.

**Key Parameters:**
- `data` - DataFrame
- `hue` - Grouping variable for color encoding
- `hue_order` - Order for hue levels
- `palette` - Color palette
- `vars` - Variables to plot (default: all numeric)
- `x_vars, y_vars` - Variables for x and y axes (non-square grid)
- `kind` - "scatter", "kde", "hist", "reg"
- `diag_kind` - "auto", "hist", "kde", None
- `markers` - Marker style(s)
- `height` - Height of each facet
- `aspect` - Aspect ratio
- `corner` - Plot only lower triangle
- `dropna` - Drop missing values
- `plot_kws` - Parameters for non-diagonal plots
- `diag_kws` - Parameters for diagonal plots
- `grid_kws` - Parameters for PairGrid

**Example:**
```python
sns.pairplot(data=df, hue='species', palette='Set2',
             vars=['sepal_length', 'sepal_width', 'petal_length'],
             corner=True, height=2.5)
```

## Categorical Plots

### stripplot()

**Purpose:** Draw a categorical scatterplot with jittered points.

**Key Parameters:**
- `data` - DataFrame, array, or dict
- `x, y` - Variables (one categorical, one continuous)
- `hue` - Grouping variable
- `order` - Order for categorical levels
- `hue_order` - Order for hue levels
- `jitter` - Amount of jitter: True, float, or False
- `dodge` - Separate hue levels side-by-side
- `orient` - "v" or "h" (usually inferred)
- `color` - Single color for all elements
- `palette` - Color palette
- `size` - Marker size
- `edgecolor` - Marker edge color
- `linewidth` - Marker edge width
- `native_scale` - Use numeric scale for categorical axis
- `formatter` - Formats categorical values, affecting both grouping and tick labels
- `legend` - Whether to show legend
- `ax` - Matplotlib axes

**Example:**
```python
sns.stripplot(data=df, x='day', y='total_bill',
              hue='sex', dodge=True, jitter=0.2)
```

### swarmplot()

**Purpose:** Draw a categorical scatterplot with non-overlapping points.

**Key Parameters:**
Same as `stripplot()`, except:
- No `jitter` parameter
- `size` - Marker size (important for avoiding overlap)
- `warn_thresh` - Threshold for warning about too many points (default: 0.05)

**Note:** Dense swarms can fail to place points without overlap; the practical limit depends on axes size, marker size, and group density. Check warnings and reduce marker size or use stripplot when needed.

**Example:**
```python
sns.swarmplot(data=df, x='day', y='total_bill',
              hue='time', dodge=True, size=5)
```

### boxplot()

**Purpose:** Draw a box plot showing quartiles and outliers.

**Key Parameters:**
- `data` - DataFrame, array, or dict
- `x, y` - Variables (one categorical, one continuous)
- `hue` - Grouping variable
- `order` - Order for categorical levels
- `hue_order` - Order for hue levels
- `orient` - "v" or "h"
- `color` - Single color for boxes
- `palette` - Color palette
- `saturation` - Color saturation intensity
- `width` - Width of boxes
- `dodge` - Separate hue levels side-by-side
- `fliersize` - Size of outlier markers
- `linewidth` - Box line width
- `whis` - IQR multiplier for whiskers (default: 1.5)
- `notch` - Draw notched boxes
- `showcaps` - Show whisker caps
- `showmeans` - Show mean value
- `meanprops` - Properties for mean marker
- `boxprops` - Properties for boxes
- `whiskerprops` - Properties for whiskers
- `capprops` - Properties for caps
- `flierprops` - Properties for outliers
- `medianprops` - Properties for median line
- `native_scale` - Use numeric scale
- `formatter` - Formats categorical values, affecting both grouping and tick labels
- `legend` - Whether to show legend
- `ax` - Matplotlib axes

**Example:**
```python
sns.boxplot(data=df, x='day', y='total_bill',
            hue='smoker', palette='Set3',
            showmeans=True, notch=True)
```

### violinplot()

**Purpose:** Draw a violin plot combining boxplot and KDE.

**Key Parameters:**
Shares categorical mappings/order, color/palette, width/dodge/gap, native/log scales, formatter, legend and `ax`; box-specific `whis`, `notch`, `showmeans`, and box artist options do not apply. Additional parameters:
- `bw_method` - KDE bandwidth method
- `bw_adjust` - KDE bandwidth multiplier
- `cut` - KDE extension beyond extremes
- `density_norm` - "area", "count", "width"
- `common_norm` - Normalize density across all violins in this axes-level call; do not assume independent facets share normalization
- `inner` - "box", "quart", "point", "stick", None
- `split` - Split violins for hue comparison
- `inner_kws` - Additional parameters for interior artists
- `gridsize` - KDE grid resolution

**Example:**
```python
sns.violinplot(data=df, x='day', y='total_bill',
               hue='sex', split=True, inner='quart',
               density_norm='area', common_norm=False,
               palette='muted')
```

### boxenplot()

**Purpose:** Draw enhanced box plot for larger datasets showing more quantiles.

**Key Parameters:**
Shares categorical mappings/order, color/palette, width/dodge/gap, native/log scales, formatter, legend and `ax`. Use `box_kws`, `line_kws`, and `flier_kws` for artist control; do not pass boxplot-only options. Additional parameters:
- `k_depth` - "tukey", "proportion", "trustworthy", "full", or int
- `outlier_prop` - Proportion of data as outliers
- `trust_alpha` - Alpha for trustworthy depth
- `width_method` - How box widths represent distribution: "exponential", "linear", "area"
- `showfliers` - Show outlier points

**Example:**
```python
sns.boxenplot(data=df, x='day', y='total_bill',
              hue='time', width_method='area', palette='Set2')
```

### barplot()

**Purpose:** Draw a bar plot with error bars showing statistical estimates.

**Key Parameters:**
- `data` - DataFrame, array, or dict
- `x, y` - Variables (one categorical, one continuous)
- `hue` - Grouping variable
- `order` - Order for categorical levels
- `hue_order` - Order for hue levels
- `estimator` - Aggregation function (default: mean)
- `errorbar` - Error representation: "sd", "se", "pi", ("ci", level), ("pi", level), or None
- `n_boot` - Bootstrap iterations
- `seed` - Random seed
- `units` - Identifier for sampling units
- `weights` - Observation weights; only mean with CI or no error bars
- `orient` - "v" or "h"
- `color` - Single bar color
- `palette` - Color palette
- `saturation` - Color saturation
- `width` - Bar width
- `dodge` - Separate hue levels side-by-side
- `err_kws` - Matplotlib keyword arguments for error bars
- `capsize` - Error bar cap width
- `native_scale` - Use numeric scale
- `formatter` - Formats categorical values, affecting both grouping and tick labels
- `legend` - Whether to show legend
- `ax` - Matplotlib axes

**Example:**
```python
sns.barplot(data=df, x='day', y='total_bill',
            hue='sex', estimator='median',
            errorbar=('ci', 95), capsize=0.1,
            err_kws={'linewidth': 1.5})
```

### countplot()

**Purpose:** Show counts of observations in each categorical bin.

**Key Parameters:**
Shares categorical mappings/order, color/palette, width/dodge/gap, native/log scales, formatter, legend and `ax`.
- Specify only x or y (the categorical variable)
- No estimator, weights, units, bootstrap, or errorbar parameters
- `stat` - "count", "percent", "probability", or "proportion"; normalized across the whole plot, not separately within each hue

**Example:**
```python
sns.countplot(data=df, x='day', hue='time',
              palette='pastel', dodge=True)
```

### pointplot()

**Purpose:** Show point estimates and confidence intervals with connecting lines.

**Key Parameters:**
Shares mappings/order, estimator, errorbar, units, weights, seed/n_boot, native/log scales, formatter, legend and `ax`. It does not share bar geometry (`width`, `fill`, `gap`, `saturation`).
- `markers`, `linestyles` - Marker/line styles, optionally one per hue
- `markersize`, `linewidth` - Matplotlib artist sizes; replace deprecated `scale`
- `linestyles="none"` - Disable connections; replaces deprecated `join=False`
- `capsize`, `err_kws` - Error bar appearance
- `dodge` - Boolean or numeric separation along the categorical axis

**Example:**
```python
sns.pointplot(data=df, x='time', y='total_bill',
              hue='sex', markers=['o', 's'],
              linestyles=['-', '--'], capsize=0.1)
```

### catplot()

**Purpose:** Figure-level interface for categorical plots onto a FacetGrid.

**Key Parameters:**
Parameters for the selected categorical `kind`, except `ax`, plus:
- `kind` - "strip", "swarm", "box", "violin", "boxen", "bar", "point", "count"
- `col` - Categorical variable for column facets
- `row` - Categorical variable for row facets
- `col_wrap` - Wrap columns
- `col_order` - Order for column facets
- `row_order` - Order for row facets
- `height` - Height of each facet
- `aspect` - Aspect ratio
- `sharex, sharey` - Share axes across facets
- `legend` - Whether to show legend
- `legend_out` - Place legend outside figure
- `facet_kws` - Additional FacetGrid parameters

**Example:**
```python
sns.catplot(data=df, x='day', y='total_bill',
            hue='smoker', col='time',
            kind='violin', split=True,
            height=4, aspect=0.8)
```

## Regression Plots

### regplot()

**Purpose:** Plot data and a linear regression fit.

**Key Parameters:**
- `data` - DataFrame
- `x, y` - Variables or data vectors
- `x_estimator` - Apply estimator to x bins
- `x_bins` - Bin x for estimator
- `x_ci` - CI for binned estimates
- `scatter` - Show scatter points
- `fit_reg` - Plot regression line
- `ci` - CI for regression estimate (int or None)
- `n_boot` - Bootstrap iterations for CI
- `units` - Identifier for sampling units
- `seed` - Random seed
- `order` - Polynomial regression order
- `logistic` - Fit logistic regression
- `lowess` - Fit lowess smoother
- `robust` - Fit robust regression
- `logx` - Fit y against log(x), drawing in original coordinates; x must be positive
- `x_partial, y_partial` - Partial regression (regress out variables)
- `truncate` - Limit regression line to data range
- `dropna` - Drop missing values
- `x_jitter, y_jitter` - Add jitter to data
- `label` - Label for legend
- `color` - Color for all elements
- `marker` - Marker style
- `scatter_kws` - Parameters for scatter
- `line_kws` - Parameters for regression line
- `ax` - Matplotlib axes

**Example:**
```python
sns.regplot(data=df, x='total_bill', y='tip',
            order=2, ci=95, seed=7,
            scatter_kws={'alpha': 0.5})
```

### lmplot()

**Purpose:** Figure-level interface for regression plots onto a FacetGrid.

**Key Parameters:**
Selected regression options from `regplot()` (not `ax`, `label`, or arbitrary axis-level artist arguments), plus:
- `hue` - Grouping variable
- `col` - Column facets
- `row` - Row facets
- `palette` - Color palette
- `col_wrap` - Wrap columns
- `height` - Facet height
- `aspect` - Aspect ratio
- `markers` - Marker style(s)
- `facet_kws={"sharex": ..., "sharey": ...}` - Share axes; top-level forms are deprecated
- `hue_order` - Order for hue levels
- `col_order` - Order for column facets
- `row_order` - Order for row facets
- `legend` - Whether to show legend
- `facet_kws={"legend_out": ...}` - Legend position; top-level form is deprecated
- `facet_kws` - FacetGrid parameters

**Example:**
```python
sns.lmplot(data=df, x='total_bill', y='tip',
           hue='smoker', col='time', row='sex',
           height=3, aspect=1.2, ci=None)
```

### residplot()

**Purpose:** Plot residuals of a regression.

**Key Parameters:**
Uses `data`, `x`, `y`, `x_partial`, `y_partial`, `order`, `robust`, `dropna`, `label`, `color`, `scatter_kws`, `line_kws`, and `ax`. It has no `ci`, `logistic`, or `logx` parameter.
- Plots residuals (y - predicted) against x, not fitted values
- Adds a horizontal line at y=0
- `lowess=True` fits a smoother to residuals; requires statsmodels

**Example:**
```python
sns.residplot(data=df, x='x', y='y', lowess=True,
              scatter_kws={'alpha': 0.5})
```

## Matrix Plots

### heatmap()

**Purpose:** Plot rectangular data as a color-encoded matrix.

**Key Parameters:**
- `data` - 2D array-like data
- `vmin, vmax` - Anchor values for colormap
- `cmap` - Colormap name or object
- `center` - Value at colormap center
- `robust` - Use robust quantiles for colormap range
- `annot` - Annotate cells: True, False, or array
- `fmt` - Format string for annotations (e.g., ".2f")
- `annot_kws` - Parameters for annotations
- `linewidths` - Width of cell borders
- `linecolor` - Color of cell borders
- `cbar` - Draw colorbar
- `cbar_kws` - Colorbar parameters
- `cbar_ax` - Axes for colorbar
- `square` - Force square cells
- `xticklabels, yticklabels` - Tick labels (True, False, int, or list)
- `mask` - Boolean array to mask cells
- `ax` - Matplotlib axes

**Example:**
```python
# Correlation matrix
corr = df.select_dtypes(include='number').corr()
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt='.2f',
            cmap='coolwarm', center=0, square=True,
            linewidths=1, cbar_kws={'shrink': 0.8})
```

### clustermap()

**Purpose:** Plot a hierarchically-clustered heatmap.

**Key Parameters:**
Many heatmap styling parameters through `**kwargs`, but owns its figure/axes; do not pass `ax` or `cbar_ax`. Additional parameters:
- `pivot_kws` - Parameters for pivoting (if needed)
- `method` - Linkage method: "single", "complete", "average", "weighted", "centroid", "median", "ward"
- `metric` - Distance metric for clustering
- `standard_scale` - Min-max scale to [0, 1]: 0 (rows), 1 (columns), or None; distinct from z-scoring
- `z_score` - Z-score normalize data: 0 (rows), 1 (columns), or None
- `row_cluster, col_cluster` - Cluster rows/columns
- `row_linkage, col_linkage` - Precomputed linkage matrices
- `row_colors, col_colors` - Additional color annotations
- `dendrogram_ratio` - Ratio of dendrogram to heatmap
- `colors_ratio` - Ratio of color annotations to heatmap
- `cbar_pos` - Colorbar position (tuple: x, y, width, height)
- `tree_kws` - Parameters for dendrogram
- `figsize` - Figure size

**Example:**
```python
sns.clustermap(data, method='average', metric='euclidean',
               z_score=0, cmap='viridis',
               row_colors=row_colors, col_colors=col_colors,
               figsize=(12, 12), dendrogram_ratio=0.1)
```

## Multi-Plot Grids

### FacetGrid

**Purpose:** Multi-plot grid for plotting conditional relationships.

**Initialization:**
```python
g = sns.FacetGrid(data, row=None, col=None, hue=None,
                  col_wrap=None, sharex=True, sharey=True,
                  height=3, aspect=1, palette=None,
                  row_order=None, col_order=None, hue_order=None,
                  hue_kws=None, dropna=False, legend_out=True,
                  despine=True, margin_titles=False,
                  xlim=None, ylim=None, subplot_kws=None,
                  gridspec_kws=None)
```

**Methods:**
- `map(func, *args, **kwargs)` - Apply function to each facet
- `map_dataframe(func, *args, **kwargs)` - Apply function with full DataFrame
- `set_axis_labels(x_var, y_var)` - Set axis labels
- `set_titles(template, **kwargs)` - Set subplot titles
- `set(**kwargs)` - Set attributes on all axes
- `add_legend(legend_data, title, label_order, **kwargs)` - Add legend
- `savefig(*args, **kwargs)` - Save figure

**Example:**
```python
g = sns.FacetGrid(df, col='time', row='sex', hue='smoker',
                  height=3, aspect=1.5, margin_titles=True)
g.map_dataframe(sns.scatterplot, x='total_bill', y='tip', alpha=0.7)
g.add_legend()
g.set_axis_labels('Total Bill ($)', 'Tip ($)')
g.set_titles('{col_name} | {row_name}')
```

### PairGrid

**Purpose:** Grid for plotting pairwise relationships in a dataset.

**Initialization:**
```python
g = sns.PairGrid(data, hue=None, vars=None,
                 x_vars=None, y_vars=None,
                 hue_order=None, palette=None,
                 hue_kws=None, corner=False,
                 diag_sharey=True, height=2.5,
                 aspect=1, layout_pad=0.5,
                 despine=True, dropna=False)
```

**Methods:**
- `map(func, **kwargs)` - Apply function to all subplots
- `map_diag(func, **kwargs)` - Apply to diagonal
- `map_offdiag(func, **kwargs)` - Apply to off-diagonal
- `map_upper(func, **kwargs)` - Apply to upper triangle
- `map_lower(func, **kwargs)` - Apply to lower triangle
- `add_legend(legend_data, **kwargs)` - Add legend
- `savefig(*args, **kwargs)` - Save figure

**Example:**
```python
g = sns.PairGrid(df, hue='species', vars=['a', 'b', 'c', 'd'],
                 corner=True, height=2.5)
# corner=True omits upper-triangle axes
g.map_lower(sns.kdeplot)
g.map_diag(sns.histplot, kde=True)
g.add_legend()
```

### JointGrid

**Purpose:** Grid for bivariate plot with marginal univariate plots.

**Initialization:**
```python
g = sns.JointGrid(data=None, x=None, y=None, hue=None,
                  height=6, ratio=5, space=0.2,
                  dropna=False, xlim=None, ylim=None,
                  marginal_ticks=False, hue_order=None,
                  palette=None)
```

**Methods:**
- `plot(joint_func, marginal_func, **kwargs)` - Plot both joint and marginals
- `plot_joint(func, **kwargs)` - Plot joint distribution
- `plot_marginals(func, **kwargs)` - Plot marginal distributions
- `refline(x, y, **kwargs)` - Add reference line
- `set_axis_labels(xlabel, ylabel, **kwargs)` - Set axis labels
- `savefig(*args, **kwargs)` - Save figure

**Example:**
```python
g = sns.JointGrid(data=df, x='x', y='y', hue='group',
                  height=6, ratio=5, space=0.2)
g.plot_joint(sns.scatterplot, alpha=0.5)
g.plot_marginals(sns.histplot, kde=True)
g.set_axis_labels('Variable X', 'Variable Y')
```

## Scientific constraints

- In 0.13 categorical plots, statistics are computed in the transformed space when a log scale is active. A displayed mean can therefore be geometric rather than arithmetic; precompute the intended estimate when necessary.

- `lineplot` removes missing rows before drawing: `estimator=None` alone does not preserve gaps. Split contiguous runs as in [patterns_and_troubleshooting.md](patterns_and_troubleshooting.md).
- Choose one regression mode: `order>1`, `logistic`, `robust`, `lowess`, and `logx` are mutually exclusive. Lowess has no bootstrap CI; advanced fits require statsmodels. These are exploratory fits, not a substitute for a specified inference model.
- KDE/violin bandwidth and support affect apparent modes. `cut=0` does not remove boundary bias. `common_norm=False` normalizes each underlying density separately, which hides sample-size differences; a truncated drawing need not integrate to one.
- Correlations use pairwise-complete observations; inspect sample counts and constant columns. A heatmap does not imply significance or causation.
- Clustering needs finite values; a heatmap mask does not make missing values valid clustering input. Reject zero-variance rows for `z_score=0` or zero-range rows for `standard_scale=0` (analogous for columns). Ward linkage requires Euclidean geometry. Choose scaling according to whether rows or features should be standardized, align annotation Series by labels, and save via the returned `ClusterGrid.savefig`.

````

<a id="resource-b729fccc7e0f62e7"></a>

### `references/grids_and_levels.md`

<!-- embedded-resource: {"path":"references/grids_and_levels.md","encoding":"utf-8","bytes":2995,"sha256":"03831ff54cc1885934c9bb51223fded6f6ff282f23c56653b35641c8c073f27a"} -->
````markdown
# Multi-Plot Grids, Figure-Level vs Axes-Level

`FacetGrid`, `PairGrid`, and `JointGrid`, and how figure-level and axes-level functions
differ in what they return and how they are composed with Matplotlib.

## Multi-Plot Grids

Seaborn provides grid objects for creating complex multi-panel figures:

### FacetGrid

Create subplots based on categorical variables. Most useful when called through figure-level functions (`relplot`, `displot`, `catplot`), but can be used directly for custom plots.

```python
g = sns.FacetGrid(df, col='time', row='sex', hue='smoker')
g.map_dataframe(sns.scatterplot, x='total_bill', y='tip')
g.add_legend()
```

### PairGrid

Show pairwise relationships between all variables in a dataset.

```python
g = sns.PairGrid(df, hue='species')
g.map_upper(sns.scatterplot)
g.map_lower(sns.kdeplot)
g.map_diag(sns.histplot)
g.add_legend()
```

### JointGrid

Combine bivariate plot with marginal distributions.

```python
g = sns.JointGrid(data=df, x='total_bill', y='tip')
g.plot_joint(sns.scatterplot)
g.plot_marginals(sns.histplot)
```

## Figure-Level vs Axes-Level Functions

Understanding this distinction is crucial for effective seaborn usage:

### Axes-Level Functions
- Plot to a single matplotlib `Axes` object
- Integrate easily into complex matplotlib figures
- Accept `ax=` parameter for precise placement
- Return `Axes` object
- Examples: `scatterplot`, `histplot`, `boxplot`, `regplot`, `heatmap`

**When to use:**
- Building custom multi-plot layouts
- Combining different plot types
- Need matplotlib-level control
- Integrating with existing matplotlib code

```python
fig, axes = plt.subplots(2, 2, figsize=(10, 10))
sns.scatterplot(data=df, x='x', y='y', ax=axes[0, 0])
sns.histplot(data=df, x='x', ax=axes[0, 1])
sns.boxplot(data=df, x='cat', y='y', ax=axes[1, 0])
sns.kdeplot(data=df, x='x', y='y', ax=axes[1, 1])
```

### Figure-Level Functions
- Manage entire figure including all subplots
- `relplot`, `displot`, `catplot`, and `lmplot` facet via `col`/`row`; `jointplot`/`pairplot` use their own grid layouts
- Return `FacetGrid`, `JointGrid`, or `PairGrid` objects
- Use `height` and usually `aspect` for sizing; `jointplot` has square figure height and no `aspect`
- Cannot be placed in existing figure
- Examples: `relplot`, `displot`, `catplot`, `lmplot`, `jointplot`, `pairplot`

**When to use:**
- Faceted visualizations (small multiples)
- Quick exploratory analysis
- Consistent multi-panel layouts
- Don't need to combine with other plot types

```python
# Automatic faceting
sns.relplot(data=df, x='x', y='y', col='category', row='group',
            hue='type', height=3, aspect=1.2)
```

For direct grids, set a shared `hue_order` and palette mapping when subsets could omit levels. Prefer `map_dataframe` for Seaborn keyword-oriented functions. See [FacetGrid](https://seaborn.pydata.org/generated/seaborn.FacetGrid.html) and [function overview](https://seaborn.pydata.org/tutorial/function_overview.html) (reviewed 2026-10-01).

````

<a id="resource-dd23d14cc58093df"></a>

### `references/objects_interface.md`

<!-- embedded-resource: {"path":"references/objects_interface.md","encoding":"utf-8","bytes":11394,"sha256":"c3ddb1b2f97d77d9c70c1f079c99b9355b3d8c18874912522032be14d653ea17"} -->
````markdown
# Seaborn Objects Interface

Reviewed against Seaborn 0.13.2's [objects API](https://seaborn.pydata.org/api.html)
and released source on 2026-10-01. Upstream still calls this interface experimental
and incomplete. Use it when composing layers helps; use the function interface for
plot types it does not implement, such as bivariate KDE.

## Build, retain, and render a specification

`Plot` methods return a new specification. Assign the result or chain methods;
calling `p.add(...)` without retaining the return value does not update `p`.
Mappings belong in `Plot`/`add`; constant visual properties belong in the mark.
`so.Dot(alpha=.4)` sets opacity directly; `add(so.Dot(), alpha=.4)` creates a
constant *data mapping* whose default scale need not render opacity .4.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import seaborn.objects as so

# Small offline fixture; repeated measurements are independent here by design.
df = pd.DataFrame({
    'category': np.repeat(['A', 'B'], 8),
    'group': ['control', 'control', 'treated', 'treated'] * 4,
    'value': [1, 2, 3, 5, 2, 3, 4, 6, 3, 5, 6, 8, 4, 6, 7, 9],
    'x': np.tile(np.arange(8), 2),
})
p = so.Plot(df, x='x', y='value', color='category').add(so.Dot(alpha=.4))
p = p.add(so.Line(), so.PolyFit(order=1))  # Default PolyFit order is 2
p.save('objects-scatter.png', dpi=150, bbox_inches='tight')
```

In notebooks the last expression can display automatically. In scripts use
`.show()`, `.save()`, or `.plot()`. Include `bbox_inches='tight'` on exports when an external legend would otherwise be clipped. To customize an existing Matplotlib axes,
`.on(ax)` needs a subsequent compilation call:

```python
fig, ax = plt.subplots(figsize=(5, 3))
p.on(ax).plot()
ax.set_ylabel('Response (units)')
fig.savefig('objects-on-axes.pdf', bbox_inches='tight')
```

## Layers and estimation

`Plot.add(mark, *transforms, orient=None, legend=True, label=None, data=None,
**variables)` supports at most one Stat, placed first, followed by Moves.
`orient='x'` means grouping along x and estimation along y (`'v'` is a synonym);
`'y'`/`'h'` reverses this. A layer can override data and mapped variables.

An estimator computes interval columns but does **not** make every mark draw them.
`Line` and `Bar` use the point estimate; add `Band` or `Range` for uncertainty.
Use the same estimator, seed, grouping, and dodge on both layers.

```python
est = so.Est(func='mean', errorbar=('ci', 95), n_boot=1000, seed=7)
bars = (
    so.Plot(df, x='category', y='value', color='group')
    .add(so.Bar(), est, so.Dodge())
    .add(so.Range(), est, so.Dodge())
    .label(y='Mean response', color='Group')
)
bars.save('objects-intervals.png', dpi=150, bbox_inches='tight')
```

For a line plus interval use `.add(so.Line(), est).add(so.Band(), est)`.
`Est(errorbar='sd')` depicts spread, not a confidence interval. `Est` has no
`units=` constructor parameter for multilevel bootstrap; compute design-aware
intervals outside Seaborn when rows are dependent, then map `ymin`/`ymax`.
Weights passed as a layer variable are supported for a mean with bootstrap CI or
no error bars, not arbitrary estimators or complex sampling designs.

## Choose marks by their actual geometry

| Mark | Behavior and useful constant properties |
| --- | --- |
| `Dot` | Individual points: `color`, `alpha`, `marker`, `pointsize`, `stroke`, `fill`, `edgecolor`, `edgewidth`. No `fillcolor` or `fillalpha` constructor arguments. |
| `Line`, `Path` | `Line` sorts on the orientation axis; `Path` follows row order. `linewidth`, `linestyle`, marker/pointsize, `fillcolor`, `edgecolor`. Neither aggregates by itself. |
| `Bar`, `Bars` | Baseline to value; `Bar` is flexible, `Bars` batches artists with histogram-friendly defaults. Neither adds error bars. `width` is relative to the spacing on the orientation axis, not a universal physical data-unit width. |
| `Area`, `Band` | Filled baseline-to-value area versus interval between bounds. `Area` has `baseline`; `Band` has no baseline. Map `ymin`/`ymax` (or horizontal bounds) for a band. |
| `Range` | Segment between minimum and maximum values/bounds. `color`, `alpha`, `linewidth`, `linestyle`; no endpoint `marker`, `pointsize`, or `edgewidth` properties. |
| `Dash` | Short segment per observation; `width` controls relative length, with line properties. |
| `Text` | `text`, `color`, `fontsize`, `halign`, `valign`; `offset` is a scalar in points, not an `(x, y)` tuple. |

Marks accept `artist_kws={...}` for underlying Matplotlib customization; they do
not accept arbitrary unknown keyword properties. Faster plural `Dots`, `Lines`,
and `Paths` also exist; consult their own properties rather than assuming all
singular-mark options apply.

```python
labels = df.groupby('category', as_index=False).agg(x=('x', 'mean'), value=('value', 'mean'))
text_plot = (
    so.Plot(labels, x='x', y='value', text='category')
    .add(so.Dot())
    .add(so.Text(offset=6, valign='bottom'))
)
text_plot.save('objects-labels.png', dpi=150, bbox_inches='tight')
```

## Statistical transforms

| Stat | Parameters and interpretation |
| --- | --- |
| `Agg(func='mean')` | Aggregate along the value axis; string or callable, without intervals. |
| `Est(func='mean', errorbar=('ci',95), n_boot=1000, seed=None)` | Estimate plus bounds; seed controls bootstrap repeatability. Use a range/band layer to show bounds. |
| `Hist(stat='count', bins='auto', binwidth=None, binrange=None, common_norm=True, common_bins=True, cumulative=False, discrete=False)` | Counts or normalized bins; `binwidth` overrides `bins`. |
| `KDE(bw_adjust=1, bw_method='scott', common_norm=True, common_grid=True, gridsize=200, cut=3, cumulative=False)` | Univariate density. `common_norm=False` normalizes each group separately; use comparable grids/bandwidths and inspect support. |
| `Count()` | Count observations in groups. |
| `PolyFit(order=2, gridsize=100)` | Polynomial prediction curve; no confidence interval or causal inference. Set `order=1` for linear regression. |
| `Perc(k=5, method='linear')` | Compute k equally spaced percentiles including 0 and 100; `k=[25,75]` selects the IQR. It returns values, not `ymin`/`ymax` bounds. |

`Band` can span the values returned by `Perc([25,75])`; with the default `Perc(5)`
it spans the full min/max range, not the IQR. A `Range` can display the same bounds
at discrete x positions. Use NumPy-compatible percentile methods.

```python
hist = (
    so.Plot(df, x='value', color='group')
    .add(so.Bars(), so.Hist(bins=np.arange(.5, 10.5), stat='density', common_norm=False))
)
hist.save('objects-hist.png', dpi=150, bbox_inches='tight')
kde = (
    so.Plot(df, x='value', color='group')
    .add(so.Line(), so.KDE(common_norm=False, cut=0))
)
kde.save('objects-kde.png', dpi=150, bbox_inches='tight')
```

Histogram and KDE overlays must share normalization semantics. Gaussian KDE can
misrepresent boundaries and discrete data; `cut=0` limits drawing but does not
correct boundary bias. Use `sns.kdeplot(x=..., y=...)` for bivariate KDE.

## Moves

- `Dodge(empty='keep', gap=0, by=None)`: separate overlapping groups along the
  orientation axis. `empty` can be `'keep'`, `'drop'`, or `'fill'`.
- `Stack()`: stack values, normally after `Agg`, `Count`, or `Hist`.
- `Jitter(width=..., x=0, y=0, seed=None)`: `width` scales displacement by mark width
  on the orientation axis; `x`/`y` specify displacement in data units. There is no
  `height` argument. Set a seed when positional reproducibility matters.
- `Shift(x=0, y=0)`: constant displacements in data units.
- `Norm(func='max', where=None, by=None, percent=False)`: divide value-axis data by
  a grouped aggregate. `where` is a query expression, not an axis selector.
  `func` accepts a pandas aggregation name or callable, not an invented `'area'`
  normalization mode. Specify `by` when the denominator's grouping matters.

```python
jitter = (
    so.Plot(df, x='category', y='value', color='group')
    .add(so.Dot(alpha=.6), so.Dodge(), so.Jitter(width=.2, seed=7))
)
jitter.save('objects-jitter.png', dpi=150, bbox_inches='tight')
```

## Facets and paired grids

`facet(col=..., row=..., order=..., wrap=...)` takes either a list for one facet
variable or a dictionary keyed by **`col` and `row`**, not data column names.
Wrapping supports only a single faceting dimension.

```python
facets = p.facet(col='category', order={'col': ['B', 'A']}).layout(size=(7, 3))
facets.save('objects-facets.png', dpi=150, bbox_inches='tight')
```

`pair(x=[...], y=[...], cross=True)` forms the Cartesian product of the given
lists. With `cross=False`, equal-length x/y lists are zipped. Supplying only x
repeats the existing y mapping; it does not infer an all-by-all scatter matrix.

```python
pairs = so.Plot(df).pair(x=['x', 'value'], y=['x', 'value']).add(so.Dot())
pairs.save('objects-pairs.png', dpi=150, bbox_inches='tight')
```

## Scales, labels, and layout

- `scale(x=..., y=..., color=..., pointsize=...)`: scales transform values before
  statistics run; a log scale can therefore change the estimated quantity.
- `Continuous(values=None, norm=None, trans=None)`: `norm` is a domain pair,
  not a normalization function. For color, use a palette/colormap name as
  `values`; do not pass `(0,1)` as though it were a color range.
- `trans` supports strings such as `'log'`, `'sqrt'`, `'symlog'`, `'logit'`,
  `'pow10'`, or a `(forward, inverse)` callable pair, not a single callable.
- `Continuous.tick(locator=None, at=None, upto=None, count=None, every=None,
  between=None, minor=None)` uses keyword-only options after `locator`.
  `.label(formatter=None, like=None, base=..., unit=None)` formats ticks.
- `Nominal(values=None, order=None)` controls categorical ordering and property
  values. `Boolean` handles a True/False domain.
- `Temporal(values=None, norm=None)` has no `trans`; `.tick(locator=None,
  upto=None)` accepts a Matplotlib date locator, not `every=('month',1)`.
- `.label(x=..., y=..., color=..., title=...)` labels axes/legends/facets.
  `.limit(x=(lo,hi), y=(lo,hi))` controls view limits.
- `.share(x=True, y=False)` changes facet scale sharing; `'row'`/`'col'` work too.
- `.theme({...})` takes a positional rcParams dictionary.
- `.layout(size=(width,height), extent=(left,bottom,right,top), engine=...)`
  configures figure inches, fractional subplot extent, and layout engine.

```python
styled = p.scale(
    x=so.Continuous().tick(every=2),
    y=so.Continuous().label(like='{x:.1f}'),
    color=so.Nominal({'A': '#0072B2', 'B': '#D55E00'}),
).theme({**sns.axes_style('whitegrid'), **sns.plotting_context('paper')})
styled.save('objects-styled.pdf', bbox_inches='tight')

dated = df.assign(date=pd.date_range('2026-01-01', periods=len(df)))
date_plot = (
    so.Plot(dated, x='date', y='value')
    .add(so.Dot())
    .scale(x=so.Temporal().tick(mdates.DayLocator(interval=4)).label(concise=True))
)
date_plot.save('objects-dates.png', dpi=150, bbox_inches='tight')
```

For measured trajectories, inspect connectivity and use explicit segment groups
when observations are missing; see [patterns_and_troubleshooting.md](patterns_and_troubleshooting.md).
The synthetic recipes above were rendered with the dependency stack in `SKILL.md`.
They demonstrate plotting contracts, not validity of an analysis on a user's data.

````

<a id="resource-a6e8421736422021"></a>

### `references/palettes_and_theming.md`

<!-- embedded-resource: {"path":"references/palettes_and_theming.md","encoding":"utf-8","bytes":3004,"sha256":"d7b8767e1533c5753d2b8792bcc2edff21c28f116f6e05bb200a2b3b1a0799c5"} -->
````markdown
# Color Palettes, Theming, and Aesthetics

Qualitative, sequential, and diverging palettes, colorblind-safe choices, and theme,
context, and style control.

## Color Palettes

Seaborn provides carefully designed color palettes for different data types:

### Qualitative Palettes (Categorical Data)

Distinguish categories through hue variation:
- `"deep"` - Default, vivid colors
- `"muted"` - Softer, less saturated
- `"pastel"` - Light, desaturated
- `"bright"` - Highly saturated
- `"dark"` - Dark values
- `"colorblind"` - Designed to improve distinction for common color vision deficiencies; also use shapes, line styles, or direct labels

```python
sns.set_palette("colorblind")
sns.color_palette("Set2")
```

### Sequential Palettes (Ordered Data)

Show progression from low to high values:
- `"rocket"`, `"mako"` - Wide luminance range (good for heatmaps)
- `"flare"`, `"crest"` - Restricted luminance (good for points/lines)
- `"viridis"`, `"magma"`, `"plasma"` - Matplotlib perceptually uniform

```python
sns.heatmap(data, cmap='rocket')
sns.kdeplot(data=df, x='x', y='y', cmap='mako', fill=True)
```

### Diverging Palettes (Centered Data)

Emphasize deviations from a midpoint:
- `"vlag"` - Blue to red
- `"icefire"` - Blue to orange
- `"coolwarm"` - Cool to warm
- `"Spectral"` - Rainbow diverging

```python
sns.heatmap(correlation_matrix, cmap='vlag', center=0)
```

### Custom Palettes

```python
# Create custom palette
custom = sns.color_palette("husl", 8)

# Light to dark gradient
palette = sns.light_palette("seagreen", as_cmap=True)

# Diverging palette from hues
palette = sns.diverging_palette(250, 10, as_cmap=True)
```

## Theming and Aesthetics

### Set Theme

`set_theme()` controls overall appearance:

```python
# Set complete theme
sns.set_theme(style='whitegrid', palette='pastel', font='sans-serif')

# Reset to defaults
sns.set_theme()
```

### Styles

Control background and grid appearance:
- `"darkgrid"` - Gray background with white grid (default)
- `"whitegrid"` - White background with gray grid
- `"dark"` - Gray background, no grid
- `"white"` - White background, no grid
- `"ticks"` - White background with axis ticks

```python
sns.set_style("whitegrid")

# Remove spines
sns.despine(left=False, bottom=False, offset=10, trim=True)

# Temporary style
with sns.axes_style("white"):
    sns.scatterplot(data=df, x='x', y='y')
```

### Contexts

Scale elements for different use cases:
- `"paper"` - Smallest
- `"notebook"` - Default context, slightly larger
- `"talk"` - Presentation slides
- `"poster"` - Large format

```python
sns.set_context("talk", font_scale=1.2)

# Temporary context
with sns.plotting_context("poster"):
    sns.barplot(data=df, x='category', y='value')
```

Reviewed against [the palette tutorial](https://seaborn.pydata.org/tutorial/color_palettes.html) and [plotting_context](https://seaborn.pydata.org/generated/seaborn.plotting_context.html), 2026-10-01. A palette name alone does not establish accessibility for a finished figure.

````

<a id="resource-fae2c35b50c7c036"></a>

### `references/patterns_and_troubleshooting.md`

<!-- embedded-resource: {"path":"references/patterns_and_troubleshooting.md","encoding":"utf-8","bytes":5050,"sha256":"65c6afdc6551f8ec240a8b3316f2f4739a4734b59267b9c3f486ad6428458cac"} -->
````markdown
# Common Patterns and Troubleshooting

Frequently needed plot recipes, then the errors seaborn most often raises and what they
actually mean.

## Common Patterns

### Exploratory Data Analysis

```python
# Quick overview of all relationships
sns.pairplot(data=df, hue='target', corner=True)

# Distribution exploration
sns.displot(data=df, x='variable', hue='group',
            kind='kde', fill=True, col='category')

# Correlation analysis
corr = df.select_dtypes(include='number').corr()
sns.heatmap(corr, annot=True, cmap='coolwarm', center=0)
```

### Publication-Quality Figures

```python
sns.set_theme(style='ticks', context='paper', font_scale=1.1)

g = sns.catplot(data=df, x='treatment', y='response',
                col='cell_line', kind='box', height=3, aspect=1.2)
g.set_axis_labels('Treatment Condition', 'Response (μM)')
g.set_titles('{col_name}')
sns.despine(trim=True)

g.savefig('figure.pdf', dpi=300, bbox_inches='tight')
```

### Complex Multi-Panel Figures

```python
# Using matplotlib subplots with seaborn
fig, axes = plt.subplots(2, 2, figsize=(12, 10))

sns.scatterplot(data=df, x='x1', y='y', hue='group', ax=axes[0, 0])
sns.histplot(data=df, x='x1', hue='group', ax=axes[0, 1])
sns.violinplot(data=df, x='group', y='y', ax=axes[1, 0])
sns.heatmap(df.pivot_table(values='y', index='x1', columns='x2'),
            ax=axes[1, 1], cmap='viridis')

plt.tight_layout()
```

### Time Series with Confidence Bands

```python
# Lineplot aggregates; sd shows data spread, not a confidence interval
sns.lineplot(data=timeseries, x='date', y='measurement',
             hue='sensor', style='location', errorbar='sd')

# For more control
g = sns.relplot(data=timeseries, x='date', y='measurement',
                col='location', hue='sensor', kind='line',
                height=4, aspect=1.5, errorbar=('ci', 95))
g.set_axis_labels('Date', 'Measurement (units)')
```

## Troubleshooting

### Issue: Legend Outside Plot Area

Figure-level functions place legends outside by default. To move inside:

```python
g = sns.relplot(data=df, x='x', y='y', hue='category')
sns.move_legend(g, "center right", bbox_to_anchor=(0.9, 0.5))
```

### Issue: Overlapping Labels

```python
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
```

### Issue: Figure Too Small

For figure-level functions:
```python
sns.relplot(data=df, x='x', y='y', height=6, aspect=1.5)
```

For axes-level functions:
```python
fig, ax = plt.subplots(figsize=(10, 6))
sns.scatterplot(data=df, x='x', y='y', ax=ax)
```

### Issue: Colors Not Distinct Enough

```python
# Use a different palette
sns.set_palette("bright")

# Or specify number of colors
palette = sns.color_palette("husl", n_colors=len(df['category'].unique()))
sns.scatterplot(data=df, x='x', y='y', hue='category', palette=palette)
```

### Issue: KDE Too Smooth or Jagged

```python
# Adjust bandwidth
sns.kdeplot(data=df, x='x', bw_adjust=0.5)  # Less smooth
sns.kdeplot(data=df, x='x', bw_adjust=2)    # More smooth
```

### Preserve missing-observation gaps

`lineplot` drops missing rows before drawing and can connect observations on either
side. Reindex to the study's expected sampling schedule first when absent rows
should also count as missing; do not assume every irregular interval is a gap.
This offline example has one subject, one expected observation per integer time,
and an explicit missing row. For several subjects, build runs independently
within each subject (and condition) before assigning a unique segment ID.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

series = pd.DataFrame({'time': [0, 1, 2, 3, 4], 'value': [1., 2., np.nan, 4., 5.]})
valid = series['value'].notna()
series['segment'] = (~valid).cumsum()
fig, ax = plt.subplots()
sns.lineplot(data=series.loc[valid], x='time', y='value', units='segment',
             estimator=None, errorbar=None, marker='o', sort=True, ax=ax)
ax.set(xlabel='Time', ylabel='Response', title='Gap retained at time 2')
fig.savefig('missing-gap.png', dpi=150)
```

Segmenting is for raw observations. For aggregate trajectories and bands, compute
the estimate and valid intervals with the intended sampling units, then split
those output arrays at undefined or missing timepoints too. Never replace missing
measurements with zero just to obtain a continuous curve.

### Statistical units and normalization

A CI at each x is not automatically a paired or longitudinal analysis. `units`
with `estimator=None` draws individual lines; categorical `units` can request a
multilevel bootstrap but does not fit a mixed model. Keep biological and technical
replication separate and report group sizes. `common_norm=True` normalizes density
across groups together; use `False` for each group's shape, and still disclose n.

Reviewed against [lineplot](https://seaborn.pydata.org/generated/seaborn.lineplot.html),
[error bars](https://seaborn.pydata.org/tutorial/error_bars.html), and the released
0.13.2 drawing code; the gap recipe is checked through its actual line coordinates.

````

<a id="resource-b174daae6f041133"></a>

### `references/plotting_functions.md`

<!-- embedded-resource: {"path":"references/plotting_functions.md","encoding":"utf-8","bytes":6650,"sha256":"9a3e88895a33a2d9329b365987491981a695226fb9ed97ccb91f334d28c56385"} -->
````markdown
# Plotting Functions by Category

Relational, distribution, categorical, regression, and matrix plots: which function to
reach for, its key parameters, and worked examples.

## Plotting Functions by Category

### Relational Plots (Relationships Between Variables)

**Use for:** Exploring how two or more variables relate to each other

- `scatterplot()` - Display individual observations as points
- `lineplot()` - Show trends and changes (automatically aggregates and computes CI)
- `relplot()` - Figure-level interface with automatic faceting

**Key parameters:**
- `x`, `y` - Primary variables
- `hue` - Color encoding for additional categorical/continuous variable
- `size` - Point/line size encoding
- `style` - Marker/line style encoding
- `col`, `row` - Facet into multiple subplots (figure-level only)

```python
# Scatter with multiple semantic mappings
sns.scatterplot(data=df, x='total_bill', y='tip',
                hue='time', size='size', style='sex')

# Line plot with confidence intervals
sns.lineplot(data=timeseries, x='date', y='value', hue='category')

# Faceted relational plot
sns.relplot(data=df, x='total_bill', y='tip',
            col='time', row='sex', hue='smoker', kind='scatter')
```

### Distribution Plots (Single and Bivariate Distributions)

**Use for:** Understanding data spread, shape, and probability density

- `histplot()` - Bar-based frequency distributions with flexible binning
- `kdeplot()` - Smooth density estimates using Gaussian kernels
- `ecdfplot()` - Empirical cumulative distribution (no parameters to tune)
- `rugplot()` - Individual observation tick marks
- `displot()` - Figure-level interface for univariate and bivariate distributions
- `jointplot()` - Bivariate plot with marginal distributions
- `pairplot()` - Matrix of pairwise relationships across dataset

**Key parameters:**
- `x`, `y` - Variables (y optional for univariate)
- `hue` - Separate distributions by category
- `stat` - Normalization: "count", "frequency", "probability", "density"
- `bins` / `binwidth` - Histogram binning control
- `bw_adjust` - KDE bandwidth multiplier (higher = smoother)
- `fill` - Fill area under curve
- `multiple` - How to handle hue: "layer", "stack", "dodge", "fill"

```python
# Histogram with density normalization
sns.histplot(data=df, x='total_bill', hue='time',
             stat='density', multiple='stack')

# Bivariate KDE with contours
sns.kdeplot(data=df, x='total_bill', y='tip',
            fill=True, levels=5, thresh=0.1)

# Joint plot with marginals
sns.jointplot(data=df, x='total_bill', y='tip',
              kind='scatter', hue='time')

# Pairwise relationships
sns.pairplot(data=df, hue='species', corner=True)
```

### Categorical Plots (Comparisons Across Categories)

**Use for:** Comparing distributions or statistics across discrete categories

**Categorical scatterplots:**
- `stripplot()` - Points with jitter to show all observations
- `swarmplot()` - Non-overlapping points (beeswarm algorithm)

**Distribution comparisons:**
- `boxplot()` - Quartiles and outliers
- `violinplot()` - KDE + quartile information
- `boxenplot()` - Enhanced boxplot for larger datasets

**Statistical estimates:**
- `barplot()` - Mean/aggregate with confidence intervals
- `pointplot()` - Point estimates with connecting lines
- `countplot()` - Count of observations per category

**Figure-level:**
- `catplot()` - Faceted categorical plots (set `kind` parameter)

**Key parameters:**
- `x`, `y` - Variables (one typically categorical)
- `hue` - Additional categorical grouping
- `order`, `hue_order` - Control category ordering
- `native_scale` - Preserve numeric/datetime scale on the categorical axis
- `log_scale` - Apply log scaling without dropping down to matplotlib
- `formatter` - Format categorical values; affects both grouping and tick labels
- `dodge` - Separate hue levels; `gap` applies to box/violin/boxen/bar/count, not every categorical function
- `orient` - "x"/"y" or "v"/"h" to specify the categorical axis
- `legend` - True/False or "auto", "brief", "full"
- `kind` - Plot type for catplot: "strip", "swarm", "box", "violin", "boxen", "bar", "point", "count"

```python
# Swarm plot showing all points
sns.swarmplot(data=df, x='day', y='total_bill', hue='sex')

# Violin plot with split for comparison
sns.violinplot(data=df, x='day', y='total_bill',
               hue='sex', split=True)

# Bar plot with error bars
sns.barplot(data=df, x='day', y='total_bill',
            hue='sex', estimator='mean', errorbar=('ci', 95))

# Faceted categorical plot
sns.catplot(data=df, x='day', y='total_bill',
            col='time', kind='box')
```

### Regression Plots (Linear Relationships)

**Use for:** Visualizing linear regressions and residuals

- `regplot()` - Axes-level regression plot with scatter + fit line
- `lmplot()` - Figure-level with faceting support
- `residplot()` - Residual plot for assessing model fit

**Key parameters:**
- `x`, `y` - Variables to regress
- `order` - Polynomial regression order
- `logistic` - Fit logistic regression
- `robust` - Use robust regression (less sensitive to outliers)
- `ci` - Confidence interval width (default 95)
- `scatter_kws`, `line_kws` - Customize scatter and line properties

```python
# Simple linear regression
sns.regplot(data=df, x='total_bill', y='tip')

# Polynomial regression with faceting
sns.lmplot(data=df, x='total_bill', y='tip',
           col='time', order=2, ci=95)

# Check residuals
sns.residplot(data=df, x='total_bill', y='tip')
```

### Matrix Plots (Rectangular Data)

**Use for:** Visualizing matrices, correlations, and grid-structured data

- `heatmap()` - Color-encoded matrix with annotations
- `clustermap()` - Hierarchically-clustered heatmap

**Key parameters:**
- `data` - 2D rectangular dataset (DataFrame or array)
- `annot` - Display values in cells
- `fmt` - Format string for annotations (e.g., ".2f")
- `cmap` - Colormap name
- `center` - Value at colormap center (for diverging colormaps)
- `vmin`, `vmax` - Color scale limits
- `square` - Force square cells
- `linewidths` - Gap between cells

```python
# Correlation heatmap
corr = df.select_dtypes(include='number').corr()
sns.heatmap(corr, annot=True, fmt='.2f',
            cmap='coolwarm', center=0, square=True)

# Clustered heatmap
sns.clustermap(data, cmap='viridis',
               standard_scale=1, figsize=(10, 10))
```

These are selected parameters, not a union accepted by every function. Check [function_reference.md](function_reference.md) for estimator, missing-data, regression, and clustering constraints. APIs reviewed against the [stable API index](https://seaborn.pydata.org/api.html), 2026-10-01.

````
