---
name: bioinformatics-pacsomatic
description: "Prepares and launches nf-core/pacsomatic matched tumor-normal PacBio HiFi genomics workflows from unaligned BAM inputs. Supports samplesheet generation, pinned Nextflow launch artifacts, local checks, LSF/Slurm/PBS Pro/SGE launcher submission, and startup troubleshooting. Use for pacsomatic run preparation and execution, not general short-read somatic analysis or medical imaging PACS."
relations: "bioinformatics-nextflow, bioinformatics-pysam, bioinformatics-tiledbvcf"
metadata:
  category: "bioinformatics"
  display-name: "pacsomatic"
  source-file: "bioinformatics/bioinformatics-pacsomatic.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Prepares and launches nf-core/pacsomatic matched tumor-normal PacBio HiFi genomics workflows from unaligned BAM inputs."
---

# pacsomatic

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-pacsomatic --output /tmp/bioinformatics-pacsomatic-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use [scripts/run_pacsomatic.py](#resource-d8dd4fa79d3a1fdc) to prepare one matched
PacBio HiFi tumor/normal pair, generate a samplesheet and reproducible launch
artifacts, and launch locally or submit the **Nextflow driver** to a scheduler.
The pipeline realigns input BAMs; this helper targets unaligned HiFi BAMs and
optional PacBio `.pbi` indexes. Do not substitute short reads or treat a BAM
filename as evidence of platform, matched identity, or methylation information.

The reviewed upstream `dev` commit is
`24c84cb371b0339c1d65a4de9451671945e19772`. GitHub had no releases or tags on
2026-10-01, despite the internal manifest saying `1.0.0`. The helper pins that
commit by default for `nf-core/pacsomatic`; it does not invent a release tag.
This is a source-reviewed development workflow, not a clinically validated assay.
See [references/pacsomatic_guide.md](#resource-ab887c6240a5a868) for sources
and scientific checks.

## Workflow

1. Obtain distinct tumor and normal BAM paths, patient ID, distinct sample IDs,
   output directory, and exactly one reference mode: `--fasta` or `--genome`.
   IDs and BAM/PBI/FASTA paths must have no whitespace. Local inputs must be
   nonempty regular files. Remote BAM/PBI/FASTA URIs are passed through without
   downloading or authenticating; use managed filesystem/cloud credentials,
   never embed secrets or signed URLs in generated files.
2. Confirm PacBio HiFi read groups and sample identity from acquisition metadata;
   confirm that MM/ML modification tags needed for methylation have been retained.
   Verify reference sequence/contig compatibility for every annotation resource.
3. Generate artifacts with `--dry-run`. This performs helper checks and writes
   files, but does **not** invoke the pipeline, validate BAM contents, check remote
   availability, resolve every pipeline parameter, or verify biological suitability.
   Missing runtime tools are warnings here. `--dry-run` cannot be combined with
   `--run`/`--submit`, cloning, or environment creation.
4. Review samplesheet, generated params YAML, script, pipeline revision, profiles,
   and branch-specific resources/skips. Existing artifacts require explicit
   `--overwrite`; input files can never be artifact targets. `config.yaml` is an
   operator reference, not an automatically loaded configuration file.
5. For execution, select the actual runtime with `--use-current-path` or an
   existing `--conda-env`. Load cluster modules **before** invoking the helper;
   `--module-load` only repeats those commands in the generated script. No Conda
   YAML is bundled; creating an environment needs `--conda-env-file` explicitly.
6. Use `--run` only for requested execution. For HPC, distinguish the outer
   launcher scheduler (`--executor`) from Nextflow's per-task `process.executor`,
   configured by a site profile or `--nextflow-config`. Driver CPU/memory requests
   do not constrain task resources. Read [references/config-and-output.md](#resource-ca33570f4624781a).
7. Report artifact paths, revision, checks/warnings, run type, submission ID if
   present, and a concrete next QC or failure-triage step. Scheduler acceptance
   is not pipeline completion. Keep the output directory and work/cache state
   stable for `--resume`; scripts run with the output directory as their cwd.

## Examples

Run these from the repository root. Paths and site settings are **illustrative**;
local tests use synthetic placeholders only, not human genomic data.

```bash
python scripts/run_pacsomatic.py \
  --tumor-bam /data/P001_T.bam --normal-bam /data/P001_N.bam \
  --patient-id P001 --tumor-sample-id P001_T --normal-sample-id P001_N \
  --outdir /results/P001 --fasta /refs/GRCh38.fa \
  --profile apptainer --use-current-path --dry-run
```

After reviewing artifacts, a Slurm launch can use the same inputs plus the
following options (replace `--dry-run` with `--run`):

```text
--executor slurm --queue compute --project my_account
--cpus 2 --memory-gb 8 --walltime 48:00
--nextflow-config /configs/slurm.config --overwrite --run
```

Those resources are for the driver, assuming the reviewed infrastructure config
sets `process.executor = 'slurm'` and suitable task queue/resources. The helper
normalizes `48:00` to Slurm `48:00:00` (48 hours). Do not add a `sanger` profile
unless actually using that institution's LSF infrastructure.

Custom pipeline parameters go in `--params-file`; infrastructure goes in
`--nextflow-config` (`-c`). The helper's explicit input/outdir/reference options
win over params-file values. `--extra-args` is tokenized and shell-quoted, but
cannot override these managed inputs/configuration options. Keep paths inside
external params/config files absolute because the launcher cwd is the outdir.

## Verification and references

```bash
# Packaging checks: run ./collection.sh check from the collection root; original scientific test harness is not bundled.
# Packaging checks: run ./collection.sh check from the collection root; original scientific test harness is not bundled.
```

The standard-library suite checks local artifact behavior, path protections,
CLI modes, runtime failures and mocked scheduler submissions. Native Nextflow
checks use a tiny local workflow; they do not establish that pacsomatic's full
containerized scientific pipeline succeeds on a given dataset or cluster.

- [Operator playbook](#resource-2804902866f01bef)
- [Configuration, scheduler and output contracts](#resource-ca33570f4624781a)
- [Upstream sources and scientific checks](#resource-ab887c6240a5a868)

## Runtime notes

### Environment and dependencies

Requires Python 3.10+ for the standard-library helper. Execution requires Bash, Nextflow >=24.04.2, a compatible Java runtime (current Nextflow supports Java 17-26), the selected container runtime and optionally a scheduler. Network access is needed for uncached pipeline code, plugins, references and containers.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-pipeline": "https://github.com/nf-core/pacsomatic",
  "package-revision": "24c84cb371b0339c1d65a4de9451671945e19772"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`config.yaml`](#resource-d8d0422389f03d78)
- [`references/agent-playbook.md`](#resource-2804902866f01bef)
- [`references/config-and-output.md`](#resource-ca33570f4624781a)
- [`references/pacsomatic_guide.md`](#resource-ab887c6240a5a868)
- [`scripts/run_pacsomatic.py`](#resource-d8dd4fa79d3a1fdc)

<a id="resource-d8d0422389f03d78"></a>

### `config.yaml`

<!-- embedded-resource: {"path":"config.yaml","encoding":"utf-8","bytes":1060,"sha256":"c8a88b938fee1f4ddae7c01ee49426fb1c168b71e22dddc2bb85b96bfe1bd3c5"} -->
````yaml
# Operator reference only. run_pacsomatic.py does not load this file.
# CLI defaults are authoritative; use --help for all supported options.
pipeline:
  name: nf-core/pacsomatic
  repo_url: https://github.com/nf-core/pacsomatic.git
  default_version: "24c84cb371b0339c1d65a4de9451671945e19772"
  status: development-commit-no-release-tag
runtime:
  conda_env: pacsomatic-nextflow
  use_current_path: false
  create_conda_env: false
  conda_env_file: ""  # Must be supplied explicitly to create an environment.
execution:
  profile: singularity
  executor: local  # Outer launcher only; pbs means PBS Pro/OpenPBS.
  cpus: 16
  memory_gb: 64
  walltime: "48:00"  # Helper always interprets this as hours:minutes.
  queue: ""
  project: ""
  job_name: pacsomatic
outputs:
  samplesheet_name: samplesheet.csv
  generated_params_name: pacsomatic.params.generated.yaml
  default_workdir_name: work
validation:
  require_exactly_one_reference_mode: true
  require_distinct_nonempty_bam_files: true
  min_nextflow: "24.04.2"
  min_java_major: 17
  max_java_major: 26

````

<a id="resource-2804902866f01bef"></a>

### `references/agent-playbook.md`

<!-- embedded-resource: {"path":"references/agent-playbook.md","encoding":"utf-8","bytes":2045,"sha256":"e57f8d5b5fb87102ca06889edbf39da6375794aac540d3b2d8c35f8b1d7e8b4e"} -->
````markdown
# Operator playbook

1. Establish one true matched PacBio HiFi tumor/normal pair from acquisition
   metadata. Require patient and sample IDs; do not invent clinical identifiers.
2. Select a reference with exact assembly, contig naming and resource provenance.
   FASTA alone does not supply VEP, SV annotation, clonality or signature resources.
3. Prepare artifacts with the helper's `--dry-run` and `--use-current-path`.
   Report each warning and separate file/name checks from unperformed BAM,
   schema, network, container and scheduler checks.
4. Review `samplesheet.csv`: tumor status 1, normal status 0, same patient,
   distinct samples/files. Confirm that optional `.pbi` indexes correspond to
   their BAM. Confirm that MM/ML modification tags survived input processing
   before expecting methylation results.
5. Review commit pin, params, profiles and generated shell script. Read local
   infrastructure configuration before launch. `--executor slurm` by itself
   does not set the task executor to Slurm. Default `config.yaml` is descriptive
   and is not loaded by Python.
6. Execute only when requested. A new run uses `--run`; reusing generated
   artifacts needs `--overwrite`. If using a local checkout, record git HEAD and
   any uncommitted diff separately and omit `--pipeline-version`.
7. Return the exact artifact/script paths, run type and checked scope, requested
   pipeline revision, submission job ID if parsed, and one next QC/triage action.
   Do not label a queued job complete or helper dry-run as pipeline validation.
8. On failure, preserve the driver log, `.nextflow.log`, work task logs, params
   and samplesheet. Do not delete work/cache before deciding whether to resume.
   Keep secrets and identifiable sequencing metadata out of shared logs/reports.

All example commands in [the main skill](../SKILL.md) use repository-root paths.
When the skill is installed elsewhere, resolve `scripts/run_pacsomatic.py`
relative to its skill directory; `.github/skills/pacsomatic` is not this
repository's layout.

````

<a id="resource-ca33570f4624781a"></a>

### `references/config-and-output.md`

<!-- embedded-resource: {"path":"references/config-and-output.md","encoding":"utf-8","bytes":5984,"sha256":"6a8e29b8b1337834d438ee9db1c21da06274c3f5205ba57d02d4e7e1775c8b5e"} -->
````markdown
# Configuration and outputs

## Samplesheet and input scope

The helper writes exactly two records with columns `patient,sample,status,bam,pbi`:
normal `status=0`, tumor `status=1`; both share patient ID and have different sample
IDs and BAM files. Paths are absolute or remote URIs. PBI is optional and blank
when absent. PacBio PBI is not a coordinate BAI/CSI index. The pipeline aligns
reads with pbmm2 and then generates coordinate indexes; a missing input BAI is
not a defect for unaligned HiFi BAMs.

The reviewed upstream schema also permits `.cram` and `.bai/.crai` in its broadly
named `bam`/`pbi` fields. The usage docs describe unaligned PacBio BAM/PBI, and
this helper deliberately validates that narrower path. It does not promise
CRAM compatibility through the complete workflow. Upstream can handle multiple
samples, but this helper generates one tumor and one normal only; additional
samples require deliberate pairing review (upstream pairs by patient).

## Artifact and parameter controls

| Option | Contract |
| --- | --- |
| `--pipeline-version` | Remote Nextflow `-r`; default reviewed commit for nf-core/pacsomatic |
| `--repo-path` | Existing local pipeline containing main.nf; checkout/version control remains external; omit `--pipeline-version` |
| `--checkout-dir` | Explicit opt-in clone; a new clone checks out the requested revision; an existing clone must already match |
| `--params-file` | Existing local YAML/JSON for pipeline parameters; explicit helper input/outdir/reference wins |
| `--nextflow-config` | Existing local Nextflow config for task executor/resources; forwarded as `-c` |
| `--use-generated-params-file` | Use the generated YAML when no custom params file was supplied |
| `--resume` | Reuse compatible cached tasks; requires retained `.nextflow` state and work files |
| `--with-report`, `--with-dag` | Optional Nextflow report/DAG paths; choose supported formats (e.g. HTML) |
| `--overwrite` | Replace reviewed helper artifacts; never allows input/artifact aliasing |

Writes `<outdir>/samplesheet.csv`, `pacsomatic.params.generated.yaml` and
`run_pacsomatic.<executor>.sh` (`none` uses `local`). Default work path is
`<outdir>/work`. Generated YAML quotes string values. A custom params file is
referenced, not copied or merged into the generated minimal YAML; retain it and
its provenance too. Generated paths alone are not a complete run manifest.

## Scheduler semantics

`--executor` controls only how the **driver script** is launched:

| Value | Submit command | Driver resource conventions |
| --- | --- | --- |
| `local`, `none` | `bash SCRIPT` | No allocation or resource enforcement |
| `slurm` | `sbatch SCRIPT` | `--cpus-per-task`, total `--mem` MiB, `HH:MM:SS`; `%j` job ID in log names |
| `lsf` | `bsub < SCRIPT` | `-n`, explicit `-M ...MB`, `-W HH:MM`; `%J` log names |
| `pbs` | `qsub SCRIPT` | **PBS Pro/OpenPBS** `select=1:ncpus=...:mem=...mb`; not portable Torque syntax |
| `sge` | `qsub SCRIPT` | `-pe smp` and per-slot `h_vmem` rounded upward in MiB |

The helper's `--walltime` always means hours:minutes[:seconds]; minute/second
fields must be below 60 and total time positive. LSF requires zero seconds.
Resources must be positive and finite. PBS/SGE default logs are fixed
`launcher.out`/`launcher.err`; choose unique names for simultaneous submissions.
Log paths and scheduler directive fields use a conservative character set; no
whitespace, shell expansions or embedded newlines are accepted.

These are portable starting templates, not verified cluster allocations.
Confirm site-specific LSF per-process/per-job `-M` interpretation and memory
reservation policy, PBS resource names, and SGE `smp`/`h_vmem` configuration.
A driver job must be allowed to submit tasks and remain alive until they finish.
Set task resources and executor in a reviewed site profile/config, independently
of the outer scheduler. If tasks run locally inside a driver allocation, enforce
Nextflow executor capacity and per-process resource limits yourself.

No HPC scheduler was contacted during skill testing. Tests mock submission argv,
stdin, exit handling and job ID parsing (LSF/Slurm/PBS/SGE). Success from `sbatch`,
`bsub` or `qsub` means acceptance, not successful scientific results.

## Runtime checks

`--use-current-path` uses installed tools. Otherwise the helper resolves the named
Conda environment and prepends its `bin` for both checks and the generated script.
`--create-conda-env` requires an explicitly supplied environment YAML and is
unavailable in dry-run mode. `--module-load` accepts plain `module ...` commands
only; preflight cannot evaluate cluster module initialization automatically.

Preflight runs Nextflow `-version`, checks minimum 24.04.2, checks Java using
`JAVA_CMD`/`JAVA_HOME`/PATH, and checks the selected runtime executable. A profile
`singularity` requires `singularity`; `apptainer` requires `apptainer`. This does
not test daemon permissions, containers, plugins, remote credentials, task
execution or GPU compatibility. `--check-host-bio-tools` is an optional partial
PATH inventory, not a complete dependency resolver; there is no upstream
container profile named `local`.

## Results and triage

Upstream groups results under `alignment`, `germline_snv`, `somatic_snv`,
`somatic_sv`, `somatic_cnv`, `methylation`, `tumor_clonality`, `signature_analysis`,
`multiqc` and `pipeline_info`. Presence depends on enabled/successful branches.
Do not interpret a missing branch as a negative biological finding.

The pinned config uses timestamped execution report/timeline/trace filenames
and a timestamped HTML DAG under `pipeline_info`; the generic website output
page still shows some older DOT/SVG names. Inspect actual outputs, including
`params.json`, `samplesheet.valid.csv`, software versions, run exit status and
QC reports. Start failures at `<outdir>/.nextflow.log`, driver logs, then the
failing work task's `.command.sh`, `.command.err`, `.command.out` and `.exitcode`.

````

<a id="resource-ab887c6240a5a868"></a>

### `references/pacsomatic_guide.md`

<!-- embedded-resource: {"path":"references/pacsomatic_guide.md","encoding":"utf-8","bytes":5340,"sha256":"1e274439b7ee61ad15a81e72bd60549fd1c416bd6cca9d7442b3a79907b9bca5"} -->
````markdown
# Upstream review and scientific interpretation

Reviewed 2026-10-01 against nf-core/pacsomatic development commit
`24c84cb371b0339c1d65a4de9451671945e19772`. No GitHub releases or tags existed
at review time; internal manifest `1.0.0` is not a published release. The manifest
requires Nextflow >=24.04.2 and pins nf-schema 2.3.0. Current Nextflow 26.04.6
was used only for a tiny local launcher smoke test, not the complete pipeline.

## Scientific boundaries

- Inputs are PacBio **HiFi** tumor/normal sequencing BAMs, usually unaligned.
  Upstream realigns with pbmm2, then sorts/indexes. Coordinate-sorted input and
  existing BAI/CSI are not requirements of this helper's raw-BAM workflow.
- Match patient/sample identity and provenance independently. Two different
  paths and labels do not establish a biological match or absence of cross-sample
  contamination. Record chemistry/instrument/read-quality and relevant read groups.
- PacBio PBI indexes store PacBio-specific per-read information; BAI/CSI index
  coordinate alignments. Check that an optional PBI is from the same BAM.
- Methylation needs suitable modification tags and the phasing branches; absence
  of MM/ML evidence must not become an inferred unmethylated result.
- FASTA, caller model, VEP species/assembly/cache, repeats, SV controls,
  gene annotations, heterozygous-site panel and GC profiles must agree with the
  intended assembly/contigs. `GRCh38` is an iGenomes key, not an exhaustive
  specification of all analysis resources. `hg38` and `GRCh38` are not blindly
  interchangeable resource names.
- Tumor purity, coverage, normal contamination, ploidy and calling thresholds
  affect sensitivity and false positives. Successful completion does not
  establish clinical validity, somatic truth or an interpretable HRD estimate.
- The paired workflow combines tumor/normal records by patient. The helper
  intentionally generates only one pair; multiple normals/tumors need an explicit
  pairing design, not duplicated rows that silently create extra combinations.

## Branch-specific configuration

Use the pinned parameter schema and source to choose resources/skips. In the
reviewed code, VEP needs `vep_assembly` and `vep_species`; clonality checks name
`heterozygous_sites`, `gc_profile`, and `ensembl_data_dir`; WES CNVkit needs
`cnv_target_bed`. Missing resources may warn, skip or fail downstream. Methylation
needs phasing, and signature/HRD branches depend on relevant SNV/SV results.
Do not present the minimal generated params YAML as sufficient for every branch.

Retain pipeline revision, Nextflow/Java versions, configs, actual container/tool
versions, BAM/reference/resource checksums, samplesheet and parameters. Upstream
loads nf-core/configs from a mutable branch by default; pin `custom_config_version`
in your params file for stronger reproducibility and review external assets.
The helper doesn't fetch or validate those resources or institutional credentials.

## Official sources checked

- [Pipeline usage](https://nf-co.re/pacsomatic/latest/docs/usage/)
- [Current parameters](https://nf-co.re/pacsomatic/latest/parameters/)
- [Output guide](https://nf-co.re/pacsomatic/latest/docs/output/)
- [Release listing](https://github.com/nf-core/pacsomatic/releases)
- [Pinned manifest and runtime profiles](https://github.com/nf-core/pacsomatic/blob/24c84cb371b0339c1d65a4de9451671945e19772/nextflow.config)
- [Pinned samplesheet schema](https://github.com/nf-core/pacsomatic/blob/24c84cb371b0339c1d65a4de9451671945e19772/assets/schema_input.json)
- [Pinned parameter schema](https://github.com/nf-core/pacsomatic/blob/24c84cb371b0339c1d65a4de9451671945e19772/nextflow_schema.json)
- [Pinned workflow and pairing](https://github.com/nf-core/pacsomatic/blob/24c84cb371b0339c1d65a4de9451671945e19772/workflows/pacsomatic.nf)
- [Pinned parameter/sample checks](https://github.com/nf-core/pacsomatic/blob/24c84cb371b0339c1d65a4de9451671945e19772/subworkflows/local/utils_pacsomatic_pipeline/main.nf)
- [Nextflow installation and Java compatibility](https://docs.seqera.io/nextflow/install)
- [Nextflow executor selection](https://docs.seqera.io/nextflow/executor)
- [Nextflow command line](https://docs.seqera.io/nextflow/cli)
- [Slurm sbatch](https://slurm.schedmd.com/sbatch.html)
- [Nextflow LSF memory conventions](https://docs.seqera.io/nextflow/executor/lsf)
- [Nextflow PBS Pro](https://docs.seqera.io/nextflow/executor/pbspro)
- [Nextflow SGE](https://docs.seqera.io/nextflow/executor/sge)
- [Sanger-specific profile](https://nf-co.re/configs/sanger/)
- [PacBio BAM metadata and modification tags](https://pacbiofileformats.readthedocs.io/en/13.0/BAM.html)
- [PacBio PBI specification](https://pacbiofileformats.readthedocs.io/en/13.0/PacBioBamIndex.html)
- [IBM LSF runtime limit](https://www.ibm.com/docs/en/spectrum-lsf/10.1.0?topic=o-w-1)
- [IBM LSF memory-unit examples](https://www.ibm.com/docs/en/spectrum-lsf/10.1.0?topic=o-r)

There is no PACS/DICOM API or hosted service client in this skill. Its network
interfaces are upstream Git/Nextflow fetches and remote input URIs; the helper
implements no HTTP request body, authentication, response or pagination contract.
Local artifacts/mocked submissions are tested separately from those external
services. No human genomic data, production scheduler or full pipeline was used.

````

<a id="resource-d8dd4fa79d3a1fdc"></a>

### `scripts/run_pacsomatic.py`

<!-- embedded-resource: {"path":"scripts/run_pacsomatic.py","encoding":"utf-8","bytes":36728,"sha256":"853ad31703bf8a71183ae461909c874441a73ef0a165105d29e82bbfee60ee6f"} -->
````python
"""Prepare, validate, and optionally launch nf-core/pacsomatic across platforms."""

import argparse
import csv
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

SCHEDULER_CMDS = {
    "lsf": "bsub",
    "slurm": "sbatch",
    "pbs": "qsub",
    "sge": "qsub",
}

# Partial executable inventory only; container-internal entrypoints are not host dependencies.
PACSOMATIC_HOST_TOOLS = [
    "pbmm2",
    "samtools",
    "mosdepth",
    "hiphase",
    "cnvkit.py",
    "vep",
    "multiqc",
]

MIN_JAVA_MAJOR = 17
MAX_JAVA_MAJOR = 26
MIN_NEXTFLOW_VERSION = (24, 4, 2)
REVIEWED_REVISION = "24c84cb371b0339c1d65a4de9451671945e19772"


def fail(message):
    print(f"[ERROR] {message}", file=sys.stderr)
    raise SystemExit(1)


def info(message):
    print(f"[INFO] {message}")


def warn(message):
    print(f"[WARN] {message}")


def is_remote_path(path):
    parsed = urlparse(path)
    return parsed.scheme in {"http", "https", "s3", "gs", "ftp"}


def normalize_walltime_hhmmss(value, label):
    if re.fullmatch(r"\d{1,3}:[0-5]\d(?::[0-5]\d)?", value):
        parts = [int(part) for part in value.split(":")]
        if len(parts) == 2:
            parts.append(0)
        if any(parts):
            return f"{parts[0]:02}:{parts[1]:02}:{parts[2]:02}"
    fail(f"Invalid {label} format: {value!r}. Use HH:MM or HH:MM:SS")


def has_any_command(names):
    return next((name for name in names if shutil.which(name) is not None), "")


def detect_java_major_version():
    java = os.environ.get("JAVA_CMD") or (str(Path(os.environ["JAVA_HOME"]) / "bin/java") if os.environ.get("JAVA_HOME") else "java")
    if shutil.which(java) is None:
        return None
    completed = subprocess.run([java, "-version"], capture_output=True, text=True, timeout=30)
    if completed.returncode:
        return None
    raw = f"{completed.stdout}\n{completed.stderr}"
    match = re.search(r'version\s+"([0-9]+)(?:\.[0-9._]+)?"', raw)
    if match:
        return int(match.group(1))
    return None


def ensure_no_spaces(label, value):
    if not value or any(ch.isspace() or ord(ch) < 32 for ch in value):
        fail(f"{label} must be nonempty and contain no whitespace/control characters.")


def validate_repo(repo_path):
    repo_path = repo_path.expanduser().resolve()
    if not repo_path.exists() or not repo_path.is_dir():
        fail(f"Repository path does not exist or is not a directory: {repo_path}")
    entry = repo_path / "main.nf"
    if not entry.exists():
        fail(f"Could not find main.nf in repository path: {repo_path}")
    return repo_path


def ensure_pipeline_repo(args):
    if not args.repo_path and not args.checkout_dir:
        return

    if args.repo_path:
        repo = validate_repo(Path(args.repo_path))
        if args.pipeline_version:
            fail("For --repo-path, check out the desired revision yourself and omit --pipeline-version; Nextflow -r is for remote projects.")
        args.pipeline = str(repo)
        info(f"Using local pipeline repository: {repo}")
        return

    if shutil.which("git") is None:
        fail("git is required to clone pipeline repository")

    checkout_dir = Path(args.checkout_dir).expanduser().resolve()
    checkout_dir.mkdir(parents=True, exist_ok=True)
    target = checkout_dir / args.repo_name
    if not target.exists():
        cmd = ["git", "clone", args.repo_url, str(target)]
        info("Cloning repository: " + " ".join(cmd))
        completed = subprocess.run(cmd)
        if completed.returncode != 0:
            fail(f"git clone failed with code {completed.returncode}")
        if args.pipeline_version:
            completed = subprocess.run(["git", "-C", str(target), "checkout", "--detach", args.pipeline_version])
            if completed.returncode:
                fail("Could not check out requested pipeline revision in the new clone.")
    elif args.pipeline_version:
        result = subprocess.run(["git", "-C", str(target), "rev-parse", "HEAD", args.pipeline_version], capture_output=True, text=True)
        revisions = result.stdout.splitlines()
        if result.returncode or len(revisions) != 2 or revisions[0] != revisions[1]:
            fail("Existing checkout differs from --pipeline-version; select its revision explicitly outside this helper.")

    repo = validate_repo(target)
    args.pipeline = str(repo)
    args.pipeline_version = ""
    info(f"Using cloned pipeline repository: {repo}")


def parse_env_list_output(raw_output, env_name):
    for line in raw_output.splitlines():
        line = line.strip()
        if not line or line.startswith("Name") or line.startswith("#"):
            continue
        tokens = line.split()
        path_token = next((token for token in reversed(tokens) if token.startswith("/")), None)
        if path_token is None:
            continue
        prefix = Path(path_token)
        if prefix.name == env_name:
            return prefix
        if tokens and tokens[0] == env_name:
            return prefix
    return None


def find_conda_env_prefix(env_name):
    commands = []
    if shutil.which("mamba"):
        commands.append(["mamba", "env", "list"])
    if shutil.which("conda"):
        commands.append(["conda", "env", "list"])

    for cmd in commands:
        completed = subprocess.run(cmd, capture_output=True, text=True)
        combined = f"{completed.stdout}\n{completed.stderr}"
        prefix = parse_env_list_output(combined, env_name)
        if prefix is not None and prefix.exists():
            return prefix

    return None


def create_conda_env(env_name, env_file):
    env_file = Path(env_file).expanduser().resolve()
    if not env_file.exists():
        fail(f"Conda environment file does not exist: {env_file}")

    if shutil.which("mamba"):
        cmd = ["mamba", "env", "create", "-n", env_name, "-f", str(env_file)]
    elif shutil.which("conda"):
        cmd = ["conda", "env", "create", "-n", env_name, "-f", str(env_file)]
    else:
        fail("Neither mamba nor conda is available to create environment")

    info("Creating conda environment: " + " ".join(cmd))
    completed = subprocess.run(cmd)
    if completed.returncode != 0:
        fail(f"Environment creation failed with code {completed.returncode}")


def resolve_runtime(args):
    if args.use_current_path:
        return None

    prefix = find_conda_env_prefix(args.conda_env)
    if prefix is None and args.create_conda_env:
        if not args.conda_env_file:
            fail("--create-conda-env requires --conda-env-file; no environment YAML is bundled.")
        env_file = args.conda_env_file
        create_conda_env(args.conda_env, env_file)
        prefix = find_conda_env_prefix(args.conda_env)

    if prefix is None:
        if args.run:
            fail(
                f"Conda environment '{args.conda_env}' was not found. "
                "Re-run with --create-conda-env or use --use-current-path."
            )
        warn(
            f"Conda environment '{args.conda_env}' was not found. "
            "Dry-run/generate-only continues; run mode requires a resolvable runtime."
        )
        return None

    nextflow_bin = prefix / "bin" / "nextflow"
    if nextflow_bin.exists():
        args.nextflow_bin = str(nextflow_bin)
        info(f"Using Nextflow from conda environment: {nextflow_bin}")
    else:
        warn(
            f"Conda environment found at {prefix}, but nextflow was not found in {prefix / 'bin'}. "
            "Falling back to --nextflow-bin PATH lookup."
        )

    return prefix


def build_generated_params_content(args, samplesheet_path):
    lines = [
        f"input: {json.dumps(samplesheet_path)}",
        f"outdir: {json.dumps(args.outdir)}",
    ]
    if args.fasta:
        lines.append(f"fasta: {json.dumps(args.fasta)}")
    elif args.genome:
        lines.append(f"genome: {json.dumps(args.genome)}")
    return "\n".join(lines) + "\n"


def write_generated_params_file(args, samplesheet_path):
    config_path = os.path.join(args.outdir, args.config_name)
    os.makedirs(os.path.dirname(config_path) or ".", exist_ok=True)
    with open(config_path, "w", encoding="utf-8") as handle:
        handle.write(build_generated_params_content(args, samplesheet_path))
    return config_path


def build_samplesheet(args, samplesheet_path):
    rows = [
        {
            "patient": args.patient_id,
            "sample": args.tumor_sample_id,
            "status": "1",
            "bam": args.tumor_bam,
            "pbi": args.tumor_pbi or "",
        },
        {
            "patient": args.patient_id,
            "sample": args.normal_sample_id,
            "status": "0",
            "bam": args.normal_bam,
            "pbi": args.normal_pbi or "",
        },
    ]

    with open(samplesheet_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["patient", "sample", "status", "bam", "pbi"])
        writer.writeheader()
        writer.writerows(rows)


def resolve_reference_args(args):
    if args.fasta:
        return ["--fasta", args.fasta]
    if args.genome:
        return ["--genome", args.genome]
    raise ValueError("Either --fasta or --genome must be provided.")


def build_nextflow_command(args, samplesheet_path):
    cmd = [
        args.nextflow_bin,
        "run",
        args.pipeline,
        "-profile",
        args.profile,
        "--input",
        samplesheet_path,
        "--outdir",
        args.outdir,
    ]
    cmd.extend(resolve_reference_args(args))

    if args.pipeline_version:
        cmd.extend(["-r", args.pipeline_version])
    if args.nextflow_config:
        cmd.extend(["-c", args.nextflow_config])

    params_file = args.params_file
    if not params_file and args.use_generated_params_file and args.generated_params_file:
        params_file = args.generated_params_file
    if params_file:
        cmd.extend(["-params-file", params_file])

    if args.resume:
        cmd.append("-resume")

    if args.with_report:
        cmd.extend(["-with-report", args.with_report])

    if args.with_dag:
        cmd.extend(["-with-dag", args.with_dag])

    if args.extra_args:
        cmd.extend(shlex.split(args.extra_args))

    return cmd


def scheduler_header_lines(args):
    mem_mb = math.ceil(args.memory_gb * 1024)
    suffix = "%J" if args.executor == "lsf" else "%j" if args.executor == "slurm" else ""
    stdout_path = os.path.join(args.logdir or args.outdir, args.stdout_file or f"launcher{suffix}.out")
    stderr_path = os.path.join(args.logdir or args.outdir, args.stderr_file or f"launcher{suffix}.err")
    walltime_hhmmss = normalize_walltime_hhmmss(args.walltime, "walltime")

    if args.executor == "lsf":
        lines = [
            f"#BSUB -J {args.job_name}",
            f"#BSUB -n {args.cpus}",
            f"#BSUB -M {mem_mb}MB",
            f"#BSUB -W {int(walltime_hhmmss.split(':')[0])}:{int(walltime_hhmmss.split(':')[1]):02}",
            f"#BSUB -o {stdout_path}",
            f"#BSUB -e {stderr_path}",
        ]
        if args.queue:
            lines.insert(1, f"#BSUB -q {args.queue}")
        if args.project:
            lines.insert(1, f"#BSUB -P {args.project}")
        return lines

    if args.executor == "slurm":
        lines = [
            f"#SBATCH --job-name={args.job_name}",
            f"#SBATCH --cpus-per-task={args.cpus}",
            f"#SBATCH --mem={mem_mb}",
            f"#SBATCH --time={walltime_hhmmss}",
            f"#SBATCH --output={stdout_path}",
            f"#SBATCH --error={stderr_path}",
        ]
        if args.queue:
            lines.insert(1, f"#SBATCH --partition={args.queue}")
        if args.project:
            lines.insert(1, f"#SBATCH --account={args.project}")
        return lines

    if args.executor == "pbs":
        lines = [
            f"#PBS -N {args.job_name}",
            f"#PBS -l select=1:ncpus={args.cpus}:mem={mem_mb}mb",
            f"#PBS -l walltime={walltime_hhmmss}",
            f"#PBS -o {stdout_path}",
            f"#PBS -e {stderr_path}",
        ]
        if args.queue:
            lines.insert(1, f"#PBS -q {args.queue}")
        if args.project:
            lines.insert(1, f"#PBS -A {args.project}")
        return lines

    if args.executor == "sge":
        lines = [
            f"#$ -N {args.job_name}",
            f"#$ -pe smp {args.cpus}",
            f"#$ -l h_vmem={math.ceil(mem_mb / args.cpus)}M",
            f"#$ -l h_rt={walltime_hhmmss}",
            f"#$ -o {stdout_path}",
            f"#$ -e {stderr_path}",
        ]
        if args.queue:
            lines.insert(1, f"#$ -q {args.queue}")
        if args.project:
            lines.insert(1, f"#$ -P {args.project}")
        return lines

    return []


def default_script_path(args):
    suffix = args.executor if args.executor in SCHEDULER_CMDS else "local"
    return os.path.join(args.outdir, f"run_pacsomatic.{suffix}.sh")


def write_launch_script(args, script_path, nextflow_cmd):
    quoted_cmd = " ".join(shlex.quote(token) for token in nextflow_cmd)
    mkdir_targets = [args.outdir, args.workdir]
    if args.logdir:
        mkdir_targets.append(args.logdir)

    lines = ["#!/usr/bin/env bash"]
    lines.extend(scheduler_header_lines(args))
    lines.extend([
        "",
        "set -euo pipefail",
        f"mkdir -p {' '.join(shlex.quote(path) for path in mkdir_targets)}",
        f"cd {shlex.quote(args.outdir)}",
        f"export NXF_WORK={shlex.quote(args.workdir)}",
    ])

    if args.nxf_opts:
        lines.append(f"export NXF_OPTS={shlex.quote(args.nxf_opts)}")

    if args.singularity_cache:
        lines.append(f"export NXF_SINGULARITY_CACHEDIR={shlex.quote(args.singularity_cache)}")

    if args.runtime_prefix:
        lines.append(f"export PATH={shlex.quote(str(Path(args.runtime_prefix) / 'bin'))}:$PATH")
        lines.append(f"export CONDA_PREFIX={shlex.quote(str(args.runtime_prefix))}")

    lines.append("")
    if args.module_load:
        lines.append(args.module_load)
    lines.append(quoted_cmd)

    with open(script_path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")

    os.chmod(script_path, 0o755)


def verify_bam_and_index(label, bam_path, pbi_path):
    ensure_no_spaces(f"{label} BAM", bam_path)
    if not bam_path.endswith(".bam"):
        fail(f"{label} input must end in .bam; this helper targets unaligned PacBio HiFi BAM, not CRAM.")
    if pbi_path:
        ensure_no_spaces(f"{label} PBI", pbi_path)
        if not pbi_path.endswith(".pbi"):
            fail(f"{label} PacBio index must end in .pbi; BAI/CSI are different index formats.")
        if not is_remote_path(pbi_path):
            require_file(f"{label} PBI", pbi_path)
    if is_remote_path(bam_path):
        info(f"{label} BAM is remote; accessibility and content were not verified.")
        return
    require_file(f"{label} BAM", bam_path)


def require_file(label, path):
    if not Path(path).is_file() or Path(path).stat().st_size == 0:
        fail(f"{label} must be a nonempty regular file: {path}")


#: Characters that would let --module-load smuggle something other than a module
#: command into the generated launch script. Everything else written into that
#: script goes through shlex.quote(); this argument is emitted as a bare shell
#: line, so it is constrained here instead.
_SHELL_METACHARACTERS = set("$`|><&(){}[]*?!~\n\r\\\"'")


def normalize_module_load(raw):
    """Validate --module-load and return it as a safe shell line.

    Accepts one or more `module ...` commands separated by `&&` or `;` -- the
    documented shape, e.g. "module purge && module load nextflow/26.04.6".
    Rejects anything else so a caller-supplied string cannot become arbitrary
    shell in the launch script the operator later executes.
    """
    if not raw or not raw.strip():
        return ""

    segments = [seg.strip() for seg in re.split(r"&&|;", raw) if seg.strip()]
    if not segments:
        fail("--module-load contained no command.")

    normalized = []
    for segment in segments:
        if any(ch in _SHELL_METACHARACTERS for ch in segment):
            fail(
                f"--module-load segment {segment!r} contains shell metacharacters. "
                "Only plain 'module ...' commands are accepted."
            )
        try:
            tokens = shlex.split(segment)
        except ValueError as exc:
            fail(f"--module-load segment {segment!r} could not be parsed: {exc}")
        if not tokens or tokens[0] != "module":
            fail(
                f"--module-load segment {segment!r} does not start with 'module'. "
                "Pass module commands only, e.g. 'module load nextflow/26.04.6'."
            )
        normalized.append(" ".join(shlex.quote(token) for token in tokens))

    return " && ".join(normalized)


def validate_inputs(args):
    if args.dry_run and (args.run or args.submit):
        fail("--dry-run cannot be combined with --run or --submit.")
    if args.dry_run and (args.create_conda_env or args.checkout_dir):
        fail("--dry-run does not clone repositories or create environments; prepare these separately.")
    args.module_load = normalize_module_load(args.module_load)
    ensure_no_spaces("patient-id", args.patient_id)
    ensure_no_spaces("tumor-sample-id", args.tumor_sample_id)
    ensure_no_spaces("normal-sample-id", args.normal_sample_id)
    if args.tumor_sample_id == args.normal_sample_id:
        fail("tumor-sample-id and normal-sample-id must be different.")

    if not args.fasta and not args.genome:
        fail("Either --fasta or --genome must be provided.")

    if args.fasta and args.genome:
        fail("Choose exactly one of --fasta or --genome.")
    if args.cpus < 1 or not math.isfinite(args.memory_gb * 1024) or args.memory_gb <= 0:
        fail("--cpus must be positive and --memory-gb must be finite and positive.")
    walltime = normalize_walltime_hhmmss(args.walltime, "walltime")
    if args.executor == "lsf" and not walltime.endswith(":00"):
        fail("LSF walltime has minute precision; provide HH:MM or HH:MM:00.")
    if args.executor in SCHEDULER_CMDS:
        for label in ("job_name", "project", "queue", "outdir", "logdir", "stdout_file", "stderr_file"):
            value = getattr(args, label)
            if value and not re.fullmatch(r"[A-Za-z0-9_./%+,:@=-]+", value):
                fail(f"--{label.replace('_', '-')} has characters unsupported in scheduler directives.")
    try:
        extra = shlex.split(args.extra_args)
    except ValueError as exc:
        fail(f"Invalid --extra-args quoting: {exc}")
    managed = {"--input", "--outdir", "--genome", "--fasta", "-r", "-profile", "-params-file", "-c", "-work-dir", "-w"}
    if any(token.split("=", 1)[0] in managed for token in extra):
        fail("--extra-args cannot override managed input, reference, revision, config, profile or work paths.")

    verify_bam_and_index("tumor", args.tumor_bam, args.tumor_pbi)
    verify_bam_and_index("normal", args.normal_bam, args.normal_pbi)
    if args.tumor_bam == args.normal_bam or (
        not is_remote_path(args.tumor_bam) and not is_remote_path(args.normal_bam)
        and os.path.samefile(args.tumor_bam, args.normal_bam)
    ):
        fail("Tumor and normal BAMs must be different files.")

    if args.fasta:
        if not re.fullmatch(r"\S+\.fn?a(sta)?(\.gz)?", args.fasta):
            fail("FASTA path must match upstream .fa/.fna/.fasta, optionally .gz, without whitespace.")
        if not is_remote_path(args.fasta):
            require_file("Reference FASTA", args.fasta)
    for label in ("params_file", "nextflow_config"):
        if getattr(args, label):
            require_file(label, getattr(args, label))
    if args.genome:
        ensure_no_spaces("genome", args.genome)


def ensure_runtime_tools(args):
    nextflow_missing = shutil.which(args.nextflow_bin) is None
    if args.run and nextflow_missing:
        fail(f"Could not find Nextflow executable: {args.nextflow_bin}")
    if not args.run and nextflow_missing:
        warn(
            f"Nextflow executable not found ({args.nextflow_bin}). "
            "Dry-run and generate-only modes can continue without Nextflow."
        )
    if not nextflow_missing:
        result = subprocess.run([args.nextflow_bin, "-version"], capture_output=True, text=True, timeout=60)
        match = re.search(r"version\s+(\d+)\.(\d+)\.(\d+)", result.stdout + result.stderr)
        if result.returncode or not match:
            if args.run:
                fail("Nextflow -version failed or could not be parsed in the selected runtime.")
            warn("Nextflow version was not verified.")
        elif tuple(map(int, match.groups())) < MIN_NEXTFLOW_VERSION:
            if args.run:
                fail("Reviewed pacsomatic revision requires Nextflow >=24.04.2.")
            warn("Nextflow is older than the reviewed pipeline's minimum 24.04.2.")
        else:
            info(f"Nextflow version: {'.'.join(match.groups())}")

    if args.run and args.executor in SCHEDULER_CMDS:
        submit_cmd = SCHEDULER_CMDS[args.executor]
        if shutil.which(submit_cmd) is None:
            fail(f"{submit_cmd} is required for --run with --executor {args.executor}")


def ensure_dependency_tools(args):
    profile_items = [item.strip().lower() for item in args.profile.split(",") if item.strip()]
    missing_run = []
    missing_warn = []
    missing_host = []

    java_major = detect_java_major_version()
    if java_major is None:
        if args.run:
            missing_run.append("java")
        else:
            missing_warn.append("java")
    elif not MIN_JAVA_MAJOR <= java_major <= MAX_JAVA_MAJOR:
        if args.run:
            missing_run.append(f"java {MIN_JAVA_MAJOR}-{MAX_JAVA_MAJOR}")
        else:
            missing_warn.append(f"java {MIN_JAVA_MAJOR}-{MAX_JAVA_MAJOR}")

    if "docker" in profile_items and not has_any_command(["docker"]):
        if args.run:
            missing_run.append("docker")
        else:
            missing_warn.append("docker")

    for profile, executable in (("singularity", "singularity"), ("apptainer", "apptainer"), ("podman", "podman"), ("shifter", "shifter"), ("charliecloud", "ch-run"), ("mamba", "mamba")):
        if profile in profile_items and not has_any_command([executable]):
            if args.run:
                missing_run.append(executable)
            else:
                missing_warn.append(executable)

    if "conda" in profile_items and not has_any_command(["conda", "mamba"]):
        if args.run:
            missing_run.append("conda|mamba")
        else:
            missing_warn.append("conda|mamba")

    # No upstream profile named local; task executor and runtime profile are separate.
    if args.check_host_bio_tools:
        for tool in PACSOMATIC_HOST_TOOLS:
            if shutil.which(tool) is None:
                missing_host.append(tool)

        if missing_host:
            msg = (
                "Missing host bioinformatics tools requested by --check-host-bio-tools: "
                + ", ".join(sorted(set(missing_host)))
            )
            if args.run and args.strict_host_bio_tools:
                fail(msg)
            warn(msg)

    if missing_warn:
        warn(
            "Potentially missing dependency tools for selected profile/runtime: "
            + ", ".join(sorted(set(missing_warn)))
            + ". Dry-run/generate-only continues."
        )

    if missing_run:
        fail(
            "Missing dependency tools for selected profile/runtime: "
            + ", ".join(sorted(set(missing_run)))
        )


def submit_command_for_executor(executor, script_path):
    """Return (argv, stdin_path) for submitting the launch script.

    lsf reads the script from stdin (`bsub < script`); every other executor
    takes it as an argument. Returning an argv list rather than a shell string
    keeps submission off a shell entirely, so a script path containing shell
    metacharacters cannot extend the command that runs.
    """
    if executor == "lsf":
        return ["bsub"], script_path
    if executor == "slurm":
        return ["sbatch", script_path], None
    if executor in {"pbs", "sge"}:
        return ["qsub", script_path], None
    return ["bash", script_path], None


def format_submit_command(argv, stdin_path):
    """Render a submission as a copy-pasteable shell line, for display only."""
    line = shlex.join(argv)
    if stdin_path:
        line += f" < {shlex.quote(stdin_path)}"
    return line


def extract_job_id(executor, output):
    patterns = {
        "lsf": r"<([0-9]+)>",
        "slurm": r"Submitted batch job\s+([0-9]+)",
        "pbs": r"^([0-9]+(?:\.[A-Za-z0-9_.-]+)?)$",
        "sge": r"job\s+([0-9]+)",
    }
    pattern = patterns.get(executor)
    if not pattern:
        return None

    for line in output.splitlines():
        match = re.search(pattern, line.strip())
        if match:
            return match.group(1)
    return None


def execute_launch(args, script_path):
    argv, stdin_path = submit_command_for_executor(args.executor, script_path)
    if args.executor not in SCHEDULER_CMDS:
        completed = subprocess.run(argv)
        if completed.returncode:
            fail(f"Execution failed with exit code {completed.returncode}")
        info("Local launcher exited successfully; review pipeline completion and QC outputs.")
        return
    if stdin_path:
        with open(stdin_path, "rb") as handle:
            completed = subprocess.run(argv, stdin=handle, text=True, capture_output=True)
    else:
        completed = subprocess.run(argv, text=True, capture_output=True)
    stdout = (completed.stdout or "").strip()
    stderr = (completed.stderr or "").strip()

    if completed.returncode != 0:
        if stdout:
            print(stdout)
        if stderr:
            print(stderr, file=sys.stderr)
        fail(f"Execution failed with exit code {completed.returncode}")

    print("--- Scheduler Accepted Submission (pipeline completion not verified) ---")
    if stdout:
        print(stdout)
    if stderr:
        print(stderr, file=sys.stderr)

    job_id = extract_job_id(args.executor, stdout)
    if job_id:
        info(f"Detected job id: {job_id}")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Prepare and optionally launch nf-core/pacsomatic from matched tumor/normal BAMs"
    )

    parser.add_argument("--tumor-bam", required=True, help="Tumor BAM path")
    parser.add_argument("--normal-bam", required=True, help="Normal BAM path")
    parser.add_argument("--tumor-pbi", default="", help="Tumor BAM index (.pbi) path, optional")
    parser.add_argument("--normal-pbi", default="", help="Normal BAM index (.pbi) path, optional")
    parser.add_argument("--patient-id", required=True, help="Patient ID for samplesheet")
    parser.add_argument("--tumor-sample-id", required=True, help="Tumor sample ID")
    parser.add_argument("--normal-sample-id", required=True, help="Normal sample ID")

    parser.add_argument("--fasta", default="", help="Reference FASTA path")
    parser.add_argument("--genome", default="", help="Reference genome key, e.g. GRCh38")
    parser.add_argument("--outdir", required=True, help="Output directory")
    parser.add_argument("--workdir", default="", help="Nextflow work directory, default: <outdir>/work")
    parser.add_argument("--logdir", default="", help="Optional scheduler logs directory; if unset use outdir")
    parser.add_argument("--stdout-file", default="", help="Scheduler stdout filename; default uses %%J for LSF, %%j for Slurm")
    parser.add_argument("--stderr-file", default="", help="Scheduler stderr filename; default uses %%J for LSF, %%j for Slurm")
    parser.add_argument("--samplesheet", default="", help="Samplesheet path, default: <outdir>/samplesheet.csv")
    parser.add_argument("--script-path", default="", help="Launch script path, default: <outdir>/run_pacsomatic.<executor>.sh")

    parser.add_argument("--pipeline", default="nf-core/pacsomatic", help="Pipeline name or repo")
    parser.add_argument("--repo-path", default="", help="Optional local pipeline repository path (contains main.nf)")
    parser.add_argument("--repo-url", default="https://github.com/nf-core/pacsomatic.git", help="Pipeline repository URL when cloning")
    parser.add_argument("--checkout-dir", default="", help="Directory where pipeline repo should be cloned")
    parser.add_argument("--repo-name", default="pacsomatic", help="Folder name inside checkout-dir for cloned repo")
    parser.add_argument("--pipeline-version", default="", help="Remote revision for -r; defaults to the reviewed pacsomatic commit")
    parser.add_argument("--nextflow-bin", default="nextflow", help="Nextflow executable path")
    parser.add_argument("--profile", default="singularity", help="Nextflow profile, e.g. singularity or singularity,institute")
    parser.add_argument("--params-file", default="", help="Path to Nextflow -params-file (yaml/json)")
    parser.add_argument("--nextflow-config", default="", help="Infrastructure/process config passed via -c; not a pipeline params file")
    parser.add_argument("--overwrite", action="store_true", help="Replace existing helper artifacts after review (never input files)")
    parser.add_argument("--config-name", default="pacsomatic.params.generated.yaml", help="Generated params YAML filename under outdir")
    parser.add_argument("--use-generated-params-file", action="store_true", help="Use generated params YAML via -params-file when params-file is not provided")
    parser.add_argument("--resume", action="store_true", help="Add -resume to Nextflow command")
    parser.add_argument("--with-report", default="", help="Path for Nextflow -with-report output")
    parser.add_argument("--with-dag", default="", help="Path for Nextflow -with-dag output")
    parser.add_argument("--extra-args", default="", help="Extra raw args appended to Nextflow command")

    parser.add_argument(
        "--executor",
        default="local",
        choices=["local", "none", "lsf", "slurm", "pbs", "sge"],
        help="Outer launcher backend only; task executor is set separately by profile or --nextflow-config (pbs uses PBS Pro headers)",
    )
    parser.add_argument("--job-name", default="pacsomatic", help="Scheduler job name")
    parser.add_argument("--project", default="", help="Scheduler project/account when supported")
    parser.add_argument("--queue", default="", help="Scheduler queue/partition when supported")
    parser.add_argument("--cpus", type=int, default=16, help="Driver CPU slots/threads (not pipeline task resources)")
    parser.add_argument("--memory-gb", type=float, default=64.0, help="Driver memory in GiB (not pipeline task resources)")
    parser.add_argument("--walltime", default="48:00", help="Requested walltime in HH:MM or HH:MM:SS")
    parser.add_argument("--nxf-opts", default="", help="Optional NXF_OPTS, e.g. '-Xms1g -Xmx4g'")
    parser.add_argument("--singularity-cache", default="", help="Optional NXF_SINGULARITY_CACHEDIR")
    parser.add_argument("--conda-env", default="pacsomatic-nextflow", help="Conda environment name used to resolve Nextflow runtime")
    parser.add_argument("--conda-env-file", default="", help="Conda environment YAML used with --create-conda-env")
    parser.add_argument("--create-conda-env", action="store_true", help="Create conda environment when missing")
    parser.add_argument("--use-current-path", action="store_true", help="Use current PATH and skip conda runtime resolution")
    parser.add_argument(
        "--module-load",
        default="",
        help="Optional module command prefix, e.g. 'module load nextflow/26.04.6'",
    )

    parser.add_argument(
        "--check-host-bio-tools",
        action="store_true",
        help="Check pacsomatic host bioinformatics tools on PATH (mainly for non-container local runs)",
    )
    parser.add_argument(
        "--strict-host-bio-tools",
        action="store_true",
        help="Fail in --run mode if --check-host-bio-tools finds missing host tools",
    )

    parser.add_argument("--dry-run", action="store_true", help="Validate inputs and write artifacts without execution")
    parser.add_argument("--run", action="store_true", help="Execute or submit the generated launch script")
    parser.add_argument("--submit", action="store_true", help="Backward-compatible alias for --run")

    return parser.parse_args()


def normalize_paths(args):
    for field in ("tumor_bam", "normal_bam", "tumor_pbi", "normal_pbi", "fasta", "outdir", "workdir", "logdir", "samplesheet", "script_path", "params_file", "nextflow_config", "with_report", "with_dag", "singularity_cache"):
        value = getattr(args, field)
        if value and not is_remote_path(value):
            setattr(args, field, str(Path(value).expanduser().resolve()))
    for field in ("outdir", "workdir", "logdir", "samplesheet", "script_path", "params_file", "nextflow_config"):
        if is_remote_path(getattr(args, field)):
            fail(f"--{field.replace('_', '-')} must be local for this helper.")
    if not args.outdir:
        fail("--outdir must be nonempty.")
    args.workdir = args.workdir or str(Path(args.outdir) / "work")


def validate_artifact_targets(args, samplesheet_path, launch_script_path):
    artifacts = [Path(samplesheet_path).resolve(), Path(launch_script_path).resolve(), Path(args.outdir, args.config_name).resolve()]
    if Path(args.config_name).name != args.config_name or not args.config_name:
        fail("--config-name must be a filename under outdir.")
    inputs = [Path(getattr(args, key)).resolve() for key in ("tumor_bam", "normal_bam", "tumor_pbi", "normal_pbi", "fasta", "params_file", "nextflow_config") if getattr(args, key) and not is_remote_path(getattr(args, key))]
    if len(set(artifacts)) != len(artifacts):
        fail("Helper artifact paths must be distinct.")
    for path in artifacts:
        if path in inputs or any(path.exists() and item.exists() and os.path.samefile(path, item) for item in inputs):
            fail("Helper artifact path aliases an input file.")
        if path.exists() and (not args.overwrite or not path.is_file()):
            fail(f"Artifact exists: {path}. Review it, then use --overwrite to replace helper artifacts.")


def main():
    args = parse_args()

    if args.submit:
        args.run = True

    args.runtime_prefix = None
    args.generated_params_file = ""
    normalize_paths(args)
    validate_inputs(args)
    if not args.repo_path and args.pipeline == "nf-core/pacsomatic" and not args.pipeline_version:
        args.pipeline_version = REVIEWED_REVISION
    samplesheet_path = args.samplesheet or os.path.join(args.outdir, "samplesheet.csv")
    launch_script_path = args.script_path or default_script_path(args)
    validate_artifact_targets(args, samplesheet_path, launch_script_path)
    ensure_pipeline_repo(args)
    runtime_prefix = resolve_runtime(args)
    if runtime_prefix is not None:
        args.runtime_prefix = str(runtime_prefix)
        os.environ["PATH"] = str(runtime_prefix / "bin") + os.pathsep + os.environ.get("PATH", "")

    ensure_runtime_tools(args)
    ensure_dependency_tools(args)

    os.makedirs(args.outdir, exist_ok=True)

    if args.logdir:
        os.makedirs(args.logdir, exist_ok=True)
    os.makedirs(os.path.dirname(samplesheet_path) or ".", exist_ok=True)
    os.makedirs(os.path.dirname(launch_script_path) or ".", exist_ok=True)

    build_samplesheet(args, samplesheet_path)
    args.generated_params_file = write_generated_params_file(args, samplesheet_path)
    nextflow_cmd = build_nextflow_command(args, samplesheet_path)
    write_launch_script(args, launch_script_path, nextflow_cmd)

    submit_argv, submit_stdin = submit_command_for_executor(args.executor, launch_script_path)

    print("--- Pacsomatic Launch Assets Prepared ---")
    print(f"Samplesheet : {os.path.abspath(samplesheet_path)}")
    print(f"Launch script: {os.path.abspath(launch_script_path)}")
    print(f"Params YAML : {os.path.abspath(args.generated_params_file)}")
    print(f"Executor    : {args.executor}")
    print(f"Run cmd     : {format_submit_command(submit_argv, submit_stdin)}")

    if args.dry_run and not args.run:
        info("Helper checks complete; inspect warnings. BAM content, remote paths, full pipeline schema and task execution were not validated.")
        return

    if not args.run:
        info("Artifacts generated. Re-run with --run to execute/submit.")
        return

    execute_launch(args, launch_script_path)


if __name__ == "__main__":
    main()

````
