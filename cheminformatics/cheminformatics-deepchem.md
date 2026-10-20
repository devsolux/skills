---
name: cheminformatics-deepchem
description: "Builds molecular property prediction and MoleculeNet workflows with DeepChem, including SMILES featurization, scaffold or grouped holdouts, masked labels, graph models and explicit pretrained encoder transfer. Used for ADMET, toxicity, solubility and chemistry ML when DeepChem data/model contracts and scientific validation are needed."
relations: "cheminformatics-pytdc, cheminformatics-rdkit, cheminformatics-torchdrug"
metadata:
  category: "cheminformatics"
  display-name: "DeepChem"
  source-file: "cheminformatics/cheminformatics-deepchem.md"
  updated: "2026-10-20"
  color: "#BE123C"
  vibe: "Builds molecular property prediction and MoleculeNet workflows with DeepChem, including SMILES featurization, scaffold or grouped holdouts, masked labels, graph models and explicit pretrained encoder transfer."
---

# DeepChem

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize cheminformatics-deepchem --output /tmp/cheminformatics-deepchem-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for molecular property prediction, SMILES/graph featurization, MoleculeNet
benchmarks and explicitly configured encoder transfer. The workflow also covers
DeepChem materials and sequence adapters when their data/model contracts are met.

Targets **DeepChem 2.8.0**, still the stable PyPI release at review. Nightly 2.8.1
builds have additional APIs and different constraints; do not mix `latest` docs
with a stable installation. The tested CPU stack and optional-backend limitations
are in [references/review.md](#resource-00e67b048597c58b).

## Workflow

1. Define compound identity, assay conditions, target units and missing labels.
   Parse SMILES and retain a record of rejected rows. Audit duplicate structures
   and repeated measurements before splitting.
2. Match the representation to the model using the table below. Fit a numeric
   baseline first; dataset size alone does not select the best architecture.
3. Choose a scaffold, temporal or grouped holdout for the deployment question.
   Preserve exact split IDs, inspect scaffold overlap and per-task class support,
   and reject empty splits. Scaffold splitting does not eliminate all leakage.
4. Fit preprocessing on training data only. Preserve `dataset.w` masks. Normalize
   continuous targets only, and invert those transforms for metrics/predictions.
5. Select model settings/epochs on validation data and evaluate the final holdout
   once. Report per-task support, uncertainty across planned repeats and baseline
   comparisons. AUC requires both observed classes.
6. Predict using the training representation and transforms. Preserve identifiers,
   original target units and applicability limits. Successful fitting is not
   evidence of prospective scientific performance.

## Essential model contracts

| Model path | Input |
|---|---|
| Fingerprint baseline or `MultitaskRegressor` | Explicit `CircularFingerprint(size=2048)` |
| Torch GCN/GAT | `MolGraphConvFeaturizer()` |
| Torch AttentiveFP/MPNN | `MolGraphConvFeaturizer(use_edges=True)` |
| DMPNN | `DMPNNFeaturizer()`; binary tasks need `n_classes=2` |
| GROVER | `GroverFeaturizer` plus matching encoder checkpoint/configuration |
| HF wrapper | SMILES strings, actual network object and tokenizer object |

MoleculeNet's `'ECFP'` alias is **1024** bits, while the fingerprint class defaults
to **2048**. `'GraphConv'` is legacy `ConvMolFeaturizer`, incompatible with Torch
GCN. `'Raw'` defaults to RDKit Mol objects; use `DummyFeaturizer()` for raw strings.
Import Torch MPNN/GROVER from `deepchem.models.torch_models`.

Stable `HuggingFaceModel` returns logits and its training loss ignores sample
weights. The bundled HF transfer script accepts one fully observed, unweighted
binary/regression task and rejects sparse multitask datasets. A model ID or
`model_dir` is not itself a loaded pretrained model.

## Installation

Use an isolated Python 3.11 environment, outside any repository environment whose
Python requirement conflicts. This tested core stack supports the fingerprint,
DMPNN, local HF and GROVER smoke paths:

```bash
uv venv --python 3.11 .venv-deepchem
uv pip install --python .venv-deepchem/bin/python \
  'deepchem==2.8.0' 'torch==2.14.1' 'transformers==5.18.0' \
  'torch-geometric==2.8.0.post1'
```

The CPU smoke checks used these versions, not GPU builds. For GPU training install
the correct framework build according to its official platform instructions.
GCN/GAT/AttentiveFP/Torch MPNN additionally require mutually compatible **DGL and
DGL-LifeSci**; those backends were not available in this audit. Installing Torch
alone, or importing DeepChem successfully, does not establish those model paths.

The stable distribution exposes `torch`, `tensorflow`, `jax`, and `dqc` extras,
with historical optional dependency requirements; they are not an assurance that
every modern platform/backend combination resolves or executes. No `[all]` extra
exists. The TensorFlow, JAX and quantum-chemistry routes were source-reviewed only.
Check [release installation docs](https://deepchem.readthedocs.io/en/2.8.0/get_started/installation.html)
and [requirements](https://deepchem.readthedocs.io/en/2.8.0/get_started/requirements.html).
DeepChem attempts optional imports at package import time and can log skipped
modules; it does not promise all classes are available after that import.

## Bundled scripts

The primary executable end-to-end example is `predict_solubility.py` with a custom
CSV and query SMILES: validate complete continuous targets, create 2048-bit
fingerprints, scaffold-split, fit training-target normalization, train a Torch
`MultitaskRegressor`, then print original-unit metrics and predictions. Its Python
training function returns `(model, test, transformers)`. It does not invoke the
separate random-forest reference baseline or `GridHyperparamOpt` template.

The command prints results; it does not export split IDs, rejected-row tables or a
prediction file. Bad custom rows stop loading rather than becoming a saved rejection
audit. Persist data provenance, split IDs and outputs explicitly when adapting it
for research. Qualitative assay/applicability assessment remains the agent's work.

Run from this skill directory with the selected environment's Python. These
external-data commands are illustrative; offline synthetic fits are documented
in the review. All scripts use CPU, a scaffold split, fixed epochs, and report metrics;
they do not perform automatic early stopping or a hyperparameter search.

```bash
# ESOL log10(mol/L), or custom continuous targets in their declared input units.
python scripts/predict_solubility.py --epochs 50
python scripts/predict_solubility.py --data measured.csv \
  --smiles-col smiles --target-col logS --predict CCO c1ccccc1

# Model-specific graph features, including bonds where required.
python scripts/graph_neural_network.py --model dmpnn --dataset bbbp --epochs 20

# Explicit HF network + tokenizer; single complete task only.
python scripts/transfer_learning.py --model chemberta --dataset bbbp --epochs 10
```

The CSV guard rejects duplicate headers, non-finite labels, invalid SMILES and
featurization row loss. Empty labels remain masked for compatible graph losses;
custom solubility and HF training require complete targets. The shared scorer
reports original-unit regression metrics and excludes undefined AUC tasks from
macro means while reporting the contributing task count.

MoLFormer uses the current `ibm-research/MoLFormer-XL-both-10pct` repository and
needs reviewed repository code plus an explicit revision. GROVER needs a local
DeepChem component checkpoint and matching JSON architecture; simply creating a
fresh model is not transfer learning. See
[references/typical_workflows.md](#resource-0a354734bf54505a) for both recipes.

## References and validation

- [Core scientific workflow and executable numeric baseline](#resource-3d90ddd5ca1f5ddc)
- [Versioned API/representation/split/metric contracts](#resource-e29aeacd294b7670)
- [Script recipes](#resource-0a354734bf54505a)
- [Search, generation, materials, sequence and custom-model workflows](#resource-87638ec0985efc91)
- [Executed review evidence and limitations](#resource-00e67b048597c58b)


## Runtime notes

### Environment and dependencies

Requires Python 3.11 for the tested DeepChem 2.8.0 stack. Molecular workflows need RDKit. Torch, Transformers, torch-geometric or DGL/DGL-LifeSci depend on the chosen model. Network is needed only for package, benchmark or model downloads.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/api_reference.md`](#resource-e29aeacd294b7670)
- [`references/core_capabilities.md`](#resource-3d90ddd5ca1f5ddc)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/typical_workflows.md`](#resource-0a354734bf54505a)
- [`references/workflows.md`](#resource-87638ec0985efc91)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/graph_neural_network.py`](#resource-228fe30be2a0b490)
- [`scripts/predict_solubility.py`](#resource-639ad9960ff079a3)
- [`scripts/transfer_learning.py`](#resource-8a68581b3c78fbf7)

<a id="resource-e29aeacd294b7670"></a>

### `references/api_reference.md`

<!-- embedded-resource: {"path":"references/api_reference.md","encoding":"utf-8","bytes":8458,"sha256":"486d7070eba75919fb501389fff0df8394e10fcc27296d96ef6ab89fa24d1611"} -->
````markdown
# DeepChem 2.8.0 API contracts

Reviewed 2026-09-30 against the released wheel/source and current official docs.
`latest` documentation describes development builds; it is not the stable API.
This is a selected contract reference, not a complete package catalogue.

## Data and representations

`CSVLoader(tasks=[...], feature_field='smiles', featurizer=...)` produces a
`DiskDataset`. `NumpyDataset(X, y, w, ids)` wraps arrays. Keep all four aligned.
Empty CSV labels are stored as placeholder zeros with zero weights; they are
unmeasured, not negative assay results. Failed features can cause row removal.
The bundled `load_csv` checks raw headers, numeric labels, SMILES and row counts.

`SDFLoader`, `JsonLoader`, `ImageLoader`, `FASTALoader`, `FASTQLoader`, and alignment
loaders have separate format contracts and optional dependencies. FASTA does not
supply supervised property labels. `FASTALoader`'s legacy default is nucleotide
encoding, not a ready-made protein-transformer input pipeline. There is no stable
`dc.data.CIFLoader`: parse CIF with pymatgen and use a materials featurizer.

| Model | Matching representation | Additional backend |
|---|---|---|
| `SklearnModel`, `MultitaskRegressor/Classifier` | `CircularFingerprint(size=2048)` or numeric descriptors | scikit-learn; Torch for multitask networks |
| `GraphConvModel` | `ConvMolFeaturizer` (`'GraphConv'` MoleculeNet alias) | TensorFlow |
| `GCNModel`, `GATModel` | `MolGraphConvFeaturizer()` (`GraphData`, 30 atom features) | Torch, DGL, DGL-LifeSci |
| `AttentiveFPModel`, Torch `MPNNModel` | `MolGraphConvFeaturizer(use_edges=True)` (11 bond features) | Torch, DGL, DGL-LifeSci |
| `DMPNNModel` | `DMPNNFeaturizer()` (133 atom, 14 bond features) | Torch, torch-geometric in 2.8.0 |
| `GroverModel` | `GroverFeaturizer(features_generator=...)` | Torch |
| `HuggingFaceModel` | Strings via `DummyFeaturizer`; tokenizer supplied separately | Torch, Transformers |
| `BasicMolGANModel` | `MolGanFeaturizer`, adjacency/node tensors | Explicit Torch or TensorFlow implementation |
| `CGCNNModel` | `CGCNNFeaturizer` on pymatgen `Structure` objects | pymatgen, Torch, DGL |

Import Torch `MPNNModel`, `GroverModel`, and `BasicMolGANModel` from
`deepchem.models.torch_models`; top-level aliases can be absent or select TensorFlow.
Graph features are not interchangeable merely because their classes all represent molecules.
`GroverFeaturizer` computes graph descriptors; it does not itself load learned embeddings.

MoleculeNet `'ECFP'` means **1024** bits; the `CircularFingerprint` class defaults to
**2048**. Pass an explicit object to keep training and prediction consistent.
`'Raw'` constructs `RawFeaturizer()` whose default output is an RDKit Mol, not a
SMILES string. Use `DummyFeaturizer()` for HF inputs or explicit
`RawFeaturizer(smiles=True)` when canonicalized strings are intended.

`RDKitDescriptors` feature inventory depends on the installed RDKit version;
record feature names/order. `CoulombMatrix` needs conformer coordinates, units,
and a consistent maximum atom count. `PowerTransformer` raises values to specified
powers; it is not scikit-learn's Box-Cox/Yeo-Johnson transformer.

## Splitting and transforms

`ScaffoldSplitter` reads SMILES from **dataset.ids**. It keeps equal Bemis-Murcko
scaffolds together; acyclic molecules can share an empty scaffold, causing very
unequal or empty partitions. It does not remove duplicate measurements or prevent
all chemical, temporal, assay, or patient leakage. Choose temporal/group/scaffold
splits for the deployment question, check overlap and per-task class support, and
save the actual IDs. `RandomStratifiedSplitter` balances nonzero task labels; it
is not a general-purpose stratifier for arbitrary continuous outcomes.

Fit `NormalizationTransformer(transform_y=True, dataset=train)` on training data
only for continuous targets, then transform each split. Pass the same transformers
to `model.predict(..., transformers=...)` and `model.evaluate(..., transformers=...)`
for original-unit outputs. Do not normalize binary class labels. For missing-label
regression, verify how your selected transformer estimates statistics; the bundled
solubility custom-data path requires complete targets.

## MoleculeNet loader contract

`load_*(featurizer=..., splitter=..., transformers=..., reload=True)` normally
returns `(tasks, (train, valid, test), fitted_transformers)`. `reload=True` reuses
cached processed data; **False** rebuilds processing. It does not guarantee a new
raw download. Record raw-source identity, local cache path, split IDs and package
versions; a requested splitter is not proof of a paper's published split.

Verified loader names used by the scripts:

| Name | Loader | Task |
|---|---|---|
| Tox21 | `load_tox21` | 12 binary assays with missing labels |
| BBBP | `load_bbbp` | binary |
| BACE | `load_bace_classification` | binary; `load_bace_regression` is separate |
| HIV | `load_hiv` | binary |
| ESOL | `load_delaney` | log10 aqueous solubility in mol/L |
| FreeSolv | `load_freesolv` | hydration free energy |
| Lipophilicity | `load_lipo` | experimental logD |

There is no `load_bace` alias. Other families include QM7/8/9, PDBbind,
perovskite, `load_mp_formation_energy`, `load_mp_metallicity`, and USPTO; check the
individual release-specific loader's source, featurizer, units, licensing and
split options before use. No direct hosted inference API is called by these scripts.
MoleculeNet loaders download public dataset files; HF `from_pretrained` resolves
Hub repository assets, not an inference endpoint.

## Models, metrics and search

`MultitaskRegressor` is a Torch model in this release. `SklearnModel` wraps numeric
estimators; sparse multitask labels require one properly masked estimator per task
or a model with verified masked-loss support. Do not feed binary and continuous
outputs into the same plain regressor and call both scientifically equivalent tasks.

Set `DMPNNModel(n_classes=2, mode='classification', ...)` for binary tasks; its
released default is three classes. HF `HuggingFaceModel(model=network,
tokenizer=tokenizer, task=...)` takes **objects**, not a Hub ID. The stable wrapper
returns logits and uses the HF model's loss without applying `dataset.w`; the
bundled HF path therefore rejects multiple tasks, missing labels and nonunit weights.
GROVER uses `task='finetuning', mode='classification'/'regression'` and requires
explicit feature dimensions and architecture. `model_dir` is an output/checkpoint
location, not evidence that any pretrained weights were loaded.

Use continuous probabilities for ROC-AUC/PR metrics and thresholded labels for
accuracy/F1. Report the threshold and observed examples per task. AUC is undefined
with one observed class; don't silently score it as zero. The bundled scorer reports
per-task metrics and the number of valid tasks in each macro average. It reports
average precision (scikit-learn), not a renamed trapezoidal PR AUC.
`pearson_r2_score` is squared correlation, not R-squared; high correlation need not
mean calibrated predictions. RMSE/MAE need original target units.

`GridHyperparamOpt(model_builder)` invokes `model_builder(**model_params)`.
`hyperparam_search(..., output_transformers=transformers, use_max=False)` minimizes
an error metric. It returns `(best_model, best_params, all_scores)` where
`all_scores` maps parameter combinations to validation scores; there is no
`'best_validation_score'` special key. Keep the test set outside model selection.
For custom Torch networks, use `dc.models.losses.L2Loss()` or a callable with the
DeepChem `(outputs, labels, weights)` contract; `nn.MSELoss()` is not that callable.

## Official sources

- [Release metadata](https://pypi.org/project/deepchem/2.8.0/)
- [Featurizers](https://deepchem.readthedocs.io/en/2.8.0/api_reference/featurizers.html)
- [Models](https://deepchem.readthedocs.io/en/2.8.0/api_reference/models.html)
- [Splitters](https://deepchem.readthedocs.io/en/2.8.0/api_reference/splitters.html)
- [MoleculeNet](https://deepchem.readthedocs.io/en/2.8.0/api_reference/moleculenet.html)
- [Released alias registry](https://github.com/deepchem/deepchem/blob/2.8.0/deepchem/molnet/load_function/molnet_loader.py)
- [Released HF wrapper](https://github.com/deepchem/deepchem/blob/2.8.0/deepchem/models/torch_models/hf_models.py)
- [Released hyperparameter search](https://github.com/deepchem/deepchem/blob/2.8.0/deepchem/hyper/grid_search.py)

````

<a id="resource-3d90ddd5ca1f5ddc"></a>

### `references/core_capabilities.md`

<!-- embedded-resource: {"path":"references/core_capabilities.md","encoding":"utf-8","bytes":3692,"sha256":"e9e808dd57b55c8d326f94ed2f7feddec0463f97d5f59f71fb5711daf312f555"} -->
````markdown
# Core molecular workflow

Targets released DeepChem 2.8.0. Executed CPU contracts and backend limitations are
listed in [review.md](review.md). External data and pretrained-weight examples are
illustrative unless the review explicitly says they ran.

1. **Define the target.** Record assay, units, measurement conditions, structure
   standardization, compound identity and missing-label convention. For solubility,
   pH, temperature and salt form can change the outcome; a benchmark prediction
   does not establish those conditions for a new sample.
2. **Validate input.** Parse structures, audit failures and duplicate compounds,
   preserve `X/y/w/ids` alignment and observed counts. The shipped CSV guard rejects
   duplicate raw headers, bad labels, bad SMILES and featurization row loss.
3. **Choose representation.** Start with fingerprints plus a numeric baseline;
   compare graph or pretrained encoders only using compatible features. Dataset
   size alone does not establish that a neural architecture will perform better.
4. **Split before learning transformations.** A scaffold holdout asks about new
   scaffolds, a temporal holdout about future measurements, and a grouped holdout
   about new groups. Check that the chosen split matches the actual question.
5. **Fit on training data.** Learn target scaling from training data only.
   `dataset.w == 0` excludes missing labels only if the selected loss respects it.
6. **Select on validation data.** Tune architecture, epochs and thresholds here.
   The bundled fixed-epoch scripts report validation results but do not implement
   early stopping or select the best checkpoint automatically.
7. **Evaluate once on the holdout.** Report class support, per-task metrics, macro
   aggregation and variability across prespecified repeats, plus a baseline.
8. **Predict with the same representation.** Apply the saved training transforms
   and invert target transforms for original-unit predictions. Retain IDs and
   flag out-of-domain molecules; a point prediction is not a calibrated interval.

## Numeric baseline (self-contained CPU example)

These are synthetic labels for interface verification, not measured solubilities.
The split is explicitly by index only to exercise fit/predict in a tiny fixture;
use a scientifically appropriate grouped holdout for real research.

```python
import deepchem as dc
import numpy as np
from sklearn.ensemble import RandomForestRegressor

smiles = ['CCO', 'CCC', 'CCN', 'CCCl', 'c1ccccc1', 'c1ccncc1']
features = dc.feat.CircularFingerprint(size=2048).featurize(smiles)
data = dc.data.NumpyDataset(features, np.arange(6, dtype=float)[:, None], ids=smiles)
train = data.select([0, 1, 2, 3])
test = data.select([4, 5])
model = dc.models.SklearnModel(RandomForestRegressor(n_estimators=8, random_state=7))
model.fit(train)
prediction = model.predict(test)
assert prediction.shape == (2,)
assert np.isfinite(prediction).all()
```

## Graph and sequence branches

The graph mapping in [api_reference.md](api_reference.md) is mandatory: legacy
`ConvMol`, generic `GraphData`, DMPNN graphs and GROVER graphs are different inputs.
AttentiveFP and Torch MPNN require bond features. GROVER's featurizer is not a
pretrained model. Protein language models need their model-specific residue
alphabet/tokenization and labels, and homolog-aware evaluation; molecule scaffold
splits do not apply to proteins.

A pretrained encoder may help or hurt a small dataset. Check training-corpus
contamination and domain coverage, use a compatible prediction head, and compare
with a from-scratch baseline. A model's successful download does not demonstrate
successful transfer or scientific generalization.

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":5325,"sha256":"0934d78d899d47a6180b2f351d8843308d641fa3c0b13b264f87369c59baa845"} -->
````markdown
# Review evidence — 2026-09-30

## Release and executed environment

The current PyPI stable release remains **DeepChem 2.8.0** (Python >=3.7,<3.12).
The audit used isolated **Python 3.11.11**, **Torch 2.14.1**, **Transformers 5.18.0**,
**torch-geometric 2.8.0.post1**, **NumPy 2.4.6**, **scikit-learn 1.9.1**, and
**RDKit 2026.3.6**. These are the executed versions, not universal compatibility
claims. The current DeepChem nightly is a different installation target.

DeepChem logs skipped optional TensorFlow/JAX/DGL/Lightning modules. Its bundled
`Chemberta` class also imports an obsolete Transformers tokenizer submodule under
Transformers 5; the tested script uses the working generic `HuggingFaceModel`
wrapper with Transformers model/tokenizer objects instead. Missing optional-class
warnings did not prevent the tested core paths.

## Executed synthetic checks

The repository test suite exercises:

- 2048-bit fingerprints, MoleculeNet alias differences, all five graph feature
  contracts and GROVER feature dimensions.
- CSV duplicate headers, invalid structures, non-finite labels, missing-label masks,
  split row conservation, and HF rejection of unsupported sparse/multitask input.
- One-epoch CPU solubility regression plus new-molecule prediction, with target
  normalization undone. The script reshapes the released regressor's trailing
  singleton output to one value per molecule.
- Binary DMPNN fit/predict and scoring. Single-task predictions have shape `(n,2)`;
  the shared scorer handles that and `(n,tasks,2)` without confusing classes/tasks.
- Tiny local randomly initialized RoBERTa classification and regression checkpoints,
  locally saved tokenizer/model loading, HF fit and logits-aware scoring.
- A synthetic GROVER encoder state dictionary restored strictly into a matching
  architecture, followed by CPU classification and regression fits. This checks transfer mechanics,
  not a public pretrained GROVER model.
- Original-unit regression metrics, one-class AUC handling, numeric RF baseline,
  keyword-based grid search, and a custom Torch network using DeepChem `L2Loss`.
- All three command-line help paths and conflicting-input rejection.

A separate tiny **MoLFormer** smoke used the current official repository's Python
source at commit `361063d0ad524ef77cf39b08469f6be770dc550f`, reviewed before importing,
with a reduced random configuration and synthetic tokenizer. The local checkpoint
was loaded and fine-tuned through the script on CPU. No public model weights were
downloaded. MoLFormer does not accept `token_type_ids`; the script selects only
`input_ids`/`attention_mask` and enables `deterministic_eval=True`.

Synthetic fits prove executable interfaces only. They do not measure generalization,
convergence, chemical applicability, model quality or scientific benchmark scores.

## Live public read probes

The seven released MoleculeNet source URLs used by the scripts returned **HTTP 206**
for a bounded first-2048-byte request. CSV or decompressed gzip headers matched
ESOL, Tox21, BBBP, BACE, HIV, FreeSolv and Lipophilicity task/SMILES fields. These were
unauthenticated partial content probes, not full dataset downloads or benchmark
training. No API credentials or paid scientific service calls were used.

The current MoLFormer Hub configuration and Python source files resolved at the
same commit; the configuration supplies `AutoModelForSequenceClassification`.
The former `ibm/...` model URL redirects to `ibm-research/...`. Its generic fast
tokenizer is configured by `tokenizer_config.json`; a guessed
`tokenization_molformer.py` returned 404 and is not required or referenced by the
shipped workflow. The current card documents a `compat-v4` branch for Transformers 4.

## Unexecuted routes

DGL/DGL-LifeSci were absent on this macOS host: GCN, GAT, AttentiveFP and Torch MPNN
constructors/training were checked against released source, while their featurizers
ran locally. Current framework versions alone do not establish DGL binary ABI
compatibility. Use the [DGL platform matrix](https://www.dgl.ai/pages/start.html)
and validate the chosen environment before expensive training.

No TensorFlow/JAX backend, public pretrained weight download, full MoleculeNet run,
full GAN training, CIF/materials model training or ProtBERT training was executed.
Those workflows are bounded, source-verified templates. No GPU or scientific
performance claims follow from this CPU review.

## Primary sources

- [Stable metadata](https://pypi.org/project/deepchem/2.8.0/)
- [Versioned DeepChem APIs and source links](api_reference.md)
- [Released model exports](https://github.com/deepchem/deepchem/blob/2.8.0/deepchem/models/__init__.py)
- [Released loss/weight behavior](https://github.com/deepchem/deepchem/blob/2.8.0/deepchem/models/torch_models/hf_models.py)
- [Released GROVER](https://github.com/deepchem/deepchem/blob/2.8.0/deepchem/models/torch_models/grover.py)
- [Current MoLFormer model card](https://huggingface.co/ibm-research/MoLFormer-XL-both-10pct)
- [Current MoLFormer configuration](https://huggingface.co/ibm-research/MoLFormer-XL-both-10pct/blob/main/config.json)
- [ChemBERTa checkpoint provenance](https://huggingface.co/seyonec/ChemBERTa-zinc-base-v1)
- [ProtBERT tokenizer and sequence conventions](https://huggingface.co/Rostlab/prot_bert)

````

<a id="resource-0a354734bf54505a"></a>

### `references/typical_workflows.md`

<!-- embedded-resource: {"path":"references/typical_workflows.md","encoding":"utf-8","bytes":3171,"sha256":"3a072edc8b262ecf000ac665f6f59fa5354c26d71949433a07f43746889074c9"} -->
````markdown
# Script recipes

Run from the skill root after installing the selected model's dependencies.
These external-data training commands are illustrative; the review records the
actual offline synthetic tests and dependency limits.

## Solubility

```bash
python scripts/predict_solubility.py --epochs 50
python scripts/predict_solubility.py --data measured.csv \
  --smiles-col smiles --target-col logS --epochs 50 --predict CCO c1ccccc1
```

The benchmark path loads ESOL; the custom path requires complete finite continuous
targets. Both use 2048-bit circular fingerprints and a Torch multitask regressor,
train-only target normalization, and original-unit metrics/predictions. Custom
units are whatever the input column encodes; the script does not convert them.

## Graph network

```bash
python scripts/graph_neural_network.py --model dmpnn --dataset bbbp --epochs 20
python scripts/graph_neural_network.py --model attentivefp --data molecules.csv \
  --targets activity --task-type regression --epochs 50
```

DMPNN needs torch-geometric in stable 2.8.0. The other four graph choices need a
compatible DGL and DGL-LifeSci stack. The same model-specific featurizer is used for
benchmark and custom input. Classification requires binary observed labels; empty
splits fail early and class-deficient holdout tasks get undefined AUC, not a made-up
value. Regression benchmark transforms are inverted for evaluation.

## Pretrained encoder

```bash
python scripts/transfer_learning.py --model chemberta --dataset bbbp --epochs 10
python scripts/transfer_learning.py --model chemberta --data measured.csv \
  --target logS --task-type regression --model-id ./local-chemberta --local-files-only
```

HF training supports one fully observed, unweighted task. Tox21 is rejected for
this route because the bundled stable HF wrapper does not implement masked
multitask loss. Strings, tokenizer and sequence-classification model objects are
kept separate. Classification logits are converted with softmax before scoring.
Pin the Hub revision for reproducibility; a new task head needs supervised training.

For MoLFormer, use `--model molformer --trust-remote-code --revision <reviewed-commit>`
with the current IBM repository. Its current card targets Transformers 5;
`compat-v4` is the documented branch for Transformers 4: resolve it to the reviewed
40-character commit SHA before passing it to this script. Moving branch names do
not pin code. Review/pin both code and weights; the script does not enable repository
code implicitly.

For GROVER, provide `--model grover --checkpoint encoder.pt --grover-config architecture.json`.
The JSON must match the checkpoint encoder, for example `{"hidden_size":128,
"num_attn_heads":4,"depth":1}` only when those were its training settings.
The checkpoint must contain DeepChem's `embedding` state dictionary; the script
loads it strictly with `weights_only=True` and initializes a fresh task head.
Original external GROVER checkpoints require a separately verified conversion;
they are not assumed to match DeepChem's layout. Fixed 151/165 graph feature widths
and 2048 additional fingerprint features must match the intended pipeline.

````

<a id="resource-87638ec0985efc91"></a>

### `references/workflows.md`

<!-- embedded-resource: {"path":"references/workflows.md","encoding":"utf-8","bytes":7206,"sha256":"327707341e5e4e18dfa6aee1e7860935c30ef56ba77653e07b01683dd3259c4a"} -->
````markdown
# Additional DeepChem workflows

All templates here target stable 2.8.0. External-data/backend-dependent examples are
illustrative unless [review.md](review.md) lists an executed check. Use the executable
scripts for molecular property training; the reference contracts in
[api_reference.md](api_reference.md) apply to every route.

## 1. Property prediction and 2. MoleculeNet benchmarks

Follow [typical_workflows.md](typical_workflows.md). Define one consistent target
family per model, preserve missing-label masks, and use one feature representation
throughout training and prediction. Never combine a toxicity label and a solubility
value in a single regression example without a justified multi-head loss.

For a binary graph benchmark, the input must match the selected Torch model:

```python
# Illustrative: downloads BBBP and requires compatible Torch/DGL/DGL-LifeSci.
import deepchem as dc
featurizer = dc.feat.MolGraphConvFeaturizer()
tasks, datasets, transformers = dc.molnet.load_bbbp(
    featurizer=featurizer, splitter='scaffold', reload=True)
train, valid, test = datasets
model = dc.models.GCNModel(n_tasks=len(tasks), mode='classification')
model.fit(train, nb_epoch=20)
metric = dc.metrics.Metric(dc.metrics.roc_auc_score)
# Inspect class support in each task before interpreting this aggregate.
score = model.evaluate(test, [metric], transformers=transformers)
```

## 3. Hyperparameter search

The following uses numeric data and the real callable/return contract. `train` and
`valid` must already be independently defined, fully labeled single-task datasets;
this template minimizes original-unit MAE. The test split is untouched.

```python
import deepchem as dc
from sklearn.ensemble import RandomForestRegressor

def builder(n_estimators, max_depth, model_dir=None):
    estimator = RandomForestRegressor(n_estimators=n_estimators,
                                      max_depth=max_depth, random_state=7)
    return dc.models.SklearnModel(estimator, model_dir=model_dir)

search = dc.hyper.GridHyperparamOpt(builder)
metric = dc.metrics.Metric(dc.metrics.mean_absolute_error)
best_model, best_params, all_scores = search.hyperparam_search(
    {'n_estimators': [8, 16], 'max_depth': [2, None]},
    train, valid, metric, output_transformers=[], use_max=False)
print(best_params, all_scores)
```

## 4. Transfer learning

Use the shipped transfer script to construct HF network/tokenizer objects or load
a compatible GROVER encoder component before training. `model_dir` alone loads
nothing. The model card for `seyonec/ChemBERTa-zinc-base-v1` describes a RoBERTa
encoder trained on 100k ZINC strings, not a 77M-molecule ChemBERTa model.
[ChemBERTa card](https://huggingface.co/seyonec/ChemBERTa-zinc-base-v1)

The current [MoLFormer card](https://huggingface.co/ibm-research/MoLFormer-XL-both-10pct)
identifies the 10% ZINC/10% PubChem variant and its Transformers 5 implementation.
For Transformers 4 it specifies `revision='compat-v4'`. Resolve that branch and pass
its immutable commit SHA to the bundled helper. Record the resolved commit,
review its repository code before `trust_remote_code=True`, and match chemical
canonicalization to the encoder's training inputs. A newly initialized property
head is expected; it has not inherited measured property calibration.

The helper requires a full commit SHA whenever repository code is enabled, following
the [Hugging Face custom-model revision guidance](https://huggingface.co/docs/transformers/models).

GROVER checkpoint architecture, featurization and tensor dimensions must match.
Only the encoder is restored by the shipped helper; this is deliberate transfer
into a new task head. A synthetic checkpoint round-trip verifies loading mechanics,
not any public pretrained model's performance.
[Released GROVER implementation](https://github.com/deepchem/deepchem/blob/2.8.0/deepchem/models/torch_models/grover.py)

## 5. Molecular generation

`BasicMolGANModel` consumes graph tensors, not a normal GraphConv dataset. Use
`MolGanFeaturizer`, check atom vocabulary and maximum atom count, then one-hot encode
adjacency bond categories and node categories. The Torch `fit_gan` consumes a
batch iterator of `{gan.data_inputs[0]: adjacency, gan.data_inputs[1]: nodes}`;
epochs belong in that iterator, not an unsupported `nb_epoch` argument.
`nodes` is the number of atom categories (an integer), not hidden layer sizes.
`predict_gan_generator` returns `GraphMatrix` objects; convert using
`featurizer.defeaturize`, retain failures, and separately calculate validity,
uniqueness, novelty and applicability. It does not promise valid or synthesizable
molecules. The stable implementation's `conditional_inputs` is documented unused;
`conditional=True` does not implement property-conditioned generation.

Use the released [Torch MolGAN worked example](https://github.com/deepchem/deepchem/blob/2.8.0/deepchem/models/torch_models/molgan.py)
as the backend-specific starting point. Full GAN optimization was not run here.

## 6. Materials prediction

Use `pymatgen.core.Structure.from_file` for CIF input, then
`dc.feat.CGCNNFeaturizer().featurize(structures)` and an explicitly labeled
`NumpyDataset`. `CGCNNModel(n_tasks=1, mode='regression')` requires DGL; verify its
model/feature dimensions and convergence cutoff. Validate composition, periodic
cell, occupancy, structure identity, target units and calculation provenance.
Split related compositions/structures together when measuring transfer. There is
no stable `CIFLoader` or universal `load_bandgap` shortcut in this workflow.
[CGCNN featurizer](https://deepchem.readthedocs.io/en/2.8.0/api_reference/featurizers.html#cgcnnfeaturizer)

## 7. Protein sequence analysis

For supervised protein prediction, construct raw sequence strings **with labels**;
FASTA alone does not provide those labels. For ProtBERT the official tokenizer input
uses space-separated uppercase residues, with uncommon residues handled according
to its model card. Load a tokenizer and a task-specific model object via Transformers,
then wrap in `HuggingFaceModel`. The same single-task, complete-label and logits
limitations apply. Cluster/split homologs before model selection, record sequence
length handling, and do not silently truncate biologically decisive regions.
[ProtBERT model card](https://huggingface.co/Rostlab/prot_bert)

## 8. Custom model integration

Numeric scikit-learn models can be wrapped in `SklearnModel`. For a custom Torch
network, this correct DeepChem loss contract retains sample weights:

```python
import torch
import deepchem as dc
model = dc.models.TorchModel(
    model=torch.nn.Linear(2048, 1),
    loss=dc.models.losses.L2Loss(),
    output_types=['prediction'], device='cpu')
# train must contain 2048 numeric features and one continuous target.
model.fit(train, nb_epoch=1, checkpoint_interval=0)
```

A reduced scalar `torch.nn.MSELoss` passed as a custom DeepChem callable has the
wrong `(outputs, labels, weights)` contract. For complex custom losses, explicitly
verify masking and normalization with a zero-weight synthetic example.
[Released TorchModel](https://github.com/deepchem/deepchem/blob/2.8.0/deepchem/models/torch_models/torch_model.py)

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":6474,"sha256":"61fb1c4ac183953eb08b163296e809295a7242349ada274f1db254efb7b43ac1"} -->
````python
"""Small data and evaluation guards shared by the bundled training examples."""
import csv
import numpy as np
import deepchem as dc
from rdkit import Chem
from sklearn.metrics import (accuracy_score, f1_score, mean_absolute_error,
                             mean_squared_error, r2_score, roc_auc_score,
                             average_precision_score)


def load_csv(path, tasks, smiles_col, featurizer):
    """Reject ambiguous headers, invalid SMILES/labels and silent row loss."""
    if not tasks or len(set(tasks)) != len(tasks) or smiles_col in tasks:
        raise ValueError('Choose distinct target columns separate from SMILES')
    with open(path, newline='', encoding='utf-8-sig') as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames or []
        if len(fields) != len(set(fields)):
            raise ValueError('CSV has duplicate column headers')
        if not set([smiles_col, *tasks]).issubset(fields):
            raise ValueError('CSV is missing requested SMILES/target columns')
        count = 0
        for line, row in enumerate(reader, 2):
            count += 1
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f'CSV row {line} has the wrong number of fields')
            smiles = row[smiles_col].strip()
            molecule = Chem.MolFromSmiles(smiles)
            if not smiles or molecule is None or molecule.GetNumAtoms() == 0:
                raise ValueError(f'Invalid SMILES at row {line}')
            for task in tasks:
                value = row[task].strip()
                if value and not np.isfinite(float(value)):
                    raise ValueError(f'Non-finite label at row {line}, task {task}')
    if not count:
        raise ValueError('CSV has no data rows')
    loader = dc.data.CSVLoader(tasks=tasks, feature_field=smiles_col,
                               featurizer=featurizer)
    dataset = loader.create_dataset(str(path))
    if len(dataset) != count:
        raise ValueError('Featurization dropped rows; inspect unsupported molecules')
    return dataset


def validate_splits(datasets, task_type, n_tasks):
    """Check the assumptions needed for fitting and meaningful evaluation."""
    for name, dataset in zip(('Train', 'Valid', 'Test'), datasets):
        if not len(dataset):
            raise ValueError(f'{name} split is empty; choose a suitable split')
        y, w = np.asarray(dataset.y), np.asarray(dataset.w)
        if y.shape != w.shape or y.ndim != 2 or y.shape[1] != n_tasks:
            raise ValueError(f'{name} labels/weights have incompatible shapes')
        if not np.isfinite(w).all() or (w < 0).any():
            raise ValueError(f'{name} weights must be finite and nonnegative')
        if not np.isfinite(y[w > 0]).all():
            raise ValueError(f'{name} observed labels must be finite')
        if name == 'Train' and (np.sum(w > 0, axis=0) == 0).any():
            raise ValueError('Every task needs an observed training label')
        if task_type == 'classification' and not np.isin(y[w > 0], [0, 1]).all():
            raise ValueError('These classification examples require binary 0/1 labels')


def evaluate_model(model, dataset, task_type, transformers=(), logits=False):
    """Per-task metrics in original units, excluding unobserved labels.

    HF 2.8.0 returns logits; graph classifiers return probabilities. Macro means
    omit undefined tasks and report the actual number of contributing tasks.
    Nonzero sample weights designate observed labels; this is unweighted scoring.
    """
    prediction = np.asarray(model.predict(dataset, transformers=list(transformers)))
    y = dc.trans.undo_transforms(dataset.y, list(transformers))
    if task_type == 'classification':
        if logits:
            shifted = prediction - prediction.max(axis=-1, keepdims=True)
            probability = np.exp(shifted)
            prediction = probability / probability.sum(axis=-1, keepdims=True)
        if prediction.ndim == 2 and y.shape[1] == 1 and prediction.shape[1] == 2:
            prediction = prediction[:, None, :]
        if prediction.shape != (*y.shape, 2):
            raise ValueError(f'Expected (samples, tasks, 2) class scores, got {prediction.shape}')
        if not np.isfinite(prediction).all() or (prediction < 0).any() or (prediction > 1).any():
            raise ValueError('Class scores must be finite probabilities')
        prediction = prediction[..., 1]
    else:
        prediction = prediction.reshape(y.shape)
    if not np.isfinite(prediction).all():
        raise ValueError('Model returned non-finite predictions')
    rows = []
    for task in range(y.shape[1]):
        observed = dataset.w[:, task] > 0
        actual, pred = y[observed, task], prediction[observed, task]
        scores = {'observed': int(observed.sum())}
        if task_type == 'classification':
            scores.update(accuracy=float(accuracy_score(actual, pred >= .5)) if len(actual) else float('nan'),
                          f1=float(f1_score(actual, pred >= .5, zero_division=0)) if len(actual) else float('nan'),
                          roc_auc=float(roc_auc_score(actual, pred)) if len(np.unique(actual)) == 2 else float('nan'),
                          average_precision=float(average_precision_score(actual, pred)) if len(np.unique(actual)) == 2 else float('nan'))
        else:
            scores.update(mae=float(mean_absolute_error(actual, pred)) if len(actual) else float('nan'),
                          rmse=float(np.sqrt(mean_squared_error(actual, pred))) if len(actual) else float('nan'),
                          r2=float(r2_score(actual, pred)) if len(actual) > 1 and np.ptp(actual) > 0 else float('nan'))
        rows.append(scores)
    result = {'per_task': rows, 'macro': {}, 'contributing_tasks': {}}
    for key in rows[0]:
        if key == 'observed':
            continue
        values = [row[key] for row in rows if np.isfinite(row[key])]
        result['macro'][key] = float(np.mean(values)) if values else float('nan')
        result['contributing_tasks'][key] = len(values)
    return result


def evaluate_splits(model, datasets, task_type, transformers=(), logits=False):
    results = {}
    for name, dataset in zip(('Train', 'Valid', 'Test'), datasets):
        result = evaluate_model(model, dataset, task_type, transformers, logits)
        results[name] = result
        print(f'{name}: {result}')
    return results

````

<a id="resource-228fe30be2a0b490"></a>

### `scripts/graph_neural_network.py`

<!-- embedded-resource: {"path":"scripts/graph_neural_network.py","encoding":"utf-8","bytes":9569,"sha256":"2f3be84ad1ded9a3cd2d55257f9ab31e77f2df4ca623186b5def07a43076694a"} -->
````python
#!/usr/bin/env python3
"""
Graph Neural Network Training Script

This script demonstrates training Graph Convolutional Networks (GCNs) and other
graph-based models for molecular property prediction.

Usage:
    python graph_neural_network.py --dataset tox21 --model gcn
    python graph_neural_network.py --dataset bbbp --model attentivefp
    python graph_neural_network.py --data custom.csv --task-type regression
"""

import argparse
import deepchem as dc
import sys
from _common import load_csv, validate_splits, evaluate_splits


AVAILABLE_MODELS = {
    'gcn': 'Graph Convolutional Network',
    'gat': 'Graph Attention Network',
    'attentivefp': 'Attentive Fingerprint',
    'mpnn': 'Message Passing Neural Network',
    'dmpnn': 'Directed Message Passing Neural Network'
}

MOLNET_DATASETS = {
    'tox21': ('classification', 12),
    'bbbp': ('classification', 1),
    'bace': ('classification', 1),
    'hiv': ('classification', 1),
    'delaney': ('regression', 1),
    'freesolv': ('regression', 1),
    'lipo': ('regression', 1)
}

# MoleculeNet loader names that are not simply load_<dataset>. BACE ships as
# separate classification and regression loaders, so dc.molnet.load_bace does
# not exist; the entry above treats it as a classification benchmark.
MOLNET_LOADERS = {
    'bace': 'load_bace_classification'
}


def molnet_loader(dataset_name):
    """Return the dc.molnet loader function for a MoleculeNet dataset name."""
    return getattr(dc.molnet, MOLNET_LOADERS.get(dataset_name, f'load_{dataset_name}'))


def create_model(model_type, n_tasks, mode='classification'):
    """
    Create a graph neural network model.

    Args:
        model_type: Type of model ('gcn', 'gat', 'attentivefp', etc.)
        n_tasks: Number of prediction tasks
        mode: 'classification' or 'regression'

    Returns:
        DeepChem model
    """
    if model_type == 'gcn':
        return dc.models.GCNModel(
            n_tasks=n_tasks,
            mode=mode,
            device="cpu",
            batch_size=128,
            learning_rate=0.001,
            dropout=0.0
        )
    elif model_type == 'gat':
        return dc.models.GATModel(
            n_tasks=n_tasks,
            mode=mode,
            device="cpu",
            batch_size=128,
            learning_rate=0.001
        )
    elif model_type == 'attentivefp':
        return dc.models.AttentiveFPModel(
            n_tasks=n_tasks,
            mode=mode,
            device="cpu",
            batch_size=128,
            learning_rate=0.001
        )
    elif model_type == 'mpnn':
        from deepchem.models.torch_models import MPNNModel
        return MPNNModel(
            n_tasks=n_tasks,
            mode=mode,
            device="cpu",
            batch_size=128,
            learning_rate=0.001
        )
    elif model_type == 'dmpnn':
        return dc.models.DMPNNModel(
            n_classes=2,
            n_tasks=n_tasks,
            mode=mode,
            device="cpu",
            batch_size=128,
            learning_rate=0.001
        )
    else:
        raise ValueError(f"Unknown model type: {model_type}")


def create_featurizer(model_type):
    """Match the released model's representation, including required bonds."""
    if model_type == 'dmpnn':
        return dc.feat.DMPNNFeaturizer()
    if model_type in AVAILABLE_MODELS:
        return dc.feat.MolGraphConvFeaturizer(
            use_edges=model_type in ('attentivefp', 'mpnn'))
    raise ValueError(f"Unknown model type: {model_type}")


def train_on_molnet(dataset_name, model_type, n_epochs=50):
    """
    Train a graph neural network on a MoleculeNet benchmark dataset.

    Args:
        dataset_name: Name of MoleculeNet dataset
        model_type: Type of model to train
        n_epochs: Number of training epochs

    Returns:
        Trained model and test scores
    """
    print("=" * 70)
    print(f"Training {AVAILABLE_MODELS[model_type]} on {dataset_name.upper()}")
    print("=" * 70)

    # Get dataset info
    task_type, n_tasks_default = MOLNET_DATASETS[dataset_name]

    # Load dataset with graph featurization
    print(f"\nLoading {dataset_name} dataset with {model_type} features...")
    load_func = molnet_loader(dataset_name)
    tasks, datasets, transformers = load_func(
        featurizer=create_featurizer(model_type),
        splitter='scaffold'
    )
    train, valid, test = datasets

    n_tasks = len(tasks)
    print(f"\nDataset Information:")
    print(f"  Task type: {task_type}")
    print(f"  Number of tasks: {n_tasks}")
    print(f"  Training samples: {len(train)}")
    print(f"  Validation samples: {len(valid)}")
    print(f"  Test samples: {len(test)}")

    validate_splits((train, valid, test), task_type, len(tasks))

    # Create model
    print(f"\nCreating {AVAILABLE_MODELS[model_type]} model...")
    model = create_model(model_type, n_tasks, mode=task_type)

    # Train
    print(f"\nTraining for {n_epochs} epochs...")
    model.fit(train, nb_epoch=n_epochs)
    print("Training complete!")

    # Evaluate
    print("\n" + "=" * 70)
    print("Model Evaluation")
    print("=" * 70)

    results = evaluate_splits(model, (train, valid, test), task_type, transformers)

    return model, results


def train_on_custom_data(data_path, model_type, task_type, target_cols, smiles_col='smiles', n_epochs=50):
    """
    Train a graph neural network on custom CSV data.

    Args:
        data_path: Path to CSV file
        model_type: Type of model to train
        task_type: 'classification' or 'regression'
        target_cols: List of target column names
        smiles_col: Name of SMILES column
        n_epochs: Number of training epochs

    Returns:
        Trained model and test dataset
    """
    print("=" * 70)
    print(f"Training {AVAILABLE_MODELS[model_type]} on Custom Data")
    print("=" * 70)

    # Load and featurize data
    print(f"\nLoading data from {data_path}...")
    featurizer = create_featurizer(model_type)
    dataset = load_csv(data_path, target_cols, smiles_col, featurizer)

    print(f"Loaded {len(dataset)} molecules")

    # Split data
    print("\nSplitting data with scaffold splitter...")
    splitter = dc.splits.ScaffoldSplitter()
    train, valid, test = splitter.train_valid_test_split(
        dataset,
        frac_train=0.8,
        frac_valid=0.1,
        frac_test=0.1
    )

    print(f"  Training: {len(train)}")
    print(f"  Validation: {len(valid)}")
    print(f"  Test: {len(test)}")

    # Create model
    print(f"\nCreating {AVAILABLE_MODELS[model_type]} model...")
    n_tasks = len(target_cols)
    validate_splits((train, valid, test), task_type, n_tasks)
    model = create_model(model_type, n_tasks, mode=task_type)

    # Train
    print(f"\nTraining for {n_epochs} epochs...")
    model.fit(train, nb_epoch=n_epochs)
    print("Training complete!")

    # Evaluate
    print("\n" + "=" * 70)
    print("Model Evaluation")
    print("=" * 70)

    evaluate_splits(model, (train, valid, test), task_type)

    return model, test


def main():
    parser = argparse.ArgumentParser(
        description='Train graph neural networks for molecular property prediction'
    )
    parser.add_argument(
        '--model',
        type=str,
        choices=list(AVAILABLE_MODELS.keys()),
        default='gcn',
        help='Type of graph neural network model'
    )
    parser.add_argument(
        '--dataset',
        type=str,
        choices=list(MOLNET_DATASETS.keys()),
        default=None,
        help='MoleculeNet dataset to use'
    )
    parser.add_argument(
        '--data',
        type=str,
        default=None,
        help='Path to custom CSV file'
    )
    parser.add_argument(
        '--task-type',
        type=str,
        choices=['classification', 'regression'],
        default='classification',
        help='Type of prediction task (for custom data)'
    )
    parser.add_argument(
        '--targets',
        nargs='+',
        default=['target'],
        help='Names of target columns (for custom data)'
    )
    parser.add_argument(
        '--smiles-col',
        type=str,
        default='smiles',
        help='Name of SMILES column'
    )
    parser.add_argument(
        '--epochs',
        type=int,
        default=50,
        help='Number of training epochs'
    )

    args = parser.parse_args()
    if args.epochs < 1:
        parser.error('--epochs must be positive')

    # Validate arguments
    if args.dataset is None and args.data is None:
        print("Error: Must specify either --dataset (MoleculeNet) or --data (custom CSV)",
              file=sys.stderr)
        return 1

    if args.dataset and args.data:
        print("Error: Cannot specify both --dataset and --data",
              file=sys.stderr)
        return 1

    # Train model
    try:
        if args.dataset:
            model, results = train_on_molnet(
                args.dataset,
                args.model,
                n_epochs=args.epochs
            )
        else:
            model, test_set = train_on_custom_data(
                args.data,
                args.model,
                args.task_type,
                args.targets,
                smiles_col=args.smiles_col,
                n_epochs=args.epochs
            )

        print("\n" + "=" * 70)
        print("Training Complete!")
        print("=" * 70)
        return 0

    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())

````

<a id="resource-639ad9960ff079a3"></a>

### `scripts/predict_solubility.py`

<!-- embedded-resource: {"path":"scripts/predict_solubility.py","encoding":"utf-8","bytes":6945,"sha256":"df8364ba832f7fe04cc401ef4fe3413714683fabdf7c8cf5f530a02c16b10c4b"} -->
````python
#!/usr/bin/env python3
"""
Molecular Solubility Prediction Script

This script trains a model to predict aqueous solubility from SMILES strings
using the Delaney (ESOL) dataset as an example. Can be adapted for custom datasets.

Usage:
    python predict_solubility.py --data custom_data.csv --smiles-col smiles --target-col solubility
    python predict_solubility.py  # Uses Delaney dataset by default
"""

import argparse
import deepchem as dc
import numpy as np
import sys
from _common import load_csv, validate_splits, evaluate_splits


def train_solubility_model(data_path=None, smiles_col='smiles', target_col='measured log solubility in mols per litre', n_epochs=50):
    """
    Train a solubility prediction model.

    Args:
        data_path: Path to CSV file with SMILES and solubility data. If None, uses Delaney dataset.
        smiles_col: Name of column containing SMILES strings
        target_col: Name of column containing solubility values

    Returns:
        Trained model, test dataset, and transformers
    """
    print("=" * 60)
    print("DeepChem Solubility Prediction")
    print("=" * 60)

    # Load data
    if data_path is None:
        print("\nUsing Delaney (ESOL) benchmark dataset...")
        tasks, datasets, transformers = dc.molnet.load_delaney(
            featurizer=dc.feat.CircularFingerprint(radius=2, size=2048),
            splitter='scaffold'
        )
        train, valid, test = datasets
    else:
        print(f"\nLoading custom data from {data_path}...")
        featurizer = dc.feat.CircularFingerprint(radius=2, size=2048)
        dataset = load_csv(data_path, [target_col], smiles_col, featurizer)
        if not np.all(dataset.w > 0):
            raise ValueError('Solubility training requires a measured target for every row')

        # Split data
        print("Splitting data with scaffold splitter...")
        splitter = dc.splits.ScaffoldSplitter()
        train, valid, test = splitter.train_valid_test_split(
            dataset,
            frac_train=0.8,
            frac_valid=0.1,
            frac_test=0.1
        )

        # Normalize data
        print("Normalizing targets using training statistics...")
        transformers = [
            dc.trans.NormalizationTransformer(
                transform_y=True,
                dataset=train
            )
        ]
        for transformer in transformers:
            train = transformer.transform(train)
            valid = transformer.transform(valid)
            test = transformer.transform(test)

        tasks = [target_col]

    print(f"\nDataset sizes:")
    print(f"  Training:   {len(train)} molecules")
    print(f"  Validation: {len(valid)} molecules")
    print(f"  Test:       {len(test)} molecules")

    validate_splits((train, valid, test), "regression", len(tasks))

    # Create model
    print("\nCreating multitask regressor...")
    model = dc.models.MultitaskRegressor(
        n_tasks=len(tasks),
        n_features=2048,  # ECFP fingerprint size
        layer_sizes=[128, 64],
        dropouts=0.25,
        learning_rate=0.001,
        device="cpu",
        batch_size=50
    )

    # Train model
    print("\nTraining model...")
    model.fit(train, nb_epoch=n_epochs)
    print("Training complete!")

    # Evaluate model
    print("\n" + "=" * 60)
    print("Model Evaluation")
    print("=" * 60)

    evaluate_splits(model, (train, valid, test), "regression", transformers)

    return model, test, transformers


def predict_new_molecules(model, smiles_list, transformers=None):
    """
    Predict solubility for new molecules.

    Args:
        model: Trained DeepChem model
        smiles_list: List of SMILES strings
        transformers: List of data transformers to apply

    Returns:
        Array of predictions
    """
    print("\n" + "=" * 60)
    print("Predicting New Molecules")
    print("=" * 60)

    # Featurize new molecules
    featurizer = dc.feat.CircularFingerprint(radius=2, size=2048)
    features = featurizer.featurize(smiles_list)

    if any(np.asarray(feature).shape != (2048,) for feature in features):
        raise ValueError('Cannot predict invalid or unsupported SMILES')

    # Create dataset
    new_dataset = dc.data.NumpyDataset(X=features)

    # Both training paths normalize with transform_y=True, so the model learned
    # in z-scored target space. Hand the transformers to predict() so it
    # untransforms the output back to target units -- transforming the dataset
    # instead would do nothing (these transformers touch y, not X, and a
    # prediction dataset has no y) and leave the printed numbers z-scored.
    predictions = np.asarray(model.predict(new_dataset, transformers=transformers or [])).reshape(len(smiles_list), 1)

    # Display results
    print("\nPredictions:")
    for smiles, pred in zip(smiles_list, predictions):
        print(f"  {smiles:30s} -> {pred[0]:.3f} target units")

    return predictions


def main():
    parser = argparse.ArgumentParser(
        description='Train a molecular solubility prediction model'
    )
    parser.add_argument(
        '--data',
        type=str,
        default=None,
        help='Path to CSV file with molecular data'
    )
    parser.add_argument(
        '--smiles-col',
        type=str,
        default='smiles',
        help='Name of column containing SMILES strings'
    )
    parser.add_argument(
        '--target-col',
        type=str,
        default='solubility',
        help='Name of column containing target values'
    )
    parser.add_argument(
        '--predict',
        nargs='+',
        default=None,
        help='SMILES strings to predict after training'
    )

    parser.add_argument('--epochs', type=int, default=50)
    args = parser.parse_args()
    if args.epochs < 1:
        parser.error('--epochs must be positive')

    # Train model
    try:
        model, test_set, transformers = train_solubility_model(
            data_path=args.data,
            smiles_col=args.smiles_col,
            target_col=args.target_col,
            n_epochs=args.epochs
        )
    except Exception as e:
        print(f"\nError during training: {e}", file=sys.stderr)
        return 1

    # Make predictions on new molecules if provided
    if args.predict:
        try:
            predict_new_molecules(model, args.predict, transformers)
        except Exception as e:
            print(f"\nError during prediction: {e}", file=sys.stderr)
            return 1
    else:
        # Example predictions
        example_smiles = [
            'CCO',                    # Ethanol
            'CC(=O)O',                # Acetic acid
            'c1ccccc1',               # Benzene
            'CN1C=NC2=C1C(=O)N(C(=O)N2C)C',  # Caffeine
        ]
        predict_new_molecules(model, example_smiles, transformers)

    print("\n" + "=" * 60)
    print("Complete!")
    print("=" * 60)
    return 0


if __name__ == '__main__':
    sys.exit(main())

````

<a id="resource-8a68581b3c78fbf7"></a>

### `scripts/transfer_learning.py`

<!-- embedded-resource: {"path":"scripts/transfer_learning.py","encoding":"utf-8","bytes":11161,"sha256":"7d1d866b6320f19177cd90ae9edde15e711d838cbfb23479afd9766551f52aee"} -->
````python
#!/usr/bin/env python3
"""Fine-tune explicit Hugging Face or compatible DeepChem GROVER checkpoints.

HF examples support one fully observed, unweighted binary or regression task.
GROVER requires a local DeepChem component checkpoint and matching architecture.
No pretrained weights are implied by a model output directory.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import deepchem as dc
import numpy as np
from _common import load_csv, validate_splits, evaluate_splits
from graph_neural_network import MOLNET_DATASETS, molnet_loader

PRETRAINED_MODELS = {
    'chemberta': {
        'name': 'ChemBERTa',
        'description': 'RoBERTa pretrained on 100k ZINC SMILES (model card)',
        'model_id': 'seyonec/ChemBERTa-zinc-base-v1',
    },
    'grover': {
        'name': 'GROVER',
        'description': 'Transfer a matching DeepChem GROVER embedding checkpoint',
        'model_id': None,
    },
    'molformer': {
        'name': 'MoLFormer',
        'description': 'MoLFormer-XL pretrained on 10% ZINC plus 10% PubChem',
        'model_id': 'ibm-research/MoLFormer-XL-both-10pct',
    },
}


def transfer_featurizer(model_type):
    if model_type in ('chemberta', 'molformer'):
        return dc.feat.DummyFeaturizer()
    if model_type == 'grover':
        return dc.feat.GroverFeaturizer(features_generator=dc.feat.CircularFingerprint(size=2048))
    raise ValueError(f'Unknown model type: {model_type}')


def load_molnet_dataset(dataset_name, model_type):
    if dataset_name not in MOLNET_DATASETS:
        raise ValueError(f'Unknown dataset: {dataset_name}')
    # Raw alias produces RDKit Mol objects in stable 2.8.0, not tokenizer strings.
    # Disable balancing/normalization here: the HF loss ignores dataset.w.
    return molnet_loader(dataset_name)(featurizer=transfer_featurizer(model_type),
                                      splitter='scaffold', transformers=[])


def load_custom_dataset(data_path, target_cols, smiles_col, model_type):
    dataset = load_csv(data_path, target_cols, smiles_col, transfer_featurizer(model_type))
    return dc.splits.ScaffoldSplitter().train_valid_test_split(
        dataset, frac_train=.8, frac_valid=.1, frac_test=.1)


def validate_hf_data(datasets, task_type, n_tasks):
    if n_tasks != 1:
        raise ValueError('HF example supports one task; sparse multitask loss needs a custom adapter')
    validate_splits(datasets, task_type, n_tasks)
    for dataset in datasets:
        if not np.all(dataset.w == 1):
            raise ValueError('HF 2.8.0 loss ignores weights: labels must be complete and weights equal 1')
        if not all(isinstance(value, str) for value in dataset.X):
            raise ValueError('HF tokenizer requires SMILES strings')


def validate_remote_revision(trust_remote_code, revision):
    if trust_remote_code and (not isinstance(revision, str) or
                             re.fullmatch(r'[0-9a-fA-F]{40}', revision) is None):
        raise ValueError('Remote code requires a reviewed immutable 40-character commit SHA in --revision')


def build_hf_model(model_type, task_type, model_id=None, revision=None,
                   trust_remote_code=False, local_files_only=False):
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    from deepchem.models.torch_models import HuggingFaceModel
    if model_type == 'molformer' and not trust_remote_code:
        raise ValueError('MoLFormer needs reviewed remote code; supply --trust-remote-code and a pinned --revision')
    validate_remote_revision(trust_remote_code, revision)
    model_id = model_id or PRETRAINED_MODELS[model_type]['model_id']
    options = dict(trust_remote_code=trust_remote_code, local_files_only=local_files_only)
    if revision:
        options['revision'] = revision
    tokenizer = AutoTokenizer.from_pretrained(model_id, **options)
    model_options = dict(options)
    if model_type == 'molformer':
        # Its forward accepts no token_type_ids; generic fast tokenizers add them.
        tokenizer.model_input_names = ['input_ids', 'attention_mask']
        model_options['deterministic_eval'] = True
    network = AutoModelForSequenceClassification.from_pretrained(
        model_id, num_labels=2 if task_type == 'classification' else 1,
        problem_type='single_label_classification' if task_type == 'classification' else 'regression',
        **model_options)
    # The base checkpoint supplies the encoder; the prediction head may be new.
    return HuggingFaceModel(model=network, tokenizer=tokenizer, task=task_type,
                            batch_size=16, learning_rate=2e-5, device='cpu')


def train_hf(model_type, train, valid, test, task_type='classification',
             n_tasks=1, n_epochs=10, **options):
    validate_hf_data((train, valid, test), task_type, n_tasks)
    model = build_hf_model(model_type, task_type, **options)
    model.fit(train, nb_epoch=n_epochs)
    # The stable HuggingFaceModel prediction contract is raw logits.
    results = evaluate_splits(model, (train, valid, test), task_type,
                              logits=task_type == 'classification')
    return model, results


def train_chemberta(train_dataset, valid_dataset, test_dataset,
                    task_type='classification', n_tasks=1, n_epochs=10, **options):
    return train_hf('chemberta', train_dataset, valid_dataset, test_dataset,
                    task_type, n_tasks, n_epochs, **options)


def train_molformer(train_dataset, valid_dataset, test_dataset,
                    task_type='classification', n_tasks=1, n_epochs=10, **options):
    return train_hf('molformer', train_dataset, valid_dataset, test_dataset,
                    task_type, n_tasks, n_epochs, **options)


def build_grover(task_type, n_tasks, config, checkpoint):
    """Strictly restore only the encoder, leaving a new supervised head."""
    import torch
    from deepchem.models.torch_models import GroverModel
    if not checkpoint or not Path(checkpoint).is_file():
        raise ValueError('GROVER requires an existing --checkpoint (DeepChem component format)')
    if not isinstance(config, dict) or 'hidden_size' not in config:
        raise ValueError('GROVER config must declare the checkpoint hidden_size')
    allowed = {'hidden_size', 'num_attn_heads', 'depth', 'dropout', 'activation',
               'self_attention', 'attn_out_size', 'ffn_num_layers', 'ffn_hidden_size'}
    if set(config) - allowed:
        raise ValueError(f'Unsupported GROVER config keys: {sorted(set(config) - allowed)}')
    model = GroverModel(node_fdim=151, edge_fdim=165, features_dim=2048,
                        task='finetuning', mode=task_type, n_tasks=n_tasks,
                        n_classes=2 if task_type == 'classification' else None,
                        batch_size=16, learning_rate=1e-4, device='cpu', **config)
    state = torch.load(checkpoint, map_location='cpu', weights_only=True)
    if not isinstance(state, dict) or 'embedding' not in state:
        raise ValueError('Checkpoint has no DeepChem embedding component')
    model.components['embedding'].load_state_dict(state['embedding'], strict=True)
    return model


def train_grover(train_dataset, test_dataset, task_type='classification',
                 n_tasks=1, n_epochs=20, checkpoint=None, config=None,
                 valid_dataset=None):
    valid_dataset = valid_dataset if valid_dataset is not None else test_dataset
    validate_splits((train_dataset, valid_dataset, test_dataset), task_type, n_tasks)
    model = build_grover(task_type, n_tasks, config, checkpoint)
    model.fit(train_dataset, nb_epoch=n_epochs)
    return model, evaluate_splits(model, (train_dataset, valid_dataset, test_dataset), task_type)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', choices=list(PRETRAINED_MODELS), required=True)
    parser.add_argument('--dataset', choices=list(MOLNET_DATASETS))
    parser.add_argument('--data')
    parser.add_argument('--target', nargs='+', default=['target'])
    parser.add_argument('--smiles-col', default='smiles')
    parser.add_argument('--task-type', choices=['classification', 'regression'], default='classification')
    parser.add_argument('--epochs', type=int, default=10)
    parser.add_argument('--model-id', help='HF repository or local save_pretrained directory')
    parser.add_argument('--revision', help='HF revision; remote code requires a reviewed immutable commit SHA')
    parser.add_argument('--trust-remote-code', action='store_true', help='Enable model repository code after review')
    parser.add_argument('--local-files-only', action='store_true')
    parser.add_argument('--checkpoint', help='Local DeepChem GROVER component checkpoint')
    parser.add_argument('--grover-config', help='JSON architecture matching the checkpoint')
    args = parser.parse_args()
    if not args.dataset and not args.data:
        print('Error: Must specify either --dataset or --data', file=sys.stderr)
        return 1
    if args.dataset and args.data:
        print('Error: Cannot specify both --dataset and --data', file=sys.stderr)
        return 1
    if args.epochs < 1:
        parser.error('--epochs must be positive')
    try:
        # Fail before benchmark/weight downloads if required inputs are absent.
        if args.model == 'grover' and (not args.checkpoint or not args.grover_config):
            raise ValueError('GROVER requires --checkpoint and --grover-config')
        if args.model == 'molformer' and (not args.trust_remote_code or not args.revision):
            raise ValueError('MoLFormer requires reviewed --trust-remote-code and --revision')
        if args.model != 'grover':
            validate_remote_revision(args.trust_remote_code, args.revision)
        if args.dataset:
            task_type, n_tasks = MOLNET_DATASETS[args.dataset]
            if args.model != 'grover' and n_tasks != 1:
                raise ValueError('HF example supports one task; choose a single-task dataset')
            tasks, datasets, _ = load_molnet_dataset(args.dataset, args.model)
            train, valid, test = datasets
            n_tasks = len(tasks)
        else:
            train, valid, test = load_custom_dataset(args.data, args.target, args.smiles_col, args.model)
            task_type, n_tasks = args.task_type, len(args.target)
        if args.model == 'grover':
            config = json.loads(Path(args.grover_config).read_text())
            train_grover(train, test, task_type, n_tasks, args.epochs,
                          args.checkpoint, config, valid)
        else:
            train_hf(args.model, train, valid, test, task_type, n_tasks, args.epochs,
                     model_id=args.model_id, revision=args.revision,
                     trust_remote_code=args.trust_remote_code,
                     local_files_only=args.local_files_only)
        print('[OK] Fine-tuning finished; evaluate applicability before using predictions')
        return 0
    except Exception as error:
        print(f'[FAIL] {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())

````
