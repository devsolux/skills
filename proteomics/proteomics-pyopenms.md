---
name: proteomics-pyopenms
description: "Processes mass spectrometry data with pyOpenMS. Supports proteomics and metabolomics workflows—feature detection, peptide/protein identification, label-free quantification, adduct/accurate-mass annotation, and complex LC-MS/MS pipelines. Supports extensive file formats and algorithms. For simple spectral comparison and small-molecule library matching use matchms."
relations: "proteomics-matchms, systems-biology-pathway-enrichment"
metadata:
  category: "proteomics"
  display-name: "PyOpenMS"
  source-file: "proteomics/proteomics-pyopenms.md"
  updated: "2026-10-20"
  color: "#0369A1"
  vibe: "Processes mass spectrometry data with pyOpenMS."
---

# PyOpenMS

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize proteomics-pyopenms --output /tmp/proteomics-pyopenms-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

PyOpenMS provides Python bindings to the OpenMS library for computational mass
spectrometry, enabling analysis of proteomics and metabolomics data. Use it to
read/write MS file formats, process raw spectra, detect and quantify features,
identify peptides and proteins, and run end-to-end LC-MS/MS pipelines.

**This skill ships ready-to-run scripts in `scripts/`** covering the most common
high-level workflows. Prefer running a script over writing new code—each is a
parameterized CLI tool that handles loading, processing, and export. Drop into the
Python API (and the `references/`) only when no script fits.

## Installation

```bash
uv venv --python 3.13
uv pip install "pyopenms==3.6.0" pandas numpy matplotlib
```

Verify (note: `__version__` works, but the bundled binary prints a one-line
memory-status notice on import that is harmless):

```python
import pyopenms as ms
print(ms.__version__)  # 3.6.0
```

## Scripts (start here)

Run with `python scripts/<name>.py --help` for full options. Input formats differ by script; inspect its help. Commands below run from the skill
directory with the environment activated. Native regression tests use tiny synthetic
files; instrument-specific detection/search performance is not validated.

### Inspect & convert
| Script | What it does |
|--------|--------------|
| `inspect_ms_data.py` | Summarize any mzML/mzXML/featureXML/consensusXML/idXML (counts, RT/m/z ranges, TIC, metadata); optional per-spectrum CSV. |
| `convert_format.py` | Convert between mzML/mzXML/MGF with optional MS-level, RT, and intensity filtering. |
| `process_spectra.py` | Configurable signal-processing chain: smoothing (Gauss/SGolay), centroiding (PeakPickerHiRes), normalization, S/N and intensity thresholds. |

### Feature detection & quantification
| Script | What it does |
|--------|--------------|
| `detect_features_metabo.py` | Untargeted metabolomics feature finding: MassTraceDetection → ElutionPeakDetection → FeatureFindingMetabo. |
| `detect_features_centroided.py` | Peptide/centroided feature detection via FeatureFinderAlgorithmPicked. |
| `align_link_quantify.py` | Multi-sample pipeline: detect (or load) features → RT alignment → consensus linking → quant matrix CSV. |
| `consensus_to_matrix.py` | consensusXML → wide intensity matrix + metadata, with optional median/quantile normalization and long format. |

### Annotation
| Script | What it does |
|--------|--------------|
| `detect_adducts.py` | Group adducts/charge variants of the same neutral mass (MetaboliteFeatureDeconvolution). |
| `accurate_mass_search.py` | Annotate features against local formula/structure TSVs by accurate mass (AccurateMassSearchEngine → mzTab/CSV). |
| `export_gnps_sirius.py` | Export GNPS FBMN inputs (MGF + quant table) or a SIRIUS `.ms` file. |

### Identification
| Script | What it does |
|--------|--------------|
| `process_identifications.py` | Re-index against FASTA, estimate FDR/q-values, filter (FDR/length/best-per-spectrum), export idXML + CSV. |

### Chemistry
| Script | What it does |
|--------|--------------|
| `mass_calculator.py` | Monoisotopic/average mass, charged m/z, formula, and isotope pattern for peptides or empirical formulas. |
| `digest_protein.py` | In-silico protease digestion of FASTA/sequence → theoretical peptides with masses and m/z. |
| `theoretical_spectrum.py` | Generate annotated theoretical fragment spectra (b/y/a/c/x/z, losses) for a peptide. |

### Targeted & visualization
| Script | What it does |
|--------|--------------|
| `extract_chromatograms.py` | Build TIC/BPC and XIC traces for target m/z (CSV + optional plot). |
| `plot_ms_data.py` | Quick plots: single spectrum, TIC, 2D feature map, MS1 signal map. |

### Common script recipes

```bash
# Inspect a file
python scripts/inspect_ms_data.py sample.mzML --spectra-csv spectra.csv

# Untargeted metabolomics: features for one sample
python scripts/detect_features_metabo.py sample.mzML --out-csv features.csv

# Full multi-sample quantification study
python scripts/align_link_quantify.py s1.mzML s2.mzML s3.mzML --out-prefix study
python scripts/consensus_to_matrix.py study.consensusXML --out quant.csv --normalize median

# Peptide chemistry
python scripts/mass_calculator.py --peptide "PEPTIDEM(Oxidation)K" --charges 1 2 3 --isotopes 5
python scripts/digest_protein.py proteins.fasta --enzyme Trypsin --missed 2 --out peptides.csv

# Identification post-processing
python scripts/process_identifications.py search.idXML --fasta db.fasta --fdr 0.01 --out filtered.idXML --csv hits.csv
```

## Identification confidence

`--fdr` estimates top-hit PSM q-values from one comparable search run and rejects
missing labels, non-finite scores, mixed score types/directions, and absent target
or decoy top hits. It does not recalibrate existing q-values. Before using it, verify target/decoy annotations, score direction, and the search database used to generate the hits. The script applies `FalseDiscoveryRate` to peptide identifications; its threshold does not establish protein-level FDR. Report the tested unit (PSM, unique peptide, or protein), pooling/search settings, decoy strategy, and threshold explicitly. Protein inference and protein-level error control need their own validated workflow; do not label all inferred proteins “1% FDR” from the peptide-hit filter alone. See the [OpenMS FDR API](https://www.openms.org/documentation/html/classOpenMS_1_1FalseDiscoveryRate.html).

## Version 3.6.0 API and scientific checks

OpenMS 3.6.0 moved pyOpenMS to nanobind. The old documentation site's `latest`
page still identifies itself as 3.5.0dev; use installed `help()` and release source
when a signature disagrees. This skill's version 3.0 updates the binding calls and
changes the peptide detector option from `--mz-tol-ppm` to `--mz-tol-da`: its native
algorithm uses an absolute m/z tolerance, so conversion at an arbitrary m/z 400
was incorrect for the rest of the mass range.

- `MassTraceDetection.run(exp, 0)` returns traces; `ElutionPeakDetection.detectPeaks(traces)`
  returns split traces; `FeatureFindingMetabo.run(traces, features)` fills the map
  and returns a tuple. It no longer accepts a third chromatogram output list.
- `Param.keys()` returns strings. Use `PeptideIdentificationList` for mutable IDs;
  `IdXMLFile.load(path)` also supports returning `(proteins, peptides)` in 3.6.
- Feature tables use `rt`/`mz`; consensus tables use `get_intensity_df()` and
  `get_metadata_df()`. RT and chromatogram time are **seconds**; m/z is **Th**;
  neutral mass is **Da**. An OpenMS option named `Da` on an m/z window is absolute
  m/z tolerance. Record whether a ppm tolerance is a half-window (the XIC script
  uses `abs(observed-target) <= target*ppm/1e6`).
- Check `spec.getType()` against `SpectrumSettings.SpectrumType`; sorted m/z says
  nothing about centroid/profile status. Detectors require centroided MS1 and
  exclude MS2. Unknown type needs a justified `--assume-centroided`; smoothing or
  picking unknown type needs `--assume-profile`. Do not peak-pick centroid data.
- `process_spectra.py --ms-level` scopes every operation to that level and keeps
  chromatograms unchanged. Within-spectrum normalization changes quantitative
  signal and is usually inappropriate before label-free intensity comparison.
- Charge zero means unknown. The mass calculator's positive charge magnitudes
  assume protonation/deprotonation only; sodium, ammonium, multimers, isotope
  selection, and ion mobility need explicit treatment.
- Accurate-mass search uses **local TSV databases**, not a live HMDB endpoint.
  The tested 3.6.0 macOS wheel bundles both HMDB mapping and structure tables;
  inspect your installation and record database versions/checksums. Formula/adduct
  candidates are putative annotations, not confirmed structures or controlled FDR.
- Alignment failure stops linking unless explicitly overridden with
  `--allow-unaligned`. Assess residual RT errors, anchors and missingness. A
  consensus feature is not necessarily one compound; normalization and missing
  values require study-specific QC. Isobaric quantification is outside these CLIs.
- GNPS export requires MS2-to-feature annotations with `map_index` and
  `spectrum_index`; a plain MS1 consensus from `align_link_quantify.py` is insufficient.
  Exports do not run GNPS/SIRIUS, authenticate, submit data, or validate identities.

## Core data structures

- **MSExperiment** – collection of spectra and chromatograms
- **MSSpectrum / MSChromatogram** – a single spectrum / chromatographic trace
- **Feature / FeatureMap** – a detected LC-MS peak / collection of features
- **ConsensusMap** – features linked across samples (the quant table)
- **PeptideIdentification / ProteinIdentification** – search results
- **AASequence / EmpiricalFormula** – sequence and formula chemistry

**For details**: see `references/data_structures.md`.

## Parameter management

Most algorithms expose an OpenMS `Param` object:

```python
algo = ms.FeatureFindingMetabo()
p = algo.getDefaults()
for key in p.keys():
    print(key, "=", p.getValue(key), "|", p.getDescription(key))
p.setValue("charge_lower_bound", 1)
algo.setParameters(p)
```

## Export to pandas

```python
fm = ms.FeatureMap(); ms.FeatureXMLFile().load("features.featureXML", fm)
df = fm.get_df()             # columns include lowercase rt, mz, intensity, charge, quality

cm = ms.ConsensusMap(); ms.ConsensusXMLFile().load("study.consensusXML", cm)
intensities = cm.get_intensity_df()   # features x samples
metadata = cm.get_metadata_df()       # rt, mz, charge, quality, ...
```

## Integration with other tools

Pandas (DataFrames), NumPy (peak arrays), scikit-learn (ML), Matplotlib/Seaborn
(plots), and downstream tools via export: GNPS (FBMN), SIRIUS, and mzTab.

## Resources

- Release and wheel constraints: https://pypi.org/project/pyopenms/3.6.0/
- OpenMS 3.6 changes: https://openms.de/documentation/html/ChangeLog.html
- Python tutorials (check version banner): https://pyopenms.readthedocs.io/en/latest/
- Tested wheel source: https://github.com/OpenMS/OpenMS/tree/5d5cbff4053b281763a1a79bf69e81c27967cfdf
- OpenMS: https://www.openms.org
- GitHub: https://github.com/OpenMS/OpenMS

## References

- `references/file_io.md` – file format handling
- `references/signal_processing.md` – signal processing algorithms
- `references/feature_detection.md` – feature detection and linking
- `references/identification.md` – peptide and protein identification
- `references/metabolomics.md` – metabolomics-specific workflows
- `references/data_structures.md` – core objects and data structures


## Runtime notes

### Environment and dependencies

Requires CPython 3.11+ and pyOpenMS 3.6.0; pandas and NumPy for tables, Matplotlib for plots. Wheels support macOS 15+ arm64, Linux glibc 2.34+ x86-64/arm64, and Windows x86-64. Search-engine executables are separate.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "3.6.0"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/data_structures.md`](#resource-009dfea27aeef159)
- [`references/feature_detection.md`](#resource-7c80cfc6e01c9b4e)
- [`references/file_io.md`](#resource-932ff20c4087c00f)
- [`references/identification.md`](#resource-91322e227b6dff34)
- [`references/metabolomics.md`](#resource-09b87e32e2f9321d)
- [`references/signal_processing.md`](#resource-a47d000b27ab55be)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/accurate_mass_search.py`](#resource-1f265e61d537fc4c)
- [`scripts/align_link_quantify.py`](#resource-e1749baf236e0759)
- [`scripts/consensus_to_matrix.py`](#resource-5166ee1aaa0a0b1d)
- [`scripts/convert_format.py`](#resource-90f023c4cb2bc437)
- [`scripts/detect_adducts.py`](#resource-84a5e9fb89ad3289)
- [`scripts/detect_features_centroided.py`](#resource-0dac8e95b639efa5)
- [`scripts/detect_features_metabo.py`](#resource-3475ea93d1de5cbc)
- [`scripts/digest_protein.py`](#resource-0def20accc8a5460)
- [`scripts/export_gnps_sirius.py`](#resource-4b6f7651a811476f)
- [`scripts/extract_chromatograms.py`](#resource-9e7c68bfbc503e28)
- [`scripts/inspect_ms_data.py`](#resource-6a2656f28b30e74a)
- [`scripts/mass_calculator.py`](#resource-86c506f1e36b032f)
- [`scripts/plot_ms_data.py`](#resource-2c7b406c17b3d738)
- [`scripts/process_identifications.py`](#resource-5316f6e223514da5)
- [`scripts/process_spectra.py`](#resource-4f6ca51d223c6ab7)
- [`scripts/theoretical_spectrum.py`](#resource-bb1552626e56dc1d)

<a id="resource-009dfea27aeef159"></a>

### `references/data_structures.md`

<!-- embedded-resource: {"path":"references/data_structures.md","encoding":"utf-8","bytes":5450,"sha256":"898cf4948d54191a5d077acfad2f59ab56f0bcecb6a9adba9fe9a699cb88039b"} -->
````markdown
# Data structures (pyOpenMS 3.6.0)

## Spectra, chromatograms and copy semantics

```python
import pyopenms as ms
spec = ms.MSSpectrum()
spec.setRT(60.0)  # seconds, not minutes
spec.setMSLevel(1)
spec.setType(ms.SpectrumSettings.SpectrumType.CENTROID)
spec.set_peaks(([100.0, 200.0], [10.0, 20.0]))
exp = ms.MSExperiment()
exp.addSpectrum(spec)

copy = exp.getSpectrum(0)
copy.select([1])  # also filters associated peak arrays
exp.setSpectra([copy])  # explicit writeback
mz, intensity = exp[0].get_peaks()
assert list(mz) == [200.0]
```

`MSExperiment` stores spectra and chromatograms separately. `len(exp)` concerns
spectra; inspect `getNrChromatograms()` too. `getSpectrum()` and indexing return
copies in this binding; do not rely on iteration to mutate stored peaks.
`set_peaks()` changes the peak arrays but does not synchronize associated
float/integer/string arrays; prefer `select` for peak removal.

`MSChromatogram.get_peaks()` returns time in seconds and intensity. Precursor
metadata in a chromatogram is not proof of an analyte identity. MS2 precursor
m/z and charge come from `getPrecursors()`; the list may be empty or contain
multiple entries. Charge zero means unknown. Keep collision energy, isolation
windows, polarity and ion mobility metadata when they matter. Empty spectra and
traces need explicit handling before min/max/argmax operations.

`MSExperiment(exp)` makes a copy. Experiment metadata are available through
`getInstrument()`, `getSample()`, `getSourceFiles()`, and
`getExperimentalSettings()`. Preserve native IDs and source provenance when
rewriting files.

## Features and consensus

A `Feature` carries RT, m/z, intensity, charge, quality, hulls and optional
subordinates/identifications. Hull coordinates are `(RT seconds, m/z)`; use
`len(feature.getConvexHull().getHullPoints())`. Subordinates are algorithm-defined,
not invariably isotope peaks. Overall quality is not a calibrated probability.

```python
features = ms.FeatureMap()
f = ms.Feature()
f.setRT(60.0)
f.setMZ(200.0)
f.setIntensity(1000.0)
f.setCharge(1)
features.push_back(f)
features.setUniqueIds()
features.setPrimaryMSRunPath(["run.mzML"])
print(features.getPrimaryMSRunPath())  # list[str]
print(features.get_df()[["rt", "mz", "intensity", "charge"]])
```

`getUniqueId()` is an object identifier, not a count. `FeatureMap.size()` is the
number of features. Preserve source IDs when joining data. `ConsensusFeature`
contains handles with `getMapIndex()`, `getUniqueId()` and the original
feature coordinates/intensity. Absent handles mean missing observations.

`ConsensusMap.getColumnHeaders()` returns the map-index/sample mapping. Modify
it then call `setColumnHeaders(headers)` explicitly. `get_intensity_df()` and
`get_metadata_df()` are the focused exports; row identities/sample names must
be checked before joining. Positional concatenation avoids duplicate-index joins
but the output row number is not a persistent scientific identifier.

## Identification containers

Use `PeptideIdentificationList` with `push_back` for mutable peptide IDs.
`IdXMLFile.load(path)` returns proteins plus peptide IDs in 3.6; output-argument
loading also remains supported. A peptide ID has a search-run identifier, score
type/direction, optional RT/m/z, and hits. Hits have sequences, charge, score,
rank, protein evidence and metadata. Read `getScoreType()` and
`isHigherScoreBetter()`; do not assume scores or mass-error meta keys have a
universal meaning. `MS:1002252` is not a generic ppm-error key.

`ProteinIdentification` describes a search run and protein hits/groups, not one
protein. `getSearchParameters()` includes database, enzyme, modifications and
tolerance units. Use the identification reference for FDR semantics.

## Chemistry and parameters

```python
seq = ms.AASequence.fromString("PEPTIDEM(Oxidation)K")
print(seq.getMonoWeight(), seq.getAverageWeight(), seq.getFormula().toString())
formula = ms.EmpiricalFormula("C6H12O6")
print(formula.getMonoWeight())  # neutral mass in Da
pattern = formula.getIsotopeDistribution(ms.CoarseIsotopePatternGenerator(4))
print([(p.getMZ(), p.getIntensity()) for p in pattern.getContainer()])

algorithm = ms.FeatureFindingMetabo()
params = algorithm.getDefaults()
for key in params.keys():
    print(key, params.getValue(key), params.getDescription(key))
params.setValue("charge_lower_bound", 1)
algorithm.setParameters(params)
```

The neutral-formula isotope container uses mass coordinates; do not label them
charged m/z without applying the intended adduct/charge. Coarse isotope patterns
are theoretical natural-abundance models; labeling/enrichment needs its own
model. Mass and average mass are different quantities. Unknown/ambiguous sequence
residues or modifications need deliberate treatment rather than silently
substituting a standard residue.

In 3.6 `Param.keys()` returns strings and typed parameter values may be booleans.
String values `"true"`/`"false"` remain accepted for the bundled algorithms.
Use installed defaults and descriptions to establish allowed names and units;
setting an unused or misspelled parameter does not establish algorithm behavior.

Sources: [3.6 release changes](https://openms.de/documentation/html/ChangeLog.html),
[wheel metadata](https://pypi.org/project/pyopenms/3.6.0/), and native 3.6.0
object/round-trip checks. The examples above are covered by synthetic checks;
they do not validate real acquisition metadata or scientific inference.

````

<a id="resource-7c80cfc6e01c9b4e"></a>

### `references/feature_detection.md`

<!-- embedded-resource: {"path":"references/feature_detection.md","encoding":"utf-8","bytes":6089,"sha256":"80566fd1ca4f07773683cbdbcdd182986138a40a896c4441056357b614095bd0"} -->
````markdown
# Feature detection and linking (pyOpenMS 3.6.0)

## Inputs and tolerances

Both bundled detectors select centroided MS1, sort spectra by RT and peaks by
m/z, and preserve the original experiment. Profile data are rejected; unknown
type requires independently justified `--assume-centroided`. A sorted spectrum
is not necessarily centroided. DIA/ion mobility, polarity mixtures and real
instrument-specific feature performance need separate validation.

`detect_features_metabo.py` uses `mass_error_ppm`. The peptide detector uses
`mass_trace:mz_tolerance`, an **absolute m/z** tolerance, exposed as
`--mz-tol-da`. Do not substitute a ppm conversion at one arbitrary m/z. RT values
and widths are seconds; feature intensities depend on the generating algorithm,
so record whether integrated area, fitted area or apex intensity is represented.
Charge zero is unknown, and quality scores are algorithm-specific, not q-values.

## Metabolomics bindings

```python
import pyopenms as ms
# exp must already contain sorted centroided MS1 data.
mtd = ms.MassTraceDetection()
p = mtd.getDefaults()
p.setValue("mass_error_ppm", 10.0)
p.setValue("noise_threshold_int", 1000.0)
mtd.setParameters(p)
traces = mtd.run(exp, 0)  # 0 means no maximum trace count

epd = ms.ElutionPeakDetection()
p = epd.getDefaults()
p.setValue("width_filtering", "fixed")
epd.setParameters(p)
split_traces = epd.detectPeaks(traces)

ffm = ms.FeatureFindingMetabo()
p = ffm.getDefaults()
p.setValue("isotope_filtering_model", "metabolites (5% RMS)")
p.setValue("remove_single_traces", "true")
p.setValue("charge_lower_bound", 1)
p.setValue("charge_upper_bound", 3)
ffm.setParameters(p)
features = ms.FeatureMap()
ffm.run(split_traces, features)  # fills features; auxiliary outputs are returned
features.setUniqueIds()
ms.FeatureXMLFile().store("features.featureXML", features)
```

These are the 3.6 signatures. The older output-list calls to `run`/`detectPeaks`
raise `TypeError`. A synthetic 41-scan Gaussian isotope envelope yields one
feature and three mass traces in native regression tests; this confirms data
flow, not correct isotope grouping for every metabolite. Removing single traces
can discard valid low-abundance or unusual isotope signals. Select parameters
using pooled QC, blanks and known compounds rather than maximizing feature count.

## Peptide detector

```python
exp.sortSpectra(True)
exp.updateRanges()
algo = ms.FeatureFinderAlgorithmPicked()
p = algo.getDefaults()
p.setValue("mass_trace:mz_tolerance", 0.004)
p.setValue("isotopic_pattern:charge_low", 1)
p.setValue("isotopic_pattern:charge_high", 4)
features = ms.FeatureMap()
algo.run(exp, features, p, ms.FeatureMap())
features.setUniqueIds()
```

The synthetic native test produces a feature from a designed isotope envelope.
Peptide-like isotope distributions and chromatographic shape assumptions are
not general guarantees for metabolites. Inspect `getDefaults()` separately for
mass trace, isotope-pattern and seed tolerances; changing one does not set all.

## Align, then link

```bash
python scripts/align_link_quantify.py one.featureXML two.featureXML --rt-tol 20 --mz-tol 10 --mz-unit ppm --out-prefix study
python scripts/consensus_to_matrix.py study.consensusXML --out quant.csv --long quant_long.csv
```

File-dependent CLI templates: synthetic feature-map tests cover linking,
alignment selection, table metadata/intensities and median normalization. Choose
an informative reference map; the script selects the largest map. Alignment
failure stops processing unless explicitly overridden with `--allow-unaligned`.
Do not report an unaligned study as aligned. Verify landmarks, residual RT
errors, retention order, match density and extreme transformations.

`MapAlignmentAlgorithmPoseClustering.setReference(reference)` and
`align(sample, trafo)` fit the transform;
`MapAlignmentTransformer.transformRetentionTimes(sample, trafo, True)` applies
it. Save raw and aligned coordinates and the fitted transformations in a
production workflow. The bundled CLI currently exports final consensus/results,
not standalone transformation files.

`FeatureGroupingAlgorithmQT` takes a list of feature maps and output
`ConsensusMap`. `distance_RT:max_difference` is seconds;
`distance_MZ:max_difference` requires an explicit `ppm`/`Da` unit. Column headers
must match input map order and carry unique sample names. Linking by m/z and RT
does not identify a molecule; isobars and incorrect charge assignments can link.

## Quantification output

`ConsensusMap.get_intensity_df()` returns features by samples;
`get_metadata_df()` returns lowercase `rt`, `mz`, `charge`, `quality`, etc.
The scripts combine rows positionally and emit a `consensus_id` that is a
**table row index**, not the stable OpenMS unique feature ID. Keep the consensusXML
as the provenance artifact. Check unique sample filenames before analysis.
Missing handles are not measured zero abundance; inspect the exported missing
value convention and model missingness before imputation.

Median or quantile normalization assumes comparable distributions and can erase
true global differences. Use standards, dilution checks, technical QC, blank
signals and batch metadata to justify it. Within-scan TIC normalization is a
different operation. These scripts do not provide absolute concentration or
isobaric reporter-ion quantification.

## Inspect features and annotations

```python
for feature in features:
    print(feature.getRT(), feature.getMZ(), feature.getIntensity(), feature.getCharge())
    points = feature.getConvexHull().getHullPoints()
    print(len(points))  # not points.size()
```

Subordinates represent algorithm-specific hierarchy; do not assume every
subordinate is an isotope. `IDMapper` annotates features using existing IDs;
its presence does not replace identification confidence control.

Source: [OpenMS 3.6 release changes](https://openms.de/documentation/html/ChangeLog.html),
[feature tutorial](https://pyopenms.readthedocs.io/en/latest/user_guide/feature_detection.html)
(check its version banner), and installed 3.6.0 signatures/defaults.

````

<a id="resource-932ff20c4087c00f"></a>

### `references/file_io.md`

<!-- embedded-resource: {"path":"references/file_io.md","encoding":"utf-8","bytes":4030,"sha256":"8c96b33c68f594ce3f4d5a88dcb7e0a323acd77b6f445ad9bc7757c4f99fe877"} -->
````markdown
# File I/O (pyOpenMS 3.6.0)

The bundled scripts use local files; they do not fetch vendor data or databases.
Native tests cover tiny synthetic mzML, chromatogram, featureXML, consensusXML,
idXML, FASTA, MGF and local TSV examples. Instrument conversion, mzIdentML/pepXML,
TraML, and large-file throughput remain untested here.

## mzML and indexed access

```python
import pyopenms as ms
exp = ms.MSExperiment()
ms.MzMLFile().load("sample.mzML", exp)
print(exp.getNrSpectra(), exp.getNrChromatograms())
writer = ms.MzMLFile()
options = writer.getOptions()
options.setWriteIndex(True)
options.setCompression(True)
writer.setOptions(options)
writer.store("indexed.mzML", exp)

on_disk = ms.OnDiscMSExperiment()
if not on_disk.openFile("indexed.mzML"):
    raise ValueError("An indexed mzML is required")
for i in range(on_disk.getNrSpectra()):
    spec = on_disk.getSpectrum(i)
    # RT is seconds; get_peaks() yields m/z and intensity arrays.
```

`IndexedMzMLFileLoader.load(filename, on_disk)` is an alternative loader; it
requires an `OnDiscMSExperiment` output argument. The loader itself is not a
spectrum container. Preserve a known indexed input for lazy reading; converting
an unindexed input via `MSExperiment` first still loads the full input in memory.
`CachedmzML.store(path, exp)` and `CachedmzML.load(path, cached)` are available for
local binary caches, which require their paired metadata files and disk space.

## Format-specific I/O

```python
proteins, peptides = ms.IdXMLFile().load("search.idXML")
ms.IdXMLFile().store("copy.idXML", proteins, peptides)
# The output-argument form also works:
proteins = []
peptides = ms.PeptideIdentificationList()
ms.IdXMLFile().load("search.idXML", proteins, peptides)

features = ms.FeatureMap()
ms.FeatureXMLFile().load("features.featureXML", features)
consensus = ms.ConsensusMap()
ms.ConsensusXMLFile().load("study.consensusXML", consensus)
entries = []
ms.FASTAFile().load("database.fasta", entries)
```

For untested formats, inspect installed signatures before adapting:
`help(ms.MzIdentMLFile.load)`, `help(ms.PepXMLFile.load)`,
`help(ms.TraMLFile.load)`. pepXML is a general peptide-identification exchange
format, not an X! Tandem-only format. An `MSPFile.load` call requires a
`PeptideIdentificationList` and `MSExperiment` (or `AnnotatedMSRun`), not a list
of spectra.

## Metadata and loss

Use `exp.getInstrument()`, `exp.getSample()`, and `exp.getSourceFiles()` to inspect
provenance. `MSChromatogram.get_peaks()` gives time in seconds and intensity;
`getNativeID()` identifies stored traces, but a stored TIC need not be present
or equal to the sum of the MS1 peaks retained after conversion.

`convert_format.py` preserves experiment metadata when filtering spectra, and
retains synchronized peak arrays using `MSSpectrum.select(indices)`. Its RT and
intensity filters apply to spectra only. Chromatograms pass through unchanged
unless `--ms-level` is selected, when they are omitted.

MGF exports tandem spectra and loses much mzML metadata, chromatograms, and
other acquisition information; mzXML also cannot represent all mzML metadata.
Round-trip counts alone do not establish lossless conversion. Keep the original
file, conversion program/version/options, native IDs, charge/polarity, source
metadata, and calibration state. Native vendor-reader availability in OpenMS
3.6 does not establish that any particular vendor file works in this wheel.

## mzTab

Use the producing algorithm's populated `MzTab`/`MzTabM` with the corresponding
writer. A title plus empty rows is not a complete report. When changing a copied
metadata object, explicitly call `mztab.setMetaData(metadata)` before storing.
Retain candidate multiplicity, adduct assumptions and database provenance.

Source: [OpenMS release changes](https://openms.de/documentation/html/ChangeLog.html)
and installed pyOpenMS 3.6.0 binding signatures; the older
[mzML tutorial](https://pyopenms.readthedocs.io/en/latest/user_guide/mzml_files.html)
may show different output-argument conventions.

````

<a id="resource-91322e227b6dff34"></a>

### `references/identification.md`

<!-- embedded-resource: {"path":"references/identification.md","encoding":"utf-8","bytes":5532,"sha256":"ae9f80bf5492162c11f7134dcd307a08fa88a6561ce50aa9630ae7e0e32a8e7d"} -->
````markdown
# Identification and confidence (pyOpenMS 3.6.0)

## Search engines and provenance

OpenMS TOPP adapters and their engine executables are separate from the Python
wheel. Use a supported installed adapter's `--help` and versioned parameter file;
do not invent `ms.CometAdapter` or assume a search engine is bundled. This skill
postprocesses precomputed idXML. Comet, Mascot, MSGF+, X! Tandem and MSFragger
searches, rescoring, protein inference accuracy and proprietary engines were not
executed in this audit.

Record raw data/conversion, target+decoy FASTA checksum and decoy strategy,
enzyme/specificity/missed cleavages, fixed versus variable modifications,
precursor/fragment tolerance values **and units**, charge/isotope hypotheses,
search-engine version and rescoring. `SearchParameters` records settings; merely
setting it does not run a database search. Use `digestion_enzyme`,
`fixed_modifications`, `variable_modifications`, `precursor_mass_tolerance`,
`precursor_mass_tolerance_ppm`, `fragment_mass_tolerance` and
`fragment_mass_tolerance_ppm`, not invented `enzyme`/`modifications` attributes.

## Local idXML processing

```python
import pyopenms as ms
proteins, peptides = ms.IdXMLFile().load("search.idXML")
for pid in peptides:
    print(pid.getIdentifier(), pid.getScoreType(), pid.isHigherScoreBetter())
    for hit in pid.getHits():
        print(hit.getSequence().toString(), hit.getCharge(), hit.getScore())
        if hit.metaValueExists("target_decoy"):
            print(hit.getMetaValue("target_decoy"))
ms.IdXMLFile().store("copy.idXML", proteins, peptides)
```

`PeptideIdentificationList` is the mutable ID container; protein runs remain a
Python list. In 3.6, string accessors return `str`; do not blindly `.decode()`.
`getIdentifier()` links peptide IDs to a protein/search run; it is not the engine
name. Read `getScoreType()` and `isHigherScoreBetter()` rather than inferring
score meaning from filenames or a substring such as Comet.

```bash
python scripts/process_identifications.py search.idXML --fasta target_decoy.fasta --decoy-prefix DECOY_ --fdr 0.01 --out filtered.idXML --csv hits.csv
```

This file-dependent recipe was exercised on a tiny constructed target/decoy
FASTA and idXML, not a real search. Re-index using exactly the database used for
searching. The prefix is configurable; the CLI uses prefix matching, not suffix
matching. `PeptideIndexing.run` returns status plus updated output containers;
non-success status is an error. Missing decoys are an error, not a warning.

## FDR assumptions

`filter_psm_qvalues` checks finite original scores, valid target/decoy annotations,
one search run/score type/direction, and both target and decoy **top** hits. This
prevents the native no-decoy behavior from producing misleading zero q-values.
`FalseDiscoveryRate` sorts and retains the first hit by default, estimates q-values,
removes decoys by default, sets score type `q-value` and lower-is-better, and puts
the q-value in **`hit.getScore()`**. It is not generally a `q-value` meta-value.
The helper explicitly sets `no_qvalues=false`, `use_all_hits=false`, and
`add_decoy_peptides=false`; record all other defaults with the result.

A 1% PSM threshold is neither a per-hit probability nor 1% protein FDR. Unique
peptide, protein and protein-group error control are separate. Tiny fixtures test
API behavior and safeguards only; they cannot establish statistical calibration.
Do not repeatedly estimate FDR from already transformed scores. Post-FDR length
filters change the reported population and do not establish an independently
controlled subgroup FDR. Mixed runs require an explicit pooling/stratification
plan rather than silently accepting incomparable scores.

## Feature annotation and protein inference

`IDMapper.annotate(feature_map, peptides, proteins)` maps IDs onto features using
m/z/RT tolerances, charge and hull assumptions; it does not infer proteins.
`BasicProteinInferenceAlgorithm.run(peptides, proteins)` aggregates evidence and
returns updated protein runs in 3.6. Protein hits are not a protein group simply
because multiple hits occur in one run. Inspect `getProteinGroups()` and
`getIndistinguishableProteins()` where appropriate and perform separately
validated protein/group-level confidence estimation. This workflow is
illustrative here, not a validated protein-inference pipeline.

## Chemistry

The bundled digestion, mass and theoretical-spectrum scripts have synthetic
native regression tests. The spectrum generator requires an `MSSpectrum`, not a
Python list:

```python
seq = ms.AASequence.fromString("PEPTIDEM(Oxidation)K")
fragments = ms.MSSpectrum()
ms.TheoreticalSpectrumGenerator().getSpectrum(fragments, seq, 1, 2)
```

Fragment charge bounds are positive magnitudes; sequence modifications alter
mass. Theoretical intensities do not predict instrument spectra. An arbitrary
similarity cutoff such as 0.7 is not validated spectral-library identification.
Decoy construction also needs deliberate enzyme/modification/duplicate handling;
`DecoyGenerator.reverseProtein` accepts an `AASequence`, not a `FASTAEntry`.

Sources: [FDR release implementation](https://github.com/OpenMS/OpenMS/blob/5d5cbff4053b281763a1a79bf69e81c27967cfdf/src/openms/source/ANALYSIS/ID/FalseDiscoveryRate.cpp),
[OpenMS FDR API](https://openms.de/documentation/classOpenMS_1_1FalseDiscoveryRate.html)
and installed 3.6.0 binding signatures. Use the implementation to resolve stale or
internally inconsistent formula descriptions in generated API documentation.

````

<a id="resource-09b87e32e2f9321d"></a>

### `references/metabolomics.md`

<!-- embedded-resource: {"path":"references/metabolomics.md","encoding":"utf-8","bytes":6179,"sha256":"f5dba9fcc5fa0f69ab472b59719e050f5839cd2c7061e2240da5477ef2ae4cb9"} -->
````markdown
# Metabolomics (pyOpenMS 3.6.0)

## Workflow and inference limits

1. Inspect conversion, polarity, charge, isotope selection and centroid metadata.
2. Use `detect_features_metabo.py` on centroided MS1. Tune ppm/noise/width/isotope
   assumptions against QC and blanks; retain raw signals and parameters.
3. Align/link comparable runs with `align_link_quantify.py`, then export
   `consensus_to_matrix.py`. Check RT residuals and sample-map identities.
4. Optionally group adduct families and annotate accurate-mass candidates.
5. Assess blank/QC/batch effects and missingness before statistical comparison.
6. Confirm structural claims with orthogonal evidence (MS/MS, standards and RT).

One detected feature, one adduct family, and one metabolite are different units.
A mass match alone does not resolve structural isomers. The native checks use
synthetic spectra, adduct pairs and a one-compound local database, not real
metabolomics samples or an authenticated external service.

## Adduct deconvolution

```bash
python scripts/detect_adducts.py features.featureXML --out-features adducts.featureXML --out-consensus groups.consensusXML
python scripts/detect_adducts.py negative.featureXML --negative
```

`MetaboliteFeatureDeconvolution.compute(input_map, output_map, groups, edges)`
uses `potential_adducts` entries such as `H:+:0.4`, `Na:+:0.25`, or
`H-2O-1:0:0.05`. Syntax is `Elements:Charge:Probability`; signs encode charge,
negative element counts encode losses. This differs from AccurateMassSearch's
`M+H;1+` syntax. Do not require probabilities of compoundable adduct/loss entries
to sum to one. Set `negative_mode` for negative ions and choose plausible adducts
for the solvent, sample and instrument. The CLI charge limits are positive
magnitudes; in negative mode it passes signed bounds `-max` through `-min` to
the native algorithm as well as setting `negative_mode`.

Inspect `dc_charge_adducts` when present and the group/edge maps. Do not assume
invented generic `adduct`/`neutral_mass` meta keys exist. Group membership is an
inference dependent on tolerance, coelution, charge and plausible ion chemistry.

## Accurate-mass search: local database contract

`AccurateMassSearchEngine` reads local tables; there is no REST endpoint,
authentication or pagination. The tested macOS 3.6.0 wheel includes
`CHEMISTRY/HMDBMappingFile.tsv` and `CHEMISTRY/HMDB2StructMapping.tsv`. Locate them
with `ms.File.getOpenMSDataPath()`, inspect headers and preserve checksums; bundled
data are a snapshot, not a promise of current HMDB completeness or licensing for
redistribution. The CLI accepts explicit database files and resolves relative
paths against the working directory.

Mapping TSV format:

```text
database_name	Example
database_version	1
180.0633903828	C6H12O6	EXAMPLE_GLUCOSE
```

Structure TSV has exactly four tab-separated columns and no header:
identifier, name, SMILES, InChI. Identifiers must match the mapping file; provide
real strings or `null` where appropriate. A mass value of zero asks OpenMS to
calculate it from the formula. Preserve version metadata and multiple candidate
rows; do not combine unrelated versions of mapping and structure files.

```bash
python scripts/accurate_mass_search.py features.featureXML --ppm 5 --db-mapping compounds.tsv --db-struct structures.tsv --out-mztab candidates.mzTab --csv candidates.csv
```

The bundled adduct files use patterns like `M+H;1+` and `M-H;1-`. Tolerance is a
window around observed m/z, with `mass_error_unit=ppm` or `Da`. Neutral mass,
observed m/z, theoretical adduct m/z and their error must remain distinct. A
proton-only custom formula `M = mz - proton_mass` is valid only for `[M+H]+`.
`AccurateMassSearchEngine.run` accepts `FeatureMap` or `ConsensusMap` with `MzTab`;
`FeatureMap` also supports `MzTabM`. This script writes legacy mzTab and extracts
its small-molecule table without claiming identification-level FDR.

## GNPS and SIRIUS export

`GNPSMGFFile.store(consensus_path, list_of_mzml_paths, output_mgf)` requires
feature MS2 annotations carrying **`map_index` and `spectrum_index`**, with
matching identification-run identifiers preserved by consensusXML I/O. Supply
indexed mzML in the same map order; indices must still point to original MS2
spectra. RT alignment/filtering/reordering can invalidate an index relationship.
The plain MS1 consensus produced by the bundled linker lacks these annotations.
Annotate MS2-to-feature links using a validated feature mapping workflow first;
the exporter rejects a consensus with no such links.

`SiriusExportAlgorithm.run([mzml_path], [featurexml_path], out_ms, out_info)`
uses lists of **strings**, not encoded bytes. FeatureXML is optional. Source-file
format and native-spectrum-ID metadata can be required; do not fabricate them
for instrument data. Export creation does not validate the downstream SIRIUS
version, formulas/structures, credentials, or a GNPS job submission. No external
GNPS/SIRIUS service or engine is invoked by these scripts.

## Study QC

Use explicit sample metadata for blanks, pooled QC, standards and biological
replicates; do not infer groups from filename substrings. Choose replicate
numbers through study design/power analysis, not a universal minimum. Quantile
normalization and half-minimum imputation are assumptions, not safe defaults.
QC CV needs enough nonmissing replicate measurements and a positive mean;
blank ratios require a justified detection floor, not an arbitrary added 1.
The sum of detected feature intensities is a feature-total abundance statistic,
not the instrument's TIC. Evaluate trends with injection order and preserve
missing values separately from measured zeros.

Sources: [AccurateMassSearch release implementation](https://github.com/OpenMS/OpenMS/blob/5d5cbff4053b281763a1a79bf69e81c27967cfdf/src/openms/source/ANALYSIS/ID/AccurateMassSearchEngine.cpp),
[GNPS exporter source](https://github.com/OpenMS/OpenMS/blob/5d5cbff4053b281763a1a79bf69e81c27967cfdf/src/openms/source/FORMAT/GNPSMGFFile.cpp),
[SIRIUS exporter source](https://github.com/OpenMS/OpenMS/blob/5d5cbff4053b281763a1a79bf69e81c27967cfdf/src/openms/source/ANALYSIS/ID/SiriusExportAlgorithm.cpp).

````

<a id="resource-a47d000b27ab55be"></a>

### `references/signal_processing.md`

<!-- embedded-resource: {"path":"references/signal_processing.md","encoding":"utf-8","bytes":5800,"sha256":"1e2581f7012b1dd4cc2b41207074692b30f15fa5ae894d2ff19e31176654608c"} -->
````markdown
# Signal processing (pyOpenMS 3.6.0)

## Decide what the signal represents

Use `spec.getType()` and acquisition/conversion provenance. Its enum is
`ms.SpectrumSettings.SpectrumType.PROFILE`, `CENTROID`, or `UNKNOWN`.
`isSorted()` tests m/z ordering only. `getType(True)` can estimate type from the
signal when metadata is insufficient, but an estimate is not acquisition proof.

`process_spectra.py` applies smoothing, picking, normalization, S/N filtering,
then intensity thresholding to selected MS levels; chromatograms pass through.
It rejects centroid spectra for smoothing/picking and requires
`--assume-profile` for independently verified unknown-type spectra.
The native tests check a synthetic Gaussian profile, selected-level isolation,
metadata/peak-array retention and writeback of filtered spectra.

```bash
python scripts/process_spectra.py profile.mzML picked.mzML --ms-level 1 --pick
python scripts/process_spectra.py spectra.mzML scaled.mzML --ms-level 2 --normalize to_one --threshold 0.01
```

These are file-dependent templates. Parameters need representative instrument
QC; smoothing can distort narrow peaks. `PeakPickerHiRes` is for well sampled
high-resolution profile peaks. Do not repeatedly centroid already picked data.

## API patterns

```python
import pyopenms as ms
import numpy as np
spec = ms.MSSpectrum()
spec.setType(ms.SpectrumSettings.SpectrumType.PROFILE)
mz = np.linspace(499.9, 500.1, 101)
spec.set_peaks((mz, 1000 * np.exp(-0.5 * ((mz - 500) / 0.01) ** 2)))
spec.sortByPosition()
picker = ms.PeakPickerHiRes()
picked = ms.MSSpectrum()
picker.pick(spec, picked)
assert len(picked) == 1
assert abs(picked[0].getMZ() - 500) < 0.001
```

`GaussFilter.filter(spec)` uses `gaussian_width` in m/z units for a
spectrum; `use_ppm_tolerance` selects `ppm_tolerance` instead. Chromatogram
widths use seconds. The 3.6 `filterSpectrum` compatibility alias is broken for these two smoothers;
use their native `filter(spec)` method. `SavitzkyGolayFilter` uses a point-count `frame_length` and
`polynomial_order`; validate sampling regularity and window size.
`PeakPickerIterative` has `signal_to_noise_`, `peak_width`, and
`nr_iterations_` parameters; this alternative was signature/parameter checked,
not benchmarked on low-resolution instrument data.

Normalization (`Normalizer.filterSpectrum`) supports `to_one` and `to_TIC`.
Thresholds afterwards are on normalized intensities; a threshold of 10 after
unit-TIC normalization removes all nonnegative peaks. Within-scan normalization
usually destroys the abundance information needed for label-free quantification.

For filtering, use `spec.select(indices)` to keep float/integer/string data
arrays synchronized. `set_peaks()` alone does not filter associated arrays.
Spectra read with `getSpectrum`, indexing or iteration may be copies: explicitly
replace the full spectrum list with `exp.setSpectra(processed)`.

## Other algorithms and alignment

`ThresholdMower`, `WindowMower`, `NLargest`, and `MorphologicalFilter` expose
parameters through `getParameters()`; inspect their installed `filterSpectrum`
signatures before use. Their particular noise/baseline assumptions are not
validated by a successful call. For `SpectraMerger`, block-wise merging uses
`block_method:*` options; setting `average_gaussian:*` while calling
`mergeSpectraBlockWise` does not configure Gaussian averaging.

`Deisotoper.deisotopeAndSingleCharge` acts on a sorted centroided spectrum;
record tolerance units, charge range, isotope count, and whether intensity is
summed or masses are converted to singly charged ions. This is not calibration.
For feature deconvolution use a `FeatureMap` and `FeatureDeconvolution.compute`
with output map/groups/edges; there is no `potential_charge_states` parameter.

For RT alignment, call `aligner.setReference(reference_map)`,
`aligner.align(sample_map, trafo)`, then
`MapAlignmentTransformer().transformRetentionTimes(sample_map, trafo, True)`.
See the feature reference and bundled alignment script. Retention alignment
does not correct mass errors.

## Calibration: verified signature, illustrative workflow

`InternalCalibration.calibrate(exp, reference_masses)` is not a valid API.
First collect calibrants using `fillCalibrants`, then fit/apply a model. The
following is a template requiring independently established ion m/z values and
a representative run; it was not validated on instrument data:

```python
calibration = ms.InternalCalibration()
locks = [ms.InternalCalibration_LockMass(500.0, 1, 1),
         ms.InternalCalibration_LockMass(1000.0, 1, 1)]
found, failed = calibration.fillCalibrants(exp, locks, 20.0, False, False, False)
if found < 2:
    raise ValueError("Insufficient calibrants; do not fit")
ok = calibration.calibrate(exp, [1], ms.MZTrafoModel.MODELTYPE.LINEAR,
                           -1.0, False, 5.0, 5.0)
if not ok:
    raise ValueError("Calibration residual criteria failed")
```

Lock masses include adducts and require correct MS level and charge. Two points
are merely a minimal algebraic requirement for a line; use adequate mass/RT
coverage, independent validation ions, outlier diagnostics, isotope checks and
before/after ppm residuals. Do not calibrate on unverified accurate-mass database
candidates and then use the reduced error as independent identification evidence.
Negative `rt_chunk` selects one global model; positive windows are seconds.
R is needed only for requested calibration plot output, not this no-plot template.

Sources: [InternalCalibration release source](https://github.com/OpenMS/OpenMS/blob/5d5cbff4053b281763a1a79bf69e81c27967cfdf/src/openms/include/OpenMS/PROCESSING/CALIBRATION/InternalCalibration.h),
[OpenMS changes](https://openms.de/documentation/html/ChangeLog.html), and installed
3.6.0 binding docstrings/defaults.

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":1033,"sha256":"a19f12a4a00203c63dc7946e6194e0f2a407f3244e49c7690357e87b190b0dab"} -->
````python
"""Input checks shared by the two centroided feature detectors."""
import pyopenms as ms


def centroided_ms1(exp, assume_centroided=False):
    """Copy only MS1 scans, require centroid metadata, and sort RT/m/z."""
    selected = []
    for spec in exp:
        if spec.getMSLevel() != 1:
            continue
        kind = spec.getType()
        if kind == ms.SpectrumSettings.SpectrumType.PROFILE:
            raise ValueError("Feature detection requires centroided MS1; peak-pick profile data first.")
        if kind == ms.SpectrumSettings.SpectrumType.UNKNOWN and not assume_centroided:
            raise ValueError("MS1 spectrum type is unknown; verify acquisition/conversion and use --assume-centroided only when justified.")
        selected.append(spec)
    if not selected:
        raise ValueError("No MS1 spectra available for feature detection.")
    result = ms.MSExperiment(exp)
    result.setSpectra(selected)
    result.setChromatograms([])
    result.sortSpectra(True)
    result.updateRanges()
    return result

````

<a id="resource-1f265e61d537fc4c"></a>

### `scripts/accurate_mass_search.py`

<!-- embedded-resource: {"path":"scripts/accurate_mass_search.py","encoding":"utf-8","bytes":3812,"sha256":"5bea121e79027b1b6b46ca90d58f98d24293fe90b54e35e5430c726d62a603a1"} -->
````python
#!/usr/bin/env python3
"""
Accurate Mass Search (Metabolite Annotation)

Annotate detected features with putative metabolite identities by matching
accurate masses against the bundled HMDB databases using AccurateMassSearchEngine.
Outputs an annotated mzTab and a flat CSV of hits. By default uses the HMDB
mapping/structure files shipped with pyOpenMS.

Usage:
    python accurate_mass_search.py features.featureXML --out-mztab hits.mzTab
    python accurate_mass_search.py features.featureXML --negative --ppm 5 --csv hits.csv
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Accurate-mass metabolite annotation.")
    parser.add_argument("input", help="Input featureXML (or consensusXML)")
    parser.add_argument("--out-mztab", help="Output mzTab file")
    parser.add_argument("--csv", help="Output CSV of annotation hits")
    parser.add_argument("--negative", action="store_true", help="Negative ionization mode")
    parser.add_argument("--ppm", type=float, default=5.0, help="Mass error tolerance in ppm (default 5)")
    parser.add_argument("--db-mapping", help="Custom HMDB mapping TSV (default: bundled)")
    parser.add_argument("--db-struct", help="Custom HMDB structure TSV (default: bundled)")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}")
        sys.exit(1)

    is_consensus = args.input.lower().endswith(".consensusxml")
    if is_consensus:
        fmap = ms.ConsensusMap()
        ms.ConsensusXMLFile().load(args.input, fmap)
    else:
        fmap = ms.FeatureMap()
        ms.FeatureXMLFile().load(args.input, fmap)
    print(f"Loaded {fmap.size()} features")

    if args.ppm <= 0:
        parser.error("--ppm must be positive")
    for supplied in (args.db_mapping, args.db_struct):
        if supplied and not os.path.isfile(supplied):
            parser.error(f"database file not found: {supplied}")

    engine = ms.AccurateMassSearchEngine()
    p = engine.getDefaults()
    p.setValue("mass_error_value", args.ppm)
    p.setValue("mass_error_unit", "ppm")
    p.setValue("ionization_mode", "negative" if args.negative else "positive")
    if args.db_mapping:
        p.setValue("db:mapping", [os.path.abspath(args.db_mapping)])
    if args.db_struct:
        p.setValue("db:struct", [os.path.abspath(args.db_struct)])
    engine.setParameters(p)
    engine.init()

    mztab = ms.MzTab()
    if is_consensus:
        engine.run(fmap, mztab)
    else:
        engine.run(fmap, mztab)

    out_mztab = args.out_mztab or os.path.splitext(args.input)[0] + ".mzTab"
    ms.MzTabFile().store(out_mztab, mztab)
    print(f"Wrote {out_mztab}")

    if args.csv:
        # mzTab small-molecule section -> CSV via pandas
        import pandas as pd
        try:
            sm = mztab.getSmallMoleculeSectionRows()
            print(f"Small-molecule annotation rows: {len(sm)}")
        except Exception:
            pass
        # Re-read the mzTab text for a robust flat dump of the SML table
        rows = []
        with open(out_mztab) as fh:
            header = None
            for line in fh:
                if line.startswith("SMH"):
                    header = line.rstrip("\n").split("\t")
                elif line.startswith("SML") and header:
                    rows.append(dict(zip(header, line.rstrip("\n").split("\t"))))
        if rows:
            pd.DataFrame(rows).to_csv(args.csv, index=False)
            print(f"Wrote {args.csv} ({len(rows)} annotation rows)")
        else:
            print("No small-molecule annotations to write.")


if __name__ == "__main__":
    main()

````

<a id="resource-e1749baf236e0759"></a>

### `scripts/align_link_quantify.py`

<!-- embedded-resource: {"path":"scripts/align_link_quantify.py","encoding":"utf-8","bytes":6050,"sha256":"94ce533b27f27aecdb4300ae994fe2f168d50726cb76aa36ad7f2a9649f3677a"} -->
````python
#!/usr/bin/env python3
"""
Multi-Sample Align, Link, and Quantify

End-to-end untargeted quantification across multiple LC-MS samples:

    1. Detect features in each mzML (FeatureFindingMetabo)   [or load .featureXML]
    2. Align retention times (MapAlignmentAlgorithmPoseClustering)
    3. Link features into a consensus map (FeatureGroupingAlgorithmQT)
    4. Export consensusXML + a wide quantification matrix (CSV)

Accepts either mzML files (features detected here) or pre-computed .featureXML files.

Usage:
    python align_link_quantify.py s1.mzML s2.mzML s3.mzML --out-prefix study
    python align_link_quantify.py *.featureXML --out-prefix study --rt-tol 20 --mz-tol 10
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)

# Reuse the metabolomics detector if available alongside this script
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from detect_features_metabo import detect_features
except ImportError:
    detect_features = None


def load_or_detect(path, ppm, noise, assume_centroided=False):
    if path.lower().endswith(".featurexml"):
        fm = ms.FeatureMap()
        ms.FeatureXMLFile().load(path, fm)
        return fm
    exp = ms.MSExperiment()
    ms.FileHandler().loadExperiment(path, exp)
    if detect_features is None:
        raise RuntimeError("detect_features_metabo.py not importable; pass .featureXML inputs instead.")
    fm, _ = detect_features(exp, ppm=ppm, noise=noise, assume_centroided=assume_centroided)
    fm.setPrimaryMSRunPath([os.path.abspath(path)])
    return fm


def align(feature_maps, allow_unaligned=False):
    """Align all maps to the one with the most features (in place)."""
    ref_idx = max(range(len(feature_maps)), key=lambda i: feature_maps[i].size())
    aligner = ms.MapAlignmentAlgorithmPoseClustering()
    aligner.setReference(feature_maps[ref_idx])
    transformer = ms.MapAlignmentTransformer()
    for i, fm in enumerate(feature_maps):
        if i == ref_idx:
            continue
        trafo = ms.TransformationDescription()
        try:
            aligner.align(fm, trafo)
            transformer.transformRetentionTimes(fm, trafo, True)
        except Exception as e:
            if not allow_unaligned:
                raise RuntimeError(f"Alignment failed for map {i}; inspect anchors/tolerances before linking") from e
            print(f"  warning: map {i} remains unaligned: {e}")
    return ref_idx


def link(feature_maps, filenames, rt_tol, mz_tol, mz_unit):
    if len(filenames) != len(set(filenames)):
        raise ValueError("Sample filenames must be unique for consensus export")
    grouper = ms.FeatureGroupingAlgorithmQT()
    p = grouper.getParameters()
    p.setValue("distance_RT:max_difference", float(rt_tol))
    p.setValue("distance_MZ:max_difference", float(mz_tol))
    p.setValue("distance_MZ:unit", mz_unit)
    grouper.setParameters(p)

    consensus = ms.ConsensusMap()
    headers = consensus.getColumnHeaders()
    for i, fm in enumerate(feature_maps):
        h = ms.ColumnHeader()
        h.filename = filenames[i]
        h.size = fm.size()
        h.unique_id = fm.getUniqueId()
        headers[i] = h
    consensus.setColumnHeaders(headers)
    grouper.group(feature_maps, consensus)
    consensus.setUniqueIds()
    return consensus


def main():
    parser = argparse.ArgumentParser(description="Align, link, and quantify across samples.")
    parser.add_argument("inputs", nargs="+", help="mzML and/or featureXML files (2+)")
    parser.add_argument("--out-prefix", default="consensus", help="Output file prefix")
    parser.add_argument("--rt-tol", type=float, default=20.0, help="Max RT difference for linking (s)")
    parser.add_argument("--mz-tol", type=float, default=10.0, help="Max m/z difference for linking")
    parser.add_argument("--mz-unit", choices=["ppm", "Da"], default="ppm", help="m/z unit (default ppm)")
    parser.add_argument("--ppm", type=float, default=10.0, help="ppm for feature detection (mzML inputs)")
    parser.add_argument("--noise", type=float, default=1000.0, help="Noise threshold for detection")
    parser.add_argument("--assume-centroided", action="store_true", help="Accept unknown MS1 type after verification")
    parser.add_argument("--allow-unaligned", action="store_true", help="Explicitly continue if RT alignment fails")
    args = parser.parse_args()

    if len(args.inputs) < 2:
        print("Error: provide at least 2 input files.")
        sys.exit(1)

    feature_maps = []
    for path in args.inputs:
        if not os.path.exists(path):
            print(f"Error: file not found: {path}")
            sys.exit(1)
        print(f"Processing {path}...")
        fm = load_or_detect(path, args.ppm, args.noise, args.assume_centroided)
        fm.setUniqueIds()
        print(f"  {fm.size()} features")
        feature_maps.append(fm)

    print("Aligning retention times...")
    ref_idx = align(feature_maps, args.allow_unaligned)
    print(f"  reference map: {args.inputs[ref_idx]}")

    print("Linking features...")
    consensus = link(feature_maps, args.inputs, args.rt_tol, args.mz_tol, args.mz_unit)
    print(f"  {consensus.size()} consensus features")

    out_cxml = f"{args.out_prefix}.consensusXML"
    ms.ConsensusXMLFile().store(out_cxml, consensus)
    print(f"Wrote {out_cxml}")

    # Quantification matrix: rows = consensus features, columns = samples.
    # Concatenate positionally (index may be non-unique on degenerate maps).
    import pandas as pd
    intensity_df = consensus.get_intensity_df().reset_index(drop=True)
    meta_df = consensus.get_metadata_df().reset_index(drop=True)
    matrix = pd.concat([meta_df, intensity_df], axis=1)
    out_csv = f"{args.out_prefix}_quant_matrix.csv"
    matrix.to_csv(out_csv, index_label="consensus_id")
    print(f"Wrote {out_csv} ({matrix.shape[0]} features x {intensity_df.shape[1]} samples)")


if __name__ == "__main__":
    main()

````

<a id="resource-5166ee1aaa0a0b1d"></a>

### `scripts/consensus_to_matrix.py`

<!-- embedded-resource: {"path":"scripts/consensus_to_matrix.py","encoding":"utf-8","bytes":2775,"sha256":"783941b652c51d9f68e64b65fff9c4d186bc0ef0936f8cfa799663c0332eb731"} -->
````python
#!/usr/bin/env python3
"""
Consensus Map to Quantification Matrix

Convert a consensusXML into analysis-ready tables: a wide intensity matrix
(consensus features x samples) joined with feature metadata (RT, m/z, charge,
quality), plus an optional long/tidy format. Optionally normalize intensities
across samples (median or quantile).

Usage:
    python consensus_to_matrix.py study.consensusXML --out quant.csv
    python consensus_to_matrix.py study.consensusXML --out quant.csv --normalize median
    python consensus_to_matrix.py study.consensusXML --out quant.csv --long long.csv
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Export a consensusXML to a quant matrix CSV.")
    parser.add_argument("input", help="Input consensusXML")
    parser.add_argument("--out", required=True, help="Output wide-matrix CSV")
    parser.add_argument("--long", help="Also write a tidy/long-format CSV")
    parser.add_argument("--normalize", choices=["median", "quantile", "none"], default="none",
                        help="Cross-sample intensity normalization (default none)")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}")
        sys.exit(1)

    cm = ms.ConsensusMap()
    ms.ConsensusXMLFile().load(args.input, cm)
    print(f"Loaded {cm.size()} consensus features, {len(cm.getColumnHeaders())} samples")

    if args.normalize == "median":
        ms.ConsensusMapNormalizerAlgorithmMedian().normalizeMaps(
            cm, ms.NormalizationMethod.NM_SCALE, "", "")
        print("Applied median normalization")
    elif args.normalize == "quantile":
        ms.ConsensusMapNormalizerAlgorithmQuantile().normalizeMaps(cm)
        print("Applied quantile normalization")

    import pandas as pd
    # Ensure unique row identity; consensus ids may be 0/duplicated on some maps.
    cm.setUniqueIds()
    intensity_df = cm.get_intensity_df().reset_index(drop=True)
    meta_df = cm.get_metadata_df().reset_index(drop=True)
    matrix = pd.concat([meta_df, intensity_df], axis=1)
    matrix.to_csv(args.out, index_label="consensus_id")
    print(f"Wrote {args.out} ({matrix.shape[0]} features x {intensity_df.shape[1]} samples)")

    if args.long:
        long_df = intensity_df.copy()
        long_df.insert(0, "consensus_id", range(len(long_df)))
        long_df = long_df.melt(id_vars="consensus_id", var_name="sample", value_name="intensity")
        long_df.to_csv(args.long, index=False)
        print(f"Wrote {args.long} ({len(long_df)} rows)")


if __name__ == "__main__":
    main()

````

<a id="resource-90f023c4cb2bc437"></a>

### `scripts/convert_format.py`

<!-- embedded-resource: {"path":"scripts/convert_format.py","encoding":"utf-8","bytes":3373,"sha256":"3947c6e4c2d0f0c31ad907f53ec764e1c215449e7f01562ca621879b8d096b40"} -->
````python
#!/usr/bin/env python3
"""
Convert Between MS File Formats

Convert spectral data between mzML, mzXML, and MGF, with optional MS-level and
RT/intensity filtering. Uses FileHandler for transparent format detection on load.

Supported conversions (by output extension): .mzML, .mzXML, .mgf

Usage:
    python convert_format.py input.mzXML output.mzML
    python convert_format.py input.mzML peaks.mgf --ms-level 2
    python convert_format.py input.mzML out.mzML --rt-min 60 --rt-max 600 --min-intensity 500
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)


def load_experiment(path):
    exp = ms.MSExperiment()
    ms.FileHandler().loadExperiment(path, exp)
    return exp


def filter_experiment(exp, ms_level=None, rt_min=None, rt_max=None, min_intensity=None):
    out = ms.MSExperiment(exp)
    selected = []
    for spec in exp:
        if ms_level is not None and spec.getMSLevel() != ms_level:
            continue
        rt = spec.getRT()
        if rt_min is not None and rt < rt_min:
            continue
        if rt_max is not None and rt > rt_max:
            continue
        if min_intensity is not None:
            mz, inten = spec.get_peaks()
            keep = inten >= min_intensity
            spec.select(keep.nonzero()[0].tolist())
        selected.append(spec)
    out.setSpectra(selected)
    # These are spectrum filters; chromatograms remain unchanged unless an MS
    # level is selected, in which case they are omitted.
    if ms_level is not None:
        out.setChromatograms([])
    return out


def store_experiment(exp, path):
    ext = path.lower()
    if ext.endswith(".mzml"):
        ms.MzMLFile().store(path, exp)
    elif ext.endswith(".mzxml"):
        ms.MzXMLFile().store(path, exp)
    elif ext.endswith(".mgf"):
        ms.MascotGenericFile().store(path, exp)
    else:
        raise ValueError(f"Unsupported output extension: {path} (use .mzML, .mzXML, or .mgf)")


def main():
    parser = argparse.ArgumentParser(description="Convert/filter MS files between formats.")
    parser.add_argument("input", help="Input file (mzML/mzXML/...)")
    parser.add_argument("output", help="Output file (.mzML, .mzXML, or .mgf)")
    parser.add_argument("--ms-level", type=int, help="Keep only spectra at this MS level")
    parser.add_argument("--rt-min", type=float, help="Minimum retention time (s)")
    parser.add_argument("--rt-max", type=float, help="Maximum retention time (s)")
    parser.add_argument("--min-intensity", type=float, help="Drop peaks below this intensity")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}")
        sys.exit(1)

    print(f"Loading {args.input}...")
    exp = load_experiment(args.input)
    print(f"  {exp.getNrSpectra()} spectra, {exp.getNrChromatograms()} chromatograms")

    if any(v is not None for v in (args.ms_level, args.rt_min, args.rt_max, args.min_intensity)):
        exp = filter_experiment(exp, args.ms_level, args.rt_min, args.rt_max, args.min_intensity)
        print(f"  after filtering: {exp.getNrSpectra()} spectra")

    print(f"Writing {args.output}...")
    store_experiment(exp, args.output)
    print("Done.")


if __name__ == "__main__":
    main()

````

<a id="resource-84a5e9fb89ad3289"></a>

### `scripts/detect_adducts.py`

<!-- embedded-resource: {"path":"scripts/detect_adducts.py","encoding":"utf-8","bytes":3988,"sha256":"23e6c1426baedf69a86e90ad2fe06698043a4506e748d1d71eef6e1f7abbbec7"} -->
````python
#!/usr/bin/env python3
"""
Adduct Detection / Feature Decharging

Group features that are different ionization forms (adducts/charge variants) of
the same neutral compound using MetaboliteFeatureDeconvolution. Annotates each
feature with its inferred adduct and neutral mass, and writes the decharged
feature map plus a consensus map of grouped adduct families.

Adducts use OpenMS deconvolution syntax 'Elements:Charge:Probability', where
the charge is given as '+'/'-' signs (e.g. 'Ca:++:0.5' is +2) and losses are
written like 'H-2O-1'. Example: 'H:+:0.4'. This differs from the bracket
notation (e.g. [M+H]+) used elsewhere.

Usage:
    python detect_adducts.py features.featureXML --out-features decharged.featureXML
    python detect_adducts.py features.featureXML --negative
    python detect_adducts.py features.featureXML --adducts "H:+:0.6,Na:+:0.2,K:+:0.2"
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)

# 'Elements:Charge:Probability' (OpenMS deconvolution syntax)
DEFAULT_POS = "H:+:0.4,Na:+:0.25,NH4:+:0.25,K:+:0.1,H-2O-1:0:0.05"
DEFAULT_NEG = "H-1:-:0.6,Cl:-:0.2,H-3O-1:-:0.1,CH2O2H-1:-:0.1"


def main():
    parser = argparse.ArgumentParser(description="Detect adducts / decharge a feature map.")
    parser.add_argument("input", help="Input featureXML")
    parser.add_argument("--out-features", help="Output decharged featureXML (default: <input>_decharged.featureXML)")
    parser.add_argument("--out-consensus", help="Optional consensusXML of adduct groups")
    parser.add_argument("--negative", action="store_true", help="Negative ionization mode")
    parser.add_argument("--adducts", help="Comma-separated potential adducts (overrides defaults)")
    parser.add_argument("--charge-min", type=int, default=1, help="Minimum charge magnitude (positive integer)")
    parser.add_argument("--charge-max", type=int, default=1, help="Maximum charge magnitude (positive integer)")
    parser.add_argument("--mass-max-diff", type=float, default=0.05, help="Max mass difference (Da)")
    parser.add_argument("--rt-max-diff", type=float, default=10.0, help="Max RT difference (s)")
    args = parser.parse_args()
    if not 1 <= args.charge_min <= args.charge_max:
        parser.error("charge magnitudes must satisfy 1 <= min <= max")

    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}")
        sys.exit(1)

    fm = ms.FeatureMap()
    ms.FeatureXMLFile().load(args.input, fm)
    print(f"Loaded {fm.size()} features")

    adducts = args.adducts
    if adducts is None:
        adducts = DEFAULT_NEG if args.negative else DEFAULT_POS

    mfd = ms.MetaboliteFeatureDeconvolution()
    p = mfd.getDefaults()
    p.setValue("potential_adducts", [a.strip().encode() for a in adducts.split(",")])
    p.setValue("charge_min", -args.charge_max if args.negative else args.charge_min)
    p.setValue("charge_max", -args.charge_min if args.negative else args.charge_max)
    p.setValue("mass_max_diff", args.mass_max_diff)
    p.setValue("retention_max_diff", args.rt_max_diff)
    p.setValue("negative_mode", "true" if args.negative else "false")
    mfd.setParameters(p)

    fm_out = ms.FeatureMap()
    groups = ms.ConsensusMap()
    edges = ms.ConsensusMap()
    mfd.compute(fm, fm_out, groups, edges)

    annotated = sum(1 for f in fm_out if f.metaValueExists("dc_charge_adducts"))
    print(f"Decharged feature map: {fm_out.size()} features ({annotated} adduct-annotated)")
    print(f"Adduct groups: {groups.size()}")

    out_features = args.out_features or os.path.splitext(args.input)[0] + "_decharged.featureXML"
    ms.FeatureXMLFile().store(out_features, fm_out)
    print(f"Wrote {out_features}")

    if args.out_consensus:
        ms.ConsensusXMLFile().store(args.out_consensus, groups)
        print(f"Wrote {args.out_consensus}")


if __name__ == "__main__":
    main()

````

<a id="resource-0dac8e95b639efa5"></a>

### `scripts/detect_features_centroided.py`

<!-- embedded-resource: {"path":"scripts/detect_features_centroided.py","encoding":"utf-8","bytes":3349,"sha256":"56c397dd98013d2a2e53a0b19d1d50bd2089d6107ec1d239fc175e4e3d57da83"} -->
````python
#!/usr/bin/env python3
"""
Peptide/Centroided Feature Detection

Detect features in centroided (peak-picked) LC-MS data using
FeatureFinderAlgorithmPicked -- the modern replacement for the removed
FeatureFinderCentroided. Suited to peptide/proteomics data with defined
isotope patterns and charge states.

Outputs a featureXML and optionally a CSV table.

Usage:
    python detect_features_centroided.py centroided.mzML
    python detect_features_centroided.py data.mzML --out-csv feats.csv --charge-low 2 --charge-high 5
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)


from _common import centroided_ms1


def detect_features(exp, mz_tol_da=0.004, charge_low=1, charge_high=4, min_spectra=7, assume_centroided=False):
    exp = centroided_ms1(exp, assume_centroided)
    ff = ms.FeatureFinderAlgorithmPicked()
    params = ff.getDefaults()
    params.setValue("mass_trace:mz_tolerance", float(mz_tol_da))
    params.setValue("mass_trace:min_spectra", int(min_spectra))
    params.setValue("isotopic_pattern:charge_low", int(charge_low))
    params.setValue("isotopic_pattern:charge_high", int(charge_high))
    ff.setParameters(params)

    features = ms.FeatureMap()
    seeds = ms.FeatureMap()
    ff.run(exp, features, params, seeds)
    features.setUniqueIds()
    return features


def main():
    parser = argparse.ArgumentParser(description="Centroided/peptide feature detection.")
    parser.add_argument("input", help="Centroided mzML file")
    parser.add_argument("--out-features", help="Output featureXML (default: <input>.featureXML)")
    parser.add_argument("--out-csv", help="Optional CSV table of features")
    parser.add_argument("--mz-tol-da", type=float, default=0.004, help="Absolute m/z tolerance in Th (OpenMS Da option; default 0.004)")
    parser.add_argument("--assume-centroided", action="store_true", help="Accept unknown MS1 spectrum type after independent verification")
    parser.add_argument("--charge-low", type=int, default=1, help="Lower charge bound (default 1)")
    parser.add_argument("--charge-high", type=int, default=4, help="Upper charge bound (default 4)")
    parser.add_argument("--min-spectra", type=int, default=7, help="Min scans per feature (default 7)")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}")
        sys.exit(1)

    exp = ms.MSExperiment()
    ms.FileHandler().loadExperiment(args.input, exp)
    print(f"Loaded {exp.getNrSpectra()} spectra from {args.input}")

    fm = detect_features(exp, mz_tol_da=args.mz_tol_da, charge_low=args.charge_low,
                         charge_high=args.charge_high, min_spectra=args.min_spectra,
                         assume_centroided=args.assume_centroided)
    fm.setPrimaryMSRunPath([os.path.abspath(args.input)])
    print(f"Features detected: {fm.size()}")

    out_features = args.out_features or os.path.splitext(args.input)[0] + ".featureXML"
    ms.FeatureXMLFile().store(out_features, fm)
    print(f"Wrote {out_features}")

    if args.out_csv:
        df = fm.get_df()
        df.to_csv(args.out_csv, index=False)
        print(f"Wrote {args.out_csv} ({len(df)} rows)")


if __name__ == "__main__":
    main()

````

<a id="resource-3475ea93d1de5cbc"></a>

### `scripts/detect_features_metabo.py`

<!-- embedded-resource: {"path":"scripts/detect_features_metabo.py","encoding":"utf-8","bytes":4435,"sha256":"524781752633e14b5ba1653f9b3a1cd0447edb97dc5078580e77aa62880585e8"} -->
````python
#!/usr/bin/env python3
"""
Untargeted Metabolomics Feature Detection

Run the standard OpenMS small-molecule feature-finding pipeline on centroided
LC-MS data:

    MassTraceDetection -> ElutionPeakDetection -> FeatureFindingMetabo

Outputs a featureXML and (optionally) a CSV table of detected features.
This is the recommended entry point for untargeted metabolomics preprocessing.

Usage:
    python detect_features_metabo.py sample.mzML
    python detect_features_metabo.py sample.mzML --out-features feats.featureXML --out-csv feats.csv
    python detect_features_metabo.py sample.mzML --ppm 5 --noise 5000 --charge-low 1 --charge-high 3
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)


from _common import centroided_ms1


def detect_features(exp, ppm=10.0, noise=1000.0, charge_low=1, charge_high=3,
                    remove_single=True, iso_model="metabolites (5% RMS)", assume_centroided=False):
    """Run MTD -> EPD -> FFM. Returns a FeatureMap."""
    exp = centroided_ms1(exp, assume_centroided)

    # 1. Mass trace detection
    mtd = ms.MassTraceDetection()
    p = mtd.getDefaults()
    p.setValue("mass_error_ppm", float(ppm))
    p.setValue("noise_threshold_int", float(noise))
    mtd.setParameters(p)
    mass_traces = mtd.run(exp, 0)

    # 2. Elution peak detection
    epd = ms.ElutionPeakDetection()
    p = epd.getDefaults()
    p.setValue("width_filtering", "fixed")
    epd.setParameters(p)
    mt_split = epd.detectPeaks(mass_traces)

    # 3. Feature assembly (isotope/charge resolution)
    ffm = ms.FeatureFindingMetabo()
    p = ffm.getDefaults()
    p.setValue("isotope_filtering_model", iso_model)
    p.setValue("remove_single_traces", "true" if remove_single else "false")
    p.setValue("charge_lower_bound", int(charge_low))
    p.setValue("charge_upper_bound", int(charge_high))
    p.setValue("report_convex_hulls", "true")
    ffm.setParameters(p)
    fm = ms.FeatureMap()
    ffm.run(mt_split, fm)
    fm.setUniqueIds()
    return fm, len(mass_traces)


def main():
    parser = argparse.ArgumentParser(description="Untargeted metabolomics feature detection.")
    parser.add_argument("input", help="Centroided mzML file")
    parser.add_argument("--out-features", help="Output featureXML (default: <input>.featureXML)")
    parser.add_argument("--out-csv", help="Optional CSV table of features")
    parser.add_argument("--ppm", type=float, default=10.0, help="Mass trace m/z tolerance in ppm (default 10)")
    parser.add_argument("--noise", type=float, default=1000.0, help="Noise intensity threshold (default 1000)")
    parser.add_argument("--charge-low", type=int, default=1, help="Lower charge bound (default 1)")
    parser.add_argument("--charge-high", type=int, default=3, help="Upper charge bound (default 3)")
    parser.add_argument("--keep-singletons", action="store_true",
                        help="Keep single-trace features (default: remove)")
    parser.add_argument("--iso-model", default="metabolites (5% RMS)",
                        help="Isotope filtering model (e.g. 'none', 'metabolites (5%% RMS)')")
    parser.add_argument("--assume-centroided", action="store_true", help="Accept unknown MS1 spectrum type after independent verification")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}")
        sys.exit(1)

    exp = ms.MSExperiment()
    ms.FileHandler().loadExperiment(args.input, exp)
    print(f"Loaded {exp.getNrSpectra()} spectra from {args.input}")

    fm, n_traces = detect_features(
        exp, ppm=args.ppm, noise=args.noise,
        charge_low=args.charge_low, charge_high=args.charge_high,
        remove_single=not args.keep_singletons, iso_model=args.iso_model,
        assume_centroided=args.assume_centroided,
    )
    print(f"Mass traces: {n_traces}")
    fm.setPrimaryMSRunPath([os.path.abspath(args.input)])
    print(f"Features detected: {fm.size()}")

    out_features = args.out_features or os.path.splitext(args.input)[0] + ".featureXML"
    ms.FeatureXMLFile().store(out_features, fm)
    print(f"Wrote {out_features}")

    if args.out_csv:
        df = fm.get_df()
        df.to_csv(args.out_csv, index=False)
        print(f"Wrote {args.out_csv} ({len(df)} rows)")


if __name__ == "__main__":
    main()

````

<a id="resource-0def20accc8a5460"></a>

### `scripts/digest_protein.py`

<!-- embedded-resource: {"path":"scripts/digest_protein.py","encoding":"utf-8","bytes":3651,"sha256":"f1bbcd43aa1706e41173e52c32ab6e3681b0c90c72f02a2461ac3046b9fe18c9"} -->
````python
#!/usr/bin/env python3
"""
In-Silico Protein Digestion

Digest protein sequences (FASTA or a single sequence) with a configurable
protease, producing theoretical peptides with masses and m/z. Useful for
targeted method design and search-space estimation.

Usage:
    python digest_protein.py proteins.fasta --out peptides.csv
    python digest_protein.py --sequence MKWVTFISLLLLFSSAYS --enzyme Trypsin --missed 2
    python digest_protein.py proteins.fasta --min-length 7 --max-length 40 --charges 1 2 3
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)

PROTON = 1.0072764665789


def read_fasta(path):
    entries = []
    fe = ms.FASTAFile()
    seqs = []
    fe.load(path, seqs)
    for s in seqs:
        entries.append((s.identifier, s.sequence))
    return entries


def digest(seq_str, enzyme, missed, min_len, max_len):
    dig = ms.ProteaseDigestion()
    dig.setEnzyme(enzyme)
    dig.setMissedCleavages(missed)
    out = []
    dig.digest(ms.AASequence.fromString(seq_str), out, min_len, max_len)
    return out


def main():
    parser = argparse.ArgumentParser(description="In-silico protein digestion.")
    parser.add_argument("fasta", nargs="?", help="FASTA file (optional if --sequence given)")
    parser.add_argument("--sequence", help="Single protein sequence")
    parser.add_argument("--enzyme", default="Trypsin", help="Protease (default Trypsin)")
    parser.add_argument("--missed", type=int, default=2, help="Max missed cleavages (default 2)")
    parser.add_argument("--min-length", type=int, default=6, help="Min peptide length (default 6)")
    parser.add_argument("--max-length", type=int, default=40, help="Max peptide length (default 40)")
    parser.add_argument("--charges", type=int, nargs="+", default=[1, 2], help="m/z charge states")
    parser.add_argument("--out", help="Output CSV of peptides")
    args = parser.parse_args()
    if any(z <= 0 for z in args.charges):
        parser.error("--charges must contain positive charge magnitudes")

    proteins = []
    if args.fasta:
        if not os.path.exists(args.fasta):
            print(f"Error: file not found: {args.fasta}")
            sys.exit(1)
        proteins = read_fasta(args.fasta)
    elif args.sequence:
        proteins = [("input", args.sequence)]
    else:
        parser.error("provide a FASTA file or --sequence")

    rows = []
    seen = set()
    for prot_id, seq in proteins:
        for pep in digest(seq, args.enzyme, args.missed, args.min_length, args.max_length):
            pep_str = pep.toString()
            key = (prot_id, pep_str)
            if key in seen:
                continue
            seen.add(key)
            mono = pep.getMonoWeight()
            row = {"protein": prot_id, "peptide": pep_str, "length": pep.size(),
                   "mono_mass": round(mono, 5)}
            for z in args.charges:
                row[f"mz_z{z}"] = round((mono + z * PROTON) / z, 5)
            rows.append(row)

    print(f"Proteins: {len(proteins)}  Unique peptides: {len(rows)}")
    for r in rows[:10]:
        print(f"  {r['peptide']}  ({r['length']} aa, {r['mono_mass']} Da)")
    if len(rows) > 10:
        print(f"  ... and {len(rows) - 10} more")

    if args.out:
        import csv
        with open(args.out, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["protein", "peptide"])
            w.writeheader()
            w.writerows(rows)
        print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()

````

<a id="resource-4b6f7651a811476f"></a>

### `scripts/export_gnps_sirius.py`

<!-- embedded-resource: {"path":"scripts/export_gnps_sirius.py","encoding":"utf-8","bytes":4349,"sha256":"ca9ec520fd6a945da474c872196cf349e7a855d0f0b0ecddf0e1463f82989c21"} -->
````python
#!/usr/bin/env python3
"""
Export for GNPS (FBMN) and SIRIUS

Generate the input files required by downstream annotation tools:

    gnps    Feature-Based Molecular Networking: writes an MGF of MS2 spectra
            (from a consensusXML linked across samples) plus the GNPS
            quantification table.
    sirius  Writes a SIRIUS .ms file (and compound-info TSV) from mzML +
            featureXML input for formula/structure elucidation.

Usage:
    python export_gnps_sirius.py gnps study.consensusXML --mzml s1.mzML s2.mzML --out-prefix gnps_out
    python export_gnps_sirius.py sirius sample.mzML --featurexml sample.featureXML --out sample.ms
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)


def export_gnps(args):
    cm = ms.ConsensusMap()
    ms.ConsensusXMLFile().load(args.consensus, cm)
    print(f"Loaded {cm.size()} consensus features")

    mgf_out = f"{args.out_prefix}.mgf"
    quant_out = f"{args.out_prefix}_quant.txt"

    mapped = [pid for feature in cm for pid in feature.getPeptideIdentifications()
              if pid.metaValueExists("map_index") and pid.metaValueExists("spectrum_index")]
    if not mapped:
        raise ValueError("GNPS export needs MS2 feature annotations (map_index and spectrum_index); plain linked MS1 features are insufficient.")
    on_disk = {}
    for pid in mapped:
        i = int(pid.getMetaValue("map_index"))
        if not 0 <= i < len(args.mzml):
            raise ValueError("GNPS map_index is outside the supplied mzML list; preserve sample order.")
        if i not in on_disk:
            run = ms.OnDiscMSExperiment()
            if not run.openFile(args.mzml[i]):
                raise ValueError("GNPS requires readable indexed mzML files")
            on_disk[i] = run
        j = int(pid.getMetaValue("spectrum_index"))
        if not 0 <= j < on_disk[i].getNrSpectra() or on_disk[i].getSpectrum(j).getMSLevel() != 2:
            raise ValueError("GNPS spectrum_index must address an MS2 spectrum in its source map")
    ms.GNPSMGFFile().store(args.consensus, args.mzml, mgf_out)
    print(f"Wrote {mgf_out}")

    ms.GNPSQuantificationFile().store(cm, quant_out)
    print(f"Wrote {quant_out}")
    print("Upload both to GNPS Feature-Based Molecular Networking.")


def export_sirius(args):
    out_ms = args.out or os.path.splitext(args.input)[0] + ".ms"
    out_info = args.compound_info or os.path.splitext(out_ms)[0] + "_compounds.tsv"

    exporter = ms.SiriusExportAlgorithm()
    feature_files = [args.featurexml] if args.featurexml else []
    try:
        exporter.run([args.input], feature_files, out_ms, out_info)
    except RuntimeError as e:
        if "SourceFile" in str(e):
            print("Error: the mzML lacks proper SourceFile annotation required by SIRIUS export.")
            print("This is normal for synthetic/hand-built mzML. Re-export the file through")
            print("a suitable converter and verify source format/native-ID metadata before retrying.")
            print("Do not fabricate instrument provenance; vendor conversion alone is not a guarantee.")
            sys.exit(2)
        raise
    print(f"Wrote {out_ms}")
    print(f"Wrote {out_info}")
    print("Run SIRIUS on the .ms file for formula/structure elucidation.")


def main():
    parser = argparse.ArgumentParser(description="Export for GNPS FBMN or SIRIUS.")
    sub = parser.add_subparsers(dest="mode", required=True)

    g = sub.add_parser("gnps", help="Export GNPS FBMN inputs")
    g.add_argument("consensus", help="consensusXML linked across samples")
    g.add_argument("--mzml", nargs="+", required=True, help="Source mzML files (with MS2)")
    g.add_argument("--out-prefix", default="gnps_export", help="Output prefix")

    s = sub.add_parser("sirius", help="Export SIRIUS .ms file")
    s.add_argument("input", help="mzML file (with MS2)")
    s.add_argument("--featurexml", help="Optional featureXML to group spectra")
    s.add_argument("--out", help="Output .ms path")
    s.add_argument("--compound-info", help="Output compound-info TSV path")

    args = parser.parse_args()
    if args.mode == "gnps":
        export_gnps(args)
    else:
        export_sirius(args)


if __name__ == "__main__":
    main()

````

<a id="resource-9e7c68bfbc503e28"></a>

### `scripts/extract_chromatograms.py`

<!-- embedded-resource: {"path":"scripts/extract_chromatograms.py","encoding":"utf-8","bytes":4035,"sha256":"a333a15e7f3c835ffcb0002757db411bda26c475c6c33240f319493873e27735"} -->
````python
#!/usr/bin/env python3
"""
Extract Ion Chromatograms (XIC/EIC) and TIC/BPC

Build chromatograms from MS1 data: total ion chromatogram (TIC), base peak
chromatogram (BPC), and extracted ion chromatograms (XIC) for target m/z values
within a ppm tolerance. Writes a tidy CSV (rt, trace, intensity) and optionally
a PNG plot.

Usage:
    python extract_chromatograms.py data.mzML --tic --bpc --out chrom.csv
    python extract_chromatograms.py data.mzML --mz 300.15 450.22 --ppm 10 --out xic.csv --plot xic.png
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
    import numpy as np
except ImportError:
    print("Error: pyopenms/numpy not installed. Install with: uv pip install pyopenms")
    sys.exit(1)


def collect_ms1(exp):
    rts, mz_arrays, int_arrays = [], [], []
    for spec in exp:
        if spec.getMSLevel() != 1:
            continue
        mz, inten = spec.get_peaks()
        rts.append(spec.getRT())
        mz_arrays.append(mz)
        int_arrays.append(inten)
    return rts, mz_arrays, int_arrays


def main():
    parser = argparse.ArgumentParser(description="Extract TIC/BPC/XIC chromatograms.")
    parser.add_argument("input", help="Input mzML/mzXML")
    parser.add_argument("--tic", action="store_true", help="Compute total ion chromatogram")
    parser.add_argument("--bpc", action="store_true", help="Compute base peak chromatogram")
    parser.add_argument("--mz", type=float, nargs="+", help="Target m/z values for XIC")
    parser.add_argument("--ppm", type=float, default=10.0, help="XIC m/z tolerance in ppm (default 10)")
    parser.add_argument("--out", help="Output CSV (tidy: rt, trace, intensity)")
    parser.add_argument("--plot", help="Output PNG plot")
    args = parser.parse_args()

    if not (args.tic or args.bpc or args.mz):
        parser.error("request at least one of --tic, --bpc, or --mz")
    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}")
        sys.exit(1)

    exp = ms.MSExperiment()
    ms.FileHandler().loadExperiment(args.input, exp)
    rts, mz_arrays, int_arrays = collect_ms1(exp)
    if not rts:
        parser.error("no MS1 scans available for TIC/BPC/XIC extraction")
    if args.ppm <= 0 or (args.mz and any(m <= 0 for m in args.mz)):
        parser.error("ppm and target m/z values must be positive")
    rts = np.array(rts)
    print(f"Collected {len(rts)} MS1 scans")

    traces = {}
    if args.tic:
        traces["TIC"] = np.array([a.sum() if len(a) else 0.0 for a in int_arrays])
    if args.bpc:
        traces["BPC"] = np.array([a.max() if len(a) else 0.0 for a in int_arrays])
    if args.mz:
        for target in args.mz:
            tol = target * args.ppm / 1e6
            trace = np.empty(len(rts))
            for i, (mz, inten) in enumerate(zip(mz_arrays, int_arrays)):
                mask = np.abs(mz - target) <= tol
                trace[i] = inten[mask].sum() if mask.any() else 0.0
            traces[f"XIC_{target:.4f}"] = trace
            apex = trace.argmax() if len(trace) else 0
            print(f"  XIC m/z {target:.4f}: apex RT {rts[apex]:.1f}s, max {trace[apex]:.3e}")

    if args.out:
        import csv
        with open(args.out, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["rt", "trace", "intensity"])
            for name, trace in traces.items():
                for rt, val in zip(rts, trace):
                    w.writerow([f"{rt:.3f}", name, f"{val:.4f}"])
        print(f"Wrote {args.out}")

    if args.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.figure(figsize=(10, 5))
        for name, trace in traces.items():
            plt.plot(rts, trace, label=name, linewidth=1)
        plt.xlabel("Retention time (s)")
        plt.ylabel("Intensity")
        plt.legend()
        plt.title("Chromatograms")
        plt.tight_layout()
        plt.savefig(args.plot, dpi=150)
        print(f"Wrote {args.plot}")


if __name__ == "__main__":
    main()

````

<a id="resource-6a2656f28b30e74a"></a>

### `scripts/inspect_ms_data.py`

<!-- embedded-resource: {"path":"scripts/inspect_ms_data.py","encoding":"utf-8","bytes":5980,"sha256":"66c6825f789a7d41a87982c73ca75fde52a9a625f7183731c15bbf0f0bf72257"} -->
````python
#!/usr/bin/env python3
"""
Inspect Mass Spectrometry Data

Load any supported MS file (mzML, mzXML, featureXML, consensusXML, idXML) and
print a structured summary: spectrum counts by MS level, RT/m/z ranges, TIC,
chromatograms, precursor info, and instrument metadata. Optionally dump a
per-spectrum table to CSV.

Usage:
    python inspect_ms_data.py data.mzML
    python inspect_ms_data.py data.mzML --spectra-csv spectra.csv
    python inspect_ms_data.py features.featureXML
    python inspect_ms_data.py ids.idXML
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)


def summarize_experiment(path):
    exp = ms.MSExperiment()
    ms.FileHandler().loadExperiment(path, exp)

    n_spec = exp.getNrSpectra()
    n_chrom = exp.getNrChromatograms()
    print(f"File: {path}")
    print(f"Spectra: {n_spec}")
    print(f"Chromatograms: {n_chrom}")

    if n_spec:
        levels = {}
        rts, total_tic, total_peaks = [], 0.0, 0
        mz_min, mz_max = float("inf"), float("-inf")
        n_precursors = 0
        for spec in exp:
            lvl = spec.getMSLevel()
            levels[lvl] = levels.get(lvl, 0) + 1
            rts.append(spec.getRT())
            mz, inten = spec.get_peaks()
            total_peaks += len(mz)
            if len(mz):
                total_tic += float(inten.sum())
                mz_min = min(mz_min, float(mz.min()))
                mz_max = max(mz_max, float(mz.max()))
            if spec.getPrecursors():
                n_precursors += 1
        print("\nSpectra by MS level:")
        for lvl in sorted(levels):
            print(f"  MS{lvl}: {levels[lvl]}")
        if rts:
            print(f"\nRT range: {min(rts):.1f} - {max(rts):.1f} s "
                  f"({min(rts)/60:.2f} - {max(rts)/60:.2f} min)")
        if mz_min != float("inf"):
            print(f"m/z range: {mz_min:.4f} - {mz_max:.4f}")
        print(f"Total peaks: {total_peaks}")
        print(f"Total ion current (sum): {total_tic:.3e}")
        print(f"Spectra with precursors (MSn): {n_precursors}")

    # Instrument / metadata
    instr = exp.getInstrument()
    if instr.getName():
        print(f"\nInstrument: {instr.getName()}")
    if instr.getVendor():
        print(f"Vendor: {instr.getVendor()}")
    return exp


def dump_spectra_csv(exp, out_csv):
    import csv
    with open(out_csv, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["index", "ms_level", "rt", "n_peaks", "tic",
                    "base_peak_mz", "base_peak_int", "precursor_mz", "precursor_charge"])
        for i, spec in enumerate(exp):
            mz, inten = spec.get_peaks()
            tic = float(inten.sum()) if len(inten) else 0.0
            bp_mz, bp_int = ("", "")
            if len(inten):
                j = int(inten.argmax())
                bp_mz, bp_int = f"{mz[j]:.4f}", f"{inten[j]:.1f}"
            prec_mz, prec_z = ("", "")
            if spec.getPrecursors():
                p = spec.getPrecursors()[0]
                prec_mz, prec_z = f"{p.getMZ():.4f}", p.getCharge()
            w.writerow([i, spec.getMSLevel(), f"{spec.getRT():.3f}", len(mz),
                        f"{tic:.1f}", bp_mz, bp_int, prec_mz, prec_z])
    print(f"\nWrote per-spectrum table: {out_csv}")


def summarize_feature_map(path):
    fm = ms.FeatureMap()
    ms.FeatureXMLFile().load(path, fm)
    print(f"File: {path}")
    print(f"Features: {fm.size()}")
    if fm.size():
        df = fm.get_df()
        print(f"\nColumns: {list(df.columns)}")
        print(f"RT range: {df['rt'].min():.1f} - {df['rt'].max():.1f} s")
        print(f"m/z range: {df['mz'].min():.4f} - {df['mz'].max():.4f}")
        print(f"Intensity: median={df['intensity'].median():.3e} max={df['intensity'].max():.3e}")
        if "charge" in df:
            print(f"Charge states: {sorted(df['charge'].unique().tolist())}")


def summarize_consensus_map(path):
    cm = ms.ConsensusMap()
    ms.ConsensusXMLFile().load(path, cm)
    print(f"File: {path}")
    print(f"Consensus features: {cm.size()}")
    headers = cm.getColumnHeaders()
    print(f"Samples/maps: {len(headers)}")
    for idx, h in headers.items():
        print(f"  map {idx}: {h.filename} (size={h.size}, label={h.label})")


def summarize_idxml(path):
    prot_ids = []
    pep_ids = ms.PeptideIdentificationList()  # required type in pyOpenMS 3.5+
    ms.IdXMLFile().load(path, prot_ids, pep_ids)
    print(f"File: {path}")
    print(f"Protein ID runs: {len(prot_ids)}")
    total_prot = sum(len(p.getHits()) for p in prot_ids)
    print(f"Protein hits: {total_prot}")
    print(f"Peptide identifications (spectra): {len(pep_ids)}")
    total_pep = sum(len(p.getHits()) for p in pep_ids)
    print(f"Peptide hits: {total_pep}")
    if pep_ids:
        scored = [p for p in pep_ids if p.getHits()]
        if scored:
            st = scored[0].getScoreType()
            print(f"Score type: {st}")
            print(f"Higher score better: {scored[0].isHigherScoreBetter()}")


def main():
    parser = argparse.ArgumentParser(description="Inspect a mass spectrometry data file.")
    parser.add_argument("input", help="Input file (mzML, mzXML, featureXML, consensusXML, idXML)")
    parser.add_argument("--spectra-csv", help="Write a per-spectrum summary table to this CSV path")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}")
        sys.exit(1)

    ext = args.input.lower()
    if ext.endswith(".featurexml"):
        summarize_feature_map(args.input)
    elif ext.endswith(".consensusxml"):
        summarize_consensus_map(args.input)
    elif ext.endswith(".idxml"):
        summarize_idxml(args.input)
    else:
        exp = summarize_experiment(args.input)
        if args.spectra_csv:
            dump_spectra_csv(exp, args.spectra_csv)


if __name__ == "__main__":
    main()

````

<a id="resource-86c506f1e36b032f"></a>

### `scripts/mass_calculator.py`

<!-- embedded-resource: {"path":"scripts/mass_calculator.py","encoding":"utf-8","bytes":3609,"sha256":"2078089fa684afc70ac6f1e2dfdf252879ad5afcde07470fa030426a0df70260"} -->
````python
#!/usr/bin/env python3
"""
Mass & Chemistry Calculator

Compute masses and isotope distributions for peptides (amino-acid sequences),
empirical formulas, or both. Reports monoisotopic and average mass, m/z for a
range of charge states, the molecular formula, and the theoretical isotope
pattern.

Usage:
    python mass_calculator.py --peptide DFPIANGER
    python mass_calculator.py --peptide "PEPTIDEM(Oxidation)K" --charges 1 2 3
    python mass_calculator.py --formula C6H12O6 --isotopes 5
    python mass_calculator.py --peptide DFPIANGER --isotopes 6 --csv iso.csv
"""

import argparse
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)

PROTON = 1.0072764665789


def report_isotopes(formula, n, csv=None):
    gen = ms.CoarseIsotopePatternGenerator(n)
    dist = formula.getIsotopeDistribution(gen)
    print(f"\nIsotope pattern (top {n}):")
    rows = []
    for iso in dist.getContainer():
        mz = iso.getMZ()
        prob = iso.getIntensity()
        print(f"  neutral mass {mz:.4f} Da  rel.abundance {prob*100:6.2f}%")
        rows.append((mz, prob))
    if csv:
        import csv as csvmod
        with open(csv, "w", newline="") as fh:
            w = csvmod.writer(fh)
            w.writerow(["mass", "rel_abundance"])
            w.writerows(rows)
        print(f"Wrote {csv}")


def main():
    parser = argparse.ArgumentParser(description="Compute masses and isotope distributions.")
    parser.add_argument("--peptide", help="Amino-acid sequence (TPP/OpenMS mod syntax allowed)")
    parser.add_argument("--formula", help="Empirical formula, e.g. C6H12O6")
    parser.add_argument("--charges", type=int, nargs="+", default=[1, 2, 3],
                        help="Charge states for m/z (default 1 2 3)")
    parser.add_argument("--isotopes", type=int, default=0, help="Number of isotope peaks to report")
    parser.add_argument("--negative", action="store_true", help="Report negative-mode m/z")
    parser.add_argument("--csv", help="Write isotope pattern to CSV")
    args = parser.parse_args()
    if any(z <= 0 for z in args.charges):
        parser.error("--charges must contain positive charge magnitudes")

    if not args.peptide and not args.formula:
        parser.error("provide --peptide and/or --formula")

    sign = -1 if args.negative else 1

    if args.peptide:
        seq = ms.AASequence.fromString(args.peptide)
        formula = seq.getFormula()
        mono = seq.getMonoWeight()
        avg = seq.getAverageWeight()
        print(f"Peptide: {seq.toString()}")
        print(f"Formula: {formula.toString()}")
        print(f"Monoisotopic mass: {mono:.5f}")
        print(f"Average mass: {avg:.5f}")
        for z in args.charges:
            mz = (mono + sign * z * PROTON) / z
            print(f"  [M{'+' if not args.negative else '-'}{z}H]{'+' if not args.negative else '-'} m/z = {mz:.5f} (z={z})")
        if args.isotopes:
            report_isotopes(formula, args.isotopes, args.csv if not args.formula else None)

    if args.formula:
        formula = ms.EmpiricalFormula(args.formula)
        print(f"\nFormula: {formula.toString()}")
        print(f"Monoisotopic mass: {formula.getMonoWeight():.5f}")
        print(f"Average mass: {formula.getAverageWeight():.5f}")
        for z in args.charges:
            mz = (formula.getMonoWeight() + sign * z * PROTON) / z
            print(f"  m/z = {mz:.5f} (z={z})")
        if args.isotopes:
            report_isotopes(formula, args.isotopes, args.csv)


if __name__ == "__main__":
    main()

````

<a id="resource-2c7b406c17b3d738"></a>

### `scripts/plot_ms_data.py`

<!-- embedded-resource: {"path":"scripts/plot_ms_data.py","encoding":"utf-8","bytes":4026,"sha256":"e0c7ed3d59cdbea6e8c10f054a68a1b55e8ba451d3b0d9c7a36af308ba30c36d"} -->
````python
#!/usr/bin/env python3
"""
Visualize MS Data

Quick plots for inspecting MS data and results:
    spectrum     single MS spectrum (peak/stick plot) by index or RT
    tic          total ion chromatogram
    featuremap   2D feature map (RT vs m/z, sized/colored by intensity)
    map2d        2D heatmap of MS1 signal (RT vs m/z)

Usage:
    python plot_ms_data.py spectrum data.mzML --index 0 --out spec.png
    python plot_ms_data.py tic data.mzML --out tic.png
    python plot_ms_data.py featuremap features.featureXML --out fmap.png
    python plot_ms_data.py map2d data.mzML --out map.png
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    print("Error: pyopenms/matplotlib not installed. Install with: uv pip install pyopenms matplotlib")
    sys.exit(1)


def load_exp(path):
    exp = ms.MSExperiment()
    ms.FileHandler().loadExperiment(path, exp)
    return exp


def plot_spectrum(args):
    exp = load_exp(args.input)
    if args.rt is not None:
        spec = min((s for s in exp), key=lambda s: abs(s.getRT() - args.rt))
    else:
        spec = exp.getSpectrum(args.index)
    mz, inten = spec.get_peaks()
    plt.figure(figsize=(10, 5))
    plt.vlines(mz, 0, inten, linewidth=0.8)
    plt.xlabel("m/z")
    plt.ylabel("Intensity")
    plt.title(f"Spectrum (MS{spec.getMSLevel()}, RT={spec.getRT():.1f}s, {len(mz)} peaks)")
    plt.tight_layout()


def plot_tic(args):
    exp = load_exp(args.input)
    rts, tic = [], []
    for s in exp:
        if s.getMSLevel() != 1:
            continue
        _, inten = s.get_peaks()
        rts.append(s.getRT())
        tic.append(float(inten.sum()) if len(inten) else 0.0)
    plt.figure(figsize=(10, 5))
    plt.plot(rts, tic, linewidth=1)
    plt.xlabel("Retention time (s)")
    plt.ylabel("Total ion current")
    plt.title("Total Ion Chromatogram")
    plt.tight_layout()


def plot_featuremap(args):
    fm = ms.FeatureMap()
    ms.FeatureXMLFile().load(args.input, fm)
    df = fm.get_df()
    plt.figure(figsize=(10, 6))
    sizes = 10 + 40 * (df["intensity"] / df["intensity"].max())
    sc = plt.scatter(df["rt"], df["mz"], s=sizes, c=np.log10(df["intensity"] + 1),
                     cmap="viridis", alpha=0.7)
    plt.colorbar(sc, label="log10(intensity)")
    plt.xlabel("Retention time (s)")
    plt.ylabel("m/z")
    plt.title(f"Feature map ({fm.size()} features)")
    plt.tight_layout()


def plot_map2d(args):
    exp = load_exp(args.input)
    rts, mzs, ints = [], [], []
    for s in exp:
        if s.getMSLevel() != 1:
            continue
        mz, inten = s.get_peaks()
        rt = s.getRT()
        for m, it in zip(mz, inten):
            rts.append(rt); mzs.append(m); ints.append(it)
    plt.figure(figsize=(10, 6))
    sc = plt.scatter(rts, mzs, c=np.log10(np.array(ints) + 1), s=2,
                     cmap="inferno", alpha=0.5)
    plt.colorbar(sc, label="log10(intensity)")
    plt.xlabel("Retention time (s)")
    plt.ylabel("m/z")
    plt.title("MS1 signal map")
    plt.tight_layout()


PLOTS = {"spectrum": plot_spectrum, "tic": plot_tic,
         "featuremap": plot_featuremap, "map2d": plot_map2d}


def main():
    parser = argparse.ArgumentParser(description="Visualize MS data.")
    parser.add_argument("kind", choices=list(PLOTS), help="Plot type")
    parser.add_argument("input", help="Input file")
    parser.add_argument("--index", type=int, default=0, help="Spectrum index (spectrum plot)")
    parser.add_argument("--rt", type=float, help="Select spectrum nearest this RT (spectrum plot)")
    parser.add_argument("--out", required=True, help="Output image path (PNG/PDF/SVG)")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}")
        sys.exit(1)

    PLOTS[args.kind](args)
    plt.savefig(args.out, dpi=150)
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()

````

<a id="resource-5316f6e223514da5"></a>

### `scripts/process_identifications.py`

<!-- embedded-resource: {"path":"scripts/process_identifications.py","encoding":"utf-8","bytes":6552,"sha256":"0f486a25b0ebbaf2321f42d18ae8c42c988e83084e36101a07153ad29c303d3d"} -->
````python
#!/usr/bin/env python3
"""
Process Peptide/Protein Identifications

Post-process search-engine results (idXML): optionally re-index peptides against
a protein FASTA (assigns target/decoy + protein accessions), estimate FDR/q-values,
filter by FDR threshold, peptide length, and best-hit-per-spectrum, then export a
filtered idXML and a flat CSV of peptide hits.

Usage:
    python process_identifications.py search.idXML --out filtered.idXML --csv hits.csv
    python process_identifications.py search.idXML --fasta db.fasta --fdr 0.01 --out filt.idXML
    python process_identifications.py search.idXML --fdr 0.05 --min-length 7 --best-per-spectrum
"""

import argparse
import os
import math
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)


def index_peptides(fasta, prot_ids, pep_ids, decoy_string="DECOY_"):
    fasta_entries = []
    ms.FASTAFile().load(fasta, fasta_entries)
    indexer = ms.PeptideIndexing()
    p = indexer.getParameters()
    p.setValue("decoy_string", decoy_string)
    p.setValue("missing_decoy_action", "error")
    indexer.setParameters(p)
    result = indexer.run(fasta_entries, prot_ids, pep_ids)
    if result[0] != ms.PeptideIndexing.ExitCodes.EXECUTION_OK:
        raise ValueError(f"Peptide indexing failed: {result[0]}")
    print(f"Indexed against {len(fasta_entries)} proteins")



def filter_psm_qvalues(pep_ids, threshold):
    """Target-decoy q-values for comparable top-hit PSMs from one search run."""
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("q-value threshold must be finite and between 0 and 1")
    contexts = set()
    labels = set()
    for pid in pep_ids:
        hits = pid.getHits()
        if not hits:
            continue
        if not pid.getScoreType() or pid.getScoreType().lower() in {"q-value", "fdr"}:
            raise ValueError("FDR estimation needs original search scores, not existing q-values/FDR")
        contexts.add((pid.getIdentifier(), pid.getScoreType(), pid.isHigherScoreBetter()))
        for hit in hits:
            if not math.isfinite(hit.getScore()) or not hit.metaValueExists("target_decoy"):
                raise ValueError("Every hit needs a finite score and target_decoy annotation")
            if hit.getMetaValue("target_decoy") not in {"target", "decoy", "target+decoy"}:
                raise ValueError("Invalid target_decoy annotation")
        best = max(hits, key=lambda h: h.getScore()) if pid.isHigherScoreBetter() else min(hits, key=lambda h: h.getScore())
        labels.add(best.getMetaValue("target_decoy"))
    if len(contexts) != 1:
        raise ValueError("Process one search run with one score type/direction at a time")
    if "decoy" not in labels or not labels.intersection({"target", "target+decoy"}):
        raise ValueError("FDR estimation requires both target and decoy top-scoring PSMs")
    fdr = ms.FalseDiscoveryRate()
    p = fdr.getParameters()
    p.setValue("no_qvalues", "false")
    p.setValue("use_all_hits", "false")
    p.setValue("add_decoy_peptides", "false")
    fdr.setParameters(p)
    fdr.apply(pep_ids)
    ms.IDFilter().filterHitsByScore(pep_ids, threshold)


def main():
    parser = argparse.ArgumentParser(description="Filter and export peptide identifications.")
    parser.add_argument("input", help="Input idXML")
    parser.add_argument("--decoy-prefix", default="DECOY_", help="FASTA decoy accession prefix for re-indexing")
    parser.add_argument("--fasta", help="Protein FASTA (target+decoy) for re-indexing")
    parser.add_argument("--out", help="Output filtered idXML")
    parser.add_argument("--csv", help="Output CSV of peptide hits")
    parser.add_argument("--fdr", type=float, help="FDR/q-value threshold (requires decoys)")
    parser.add_argument("--min-length", type=int, help="Minimum peptide length")
    parser.add_argument("--max-length", type=int, help="Maximum peptide length")
    parser.add_argument("--best-per-spectrum", action="store_true",
                        help="Keep only the best hit per spectrum")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}")
        sys.exit(1)

    # In pyOpenMS 3.5+, idXML load/store require a PeptideIdentificationList
    # (not a plain Python list) for the peptide IDs; protein IDs stay a list.
    prot_ids = []
    pep_ids = ms.PeptideIdentificationList()
    ms.IdXMLFile().load(args.input, prot_ids, pep_ids)
    print(f"Loaded {len(pep_ids)} spectra, "
          f"{sum(len(p.getHits()) for p in pep_ids)} peptide hits")

    if args.fasta:
        index_peptides(args.fasta, prot_ids, pep_ids, args.decoy_prefix)

    if args.fdr is not None:
        filter_psm_qvalues(pep_ids, args.fdr)
        print(f"Applied FDR filter (q <= {args.fdr})")

    if args.best_per_spectrum:
        ms.IDFilter().keepBestPeptideHits(pep_ids, False)
        print("Kept best hit per spectrum")

    if args.min_length is not None or args.max_length is not None:
        lo = args.min_length or 0
        hi = args.max_length or 0  # 0 = no upper bound in OpenMS
        ms.IDFilter().filterPeptidesByLength(pep_ids, lo, hi)
        print(f"Length filter ({lo}-{hi or 'inf'})")

    # Drop now-empty identifications
    ms.IDFilter().removeEmptyIdentifications(pep_ids)
    remaining = sum(len(p.getHits()) for p in pep_ids)
    print(f"Remaining: {len(pep_ids)} spectra, {remaining} peptide hits")

    if args.out:
        ms.IdXMLFile().store(args.out, prot_ids, pep_ids)
        print(f"Wrote {args.out}")

    if args.csv:
        import csv
        with open(args.csv, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["rt", "mz", "sequence", "charge", "score", "score_type",
                        "target_decoy", "accessions"])
            for pid in pep_ids:
                rt = pid.getRT()
                mz = pid.getMZ()
                st = pid.getScoreType()
                for hit in pid.getHits():
                    td = hit.getMetaValue("target_decoy") if hit.metaValueExists("target_decoy") else ""
                    accs = ";".join(a.decode() if isinstance(a, bytes) else a for a in hit.extractProteinAccessionsSet())
                    w.writerow([f"{rt:.2f}", f"{mz:.4f}", hit.getSequence().toString(),
                                hit.getCharge(), hit.getScore(), st, td, accs])
        print(f"Wrote {args.csv}")


if __name__ == "__main__":
    main()

````

<a id="resource-4f6ca51d223c6ab7"></a>

### `scripts/process_spectra.py`

<!-- embedded-resource: {"path":"scripts/process_spectra.py","encoding":"utf-8","bytes":4874,"sha256":"7e3a7c0ca548dddb5d9bc2c8b215fa51a15c3c7fe1b49fe751a56dcd01b67120"} -->
````python
#!/usr/bin/env python3
"""
Signal Processing for Spectra

Apply a configurable chain of signal-processing steps to all (or selected MS-level)
spectra in an MS file: smoothing, centroiding (peak picking), normalization, and
intensity/S-N thresholding. Steps run in the order listed below.

Steps (enable with flags):
    --smooth gauss|sgolay   Smooth profile data
    --pick                  Centroid profile data (PeakPickerHiRes)
    --normalize to_one|to_TIC   Normalize intensities
    --threshold FLOAT       Remove peaks below absolute intensity
    --sn FLOAT              Remove peaks below this signal-to-noise ratio

Usage:
    python process_spectra.py raw.mzML centroided.mzML --smooth gauss --pick
    python process_spectra.py data.mzML out.mzML --normalize to_one --threshold 0.01
    python process_spectra.py data.mzML out.mzML --ms-level 1 --sn 2.0
"""

import argparse
import os
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Apply signal processing to spectra.")
    parser.add_argument("input", help="Input mzML/mzXML file")
    parser.add_argument("output", help="Output mzML file")
    parser.add_argument("--ms-level", type=int, help="Process only this MS level (others passed through)")
    parser.add_argument("--smooth", choices=["gauss", "sgolay"], help="Smoothing filter")
    parser.add_argument("--gaussian-width", type=float, default=0.2, help="Gaussian width in m/z (Th; default 0.2)")
    parser.add_argument("--pick", action="store_true", help="Centroid via PeakPickerHiRes")
    parser.add_argument("--signal-to-noise", type=float, default=0.0,
                        help="PeakPicker S/N threshold (0 = off, default)")
    parser.add_argument("--normalize", choices=["to_one", "to_TIC"], help="Normalization method")
    parser.add_argument("--threshold", type=float, help="Remove peaks below this absolute intensity")
    parser.add_argument("--sn", type=float, help="Remove peaks below this S/N (SignalToNoiseEstimatorMedian)")
    parser.add_argument("--assume-profile", action="store_true", help="Allow smoothing/picking unknown spectrum type after independent verification")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: file not found: {args.input}")
        sys.exit(1)

    exp = ms.MSExperiment()
    ms.FileHandler().loadExperiment(args.input, exp)
    print(f"Loaded {exp.getNrSpectra()} spectra")

    # Work on copies and explicitly replace the experiment spectra. Iterating
    # an MSExperiment does not promise writable references to its C++ storage.
    processed = []
    for original in exp:
        spec = ms.MSSpectrum(original)
        if args.ms_level is not None and spec.getMSLevel() != args.ms_level:
            processed.append(spec)
            continue
        spec.sortByPosition()
        if args.smooth or args.pick:
            kind = spec.getType()
            if kind == ms.SpectrumSettings.SpectrumType.CENTROID:
                parser.error("smoothing/peak picking requires profile spectra; select a profile MS level")
            if kind == ms.SpectrumSettings.SpectrumType.UNKNOWN and not args.assume_profile:
                parser.error("spectrum type unknown; verify profile acquisition before --assume-profile")
        if args.smooth:
            smoother = ms.GaussFilter() if args.smooth == "gauss" else ms.SavitzkyGolayFilter()
            if args.smooth == "gauss":
                p = smoother.getParameters()
                p.setValue("gaussian_width", args.gaussian_width)
                smoother.setParameters(p)
            smoother.filter(spec)
        if args.pick:
            picker = ms.PeakPickerHiRes()
            p = picker.getParameters()
            p.setValue("signal_to_noise", args.signal_to_noise)
            picker.setParameters(p)
            picked = ms.MSSpectrum()
            picker.pick(spec, picked)
            spec = picked
        if args.normalize:
            normalizer = ms.Normalizer()
            p = normalizer.getParameters()
            p.setValue("method", args.normalize)
            normalizer.setParameters(p)
            normalizer.filterSpectrum(spec)
        if args.sn is not None:
            estimator = ms.SignalToNoiseEstimatorMedian()
            estimator.init(spec)
            spec.select([i for i in range(len(spec)) if estimator.getSignalToNoise(i) >= args.sn])
        if args.threshold is not None:
            _, intensity = spec.get_peaks()
            spec.select((intensity >= args.threshold).nonzero()[0].tolist())
        processed.append(spec)
    exp.setSpectra(processed)

    ms.MzMLFile().store(args.output, exp)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()

````

<a id="resource-bb1552626e56dc1d"></a>

### `scripts/theoretical_spectrum.py`

<!-- embedded-resource: {"path":"scripts/theoretical_spectrum.py","encoding":"utf-8","bytes":3195,"sha256":"d3a34bc68203d70a2add1de1fc7d2f8e9a4b580429ff7c7545a1ff710d3b9dbc"} -->
````python
#!/usr/bin/env python3
"""
Theoretical Fragment Spectrum Generator

Generate a theoretical fragment-ion spectrum (b/y, optionally a/c/x/z and
losses) for a peptide using TheoreticalSpectrumGenerator. Prints annotated
fragment ions and optionally writes the spectrum to mzML and/or a CSV peak list.

Usage:
    python theoretical_spectrum.py DFPIANGER
    python theoretical_spectrum.py PEPTIDEK --charge 2 --ions b y a --losses
    python theoretical_spectrum.py DFPIANGER --out-mzml theo.mzML --out-csv peaks.csv
"""

import argparse
import sys

try:
    import pyopenms as ms
except ImportError:
    print("Error: pyopenms not installed. Install with: uv pip install pyopenms")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Generate a theoretical peptide spectrum.")
    parser.add_argument("peptide", help="Amino-acid sequence (OpenMS mod syntax allowed)")
    parser.add_argument("--charge", type=int, default=1, help="Max fragment charge (default 1)")
    parser.add_argument("--ions", nargs="+", default=["b", "y"],
                        choices=["a", "b", "c", "x", "y", "z"], help="Ion series (default b y)")
    parser.add_argument("--losses", action="store_true", help="Include neutral losses")
    parser.add_argument("--precursor", action="store_true", help="Include precursor peaks")
    parser.add_argument("--out-mzml", help="Write spectrum to mzML")
    parser.add_argument("--out-csv", help="Write annotated peak list to CSV")
    args = parser.parse_args()
    if args.charge < 1:
        parser.error("--charge must be positive")

    seq = ms.AASequence.fromString(args.peptide)
    tsg = ms.TheoreticalSpectrumGenerator()
    p = tsg.getParameters()
    for ion in ["a", "b", "c", "x", "y", "z"]:
        p.setValue(f"add_{ion}_ions", "true" if ion in args.ions else "false")
    p.setValue("add_losses", "true" if args.losses else "false")
    p.setValue("add_precursor_peaks", "true" if args.precursor else "false")
    p.setValue("add_metainfo", "true")
    tsg.setParameters(p)

    spec = ms.MSSpectrum()
    spec.setMSLevel(2)
    spec.setType(ms.SpectrumSettings.SpectrumType.CENTROID)
    tsg.getSpectrum(spec, seq, 1, args.charge)
    print(f"Peptide: {seq.toString()}  ({len(spec)} fragment peaks)")

    mz, inten = spec.get_peaks()
    annotations = spec.getStringDataArrays()
    names = []
    for i in range(len(mz)):
        label = annotations[0][i] if annotations else ""
        names.append(label.decode("utf-8") if isinstance(label, bytes) else str(label))
    rows = sorted(zip(mz, inten, names), key=lambda r: r[0])
    for m, _, name in rows:
        print(f"  {name:12s} m/z {m:.4f}")

    if args.out_mzml:
        exp = ms.MSExperiment()
        exp.addSpectrum(spec)
        ms.MzMLFile().store(args.out_mzml, exp)
        print(f"Wrote {args.out_mzml}")

    if args.out_csv:
        import csv
        with open(args.out_csv, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["ion", "mz", "intensity"])
            for m, it, name in rows:
                w.writerow([name, f"{m:.5f}", f"{it:.3f}"])
        print(f"Wrote {args.out_csv}")


if __name__ == "__main__":
    main()

````
