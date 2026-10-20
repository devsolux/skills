---
name: cheminformatics-rdkit
description: "Cheminformatics toolkit for fine-grained molecular control. SMILES/SDF parsing, descriptors (MW, LogP, TPSA), fingerprints, substructure search, 2D/3D generation, similarity, reactions. For standard workflows with simpler interface, use datamol (wrapper around RDKit). Use rdkit for advanced control, custom sanitization, specialized algorithms."
relations: "cheminformatics-datamol, cheminformatics-deepchem, cheminformatics-diffdock, cheminformatics-medchem, cheminformatics-molfeat, cheminformatics-pytdc, cheminformatics-torchdrug, materials-chemistry-rowan, protein-design-tamarind"
metadata:
  category: "cheminformatics"
  display-name: "RDKit Cheminformatics Toolkit"
  source-file: "cheminformatics/cheminformatics-rdkit.md"
  updated: "2026-10-20"
  color: "#BE123C"
  vibe: "Cheminformatics toolkit for fine-grained molecular control."
---

# RDKit Cheminformatics Toolkit

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize cheminformatics-rdkit --output /tmp/cheminformatics-rdkit-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

RDKit is a comprehensive cheminformatics library providing Python APIs for molecular analysis and manipulation. This skill provides guidance for reading/writing molecular structures, calculating descriptors, fingerprinting, substructure searching, chemical reactions, 2D/3D coordinate generation, and molecular visualization. Use this skill for drug discovery, computational chemistry, and cheminformatics research tasks.

**Tested stable baseline (reviewed 2026-10-01):** RDKit **2026.03.6**, distributed as `rdkit==2026.3.6` on PyPI; this is the current stable GitHub/PyPI release. Official installation docs continue to recommend conda-forge for most users, while cross-platform PyPI wheels are published under the `rdkit` package name. `rdkit-pypi` is the old PyPI package name and should only appear when maintaining legacy environments.

## Installation and Setup

Use `uv` when installing into an existing Python environment:

```bash
uv pip install "rdkit==2026.3.6"
```

For reproducible chemistry environments, especially when mixing compiled scientific packages, conda-forge remains the upstream recommendation:

```bash
conda create -c conda-forge -n my-rdkit-env rdkit
conda activate my-rdkit-env
```

Avoid installing both conda `rdkit` and PyPI `rdkit`/`rdkit-pypi` into the same environment unless you are deliberately debugging packaging behavior. Mixed installs can make it unclear which binary extension is being imported.

## Core Capabilities

Twelve capability areas, each with worked code, are documented in
[references/core_capabilities.md](#resource-3d90ddd5ca1f5ddc):

| # | Area | Covers |
| --- | --- | --- |
| 1 | Molecular I/O and creation | SMILES, MOL files and blocks, InChI, SDF and SMILES suppliers, multithreaded reading, writers |
| 2 | Sanitization and validation | disabling automatic sanitization, manual and partial sanitization, detecting problems first |
| 3 | Analysis and properties | atom and bond iteration, ring information and SSSR, chirality and stereochemistry, fragments |
| 4 | Descriptors | MW, LogP, TPSA, H-bond donors/acceptors, rotatable bonds, aromatic rings, bulk calculation, drug-likeness |
| 5 | Fingerprints and similarity | topological, Morgan/ECFP via `rdFingerprintGenerator`, MACCS, atom pair, torsion, Avalon; Tanimoto and other metrics; Butina clustering |
| 6 | Substructure searching | SMARTS queries, match retrieval, and a library of common patterns |
| 7 | Chemical reactions | reaction SMARTS, applying reactions, reaction fingerprints |
| 8 | 2D and 3D coordinates | depiction, template alignment, ETKDG embedding, force-field optimization, RMSD, constrained embedding |
| 9 | Visualization | single and grid images, substructure highlighting, custom drawer options, Jupyter integration, fingerprint bit environments |
| 10 | Molecular modification | explicit hydrogens, Kekulization, aromaticity, substructure replacement, charge neutralization |
| 11 | Hashes and standardization | Murcko scaffold and canonical hashes, regioisomer hashes, randomized SMILES for augmentation |
| 12 | Pharmacophore and 3D features | feature factories and feature extraction |

Worked workflows and the performance, thread-safety, and version-sensitivity notes are in
[references/workflows_and_best_practices.md](#resource-58e68c14c7713c36).

Prefer portable exchange formats (SMILES, SDF) for shared data; for local caches RDKit's
binary molecule representation avoids generic pickle.

## Preserve chemical meaning

Canonical isomeric SMILES records one molecular graph under a particular RDKit
version. It does not merge tautomers, choose a pH-dependent protonation state,
remove salts, or resolve unspecified stereo. Preserve the original structure and
source ID before any explicit standardization policy. Similarity 1.0 is not an
identity test: fingerprints collide and the bundled search ignores chirality
unless `--chirality` is selected. See the tested identity/standardization example
in [references/workflows_and_best_practices.md](#resource-58e68c14c7713c36).

The helpers retain one-based source IDs through invalid-record filtering, reject
empty molecules, and perform no implicit salt stripping or neutralization.
SMILES files have no header; RDKit parses a SMILES/CXSMILES structure followed
by an optional name. Text outputs retain enhanced stereo groups as CXSMILES;
other CX annotations (such as drawing coordinates) are not an archive format.
The search accepts one valid query molecule, not a query batch. MACCS always has
167 positions (166 keys plus unused bit 0); `--bits` applies to other methods.
The substructure helper's historical `pains` option is only five illustrative
motifs, not the published PAINS catalogue. Invalid requested patterns abort.
Descriptor cutoffs, QED, and alerts are research heuristics, not evidence of
safety, potency, bioavailability, or synthetic feasibility.

## Common Pitfalls

1. **Forgetting to check for None:** Always validate molecules after parsing
2. **Sanitization failures:** Use `DetectChemistryProblems()` to debug
3. **Hydrogen representation:** Most 2D descriptors account for implicit H. Use `AddHs()` before embedding; it does not choose protonation at a specified pH.
4. **2D vs 3D:** Generate appropriate coordinates before visualization or 3D analysis. Check the conformer ID returned by `EmbedMolecule` before accessing coordinates: `-1` means embedding failed. For difficult molecules, enable `EmbedParameters.trackFailures` and inspect `GetFailureCounts()`; do not send a failed embedding into force-field optimization.
5. **SMARTS matching rules:** Remember that unspecified properties match anything
6. **Thread safety with MolSuppliers:** Don't share supplier objects across threads

## Resources

### references/

This skill includes detailed API reference documentation:

- `api_reference.md` - Comprehensive listing of RDKit modules, functions, and classes organized by functionality
- `descriptors_reference.md` - Selected list of available molecular descriptors with descriptions
- `smarts_patterns.md` - Common SMARTS patterns for functional groups and structural features

Load these references when needing specific API details, parameter information, or pattern examples.

Only the files listed in `references/` and `scripts/` are bundled local resources. Names such as `rdkit`, `datamol`, `scipy`, and `sklearn` refer to installable Python packages, not local files in this skill.

### scripts/

Example scripts for common RDKit workflows:

- `molecular_properties.py` - Calculate comprehensive molecular properties and descriptors
- `similarity_search.py` - Perform fingerprint-based similarity screening
- `substructure_filter.py` - Filter molecules by substructure patterns

These scripts can be executed directly or used as templates for custom workflows.

## Review evidence

Release, official API/source links, runtime coverage, and explicitly illustrative
examples are recorded in [references/review.md](#resource-00e67b048597c58b).


## Runtime notes

### Environment and dependencies

Tested with RDKit 2026.03.6 on Python 3.13; bundled scripts require the rdkit package. No credentials or network are needed after installation. Use conda-forge for the broadest binary support or PyPI package `rdkit` for supported platform wheels; `rdkit-pypi` is the legacy PyPI name.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "tested-rdkit": "2026.03.6"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/api_reference.md`](#resource-e29aeacd294b7670)
- [`references/core_capabilities.md`](#resource-3d90ddd5ca1f5ddc)
- [`references/descriptors_reference.md`](#resource-c64e25e0ed7c168b)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/smarts_patterns.md`](#resource-f185b6d9c25cfdb5)
- [`references/workflows_and_best_practices.md`](#resource-58e68c14c7713c36)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/molecular_properties.py`](#resource-9662456412ad30bc)
- [`scripts/similarity_search.py`](#resource-b9a1e52795eca140)
- [`scripts/substructure_filter.py`](#resource-f4511b6983c1067b)

<a id="resource-e29aeacd294b7670"></a>

### `references/api_reference.md`

<!-- embedded-resource: {"path":"references/api_reference.md","encoding":"utf-8","bytes":18885,"sha256":"160f14e37cfaff3a93e77d77c772b0a06b5dd413fbefddc9a6bc414f5dd63d70"} -->
````markdown
# RDKit API Reference

This document provides a selected reference for RDKit's Python API, organized by functionality.

Signatures below show selected keyword arguments, not complete overloads. Tested
on RDKit 2026.03.6; use keywords when omitted arguments precede them.

## Core Module: rdkit.Chem

The fundamental module for working with molecules.

### Molecule I/O

**Reading Molecules:**

- `Chem.MolFromSmiles(smiles, sanitize=True)` - Parse SMILES string
- `Chem.MolFromSmarts(smarts)` - Parse SMARTS pattern
- `Chem.MolFromMolFile(filename, sanitize=True, removeHs=True)` - Read MOL file
- `Chem.MolFromMolBlock(molblock, sanitize=True, removeHs=True)` - Parse MOL block string
- `Chem.MolFromMol2File(filename, sanitize=True, removeHs=True)` - Read MOL2 file
- `Chem.MolFromMol2Block(molblock, sanitize=True, removeHs=True)` - Parse MOL2 block
- `Chem.MolFromPDBFile(filename, sanitize=True, removeHs=True)` - Read PDB file
- `Chem.MolFromPDBBlock(pdbblock, sanitize=True, removeHs=True)` - Parse PDB block
- `Chem.MolFromInchi(inchi, sanitize=True, removeHs=True)` - Parse InChI string
- `Chem.MolFromSequence(text, sanitize=True)` - Create molecule from peptide sequence

MOL2 parsing expects supported atom typing (notably Corina conventions); PDB
connectivity inference does not validate bond orders, protonation, missing atoms
or biological assembly identity. These are format readers, not preparation pipelines.

**Writing Molecules:**

- `Chem.MolToSmiles(mol, isomericSmiles=True, canonical=True)` - Convert to SMILES
- `Chem.MolToSmarts(mol, isomericSmiles=True)` - Convert to SMARTS
- `Chem.MolToMolBlock(mol, includeStereo=True, confId=-1)` - Convert to MOL block
- `Chem.MolToMolFile(mol, filename, includeStereo=True, confId=-1)` - Write MOL file
- `Chem.MolToPDBBlock(mol, confId=-1)` - Convert to PDB block
- `Chem.MolToPDBFile(mol, filename, confId=-1)` - Write PDB file
- `Chem.MolToInchi(mol, options='')` - Convert to InChI
- `Chem.MolToInchiKey(mol, options='')` - Generate InChI key
- `Chem.MolToSequence(mol)` - Convert to peptide sequence

**Batch I/O:**

- `Chem.SDMolSupplier(filename, sanitize=True, removeHs=True)` - SDF file reader
- `Chem.ForwardSDMolSupplier(fileobj, sanitize=True, removeHs=True)` - Forward-only SDF reader
- `Chem.MultithreadedSDMolSupplier(filename, numWriterThreads=1)` - Parallel SDF reader; experimental, output order may change
- `Chem.SmilesMolSupplier(filename, delimiter=' ', titleLine=True)` - SMILES file reader
- `Chem.SDWriter(filename)` - SDF file writer
- `Chem.SmilesWriter(filename, delimiter=' ', includeHeader=True)` - SMILES file writer

### Molecular Manipulation

**Sanitization:**

- `Chem.SanitizeMol(mol, sanitizeOps=SANITIZE_ALL, catchErrors=False)` - Sanitize molecule
- `Chem.DetectChemistryProblems(mol, sanitizeOps=SANITIZE_ALL)` - Detect sanitization issues
- `Chem.AssignStereochemistry(mol, cleanIt=False, force=False)` - Assign stereochemistry
- `Chem.FindPotentialStereo(mol)` - Potential stereoelements; upstream still marks this API experimental
- `Chem.AssignStereochemistryFrom3D(mol, confId=-1)` - Assign stereo from 3D coords

**Hydrogen Management:**

- `Chem.AddHs(mol, explicitOnly=False, addCoords=False)` - Add explicit hydrogens
- `Chem.RemoveHs(mol, implicitOnly=False, updateExplicitCount=False)` - Remove hydrogens
- `Chem.RemoveAllHs(mol)` - Remove all hydrogens

`RemoveHs` normally preserves isotopic hydrogen; `RemoveAllHs` can discard it.
Choose explicit isotope/stereo preservation policy before either operation.

**Aromaticity:**

- `Chem.SetAromaticity(mol, model=AROMATICITY_RDKIT)` - Set aromaticity model
- `Chem.Kekulize(mol, clearAromaticFlags=False)` - Kekulize aromatic bonds
- `Chem.SetConjugation(mol)` - Set conjugation flags

**Fragments:**

- `Chem.GetMolFrags(mol, asMols=False, sanitizeFrags=True)` - Get disconnected fragments
- `Chem.FragmentOnBonds(mol, bondIndices, addDummies=True)` - Fragment on specific bonds
- `Chem.ReplaceSubstructs(mol, query, replacement, replaceAll=False)` - Replace substructures
- `Chem.DeleteSubstructs(mol, query, onlyFrags=False)` - Delete substructures

**Stereochemistry:**

- `Chem.FindMolChiralCenters(mol, includeUnassigned=False, useLegacyImplementation=None)` - Find chiral centers
- `Chem.FindPotentialStereo(mol, cleanIt=False)` - Find potential stereocenters

### Substructure Searching

**Basic Matching:**

- `mol.HasSubstructMatch(query, useChirality=False)` - Check for substructure match
- `mol.GetSubstructMatch(query, useChirality=False)` - Get first match
- `mol.GetSubstructMatches(query, uniquify=True, useChirality=False)` - Get all matches
- `mol.GetSubstructMatches(query, maxMatches=1000)` - Limit number of matches

### Molecular Properties

**Atom Methods:**

- `atom.GetSymbol()` - Atomic symbol
- `atom.GetAtomicNum()` - Atomic number
- `atom.GetDegree()` - Number of bonds
- `atom.GetTotalDegree()` - Including hydrogens
- `atom.GetFormalCharge()` - Formal charge
- `atom.GetNumRadicalElectrons()` - Radical electrons
- `atom.GetIsAromatic()` - Aromaticity flag
- `atom.GetHybridization()` - Hybridization (SP, SP2, SP3, etc.)
- `atom.GetIdx()` - Atom index
- `atom.IsInRing()` - In any ring
- `atom.IsInRingSize(size)` - In ring of specific size
- `atom.GetChiralTag()` - Chirality tag

**Bond Methods:**

- `bond.GetBondType()` - Bond type (SINGLE, DOUBLE, TRIPLE, AROMATIC)
- `bond.GetBeginAtomIdx()` - Starting atom index
- `bond.GetEndAtomIdx()` - Ending atom index
- `bond.GetIsConjugated()` - Conjugation flag
- `bond.GetIsAromatic()` - Aromaticity flag
- `bond.IsInRing()` - In any ring
- `bond.GetStereo()` - Stereochemistry (STEREONONE, STEREOZ, STEREOE, etc.)

**Molecule Methods:**

- `mol.GetNumAtoms(onlyExplicit=True)` - Number of atoms
- `mol.GetNumHeavyAtoms()` - Number of heavy atoms
- `mol.GetNumBonds()` - Number of bonds
- `mol.GetAtoms()` - Iterator over atoms
- `mol.GetBonds()` - Iterator over bonds
- `mol.GetAtomWithIdx(idx)` - Get specific atom
- `mol.GetBondWithIdx(idx)` - Get specific bond
- `mol.GetRingInfo()` - Ring information object

**Ring Information:**

- `Chem.GetSymmSSSR(mol)` - Symmetrized smallest-ring set (can exceed SSSR size)
- `Chem.GetSSSR(mol)` - Smallest set of smallest rings; not an alias (cubane: 5 versus 6 symmetrized rings)
- `ring_info.NumRings()` - Number of rings
- `ring_info.AtomRings()` - Tuples of atom indices in rings
- `ring_info.BondRings()` - Tuples of bond indices in rings

## rdkit.Chem.AllChem

Extended chemistry functionality.

### 2D/3D Coordinate Generation

- `AllChem.Compute2DCoords(mol, canonOrient=True, clearConfs=True)` - Generate 2D coordinates
- `AllChem.EmbedMolecule(mol, maxAttempts=0, randomSeed=-1, useRandomCoords=False)` - Generate 3D conformer
- `AllChem.EmbedMultipleConfs(mol, numConfs=10, maxAttempts=0, randomSeed=-1)` - Generate multiple conformers
- `AllChem.ConstrainedEmbed(mol, core, useTethers=True)` - Constrained embedding
- `AllChem.GenerateDepictionMatching2DStructure(mol, reference, refPattern=None)` - Align to template

### Force Field Optimization

- `AllChem.UFFOptimizeMolecule(mol, maxIters=200, confId=-1)` - UFF optimization
- `AllChem.MMFFOptimizeMolecule(mol, maxIters=200, confId=-1, mmffVariant='MMFF94')` - MMFF optimization
- `AllChem.UFFGetMoleculeForceField(mol, confId=-1)` - Get UFF force field object
- `AllChem.MMFFGetMoleculeForceField(mol, pyMMFFMolProperties, confId=-1)` - Get MMFF force field

### Conformer Analysis

- `AllChem.GetConformerRMS(mol, confId1, confId2, prealigned=False)` - Calculate RMSD
- `AllChem.GetConformerRMSMatrix(mol, prealigned=False)` - RMSD matrix
- `AllChem.AlignMol(prbMol, refMol, prbCid=-1, refCid=-1)` - Align molecules
- `AllChem.AlignMolConformers(mol)` - Align all conformers

### Reactions

- `AllChem.ReactionFromSmarts(smarts, useSmiles=False)` - Create reaction from SMARTS
- `reaction.RunReactants(reactants)` - Apply reaction
- `reaction.RunReactant(reactant, reactionIdx)` - Apply to specific reactant
- `AllChem.CreateDifferenceFingerprintForReaction(reaction)` - Reaction fingerprint

### Fingerprints

- Prefer `rdFingerprintGenerator.GetMorganGenerator()` for new Morgan fingerprint code
- `AllChem.GetMorganFingerprint(mol, radius, useFeatures=False)` - Legacy Morgan fingerprint helper
- `AllChem.GetMorganFingerprintAsBitVect(mol, radius, nBits=2048)` - Legacy Morgan bit vector helper
- `AllChem.GetHashedMorganFingerprint(mol, radius, nBits=2048)` - Legacy hashed Morgan helper
- `AllChem.GetErGFingerprint(mol)` - ErG fingerprint

## rdkit.Chem.Descriptors

Molecular descriptor calculations.

### Common Descriptors

- `Descriptors.MolWt(mol)` - Molecular weight
- `Descriptors.ExactMolWt(mol)` - Exact molecular weight
- `Descriptors.HeavyAtomMolWt(mol)` - Heavy atom molecular weight
- `Descriptors.MolLogP(mol)` - LogP (lipophilicity)
- `Descriptors.MolMR(mol)` - Molar refractivity
- `Descriptors.TPSA(mol)` - Topological polar surface area
- `Descriptors.NumHDonors(mol)` - Hydrogen bond donors
- `Descriptors.NumHAcceptors(mol)` - Hydrogen bond acceptors
- `Descriptors.NumRotatableBonds(mol)` - Rotatable bonds
- `Descriptors.NumAromaticRings(mol)` - Aromatic rings
- `Descriptors.NumSaturatedRings(mol)` - Saturated rings
- `Descriptors.NumAliphaticRings(mol)` - Aliphatic rings
- `Descriptors.NumAromaticHeterocycles(mol)` - Aromatic heterocycles
- `Descriptors.NumRadicalElectrons(mol)` - Radical electrons
- `Descriptors.NumValenceElectrons(mol)` - Valence electrons

### Batch Calculation

- `Descriptors.CalcMolDescriptors(mol)` - Calculate all descriptors as dictionary

### Descriptor Lists

- `Descriptors._descList` - Private, version-dependent registry; persist names/order with features

## rdkit.Chem.Draw

Molecular visualization.

### Image Generation

- `Draw.MolToImage(mol, size=(300,300), kekulize=True, wedgeBonds=True, highlightAtoms=None)` - Generate PIL image
- `Draw.MolToFile(mol, filename, size=(300,300), kekulize=True, wedgeBonds=True)` - Save to file
- `Draw.MolsToGridImage(mols, molsPerRow=3, subImgSize=(200,200), legends=None)` - Grid of molecules
- `Draw.MolsMatrixToGridImage(molsMatrix, subImgSize=(200,200), legendsMatrix=None)` - Nested grid
- `Draw.ReactionToImage(rxn, subImgSize=(200,200))` - Reaction image

### Fingerprint Visualization

- `Draw.DrawMorganBit(mol, bitId, bitInfo, whichExample=0)` - Visualize Morgan bit
- `Draw.DrawMorganBits([(mol, bitId, bitInfo)], molsPerRow=3)` - Multiple Morgan bits
- `Draw.DrawRDKitBit(mol, bitId, bitInfo, whichExample=0)` - Visualize RDKit bit

### IPython Integration

- `from rdkit.Chem.Draw import IPythonConsole` - Optional Jupyter integration (requires IPython)
- `IPythonConsole.ipython_useSVG` - Use SVG (True) or PNG (False)
- `IPythonConsole.molSize` - Default molecule image size

### Drawing Options

- `rdMolDraw2D.MolDrawOptions()` - Get drawing options object
  - `.addAtomIndices` - Show atom indices
  - `.addBondIndices` - Show bond indices
  - `.addStereoAnnotation` - Show stereochemistry
  - `.bondLineWidth` - Line width
  - `.highlightBondWidthMultiplier` - Highlight width
  - `.minFontSize` - Minimum font size
  - `.maxFontSize` - Maximum font size

## rdkit.Chem.rdMolDescriptors

Additional descriptor calculations.

- `rdMolDescriptors.CalcNumRings(mol)` - Number of rings
- `rdMolDescriptors.CalcNumAromaticRings(mol)` - Aromatic rings
- `rdMolDescriptors.CalcNumAliphaticRings(mol)` - Aliphatic rings
- `rdMolDescriptors.CalcNumSaturatedRings(mol)` - Saturated rings
- `rdMolDescriptors.CalcNumHeterocycles(mol)` - Heterocycles
- `rdMolDescriptors.CalcNumAromaticHeterocycles(mol)` - Aromatic heterocycles
- `rdMolDescriptors.CalcNumSpiroAtoms(mol)` - Spiro atoms
- `rdMolDescriptors.CalcNumBridgeheadAtoms(mol)` - Bridgehead atoms
- `rdMolDescriptors.CalcFractionCSP3(mol)` - Fraction of sp3 carbons
- `rdMolDescriptors.CalcLabuteASA(mol)` - Labute accessible surface area
- `rdMolDescriptors.CalcTPSA(mol)` - TPSA
- `rdMolDescriptors.CalcMolFormula(mol)` - Molecular formula

## rdkit.Chem.Scaffolds

Scaffold analysis.

### Murcko Scaffolds

- `MurckoScaffold.GetScaffoldForMol(mol)` - Get Murcko scaffold
- `MurckoScaffold.MakeScaffoldGeneric(mol)` - Generic scaffold
- `Chem.MurckoDecompose(mol)` - Return scaffold molecule (not scaffold/sidechain tuple)

## rdkit.Chem.rdMolHash

Molecular hashing and standardization.

- `rdMolHash.MolHash(mol, hashFunction)` - Generate hash
  - `rdMolHash.HashFunction.AnonymousGraph` - Anonymized structure
  - `rdMolHash.HashFunction.CanonicalSmiles` - Canonical SMILES
  - `rdMolHash.HashFunction.ElementGraph` - Element graph
  - `rdMolHash.HashFunction.MurckoScaffold` - Murcko scaffold
  - `rdMolHash.HashFunction.Regioisomer` - Regioisomer abstraction (cuts selected bonds; not a general stereo-removal hash)
  - `rdMolHash.HashFunction.NetCharge` - Net charge
  - `rdMolHash.HashFunction.HetAtomProtomer` - Heteroatom protomer
  - `rdMolHash.HashFunction.HetAtomTautomer` - Heteroatom tautomer

## rdkit.Chem.MolStandardize

Molecule standardization.

Import the current standardization implementation from `rdkit.Chem.MolStandardize`:

```python
from rdkit.Chem.MolStandardize import rdMolStandardize
```

- `rdMolStandardize.Normalize(mol)` - Normalize functional groups
- `rdMolStandardize.Reionize(mol)` - Apply acid/base charge-placement rules, not a pH model
- `rdMolStandardize.RemoveFragments(mol)` - Remove fragments matching configured rules
- `rdMolStandardize.Cleanup(mol)` - Remove H, disconnect metals, normalize, reionize, assign stereo; retains disconnected salts
- `rdMolStandardize.FragmentParent(mol)` - Cleanup then select a fragment; explicit policy that discards components
- `rdMolStandardize.Uncharger()` - Create uncharger object
  - `.uncharge(mol)` - Neutralize eligible sites; permanent charges can remain
- `rdMolStandardize.TautomerEnumerator()` - Enumerate tautomers
  - `.Enumerate(mol)` - Generate tautomers
  - `.Canonicalize(mol)` - Get canonical tautomer

Canonical tautomer scoring is deterministic under its rules, not a prediction of
the dominant solution tautomer. Enumeration may stop at configured limits and can
remove stereo at tautomerizing sites; inspect the result status.

## rdkit.DataStructs

Fingerprint similarity and operations.

### Similarity Metrics

- `DataStructs.TanimotoSimilarity(fp1, fp2)` - Tanimoto coefficient
- `DataStructs.DiceSimilarity(fp1, fp2)` - Dice coefficient
- `DataStructs.CosineSimilarity(fp1, fp2)` - Cosine similarity
- `DataStructs.SokalSimilarity(fp1, fp2)` - Sokal similarity
- `DataStructs.KulczynskiSimilarity(fp1, fp2)` - Kulczynski similarity
- `DataStructs.McConnaugheySimilarity(fp1, fp2)` - McConnaughey similarity

### Bulk Operations

- `DataStructs.BulkTanimotoSimilarity(fp, fps)` - Tanimoto for list of fingerprints
- `DataStructs.BulkDiceSimilarity(fp, fps)` - Dice for list
- `DataStructs.BulkCosineSimilarity(fp, fps)` - Cosine for list

### Distance Metrics

- `1 - DataStructs.TanimotoSimilarity(fp1, fp2)` - Tanimoto distance
- `1 - DataStructs.DiceSimilarity(fp1, fp2)` - Dice distance

## rdkit.Chem.AtomPairs

Atom pair fingerprints.

- `Pairs.GetAtomPairFingerprint(mol, minLength=1, maxLength=30)` - Atom pair fingerprint
- `Pairs.GetAtomPairFingerprintAsBitVect(mol)` - As bit vector
- `Pairs.GetHashedAtomPairFingerprint(mol, nBits=2048, minLength=1, maxLength=30)` - Hashed version

## rdkit.Chem.AtomPairs.Torsions

Topological torsion fingerprints.

- `Torsions.GetTopologicalTorsionFingerprint(mol, targetSize=4)` - Torsion fingerprint
- `Torsions.GetTopologicalTorsionFingerprintAsIntVect(mol, targetSize=4)` - As int vector
- `Torsions.GetHashedTopologicalTorsionFingerprint(mol, nBits=2048, targetSize=4)` - Hashed version

## rdkit.Chem.MACCSkeys

MACCS structural keys.

- `MACCSkeys.GenMACCSKeys(mol)` - Generate 167-bit vector (166 keys; bit 0 unused)

## rdkit.Chem.ChemicalFeatures

Pharmacophore features.

- `ChemicalFeatures.BuildFeatureFactory(featureFile)` - Create feature factory
- `factory.GetFeaturesForMol(mol)` - Get pharmacophore features
- `feature.GetFamily()` - Feature family (Donor, Acceptor, etc.)
- `feature.GetType()` - Feature type
- `feature.GetAtomIds()` - Atoms involved in feature

## rdkit.ML.Cluster.Butina

Clustering algorithms.

- `Butina.ClusterData(distances, nPts, distThresh, isDistData=True)` - Butina clustering
  - Returns tuple of tuples with cluster members

## rdkit.Chem.rdFingerprintGenerator

Modern fingerprint generation API. Prefer this over legacy `AllChem.GetMorganFingerprint*` helpers for new code.

- `rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048, includeChirality=False)` - Explicit radius 2; upstream default radius is 3
- `rdFingerprintGenerator.GetRDKitFPGenerator(minPath=1, maxPath=7, fpSize=2048)` - RDKit FP generator
- `rdFingerprintGenerator.GetAtomPairGenerator(minDistance=1, maxDistance=30)` - Atom pair generator
- `rdFingerprintGenerator.GetTopologicalTorsionGenerator(fpSize=2048)` - Topological torsion generator
- `generator.GetFingerprint(mol)` - Generate fingerprint
- `generator.GetCountFingerprint(mol)` - Count-based fingerprint
- `rdFingerprintGenerator.AdditionalOutput()` - Collect bit information for visualization and explanations

## Common Parameters

### Sanitization Operations

- `SANITIZE_NONE` - No sanitization
- `SANITIZE_ALL` - All operations (default)
- `SANITIZE_CLEANUP` - Basic cleanup
- `SANITIZE_PROPERTIES` - Calculate properties
- `SANITIZE_SYMMRINGS` - Symmetrize rings
- `SANITIZE_KEKULIZE` - Kekulize aromatic rings
- `SANITIZE_FINDRADICALS` - Find radical electrons
- `SANITIZE_SETAROMATICITY` - Set aromaticity
- `SANITIZE_SETCONJUGATION` - Set conjugation
- `SANITIZE_SETHYBRIDIZATION` - Set hybridization
- `SANITIZE_CLEANUPCHIRALITY` - Cleanup chirality

### Bond Types

- `BondType.SINGLE` - Single bond
- `BondType.DOUBLE` - Double bond
- `BondType.TRIPLE` - Triple bond
- `BondType.AROMATIC` - Aromatic bond
- `BondType.DATIVE` - Dative bond
- `BondType.UNSPECIFIED` - Unspecified

### Hybridization

- `HybridizationType.S` - S
- `HybridizationType.SP` - SP
- `HybridizationType.SP2` - SP2
- `HybridizationType.SP3` - SP3
- `HybridizationType.SP3D` - SP3D
- `HybridizationType.SP3D2` - SP3D2

### Chirality

- `ChiralType.CHI_UNSPECIFIED` - Unspecified
- `ChiralType.CHI_TETRAHEDRAL_CW` - Clockwise
- `ChiralType.CHI_TETRAHEDRAL_CCW` - Counter-clockwise

## Installation

```bash
# Existing uv/pip environment
uv pip install "rdkit==2026.3.6"

# Fresh conda-forge environment (upstream recommendation)
conda create -c conda-forge -n my-rdkit-env rdkit
```

The PyPI package is now `rdkit`; `rdkit-pypi` is the legacy name for older releases.

## Importing

```python
# Core functionality
from rdkit import Chem
from rdkit.Chem import AllChem

# Descriptors
from rdkit.Chem import Descriptors

# Drawing
from rdkit.Chem import Draw

# Similarity
from rdkit import DataStructs
```

````

<a id="resource-3d90ddd5ca1f5ddc"></a>

### `references/core_capabilities.md`

<!-- embedded-resource: {"path":"references/core_capabilities.md","encoding":"utf-8","bytes":18010,"sha256":"6ec3d2334012a4b6bbd46a1a055fccad3aa01650c778e6d9c2793d06fa666306"} -->
````markdown
# RDKit Core Capabilities

The twelve capability areas in full, with worked code: molecular I/O and creation,
sanitization and validation, analysis and properties, descriptors, fingerprints and
similarity, substructure searching with SMARTS, chemical reactions, 2D/3D coordinate
generation, visualization, molecular modification, hashes and standardization, and
pharmacophore and 3D features.

Code fragments with undefined inputs such as `mol1`, paths, or atom IDs are
illustrative templates. The checked, self-contained examples and coverage are
listed in [review.md](review.md).

## Core Capabilities

### 1. Molecular I/O and Creation

**Reading Molecules:**

Read molecular structures from various formats:

```python
from rdkit import Chem

# From SMILES strings
mol = Chem.MolFromSmiles('Cc1ccccc1')  # Returns Mol object or None

# From MOL files
mol = Chem.MolFromMolFile('path/to/file.mol')

# From MOL blocks (string data)
mol = Chem.MolFromMolBlock(mol_block_string)

# From InChI
mol = Chem.MolFromInchi('InChI=1S/C6H6/c1-2-4-6-5-3-1/h1-6H')
```

**Writing Molecules:**

Convert molecules to text representations:

```python
# To canonical SMILES
smiles = Chem.MolToSmiles(mol)

# To MOL block
mol_block = Chem.MolToMolBlock(mol)

# To InChI
inchi = Chem.MolToInchi(mol)
```

**Batch Processing:**

For processing multiple molecules, use Supplier/Writer objects:

```python
# Read SDF files
suppl = Chem.SDMolSupplier('molecules.sdf')
for mol in suppl:
    if mol is not None:  # Check for parsing errors
        # Process molecule
        pass

# Read SMILES files
suppl = Chem.SmilesMolSupplier('molecules.smi', titleLine=False)
smiles_mols = [m for m in suppl if m is not None]  # iterate, do not use list(suppl)

# For large files or compressed data
import gzip

with gzip.open('molecules.sdf.gz') as f:
    suppl = Chem.ForwardSDMolSupplier(f)
    for mol in suppl:
        # Process molecule
        pass

# Multithreaded processing for large datasets
suppl = Chem.MultithreadedSDMolSupplier('molecules.sdf')

# Write molecules to SDF
writer = Chem.SDWriter('output.sdf')
for mol in molecules:
    writer.write(mol)
writer.close()
```

**Important Notes:**
- Tested 2026.03.6 behavior: `list(SmilesMolSupplier(...))` on a fresh supplier
  can return an empty list because of length-hint interaction. A comprehension or
  ordinary iteration reads the records correctly; the bundled reader uses source
  lines directly.
- Multithreaded suppliers are still marked experimental upstream; they may
  reorder results. Save `GetLastRecordId()` at each iteration.
- Many molecular parse failures return `None`; missing files, wrong argument types,
  and some sanitization errors raise exceptions. Empty SMILES gives a zero-atom Mol; reject it for these workflows.
- Always check for `None` before processing molecules
- Molecules are automatically sanitized on import (validates valence, perceives aromaticity)

### 2. Molecular Sanitization and Validation

RDKit automatically sanitizes molecules during parsing, checking supported valences and assigning graph properties such as aromaticity.
This is not a chemical plausibility, stability, or synthetic-feasibility proof.

**Sanitization Control:**

```python
# Disable automatic sanitization
mol = Chem.MolFromSmiles('C1=CC=CC=C1', sanitize=False)

# Manual sanitization
Chem.SanitizeMol(mol)

# Detect problems before sanitization
problems = Chem.DetectChemistryProblems(mol)
for problem in problems:
    print(problem.GetType(), problem.Message())

# Partial sanitization (skip specific steps)
Chem.SanitizeMol(mol, sanitizeOps=Chem.SANITIZE_ALL ^ Chem.SANITIZE_PROPERTIES)
```

**Common Sanitization Issues:**
- Atoms with explicit valence exceeding maximum allowed will raise exceptions
- Invalid aromatic rings will cause kekulization errors
- Radical electrons may not be properly assigned without explicit specification

### 3. Molecular Analysis and Properties

**Accessing Molecular Structure:**

```python
# Iterate atoms and bonds
for atom in mol.GetAtoms():
    print(atom.GetSymbol(), atom.GetIdx(), atom.GetDegree())

for bond in mol.GetBonds():
    print(bond.GetBeginAtomIdx(), bond.GetEndAtomIdx(), bond.GetBondType())

# Ring information
ring_info = mol.GetRingInfo()
ring_info.NumRings()
ring_info.AtomRings()  # Returns tuples of atom indices

# Check if atom is in ring
atom = mol.GetAtomWithIdx(0)
atom.IsInRing()
atom.IsInRingSize(6)  # Check for 6-membered rings

# Find the symmetrized SSSR (can contain more rings than the minimal SSSR)
from rdkit.Chem import GetSymmSSSR
rings = GetSymmSSSR(mol)
```

**Stereochemistry:**

```python
# Find chiral centers
from rdkit.Chem import FindMolChiralCenters
chiral_centers = FindMolChiralCenters(mol, includeUnassigned=True,
                                    useLegacyImplementation=False)
# Returns list of (atom_idx, chirality) tuples

# Assign stereochemistry from existing 3D coordinates; this may overwrite tags
from rdkit.Chem import AssignStereochemistryFrom3D
AssignStereochemistryFrom3D(mol)

# Check bond stereochemistry
bond = mol.GetBondWithIdx(0)
stereo = bond.GetStereo()  # STEREONONE, STEREOZ, STEREOE, etc.
```

**Fragment Analysis:**

```python
# Get disconnected fragments
frags = Chem.GetMolFrags(mol, asMols=True)

# Fragment on specific bonds
from rdkit.Chem import FragmentOnBonds
frag_mol = FragmentOnBonds(mol, [bond_idx1, bond_idx2])

# Extract Murcko scaffold (not a ring-system count)
from rdkit.Chem.Scaffolds import MurckoScaffold
scaffold = MurckoScaffold.GetScaffoldForMol(mol)
```

### 4. Molecular Descriptors and Properties

**Basic Descriptors:**

```python
from rdkit.Chem import Descriptors

# Molecular weight
mw = Descriptors.MolWt(mol)
exact_mw = Descriptors.ExactMolWt(mol)

# LogP (lipophilicity)
logp = Descriptors.MolLogP(mol)

# Topological polar surface area
tpsa = Descriptors.TPSA(mol)

# Number of hydrogen bond donors/acceptors
hbd = Descriptors.NumHDonors(mol)
hba = Descriptors.NumHAcceptors(mol)

# Number of rotatable bonds
rot_bonds = Descriptors.NumRotatableBonds(mol)

# Number of aromatic rings
aromatic_rings = Descriptors.NumAromaticRings(mol)
```

**Batch Descriptor Calculation:**

```python
# Calculate all descriptors at once
all_descriptors = Descriptors.CalcMolDescriptors(mol)
# Returns dictionary: {'MolWt': 180.16, 'MolLogP': 1.23, ...}

# Get list of available descriptor names
descriptor_names = [desc[0] for desc in Descriptors._descList]
```

**Lipinski's Rule of Five:**

```python
# Check drug-likeness
mw = Descriptors.MolWt(mol) <= 500
logp = Descriptors.MolLogP(mol) <= 5
hbd = Descriptors.NumHDonors(mol) <= 5
hba = Descriptors.NumHAcceptors(mol) <= 10

is_drug_like = mw and logp and hbd and hba
```

### 5. Fingerprints and Molecular Similarity

**Fingerprint Types:**

```python
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem import MACCSkeys

# RDKit topological fingerprint
rdk_gen = rdFingerprintGenerator.GetRDKitFPGenerator(minPath=1, maxPath=7, fpSize=2048)
fp = rdk_gen.GetFingerprint(mol)

# Morgan fingerprints (circular fingerprints, similar to ECFP)
# Modern API using rdFingerprintGenerator
morgan_gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
fp = morgan_gen.GetFingerprint(mol)
# Count-based fingerprint
fp_count = morgan_gen.GetCountFingerprint(mol)

# MACCS keys: 167-bit vector, 166 keys and unused bit 0
fp = MACCSkeys.GenMACCSKeys(mol)

# Atom pair fingerprints
ap_gen = rdFingerprintGenerator.GetAtomPairGenerator()
fp = ap_gen.GetFingerprint(mol)

# Topological torsion fingerprints
tt_gen = rdFingerprintGenerator.GetTopologicalTorsionGenerator()
fp = tt_gen.GetFingerprint(mol)

# Avalon fingerprints (if available)
from rdkit.Avalon import pyAvalonTools
fp = pyAvalonTools.GetAvalonFP(mol)
```

**Similarity Calculation:**

```python
from rdkit import DataStructs
from rdkit.Chem import rdFingerprintGenerator

# Generate fingerprints using generator
mfpgen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
fp1 = mfpgen.GetFingerprint(mol1)
fp2 = mfpgen.GetFingerprint(mol2)

# Calculate Tanimoto similarity
similarity = DataStructs.TanimotoSimilarity(fp1, fp2)

# Calculate similarity for multiple molecules
fps = [mfpgen.GetFingerprint(m) for m in [mol2, mol3, mol4]]
similarities = DataStructs.BulkTanimotoSimilarity(fp1, fps)

# Other similarity metrics
dice = DataStructs.DiceSimilarity(fp1, fp2)
cosine = DataStructs.CosineSimilarity(fp1, fp2)
```

**Clustering and Diversity:**

```python
# Butina clustering based on fingerprint similarity
from rdkit.ML.Cluster import Butina

# Calculate distance matrix
dists = []
mfpgen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
fps = [mfpgen.GetFingerprint(mol) for mol in mols]
for i in range(len(fps)):
    sims = DataStructs.BulkTanimotoSimilarity(fps[i], fps[:i])
    dists.extend([1-sim for sim in sims])

# Cluster with distance cutoff
clusters = Butina.ClusterData(dists, len(fps), distThresh=0.3, isDistData=True)
```

### 6. Substructure Searching and SMARTS

**Basic Substructure Matching:**

```python
# Define query using SMARTS
query = Chem.MolFromSmarts('[#6]1:[#6]:[#6]:[#6]:[#6]:[#6]:1')  # Benzene ring

# Check if molecule contains substructure
has_match = mol.HasSubstructMatch(query)

# Get all matches (returns tuple of tuples with atom indices)
matches = mol.GetSubstructMatches(query)

# Get only first match
match = mol.GetSubstructMatch(query)
```

**Common SMARTS Patterns:**

```python
# Primary alcohols
primary_alcohol = Chem.MolFromSmarts('[CH2][OH1]')

# Carboxylic acids
carboxylic_acid = Chem.MolFromSmarts('C(=O)[OH]')

# Amides
amide = Chem.MolFromSmarts('C(=O)N')

# Aromatic heterocycles
aromatic_n = Chem.MolFromSmarts('[nR]')  # Aromatic nitrogen in ring

# Atoms whose smallest ring has at least 12 atoms
macrocycle = Chem.MolFromSmarts('[r{12-}]')
```

**Matching Rules:**
- Unspecified properties in query match any value in target
- Hydrogen count, explicit H atoms, aromaticity, and charge are query-specific.
  Stereo is ignored by default; set `useChirality=True` for specified query stereo.
- Charged query atom won't match uncharged target atom
- Aromatic query atom won't match aliphatic target atom (unless query is generic)

### 7. Chemical Reactions

**Reaction SMARTS:**

```python
from rdkit.Chem import AllChem

# Define reaction using SMARTS: reactants >> products
rxn = AllChem.ReactionFromSmarts('[C:1]=[O:2]>>[C:1][O:2]')  # Carbonyl bond-order transform

# Apply reaction to molecules
reactants = (mol1,)
products = rxn.RunReactants(reactants)

# Products is tuple of tuples (one tuple per product set)
for product_set in products:
    for product in product_set:
        # Sanitize product
        Chem.SanitizeMol(product)
```

**Reaction Features:**
- Atom mapping preserves specific atoms between reactants and products
- Dummy atoms in products are replaced by corresponding reactant atoms
- "Any" bonds inherit bond order from reactants
- Stereo handling depends on mapped atoms and reaction stereo annotations; test
  representative stereoisomers. Products are unsanitized and may duplicate across
  matches. `RunReactants(..., maxProducts=1000)` defaults to a cap; hitting it may
  mean truncation. A graph transform does not predict reagents, yield, feasibility,
  selectivity, or a balanced experimental reaction.

**Reaction Similarity:**

```python
# Generate reaction fingerprints
fp = AllChem.CreateDifferenceFingerprintForReaction(rxn)

# Compare reactions
similarity = DataStructs.TanimotoSimilarity(fp1, fp2)
```

### 8. 2D and 3D Coordinate Generation

**2D Coordinate Generation:**

```python
from rdkit.Chem import AllChem

# Depict a copy: Compute2DCoords clears existing conformers by default
depiction = Chem.Mol(mol)
AllChem.Compute2DCoords(depiction)

# Align molecule to template structure
template = Chem.MolFromSmiles('c1ccccc1')
AllChem.Compute2DCoords(template)
AllChem.GenerateDepictionMatching2DStructure(mol, template)
```

**3D Coordinate Generation and Conformers:**

```python
from rdkit import Chem
from rdkit.Chem import AllChem

mol3d = Chem.AddHs(Chem.MolFromSmiles('CCCO'))
params = AllChem.ETKDGv3()
params.randomSeed = 42
params.numThreads = 1
params.trackFailures = True
conf_ids = list(AllChem.EmbedMultipleConfs(mol3d, numConfs=5, params=params))
if not conf_ids:
    raise RuntimeError(f"Embedding failed: {params.GetFailureCounts()}")
if not AllChem.MMFFHasAllMoleculeParams(mol3d):
    raise ValueError("MMFF parameters unavailable for this chemistry")
results = AllChem.MMFFOptimizeMoleculeConfs(mol3d, numThreads=1, maxIters=500)
# Conformer IDs are identifiers, not necessarily dense list positions.
energies = {cid: energy for cid, (status, energy) in zip(conf_ids, results)
            if status == 0}
if not energies:
    raise RuntimeError("No converged MMFF conformer")
best_id = min(energies, key=energies.get)
print(best_id, energies[best_id])  # energy in kcal/mol; coordinates in angstrom

```

Single-conformer optimization returns 0 for convergence, 1 for an iteration limit;
MMFF additionally returns -1 if setup fails. UFF needs its own
`UFFHasAllMoleculeParams` check. Do not silently switch force fields and compare
energies. These are local force-field energies, not free energies, conformer
populations, binding affinities, or guarantees of global minima. For RMSD,
`AllChem.GetConformerRMS(mol, id1, id2)` aligns and mutates conformers by default;
use a copy when retaining original coordinates. RMSD is in angstrom and depends
on atom mapping, H inclusion, and symmetry treatment.

**Constrained Embedding:**

```python
# Embed with part of molecule constrained to specific coordinates
embedded = AllChem.ConstrainedEmbed(mol, core_mol)  # core must have 3D coordinates
```

### 9. Molecular Visualization

**Basic Drawing:**

```python
from rdkit.Chem import Draw

# Draw single molecule to PIL image
img = Draw.MolToImage(mol, size=(300, 300))
img.save('molecule.png')

# Draw to file directly
Draw.MolToFile(mol, 'molecule.png')

# Draw multiple molecules in grid
mols = [mol1, mol2, mol3, mol4]
img = Draw.MolsToGridImage(mols, molsPerRow=2, subImgSize=(200, 200))
```

**Highlighting Substructures:**

```python
# Highlight substructure match
query = Chem.MolFromSmarts('c1ccccc1')
match = mol.GetSubstructMatch(query)

img = Draw.MolToImage(mol, highlightAtoms=match)

# Custom highlight colors
highlight_colors = {atom_idx: (1, 0, 0) for atom_idx in match}  # Red
img = Draw.MolToImage(mol, highlightAtoms=match,
                      highlightAtomColors=highlight_colors)
```

**Customizing Visualization:**

```python
from rdkit.Chem.Draw import rdMolDraw2D

# Create drawer with custom options
drawer = rdMolDraw2D.MolDraw2DCairo(300, 300)
opts = drawer.drawOptions()

# Customize options
opts.addAtomIndices = True
opts.addStereoAnnotation = True
opts.bondLineWidth = 2

# Draw molecule
drawer.DrawMolecule(mol)
drawer.FinishDrawing()

# Save to file
with open('molecule.png', 'wb') as f:
    f.write(drawer.GetDrawingText())
```

**Jupyter Notebook Integration:**

```python
# Enable inline display in Jupyter
from rdkit.Chem.Draw import IPythonConsole

# Customize default display
IPythonConsole.ipython_useSVG = True  # Use SVG instead of PNG
IPythonConsole.molSize = (300, 300)   # Default size

# Molecules now display automatically
mol  # Shows molecule image
```

**Visualizing Fingerprint Bits:**

```python
# Show what molecular features a fingerprint bit represents
from rdkit.Chem import Draw
from rdkit.Chem import rdFingerprintGenerator

# For Morgan fingerprints
additional_output = rdFingerprintGenerator.AdditionalOutput()
additional_output.AllocateBitInfoMap()
morgan_gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
fp = morgan_gen.GetFingerprint(mol, additionalOutput=additional_output)
bit_info = additional_output.GetBitInfoMap()

# Draw environment for specific bit
img = Draw.DrawMorganBit(mol, bit_id, bit_info)
```

### 10. Molecular Modification

**Adding/Removing Hydrogens:**

```python
# Add explicit hydrogens
mol_h = Chem.AddHs(mol)

# Remove explicit hydrogens
mol = Chem.RemoveHs(mol_h)
```

**Kekulization and Aromaticity:**

```python
# Convert aromatic bonds to alternating single/double
Chem.Kekulize(mol)

# Set aromaticity
Chem.SetAromaticity(mol)
```

**Replacing Substructures:**

```python
# Replace substructure with another structure
query = Chem.MolFromSmarts('c1ccccc1')  # Benzene
replacement = Chem.MolFromSmiles('C1CCCCC1')  # Cyclohexane

new_mol = Chem.ReplaceSubstructs(mol, query, replacement)[0]
```

**Neutralizing Charges:**

```python
# Remove formal charges by adding/removing hydrogens
from rdkit.Chem.MolStandardize import rdMolStandardize

# Using Uncharger
uncharger = rdMolStandardize.Uncharger()
mol_neutral = uncharger.uncharge(mol)
```

### 11. Working with Molecular Hashes and Standardization

**Molecular Hashing:**

```python
from rdkit.Chem import rdMolHash

# Generate Murcko scaffold hash
scaffold_hash = rdMolHash.MolHash(mol, rdMolHash.HashFunction.MurckoScaffold)

# Canonical SMILES hash
canonical_hash = rdMolHash.MolHash(mol, rdMolHash.HashFunction.CanonicalSmiles)

# Regioisomer abstraction (not a general stereo-removal operation)
regio_hash = rdMolHash.MolHash(mol, rdMolHash.HashFunction.Regioisomer)
```

**Randomized SMILES:**

```python
# Generate random SMILES representations (for data augmentation)
from rdkit.Chem import MolToRandomSmilesVect

random_smiles = MolToRandomSmilesVect(mol, numSmiles=10, randomSeed=42)
```

### 12. Pharmacophore and 3D Features

**Pharmacophore Features:**

```python
from rdkit.Chem import ChemicalFeatures
from rdkit import RDConfig
import os

# Load feature factory
fdef_path = os.path.join(RDConfig.RDDataDir, 'BaseFeatures.fdef')
factory = ChemicalFeatures.BuildFeatureFactory(fdef_path)

# Get pharmacophore features
features = factory.GetFeaturesForMol(mol)

for feat in features:
    print(feat.GetFamily(), feat.GetType(), feat.GetAtomIds())
```

````

<a id="resource-c64e25e0ed7c168b"></a>

### `references/descriptors_reference.md`

<!-- embedded-resource: {"path":"references/descriptors_reference.md","encoding":"utf-8","bytes":12686,"sha256":"5213da1e42c99249490e5a619d213911cafc708056c2e3444f8514cd9e9ce4f9"} -->
````markdown
# RDKit Molecular Descriptors Reference

Selected reference for molecular descriptors available in RDKit's `Descriptors` module.

## Usage

```python
from rdkit import Chem
from rdkit.Chem import Descriptors

mol = Chem.MolFromSmiles('CCO')

# Calculate individual descriptor
mw = Descriptors.MolWt(mol)

# Calculate all descriptors at once
all_desc = Descriptors.CalcMolDescriptors(mol)
```

## Molecular Weight and Mass

### MolWt
Average molecular weight (numerically g/mol), including implicit hydrogens.
```python
Descriptors.MolWt(mol)
```

### ExactMolWt
Monoisotopic mass (Da), honoring specified isotopes; not an ion m/z calculation.
```python
Descriptors.ExactMolWt(mol)
```

### HeavyAtomMolWt
Average molecular weight ignoring hydrogens.
```python
Descriptors.HeavyAtomMolWt(mol)
```

## Lipophilicity

### MolLogP
Wildman-Crippen estimate of octanol/water logP; not measured logP or pH-dependent logD.
```python
Descriptors.MolLogP(mol)
```

### MolMR
Wildman-Crippen molar refractivity.
```python
Descriptors.MolMR(mol)
```

## Polar Surface Area

### TPSA
Fragment-based TPSA in square angstrom. The default excludes sulfur/phosphorus
contributions; request `rdMolDescriptors.CalcTPSA(mol, includeSandP=True)` explicitly
if that is the intended definition.
```python
Descriptors.TPSA(mol)
```

### LabuteASA
Labute's Approximate Surface Area (ASA).
```python
Descriptors.LabuteASA(mol)
```

## Hydrogen Bonding

### NumHDonors
Count under RDKit donor SMARTS rules; includes eligible N, O and S sites.
```python
Descriptors.NumHDonors(mol)
```

### NumHAcceptors
Count under RDKit acceptor SMARTS rules; not simply the count of N/O atoms.
```python
Descriptors.NumHAcceptors(mol)
```

### NOCount
Number of N and O atoms.
```python
Descriptors.NOCount(mol)
```

### NHOHCount
Number of N-H and O-H bonds.
```python
Descriptors.NHOHCount(mol)
```

## Atom Counts

### HeavyAtomCount
Number of heavy atoms (non-hydrogen).
```python
Descriptors.HeavyAtomCount(mol)
```

### NumHeteroatoms
Number of heteroatoms (non-C and non-H).
```python
Descriptors.NumHeteroatoms(mol)
```

### NumValenceElectrons
Total number of valence electrons.
```python
Descriptors.NumValenceElectrons(mol)
```

### NumRadicalElectrons
Number of radical electrons.
```python
Descriptors.NumRadicalElectrons(mol)
```

## Ring Descriptors

### RingCount
Number of rings.
```python
Descriptors.RingCount(mol)
```

### NumAromaticRings
Number of aromatic rings.
```python
Descriptors.NumAromaticRings(mol)
```

### NumSaturatedRings
Number of saturated rings.
```python
Descriptors.NumSaturatedRings(mol)
```

### NumAliphaticRings
Number of aliphatic (non-aromatic) rings.
```python
Descriptors.NumAliphaticRings(mol)
```

### NumAromaticCarbocycles
Number of aromatic carbocycles (rings with only carbons).
```python
Descriptors.NumAromaticCarbocycles(mol)
```

### NumAromaticHeterocycles
Number of aromatic heterocycles (rings with heteroatoms).
```python
Descriptors.NumAromaticHeterocycles(mol)
```

### NumSaturatedCarbocycles
Number of saturated carbocycles.
```python
Descriptors.NumSaturatedCarbocycles(mol)
```

### NumSaturatedHeterocycles
Number of saturated heterocycles.
```python
Descriptors.NumSaturatedHeterocycles(mol)
```

### NumAliphaticCarbocycles
Number of aliphatic carbocycles.
```python
Descriptors.NumAliphaticCarbocycles(mol)
```

### NumAliphaticHeterocycles
Number of aliphatic heterocycles.
```python
Descriptors.NumAliphaticHeterocycles(mol)
```

## Rotatable Bonds

### NumRotatableBonds
Number of rotatable bonds (flexibility).
```python
Descriptors.NumRotatableBonds(mol)
```

## Aromatic Atoms

### NumAromaticAtoms
Number of aromatic atoms.
```python
sum(atom.GetIsAromatic() for atom in mol.GetAtoms())
```

## Fraction Descriptors

### FractionCSP3
Fraction of carbons that are sp3 hybridized.
```python
Descriptors.FractionCSP3(mol)  # also Lipinski.FractionCSP3(mol)
```

## Complexity Descriptors

### BertzCT
Bertz complexity index.
```python
Descriptors.BertzCT(mol)
```

### Ipc
Information content (complexity measure).
```python
Descriptors.Ipc(mol)
```

## Kappa Shape Indices

Molecular shape descriptors based on graph invariants.

### Kappa1
First kappa shape index.
```python
Descriptors.Kappa1(mol)
```

### Kappa2
Second kappa shape index.
```python
Descriptors.Kappa2(mol)
```

### Kappa3
Third kappa shape index.
```python
Descriptors.Kappa3(mol)
```

## Chi Connectivity Indices

Molecular connectivity indices.

### Chi0 and Chi1
Unmodified connectivity indices (higher orders use the n/v families below).
```python
Descriptors.Chi0(mol)
Descriptors.Chi1(mol)
```

### Chi0n, Chi1n, Chi2n, Chi3n, Chi4n
Valence-modified chi connectivity indices.
```python
Descriptors.Chi0n(mol)
Descriptors.Chi1n(mol)
Descriptors.Chi2n(mol)
Descriptors.Chi3n(mol)
Descriptors.Chi4n(mol)
```

### Chi0v, Chi1v, Chi2v, Chi3v, Chi4v
Valence chi connectivity indices.
```python
Descriptors.Chi0v(mol)
Descriptors.Chi1v(mol)
Descriptors.Chi2v(mol)
Descriptors.Chi3v(mol)
Descriptors.Chi4v(mol)
```

## Hall-Kier Alpha

### HallKierAlpha
Hall-Kier alpha value (molecular flexibility).
```python
Descriptors.HallKierAlpha(mol)
```

## Balaban's J Index

### BalabanJ
Balaban's J index (branching descriptor).
```python
Descriptors.BalabanJ(mol)
```

## EState Indices

Electrotopological state indices.

### MaxEStateIndex
Maximum E-state value.
```python
Descriptors.MaxEStateIndex(mol)
```

### MinEStateIndex
Minimum E-state value.
```python
Descriptors.MinEStateIndex(mol)
```

### MaxAbsEStateIndex
Maximum absolute E-state value.
```python
Descriptors.MaxAbsEStateIndex(mol)
```

### MinAbsEStateIndex
Minimum absolute E-state value.
```python
Descriptors.MinAbsEStateIndex(mol)
```

## Partial Charges

### MaxPartialCharge
Maximum partial charge.
```python
Descriptors.MaxPartialCharge(mol)
```

### MinPartialCharge
Minimum partial charge.
```python
Descriptors.MinPartialCharge(mol)
```

### MaxAbsPartialCharge
Maximum absolute partial charge.
```python
Descriptors.MaxAbsPartialCharge(mol)
```

### MinAbsPartialCharge
Minimum absolute partial charge.
```python
Descriptors.MinAbsPartialCharge(mol)
```

## Fingerprint Density

Measures the density of molecular fingerprints.

### FpDensityMorgan1
Morgan fingerprint density at radius 1.
```python
Descriptors.FpDensityMorgan1(mol)
```

### FpDensityMorgan2
Morgan fingerprint density at radius 2.
```python
Descriptors.FpDensityMorgan2(mol)
```

### FpDensityMorgan3
Morgan fingerprint density at radius 3.
```python
Descriptors.FpDensityMorgan3(mol)
```

## PEOE VSA Descriptors

Partial Equalization of Orbital Electronegativities (PEOE) VSA descriptors.

### PEOE_VSA1 through PEOE_VSA14
MOE-type descriptors using partial charges and surface area contributions.
```python
Descriptors.PEOE_VSA1(mol)
# ... through PEOE_VSA14
```

## SMR VSA Descriptors

Molecular refractivity VSA descriptors.

### SMR_VSA1 through SMR_VSA10
MOE-type descriptors using MR contributions and surface area.
```python
Descriptors.SMR_VSA1(mol)
# ... through SMR_VSA10
```

## SLogP VSA Descriptors

LogP VSA descriptors.

### SlogP_VSA1 through SlogP_VSA12
MOE-type descriptors using LogP contributions and surface area.
```python
Descriptors.SlogP_VSA1(mol)
# ... through SlogP_VSA12
```

## EState VSA Descriptors

### EState_VSA1 through EState_VSA11
MOE-type descriptors using E-state indices and surface area.
```python
Descriptors.EState_VSA1(mol)
# ... through EState_VSA11
```

## VSA Descriptors

van der Waals surface area descriptors.

### VSA_EState1 through VSA_EState10
EState VSA descriptors.
```python
Descriptors.VSA_EState1(mol)
# ... through VSA_EState10
```

## BCUT Descriptors

Burden-CAS-University of Texas eigenvalue descriptors.

### BCUT2D_MWHI
Highest eigenvalue of Burden matrix weighted by molecular weight.
```python
Descriptors.BCUT2D_MWHI(mol)
```

### BCUT2D_MWLOW
Lowest eigenvalue of Burden matrix weighted by molecular weight.
```python
Descriptors.BCUT2D_MWLOW(mol)
```

### BCUT2D_CHGHI
Highest eigenvalue weighted by partial charges.
```python
Descriptors.BCUT2D_CHGHI(mol)
```

### BCUT2D_CHGLO
Lowest eigenvalue weighted by partial charges.
```python
Descriptors.BCUT2D_CHGLO(mol)
```

### BCUT2D_LOGPHI
Highest eigenvalue weighted by LogP.
```python
Descriptors.BCUT2D_LOGPHI(mol)
```

### BCUT2D_LOGPLOW
Lowest eigenvalue weighted by LogP.
```python
Descriptors.BCUT2D_LOGPLOW(mol)
```

### BCUT2D_MRHI
Highest eigenvalue weighted by molar refractivity.
```python
Descriptors.BCUT2D_MRHI(mol)
```

### BCUT2D_MRLOW
Lowest eigenvalue weighted by molar refractivity.
```python
Descriptors.BCUT2D_MRLOW(mol)
```

## Autocorrelation Descriptors

### AUTOCORR2D
2D autocorrelation descriptors (if enabled).
Various autocorrelation indices measuring spatial distribution of properties.

## MQN Descriptors

Molecular Quantum Numbers - 42 simple descriptors.

### MQNs_
The descriptor registry does not supply `mqn1` to `mqn42`. Request the 42-element
MQN vector directly and retain its documented order.
```python
from rdkit.Chem import rdMolDescriptors
mqns = list(rdMolDescriptors.MQNs_(mol))
assert len(mqns) == 42
```

## QED

### qed
Quantitative Estimate of Drug-likeness.
```python
Descriptors.qed(mol)
```

## Lipinski's Rule of Five

Check drug-likeness using Lipinski's criteria:

```python
def lipinski_rule_of_five(mol):
    mw = Descriptors.MolWt(mol) <= 500
    logp = Descriptors.MolLogP(mol) <= 5
    hbd = Descriptors.NumHDonors(mol) <= 5
    hba = Descriptors.NumHAcceptors(mol) <= 10
    return mw and logp and hbd and hba
```

## Batch Descriptor Calculation

Calculate all descriptors at once:

```python
from rdkit import Chem
from rdkit.Chem import Descriptors

mol = Chem.MolFromSmiles('CCO')

# Get all descriptors as dictionary
all_descriptors = Descriptors.CalcMolDescriptors(mol)

# Access specific descriptor
mw = all_descriptors['MolWt']
logp = all_descriptors['MolLogP']

# Get list of available descriptor names
from rdkit.Chem import Descriptors
descriptor_names = [desc[0] for desc in Descriptors._descList]
```

## Descriptor Categories Summary

1. **Physicochemical**: MolWt, MolLogP, MolMR, TPSA
2. **Topological**: BertzCT, BalabanJ, Kappa indices
3. **Electronic**: Partial charges, E-state indices
4. **Shape**: Kappa indices, BCUT descriptors
5. **Connectivity**: Chi indices
6. **2D Fingerprints**: FpDensity descriptors
7. **Atom counts**: Heavy atoms, heteroatoms, rings
8. **Drug-likeness**: QED, Lipinski parameters
9. **Flexibility**: NumRotatableBonds, HallKierAlpha
10. **Surface area**: VSA-based descriptors

## Common Use Cases

### Drug-likeness Screening

```python
def screen_druglikeness(mol):
    return {
        'MW': Descriptors.MolWt(mol),
        'LogP': Descriptors.MolLogP(mol),
        'HBD': Descriptors.NumHDonors(mol),
        'HBA': Descriptors.NumHAcceptors(mol),
        'TPSA': Descriptors.TPSA(mol),
        'RotBonds': Descriptors.NumRotatableBonds(mol),
        'AromaticRings': Descriptors.NumAromaticRings(mol),
        'QED': Descriptors.qed(mol)
    }
```

### Lead-like Filtering

```python
def is_leadlike(mol):
    mw = 250 <= Descriptors.MolWt(mol) <= 350
    logp = Descriptors.MolLogP(mol) <= 3.5
    rot_bonds = Descriptors.NumRotatableBonds(mol) <= 7
    return mw and logp and rot_bonds
```

### Diversity Analysis

```python
def molecular_complexity(mol):
    return {
        'BertzCT': Descriptors.BertzCT(mol),
        'NumRings': Descriptors.RingCount(mol),
        'NumRotBonds': Descriptors.NumRotatableBonds(mol),
        'FractionCSP3': Descriptors.FractionCSP3(mol),
        'NumAromaticRings': Descriptors.NumAromaticRings(mol)
    }
```

## Tips

1. **Use batch calculation** for multiple descriptors to avoid redundant computations
2. **Check validity and finiteness** - reject None/zero-atom inputs; `CalcMolDescriptors(mol, missingVal=float("nan"))` can include missing/nonfinite values. Preserve failure masks and feature names/order.
3. **Fit transforms on training data only**; preserve original IDs across invalid rows and split by the appropriate chemical/scaffold/temporal unit before training.
4. **Select relevant descriptors** - not all 200+ descriptors are useful for every task
5. **Consider 3D descriptors** separately (require 3D coordinates)
6. **Validate ranges** - check if descriptor values are in expected ranges

QED and strict all-four Lipinski/lead-like cutoffs here are descriptive heuristics,
not validated predictions of efficacy, toxicity, solubility, or oral exposure.
2D descriptors usually account for implicit H; indiscriminately adding H can
change graph descriptors. Record protonation, salts, tautomer policy, and RDKit
version alongside features.

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":5404,"sha256":"66c4364a9949942203c32aa40766291da75112833576834c272fa24e80817119"} -->
````markdown
# RDKit review record

Reviewed 2026-10-01 against stable RDKit **2026.03.6**, PyPI package
`rdkit==2026.3.6`, executed on macOS ARM64 / Python 3.13. Development branches and
pre-release APIs were not adopted. `FindPotentialStereo` and multithreaded
suppliers remain explicitly experimental even in the stable package.

## Official sources checked

- [Stable release](https://github.com/rdkit/rdkit/releases/tag/Release_2026_03_6)
  and [PyPI metadata](https://pypi.org/pypi/rdkit/json): stable version and wheel availability.
- [Installation](https://www.rdkit.org/docs/Install.html) and
  [Python introduction](https://www.rdkit.org/docs/GettingStartedInPython.html):
  binary packaging, parsing, suppliers, conformers, drawing.
- [RDKit Book](https://www.rdkit.org/docs/RDKit_Book.html): SMARTS semantics,
  sanitization, stereochemistry, reactions, hydrogen handling, thread caveats.
- [2026.03.1 release notes](https://github.com/rdkit/rdkit/releases/tag/Release_2026_03_1):
  canonical stereo/Kekulization changes, H removal and MolToSmarts behavior.
  The standalone backwards-incompatible-changes page stops at older releases;
  release notes are necessary for current changes.
- [Molecular files](https://www.rdkit.org/docs/source/rdkit.Chem.rdmolfiles.html),
  [graph operations](https://www.rdkit.org/docs/source/rdkit.Chem.rdmolops.html),
  [molecule/atom/bond API](https://www.rdkit.org/docs/source/rdkit.Chem.rdchem.html).
- [Fingerprint generators](https://www.rdkit.org/docs/source/rdkit.Chem.rdFingerprintGenerator.html),
  [atom pairs](https://www.rdkit.org/docs/source/rdkit.Chem.AtomPairs.Pairs.html),
  [torsions](https://www.rdkit.org/docs/source/rdkit.Chem.AtomPairs.Torsions.html),
  [similarities](https://www.rdkit.org/docs/source/rdkit.DataStructs.html),
  [Butina](https://www.rdkit.org/docs/source/rdkit.ML.Cluster.Butina.html).
- [Descriptors](https://www.rdkit.org/docs/source/rdkit.Chem.Descriptors.html),
  [molecular descriptors](https://www.rdkit.org/docs/source/rdkit.Chem.rdMolDescriptors.html),
  [tagged Lipinski definitions](https://github.com/rdkit/rdkit/blob/Release_2026_03_6/rdkit/Chem/Lipinski.py).
- [Standardization API](https://www.rdkit.org/docs/source/rdkit.Chem.MolStandardize.rdMolStandardize.html)
  and [released implementation](https://github.com/rdkit/rdkit/blob/Release_2026_03_6/Code/GraphMol/MolStandardize/MolStandardize.cpp):
  Cleanup retains disconnected salts; FragmentParent, Uncharger and tautomer
  operations are separate, scientifically consequential policies.
- [Embedding](https://www.rdkit.org/docs/source/rdkit.Chem.rdDistGeom.html),
  [released force-field wrapper](https://github.com/rdkit/rdkit/blob/Release_2026_03_6/Code/GraphMol/ForceFieldHelpers/Wrap/rdForceFields.cpp),
  [drawing](https://www.rdkit.org/docs/source/rdkit.Chem.Draw.html).
- [Reactions](https://www.rdkit.org/docs/source/rdkit.Chem.rdChemReactions.html),
  [hashes](https://www.rdkit.org/docs/source/rdkit.Chem.rdMolHash.html),
  [scaffolds](https://www.rdkit.org/docs/source/rdkit.Chem.Scaffolds.MurckoScaffold.html),
  [PAINS catalogue](https://www.rdkit.org/docs/source/rdkit.Chem.FilterCatalog.html).

Installed stable docstrings/signatures supplemented web pages that omitted
compiled-function details. These are local APIs: no hosted chemistry endpoint,
credential, pagination, remote inference, or scientific database request is
required by the bundled scripts.

## Executed checks and boundaries

The isolated per-skill suite exercises the three CLIs plus shared file reader,
known positive/negative functional groups, invalid exclusions, source record
identity, empty inputs, query cardinality, fingerprint dimensions/thresholds,
enantiomers, specified versus unspecified stereo, isotope/charge/tautomer
identity, Cleanup/fragment/uncharging distinctions, valence failure, converged
conformers, force-field coverage, units, reactions and depiction copies.

Supplementary tiny-molecule smoke checks covered 72 named descriptors, 12
`rdMolDescriptors` entries, MOL/SDF/SMILES/gzip/PDB/InChI/peptide I/O, multithreaded
source IDs, graph edits, hashes/scaffolds/features, Avalon/ErG, legacy fingerprint
aliases, bit visualization, similarity metrics/Butina, UFF/MMFF, RMSD/alignment,
constrained embedding, template depiction and reaction fingerprints. An attribute
and signature audit covered the entire named module API inventory.

Two observed behaviors deserve attention:

- Fresh `SmilesMolSupplier` passed directly to `list()` returned no records in
  the tested build; iteration/comprehensions worked. The bundled reader parses
  physical SMILES lines itself and preserves their source IDs.
- Chirality-aware 2048-bit atom-pair fingerprints collided for simple
  enantiomers; sparse count representations distinguished them. Similarity 1
  must never substitute for a declared chemical identity policy.

Reference snippets with input paths, undefined molecules/indices or notebook
objects are illustrative templates. MOL2 chemical-typing conventions and optional
Jupyter integration are documentation/signature reviewed, not executed here.
No performance/concurrency stress benchmark, cross-platform binary verification,
experimental validation, pH/tautomer-population inference, or predictive model
validation is claimed. Tiny organic examples do not establish parameter coverage
for organometallics, unusual valences, macrocycles or proteins.

````

<a id="resource-f185b6d9c25cfdb5"></a>

### `references/smarts_patterns.md`

<!-- embedded-resource: {"path":"references/smarts_patterns.md","encoding":"utf-8","bytes":8027,"sha256":"3746ed0bf7d7ca99b945e5c4ac53077f539e7a20d9091ec59c8c3e0f2a37f190"} -->
````markdown
# SMARTS patterns and their limits

These are motif queries tested with RDKit 2026.03.6. A matched subgraph is not
molecular identity, a pKa prediction, toxicity evidence, or evidence that a
reaction will occur. Choose charge/tautomer/stereo policy before matching and
validate positives **and near negatives** for the dataset. SMARTS and SMILES are
different query languages even when a string is legal in both.

## Functional groups

The following neutral-state motifs cover common examples; they are not exhaustive
classifications of all resonance forms, organometallics, or charged species.
`[#6]` includes both aromatic and aliphatic carbon. `C` and `[C]` both mean
aliphatic carbon in SMARTS; lowercase `c` means aromatic carbon.

| Motif | SMARTS | Positive SMILES | Near negative SMILES |
| --- | --- | --- | --- |
| Alcohol on saturated C | `[OX2H1][CX4]` | `CCO` | `CC(=O)O` |
| Primary alcohol, excluding methanol | `[CX4H2][OX2H1]` | `CCO` | `CC(O)C` |
| Secondary alcohol | `[CX4H1][OX2H1]` | `CC(O)C` | `CCO` |
| Tertiary alcohol | `[CX4H0]([OX2H1])([#6])([#6])[#6]` | `CC(C)(C)O` | `CC(O)C` |
| Phenol | `c[OX2H1]` | `Oc1ccccc1` | `COc1ccccc1` |
| Aldehyde with carbon substituent | `[#6][CX3H1]=O` | `CC=O` | `CC(=O)C` |
| Ketone | `[#6][CX3](=O)[#6]` | `CC(=O)C` | `CC(=O)O` |
| Carbonyl | `[CX3]=O` | `CC=O` | `CCO` |
| Carboxylic acid | `[CX3](=O)[OX2H1]` | `CC(=O)O` | `CC(=O)[O-]` |
| Carboxylate | `[CX3](=O)[O-]` | `CC(=O)[O-]` | `CC(=O)O` |
| Ester motif | `[CX3](=O)[OX2H0][#6]` | `CC(=O)OC` | `CC(=O)O` |
| Amide | `[CX3](=O)[NX3]` | `CC(=O)N` | `CCN` |
| Neutral amine motif | `[NX3;$(N-[#6]);!$(N-C=O);!$(N-S(=O)=O);!$(N-P=O);!$(N=*)]` | `CCN` | `CC(=O)N` |
| Primary amine motif | `[NX3H2;!$(N-C=O);!$(N-S(=O)=O);!$(N-P=O)]` | `CN` | `CNC` |
| Ether excluding ester O | `[#6][OX2H0;!$(O-C=O)][#6]` | `COC` | `CC(=O)OC` |
| Alkyl halide | `[CX4][F,Cl,Br,I]` | `CCCl` | `Clc1ccccc1` |
| Aryl halide | `c[F,Cl,Br,I]` | `Clc1ccccc1` | `CCCl` |
| Nitrile | `C#N` | `CC#N` | `CCN` |
| Nitro | `[N+](=O)[O-]` | `C[N+](=O)[O-]` | `CN` |
| Thiol | `[#6][SX2H1]` | `CCS` | `CSC` |
| Sulfide | `[#6][SX2H0][#6]` | `CSC` | `CS(=O)C` |
| Sulfoxide | `[#6][SX3](=O)[#6]` | `CS(=O)C` | `CS(=O)(=O)C` |
| Sulfone | `[#6][SX4](=O)(=O)[#6]` | `CS(=O)(=O)C` | `CS(=O)C` |

An ester motif may also match a larger derivative such as an anhydride; an
amine motif needs further exclusions to classify unusual N–N/N–O compounds.
Ammonium, deprotonated alcohols, and aromatic `[nH]` need separate rules. The
bundled filter exposes a subset of these patterns; its library names describe
motifs, not universally disjoint chemical classes.

## Rings and scaffolds

| Motif | SMARTS |
| --- | --- |
| Benzene | `c1ccccc1` |
| Cyclohexane | `C1CCCCC1` |
| Pyridine | `n1ccccc1` |
| Pyrrole, allowing N-substitution | `n1cccc1` |
| Furan | `o1cccc1` |
| Thiophene | `s1cccc1` |
| Imidazole | `n1cncc1` |
| Pyrimidine | `n1cnccc1` |
| Thiazole | `n1ccsc1` |
| Oxazole | `n1ccoc1` |
| Naphthalene | `c1ccc2ccccc2c1` |
| Indole with N–H | `c1ccc2[nH]ccc2c1` |
| Benzimidazole with N–H | `c1ccc2[nH]cnc2c1` |
| Biphenyl | `c1ccccc1-c2ccccc2` |
| Piperazine | `N1CCNCC1` |
| Piperidine | `N1CCCCC1` |
| Morpholine | `N1CCOCC1` |

A ring SMARTS can match a fused or substituted structure; it is not an exact
scaffold identity test. Use Murcko scaffold extraction or a defined graph
identity policy when that is the scientific question.

`[r6]` means an atom whose **smallest ring** has size 6. `[r{12-}]` means smallest
ring size at least 12, not a general detector for every large cycle in a fused or
bridged graph. `[R]` means any ring atom; `[R2]` depends on the perceived ring set.
`[R]~[R]` merely joins two ring atoms and also matches within one ring. Use
`[*]@[*]` for a ring bond and `[R]!@[R]` for a non-ring bond between ring atoms
(e.g. biphenyl). A symmetrized ring count is not a count of distinct ring systems.

## Atom and bond primitives

| Query | Meaning |
| --- | --- |
| `[*]` | Any atom, including explicit H |
| `[!#1]` | Any non-hydrogen atom |
| `[#6]` | Carbon, aromatic or aliphatic |
| `[!#6;!#1]` | Neither carbon nor hydrogen |
| `[a]` / `[A]` | Aromatic / aliphatic atom |
| `[D2]` | Two explicit neighboring atoms |
| `[X4]` | Total connectivity four, including hydrogens |
| `[H1]` | Atom with one attached hydrogen (not hydrogen element identity) |
| `[#1]` | An explicit hydrogen atom |
| `[^2]` | RDKit extension for sp2 hybridization |
| `[CX3]` | Aliphatic carbon with connectivity three; not a universal sp2 query |
| `[+1]` / `[-1]` | Exactly the specified formal charge |
| `C-C`, `C=C`, `C#C` | Specified single, double, triple bond |
| `c:c` | Aromatic bond |
| `[*]~[*]` | Any bond |
| `[C;D2]([#6])[#6]` | Aliphatic C with exactly two explicit neighbors, both carbon |

`[!C]` also matches aromatic carbon; it does not mean “not element carbon”.
Hydrogen syntax is context-sensitive: use atomic numbers for element exclusion.
SMARTS `@` in a **bond** query is ring membership; atom stereo uses a different
meaning. Omitting a bond generally permits single or aromatic bonds.

## Stereo queries

Stereo matching is disabled by default. A lone `[C@]` is not a reliable test for
“any chiral atom”; use stereo perception to enumerate potential or specified
centers. `@`/`@@` encode local neighbor order, not absolute R/S labels.

```python
from rdkit import Chem
query = Chem.MolFromSmarts('C[C@H](O)F')
same = Chem.MolFromSmiles('C[C@H](O)F')
opposite = Chem.MolFromSmiles('C[C@@H](O)F')
assert same.HasSubstructMatch(query, useChirality=True)
assert not opposite.HasSubstructMatch(query, useChirality=True)
assert opposite.HasSubstructMatch(query)  # stereo ignored

# E/Z examples need stereo-aware matching as well.
trans = Chem.MolFromSmarts('C/C=C/C')
cis = Chem.MolFromSmiles(r'C/C=C\C')
assert not cis.HasSubstructMatch(trans, useChirality=True)
```

## Pharmacophores and chemical alerts

Use `ChemicalFeatures.BuildFeatureFactory` with `BaseFeatures.fdef` for named
RDKit donor/acceptor features. `[O,N]` is not an acceptor definition: protonated
amines and amide N are counterexamples. Graph features are not proof of binding
or metal coordination; geometric feature positions require coordinates.

Acyl chloride `C(=O)Cl`, epoxide `C1OC1`, catechol `Oc1ccccc1O`, rhodanine
`O=C1CSC(=S)N1`, and Michael-acceptor motif `C=CC(=O)` are illustrative structural
alerts. Their presence does not establish toxicity or assay interference.
The helper's legacy `pains` key contains only five hand-selected motifs; use the
actual RDKit catalogue when requesting PAINS:

```python
from rdkit import Chem
from rdkit.Chem import FilterCatalog
params = FilterCatalog.FilterCatalogParams()
params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.PAINS)
catalog = FilterCatalog.FilterCatalog(params)
mol = Chem.MolFromSmiles('CCO')
alerts = [entry.GetDescription() for entry in catalog.GetMatches(mol)]
assert alerts == []
```

Record the catalogue/version and individual hit descriptions. “No alert” is not
an all-clear safety conclusion. False positives and context dependence require
scientific review.

## Compile first; fail on invalid requests

```python
from rdkit import Chem

def matches(smiles, smarts, use_chirality=False):
    query = Chem.MolFromSmarts(smarts)
    if query is None or query.GetNumAtoms() == 0:
        raise ValueError('Invalid or empty SMARTS')
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or mol.GetNumAtoms() == 0:
        raise ValueError('Invalid or empty SMILES')
    return mol.HasSubstructMatch(query, useChirality=use_chirality)

assert matches('CC(=O)C', '[#6][CX3](=O)[#6]')
assert not matches('CC(=O)O', '[#6][CX3](=O)[#6]')
```

For all matches, `GetSubstructMatches` defaults to `uniquify=True` and
`maxMatches=1000`. Hitting the cap does not establish a complete enumeration.
The returned indices refer to the current molecule's atom order, which may differ
from a reparsed canonical SMILES or an edited molecule.

````

<a id="resource-58e68c14c7713c36"></a>

### `references/workflows_and_best_practices.md`

<!-- embedded-resource: {"path":"references/workflows_and_best_practices.md","encoding":"utf-8","bytes":8500,"sha256":"13ac8e6ce522b5585a6c964b10b539d06e18e1c3d4c18880a9733b0be5e54a3f"} -->
````markdown
# RDKit Workflows and Best Practices

Worked workflows (drug-likeness analysis, similarity screening, substructure filtering)
followed by error handling, performance optimization, version-sensitive behavior, thread
safety, and memory management.

## Common Workflows

### Drug-likeness Analysis

```python
from rdkit import Chem
from rdkit.Chem import Descriptors

def analyze_druglikeness(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None

    # Calculate Lipinski descriptors
    results = {
        'MW': Descriptors.MolWt(mol),
        'LogP': Descriptors.MolLogP(mol),
        'HBD': Descriptors.NumHDonors(mol),
        'HBA': Descriptors.NumHAcceptors(mol),
        'TPSA': Descriptors.TPSA(mol),
        'RotBonds': Descriptors.NumRotatableBonds(mol)
    }

    # Check Lipinski's Rule of Five
    results['Lipinski'] = (
        results['MW'] <= 500 and
        results['LogP'] <= 5 and
        results['HBD'] <= 5 and
        results['HBA'] <= 10
    )

    return results
```

### Similarity Screening

```python
from rdkit import Chem
from rdkit.Chem import rdFingerprintGenerator
from rdkit import DataStructs

def similarity_screen(query_smiles, database_smiles, threshold=0.7):
    query_mol = Chem.MolFromSmiles(query_smiles)
    if query_mol is None:
        return []

    morgan_gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    query_fp = morgan_gen.GetFingerprint(query_mol)

    hits = []
    for idx, smiles in enumerate(database_smiles):
        mol = Chem.MolFromSmiles(smiles)
        if mol:
            fp = morgan_gen.GetFingerprint(mol)
            sim = DataStructs.TanimotoSimilarity(query_fp, fp)
            if sim >= threshold:
                hits.append((idx, smiles, sim))

    return sorted(hits, key=lambda x: x[2], reverse=True)
```

### Substructure Filtering

```python
from rdkit import Chem

def filter_by_substructure(smiles_list, pattern_smarts):
    query = Chem.MolFromSmarts(pattern_smarts)
    if query is None or query.GetNumAtoms() == 0:
        raise ValueError("Invalid or empty SMARTS")

    hits = []
    for smiles in smiles_list:
        mol = Chem.MolFromSmiles(smiles)
        if mol and mol.HasSubstructMatch(query):
            hits.append(smiles)

    return hits
```

## Best Practices

### Error Handling

Always check for `None` when parsing molecules:

```python
mol = Chem.MolFromSmiles(smiles)
if mol is None:
    print(f"Failed to parse: {smiles}")
    continue
```

### Performance Optimization

**Use safe storage formats:**

```python
import base64
import json
from pathlib import Path
from rdkit import Chem

# Portable exchange formats such as SMILES and SDF are safest for shared data.
# For local caches, RDKit's binary molecule representation avoids generic pickle.
payload = [base64.b64encode(mol.ToBinary()).decode("ascii") for mol in mols]
Path("molecules.rdmol.json").write_text(json.dumps(payload))

cached = json.loads(Path("molecules.rdmol.json").read_text())
mols = [Chem.Mol(base64.b64decode(item)) for item in cached]
```

Do not load Python pickle files from untrusted sources. Pickle deserialization can execute arbitrary code; prefer SMILES/SDF for interchange and RDKit binary payloads for trusted local caches.

**Use bulk operations:**

```python
from rdkit import DataStructs
from rdkit.Chem import rdFingerprintGenerator

# Calculate fingerprints for all molecules at once
morgan_gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
fps = [morgan_gen.GetFingerprint(mol) for mol in mols]

# Use bulk similarity calculations
similarities = DataStructs.BulkTanimotoSimilarity(fps[0], fps[1:])
```

### Version-Sensitive Behavior

Pin RDKit versions when exact molecular identifiers or numeric features are part of a persisted dataset, model feature pipeline, or regulated report. Recent releases changed or documented behavior in several Python-facing areas:

- **Canonical SMILES and stereo:** 2026.03 changed canonical double-bond handling to avoid stereo corruption, so some stereo-containing SMILES may differ from older releases.
- **Descriptors and hashes:** preserve exact feature names and representation rules with the installed version; a successful rerun does not prove cross-version feature equivalence.
- **Drawing:** legacy `rdkit.Chem.Draw` canvas modules and functions such as `MolToImageFile`, `MolToMPL`, and `MolToQPixmap` were removed; use `Draw.MolToFile`, `Draw.MolToImage`, or `rdMolDraw2D`.
- **MolStandardize:** use `rdkit.Chem.MolStandardize.rdMolStandardize`; the older Python MolStandardize implementation was removed.
- **Similarity maps:** `GetSimilarityMapFromWeights()`, `GetSimilarityMapForFingerprint()`, and `GetSimilarityMapForModel()` now require an `rdMolDraw2D` drawing object.

### Thread Safety

Use independent molecule/query objects per worker. Never share a supplier across
threads; recursive SMARTS, calculated properties, and concurrent MolToSmiles on
the same Mol have specific caveats. Most Python bindings do not gain parallelism
from Python threads; prefer APIs exposing `numThreads` or separate processes.
`MultithreadedSDMolSupplier` may reorder records: capture `GetLastRecordId()` at
each iteration, not a filtered-list index. See the RDKit Book thread-safety section.

### Memory Management

For large datasets:

```python
# Use ForwardSDMolSupplier to avoid loading entire file
with open('large.sdf', 'rb') as f:
    suppl = Chem.ForwardSDMolSupplier(f)
    for mol in suppl:
        # Process one molecule at a time
        pass

# Use MultithreadedSDMolSupplier for parallel processing
suppl = Chem.MultithreadedSDMolSupplier('large.sdf', numWriterThreads=4)
```

## Identity and deliberate standardization

This small example is executed by the regression suite:

```python
from rdkit import Chem
from rdkit.Chem.MolStandardize import rdMolStandardize as standardize

def canonical(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or mol.GetNumAtoms() == 0:
        raise ValueError("Invalid or empty molecule")
    return Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)

assert canonical('OCC') == canonical('CCO')
assert canonical('C[C@H](O)F') != canonical('C[C@@H](O)F')
assert canonical('CC(=O)O') != canonical('CC(=O)[O-]')
assert canonical('CC=O') != canonical('C=CO')

original = Chem.MolFromSmiles('CC(=O)[O-].[Na+]')
cleaned = standardize.Cleanup(original)
assert len(Chem.GetMolFrags(cleaned)) == 2  # Cleanup does NOT strip salts
parent = standardize.FragmentParent(cleaned)
neutral = standardize.Uncharger().uncharge(parent)
assert Chem.MolToSmiles(neutral) == 'CC(=O)O'
```

Fragment selection, neutralization, and tautomer canonicalization are separate
policy decisions; retain original IDs/structures and each transformation. They
can erase experimental distinctions such as salt form, isotope labeling or stereo.
`Reionize` is rule-based charge placement, not pKa/pH speciation. `Uncharger` cannot
neutralize every ion (e.g. quaternary ammonium). `TautomerEnumerator().Enumerate`
returns a result with `status`; ensure it is `TautomerEnumeratorStatus.Completed`
before treating enumeration as complete. Its canonical tautomer is a scoring-rule
representative, not a measured population maximum. Default tautomer transforms
may remove stereo at affected centers/bonds.

Record fingerprint family, radius (Morgan radius 2 is ECFP4-like), length,
chirality, atom/bond invariants, bit versus count representation, count-simulation
settings and RDKit version. Equal-length fingerprints from different pipelines
are not interchangeable. Save `generator.GetInfoString()` where available.
Specified stereo, unspecified stereo and a racemate are different data meanings;
`useChirality=True` cannot recover information absent from the source.

Even enabling chirality cannot make a folded fingerprint an identity key. In
2026.03.6, `C[C@H](F)Cl` and `C[C@@H](F)Cl` have identical 2048-bit atom-pair
fingerprints with `includeChirality=True`, despite different sparse count
fingerprints. Increasing length changes collisions, not the identity guarantee.

Plain isomeric SMILES also omits enhanced stereo-group relationships. Preserve
these with CXSMILES or an appropriate SDF representation. The bundled text
outputs include enhanced stereo groups, but omit other CX annotations and are
not a lossless archive of every input property. Fingerprint chirality flags do
not encode a complete sample-level interpretation of stereo groups.

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":2614,"sha256":"b9de71f55294e9587b42173a49f688f03808678fdf085604fd0a3b3d1ec4fafc"} -->
````python
"""Shared, source-index-preserving molecular file reader (no standardization)."""

import sys
from pathlib import Path
from rdkit import Chem

SOURCE_INDEX = "_SkillRDKitSourceIndex"


def read_molecule_records(file_path):
    """Yield (one-based source record, sanitized nonempty Mol).

    SMILES input has no header; first field is SMILES and optional remainder is
    the name. CXSMILES extensions are parsed before names. Blank/comment lines
    are ignored but physical line IDs are retained.
    SDF IDs are supplier record numbers. Invalid records are logged to stderr.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    suffix = path.suffix.lower()
    if suffix in {".smi", ".smiles", ".txt"}:
        with path.open(encoding="utf-8") as stream:
            for index, line in enumerate(stream, 1):
                fields = line.strip().split(maxsplit=1)
                if not fields or fields[0].startswith("#"):
                    continue
                params = Chem.SmilesParserParams()
                params.parseName = True
                mol = Chem.MolFromSmiles(line.strip(), params)
                if mol is None or mol.GetNumAtoms() == 0:
                    print(f"[FAIL] Invalid molecule at record {index}", file=sys.stderr)
                    continue
                mol.SetIntProp(SOURCE_INDEX, index)
                yield index, mol
    elif suffix == ".mol":
        mol = Chem.MolFromMolFile(str(path))
        if mol is None or mol.GetNumAtoms() == 0:
            print("[FAIL] Invalid molecule at record 1", file=sys.stderr)
            return
        mol.SetIntProp(SOURCE_INDEX, 1)
        yield 1, mol
    elif suffix == ".sdf":
        with Chem.SDMolSupplier(str(path)) as supplier:
            for index, mol in enumerate(supplier, 1):
                if mol is None or mol.GetNumAtoms() == 0:
                    print(f"[FAIL] Invalid molecule at record {index}", file=sys.stderr)
                    continue
                # Overwrite any input property with the actual source record.
                mol.SetIntProp(SOURCE_INDEX, index)
                yield index, mol
    else:
        raise ValueError(f"Unsupported file format: {suffix}")


def molecule_smiles(mol):
    """Preserve enhanced stereo groups when plain isomeric SMILES is insufficient."""
    if mol.GetStereoGroups():
        return Chem.MolToCXSmiles(
            mol, Chem.SmilesWriteParams(), flags=Chem.CXSmilesFields.CX_ENHANCEDSTEREO
        )
    return Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)

````

<a id="resource-9662456412ad30bc"></a>

### `scripts/molecular_properties.py`

<!-- embedded-resource: {"path":"scripts/molecular_properties.py","encoding":"utf-8","bytes":7261,"sha256":"93deadbda64b763d5ff07e88f48de57968e8f2cf1ed210898899bc73f173806a"} -->
````python
#!/usr/bin/env python3
"""
Molecular Properties Calculator

Calculate comprehensive molecular properties and descriptors for molecules.
Supports single molecules or batch processing from files.

Usage:
    python molecular_properties.py "CCO"
    python molecular_properties.py --file molecules.smi --output properties.csv
"""

import argparse
import sys

try:
    from rdkit import Chem, rdBase
    from rdkit.Chem import Descriptors, Lipinski
except ImportError:
    print("Error: RDKit not installed. Install with: uv pip install rdkit")
    sys.exit(1)


from _common import read_molecule_records, molecule_smiles


def calculate_properties(mol):
    """Calculate comprehensive molecular properties."""
    if mol is None or mol.GetNumAtoms() == 0:
        return None

    properties = {
        # Basic properties
        'SMILES': molecule_smiles(mol),
        'RDKit_Version': rdBase.rdkitVersion,
        'Molecular_Formula': Chem.rdMolDescriptors.CalcMolFormula(mol),

        # Molecular weight
        'MW': Descriptors.MolWt(mol),
        'ExactMW': Descriptors.ExactMolWt(mol),

        # Lipophilicity
        'LogP': Descriptors.MolLogP(mol),
        'MR': Descriptors.MolMR(mol),

        # Polar surface area
        'TPSA': Descriptors.TPSA(mol),
        'LabuteASA': Descriptors.LabuteASA(mol),

        # Hydrogen bonding
        'HBD': Descriptors.NumHDonors(mol),
        'HBA': Descriptors.NumHAcceptors(mol),

        # Atom counts
        'Heavy_Atoms': Descriptors.HeavyAtomCount(mol),
        'Heteroatoms': Descriptors.NumHeteroatoms(mol),
        'Valence_Electrons': Descriptors.NumValenceElectrons(mol),

        # Ring information
        'Rings': Descriptors.RingCount(mol),
        'Aromatic_Rings': Descriptors.NumAromaticRings(mol),
        'Saturated_Rings': Descriptors.NumSaturatedRings(mol),
        'Aliphatic_Rings': Descriptors.NumAliphaticRings(mol),
        'Aromatic_Heterocycles': Descriptors.NumAromaticHeterocycles(mol),

        # Flexibility
        'Rotatable_Bonds': Descriptors.NumRotatableBonds(mol),
        'Fraction_Csp3': Lipinski.FractionCSP3(mol),

        # Complexity
        'BertzCT': Descriptors.BertzCT(mol),

        # Drug-likeness
        'QED': Descriptors.qed(mol),
    }

    # Lipinski's Rule of Five
    properties['Lipinski_Pass'] = (
        properties['MW'] <= 500 and
        properties['LogP'] <= 5 and
        properties['HBD'] <= 5 and
        properties['HBA'] <= 10
    )

    # Lead-likeness
    properties['Lead-like'] = (
        250 <= properties['MW'] <= 350 and
        properties['LogP'] <= 3.5 and
        properties['Rotatable_Bonds'] <= 7
    )

    return properties


def process_single_molecule(smiles):
    """Process a single SMILES string."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or mol.GetNumAtoms() == 0:
        print(f"Error: Failed to parse SMILES: {smiles}")
        return None

    props = calculate_properties(mol)
    return props


def process_file(input_file, output_file=None):
    """Process molecules from a file."""
    results = []
    for index, mol in read_molecule_records(input_file):
        props = calculate_properties(mol)
        props['Index'] = index
        props['Name'] = mol.GetProp('_Name') if mol.HasProp('_Name') else ''
        results.append(props)
    if not results:
        raise ValueError("No valid, nonempty molecules in input")

    # Output results
    if output_file:
        write_csv(results, output_file)
        print(f"Results written to: {output_file}")
    else:
        # Print to console
        for props in results:
            print("\n" + "="*60)
            for key, value in props.items():
                print(f"{key:25s}: {value}")

    return results


def write_csv(results, output_file):
    """Write results to CSV file."""
    import csv

    if not results:
        print("No results to write")
        return

    with open(output_file, 'w', newline='') as f:
        fieldnames = results[0].keys()
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)


def print_properties(props):
    """Print properties in formatted output."""
    print("\nMolecular Properties:")
    print("="*60)

    # Group related properties
    print("\n[Basic Information]")
    print(f"  SMILES:              {props['SMILES']}")
    print(f"  Formula:             {props['Molecular_Formula']}")

    print("\n[Size & Weight]")
    print(f"  Molecular Weight:    {props['MW']:.2f}")
    print(f"  Exact MW:            {props['ExactMW']:.4f}")
    print(f"  Heavy Atoms:         {props['Heavy_Atoms']}")
    print(f"  Heteroatoms:         {props['Heteroatoms']}")

    print("\n[Lipophilicity]")
    print(f"  LogP:                {props['LogP']:.2f}")
    print(f"  Molar Refractivity:  {props['MR']:.2f}")

    print("\n[Polarity]")
    print(f"  TPSA:                {props['TPSA']:.2f}")
    print(f"  Labute ASA:          {props['LabuteASA']:.2f}")
    print(f"  H-bond Donors:       {props['HBD']}")
    print(f"  H-bond Acceptors:    {props['HBA']}")

    print("\n[Ring Systems]")
    print(f"  Total Rings:         {props['Rings']}")
    print(f"  Aromatic Rings:      {props['Aromatic_Rings']}")
    print(f"  Saturated Rings:     {props['Saturated_Rings']}")
    print(f"  Aliphatic Rings:     {props['Aliphatic_Rings']}")
    print(f"  Aromatic Heterocycles: {props['Aromatic_Heterocycles']}")

    print("\n[Flexibility & Complexity]")
    print(f"  Rotatable Bonds:     {props['Rotatable_Bonds']}")
    print(f"  Fraction Csp3:       {props['Fraction_Csp3']:.3f}")
    print(f"  Bertz Complexity:    {props['BertzCT']:.1f}")

    print("\n[Drug-likeness]")
    print(f"  QED Score:           {props['QED']:.3f}")
    print(f"  Lipinski Pass:       {'Yes' if props['Lipinski_Pass'] else 'No'}")
    print(f"  Lead-like:           {'Yes' if props['Lead-like'] else 'No'}")
    print("="*60)


def main():
    parser = argparse.ArgumentParser(
        description='Calculate molecular properties for molecules',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single molecule
  python molecular_properties.py "CCO"

  # From file
  python molecular_properties.py --file molecules.smi

  # Save to CSV
  python molecular_properties.py --file molecules.sdf --output properties.csv
        """
    )

    parser.add_argument('smiles', nargs='?', help='SMILES string to analyze')
    parser.add_argument('--file', '-f', help='Input file (SDF or SMILES)')
    parser.add_argument('--output', '-o', help='Output CSV file')

    args = parser.parse_args()

    if not args.smiles and not args.file:
        parser.print_help()
        sys.exit(1)

    if args.smiles is not None:
        # Process single molecule
        props = process_single_molecule(args.smiles)
        if props is None:
            parser.error("Invalid or empty SMILES")
        print_properties(props)
        if args.output:
            write_csv([props], args.output)
    elif args.file:
        # Process file
        try:
            process_file(args.file, args.output)
        except (OSError, ValueError) as error:
            parser.error(str(error))


if __name__ == '__main__':
    main()

````

<a id="resource-b9a1e52795eca140"></a>

### `scripts/similarity_search.py`

<!-- embedded-resource: {"path":"scripts/similarity_search.py","encoding":"utf-8","bytes":10513,"sha256":"fa935d7cb14f9aa601c15ae2daec539513a397727946b2b62126b77dcf1b52a6"} -->
````python
#!/usr/bin/env python3
"""
Molecular Similarity Search

Perform fingerprint-based similarity screening against a database of molecules.
Supports multiple fingerprint types and similarity metrics.

Usage:
    python similarity_search.py "CCO" database.smi --threshold 0.7
    python similarity_search.py query.smi database.sdf --method morgan --output hits.csv
"""

import argparse
import sys
import math
from pathlib import Path

try:
    from rdkit import Chem, rdBase
    from rdkit.Chem import MACCSkeys, rdFingerprintGenerator
    from rdkit import DataStructs
except ImportError:
    print("Error: RDKit not installed. Install with: uv pip install rdkit")
    sys.exit(1)


from _common import read_molecule_records, molecule_smiles


FINGERPRINT_METHODS = {
    'morgan': 'Morgan fingerprint (ECFP-like)',
    'rdkit': 'RDKit topological fingerprint',
    'maccs': 'MACCS structural keys',
    'atompair': 'Atom pair fingerprint',
    'torsion': 'Topological torsion fingerprint'
}


def generate_fingerprint(mol, method='morgan', radius=2, n_bits=2048,
                         include_chirality=False):
    """Generate molecular fingerprint based on specified method."""
    if mol is None or mol.GetNumAtoms() == 0:
        return None

    method = method.lower()
    if radius < 0 or n_bits <= 0:
        raise ValueError("radius must be nonnegative and n_bits must be positive")
    if include_chirality and method in {'rdkit', 'maccs'}:
        raise ValueError(f"{method} does not support include_chirality")

    if method == 'morgan':
        gen = rdFingerprintGenerator.GetMorganGenerator(radius=radius, fpSize=n_bits, includeChirality=include_chirality)
        return gen.GetFingerprint(mol)
    elif method == 'rdkit':
        gen = rdFingerprintGenerator.GetRDKitFPGenerator(maxPath=7, fpSize=n_bits)
        return gen.GetFingerprint(mol)
    elif method == 'maccs':
        return MACCSkeys.GenMACCSKeys(mol)
    elif method == 'atompair':
        gen = rdFingerprintGenerator.GetAtomPairGenerator(fpSize=n_bits, includeChirality=include_chirality)
        return gen.GetFingerprint(mol)
    elif method == 'torsion':
        gen = rdFingerprintGenerator.GetTopologicalTorsionGenerator(fpSize=n_bits, includeChirality=include_chirality)
        return gen.GetFingerprint(mol)
    else:
        raise ValueError(f"Unknown fingerprint method: {method}")


def load_molecules(file_path):
    """Load molecules from file."""
    return [
        {'index': index,
         'name': mol.GetProp('_Name') if mol.HasProp('_Name') else f'Mol_{index}',
         'smiles': molecule_smiles(mol), 'mol': mol}
        for index, mol in read_molecule_records(file_path)
    ]


def similarity_search(query_mol, database, method='morgan', threshold=0.7,
                     radius=2, n_bits=2048, metric='tanimoto', include_chirality=False):
    """
    Perform similarity search.

    Args:
        query_mol: Query molecule (RDKit Mol object)
        database: List of database molecules
        method: Fingerprint method
        threshold: Similarity threshold (0-1)
        radius: Morgan fingerprint radius
        n_bits: Fingerprint size
        metric: Similarity metric (tanimoto, dice, cosine)

    Returns:
        List of hits with similarity scores
    """
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("threshold must be finite and between 0 and 1")
    if query_mol is None or query_mol.GetNumAtoms() == 0:
        print("Error: Invalid query molecule")
        return []

    # Generate query fingerprint
    query_fp = generate_fingerprint(query_mol, method, radius, n_bits, include_chirality)
    if query_fp is None:
        print("Error: Failed to generate query fingerprint")
        return []

    # Choose similarity function
    if metric.lower() == 'tanimoto':
        sim_func = DataStructs.TanimotoSimilarity
    elif metric.lower() == 'dice':
        sim_func = DataStructs.DiceSimilarity
    elif metric.lower() == 'cosine':
        sim_func = DataStructs.CosineSimilarity
    else:
        raise ValueError(f"Unknown similarity metric: {metric}")

    # Search database
    hits = []
    for db_entry in database:
        db_fp = generate_fingerprint(db_entry['mol'], method, radius, n_bits, include_chirality)
        if db_fp is None:
            continue

        similarity = sim_func(query_fp, db_fp)

        if similarity >= threshold:
            hits.append({
                'index': db_entry['index'],
                'name': db_entry['name'],
                'smiles': db_entry['smiles'],
                'similarity': similarity
            })

    # Sort by similarity (descending)
    hits.sort(key=lambda x: x['similarity'], reverse=True)

    return hits


def write_results(hits, output_file):
    """Write results to CSV file."""
    import csv

    with open(output_file, 'w', newline='') as f:
        fieldnames = ['Rank', 'Index', 'Name', 'SMILES', 'Similarity']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for rank, hit in enumerate(hits, 1):
            writer.writerow({
                'Rank': rank,
                'Index': hit['index'],
                'Name': hit['name'],
                'SMILES': hit['smiles'],
                'Similarity': f"{hit['similarity']:.4f}"
            })


def print_results(hits, max_display=20):
    """Print results to console."""
    if not hits:
        print("\nNo hits found above threshold")
        return

    print(f"\nFound {len(hits)} similar molecules:")
    print("="*80)
    print(f"{'Rank':<6} {'Index':<8} {'Similarity':<12} {'Name':<20} {'SMILES'}")
    print("-"*80)

    for rank, hit in enumerate(hits[:max_display], 1):
        name = hit['name'][:18] + '..' if len(hit['name']) > 20 else hit['name']
        smiles = hit['smiles'][:40] + '...' if len(hit['smiles']) > 43 else hit['smiles']
        print(f"{rank:<6} {hit['index']:<8} {hit['similarity']:<12.4f} {name:<20} {smiles}")

    if len(hits) > max_display:
        print(f"\n... and {len(hits) - max_display} more")

    print("="*80)


def main():
    parser = argparse.ArgumentParser(
        description='Molecular similarity search using fingerprints',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Available fingerprint methods:
{chr(10).join(f'  {k:12s} - {v}' for k, v in FINGERPRINT_METHODS.items())}

Similarity metrics:
  tanimoto    - Tanimoto coefficient (default)
  dice        - Dice coefficient
  cosine      - Cosine similarity

Examples:
  # Search with SMILES query
  python similarity_search.py "CCO" database.smi --threshold 0.7

  # Use different fingerprint
  python similarity_search.py query.smi database.sdf --method maccs

  # Save results
  python similarity_search.py "c1ccccc1" database.smi --output hits.csv

  # Adjust Morgan radius
  python similarity_search.py "CCO" database.smi --method morgan --radius 3
        """
    )

    parser.add_argument('query', help='Query SMILES or file')
    parser.add_argument('database', help='Database file (SDF or SMILES)')
    parser.add_argument('--method', '-m', default='morgan',
                       choices=FINGERPRINT_METHODS.keys(),
                       help='Fingerprint method (default: morgan)')
    parser.add_argument('--threshold', '-t', type=float, default=0.7,
                       help='Similarity threshold (default: 0.7)')
    parser.add_argument('--radius', '-r', type=int, default=2,
                       help='Morgan fingerprint radius (default: 2)')
    parser.add_argument('--bits', '-b', type=int, default=2048,
                       help='Fingerprint size (default: 2048)')
    parser.add_argument('--chirality', action='store_true',
                       help='Include chirality (Morgan, atom pair, torsion only)')
    parser.add_argument('--metric', default='tanimoto',
                       choices=['tanimoto', 'dice', 'cosine'],
                       help='Similarity metric (default: tanimoto)')
    parser.add_argument('--output', '-o', help='Output CSV file')
    parser.add_argument('--max-display', type=int, default=20,
                       help='Maximum hits to display (default: 20)')

    args = parser.parse_args()

    if not math.isfinite(args.threshold) or not 0 <= args.threshold <= 1:
        parser.error("threshold must be finite and between 0 and 1")
    if args.radius < 0 or args.bits <= 0 or args.max_display <= 0:
        parser.error("radius must be nonnegative; bits and max-display must be positive")
    if args.chirality and args.method in {'rdkit', 'maccs'}:
        parser.error(f"{args.method} does not support --chirality")

    # Load query
    query_path = Path(args.query)
    if query_path.exists():
        # Query is a file
        query_mols = load_molecules(args.query)
        if not query_mols:
            print("Error: No valid molecules in query file")
            sys.exit(1)
        if len(query_mols) != 1:
            parser.error('Query file must contain exactly one valid molecule')
        query_mol = query_mols[0]['mol']
        query_smiles = query_mols[0]['smiles']
    else:
        # Query is SMILES string
        query_mol = Chem.MolFromSmiles(args.query)
        query_smiles = args.query
        if query_mol is None or query_mol.GetNumAtoms() == 0:
            print(f"Error: Failed to parse query SMILES: {args.query}")
            sys.exit(1)

    print(f"Query: {query_smiles}")
    print(f"RDKit: {rdBase.rdkitVersion}; method={args.method}; radius={args.radius}; "
          f"bits={167 if args.method == 'maccs' else args.bits}; "
          f"chirality={args.chirality}; metric={args.metric}")
    print(f"Threshold: {args.threshold}")
    print(f"Loading database: {args.database}...")

    # Load database
    database = load_molecules(args.database)
    if not database:
        print("Error: No valid molecules in database")
        sys.exit(1)

    print(f"Loaded {len(database)} molecules")
    print("Searching...")

    # Perform search
    hits = similarity_search(
        query_mol, database,
        method=args.method,
        threshold=args.threshold,
        radius=args.radius,
        n_bits=args.bits,
        metric=args.metric,
        include_chirality=args.chirality
    )

    # Output results
    if args.output:
        write_results(hits, args.output)
        print(f"\nResults written to: {args.output}")

    print_results(hits, args.max_display)


if __name__ == '__main__':
    main()

````

<a id="resource-f4511b6983c1067b"></a>

### `scripts/substructure_filter.py`

<!-- embedded-resource: {"path":"scripts/substructure_filter.py","encoding":"utf-8","bytes":13036,"sha256":"3a737d874bab1007409aea7398d001602142cf54f8fc64b080109da91ac6b513"} -->
````python
#!/usr/bin/env python3
"""
Substructure Filter

Filter molecules based on substructure patterns using SMARTS.
Supports inclusion and exclusion filters, and custom pattern libraries.

Usage:
    python substructure_filter.py molecules.smi --pattern "c1ccccc1" --output filtered.smi
    python substructure_filter.py database.sdf --exclude "C(=O)Cl" --filter-type functional-groups
"""

import argparse
import sys
from pathlib import Path

try:
    from rdkit import Chem
except ImportError:
    print("Error: RDKit not installed. Install with: uv pip install rdkit")
    sys.exit(1)


from _common import SOURCE_INDEX, read_molecule_records, molecule_smiles


# Neutral functional-group motifs; not universal chemistry or toxicity classifiers.
PATTERN_LIBRARIES = {
    'functional-groups': {
        'alcohol': '[OX2H1][CX4]',
        'aldehyde': '[CX3H1](=O)[#6]',
        'ketone': '[#6][CX3](=O)[#6]',
        'carboxylic_acid': 'C(=O)[OH]',
        'ester': '[CX3](=O)[OX2H0][#6]',
        'amide': 'C(=O)N',
        'amine': '[NX3;$(N-[#6]);!$(N-C=O);!$(N-S(=O)=O);!$(N-P=O);!$(N=*)]',
        'ether': '[#6][OX2H0;!$(O-C=O)][#6]',
        'nitrile': 'C#N',
        'nitro': '[N+](=O)[O-]',
        'halide': '[CX4][F,Cl,Br,I]',
        'thiol': '[#6][SX2H1]',
        'sulfide': '[#6][SX2H0][#6]',
    },
    'rings': {
        'benzene': 'c1ccccc1',
        'pyridine': 'n1ccccc1',
        'pyrrole': 'n1cccc1',
        'furan': 'o1cccc1',
        'thiophene': 's1cccc1',
        'imidazole': 'n1cncc1',
        'indole': 'c1ccc2[nH]ccc2c1',
        'naphthalene': 'c1ccc2ccccc2c1',
    },
    'pains': {
        'rhodanine': 'O=C1CSC(=S)N1',
        'catechol': 'c1ccc(O)c(O)c1',
        'quinone': 'O=C1C=CC(=O)C=C1',
        'michael_acceptor': 'C=CC(=O)',
        'alkyl_halide': '[C][I,Br]',
    },
    'privileged': {
        'biphenyl': 'c1ccccc1-c2ccccc2',
        'piperazine': 'N1CCNCC1',
        'piperidine': 'N1CCCCC1',
        'morpholine': 'N1CCOCC1',
    }
}


def load_molecules(file_path, keep_props=True):
    """Load molecules from file."""
    # keep_props retained for callers; RDKit reads SDF properties by default.
    return [mol for _, mol in read_molecule_records(file_path)]


def create_pattern_query(pattern_string):
    """Create SMARTS query from string or SMILES."""
    # Try as SMARTS first
    query = Chem.MolFromSmarts(pattern_string)
    if query is not None and query.GetNumAtoms() > 0:
        return query

    # Try as SMILES
    query = Chem.MolFromSmiles(pattern_string)
    if query is not None and query.GetNumAtoms() > 0:
        return query

    print(f"Error: Invalid pattern: {pattern_string}")
    return None


def filter_molecules(molecules, include_patterns=None, exclude_patterns=None,
                    match_all_include=False, use_chirality=False):
    """
    Filter molecules based on substructure patterns.

    Args:
        molecules: List of RDKit Mol objects
        include_patterns: List of (name, pattern) tuples to include
        exclude_patterns: List of (name, pattern) tuples to exclude
        match_all_include: If True, molecule must match ALL include patterns

    Returns:
        Tuple of (filtered_molecules, match_info)
    """
    for patterns in (include_patterns, exclude_patterns):
        for name, pattern in patterns or []:
            if pattern is None or pattern.GetNumAtoms() == 0:
                raise ValueError(f"Invalid or empty query: {name}")
    filtered = []
    match_info = []

    for idx, mol in enumerate(molecules):
        if mol is None:
            continue

        source_index = mol.GetIntProp(SOURCE_INDEX) if mol.HasProp(SOURCE_INDEX) else idx + 1

        # Check exclusion patterns first
        excluded = False
        exclude_matches = []
        if exclude_patterns:
            for name, pattern in exclude_patterns:
                if mol.HasSubstructMatch(pattern, useChirality=use_chirality):
                    excluded = True
                    exclude_matches.append(name)

        if excluded:
            match_info.append({
                'index': source_index,
                'smiles': molecule_smiles(mol),
                'status': 'excluded',
                'matches': exclude_matches
            })
            continue

        # Check inclusion patterns
        if include_patterns:
            include_matches = []
            for name, pattern in include_patterns:
                if mol.HasSubstructMatch(pattern, useChirality=use_chirality):
                    include_matches.append(name)

            # Decide if molecule passes inclusion filter
            if match_all_include:
                passed = len(include_matches) == len(include_patterns)
            else:
                passed = len(include_matches) > 0

            if passed:
                filtered.append(mol)
                match_info.append({
                    'index': source_index,
                    'smiles': molecule_smiles(mol),
                    'status': 'included',
                    'matches': include_matches
                })
            else:
                match_info.append({
                    'index': source_index,
                    'smiles': molecule_smiles(mol),
                    'status': 'no_match',
                    'matches': []
                })
        else:
            # No inclusion patterns, keep all non-excluded
            filtered.append(mol)
            match_info.append({
                'index': source_index,
                'smiles': molecule_smiles(mol),
                'status': 'included',
                'matches': []
            })

    return filtered, match_info


def write_molecules(molecules, output_file):
    """Write molecules to file."""
    output_path = Path(output_file)

    if output_path.suffix.lower() in ['.sdf']:
        writer = Chem.SDWriter(str(output_path))
        for mol in molecules:
            writer.write(mol)
        writer.close()
    elif output_path.suffix.lower() in ['.smi', '.smiles', '.txt']:
        with open(output_path, 'w') as f:
            for mol in molecules:
                smiles = molecule_smiles(mol)
                name = mol.GetProp('_Name') if mol.HasProp('_Name') else ''
                f.write(f"{smiles} {name}\n")
    else:
        raise ValueError(f'Unsupported output format: {output_path.suffix}')

    print(f"Wrote {len(molecules)} molecules to {output_file}")


def write_report(match_info, output_file):
    """Write detailed match report."""
    import csv

    with open(output_file, 'w', newline='') as f:
        fieldnames = ['Index', 'SMILES', 'Status', 'Matches']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for info in match_info:
            writer.writerow({
                'Index': info['index'],
                'SMILES': info['smiles'],
                'Status': info['status'],
                'Matches': ', '.join(info['matches'])
            })


def print_summary(total, filtered, match_info):
    """Print filtering summary."""
    print("\n" + "="*60)
    print("Filtering Summary")
    print("="*60)
    print(f"Total molecules:     {total}")
    print(f"Passed filter:       {len(filtered)}")
    print(f"Filtered out:        {total - len(filtered)}")
    print(f"Pass rate:           {len(filtered)/total*100:.1f}%")

    # Count by status
    status_counts = {}
    for info in match_info:
        status = info['status']
        status_counts[status] = status_counts.get(status, 0) + 1

    print("\nBreakdown:")
    for status, count in status_counts.items():
        print(f"  {status:15s}: {count}")

    print("="*60)


def main():
    parser = argparse.ArgumentParser(
        description='Filter molecules by substructure patterns',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Pattern libraries:
  --filter-type functional-groups    Common functional groups
  --filter-type rings               Ring systems
  --filter-type pains               Five illustrative alerts, NOT the RDKit PAINS catalogue
  --filter-type privileged          Privileged structures

Examples:
  # Include molecules with benzene ring
  python substructure_filter.py molecules.smi --pattern "c1ccccc1" -o filtered.smi

  # Exclude reactive groups
  python substructure_filter.py database.sdf --exclude "C(=O)Cl" -o clean.sdf

  # Filter by functional groups
  python substructure_filter.py molecules.smi --filter-type functional-groups -o fg.smi

  # Exclude illustrative alert motifs (not a toxicity or PAINS verdict)
  python substructure_filter.py compounds.smi --filter-type pains --exclude-mode -o clean.smi

  # Multiple patterns
  python substructure_filter.py mol.smi --pattern "c1ccccc1" --pattern "N" --match-all -o aromatic_amines.smi
        """
    )

    parser.add_argument('input', nargs='?', help='Input file (SDF or SMILES)')
    parser.add_argument('--pattern', '-p', action='append',
                       help='SMARTS/SMILES pattern to include (can specify multiple)')
    parser.add_argument('--exclude', '-e', action='append',
                       help='SMARTS/SMILES pattern to exclude (can specify multiple)')
    parser.add_argument('--filter-type', choices=PATTERN_LIBRARIES.keys(),
                       help='Use predefined pattern library')
    parser.add_argument('--exclude-mode', action='store_true',
                       help='Use filter-type patterns for exclusion instead of inclusion')
    parser.add_argument('--match-all', action='store_true',
                       help='Molecule must match ALL include patterns')
    parser.add_argument('--chirality', action='store_true',
                       help='Require specified query stereochemistry')
    parser.add_argument('--output', '-o', help='Output file')
    parser.add_argument('--report', '-r', help='Write detailed report to CSV')
    parser.add_argument('--list-patterns', action='store_true',
                       help='List available pattern libraries and exit')

    args = parser.parse_args()

    # List patterns mode
    if args.list_patterns:
        print("\nAvailable Pattern Libraries:")
        print("="*60)
        for lib_name, patterns in PATTERN_LIBRARIES.items():
            print(f"\n{lib_name}:")
            for name, pattern in patterns.items():
                print(f"  {name:25s}: {pattern}")
        sys.exit(0)

    if not args.input:
        parser.error("input is required unless --list-patterns is used")

    # Load molecules
    print(f"Loading molecules from: {args.input}")
    molecules = load_molecules(args.input)
    if not molecules:
        print("Error: No valid molecules loaded")
        sys.exit(1)

    print(f"Loaded {len(molecules)} molecules")

    # Prepare patterns
    include_patterns = []
    exclude_patterns = []

    # Add custom include patterns
    if args.pattern:
        for pattern_str in args.pattern:
            query = create_pattern_query(pattern_str)
            if query is None:
                parser.error(f'Invalid include pattern: {pattern_str}')
            include_patterns.append(('custom', query))

    # Add custom exclude patterns
    if args.exclude:
        for pattern_str in args.exclude:
            query = create_pattern_query(pattern_str)
            if query is None:
                parser.error(f'Invalid exclude pattern: {pattern_str}')
            exclude_patterns.append(('custom', query))

    # Add library patterns
    if args.filter_type:
        lib_patterns = PATTERN_LIBRARIES[args.filter_type]
        for name, pattern_str in lib_patterns.items():
            query = create_pattern_query(pattern_str)
            if query:
                if args.exclude_mode:
                    exclude_patterns.append((name, query))
                else:
                    include_patterns.append((name, query))

    if not include_patterns and not exclude_patterns:
        print("Error: No patterns specified")
        sys.exit(1)

    # Print filter configuration
    print(f"\nFilter configuration:")
    if include_patterns:
        print(f"  Include patterns: {len(include_patterns)}")
        if args.match_all:
            print("  Mode: Match ALL")
        else:
            print("  Mode: Match ANY")
    if exclude_patterns:
        print(f"  Exclude patterns: {len(exclude_patterns)}")

    # Perform filtering
    print("\nFiltering...")
    filtered, match_info = filter_molecules(
        molecules,
        include_patterns=include_patterns if include_patterns else None,
        exclude_patterns=exclude_patterns if exclude_patterns else None,
        match_all_include=args.match_all,
        use_chirality=args.chirality
    )

    # Print summary
    print_summary(len(molecules), filtered, match_info)

    # Write output
    if args.output:
        write_molecules(filtered, args.output)

    if args.report:
        write_report(match_info, args.report)
        print(f"Detailed report written to: {args.report}")


if __name__ == '__main__':
    main()

````
