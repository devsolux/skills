---
name: bioinformatics-mageck
description: "Analyzes pooled CRISPR screen FASTQ reads and guide-count matrices with MAGeCK, validates guide libraries and contrasts, measures replicate and library QC, and produces gene hit rankings with effect sizes and FDR. Use for new knockout, CRISPRi, or CRISPRa screen analysis, enrichment or depletion contrasts, and MAGeCK count/test workflows; existing public dependency-score lookup belongs to DepMap."
relations: "bioinformatics-depmap, cheminformatics-pytdc, systems-biology-pathway-enrichment"
metadata:
  category: "bioinformatics"
  display-name: "MAGeCK pooled-screen analysis"
  source-file: "bioinformatics/bioinformatics-mageck.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Analyzes pooled CRISPR screen FASTQ reads and guide-count matrices with MAGeCK, validates guide libraries and contrasts, measures replicate and library QC, and produces gene hit rankings with effect sizes and FDR."
---

# MAGeCK pooled-screen analysis

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-mageck --output /tmp/bioinformatics-mageck-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use this skill to count existing sequencing reads against a supplied guide library or compare
already-counted pooled screens. Deliver the count matrix, QC, guide and gene results, contrast
provenance, and a short interpretation of enrichment/depletion. This workflow analyzes screens;
it does not design guides or infer gene function from a hit alone.

## Runtime

The tested source installation and external-runtime caveat are in
[references/runtime.md](#resource-c3a561024cb63452). Verify both `mageck --version` and
`mageck test --help` before an analysis. The bundled Python helper is standard-library only.
MAGeCK itself also needs NumPy, SciPy, and the `RRA` binary. PDF/R reporting is optional and not
needed by the helper.

The [official release directory](https://sourceforge.net/projects/mageck/files/0.5/) still lists
0.5.9.5 as its latest MAGeCK release. Upstream now links the separate
[MAGeCK2 project](https://github.com/davidliwei/mageck2); these commands and the helper target
MAGeCK 0.5.9.5, not an interchangeable MAGeCK2 installation. This is a local CLI workflow with
no service API or authentication.

## Workflow

1. Establish the library version, perturbation modality, sample names, selection direction,
   biological replicates, baseline material, time point, and batch. Separate sequencing lanes
   from independent biological replicates. A plasmid baseline and a cell day-zero baseline
   answer different questions. Require an explicit treatment/control contrast; the helper
   never silently assigns all unused samples to the control group.
2. Validate a **headerless TSV library** containing guide ID, DNA sequence, gene. IDs and
   sequences must be unique. The helper requires a count-table header beginning `sgRNA`, `Gene`,
   followed by unique nonnumeric sample names such as `c1`. MAGeCK can interpret numeric names
   as column indices or count values; rename them before analysis. Guide/gene IDs must have no
   whitespace. The helper rejects ambiguous sequences and any count/library ID or gene mismatch;
   resolve intentional multi-target guides explicitly upstream. These are deliberate helper
   restrictions; native MAGeCK also accepts other input variants.
3. For FASTQ, inspect read structure and known guide sequences to establish trimming and
   orientation. Use MAGeCK `count`, with one space-separated argument per biological sample;
   comma-join lanes only when they are technical replicates of that same sample. Preserve
   unmapped-read and count-summary evidence when mapping is poor. A zero-count guide remains
   in the library; do not drop it to improve QC.
4. Run QC before statistical testing. Review library representation, median reads per guide,
   zero fractions, Gini coefficients, and within-condition replicate correlations. The
   helper's 10% zero and 0.8 correlation flags are review prompts, not universal acceptance
   thresholds. High correlation can coexist with systematic artifacts. Read depth is not
   experimental cell coverage. The helper uses a raw-count population Gini; MAGeCK's native
   count-summary Gini uses log(count + 1) with a finite-sample correction. Do not compare their
   values or thresholds as the same statistic.
5. Choose normalization based on the screen. Median normalization assumes most guides are
   stable. For a strong global shift, supplied validated negative-control guides may support
   `--normalization control`. These must be **guide IDs**, one per line; a gene list is not
   interchangeable. Biological control samples and negative-control guides serve different
   roles. At least two controls must be present, and every guide assigned to a control gene
   must be designated a control. Supplying `--control-guides` also changes the RRA null distribution,
   even with median normalization. Record their origin and check their count distribution.
   MAGeCK 0.5.9.5 switches median normalization to total-count scaling for a zero median or
   more than 45% zero guides in any selected sample; for control normalization it evaluates
   the control-guide subset. Check the report's applied method, size factors, and warnings.
6. Use `test` for a two-group comparison. `--paired` requires both lists in corresponding
   biological order and equal length; matching lengths alone do not establish pairing.
   The helper reports genes at the requested FDR in both directions and retains full rankings.
   For a multi-factor design, see [references/design.md](#resource-7c1112fc34c8b705); do not collapse
   batches or time courses into an unjustified two-group test.
7. Inspect guide concordance for leading genes, essential-gene recovery where appropriate,
   negative controls, replicate consistency, and copy-number artifacts in nuclease knockout
   screens. Report effect sizes alongside FDR. An enriched guide can indicate resistance,
   growth advantage, or a sampling artifact depending on the selection; depletion need not
   imply universal essentiality. Lack of replication or low-count guides weakens inference.

## Commands

Run paths relative to the installed skill directory. Input and output paths refer to the user's
analysis directory. The helper refuses to reuse an existing results directory.

```bash
# Single-end guide reads; trim and orientation must match the user's library preparation.
mageck count -l library.tsv --fastq c1.fastq.gz c2.fastq.gz t1.fastq.gz t2.fastq.gz \
  --sample-label c1,c2,t1,t2 --trim-5 0 --norm-method none -n counts

python scripts/screen_analysis.py qc --counts counts.count.txt --library library.tsv \
  --control c1 c2 --treatment t1 t2 --output qc.json

python scripts/screen_analysis.py test --counts counts.count.txt --library library.tsv \
  --control c1 c2 --treatment t1 t2 --normalization median --fdr 0.05 --output result
```

The FASTQ command structure was exercised with a synthetic two-guide library: counts of 30 and
12 were recovered exactly. A separate trimmed, reverse-complemented, two-lane fixture recovered
15, 7, and 0 reads. The two-group helper was exercised with 500 guides and two replicates per
condition in unpaired and paired modes; known depleted and enriched genes ranked first in their
respective directions and passed FDR 0.05. Sparse fixtures verified the total-normalization fallback.
These tests establish execution and signal direction, not real-screen statistical calibration.
Real-file paths above are illustrative.

`result/report.json` records count/library/control-guide SHA-256, control-guide IDs, MAGeCK version,
actual arguments, QC, applied normalization, warnings, hit direction, FDR, log2 fold change and rank.
The helper explicitly selects median guide LFC aggregation and `--remove-zero both`: all-zero
guides remain in the input/QC but are excluded from ranking. Native MAGeCK also skips `NA`/`na`
gene labels by default. The helper's `--fdr` filters completed gene results; it does not set MAGeCK's
`--gene-test-fdr-threshold`, which controls the RRA guide-selection cutoff. Negative and positive
FDRs are separate families; their union does not establish joint FDR control across directions or
across multiple contrasts. `screen.gene_summary.txt`, `screen.sgrna_summary.txt`, normalized
counts and the execution log retain the complete evidence. Include the original library, sample
sheet and negative-control list in the analysis handoff; the count checksum cannot reconstruct them.

## Primary references

- [MAGeCK usage and command semantics](https://sourceforge.net/p/mageck/wiki/usage/)
- [Official installation guidance](https://sourceforge.net/p/mageck/wiki/install/)
- [Input formats](https://sourceforge.net/p/mageck/wiki/input/)
- [Output field meanings](https://sourceforge.net/p/mageck/wiki/output/)

## Runtime notes

### Environment and dependencies

Requires Python 3.10+ for the helper and MAGeCK 0.5.9.5 with its compiled RRA executable for analysis. Tested runtime uses Python 3.11, NumPy 1.26.4 and SciPy 1.13.1. Source installation needs a C++ compiler; network is needed only for installation. No credentials.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "0.5.9.5"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/design.md`](#resource-7c1112fc34c8b705)
- [`references/runtime.md`](#resource-c3a561024cb63452)
- [`scripts/screen_analysis.py`](#resource-2252b52857483070)

<a id="resource-7c1112fc34c8b705"></a>

### `references/design.md`

<!-- embedded-resource: {"path":"references/design.md","encoding":"utf-8","bytes":2996,"sha256":"d032d5ea5e02a54522c335e2f0537c9e3fed5ab872e7be6050c4ec116ba3a690"} -->
````markdown
# Contrasts and multi-condition designs

For RRA, explicitly list treatment and control **sample labels**, preserving biological replicate
identity. Do not sum independent cultures; do combine separate sequencing lanes of one library
preparation at counting. The helper checks labels, disjoint groups, paired lengths, negative-control
membership and whole-gene grouping, nonnegative integer counts, duplicate IDs and count/library
equality. It cannot verify whether sample labels represent the biology described by the user.

For a time course, genotype-by-treatment interaction or batch-adjusted comparison, MAGeCK MLE
uses a design matrix. Consult the [official MLE tutorial](https://sourceforge.net/p/mageck/wiki/demo/)
and the installed `mageck mle --help`. A small native MLE smoke test verifies named sample
reordering and expected beta signs; realistic multi-factor designs remain untested here.
An illustrative two-condition design is:

```text
Samples  baseline  treatment
c1       1         0
c2       1         0
t1       1         1
t2       1         1
```

Write an actual tab-delimited matrix with unique row labels matching count-table samples and unique
coefficient names. In 0.5.9.5 a **named matrix file** selects and reorders count columns using those
row labels; it must not also receive `--include-samples` or `--beta-labels`. Keep baseline rows first
and preserve row order for reproducibility. For an inline matrix without row labels, rows instead
follow `--include-samples`, or the count-table order when that option is absent.

The first numeric column must be all ones. Include at least one baseline row with zeros in all
remaining columns; do not treat MAGeCK MLE as an arbitrary regression accepting a centered or
negative-valued design. Basic designs use 0/1 indicators. The
[advanced tutorial](https://sourceforge.net/p/mageck/wiki/advanced_tutorial/) also permits positive
time values under an explicit linear log-abundance assumption. All-zero columns and aliased
factors make coefficients unidentifiable. Compute design rank, inspect condition/batch confounding,
and preserve coefficient interpretation before running. A matrix cannot recover missing replication
or separate perfectly confounded batch and treatment effects.

```bash
# Template; MLE runs directly, outside the count/test helper.
mageck mle -k counts.count.txt -d design.tsv -n mle --norm-method median
```

For RRA, retain direction-specific gene FDR and log2 fold change. MLE reports coefficient-specific
`beta`, permutation `fdr`, and `wald-fdr`; state which test was used, and do not relabel beta as an
RRA median log2 fold change. Retain guide support, normalization, sample inclusion and exclusions.
FDR is not an individual hit's probability of being false. Validate leading hits independently;
a synthetic fixture does not calibrate the experiment. The native smoke used only one permutation
round to check execution; use adequately resolved permutations for a real inferential analysis.

````

<a id="resource-c3a561024cb63452"></a>

### `references/runtime.md`

<!-- embedded-resource: {"path":"references/runtime.md","encoding":"utf-8","bytes":3518,"sha256":"b282ee7d96811deca4960897d4872a73bcb68ceeb07e88d2c858014baaf27b44"} -->
````markdown
# Tested source runtime

MAGeCK 0.5.9.5 was downloaded from the official SourceForge release and built on macOS ARM64
with Python 3.11, NumPy 1.26.4, SciPy 1.13.1, setuptools 69.5.1, and the system C++ compiler.
`count`, paired/unpaired `test` (including compiled RRA), control normalization, sparse-normalization
fallbacks, and a small `mle` smoke ran successfully on review date 2026-10-01. MAGeCK is not a PyPI
dependency installed by this repository's isolated test environment; integration tests skip when the
executable is absent. Put the complete source/conda environment's `bin` on PATH to run them.

The following is the tested installation pattern; choose an environment directory outside the skill.

```bash
uv venv --python 3.11 mageck-env
uv pip install --python mageck-env/bin/python numpy==1.26.4 scipy==1.13.1 setuptools==69.5.1
curl -fL 'https://sourceforge.net/projects/mageck/files/0.5/mageck-0.5.9.5.tar.gz/download' -o mageck.tar.gz
tar -xzf mageck.tar.gz
# This archive contains liulab-mageck-c491c3874dca, not a directory named mageck-0.5.9.5.
cd liulab-mageck-c491c3874dca
../mageck-env/bin/python setup.py install
cd ..
export PATH="$PWD/mageck-env/bin:$PATH"
mageck --version
mageck test --help
```

The upstream installation uses legacy setup.py and emits setuptools deprecation messages. Its
source package compiles RRA and mageckGSEA. A wrapper-only installation without these binaries
cannot perform gene ranking. Bioconda is another upstream-documented route, but was not exercised
for this skill. R/LaTeX rendering, copy-number correction, and realistic multi-factor MLE fits are
outside the tested integration surface. The MLE smoke used 30 genes, five guides each, two samples
per condition and one permutation round; this does not establish FDR calibration.

## Release and source review

On 2026-10-01 the [official release directory](https://sourceforge.net/projects/mageck/files/0.5/)
listed 0.5.9.5 (2021-12-01). Its freshly downloaded archive matched SHA-256
`b06a18036da63959cd7751911a46727aefe2fb1d8dd79d95043c3e3bdaf1d93a`.
The tested source tree is archive directory `liulab-mageck-c491c3874dca`. Runtime help and source
(`argsParser.py`, `mageckCount.py`, `mageckCountIO.py`, `mageckCountNorm.py`, `fileOps.py`, `crisprFunction.py`,
`mleargparse.py`, `mledesignmat.py`, `mleinstanceio.py`) resolve stale details in the wiki:

- The current `test` default is `--remove-zero both`, although the usage table still says `none`.
- Numeric sample names are unsafe: integer contrasts are treated as indices, and an all-numeric
  header may be read as counts. The helper requires nonnumeric names and an explicit header.
- `--control-sgrna` supplies the RRA null as well as an optional normalization reference. A control
  gene cannot mix control and non-control guide IDs, and at least two controls are required.
- Median and control-median normalization can fall back to totals; the helper extracts actual
  factors and fallback warnings from the execution log rather than reporting the request as fact.
- A named MLE design file controls count-column selection/order through its sample labels.

[MAGeCK Home](https://sourceforge.net/p/mageck/wiki/Home/) now points to the separate
[MAGeCK2 project](https://github.com/davidliwei/mageck2). Its PyPI package is `mageck2` (0.3.0 at
review), while the `mageck` PyPI JSON endpoint returned 404. MAGeCK2 is not exercised by this skill;
installing it does not verify the `mageck`/RRA runtime used here. No remote analysis API is used.

````

<a id="resource-2252b52857483070"></a>

### `scripts/screen_analysis.py`

<!-- embedded-resource: {"path":"scripts/screen_analysis.py","encoding":"utf-8","bytes":14068,"sha256":"30aae75f86b1bc485584d479f9041ae7f2b500a350cf4320f9fb873e8f3f01ea"} -->
````python
"""Validate pooled-screen inputs, quantify QC, and execute MAGeCK RRA testing."""
from __future__ import annotations

import argparse
import csv
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import tempfile


def numeric_label(value):
    """Upstream guesses numeric headers as counts and integer labels as indices."""
    try:
        float(value)
        return True
    except ValueError:
        return False


def validate_identifier(value):
    if not value or any(c.isspace() for c in value):
        raise ValueError("Guide and gene IDs must be nonempty and free of whitespace")


def read_counts(path):
    with Path(path).open(newline="") as handle:
        rows = list(csv.reader(handle, delimiter="\t"))
    if len(rows) < 2 or len(rows[0]) < 4:
        raise ValueError("Expected sgRNA, Gene, and at least two sample columns")
    if [x.lower() for x in rows[0][:2]] != ["sgrna", "gene"]:
        raise ValueError("Count table requires a header beginning sgRNA and Gene")
    samples = rows[0][2:]
    if len(set(samples)) != len(samples) or any(not x or ',' in x or any(c.isspace() for c in x) for x in samples):
        raise ValueError("Sample labels must be unique, nonempty, and free of commas/whitespace")
    if any(numeric_label(x) for x in samples):
        raise ValueError("Numeric sample labels are ambiguous in MAGeCK; rename with a prefix such as sample_1")
    guides, genes, counts = [], [], []
    for line, row in enumerate(rows[1:], 2):
        if len(row) != len(rows[0]) or not row[0] or not row[1]:
            raise ValueError(f"Invalid row {line}: missing fields")
        validate_identifier(row[0]); validate_identifier(row[1])
        try:
            values = [int(v) for v in row[2:]]
        except ValueError as error:
            raise ValueError(f"Row {line}: counts must be integers") from error
        if min(values) < 0:
            raise ValueError(f"Row {line}: negative count")
        guides.append(row[0]); genes.append(row[1]); counts.append(values)
    if len(set(guides)) != len(guides):
        raise ValueError("Duplicate guide IDs")
    if any(sum(col) == 0 for col in zip(*counts)):
        raise ValueError("A sample has zero total reads")
    return samples, guides, genes, counts


def read_library(path):
    """MAGeCK headerless tab-separated guide, sequence, gene library."""
    library, sequences = {}, set()
    with Path(path).open(newline="") as handle:
        for line, row in enumerate(csv.reader(handle, delimiter="\t"), 1):
            if len(row) != 3 or not all(row):
                raise ValueError(f"Library row {line}: expected guide, sequence, gene (no header)")
            guide, seq, gene = row
            validate_identifier(guide); validate_identifier(gene)
            seq = seq.upper()
            if set(seq) - set("ACGT") or guide in library or seq in sequences:
                raise ValueError(f"Library row {line}: invalid DNA, duplicate ID, or ambiguous sequence")
            library[guide] = (seq, gene); sequences.add(seq)
    if not library:
        raise ValueError("Empty library")
    return library


def gini(values):
    ordered = sorted(values)
    return 2 * sum(i * x for i, x in enumerate(ordered, 1)) / (len(ordered) * sum(ordered)) - (len(ordered) + 1) / len(ordered)


def correlation(a, b):
    a = [math.log2(x + 1) for x in a]; b = [math.log2(x + 1) for x in b]
    mean_a, mean_b = statistics.mean(a), statistics.mean(b)
    ac = [x - mean_a for x in a]; bc = [x - mean_b for x in b]
    denominator = math.sqrt(sum(x*x for x in ac) * sum(x*x for x in bc))
    return sum(x*y for x, y in zip(ac, bc)) / denominator if denominator else None


def inspect_screen(count_path, control, treatment, library_path=None, controls_path=None, paired=False):
    samples, guides, genes, counts = read_counts(count_path)
    if not control or not treatment or len(set(control + treatment)) != len(control + treatment):
        raise ValueError("Control and treatment must be nonempty, disjoint lists without duplicates")
    if not set(control + treatment) <= set(samples):
        raise ValueError("Unknown sample label in contrast")
    if paired and len(control) != len(treatment):
        raise ValueError("Paired contrasts need equal counts in matching biological order")
    if library_path:
        library = read_library(library_path)
        if set(library) != set(guides):
            raise ValueError("Count/library guide sets differ; retain zero-count library guides")
        if any(library[g][1] != gene for g, gene in zip(guides, genes)):
            raise ValueError("Count/library gene annotations differ")
    control_guides = []
    if controls_path:
        control_guides = Path(controls_path).read_text().splitlines()
        if not control_guides or len(set(control_guides)) != len(control_guides) or not set(control_guides) <= set(guides):
            raise ValueError("Control-guide file must contain unique known IDs, one per line")
        if len(control_guides) < 2:
            raise ValueError("MAGeCK requires at least two control-guide IDs")
        control_set = set(control_guides)
        control_genes = {gene for guide, gene in zip(guides, genes) if guide in control_set}
        if any(gene in control_genes and guide not in control_set for guide, gene in zip(guides, genes)):
            raise ValueError("A gene cannot mix control and non-control guides in MAGeCK")
        control_rows = [row for guide, row in zip(guides, counts) if guide in control_set]
        if any(sum(col) == 0 for col in zip(*control_rows)):
            raise ValueError("Control-guide counts are zero in a sample")
    columns = dict(zip(samples, zip(*counts)))
    qc = {s: {"reads": sum(v), "zero_fraction": v.count(0)/len(v),
              "median_reads_per_guide": statistics.median(v), "gini": gini(v)} for s, v in columns.items()}
    replicate_correlations = {f"{a} vs {b}": correlation(columns[a], columns[b])
                              for group in (control, treatment) for a, b in itertools.combinations(group, 2)}
    guide_multiplicity = dict(Counter(genes))
    warnings = []
    if min(len(control), len(treatment)) < 2:
        warnings.append("A condition lacks biological replication; dispersion and reproducibility are limited")
    if any(v["zero_fraction"] > .1 for v in qc.values()):
        warnings.append("More than 10% zero-count guides in a sample: review bottlenecks and mapping")
    if any(v is not None and v < .8 for v in replicate_correlations.values()):
        warnings.append("Low within-condition log-count correlation (<0.8): inspect replicate effects")
    if any(v is None for v in replicate_correlations.values()):
        warnings.append("Some replicate correlations are undefined because a sample has constant counts")
    if min(guide_multiplicity.values()) < 3:
        warnings.append("Some genes have fewer than three guides; inspect guide concordance")
    return {"samples": qc, "guides": len(guides), "genes": len(guide_multiplicity),
            "guides_per_gene": guide_multiplicity, "within_condition_log2_count_correlations": replicate_correlations,
            "control": control, "treatment": treatment, "paired": paired,
            "control_guides": len(control_guides), "warnings": warnings}


def normalization_evidence(log, requested, samples):
    """Extract applied scaling from the 0.5.9.5 log, including sparse-count fallback."""
    matches = re.findall(r"Final size factor: ([^\r\n]+)", log)
    factors = [float(x) for x in matches[-1].split()] if matches else []
    if len(factors) != len(samples) or any(not math.isfinite(x) or x <= 0 for x in factors):
        raise RuntimeError("Missing or invalid MAGeCK normalization factors; inspect execution.log")
    fallback = "Switch to total read count normalization." in log
    return {"requested_method": requested,
            "effective_method": "total" if fallback else "median" if requested == "control" else requested,
            "reference_guides": "control_guides" if requested == "control" else "all_guides",
            "fallback_to_total": fallback,
            "sample_size_factors": dict(zip(samples, factors)),
            "warnings": [line for line in log.splitlines() if "WARNING" in line]}


def read_gene_hits(path, fdr):
    hits = {"neg": [], "pos": []}
    seen = set()
    with Path(path).open() as handle:
        rows = csv.DictReader(handle, delimiter="\t")
        for row in rows:
            gene = row["id"]
            if not gene or gene in seen:
                raise ValueError("Missing or duplicate gene in MAGeCK summary")
            seen.add(gene)
            for direction in hits:
                qvalue = float(row[f"{direction}|fdr"])
                lfc = float(row[f"{direction}|lfc"])
                rank = int(row[f"{direction}|rank"])
                if not math.isfinite(qvalue) or not 0 <= qvalue <= 1 or not math.isfinite(lfc) or rank < 1:
                    raise ValueError("Invalid FDR, effect size, or rank in MAGeCK summary")
                if qvalue <= fdr:
                    hits[direction].append({"gene": gene, "fdr": qvalue, "lfc": lfc, "rank": rank})
    if not seen:
        raise ValueError("Empty MAGeCK gene summary")
    return hits


def run_test(count_path, output, control, treatment, library_path=None, controls_path=None,
             paired=False, normalization="median", executable="mageck", fdr=.05):
    if not 0 < fdr < 1:
        raise ValueError("FDR must lie between zero and one")
    if normalization not in {"median", "total", "control", "none"}:
        raise ValueError("Unsupported normalization")
    if normalization == "control" and not controls_path:
        raise ValueError("Control normalization requires control-guide IDs")
    qc = inspect_screen(count_path, control, treatment, library_path, controls_path, paired)
    binary = shutil.which(executable)
    if binary is None:
        raise RuntimeError("MAGeCK executable not found; install MAGeCK 0.5.9.5 and its RRA binary")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    version = subprocess.run([binary, "--version"], text=True, capture_output=True, check=True).stdout.strip()
    # Upstream uses shell commands internally. Fixed staging names avoid its path quoting problems.
    with tempfile.TemporaryDirectory(prefix="mageck-analysis-") as temporary:
        work = Path(temporary)
        shutil.copyfile(count_path, work / "counts.tsv")
        command = [binary, "test", "-k", "counts.tsv", "-c", ",".join(control), "-t", ",".join(treatment),
                   "--norm-method", normalization, "--normcounts-to-file", "--gene-lfc-method", "median",
                   "--remove-zero", "both", "-n", "screen"]
        if paired:
            command.append("--paired")
        if controls_path:
            shutil.copyfile(controls_path, work / "controls.txt")
            command += ["--control-sgrna", "controls.txt"]
        process = subprocess.run(command, cwd=work, capture_output=True, text=True, check=False)
        log = process.stdout + process.stderr
        (output / "execution.log").write_text(log)
        for artifact in work.glob("screen.*"):
            if artifact.is_file():
                shutil.copyfile(artifact, output / artifact.name)
        if process.returncode or not (output / "screen.gene_summary.txt").is_file():
            raise RuntimeError(f"MAGeCK did not complete; inspect {output / 'execution.log'}")
    # 0.5.9.5 normalizes cttab_sel in selected_samples_id = controlgroup + treatgroup
    # order before any paired-guide expansion, rather than in original count-column order.
    normalization_info = normalization_evidence(log, normalization, control + treatment)
    hits = read_gene_hits(output / "screen.gene_summary.txt", fdr)
    report = {"mageck_version": version, "command": command, "count_sha256": hashlib.sha256(Path(count_path).read_bytes()).hexdigest(),
              "library_sha256": hashlib.sha256(Path(library_path).read_bytes()).hexdigest() if library_path else None,
              "control_guides_sha256": hashlib.sha256(Path(controls_path).read_bytes()).hexdigest() if controls_path else None,
              "control_guide_ids": Path(controls_path).read_text().splitlines() if controls_path else [],
              "normalization": normalization_info, "fdr_threshold": fdr, "qc": qc, "hits": hits}
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["qc", "test"])
    parser.add_argument("--counts", required=True, type=Path)
    parser.add_argument("--control", nargs="+", required=True)
    parser.add_argument("--treatment", nargs="+", required=True)
    parser.add_argument("--library", type=Path)
    parser.add_argument("--control-guides", type=Path)
    parser.add_argument("--paired", action="store_true")
    parser.add_argument("--normalization", choices=["median", "total", "control", "none"], default="median")
    parser.add_argument("--output", type=Path, help="New directory for test output; JSON path for QC")
    parser.add_argument("--mageck", default="mageck")
    parser.add_argument("--fdr", type=float, default=.05)
    args = parser.parse_args()
    if args.mode == "test":
        if args.output is None:
            parser.error("test requires --output")
        report = run_test(args.counts, args.output, args.control, args.treatment, args.library,
                          args.control_guides, args.paired, args.normalization, args.mageck, args.fdr)
    else:
        report = inspect_screen(args.counts, args.control, args.treatment, args.library, args.control_guides, args.paired)
        if args.output:
            args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

````
