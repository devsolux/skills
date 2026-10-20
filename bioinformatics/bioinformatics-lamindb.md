---
name: bioinformatics-lamindb
description: "Manages biological datasets and models with LaminDB, including artifact registration, lineage tracking, schema validation, Bionty ontology annotation, query/search, collections, branches, storage, and workflow integrations. Use for reproducible biological data curation or a LaminDB lakehouse."
relations: "bioinformatics-anndata, bioinformatics-ontology-term-resolution, data-science-datalad, engineering-data-engineer, lab-automation-benchling-integration, lab-automation-labarchive-integration, lab-automation-protocolsio-integration"
metadata:
  category: "bioinformatics"
  display-name: "LaminDB"
  source-file: "bioinformatics/bioinformatics-lamindb.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Manages biological datasets and models with LaminDB, including artifact registration, lineage tracking, schema validation, Bionty ontology annotation, query/search, collections, branches, storage, and workflow integrations."
---

# LaminDB

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-lamindb --output /tmp/bioinformatics-lamindb-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for registering biological datasets, curating DataFrame/AnnData metadata,
querying annotated artifacts, and tracking scientific scripts or workflows.
LaminDB stores metadata in SQLite/PostgreSQL and files in configured storage;
registration alone does not establish scientific validity or FAIR compliance.

This skill targets **LaminDB 2.10.0 and Bionty 2.5.0**. The local examples were
executed on Python 3.12, pandas 3.0.6, and AnnData 0.13.2. The LaminDB release
caps AnnData at 0.13.2; preserve its dependency constraints. Install IPython for
registry synonym helpers (`add_synonym()` imports it in this release).

## Workflow

1. Confirm the intended instance, storage, and write scope with `lamin info`.
   Use a new local development directory for experiments. See
   [setup and deployment](#resource-ee245134b4d06ab5).
2. Define typed `Feature` records and a `Schema` for the biological data.
   Use registry-backed categorical dtypes for controlled vocabularies;
   `dtype=str` only checks strings. See
   [annotation and validation](#resource-9023878cfb57e4e9).
3. Review the ontology source/version and organism. Standardize only reviewed
   synonyms and preserve unresolved annotations. See
   [Bionty ontologies](#resource-f6a860a3bd5e54fc).
4. In a script or notebook, start `ln.track()`, load registered inputs, validate,
   and save outputs. `curator.validate()` returns `None` on success and raises
   `ln.errors.ValidationError` on failure. Repair, then validate again.
5. Save through the curator or a schema-aware artifact constructor. Check the
   stored schema and round-trip content; finish a successful run with `ln.finish()`.
6. Query metadata before loading content. Record artifact UIDs and schema/source
   provenance for reproducibility; a key can resolve to a newer version later.
   See [queries and streaming](#resource-8766db4e9994934d).

## Local worked example

Run in a dedicated environment and an empty project directory:

```bash
uv venv --python 3.12
uv pip install 'lamindb==2.10.0' 'bionty==2.5.0' 'ipython==9.17.1'
source .venv/bin/activate
lamin init --storage ./storage --name biology-demo --modules bionty
```

Save the following as `curate_qc.py`, then run `python curate_qc.py`:

```python
import pandas as pd
import lamindb as ln

ln.track(params={"analysis": "QC metadata curation"})
count = ln.Feature(name="gene_count", dtype=int).save()
condition = ln.Feature(name="condition", dtype=str).save()
schema = ln.Schema(
    name="qc_metadata",
    features=[count, condition],
    maximal_set=True,  # reject extra columns
).save()
df = pd.DataFrame({
    "gene_count": [120, 130],
    "condition": ["control", "treated"],
})
curator = ln.curators.DataFrameCurator(df, schema)
curator.validate()  # raises on invalid data; do not use as an if condition
artifact = curator.save_artifact(key="experiments/qc.parquet")
assert artifact.schema == schema
pd.testing.assert_frame_equal(artifact.load(), df)
ln.finish()
```

This validates table structure/types, not whether the counts satisfy assay QC.
Add assay-specific checks (units, allowed ranges, missingness, duplicate sample
IDs, batch balance) before publication or downstream analysis.

## Core objects and contracts

| Object | Purpose and important constraint |
| --- | --- |
| `Artifact` | A file/folder or serialized dataset; `cache()` gets a local path, `load()` materializes content, `open()` returns a format-specific accessor. |
| `Feature` | A typed metadata field; save its definition before `artifact.features.set_values(...)`. |
| `Schema` | Validation rules and feature membership; `maximal_set=True` rejects extras. `flexible=False` alone does not. |
| `Record`, `ULabel` | Experimental entities and simple labels. A custom term is not an ontology assertion. |
| `Run`, `Transform` | An execution and its code definition. Inputs are `run.input_artifacts`; outputs are `run.output_artifacts`. |
| `Collection` | A versioned group of artifacts; iterate `collection.artifacts.all()`. |
| `Project`, `Branch`, `Space` | Grouping, change organization, and access scope; branches do not replace permissions. |

Use `@ln.flow()` for a workflow entry point and `@ln.step()` within it. Lineage
captures tracked accesses, not arbitrary reads outside LaminDB. Review
[core concepts](#resource-1e592aa0b69e7432) for tracking, labels, and revisions.

## Failure patterns to avoid

- `Artifact.backed()`, `delete_cache()`, and `is_cached()` are absent in 2.10.0.
  Use the supported `open()`/`cache()` contracts and cache settings.
- A Parquet `open()` result is a PyArrow dataset, not a byte stream. An AnnData
  accessor is a context manager; materialize a slice with `.to_memory()`.
- There is no `Artifact.is_valid` query field. Query the exact `schema` used and
  retain validation evidence. Assigning a schema ID does not substitute for curation.
- `curator.cat.add_ontology()` and `inspect_standardize()` are absent. Define the
  feature's Bionty dtype, use source-backed records, and use `cat.standardize()`.
  For AnnData use `curator.slots["obs"].cat`, not `curator.cat`.
- Bionty `from_values()` can omit unresolved values and return unsaved records.
  Check all values explicitly and save records before linking them.
- Do not install `lamindb-wetlab` as a Lamin Labs module. Official current docs
  describe `pertdb` for perturbations and `Record` for flexible lab entities.
- Do not invent administrative commands. Current setup uses
  `lamin settings cache-dir ...`, `lamin disconnect`, and `lamin migrate deploy`;
  cloud sharing and backups require their actual documented systems.

## Integrations and verification boundary

Read [integrations](#resource-490130b9379645e9) for Nextflow `nf-lamin`, external
ML run IDs, DuckDB, Git, and links to official workflow examples. Examples requiring
private Hub access, cloud writes, external workflow services, or public ontology
downloads are illustrative/source-verified unless explicitly marked executed.

Local regression coverage includes DataFrame and AnnData curation, invalid-data
rejection, round trips, features, revisions, collection access, local Bionty
synonyms/hierarchies, and tracked input/output lineage. The release/source review
is recorded in [review sources](#resource-d7a433b4d70f9913).

Keep API keys, cloud credentials, and database passwords out of outputs. Use
workload identity or named environment variables for authenticated work. A local
trial must not change an existing instance or a shared cache.


## Runtime notes

### Environment and dependencies

Requires Python 3.10-3.14 and lamindb; examples tested on Python 3.12 with lamindb 2.10.0, bionty 2.5.0, and IPython. Local SQLite needs no login; public ontologies and remote storage require network access, and private instances require credentials.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/annotation-validation.md`](#resource-9023878cfb57e4e9)
- [`references/core-concepts.md`](#resource-1e592aa0b69e7432)
- [`references/data-management.md`](#resource-8766db4e9994934d)
- [`references/integrations.md`](#resource-490130b9379645e9)
- [`references/ontologies.md`](#resource-f6a860a3bd5e54fc)
- [`references/setup-deployment.md`](#resource-ee245134b4d06ab5)
- [`references/sources.md`](#resource-d7a433b4d70f9913)

<a id="resource-9023878cfb57e4e9"></a>

### `references/annotation-validation.md`

<!-- embedded-resource: {"path":"references/annotation-validation.md","encoding":"utf-8","bytes":6943,"sha256":"a6b0a32ca06aaa560e9b225cc2c280258a0122ad8a9d312a1cac77f82710e813"} -->
````markdown
# Annotation and validation

Targets LaminDB 2.10.0. Curation checks schema constraints and adds queryable
annotations. It does not establish correct experimental interpretation.

## Choose schema semantics explicitly

```python
import lamindb as ln

count = ln.Feature(name="gene_count", dtype=int).save()
condition = ln.Feature(name="condition", dtype=str).save()

# Require these columns; other columns can remain unvalidated.
minimal = ln.Schema(name="qc_minimal", features=[count, condition]).save()

# Validate/annotate additional columns against the Feature registry too.
flexible = ln.Schema(
    name="qc_flexible", features=[count, condition], flexible=True
).save()

# Require precisely this feature set (order is independent unless requested).
strict = ln.Schema(
    name="qc_strict", features=[count, condition], maximal_set=True
).save()
```

`minimal_set=True` requires listed features by default. `maximal_set=True`
forbids extra features; `ordered_set=True` additionally requires their order.
`flexible` determines whether other encountered features are validated and
annotated. In particular, **`flexible=False` does not forbid extra columns**.
A feature-only registry schema `ln.Schema(itype=ln.Feature)` defaults to flexible;
unregistered column names can then require curation rather than being ignored.

Use `coerce=True` on `Feature` or `Schema` only after deciding a conversion is
scientifically acceptable. `coerce_dtype` is not a current Feature argument.
`nullable` and default values must reflect the assay's missing-data semantics.

## Validate, repair, then save

```python
import pandas as pd

frame = pd.DataFrame({"gene_count": [120, 130], "condition": ["control", "treated"]})
curator = ln.curators.DataFrameCurator(frame, strict)
curator.validate()  # None means normal return; invalid data raises ValidationError.
artifact = curator.save_artifact(key="experiments/qc.parquet")
assert artifact.schema == strict
pd.testing.assert_frame_equal(artifact.load(), frame)
```

For failures, catch `ln.errors.ValidationError` to inspect the message and stop
registration. `curator.cat.non_validated` describes unresolved categorical
values after their validation stage; it is not a replacement for dtype/shape
errors. Do not test `if curator.validate():` or blindly create new valid labels
to silence an error. After changing the underlying DataFrame, recreate the
curator and validate the complete corrected data again.

A shortcut for already clean data is:

```python
artifact = ln.Artifact.from_dataframe(
    frame, key="experiments/qc-direct.parquet", schema=strict
).save()
```

## Ontology-backed categorical columns

The registry association belongs in the **feature dtype**:

```python
import bionty as bt

cell_type = ln.Feature(name="cell_type", dtype=bt.CellType).save()
cell_schema = ln.Schema(name="cell_metadata", features=[cell_type], coerce=True).save()
# df must contain reviewed Cell Ontology names/IDs matching the chosen dtype.
# curator = ln.curators.DataFrameCurator(df, cell_schema)
# curator.validate()
# curator.cat.standardize("cell_type")
# curator.validate()
```

A plain `dtype=str` does not validate against Cell Ontology. Use
`dtype=bt.CellType.ontology_id` when input labels are ontology IDs. Review the
source and mappings using [ontology management](ontologies.md).
`curator.cat.lookup(public=True)` can aid discovery. `add_ontology()` and
`inspect_standardize()` are not methods in this release. Public source lookup
can perform downloads and is not an offline guarantee.

`cat.standardize("cell_type")` mutates the in-memory data by replacing known
synonyms. `cat.add_new_from("cell_type")` writes registry records; use it only
for explicitly accepted custom terms and preserve their provenance. A mismatch
should not silently become a new biological category.

## AnnData slots

Source-verified example for a user-supplied `adata`, after the selected gene and
cell-type records are available in the instance:

```python
obs_schema = ln.Schema(name="obs_metadata", features=[cell_type], coerce=True).save()
var_schema = ln.Schema(itype=bt.Gene.ensembl_gene_id, dtype=float).save()
anndata_schema = ln.Schema(
    name="scrna_schema",
    otype="AnnData",
    slots={"obs": obs_schema, "var.T": var_schema},
).save()
curator = ln.curators.AnnDataCurator(adata, anndata_schema)
curator.validate()
# If validation reported synonyms, review before standardizing:
# curator.slots["obs"].cat.standardize("cell_type")
# curator.validate()
artifact = curator.save_artifact(key="scrna/validated.h5ad")
```

`var.T` treats the gene index as feature identifiers. Defining a single
`Feature(name="ensembl_gene_id")` in a schema does not validate every gene ID.
Set the correct organism/source for Gene operations and check uniqueness;
gene symbols alone can be ambiguous. AnnData uses `curator.slots["obs"].cat`
or `curator.slots["var.T"].cat`, not `curator.cat.standardize("obs", ...)`.

The local regression suite exercises obs-slot curation, synonym replacement,
H5AD save/load, and backed slicing with synthetic local Bionty records. It does
not claim a downloaded Ensembl/Cell Ontology ingestion test.

## Other composite formats

These are source-verified slot contracts; optional backend execution is
illustrative and needs a separately compatible environment:

| Curator | Schema `otype` | Example slot names |
| --- | --- | --- |
| `MuDataCurator` | `MuData` | `obs`, `rna:obs`, `rna:var.T`, `uns:study_metadata` |
| `SpatialDataCurator` | `SpatialData` | `tables:cell_metadata:obs`, `attrs:bio` |
| `TiledbsomaExperimentCurator` | `tiledbsoma` | `obs`, `ms:RNA.T` |

Each slot maps to a real saved Schema for that component. Pass a valid existing
SOMA Experiment, not an empty collection masquerading as an expression dataset.
The reviewed LaminDB dependency cap is AnnData <=0.13.2; do not assume arbitrary
AnnData/TileDB-SOMA combinations can ingest each other.

## Provenance and scientific checks

Schemas are content-defined and can deduplicate equivalent definitions. They
have no `version`/`version_tag` constructor field in 2.10.0. Create and save a new
schema for a changed contract and retain the exact schema UID/hash with outputs.
Do not mutate schema membership to retroactively imply old data were validated
against new constraints. Query `Artifact.filter(schema=schema)`, not
`Artifact.filter(is_valid=True)`.

Before saving scientific results also check measurement units, matrix/layer
meaning, finite values, allowed missingness, identifier collisions, and whether
normalization or filtering changes biological interpretation. A universal
expression-value ceiling is not meaningful across counts and normalized assays.

Sources: [curation guide](https://docs.lamin.ai/curate),
[Schema source](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/models/schema.py),
[curator source](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/curators/core.py).

````

<a id="resource-1e592aa0b69e7432"></a>

### `references/core-concepts.md`

<!-- embedded-resource: {"path":"references/core-concepts.md","encoding":"utf-8","bytes":5121,"sha256":"8c7fcfbb000010bb0d2758e65397d7b3a78177b15c4500e93c1cb0017932ad7e"} -->
````markdown
# Core concepts and lineage

Targets LaminDB 2.10.0. These examples assume an initialized instance and imports
`import lamindb as ln` and `import pandas as pd`. User file paths and pre-existing
keys below are illustrative; the equivalent local workflows have regression tests.

## Register and retrieve content

```python
artifact = ln.Artifact("sample.fasta", key="reference/sample.fasta").save()
frame = ln.Artifact.from_dataframe(
    pd.DataFrame({"count": [1, 2]}), key="experiments/counts.parquet"
).save()
# For a user-provided AnnData object:
# annotated = ln.Artifact.from_anndata(adata, key="scrna/batch.h5ad").save()
loaded = frame.load()
local_path = frame.cache()
```

`Artifact` records carry `uid`, `key`, `suffix`, `size`, `hash`, `created_by`,
`run`, and schema/provenance links. `describe()` displays metadata;
`view_lineage()` renders lineage and needs Graphviz's system executable in
addition to its Python package. Check whether a run exists before accessing it.

## Revisions

```python
changed = loaded.assign(count=[3, 4])
new = ln.Artifact.from_dataframe(
    changed,
    key="experiments/counts.parquet",
    revises=frame,
    version_tag="2",
).save()
latest = ln.Artifact.get(key="experiments/counts.parquet")
versions = new.versions.to_dataframe(limit=None)
exact_revision = ln.Artifact.get(frame.uid)
```

A key is a logical name, whereas a full UID identifies a revision. `get(key=...)`
preferentially selects a latest version; `.filter(key=...)` can include several
revisions. Identical content can be deduplicated; re-saving is not a guarantee
of a new revision. Use `version_tag`, not the retired `version` field, for labels.
Overwrite-enabled storage formats have additional old-content access restrictions;
review them before assuming all historical bytes remain accessible.

## Features and experimental entities

```python
from datetime import date

score = ln.Feature(name="gc_content", dtype=float).save()
observed = ln.Feature(name="experiment_date", dtype=date, coerce=True).save()
frame.features.set_values({score: 0.55, observed: "2026-09-30"})
ln.Artifact.filter(gc_content__gte=0.5).to_dataframe(include="features")

sample_type = ln.Record(name="Sample", is_type=True).save()
sample = ln.Record(name="control-1", type=sample_type).save()
replicate = ln.Record(name="control-1-replicate", type=sample_type).save()
replicate.parents.add(sample)
frame.records.add(sample)
label = ln.ULabel(name="reviewed").save()
frame.ulabels.add(label)
```

`set_values()` adds typed values, not merely a feature-name link. A string dtype
is free text; a categorical dtype backed by `Record`, `ULabel`, or Bionty enables
controlled terms. Date strings need deliberate coercion; preserve units and
original values when conversions matter scientifically.

## Script and notebook tracking

Run this pattern from a real script/notebook, with the input already registered:

```python
ln.Project(name="QC study").save()
ln.track(project="QC study", params={"minimum_count": 2})
inp = ln.Artifact.get(key="experiments/counts.parquet")
data = inp.load()
out = ln.Artifact.from_dataframe(
    data[data["count"] >= 2], key="experiments/filtered.parquet"
).save()
ln.finish()

run = out.run
assert inp in run.input_artifacts.all()
run.output_artifacts.to_dataframe()
run.transform.describe()
ln.Run.filter(params__minimum_count=2).to_dataframe()
ln.Run.filter(projects__name="QC study").to_dataframe()
ln.Artifact.filter(transform=run.transform).to_dataframe()
```

Tracking stores code, environment, parameters, and tracked input/output links.
Unregistered reads outside LaminDB need explicit registration/tracking. Do not
mark failed computation as successfully finished. The `params` JSON is distinct
from validated run `features`; arbitrary parameter dictionaries do not create
Feature records automatically.

## Function tracking

```python
@ln.step()
def filter_counts(input_key: str, output_key: str, threshold: int = 2):
    data = ln.Artifact.get(key=input_key).load()
    return ln.Artifact.from_dataframe(
        data[data["count"] >= threshold], key=output_key
    ).save()

@ln.flow()
def analysis():
    return filter_counts("experiments/counts.parquet", "experiments/step.parquet")
```

Invoke `analysis()` from a saved Python script. Decorator parameters are tracked;
function source discovery and code/environment capture depend on execution context.
Do not claim a decorator tracks every external tool or scheduler transition.

## Projects, branches, and spaces

Projects label data/runs; branch and space settings control which records are
created or visible in the current context. Inspect `lamin info` before writes.
The current CLI supports `lamin create project`, `lamin switch -c <branch>`, and
`lamin switch --space <space>`. Branch merging moves metadata records and should
be reviewed in the target instance; it is not a file-system merge or backup.

Sources: [tracking](https://docs.lamin.ai/track),
[change management](https://docs.lamin.ai/manage-changes),
[2.10.0 artifact implementation](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/models/artifact.py).

````

<a id="resource-8766db4e9994934d"></a>

### `references/data-management.md`

<!-- embedded-resource: {"path":"references/data-management.md","encoding":"utf-8","bytes":4812,"sha256":"ffbffabd27df464458a58b32918e2331d98e49c12291293f8a81484f14e33e60"} -->
````markdown
# Queries, collections, and streaming

Targets LaminDB 2.10.0. Examples assume a configured instance and existing records.

## Retrieve and explore

```python
import lamindb as ln

ln.Artifact.to_dataframe(limit=20)
artifact = ln.Artifact.get(key="experiments/qc.parquet")
exact = ln.Artifact.get(artifact.uid)
maybe = ln.Artifact.filter(key="optional/file.parquet", is_latest=True).one_or_none()
```

`get()` and `one()` fail for ambiguity; `one_or_none()` tolerates no match, not
multiple matches. For versioned records, `get()` preferentially resolves latest
revisions; do not assume that `.filter(...).one()` applies the same rule.
`to_dataframe()` defaults to 20 rows in this release. Use an explicit limit or
`limit=None` for a deliberate full metadata export; do not mistake a preview for
all matching data.

```python
qs = ln.Artifact.filter(
    suffix=".parquet", key__startswith="experiments/", is_latest=True
).order_by("-created_at", "uid")
preview = qs.to_dataframe(limit=50)
for artifact in qs:
    print(artifact.uid, artifact.key)
```

Iterating a metadata DataFrame yields column names, not artifact objects.
Use the QuerySet to retrieve files; limit and paginate deliberately for large
registries. Slices (`qs[:50]`, `qs[50:100]`) are database offsets, not a REST cursor;
concurrent edits can change offset membership. Record a stable set of UIDs when
reproducing an analysis.

## Filters and feature queries

```python
ln.Artifact.filter(size__gt=1_000_000, suffix__in=[".h5ad", ".parquet"])
ln.Artifact.filter(description__icontains="rna")
ln.Artifact.filter(created_by__handle="researcher")
ln.Artifact.filter(ln.Q(suffix=".csv") | ln.Q(suffix=".parquet"))
ln.Artifact.filter(~ln.Q(key__startswith="scratch/"))

# Requires saved Feature definitions and corresponding artifact annotations:
ln.Artifact.filter(batch=1).to_dataframe(include="features")
batch = ln.Feature.get(name="batch")
ln.Artifact.filter(batch == 1).to_dataframe(include="features")
```

Use `__in`, `__gt`, `__gte`, `__lt`, `__lte`, `__isnull`, and related-field
traversal where supported by the underlying field type. Nested dictionaries
require a dictionary-typed feature; an arbitrary name is not automatically a
JSON field. Database backend collation affects text matching; do not assume
SQLite `contains` has universal case-sensitive behavior.

`search("...")` is text discovery with ranking/limits, not ontology synonym
standardization or a guarantee of complete fuzzy matching. Use exact IDs/filters
for final selection. `lookup()` is useful for modest registries but materializes
lookup data; there is no universal safe 100,000-record threshold.

## Collections and aggregates

```python
members = list(ln.Artifact.filter(key__startswith="experiments/", is_latest=True))
collection = ln.Collection(members, key="study/qc").save()
for member in collection.artifacts.all():
    path = member.cache()

from django.db.models import Sum
summary = ln.Artifact.filter(is_latest=True).aggregate(total_bytes=Sum("size"))
```

A collection groups artifact revisions; it does not align matrix features or
harmonize batch labels. Inspect member schemas before concatenating datasets.
For schema-linked data query `ln.Artifact.filter(schema=schema)`; there is no
`is_valid` field. A schema association does not prove current biological fitness.

## Format-aware access

`cache()` obtains a complete local file/folder (and can download it). `load()`
materializes a supported Python object. `open()` is format-specific:

```python
# Parquet/CSV: PyArrow Dataset, not a bytes file or context manager.
artifact = ln.Artifact.get(key="experiments/qc.parquet")
dataset = artifact.open()
for batch in dataset.to_batches(columns=["gene_count"], batch_size=1024):
    chunk = batch.to_pandas()

# AnnData: context-managed backed accessor.
artifact = ln.Artifact.get(key="scrna/validated.h5ad")
with artifact.open() as accessor:
    subset = accessor[:1000, :].to_memory()
```

For byte-oriented formats such as FASTA/FASTQ use `artifact.cache()` followed by
an appropriate local file reader (`gzip.open` for gzip), or consult the storage
API for the protocol in use. `Artifact.open()` is not a universal `read(n)` stream.
For Polars-backed tables, `with artifact.open(engine="polars") as lazy_frame:`
yields a LazyFrame and needs Polars installed. Optional backend execution was
not tested in this refresh.

`Artifact.backed()`, `delete_cache()`, and `is_cached()` do not exist in this
release. Configure cache through `lamin settings cache-dir get/set`; do not
recursively remove a shared cache as routine troubleshooting.

Sources: [query guide](https://docs.lamin.ai/query-search),
[array access](https://docs.lamin.ai/arrays),
[2.10.0 QuerySet source](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/models/query_set.py).

````

<a id="resource-490130b9379645e9"></a>

### `references/integrations.md`

<!-- embedded-resource: {"path":"references/integrations.md","encoding":"utf-8","bytes":6618,"sha256":"438b8366afd333cc3629a7ac769af0fe0f5e19a8dfe2f7f6fe82d900af18f014"} -->
````markdown
# Workflow and storage integrations

The common contract is to load a registered input within a tracked execution,
run the scientific tool, and save the output with its schema and external run
identifiers. An available tutorial does not mean every external service call is
automatically tracked. Cloud/service examples below are source-verified patterns,
not authenticated end-to-end tests.

## Nextflow

Prefer the official `nf-lamin` plugin to hand-injected Python strings. Current
upstream compatibility guidance lists **nf-lamin 0.9.0**, LaminDB >=2.0, and
Nextflow >=25.10.0. Review the plugin configuration for input/output registration,
storage access, and your executor before deployment.

Illustrative `lamin.config`, using a preconfigured Nextflow secret:

```groovy
plugins {
    id 'nf-lamin@0.9.0'
}
lamin {
    instance = 'your-org/your-instance'
    api_key = secrets.LAMIN_API_KEY
}
```

Then run the user's pipeline with `nextflow run <pipeline> -c lamin.config`.
Configure the secret without exposing it in logs or command history. The plugin
can also read `LAMIN_CURRENT_INSTANCE` and `LAMIN_API_KEY` environment variables.
Do not interpolate arbitrary input keys into executable Python/Groovy source.
The placeholder `<pipeline>` is not a literal runnable pipeline name.

Sources: [nf-lamin](https://docs.lamin.ai/nf-lamin),
[Nextflow integration](https://docs.lamin.ai/nextflow).

## Snakemake, Redun, and Python workflows

Use a saved Python script with `ln.track()`/`ln.finish()` at process boundaries,
or a `@ln.flow()` entry point with `@ln.step()` functions as described in
[core concepts](core-concepts.md). The executor must inherit the intended instance
and credentials. Register an external input explicitly if the rule/task only
receives a filesystem path. Avoid assuming a nested step has an active parent
run or that a cached scheduler result means a new Lamin run executed.

Use the official [Snakemake](https://docs.lamin.ai/snakemake) and
[Redun](https://docs.lamin.ai/redun) examples to configure scheduler-specific
lifecycle behavior. These integrations were reviewed as documentation; no live
scheduler was launched in this refresh.

## W&B, MLflow, model training, and Lightning

Persist model/checkpoint files with `Artifact`, then attach the external run ID
as a **defined feature**. This local example is executed without calling either
service; replace the sample IDs only with actual successful run identifiers:

```python
import lamindb as ln

ln.Feature(name="wandb_run_id", dtype=str).save()
ln.Feature(name="mlflow_run_id", dtype=str).save()
# Existing model bytes from a completed, trusted training run:
model_artifact = ln.Artifact("model.bin", key="models/model.bin").save()
model_artifact.features.set_values({"wandb_run_id": "example-local-run"})
```

Upstream also provides `ln.examples.wandb.save_wandb_features()` and
`ln.examples.mlflow.save_mlflow_features()` to register broader feature sets.
Use each service's own lifecycle and upload API separately; a Lamin annotation
does not upload an artifact to that service. Preserve real metrics, split
provenance, hyperparameters, and model/code versions. Do not demonstrate invented
accuracy values as if they were measured.

Hugging Face/scVI training follows the same pattern: load the appropriate object,
train with that library's versioned API, save model files and derived AnnData,
then register those files. A pandas DataFrame is not automatically a compatible
Transformers training Dataset. Only load trusted pickle/joblib models. Lightning
has dedicated helpers under `lamindb.integrations.lightning`; consult its API and
the selected Lightning release instead of inventing callback names.

Sources: [Lamin integrations API](https://docs.lamin.ai/lamindb.integrations),
[W&B feature helper](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/examples/wandb/__init__.py),
[MLflow feature helper](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/examples/mlflow/__init__.py).

## DuckDB and large arrays

For an existing local or cached Parquet artifact, use a bound path, not string
interpolation into SQL. This query is illustrative; install/test DuckDB for the
project before using it on study data:

```python
import duckdb

path = str(artifact.cache())
with duckdb.connect() as connection:
    counts = connection.execute(
        "SELECT condition, count(*) AS n FROM read_parquet(?) GROUP BY condition",
        [path],
    ).df()
ln.Artifact.from_dataframe(counts, key="analysis/condition_counts.parquet").save()
```

Caching downloads the complete file. For true streaming use the format-specific
`Artifact.open()` accessors in [data management](data-management.md).
TileDB-SOMA needs a valid experiment layout, compatible AnnData/SOMA versions,
and a schema describing `obs`/measurements. Creating a generic `RNA` collection
does not build that layout. Optional SOMA/MuData/SpatialData backends were not
executed here; use current [array guidance](https://docs.lamin.ai/arrays).

## Visualization, storage, and external metadata

Vitessce configuration depends on its dataset wrappers, schema, file types, and
serving URLs. `VitessceConfig.from_object(adata)` is not a documented Lamin
integration. Use the official [Vitessce integration](https://docs.lamin.ai/vitessce)
for a supported configuration and ensure a receiving viewer can resolve every
URL; merely saving the JSON does not make private data accessible.

For S3/GCS/custom endpoints see [setup](setup-deployment.md). HTTP/Hugging Face
paths are source locations whose cache/access behavior depends on the supported
filesystem and credentials; registration does not guarantee zero-copy streaming.
For REST/database ingestion, use that service's verified request and pagination
contract, retrieve the complete intended dataset, validate with a Schema, and
save provenance with secrets removed. This skill defines no generic REST
endpoint or universal JSON response schema.

## Schema modules

`bionty` supplies biological registries. `pertdb` supplies perturbations and
related compounds/targets; the official full LaminDB install includes it, but
mount it deliberately (`--modules bionty,pertdb`) for a new relevant instance.
`Record` can represent lab samples/protocols without a fabricated `wetlab`
package API. Clinical/Benchling schemas depend on the actual configured module
or integration; no generic `clinical.Patient(patient_id=...)` contract or
enterprise plan entitlement is assumed.

Sources: [pertdb API](https://docs.lamin.ai/pertdb),
[DuckDB Python API](https://duckdb.org/docs/stable/clients/python/dbapi).

````

<a id="resource-f6a860a3bd5e54fc"></a>

### `references/ontologies.md`

<!-- embedded-resource: {"path":"references/ontologies.md","encoding":"utf-8","bytes":5817,"sha256":"cc25dd4276232decd0facc7e84b8f3804a074d76fb4fed228ac6bc3c703ad1b8"} -->
````markdown
# Bionty ontology management

Targets Bionty 2.5.0 with LaminDB 2.10.0. Install/mount `bionty` when creating the
instance (`lamin init --modules bionty`). Public source discovery/downloads need
network access; local registry operations can run offline after records exist.

## Registries and source provenance

Bionty exposes Gene, Protein, Organism, CellMarker, CellType, CellLine, Tissue,
Disease, Phenotype, Pathway, ExperimentalFactor, DevelopmentalStage, and
Ethnicity registries. Available source releases depend on the Source catalogue;
inspect it rather than assuming every registry has one universal ontology.
Common examples include Ensembl genes, CL cell types, Uberon tissues, and Mondo
or DOID diseases. There is no `bt.Drug` registry in this release. Perturbation
compounds belong to the separately documented `pertdb` module.

```python
import lamindb as ln
import bionty as bt

bt.Source.filter(entity="bionty.CellType").to_dataframe(limit=None)
source = bt.Source.get(entity="bionty.CellType", currently_used=True)
# Record source.uid, name, version, organism, url and md5 where available.
```

For reproducibility select and retain an explicit Source UID after reviewing the
available catalogue; `currently_used` is mutable configuration, not a permanent
release pin. Importing a whole ontology writes many records to the active instance:

```python
# Network/registry-writing examples, not executed during this refresh.
bt.CellType.import_source(source=source)
t_cell = bt.CellType.from_source(ontology_id="CL:0000084", source=source)
if t_cell is None or isinstance(t_cell, list):
    raise ValueError("Expected one unambiguous T-cell record")
t_cell.save()
```

`from_source()` returns an unsaved record, a list for ambiguity, or `None` if no
match. `import_source(source=...)` expects a **Source record**, not `"mondo"` or
`"doid"`. For Disease, first filter `bt.Source` by `entity="bionty.Disease"`,
name, and version, select one Source, then pass that object.

## Validate and standardize without losing unmatched values

For known local labels:

```python
values = ["T cell", "B cell"]
standardized = bt.CellType.standardize(values, field=bt.CellType.name)
valid = bt.CellType.validate(standardized, field=bt.CellType.name)
if not valid.all():
    unresolved = [value for value, ok in zip(standardized, valid) if not ok]
    raise ValueError(f"Unresolved cell types: {unresolved}")
records = bt.CellType.from_values(standardized, field=bt.CellType.name)
records.save()
# Only link after all source values have passed the intended validation.
# artifact.cell_types.add(*records)
```

`validate()` returns a boolean array. `standardize()` returns values, retaining
unresolved inputs when it cannot map them; it is not proof of validity.
`from_values()` can search local records/synonyms and public sources and omit
unmatched terms. Its returned `SQLRecordList` can contain unsaved records; call
`.save()` before relation linking. A shorter result must not silently discard
observations from the dataset. For source-exact validation use the selected
`source` and `strict_source=True` where required by the study.

Public lookup (`bt.CellType.lookup(public=True)`) is for discovery. Exact
ontology IDs provide stronger identity than display names; review homonyms,
obsolete terms, and one-to-many mappings before replacing annotations. Keep the
original labels and an explicit mapping artifact when harmonizing studies.

## Organisms and gene identifiers

```python
human = bt.Organism.get(name="human")  # must already be registered
bt.Gene.filter(organism=human).search("CD8").to_dataframe()
valid = bt.Gene.validate(
    ["ENSG00000141510"], field=bt.Gene.ensembl_gene_id, organism=human
)
```

`Gene.search(..., organism="human")` is not a supported signature. Filter first
and search the QuerySet. `Gene.validate/from_values/import_source` do support
an organism argument. Gene symbols are organism-specific and can be ambiguous;
prefer stable IDs, record their release and any version-suffix conversion.
Bionty registration does not establish orthology; cross-species mapping requires
an explicitly sourced orthology resource.

## Hierarchies and custom terms

A small offline pattern, also covered by regression tests:

```python
parent = bt.CellType(name="Example parent cell").save()
child = bt.CellType(name="Example child cell").save()
child.parents.add(parent)
child.add_synonym("Example alias")
assert list(bt.CellType.standardize(["Example alias"])) == ["Example child cell"]

child.parents.to_dataframe()         # direct parents
child.query_parents().to_dataframe() # recursive ancestry, all branches
parent.children.to_dataframe()       # direct children
parent.query_children().to_dataframe()
```

Ontology graphs can have multiple parents. Following only `.parents.first()`
drops valid ancestry. Custom terms should not receive fabricated ontology IDs.
Do not assert biologically narrower/broader concepts as synonyms without review.
`add_synonym()` imports IPython in this release; include it in environments using
that helper. `view_parents()` additionally needs Graphviz for rendering.

To query a parent and its descendants, include the parent itself explicitly:

```python
terms = [parent, *parent.query_children()]
ln.Artifact.filter(cell_types__in=terms).distinct().to_dataframe()
```

Use a schema-backed curator for DataFrame/AnnData annotation when column-level
provenance matters; direct `artifact.cell_types.add(...)` alone records labels
but does not validate the table's contents.

Sources: [ontology guide](https://docs.lamin.ai/manage-ontologies),
[Bionty API](https://docs.lamin.ai/bionty),
[Bionty source](https://github.com/laminlabs/bionty),
[released curation implementation](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/models/can_curate.py).

````

<a id="resource-ee245134b4d06ab5"></a>

### `references/setup-deployment.md`

<!-- embedded-resource: {"path":"references/setup-deployment.md","encoding":"utf-8","bytes":6379,"sha256":"87136f6a1af049a9d34de257efd12239b362d82e5dd482fde77abaa0fd050215"} -->
````markdown
# Setup and deployment

Reviewed against LaminDB 2.10.0, lamin-cli 1.19.3, and lamindb-setup 1.25.7.
Python 3.12 was executed; lamindb-core supports Python >=3.10,<3.15. Do not infer
compatibility only from the less restrictive lamindb metapackage metadata.

## Install a dedicated environment

```bash
uv venv --python 3.12
uv pip install 'lamindb==2.10.0' 'bionty==2.5.0' 'ipython==9.17.1'
source .venv/bin/activate
```

`lamindb` installs the data-science dependencies plus `bionty` and `pertdb`.
`lamindb-core==2.10.0` installs the namespace with fewer dependencies and is not
sufficient for the DataFrame/AnnData examples by itself. The reviewed full
release constrains AnnData <=0.13.2. Lock the resolved environment for production.

Optional extras are `gcp`, `zarr-v2` (normalized from `zarr_v2`), and `fcs`:

```bash
# Illustrative optional installs; choose only the needed formats/providers.
uv pip install 'lamindb[gcp,zarr-v2,fcs]==2.10.0'
```

Do not install `lamindb-wetlab` as a Lamin Labs module. The official `wetlab`
documentation redirects to `pertdb`, whose source belongs to `laminlabs/pertdb`.
The reviewed PyPI `lamindb-wetlab==0.0.1` metadata points elsewhere and does not
establish Lamin Labs provenance. Use `Record` for flexible lab entities and
`pertdb` for its documented perturbation registries; neither implies an
`Experiment` registry in an invented `lamindb_wetlab` namespace.

## Initialize and connect

Run initialization only in the intended new project/storage:

```bash
lamin init --storage ./storage --name biology-demo --modules bionty
lamin info
```

A local anonymous SQLite instance needs no login. A cloud storage location without
`--db` stores the SQLite database in that storage location; it is not a local-only
metadata database. Cloud SQLite uses synchronization/locking and has different
concurrency constraints from PostgreSQL.

For an existing instance:

```bash
lamin login                       # interactive API-key entry when private access is needed
lamin connect account/name --here # scope the default to this development directory
lamin info
lamin disconnect --here           # remove the local connection marker
```

Without `--here`, connect/disconnect changes the environment-wide default.
A running Python interpreter has its own connection state; use fresh processes
when testing different databases. Read-only discovery can use
`db = ln.DB("account/name")` and `db.Artifact...` without choosing a new global
default. This does not grant access to private data.

## Cloud storage and PostgreSQL

Source-verified examples, not cloud-write tests. Set `LAMIN_DB_URL` securely
outside the commands below; never display its value:

```bash
lamin init --storage s3://my-bucket/project --db "$LAMIN_DB_URL" --modules bionty
# Requires GCP extras and configured workload identity/application-default credentials:
lamin init --storage gs://my-bucket/project --db "$LAMIN_DB_URL" --modules bionty
# Custom S3-compatible endpoint, quoted to preserve the query string:
lamin init --storage 's3://my-bucket?endpoint_url=https://storage.example.org'
```

Authentication/authorization is separate at the Hub, database, and storage
layers. Prefer workload identity or a secret manager. Grant only the needed
bucket/prefix permissions, verify region/endpoint configuration, and use TLS.
Do not assume a PostgreSQL server alone enforces every desired user permission.
There is no universal PostgreSQL version claim in this skill; check the actual
Django/database deployment requirements and Lamin configuration.

## Cache, development directory, and modules

```bash
lamin settings cache-dir get
lamin settings cache-dir set /path/to/cache
lamin settings dev-dir set .
lamin settings modules get
```

In Python, `ln.settings.cache_dir` reports the cache path. `LAMIN_CACHE_DIR` can
override it and must be an absolute path. `LAMIN_SETTINGS_DIR` selects a base
under which `.lamin` settings are written; set it **before imports/CLI startup**.
Do not replace HOME to isolate Lamin settings.

For a disposable test, create fresh settings/cache/storage and run from a fresh
working directory so no parent `.lamin` marker selects a real instance. Never
use a production instance as a health-check write target. A metadata read such
as `ln.Artifact.filter().count()` checks database access only, not storage writes.

`lamin settings cache-dir clear` exists but deletes cached content; review the
cache ownership and active jobs first. `Artifact.delete_cache()` and
`is_cached()` are absent. Do not use recursive shared-cache deletion as a
standard repair. System-wide settings location is shown by `lamin info`; it is
not a fixed `/system/settings` path.

## Upgrades, backups, and transfer

Before an upgrade inspect the changelog, installed modules, and database
compatibility matrix; take a tested database/storage backup. After installing
the reviewed package set, the supported deployment command is:

```bash
lamin migrate deploy
```

This mutates the connected database. `lamin migrate check`, `history`, and
`plan` are not commands in lamin-cli 1.19.3. `lamin backup`, `lamin export`, and
`lamin instance invite/set-visibility/details` are not documented CLI commands
here either. Use your actual database backup tooling and LaminHub controls.
A raw export/re-import of files loses metadata and lineage; use the official
[transfer guide](https://docs.lamin.ai/transfer) for cross-database records and
storage policy, then verify both metadata and bytes.

Deletion is not a metadata-only cleanup guarantee. The actual CLI accepts
`lamin delete account/name` with confirmation and constraints on stored data;
inspect `lamin delete --help` and backups before destructive work. Do not add
`--force` as a routine troubleshooting step.

## Git source tracking

Set `LAMINDB_SYNC_GIT_REPO` outside the script, or set
`ln.settings.sync_git_repo` to the intended repository URL. Configure dev-dir
with the current syntax above. Inspect the captured transform/source metadata
instead of assuming `transform.hash` is a Git commit SHA; it is a content hash.
Only commit reviewed project files through the project's normal workflow.

Sources: [setup](https://docs.lamin.ai/setup), [CLI](https://docs.lamin.ai/cli),
[release dependencies](https://github.com/laminlabs/lamindb/blob/2.10.0/pyproject.toml),
[pertdb](https://docs.lamin.ai/pertdb).

````

<a id="resource-d7a433b4d70f9913"></a>

### `references/sources.md`

<!-- embedded-resource: {"path":"references/sources.md","encoding":"utf-8","bytes":3090,"sha256":"3f9aeb054b1e6559cc7d0ce4f17f2ba5928b45d66edbaab537747df95631d6dd"} -->
````markdown
# Review sources and execution boundary

Reviewed 2026-09-30. Current public documentation was checked alongside released
source and installed runtime contracts; a successful page load alone was not
used to validate examples.

## Versions inspected

- `lamindb==2.10.0`, `lamindb-core==2.10.0`
- `lamindb-setup==1.25.7`, `lamin-cli==1.19.3`
- `bionty==2.5.0`, transitively installed `pertdb==2.2.0`
- Python 3.12, pandas 3.0.6, AnnData 0.13.2, IPython 9.17.1

Official metadata: [LaminDB](https://pypi.org/project/lamindb/2.10.0/),
[Bionty](https://pypi.org/project/bionty/2.5.0/),
[release tag](https://github.com/laminlabs/lamindb/tree/2.10.0).
The release tag resolves to `ea00428098485bae94ea83a67b5b806918a78d9c`.

## Sources by contract

| Area | Primary source |
| --- | --- |
| Install, storage, settings, migrations | [Setup](https://docs.lamin.ai/setup), [CLI](https://docs.lamin.ai/cli), [dependencies](https://github.com/laminlabs/lamindb/blob/2.10.0/pyproject.toml) |
| Artifact revisions and accessors | [Artifact source](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/models/artifact.py), [arrays](https://docs.lamin.ai/arrays) |
| Queries, result limits and get behavior | [QuerySet source](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/models/query_set.py), [query guide](https://docs.lamin.ai/query-search) |
| Schemas and curator methods | [Schema source](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/models/schema.py), [curator source](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/curators/core.py), [curation guide](https://docs.lamin.ai/curate) |
| Lineage | [Tracking](https://docs.lamin.ai/track), [Run source](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/models/run.py) |
| Ontology operations | [Bionty](https://github.com/laminlabs/bionty), [ontology guide](https://docs.lamin.ai/manage-ontologies), [curation methods](https://github.com/laminlabs/lamindb/blob/2.10.0/lamindb/models/can_curate.py) |
| Module provenance | [pertdb docs](https://docs.lamin.ai/pertdb), [Lamin Labs source](https://github.com/laminlabs/pertdb) |
| Pipelines/integrations | [nf-lamin](https://docs.lamin.ai/nf-lamin), [integration API](https://docs.lamin.ai/lamindb.integrations), links in integrations.md |

## Executed and not executed

The repository's `tests/lamindb/` suite creates a disposable SQLite instance in
a subprocess with fresh working directory, settings, cache, and storage. It
exercises schema acceptance/rejection, data round trips, annotations, revisions,
collections, local Bionty synonyms/hierarchies, and lineage. No existing user
instance or remote service is mutated.

Cloud providers, private Hub authentication, public ontology downloads, optional
SOMA/SpatialData/MuData backends, Nextflow, external ML services, and live Vitessce
serving were not tested end to end. Their retained examples are explicitly
illustrative/source-verified and require environment-specific validation.
No REST endpoints are called by this skill; the API audit covers the Python SDK
and CLI contracts it actually teaches.

````
