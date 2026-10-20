---
name: bioinformatics-scvi-tools
description: "Fits probabilistic models for single-cell omics, including scVI batch integration, scANVI annotation, totalVI CITE-seq, MultiVI RNA/ATAC integration, and posterior differential expression. Use for generative modeling, reference mapping, multimodal analysis, or model-based uncertainty; use scanpy for standard preprocessing and exploratory analysis."
relations: "bioinformatics-anndata, bioinformatics-cellxgene-census, bioinformatics-scanpy, bioinformatics-scvelo"
metadata:
  category: "bioinformatics"
  display-name: "scvi-tools"
  source-file: "bioinformatics/bioinformatics-scvi-tools.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Fits probabilistic models for single-cell omics, including scVI batch integration, scANVI annotation, totalVI CITE-seq, MultiVI RNA/ATAC integration, and posterior differential expression."
---

# scvi-tools

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-scvi-tools --output /tmp/bioinformatics-scvi-tools-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Targets **scvi-tools 1.5.1**, released September 10, 2026. APIs below were checked
against the tagged source and official documentation. The examples are illustrative:
the repository tests exercise short CPU synthetic fits for SCVI, SCANVI, TOTALVI,
MULTIVI, METHYLVI, PEAKVI and POISSONVI, plus count-preserving preprocessing,
DE output contracts, save/load and minification. The tested stack is Python 3.13,
Scanpy 1.12.4, AnnData 0.13.4, MuData 0.4.1, PyTorch 2.14.1 and Lightning 2.6.6.
Long training, hardware-specific paths and other specialized workflows remain
illustrative; these checks do not establish convergence or biological validity.

## Choose the model and its input contract

| Task | Class | Required input |
| --- | --- | --- |
| RNA integration | `scvi.model.SCVI` | Unnormalized RNA counts |
| RNA annotation | `scvi.model.SCANVI` | Counts and partial labels |
| CITE-seq | `scvi.model.TOTALVI` | RNA and protein counts, aligned cells |
| RNA + ATAC integration | `scvi.model.MULTIVI` | Registered MuData with aligned modality representation |
| ATAC accessibility | `scvi.model.PEAKVI` | Cells by peaks, binary/count accessibility |
| Quantitative ATAC | `scvi.external.POISSONVI` | Region-level fragment counts |
| Methylation | `scvi.external.METHYLVI`, `METHYLANVI` | MuData with methylated and total coverage counts |
| Cytometry | `scvi.external.CYTOVI` | Transformed protein intensities |
| Large cross-system effects | `scvi.external.SysVI` | Normalized, log-transformed expression |
| RNA velocity | `scvi.external.VELOVI` | Preprocessed spliced/unspliced abundances |

The count rule is model-specific: do not feed raw RNA counts to SysVI or replace
methylation coverage with ratios. Likewise, never reconstruct counts by exponentiating
log-normalized data. Preserve measured counts and preprocessing provenance.

Read the corresponding references before using a specialized model:

- [RNA models](#resource-ce118b2d64465657): SCVI, SCANVI, AUTOZI, VELOVI,
  ContrastiveVI, CellAssign, SOLO, LinearSCVI, AmortizedLDA.
- [ATAC models](#resource-f9303cdbfc4e245e): PEAKVI, POISSONVI, SCBASSET.
- [Multimodal models](#resource-78ddacdbd08942b1): TOTALVI, TOTALANVI,
  MULTIVI, MRVI, DIAGVI.
- [Spatial models](#resource-6cd907b9f73cd055): CondSCVI/DestVI, Stereoscope,
  Tangram, GIMVI, SCVIVA, RESOLVI.
- [Specialized models](#resource-46c966b345fcb0da): methylation,
  cytometry, SysVI, Decipher.

**Release boundaries:** JAX support, including `JaxSCVI`, was removed in 1.5.
`scvi.model.mlxSCVI` remains a separate optional Apple-silicon implementation;
PyTorch MPS and MLX are different backends. Spatial models and DIAGVI remain
importable in 1.5.1, but upstream directs their ongoing maintenance to
[scVIVA-tools](https://scviva-tools.readthedocs.io/en/latest/). Use the pinned
compatibility examples here only for existing scvi-tools workflows.

## Workflow

1. Confirm modality, raw-data provenance, unique cell/feature IDs, feature order,
   batch/sample metadata, and the intended biological comparison.
2. Perform QC and feature selection before model registration. Use count-aware
   HVG selection for count layers, and preserve a full-gene count object for later
   analyses outside the selected feature set.
3. Register the exact data object with that model's `setup_anndata` or
   `setup_mudata`; create and train the model. Setup is registration, not normalization.
4. Inspect validation history, held-out fit, seed stability, batch mixing **and**
   retention of known biology. A well-mixed UMAP alone does not validate integration.
5. Extract representations or model-specific normalized outputs; save the model,
   data, selected feature order, software versions, seed and training parameters.

### Illustrative RNA workflow

Assumes `rna_counts.h5ad` contains measured, unnormalized counts in `.X`, with
nonmissing `obs['batch']`. Choose QC thresholds for the experiment before this block.

```python
import numpy as np
import scanpy as sc
import scvi
from scipy import sparse

scvi.settings.seed = 0
adata = sc.read_h5ad("rna_counts.h5ad")
assert adata.obs_names.is_unique and adata.var_names.is_unique
assert adata.obs["batch"].notna().all()
x = adata.X
values = x.data if sparse.issparse(x) else np.asarray(x)
assert np.isfinite(values).all() and (values >= 0).all()
assert np.allclose(values, np.rint(values))
assert (np.asarray(x.sum(axis=1)).ravel() > 0).all()
adata.layers["counts"] = x.copy()
sc.pp.filter_genes(adata, min_cells=3)
sc.pp.highly_variable_genes(
    adata, layer="counts", flavor="seurat_v3", batch_key="batch",
    n_top_genes=min(2000, adata.n_vars), subset=True,
)
adata = adata.copy()
assert (np.asarray(adata.layers["counts"].sum(axis=1)).ravel() > 0).all()
scvi.model.SCVI.setup_anndata(adata, layer="counts", batch_key="batch")
model = scvi.model.SCVI(adata, n_latent=20, gene_likelihood="nb")
model.train(max_epochs=400, early_stopping=True)
adata.obsm["X_scVI"] = model.get_latent_representation()
sc.pp.neighbors(adata, use_rep="X_scVI")
sc.tl.umap(adata)
sc.tl.leiden(adata, flavor="igraph", n_iterations=2, directed=False)
model.save("scvi_model", save_anndata=True)
```

`seurat_v3` needs scikit-misc (included through scvi-tools' Scanpy dependency);
Leiden with `flavor='igraph'` needs igraph. Tiny or degenerate datasets can fail the
HVG local regression; reduce the feature-selection ambition, inspect data quality,
and do not conceal the failure by changing the count layer.

Count validity does not prove count provenance. If filtering removes all expression
from a cell, remove that cell or revise feature selection before setup. Do not add
condition, tissue, or donor as nuisance covariates automatically: they may encode
the biological signal being investigated, and confounding cannot be repaired by
registration alone.

Registration is tied to feature order, layers and category encodings. Finish
filtering before setup. If the training object changes, register it again and
initialize a new model; use the dedicated query-mapping methods for a trained
reference rather than changing its registry in place.

### Outputs and differential expression

```python
# SCVI normalized expression: a potentially dense cells-by-genes matrix.
normalized = model.get_normalized_expression(
    gene_list=adata.var_names[:20].tolist(), library_size=1e4,
    n_samples=25, return_mean=True,
)
# This comparison is conditional on the fitted model and selected genes.
de = model.differential_expression(
    groupby="cell_type", group1="TypeA", group2="TypeB",
    mode="change", delta=0.5, fdr_target=0.05,
    batch_correction=False, n_samples_overall=5000,
)
```

`cell_type` must exist before the second call. DE scores are posterior model
quantities, not p-values. Cell-level DE is not biological-replicate pseudobulk DE;
see [differential expression](#resource-1320b43c4cfa3a1b).

For persistence, reference mapping, minification, learning rates, metric direction,
custom loaders and hardware, use [workflows](#resource-87638ec0985efc91). The
[theory reference](#resource-5f450428ff66a2dc) explains the assumptions
needed to interpret uncertainty, zero inflation and counterfactual decoding.

## Installation and verification

Use a dedicated environment, separate from packages with incompatible constraints:

```bash
uv venv --python 3.13 .venv-scvi
uv pip install --python .venv-scvi/bin/python "scvi-tools==1.5.1" "scanpy==1.12.4" igraph
```

On Windows, use `.venv-scvi/Scripts/python.exe`. Select the appropriate PyTorch
build for the hardware before GPU work. The `cuda`/`cuda13` extras install additional
CUDA dependencies; they are not needed for CPU or Apple MPS and do not guarantee
working drivers. Specialized extras include `regseq` (genome sequences), `diagvi`,
`interpretability`, `dataloaders`, and `metal`. Do not install every extra by default.

Check a small CPU fit and finite outputs in the actual environment before a long
run; short synthetic fitting validates mechanics, not convergence or biology.
Optional dataset loaders and genome/motif helpers may download data. No hosted
inference endpoint, authentication, or pagination is part of this local workflow.

Sources: [1.5.1 release notes](https://github.com/scverse/scvi-tools/blob/1.5.1/CHANGELOG.md),
[package requirements](https://github.com/scverse/scvi-tools/blob/1.5.1/pyproject.toml),
[API reference](https://docs.scvi-tools.org/en/stable/api/index.html).


## Runtime notes

### Environment and dependencies

Requires Python 3.12+ and scvi-tools with model-specific dependencies. CPU supported; accelerator requirements depend on PyTorch and hardware. Network access is needed for installation or optional dataset/genome downloads, not local model fitting.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "1.5.1"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/differential-expression.md`](#resource-1320b43c4cfa3a1b)
- [`references/models-atac-seq.md`](#resource-f9303cdbfc4e245e)
- [`references/models-multimodal.md`](#resource-78ddacdbd08942b1)
- [`references/models-scrna-seq.md`](#resource-ce118b2d64465657)
- [`references/models-spatial.md`](#resource-6cd907b9f73cd055)
- [`references/models-specialized.md`](#resource-46c966b345fcb0da)
- [`references/theoretical-foundations.md`](#resource-5f450428ff66a2dc)
- [`references/workflows.md`](#resource-87638ec0985efc91)

<a id="resource-1320b43c4cfa3a1b"></a>

### `references/differential-expression.md`

<!-- embedded-resource: {"path":"references/differential-expression.md","encoding":"utf-8","bytes":7095,"sha256":"9dc04bb8ff13d54e3eb0ae8c040346b9d7b0f39d60d378573c01f9e8b38c0022"} -->
````markdown
# Differential expression and abundance

Source-reviewed for scvi-tools 1.5.1. Examples are illustrative and require trained
models and validated group metadata. CPU synthetic checks exercised SCVI change-mode
DE and TOTALVI RNA/protein selection; other DE/DA workflows remain source-reviewed.

## Define the biological unit first

SCVI DE compares cell populations under the fitted generative model. Cells from the
same donor are not independent biological replicates. Increasing posterior sample
count reduces Monte Carlo error; it does not create replication, repair confounding,
or compensate for absent rare cell types. Condition-level inference generally needs
replicate-aware methods, for example sums of **measured counts** by donor and cell
type followed by a suitable count-model design. A call to
`model.differential_expression` does not aggregate pseudobulk samples.

Record the gene universe, QC, selected cells, replicate counts, covariates and
estimand. The model can only test its registered features. Marker discovery on
clusters learned from the same cells is exploratory.

## SCVI posterior DE

```python
import numpy as np

# Positive LFC means higher expression in group1 (treated).
de = model.differential_expression(
    groupby="condition", group1="treated", group2="control",
    mode="change", delta=np.log2(1.5), test_mode="two",
    fdr_target=0.05, batch_correction=False,
    n_samples_overall=5000,
)
up = de.loc[de["is_de_fdr_0.05"] & (de["lfc_mean"] > 0)]
up = up.sort_values("lfc_mean", ascending=False)
```

- SCVI's inherited RNA API defaults to `mode='vanilla'`; set the mode explicitly.
  `vanilla` compares `h1 > h2` with `h1 <= h2`, not an exact-zero point null.
- `change` computes an effect distribution, with default change function
  `log2(h1 + offset) - log2(h2 + offset)`. The offset may be estimated from data;
  the method is not pseudocount-free.
- `delta` sets the relevant effect threshold. `test_mode='two'` combines both
  tails; the underlying default `'three'` uses the larger directional posterior
  probability. State the choice when interpreting `proba_de`.
- Use `n_samples_overall`, not `n_samples`, for the generic SCVI DE posterior
  comparison. Specialized models such as RESOLVI have additional sampling arguments.
- `bayes_factor` is a **natural-log posterior odds** quantity in this
  implementation. It is neither an unlogged Bayes factor nor a p-value.
- `proba_de` and `proba_not_de` are model posterior quantities. FDR selection
  controls posterior expected FDP under this model, not unconditional frequentist
  error or donor-level confounding.
- The output includes `lfc_mean`, `lfc_median`, `lfc_std`, `scale1`, `scale2`
  and the FDR column matching the requested target. `lfc_min`/`lfc_max` describe
  sampled extrema, not a confidence interval. Request `cred_interval_lvls=[0.95]`
  for posterior credible summaries and inspect actual returned column names.
  Raw-count statistics, when enabled, use names such as `raw_mean1`,
  `raw_mean2`, `non_zeros_proportion1` and `non_zeros_proportion2`.

Never apply Benjamini-Hochberg or Bonferroni to `1/(bayes_factor+1)` or plot that
quantity as a p-value. An effect-versus-posterior-evidence plot is valid if its
axis explicitly says `proba_de` or log posterior odds:

```python
import matplotlib.pyplot as plt
plt.scatter(de["lfc_mean"], de["proba_de"], s=8)
plt.xlabel("Posterior mean log2 fold change (group1 - group2)")
plt.ylabel("Posterior probability of relevant change")
```

## Group masks and batch conditioning

`groupby` is optional when explicit cell masks/indices are supplied. With
`group2=None`, the comparison is against the remaining cells. Avoid accidental
whole-dataset controls when the intended comparison is within a cell type.

```python
in_lung = adata.obs["tissue"].eq("lung")
idx1 = (in_lung & adata.obs["cell_type"].eq("T cells")).to_numpy()
idx2 = (in_lung & adata.obs["cell_type"].eq("B cells")).to_numpy()
assert idx1.any() and idx2.any() and not (idx1 & idx2).any()
de_subset = model.differential_expression(
    idx1=idx1, idx2=idx2, mode="change", delta=0.5,
    n_samples_overall=5000, batch_correction=False,
)
```

`batch_correction=False` is the 1.5.1 default and uses observed batches. It does
**not** restrict the compared cells to one batch; use masks for that. With
`True`, specify scientifically supported `batchid1`/`batchid2` or understand the
all-batch marginalization. Identical batch sets support matched conditioning;
partially overlapping unequal batch sets trigger an upstream warning and are not
reliably handled. Cross-batch predictions remain extrapolations when biology and
batch are confounded. Check sensitivity to batch treatment rather than assuming
registration automatically makes every DE call corrected.

## Other modalities have different return contracts

**TOTALVI** returns RNA and protein features in one DE DataFrame:

```python
joint_de = totalvi_model.differential_expression(
    groupby="cell_type", group1="T cells", group2="B cells",
    mode="change", delta=0.5,
)
```

There is no `protein_expression=True` switch. In 1.5.1, use `use_field=["rna"]`
or `use_field=["protein"]` to select a modality; protein result names have a
`_protein` suffix. Preserve feature provenance and names to avoid collisions.
Its normalized-expression method returns `(rna, protein)`.

**PEAKVI / MULTIVI** use `differential_accessibility`. The default accessibility
`delta=0.05` is an absolute probability difference, not an RNA log2 fold-change.
`effect_size` is `scale2 - scale1` in PEAKVI, reversing the RNA LFC direction.
Read the returned fields; do not blindly apply the RNA interpretation.

**METHYLVI** uses `differential_methylation` and returns a dictionary keyed by
methylation context; the effect concerns methylation probability differences,
not expression. **MRVI** has a separate sample-covariate DE API; see the
[multimodal reference](models-multimodal.md).

## Differential abundance is a separate estimand

In the generic `VAEMixin` API, specify `sample_key`, not DE-style groups:

```python
model.differential_abundance(sample_key="sample")
log_probs = model.adata.obsm["da_log_probs"]
```

For an ordinary AnnData-backed model, this method stores a cells-by-samples log
probability DataFrame and returns `None`. It is a latent-density diagnostic,
not automatically a donor-level condition test or a cell-count composition model.
MRVI and CYTOVI expose different abundance signatures and outputs.

Sources: [RNA API source](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/base/_rnamixin.py),
[DE computation](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/base/_differential.py),
[DE results and FDP](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/base/_de_core.py),
[TOTALVI](https://docs.scvi-tools.org/en/stable/api/reference/scvi.model.TOTALVI.html),
[PEAKVI source](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/_peakvi.py),
[abundance API](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/base/_vaemixin.py).

````

<a id="resource-f9303cdbfc4e245e"></a>

### `references/models-atac-seq.md`

<!-- embedded-resource: {"path":"references/models-atac-seq.md","encoding":"utf-8","bytes":5741,"sha256":"ce60d208321a6a5a8d88a3b487b7bc675a8f4d77e1a35cb9b5bfa176d0aa066f"} -->
````markdown
# Chromatin accessibility models

Targets scvi-tools 1.5.1. These source-verified examples are illustrative;
short PEAKVI/POISSONVI CPU fits and accessibility output shapes were tested.
Genome downloads, SCBASSET training and motif inference were not executed.

## PEAKVI and POISSONVI

Use a consistent genome assembly, genomic regions and feature order across samples.
Apply assay-specific cell QC (library size, TSS enrichment, fragment length, blacklist
regions) and remove poorly supported peaks before setup. Do not indiscriminately
remove sex-chromosome peaks when sex-linked biology is relevant.

```python
import scvi

# atac_adata: cells by peaks; layer counts contains measured accessibility counts.
scvi.model.PEAKVI.setup_anndata(atac_adata, layer="counts", batch_key="batch")
peakvi = scvi.model.PEAKVI(atac_adata, n_latent=20)
peakvi.train()
atac_adata.obsm["X_PeakVI"] = peakvi.get_latent_representation()
accessibility = peakvi.get_normalized_accessibility()
da = peakvi.differential_accessibility(
    groupby="cell_type", group1="TypeA", group2="TypeB",
    mode="change", delta=0.05,
)
```

PEAKVI models binarized accessibility, so input counts do not make it a quantitative
fragment model. `get_normalized_accessibility()` returns accessibility probabilities,
optionally with cell/region normalization choices. It is not named
`get_accessibility_estimates`. `n_hidden` and `n_latent` default to `None` and are
inferred from feature count; encoder and decoder each default to two layers
(`n_layers_encoder`, `n_layers_decoder`), not a single `n_layers` option.
`get_region_factors()` exposes the learned region factors when enabled.

```python
# fragment_adata contains region-level fragment counts, not raw fragments.tsv rows.
scvi.external.POISSONVI.setup_anndata(
    fragment_adata, layer="counts", batch_key="batch",
)
poissonvi = scvi.external.POISSONVI(fragment_adata)
poissonvi.train()
fragment_latent = poissonvi.get_latent_representation()
fragment_estimates = poissonvi.get_normalized_accessibility()
```

POISSONVI retains quantitative count information. Do not confuse read counts,
Tn5 insertions and fragments; document the counting convention and use the
upstream `reads_to_fragments` helper only when its read-pair assumptions match the
assay. The 1.5.1 fragment validator requires at least 100 observations; it raises on
smaller inputs before model construction. Its count-frequency heuristic can warn
on legitimate count distributions, so verify provenance rather than modifying counts
to satisfy the heuristic. No universal speed or accuracy ordering between PEAKVI and POISSONVI follows
from the API. Compare held-out fit and biological preservation.

Accessibility DE is not RNA log fold-change: PEAKVI reports an absolute probability
effect `scale2 - scale1`. Its `delta=0.05` denotes accessibility difference. Apply
replicate-aware interpretation and the caveats in
[differential-expression.md](differential-expression.md).

## SCBASSET: sequence-aware accessibility

SCBASSET has a different orientation: **regions by cells**. The DNA sequence codes
belong to observations in `.obsm`, and batch annotations for cells belong to `.var`.
The sequence helper first operates on ordinary cells-by-regions AnnData and writes
to `.varm`; transposition then moves those arrays to `.obsm`.

```python
# Before this block: atac_adata.var has chr, start, end in the correct assembly;
# the hg38 genome is already installed locally with genomepy.
scvi.data.add_dna_sequence(
    atac_adata, genome_name="hg38", install_genome=False,
)
bdata = atac_adata.T.copy()  # regions x cells; varm -> obsm
scvi.external.SCBASSET.setup_anndata(
    bdata, dna_code_key="dna_code", layer="counts", batch_key="batch",
)
scbasset = scvi.external.SCBASSET(bdata, n_bottleneck_layer=32)
scbasset.train()
cell_embeddings = scbasset.get_latent_representation()
# Rows correspond to bdata.var_names, which are the original cell IDs.
```

Install the `regseq` extra (`genomepy`, Biopython) for sequence extraction. Explicitly
check chromosome naming, peak coordinate convention, sequence length (default
1344), bounds and genome build. The helper's default `install_genome=True` downloads
a genome; choose it only when the download is intended.

The constructor's cell embedding size is `n_bottleneck_layer`, not `n_latent`.
Do not supply invented `conv_layers`/`n_filters`/`filter_size` arguments as if they
were documented high-level constructor parameters.

`get_tf_activity(tf, genome='human', motif_dir=...)` scores motif injection against
background sequences and may download its motif library. A TF activity score is
sequence-model evidence, not direct binding or causal regulatory activity. Validate
with held-out regions/cells, motif controls and independent experiments.

## Downstream and multimodal analysis

Store latent embeddings on the **cell-indexed** object, construct Scanpy neighbors
using `use_rep`, then visualize/cluster. UMAP layout does not establish integration
quality. For paired or partially paired RNA/ATAC use MULTIVI's MuData workflow in
[models-multimodal.md](models-multimodal.md), preserving measurement missingness and
feature identities. Avoid dense whole-genome probability arrays when only a region
subset is needed; use `region_list`, `indices` or a justified output threshold.

Sources: [PEAKVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/_peakvi.py),
[POISSONVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/poissonvi/_model.py),
[SCBASSET](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/scbasset/_model.py),
[sequence/count preprocessing](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/data/_preprocessing.py).

````

<a id="resource-78ddacdbd08942b1"></a>

### `references/models-multimodal.md`

<!-- embedded-resource: {"path":"references/models-multimodal.md","encoding":"utf-8","bytes":8476,"sha256":"a7a7a49311f06c9bef9bc88376ea4c28fe82512bf472e68abba44767f9868a16"} -->
````markdown
# Multimodal integration and sample-aware RNA models

Targets scvi-tools 1.5.1. Examples are illustrative unless covered by the limited
synthetic checks recorded in SKILL.md. Verify cell/feature alignment and modality
measurement provenance before setup; missing measurements are not observed zeros.

## TOTALVI: CITE-seq RNA and antibody counts

Use raw RNA counts in a layer and raw protein counts in an `.obsm` DataFrame whose
index exactly matches `adata.obs_names`. Protein columns preserve antibody names.

```python
import scvi

scvi.model.TOTALVI.setup_anndata(
    adata, layer="counts", protein_expression_obsm_key="protein_expression",
    batch_key="batch",
)
model = scvi.model.TOTALVI(adata)
model.train()
adata.obsm["X_totalVI"] = model.get_latent_representation()
rna_normalized, protein_normalized = model.get_normalized_expression(
    n_samples=25, return_mean=True,
)
foreground_probability = model.get_protein_foreground_probability()
rna_de = model.differential_expression(
    groupby="cell_type", group1="T cells", group2="B cells",
    mode="change", use_field=["rna"],
)
protein_de = model.differential_expression(
    groupby="cell_type", group1="T cells", group2="B cells",
    mode="change", use_field=["protein"],
)
```

`get_normalized_expression()` returns a **tuple** `(RNA, protein)` and has no
`protein_expression` argument. `transform_batch` changes decoder conditioning;
it does not select the protein return. RNA library scaling and protein scaling
have distinct semantics (`library_size` versus `scale_protein`). Protein foreground
probability is a mixture probability, not protein abundance.

DE defaults to both modalities. In 1.5.1, `use_field=['rna']` or `['protein']`
selects one; protein feature names in the DE index receive a `_protein` suffix.
Do not compare antibody and gene effects without preserving those identities.

TOTALVI can integrate RNA-only cells or partially overlapping antibody panels using
its documented batch/panel missing-protein handling. Do not fabricate a zero-count
protein panel and interpret imputed values as measurements. Background is modeled
rather than simply subtracted. Validate imputation using held-out measured proteins
and batches with adequate reference overlap; no automatic benefit over RNA-only
clustering is guaranteed.

## TOTALANVI: partially labeled CITE-seq

```python
scanvi_total = scvi.external.TOTALANVI.from_totalvi_model(
    model, labels_key="cell_type", unlabeled_category="Unknown",
)
scanvi_total.train()
labels = scanvi_total.predict()
class_probabilities = scanvi_total.predict(soft=True)
```

Alternatively register with `TOTALANVI.setup_anndata` including the same count and
protein keys plus `labels_key`/`unlabeled_category`, then initialize it. The current
class also supports MuData. Missing cell types and label quality limit transfer;
validate on independent samples and allow unassigned query cells.

## MULTIVI: RNA, ATAC and optional protein modalities

Use `MULTIVI.setup_mudata`. The old `setup_anndata` is a deprecated no-op in
1.5.1, not a functioning alternative. The input must encode cells and modalities
as required by the model, not merely contain two arbitrary AnnData objects.

### Fully paired example

```python
from mudata import MuData

assert rna_adata.obs_names.equals(atac_adata.obs_names)
assert rna_adata.obs_names.is_unique
mdata = MuData({"rna": rna_adata, "atac": atac_adata})
# Explicit global batch metadata; do not rely on automatic obs-column pulling.
mdata.obs["batch"] = rna_adata.obs["batch"].reindex(mdata.obs_names)
scvi.model.MULTIVI.setup_mudata(
    mdata, rna_layer="counts", atac_layer="counts", batch_key="batch",
    modalities={"rna_layer": "rna", "atac_layer": "atac"},
)
model_multi = scvi.model.MULTIVI(mdata, n_latent=20, fully_paired=True)
model_multi.train()
mdata.obsm["X_multiVI"] = model_multi.get_latent_representation()
rna_estimates = model_multi.get_normalized_expression()
atac_estimates = model_multi.get_normalized_accessibility()
```

With MuData, `n_genes` and `n_regions` are inferred; they are not required constructor
arguments. `get_accessibility_estimates` is not the current method. Latent defaults
are data-dependent (`n_latent=None`), so specify a value when reproducibility matters.

### Partially paired inputs

Represent all cells in a common order in each registered modality, with absent
modality blocks zero-filled according to the upstream MultiVI workflow. Keep a
separate provenance column for measured RNA/ATAC; exclude true empty libraries
before zero-padding so that a failed assay is not mistaken for an unmeasured modality.
Maintain a common peak coordinate system/genome assembly and gene naming scheme.
Independent modalities with disjoint `obs_names` in MuData alone are not a complete
working setup for the required registration.

`scvi.data.organize_multiome_anndatas(multi_anndata, rna_anndata, atac_anndata)`
returns **one concatenated AnnData**, not a tuple of RNA and ATAC objects. It needs
a real multiome object (the source calls `.copy()` on it); `multi_anndata=None`
does not create a completely unpaired workflow. It has no `rna_indices_end`
argument. Features not in the multiome object are discarded. If using the helper,
do not use its unpaired-concatenation branch with AnnData 0.13.4: it calls
the removed `AnnData.concatenate` method and raises `AttributeError` (reproduced).
Construct the aligned zero-filled object explicitly with `anndata.concat` instead,
audit feature types and modality provenance, then split by reliable feature metadata
and register the aligned MuData. The fully paired example above was exercised
natively and does not call this helper.

Fully unpaired integration needs a carefully specified common feature/missingness
representation and adequate biological overlap. Evaluate held-out cross-modality
prediction rather than assuming the alignment is identifiable without anchors.

## MRVI: biological-sample variation

MRVI is a **single-modality RNA** model for multiple samples, not an RNA/ATAC
joint model. Its 1.5.1 implementation is PyTorch; JAX support was removed in 1.5.

```python
scvi.external.MRVI.setup_anndata(
    adata, layer="counts", sample_key="sample", batch_key="batch",
)
mrvi = scvi.external.MRVI(adata)
mrvi.train()
shared_latent = mrvi.get_latent_representation()
local_sample_repr = mrvi.get_local_sample_representation()
sample_distances = mrvi.get_local_sample_distances()
da_results = mrvi.differential_abundance(sample_cov_keys=["condition"])
```

Sample covariates must be constant within sample and the design must distinguish
technical batches from the biological contrast. Local sample representations and
distances can be large; subset cells or aggregate when warranted. DA returns an
xarray Dataset containing sample/covariate log probabilities. MRVI's separate
`differential_expression(sample_cov_keys=[...])` performs multivariate analysis
across sample-conditioned cell-state shifts; do not pass SCVI's `group1/group2`
arguments or interpret DA as gene DE.

## DIAGVI: two unpaired modalities

DIAGVI remains at `scvi.external.DIAGVI` in 1.5.1 but ongoing development moved to
scVIVA-tools. Its `setup_mudata(mdata, modalities=['rna', 'protein'], ...)` takes a
**list of two modality names**, unlike MULTIVI's argument-to-modality mapping.
Alternatively register each AnnData with `setup_anndata` and initialize with a
modality dictionary. The constructor accepts `guidance_graph` and/or `mapping_df`
for prior feature relationships. Install `scvi-tools[diagvi]` for `geomloss` and
`torch-geometric`. Choose modality-appropriate likelihoods and documented feature
relationships; arbitrary unpaired datasets cannot be assumed identifiable.
Follow the official workflow for graph construction and evaluation before training.

Sources: [TOTALVI source](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/_totalvi.py),
[TOTALANVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/totalanvi/_model.py),
[MULTIVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/_multivi.py),
[multiome helper](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/data/_preprocessing.py),
[MRVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/mrvi/_model.py),
[DIAGVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/diagvi/_model.py),
[DIAGVI maintenance](https://docs.scvi-tools.org/en/stable/user_guide/models/diagvi.html).

````

<a id="resource-ce118b2d64465657"></a>

### `references/models-scrna-seq.md`

<!-- embedded-resource: {"path":"references/models-scrna-seq.md","encoding":"utf-8","bytes":7931,"sha256":"9c266357e7c96eeeaa4a69ca231081f8223f719d31fe2d28b30c8f27af022120"} -->
````markdown
# RNA models

Targets scvi-tools 1.5.1. Code is illustrative and source-verified; short synthetic
SCVI/SCANVI fitting, predictions, DE and persistence were exercised in CPU tests. Unless stated otherwise, examples require an
AnnData with measured RNA counts in `layers['counts']`, unique gene/cell IDs and
valid named metadata. Complete QC and feature selection before setup.

## SCVI and SCANVI

```python
import scvi

scvi.model.SCVI.setup_anndata(adata, layer="counts", batch_key="batch")
rna_model = scvi.model.SCVI(adata, n_latent=20, gene_likelihood="nb")
rna_model.train()
adata.obsm["X_scVI"] = rna_model.get_latent_representation()
normalized = rna_model.get_normalized_expression(library_size=1e4)

# cell_type contains known labels and a literal Unknown for unlabeled cells.
scanvi_model = scvi.model.SCANVI.from_scvi_model(
    rna_model, labels_key="cell_type", unlabeled_category="Unknown",
)
scanvi_model.train()
predictions = scanvi_model.predict()
probabilities = scanvi_model.predict(soft=True)
```

For training from scratch, use `SCANVI.setup_anndata` with `labels_key` and
`unlabeled_category`, then `SCANVI(adata)`. There is no `predict_proba()` method;
`predict(soft=True)` returns class probabilities. Provide `labels_key` explicitly
when the source SCVI model was not registered with labels. Do not reuse a SCANVI
registry to initialize a different class without that class's setup.

SCVI defaults include `n_latent=10`, `n_hidden=128`, `n_layers=1`,
`dropout_rate=0.1`, `gene_likelihood='zinb'`, and `dispersion='gene'`.
Dispersion options include gene, gene-batch, gene-label and gene-cell; a gene-batch
parameter is not a cell-specific parameter. Choice of likelihood requires checking
the assay and fit, not simply counting zeros.

Embeddings are candidates for integration, not guaranteed batch-free biology.
Normalized expression is decoded model output and does not replace measured counts.
Evaluate annotation on held-out donors, label ontology consistency and absent
reference types; large class probabilities alone do not establish calibration.

## AUTOZI

```python
scvi.model.AUTOZI.setup_anndata(adata, layer="counts")
model = scvi.model.AUTOZI(adata)
model.train()
posterior_beta_parameters = model.get_alphas_betas()
```

AUTOZI assesses evidence for extra zero inflation under its count-mixture model.
`get_alphas_betas()` returns beta-distribution parameters, not a vector labeling
technical zeros or direct per-gene dropout probabilities. It does not determine
whether a particular observed zero is biological or technical.

## VELOVI

VELOVI requires **preprocessed continuous** spliced and unspliced abundance layers,
commonly scVelo moments `Ms` and `Mu`. Preserve original spliced/unspliced counts
and record filtering, normalization, neighborhood and scaling choices.

```python
scvi.external.VELOVI.setup_anndata(
    velocity_adata, spliced_layer="Ms", unspliced_layer="Mu",
)
velocity_model = scvi.external.VELOVI(velocity_adata)
velocity_model.train()
latent_time = velocity_model.get_latent_time()
velocities = velocity_model.get_velocity()
rates = velocity_model.get_rates()
```

This setup has no batch-covariate argument. Do not advertise generic batch-corrected
velocity. Latent time can be gene/cell-specific and is not observed chronological
time. Validate kinetic assumptions, phase portraits, direction uncertainty and
preprocessing sensitivity before interpreting a trajectory or causal transition.
Follow the official velocity tutorial when exporting rescaled values to scVelo;
raw model outputs are not an interchangeable velocity graph.

## ContrastiveVI

```python
import numpy as np

scvi.external.ContrastiveVI.setup_anndata(adata, layer="counts", batch_key="batch")
model = scvi.external.ContrastiveVI(
    adata, n_background_latent=10, n_salient_latent=10,
)
background_idx = np.flatnonzero(adata.obs["condition"].eq("control"))
target_idx = np.flatnonzero(adata.obs["condition"].eq("treated"))
assert len(background_idx) and len(target_idx)
model.train(background_indices=background_idx, target_indices=target_idx)
background = model.get_latent_representation(representation_kind="background")
salient = model.get_latent_representation(representation_kind="salient")
```

The salient latent variable models target-specific variation. Confounding between
condition, donor or technology can also enter that space; it does not isolate a
causal perturbation effect automatically.

## CellAssign

Use a **genes-by-cell-types** binary marker DataFrame. Match marker rows exactly
to the modeled gene order, and compute size factors from the full count library
before restricting to marker genes.

```python
import numpy as np
import pandas as pd

markers = pd.DataFrame({
    "CD4 T": [1, 1, 0, 0], "CD8 T": [1, 0, 1, 0], "B": [0, 0, 0, 1],
}, index=["CD3D", "CD4", "CD8A", "CD19"])
assert markers.index.isin(adata.var_names).all()
lib = np.asarray(adata.layers["counts"].sum(axis=1)).ravel()
assert (lib > 0).all()
adata.obs["size_factor"] = lib / lib.mean()
marker_adata = adata[:, markers.index].copy()
scvi.external.CellAssign.setup_anndata(
    marker_adata, layer="counts", size_factor_key="size_factor",
)
model = scvi.external.CellAssign(marker_adata, markers)
model.train()
probabilities = model.predict()
```

This tiny marker matrix illustrates orientation, not a validated annotation panel.
Marker absence, non-specific expression and missing reference types affect results.
`predict` returns soft assignments; select labels only after checking uncertainty.

## SOLO

```python
# rna_model must have been trained using only counts and optional batch_key.
solo = scvi.external.SOLO.from_scvi_model(rna_model, restrict_to_batch="capture1")
solo.train()
scores = solo.predict(soft=True, return_logits=False)
```

SOLO does not support extra categorical/continuous covariates in the source model.
Analyze separate captures appropriately: simulated cross-capture doublets are not
physical droplet doublets. `restrict_to_batch` must match a registered batch value.
Returned rows correspond to source-cell barcodes (simulated doublets are omitted by
default); align the index before writing into `.obs`, especially after restriction.
Probability thresholds and expected doublet rates require assay-specific validation.

## LinearSCVI and AmortizedLDA

```python
scvi.model.LinearSCVI.setup_anndata(adata, layer="counts", batch_key="batch")
linear = scvi.model.LinearSCVI(adata, n_latent=10)
linear.train()
loadings = linear.get_loadings()

scvi.model.AmortizedLDA.setup_anndata(adata, layer="counts")
lda = scvi.model.AmortizedLDA(adata, n_topics=10)
lda.train()
cell_topics = lda.get_latent_representation()
gene_topics = lda.get_feature_by_topic()
```

Linear decoder loadings and LDA topics can aid interpretation; assess stability and
gene enrichment rather than treating components as uniquely identified pathways.
AmortizedLDA does not inherit every SCVI normalization or covariate API.

Sources: [SCVI](https://docs.scvi-tools.org/en/stable/api/reference/scvi.model.SCVI.html),
[SCANVI](https://docs.scvi-tools.org/en/stable/api/reference/scvi.model.SCANVI.html),
[RNA prediction mixin](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/base/_training_mixin.py),
[AUTOZI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/_autozi.py),
[VELOVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/velovi/_model.py),
[ContrastiveVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/contrastivevi/_model.py),
[CellAssign](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/cellassign/_model.py),
[SOLO](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/solo/_model.py),
[LinearSCVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/_linear_scvi.py),
[AmortizedLDA](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/_amortizedlda.py).

````

<a id="resource-6cd907b9f73cd055"></a>

### `references/models-spatial.md`

<!-- embedded-resource: {"path":"references/models-spatial.md","encoding":"utf-8","bytes":9087,"sha256":"b89125cb6b1ba2ffeeef6d7581fc4b3ac20b589a98336b5edba55e0a8c293bdc"} -->
````markdown
# Spatial models: scvi-tools 1.5.1 compatibility workflows

Upstream moved ongoing maintenance of DestVI, Stereoscope, Tangram, GIMVI, SCVIVA,
RESOLVI and DIAGVI to [scVIVA-tools](https://scviva-tools.readthedocs.io/en/latest/)
starting with scvi-tools 1.5. The classes below remain in 1.5.1; these source-verified
examples support existing pinned workflows and were not biologically validated.
For new spatial analyses, check the companion package's current API rather than
assuming these namespaces will persist. No spatial model fitting was executed in
this refresh.

## Shared preparation

Keep measured counts for count-based spatial models, unique gene IDs, cell/spot
IDs, spatial coordinates and slide/library metadata. Align reference and spatial
genes **before** training a reference that will be transferred. Merely having some
gene overlap is insufficient when a method expects identical columns.

```python
# sc_adata and spatial_adata already contain measured layers['counts'].
assert sc_adata.var_names.is_unique and spatial_adata.var_names.is_unique
shared = sc_adata.var_names[sc_adata.var_names.isin(spatial_adata.var_names)]
assert len(shared) > 0
sc_adata = sc_adata[:, shared].copy()
spatial_adata = spatial_adata[:, shared].copy()
assert sc_adata.var_names.equals(spatial_adata.var_names)
```

Choose informative shared genes and check reference cell types/assays and spatial
QC, not just a nonzero overlap count. Load spatial data with the current reader for
the assay; preserve coordinates and image scale metadata. Do not assume a Visium
reader creates a `counts` layer. Independent slides need separate spatial neighborhoods.

## CondSCVI to DestVI

```python
from scvi.model import CondSCVI, DestVI

CondSCVI.setup_anndata(sc_adata, layer="counts", labels_key="cell_type")
reference = CondSCVI(sc_adata, weight_obs=False)
reference.train(max_epochs=300)
DestVI.setup_anndata(spatial_adata, layer="counts")
destvi = DestVI.from_rna_model(spatial_adata, reference)
destvi.train(max_epochs=2500)
proportions = destvi.get_proportions()  # spots-by-cell-types DataFrame
spatial_adata.obsm["proportions"] = proportions
for cell_type in proportions.columns:
    spatial_adata.obs[f"prop_{cell_type}"] = proportions[cell_type]
cell_type_expression = destvi.get_scale_for_ct("T cells")
```

DestVI requires a labeled **CondSCVI**, not SCVI, reference. The example's epoch
counts are starting configurations, not convergence guarantees. Inspect reference
fit and abundance support, sensitivity to cell-type granularity, and tissue markers.
`get_gamma()` exposes within-type latent variables; it is not a matrix of gene
scaling factors. DataFrame outputs use label/`.iloc` indexing, not `[:, i]`.

The base model does not automatically use a spatial-neighbor prior simply because
coordinates are present. Cell proportions are model estimates, not direct cell counts
or proof that every reference type is present in every spot. Infer within-type
expression only where that type is supported.

## Stereoscope

```python
from scvi.external import RNAStereoscope, SpatialStereoscope

RNAStereoscope.setup_anndata(sc_adata, labels_key="cell_type", layer="counts")
rna = RNAStereoscope(sc_adata)
rna.train(max_epochs=100)
SpatialStereoscope.setup_anndata(spatial_adata, layer="counts")
spatial = SpatialStereoscope.from_rna_model(spatial_adata, rna)
spatial.train(max_epochs=2000)
proportions = spatial.get_proportions()
```

Both datasets need aligned shared genes. Compare reference adequacy and held-out
markers; there is no universal guarantee that this workflow is faster or more
accurate than DestVI on a new assay.

## Tangram

The 1.5.1 wrapper is PyTorch, uses **MuData**, and optimizes a cell-to-location
mapping. It is not a generic optimal-transport API. Its projection methods differ
from the standalone `tangram-sc` package, so do not mix their signatures.

```python
from mudata import MuData
from scvi.external import Tangram

# sc_mapping and sp_mapping have identical selected genes/order and
# appropriately processed expression for Tangram (not a count likelihood).
assert sc_mapping.var_names.equals(sp_mapping.var_names)
map_data = MuData({"sc": sc_mapping, "sp": sp_mapping})
Tangram.setup_mudata(
    map_data, density_prior_key=None,
    modalities={"sc_layer": "sc", "sp_layer": "sp", "density_prior_key": "sp"},
)
tangram = Tangram(map_data)
tangram.train()
mapper = tangram.get_mapper_matrix()
projected_types = Tangram.project_cell_annotations(
    sc_mapping, sp_mapping, mapper, sc_mapping.obs["cell_type"],
)
projected_genes = Tangram.project_genes(sc_mapping, sp_mapping, mapper)
```

This explicit example omits a density prior. To use one, create a correctly normalized
spatial `.obs` column and pass its key; the default string alone is not a computed
prior. The 1.5.1 implementation's feature-equality guard is ineffective (it tests a
one-element tuple), so the explicit assertion is necessary. Tangram densifies its
registered matrices and is not minibatched; estimate memory before fitting.
Projection results are predictions, not observed expression or exact cell locations.
Validate with held-out genes and spatial controls, and preserve the mapping's cell
and spot order when projecting full-feature objects.

## GIMVI

```python
import scvi

scvi.external.GIMVI.setup_anndata(sc_adata, layer="counts")
scvi.external.GIMVI.setup_anndata(spatial_panel_adata, layer="counts")
gimvi = scvi.external.GIMVI(sc_adata, spatial_panel_adata)
gimvi.train()
sc_latent, spatial_latent = gimvi.get_latent_representation()
_, imputed_spatial = gimvi.get_imputed_values(normalized=True)
```

Unlike DestVI, GIMVI can use a spatial feature subset to predict unmeasured genes;
each spatial gene must be identifiable in the sequencing feature space. Preserve
full RNA features and gene mapping rather than reducing both matrices blindly to
the measured spatial panel. Evaluate imputation on held-out measured genes and do
not use imputed values as independent experimental validation.

## SCVIVA

The preprocessing method is named `preprocessing_anndata`, not
`preprocess_anndata`. It needs labels, coordinates, sample membership and an
expression embedding before neighborhood construction.

```python
# spatial_adata.obsm['X_scVI'] already contains an expression embedding.
# Each sample has enough cells for the selected neighbor count.
scvi.external.SCVIVA.preprocessing_anndata(
    spatial_adata, sample_key="sample", labels_key="cell_type",
    cell_coordinates_key="spatial", expression_embedding_key="X_scVI",
    k_nn=20,
)
scvi.external.SCVIVA.setup_anndata(
    spatial_adata, layer="counts", sample_key="sample", labels_key="cell_type",
    cell_coordinates_key="spatial", expression_embedding_key="X_scVI",
)
scviva = scvi.external.SCVIVA(spatial_adata)
scviva.train()
spatial_adata.obsm["X_scVIVA"] = scviva.get_latent_representation()
```

Keep sample boundaries and coordinate units explicit; do not connect separate slides
in a common numerical coordinate plane. Neighborhood effects are associations,
not evidence of cell-cell causal signaling. Test robustness to neighborhood size,
label uncertainty and tissue coverage.

## RESOLVI

RESOLVI models expression contamination/background and misassignment in
single-cell-resolution spatial assays. It is not a general multiscale resolution
converter or a generic substitute for spot deconvolution.

```python
scvi.external.RESOLVI.setup_anndata(
    spatial_adata, layer="counts", batch_key="slide",
    prepare_data_kwargs={"spatial_rep": "spatial", "n_neighbors": 10},
)
resolvi = scvi.external.RESOLVI(spatial_adata)
resolvi.train()
corrected_expression = resolvi.get_normalized_expression()
```

Setup prepares spatial neighbors by default. Supply the actual coordinate key:
its internal default is `X_spatial`, whereas many readers use `spatial`. There must
be enough cells within each slide for the requested neighborhood. Its validation
split support differs from SCVI; 1.5 raises errors for unsupported validation settings.
Assess contamination assumptions and rare-cell preservation using external controls.

For plotting proportions, put named columns in `.obs` and use the appropriate
spatial plotting API with correct image/coordinate scaling. Do not pass a Series
as a `color` key or treat spatial autocorrelation of inferred proportions as
independent confirmation of the same model.

Sources: [spatial maintenance](https://github.com/scverse/scvi-tools/blob/1.5.1/docs/user_guide/models/destvi.md),
[DestVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/_destvi.py),
[Stereoscope](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/stereoscope/_model.py),
[Tangram](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/tangram/_model.py),
[GIMVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/gimvi/_model.py),
[SCVIVA](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/scviva/_model.py),
[RESOLVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/resolvi/_model.py).

````

<a id="resource-46c966b345fcb0da"></a>

### `references/models-specialized.md`

<!-- embedded-resource: {"path":"references/models-specialized.md","encoding":"utf-8","bytes":6509,"sha256":"ccfb14775e32cecfadbbe40af3ea401bbfefbe9dcfb18f91fd47aadcf41238e2"} -->
````markdown
# Methylation, cytometry, system integration and trajectories

Targets scvi-tools 1.5.1. Specialized examples are illustrative and source-verified;
see SKILL.md for the narrower set of native synthetic checks performed.

## METHYLVI and METHYLANVI

Both models require **MuData**. Their `setup_anndata` methods raise
`NotImplementedError`. Each methylation context (for example `mCG`, `mCH`) is a
modality containing a cells-by-regions matrix with two layers: methylated cytosine
counts and total coverage counts. Require integer `0 <= mc <= cov`, shared cell
order and unique region IDs. Zero coverage means no observation, not an observed
unmethylated region; methylation ratios cannot replace the two count arrays.

```python
import scvi
from mudata import MuData

# mcg_adata.layers['mc'] and ['cov'] have already been validated.
mdata = MuData({"mCG": mcg_adata})
mdata.obs["batch"] = mcg_adata.obs["batch"].reindex(mdata.obs_names)
scvi.external.METHYLVI.setup_mudata(
    mdata, mc_layer="mc", cov_layer="cov",
    methylation_contexts=["mCG"], batch_key="batch",
)
methylvi = scvi.external.METHYLVI(mdata)
methylvi.train()
mdata.obsm["X_MethylVI"] = methylvi.get_latent_representation()
methylation_by_context = methylvi.get_normalized_methylation()
mcg_estimates = methylvi.get_normalized_methylation(context="mCG")
```

The first methylation result is a dictionary keyed by context; specifying `context`
returns that context's array/DataFrame. Region/coverage QC must use coverage,
not the number of methylated counts, or it preferentially removes hypomethylated
regions. Default likelihood is beta-binomial; binomial is also supported. The
relevant dispersion setting is `region`/`region-cell`, not `region_factors`.

```python
# Use a separate prepared MuData object for the semi-supervised example.
scvi.external.METHYLANVI.setup_mudata(
    labeled_mdata, mc_layer="mc", cov_layer="cov",
    methylation_contexts=["mCG"], labels_key="cell_type",
    unlabeled_category="Unknown", batch_key="batch",
)
methylanvi = scvi.external.METHYLANVI(labeled_mdata)
methylanvi.train()
labels = methylanvi.predict()
probabilities = methylanvi.predict(soft=True)
```

Put label/batch columns in global `mdata.obs`, or explicitly map those arguments
to the modality holding them through `modalities`. For a fitted methylation model,
`differential_methylation(groupby=..., group1=..., group2=..., mode='change')`
returns context-specific results and uses methylation differences, not RNA LFCs.
Annotation and region tests require independent validation and biological replicates.

## CYTOVI

CYTOVI registers transformed cytometry intensities from `.X` or `layer`, not a
TOTALVI-style `protein_expression_obsm_key`. Apply compensation/unmixing, instrument
QC and an assay-appropriate transform (for example arcsinh with a recorded cofactor)
before modeling. Default normal likelihood accepts transformed continuous values;
beta likelihood requires suitable bounded values and care at distribution boundaries.

```python
scvi.external.CYTOVI.setup_anndata(
    cyto_adata, layer="transformed", batch_key="batch", sample_key="sample",
)
cyto = scvi.external.CYTOVI(cyto_adata, protein_likelihood="normal")
cyto.train()
cyto_adata.obsm["X_CytoVI"] = cyto.get_latent_representation()
corrected_intensities = cyto.get_normalized_expression()
```

Partially overlapping panels need measurement masks, shared markers and appropriate
controls. Use the documented `scvi.external.cytovi` preprocessing utilities;
do not treat missing panel markers as measured zeros. Version 1.5.1 fixes a beta
likelihood NaN issue for merged masked panels. Assess retained biological signal
and agreement in control samples, not batch mixing alone.

## SysVI

SysVI is intended for substantial cross-system effects (for example protocol or
model-system differences). It models approximately normal inputs, commonly
library-normalized and log1p-transformed RNA, rather than raw RNA counts.

```python
import scanpy as sc

# sys_adata starts with measured counts; preserve before transforming.
sys_adata.layers["counts"] = sys_adata.X.copy()
sc.pp.normalize_total(sys_adata, target_sum=1e4)
sc.pp.log1p(sys_adata)
sys_adata.layers["log_normalized"] = sys_adata.X.copy()
scvi.external.SysVI.setup_anndata(
    sys_adata, layer="log_normalized", batch_key="system",
)
sysvi = scvi.external.SysVI(sys_adata)
sysvi.train()
sys_adata.obsm["X_SysVI"] = sysvi.get_latent_representation()
```

Tune cycle-consistency strength with biological-preservation checks and seeds;
more correction is not always better. A system covariate is treated differently
from auxiliary covariates. Gene orthology and shared feature definitions require
explicit decisions for cross-species data. SysVI is not a guarantee that confounded
or nonoverlapping biological states can be aligned safely.

## Decipher

```python
scvi.external.Decipher.setup_anndata(adata, layer="counts")
decipher = scvi.external.Decipher(adata)
decipher.train()
adata.obsm["X_decipher"] = decipher.get_latent_representation()
```

Decipher learns its own low-dimensional representation from counts. It does not
consume an SCVI embedding as the same input, and fitting alone does not return
validated pseudotime. Its trajectory utilities require a specified trajectory
and cluster annotation; evaluate alternative roots/branches and independent time
or lineage evidence. UMAP on its latent representation is a visualization, not a
trajectory inference validation.

SOLO, CellAssign and AmortizedLDA are covered in
[models-scrna-seq.md](models-scrna-seq.md); reference mapping is in
[workflows.md](workflows.md). Separate models' latent coordinates are not directly
comparable across assays without a justified correspondence or integration method.

Sources: [METHYLVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/methylvi/_methylvi_model.py),
[METHYLANVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/methylvi/_methylanvi_model.py),
[methylation outputs](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/methylvi/_base_components.py),
[CYTOVI](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/cytovi/_model.py),
[cytometry assumptions](https://github.com/scverse/scvi-tools/blob/1.5.1/docs/user_guide/models/cytovi.md),
[SysVI](https://github.com/scverse/scvi-tools/blob/1.5.1/docs/user_guide/models/sysvi.md),
[Decipher](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/external/decipher/_model.py).

````

<a id="resource-5f450428ff66a2dc"></a>

### `references/theoretical-foundations.md`

<!-- embedded-resource: {"path":"references/theoretical-foundations.md","encoding":"utf-8","bytes":5240,"sha256":"db2fd946f940cbdc5656dbc3a451b180c8fb02ac11e135a9e8db15df990e8106"} -->
````markdown
# Interpreting the probabilistic model

Reviewed against scvi-tools 1.5.1. These are interpretation rules, not guarantees
that a particular trained model is scientifically adequate.

## Likelihood and variational inference

For latent state `z`, observed data `x` and technical covariates `s`, an encoder
approximates `q(z | x, s)` and the decoder models `p(x | z, s)`. The simplified
objective is

```text
ELBO = E_q[log p(x | z, s)] - KL(q(z | x, s) || p(z))
```

Additional latent variables and losses depend on the model. The neural-network
weights are usually point estimates, so posterior draws do not capture every
source of parameter, preprocessing, reference or sampling uncertainty. Optimizing
this nonconvex objective does not guarantee a global optimum or calibrated biology.

SCVI commonly uses negative binomial counts with `Var(x)=mu+mu^2/theta`, or a
zero-inflated NB mixture. A zero-inflation parameter is a mixture probability;
it cannot by itself identify technical dropout versus biological absence.
High sparsity does not prove that ZINB is preferable to NB. Compare suitable
likelihoods using held-out fit, posterior predictive checks and domain knowledge.
AUTOZI tests evidence for additional zero inflation under its assumptions; it does
not label every zero's biological origin.

Do not generalize the count likelihood to all scvi-tools models. PeakVI uses
Bernoulli accessibility; methylation models use methylated/coverage counts;
SysVI and CytoVI operate on appropriately transformed continuous values; VeloVI
uses preprocessed spliced/unspliced abundances and kinetic assumptions.

## Integration and identifiability

Conditioning the decoder on batch encourages removal of nuisance variation from
`z`; it does not mathematically force a batch-invariant latent space. Complete
batch/condition confounding prevents identification of their separate effects.
Validate both mixing among comparable cell states and preservation of cell-type,
condition, donor and trajectory structure that should remain.

Covariates are model inputs, not a list of everything available in `.obs`.
Library-size handling is already part of RNA models. Additional depth, tissue,
condition or donor covariates can change the estimand or remove wanted signal.
Continuous covariates must have appropriate scale; registration does not promise
automatic standardization.

`transform_batch` decodes a fitted cell state under a different registered batch.
This is model-based counterfactual decoding. It is not an identified causal
intervention, nor evidence that the model predicts unobserved drug responses.

## Transfer, samples and spatial structure

scArches performs model-specific architectural surgery with selective parameter
freezing; it is not simply "freeze the encoder, train the decoder." Use
`prepare_query_anndata`/`load_query_data` and inspect their freeze options. Query
feature order, count scale, covariates and reference coverage matter. A classifier
can confidently mislabel a cell type missing from its reference; evaluate rejection
and uncertainty with held-out biological samples.

MRVI uses sample-unaware `u` and sample-aware `z` representations with learned
sample-conditioned transformations. It is not defined by the generic additive
formula `z_shared + z_sample` or a simple normal random-intercept hierarchy.
Sample distances and multivariate comparisons depend on sample support and design.

DestVI deconvolves spatial expression with a labeled CondSCVI reference and
continuous within-type states. Spatial coordinates do not automatically imply a
spatial autocorrelation prior; validate proportions against independent tissue
information. Tangram mapping is an optimization over cell-to-location assignment
weights, not proof of the physical location of an individual sequenced cell.

## Posterior contrasts

For RNA change-mode DE, positive LFC means group1 over group2. The returned
`bayes_factor` is on the natural-log posterior-odds scale. Posterior FDP selection
is conditional on the fitted model and hypotheses; it is not a conversion to
frequentist p-values. More posterior samples reduce simulation noise, not
biological uncertainty from a small number of donors. See
[differential-expression.md](differential-expression.md) for exact API choices.

The logged `elbo_validation` training metric is a loss (lower is better), while
`get_elbo()` returns an ELBO (higher is better). Compare the same metric on the
same held-out cells/features; a training curve alone does not establish convergence,
identifiability, generalization or successful integration.

Sources: [variational inference](https://docs.scvi-tools.org/en/stable/user_guide/background/variational_inference.html),
[SCVI](https://docs.scvi-tools.org/en/stable/user_guide/models/scvi.html),
[AUTOZI](https://docs.scvi-tools.org/en/stable/user_guide/models/autozi.html),
[SysVI assumptions](https://github.com/scverse/scvi-tools/blob/1.5.1/docs/user_guide/models/sysvi.md),
[MrVI](https://docs.scvi-tools.org/en/stable/user_guide/models/mrvi.html),
[DestVI](https://docs.scvi-tools.org/en/stable/user_guide/models/destvi.html),
[transfer implementation](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/base/_archesmixin.py).

````

<a id="resource-87638ec0985efc91"></a>

### `references/workflows.md`

<!-- embedded-resource: {"path":"references/workflows.md","encoding":"utf-8","bytes":9300,"sha256":"9fe7442e11db73fd0f65f421a12e6b11fd0a848953aea4ec4f21c00b697d51b4"} -->
````markdown
# Training, persistence and reference mapping

Targets scvi-tools 1.5.1. Examples are source-verified, illustrative workflows.
Short CPU tests exercised core fitting, metric access, save/load and minification;
GPU, distributed, large-data, query-transfer and interpretability paths were not run.

## Prepare data before registration

Start with the count-preserving example in [SKILL.md](../SKILL.md). QC thresholds
are experiment-specific. Scanpy's `seurat_v3` HVG flavor takes counts; its default
`seurat` flavor expects log-normalized data. Never copy an unknown `.X` into a
layer called `counts` and assume the name proves provenance. Keep full-feature
counts separately if later gene testing needs more than the selected HVGs.

For QC, define mitochondrial genes before `calculate_qc_metrics`, select a naming
convention appropriate to the organism, and set `percent_top=None` for tiny feature
panels. Current Scanpy exposes `sc.pp.scrublet`; doublet thresholds require
capture-specific validation. Finish subsetting with `.copy()` before setup.
Register only justified nuisance covariates. Concatenating study and sample IDs
creates a composite category, not a hierarchical statistical model.

```python
scvi.model.SCVI.setup_anndata(
    adata, layer="counts", batch_key="sequencing_batch",
)
model = scvi.model.SCVI(adata, n_latent=20, n_layers=2, gene_likelihood="nb")
model.view_anndata_setup()
model.train(
    max_epochs=400, batch_size=128, train_size=0.9,
    early_stopping=True, check_val_every_n_epoch=1,
    plan_kwargs={"lr": 1e-3},
)
```

For SCVI, optimizer parameters such as `lr` belong in `plan_kwargs` (or the 1.5
training-plan configuration interface), not arbitrary Lightning Trainer kwargs.
Some specialized models define `lr` directly; check that model's signature.
`view_anndata_setup()` is an instance method.

## Training diagnostics and model selection

```python
# These logged metrics are losses: lower is better.
train_loss = model.history["elbo_train"]
validation_loss = model.history["elbo_validation"]
last_validation_loss = float(validation_loss.iloc[-1, 0])
# This method returns the ELBO with the opposite sign: higher is better.
heldout_elbo = float(model.get_elbo(indices=model.validation_indices))
```

Use identical train/validation splits and feature universes when tuning. Random
cell splits share donors and do not estimate performance on new donors; use an
external biological-sample split for that estimand. If an Optuna study minimizes
`elbo_validation`, its direction must be `minimize`; use `maximize` only for the
actual `get_elbo()` value. A history DataFrame is indexed with `.iloc`, not `[-1]`.
Record the selected epoch and whether final or best weights were evaluated.

```python
from scvi.train import SaveCheckpoint

model.train(
    max_epochs=400, early_stopping=True, check_val_every_n_epoch=1,
    enable_checkpointing=True,
    callbacks=[SaveCheckpoint(
        monitor="elbo_validation", mode="min", load_best_on_end=True,
    )],
)
```

Validation must actually run and log the monitored key. The default scvi logger
is an in-memory `SimpleLogger`; `logger=False` removes history and can conflict
with TOTALVI's learning-rate monitor. Repeating `train` on an
already trained model continues fitting; create a fresh model for each candidate.
Report seeds, model parameters, split definition, stopping rule, package versions
and hardware. A short fit with finite loss proves only mechanics.

## Save and reload

```python
model.save("scvi_model", save_anndata=True)
restored = scvi.model.SCVI.load("scvi_model")
# Alternatively save_anndata=False (the default), then supply the matching data:
model.save("weights_and_registry")
restored = scvi.model.SCVI.load("weights_and_registry", adata=adata)
```

Use a new directory for each model unless replacement is intended. Keep the exact
registered genes/order, counts, batch encodings and covariates. A saved inference
model is not automatically a full optimizer/scheduler checkpoint for faithful
training resume. Load only trusted artifacts and record scvi/PyTorch versions.

## Query-to-reference mapping (scArches)

Assumes a trained, saved reference and query counts using compatible gene IDs and
measurement units. Inspect reference coverage and duplicates before preparation.

```python
scvi.model.SCVI.prepare_query_anndata(query_adata, "scvi_model")
query_model = scvi.model.SCVI.load_query_data(query_adata, "scvi_model")
query_model.train(max_epochs=200, plan_kwargs={"weight_decay": 0.0})
query_adata.obsm["X_scVI"] = query_model.get_latent_representation()
```

`prepare_query_anndata` pads/reorders features to the reference. Report missing
features and stop when coverage is scientifically inadequate; zero padding cannot
recover unmeasured genes. `load_query_data` transfers the registry and performs
model-specific freezing. Do not manually call query setup with guessed categories
or silently train a joint reference model instead. For labels, prefer a validated
SCANVI reference or evaluate a classifier on reference embeddings with rejection
for unsupported cell types. KNN labels are predictions, not verified identities.

## Minification for supported RNA models

Minification stores posterior parameters and can omit counts. It is not weight
quantization and does not shrink every model. Preserve the full count dataset and
model first. The method replaces `model.adata` and returns `None`:

```python
qzm, qzv = model.get_latent_representation(return_dist=True)
model.adata.obsm["X_latent_qzm"] = qzm
model.adata.obsm["X_latent_qzv"] = qzv
model.minify_adata()
model.save("minified_scvi", save_anndata=True)
mini_model = scvi.model.SCVI.load("minified_scvi")
```

Do not pass `adata` as the first positional argument; that argument is a
minification-type string. Default minification removes counts, so full training,
raw-count statistics and methods needing counts may be unavailable. Verify the
specific downstream method before replacing a full-data artifact.

## Data loading and memory

```python
from scvi.dataloaders import AnnDataLoader
loader = AnnDataLoader(model.adata_manager, batch_size=128, shuffle=False)
for tensors in loader:
    # A dictionary of registered tensors, for a custom model/training loop.
    break
```

`AnnDataLoader` takes an `AnnDataManager`, not an unregistered AnnData object,
and lives in `scvi.dataloaders`, not `scvi.data`. Backed H5AD can support certain
access patterns, but a model/setup/preprocessing step can still materialize arrays.
A backed flag is not an out-of-core guarantee. For atlas-scale workloads, use the
current Annbatch/AnnCollection/Census/Lamin data-loader tutorials and the relevant
optional dependencies, then measure actual resident memory and I/O.

Normalized expression, feature correlation and posterior samples may produce large
dense arrays. Restrict `gene_list`, `indices`, sample counts and batch size. Do not
assign a selected-gene matrix into a full-shape `adata.layers` slot.

## Hardware and failure diagnosis

```python
model.train(accelerator="cpu", devices=1)  # Explicit reproducible smoke backend.
# Hardware-dependent examples, not exercised in this refresh:
# model.train(accelerator="gpu", devices=1, precision="16-mixed")
# model.train(accelerator="gpu", devices=2)
```

`accelerator='auto'` selects a supported backend; inspect the training logs.
CUDA and MPS availability and supported probability kernels depend on the installed
PyTorch build. Version 1.5.1 expands MPS distribution support. Multi-GPU training
needs a compatible launch context and distributed strategy; do not infer correctness
from a single-device run. Mixed precision can destabilize count-distribution losses;
compare finite loss and outputs before using it broadly.

For NaNs, inspect the **registered** layer for finite, nonnegative, appropriately
scaled input, positive library sizes, valid categories and missing values. Preserve
raw counts for count models. Reduce learning rate through the correct training-plan
argument and verify validation loss. More layers/latent dimensions or stronger
covariate injection are hypotheses to evaluate, not guaranteed integration fixes.
`torch.cuda.empty_cache()` cannot free live tensors.

For interpretability, do not feed `model.module` directly to `shap.DeepExplainer`
with arbitrary matrices: scvi modules expect structured registered tensors and
produce structured outputs. SCANVI exposes `shap_predict` and integrated-gradient
classification options with an `interpretability` extra; define the prediction
being explained and follow its official tutorial. Generative correlations are
model-derived associations, not regulatory causality.

Sources: [training mixins](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/base/_training_mixin.py),
[training metrics](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/train/_metrics.py),
[minification source](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/base/_base_model.py),
[query mapping](https://github.com/scverse/scvi-tools/blob/1.5.1/src/scvi/model/base/_archesmixin.py),
[AnnDataLoader](https://docs.scvi-tools.org/en/stable/api/reference/scvi.dataloaders.AnnDataLoader.html),
[SCVI API](https://docs.scvi-tools.org/en/stable/api/reference/scvi.model.SCVI.html).

````
