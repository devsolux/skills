---
name: bioinformatics-bulk-rnaseq
description: "Prepares bulk RNA-seq FASTQ, Salmon, STAR or featureCounts output for gene-level differential expression. Covers nf-core/rnaseq and standalone quantification, biological replication, strandedness, reference provenance, validated count assembly and a PyDESeq2 handoff. Use for FASTQ-to-counts analysis, nf-core/rnaseq configuration, STAR/Salmon quantification, or building a counts matrix for DESeq2. For single-cell data use scanpy; for statistical fitting alone use pydeseq2."
relations: "bioinformatics-deeptools, bioinformatics-pydeseq2, bioinformatics-scanpy, data-science-statistical-analysis, systems-biology-pathway-enrichment"
metadata:
  category: "bioinformatics"
  display-name: "Bulk RNA-seq"
  source-file: "bioinformatics/bioinformatics-bulk-rnaseq.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Prepares bulk RNA-seq FASTQ, Salmon, STAR or featureCounts output for gene-level differential expression."
---

# Bulk RNA-seq

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-bulk-rnaseq --output /tmp/bioinformatics-bulk-rnaseq-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

This skill prepares bulk RNA-seq reads and quantification output for a reproducible gene-level comparison. It owns sample validation, reads-to-counts recipes, and the count/metadata handoff; downstream statistical fitting and enrichment remain in their specialist skills.

"Defensible" means three things, applied throughout:
- **Reproducible** — pinned pipeline/tool versions, containers where possible, recorded parameters, fixed random seeds.
- **Quality-gated** — QC is inspected and acted on before, during, and after quantification, not skipped.
- **Statistically sound** — adequate replication, a design that matches the biology, counts handled correctly, and FDR-controlled testing.

The pipeline is: **FastQC/trim → align/quant (STAR/Salmon) → counts → DE (pydeseq2) → enrichment (pathway-enrichment) → figures**.

## When to Use This Skill

Use this skill when the user wants to:
- Go from FASTQ files (or a sequencing run) to differentially expressed genes and pathways.
- Run or configure `nf-core/rnaseq`, or align/quantify with STAR, Salmon, or featureCounts.
- Turn Salmon/STAR/featureCounts output into a counts matrix ready for DESeq2/PyDESeq2.
- Design or sanity-check a bulk RNA-seq experiment (replicates, batch, strandedness) before committing compute.
- Scope an end-to-end RNA-seq analysis and decide which tools and skills to chain.

This is **bulk** RNA-seq (samples = biological specimens). For single-cell/nuclei data use `scanpy`; for the DE statistics alone use `pydeseq2`; for enrichment alone use `pathway-enrichment`.

## The Pipeline at a Glance

```mermaid
flowchart TD
    fastq["Raw FASTQ + samplesheet"] --> qc["FastQC + MultiQC"]
    qc --> trim["Trim: fastp / Trim Galore"]
    trim --> align["Align + quant: STAR and/or Salmon"]
    align --> counts["Gene-level counts matrix"]
    counts --> de["Differential expression"]
    de --> enrich["Pathway / GSEA enrichment"]
    de --> fig["Figures"]
    enrich --> fig
    nfcore["nf-core/rnaseq via nextflow skill"] -.->|"path A"| align
    manual["Standalone recipes (this skill)"] -.->|"path B"| align
    bridge["build_counts_matrix.py (this skill)"] -.-> counts
    pydeseq2skill["pydeseq2 skill"] -.-> de
    pwskill["pathway-enrichment skill"] -.-> enrich
    vizskill["scientific-visualization skill"] -.-> fig
```

## Two Upstream Paths — Pick One

The reads → counts stage can be run two ways. Both produce gene-level counts,
but STAR/featureCounts and Salmon/tximport do not generally give identical or
interchangeable values: assignment rules, multimapping, and effective-length
corrections differ. Choose one quantification route for the entire comparison.

| Use **Path A — `nf-core/rnaseq`** when… | Use **Path B — standalone tools** when… |
|------------------------------------------|------------------------------------------|
| You want the field-standard, audited, citable pipeline with one command | You have a few samples and want to learn/inspect each step |
| Many samples, or you'll scale to HPC/cloud | No Nextflow/containers available, or a constrained environment |
| Reproducibility and a full MultiQC report matter most | You need a non-standard step the pipeline doesn't expose |
| → Drive it through the **`nextflow`** skill | → Follow `references/upstream-manual.md` |

When unsure, prefer **Path A**: `nf-core/rnaseq` already wires together FastQC → trimming → STAR/Salmon → quantification → tximport → MultiQC with sensible, reviewed defaults, which is the most defensible option. Path B exists for transparency and constrained setups.

Both paths converge on a **gene-level counts matrix**. Preserve whether counts are
raw or length-scaled, the transcript-to-gene mapping release, and any offsets.
Length-scaled counts must not receive a second transcript-length correction.

## Setup

```bash
# This skill's glue (bridge + handoffs) — Python
uv pip install "pytximport==0.13.0" pandas numpy

# Downstream skills install their own deps:
#   pydeseq2 skill           -> uv pip install pydeseq2
#   pathway-enrichment skill -> uv pip install gseapy gprofiler-official

# Path A (nf-core): only Nextflow + a container engine are needed — see the `nextflow` skill.

# Path B (standalone tools): install via bioconda. Pin versions for reproducibility.
conda create -n rnaseq -c conda-forge -c bioconda --strict-channel-priority \
  fastqc fastp trim-galore "star=2.7.11b" "salmon=2.8.0" subread multiqc
```

Reviewed against nf-core/rnaseq 3.27.0, STAR 2.7.11b documentation, Salmon 2.8.0,
pytximport 0.13.0 and PyDESeq2 0.5.4. The bundled Python bridge and a tiny Salmon
index/quant run were executed; the full Nextflow/STAR/trimming recipes are illustrative,
not an end-to-end validation. Salmon 2.x cannot read older C++ indexes: rebuild them.
The bridge's length-scaled Salmon route is for full-length bulk RNA-seq; 3′ counting
assays need original counts without transcript-length correction.

Record the exact versions you use (pipeline revision, tool versions, reference genome + annotation release) — they belong in the methods section and make the analysis reproducible.

Version 2.0 makes STAR strandedness explicit and rejects ambiguous samples, gene sets,
transcript mappings and fractional featureCounts data that older bridge versions accepted.

## Quick Start

### Path A — nf-core/rnaseq (recommended)

```bash
# 0. Validate the samplesheet first (catches the most common failures early)
python scripts/validate_samplesheet.py --samplesheet samplesheet.csv --nfcore

# 1. Smoke-test the environment with tiny bundled data
nextflow run nf-core/rnaseq -r 3.27.0 -profile test,docker --outdir test_results

# 2. Real run: pin the revision, pick an aligner, pass a samplesheet + reference
nextflow run nf-core/rnaseq -r 3.27.0 \
  -profile docker \
  --input samplesheet.csv \
  --genome GRCh38 \
  --aligner star_salmon \
  --outdir results \
  -resume
```

`nf-core/rnaseq` runs tximport internally, so gene counts come out **already merged** — no bridge script needed. Use `results/star_salmon/salmon.merged.gene_counts_length_scaled.tsv` for DE. Samplesheet format, aligner choice, and outputs: `references/upstream-nfcore.md`. For engine/HPC/cloud/container detail, use the **`nextflow`** skill.

### Path B — standalone STAR/Salmon (abbreviated)

```bash
mkdir -p qc/
fastqc -o qc/ reads/*.fastq.gz                      # 1. QC raw reads
fastp -i s1_R1.fq.gz -I s1_R2.fq.gz \
      -o s1_R1.trim.fq.gz -O s1_R2.trim.fq.gz \
      --thread 4 -j s1.fastp.json                   # 2. Trim adapters/low-quality
salmon quant -i salmon_index -l A \
      -1 s1_R1.trim.fq.gz -2 s1_R2.trim.fq.gz \
      --gcBias --seqBias -p 8 -o quant/s1            # 3. Quantify (per sample)
```

Full recipes (FastQC, fastp/Trim Galore, STAR index+align+`--quantMode GeneCounts`, Salmon decoy-aware index, featureCounts, strandedness): `references/upstream-manual.md`.

### Counts → DE → enrichment (both paths)

```bash
# Path B only: assemble a gene x sample counts matrix + metadata template for PyDESeq2
python scripts/build_counts_matrix.py --from salmon \
  --quant-dir quant/ --tx2gene tx2gene.tsv --output-dir counts/

# Then hand off (see the dedicated skills):
#   pydeseq2:           counts.csv + metadata.csv -> DE table (log2FC, padj, stat)
#   pathway-enrichment: rank by `stat` (GSEA) or padj+|LFC| hit list (ORA)
#   scientific-visualization / matplotlib: volcano, MA, heatmap, PCA, enrichment dotplot
```

## Stage-by-Stage Workflow

Work top to bottom. Each stage names the skill or file that owns the detail. Don't skip the design/QC stages — they are where bulk RNA-seq studies most often go wrong.

1. **Design & sample sheet.** Confirm ≥3 biological replicates per group, identify batch/confounders, and choose the comparison(s). Build the samplesheet and validate it with `scripts/validate_samplesheet.py`. Rationale and rules: `references/design-and-qc.md`.
2. **Raw-read QC.** FastQC per file; aggregate with MultiQC. Check per-base quality, adapter content, duplication, and over-representation. Thresholds: `references/design-and-qc.md`.
3. **Trimming.** Remove adapters and low-quality tails (via `fastp` or `Trim Galore`). Re-run FastQC to confirm. Recipes: `references/upstream-manual.md` (Path A does this for you).
4. **Align / quantify.** STAR (genome alignment + `--quantMode GeneCounts`) and/or Salmon (decoy-aware selective alignment). Determine strandedness — the wrong convention can silently discard most assigned reads. Detail: `references/upstream-manual.md`; pipeline params: `references/upstream-nfcore.md`.
5. **Build the counts matrix.** Turn quant output into a gene × sample integer matrix and a metadata template (`scripts/build_counts_matrix.py`). The estimated-count and gene-ID-mapping nuances live in `references/counts-and-handoff.md`.
6. **Differential expression → `pydeseq2` skill.** Load `counts.csv` + `metadata.csv`, set the design (e.g. `~batch + condition`), check full rank and residual degrees of freedom, fit, and test an explicit contrast (e.g. treated versus control) with FDR control. Inspect the PCA and p-value histogram as QC.
7. **Enrichment → `pathway-enrichment` skill.** For GSEA, rank the *full* gene list by the DESeq2 `stat`; for ORA, pass the thresholded hit list (padj < 0.05, optionally |log2FC| > 1). Match identifiers to the selected library; retain an auditable mapping and an assay-specific ORA background.
8. **Figures → `scientific-visualization` skill.** Volcano, MA, sample-distance heatmap, PCA, and enrichment dotplots, plus the MultiQC report for the QC narrative.

## The counts → DE bridge (the key glue)

This is the one stage with no upstream/downstream skill, so this skill owns it. `scripts/build_counts_matrix.py` converts quant output into exactly what `pydeseq2` expects:

- **Salmon** (`--from salmon`): aggregates per-sample `quant.sf` to gene level with `pytximport` using `counts_from_abundance="length_scaled_tpm"` (an offset-free choice for full-length gene-level DE), needs a `tx2gene` map.
- **STAR** (`--from star`): reads each `ReadsPerGene.out.tab`, selecting the column for your `--strandedness` (unstranded/forward/reverse).
- **featureCounts** (`--from featurecounts`): parses the combined `featureCounts` matrix.

It writes `counts.csv` (genes × samples, integers), `counts_provenance.json` (input hashes, import mode and sample order), and `metadata_template.csv` (one row per sample) for you to fill in. **Salmon/RSEM counts are estimates (non-integer); they are rounded to integers** because PyDESeq2 requires integer counts — see `references/counts-and-handoff.md` for why this is acceptable with `length_scaled_tpm` and how it differs from the offset-based DESeq2+tximport route. That reference also covers identifier mapping (when required by the selected enrichment library) and the exact orientation PyDESeq2 wants.

## Common Pitfalls

These cause most wrong or irreproducible bulk RNA-seq results:

1. **Too few replicates.** Plan biological replication from expected variability and effect size; three per group is a starting point, not a power guarantee. Technical lanes do not increase biological sample size.
2. **Confounded batch and condition.** If every treated sample was processed on a different day/lane than controls, the effect is unrecoverable. Randomize, and model known batches (`~batch + condition`). See `references/design-and-qc.md`.
3. **Wrong strandedness.** Choosing the wrong STAR column or featureCounts `-s`/Salmon library type can discard most assigned reads; there is no universal 50% loss. Use Salmon `-l A` or infer strandedness, and verify the assigned-reads fraction.
4. **Feeding TPM/FPKM to DESeq2.** DESeq2 needs raw (or length-scaled) **counts**, never TPM/FPKM/normalized values. The bridge handles this.
5. **Non-integer counts.** The bridge rounds length-scaled Salmon estimates only; it rejects fractional featureCounts values rather than truncating them. Its Salmon route is for full-length assays, not 3′ tag counts.
6. **Gene-ID mismatch into enrichment.** Match gene IDs to the selected organism and gene-set release. Many GMT libraries use symbols; g:Profiler can accept Ensembl IDs directly. Do not collapse ambiguous mappings silently.
7. **Skipping post-quant QC.** Always look at the PCA and sample-distance heatmap before trusting DE — they expose swapped labels, outliers, and hidden batches.
8. **Mixing aligners across samples.** Quantify every sample with the same tool, version, reference, and parameters.
9. **Unpinned versions.** "latest" pipelines/genomes make results unreproducible; pin `-r`, tool versions, and the genome/annotation release.

## Integration with Other Skills

- **Upstream execution:** `nextflow` (runs `nf-core/rnaseq`, Path A; HPC/cloud/containers).
- **Reference data / gene IDs:** `gget` (`gget ref` for genome+GTF, `gget info`/`gget search` for ID mapping), `database-lookup` (Ensembl/NCBI), `biopython`/`pysam` (FASTA/BAM handling).
- **Differential expression:** `pydeseq2` (the DE engine this skill hands counts to).
- **Enrichment:** `pathway-enrichment` (ORA + GSEA; its `scripts/run_enrichment.py` reads a DESeq2 results CSV directly).
- **Figures & reporting:** `scientific-visualization`, `matplotlib`, `seaborn`; `scientific-writing` for the methods/results narrative.
- **Related but distinct:** `scanpy` (single-cell), `statistical-analysis` (multiple-testing depth).

## Reference Files

Read the relevant file when you need depth — each is self-contained:

- `references/upstream-nfcore.md` — Path A: samplesheet format, `--aligner`/`--pseudo_aligner` choice, key params, the `salmon.merged.gene_counts*.tsv` outputs, MultiQC, and what to hand to `pydeseq2`.
- `references/upstream-manual.md` — Path B: FastQC, fastp/Trim Galore, STAR genome index + alignment + `--quantMode GeneCounts`, Salmon decoy-aware index + `quant`, featureCounts, and how to determine strandedness.
- `references/counts-and-handoff.md` — turning quant output into PyDESeq2-ready `counts.csv`/`metadata.csv` (pytximport, STAR column selection, featureCounts), the integer/estimated-count nuance, Ensembl→symbol mapping, and the DE→enrichment rank/hit-list recipe.
- `references/design-and-qc.md` — experimental design (replication, batch, confounding, design formulas) and QC-metric interpretation (mapping rate, duplication, rRNA, complexity, PCA/outliers) — the defensible-pipeline backbone.

## Resources

- nf-core/rnaseq: https://nf-co.re/rnaseq · STAR: https://github.com/alexdobin/STAR · Salmon: https://combine-lab.github.io/salmon/
- fastp: https://github.com/OpenGene/fastp · Trim Galore: https://github.com/FelixKrueger/TrimGalore · MultiQC: https://multiqc.info
- pytximport: https://pytximport.complextissue.com · featureCounts (Subread): https://subread.sourceforge.net
- Method background: Love et al. 2014 (DESeq2) DOI 10.1186/s13059-014-0550-8 · Soneson et al. 2015 (tximport) DOI 10.12688/f1000research.7563.2


## Runtime notes

### Environment and dependencies

Requires Python 3.11+ with pandas and numpy; Salmon import also needs pytximport. Read processing needs Nextflow with containers or standalone bioinformatics tools. Network access is needed for installation and reference downloads.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/counts-and-handoff.md`](#resource-4172918ab29a6087)
- [`references/design-and-qc.md`](#resource-70eb93df16dfc6f5)
- [`references/upstream-manual.md`](#resource-1f85fe68a3f76e96)
- [`references/upstream-nfcore.md`](#resource-0195ea317d34743a)
- [`scripts/_tabular.py`](#resource-aec0010bc1175025)
- [`scripts/build_counts_matrix.py`](#resource-cac8877746cc799c)
- [`scripts/validate_samplesheet.py`](#resource-5cf36de37e8b0783)

<a id="resource-4172918ab29a6087"></a>

### `references/counts-and-handoff.md`

<!-- embedded-resource: {"path":"references/counts-and-handoff.md","encoding":"utf-8","bytes":8483,"sha256":"1e2583f8a8906e6e7739f71ebe2486b4c2e0e89718bc7dfdf51875e6bab79d39"} -->
````markdown
# Counts assembly and handoff to DE + enrichment

The bundled bridge writes `counts.csv` (genes × samples, integer counts),
`metadata_template.csv` (fill in biological design, then save as `metadata.csv`),
and `counts_provenance.json` (input SHA-256 hashes, sample order, import settings).
Keep quantifier logs, tool versions, reference/annotation release and hashes alongside
these files; the sidecar cannot recover provenance absent from the quantification files.

## Choose the count model before import

- Full-length Salmon: aggregate transcripts with `counts_from_abundance="length_scaled_tpm"`,
  then round once for PyDESeq2. No additional transcript-length offset is applied.
- Alternative R workflow: raw estimated counts plus effective lengths through
  `tximport` → `DESeqDataSetFromTximport`. That function also handles bias-corrected
  counts without adding a second length correction. Neither route is universally superior.
- **3′ tagged/counting assays:** do not length-correct; use original counts with an
  assay-appropriate workflow. The bundled Salmon bridge targets full-length bulk data.
- Never submit TPM, FPKM, log counts, VST values, or batch-corrected expression to the
  negative-binomial count model. Library-size normalization is performed by the DE engine.

PyDESeq2 0.5.4 requires non-negative integer counts and has no tximport
average-transcript-length-offset input. Rounding an appropriate estimated-count
matrix is an import step, not a way to turn arbitrary normalized expression into counts.

## Salmon → gene counts (pytximport 0.13.0)

The preferred transcript-to-gene map comes from the exact GTF used to build the
quantification reference. This offline example replaces platform-specific awk syntax:

```python
from pytximport.utils import create_transcript_gene_map_from_annotation

mapping = create_transcript_gene_map_from_annotation(
    "annotation.gtf", source_field="transcript_id", target_field="gene_id",
)
mapping.to_csv("tx2gene.tsv", sep="\t", index=False)
```

A live `create_transcript_gene_map(species="human")` query is not a substitute for
matching the reference release. The helper supports human/mouse and an Ensembl
archive `host`, but no live BioMart query was exercised in this review.

For illustration, the underlying import API is:

```python
from pytximport import tximport

txi = tximport(
    ["quant/s1/quant.sf", "quant/s2/quant.sf"],
    data_type="salmon",
    transcript_gene_map="tx2gene.tsv",
    counts_from_abundance="length_scaled_tpm",
    ignore_transcript_version=False,
    ignore_after_bar=False,
    output_type="anndata",
    return_data=True,
)
counts = txi.to_df().T.round().astype("int64")  # genes × samples
```

Use the bundled CLI for preflight checks, deterministic sample naming and provenance:

```bash
python scripts/build_counts_matrix.py --from salmon \
  --quant-dir quant/ --tx2gene tx2gene.tsv --output-dir counts/
```

The bundled import first aggregates transcript counts, abundances and effective lengths
to genes, then applies gene-level length scaling, then rounds once. Scaling individual
transcripts before aggregation is a different calculation.

It requires unique transcript IDs and the same transcript IDs/order across quant files,
checks every quantified transcript has a map entry, and rejects ambiguous mappings.
If the same release puts transcript versions in the FASTA but not the GTF identifiers,
inspect the mismatch and use `--ignore-transcript-version` explicitly. It strips only
terminal `.N` suffixes and rejects collisions; it does not fix a mismatched annotation.
For GENCODE bar-delimited names, build the Salmon index with `--gencode`.

On nf-core 3.27.0, preserve `*.merged.tx2gene_augmented.tsv`, the mapping actually
used for import. Self-mapped orphan transcripts remain transcript identifiers and
need review before interpreting rows as genes. The local bridge deliberately stops
on missing mappings instead of silently dropping or self-mapping them.

## STAR and featureCounts

STAR `ReadsPerGene.out.tab` starts with four summary rows, then gene ID and three
count columns. The CLI requires a verified `--strandedness`: `unstranded`, `forward`,
or `reverse` selects zero-based column 1, 2, or 3. Gene sets must agree across samples;
a missing row is not evidence for zero expression. Do not mix annotations or silently
merge duplicate sample names after filename cleanup.

featureCounts starts with a command comment followed by `Geneid, Chr, Start, End,
Strand, Length` and one column per BAM. The bridge accepts non-negative integer
counts, rejects duplicate sample/gene IDs, and rejects fractional output from
`--fraction` instead of truncating it. Preserve whether paired reads were counted
as fragments (`-p --countReadPairs`). Neither importer infers experimental design.

Raw duplicate column labels are rejected before pandas can rename them, including
Salmon tables, transcript maps, featureCounts, samplesheets and metadata. Resolve
the ambiguity in the source instead of choosing one renamed column.

All-zero genes are removed during export. Samples with no counts stop the export.

## Orientation, metadata, design and contrast

PyDESeq2 consumes **samples × genes**. Transpose exactly once and reorder metadata
by sample ID, never by its incidental row position:

```python
import pandas as pd
from pydeseq2.dds import DeseqDataSet
from pydeseq2.ds import DeseqStats

counts = pd.read_csv("counts.csv", index_col=0).T
metadata = pd.read_csv("metadata.csv", index_col=0)
assert counts.index.is_unique and counts.columns.is_unique and metadata.index.is_unique
assert set(metadata.index) == set(counts.index)
metadata = metadata.loc[counts.index]
assert metadata["condition"].notna().all()
assert not metadata["condition"].isin(["", "CHANGE_ME"]).any()

# Include batch only when recorded, non-missing and estimable.
dds = DeseqDataSet(counts=counts, metadata=metadata, design="~condition", n_cpus=1)
dds.deseq2()
stats = DeseqStats(dds, contrast=["condition", "treated", "control"], alpha=0.05, n_cpus=1)
stats.summary()
stats.results_df.to_csv("deseq2_results.csv")
```

The positive log2 fold change above means **treated / control**. For paired samples,
consider `~subject + condition`; for a measured crossed batch, `~batch + condition`.
Check full matrix rank and positive residual degrees of freedom before fitting.
Interactions change the meaning of main effects; use explicit simple effects or a
proper numeric contrast, with the downstream skill. Technical lanes are not replicates.

The current Python APIs and an explicit contrast were exercised on small synthetic
data; the example paths and biological labels must be replaced for a real study.

## DE → enrichment

- Preranked GSEA uses all eligible tested genes with finite signed Wald statistics,
  not only significant genes. Resolve duplicate mapped identifiers before ranking;
  record any policy for one-to-many or many-to-one mappings and tied scores.
- ORA uses a prespecified hit rule (for example `padj < 0.05`), separate up/down lists
  when relevant, and the tested, detectable, mapped gene universe as background.
- Use IDs accepted by the chosen organism/library release. Many GMT/Enrichr libraries
  use symbols; g:Profiler also accepts Ensembl IDs. Do not force human capitalization
  onto another species. Retain Ensembl IDs through DE and map only enrichment inputs.

Illustrative handoffs (network enrichment was not executed in this review):

```bash
python ../pathway-enrichment/scripts/run_enrichment.py gsea \
  --deseq2 deseq2_results.csv --organism human --outdir enrichment/ --seed 123

python ../pathway-enrichment/scripts/run_enrichment.py ora \
  --genes sig_symbols.txt --background tested_symbols.txt \
  --organism human --outdir enrichment/
```

## Official sources reviewed

- [pytximport API](https://pytximport.complextissue.com/en/stable/autoapi/pytximport/index.html)
  and [GTF helper](https://pytximport.complextissue.com/en/stable/autoapi/pytximport/utils/index.html).
- [tximport count/offset choices and 3′ caveat](https://bioconductor.org/packages/release/bioc/vignettes/tximport/inst/doc/tximport.html).
- [PyDESeq2 0.5.4 dataset](https://pydeseq2.readthedocs.io/en/stable/api/docstrings/pydeseq2.dds.DeseqDataSet.html)
  and [contrast API](https://pydeseq2.readthedocs.io/en/stable/api/docstrings/pydeseq2.ds.DeseqStats.html).
- [nf-core/rnaseq 3.27.0 output contract](https://nf-co.re/rnaseq/3.27.0/docs/output).

````

<a id="resource-70eb93df16dfc6f5"></a>

### `references/design-and-qc.md`

<!-- embedded-resource: {"path":"references/design-and-qc.md","encoding":"utf-8","bytes":6388,"sha256":"fd416ee212c785b6ab5e242000e651780ba9a268869b1c82624474b5a6e1c236"} -->
````markdown
# Experimental design and QC

The statistics downstream are only as good as the design and the QC gates. Decide design **before** sequencing; apply QC **before, during, and after** quantification. This is what makes a bulk RNA-seq result defensible.

## Experimental design

### Replication
- Use **biological** replicates (independent samples), not technical (same library re-sequenced). Technical replicates measure machine noise, not biological variability, and don't license generalization.
- **≥3 per group is a planning starting point**, not a power guarantee; choose sample size from expected dispersion, effect sizes and the intended contrast. Two per group can be fitted but give fragile inference. The bundled validator uses a conservative policy of at least two per group and recommends three; this is not a universal DESeq2 mathematical requirement.
- Once adequate depth is reached, biological replication often adds more power than deeper sequencing. Evaluate the tradeoff for the assay and target genes.

### Depth, length, layout
- ~20–30M mapped reads/sample is a rough planning example for many mammalian gene-level studies, not a QC cutoff. Push higher (50M+) for lowly expressed genes, novel transcripts, or isoform-level work.
- Paired-end and longer reads help mapping/isoforms but aren't required for gene-level DE; single-end is fine if that's what you have.
- Keep layout, read length, kit, and depth **consistent across all samples** in a comparison.

### Avoid confounding (the design killer)
- A **batch** is anything technical that varies across samples: processing day, sequencing lane/flowcell, kit lot, operator, RNA extraction round.
- If a batch is perfectly aligned with your condition (all treated processed Monday, all controls Tuesday), the biological effect is **mathematically unrecoverable**. No analysis fixes this.
- Defenses: **randomize** sample-to-batch assignment, and **balance** so every batch contains every condition. Record all batch variables in the metadata.

### Design formulas (hand to PyDESeq2)
- A conventional additive design is: `~batch + condition`.
- Continuous covariate: `~age + condition` (ensure it's numeric).
- Interaction (does the treatment effect differ by genotype?): `~genotype + condition + genotype:condition`.
- The design matrix must be **full rank** with positive residual degrees of freedom. A crosstab is an initial diagnostic, not proof of estimability; check the complete encoded matrix including subjects, interactions and covariates. Do not discard a confounded batch and then claim an isolated treatment effect. Set reference levels and an explicit contrast: column order alone does not specify the scientific comparison.

## QC gates

The ranges below are investigation triggers, not universal pass/fail limits. Interpret them
against organism, library protocol, RNA integrity, reference and study-wide distributions.

### Raw-read QC (FastQC / MultiQC)
- **Per-base quality** — bulk of bases ≥ Q30; some drop at read ends is normal (trimming/soft-clipping handles it).
- **Adapter content** — flagged adapters → trim (Path B step 2; Path A does it automatically).
- **Over-represented sequences** — adapters, rRNA, or highly expressed transcripts. Persistent rRNA suggests poor depletion.
- **GC content** — a bimodal/odd distribution can indicate contamination.
- **Sequence duplication** — high duplication is *expected* in RNA-seq (highly expressed genes); see below.

### Alignment / quantification QC
- **STAR uniquely-mapped %** — typically >70–80% for a good library/reference. Low → wrong/old reference, contamination, or degraded RNA.
- **Salmon mapping rate** (`logs/salmon_quant.log`) — usually >70%. Low → investigate reference mismatch, contamination, read quality and library type. Decoys improve assignment specificity and can reduce transcript mapping; their absence is not a simple explanation for a low rate.
- **featureCounts assigned %** — low "assigned" with high "unassigned_NoFeatures" often means **wrong strandedness** (`-s`).
- **rRNA fraction** — high rRNA wastes reads; note it, and consider `--remove_ribo_rna` on Path A.
- Verify **strandedness** matches across tools (see `upstream-manual.md`).

### Don't deduplicate for standard DE
PCR/optical duplicates look alarming but in RNA-seq mostly reflect genuine high expression. Standard gene-level DE (DESeq2) does **not** remove duplicates. Only consider dedup with UMIs (use the UMI, not coordinate dedup).

### Post-quantification QC (before trusting DE)
Always do this on the counts, ideally on variance-stabilized/log values:
- **PCA** — do biological replicates cluster? Does the main axis separate your condition, or a batch? A technical batch dominating PC1 warrants checking design and data quality; include it only when estimable and scientifically justified. An obvious outlier may be a swap/failure.
- **Sample-distance heatmap / hierarchical clustering** — confirms grouping and exposes mislabeled or swapped samples.
- If a batch clearly structures the data, add it to the design (`~batch + condition`); if it's unknown, consider surrogate-variable / RUV approaches (out of scope here — note it).

### After DE: p-value histogram
- Under a calibrated continuous null, null p-values are uniform; real signal may add a peak near zero. Discrete low-count tests and filtering can change the appearance, so interpret the histogram with model diagnostics.
- A peak near one or a U-shape is not by itself proof of a broken design. Inspect count distributions, outliers, filtering and covariates. Do not tune the model or exclude samples simply to obtain the desired histogram or more discoveries.

## Quick gate checklist

```
[ ] >=3 biological replicates per group
[ ] batch recorded and NOT confounded with condition
[ ] raw FastQC reviewed; adapters trimmed
[ ] mapping/assignment rate acceptable; strandedness verified
[ ] PCA + sample-distance heatmap inspected; outliers/swaps resolved
[ ] design full-rank, residual degrees of freedom positive, contrast explicit
[ ] p-value histogram sane after DE
[ ] versions pinned (pipeline -r, tools, genome+annotation release)
```

Official statistical reference: [DESeq2 vignette](https://bioconductor.org/packages/release/bioc/vignettes/DESeq2/inst/doc/DESeq2.html), including design rank, contrasts and transformed-count QC.

````

<a id="resource-1f85fe68a3f76e96"></a>

### `references/upstream-manual.md`

<!-- embedded-resource: {"path":"references/upstream-manual.md","encoding":"utf-8","bytes":7119,"sha256":"02b53631e73c916889e34c80392d85687dd60c93bc143385071970dd6e83d9aa"} -->
````markdown
# Path B — Standalone tools (reads → quant)

Run each stage yourself when you want transparency, have only a few samples, or can't use Nextflow/containers. Do not assume numerical equivalence to Path A: inspect all assignment, filtering and quantification options. Quantify **every sample identically**.

Install (bioconda): `conda create -n rnaseq -c conda-forge -c bioconda --strict-channel-priority fastqc fastp trim-galore "star=2.7.11b" "salmon=2.8.0" subread multiqc rseqc`.

These commands are illustrative except for the Salmon 2.8.0 index/quant flags,
which were exercised on a tiny synthetic paired-end fixture. Pin the solved environment.
Salmon 2.x uses a different index format from C++ Salmon <=1.12.0; rebuild indexes
and use the same binary/reference for every sample. See the [current migration guide](https://github.com/COMBINE-lab/salmon/blob/v2.8.0/MIGRATION.md).

## 0. Reference data

You need, for your organism and a **pinned** annotation release:
- genome FASTA (`genome.fa`) and matching annotation GTF (`annotation.gtf`) — for STAR/featureCounts.
- transcriptome FASTA (`transcripts.fa`, cDNA) — for Salmon.

Fetch genome, transcript FASTA and GTF from one explicit Ensembl/GENCODE release (or use the `gget` skill to locate that release). Keep genome and GTF from the **same** release.

## 1. QC raw reads — FastQC

```bash
mkdir -p qc/raw
fastqc -t 8 -o qc/raw reads/*.fastq.gz
```

Inspect per-base quality, adapter content, duplication, and over-represented sequences. Interpretation/thresholds: `design-and-qc.md`.

## 2. Trim — fastp (recommended) or Trim Galore

`fastp` is fast and emits a JSON/HTML report MultiQC understands:

```bash
mkdir -p trimmed
fastp \
  -i reads/s1_R1.fastq.gz -I reads/s1_R2.fastq.gz \
  -o trimmed/s1_R1.fq.gz  -O trimmed/s1_R2.fq.gz \
  --detect_adapter_for_pe --qualified_quality_phred 20 --length_required 36 \
  --thread 4 --json qc/s1.fastp.json --html qc/s1.fastp.html
```

Trim Galore (wraps Cutadapt + FastQC; auto-detects adapters):

```bash
trim_galore --paired --cores 4 --fastqc -o trimmed reads/s1_R1.fastq.gz reads/s1_R2.fastq.gz
```

Aggressive quality trimming is usually unnecessary for modern data and for STAR (which soft-clips); adapter removal is the main goal. Re-run FastQC on trimmed reads to confirm.

## 3a. STAR — genome alignment + gene counts

Build the index once per genome+annotation+read-length. `--sjdbOverhang` = read length − 1 (100 is a safe default). Human needs ~30 GB RAM.

```bash
mkdir -p star_index
STAR --runMode genomeGenerate --runThreadN 12 \
  --genomeDir star_index \
  --genomeFastaFiles genome.fa \
  --sjdbGTFfile annotation.gtf \
  --sjdbOverhang 100
```

Align each sample, asking STAR to also count reads per gene:

```bash
mkdir -p star
STAR --runThreadN 12 --genomeDir star_index \
  --readFilesIn trimmed/s1_R1.fq.gz trimmed/s1_R2.fq.gz --readFilesCommand gunzip -c \
  --outSAMtype BAM SortedByCoordinate \
  --quantMode GeneCounts \
  --outFileNamePrefix star/s1.
```

`--quantMode GeneCounts` writes `s1.ReadsPerGene.out.tab` (4 columns, see strandedness below). The sorted BAM is useful for QC (RSeQC, IGV) and for featureCounts.

## 3b. Salmon — decoy-aware selective alignment

Build a **decoy-aware** index (genome as decoy) so reads from unannotated/genomic regions don't get miscounted against transcripts:

```bash
# 1. Decoys = all genome sequence names; gentrome = transcriptome THEN genome (order matters)
rg '^>' genome.fa | sed 's/^>//; s/ .*//' > decoys.txt
cat transcripts.fa genome.fa | gzip > gentrome.fa.gz

# 2. Index (k=31 works for reads >=75 bp; use smaller k for shorter reads)
salmon index -t gentrome.fa.gz -d decoys.txt -i salmon_index -k 31 -p 12
```

Quantify each sample (`-l A` auto-detects library type/strandedness; enable bias correction):

```bash
salmon quant -i salmon_index -l A \
  -1 trimmed/s1_R1.fq.gz -2 trimmed/s1_R2.fq.gz \
  --gcBias --seqBias -p 8 \
  -o quant/s1
```

Selective alignment is the default; `--validateMappings` is an accepted no-op in 2.8.0.
For GENCODE bar-delimited transcript FASTA names, add `--gencode` at indexing so
IDs match the GTF. Record any version stripping separately. Do not use this
length-corrected bridge for 3′ tag assays.

Each `quant/<sample>/quant.sf` is transcript-level; aggregate to gene level with `scripts/build_counts_matrix.py --from salmon` (needs a `tx2gene` map — see `counts-and-handoff.md`). Always check the reported mapping rate (`quant/<sample>/logs/salmon_quant.log`).

## 3c. featureCounts — counts from a STAR BAM (alternative to STAR GeneCounts)

```bash
mkdir -p counts
# Strandedness: 0 unstranded, 1 forward, 2 reverse; verify before choosing.
featureCounts -T 8 -p --countReadPairs \
  -a annotation.gtf -g gene_id \
  -s 2 \
  -o counts/featurecounts.txt \
  star/s1.Aligned.sortedByCoord.out.bam star/s2.Aligned.sortedByCoord.out.bam
```

Pass all sample BAMs at once to get one matrix. Parse it with `scripts/build_counts_matrix.py --from featurecounts`.

## Strandedness — get this right

The wrong setting can discard most assigned reads; there is no fixed loss fraction. Determine it once, then apply consistently:

- **Salmon** `-l A` auto-detects and reports the library type in `quant/<sample>/lib_format_counts.json` (`ISR` = reverse-stranded paired, `ISF` = forward, `IU` = unstranded; `IS` is not a valid unstranded code).
- Or run **RSeQC** `infer_experiment.py -r genes.bed -i s1.bam` on a STAR BAM.

Map the result to each tool:

| Library | Salmon `-l` | featureCounts `-s` | STAR column (in `ReadsPerGene.out.tab`) |
|---------|-------------|--------------------|------------------------------------------|
| Unstranded | `IU` (auto `A`) | `0` | col 2 |
| Forward (e.g. Ligation) | `ISF` (auto `A`) | `1` | col 3 |
| Reverse (e.g. dUTP/TruSeq stranded) | `ISR` (auto `A`) | `2` | col 4 |

Illumina TruSeq Stranded mRNA is **reverse** (`-s 2`, STAR col 4). When in doubt, let Salmon auto-detect and match the others to it.

## 4. Aggregate QC — MultiQC

```bash
multiqc qc/ star/ quant/ counts/ -o qc/multiqc
```

MultiQC collates FastQC, fastp/Trim Galore, STAR, Salmon, and featureCounts logs into one report — your QC narrative for the methods section. Then build the counts matrix (`counts-and-handoff.md`) and hand off to `pydeseq2`.

## Official references reviewed

- [STAR manual](https://github.com/alexdobin/STAR/blob/master/doc/STARmanual.pdf): GeneCounts columns, index and alignment flags.
- [Salmon 2.8.0](https://github.com/COMBINE-lab/salmon/releases/tag/v2.8.0) and its installed CLI help: index/quant flags and migration.
- [featureCounts CLI source](https://github.com/ShiLab-Bioinformatics/subread/blob/master/src/readSummary.c): `-p` declares paired reads; `--countReadPairs` counts fragments. `--fraction` produces fractional counts and is not supported by this bridge.
- [fastp](https://github.com/OpenGene/fastp), [Trim Galore](https://github.com/FelixKrueger/TrimGalore), [FastQC](https://www.bioinformatics.babraham.ac.uk/projects/fastqc/), [MultiQC](https://docs.seqera.io/multiqc/getting_started/running_multiqc/).

````

<a id="resource-0195ea317d34743a"></a>

### `references/upstream-nfcore.md`

<!-- embedded-resource: {"path":"references/upstream-nfcore.md","encoding":"utf-8","bytes":7473,"sha256":"d4c4fc8e8e5d199175af51fa571605179811a92c1e8293687e81c95ebe44001f"} -->
````markdown
# Path A — nf-core/rnaseq

`nf-core/rnaseq` is the field-standard, community-audited pipeline for the reads → counts stage. It chains FastQC → trimming (Trim Galore or fastp) → optional contaminant/rRNA removal → alignment + quantification (STAR+Salmon, STAR+RSEM, or HISAT2) → tximport gene/transcript count merging → extensive QC → MultiQC, with reviewed defaults and per-process containers.

This file covers *how to run it and what comes out*. For the Nextflow engine itself — profiles, executors, containers (Docker/Singularity/Conda/Wave), HPC/cloud, `-resume` caching, offline/`nf-core pipelines download` — use the **`nextflow`** skill. Don't duplicate that here.

Documentation/schema reviewed 2026-09-30; recipes are illustrative, not a full pipeline execution. Current stable revision: **3.27.0** (always pin with `-r`).

## Samplesheet

`nf-core/rnaseq` takes a CSV, not loose files. The first four headers are required in this order; `fastq_2` may be empty for single-end data:

```csv
sample,fastq_1,fastq_2,strandedness
CONTROL_REP1,/data/ctrl1_R1.fastq.gz,/data/ctrl1_R2.fastq.gz,auto
CONTROL_REP2,/data/ctrl2_R1.fastq.gz,/data/ctrl2_R2.fastq.gz,auto
TREATED_REP1,/data/trt1_R1.fastq.gz,/data/trt1_R2.fastq.gz,auto
TREATED_REP2,/data/trt2_R1.fastq.gz,/data/trt2_R2.fastq.gz,auto
```

- **sample** — sample ID. Rows that share a `sample` value are treated as the same sample sequenced over multiple lanes and are merged.
- **fastq_1 / fastq_2** — paths or URLs to gzipped FASTQ. Leave `fastq_2` empty for single-end.
- **strandedness** — `auto` (recommended; the pipeline infers it with Salmon and warns on mismatch), or `forward` / `reverse` / `unstranded` if you know the kit. TruSeq stranded mRNA is typically `reverse`.

Validate before launching: `python scripts/validate_samplesheet.py --samplesheet samplesheet.csv --nfcore`.

## Choosing the aligner / quantifier

Set with `--aligner` (genome alignment) or `--pseudo_aligner` (lightweight). Defaults are well chosen.

| Option | What it does | When |
|--------|--------------|------|
| `--aligner star_salmon` (default) | STAR genome alignment, Salmon quantifies against the transcriptome from the BAM | The standard, defensible default — gives counts **and** a genome BAM for QC/IGV |
| `--aligner star_rsem` | STAR + RSEM | You specifically need RSEM estimates |
| `--aligner bowtie2_salmon` | Bowtie2 transcriptome alignment + Salmon | When that alignment route is required |
| `--aligner hisat2` | HISAT2 alignment (no built-in transcript quant) | Lower memory than STAR |
| `--pseudo_aligner salmon` (+ `--skip_alignment`) | Salmon reads-based selective alignment, no BAM | Fastest/lightest; you don't need a genome BAM |

`star_salmon` is recommended unless you have a specific reason otherwise. You can also add `--pseudo_aligner salmon` alongside an aligner to get both.

## Running

```bash
# Smoke-test first (tiny bundled data; proves the environment works)
nextflow run nf-core/rnaseq -r 3.27.0 -profile test,docker --outdir test_results

# Real run with an iGenomes reference key
nextflow run nf-core/rnaseq -r 3.27.0 \
  -profile docker \
  --input samplesheet.csv \
  --genome GRCh38 \
  --aligner star_salmon \
  --outdir results \
  -resume

# Or supply your own reference explicitly (more reproducible than iGenomes keys)
nextflow run nf-core/rnaseq -r 3.27.0 \
  -profile singularity \
  --input samplesheet.csv \
  --fasta /ref/genome.fa --gtf /ref/annotation.gtf \
  --aligner star_salmon --outdir results -resume
```

Generate a validated, documented command + params file interactively with `nf-core pipelines launch rnaseq` (see the `nextflow` skill).

### Useful parameters

- `--save_reference` — keep the built STAR/Salmon indices so re-runs and other projects don't rebuild them.
- `--trimmer trimgalore|fastp` — trimming tool (default `trimgalore`).
- `--remove_ribo_rna` — sortmerna rRNA depletion (use if libraries weren't poly-A/ribo-depleted, or to quantify rRNA contamination).
- `--extra_salmon_quant_args='--gcBias'` — pass tool flags through.
- `--skip_*` (e.g. `--skip_markduplicates`, `--skip_stringtie`) — drop stages you don't need.
- `--gencode` — set when using GENCODE (not Ensembl) annotation, so gene IDs/biotypes parse correctly.

Pick the reference release deliberately and record it. iGenomes keys (`--genome GRCh38`) are convenient but version-pinning your own `--fasta`/`--gtf` is more reproducible.

## Outputs

Key paths under `--outdir` (for `star_salmon`):

```
results/
├── multiqc/             # MultiQC report — read this first
├── star_salmon/
│   ├── salmon.merged.gene_counts.tsv                 # raw estimated gene counts (tximport, countsFromAbundance=no)
│   ├── salmon.merged.gene_counts_length_scaled.tsv   # length-scaled counts -> use for DESeq2
│   ├── salmon.merged.gene_tpm.tsv                     # TPM (for visualization, NOT for DESeq2)
│   ├── salmon.merged.gene.SummarizedExperiment.rds                  # SummarizedExperiment (R)
│   ├── <SAMPLE>/                                      # per-sample Salmon quant dirs
│   └── deseq2_qc/                                     # PCA + sample-distance plots the pipeline already made
└── pipeline_info/        # execution report, software versions, params
```

**The pipeline already runs tximport**, so on Path A you do **not** need this skill's `build_counts_matrix.py`. Use the merged TSV directly. This assumes `--skip_quantification_merge` is false:
that mode omits length-scaled merged counts and DESeq2 QC. Preserve the emitted
`salmon.merged.tx2gene_augmented.tsv` to reproduce the actual import; it can contain
self-mappings for orphan transcripts, which must not be mistaken for genuine gene IDs.

## Handoff to PyDESeq2

`salmon.merged.gene_counts_length_scaled.tsv` is genes × samples, with a leading `gene_id` (and usually `gene_name`) column, and non-integer values. Round to integers for PyDESeq2:

```python
import pandas as pd

df = pd.read_csv("results/star_salmon/salmon.merged.gene_counts_length_scaled.tsv", sep="\t")
df = df.drop(columns=[c for c in ["gene_name"] if c in df.columns]).set_index("gene_id")
assert df.index.is_unique and df.columns.is_unique
assert not df.empty and df.notna().all().all()
assert (df >= 0).all().all() and (df < float("inf")).all().all()
counts = df.round().astype("int64")          # genes x samples, integer
counts.to_csv("counts.csv")              # hand to the pydeseq2 skill (it transposes to samples x genes)
```

Build `metadata.csv` (index = sample IDs matching the count columns; columns = `condition`, `batch`, …) and proceed with the **`pydeseq2`** skill. The pipeline's own `deseq2_qc/` PCA is a good first sanity check before you run your own contrasts. Length-scaled counts are appropriate to round and use directly — see `counts-and-handoff.md` for the reasoning and the alternative offset-based route.

For 3′ tag assays, use the assay-specific original-count route without length correction;
do not select the length-scaled file automatically. Preserve `pipeline_info/`, reference
release/checksums, quantifier mode, metadata and explicit contrast with the count export.

Official reviewed sources: [usage](https://nf-co.re/rnaseq/3.27.0/docs/usage),
[outputs](https://nf-co.re/rnaseq/3.27.0/docs/output),
[parameter schema](https://github.com/nf-core/rnaseq/blob/3.27.0/nextflow_schema.json).

````

<a id="resource-aec0010bc1175025"></a>

### `scripts/_tabular.py`

<!-- embedded-resource: {"path":"scripts/_tabular.py","encoding":"utf-8","bytes":975,"sha256":"6f6f5e58a3fe870197e24d24c74eb033eee16145d74517388f69961a658c80dc"} -->
````python
"""Check table headers before pandas can silently rename duplicate columns."""

import csv
from itertools import chain


def validate_header(path, delimiter=",", comment=None):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        first = next((line for line in handle if line.strip()
                      and not (comment and line.startswith(comment))), "")
        if not first:
            return  # The main reader reports an empty file.
        try:
            if delimiter is None:
                delimiter = csv.Sniffer().sniff(first, delimiters=",\t").delimiter
            header = next(csv.reader(chain([first], handle), delimiter=delimiter))
        except csv.Error as exc:
            raise ValueError(f"Invalid table header: {exc}") from exc
    normalized = [label.strip() for label in header]
    if len(normalized) != len(set(normalized)):
        raise ValueError("Duplicate column labels in input header; refusing automatic renaming")

````

<a id="resource-cac8877746cc799c"></a>

### `scripts/build_counts_matrix.py`

<!-- embedded-resource: {"path":"scripts/build_counts_matrix.py","encoding":"utf-8","bytes":14423,"sha256":"76b79c1426ae4c90c143b6b8a04a04d72cfd1f2c90cfeab56a655820776eda84"} -->
````python
#!/usr/bin/env python3
"""Assemble a gene-level counts matrix from RNA-seq quantification output.

Bridges the upstream (Salmon / STAR / featureCounts) and downstream (PyDESeq2)
halves of a bulk RNA-seq pipeline. Writes:

  counts.csv             genes x samples, INTEGER counts (never TPM/FPKM)
  metadata_template.csv  one row per sample (index=sample) to fill in for DE
  counts_provenance.json input hashes, count mode and sample order

Hand both to the `pydeseq2` skill. counts.csv stays genes x samples; the
pydeseq2 loader transposes to samples x genes.

Examples
--------
# Salmon: per-sample quant dirs (each containing quant.sf) + a tx2gene map
python build_counts_matrix.py --from salmon \
    --quant-dir quant/ --tx2gene tx2gene.tsv --output-dir counts/

# STAR --quantMode GeneCounts: a dir of *.ReadsPerGene.out.tab files
python build_counts_matrix.py --from star \
    --quant-dir star/ --strandedness reverse --output-dir counts/

# featureCounts: the combined matrix it wrote
python build_counts_matrix.py --from featurecounts \
    --counts-file counts/featurecounts.txt --output-dir counts/

Requires: pandas and NumPy. Salmon mode also needs pytximport.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd

from _tabular import validate_header

# STAR ReadsPerGene.out.tab column index per strandedness (col 0 is the gene id).
STAR_STRAND_COL = {"unstranded": 1, "forward": 2, "reverse": 3}


def _clean_sample_name(name: str) -> str:
    """Strip common aligner suffixes/extensions from a file or column name."""
    name = Path(str(name)).name
    for suf in (
        ".ReadsPerGene.out.tab",
        ".Aligned.sortedByCoord.out.bam",
        ".Aligned.out.bam",
        ".bam",
        ".sf",
    ):
        if name.endswith(suf):
            name = name[: -len(suf)]
    return name.rstrip(".")


def _validate_counts(counts: pd.DataFrame, *, estimated: bool = False) -> pd.DataFrame:
    """Reject ambiguous labels and malformed values before any integer conversion."""
    if counts.empty:
        raise ValueError("Counts matrix is empty")
    for label, values in (("gene", counts.index), ("sample", counts.columns)):
        if values.has_duplicates or values.isna().any() or any(not str(v).strip() for v in values):
            raise ValueError(f"Empty or duplicate {label} IDs in counts matrix")
    numeric = counts.apply(pd.to_numeric, errors="raise")
    values = numeric.to_numpy()
    if not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("Counts must be finite and non-negative")
    if (values >= 2**63).any():
        raise ValueError("Counts exceed the supported int64 range")
    if not estimated and (values != np.floor(values)).any():
        raise ValueError("Fractional counts require an explicit estimated-count workflow; refusing truncation")
    return numeric.round().astype("int64")


def _file_record(path: Path) -> dict:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return {"path": str(path), "sha256": digest.hexdigest()}


def build_from_salmon(quant_dir: Path, tx2gene: Path,
                      ignore_transcript_version: bool = False) -> pd.DataFrame:
    """Aggregate per-sample Salmon quant.sf to gene level via pytximport.

    Uses counts_from_abundance='length_scaled_tpm' for full-length bulk
    gene-level DE and rounds the resulting estimated counts to integers,
    which PyDESeq2 requires. See references/counts-and-handoff.md.
    """
    try:
        from pytximport import tximport
    except ImportError:
        sys.exit("Salmon mode needs pytximport. Install with: uv pip install pytximport")

    if tx2gene is None:
        sys.exit("--tx2gene is required for --from salmon (columns: transcript_id, gene_id)")

    # Discover per-sample quant.sf files (sample name = parent directory name).
    sf_files = sorted(quant_dir.glob("*/quant.sf"))
    if not sf_files:
        # Fall back to a flat layout: *.sf directly in quant_dir.
        sf_files = sorted(quant_dir.glob("*.sf"))
    if not sf_files:
        sys.exit(f"No quant.sf found under {quant_dir} (expected <sample>/quant.sf)")

    sample_names = [
        f.parent.name if f.name == "quant.sf" else _clean_sample_name(f.name)
        for f in sf_files
    ]
    if len(sample_names) != len(set(sample_names)):
        raise ValueError("Duplicate sample IDs after filename normalization")
    validate_header(tx2gene, delimiter=None)
    mapping = pd.read_csv(tx2gene, sep=None, engine="python", dtype=str, keep_default_na=False)
    if not {"transcript_id", "gene_id"}.issubset(mapping.columns):
        raise ValueError("tx2gene needs transcript_id and gene_id headers")
    mapping = mapping[["transcript_id", "gene_id"]].copy()
    if mapping.empty or mapping.eq("").any().any():
        raise ValueError("tx2gene has empty transcript/gene IDs")
    if ignore_transcript_version:
        mapping["transcript_id"] = mapping["transcript_id"].str.replace(r"\.\d+$", "", regex=True)
    if mapping["transcript_id"].duplicated().any():
        raise ValueError("Duplicate transcript IDs in tx2gene (possibly after version stripping)")
    reference_ids = None
    for path in sf_files:
        validate_header(path, delimiter="\t")
        quant = pd.read_csv(path, sep="\t", dtype={"Name": str}, keep_default_na=False)
        required = {"Name", "Length", "EffectiveLength", "TPM", "NumReads"}
        if not required.issubset(quant.columns):
            raise ValueError(f"Invalid Salmon quant.sf columns: {path}")
        names = quant["Name"]
        if ignore_transcript_version:
            names = names.str.replace(r"\.\d+$", "", regex=True)
        if names.duplicated().any() or names.eq("").any():
            raise ValueError(f"Empty or duplicate transcript IDs: {path}")
        numeric = quant[["Length", "EffectiveLength", "TPM", "NumReads"]].apply(pd.to_numeric)
        if not np.isfinite(numeric.to_numpy()).all() or (numeric < 0).any().any():
            raise ValueError(f"Invalid Salmon numeric values: {path}")
        if numeric["NumReads"].sum() <= 0:
            raise ValueError(f"No quantified fragments: {path}")
        if reference_ids is not None and not names.equals(reference_ids):
            raise ValueError("Salmon transcript IDs/order differ; use one reference and quantifier run convention")
        reference_ids = names
        missing = set(names) - set(mapping["transcript_id"])
        if missing:
            raise ValueError(f"tx2gene missing {len(missing)} quantified transcript IDs; e.g. {sorted(missing)[:5]}")
    print(f"Salmon: {len(sf_files)} samples -> {sample_names}")

    txi = tximport(
        [str(f) for f in sf_files],
        data_type="salmon",
        transcript_gene_map=mapping,
        counts_from_abundance="length_scaled_tpm",
        ignore_transcript_version=ignore_transcript_version,
        ignore_after_bar=False,
        output_type="anndata",
        return_data=True,
    )
    # AnnData: obs=samples, var=genes, X=samples x genes. Transpose to genes x samples.
    counts = txi.to_df().T
    counts.columns = sample_names
    counts.index.name = "gene_id"
    counts = _validate_counts(counts, estimated=True)
    counts.attrs["provenance"] = {
        "source": "salmon", "counts_from_abundance": "length_scaled_tpm",
        "assay": "full_length_bulk", "rounding": "nearest_integer_ties_to_even",
        "ignore_transcript_version": ignore_transcript_version,
        "pytximport_version": version("pytximport"), "tx2gene": _file_record(tx2gene),
        "inputs": [_file_record(f) for f in sf_files],
    }
    return counts


def build_from_star(quant_dir: Path, strandedness: str) -> pd.DataFrame:
    """Combine STAR *.ReadsPerGene.out.tab files into a gene x sample matrix."""
    col = STAR_STRAND_COL[strandedness]
    tabs = sorted(quant_dir.glob("*ReadsPerGene.out.tab"))
    if not tabs:
        sys.exit(f"No *ReadsPerGene.out.tab found under {quant_dir}")
    print(f"STAR: {len(tabs)} samples, strandedness={strandedness} (column {col})")

    series = {}
    reference_genes = None
    for tab in tabs:
        # First 4 rows are summary stats (N_unmapped, N_multimapping, ...).
        df = pd.read_csv(tab, sep="\t", header=None, dtype={0: str}, keep_default_na=False)
        if df.shape[1] != 4 or df.iloc[:4, 0].tolist() != ["N_unmapped", "N_multimapping", "N_noFeature", "N_ambiguous"]:
            raise ValueError(f"Invalid STAR GeneCounts header/layout: {tab}")
        df = df.iloc[4:]
        sample = _clean_sample_name(tab.name)
        if sample in series:
            raise ValueError(f"Duplicate sample ID after filename normalization: {sample}")
        s = pd.Series(df[col].values, index=df[0].values)
        _validate_counts(s.to_frame(sample))
        if reference_genes is not None and set(s.index) != reference_genes:
            raise ValueError("STAR gene sets differ; check annotation/reference instead of filling missing genes with zero")
        reference_genes = set(s.index)
        series[sample] = s

    counts = _validate_counts(pd.DataFrame(series))
    counts.index.name = "gene_id"
    counts.attrs["provenance"] = {"source": "star", "strandedness": strandedness,
                                  "rounding": "none", "inputs": [_file_record(f) for f in tabs]}
    return counts


def build_from_featurecounts(counts_file: Path) -> pd.DataFrame:
    """Parse a combined featureCounts matrix into a gene x sample matrix."""
    if not counts_file.is_file():
        sys.exit(f"featureCounts file not found: {counts_file}")
    # featureCounts prepends a '#' command line; real header is the next row.
    validate_header(counts_file, delimiter="\t", comment="#")
    df = pd.read_csv(counts_file, sep="\t", comment="#", dtype={"Geneid": str}, keep_default_na=False)
    # Layout: Geneid, Chr, Start, End, Strand, Length, <bam1>, <bam2>, ...
    meta_cols = ["Geneid", "Chr", "Start", "End", "Strand", "Length"]
    if not set(meta_cols).issubset(df.columns):
        raise ValueError("featureCounts file is missing required annotation columns")
    sample_cols = [c for c in df.columns if c not in meta_cols]
    if not sample_cols:
        sys.exit("No sample/count columns found in featureCounts file")
    counts = df.set_index("Geneid")[sample_cols]
    counts.columns = [_clean_sample_name(c) for c in counts.columns]
    counts = _validate_counts(counts)
    counts.index.name = "gene_id"
    counts.attrs["provenance"] = {"source": "featurecounts", "rounding": "none",
                                  "inputs": [_file_record(counts_file)]}
    print(f"featureCounts: {len(sample_cols)} samples -> {list(counts.columns)}")
    return counts


def write_outputs(counts: pd.DataFrame, output_dir: Path) -> None:
    provenance = counts.attrs.get("provenance", {"source": "unspecified"})
    counts = _validate_counts(counts)
    if (counts.sum(axis=0) <= 0).any():
        raise ValueError("A sample has zero total counts; resolve it before DE")

    # Drop all-zero genes (uninformative; pydeseq2 filters further).
    n_before = counts.shape[0]
    counts = counts[counts.sum(axis=1) > 0]
    dropped = n_before - counts.shape[0]

    output_dir.mkdir(parents=True, exist_ok=True)
    counts_path = output_dir / "counts.csv"
    counts.to_csv(counts_path)

    meta = pd.DataFrame(
        {"condition": ["CHANGE_ME"] * counts.shape[1], "batch": [""] * counts.shape[1]},
        index=pd.Index(counts.columns, name="sample"),
    )
    meta_path = output_dir / "metadata_template.csv"
    meta.to_csv(meta_path)
    provenance.update({"orientation": "genes_by_samples", "samples": list(counts.columns),
                       "all_zero_genes_removed": dropped, "pandas_version": pd.__version__})
    (output_dir / "counts_provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")

    print(f"\n  genes:   {counts.shape[0]} (dropped {dropped} all-zero)")
    print(f"  samples: {counts.shape[1]}")
    print(f"  wrote {counts_path}  (genes x samples, integer)")
    print(f"  wrote {meta_path}  (fill in 'condition'/'batch', then run the pydeseq2 skill)")


def main() -> None:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument(
        "--from", dest="source", required=True,
        choices=["salmon", "star", "featurecounts"],
        help="Quantifier that produced the input.",
    )
    p.add_argument("--quant-dir", type=Path,
                   help="Directory of per-sample quant output (salmon/star).")
    p.add_argument("--tx2gene", type=Path,
                   help="transcript_id->gene_id map (salmon). TSV/CSV with those columns.")
    p.add_argument("--strandedness", choices=list(STAR_STRAND_COL),
                   help="Verified library strandedness (required for STAR; no default).")
    p.add_argument("--ignore-transcript-version", action="store_true",
                   help="Strip terminal .N versions in Salmon IDs and map, after checking reference provenance.")
    p.add_argument("--counts-file", type=Path,
                   help="Combined featureCounts matrix (featurecounts).")
    p.add_argument("--output-dir", type=Path, default=Path("counts"),
                   help="Where to write counts.csv + metadata_template.csv (default: counts/).")
    args = p.parse_args()

    if args.source == "salmon":
        if not args.quant_dir:
            sys.exit("--quant-dir is required for --from salmon")
        counts = build_from_salmon(args.quant_dir, args.tx2gene, args.ignore_transcript_version)
    elif args.source == "star":
        if not args.quant_dir:
            sys.exit("--quant-dir is required for --from star")
        if not args.strandedness:
            sys.exit("--strandedness is required for --from star; infer it before selecting counts")
        counts = build_from_star(args.quant_dir, args.strandedness)
    else:
        if not args.counts_file:
            sys.exit("--counts-file is required for --from featurecounts")
        counts = build_from_featurecounts(args.counts_file)

    write_outputs(counts, args.output_dir)


if __name__ == "__main__":
    main()

````

<a id="resource-5cf36de37e8b0783"></a>

### `scripts/validate_samplesheet.py`

<!-- embedded-resource: {"path":"scripts/validate_samplesheet.py","encoding":"utf-8","bytes":10518,"sha256":"de46d3ea873b272fdb1aa8f54512d23ff5e1f0f147f9ccc3f6bbe0eb72ef5c4a"} -->
````python
#!/usr/bin/env python3
"""Validate a bulk RNA-seq samplesheet (and optional design metadata).

Catches the cheap-to-miss, expensive-to-debug problems before you spend compute:
missing/duplicate FASTQs, inconsistent paired/single-end rows, invalid
strandedness, and (with --metadata) too few replicates or batch fully confounded
with condition.

Checks an nf-core/rnaseq-style samplesheet:

    sample,fastq_1,fastq_2,strandedness

Exit code 0 if no errors (warnings allowed), 1 if any error is found.

Examples
--------
python validate_samplesheet.py --samplesheet samplesheet.csv
python validate_samplesheet.py --samplesheet samplesheet.csv \
    --metadata metadata.csv --condition-col condition
python validate_samplesheet.py --samplesheet sheet.csv --no-check-files  # skip local file existence

Requires: pandas.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from _tabular import validate_header

VALID_STRANDEDNESS = {"auto", "forward", "reverse", "unstranded"}
REMOTE_PREFIXES = ("http://", "https://", "ftp://", "s3://", "gs://", "az://")


class Report:
    """Collects errors (fatal) and warnings (advisory)."""

    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def summarize(self) -> int:
        for w in self.warnings:
            print(f"  WARN  {w}")
        for e in self.errors:
            print(f"  ERROR {e}")
        print()
        if self.errors:
            print(f"FAILED: {len(self.errors)} error(s), {len(self.warnings)} warning(s)")
            return 1
        print(f"PASSED: 0 errors, {len(self.warnings)} warning(s)")
        return 0


def _is_remote(path: str) -> bool:
    return str(path).startswith(REMOTE_PREFIXES)


def validate_samplesheet(path: Path, check_files: bool, rep: Report,
                         nfcore: bool = False) -> pd.DataFrame | None:
    if not path.is_file():
        rep.error(f"samplesheet not found: {path}")
        return None

    try:
        validate_header(path)
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
    except ValueError as exc:
        rep.error(f"invalid samplesheet CSV: {exc}")
        return None
    df.columns = [c.strip() for c in df.columns]
    for col in df.columns:
        df[col] = df[col].str.strip()

    if "sample" not in df.columns or "fastq_1" not in df.columns:
        rep.error("samplesheet must have at least 'sample' and 'fastq_1' columns")
        return None
    has_r2 = "fastq_2" in df.columns
    has_strand = "strandedness" in df.columns
    if df.empty:
        rep.error("samplesheet has no sample rows")
    if nfcore and list(df.columns[:4]) != ["sample", "fastq_1", "fastq_2", "strandedness"]:
        rep.error("nf-core requires the first four columns: sample,fastq_1,fastq_2,strandedness")
    if not has_strand:
        rep.warn("no 'strandedness' column; nf-core/rnaseq requires one (use 'auto')")

    seen_files: dict[str, int] = {}
    for i, row in df.iterrows():
        ln = i + 2  # +1 for header, +1 for 1-based
        sample, r1 = row["sample"], row["fastq_1"]
        r2 = row["fastq_2"] if has_r2 else ""

        if not sample:
            rep.error(f"row {ln}: empty 'sample'")
        if not r1:
            rep.error(f"row {ln}: empty 'fastq_1'")
        if r1 and r2 and r1 == r2:
            rep.error(f"row {ln} ({sample}): fastq_1 and fastq_2 are the same file")
        for fp in (r1, r2):
            if fp:
                identity = fp if _is_remote(fp) else str(Path(fp).resolve())
                seen_files[identity] = seen_files.get(identity, 0) + 1
                if nfcore and not fp.endswith((".fastq.gz", ".fq.gz")):
                    rep.error(f"row {ln}: nf-core FASTQ must end in .fastq.gz or .fq.gz: {fp}")

        if has_strand:
            s = row["strandedness"].lower()
            if s and s not in VALID_STRANDEDNESS:
                rep.error(f"row {ln} ({sample}): strandedness '{s}' not in {sorted(VALID_STRANDEDNESS)}")
            if nfcore and row["strandedness"] not in VALID_STRANDEDNESS:
                rep.error(f"row {ln}: nf-core strandedness must be non-empty and lowercase")

        if check_files:
            for label, fp in (("fastq_1", r1), ("fastq_2", r2)):
                if not fp:
                    continue
                if _is_remote(fp):
                    rep.warn(f"row {ln} ({sample}): {label} is remote; existence not checked")
                elif not Path(fp).is_file():
                    rep.error(f"row {ln} ({sample}): {label} not found: {fp}")
                elif not fp.endswith((".fastq.gz", ".fq.gz", ".fastq", ".fq")):
                    rep.warn(f"row {ln} ({sample}): {label} has an unusual extension: {fp}")

    for fp, n in seen_files.items():
        if n > 1:
            rep.error(f"FASTQ appears {n} times (each library file must be unique across both mates): {fp}")

    if has_strand:
        for sample, grp in df.groupby("sample"):
            if grp["strandedness"].str.lower().nunique() > 1:
                rep.error(f"sample '{sample}' has inconsistent strandedness across lanes")
    normalized = df["sample"].str.replace(" ", "_", regex=False)
    if df.assign(normalized=normalized).groupby("normalized")["sample"].nunique().gt(1).any():
        rep.error("sample IDs collide after nf-core replaces spaces with underscores")

    # Per-sample paired/single-end consistency (same sample over lanes is allowed in nf-core).
    if has_r2:
        for sample, grp in df.groupby("sample"):
            layouts = {"paired" if r2 else "single" for r2 in grp["fastq_2"]}
            if len(layouts) > 1:
                rep.error(f"sample '{sample}' mixes paired-end and single-end rows")
        dup_samples = df["sample"][df["sample"].duplicated()].unique()
        if len(dup_samples):
            rep.warn(f"samples appear on multiple rows (will be lane-merged): {list(dup_samples)}")

    print(f"samplesheet: {df['sample'].nunique()} unique sample(s) across {len(df)} row(s)")
    return df


def validate_metadata(meta_path: Path, sheet: pd.DataFrame | None,
                      condition_col: str, min_rep: int, rep: Report) -> None:
    if not meta_path.is_file():
        rep.error(f"metadata not found: {meta_path}")
        return

    try:
        validate_header(meta_path)
        meta = pd.read_csv(meta_path, dtype=str, keep_default_na=False, index_col=0)
    except ValueError as exc:
        rep.error(f"invalid metadata CSV: {exc}")
        return
    meta.index = meta.index.astype(str).str.strip()
    meta.columns = meta.columns.str.strip()
    for col in meta.columns:
        meta[col] = meta[col].str.strip()
    if meta.index.has_duplicates or (meta.index == "").any():
        rep.error("metadata sample IDs must be non-empty and unique; repeated rows are not biological replicates")
        return

    if condition_col not in meta.columns:
        rep.error(f"metadata has no '{condition_col}' column (columns: {list(meta.columns)})")
        return

    # Cross-check sample IDs against the samplesheet.
    if sheet is not None:
        sheet_samples = set(sheet["sample"].unique())
        meta_samples = set(meta.index)
        missing = sheet_samples - meta_samples
        extra = meta_samples - sheet_samples
        if missing:
            rep.error(f"samples in samplesheet but missing from metadata: {sorted(missing)}")
        if extra:
            rep.warn(f"samples in metadata but not in samplesheet: {sorted(extra)}")
        meta = meta.loc[meta.index.isin(sheet_samples)]

    # Replication per condition group.
    groups = meta[condition_col].replace("", pd.NA).dropna()
    if groups.empty:
        rep.error(f"'{condition_col}' is empty for all samples")
        return
    if len(groups) != len(meta) or groups.eq("CHANGE_ME").any():
        rep.error(f"'{condition_col}' has missing or CHANGE_ME values")
    if groups.nunique() < 2:
        rep.error(f"'{condition_col}' needs at least two groups for this comparison workflow")
    sizes = groups.value_counts()
    print(f"design: '{condition_col}' groups -> {sizes.to_dict()}")
    for level, n in sizes.items():
        if n < 2:
            rep.error(f"group '{level}' has {n} replicate(s); this workflow requires >=2 biological replicates per group")
        elif n < min_rep:
            rep.warn(f"group '{level}' has {n} replicate(s); >={min_rep} recommended for reliable DE")

    # Light confounding check: batch fully nested within condition.
    if "batch" in meta.columns and meta["batch"].replace("", pd.NA).notna().any():
        ct = pd.crosstab(meta[condition_col], meta["batch"])
        each_batch_single_condition = (ct > 0).sum(axis=0).eq(1).all()
        if ct.shape[0] > 1 and ct.shape[1] > 1 and each_batch_single_condition:
            rep.warn(
                "'batch' looks fully confounded with "
                f"'{condition_col}' (each batch holds a single condition); "
                "the batch effect cannot be separated from the biology. See design-and-qc.md."
            )


def main() -> None:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--samplesheet", type=Path, required=True, help="CSV samplesheet to validate.")
    p.add_argument("--metadata", type=Path, help="Optional design metadata CSV (index=sample).")
    p.add_argument("--condition-col", default="condition", help="Condition column in metadata (default: condition).")
    p.add_argument("--min-replicates", type=int, default=3, dest="min_rep",
                   help="Replicates per group to recommend (default: 3).")
    p.add_argument("--no-check-files", action="store_true", help="Skip local FASTQ existence checks.")
    p.add_argument("--nfcore", action="store_true", help="Also enforce nf-core/rnaseq header, gzip extension and strandedness rules.")
    args = p.parse_args()

    rep = Report()
    print(f"Validating {args.samplesheet} ...")
    sheet = validate_samplesheet(args.samplesheet, not args.no_check_files, rep, args.nfcore)
    if args.metadata:
        print(f"Validating {args.metadata} ...")
        validate_metadata(args.metadata, sheet, args.condition_col, args.min_rep, rep)

    print()
    sys.exit(rep.summarize())


if __name__ == "__main__":
    main()

````
