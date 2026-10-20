---
name: cheminformatics-datamol
description: "Pythonic wrapper around RDKit with simplified interface and sensible defaults. Preferred for standard drug discovery including SMILES parsing, standardization, descriptors, fingerprints, clustering, 3D conformers, parallel processing. Returns native rdkit.Chem.Mol objects. For advanced control or custom parameters, use rdkit directly."
relations: "cheminformatics-medchem, cheminformatics-molfeat, cheminformatics-rdkit"
metadata:
  category: "cheminformatics"
  display-name: "Datamol Cheminformatics Skill"
  source-file: "cheminformatics/cheminformatics-datamol.md"
  updated: "2026-10-20"
  color: "#BE123C"
  vibe: "Pythonic wrapper around RDKit with simplified interface and sensible defaults."
---

# Datamol Cheminformatics Skill

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize cheminformatics-datamol --output /tmp/cheminformatics-datamol-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Datamol is a Python library that provides a lightweight, Pythonic abstraction layer over RDKit for molecular cheminformatics. Simplify complex molecular operations with sensible defaults, efficient parallelization, and modern I/O capabilities. All molecular objects are native `rdkit.Chem.Mol` instances, ensuring full compatibility with the RDKit ecosystem.

**Verified target:** datamol **0.13.0**, released September 9, 2026. Local checks used
Python 3.13 and RDKit 2026.03.6. Python 3.11+ and RDKit 2024.09+ are required.
The 0.13 distribution includes SELFIES, visualization, cloud, Excel and Parquet
runtime dependencies. Current API examples and verification limits are recorded in
[references/review.md](#resource-00e67b048597c58b). Pin the environment: RDKit upgrades can
change canonical representations and retained conformers. Compare chemical invariants,
not a fixed conformer count or an exact version-dependent canonical string.

**Key capabilities**:
- Molecular format conversion (SMILES, SELFIES, InChI)
- Structure standardization and sanitization
- Molecular descriptors and fingerprints
- 3D conformer generation and analysis
- Clustering and diversity selection
- Scaffold and fragment analysis
- Chemical reaction application
- Visualization and alignment
- Batch processing with parallelization
- Cloud storage support via fsspec

## Installation and Setup

Guide users to install datamol:

```bash
uv pip install "datamol==0.13.0"
```

RDKit and the S3/GCS, Excel/Parquet, visualization and SELFIES dependencies are
installed by the current distribution; separate feature extras are not required.
Use an isolated environment to avoid conflicting scientific-package requirements.

**Import convention**:
```python
import datamol as dm
```

## Core Workflows

Ten workflow areas, each with worked code, are documented in
[references/core_workflows.md](#resource-688810600118df66):

| # | Area | Covers |
| --- | --- | --- |
| 1 | Basic molecule handling | `to_mol`, batch conversion, error handling, canonical and isomeric SMILES, sanitization and full standardization |
| 2 | Reading and writing files | SDF, SMILES, CSV, Excel with rendered structures, the universal reader/writer, and cloud or HTTPS paths |
| 3 | Descriptors and properties | the standard descriptor set, parallel computation, aromaticity, stereochemistry, flexibility, and filtering |
| 4 | Fingerprints and similarity | ECFP4 and other types, pairwise and cross-set distances, nearest-neighbour lookup (Tanimoto distance = 1 − similarity) |
| 5 | Clustering and diversity | similarity clustering, diverse subset picking, and cluster centroids |
| 6 | Scaffold analysis | Bemis-Murcko scaffolds, grouping and counting, and scaffold-disjoint train/test splits |
| 7 | Fragmentation | fragmenting molecules, finding common fragments across a library, and fragment-based scoring |
| 8 | 3D conformers | generation, access, RMSD clustering, representative selection, and SASA |
| 9 | Visualization | grids, files, publication SVG, substructure alignment, atom and bond highlighting, conformer display |
| 10 | Chemical reactions | reaction SMARTS, applying to a molecule or a whole library |

Three end-to-end pipelines — load/filter/analyze, SAR by scaffold series, and virtual
screening — are in [references/workflow_patterns.md](#resource-8fc025580d83cc6c).

## Parallelization

Datamol includes built-in parallelization for many operations. Use `n_jobs` parameter:
- `n_jobs=1`: Sequential (no parallelization)
- `n_jobs=-1`: Use all available CPU cores
- `n_jobs=4`: Use 4 cores

**Functions supporting parallelization**:
- `dm.read_sdf(..., n_jobs=-1)`
- `dm.descriptors.batch_compute_many_descriptors(..., n_jobs=-1, batch_size=128)`
- `dm.cluster_mols(..., n_jobs=-1)`
- `dm.pdist(..., n_jobs=-1)`
- `dm.conformers.sasa(..., n_jobs=-1)`

**Progress bars**: Many batch operations support `progress=True` parameter.
For parallel descriptor batches, supply a positive `batch_size` (for example 128).
In the tested 0.13.0 stack the default None reaches joblib and raises when parallelism is enabled.

## Reference Documentation

For detailed API documentation, consult these reference files:

- **`references/core_api.md`**: Core namespace functions (conversions, standardization, fingerprints, clustering)
- **`references/io_module.md`**: File I/O operations (read/write SDF, CSV, Excel, remote files)
- **`references/conformers_module.md`**: 3D conformer generation, clustering, SASA calculations
- **`references/descriptors_viz.md`**: Molecular descriptors and visualization functions
- **`references/fragments_scaffolds.md`**: Scaffold extraction, BRICS/RECAP fragmentation
- **`references/reactions_data.md`**: Chemical reactions and toy datasets

## Best Practices

1. **Choose and record a task-specific standardization policy** for external molecules.
   Preserve original structures and IDs alongside transformed ones; metal disconnection,
   neutralization, salt stripping, and stereochemistry changes can alter the assayed entity.
   Do not apply these transformations automatically to organometallic or formulation tasks.
   The following is an illustrative policy for inputs where metal disconnection is intended:
   ```python
   mol = dm.standardize_mol(mol, disconnect_metals=True, normalize=True, reionize=True)
   ```

2. **Check for None values** after molecule parsing:
   ```python
   mol = dm.to_mol(smiles)
   if mol is None:
       raise ValueError("Invalid SMILES; retain the source row in the rejection log")
   ```

3. **Use parallel processing** for large datasets:
   ```python
   result = dm.parallelized(dm.to_mol, smiles_list, n_jobs=-1, progress=True)
   ```

4. **Use cloud I/O for the requested remote paths** with the selected provider credentials:
   ```python
   df = dm.read_sdf("s3://bucket/compounds.sdf", as_df=True, mol_column="mol")
   ```

5. **Use appropriate fingerprints** for similarity:
   - ECFP (Morgan): General purpose, structural similarity
   - MACCS: Fast, smaller feature space
   - Atom pairs: Considers atom pairs and distances

6. **Consider scale limitations**:
   - Butina clustering stores O(N²) pairwise distances; choose a size limit from the memory budget.
   - For larger datasets: use `pick_diverse` with a bounded `npick`; hierarchical clustering can also need quadratic memory.

7. **Scaffold splitting for ML**: Ensure proper train/test separation by scaffold

8. **Align molecules** when visualizing SAR series

## Error Handling

Illustrative input policy: provide `smiles_list` and retain source IDs plus failures alongside
the accepted molecules. Standardization is task-specific, not a repair guarantee.

```python
# Safe molecule creation
def safe_to_mol(smiles):
    try:
        mol = dm.to_mol(smiles)
        if mol is not None:
            mol = dm.standardize_mol(mol)
        return mol
    except Exception as e:
        print(f"Failed to process {smiles}: {e}")
        return None

# Safe batch processing
valid_mols = []
for smiles in smiles_list:
    mol = safe_to_mol(smiles)
    if mol is not None:
        valid_mols.append(mol)
```

## Integration with Machine Learning

Illustrative model template: supply aligned `train_mols`, `y_target`, and held-out `test_mols`.
Split compounds by the task-appropriate scaffold/group before fitting any learned preprocessing.

Datamol ships with `scipy` and `scikit-learn` as dependencies. Import them as normal PyPI packages — they are not scripts bundled in this skill.

```python
import numpy as np

# Use the same fingerprint schema for training and held-out molecules.
fp_options = dict(fp_type="ecfp", radius=2, fpSize=2048, includeChirality=True)
X = np.stack([dm.to_fp(mol, **fp_options) for mol in train_mols])
X_test = np.stack([dm.to_fp(mol, **fp_options) for mol in test_mols])

# Train model (scikit-learn PyPI package)
from sklearn.ensemble import RandomForestRegressor  # third-party library
model = RandomForestRegressor(random_state=42)
model.fit(X, y_target)

# Predict
predictions = model.predict(X_test)
```

## Troubleshooting

**Issue**: Molecule parsing fails
- **Solution**: Retain the failed source record and diagnose syntax/valence first. Standardization is not guaranteed to repair invalid chemistry; inspect any `fix_mol()` result and record the transformation before treating it as the original compound.

**Issue**: Memory errors with clustering
- **Solution**: Use `dm.pick_diverse()` instead of full clustering for large sets

**Issue**: Slow conformer generation
- **Solution**: Reduce `n_confs` to lower embedding work. RMS pruning happens after embedding/minimization, so a larger `rms_cutoff` reduces retained conformers without avoiding the initial work

**Issue**: Remote file access fails
- **Solution**: Verify the selected fsspec protocol and provider credentials. S3/GCS dependencies are included in 0.13.0; other backends may need installation. Remote authorization and writes were not tested here

## Additional Resources

- **Datamol Documentation**: https://docs.datamol.io/
- **RDKit Documentation**: https://www.rdkit.org/docs/
- **GitHub Repository**: https://github.com/datamol-io/datamol


## Runtime notes

### Environment and dependencies

Requires Python 3.11+ and datamol 0.13.0 with RDKit 2024.09+. Installation needs network access; local molecular workflows need no credentials. Remote I/O needs the selected provider credentials.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "0.13.0"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/conformers_module.md`](#resource-17363ab5c1a2b8c4)
- [`references/core_api.md`](#resource-5a2e789c64e529c6)
- [`references/core_workflows.md`](#resource-688810600118df66)
- [`references/descriptors_viz.md`](#resource-5b68eae0c69c33de)
- [`references/fragments_scaffolds.md`](#resource-fcad0427889e2254)
- [`references/io_module.md`](#resource-6dec4552327149da)
- [`references/reactions_data.md`](#resource-d5ca72721a8c6d85)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/workflow_patterns.md`](#resource-8fc025580d83cc6c)

<a id="resource-17363ab5c1a2b8c4"></a>

### `references/conformers_module.md`

<!-- embedded-resource: {"path":"references/conformers_module.md","encoding":"utf-8","bytes":4568,"sha256":"9af2cc31acb77aa703ac4da839175da002043abd50a55cc7e3ccd83f24dfe3a5"} -->
````markdown
# Datamol conformers (0.13.0)

Checked against [the conformer API](https://docs.datamol.io/stable/api/datamol.conformers.html)
and released source. Coordinates are in angstrom; SASA is in square angstrom.

## Generate and validate

`dm.conformers.generate` defaults to `minimize_energy=False`, `forcefield="UFF"`,
`method=None` (selects ETKDGv3), `random_seed=19`, `num_threads=1`, and `add_hs=True`.
Hydrogens are added for embedding and removed from the returned molecule. Do not assume
explicit hydrogens survive. With `n_confs=None`, the requested count depends on rotatable
bonds. Requested counts are upper targets, not guaranteed surviving counts.

```python
import datamol as dm
import numpy as np
mol = dm.to_mol("CC(C)CCO")  # 3-methylbutan-1-ol
mol.SetProp("source_id", "compound-001")
mol_3d = dm.conformers.generate(
    mol, n_confs=10, rms_cutoff=0.5, minimize_energy=True,
    method="ETKDGv3", forcefield="UFF", random_seed=19, num_threads=1,
)
assert mol_3d is not None and mol_3d.GetNumConformers() > 0
coords = dm.conformers.get_coords(mol_3d)
assert coords.shape == (mol_3d.GetNumAtoms(), 3) and np.isfinite(coords).all()
energies = [c.GetDoubleProp("rdkit_UFF_energy") for c in mol_3d.GetConformers()]
assert np.isfinite(energies).all()
```

Other embedding methods are ETDG, ETKDG and ETKDGv2. Available forcefield choices are
UFF, MMFF94s and MMFF94s_noEstat. Check parameter coverage and convergence; finite energies
are not proof of converged minima, equilibrium populations, or bioactive conformations.
Set `verbose=True, warning_not_converged=1` when minimization diagnostics matter.
Embedding failure raises unless `ignore_failure=True`, which can return `None`.

0.13 uses optimal symmetry-aware alignment for RMS pruning. `rms_cutoff` is applied after
minimization when enabled; larger thresholds generally keep fewer representatives. A seed
supports reproducibility within a pinned environment, not identical output across RDKit releases.

## Cluster output is molecular

```python
for conformer in mol_3d.GetConformers():
    conformer.SetIntProp("source_conformer_id", conformer.GetId())
cluster_molecules = dm.conformers.cluster(mol_3d, rms_cutoff=1.0, centroids=False)
centroid_molecule = dm.conformers.cluster(mol_3d, rms_cutoff=1.0, centroids=True)
assert sum(m.GetNumConformers() for m in cluster_molecules) == mol_3d.GetNumConformers()
assert centroid_molecule.GetNumConformers() == len(cluster_molecules)
assert centroid_molecule.GetProp("source_id") == "compound-001"
selected_source_ids = [c.GetIntProp("source_conformer_id") for c in centroid_molecule.GetConformers()]
```

Clustering assigns new conformer IDs. Keep a per-conformer source-ID property as above
when linking selected conformers to energies or upstream metadata.

`centroids=True` is the default: one Mol containing representative conformers. False
returns a list of Mol, one per cluster, containing every cluster member. It does **not**
return index tuples. `dm.conformers.return_centroids(mol, conf_clusters)` is a lower-level
helper for precomputed integer index groups, not the output of `cluster`; its default path
mutates the supplied molecule. Prefer `cluster`, which copies the input.
`already_aligned=True` uses distances in the existing common frame instead of optimal
pairwise alignment. `dm.conformers.rmsd(mol, num_threads=1)` returns a square RMSD array.

## SASA and coordinates

```python
# Serial execution also stores properties on the original conformers.
sasa_values = dm.conformers.sasa(mol_3d, n_jobs=1)
assert len(sasa_values) == mol_3d.GetNumConformers()
assert np.isfinite(sasa_values).all()
assert mol_3d.GetConformer(0).HasProp("rdkit_free_sasa")
center = dm.conformers.center_of_mass(mol_3d, use_atoms=True, digits=4)
moved = dm.copy_mol(mol_3d)
dm.conformers.translate(moved, new_centroid=np.zeros(3), conf_id=0)
```

SASA uses RDKit FreeSASA with van der Waals radii. Datamol disables it on Windows.
Supply existing conformer IDs when using `conf_id`; generated conformers have contiguous
IDs, but arbitrary imported IDs need explicit handling. Parallel workers can return values
without propagating per-conformer property mutation back to the parent; use returned values.
`get_coords(mol, conf_id=-1)` returns an atom-by-3 array; `-1` selects the default conformer.
`center_of_mass(..., use_atoms=False)` computes the geometric center of represented atoms;
`digits` controls rounding. `translate(mol, new_centroid, conf_id=-1)` moves the conformer
in place to the new RDKit centroid; it does not accept a transformation matrix.

````

<a id="resource-5a2e789c64e529c6"></a>

### `references/core_api.md`

<!-- embedded-resource: {"path":"references/core_api.md","encoding":"utf-8","bytes":4843,"sha256":"b79d8668c7baacc11c83b4cfb4dd46d4ffcbebfd8d2a7773b20549d0c4113772"} -->
````markdown
# Datamol core API (0.13.0)

The [current API](https://docs.datamol.io/stable/api/datamol.mol.html) and installed
0.13.0 source were checked. These are call patterns, not exhaustive signatures.

## Conversion and identity

- `dm.to_mol(smiles)` accepts SMILES/CXSMILES, an existing Mol, or RDKit binary bytes.
  It does not auto-detect InChI or arbitrary formats. Parsing failures can return `None`;
  unsupported argument types can raise. Check the result before every downstream step.
- `dm.from_inchi(inchi)` and `dm.from_smarts(smarts)` return Mol or `None`.
- `dm.from_selfies(text)` returns a SMILES string by default; use `as_mol=True` for Mol.
- `dm.copy_mol(mol)` creates a copy. `dm.to_binary(mol)` handles one molecule; `dm.to_dict([mol])` and
  `dm.from_dict(payload)` serialize/restore a sequence of molecules through RDKit JSON. They support interchange; record RDKit version with persisted data.
- `dm.to_smiles(mol, canonical=True, isomeric=True)` retains specified stereochemistry.
  `dm.to_inchi`, `dm.to_inchikey`, `dm.to_smarts`, and `dm.to_selfies` are separate exports.
- `dm.hash_mol(mol, hash_scheme="all")` supports `all`, `no_stereo`, and `no_tautomers`.
  Choose the identity policy deliberately; collapsing stereoisomers or tautomers can
  merge biologically distinct records.
- `dm.reorder_atoms(mol)` changes atom indices. Store mappings before combining reordered
  structures with atom-indexed labels. `dm.add_hs`/`dm.remove_hs` also change atom topology.

## Sanitization and standardization

`dm.sanitize_mol(mol, charge_neutral=False)` attempts a sanitization round trip and can
return `None`. `dm.fix_mol`, `dm.fix_valence`, and `dm.fix_valence_charge` change structures
heuristically; a successful return does not establish that the original chemistry was recovered.

`dm.standardize_mol(mol, disconnect_metals=False, normalize=True, reionize=True,
uncharge=False, stereo=True)` returns a standardized molecule. It does not select the
largest fragment. Preserve source SMILES and identifiers; explicitly decide salt, charge,
metal, isotope and stereochemistry policy. `dm.standardize_smiles(smiles)` accepts no
policy keyword arguments in 0.13.0; use the molecule API for explicit choices.

## Fingerprints and distances

```python
import datamol as dm
import numpy as np
mols = [dm.to_mol(s) for s in ["CCO", "CCCO", "c1ccccc1"]]
fp = dm.to_fp(mols[0], fp_type="ecfp", radius=2, fpSize=2048)
assert fp.shape == (2048,)
distances = dm.pdist(mols, radius=2, fpSize=2048)  # square N x N by default
condensed = dm.pdist(mols, squareform=False, radius=2, fpSize=2048)
cross = dm.cdist(mols[:1], mols, radius=2, fpSize=2048)  # 1 x N
assert distances.shape == (3, 3) and condensed.shape == (3,)
assert np.allclose(np.diag(distances), 0)
```

ECFP defaults to radius 3 (ECFP6); FCFP defaults to radius 2. Generator fingerprints
use `fpSize`, not `n_bits`. Use `includeChirality=True` if stereochemistry should affect
similarity, and use identical options for every query/library operation. `as_array=False`
returns the RDKit fingerprint. `topological` means topological torsions; `rdkit` is the
RDKit path fingerprint. MACCS has its own fixed size (167); it does not accept `fpSize`.
Count variants include `ecfp-count`, `fcfp-count`, `atompair-count`, `topological-count`,
and `rdkit-count`. The similarity helpers compute binary Jaccard/Tanimoto distances;
do not use them to imply a count-vector Tanimoto metric. Lower distance means higher
similarity, with similarity = 1 - distance for the binary fingerprints used here.

## Clusters and selections

```python
cluster_indices, cluster_molecules = dm.cluster_mols(mols, cutoff=0.2)
picked_indices, picked_molecules = dm.pick_diverse(mols, npick=min(2, len(mols)), seed=42)
centroid_indices, centroid_molecules = dm.pick_centroids(mols, npick=2, method="sphere")
assert len(picked_indices) == len(picked_molecules) == 2
```

All three return two components. Cluster indices are groups of source positions; selection
indices address the original list. Retain these indices to preserve labels/IDs. `pick_centroids`
is a distance-based representative selector; the default sphere method may return fewer
than `npick` due to its threshold. It is not a geometric mean. Butina stores a quadratic
pairwise-distance list; no universal safe molecule count applies. Bound resources before
clustering. `pick_diverse` avoids storing the full pairwise matrix but is still work-dependent.

## Graphs and tables

`dm.to_graph(mol)` creates a NetworkX graph; `dm.get_all_path_between(mol, atom1, atom2)`
can grow combinatorially on ring-rich graphs. `dm.to_df(mols, mol_column="mol")` includes
molecules explicitly (the default is `None`). `dm.from_df(df, mol_column="mol")` returns
one molecule per row, attaching other columns as molecule properties; handle invalid rows.

````

<a id="resource-688810600118df66"></a>

### `references/core_workflows.md`

<!-- embedded-resource: {"path":"references/core_workflows.md","encoding":"utf-8","bytes":8996,"sha256":"f322bf91b377620db2ff8842eb66bb25fc0bfd8627fd7fe6b196e048f62a061c"} -->
````markdown
# Datamol core workflows (0.13.0)

These local snippets were executed with Python 3.13 / RDKit 2026.03.6. Run the setup
first. Each step preserves the relationship between input structures and outputs.
Use [the pipeline patterns](workflow_patterns.md) for rejected-row and selection provenance.

## 1. Molecules and explicit structure policy

```python
import datamol as dm
import numpy as np
import pandas as pd
from pathlib import Path
from tempfile import TemporaryDirectory

smiles_list = ["CCO", "CCCO", "c1ccccc1O", "c1ccccc1CCN", "c1ccncc1", "CC(=O)O"]
mols = [dm.to_mol(s) for s in smiles_list]
assert all(m is not None for m in mols)
with dm.without_rdkit_log():
    invalid = dm.to_mol("invalid_smiles")
assert invalid is None
mol = mols[0]  # keep a valid molecule for subsequent examples
smiles = dm.to_smiles(mol, canonical=True, isomeric=True)
inchi, inchikey, selfies = dm.to_inchi(mol), dm.to_inchikey(mol), dm.to_selfies(mol)
assert dm.from_selfies(selfies, as_mol=True) is not None
# Illustrative, deliberately specified policy for these ordinary organic molecules.
standardized = dm.standardize_mol(mol, disconnect_metals=False, normalize=True,
                                  reionize=True, uncharge=False, stereo=True)
assert standardized is not None
```

Choose the policy from the assayed entity before standardizing. Preserve source structures;
metal disconnection, salt/fragment selection and neutralization are not universally appropriate.
Sanitization/fixing is not evidence that an invalid source structure has been recovered.

## 2. Local I/O and portable tables

```python
with TemporaryDirectory() as directory:
    base = Path(directory)
    dm.to_sdf(mols, base / "compounds.sdf")
    df = dm.read_sdf(base / "compounds.sdf", as_df=True, mol_column="mol",
                     discard_invalid=False)
    assert len(df) == len(mols)
    dm.to_smi(mols, base / "molecules.smi", error_if_empty=True)
    assert len(dm.read_smi(base / "molecules.smi")) == len(mols)
    dm.to_xlsx(df, base / "compounds.xlsx", mol_column="mol")
    portable = df.drop(columns="mol")
    dm.save_df(portable, str(base / "compounds.parquet"))
    assert len(dm.open_df(str(base / "compounds.parquet"))) == len(mols)
```

`read_sdf` returns a list unless `as_df=True`; `open_df` selects DataFrame mode for SDF.
Do not serialize Python Mol objects into Parquet/CSV. Use SMILES plus scalar properties
and reconstruct on read. See [I/O contracts](io_module.md) for rejection handling,
file-format parameters, and illustrative cloud paths. Remote credentials/writes were not tested.

## 3. Descriptors with an explicit feature schema

```python
properties = {"mw": "MolWt", "logp": "MolLogP", "hbd": "NumHDonors",
              "hba": "NumHAcceptors", "tpsa": "TPSA"}
desc_df = dm.descriptors.batch_compute_many_descriptors(
    mols, properties_fn=properties, add_properties=False, n_jobs=1,
)
passes_screen = ((desc_df["mw"] <= 500) & (desc_df["logp"] <= 5)
                 & (desc_df["hbd"] <= 5) & (desc_df["hba"] <= 10))
selected = [m for m, keep in zip(mols, passes_screen) if keep]
assert len(desc_df) == len(mols)
n_aromatic = dm.descriptors.n_aromatic_atoms(mol)
n_stereo = dm.descriptors.n_stereo_centers(mol)
n_unspecified = dm.descriptors.n_stereo_centers_unspecified(mol)
n_rigid = dm.descriptors.n_rigid_bonds(mol)
```

This defines average MolWt and RDKit donor/acceptor counts. Datamol defaults instead use
exact mass (`mw`), `clogp`, `n_lipinski_hbd`, and `n_lipinski_hba`. See
[descriptor semantics](descriptors_viz.md). Screen passage is not validated drug-likeness.

## 4. Fingerprints and similarities

```python
fp_options = dict(fp_type="ecfp", radius=2, fpSize=2048, includeChirality=True)
fps = np.stack([dm.to_fp(m, **fp_options) for m in mols])
distance_matrix = dm.pdist(mols, n_jobs=1, **fp_options)  # square by default
query_distances = dm.cdist(mols[:1], mols, n_jobs=1, **fp_options)
nearest = np.argsort(query_distances[0])
assert nearest[0] == 0 and np.isclose(query_distances[0, 0], 0)
for fp_type in ["maccs", "topological", "atompair", "rdkit"]:
    assert dm.to_fp(mol, fp_type=fp_type).ndim == 1
```

ECFP radius 2 is ECFP4; Datamol defaults to radius 3. Use `fpSize`, not `n_bits`.
`pdist(..., squareform=False)` returns condensed distances; calling SciPy `squareform`
on the default square output would convert it into a vector. Binary Tanimoto similarity
is 1 - distance. Compare libraries only with the same fingerprint configuration.

## 5. Clustering and diversity

```python
from functools import partial
feature_fn = partial(dm.to_fp, as_array=False, **fp_options)
cluster_indices, cluster_molecules = dm.cluster_mols(mols, cutoff=0.2, feature_fn=feature_fn)
for indices, molecules in zip(cluster_indices, cluster_molecules):
    assert len(indices) == len(molecules)
picked_indices, diverse_mols = dm.pick_diverse(mols, npick=min(3, len(mols)),
                                              feature_fn=feature_fn, seed=42)
centroid_indices, centroid_mols = dm.pick_centroids(mols, npick=3, feature_fn=feature_fn)
```

Both selectors return `(indices, molecules)`; preserve indices for labels/IDs. Butina needs
quadratic distance storage. Select a resource budget, not a universal molecule-count cutoff.
The sphere centroid selector may return fewer than requested due to its distance threshold.

## 6. Scaffolds and a toy scaffold-disjoint split

```python
from collections import defaultdict
import random
scaffold_groups = defaultdict(list)
for index, molecule in enumerate(mols):
    key = dm.to_smiles(dm.to_scaffold_murcko(molecule))
    scaffold_groups[key].append(index)
keys = sorted(scaffold_groups)
random.Random(42).shuffle(keys)
split_index = int(0.8 * len(keys))
train_keys, test_keys = keys[:split_index], keys[split_index:]
train_indices = [i for key in train_keys for i in scaffold_groups[key]]
test_indices = [i for key in test_keys for i in scaffold_groups[key]]
assert set(train_keys).isdisjoint(test_keys)
assert set(train_indices).isdisjoint(test_indices)
```

This divides scaffold groups, not exactly 80% of molecules. All acyclic molecules share an
empty Murcko scaffold here; report that policy and inspect resulting class/size balance.
Validate chemical duplicate/analog and task-specific leakage separately.

## 7. Fragmentation

```python
from collections import Counter
fragment_counts = Counter()
for molecule in mols:
    fragments = dm.fragment.brics(molecule, remove_parent=True, fix=False)
    fragment_counts.update({dm.to_smiles(f) for f in fragments})
recap_fragments = dm.fragment.recap(mol, remove_parent=True, fix=False)
```

These functions return lists of Mol. Canonicalize to strings before set overlap/counting;
otherwise Python object identity can silently corrupt counts. This counts compound prevalence,
not repeated fragment sites. See [fragment contracts](fragments_scaffolds.md).

## 8. Conformers

```python
mol_3d = dm.conformers.generate(dm.to_mol("CC(C)CCO"), n_confs=10, rms_cutoff=0.5,
                                minimize_energy=True, forcefield="UFF", random_seed=19)
assert mol_3d.GetNumConformers() > 0
coords = dm.conformers.get_coords(mol_3d)
cluster_molecules_3d = dm.conformers.cluster(mol_3d, rms_cutoff=1.0, centroids=False)
centroid_molecule_3d = dm.conformers.cluster(mol_3d, rms_cutoff=1.0, centroids=True)
# SASA is supported on this tested macOS stack; Datamol disables it on Windows.
sasa_values = dm.conformers.sasa(mol_3d, n_jobs=1)
```

Generation defaults to no minimization; this example enables it explicitly. Conformer
clustering returns Mol objects, not index tuples. See [conformer contracts](conformers_module.md)
for symmetry-aware RMS, finite-energy versus convergence checks, units and property storage.

## 9. Visualize

```python
with TemporaryDirectory() as directory:
    dm.viz.to_image(diverse_mols, legends=[str(i) for i in picked_indices],
                     n_cols=3, use_svg=False, outfile=str(Path(directory) / "diverse.png"))
    dm.viz.to_image(mols, use_svg=True, outfile=str(Path(directory) / "molecules.svg"))
    dm.viz.to_image(mols[0], highlight_atom=[0, 1, 2], highlight_bond=[0, 1])
```

The default is SVG, so set `use_svg=False` for PNG. Use `align=True` for related series
or an explicit common template. Interactive `dm.viz.conformers(mol_3d, n_confs=None)`
needs a notebook frontend; only widget construction was checked locally.

## 10. Reaction enumeration

```python
from rdkit.Chem import rdChemReactions
rxn = rdChemReactions.ReactionFromSmarts("[C:1](=[O:2])[OH:3]>>[C:1](=[O:2])[Cl:3]")
groups = dm.reactions.apply_reaction(rxn, (dm.to_mol("CC(=O)O"),))
products = [p for group in groups for p in group if p is not None]
assert {dm.to_smiles(p) for p in products} == {"CC(=O)Cl"}
```

Default output is nested product groups. Empty matches and invalid products are separate
outcomes. SMARTS application/sanitization does not demonstrate a feasible synthesis;
see [reaction and dataset patterns](reactions_data.md).

````

<a id="resource-5b68eae0c69c33de"></a>

### `references/descriptors_viz.md`

<!-- embedded-resource: {"path":"references/descriptors_viz.md","encoding":"utf-8","bytes":4845,"sha256":"b728295888f173f19bc1155ca3d8595358e333b6cf8230437879cb4d070ef558"} -->
````markdown
# Datamol descriptors and visualization (0.13.0)

Sources: [descriptors API](https://docs.datamol.io/stable/api/datamol.descriptors.html),
[visualization API](https://docs.datamol.io/stable/api/datamol.viz.html), and released source.

## Default descriptors versus explicit screening properties

`compute_many_descriptors(mol)` returns a dict; the batch variant returns a fresh
RangeIndex DataFrame with one row per molecule. Preserve the input row mapping before
joining. Defaults include `mw` (exact molecular mass), `clogp`, `n_lipinski_hbd`,
`n_lipinski_hba`, `tpsa`, `qed`, `sas`, and ring/count descriptors. They do not include
`logp`, `hbd`, or `hba`. The 0.13 keys use `heterocycles`, fixing the old `heterocyles`
spelling. Do not silently change feature columns for an already trained model.

For explicit average molecular weight and H-bond descriptor definitions:

```python
import datamol as dm
import pandas as pd
mols = [dm.to_mol(s) for s in ["CCO", "c1ccccc1", "CC(=O)O"]]
properties = {"mw": "MolWt", "logp": "MolLogP", "hbd": "NumHDonors",
              "hba": "NumHAcceptors", "tpsa": "TPSA"}
descriptors = dm.descriptors.compute_many_descriptors(
    mols[0], properties_fn=properties, add_properties=False,
)
desc_df = dm.descriptors.batch_compute_many_descriptors(
    mols, properties_fn=properties, add_properties=False, n_jobs=1,
)
passes_screen = ((desc_df["mw"] <= 500) & (desc_df["logp"] <= 5)
                 & (desc_df["hbd"] <= 5) & (desc_df["hba"] <= 10))
assert len(passes_screen) == len(mols)
```

`properties_fn` is a mapping from output names to callables or RDKit descriptor names,
not a list. `add_properties=True` supplements that mapping with defaults (and mutates
the mapping); use False for a fixed feature schema. `any_rdkit_descriptor("TPSA")`
returns a callable found in RDKit Descriptors/rdMolDescriptors. Batch options include
`n_jobs`, `batch_size`, `progress`, and `progress_leave`. In the tested 0.13.0 stack,
parallel descriptor calls (`n_jobs=2` or `-1`) require an explicit positive `batch_size`,
for example `batch_size=128`: the default None is rejected by joblib. Serial examples
here use `n_jobs=1`; a two-worker call with `batch_size=2` was also executed.

These physicochemical cutoffs are screening heuristics, not evidence of activity,
safety, oral bioavailability or brain penetration. A TPSA cutoff alone cannot establish
blood-brain barrier permeability. H-bond-count definitions and molecular mass conventions
must accompany reported thresholds.

## Specialized properties

- `n_aromatic_atoms`: aromatic atom count.
- `n_aromatic_atoms_proportion`: aromatic atoms / heavy atoms; require at least one
  heavy atom to avoid a zero denominator.
- `n_charged_atoms`: atoms with nonzero formal charge.
- `n_rigid_bonds`: all bonds except acyclic single bonds, so ring bonds are included.
  This graph heuristic is not a forcefield flexibility calculation.
- `n_stereo_centers` / `n_stereo_centers_unspecified`: potential atom stereo centers /
  unspecified atom stereo centers, respectively.

## 2D grids

```python
# to_image defaults to SVG; request raster explicitly for a .png output.
image = dm.viz.to_image(mols, legends=[dm.to_smiles(m) for m in mols],
                        n_cols=3, use_svg=False, outfile="molecules.png")
svg = dm.viz.to_image(mols, use_svg=True, outfile="molecules.svg")
highlight = dm.viz.to_image(mols[0], highlight_atom=[0, 1, 2], highlight_bond=[0, 1])
```

Defaults are `use_svg=True`, `mol_size=(300, 300)`, `n_cols=4`, `max_mols=32`
(`max_mols_ipython=50` inside IPython), and `copy=True`. Grid truncation matters: set
`max_mols` explicitly for larger exports and verify visible molecule count. `indices=True`
and `bond_indices=True` display the respective indices. Highlights for a collection are
one list of indices per molecule; a flat index list is accepted for one molecule.
`align=True` uses a common substructure; supply an explicit template when needed.
The returned object depends on format and notebook context (PIL image, SVG text/widget).

## Conformers and circle grids

```python
# These require the mols/3D molecule from the core and conformer examples.
ring_svg = dm.viz.circle_grid(center_mol=mols[0], ring_mols=[mols[1:]],
                              margin=50, use_svg=True)
```

`circle_grid` takes `ring_mols`, not `circle_mols`, and `margin`, not `circle_margin`.
It supports `act_mapper`, `align`, `outfile`, and `layout_random_seed=19`.
`dm.viz.conformers(mol_3d, n_confs=None, align_conf=True, n_cols=3,
sync_views=True, remove_hs=True)` creates an NGLView widget; None uses all conformers,
a list selects IDs and an integer selects a bounded prefix. It needs a working notebook
widget frontend for interactive display. Widget construction was checked locally; browser
rendering and synchronization were not exercised.

````

<a id="resource-fcad0427889e2254"></a>

### `references/fragments_scaffolds.md`

<!-- embedded-resource: {"path":"references/fragments_scaffolds.md","encoding":"utf-8","bytes":4272,"sha256":"b00ed48bb38ebf0a6135cfaa5aa6355c41184552ce8ee9e4426e440aed583bf4"} -->
````markdown
# Datamol fragments and scaffolds (0.13.0)

Sources: [fragment API](https://docs.datamol.io/stable/api/datamol.fragment.html),
[scaffold API](https://docs.datamol.io/stable/api/datamol.scaffold.html), and released source.

## Murcko frameworks and split boundaries

```python
import datamol as dm
from collections import Counter
mol = dm.to_mol("c1ccc(cc1)CCN")  # phenethylamine
scaffold = dm.to_scaffold_murcko(mol)
assert dm.to_smiles(scaffold) == "c1ccccc1"  # terminal side chain is removed
mols = [dm.to_mol(s) for s in ["c1ccccc1CCN", "c1ccccc1O", "c1ccncc1"]]
scaffold_smiles = [dm.to_smiles(dm.to_scaffold_murcko(m)) for m in mols]
scaffold_counts = Counter(scaffold_smiles)
```

Murcko frameworks retain rings and linkers between rings. A chain attached to one ring
is a side chain, not a retained linker. Acyclic molecules have an empty scaffold; choose
and report their grouping policy explicitly. `make_generic=True` additionally abstracts
atom/bond chemistry. Standardize consistently before grouping and keep full molecule IDs.
Scaffold-disjoint splits do not by themselves prevent duplicates, analog leakage, target
leakage, or temporal leakage; check overlap and group sizes.

`dm.scaffold.fuzzy_scaffolding(mols, enforce_subs=None, n_atom_cuttoff=8, ...)`
accepts a **list** of molecules. It returns `(scaffold_smiles_set, scaffold_infos,
scaffold_to_group)`: the last two are pandas DataFrames in 0.13.0. `enforce_subs` contains substructure patterns;
`additional_templates` supplies Mol templates. MCS and R-group decomposition settings
matter; this is a template-generation tool, not a unique scaffold ontology. It removes
conformers from molecules during decomposition; pass `[dm.copy_mol(m) for m in mols]`
when the source coordinates must survive.

## BRICS, RECAP and MMPA contracts

`dm.fragment.brics(mol, singlepass=True, remove_parent=False, sanitize=True, fix=True)`
and `dm.fragment.recap(mol, remove_parent=False, sanitize=True, fix=True)` return
**lists of Mol**, not sets of SMILES. Parent inclusion and dummy-atom fixing change the
meaning of fragment counts. Request `remove_parent=True` to exclude the original molecule;
use `fix=False` when attachment labels must survive. Do not strip attachment points by
string replacement: that loses environment labels and can produce wrong chemistry.

```python
mol = dm.to_mol("CC(=O)Oc1ccccc1C(=O)O")
brics_molecules = dm.fragment.brics(mol, remove_parent=True, fix=False)
recap_molecules = dm.fragment.recap(mol, remove_parent=True, fix=False)
brics_smiles = {dm.to_smiles(fragment) for fragment in brics_molecules}
assert all(isinstance(fragment, dm.Mol) for fragment in brics_molecules)
```

BRICS uses compatibility rules between labelled environments; labels such as `[3*]` and
`[16*]` are not interchangeable generic atoms. RECAP follows its own retrosynthetic bond
rules. Neither is proof of a feasible synthesis or a reaction yield. Avoid claiming a fixed
universal count of bond types: RDKit implementations encode environment/rule combinations.
`dm.fragment.mmpa_frag(mol, max_cut=1, max_bond_cut=20)` returns a set of
`(core_smiles, sidechain_smiles)` pairs in the release, despite its Mol type annotation.
Its output alone is not a matched-pair dataset; matching requires comparing appropriate
common cores across molecules and validating attachment correspondence.

## Reproducible fragment counting and heuristic overlap

```python
def fragment_keys(molecule):
    return {dm.to_smiles(f) for f in dm.fragment.brics(
        molecule, remove_parent=True, fix=False,
    )}

# Each fragment contributes at most once per compound (prevalence, not site count).
fragment_counts = Counter()
for molecule in mols:
    fragment_counts.update(fragment_keys(molecule))
reference_fragments = fragment_keys(mol)

def fragment_score(molecule, reference):
    keys = fragment_keys(molecule)
    return len(keys & reference) / len(keys) if keys else 0.0

scores = [fragment_score(molecule, reference_fragments) for molecule in mols]
```

This overlap score measures the chosen fragmentation representation. It is not a validated
activity prediction. Specify fragmentation options, duplicate policy, attachment treatment,
and whether a parent molecule is included whenever comparing libraries.

````

<a id="resource-6dec4552327149da"></a>

### `references/io_module.md`

<!-- embedded-resource: {"path":"references/io_module.md","encoding":"utf-8","bytes":4559,"sha256":"9351e472a952e6d8e372a5892f513c84e8c5097a53988c57326e0c80fa7ca317"} -->
````markdown
# Datamol I/O (0.13.0)

Verified against the [I/O API](https://docs.datamol.io/stable/api/datamol.io.html) and
released source. File examples below are templates: supply actual paths and schemas.

## Read contracts

| Function | Return/default and parameters |
|---|---|
| `dm.read_sdf(path)` | List of Mol by default (`as_df=False`); invalid records discarded by default. |
| `dm.read_sdf(path, as_df=True, mol_column="mol", discard_invalid=False)` | DataFrame including molecules; preserve invalid records for a rejection log. `smiles_column="smiles"`, `sanitize=True`, `remove_hs=True`, `strict_parsing=True`, `n_jobs=1`. |
| `dm.read_smi(path)` | List of valid molecules; no `as_df`, `smiles_column` or `mol_column` arguments. For a named/tabular SMILES file prefer explicit CSV parsing. |
| `dm.read_csv(path, smiles_column="SMILES", mol_column="mol")` | DataFrame with molecules; without `smiles_column` it does not create molecules. Other kwargs go to pandas. |
| `dm.read_excel(path, sheet_name=0, smiles_column="smiles", mol_column="mol")` | DataFrame for a single sheet; use one selected sheet when creating molecules. |
| `dm.read_molblock(text, sanitize=True, remove_hs=True, strict_parsing=True)` | Mol or `None`; `fail_if_invalid=True` raises for invalid molecules. |
| `dm.read_mol2file(path, cleanup_substructures=True, remove_hs=True)` | List of Mol, not one molecule; inspect each parsed record. |
| `dm.read_pdbfile(path, proximity_bonding=True)` / `dm.read_pdbblock(text, proximity_bonding=True)` | Mol; coordinate proximity can infer bonds and is not a validated chemical topology. |

For SMILES plus IDs, define the delimiter/header rather than silently dropping records:

```python
import datamol as dm
# Illustrative: two-column, headerless whitespace-delimited file.
df = dm.read_csv("molecules.smi", sep=r"\s+", header=None,
                 names=["smiles", "id"], smiles_column="smiles", mol_column="mol")
rejected = df.loc[df["mol"].isna()].copy()
accepted = df.loc[df["mol"].notna()].copy()
```

## Write contracts

- `dm.to_sdf(mols, path)` or `dm.to_sdf(df, path, mol_column="mol")` writes SDF.
  Invalid molecules are skipped: check counts before/after export. Retain original record IDs.
- `dm.to_smi(mols, path, error_if_empty=True)` writes a molecule sequence; no `mol_column`
  parameter. Use a tabular file when IDs and rejection provenance must survive.
- `dm.to_xlsx(df, path, mol_column="mol")` renders one molecule column (singular), with
  `mol_size=(300, 300)` by default.
- `dm.to_molblock(mol, conf_id=-1)` and `dm.to_pdbblock(mol, conf_id=-1)` return strings.
  An SDF write exports one conformer per molecule; explicitly enumerate conformers if all are needed.

## Universal tables and serialization

`dm.open_df(path, **kwargs)` dispatches by extension among CSV, Excel, Parquet, JSON and
SDF; SDF defaults to a DataFrame here, but include `mol_column="mol"` to retain molecules.
`dm.save_df(df, path, **kwargs)` supports the same formats, including SDF. Compression
support depends on format/extension and the delegated reader, not every suffix combination.
CSV/Excel/JSON/Parquet are not portable storage for Python Mol objects: export canonical
SMILES and scalar columns, then reconstruct molecules when reading.

```python
# Continue with accepted rows from the parsing example, retaining source IDs.
portable = accepted.drop(columns=["mol"]).copy()
portable["smiles"] = [dm.to_smiles(m) for m in accepted["mol"]]
dm.save_df(portable, "compounds.parquet")
restored = dm.open_df("compounds.parquet")
restored["mol"] = [dm.to_mol(s) for s in restored["smiles"]]
```

## Remote I/O

Path-based readers/writers commonly delegate to fsspec or pandas. Mol/PDB block functions
consume/return text, not remote URLs. Current Datamol bundles S3/GCS backends; additional
protocols such as Azure require their own compatible backend. Authentication follows the
chosen provider/backend (environment, config, or workload identity); it is not restricted
to environment variables. Use only the requested destinations and avoid logging credentials.
HTTPS is a useful read source, not a promise of writable HTTP storage.

```python
# Illustrative provider-dependent paths; not exercised in this review.
df = dm.read_sdf("s3://bucket/compounds.sdf", as_df=True, mol_column="mol")
dm.to_sdf(df, "gs://bucket/results.sdf", mol_column="mol")
```

For `n_jobs`, use `1` for serial and `-1` for all available cores; do not assume `None`
means all cores. Review remote access, sizes and output counts independently of local tests.

````

<a id="resource-d5ca72721a8c6d85"></a>

### `references/reactions_data.md`

<!-- embedded-resource: {"path":"references/reactions_data.md","encoding":"utf-8","bytes":4423,"sha256":"d17db50dee1225c4ad060a4f5274899c42a4e1adb47395fce20dd388e289e208"} -->
````markdown
# Datamol reactions and bundled data (0.13.0)

Sources: [reaction API](https://docs.datamol.io/stable/api/datamol.reactions.html),
[data API](https://docs.datamol.io/stable/api/datamol.data.html), and released source.

## Reaction outputs and validation

`dm.reactions.apply_reaction(rxn, reactants, product_index=None,
single_product_group=False, as_smiles=False, rm_attach=False, sanitize=True)`
returns all product groups by default. With `product_index=None`, each group is a list
of product molecules. `product_index=0` instead selects the first product slot from
each group, producing a flat list. No matches return `[]`; failed sanitization can leave
`None` entries. `single_product_group=True` randomly chooses a group; it is not a
chemically ranked or deterministically first product. Retain all groups for enumeration.

```python
import datamol as dm
from rdkit.Chem import rdChemReactions
# Computational substitution pattern; no reaction conditions or yield are implied.
rxn = rdChemReactions.ReactionFromSmarts("[C:1](=[O:2])[OH:3]>>[C:1](=[O:2])[Cl:3]")
reactant = dm.to_mol("CC(=O)O")
groups = dm.reactions.apply_reaction(rxn, (reactant,), single_product_group=False)
products = [p for group in groups for p in group if p is not None]
product_smiles = sorted({dm.to_smiles(p) for p in products})
assert product_smiles == ["CC(=O)Cl"]
assert dm.reactions.apply_reaction(rxn, (dm.to_mol("CC"),)) == []
```

`rxn_from_smarts`, `rxn_from_block`, and `rxn_from_block_file` initialize reaction
objects; `rxn_to_smarts`, `rxn_to_block`, and `rxn_to_block_file` export them.
`can_react(rxn, mol)` checks reactant-pattern matching. `is_reaction_ok(rxn)` invokes
RDKit preprocessing/sanitization; it does not validate synthetic feasibility, conditions,
selectivity, safety or yield. Atom mapping tracks atoms in a computational template;
it does not imply atom-balanced laboratory chemistry. Deduplicate products by an explicit
stereochemistry/tautomer policy and keep input/product-group provenance.

These simple templates were executed on matching toy reactants; they are illustrative
chemical transformations, not validated synthesis instructions:

```python
amide_rxn = rdChemReactions.ReactionFromSmarts(
    "[N;H1,H2:1].[C:2](=[O:3])[OH]>>[N:1][C:2](=[O:3])"
)
suzuki_rxn = rdChemReactions.ReactionFromSmarts(
    "[c:1][Br].[c:2][B]([OH])[OH]>>[c:1][c:2]"
)
esterification = rdChemReactions.ReactionFromSmarts(
    "[C:1][OH:2].[C:3](=[O:4])[Cl]>>[C:1][O:2][C:3](=[O:4])"
)
```

For a library, preserve `(source_id, product_group, product_slot)` and log both empty
matches and invalid products; do not silently append nested groups as though they were Mol.

## Bundled datasets

| Call | Verified 0.13.0 snapshot |
|---|---|
| `dm.data.cdk2(as_df=True, mol_column="mol")` | 47 rows, including structures, ID, Cluster and modelling metadata. No measured activity column is supplied. |
| `dm.data.freesolv(as_df=True)` | 642 rows: `iupac`, `smiles`, `expt`, `calc`; hydration free energies in kcal/mol. No Mol column by default. |
| `dm.data.solubility(as_df=True, mol_column="mol")` | 1,282 rows: `mol`, `ID`, `NAME`, `SOL`, `SOL_classification`, `smiles`, `split`. Target is `SOL`, not `solubility`. |

All three accept `as_df=False` for molecules. These are bundled toy snapshots, not a
fresh download of the originating datasets. Inspect target definitions, units, duplicates,
license and source provenance before drawing research conclusions. A bundled split is
an example boundary, not evidence that it is scaffold-disjoint or suitable for your task.

```python
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
sol = dm.data.solubility()
train = sol.loc[sol["split"] == "train"]
test = sol.loc[sol["split"] == "test"]
# One molecule per call: dm.to_fp does not featurize a pandas Series.
X_train = np.stack([dm.to_fp(m, radius=2) for m in train["mol"]])
X_test = np.stack([dm.to_fp(m, radius=2) for m in test["mol"]])
model = RandomForestRegressor(n_estimators=20, random_state=42, n_jobs=1)
model.fit(X_train, train["SOL"].astype(float))
predictions = model.predict(X_test)
mae = mean_absolute_error(test["SOL"].astype(float), predictions)
print(f"Toy held-out MAE: {mae:.3f}")
```

This small executed baseline checks the API and feature/label alignment. It is not a
benchmark claim or evidence of prospective predictive performance.

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":3331,"sha256":"bc066f602ea4d0bda473ddf715e9a51f7a8cb4240cb69c99ba31e9b32ce0082c"} -->
````markdown
# Review provenance — September 30, 2026

Target: Datamol 0.13.0 / RDKit 2026.03.6, Python 3.13 on macOS. This skill uses a
local Python API; it specifies no hosted molecular-service REST endpoints. S3/GCS/HTTPS
examples are provider-dependent paths, not verified live access or write operations.

## Primary sources checked

- [PyPI release metadata and artifacts](https://pypi.org/project/datamol/0.13.0/):
  release September 9, 2026, Python >=3.11. Runtime includes cloud/viz/Excel/SELFIES dependencies.
- [Official release](https://github.com/datamol-io/datamol/releases/tag/0.13.0) and
  [upgrade guide](https://docs.datamol.io/stable/migration.html): supported stack,
  heterocycles descriptor-key spelling, symmetry-aware RMS, binary/JSON interchange.
- [Release source tree](https://github.com/datamol-io/datamol/tree/0.13.0/datamol):
  checked installed wheel source against signatures/behavior rather than relying on stale
  prose/type hints (notably reaction return shapes and MMPA fragment strings).
- [Molecule API](https://docs.datamol.io/stable/api/datamol.mol.html),
  [conversions](https://docs.datamol.io/stable/api/datamol.convert.html),
  [fingerprints](https://docs.datamol.io/stable/api/datamol.fp.html),
  [similarity](https://docs.datamol.io/stable/api/datamol.similarity.html), and
  [clustering](https://docs.datamol.io/stable/api/datamol.cluster.html).
- [I/O](https://docs.datamol.io/stable/api/datamol.io.html),
  [descriptors](https://docs.datamol.io/stable/api/datamol.descriptors.html),
  [visualization](https://docs.datamol.io/stable/api/datamol.viz.html), and
  [conformers](https://docs.datamol.io/stable/api/datamol.conformers.html).
- [Scaffolds](https://docs.datamol.io/stable/api/datamol.scaffold.html),
  [fragments](https://docs.datamol.io/stable/api/datamol.fragment.html),
  [reactions](https://docs.datamol.io/stable/api/datamol.reactions.html), and
  [bundled data](https://docs.datamol.io/stable/api/datamol.data.html).

## Runtime scope

The repository's Datamol suite executes the local reference examples and checks parsed
failure retention, source-ID/selection correspondence, binary and JSON round trips,
descriptor definitions, fingerprint and distance shapes, selection/cluster return contracts,
Murcko frameworks, labelled BRICS fragments, MMPA pairs, fuzzy-scaffold DataFrames,
reaction product groups, and the full small bundled solubility example. It verifies
SDF/SMI/MOL/MOL2/PDB/CSV/Excel/Parquet/JSON paths, genuine PNG/SVG encodings, finite conformer
coordinates/energies, RMS cutoff, SASA, and conformer-ID/energy correspondence after selection.
Two-worker batches were also exercised. Parallel descriptor batching requires an explicit
positive `batch_size` on this stack; the default None raises in joblib.

The toy regression is an API check, not a validated benchmark. Finite conformer energy
is not proof of minimization convergence or population weighting. Notebook widget construction
was exercised; interactive browser rendering was not. Remote authentication, cloud writes,
Windows FreeSASA, other Python/RDKit combinations and large-library scaling were not tested.
Datamol explicitly disables its SASA wrapper on Windows. Source files and original molecular
records remain necessary because a parsed table cannot recover text from invalid source records.

````

<a id="resource-8fc025580d83cc6c"></a>

### `references/workflow_patterns.md`

<!-- embedded-resource: {"path":"references/workflow_patterns.md","encoding":"utf-8","bytes":5391,"sha256":"bd84b971b4d60472fb0d5905c5fa5b6e2f8c11c092be5ee06de861b5206cfc51"} -->
````markdown
# Datamol pipeline patterns (0.13.0)

These functions were tested on small synthetic inputs. Supply project inputs/paths when
applying them. Use explicit structure policies and preserve source-row provenance.

## Load, screen and select diverse compounds

```python
import datamol as dm
import numpy as np
import pandas as pd


def prepare_library(raw):
    """Illustrative policy for ordinary organic compounds; returns accepted and rejected rows."""
    if "mol" not in raw or "source_id" not in raw:
        raise ValueError("Expected mol and source_id columns")
    df = raw.copy()
    df["source_smiles"] = [dm.to_smiles(m) if m is not None else None for m in df["mol"]]
    transformed, reasons = [], []
    for molecule in df["mol"]:
        try:
            clean = None if molecule is None else dm.standardize_mol(
                molecule, disconnect_metals=False, normalize=True,
                reionize=True, uncharge=False, stereo=True,
            )
            transformed.append(clean)
            reasons.append(None if clean is not None else "invalid molecule")
        except Exception as error:
            transformed.append(None)
            reasons.append(type(error).__name__)
    df["mol"], df["rejection_reason"] = transformed, reasons
    rejected = df.loc[df["mol"].isna()].copy()
    accepted = df.loc[df["mol"].notna()].copy().reset_index(drop=True)
    if accepted.empty:
        return accepted, rejected
    properties = {"mw": "MolWt", "logp": "MolLogP", "hbd": "NumHDonors", "hba": "NumHAcceptors"}
    desc = dm.descriptors.batch_compute_many_descriptors(
        accepted["mol"].tolist(), properties_fn=properties, add_properties=False, n_jobs=1,
    )
    # Both frames now have the same RangeIndex; no accidental label re-alignment.
    accepted = pd.concat([accepted, desc.add_prefix("screen_")], axis=1)
    accepted["passes_screen"] = ((desc["mw"] <= 500) & (desc["logp"] <= 5)
                                 & (desc["hbd"] <= 5) & (desc["hba"] <= 10))
    return accepted, rejected


def select_diverse(accepted, limit=100):
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise ValueError("limit must be a positive integer")
    if accepted.empty:
        return accepted.copy()
    eligible = accepted.loc[accepted["passes_screen"]].copy().reset_index(drop=True)
    if eligible.empty:
        return eligible
    indices, _ = dm.pick_diverse(eligible["mol"].tolist(), npick=min(limit, len(eligible)), seed=42)
    return eligible.iloc[indices].copy()
```

Read SDF using `dm.read_sdf(path, as_df=True, mol_column="mol", discard_invalid=False)`;
assign or validate a durable `source_id` before passing it to `prepare_library`. Its
`source_smiles` is the parsed representation; archive raw files separately to retain records
that cannot be parsed. Report all parsed-invalid and screening-excluded rows. Do not treat
the screening criteria as validated activity, safety or bioavailability predictions.

```python
# Executed synthetic example with a failed record and non-contiguous row labels.
raw = pd.DataFrame({"source_id": ["a", "bad", "b"],
                    "mol": [dm.to_mol("CCO"), None, dm.to_mol("c1ccccc1")]}, index=[8, 2, 20])
accepted, rejected = prepare_library(raw)
selection = select_diverse(accepted, limit=100)
assert set(selection["source_id"]) == {"a", "b"}
assert rejected["source_id"].tolist() == ["bad"]
```

Export the selected table and an ID-labelled PNG grid explicitly with `use_svg=False`.
Keep rejected rows separately. Use a project-approved destination before writing artifacts.

## SAR by scaffold series

Illustrative template: `mols`, `activities` and activity units must come from the same rows.
Do not mix assays, censoring conventions or pActivity versus concentration scales.

```python
def sar_table(mols, activities):
    if len(mols) != len(activities):
        raise ValueError("Molecules and activities must be row-aligned")
    return pd.DataFrame({"mol": mols,
                         "scaffold": [dm.to_smiles(dm.to_scaffold_murcko(m)) for m in mols],
                         "activity": activities})
```

Group this table by scaffold to summarize measured values and visualize related compounds
with labelled units and `align=True`. An empty Murcko scaffold groups acyclic molecules
without asserting they form a meaningful SAR series.

## Similarity ranking

```python
def similarity_ranking(query_actives, library_mols, limit=100):
    if not query_actives or not library_mols:
        raise ValueError("Need nonempty query and library molecules")
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise ValueError("limit must be a positive integer")
    distances = dm.cdist(query_actives, library_mols, n_jobs=1,
                         fp_type="ecfp", radius=2, fpSize=2048, includeChirality=True)
    similarities = 1 - distances.min(axis=0)
    indices = np.argsort(-similarities, kind="stable")[:limit]
    return indices, similarities[indices]
```

This ranks by maximum binary Tanimoto similarity to any query; a hit is a structural
candidate, not an experimentally confirmed active. Keep the source index alongside score.
The returned cross-distance matrix uses O(query count × library count) memory. Chunk the
library and retain top results for large screens, with the same fingerprint settings in every chunk.

````
