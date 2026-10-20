---
name: cheminformatics-diffdock
description: "Predicts protein-small-molecule binding poses with DiffDock and DiffDock-L from PDB or sequence plus SMILES/SDF/MOL2. Covers batch docking, pose triage, confidence interpretation, and validation. Use for molecular docking and virtual-screening pose generation, not binding-affinity prediction."
relations: "cheminformatics-rdkit, materials-chemistry-rowan, protein-design-tamarind"
metadata:
  category: "cheminformatics"
  display-name: "DiffDock: protein-small-molecule docking"
  source-file: "cheminformatics/cheminformatics-diffdock.md"
  updated: "2026-10-20"
  color: "#BE123C"
  vibe: "Predicts protein-small-molecule binding poses with DiffDock and DiffDock-L from PDB or sequence plus SMILES/SDF/MOL2."
---

# DiffDock: protein-small-molecule docking

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize cheminformatics-diffdock --output /tmp/cheminformatics-diffdock-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

DiffDock-L generates candidate ligand poses and ranks them by model confidence.
Confidence is neither a measured probability of correctness nor binding affinity.
Use this skill for one pair, batches, or separate receptor conformations; treat
library-wide confidence sorting as pose triage, not hit identification.

## Verified scope

Targets the current [v1.1.3 release](https://github.com/gcorso/DiffDock/releases/tag/v1.1.3).
Released source and current main's identical `inference.py` were checked on
2026-09-30. Bundled helpers were tested on tiny synthetic inputs; pretrained docking,
ESMFold, CUDA, Docker, GNINA, and hosted-demo execution were **not** run in this
review. Commands requiring those components are source-verified recipes, not
successful end-to-end demonstrations.

## Set up the upstream environment

```bash
git clone --branch v1.1.3 --depth 1 https://github.com/gcorso/DiffDock.git
cd DiffDock
conda env create --file environment.yml
conda activate diffdock
```

The upstream environment pins Python 3.9.18, CUDA 11.7 Torch/PyG wheels and old
scientific dependencies. Do not substitute current `torch` or the unrelated PyPI
`esm` package for `fair-esm`. The published CUDA environment is not a macOS-native
installation recipe. Follow upstream Docker instructions if suitable:

```bash
docker pull rbgcsail/diffdock
docker run -it --gpus all --entrypoint /bin/bash rbgcsail/diffdock
micromamba activate diffdock
```

Record the image digest: its unversioned tag need not equal the checked source.
PDB-based inference has a CPU path; sequence folding calls `.cuda()` unconditionally.
ESM2 embeddings are needed even for PDB inputs. First use can download docking,
ESM2 and (for sequence inputs) ESMFold weights and build SO(2)/SO(3) tables. Budget
storage and memory for all components; do not assume a single small checkpoint.

Run this skill's checker from the **DiffDock checkout** using its absolute path:

```bash
python /path/to/diffdock-skill/scripts/setup_check.py
```

It checks imports/files, not successful model loading, scientific validity, or full
version compatibility. An existing but incomplete score-model directory suppresses
upstream's automatic download; inspect checkpoint files when restoring a partial run.

## Prepare traceable inputs

1. Select the biological assembly/chains and a defensible protonation/tautomer state.
   Record receptor and ligand identifiers, file hashes, preparation choices, source
   coordinates, software versions, and intended stereochemistry. Missing atoms,
   waters, cofactors, metal coordination, and induced fit need explicit judgment.
2. Use PDB for the receptor or a complete amino-acid sequence. No ellipses. Upstream
   ESM2 truncates each chain at 1022 residues; longer chains can cause graph/embedding
   mismatches. Do not silently trim a biological target to make a run pass.
3. Use a SMILES or ligand file. Source readers support `.sdf`, `.mol2`, `.pdb`,
   `.pdbqt`; SDF input uses its first record. Existing ligand coordinates are
   discarded and a conformer regenerated. Inputting a pose does not restrain docking.
4. Use a fresh output directory for each run. Reusing one can leave old rank files
   from failed or differently sampled jobs. Preserve the expected input-ID manifest.

## Single pair

Run from the upstream repository root, with real prepared inputs:

```bash
python -m inference \
  --config default_inference_args.yaml \
  --protein_path protein.pdb \
  --ligand_description "CC(=O)Oc1ccccc1C(=O)O" \
  --out_dir results/run_001/ \
  --loglevel INFO
```

For sequence input, replace `--protein_path` with `--protein_sequence` and a full
sequence; this adds ESMFold/CUDA requirements and structural uncertainty.
Use the registered name `--ligand_description`, not argparse's implicit abbreviation
`--ligand` from the README.

Typical output (scores shown here are illustrative):

```text
results/run_001/complex_0/
  rank1.sdf
  rank1_confidence0.87.sdf
  rank2_confidence0.42.sdf
  ...
  rank10_confidence-1.23.sdf
```

`rank1.sdf` duplicates the top pose. Filename confidence is rounded to two decimals;
upstream rank reflects the original model score. `--save_visualisation` additionally
writes `rank<N>_reverseprocess.pdb`, not the SDFs themselves.

## Batch and ensemble runs

CSV columns are `complex_name,protein_path,ligand_description,protein_sequence`.
Use unique explicit names; paths resolve relative to the **inference working
directory**, not the CSV's directory. Protein path takes precedence over sequence.
The helper deliberately rejects unsafe/duplicate/blank names, empty batches,
duplicate headers and malformed sequence strings before inference.

```bash
python /path/to/diffdock-skill/scripts/prepare_batch_csv.py --create --output batch.csv
# Replace all example rows with the real inputs; run validation from inference CWD.
python /path/to/diffdock-skill/scripts/prepare_batch_csv.py batch.csv --validate
python -m inference --config default_inference_args.yaml \
  --protein_ligand_csv batch.csv --out_dir results/batch_001/ --batch_size 10
```

Validation checks paths and SMILES, not PDB/file chemistry or model suitability.
If validating elsewhere, `--base-dir` must equal the later inference working
directory; it does not rewrite the CSV. A SMILES slash or backslash encodes bond
stereochemistry and must not be treated as a path separator.

For an ensemble, provide one row per receptor conformation with distinct names.
Preserve each conformation's coordinates and identity. Confidence across structures
is not calibrated and cannot select a thermodynamically preferred state.

`batch_size` batches candidate poses within a complex; complexes are processed
sequentially. Arbitrary user-complex inference has **no** `--esm_embeddings_path`
or `--chain_cutoff` option. It creates ESM2 embeddings internally; benchmark dataset
preparation scripts are not a user-complex embedding cache. See the
[parameter contract](#resource-d97d5e0343abe913) before adapting examples.

## Change sampling safely

**YAML overwrites matching CLI values.** Appending `--samples_per_complex 20` to the
default configuration command still uses 10. Copy the bundled configuration and edit
its existing values:

```bash
cp /path/to/diffdock-skill/assets/custom_inference_config.yaml run_config.yaml
```

For example, change `samples_per_complex: 10` to `samples_per_complex: 20` in that
file, then run with `--config run_config.yaml`. Keep the released schedule and
coupled temperatures unless testing a justified alternative. More steps or a higher
torsion temperature do not guarantee better accuracy. Historical keys present in
upstream YAML can be accepted but unused; the bundled template removes those keys.

## Inspect completion and poses

```bash
python /path/to/diffdock-skill/scripts/analyze_results.py results/batch_001/ --top 5
python /path/to/diffdock-skill/scripts/analyze_results.py results/batch_001/ --export poses.csv
```

The helper deduplicates the `rank1.sdf` convenience copy and rejects multiple scored
files with one rank (possible stale-run contamination). It inventories filenames;
it does not validate SDF chemistry. `--top`/`--threshold` filter printed summaries;
CSV export contains every parsed pose. `--best` sorts cross-complex scores for triage
only. Match output IDs and pose counts to the input manifest and inspect upstream
failed/skipped counts: process exit alone does not prove every complex succeeded.

Use upstream's rough confidence bands, with the helper's explicit boundary convention:

| Band | Helper range | Interpretation |
| --- | --- | --- |
| High | `c > 0` | Higher model confidence; independent validation still required |
| Moderate | `-1.5 < c <= 0` | Uncertain pose hypothesis |
| Low | `c <= -1.5` | Low confidence; not evidence of no binding |

The README omits equality cases; these helper boundaries are conventions, not
validated cutoffs. Do not convert these values to probabilities or affinity scores.

For each selected pose, check molecular identity, stereochemistry, bond geometry,
planarity, internal strain and receptor clashes (for example with PoseBusters), then
inspect interactions and alternative pockets. Retain raw and refined coordinates.
Relaxation changes the artifact and requires another validation pass. External GNINA,
MM/GBSA, or free-energy workflows need their own preparation and uncertainty checks;
none automatically establishes binding affinity or experimental activity.

## Limits and troubleshooting

- Small-molecule docking is the validated scope. Large biomolecules, covalent bonds,
  coordination chemistry and flexible receptor rearrangements require other treatment;
  no universal mass/residue cutoff establishes applicability.
- CUDA OOM: reduce `batch_size`; this does not reduce the resident ESM model or receptor
  graph size. Sequence folding has a separate memory requirement.
- Poor/low-confidence poses: inspect receptor preparation, ligand state and alternate
  conformations before increasing samples. More sampling cannot repair wrong chemistry.
- Do not automatically delete cofactors/waters, fragment a ligand, or crop a target to
  improve a score; those change the scientific problem.

[Workflow recipes](#resource-c5cc2fcca7b8f3d5) cover input generation and
separate GNINA scoring. [Confidence and limitations](#resource-9e2f9f75b2615717)
covers independent validation. The [upstream UI](https://github.com/gcorso/DiffDock/tree/v1.1.3/app)
runs with `python app/main.py`; its PDB/ligand upload interface is not a documented REST
API. A [public demo](https://huggingface.co/spaces/reginabarzilaygroup/DiffDock-Web) exists;
availability and hosted model identity must be checked before use.

## Method citations

- Corso et al., [DiffDock: Diffusion Steps, Twists, and Turns for Molecular Docking](https://arxiv.org/abs/2210.01776), ICLR 2023.
- Corso et al., [Deep Confident Steps to New Pockets: Strategies for Docking Generalization](https://arxiv.org/abs/2402.18396), ICLR 2024 (DiffDock-L).


## Runtime notes

### Environment and dependencies

Requires the upstream DiffDock v1.1.3 repository/environment (Python 3.9.18, PyTorch 1.13.1, fair-esm 2.0.0, RDKit/PyG) or its Docker image. Network and disk space for model weights; CUDA required by upstream sequence-folding path. Bundled CSV helper needs pandas and RDKit.

### Declared tool interfaces

`Read Write Edit Bash Glob Grep`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/batch_template.csv`](#resource-ef1768a5299c5f01)
- [`assets/custom_inference_config.yaml`](#resource-0c10f4543ea37457)
- [`references/confidence_and_limitations.md`](#resource-9e2f9f75b2615717)
- [`references/parameters_reference.md`](#resource-d97d5e0343abe913)
- [`references/workflows_examples.md`](#resource-c5cc2fcca7b8f3d5)
- [`scripts/analyze_results.py`](#resource-9299a3d3c7ede63f)
- [`scripts/prepare_batch_csv.py`](#resource-ae58d4027af80ec1)
- [`scripts/setup_check.py`](#resource-d1ad7b70832e08f2)

<a id="resource-ef1768a5299c5f01"></a>

### `assets/batch_template.csv`

<!-- embedded-resource: {"path":"assets/batch_template.csv","encoding":"utf-8","bytes":410,"sha256":"fa759ceb9e93d6be7c972bb0150987230e1bab1cc7ca215c7f3411b9b9f5aa15"} -->
````csv
complex_name,protein_path,ligand_description,protein_sequence
example_1,protein1.pdb,CC(=O)Oc1ccccc1C(=O)O,
example_2,,COc1ccc(C#N)cc1,MSKGEELFTGVVPILVELDGDVNGHKFSVSGEGEGDATYGKLTLKFICTTGKLPVPWPTLVTTFSYGVQCFSRYPDHMKQHDFFKSAMPEGYVQERTIFFKDDGNYKTRAEVKFEGDTLVNRIELKGIDFKEDGNILGHKLEYNYNSHNVYIMADKQKNGIKVNFKIRHNIEDGSVQLADHYQQNTPIGDGPVLLPDNHYLSTQSALSKDPNEKRDHMVLLEFVTAAGITHGMDELYK
example_3,protein3.pdb,ligand3.sdf,

````

<a id="resource-0c10f4543ea37457"></a>

### `assets/custom_inference_config.yaml`

<!-- embedded-resource: {"path":"assets/custom_inference_config.yaml","encoding":"utf-8","bytes":1147,"sha256":"2fc8591df8808d025468483f00743c66dc8bad341b70a02b092e2e93df57e67d"} -->
````yaml
# DiffDock v1.1.3 user-complex inference, consumed settings only.
# YAML OVERRIDES matching CLI arguments. Edit values here, do not append duplicate keys.
# These retain upstream tuned defaults; no accuracy/temperature presets are established.
model_dir: ./workdir/v1.1/score_model
confidence_model_dir: ./workdir/v1.1/confidence_model
ckpt: best_ema_inference_epoch_model.pt
confidence_ckpt: best_model_epoch75.pt
old_score_model: false
old_confidence_model: true
inference_steps: 20
actual_steps: 19
no_final_step_noise: true
samples_per_complex: 10
initial_noise_std_proportion: 1.4601642460337794
temp_psi_rot: 0.9022615585677628
temp_psi_tor: 0.5946212391366862
temp_psi_tr: 0.727287304570729
temp_sampling_rot: 2.06391612594481
temp_sampling_tor: 7.044261621607846
temp_sampling_tr: 1.170050527854316
temp_sigma_data_rot: 0.7464326999906034
temp_sigma_data_tor: 0.6943254174849822
temp_sigma_data_tr: 0.9299802531572672
# Optional: save_visualisation: true adds a reverse-process PDB, not the pose SDFs.
# To change sampling count, edit samples_per_complex above.
# If changing the schedule, validate actual_steps alongside inference_steps.

````

<a id="resource-9e2f9f75b2615717"></a>

### `references/confidence_and_limitations.md`

<!-- embedded-resource: {"path":"references/confidence_and_limitations.md","encoding":"utf-8","bytes":4884,"sha256":"766668ff5c653e42f44de6d8409cc12a68e9dc5f1bb7bfc4e47a02902a2a4d58"} -->
````markdown
# Confidence, scientific scope and validation

Reviewed against DiffDock v1.1.3 source/README and the DiffDock-L paper on 2026-09-30.

## Meaning of a score

DiffDock's confidence model ranks candidate poses for a protein-ligand pair. It does
not output a calibrated binding probability, dissociation constant, selectivity,
residence time or ADMET endpoint. Even if confidence correlates with binding in a
particular dataset, that does not establish an affinity model.

The upstream FAQ gives rough top-pose bands `c > 0`, `-1.5 < c < 0`, `c < -1.5`;
it does not define equality. The helper assigns zero to Moderate and -1.5 to Low.
These conventions and thresholds are not guarantees of pose correctness. Filename
values have only two decimal places; preserve upstream rank and original artifacts.
Nonfinite or missing scores are Unknown, not zero or Low.

Comparison across different ligands and receptor conformations is difficult and not
calibrated. `analyze_results.py --best` is a convenience for inspection, not a ranking
of compounds by potency. Low confidence does not prove a ligand cannot bind. Multiple
similar sampled poses are not independent replicates; consensus can repeat model bias.

## Applicability

The trained/tested problem is small-molecule docking to proteins. Success at parsing a
peptide, nucleotide, macrocycle, metal-containing compound or very large ligand does
not demonstrate reliable modeling. There is no universal molecular-weight or residue
count rule that makes such inputs supported. Covalent binding and accurate coordination
chemistry require appropriate specialist methods. DiffDock does not perform a fully
flexible receptor search; separate conformations provide separate hypotheses.

The original DiffDock and DiffDock-L have different training/evaluation settings.
DiffDock-L adds data and generalization strategies including Binding MOAD and van der
Mers augmentation; record the checkpoint and assess similarity/leakage against its
training data before describing performance on a new benchmark. Do not label all new
proteins or membrane proteins categorically supported/unsupported without evidence.

## Validation workflow

1. Check intended ligand molecular graph, charge, tautomer and stereochemistry. The
   upstream file-input route removes existing conformers and generates a new one.
2. Reconcile input IDs with output ranks and failed/skipped counts. Avoid reused output
   directories. Both a silent skip and a stale output can masquerade as success.
3. Check atom/bond identity, stereochemistry, bond lengths/angles, aromatic planarity,
   internal strain and receptor clashes using independent tools such as PoseBusters.
   These checks establish plausibility constraints, not experimental correctness.
4. Visually review candidate pockets, biologically relevant chains, conserved waters,
   cofactors and metal coordination. Do not remove meaningful components blindly.
5. For any refinement, keep raw and refined structures and the mapping between them.
   Relax in the actual downstream force field with appropriate ligand parameters;
   revalidate afterwards. Rescoring does not repair an invalid pose automatically.
6. If a reference pose is available, align receptors consistently and compare ligand
   atoms with a chemically valid symmetry mapping. A low RMSD does not replace
   stereochemical/clash validation. Without a reference, do not report pose accuracy.
7. Assess affinity with a separately validated model or protocol when needed. GNINA,
   MM/GBSA and free-energy methods have different assumptions and error sources; no
   universal accuracy ordering or mandatory rescoring workflow applies to every system.
8. Report uncertainty and validate experimentally where warranted.

## Upstream implementation limits

- PDB inference still generates ESM2 embeddings. Per-chain tokenization truncates at
  1022 residues; inspect long-chain targets for mismatched embedding/graph lengths.
- Sequence folding calls CUDA regardless of CPU fallback elsewhere and adds folding
  uncertainty. A plausible fold need not be the ligand-bound conformation.
- The inference loop can skip individual complexes. Exit status is insufficient.
- The `batch_size` is for samples within each complex, not concurrent protein pairs.
- The supported inference CLI offers neither a pocket-selection flag nor a precomputed
  ESM-embedding flag. Changing chain selection changes the prepared input itself.

## Sources

- [Upstream confidence FAQ and scope](https://github.com/gcorso/DiffDock/blob/v1.1.3/README.md)
- [Input preparation and ESM2/ESMFold implementation](https://github.com/gcorso/DiffDock/blob/v1.1.3/utils/inference_utils.py)
- [DiffDock-L paper](https://arxiv.org/abs/2402.18396)
- [Original DiffDock paper](https://arxiv.org/abs/2210.01776)
- [PoseBusters documentation](https://posebusters.readthedocs.io/en/latest/)

````

<a id="resource-d97d5e0343abe913"></a>

### `references/parameters_reference.md`

<!-- embedded-resource: {"path":"references/parameters_reference.md","encoding":"utf-8","bytes":5371,"sha256":"c7e5cc0c71f89f5620de973f967095eb76119d4716400d776bf4e11d155e4906"} -->
````markdown
# DiffDock v1.1.3 inference contract

Reviewed 2026-09-30 against released `inference.py`, its YAML, and current main
(commit `85c49b60d3e0b0182a59ee43a34a6d7036981284`, same inference file).
This covers user-complex inference, not `evaluate` or training.

## Configuration wins over command line

`main()` loads YAML **after** argparse and overwrites matching argument values.
Therefore `--config default_inference_args.yaml --samples_per_complex 20` still
uses the YAML value 10. Edit a copied YAML for any key present there. YAML accepts
unknown keys without validating that inference uses them; acceptance is not support.

The bundled `assets/custom_inference_config.yaml` retains the released numerical
sampling defaults, contains only consumed inference settings, and explicitly uses
`old_confidence_model`, the actual parser/model-construction name.

| Option | Released effective default with default YAML | Meaning |
| --- | --- | --- |
| `model_dir` | `./workdir/v1.1/score_model` | Score model parameters/checkpoint |
| `confidence_model_dir` | `./workdir/v1.1/confidence_model` | Confidence model parameters/checkpoint |
| `ckpt` | `best_ema_inference_epoch_model.pt` | Score weights |
| `confidence_ckpt` | `best_model_epoch75.pt` | Confidence weights; parser alone instead defaults to `best_model.pt` |
| `old_score_model` | false | Architecture switch, requiring compatible weights; not a model downloader |
| `old_confidence_model` | true | Confidence architecture switch |
| `samples_per_complex` | 10 | Pose candidates per pair |
| `batch_size` | 10 | Samples processed together within a complex; complexes iterate one at a time |
| `inference_steps` | 20 | Construct the diffusion time schedule |
| `actual_steps` | 19 | Number of sampling steps executed; keep consistent with schedule |
| `no_final_step_noise` | true | Omit last-step stochastic noise |
| `initial_noise_std_proportion` | 1.4601642460337794 | Initial translation noise setting |
| `choose_residue` | false | Alternative initial positioning near sampled residue |
| `save_visualisation` | false | Additional reverse-process PDB trajectory; pose SDFs always written |
| `out_dir` | `results/user_inference` | Run-specific output directory |
| `loglevel` | WARNING | `-l`, `--log`, or `--loglevel`; INFO includes successful-run summary |

Temperature defaults (copy full precision from the asset): translation/rotation/
torsion `temp_sampling` approximately 1.170/2.064/7.044, `temp_psi` 0.727/0.902/0.595,
`temp_sigma_data` 0.930/0.746/0.694. Psi is a sampler weighting parameter, **not a
protein psi dihedral**. These coupled settings are empirically tuned. Increasing one
does not establish monotonic diversity or accuracy; no validated flexible/rigid presets
are supplied. More candidates can improve search coverage, without guaranteeing success.

## Input options

- `protein_ligand_csv`: columns `complex_name,protein_path,ligand_description,protein_sequence`.
  Overrides single-complex inputs. Upstream fills blank names with `complex_<index>`;
  the helper intentionally requires explicit safe unique names to avoid collisions.
- Single pair: `complex_name`, `protein_path` or `protein_sequence`, and
  `ligand_description`. Always use the full latter name; README's `--ligand` works
  only as argparse's currently unambiguous abbreviation, not a registered alias.
- Protein paths and ligand file paths resolve relative to **process CWD**, not CSV location.
- Ligands: SMILES attempted first, then `.sdf`, `.mol2`, `.pdb`, `.pdbqt` readers.
  Only the first SDF record is used. Input file conformers are removed and regenerated;
  a supplied pose is not a starting-pose restraint. Preserve stereochemistry and IDs.

## Options that do not work as formerly documented

`--esm_embeddings_path`, `--chain_cutoff`, `--split`, `--tqdm`, `--ode`, `--no_random`,
`--no_model`, `--resample_rdkit`, and `--limit_failures` are not inference parser options.
Some belong to evaluation/training. The released default YAML contains historical
keys (`old_filtering_model`, `sigma_schedule`, `inf_sched_alpha/beta`, `no_random`,
`no_random_pocket`, `resample_rdkit`, `ode`, `different_schedules`, `limit_failures`,
`no_model`) which this inference path does not consume. Inference hard-codes the
`expbeta` schedule. Do not present unused YAML values as operational controls.

The parser also exposes `gnina_*` fields, but `main()` never passes them into the
sampler's GNINA branch; use a separate verified GNINA invocation for refinement.
Do not disable the confidence model: output writing indexes its scores.

`datasets/esm_embedding_preparation.py` has `--dataset`, `--data_dir`, `--out_file`,
not `--protein_ligand_csv`; it prepares FASTA (PDBBind) or sequence dictionaries
(MOAD), not a `.pt` embedding tensor. Arbitrary user-complex inference generates
ESM2 embeddings internally and has no public CLI embedding-cache flag.

## Sources

- [Released inference parser, YAML merge, outputs](https://github.com/gcorso/DiffDock/blob/v1.1.3/inference.py)
- [Released default settings](https://github.com/gcorso/DiffDock/blob/v1.1.3/default_inference_args.yaml)
- [Input processing and ESM truncation](https://github.com/gcorso/DiffDock/blob/v1.1.3/utils/inference_utils.py)
- [Dataset sequence preparation](https://github.com/gcorso/DiffDock/blob/v1.1.3/datasets/esm_embedding_preparation.py)

````

<a id="resource-c5cc2fcca7b8f3d5"></a>

### `references/workflows_examples.md`

<!-- embedded-resource: {"path":"references/workflows_examples.md","encoding":"utf-8","bytes":4963,"sha256":"dcc1444c0090fcca35b4563897a505b506ac93e2168c311e1ce226e5e041b322"} -->
````markdown
# DiffDock workflow recipes

These target v1.1.3 user-complex inference. Input generation and local helper tests
were executed with synthetic fixtures; pretrained docking and external GNINA/GUI
commands were source-checked, not executed. Replace illustrative filenames with
prepared inputs. Run upstream commands from its repository root.

## Generate a traceable screening batch

This Python recipe expects a CSV with `compound_id,smiles`, unique IDs, and a prepared
`target_protein.pdb`. It preserves source identifiers instead of relabeling filtered
rows. Generated names must pass the helper's safe-name rule. Screening here produces
poses for later assessment, not a validated affinity ranking.

```python
import csv
from pathlib import Path
import pandas as pd

library = Path("ligand_library.csv")
with library.open(newline="") as handle:
    header = next(csv.reader(handle))
if len(header) != len(set(header)):
    raise ValueError("Duplicate library columns")
ligands = pd.read_csv(library, dtype=str, keep_default_na=False)
if ligands.empty or ligands["compound_id"].eq("").any() or ligands["compound_id"].duplicated().any():
    raise ValueError("Require nonempty library and unique nonempty compound IDs")
rows = pd.DataFrame({
    "complex_name": "compound_" + ligands["compound_id"],
    "protein_path": str(Path("target_protein.pdb").resolve()),
    "ligand_description": ligands["smiles"],
    "protein_sequence": "",
})
rows.to_csv("screening.csv", index=False)
```

```bash
python /path/to/diffdock-skill/scripts/prepare_batch_csv.py screening.csv --validate
python -m inference --config default_inference_args.yaml \
  --protein_ligand_csv screening.csv --out_dir results/screening_001/ --loglevel INFO
python /path/to/diffdock-skill/scripts/analyze_results.py results/screening_001/ --export all_poses.csv
```

Reconcile every `complex_name` with output directories and expected ranks. A missing
output is a failed/skipped result, not a nonbinder. Preserve input CSV, configuration,
checkpoint identity, source revision, logs, and raw outputs together.

## Receptor ensemble

Use one row per known conformation, retaining the same ligand state. This illustrative
input generator does not perform protein preparation:

```python
from pathlib import Path
import pandas as pd

conformations = ["conf1.pdb", "conf2.pdb", "conf3.pdb"]
pd.DataFrame({
    "complex_name": [f"ensemble_{i}" for i in range(len(conformations))],
    "protein_path": [str(Path(name).resolve()) for name in conformations],
    "ligand_description": ["CC(=O)Oc1ccccc1C(=O)O"] * len(conformations),
    "protein_sequence": [""] * len(conformations),
}).to_csv("ensemble.csv", index=False)
```

Copy the bundled config and edit `samples_per_complex` to 20 if increased sampling is
justified. The YAML value wins over CLI values. Run with the copied config, ensemble
CSV and a fresh output directory. Inspect all conformations; score differences are
not relative binding free energies.

## GNINA as a separate step

The [official GNINA CLI](https://github.com/gnina/gnina) supports receptor/ligand input
and `--score_only`. This illustrative loop scores existing poses without relaxation:

```bash
for pose in results/screening_001/compound_001/rank*_confidence*.sdf; do
    test -f "$pose" || continue
    gnina --receptor target_protein.pdb --ligand "$pose" --score_only > "${pose%.sdf}_gnina.txt"
done
```

Keep different score fields, units, versions and model identities separate. An affinity
model's output is an estimate requiring appropriate validation; confidence is not its
substitute. `score_only` does not relax a pose. For subsequent minimization, preserve
raw coordinates and ligand stereochemistry, specify a compatible protein/ligand force
field and protonation model, and recheck the result.

A generic OpenMM `ForceField('amber14-all.xml', ...)` does not parameterize an arbitrary
ligand. A valid minimization workflow must add the ligand topology/coordinates, obtain
its parameters, build the combined system, set positions in the Context, and validate
atom mapping/units before minimization. No incomplete OpenMM snippet is supplied here.

## Local GUI

```bash
python app/main.py
```

Upstream documents `http://localhost:7860`. The released interface takes a PDB ID or
uploaded receptor and ligand SMILES/file; sequence input is supported by inference CLI,
not this GUI. The application may download a structure given a PDB ID, so record the
retrieved structure and its biological interpretation. Hosted demo operations and
network transfer of private inputs require the user's intended destination.

## Sources

- [Inference and configuration](https://github.com/gcorso/DiffDock/blob/v1.1.3/inference.py)
- [Released web interface](https://github.com/gcorso/DiffDock/blob/v1.1.3/app/main.py)
- [GNINA CLI reference](https://github.com/gnina/gnina)
- [OpenMM application guide](https://docs.openmm.org/latest/userguide/application/02_running_sims.html)

````

<a id="resource-9299a3d3c7ede63f"></a>

### `scripts/analyze_results.py`

<!-- embedded-resource: {"path":"scripts/analyze_results.py","encoding":"utf-8","bytes":12403,"sha256":"c19179691697c87fae5dee610dbf83b0c7cee93ac2a3340274786af0c67ecfe5"} -->
````python
#!/usr/bin/env python3
"""
DiffDock Results Analysis Script

This script analyzes DiffDock prediction results, extracting confidence scores,
ranking predictions, and generating summary reports.

Usage:
    python analyze_results.py results/output_dir/
    python analyze_results.py results/ --top 50 --threshold 0.0
    python analyze_results.py results/ --export summary.csv
"""

import argparse
import os
import sys
import math
from pathlib import Path
from collections import defaultdict
import re


def parse_confidence_scores(results_dir):
    """
    Parse confidence scores from DiffDock output directory.

    Args:
        results_dir: Path to DiffDock results directory

    Returns:
        dict: Dictionary mapping complex names to their predictions and scores
    """
    results = {}
    results_path = Path(results_dir)

    # An unrelated input SDF in a batch root must not hide all nested poses.
    parsed = parse_single_complex(results_path)
    for subdir in sorted(results_path.iterdir()):
        if subdir.is_dir():
            complex_results = parse_single_complex(subdir)
            if complex_results:
                results[subdir.name] = complex_results
    if parsed:
        if results:
            raise ValueError('Mixed single-complex and batch pose layout; select one run directory')
        results['single_complex'] = parsed

    return results


def parse_single_complex(complex_dir):
    """Parse results for a single complex."""
    predictions_by_rank = {}

    # Look for SDF files with rank information
    for sdf_file in complex_dir.glob("*.sdf"):
        filename = sdf_file.name

        # Current DiffDock writes rank1_confidence0.87.sdf; older runs may use rank_1.sdf.
        rank_match = re.match(r'^rank_?([1-9]\d*)(?:_|\.)', filename)
        if rank_match:
            rank = int(rank_match.group(1))

            # Try to extract confidence score from filename or separate file
            confidence = extract_confidence_score(sdf_file, complex_dir)

            prediction = {
                'rank': rank,
                'file': sdf_file.name,
                'path': str(sdf_file),
                'confidence': confidence
            }

            existing = predictions_by_rank.get(rank)
            if existing and 'confidence' in filename and 'confidence' in existing['file']:
                raise ValueError(f'Duplicate scored files for rank {rank} in {complex_dir}; use a fresh output directory')
            if (
                existing is None
                or (existing['confidence'] is None and confidence is not None)
                or ('confidence' in filename and 'confidence' not in existing['file'])
            ):
                predictions_by_rank[rank] = prediction

    # Sort by rank
    predictions = list(predictions_by_rank.values())
    predictions.sort(key=lambda x: x['rank'])

    return {'predictions': predictions} if predictions else None


def extract_confidence_score(sdf_file, complex_dir):
    """
    Extract confidence score for a prediction.

    Tries multiple methods:
    1. Extract from current filename format, e.g. rank1_confidence0.87.sdf
    2. Read from legacy confidence_scores.txt file
    3. Parse from SDF file properties
    """
    # Method 1: Filename
    conf_match = re.search(r'(?:confidence|conf)_?([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)', sdf_file.name)
    if conf_match:
        return finite_score(conf_match.group(1))

    # Method 2: legacy confidence_scores.txt
    confidence_file = complex_dir / "confidence_scores.txt"
    if confidence_file.exists():
        try:
            with open(confidence_file) as f:
                lines = f.readlines()
                # Extract rank from filename
                rank_match = re.search(r'rank_?(\d+)', sdf_file.name)
                if rank_match:
                    rank = int(rank_match.group(1))
                    if 1 <= rank <= len(lines):
                        return finite_score(lines[rank - 1].strip())
        except Exception:
            pass

    # Method 3: Parse from SDF file
    try:
        with open(sdf_file) as f:
            content = f.read()
            # Look for confidence score in SDF properties. An SDF data item is
            # written as `> <confidence>` followed by the value on the next
            # line, so the separator class has to admit the closing angle
            # bracket as well as a colon.
            conf_match = re.search(r'confidence[>:\s]+([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)', content, re.IGNORECASE)
            if conf_match:
                return finite_score(conf_match.group(1))
    except Exception:
        pass

    return None


def finite_score(value):
    """Nonfinite scores carry no interpretable confidence."""
    score = float(value)
    return score if math.isfinite(score) else None


def classify_confidence(score):
    """Classify confidence score into categories."""
    if score is None or not math.isfinite(score):
        return "Unknown"
    elif score > 0:
        return "High"
    elif score > -1.5:
        return "Moderate"
    else:
        return "Low"


def print_summary(results, top_n=None, min_confidence=None):
    """Print a formatted summary of results."""

    print("\n" + "="*80)
    print("DiffDock Results Summary")
    print("="*80)

    all_predictions = []

    for complex_name, data in results.items():
        predictions = data.get('predictions', [])

        print(f"\n{complex_name}")
        print("-" * 80)

        if not predictions:
            print("  No predictions found")
            continue

        # Filter by confidence if specified
        filtered_predictions = predictions
        if min_confidence is not None:
            filtered_predictions = [p for p in predictions if p['confidence'] is not None and p['confidence'] >= min_confidence]

        # Limit to top N if specified
        if top_n is not None:
            filtered_predictions = filtered_predictions[:top_n]

        for pred in filtered_predictions:
            confidence = pred['confidence']
            confidence_class = classify_confidence(confidence)

            conf_str = f"{confidence:>7.3f}" if confidence is not None else "   N/A"
            print(f"  Rank {pred['rank']:2d}: Confidence = {conf_str} ({confidence_class:8s}) | {pred['file']}")

            # Add to all predictions for overall statistics
            if confidence is not None:
                all_predictions.append((complex_name, pred['rank'], confidence))

        # Show statistics for this complex
        if filtered_predictions and any(p['confidence'] is not None for p in filtered_predictions):
            confidences = [p['confidence'] for p in filtered_predictions if p['confidence'] is not None]
            print(f"\n  Statistics: {len(filtered_predictions)} predictions")
            print(f"    Mean confidence: {sum(confidences)/len(confidences):.3f}")
            print(f"    Max confidence:  {max(confidences):.3f}")
            print(f"    Min confidence:  {min(confidences):.3f}")

    # Overall statistics
    if all_predictions:
        print("\n" + "="*80)
        print("Overall Statistics")
        print("="*80)

        confidences = [conf for _, _, conf in all_predictions]
        print(f"  Total predictions:    {len(all_predictions)}")
        print(f"  Total complexes:      {len(results)}")
        print(f"  Mean confidence:      {sum(confidences)/len(confidences):.3f}")
        print(f"  Max confidence:       {max(confidences):.3f}")
        print(f"  Min confidence:       {min(confidences):.3f}")

        # Confidence distribution
        high = sum(1 for c in confidences if c > 0)
        moderate = sum(1 for c in confidences if -1.5 < c <= 0)
        low = sum(1 for c in confidences if c <= -1.5)

        print(f"\n  Confidence distribution:")
        print(f"    High (> 0):          {high:4d} ({100*high/len(confidences):5.1f}%)")
        print(f"    Moderate (-1.5 to 0): {moderate:4d} ({100*moderate/len(confidences):5.1f}%)")
        print(f"    Low (<= -1.5):        {low:4d} ({100*low/len(confidences):5.1f}%)")

    print("\n" + "="*80)


def export_to_csv(results, output_path):
    """Export results to CSV file."""
    import csv

    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['complex_name', 'rank', 'confidence', 'confidence_class', 'file_path'])

        for complex_name, data in results.items():
            predictions = data.get('predictions', [])
            for pred in predictions:
                confidence = pred['confidence']
                confidence_class = classify_confidence(confidence)
                conf_value = confidence if confidence is not None else ''

                writer.writerow([
                    complex_name,
                    pred['rank'],
                    conf_value,
                    confidence_class,
                    pred['path']
                ])

    print(f"[OK] Exported results to: {output_path}")


def get_top_predictions(results, n=10, sort_by='confidence'):
    """Get top N predictions across all complexes."""
    all_predictions = []

    for complex_name, data in results.items():
        predictions = data.get('predictions', [])
        for pred in predictions:
            if pred['confidence'] is not None:
                all_predictions.append({
                    'complex': complex_name,
                    **pred
                })

    # Sort by confidence (descending)
    all_predictions.sort(key=lambda x: x['confidence'], reverse=True)

    return all_predictions[:n]


def print_top_predictions(results, n=10):
    """Print top N predictions across all complexes."""
    top_preds = get_top_predictions(results, n)

    print("\n" + "="*80)
    print(f"Top {n} Predictions Across All Complexes")
    print("Confidence triage only: scores across complexes are not calibrated affinity rankings.")
    print("="*80)

    for i, pred in enumerate(top_preds, 1):
        confidence_class = classify_confidence(pred['confidence'])
        print(f"{i:2d}. {pred['complex']:30s} | Rank {pred['rank']:2d} | "
              f"Confidence: {pred['confidence']:7.3f} ({confidence_class})")

    print("="*80)


def main():
    parser = argparse.ArgumentParser(
        description='Analyze DiffDock prediction results',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze all results in directory
  python analyze_results.py results/output_dir/

  # Show only top 5 predictions per complex
  python analyze_results.py results/ --top 5

  # Filter by confidence threshold
  python analyze_results.py results/ --threshold 0.0

  # Export to CSV
  python analyze_results.py results/ --export summary.csv

  # Show top 20 predictions across all complexes
  python analyze_results.py results/ --best 20
        """
    )

    parser.add_argument('results_dir', help='Path to DiffDock results directory')
    parser.add_argument('--top', '-t', type=int,
                        help='Show only top N predictions per complex')
    parser.add_argument('--threshold', type=float,
                        help='Minimum confidence threshold')
    parser.add_argument('--export', '-e', metavar='FILE',
                        help='Export results to CSV file')
    parser.add_argument('--best', '-b', type=int, metavar='N',
                        help='Show top N predictions across all complexes')

    args = parser.parse_args()

    # Validate results directory
    if not Path(args.results_dir).is_dir():
        print(f"Error: Results directory not found: {args.results_dir}")
        return 1

    # Parse results
    print(f"Analyzing results in: {args.results_dir}")
    try:
        results = parse_confidence_scores(args.results_dir)
    except ValueError as error:
        print(f"Error: {error}")
        return 1

    if not results:
        print("No DiffDock results found in directory")
        return 1

    # Print summary
    print_summary(results, top_n=args.top, min_confidence=args.threshold)

    # Print top predictions across all complexes
    if args.best:
        print_top_predictions(results, args.best)

    # Export to CSV if requested
    if args.export:
        export_to_csv(results, args.export)

    return 0


if __name__ == '__main__':
    sys.exit(main())

````

<a id="resource-ae58d4027af80ec1"></a>

### `scripts/prepare_batch_csv.py`

<!-- embedded-resource: {"path":"scripts/prepare_batch_csv.py","encoding":"utf-8","bytes":10886,"sha256":"237c8b851c0967905c9af14c8abc0190ea929924f827d53afc0a44170890a5f7"} -->
````python
#!/usr/bin/env python3
"""
DiffDock Batch CSV Preparation and Validation Script

This script helps prepare and validate CSV files for DiffDock batch processing.
It checks for required columns, validates file paths, and ensures SMILES strings
are properly formatted.

Usage:
    python prepare_batch_csv.py input.csv --validate
    python prepare_batch_csv.py --create --output batch_input.csv
"""

import argparse
import csv
import re
import os
import sys
import pandas as pd
from pathlib import Path

try:
    from rdkit import Chem
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False
    print("[WARN] RDKit not available. SMILES-only rows cannot pass validation.")


def validate_smiles(smiles_string):
    """Validate a SMILES string using RDKit."""
    if not RDKIT_AVAILABLE:
        return False, "RDKit not available; chemistry validation was not performed"

    try:
        mol = Chem.MolFromSmiles(smiles_string)
        if mol is None or mol.GetNumAtoms() == 0:
            return False, "Invalid SMILES structure"
        return True, "Valid SMILES"
    except Exception as e:
        return False, str(e)


def validate_file_path(file_path, base_dir=None):
    """Validate that a file path exists."""
    if pd.isna(file_path) or file_path == "":
        return True, "Empty (will use protein_sequence)"

    # Handle relative paths
    if base_dir:
        full_path = Path(base_dir) / file_path
    else:
        full_path = Path(file_path)

    if full_path.is_file():
        return True, f"File exists: {full_path}"
    else:
        return False, f"File not found: {full_path}"


def validate_csv(csv_path, base_dir=None):
    """
    Validate a DiffDock batch input CSV file.

    Args:
        csv_path: Path to CSV file
        base_dir: Inference working directory for relative paths (default: current directory)

    Returns:
        bool: True if validation passes
        list: List of validation messages
    """
    messages = []
    valid = True

    # Read CSV
    try:
        with open(csv_path, newline="", encoding="utf-8-sig") as handle:
            reader = csv.reader(handle, strict=True)
            header = next(reader)
            if len(header) != len(set(header)):
                raise ValueError("Duplicate CSV column names")
            for line_number, fields in enumerate(reader, 2):
                if len(fields) != len(header):
                    raise ValueError(f"CSV row {line_number} has {len(fields)} fields; expected {len(header)}")
        df = pd.read_csv(csv_path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        messages.append(f"[OK] Successfully read CSV with {len(df)} rows")
    except Exception as e:
        messages.append(f"[FAIL] Error reading CSV: {e}")
        return False, messages

    # Check required columns
    required_cols = ['complex_name', 'protein_path', 'ligand_description', 'protein_sequence']
    missing_cols = [col for col in required_cols if col not in df.columns]

    if missing_cols:
        messages.append(f"[FAIL] Missing required columns: {', '.join(missing_cols)}")
        valid = False
    else:
        messages.append("[OK] All required columns present")

    # Set base directory
    if base_dir is None:
        base_dir = Path.cwd()

    if df.empty:
        messages.append("[FAIL] CSV contains no complexes")
        valid = False
    seen_names = set()

    # Validate each row. The per-row checks index the required columns
    # directly, so they can only run once every one of them is present --
    # otherwise a CSV missing a column raises KeyError instead of reporting it.
    rows = [] if missing_cols else df.iterrows()
    for idx, row in rows:
        row_msgs = []

        # Names become output directory names and ESM labels upstream.
        name = row['complex_name']
        if not name:
            row_msgs.append("Missing complex_name")
            valid = False
        elif not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]*", name) or name in {"NA", "N/A", "NULL", "null", "None", "NaN", "nan"}:
            row_msgs.append("Unsafe complex_name; use a letter/underscore followed by letters, digits, _, . or - (not an NA token)")
            valid = False
        if name in seen_names:
            row_msgs.append("Duplicate complex_name would overwrite output")
            valid = False
        seen_names.add(name)

        # Check that either protein_path or protein_sequence is provided
        has_protein_path = not pd.isna(row['protein_path']) and row['protein_path'] != ""
        has_protein_seq = not pd.isna(row['protein_sequence']) and row['protein_sequence'] != ""

        if not has_protein_path and not has_protein_seq:
            row_msgs.append("Must provide either protein_path or protein_sequence")
            valid = False
        elif has_protein_path and has_protein_seq:
            row_msgs.append("Warning: Both protein_path and protein_sequence provided, will use protein_path")

        # Validate protein path if provided
        if has_protein_path:
            file_valid, msg = validate_file_path(row['protein_path'], base_dir)
            if not file_valid:
                row_msgs.append(f"Protein file issue: {msg}")
                valid = False

        if has_protein_seq and not has_protein_path:
            sequence = row['protein_sequence']
            if not re.fullmatch(r"[ACDEFGHIKLMNPQRSTVWYXBZUO]+(?::[ACDEFGHIKLMNPQRSTVWYXBZUO]+)*", sequence):
                row_msgs.append("Invalid protein_sequence; provide full uppercase amino-acid sequence, no ellipsis")
                valid = False
            elif any(len(chain) > 1022 for chain in sequence.split(':')):
                row_msgs.append("Protein chain exceeds upstream inference ESM truncation length (1022 residues)")
                valid = False

        # Upstream tries SMILES first: / and backslash encode stereochemistry.
        ligand_desc = row['ligand_description']
        if not ligand_desc:
            row_msgs.append("Missing ligand_description")
            valid = False
        else:
            smiles_valid, msg = validate_smiles(ligand_desc)
            if not smiles_valid:
                suffix = Path(ligand_desc).suffix
                if suffix in {'.sdf', '.mol2', '.pdb', '.pdbqt'}:
                    file_valid, file_msg = validate_file_path(ligand_desc, base_dir)
                    if not file_valid:
                        row_msgs.append(f"Ligand file issue: {file_msg}")
                        valid = False
                else:
                    row_msgs.append(f"SMILES issue: {msg}")
                    valid = False

        if row_msgs:
            messages.append(f"\nRow {idx + 1} ({row.get('complex_name', 'unnamed')}):")
            for msg in row_msgs:
                messages.append(f"  - {msg}")

    # Summary
    messages.append(f"\n{'='*60}")
    if valid:
        messages.append("[OK] CSV validation PASSED - input paths and SMILES checked; docking and file chemistry not validated")
    else:
        messages.append("[FAIL] CSV validation FAILED - please fix issues above")

    return valid, messages


def create_template_csv(output_path, num_examples=3):
    """Create a template CSV file with example entries."""

    if num_examples < 1:
        raise ValueError("num_examples must be at least 1")
    examples = {
        'complex_name': ['example1', 'example2', 'example3'][:num_examples],
        'protein_path': ['protein1.pdb', '', 'protein3.pdb'][:num_examples],
        'ligand_description': [
            'CC(=O)Oc1ccccc1C(=O)O',  # Aspirin SMILES
            'COc1ccc(C#N)cc1',  # Example SMILES
            'ligand.sdf'  # Example file path
        ][:num_examples],
        'protein_sequence': [
            '',  # Empty - using PDB file
            'MSKGEELFTGVVPILVELDGDVNGHKFSVSGEGEGDATYGKLTLKFICTTGKLPVPWPTLVTTFSYGVQCFSRYPDHMKQHDFFKSAMPEGYVQERTIFFKDDGNYKTRAEVKFEGDTLVNRIELKGIDFKEDGNILGHKLEYNYNSHNVYIMADKQKNGIKVNFKIRHNIEDGSVQLADHYQQNTPIGDGPVLLPDNHYLSTQSALSKDPNEKRDHMVLLEFVTAAGITHGMDELYK',  # GFP sequence
            ''  # Empty - using PDB file
        ][:num_examples]
    }

    df = pd.DataFrame(examples)
    df.to_csv(output_path, index=False)

    return df


def main():
    parser = argparse.ArgumentParser(
        description='Prepare and validate DiffDock batch CSV files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Validate existing CSV
  python prepare_batch_csv.py input.csv --validate

  # Create template CSV
  python prepare_batch_csv.py --create --output batch_template.csv

  # Create template with 2 example rows
  python prepare_batch_csv.py --create --output template.csv --num-examples 2

  # Validate with custom base directory for relative paths
  python prepare_batch_csv.py input.csv --validate --base-dir /path/to/data/
        """
    )

    parser.add_argument('csv_file', nargs='?', help='CSV file to validate')
    parser.add_argument('--validate', action='store_true',
                        help='Validate the CSV file')
    parser.add_argument('--create', action='store_true',
                        help='Create a template CSV file')
    parser.add_argument('--output', '-o', help='Output path for template CSV')
    parser.add_argument('--num-examples', type=int, default=3,
                        help='Number of example rows in template, 1-3 (default: 3)')
    parser.add_argument('--base-dir', help='Planned inference working directory for relative paths (default: current directory)')

    args = parser.parse_args()

    # Create template
    if args.create:
        output_path = args.output or 'diffdock_batch_template.csv'
        df = create_template_csv(output_path, args.num_examples)
        print(f"[OK] Created template CSV: {output_path}")
        print(f"\nTemplate contents:")
        print(df.to_string(index=False))
        print(f"\nEdit this file with your protein-ligand pairs and run with:")
        print(f"  python -m inference --config default_inference_args.yaml \\")
        print(f"    --protein_ligand_csv {output_path} --out_dir results/")
        return 0

    # Validate CSV
    if args.validate or args.csv_file:
        if not args.csv_file:
            print("Error: CSV file required for validation")
            parser.print_help()
            return 1

        if not os.path.exists(args.csv_file):
            print(f"Error: CSV file not found: {args.csv_file}")
            return 1

        print(f"Validating: {args.csv_file}")
        print("="*60)

        valid, messages = validate_csv(args.csv_file, args.base_dir)

        for msg in messages:
            print(msg)

        return 0 if valid else 1

    # No action specified
    parser.print_help()
    return 1


if __name__ == '__main__':
    sys.exit(main())

````

<a id="resource-d1ad7b70832e08f2"></a>

### `scripts/setup_check.py`

<!-- embedded-resource: {"path":"scripts/setup_check.py","encoding":"utf-8","bytes":8940,"sha256":"f3b8207c947516020fce95dd109f987cd901aa623b71a9a22cc83c802ab0becc"} -->
````python
#!/usr/bin/env python3
"""
DiffDock Environment Setup Checker

This script verifies that the DiffDock environment is properly configured
and all dependencies are available.

Usage:
    python /path/to/skill/scripts/setup_check.py
    python /path/to/skill/scripts/setup_check.py --verbose
"""

import argparse
import sys
import os
from pathlib import Path


def check_python_version():
    """Check Python version."""
    import sys
    version = sys.version_info

    print("Checking Python version...")
    if version.major == 3 and version.minor == 9:
        print(f"  [OK] Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  [FAIL] Python {version.major}.{version.minor}.{version.micro} "
              f"(upstream environment.yml targets Python 3.9.18; other minors are not verified)")
        return False


def check_package(package_name, import_name=None, version_attr='__version__'):
    """Check if a Python package is installed."""
    if import_name is None:
        import_name = package_name

    try:
        module = __import__(import_name)
        version = module
        for attr in version_attr.split('.'):
            version = getattr(version, attr, None)
            if version is None:
                version = 'unknown'
                break
        print(f"  [OK] {package_name:20s} (version: {version})")
        return True
    except ImportError:
        print(f"  [FAIL] {package_name:20s} (not installed)")
        return False


def check_pytorch():
    """Check PyTorch installation and CUDA availability."""
    print("\nChecking PyTorch...")
    try:
        import torch
        print(f"  [OK] PyTorch version: {torch.__version__}")

        # Check CUDA
        if torch.cuda.is_available():
            print(f"  [OK] CUDA available: {torch.cuda.get_device_name(0)}")
            print(f"    - CUDA version: {torch.version.cuda}")
            print(f"    - Number of GPUs: {torch.cuda.device_count()}")
            return True, True
        else:
            print(f"  [WARN] CUDA not available (will run on CPU)")
            return True, False
    except ImportError:
        print(f"  [FAIL] PyTorch not installed")
        return False, False


def check_pytorch_geometric():
    """Check PyTorch Geometric installation."""
    print("\nChecking PyTorch Geometric...")
    packages = [
        ('torch-geometric', 'torch_geometric'),
        ('torch-scatter', 'torch_scatter'),
        ('torch-sparse', 'torch_sparse'),
        ('torch-cluster', 'torch_cluster'),
    ]

    all_ok = True
    for pkg_name, import_name in packages:
        if not check_package(pkg_name, import_name):
            all_ok = False

    return all_ok


def check_core_dependencies():
    """Check core DiffDock dependencies."""
    print("\nChecking core dependencies...")

    dependencies = [
        ('numpy', 'numpy'),
        ('scipy', 'scipy'),
        ('pandas', 'pandas'),
        ('rdkit', 'rdkit', '__version__'),
        ('biopython', 'Bio', '__version__'),
        ('pytorch-lightning', 'pytorch_lightning'),
        ('PyYAML', 'yaml'),
        ('ProDy', 'prody'),
        ('e3nn', 'e3nn'),
    ]

    all_ok = True
    for dep in dependencies:
        pkg_name = dep[0]
        import_name = dep[1]
        version_attr = dep[2] if len(dep) > 2 else '__version__'

        if not check_package(pkg_name, import_name, version_attr):
            all_ok = False

    return all_ok


def check_esm():
    """Check ESM (protein language model) installation."""
    print("\nChecking fair-esm (ESM2 embeddings for all inputs; ESMFold for sequences)...")
    try:
        import esm
        if not hasattr(esm, 'FastaBatchedDataset') or not hasattr(getattr(esm, 'pretrained', None), 'load_model_and_alphabet'):
            print("  [FAIL] Wrong/incomplete esm module; DiffDock requires fair-esm==2.0.0")
            return False
        print(f"  [OK] ESM installed (version: {esm.__version__ if hasattr(esm, '__version__') else 'unknown'})")
        return True
    except ImportError:
        print(f"  [FAIL] fair-esm not installed (required for PDB embeddings and protein sequence folding)")
        print(f"    Use the upstream environment.yml fair-esm[esmfold]==2.0.0 pin")
        return False


def check_diffdock_installation():
    """Check if DiffDock is properly installed/cloned."""
    print("\nChecking DiffDock installation...")

    # Look for key files
    key_files = [
        'inference.py',
        'default_inference_args.yaml',
        'environment.yml',
    ]

    found_files = []
    missing_files = []

    for filename in key_files:
        if Path(filename).is_file():
            found_files.append(filename)
        else:
            missing_files.append(filename)

    if found_files:
        print(f"  [OK] Found DiffDock files in current directory:")
        for f in found_files:
            print(f"    - {f}")
    else:
        print(f"  [WARN] DiffDock files not found in current directory")
        print(f"    Current directory: {os.getcwd()}")
        print(f"    Make sure you're in the DiffDock repository root")

    # Check for model checkpoints
    model_dir = Path('./workdir/v1.1/score_model')
    confidence_dir = Path('./workdir/v1.1/confidence_model')

    checkpoint_files = [model_dir / 'model_parameters.yml', model_dir / 'best_ema_inference_epoch_model.pt', confidence_dir / 'model_parameters.yml', confidence_dir / 'best_model_epoch75.pt']
    if all(path.is_file() and path.stat().st_size > 0 for path in checkpoint_files):
        print(f"  [OK] Model checkpoints found")
    else:
        print(f"  [WARN] Model checkpoints not found in ./workdir/v1.1/")
        print(f"    Models are downloaded on first run only if the score-model directory is absent; repair partial downloads")

    if missing_files:
        print(f"  [FAIL] Missing checkout files: {', '.join(missing_files)}")
    return not missing_files


def print_installation_instructions():
    """Print installation instructions if setup is incomplete."""
    print("\n" + "="*80)
    print("Installation Instructions")
    print("="*80)

    print("""
If DiffDock is not installed, follow these steps:

1. Clone the repository:
   git clone --branch v1.1.3 --depth 1 https://github.com/gcorso/DiffDock.git
   cd DiffDock

2. Create conda environment:
   conda env create --file environment.yml
   conda activate diffdock

3. Verify installation:
   python /path/to/skill/scripts/setup_check.py

For Docker installation:
   docker pull rbgcsail/diffdock
   docker run -it --gpus all --entrypoint /bin/bash rbgcsail/diffdock
   micromamba activate diffdock

For more information, visit: https://github.com/gcorso/DiffDock
    """)


def print_performance_notes(has_cuda):
    """Print performance notes based on available hardware."""
    print("\n" + "="*80)
    print("Performance Notes")
    print("="*80)

    if has_cuda:
        print("[OK] GPU detected; benchmark runtime and memory on your inputs.")
    else:
        print("[WARN] No GPU detected; PDB inference may be SIGNIFICANTLY slower on CPU.")
        print("Sequence folding in v1.1.3 calls CUDA unconditionally; provide a PDB on CPU.")
    print("First use can build lookup tables and download docking, ESM2 and ESMFold weights.")
    print("Import checks do not establish checkpoint compatibility or successful docking.")


def main():
    parser = argparse.ArgumentParser(
        description='Check DiffDock environment setup',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('--verbose', '-v', action='store_true',
                        help='Show detailed version information')

    args = parser.parse_args()

    print("="*80)
    print("DiffDock Environment Setup Checker")
    print("="*80)

    checks = []

    # Run all checks
    checks.append(("Python version", check_python_version()))

    pytorch_ok, has_cuda = check_pytorch()
    checks.append(("PyTorch", pytorch_ok))

    checks.append(("PyTorch Geometric", check_pytorch_geometric()))
    checks.append(("Core dependencies", check_core_dependencies()))
    checks.append(("ESM", check_esm()))
    checks.append(("DiffDock files", check_diffdock_installation()))

    # Summary
    print("\n" + "="*80)
    print("Summary")
    print("="*80)

    all_passed = all(result for _, result in checks)

    for check_name, result in checks:
        status = "[OK] PASS" if result else "[FAIL] FAIL"
        print(f"  {status:8s} - {check_name}")

    if all_passed:
        print("\n[OK] Dependency imports and checkout checks passed; verify pinned versions and run a small docking smoke test.")
        print_performance_notes(has_cuda)
        return 0
    else:
        print("\n[FAIL] Some checks failed. Please install missing dependencies.")
        print_installation_instructions()
        return 1


if __name__ == '__main__':
    sys.exit(main())

````
