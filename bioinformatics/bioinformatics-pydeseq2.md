---
name: bioinformatics-pydeseq2
description: "Performs bulk RNA-seq differential expression analysis with PyDESeq2, including count validation, formula designs, explicit contrasts, Wald tests, FDR correction, coefficient-matched LFC shrinkage, and result visualization. Use for PyDESeq2 or Python DESeq2 workflows with biological replicates."
relations: "bioinformatics-bulk-rnaseq, bioinformatics-deeptools, data-science-statistical-analysis, systems-biology-pathway-enrichment"
metadata:
  category: "bioinformatics"
  display-name: "PyDESeq2"
  source-file: "bioinformatics/bioinformatics-pydeseq2.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Performs bulk RNA-seq differential expression analysis with PyDESeq2, including count validation, formula designs, explicit contrasts, Wald tests, FDR correction, coefficient-matched LFC shrinkage, and result visualization."
---

# PyDESeq2

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-pydeseq2 --output /tmp/bioinformatics-pydeseq2-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Use this skill for bulk RNA-seq negative-binomial GLMs, with explicit biological
replicates, covariates, and comparisons. Cells, sequencing lanes, and repeated
measurements from the same donor are not independent biological replicates.
Donor-level pseudobulk can be appropriate when its aggregation and design match
the scientific question; this is not a single-cell per-cell testing workflow.

Current [PyDESeq2 0.5.4](https://github.com/scverse/PyDESeq2/releases/tag/v0.5.4)
provides Wald tests and apeGLM-style coefficient shrinkage. Do not assume every
feature or numerical result of current R DESeq2 is implemented identically.
See [API and tested versions](#resource-e29aeacd294b7670) for supported calls,
AnnData storage, and source/runtime verification limits.

## Analysis contract

1. Establish the experimental unit, count provenance, sample exclusions, reference
   levels, and intended comparison before fitting. Use nonnegative integer counts
   in **samples × genes** order, with unique sample/gene IDs. TPM, FPKM, log data,
   VST data, and library-normalized counts are not model inputs. Integer checks
   alone cannot establish raw-count provenance. Approved estimated-count imports
   need an explicit upstream conversion and offset/length-correction policy.
2. Require equal sample sets and reorder metadata to the count index. Resolve
   unmatched IDs and missing design annotations explicitly; never silently take
   an intersection. Determine orientation from the file schema, not its shape.
3. Apply a prespecified gene prefilter after intentional sample exclusions. Total
   counts >=10 is a small example rule, not a universal biological threshold.
   Keep enough genes to estimate normalization and dispersion trends jointly.
4. Build a full-rank formula design with residual degrees of freedom. Explicitly
   encode categories/reference levels; numeric variables are continuous. Formula
   term order does not decide the tested effect when a contrast is explicit.
5. Fit size factors, gene-wise/trend/MAP dispersions, LFCs, and Cook diagnostics.
   Inspect warnings, convergence and normalization assumptions before interpreting
   results. Large size factors can reflect real library-depth differences.
6. Test an explicit contrast with the intended `alpha`, preserve the full Wald
   table, and optionally shrink the **same single positive coefficient**. Export
   counts/model metadata separately from statistical results.

## Quick start

Install in an isolated environment; the repository test runner supplies the
scientific dependencies separately from the project environment:

```bash
uv venv --python 3.13 .venv-pydeseq2
uv pip install --python .venv-pydeseq2/bin/python 'pydeseq2==0.5.4' 'anndata==0.13.4'
```

Paths below are illustrative; run from this skill directory with your own files.
The bundled driver expects counts CSV as **genes × samples** by default, and
metadata CSV as samples × annotations, each with IDs in its first column:

```bash
python scripts/run_deseq2_analysis.py \
  --counts counts.csv --metadata metadata.csv \
  --design '~batch + condition' --contrast condition treated control \
  --min-counts 10 --alpha 0.05 --n-cpus 1 --plots --output results/
```

Use `--no-transpose` for a counts file already in samples × genes order. The driver
rejects duplicate source CSV headers, unequal sample sets, invalid count values,
zero-count samples, missing contrast annotations, and unidentifiable designs. It
sets the CLI contrast variable's reference level before fitting; numeric category
codes supplied as the contrast variable are deliberately treated as categories.
Resolve other design variables' types and missing values in the input metadata.

The driver performs Wald testing and shrinkage by default. `--no-shrink` exports
only unshrunk effect estimates; `--shrink-coeff` can select only the coefficient
that exactly matches the tested contrast. For interactions, continuous effects,
or custom design matrices, use the Python patterns rather than guessing a CLI
coefficient. The CLI does not expose thresholded tests or alternative normalization
methods; use the API for those choices.

Outputs:

- `deseq2_results.csv`: current estimates (shrunken if requested) with original
  Wald `stat`, `pvalue`, and `padj`.
- `deseq2_results_unshrunken.csv`: preserved original Wald table.
- `significant_genes.csv` and `results_sorted_by_padj.csv`: the configured `alpha`
  selects the significant table; missing `padj` is never significant.
- `deseq_dataset.h5ad`: fitted AnnData snapshot for inspection, with counts and
  model fields; it is not a reconstituted `DeseqDataSet` or a `DeseqStats` object.
- `analysis_manifest.json`: contrast, alpha, shrinkage coefficient, and versions.
- With `--plots`: volcano and MA PNGs using the same alpha. Missing adjusted
  p-values stay missing; zero adjusted p-values are capped only for plotting.

Use a fresh output directory for each run. Record input provenance and sample/gene
exclusion decisions alongside these files.

## Statistical interpretation

Positive `log2FoldChange` for `['condition', 'treated', 'control']` means
**treated / control**. A `padj < alpha` rule controls the selected multiple-testing
procedure under its assumptions; it is not the probability that an individual
result is false. BH adjustment within each contrast does not jointly adjust all
contrasts in a multi-comparison analysis.

Separate a descriptive `abs(log2FoldChange) > 1` filter from a formal test of an
effect exceeding one log2 unit (`lfc_null=1`, `alt_hypothesis='greaterAbs'`).
Thresholded or one-sided statistics are not automatically suitable signed
preranking scores.

Missing p-values can result from all-zero genes or Cook filtering; independent
filtering may leave a finite p-value with missing `padj`. Preserve these distinctions
and report how many genes received finite tests. Do not replace missing values with
zero or one in result tables.

For standard two-sided zero-null Wald tests, preranked enrichment commonly uses
finite **signed `stat` values from the unshrunken table**, including eligible genes
that are not significant. Inspect Cook-filtered rows (a statistic can remain finite
while its p-value is missing), identifier mappings, and tied scores. Do not use an
unsigned DESeq2 LRT statistic, absolute LFC, or a thresholded hit list as this signed
ranking. ORA instead needs a prespecified hit rule and the tested/detectable mapped
background. A product such as `-log10(padj) * abs(LFC)` is not a calibrated test or
a substitute for signed Wald ranking.

## Normalization and shrinkage pitfalls

- Median-of-ratios normalization assumes a suitable reference of unchanged/balanced
  genes; it cannot identify global RNA shifts without external information. Known
  invariant controls must be justified experimentally, not selected because they
  failed to reach significance. See [normalization details](#resource-a853cc7c4b075435).
- Size factors need to be finite and positive, not close to one. Normalized counts
  support within-gene comparisons; they are not TPM and do not correct gene length.
- `refit_cooks=True` replaces eligible extreme counts and refits affected genes;
  it does not delete every outlier sample. Default replacement requires at least
  seven replicates in the relevant design group. Cook filtering of tests is separate.
- `lfc_shrink()` changes both the LFC and `lfcSE`. It leaves existing Wald statistics
  and p-values unchanged. The displayed shrunk LFC divided by its new SE therefore
  need not equal `stat`. Do not rerun testing on the mutated object; create a fresh
  `DeseqStats` from the fitted dataset for another hypothesis.
- A coefficient name that exists is insufficient: it must represent exactly the
  requested contrast. Reverse and non-reference comparisons often require
  releveling/refitting before single-coefficient shrinkage.
- Never independently fit gene chunks and concatenate them as one DESeq2 analysis:
  size factors, dispersion priors/trends, and BH/independent filtering are shared.
  Reduce CPU count, inspect memory, or use `low_memory=True` before changing the
  statistical population.

## Detailed workflows

- [Core workflow](#resource-760f396122ff47fd): a validated Python fit,
  matched shrinkage, and exports.
- [Analysis patterns](#resource-a22a38f2dfdf8db7): paired, batch-adjusted,
  continuous, interaction and multiple-comparison contrasts.
- [Workflow guide](#resource-a853cc7c4b075435): AnnData import, normalization,
  dispersion diagnostics, VST, enrichment handoff, and troubleshooting.
- [API reference](#resource-e29aeacd294b7670): current signatures, data layout,
  upstream example-data endpoint behavior, versions and verification evidence.


## Runtime notes

### Environment and dependencies

Requires Python >=3.11 and PyDESeq2 0.5.4. Tested current stack uses Python 3.13 and AnnData 0.13.4 (which requires Python >=3.12). Local analyses need no credentials or network; installation and upstream example-data downloads need network access.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "0.5.4"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/analysis_patterns.md`](#resource-a22a38f2dfdf8db7)
- [`references/api_reference.md`](#resource-e29aeacd294b7670)
- [`references/core_workflow_steps.md`](#resource-760f396122ff47fd)
- [`references/workflow_guide.md`](#resource-a853cc7c4b075435)
- [`scripts/run_deseq2_analysis.py`](#resource-038450eda40f913c)

<a id="resource-a22a38f2dfdf8db7"></a>

### `references/analysis_patterns.md`

<!-- embedded-resource: {"path":"references/analysis_patterns.md","encoding":"utf-8","bytes":5188,"sha256":"de25b02590029166c9e22d845f6b194ddbc1f66ef8dfd4a99bffa54186e61894"} -->
````markdown
# Designs and contrasts

The snippets below assume a validated samples × genes count table, aligned
metadata, and `DeseqDataSet`, `DeseqStats`, `numpy as np`, and `pandas as pd`
imports. They were exercised on small synthetic metadata/count matrices; choosing
an estimable scientific model still requires the actual study design.

## Additive adjustment and pairing

`~batch + condition` adjusts for a measured batch effect. `~condition + batch`
spans the same additive model; an explicit contrast selects the condition effect
regardless of term order. Perfect batch/condition confounding is unidentifiable.
Dropping batch changes the estimand and does not solve the confounding.

```python
metadata['condition'] = pd.Categorical(metadata['condition'], categories=['control', 'treated'])
metadata['batch'] = metadata['batch'].astype('category')
dds = DeseqDataSet(counts=counts_df, metadata=metadata, design='~batch + condition', n_cpus=1)
X = dds.obsm['design_matrix']
assert np.linalg.matrix_rank(X.to_numpy()) == X.shape[1] < X.shape[0]
dds.deseq2()
ds = DeseqStats(dds, contrast=['condition', 'treated', 'control'], n_cpus=1)
ds.summary()
```

For repeated conditions within a subject, an additive `~subject + condition` can
model the pairing. Each subject must contribute the appropriate conditions; check
rank and residual degrees of freedom. This is a fixed-effect design, not a random
intercept or a general mixed model. Technical lanes from one library are not
independent subjects.

## Continuous variables

Store age/dose as numeric if the intended effect is per numeric unit. Conversely,
integer-coded categories need categorical dtype or `C(variable)`. Centering/scaling
changes the interpretation; record units and the center used.

```python
metadata['age'] = pd.to_numeric(metadata['age'], errors='raise')
dds = DeseqDataSet(counts=counts_df, metadata=metadata, design='~age + condition', n_cpus=1)
dds.deseq2()
# Difference between age 51 and 50 in the control group: effect per one age unit.
v = np.asarray(dds.cond(age=51, condition='control') - dds.cond(age=50, condition='control'))
ds = DeseqStats(dds, contrast=v, n_cpus=1)
ds.summary()
```

For a raw design-matrix DataFrame, align rows to samples and use a finite 1D NumPy
contrast vector with one entry per design column. `cond()` and string factor
contrasts require the formula-based constructor.

## Interactions: simple effects versus differences of effects

Set both factors' reference levels before fitting and retain all observed cells:

```python
metadata['group'] = pd.Categorical(metadata['group'], categories=['A', 'B'])
metadata['condition'] = pd.Categorical(metadata['condition'], categories=['control', 'treated'])
dds = DeseqDataSet(counts=counts_df, metadata=metadata, design='~group * condition', n_cpus=1)
X = dds.obsm['design_matrix']
assert np.linalg.matrix_rank(X.to_numpy()) == X.shape[1] < X.shape[0]
dds.deseq2()
effect_A = dds.cond(group='A', condition='treated') - dds.cond(group='A', condition='control')
effect_B = dds.cond(group='B', condition='treated') - dds.cond(group='B', condition='control')
# Difference in log2 treatment effects: B minus A, not the treatment effect within B.
interaction = np.asarray(effect_B - effect_A)
ds = DeseqStats(dds, contrast=interaction, n_cpus=1)
ds.summary()
```

Use `np.asarray(effect_B)` to test the simple treatment effect in B. A main-effect
coefficient in an interaction model refers to the other factor's reference level,
not a universal or averaged treatment effect. `cond()` fills unspecified factors
with baseline/default values, so specify the context deliberately. Compound
contrasts cannot be shrunk by selecting one of their component coefficients.

## Multiple comparisons and thresholded tests

Reuse a fitted dataset, but create a fresh `DeseqStats` for every comparison and
copy its results before another operation mutates the object:

```python
all_results = {}
for treatment in ['treatment_A', 'treatment_B']:
    stats = DeseqStats(dds_multi, contrast=['condition', treatment, 'control'], alpha=0.05, n_cpus=1)
    stats.summary()
    all_results[treatment] = stats.results_df.copy(deep=True)
```

The above block assumes `dds_multi` was fitted to metadata containing those exact
levels. BH adjustment is performed separately for each contrast. Prespecify the
family if interpreting discoveries jointly across many comparisons.

```python
# A fresh test of |log2FC| > 1, rather than filtering a zero-null test by observed LFC.
threshold_test = DeseqStats(dds, contrast=interaction, lfc_null=1,
                           alt_hypothesis='greaterAbs', n_cpus=1)
threshold_test.summary()
```

This example tests the interaction effect's magnitude because `interaction` is
its contrast; substitute the exact intended contrast for another hypothesis.

Sources: [formulaic contrast construction](https://formulaic-contrasts.readthedocs.io/en/latest/contrasts.html),
[formulaic API](https://formulaic-contrasts.readthedocs.io/en/latest/generated/formulaic_contrasts.FormulaicContrasts.html),
[DESeq2 design guidance](https://bioconductor.org/packages/release/bioc/vignettes/DESeq2/inst/doc/DESeq2.html#model-matrix-not-full-rank).

````

<a id="resource-e29aeacd294b7670"></a>

### `references/api_reference.md`

<!-- embedded-resource: {"path":"references/api_reference.md","encoding":"utf-8","bytes":8990,"sha256":"8f60f7302417b8c094e3e716c1435aea4ebff556c3e90fe389dc0f5bb8509f75"} -->
````markdown
# PyDESeq2 0.5.4 API and verification notes

Reviewed 2026-10-01 against the published release, official stable documentation,
`v0.5.4` source and a local native runtime. This is a focused contract reference,
not a complete replacement for upstream documentation.

## Installation and tested scope

The [current release](https://pypi.org/project/pydeseq2/0.5.4/) is 0.5.4 and requires
Python >=3.11. Its dependency floor includes AnnData >=0.11, NumPy >=2,
pandas >=2.2, SciPy >=1.12, scikit-learn >=1.4, formulaic >=1.0.2, and
formulaic-contrasts >=0.2.0. Dependency floors are not a claim that every later
combination was tested. AnnData 0.13.4 requires Python >=3.12.

The native review used Python 3.13.3, PyDESeq2 0.5.4, AnnData 0.13.4,
pandas 3.0.6, NumPy 2.5.1, SciPy 1.18.1, scikit-learn 1.9.1,
formulaic 1.2.2, formulaic-contrasts 1.0.0, and Matplotlib 3.11.2.
Tests cover synthetic numerical/input/contrast contracts and real H5AD round-trips.
They do not establish R/Python numerical equivalence, real biological calibration,
large-data memory performance, or all inference backends/platforms.

## `DeseqDataSet`

```python
from pydeseq2.dds import DeseqDataSet
from pydeseq2.default_inference import DefaultInference

dds = DeseqDataSet(
    counts=counts_df, metadata=metadata, design='~condition',
    fit_type='parametric', size_factors_fit_type='ratio',
    refit_cooks=True, min_replicates=7,
    inference=DefaultInference(n_cpus=1), low_memory=False,
)
dds.deseq2()  # required before constructing DeseqStats
```

- `counts`: samples × genes nonnegative integer DataFrame; `metadata` has matching
  sample rows. Alternatively use `adata=` with counts in `.X` and annotations in
  `.obs`; do not also supply counts/metadata. Sparse input is not a guarantee of a
  sparse complete fit. Validate/densify a small matrix intentionally.
- `design`: formula string or explicit design DataFrame. The older `design_factors`,
  `continuous_factors`, and `ref_level` parameters are deprecated. Formulaic uses
  numeric variables continuously; set categorical dtype/reference levels explicitly.
- `fit_type`: `'parametric'` or `'mean'`; the former can fall back with a warning.
- `size_factors_fit_type`: `'ratio'`, `'poscounts'`, or `'iterative'`.
  `control_genes` selects gene indexers, with the release-specific caveats in the
  [workflow guide](workflow_guide.md).
- `refit_cooks`: eligible count replacement and refitting; not sample deletion.
  `min_replicates` defaults to seven.
- `n_cpus` can be set directly or on `DefaultInference`; reuse a bounded inference
  object for fitting/testing. `quiet=True` reduces routine messages, not all warnings.

Methods:

| Method | Contract |
| --- | --- |
| `deseq2(fit_type=None)` | Fit normalization, dispersions, LFCs and Cook diagnostics/refits; updates in place. |
| `fit_size_factors(fit_type=None, control_genes=None)` | Normalize only; check positive finite factors. |
| `cond(**kwargs)` | Formula-based condition vector; unspecified factors use defaults/baselines. |
| `contrast(column, baseline, group_to_compare)` | Formula-based simple pairwise contrast vector. |
| `plot_dispersions(log=True, save_path=None, **kwargs)` | Plot gene-wise, fitted and final dispersions. |
| `vst(use_design=False, fit_type=None)` | Fits/applies VST and stores `layers['vst_counts']`. |
| `vst_fit(use_design=False)` / `vst_transform(counts=None)` | Separate fitted transformation and application; held-out use needs method-specific validation. |
| `to_picklable_anndata()` | Plain AnnData snapshot; converts formulaic design matrix to DataFrame. |

## AnnData layout after fitting

| Field | Meaning |
| --- | --- |
| `X` | Input sample × gene counts. |
| `obs['size_factors']` | One positive normalization factor per sample. |
| `obsm['design_matrix']` | Sample × coefficient design matrix. |
| `layers['normed_counts']` | Counts divided by sample factors; not TPM or VST. |
| `layers['cooks']` | Sample × gene Cook diagnostic matrix, if retained. |
| `var['genewise_dispersions']`, `['fitted_dispersions']`, `['MAP_dispersions']`, `['dispersions']` | Gene-wise/trend/MAP/final estimates. |
| `varm['LFC']` | Gene × coefficient estimates in **natural log**, not log2. |
| `var['_LFC_converged']` and other underscore fields | Useful release-specific diagnostic flags; not a stable cross-version schema. |
| `uns` | Shared trend/prior parameters; contents depend on method/fallback. |

`DeseqStats.results_df` is stored on the statistics object, not automatically in
this AnnData. Save the result CSVs separately. An H5AD snapshot cannot recreate
formulaic contrasts or resume every estimator method simply by reading it back.

## `DeseqStats`

```python
from pydeseq2.ds import DeseqStats

ds = DeseqStats(dds, contrast=['condition', 'treated', 'control'], alpha=0.05,
                cooks_filter=True, independent_filter=True, n_cpus=1)
ds.summary()
```

`contrast` is mandatory: a three-string list `[factor, numerator, denominator]`
or a 1D NumPy vector with one entry per design column. Check finite entries,
nonzero contrast and biological estimability. Numeric vectors should be NumPy
arrays, not numeric Python lists interpreted as factor contrasts.

`lfc_null=0.0` is in log2 units. `alt_hypothesis=None` gives the usual two-sided
Wald test. `'greaterAbs'`, `'lessAbs'`, `'greater'`, and `'less'` specify different
alternatives; choose deliberately. `summary(lfc_null=..., alt_hypothesis=...)`
can replace the hypothesis and rerun testing, but do so on an unshrunken object.
`prior_LFC_var` is an optional ridge prior and is distinct from apeGLM shrinkage.

`summary()` updates `results_df` with `baseMean`, `log2FoldChange`, `lfcSE`,
`stat`, `pvalue`, and `padj`. `baseMean` is the mean normalized count across all
samples, not either condition's mean. Original LFC and SE are log2 values;
`stat` is dimensionless. The usual zero-null two-sided statistic is signed.
Cook/independent filtering can produce missing p-values/adjusted p-values.

`lfc_shrink(coeff, adapt=True)` selects a **single column name** from the LFC
matrix and uses an apeGLM-style heavy-tailed prior. It mutates `ds.LFC`, `ds.SE`,
and the table's `log2FoldChange` and `lfcSE`, keeping existing `stat`, `pvalue`,
and `padj`. The source writes the selected coefficient to the table even when
it differs from the original contrast. Check that the exact contrast is the
positive unit vector for that coefficient, or relevel/refit/use unshrunk results.
NaN/infinite shrinkage estimates can leave individual original estimates in place;
inspect warnings and `_LFC_shrink_converged` instead of assuming universal success.

## Preprocessing and upstream example data

`pydeseq2.preprocessing` provides `deseq2_norm(counts)` returning
`(normalized_counts, size_factors)`, plus `deseq2_norm_fit(counts)` and
`deseq2_norm_transform(counts, logmeans, filtered_genes)`. It does not perform the
skill's manual sample exclusions or gene prefilter. Its ratio-only utilities do
not automatically select an alternative method when geometric means are unusable.

```python
from pydeseq2.utils import load_example_data

example_counts = load_example_data(modality='raw_counts', dataset='synthetic', debug=False)
example_metadata = load_example_data(modality='metadata', dataset='synthetic', debug=False)
```

Each call returns **one DataFrame**, not a tuple. With no packaged `datasets/`
directory, 0.5.4 downloads public CSVs using unauthenticated GET from
`https://raw.githubusercontent.com/owkin/PyDESeq2/main/datasets/synthetic/`
(`test_counts.csv` or `test_metadata.csv`; source inserts an extra slash).
There is no request body, API version, token or pagination. It transposes the
count CSV. This moving `main` data source is unsuitable as a pinned benchmark;
retain a versioned fixture/checksum for reproducibility. `debug=True` is unreliable
for raw counts in this release: the source tries to sample 100 rows after first
sampling ten. Use `debug=False` and subset both modalities explicitly if needed.

No hosted analysis service or authenticated scientific endpoint is needed for a
local fit. Network example loading is a tiny public-data check, not a validation
of a scientific dataset or remote computation.

## Sources

- [Official dataset API](https://pydeseq2.readthedocs.io/en/stable/api/docstrings/pydeseq2.dds.DeseqDataSet.html)
- [Official statistics API](https://pydeseq2.readthedocs.io/en/stable/api/docstrings/pydeseq2.ds.DeseqStats.html)
- [Release metadata and requirements](https://pydeseq2.readthedocs.io/en/stable/usage/requirements.html)
- [Tagged dataset implementation](https://github.com/scverse/PyDESeq2/blob/v0.5.4/pydeseq2/dds.py)
- [Tagged statistics implementation](https://github.com/scverse/PyDESeq2/blob/v0.5.4/pydeseq2/ds.py)
- [Tagged utilities and example loader](https://github.com/scverse/PyDESeq2/blob/v0.5.4/pydeseq2/utils.py)
- [Tagged preprocessing](https://github.com/scverse/PyDESeq2/blob/v0.5.4/pydeseq2/preprocessing.py)

````

<a id="resource-760f396122ff47fd"></a>

### `references/core_workflow_steps.md`

<!-- embedded-resource: {"path":"references/core_workflow_steps.md","encoding":"utf-8","bytes":3493,"sha256":"af01451d1ed181f7d0194e28a0ece6ee16bdc5896f463f9b245eff8b47fd2a78"} -->
````markdown
# Core workflow

This pattern targets PyDESeq2 0.5.4. The small native regression fixtures execute
these APIs; paths and scientific metadata must be supplied for the actual study.
For robust CSV loading and validation, use the bundled driver. This example starts
with **validated** `counts_df` (samples × genes) and exactly aligned `metadata`,
with nonmissing `condition` containing only `control` and `treated`.

```python
import numpy as np
import pandas as pd
from pydeseq2.dds import DeseqDataSet
from pydeseq2.ds import DeseqStats
from pydeseq2.default_inference import DefaultInference

assert counts_df.index.is_unique and counts_df.columns.is_unique
assert metadata.index.is_unique and counts_df.index.equals(metadata.index)
assert metadata['condition'].notna().all()
assert set(metadata['condition']) == {'control', 'treated'}
values = counts_df.to_numpy()
assert np.isfinite(values).all() and (values >= 0).all()
assert (values == np.floor(values)).all() and (values.sum(axis=1) > 0).all()
# Deliberate sample exclusions precede this prespecified example gene prefilter.
counts_df = counts_df.loc[:, counts_df.sum(axis=0) >= 10].copy()
assert counts_df.shape[1] > 0 and (counts_df.sum(axis=1) > 0).all()
metadata = metadata.copy()
metadata['condition'] = pd.Categorical(metadata['condition'], categories=['control', 'treated'])

inference = DefaultInference(n_cpus=1)
dds = DeseqDataSet(counts=counts_df, metadata=metadata, design='~condition',
                   refit_cooks=True, inference=inference)
X = dds.obsm['design_matrix']
assert X.index.equals(counts_df.index)
assert np.linalg.matrix_rank(X.to_numpy()) == X.shape[1] < X.shape[0]
dds.deseq2()
assert np.isfinite(dds.obs['size_factors']).all()
assert (dds.obs['size_factors'] > 0).all()

alpha = 0.05
contrast = ['condition', 'treated', 'control']
ds = DeseqStats(dds, contrast=contrast, alpha=alpha, inference=inference)
ds.summary()
wald_results = ds.results_df.copy(deep=True)
wald_results.to_csv('results_unshrunken.csv')

# Optional shrinkage: this simple reference-coded comparison is a single coefficient.
coeff = 'condition[T.treated]'
vector = np.asarray(dds.contrast(column='condition', baseline='control', group_to_compare='treated'))
unit = np.zeros(X.shape[1])
unit[X.columns.get_loc(coeff)] = 1
assert np.allclose(vector, unit)
ds.lfc_shrink(coeff=coeff)
ds.results_df.to_csv('results_shrunken.csv')
wald_results.loc[wald_results.padj < alpha].to_csv('significant_genes.csv')
dds.to_picklable_anndata().write_h5ad('dds_result.h5ad')
```

`dds.deseq2()` estimates size factors, gene-wise/trend/MAP dispersions and LFCs,
then computes Cook diagnostics and eligible replacement/refitting. It does not
perform the contrast test; `DeseqStats.summary()` does that.

The significance CSV above deliberately uses unshrunk effects. The standalone
CLI's significant CSV uses its current effect estimates; both use the preserved
Wald p-values. Label outputs clearly when communicating them.

`dds.varm['LFC']` remains natural-log model coefficients. Results tables report
log2 effects; compare after dividing coefficients by `np.log(2)`. Keep original
counts, full results, formula, contrast, thresholds, versions, exclusions and
normalization choices. H5AD preserves arrays/annotations but does not reconstruct
the Python model's formulaic machinery; retain the original analysis code.

Source: [official minimal workflow](https://pydeseq2.readthedocs.io/en/stable/auto_examples/plot_minimal_pydeseq2_pipeline.html).

````

<a id="resource-a853cc7c4b075435"></a>

### `references/workflow_guide.md`

<!-- embedded-resource: {"path":"references/workflow_guide.md","encoding":"utf-8","bytes":9179,"sha256":"abcb6571119c4aa1611e959a8d780f76b0036b6da0f90277e2cba66ab7cd83c5"} -->
````markdown
# Normalization, QC, and downstream use

## Importing counts from AnnData

`obs` indexes samples and `var` indexes genes. Establish which matrix contains
counts from preprocessing provenance: neither `.X`, `.raw.X`, nor a layer named
`counts` guarantees that values are unnormalized. PyDESeq2's `adata=` constructor
reads `.X`; it has no `layer=` argument. For a small dataset with a verified counts
layer, this conversion was tested with dense and CSR inputs:

```python
import numpy as np
import pandas as pd
from scipy import sparse

matrix = adata.layers['counts']  # verified count provenance, not inferred from name
# Dense storage is needed downstream; check the memory cost before materializing.
if sparse.issparse(matrix):
    matrix = matrix.toarray()
counts_df = pd.DataFrame(matrix, index=adata.obs_names, columns=adata.var_names)
metadata = adata.obs.copy()
assert counts_df.index.is_unique and counts_df.columns.is_unique
assert np.isfinite(counts_df.to_numpy()).all()
```

Resolve missing annotations across **all** design variables before fitting.
Explicitly log any sample exclusions, then perform gene filtering. Never infer
transposition from whether the number of genes exceeds the number of samples.

AnnData 0.13 exposes `layers[None]` as an alias for `.X`. Avoid loops assuming every
layer key is a string, and never delete the alias as a workaround. A fitted
PyDESeq2 0.5.4 object was successfully exported with
`dds.to_picklable_anndata().write_h5ad(...)` and reloaded under AnnData 0.13.4.

## Size factors and count normalization

For the ratio method, positive-in-every-sample genes define geometric reference
counts. PyDESeq2 computes each sample's factor as the exponential of its median
log count/reference ratio. `normed_counts = X / size_factors[:, None]`. This is
within-gene library/composition normalization; it is not cross-gene length correction.

Size factors need not cluster near one. Inspect library totals, composition,
replicate structure and external controls together; a wide factor range is a QC
lead, not an automatic failure. Broad unidirectional expression shifts can violate
the default reference assumption. Use prespecified invariant control genes only
when they have defensible experimental support.

```python
from pydeseq2.dds import DeseqDataSet

normalization_dds = DeseqDataSet(
    counts=counts_df, metadata=metadata, design='~condition',
    size_factors_fit_type='ratio', n_cpus=1,
)
normalization_dds.fit_size_factors()
sf = normalization_dds.obs['size_factors'].to_numpy()
assert np.isfinite(sf).all() and (sf > 0).all()
np.testing.assert_allclose(normalization_dds.layers['normed_counts'], counts_df.to_numpy() / sf[:, None])
```

Normalization options in 0.5.4:

- `ratio` is default. If every gene contains a zero, `DeseqDataSet` warns and
  switches to iterative estimation. The standalone `preprocessing.deseq2_norm`
  does **not** provide that fallback.
- `poscounts` uses positive entries, replacing zeros' log contribution with zero
  when calculating gene log means, then centers size factors to geometric mean one.
  The released implementation additionally selects genes with `logmeans > 0`:
  all-zero **and all-zero/one** genes are excluded. A binary-only native fixture
  produced missing factors. Check factors explicitly; do not treat this as a
  general per-cell single-cell DE method.
- `iterative` estimates factors with an intercept-only fit. In the released source,
  the `control_genes` mask is not passed into this branch, including automatic
  fallback. Do not claim control-only normalization if iteration was used.
- `control_genes` accepts valid AnnData gene indexers for ratio/poscounts. Ensure
  selected controls survived filtering and contain usable positive counts for
  every sample; checking only that names exist is insufficient.

Record the actual method and fallback warnings. Changing normalization to obtain
more significant genes is not a validation strategy.

## Dispersion and model diagnostics

For a negative-binomial count with mean `mu`, the dispersion convention is
`variance = mu + dispersion * mu**2`. PyDESeq2 estimates gene-wise dispersions,
fits a parametric trend or a mean trend, and obtains MAP dispersions. This is
dispersion shrinkage; it is separate from optional LFC shrinkage after testing.

The parametric trend can fail and fall back to a mean trend. This occurred in the
small Poisson-like regression fixture and is reported, not hidden. Tiny panels
provide little information for global dispersion estimation. Inspect nonfinite
estimates, convergence fields, the trend and mean/count distributions. A plausible
plot or convergence flag does not establish model adequacy or biological validity.

```python
import matplotlib.pyplot as plt

dds.plot_dispersions(save_path='dispersion_plot.png')
plt.close('all')
print(dds.var[['genewise_dispersions', 'dispersions', '_LFC_converged']].head())
print(dds.obs['size_factors'])
```

The model requires independent biological replication and residual degrees of
freedom. The library warns on rank deficiency; the bundled driver explicitly
stops. An interaction cannot recover information absent from a confounded design.

Cook replacement and Cook test filtering are different operations. Default
`min_replicates=7` governs eligible replacement; a three-versus-three experiment
may still have Cook-filtered results without replacement. Do not delete samples
because one gene has a large Cook distance. Inspect sample-wide QC and preserve the
reason for any scientifically justified exclusion.

## Missing tests, adjusted p-values, and plots

All-zero genes lack estimable coefficients/tests. Extreme Cook outliers can have
missing p-values; the original statistic may still be present. Independent
filtering uses normalized mean count to select a rejection threshold for the
specified `alpha`, leaving some adjusted p-values missing. It differs from the
manual prefilter and does not remove those genes' rows from the result table.

A p-value histogram need not be flat: true effects, discrete low-count tests,
filtering, model errors and sample structure all affect it. Uniform null behavior
is an idealization, not a required shape for a mixed real dataset. Compare with
QC and study design rather than using the histogram alone to certify the analysis.

For a volcano plot, omit missing y values and cap exact zero adjusted p-values
only in the plotting copy:

```python
plot_results = wald_results.copy()
plot_results['minus_log10_padj'] = -np.log10(plot_results.padj.clip(lower=np.finfo(float).tiny))
ax = plot_results.plot.scatter(x='log2FoldChange', y='minus_log10_padj')
ax.axhline(-np.log10(alpha), linestyle='--', color='gray')
ax.figure.savefig('volcano_plot.png')
plt.close(ax.figure)
```

For MA plots, display normalized mean versus effect; distinguish missing tests from
significant results. Shrunk LFCs can be useful for visualization, but their updated
SE is not the SE that produced the retained Wald statistic.

## VST and memory

```python
dds.vst(use_design=True)
vst_values = dds.layers['vst_counts']
assert vst_values.shape == dds.shape and np.isfinite(vst_values).all()
```

VST is for exploratory PCA, clustering and sample QC. `use_design=False` uses an
intercept-only dispersion model; it is not synonymous with batch correction.
`use_design=True` accounts for the model while estimating the transformation; it
does not subtract fitted batch effects. Never feed VST output back as count input.
Fit transformations on training data for predictive evaluations and explicitly
validate the held-out transformation path for the selected normalization method.

Do not fit independent gene batches and combine results: normalization, dispersion
trends/priors, independent filtering and BH families change. Reduce `n_cpus`, use
`low_memory=True`, and assess dense memory requirements. Low-memory mode removes
some diagnostics, so decide what must be retained before discarding them.

## Enrichment handoff

For a standard two-sided zero-null Wald analysis, preserve gene IDs and select
finite tests without thresholding on significance:

```python
eligible = np.isfinite(wald_results['stat']) & np.isfinite(wald_results['pvalue'])
ranked = wald_results.loc[eligible, 'stat'].sort_values(ascending=False)
assert ranked.index.is_unique
ranked.to_csv('signed_wald_ranking.csv', header=['stat'])
```

This excludes Cook-filtered p-values while keeping genes with finite p-values and
missing `padj` from independent filtering. State that eligibility policy. Resolve
one-to-many/many-to-one identifier mappings before ranking and preserve the tested
universe for ORA. These are handoff semantics; no enrichment service was called
as part of this skill's refresh.

Sources: [released normalization source](https://github.com/scverse/PyDESeq2/blob/v0.5.4/pydeseq2/preprocessing.py),
[released dataset source](https://github.com/scverse/PyDESeq2/blob/v0.5.4/pydeseq2/dds.py),
[step-by-step tutorial](https://pydeseq2.readthedocs.io/en/stable/auto_examples/plot_step_by_step.html),
[DESeq2 statistical guidance](https://bioconductor.org/packages/release/bioc/vignettes/DESeq2/inst/doc/DESeq2.html).

````

<a id="resource-038450eda40f913c"></a>

### `scripts/run_deseq2_analysis.py`

<!-- embedded-resource: {"path":"scripts/run_deseq2_analysis.py","encoding":"utf-8","bytes":17909,"sha256":"d99ee5d170fdeea2f80ab3282a9a5fff6e4bf7c3f784af5a4cc4211b1ab2b622"} -->
````python
#!/usr/bin/env python3
"""
PyDESeq2 Analysis Script

This script performs a complete differential expression analysis using PyDESeq2.
It can be used as a template for standard RNA-seq DEA workflows.

Usage:
    python run_deseq2_analysis.py --counts counts.csv --metadata metadata.csv \
           --design "~condition" --contrast condition treated control \
           --output results/

Requirements:
    - pydeseq2
    - pandas
    - matplotlib (installed by PyDESeq2; used for plots)
"""

import argparse
import csv
import json
from importlib.metadata import version
import sys
from pathlib import Path

import numpy as np
import pandas as pd

try:
    from pydeseq2.dds import DeseqDataSet
    from pydeseq2.default_inference import DefaultInference
    from pydeseq2.ds import DeseqStats
except ImportError:
    print("Error: pydeseq2 not installed. Install with: uv pip install pydeseq2==0.5.4")
    sys.exit(1)


def read_indexed_csv(path):
    """Reject ambiguous source headers before pandas can rename duplicates."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        header = next(reader, [])
        for line_number, row in enumerate(reader, start=2):
            if len(row) != len(header):
                raise ValueError(f"CSV row {line_number} has the wrong number of fields")
    if len(header) < 2 or any(not item.strip() for item in header[1:]):
        raise ValueError("CSV requires an identifier column and named data columns")
    if len(set(header)) != len(header):
        raise ValueError("CSV contains duplicate headers")
    frame = pd.read_csv(path, dtype={0: str})
    frame = frame.set_index(frame.columns[0])
    for axis in (frame.index, frame.columns):
        if axis.has_duplicates or axis.isna().any() or any(not str(x).strip() for x in axis):
            raise ValueError("Sample, gene, and metadata identifiers must be nonempty and unique")
    return frame


def validate_counts(counts_df):
    """Validate the count domain; integer-valued data do not prove raw-count provenance."""
    if counts_df.empty:
        raise ValueError("Count matrix must contain samples and genes")
    try:
        values = counts_df.to_numpy(dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError("Counts must be numeric") from exc
    if not np.isfinite(values).all():
        raise ValueError("Counts must be finite without missing values")
    if (values < 0).any():
        raise ValueError("Count matrix contains negative values")
    if (values != np.floor(values)).any() or (values > 2**53 - 1).any():
        raise ValueError("Counts must be exact nonnegative integers no larger than 2**53 - 1")
    if (values.sum(axis=1) == 0).any():
        raise ValueError("Every sample must have positive total counts")


def load_and_validate_data(counts_path, metadata_path, transpose_counts=True):
    """Load explicitly oriented CSVs, require the same sample set, then align."""
    counts_df = read_indexed_csv(counts_path)
    if transpose_counts:
        counts_df = counts_df.T
    metadata = read_indexed_csv(metadata_path)
    if set(counts_df.index) != set(metadata.index):
        raise ValueError("Sample sets differ; resolve omissions explicitly before analysis")
    metadata = metadata.loc[counts_df.index].copy()
    validate_counts(counts_df)
    print(f"[OK] Loaded {counts_df.shape[0]} samples x {counts_df.shape[1]} genes")
    return counts_df.astype(np.int64), metadata


def filter_data(counts_df, metadata, min_counts=10, condition_col=None):
    """Apply a declared total-count gene prefilter without silently excluding samples."""
    if isinstance(min_counts, bool) or not isinstance(min_counts, (int, np.integer)) or min_counts < 0:
        raise ValueError("min_counts must be a nonnegative integer")
    if not counts_df.index.equals(metadata.index):
        raise ValueError("Counts and metadata sample order must match")
    if condition_col:
        if condition_col not in metadata:
            raise ValueError(f"Missing contrast column: {condition_col}")
        if metadata[condition_col].isna().any():
            raise ValueError("Missing contrast annotations; resolve sample exclusions explicitly")
    validate_counts(counts_df)
    counts_df = counts_df.loc[:, counts_df.sum(axis=0) >= min_counts].copy()
    validate_counts(counts_df)
    print(f"[OK] Retained {counts_df.shape[1]} genes at total counts >= {min_counts}")
    return counts_df, metadata


def prepare_contrast_metadata(metadata, contrast):
    """Set the CLI categorical reference before fitting, preserving all observed levels."""
    variable, tested, reference = contrast
    if variable not in metadata or metadata[variable].isna().any():
        raise ValueError("Contrast variable must exist and have no missing annotations")
    values = metadata[variable].astype(str)
    levels = list(pd.unique(values))
    if tested == reference or tested not in levels or reference not in levels:
        raise ValueError("Contrast requires two distinct observed levels")
    metadata = metadata.copy()
    metadata[variable] = pd.Categorical(values, categories=[reference] + [x for x in levels if x != reference])
    return metadata


def run_deseq2(counts_df, metadata, design, n_cpus=1):
    """Run DESeq2 normalization and fitting."""
    print(f"\nInitializing DeseqDataSet with design: {design}")

    validate_counts(counts_df)
    if n_cpus < 1:
        raise ValueError("n_cpus must be positive")
    inference = DefaultInference(n_cpus=n_cpus)
    dds = DeseqDataSet(
        counts=counts_df,
        metadata=metadata,
        design=design,
        refit_cooks=True,
        inference=inference,
        quiet=False
    )

    matrix = dds.obsm["design_matrix"]
    if not matrix.index.equals(counts_df.index) or not np.isfinite(matrix.to_numpy()).all():
        raise ValueError("Design matrix must retain every sample and contain finite values")
    if np.linalg.matrix_rank(matrix.to_numpy()) != matrix.shape[1]:
        raise ValueError("Design is not full rank; inspect confounding and redundant terms")
    if matrix.shape[0] <= matrix.shape[1]:
        raise ValueError("Design requires residual degrees of freedom and biological replication")

    print("\nRunning DESeq2 pipeline...")
    print("  Step 1/7: Computing size factors...")
    print("  Step 2/7: Fitting genewise dispersions...")
    print("  Step 3/7: Fitting dispersion trend curve...")
    print("  Step 4/7: Computing dispersion priors...")
    print("  Step 5/7: Fitting MAP dispersions...")
    print("  Step 6/7: Fitting log fold changes...")
    print("  Step 7/7: Calculating Cook's distances...")

    dds.deseq2()

    print("\n[OK] DESeq2 fitting complete")

    return dds, inference


def infer_shrink_coeff(dds, contrast, coeff=None):
    """Require the tested contrast to equal one positive design coefficient."""
    columns = list(dds.obsm["design_matrix"].columns)
    vector = np.asarray(dds.contrast(column=contrast[0], group_to_compare=contrast[1], baseline=contrast[2]))
    matches = [name for i, name in enumerate(columns)
               if np.allclose(vector, np.eye(len(columns))[i], rtol=0, atol=1e-12)]
    if len(matches) != 1 or (coeff is not None and coeff != matches[0]):
        raise ValueError(
            "LFC shrinkage needs a single positive coefficient matching the exact contrast. "
            f"Contrast vector: {vector.tolist()}; columns: {columns}. "
            "Relevel and refit, or use --no-shrink; --shrink-coeff cannot override a mismatch."
        )
    return matches[0]


def run_statistical_tests(dds, contrast, alpha=0.05, shrink_lfc=True, inference=None, shrink_coeff=None):
    """Perform Wald tests and compute p-values."""
    if not np.isfinite(alpha) or not 0 < alpha < 1:
        raise ValueError("alpha must be finite and between 0 and 1")
    coeff = infer_shrink_coeff(dds, contrast, shrink_coeff) if shrink_lfc else None
    print(f"\nPerforming statistical tests...")
    print(f"  Contrast: {contrast}")
    print(f"  Significance threshold: {alpha}")

    ds = DeseqStats(
        dds,
        contrast=contrast,
        alpha=alpha,
        cooks_filter=True,
        independent_filter=True,
        inference=inference,
        quiet=False
    )

    print("\n  Running Wald tests...")
    print("  Filtering outliers based on Cook's distance...")
    print("  Applying independent filtering...")
    print("  Adjusting p-values (Benjamini-Hochberg)...")

    ds.summary()
    ds.unshrunk_results_df = ds.results_df.copy(deep=True)
    ds.shrink_coeff = coeff

    print("\n[OK] Statistical testing complete")

    # Optional LFC shrinkage
    if shrink_lfc:
        print("\nApplying LFC shrinkage for visualization...")
        ds.lfc_shrink(coeff=coeff)
        print("[OK] LFC shrinkage complete")

    return ds


def save_results(ds, dds, output_dir):
    """Save results and intermediate objects."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\nSaving results to {output_dir}/")

    # Save statistical results
    results_path = output_dir / "deseq2_results.csv"
    ds.results_df.to_csv(results_path)
    unshrunk = getattr(ds, "unshrunk_results_df", ds.results_df)
    unshrunk.to_csv(output_dir / "deseq2_results_unshrunken.csv")
    print(f"  Saved: {results_path}")

    # Save significant genes
    alpha = ds.alpha
    significant = ds.results_df[ds.results_df.padj < alpha]
    sig_path = output_dir / "significant_genes.csv"
    significant.to_csv(sig_path)
    print(f"  Saved: {sig_path} ({len(significant)} significant genes)")

    # Save sorted results
    sorted_results = ds.results_df.sort_values("padj")
    sorted_path = output_dir / "results_sorted_by_padj.csv"
    sorted_results.to_csv(sorted_path)
    print(f"  Saved: {sorted_path}")

    # Save as AnnData/H5AD to avoid unsafe pickle interchange.
    dds_path = output_dir / "deseq_dataset.h5ad"
    dds.to_picklable_anndata().write_h5ad(dds_path)
    print(f"  Saved: {dds_path}")

    manifest = {
        "alpha": alpha,
        "design": getattr(dds, "design", None),
        "size_factors_fit_type_requested": getattr(dds, "size_factors_fit_type", None),
        "retained_genes": len(ds.results_df),
        "contrast": list(ds.contrast),
        "shrink_coefficient": getattr(ds, "shrink_coeff", None),
        "pvalues_and_stat": "unshrunken Wald test",
        "versions": {name: version(name) for name in ("pydeseq2", "anndata", "numpy", "pandas")},
    }
    (output_dir / "analysis_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    # Print summary
    print(f"\n{'='*60}")
    print("ANALYSIS SUMMARY")
    print(f"{'='*60}")
    print(f"Genes retained: {len(ds.results_df)}; finite p-values: {ds.results_df.pvalue.notna().sum()}")
    print(f"Significant genes (padj < {alpha}): {len(significant)}")
    print(f"Upregulated: {len(significant[significant.log2FoldChange > 0])}")
    print(f"Downregulated: {len(significant[significant.log2FoldChange < 0])}")
    print(f"{'='*60}")

    # Show top genes
    print("\nTop 10 most significant genes:")
    print(sorted_results.head(10)[["baseMean", "log2FoldChange", "pvalue", "padj"]])

    return results_path


def create_plots(ds, output_dir):
    """Create basic visualization plots."""
    try:
        import matplotlib.pyplot as plt
        import numpy as np
    except ImportError:
        print("\nNote: matplotlib not installed. Skipping plot generation.")
        return

    output_dir = Path(output_dir)
    results = ds.results_df.copy()
    alpha = ds.alpha
    output_dir.mkdir(parents=True, exist_ok=True)

    print("\nGenerating plots...")

    # Volcano plot
    # Missing adjusted p-values remain missing; zero p-values are capped only for display.
    results["-log10(padj)"] = -np.log10(results.padj.clip(lower=np.finfo(float).tiny))

    plt.figure(figsize=(10, 6))
    significant = results.padj < alpha
    plt.scatter(
        results.loc[~significant, "log2FoldChange"],
        results.loc[~significant, "-log10(padj)"],
        alpha=0.3, s=10, c='gray', label='Not significant'
    )
    plt.scatter(
        results.loc[significant, "log2FoldChange"],
        results.loc[significant, "-log10(padj)"],
        alpha=0.6, s=10, c='red', label=f'Significant (padj < {alpha})'
    )
    plt.axhline(-np.log10(alpha), color='blue', linestyle='--', linewidth=1, alpha=0.5)
    plt.axvline(1, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    plt.axvline(-1, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    plt.xlabel("Log2 Fold Change", fontsize=12)
    plt.ylabel("-Log10(Adjusted P-value)", fontsize=12)
    plt.title("Volcano Plot", fontsize=14, fontweight='bold')
    plt.legend()
    plt.tight_layout()
    volcano_path = output_dir / "volcano_plot.png"
    plt.savefig(volcano_path, dpi=300)
    plt.close()
    print(f"  Saved: {volcano_path}")

    # MA plot: distinguish absent adjusted tests from tested nonsignificant genes.
    plt.figure(figsize=(10, 6))
    tested_nonsignificant = (~significant) & results.padj.notna()
    plt.scatter(
        np.log10(results.loc[tested_nonsignificant, "baseMean"] + 1),
        results.loc[tested_nonsignificant, "log2FoldChange"],
        alpha=0.3, s=10, c='gray', label='Not significant'
    )
    plt.scatter(
        np.log10(results.loc[significant, "baseMean"] + 1),
        results.loc[significant, "log2FoldChange"],
        alpha=0.6, s=10, c='red', label=f'Significant (padj < {alpha})'
    )
    missing = results.padj.isna()
    plt.scatter(
        np.log10(results.loc[missing, "baseMean"] + 1),
        results.loc[missing, "log2FoldChange"],
        alpha=0.4, s=12, c='silver', marker='x', label='No adjusted p-value'
    )
    plt.axhline(0, color='blue', linestyle='--', linewidth=1, alpha=0.5)
    plt.xlabel("Log10(Base Mean + 1)", fontsize=12)
    plt.ylabel("Log2 Fold Change", fontsize=12)
    plt.title("MA Plot", fontsize=14, fontweight='bold')
    plt.legend()
    plt.tight_layout()
    ma_path = output_dir / "ma_plot.png"
    plt.savefig(ma_path, dpi=300)
    plt.close()
    print(f"  Saved: {ma_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Run PyDESeq2 differential expression analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic analysis
  python run_deseq2_analysis.py \\
    --counts counts.csv \\
    --metadata metadata.csv \\
    --design "~condition" \\
    --contrast condition treated control \\
    --output results/

  # Multi-factor analysis
  python run_deseq2_analysis.py \\
    --counts counts.csv \\
    --metadata metadata.csv \\
    --design "~batch + condition" \\
    --contrast condition treated control \\
    --output results/ \\
    --n-cpus 4 \\
    --shrink-coeff "condition[T.treated]"
        """
    )

    parser.add_argument("--counts", required=True, help="Path to count matrix CSV file")
    parser.add_argument("--metadata", required=True, help="Path to metadata CSV file")
    parser.add_argument("--design", required=True, help="Design formula (e.g., '~condition')")
    parser.add_argument(
        "--contrast",
        nargs=3,
        required=True,
        metavar=("VARIABLE", "TEST", "REFERENCE"),
        help="Contrast specification: variable test_level reference_level",
    )
    parser.add_argument("--output", default="results", help="Output directory (default: results)")
    parser.add_argument(
        "--min-counts",
        type=int,
        default=10,
        help="Minimum total counts for gene filtering (default: 10)",
    )
    parser.add_argument("--alpha", type=float, default=0.05, help="Significance threshold (default: 0.05)")
    parser.add_argument(
        "--no-transpose",
        action="store_true",
        help="Don't transpose count matrix (use if already samples × genes)",
    )
    parser.add_argument("--no-shrink", action="store_true", help="Skip LFC shrinkage")
    parser.add_argument(
        "--shrink-coeff",
        help="Design-matrix coefficient to shrink (e.g., 'condition[T.treated]')",
    )
    parser.add_argument(
        "--n-cpus",
        type=int,
        default=1,
        help="Number of CPUs for parallel processing (default: 1)",
    )
    parser.add_argument("--plots", action="store_true", help="Generate volcano and MA plots")

    args = parser.parse_args()
    if not np.isfinite(args.alpha) or not 0 < args.alpha < 1:
        parser.error("--alpha must be finite and between 0 and 1")
    if args.n_cpus < 1 or args.min_counts < 0:
        parser.error("--n-cpus must be positive and --min-counts nonnegative")
    if args.no_shrink and args.shrink_coeff:
        parser.error("--shrink-coeff cannot be combined with --no-shrink")

    # Load data
    counts_df, metadata = load_and_validate_data(
        args.counts,
        args.metadata,
        transpose_counts=not args.no_transpose,
    )

    # Filter data
    condition_col = args.contrast[0]
    counts_df, metadata = filter_data(
        counts_df,
        metadata,
        min_counts=args.min_counts,
        condition_col=condition_col,
    )

    metadata = prepare_contrast_metadata(metadata, args.contrast)

    # Run DESeq2
    dds, inference = run_deseq2(counts_df, metadata, args.design, n_cpus=args.n_cpus)

    # Statistical testing
    ds = run_statistical_tests(
        dds,
        contrast=args.contrast,
        alpha=args.alpha,
        shrink_lfc=not args.no_shrink,
        inference=inference,
        shrink_coeff=args.shrink_coeff,
    )

    # Save results
    save_results(ds, dds, args.output)

    # Create plots if requested
    if args.plots:
        create_plots(ds, args.output)

    print(f"\n[OK] Analysis complete! Results saved to {args.output}/")


if __name__ == "__main__":
    main()

````
