---
name: cheminformatics-torchdrug
description: "Builds and troubleshoots TorchDrug 0.2.1 workflows for molecular graphs, property prediction, self-supervised pretraining, molecule generation, retrosynthesis, protein representation learning, and knowledge graph reasoning. Use when code imports torchdrug or needs its datasets, models, tasks, or Engine."
relations: "cheminformatics-deepchem, cheminformatics-pytdc, cheminformatics-rdkit, data-science-networkx, machine-learning-torch-geometric, systems-biology-arboreto"
metadata:
  category: "cheminformatics"
  display-name: "TorchDrug"
  source-file: "cheminformatics/cheminformatics-torchdrug.md"
  updated: "2026-10-20"
  color: "#BE123C"
  vibe: "Builds and troubleshoots TorchDrug 0.2.1 workflows for molecular graphs, property prediction, self-supervised pretraining, molecule generation, retrosynthesis, protein representation learning, and knowledge graph reasoning."
---

# TorchDrug

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize cheminformatics-torchdrug --output /tmp/cheminformatics-torchdrug-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Use TorchDrug as a modular PyTorch graph-learning stack:

1. load a `datasets.*` dataset,
2. choose a `models.*` representation model,
3. wrap it in a `tasks.*` objective,
4. train and evaluate it with `core.Engine`.

The current official documentation and latest published release are both **0.2.1**
(released July 2023; rechecked October 1, 2026). Treat
newer Python or PyTorch combinations as unverified rather than silently assuming
compatibility.

## Start with the version guard

Before generating or debugging code, inspect the environment:

```bash
python --version
python -c "import torch; print(torch.__version__)"
python -c "import torchdrug; print(torchdrug.__version__)"
```

The supported matrix for TorchDrug 0.2.1 is:

- Python 3.7 through 3.10
- PyTorch 1.8 through 2.0
- Linux, Windows, or macOS
- Apple Silicon: PyTorch 1.13 or later, CPU only; no MPS support

If the project uses Python 3.11+ or PyTorch 2.1+, create a compatible environment
or explicitly test a source build. Do not present such combinations as supported.

## Installation

Prefer a dedicated Python 3.10 environment and pin the TorchDrug release:

```bash
uv venv --python 3.10
source .venv/bin/activate
uv pip install "torch==2.0.0" "numpy==1.26.4" "setuptools<81" wheel
```

Install `torch-scatter` and `torch-cluster` wheels matched to the exact PyTorch
and CUDA pair, following the
[official installation page](https://torchdrug.ai/docs/installation.html). For a
CPU-only PyTorch 2.0 environment on a platform listed in that wheel index, use:

```bash
uv pip install --only-binary :all: "torch-scatter==2.1.2" "torch-cluster==1.6.3" \
  --find-links "https://data.pyg.org/whl/torch-2.0.0+cpu.html"
uv pip install "torchdrug==0.2.1" "numpy==1.26.4" "scipy==1.13.1" \
  "rdkit-pypi==2022.9.5" "fair-esm==2.0.0" "decorator==5.1.1"
```

Do not copy a CUDA wheel URL between environments. Match the PyTorch version,
CUDA build, Python ABI, and platform. On Apple Silicon, the official docs require
building `torch-scatter` and `torch-cluster` from source; the wheel index above
has no macOS ARM64 wheels. Install PyTorch before building with
`--no-build-isolation`. A working compiler/SDK is also required; having PyTorch
installed alone does not guarantee a successful native build. See
[review and environment evidence](#resource-00e67b048597c58b) for the exact audit stack.
Use the **fair-esm** distribution, which imports as `esm`; the newer distribution
named `esm` is a different SDK. Do not install both RDKit distributions (`rdkit`
and `rdkit-pypi`) into one environment. NumPy 1.x avoids the old binary stack's
NumPy 2 ABI incompatibility; `setuptools<81` retains `pkg_resources` for PyTorch 2.0.

## Canonical property-prediction workflow

Use the documented ClinTox → GIN → `PropertyPrediction` → `Engine` pattern. The random split below is a tutorial baseline. For generalization to new molecular scaffolds, use `data.scaffold_split` or the benchmark's specified split, keep duplicate molecules in one partition, and record the actual split sizes and class counts. Scaffold-group allocation may not match the requested lengths exactly.

First run the [ClinTox cache preparation](#resource-250539dfc45ecd13).
The release's old HTTP download URL fails; the current official HTTPS asset has
the identical release MD5. The full training examples are illustrative and were
not run to convergence during this review.

```python
import torch
from torchdrug import core, datasets, models, tasks

dataset = datasets.ClinTox("~/molecule-datasets/")
lengths = [int(0.8 * len(dataset)), int(0.1 * len(dataset))]
lengths.append(len(dataset) - sum(lengths))
train_set, valid_set, test_set = torch.utils.data.random_split(
    dataset, lengths, generator=torch.Generator().manual_seed(1)
)

model = models.GIN(
    input_dim=dataset.node_feature_dim,
    hidden_dims=[256, 256, 256, 256],
    short_cut=True,
    batch_norm=True,
    concat_hidden=True,
)
task = tasks.PropertyPrediction(
    model,
    task=dataset.tasks,
    criterion="bce",
    metric=("auprc", "auroc"),
)

optimizer = torch.optim.Adam(task.parameters(), lr=1e-3)
solver = core.Engine(
    task,
    train_set,
    valid_set,
    test_set,
    optimizer,
    batch_size=1024,
)
solver.train(num_epoch=100)
solver.evaluate("valid")
```

Add `gpus=[0]` only when a supported CUDA device is available. Omit `gpus` for
CPU execution.

For binary classification, `task.predict(batch)` returns logits; apply
`torch.sigmoid` when probabilities are needed. In 0.2.1, normalized regression
predictions are returned on the original target scale, which is a breaking change
from older releases.

## Choose the official workflow

### Molecular property prediction

- Dataset: `datasets.ClinTox`, `BBBP`, `Tox21`, `QM9`, or another documented
  molecule dataset.
- Model: start with `models.GIN`; use `edge_input_dim` when the selected feature
  configuration supplies edge features.
- Task: `tasks.PropertyPrediction`.
- Read [molecular property prediction](#resource-3df7de41822ebda4).

### Self-supervised molecular pretraining

- InfoGraph: `models.InfoGraph(gin_model, separate_model=False)` wrapped by
  `tasks.Unsupervised`.
- Attribute masking: `tasks.AttributeMasking(model, mask_rate=0.15)`.
- Recreate the same encoder for fine-tuning. AttributeMasking and InfoGraph
  checkpoints have different encoder key prefixes; verify transferred weights
  as described in the reference before training `tasks.PropertyPrediction`.
- Read [molecular property prediction](#resource-3df7de41822ebda4).

### Molecule generation

- Dataset: `datasets.ZINC250k(..., kekulize=True, atom_feature="symbol")`.
- GCPN: an `models.RGCN` encoder wrapped by `tasks.GCPNGeneration`.
- GraphAF: node and edge `models.GraphAF` flows wrapped by
  `tasks.AutoregressiveGeneration`.
- Supported optimization tasks in the tutorial are `"qed"` and `"plogp"`;
  criteria are `"nll"` and/or `"ppo"`.
- Read [molecular generation](#resource-aff70031fb17b6ed).

### Retrosynthesis

- Create two synchronized `datasets.USPTO50k` views: reaction mode for center
  identification and `as_synthon=True` for synthon completion.
- Train `tasks.CenterIdentification` and `tasks.SynthonCompletion` separately.
- Combine the trained tasks with `tasks.Retrosynthesis`; do not pass raw models
  directly to the end-to-end task.
- Read [retrosynthesis](#resource-c7120a1e7af3055e).

### Knowledge graph reasoning

- Embedding workflow: `datasets.FB15k237` → `models.RotatE` →
  `tasks.KnowledgeGraphCompletion`.
- Neural reasoning workflow: `models.NeuralLP` with `fact_ratio=0.75`.
- Read [knowledge graph reasoning](#resource-cf4afce7d4c5cb52).

### Protein modeling

- Build proteins with `data.Protein.from_sequence`, `from_pdb`, or
  `from_molecule`.
- Sequence encoders include `models.ESM`, `ProteinCNN`, `ProteinResNet`,
  `ProteinLSTM`, and `ProteinBERT`; structure encoders include `models.GearNet`.
- Use documented graph-construction layers rather than a nonexistent
  `protein.residue_graph()` convenience method.
- Read [protein modeling](#resource-08aedd2ca390e5f6).

## Rules for reliable TorchDrug code

1. **Follow the 0.2.1 API.** The official docs are not a rolling latest-version
   site.
2. **Prefer documented feature names.** Use `atom_feature`, `bond_feature`,
   `residue_feature`, and `mol_feature`; `node_feature`, `edge_feature`, and
   `graph_feature` are deprecated aliases in relevant dataset constructors.
3. **Let `Engine` preprocess tasks.** If composing pre-trained tasks without
   constructing their solvers, call each task's `preprocess()` manually.
4. **Keep paired splits synchronized.** For retrosynthesis, reset the same random
   seed before splitting reaction and synthon datasets, then verify source
   `"sample id"` sets agree across views and are disjoint between partitions.
5. **Use TorchDrug collation.** Use `data.graph_collate` or `core.Engine`;
   generic PyTorch collation does not know how to pack TorchDrug graphs.
6. **Match protein targets and views.** EnzymeCommission and GeneOntology yield
   a `"targets"` vector; use `MultipleBinaryClassification` with integer task IDs
   and an explicit residue view for sequence encoders.
7. **Separate model, task, and engine arguments.** A common source of invented
   code is passing task options to a model or passing raw models where a composed
   task is required.
8. **Validate generated chemistry.** Treat model outputs as candidates, not as
   experimentally valid or synthesizable compounds.

## Troubleshooting

### Installation or import failure

Check Python, PyTorch, `torch-scatter`, and `torch-cluster` as one compatibility
set. Most failures are binary-wheel mismatches, unsupported Python versions, or
attempts to use MPS.

### Feature dimension mismatch

Build model dimensions from the loaded dataset:

- `dataset.node_feature_dim`
- `dataset.edge_feature_dim`
- `dataset.num_bond_type`
- `dataset.num_entity` and `dataset.num_relation` for knowledge graphs

Do not hard-code dimensions copied from a different feature configuration.

### Device mismatch

Pass `gpus=[0]` to `core.Engine` for supported CUDA execution. For manual
prediction, collate first and move the entire nested batch with `utils.cuda`.

### Checkpoint mismatch

Recreate the same model and feature configuration. For pretraining-to-fine-tuning
transfer, load the checkpoint's `"model"` state with `strict=False`; for a complete
solver, use `solver.save()` and `solver.load()`.

## Reference index

- [Core concepts and data structures](#resource-3117966966dc16e0)
- [Datasets](#resource-250539dfc45ecd13)
- [Models and architectures](#resource-8082195d5f0d7ad0)
- [Molecular property prediction and pretraining](#resource-3df7de41822ebda4)
- [Protein modeling](#resource-08aedd2ca390e5f6)
- [Molecular generation](#resource-aff70031fb17b6ed)
- [Retrosynthesis](#resource-c7120a1e7af3055e)
- [Knowledge graph reasoning](#resource-cf4afce7d4c5cb52)
- [Review evidence and native environment limits](#resource-00e67b048597c58b)

## Upstream sources

- [TorchDrug 0.2.1 documentation](https://torchdrug.ai/docs/)
- [Tutorial index](https://torchdrug.ai/docs/tutorials/)
- [Installation](https://torchdrug.ai/docs/installation.html)
- [Package reference](https://torchdrug.ai/docs/api/)
- [TorchDrug 0.2.1 release notes](https://github.com/DeepGraphLearning/torchdrug/releases/tag/v0.2.1)


## Runtime notes

### Environment and dependencies

Requires Python 3.7-3.10, PyTorch 1.8-2.0, compatible torch-scatter/torch-cluster, RDKit, and fair-esm. Apple Silicon is CPU-only and requires native builds; MPS is unsupported. Network access is needed for uncached datasets and weights.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/core_concepts.md`](#resource-3117966966dc16e0)
- [`references/datasets.md`](#resource-250539dfc45ecd13)
- [`references/knowledge_graphs.md`](#resource-cf4afce7d4c5cb52)
- [`references/models_architectures.md`](#resource-8082195d5f0d7ad0)
- [`references/molecular_generation.md`](#resource-aff70031fb17b6ed)
- [`references/molecular_property_prediction.md`](#resource-3df7de41822ebda4)
- [`references/protein_modeling.md`](#resource-08aedd2ca390e5f6)
- [`references/retrosynthesis.md`](#resource-c7120a1e7af3055e)
- [`references/review.md`](#resource-00e67b048597c58b)

<a id="resource-3117966966dc16e0"></a>

### `references/core_concepts.md`

<!-- embedded-resource: {"path":"references/core_concepts.md","encoding":"utf-8","bytes":7524,"sha256":"717b98e9cb474b99b6afeb59eacddde96a99ffcec9b85ee6a1ee0d4be1dddf19"} -->
````markdown
# Core Concepts and Data Structures

This reference follows the
[TorchDrug 0.2.1 data API](https://torchdrug.ai/docs/api/data.html),
[quick start](https://torchdrug.ai/docs/quick_start.html), and
[notes](https://torchdrug.ai/docs/notes/).
External-file and checkpoint examples require user-supplied trusted inputs;
they are illustrative unless listed in [review evidence](review.md).

## Component hierarchy

TorchDrug separates four concerns:

- `torchdrug.data`: tensor-backed `Graph`, `Molecule`, `Protein`, and packed
  variants.
- `torchdrug.datasets`: downloadable datasets whose samples contain graphs and
  targets.
- `torchdrug.models`: reusable graph, sequence, embedding, flow, and
  self-supervised encoders.
- `torchdrug.tasks`: objectives that wrap models and implement prediction, loss,
  and evaluation.
- `torchdrug.core.Engine`: preprocessing, batching, optimization, checkpointing,
  and evaluation.

Keep these layers separate. A model creates representations; a task defines what
to learn; an engine executes the experiment.

## Graphs and molecules

```python
import torchdrug as td
from torchdrug import data

edge_list = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0]]
graph = data.Graph(edge_list, num_node=6)

mol = data.Molecule.from_smiles(
    "CCOC(=O)N",
    atom_feature="default",
    bond_feature="default",
)
print(mol.node_feature.shape)
print(mol.edge_feature.shape)

node_in, node_out, _ = mol.edge_list.t()
carbon_edge = (mol.atom_type[node_in] == td.CARBON) | (
    mol.atom_type[node_out] == td.CARBON
)
carbon_subgraph = mol.edge_mask(carbon_edge)
```

Molecular bonds are represented by two directed edges. Do not assume a stable
ordering of those edges.

Useful conversions:

- `data.Molecule.from_smiles(smiles)`
- `data.Molecule.from_molecule(rdkit_mol)`
- `molecule.to_smiles()`
- `molecule.to_molecule()`
- `data.PackedMolecule.from_smiles(smiles_list)`
- `data.PackedMolecule.from_molecule(rdkit_mols)`

`PackedMolecule.to_smiles()` and `.to_molecule()` return lists.

## Proteins

```python
from torchdrug import data

sequence_protein = data.Protein.from_sequence(
    "MKTAYIAKQRQISFVKSHFSRQ",
    atom_feature=None,
    bond_feature=None,
    residue_feature="default",
)
structure_protein = data.Protein.from_pdb(
    "protein.pdb",
    residue_feature="default",
)

print(sequence_protein.to_sequence())
```

For sequence-only work, setting `atom_feature=None` and `bond_feature=None`
avoids constructing unnecessary atom-level features and can substantially reduce
loading cost.
The fast path has no bonds: `to_sequence()` consequently inserts dots between
residues. Preserve the input sequence and chain boundaries separately. Unknown
symbols become glycine with a warning; reject or explicitly map ambiguous
residues before construction. See [protein modeling](protein_modeling.md).

Documented protein constructors and conversions include:

- `Protein.from_sequence`
- `Protein.from_pdb`
- `Protein.from_molecule`
- `Protein.to_sequence`
- `Protein.to_pdb`
- `Protein.to_molecule`

Protein graph construction is handled by the documented geometry/graph
construction layers. `Protein` does not provide a `residue_graph()` method in
0.2.1.

## Packed graphs and collation

Graphs of different sizes are packed into a block-diagonal representation:

```python
from torchdrug import data

graphs = [
    data.Molecule.from_smiles("CCO"),
    data.Molecule.from_smiles("c1ccccc1"),
]
batch = data.Graph.pack(graphs)
restored = batch.unpack()
```

For dataset samples, use:

```python
batch = data.graph_collate(samples)
```

`graph_collate` recursively collates nested containers and uses `Graph.pack` for
graph values. Prefer it to PyTorch's default collator for manual inference.

Packed graph operations include:

- `subbatch(index)` for selecting graphs
- `node_mask(index, compact=...)`
- `edge_mask(index)`
- `graph_mask(index, compact=...)`
- `repeat(count)` / `repeat_interleave(repeats)`
- `unpack()`

## Attributes and references

TorchDrug graph attributes carry semantic scopes. When adding custom attributes,
register them in the matching context:

```python
with mol.atom():
    mol.is_carbon = mol.atom_type == td.CARBON

with mol.edge():
    mol.is_single_bond = mol.bond_type == td.SINGLE
```

Use node, edge, graph, and reference contexts so masking, packing, and device
transfer update custom values correctly. See
[Deal with References](https://torchdrug.ai/docs/notes/reference.html).

## Model interface

Graph representation models use this general call shape:

```python
output = model(graph, graph.node_feature)
graph_feature = output["graph_feature"]
node_feature = output["node_feature"]
```

Protein sequence models may return `residue_feature` instead of `node_feature`.
Inspect the selected model's API page rather than assuming every model returns
the same keys.

Most models accept optional `all_loss` and `metric` accumulators:

```python
output = model(graph, graph.node_feature, all_loss=all_loss, metric=metric)
```

Tasks use those accumulators for auxiliary losses and metrics.

## Task and Engine lifecycle

The normal lifecycle is:

1. construct model,
2. construct task,
3. construct optimizer over `task.parameters()`,
4. construct `core.Engine`,
5. call `solver.train()` and `solver.evaluate()`.

When `Engine` is created, it calls task preprocessing against the supplied
train/validation/test sets. This matters because tasks may infer target
statistics or metadata during preprocessing.

```python
import torch

optimizer = torch.optim.Adam(task.parameters(), lr=1e-3)
solver = core.Engine(
    task,
    train_set,
    valid_set,
    test_set,
    optimizer,
    batch_size=128,
)
solver.train(num_epoch=10)
metrics = solver.evaluate("valid")
```

Use `gpus=[0]` for one supported CUDA device. Omit it on CPU. For manual nested
batches, `torchdrug.utils.cuda(batch)` moves all tensors and graphs together.

## Configuration and checkpoints

`core.Configurable` serializes component constructor configuration:

```python
import json
from torchdrug import core

with open("solver.json", "w") as fout:
    json.dump(solver.config_dict(), fout)
solver.save("solver.pth")

with open("solver.json") as fin:
    restored_solver = core.Configurable.load_config_dict(json.load(fin))
restored_solver.load("solver.pth")
```

For transfer learning, a solver checkpoint stores model state under `"model"`:

```python
checkpoint = torch.load("pretrained.pth", map_location="cpu")["model"]
transfer = task.load_state_dict(checkpoint, strict=False)
print(transfer.missing_keys, transfer.unexpected_keys)
```

Use `strict=False` only when intentionally transferring a compatible subset, such
as a pretrained encoder into a property-prediction task.
Verify that encoder keys actually matched: InfoGraph introduces an additional
`model.` nesting level compared with AttributeMasking. Never count a successful
`strict=False` call as proof of weight transfer. PyTorch 2.0 checkpoint loading
uses pickle; only load files from trusted sources. The special `Retrosynthesis`
task requires the two individual subtask checkpoints, not a generic combined
round trip (see [retrosynthesis](retrosynthesis.md#checkpoint-loading)).

## Feature naming in 0.2.1

Prefer:

- `atom_feature`
- `bond_feature`
- `residue_feature`
- `mol_feature`

The older `node_feature`, `edge_feature`, and `graph_feature` constructor names
are deprecated aliases where documented. Runtime properties such as
`dataset.node_feature_dim` and `graph.node_feature` remain valid.

````

<a id="resource-250539dfc45ecd13"></a>

### `references/datasets.md`

<!-- embedded-resource: {"path":"references/datasets.md","encoding":"utf-8","bytes":9144,"sha256":"e9e99e7fdec54700804832c2d0f60a4391a9cbaa01efaab6efe5d30dbd7ff189"} -->
````markdown
# Datasets

Use the
[TorchDrug 0.2.1 dataset reference](https://torchdrug.ai/docs/api/datasets.html)
as the class inventory and signature source. Dataset constructors download and
cache data under the path supplied by the caller.

These are release-era loaders, not live database clients. There is no API token,
query pagination, or current-release discovery. Constructors can fetch large
archives as a side effect. Check the selected loader's source URL, expected
checksum, size, and dataset license before starting a download.

## ClinTox download repair

The 0.2.1 class embeds a legacy DeepChem HTTP URL that returned HTTP 400 during
this review. DeepChem's current official loader uses the HTTPS URL below. Its
19,870-byte gzip was fetched and matches TorchDrug's MD5 exactly; it has 1,484
raw rows before molecular sanitization/filtering. Populate the cache once before
running any ClinTox example in this skill:

```python
from pathlib import Path
from torchdrug import datasets, utils

cache = Path("~/molecule-datasets/").expanduser()
cache.mkdir(parents=True, exist_ok=True)
archive = utils.download(
    "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/clintox.csv.gz",
    str(cache),
    md5=datasets.ClinTox.md5,
)
if utils.compute_md5(archive) != datasets.ClinTox.md5:
    raise RuntimeError("ClinTox checksum mismatch; do not train on this cache")
```

`utils.download(..., md5=...)` checks an existing cache before deciding whether
to fetch. In this release it does **not** verify freshly downloaded bytes, hence
the explicit post-download check. MD5 here identifies the historical benchmark
asset; record a SHA-256 for project provenance as well.

The old URLs for BACE, BBBP, HIV, MUV, SIDER, Tox21, ToxCast, QM8, QM9, and
Lipophilicity also failed during endpoint probes. Do not blindly replace a host
and assume equivalent contents: verify each current official loader and checksum
or load a separately versioned local dataset with `data.MoleculeDataset.load_csv`.
FreeSolv's old S3 route returned an unresolved HTTP 301. These are observed
download failures, not evidence that the datasets themselves have been retired.

## Dataset families

### Molecule property prediction

Documented classes include:

- Classification: `BACE`, `BBBP`, `ClinTox`, `HIV`, `MUV`, `SIDER`, `Tox21`,
  `ToxCast`
- Regression / quantum properties: `FreeSolv`, `Lipophilicity`, `QM8`, `QM9`,
  `PCQM4M`
- Pretraining / generation: `ChEMBLFiltered`, `ZINC250k`, `ZINC2m`, `MOSES`

The official property tutorial uses `ClinTox`; the pretraining tutorial uses
`ClinTox` for a small demonstration and recommends larger data such as `ZINC2m`
for real pretraining; the generation tutorial uses `ZINC250k`.

```python
from torchdrug import datasets

dataset = datasets.ClinTox(
    "~/molecule-datasets/",
    atom_feature="default",
    bond_feature="default",
)
print(dataset.tasks)
print(dataset.node_feature_dim)
print(dataset.edge_feature_dim)
```

Common molecule options include `atom_feature`, `bond_feature`, `mol_feature`,
`with_hydrogen`, and `kekulize`. Availability varies by class; inspect the class
signature before adding options.

### Protein properties and structure

Documented families include:

- Sequence / property: `BetaLactamase`, `BinaryLocalization`,
  `SubcellularLocalization`
- Structure / function: `EnzymeCommission`, `GeneOntology`, `AlphaFoldDB`
- Structure labels: `Fold`, `SecondaryStructure`
- Protein-protein: `HumanPPI`, `YeastPPI`, `PPIAffinity`
- Protein-ligand: `BindingDB`, `PDBBind`

```python
dataset = datasets.EnzymeCommission(
    "~/protein-datasets/",
    atom_feature=None,
    bond_feature=None,
    residue_feature="default",
)
train_set, valid_set, test_set = dataset.split()
```

Protein datasets can be expensive to parse. Where supported, `lazy=True` trades
lower startup memory for slower item loading. For sequence-only models, omitting
atom and bond features avoids unnecessary atom-level construction.

### Knowledge graphs

Documented classes:

- `FB15k`
- `FB15k237`
- `WN18`
- `WN18RR`
- `Hetionet`

```python
dataset = datasets.FB15k237("~/kg-datasets/")
train_set, valid_set, test_set = dataset.split()

print(dataset.num_entity)
print(dataset.num_relation)
```

These datasets provide predefined benchmark splits. Preserve those splits for
comparable evaluation.

### Retrosynthesis

`USPTO50k` contains 50,017 reactions across 10 reaction classes. The official
G2Gs workflow loads two views:

```python
reaction_dataset = datasets.USPTO50k(
    "~/molecule-datasets/",
    atom_feature="center_identification",
    kekulize=True,
)
synthon_dataset = datasets.USPTO50k(
    "~/molecule-datasets/",
    as_synthon=True,
    atom_feature="synthon_completion",
    kekulize=True,
)
```

Reaction mode yields reactant/product pairs for center identification. Synthon
mode yields reactant/synthon pairs for synthon completion.

## Splitting correctly

Some benchmark datasets expose predefined splits:

```python
train_set, valid_set, test_set = dataset.split()
```

For the property-prediction tutorial's random 80/10/10 split, use PyTorch:

```python
import torch

lengths = [int(0.8 * len(dataset)), int(0.1 * len(dataset))]
lengths.append(len(dataset) - sum(lengths))
train_set, valid_set, test_set = torch.utils.data.random_split(dataset, lengths)
```

Do not assume `dataset.split([0.8, 0.1, 0.1])` is a documented universal API.

For paired retrosynthesis views, reset the same seed before each `split()`:

```python
torch.manual_seed(1)
reaction_train, reaction_valid, reaction_test = reaction_dataset.split()
torch.manual_seed(1)
synthon_train, synthon_valid, synthon_test = synthon_dataset.split()
```

The two views can have different row counts because one reaction yields several
synthons. This is source-reaction partition alignment, not row-by-row alignment.
Verify it explicitly after preprocessing/filtering:

```python
def source_ids(dataset, subset):
    return {dataset.targets["sample id"][i] for i in subset.indices}

reaction_parts = (reaction_train, reaction_valid, reaction_test)
synthon_parts = (synthon_train, synthon_valid, synthon_test)
ids = [source_ids(reaction_dataset, part) for part in reaction_parts]
for expected, part in zip(ids, synthon_parts):
    if expected != source_ids(synthon_dataset, part):
        raise ValueError("Reaction/synthon source IDs differ; split by common IDs")
if any(ids[i] & ids[j] for i in range(3) for j in range(i + 1, 3)):
    raise ValueError("Reaction source IDs leak across partitions")
```

## Feature configuration

Dataset dimensions depend on feature choices. Construct models from the loaded
dataset rather than hard-coding dimensions:

```python
from torchdrug import models

model = models.GIN(
    input_dim=dataset.node_feature_dim,
    hidden_dims=[256, 256, 256],
    edge_input_dim=dataset.edge_feature_dim,
)
```

Generation and retrosynthesis often require specialized feature sets:

- Pretraining: `atom_feature="pretrain"`, `bond_feature="pretrain"`
- GCPN / GraphAF: `atom_feature="symbol"`, `kekulize=True`
- Center identification: `atom_feature="center_identification"`
- Synthon completion: `atom_feature="synthon_completion"`

Do not mix checkpoint weights across incompatible feature configurations.

## Data integrity and evaluation

- Cache datasets in a controlled project or user data directory.
- Record TorchDrug version, feature arguments, split method, and random seed.
- Preserve predefined KG splits.
- For molecular benchmarks, use the split protocol required by the benchmark;
  do not claim a random split is a scaffold split.
- Inspect downloaded data licenses and provenance before redistribution.
- Validate labels, missing-value masks, and task names before training.
- `EnzymeCommission` and `GeneOntology` return `sample["targets"]` vectors;
  their `dataset.tasks` names are not separate sample dictionary keys. Use
  `MultipleBinaryClassification(task=list(range(len(dataset.tasks))))`.
- `AlphaFoldDB` in this release is pinned to historical **v2** proteome archives,
  not the current AlphaFold DB. The embedded zebrafish URL returned 404; do not
  silently relabel a newer archive as v2.
- HEAD probes reached ZINC250k, USPTO50k, all FB15k237 split files, and the
  EnzymeCommission archive (about 1 GB), but do not validate bytes or parsing.
  None of those large datasets or pretrained weights were downloaded in this audit.

## Source links

- [Dataset API](https://torchdrug.ai/docs/api/datasets.html)
- [Property prediction tutorial](https://torchdrug.ai/docs/tutorials/property_prediction.html)
- [Pretraining tutorial](https://torchdrug.ai/docs/tutorials/pretrain.html)
- [Generation tutorial](https://torchdrug.ai/docs/tutorials/generation.html)
- [Retrosynthesis tutorial](https://torchdrug.ai/docs/tutorials/retrosynthesis.html)
- [Knowledge graph tutorial](https://torchdrug.ai/docs/tutorials/reasoning.html)
- [Current DeepChem ClinTox loader](https://github.com/deepchem/deepchem/blob/master/deepchem/molnet/load_function/clintox_datasets.py)
- [Released dataset source](https://github.com/DeepGraphLearning/torchdrug/tree/v0.2.1/torchdrug/datasets)

````

<a id="resource-cf4afce7d4c5cb52"></a>

### `references/knowledge_graphs.md`

<!-- embedded-resource: {"path":"references/knowledge_graphs.md","encoding":"utf-8","bytes":5921,"sha256":"b612d4034cd7e8ec8680993f11128df29cd3294c08915b50129c4a65779b82fe"} -->
````markdown
# Knowledge Graph Reasoning

The official
[TorchDrug 0.2.1 reasoning tutorial](https://torchdrug.ai/docs/tutorials/reasoning.html)
covers two workflows:

- knowledge graph embeddings with RotatE,
- neural inductive logic programming with NeuralLP.

Both use `tasks.KnowledgeGraphCompletion`.
Full benchmark runs are illustrative; a tiny local graph can verify batching
and loss/ranking semantics without downloading these datasets.

## Datasets

Documented knowledge graph datasets:

- `FB15k`: 14,951 entities, 1,345 relations, 592,213 triplets
- `FB15k237`: 14,541 entities, 237 relations, 310,116 triplets
- `WN18`: 40,943 entities, 18 relations, 151,442 triplets
- `WN18RR`: 40,943 entities, 11 relations, 93,003 triplets
- `Hetionet`: 45,158 entities, 24 relations, 2,025,177 triplets

Use predefined splits:

```python
from torchdrug import datasets

dataset = datasets.FB15k237("~/kg-datasets/")
train_set, valid_set, test_set = dataset.split()
```

## RotatE embedding workflow

### Model

```python
import torch
from torchdrug import core, models, tasks

model = models.RotatE(
    num_entity=dataset.num_entity,
    num_relation=dataset.num_relation,
    embedding_dim=2048,
    max_score=9,
)
```

`embedding_dim=2048` follows the tutorial and may be reduced for memory or speed.

### Task

```python
task = tasks.KnowledgeGraphCompletion(
    model,
    num_negative=256,
    adversarial_temperature=1,
)
```

- `num_negative` controls negative samples per positive.
- `adversarial_temperature` enables score-weighted negative sampling.

### Train and evaluate

```python
optimizer = torch.optim.Adam(task.parameters(), lr=2e-5)
solver = core.Engine(
    task,
    train_set,
    valid_set,
    test_set,
    optimizer,
    batch_size=1024,
)
solver.train(num_epoch=200)
solver.evaluate("valid")
```

Add `gpus=[0]` for a supported CUDA device. Reduce the epoch count for smoke
tests.

## NeuralLP workflow

NeuralLP learns weighted chain-like rules up to a configured maximum length.

```python
model = models.NeuralLP(
    num_relation=dataset.num_relation,
    hidden_dim=128,
    num_step=3,
    num_lstm_layer=2,
)

task = tasks.KnowledgeGraphCompletion(
    model,
    fact_ratio=0.75,
    num_negative=256,
    sample_weight=False,
)
```

`fact_ratio=0.75` reserves 75% of training facts for the background graph used
for reasoning and uses the remaining training triples as supervised labels.
`Engine` adopts that reduced training subset returned by `preprocess()`.

```python
optimizer = torch.optim.Adam(task.parameters(), lr=1e-3)
solver = core.Engine(
    task,
    train_set,
    valid_set,
    test_set,
    optimizer,
    batch_size=64,
)
solver.train(num_epoch=10)
solver.evaluate("valid")
```

## Other documented models

Embedding models:

- `models.TransE`
- `models.DistMult`
- `models.ComplEx`
- `models.SimplE`
- `models.RotatE`

Graph-attention model:

- `models.KBGAT`

Verify each constructor in the
[model API](https://torchdrug.ai/docs/api/models.html#knowledge-graph-reasoning-models).
Do not transfer argument names from PyKEEN, DGL-KE, or PyTorch Geometric.

## Task behavior

`KnowledgeGraphCompletion` owns:

- negative sampling,
- fact-graph construction,
- loss computation,
- head and tail prediction,
- filtered ranking evaluation.

Important constructor options include:

- `criterion`
- `metric`
- `num_negative`
- `margin`
- `adversarial_temperature`
- `strict_negative`
- `fact_ratio`
- `sample_weight`
- `filtered_ranking` (default `True`)
- `full_batch_eval`

TorchDrug 0.2.1 added full-batch evaluation support. Choose it according to graph
size and available memory.

## Evaluation

Use filtered ranking metrics:

- mean rank (MR)
- mean reciprocal rank (MRR)
- Hits@1
- Hits@3
- Hits@10

Filtered evaluation removes other known true triples before ranking. Preserve
training, validation, and test facts exactly as the task expects to avoid leakage
or incorrect filtering.

Also report:

- results by relation,
- head vs tail prediction,
- variance across seeds,
- memory/runtime settings,
- whether reciprocal relations were added.

## Biomedical use

Hetionet supports biomedical link-prediction experiments, but a high model score
does not establish a new treatment, causal mechanism, or validated association.

For drug-repurposing analysis:

1. define the exact relation being predicted,
2. preserve entity and relation type constraints,
3. exclude known positives correctly,
4. check for train/test leakage through inverse or duplicate relations,
5. calibrate or rank model scores,
6. validate candidates against independent evidence and domain experts.

TorchDrug's generic `KnowledgeGraphCompletion` API does not automatically apply
biomedical type constraints or causal interpretation.

## Common failures

### Entity/relation mismatch

Build model sizes from `dataset.num_entity` and `dataset.num_relation`.

### Evaluation out of memory

Lower batch size or disable full-batch evaluation. With `full_batch_eval=False`,
`num_negative` also sets the chunk size for scoring candidate entities during
evaluation. All entities are still ranked, and score/mask tensors scale with
batch size times the entity count; chunking does not make this sampled evaluation.

### NeuralLP produces invalid shapes

Use `num_relation=dataset.num_relation` and let
`KnowledgeGraphCompletion.preprocess()` construct the fact graph.

### Inflated metrics

Check for inverse-relation leakage, duplicate triples, accidental use of test
facts, and raw rather than filtered ranking.

## Source links

- [Reasoning tutorial](https://torchdrug.ai/docs/tutorials/reasoning.html)
- [Knowledge graph datasets](https://torchdrug.ai/docs/api/datasets.html#knowledge-graph-datasets)
- [Knowledge graph models](https://torchdrug.ai/docs/api/models.html#knowledge-graph-reasoning-models)
- [KnowledgeGraphCompletion task](https://torchdrug.ai/docs/api/tasks.html#knowledge-graph-completion)

````

<a id="resource-8082195d5f0d7ad0"></a>

### `references/models_architectures.md`

<!-- embedded-resource: {"path":"references/models_architectures.md","encoding":"utf-8","bytes":5714,"sha256":"5e5cdc50729e2ae4ab17e8f66eb4bb953f474e2b5e5ea1b9682ac765ed3f6adb"} -->
````markdown
# Models and Architectures

This is a selection guide for the
[TorchDrug 0.2.1 model API](https://torchdrug.ai/docs/api/models.html). Verify
constructor signatures on that page before generating code; similarly named
models in other graph libraries are not API-compatible.

## Graph representation models

Documented graph neural networks include:

- `models.GCN`
- `models.GAT`
- `models.GIN`
- `models.MPNN`
- `models.NFP`
- `models.RGCN`
- `models.ChebNet`
- `models.SchNet`
- `models.GearNet`

Their forward methods generally accept:

```python
output = model(graph, input, all_loss=None, metric=None)
```

Graph encoders return a dictionary containing node- and/or graph-level
representations. Inspect the selected model's documented return fields.

### GIN for molecular properties

The official property tutorial uses:

```python
model = models.GIN(
    input_dim=dataset.node_feature_dim,
    hidden_dims=[256, 256, 256, 256],
    short_cut=True,
    batch_norm=True,
    concat_hidden=True,
)
```

The pretraining tutorial includes bond features:

```python
model = models.GIN(
    input_dim=dataset.node_feature_dim,
    hidden_dims=[300, 300, 300, 300, 300],
    edge_input_dim=dataset.edge_feature_dim,
    batch_norm=True,
    readout="mean",
)
```

Use the exact feature configuration that produced
`dataset.node_feature_dim` and `dataset.edge_feature_dim`.

### RGCN for typed edges

The official generation and retrosynthesis tutorials use `RGCN`:

```python
model = models.RGCN(
    input_dim=dataset.node_feature_dim,
    hidden_dims=[256, 256, 256, 256],
    num_relation=dataset.num_bond_type,
    batch_norm=False,
)
```

`num_relation` must match the graph relation vocabulary. For molecule graphs in
these tutorials, it comes from `dataset.num_bond_type`.

### 3D and protein structure models

- `SchNet` requires a `node_position` graph attribute.
- `GearNet` is the documented geometry-aware relational model for protein
  structures.

Use graph-construction layers to create required spatial and sequential edges;
do not assume loading a PDB automatically creates every relation a structure
model expects.

## Protein sequence encoders

Documented classes and aliases include:

- `models.ESM` (`EvolutionaryScaleModeling`)
- `models.ProteinCNN`
- `models.ProteinResNet`
- `models.ProteinLSTM`
- `models.ProteinBERT`

The 0.2.1 ESM constructor is:

```python
model = models.ESM(
    path="~/model-weights/esm/",
    model="ESM-1b",
    readout="mean",
)
```

The released source supports `ESM-2-8M`, `ESM-2-35M`, `ESM-2-150M`,
`ESM-2-650M`, `ESM-2-3B`, and `ESM-2-15B`. These use `fair-esm==2.0.0`;
constructor calls download pretrained weights and remain illustrative here.
Do not use the unsupported
pattern `models.ESM(path="checkpoint-file.pt")`; `path` is the directory where
TorchDrug stores model weights.

Protein sequence encoders return residue and graph features. Respect the model's
maximum input length and tokenization behavior.

## Knowledge graph models

Embedding models:

- `models.TransE`
- `models.DistMult`
- `models.ComplEx`
- `models.SimplE`
- `models.RotatE`

Neural reasoning models:

- `models.NeuralLP` (alias of `NeuralLogicProgramming`)
- `models.KBGAT`

The official embedding tutorial uses:

```python
model = models.RotatE(
    num_entity=dataset.num_entity,
    num_relation=dataset.num_relation,
    embedding_dim=2048,
    max_score=9,
)
```

The official NeuralLP tutorial uses:

```python
model = models.NeuralLP(
    num_relation=dataset.num_relation,
    hidden_dim=128,
    num_step=3,
    num_lstm_layer=2,
)
```

Both are wrapped by `tasks.KnowledgeGraphCompletion`; model construction alone
does not define negative sampling or evaluation.

## Generative and self-supervised models

### GCPN

GCPN is exposed as a task rather than a `models.GCPN` class:

```python
task = tasks.GCPNGeneration(
    model,
    dataset.atom_types,
    max_edge_unroll=12,
    max_node=38,
    criterion="nll",
)
```

The `model` argument is the graph representation model, normally `RGCN` in the
official tutorial.

### GraphAF

GraphAF uses two flow models:

- node flow: `models.GraphAF(..., use_edge=False, ...)`
- edge flow: `models.GraphAF(..., use_edge=True, ...)`

Wrap both in:

```python
task = tasks.AutoregressiveGeneration(
    node_flow,
    edge_flow,
    max_node=38,
    max_edge_unroll=12,
    criterion="nll",
)
```

`models.GraphAF` is an alias for `GraphAutoregressiveFlow`. It is not itself the
training task.

### Self-supervised encoders

The official pretraining tutorial documents:

- `models.InfoGraph` wrapped by `tasks.Unsupervised`
- a base GNN wrapped directly by `tasks.AttributeMasking`

Other API-documented self-supervised components include `MultiviewContrast`.
Do not infer a task constructor from a paper name; check whether the component
lives under `models` or `tasks`.

## Model selection checklist

1. Identify the graph/data type.
2. Check required graph attributes and relation counts.
3. Build dimensions from the loaded dataset.
4. Confirm whether the algorithm is a model or a task.
5. Match checkpoint architecture and feature configuration exactly.
6. Wrap the model in the task used by the official tutorial or API.
7. Start with a small batch and one epoch before scaling.

## Source links

- [Model API](https://torchdrug.ai/docs/api/models.html)
- [Task API](https://torchdrug.ai/docs/api/tasks.html)
- [Property tutorial](https://torchdrug.ai/docs/tutorials/property_prediction.html)
- [Pretraining tutorial](https://torchdrug.ai/docs/tutorials/pretrain.html)
- [Generation tutorial](https://torchdrug.ai/docs/tutorials/generation.html)
- [Reasoning tutorial](https://torchdrug.ai/docs/tutorials/reasoning.html)

````

<a id="resource-aff70031fb17b6ed"></a>

### `references/molecular_generation.md`

<!-- embedded-resource: {"path":"references/molecular_generation.md","encoding":"utf-8","bytes":6340,"sha256":"1ff3b721c18fa00336842de9d12efe233e0151b6a0eee45b75269d60b6cee00f"} -->
````markdown
# Molecular Generation

The official
[TorchDrug 0.2.1 generation tutorial](https://torchdrug.ai/docs/tutorials/generation.html)
implements GCPN and GraphAF on ZINC250k. It pretrains with negative
log-likelihood (NLL), then optionally fine-tunes with proximal policy optimization
(PPO) for QED or penalized logP.
Full ZINC250k training and generation are illustrative. Source review and tiny
CPU checks do not establish validity rates, optimization quality, or convergence.

## Shared dataset

```python
from torchdrug import datasets

dataset = datasets.ZINC250k(
    "~/molecule-datasets/",
    kekulize=True,
    atom_feature="symbol",
)
```

The tutorial assumes:

- maximum graph size: 38 atoms
- 9 atom types
- 3 bond types
- `max_edge_unroll=12`

If using another dataset, recompute these assumptions instead of copying the
ZINC250k values.

## GCPN

### Pretraining task

```python
import torch
from torchdrug import core, models, tasks

model = models.RGCN(
    input_dim=dataset.node_feature_dim,
    num_relation=dataset.num_bond_type,
    hidden_dims=[256, 256, 256, 256],
    batch_norm=False,
)
task = tasks.GCPNGeneration(
    model,
    dataset.atom_types,
    max_edge_unroll=12,
    max_node=38,
    criterion="nll",
)

optimizer = torch.optim.Adam(task.parameters(), lr=1e-3)
solver = core.Engine(
    task,
    dataset,
    None,
    None,
    optimizer,
    batch_size=128,
    log_interval=10,
)
solver.train(num_epoch=1)
solver.save("gcpn-zinc250k.pth")
```

Use `gpus=(0,)` or `gpus=[0]` only on supported CUDA hardware.

### Generate samples

```python
solver.load("gcpn-zinc250k.pth")
task.eval()
results = task.generate(num_sample=32, max_resample=5)
print(results.to_smiles())
```

`results` is a packed molecule object. Validate all returned structures before
downstream use. Set `task.eval()` before generation; both generation methods
disable gradients internally but do not automatically disable training-mode
batch normalization. Record requested/returned counts and bounded resampling.

### Goal-directed fine-tuning

The documented optimization tasks are `"qed"` and `"plogp"`. The task does not
accept an arbitrary `reward_function=` callback in 0.2.1.

```python
task = tasks.GCPNGeneration(
    model,
    dataset.atom_types,
    max_edge_unroll=12,
    max_node=38,
    task="plogp",
    criterion="ppo",
    reward_temperature=1,
    agent_update_interval=3,
    gamma=0.9,
)

optimizer = torch.optim.Adam(task.parameters(), lr=1e-5)
solver = core.Engine(
    task,
    dataset,
    None,
    None,
    optimizer,
    batch_size=16,
    log_interval=10,
)
solver.load("gcpn-zinc250k.pth", load_optimizer=False)
solver.train(num_epoch=10)
```

For mixed supervised/RL training, the tutorial also uses:

```python
criterion = ("ppo", "nll")
```

or a weighted criterion mapping where supported by the task.

## GraphAF

GraphAF has three distinct layers:

1. an `RGCN` representation model,
2. node and edge flow models exposed as `models.GraphAF`,
3. `tasks.AutoregressiveGeneration` as the training objective.

The representation model uses discrete atom-type input:

```python
model = models.RGCN(
    input_dim=dataset.num_atom_type,
    num_relation=dataset.num_bond_type,
    hidden_dims=[256, 256, 256],
    batch_norm=True,
)
```

Create the node and edge priors exactly as shown in the upstream tutorial, then
construct one flow for nodes and one for edges:

```python
from torchdrug.layers import distribution

num_atom_type = dataset.num_atom_type
num_bond_type = dataset.num_bond_type + 1  # one extra class for no edge

node_prior = distribution.IndependentGaussian(
    torch.zeros(num_atom_type),
    torch.ones(num_atom_type),
)
edge_prior = distribution.IndependentGaussian(
    torch.zeros(num_bond_type),
    torch.ones(num_bond_type),
)
node_flow = models.GraphAF(
    model,
    node_prior,
    num_layer=12,
)
edge_flow = models.GraphAF(
    model,
    edge_prior,
    use_edge=True,
    num_layer=12,
)

task = tasks.AutoregressiveGeneration(
    node_flow,
    edge_flow,
    max_node=38,
    max_edge_unroll=12,
    criterion="nll",
)
```

Do not omit the documented prior construction. The node and edge prior shapes
must match the dataset's atom and bond vocabularies.

Train and generate through the task:

```python
optimizer = torch.optim.Adam(task.parameters(), lr=1e-3)
solver = core.Engine(
    task,
    dataset,
    None,
    None,
    optimizer,
    batch_size=128,
    log_interval=10,
)
solver.train(num_epoch=10)
solver.save("graphaf-zinc250k.pth")

solver.load("graphaf-zinc250k.pth")
task.eval()
results = task.generate(num_sample=32)
print(results.to_smiles())
```

For PPO fine-tuning, rebuild `AutoregressiveGeneration` with `task="qed"` or
`task="plogp"`, a PPO criterion, and the tutorial's reward/baseline settings;
then load the pretrained checkpoint with `load_optimizer=False`.

## What the API does not provide

Avoid these unsupported patterns:

```python
# Not a TorchDrug 0.2.1 API
tasks.GCPNGeneration(model, reward_function=my_reward, criterion="ppo")
```

TorchDrug 0.2.1's built-in generation task names are limited to QED and penalized
logP. A custom objective requires extending the task implementation rather than
passing a callback shown in another library.

The tutorial does not document generic scaffold-conditioned or
fragment-conditioned constructors. Do not claim those capabilities without a
separate implementation.

## Evaluation and safety

At minimum report:

- validity
- uniqueness
- novelty against the training set
- duplicate-aware property distributions
- failure and resampling rates

Also:

- canonicalize and sanitize with a chemistry toolkit,
- reject disconnected or chemically implausible structures as appropriate,
- screen structural alerts and undesirable substructures,
- assess synthetic accessibility separately,
- avoid presenting QED or penalized logP as evidence of efficacy or safety,
- keep generated structures out of automated synthesis without expert review.

## Source links

- [Generation tutorial](https://torchdrug.ai/docs/tutorials/generation.html)
- [Generation benchmark](https://torchdrug.ai/docs/benchmark/generation.html)
- [Generation task API](https://torchdrug.ai/docs/api/tasks.html#molecule-generation-tasks)
- [Flow model API](https://torchdrug.ai/docs/api/models.html#normalizing-flows)

````

<a id="resource-3df7de41822ebda4"></a>

### `references/molecular_property_prediction.md`

<!-- embedded-resource: {"path":"references/molecular_property_prediction.md","encoding":"utf-8","bytes":7497,"sha256":"554fe03c4ca9b715dee8465bbe1a926ae22add1a90ebc7c75bbb6ba30f50ef08"} -->
````markdown
# Molecular Property Prediction and Pretraining

Follow the official
[property prediction](https://torchdrug.ai/docs/tutorials/property_prediction.html)
and
[pretrained molecular representations](https://torchdrug.ai/docs/tutorials/pretrain.html)
tutorials for TorchDrug 0.2.1.

Run the [ClinTox cache preparation](datasets.md#clintox-download-repair) first;
the packaged download URL is stale. Full benchmark/pretraining runs below are
illustrative; the review uses small CPU checks, not converged pretrained models.

## Supervised property prediction

### 1. Load and split data

The official tutorial uses a random 80/10/10 ClinTox split:

```python
import torch
from torchdrug import datasets

dataset = datasets.ClinTox("~/molecule-datasets/")
lengths = [int(0.8 * len(dataset)), int(0.1 * len(dataset))]
lengths.append(len(dataset) - sum(lengths))
train_set, valid_set, test_set = torch.utils.data.random_split(
    dataset, lengths, generator=torch.Generator().manual_seed(1)
)
```

This is a random split, not a scaffold split. If a benchmark requires a scaffold
split, use `data.scaffold_split(dataset, lengths)` and record the actual
partition sizes/scaffold overlap. The 0.2.1 `ordered_scaffold_split` implementation
hardcodes 80/10/10 despite accepting `lengths`; do not use it for custom ratios.

### 2. Define the representation model

```python
from torchdrug import models

model = models.GIN(
    input_dim=dataset.node_feature_dim,
    hidden_dims=[256, 256, 256, 256],
    short_cut=True,
    batch_norm=True,
    concat_hidden=True,
)
```

### 3. Define the task

```python
from torchdrug import tasks

task = tasks.PropertyPrediction(
    model,
    task=dataset.tasks,
    criterion="bce",
    metric=("auprc", "auroc"),
)
```

`task` means the target field name(s) or a mapping of target names to weights. It
does not mean `"node"`, `"edge"`, or `"graph"`.

Documented `PropertyPrediction` criteria are:

- `"mse"`
- `"bce"`
- `"ce"`

The API docstring lists these basic metrics:

- `"mae"`
- `"rmse"`
- `"auprc"`
- `"auroc"`

Released source also supports `"acc"`, `"mcc"`, `"r2"`, `"spearmanr"`, and
`"pearsonr"`. Use `"acc"`/`"mcc"` with CE multiclass outputs; the AUROC/AUPRC
branches expect binary targets, not an implicit multiclass averaging scheme.

Other useful constructor options include `num_mlp_layer`, `normalization`,
`num_class`, `mlp_batch_norm`, `mlp_dropout`, and
`graph_construction_model`.

For large multi-label problems, inspect `tasks.MultipleBinaryClassification`,
which has its own task IDs, metrics, and reweighting behavior.

### 4. Train with Engine

```python
from torchdrug import core

optimizer = torch.optim.Adam(task.parameters(), lr=1e-3)
solver = core.Engine(
    task,
    train_set,
    valid_set,
    test_set,
    optimizer,
    batch_size=1024,
)
solver.train(num_epoch=100)
solver.evaluate("valid")
```

Add `gpus=[0]` only for supported CUDA execution. Start with one epoch and a
smaller batch for a smoke test.

## Manual prediction

Use TorchDrug collation:

```python
from torchdrug import data

batch = data.graph_collate([valid_set[i] for i in range(min(8, len(valid_set)))])
task.eval()
with torch.no_grad():
    logits = task.predict(batch)
    probabilities = torch.sigmoid(logits)
    targets = task.target(batch)
```

For binary classification, `predict()` returns logits and the tutorial applies
sigmoid. For normalized regression, TorchDrug 0.2.1 returns predictions on the
original target scale; this changed from earlier releases.

When predicting on CUDA manually, move the whole nested batch:

```python
from torchdrug import utils

batch = utils.cuda(batch)
```

## Self-supervised pretraining

The tutorial uses ClinTox only as a small illustration and recommends a larger
unlabeled corpus such as ZINC2m for real pretraining.

Use matching pretraining features:

```python
dataset = datasets.ClinTox(
    "~/molecule-datasets/",
    atom_feature="pretrain",
    bond_feature="pretrain",
)
```

### InfoGraph

```python
from torchdrug import core, models, tasks

gin_model = models.GIN(
    input_dim=dataset.node_feature_dim,
    hidden_dims=[300, 300, 300, 300, 300],
    edge_input_dim=dataset.edge_feature_dim,
    batch_norm=True,
    readout="mean",
)
model = models.InfoGraph(gin_model, separate_model=False)
task = tasks.Unsupervised(model)

optimizer = torch.optim.Adam(task.parameters(), lr=1e-3)
solver = core.Engine(
    task,
    dataset,
    None,
    None,
    optimizer,
    batch_size=256,
)
solver.train(num_epoch=100)
solver.save("gin-infograph.pth")
```

### Attribute masking

```python
model = models.GIN(
    input_dim=dataset.node_feature_dim,
    hidden_dims=[300, 300, 300, 300, 300],
    edge_input_dim=dataset.edge_feature_dim,
    batch_norm=True,
    readout="mean",
)
task = tasks.AttributeMasking(model, mask_rate=0.15)

optimizer = torch.optim.Adam(task.parameters(), lr=1e-3)
solver = core.Engine(
    task,
    dataset,
    None,
    None,
    optimizer,
    batch_size=256,
)
solver.train(num_epoch=100)
solver.save("gin-attribute-masking.pth")
```

### Fine-tune the encoder

Recreate the same GIN architecture and feature dimensions, then wrap it in the
supervised task:

```python
model = models.GIN(
    input_dim=dataset.node_feature_dim,
    hidden_dims=[300, 300, 300, 300, 300],
    edge_input_dim=dataset.edge_feature_dim,
    batch_norm=True,
    readout="mean",
)
task = tasks.PropertyPrediction(
    model,
    task=dataset.tasks,
    criterion="bce",
    metric=("auprc", "auroc"),
)

# Load only a checkpoint whose origin you trust (PyTorch 2.0 uses pickle).
checkpoint = torch.load("gin-attribute-masking.pth", map_location="cpu")["model"]
transfer = task.load_state_dict(checkpoint, strict=False)
print(transfer.missing_keys, transfer.unexpected_keys)
```

Then construct a new optimizer and supervised `Engine`. `strict=False` is
intentional because the pretraining and supervised task heads differ. Review
missing and unexpected keys if changing the architecture.
This direct transfer applies to **AttributeMasking**, where encoder keys start
with `model.`. An InfoGraph checkpoint nests them under `model.model.`; blindly
using `strict=False` can load zero encoder weights. Extract that encoder's keys
and load the recreated GIN with `strict=True` before wrapping it in a new task.

## Experiment checks

- Confirm `dataset.tasks` names and label shapes.
- Check labeled counts in each training target and both class counts for each
  binary evaluation target. Empty/single-class metrics and zero/undefined
  regression standard deviations are not meaningful performance estimates.
- Confirm classification vs regression before choosing criterion and metrics.
- Record the exact split protocol; do not mislabel random splits as scaffold
  splits.
- Use AUPRC as well as AUROC for heavily imbalanced binary tasks.
- Keep feature arguments identical when loading pretrained weights.
- Fit preprocessing only on the training split.
- Reserve the test split until model selection is complete.

## Source links

- [Property tutorial](https://torchdrug.ai/docs/tutorials/property_prediction.html)
- [Pretraining tutorial](https://torchdrug.ai/docs/tutorials/pretrain.html)
- [Property task API](https://torchdrug.ai/docs/api/tasks.html#property-prediction-tasks)
- [Molecule dataset API](https://torchdrug.ai/docs/api/datasets.html#molecule-property-prediction-datasets)
- [0.2.1 release notes](https://github.com/DeepGraphLearning/torchdrug/releases/tag/v0.2.1)

````

<a id="resource-08aedd2ca390e5f6"></a>

### `references/protein_modeling.md`

<!-- embedded-resource: {"path":"references/protein_modeling.md","encoding":"utf-8","bytes":8369,"sha256":"a692fc181a088f0133aa3465525a2d84871db8e69ac0b37c5fd784d15a1d9719"} -->
````markdown
# Protein Modeling

TorchDrug 0.2.1 documents protein data structures, datasets, sequence encoders,
and geometry-aware graph models in its
[data](https://torchdrug.ai/docs/api/data.html),
[dataset](https://torchdrug.ai/docs/api/datasets.html), and
[model](https://torchdrug.ai/docs/api/models.html) APIs. The primary tutorial
index focuses on molecular and knowledge-graph workflows, so avoid inventing a
protein tutorial API that upstream does not provide.

Large dataset and pretrained-weight examples are source-verified illustrations;
this review does not download protein archives or pretrained ESM weights.

## Build protein objects

### From sequence

```python
from torchdrug import data

protein = data.Protein.from_sequence(
    "MKTAYIAKQRQISFVKSHFSRQ",
    atom_feature=None,
    bond_feature=None,
    residue_feature="default",
)
print(protein.to_sequence())
```

For sequence-only work, setting atom and bond features to `None` avoids the cost
of constructing a full atom-level representation.
In that fast path, 0.2.1 converts unknown residue symbols to glycine with a
warning. Validate sequences against the supported 20-residue alphabet first;
do not allow `X`, gaps, or chain separators to become silently altered biology.
Also preserve the original sequence separately: the fast path creates no bonds,
so `to_sequence()` inserts component separators between residues (for example,
`"M.K.T.A.Y"`). It is not a faithful chain-annotated round trip of this input.

### From PDB

```python
protein = data.Protein.from_pdb(
    "protein.pdb",
    atom_feature="default",
    bond_feature="default",
    residue_feature="default",
)
```

Use trusted local PDB files and validate chain selection, missing residues,
alternate locations, and nonstandard residues before training.

Documented conversion methods include:

- `Protein.from_sequence`
- `Protein.from_pdb`
- `Protein.from_molecule`
- `Protein.to_sequence`
- `Protein.to_pdb`
- `Protein.to_molecule`

Packed equivalents operate on lists:

- `PackedProtein.from_sequence(sequences)`
- `PackedProtein.from_pdb(pdb_files)`
- `PackedProtein.from_molecule(mols)`

## Protein datasets

Documented dataset families include:

- Property / sequence: `BetaLactamase`, `BinaryLocalization`,
  `SubcellularLocalization`
- Function / structure: `EnzymeCommission`, `GeneOntology`, `AlphaFoldDB`
- Structure labels: `Fold`, `SecondaryStructure`
- Protein-protein: `HumanPPI`, `YeastPPI`, `PPIAffinity`
- Protein-ligand: `BindingDB`, `PDBBind`

Example:

```python
from torchdrug import datasets, transforms

dataset = datasets.EnzymeCommission(
    "~/protein-datasets/",
    atom_feature=None,
    bond_feature=None,
    residue_feature="default",
    transform=transforms.ProteinView(view="residue"),
)
train_set, valid_set, test_set = dataset.split()
```

Unlike sequence-only construction, loading a PDB with `atom_feature=None` still
creates atoms and an atom view. `ProteinView` exposes residue features as
`graph.node_feature` to sequence models. EC and GO samples contain a single
multi-hot `"targets"` tensor; see the matching task below. Keep `lazy=False`
(the default) for EnzymeCommission: its released lazy `get_item` passes the
options dictionary positionally to `Protein.from_pdb`, an upstream defect.

Class signatures differ. Options such as `branch`, `test_cutoff`, `lazy`, or
species/split IDs are dataset-specific; check the API before using them.

## Sequence encoders

### ESM

`models.ESM` is the alias for `EvolutionaryScaleModeling`. The constructor takes
a directory for downloaded weights, not a checkpoint filename:

```python
from torchdrug import models

model = models.ESM(
    path="~/model-weights/esm/",
    model="ESM-2-150M",
    readout="mean",
)
```

TorchDrug 0.2.1 supports these ESM-2 names:

- `ESM-2-8M`
- `ESM-2-35M`
- `ESM-2-150M`
- `ESM-2-650M`
- `ESM-2-3B`
- `ESM-2-15B`

It also supports `ESM-1b` and `ESM-1v`. Maximum sequence input is 1022 residues
before special tokens. Large checkpoints require substantial memory; start with
`ESM-2-8M` or `ESM-2-35M` for pipeline validation.
The wrapper warns and truncates each longer sequence to its **first** 1022
residues; the returned residue features no longer cover the original full chain.
Use an explicit cropping/chunking policy and retain residue offsets. Its `esm`
import comes from `fair-esm==2.0.0`, not the modern `esm` SDK. Checkpoint URLs are
public static files on `dl.fbaipublicfiles.com`; successful HEAD requests do not
verify their checksums or model inference.

### Other sequence models

Documented classes include:

- `models.ProteinCNN`
- `models.ProteinResNet`
- `models.ProteinLSTM`
- `models.ProteinBERT`

These models require explicit input/hidden dimensions. Derive input dimensions
from the dataset's residue feature configuration.

## Structure encoders

Documented structure-aware models include:

- `models.GearNet`
- `models.SchNet`
- general graph models such as `GCN`, `GAT`, `GIN`, and `RGCN`

`SchNet` requires `node_position`. `GearNet` requires a graph whose relation and
geometric feature configuration matches its constructor.

Use TorchDrug graph-construction and geometry layers to create sequential,
radius, and nearest-neighbor relations. Do not use a nonexistent
`protein.residue_graph(...)` method.

Before training a structure model, inspect:

```python
print(protein.num_node)
print(protein.num_residue)
print(protein.node_position.shape)
print(protein.residue_feature.shape)
```

Confirm whether nodes represent atoms or residues and ensure the model input
matches that choice.

## Property-prediction task

For the EnzymeCommission dataset above, use integer indices into its target
vector and a sequence encoder. This is an illustrative training setup:

```python
from torchdrug import models, tasks

model = models.ProteinCNN(
    input_dim=dataset[0]["graph"].residue_feature.shape[-1],
    hidden_dims=[64, 64],
    readout="mean",
)
task = tasks.MultipleBinaryClassification(
    model,
    task=list(range(len(dataset.tasks))),
    criterion="bce",
    metric=("auprc@micro", "f1_max"),
)
```

Construct an optimizer and `Engine` to preprocess/train this task. For datasets
that instead return separately named scalar targets, `PropertyPrediction` with
`task=dataset.tasks` is appropriate. Choose criteria from the actual target:

- binary or multi-label classification: BCE, AUPRC/AUROC
- multiclass classification: CE with `"acc"` or `"mcc"`
- regression: MSE, MAE/RMSE

Vector labels require the matching task even for a small dataset; target schema,
not dataset size, determines the choice. `MultipleBinaryClassification` does
not implement `PropertyPrediction`'s NaN label mask. Do not feed missing labels
as NaN or silently replace unknown annotation status with negative labels.

## Workflow checks

1. Decide sequence-only versus structure-aware modeling.
2. Configure protein features to match that representation.
3. Verify dataset splits and sequence identity cutoffs.
4. Check maximum sequence length before selecting ESM.
5. Build graph relations explicitly for structure models.
6. Derive dimensions from the loaded dataset.
7. Smoke-test one batch before long training.
8. Record checkpoint name, feature settings, split, and TorchDrug version.

## Common failures

### ESM constructor error

Use `models.ESM(path=<directory>, model=<supported-name>)`. Do not pass a
downloaded `.pt` filename as `path`.

### Out-of-memory error

Choose a smaller ESM model, reduce batch size, crop or filter long sequences, or
freeze the encoder and precompute embeddings.

### Missing coordinates

Sequence-created proteins do not acquire experimental 3D coordinates. Load a PDB
or another validated structure source before using coordinate-dependent models.

### Relation mismatch

Build the same relation types expected by the structure model and set
`num_relation` accordingly.

## Source links

- [Protein data API](https://torchdrug.ai/docs/api/data.html#protein)
- [Protein datasets](https://torchdrug.ai/docs/api/datasets.html#protein-property-prediction-datasets)
- [Protein sequence encoders](https://torchdrug.ai/docs/api/models.html#protein-sequence-encoders)
- [Graph neural networks](https://torchdrug.ai/docs/api/models.html#graph-neural-networks)
- [TorchDrug 0.2.1 release notes](https://github.com/DeepGraphLearning/torchdrug/releases/tag/v0.2.1)

````

<a id="resource-c7120a1e7af3055e"></a>

### `references/retrosynthesis.md`

<!-- embedded-resource: {"path":"references/retrosynthesis.md","encoding":"utf-8","bytes":7590,"sha256":"3fce683d22e5f7664e87708289045808ef71d8c0e62983f5c7411578d4feed26"} -->
````markdown
# Retrosynthesis

The official
[TorchDrug 0.2.1 retrosynthesis tutorial](https://torchdrug.ai/docs/tutorials/retrosynthesis.html)
implements the G2Gs workflow:

1. identify reaction centers,
2. split products into synthons,
3. complete synthons into reactants,
4. combine both trained tasks for end-to-end prediction.

This is a single-step reactant prediction pipeline. Multi-step route search,
commercial availability, conditions, yields, and cost optimization are not
provided by `tasks.Retrosynthesis`.
The long training/beam-search examples are source-verified illustrations, not
completed benchmark experiments from this review.

## Prepare synchronized datasets

```python
import torch
from torchdrug import datasets

reaction_dataset = datasets.USPTO50k(
    "~/molecule-datasets/",
    atom_feature="center_identification",
    kekulize=True,
)
synthon_dataset = datasets.USPTO50k(
    "~/molecule-datasets/",
    as_synthon=True,
    atom_feature="synthon_completion",
    kekulize=True,
)

torch.manual_seed(1)
reaction_train, reaction_valid, reaction_test = reaction_dataset.split()
torch.manual_seed(1)
synthon_train, synthon_valid, synthon_test = synthon_dataset.split()
```

The repeated seed follows upstream's split protocol. Verify source `"sample id"`
sets as shown in [datasets](datasets.md#splitting-correctly), because filtering
or different graph-conversion outcomes can break alignment. Row counts across
the two views need not match.

- Reaction mode stores `(reactants, product)` pairs.
- Synthon mode stores `(reactant, synthon)` pairs.

## Center identification

The official tutorial uses RGCN and three feature groups:

```python
from torchdrug import core, models, tasks

reaction_model = models.RGCN(
    input_dim=reaction_dataset.node_feature_dim,
    hidden_dims=[256, 256, 256, 256, 256, 256],
    num_relation=reaction_dataset.num_bond_type,
    concat_hidden=True,
)
reaction_task = tasks.CenterIdentification(
    reaction_model,
    feature=("graph", "atom", "bond"),
)

reaction_optimizer = torch.optim.Adam(
    reaction_task.parameters(),
    lr=1e-3,
)
reaction_solver = core.Engine(
    reaction_task,
    reaction_train,
    reaction_valid,
    reaction_test,
    reaction_optimizer,
    batch_size=128,
)
reaction_solver.train(num_epoch=50)
reaction_solver.evaluate("valid")
reaction_solver.save("g2gs-reaction.pth")
```

`CenterIdentification` predicts reaction centers. Its
`predict_synthon(batch, k=...)` method returns **one dictionary**, despite the
release docstring's `list of dict` annotation. Its keys are `synthon`,
`num_synthon`, `reaction_center`, `log_likelihood`, and `reaction`; packed graph
attributes carry product/split IDs.

## Synthon completion

The official tutorial again uses RGCN:

```python
synthon_model = models.RGCN(
    input_dim=synthon_dataset.node_feature_dim,
    hidden_dims=[256, 256, 256, 256, 256, 256],
    num_relation=synthon_dataset.num_bond_type,
    concat_hidden=True,
)
synthon_task = tasks.SynthonCompletion(
    synthon_model,
    feature=("graph",),
)

synthon_optimizer = torch.optim.Adam(
    synthon_task.parameters(),
    lr=1e-3,
)
synthon_solver = core.Engine(
    synthon_task,
    synthon_train,
    synthon_valid,
    synthon_test,
    synthon_optimizer,
    batch_size=128,
)
synthon_solver.train(num_epoch=10)
synthon_solver.evaluate("valid")
synthon_solver.save("g2gs-synthon.pth")
```

Do not substitute a GIN constructor copied from another implementation unless
you intentionally redesign and validate the model.

## End-to-end task

Combine the **tasks**, not the raw models:

```python
task = tasks.Retrosynthesis(
    reaction_task,
    synthon_task,
    center_topk=2,
    num_synthon_beam=5,
    max_prediction=10,
)
```

If neither subtask has been attached to an `Engine`, preprocess them manually
before composition:

```python
reaction_task.preprocess(reaction_train, None, None)
synthon_task.preprocess(synthon_train, None, None)
```

The `Retrosynthesis` constructor accepts:

- `center_identification`
- `synthon_completion`
- `center_topk`
- `num_synthon_beam`
- `max_prediction`
- top-k metrics

It does not accept `model=`, `synthon_model=`, or a raw GNN pair.

## Checkpoint loading

The official workflow saves each subtask and loads checkpoints without optimizer
state when composing the pipeline:

```python
optimizer = torch.optim.Adam(task.parameters(), lr=1e-3)
solver = core.Engine(
    task,
    reaction_train,
    reaction_valid,
    reaction_test,
    optimizer,
    batch_size=32,
)
solver.load("g2gs-reaction.pth", load_optimizer=False)
solver.load("g2gs-synthon.pth", load_optimizer=False)
solver.evaluate("valid")
```

Keep model architectures, feature sets, and dataset metadata identical to the
training run. The composite's `load_state_dict` matches the exact key set of one
subtask and requires `strict=True`; it cannot restore its own combined state dict
through this override. Keep the two individual solver checkpoints. Load only
trusted files because this PyTorch 2.0 path uses pickle.

## Prediction output

The end-to-end task returns packed reactant predictions and a count per input:

```python
from torchdrug import data

batch = data.graph_collate([reaction_valid[i] for i in range(min(4, len(reaction_valid)))])
task.eval()
with torch.no_grad():
    predictions, num_prediction = task.predict(batch)

top1_index = num_prediction.cumsum(0) - num_prediction
for index, count in zip(top1_index.tolist(), num_prediction.tolist()):
    if count == 0:
        print("No reactant prediction")
        continue
    reactants = predictions[index].connected_components()[0]
    print(reactants.to_smiles())
```

Call `utils.cuda` only when the task/models are on CUDA. Keep the batch on CPU
for CPU execution.
Validate that `len(num_prediction)` equals the number of input products and
that `num_prediction.sum() == len(predictions)` before associating outputs with
inputs. Empty beam-search results may also raise inside the released task;
record these failures rather than reporting a candidate for the next product.

## Evaluation

The end-to-end task supports top-k exact-match metrics such as top-1, top-3,
top-5, and top-10. Also inspect:

- chemical validity,
- duplicate predictions,
- performance by reaction class,
- atom-map consistency,
- stereochemistry retention,
- uncertainty or score gaps.

Top-k exact match against USPTO50k is not proof that a reaction is practical.

## Scope and safety

TorchDrug's tutorial predicts reactant connectivity. It does not directly
predict:

- reagents, catalysts, solvent, temperature, or pressure,
- yield or selectivity,
- commercial availability,
- multi-step search trees,
- process safety or scale-up feasibility.

Treat outputs as model proposals requiring forward validation, literature
precedent, and expert chemistry review.

## Common failures

### Reaction and synthon samples do not align

Reset the same seed immediately before each `split()`.

### Feature dimension mismatch

Use the dedicated `center_identification` and `synthon_completion` atom features
and derive model dimensions from each corresponding dataset.

### End-to-end constructor error

Pass `reaction_task` and `synthon_task`, not their models.

### Uninitialized metadata

Construct each subtask's engine first or call `preprocess()` manually.

## Source links

- [Retrosynthesis tutorial](https://torchdrug.ai/docs/tutorials/retrosynthesis.html)
- [Retrosynthesis tasks](https://torchdrug.ai/docs/api/tasks.html#retrosynthesis-tasks)
- [USPTO50k dataset](https://torchdrug.ai/docs/api/datasets.html#uspto50k)

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":7261,"sha256":"c0296fef4087759bf2044da2b98345894a7c5c00c82b658951b7b2ce6786764f"} -->
````markdown
# TorchDrug review evidence — 2026-10-01

## Release and environment

The latest published TorchDrug remains **0.2.1**, released July 16, 2023. The
published wheel requires Python `>=3.7,<3.11`; release notes claim PyTorch
1.8–2.0 compatibility. Its unconstrained `torch>=1.8` dependency is not proof
that current PyTorch works. This review used the published wheel and current
0.2.1 documentation, including all five tutorials referenced by the skill.

Native CPU tests ran on macOS ARM64 with Python 3.10.20, TorchDrug 0.2.1,
PyTorch 2.0.0, NumPy 1.26.4, SciPy 1.13.1, rdkit-pypi 2022.9.5,
torch-scatter 2.1.2, torch-cluster 1.6.3, fair-esm 2.0.0, decorator 5.1.1,
and setuptools 80.10.2. This is a legacy compatibility environment, not a
recommendation to upgrade unrelated projects to these pins.

Native builds need a working C++ compiler/SDK. On Apple Silicon the tested
scatter/cluster build was staged after installing PyTorch:

```bash
uv pip install "torch==2.0.0" "numpy==1.26.4" "setuptools==80.10.2" wheel
uv pip install --no-build-isolation "torch-scatter==2.1.2" "torch-cluster==1.6.3"
uv pip install "torchdrug==0.2.1" "numpy==1.26.4" "scipy==1.13.1" \
  "rdkit-pypi==2022.9.5" "fair-esm==2.0.0" "decorator==5.1.1"
```

The unmodified build command initially failed under the audit host's current
Apple Clang: PyTorch 2.0 headers specialize `std::is_arithmetic`, which the newer
SDK diagnoses as `-Winvalid-specialization`. For this audit only, compilation
used `-Wno-invalid-specialization`: `CXXFLAGS` for the two package builds and a
compiler wrapper passed through `CXX` for TorchDrug's just-in-time C++ extensions.
No library source, operators, or model results were replaced. Use a compatible
compiler/SDK or explicitly validate such a workaround on the target host; this
is not an upstream support claim. `ninja` must be available on `PATH`, so activate
the environment before executing workflows. The available SciPy 1.15.3 macOS
CPython 3.10 wheel also failed `dlopen` on this host; 1.13.1 passed.

The official PyG PyTorch 2.0 CPU wheel index has no macOS ARM64 binaries. A fresh
one-command dependency resolver can fail because scatter/cluster's source build
needs PyTorch in its build environment. A successful run against cached locally
built wheels does not prove that a fresh resolver can install this stack.

For uv's isolated source builds, its documented `extra-build-dependencies`
setting can supply the missing build requirements without installing scientific
packages in the repository environment. Use these exact build pins in `uv.toml`
and select it with `--config-file` (the repository carries the same configuration
under `tests/torchdrug/uv.toml`):

```toml
[extra-build-dependencies]
torch-scatter = ["torch==2.0.0", "numpy==1.26.4", "setuptools==80.10.2"]
torch-cluster = ["torch==2.0.0", "numpy==1.26.4", "setuptools==80.10.2"]
```

This supplies Python build dependencies; it does not provide a compiler/SDK or
remove the host-specific Clang incompatibility above. Exact pins avoid assuming
that a dynamically generated package's metadata supports `match-runtime`.

## Executed checks

The repository suite `tests/torchdrug/test_workflows.py` uses small local inputs
and covers molecule packing/conversion, GIN forward, an Engine optimizer step,
binary prediction, checkpoint/configuration restoration, regression output
scale, scaffold separation, AttributeMasking and InfoGraph loss/encoder transfer,
protein residue views and vector targets, unknown-residue behavior, GCPN and
GraphAF NLL, filtered all-entity knowledge-graph ranking, and retrosynthesis
checkpoint loading. Synthetic training verifies execution, not predictive quality.

The ClinTox HTTPS gzip was downloaded in full (19,870 bytes), its checksum
matched the release MD5, and native loading retained 1,478 molecules from 1,484
raw rows. A small GIN performed one optimizer step and predicted an 8-by-2 batch.
This verifies the cache-repair workflow; it is not a ClinTox benchmark result.
All 68 Python documentation fences parsed; the 73 direct TorchDrug calls had
compatible released signatures, excluding the explicitly marked negative example.

## Source and endpoint findings

- The released `PropertyPrediction` source supports more metrics than its
  docstring lists, including `acc`, `mcc`, `r2`, `spearmanr`, and `pearsonr`.
- EnzymeCommission/GO expose vector `targets`, not named scalar target keys.
  Residue-only construction changes unknown symbols to glycine, and `to_sequence`
  inserts dots between disconnected residues; preserve source sequence identity.
- InfoGraph and AttributeMasking store encoders under different key prefixes.
  `strict=False` alone cannot certify a transfer.
- Retrosynthesis's `predict_synthon` returns one dictionary despite its stale
  `list of dict` annotation. The composite checkpoint loader accepts one
  subtask's exact keys at a time and rejects `strict=False` and combined states.
- `KnowledgeGraphCompletion.num_negative` controls evaluation chunk size when
  `full_batch_eval=False`; evaluation still ranks every entity.
- `ordered_scaffold_split` in 0.2.1 ignores its `lengths` argument and uses
  hardcoded 80/10/10 cutoffs. Use `scaffold_split` or a validated benchmark splitter.

A source-based inventory covered 103 public dataset/checkpoint URLs across the
named dataset classes and ESM models. HEAD probes are transport checks only:
89 initially returned 200, 11 legacy DeepChem routes returned 400, FreeSolv's S3
route returned an unresolved 301, one historical AlphaFoldDB zebrafish archive
returned 404, and WN18RR test data timed out before a successful retry. These
failures are not claims that the underlying datasets are retired. Large archive
and checkpoint contents, checksums, and parsing remain unverified. No credentials,
private queries, or authenticated endpoints are involved.

## Limits

No CUDA/MPS, distributed training, pretrained ESM inference, full protein
archives, USPTO training/beam search, generated-molecule quality, PPO optimization,
or benchmark convergence was tested. Protein-structure models need verified
coordinate/graph construction; the review does not supply a complete GearNet
experiment. Examples involving those operations are illustrative and must pass a
small native check in the intended environment before scaling.

## Primary sources

- [PyPI release and dependency metadata](https://pypi.org/project/torchdrug/0.2.1/)
- [Official release notes](https://github.com/DeepGraphLearning/torchdrug/releases/tag/v0.2.1)
- [Official installation guide](https://torchdrug.ai/docs/installation.html)
- [Released source tree](https://github.com/DeepGraphLearning/torchdrug/tree/v0.2.1/torchdrug)
- [Data API](https://torchdrug.ai/docs/api/data.html)
- [Task API](https://torchdrug.ai/docs/api/tasks.html)
- [Model API](https://torchdrug.ai/docs/api/models.html)
- [Engine API](https://torchdrug.ai/docs/api/core.html)
- [DeepChem ClinTox source](https://github.com/deepchem/deepchem/blob/master/deepchem/molnet/load_function/clintox_datasets.py)
- [PyG PyTorch 2.0 CPU wheels](https://data.pyg.org/whl/torch-2.0.0+cpu.html)
- [uv build dependency configuration](https://docs.astral.sh/uv/concepts/projects/config/#augmenting-build-dependencies)

````
