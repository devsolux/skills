---
name: bioinformatics-polars-bio
description: "Performs genomic interval overlap, nearest, merge, coverage, complement and subtraction on Polars DataFrames, and reads or writes BED, VCF, BCF, BAM, CRAM, GFF, GTF, FASTA and FASTQ data. Use for coordinate-aware genomic joins, read-depth analysis, lazy bioinformatics I/O, SQL queries or migration from bioframe."
relations: "bioinformatics-geniml, bioinformatics-genomic-coordinates, bioinformatics-gtars, data-science-polars"
metadata:
  category: "bioinformatics"
  display-name: "polars-bio"
  source-file: "bioinformatics/bioinformatics-polars-bio.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Performs genomic interval overlap, nearest, merge, coverage, complement and subtraction on Polars DataFrames, and reads or writes BED, VCF, BCF, BAM, CRAM, GFF, GTF, FASTA and FASTQ data."
---

# polars-bio

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-polars-bio --output /tmp/bioinformatics-polars-bio-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Use this skill for genomic interval arithmetic and bioinformatics file I/O through
Polars and DataFusion. It targets **polars-bio 0.36.0**, tested with **Polars 1.44.2**
on Python 3.13. The upstream package requires Polars >=1.37.1, PyArrow >=23.0.1,<25,
DataFusion >=53,<54 and polars-config-meta >=0.3.2,<1. Keep this environment separate
from packages needing incompatible Arrow or DataFusion releases.

```bash
uv pip install "polars-bio==0.36.0" "polars==1.44.2"
# Optional pandas interoperability (requires pandas >=3):
uv pip install "polars-bio[pandas]==0.36.0" "polars==1.44.2"
```

Verify new releases against the [official release notes](https://github.com/biodatageeks/polars-bio/releases)
and [package requirements](https://pypi.org/project/polars-bio/0.36.0/).
The examples below with named files are **templates**: substitute actual files and
check their schemas. The synthetic interval example and small local format
round trips were executed during this review.

## Workflow

1. Record the assembly, contig naming, coordinate convention, strand policy and
   unit of analysis. Identical contig names do not prove identical assemblies.
2. Choose readers by format; BCF has its own reader. Inspect schemas and source
   metadata before selecting attributes or genotypes.
3. Normalize all inputs to one coordinate system and validate their bounds.
4. Choose pair output, hit counts, covered bases or read depth deliberately.
5. Filter and project lazily, then inspect a small result before scaling up.
6. Validate output counts and boundaries against a hand-computable fixture;
   preserve IDs, coordinate metadata and provenance when saving results.

## Coordinate contract

The default is **1-based closed**, including converted BED reads. Use
`use_zero_based=True` on genomic readers for **0-based half-open** output.
This argument converts positions; it is not only a metadata label. For example,
BED `[0,10)` becomes `[1,10]` by default and remains `[0,10)` with the override.
SAM text POS is 1-based, whereas BAM stores its alignment position internally
as 0-based. Both readers expose the requested output convention.

For manually constructed DataFrames, metadata labels existing numbers and
**does not convert them**. Converting closed `[s,e]` to half-open means `s-1,e`.
Set metadata only after conversion. Never convert twice.

```python
import polars as pl
import polars_bio as pb

pb.set_option("datafusion.bio.coordinate_system_zero_based", True)
pb.set_option("datafusion.bio.coordinate_system_check", True)

query = pl.DataFrame({
    "query_id": ["q1", "q2", "q3"],
    "chrom": ["chr1", "chr1", "chr2"],
    "start": [0, 10, 0], "end": [10, 20, 10],
})
target = pl.DataFrame({
    "chrom": ["chr1", "chr1"], "start": [5, 8], "end": [12, 15],
})
for frame in (query, target):
    frame.config_meta.set(coordinate_system_zero_based=True)

pairs = pb.overlap(query, target).collect()
counts = pb.count_overlaps(query, target).collect().sort("query_id")
covered = pb.coverage(query, target).collect().sort("query_id")
assert pairs.height == 4
assert counts["count"].to_list() == [2, 2, 0]
assert covered["coverage"].to_list() == [5, 5, 0]
```

Require non-null contigs, integer positions and valid positive-length intervals
(`0 <= start < end` in half-open form), within the chosen assembly. Do not silently
turn points/insertions into nonempty intervals: choose the biological convention.
Mismatched input metadata raises `CoordinateSystemMismatchError`; missing metadata
warns and uses the global setting by default, or raises `MissingCoordinateSystemError`
in strict mode. Inspect `pb.get_metadata(frame)` after transformations and SQL.
See [configuration](#resource-6d80a05867c68e64).

## Choose the operation

| Question | Operation | Interpretation |
|---|---|---|
| Which interval pairs intersect? | `overlap(a, b)` | Inner pair join; a query can appear repeatedly |
| Which query rows have any hit? | `overlap(a, b, overlap_output="left", distinct_output=True)` | One hit per original query row; duplicate input rows retain identity |
| How many target intervals intersect each query? | `count_overlaps(a, b)` | Target-record count, including zero for no hit |
| How many query bases are covered? | `coverage(a, b)` | Length of the union of target intersections; not read depth |
| Which targets are closest? | `nearest(a, b, k=1)` | Up to k neighbors, with nullable target/distance for no candidate |
| Combine overlapping regions | `merge(a)` | Coordinates plus `n_intervals`; other annotations are not aggregated |
| Label overlapping groups | `cluster(a)` | Adds `cluster`, `cluster_start`, `cluster_end` |
| Find uncovered regions | `complement(a, view_df=genome)` | Gaps within explicit assembly bounds |
| Remove target-covered pieces | `subtract(a, b)` | Remaining coordinate fragments; source annotations are not retained |

Important 0.36.0 behavior:

- `on_cols` is exposed in several signatures but **not implemented**; non-None
  values raise `AssertionError`. For strand/sample-specific analysis, split both
  inputs by that key, run matching groups separately and restore the group key.
- `merge(..., min_dist=0)` and `cluster(..., min_dist=0)` keep bookended half-open
  intervals separate. `min_dist=1` joins bookends for integer coordinates. Test
  boundary fixtures when porting bioframe code; its threshold conventions differ.
- `nearest` supports `k`, `overlap=False` and `distance=False`. Distance zero can
  mean overlap **or adjacency**; it does not prove an intersecting base. Do not
  infer a unique biological annotation from an arbitrary equidistant candidate.
- Default COITrees overlap indexing casts coordinates to signed Int32; an Int64
  DataFrame does not remove the 2,147,483,647 bound. Validate maximum coordinates
  before execution, especially concatenated genomes or custom coordinate spaces.
- `complement` without a view uses an effectively unbounded contig extent. Always
  supply finite genome bounds and ensure their convention matches the intervals.

Functional interval calls return `pl.LazyFrame` by default; `.collect()` or
`output_type="polars.DataFrame"` gives an eager result. The `.pb` interval accessor
is on `LazyFrame`: `query.lazy().pb.overlap(target).collect()`. DataFrame `.pb`
provides write methods. See [interval operations](#resource-93c02149249d4994).

## Read, query and write files

Use `scan_*` for lazy plans and `read_*` for eager reads. They do not guarantee
that every stage, join index or final result fits in bounded memory.

```python
# Template: both files use the same assembly; coordinates become half-open.
peaks = pb.scan_bed("peaks.bed", use_zero_based=True)
variants = pb.scan_vcf("cohort.vcf.gz", use_zero_based=True,
                       info_fields=[], format_fields=[])
hits = pb.overlap(peaks, variants).collect(engine="streaming")
```

Check these format-specific differences before analysis:

- `read_bed`/`scan_bed` expose BED4 fields. BED3 produces a null name; BED6/12 extra
  fields are not retained. Use `scan_table(..., schema="bed6")` or Polars CSV with
  an explicit schema for strand/block fields, then attach coordinate metadata.
- Text VCF uses `read_vcf`/`scan_vcf`; binary BCF uses `read_bcf`/`scan_bcf`.
  INFO defaults to header-defined columns, not a raw `info` string. Single-sample
  FORMAT is flattened; multisample FORMAT is a `genotypes` struct of lists.
- GFF/GTF `attributes` is structured. Request actual annotation keys using
  `attr_fields`, then filter named columns. FASTQ calls its quality string
  `quality_scores`, not `quality`.
- BAM/CRAM can scan without an index; indexes enable selective/parallel reads.
  `read_cram`/`scan_cram` accept a **local** `reference_path` with `.fai` when an
  external reference is needed. `register_cram` and `depth` lack that argument
  and require a self-contained reference arrangement.
- Native writers/sinks exist for VCF, BAM, SAM, CRAM, FASTA and FASTQ. Preserve
  format headers and metadata across transformations; writing only selected
  coordinate columns is not a valid full-format round trip.

See [file I/O](#resource-932ff20c4087c00f) for current schemas, compression, cloud
credentials, output fidelity and the local-only VCF Zarr reader.

SQL registration uses path first, table name second. `register_fasta` exists in
0.36.0. `from_polars(name, frame)` registers Polars data; `register_view(name, sql)`
takes SQL text. `pb.sql(query)` returns a LazyFrame. Explicitly set the session
coordinate convention before registering genomic files, and reattach confirmed
coordinate metadata after SQL if it is absent. The 0.36.0 SQL interval-join
optimizer has dtype and unmatched-row defects; use the tested interval APIs
instead of assuming SQL LEFT JOIN semantics. See [SQL](#resource-5200a8c8bd28ff01).

## Read depth is a separate measurement

`pb.depth("sample.bam", use_zero_based=True)` returns run-length blocks;
`per_base=True` emits positions when contig lengths support dense accumulation.
`M`, `=` and `X` contribute coverage; D and N do not. Default flag mask 1796 excludes
unmapped, secondary, QC-failed and duplicate reads, but not supplementary reads.
There is no base-quality threshold or fragment-count option in this API.

Depth is emitted as **Int16**. In 0.36.0, 32,768 reads covering one base wrap to
-32,768; casting the result afterward cannot recover it. Do not use this function
for ultra-deep data without an independent depth implementation. Use length-weighted
block summaries and include zero-depth target bases in the denominator. See
[pileup operations](#resource-0636ca3d3b22f84e) for a tested summary pattern.

## Scaling and reproducibility

Keep query/target order biologically correct: swapping inputs changes counts,
coverage, nearest and subtraction. The second input is indexed for many joins,
but default `count_overlaps` internally swaps operands. Benchmark the actual
operation instead of following a universal larger-first rule.

Lazy scans can push supported filters/projections into readers; BED and FASTA do
not offer the same pushdown as indexed VCF/BAM. `collect(engine="streaming")`
still materializes the final DataFrame. Use sinks for large outputs, and budget
memory for the build index, sorting, aggregation and dense pileup arrays.
Start with the default single DataFusion partition and tune a small fixed number
against measured throughput and memory. Record versions, options, assemblies,
input checksums, filtering rules, row counts and interval coverage totals.

Cloud reads use format-specific OpenDAL options, not a universal Polars
`storage_options` dictionary. Only request authenticated/provider-specific
features for the relevant URI; cloud access was documentation-reviewed, while a
small public HTTPS BED scan was executed. No authenticated S3/GCS/Azure service
was tested. Report this distinction when troubleshooting.

See [bioframe migration](#resource-3347c5774b80a5f1) for semantic checks;
polars-bio is not a drop-in replacement. Upstream benchmark speedups are specific
to datasets, hardware and operations, not a performance promise.


## Runtime notes

### Environment and dependencies

Requires Python 3.11–3.14 and polars-bio 0.36.0. Native wheels are available for major desktop/server platforms. Network access and provider credentials are needed only for remote data. External-reference CRAM needs a local FASTA and .fai.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "0.36.0"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/bioframe_migration.md`](#resource-3347c5774b80a5f1)
- [`references/configuration.md`](#resource-6d80a05867c68e64)
- [`references/file_io.md`](#resource-932ff20c4087c00f)
- [`references/interval_operations.md`](#resource-93c02149249d4994)
- [`references/pileup_operations.md`](#resource-0636ca3d3b22f84e)
- [`references/sql_processing.md`](#resource-5200a8c8bd28ff01)

<a id="resource-3347c5774b80a5f1"></a>

### `references/bioframe_migration.md`

<!-- embedded-resource: {"path":"references/bioframe_migration.md","encoding":"utf-8","bytes":4887,"sha256":"0b9a50bc7a9377240e9e65413302f3b42f9f783dcf7540c66d3120b60d41f212"} -->
````markdown
# Migrate from bioframe to polars-bio 0.36.0

Treat migration as a semantic port. Similar function names do not make the two
libraries drop-in replacements. Compare the [polars-bio range API](https://biodatageeks.org/polars-bio/api/operations/)
with the [bioframe interval API](https://bioframe.readthedocs.io/en/latest/api-intervalops.html).

| bioframe operation | polars-bio counterpart | Check during migration |
|---|---|---|
| `overlap` | `overlap` | bioframe defaults to left join; polars-bio outputs inner pairs |
| `closest` | `nearest` | k, ties, self-matches, no-target nulls, zero-gap distance |
| `count_overlaps` | `count_overlaps` | Count target records per original query, including duplicates |
| `coverage` | `coverage` | Union-covered bases, not hit counts or read depth |
| `merge` | `merge` | Different bookend/min_dist boundary behavior |
| `cluster` | `cluster` | Labels/bounds and preservation of input rows |
| `complement` | `complement(view_df=...)` | Explicit finite view DataFrame, matched coordinates |
| `subtract` | `subtract` | Fragment output lacks source annotations |

## Coordinates and schemas first

Bioframe typically uses BED-style 0-based half-open coordinates. polars-bio's
native readers default to **1-based closed**, including BED conversion. Specify
`use_zero_based=True` on readers when porting BED workflows. For manually built
Polars frames, attach `coordinate_system_zero_based=True` after verifying the
actual values. Metadata labels do not convert coordinates.

```python
# Template: both files use the same reference assembly.
import polars as pl
import polars_bio as pb

pb.set_option("datafusion.bio.coordinate_system_zero_based", True)
pb.set_option("datafusion.bio.coordinate_system_check", True)
peaks = pb.scan_table("peaks.bed6", schema="bed6")
peaks.config_meta.set(coordinate_system_zero_based=True)
genes = pb.scan_table("genes.bed6", schema="bed6")
genes.config_meta.set(coordinate_system_zero_based=True)

hits = pb.overlap(peaks, genes, suffixes=("_peak", "_gene")).collect()
```

Use `scan_table(..., schema="bed6")` if score/strand matter: `scan_bed` exposes
only BED4 fields even when the input has six or twelve columns. Generic table
readers do not automatically attach genomic coordinate metadata. Read schemas
by actual type, including unsigned positions and nested VCF/GFF attributes.

## Boundaries and grouping are not interchangeable

For half-open `[0,10)` and `[10,20)`, 0.36.0 `merge(min_dist=0)` returns two
intervals; `min_dist=1` joins them. Bioframe's default `min_dist=0` joins bookends.
Do not blanket-replace thresholds for every coordinate convention: test exact
gap boundaries and closed-coordinate inputs separately.

polars-bio signatures expose `on_cols` but currently reject non-None values.
Port stranded/sample-specific work by splitting matching input groups, applying
the operation and restoring group labels. A post-filter on joined strand
columns cannot correct an already computed count or nearest choice.

Default overlap returns only matched pairs. To reproduce a bioframe left join,
preserve stable query IDs and explicitly join unmatched query IDs back with null
target fields; `overlap_output="left"` means left **hits**, not a SQL left join.
Duplicate rows and multiple target hits require cardinality checks.

## pandas interoperability

```bash
uv pip install "polars-bio[pandas]==0.36.0" "polars==1.44.2"
```

The pandas extra requires pandas >=3.0. Optional conversion template:

```python
# pandas_df already contains half-open coordinates.
polars_df = pl.from_pandas(pandas_df)
polars_df.config_meta.set(coordinate_system_zero_based=True)
result = pb.merge(polars_df, min_dist=1).collect()
pandas_result = result.to_pandas()
pandas_result.attrs["coordinate_system_zero_based"] = True
```

Range APIs also support `output_type="pandas.DataFrame"`. A pandas index is not
an automatic stable row-ID column in Polars; materialize it deliberately when
needed. `LazyFrame.pb` supplies interval chaining; `DataFrame.pb` is for writes.

## Acceptance fixture before a large migration

Include intervals that are disjoint, overlapping, nested, duplicated and exactly
bookended; at least one absent contig; multiple nearest ties; and strand groups.
Check pair cardinality, zero-hit preservation, union length, complement bounds,
subtracted fragment provenance and coordinate metadata. Validate native Int32
indexing limits and Int16 depth limits before any custom-coordinate/deep-read job.

A lazy output is not a guarantee of bounded working memory: index builds, merge,
sort, aggregation and final collection can materialize substantial data. Measure
runtime and peak memory on representative data rather than repeating a fixed
speedup claim. The upstream paper reports operation- and dataset-specific
benchmarks; it does not establish a universal bioframe replacement performance.

````

<a id="resource-6d80a05867c68e64"></a>

### `references/configuration.md`

<!-- embedded-resource: {"path":"references/configuration.md","encoding":"utf-8","bytes":4405,"sha256":"f6c8cca032067556d13a8fd07f65405a220c0e1e61e1b1fdfc0f4971507f8306"} -->
````markdown
# Configuration and metadata (0.36.0)

The [release context implementation](https://github.com/biodatageeks/polars-bio/blob/0.36.0/polars_bio/context.py)
is the authority for defaults; some function docstrings incorrectly call
coordinate checking strict by default.

| Option | Actual default | Effect |
|---|---|---|
| `datafusion.execution.target_partitions` | `"1"` | DataFusion execution partition target |
| `datafusion.bio.coordinate_system_zero_based` | `"false"` | Readers default to 1-based closed output |
| `datafusion.bio.coordinate_system_check` | `"false"` | Missing metadata warns and falls back to session convention |
| `bio.interval_join_algorithm` | `"coitrees"` | Default interval join backend |

```python
import polars_bio as pb

pb.set_option("datafusion.bio.coordinate_system_zero_based", True)
pb.set_option("datafusion.bio.coordinate_system_check", True)
pb.set_option("datafusion.execution.target_partitions", 4)
assert pb.get_option("datafusion.execution.target_partitions") == "4"
```

`set_option` accepts boolean/numeric values and converts them to backend strings;
`get_option` returns a string (or None). Options affect a shared process context:
set them deliberately before constructing scans/registered tables, record them,
and restore previous values when a reusable workflow finishes. Four partitions
is an example, not a performance recommendation for every dataset. Each
partition and object-store fetch can increase memory consumption.

## Metadata versus coordinate conversion

I/O functions that expose `use_zero_based` convert their output coordinates and
set metadata. Explicit reader arguments override the global default. Native
BED is 0-based half-open; VCF/GFF/GTF and SAM text are 1-based. BAM's internal
stored position is 0-based. Read all files into one chosen convention.

```python
import polars as pl
import polars_bio as pb

closed = pl.DataFrame({"chrom": ["chr1"], "start": [1], "end": [10]})
closed.config_meta.set(coordinate_system_zero_based=False)
half_open = closed.with_columns((pl.col("start") - 1).alias("start"))
half_open.config_meta.set(coordinate_system_zero_based=True)
assert half_open.select("start", "end").row(0) == (0, 10)
```

`config_meta.set()` labels the existing values, never shifts them. Subtracting
one from an unsigned zero risks underflow: validate the source convention before
conversion, and use signed arithmetic when deriving lengths/differences.
Changing a global option does not convert or relabel existing frames.

Two-input interval operations reject disagreeing coordinate metadata. Strict
checking rejects absent metadata; lenient checking may hide an accidental
coordinate mismatch. Strict checking still does not validate genome assembly,
strand meaning, reference contig lengths or every biological interval rule.

## Inspect and retain metadata

```python
# Template: df is a frame returned by a genomic reader.
metadata = pb.get_metadata(df)
pb.print_metadata_summary(df)
pb.print_metadata_json(df)
assert metadata["coordinate_system_zero_based"] is True
```

`pb.set_source_metadata(df, format="bed", path="regions.bed")` records provenance;
it is not a coordinate converter or a substitute for explicit coordinate
metadata. Readers also retain headers needed for writing VCF/BAM/CRAM. Confirm
metadata after select/rename/concat, SQL, conversion to pandas, or saving and
reloading an intermediate format. Do not assume arbitrary SQL expressions or
Parquet round trips preserve this Python metadata.

## Streaming and logging

`scan_*` builds lazy readers, and supported sources deliver batches from
DataFusion to Polars. `lf.collect(engine="streaming")` selects Polars' streaming
engine for the plan but still returns a materialized DataFrame. Joins may build
an in-memory index; sorting, merge/cluster and dense pileup can need substantial
working memory. Use sinks when output size itself is large. Indexes and reader
pushdown support vary by format; do not equate lazy input with indexed access.

Call `pb.set_loglevel("info")` immediately after import if needed. Accepted levels
are `debug`, `info`, `warn` and `warning`. The upstream logging implementation
restricts later verbosity changes; start a new Python process if changing the
level does not take effect. For ordinary analysis leave logging at its default.
See [official auxiliary API](https://biodatageeks.org/polars-bio/api/auxiliary/).

````

<a id="resource-932ff20c4087c00f"></a>

### `references/file_io.md`

<!-- embedded-resource: {"path":"references/file_io.md","encoding":"utf-8","bytes":11758,"sha256":"72dbb6c5b90ca77984bf5f746591a760aad3f684f4f204da3dc8d1470012893a"} -->
````markdown
# File I/O (polars-bio 0.36.0)

Use the [reader API](https://biodatageeks.org/polars-bio/api/reading/),
[format guide](https://biodatageeks.org/polars-bio/features/reading/), and
[writer API](https://biodatageeks.org/polars-bio/api/writing/).
The examples with filenames are templates. Small synthetic local reads and
round trips were exercised on 0.36.0/Polars 1.44.2; inspect real input schemas.

## Select a format-specific entry point

| Format | Eager / lazy | SQL registration | Native output |
|---|---|---|---|
| BED | `read_bed` / `scan_bed` | `register_bed` | No BED writer |
| VCF text | `read_vcf` / `scan_vcf` | `register_vcf` | `write_vcf` / `sink_vcf` |
| BCF binary | `read_bcf` / `scan_bcf` | `register_bcf` | No BCF writer |
| VCF Zarr | `read_vcf_zarr` / `scan_vcf_zarr` | `register_vcf_zarr` | None |
| BAM | `read_bam` / `scan_bam` | `register_bam` | `write_bam` / `sink_bam` |
| SAM | `read_sam` / `scan_sam` | `register_sam` | `write_sam` / `sink_sam` |
| CRAM | `read_cram` / `scan_cram` | `register_cram` (reference caveat below) | `write_cram` / `sink_cram` |
| GFF / GTF | `read_gff` / `scan_gff`; `read_gtf` / `scan_gtf` | `register_gff` / `register_gtf` | None |
| FASTA / FASTQ | `read_fasta` / `scan_fasta`; `read_fastq` / `scan_fastq` | `register_fasta` / `register_fastq` | Corresponding `write_*` / `sink_*` |
| Hi-C pairs | `read_pairs` / `scan_pairs` | `register_pairs` | None |
| Tabular text | `read_table` / `scan_table` | Use `from_polars` | Use Polars |

0.36.0 also has BGEN/PGEN, BigWig/BigBed, Cooler, MSA and structure readers.
Consult their specific signatures and companion-file requirements when needed;
this reference's examples concern genomic intervals and the formats above.

## BED and custom tables

`read_bed`/`scan_bed` expose `chrom` (String), `start`/`end` (UInt32) and
`name` (String). BED3 yields a null name. Extra BED6/BED12 fields are discarded,
not auto-detected into extra columns. Do not lose strand or exon block structure
by assuming a BED12 input is twelve output columns.

```python
import polars as pl
import polars_bio as pb

# Preserve native half-open coordinates.
regions = pb.scan_bed("regions.bed", use_zero_based=True)

# Preserve BED6 annotations; generic table readers do not convert coordinates.
bed6 = pb.scan_table("regions.bed6", schema="bed6")
bed6.config_meta.set(coordinate_system_zero_based=True)

# Nonstandard, headerless TSV: explicit Polars schema.
custom = pl.scan_csv("regions.tsv", separator="\t", has_header=False,
                     schema={"chrom": pl.String, "start": pl.Int64,
                             "end": pl.Int64, "label": pl.String})
custom.config_meta.set(coordinate_system_zero_based=True)
```

Despite its `Dict` annotation, `read_table`/`scan_table` expect a named schema
such as `"bed3"`/`"bed6"`/`"bed12"`, not a dictionary of Python types. They wrap
Polars TSV scanning; pass Polars CSV options as appropriate. Handle `track`,
`browser` and comment lines explicitly and validate field counts. BED12 block
columns need parsing/explosion if analysis is at exon level, not outer span.

There is no `pb.write_bed`: select the intended ordered BED columns and use
Polars tab-separated output with no header after confirming 0-based coordinates.

## VCF, BCF and VCF Zarr

```python
variants = pb.scan_vcf("cohort.vcf.gz", use_zero_based=True,
                       info_fields=["AF"], format_fields=["GT", "DP"])
binary = pb.scan_bcf("cohort.bcf", use_zero_based=True,
                     info_fields=[], format_fields=["GT"])
local_zarr = pb.scan_vcf_zarr("cohort.vcz", use_zero_based=True,
                             info_fields=[], format_fields=[])
```

VCF and BCF entry points are distinct; passing `.bcf` to `read_vcf` is rejected.
Base VCF columns include `chrom`, `start`, `end`, `id`, `ref`, `alt`, `qual` and
`filter`. Executed VCF output had UInt32 bounds and Float64 `qual`. There is no
universal raw `info` string: `info_fields=None` expands header declarations;
`[]` excludes them. FORMAT behaves analogously. Inspect list versus scalar
fields from their VCF Number declarations before filtering.

Single-sample FORMAT appears at the top level, with collision handling such as
`fmt_DP` when INFO already owns `DP`. Multisample `genotypes` is a struct of
per-field lists; sample order is in `pb.get_metadata(df)["header"]["sample_names"]`.
`samples=[...]` is case sensitive and follows requested order; missing names
warn and are skipped. Validate the selected names/count instead of treating a
warning as proof that every requested sample was loaded.

BCF additionally supports `genotype_output="dosage"` with
`format_fields=["GT"]`: nullable Int8 ALT counts, biallelic only, missing/partial
calls null. It is not an imputed dosage-probability reader. This option is absent
from text VCF. VCF Zarr uses local directory paths and has its own
`genotype_encoding_raw` option; do not pass that option to VCF/BCF.

VCF interval span is a representation of the record, not a complete model of
structural-variant breakends or all allele effects. Confirm END, REF length,
symbolic alleles and multiallelic normalization against the biological question.
Variant-record counts are not allele counts or independent sample counts.

### VCF writes and fidelity

```python
# Retains per-record INFO/FORMAT key layout as well as source metadata.
lf = pb.scan_vcf("cohort.vcf", use_zero_based=True,
                  preserve_record_layout=True)
pb.sink_vcf(lf.filter(pl.col("qual") > 30), "filtered.vcf.bgz")
```

Keep `_vcf_info_keys`, `_vcf_format_keys` and their metadata to retain source
key layout. Numeric values can still be canonicalized, so this is not a byte
identity guarantee. Local input header text is preserved; remote headers are
rebuilt from typed metadata and can lose free-form provenance lines. Added
annotation fields require correct header declarations. A declared `INFO_<id>`
column can supply source INFO values when an annotation column shadows `<id>`.
Write a small file and re-read with a VCF parser before relying on a transformed
header/schema. BCF is input-only; `write_vcf` emits text even if given a misleading
extension, so use `.vcf`, `.vcf.gz` or `.vcf.bgz`.

## BAM, SAM and CRAM

Executed SAM/BAM schemas contain `name`, `chrom`, `start`, `end`, `flags`,
`cigar`, `mapping_quality`, `mate_chrom`, `mate_start`, `sequence`,
`quality_scores`, `template_length`. Bounds and flags are UInt32;
`template_length` is Int32. Unmapped positions can be null. Read optional tags
with `tag_fields=["NM", "MD"]`; `infer_tag_types=True` samples 100 records by
default. For unsampled/custom tags supply SAM hints such as `"pt:i"` or
`"ML:B:C"`, not a guessed string cast.

```python
alignments = pb.scan_bam("reads.bam", use_zero_based=True,
                         tag_fields=["NM", "MD"])
cram = pb.scan_cram("reads.cram", reference_path="reference.fa",
                    use_zero_based=True)
pb.sink_bam(alignments, "filtered.bam", sort_on_write=True)
```

An index is optional for a full sequential scan. Neighboring BAI/CSI (BAM),
CRAI (CRAM), TBI/CSI (compressed VCF/GFF/GTF/pairs), or CSI (BCF) enables supported
indexed paths. Validate a region query against a full-scan fixture before
assuming a complex filter is pushed down. Keep index and data versions matched.

External-reference CRAM reads require a local FASTA and `.fai`; embedded-reference
files may omit it. `register_cram` and `depth` lack `reference_path`; use a reader
plus `from_polars` for SQL, or convert external-reference CRAM to BAM for depth.
CRAM MD/NM tags have an upstream reader limitation; use BAM when those tags are
required. Verify contig names, lengths and reference identity, not just a filename.

`write_*` returns the row count; `sink_*` returns None. BAM/SAM/CRAM offer
`sort_on_write`; sorting may buffer data. CRAM writers **require** `reference_path`.
Preserve sequence headers and coordinate metadata, verify reference ordering for
index creation, and create/check an index separately; writing is not evidence of
an index. Alignment-span overlap includes CIGAR-skipped regions unless the reads
are split into aligned blocks; choose depth for CIGAR-aware coverage instead.

## Annotation, sequence and pairs schemas

- GFF/GTF use UInt32 `start`/`end`, `type`, `source`, Float32 `score`, `strand`,
  UInt32 `phase`. Default `attributes` is `List(Struct(tag, value))`. Use
  `attr_fields=["ID", "Name"]` for those GFF3 keys or actual GTF keys such as
  `["gene_id", "gene_name"]`; projected fields replace the attributes column.
  Missing keys are not evidence that a gene lacks the biological annotation.
- FASTA uses String `name`, `description`, `sequence`. FASTQ adds String
  `quality_scores`. Validate sequence/quality lengths and quality encoding for
  the producing technology. Both formats have writers and lazy sinks.
- Pairs uses `readID`, `chrom1`, `pos1`, `chrom2`, `pos2`, `strand1`, `strand2`;
  positions are UInt32 in the exercised fixture and obey `use_zero_based`.
  These are two contact points, not automatically one contiguous interval.

`describe_vcf`/`describe_bcf` inspect variant field definitions;
`describe_bam`/`describe_sam`/`describe_cram` sample tags. Discovery from a sample
cannot prove a rare tag never occurs. Check exact signatures: describe helpers
do not all expose the same cloud or concurrency arguments.

## Remote data and compression

These are object/file reads, not a paginated REST service. For supported remote
readers pass URI strings (`s3://`, `gs://`, `az://`, HTTP(S)) and individual
options. SAM and VCF Zarr do not expose the common cloud options; do not assume
cloud support for every `read_*`. A small public HTTPS BED read was executed;
authenticated provider access remains untested.

[Official cloud options](https://biodatageeks.org/polars-bio/features/cloud/):

| Option | 0.36.0 behavior |
|---|---|
| `chunk_size` | MiB per ranged request, usually 8 for readers/scans; 64 for most registration helpers; `register_fasta` uses 8 |
| `concurrent_fetches` | Default 8 on functions exposing it, not 1; supported backend/path dependent |
| `allow_anonymous` | Default True for supported public S3/GCS reads; set False for authentication |
| `max_retries`, `timeout` | Common defaults 5 and 300 seconds |
| `enable_request_payer` | S3-only requester-pays option; enabling can incur charges |

S3 supports `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`,
`AWS_REGION`/`AWS_DEFAULT_REGION`, and custom `AWS_ENDPOINT_URL`. GCS supports
`GOOGLE_APPLICATION_CREDENTIALS`. Azure uses `AZURE_STORAGE_ACCOUNT`,
`AZURE_STORAGE_KEY`, and `AZURE_ENDPOINT_URL`; anonymous/concurrent capabilities
are not equivalent to S3/GCS. Verify the provider's supported credential path
instead of assuming every cloud SDK default credential chain is implemented.
Never embed credentials in a published URL or source file.

Object reads can require HEAD and ranged GET support. At eight 8-MiB fetches,
up to 64 MiB can be in flight per stream, before parser and join allocations.
`concurrent_fetches=1` reduces concurrency but does not guarantee GET-only signed
URL compatibility for every HTTP/indexed path. Keep request limits small when
probing, and do not interpret `limit()` as a guarantee of tiny network transfer.

GZIP and BGZF differ: a `.gz` suffix does not prove BGZF or indexability. A plain
GZIP BED fixture succeeded in 0.36.0 despite an outdated reader docstring.
For VCF/FASTA/FASTQ writes, `.gz` selects GZIP and `.bgz` selects BGZF; native BAM
is BGZF. Use BGZF plus the appropriate matching index for supported selective
reads. Parallel decompression, fetching, and indexed parsing are separate
features; none is guaranteed across every format merely by compressing a file.

````

<a id="resource-93c02149249d4994"></a>

### `references/interval_operations.md`

<!-- embedded-resource: {"path":"references/interval_operations.md","encoding":"utf-8","bytes":7369,"sha256":"31651d77bfb17ff89eaf7526e5edc372580465be1adef25f07b097330a7159c7"} -->
````markdown
# Genomic interval operations (polars-bio 0.36.0)

Use the [current API](https://biodatageeks.org/polars-bio/api/operations/) alongside
[release source](https://github.com/biodatageeks/polars-bio/blob/0.36.0/polars_bio/range_op.py).
Signatures alone are insufficient: `on_cols` is present but rejected. The examples
below use small synthetic half-open intervals and were executed on Polars 1.44.2.

## Prepare inputs

All eight operations accept Polars DataFrames/LazyFrames; supported registered
tables or file paths can also be supplied. Prefer explicit reader results when
format options or coordinate conventions matter. Default column names are
`chrom`, `start`, `end`; use `cols1`/`cols2` for two inputs, `cols` for one input,
and `view_cols` for complement bounds.

```python
import polars as pl
import polars_bio as pb

pb.set_option("datafusion.bio.coordinate_system_zero_based", True)
pb.set_option("datafusion.bio.coordinate_system_check", True)
a = pl.DataFrame({"chrom": ["chr1", "chr1", "chr2"],
                  "start": [0, 10, 0], "end": [10, 20, 10]})
b = pl.DataFrame({"chrom": ["chr1", "chr1"],
                  "start": [5, 8], "end": [12, 15]})
for frame in (a, b):
    frame.config_meta.set(coordinate_system_zero_based=True)
```

Validate assembly and contig aliases independently of coordinate metadata.
Require integer, non-null bounds, positive-length intervals, and finite genome
limits. Keep a row ID before a join if duplicate records are meaningful. The
COITrees backend uses signed Int32 interval positions even when the output
retains Int64 columns; check upper bounds before indexing.

## Overlap, hits, counts and covered bases

```python
pairs = pb.overlap(a, b, suffixes=("_query", "_target")).collect()
assert pairs.height == 4

hits = pb.overlap(a, b, overlap_output="left", distinct_output=True).collect()
assert hits.height == 2

counts = pb.count_overlaps(a, b).collect().sort("chrom", "start")
assert counts["count"].to_list() == [2, 2, 0]

covered = pb.coverage(a, b).collect().sort("chrom", "start")
assert covered["coverage"].to_list() == [5, 5, 0]
```

`overlap` defaults to an inner pair join, not a left join. Default suffixes are
`("_1", "_2")`. `overlap_output="left"` retains original left names; without
`distinct_output=True` the left row repeats per match. Distinct output operates
on source row identity, not unique coordinate values.

`count_overlaps` returns original query fields plus Int64 `count` (default
suffixes `("", "_")`). Default `naive_query=True` uses the native path and
internally exchanges operands, so a general build/probe memory rule does not
apply unchanged. Keep this tested default unless separately checking the
alternative strategy's schema, metadata and boundary behavior.

`coverage` returns original query fields plus Int64 `coverage`: union length of
intersections with targets. Overlapping targets do not double count a base.
For the example, two targets hit each chr1 query but only five bases per query
are covered. Divide by `end-start` for a half-open coverage fraction, or by
`end-start+1` for closed intervals. Read depth is a different measurement.

## Nearest

```python
nearest = pb.nearest(a, b, k=3).collect()
nonoverlapping = pb.nearest(a, b, overlap=False).collect()
without_distance = pb.nearest(a, b, distance=False).collect()
```

The defaults are `k=1`, `overlap=True`, `distance=True`, suffixes `("_1", "_2")`.
`k=3` is implemented in 0.36.0. A query with no target on its contig retains a
row whose target fields and distance are null. Requesting k larger than the
candidate set does not fabricate k real neighbors.

Distance counts intervening bases: `[0,10)` to `[10,20)` has distance 0;
`[0,10)` to `[12,20)` has distance 2. Closed `[1,10]` to `[11,20]` also has
zero intervening bases. Thus `distance == 0` is not an overlap test. Recompute
intersection using the proper inequality if that distinction matters.
Tie order is not a biological ranking: for reproducible annotation define an
explicit tie policy and test it. A self-nearest query can select the same row;
there is no documented `exclude_self` or strand-direction parameter here.

## Merge and cluster

```python
separate = pb.merge(a).collect()                # 3 rows: bookends stay separate
joined = pb.merge(a, min_dist=1).collect()       # chr1 becomes [0,20)
clusters = pb.cluster(a, min_dist=1).collect()
assert separate.height == 3
assert joined.height == 2
assert "n_intervals" in joined.columns
assert {"cluster", "cluster_start", "cluster_end"} <= set(clusters.columns)
```

In 0.36.0, `min_dist=0` merges overlapping intervals; it does not join adjacent
half-open bookends. For integer half-open bounds, `min_dist=1` joins bookends.
The effective gap threshold is strict in half-open mode: verify a gap equal to
and just below the chosen threshold. Closed-coordinate boundary comparisons
also depend on the coordinate metadata; do not transplant bioframe thresholds.

`merge` discards additional annotations and returns bounds plus `n_intervals`.
`cluster` retains rows and adds cluster labels and bounds; labels are execution
identifiers, not stable biological IDs. It has no `on_cols` parameter.

## Complement and subtract

```python
genome = pl.DataFrame({"chrom": ["chr1", "chr2"],
                       "start": [0, 0], "end": [20, 10]})
genome.config_meta.set(coordinate_system_zero_based=True)
gaps = pb.complement(b, view_df=genome).collect().sort("chrom", "start")
fragments = pb.subtract(a, b).collect().sort("chrom", "start")
assert fragments.select("chrom", "start", "end").rows() == [
    ("chr1", 0, 5), ("chr1", 15, 20), ("chr2", 0, 10)]
assert gaps.rows() == fragments.rows()
```

Give complement finite, valid, nonoverlapping assembly view bounds; check the
view's coordinates yourself rather than relying on two-input metadata validation.
Without a view the implementation extends contigs toward Int64 maximum, which
is not a genome definition. Subtraction can split one source interval into
several coordinate fragments and does not carry source annotations: rejoin to
explicit IDs if provenance matters, accounting for duplicate/overlapping sources.

## Grouping, output and execution

Non-None `on_cols` currently raises `AssertionError` for overlap, nearest,
coverage, count_overlaps and merge. For same-strand or within-sample operations,
partition both inputs by the grouping values, operate only on corresponding
partitions, and restore those keys in the output. Filtering an unstranded count
or nearest result after computation does not fix its semantics.

Most calls return LazyFrames; eager Polars, pandas (optional extra), and
`datafusion.DataFrame` output are supported by range operations. Avoid assuming
this `output_type` set applies to `depth` or `sql`. Interval method chaining is
`a.lazy().pb.overlap(b)`, not `a.pb.overlap(b)`. Projection after pair joins must
use suffixed names before feeding a new single-interval operation.

Output batch streaming does not mean constant memory: many operations retain
an index, sort or aggregate input, and `.collect()` materializes the final
result. Do not swap arguments solely to optimize memory when query semantics
must stay fixed. Benchmark a representative subset and use sinks for large
outputs. Parallel partitioning can alter output order; sort explicitly for
comparisons and reproducible exports.

````

<a id="resource-0636ca3d3b22f84e"></a>

### `references/pileup_operations.md`

<!-- embedded-resource: {"path":"references/pileup_operations.md","encoding":"utf-8","bytes":6008,"sha256":"b616dd3aaddb41d198763d854188fabf8a931ae14c183ab93bfeab28990daf5e"} -->
````markdown
# Read depth (polars-bio 0.36.0)

`pb.depth()` computes CIGAR-aware read depth for BAM, SAM and self-contained
CRAM input. This differs from `pb.coverage(query, targets)`, which measures
union-covered interval length. See the [depth API](https://biodatageeks.org/polars-bio/api/operations/)
and [pinned native coverage implementation](https://github.com/biodatageeks/datafusion-bio-functions/blob/v0.22.2/datafusion/bio-function-pileup/src/coverage.rs).

## Arguments and output

```python
# Template: supply a validated alignment file.
import polars_bio as pb
blocks = pb.depth("sample.bam", use_zero_based=True,
                   filter_flag=1796, min_mapping_quality=20).collect()
```

| Argument | Default | Meaning |
|---|---|---|
| `filter_flag` | `1796` | Exclude reads carrying any bit in mask |
| `min_mapping_quality` | `0` | Minimum MAPQ; no base-quality filtering |
| `binary_cigar` | `True` | Binary CIGAR path |
| `dense_mode` | `"auto"` | Dense when contig lengths are available; also `"force"` / `"disable"` |
| `use_zero_based` | `None` | Session convention; True requests half-open/zero-based |
| `per_base` | `False` | True requires dense accumulation with contig lengths |
| `output_type` | `"polars.LazyFrame"` | Also `"polars.DataFrame"` or optional `"pandas.DataFrame"` |

Block columns: `contig` String, `pos_start`/`pos_end` Int32, `coverage` Int16.
Per-base columns: `contig` String, `pos` Int32, `coverage` Int16. The default
block output omits zero-depth blocks in the exercised fixtures. Per-base dense
output includes zeroes across represented contig lengths. Check which contigs
were emitted, especially contigs with no reads, rather than assuming a whole
reference denominator. Dense accumulation needs memory proportional to contig
length even when the returned run-length encoding is small.

Index files are auto-discovered but a sequential SAM/BAM scan works without
one. The Python depth API has no `reference_path`; external-reference CRAM needs
a suitable conversion to BAM, whereas `read_cram` can accept a local reference.
Do not pass CRAM-reader or cloud-I/O keyword arguments that depth does not expose.

## Filters and CIGAR semantics

Default 1796 = 4 + 256 + 512 + 1024: excludes unmapped, secondary, QC-failed and
duplicate reads. Supplementary (2048) is **not** excluded. If the protocol calls
for excluding it, use `filter_flag=1796 | 2048`. MAPQ 255 often means unavailable
mapping quality; a lower-bound threshold does not automatically exclude it.

Native CIGAR behavior, verified with a synthetic spliced/deletion-bearing read:

| Operation | Coverage effect |
|---|---|
| `M`, `=`, `X` | Count aligned reference positions |
| `D`, `N` | Advance reference position without coverage |
| `I`, `S`, `H`, `P` | Do not add covered reference positions |

For a read starting at SAM POS 2 with `3M2D2M3N2M`, half-open covered blocks are
`[1,4)`, `[6,8)`, `[11,13)`. Deletions are not counted as aligned bases.
The API does not expose minimum base quality or paired-mate overlap correction;
report this as read coverage, not fragment coverage or a nucleotide pileup.
Align filter semantics before comparing with samtools/mosdepth defaults.

## Native numerical limitation

In 0.36.0, depth accumulation is emitted via a narrowing Int16 cast. A tiny
fixture of **32,768 reads at one base returned -32,768**. This is silent overflow,
not negative biological coverage. High positive counts may also wrap to plausible
small values, so merely checking for negatives is insufficient. Choose an
independent wider-depth implementation when such depths are possible; widening
the already emitted result does not repair it. Cast to Int64 before subsequent
multiplication/summation only when source depth is known to be within range.

## Correct summary denominators

Do not average block rows: long and short blocks represent different numbers of
bases. This executed synthetic example includes known zero-depth target space:

```python
import polars as pl

# Half-open blocks entirely within a known 20-base assay target.
blocks = pl.DataFrame({"pos_start": [0, 10], "pos_end": [10, 15],
                        "coverage": [2, 4]})
target_bases = 20
summary = blocks.select(
    ((pl.col("pos_end").cast(pl.Int64) - pl.col("pos_start").cast(pl.Int64))
      * pl.col("coverage").cast(pl.Int64)).sum().alias("aligned_base_total")
)
mean_depth_over_target = summary["aligned_base_total"][0] / target_bases
assert mean_depth_over_target == 2.0  # 10*2 + 5*4 over 20 bases
```

For a real panel, merge/normalize target intervals to a nonoverlapping union,
intersect blocks with those targets, calculate **clipped intersection lengths**,
then divide the weighted total by the entire union length, including uncovered
bases. A left overlap join alone does not clip bounds; repeated overlapping
targets can double count. For closed intervals the length formula adds one.
A block-row median is not a base-weighted median; build a depth histogram weighted
by represented bases and add the zero-depth remainder instead.

## Adequately covered regions and gaps

```python
# Template: this call explicitly requests half-open coordinates.
depth = pb.depth("sample.bam", use_zero_based=True).collect()
intervals = depth.rename({"contig": "chrom", "pos_start": "start", "pos_end": "end"})
intervals.config_meta.set(coordinate_system_zero_based=True)
adequate = intervals.filter(pl.col("coverage") >= 30)
# min_dist=1 merges adjacent integer half-open blocks in 0.36.0.
merged = pb.merge(adequate, min_dist=1).collect()

# Bounds must match the assembly or assay being assessed.
genome = pl.DataFrame({"chrom": ["chr1"], "start": [0], "end": [1000]})
genome.config_meta.set(coordinate_system_zero_based=True)
gaps = pb.complement(adequate, view_df=genome).collect()
```

For panel QC use the panel bounds, not arbitrary whole-chromosome sizes. Report
assembly, mask/quality filters, read versus fragment semantics, coordinate
convention, low-coverage threshold and denominator together.

````

<a id="resource-5200a8c8bd28ff01"></a>

### `references/sql_processing.md`

<!-- embedded-resource: {"path":"references/sql_processing.md","encoding":"utf-8","bytes":5714,"sha256":"34933a5084ecc188753fc5cd437f4fd587f4df02d4d57850112b950e491ed362"} -->
````markdown
# DataFusion SQL in polars-bio 0.36.0

Registration is `register_<format>(path, name=...)`, `from_polars(name, frame)`
or `register_view(name, query_string)`. `pb.sql(query)` returns a Polars LazyFrame.
Consult the [SQL reference](https://biodatageeks.org/polars-bio/api/sql/)
and [registration implementation](https://github.com/biodatageeks/polars-bio/blob/0.36.0/polars_bio/sql.py)
for each function's actual arguments; there is no universal registration signature.

## Small reference query for half-open hit counts

This synthetic workflow was executed. It uses a chromosome equijoin followed by
conditional aggregation to retain zero-hit queries. It is a correctness fixture,
not a scalable range-join plan: the within-contig candidate product can be huge.
Use `pb.count_overlaps` for real interval-count workloads.

```python
import polars as pl
import polars_bio as pb

pb.set_option("datafusion.bio.coordinate_system_zero_based", True)
query = pl.DataFrame({"query_id": ["q1", "q2", "q3"],
    "chrom": ["chr1", "chr1", "chr2"],
    "start": [0, 10, 0], "end": [10, 20, 10]})
target = pl.DataFrame({"chrom": ["chr1", "chr1"],
    "start": [5, 8], "end": [12, 15]})
for frame in (query, target):
    frame.config_meta.set(coordinate_system_zero_based=True)
pb.from_polars("query_regions", query)
pb.from_polars("target_regions", target)

counts = pb.sql('''
    SELECT q.query_id,
           SUM(CASE WHEN q.start < t.end AND t.start < q.end
                    THEN 1 ELSE 0 END) AS hit_count
    FROM query_regions q
    LEFT JOIN target_regions t
      ON q.chrom = t.chrom
    GROUP BY q.query_id ORDER BY q.query_id
''').collect()
assert counts["hit_count"].to_list() == [2, 2, 0]

pb.register_view("chr1_targets", "SELECT * FROM target_regions WHERE chrom = 'chr1'")
assert pb.sql("SELECT COUNT(*) AS n FROM chr1_targets").collect()["n"][0] == 2
```

For **closed** intervals use `q.start <= t.end AND t.start <= q.end`. `BETWEEN`
is inclusive at both ends, so it is not the half-open point-in-interval rule.
A containment join (`v.start >= r.start AND v.end <= r.end`) is a different
question from an overlap join. Decide whether a variant is counted by its
anchor start or its full record span. `COUNT(*)` on a left join includes the
null target row; count a non-null target key instead. Grouping only by
coordinates collapses distinct duplicate query rows, so preserve a query ID.

### Native SQL range-join limitation

In 0.36.0, the optimizer's interval join path is not interchangeable with a
standard SQL left join. A tested `LEFT JOIN ... ON q.chrom=t.chrom AND
q.start<t.end AND t.start<q.end` failed for Int64/UInt32 coordinates with a
mixed-width arithmetic error. Casting bounds to Int32 made it execute but
**dropped the unmatched query**, violating left-join expectations. Do not use
that cast as a correctness fix. The conditional-aggregation fixture above
avoids the range predicate in ON; prefer the explicit interval APIs for normal
work. Check zero-hit preservation and numerical results after future upgrades.

## Register files with a chosen session convention

File examples below are templates. Set the convention **before** registering
files: several registration helpers do not accept `use_zero_based`.

```python
pb.set_option("datafusion.bio.coordinate_system_zero_based", True)
pb.register_vcf("cohort.vcf.gz", name="variants", info_fields=[], format_fields=[])
pb.register_bcf("cohort.bcf", name="binary_variants", format_fields=["GT"])
pb.register_bed("regions.bed", name="regions")
pb.register_fasta("reference.fa", name="reference_sequences")
pb.register_gff("genes.gff3", name="genes", attr_fields=["ID", "gene_biotype"])

coding = pb.sql('''
    SELECT chrom, start, end, "ID"
    FROM genes
    WHERE type = 'gene' AND gene_biotype = 'protein_coding'
''').collect()
```

Annotation keys vary by producer: request and verify actual keys from the file.
Do not apply `attributes LIKE ...` to the GFF list-of-structs column. Attribute
projection gives directly queryable scalar columns. Column names such as `end`
or mixed-case identifiers can require double quotes in complex SQL.

`register_fasta` exists. `register_sam` has no cloud-parameter suite. `register_vcf_zarr` exists for local stores and accepts `use_zero_based`; its
arguments differ from the text VCF helper. `register_cram` cannot accept an external
reference; use `scan_cram(..., reference_path="ref.fa")` then `from_polars`.
This differs from the separate `read_cram`/`scan_cram` capability.

## Combine SQL and interval calls safely

```python
# Template: tables were registered above in half-open coordinates.
high_quality = pb.sql('SELECT chrom, start, "end" FROM variants WHERE qual > 30').collect()
regions = pb.sql('SELECT chrom, start, "end" FROM regions').collect()
for frame in (high_quality, regions):
    # Label only because the registration convention and SQL are known.
    frame.config_meta.set(coordinate_system_zero_based=True)
hits = pb.overlap(regions, high_quality).collect()
```

SQL outputs are not guaranteed to carry coordinate/format metadata. Inspect and
reattach the confirmed convention before range operations; reconstructing full
format headers after arbitrary SQL is a separate task. Repeated registration
uses a process-global context: use distinct, predictable table names.

DataFusion SQL supports aggregation, CTEs, windows and joins, but it is neither
Polars SQL nor a database with server-side cursor pagination. A LazyFrame result
does not make arbitrary SQL joins bounded-memory. Inspect cardinality on a small
subset and use interval APIs where their semantics and index strategy fit.
Never interpolate untrusted table names, paths or values directly into SQL.

````
