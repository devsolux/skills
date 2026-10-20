---
name: cheminformatics-molfeat
description: "Featurizes small molecules with Molfeat for QSAR/QSPR, chemical similarity, virtual screening, and molecular ML. Covers ECFP/MACCS fingerprints, RDKit descriptors, pharmacophores, pretrained embeddings, configuration persistence, and molecule-to-label alignment."
relations: "cheminformatics-datamol, cheminformatics-medchem, cheminformatics-rdkit"
metadata:
  category: "cheminformatics"
  display-name: "Molfeat — Small-molecule featurization"
  source-file: "cheminformatics/cheminformatics-molfeat.md"
  updated: "2026-10-20"
  color: "#BE123C"
  vibe: "Featurizes small molecules with Molfeat for QSAR/QSPR, chemical similarity, virtual screening, and molecular ML."
---

# Molfeat — Small-molecule featurization

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize cheminformatics-molfeat --output /tmp/cheminformatics-molfeat-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use this skill to turn SMILES or RDKit molecules into fingerprints, descriptors,
pharmacophores, or pretrained embeddings for molecular machine learning and similarity
search. Compare representations on the same molecular split and assay endpoint.

This skill targets **Molfeat 1.0.0**. The previous 0.11 runtime guidance is obsolete:
1.x supports modern Python and removes DGL/DGLLife, legacy Graphormer, and protein
adapters. Historical model-store cards can still name removed adapters. The tagged
[1.0 migration guide](https://github.com/datamol-io/molfeat/blob/1.0.0/docs/migration.md)
and source take precedence over older pages still served at the documentation's
`stable` URL.

## Installation

Create an isolated environment. Core examples were executed on Python 3.13.3/macOS
Apple Silicon with Molfeat 1.0.0, datamol 0.13.0, RDKit 2026.03.6, and PyTorch 2.14.1.

```bash
uv venv --python 3.13 .venv-molfeat
uv pip install --python .venv-molfeat/bin/python "molfeat==1.0.0"
```

On Windows use `.venv-molfeat\Scripts\python.exe` as the interpreter path. Upstream
supports Python 3.11–3.14; macOS Intel uses Python 3.11–3.12, PyTorch 2.2.x, NumPy<2,
and Transformers<5. Other platforms require PyTorch>=2.5. Let Molfeat's platform
markers resolve these constraints; do not copy Apple Silicon pins to Intel.

Install only needed extras with the same interpreter: `molfeat[transformer]==1.0.0`
for Hugging Face models, `[mordred]` for mordredcommunity, `[pyg]` for graph tensors,
`[fcd]` for ChemNet embeddings, `[selfies]` for SELFIES conversion, `[cache]` for
HDF5/Parquet, `[viz]` for visualization, and `[cloud]` for S3/GCS stores. DGL and
Graphormer extras no longer exist. Pretrained inference may download substantial
weights; check model licensing, disk space, and device requirements first.

## Workflow

1. Preserve source record IDs, labels, original structures, and a declared policy for
   salts, stereochemistry, tautomers, charge, and duplicate compounds. Standardization
   changes chemical identity; apply the same policy to training and prediction.
2. Start with an explicit ECFP baseline. A calculator processes one molecule;
   `MoleculeTransformer` batches it. `datamol.Mol` is RDKit's molecule type.
3. Record rejected positions and align every associated array. Inspect descriptor
   NaN/Inf separately: successful parsing does not guarantee finite features.
4. Fit any feature selection, imputation, scaling, and model inside the training fold.
   Prefer scaffold/group or temporal splits appropriate to the scientific question;
   random splits can leak close analogues or repeated measurements.
5. Save the featurizer state, ordered feature names, package versions, molecular
   preprocessing policy, and input IDs. Revalidate old state after migrating to 1.x.

### Fingerprint baseline and invalid records

```python
import numpy as np
from molfeat.calc import FPCalculator
from molfeat.trans import MoleculeTransformer

smiles = ["CCO", "invalid", "CC(=O)O", "c1ccccc1"]
record_ids = np.array(["ethanol", "rejected", "acetate", "benzene"])
y = np.array([0.1, 9.9, 0.2, 0.3])  # toy labels only
calc = FPCalculator("ecfp", radius=2, fpSize=2048, includeChirality=True)
transformer = MoleculeTransformer(calc, n_jobs=1, dtype=np.float32)
X, valid_ids = transformer(smiles, ignore_errors=True)
assert X.shape == (3, 2048)
X_ids, y_valid = record_ids[valid_ids], y[valid_ids]
assert valid_ids == [0, 2, 3]
assert np.isfinite(X).all()
```

`ignore_errors` belongs on the call, not the constructor. With `True`, `__call__`
returns filtered features and original input positions; with `False`, it raises on
failed molecules. `transform(..., ignore_errors=True)` preserves positions using
`None` for failures. Never filter each feature block independently and then concatenate.

ECFP radius is a bond radius: `radius=2` means ECFP4; radius 3 means ECFP6. In 1.0.0
`FPCalculator("ecfp")` defaults to radius 2 and 2048 bits. `FPVecTransformer` has a
*different* default length of 2000, so specify `length=2048` when using it.

### Configuration round trip

```python
transformer.to_state_yaml_file("featurizer.yml")
loaded = MoleculeTransformer.from_state_yaml_file("featurizer.yml")
np.testing.assert_array_equal(loaded(["CCO"]), transformer(["CCO"]))
```

Load only trusted configuration/artifacts. State can identify Python classes and
custom serialized callables; YAML/JSON does not make arbitrary third-party state safe.
State saves configuration, not assay labels, preprocessing decisions, or a trained QSAR model.

### Pretrained embeddings

Illustrative; imports and signatures were checked, but no model weights were downloaded:

```python
from molfeat.trans.pretrained import PretrainedHFTransformer

embedder = PretrainedHFTransformer(
    kind="ChemBERTa-77M-MLM", pooling="mean", concat_layers=-1,
    device="cpu", max_length=128, preload=False,
)
# First inference downloads/loads the model.
# embeddings = embedder(["CCO", "c1ccccc1"])
```

`PretrainedMolTransformer` is a base class, not a model-name factory. Use the concrete
adapter. Embedding width depends on checkpoint, pooling, and selected layers; do not
assume 768. Inspect token lengths: truncation at `max_length` can discard chemical
information. Keep the model revision, tokenizer, notation, pooling, and maximum
length with every saved embedding cache.

## Select and discover representations

| Need | Starting point | Check |
| --- | --- | --- |
| Fingerprint baseline | `FPCalculator("ecfp", radius=2, fpSize=2048)` | Chirality, bit collisions, fixed parameters |
| Structural keys | `FPCalculator("maccs")` | 167 entries, including unused bit zero |
| Named descriptors | `RDKitDescriptors2D()` | Columns depend on RDKit; inspect nonfinite values |
| Pharmacophore pairs | `CATS()` | Distance bins determine width; 2D default is 189 |
| 3D shape | `USRDescriptors()` / `USRDescriptors("USRCAT")` | Conformer needed; 12 / 60 entries |
| Pretrained language model | `PretrainedHFTransformer(...)` | Weights, license, tokenization, pooling |

See [available featurizers](#resource-d499372b1ac3ee69) for valid names and
optional backends, [API contracts](#resource-e29aeacd294b7670) for batch/store
semantics, [worked examples](#resource-ef82de067f639b47) for preprocessing, concatenation,
3D and similarity, and [model selection](#resource-a0445add7b83e882) for
leakage-aware QSAR and bounded-memory screening.

For discovery, construct `ModelStore()` and inspect `available_models` or use exact
`search(name=...)`. The first discovery call reads public HTTPS metadata. A card's
`usage()` returns code as a string; review it rather than execute it automatically.
`store.load(...)` returns `(artifact, ModelInfo)`, not a featurizer. Historical cards
are not proof that an adapter is supported.

## Performance and reproducibility

Use `n_jobs=1` for small jobs and debugging. Benchmark bounded parallelism on the actual
workload; `n_jobs=-1` can multiply memory use and nested scikit-learn parallelism.
Persist each chunk or score it before moving on; accumulating every chunk and calling
`vstack` still requires the full matrix in memory. Cache keys must include molecule
identity, preprocessing, all featurizer settings, package/model versions, and row order.

## Sources and verification

Reviewed 2026-10-01 against the [release](https://github.com/datamol-io/molfeat/releases/tag/1.0.0),
[package metadata](https://pypi.org/project/molfeat/1.0.0/), and
[tagged source](https://github.com/datamol-io/molfeat/tree/1.0.0/molfeat).
Local tests cover core featurization contracts and small synthetic workflows; they do
not establish predictive validity or pretrained/optional-backend inference support.


## Runtime notes

### Environment and dependencies

Requires Python 3.11+ and molfeat 1.0.0 (RDKit, datamol, PyTorch). macOS Intel needs Python 3.11–3.12 and upstream platform-specific dependency pins. Optional extras and network access are needed for pretrained models; core fingerprints run offline.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "1.0.0"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/api_reference.md`](#resource-e29aeacd294b7670)
- [`references/available_featurizers.md`](#resource-d499372b1ac3ee69)
- [`references/choosing_a_featurizer.md`](#resource-a0445add7b83e882)
- [`references/examples.md`](#resource-ef82de067f639b47)

<a id="resource-e29aeacd294b7670"></a>

### `references/api_reference.md`

<!-- embedded-resource: {"path":"references/api_reference.md","encoding":"utf-8","bytes":7386,"sha256":"079989fb679122c2d1962ee5266e2d36af0ee510e8ac9cf9d5208106e1e2fcf1"} -->
````markdown
# Molfeat 1.0 API contracts

Checked against [tagged source](https://github.com/datamol-io/molfeat/tree/1.0.0/molfeat)
on 2026-10-01. Core examples are exercised in the repository's Molfeat tests;
pretrained and optional backend examples are illustrative unless stated otherwise.

## Calculators

`SerializableCalculator` is the extension base. Implement `__call__`, and provide
`__len__` and `columns` when fixed-width output is available. State methods include
`to_state_dict`, `to_state_json`, `to_state_yaml`, and matching `from_state_*` methods.
A calculator acts on one SMILES/RDKit molecule, not a batch.

`FPCalculator(method, length=None, counting=False, **method_params)` accepts only
parameters valid for that fingerprint. Query `available_fingerprints()` and
`default_parameters(method)`. Unknown method parameters are logged and ignored,
so validate the resulting `calc.params` and `len(calc)` instead of assuming an
unrecognized keyword changed the representation. `fpSize` is appropriate for ECFP;
Avalon uses `nBits`, MAP4 uses `dimensions`, and `length` is a common size override.

```python
from molfeat.calc import FPCalculator
calc = FPCalculator("ecfp", radius=2, fpSize=2048, includeChirality=True)
assert calc.params["radius"] == 2
assert calc("CCO").shape == (2048,)
rdkit_fp = calc("CCO", raw=True)  # RDKit bit vector for Tanimoto
```

Use `ecfp-count`/`counting=True` for supported count variants. Counts are folded and
can collide; they are not uniquely identified substructure counts. Not every method
has a count variant.

`get_calculator(name, **params)` recognizes fingerprint names plus `desc2D`, `desc3D`,
`mordred`, `cats`, `cats2D`, `cats3D`, `pharm2D`, `pharm3D`, `usr`, `usrcat`,
`electroshape`, and scaffold-key aliases. See the catalog for concrete classes.

## Batch transformers and dtype

`MoleculeTransformer(featurizer, n_jobs=1, verbose=False, dtype=None,
parallel_kwargs=None, **params)` accepts a calculator/callable or factory name.

| Method | Contract |
| --- | --- |
| `transform(mols, ignore_errors=False)` | Computes rows; raises on failed rows by default; `True` retains failed positions as `None` |
| `__call__(mols, enforce_dtype=True, ignore_errors=False)` | Normal output, or `(filtered_features, original_positions)` when ignoring errors |
| `fit(X, y=None)` | Learns columns without NaN on training inputs; can change output width |
| `preprocess(inputs, labels=None)` | Returns prepared inputs/labels; it is **not invoked automatically** by transform |
| `columns`, `len(transformer)` | Names/width after any fitted column selection |
| `to_state_yaml_file`, `to_state_json_file` | Saves the configuration; corresponding `from_state_*_file` loads it |

Set `dtype=np.float32` explicitly for consistent arrays. The default is `None`, not
float32. Without dtype conversion the output may be a list, including for valid inputs. A single SMILES passed to a transformer still produces a batch with one row;
use `FPCalculator` or select row zero for a one-dimensional vector. For tensor output,
`dtype=torch.float32` is supported by `__call__` with dtype enforcement.

Keep `fit` inside cross-validation: global fitting can use validation-set missingness
to choose columns. NaNs in later validation inputs and infinities still require an
explicit descriptor policy; `ignore_errors=True` is not a complete finite-value check.

## Concatenation

`FeatConcat` takes `FPVecTransformer` instances or names that it turns into those
transformers. It does not take raw calculators and should not be wrapped in
`MoleculeTransformer`.

```python
import numpy as np
from molfeat.trans import FeatConcat
from molfeat.trans.fp import FPVecTransformer

combined = FeatConcat([
    FPVecTransformer("maccs"),
    FPVecTransformer("ecfp:4", length=2048),
], dtype=np.float32)
X = combined(["CCO", "CC"], enforce_dtype=True)
assert X.shape == (2, 2215)
assert combined.length == 2215
assert len(combined) == 2  # number of component transformers
```

The colon suffix belongs to `FPVecTransformer`: `ecfp:4` is diameter 4/radius 2,
while `morgan:2` denotes radius 2. `FPCalculator("ecfp:4")` is not valid. Explicitly
set lengths; `FPVecTransformer` defaults to 2000.

In 1.0.0 `FeatConcat.__call__(ignore_errors=True)` filters each component before
concatenation. If different components fail on different rows, rows may be mismatched
or array sizes may differ. Validate common inputs first and use strict calls, or
combine position-preserving outputs using an explicit shared valid-row intersection.

## Pretrained adapters

Use `PretrainedHFTransformer(kind=..., pooling="mean", concat_layers=-1,
max_length=128, device="cpu", preload=False)` for supported Hugging Face model-store
entries. `kind` is an exact store name; arbitrary Hub IDs are not automatically store
entries. Advanced custom model/tokenizer loading uses `HFModel.from_pretrained`
from `molfeat.trans.pretrained.hf_transformers`.

`PretrainedMolTransformer` is an extension base. Maintained concrete classes also
include `FCDTransformer`, `CheMeleonTransformer`, and `MolJEPATransformer`. The latter
requires the upstream noncommercial license acknowledgement and remote-code trust;
do not enable those switches automatically. Review the upstream integration and a
pinned model revision for an intended application. No weights were downloaded in
this skill's verification.

## Model store

```python
from molfeat.store import ModelStore
store = ModelStore()  # lazy: no discovery request yet
matches = store.search(name="ChemBERTa-77M-MLM")  # exact equality
if matches:
    card = matches[0]
    print(card.name, card.group, card.license)
    print(card.usage())  # string, not an executing loader

# Substring matching must be explicit:
chemberta = [c for c in store.available_models if "chemberta" in c.name.lower()]
```

`ModelInfo` exposes name, group, type, inputs, representation, description, authors,
tags, version, require_3D, license, and license_url. It has no `load()` method.
`store.load(model_name, load_fn=None, ...)` downloads and returns `(artifact, card)`;
its default loader is `joblib.load`. In 1.0.0, loading a metadata-only local card
without `model.save` fails during checksum calculation; instantiate handcrafted
calculators directly. Use the concrete adapter for inference, and load only trusted
serialized artifacts.

The default public root is `https://fs.molfeat.datamol.io/artifacts/`. Discovery
recursively finds `metadata.json` via fsspec; this is a file store, not a paginated
REST API. Constructing a store is lazy; reading cards uses the network. The public
store is read-only and requires no API key. `MOLFEAT_MODEL_STORE_ROOT` or the explicit
`model_store_root` argument selects a local/custom root. Molfeat no longer reads
`.env` automatically. S3/GCS paths need the cloud extra and provider credentials.
`register(modelcard, model=None, ...)` writes only to a store you own; it is not a
public model-submission API.

Historical DGL/Graphormer cards remain listed; `usage()` can reject removed groups.
A successful metadata read verifies discovery, not artifact availability, checkpoint
license suitability, or inference compatibility. Live anonymous discovery returned 44
cards at review time; the ChemBERTa card had no license fields populated, so consult
the checkpoint publisher instead of treating missing card metadata as permission.

````

<a id="resource-d499372b1ac3ee69"></a>

### `references/available_featurizers.md`

<!-- embedded-resource: {"path":"references/available_featurizers.md","encoding":"utf-8","bytes":5113,"sha256":"d7ada0b18bbdcfcd5d3a241048e05ea09a6e46f2772b99243024460ce35dced6"} -->
````markdown
# Available Molfeat 1.0 representations

Use this as a checked starting catalog, not a claim that every historical model-store
entry runs on the current release. Consult the [1.0 calculators](https://github.com/datamol-io/molfeat/tree/1.0.0/molfeat/calc)
and [pretrained adapters](https://github.com/datamol-io/molfeat/tree/1.0.0/molfeat/trans/pretrained).

## Fingerprints

All names below are accepted by `FPCalculator`. The local CPU probe ran each family
except external MAP4. Defaults refer to `FPCalculator`, not `FPVecTransformer`.

| Name | Default width | Interpretation / settings |
| --- | ---: | --- |
| `ecfp`, `fcfp` | 2048 | Radius 2; ECFP atom invariants versus FCFP feature invariants; chirality off by default |
| `ecfp-count`, `fcfp-count` | 2048 | Folded count vectors |
| `rdkit`, `rdkit-count` | 2048 | Path fingerprints |
| `atompair`, `atompair-count` | 2048 | Topological distances by default (`use2D=True`); not inherently 3D |
| `topological`, `topological-count` | 2048 | Topological torsions, default four atoms |
| `maccs` | 167 | 166 keys plus unused bit zero |
| `avalon`, `avalon-count` | 512 | Avalon substructure fingerprint |
| `pattern`, `layered` | 2048 | RDKit pattern / layered fingerprint |
| `secfp` | 2048 | Folded molecular shingles using RDKit's MHFP encoder |
| `erg` | 315 | Reduced-graph features; not simply a binary bit vector |
| `estate` | 79 | E-State atom-type counts |
| `map4` | 2048 | External `map4.MAP4Calculator` required; not installed by Molfeat extras |

For current supported parameters call `FPCalculator.default_parameters(name)`.
MAP4's standalone package has its own defaults; do not transfer them to Molfeat.
Its external backend was source-reviewed but not installed or exercised.

## Descriptors and pharmacophores

| Factory name | Concrete calculator | Requirements / contract |
| --- | --- | --- |
| `desc2D` | `RDKitDescriptors2D` | Named 2D features; 223 in the tested RDKit build, not a stable count |
| `desc3D` | `RDKitDescriptors3D` | Conformer coordinates required; inspect `columns` and `len(calc)` |
| `mordred` | `MordredDescriptors` | `molfeat[mordred]` installs mordredcommunity; default `ignore_3D=True`; descriptor count and finite values depend on configuration |
| `cats2D` | `CATS(use_3d_distances=False)` | 21 pair types × 9 default bins = 189 values |
| `cats3D` | `CATS(use_3d_distances=True)` | Conformer needed; 21 × 6 default bins = 126 values |
| `pharm2D` | `Pharmacophore2D` | `factory="default"`, `"cats"`, `"gobbi"`, or `"pmapper"`; default folded length 2048 |
| `pharm3D` | `Pharmacophore3D` | Conformers/pmapper; raw output in 1.0 is a sorted 1D integer array |
| `usr`, `usrcat` | `USRDescriptors` | 12 / 60 shape values; conformer required |
| `electroshape` | `ElectroShapeDescriptors` | 15 values; conformer and declared charge model |
| `scaffoldkeys`, `skeys`, `scaffkeys` | `ScaffoldKeyCalculator` | 42 scaffold descriptors |

Import `CATS` from `molfeat.calc`; `CATSCalculator(mode="2D")` is not the API.
Use `max_dist`, `bins`, `scale`, and `use_3d_distances`. Extra keywords to CATS can
be silently ignored, making a mistaken `mode="3D"` scientifically dangerous.
`gobbi2D`, `pmapper2D`, `rdkit2D`, and `cats2D_pharm` are not factory aliases.
For Gobbi use `Pharmacophore2D(factory="gobbi")`.

Atom/bond feature calculators live in `molfeat.calc.atom` and `molfeat.calc.bond`.
They return graph-related feature structures, not fixed-length molecular fingerprints.
Use `molfeat[pyg]` and the maintained graph transformers for PyTorch Geometric;
`atom-onehot` and `bond-default` are not `get_calculator` names.

## Pretrained models and licensing

- `PretrainedHFTransformer`: ChemBERTa, ChemGPT, MolT5 and other registered Hugging
  Face models. Query exact current card names instead of assuming availability.
  The publisher's ChemBERTa-77M-MLM config has hidden size **384**, not 768;
  pooling and concatenated layers determine the final width.
- `FCDTransformer`: ChemNet embeddings via `molfeat[fcd]`. An embedding alone is
  not a Fréchet distance; distribution comparisons need a separate statistical step.
- `CheMeleonTransformer`: maintained small-molecule graph adapter, checkpoint fetched
  from the authors; documented width 2048. No additional Chemprop runtime is needed.
- `MolJEPATransformer`: requires transformer/PyG extras, pinned remote code, and explicit
  noncommercial-license acceptance. Check upstream terms before loading.

DGL/DGLLife GIN and legacy Graphormer adapters were **removed in 1.0**. Their old cards
are historical metadata. Do not try `molfeat[dgl]`, `molfeat[graphormer]`, or instantiate
the pretrained base class with one of their names. Protein adapters are also removed.

Pretrained and optional-backend inference was not executed during this review.
Sources: [foundation-model guide](https://github.com/datamol-io/molfeat/blob/1.0.0/docs/foundation_models.md),
[ChemBERTa publisher config](https://huggingface.co/DeepChem/ChemBERTa-77M-MLM/blob/main/config.json),
[MAP4 upstream source](https://github.com/reymond-group/map4/blob/master/map4/map4.py).

````

<a id="resource-a0445add7b83e882"></a>

### `references/choosing_a_featurizer.md`

<!-- embedded-resource: {"path":"references/choosing_a_featurizer.md","encoding":"utf-8","bytes":5051,"sha256":"611573acb4603040a2c9f39c87dd616fb606e348c57917806d03b400fc595f30"} -->
````markdown
# Choosing representations and evaluating molecular models

Start with ECFP and a simple estimator. Choose descriptors for interpretability,
pharmacophores for a stated interaction hypothesis, and 3D features only when the
conformer protocol is justified. Pretrained embeddings are candidates to evaluate;
model size or pretraining volume does not establish task performance.

Use identical splits, assay endpoints, and molecule policies across representations.
Keep close analogues, duplicate structures, and repeated measurements together when
they would otherwise leak information. A scaffold split is useful for testing novel
cores; temporal splitting may better approximate future screening. Record which
scientific generalization question the split addresses.

## Toy grouped QSAR pipeline

Executed on synthetic data to check API behavior only; its score has no scientific
meaning. Replace inputs, labels, and group assignments with curated assay records.
All preprocessing that learns from data stays inside the cross-validation pipeline.

```python
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold, cross_val_score
from molfeat.calc import RDKitDescriptors2D
from molfeat.trans import MoleculeTransformer

smiles = ["CCO", "CCCO", "CCCCO", "CCCCCO",
          "CCN", "CCCN", "CCCCN", "CCCCCN"]
y = np.arange(8, dtype=float)  # artificial labels
groups = np.array([0, 0, 1, 1, 2, 2, 3, 3])  # artificial groups
pipeline = Pipeline([
    ("features", MoleculeTransformer(RDKitDescriptors2D(), dtype=np.float64)),
    ("impute", SimpleImputer(strategy="median")),
    ("scale", StandardScaler()),
    ("regress", Ridge(alpha=1.0)),
])
scores = cross_val_score(
    pipeline, smiles, y, groups=groups, cv=GroupKFold(4),
    scoring="neg_mean_absolute_error", error_score="raise",
)
assert np.isfinite(scores).all()
```

Validate molecular inputs before splitting while preserving labels/IDs. Do not drop
rows inside a scikit-learn transformer without also handling the target vector.
`MoleculeTransformer.fit` can remove training columns containing NaN; keep feature
names after fitting. Imputers do not automatically handle Inf, and missing validation
descriptors still need a declared policy. Tune representations/hyperparameters in an
inner split and reserve an untouched evaluation set.

Classification requires class-aware metrics and sufficient positive/negative examples
in each fold. ROC AUC alone can obscure poor precision in sparse screening libraries;
report PR metrics and enrichment at a prespecified screening budget when applicable.
Confirm activity units, assay comparability, censoring, and target transforms before
regression; raw IC50 values are not interchangeable with pIC50.

## Bounded-memory virtual screening

Illustrative: `classifier` is fitted and its training featurizer is supplied. Invalid
inputs must be reported, and output rows carry their original positions. This example
retains only a chunk's feature matrix and immediately emits scores.

```python
import numpy as np

def scored_chunks(smiles, transformer, classifier, active_label=1, chunk_size=1000):
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    matches = np.flatnonzero(np.asarray(classifier.classes_) == active_label)
    if len(matches) != 1:
        raise ValueError("active_label must identify one fitted classifier class")
    column = int(matches[0])
    for start in range(0, len(smiles), chunk_size):
        chunk = smiles[start:start + chunk_size]
        X, valid_ids = transformer(chunk, ignore_errors=True)
        rejected = sorted(set(range(len(chunk))) - set(valid_ids))
        original_positions = np.asarray(valid_ids, dtype=int) + start
        if len(valid_ids):
            if not np.isfinite(X).all():
                raise ValueError("nonfinite screening features require an explicit policy")
            probabilities = classifier.predict_proba(X)[:, column]
        else:
            probabilities = np.empty(0)
        yield original_positions, probabilities, [start + i for i in rejected]
```

Write results per chunk, or maintain a bounded top-k heap. Avoid featurizing a million
molecules at once or accumulating every chunk before `vstack`. A probability from an
uncalibrated classifier is a ranking score, not established biological confidence.
Check chemical applicability and validate prioritized compounds experimentally.

## Compare featurizers without mixing interfaces

Use `MoleculeTransformer(FPCalculator(...))` for a calculator, `FeatConcat` directly
for an `FPVecTransformer` container, and `PretrainedHFTransformer` directly for
embeddings. Wrapping either of the latter as a single-molecule calculator changes the
expected batch interface. Fix seeds and use paired evaluation on the same folds.
See [API contracts](api_reference.md) and [examples](examples.md) for executable patterns.

````

<a id="resource-ef82de067f639b47"></a>

### `references/examples.md`

<!-- embedded-resource: {"path":"references/examples.md","encoding":"utf-8","bytes":5387,"sha256":"e8623e34848b985bc1dccb46470a62cd28fd664ab821cb2a97b3d6203f477e43"} -->
````markdown
# Worked Molfeat 1.0 examples

These small CPU examples use Molfeat 1.0.0 with datamol 0.13.0. They are covered by
local smoke tests. Dataset-scale workflows are illustrative and need project data.

## Preprocess explicitly and retain IDs

`preprocess()` is not an automatically invoked transformation hook. Apply a chosen
standardization policy explicitly; the example below normalizes molecules without
asserting that all salts, tautomers, or protonation states should be collapsed.

```python
import datamol as dm
import numpy as np
from molfeat.calc import FPCalculator
from molfeat.trans import MoleculeTransformer

rows = [("a", "CCO"), ("bad", "invalid"), ("b", "CC(=O)O")]
accepted, rejected = [], []
for record_id, smiles in rows:
    mol = dm.to_mol(smiles)
    if mol is None or mol.GetNumAtoms() == 0:
        rejected.append(record_id)
        continue
    mol = dm.standardize_mol(mol)
    accepted.append((record_id, mol))

transformer = MoleculeTransformer(
    FPCalculator("ecfp", radius=2, fpSize=2048), dtype=np.float32,
)
X = transformer([mol for _, mol in accepted])  # strict: catch unexpected failures
assert X.shape == (2, 2048)
assert [record_id for record_id, _ in accepted] == ["a", "b"]
assert rejected == ["bad"]
```

For real data retain original SMILES and the standardized form with each ID. Confirm
whether mixtures and protonation variants are distinct assay records before removing
fragments. Enforce the same policy in validation and deployment.

## Concatenate and persist

```python
import numpy as np
from molfeat.trans import FeatConcat, MoleculeTransformer
from molfeat.trans.fp import FPVecTransformer

parts = [FPVecTransformer("maccs"), FPVecTransformer("ecfp:4", length=2048)]
combined = FeatConcat(parts, dtype=np.float32)
smiles = ["CCO", "c1ccccc1"]
X = combined(smiles, enforce_dtype=True)
assert X.shape == (2, 2215)

# Save each component state; FeatConcat is a container, not a calculator.
for i, part in enumerate(parts):
    part.to_state_json_file(f"component_{i}.json")
restored = FeatConcat([
    MoleculeTransformer.from_state_json_file(f"component_{i}.json")
    for i in range(len(parts))
])
np.testing.assert_array_equal(restored(smiles), X)
```

Use strict calls after common validation. See the API reference for the 1.0
`FeatConcat(ignore_errors=True)` row-alignment limitation.

## Named and pharmacophore descriptors

```python
import numpy as np
from molfeat.calc import CATS, RDKitDescriptors2D, Pharmacophore2D

rdkit_2d = RDKitDescriptors2D()
values = rdkit_2d("CCO")
assert len(values) == len(rdkit_2d.columns)
nonfinite_names = np.asarray(rdkit_2d.columns)[~np.isfinite(values)]

cats = CATS(use_3d_distances=False, scale="raw")
assert cats("CCO").shape == (189,)
gobbi = Pharmacophore2D(factory="gobbi", length=2048)
assert gobbi("c1ccccc1O").shape == (2048,)
```

Do not replace all undefined descriptors with zero without documenting why that is
scientifically meaningful. Fit imputation/column selection on the training fold and
record the final ordered column list. Optional `MordredDescriptors` defaults to 2D;
install `molfeat[mordred]` to use it, and inspect missing values separately.

## Generate and check one 3D conformer

```python
import datamol as dm
import numpy as np
from molfeat.calc import RDKitDescriptors3D, USRDescriptors, CATS

mol = dm.conformers.generate(
    dm.to_mol("CCCO"), n_confs=1, random_seed=42,
    minimize_energy=True, num_threads=1,
)
assert mol is not None and mol.GetNumConformers() == 1
shape = USRDescriptors("USR")(mol)
assert shape.shape == (12,) and np.isfinite(shape).all()
rdkit_3d = RDKitDescriptors3D()(mol)
cats_3d = CATS(use_3d_distances=True)(mol)
assert cats_3d.shape == (126,)
```

The current datamol API is `dm.conformers.generate`, not
`dm.conform.generate_conformers`. One conformer is a smoke test, not a representative
conformational ensemble. For a scientific study record sampling, protonation,
force field, minimization/convergence, coordinates, conformer IDs, and the rule for
aggregating conformer descriptors. Plain SMILES contain no 3D coordinates.

## Binary Tanimoto similarity

```python
import numpy as np
from rdkit import DataStructs
from molfeat.calc import FPCalculator

calc = FPCalculator("ecfp", radius=2, fpSize=2048, includeChirality=True)
query = calc("CCO", raw=True)
library = ["CCO", "CCCO", "c1ccccc1"]
fingerprints = [calc(s, raw=True) for s in library]
scores = np.array(DataStructs.BulkTanimotoSimilarity(query, fingerprints))
assert scores[0] == 1.0
ranked_positions = np.argsort(-scores, kind="stable")
```

Use the same fingerprint configuration for query and reference compounds. Binary
Tanimoto, count-vector similarity, cosine on embeddings, and distances on scaled
continuous descriptors encode different assumptions; do not interchange their
thresholds. Shape descriptors need their own appropriate metric.

## Cache identity and large batches

A single `embeddings_cache.npz` filename is insufficient provenance. Save numeric
features with input IDs and a manifest containing standardized input identity,
configuration/state, model revision/tokenizer/pooling/max length, package versions,
and row order. Validate the manifest before reuse. Load numeric arrays with
`allow_pickle=False`. For large datasets, write each chunk or score it immediately;
retaining all chunks before stacking does not bound total memory.

````
