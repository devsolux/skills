---
name: bioinformatics-qiime2-amplicon
description: "Processes paired-end 16S amplicon reads into QIIME 2 ASVs and taxonomy with retained artifact provenance. Checks paired FASTQ manifests, primer orientation diagnostics, predicted post-trimming overlap, sample IDs, runtime versions and read retention, and guides selection of compatible taxonomic classifiers."
relations: "bioinformatics-phylogenetics, bioinformatics-scikit-bio, data-science-statistical-analysis"
metadata:
  category: "bioinformatics"
  display-name: "QIIME 2 paired-end 16S amplicons"
  source-file: "bioinformatics/bioinformatics-qiime2-amplicon.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Processes paired-end 16S amplicon reads into QIIME 2 ASVs and taxonomy with retained artifact provenance."
---

# QIIME 2 paired-end 16S amplicons

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-qiime2-amplicon --output /tmp/bioinformatics-qiime2-amplicon-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Use for a demultiplexed, paired-end 16S assay with known primers, quality encoding, expected insert
length, and sample metadata. This bounded workflow imports reads, removes 5′ primers, denoises with
DADA2, classifies ASVs using an explicitly supplied classifier, and retains `.qza`/`.qzv` provenance.
Do not treat read counts as absolute cell counts or taxonomy assignments as strain identification.

## Establish the assay before running

- Confirm Phred+33, read orientation, primer sequences **as sequenced** in forward/reverse reads,
  and whether primers have already been removed. The bundled runner requires primers still
  present at the 5′ ends; it anchors Cutadapt matching and discards untrimmed pairs. Already
  trimmed reads need a direct import → DADA2 workflow with that omission recorded in provenance.
- Choose truncation positions from actual per-base quality and error profiles. `trunc-f/r` are
  positions **after primer removal**. The expected maximum insert length also excludes primers.
  Require `trunc_f + trunc_r - maximum_insert_length >= 12`; use a margin for length variation.
  The check predicts geometrical overlap, not successful biological merging.
- Choose a classifier whose reference database, taxonomic coverage, orientation and training
  approach fit the assay. Full-length classifiers are supported; primer-region-specific training
  is not mandatory. Match its scikit-learn version exactly to the installed environment
  (the official 2026.7 distribution pins 1.7.1). Record source URL, database version and checksum.
  QIIME's current data-resources page links externally hosted classifiers for 2026.4 and later;
  its older downloads are not automatically compatible. Do not automatically fetch
  an arbitrary “latest” classifier or reuse an incompatible serialized sklearn model. Load sklearn
  classifier artifacts only from trusted sources: QZA format validation does not make an
  untrusted serialized model safe.
- Include extraction blanks, PCR negatives, and a mock community where available. The runner
  rejects empty FASTQs; preserve empty-control IDs separately and report them rather than silently
  deleting control evidence. Assess contamination before ecological interpretation.

## Input files

Manifest is a **tab-separated** `PairedEndFastqManifestPhred33V2` file with exactly these headers:

```text
sample-id	forward-absolute-filepath	reverse-absolute-filepath
sample1	/data/sample1_R1.fastq.gz	/data/sample1_R2.fastq.gz
```

This is the helper's deliberately narrow manifest profile. Use actual tab characters, literal
absolute paths visible to the runtime (expand environment variables before calling this helper),
and one row per sample; no comment/directive rows or additional columns in this manifest.
Do not reverse-complement R2 files. Sample metadata is a tab-separated file with first column
`sample-id`, unique IDs matching the manifest, and optional `#q2:types` annotation. Include
covariates and biological replicate IDs needed downstream.
The helper checks metadata IDs and row structure; QIIME performs full metadata typing/directive
validation during execution. Metadata used by actions persists in artifact provenance, so use
de-identified biological replicate IDs.

## Execute

The helper lives at [scripts/amplicon_workflow.py](#resource-f3b91ee592c8f393). Commands below
assume the skill directory is the working directory. First validate
without QIIME. These example primers and lengths are **illustrative**, not universal assay settings:

```bash
python scripts/amplicon_workflow.py validate \
  --manifest manifest.tsv --metadata sample-metadata.tsv \
  --primer-f GTGYCAGCMGCCGCGGTAA --primer-r GGACTACNVGGGTWTCTAAT \
  --trunc-f 220 --trunc-r 200 --amplicon-max 300
```

Then run in the QIIME 2 2026.7 environment with a compatible classifier. This study-specific
invocation is illustrative; choose lengths using a preceding quality inspection or pilot:

```bash
python scripts/amplicon_workflow.py run \
  --manifest manifest.tsv --metadata sample-metadata.tsv \
  --primer-f GTGYCAGCMGCCGCGGTAA --primer-r GGACTACNVGGGTWTCTAAT \
  --trunc-f 220 --trunc-r 200 --amplicon-max 300 \
  --classifier compatible-classifier.qza --threads 4 --output run01
```

`run` executes immediately, writes only to a fresh output directory, and stops on a failing QIIME
command. It streams through every paired FASTQ record to catch mismatched IDs/order/counts,
checks sequence/quality consistency and sample alignment, and profiles the first 1,000 read pairs
for exact IUPAC primer matches. Low exact-match rates are warnings: Cutadapt allows mismatches,
but a low rate can also indicate incorrect orientation, adapters, or already-trimmed data.
At least one complete pair per sample must meet nominal post-primer truncation lengths.
These length estimates subtract the stated primer lengths; they do not simulate Cutadapt indels
or quality filtering, and do not establish that any pair will actually merge.

The runner uses `--output-dir` for plugin methods with evolving output sets, preserving Cutadapt
statistics and DADA2 base-transition artifacts when supplied by the release. The 2026.7 table
summary also produces `feature-frequencies.qza` and `sample-frequencies.qza` beside `table.qzv`.
It records
`qiime-info.txt`, `commands.json`, `workflow.log`, input QC, classifier checksum and output artifact
checksums. It runs maximum-level QIIME artifact validation before reporting completion.
See [references/runtime-and-interpretation.md](#resource-04429feea780de6d) for the
release-pinned runtime, actual validation scope, restart handling and scientific interpretation.

## Inspect results before analysis

Open `trimmed.qzv`, `table.qzv`, and `taxa.qzv` in a local QIIME visualization environment or
[QIIME 2 View](https://view.qiime2.org/) as appropriate for the data. Examine quality/length profiles,
per-sample depth and dominant taxa. Retain original artifacts rather than replacing them with
CSV/BIOM exports: exports do not retain the original provenance graph.

`retention-qc.json` compares raw pairs with DADA2 input and non-chimeric reads, so trimming losses
remain visible. A <50% retained fraction is a review heuristic, not a universal rejection rule.
Inspect the individual stages in `stats/stats.tsv`: filtering loss suggests quality/expected-error
settings; loss after forward denoising includes reverse-denoising and merging failures; chimera loss warrants reviewing library
quality and parameters. Investigate missing/zero samples and control behavior before rarefaction,
diversity, or differential abundance. Those downstream analyses need a separate design decision;
this skill does not choose a rarefaction depth automatically.
The standalone `retention stats.tsv` subcommand knows only DADA2 input counts: it reports
`raw_pairs: null` and names that denominator explicitly. It supports merged-only paired DADA2
statistics, as produced by this runner; it rejects retained-unmerged/concatenated-read statistics.

## Primary references

- [Current installation entry point](https://library.qiime2.org/quickstart/qiime2) and
  [amplicon documentation](https://amplicon-docs.qiime2.org/en/latest/).
- [Import formats](https://amplicon-docs.qiime2.org/en/latest/how-to-guides/how-to-import/).
- [Cutadapt actions](https://amplicon-docs.qiime2.org/en/latest/references/plugins/cutadapt/) and
  [DADA2 actions](https://amplicon-docs.qiime2.org/en/latest/references/plugins/dada2/).
- [Classifier data resources](https://library.qiime2.org/data-resources).

The rolling documentation may describe a development release. Inspect `qiime info` and action
`--help` in the exact installed environment before adapting the pinned runner to a later release.

## Runtime notes

### Environment and dependencies

Python 3.10+ for the standard-library validation helper; QIIME 2 2026.7 distribution with cutadapt, dada2, demux, feature-table, feature-classifier, taxa and types plugins for execution. Install through the official conda/container distribution, not PyPI. Requires a compatible trusted classifier and network for installation/reference downloads.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "2026.7"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/runtime-and-interpretation.md`](#resource-04429feea780de6d)
- [`scripts/amplicon_workflow.py`](#resource-f3b91ee592c8f393)

<a id="resource-04429feea780de6d"></a>

### `references/runtime-and-interpretation.md`

<!-- embedded-resource: {"path":"references/runtime-and-interpretation.md","encoding":"utf-8","bytes":13632,"sha256":"d364d7f4ae66d3481168f71ce677e188c6135db349d498744ebf387223cd9741"} -->
````markdown
# Release-pinned runtime and interpretation

## Installation and environment

This runner targets **QIIME 2 2026.7**, still the stable release selected by the official
quickstart on 2026-10-01. The official distribution image is
`quay.io/qiime2/qiime2:2026.7` (the image naming changed from earlier `amplicon` releases).
Use the official [quickstart](https://library.qiime2.org/quickstart/qiime2) for its conda environment
or container. A PyPI package with a similar name is not a replacement for the distribution's R,
DADA2 and plugin environment. On Apple Silicon, the previously tested container uses Linux amd64
emulation; official conda instructions require x86-64/Rosetta, rather than an ARM build.

For example, mount a data directory at `/data` and this skill at `/skill`, and run the Python helper
inside the container. Manifest absolute paths must be `/data/...`, not host-only paths. Ensure
enough disk space for both image download/unpacking and working artifacts; artifact creation can
copy/intermediately materialize the reads.

This installation example was checked against current documentation, not rerun during the
2026-10-01 refresh:

```bash
docker run --rm --platform linux/amd64 \
  -v "$PWD/data:/data" -v "$PWD/qiime2-amplicon:/skill:ro" \
  quay.io/qiime2/qiime2:2026.7 qiime info
```

`qiime info` and `qiime dada2 denoise-paired --help` in the target environment are the authoritative
command contract. Rolling web documentation can already describe `2026.10.0.dev0` and Python
`rachis` imports while an installed release has a different action signature. The runner uses the
CLI and release check rather than relying on rolling Python import paths. Both trimming and
DADA2 use `--output-dir`, preserving release-specific additional outputs. In 2026.7,
`feature-table summarize` takes `--m-metadata-file` and produces `--o-summary`,
`--o-feature-frequencies`, and `--o-sample-frequencies`; older tutorials using
`--m-sample-metadata-file` and `--o-visualization` do not apply to this action.
The helper checks the framework, q2cli and every used plugin's version line, rather than accepting
an unrelated occurrence of `2026.7` in the environment report. Development/mixed releases fail
preflight. This verifies reported package versions, not native-library health.

## Verified 2026.7 action contract

The 2026.7.0 plugin registrations and implementations were checked alongside rolling docs:

| Action | Contract used by this workflow |
| --- | --- |
| `tools import` | `SampleData[PairedEndSequencesWithQuality]`, format `PairedEndFastqManifestPhred33V2`; `.qza` output. The underlying V2 manifest is QIIME metadata; this helper accepts a narrower literal-path three-column profile. |
| `cutadapt trim-paired` | `demultiplexed_sequences`, IUPAC `front_f/front_r` anchored with `^`, `discard_untrimmed`, `cores`; outputs `trimmed_sequences` and `stats` (`ImmutableMetadata`). With both primers supplied, default pair filtering discards a pair if either mate is untrimmed. |
| `demux summarize` | `data` input and `visualization` output; positional quality plots sample reads, rather than verifying all per-base qualities. |
| `dada2 denoise-paired` | `demultiplexed_seqs`, positive `trunc_len_f/r`, zero `trim_left_f/r`, `min_overlap`, `n_threads`; outputs table, representative sequences, denoising stats and base-transition stats. |
| `feature-table summarize` | A pipeline accepting `table` and metadata; produces two `ImmutableMetadata` artifacts and a `summary` visualization. |
| `feature-classifier classify-sklearn` | `TaxonomicClassifier` and sequence reads, `n_jobs`; output `FeatureData[Taxonomy]`. Default confidence is 0.7; `read_orientation=auto` selects an orientation using the first 100 reads. |
| `taxa barplot` | Frequency table, taxonomy and metadata; all table feature IDs need taxonomy annotations. `barplot` remains supported; the separate `barplot2` is experimental. |
| `tools export` / `tools validate` | Export the DADA2 stats artifact to `stats.tsv`; validate each QZA with positional artifact path and `--level max`. Exports omit artifact provenance. |

The fixture additionally imports `FeatureData[Sequence]` and headerless
`FeatureData[Taxonomy]` using `HeaderlessTSVTaxonomyFormat`, then calls
`feature-classifier fit-classifier-naive-bayes` with `reference_reads` and `reference_taxonomy`
to produce a `TaxonomicClassifier`. These are local CLI/plugin APIs, not hosted analysis endpoints.

Defaults matter: the runner inherits Cutadapt error rate 0.1, indel matching, one removal pass and
no quality trimming; DADA2 uses maximum expected errors 2 per mate, `trunc_q=2`, independent
denoising, consensus chimera removal, zero merge mismatches and `retain_unmerged=False`.
DADA2's minimum overlap API permits 4 or more bases, but this helper deliberately requires at
least 12. `retain_unmerged=True` produces linked sequences and adds concatenated counts; those
are outside this helper's merged-ASV retention contract. Samples with zero retained frequency
remain represented by the default `retain_all_samples=True`. The official distribution pins
Cutadapt 5.2, R 4.5.2 and DADA2 1.38.0; do not independently upgrade them in the pinned environment.

## Classifiers and provenance

Supply a trusted `TaxonomicClassifier` with suitable database coverage, training choices and
compatible QIIME/scikit-learn environment. Full-length training is supported; the official resource
page no longer requires region-specific classifiers. Record database citation, any region extraction primers,
training parameters, confidence threshold, source URL, artifact UUID and SHA-256. Keep the training
artifact lineage when available. QIIME's ZIP/schema validation does not establish the safety of an
untrusted serialized sklearn model.

If no matching classifier exists, train within the target distribution from an appropriate curated
reference sequence/taxonomy pair using its feature-classifier actions. A classifier trained on a
tiny test reference only validates execution and label plumbing; it says nothing about taxonomic
accuracy on biological samples. Do not silently substitute such a test reference for a real database.

The resulting QZA files preserve QIIME action provenance. `commands.json` supplements this with
actual CLI arguments; the runner also records release information and hashes. Copying only exported
FASTA/TSV/BIOM loses the artifact provenance graph. Retain the original FASTQs and classifier.

## Read retention and assay interpretation

The helper's overlap formula assumes fixed positive DADA2 truncation positions after primer
removal, no additional `trim-left`, and an upper bound on primer-free amplicon length. Use the
longest plausible insert rather than its mean. ITS and other highly variable-length amplicons need
a different strategy; applying a 16S fixed-length workflow can preferentially exclude taxa.

Exact primer-prefix matching profiles only the first 1,000 pairs. It is a diagnostic, not a
Cutadapt simulator: Cutadapt allows mismatches/indels according to its defaults. Anchoring assumes
primers begin at base one; staggered primers or remaining sequencing adapters need explicit
adaptation. The helper inspects every record for paired IDs, sequence/quality lengths and raw counts.
Phred+33 character validation cannot establish that the acquisition actually used Phred+33 rather
than Phred+64; obtain that fact from sequencing metadata.

Use `stats/stats.tsv` to localize losses. Raw → DADA2 input includes primer trimming; input →
filtered reflects quality/length/error limits; denoised is the forward-denoised count, so denoised →
merged includes both reverse-denoising and merging losses; merged →
non-chimeric tests chimera removal. The runner's 50% retention warning is a review heuristic.
Do not automatically relax quality settings until every sample passes. Compare loss patterns by
batch, treatment, read quality, and controls, and report samples excluded from downstream analyses.

ASVs are denoised marker-gene sequences, not guaranteed species or organisms. 16S copy number,
primer bias and contamination affect abundance. Taxonomic confidence does not remove ambiguity
in a short region. Preserve unassigned features and investigate them before choosing exclusions.
Classifier confidence is a model threshold, not a calibrated probability of species identity;
automatic orientation detection does not establish the assay's biological orientation.
This fixed-length workflow also assumes no unresolved opposite-primer read-through; short inserts
can violate that assumption even when the maximum-length overlap check passes.

## Restart behavior

The runner stops at the first failed command and leaves its log, command list and completed QZA
artifacts intact. It requires a new output directory for an entire rerun. To resume a specific step,
use the recorded QIIME command with validated preceding artifacts and a new output path, keeping
the original parameters unless the failure evidence justifies a change. A changed trimming or
DADA2 parameter produces a different analysis, not an interchangeable continuation.

## Earlier native integration evidence

The following is the pre-existing bounded native-run record. The 2026-10-01 refresh verified current
official documentation/source and reran portable input/retention tests; it did **not** rerun QIIME,
install its distribution, or independently revalidate the archived container digest. The example
workflow is therefore source-verified for the pinned release, with the earlier native evidence
bounded as described below.

The bounded regression used the official `quay.io/qiime2/qiime2:2026.7` image at digest
`sha256:ffde217254fe71bc3ace7f17d4ee5efebbad4f81dab52b6af8aee124ebc713c8`, under Linux
amd64 emulation on Apple Silicon. `qiime info` reported Python 3.12.13, rachis/q2cli 2026.7.0,
and the relevant plugins at 2026.7.0.

Ten nonempty paired samples, each with 100 pairs, derive from the official q2-dada2 regression
fixture at commit `8bbf5158d6c71b37b57a0e1f6e2b1cb69b9e96d7`. Synthetic Q40 primer prefixes were
added so the real Cutadapt stage restores the original upstream reads. The original empty BLANK
control is documented separately. DADA2 recovered exactly the expected **18 ASV sequences and
243 non-chimeric reads**; every sample's input, filtered, denoised, merged and non-chimeric counts
matched the upstream expected table. Two samples have zero retained reads, deliberately exercising
retention reporting rather than silently removing those samples from QC.

The run trained a tiny classifier inside the same environment using the expected sequences and
invented `SyntheticFixture` labels. Real `classify-sklearn` assigned those domain labels to all
18 ASVs, and table/taxonomy visualizations were produced. This verifies artifact and classification
plumbing, not biological taxonomic accuracy or a production database's suitability.

The initial run exposed the changed 2026.7 feature-table summary arguments described above.
After correcting the runner, execution resumed from the already completed DADA2 artifacts;
input import, trimming and denoising were not rerun. The runtime evidence retains both the failed
and corrected commands and the original artifact provenance. In a repository checkout,
`tests/qiime2-amplicon/run_integration.py --output FRESH_DIRECTORY` stages the bundled licensed
fixtures and runs the corrected workflow. Its `--verify-only RESULTS_DIRECTORY` mode independently
checks exact stage counts, ASV sequences, taxonomy feature IDs and synthetic labels, and artifact
action provenance. The portable pytest suite uses only the standard library and does not launch
or download the large QIIME distribution.

All **10 generated QZA artifacts** passed maximum-level QIIME validation. After three sequential
checks had passed, the remaining independent read-only checks used at most three identical
containers concurrently; an interrupted fourth check was recorded and rerun. The final retention
report was generated with the same bundled `retention` and `digest` functions. The standalone
integration verifier passed all count, sequence, taxonomy identity and action-provenance checks.
These results establish regression behavior on the small fixture, not DADA2 error-model
calibration or taxonomic accuracy for a new biological study.

## Official sources reviewed

- [Distribution dependency pins](https://github.com/qiime2/distributions/blob/dev/2026.7/qiime2/released/rachis-qiime2-linux-64-conda.yml).
- [DADA2 2026.7.0 source](https://github.com/qiime2/q2-dada2/tree/2026.7.0/q2_dada2),
  [Cutadapt 2026.7.0 source](https://github.com/qiime2/q2-cutadapt/tree/2026.7.0/q2_cutadapt),
  and [Cutadapt 5.2 paired filtering](https://cutadapt.readthedocs.io/en/v5.2/guide.html#filtering-paired-end-reads).
- [Feature-table registration](https://github.com/qiime2/q2-feature-table/blob/2026.7.0/q2_feature_table/plugin_setup.py),
  [demux registration](https://github.com/qiime2/q2-demux/blob/2026.7.0/q2_demux/plugin_setup.py),
  [taxa registration](https://github.com/qiime2/q2-taxa/blob/2026.7.0/q2_taxa/plugin_setup.py).
- [Classifier source](https://github.com/qiime2/q2-feature-classifier/tree/2026.7.0/q2_feature_classifier)
  and [current classifier resources](https://library.qiime2.org/data-resources).
- [Manifest implementation](https://github.com/qiime2/q2-types/blob/2026.7.0/q2_types/per_sample_sequences/_formats.py),
  [metadata rules](https://use.qiime2.org/en/latest/references/metadata/),
  and [CLI tools](https://github.com/rachis-org/rachis-cli/blob/2026.7.0/q2cli/builtin/tools.py).

````

<a id="resource-f3b91ee592c8f393"></a>

### `scripts/amplicon_workflow.py`

<!-- embedded-resource: {"path":"scripts/amplicon_workflow.py","encoding":"utf-8","bytes":15621,"sha256":"4f781d70594f8624af3ad71e3cdedc0f5cbcd285ed630a3277cae2fe8a94827a"} -->
````python
#!/usr/bin/env python3
"""Validate paired-end amplicons and run a provenance-preserving QIIME 2 workflow."""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import subprocess

IUPAC = dict(zip('ACGTRYSWKMBDHVN', ['A', 'C', 'G', 'T', 'AG', 'CT', 'GC', 'AT', 'GT', 'AC', 'CGT', 'AGT', 'ACT', 'ACG', 'ACGT']))
ID_HEADERS = {'id', 'sampleid', 'sample id', 'sample-id', 'featureid', 'feature id', 'feature-id'}
LEGACY_ID_HEADERS = {'#SampleID', '#Sample ID', '#OTUID', '#OTU ID', 'sample_name'}


def id_header(value: str) -> bool:
    return value.lower() in ID_HEADERS or value in LEGACY_ID_HEADERS


def fastq(path: Path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='ascii') as handle:
        while True:
            name = handle.readline()
            if not name:
                break
            sequence, plus, quality = (handle.readline().rstrip('\r\n') for _ in range(3))
            if not name.startswith('@') or not plus.startswith('+') or not sequence or len(sequence) != len(quality):
                raise ValueError(f'Malformed four-line FASTQ record in {path}')
            if set(sequence.upper()) - set('ACGTN') or any(not 33 <= ord(c) <= 126 for c in quality):
                raise ValueError(f'Invalid sequence or Phred+33 characters in {path}')
            tokens = name[1:].split()
            identifier = re.sub(r'/[12]$', '', tokens[0]) if tokens else ''
            if not identifier:
                raise ValueError(f'Empty FASTQ read identifier in {path}')
            yield identifier, sequence.upper()


def primer_match(sequence: str, primer: str) -> bool:
    return len(sequence) >= len(primer) and all(base in IUPAC[p] for base, p in zip(sequence, primer))


def read_metadata(path: Path) -> set[str]:
    with path.open(encoding='utf-8-sig') as handle:
        rows = [[cell.strip() for cell in row] for row in csv.reader(handle, delimiter='\t')]
    rows = [row for row in rows if any(row) and
            (not row[0].startswith('#') or row[0] in LEGACY_ID_HEADERS)]
    if not rows:
        raise ValueError('Metadata is empty')
    if not id_header(rows[0][0]):
        raise ValueError('Use sample-id as the first metadata header')
    columns = rows[0][1:]
    if any(not c or id_header(c) for c in columns) or len({c.lower() for c in columns}) != len(columns):
        raise ValueError('Metadata has empty, reserved, or duplicate column names')
    if any(len(row) != len(rows[0]) for row in rows[1:]):
        raise ValueError('Metadata rows must have the same number of columns as the header')
    samples = [row[0] for row in rows[1:]]
    if not samples or any(not s or id_header(s) for s in samples) or len(samples) != len(set(samples)):
        raise ValueError('Metadata has empty, reserved, or duplicate sample IDs')
    return set(samples)


def validate(manifest: Path, metadata: Path, primer_f: str, primer_r: str,
             trunc_f: int, trunc_r: int, amplicon_max: int, min_overlap: int = 12) -> dict:
    primers = (primer_f.upper(), primer_r.upper())
    if any(not p or set(p) - set(IUPAC) for p in primers):
        raise ValueError('Both primers must be nonempty IUPAC DNA, written 5-prime to 3-prime as sequenced')
    if min(trunc_f, trunc_r, amplicon_max) <= 0 or min_overlap < 12:
        raise ValueError('Positive post-primer truncation/amplicon lengths and overlap >=12 are required')
    overlap = trunc_f + trunc_r - amplicon_max
    if overlap < min_overlap:
        raise ValueError(f'Only {overlap} bp overlap remains; need at least {min_overlap}')
    with manifest.open(newline='', encoding='utf-8-sig') as handle:
        reader = csv.DictReader(handle, delimiter='\t')
        fields = ['sample-id', 'forward-absolute-filepath', 'reverse-absolute-filepath']
        if reader.fieldnames != fields:
            raise ValueError(f'PairedEndFastqManifestPhred33V2 requires tab-separated columns {fields}')
        rows = list(reader)
    seen, paths, results = set(), set(), []
    for row in rows:
        if None in row or any(row[key] is None or not row[key].strip() for key in fields):
            raise ValueError('Manifest rows must contain exactly three nonempty tab-separated cells')
        sample = row['sample-id'].strip()
        if sample.startswith('#') or id_header(sample) or sample in seen:
            raise ValueError(f'Reserved or duplicate sample ID: {sample}')
        seen.add(sample)
        files = [Path(row[key].strip()) for key in fields[1:]]
        if any(not p.is_absolute() or not p.is_file() for p in files):
            raise ValueError(f'{sample}: FASTQ paths must be absolute existing files')
        if len({p.resolve() for p in files}) != 2 or any(p.resolve() in paths for p in files):
            raise ValueError(f'{sample}: repeated forward/reverse FASTQ file')
        paths.update(p.resolve() for p in files)
        count, matched, too_short, long_pairs = 0, [0, 0], [0, 0], 0
        for forward, reverse in itertools.zip_longest(fastq(files[0]), fastq(files[1])):
            if forward is None or reverse is None or forward[0] != reverse[0]:
                raise ValueError(f'{sample}: paired read IDs/order/counts do not match')
            count += 1
            long_pairs += all(len(read[1]) - len(primers[i]) >= (trunc_f, trunc_r)[i]
                              for i, read in enumerate((forward, reverse)))
            for i, read in enumerate((forward, reverse)):
                sequence = read[1]
                if count <= 1000:
                    matched[i] += primer_match(sequence, primers[i])
                too_short[i] += len(sequence) - len(primers[i]) < (trunc_f, trunc_r)[i]
        if long_pairs == 0:
            raise ValueError(f'{sample}: no read pairs meet nominal truncation lengths after primer removal')
        results.append({'sample_id': sample, 'raw_pairs': count,
                        'nominal_length_eligible_pairs': long_pairs,
                        'exact_primer_fraction_first_1000': [v/min(count, 1000) for v in matched],
                        'short_fraction_before_quality_filter': [v/count for v in too_short]})
    if not seen or read_metadata(metadata) != seen:
        raise ValueError('Manifest and metadata sample IDs must match exactly')
    warnings = [f"{s['sample_id']}: fewer than 80% exact primer-prefix matches; inspect orientation/adapters"
                for s in results if min(s['exact_primer_fraction_first_1000']) < 0.8]
    return {'samples': results, 'minimum_predicted_overlap': overlap, 'warnings': warnings}


def retention(path: Path, raw_counts: dict[str, int] | None = None) -> dict:
    if raw_counts is not None and any(type(v) is not int or v < 0 for v in raw_counts.values()):
        raise ValueError('Raw read-pair counts must be nonnegative integers')
    with path.open() as handle:
        reader = csv.DictReader((line for line in handle if not line.startswith('#q2:')), delimiter='\t')
        rows = list(reader)
    summaries, warnings = [], []
    for row in rows:
        sample = row.get('sample-id', row.get('sampleid', row.get('#SampleID')))
        if not sample or not sample.strip():
            raise ValueError('DADA2 statistics lack sample IDs')
        sample = sample.strip()
        if 'concatenated' in row:
            raise ValueError('Retention helper requires merged-only DADA2 statistics (retain_unmerged=False)')
        counts = [float(row[key]) for key in ['input', 'filtered', 'denoised', 'merged', 'non-chimeric']]
        if any(not math.isfinite(x) or x < 0 or not x.is_integer() for x in counts):
            raise ValueError('Invalid DADA2 read counts')
        if any(b > a for a, b in zip(counts, counts[1:])):
            raise ValueError('DADA2 retained counts increase between stages')
        if raw_counts is not None and sample not in raw_counts:
            raise ValueError('DADA2 statistics contain samples absent from raw read counts')
        raw = raw_counts[sample] if raw_counts is not None else int(counts[0])
        if counts[0] > raw:
            raise ValueError('DADA2 input exceeds raw read pairs')
        fraction = counts[-1]/raw if raw else 0.0
        basis = 'raw pairs' if raw_counts is not None else 'DADA2 input pairs'
        if fraction < 0.5:
            warnings.append(f'{sample}: retained {fraction:.1%} of {basis}; inspect trimming, quality, merging, chimeras')
        summaries.append({'sample_id': sample, 'raw_pairs': raw if raw_counts is not None else None,
                          'retention_denominator': basis, 'dada2_input': int(counts[0]),
                          'non_chimeric': int(counts[-1]), 'retained_fraction': fraction})
    ids = [r['sample_id'] for r in summaries]
    if not ids or len(ids) != len(set(ids)) or (raw_counts is not None and set(ids) != set(raw_counts)):
        raise ValueError('Missing/duplicate samples in DADA2 statistics')
    return {'samples': summaries, 'warnings': warnings}


def validate_runtime(info: str) -> None:
    versions = {key.strip().replace('_', '-'): value.strip()
                for line in info.splitlines() if ':' in line
                for key, value in [line.split(':', 1)]}
    required = ['rachis version', 'q2cli version', 'cutadapt', 'dada2', 'demux',
                'feature-table', 'feature-classifier', 'taxa', 'types']
    incompatible = [name for name in required
                    if not re.fullmatch(r'2026\.7\.\d+', versions.get(name, ''))]
    if incompatible:
        raise ValueError('This runner requires stable QIIME 2 2026.7 and matching plugins; '
                         'missing or incompatible: ' + ', '.join(incompatible))


def run(args) -> dict:
    qc = validate(args.manifest, args.metadata, args.primer_f, args.primer_r,
                  args.trunc_f, args.trunc_r, args.amplicon_max, args.min_overlap)
    output = args.output.resolve()
    if output.exists() and any(output.iterdir()):
        raise ValueError('Use a fresh output directory; retain prior QIIME artifacts and provenance')
    if not args.classifier.is_file():
        raise ValueError('Provide a release-compatible TaxonomicClassifier .qza')
    info = subprocess.run([args.qiime, 'info'], check=True, text=True, capture_output=True).stdout
    validate_runtime(info)
    output.mkdir(parents=True, exist_ok=True)
    (output/'qiime-info.txt').write_text(info)
    (output/'input-qc.json').write_text(json.dumps(qc, indent=2)+'\n')
    commands = []
    def invoke(*parts):
        command = [args.qiime, *map(str, parts)]
        commands.append(command)
        (output/'commands.json').write_text(json.dumps(commands, indent=2)+'\n')
        with (output/'workflow.log').open('a') as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    invoke('tools', 'validate', args.classifier.resolve(), '--level', 'max')
    invoke('tools', 'import', '--type', 'SampleData[PairedEndSequencesWithQuality]',
           '--input-format', 'PairedEndFastqManifestPhred33V2', '--input-path', args.manifest.resolve(),
           '--output-path', output/'demux.qza')
    invoke('cutadapt', 'trim-paired', '--i-demultiplexed-sequences', output/'demux.qza',
           '--p-front-f', '^'+args.primer_f.upper(), '--p-front-r', '^'+args.primer_r.upper(),
           '--p-discard-untrimmed', '--p-cores', args.threads, '--output-dir', output/'cutadapt')
    invoke('demux', 'summarize', '--i-data', output/'cutadapt/trimmed_sequences.qza', '--o-visualization', output/'trimmed.qzv')
    invoke('dada2', 'denoise-paired', '--i-demultiplexed-seqs', output/'cutadapt/trimmed_sequences.qza',
           '--p-trunc-len-f', args.trunc_f, '--p-trunc-len-r', args.trunc_r,
           '--p-trim-left-f', 0, '--p-trim-left-r', 0, '--p-min-overlap', args.min_overlap,
           '--p-n-threads', args.threads, '--output-dir', output/'denoise')
    invoke('feature-table', 'summarize', '--i-table', output/'denoise/table.qza',
           '--m-metadata-file', args.metadata.resolve(), '--o-summary', output/'table.qzv',
           '--o-feature-frequencies', output/'feature-frequencies.qza',
           '--o-sample-frequencies', output/'sample-frequencies.qza')
    invoke('feature-classifier', 'classify-sklearn', '--i-classifier', args.classifier.resolve(),
           '--i-reads', output/'denoise/representative_sequences.qza', '--p-n-jobs', args.threads,
           '--o-classification', output/'taxonomy.qza')
    invoke('taxa', 'barplot', '--i-table', output/'denoise/table.qza', '--i-taxonomy', output/'taxonomy.qza',
           '--m-metadata-file', args.metadata.resolve(), '--o-visualization', output/'taxa.qzv')
    invoke('tools', 'export', '--input-path', output/'denoise/denoising_stats.qza',
           '--output-path', output/'stats')
    artifacts = sorted(output.rglob('*.qza'))
    for artifact in artifacts:
        invoke('tools', 'validate', artifact, '--level', 'max')
    result = retention(output/'stats/stats.tsv', {s['sample_id']: s['raw_pairs'] for s in qc['samples']})
    result.update({'classifier_sha256': digest(args.classifier),
                   'manifest_sha256': digest(args.manifest), 'metadata_sha256': digest(args.metadata),
                   'artifacts': {str(p.relative_to(output)): digest(p) for p in artifacts}})
    (output/'retention-qc.json').write_text(json.dumps(result, indent=2)+'\n')
    return result


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024*1024), b''):
            value.update(block)
    return value.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    for action in ['validate', 'run']:
        command = sub.add_parser(action)
        command.add_argument('--manifest', type=Path, required=True)
        command.add_argument('--metadata', type=Path, required=True)
        command.add_argument('--primer-f', required=True)
        command.add_argument('--primer-r', required=True)
        command.add_argument('--trunc-f', type=int, required=True)
        command.add_argument('--trunc-r', type=int, required=True)
        command.add_argument('--amplicon-max', type=int, required=True, help='Maximum expected biological insert length AFTER removing primers')
        command.add_argument('--min-overlap', type=int, default=12)
        if action == 'run':
            command.add_argument('--classifier', type=Path, required=True)
            command.add_argument('--output', type=Path, required=True)
            command.add_argument('--qiime', default='qiime')
            command.add_argument('--threads', type=int, default=1)
    stats = sub.add_parser('retention')
    stats.add_argument('stats_tsv', type=Path)
    args = parser.parse_args()
    try:
        if args.action == 'run':
            if args.threads < 1:
                raise ValueError('threads must be positive')
            result = run(args)
        elif args.action == 'validate':
            result = validate(args.manifest, args.metadata, args.primer_f, args.primer_r,
                              args.trunc_f, args.trunc_r, args.amplicon_max, args.min_overlap)
        else:
            result = retention(args.stats_tsv)
    except (ValueError, OSError, EOFError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'Error: {exc}\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()

````
