---
name: cheminformatics-pytdc
description: "Provides Therapeutics Data Commons workflows through PyTDC for registry discovery, dataset access, task-aware splits, evaluator metrics, benchmark groups, and bounded molecular-oracle scoring. Use when working with TDC therapeutic ML datasets or benchmarks."
relations: "bioinformatics-depmap, bioinformatics-mageck, cheminformatics-deepchem, cheminformatics-rdkit, cheminformatics-torchdrug, clinical-research-clinical-decision-support, clinical-research-pkpd-modeling, regulatory-analytical-method-validation, systems-biology-pathway-enrichment"
metadata:
  category: "cheminformatics"
  display-name: "PyTDC (Therapeutics Data Commons)"
  source-file: "cheminformatics/cheminformatics-pytdc.md"
  updated: "2026-10-20"
  color: "#BE123C"
  vibe: "Provides Therapeutics Data Commons workflows through PyTDC for registry discovery, dataset access, task-aware splits, evaluator metrics, benchmark groups, and bounded molecular-oracle scoring."
---

# PyTDC (Therapeutics Data Commons)

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize cheminformatics-pytdc --output /tmp/cheminformatics-pytdc-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Use the official `PyTDC` distribution (`import tdc`) to discover therapeutic ML
tasks, load approved datasets, apply task-appropriate splits, evaluate predictions,
and work with curated benchmark groups. Prefer package metadata over copied dataset
lists, and plan network/storage effects before constructing any loader.

## Verified snapshot

- Research date: **2026-10-01**
- PyPI stable: **PyTDC 1.1.15**, released 2025-03-31
- Package/source repository: `mims-harvard/TDC`
- Code license: MIT
- PyPI supplies only a source distribution and declares no `Requires-Python`
- The dependency graph makes **CPython 3.11** the reproducible target used here:
  `cellxgene-census==1.15.0` excludes Python 3.12, and PyTDC's constrained
  RDKit release has no CPython 3.13 wheel
- PyTDC imports deprecated `pkg_resources` at runtime. Setuptools 82 removed that
  module; pin the verified compatibility release **setuptools 80.9.0**.
- `tdc.readthedocs.io` still identifies itself as TDC 0.4.1; use it as API
  cross-reference, not as release-version evidence
- Upstream publishes no GitHub tags/releases or maintained changelog. Treat
  undocumented migration claims as uncertainty and verify against the installed
  1.1.15 source/metadata.

See [references/sources.md](#resource-d7a433b4d70f9913) for dated evidence and known
documentation conflicts.

## Installation

Use an isolated CPython 3.11 environment and pin the reviewed snapshot:

```bash
uv venv --python 3.11 .venv-pytdc
uv pip install --dry-run --python .venv-pytdc/bin/python \
  "setuptools==80.9.0" "PyTDC==1.1.15"
uv pip install --python .venv-pytdc/bin/python \
  "setuptools==80.9.0" "PyTDC==1.1.15"
```

The current macOS ARM64 test resolution installed 128 packages, including large
scientific/ML dependencies, so the environment itself can transfer and occupy
hundreds of megabytes before any dataset is downloaded. Review the dry run and
available disk first. The direct pins identify the reviewed API snapshot; generate
a platform-specific `uv.lock` in the user's project when every transitive version
must also be frozen.

For an ephemeral command:

```bash
uv run --no-project --isolated --python 3.11 \
  --with "setuptools==80.9.0" --with "PyTDC==1.1.15" \
  python scripts/discover_metadata.py --kind tasks
```

To check for a newer release, inspect the PyPI release history at
<https://pypi.org/project/pytdc/>. Before changing the pin, compare its source
distribution, dependencies, official repository, task registries, and smoke tests;
do not silently substitute the separate `pytdc-nextml` package.

## Non-negotiable data and network policy

1. **Discover first.** Reading `tdc.metadata` or using
   `scripts/discover_metadata.py` does not instantiate a loader or download data.
2. **Plan second.** Record the exact task/dataset, official task page, license,
   expected size, cache directory, split, metric, and reproducibility seed.
3. **Confirm the authorized scope before downloading.** Loader constructors fetch missing data.
   Some datasets and benchmark-group archives are large; model-backed oracles can
   fetch checkpoints; remote/docking oracles can transmit molecular structures.
4. **Execute within that scope.** In bundled CLIs, `--execute` acknowledges
   execution and `--download` is additionally required for MolGen corpora or
   supported oracle checkpoints.
5. **Keep outputs bounded.** Emit counts, schema, and small previews rather than
   full datasets, sequences, prediction arrays, or molecule corpora.

### Cache and cost behavior

- Ordinary loaders default to `path="./data"` and save files beneath that path.
  The bundled scripts instead default to explicit `.pytdc-*` directories.
- Core downloads use Harvard Dataverse file endpoints when a local filename is
  absent. Newer resource classes may use other upstream services.
- `admet_group(path=...)` and other benchmark-group constructors download and
  extract the group archive when `<path>/<group>` is absent.
- Download-backed `Oracle(...)` construction uses `./oracle` internally. The
  bundled oracle CLI changes into a safe runtime directory before approved calls.
- PyTDC 1.1.15 does not provide a universal cache quota, eviction policy, or
  dataset-wide checksum manifest. Use `scripts/cache_audit.py` and manage disk
  retention explicitly.
- Network transfer, local storage, decompression, parsing, feature generation,
  docking, and external service calls can all incur time or monetary cost.

The PyTDC **code** is MIT. Dataset/task licenses are heterogeneous: official task
pages include per-dataset terms ranging from Creative Commons licenses to
non-commercial restrictions or “Not Specified.” Verify the exact dataset's page and
original source terms before download, redistribution, publication, or commercial
use. Cite both TDC and the original dataset.

## Start with metadata-only discovery

From this skill directory:

```bash
uv run --no-project --isolated --python 3.11 --with "setuptools==80.9.0" --with "PyTDC==1.1.15" \
  python scripts/discover_metadata.py --kind datasets --task ADME --limit 50

uv run --no-project --isolated --python 3.11 --with "setuptools==80.9.0" --with "PyTDC==1.1.15" \
  python scripts/discover_metadata.py --kind benchmarks --limit 50

uv run --no-project --isolated --python 3.11 --with "setuptools==80.9.0" --with "PyTDC==1.1.15" \
  python scripts/discover_metadata.py --kind evaluators --limit 100
```

The package API is also metadata-only:

```python
from tdc.utils import retrieve_dataset_names, retrieve_benchmark_names

adme_names = retrieve_dataset_names("ADME")
admet_benchmarks = retrieve_benchmark_names("admet_group")
```

Use exact returned names. PyTDC performs fuzzy matching internally, but explicit
matching avoids silently selecting the wrong dataset/oracle.

## Dataset workflow

Plan a split without downloading:

```bash
uv run --no-project --isolated --python 3.11 --with "setuptools==80.9.0" --with "PyTDC==1.1.15" \
  python scripts/load_and_split_data.py \
  --task ADME --dataset Caco2_Wang --method scaffold \
  --seed 42 --data-dir .pytdc-data
```

After the user approves the dataset, license, transfer, and storage:

```bash
uv run --no-project --isolated --python 3.11 --with "setuptools==80.9.0" --with "PyTDC==1.1.15" \
  python scripts/load_and_split_data.py \
  --task ADME --dataset Caco2_Wang --method scaffold \
  --seed 42 --data-dir .pytdc-data --execute
```

Verified public import patterns include:

```python
from tdc.single_pred import ADME, Tox
from tdc.multi_pred import DDI, DTI
from tdc.generation import MolGen, Reaction, RetroSyn
```

Constructors perform data access, so do not run them before approval:

```python
data = ADME(name="Caco2_Wang", path=".pytdc-data")
frame = data.get_data(format="df")
split = data.get_split(
    method="scaffold",
    seed=42,
    frac=[0.7, 0.1, 0.2],
)
# split keys are: train, valid, test
```

For multi-label data, discover `retrieve_label_name_list("tox21")` and supply
`--label-name NR-AR` (or the selected exact target) to the loader helper.
Read [references/datasets.md](#resource-250539dfc45ecd13) before choosing a task or
dataset. The PrimeKG resource has a different artifact and a lossy `to_nx()`
conversion; inspect the resource caveat there before building a graph.

## Split selection without overclaiming leakage control

- `random`: default for loaders; default seed 42 and fractions 0.7/0.1/0.2.
- `scaffold`: documented generic support for molecule-based ADME, Tox, and HTS.
  PyTDC groups RDKit Bemis–Murcko scaffold strings (chirality disabled), but that
  does **not** prove absence of analog, duplicate, label, temporal, or provenance
  leakage.
- `cold_split`: multi-instance API. Pass exact dataframe columns, for example
  `method="cold_split", column_name=["Drug", "Target"]`. Multi-column splitting can
  discard cross-partition rows and need not preserve requested row fractions.
- `combination`: built-in DrugSyn combination split.
- `time`: pair-loader API requiring `time_column`; the verified built-in case is
  `BindingDB_Patent` with its `Year` column. The API spelling is `time`, not
  `temporal`.

Do not use undocumented `cold_drug_target`, `temporal`, or `stratified=True`
examples. For every split, record PyTDC version, parameters, row counts, and exact
entity overlap audits. PyTDC 1.1.15's random splitter uses the supplied seed for
test sampling but a fixed `random_state=1` for validation sampling; do not describe
all partitions as independently varying with the seed.

Detailed semantics and caveats are in
[references/utilities.md](#resource-6c40f572e5cc894e).

## Evaluators

Use exact names from the installed evaluator registry:

```python
from tdc import Evaluator

mae = Evaluator(name="MAE")(y_true, y_pred)
auroc = Evaluator(name="ROC-AUC")(y_true_binary, predicted_scores)
pcc = Evaluator(name="PCC")(y_true, y_pred)
```

`PCC` is the registered Pearson-correlation name; `Pearson` is not. Multi-class
registry names are `micro-f1`, `macro-f1`, and `kappa`. Thresholded binary metrics
default to 0.5. `PR@K` and `RP@K` also default to 0.5 through `Evaluator`; pass
`threshold=0.9` explicitly for a target of 90%. `pr-auc` is average precision.
`kl_divergence` is a higher-is-better transformed similarity score; FCD direction
depends on its backend in this release (see the utilities reference). Metric direction and input shape are metric-specific; use the
official task/benchmark metric rather than choosing from task type alone.

## Benchmark groups

Use specialized classes. Top-level `from tdc import BenchmarkGroup` is retained
only as a deprecated compatibility path in 1.1.15.

```python
from tdc.benchmark_group import admet_group

# Run only after approval: construction may download the group archive.
group = admet_group(path=".pytdc-benchmarks")
benchmark = group.get("Caco2_Wang")
train_val = benchmark["train_val"]
test = benchmark["test"]
train, valid = group.get_train_valid_split(
    seed=1,
    benchmark=benchmark["name"],
    split_type="default",
)
```

For one run, `group.evaluate({name: test_predictions})` returns metric results.
For leaderboard aggregation, pass a **list of at least five prediction
dictionaries** to `group.evaluate_many(...)`. These must represent independent
model runs, not five copies of one prediction vector. Preserve the exact test-row
order and identify each run’s training/split seed. Report the returned standard
deviation as run-to-run variability, not a confidence interval on generalization
performance. Do not index `group.get(...)` by seed, and do not derive dummy
predictions from test labels. See the [TDC leaderboard guide](https://tdcommons.ai/benchmark/overview/).

Use `scripts/benchmark_evaluation.py` to validate a bounded JSON prediction plan
before any group download. See [references/utilities.md](#resource-6c40f572e5cc894e)
for the exact JSON shape and API behavior.

## Molecular generation and oracles

PyTDC supplies molecule corpora, evaluators, and oracles; it does not train or
provide a generic molecule generator in the core workflow. Discover current names:

```bash
uv run --no-project --isolated --python 3.11 --with "setuptools==80.9.0" --with "PyTDC==1.1.15" \
  python scripts/discover_metadata.py --kind oracles --limit 100
```

Plan bounded local QED scoring:

```bash
uv run --no-project --isolated --python 3.11 --with "setuptools==80.9.0" --with "PyTDC==1.1.15" \
  python scripts/molecular_generation.py score --oracle QED --smiles CCO
```

Add `--execute` only after review. LogP and SA call the downloadable `fpscores`
artifact in 1.1.15; they and DRD2/GSK3B/JNK3/CYP3A4_Veith also require
`--download`. The helper intentionally refuses remote services, docking,
distribution, and composite oracles. It preserves input order, flags invalid/empty structures with a null score, and
never assumes score direction.

Read [references/oracles.md](#resource-d894da08425f31fc) before any oracle call.

## Bundled resources

### Scripts

- `scripts/discover_metadata.py` — download-free package registry discovery
- `scripts/load_and_split_data.py` — task-aware split plan/explicit execution
- `scripts/benchmark_evaluation.py` — prediction validation and explicit evaluation
- `scripts/molecular_generation.py` — bounded local/checkpoint scoring and MolGen plan
- `scripts/cache_audit.py` — read-only bounded cache manifest

Every CLI uses lazy optional imports, safe relative output/cache paths, JSON
summaries, bounded output, and no implicit dataset/model download.

### References

- [references/datasets.md](#resource-250539dfc45ecd13) — task discovery, data access,
  cache behavior, and licensing
- [references/utilities.md](#resource-6c40f572e5cc894e) — splits, evaluators, and
  benchmark-group APIs
- [references/oracles.md](#resource-d894da08425f31fc) — oracle categories, side effects,
  and safe execution
- [references/sources.md](#resource-d7a433b4d70f9913) — dated authoritative sources and
  unresolved upstream gaps


## Runtime notes

### Environment and dependencies

Requires uv, CPython 3.11, PyTDC 1.1.15, and setuptools 80.9.0 for its legacy pkg_resources runtime import. Network access and disk space are needed for dataset, benchmark, and checkpoint downloads; optional oracles require their service or docking dependencies.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/datasets.md`](#resource-250539dfc45ecd13)
- [`references/oracles.md`](#resource-d894da08425f31fc)
- [`references/sources.md`](#resource-d7a433b4d70f9913)
- [`references/utilities.md`](#resource-6c40f572e5cc894e)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/benchmark_evaluation.py`](#resource-2b5d125e5ad473c9)
- [`scripts/cache_audit.py`](#resource-5cf510b7a762f215)
- [`scripts/discover_metadata.py`](#resource-4764ff324ffc8312)
- [`scripts/load_and_split_data.py`](#resource-e76a4e9bffc8c968)
- [`scripts/molecular_generation.py`](#resource-d14b6b252c4d06c0)

<a id="resource-250539dfc45ecd13"></a>

### `references/datasets.md`

<!-- embedded-resource: {"path":"references/datasets.md","encoding":"utf-8","bytes":10263,"sha256":"a056e9e0cd4ce0d29f21f66c01bd76e6dc9f0ffcd0dcfebcea9756d84cdbda9f"} -->
````markdown
# PyTDC datasets and data access

This reference targets the **PyTDC 1.1.15** source distribution, verified
2026-10-01. Dataset registries evolve independently of this skill, so query the
installed package instead of copying a historical catalog.

## Discovery is not download

`tdc.metadata` contains static Python registries. Reading them does not construct a
loader, contact Harvard Dataverse, or download a dataset:

```bash
uv run --no-project --isolated --python 3.11 --with "setuptools==80.9.0" --with "PyTDC==1.1.15" \
  python scripts/discover_metadata.py --kind tasks --limit 100

uv run --no-project --isolated --python 3.11 --with "setuptools==80.9.0" --with "PyTDC==1.1.15" \
  python scripts/discover_metadata.py --kind datasets --task DTI --limit 100
```

The package helper is also metadata-only:

```python
from tdc.utils import retrieve_dataset_names

# Task key is exact and case-sensitive in PyTDC 1.1.15.
names = retrieve_dataset_names("ADME")
```

`retrieve_dataset_names` returns normalized package identifiers, usually lowercase.
Pass an exact returned name to scripts. Although constructors support fuzzy
matching, fuzzy selection can hide a typo or select an unintended resource.

## Public task imports in 1.1.15

These names come from the stable source distribution's public `__init__.py` files,
not from older prose catalogs.

### Single-instance prediction

```python
from tdc.single_pred import (
    ADME,
    CRISPROutcome,
    Develop,
    Epitope,
    HTS,
    Paratope,
    QM,
    Tox,
    Yields,
)
```

### Multi-instance prediction

```python
from tdc.multi_pred import (
    AntibodyAff,
    Catalyst,
    DDI,
    DrugRes,
    DrugSyn,
    DTI,
    GDA,
    MTI,
    PeptideMHC,
    PPI,
    PerturbOutcome,
    ProteinPeptide,
    TCREpitopeBinding,
    TrialOutcome,
)
```

Some new task classes and resource APIs do not share the ordinary
download-to-DataFrame contract. Confirm that a task appears both in public imports
and `metadata.dataset_names` before using the generic loader CLI.

### Generation

```python
from tdc.generation import MolGen, Reaction, RetroSyn, SBDD
```

The 1.1.15 registry exposes ordinary MolGen corpora under `MolGen`, paired reaction
data under `Reaction`/`RetroSyn`, and structure-based resources under the lowercase
`sbdd` key. The bundled generic loader supports the verified ordinary
MolGen/Reaction/RetroSyn paths; use specialized upstream documentation for SBDD.

## What causes a download

Ordinary constructor calls immediately invoke a load wrapper:

```python
from tdc.single_pred import ADME

# Potential network and disk write if the exact local file is absent.
data = ADME(name="caco2_wang", path=".pytdc-data")
```

For core datasets, PyTDC 1.1.15:

1. normalizes the requested name against the task registry;
2. checks for a task-specific filename beneath `path`;
3. if absent, requests a Harvard Dataverse file endpoint;
4. streams the response to that path;
5. parses the local tab/CSV/XLSX/pickle/JSON/H5AD/archive format.

Many datasets are associated with the Harvard Dataverse collection
<https://doi.org/10.7910/DVN/21LKWG>. Newer resources may instead use CELLxGENE,
Hugging Face, or task-specific APIs; inspect the resource class before approval.

The core contract is a public HTTPS `GET` to
`https://dataverse.harvard.edu/api/access/datafile/{numeric_file_id}`. The release
registries supply file IDs; there is no request body, pagination, or API key in
this public-file path. The response is the file bytes (possibly after redirects),
not JSON. Restricted provider files would need a separate access workflow; the
core helper has no credential interface.

In 1.1.15 `dataverse_download` sets neither a timeout nor `raise_for_status`, writes
directly to the final filename, and verifies no checksum. HTTP error bodies or
interrupted transfers can therefore leave a cache file that future calls accept.
Check status/size/checksum against public file metadata when available and inspect
a suspect file before reusing it. Initial Python-HTTP metadata probes received 403; bounded curl probes then
returned public metadata for the three example datasets, three supported benchmark
groups, MOSES and PrimeKG. Separate 512-byte range responses confirmed the Caco2
and grouped PrimeKG headers. No full hosted dataset or archive was downloaded.

PyTDC checks for expected filenames, not a complete content-addressed cache with
documented checksums. An interrupted or stale local file may therefore need manual
review. Never delete or redownload a user's cache without confirmation.

## Cache locations

- Ordinary loader default: `./data`
- `MolGen`/`Reaction`/`RetroSyn` default: `./data`
- Generic `BenchmarkGroup` default: `./data`, then a normalized group subdirectory
- Download-backed oracle default: `./oracle`
- Bundled dataset CLI default: `.pytdc-data`
- Bundled benchmark CLI default: `.pytdc-benchmarks`
- Bundled MolGen CLI default: `.pytdc-molgen`
- Bundled oracle runtime default: `.pytdc-oracles` (upstream creates `oracle/`
  inside it for acknowledged checkpoints)

All bundled CLIs require relative paths inside the current workspace. They do not
overwrite JSON outputs unless `--force` is supplied.

Audit an existing directory without network access:

```bash
python scripts/cache_audit.py --cache-dir .pytdc-data --largest 20
```

The audit reports regular-file counts, total bytes, extensions, bounded largest
files, errors, and skipped symbolic links. It does not hash, modify, or upload data.

## Approval gate

Before constructing any loader, present:

- exact package version, task, and dataset registry name;
- official TDC task/dataset page and original data source;
- dataset-specific license/terms and required citations;
- published row/record count or archive size when available;
- proposed relative cache path and available local disk;
- likely network transfer and decompressed footprint;
- split method, fractions, seed, and rationale;
- any sensitive/proprietary inputs that must not leave the environment.

Use the user-authorized scope for downloads; ask only when the intended dataset,
transfer, or disclosure is outside that scope. The
bundled scripts make planning the default and reserve construction for `--execute`;
MolGen additionally requires `--download`.

## Data license is not the code license

The `mims-harvard/TDC` codebase and this skill are MIT-licensed. That does not grant
a blanket MIT license for hosted data.

Official task pages show dataset-specific entries. As of the verification date,
examples include Creative Commons licenses, “Not Specified” entries, and
non-commercial terms (for example, clinical-trial outcome data). Treat the exact
page and original provider terms as authoritative for:

- commercial use;
- redistribution or derivative datasets;
- attribution and citation;
- patient/clinical restrictions;
- access tokens or API terms;
- geographic or institutional restrictions.

If the TDC page says “Not Specified,” do not infer permission from its nearby
Creative Commons link. Trace the original source and ask the user to resolve the
license before reuse.

## Returned data

For ordinary prediction loaders:

```python
frame = data.get_data(format="df")
mapping = data.get_data(format="dict")
```

Supported formats and columns are loader-specific. Common prediction frames use
entity identifiers/representations plus `Y`, but do not hard-code `Drug`, `Target`,
or identifier columns before inspecting `frame.columns`.

Some loaders also expose `format="DeepPurpose"`. Do not assume PyG, DGL, or
arbitrary graph formats are valid `get_data` formats; representation conversion is
a separate, dependency-heavy workflow.

For multi-label datasets, constructors can require `label_name`. Discover labels
without loading the main dataset:

```python
from tdc.utils import retrieve_label_name_list

labels = retrieve_label_name_list("tox21")
```

Label meaning may require a separate mapping file and therefore can trigger its own
download. Do not call it during a metadata-only plan.

## Dataset and split provenance

Record at minimum:

```json
{
  "package": "PyTDC",
  "version": "1.1.15",
  "task": "ADME",
  "dataset": "caco2_wang",
  "cache_path": ".pytdc-data",
  "split_method": "scaffold",
  "split_seed": 42,
  "split_fractions": [0.7, 0.1, 0.2],
  "license_reviewed": true,
  "source_page": "https://tdcommons.ai/single_pred_tasks/adme"
}
```

Also record the downloaded filename, byte size, retrieval date, row count, columns,
target transformation, duplicate handling, missing-value handling, and split
overlap audits. Do not claim a split is leakage-free solely because it is named
`scaffold` or `cold_split`.

## Stable verified examples

These are used only as API checks; run package discovery before use:

- `ADME` → `caco2_wang` (official ADME page)
- `DTI` → `davis` and `bindingdb_patent` (official DTI/benchmark sources)
- `MolGen` → `moses` (official molecule-generation page)

Names such as `PairMolGen`, generic `Prodrug`, or arbitrary `GuacaMol` datasets do
not appear in the PyTDC 1.1.15 public generation imports/registry and must not be
presented as supported loaders.

## PrimeKG is a distinct resource contract

The released API is `from tdc.resource import PrimeKG`, then
`PrimeKG(path=".pytdc-data")`; construction can download a large graph.
PyTDC 1.1.15 maps `primekg` to Dataverse file **6180626**, the grouped
`kg_grouped.csv` artifact, cached as comma-separated `primekg.tab`. This is not the separate
`kg.csv` file 6180620. Record which artifact was used.

`get_data()` returns the edge dataframe; `get_node_list(node_type="drug")` uses
the **node_type** keyword. `get_features(feature_type="drug")` or `"disease"` can
fetch additional tab-separated files. `to_nx()` constructs an undirected
`networkx.Graph` keyed by **display names** and can merge distinct typed IDs and
overwrite parallel relations. Preserve the edge table, `(id, type, source)` node
identities and all relation rows when preparing scientific graphs. Reverse
storage rows are not independent evidence, and contraindication edges are not
treatment evidence. These resource semantics were checked against released
source and a tiny local CSV, not a full PrimeKG download.

````

<a id="resource-d894da08425f31fc"></a>

### `references/oracles.md`

<!-- embedded-resource: {"path":"references/oracles.md","encoding":"utf-8","bytes":10103,"sha256":"bb2dfa8f0a3924d86317873a0b6f4b23560bffb60226d11816d3bf9b611035f5"} -->
````markdown
# Molecular generation and PyTDC oracles

This reference targets **PyTDC 1.1.15**, verified 2026-10-01. Oracle names and
behavior are heterogeneous. Discover the installed registry and classify side
effects before constructing an `Oracle`.

## PyTDC's role

Core PyTDC provides:

- molecular corpora through `tdc.generation.MolGen`;
- `Evaluator` functions for generated sets;
- scalar, composite, checkpoint-backed, remote-service, and docking oracles.

It does not supply one universal trainable molecule generator. Users bring or
implement the generative model and must define a scientifically justified
objective, constraints, validation protocol, and experimental follow-up.

## Discover names without calling an oracle

```bash
uv run --no-project --isolated --python 3.11 --with "setuptools==80.9.0" --with "PyTDC==1.1.15" \
  python scripts/discover_metadata.py --kind oracles --limit 100
```

This reads `tdc.metadata.oracle_names`; it does not instantiate an oracle, download
a checkpoint/receptor, or transmit a SMILES string.

Use exact names. PyTDC fuzzy matching can silently normalize approximate input,
which is undesirable for expensive or remote operations.

## Side-effect categories in the stable metadata

### Local scalar property

Verified direct local scalar name:

```text
qed
```

`qed` requires RDKit but no PyTDC model artifact. It is the quantitative estimate
of drug-likeness; higher is more drug-like on its documented 0–1 scale.

Although upstream metadata groups `logp` and `sa` with “trivial” oracles, source
and execution verification show that both call `calculateScore`, which downloads
the `fpscores` artifact when absent. Treat both as download-backed.

### Local composite/GuacaMol-style objectives

The registry contains rediscovery, similarity, isomer, median, MPO, SMARTS, and hop
objectives. Some names use fixed targets; `*_meta` variants require constructor
arguments such as `target_smiles`.

Do not infer a constructor signature or score direction from the name. Read the
matching official oracle section and stable source before use. The bundled CLI does
not execute these objectives.

### Checkpoint-backed models

Stable download metadata includes:

```text
drd2, gsk3b, jnk3, cyp3a4_veith, fpscores,
drd2_current, gsk3b_current, jnk3_current
```

Constructing one can call Harvard Dataverse and write a model file beneath
`./oracle`. For DRD2/GSK3B/JNK3, PyTDC may normalize the request to a `_current`
checkpoint according to the installed scikit-learn version.

Checkpoint files are serialized model artifacts. Review source, origin, local path,
size, and trust boundary before download/loading. The bundled CLI supports only
bounded LogP/SA/DRD2/GSK3B/JNK3/CYP3A4_Veith calls and requires both `--execute`
and `--download`.

The 1.1.15 `LogP` oracle is not raw octanol/water partition alone. It implements
the normalized **penalized logP** objective: RDKit MolLogP plus a normalized
negative synthetic-accessibility term and a large-cycle penalty. Higher is the
objective's optimization direction. `SA` returns synthetic accessibility, for
which lower conventionally means easier synthesis. Do not combine either with
other scores without documenting transformation, scale, and direction.

### Distribution evaluators

The Oracle/Evaluator registries include:

```text
novelty, diversity, uniqueness, validity, fcd_distance, kl_divergence
```

These operate on collections, and several need a training/reference set. They are
not interchangeable scalar objectives:

- validity/uniqueness/novelty/diversity are higher by their documented definitions;
- `kl_divergence` returns mean `exp(-KL)`, so higher means closer distributions;
- `fcd_distance` returns transformed similarity with TensorFlow/FCD but raw distance
  with PyTorch/fcd_torch in 1.1.15; record backend and transformation before ranking;
- unpatched KL fails on modern SciPy because of removed `scipy.histogram`; see
  [utilities.md](utilities.md) for the verified compatibility limitation;
- novelty and distribution comparisons depend on the exact reference corpus and
  canonicalization;
- optional chemical-model dependencies may be substantial.

Use `Evaluator` and the official input signature. Do not send these through the
bundled scalar-scoring helper.

### Remote synthesis services

Metadata includes `askcos` and `ibm_rxn`. Official documentation describes extra
host/API inputs. Calling them can transmit molecular structures and credentials to
an external service.

Before any call:

1. identify the exact service operator and current terms;
2. determine whether the molecule is confidential or patent-sensitive;
3. obtain explicit user approval for transmission and cost;
4. read only the named credential required by that service;
5. never print or save the credential in JSON, logs, or command arguments;
6. enforce request/time/call limits.

The bundled script intentionally refuses these remote services. The 1.1.15 docs may
show historical endpoints or token flows; verify them with the service provider.

### Receptor and docking oracles

The registry contains PDB-specific names ending in `_docking`,
`_docking_normalize`, and `_docking_vina`, plus specialized names such as
`pyscreener`, `docking_score`, `smina`, `rmsd`, and `kabsch_rmsd`.

These paths can involve:

- receptor PDB/PDBQT downloads;
- local executables and substantial CPU/storage;
- user-specified box centers/sizes;
- generated conformers and temporary files;
- license restrictions for docking software;
- remote or proprietary synthesis scoring in benchmark evaluation.

Raw docking energies and normalized variants have different directions. Never infer
direction from a generic “Docking” label. The bundled molecular CLI and benchmark
CLI do not execute docking.

## Bounded local scoring

Plan first:

```bash
python scripts/molecular_generation.py score \
  --oracle QED \
  --smiles "CCO"
```

The JSON plan reports classification, input count, runtime directory, and required
acknowledgement. It does not instantiate `Oracle`.

Execute a local scalar only after review:

```bash
python scripts/molecular_generation.py score \
  --oracle QED \
  --smiles "CCO" \
  --execute
```

Execute a supported checkpoint-backed model only after approving the checkpoint:

```bash
python scripts/molecular_generation.py score \
  --oracle DRD2 \
  --smiles "CCO" \
  --runtime-dir .pytdc-oracles \
  --execute --download
```

The helper:

- accepts at most 500 SMILES and a 1 MiB input file;
- keeps output in input order with a zero-based index and explicit validity flag;
- emits `score: null` for invalid or zero-atom structures without scoring them;
- truncates long strings;
- never ranks candidates or assumes score direction;
- changes into the safe runtime directory so upstream `./oracle` writes remain
  contained;
- refuses remote services, docking, distribution metrics, and composite objectives.

## Direct Oracle API

After side-effect review:

```python
from tdc import Oracle

oracle = Oracle(name="QED", num_max_call=100)
scores = oracle(["CCO", "c1ccccc1"])
```

`num_max_call` bounds accumulated valid scalar calls for supported paths. It is not
a network timeout, memory limit, or cost limit.

For list input, PyTDC validates each SMILES with RDKit. Invalid entries can receive
the oracle's default value (commonly zero) rather than raising. The bundled helper pre-validates
structures and emits an explicit validity flag plus null score for these inputs;
do not interpret an upstream default as a measured low score.

Oracle results are predictions or computed proxies, not experimental evidence.
Applicability domains, model training data, stereochemistry, protonation,
tautomerization, salts, and assay context can materially change interpretation.

## MolGen datasets

Discover the exact stable registry:

```bash
python scripts/discover_metadata.py --kind datasets --task MolGen
```

Plan a random split:

```bash
python scripts/molecular_generation.py dataset \
  --dataset MOSES \
  --seed 42 \
  --data-dir .pytdc-molgen
```

MolGen corpora can contain hundreds of thousands or millions of structures. Review
the official page, per-dataset license, compressed/decompressed size, free disk,
and network budget. Execution intentionally requires both flags:

```bash
python scripts/molecular_generation.py dataset \
  --dataset MOSES \
  --seed 42 \
  --data-dir .pytdc-molgen \
  --execute --download
```

PyTDC 1.1.15's MolGen loader exposes random split only. The supplied seed controls
test sampling, while the generic splitter uses fixed `random_state=1` for
validation sampling.

## Goal-directed optimization safeguards

Before optimizing:

- define whether every objective is maximized, minimized, targeted, or constrained;
- normalize only with justified transformations;
- separate train, validation, and final evaluation budgets;
- cap total unique oracle calls and deduplicate canonical structures;
- record invalid/failed/time-out results rather than silently dropping them;
- retain all candidates and scores needed for audit, but keep chat/CLI output
  bounded;
- monitor exploitation of model artifacts and out-of-domain structures;
- evaluate novelty against the exact declared training/reference set;
- add medicinal-chemistry, synthesizability, selectivity, safety, and diversity
  review rather than relying on a single score;
- treat computational hits as hypotheses requiring expert and experimental
  validation.

Do not claim a weighted sum is scientifically valid merely because every term is
numerical.

## Unsupported historical examples removed

The stable 1.1.15 metadata/public imports do not support old examples that presented
the following as generic ready-to-use APIs:

- `PairMolGen` / `Prodrug`;
- `MolGen(name="GuacaMol")`;
- `evaluate_guacamol(...)`;
- scalar `MW`, `Lipinski`, generic `Docking`, or generic `Vina` oracle names;
- target oracles such as `5HT2A`, `ACE`, `MAPK`, `CDK`, `P38`, `PARP1`, or
  `PIK3CA`.

Do not restore these names without verifying a newer official package registry and
source implementation.

````

<a id="resource-d7a433b4d70f9913"></a>

### `references/sources.md`

<!-- embedded-resource: {"path":"references/sources.md","encoding":"utf-8","bytes":14285,"sha256":"c9884c7c1c408bdc9835fb8391332619c5849430157a336e6ee8d671c08346ed"} -->
````markdown
# Sources and verification record

Reviewed **2026-10-01** against current official documentation, PyPI metadata,
and a freshly fetched, SHA-256-verified PyTDC 1.1.15 source distribution. Current
upstream `main` was also inspected at commit
`c310c35f27e3f506411018ac43d97b8ba23ca652`. Executed checks used the installed
PyTDC runtime with small local synthetic files and blocked HTTP calls, except
separate explicitly bounded public Dataverse probes. No full dataset, checkpoint,
remote oracle, docking, or authenticated scientific workflow was run.

## Release and package metadata

1. [PyTDC on PyPI](https://pypi.org/project/pytdc/)
   - Stable release: **1.1.15**
   - Uploaded: **2025-03-31**
   - Distribution: source tarball only, 154,168 bytes
   - SHA-256:
     `cd6164859af7b9b6f60e0c6d6e50679eacaffd09cfdea1acfc8bb7360e8e2205`
   - License metadata: MIT
   - No `Requires-Python` or Python classifiers
2. [PyPI JSON for 1.1.15](https://pypi.org/pypi/PyTDC/1.1.15/json)
   - Used to verify exact `Requires-Dist`, artifact metadata, and absence of
     `Requires-Python`.
3. [Official setup.py](https://github.com/mims-harvard/TDC/blob/main/setup.py)
   - Package name `pytdc`; version loaded from `tdc/version.py`; dependencies loaded
     from `requirements.txt`; no `python_requires`.
4. [Official requirements.txt](https://github.com/mims-harvard/TDC/blob/main/requirements.txt)
   - 1.1.15 pins/constrains a large dependency graph, including
     `cellxgene-census==1.15.0`, NumPy `<2`, RDKit `<2024.3.1`, Hugging Face
     packages, and TileDB-SOMA.
5. [cellxgene-census 1.15.0 JSON](https://pypi.org/pypi/cellxgene-census/1.15.0/json)
   - Declares `Requires-Python: >=3.8,<3.12`.
6. [RDKit 2023.9.6 JSON](https://pypi.org/pypi/rdkit/2023.9.6/json)
   - Provides CPython 3.8–3.12 wheels for common platforms, including macOS ARM64,
     but no CPython 3.13 wheel.
7. [Setuptools release history](https://setuptools.pypa.io/en/stable/history.html)
   - `pkg_resources` was deprecated long before this snapshot and removed in
     setuptools 82.0.0 (2026-02-08).
   - PyTDC 1.1.15 still imports it at runtime. The isolated smoke test therefore
     pins the verified compatibility release `setuptools==80.9.0`.

The pinned smoke environment uses CPython 3.11. PyTDC itself does not publish a
supported Python range, so this skill describes Python 3.11 plus setuptools 80.9.0
as the verified target rather than claiming broader upstream support. On the current tested
macOS ARM64 resolver, the test environment contained 128 packages (including pytest) and included large
Torch, RDKit, TileDB, Arrow, and scientific-Python artifacts.

## Official source used for API verification

1. [Package metadata registry](https://github.com/mims-harvard/TDC/blob/main/tdc/metadata.py)
   - Task/dataset names, evaluator names, oracle categories, benchmark names,
     benchmark metrics, and split metadata.
2. [Top-level public imports](https://github.com/mims-harvard/TDC/blob/main/tdc/__init__.py)
   - `Evaluator`, `Oracle`, and deprecated generic `BenchmarkGroup`.
3. [Single-prediction imports](https://github.com/mims-harvard/TDC/blob/main/tdc/single_pred/__init__.py)
4. [Multi-prediction imports](https://github.com/mims-harvard/TDC/blob/main/tdc/multi_pred/__init__.py)
5. [Generation imports](https://github.com/mims-harvard/TDC/blob/main/tdc/generation/__init__.py)
6. [Base loader](https://github.com/mims-harvard/TDC/blob/main/tdc/base_dataset.py)
7. [Single-prediction loader](https://github.com/mims-harvard/TDC/blob/main/tdc/single_pred/single_pred_dataset.py)
8. [Pair-prediction loader](https://github.com/mims-harvard/TDC/blob/main/tdc/multi_pred/bi_pred_dataset.py)
9. [General multi-prediction loader](https://github.com/mims-harvard/TDC/blob/main/tdc/multi_pred/multi_pred_dataset.py)
10. [Generation loader](https://github.com/mims-harvard/TDC/blob/main/tdc/generation/generation_dataset.py)
11. [Split implementations](https://github.com/mims-harvard/TDC/blob/main/tdc/utils/split.py)
12. [Evaluator implementation](https://github.com/mims-harvard/TDC/blob/main/tdc/evaluator.py)
13. [Oracle implementation](https://github.com/mims-harvard/TDC/blob/main/tdc/oracles.py)
14. [Download/load implementation](https://github.com/mims-harvard/TDC/blob/main/tdc/utils/load.py)
15. [Metadata retrieval helpers](https://github.com/mims-harvard/TDC/blob/main/tdc/utils/retrieve.py)
16. [Specialized BenchmarkGroup base](https://github.com/mims-harvard/TDC/blob/main/tdc/benchmark_group/base_group.py)
17. [Deprecated generic BenchmarkGroup](https://github.com/mims-harvard/TDC/blob/main/tdc/benchmark_deprecated.py)

The stable PyPI source distribution was inspected directly rather than assuming
that `main` or old generated documentation exactly matched 1.1.15.

## Official user documentation

1. [TDC quick start](https://tdcommons.ai/start/)
   - Problem/task/dataset hierarchy and constructor/get-data/get-split workflow.
2. [Dataset splits](https://tdcommons.ai/functions/data_split/)
   - Random defaults, documented scaffold scope, `cold_split` plus `column_name`,
     and combination split.
3. [Model evaluation](https://tdcommons.ai/functions/data_evaluation/)
   - Exact evaluator examples, input types, thresholds, and metric definitions.
4. [Benchmark/leaderboard guide](https://tdcommons.ai/benchmark/overview/)
   - `get`, `get_train_valid_split`, `evaluate`, `evaluate_many`, fixed test set,
     and at least five independent runs.
5. [ADMET benchmark group](https://tdcommons.ai/benchmark/admet_group/overview)
   - Dataset-specific benchmark metrics and scaffold protocol.
6. [Oracle documentation](https://tdcommons.ai/functions/oracles/)
   - Local, checkpoint, synthesis-service, and docking examples/requirements.
7. [Molecule generation task](https://tdcommons.ai/generation_tasks/molgen)
   - Stable MolGen names and random split examples.
8. [ADME task](https://tdcommons.ai/single_pred_tasks/adme)
   - Dataset-specific descriptions, splits, citations, and heterogeneous license
     labels.
9. [DTI task](https://tdcommons.ai/multi_pred_tasks/dti/)
   - DTI datasets, cold-drug/protein intent, and per-dataset licenses.
10. [Trial outcome task](https://tdcommons.ai/multi_pred_tasks/trialoutcome/)
    - Evidence that some TDC datasets carry non-commercial terms.
11. [TDC 0.4.1 ReadTheDocs](https://tdc.readthedocs.io/)
    - Generated API signatures and source links used only as a cross-check. Its
      displayed release is behind PyPI 1.1.15.
12. [Harvard Dataverse TDC collection](https://doi.org/10.7910/DVN/21LKWG)
    - Persistent collection identifier linked by the official README. The landing
      page is not treated as a universal license for individual datasets.
13. [Dataverse Data Access API](https://guides.dataverse.org/en/latest/api/dataaccess.html)
    - GET file bytes by numeric ID, public/restricted access distinction, and
      optional format behavior; PyTDC supplies no auth or pagination.
14. [PrimeKG resource source](https://github.com/mims-harvard/TDC/blob/main/tdc/resource/primekg.py)
    - Grouped graph mapping, `node_type` parameter, feature files and lossy
      undirected display-name graph.
15. [Chemical evaluator source](https://github.com/mims-harvard/TDC/blob/main/tdc/chem_utils/evaluator.py)
    - Actual KL/FCD transformations and SciPy compatibility failure.

## Primary TDC papers

1. Huang, K., Fu, T., Gao, W. *et al.* (2021).
   [Therapeutics Data Commons: Machine Learning Datasets and Tasks for Drug
   Discovery and Development](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/4c56ff4ce4aaf9573aa5dff913df997a-Abstract-round1.html).
   NeurIPS Datasets and Benchmarks 2021. Published 2021-12-06.
   - Defines the original TDC task/dataset/benchmark/data-function scope.
2. Huang, K., Fu, T., Gao, W. *et al.* (2022).
   [Artificial intelligence foundation for therapeutic
   science](https://doi.org/10.1038/s41589-022-01131-2).
   *Nature Chemical Biology* 18, 1033–1036. Published 2022-09-21.
   - Describes the Commons as infrastructure for AI-ready tasks, datasets, and
     benchmarks across therapeutic science.

Papers support the Commons design and citation guidance; current Python signatures
come from package source and official API documentation.

## Confirmed migrations and removed stale guidance

- `from tdc import BenchmarkGroup` is implemented in
  `benchmark_deprecated.py` and prints a deprecation message. Prefer
  `from tdc.benchmark_group import admet_group` (or another specialized group).
- `group.get(name)` returns `train_val`, `test`, and normalized `name`; it is not
  indexed by seed.
- Multi-run input is a list of prediction dictionaries passed to
  `evaluate_many`, with at least five runs for non-docking groups.
- Generic cold split is `method="cold_split", column_name=...`.
  `cold_drug_target` is not implemented.
- Pair temporal split is `method="time", time_column=...`; `temporal` is not
  implemented.
- `stratified=True` is not a loader split argument.
- Registered Pearson correlation is `PCC`, not `Pearson`.
- Public generation imports are `MolGen`, `Reaction`, `RetroSyn`, and `SBDD`;
  `PairMolGen` is absent.

## Unresolved upstream uncertainty

1. **No changelog, tags, or GitHub Releases.** PyPI release history establishes
   version/date, but upstream does not document a complete 0.4.x → 1.1.x migration.
2. **Python support is undeclared.** `Requires-Python` is absent, while transitive
   pins constrain viable interpreters/platforms. Re-run resolver/import smoke tests
   before changing Python or platform.
3. **Legacy runtime dependency.** PyTDC still imports deprecated `pkg_resources`;
   environments with setuptools 82+ fail unless upstream migrates or setuptools is
   pinned to a compatible release.
4. **Unmarked backport dependency.** PyTDC requires the `dataclasses` backport on
   modern Python without an environment marker even though Python 3.11 includes
   `dataclasses` in the standard library. Strict resolvers may handle that stale
   metadata differently.
5. **ReadTheDocs lags PyPI.** It identifies as 0.4.1 while PyPI is 1.1.15.
6. **Website/source drift exists.** Some website snippets use old names or output
   comments; stable source controls exact executable behavior.
7. **Ambiguous dataset license labels.** Some pages render “Not Specified” next to a
   Creative Commons link. Resolve terms from the original provider rather than
   inferring a license.
8. **Evaluator metadata inconsistency.** `smina` appears in the evaluator registry,
   but 1.1.15 does not bind it in `Evaluator.assign_evaluator`.
9. **Oracle metadata understates side effects.** `logp` and `sa` are grouped with
   trivial oracles, but their stable implementations call `calculateScore`, which
   downloads the `fpscores` artifact when it is absent.
10. **Separate fork/package.** `pytdc-nextml` is a distinct package/repository and
   was not treated as an upgrade or replacement for official PyPI `PyTDC`.

## Current executed evidence and corrections

- CPython 3.11.11, PyTDC 1.1.15, setuptools 80.9.0, NumPy 1.26.4, pandas 2.3.3,
  scikit-learn 1.9.1, RDKit 2023.9.6. Unpinned setuptools caused an actual
  `ModuleNotFoundError: pkg_resources`; the pinned runtime imports successfully.
- All bundled task imports, registry keys, constructor names and generic split
  defaults were checked against the installed package. CLI help/discovery/plan
  commands and local ADME, label selection, random/scaffold/cold splits, QED,
  cached benchmark evaluation and local PrimeKG semantics were exercised.
- Public `Evaluator` forwards threshold **0.5** to `pr@k` and `rp@k`, despite
  upstream prose and the lower-level functions documenting 0.9. Regression arrays
  produce different results at the two thresholds. `pr-auc` is average precision.
- KL returns mean `exp(-KL)`, higher for closer distributions. Unpatched native
  execution fails on modern SciPy's missing `histogram` export. A **test-only**
  NumPy histogram alias tested identical and changed molecular distributions;
  this is not evidence of an unpatched compatible workflow. The legacy histogram
  also can produce NaN when all sampled values fall outside reference bins.
- FCD TensorFlow transforms raw distance by `exp(-0.2 * FCD)`; PyTorch returns
  raw distance. Both adapters were tested with controlled model outputs, with
  no ChemNet weights or real embedding inference. This is adapter testing only.
- Kabsch wrapper ignores `translate`; direct `kabsch_rmsd(..., translate=True)`
  aligns a translated tiny coordinate fixture. Benchmark scores are rounded
  before mean/population-SD aggregation. Zero-test-fraction random train/valid
  splits stay identical across requested seeds.
- The bundled molecular helper now marks invalid/zero-atom inputs with null scores
  and preserves positions. Benchmark input rejects normalized-name collisions,
  inconsistent run coverage/lengths, and mismatched fixed-test counts. The cache
  audit no longer reports a truncated scan complete at a directory boundary.
- Official release/tag APIs returned empty lists. ReadTheDocs still identifies
  0.4.1. No separate fork was substituted for official PyTDC.

Public Dataverse verification used read-only `GET /api/files/{file_id}/metadata`
for Caco2 4259569, Davis 5219748, BindingDB Patent 4724851, MOSES 4170962,
PrimeKG 6180626, ADMET group 4426004, drug-combination group 4426002 and DTI DG
group 4742443. Curl returned HTTP 200, expected artifact labels, and
`restricted: false` for each. Python urllib requests received HTTP 403 in this
environment, so these are curl/public endpoint checks, not proof that the package
downloader works end to end. HTTP range GETs of Caco2 and PrimeKG returned 512
bytes each and the expected tabular headers; full downloads were not performed.
The metadata response's `id` belongs to the file-metadata record; retain the
requested datafile ID for download rather than replacing it with that value.

# Packaging checks: run ./collection.sh check from the collection root; original scientific test harness is not bundled.
nine metadata/plan CLI invocations passed. Real local runtime checks are separate
from the two controlled FCD adapters and the explicit KL compatibility alias.

````

<a id="resource-6c40f572e5cc894e"></a>

### `references/utilities.md`

<!-- embedded-resource: {"path":"references/utilities.md","encoding":"utf-8","bytes":14239,"sha256":"cc3c0ab067029e7dff37c5480b483092387993555567aa3b0fe1b7df88f6c95f"} -->
````markdown
# Splits, evaluators, and benchmark groups

This reference describes behavior verified in the **PyTDC 1.1.15** source
distribution on 2026-10-01. The official website documents user-facing intent;
source inspection resolves exact method spellings and edge cases.

## Split API overview

Ordinary loaders return:

```python
{
    "train": train_frame,
    "valid": validation_frame,
    "test": test_frame,
}
```

The key is `valid`, not `val`. Generic defaults are:

```python
split = data.get_split(
    method="random",
    seed=42,
    frac=[0.7, 0.1, 0.2],
)
```

Fractions are train/validation/test and should be finite, non-negative, and sum to
one. Upstream does not consistently validate this before arithmetic; the bundled
CLI does.

### Loader-specific methods

| Loader family | Verified methods | Additional arguments |
|---|---|---|
| Single prediction | `random`, `scaffold`, internal `cold_<entity>` | none |
| Pair prediction (`DTI`, `DDI`, etc.) | `random`, `cold_split`, entity aliases such as `cold_drug`, `combination`, `time` | `column_name`, `time_column` |
| General multi-prediction frame | `random`, `cold_split`, `combination` | `column_name` |
| `MolGen`, `Reaction`, `RetroSyn` | `random` | none |
| Benchmark train/valid | group metadata chooses `scaffold`, `random`, `combination`, or `group` | `benchmark`, `split_type`, `seed` |

The generic official cold-start spelling is:

```python
split = data.get_split(
    method="cold_split",
    column_name=["Drug", "Target"],
    seed=42,
    frac=[0.7, 0.1, 0.2],
)
```

Inspect `data.get_data().columns` first. A DTI frame commonly uses `Drug` and
`Target`, but other tasks have different entity names. Prefer `cold_split` with
explicit columns over inferred aliases.

## Random split details

`create_fold`:

1. samples test rows with `random_state=seed`;
2. samples validation rows from the remainder with **fixed**
   `random_state=1`;
3. assigns remaining rows to train;
4. resets partition indices.

Consequences:

- the supplied seed changes test membership;
- it does not independently seed validation sampling;
- integer rounding and Pandas sampling can make exact counts differ from naïve
  multiplication;
- a different seed is not a guarantee that every partition changes.

Record content hashes or stable IDs when exact split reproducibility matters.

## Scaffold split details

The official generic documentation limits scaffold split to molecule-based
single-instance ADME, Tox, and HTS tasks. In 1.1.15 the implementation:

- requires RDKit;
- parses the configured molecular entity as SMILES;
- computes Bemis–Murcko scaffold strings with `includeChirality=False`;
- groups rows by exact scaffold string;
- shuffles large and small scaffold groups with `seed`;
- greedily assigns whole groups to partitions;
- omits SMILES that raise during scaffold generation.

The requested row fractions are targets, not guarantees, because whole scaffold
groups are assigned together. “Scaffold split” means exact computed scaffold groups
do not cross partitions in that implementation. It does **not** establish that:

- close analogs or similar scaffolds cannot cross;
- duplicates, labels, assay batches, sources, or dates are isolated;
- stereochemistry is isolated;
- invalid/missing structures are represented;
- preprocessing performed before splitting did not leak information.

Audit exact structures, scaffolds, identifiers, labels, provenance, and temporal
fields appropriate to the scientific question. Use cautious language such as
“partitioned by PyTDC's 1.1.15 Murcko-scaffold implementation,” not “leakage-free.”

## Cold split details

`cold_split` samples unique values independently for each requested column, then:

- keeps test rows satisfying all sampled test-entity memberships;
- removes any row containing a test entity from the train/validation pool;
- samples validation entity values from the remainder;
- keeps validation rows satisfying all validation memberships;
- removes validation entities from train.

For multiple columns this intersection/removal process can discard many
cross-combination rows, produce empty validation/test partitions, and yield row
fractions far from `frac`. PyTDC raises `ValueError` when test or validation is
empty.

Exact values in each requested column are designed to be disjoint across returned
partitions. That is a narrow entity-overlap property, not proof against:

- aliases or duplicated entities with different identifiers;
- homologous targets or structurally near-identical compounds;
- shared higher-level groups;
- preprocessing or label leakage.

The bundled loader CLI reports pairwise exact-value overlap counts for requested
columns without making a broader claim.

`cold_drug_target` is not a 1.1.15 method. Use:

```python
data.get_split(
    method="cold_split",
    column_name=["Drug", "Target"],
    seed=42,
)
```

## Combination and time splits

### Combination

The built-in `combination` implementation is designed for DrugSyn data with
`Drug1_ID`, `Drug2_ID`, and `Cell_Line_ID`. It separates drug-pair combinations
across partitions while representing cell lines.

In 1.1.15 it adds an internal `concat` column and does not remove it consistently
from every returned partition. Inspect schemas rather than assuming identical
columns. Do not apply it generically to DDI or DTI.

### Time

Pair loaders use:

```python
split = data.get_split(
    method="time",
    time_column="Year",
    frac=[0.7, 0.1, 0.2],
)
```

The verified built-in dataset case is `DTI(name="BindingDB_Patent")`, whose loader
adds `Year`. The implementation sorts by the time column and returns an additional
`split_time` summary. It does not use `seed`.

The spelling `temporal` is unsupported. Time boundaries can contain ties and the
implementation uses boundary comparisons, so inspect timestamps and counts.

`stratified=True` is not a supported `get_split` argument in these loaders.

## Evaluator registry

Discover exact names from the installed package:

```bash
python scripts/discover_metadata.py --kind evaluators --limit 100
```

Verified scalar registry names include:

```text
roc-auc, f1, pr-auc, precision, recall, accuracy,
mse, rmse, mae, r2, pcc, spearman,
micro-f1, macro-f1, kappa, avg-roc-auc,
rp@k, pr@k, range_logAUC
```

Generation/distribution names include:

```text
novelty, diversity, uniqueness, validity, fcd_distance, kl_divergence
```

Coordinate names include `rmsd` and `kabsch_rmsd`. Metadata also lists `smina`, but
the 1.1.15 `Evaluator.assign_evaluator` implementation does not bind an evaluator
function for it; treat `Evaluator("smina")` as an unresolved upstream inconsistency,
not supported usage.

Always pass exact registry names. Fuzzy matching exists, but aliases such as
`Pearson`, `Micro-AUPR`, and `Macro-AUPR` are not registered.

### Inputs and direction

| Metrics | Input | Better direction |
|---|---|---|
| `mse`, `rmse`, `mae` | continuous truth and predictions | lower |
| `r2`, `pcc`, `spearman` | continuous truth and predictions | higher |
| `roc-auc`, `pr-auc`, `range_logAUC` | binary truth and real-valued scores | higher |
| `accuracy`, `precision`, `recall`, `f1` | binary truth and scores plus optional threshold | higher |
| `micro-f1`, `macro-f1`, `kappa` | integer class labels | higher |
| `avg-roc-auc` | per-instance sequences of binary truth/scores | higher |
| `pr@k`, `rp@k` | binary truth/scores and target recall/precision | higher |
| `validity`, `uniqueness`, `novelty`, `diversity` | SMILES collections (some also need a reference set) | higher by their documented definitions |
| `kl_divergence` | generated and reference SMILES | higher; mean of `exp(-KL)` terms |
| `fcd_distance` | generated and reference SMILES | backend-dependent; see below |
| `rmsd`, `kabsch_rmsd` | paired coordinate arrays | lower |

This table describes evaluator semantics, not every benchmark's leaderboard
objective. Use `bm_metric_names` or the official benchmark page for the chosen
benchmark. Never infer a dataset's metric from “classification” or “regression”
alone.

### Call behavior

```python
from tdc import Evaluator

mae = Evaluator("MAE")(y_true, y_pred)
auroc = Evaluator("ROC-AUC")(y_true_binary, predicted_scores)
spearman = Evaluator("Spearman")(y_true, y_pred)
```

Thresholded `accuracy`, `precision`, `recall`, and `f1` default to 0.5 and convert
scores with `score > threshold`; a score exactly equal to the threshold becomes
class 0. `PR@K` and `RP@K` default to **0.5 through Evaluator**, overriding the
underlying functions' 0.9 default. Pass `threshold=0.9` explicitly when desired. Spearman returns
only the correlation coefficient from SciPy's result.

`pr-auc` calls scikit-learn `average_precision_score`, not trapezoidal PR-curve
integration. `avg-roc-auc` averages over axis 0 (one AUC per row/sequence), so
transpose task matrices only when that matches the intended unit of averaging.
`range_logAUC` defaults to FPR range `(0.001, 0.1)`; the public wrapper does not
forward `FPR_range`. Likewise `Evaluator("kabsch_rmsd")` performs rotation without
centroid translation and ignores a `translate` keyword; center paired coordinates
first or call `tdc.evaluator.kabsch_rmsd(P, Q, translate=True)` directly.

`kl_divergence` averages ten `exp(-KL)` terms over molecular descriptors and
internal similarity. Higher means closer distributions; it is not raw KL.
Unpatched 1.1.15 also imports removed `scipy.histogram`: KL fails on the tested
modern SciPy stack. A test-only alias to `numpy.histogram` reproduced the intended
transform, but is not an upstream fix or a supported unpatched workflow. Its KDE
can fail for tiny, constant, or singular samples.
`fcd_distance` tries TensorFlow/FCD first, returning `exp(-0.2 * raw_FCD)` (higher
is closer), then falls back to PyTorch/fcd_torch, returning raw FCD (lower is
closer). Record the selected backend and transformation; do not compare these
values directly or infer direction from the registry name. Optional FCD models
were source-verified only, not downloaded/executed in this refresh.

Validate lengths, shapes, label encoding, missing values, score calibration, and
class presence before calling. ROC-AUC is undefined when only one class is present.

## BenchmarkGroup API

Public specialized imports in 1.1.15 are:

```python
from tdc.benchmark_group import (
    admet_group,
    docking_group,
    drugcombo_group,
    dti_dg_group,
)
```

The generic top-level import is deprecated:

```python
# Compatibility only; emits a deprecation message.
from tdc import BenchmarkGroup
```

Use a specialized class. Construction can download and extract an entire group
archive:

```python
from tdc.benchmark_group import admet_group

group = admet_group(path=".pytdc-benchmarks")
```

Do this only after user approval.

### Retrieve fixed test and train/validation data

```python
benchmark = group.get("Caco2_Wang")
name = benchmark["name"]
train_val = benchmark["train_val"]
test = benchmark["test"]

train, valid = group.get_train_valid_split(
    seed=1,
    benchmark=name,
    split_type="default",
)
```

There is no general `get_test()` method in 1.1.15. `group.get()` returns
`train_val`, `test`, and normalized `name`. `get_train_valid_split` reads the
downloaded train/validation file and applies group metadata. The held-out test set
is fixed. The base splitter uses `[0.875, 0.125, 0.0]` of train_val for ordinary
train/valid splits; the `group` path instead holds out 0.2 within `Year`. With zero
test fraction, the random path's fixed validation seed makes its split identical
across the requested seeds. Vary model training seeds independently.

### One-run evaluation

Predictions must align exactly with the downloaded test-frame row order:

```python
predictions = {name: y_pred_test}
result = group.evaluate(predictions)
# {normalized_name: {metric_name: value}}
```

Do not include test labels as model features, generate predictions from test labels,
or tune against repeated test evaluations.

### Multi-run aggregation

```python
prediction_runs = [
    {name: y_pred_seed_1},
    {name: y_pred_seed_2},
    {name: y_pred_seed_3},
    {name: y_pred_seed_4},
    {name: y_pred_seed_5},
]
summary = group.evaluate_many(prediction_runs)
# {normalized_name: [mean, population_standard_deviation]}
```

Single-run scores are rounded to three decimals before `evaluate_many` computes
population standard deviation (`ddof=0`), then rounds the aggregate to three
decimals. Retain raw per-run metric values separately when more precision matters.
`evaluate(testing=False)` references an undefined `true` variable in 1.1.15; use
an explicit `Evaluator` on validation labels instead.

The input is a list of per-run dictionaries, not `{seed: predictions}` and not a
benchmark object indexed by seed. Non-docking groups require at least five runs.
The 1.1.15 implementation returns a `ValueError` object instead of raising when
fewer are supplied; the bundled CLI validates count first.

The official guidance calls for at least five independent runs. A seed should
control model initialization, stochastic training, and the train/validation split
where the upstream splitter actually uses it. Report every seed and protocol.

## Bundled benchmark JSON

Plan mode never constructs a group:

```bash
python scripts/benchmark_evaluation.py \
  --group admet_group --dataset Caco2_Wang
```

Single-run input:

```json
{
  "caco2_wang": [0.1, 0.2, 0.3]
}
```

Multi-run input:

```json
{
  "runs": [
    {"seed": 1, "predictions": {"caco2_wang": [0.1, 0.2]}},
    {"seed": 2, "predictions": {"caco2_wang": [0.1, 0.2]}},
    {"seed": 3, "predictions": {"caco2_wang": [0.1, 0.2]}},
    {"seed": 4, "predictions": {"caco2_wang": [0.1, 0.2]}},
    {"seed": 5, "predictions": {"caco2_wang": [0.1, 0.2]}}
  ]
}
```

The CLI bounds input size/run count/value count, rejects non-finite numbers,
duplicate normalized names, unequal benchmark sets or per-benchmark run lengths,
and verifies test-row counts before scoring. It requires `--execute` before group
construction. It intentionally excludes
`docking_group` because that path can invoke docking, receptor downloads, molecular
filters, and optional external services.

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":7346,"sha256":"5400062833084d7dfbe6fa603901d2d931689c1d2ad587c9ae67052f50b98791"} -->
````python
#!/usr/bin/env python3
"""Shared, standard-library-only helpers for the bundled PyTDC CLIs."""

from __future__ import annotations

import importlib
import json
import math
import os
import tempfile
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any, Iterable, Sequence


class CliError(ValueError):
    """A user-facing command-line validation error."""


def bounded_int(minimum: int, maximum: int):
    """Return an argparse converter for a bounded integer."""

    def convert(value: str) -> int:
        try:
            parsed = int(value)
        except ValueError as exc:
            raise ValueError(f"expected an integer, got {value!r}") from exc
        if not minimum <= parsed <= maximum:
            raise ValueError(
                f"expected an integer from {minimum} through {maximum}, got {parsed}"
            )
        return parsed

    return convert


def canonical_name(query: str, choices: Iterable[str], label: str) -> str:
    """Resolve a name case-insensitively without fuzzy matching."""

    lookup = {str(choice).casefold(): str(choice) for choice in choices}
    try:
        return lookup[query.casefold()]
    except KeyError as exc:
        preview = ", ".join(sorted(lookup.values())[:20])
        suffix = "" if len(lookup) <= 20 else ", ..."
        raise CliError(f"unknown {label} {query!r}; available: {preview}{suffix}") from exc


def safe_relative_path(
    raw_path: str,
    *,
    label: str,
    allow_workspace_root: bool = False,
) -> Path:
    """Resolve a relative path while preventing writes outside the workspace."""

    supplied = Path(raw_path)
    if supplied.is_absolute() or raw_path.startswith("~"):
        raise CliError(f"{label} must be a relative path inside the current workspace")

    workspace = Path.cwd().resolve()
    resolved = (workspace / supplied).resolve(strict=False)
    if resolved != workspace and workspace not in resolved.parents:
        raise CliError(f"{label} escapes the current workspace")
    if resolved == workspace and not allow_workspace_root:
        raise CliError(f"{label} must not be the workspace root")
    return resolved


def safe_directory(
    raw_path: str,
    *,
    label: str,
    create: bool = False,
    must_exist: bool = False,
) -> Path:
    """Validate a workspace-contained directory."""

    path = safe_relative_path(raw_path, label=label)
    if path.exists() and (path.is_symlink() or not path.is_dir()):
        raise CliError(f"{label} is not a regular directory: {raw_path}")
    if must_exist and not path.is_dir():
        raise CliError(f"{label} does not exist: {raw_path}")
    if create:
        path.mkdir(parents=True, exist_ok=True)
    return path


def safe_input_file(raw_path: str, *, max_bytes: int, label: str) -> Path:
    """Validate a bounded, workspace-contained input file."""

    path = safe_relative_path(raw_path, label=label)
    if path.is_symlink() or not path.is_file():
        raise CliError(f"{label} is not a regular file: {raw_path}")
    size = path.stat().st_size
    if size > max_bytes:
        raise CliError(f"{label} is {size} bytes; limit is {max_bytes} bytes")
    return path


def validate_fractions(values: Sequence[float]) -> tuple[float, float, float]:
    """Validate train/validation/test fractions."""

    if len(values) != 3:
        raise CliError("--frac requires exactly three values")
    fractions = tuple(float(value) for value in values)
    if any(not math.isfinite(value) or value < 0 for value in fractions):
        raise CliError("split fractions must be finite and non-negative")
    if not math.isclose(sum(fractions), 1.0, rel_tol=0.0, abs_tol=1e-9):
        raise CliError("split fractions must sum to 1")
    if fractions[0] <= 0:
        raise CliError("the training fraction must be greater than zero")
    return fractions  # type: ignore[return-value]


def load_pytdc_metadata() -> tuple[Any, str]:
    """Lazily import bundled package metadata without instantiating a dataset."""

    try:
        metadata = importlib.import_module("tdc.metadata")
        package_version = version("PyTDC")
    except (ImportError, PackageNotFoundError) as exc:
        raise CliError(
            "PyTDC is unavailable; install the pinned snapshot with "
            "`uv pip install \"setuptools==80.9.0\" \"PyTDC==1.1.15\"`"
        ) from exc
    return metadata, package_version


def truncate_value(value: Any, *, max_string: int = 160) -> Any:
    """Convert common scientific values to bounded JSON-compatible values."""

    if isinstance(value, Path):
        return str(value)
    if isinstance(value, str):
        if len(value) <= max_string:
            return value
        return value[:max_string] + f"...[{len(value) - max_string} chars omitted]"
    if isinstance(value, dict):
        return {
            str(key): truncate_value(item, max_string=max_string)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [truncate_value(item, max_string=max_string) for item in value]
    if isinstance(value, set):
        return sorted(truncate_value(item, max_string=max_string) for item in value)
    if hasattr(value, "item"):
        try:
            return truncate_value(value.item(), max_string=max_string)
        except (TypeError, ValueError):
            pass
    if hasattr(value, "tolist"):
        try:
            return truncate_value(value.tolist(), max_string=max_string)
        except (TypeError, ValueError):
            pass
    return value


def read_json_file(path: Path) -> Any:
    """Read strict JSON, rejecting non-standard constants such as NaN."""

    def reject_constant(value: str) -> None:
        raise CliError(f"non-standard JSON constant is not allowed: {value}")

    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle, parse_constant=reject_constant)
    except json.JSONDecodeError as exc:
        raise CliError(f"invalid JSON in {path.name}: {exc}") from exc


def emit_json(payload: Any, output: str | None, *, force: bool = False) -> None:
    """Print JSON or atomically write it to a safe relative path."""

    serializable = truncate_value(payload)
    text = json.dumps(serializable, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if output is None:
        print(text, end="")
        return

    destination = safe_relative_path(output, label="output path")
    if destination.exists() and (destination.is_symlink() or destination.is_dir()):
        raise CliError(f"output path is not a regular file: {output}")
    if destination.exists() and not force:
        raise CliError(f"output already exists: {output}; pass --force to replace it")

    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            handle.write(text)
            temporary_name = handle.name
        os.replace(temporary_name, destination)
    finally:
        if temporary_name is not None:
            Path(temporary_name).unlink(missing_ok=True)

````

<a id="resource-2b5d125e5ad473c9"></a>

### `scripts/benchmark_evaluation.py`

<!-- embedded-resource: {"path":"scripts/benchmark_evaluation.py","encoding":"utf-8","bytes":13327,"sha256":"821c3f05b0752ecc93852251c2e72d6e5e066c7d14fb1e9975d0d41cc5ed667c"} -->
````python
#!/usr/bin/env python3
"""Plan or explicitly evaluate user-supplied TDC benchmark predictions."""

from __future__ import annotations

import argparse
import importlib
import math
import sys
from pathlib import Path
from typing import Any

from _common import (
    CliError,
    bounded_int,
    canonical_name,
    emit_json,
    load_pytdc_metadata,
    read_json_file,
    safe_directory,
    safe_input_file,
)


# Docking is intentionally excluded: its evaluation can invoke specialized oracles.
GROUPS: dict[str, tuple[str, str]] = {
    "admet_group": ("tdc.benchmark_group", "admet_group"),
    "drugcombo_group": ("tdc.benchmark_group", "drugcombo_group"),
    "dti_dg_group": ("tdc.benchmark_group", "dti_dg_group"),
}

MAX_PREDICTION_FILE_BYTES = 50 * 1024 * 1024
MAX_PREDICTION_VALUES = 5_000_000
MAX_RUNS = 100


def benchmark_names(metadata: Any, group: str) -> list[str]:
    return [
        name
        for names in metadata.benchmark_names[group].values()
        for name in names
    ]


def validate_seeds(seeds: list[int]) -> list[int]:
    if not seeds:
        raise CliError("at least one seed is required")
    if len(seeds) > MAX_RUNS:
        raise CliError(f"at most {MAX_RUNS} seeds are allowed")
    if len(set(seeds)) != len(seeds):
        raise CliError("seeds must be unique")
    if any(seed < 0 for seed in seeds):
        raise CliError("seeds must be non-negative")
    return seeds


def _validate_values(values: Any, dataset: str) -> list[float]:
    if not isinstance(values, list) or not values:
        raise CliError(f"predictions for {dataset} must be a non-empty JSON array")
    checked: list[float] = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise CliError(f"predictions for {dataset} must contain only numbers")
        number = float(value)
        if not math.isfinite(number):
            raise CliError(f"predictions for {dataset} must be finite")
        checked.append(number)
    return checked


def normalize_prediction_mapping(
    value: Any,
    *,
    available: list[str],
    selected_dataset: str | None,
) -> tuple[dict[str, list[float]], int]:
    if not isinstance(value, dict) or not value:
        raise CliError("each prediction run must be a non-empty JSON object")
    normalized: dict[str, list[float]] = {}
    total = 0
    for query, predictions in value.items():
        if not isinstance(query, str):
            raise CliError("benchmark names in prediction objects must be strings")
        dataset = canonical_name(query, available, "benchmark")
        if dataset in normalized:
            raise CliError(f"duplicate benchmark after name normalization: {dataset!r}")
        if selected_dataset is not None and dataset != selected_dataset:
            raise CliError(
                f"prediction object contains {dataset!r}, but --dataset selects "
                f"{selected_dataset!r}"
            )
        checked = _validate_values(predictions, dataset)
        normalized[dataset] = checked
        total += len(checked)
    if selected_dataset is not None and selected_dataset not in normalized:
        raise CliError(f"prediction object is missing {selected_dataset!r}")
    return normalized, total


def normalize_predictions(
    payload: Any,
    *,
    mode: str,
    available: list[str],
    selected_dataset: str | None,
) -> tuple[dict[str, list[float]] | list[dict[str, list[float]]], list[int | None]]:
    """Validate the documented single-run or evaluate_many JSON shape."""

    if mode == "single":
        if isinstance(payload, dict) and "predictions" in payload:
            payload = payload["predictions"]
        mapping, total = normalize_prediction_mapping(
            payload, available=available, selected_dataset=selected_dataset
        )
        if total > MAX_PREDICTION_VALUES:
            raise CliError("prediction value limit exceeded")
        return mapping, [None]

    runs = payload.get("runs") if isinstance(payload, dict) else payload
    if not isinstance(runs, list):
        raise CliError(
            "many-run JSON must be a list or an object with a `runs` list"
        )
    if not 5 <= len(runs) <= MAX_RUNS:
        raise CliError(
            "evaluate_many requires at least five and at most "
            f"{MAX_RUNS} prediction runs"
        )

    normalized_runs: list[dict[str, list[float]]] = []
    run_seeds: list[int | None] = []
    total = 0
    for index, run in enumerate(runs):
        if not isinstance(run, dict):
            raise CliError(f"run {index} must be a JSON object")
        if "predictions" in run:
            predictions = run["predictions"]
            seed = run.get("seed")
            if seed is not None and (
                isinstance(seed, bool) or not isinstance(seed, int) or seed < 0
            ):
                raise CliError(f"run {index} seed must be a non-negative integer")
        else:
            predictions = run
            seed = None
        mapping, count = normalize_prediction_mapping(
            predictions, available=available, selected_dataset=selected_dataset
        )
        if normalized_runs:
            if mapping.keys() != normalized_runs[0].keys():
                raise CliError("every run must contain the same benchmarks")
            if any(len(mapping[name]) != len(normalized_runs[0][name]) for name in mapping):
                raise CliError("each benchmark must have the same prediction count in every run")
        normalized_runs.append(mapping)
        run_seeds.append(seed)
        total += count
        if total > MAX_PREDICTION_VALUES:
            raise CliError("prediction value limit exceeded")

    supplied_seeds = [seed for seed in run_seeds if seed is not None]
    if supplied_seeds and len(supplied_seeds) != len(run_seeds):
        raise CliError("either provide a seed for every run or for none")
    if len(set(supplied_seeds)) != len(supplied_seeds):
        raise CliError("run seeds must be unique")
    return normalized_runs, run_seeds


def build_plan(
    *,
    group: str,
    dataset: str | None,
    seeds: list[int],
    data_dir: Path,
    package_version: str,
    metric: str | None,
    prediction_summary: dict[str, Any] | None,
) -> dict[str, Any]:
    return {
        "action": "plan",
        "acknowledgement_required": "--execute",
        "benchmark_group": group,
        "data_directory": str(data_dir),
        "dataset": dataset,
        "download_performed": False,
        "metric_from_package_metadata": metric,
        "network_and_storage": (
            "Constructing a BenchmarkGroup downloads/extracts the group archive "
            "under data_directory if no local copy is found."
        ),
        "package": "PyTDC",
        "package_version": package_version,
        "prediction_input": prediction_summary,
        "protocol_note": (
            "TDC documents at least five independent runs for leaderboard "
            "mean/standard-deviation reporting; these seeds label the plan only."
        ),
        "seeds": seeds,
    }


def execute_evaluation(
    *,
    group: str,
    dataset: str | None,
    mode: str,
    predictions: dict[str, list[float]] | list[dict[str, list[float]]],
    run_seeds: list[int | None],
    data_dir: Path,
    package_version: str,
) -> dict[str, Any]:
    module_name, class_name = GROUPS[group]
    group_class = getattr(importlib.import_module(module_name), class_name)
    benchmark_group = group_class(path=str(data_dir))
    runs = [predictions] if mode == "single" else predictions
    for name, values in runs[0].items():
        expected = len(benchmark_group.get(name)["test"])
        if any(len(run[name]) != expected for run in runs):
            raise CliError(
                f"{name} requires {expected} test predictions in exact test-row order"
            )
    if mode == "single":
        results = benchmark_group.evaluate(predictions)
        run_count = 1
    else:
        results = benchmark_group.evaluate_many(predictions)
        run_count = len(predictions)
    if isinstance(results, Exception):
        raise CliError(str(results))
    return {
        "action": "executed",
        "benchmark_group": group,
        "data_directory": str(data_dir),
        "dataset": dataset,
        "download_acknowledged": True,
        "mode": mode,
        "package": "PyTDC",
        "package_version": package_version,
        "results": results,
        "run_count": run_count,
        "run_seeds": run_seeds,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Plan a non-docking TDC BenchmarkGroup evaluation, or pass --execute "
            "with bounded JSON predictions to acknowledge group download/cache use. "
            "No dummy labels or predictions are generated."
        )
    )
    parser.add_argument(
        "--group",
        choices=tuple(GROUPS),
        default="admet_group",
        help="benchmark group (default: admet_group)",
    )
    parser.add_argument("--dataset", help="optional exact benchmark name")
    parser.add_argument(
        "--mode",
        choices=("single", "many"),
        default="many",
        help="call evaluate or evaluate_many (default: many)",
    )
    parser.add_argument(
        "--seeds",
        nargs="+",
        type=bounded_int(0, 4_294_967_295),
        default=[1, 2, 3, 4, 5],
        help="independent run seeds for the plan (default: 1 2 3 4 5)",
    )
    parser.add_argument(
        "--predictions",
        help=(
            "bounded JSON input. Single mode: {dataset: [values]}. Many mode: "
            "[{dataset: [values]}, ...] or {runs: [{seed, predictions}, ...]}"
        ),
    )
    parser.add_argument(
        "--data-dir",
        default=".pytdc-benchmarks",
        help="relative benchmark cache directory (default: .pytdc-benchmarks)",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="acknowledge network/storage use and evaluate supplied predictions",
    )
    parser.add_argument("--output", help="write JSON to a relative workspace path")
    parser.add_argument(
        "--force", action="store_true", help="replace an existing --output file"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.execute and not args.predictions:
        parser.error("--execute requires --predictions")

    try:
        seeds = validate_seeds(args.seeds)
        metadata, package_version = load_pytdc_metadata()
        group = canonical_name(args.group, GROUPS, "benchmark group")
        registry_group = canonical_name(
            group, metadata.benchmark_names, "package benchmark group"
        )
        available = benchmark_names(metadata, registry_group)
        dataset = (
            canonical_name(args.dataset, available, "benchmark")
            if args.dataset
            else None
        )
        metric = (
            metadata.bm_metric_names.get(registry_group, {}).get(dataset)
            if dataset
            else None
        )
        data_dir = safe_directory(
            args.data_dir,
            label="benchmark data directory",
            create=args.execute,
        )

        normalized: (
            dict[str, list[float]] | list[dict[str, list[float]]] | None
        ) = None
        run_seeds: list[int | None] = []
        prediction_summary: dict[str, Any] | None = None
        if args.predictions:
            prediction_path = safe_input_file(
                args.predictions,
                max_bytes=MAX_PREDICTION_FILE_BYTES,
                label="prediction input",
            )
            payload = read_json_file(prediction_path)
            normalized, run_seeds = normalize_predictions(
                payload,
                mode=args.mode,
                available=available,
                selected_dataset=dataset,
            )
            prediction_summary = {
                "mode": args.mode,
                "path": str(prediction_path),
                "run_count": 1 if args.mode == "single" else len(normalized),
                "validated": True,
            }

        if args.execute:
            if normalized is None:
                raise CliError("--execute requires validated predictions")
            result = execute_evaluation(
                group=group,
                dataset=dataset,
                mode=args.mode,
                predictions=normalized,
                run_seeds=run_seeds,
                data_dir=data_dir,
                package_version=package_version,
            )
        else:
            result = build_plan(
                group=group,
                dataset=dataset,
                seeds=seeds,
                data_dir=data_dir,
                package_version=package_version,
                metric=metric,
                prediction_summary=prediction_summary,
            )
        emit_json(result, args.output, force=args.force)
    except (CliError, ImportError, OSError, TypeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-5cf510b7a762f215"></a>

### `scripts/cache_audit.py`

<!-- embedded-resource: {"path":"scripts/cache_audit.py","encoding":"utf-8","bytes":4596,"sha256":"8525adb221fe0a5cdf87475f10db1317bc74015ee5719e34de0a2c2b92523db9"} -->
````python
#!/usr/bin/env python3
"""Create a bounded, read-only manifest of a local PyTDC data directory."""

from __future__ import annotations

import argparse
import heapq
import os
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from _common import CliError, bounded_int, emit_json, safe_directory


def audit_cache(root: Path, *, max_files: int, largest_limit: int) -> dict[str, Any]:
    """Inspect regular files without following symbolic links."""

    extension_counts: Counter[str] = Counter()
    largest: list[tuple[int, str]] = []
    errors: list[str] = []
    file_count = 0
    directory_count = 0
    symlink_count = 0
    total_bytes = 0
    scan_complete = True

    def on_error(error: OSError) -> None:
        nonlocal scan_complete
        scan_complete = False
        if len(errors) < 20:
            errors.append(str(error))

    for current, directories, files in os.walk(
        root, topdown=True, followlinks=False, onerror=on_error
    ):
        directory_count += 1
        current_path = Path(current)
        kept_directories: list[str] = []
        for name in sorted(directories):
            candidate = current_path / name
            if candidate.is_symlink():
                symlink_count += 1
            else:
                kept_directories.append(name)
        directories[:] = kept_directories

        for name in sorted(files):
            candidate = current_path / name
            if candidate.is_symlink():
                symlink_count += 1
                continue
            if file_count >= max_files:
                scan_complete = False
                break
            try:
                stat = candidate.stat(follow_symlinks=False)
            except OSError as exc:
                on_error(exc)
                continue
            if not candidate.is_file():
                continue

            relative = candidate.relative_to(root).as_posix()
            size = stat.st_size
            file_count += 1
            total_bytes += size
            extension_counts[candidate.suffix.lower() or "<none>"] += 1
            item = (size, relative)
            if largest_limit == 0:
                continue
            if len(largest) < largest_limit:
                heapq.heappush(largest, item)
            elif item > largest[0]:
                heapq.heapreplace(largest, item)
        if not scan_complete and file_count >= max_files:
            break

    return {
        "cache_directory": str(root),
        "directory_count": directory_count,
        "download_performed": False,
        "errors": errors,
        "extension_counts": dict(sorted(extension_counts.items())),
        "file_count": file_count,
        "largest_files": [
            {"bytes": size, "path": relative}
            for size, relative in sorted(largest, reverse=True)
        ],
        "max_files": max_files,
        "scan_complete": scan_complete,
        "symlink_count_skipped": symlink_count,
        "total_bytes": total_bytes,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Audit an existing PyTDC data/oracle directory without network access. "
            "Symbolic links are skipped and output is bounded."
        )
    )
    parser.add_argument(
        "--cache-dir",
        default="data",
        help="existing relative directory to inspect (default: data)",
    )
    parser.add_argument(
        "--max-files",
        type=bounded_int(1, 1_000_000),
        default=100_000,
        help="stop after this many files (default: 100000)",
    )
    parser.add_argument(
        "--largest",
        type=bounded_int(0, 100),
        default=20,
        help="include at most this many largest files (default: 20)",
    )
    parser.add_argument("--output", help="write JSON to a relative workspace path")
    parser.add_argument(
        "--force", action="store_true", help="replace an existing --output file"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        root = safe_directory(
            args.cache_dir, label="cache directory", must_exist=True
        )
        result = audit_cache(
            root, max_files=args.max_files, largest_limit=args.largest
        )
        emit_json(result, args.output, force=args.force)
    except (CliError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-4764ff324ffc8312"></a>

### `scripts/discover_metadata.py`

<!-- embedded-resource: {"path":"scripts/discover_metadata.py","encoding":"utf-8","bytes":5066,"sha256":"e761eb71b2c7c131db661920e252d88ef72402004e3445055487a344dace1e0f"} -->
````python
#!/usr/bin/env python3
"""Discover PyTDC registries without constructing loaders or downloading data."""

from __future__ import annotations

import argparse
import sys
from typing import Any, Iterable

from _common import (
    CliError,
    bounded_int,
    canonical_name,
    emit_json,
    load_pytdc_metadata,
)


def _window(values: Iterable[Any], offset: int, limit: int) -> dict[str, Any]:
    items = list(values)
    selected = items[offset : offset + limit]
    return {
        "items": selected,
        "limit": limit,
        "offset": offset,
        "returned": len(selected),
        "total": len(items),
        "truncated": offset + len(selected) < len(items),
    }


def collect_metadata(
    metadata: Any,
    package_version: str,
    *,
    kind: str,
    task: str | None,
    offset: int,
    limit: int,
) -> dict[str, Any]:
    """Collect a bounded view of the installed metadata registries."""

    dataset_registry = dict(metadata.dataset_names)
    if task is not None:
        task = canonical_name(task, dataset_registry, "task")

    sections: dict[str, Any] = {}
    requested = (
        ["tasks", "datasets", "benchmarks", "evaluators", "oracles"]
        if kind == "all"
        else [kind]
    )

    if "tasks" in requested:
        sections["tasks"] = _window(
            (
                {"task": name, "dataset_count": len(names)}
                for name, names in dataset_registry.items()
            ),
            offset,
            limit,
        )

    if "datasets" in requested:
        if task is not None:
            values = (
                {"task": task, "dataset": name}
                for name in dataset_registry[task]
            )
        else:
            values = (
                {"task": task_name, "dataset": dataset_name}
                for task_name, names in dataset_registry.items()
                for dataset_name in names
            )
        sections["datasets"] = _window(values, offset, limit)

    if "benchmarks" in requested:
        values = (
            {
                "group": group_name,
                "task": task_name,
                "benchmark": benchmark_name,
            }
            for group_name, task_map in metadata.benchmark_names.items()
            for task_name, names in task_map.items()
            for benchmark_name in names
        )
        sections["benchmarks"] = _window(values, offset, limit)

    if "evaluators" in requested:
        sections["evaluators"] = _window(
            ({"name": name} for name in dict.fromkeys(metadata.evaluator_name)),
            offset,
            limit,
        )

    if "oracles" in requested:
        sections["oracles"] = _window(
            ({"name": name} for name in dict.fromkeys(metadata.oracle_names)),
            offset,
            limit,
        )

    return {
        "download_performed": False,
        "kind": kind,
        "package": "PyTDC",
        "package_version": package_version,
        "source": "installed tdc.metadata registry",
        "task_filter": task,
        **sections,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Read task, dataset, benchmark, evaluator, and oracle names from the "
            "installed PyTDC metadata module. This command never instantiates a "
            "loader or downloads a dataset/model."
        )
    )
    parser.add_argument(
        "--kind",
        choices=("tasks", "datasets", "benchmarks", "evaluators", "oracles", "all"),
        default="tasks",
        help="registry to show (default: tasks)",
    )
    parser.add_argument("--task", help="exact task filter for --kind datasets")
    parser.add_argument(
        "--offset",
        type=bounded_int(0, 1_000_000),
        default=0,
        help="skip this many registry entries (default: 0)",
    )
    parser.add_argument(
        "--limit",
        type=bounded_int(1, 500),
        default=50,
        help="maximum entries returned per section (default: 50; max: 500)",
    )
    parser.add_argument("--output", help="write JSON to a relative workspace path")
    parser.add_argument(
        "--force", action="store_true", help="replace an existing --output file"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.task and args.kind not in {"datasets", "all"}:
        parser.error("--task is only valid with --kind datasets or --kind all")

    try:
        metadata, package_version = load_pytdc_metadata()
        result = collect_metadata(
            metadata,
            package_version,
            kind=args.kind,
            task=args.task,
            offset=args.offset,
            limit=args.limit,
        )
        emit_json(result, args.output, force=args.force)
    except (CliError, OSError, TypeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-e76a4e9bffc8c968"></a>

### `scripts/load_and_split_data.py`

<!-- embedded-resource: {"path":"scripts/load_and_split_data.py","encoding":"utf-8","bytes":13849,"sha256":"dff84d0a97fa83e809e0033c440c3574452feeeed18daffd6604f0952503873e"} -->
````python
#!/usr/bin/env python3
"""Plan or explicitly execute one bounded PyTDC dataset split."""

from __future__ import annotations

import argparse
import importlib
import itertools
import sys
from pathlib import Path
from typing import Any

from _common import (
    CliError,
    bounded_int,
    canonical_name,
    emit_json,
    load_pytdc_metadata,
    safe_directory,
    truncate_value,
    validate_fractions,
)


# Public imports verified against the PyTDC 1.1.15 source distribution.
TASKS: dict[str, tuple[str, str, str]] = {
    "ADME": ("tdc.single_pred", "ADME", "ADME"),
    "CRISPROutcome": ("tdc.single_pred", "CRISPROutcome", "CRISPROutcome"),
    "Develop": ("tdc.single_pred", "Develop", "Develop"),
    "Epitope": ("tdc.single_pred", "Epitope", "Epitope"),
    "HTS": ("tdc.single_pred", "HTS", "HTS"),
    "Paratope": ("tdc.single_pred", "Paratope", "Paratope"),
    "QM": ("tdc.single_pred", "QM", "QM"),
    "Tox": ("tdc.single_pred", "Tox", "Tox"),
    "Yields": ("tdc.single_pred", "Yields", "Yields"),
    "AntibodyAff": ("tdc.multi_pred", "AntibodyAff", "AntibodyAff"),
    "Catalyst": ("tdc.multi_pred", "Catalyst", "Catalyst"),
    "DDI": ("tdc.multi_pred", "DDI", "DDI"),
    "DrugRes": ("tdc.multi_pred", "DrugRes", "DrugRes"),
    "DrugSyn": ("tdc.multi_pred", "DrugSyn", "DrugSyn"),
    "DTI": ("tdc.multi_pred", "DTI", "DTI"),
    "GDA": ("tdc.multi_pred", "GDA", "GDA"),
    "MTI": ("tdc.multi_pred", "MTI", "MTI"),
    "PeptideMHC": ("tdc.multi_pred", "PeptideMHC", "PeptideMHC"),
    "PPI": ("tdc.multi_pred", "PPI", "PPI"),
    "ProteinPeptide": ("tdc.multi_pred", "ProteinPeptide", "ProteinPeptide"),
    "TCREpitopeBinding": (
        "tdc.multi_pred",
        "TCREpitopeBinding",
        "TCREpitopeBinding",
    ),
    "TrialOutcome": ("tdc.multi_pred", "TrialOutcome", "TrialOutcome"),
    "MolGen": ("tdc.generation", "MolGen", "MolGen"),
    "Reaction": ("tdc.generation", "Reaction", "Reaction"),
    "RetroSyn": ("tdc.generation", "RetroSyn", "RetroSyn"),
}

SPLIT_METHODS = ("random", "scaffold", "cold_split", "combination", "time")


def normalize_columns(values: list[str] | None) -> list[str]:
    columns: list[str] = []
    for value in values or []:
        columns.extend(part.strip() for part in value.split(",") if part.strip())
    columns = list(dict.fromkeys(columns))
    if len(columns) > 8:
        raise CliError("at most eight cold-split columns may be specified")
    return columns


def validate_label(task: str, dataset: str, label: str | None) -> str | None:
    """Resolve multi-label targets from the download-free upstream registry."""
    from tdc.utils import dataset2target_lists

    choices = dataset2target_lists.get(dataset, [])
    if choices:
        if TASKS[task][0] == "tdc.generation" or task in {"DrugSyn", "TCREpitopeBinding"}:
            raise CliError(f"{task}/{dataset} has no supported label-selecting constructor")
        if label is None:
            raise CliError(f"{dataset} requires --label-name; available: {', '.join(choices[:20])}")
        return canonical_name(label, choices, "label")
    if label is not None:
        raise CliError(f"{dataset} has no target list in the reviewed package registry")
    return None


def validate_request(
    *,
    task_query: str,
    dataset_query: str,
    method: str,
    columns: list[str],
    time_column: str | None,
    metadata: Any,
) -> tuple[str, str]:
    """Resolve exact registry names and reject unsupported split combinations."""

    task = canonical_name(task_query, TASKS, "task")
    module_name, _, registry_key = TASKS[task]
    registry_key = canonical_name(registry_key, metadata.dataset_names, "task registry")
    dataset = canonical_name(
        dataset_query, metadata.dataset_names[registry_key], f"{task} dataset"
    )

    if method == "scaffold" and task not in {"ADME", "Tox", "HTS"}:
        raise CliError(
            "the official generic scaffold-split documentation limits this method "
            "to the molecule-based ADME, Tox, and HTS single-instance tasks"
        )
    if method == "cold_split":
        if module_name != "tdc.multi_pred":
            raise CliError("cold_split is only exposed by multi-instance loaders")
        if not columns:
            raise CliError("cold_split requires one or more --column values")
    elif columns:
        raise CliError("--column is only valid with --method cold_split")

    if method == "combination" and task != "DrugSyn":
        raise CliError(
            "the built-in combination split is documented for DrugSyn combination data"
        )

    if method == "time":
        if not (
            task == "DTI"
            and dataset.casefold() == "bindingdb_patent"
            and time_column
        ):
            raise CliError(
                "the verified built-in temporal case is DTI/BindingDB_Patent and "
                "requires --time-column (normally Year)"
            )
    elif time_column:
        raise CliError("--time-column is only valid with --method time")

    if module_name == "tdc.generation" and method != "random":
        raise CliError("the verified MolGen/Reaction/RetroSyn loaders expose random split")
    return task, dataset


def build_plan(
    *,
    task: str,
    dataset: str,
    method: str,
    seed: int,
    fractions: tuple[float, float, float],
    columns: list[str],
    time_column: str | None,
    data_dir: Path,
    package_version: str,
    label_name: str | None = None,
) -> dict[str, Any]:
    return {
        "action": "plan",
        "acknowledgement_required": "--execute",
        "data_directory": str(data_dir),
        "dataset": dataset,
        "label_name": label_name,
        "download_performed": False,
        "network_and_storage": (
            "Constructing the loader may contact TDC/Harvard Dataverse and write "
            "the complete dataset under data_directory."
        ),
        "package": "PyTDC",
        "package_version": package_version,
        "split": {
            "cold_columns": columns,
            "fractions": list(fractions),
            "method": method,
            "seed": seed,
            "time_column": time_column,
        },
        "task": task,
    }


def _summarize_frame(frame: Any, preview: int) -> dict[str, Any]:
    summary: dict[str, Any] = {"rows": len(frame)}
    if hasattr(frame, "columns"):
        summary["columns"] = [str(column) for column in list(frame.columns)[:100]]
    if preview and hasattr(frame, "head") and hasattr(frame, "to_dict"):
        records = frame.head(preview).to_dict(orient="records")
        summary["preview"] = truncate_value(records)
    return summary


def _audit_cold_columns(
    split: dict[str, Any], columns: list[str]
) -> dict[str, Any]:
    """Report exact-value overlap; this is not a general leakage proof."""

    audit: dict[str, Any] = {}
    partitions = ("train", "valid", "test")
    for column in columns:
        missing = [
            name
            for name in partitions
            if not hasattr(split[name], "columns") or column not in split[name].columns
        ]
        if missing:
            audit[column] = {"missing_from": missing}
            continue
        values = {
            name: set(str(value) for value in split[name][column].dropna().unique())
            for name in partitions
        }
        audit[column] = {
            "distinct_values": {name: len(items) for name, items in values.items()},
            "pairwise_overlap_counts": {
                f"{left}:{right}": len(values[left] & values[right])
                for left, right in itertools.combinations(partitions, 2)
            },
        }
    return audit


def execute_split(
    *,
    task: str,
    dataset: str,
    method: str,
    seed: int,
    fractions: tuple[float, float, float],
    columns: list[str],
    time_column: str | None,
    data_dir: Path,
    preview: int,
    package_version: str,
    label_name: str | None = None,
) -> dict[str, Any]:
    """Instantiate a loader only after the caller acknowledges the download."""

    module_name, class_name, _ = TASKS[task]
    task_class = getattr(importlib.import_module(module_name), class_name)
    constructor_kwargs = {"label_name": label_name} if label_name is not None else {}
    loader = task_class(name=dataset, path=str(data_dir), **constructor_kwargs)

    split_kwargs: dict[str, Any] = {
        "method": method,
        "seed": seed,
        "frac": list(fractions),
    }
    if method == "cold_split":
        split_kwargs["column_name"] = columns
    if method == "time":
        split_kwargs["time_column"] = time_column
    split = loader.get_split(**split_kwargs)

    expected = {"train", "valid", "test"}
    if not isinstance(split, dict) or not expected.issubset(split):
        raise CliError("PyTDC returned an unexpected split structure")

    result: dict[str, Any] = {
        "action": "executed",
        "data_directory": str(data_dir),
        "dataset": dataset,
        "label_name": label_name,
        "download_acknowledged": True,
        "package": "PyTDC",
        "package_version": package_version,
        "partitions": {
            name: _summarize_frame(split[name], preview)
            for name in ("train", "valid", "test")
        },
        "split": {
            "cold_columns": columns,
            "fractions": list(fractions),
            "method": method,
            "seed": seed,
            "time_column": time_column,
        },
        "task": task,
    }
    if method == "cold_split":
        result["cold_column_audit"] = _audit_cold_columns(split, columns)
        result["cold_column_audit_note"] = (
            "Counts cover exact values in requested columns only; zero overlap is "
            "not a blanket claim that all biological or chemical leakage is absent."
        )
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Validate and plan a PyTDC dataset split. The default is download-free; "
            "pass --execute to acknowledge that loader construction may download "
            "and cache the full dataset."
        )
    )
    parser.add_argument("--task", required=True, help="exact public PyTDC task class")
    parser.add_argument("--dataset", required=True, help="exact package-registry name")
    parser.add_argument("--label-name", help="required target for a multi-label dataset")
    parser.add_argument(
        "--method",
        choices=SPLIT_METHODS,
        default="random",
        help="split method (default: random)",
    )
    parser.add_argument(
        "--column",
        action="append",
        help="cold-split column; repeat or pass comma-separated values",
    )
    parser.add_argument("--time-column", help="time column for --method time")
    parser.add_argument(
        "--frac",
        nargs=3,
        type=float,
        metavar=("TRAIN", "VALID", "TEST"),
        default=(0.7, 0.1, 0.2),
        help="split fractions summing to 1 (default: 0.7 0.1 0.2)",
    )
    parser.add_argument(
        "--seed",
        type=bounded_int(0, 4_294_967_295),
        default=42,
        help="non-negative split seed (default: 42)",
    )
    parser.add_argument(
        "--data-dir",
        default=".pytdc-data",
        help="relative cache directory (default: .pytdc-data)",
    )
    parser.add_argument(
        "--preview",
        type=bounded_int(0, 10),
        default=0,
        help="include at most this many bounded rows per partition (default: 0)",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="acknowledge network/storage use and construct the loader",
    )
    parser.add_argument("--output", help="write JSON to a relative workspace path")
    parser.add_argument(
        "--force", action="store_true", help="replace an existing --output file"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        fractions = validate_fractions(args.frac)
        columns = normalize_columns(args.column)
        metadata, package_version = load_pytdc_metadata()
        task, dataset = validate_request(
            task_query=args.task,
            dataset_query=args.dataset,
            method=args.method,
            columns=columns,
            time_column=args.time_column,
            metadata=metadata,
        )
        label_name = validate_label(task, dataset, args.label_name)
        data_dir = safe_directory(
            args.data_dir,
            label="data directory",
            create=args.execute,
        )
        if args.execute:
            result = execute_split(
                task=task,
                dataset=dataset,
                method=args.method,
                seed=args.seed,
                fractions=fractions,
                columns=columns,
                time_column=args.time_column,
                data_dir=data_dir,
                preview=args.preview,
                package_version=package_version,
                label_name=label_name,
            )
        else:
            result = build_plan(
                task=task,
                dataset=dataset,
                method=args.method,
                seed=args.seed,
                fractions=fractions,
                columns=columns,
                time_column=args.time_column,
                data_dir=data_dir,
                package_version=package_version,
                label_name=label_name,
            )
        emit_json(result, args.output, force=args.force)
    except (CliError, ImportError, OSError, TypeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-d14b6b252c4d06c0"></a>

### `scripts/molecular_generation.py`

<!-- embedded-resource: {"path":"scripts/molecular_generation.py","encoding":"utf-8","bytes":14254,"sha256":"128701240a4f5d5258cf6ab12d6ac96166353551f6fb914c060da3eee4f2bbd2"} -->
````python
#!/usr/bin/env python3
"""Safely plan PyTDC molecule data access or bounded oracle scoring."""

from __future__ import annotations

import argparse
import contextlib
import os
import sys
from pathlib import Path
from typing import Any, Iterator

from _common import (
    CliError,
    bounded_int,
    canonical_name,
    emit_json,
    load_pytdc_metadata,
    safe_directory,
    safe_input_file,
    truncate_value,
    validate_fractions,
)


LOCAL_SCALAR_ORACLES = {"qed"}
# LogP and SA are listed as "trivial" upstream, but their 1.1.15 implementation
# lazily downloads the fpscores artifact through calculateScore().
CHECKPOINT_ORACLES = {
    "logp",
    "sa",
    "drd2",
    "gsk3b",
    "jnk3",
    "cyp3a4_veith",
}
MAX_SMILES_FILE_BYTES = 1 * 1024 * 1024


@contextlib.contextmanager
def _working_directory(path: Path) -> Iterator[None]:
    original = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(original)


def classify_oracle(metadata: Any, query: str) -> tuple[str, str]:
    name = canonical_name(query, metadata.oracle_names, "oracle")
    if name in LOCAL_SCALAR_ORACLES:
        return name, "local_scalar"
    if name in CHECKPOINT_ORACLES:
        return name, "checkpoint_download"
    if name in set(metadata.download_oracle_names):
        return name, "unsupported_checkpoint"
    if name in set(metadata.distribution_oracles):
        return name, "distribution_metric"
    if name in set(metadata.download_receptor_oracle_name):
        return name, "receptor_or_docking"
    if name in set(metadata.synthetic_oracle_name):
        return name, "remote_service"
    return name, "specialized_or_composite"


def load_smiles(
    direct: list[str] | None,
    input_path: str | None,
    *,
    max_molecules: int,
) -> list[str]:
    values = list(direct or [])
    if input_path:
        path = safe_input_file(
            input_path,
            max_bytes=MAX_SMILES_FILE_BYTES,
            label="SMILES input",
        )
        with path.open("r", encoding="utf-8") as handle:
            values.extend(line.strip() for line in handle if line.strip())
    if not values:
        raise CliError("provide at least one --smiles or --input line")
    if len(values) > max_molecules:
        raise CliError(
            f"received {len(values)} molecules; --max-molecules is {max_molecules}"
        )
    if any(len(value) > 4096 for value in values):
        raise CliError("each SMILES string is limited to 4096 characters")
    return values


def score_plan(
    *,
    oracle: str,
    category: str,
    smiles_count: int,
    runtime_dir: Path,
    package_version: str,
    download_acknowledged: bool,
) -> dict[str, Any]:
    return {
        "action": "plan",
        "acknowledgement_required": (
            "--execute"
            if category == "local_scalar"
            else "--execute --download (only supported checkpoint oracles)"
        ),
        "download_acknowledged": download_acknowledged,
        "download_performed": False,
        "oracle": oracle,
        "oracle_category": category,
        "package": "PyTDC",
        "package_version": package_version,
        "runtime_directory": str(runtime_dir),
        "score_direction": "not assumed; consult the exact oracle documentation",
        "smiles_count": smiles_count,
    }


def execute_scores(
    *,
    oracle_name: str,
    category: str,
    smiles: list[str],
    runtime_dir: Path,
    download_acknowledged: bool,
    package_version: str,
) -> dict[str, Any]:
    if category == "checkpoint_download" and not download_acknowledged:
        raise CliError(
            f"{oracle_name} may download a model checkpoint; pass --download "
            "together with --execute to acknowledge this"
        )
    if category not in {"local_scalar", "checkpoint_download"}:
        raise CliError(
            "this helper executes only local QED or the explicitly acknowledged "
            "LogP/SA/DRD2/GSK3B/JNK3/CYP3A4_Veith checkpoint-backed oracles; "
            "remote services, docking, distribution, and composite oracles are "
            "intentionally not called"
        )

    from tdc import Oracle  # Lazy optional import.
    from rdkit import Chem

    # Empty SMILES parses as a zero-atom molecule; it is not a scorable structure.
    valid = []
    for value in smiles:
        molecule = Chem.MolFromSmiles(value)
        valid.append(molecule is not None and molecule.GetNumAtoms() > 0)
    valid_smiles = [value for value, ok in zip(smiles, valid) if ok]

    with _working_directory(runtime_dir):
        if valid_smiles:
            oracle = Oracle(name=oracle_name, num_max_call=len(valid_smiles))
            scores = oracle(valid_smiles)
        else:
            scores = []
    if not isinstance(scores, list) or len(scores) != len(valid_smiles):
        raise CliError("PyTDC returned an unexpected oracle result shape")
    score_iter = iter(scores)

    return {
        "action": "executed",
        "download_acknowledged": download_acknowledged,
        "oracle": oracle_name,
        "oracle_category": category,
        "package": "PyTDC",
        "package_version": package_version,
        "results": [
            {
                "index": index,
                "valid": ok,
                "score": truncate_value(next(score_iter)) if ok else None,
                "smiles": truncate_value(smiles_value),
            }
            for index, (smiles_value, ok) in enumerate(zip(smiles, valid))
        ],
        "runtime_directory": str(runtime_dir),
        "score_direction": "not assumed; results preserve input order",
    }


def dataset_plan(
    *,
    dataset: str,
    data_dir: Path,
    seed: int,
    fractions: tuple[float, float, float],
    package_version: str,
    download_acknowledged: bool,
) -> dict[str, Any]:
    return {
        "action": "plan",
        "acknowledgement_required": "--execute --download",
        "data_directory": str(data_dir),
        "dataset": dataset,
        "download_acknowledged": download_acknowledged,
        "download_performed": False,
        "network_and_storage": (
            "MolGen construction may download a complete, potentially very large "
            "molecule corpus to data_directory."
        ),
        "package": "PyTDC",
        "package_version": package_version,
        "split": {
            "fractions": list(fractions),
            "method": "random",
            "seed": seed,
        },
    }


def execute_dataset(
    *,
    dataset: str,
    data_dir: Path,
    seed: int,
    fractions: tuple[float, float, float],
    preview: int,
    package_version: str,
) -> dict[str, Any]:
    from tdc.generation import MolGen  # Lazy optional import.

    loader = MolGen(name=dataset, path=str(data_dir))
    split = loader.get_split(method="random", seed=seed, frac=list(fractions))
    expected = {"train", "valid", "test"}
    if not isinstance(split, dict) or not expected.issubset(split):
        raise CliError("PyTDC returned an unexpected MolGen split structure")

    partitions: dict[str, Any] = {}
    for name in ("train", "valid", "test"):
        frame = split[name]
        summary: dict[str, Any] = {
            "columns": [str(column) for column in list(frame.columns)[:100]],
            "rows": len(frame),
        }
        if preview:
            summary["preview"] = truncate_value(
                frame.head(preview).to_dict(orient="records")
            )
        partitions[name] = summary

    return {
        "action": "executed",
        "data_directory": str(data_dir),
        "dataset": dataset,
        "download_acknowledged": True,
        "package": "PyTDC",
        "package_version": package_version,
        "partitions": partitions,
        "split": {
            "fractions": list(fractions),
            "method": "random",
            "seed": seed,
        },
    }


def _add_output_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--output", help="write JSON to a relative workspace path")
    parser.add_argument(
        "--force", action="store_true", help="replace an existing --output file"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Plan or explicitly execute bounded PyTDC molecular workflows. This "
            "helper does not generate molecules and never calls remote-service or "
            "docking oracles."
        )
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    score = subparsers.add_parser(
        "score",
        help="plan or run bounded scalar-oracle scoring",
        description=(
            "Score bounded user-supplied SMILES. QED is local. LogP, SA, and four "
            "model-backed oracles require --download because they can fetch an "
            "artifact/checkpoint."
        ),
    )
    score.add_argument("--oracle", default="QED", help="exact package oracle name")
    score.add_argument(
        "--smiles", action="append", help="SMILES string; repeat for multiple inputs"
    )
    score.add_argument(
        "--input", help="relative UTF-8 file with one SMILES string per line"
    )
    score.add_argument(
        "--max-molecules",
        type=bounded_int(1, 500),
        default=100,
        help="maximum accepted molecules (default: 100; max: 500)",
    )
    score.add_argument(
        "--runtime-dir",
        default=".pytdc-oracles",
        help="relative directory for any acknowledged checkpoint (default: .pytdc-oracles)",
    )
    score.add_argument(
        "--execute", action="store_true", help="execute the bounded scoring call"
    )
    score.add_argument(
        "--download",
        action="store_true",
        help="acknowledge a supported model-checkpoint download",
    )
    _add_output_arguments(score)

    dataset = subparsers.add_parser(
        "dataset",
        help="plan or load/split a MolGen corpus",
        description=(
            "Plan a MolGen random split. Execution requires both --execute and "
            "--download because these corpora can be large."
        ),
    )
    dataset.add_argument("--dataset", required=True, help="exact MolGen registry name")
    dataset.add_argument(
        "--frac",
        nargs=3,
        type=float,
        metavar=("TRAIN", "VALID", "TEST"),
        default=(0.7, 0.1, 0.2),
        help="split fractions summing to 1 (default: 0.7 0.1 0.2)",
    )
    dataset.add_argument(
        "--seed",
        type=bounded_int(0, 4_294_967_295),
        default=42,
        help="non-negative random split seed (default: 42)",
    )
    dataset.add_argument(
        "--data-dir",
        default=".pytdc-molgen",
        help="relative dataset cache directory (default: .pytdc-molgen)",
    )
    dataset.add_argument(
        "--preview",
        type=bounded_int(0, 5),
        default=0,
        help="include at most this many bounded rows per partition (default: 0)",
    )
    dataset.add_argument(
        "--execute", action="store_true", help="construct and split the MolGen loader"
    )
    dataset.add_argument(
        "--download",
        action="store_true",
        help="acknowledge potentially large dataset download/storage",
    )
    _add_output_arguments(dataset)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        metadata, package_version = load_pytdc_metadata()
        if args.command == "score":
            smiles = load_smiles(
                args.smiles, args.input, max_molecules=args.max_molecules
            )
            oracle, category = classify_oracle(metadata, args.oracle)
            runtime_dir = safe_directory(
                args.runtime_dir,
                label="oracle runtime directory",
                create=args.execute,
            )
            if args.execute:
                result = execute_scores(
                    oracle_name=oracle,
                    category=category,
                    smiles=smiles,
                    runtime_dir=runtime_dir,
                    download_acknowledged=args.download,
                    package_version=package_version,
                )
            else:
                result = score_plan(
                    oracle=oracle,
                    category=category,
                    smiles_count=len(smiles),
                    runtime_dir=runtime_dir,
                    package_version=package_version,
                    download_acknowledged=args.download,
                )
        else:
            fractions = validate_fractions(args.frac)
            registry_key = canonical_name("MolGen", metadata.dataset_names, "task")
            dataset = canonical_name(
                args.dataset, metadata.dataset_names[registry_key], "MolGen dataset"
            )
            data_dir = safe_directory(
                args.data_dir,
                label="MolGen data directory",
                create=args.execute,
            )
            if args.execute:
                if not args.download:
                    raise CliError(
                        "MolGen execution may download a large corpus; pass "
                        "--download together with --execute to acknowledge it"
                    )
                result = execute_dataset(
                    dataset=dataset,
                    data_dir=data_dir,
                    seed=args.seed,
                    fractions=fractions,
                    preview=args.preview,
                    package_version=package_version,
                )
            else:
                result = dataset_plan(
                    dataset=dataset,
                    data_dir=data_dir,
                    seed=args.seed,
                    fractions=fractions,
                    package_version=package_version,
                    download_acknowledged=args.download,
                )
        emit_json(result, args.output, force=args.force)
    except (CliError, ImportError, OSError, TypeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````
