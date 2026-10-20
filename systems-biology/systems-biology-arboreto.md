---
name: systems-biology-arboreto
description: "Infers candidate gene regulatory networks from bulk or single-cell expression data using AertsLab Arboreto GRNBoost2 and GENIE3. Use for transcription factor-target association ranking, compatible Dask execution, sparse expression inputs, and network stability checks."
relations: "bioimaging-deepspot-m, bioinformatics-scanpy, bioinformatics-waypoint-bio, cheminformatics-torchdrug, data-science-dask, data-science-networkx, machine-learning-torch-geometric, systems-biology-ncats-arax, systems-biology-pathway-enrichment, systems-biology-primekg"
metadata:
  category: "systems-biology"
  display-name: "Arboreto"
  source-file: "systems-biology/systems-biology-arboreto.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Infers candidate gene regulatory networks from bulk or single-cell expression data using AertsLab Arboreto GRNBoost2 and GENIE3."
---

# Arboreto

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize systems-biology-arboreto --output /tmp/systems-biology-arboreto-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use Arboreto to rank candidate regulator-target associations from expression
measurements. GRNBoost2 fits stochastic gradient boosting regressions; GENIE3
fits random forests. Each target is predicted from candidate regulators, excluding
itself. These are observational predictive associations, not proof of direct
binding, activation/repression, or causal regulation.

The latest PyPI release checked is **0.1.6** (2021-02-09). Read the Docs still
labels its documentation 0.1.5; the current GitHub source contains fixes that are
**not in the PyPI wheel**. Do not assume a successful unpinned installation can
run inference. See [compatibility and distribution details](#resource-1b2d56f222e79beb).

## Installation and compatibility

The following exact stack passed dense and CSC-sparse GRNBoost2, dense GENIE3,
custom GBM/RF, and wrapper smoke tests on macOS arm64 with Python 3.11.11:

```bash
uv venv --python 3.11 .venv-arboreto
uv pip install --python .venv-arboreto/bin/python \
  'arboreto==0.1.6' 'dask[complete]==2024.7.1' 'distributed==2024.7.1' \
  'numpy==1.26.4' 'pandas==2.2.3' 'scikit-learn==1.5.2' 'scipy==1.13.1'
```

This is a bounded compatibility recipe, not a claim that current releases of all
dependencies work. PyPI Arboreto builds an empty metadata graph that the newer
Dask dataframe implementation rejects. For this pinned Dask version, select its
legacy dataframe backend **before importing Arboreto or `dask.dataframe`**:

```python
import dask
dask.config.set({"dataframe.query-planning": False})
from arboreto.algo import grnboost2, genie3
```

The bundled wrapper does this for Dask 2024.7.1. Restart an existing notebook
kernel if it has already imported the newer dataframe backend. Sparse targets
also use `.A` inside Arboreto 0.1.6; this attribute was removed in SciPy 1.14.
Keep the tested SciPy pin for sparse inference. No monkeypatch to site-packages
is required by this recipe.

## Workflow

1. Select biologically comparable cells/samples; document normalization, filtering,
   batch handling, organism, identifier namespace, and expression layer.
2. Prepare **rows = observations, columns = genes**. Exclude sample IDs from
   expression values. Require unique gene names, numeric finite values, and a TF
   list with a nonempty overlap. All-zero/constant genes provide no useful targets.
3. Choose GRNBoost2 for an efficient starting analysis, GENIE3 for method comparison,
   or `diy` for explicit regressor settings. See [algorithms](#resource-1a85c2f5be6d8b1b).
4. Run a small subset first in the pinned environment, then scale worker counts to
   available memory. Keep the `if __name__ == "__main__":` guard in process-based scripts.
5. Inspect worker warnings and target coverage, save the full ranked network, and
   assess stability across seeds and resampled observations before prioritizing edges.

## Run the bundled wrapper

From this skill directory, with a TSV containing gene headers and numeric rows:

```bash
.venv-arboreto/bin/python scripts/basic_grn_inference.py expression_data.tsv network.tsv \
  --tf-file tfs.txt --seed 777 --workers 2 --limit 5000
```

Add `--index-col 0` only if the first column contains cell/sample identifiers.
The wrapper rejects duplicate headers before pandas can rename them, nonnumeric
or nonfinite values, empty TF overlap, invalid limits, and wholly empty results.
It reports TF overlap and uses a fresh bounded Dask client that closes on error.
The default is one worker; increase it after a successful pilot. Without a TF
file, **all genes** are candidate regulators, even though the output column is
named `TF`.

Output is a headerless TSV in `TF`, `target`, `importance` order. For downstream
consumers that require column headers (including pySCENIC adjacency loading),
write a separate copy with `header=True` rather than assuming every tool accepts
the headerless upstream example format.

## Minimal Python example

This synthetic example checks execution and output structure; it is not a
biological benchmark. The same calls were tested with a 32-observation,
four-gene fixture.

```python
import dask
dask.config.set({"dataframe.query-planning": False})
import numpy as np
import pandas as pd
from arboreto.algo import grnboost2
from distributed import Client, LocalCluster

if __name__ == "__main__":
    rng = np.random.default_rng(123)
    values = rng.normal(size=(32, 4))
    values[:, 2] = 3 * values[:, 0] + rng.normal(scale=0.1, size=32)
    matrix = pd.DataFrame(values, columns=["TF1", "TF2", "G1", "G2"])
    with LocalCluster(n_workers=1, threads_per_worker=1,
                      dashboard_address=None) as cluster, Client(cluster) as client:
        network = grnboost2(expression_data=matrix, tf_names=["TF1", "TF2"],
                            seed=777, client_or_address=client)
    assert not network.empty
    assert not (network["TF"] == network["target"]).any()
    network.to_csv("network.tsv", sep="\t", index=False, header=False)
```

For real DataFrame, ndarray, CSC, and AnnData input conventions, read
[basic inference](#resource-4f4e94b16af406da).

## Interpret and validate output

| Column | Meaning |
| --- | --- |
| `TF` | Candidate predictor gene, restricted only if a TF list was supplied |
| `target` | Gene whose expression was predicted |
| `importance` | Nonnegative feature importance used to rank candidate links |

Results are sorted by decreasing importance; zero-importance links are omitted.
GRNBoost2 rescales feature importance by the fitted number of trees, so its
scores can exceed 1 and are not on the same scale as GENIE3. There is no universal
`importance > 0.5` confidence cutoff. `limit=N` keeps the top N links globally;
it does not limit target regressions or return N links per target.

For consensus, define a per-run selection rule first, then count the fraction of
**all runs** retaining each TF-target pair. An edge missing from a run is not an
observed score to average only over present rows. Archive individual networks,
seeds, package versions, filters, and identifier lists. Match preprocessing,
sample sizes and gene sets across conditions; differences in scores alone do not
establish differential regulation. Use independent motif, binding or perturbation
evidence to assess candidates. Agreement between GRNBoost2 and GENIE3 is method
sensitivity analysis, not independent biological validation.

Upstream retries target-level regression failures and can return empty target
results after warnings. A nonempty overall network does not prove every target
fit succeeded. Check logs and expected target coverage; absence of an edge may
reflect zero importance, filtering, missing predictors, or a failed regression.

## pySCENIC boundary

Arboreto supplies the adjacency inference stage; motif pruning/regulon definition
and AUCell are separate downstream steps. pySCENIC supplies the separate
`arboreto_with_multiprocessing.py` utility to run inference without Dask. Do not
assume `pyscenic grn` automatically uses that utility: the reviewed CLI still
calls Arboreto with a Dask client. Its `custom_multiprocessing` default concerns
`ctx` pruning. Downstream pySCENIC execution was not tested in this refresh.

## Troubleshooting

- **`Must supply at least one delayed object`**: check the installed release and
  Dask backend first; this can be PyPI 0.1.6's empty metadata graph even with valid input.
- **Sparse `.A` error or repeated empty targets**: use the tested SciPy pin and
  `scipy.sparse.csc_matrix`, not a newer sparse array type.
- **Import error with very old Dask**: Dask 2023.12.1 failed on Python 3.11.11's
  `inspect` behavior during review; do not mix arbitrary old and new components.
- **Cancelled futures on repeat runs**: use a fresh client/cluster per run when
  reusing scattered inputs triggers this error; a repeated in-process client
  probe hit it during review, while separate process clients passed.
- **Memory pressure**: reduce worker count, restrict regulators, and estimate
  dense matrix plus per-worker TF copies before scaling. A cluster does not make
  the client-side expression matrix out-of-core.

## Sources and review scope

Reviewed 2026-09-30: [PyPI release](https://pypi.org/project/arboreto/0.1.6/),
[official guide](https://arboreto.readthedocs.io/en/latest/userguide.html),
[algorithm source](https://github.com/aertslab/arboreto/blob/master/arboreto/algo.py),
[core source](https://github.com/aertslab/arboreto/blob/master/arboreto/core.py),
[Dask 2024.7.1 backend selection](https://github.com/dask/dask/blob/2024.7.1/dask/dataframe/__init__.py),
[SciPy 1.14 removals](https://docs.scipy.org/doc/scipy/release/1.14.0-notes.html), and
[pySCENIC CLI](https://github.com/aertslab/pySCENIC/blob/master/src/pyscenic/cli/pyscenic.py).
Local synthetic runs verify mechanics only. Remote scheduling, large biological
datasets, Windows/Linux, and pySCENIC downstream analysis remain untested.
There are no hosted service endpoints, authentication, or pagination in this skill.


## Runtime notes

### Environment and dependencies

Requires the isolated Python 3.11 compatibility stack below, including Arboreto, Dask/distributed, NumPy, pandas, scikit-learn and SciPy. Network access is needed for installation, not local inference. No credentials required.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/algorithms.md`](#resource-1a85c2f5be6d8b1b)
- [`references/basic_inference.md`](#resource-4f4e94b16af406da)
- [`references/distributed_computing.md`](#resource-1b2d56f222e79beb)
- [`scripts/basic_grn_inference.py`](#resource-52b15df86f5b4f1c)

<a id="resource-1a85c2f5be6d8b1b"></a>

### `references/algorithms.md`

<!-- embedded-resource: {"path":"references/algorithms.md","encoding":"utf-8","bytes":4411,"sha256":"4fe3e34ac04d1a01017c5beb0a36626785aa99910baafa13d08cc3d49a4a5f15"} -->
````markdown
# GRN inference algorithms

Use the pinned runtime and pre-import Dask configuration in `SKILL.md`. Calls
below assume prepared inputs and a managed `client`; wrap process creation and
inference in a main guard. Signatures were checked against PyPI 0.1.6 and current
[upstream algorithm source](https://github.com/aertslab/arboreto/blob/master/arboreto/algo.py).

## Choose the estimator

| Property | GRNBoost2 | GENIE3 |
| --- | --- | --- |
| Regressor | Stochastic gradient boosting | Random forest |
| Typical purpose | Efficient initial analysis of large matrices | Method comparison or published GENIE3 reproduction |
| Default maximum trees | 5000, often stopped earlier | 1000 |
| Early stopping | Out-of-bag improvement window | None |
| Score scale | Feature importance multiplied by fitted tree count | Normalized tree feature importance |

Both fit a regression for each target, exclude that target from its predictors,
and emit positive-importance TF-target pairs. GRNBoost2 is not restricted to
one-level decision stumps: its default kwargs leave scikit-learn's tree depth
default in effect. GENIE3 uses one random forest per target, not an ensemble of
random forests. Timing depends on observations, targets, candidate TFs, tree
settings, and workers; there is no fixed 10,000-observation applicability cutoff.

Agreement between algorithms measures sensitivity to estimator choice. It does
not independently validate regulatory causality. Scores across algorithms should
not be compared with one shared numerical threshold.

## Public signatures

```python
grnboost2(expression_data, gene_names=None, tf_names="all",
          client_or_address="local", early_stop_window_length=25,
          limit=None, seed=None, verbose=False)

genie3(expression_data, gene_names=None, tf_names="all",
       client_or_address="local", limit=None, seed=None, verbose=False)
```

- `gene_names`: required for ndarray/CSC input; ignored in favor of DataFrame columns.
- `tf_names`: list of predictor names, or `None`/`"all"` for all genes.
- `client_or_address`: existing `distributed.Client`, scheduler address, or
  `None`/`"local"` to create a local cluster. Existing clients remain caller-owned.
- `limit`: top N links globally. Choose a positive integer or `None`.
- `seed`: regressor seed; record it and all dependency versions.
- `early_stop_window_length`: positive window size for mean out-of-bag improvement;
  this is not a held-out experimental validation set.

```python
from arboreto.algo import grnboost2, genie3

network = grnboost2(expression_data=expression_matrix, tf_names=tf_names,
                    seed=42, limit=5000, client_or_address=client)
# Prefer a fresh managed client for each run if repeated runs cancel futures.
comparison = genie3(expression_data=expression_matrix, tf_names=tf_names,
                     seed=42, client_or_address=other_client)
```

## Explicit estimator settings

`grnboost2` and `genie3` do not accept arbitrary scikit-learn kwargs. Use `diy`
with `regressor_type="GBM"`, `"RF"`, or `"ET"` and a parameter dictionary:

```python
from arboreto.algo import diy
from arboreto.core import SGBM_KWARGS, RF_KWARGS

custom_gbm = diy(
    expression_data=expression_matrix,
    regressor_type="GBM",
    regressor_kwargs={**SGBM_KWARGS, "n_estimators": 100,
                      "max_depth": 5, "learning_rate": 0.1},
    tf_names=tf_names, seed=42, client_or_address=client,
)
custom_rf = diy(
    expression_data=expression_matrix,
    regressor_type="RF",
    regressor_kwargs={**RF_KWARGS, "n_estimators": 1000, "max_features": "sqrt"},
    tf_names=tf_names, seed=42, client_or_address=other_client,
)
```

Both custom profiles ran on the synthetic fixture. ExtraTrees is source-verified
but was not separately executed. Copy default dictionaries before overriding;
do not mutate module globals. An XGBoost helper exists in core source, but
XGBoost is not an implemented supported estimator here.

Arboreto uses scikit-learn's `GradientBoostingRegressor.fit(..., monitor=...)`
and `oob_improvement_`; the current official API still documents these, but the
executed compatibility matrix here is scikit-learn 1.5.2, not all newer releases.
See [current estimator API](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.GradientBoostingRegressor.html)
and [Arboreto core](https://github.com/aertslab/arboreto/blob/master/arboreto/core.py).

````

<a id="resource-4f4e94b16af406da"></a>

### `references/basic_inference.md`

<!-- embedded-resource: {"path":"references/basic_inference.md","encoding":"utf-8","bytes":5264,"sha256":"9a52ced456c30eb8ff8d59f0d3e1faa4446f7298aa56f83adeeeee18b974b7eb"} -->
````markdown
# Basic GRN inference

Use the exact environment and pre-import Dask configuration in `SKILL.md`.
All file/data examples below are illustrative adapters; the equivalent dense and
CSC API calls were executed on a synthetic fixture during the 2026-09-30 review.
Put inference calls inside a main guard when Dask creates worker processes.

## Data contract

Arboreto accepts a pandas DataFrame, dense two-dimensional NumPy array, or
`scipy.sparse.csc_matrix`. Rows are observations and columns are genes in all
three cases. For arrays/matrices, `gene_names` must match every column in order;
for DataFrames, Arboreto takes gene names from the columns.

- Use unique, nonempty gene identifiers in the same species and namespace as TFs.
- Remove sample labels, annotations, and other non-expression columns explicitly.
- Check finite numeric values, dimensions, TF overlap, and sufficient variation.
- Select and document the intended preprocessing upstream. Arboreto does not
  perform cell QC, normalize libraries, correct batches, or identify cell types.
- TF restriction limits predictors, not targets: every expression column is still
  modeled as a target, with self-prediction excluded.

```python
import numpy as np
import pandas as pd

# This example file has observation IDs in its first column.
expression_matrix = pd.read_csv("expression_data.tsv", sep="\t", index_col=0)
assert expression_matrix.columns.is_unique
assert expression_matrix.shape[0] >= 2 and expression_matrix.shape[1] >= 2
assert np.isfinite(expression_matrix.to_numpy(dtype=float)).all()
```

If there is no row-ID column, omit `index_col=0`; otherwise it would silently
remove the first gene. The bundled wrapper supports `--index-col 0` and checks
raw headers before pandas can suffix duplicate names.

## TF input

`arboreto.utils.load_tf_names(path)` reads one line per TF and strips whitespace;
it does not remove empty lines, deduplicate, or resolve identifiers. Normalize
those explicitly and report how many names overlap:

```python
from arboreto.utils import load_tf_names

requested = list(dict.fromkeys(tf for tf in load_tf_names("tfs.txt") if tf))
tf_names = [tf for tf in requested if tf in expression_matrix.columns]
if not tf_names:
    raise ValueError("No TFs match expression column names")
print(f"[OK] {len(tf_names)} of {len(requested)} TF names match")
```

Use a Python list, not a NumPy array, for `tf_names` (the upstream sentinel check
compares it to `'all'`). `None` or `'all'` uses every expression gene as a
candidate regulator. An empty list or a list with no overlap raises `ValueError`.
With only one matched TF, its own target fit has no remaining predictor and is
skipped with warnings; interpret target coverage accordingly.

## Dense and sparse adapters

These snippets assume an explicitly managed Dask `client`, loaded expression
matrix, and matching `tf_names`:

```python
from arboreto.algo import grnboost2
from scipy.sparse import csc_matrix

genes = expression_matrix.columns.tolist()
array = expression_matrix.to_numpy(dtype=float)
network = grnboost2(expression_data=array, gene_names=genes, tf_names=tf_names,
                    seed=777, client_or_address=client)

sparse_matrix = csc_matrix(array)
network_sparse = grnboost2(expression_data=sparse_matrix, gene_names=genes,
                           tf_names=tf_names, seed=777, client_or_address=client)
```

Converting an already-dense array to CSC is only an input-format example; it does
not avoid the initial dense allocation. Load large sparse data as sparse and
preserve it. Use `csc_matrix`, not `csc_array`; retain the SciPy compatibility pin
because Arboreto converts each sparse target using `.A`.

For AnnData, verify that `.X` or the selected layer contains the intended
normalized expression. This adapter avoids densifying the full matrix:

```python
from scipy import sparse

values = adata.layers["log_normalized"]  # choose an existing, documented layer
names = adata.var_names.tolist()
assert len(names) == len(set(names))
expression = sparse.csc_matrix(values) if sparse.issparse(values) else values
network = grnboost2(expression_data=expression, gene_names=names,
                    tf_names=tf_names, seed=777, client_or_address=client)
```

`adata.to_df()` produces a dense DataFrame even for sparse `.X`; use it only when
that allocation fits in memory. AnnData integration is illustrative, not a
separately executed dependency in this skill's tests.

## Output and selection

```python
# Upstream example convention: no header.
network.to_csv("network.tsv", sep="\t", index=False, header=False)
loaded = pd.read_csv("network.tsv", sep="\t", header=None,
                     names=["TF", "target", "importance"])

# For a downstream tool expecting named columns, write a separate headered file.
network.to_csv("adjacencies.tsv", sep="\t", index=False)

# Exploratory ranking: top 10 links per target, not a confidence threshold.
per_target = network.sort_values("importance", ascending=False).groupby("target").head(10)
```

`limit=5000` limits the global ranked output; it does not reduce the number of
models fitted. Neither a top-N rule nor an importance threshold is a significance
test. Scores do not encode activation/repression or direct causal effects.

````

<a id="resource-1b2d56f222e79beb"></a>

### `references/distributed_computing.md`

<!-- embedded-resource: {"path":"references/distributed_computing.md","encoding":"utf-8","bytes":5019,"sha256":"e2cc1724aeb569cf3725b25e576e61f1baf962bffa170282387aebd7753e8476"} -->
````markdown
# Dask execution and compatibility

## Released package versus repository source

As reviewed 2026-09-30, PyPI Arboreto 0.1.6 constructs a metadata dataframe from
an empty list even when metadata were not requested. Dask's newer dataframe
backend rejects this with `TypeError: Must supply at least one delayed object`.
Current Arboreto GitHub source moves that construction under `include_meta`,
but the wheel remains 0.1.6. Installing the wheel does not include that source fix.

Use the exact Python 3.11 dependency recipe in `SKILL.md`, and execute this
before importing Arboreto or `dask.dataframe`:

```python
import dask
dask.config.set({"dataframe.query-planning": False})
```

That switch selects the legacy backend retained by the tested Dask 2024.7.1.
It is not a workaround for every current Dask release; newer versions no longer
provide the legacy backend. Restart kernels that imported the backend too early.
Dask and distributed must be the same pinned release on client, scheduler, and
workers. Preserve SciPy 1.13.1 for sparse `.A` handling in the released package.

An older Python 3.10.20 environment with Dask/distributed 2023.12.1, NumPy 1.26.4,
pandas 1.5.3, scikit-learn 1.3.2, and SciPy 1.11.4 also passed the synthetic
profiles. The same old Dask stack failed to import on Python 3.11.11. This is
why the main recipe specifies an entire tested stack instead of loose bounds.

## Bounded local workers

Illustrative real-data adapter; one-worker dense/sparse synthetic inference and
the wrapper were executed with this context-manager pattern:

```python
import dask
dask.config.set({"dataframe.query-planning": False})
from distributed import LocalCluster, Client
from arboreto.algo import grnboost2
import pandas as pd

if __name__ == "__main__":
    expression = pd.read_csv("expression.tsv", sep="\t", index_col=0)
    with LocalCluster(n_workers=2, threads_per_worker=1,
                      memory_limit="2GB", dashboard_address=None) as cluster:
        with Client(cluster) as client:
            network = grnboost2(expression_data=expression, tf_names=["TF1", "TF2"],
                                client_or_address=client, seed=777)
    network.to_csv("network.tsv", sep="\t", index=False, header=False)
```

The memory limit is per worker, not for the whole job. Measure a pilot before
choosing worker count: Arboreto scatters the TF matrix to every worker and the
full expression matrix still resides on the client. A dense DataFrame is
converted to NumPy internally; it has no inherent distributed-storage advantage.
CSC can preserve sparse inputs, but regressions and target conversions still
allocate memory. A shared filesystem is not inherently required when the client
loads and scatters all inputs.

The default Arboreto `"local"` path uses Dask's automatic worker configuration,
not a promise to use every physical core. Explicit workers make the resource
budget clear. Context managers close resources on exceptions; a supplied client
is not closed by Arboreto. Reusing a client is supported upstream, but a repeated
in-process-client probe here cancelled a future after its first run. Use a fresh
client/cluster per run if this occurs; separate process clients passed all probes.

## Remote scheduler (illustrative; not executed)

Use the same environment/backend configuration on all nodes. These are the
current Dask CLI command forms; replace `scheduler.example` with your own trusted
scheduler hostname:

```bash
# Head node
DASK_DATAFRAME__QUERY_PLANNING=False dask scheduler

# Worker node: four worker processes, one thread each, 4 GB each
DASK_DATAFRAME__QUERY_PLANNING=False dask worker tcp://scheduler.example:8786 \
  --nworkers 4 --nthreads 1 --memory-limit 4GB
```

`--nprocs` is stale; current workers use `--nworkers`. Avoid shell comments after
continuation backslashes. `Client("tcp://scheduler.example:8786")` can be passed
as `client_or_address` inside a context manager, after the pre-import backend
configuration. TCP scheduler/worker connections are executable-code trust
boundaries: use a trusted network and the deployment's configured TLS/auth setup.

For a dashboard, enable it deliberately and inspect `client.dashboard_link`;
`Client()` does not guarantee that a URL will be printed. Restrict dashboard
exposure according to the deployment. Monitor worker restarts, spill, client
memory, and target-level retry warnings before interpreting missing links.

## Verified sources

- [Arboreto user guide](https://arboreto.readthedocs.io/en/latest/userguide.html)
- [Current Arboreto graph construction](https://github.com/aertslab/arboreto/blob/master/arboreto/core.py)
- [Dask 2024.7.1 backend selection](https://github.com/dask/dask/blob/2024.7.1/dask/dataframe/__init__.py)
- [Current Dask from_delayed](https://github.com/dask/dask/blob/main/dask/dataframe/dask_expr/io/_delayed.py)
- [Dask command line](https://docs.dask.org/en/stable/deploying-cli.html)
- [SciPy 1.14 removals](https://docs.scipy.org/doc/scipy/release/1.14.0-notes.html)

````

<a id="resource-52b15df86f5b4f1c"></a>

### `scripts/basic_grn_inference.py`

<!-- embedded-resource: {"path":"scripts/basic_grn_inference.py","encoding":"utf-8","bytes":5033,"sha256":"830a0e474a83d7f8fe5acd465d75b0ca5eed49858dd8cbedd34113222fea7944"} -->
````python
#!/usr/bin/env python3
"""Infer candidate TF-target associations from a observations-by-genes TSV.

Use the exact compatibility environment in SKILL.md. The output is headerless
TF, target, importance TSV; scores do not establish causal regulation.
"""

import argparse
import csv
from importlib.metadata import version

import numpy as np
import pandas as pd


def load_expression(expression_file, index_col=None):
    """Read numeric data without silently renaming duplicate gene identifiers."""
    with open(expression_file, encoding="utf-8-sig", newline="") as handle:
        header = next(csv.reader(handle, delimiter="\t"), [])
    if index_col is not None:
        if not 0 <= index_col < len(header):
            raise ValueError("index_col must identify a column in the input file")
        header = header[:index_col] + header[index_col + 1:]
    if not header or any(not name.strip() for name in header):
        raise ValueError("Gene names must be nonempty; use --index-col 0 for row IDs")
    if len(header) != len(set(header)):
        raise ValueError("Duplicate gene names: resolve identifiers before inference")
    frame = pd.read_csv(expression_file, sep="\t", index_col=index_col)
    if frame.shape[0] < 2 or frame.shape[1] < 2:
        raise ValueError("At least two observations and two genes are required")
    try:
        frame = frame.apply(pd.to_numeric, errors="raise")
    except (TypeError, ValueError) as exc:
        raise ValueError("Expression must be numeric; use --index-col 0 for row IDs") from exc
    if not np.isfinite(frame.to_numpy()).all():
        raise ValueError("Expression contains missing or nonfinite values")
    return frame


def infer_network(expression_data, tf_names, seed, limit, workers):
    """Use a fresh bounded client; keep legacy Dask configuration explicit."""
    import dask

    # PyPI Arboreto 0.1.6 creates an empty metadata graph. This tested Dask
    # release still offers the legacy backend that accepts that graph.
    if version("dask") == "2024.7.1":
        dask.config.set({"dataframe.query-planning": False})
    from arboreto.algo import grnboost2
    from distributed import Client, LocalCluster

    with LocalCluster(
        n_workers=workers, threads_per_worker=1, dashboard_address=None
    ) as cluster, Client(cluster) as client:
        return grnboost2(
            expression_data=expression_data, tf_names=tf_names, seed=seed,
            limit=limit, client_or_address=client, verbose=True,
        )


def run_grn_inference(expression_file, output_file, tf_file=None, seed=777,
                      limit=None, index_col=None, workers=1):
    """Validate inputs, infer candidates, and write a headerless adjacency TSV."""
    if limit is not None and limit <= 0:
        raise ValueError("limit must be a positive integer")
    if workers <= 0:
        raise ValueError("workers must be a positive integer")
    expression_data = load_expression(expression_file, index_col=index_col)
    print(f"[OK] Loaded {expression_data.shape[0]} observations x {expression_data.shape[1]} genes")
    tf_names = "all"
    if tf_file:
        with open(tf_file, encoding="utf-8") as handle:
            requested = list(dict.fromkeys(line.strip() for line in handle if line.strip()))
        tf_names = [name for name in requested if name in expression_data.columns]
        if not tf_names:
            raise ValueError("TF file has no names matching the expression genes")
        print(f"[OK] Matched {len(tf_names)} of {len(requested)} TF names")
    else:
        print("[OK] All genes are candidate regulators; the TF column is not restricted to known TFs")
    network = infer_network(expression_data, tf_names, seed, limit, workers)
    if network.empty:
        raise RuntimeError("Inference returned no links; inspect worker warnings and input variation")
    if not np.isfinite(network["importance"]).all():
        raise RuntimeError("Inference returned nonfinite importance scores")
    network.to_csv(output_file, sep="\t", index=False, header=False)
    print(f"[OK] Saved {len(network)} candidate links to {output_file}")
    print(network.head(10).to_string(index=False))
    return network


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expression_file", help="Numeric TSV: observations in rows, genes in columns")
    parser.add_argument("output_file", help="Headerless TF, target, importance TSV")
    parser.add_argument("--tf-file", help="TF names, one per line")
    parser.add_argument("--seed", type=int, default=777, help="Regressor seed (default: 777)")
    parser.add_argument("--limit", type=int, help="Return the top N links globally; positive integer")
    parser.add_argument("--index-col", type=int, help="Zero-based row identifier column, typically 0")
    parser.add_argument("--workers", type=int, default=1, help="Local worker processes (default: 1)")
    args = parser.parse_args()
    run_grn_inference(**vars(args))


if __name__ == "__main__":
    main()

````
