---
name: healthcare-ai-pyhealth
description: "Builds and validates PyHealth clinical machine-learning pipelines for EHR, signals, imaging, and medical codes. Use for PyHealth dataset loading, MIMIC-III/IV, eICU or OMOP prediction tasks, patient-level evaluation, mortality/readmission/length-of-stay modeling, medication recommendation, sleep staging, Trainer checkpoints, and ICD/ATC/NDC/RxNorm mapping."
relations: "bioimaging-pathml, clinical-research-scikit-survival, data-science-statistical-analysis, healthcare-sovereign-health-systems-agent, machine-learning-pytorch-lightning, machine-learning-shap"
metadata:
  category: "healthcare-ai"
  display-name: "PyHealth"
  source-file: "healthcare-ai/healthcare-ai-pyhealth.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Builds and validates PyHealth clinical machine-learning pipelines for EHR, signals, imaging, and medical codes."
---

# PyHealth

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize healthcare-ai-pyhealth --output /tmp/healthcare-ai-pyhealth-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Targets **PyHealth 2.0.2**, verified against its released wheel, current official
documentation, and CPU execution on Python 3.12/Torch 2.7.1. PyHealth's pipeline is
`Dataset -> Task -> Model -> Trainer -> Metrics`; its 1.x and 2.x interfaces differ.
Do not combine legacy `Visit` examples with the 2.x event/processor API.

## When to use

Use for clinical prediction with PyHealth, including EHR sequences, physiological
signals, imaging tasks, or medical-code lookup. Establish the cohort, prediction
time, observation window, outcome horizon, and unit of evaluation before modeling.
For general tabular learning without a PyHealth dataset/task, this skill is optional.

## Install and smoke-test

```bash
uv run --no-project --isolated --python 3.12 --with pyhealth==2.0.2 python assets/starter_pipeline.py --demo --epochs 1
```

Run that command from the skill directory, or use the absolute path to the asset.
It trains on invented in-memory records and exercises patient splitting, metrics,
and best-checkpoint restoration. It provides no evidence of clinical performance.
See [installation](#resource-27752d9468c5594a) for project setup and device options.

## Workflow

1. **Inspect the installed version and dataset configuration.** Both MIMIC-III and
   MIMIC-IV use lowercase table selectors in 2.0.2. MIMIC-III files remain uppercase.
2. **Check task semantics and required tables.** `MortalityPredictionMIMIC3` predicts
   death in the *next admission*, excludes the last admission, and requires diagnoses,
   procedures and prescriptions in the current admission. It is not a current-stay
   early-warning model. Missing/invalid next-admission mortality flags are assigned
   zero upstream; audit this before using real data.
3. **Create supervised samples.** `base.set_task(task)` returns a processed dataset
   with input/output schemas. Inspect raw task output as well as processed samples.
4. **Partition by patient and verify overlap, class counts and observation windows.**
   `split_by_patient(..., seed=42)` is random, not chronological or stratified.
   It does not prevent within-visit temporal leakage or preprocessing leakage.
5. **Choose a schema-compatible model and run one batch before training.** Construct
   it from the training sample dataset. Transformer uses `embedding_dim`, not
   `hidden_dim`; arguments are model-specific.
6. **Declare validation metrics and the exact monitor.** Supply `metrics=[...]` to
   `Trainer`; the monitor must be a returned key. An absent key raises an error.
   Use `monitor_criterion="min"` for loss, `"max"` for AUC/accuracy.
7. **Evaluate the held-out test set once the model choice is fixed.** Report prevalence,
   patient counts, discrimination, calibration, threshold policy and uncertainty as
   appropriate. PR-AUC's no-skill reference depends on prevalence, not a universal 0.5.

## MIMIC-III prototype

This is the 2.0.2 interface shape; the starter adds partition and label checks.
Use a local authorized root for real data. The public bucket is synthetic data.

```python
from pyhealth.datasets import MIMIC3Dataset, get_dataloader, split_by_patient
from pyhealth.tasks import MortalityPredictionMIMIC3
from pyhealth.models import Transformer
from pyhealth.trainer import Trainer

base = MIMIC3Dataset(
    root="https://storage.googleapis.com/pyhealth/Synthetic_MIMIC-III/",
    tables=["diagnoses_icd", "procedures_icd", "prescriptions"],
    cache_dir="./cache/mimic3", num_workers=1, dev=True,
)
samples = base.set_task(MortalityPredictionMIMIC3())
train, val, test = split_by_patient(samples, [0.6, 0.2, 0.2], seed=42)
loaders = [get_dataloader(part, batch_size=16, shuffle=(i == 0))
           for i, part in enumerate((train, val, test))]
model = Transformer(dataset=train, embedding_dim=8)
trainer = Trainer(model=model, metrics=["accuracy"], device="cpu")
trainer.train(train_dataloader=loaders[0], val_dataloader=loaders[1],
              epochs=1, monitor="accuracy", monitor_criterion="max")
print(trainer.evaluate(loaders[2]))
```

The public synthetic task with `dev=True` (up to 1000 patients) produced only
20 samples (18 negative, 2 positive) in the review run. Accuracy here checks execution only; random splits can lack a
class, so this is unsuitable for reliable AUC estimation.

`set_task` fits processors before this split. This prototype therefore learns its
vocabulary from the whole cohort. For strict held-out evaluation, partition raw
patients first, fit processors on training samples only, then reuse them for
validation/test; see [examples](#resource-ef82de067f639b47). Learned adjacency matrices
(e.g. GAMENet) must also use training records only.

## Critical API and scientific checks

- **MIMIC-IV:** `MIMIC4Dataset(ehr_root=..., ehr_tables=[...])`; the simpler
  `MIMIC4EHRDataset(root=..., tables=[...])` is also available. The root contains both
  `hosp/` and `icu/`, not just `hosp/`.
- **Caches exist by default.** `cache_dir=None` selects the user cache directory;
  a supplied path selects its root. Cache identity does not hash raw file contents
  or custom task source. Use a fresh cache root after changing data/config/task code.
- **Patient access:** `patient.get_events(event_type=..., filters=[(...)])`, not
  `patient.visits` or `visit.get_code_list(...)`.
- **Patient independence:** visit-level random splitting can put one patient's
  admissions in multiple partitions. Choose the split to match the deployment claim.
- **Outcome availability:** discharge diagnoses and notes are unavailable for many
  early prediction times. Feature timestamps and recording/store times both matter.
- **Clinical interpretation:** attention weights and DDI penalties are modeling tools;
  they do not establish causal explanation, prescribing safety or deployment readiness.
- **Network resources:** medical-code tables download on first use and are cached.
  Mapping may be one-to-many or empty; retain coding-system version and provenance.

## Reference files

| Need | Read |
|---|---|
| Dependencies, devices, restricted data and caches | [installation](#resource-27752d9468c5594a) |
| Dataset classes, constructors, event access and splitting | [datasets](#resource-250539dfc45ecd13) |
| Task schemas, label semantics and custom tasks | [tasks](#resource-ff8e04a5fbde73d4) |
| Model compatibility and training contracts | [models](#resource-20c4cafe6e1faf59) |
| Code lookup, mappings and tokenizer shapes | [medical codes](#resource-47a0f209bf7f39d2) |
| Adaptable recipes and train-only preprocessing | [examples](#resource-ef82de067f639b47) |


## Runtime notes

### Environment and dependencies

Requires Python 3.12 or 3.13 and PyHealth 2.0.2 (Torch 2.7.1). Network access is needed for installation, public datasets and uncached medical-code resources. Restricted clinical datasets require authorized local access.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/starter_pipeline.py`](#resource-4a6990f3cd270ab0)
- [`references/datasets.md`](#resource-250539dfc45ecd13)
- [`references/examples.md`](#resource-ef82de067f639b47)
- [`references/installation.md`](#resource-27752d9468c5594a)
- [`references/medcode.md`](#resource-47a0f209bf7f39d2)
- [`references/models.md`](#resource-20c4cafe6e1faf59)
- [`references/tasks.md`](#resource-ff8e04a5fbde73d4)

<a id="resource-4a6990f3cd270ab0"></a>

### `assets/starter_pipeline.py`

<!-- embedded-resource: {"path":"assets/starter_pipeline.py","encoding":"utf-8","bytes":3870,"sha256":"c355fa4eb7f421370d43e01b655697fbb769aa60237fb8bf4a9ae120c16daaca"} -->
````python
"""PyHealth 2.0.2 CPU starter: --demo or --root <MIMIC-III directory/URL>.

The demo has invented codes and labels: it checks plumbing, not clinical validity.
Real-data mode uses the upstream next-visit mortality task, not early warning.
"""

import argparse
from pathlib import Path


def build_samples(root=None, cache_dir=None, dev=False):
    from pyhealth.datasets import MIMIC3Dataset, create_sample_dataset
    from pyhealth.tasks import MortalityPredictionMIMIC3

    task = MortalityPredictionMIMIC3()
    if root is not None:
        base = MIMIC3Dataset(
            root=root,
            tables=["diagnoses_icd", "procedures_icd", "prescriptions"],
            cache_dir=cache_dir,
            dev=dev,
            num_workers=1,
        )
        return base.set_task(task)
    records = [
        {
            "patient_id": f"demo-{i}",
            "visit_id": f"demo-{i}-{j}",
            "conditions": ["invented-condition", f"group-{i % 3}"],
            "procedures": ["invented-procedure"],
            "drugs": ["invented-drug"],
            "mortality": (i + j) % 2,
        }
        for i in range(60)
        for j in range(2)
    ]
    return create_sample_dataset(
        records, input_schema=task.input_schema, output_schema=task.output_schema
    )


def train_and_evaluate(samples, output_path, epochs=1, seed=42):
    import random
    import numpy as np
    import torch
    from pyhealth.datasets import get_dataloader, split_by_patient
    from pyhealth.models import Transformer
    from pyhealth.trainer import Trainer

    if epochs < 1:
        raise ValueError("epochs must be positive")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(1)
    parts = split_by_patient(samples, [0.6, 0.2, 0.2], seed=seed)
    patient_sets = [set(part.patient_to_index) for part in parts]
    for i in range(3):
        for j in range(i):
            if patient_sets[i] & patient_sets[j]:
                raise ValueError("Patient overlap between partitions")
    for name, part in zip(("train", "validation", "test"), parts):
        if len(part) == 0:
            raise ValueError(f"Empty {name} partition")
        labels = {int(part[i]["mortality"].item()) for i in range(len(part))}
        if labels != {0, 1}:
            raise ValueError(f"{name} needs both binary classes for ROC AUC")
    loaders = [
        get_dataloader(part, batch_size=16, shuffle=(i == 0))
        for i, part in enumerate(parts)
    ]
    model = Transformer(dataset=parts[0], embedding_dim=16, dropout=0.0)
    trainer = Trainer(
        model=model,
        metrics=["pr_auc", "roc_auc", "f1"],
        device="cpu",
        output_path=str(output_path),
        exp_name="starter",
    )
    trainer.train(
        train_dataloader=loaders[0],
        val_dataloader=loaders[1],
        epochs=epochs,
        monitor="pr_auc",
        monitor_criterion="max",
        patience=5,
    )
    scores = trainer.evaluate(loaders[2])
    return trainer, scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true", help="Use invented in-memory data")
    source.add_argument("--root", help="Local or public MIMIC-III root")
    parser.add_argument("--cache-dir", type=Path, default=Path("cache/mimic3"))
    parser.add_argument("--output", type=Path, default=Path("output/pyhealth"))
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--dev", action="store_true", help="Limit raw data to 1000 patients")
    args = parser.parse_args()
    samples = build_samples(args.root, args.cache_dir, args.dev)
    _, scores = train_and_evaluate(samples, args.output, epochs=args.epochs)
    print("[OK]", scores)


if __name__ == "__main__":
    main()

````

<a id="resource-250539dfc45ecd13"></a>

### `references/datasets.md`

<!-- embedded-resource: {"path":"references/datasets.md","encoding":"utf-8","bytes":5343,"sha256":"009e3a36e26a9845cefedf74f013efb23e6e31efae408a59b02b49c34f2e0549"} -->
````markdown
# Datasets and event access

Contracts below were checked in the released PyHealth 2.0.2 wheel and
[dataset documentation](https://pyhealth.readthedocs.io/en/latest/api/datasets.html).
Constructors are not interchangeable across modalities.

## Two dataset layers

`BaseDataset` exposes a lazy, table-backed event registry. `get_patient(id)` and
`iter_patients()` return `Patient` objects; `set_task(task)` builds a processed,
indexable sample dataset. Use those samples with models, splitters and data loaders.
`create_sample_dataset(records, input_schema=..., output_schema=...)` is the public
helper for in-memory dictionaries; `SampleDataset(...)` itself takes a cache path,
not `samples=`.

```python
from pyhealth.datasets import MIMIC3Dataset
base = MIMIC3Dataset(
    root="https://storage.googleapis.com/pyhealth/Synthetic_MIMIC-III/",
    tables=["diagnoses_icd", "procedures_icd", "prescriptions"],
    cache_dir="./cache/mimic3", num_workers=1, dev=True,
)
```

The MIMIC-III constructor automatically adds `patients`, `admissions`, `icustays`.
All selectors above are lowercase; the bundled config translates them to uppercase
CSV filenames. `labevents` additionally needs `D_LABITEMS`; note events have their own
recording-time and availability caveats.

## MIMIC-IV: two supported constructors

```python
from pyhealth.datasets import MIMIC4Dataset, MIMIC4EHRDataset

# Combined EHR/note/CXR wrapper: modality-specific argument names
combined = MIMIC4Dataset(
    ehr_root="./data/mimic-iv",
    ehr_tables=["diagnoses_icd", "procedures_icd", "prescriptions"],
    cache_dir="./cache/mimic4",
)
# EHR-only reader: ordinary root/tables arguments
base = MIMIC4EHRDataset(
    root="./data/mimic-iv",
    tables=["diagnoses_icd", "procedures_icd", "prescriptions"],
    cache_dir="./cache/mimic4-ehr",
)
```

Both roots contain `hosp/` and `icu/`. `tables=` is not an argument to the combined
wrapper. Its other modalities use `note_root`/`note_tables`, `cxr_root`/`cxr_tables`.
These restricted-data examples are illustrative; constructor/config contracts were
verified, but no private MIMIC-IV records were loaded.

## Available dataset families

These names are exported by 2.0.2; this inventory does not certify every task/model
combination or dataset release. Read the selected class and bundled config first.

| Family | Classes |
|---|---|
| EHR | `MIMIC3Dataset`, `MIMIC4Dataset`, `MIMIC4EHRDataset`, `eICUDataset`, `OMOPDataset`, `MIMICExtractDataset`, `EHRShotDataset`, `Support2Dataset` |
| Sleep/signals | `SleepEDFDataset`, `SHHSDataset`, `ISRUCDataset`, `TUABDataset`, `TUEVDataset`, `CardiologyDataset`, `DREAMTDataset`, `BMDHSDataset` |
| Imaging | `COVID19CXRDataset`, `ChestXray14Dataset` |
| Text | `PhysioNetDeIDDataset`, `MedicalTranscriptionsDataset` |
| Genomics | `ClinVarDataset`, `COSMICDataset`, `TCGAPRADDataset` |

In 2.0.2, `SleepEDFDataset(root=..., subset="cassette")` accepts `root`,
`dataset_name`, `config_path`, `subset`; it does **not** accept `cache_dir` or `dev`.
The root contains `SC-subjects.xls` and the `sleep-cassette/` subdirectory
(or the corresponding telemetry files), unless metadata is already prepared.
Reading raw `.xls` metadata can require the optional pandas engine `xlrd`. Genomics and clinical text
are not imaging datasets even when they share the pipeline abstraction.

## Inspect actual events and samples

```python
patient = next(base.iter_patients())
admissions = patient.get_events(event_type="admissions")
if admissions:
    diagnoses = patient.get_events(
        event_type="diagnoses_icd",
        filters=[("hadm_id", "==", admissions[0].hadm_id)],
    )
    print([event.icd9_code for event in diagnoses])  # MIMIC-III only
```

MIMIC-IV diagnosis events use `icd_code` and `icd_version`. Keep the version when
harmonizing vocabularies; identically shaped code strings need not mean the same
thing. `get_events(start=..., end=...)` includes both time boundaries; `return_df=True`
returns prefixed Polars columns such as `diagnoses_icd/icd9_code`. Missing event
types can yield an empty frame without the expected columns: check before selecting.
Do not use the legacy `patient.visits`, `next_visit`, or `visit.get_code_list` APIs.

## Splitting and preprocessing

```python
from pyhealth.datasets import split_by_patient, get_dataloader
train, val, test = split_by_patient(samples, [0.6, 0.2, 0.2], seed=42)
train_loader = get_dataloader(train, batch_size=32, shuffle=True)
val_loader = get_dataloader(val, batch_size=32, shuffle=False)
test_loader = get_dataloader(test, batch_size=32, shuffle=False)
```

Check nonempty partitions and pairwise-disjoint patient IDs. Group all recordings
from the same person together for sleep/EEG as well. `split_by_visit` relies on record
identifiers and permits patient overlap; it is unsuitable for a new-patient claim.
`split_by_patient` does not implement time cutoffs or stratification. For a temporal
study build the date-based partition explicitly and state whether returning patients
are allowed. Fit feature transforms on training data only; the convenience
`set_task -> split` route fits processors before splitting. See
[train-only processing](examples.md).

For custom datasets, inspect `BaseDataset` and its config-driven `load_data`/
`load_table` interfaces. Do not start from obsolete patient/visit parsers.

````

<a id="resource-ef82de067f639b47"></a>

### `references/examples.md`

<!-- embedded-resource: {"path":"references/examples.md","encoding":"utf-8","bytes":7099,"sha256":"d2f16cd19a087619810c0dc3fb9c1ce635b5c67a0bb01ec16811d0097b61b225"} -->
````markdown
# Recipes for PyHealth 2.0.2

The starter's invented-data CPU path and the public synthetic MIMIC-III
`set_task -> split -> Transformer -> Trainer` path were executed. Restricted MIMIC-IV,
full SleepEDF and specialized molecular-model experiments below are illustrative,
with constructor/schema contracts checked against released source.

## 1. A runnable plumbing check

From the skill root:

```bash
uv run --no-project --isolated --python 3.12 --with pyhealth==2.0.2 python assets/starter_pipeline.py --demo --epochs 1
```

The asset requires an explicit `--demo` or `--root` choice. Demo records are invented.
For real MIMIC-III, use an authorized local root, e.g. `--root ./data/mimic-iii`;
optional `--dev` limits patient processing. It checks for both binary classes in
train/validation/test before AUC evaluation. The public synthetic bucket with `dev=True` (up to 1000 patients) yielded
20 eligible next-visit samples (18 negative, 2 positive), too few to support three
partitions with both classes. Use the accuracy-only smoke example in `SKILL.md` to
check that download; do not interpret its scores clinically.

## 2. Fit processors only on training patients

For a modest dataset, gather raw task dictionaries, partition patient IDs, then
create processed datasets. This example assumes an already configured `base` and
`task` and was exercised with small synthetic Patient fixtures. For large cohorts,
implement the same policy with streaming/cache-backed preparation.

```python
import random
from pyhealth.datasets import create_sample_dataset

raw = [sample for patient in base.iter_patients() for sample in task(patient)]
ids = sorted({sample["patient_id"] for sample in raw})
random.Random(42).shuffle(ids)
n_train, n_val = int(0.6 * len(ids)), int(0.2 * len(ids))
groups = [set(ids[:n_train]), set(ids[n_train:n_train + n_val]),
          set(ids[n_train + n_val:])]
raw_parts = [[s for s in raw if s["patient_id"] in group] for group in groups]
if any(not part for part in raw_parts):
    raise ValueError("Need a nonempty cohort in each partition")
train = create_sample_dataset(raw_parts[0], input_schema=task.input_schema,
                              output_schema=task.output_schema)
val, test = [create_sample_dataset(
    part, input_schema=task.input_schema, output_schema=task.output_schema,
    input_processors=train.input_processors, output_processors=train.output_processors,
) for part in raw_parts[1:]]
```

Check class counts and unknown-code rates; random patient splitting does not
stratify outcomes or enforce calendar time. Define the target label vocabulary in
advance, especially for multilabel tasks: silently dropping unseen test labels
would overstate performance. Keep fitted processors with the checkpoint.

## 3. MIMIC-IV readmission adaptation

```python
from datetime import timedelta
from pyhealth.datasets import MIMIC4EHRDataset
from pyhealth.tasks import ReadmissionPredictionMIMIC4
from pyhealth.models import RETAIN

base = MIMIC4EHRDataset(
    root="./data/mimic-iv",  # parent of hosp/ and icu/
    tables=["diagnoses_icd", "procedures_icd", "prescriptions"],
    cache_dir="./cache/mimic4",
)
task = ReadmissionPredictionMIMIC4(window=timedelta(days=30))
# Apply the patient/processor partition recipe above, then:
model = RETAIN(dataset=train, embedding_dim=32)
```

Use binary metrics with `Trainer(metrics=["pr_auc", "roc_auc"])`. The upstream task
uses the next recorded admission, excludes the final admission and checks a strict
less-than threshold. Resolve follow-up completeness and transfers before calling
this a 30-day post-discharge readmission study. Attention is an inspection aid.

## 4. Medication recommendation

```python
from pyhealth.tasks import DrugRecommendationMIMIC3
from pyhealth.models import SafeDrug

task = DrugRecommendationMIMIC3()
# Use a MIMIC3 base containing diagnoses_icd/procedures_icd/prescriptions;
# apply the raw-patient partition and training-processor recipe above.
model = SafeDrug(dataset=train, embedding_dim=32, hidden_dim=32)
```

Built-in MIMIC drug tasks map NDC to ATC level 3 and create nested history features;
current-visit medications are excluded from `drugs_hist`. Verify this on actual
samples, check mapped label coverage and resource availability. Use explicit
multilabel metrics such as `pr_auc_samples` and `jaccard_samples`, and report DDI
behavior separately from predictive accuracy. A safe-sounding model name is not a
prescribing guarantee. See [models](models.md) for specialized-model caveats.

## 5. Length of stay

```python
from pyhealth.tasks import LengthOfStayPredictionMIMIC3
from pyhealth.models import RNN

task = LengthOfStayPredictionMIMIC3()
# The base needs prescriptions as well as diagnoses_icd/procedures_icd.
# Apply the partition/processor recipe, then:
model = RNN(dataset=train, rnn_type="GRU", embedding_dim=32, hidden_dim=64)
```

Use `Trainer(metrics=["accuracy", "f1_macro", "cohen_kappa"])` and a matching
monitor. The built-in task is whole-visit code-based, ten-class LOS classification;
filtering features to a declared prediction time is necessary for prospective claims.

## 6. Sleep staging

```python
from pyhealth.datasets import SleepEDFDataset
from pyhealth.tasks import SleepStagingSleepEDF
from pyhealth.models import SparcNet

base = SleepEDFDataset(root="./data/sleep-edf", subset="cassette")
task = SleepStagingSleepEDF(chunk_duration=30.0)
# Group recordings from one subject together before creating train/val/test.
# After preparing compatible signal tensors and processors:
model = SparcNet(dataset=train)
```

The root contains `SC-subjects.xls` and `sleep-cassette/` (or `ST-subjects.xls`
and `sleep-telemetry/`). Initial metadata preparation uses pandas Excel loading
and can require `xlrd` for the `.xls` workbook. Alternatively provide the correctly
prepared `sleepedf-cassette-pyhealth.csv`/`sleepedf-telemetry-pyhealth.csv`.
No `cache_dir=` argument on this dataset wrapper in 2.0.2. Verify person IDs across
nights; an epoch/recording split is not necessarily a subject split. The built-in
task retains W/N1/N2/N3/N4/REM as six classes; decide explicitly whether to merge N3/N4.
Check MNE annotation availability and channel layout before training. Suitable
multiclass metric names include `accuracy`, `f1_macro`, `cohen_kappa`.

## 7. Baselines and checkpoints

`LogisticRegression(dataset=train)` is a PyHealth embedding-plus-linear-head model.
Also consider a separately specified fixed-feature baseline when that is the intended
comparison. Low logistic-model PR-AUC does not prove deeper models cannot help;
compare with prevalence and inspect data quality/label definitions.

After training, reuse the same architecture and processor vocabularies:

```python
trainer.load_ckpt("./output/experiment/best.ckpt")
y_true, y_prob, mean_loss = trainer.inference(test_loader)
```

The checkpoint path is `output_path/exp_name/best.ckpt` when logging is enabled.
It contains weights, not a complete preprocessing pipeline. Medical-code-only
workflows and tested tokenizer examples are in [medical codes](medcode.md).

````

<a id="resource-27752d9468c5594a"></a>

### `references/installation.md`

<!-- embedded-resource: {"path":"references/installation.md","encoding":"utf-8","bytes":4524,"sha256":"f07c89c78ff3cc003348b5c50375b45d89bdec28eaa0f9c0fc43a0dac0681be7"} -->
````markdown
# Installation and environment

Reviewed for the released **PyHealth 2.0.2** wheel on 2026-09-30. Its metadata
requires Python `>=3.12,<3.14` and `torch~=2.7.1`, which excludes Torch 2.8 and later.
The tested macOS CPU environment resolved Torch 2.7.1 and torchvision 0.22.1.
Do not independently upgrade to the newest Torch or copy CUDA 12.1 commands from
older PyHealth examples. The [release metadata](https://pypi.org/project/pyhealth/2.0.2/)
is authoritative for this pin; `/en/latest/` documentation may describe newer source.

## Project setup

```bash
uv init --python 3.12 my-pyhealth-project
cd my-pyhealth-project
uv add 'pyhealth==2.0.2'
uv run python -c 'import torch; import importlib.metadata as m; print(m.version("pyhealth"), torch.__version__)'
```

Keep the generated lockfile. To run independently of the surrounding project's
Python requirement or dependencies:

```bash
uv run --no-project --isolated --python 3.12 --with pyhealth==2.0.2 python train.py
```

PyHealth 1.x has different datasets, task functions, schemas and model arguments.
Treat an existing 1.x environment as a separate migration; these examples target
2.0.2 and do not claim legacy compatibility.

## CPU, CUDA and MPS

Start with `Trainer(..., device="cpu")`. GPU selection at runtime does not determine
which wheel the installer downloads. For Linux CUDA/ROCm, choose a supported
**Torch 2.7.1 / torchvision 0.22.1** pair from the
[official previous-version installer](https://pytorch.org/get-started/previous-versions/),
and configure the package index appropriately for that environment. CUDA installation
was not tested in this review.

On Apple Silicon, check `torch.backends.mps.is_available()` before explicitly passing
`device="mps"`; the trainer's automatic device choice is CUDA-or-CPU. MPS operation
coverage is model-dependent and was not tested here. Optional graph models may need
`pyhealth[graph]==2.0.2`; pretrained text/image models can require separate downloads.

## Data access and layout

The public PyHealth `Synthetic_MIMIC-III` bucket is an unauthenticated collection of
CSV files, not a clinical production dataset or JSON API:
`https://storage.googleapis.com/pyhealth/Synthetic_MIMIC-III/`.
The 2.0.2 loader tries configured `.csv.gz` files and then `.csv` alternatives.

Real MIMIC and eICU require the relevant PhysioNet access conditions (credentialing,
training and the data use agreement). Confirm access and release-specific conditions
on the [dataset landing page](https://physionet.org/content/mimiciv/); download through
an authorized channel and pass a local path. Do not embed access credentials in code.

For MIMIC-IV the root must contain `hosp/` **and** `icu/` because the default config
loads `hosp/patients.csv.gz`, `hosp/admissions.csv.gz`, `icu/icustays.csv.gz` plus
requested clinical tables. PyHealth's bundled MIMIC-IV config is labeled 2.2;
compatibility with all newer PhysioNet releases has not been established here.

```python
from pyhealth.datasets import MIMIC4EHRDataset
base = MIMIC4EHRDataset(
    root="./data/mimic-iv",  # contains hosp/ and icu/
    tables=["diagnoses_icd", "procedures_icd", "prescriptions"],
    cache_dir="./cache/mimic4", num_workers=1,
)
```

This constructor was checked against released source; restricted data parsing was
not executed. MIMIC-III uses lowercase selectors with uppercase source filenames.
OMOP uses its own bundled config: inspect it before assuming a particular CDM export
naming convention.

## Caching and small runs

`BaseDataset(cache_dir=None)` uses a persistent platform-specific user cache.
An explicit cache root gains a dataset UUID subdirectory; task/schema/processor
caches live below it. It is incorrect that omitting `cache_dir` always reparses.
The dataset cache key includes root, tables, dataset name and `dev`, but not the raw
file contents or full config contents. A task source edit need not invalidate the
task cache either. Choose a new cache root after changing those inputs and record
raw-data checksums/release and task version with each run.

`dev=True` limits BaseDataset processing to 1000 patients; it is not a guarantee
that only 1000 patients' CSV bytes are downloaded or scanned. Not every wrapper
exposes it: `SleepEDFDataset`, for example, has no `dev` or `cache_dir` parameter.
Use a `main()` guard for executable examples because dataset processing can spawn
workers on macOS/Windows. `num_workers=1` is a useful initial setting, not a guarantee
that every upstream library avoids subprocesses.

````

<a id="resource-47a0f209bf7f39d2"></a>

### `references/medcode.md`

<!-- embedded-resource: {"path":"references/medcode.md","encoding":"utf-8","bytes":3645,"sha256":"2e3d3d98e21206e94dd924ce896c3c683a581c03d115a8bbc4c41c7e09d34387"} -->
````markdown
# Medical codes and tokenizers

PyHealth 2.0.2 implements local lookup/mapping over **downloaded, cached** reference
tables. They are not all bundled in the wheel. First use needs public network access
to `https://storage.googleapis.com/pyhealth/resource/`; there is no API key, JSON
request body or pagination. SDK reads retrieve CSV resources by filename and cache
processed mappings. Record the resource snapshot/checksum for reproducible work;
package version alone does not pin the remote tables.

## Lookup within a system

```python
from pyhealth.medcode import InnerMap
icd9 = InnerMap.load("ICD9CM")
print(icd9.lookup("428.0"))
# Congestive heart failure, unspecified
print(icd9.get_ancestors("428.0"))
# ['428', '420-429.99', '390-459.99', '001-999.99']
atc = InnerMap.load("ATC")
print(atc.lookup("M01AE51"))
# ibuprofen, combinations
```

These calls and results were executed with 2.0.2. Supported vocabulary classes
include `ICD9CM`, `ICD10CM`, `ICD9PROC`, `ICD10PCS`, `ATC`, `NDC`, `RxNorm`, `CCSCM`
and `CCSPROC`. A class being available does not guarantee every cross-map exists.
Validate unknown codes instead of inventing a description.

## Cross-map

```python
from pyhealth.medcode import CrossMap
print(CrossMap.load("ICD9CM", "CCSCM").map("428.0"))  # ['108']
print(CrossMap.load("NDC", "RxNorm").map("50580049698"))  # ['209387']
ndc_to_atc = CrossMap.load("NDC", "ATC")
print(ndc_to_atc.map("00527051210"))  # ['A11CC01']
print(ndc_to_atc.map("00527051210", target_kwargs={"level": 3}))  # ['A11C']
```

These mapping examples were executed. `CrossMap` first tries
`<source>_to_<target>.csv` and on an HTTP error tries the reversed filename; the CSV
columns still identify the requested direction. If neither resource exists, handle
the failure explicitly. A source code may yield `[]` or multiple targets. Keep NDCs
as strings to preserve leading zeros. Never assume mappings are bijective,
lossless, current regulatory coding guidance, or enough to eliminate cohort shift.

Do not promise arbitrary ICD-9/ICD-10 conversion merely because both vocabularies
load. Verify the desired map resource and its version. When combining MIMIC-IV
codes, preserve each row's `icd_version` before conversion. Report unmapped and
multiply mapped fractions, normalization decisions and any discarded records.
For code reduction, inspect the actual vocabulary; there is no universal fixed CCS
category count across resources and editions.

## Tokenizer dimensions

```python
from pyhealth.tokenizer import Tokenizer
vocab = ["A01A", "A02A", "A02B", "A03C", "A03D", "A04A"]
tok = Tokenizer(tokens=vocab, special_tokens=["<pad>", "<unk>"])
encoded_2d = tok.batch_encode_2d([["A03C", "A03D"], ["A04A", "B035"]])
assert encoded_2d == [[5, 6], [7, 1]]
print(tok.batch_decode_2d(encoded_2d))
# [['A03C', 'A03D'], ['A04A', '<unk>']]
encoded_3d = tok.batch_encode_3d([[["A03C", "A03D"], ["A04A"]], [["B035"]]])
print(tok.batch_decode_3d(encoded_3d))
# [[['A03C', 'A03D'], ['A04A']], [['<unk>']]]
```

Decode a 3D encoding with `batch_decode_3d`, not `batch_decode_2d`. Padding is
removed by default; unknown tokens cannot be reconstructed. The reserved indices
are 0 and 1 only because the special-token order above specifies them. Fit/reuse a
training vocabulary; changing token order after loading weights invalidates the
embedding semantics. Normal dataset processors usually handle tokenization.

Sources: [MedCode](https://pyhealth.readthedocs.io/en/latest/api/medcode.html),
[Tokenizer](https://pyhealth.readthedocs.io/en/latest/api/tokenizer.html), and released
2.0.2 `medcode/utils.py`, `cross_map.py`, `inner_map.py`, `tokenizer.py`.

````

<a id="resource-20c4cafe6e1faf59"></a>

### `references/models.md`

<!-- embedded-resource: {"path":"references/models.md","encoding":"utf-8","bytes":5888,"sha256":"303822a66f67071105de616d51c5734a03400a5c38889b091f660cc40d29f2a2"} -->
````markdown
# Models and training

Reviewed against PyHealth 2.0.2 exports, constructors and implementations. All model
choices below require checking the actual sample schema and a forward pass; a shared
`dataset=` parameter does not make modalities or hyperparameters interchangeable.

## Choosing a compatible architecture

| Input/task | Candidate exports | Contract to check |
|---|---|---|
| Code sequences | `Transformer`, `RNN`, `RETAIN`, `Deepr`, `TCN` | Flat versus nested sequences, label processor and pooling semantics |
| Irregular clinical series | `AdaCare`, `ConCare`, `StageNet`, `EHRMamba` | Required processors, numeric features and time inputs |
| Medication sets | `GAMENet`, `SafeDrug`, `MICRON`, `MoleRec` | Visit histories, ATC level 3 labels, DDI/molecular resources |
| Simple baselines | `LogisticRegression`, `MLP` | PyHealth's LogisticRegression learns embeddings with a linear head; it is not automatically a fixed bag-of-codes baseline |
| Signals/images | `CNN`, `ContraWR`, `SparcNet`, `BIOT` | Expected channels, sample rate, length and model-specific transforms |
| Graphs | `GCN`, `GAT`, `GraphCare`, `GRASP` | Graph construction and optional graph dependencies; there is no exported `GNN` class in 2.0.2 |
| Text | `TransformersModel`, `TransformerDeID`, `MedLink` | Tokenizers/checkpoints, text or retrieval schema; MedLink links de-identified patient records using retrieval; it is not a terminology cross-map |
| Generative | `VAE`, `GAN` | Architecture-specific generation/training contract |
| Learned feature selection | `Agent` | Uses RL within a predictive model; it is not a ready-made treatment-policy optimizer |
| Mixed inputs | `MultimodalRNN` | Supported sequence/tensor processors |

RETAIN attention may help inspect associations but is not by itself a causal
explanation. MICRON models medication changes internally yet returns probabilities
for the medication set; do not interpret its output as change labels automatically.
DDI loss terms do not make a recommendation clinically safe. Build GAMENet from the
training dataset because its EHR adjacency is learned from dataset records.

## Constructor examples

```python
from pyhealth.models import Transformer, RNN, RETAIN
model = Transformer(dataset=train, embedding_dim=32, heads=2,
                    num_layers=1, dropout=0.1)
rnn = RNN(dataset=train, embedding_dim=32, hidden_dim=64, rnn_type="GRU")
retain = RETAIN(dataset=train, embedding_dim=32, dropout=0.1)
```

`Transformer` does not accept `hidden_dim`. RNN passes extra arguments to `RNNLayer`;
RETAIN passes its extra arguments to `RETAINLayer`. Use `inspect.signature` and the
[model-specific documentation](https://pyhealth.readthedocs.io/en/latest/api/models.html)
for additional parameters. Model dimensions come from fitted input/output processors.
Most predictive models require exactly one output field. Inspect its schema rather
than adding obsolete `feature_keys`, `label_key`, or `mode` kwargs from 1.x tutorials.

A minimal forward check after creating the loader:

```python
batch = next(iter(train_loader))
output = model(**batch)
assert output["loss"].isfinite().all()
assert output["y_prob"].shape[0] == output["y_true"].shape[0]
```

For drug recommendation, the built-in MIMIC task supplies nested conditions,
procedures and historical medications plus `drugs: multilabel`. It converts NDCs to
ATC level 3. Validate mapped coverage and the availability of resource tables before
trying molecular models. Their initialization can perform network downloads.
GAMENet, SafeDrug and MICRON passed small synthetic forward checks, including
ATC resource loading; they were not benchmarked on clinical data. A concrete
2.0.2 caveat: GAMENet's `generate_ehr_adj` skips tensor-valued medication labels.
Processed sample datasets normally contain tensors, and the smoke fixture with
co-occurring drugs produced an all-zero EHR adjacency. Inspect this matrix and
resolve the upstream behavior before claiming the EHR graph is active. Other
specialized architectures were reviewed in source only.

## Trainer contract

```python
from pyhealth.trainer import Trainer
trainer = Trainer(model=model, metrics=["pr_auc", "roc_auc"], device="cpu",
                  output_path="./output", exp_name="mortality")
trainer.train(train_dataloader=train_loader, val_dataloader=val_loader,
              epochs=30, monitor="pr_auc", monitor_criterion="max", patience=5)
scores = trainer.evaluate(test_loader)
y_true, y_prob, mean_loss = trainer.inference(test_loader)
```

For binary AUC, verify both classes occur in the evaluation cohort. Multiclass and
multilabel metrics need their corresponding names; see [tasks](tasks.md). Missing
monitor keys cause `KeyError`; unsupported metric names cause metric evaluation
errors. They do not silently choose a different checkpoint. Include the monitored
metric in `metrics` and verify `trainer.evaluate(val_loader)` before a long run.

With logging enabled, checkpoints are stored under `output_path/exp_name/` as
`best.ckpt` and `last.ckpt`. Best weights are restored at training end by default.
`enable_logging=False` suppresses checkpoint writing, so do not promise persistent
best-model restoration in that mode. `Trainer.train` returns no score dictionary;
use `evaluate` afterward. Avoid passing the test loader to every tuning run.

```python
trainer.load_ckpt("./output/mortality/best.ckpt")
```

This restores weights only: recreate the same architecture **and the original
processors/vocabularies**, since token-index changes can silently invalidate a model.
Persist data split IDs, schema, processor artifacts, code version and dependency lock
with the checkpoint. `save_processors`/`load_processors` exist in `pyhealth.datasets`;
only load trusted local processor artifacts (they use pickle).

[Official Trainer API](https://pyhealth.readthedocs.io/en/latest/api/trainer.html).

````

<a id="resource-ff8e04a5fbde73d4"></a>

### `references/tasks.md`

<!-- embedded-resource: {"path":"references/tasks.md","encoding":"utf-8","bytes":6610,"sha256":"5848475335ca255fb2308f0bdcf816191506fb15016b07a47e267ca71734b6fa"} -->
````markdown
# Tasks, schemas and label semantics

The following exports were checked in PyHealth 2.0.2. A name identifies a task
implementation, not proof that its cohort/outcome matches a proposed study. Inspect
`task.input_schema`, `task.output_schema` and raw `task(patient)` output before running
`base.set_task(task)`.

## Common clinical tasks

| Task | Data | Key implementation details |
|---|---|---|
| `MortalityPredictionMIMIC3`, `MortalityPredictionMIMIC4` | MIMIC-III/IV | Current-visit conditions/procedures/drugs -> `mortality: binary` in next visit; requires a future admission |
| `InHospitalMortalityMIMIC4` | MIMIC-IV labs | First 48 hours' selected labs; adults and stays longer than 48 hours; `labs: timeseries` -> `mortality: binary` |
| `MortalityPredictionEICU`, `MortalityPredictionEICU2`, `MortalityPredictionOMOP` | Matching source | Inspect source-specific mortality semantics and missing labels; they are not interchangeable with MIMIC |
| `ReadmissionPredictionMIMIC3`, `ReadmissionPredictionMIMIC4`, `ReadmissionPredictionOMOP` | Matching source | `readmission: binary`; default `window=timedelta(days=15)`, not a universal 30-day outcome |
| `ReadmissionPredictionEICU` | eICU | Different constructor/ICU-stay logic; no MIMIC-style `window` argument |
| `LengthOfStayPredictionMIMIC3`, `LengthOfStayPredictionMIMIC4`, `LengthOfStayPredictioneICU`, `LengthOfStayPredictionOMOP` | Matching source | `los: multiclass`; spelling of `eICU` differs from other class names |
| `DrugRecommendationMIMIC3`, `DrugRecommendationMIMIC4`, `DrugRecommendationEICU`, `DrugRecommendationOMOP` | Matching source | Historical inputs -> current medication set; inspect source-specific drug vocabularies |
| `MortalityPredictionStageNetMIMIC4` | MIMIC-IV | StageNet-oriented feature preparation |
| `DKAPredictionMIMIC4` | MIMIC-IV | DKA-specific cohort and label construction |
| `MIMIC3ICD9Coding` | MIMIC-III notes | Discharge-note ICD-9 coding, not early risk prediction |

For MIMIC mortality/readmission/LOS, load all three selectors:
`diagnoses_icd`, `procedures_icd`, `prescriptions`. Missing one may cause all visits
to be excluded. The LOS implementation uses whole-visit codes and prescriptions:
using it unchanged to claim admission-time prediction would leak future information.
Its ten categories are `<1` day, integer days `1` through `7`, days `8` through `14`,
and `>14`; MIMIC uses whole elapsed days.

MIMIC readmission excludes the last observed admission and normally minors. The
label compares next admission with current discharge using a strict `< window`.
This selected cohort is not all discharges with complete follow-up; address censoring,
transfers/overlaps, and patients without another recorded admission explicitly.
The next-visit MIMIC-III mortality task maps an invalid/missing future mortality flag
to zero: unknown status is not necessarily survival. Audit or override that behavior.

The MIMIC-IV in-hospital task also checks lab `storetime <= prediction_time`, beyond
measurement time. Keep that availability filter. The
[MEDS mortality task](https://pyhealth.readthedocs.io/en/latest/api/tasks/pyhealth.tasks.InHospitalMortalityMEDS.html)
has a separate contract; do not transfer its exact parameters to the MIMIC-IV task.

## Signals, images, text and other tasks

| Export | Dataset/task |
|---|---|
| `SleepStagingSleepEDF` | SleepEDF: `signal: tensor` -> `label: multiclass`; 30-second chunks by default |
| `EEGEventsTUEV`, `EEGAbnormalTUAB` | TUEV event / TUAB abnormality classification |
| `COVID19CXRClassification` | COVID19CXR multiclass |
| `ChestXray14BinaryClassification`, `ChestXray14MultilabelClassification` | One disease versus multi-disease ChestXray14 targets |
| `cardiology_isAR_fn`, `cardiology_isBBBFB_fn`, `cardiology_isAD_fn`, `cardiology_isCD_fn`, `cardiology_isWA_fn` | Legacy callable cardiology tasks; do not assume a BaseTask schema |
| `MedicalTranscriptionsClassification`, `DeIDNERTask` | Specialty classification / clinical de-identification |
| `VariantClassificationClinVar`, `MutationPathogenicityPrediction` | ClinVar/COSMIC labels |
| `CancerSurvivalPrediction`, `CancerMutationBurden` | TCGA-PRAD outcomes |
| `BenchmarkEHRShot` | EHRShot benchmark labels |

SleepStagingSleepEDF 2.0.2 retains six labels W/N1/N2/N3/N4/REM. It does not silently
merge N3 and N4 into the common five-class convention. Declare any remapping and
validate EDF channels, sample rate, annotation boundaries and patient/night grouping.
Other dataset recipes in this table are source-verified inventories, not executed
clinical or signal experiments.

## Metrics

| Output mode | Example `metrics` / `monitor` names |
|---|---|
| Binary | `pr_auc`, `roc_auc`, `f1` |
| Multiclass | `accuracy`, `f1_macro`, `cohen_kappa` |
| Multilabel | `pr_auc_samples`, `jaccard_samples`, `f1_samples` |

A metric's averaging policy matters; sample-wise multilabel metrics are not the only
valid choice. Inspect rare/absent classes, label coverage and decision thresholds.
PR-AUC of 0.5 has different meaning at 1% and 50% prevalence. Set the monitor to an
actual validation score key and specify `monitor_criterion`.

## Custom tasks use events in 2.x

Illustrative MIMIC-III adapter below keeps the built-in feature extraction but
excludes samples whose future mortality flag is unknown. This solves only that
missing-label issue; it retains the built-in next-admission cohort and feature timing.

```python
from pyhealth.tasks import MortalityPredictionMIMIC3

class KnownNextVisitMortality(MortalityPredictionMIMIC3):
    task_name = "KnownNextVisitMortality"

    def __call__(self, patient):
        admissions = patient.get_events(event_type="admissions")
        known = {
            current.hadm_id
            for current, future in zip(admissions, admissions[1:])
            if future.hospital_expire_flag in (0, 1, "0", "1")
        }
        return [s for s in super().__call__(patient) if s["hadm_id"] in known]
```

For a new outcome, subclass `BaseTask`, declare input/output schemas, and implement
`__call__(patient)` returning dictionaries with patient/record IDs plus all schema
fields. `[]` excludes a patient. Use `get_events(event_type=..., start=..., end=...,
filters=[(...)])`; the 2.x `Patient` has no `visits` or `next_visit` API. Define lab
thresholds, units, missingness, observation time and censoring in the task itself.
Give changed task implementations new cache identities or fresh cache roots.

Sources: [tasks](https://pyhealth.readthedocs.io/en/latest/api/tasks.html),
[released package](https://pypi.org/project/pyhealth/2.0.2/).

````
