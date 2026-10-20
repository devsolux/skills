---
name: bioinformatics-deeptools
description: "NGS analysis toolkit. BAM to bigWig conversion, QC (correlation, PCA, fingerprints), heatmaps/profiles (TSS, peaks), for ChIP-seq, RNA-seq, ATAC-seq visualization."
relations: "bioinformatics-bulk-rnaseq, bioinformatics-pydeseq2, data-science-statistical-analysis, systems-biology-pathway-enrichment"
metadata:
  category: "bioinformatics"
  display-name: "deepTools: NGS Data Analysis Toolkit"
  source-file: "bioinformatics/bioinformatics-deeptools.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "NGS analysis toolkit."
---

# deepTools: NGS Data Analysis Toolkit

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-deeptools --output /tmp/bioinformatics-deeptools-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

deepTools is a comprehensive suite of Python command-line tools designed for processing and analyzing high-throughput sequencing data. Use deepTools to perform quality control, normalize data, compare samples, and generate publication-quality visualizations for ChIP-seq, RNA-seq, ATAC-seq, MNase-seq, and other NGS experiments.

**Core capabilities:**
- Convert BAM alignments to normalized coverage tracks (bigWig/bedGraph)
- Quality control assessment (fingerprint, correlation, coverage)
- Sample comparison and correlation analysis
- Heatmap and profile plot generation around genomic features
- Enrichment analysis and peak region visualization

## When to Use This Skill

This skill should be used when:

- **File conversion**: "Convert BAM to bigWig", "generate coverage tracks", "normalize ChIP-seq data"
- **Quality control**: "check ChIP quality", "compare replicates", "assess sequencing depth", "QC analysis"
- **Visualization**: "create heatmap around TSS", "plot ChIP signal", "visualize enrichment", "generate profile plot"
- **Sample comparison**: "compare treatment vs control", "correlate samples", "PCA analysis"
- **Analysis workflows**: "analyze ChIP-seq data", "RNA-seq coverage", "ATAC-seq analysis", "complete workflow"
- **Working with specific file types**: BAM files, bigWig files, BED region files in genomics context

## Quick Start

For users new to deepTools, start with file validation and common workflows:

### 1. Validate Input Files

Before running any analysis, validate BAM, bigWig, and BED files using the validation script:

```bash
python scripts/validate_files.py --bam sample1.bam sample2.bam --bed regions.bed
```

This checks local files, readable BAM/BAI/CSI structure and coordinate order, bigWig headers, and every BED row. It does not establish assembly identity or biological suitability.

### 2. Generate Workflow Template

For standard analyses, use the workflow generator to create customized scripts:

```bash
# List available workflows
python scripts/workflow_generator.py --list

# Generate ChIP-seq QC workflow
python scripts/workflow_generator.py chipseq_qc -o qc_workflow.sh \
    --input-bam Input.bam --chip-bams "ChIP1.bam ChIP2.bam"

# Make executable and run
chmod +x qc_workflow.sh
./qc_workflow.sh
```

### 3. Most Common Operations

See `assets/quick_reference.md` for frequently used commands and parameters.

## Installation

```bash
uv venv --python 3.13 .venv-deeptools
uv pip install --python .venv-deeptools/bin/python deepTools==4.0.0
source .venv-deeptools/bin/activate
bamCoverage --version
```

Upstream recommends conda/bioconda for full dependency resolution, especially on shared HPC systems:

```bash
conda create -n deeptools -c conda-forge -c bioconda python=3.13 deeptools=4.0.0 samtools
```

The 4.0.0 PyPI release includes native macOS Intel/Apple Silicon and Linux wheels. Conda availability varies by platform; the PyPI workflow above was exercised on macOS.

**4.0 migration:** The five rewritten commands use Rust. `bamCoverage`, `bamCompare`, and `multiBamSummary` no longer accept `--ignoreDuplicates`; use `--samFlagExclude 1024` only after duplicate marking. `bamCompare` no longer accepts SES. Its released Rust backend accepts RPGC despite a contradictory rolling-doc note; several advertised operations are incorrect (see review). `--exactScaling` is removed from the rewritten coverage commands because scaling now uses all reads. See [references/review.md](#resource-00e67b048597c58b) for verified contracts and remaining limits.

## Core Workflows and Tool Categories

Complete command sequences for ChIP-seq QC, full ChIP-seq analysis, RNA-seq coverage, and
ATAC-seq analysis — plus the BAM/bigWig processing, quality control, and visualization
tool categories — are in [references/core_workflows.md](#resource-688810600118df66) and
[references/workflows.md](#resource-87638ec0985efc91). Per-tool options are in
[references/tools_reference.md](#resource-b1717a8a9b946110).

## Normalization Methods

Choosing the correct normalization is critical for valid comparisons. Consult `references/normalization_methods.md` for comprehensive guidance.

**Quick selection guide:**

- **ChIP-seq coverage**: Use RPGC or CPM
- **ChIP-seq comparison**: Use bamCompare with log2 and readCount
- **RNA-seq bins**: Use CPM
- **RNA-seq genes**: Quantify with an annotation-aware gene/transcript workflow; bamCoverage RPKM scales genomic bins, not genes
- **ATAC-seq**: Use CPM for the shifted-alignment template; RPGC without extension failed on shifted BAMs in 4.0.0

**Normalization methods:**
- **RPGC**: 1× genome coverage (requires --effectiveGenomeSize)
- **CPM**: Counts per million mapped reads
- **RPKM**: Reads per kb per million (per-bin length and library-size scaling)
- **BPM**: The released 4.0.0 Rust implementation reduces to CPM; do not interpret it as gene TPM
- **None**: Raw counts (not recommended for comparisons)

Full explanation: `references/normalization_methods.md`

## Effective Genome Sizes

RPGC normalization requires effective genome size. Examples from the **4.0.0 tagged source**, not universal assembly constants (the rolling documentation differs):

| Organism | Assembly | Size | Usage |
|----------|----------|------|-------|
| Human | GRCh38/hg38 | 2,913,022,398 | `--effectiveGenomeSize 2913022398` |
| Human | T2T/CHM13CAT_v2 | 3,117,292,070 | `--effectiveGenomeSize 3117292070` |
| Mouse | GRCm39/mm39 | 2,654,621,783 | `--effectiveGenomeSize 2654621783` |
| Mouse | GRCm38/mm10 | 2,652,783,500 | `--effectiveGenomeSize 2652783500` |
| Zebrafish | GRCz11 | 1,368,780,147 | `--effectiveGenomeSize 1368780147` |
| *Drosophila* | dm6 | 142,573,017 | `--effectiveGenomeSize 142573017` |
| *C. elegans* | WBcel235/ce11 | 100,286,401 | `--effectiveGenomeSize 100286401` |

Verify the exact FASTA, contig set, and mapping/filter policy before choosing a value. Details: `references/effective_genome_sizes.md`

## Common Parameters Across Tools

Many deepTools commands share these options:

**Performance:**
- `--numberOfProcessors, -p`: Use the CPU allocation allowed by your scheduler
- `max` / `max/2`: Supported values for `--numberOfProcessors`; useful under schedulers because recent deepTools releases detect CPU affinity more carefully
- `--region`: Process specific regions for testing (e.g., `chr1:1:1000000`)

**Read Filtering:**
- `--samFlagExclude 1024`: Exclude alignments already marked duplicate (0x400); does not identify duplicates
- `--minMappingQuality`: Filter by alignment quality (e.g., `--minMappingQuality 10`)
- `--minFragmentLength` / `--maxFragmentLength`: Fragment length bounds
- `--samFlagInclude` / `--samFlagExclude`: SAM flag filtering

**Read Processing:**
- `--extendReads`: Extend to fragment length (ChIP-seq: YES, RNA-seq: NO)
- `--centerReads`: Center at fragment midpoint for sharper signals

## Best Practices

### File Validation
**Always validate files first** using `scripts/validate_files.py` to check:
- File existence and readability
- BAM opens with pysam, coordinate order and every alignment decode, readable BAI/CSI index
- All BED rows: nonnegative, nonempty, zero-based half-open intervals; BED6 strand
- bigWig opens with pyBigWig and contains indexed signal

### Analysis Strategy

1. **Start with QC**: Run correlation, coverage, and fingerprint analysis before proceeding
2. **Test on small regions**: Use `--region chr1:1:10000000` for parameter testing
3. **Document commands**: Save full command lines for reproducibility
4. **Use consistent normalization**: Apply same method across samples in comparisons
5. **Verify genome assembly**: Ensure BAM and BED files use matching genome builds

### ChIP-seq Specific

- **Choose fragment handling** for ChIP-seq: use paired-end fragment lengths or a measured single-end extension; 200 bp is an illustrative fallback
- **Duplicate policy**: mark duplicates upstream, then use `--samFlagExclude 1024` when the assay warrants removal; coordinate duplication alone does not prove PCR duplication
- **Check enrichment first**: Run plotFingerprint before detailed analysis
- **GC correction**: Only apply if significant bias detected; never use `--samFlagExclude 1024` after GC correction

### RNA-seq Specific

- **Never extend reads** for RNA-seq (would span splice junctions)
- **Strand-specific**: Use `--filterRNAstrand forward/reverse` for common dUTP-style stranded libraries; confirm library orientation before interpreting strand labels
- **Normalization**: CPM or per-bin RPKM for coverage tracks; these are not annotation-aware gene expression estimates

### ATAC-seq Specific

- **Choose the signal first**: use `alignmentSieve --ATACshift` once for shifted alignments; this alone does not create an insertion-site track
- **Use only proper pairs for shifting**: `--ATACshift` is equivalent to `--shift 4 -5 5 -4` and filters to properly paired fragments
- **Fragment filtering**: Set appropriate min/max fragment lengths
- **Check nucleosome pattern**: inspect the unshifted library; periodicity and relative modes depend on assay/preparation, with no universal pass threshold

### Performance Optimization

1. **Use multiple processors**: `--numberOfProcessors 8` (or available cores)
2. **Increase bin size** for faster processing and smaller files
3. **Process chromosomes separately** for memory-limited systems
4. **Pre-filter BAM files** using alignmentSieve to create reusable filtered files
5. **Use bigWig over bedGraph**: Compressed and faster to process

## Troubleshooting

### Common Issues

**BAM index missing:**
```bash
samtools index input.bam
```

**Out of memory:**
Process chromosomes individually using `--region`:
```bash
bamCoverage --bam input.bam -o chr1.bw --region chr1
```

**Slow processing:**
Increase `--numberOfProcessors` and/or increase `--binSize`

**bigWig files too large:**
Increase bin size: `--binSize 50` or larger

### Validation Errors

Run validation script to identify issues:
```bash
python scripts/validate_files.py --bam *.bam --bed regions.bed
```

Common errors and solutions explained in script output.

## Reference Documentation

This skill includes comprehensive reference documentation:

### references/tools_reference.md
Reference for the main deepTools commands organized by category:
- BAM and bigWig processing
- Quality control
- Visualization
- Matrix operations and filtering estimates

Each tool includes:
- Purpose and overview
- Key parameters with explanations
- Usage examples
- Important notes and best practices

**Use this reference when:** Users ask about specific tools, parameters, or detailed usage.

### references/workflows.md
Complete workflow examples for common analyses:
- ChIP-seq quality control workflow
- ChIP-seq complete analysis workflow
- RNA-seq coverage workflow
- ATAC-seq analysis workflow
- Multi-sample comparison workflow
- Peak region analysis workflow
- Troubleshooting and performance tips

**Use this reference when:** Users need complete analysis pipelines or workflow examples.

### references/normalization_methods.md
Comprehensive guide to normalization methods:
- Detailed explanation of each method (RPGC, CPM, RPKM, BPM, etc.)
- When to use each method
- Formulas and interpretation
- Selection guide by experiment type
- Common pitfalls and solutions
- Quick reference table

**Use this reference when:** Users ask about normalization, comparing samples, or which method to use.

### references/effective_genome_sizes.md
Effective genome size values and usage:
- Common organism values (human, mouse, fly, worm, zebrafish)
- Read-length-specific values
- Calculation methods
- When and how to use in commands
- Custom genome calculation instructions

**Use this reference when:** Users need genome size for RPGC normalization or GC bias correction.

## Helper Scripts

### scripts/validate_files.py

Validates BAM, bigWig, and BED files for deepTools analysis. Checks file existence, indices, and format.

**Usage:**
```bash
python scripts/validate_files.py --bam sample1.bam sample2.bam \
    --bed peaks.bed --bigwig signal.bw
```

**When to use:** Before starting any analysis, or when troubleshooting errors.

### scripts/workflow_generator.py

Generates bash templates for deepTools 4.0.0. Templates assume coordinate-sorted, indexed, duplicate-marked BAMs; QC fragment-size analysis requires paired-end data, RNA strand labels assume dUTP libraries, and TSS plots require strand-aware BED6/GTF. Review the generated script before running. RPGC workflows require an explicit `--genome-size`.

**Available workflows:**
- `chipseq_qc`: ChIP-seq quality control
- `chipseq_analysis`: Complete ChIP-seq analysis
- `rnaseq_coverage`: Strand-specific RNA-seq coverage
- `atacseq`: ATAC-seq with Tn5 correction

**Usage:**
```bash
# List workflows
python scripts/workflow_generator.py --list

# Generate workflow
python scripts/workflow_generator.py chipseq_qc -o qc.sh \
    --input-bam Input.bam --chip-bams "ChIP1.bam ChIP2.bam" \
    --threads 8

# Run generated workflow
chmod +x qc.sh
./qc.sh
```

**When to use:** Users request standard workflows or need template scripts to customize.

## Assets

### assets/quick_reference.md

Quick reference card with most common commands, effective genome sizes, and typical workflow pattern.

**When to use:** Users need quick command examples without detailed documentation.

## Handling User Requests

### For New Users

1. Start with installation verification
2. Validate input files using `scripts/validate_files.py`
3. Recommend appropriate workflow based on experiment type
4. Generate workflow template using `scripts/workflow_generator.py`
5. Guide through customization and execution

### For Experienced Users

1. Provide specific tool commands for requested operations
2. Reference appropriate sections in `references/tools_reference.md`
3. Suggest optimizations and best practices
4. Offer troubleshooting for issues

### For Specific Tasks

**"Convert BAM to bigWig":**
- Use bamCoverage with appropriate normalization
- Recommend RPGC or CPM based on use case
- Provide effective genome size for organism
- Suggest relevant parameters (extendReads, samFlagExclude, binSize)

**"Check ChIP quality":**
- Run full QC workflow or use plotFingerprint specifically
- Explain interpretation of results
- Suggest follow-up actions based on results

**"Create heatmap":**
- Guide through two-step process: computeMatrix → plotHeatmap
- Help choose appropriate matrix mode (reference-point vs scale-regions)
- Suggest visualization parameters and clustering options

**"Compare samples":**
- Recommend bamCompare for two-sample comparison
- Suggest multiBamSummary + plotCorrelation for multiple samples
- Guide normalization method selection

### Referencing Documentation

When users need detailed information:
- **Tool details**: Direct to specific sections in `references/tools_reference.md`
- **Workflows**: Use `references/workflows.md` for complete analysis pipelines
- **Normalization**: Consult `references/normalization_methods.md` for method selection
- **Genome sizes**: Reference `references/effective_genome_sizes.md`

## Example Interactions

**User: "I need to analyze my ChIP-seq data"**

Response approach:
1. Ask about files available (BAM files, peaks, genes)
2. Validate files using validation script
3. Generate chipseq_analysis workflow template
4. Customize for their specific files and organism
5. Explain each step as script runs

**User: "Which normalization should I use?"**

Response approach:
1. Ask about experiment type (ChIP-seq, RNA-seq, etc.)
2. Ask about comparison goal (within-sample or between-sample)
3. Consult `references/normalization_methods.md` selection guide
4. Recommend appropriate method with justification
5. Provide command example with parameters

**User: "Create a heatmap around TSS"**

Response approach:
1. Verify bigWig and gene BED files available
2. Use computeMatrix with reference-point mode at TSS
3. Generate plotHeatmap with appropriate visualization parameters
4. Suggest clustering if dataset is large
5. Offer profile plot as complement

## Key Reminders

- **File validation first**: Always validate input files before analysis
- **Normalization matters**: Choose appropriate method for comparison type
- **Extend reads carefully**: choose measured ChIP fragment handling; omit extension for spliced RNA-seq
- **Respect CPU allocation**: Set `--numberOfProcessors` to allocated cores
- **Test on regions**: Use `--region` for parameter testing
- **Check QC first**: Run quality control before detailed analysis
- **Document everything**: Save commands for reproducibility
- **Reference documentation**: Use comprehensive references for detailed guidance


## Runtime notes

### Environment and dependencies

Requires Python 3.12+ and deepTools 4.0.0 (including pysam and pyBigWig); samtools for sorting/indexing workflows. Network needed only for installation or retrieving public input data.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "4.0.0"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/quick_reference.md`](#resource-da7709e751a37bff)
- [`references/core_workflows.md`](#resource-688810600118df66)
- [`references/effective_genome_sizes.md`](#resource-c3f2bf98a880e4f8)
- [`references/normalization_methods.md`](#resource-3ee7036de22e79da)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/tools_reference.md`](#resource-b1717a8a9b946110)
- [`references/workflows.md`](#resource-87638ec0985efc91)
- [`scripts/validate_files.py`](#resource-148b239bc16055ef)
- [`scripts/workflow_generator.py`](#resource-ecb6c6b0fbeaace2)

<a id="resource-da7709e751a37bff"></a>

### `assets/quick_reference.md`

<!-- embedded-resource: {"path":"assets/quick_reference.md","encoding":"utf-8","bytes":2163,"sha256":"0b03f9e870899668599fc5a0c5f1bed5296dff91f99d8c56007083fa5f5a07c3"} -->
````markdown
# deepTools Quick Reference

Targets deepTools 4.0.0. Commands are templates requiring matching assemblies and indexed inputs.
Duplicate filtering below requires upstream duplicate marking.

## Most Common Commands

### BAM to bigWig (normalized)
```bash
bamCoverage --bam input.bam --outFileName output.bw \
    --normalizeUsing RPGC --effectiveGenomeSize 2913022398 \
    --binSize 10 --numberOfProcessors 8
```

### Compare two BAM files
```bash
bamCompare -b1 treatment.bam -b2 control.bam -o ratio.bw \
    --operation log2 --scaleFactorsMethod readCount
```

### Correlation heatmap
```bash
multiBamSummary bins --bamfiles *.bam -o counts.npz
plotCorrelation -in counts.npz --corMethod pearson \
    --whatToPlot heatmap -o correlation.png
```

### Heatmap around TSS
```bash
computeMatrix reference-point -S signal.bw -R genes.bed \
    -b 3000 -a 3000 --referencePoint TSS -o matrix.gz

plotHeatmap -m matrix.gz -o heatmap.png
```

### ChIP enrichment check
```bash
plotFingerprint -b input.bam chip.bam -o fingerprint.png \
    --extendReads 200 --samFlagExclude 1024
```

## Effective Genome Sizes

These are illustrative values from the 4.0.0 tagged source. Rolling upstream tables differ; derive the value for the actual reference and filtering policy (see `references/effective_genome_sizes.md`).

| Organism | Assembly | Size |
|----------|----------|------|
| Human | hg38 | 2913022398 |
| Human | T2T/CHM13CAT_v2 | 3117292070 |
| Mouse | mm39 | 2654621783 |
| Mouse | mm10 | 2652783500 |
| Fly | dm6 | 142573017 |

## Common Normalization Methods

- **RPGC**: 1× genome coverage (requires --effectiveGenomeSize)
- **CPM**: Counts per million (for fixed bins)
- **RPKM**: Reads per kb per million (per output bin, not genes)

## Notes

- `--filterRNAstrand` assumes common dUTP-style reverse-stranded RNA-seq libraries.
- `--ATACshift` uses only properly paired fragments and is equivalent to `--shift 4 -5 5 -4`.

## Typical Workflow

1. **QC**: plotFingerprint, plotCorrelation
2. **Coverage**: bamCoverage with normalization
3. **Comparison**: bamCompare for treatment vs control
4. **Visualization**: computeMatrix → plotHeatmap/plotProfile

````

<a id="resource-688810600118df66"></a>

### `references/core_workflows.md`

<!-- embedded-resource: {"path":"references/core_workflows.md","encoding":"utf-8","bytes":4732,"sha256":"4e68af06e4f8aeabff35c054167dc1b0b23978823d81fd7b289d53c6453caa2e"} -->
````markdown
# Core Workflows and Tool Categories

Complete command sequences for ChIP-seq quality control, full ChIP-seq analysis, RNA-seq
coverage, and ATAC-seq analysis, then the tool categories: BAM/bigWig processing, quality
control, and visualization.

## Core Workflows

deepTools workflows typically follow this pattern: **QC → Normalization → Comparison/Visualization**

### ChIP-seq Quality Control Workflow

When users request ChIP-seq QC or quality assessment:

1. **Generate workflow script** using `scripts/workflow_generator.py chipseq_qc`
2. **Key QC steps**:
   - Sample correlation (multiBamSummary + plotCorrelation)
   - PCA analysis (plotPCA)
   - Coverage assessment (plotCoverage)
   - Fragment size validation (bamPEFragmentSize)
   - ChIP enrichment strength (plotFingerprint)

**Interpreting results:**
- **Correlation**: Replicates should cluster together with a correlation pattern appropriate to the assay; no universal 0.9 cutoff
- **Fingerprint**: Strong ChIP shows steep rise; flat diagonal indicates poor enrichment
- **Coverage**: Assess if sequencing depth is adequate for analysis

Full workflow details in `references/workflows.md` → "ChIP-seq Quality Control Workflow"

### ChIP-seq Complete Analysis Workflow

For full ChIP-seq analysis from BAM to visualizations:

1. **Generate coverage tracks** with normalization (bamCoverage)
2. **Create comparison tracks** (bamCompare for log2 ratio)
3. **Compute signal matrices** around features (computeMatrix)
4. **Generate visualizations** (plotHeatmap, plotProfile)
5. **Enrichment analysis** at peaks (plotEnrichment)

Use `scripts/workflow_generator.py chipseq_analysis` to generate template.

Complete command sequences in `references/workflows.md` → "ChIP-seq Analysis Workflow"

### RNA-seq Coverage Workflow

For strand-specific RNA-seq coverage tracks:

Use bamCoverage with `--filterRNAstrand` to separate forward and reverse strands.

**Important:** NEVER use `--extendReads` for RNA-seq (would extend over splice junctions).

**Strand note:** `--filterRNAstrand` assumes common dUTP/NSR/NNSR reverse-stranded library preparation. For libraries where read 1 follows the RNA strand, forward/reverse output is inverted; use SAM flag filters when library chemistry differs.

Use CPM or per-bin RPKM for coverage; neither provides annotation-aware gene quantification.

Template available: `scripts/workflow_generator.py rnaseq_coverage`

Details in `references/workflows.md` → "RNA-seq Coverage Workflow"

### ATAC-seq Analysis Workflow

For an ATAC-seq workflow that needs shifted alignments (do not shift already corrected inputs):

1. **Shift reads** using alignmentSieve with `--ATACshift`
2. **Sort and index** the shifted BAM, then generate alignment coverage with bamCoverage (not insertion counts)
3. **Analyze fragment sizes** (expect nucleosome ladder pattern)
4. **Visualize at peaks** if available

Template: `scripts/workflow_generator.py atacseq`

Full workflow in `references/workflows.md` → "ATAC-seq Workflow"

## Tool Categories and Common Tasks

### BAM/bigWig Processing

**Convert BAM to normalized coverage:**
```bash
bamCoverage --bam input.bam --outFileName output.bw \
    --normalizeUsing RPGC --effectiveGenomeSize 2913022398 \
    --binSize 10 --numberOfProcessors 8
```

**Compare two samples (log2 ratio):**
```bash
bamCompare -b1 treatment.bam -b2 control.bam -o ratio.bw \
    --operation log2 --scaleFactorsMethod readCount
```

**Key tools:** bamCoverage, bamCompare, multiBamSummary, multiBigwigSummary, correctGCBias, alignmentSieve

Complete reference: `references/tools_reference.md` → "BAM and bigWig File Processing Tools"

### Quality Control

**Check ChIP enrichment:**
```bash
plotFingerprint -b input.bam chip.bam -o fingerprint.png \
    --extendReads 200 --samFlagExclude 1024
```

**Sample correlation:**
```bash
multiBamSummary bins --bamfiles *.bam -o counts.npz
plotCorrelation -in counts.npz --corMethod pearson \
    --whatToPlot heatmap -o correlation.png
```

**Key tools:** plotFingerprint, plotCoverage, plotCorrelation, plotPCA, bamPEFragmentSize

Complete reference: `references/tools_reference.md` → "Quality Control Tools"

### Visualization

**Create heatmap around TSS:**
```bash
# Compute matrix
computeMatrix reference-point -S signal.bw -R genes.bed \
    -b 3000 -a 3000 --referencePoint TSS -o matrix.gz

# Generate heatmap
plotHeatmap -m matrix.gz -o heatmap.png \
    --colorMap RdBu --kmeans 3
```

**Create profile plot:**
```bash
plotProfile -m matrix.gz -o profile.png \
    --plotType lines --colors blue red
```

**Key tools:** computeMatrix, plotHeatmap, plotProfile, plotEnrichment

Complete reference: `references/tools_reference.md` → "Visualization Tools"

````

<a id="resource-c3f2bf98a880e4f8"></a>

### `references/effective_genome_sizes.md`

<!-- embedded-resource: {"path":"references/effective_genome_sizes.md","encoding":"utf-8","bytes":3609,"sha256":"a31066809448d5b7d331a2c2ee7d03154bfb2de681fd5862090c55084837164e"} -->
````markdown
# Effective genome size

RPGC requires a positive integer `--effectiveGenomeSize`. There are two distinct
approaches: counting non-N reference bases, or estimating uniquely mappable space
for the actual read length, mapper and filtering policy. Neither is an invariant
of an assembly nickname: primary-only, alternate, decoy and organellar contigs alter
both the numerator's read universe and the denominator.

## Verified source discrepancy

The current rolling upstream table differs from the **4.0.0 tagged source**. For
example, GRCh38 is 3,130,250,755 in the rolling table and 2,913,022,398 in the tag.
The tables do not identify enough reference-file provenance to resolve this for a
particular experiment. Do not silently substitute either number into an existing
analysis; derive/record the value for its actual FASTA and selection policy.

The examples in this skill use these values from the released tag as **illustrative**:

| Reference label | 4.0.0 tagged non-N value |
| --- | ---: |
| GRCh37 | 2864785220 |
| GRCh38 | 2913022398 |
| T2T/CHM13CAT_v2 | 3117292070 |
| GRCm38/mm10 | 2652783500 |
| GRCm39/mm39 | 2654621783 |
| GRCz11 | 1368780147 |
| dm6 | 142573017 |
| WBcel235/ce11 | 100286401 |
| TAIR10 | 119482012 |

These are not suitable by default when multimappers are excluded or MAPQ filtering
changes the accessible sequence space. Use an explicitly sourced mappability estimate
for the reference and read length. Do not round a read-length-specific table to
billions and present that as a measured denominator. `ce10` is not `ce11`.
No `hs`, `mm`, `GRCh38` or other string shorthand is accepted by these CLI integer
arguments.

## Commands

```bash
bamCoverage -b input.bam -o output.bw --normalizeUsing RPGC \
    --effectiveGenomeSize 2913022398

# GC bias requires a matching 2bit genome and an output frequencies file.
# Illustrative: GC correction was not executed in the tiny runtime smoke.
computeGCBias --bamfile input.bam --effectiveGenomeSize 2913022398 \
    --genome genome.2bit --fragmentLength 200 \
    --GCbiasFrequenciesFile freq.txt --biasPlot bias.png
```

`bamCompare --scaleFactorsMethod RPGC` is invalid. The 4.0.0 Rust command accepts
`--normalizeUsing RPGC` despite a contradictory rolling documentation note; its
ratio scaling was checked against bamCoverage on a tiny fixture. Separate normalized
tracks followed by bigwigCompare remain easier to inspect.

## Count non-N bases for the actual FASTA

This standard-library streaming example counts all symbols other than N/n across
selected FASTA records. Other ambiguity symbols are therefore included. If the
scientific definition is A/C/G/T only, change the rule explicitly and record it.
Filter the FASTA to the same contig set as the normalization universe first.

```python
from pathlib import Path

non_n = 0
with Path("genome.fa").open() as handle:
    for line in handle:
        if line.startswith(">"):
            continue
        sequence = "".join(line.split()).upper()
        non_n += len(sequence) - sequence.count("N")
print(non_n)
```

This yields 5 for `ACGTNN` plus `nR` (R is non-N). Record the FASTA checksum,
contig list, method, read length and exclusion policy with the resulting integer.
The former `seqtk comp ... $2` recipe counted total length, including N bases.

Sources: [rolling table](https://deeptools.readthedocs.io/en/latest/content/feature/effectiveGenomeSize.html),
[4.0.0 table](https://github.com/deeptools/deepTools/blob/4.0.0/docs/content/feature/effectiveGenomeSize.rst),
[bamCoverage](https://deeptools.readthedocs.io/en/latest/content/tools/bamCoverage.html).

````

<a id="resource-3ee7036de22e79da"></a>

### `references/normalization_methods.md`

<!-- embedded-resource: {"path":"references/normalization_methods.md","encoding":"utf-8","bytes":7832,"sha256":"35803ccab1b5bbe87fb105e409c75bb62f55972525b9bd7ec8affed884ea8cde"} -->
````markdown
# deepTools 4.0.0 normalization

Choose the denominator, counting unit and region universe before generating tracks.
A BAM contains alignments: paired mates are counted independently by default. For
one mate per pair use a consistent SAM-flag policy, for example
`--samFlagInclude 64` for first mates; this alone does not require proper pairing.
Record extension, mapping quality, duplicate marking/filtering and blacklist policy.
Normalization cannot repair confounding, batch effects or differing biological composition.

## bamCoverage methods

Let C be the count in an output bin, N the retained mapped-read count, L the bin
length in bases, F the read/fragment length used by the coverage model, and G the
effective genome size. Conceptually:

| Method | Scale | Interpretation |
| --- | --- | --- |
| None | C | Unscaled binned signal; valid when raw coverage is the intended quantity |
| CPM | C / (N / 1e6) | Library-size-scaled bin signal |
| RPKM | C / ((N / 1e6) * (L / 1000)) | RPKM of the output **bin**, not of a gene/transcript |
| BPM | C / (N / 1e6) in released 4.0.0 Rust code | Numerically CPM in this release; rolling docs describe a different denominator |
| RPGC | C / (N * F / G) | Signal relative to the model's 1x genome-wide depth |

RPGC values are normalized coverage, not observed absolute molecular abundance.
The 4.0.0 BPM formula algebraically cancels bin width and equals CPM, which was
verified numerically. RPGC derives its scale from read/extension statistics. A
`--region` run uses a restricted read universe; do not splice independently
normalized chromosome tracks into a genome-wide track without reconciling scales. Use
identical bin widths, contig/filter policies and counting units across samples.
In 4.0.0 the rewritten coverage backend computes scaling from all reads;
`--exactScaling` is removed.

```bash
# Illustrative hg38 reference value; verify the actual reference/contig set first.
bamCoverage -b chip.bam -o chip.bw --normalizeUsing RPGC \
    --effectiveGenomeSize 2913022398 --extendReads 200 \
    --samFlagExclude 1024 --binSize 10

# Spliced, reverse-stranded dUTP library: no extension.
bamCoverage -b rnaseq.bam -o forward.bw --normalizeUsing CPM \
    --filterRNAstrand forward --binSize 1
```

The first command assumes duplicates were marked upstream and 200 bp is an
appropriate single-end fallback (paired ends can supply fragment lengths).
The second's `forward` means transcript strand under the dUTP convention; libraries
with opposite orientation invert the labels. Unstranded libraries cannot be separated
into transcript strands by applying this option. Annotation-aware quantification is
required for gene/transcript expression; coverage tracks do not replace it.

## bamCompare contracts

`--scaleFactorsMethod` accepts **readCount** (default) or **None** in 4.0.0.
SES was removed. `--normalizeUsing` is separate: set `--scaleFactorsMethod None`
for RPKM, CPM or BPM normalization. The **released Rust bamCompare accepts RPGC**
with `--effectiveGenomeSize`; a tiny ratio fixture matched bamCoverage scaling.
This contradicts the rolling documentation note that it exits. For an easily
inspected RPGC comparison, generate two tracks using bamCoverage with consistent
settings, then compare them with bigwigCompare.

```bash
# Default read-count scaling followed by log2 ratio.
bamCompare -b1 chip.bam -b2 input.bam -o ratio.bw \
    --operation log2 --scaleFactorsMethod readCount \
    --pseudocount 1 --samFlagExclude 1024

# Per-file CPM scaling, then a difference (not a statistical test).
bamCompare -b1 chip.bam -b2 input.bam -o difference.bw \
    --scaleFactorsMethod None --normalizeUsing CPM --operation subtract

# Compare already-normalized tracks; do not normalize them a second time.
bigwigCompare -b1 chip.bw -b2 input.bw -o ratio_from_tracks.bw \
    --operation log2 --pseudocount 1 --fixedStep
```

`readCount` rescales the deeper library down to the shallower one: 100M versus 50M
reads receives factors 0.5 and 1, not 1 and 2. The common scale matters when adding
pseudocounts. Log2/ratio operations apply pseudocounts after scaling; choose their
units deliberately and save the value. In the released Rust implementation,
subtract also includes the pseudocounts: use equal values (they cancel) or zero.
Do not use its advertised add/mean/first/second operations: all fell through to
log2 in the tested release. reciprocal_ratio returned the inverse magnitude of
the documented result. Use separately generated tracks plus bigwigCompare for
those operations and inspect zero/missingness (below). `--skipZeroOverZero` omits bins where both
original signals are zero. Positive log2 values mean higher scaled treatment signal;
they do not establish differential binding, significance or absolute enrichment.

## Custom spike-in factors

A spike-in design requires its own reference, recovery assumptions, read assignment
and scaling derivation. RPGC does not implement spike-in normalization automatically.
Apply a justified factor with `--scaleFactor` and `--normalizeUsing None`.
**4.0.0 discrepancy:** the Rust source returns a non-unity manual factor before
computing normalization. A CPM+scaleFactor=2 probe produced 2, not twice CPM.
It therefore overrides, rather than multiplies, the requested normalization in
this release. Compute the desired combined factor explicitly instead.

```bash
# Illustrative factor only; derive from the experiment before using.
bamCoverage -b chip.bam -o chip_spike.bw --normalizeUsing None \
    --scaleFactor 0.8 --extendReads 200
```

For bamCompare, manual factors are `--scaleFactors 0.5:1`; specify
`--scaleFactorsMethod None` and leave `--normalizeUsing None` for a pure custom scale.

## Correlation and PCA

`multiBamSummary` produces counts, not CPM. Pearson/Spearman correlation is invariant
to positive sample-wise multiplication, so library-size scaling alone does not
change either correlation. Region selection, zeros, outliers, nonlinear transforms
and sample composition do. Constant columns make correlation undefined.
PCA is sensitive to scaling and transforms: record `--transpose`, `--log2`,
`--rowCenter` and `--ntop`. There is no universal replicate correlation cutoff.

## Effective genome size and exclusions

Use the exact contig set, non-N/mappability method, read length and filtering policy
recorded for the experiment; see `effective_genome_sizes.md`. `--ignoreForNormalization`
excludes named chromosomes from the denominator, not automatically from output.
Blacklist semantics changed in the rewritten 4.0 tools; do not assume all legacy
QC commands apply the same region handling. Compare retained-read and interval counts.
GC correction intentionally adds/removes reads; do not subsequently deduplicate the
corrected BAM and erase the correction.

Sources: [bamCoverage](https://deeptools.readthedocs.io/en/latest/content/tools/bamCoverage.html),
[bamCompare](https://deeptools.readthedocs.io/en/latest/content/tools/bamCompare.html),
[released normalization source](https://github.com/deeptools/deepTools/blob/4.0.0/src/normalization.rs),
[released operation source](https://github.com/deeptools/deepTools/blob/4.0.0/src/calc.rs),
[4.0.0 release](https://github.com/deeptools/deepTools/releases/tag/4.0.0).

**Verified 4.0.0 limitation:** the legacy bigwigCompare writer can drop a final
zero-valued run (an identical-track log2 comparison produced an empty bigWig).
Use `--fixedStep` to retain zero bins and inspect output coverage/missingness.

For shifted ATAC alignments, this skill uses CPM. The tested 4.0.0 alignmentSieve
output lacked stored sequences; RPGC without extension then produced nonfinite
coverage. Also check for zero retained reads in each RNA strand before normalizing:
an unrepresented strand produced NaN CPM output instead of a useful track.

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":6415,"sha256":"97b7d596f0425502a18b884d4c52311b5c62813cb223607a00208895eb4e0183"} -->
````markdown
# deepTools 4.0.0 review and verification

Reviewed 2026-09-30 against official rolling documentation, the released 4.0.0
source and installed console entry points. The tested environment is Python 3.13
on macOS; deepTools requires Python >=3.12. No remote scientific service or user
data is required: these are local CLI and file-format contracts, not REST APIs.

## Contracts verified

| Surface | Verified behavior / correction |
| --- | --- |
| Installation | 4.0.0 supplies Rust-backed commands and macOS/Linux wheels; old 3.5.6 assumptions no longer apply |
| BAM coverage/comparison/summary | Shared read options removed --ignoreDuplicates; use already-marked duplicate flags with --samFlagExclude 1024; scaling is exact without --exactScaling |
| bamCompare | --scaleFactorsMethod accepts readCount/None, not SES; Rust RPGC ratio matches bamCoverage on a fixture despite docs claiming rejection; use --normalizeUsing separately from scaleFactorsMethod |
| Released arithmetic | BPM equals CPM; non-unity bamCoverage scaleFactor overrides normalization; bamCompare add/mean/first/second fall through to log2 and reciprocal_ratio has inverted magnitude |
| plotCorrelation | --whatToPlot heatmap/scatterplot, not --whatToShow (which belongs to plotHeatmap) |
| plotProfile | No --xAxisLabel; use supported reference/start/end labels |
| alignmentSieve | --ATACshift uses proper pairs; --ignoreDuplicates is flag based; shifting removes stored sequence; sort and index output |
| Shifted ATAC coverage | RPGC without extension yielded nonfinite signal on the shifted BAM; template uses CPM and validates output |
| RNA strands | dUTP transcript orientation; CPM on a strand with zero retained reads yielded nonfinite signal, so confirm strand counts first |
| computeMatrix | BED6 strands determine TSS orientation; reference-point and scale-regions numeric matrices checked |
| computeMatrixOperations | subset selects sample labels, not numeric indices; cbind matches BED6 identity against first matrix |
| multiBigwigSummary | --bwfiles, no BAM filtering flags; BED-region means verified; summary rows follow genomic order, not necessarily the input BED order |
| GC tools | computeGCBias needs --GCbiasFrequenciesFile, not --frequenciesFile; correction intentionally adds/removes reads |
| estimateReadFiltering | Samples bins via --binSize/--distanceBetweenBins, no --sampleSize or fragment-length filters; coordinate duplicates differ from marked duplicates |
| bigwigAverage / bigwigCompare | Released shared writer can omit final zero runs; fixedStep works for bigwigCompare; bigwigAverage lacks that switch |
| Genome sizes | Rolling table differs from tagged 4.0.0 values; record exact FASTA/contigs and method rather than treating assembly names as universal integers |

Remaining legacy read-processing code still differs from the Rust-backed commands.
In particular, help text about blacklist resolution can be inherited from a shared
parser without proving identical implementation behavior. Use a small interval
fixture to establish boundary behavior for the exact combination being used.
The skill does not recommend reproducing 3.5 analyses by silently changing to 4.0.

## Execution evidence

`tests/deeptools/test_runtime.py` creates tiny coordinate-sorted paired BAMs and
constant bigWigs. It checks retained-read CPM/RPKM/RPGC scaling, duplicate flags,
identical BAM log ratios, separate CPM normalization, plus/minus TSS order, region
scaling, sample-label subset, bigWig averaging/comparison, BED summaries, CSI index
validation and nonfinite/corrupt input rejection. The four generated workflows
execute to real BAM/bigWig/matrix/PNG outputs when external samtools is present.
RPGC output rounding required an absolute 0.005 numeric tolerance in this fixture.

The validator now decodes all BAM alignments and tests index access, checks every
BED interval (including gzip, metadata lines and late malformed rows), and opens
bigWig indexes. It checks the binary summary before native access: pyBigWig.header()
segfaulted on the nonfinite summary from the empty-strand coverage experiment.
It does not call that unsafe header path. It does not exhaustively inspect every
bigWig block, BED12 exon topology, index freshness, genome identity, or scientific
suitability. Compare reference dictionaries and provenance separately.

Not executed: real genome-scale sequencing analyses, GC correction with a reference
2bit genome, all visualization combinations, Linux/HPC/conda installs, or every
possible blacklist/missing-data boundary. GC examples remain illustrative. Generated
ChIP QC assumes paired-end samples for fragment-size analysis; expression and
differential binding require separate inferential workflows.

## Official sources

- [4.0.0 release notes](https://github.com/deeptools/deepTools/releases/tag/4.0.0)
- [PyPI release metadata](https://pypi.org/pypi/deeptools/4.0.0/json)
- [CLI overview](https://deeptools.readthedocs.io/en/latest/content/list_of_tools.html)
- [Released normalization source](https://github.com/deeptools/deepTools/blob/4.0.0/src/normalization.rs)
- [Released operation source](https://github.com/deeptools/deepTools/blob/4.0.0/src/calc.rs)
- [Released CLI source](https://github.com/deeptools/deepTools/tree/4.0.0/deeptools)
- [bamCoverage](https://deeptools.readthedocs.io/en/latest/content/tools/bamCoverage.html)
- [bamCompare](https://deeptools.readthedocs.io/en/latest/content/tools/bamCompare.html)
- [alignmentSieve](https://deeptools.readthedocs.io/en/latest/content/tools/alignmentSieve.html)
- [computeMatrix](https://deeptools.readthedocs.io/en/latest/content/tools/computeMatrix.html)
- [matrix operations](https://deeptools.readthedocs.io/en/latest/content/tools/computeMatrixOperations.html)
- [plotCorrelation](https://deeptools.readthedocs.io/en/latest/content/tools/plotCorrelation.html)
- [plotPCA](https://deeptools.readthedocs.io/en/latest/content/tools/plotPCA.html)
- [plotProfile](https://deeptools.readthedocs.io/en/latest/content/tools/plotProfile.html)
- [plotHeatmap](https://deeptools.readthedocs.io/en/latest/content/tools/plotHeatmap.html)
- [pyBigWig](https://github.com/deeptools/pyBigWig)
- [pysam](https://pysam.readthedocs.io/en/stable/api.html)

Rolling docs sometimes expose stale 3.5.6 content or fail to fetch (observed for the
GC pages); installed 4.0.0 help and released source were used to settle those flags.

````

<a id="resource-b1717a8a9b946110"></a>

### `references/tools_reference.md`

<!-- embedded-resource: {"path":"references/tools_reference.md","encoding":"utf-8","bytes":24602,"sha256":"10252f10461afddf8c8d3cf74655a6ae749aa382545cae51ddb2e1ee80a7cbde"} -->
````markdown
# deepTools Complete Tool Reference

Targets the released deepTools 4.0.0 commands. This is a reference for the main CLI tools; run each command/subcommand with `--help` for its complete parser. Examples are templates. See `review.md` for executed tests and limits.

## BAM and bigWig File Processing Tools

### multiBamSummary

Computes read coverages for genomic regions across multiple BAM files, outputting compressed numpy arrays for downstream correlation and PCA analysis.

**Modes:**
- **bins**: Genome-wide analysis using consecutive equal-sized windows (default 10kb)
- **BED-file**: Restricts analysis to user-specified genomic regions

**Key Parameters:**
- `--bamfiles, -b`: Indexed BAM files (space-separated, required)
- `--outFileName, -o`: Output coverage matrix file (required)
- `--BED`: Region specification file (BED-file mode only)
- `--binSize`: Window size in bases (default: 10,000)
- `--labels`: Custom sample identifiers
- `--minMappingQuality`: Quality threshold for read inclusion
- `--numberOfProcessors, -p`: Parallel processing cores
- `--extendReads`: Fragment size extension
- `--samFlagExclude 1024`: Exclude already-marked duplicate alignments (0x400)
- `--outRawCounts`: Export tab-delimited file with coordinate columns and per-sample counts

**Output:** Compressed numpy array (.npz) for plotCorrelation and plotPCA

**Common Usage:**
```bash
# Genome-wide comparison
multiBamSummary bins --bamfiles sample1.bam sample2.bam -o results.npz

# Peak region comparison
multiBamSummary BED-file --BED peaks.bed --bamfiles sample1.bam sample2.bam -o results.npz
```

---

### multiBigwigSummary

Similar to multiBamSummary but operates on bigWig files instead of BAM files. Used for comparing coverage tracks across samples.

**Modes:**
- **bins**: Genome-wide analysis
- **BED-file**: Region-specific analysis

**Key Parameters:** `--bwfiles, -b` for bigWigs; `--BED` for BED-file mode; `--binSize`, `--outRawCounts`, labels and processors. BAM read/flag/extension options do not apply

---

### bamCoverage

Converts BAM alignment files into normalized coverage tracks in bigWig or bedGraph formats. Calculates coverage as number of reads per bin.

**Key Parameters:**
- `--bam, -b`: Input BAM file (required)
- `--outFileName, -o`: Output filename (required)
- `--outFileFormat, -of`: Output type (bigwig or bedgraph)
- `--normalizeUsing`: Normalization method
  - **RPKM**: Reads Per Kilobase per Million mapped reads
  - **CPM**: Counts Per Million mapped reads
  - **BPM**: Numerically CPM in the released Rust implementation (despite different rolling-doc formula)
  - **RPGC**: Reads per genomic content (requires --effectiveGenomeSize)
  - **None**: No normalization (default)
- `--effectiveGenomeSize`: Mappable genome size (required for RPGC)
- `--binSize`: Resolution in base pairs (default: 50)
- `--extendReads, -e`: Extend reads to fragment length (recommended for ChIP-seq, NOT for RNA-seq)
- `--centerReads`: Center reads at fragment length for sharper signals
- `--samFlagExclude 1024`: Exclude already-marked duplicates; no coordinate deduplication
- `--minMappingQuality`: Filter reads below quality threshold
- `--minFragmentLength / --maxFragmentLength`: Fragment length filtering
- `--smoothLength`: Window averaging for noise reduction
- `--MNase`: Analyze MNase-seq data for nucleosome positioning
- `--Offset`: Position-specific offsets (useful for RiboSeq, GROseq)
- `--filterRNAstrand`: Separate forward/reverse strand reads
- `--ignoreForNormalization`: Exclude chromosomes from normalization (e.g., sex chromosomes)
- `--numberOfProcessors, -p`: Parallel processing

**Important Notes:**
- For RNA-seq: Do NOT use --extendReads (would extend over splice junctions)
- `--filterRNAstrand` assumes common dUTP/NSR/NNSR reverse-stranded libraries; verify library orientation before interpreting forward/reverse tracks
- For ChIP-seq: Use --extendReads with smaller bin sizes
- Never apply --samFlagExclude 1024 after GC bias correction

**Common Usage:**
```bash
# Basic coverage with RPKM normalization
bamCoverage --bam input.bam --outFileName coverage.bw --normalizeUsing RPKM

# ChIP-seq with extension
bamCoverage --bam chip.bam --outFileName chip_coverage.bw \
    --binSize 10 --extendReads 200 --samFlagExclude 1024

# Strand-specific RNA-seq
bamCoverage --bam rnaseq.bam --outFileName forward.bw \
    --filterRNAstrand forward
```

---

### bamCompare

Compares two BAM files by generating bigWig or bedGraph files, normalizing for sequencing depth differences. Processes genome in equal-sized bins and performs per-bin calculations.

**Comparison Methods:**
- **log2** (default): Log2 ratio of samples
- **ratio**: Direct ratio calculation
- **subtract**: Difference between files
- **add/mean/first/second**: Advertised by the parser but fell through to log2 in 4.0.0; use bamCoverage plus bigwigCompare for these operations
- **reciprocal_ratio**: Released Rust behavior reverses the documented magnitude; do not rely on this option for signed fold changes

**Scaling/normalization:**
- `--scaleFactorsMethod readCount` (default) or `None`; SES is removed in 4.0.0.
- For `--normalizeUsing RPKM`, `CPM`, or `BPM`, set `--scaleFactorsMethod None`.
- The released Rust command accepts RPGC with --effectiveGenomeSize; tiny-fixture ratio scaling passed, contradicting the rolling docs note that it exits.
- Separate bamCoverage tracks followed by bigwigCompare make RPGC normalization easier to inspect. Rust operations round output to two decimals; unequal pseudocounts also affect subtract.

**Key Parameters:**
- `--bamfile1, -b1`: First BAM file (required)
- `--bamfile2, -b2`: Second BAM file (required)
- `--outFileName, -o`: Output filename (required)
- `--outFileFormat`: bigwig or bedgraph
- `--operation`: Comparison method (see above)
- `--scaleFactorsMethod`: readCount or None (separate from --normalizeUsing)
- `--binSize`: Bin width for output (default: 50bp)
- `--pseudocount`: Avoid division by zero (default: 1)
- `--extendReads`: Extend reads to fragment length
- `--samFlagExclude 1024`: Exclude already-marked duplicate alignments
- `--minMappingQuality`: Quality threshold
- `--numberOfProcessors, -p`: Parallelization

**Common Usage:**
```bash
# Log2 ratio of treatment vs control
bamCompare -b1 treatment.bam -b2 control.bam -o log2ratio.bw

# Subtract control from treatment
bamCompare -b1 treatment.bam -b2 control.bam -o difference.bw \
    --operation subtract --scaleFactorsMethod readCount
```

---

### correctGCBias / computeGCBias

**computeGCBias:** Identifies GC-content bias from sequencing and PCR amplification.

**correctGCBias:** Corrects BAM files for GC bias detected by computeGCBias.

**Key Parameters (computeGCBias):**
- `--bamfile, -b`: Input BAM file
- `--effectiveGenomeSize`: Mappable genome size
- `--genome, -g`: Reference genome in 2bit format
- `--fragmentLength, -l`: Fragment length (for single-end)
- `--biasPlot`: Output diagnostic plot
- `--GCbiasFrequenciesFile, -freq, -o`: Required output frequency table

**Key Parameters (correctGCBias):**
- `--bamfile, -b`: Input BAM file
- `--effectiveGenomeSize`: Mappable genome size
- `--genome, -g`: Reference genome in 2bit format
- `--GCbiasFrequenciesFile`: Frequencies from computeGCBias
- `--correctedFile, -o`: Output corrected BAM

**Important:** Never use --samFlagExclude 1024 after GC bias correction

---

### alignmentSieve

Filters BAM files by various quality metrics on-the-fly. Useful for creating filtered BAM files for specific analyses.

**Key Parameters:**
- `--bam, -b`: Input BAM file
- `--outFile, -o`: Output BAM file
- `--minMappingQuality`: Minimum mapping quality
- `--samFlagExclude 1024`: Exclude already-marked duplicates
- `--minFragmentLength / --maxFragmentLength`: Fragment length filters
- `--samFlagInclude / --samFlagExclude`: SAM flag filtering
- `--shift`: Shift reads (e.g., for ATACseq Tn5 correction)
- `--ATACshift`: Automatically shift for ATAC-seq data; equivalent to `--shift 4 -5 5 -4`
- `--BED`: Write BEDPE output instead of BAM/CRAM
- `--filterMetrics`: Save counts before/after filtering

**Important Notes:**
- `--shift` and `--ATACshift` use only properly paired reads.
- Adjust effective genome size if blacklisted regions are excluded before RPGC normalization.

---

### computeMatrix

Calculates scores per genomic region and prepares matrices for plotHeatmap and plotProfile. Processes bigWig score files and BED/GTF region files.

**Modes:**
- **reference-point**: Signal distribution relative to specific position (TSS, TES, or center)
- **scale-regions**: Signal across regions standardized to uniform lengths

**Key Parameters:**
- `-R`: Region file(s) in BED/GTF format (required)
- `-S`: BigWig score file(s) (required)
- `-o`: Output matrix file (required)
- `-b`: Upstream distance from reference point
- `-a`: Downstream distance from reference point
- `-m`: Region body length (scale-regions only)
- `-bs, --binSize`: Bin size for averaging scores
- `--skipZeros`: Skip regions with all zeros
- `--minThreshold / --maxThreshold`: Filter by signal intensity
- `--sortRegions`: ascend, descend, keep, no
- `--sortUsing`: mean, median, max, min, sum, region_length
- `--sortUsingSamples`: Limit sorting to selected sample columns
- `-p, --numberOfProcessors`: Parallel processing
- `--averageTypeBins`: Statistical method (mean, median, min, max, sum, std)

**Output Options:**
- `--outFileNameMatrix`: Export tab-delimited data
- `--outFileSortedRegions`: Save filtered/sorted BED file

**Important Notes:**
- Use `--sortRegions keep` if output order must match the input BED/GTF order.
- Matrices from deepTools 3.x include labels and are not backward compatible with pre-3.0 plotting tools.

**Common Usage:**
```bash
# TSS analysis
computeMatrix reference-point -S signal.bw -R genes.bed \
    -o matrix.gz -b 2000 -a 2000 --referencePoint TSS

# Scaled gene body
computeMatrix scale-regions -S signal.bw -R genes.bed \
    -o matrix.gz -b 1000 -a 1000 -m 3000
```

---

## Quality Control Tools

### plotFingerprint

Quality control tool primarily for ChIP-seq experiments. Assesses whether antibody enrichment was successful. Generates cumulative read coverage profiles to distinguish signal from noise.

**Key Parameters:**
- `--bamfiles, -b`: Indexed BAM files (required)
- `--plotFile, -plot, -o`: Output image filename (required)
- `--extendReads, -e`: Extend reads to fragment length
- `--samFlagExclude 1024`: Exclude already-marked duplicate alignments
- `--minMappingQuality`: Mapping quality filter
- `--centerReads`: Center reads at fragment length
- `--minFragmentLength / --maxFragmentLength`: Fragment filters
- `--outRawCounts`: Save per-bin read counts
- `--outQualityMetrics`: Output QC metrics; pair with --JSDsample control.bam for a control-based Jensen-Shannon distance and CHANCE statistics
- `--labels`: Custom sample names
- `--numberOfProcessors, -p`: Parallel processing

**Interpretation:**
- Ideal control: Straight diagonal line
- Strong ChIP: Steep rise towards highest rank (concentrated reads in few bins)
- Weak enrichment: Flatter curve approaching diagonal

**Common Usage:**
```bash
plotFingerprint -b input.bam chip1.bam chip2.bam \
    --labels Input ChIP1 ChIP2 -o fingerprint.png \
    --extendReads 200 --samFlagExclude 1024
```

---

### plotCoverage

Visualizes average read distribution across the genome. Shows genome coverage and helps determine if sequencing depth is adequate.

**Key Parameters:**
- `--bamfiles, -b`: BAM files to analyze (required)
- `--plotFile, -o`: Output plot filename (required)
- `--samFlagExclude 1024`: Exclude already-marked duplicate alignments (0x400)
- `--minMappingQuality`: Quality threshold
- `--outRawCounts`: Save underlying data
- `--labels`: Sample names
- `--numberOfSamples`: Number of positions to sample (default: 1,000,000)

---

### bamPEFragmentSize

Determines fragment length distribution for paired-end sequencing data. Essential QC to verify expected fragment sizes from library preparation.

**Key Parameters:**
- `--bamfiles, -b`: BAM files (required)
- `--histogram, -hist`: Output histogram filename (required)
- `--plotTitle, -T`: Plot title
- `--maxFragmentLength`: Maximum length to consider (default: 0, displayed histogram limit is twice the mean fragment length)
- `--logScale`: Use logarithmic Y-axis
- `--outRawFragmentLengths`: Save raw fragment lengths

---

### plotCorrelation

Analyzes sample correlations from multiBamSummary or multiBigwigSummary outputs. Shows how similar different samples are.

**Correlation Methods:**
- **Pearson**: Linear association; sensitive to outliers, without a normality requirement for computing the coefficient
- **Spearman**: Rank-based monotonic association; inspect ties and the region/zero selection policy

**Visualization Options:**
- **heatmap**: Color intensity with hierarchical clustering (complete linkage)
- **scatterplot**: Pairwise scatter plots with correlation coefficients

**Key Parameters:**
- `--corData, -in`: Input matrix from multiBamSummary/multiBigwigSummary (required)
- `--corMethod`: pearson or spearman (required)
- `--whatToPlot`: heatmap or scatterplot (required)
- `--plotFile, -o`: Output filename (required)
- `--skipZeros`: Exclude zero-value regions
- `--removeOutliers`: Use median absolute deviation (MAD) filtering
- `--outFileCorMatrix`: Export correlation matrix
- `--labels`: Custom sample names
- `--plotTitle`: Plot title
- `--colorMap`: Color scheme (50+ options)
- `--plotNumbers`: Display correlation values on heatmap

**Common Usage:**
```bash
# Heatmap with Pearson correlation
plotCorrelation -in readCounts.npz --corMethod pearson \
    --whatToPlot heatmap -o correlation_heatmap.png --plotNumbers

# Scatterplot with Spearman correlation
plotCorrelation -in readCounts.npz --corMethod spearman \
    --whatToPlot scatterplot -o correlation_scatter.png
```

---

### plotPCA

Generates principal component analysis plots from multiBamSummary or multiBigwigSummary output. Displays sample relationships in reduced dimensionality.

**Key Parameters:**
- `--corData, -in`: Coverage file from multiBamSummary/multiBigwigSummary (required)
- `--plotFile, -o`: Output image (png, eps, pdf, svg) (required)
- `--outFileNameData`: Export PCA data (loadings/rotation and eigenvalues)
- `--labels, -l`: Custom sample labels
- `--plotTitle, -T`: Plot title
- `--plotHeight / --plotWidth`: Dimensions in centimeters
- `--colors`: Custom symbol colors
- `--markers`: Symbol shapes
- `--transpose`: Perform PCA on transposed matrix (rows=samples)
- `--ntop`: Use top N variable rows (default: 500; 0 uses all)
- `--PCs`: Components to plot (default: 1 2)
- `--log2`: Log2-transform data before analysis
- `--rowCenter`: Center each row at 0

**Common Usage:**
```bash
plotPCA -in readCounts.npz -o PCA_plot.png \
    -T "PCA of read counts" --transpose
```

---

## Visualization Tools

### plotHeatmap

Creates genomic region heatmaps from computeMatrix output. Generates publication-quality visualizations.

**Key Parameters:**
- `--matrixFile, -m`: Matrix from computeMatrix (required)
- `--outFileName, -o`: Output image (png, eps, pdf, svg) (required)
- `--outFileSortedRegions`: Save regions after filtering
- `--outFileNameMatrix`: Export matrix values
- `--interpolationMethod`: auto, nearest, bilinear, bicubic, gaussian
  - Default: nearest (≤1000 columns), bilinear (>1000 columns)
- `--dpi`: Figure resolution

**Clustering:**
- `--kmeans`: k-means clustering
- `--hclust`: Hierarchical clustering (slower for >1000 regions)
- `--silhouette`: Calculate cluster quality metrics

**Visual Customization:**
- `--heatmapHeight / --heatmapWidth`: Height 3-100 cm; width 1-100 cm
- `--whatToShow`: plot, heatmap, colorbar (combinations)
- `--alpha`: Transparency (0-1)
- `--colorMap`: 50+ color schemes
- `--colorList`: Custom gradient colors
- `--zMin / --zMax`: Intensity scale limits
- `--boxAroundHeatmaps`: yes/no (default: yes)

**Labels:**
- `--xAxisLabel / --yAxisLabel`: Axis labels
- `--regionsLabel`: Region set identifiers
- `--samplesLabel`: Sample names
- `--refPointLabel`: Reference point label
- `--startLabel / --endLabel`: Region boundary labels

**Common Usage:**
```bash
# Basic heatmap
plotHeatmap -m matrix.gz -o heatmap.png

# With clustering and custom colors
plotHeatmap -m matrix.gz -o heatmap.png \
    --kmeans 3 --colorMap RdBu --zMin -3 --zMax 3
```

---

### plotProfile

Generates profile plots showing scores across genomic regions using computeMatrix output.

**Key Parameters:**
- `--matrixFile, -m`: Matrix from computeMatrix (required)
- `--outFileName, -o`: Output image (png, eps, pdf, svg) (required)
- `--plotType`: lines, fill, se, std, overlapped_lines, heatmap
- `--colors`: Color palette (names or hex codes)
- `--plotHeight / --plotWidth`: Dimensions in centimeters
- `--yMin / --yMax`: Y-axis range
- `--averageType`: mean, median, min, max, std, sum

**Clustering:**
- `--kmeans`: k-means clustering
- `--hclust`: Hierarchical clustering
- `--silhouette`: Cluster quality metrics

**Labels:**
- `--plotTitle`: Main heading
- `--regionsLabel`: Region set identifiers
- `--samplesLabel`: Sample names
- `--startLabel / --endLabel`: Region boundary labels (scale-regions mode)

**Output Options:**
- `--outFileNameData`: Export data as tab-separated values
- `--outFileSortedRegions`: Save filtered/sorted regions as BED

**Common Usage:**
```bash
# Line plot
plotProfile -m matrix.gz -o profile.png --plotType lines

# With standard error shading
plotProfile -m matrix.gz -o profile.png --plotType se \
    --colors blue red green
```

---

### plotEnrichment

Calculates and visualizes signal enrichment across genomic regions. Measures percentage of alignments overlapping region groups. This is read/alignment overlap unless a fragment-counting policy is supplied; report the numerator, denominator and paired-mate selection before calling it FRiP.

**Key Parameters:**
- `--bamfiles, -b`: Indexed BAM files (required)
- `--BED`: Region files in BED/GTF format (required)
- `--plotFile, -o`: Output visualization (png, pdf, eps, svg)
- `--labels, -l`: Custom sample identifiers
- `--outRawCounts`: Export numerical data
- `--perSample`: Group by sample instead of feature (default)
- `--regionLabels`: Custom region names

**Read Processing:**
- `--minFragmentLength / --maxFragmentLength`: Fragment filters
- `--minMappingQuality`: Quality threshold
- `--samFlagInclude / --samFlagExclude`: SAM flag filters
- `--samFlagExclude 1024`: Exclude already-marked duplicates
- `--centerReads`: Center reads for sharper signal

**Common Usage:**
```bash
plotEnrichment -b Input.bam H3K4me3.bam \
    --BED peaks_up.bed peaks_down.bed \
    --regionLabels "Up regulated" "Down regulated" \
    -o enrichment.png
```

---

## Miscellaneous Tools

### bigwigAverage

Averages multiple bigWig tracks by partitioning the genome into equal-sized bins, optionally applying scale factors before averaging.

**Key Parameters:**
- `--bigwigs, -b`: Input bigWig files
- `--outFileName, -o`: Output file name
- `--outFileFormat, -of`: bigwig or bedgraph
- `--scaleFactors`: Colon-separated scale factors, such as `0.7:1`
- `--skipNonCoveredRegions, --skipNAs`: Skip missing regions instead of treating them as zero
- `--binSize, -bs`: Bin size for averaging
- `--region, -r`: Limit processing to a test region
- `--blackListFileName, -bl`: Exclude blacklisted regions
- `--numberOfProcessors, -p`: Parallel processing

**Common Usage:**
```bash
bigwigAverage -b rep1.bw rep2.bw -o average.bw \
    --scaleFactors 1:0.9 --binSize 50
```

The released legacy writer can omit trailing zero-valued runs in this command too;
there is no `--fixedStep` switch on bigwigAverage. Validate zero/missingness behavior
for the data. For exactly two tracks, `bigwigCompare --operation mean --fixedStep`
is an alternative that preserves zero bins.

---

### computeMatrixOperations

Advanced matrix manipulation tool for combining or subsetting matrices from computeMatrix. Enables complex multi-sample, multi-region analyses.

**Operations:**
- `cbind`: Combine matrices column-wise
- `rbind`: Combine matrices row-wise
- `subset`: Extract specific samples or regions
- `filterStrand`: Keep only regions on specific strand
- `filterValues`: Apply signal intensity filters
- `sort`: Order regions by various criteria
- `dataRange`: Report min/max values

**Common Usage:**
```bash
# Combine matrices
computeMatrixOperations cbind -m matrix1.gz matrix2.gz -o combined.gz

# Extract specific samples
computeMatrixOperations info -m matrix.gz
# Select the actual sample labels printed above, not zero-based indices.
computeMatrixOperations subset -m matrix.gz --samples sample1 sample3 -o subset.gz
```

---

### estimateReadFiltering

Predicts the impact of various filtering parameters without actually filtering. Helps optimize filtering strategies before running full analyses.

**Key Parameters:**
- `--bamfiles, -b`: BAM files to analyze
- `--binSize`: Bin size for analysis
- `--distanceBetweenBins`: Spacing between sampled bins

**Filtration Options to Test:**
- `--minMappingQuality`: Test quality thresholds
- `--samFlagExclude 1024`: Assess marked-duplicate filtering; legacy --ignoreDuplicates estimates coordinate duplicates separately

---

## Common Parameters Across Tools

Many deepTools commands share these filtering and performance options:

**Read Filtering:**
- `--samFlagExclude 1024`: Exclude marked duplicates after upstream duplicate marking
- `--minMappingQuality`: Filter by alignment confidence
- `--samFlagInclude / --samFlagExclude`: SAM format filtering
- `--minFragmentLength / --maxFragmentLength`: Fragment length bounds

**Performance:**
- `--numberOfProcessors, -p`: Enable parallel processing
- `--region`: Process specific genomic regions (chr:start:end)

**Read Processing:**
- `--extendReads`: Extend to fragment length
- `--centerReads`: Center at fragment midpoint
- `--samFlagExclude 1024`: Exclude marked duplicates; not a uniqueness/mappability filter


## Version-sensitive details

- `alignmentSieve --ignoreDuplicates` still exists in 4.0.0, but uses marked
  duplicate flags. `estimateReadFiltering --ignoreDuplicates` still estimates coordinate duplicates;
  the plotting/QC commands using shared read options no longer accept that flag. The examples consistently use `--samFlagExclude 1024`
  to specify a single marked-duplicate policy.
- Rust-backed bamCoverage/bamCompare/multiBamSummary/computeMatrix/alignmentSieve
  changed blacklist handling; do not assume legacy QC commands share their semantics.
- In computeMatrix, zero signal is different from missing data. `--skipZeros`
  changes the region population. `--missingDataAsZero` is an explicit biological
  assumption and no longer fills beyond-chromosome bins in 4.0.
- TSS/TES orientation requires strand-aware BED6 or suitable GTF. BED3 has no
  strand. Keep region order and sample labels when comparing separate matrices.
- Clustering a heatmap does not persist clusters into the original matrix:
  retain `--outFileSortedRegions`, or apply consistent clustering/row order to
  profiles. A sequential colormap suits nonnegative coverage; diverging maps
  with symmetric limits suit a signed log-ratio matrix, not ordinary RPGC.
- `bamPEFragmentSize --maxFragmentLength` sets the histogram display limit, not
  a BAM filtering threshold.

## bigwigCompare

Use `-b1`, `-b2`, `-o`, `--operation`, `--scaleFactors` and `--pseudocount` to
compare already-normalized tracks. Missing values default to zero unless
`--skipNonCoveredRegions` is chosen. Do not silently treat missing data as absent
biological signal. `--skipZeroOverZero` is evaluated before pseudocount addition.

```bash
bigwigCompare -b1 treatment.bw -b2 control.bw -o ratio.bw \
    --operation log2 --pseudocount 1 --binSize 50 --fixedStep
```

Official contracts: [tool index](https://deeptools.readthedocs.io/en/latest/content/list_of_tools.html),
[4.0.0 source](https://github.com/deeptools/deepTools/tree/4.0.0/deeptools).

**Verified 4.0.0 limitation:** the legacy bigwigCompare writer can drop a final
zero-valued run (an identical-track log2 comparison produced an empty bigWig).
Use `--fixedStep` to retain zero bins and inspect output coverage/missingness.

In 4.0.0, alignmentSieve shifting removes stored read sequences. In the synthetic
check, subsequent RPGC coverage without extension produced nonfinite values.
The shifted-alignment workflow uses CPM and validates output; these BAMs are not
sequence-preserving replacements for the original alignments.

````

<a id="resource-87638ec0985efc91"></a>

### `references/workflows.md`

<!-- embedded-resource: {"path":"references/workflows.md","encoding":"utf-8","bytes":12061,"sha256":"503f2e6332a3a01af8c96321d1de3dc584b75d55437ea0fa60c0e72c5eae4939"} -->
````markdown
# deepTools Common Workflows

These deepTools 4.0.0 commands are templates. The four generated workflows and selected numeric contracts were exercised on tiny synthetic inputs; arbitrary data/plot variants remain illustrative. GC correction is illustrative and requires a matching 2bit genome. Inputs must be coordinate-sorted/indexed and duplicate-marked before `--samFlagExclude 1024`. The 200 bp extension is an example, not a measured fragment length. TSS requires strand-aware BED6/GTF; use matching assemblies and an effective genome size derived for the actual reference.

## ChIP-seq Quality Control Workflow

Complete quality control assessment for ChIP-seq experiments.

### Step 1: Initial Correlation Assessment

Compare replicates and samples to verify experimental quality:

```bash
# Generate coverage matrix across genome
multiBamSummary bins \
    --bamfiles Input1.bam Input2.bam ChIP1.bam ChIP2.bam \
    --labels Input_rep1 Input_rep2 ChIP_rep1 ChIP_rep2 \
    -o readCounts.npz \
    --numberOfProcessors 8

# Create correlation heatmap
plotCorrelation \
    -in readCounts.npz \
    --corMethod pearson \
    --whatToPlot heatmap \
    --plotFile correlation_heatmap.png \
    --plotNumbers

# Generate PCA plot
plotPCA \
    -in readCounts.npz \
    -o PCA_plot.png \
    -T "PCA of ChIP-seq samples"
```

**Expected Results:**
- Replicates should cluster together
- Input samples should be distinct from ChIP samples

---

### Step 2: Coverage and Depth Assessment

```bash
# Check sequencing depth and coverage
plotCoverage \
    --bamfiles Input1.bam ChIP1.bam ChIP2.bam \
    --labels Input ChIP_rep1 ChIP_rep2 \
    --plotFile coverage.png \
    --samFlagExclude 1024 \
    --numberOfProcessors 8
```

**Interpretation:** Assess whether sequencing depth is adequate for downstream analysis.

---

### Step 3: Fragment Size Validation (Paired-end)

```bash
# Verify expected fragment sizes
bamPEFragmentSize \
    --bamfiles Input1.bam ChIP1.bam ChIP2.bam \
    --histogram fragmentSizes.png \
    --plotTitle "Fragment Size Distribution"
```

**Expected Results:** Fragment sizes should match library preparation protocols (typically 200-600bp for ChIP-seq).

---

### Step 4: GC Bias Detection and Correction

```bash
# Compute GC bias
computeGCBias \
    --bamfile ChIP1.bam \
    --effectiveGenomeSize 2913022398 \
    --genome genome.2bit \
    --fragmentLength 200 \
    --biasPlot GCbias.png \
    --GCbiasFrequenciesFile freq.txt

# If bias detected, correct it
correctGCBias \
    --bamfile ChIP1.bam \
    --effectiveGenomeSize 2913022398 \
    --genome genome.2bit \
    --GCbiasFrequenciesFile freq.txt \
    --correctedFile ChIP1_GCcorrected.bam
```

**Note:** Only correct if significant bias is observed. Do NOT use `--samFlagExclude 1024` with GC-corrected files.

---

### Step 5: ChIP Signal Strength Assessment

```bash
# Evaluate ChIP enrichment quality
plotFingerprint \
    --bamfiles Input1.bam ChIP1.bam ChIP2.bam \
    --labels Input ChIP_rep1 ChIP_rep2 \
    --plotFile fingerprint.png \
    --extendReads 200 \
    --samFlagExclude 1024 \
    --numberOfProcessors 8 \
    --outQualityMetrics fingerprint_metrics.txt
```

**Interpretation:**
- Strong ChIP: Steep rise in cumulative curve
- Weak enrichment: Curve close to diagonal (input-like)

---

## ChIP-seq Analysis Workflow

Complete workflow from BAM files to publication-quality visualizations.

### Step 1: Generate Normalized Coverage Tracks

```bash
# Input control
bamCoverage \
    --bam Input.bam \
    --outFileName Input_coverage.bw \
    --normalizeUsing RPGC \
    --effectiveGenomeSize 2913022398 \
    --binSize 10 \
    --extendReads 200 \
    --samFlagExclude 1024 \
    --numberOfProcessors 8

# ChIP sample
bamCoverage \
    --bam ChIP.bam \
    --outFileName ChIP_coverage.bw \
    --normalizeUsing RPGC \
    --effectiveGenomeSize 2913022398 \
    --binSize 10 \
    --extendReads 200 \
    --samFlagExclude 1024 \
    --numberOfProcessors 8
```

---

### Step 2: Create Log2 Ratio Track

```bash
# Compare ChIP to Input
bamCompare \
    --bamfile1 ChIP.bam \
    --bamfile2 Input.bam \
    --outFileName ChIP_vs_Input_log2ratio.bw \
    --operation log2 \
    --scaleFactorsMethod readCount \
    --binSize 10 \
    --extendReads 200 \
    --samFlagExclude 1024 \
    --numberOfProcessors 8
```

**Result:** Log2 ratio track showing enrichment (positive values) and depletion (negative values).

---

### Step 3: Compute Matrix Around TSS

```bash
# Prepare data for heatmap/profile around transcription start sites
computeMatrix reference-point \
    --referencePoint TSS \
    --scoreFileName ChIP_coverage.bw \
    --regionsFileName genes.bed \
    --beforeRegionStartLength 3000 \
    --afterRegionStartLength 3000 \
    --binSize 10 \
    --sortRegions descend \
    --sortUsing mean \
    --outFileName matrix_TSS.gz \
    --outFileNameMatrix matrix_TSS.tab \
    --numberOfProcessors 8
```

---

### Step 4: Generate Heatmap

```bash
# Create heatmap around TSS
plotHeatmap \
    --matrixFile matrix_TSS.gz \
    --outFileName heatmap_TSS.png \
    --colorMap YlOrRd \
    --whatToShow 'plot, heatmap and colorbar' \
    --yAxisLabel "Genes" \
    --xAxisLabel "Distance from TSS (bp)" \
    --refPointLabel "TSS" \
    --heatmapHeight 15 \
    --kmeans 3
```

---

### Step 5: Generate Profile Plot

```bash
# Create meta-profile around TSS
plotProfile \
    --matrixFile matrix_TSS.gz \
    --outFileName profile_TSS.png \
    --plotType lines \
    --perGroup \
    --colors blue \
    --plotTitle "ChIP-seq signal around TSS" \
    --yAxisLabel "Average signal" \
    --refPointLabel "TSS"
```

---

### Step 6: Enrichment at Peaks

```bash
# Calculate enrichment in peak regions
plotEnrichment \
    --bamfiles Input.bam ChIP.bam \
    --BED peaks.bed \
    --labels Input ChIP \
    --plotFile enrichment.png \
    --outRawCounts enrichment_counts.tab \
    --extendReads 200 \
    --samFlagExclude 1024
```

---

## RNA-seq Coverage Workflow

Generate strand-specific coverage tracks for RNA-seq data.

### Forward Strand

```bash
bamCoverage \
    --bam rnaseq.bam \
    --outFileName forward_coverage.bw \
    --filterRNAstrand forward \
    --normalizeUsing CPM \
    --binSize 1 \
    --numberOfProcessors 8
```

### Reverse Strand

```bash
bamCoverage \
    --bam rnaseq.bam \
    --outFileName reverse_coverage.bw \
    --filterRNAstrand reverse \
    --normalizeUsing CPM \
    --binSize 1 \
    --numberOfProcessors 8
```

**Important:** Do NOT use `--extendReads` for RNA-seq (would extend over splice junctions). `--filterRNAstrand` assumes common dUTP/NSR/NNSR reverse-stranded library prep; for other chemistries, confirm orientation or use SAM flag filters.

---

## Multi-Sample Comparison Workflow

Compare multiple ChIP-seq samples (e.g., different conditions or time points).

### Step 1: Generate Coverage Files

```bash
# For each sample
for sample in Control_ChIP Treated_ChIP; do
    bamCoverage \
        --bam ${sample}.bam \
        --outFileName ${sample}.bw \
        --normalizeUsing RPGC \
        --effectiveGenomeSize 2913022398 \
        --binSize 10 \
        --extendReads 200 \
        --samFlagExclude 1024 \
        --numberOfProcessors 8
done
```

---

### Step 2: Compute Multi-Sample Matrix

```bash
computeMatrix scale-regions \
    --scoreFileName Control_ChIP.bw Treated_ChIP.bw \
    --regionsFileName genes.bed \
    --beforeRegionStartLength 1000 \
    --afterRegionStartLength 1000 \
    --regionBodyLength 3000 \
    --binSize 10 \
    --sortRegions descend \
    --sortUsing mean \
    --outFileName matrix_multi.gz \
    --numberOfProcessors 8
```

---

### Step 3: Multi-Sample Heatmap

```bash
plotHeatmap \
    --matrixFile matrix_multi.gz \
    --outFileName heatmap_comparison.png \
    --colorMap Blues \
    --whatToShow 'plot, heatmap and colorbar' \
    --samplesLabel Control Treated \
    --yAxisLabel "Genes" \
    --heatmapHeight 15 \
    --kmeans 4
```

---

### Step 4: Multi-Sample Profile

```bash
plotProfile \
    --matrixFile matrix_multi.gz \
    --outFileName profile_comparison.png \
    --plotType lines \
    --perGroup \
    --colors blue red \
    --samplesLabel Control Treated \
    --plotTitle "ChIP-seq signal comparison" \
    --startLabel "TSS" \
    --endLabel "TES"
```

---

## ATAC-seq Workflow

Specialized workflow for ATAC-seq data with Tn5 offset correction.

### Step 1: Shift Reads for Tn5 Correction

```bash
alignmentSieve \
    --bam atacseq.bam \
    --outFile atacseq_shifted.bam \
    --ATACshift \
    --minFragmentLength 38 \
    --maxFragmentLength 2000 \
    --samFlagExclude 1024
```

**Note:** `--ATACshift` is equivalent to `--shift 4 -5 5 -4` and uses only properly paired fragments. Do not shift twice. Sort and index before the next step, since shifted positions can invalidate coordinate order:

```bash
samtools sort -o atacseq_shifted.sorted.bam atacseq_shifted.bam
samtools index atacseq_shifted.sorted.bam
```

The coverage below covers shifted alignments, not single-base Tn5 insertions; an insertion-count analysis needs its own explicit endpoint definition.

---

### Step 2: Generate Coverage Track

```bash
bamCoverage \
    --bam atacseq_shifted.sorted.bam \
    --outFileName atacseq_coverage.bw \
    --normalizeUsing CPM \
    --binSize 1 \
    --numberOfProcessors 8
```

---

### Step 3: Fragment Size Analysis

```bash
bamPEFragmentSize \
    --bamfiles atacseq.bam \
    --histogram fragmentSizes_atac.png \
    --maxFragmentLength 1000
```

**Interpretation:** Examine the unshifted fragment distribution for subnucleosomal and nucleosomal modes. Approximate 50/200/400 bp modes are illustrative, not universal QC thresholds.

---

## Peak Region Analysis Workflow

Analyze ChIP-seq signal specifically at peak regions.

### Step 1: Matrix at Peaks

```bash
computeMatrix reference-point \
    --referencePoint center \
    --scoreFileName ChIP_coverage.bw \
    --regionsFileName peaks.bed \
    --beforeRegionStartLength 2000 \
    --afterRegionStartLength 2000 \
    --binSize 10 \
    --outFileName matrix_peaks.gz \
    --numberOfProcessors 8
```

---

### Step 2: Heatmap at Peaks

```bash
plotHeatmap \
    --matrixFile matrix_peaks.gz \
    --outFileName heatmap_peaks.png \
    --colorMap YlOrRd \
    --refPointLabel "Peak Center" \
    --heatmapHeight 15 \
    --sortUsing max
```

---

## Troubleshooting Common Issues

### Issue: Out of Memory
**Solution:** Use `--region` parameter to process chromosomes individually:
```bash
bamCoverage --bam input.bam -o chr1.bw --region chr1
```

### Issue: BAM Index Missing
**Solution:** Index BAM files before running deepTools:
```bash
samtools index input.bam
```

### Issue: Slow Processing
**Solution:** Increase `--numberOfProcessors`:
```bash
# Use 8 cores instead of default
--numberOfProcessors 8
```

### Issue: bigWig Files Too Large
**Solution:** Increase bin size:
```bash
--binSize 50  # or larger (default is 10-50)
```

---

## Performance Tips

1. **Use multiple processors:** Set `--numberOfProcessors` within the scheduler allocation
2. **Process regions:** Use `--region` for testing or memory-limited environments
3. **Adjust bin size:** Larger bins = faster processing and smaller files
4. **Pre-filter BAM files:** Use `alignmentSieve` to create filtered BAM files once, then reuse
5. **Use bigWig over bedGraph:** bigWig format is compressed and faster to process

---

## Best Practices

1. **Always check QC first:** Run correlation, coverage, and fingerprint analysis before proceeding
2. **Document parameters:** Save command lines for reproducibility
3. **Use consistent normalization:** Apply same normalization method across samples in a comparison
4. **Verify reference genome match:** Ensure BAM files and region files use same genome build
5. **Check strand orientation:** For RNA-seq, verify correct strand orientation
6. **Test on small regions first:** Use `--region chr1:1:1000000` for testing parameters
7. **Keep intermediate files:** Save matrices for regenerating plots with different settings

````

<a id="resource-148b239bc16055ef"></a>

### `scripts/validate_files.py`

<!-- embedded-resource: {"path":"scripts/validate_files.py","encoding":"utf-8","bytes":10003,"sha256":"2b1349d8565b08ee72fc938d3506991aeb7c181ffb4e7ded7d6177e765610d77"} -->
````python
#!/usr/bin/env python3
"""
deepTools File Validation Script

Validates BAM, bigWig, and BED files for deepTools analysis.
Checks for file existence, proper indexing, and basic format requirements.
"""

import os
import sys
import argparse
import gzip
import math
import struct
from pathlib import Path


def check_file_exists(filepath):
    """Check if file exists and is readable."""
    if not Path(filepath).is_file():
        return False, f"File not found: {filepath}"
    if not os.access(filepath, os.R_OK):
        return False, f"File not readable: {filepath}"
    return True, f"[OK] File exists: {filepath}"


def check_bam_index(bam_file):
    """Check index presence only; check_bam_file validates its readability."""
    path = Path(bam_file)
    for index in (Path(str(path) + ".bai"), path.with_suffix(".bai"),
                  Path(str(path) + ".csi"), path.with_suffix(".csi")):
        if index.is_file():
            return True, f"[OK] BAM index found: {index}"
    return False, f"[FAIL] BAM index missing for: {bam_file}\n  Run: samtools index {bam_file}"


def check_bam_file(bam_file):
    """Decode all alignments and check coordinate order and readable index."""
    try:
        import pysam
        with pysam.AlignmentFile(str(bam_file), "rb", require_index=True) as bam:
            if not bam.is_bam or not bam.references:
                raise ValueError("expected BAM with a reference dictionary")
            bam.check_index()
            previous = (-1, -1)
            seen_unplaced = False
            count = 0
            for read in bam.fetch(until_eof=True):
                count += 1
                if read.reference_id < 0:
                    seen_unplaced = True
                    continue
                position = (read.reference_id, read.reference_start)
                if seen_unplaced or position < previous:
                    raise ValueError("BAM is not coordinate sorted; run samtools sort, then index")
                previous = position
            # Exercise indexed access too, rather than just trusting a sidecar name.
            for chrom in bam.references:
                next(bam.fetch(chrom, 0, 1), None)
        return True, f"[OK] BAM decoded and index readable: {bam_file} ({count} alignments)"
    except ImportError:
        return False, "[FAIL] BAM validation requires pysam (installed with deepTools)"
    except (OSError, ValueError) as exc:
        return False, f"[FAIL] Invalid BAM/index: {bam_file}\n  Error: {exc}"


def check_bigwig_file(bw_file):
    """Open the bigWig index/header and sample signal, rather than guessing by size."""
    try:
        import pyBigWig
        # pyBigWig.header() converts floating summary fields to Python integers;
        # nonfinite summaries emitted for an empty normalized strand can crash it.
        # Read this small fixed-format summary safely before entering native code.
        with open(bw_file, 'rb') as handle:
            raw_header = handle.read(64)
            if len(raw_header) != 64:
                raise ValueError("truncated bigWig header")
            magic = raw_header[:4]
            endian = '<' if magic == b'\x26\xfc\x8f\x88' else '>'
            if struct.unpack(endian + 'I', magic)[0] != 0x888FFC26:
                raise ValueError("invalid bigWig magic")
            summary_offset = struct.unpack(endian + 'Q', raw_header[44:52])[0]
            if summary_offset:
                if summary_offset > os.path.getsize(bw_file) - 40:
                    raise ValueError("summary offset outside file")
                handle.seek(summary_offset)
                covered, minimum, maximum, total, squares = struct.unpack(endian + 'Qdddd', handle.read(40))
                if covered == 0:
                    raise ValueError("bigWig contains no covered bases")
                if not all(math.isfinite(x) for x in (minimum, maximum, total, squares)):
                    raise ValueError("nonfinite/invalid signal summary; check empty-strand normalization")
        with pyBigWig.open(str(bw_file)) as bw:
            if not bw.isBigWig() or not bw.chroms():
                raise ValueError("expected bigWig with a chromosome dictionary")
            for chrom, length in bw.chroms().items():
                if length <= 0:
                    raise ValueError("nonpositive chromosome length")
                bw.values(chrom, 0, min(length, 100))
        return True, f"[OK] bigWig header/index readable: {bw_file} (not a full signal scan)"
    except ImportError:
        return False, "[FAIL] bigWig validation requires pyBigWig (installed with deepTools)"
    except (OSError, RuntimeError, ValueError, struct.error) as exc:
        return False, f"[FAIL] Invalid bigWig: {bw_file}\n  Error: {exc}"


def check_bed_file(bed_file):
    """Basic validation of BED file format."""
    try:
        opener = gzip.open if str(bed_file).endswith('.gz') else open
        count = 0
        with opener(bed_file, 'rt') as f:
            for i, raw in enumerate(f, 1):
                line = raw.strip()
                if not line or line.startswith('#') or line.split()[0] in ('track', 'browser'):
                    continue
                fields = line.split('\t')
                if len(fields) < 3:
                    return False, f"[FAIL] BED line {i}: expected at least 3 columns"
                try:
                    start, end = int(fields[1]), int(fields[2])
                except ValueError:
                    return False, f"[FAIL] BED line {i}: start and end must be integers"
                if start < 0:
                    return False, f"[FAIL] BED line {i}: start must be nonnegative"
                if start >= end:
                    return False, f"[FAIL] BED line {i}: start >= end ({start} >= {end})"
                if not fields[0] or any(c.isspace() for c in fields[0]):
                    return False, f"[FAIL] BED line {i}: invalid chromosome name"
                if len(fields) >= 6 and fields[5] not in ('+', '-', '.'):
                    return False, f"[FAIL] BED line {i}: strand must be +, - or ."
                count += 1
        if not count:
            return False, f"[FAIL] BED file is empty: {bed_file}"
        return True, f"[OK] BED intervals valid: {bed_file} ({count} regions; BED12 blocks not checked)"

    except Exception as e:
        return False, f"[FAIL] Error reading BED file: {bed_file}\n  Error: {str(e)}"


def validate_files(bam_files=None, bigwig_files=None, bed_files=None):
    """
    Validate all provided files.

    Args:
        bam_files: List of BAM file paths
        bigwig_files: List of bigWig file paths
        bed_files: List of BED file paths

    Returns:
        Tuple of (success: bool, messages: list)
    """
    all_success = True
    messages = []

    # Validate BAM files
    if bam_files:
        messages.append("\n=== Validating BAM Files ===")
        for bam_file in bam_files:
            # Check existence
            success, msg = check_file_exists(bam_file)
            messages.append(msg)
            if not success:
                all_success = False
                continue

            success, msg = check_bam_file(bam_file)
            messages.append(msg)
            if not success:
                all_success = False
                continue

            # Check index
            success, msg = check_bam_index(bam_file)
            messages.append(msg)
            if not success:
                all_success = False

    # Validate bigWig files
    if bigwig_files:
        messages.append("\n=== Validating bigWig Files ===")
        for bw_file in bigwig_files:
            # Check existence
            success, msg = check_file_exists(bw_file)
            messages.append(msg)
            if not success:
                all_success = False
                continue

            # Basic bigWig check
            success, msg = check_bigwig_file(bw_file)
            messages.append(msg)
            if not success:
                all_success = False

    # Validate BED files
    if bed_files:
        messages.append("\n=== Validating BED Files ===")
        for bed_file in bed_files:
            # Check existence
            success, msg = check_file_exists(bed_file)
            messages.append(msg)
            if not success:
                all_success = False
                continue

            # Check BED format
            success, msg = check_bed_file(bed_file)
            messages.append(msg)
            if not success:
                all_success = False

    return all_success, messages


def main():
    parser = argparse.ArgumentParser(
        description="Validate files for deepTools analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Validate BAM files
  python validate_files.py --bam sample1.bam sample2.bam

  # Validate all file types
  python validate_files.py --bam input.bam chip.bam --bed peaks.bed --bigwig signal.bw

  # Validate from a directory
  python validate_files.py --bam *.bam --bed *.bed
        """
    )

    parser.add_argument('--bam', nargs='+', help='BAM files to validate')
    parser.add_argument('--bigwig', '--bw', nargs='+', help='bigWig files to validate')
    parser.add_argument('--bed', nargs='+', help='BED files to validate')

    args = parser.parse_args()

    # Check if any files were provided
    if not any([args.bam, args.bigwig, args.bed]):
        parser.print_help()
        sys.exit(1)

    # Run validation
    success, messages = validate_files(
        bam_files=args.bam,
        bigwig_files=args.bigwig,
        bed_files=args.bed
    )

    # Print results
    for msg in messages:
        print(msg)

    # Summary
    print("\n" + "="*50)
    if success:
        print("[OK] All validations passed!")
        sys.exit(0)
    else:
        print("[FAIL] Some validations failed. Please fix the issues above.")
        sys.exit(1)


if __name__ == "__main__":
    main()

````

<a id="resource-ecb6c6b0fbeaace2"></a>

### `scripts/workflow_generator.py`

<!-- embedded-resource: {"path":"scripts/workflow_generator.py","encoding":"utf-8","bytes":18162,"sha256":"9a6dc2a493c5cb5af5ed5ddc97628972ef0096b461395138c9ff1e6d1ec6313c"} -->
````python
#!/usr/bin/env python3
"""
deepTools Workflow Generator

Generates bash script templates for common deepTools workflows.
"""

import argparse
import re
import shlex
import sys


SAFE_PATH_PATTERN = re.compile(r"^[A-Za-z0-9._/-]+$")


WORKFLOWS = {
    'chipseq_qc': {
        'name': 'ChIP-seq Quality Control',
        'description': 'Complete QC workflow for ChIP-seq experiments',
    },
    'chipseq_analysis': {
        'name': 'ChIP-seq Complete Analysis',
        'description': 'Full ChIP-seq analysis from BAM to heatmaps',
    },
    'rnaseq_coverage': {
        'name': 'RNA-seq Coverage Tracks',
        'description': 'Generate strand-specific RNA-seq coverage',
    },
    'atacseq': {
        'name': 'ATAC-seq Analysis',
        'description': 'ATAC-seq workflow with Tn5 correction',
    },
}


def sanitize_path(value, default, label):
    """Return a shell-safe path-like value for generated workflow scripts."""
    value = default if value in (None, "") else str(value)
    if not SAFE_PATH_PATTERN.fullmatch(value):
        raise ValueError(
            f"{label} contains unsupported characters. Use letters, numbers, '/', '.', '_' or '-'."
        )
    if any(part == ".." for part in value.split("/")):
        raise ValueError(f"{label} must not contain '..' path segments.")
    return value


def sanitize_path_list(value, default, label):
    """Parse and validate a space-separated list of path-like values."""
    raw_values = default if value in (None, "") else shlex.split(str(value))
    if not raw_values:
        raise ValueError(f"{label} must contain at least one file path.")
    return [sanitize_path(item, item, label) for item in raw_values]


def sanitize_positive_int(value, label):
    """Validate numeric workflow settings before script interpolation."""
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be an integer.") from exc
    if parsed < 1:
        raise ValueError(f"{label} must be >= 1.")
    return parsed


def shell_literal(value):
    """Quote a sanitized value for use in a generated bash assignment."""
    return shlex.quote(str(value))


def shell_array(values):
    """Render sanitized values as a bash array literal."""
    return " ".join(shell_literal(value) for value in values)


def runnable_script_path(output_file):
    """Return a quoted path suitable for the generated run hint."""
    if output_file.startswith("/"):
        return shell_literal(output_file)
    return f"./{shell_literal(output_file)}"


def generate_chipseq_qc_workflow(output_file, params):
    """Generate ChIP-seq QC workflow script."""

    script = f"""#!/bin/bash
set -euo pipefail

# deepTools ChIP-seq Quality Control Workflow
# Generated for deepTools 4.0.0; review before running.
# Inputs: coordinate-sorted, indexed BAMs with duplicates marked upstream.
# --samFlagExclude 1024 removes marked duplicates, not identical coordinates.

# Configuration
INPUT_BAM={shell_literal(params['input_bam'])}
CHIP_BAM=({shell_array(params['chip_bams'])})
GENOME_SIZE={params.get('genome_size', '2913022398')}
THREADS={params.get('threads', '8')}
OUTPUT_DIR={shell_literal(params['output_dir'])}

# Create output directory
mkdir -p "$OUTPUT_DIR"

echo "=== Starting ChIP-seq QC workflow ==="

# Step 1: Correlation analysis
echo "Step 1: Computing correlation matrix..."
multiBamSummary bins \\
    --bamfiles "$INPUT_BAM" "${{CHIP_BAM[@]}}" \\
    --samFlagExclude 1024 \\
    -o "$OUTPUT_DIR/readCounts.npz" \\
    --numberOfProcessors "$THREADS"

echo "Step 2: Generating correlation heatmap..."
plotCorrelation \\
    -in "$OUTPUT_DIR/readCounts.npz" \\
    --corMethod pearson \\
    --whatToPlot heatmap \\
    --plotFile "$OUTPUT_DIR/correlation_heatmap.png" \\
    --plotNumbers

echo "Step 3: Generating PCA plot..."
plotPCA \\
    -in "$OUTPUT_DIR/readCounts.npz" \\
    -o "$OUTPUT_DIR/PCA_plot.png" \\
    -T "PCA of ChIP-seq samples"

# Step 2: Coverage assessment
echo "Step 4: Assessing coverage..."
plotCoverage \\
    --bamfiles "$INPUT_BAM" "${{CHIP_BAM[@]}}" \\
    --plotFile "$OUTPUT_DIR/coverage.png" \\
    --samFlagExclude 1024 \\
    --numberOfProcessors "$THREADS"

# Step 3: This QC template requires paired-end input for fragment-size analysis.
echo "Step 5: Analyzing fragment sizes..."
bamPEFragmentSize \\
    --bamfiles "$INPUT_BAM" "${{CHIP_BAM[@]}}" \\
    --histogram "$OUTPUT_DIR/fragmentSizes.png" \\
    --plotTitle "Fragment Size Distribution"

# Step 4: ChIP signal strength
echo "Step 6: Evaluating ChIP enrichment..."
plotFingerprint \\
    --bamfiles "$INPUT_BAM" "${{CHIP_BAM[@]}}" \\
    --plotFile "$OUTPUT_DIR/fingerprint.png" \\
    --extendReads 200 \\
    --samFlagExclude 1024 \\
    --numberOfProcessors "$THREADS" \\
    --outQualityMetrics "$OUTPUT_DIR/fingerprint_metrics.txt"

echo "=== ChIP-seq QC workflow complete ==="
echo "Results are in: $OUTPUT_DIR"
"""

    with open(output_file, 'w') as f:
        f.write(script)

    return f"[OK] Generated ChIP-seq QC workflow: {output_file}"


def generate_chipseq_analysis_workflow(output_file, params):
    """Generate complete ChIP-seq analysis workflow script."""

    script = f"""#!/bin/bash
set -euo pipefail

# deepTools ChIP-seq Complete Analysis Workflow
# Generated for deepTools 4.0.0; review before running.
# Inputs: coordinate-sorted, indexed BAMs with duplicates marked upstream.
# --samFlagExclude 1024 removes marked duplicates, not identical coordinates.

# Configuration
INPUT_BAM={shell_literal(params['input_bam'])}
CHIP_BAM={shell_literal(params['chip_bam'])}
GENES_BED={shell_literal(params['genes_bed'])}
PEAKS_BED={shell_literal(params['peaks_bed'])}
GENOME_SIZE={params.get('genome_size', '2913022398')}
THREADS={params.get('threads', '8')}
OUTPUT_DIR={shell_literal(params['output_dir'])}

# Create output directory
mkdir -p "$OUTPUT_DIR"

echo "=== Starting ChIP-seq analysis workflow ==="

# Step 1: Generate normalized coverage tracks
echo "Step 1: Generating coverage tracks..."

bamCoverage \\
    --bam "$INPUT_BAM" \\
    --outFileName "$OUTPUT_DIR/Input_coverage.bw" \\
    --normalizeUsing RPGC \\
    --effectiveGenomeSize "$GENOME_SIZE" \\
    --binSize 10 \\
    --extendReads 200 \\
    --samFlagExclude 1024 \\
    --numberOfProcessors "$THREADS"

bamCoverage \\
    --bam "$CHIP_BAM" \\
    --outFileName "$OUTPUT_DIR/ChIP_coverage.bw" \\
    --normalizeUsing RPGC \\
    --effectiveGenomeSize "$GENOME_SIZE" \\
    --binSize 10 \\
    --extendReads 200 \\
    --samFlagExclude 1024 \\
    --numberOfProcessors "$THREADS"

# Step 2: Create log2 ratio track
echo "Step 2: Creating log2 ratio track..."
bamCompare \\
    --bamfile1 "$CHIP_BAM" \\
    --bamfile2 "$INPUT_BAM" \\
    --outFileName "$OUTPUT_DIR/ChIP_vs_Input_log2ratio.bw" \\
    --operation log2 \\
    --scaleFactorsMethod readCount \\
    --binSize 10 \\
    --extendReads 200 \\
    --samFlagExclude 1024 \\
    --numberOfProcessors "$THREADS"

# Step 3: Compute matrix around TSS
echo "Step 3: Computing matrix around TSS..."
computeMatrix reference-point \\
    --referencePoint TSS \\
    --scoreFileName "$OUTPUT_DIR/ChIP_coverage.bw" \\
    --regionsFileName "$GENES_BED" \\
    --beforeRegionStartLength 3000 \\
    --afterRegionStartLength 3000 \\
    --binSize 10 \\
    --sortRegions descend \\
    --sortUsing mean \\
    --outFileName "$OUTPUT_DIR/matrix_TSS.gz" \\
    --numberOfProcessors "$THREADS"

# Step 4: Generate heatmap
echo "Step 4: Generating heatmap..."
plotHeatmap \\
    --matrixFile "$OUTPUT_DIR/matrix_TSS.gz" \\
    --outFileName "$OUTPUT_DIR/heatmap_TSS.png" \\
    --colorMap YlOrRd \\
    --whatToShow 'plot, heatmap and colorbar' \\
    --yAxisLabel "Genes" \\
    --xAxisLabel "Distance from TSS (bp)" \\
    --refPointLabel "TSS" \\
    --heatmapHeight 15 \\
    --kmeans 3

# Step 5: Generate profile plot
echo "Step 5: Generating profile plot..."
plotProfile \\
    --matrixFile "$OUTPUT_DIR/matrix_TSS.gz" \\
    --outFileName "$OUTPUT_DIR/profile_TSS.png" \\
    --plotType lines \\
    --perGroup \\
    --colors blue \\
    --plotTitle "ChIP-seq signal around TSS" \\
    --yAxisLabel "Average signal" \\
    --refPointLabel "TSS"

# Step 6: Enrichment at peaks (if peaks provided)
if [ -f "$PEAKS_BED" ]; then
    echo "Step 6: Calculating enrichment at peaks..."
    plotEnrichment \\
        --bamfiles "$INPUT_BAM" "$CHIP_BAM" \\
        --BED "$PEAKS_BED" \\
        --labels Input ChIP \\
        --plotFile "$OUTPUT_DIR/enrichment.png" \\
        --outRawCounts "$OUTPUT_DIR/enrichment_counts.tab" \\
        --extendReads 200 \\
        --samFlagExclude 1024
fi

echo "=== ChIP-seq analysis complete ==="
echo "Results are in: $OUTPUT_DIR"
"""

    with open(output_file, 'w') as f:
        f.write(script)

    return f"[OK] Generated ChIP-seq analysis workflow: {output_file}"


def generate_rnaseq_coverage_workflow(output_file, params):
    """Generate RNA-seq coverage workflow script."""

    script = f"""#!/bin/bash
set -euo pipefail

# deepTools RNA-seq Coverage Workflow
# Generated for deepTools 4.0.0; review before running.
# Inputs: coordinate-sorted, indexed BAMs with duplicates marked upstream.
# --samFlagExclude 1024 removes marked duplicates, not identical coordinates.

# Configuration
RNASEQ_BAM={shell_literal(params['rnaseq_bam'])}
THREADS={params.get('threads', '8')}
OUTPUT_DIR={shell_literal(params['output_dir'])}

# Create output directory
mkdir -p "$OUTPUT_DIR"

echo "=== Starting RNA-seq coverage workflow ==="

# Assumes reverse-stranded dUTP libraries; forward/reverse are transcript strands.
# Unstranded libraries cannot be resolved into transcript strands by this option.
# Generate strand-specific coverage tracks
echo "Step 1: Generating forward strand coverage..."
bamCoverage \\
    --bam "$RNASEQ_BAM" \\
    --outFileName "$OUTPUT_DIR/forward_coverage.bw" \\
    --filterRNAstrand forward \\
    --normalizeUsing CPM \\
    --binSize 1 \\
    --numberOfProcessors "$THREADS"

echo "Step 2: Generating reverse strand coverage..."
bamCoverage \\
    --bam "$RNASEQ_BAM" \\
    --outFileName "$OUTPUT_DIR/reverse_coverage.bw" \\
    --filterRNAstrand reverse \\
    --normalizeUsing CPM \\
    --binSize 1 \\
    --numberOfProcessors "$THREADS"

echo "=== RNA-seq coverage workflow complete ==="
echo "Results are in: $OUTPUT_DIR"
echo ""
echo "Note: These bigWig files can be loaded into genome browsers"
echo "for strand-specific visualization of RNA-seq data."
"""

    with open(output_file, 'w') as f:
        f.write(script)

    return f"[OK] Generated RNA-seq coverage workflow: {output_file}"


def generate_atacseq_workflow(output_file, params):
    """Generate ATAC-seq workflow script."""

    script = f"""#!/bin/bash
set -euo pipefail

# deepTools ATAC-seq Analysis Workflow
# Generated for deepTools 4.0.0; review before running.
# Inputs: coordinate-sorted, indexed BAMs with duplicates marked upstream.
# --samFlagExclude 1024 removes marked duplicates, not identical coordinates.

# Configuration
ATAC_BAM={shell_literal(params['atac_bam'])}
PEAKS_BED={shell_literal(params['peaks_bed'])}
THREADS={params.get('threads', '8')}
OUTPUT_DIR={shell_literal(params['output_dir'])}

# Create output directory
mkdir -p "$OUTPUT_DIR"

echo "=== Starting ATAC-seq analysis workflow ==="

# Step 1: Shift reads for Tn5 correction
echo "Step 1: Applying Tn5 offset correction..."
alignmentSieve \\
    --bam "$ATAC_BAM" \\
    --outFile "$OUTPUT_DIR/atacseq_shifted.unsorted.bam" \\
    --ATACshift \\
    --minFragmentLength 38 \\
    --maxFragmentLength 2000 \\
    --samFlagExclude 1024

# Shifting can change coordinate order; sort before indexing.
samtools sort -@ "$THREADS" -o "$OUTPUT_DIR/atacseq_shifted.bam" "$OUTPUT_DIR/atacseq_shifted.unsorted.bam"
samtools index "$OUTPUT_DIR/atacseq_shifted.bam"

# Step 2: Coverage of shifted alignments, not single-base Tn5 insertions.
echo "Step 2: Generating coverage track..."
bamCoverage \\
    --bam "$OUTPUT_DIR/atacseq_shifted.bam" \\
    --outFileName "$OUTPUT_DIR/atacseq_coverage.bw" \\
    --normalizeUsing CPM \\
    --binSize 1 \\
    --numberOfProcessors "$THREADS"

# Step 3: Fragment size analysis
echo "Step 3: Analyzing fragment sizes..."
bamPEFragmentSize \\
    --bamfiles "$ATAC_BAM" \\
    --histogram "$OUTPUT_DIR/fragmentSizes.png" \\
    --maxFragmentLength 1000

# Step 4: Compute matrix at peaks (if peaks provided)
if [ -f "$PEAKS_BED" ]; then
    echo "Step 4: Computing matrix at peaks..."
    computeMatrix reference-point \\
        --referencePoint center \\
        --scoreFileName "$OUTPUT_DIR/atacseq_coverage.bw" \\
        --regionsFileName "$PEAKS_BED" \\
        --beforeRegionStartLength 2000 \\
        --afterRegionStartLength 2000 \\
        --binSize 10 \\
        --outFileName "$OUTPUT_DIR/matrix_peaks.gz" \\
        --numberOfProcessors "$THREADS"

    echo "Step 5: Generating heatmap..."
    plotHeatmap \\
        --matrixFile "$OUTPUT_DIR/matrix_peaks.gz" \\
        --outFileName "$OUTPUT_DIR/heatmap_peaks.png" \\
        --colorMap YlOrRd \\
        --refPointLabel "Peak Center" \\
        --heatmapHeight 15
fi

echo "=== ATAC-seq analysis complete ==="
echo "Results are in: $OUTPUT_DIR"
echo ""
echo "Expected fragment size pattern:"
echo "  ~50bp: nucleosome-free regions"
echo "  ~200bp: mono-nucleosome"
echo "  ~400bp: di-nucleosome"
"""

    with open(output_file, 'w') as f:
        f.write(script)

    return f"[OK] Generated ATAC-seq workflow: {output_file}"


def main():
    parser = argparse.ArgumentParser(
        description="Generate deepTools workflow scripts",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Available workflows:
{chr(10).join(f"  {key}: {value['name']}" for key, value in WORKFLOWS.items())}

Examples:
  # Generate ChIP-seq QC workflow
  python workflow_generator.py chipseq_qc -o chipseq_qc.sh

  # Generate ChIP-seq analysis with custom parameters
  python workflow_generator.py chipseq_analysis -o analysis.sh \\
      --chip-bam H3K4me3.bam --input-bam Input.bam --genome-size 2913022398

  # List all available workflows
  python workflow_generator.py --list
        """
    )

    parser.add_argument('workflow', nargs='?', choices=list(WORKFLOWS.keys()),
                        help='Workflow type to generate')
    parser.add_argument('-o', '--output', default='deeptools_workflow.sh',
                        help='Output script filename (default: deeptools_workflow.sh)')
    parser.add_argument('--list', action='store_true',
                        help='List all available workflows')

    # Common parameters
    parser.add_argument('--threads', type=int, default=8,
                        help='Number of threads (default: 8)')
    parser.add_argument('--genome-size', type=int, default=None,
                        help='Effective genome size for the exact reference/filter policy; required for RPGC workflows')
    parser.add_argument('--output-dir', default=None,
                        help='Output directory for results')

    # Workflow-specific parameters
    parser.add_argument('--input-bam', help='Input/control BAM file')
    parser.add_argument('--chip-bam', help='ChIP BAM file')
    parser.add_argument('--chip-bams', help='Multiple ChIP BAM files (space-separated)')
    parser.add_argument('--rnaseq-bam', help='RNA-seq BAM file')
    parser.add_argument('--atac-bam', help='ATAC-seq BAM file')
    parser.add_argument('--genes-bed', help='Genes BED file')
    parser.add_argument('--peaks-bed', help='Peaks BED file')

    args = parser.parse_args()

    # List workflows
    if args.list:
        print("\nAvailable deepTools workflows:\n")
        for key, value in WORKFLOWS.items():
            print(f"  {key}")
            print(f"    {value['name']}")
            print(f"    {value['description']}\n")
        sys.exit(0)

    # Check if workflow was specified
    if not args.workflow:
        parser.print_help()
        sys.exit(1)

    if args.workflow == 'chipseq_analysis' and args.genome_size is None:
        parser.error('--genome-size is required for RPGC workflows; derive it for the actual reference')

    # Prepare parameters. Values are validated before they are interpolated
    # into generated bash so filenames cannot smuggle shell metacharacters.
    try:
        output_file = sanitize_path(args.output, 'deeptools_workflow.sh', 'output script')
        params = {
            'threads': sanitize_positive_int(args.threads, 'threads'),
            'genome_size': sanitize_positive_int(args.genome_size if args.genome_size is not None else 2913022398, 'genome size'),
            'output_dir': sanitize_path(args.output_dir, f"{args.workflow}_output", 'output directory'),
            'input_bam': sanitize_path(args.input_bam, 'Input.bam', 'input BAM'),
            'chip_bam': sanitize_path(args.chip_bam, 'ChIP.bam', 'ChIP BAM'),
            'chip_bams': sanitize_path_list(args.chip_bams, ['ChIP1.bam', 'ChIP2.bam'], 'ChIP BAMs'),
            'rnaseq_bam': sanitize_path(args.rnaseq_bam, 'rnaseq.bam', 'RNA-seq BAM'),
            'atac_bam': sanitize_path(args.atac_bam, 'atacseq.bam', 'ATAC-seq BAM'),
            'genes_bed': sanitize_path(args.genes_bed, 'genes.bed', 'genes BED'),
            'peaks_bed': sanitize_path(args.peaks_bed, 'peaks.bed', 'peaks BED'),
        }
    except ValueError as exc:
        parser.error(str(exc))

    # Generate workflow
    if args.workflow == 'chipseq_qc':
        message = generate_chipseq_qc_workflow(output_file, params)
    elif args.workflow == 'chipseq_analysis':
        message = generate_chipseq_analysis_workflow(output_file, params)
    elif args.workflow == 'rnaseq_coverage':
        message = generate_rnaseq_coverage_workflow(output_file, params)
    elif args.workflow == 'atacseq':
        message = generate_atacseq_workflow(output_file, params)

    print(message)
    print(f"\nTo run the workflow:")
    print(f"  chmod +x {shell_literal(output_file)}")
    print(f"  {runnable_script_path(output_file)}")
    print(f"\nNote: Edit the script to customize file paths and parameters.")


if __name__ == "__main__":
    main()

````
