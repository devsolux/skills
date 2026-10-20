---
name: protein-design-esm
description: "Uses the Biohub esm Python SDK for ESM3 protein generation, ESMC embeddings, and ESMFold2 all-atom folding. Applies to local model inference and Biohub hosted clients, including former Forge workflows; distinguishes the separate legacy fair-esm distribution."
relations: "bioinformatics-biopython, lab-automation-adaptyv, protein-design-glycoengineering, protein-design-tamarind"
metadata:
  category: "protein-design"
  display-name: "ESM: protein generation, embeddings, and folding"
  source-file: "protein-design/protein-design-esm.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Uses the Biohub esm Python SDK for ESM3 protein generation, ESMC embeddings, and ESMFold2 all-atom folding."
---

# ESM: protein generation, embeddings, and folding

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize protein-design-esm --output /tmp/protein-design-esm-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for Biohub's `esm` SDK: ESM3 masked multimodal generation, ESMC sequence
representations, and ESMFold2 all-atom prediction. The former Forge platform
migrated to `https://biohub.ai`, including ESM3; SDK class names still contain
`Forge`. This skill targets the released **esm 3.4.1.post1**, verified against
its wheel and current official documentation.

`fair-esm` is Meta's separate, older ESM2/ESMFold/ESM-IF distribution. Both
packages import as `esm`; install them in separate environments. The legacy
`esm.pretrained.esm2_*` interface is not the Biohub ESMC interface. Hugging Face
Transformers' native ESMC implementation is another API: do not interchange its
version requirements or output types with this SDK.

## Setup and model choice

```bash
uv venv --python 3.12 .venv-esm
uv pip install --python .venv-esm/bin/python "esm==3.4.1.post1"
```

The release declares Python >=3.12, Torch >=2.11,<2.12 and Transformers
>=4.57.6,<5. Python 3.12, Torch 2.11.0 and Transformers 4.57.6 were tested on
CPU. Linux x86_64 installs include GPU-specific dependencies; use a supported
inference machine and budget disk space. Flash Attention is optional; it is
unnecessary for the tiny CPU tests. Do not install this stack into a shared
environment containing incompatible Transformers or Torch pins.

| Task | Local model/API | Hosted client/model |
| --- | --- | --- |
| ESM3 sequence/structure/function generation | `ESM3.from_pretrained("esm3-sm-open-v1")` | `client("esm3-medium-2024-08")`; small/large IDs in the ESM3 reference |
| ESMC embeddings | `EsmcForMaskedLM` and `EsmcTokenizer`; `biohub/ESMC-300M`, `biohub/ESMC-600M`, `biohub/ESMC-6B` | `esmc_client("esmc-600m-2024-12")`; 300M/6B also documented |
| ESMFold2 all-atom structures | `EsmFold2Model`, `ESMFold2InputBuilder`; `biohub/ESMFold2` | `esmfold2_client("esmfold2-fast-2026-05")` |

ESMC 6B weights are now available locally. Current Biohub model cards identify
MIT licensing, with ESMC cards also linking third-party notices; review the
exact selected artifact's card and access requirements.
The older `ESMC` class remains as a deprecated compatibility wrapper. Local
model sizes, hosted availability and account quotas are different constraints;
a larger model does not guarantee better performance on a particular assay.

## Workflow

1. Specify the sequence/chain/residue mapping and whether the objective is
   generation, representation extraction or folding. Preserve input IDs and
   source provenance. Reject accidental `...`, spaces, FASTA headers or gaps
   in plain single-chain sequences rather than silently deleting them.
2. Choose a local checkpoint or explicit hosted model ID. Record SDK, checkpoint
   revision, model settings, mask locations and random seed where supported.
3. Check every SDK result for `ESMProteinError`. Hosted failures may be returned
   as values. Use finite request timeouts, context managers and bounded
   concurrency. See [hosted contracts](#resource-a6dc2e2d71740885).
4. Validate the output contract: sequence length and fixed residues, residue-only
   embedding axes, or chain/atom mapping and confidence. Keep model predictions
   separate from experimental validation.
5. Save sequences/structures with settings and identifiers. Avoid caches keyed
   only by sequence when model, structure, function or generation settings differ.

## ESM3 completion and fresh structure prediction

Illustrative pretrained inference; no weights or hosted jobs were run in this
refresh. This toy sequence demonstrates API mechanics, not a functional design.

```python
import torch
from esm.models.esm3 import ESM3
from esm.sdk.api import ESMProtein, ESMProteinError, GenerationConfig

model = ESM3.from_pretrained("esm3-sm-open-v1", device=torch.device("cpu"))
prompt = "MPRT___KEND"
completed = model.generate(
    ESMProtein(sequence=prompt),
    GenerationConfig(track="sequence", num_steps=3, temperature=0.7),
)
if isinstance(completed, ESMProteinError):
    raise completed
assert completed.sequence is not None and len(completed.sequence) == len(prompt)
assert "_" not in completed.sequence
assert all(a == "_" or a == b for a, b in zip(prompt, completed.sequence))

# A fresh sequence-only prompt prevents old coordinates conditioning the check.
folded = model.generate(
    ESMProtein(sequence=completed.sequence),
    GenerationConfig(track="structure", num_steps=8),
)
if isinstance(folded, ESMProteinError):
    raise folded
assert folded.coordinates is not None
folded.to_pdb("candidate.pdb")
```

Generation fills masked positions. Calling it again on a completed track does
not implement refinement or temperature annealing; explicitly remask selected
positions or clear the track. ESM3 structure generation and ESMFold2 prediction
use different models and result types. See [ESM3](#resource-5d210f120cc84e38) for
inverse folding, function vocabulary and coordinate conventions.

## ESMC embeddings with correct residue pooling

Illustrative pretrained loading; the same API and pooling were executed with a
tiny randomly initialized model on CPU. Add this skill's `scripts/` directory to
`PYTHONPATH` when importing the bundled helper.

```python
from esm.models.esmc import EsmcForMaskedLM, EsmcTokenizer
from esm_embeddings import embed_sequences

model = EsmcForMaskedLM.from_pretrained("biohub/ESMC-300M", device="cpu").eval()
tokenizer = EsmcTokenizer()
sequences = ["MPRTKEINDAGLIVHSPQWFYK", "ACDEFGHIK"]
features = embed_sequences(model, tokenizer, sequences)
assert features.shape == (2, 960)
```

`output.last_hidden_state` has shape `(B,T,D)` and includes CLS, EOS and padding;
`T` is not the raw residue count. [scripts/esm_embeddings.py](#resource-f56fdfe1baa7e324)
performs one real padded batch, excludes special/padding tokens, validates the
residue count, and returns `(B,D)` CPU features in input order. Choose batch size
by sequence lengths and available memory. It does not truncate, download weights
or contact a service. See [ESMC](#resource-b8d62d1307386a01) for hosted output types,
per-residue extraction, gradient behavior and migration details.

## Hosted authentication and folding

Read only the intended credential from the environment; pass it explicitly so
it is resolved when the client is created. SDK factory defaults capture
`ESM_API_KEY` at import time. Create keys in the
[Biohub developer console](https://biohub.ai/developer-console/api-keys).

Illustrative authenticated inference:

```python
import os
from esm.sdk import esmfold2_client
from esm.sdk.api import ESMProteinError, FoldingConfig
from esm.utils.structure.input_builder import ProteinInput, StructurePredictionInput

fold_input = StructurePredictionInput(
    sequences=[ProteinInput(id="A", sequence="MPRTKEINDAGLIVHSPQWFYK")]
)
with esmfold2_client(
    model="esmfold2-fast-2026-05", url="https://biohub.ai",
    token=os.environ["ESM_API_KEY"], request_timeout=300,
) as client:
    result = client.fold_all_atom(fold_input, config=FoldingConfig())
if isinstance(result, ESMProteinError):
    raise result
with open("candidate.cif", "w") as handle:
    handle.write(result.complex.to_mmcif())
```

Use the [Biohub/ESMFold2 reference](#resource-58944eb729771c6b) for MSA,
confidence and complex-input conventions. The fast hosted model ignores MSAs.
Public source and mocked requests validate the client contract; they do not
establish account access, service availability or prediction quality.

## Scientific checks

- Function annotations use supported tokenizer labels and **1-based inclusive**
  ranges; arbitrary labels such as `enzymatic_activity` are not valid prompts.
- ESM3 coordinates are tensors in atom37 layout; missing atoms use NaN. Tensor
  copies use `.clone()`. Specify a PDB chain instead of assuming the default
  selects one chain; the current default is `chain_id="all"`.
- Predicted coordinates, pLDDT and pTM do not measure thermodynamic stability,
  binding affinity or catalytic activity. Inverse-folded sequences need fresh
  prediction, matched-residue structural comparison and experimental screening.
- Embedding similarity is not a homology/function guarantee. Evaluate supervised
  models with homology-aware splits; fit normalization and dimensionality
  reduction on training data. Report uncertainty and independent holdout metrics.
- See [worked workflows](#resource-87638ec0985efc91) for variant libraries,
  structure-conditioned design, and clustering without unsupported stability
  scores or fixed PCA/t-SNE settings that fail on tiny datasets.

## Verification and sources

[references/review.md](#resource-00e67b048597c58b) records official sources, executed
# Packaging checks: run ./collection.sh check from the collection root; original scientific test harness is not bundled.
repository to exercise synthetic local models, pooling, input serialization,
PDB round trips and mocked hosted contracts. Pretrained ESM3/ESMC/ESMFold2,
CUDA inference and authenticated services were not executed.

Follow the selected model's terms and the
[Biohub acceptable-use policy](https://biohub.org/acceptable-use-policy/).


## Runtime notes

### Environment and dependencies

Requires Python 3.12+ and esm 3.4.1.post1. Local pretrained inference needs model weights and sufficient RAM or GPU memory; hosted inference needs network access and ESM_API_KEY. Use an isolated environment, separate from fair-esm.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "3.4.1.post1"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/biohub-platform.md`](#resource-58944eb729771c6b)
- [`references/esm-c-api.md`](#resource-b8d62d1307386a01)
- [`references/esm3-api.md`](#resource-5d210f120cc84e38)
- [`references/forge-api.md`](#resource-a6dc2e2d71740885)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/workflows.md`](#resource-87638ec0985efc91)
- [`scripts/esm_embeddings.py`](#resource-f56fdfe1baa7e324)

<a id="resource-58944eb729771c6b"></a>

### `references/biohub-platform.md`

<!-- embedded-resource: {"path":"references/biohub-platform.md","encoding":"utf-8","bytes":5389,"sha256":"a2aad56b7801c393b8db4e0348dbdd121b7a43277a7f258237ae7b15e976c735"} -->
````markdown
# Biohub and ESMFold2: esm 3.4.1.post1

## Released support and access

The released SDK includes ESMFold2; a floating GitHub installation is unnecessary.
Use the isolated environment in `SKILL.md`. Current Biohub ESMC6B and ESMFold2
weights are public with MIT model-card labels; ESMC also links third-party
license notices. Availability of weights
does not imply a small memory footprint or access to every hosted model.

ESMFold2 combines ESMC representations with all-atom diffusion prediction. It
returns a molecular complex, unlike ESM3's `ESMProtein` structure track. Use
`result.complex.to_mmcif()` for mixed polymers/ligands and preserve chain IDs,
modifications and chemical components. A predicted static structure is not a
binding-energy, activity or dynamics assay.

## Hosted example

Illustrative; requires an authorized key and sends the input to Biohub.

```python
import os
from esm.sdk import esmfold2_client
from esm.sdk.api import ESMProteinError, FoldingConfig
from esm.utils.structure.input_builder import ProteinInput, StructurePredictionInput

input_data = StructurePredictionInput(
    sequences=[ProteinInput(id="A", sequence="MPRTKEINDAGLIVHSPQWFYK")]
)
config = FoldingConfig(num_loops=20, num_sampling_steps=100, include_pae=True)
with esmfold2_client(model="esmfold2-fast-2026-05", url="https://biohub.ai",
                     token=os.environ["ESM_API_KEY"], request_timeout=300) as client:
    result = client.fold_all_atom(input_data, config=config)
if isinstance(result, ESMProteinError):
    raise result
with open("predicted.cif", "w") as handle:
    handle.write(result.complex.to_mmcif())
```

`fold_all_atom` posts `/api/v1/fold_all_atom`; settings are passed by keyword
because the second positional argument of the synchronous method is
`model_name`, not `config`. The released deserializer returns one
`MolecularComplexResult`, despite an annotation allowing a list.

The response exposes `plddt`, `ptm`, `iptm` (mapped from `interface_ptm`), `pae`,
and optional embeddings. Some values may be absent; inspect their shape and
units for the actual result before summarizing. Chain/atom arrays may require
mapping to polymer residues; do not assume every complex token is one amino acid.
Keep low-confidence regions and alignment coverage visible. No numerical
accuracy or confidence calibration was measured in this refresh.

## MSA and configuration limits

- `esmfold2-fast-2026-05` is the documented single-sequence hosted example and
  **ignores supplied MSAs**, with an SDK warning. Current constants also name
  `esmfold2-2026-05`; confirm account availability before using another model.
- `ProteinInput.msa` accepts an SDK `MSA` object or `None`, not a raw A3M string.
  Keep the query sequence, row alignment and chain assignment consistent. The
  client rejects an over-limit MSA for the MSA-enabled model; inspect the released
  `ESMFOLD2_MAX_MSA_SEQS` and current service limits rather than inventing a depth.
- `FoldingConfig` defaults to 20 loops and 100 sampling steps. Lower values trade
  computation for quality; they are not validated accuracy-equivalent settings.
  `lm_mask_pct=None` resolves to 0.1 for the fast model, 0.0 for the full model.
- Hosted `include_distogram=True` is rejected by the released client. Although
  `include_pair_chains_iptm` exists in `FoldingConfig`, the released
  `fold_all_atom` serializer does not send it. Do not promise pair-chain IPTM
  output through that path.
- `FoldingConfig` has no seed field. Record settings and returned identifiers;
  a local seed is not transmitted by this hosted API.

## Local ESMFold2

The following is an official-API illustration, not an executed pretrained run:

```python
from esm.models.esmfold2 import EsmFold2Model, ESMFold2InputBuilder

model = EsmFold2Model.from_pretrained("biohub/ESMFold2", device="cuda").eval()
result = ESMFold2InputBuilder().fold(
    model, input_data, num_loops=20, num_sampling_steps=100,
    num_diffusion_samples=1, seed=0,
)
with open("local_prediction.cif", "w") as handle:
    handle.write(result.complex.to_mmcif())
```

This needs large model weights and suitable GPU resources. Do not download them
for a signature check. The repository also documents longer-sequence Fold-CP
and an independent Transformers implementation; those deployment paths were not
executed here and require their own dependency/parallelism review.

## Complex input conventions

`ProteinInput`, `DNAInput`, `RNAInput`, and `LigandInput` belong in
`StructurePredictionInput.sequences`. IDs must preserve chain identity.
`LigandInput(ccd=["SAH"], id="L")` uses a **list** of CCD codes; a bare string is
rejected. Use a CCD list or SMILES deliberately rather than providing ambiguous
competing representations. `Modification.position`, covalent-bond residue
indices and atom indices are **0-based**; they do not share the 1-based ESM3
`FunctionAnnotation` convention. Validate molecule chemistry and all residue/atom
mappings before inference. Prediction availability does not validate them.

Sources: [official README](https://github.com/Biohub/esm),
[ESMFold2 card](https://huggingface.co/biohub/ESMFold2),
[folding SDK](https://github.com/Biohub/esm/blob/main/esm/sdk/forge.py),
[input types](https://github.com/Biohub/esm/blob/main/esm/utils/structure/input_builder.py),
[API configs](https://github.com/Biohub/esm/blob/main/esm/sdk/api.py).

````

<a id="resource-b8d62d1307386a01"></a>

### `references/esm-c-api.md`

<!-- embedded-resource: {"path":"references/esm-c-api.md","encoding":"utf-8","bytes":6655,"sha256":"7d99506dc1fe931f1ad80dc6a07e80b5b5c8cd199b683c49da822606837e8444"} -->
````markdown
# ESMC embeddings: esm 3.4.1.post1

## Current local interface

Use `EsmcForMaskedLM` and `EsmcTokenizer` from `esm.models.esmc`. Local checkpoints
are `biohub/ESMC-300M`, `biohub/ESMC-600M`, and `biohub/ESMC-6B`. Their published
hidden dimensions/layers are 960/30, 1152/36, and 2560/80. ESMC 6B is now
open-weight; the old assertion that it is hosted-only is obsolete.

Illustrative pretrained inference:

```python
import torch
from esm.models.esmc import EsmcForMaskedLM, EsmcTokenizer

model = EsmcForMaskedLM.from_pretrained("biohub/ESMC-300M", device="cpu").eval()
tokenizer = EsmcTokenizer()
sequences = ["MPRTKEIND", "ACDE"]
inputs = tokenizer(sequences, return_tensors="pt", padding=True,
                   return_special_tokens_mask=True, truncation=False)
special = inputs.pop("special_tokens_mask")
inputs = {key: value.to(model.device) for key, value in inputs.items()}
with torch.inference_mode():
    output = model(**inputs, output_hidden_states=True)

# One vector for each residue, excluding CLS/EOS/padding.
keep = inputs["attention_mask"].bool() & ~special.to(model.device).bool()
residues = [states[mask].cpu() for states, mask in zip(output.last_hidden_state, keep)]
assert [len(item) for item in residues] == [len(item) for item in sequences]
```

The current model cards specify a 2048-token context. For plain single-chain
inputs with CLS/EOS, the helper limits sequences to 2046 residues and raises on
longer input. It never truncates silently.

The native output contains:

| Field | Shape/meaning |
| --- | --- |
| `last_hidden_state` | `(B,T,D)`, final normalized representations |
| `logits` | `(B,T,64)` for the masked-LM class |
| `hidden_states` | `(N+1,B,T,D)` when requested; embedding layer plus block outputs, final state normalized |
| `attentions` | Per-layer tuple of `(B,H,T,T)` when `output_attentions=True` |

`T` includes the boundary tokens and any padding. Attentions can be expensive
and are not causal explanations. The native SDK's `hidden_states` is a stacked
tensor, not necessarily the same container as another Transformers model.

For repeated embedding extraction, use `embed_sequences()` from
`scripts/esm_embeddings.py` (add that directory to `PYTHONPATH`). It validates
plain single-chain sequences, never silently truncates, and pools only residues.
Do not concatenate separately generated fragments and call that full-protein
inference: fragmentation removes long-range context.

## Tiny CPU contract check

This construction was executed without pretrained weights or network access.
The result tests shapes and code behavior; random weights have no biological
predictive meaning.

```python
import torch
from esm.models.esmc import EsmcConfig, EsmcForMaskedLM, EsmcTokenizer
from esm_embeddings import embed_sequences

torch.manual_seed(0)
model = EsmcForMaskedLM(EsmcConfig(
    hidden_size=32, num_attention_heads=4, num_hidden_layers=2,
)).eval()
features = embed_sequences(model, EsmcTokenizer(), ["MPRT", "AC"])
assert features.shape == (2, 32) and torch.isfinite(features).all()
```

## Hosted ESMC

Use `esmc_client`, not the ESM3 factory. The current ESM3 factory rejects
non-ESM3 names. Dated hosted IDs are distinct from Hugging Face repository IDs.
Illustrative authenticated inference:

```python
import os
from esm.sdk import esmc_client
from esm.sdk.api import ESMProtein, ESMProteinError, LogitsConfig
from esm.models.esmc import EsmcTokenizer
from esm_embeddings import sdk_residue_embeddings, validate_sequence

sequence = "MPRTKEINDAGLIVHSPQWFYK"
validate_sequence(sequence)
with esmc_client(model="esmc-600m-2024-12", url="https://biohub.ai",
                 token=os.environ["ESM_API_KEY"], request_timeout=120) as model:
    encoded = model.encode(ESMProtein(sequence=sequence))
    if isinstance(encoded, ESMProteinError):
        raise encoded
    output = model.logits(encoded, LogitsConfig(sequence=True, return_embeddings=True))
    if isinstance(output, ESMProteinError):
        raise output
    residues = sdk_residue_embeddings(
        encoded.sequence, output.embeddings, EsmcTokenizer(), len(sequence),
    )
    pooled = residues.mean(dim=0).cpu()
    sequence_logits = output.logits.sequence
```

The SDK returns `LogitsOutput`: **`output.logits.sequence`** is a tensor;
`output.logits` is a per-track container. A single-chain tensor response normally
has `(1,L+2,D)` embeddings and `(1,L+2,64)` sequence logits. Validate against the
encoded token count and strip boundary tokens; do not assume `(1,L,D)`.

`LogitsConfig(return_hidden_states=True, ith_hidden_layer=k)` requests a layer
with embedding-layer index 0. Hosted ESMC6B requires an explicit layer rather
than `-1` for all layers. `return_mean_embedding` and
`return_mean_hidden_states` exist, but a client-side explicit residue mask makes
the pooling convention reviewable. Check account limits before large batches.

## Legacy compatibility and fine tuning

The deprecated `ESMC` wrapper still supports `encode`/`logits`; keep it only for
existing pipelines. Its low-level `forward` consumes token tensors, not an
`ESMProteinTensor`, and returns an output object, not embeddings directly. The
native API above avoids that ambiguity. Hidden-state indexing also changed:
legacy compatibility states omit the embedding layer and use the pre-final-norm
last state, so old layer-index caches cannot be reused without conversion.

The older `fair-esm` package also imports as `esm`, but exposes ESM2/ESMFold1 APIs.
Use another environment for it. ESMC is a replacement representation model, not
a drop-in API or numerical substitute. Refit and validate downstream models.

For trainable fine tuning use the native PyTorch forward path with a defined
supervised loss and optimizer. Do not call an inference helper decorated with
`torch.inference_mode()` and expect gradients. Fine-tuning quality, GPU memory
budgets and pretrained attention maps were not validated here.

Cache sequence features with model/checkpoint revision, SDK version, layer,
pooling convention, dtype and preprocessing in the key. Store numerical arrays
without arbitrary-object deserialization, preserve source IDs, and split homologs
before training to reduce leakage. Similarity and cluster membership alone do
not establish function.

Sources: [released SDK](https://pypi.org/project/esm/3.4.1.post1/),
[native model](https://github.com/Biohub/esm/blob/main/esm/models/esmc/model.py),
[tokenizer](https://github.com/Biohub/esm/blob/main/esm/models/esmc/tokenizer.py),
[compatibility layer](https://github.com/Biohub/esm/blob/main/esm/models/esmc/compatibility.py),
[ESMC model card](https://huggingface.co/biohub/ESMC-6B).

````

<a id="resource-5d210f120cc84e38"></a>

### `references/esm3-api.md`

<!-- embedded-resource: {"path":"references/esm3-api.md","encoding":"utf-8","bytes":6693,"sha256":"e279f167ef136a8b16e27687086a108e9f5785eb0330edaef78e96b84b505edf"} -->
````markdown
# ESM3 generation: esm 3.4.1.post1

## Model and interface

Local `ESM3.from_pretrained("esm3-sm-open-v1", device=torch.device("cpu"))`
loads the open 1.4B checkpoint. Hosted `esm.sdk.client()` uses Biohub, with
`esm3-small-2024-08`, `esm3-medium-2024-08` (7B), and `esm3-large-2024-03`
(98B) listed in the current ESM3 README. Access depends on the account; model
listing is not an authenticated availability test. Do not rely on the old
unverified `esm3-medium-multimer-2024-09` example.

`ESMProtein` contains optional sequence, secondary-structure, SASA, function and
coordinate tracks. Sequence masking uses `_`. Use consistent track lengths and
explicit chain/residue mappings; plain single-chain recipes here exclude `|`
chain breaks. Coordinates are `torch.Tensor` atom37 arrays `(L,37,3)` in angstroms,
with missing atoms represented by NaN, not Python `None` entries in a tensor.

`ESMProtein.from_pdb(path, chain_id="A")` selects an author chain. The current
default `chain_id="all"` combines chains, so specify the desired chain explicitly.
`to_pdb(path)` writes a file; `to_pdb_string()` returns text. Preserve original
residue numbers/insertion codes externally when sequence indices differ.

## Generation controls

`GenerationConfig` supports tracks `sequence`, `structure`,
`secondary_structure`, `sasa`, and `function`. Relevant released defaults are
`num_steps=20`, `temperature=1.0`, `temperature_annealing=True`, `top_p=1.0`,
`strategy="random"`, `schedule="cosine"`, and
`condition_on_coordinates_only=True`. Source comments about earlier defaults
can differ from the actual field values; record explicit settings.

- Use a positive step count suited to the missing positions. Local generation
  caps excessive steps at the number of masks; the hosted client also caps by
  sequence length and can mutate the config. Create a separate config per request.
- `top_p` is a float; `1.0` disables nucleus restriction. Do not pass `None`.
- Temperature has no maximum of 1.0. At zero, sampling can select argmax, but
  default annealing has a positive floor and random unmasking remains stochastic.
  Temperature zero alone is not a reproducibility guarantee.
- `condition_on_coordinates_only` selects coordinates instead of discrete
  structure tokens as structure conditioning. It does **not** clear the sequence
  or every other track. For inverse folding, remove the sequence explicitly.
- `.generate()` fills masked positions. It does not resample all fixed residues;
  a temperature schedule made from repeated calls on completed sequences is not
  refinement. Remask intended sites, or use the SDK's actual annealing option.

The unified low-level inference path is `encoded = model.encode(protein)` then
`output = model.logits(encoded, LogitsConfig(...))`. Inspect `output.logits.sequence`
for sequence logits. `model.forward(encoded)` followed by `model.decode(output)`
is invalid: `forward` has lower-level batched tensor arguments and `decode`
expects an `ESMProteinTensor`, not a logits object.

## Inverse folding and independent checking

Illustrative pretrained inference; `model` is a loaded ESM3 inference client.

```python
from esm.sdk.api import ESMProtein, ESMProteinError, GenerationConfig

original = ESMProtein.from_pdb("target.pdb", chain_id="A")
assert original.coordinates is not None and original.sequence
prompt = ESMProtein(coordinates=original.coordinates.clone())
design = model.generate(prompt, GenerationConfig(
    track="sequence", num_steps=min(20, len(original.sequence)),
    temperature=0.7, condition_on_coordinates_only=True,
))
if isinstance(design, ESMProteinError):
    raise design
assert design.sequence is not None and len(design.sequence) == len(original.sequence)

# Sequence-only input avoids conditioning the structural check on the target.
predicted = model.generate(ESMProtein(sequence=design.sequence), GenerationConfig(
    track="structure", num_steps=min(20, len(design.sequence)),
))
if isinstance(predicted, ESMProteinError):
    raise predicted
predicted.to_pdb("independently_predicted.pdb")
```

Compare matched, finite atoms after structural superposition; report alignment
coverage and confidence, not just an RMSD number. Successful coordinate generation
is not evidence that a design is stable or functional. A same-model round trip
also is not independent experimental validation.

## Function conditioning

`FunctionAnnotation` is exported from `esm.sdk.api` and defined in
`esm.utils.types`. Its `start` and `end` are **1-based, inclusive**. Labels must
occur in the selected function/residue-annotation tokenizer vocabulary: supported
InterPro IDs or exact keyword entries, not invented natural-language underscored
labels. A range specifies where a function annotation applies; it is not a
constraint fixing a catalytic residue or GFP chromophore.

For a local loaded ESM3 model, inspect the supported vocabulary before constructing
annotations (illustrative; vocabulary assets were not downloaded in this review):

```python
from esm.sdk.api import ESMProtein, FunctionAnnotation, GenerationConfig

label = selected_supported_label  # Chosen from this model's vocabulary.
tokenizer = model.tokenizers.function
assert label in tokenizer.interpro_labels or label in tokenizer.keyword_vocabulary
annotation = FunctionAnnotation(label=label, start=1, end=150)
prompt = ESMProtein(sequence="_" * 150, function_annotations=[annotation])
result = model.generate(prompt, GenerationConfig(track="sequence", num_steps=20))
```

Function-track predictions are annotation hypotheses. Low temperature is not
calibrated confidence. Confirm with curated evidence and task-specific assays;
function conditioning alone cannot guarantee fluorescence or enzyme activity.

## Multitrack designs

A useful sequence is: complete masked sequence -> predict structure -> optionally
remask selected sequence positions while retaining chosen structural conditions
-> create a fresh sequence-only prompt for structural checking. Explicitly clear
`coordinates` before predicting a new structure on an existing protein object.
Keep the initial prompt, each generated candidate and the exact mutations.
Avoid splitting long proteins into arbitrary independent chunks and claiming a
coherent full-length fold.

Sources: [ESM3 README](https://github.com/Biohub/esm/blob/main/_assets/ESM3_README.md),
[SDK types](https://github.com/Biohub/esm/blob/main/esm/sdk/api.py),
[generation](https://github.com/Biohub/esm/blob/main/esm/utils/generation.py),
[annotation coordinates](https://github.com/Biohub/esm/blob/main/esm/utils/types.py),
[function tokenizer](https://github.com/Biohub/esm/blob/main/esm/tokenization/function_tokenizer.py).

````

<a id="resource-a6dc2e2d71740885"></a>

### `references/forge-api.md`

<!-- embedded-resource: {"path":"references/forge-api.md","encoding":"utf-8","bytes":7029,"sha256":"5adf748a4b60b06fdb2236f2d473d2bd4d9ac4ab63d0bdf9e68e99cc7b7541ae"} -->
````markdown
# Biohub hosted inference and former Forge clients

## Authentication and clients

The current `esm==3.4.1.post1` factories default to `https://biohub.ai` for
**ESM3, ESMC and ESMFold2**. The old Forge host is historical, not a recommended
separate ESM3 route. `esm.sdk.forge` names remain for compatibility.

Pass `token=os.environ["ESM_API_KEY"]` explicitly. Factory defaults read the
environment at module import, so later environment changes are not automatically
picked up. Keys are managed in the
[Biohub developer console](https://biohub.ai/developer-console/api-keys).
Do not send unpublished sequences to hosted inference without authorization for
that data transfer. Use a fixed trusted host: SDK response paths can deserialize
binary tensor payloads and must not be directed at an arbitrary server.

| Factory | Purpose | Example model |
| --- | --- | --- |
| `esm.sdk.client` | ESM3 | `esm3-medium-2024-08` |
| `esm.sdk.esmc_client` | ESMC | `esmc-600m-2024-12` |
| `esm.sdk.esmfold2_client` | ESMFold2 | `esmfold2-fast-2026-05` |

The factories accept `model`, `url`, `token`, and `request_timeout` (seconds).
Their default timeout is `None` (unbounded), while explicit inference-client
constructors default to 60 seconds. Set a finite timeout deliberately. Explicit
`ESM3ForgeInferenceClient`, `ESMCForgeInferenceClient`, and
`SequenceStructureForgeInferenceClient` also accept `min_retry_wait`,
`max_retry_wait`, and `max_retry_attempts`.

## Released HTTP contracts

All table entries were checked in the released wheel. ESM3 protein generation,
ESMC encode/logits/decode and the folding failure path were additionally tested
with `httpx` mock transports; the other routes were source-reviewed only. No
authenticated request was made. These are single inference requests without
pagination. Use SDK serialization instead of inventing REST payloads.

| Method | HTTP route on `https://biohub.ai` | Request / response |
| --- | --- | --- |
| ESM3 `generate(ESMProtein, config)` | `POST /api/v1/generate` | JSON `model`, `inputs` tracks, generation settings at the top level; response `outputs` tracks and confidence fields becomes `ESMProtein` |
| ESM3 `generate(ESMProteinTensor, config)` | `POST /api/v1/generate_tensor` | Token-valued `inputs`; response becomes `ESMProteinTensor` |
| ESM3/ESMC `encode` | `POST /api/v1/encode` | `model`, `inputs` tracks; `outputs` token arrays and `potential_sequence_of_concern` |
| ESM3/ESMC `decode` | `POST /api/v1/decode` | `model`, token-valued `inputs`; `outputs` decoded tracks |
| ESM3/ESMC `logits` | `POST /api/v1/logits` | `model`, token-valued `inputs`, `logits_config`; `LogitsOutput` with per-track logits and optional embeddings |
| ESM3 `forward_and_sample` | `POST /api/v1/forward_and_sample` | `model`, token-valued `inputs`, `sampling_config`; sampled protein tensor and optional statistics |
| ESMFold2 `fold_all_atom` | `POST /api/v1/fold_all_atom` | Serialized `all_atom_input`, `model`, folding settings; complex state and confidence values become `MolecularComplexResult` |

Authorization is `Bearer <token>`. The transport prefixes `/api/v1/`, submits
JSON, and unwraps a `data` envelope where applicable. Tensor-heavy responses
may use binary formats; `logits()` defaults to requesting bytes with
`return-bytes: true` and an SDK-specific `Accept` header. Do not assume all
responses are ordinary JSON arrays or bypass the SDK decoder.

## Error and retry behavior

Many SDK methods catch HTTP failures and **return `ESMProteinError`**. Others can
raise it. Network failures are wrapped as error code 500; deterministic request
serialization/response-parsing failures become 400. A `requests.HTTPError`
handler is insufficient: the released transport uses `httpx` and SDK errors.

```python
from esm.sdk.api import ESMProteinError

def require_success(result):
    if isinstance(result, ESMProteinError):
        raise result
    return result
```

The SDK retries errors 429, 500, 502, 503 and 504, whether returned or raised,
using bounded exponential jitter (default five attempts). Do not add unbounded
outer retries. A timeout does not establish that the server did no work; retrying
a stochastic inference can produce another result and consume resources. A
finite per-request timeout is not a global batch deadline. Never use a paid
inference call merely to claim a token is valid.

## Bounded concurrent generation

Illustrative authenticated inference. Each request owns its generation config;
`asyncio.gather` preserves input order and failures remain linked to IDs.

```python
import asyncio
import os
from esm.sdk.forge import ESM3ForgeInferenceClient
from esm.sdk.api import ESMProtein, ESMProteinError, GenerationConfig

async def generate_many(records, concurrency=4):
    if concurrency < 1:
        raise ValueError("concurrency must be positive")
    semaphore = asyncio.Semaphore(concurrency)
    async with ESM3ForgeInferenceClient(
        model="esm3-medium-2024-08", url="https://biohub.ai",
        token=os.environ["ESM_API_KEY"], request_timeout=120,
        max_retry_attempts=3,
    ) as client:
        async def run_one(record):
            record_id, prompt = record
            masks = prompt.count("_")
            if masks == 0:
                raise ValueError("Sequence generation needs masked positions")
            async with semaphore:
                result = await client.async_generate(
                    ESMProtein(sequence=prompt),
                    GenerationConfig(track="sequence", num_steps=min(20, masks)),
                )
            if isinstance(result, ESMProteinError):
                return record_id, {"error_code": result.error_code}
            return record_id, {"sequence": result.sequence}
        return await asyncio.gather(*(run_one(record) for record in records))
```

Use bounded chunks for very large iterables rather than creating millions of
pending tasks. The SDK also supplies `parallel_executor()` with
`execute_batch(user_func=..., ...)`; `batch_executor` is deprecated. These are
concurrent on-demand requests, distinct from the newer submitted batch-job API.
The submitted max-accuracy batch workflow is outside the recipes audited here.

Save successful records and failures separately with input IDs, model ID and
complete settings. Cache keys must include every conditioning track, checkpoint
or hosted revision, SDK version, and config. Do not log keys or sensitive sequence
payloads. Inspect current account quotas in the console; no fixed RPM, prices,
SageMaker deployment availability or enterprise data-residency promises are
asserted here.

Sources: [factories](https://github.com/Biohub/esm/blob/main/esm/sdk/__init__.py),
[client serialization](https://github.com/Biohub/esm/blob/main/esm/sdk/forge.py),
[transport](https://github.com/Biohub/esm/blob/main/esm/sdk/base_forge_client.py),
[retry rules](https://github.com/Biohub/esm/blob/main/esm/sdk/retry.py),
[parallel executor](https://github.com/Biohub/esm/blob/main/esm/utils/forge_context_manager.py).

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":6057,"sha256":"a8685316dc695ac878bcb5c6d27730d989b6e8fe0748350de71e1c8edc7a391b"} -->
````markdown
# Review evidence — 2026-09-30

## Release and primary sources

The target is the published `esm==3.4.1.post1` wheel (uploaded 2026-09-16),
not the earlier 3.2.3 API or an unpinned GitHub checkout. The wheel's SHA-256
was checked against official PyPI metadata. Current upstream `main` documentation
was cross-checked against that released source before adopting its examples.

| Primary source | What was verified |
| --- | --- |
| [PyPI release](https://pypi.org/project/esm/3.4.1.post1/) and [release JSON](https://pypi.org/pypi/esm/3.4.1.post1/json) | Python >=3.12; Torch >=2.11,<2.12; Transformers >=4.57.6,<5; Linux x86_64 GPU dependency markers |
| [Biohub repository](https://github.com/Biohub/esm) | Current local ESMC/ESMFold2 interfaces, Biohub migration, open ESMC6B weights |
| [ESM3 README](https://github.com/Biohub/esm/blob/main/_assets/ESM3_README.md) | Local/hosted model IDs, masked generation, clearing tracks before a round trip |
| [SDK factories](https://github.com/Biohub/esm/blob/main/esm/sdk/__init__.py) | Distinct ESM3/ESMC/folding factories, Biohub defaults, import-time token capture |
| [SDK types](https://github.com/Biohub/esm/blob/main/esm/sdk/api.py) | Generation/Folding/Logits configs, per-track output containers, PDB methods |
| [Hosted clients](https://github.com/Biohub/esm/blob/main/esm/sdk/forge.py) | Exact endpoint names, request and response fields, ESMProteinError values, MSA warning, omitted pair-chain IPTM flag |
| [HTTP transport](https://github.com/Biohub/esm/blob/main/esm/sdk/base_forge_client.py) and [retry](https://github.com/Biohub/esm/blob/main/esm/sdk/retry.py) | Bearer auth, `/api/v1/`, httpx, timeout semantics, bounded retries and response decoding |
| [Native ESMC](https://github.com/Biohub/esm/blob/main/esm/models/esmc/model.py), [tokenizer](https://github.com/Biohub/esm/blob/main/esm/models/esmc/tokenizer.py), [compatibility](https://github.com/Biohub/esm/blob/main/esm/models/esmc/compatibility.py) | Batched token API, special tokens, hidden states, deprecated wrapper differences |
| [Generation implementation](https://github.com/Biohub/esm/blob/main/esm/utils/generation.py), [function tokenizer](https://github.com/Biohub/esm/blob/main/esm/tokenization/function_tokenizer.py), [annotation type](https://github.com/Biohub/esm/blob/main/esm/utils/types.py) | Track masking, temperature annealing, supported-label validation, 1-based inclusive annotations |
| [Complex input types](https://github.com/Biohub/esm/blob/main/esm/utils/structure/input_builder.py) | Typed polymer/ligand inputs, list-valued CCD IDs, zero-based modification indices |
| [ESMC300M](https://huggingface.co/biohub/ESMC-300M), [ESMC600M](https://huggingface.co/biohub/ESMC-600M), [ESMC6B](https://huggingface.co/biohub/ESMC-6B), [ESMFold2](https://huggingface.co/biohub/ESMFold2) | Model cards, 2048-token ESMC context, weight availability and license notices |
| [Legacy Meta ESM](https://github.com/facebookresearch/esm) | Separate `fair-esm` distribution and ESM2/ESMFold APIs |
| [scikit-learn pitfalls](https://scikit-learn.org/stable/common_pitfalls.html), [PCA](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html), [KMeans](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html) | Leakage boundaries, PCA dimension bounds, explicit clustering settings |

Public Hugging Face model metadata and the three small ESMC `config.json` files
were fetched without authentication or weights. Configs reported dimensions
960/1152/2560, layers 30/36/80, and 2048 maximum position metadata. All parsed
with the released `EsmcConfig`. Public access metadata does not test weight
loading, hosted account access or model quality. ESMC cards list MIT plus
`other` with a third-party-notice link; retain those notices rather than treating
all dependency licenses as MIT.

## Executed checks

The suite in `tests/esm/` exercises a two-layer, 32-dimensional random ESMC model
on CPU. It checks native batch/individual equivalence, token axes and hidden
states, residue-only pooling including NaN padding, malformed inputs and context
length, legacy SDK output containers, tiny saved-checkpoint reload, and a
synthetic two-residue PDB round trip. Random weights establish software behavior,
not learned scientific performance.

`httpx.MockTransport` exercises actual released ESM3 generation, ESMC
encode/logits/decode, and folding transport paths with synthetic responses. It
checks host/path, bearer-header construction, request timeout, payload fields,
response envelopes, and returned 400/401 error values. Folding serialization
checks reproduce the unsupported distogram flag and absent pair-chain IPTM
request field. These checks do not call Biohub or use real keys.

The isolated suite uses Python 3.12, esm 3.4.1.post1, Torch 2.11.0 and
Transformers 4.57.6. The documentation's tiny native ESMC example, small-dataset
clustering recipe (2 and 12 synthetic rows), and variant bookkeeping with a fake
generator were also run. Every Python code fence was syntax-checked. The PDB
fixture warns about absent entity metadata, expected for its minimal synthetic
input; sequence and coordinates round-trip correctly.

## Verification boundaries

No pretrained model weights, full protein datasets or CUDA toolchains were
downloaded. Pretrained ESM3/ESMC/ESMFold2 inference, fine tuning, function-vocabulary
assets, Flash Attention, multi-GPU/Fold-CP, authenticated service availability,
rate limits, pricing, and scientific performance were not executed. Examples
requiring these are explicitly illustrative. The skill does not claim tested
SageMaker deployment, direct submitted batch-job workflows, or an API-compatible
migration from `fair-esm`.

The old workflow diagram connected ESMC/t-SNE output to ESMFold2 and labeled
folding as `esm.sdk.client()`. Those relationships are incorrect: ESMC features,
ESM3 generation and ESMFold2 folding are distinct routes. A replacement must
show their separate input/output contracts and prediction/validation boundary.

````

<a id="resource-87638ec0985efc91"></a>

### `references/workflows.md`

<!-- embedded-resource: {"path":"references/workflows.md","encoding":"utf-8","bytes":7248,"sha256":"8dfd67723fc2ad01aba912bb3522bcaa7706b315ffaf554337d477625f38c41d"} -->
````markdown
# Worked ESM workflows

These recipes target `esm==3.4.1.post1`. Pretrained generation and folding remain
illustrative; tiny random-model embedding behavior and synthetic downstream
analysis were executed. Scientific quality requires task-specific evaluation.

## Variant library with preserved constraints

Start from an identified parent and an explicit set of mutable positions. This
example takes a loaded ESM3 `model` and a real `parent_sequence`; positions are
**0-based Python indices**. A sampled position need not change amino acid, so
record realized changes as well as masks. The local seed below controls mask
selection only; it does not seed the hosted model.

```python
import random
from esm.sdk.api import ESMProtein, ESMProteinError, GenerationConfig

rng = random.Random(17)
mutable_positions = list(range(len(parent_sequence)))  # Exclude fixed sites first.
variants = {}
for attempt in range(20):
    positions = rng.sample(mutable_positions, k=min(3, len(mutable_positions)))
    if not positions:
        raise ValueError("No mutable positions")
    prompt = list(parent_sequence)
    for position in positions:
        prompt[position] = "_"
    prompt = "".join(prompt)
    result = model.generate(ESMProtein(sequence=prompt), GenerationConfig(
        track="sequence", num_steps=min(20, len(positions)), temperature=0.7,
    ))
    if isinstance(result, ESMProteinError):
        raise result
    sequence = result.sequence
    if sequence is None or len(sequence) != len(parent_sequence) or "_" in sequence:
        raise ValueError("Incomplete or wrong-length generation")
    if any(a != "_" and a != b for a, b in zip(prompt, sequence)):
        raise ValueError("Generation changed a fixed residue")
    changes = [i for i, (a, b) in enumerate(zip(parent_sequence, sequence)) if a != b]
    if changes and sequence not in variants:
        variants[sequence] = {"attempt": attempt, "masks": positions, "changes": changes}
```

Deduplicate, retain candidate IDs and rejected attempts, and avoid claiming 20
attempts yield 20 distinct variants. For a GFP project, use an experimentally
annotated parent and mapped essential residues: a word such as
`green_fluorescent_protein` or a chosen range does not enforce chromophore
chemistry. Function prompts require the model's actual vocabulary.

## Structure-conditioned design and screening

Use the inverse-folding recipe in `esm3-api.md` with an explicit PDB chain and
cloned coordinates. For each candidate:

1. Confirm length, fixed residues, alphabet, chain mapping and absence of masks.
2. Predict again from a **sequence-only** input. Retaining target coordinates
   conditions the result and prevents a meaningful round-trip check.
3. Compare matching finite atoms after superposition. Report residue coverage,
   missing regions, structural deviations and model confidence together.
4. Prioritize designs using a specified, validated assay model or experimental
   protocol. Increasing total hydrophobic fraction is not a valid generic
   stability objective; it can promote aggregation or harm solubility.
5. Save candidate sequences as valid FASTA (headers and sequence lines only);
   put properties, parent IDs, mutations, seeds and model settings in JSON/TSV.

Coordinate existence is a software-success check, not biological validation.
Neither confidence nor same-model structure agreement establishes improved
stability, preserved catalytic function or experimental success. Keep candidate
selection criteria explicit and plan the relevant wet-lab assay.

## Embedding clustering and representative selection

Compute residue-only features using `embed_sequences` from
`scripts/esm_embeddings.py`, in memory-bounded batches. Keep a parallel list of
unique input IDs; do not use an embedding-only cache across model revisions.
The following consumes a real `(N,D)` finite feature matrix. Synthetic vectors
were used to validate its small-dataset behavior, not biological clusters.

```python
import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import normalize

X = np.asarray(embeddings, dtype=float)
if X.ndim != 2 or len(X) < 2 or X.shape[1] == 0 or not np.isfinite(X).all():
    raise ValueError("Need at least two finite, nonempty embedding vectors")
if np.any(np.linalg.norm(X, axis=1) == 0):
    raise ValueError("Zero embeddings cannot be used for cosine-style comparison")
X = normalize(X)
unique_count = len(np.unique(X, axis=0))
n_clusters = min(5, len(X), unique_count)
clusterer = KMeans(n_clusters=n_clusters, n_init=10, random_state=42).fit(X)
labels = clusterer.labels_
representative_indices = []
for label in np.unique(labels):
    indices = np.flatnonzero(labels == label)
    distances = np.linalg.norm(X[indices] - clusterer.cluster_centers_[label], axis=1)
    representative_indices.append(int(indices[np.argmin(distances)]))

# Exploratory coordinates; cluster in the defined feature space, not in t-SNE.
components = min(2, len(X) - 1, X.shape[1])
projection = PCA(n_components=components).fit_transform(X)
```

The representative indices refer to the original input order. Choose clustering
settings using task-specific stability checks and biological controls; automatic
`min(5,...)` is a runnable illustration, not a scientifically chosen cluster
count. A one-component projection needs a one-dimensional plot. If using t-SNE,
require `perplexity < N`, record settings and seed, and avoid interpreting visual
separation as evidence of separate functions.

## Function prediction with embeddings

For a supervised task, curate labels and split homologous sequence groups into
train/validation/test before fitting a classifier. Fit scalers, PCA, feature
selection and hyperparameters on training/validation data only; retain an
independent test set. Report class balance and suitable metrics/calibration,
not accuracy alone on an arbitrary random split. A pretrained-model benchmark
also needs an explicit policy for training-set homology and historical leakage.

ESM3 function annotations are model hypotheses; compare them with experimentally
supported annotations and assess false positives. Low sampling temperature does
not turn them into calibrated probabilities. Do not assign names such as
"kinase" to arbitrary toy sequences and use those as evaluation truth.

## Reproducibility record

Save input identifiers, exact sequences and hashes, selected chain/residue maps,
model/checkpoint revision or hosted ID, SDK version, mask positions, generated
candidates, confidence outputs, settings and all applicable seeds. Define whether
a reported result is synthetic code verification, pretrained inference, or
experimental validation. Retain errors without presenting failed records as
completed predictions.

Sources: [ESM3 generation example](https://github.com/Biohub/esm/blob/main/_assets/ESM3_README.md),
[ESMC interface](https://github.com/Biohub/esm/blob/main/esm/models/esmc/model.py),
[scikit-learn leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html),
[PCA](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html),
[KMeans](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html).

````

<a id="resource-f56fdfe1baa7e324"></a>

### `scripts/esm_embeddings.py`

<!-- embedded-resource: {"path":"scripts/esm_embeddings.py","encoding":"utf-8","bytes":4740,"sha256":"3047f16e784730fd730010e98d0ce5b02643958f2224109df1fe1ba9606c0ada"} -->
````python
"""Residue-only ESMC embeddings, without loading weights or contacting a service.

Use with esm 3.4.1.post1. Callers supply a loaded model/tokenizer or SDK tensors.
Only nonempty, unaligned, single-chain amino-acid sequences are accepted here.
"""

from collections.abc import Sequence

import torch

AMINO_ACIDS = frozenset("ACDEFGHIKLMNPQRSTVWYXBZUO")


def validate_sequence(sequence: str) -> None:
    if not isinstance(sequence, str) or not sequence:
        raise ValueError("Expected a nonempty amino-acid sequence")
    if len(sequence) > 2046:
        raise ValueError("ESMC's 2048-token context allows at most 2046 plain residues")
    invalid = set(sequence) - AMINO_ACIDS
    if invalid:
        raise ValueError(f"Unsupported sequence characters: {sorted(invalid)!r}")


def mean_pool_residues(
    hidden: torch.Tensor,
    attention_mask: torch.Tensor,
    special_tokens_mask: torch.Tensor,
) -> torch.Tensor:
    """Pool B,T,D states over actual residues; exclude CLS/EOS/padding.

    Masks must use 0/1 entries. Invalid/padded states are masked before summing,
    so a NaN padding value cannot contaminate a valid sequence embedding.
    """
    if hidden.ndim != 3 or hidden.shape[-1] == 0:
        raise ValueError("Expected nonempty hidden states with shape (B, T, D)")
    if attention_mask.shape != hidden.shape[:2] or special_tokens_mask.shape != hidden.shape[:2]:
        raise ValueError("Masks must match the hidden-state batch and token axes")
    for mask in (attention_mask, special_tokens_mask):
        if not torch.all((mask == 0) | (mask == 1)):
            raise ValueError("Masks must contain only 0 and 1")
    keep = attention_mask.to(hidden.device).bool() & ~special_tokens_mask.to(hidden.device).bool()
    counts = keep.sum(dim=1)
    if torch.any(counts == 0):
        raise ValueError("Each sequence must have at least one residue")
    if not torch.isfinite(hidden[keep]).all():
        raise ValueError("Nonfinite residue embeddings")
    clean = hidden.float().masked_fill(~keep.unsqueeze(-1), 0)
    return clean.sum(dim=1) / counts.unsqueeze(-1)


def embed_sequences(model, tokenizer, sequences: Sequence[str]) -> torch.Tensor:
    """Return CPU (B,D) residue means using the native EsmcForMaskedLM API.

    This is one padded batch. The caller chooses a batch size fitting memory.
    No truncation, implicit sequence cleaning, model loading, or network calls.
    """
    if isinstance(sequences, str) or not sequences:
        raise ValueError("Provide a nonempty collection of sequences")
    for sequence in sequences:
        validate_sequence(sequence)
    if model.training:
        raise ValueError("Put the model in evaluation mode before embedding")
    inputs = tokenizer(
        list(sequences), padding=True, return_tensors="pt",
        return_special_tokens_mask=True, truncation=False,
    )
    special = inputs.pop("special_tokens_mask")
    residue_counts = (inputs["attention_mask"].bool() & ~special.bool()).sum(1)
    if residue_counts.tolist() != [len(sequence) for sequence in sequences]:
        raise ValueError("Tokenizer changed the number of residues")
    device = next(model.parameters()).device
    inputs = {key: value.to(device) for key, value in inputs.items()}
    with torch.inference_mode():
        output = model(**inputs)
        pooled = mean_pool_residues(
            output.last_hidden_state, inputs["attention_mask"], special
        )
    return pooled.cpu()


def sdk_residue_embeddings(
    tokens: torch.Tensor,
    embeddings: torch.Tensor,
    tokenizer,
    sequence_length: int,
) -> torch.Tensor:
    """Extract L,D residues from a single-chain SDK (1,L+2,D) response.

    Reject unexpected layouts instead of silently assigning BOS to residue 1.
    This helper intentionally excludes padded/multichain SDK inputs.
    """
    if sequence_length < 1 or tokens.ndim != 1:
        raise ValueError("Expected a positive sequence length and 1D tokens")
    if tokens.numel() != sequence_length + 2:
        raise ValueError("Expected exactly CLS, L residues, EOS")
    if embeddings.ndim != 3 or embeddings.shape[:2] != (1, tokens.numel()):
        raise ValueError("Expected SDK embeddings with shape (1, L+2, D)")
    if tokens[0].item() != tokenizer.cls_token_id or tokens[-1].item() != tokenizer.eos_token_id:
        raise ValueError("Missing expected CLS/EOS boundary tokens")
    special_ids = set(tokenizer.all_special_ids)
    if any(token in special_ids for token in tokens[1:-1].tolist()):
        raise ValueError("Unexpected special token within sequence")
    residues = embeddings[0, 1:-1].float()
    if not torch.isfinite(residues).all():
        raise ValueError("Nonfinite residue embeddings")
    return residues

````
