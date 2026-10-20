---
name: bioinformatics-gget
description: "Queries 20+ bioinformatics resources through CLI/Python. Supports quick lookups of gene info, BLAST/BLAT, viral sequence downloads, PDB/mmCIF structures, G2P residue annotations, enrichment analysis, OpenTargets, COSMIC, CELLxGENE, and 8cube mouse specificity/expression data. Best for interactive exploration and simple queries. For batch processing or advanced BLAST use biopython; for multi-database Python workflows use bioservices."
relations: "bioinformatics-biopython, bioinformatics-bioservices, bioinformatics-ontology-term-resolution, research-database-lookup"
metadata:
  category: "bioinformatics"
  display-name: "gget"
  source-file: "bioinformatics/bioinformatics-gget.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Queries 20+ bioinformatics resources through CLI/Python."
---

# gget

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-gget --output /tmp/bioinformatics-gget-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

gget is a command-line bioinformatics tool and Python package providing unified access to 20+ genomic databases and analysis methods. Query gene information, sequence analysis, protein structures, viral sequences, expression data, disease associations, and mouse tissue/cell specificity metrics through a consistent interface. Most gget modules work both as command-line tools and as Python functions.

**Important**: The databases queried by gget are continuously updated, which sometimes changes their structure. Guidance here targets gget 0.30.8 (reviewed 2026-09-30). For reproducible work, pin `gget==0.30.8`; for broken upstream database adapters, update gget after checking release notes.

## Installation

Install gget in a clean virtual environment to avoid conflicts:

```bash
# Reproducible install targeting this skill
uv venv --python 3.13 .venv
source .venv/bin/activate
uv pip install "gget==0.30.8"
```

```python
import gget
```

## Quick Start

Inspect module-specific syntax before querying:

```bash
gget info --help
gget pdb --help
```

Most modules return:
- **Command-line**: JSON (default) or CSV with `-csv` flag
- **Python**: DataFrame or dictionary

Common flags across modules:
- `-o/--out`: Save results to file
- `-q/--quiet`: Suppress progress information
- `-csv`: Return CSV format (command-line only)

Python argument names generally match long CLI options without leading dashes. For example, `--census_version` becomes `census_version=...`. Use `gget <module> --help` for CLI syntax and `inspect.signature(gget.<module>)` for Python; CLI flags such as `--download` may have no Python equivalent.

## Module Categories

gget exposes 24 modules in six categories. Parameters, CLI and Python examples, and
return shapes for every one are in
[references/module_catalog.md](#resource-eacce0354021a90b); fuller per-parameter
documentation is in [references/module_reference.md](#resource-db35f7c9eb17a8c6).

| Category | Modules |
| --- | --- |
| 1. Reference & gene information | `ref` (Ensembl reference downloads), `search` (gene search), `info` (gene/transcript detail), `seq` (nucleotide and protein sequences) |
| 2. Sequence analysis & alignment | `blast`, `blat`, `muscle` (multiple alignment), `diamond` (local alignment) |
| 3. Structural & protein analysis | `pdb` (PDB/mmCIF structures and metadata), `g2p` (residue annotations and isoform maps), `elm` (linear motifs), `alphafold` (deprecated prediction wrapper) |
| 4. Expression & disease data | `archs4` (correlation, tissue expression), `cellxgene` (single-cell), `enrichr` (enrichment), `bgee` (orthology and expression), `opentargets` (disease and drug), `cbio` (cancer genomics), `cosmic` (mutations) |
| 5. Viral & mouse specificity | `virus` (viral sequences), `8cube` (mouse specificity and expression) |
| 6. Additional tools | `mutate` (mutated sequences), `gpt` (deprecated text generation), `setup` (install module dependencies) |

Several modules need a one-time `gget setup` before first use (`elm`, `cellxgene`, `cbio`; legacy `alphafold`/`gpt`), and `cosmic` prompts for COSMIC credentials to download its database.

## Common Workflows

Worked multi-module pipelines — gene characterization, structural comparison, expression
and enrichment analysis, disease and drug association, orthology comparison, and
reference-file preparation for kallisto or alignment — are in
[references/common_workflows.md](#resource-01f36363138fca34), with longer versions in
[references/workflows.md](#resource-87638ec0985efc91).

## Best Practices

### Data Retrieval
- Use `--limit` where supported; it is often a local cap, not a complete pagination mechanism
- Save results with `-o/--out` for reproducibility
- Check database versions/releases for consistency across analyses
- Use `--quiet` in production scripts to reduce output

### Sequence Analysis
- For BLAST/BLAT, start with default parameters, then adjust sensitivity
- Use `gget diamond` with `--threads` for faster local alignment
- Save DIAMOND databases with `--diamond_db`; gget still requires the reference input
- For multiple sequence alignment, use `-s5/--super5` for large datasets

### Expression and Disease Data
- Gene symbols are case-sensitive in cellxgene (e.g., 'PAX7' vs 'Pax7')
- Install optional dependencies for cellxgene, elm, and cbio with `gget setup <module>`
- For enrichment, record the full library name and release, not only a shortcut:
  [the adapter](https://github.com/scverse/gget/blob/main/gget/gget_enrichr.py)
  maps shortcuts to specific dated libraries, and non-human/mouse species need
  full species-specific names. For human/mouse, supply the tested-gene universe
  through `background_list` when appropriate; custom backgrounds are not
  supported for the other species. Report mapped/unmapped query and background
  counts and adjusted p-values, so identifier loss and selection bias are visible.
- Cache cBioPortal data with `-dd` to avoid repeated downloads
- Open Targets filters are local and applied after `limit`; expression fetches only the first page (at most 3000 rows). Other paginated resources use the server default page. Do not treat results as exhaustive.
- `gget.info` returns IDs in its index; preserve that index when saving CSV. ARCHS4 tissue labels use `id`, correlations use `pearson_correlation`; Enrichr uses `path_name` and `adj_p_val`.
- `gget.search` matches descriptions and synonyms; select an exact `gene_name` and reject ambiguity instead of taking the first result.
- Census `meta_only=True` returns cells, not datasets, and ignores the gene filter. Scope by dataset/cell metadata and pin a dated Census release.

### Structures and residue annotations
- Prefer `gget.pdb(..., resource="mmcif")` for explicit structure format; the PDB default can fall back to mmCIF.
- Use `gget.g2p` for existing residue annotations and isoform/structure maps; specify accessions for exact isoform identity.
- `alphafold` and `gpt` are deprecated and no longer maintained upstream. Existing examples are legacy/illustrative, not tested prediction or generation workflows.

### Viral Data
- Use restrictive filters with `gget virus` before requesting broad viral datasets
- Keep `command_summary.txt` with downstream results for reproducibility and recovery after partial downloads
- Use `--baseline` and `--merge-results` to resume interrupted viral metadata/sequence downloads

### Error Handling
- Database structures change; when an adapter breaks, check upstream release notes and pin the newer fixed version explicitly
- Pin the reviewed version for reproducible environments: `uv pip install "gget==0.30.8"`
- Process max ~1000 Ensembl IDs at once with gget info
- For large-scale analyses, implement rate limiting for API queries
- Use virtual environments to avoid dependency conflicts
- Keep COSMIC and OpenAI credentials in named environment variables or interactive prompts; do not write real credentials into examples, notebooks, or logs

## Output Formats

### Command-line
- Default: JSON
- CSV: Add `-csv` flag
- FASTA: gget seq, gget mutate
- PDB/mmCIF: gget pdb; legacy gget alphafold writes predicted structures
- PNG: gget cbio plot
- FASTA/CSV/JSONL folder: gget virus

### Python
- Default: DataFrame or dictionary
- JSON: use `json=True` only on modules that support it (not g2p)
- Save to file: use only the module-specific `save`/`out` parameter; `ref(download=True)` and `muscle(save=True)` are invalid Python calls
- AnnData: gget cellxgene
- DataFrame/JSON: gget 8cube specificity, psi_block, expression

## Bundled scripts and verification

- `scripts/gene_analysis.py TP53`: exact-symbol lookup, annotation/sequence export, optional human association queries; mouse tissue expression is routed correctly.
- `scripts/enrichment_pipeline.py genes.txt --background tested_genes.txt`: saves full dated library names and adjusted p-values. Use repeated `--database` for species-specific libraries. Failed queries are not negative evidence.
- `scripts/batch_sequence_analysis.py proteins.fasta`: small exploratory BLAST batches and local alignment; use local tools for large batches. The legacy `--predict-structure` flag only displays a placeholder.

The 0.30.8 adapters were source-checked, and tests use current response fields. Public reads verified ARCHS4, Open Targets, RCSB, Bgee, G2P, 8cube, Ensembl references/search. Ensembl `info`/`seq` failed on the released HTTP REST endpoint in this review; do not interpret that as a missing gene. Authenticated COSMIC, deprecated wrappers, and large downloads were not executed. Extended examples are explicitly illustrative. See [database contracts](#resource-4ebe7a9fe3ac87e8) for transport and completeness limitations.

## Resources

This skill includes reference documentation for detailed module information:

### references/
- `module_reference.md` - Selected parameters and Python/CLI differences
- `database_info.md` - Service contracts, pagination, and verification boundaries
- `workflows.md` - Extended workflow examples and use cases

For additional help:
- Official documentation: https://scverse.org/gget/
- GitHub issues: https://github.com/scverse/gget/issues
- Citation: Luebbert, L. & Pachter, L. (2023). Efficient querying of genomic reference databases with gget. Bioinformatics. https://doi.org/10.1093/bioinformatics/btac836


## Runtime notes

### Environment and dependencies

Requires Python >=3.12, gget 0.30.8, and network access for remote queries. Use a separate Python 3.12/3.13 environment for optional Census dependencies. Local MUSCLE/DIAMOND need compatible binaries and OpenMP libraries; COSMIC downloads require an account.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "0.30.8"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/common_workflows.md`](#resource-01f36363138fca34)
- [`references/database_info.md`](#resource-4ebe7a9fe3ac87e8)
- [`references/module_catalog.md`](#resource-eacce0354021a90b)
- [`references/module_reference.md`](#resource-db35f7c9eb17a8c6)
- [`references/workflows.md`](#resource-87638ec0985efc91)
- [`scripts/batch_sequence_analysis.py`](#resource-96ae99594811fa44)
- [`scripts/enrichment_pipeline.py`](#resource-103da4dd7673e267)
- [`scripts/gene_analysis.py`](#resource-1e02c1427f7b54f7)

<a id="resource-01f36363138fca34"></a>

### `references/common_workflows.md`

<!-- embedded-resource: {"path":"references/common_workflows.md","encoding":"utf-8","bytes":2570,"sha256":"125d01874c0577e29b50ca9fb43bcf995ed0816662b11fb20941948cfbe58400"} -->
````markdown
# Common gget workflows

Use [workflows.md](workflows.md) for current 0.30.8 integration examples and their
verification boundaries. Use [database_info.md](database_info.md) for service,
authentication, pagination, and return-shape details.

| Task | Sequence of operations | Check before interpretation |
| --- | --- | --- |
| Gene characterization | `search` -> unique exact `gene_name` -> `info` / `seq` | Preserve Ensembl index; inspect service failures; distinguish genomic sequence from CDS. |
| Ortholog comparison | `bgee` -> select species/ortholog -> `seq` -> FASTA file -> `muscle(out=...)` | Reject ambiguous orthology and nested FASTA lists. MUSCLE returns None. |
| Structures and residue features | `g2p` with exact accession -> inspect isoform/PDB map -> `pdb(resource="mmcif")` | Match chain/residue coverage; predicted features are not experimental validation. |
| Expression | `archs4` or scoped `cellxgene` query | Human-only ARCHS4 correlations; species-specific tissue query; Census metadata counts cells. |
| Enrichment | selected genes + measured background -> `enrichr` with full library -> adjusted-p-value filter | Species/library compatibility, mapped IDs, selection universe, and returned `adj_p_val`. |
| Disease/drug exploration | human Ensembl ID -> `opentargets` resources | Dot-separated columns, local filtering after limit, partial pages, association versus causation. |
| Cancer data | chosen cBioPortal studies -> `cbio_plot`; licensed local COSMIC TSV -> `cosmic` | Study denominators, project/release/assembly, download completeness. |
| Reference preparation | `ref` with release -> CLI `-d` download -> checksums -> downstream index | `which` is comma-separated on CLI; Python has no download parameter. |

Bundled scripts (run from the skill root):

```bash
python scripts/gene_analysis.py TP53
python scripts/enrichment_pipeline.py selected.txt --background tested.txt --no-plot
python scripts/enrichment_pipeline.py fly_genes.txt --species fly --database SPECIES_SPECIFIC_LIBRARY --no-plot
python scripts/batch_sequence_analysis.py proteins.fasta --database swissprot
```

These network invocations are illustrative. Confirm that a species-specific
library exists before submitting it; its example name is not a freshness claim.
The script suite verifies local control flow with mocked responses. The gene
pipeline depends on the Ensembl REST adapter, which failed during the current
public probe. The batch script is for small exploratory queries and never runs
AlphaFold; large searches should use local alignment tooling.

````

<a id="resource-4ebe7a9fe3ac87e8"></a>

### `references/database_info.md`

<!-- embedded-resource: {"path":"references/database_info.md","encoding":"utf-8","bytes":13641,"sha256":"01ddea3b3b404dbaf3af96300d6f1ca506bc2a1fcee5604bb5bb679d5824e0b5"} -->
````markdown
# gget data sources and adapter contracts

Reviewed against [gget 0.30.8 source](https://github.com/scverse/gget/tree/v0.30.8/gget)
and the [current manual](https://scverse.org/gget/), 2026-09-30. Pin
`gget==0.30.8` in Python >=3.12. A package pin does not freeze remote databases.
Record query inputs, species, genome assembly, dataset release, retrieval date,
software versions, warnings, and raw outputs. Most public queries need no key;
COSMIC downloads and the deprecated GPT wrapper are exceptions.

## Reference, sequence, and structure services

| Module | Transport and result contract | Boundaries |
| --- | --- | --- |
| `ref` | Reads Ensembl directory listings under `ftp.ensembl.org/pub/` and `ftp.ensemblgenomes.org/pub/`; returns release/file metadata or links. CLI `-d` downloads with curl. | Python has no `download` or `out_dir` parameter. Choose an explicit release; `info`/`seq` do not inherit that release. Non-vertebrate support excludes bacteria. |
| `search` | Public MySQL (`mysql-eg-publicsql.ebi.ac.uk`, candidate ports 3306/5306/4157/3337/5316), with release discovery via Ensembl listings. Returns `ensembl_id`, `gene_name`, descriptions, `biotype`, `synonym`, `url`. | Matches names/descriptions/synonyms by substring. `limit=1` is not exact symbol resolution; require a unique exact symbol. `limit` is a local result cap, not a cursor. |
| `info` | Ensembl `POST /lookup/id` (`ids`, `expand`), plus UniProtKB search, NCBI Gene **HTML parsing**, and optional PDBe `GET /pdbe/aggregated-api/mappings/ensembl_to_pdb/{id}`. | Returns a DataFrame indexed by query ID, with `primary_gene_name`/`ensembl_gene_name`, not `gene_name`. `pdb_id` may be a list. Preserve the index. Maximum Ensembl batch is 1000 IDs; versioned IDs are resolved against current data. |
| `seq` | Ensembl `/sequence/id` for nucleotide sequence; `info` and UniProtKB for protein sequence. Python returns a list of alternating FASTA header/sequence lines or `None`. | Gene nucleotide sequence is genomic, not transcript CDS. Never apply HGVS `c.` positions to that sequence without obtaining the exact versioned transcript CDS. Protein isoforms are distinct records. |
| `pdb` | Structure text from `files.rcsb.org/download/{id}.pdb` or `.cif`; metadata from `data.rcsb.org/rest/v1/core/{resource}/{id}` with an assembly/entity/chain identifier where required. | Prefer explicit `resource="mmcif"`; default PDB retrieval can fall back to mmCIF. Save with the corresponding extension. No pagination for one object. |
| `g2p` | Public `GET https://g2p.broadinstitute.org/api/gene/{gene}/protein/{accession}/protein-features`, `/gene-transcript-protein-isoform-structure-map`, or `/{alternative_isoform}/alignment`; TSV parsed to DataFrame. | No pagination. Missing one identifier triggers a UniProt lookup; gene-only resolution picks the first reviewed human match. Supply the exact pair for reproducibility. `residues` filters locally after download. Invalid arguments can raise `ValueError`; network/unknown-pair failures return `None`. |
| `blast` | NCBI `https://blast.ncbi.nlm.nih.gov/Blast.cgi`, submitting `CMD=Put`, then polling the RID with `CMD=Get`; gget parses the returned hit table. | Search job, not a synchronous database lookup. `limit` controls hit count, not database completeness. Respect [NCBI remote BLAST usage guidance](https://blast.ncbi.nlm.nih.gov/doc/blast-help/developerinfo.html); use local BLAST/DIAMOND for large batches. |
| `blat` | UCSC `https://genome.ucsc.edu/cgi-bin/hgBlat` with sequence, type, assembly, and JSON output. Returns alignment rows. | Exact assembly matters; UCSC may throttle or return HTML errors. Coordinates/strand must be checked before mapping variants. No gget pagination. |
| `muscle`, `diamond` | Local bundled/platform binaries; DIAMOND builds a database from supplied reference sequences. | MUSCLE writes `out` or prints alignment and returns `None`; no `save` argument. OpenMP runtime libraries may be required. DIAMOND `diamond_db` names the database to create/save; it does not replace the required `reference`. |
| `elm` | `gget setup elm` downloads instances/classes/interaction-domain files from `elm.eu.org`; local regex and DIAMOND searches, with UniProt lookup when requested. | Returns `(ortholog_df, regex_df)`; short motif matches alone do not demonstrate function. Setup is a network download, not authentication. |

The released `info`/`seq` adapter still uses **HTTP** for Ensembl REST. Public
execution returned HTTP 500 here on 2026-09-30; the equivalent direct HTTPS POST
also returned 500, so HTTP alone is not established as the cause. Treat this as
a transport/service failure, not missing biological evidence. Check upstream
availability and the [Ensembl REST API](https://rest.ensembl.org/) before retrying.
No SDK transport patch is silently applied by this skill. UniProt search helpers
prefer reviewed entries and retry without that restriction if none match; they
do not follow search pagination links. `seq(isoforms=True)` therefore should not
be treated as an exhaustive, release-frozen protein archive.

## Expression, association, and enrichment services

| Module | Transport and output | Completeness and interpretation |
| --- | --- | --- |
| `archs4` correlation | `POST https://maayanlab.cloud/matrixapi/coltop`, JSON `id` and `count`; `rowids`/`values` become `gene_symbol`/`pearson_correlation`. | Human coexpression only; the `species` argument does not select mouse correlations. `gene_count` defaults to 100. No pagination. Correlation is not causation. |
| `archs4` tissue | `POST https://maayanlab.cloud/archs4/search/loadExpressionTissue.php?search={symbol}&species={human|mouse}&type=tissue`; CSV becomes `id`, `min`, `q1`, `median`, `q3`, `max`. | Tissue labels are hierarchical IDs, not a `tissue` column. Bulk ARCHS4 values and Census counts are different measurements; do not compare their magnitudes as a shared scale. |
| `cellxgene` | `cellxgene_census.open_soma` + `get_anndata`; `meta_only=True` reads the observation table instead. | Metadata rows are **cells**, not datasets. The gene filter is ignored in metadata-only mode. `is_primary_data=True` by default; use observation filters and a dated Census release. A small gene set can still select millions of cells. Raw-count QC/library normalization needs the full measured feature universe. |
| `enrichr` human/mouse | Uploads a gene list via multipart `POST https://maayanlab.cloud/speedrichr/api/addList` (`list`, `description`); receives `userListId`. `GET /enrich` uses `userListId`, `backgroundType`. Custom background: multipart `POST /addbackground` -> `backgroundid`; `POST /backgroundenrich` with both IDs and library. | Each call submits the supplied genes to the public service. Response is a library-keyed array, normalized to `rank`, `path_name`, `p_val`, `z_score`, `combined_score`, `overlapping_genes`, `adj_p_val`, `database`. No pagination or automatic significance threshold. |
| `enrichr` other species | `/{Fly|Yeast|Worm|Fish}Enrichr/addList` and `/enrich` at maayanlab.cloud. | Full species-specific library names required; shortcuts and custom backgrounds are unsupported. Mouse uses the human service; confirm library organism/identifier compatibility. `ensembl=True` and `ensembl_bkg=True` are needed for identifier conversion. |
| `bgee` | `GET https://bgee.org/api/`, JSON `page=gene, action=general_info` resolves species, `action=homologs` gives orthologs; `page=data, action=expr_calls` returns expression calls. | Orthology accepts one gene; multiple expression IDs must belong to one species. The adapter does not expose pagination. Expression calls describe presence/confidence, not a differential-expression experiment. |
| `opentargets` | Public `POST https://api.platform.opentargets.org/api/v4/graphql`, JSON `query`/`variables`. Diseases use `associatedDiseases`; drugs use `drugAndClinicalCandidates`; expression uses `baselineExpression`. | All filters are applied **locally after `limit`**. Expression fetches page 0 only, up to 3000 rows. Diseases/drugs/interactions omit explicit pages and therefore use server defaults. No automatic traversal; no claim of exhaustiveness even with `limit=None`. |
| `cbio_search` | `bravado` client discovers `https://www.cbioportal.org/api/v2/api-docs`, reads `/studies`, then filters keywords locally. | Optional dependency: `gget setup cbio`. Missing dependencies can log an error and return `[]`; this is not proof of no studies. |
| `cbio_plot` | Downloads public cBioPortal datahub text files and resolves Git LFS objects; caches files locally. Returns a boolean and writes figures. | Does not consume BLAST or AlphaFold output. Pin study IDs/data snapshots and record denominator/missing samples before interpreting heatmaps. |

Open Targets disease output uses `score`, `disease.id`, `disease.name`; drug
output uses `drug.name`, `drug.drugType`, `drug.maximumClinicalStage` (strings such
as `APPROVAL`/`PHASE2`, not numeric phases). `score` is an overall association
score, not a causal probability. Associated traits include phenotypes and
measurements. Expression columns are `median/min/q1/q3/max/unit`,
`tissueBiosample.*`, `celltypeBiosample.*`, `datasourceId`, `datatypeId`.
Interactions use `intA`, `targetB.id`, `targetB.approvedSymbol`, `score`.
The released CLI flag is singular `--filter` and has no OR flag, despite stale upstream manual wording.
Fields that are entirely null are dropped; singleton lists can collapse to a
scalar/dictionary. Inspect columns and types before joining or filtering.

Sources: [Open Targets manual](https://scverse.org/gget/en/opentargets.html),
[released query/normalization code](https://github.com/scverse/gget/blob/v0.30.8/gget/gget_opentargets.py),
[Enrichr adapter](https://github.com/scverse/gget/blob/v0.30.8/gget/gget_enrichr.py),
[Census manual](https://scverse.org/gget/en/cellxgene.html).

## Downloaded datasets and legacy modules

- **COSMIC:** local TSV search after a separately licensed download. The adapter
  authenticates the scripted download URL under
  `https://cancer.sanger.ac.uk/api/mono/products/v1/downloads/scripted` with COSMIC
  account credentials; `path` identifies project/release/GRCh version and
  `bucket=downloads`. The JSON response supplies a signed download URL. Do not
  log credentials or signed URLs. Use the interactive prompt or explicitly read
  `COSMIC_EMAIL`/`COSMIC_PASSWORD` in Python; these names are conventions, not
  automatic SDK environment-variable discovery. `cancer_example` is a public
  taster exception. Record project, release, assembly, file checksum, and license.
- **virus:** NCBI Datasets v2 `/virus/{taxon|accession}/{value}/dataset_report`
  returns `reports` and `next_page_token`; gget iterates using `page_token` and
  streams metadata. E-utilities `esearch.fcgi`, `epost.fcgi`, `efetch.fcgi` and the
  NCBI datasets CLI provide discovery/history/sequence and cached-download paths.
  An optional `api_key` increases applicable NCBI limits; it is not required for
  public data. Some filters run locally after downloads. Restrict taxa/dates and
  inspect command summaries, failed downloads, counts, and baseline/merge results.
  Python uses `baseline_metadata`, `merge_results=True`; CLI uses `--baseline`
  and `--merge-results`/`--no-merge`.
- **8cube:** GET `/specificity`, `/psi_block`, `/gene_expression` at
  `https://eightcubedb.onrender.com/`; CSV response, no exposed pagination or key.
  Repeat the `gene_list` query parameter for each gene; block/expression additionally use
  `analysis_level` and `analysis_type`. Python functions are `specificity`,
  `psi_block`, `gene_expression` and require a list/tuple, not a bare gene string.
- **mutate:** local sequence transformation. `c.` coordinates assume the supplied
  sequence is the matching CDS; validate reference bases, transcript versions,
  strand, and output length. It does not establish clinical/functional impact.
- **alphafold:** deprecated, unmaintained wrapper since 0.30.7. Setup downloads
  model/dependency assets; prediction uses local compute and reference sequence
  resources. `jackhmmer_savedir` selects temporary storage. No prediction was
  validated in this refresh; increased recycles do not guarantee accuracy.
- **gpt:** deprecated, unmaintained wrapper using legacy
  `openai.ChatCompletion.create` and dictionary response access. It is not
  compatible with the modern OpenAI Python interface. Its model default is a
  legacy string, not a current recommendation. No paid/authenticated calls were
  made, and this skill does not recommend reinstalling an obsolete SDK.

## Verification boundary

Public reads in this review succeeded for ARCHS4 tissue/correlation, Open Targets
all seven resources, RCSB mmCIF, Bgee orthology/expression, all three G2P resources,
all three 8cube routes, cBioPortal search after installing bravado, UniProt single
entry, NCBI viral accession metadata, and Ensembl release-110 links/search. Script tests mock service
responses with released field names; they do not verify live availability.
Ensembl REST failed as described above. A local MUSCLE smoke failed with
`Bad CPU type in executable` on this arm64 macOS host: obtain a compatible local
aligner rather than assuming the bundled binary works. Optional Census, DIAMOND,
large viral/ELM/cBioPortal downloads, COSMIC authentication, and legacy prediction
or generation are not covered by those public successes. A service error or
partial response must stay distinguishable from a biological negative result.

Cite [gget](https://doi.org/10.1093/bioinformatics/btac836) and the databases used.

````

<a id="resource-eacce0354021a90b"></a>

### `references/module_catalog.md`

<!-- embedded-resource: {"path":"references/module_catalog.md","encoding":"utf-8","bytes":26673,"sha256":"853ea6b9252d952908913e23d9b76b0b3af19eedde5b7617f72aa993b7cc2833"} -->
````markdown
# gget Module Catalog

Every module by category, with selected parameters and CLI/Python examples for gget 0.30.8. Examples are illustrative unless identified as executed in [workflows.md](workflows.md); optional setup, input files, and network access are required. See [database contracts](database_info.md) for authentication, return fields, and pagination limits.
This is the usage-oriented cut; see `module_reference.md` for the fuller per-parameter
reference and `database_info.md` for the underlying data sources.

## Module Categories

### 1. Reference & Gene Information

#### gget ref - Reference Genome Downloads

Retrieve download links and metadata for Ensembl reference genomes.

**Parameters**:
- `species`: Genus_species format (e.g., 'homo_sapiens', 'mus_musculus'). Shortcuts: 'human', 'mouse'
- `-w/--which`: Specify return types as comma-separated CLI values or Python list (gtf, cdna, dna, cds, cdrna, pep). Default: all
- `-r/--release`: Ensembl release number (default: latest)
- `-od/--out_dir`: Directory for downloaded files
- `-l/--list_species`: List available vertebrate species
- `-liv/--list_iv_species`: List available invertebrate species
- `-ftp`: Return only FTP links
- `-d/--download`: CLI-only download (requires curl; Python returns links)

**Examples**:
```bash
# List available species
gget ref --list_species

# Get all reference files for human
gget ref homo_sapiens

# Download GTF and cDNA files for mouse
gget ref -w gtf,cdna -d mouse
```

```python
# Python
gget.ref("homo_sapiens")
gget.ref("mus_musculus", which=["gtf", "cdna"])  # metadata/links; CLI -d downloads
```

#### gget search - Gene Search

Locate genes by name, description, and Ensembl synonyms across species.

**Parameters**:
- `searchwords`: One or more search terms (case-insensitive)
- `-s/--species`: Target species (e.g., 'homo_sapiens', 'mouse')
- `-r/--release`: Ensembl release number
- `-t/--id_type`: Return 'gene' (default) or 'transcript'
- `-ao/--andor`: 'or' (default) finds ANY searchword; 'and' requires ALL
- `-l/--limit`: Maximum results to return
- `wrap_text`: Python-only display helper for wide DataFrames

**Returns**: ensembl_id, gene_name, ensembl_description, ext_ref_description, biotype, synonym, url

**Examples**:
```bash
# Search for GABA-related genes in human
gget search -s human gaba gamma-aminobutyric

# Find specific gene, require all terms
gget search -s mouse -ao and pax7 transcription
```

```python
# Python
gget.search(["gaba", "gamma-aminobutyric"], species="homo_sapiens")
```

#### gget info - Gene/Transcript Information

Retrieve comprehensive gene and transcript metadata from Ensembl, UniProt, and NCBI.

**Parameters**:
- `ens_ids`: One or more Ensembl IDs (also supports WormBase, Flybase IDs). Limit: ~1000 IDs
- `-n/--ncbi`: Disable NCBI data retrieval
- `-u/--uniprot`: Disable UniProt data retrieval
- `-pdb`: Include PDB identifiers (increases runtime)

**Returns**: UniProt ID, NCBI gene ID, primary gene name, synonyms, protein names, descriptions, biotype, canonical transcript

**Examples**:
```bash
# Get info for multiple genes
gget info ENSG00000034713 ENSG00000104853 ENSG00000170296

# Include PDB IDs
gget info ENSG00000034713 -pdb
```

```python
# Python
gget.info(["ENSG00000034713", "ENSG00000104853"], pdb=True)
```

#### gget seq - Sequence Retrieval

Fetch nucleotide or amino acid sequences for genes and transcripts.

**Parameters**:
- `ens_ids`: One or more Ensembl identifiers
- `-t/--translate`: Fetch amino acid sequences instead of nucleotide
- `-iso/--isoforms`: Return all transcript variants (gene IDs only)

**Returns**: Python list of FASTA lines (header, sequence, ...), or None on failure; CLI prints FASTA

**Examples**:
```bash
# Get nucleotide sequences
gget seq ENSG00000034713 ENSG00000104853

# Get all protein isoforms
gget seq -t -iso ENSG00000034713
```

```python
# Python
gget.seq(["ENSG00000034713"], translate=True, isoforms=True)
```

### 2. Sequence Analysis & Alignment

#### gget blast - BLAST Searches

BLAST nucleotide or amino acid sequences against standard databases.

**Parameters**:
- `sequence`: Sequence string or path to FASTA/.txt file
- `-p/--program`: blastn, blastp, blastx, tblastn, tblastx (auto-detected)
- `-db/--database`:
  - Nucleotide: nt, refseq_rna, pdbnt
  - Protein: nr, swissprot, pdbaa, refseq_protein
- `-l/--limit`: Max hits (default: 50)
- `-e/--expect`: E-value cutoff (default: 10.0)
- `-lcf/--low_comp_filt`: Enable low complexity filtering
- `-mbo/--megablast_off`: Disable MegaBLAST (blastn only)

**Examples**:
```bash
# BLAST protein sequence
gget blast MKWMFKEDHSLEHRCVESAKIRAKYPDRVPVIVEKVSGSQIVDIDKRKYLVPSDITVAQFMWIIRKRIQLPSEKAIFLFVDKTVPQSR

# BLAST from file with specific database
gget blast sequence.fasta -db swissprot -l 10
```

```python
# Python
gget.blast("MKWMFK...", database="swissprot", limit=10)
```

#### gget blat - BLAT Searches

Locate genomic positions of sequences using UCSC BLAT.

**Parameters**:
- `sequence`: Sequence string or path to FASTA/.txt file
- `-st/--seqtype`: 'DNA', 'protein', 'translated%20RNA', 'translated%20DNA' (auto-detected)
- `-a/--assembly`: Target assembly (default: 'human'/hg38; options: 'mouse'/mm39, 'zebrafinch'/taeGut2, etc.)

**Returns**: genome, query size, alignment positions, matches, mismatches, alignment percentage

**Examples**:
```bash
# Find genomic location in human
gget blat ATCGATCGATCGATCG

# Search in different assembly
gget blat -a mm39 ATCGATCGATCGATCG
```

```python
# Python
gget.blat("ATCGATCGATCGATCG", assembly="mouse")
```

#### gget muscle - Multiple Sequence Alignment

Align multiple nucleotide or amino acid sequences using Muscle5.

**Parameters**:
- `fasta`: Sequences or path to FASTA/.txt file
- `-s5/--super5`: Use Super5 algorithm for faster processing (large datasets)

**Returns**: Aligned sequences in ClustalW format or aligned FASTA (.afa)

**Examples**:
```bash
# Align sequences from file
gget muscle sequences.fasta -o aligned.afa

# Use Super5 for large dataset
gget muscle large_dataset.fasta -s5
```

```python
# Python
gget.muscle("sequences.fasta", out="aligned.afa")
```

#### gget diamond - Local Sequence Alignment

Perform fast local protein alignment or translated nucleotide-to-protein alignment using DIAMOND.

**Parameters**:
- Query: Sequences (string/list) or FASTA file path
- `-ref/--reference`: Reference sequences (string/list) or FASTA file path (required)
- `-s/--sensitivity`: fast, mid-sensitive, sensitive, more-sensitive, very-sensitive (default), ultra-sensitive
- `-t/--threads`: CPU threads (default: 1)
- `-db/--diamond_db`: Database output path (reference still required)
- `-x/--translated`: Enable nucleotide query to amino acid reference alignment

**Returns**: Identity percentage, sequence lengths, match positions, gap openings, E-values, bit scores

**Examples**:
```bash
# Align against reference
gget diamond GGETISAWESQME -ref reference.fasta -t 4

# Translate nucleotide query against amino acid reference
gget diamond query_nt.fasta -ref proteins.fasta --translated
```

```python
# Python
gget.diamond("GGETISAWESQME", reference="reference.fasta", threads=4)
gget.diamond("ATGGGC...", reference="proteins.fasta", translated=True)
```

### 3. Structural & Protein Analysis

#### gget pdb - Protein Structures

Query RCSB Protein Data Bank for structure and metadata.

**Parameters**:
- `pdb_id`: PDB identifier (e.g., '7S7U')
- `-r/--resource`: Data type (pdb, mmcif, entry, pubmed, assembly, entity types)
- `-i/--identifier`: Assembly, entity, or chain ID

**Returns**: PDB/mmCIF text (structures) or dictionary (metadata); `resource="pdb"` falls back to mmCIF if PDB is unavailable

**Examples**:
```bash
# Download PDB structure
gget pdb 7S7U -o 7S7U.pdb

# Get metadata
gget pdb 7S7U -r entry
```

```python
# Python
gget.pdb("7S7U", save=True)
```

#### gget g2p - Residue Annotations and Isoform Maps

Public G2P lookups, added in 0.30.7 and updated in 0.30.8. At least one of `gene`
or `uniprot_id` is required. Gene-only lookup chooses a reviewed human UniProt
match; specify the pair when identity matters. `resource` is `features`, `map`,
or `alignment`. Alignment requires explicit canonical `uniprot_id` and alternative
`isoform`. `residues` filters positions locally for features/alignment, not map.
Python returns DataFrame or None on request failure; invalid inputs can raise.
There is no Python `json` argument. `out` writes CSV and overrides `save`.

```bash
gget g2p TP53 -u P04637 -r map --csv
```

```python
mapping = gget.g2p("TP53", uniprot_id="P04637", resource="map")
features = gget.g2p("TP53", uniprot_id="P04637", residues=[175, 248, 273])
```

Results include `gene_name`/`uniprot_id`; maps add `PDB Ids List`. The public API
does not expose the portal's ClinVar/gnomAD/HGMD variant overlays. Per-residue
scores and predictions require their own calibration; they do not establish
pathogenicity. [Official manual](https://scverse.org/gget/en/g2p.html).

#### gget alphafold - Protein Structure Prediction

Legacy AlphaFold2 wrapper, deprecated and no longer actively maintained since 0.30.7. Retained for existing environments; prefer a maintained predictor for new work.

**Setup Required**:
```bash
# Legacy setup; installs third-party dependencies and downloads model parameters
gget setup alphafold
```

**Parameters**:
- `sequence`: Amino acid sequence (string), multiple sequences (list), or FASTA file. Multiple sequences trigger multimer modeling
- `-mr/--multimer_recycles`: Recycling iterations (default: 3; higher values increase compute without guaranteeing accuracy)
- `-mfm/--multimer_for_monomer`: Apply multimer model to single proteins
- `-r/--relax`: AMBER relaxation for top-ranked model
- `-jhd/--jackhmmer_savedir`: Directory for temporary jackhmmer files
- `plot`: Python-only; generate interactive 3D visualization (default: True)
- `show_sidechains`: Python-only; include side chains (default: True)

**Returns**: PDB structure file, JSON alignment error data, optional 3D visualization

**Examples**:
```bash
# Predict single protein structure
gget alphafold MKWMFKEDHSLEHRCVESAKIRAKYPDRVPVIVEKVSGSQIVDIDKRKYLVPSDITVAQFMWIIRKRIQLPSEKAIFLFVDKTVPQSR

# Legacy multimer example; increased recycles are not an accuracy guarantee
gget alphafold sequence1.fasta -mr 20 -r
```

```python
# Python with visualization
gget.alphafold("MKWMFK...", plot=True, show_sidechains=True)

# Multimer prediction
gget.alphafold(["sequence1", "sequence2"], multimer_recycles=20)
```

#### gget elm - Eukaryotic Linear Motifs

Predict Eukaryotic Linear Motifs in protein sequences.

**Setup Required**:
```bash
gget setup elm
```

**Parameters**:
- `sequence`: Amino acid sequence or UniProt Acc
- `-u/--uniprot`: Indicates sequence is UniProt Acc
- `-e/--expand`: Include protein names, organisms, references
- `-s/--sensitivity`: DIAMOND alignment sensitivity (default: "very-sensitive")
- `-t/--threads`: Number of threads (default: 1)

**Returns**: Two outputs:
1. **ortholog_df**: Linear motifs from orthologous proteins
2. **regex_df**: Motifs directly matched in input sequence

**Examples**:
```bash
# Predict motifs from sequence
gget elm LIAQSIGQASFV -o results

# Use UniProt accession with expanded info
gget elm --uniprot Q02410 -e
```

```python
# Python
ortholog_df, regex_df = gget.elm("LIAQSIGQASFV")
```

### 4. Expression & Disease Data

#### gget archs4 - Gene Correlation & Tissue Expression

Query ARCHS4 database for correlated genes or tissue expression data.

**Parameters**:
- `gene`: Gene symbol or Ensembl ID (with `--ensembl` flag)
- `-w/--which`: 'correlation' (default, returns 100 most correlated genes) or 'tissue' (expression atlas)
- `-s/--species`: 'human' (default) or 'mouse' (tissue data only)
- `-e/--ensembl`: Input is Ensembl ID

**Returns**:
- **Correlation mode**: `gene_symbol`, `pearson_correlation` (human only; Python `gene_count` controls count)
- **Tissue mode**: `id`, `min`, `q1`, `median`, `q3`, `max`

**Examples**:
```bash
# Get correlated genes
gget archs4 ACE2

# Get tissue expression
gget archs4 -w tissue ACE2
```

```python
# Python
gget.archs4("ACE2", which="tissue")
```

#### gget cellxgene - Single-Cell RNA-seq Data

Query CZ CELLxGENE Discover Census for single-cell data.

**Setup Required**:
```bash
gget setup cellxgene
```

**Parameters**:
- `--gene` (-g): Gene names or Ensembl IDs (case-sensitive! 'PAX7' for human, 'Pax7' for mouse)
- `--tissue`: Tissue type(s)
- `--cell_type`: Specific cell type(s)
- `--species` (-s): 'homo_sapiens' (default), 'mus_musculus', 'macaca_mulatta', 'callithrix_jacchus', or 'pan_troglodytes' (primates require Census 2025-11-08 or newer)
- `--census_version` (-cv): Version ("stable", "latest", or dated)
- `--ensembl` (-e): Use Ensembl IDs
- `--meta_only` (-mo): Return metadata only
- Additional filters: disease, development_stage, sex, assay, dataset_id, donor_id, self_reported_ethnicity, suspension_type

**Returns**: AnnData with raw counts; metadata-only DataFrame rows are cells, and the gene filter is ignored in that mode. Pin a dated release and scope observations.

**Examples**:
```bash
# Get single-cell data for specific genes and cell types
gget cellxgene --gene ACE2 ABCA1 --tissue lung --cell_type "mucus secreting cell" -o lung_data.h5ad

# Metadata only
gget cellxgene --gene PAX7 --tissue muscle --meta_only -o metadata.csv
```

```python
# Python
adata = gget.cellxgene(gene=["ACE2", "ABCA1"], tissue="lung", cell_type="mucus secreting cell")
```

#### gget enrichr - Enrichment Analysis

Perform ontology enrichment analysis on gene lists using Enrichr.

**Parameters**:
- `genes`: Gene symbols, or Ensembl IDs with `ensembl=True` / CLI `--ensembl`
- `-db/--database`: Reference database (supports shortcuts: 'pathway', 'transcription', 'ontology', 'diseases_drugs', 'celltypes')
- `-s/--species`: human (default), mouse, fly, yeast, worm, fish
- `-bkg_l/--background_list`: Background genes for comparison
- `-ko/--kegg_out`: Save KEGG pathway images with highlighted genes
- `plot`: Python-only; generate graphical results

**Database Shortcuts**:
- 'pathway' → KEGG_2021_Human
- 'transcription' → ChEA_2016
- 'ontology' → GO_Biological_Process_2021
- 'diseases_drugs' → GWAS_Catalog_2019
- 'celltypes' → PanglaoDB_Augmented_2021
- 'kinase_interactions' → KEA_2015

Shortcuts apply to human/mouse only. Other species need their full library names; custom backgrounds are human/mouse only. Ensembl background IDs also require `ensembl_bkg=True`.

**Examples**:
```bash
# Enrichment analysis for ontology
gget enrichr -db ontology ACE2 AGT AGTR1

# Save KEGG pathways
gget enrichr -db pathway ACE2 AGT AGTR1 -ko ./kegg_images/
```

```python
# Python with plot
gget.enrichr(["ACE2", "AGT", "AGTR1"], database="ontology", plot=True)
```

#### gget bgee - Orthology & Expression

Retrieve orthology and gene expression data from Bgee database.

**Parameters**:
- `ens_id`: Ensembl gene ID or NCBI gene ID (for non-Ensembl species). Multiple IDs supported when `type=expression`
- `-t/--type`: 'orthologs' (default) or 'expression'

**Returns**:
- **Orthologs mode**: Matching genes across species with IDs, names, taxonomic info
- **Expression mode**: Anatomical entities, confidence scores, expression status

**Examples**:
```bash
# Get orthologs
gget bgee ENSG00000169194

# Get expression data
gget bgee ENSG00000169194 -t expression

# Multiple genes
gget bgee ENSBTAG00000047356 ENSBTAG00000018317 -t expression
```

```python
# Python
gget.bgee("ENSG00000169194", type="orthologs")
```

#### gget opentargets - Disease & Drug Associations

Retrieve disease and drug associations from OpenTargets.

**Parameters**:
- Ensembl gene ID (required)
- `-r/--resource`: diseases (default), drugs, tractability, pharmacogenetics, expression, depmap, interactions
- `-l/--limit`: Cap results count
- `--filter`: Exact-match filters using returned OpenTargets column names; repeat on the CLI or pass a Python dict
- Filters use AND logic; there is no `--or` option in the released 0.30.8 CLI

**Current notes**:
- gget 0.30.8 returns dot-separated columns, including `disease.name`, `score`, `drug.name`, and `drug.maximumClinicalStage`.
- Expression is `baselineExpression`: `median/min/q1/q3/max/unit` and `tissueBiosample.*`/`celltypeBiosample.*`.
- Filters apply locally after limit. Expression fetches one page (max 3000); diseases/drugs/interactions use server default pages. `limit=None` does not make a complete export.
- The older `--filter_mode` argument was removed upstream.

**Examples**:
```bash
# Get associated diseases
gget opentargets ENSG00000169194 -r diseases -l 5

# Get associated drugs
gget opentargets ENSG00000169194 -r drugs -l 10

# Filter interactions by returned column names
gget opentargets ENSG00000169194 -r interactions --filter intA=P35225 --filter targetB.id=ENSG00000077238
```

```python
# Python
gget.opentargets("ENSG00000169194", resource="diseases", limit=5)
gget.opentargets(
    "ENSG00000169194",
    resource="interactions",
    filters={"intA": "P35225", "targetB.id": "ENSG00000077238"},
)
```

#### gget cbio - cBioPortal Cancer Genomics

Plot cancer genomics heatmaps using cBioPortal data.

**Setup:** `gget setup cbio` installs optional dependencies.

**Two subcommands**:

**search** - Find study IDs:
```bash
gget cbio search breast lung
```

**plot** - Generate heatmaps:

**Parameters**:
- `-s/--study_ids`: Space-separated cBioPortal study IDs (required)
- `-g/--genes`: Space-separated gene names or Ensembl IDs (required)
- `-st/--stratification`: Column to organize data (tissue, cancer_type, cancer_type_detailed, study_id, sample)
- `-vt/--variation_type`: Data type (mutation_occurrences, cna_nonbinary, sv_occurrences, cna_occurrences, Consequence)
- `-f/--filter`: Filter by column value (e.g., 'study_id:msk_impact_2017')
- `-dd/--data_dir`: Cache directory (default: ./gget_cbio_cache)
- `-fd/--figure_dir`: Output directory (default: ./gget_cbio_figures)
- `-dpi`: Resolution (default: 100)
- `-sh/--show`: Display plot in window
- `-nc/--no_confirm`: Skip download confirmations

**Examples**:
```bash
# Search for studies
gget cbio search esophag ovary

# Create heatmap
gget cbio plot -s msk_impact_2017 -g AKT1 ALK BRAF -st tissue -vt mutation_occurrences
```

```python
# Python
gget.cbio_search(["esophag", "ovary"])
gget.cbio_plot(["msk_impact_2017"], ["AKT1", "ALK"], stratification="tissue")
```

#### gget cosmic - COSMIC Database

Search COSMIC (Catalogue Of Somatic Mutations In Cancer) database.

**Important**: License fees apply for commercial use. Requires COSMIC account credentials.
Avoid passing COSMIC credentials directly as CLI arguments on shared systems because command-line arguments can be exposed in shell history, process listings, and logs. Prefer the interactive prompt (`gget cosmic --download_cosmic ...`) or named environment variables read inside Python.

**Parameters**:
- `searchterm`: Gene name, Ensembl ID, mutation notation, or sample ID
- `-ctp/--cosmic_tsv_path`: Path to downloaded COSMIC TSV file (required for querying)
- `-l/--limit`: Maximum results (default: 100)

**Database download flags**:
- `-d/--download_cosmic`: Activate download mode
- `-gm/--gget_mutate`: Create version for gget mutate
- `-cp/--cosmic_project`: Database type (cancer, cancer_example, census, cell_line, resistance, genome_screen, targeted_screen)
- `-cv/--cosmic_version`: COSMIC version
- `-gv/--grch_version`: Human reference genome (37 or 38)
- `--email`, `--password`: COSMIC credentials for non-interactive downloads; prefer prompt or Python env vars

**Examples**:
```bash
# First download database; gget prompts for COSMIC email/password
gget cosmic --download_cosmic --cosmic_project cancer

# Then query
gget cosmic EGFR --cosmic_tsv_path "CancerMutationCensus_AllData_Tsv_v101_GRCh37/CancerMutationCensus_AllData_v101_GRCh37.tsv" -l 10
```

```python
# Python
import os

gget.cosmic(
    searchterm=None,
    download_cosmic=True,
    cosmic_project="cancer",
    email=os.environ["COSMIC_EMAIL"],
    password=os.environ["COSMIC_PASSWORD"],
)
gget.cosmic("EGFR", cosmic_tsv_path="cosmic_data.tsv", limit=10)
```

### 5. Viral & Mouse Specificity Data

#### gget virus - Viral Sequence Downloads

Download viral nucleotide sequences plus linked metadata from INSDC sources via NCBI Virus, with optional GenBank metadata enrichment. Results are saved to an output folder as FASTA, CSV, JSONL, and a command summary file.

**Parameters**:
- `virus`: Virus taxon name, taxon ID, accession, space-separated accessions, or path to a text file of accessions
- `-a/--is_accession`: Treat `virus` as accession input
- `--is_sars_cov2`, `--is_alphainfluenza`: Use optimized cached NCBI datasets paths for SARS-CoV-2 or Influenza A
- `--host`: Host organism name or NCBI taxonomy ID
- `--nuc_completeness`: complete or partial
- `--min_seq_length`, `--max_seq_length`: Sequence length filters
- `-g/--genbank_metadata`: Fetch detailed GenBank metadata; auto-enabled by some annotation filters
- `--segment`, `--vaccine_strain`, `--annotated`, `--lab_passaged`, `--source_database`: Common viral metadata filters
- `--download_all_accessions`: Apply filters across all viral accessions
- `--baseline`, `--merge-results`: Resume or merge with prior metadata from partial/previous runs

**Important**: Do not use `--download_all_accessions` without restrictive filters; it can attempt to download the entire Viruses taxonomy and consume substantial time, bandwidth, and disk.

**Examples**:
```bash
# Complete Zika genomes from human hosts
gget virus "Zika virus" --nuc_completeness complete --host human --out zika_data

# SARS-CoV-2 reference genome by accession
gget virus NC_045512.2 --is_accession --is_sars_cov2
```

```python
# Python
gget.virus(
    "SARS-CoV-2",
    host="human",
    nuc_completeness="complete",
    min_seq_length=29000,
    genbank_metadata=True,
    is_sars_cov2=True,
    outfolder="covid_data",
)
```

#### gget 8cube - Mouse Specificity & Expression

Query 8cubeDB for snRNA-seq gene specificity metrics and normalized expression values across mouse strains, tissues, sexes, and individuals.

**Subcommands**:
- `gget 8cube specificity <genes...>`: Return gene-level psi/zeta specificity statistics
- `gget 8cube psi_block <genes...> --analysis_level <level> --analysis_type <type>`: Return block-level specificity
- `gget 8cube expression <genes...> --analysis_level <level> --analysis_type <type>`: Return mean/variance normalized expression

**Examples**:
```bash
gget 8cube specificity Acsm2 ENSMUSG00000046623.9
gget 8cube psi_block Acsm2 --analysis_level Kidney --analysis_type "Sex:Celltype"
gget 8cube expression Gjb4 --analysis_level Across_tissues --analysis_type Strain
```

```python
# Python
from gget import specificity, psi_block, gene_expression

specificity(["Acsm2", "ENSMUSG00000046623.9"])
psi_block(["Acsm2"], analysis_level="Kidney", analysis_type="Sex:Celltype")
gene_expression(["Gjb4"], analysis_level="Across_tissues", analysis_type="Strain")
```

### 6. Additional Tools

#### gget mutate - Generate Mutated Sequences

Generate mutated nucleotide sequences from mutation annotations.

**Scope**: Applies mutation annotations to supplied nucleotide sequences. Python returns raw mutated sequence strings when `out` is omitted; `out` writes FASTA. Verify the exact transcript/CDS and reference bases before applying `c.` coordinates; this does not assess functional impact. Broader variant-screening workflows are maintained in the upstream `kvar` project.

**Parameters**:
- `sequences`: FASTA file path or direct nucleotide sequence input (string/list)
- `-m/--mutations`: Mutation string/list, CSV/TSV path, or DataFrame with mutation data (required)
- `-mc/--mut_column`: Mutation column name (default: 'mutation')
- `-sic/--seq_id_column`: Sequence ID column (default: 'seq_ID')
- `-mic/--mut_id_column`: Mutation ID column (default: same as mut_column)
- `-k/--k`: Length of flanking sequences (default: 30 nucleotides)
- `-o/--out`: Output FASTA path; without it Python returns a list of mutated sequences

**Returns**: List of mutated sequence strings in Python; `out` writes FASTA

**Examples**:
```bash
# Single mutation
gget mutate ATCGCTAAGCT -m "c.4G>T"

# Multiple sequences with one mutation per sequence
gget mutate ATCGCTAAGCT TAGCTA -m "c.4G>T" "c.1_3inv" -o mutated.fasta
```

```python
# Python
gget.mutate("ATCGCTAAGCT", "c.4G>T")
gget.mutate(["ATCGCTAAGCT", "TAGCTA"], ["c.4G>T", "c.1_3inv"], out="mutated.fasta")
```

#### gget gpt - OpenAI Text Generation

Legacy OpenAI wrapper; deprecated and no longer actively maintained since 0.30.7. Examples below are illustrative and require an account-compatible model.

**Setup Required**:
```bash
gget setup gpt
```

**Important**: Requires an OpenAI API key. Do not hard-code the key in notebooks, scripts, shell history, or committed files. Prefer a named environment variable such as `OPENAI_API_KEY`, and inspect the account and model requirements before use.

**Parameters**:
- `prompt`: Text input for generation (required)
- `api_key`: OpenAI authentication (required by the upstream API)
- Model configuration: model, temperature, top_p, stop, max_tokens, frequency_penalty, presence_penalty, logit_bias
- Default model: gpt-3.5-turbo (upstream default; verify available models in your OpenAI account)

**Examples**:
For CLI usage, `gget gpt` expects the API key as an argument. Avoid this on shared systems because process arguments can be visible to other users.

```python
# Python
import os

# Legacy wrapper uses openai.ChatCompletion.create, removed by modern SDKs.
# Do not execute it in a modern SDK environment or assume the default model exists.
```

#### gget setup - Install Dependencies

Install/download third-party dependencies for specific modules.

As of gget 0.29.2, `gget setup` tries `uv pip install` first for Python dependencies and falls back to plain `pip install` if uv is unavailable or fails.

**Parameters**:
- `module`: Module name requiring dependency installation
- `-o/--out`: Output folder path (elm module only)

**Modules requiring setup**:
- `alphafold` - Downloads ~4GB of model parameters
- `cbio` - Installs optional cBioPortal dependencies (bravado)
- `cellxgene` - Installs cellxgene-census (may require Python 3.12/3.13 if the latest Python is unsupported)
- `elm` - Downloads local ELM database
- `gpt` - Installs/configures OpenAI integration dependencies

**Examples**:
```bash
# Setup AlphaFold
gget setup alphafold

# Setup ELM with custom directory
gget setup elm -o /path/to/elm_data
```

```python
# Python
gget.setup("alphafold")
```

````

<a id="resource-db35f7c9eb17a8c6"></a>

### `references/module_reference.md`

<!-- embedded-resource: {"path":"references/module_reference.md","encoding":"utf-8","bytes":24332,"sha256":"2c40d6bdab786e316a15eee7fbd82ebd90f4b2f34ff8aab1e5575f39ee3cf38d"} -->
````markdown
# gget Module Reference

Selected CLI parameters and Python differences for gget 0.30.8. Source-checked against the [released implementation](https://github.com/scverse/gget/tree/v0.30.8/gget); use `gget <module> --help` and `inspect.signature(gget.<module>)` for the full surface. [Database contracts](database_info.md) document return fields and completeness limits.

## Reference & Gene Information Modules

### gget ref
Retrieve Ensembl reference genome FTPs and metadata.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `species` | str | Species in Genus_species format or shortcuts ('human', 'mouse') | Required |
| `-w/--which` | str/list | File types to return: gtf, cdna, dna, cds, cdrna, pep | All |
| `-r/--release` | int | Ensembl release number | Latest |
| `-od/--out_dir` | str | Output directory path | None |
| `-o/--out` | str | JSON file path for results | None |
| `-l/--list_species` | flag | List available vertebrate species | False |
| `-liv/--list_iv_species` | flag | List available invertebrate species | False |
| `-ftp` | flag | Return only FTP links | False |
| `-d/--download` | flag | CLI-only download (requires curl; Python returns links) | False |
| `-q/--quiet` | flag | Suppress progress information | False |

**Returns:** JSON containing FTP links, Ensembl release numbers, release dates, file sizes

---

### gget search
Search for genes by name or description in Ensembl.
Search includes Ensembl synonyms in current gget versions.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `searchwords` | str/list | Search terms (case-insensitive) | Required |
| `-s/--species` | str | Target species or core database name | Required |
| `-r/--release` | int | Ensembl release number | Latest |
| `-t/--id_type` | str | Return 'gene' or 'transcript' | 'gene' |
| `-ao/--andor` | str | 'or' (ANY term) or 'and' (ALL terms) | 'or' |
| `-l/--limit` | int | Maximum results to return | None |
| `-o/--out` | str | Output file path (CSV/JSON) | None |
| `wrap_text` | bool | Python-only wrapped text display for wide results | False |

**Returns:** ensembl_id, gene_name, ensembl_description, ext_ref_description, biotype, synonym, url

---

### gget info
Get comprehensive gene/transcript metadata from Ensembl, UniProt, and NCBI.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `ens_ids` | str/list | Ensembl IDs (WormBase, Flybase also supported) | Required |
| `-o/--out` | str | Output file path (CSV/JSON) | None |
| `-n/--ncbi` | bool | Disable NCBI data retrieval | False |
| `-u/--uniprot` | bool | Disable UniProt data retrieval | False |
| `-pdb` | bool | Include PDB identifiers | False |
| `-csv` | flag | Return CSV format (CLI) | False |
| `-q/--quiet` | flag | Suppress progress display | False |

**Python-specific:**
- `save=True`: Save output to current directory
- `wrap_text=True`: Format dataframe with wrapped text

**Note:** Processing >1000 IDs simultaneously may cause server errors.

**Returns:** DataFrame indexed by query Ensembl ID, with `uniprot_id`, `ncbi_gene_id`, `primary_gene_name`, `ensembl_gene_name`, annotations and transcript metadata. Preserve the index on export.

---

### gget seq
Retrieve nucleotide or amino acid sequences in FASTA format.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `ens_ids` | str/list | Ensembl identifiers | Required |
| `-o/--out` | str | Output file path | stdout |
| `-t/--translate` | flag | Fetch amino acid sequences | False |
| `-iso/--isoforms` | flag | Return all transcript variants (gene IDs only) | False |
| `-q/--quiet` | flag | Suppress progress information | False |

**Data sources:** Ensembl (nucleotide), UniProt (amino acid)

**Returns:** Python list of FASTA lines (header, sequence, ...), or None on failure; CLI prints FASTA

---

## Sequence Analysis & Alignment Modules

### gget blast
BLAST sequences against standard databases.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `sequence` | str | Sequence or path to FASTA/.txt | Required |
| `-p/--program` | str | blastn, blastp, blastx, tblastn, tblastx | Auto-detect |
| `-db/--database` | str | nt, refseq_rna, pdbnt, nr, swissprot, pdbaa, refseq_protein | nt or nr |
| `-l/--limit` | int | Max hits returned | 50 |
| `-e/--expect` | float | E-value cutoff | 10.0 |
| `-lcf/--low_comp_filt` | flag | Enable low complexity filtering | False |
| `-mbo/--megablast_off` | flag | Disable MegaBLAST (blastn only) | False |
| `-o/--out` | str | Output file path | None |
| `-q/--quiet` | flag | Suppress progress | False |

**Returns:** Description, Scientific Name, Common Name, Taxid, Max Score, Total Score, Query Coverage

---

### gget blat
Find genomic positions using UCSC BLAT.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `sequence` | str | Sequence or path to FASTA/.txt | Required |
| `-st/--seqtype` | str | 'DNA', 'protein', 'translated%20RNA', 'translated%20DNA' | Auto-detect |
| `-a/--assembly` | str | Target assembly (hg38, mm39, taeGut2, etc.) | 'human'/hg38 |
| `-o/--out` | str | Output file path | None |
| `-csv` | flag | Return CSV format (CLI) | False |
| `-q/--quiet` | flag | Suppress progress | False |

**Returns:** genome, query size, alignment start/end, matches, mismatches, alignment percentage

---

### gget muscle
Align multiple sequences using Muscle5.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `fasta` | str/list | Sequences or FASTA file path | Required |
| `-o/--out` | str | Output file path | stdout |
| `-s5/--super5` | flag | Use Super5 algorithm (faster, large datasets) | False |
| `-q/--quiet` | flag | Suppress progress | False |

**Returns:** Python returns None; prints ClustalW alignment or writes aligned FASTA using `out="alignment.afa"`

---

### gget diamond
Fast local protein alignment and translated nucleotide-to-protein alignment.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `query` | str/list | Query sequences or FASTA file | Required |
| `-ref/--reference` | str/list | Reference sequences or FASTA file | Required |
| `-s/--sensitivity` | str | fast, mid-sensitive, sensitive, more-sensitive, very-sensitive, ultra-sensitive | very-sensitive |
| `-t/--threads` | int | CPU threads | 1 |
| `--diamond_binary` | str | Path to DIAMOND installation | Auto-detect |
| `-db/--diamond_db` | str | Database output path (reference still required) | None |
| `-x/--translated` | flag | Enable nucleotide query to amino acid reference alignment | False |
| `-o/--out` | str | Output file path | None |
| `-csv` | flag | CSV format (CLI) | False |
| `-q/--quiet` | flag | Suppress progress | False |

**Returns:** Identity %, sequence lengths, match positions, gap openings, E-values, bit scores

---

## Structural & Protein Analysis Modules

### gget pdb
Query RCSB Protein Data Bank.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `pdb_id` | str | PDB identifier (e.g., '7S7U') | Required |
| `-r/--resource` | str | pdb, mmcif, entry, pubmed, assembly, entity types | 'pdb' |
| `-i/--identifier` | str | Assembly, entity, or chain ID | None |
| `-o/--out` | str | Output file path | stdout |

**Returns:** PDB/mmCIF text (structures) or dictionary (metadata); `resource="pdb"` falls back to mmCIF if PDB is unavailable

---

### gget g2p

| Python parameter | Contract |
| --- | --- |
| `gene`, `uniprot_id` | At least one required; exact pair avoids approximate gene-only human lookup |
| `resource` | features (default), map, alignment |
| `isoform` | Required alternative isoform for alignment; canonical uniprot_id also explicit |
| `residues` | Integer/list/range/set positions, filtered locally; unavailable for map |
| `save`, `out` | CSV output; out takes precedence. No Python json parameter |

Returns DataFrame or None on request failure; invalid arguments may raise.
See [catalog examples](module_catalog.md) and [official manual](https://scverse.org/gget/en/g2p.html).

---

### gget alphafold
Legacy AlphaFold2 wrapper; deprecated and no longer actively maintained since 0.30.7.

**Legacy setup (not executed):** Requires OpenMM and `gget setup alphafold`; model assets are multi-gigabyte downloads. No current compatibility claim.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `sequence` | str/list | Amino acid sequence(s) or FASTA file | Required |
| `-mr/--multimer_recycles` | int | Recycling iterations for multimers | 3 |
| `-o/--out` | str | Output folder path | timestamped |
| `-mfm/--multimer_for_monomer` | flag | Apply multimer model to monomers | False |
| `-r/--relax` | flag | AMBER relaxation for top model | False |
| `-jhd/--jackhmmer_savedir` | str | Temporary jackhmmer directory | ~/tmp/jackhmmer |
| `-q/--quiet` | flag | Suppress progress | False |

**Python-only:**
- `plot` (bool): Generate 3D visualization (default: True)
- `show_sidechains` (bool): Include side chains (default: True)

**Note:** Multiple sequences automatically trigger multimer modeling

**Returns:** PDB structure file, JSON alignment error data, optional 3D plot

---

### gget elm
Predict Eukaryotic Linear Motifs.

**Setup:** Requires `gget setup elm`

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `sequence` | str | Amino acid sequence or UniProt Acc | Required |
| `-s/--sensitivity` | str | DIAMOND alignment sensitivity | very-sensitive |
| `-t/--threads` | int | Number of threads | 1 |
| `-bin/--diamond_binary` | str | Path to DIAMOND binary | Auto-detect |
| `-o/--out` | str | Output directory path | None |
| `-u/--uniprot` | flag | Input is UniProt Acc | False |
| `-e/--expand` | flag | Include protein names, organisms, references | False |
| `-csv` | flag | CSV format (CLI) | False |
| `-q/--quiet` | flag | Suppress progress | False |

**Returns:** Two outputs:
1. **ortholog_df**: Motifs from orthologous proteins
2. **regex_df**: Motifs matched in input sequence

---

## Expression & Disease Data Modules

### gget archs4
Query ARCHS4 for gene correlation or tissue expression.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `gene` | str | Gene symbol or Ensembl ID | Required |
| `-w/--which` | str | 'correlation' or 'tissue' | 'correlation' |
| `-s/--species` | str | 'human' or 'mouse' (tissue only) | 'human' |
| `-o/--out` | str | Output file path | None |
| `-e/--ensembl` | flag | Input is Ensembl ID | False |
| `-csv` | flag | CSV format (CLI) | False |
| `-q/--quiet` | flag | Suppress progress | False |

**Returns:**
- **correlation**: `gene_symbol`, `pearson_correlation` (default 100 human genes; `gene_count` controls count)
- **tissue**: `id`, `min`, `q1`, `median`, `q3`, `max`

---

### gget cellxgene
Query CZ CELLxGENE Discover Census for single-cell data.

**Setup:** Requires `gget setup cellxgene`

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--gene` (-g) | list | Gene names or Ensembl IDs (case-sensitive; not applied in metadata-only mode) | None (all genes) |
| `--tissue` | list | Tissue type(s) | None |
| `--cell_type` | list | Cell type(s) | None |
| `--species` (-s) | str | homo_sapiens, mus_musculus, macaca_mulatta, callithrix_jacchus, pan_troglodytes | 'homo_sapiens' |
| `--census_version` (-cv) | str | "stable", "latest", or dated version | "stable" |
| `-o/--out` | str | Output file path (required for CLI) | Required |
| `--ensembl` (-e) | flag | Use Ensembl IDs | False |
| `--meta_only` (-mo) | flag | Return metadata only | False |
| `-q/--quiet` | flag | Suppress progress | False |

**Additional filters:** disease, development_stage, sex, assay, dataset_id, donor_id, self_reported_ethnicity, suspension_type

**Important:** Gene symbols are case-sensitive ('PAX7' for human, 'Pax7' for mouse)

**Returns:** AnnData with raw counts; `meta_only=True` instead returns a DataFrame of cells and ignores gene filters. Pin a dated Census version and constrain observation filters.

---

### gget enrichr
Perform enrichment analysis using Enrichr/modEnrichr.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `genes` | list | Gene symbols, or Ensembl IDs with `ensembl=True` | Required |
| `-db/--database` | str | Reference database or shortcut | Required |
| `-s/--species` | str | human, mouse, fly, yeast, worm, fish | 'human' |
| `-bkg_l/--background_list` | list | Background genes | None |
| `-o/--out` | str | Output file path | None |
| `-ko/--kegg_out` | str | KEGG pathway images directory | None |

**Python-only:**
- `plot` (bool): Generate graphical results

**Database shortcuts:**
- 'pathway' → KEGG_2021_Human
- 'transcription' → ChEA_2016
- 'ontology' → GO_Biological_Process_2021
- 'diseases_drugs' → GWAS_Catalog_2019
- 'celltypes' → PanglaoDB_Augmented_2021
- 'kinase_interactions' → KEA_2015

Shortcuts apply to human/mouse only. Other species need their full library names; custom backgrounds are human/mouse only. Ensembl background IDs also require `ensembl_bkg=True`.

**Returns:** DataFrame with `path_name`, `p_val`, `adj_p_val`, `overlapping_genes` (gene lists), `database`, and scores; no automatic significance threshold.

---

### gget bgee
Retrieve orthology and expression from Bgee.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `ens_id` | str/list | Ensembl or NCBI gene ID | Required |
| `-t/--type` | str | 'orthologs' or 'expression' | 'orthologs' |
| `-o/--out` | str | Output file path | None |
| `-csv` | flag | CSV format (CLI) | False |
| `-q/--quiet` | flag | Suppress progress | False |

**Note:** Multiple IDs supported when `type='expression'`

**Returns:**
- **orthologs**: Genes across species with IDs, names, taxonomic info
- **expression**: Anatomical entities, confidence scores, expression status

---

### gget opentargets
Retrieve disease/drug associations from OpenTargets.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `ens_id` | str | Ensembl gene ID | Required |
| `-r/--resource` | str | diseases, drugs, tractability, pharmacogenetics, expression, depmap, interactions | 'diseases' |
| `-l/--limit` | int | Maximum results | None |
| `-o/--out` | str | Output file path | None |
| `--filter` | repeated key=value / dict | Exact-match filters using returned column names | None |
| Filter combination | AND | Python dict / repeated CLI --filter | AND |
| `-csv` | flag | CSV format (CLI) | False |
| `-q/--quiet` | flag | Suppress progress | False |

**Current notes:**
- gget 0.30.8 returns dot-separated columns, including `disease.name`, `score`, `drug.name`, and `drug.maximumClinicalStage`.
- Expression is `baselineExpression`: `median/min/q1/q3/max/unit` and `tissueBiosample.*`/`celltypeBiosample.*`.
- Filters apply locally after limit. Expression fetches one page (max 3000); diseases/drugs/interactions use server default pages. `limit=None` does not make a complete export.
- The older `--filter_mode` argument was removed upstream. The released CLI also has no `--or`; implement an explicit pandas OR mask after retrieval if needed.
- Prefer inspecting returned column names before writing filters, then filter with exact column names such as `intA` or `targetB.id`.

**Returns:** Disease/drug associations, tractability, pharmacogenetics, expression, DepMap, interactions

---

### gget cbio
Plot cancer genomics heatmaps from cBioPortal.

**Setup:** `gget setup cbio` installs optional dependencies.

**Subcommands:** search, plot

**search parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `keywords` | list | Search terms | Required |

**plot parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `-s/--study_ids` | list | cBioPortal study IDs | Required |
| `-g/--genes` | list | Gene names or Ensembl IDs | Required |
| `-st/--stratification` | str | tissue, cancer_type, cancer_type_detailed, study_id, sample | tissue |
| `-vt/--variation_type` | str | mutation_occurrences, cna_nonbinary, sv_occurrences, cna_occurrences, Consequence | mutation_occurrences |
| `-f/--filter` | str | Filter by column value (e.g., 'study_id:msk_impact_2017') | None |
| `-dd/--data_dir` | str | Cache directory | ./gget_cbio_cache |
| `-fd/--figure_dir` | str | Output directory | ./gget_cbio_figures |
| `-t/--title` | str | Custom figure title | None |
| `-dpi` | int | Resolution | 100 |
| `-q/--quiet` | flag | Suppress progress | False |
| `-nc/--no_confirm` | flag | Skip download confirmations | False |
| `-sh/--show` | flag | Display plot in window | False |

**Returns:** PNG heatmap figure

---

### gget cosmic
Search COSMIC database for cancer mutations.

**Important:** License fees for commercial use. Requires COSMIC account. Avoid passing credentials directly on the command line on shared systems; prefer the interactive prompt or Python code that reads named environment variables.

**Query parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `searchterm` | str | Gene name, Ensembl ID, mutation, sample ID | Required |
| `-ctp/--cosmic_tsv_path` | str | Path to COSMIC TSV file | Required |
| `-l/--limit` | int | Maximum results | 100 |
| `-csv` | flag | CSV format (CLI) | False |

**Download parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `-d/--download_cosmic` | flag | Activate download mode | False |
| `-gm/--gget_mutate` | flag | Create version for gget mutate | False |
| `-cp/--cosmic_project` | str | cancer, cancer_example, census, cell_line, resistance, genome_screen, targeted_screen | cancer |
| `-cv/--cosmic_version` | str | COSMIC version | Latest |
| `-gv/--grch_version` | int | Human reference genome (37 or 38) | 37 |
| `--email` | str | COSMIC account email for non-interactive download | Prompt/env preferred |
| `--password` | str | COSMIC account password for non-interactive download | Prompt/env preferred |

**Note:** First-time users must download database

**Returns:** Mutation data from COSMIC

---

### gget virus
Download viral nucleotide sequences and metadata from INSDC sources via NCBI Virus.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `virus` | str | Virus taxon name, taxon ID, accession(s), or accession text file | Required unless `--download_all_accessions` |
| `-a/--is_accession` | flag | Treat `virus` as accession input | False |
| `--is_sars_cov2` | flag | Use optimized SARS-CoV-2 cached data path | False |
| `--is_alphainfluenza` | flag | Use optimized Influenza A cached data path | False |
| `--host` | str | Host organism name or NCBI Taxonomy ID | None |
| `--nuc_completeness` | str | complete or partial | None |
| `--min_seq_length` / `--max_seq_length` | int | Sequence length filters | None |
| `--segment` | str | Segment filter for segmented viruses | None |
| `--source_database` | str | genbank or refseq | None |
| `--annotated` | bool | Include/exclude annotated sequences | None |
| `--vaccine_strain` | bool | Include/exclude vaccine strain sequences | None |
| `-g/--genbank_metadata` | flag | Fetch detailed GenBank metadata | False |
| `--download_all_accessions` | flag | Apply filters across all viral accessions | False |
| `--baseline` / `--merge-results` | path/flag | Resume or merge with previous metadata; Python baseline_metadata/merge_results | None/True |
| `-q/--quiet` | flag | Suppress progress | False |

**Warning:** `--download_all_accessions` without restrictive filters can request the entire Viruses taxonomy and require many hours and substantial disk.

**Returns:** FASTA, CSV, JSONL, optional GenBank metadata, and `command_summary.txt` in an output folder.

---

### gget 8cube
Query 8cubeDB mouse snRNA-seq specificity and expression metrics.

**Subcommands:**
| Subcommand | Description | Required arguments |
|------------|-------------|--------------------|
| `specificity` | Gene-level psi/zeta specificity values | `genes` |
| `psi_block` | Block-level specificity values | `genes`, `--analysis_level`, `--analysis_type` |
| `expression` | Mean/variance normalized expression values | `genes`, `--analysis_level`, `--analysis_type` |

**Common parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `genes` | str/list | Gene symbols or Ensembl gene IDs | Required |
| `-al/--analysis_level` | str | Biological grouping such as Kidney or Across_tissues | Required for psi_block/expression |
| `-at/--analysis_type` | str | Partition type such as Sex:Celltype or Strain | Required for psi_block/expression |
| `-csv/--csv` | flag | Return CSV instead of JSON (CLI) | False |
| `-o/--out` | str | Output file path | None |
| `-q/--quiet` | flag | Suppress progress | False |

**Returns:** JSON/CSV on the CLI or DataFrame/JSON in Python.

---

## Additional Tools

### gget mutate
Generate mutated nucleotide sequences.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `sequences` | str/list | FASTA file or nucleotide sequence(s) | Required |
| `-m/--mutations` | str/list/df | Mutation string/list, CSV/TSV file, or DataFrame | Required |
| `-mc/--mut_column` | str | Mutation column name | 'mutation' |
| `-sic/--seq_id_column` | str | Sequence ID column | 'seq_ID' |
| `-mic/--mut_id_column` | str | Mutation ID column | Same as mut_column |
| `-k/--k` | int | Length of flanking sequences | 30 |
| `-o/--out` | str | Output FASTA file path | None (return list/stdout) |
| `-q/--quiet` | flag | Suppress progress | False |

**Returns:** List of mutated sequence strings in Python; `out` writes FASTA

**Note:** More complex variant-screening functionality moved upstream to the `kvar` project.

---

### gget gpt
Legacy OpenAI wrapper; deprecated and no longer actively maintained since 0.30.7.

**Setup:** Requires `gget setup gpt` and OpenAI API key

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `prompt` | str | Text input for generation | Required |
| `api_key` | str | OpenAI API key; prefer reading from `OPENAI_API_KEY` | Required |
| `model` | str | OpenAI model name | gpt-3.5-turbo |
| `temperature` | float | Sampling temperature (0-2) | 1.0 |
| `top_p` | float | Nucleus sampling | 1.0 |
| `max_tokens` | int | Maximum tokens to generate | 200 |
| `frequency_penalty` | float | Frequency penalty (-2 to 2) | 0 |
| `presence_penalty` | float | Presence penalty (-2 to 2) | 0 |
| `stop` | str | Stop sequence | None |
| `logit_bias` | dict | Token bias map | None |

**Important:** This wrapper calls legacy `openai.ChatCompletion.create` and is incompatible with the modern OpenAI Python interface. Do not hard-code API keys or pass real keys in examples. The upstream CLI accepts a key argument; Python code that reads `OPENAI_API_KEY` is safer for notebooks and scripts.

**Returns:** Generated text string

---

### gget setup
Install/download dependencies for modules.

**Parameters:**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `module` | str | Module name | Required |
| `-o/--out` | str | Output folder (elm only) | Package install folder |
| `-q/--quiet` | flag | Suppress progress | False |

**Modules requiring setup:**
- `alphafold` - Downloads ~4GB model parameters
- `cbio` - Installs optional cBioPortal dependencies (bravado)
- `cellxgene` - Installs cellxgene-census
- `elm` - Downloads local ELM database
- `gpt` - Configures OpenAI integration

**Returns:** None (installs dependencies)

````

<a id="resource-87638ec0985efc91"></a>

### `references/workflows.md`

<!-- embedded-resource: {"path":"references/workflows.md","encoding":"utf-8","bytes":9807,"sha256":"5e3909d8d58acbdde98b449e1649c21b8c28446fa39d11e2d8c88fada4259bd9"} -->
````markdown
# gget workflow examples

These are **illustrative integration recipes**, checked against gget 0.30.8
signatures and response contracts, not fully executed scientific analyses.
Remote results, optional dependencies, licenses, and input files vary. The
[database contracts](database_info.md) record public verification and failures.
Use the bundled scripts for tested export/control-flow behavior.

## Gene discovery to annotations and sequences

`search` matches descriptions and synonyms. A search for `TP53` can return other
genes before TP53; never use the first search hit as an exact identifier mapping.

```python
import gget
from pathlib import Path

symbol = "TP53"
hits = gget.search(symbol, species="homo_sapiens")
if hits is None:
    raise RuntimeError("Search failed")
exact = hits.loc[hits["gene_name"].eq(symbol)].drop_duplicates("ensembl_id")
if len(exact) != 1:
    raise ValueError("Resolve missing or ambiguous symbol before proceeding")
gene_id = exact.iloc[0]["ensembl_id"]

info = gget.info(gene_id, pdb=True)
if info is None or info.empty:
    raise RuntimeError("No annotation returned; inspect service errors")
# Query IDs live in the index. Annotation fields can be missing or multi-valued.
info.to_csv("tp53_info.csv", index_label="query_ensembl_id")
print(info[["primary_gene_name", "ensembl_gene_name", "ensembl_description"]])

protein_fasta = gget.seq(gene_id, translate=True)
if not protein_fasta:
    raise RuntimeError("No protein sequence returned")
Path("tp53_protein.fasta").write_text("\n".join(protein_fasta) + "\n")
```

The released Ensembl HTTP adapter failed in this review. Do not treat that as
absence of the gene; resolve transport before running this full recipe.
Nucleotide `gget.seq(gene_id)` is genomic sequence, not an automatically selected CDS.

## Comparative sequences and structures

Choose orthologs from `gget.bgee(..., type="orthologs")`; verify species and
one-to-many orthology before comparing. Save flat FASTA records, not nested
lists of the output from `seq`.

```python
import gget
from pathlib import Path

orthologs = gget.bgee("ENSG00000169174", type="orthologs")  # human PCSK9
print(orthologs[["gene_id", "gene_name", "species"]])
# Select a confirmed mouse ortholog from the response, rather than guessing an ID.
mouse = orthologs.loc[orthologs["species"].eq("musculus")]
if len(mouse) != 1:
    raise ValueError("Choose the intended mouse ortholog explicitly")
human_lines = gget.seq("ENSG00000169174", translate=True)
mouse_lines = gget.seq(mouse.iloc[0]["gene_id"], translate=True)
if not human_lines or not mouse_lines:
    raise RuntimeError("Sequence retrieval failed")
Path("orthologs.fasta").write_text("\n".join(human_lines + mouse_lines) + "\n")
gget.muscle("orthologs.fasta", out="orthologs.afa")  # returns None

# G2P connects a specified protein to existing isoforms and structures.
structure_map = gget.g2p("TP53", uniprot_id="P04637", resource="map")
if structure_map is not None:
    print(structure_map[["UniProt Isoform", "PDB Ids List"]])
# An explicitly chosen structure, after checking chain and residue coverage:
structure = gget.pdb("1TUP", resource="mmcif")
if structure is not None:
    Path("1TUP.cif").write_text(structure)
```

Do not extract a PDB accession by splitting free-text BLAST descriptions.
Check chain sequence, residue numbering, coverage, ligands, experimental method,
and structure quality. Predicted structure confidence is not experimental
validation. The gget AlphaFold wrapper is deprecated and is not part of this recipe.

## Cancer and drug associations

```python
import gget

gene_id = "ENSG00000146648"  # EGFR, human
associations = gget.opentargets(gene_id, resource="diseases", limit=10)
print(associations[["disease.id", "disease.name", "score"]])
drugs = gget.opentargets(gene_id, resource="drugs", limit=10)
if not drugs.empty:
    print(drugs[["drug.name", "drug.drugType", "drug.maximumClinicalStage"]])
tractability = gget.opentargets(gene_id, resource="tractability")
print(tractability)

expression = gget.opentargets(gene_id, resource="expression", limit=100)
if not expression.empty:
    print(expression[["median", "unit", "datasourceId", "datatypeId"]])
interactions = gget.opentargets(gene_id, resource="interactions", limit=10)
print(interactions.reindex(columns=["targetB.id", "targetB.approvedSymbol", "score"]))
```

These are bounded exploratory slices. gget does not traverse Open Targets pages;
local filters cannot retrieve records outside the fetched page. A filter applied
after `limit=10` searches only those ten rows. The disease score does not validate
a target, and an associated drug is not a treatment recommendation. Do not label
candidate targets “validated” from these queries alone.

cBioPortal and COSMIC are separate input routes:

```bash
# Optional dependencies; then discover and select appropriate studies.
gget setup cbio
gget cbio search breast
# Illustrative: downloads study data and writes a heatmap.
gget cbio plot -s msk_impact_2017 -g EGFR TP53 -st tissue -vt mutation_occurrences
# Requires a previously downloaded, licensed COSMIC TSV and matching project.
gget cosmic EGFR --cosmic_project cancer --cosmic_tsv_path cosmic_data.tsv -l 10
```

Record study/sample coverage, assembly, mutation definitions, and denominators.
A missing file or adapter failure is not a zero-mutation result.

## Expression and enrichment

```python
import gget

bulk = gget.archs4("TP53", which="tissue", species="human")
print(bulk[["id", "median"]].head())
correlated = gget.archs4("TP53", which="correlation", gene_count=20)
print(correlated[["gene_symbol", "pearson_correlation"]])
```

For a differential-expression list, supply the genes actually tested as the
background; record mapped/unmapped counts and use an organism-appropriate full
library identifier. The following uploads the lists to Enrichr and is illustrative:

```python
import gget
from pathlib import Path

selected = Path("selected_gene_symbols.txt").read_text().splitlines()
tested = Path("tested_gene_symbols.txt").read_text().splitlines()
if not set(selected).issubset(tested):
    raise ValueError("Selected genes must belong to the tested universe")
result = gget.enrichr(selected, database="GO_Biological_Process_2021",
                      background_list=tested, species="human", plot=False)
if result is None:
    raise RuntimeError("Enrichment failed")
result.to_csv("enrichment.csv", index=False)
significant = result.loc[result["adj_p_val"] < 0.05]
print(significant[["path_name", "adj_p_val", "overlapping_genes"]])
```

A coexpression-selected list needs a background from the genes eligible for that
selection. Enrichr returns rows irrespective of your significance threshold;
empty/error responses do not prove absence of enrichment. For fly/yeast/worm/fish,
use a species-specific full library and omit custom backgrounds.

## Scoped single-cell exploration

Install `gget[cellxgene]==0.30.8` in a compatible Python 3.12/3.13 environment.
Choose a retained Census snapshot and an explicit dataset ID first; placeholders
below deliberately require input selection. This example is not a full scRNA-seq
analysis or a tested large download.

```python
import gget

census_version = "2025-11-08"  # Example LTS; confirm availability before querying.
dataset_id = "REPLACE_WITH_SELECTED_DATASET_UUID"
metadata = gget.cellxgene(dataset_id=dataset_id, species="homo_sapiens",
                         census_version=census_version, meta_only=True,
                         column_names=["dataset_id", "donor_id", "cell_type", "is_primary_data"])
print(f"Selected cells: {len(metadata)}")  # gene filtering does not affect this table

adata = gget.cellxgene(gene=["ACE2", "TMPRSS2"], dataset_id=dataset_id,
                      species="homo_sapiens", census_version=census_version)
print(adata.shape)
print(adata.var[["feature_id", "feature_name"]])
# var_names may be Ensembl IDs, not symbols. Match feature_name explicitly.
for symbol in ["ACE2", "TMPRSS2"]:
    selected = adata[:, adata.var["feature_name"].eq(symbol).to_numpy()]
    if selected.n_vars == 1 and selected.n_obs:
        print(symbol, "raw nonzero fraction", float((selected.X > 0).sum() / selected.n_obs))
```

Do not filter cells at `min_genes=200` after retrieving two/four genes: that
removes every cell. Do not normalize a selected marker panel as if it were a
whole-transcriptome library. For QC/normalization, retrieve the required full
feature universe or valid precomputed whole-cell metrics, and account for assay,
dataset, donor, primary-data duplication, and batch before comparing expression.

## Reference-file preparation

```bash
# Historical pinned example; verify the assembly and release suit the study.
gget ref homo_sapiens -r 110 -w gtf,cdna -d -od reference -o reference_manifest.json
# Python ref returns links/metadata; downloading is a CLI capability.
```

Use a dedicated output directory, record checksums, and build downstream indexes
with the downloaded filenames actually present. Do not mix the pinned release
with unrecorded latest annotations. `search` accepts a release, whereas `info`
and `seq` query current REST data.

## Applying a coding variant

This local synthetic example was executed with 0.30.8:

```python
import gget

cds = "ATCGCTAAGCT"
assert cds[3] == "G"  # HGVS c.4 is 1-based
mutated = gget.mutate(cds, "c.4G>T", verbose=False)
assert mutated == ["ATCTCTAAGCT"]
```

For real variants, first obtain the exact transcript-version CDS, confirm the
reference base and reading frame, then apply the variant. Genomic gene sequences,
UTRs, introns, negative-strand coordinates, and different isoforms cannot be used
interchangeably. A sequence edit or structure comparison alone is not evidence of
pathogenicity, frequency, or functional effect.

````

<a id="resource-96ae99594811fa44"></a>

### `scripts/batch_sequence_analysis.py`

<!-- embedded-resource: {"path":"scripts/batch_sequence_analysis.py","encoding":"utf-8","bytes":6717,"sha256":"faccfffc861a5fd2b391933341e4f5c6dcaf98b71818c050d0b93412f4449100"} -->
````python
#!/usr/bin/env python3
"""
Batch Sequence Analysis Script
Analyze multiple sequences: BLAST, alignment, and structure prediction
"""

import argparse
import re
import sys
from pathlib import Path
import gget


def read_fasta(fasta_file):
    """Read sequences from FASTA file."""
    sequences = []
    current_id = None
    current_seq = []

    with open(fasta_file, "r") as f:
        for line in f:
            line = line.strip()
            if line.startswith(">"):
                if current_id:
                    sequences.append({"id": current_id, "seq": "".join(current_seq)})
                current_id = line[1:]
                current_seq = []
            else:
                current_seq.append(line)

        if current_id:
            sequences.append({"id": current_id, "seq": "".join(current_seq)})

    return sequences


def analyze_sequences(
    fasta_file,
    blast_db="default",
    align=True,
    predict_structure=False,
    output_dir="output",
):
    """
    Perform batch sequence analysis.

    Args:
        fasta_file: Path to FASTA file with sequences
        blast_db: BLAST database to search (default: infer nt/nr from sequence)
        align: Whether to perform multiple sequence alignment
        predict_structure: Show the legacy placeholder; no prediction is executed
        output_dir: Output directory for results
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    print(f"Batch Sequence Analysis")
    print("=" * 60)
    print(f"Input file: {fasta_file}")
    print(f"Output directory: {output_dir}")
    print("")

    # Read sequences
    print("Reading sequences...")
    sequences = read_fasta(fasta_file)
    print(f"Found {len(sequences)} sequences\n")

    # Step 1: BLAST each sequence
    print("Step 1: Running BLAST searches...")
    print("-" * 60)
    used_names = set()
    for i, seq_data in enumerate(sequences):
        print(f"\n{i+1}. BLASTing {seq_data['id']}...")
        try:
            blast_results = gget.blast(
                seq_data["seq"], database=blast_db, limit=10, save=False
            )

            # FASTA headers are data, not file paths. Keep outputs contained and
            # avoid overwriting repeated or similarly sanitized identifiers.
            stem = re.sub(r"[^A-Za-z0-9_.-]", "_", seq_data["id"]).strip(".")[:100] or "sequence"
            name = stem
            suffix = 2
            while name in used_names:
                name = f"{stem}_{suffix}"
                suffix += 1
            used_names.add(name)
            output_file = output_path / f"{name}_blast.csv"
            blast_results.to_csv(output_file, index=False)
            print(f"   Results saved to: {output_file}")

            if len(blast_results) > 0:
                print(f"   Top hit: {blast_results.iloc[0]['Description']}")
                print(
                    f"   Max Score: {blast_results.iloc[0]['Max Score']}, "
                    f"Query Coverage: {blast_results.iloc[0]['Query Coverage']}"
                )
        except Exception as e:
            print(f"   Error: {e}")

    # Step 2: Multiple sequence alignment
    if align and len(sequences) > 1:
        print("\n\nStep 2: Multiple sequence alignment...")
        print("-" * 60)
        try:
            # gget.muscle returns None: it writes the alignment to `out` (or
            # prints it when `out` is omitted), so the file must be requested
            # rather than written from the return value.
            alignment_file = output_path / "alignment.afa"
            gget.muscle(fasta_file, out=str(alignment_file))
            print(f"Alignment saved to: {alignment_file}")
        except Exception as e:
            print(f"Error in alignment: {e}")
    else:
        print("\n\nStep 2: Skipping alignment (only 1 sequence or disabled)")

    # Step 3: Structure prediction (optional)
    if predict_structure:
        print("\n\nStep 3: Structure prediction placeholder (not executed)")
        print("-" * 60)
        print(
            "The upstream gget AlphaFold wrapper is deprecated and no longer maintained."
        )

        for i, seq_data in enumerate(sequences):
            print(f"\n{i+1}. Predicting structure for {seq_data['id']}...")
            try:
                structure_dir = output_path / f"structure_{seq_data['id']}"
                # Uncomment to run AlphaFold prediction:
                # gget.alphafold(seq_data['seq'], out=str(structure_dir))
                # print(f"   Structure saved to: {structure_dir}")
                print(
                    "   (Prediction skipped - uncomment code to run AlphaFold prediction)"
                )
            except Exception as e:
                print(f"   Error: {e}")
    else:
        print("\n\nStep 3: Structure prediction disabled")

    # Summary
    print("\n" + "=" * 60)
    print("Batch analysis complete!")
    print(f"\nResults saved to: {output_dir}/")
    print(f"  - BLAST results: *_blast.csv")
    if align and len(sequences) > 1:
        print(f"  - Alignment: alignment.afa")
    if predict_structure:
        print("  - Structure prediction was not run; no structure files created")

    return True


def main():
    parser = argparse.ArgumentParser(
        description="Perform batch sequence analysis using gget"
    )
    parser.add_argument("fasta", help="Input FASTA file with sequences")
    parser.add_argument(
        "-db",
        "--database",
        default="default",
        help="BLAST database (default: infer nr for proteins, nt for nucleotides)",
    )
    parser.add_argument(
        "--no-align", action="store_true", help="Skip multiple sequence alignment"
    )
    parser.add_argument(
        "--predict-structure",
        action="store_true",
        help="Show the legacy structure-prediction placeholder; no prediction is executed",
    )
    parser.add_argument(
        "-o", "--output", default="output", help="Output directory (default: output)"
    )

    args = parser.parse_args()

    if not Path(args.fasta).exists():
        print(f"Error: File not found: {args.fasta}")
        sys.exit(1)

    try:
        success = analyze_sequences(
            args.fasta,
            blast_db=args.database,
            align=not args.no_align,
            predict_structure=args.predict_structure,
            output_dir=args.output,
        )
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

````

<a id="resource-103da4dd7673e267"></a>

### `scripts/enrichment_pipeline.py`

<!-- embedded-resource: {"path":"scripts/enrichment_pipeline.py","encoding":"utf-8","bytes":7917,"sha256":"9acb953ce9ae90c8b470135b382107fdd01ab35f1323ee877b4f8a3bd71dcbb3"} -->
````python
#!/usr/bin/env python3
"""
Enrichment Analysis Pipeline
Perform comprehensive enrichment analysis on a gene list
"""

import argparse
import sys
from pathlib import Path
import gget
import pandas as pd


def read_gene_list(file_path):
    """Read gene list from file (one gene per line or CSV)."""
    file_path = Path(file_path)

    if file_path.suffix == ".csv":
        df = pd.read_csv(file_path)
        # Assume first column contains gene names
        genes = df.iloc[:, 0].tolist()
    else:
        # Plain text file
        with open(file_path, "r") as f:
            genes = [line.strip() for line in f if line.strip()]

    return genes


def enrichment_pipeline(
    gene_list,
    species="human",
    background=None,
    output_prefix="enrichment",
    plot=True,
    databases=None,
):
    """
    Perform comprehensive enrichment analysis.

    Args:
        gene_list: List of gene symbols
        species: Species for analysis
        background: Background gene list (optional)
        output_prefix: Prefix for output files
        plot: Whether to generate plots
        databases: Optional list of full Enrichr library names
    """
    print("Enrichment Analysis Pipeline")
    print("=" * 60)
    print(f"Analyzing {len(gene_list)} genes")
    print(f"Species: {species}\n")

    if not gene_list:
        raise ValueError("Gene list must not be empty")
    if species not in {"human", "mouse"} and background is not None:
        raise ValueError("Custom backgrounds are supported only for human and mouse")
    if databases is None:
        if species not in {"human", "mouse"}:
            raise ValueError("Supply --database with a full species-specific Enrichr library name")
        databases = {
            "pathway": "KEGG_2021_Human",
            "ontology": "GO_Biological_Process_2021",
            "transcription": "ChEA_2016",
            "diseases_drugs": "GWAS_Catalog_2019",
            "celltypes": "PanglaoDB_Augmented_2021",
        }
    else:
        # Stable local output names; library identifiers are remote input, not paths.
        databases = {f"library_{i+1}": name for i, name in enumerate(databases)}

    results = {}

    for db_key, db_name in databases.items():
        print(f"\nAnalyzing: {db_name}")
        print("-" * 60)

        try:
            enrichment = gget.enrichr(
                gene_list,
                database=db_name,
                species=species,
                background_list=background,
                plot=plot,
            )

            if enrichment is not None and len(enrichment) > 0:
                # Save results
                output_file = f"{output_prefix}_{db_key}.csv"
                enrichment.to_csv(output_file, index=False)
                print(f"Results saved to: {output_file}")

                # Show top 5 results
                print(f"\nTop 5 enriched terms:")
                for i, row in enrichment.head(5).iterrows():
                    term = row["path_name"]
                    p_val = row["adj_p_val"]
                    print(f"  {i+1}. {term}")
                    print(f"     Adjusted P-value: {p_val:.2e}")

                results[db_key] = enrichment
            else:
                print("No enrichment rows returned; significance has not been assessed")

        except Exception as e:
            print(f"Error: {e}")

    # Generate summary report
    print("\n" + "=" * 60)
    print("Generating summary report...")

    summary = []
    for db_key, db_name in databases.items():
        if db_key in results and len(results[db_key]) > 0:
            summary.append(
                {
                    "Database": db_name,
                    "Total Terms": len(results[db_key]),
                    "Top Term": results[db_key].iloc[0]["path_name"],
                    "Top Adjusted P-value": results[db_key].iloc[0]["adj_p_val"],
                }
            )

    if summary:
        summary_df = pd.DataFrame(summary)
        summary_file = f"{output_prefix}_summary.csv"
        summary_df.to_csv(summary_file, index=False)
        print(f"\nSummary saved to: {summary_file}")
        print("\n" + summary_df.to_string(index=False))
    else:
        print("\nNo enrichment results to summarize")

    # Get expression data for genes
    print("\n" + "=" * 60)
    print("Getting expression data for input genes...")

    try:
        # Get tissue expression for first few genes
        expr_data = []
        for gene in gene_list[:5] if species in {"human", "mouse"} else []:
            print(f"  Getting expression for {gene}...")
            try:
                tissue_expr = gget.archs4(gene, which="tissue", species=species)
                top_tissue = tissue_expr.nlargest(1, "median").iloc[0]
                expr_data.append(
                    {
                        "Gene": gene,
                        "Top Tissue": top_tissue["id"],
                        "Median Expression": top_tissue["median"],
                    }
                )
            except Exception as e:
                print(f"    Warning: {e}")

        if expr_data:
            expr_df = pd.DataFrame(expr_data)
            expr_file = f"{output_prefix}_expression.csv"
            expr_df.to_csv(expr_file, index=False)
            print(f"\nExpression data saved to: {expr_file}")

    except Exception as e:
        print(f"Error getting expression data: {e}")

    print("\n" + "=" * 60)
    print("Enrichment analysis complete!")
    print(f"\nOutput files (prefix: {output_prefix}):")
    for db_key in databases.keys():
        if db_key in results:
            print(f"  - {output_prefix}_{db_key}.csv")
    print(f"  - {output_prefix}_summary.csv")
    print(f"  - {output_prefix}_expression.csv")

    return bool(results)


def main():
    parser = argparse.ArgumentParser(
        description="Perform comprehensive enrichment analysis using gget"
    )
    parser.add_argument(
        "genes",
        help="Gene list file (one gene per line or CSV with genes in first column)",
    )
    parser.add_argument(
        "-s",
        "--species",
        default="human",
        help="Species (human, mouse, fly, yeast, worm, fish)",
    )
    parser.add_argument(
        "-b", "--background", help="Background gene list file (optional)"
    )
    parser.add_argument(
        "-o", "--output", default="enrichment", help="Output prefix (default: enrichment)"
    )
    parser.add_argument(
        "--no-plot", action="store_true", help="Disable plotting"
    )
    parser.add_argument(
        "--database", action="append", help="Full Enrichr library name; repeat for multiple libraries"
    )

    args = parser.parse_args()

    # Read gene list
    if not Path(args.genes).exists():
        print(f"Error: File not found: {args.genes}")
        sys.exit(1)

    try:
        gene_list = read_gene_list(args.genes)
        print(f"Read {len(gene_list)} genes from {args.genes}")

        # Read background if provided
        background = None
        if args.background:
            if Path(args.background).exists():
                background = read_gene_list(args.background)
                print(f"Read {len(background)} background genes from {args.background}")
            else:
                raise FileNotFoundError(f"Background file not found: {args.background}")

        success = enrichment_pipeline(
            gene_list,
            species=args.species,
            background=background,
            output_prefix=args.output,
            plot=not args.no_plot,
            databases=args.database,
        )

        sys.exit(0 if success else 1)

    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

````

<a id="resource-1e02c1427f7b54f7"></a>

### `scripts/gene_analysis.py`

<!-- embedded-resource: {"path":"scripts/gene_analysis.py","encoding":"utf-8","bytes":7603,"sha256":"b72b3371deee1298381811acd1166f5b2e25ff0e1423d1133c7f8f355cdcbfce"} -->
````python
#!/usr/bin/env python3
"""
Gene Analysis Script
Quick analysis of a gene: search, info, sequences, expression, and enrichment
"""

import argparse
import sys
import gget


def fasta_text(sequences):
    """Render what gget.seq returned as FASTA text.

    gget.seq returns a list of FASTA lines (header, sequence, ...); older
    releases returned one already-joined string. Writing the list straight to a
    file raises TypeError, so normalise both shapes here.
    """
    if sequences is None:
        return ""
    if isinstance(sequences, str):
        return sequences if sequences.endswith("\n") else sequences + "\n"
    return "\n".join(sequences) + "\n"


def analyze_gene(gene_name, species="homo_sapiens", output_prefix=None):
    """
    Perform comprehensive analysis of a gene.

    Args:
        gene_name: Gene symbol to analyze
        species: Species name (default: homo_sapiens)
        output_prefix: Prefix for output files (default: gene_name)
    """
    if output_prefix is None:
        output_prefix = gene_name.lower()

    print(f"Analyzing gene: {gene_name}")
    print("=" * 60)

    # Step 1: Search for the gene
    print("\n1. Searching for gene...")
    # search is a substring/description search, not an exact symbol resolver.
    search_results = gget.search([gene_name], species=species)

    if search_results is None or search_results.empty:
        print(f"Error: Gene '{gene_name}' not found in {species}")
        return False

    search_results = search_results.loc[
        search_results["gene_name"].eq(gene_name)
    ].drop_duplicates("ensembl_id")
    if len(search_results) != 1:
        print(f"Error: Expected one exact symbol match for '{gene_name}'; found {len(search_results)}")
        return False

    gene_id = search_results["ensembl_id"].iloc[0]
    print(f"   Found: {gene_id}")
    print(f"   Description: {search_results['ensembl_description'].iloc[0]}")

    # Step 2: Get detailed information
    print("\n2. Getting detailed information...")
    gene_info = gget.info([gene_id], pdb=True)
    if gene_info is None or gene_info.empty:
        print(f"Error: No annotation returned for {gene_id}")
        return False
    gene_info.to_csv(f"{output_prefix}_info.csv", index=True, index_label="query_ensembl_id")
    print(f"   Saved to: {output_prefix}_info.csv")

    if "uniprot_id" in gene_info.columns and gene_info["uniprot_id"].iloc[0]:
        print(f"   UniProt ID: {gene_info['uniprot_id'].iloc[0]}")
    if "pdb_id" in gene_info.columns and gene_info["pdb_id"].iloc[0]:
        print(f"   PDB IDs: {gene_info['pdb_id'].iloc[0]}")

    # Step 3: Get sequences
    print("\n3. Retrieving sequences...")
    nucleotide_seq = gget.seq([gene_id])
    protein_seq = gget.seq([gene_id], translate=True)
    if not nucleotide_seq or not protein_seq:
        print("Error: Required sequence retrieval failed; no empty FASTA files written")
        return False

    with open(f"{output_prefix}_nucleotide.fasta", "w") as f:
        f.write(fasta_text(nucleotide_seq))
    print(f"   Nucleotide sequence saved to: {output_prefix}_nucleotide.fasta")

    with open(f"{output_prefix}_protein.fasta", "w") as f:
        f.write(fasta_text(protein_seq))
    print(f"   Protein sequence saved to: {output_prefix}_protein.fasta")

    archs_species = {"human": "human", "homo_sapiens": "human",
                    "mouse": "mouse", "mus_musculus": "mouse"}.get(species)

    # Step 4: Get tissue expression
    print("\n4. Getting tissue expression...")
    try:
        if archs_species is None:
            raise ValueError("ARCHS4 tissue mode supports only human and mouse")
        tissue_expr = gget.archs4(gene_name, which="tissue", species=archs_species)
        tissue_expr.to_csv(f"{output_prefix}_tissue_expression.csv", index=False)
        print(f"   Saved to: {output_prefix}_tissue_expression.csv")

        # Show top tissues
        top_tissues = tissue_expr.nlargest(5, "median")
        print("\n   Top expressing tissues:")
        for _, row in top_tissues.iterrows():
            print(f"     {row['id']}: median = {row['median']:.2f}")
    except Exception as e:
        print(f"   Warning: Could not retrieve ARCHS4 data: {e}")

    # Step 5: Find correlated genes
    print("\n5. Finding correlated genes...")
    try:
        if archs_species != "human":
            raise ValueError("ARCHS4 correlation mode uses human data")
        correlated = gget.archs4(gene_name, which="correlation")
        correlated.to_csv(f"{output_prefix}_correlated_genes.csv", index=False)
        print(f"   Saved to: {output_prefix}_correlated_genes.csv")

        # Show top correlated
        print("\n   Top 10 correlated genes:")
        for _, row in correlated.head(10).iterrows():
            print(f"     {row['gene_symbol']}: r = {row['pearson_correlation']:.3f}")
    except Exception as e:
        print(f"   Warning: Could not retrieve correlation data: {e}")

    # Step 6: Get disease associations
    print("\n6. Getting disease associations...")
    try:
        if archs_species != "human":
            raise ValueError("Open Targets requires a human Ensembl gene ID")
        diseases = gget.opentargets(gene_id, resource="diseases", limit=10)
        diseases.to_csv(f"{output_prefix}_diseases.csv", index=False)
        print(f"   Saved to: {output_prefix}_diseases.csv")

        print("\n   Top 5 disease associations:")
        for _, row in diseases.head(5).iterrows():
            print(f"     {row['disease.name']}: score = {row['score']:.3f}")
    except Exception as e:
        print(f"   Warning: Could not retrieve disease data: {e}")

    # Step 7: Get drug associations
    print("\n7. Getting drug associations...")
    try:
        if archs_species != "human":
            raise ValueError("Open Targets requires a human Ensembl gene ID")
        drugs = gget.opentargets(gene_id, resource="drugs", limit=10)
        if len(drugs) > 0:
            drugs.to_csv(f"{output_prefix}_drugs.csv", index=False)
            print(f"   Saved to: {output_prefix}_drugs.csv")
            print(f"\n   Found {len(drugs)} drug associations")
        else:
            print("   No drug associations found")
    except Exception as e:
        print(f"   Warning: Could not retrieve drug data: {e}")

    print("\n" + "=" * 60)
    print("Analysis complete!")
    print(f"\nOutput files (prefix: {output_prefix}):")
    print(f"  - {output_prefix}_info.csv")
    print(f"  - {output_prefix}_nucleotide.fasta")
    print(f"  - {output_prefix}_protein.fasta")
    print(f"  - {output_prefix}_tissue_expression.csv")
    print(f"  - {output_prefix}_correlated_genes.csv")
    print(f"  - {output_prefix}_diseases.csv")
    print(f"  - {output_prefix}_drugs.csv (if available)")

    return True


def main():
    parser = argparse.ArgumentParser(
        description="Perform comprehensive analysis of a gene using gget"
    )
    parser.add_argument("gene", help="Gene symbol to analyze")
    parser.add_argument(
        "-s",
        "--species",
        default="homo_sapiens",
        help="Species (default: homo_sapiens)",
    )
    parser.add_argument(
        "-o", "--output", help="Output prefix for files (default: gene name)"
    )

    args = parser.parse_args()

    try:
        success = analyze_gene(args.gene, args.species, args.output)
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

````
