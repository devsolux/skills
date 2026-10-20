---
name: bioinformatics-scvelo
description: "Performs RNA velocity analysis with scVelo from spliced and unspliced single-cell RNA counts. Fits deterministic or dynamical models, examines gene phase portraits, builds velocity graphs, estimates relative latent time, and ranks velocity-associated genes. Use for directional trajectory hypotheses and kinetic-model diagnostics alongside Scanpy; velocity alone does not establish cell fate or causal drivers."
relations: "bioinformatics-anndata, bioinformatics-cellxgene-census, bioinformatics-scanpy, bioinformatics-scvi-tools"
metadata:
  category: "bioinformatics"
  display-name: "scVelo RNA Velocity"
  source-file: "bioinformatics/bioinformatics-scvelo.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Performs RNA velocity analysis with scVelo from spliced and unspliced single-cell RNA counts."
---

# scVelo RNA Velocity

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-scvelo --output /tmp/bioinformatics-scvelo-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for kinetic analysis of aligned spliced/unspliced RNA counts, directional
trajectory hypotheses, gene-level phase portraits, and dynamical latent time.
Use the [model reference](#resource-c11e5b92c55ea3c2) for assumptions,
transition probabilities, and an optional CellRank handoff.

RNA velocity estimates an expression derivative under a model. Smooth arrows
are not observed cell movement, lineage tracing, causal drivers, or proof of
future fate. The dynamical estimator is not automatically more accurate than
a steady-state estimator on every dataset.

## Tested environment and compatibility

The maintained workflow targets scVelo **0.3.4**, Scanpy **1.12.4**, AnnData
**0.13.4**, NumPy **2.5.3**, pandas **2.3.3**, SciPy **1.18.1**, Matplotlib
**3.11.2**, and loompy **3.0.8** on Python 3.13. Use an isolated environment:

```bash
uv venv --python 3.13 .venv-velocity
uv pip install --python .venv-velocity/bin/python \
  scvelo==0.3.4 scanpy==1.12.4 anndata==0.13.4 numpy==2.5.3 \
  pandas==2.3.3 scipy==1.18.1 matplotlib==3.11.2 loompy==3.0.8
```

The packages above were resolved from cache and tested in an isolated `uv`
environment; shell paths above use POSIX syntax. Installation requires network
access unless packages are cached. No API key is required.

- **Deterministic and dynamical models:** native synthetic fitting, graphs,
  relative times, plots and H5AD round trips are tested on this stack.
- **Stochastic model:** scVelo 0.3.4's default GLS scalar assignment fails with
  NumPy 2. Scanpy 1.12 requires NumPy 2, so installing `numpy<2` beside current
  Scanpy is not a solution. A separately validated legacy Scanpy/NumPy environment
  is required; that legacy stack was not executed in this review. The helper
  rejects this combination before modifying data, without changing the model.
- **pandas 3:** scVelo 0.3.4 dynamical fitting and some plots use operations no
  longer supported by pandas 3. Keep the explicit pandas pin.
- The upstream stable tutorial still contains removed `scv.read` and older
  preprocessing calls. Check the [0.3.4 source](https://github.com/theislab/scvelo/tree/v0.3.4)
  when a tutorial disagrees with the installed API.

## Input contract

1. Obtain spliced and unspliced counts from a velocity-aware quantifier. Keep
   quantifier/version, reference annotation, counting mode, sample IDs and cell
   barcode mapping. Upstream quantification is outside the bundled script.
2. Supply **cells by genes** matrices in `adata.layers['spliced']` and
   `adata.layers['unspliced']`, with identical cell/gene ordering and unique IDs.
   Counts must be finite and nonnegative; fractional count estimates are allowed.
   Never use logged, scaled, residualized, or batch-corrected values as counts.
   Numerical inspection alone cannot establish that data are raw.
3. Inspect per-library/cluster coverage, doublets, ambient RNA, zero-count cells,
   and annotation compatibility before fitting. Preserve the original full-gene
   count file. Retained-gene backups do not preserve filtered-out genes.
4. Resolve barcode prefixes and gene identifiers explicitly when combining
   files. Do not silently strip library IDs, intersect away most cells, or make
   duplicated biological IDs unique without understanding why they repeat.

Read H5AD through AnnData. scVelo 0.3.4 has no `scv.read` or `scv.DataFrame`:

```python
import anndata as ad
adata = ad.read_h5ad("velocity_counts.h5ad")
```

For legacy loom input use `ad.io.read_loom('counts.loom', X_name='spliced',
sparse=True)`. AnnData 0.13 deprecates loom; convert to H5AD for further work.
Its `layers[None]` aliases `X`: do not delete it or iterate all layers as if every
key were a string. The helper accesses only named velocity layers. Native loom
reading and exact, reordered metadata alignment are covered by the tests;
AnnData 0.13 `write_loom` is not used.

## Run the maintained workflow

The [bundled script](#resource-d1a23a9c9071266f) accepts local files and
never downloads a demonstration dataset on startup:

```bash
MPLBACKEND=Agg .venv-velocity/bin/python scripts/rna_velocity_workflow.py \
  velocity_counts.h5ad --mode dynamical --groupby clusters \
  --n-top-genes 2000 --n-neighbors 30 --n-jobs 1 --output-dir velocity_results

# Import a loom and align its raw counts to an existing annotation file:
MPLBACKEND=Agg .venv-velocity/bin/python scripts/rna_velocity_workflow.py \
  counts.loom --processed-h5ad annotated.h5ad --groupby clusters \
  --mode deterministic --output-dir velocity_check
```

Run these from the skill directory. Input filenames and biological annotations
are illustrative; the same CLI and functions are tested on small generated
kinetic fixtures. Omit `--groupby` when annotations are unavailable. Use
`--no-plots` for analysis without computing UMAP.

The helper performs these steps:

1. Validate layers, IDs, model compatibility and grouping; refuse previously
   generated moments/velocity so preprocessing cannot silently run twice.
2. Back up retained raw layers as `spliced_counts` and `unspliced_counts` and
   rebuild `X` from raw spliced counts. Filter genes and normalize `X` and the
   two count layers on a linear scale.
3. Apply `sc.pp.log1p` **only to X**, select highly variable genes with Scanpy,
   and rebuild PCA and neighbors after subsetting. Reusing stale PCA/neighbors
   from an unrelated feature set can silently change the velocity model.
4. Compute `Ms` and `Mu` with `scv.pp.moments(adata, n_neighbors=None)` from the
   explicit Scanpy graph. Moments are dense: budget memory for multiple
   cells-by-genes arrays, not only the sparse input.
5. For dynamical mode, call `recover_dynamics(var_names='all')` on the selected
   genes before `velocity(mode='dynamical')`; otherwise fit the selected model.
   Require usable genes and a nonempty velocity graph.
6. Compute velocity coherence and velocity pseudotime; add latent time only for
   dynamical fits. Rank velocity-associated genes only with at least two groups
   and at least two cells per group. Record/warn about nonfinite or constant
   time/coherence outputs in `uns['velocity_workflow']['diagnostics']`; a
   constant pseudotime does not support a trajectory ordering. Ranking is exploratory.
7. For plots, recompute UMAP from the rebuilt graph, project velocities, save
   PNGs directly to the requested directory, then save H5AD with package versions
   and selected parameters. Existing labels remain annotations, not validated
   cell identities.

The Python function mutates its argument in place; pass `adata.copy()` to keep
the original object. The CLI writes to `output_dir/adata_velocity.h5ad`.
Version 2 changes the former helper's behavior deliberately: raw layer geometry
is rebuilt, missing requested labels are errors, and plots/parallelism can be
controlled explicitly. Runtime depends on cells, genes and fit difficulty;
there is no universal 10–30 minute expectation.

## Inspect the evidence before interpretation

After a dynamical run (dataset-specific gene selection is illustrative):

```python
import pandas as pd
import scvelo as scv

# Candidate kinetic genes, not experimentally established drivers.
candidates = adata.var['fit_likelihood'].dropna().nlargest(6).index.tolist()
scv.pl.velocity(adata, var_names=candidates, basis='umap', show=False)

# This ranks group-associated velocities, not causal influence or condition DE.
scv.tl.rank_velocity_genes(adata, groupby='clusters', min_corr=0.3)
ranked = pd.DataFrame(adata.uns['rank_velocity_genes']['names'])

scv.tl.velocity_confidence(adata)
scv.pl.scatter(adata, color=['velocity_length', 'velocity_confidence'], show=False)
```

Inspect spliced-versus-unspliced phase portraits, coverage across induction and
repression, fitted parameters, failed/NaN fits, and branch-specific kinetics.
Check sensitivity to gene set, neighbors, subsampling and model assumptions.
Use time-course labels, perturbations, lineage tracing or labeling experiments
as independent directional evidence where available. A plausible UMAP alone
cannot validate a fit, and tuning until arrows match a desired story is not a
validation strategy.

There is no general minimum of 2,000 cells, universal unspliced fraction, or
rule that root cells must have the highest unspliced/spliced ratio. Coverage of
relevant kinetic states and measurement quality matter. Negative velocity can
represent repression or model misspecification; it is not by itself evidence
that layers were swapped.

## Output interpretation

| Field | Interpretation |
| --- | --- |
| `layers['velocity']` | Model-estimated derivative in processed gene-expression space |
| `var['velocity_genes']` | Genes selected for the velocity graph; distinct from all HVGs |
| `layers['Ms']`, `layers['Mu']` | Neighbor-averaged linear-scale spliced/unspliced expression |
| `layers['fit_t']` | Gene-specific fitted time coordinates, dynamical model only |
| `var['fit_alpha/beta/gamma']` | Fitted rates on the model's inferred scale; not calibrated physical rates |
| `var['fit_likelihood']` | Relative model-fit diagnostic; not a posterior probability of biological truth |
| `uns['velocity_graph']` | Sparse positive cosine correlations for candidate transitions; not row-stochastic |
| `obsm['velocity_umap']` | Projected vectors, only after embedding computation/plotting |
| `obs['velocity_pseudotime']` | Graph-based relative ordering |
| `obs['latent_time']` | Coupled dynamical ordering; normally scaled 0–1, not elapsed hours |
| `obs['velocity_length']` | Processed-space vector magnitude; not physical cell speed |
| `obs['velocity_confidence']` | Neighbor velocity coherence, not calibrated uncertainty |

For fate probabilities use an explicitly normalized transition kernel and a
validated terminal-state definition; see the optional CellRank example in the
reference. PAGA requires optional igraph and compatible Scanpy internals; it is
not part of the tested core workflow or a substitute for fate inference.

## Troubleshooting

| Problem | Action |
| --- | --- |
| Missing or mismatched layers | Revisit quantification and explicit ID alignment; X cannot substitute for unspliced counts |
| Very few velocity genes | Inspect depth, state coverage and phase portraits before altering thresholds |
| Smooth but implausible arrows | Check model assumptions, batch geometry and individual genes; compare independent evidence |
| Nonfinite fit or empty graph | Stop interpretation and investigate degenerate features/coverage |
| Excessive memory or fitting time | Use a justified gene set and `n_jobs=1`; account for dense moments and fit arrays |
| Stochastic failure on NumPy 2 | Use a separately validated compatible legacy stack or explicitly reconsider the model |
| pandas `unique` error in fit/plot | Use the tested pandas 2.3.3 pin |

## Sources and verification scope

Reviewed 2026-10-01 against the [released source](https://github.com/theislab/scvelo/tree/v0.3.4),
[API](https://scvelo.readthedocs.io/en/latest/api.html),
[kinetic-model caveats](https://scvelo.readthedocs.io/en/latest/perspectives/Perspectives.html),
and [AnnData loom reader](https://anndata.readthedocs.io/en/stable/generated/anndata.io.read_loom.html).
The main paper is [Bergen et al., 2020](https://doi.org/10.1038/s41587-020-0591-3).
Synthetic execution tests verify software contracts and file/figure production;
they do not establish biological accuracy, identifiability or dataset-specific
parameter recovery. Optional CellRank/PAGA analyses remain source-reviewed,
illustrative extensions. No authenticated remote service is used.

## Runtime notes

### Environment and dependencies

Requires Python 3.13 for the tested stack with scvelo 0.3.4, scanpy 1.12.4, anndata 0.13.4, numpy 2.5.3 and pandas 2.3.3. Loom import requires loompy. Local H5AD analysis needs no network or credentials. The default stochastic solver is incompatible with NumPy 2.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/velocity_models.md`](#resource-c11e5b92c55ea3c2)
- [`scripts/rna_velocity_workflow.py`](#resource-d1a23a9c9071266f)

<a id="resource-c11e5b92c55ea3c2"></a>

### `references/velocity_models.md`

<!-- embedded-resource: {"path":"references/velocity_models.md","encoding":"utf-8","bytes":9438,"sha256":"1a519d24393f83941ce6d22162f27c938091abf637a455c8d396c08f0e15fc90"} -->
````markdown
# Velocity models and interpretation

Reviewed 2026-10-01 for scVelo 0.3.4. API examples below assume the
preprocessed `adata` from the main workflow, including `Ms`, `Mu`, a neighbors
graph and, for dynamical operations, fitted dynamics. The core runtime stack
and its stochastic/pandas limitations are specified in `SKILL.md`.

## Kinetic framework

For unspliced abundance `u` and spliced abundance `s`:

```text
du/dt = alpha(t) - beta*u
ds/dt = beta*u - gamma*s
velocity = ds/dt
```

A positive velocity means increasing spliced abundance **under the fitted
model**, not guaranteed induction of an entire cell program. Rates, relative
scaling of the two modalities and inferred time can trade off. Snapshot data
alone do not identify an absolute biological clock.

| Model | Assumption and appropriate diagnostic |
| --- | --- |
| `deterministic` (`steady_state` alias) | Fits a steady-state spliced/unspliced relationship from expression extremes; requires informative steady-state coverage |
| `stochastic` | Adds second-order moments to the steady-state treatment; depends on neighborhood estimates and the same biological assumptions |
| `dynamical` | Fits induction/repression kinetics and cell-specific times, relaxing observed steady-state requirements but retaining the specified kinetic model |

The dynamical model usually costs more. None of these names guarantees accuracy
or publication readiness. Incomplete cycles, changing rates across branches,
transcriptional bursts, mature populations without true transitions and
measurement biases can make seemingly coherent estimates wrong.

```python
# Tested on the current core stack:
scv.tl.velocity(adata, mode='deterministic')

# Dynamical fitting must precede dynamical velocity:
scv.tl.recover_dynamics(adata, var_names='all', n_jobs=1, show_progress_bar=False)
scv.tl.velocity(adata, mode='dynamical')
```

These are alternative analyses on separately prepared objects. Default
`recover_dynamics(var_names='velocity_genes')` can select genes using an initial
steady-state estimate; explicit `var_names='all'` fits all genes in the already
filtered analysis object. It does not restore excluded genes.

The default stochastic GLS path is **not supported by the tested NumPy 2 stack**.
Do not enable offsets or substitute another estimator solely to bypass an API
failure: those choices change model assumptions. A legacy NumPy<2 environment
also needs an older compatible Scanpy/SciPy/Python combination, which was not
executed in this review.

## Graphs and projections

```python
scv.tl.velocity_graph(adata, n_jobs=1, show_progress_bar=False)
T = scv.utils.get_transition_matrix(adata)
```

`uns['velocity_graph']` stores positive cosine correlations between expression
changes and velocity; `velocity_graph_neg` stores the negative part. They are
not normalized probabilities. The transition utility applies a kernel and
normalization; check finite/nonnegative entries, each row sum, isolated cells,
and self-transition choices before using `T` for a Markov calculation. Changing
the kernel, connectivity blend or terminal states changes inferred fates.

For `velocity_graph`, `approx=True` performs cosine calculations in a reduced
PCA representation (first 30 PCs); it does **not** select an approximate nearest
neighbor backend. `sqrt_transform=None` is model-dependent in the released
implementation. Set it explicitly only with a scientific reason.

UMAP streams are interpolated projections of high-dimensional estimates, with
additional grid smoothing. Arrows can bridge populations that are not real
transitions. Check gene-space phase portraits and sensitivity to embedding,
neighbors and selected genes before interpreting projected topology.

## Relative time and fit diagnostics

`layers['fit_t']` contains gene-specific fitted coordinates; it does not impose
universal landmarks such as peak induction at 0.5. `tl.latent_time` filters genes
by likelihood, aligns/root-adjusts gene times, builds a shared time and smooths
it using neighborhood information. It can incorporate velocity-pseudotime
information. It is not simply a likelihood-weighted mean.

```python
scv.tl.latent_time(adata)  # requires fitted dynamics and a velocity graph
scv.pl.scatter(adata, color='latent_time', basis='umap', show=False)
```

The default output is scaled to 0–1. `t_max` rescales that ordering; supplying a
number does not measure hours. `root_key` and `end_key` encode root/end priors;
record external evidence for those priors and assess direction sensitivity.
There is no `t_max_rank` argument in the current latent-time API.

- `fit_likelihood` is a fit score, not causal evidence or a calibrated probability
  that a gene is biologically correct. Threshold 0.1 is an implementation default
  in some downstream methods, not a universal scientific cutoff.
- `fit_r2` reflects the steady-state regression used during fitting/selection;
  it is not a complete validation of the nonlinear kinetic model.
- `velocity_length` is processed-space vector magnitude, dependent on feature
  scaling and gene selection. It is not comparable physical cell speed.
- scVelo 0.3.4 clips negative neighbor correlations to zero for
  `velocity_confidence`; ordinary finite scores lie around 0–1. Zero-vector
  degeneracy can produce NaNs. Report nonfinite cells, rather than describing
  a coherence cutoff as a probability of correctness.
- `rank_velocity_genes` compares group-associated velocities. It does not show
  perturbational causality or replace biological-replicate-aware condition DE.

Diagnostic plotting uses existing functions:

```python
scv.pl.proportions(adata, groupby='clusters', show=False)
scv.tl.velocity_confidence(adata)
scv.pl.scatter(adata, color='velocity_confidence', show=False)
```

There is no `scv.pl.velocity_confidence` function in 0.3.4. Use pandas
`DataFrame` for the structured gene-ranking table, not removed
`scv.DataFrame` aliases.

## Preprocessing with Scanpy

In 0.3.4, `filter_and_normalize` filters genes and normalizes per cell; its stale
docstring still mentions log transformation. It no longer performs logging/HVG
selection. Apply `sc.pp.log1p` to X and `sc.pp.highly_variable_genes` explicitly.
Spliced/unspliced layers remain linear. A preprocessed Scanpy X is not evidence
that those layers have been normalized correctly.

Rebuild PCA and neighbors after selecting the velocity feature set. Reusing
an integration-derived graph is a separate analysis choice: batch correction
changes local state geometry and can invent links or remove temporal signal.
This helper deliberately uses uncorrected log-spliced PCA. Any separately
chosen integration must follow an independently validated integration workflow.

`pp.moments` writes dense first moments (`Ms`, `Mu`). The stochastic estimator
computes second-order moments when needed; do not describe the two stored
first-moment arrays as means and variances.

## Optional CellRank 2.3.3 handoff (illustrative; not executed here)

Install and validate CellRank in a compatible isolated environment before use.
This extension is not a core dependency of the scVelo helper. The current
[GPCCA API](https://cellrank.readthedocs.io/en/stable/api/_autosummary/estimators/cellrank.estimators.GPCCA.html)
requires terminal-state assignment before fate probabilities.

```python
import cellrank as cr
from cellrank.kernels import VelocityKernel, ConnectivityKernel

vk = VelocityKernel(adata).compute_transition_matrix()
ck = ConnectivityKernel(adata).compute_transition_matrix()
combined = 0.8 * vk + 0.2 * ck  # illustrative weight; perform sensitivity analysis
estimator = cr.estimators.GPCCA(combined)
estimator.compute_macrostates(n_states=4, cluster_key='clusters')
estimator.plot_macrostates(which='all')

# Propose terminal states, then inspect and validate them biologically.
estimator.predict_terminal_states()
estimator.plot_macrostates(which='terminal')
# Only proceed after checking terminal states and connectivity:
estimator.compute_fate_probabilities()
estimator.plot_fate_probabilities()
```

Four macrostates and the 0.8 velocity weight are examples, not defaults or
recommendations. Explicitly set validated states with `set_terminal_states`
when prior evidence supports them. Probabilities remain conditional on the
kernel, graph, observed cells and selected terminal states.

PAGA is a separate coarse cluster-connectivity summary. `scv.tl.paga` and
`scv.pl.paga` remain documented, but need optional igraph and rely on Scanpy's
private PAGA implementation. They were source-reviewed, not executed in this
core test environment. A PAGA edge does not establish a cell fate probability.

## Primary references

- [scVelo 0.3.4 preprocessing source](https://github.com/theislab/scvelo/blob/v0.3.4/scvelo/preprocessing/utils.py)
- [Velocity graph API](https://scvelo.readthedocs.io/en/latest/scvelo.tl.velocity_graph.html)
- [Dynamical recovery API](https://scvelo.readthedocs.io/en/latest/scvelo.tl.recover_dynamics.html)
- [Latent time source](https://github.com/theislab/scvelo/blob/v0.3.4/scvelo/tools/_em_model_core.py)
- [Velocity confidence source](https://github.com/theislab/scvelo/blob/v0.3.4/scvelo/tools/velocity_confidence.py)
- [Velocity gene ranking API](https://scvelo.readthedocs.io/en/latest/scvelo.tl.rank_velocity_genes.html)
- [RNA velocity challenges and perspectives](https://scvelo.readthedocs.io/en/latest/perspectives/Perspectives.html)

````

<a id="resource-d1a23a9c9071266f"></a>

### `scripts/rna_velocity_workflow.py`

<!-- embedded-resource: {"path":"scripts/rna_velocity_workflow.py","encoding":"utf-8","bytes":13207,"sha256":"8b091713730e4132086e748ba9334f6c356ac59e799057c497a5c7762bb9fa11"} -->
````python
"""RNA velocity from raw, aligned spliced/unspliced layers (scVelo 0.3.4).

The workflow mutates AnnData in place; pass a copy to retain all input genes.
Run --help for a local-file CLI. No datasets are downloaded automatically.
"""
from __future__ import annotations

import argparse
from importlib.metadata import version
from pathlib import Path

import anndata as ad
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scanpy as sc
import scvelo as scv
from packaging.version import Version
from scipy import sparse


def validate_layers(adata):
    """Reject missing, nonfinite, negative, empty or ambiguously indexed counts."""
    if not adata.obs_names.is_unique or not adata.var_names.is_unique:
        raise ValueError("Cell and gene identifiers must be unique before alignment.")
    if adata.n_obs < 5 or adata.n_vars < 3:
        raise ValueError("This workflow needs at least 5 cells and 3 genes to run.")
    for name in ("spliced", "unspliced"):
        if name not in adata.layers:
            raise ValueError(f"Missing '{name}' layer; supply raw quantifier counts.")
        matrix = adata.layers[name]
        values = matrix.data if sparse.issparse(matrix) else np.asarray(matrix)
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError(f"'{name}' must contain finite nonnegative counts.")
        if not np.any(values > 0):
            raise ValueError(f"'{name}' contains no positive counts.")
    if np.any(np.asarray(adata.layers["spliced"].sum(axis=1)).ravel() == 0):
        raise ValueError("Remove cells with zero spliced library size before analysis.")


def _check_versions(mode, make_plots):
    """Reject confirmed upstream failures, without silently changing estimators."""
    if Version(scv.__version__) == Version("0.3.4"):
        if mode == "stochastic" and Version(np.__version__) >= Version("2"):
            raise RuntimeError(
                "scVelo 0.3.4 default stochastic GLS fails with NumPy >=2. "
                "Use a separately validated legacy NumPy<2/Scanpy<1.12 environment, "
                "or explicitly choose a different scientific model."
            )
        if (mode == "dynamical" or make_plots) and Version(pd.__version__) >= Version("3"):
            raise RuntimeError("scVelo 0.3.4 dynamical fitting/plots require pandas<3.")


def _save_plot(function, adata, destination, **kwargs):
    """Own figure paths directly; scVelo's figdir/save prefix is not a path API."""
    before = set(plt.get_fignums())
    try:
        function(adata, show=False, save=False, **kwargs)
        figure = plt.gcf()
        figure.savefig(destination, dpi=150, bbox_inches="tight")
    finally:
        for number in set(plt.get_fignums()) - before:
            plt.close(number)


def run_velocity_analysis(
    adata,
    groupby="leiden",
    n_top_genes=2000,
    n_neighbors=30,
    mode="dynamical",
    n_jobs=1,
    output_dir="velocity_results",
    *,
    min_shared_counts=20,
    n_pcs=30,
    random_state=0,
    make_plots=True,
    recover_max_iter=10,
):
    """Analyze raw velocity layers in place, rebuilding X, PCA and neighbors.

    Existing X (including integrated/scaled values) is replaced from spliced
    counts; existing UMAP is recomputed for plotted runs. Cluster annotations
    are preserved, but their biological validity is the caller's responsibility.
    Input layers must be raw counts (fractional count estimates are permitted),
    never logged/scaled/normalized. Numeric inspection cannot establish this
    provenance. Save the original full-gene input before running.
    """
    if mode not in {"deterministic", "stochastic", "dynamical"}:
        raise ValueError("mode must be deterministic, stochastic or dynamical")
    validate_layers(adata)
    if "velocity_workflow" in adata.uns or any(k in adata.layers for k in ("Ms", "Mu", "velocity")):
        raise ValueError("Use fresh raw layers; existing velocity preprocessing must not be repeated.")
    for name, value, minimum in (("n_top_genes", n_top_genes, 3), ("n_neighbors", n_neighbors, 2),
                                 ("n_pcs", n_pcs, 1), ("n_jobs", n_jobs, 1),
                                 ("recover_max_iter", recover_max_iter, 1)):
        if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
            raise ValueError(f"{name} must be an integer >= {minimum}")
    if not np.isfinite(min_shared_counts) or min_shared_counts < 0:
        raise ValueError("min_shared_counts must be finite and nonnegative")
    _check_versions(mode, make_plots)
    if groupby is not None and groupby not in adata.obs:
        raise ValueError(f"Grouping column {groupby!r} is missing; use groupby=None to omit ranking.")
    if groupby is not None and adata.obs[groupby].isna().any():
        raise ValueError("Grouping labels must not be missing.")

    # Rebuild expression geometry from explicit count provenance. Store raw
    # layers before normalization; filtered-out genes remain in the input file.
    adata.X = adata.layers["spliced"].astype(np.float32).copy()
    for key in ("spliced", "unspliced"):
        adata.layers[f"{key}_counts"] = adata.layers[key].copy()
        adata.layers[key] = adata.layers[key].astype(np.float32).copy()
    for key in ("log1p", "neighbors", "pca"):
        adata.uns.pop(key, None)
    for key in ("initial_size", "initial_size_spliced", "initial_size_unspliced"):
        if key in adata.obs:
            del adata.obs[key]
    print("[1/5] Filter counts, normalize layers, select genes and rebuild neighbors")
    scv.pp.filter_and_normalize(adata, min_shared_counts=min_shared_counts,
                                layers_normalize=["spliced", "unspliced"])
    if adata.n_vars < 3:
        raise ValueError("Fewer than 3 genes survived count filtering; inspect coverage and thresholds.")
    sc.pp.log1p(adata)  # only X; spliced/unspliced stay on linear scale
    sc.pp.highly_variable_genes(adata, n_top_genes=min(n_top_genes, adata.n_vars), subset=True)
    if adata.n_vars < 3:
        raise ValueError("Fewer than 3 variable genes remain; inspect the expression distribution.")
    actual_pcs = min(n_pcs, adata.n_obs - 1, adata.n_vars - 1)
    actual_neighbors = min(n_neighbors, adata.n_obs - 1)
    sc.pp.pca(adata, n_comps=actual_pcs, random_state=random_state)
    sc.pp.neighbors(adata, n_neighbors=actual_neighbors, n_pcs=actual_pcs,
                    use_rep="X_pca", random_state=random_state)
    scv.pp.moments(adata, n_neighbors=None)  # consume the explicit Scanpy graph

    print(f"[2/5] Fit {mode} model")
    if mode == "dynamical":
        scv.tl.recover_dynamics(adata, var_names="all", n_jobs=n_jobs,
                                max_iter=recover_max_iter, show_progress_bar=False)
        if not np.isfinite(adata.var["fit_likelihood"]).any():
            raise ValueError("No finite dynamical fits; inspect phase portraits and input coverage.")
    scv.tl.velocity(adata, mode=mode)
    selected = adata.var["velocity_genes"].to_numpy(dtype=bool)
    if selected.sum() < 2 or not np.isfinite(adata.layers["velocity"][:, selected]).all():
        raise ValueError("Fewer than 2 usable velocity genes, or nonfinite fitted velocities.")
    scv.tl.velocity_graph(adata, n_jobs=n_jobs, show_progress_bar=False)
    if not adata.uns["velocity_graph"].nnz:
        raise ValueError("Velocity graph is empty; inspect fitted genes and neighborhood geometry.")

    print("[3/5] Compute coherence and relative time")
    scv.tl.velocity_confidence(adata)
    scv.tl.velocity_pseudotime(adata)
    if mode == "dynamical":
        scv.tl.latent_time(adata)
    diagnostics = {}
    for key in ("velocity_confidence", "velocity_pseudotime", "latent_time"):
        if key not in adata.obs:
            continue
        values = adata.obs[key].to_numpy()
        finite = values[np.isfinite(values)]
        diagnostics[f"{key}_nonfinite"] = int(len(values) - len(finite))
        diagnostics[f"{key}_constant"] = bool(len(finite) == 0 or np.ptp(finite) == 0)
        if len(finite) != len(values) or diagnostics[f"{key}_constant"]:
            print(f"[WARN] {key} is nonfinite or constant; it does not support an ordering/confidence claim.")
    if groupby is not None:
        adata.obs[groupby] = adata.obs[groupby].astype("category")
        sizes = adata.obs[groupby].value_counts()
        if len(sizes) >= 2 and (sizes >= 2).all():
            scv.tl.rank_velocity_genes(adata, groupby=groupby, min_corr=0.3)

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    print("[4/5] Render figures" if make_plots else "[4/5] Figures disabled")
    if make_plots:
        sc.tl.umap(adata, random_state=random_state)
        _save_plot(scv.pl.velocity_embedding_stream, adata, destination / "velocity_stream.png",
                   basis="umap", color=groupby, title="RNA velocity (projected)")
        _save_plot(scv.pl.velocity_embedding, adata, destination / "velocity_arrows.png",
                   basis="umap", color=groupby, arrow_length=3, arrow_size=2)
        _save_plot(scv.pl.scatter, adata, destination / "pseudotime.png", basis="umap",
                   color="velocity_pseudotime", cmap="gnuplot")
        _save_plot(scv.pl.scatter, adata, destination / "velocity_quality.png", basis="umap",
                   color=["velocity_length", "velocity_confidence"], cmap="coolwarm", perc=[5, 95])
        if mode == "dynamical":
            _save_plot(scv.pl.scatter, adata, destination / "latent_time.png", basis="umap",
                       color="latent_time", cmap="gnuplot")
            genes = adata.var["fit_likelihood"].dropna().nlargest(min(50, adata.n_vars)).index
            _save_plot(scv.pl.heatmap, adata, destination / "dynamical_gene_heatmap.png",
                       var_names=genes, sortby="latent_time", col_color=groupby,
                       n_convolve=min(30, adata.n_obs))

    adata.uns["velocity_workflow"] = {
        "mode": mode, "n_neighbors": actual_neighbors, "n_pcs": actual_pcs,
        "random_state": random_state, "input_layers": "raw spliced and unspliced counts",
        "diagnostics": diagnostics,
        "packages": {name: version(name) for name in ("scvelo", "scanpy", "anndata", "numpy", "pandas")},
    }
    print("[5/5] Save annotated data")
    adata.write_h5ad(destination / "adata_velocity.h5ad")
    print(f"[OK] Cells: {adata.n_obs}; selected genes: {adata.n_vars}; velocity genes: {selected.sum()}")
    print("Velocity coherence is a descriptive score, not calibrated certainty.")
    return adata


def load_from_loom(loom_path, processed_h5ad=None):
    """Read local loom counts and optionally align to processed metadata exactly.

    No barcode rewriting or silent intersections. Resolve library prefixes and
    gene IDs explicitly before combining mismatched files. Extra loom cells and
    genes are permitted, but every processed cell/gene must have a match.
    """
    counts = ad.io.read_loom(loom_path, X_name="spliced", sparse=True)
    validate_layers(counts)
    if processed_h5ad is None:
        return counts
    processed = ad.read_h5ad(processed_h5ad)
    if not processed.obs_names.is_unique or not processed.var_names.is_unique:
        raise ValueError("Processed cell and gene identifiers must be unique.")
    if not processed.obs_names.isin(counts.obs_names).all() or not processed.var_names.isin(counts.var_names).all():
        raise ValueError("Processed IDs do not all match loom IDs; align barcodes and gene identifiers explicitly.")
    aligned = counts[processed.obs_names, processed.var_names]
    for key in ("spliced", "unspliced"):
        processed.layers[key] = aligned.layers[key].copy()
    validate_layers(processed)
    return processed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Local .h5ad or .loom with raw spliced/unspliced layers")
    parser.add_argument("--processed-h5ad", help="Metadata/embedding file to align with loom counts")
    parser.add_argument("--groupby", default=None, help="Optional annotation column for coloring/ranking")
    parser.add_argument("--mode", choices=("deterministic", "stochastic", "dynamical"), default="dynamical")
    parser.add_argument("--n-top-genes", type=int, default=2000)
    parser.add_argument("--n-neighbors", type=int, default=30)
    parser.add_argument("--n-jobs", type=int, default=1)
    parser.add_argument("--output-dir", default="velocity_results")
    parser.add_argument("--no-plots", action="store_true")
    args = parser.parse_args()
    if Path(args.input).suffix.lower() == ".loom":
        data = load_from_loom(args.input, args.processed_h5ad)
    else:
        if args.processed_h5ad:
            parser.error("--processed-h5ad is only used with .loom input")
        data = ad.read_h5ad(args.input)
    run_velocity_analysis(data, groupby=args.groupby, n_top_genes=args.n_top_genes,
                          n_neighbors=args.n_neighbors, mode=args.mode, n_jobs=args.n_jobs,
                          output_dir=args.output_dir, make_plots=not args.no_plots)


if __name__ == "__main__":
    main()

````
