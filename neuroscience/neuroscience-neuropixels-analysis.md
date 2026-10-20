---
name: neuroscience-neuropixels-analysis
description: "Analyzes Neuropixels extracellular recordings end-to-end with SpikeInterface. Covers loading SpikeGLX/Open Ephys/NWB data, preprocessing, drift/motion correction, Kilosort4 (and CPU) spike sorting, quality metrics, and unit curation (threshold-based, model-based UnitRefine, and AI-assisted visual review). Use when working with Neuropixels 1.0/2.0 recordings, spike sorting, or extracellular electrophysiology analysis."
relations: "neuroscience-bids, neuroscience-nwb-conversion"
metadata:
  category: "neuroscience"
  display-name: "Neuropixels Data Analysis"
  source-file: "neuroscience/neuroscience-neuropixels-analysis.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Analyzes Neuropixels extracellular recordings end-to-end with SpikeInterface."
---

# Neuropixels Data Analysis

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize neuroscience-neuropixels-analysis --output /tmp/neuroscience-neuropixels-analysis-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Toolkit for analyzing Neuropixels high-density neural recordings using current best
practices from [SpikeInterface](https://spikeinterface.readthedocs.io/), the Allen
Institute, and the International Brain Laboratory (IBL). It covers the full workflow from
raw data to reviewed, curated units. Targets SpikeInterface 0.105.0,
ProbeInterface 0.4.0 and Neo 0.14.5 (reviewed 2026-10-01). Synthetic tests cover
recording contracts, preprocessing, analyzers, metrics and exports; real acquisition
files, native sorters, GPU execution and pretrained models remain illustrative.

All examples use the real SpikeInterface API (`spikeinterface.full as si`) plus the
companion curation module (`spikeinterface.curation as sc`). The skill ships runnable
scripts in `scripts/` and a copy-and-edit template in `assets/` that implement this
workflow directly on top of SpikeInterface — there is no separate package to install
beyond the dependencies listed under [Installation](#installation).

## When to Use This Skill

This skill should be used when:
- Working with Neuropixels recordings (`.ap.bin`, `.lf.bin`, `.meta` files)
- Loading data from SpikeGLX, Open Ephys, or NWB formats
- Preprocessing neural recordings (filtering, common reference, bad-channel detection)
- Detecting and correcting motion/drift
- Running spike sorting (Kilosort4, SpykingCircus2, Mountainsort5, Tridesclous2)
- Computing quality metrics (SNR, ISI violations, presence ratio, amplitude cutoff)
- Curating units (threshold-based, model-based, or AI-assisted)
- Creating visualizations and exporting to Phy or NWB

## Supported Hardware & Formats

| Probe | Electrodes | Channels | Notes |
|-------|-----------|----------|-------|
| Neuropixels 1.0 | 960 | 384 | Use acquisition ADC timing metadata |
| Neuropixels 2.0 (single) | 1280 | 384 | Verify part number and timing metadata |
| Neuropixels 2.0 (4-shank) | 5120 | 384 | Multi-region recording |

| Format | Extension | Reader |
|--------|-----------|--------|
| SpikeGLX | `.ap.bin`, `.lf.bin`, `.meta` | `si.read_spikeglx()` |
| Open Ephys | `.continuous`, `.oebin` | `si.read_openephys()` |
| NWB | `.nwb` | `si.read_nwb()` |

## Quick Start

### Import and configure parallel processing

```python
import spikeinterface.full as si

# Global job kwargs are reused by all parallelizable steps
si.set_global_job_kwargs(n_jobs=-1, chunk_duration="1s", progress_bar=True)
```

### Loading data

```python
# Inspect available streams first
stream_names, stream_ids = si.get_neo_streams("spikeglx", "/path/to/run_g0/")
print(stream_names)  # e.g. ['imec0.ap', 'imec0.lf', 'nidq']

# SpikeGLX (most common) — select the AP stream by name
recording = si.read_spikeglx("/path/to/run_g0/", stream_name="imec0.ap")

# Open Ephys
recording = si.read_openephys("/path/to/Record_Node_101/")

# For quick iteration, slice the first 60 s
fs = recording.get_sampling_frequency()
recording_sub = recording.frame_slice(0, min(int(60 * fs), recording.get_num_samples()))
```

### Full pipeline (bundled script)

The repository ships an end-to-end pipeline built on SpikeInterface:

```bash
python scripts/neuropixels_pipeline.py /path/to/spikeglx/data output/ --sorter kilosort4 --curation allen
```

It performs load → preprocess → drift check → optional motion correction → sorting →
postprocessing → quality metrics → curation → export. Phy and the report retain all
units for review with curation labels; `sorting_curated/` contains selected good units. Read the steps below to run them
interactively or customize the pipeline.

## Standard Analysis Workflow

### 1. Preprocessing

Validate AP stream, calibration, channel order, probe geometry and segment boundaries
first. This filter/reference chain is not full IBL destriping. Apply ADC timing
correction only from valid acquisition metadata and reference each shank separately:

```python
rec = si.highpass_filter(recording, freq_min=400.0)
bad_channel_ids, channel_labels = si.detect_bad_channels(rec)
rec = rec.remove_channels(bad_channel_ids)
rec = si.phase_shift(rec)  # Requires valid inter_sample_shift property.
rec = si.common_reference(rec, operator="median", reference="global")  # Single shank only.
```

For multiple shanks, use the bundled `reference_by_shank` helper described in
[PREPROCESSING.md](#resource-f59060a1ac3dd659). Trace arrays are samples × channels;
`get_traces(return_in_uV=True)` needs calibrated gain/offset. The bundled commands
reject uncalibrated, empty or multisegment input instead of guessing.

Cache preprocessed data when storage and repeated use justify it:

```python
rec = rec.save(folder="preprocessed/", format="binary")
```

### 2. Check and correct drift

Always inspect drift before sorting:

```python
from spikeinterface.sortingcomponents.peak_detection import detect_peaks
from spikeinterface.sortingcomponents.peak_localization import localize_peaks

noise_levels = si.get_noise_levels(rec, return_in_uV=False)
peaks = detect_peaks(rec, method='locally_exclusive', method_kwargs={'noise_levels': noise_levels, 'detect_threshold': 5, 'radius_um': 50.0})
peak_locations = localize_peaks(rec, peaks, method="center_of_mass")

# Visualize the drift raster
si.plot_drift_raster_map(peaks=peaks, peak_locations=peak_locations,
                         recording=rec, clim=(-50, 50))
```

Apply correction if needed (presets: `rigid_fast`, `kilosort_like`,
`nonrigid_accurate`, `nonrigid_fast_and_accurate`, `dredge`, `dredge_fast`, `medicine`):

```python
rec_corrected = si.correct_motion(rec, preset="nonrigid_fast_and_accurate", folder="motion/")
```

### 3. Spike sorting

The calls below are illustrative until tested on the target recording and sorter.
Choose one drift-correction stage: externally corrected input uses
`do_correction=False` for Kilosort 2.5/3/4, or `apply_motion_correction=False`
for Spykingcircus2. These flags match SpikeInterface 0.105.0; inspect sorter
parameters when using another release. Uncorrected input can use sorter defaults.
A spread of peak depths across neurons is not a temporal drift estimate. The bundled
pipeline estimates/corrects motion when requested; inspect its saved motion output.


```python
# Kilosort4 (external install; CUDA recommended, CPU mode also supported)
sorting = si.run_sorter("kilosort4", rec_corrected, folder="ks4_output", do_correction=False)

# CPU alternatives (SC2/TDC2 need SI optional dependencies; MS5 needs mountainsort5)
sorting = si.run_sorter("spykingcircus2", rec_corrected, folder="sc2_output", apply_motion_correction=False)
sorting = si.run_sorter("tridesclous2", rec_corrected, folder="tdc2_output")
sorting = si.run_sorter("mountainsort5", rec_corrected, folder="ms5_output")

# External sorters can run in containers without local install
sorting = si.run_sorter("kilosort2_5", rec_corrected, folder="ks25_output", docker_image=True, do_correction=False)

print(si.installed_sorters())
```

> Note: `run_sorter` uses the `folder=` argument. The older `output_folder=` is deprecated.

### 4. Postprocessing

```python
analyzer = si.create_sorting_analyzer(sorting, rec_corrected, sparse=True,
                                      format="binary_folder", folder="analyzer/")

analyzer.compute("random_spikes", method="uniform", max_spikes_per_unit=500)
analyzer.compute("waveforms", ms_before=1.0, ms_after=2.0)
analyzer.compute("templates", operators=["average", "std"])
analyzer.compute("noise_levels")
analyzer.compute("spike_amplitudes")
analyzer.compute("amplitude_scalings")
analyzer.compute("correlograms", window_ms=50.0, bin_ms=1.0)
analyzer.compute("unit_locations", method="monopolar_triangulation")
analyzer.compute("template_similarity")

metric_names = ["firing_rate", "presence_ratio", "snr", "isi_violation", "amplitude_cutoff"]
analyzer.compute("quality_metrics", metric_names=metric_names)
metrics = analyzer.get_extension("quality_metrics").get_data()
```

### 5. Curation by metric thresholds

```python
# Example screen, not a guarantee of single-neuron isolation.
query = "(amplitude_cutoff < 0.1) & (isi_violations_ratio < 0.5) & (presence_ratio > 0.9)"
good_unit_ids = metrics.query(query).index.values
```

For reusable local screening with `allen` / legacy `ibl` / `strict` presets, use the
bundled `scripts/compute_metrics.py`. See
[references/AUTOMATED_CURATION.md](#resource-86e96031e862b3aa) for details and the
Bombcell / UnitMatch tools. The legacy `ibl` preset is not the IBL classifier.
Missing/nonfinite metrics remain `unsorted`, and boundary values fail the strict
thresholds. All bundled entry points now use the same screening criteria.

### 6. Model-based curation (UnitRefine)

SpikeInterface can apply pretrained machine-learning classifiers from Hugging Face via the
`spikeinterface.curation` module. The UnitRefine models were trained on real Neuropixels
data (V1, SC, ALM). The public model metadata currently requests SI 0.102.0 and
scikit-learn 1.4.2, with empty metric-parameter metadata; compatibility with this
0.105.0 environment is untested. Inspect model requirements/features first:

```python
import spikeinterface.curation as sc

# 1) noise vs neural
noise_labels = sc.model_based_label_units(
    sorting_analyzer=analyzer,
    repo_id="SpikeInterface/UnitRefine_noise_neural_classifier",
    trust_model=True,
    enforce_metric_params=True,
)
neural = analyzer.remove_units(noise_labels[noise_labels["prediction"] == "noise"].index)

# 2) single-unit (sua) vs multi-unit (mua) on the surviving units
sua_mua_labels = sc.model_based_label_units(
    sorting_analyzer=neural,
    repo_id="SpikeInterface/UnitRefine_sua_mua_classifier",
    trust_model=True,
    enforce_metric_params=True,
)
```

Each call returns a DataFrame with `prediction` and `probability` (confidence) per unit.
`trust_model=True` (or an explicit `trusted=[...]` list) is required to load the `.skops`
model — only load models from sources you trust. Parameter enforcement cannot
validate training settings absent from model metadata. Models trained on other brain
areas/datasets may not transfer; validate against a manually labelled subset.

### 7. AI-assisted curation (for uncertain units)

When running inside an agent such as Cursor or Claude Code, the agent can directly inspect
waveform/correlogram plots and suggest review questions — no API setup required. Generate plots
and ask the agent to assess isolation quality.

For programmatic vision-model access, **read API keys from the environment — never hardcode
credentials in analysis scripts** (they leak into version control and logs):

```python
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])  # set this in your shell, not in code
```

See [references/AI_CURATION.md](#resource-6a31ed9a5c25c91d) for the full pattern (rendering a
unit summary image, building the prompt, and retaining the response as advisory evidence).

### 8. Export results

```python
# Keep only good units, then export
analyzer_clean = analyzer.select_units(good_unit_ids, folder="analyzer_clean/", format="binary_folder")

# Phy for manual review
si.export_to_phy(analyzer_clean, output_folder="phy_export/",
                 compute_pc_features=True, compute_amplitudes=True)

# Figures report
si.export_report(analyzer_clean, "report/", format="png")

# Metrics table
metrics.to_csv("quality_metrics.csv")
```

SpikeInterface 0.105.0 has no `export_to_nwb` exporter. Use the source-specific
[NeuroConv NWBConverter workflow](https://neuroconv.readthedocs.io/en/main/user_guide/nwbconverter.html),
with session metadata, electrodes, calibration and aligned unit times; validate
the resulting NWB file. This optional conversion was not executed here.

SpikeInterface 0.105.0 has an observed `read_phy` bug for exported nonnumeric
unit IDs (`np.isnan` TypeError). Phy export preserves `cluster_si_unit_ids.tsv`;
keep that mapping and use a validated importer/fixed release for string-ID
readback. Numeric-ID Phy export/reload was tested on synthetic data.

## Common Pitfalls and Best Practices

1. **Inspect drift** before and after correction; no universal displacement cutoff proves quality.
2. **Use acquisition timing metadata** for ADC phase correction; do not assume NP2 needs none.
3. **Budget disk space** before caching with `rec.save(folder=...)`; retain original data.
4. **Check sorter requirements**; Kilosort4 supports CPU but CUDA is recommended at this scale.
5. **Review uncertain units** — automated/model-based curation is a starting point, not a verdict.
6. **Combine approaches** — thresholds for clear cases, model/AI for borderline units.
7. **Document thresholds and model repo IDs** for reproducibility.
8. **Export to Phy** for critical experiments — human oversight is valuable.

## Key Parameters to Adjust

### Preprocessing
- `freq_min`: highpass cutoff (300–400 Hz typical)
- `detect_bad_channels`: returns `(bad_channel_ids, channel_labels)`

### Motion Correction
- `preset`: `nonrigid_fast_and_accurate` (balanced), `nonrigid_accurate` (severe drift), `dredge` (validate on the experiment)

### Spike Sorting (Kilosort4)
- `batch_size`: samples per batch (60000 default)
- `nblocks`: drift blocks (increase for long, drifty recordings)
- `Th_universal` / `Th_learned`: detection thresholds (lower = more spikes)

### Quality Metrics
- `snr`: signal-to-noise cutoff (3–5 typical)
- `isi_violations_ratio`: refractory violations (0.01–0.5)
- `presence_ratio`: recording coverage (0.5–0.95)

## Bundled Resources

### scripts/explore_recording.py
Quick inspection of a recording (streams, channels, duration, bad channels):
```bash
python scripts/explore_recording.py /path/to/data
```

### scripts/preprocess_recording.py
Automated preprocessing:
```bash
python scripts/preprocess_recording.py /path/to/data --output preprocessed/
```

### scripts/run_sorting.py
Run spike sorting:
```bash
python scripts/run_sorting.py preprocessed/ --sorter kilosort4 --output sorting/
```

### scripts/compute_metrics.py
Compute quality metrics and apply curation:
```bash
python scripts/compute_metrics.py sorting/ preprocessed/ --output metrics/ --curation allen
```

### scripts/export_to_phy.py
Export to Phy for manual curation:
```bash
python scripts/export_to_phy.py metrics/analyzer --output phy_export/
```

### scripts/neuropixels_pipeline.py
Complete end-to-end pipeline (see [Quick Start](#full-pipeline-bundled-script)).

### assets/analysis_template.py
Complete, editable analysis template. Copy and customize:
```bash
cp assets/analysis_template.py my_analysis.py
# Copy scripts/ alongside it as neuropixels_scripts/ (template helper path)
# Edit the PARAMETERS section, then run
python my_analysis.py
```

## Detailed Reference Guides

| Topic | Reference |
|-------|-----------|
| Full workflow | [references/standard_workflow.md](#resource-18bce5582540246a) |
| API reference (SpikeInterface) | [references/api_reference.md](#resource-e29aeacd294b7670) |
| Plotting guide | [references/plotting_guide.md](#resource-983cfdaac33340ee) |
| Preprocessing | [references/PREPROCESSING.md](#resource-f59060a1ac3dd659) |
| Spike sorting | [references/SPIKE_SORTING.md](#resource-ec3c43a768120608) |
| Motion correction | [references/MOTION_CORRECTION.md](#resource-408ec41e82332c6d) |
| Quality metrics | [references/QUALITY_METRICS.md](#resource-5825924ce8a820bc) |
| Automated & model-based curation | [references/AUTOMATED_CURATION.md](#resource-86e96031e862b3aa) |
| AI-assisted curation | [references/AI_CURATION.md](#resource-6a31ed9a5c25c91d) |
| Waveform analysis | [references/ANALYSIS.md](#resource-66124201fb6e4e7c) |

## Installation

Requires Python ≥ 3.10. Using [uv](https://docs.astral.sh/uv/) is recommended.

```bash
# Core packages (SpikeInterface bundles the curation/model tooling)
uv pip install "spikeinterface==0.105.0" "probeinterface==0.4.0" "neo==0.14.5" numpy scipy pandas matplotlib numba scikit-learn

# Spike sorters
uv pip install kilosort          # Separate environment; follow upstream PyTorch/CUDA setup
# Spykingcircus2/Tridesclous2: install SI sorting extras in the chosen sorter environment
uv pip install mountainsort5     # Mountainsort5 (CPU)

# Model-based curation (UnitRefine) downloads from Hugging Face
uv pip install "huggingface_hub" skops

# Optional: AI-assisted visual curation
uv pip install anthropic

# Optional: IBL tools and Bombcell
uv pip install ibl-neuropixel ibllib bombcell
```

The tested core environment used Python 3.13 and the pins above; native sorters,
models and optional tool installations were not executed. Pin and record their
versions separately. SpikeInterface 0.105.0 still requires `zarr>=2.18,<3`.

## Project Structure

```
project/
├── raw_data/
│   └── recording_g0/
│       └── recording_g0_imec0/
│           ├── recording_g0_t0.imec0.ap.bin
│           └── recording_g0_t0.imec0.ap.meta
├── preprocessed/           # Saved preprocessed recording
├── motion/                 # Motion estimation results
├── sorting_output/         # Spike sorter output
├── analyzer/               # SortingAnalyzer (waveforms, metrics)
├── phy_export/             # For manual curation
├── ai_curation/            # AI analysis reports
└── results/
    ├── quality_metrics.csv
    ├── curation_labels.json
    └── output.nwb
```

## Additional Resources

- **SpikeInterface Docs**: https://spikeinterface.readthedocs.io/
- **Neuropixels Tutorial**: https://spikeinterface.readthedocs.io/en/stable/how_to/analyze_neuropixels.html
- **Model-based Curation Tutorial**: https://spikeinterface.readthedocs.io/en/stable/tutorials/curation/plot_1_automated_curation.html
- **UnitRefine Models (Hugging Face)**: https://huggingface.co/SpikeInterface
- **Kilosort4 GitHub**: https://github.com/MouseLand/Kilosort
- **IBL Neuropixel Tools**: https://github.com/int-brain-lab/ibl-neuropixel
- **Allen Institute ecephys**: https://github.com/AllenInstitute/ecephys_spike_sorting
- **Bombcell (Automated QC)**: https://github.com/Julie-Fabre/bombcell
- **Awesome Neuropixels**: https://github.com/Julie-Fabre/awesome_neuropixels


## Runtime notes

### Environment and dependencies

Requires Python 3.10+ with SpikeInterface, ProbeInterface, Neo, NumPy, SciPy, pandas, matplotlib, numba and scikit-learn. Optional sorters and models need separate dependencies and network access.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "openclaw": {
    "primaryEnv": "ANTHROPIC_API_KEY",
    "envVars": [
      {
        "name": "ANTHROPIC_API_KEY",
        "required": false,
        "description": "For optional Claude API calls."
      }
    ]
  }
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/analysis_template.py`](#resource-a5dda96847faeedb)
- [`references/AI_CURATION.md`](#resource-6a31ed9a5c25c91d)
- [`references/ANALYSIS.md`](#resource-66124201fb6e4e7c)
- [`references/AUTOMATED_CURATION.md`](#resource-86e96031e862b3aa)
- [`references/MOTION_CORRECTION.md`](#resource-408ec41e82332c6d)
- [`references/PREPROCESSING.md`](#resource-f59060a1ac3dd659)
- [`references/QUALITY_METRICS.md`](#resource-5825924ce8a820bc)
- [`references/SPIKE_SORTING.md`](#resource-ec3c43a768120608)
- [`references/api_reference.md`](#resource-e29aeacd294b7670)
- [`references/plotting_guide.md`](#resource-983cfdaac33340ee)
- [`references/standard_workflow.md`](#resource-18bce5582540246a)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/compute_metrics.py`](#resource-7b49b64d098de1bc)
- [`scripts/explore_recording.py`](#resource-9c752b72e41cfd62)
- [`scripts/export_to_phy.py`](#resource-ecf152e6f77246c6)
- [`scripts/neuropixels_pipeline.py`](#resource-e9369f4efa8c9356)
- [`scripts/preprocess_recording.py`](#resource-4df5a2abc427fa16)
- [`scripts/run_sorting.py`](#resource-3a657697bd1290dc)

<a id="resource-a5dda96847faeedb"></a>

### `assets/analysis_template.py`

<!-- embedded-resource: {"path":"assets/analysis_template.py","encoding":"utf-8","bytes":9547,"sha256":"ca24aeed6706f0b6952163f01fab112ca7892f3971a65e8bbed831f917c64e7d"} -->
````python
#!/usr/bin/env python
"""
Neuropixels Analysis Template

Complete analysis workflow from raw data to curated units.
Illustrative template: copy, customize, and validate on your own recording and sorter.

Usage:
    1. Copy this file to your analysis directory
    2. Copy the skill scripts/ alongside it as neuropixels_scripts/
    3. Update the PARAMETERS section
    4. Run: python analysis_template.py
"""

# =============================================================================
# PARAMETERS - Customize these for your analysis
# =============================================================================

# Input/Output paths
DATA_PATH = '/path/to/your/spikeglx/data/'
OUTPUT_DIR = 'analysis_output/'
DATA_FORMAT = 'spikeglx'  # 'spikeglx', 'openephys', or 'nwb'
STREAM_NAME = 'imec0.ap'    # Select the exact AP stream discovered in acquisition metadata

# Preprocessing parameters
FREQ_MIN = 300           # Highpass filter (Hz)
FREQ_MAX = 6000          # Lowpass filter (Hz)
APPLY_PHASE_SHIFT = True
APPLY_CMR = True
DETECT_BAD_CHANNELS = True

# Motion correction
CORRECT_MOTION = True
MOTION_PRESET = 'nonrigid_accurate'  # 'kilosort_like', 'nonrigid_fast_and_accurate'

# Spike sorting
SORTER = 'kilosort4'     # 'kilosort4', 'spykingcircus2', 'mountainsort5'
SORTER_PARAMS = {
    'batch_size': 30000,
    'nblocks': 1,        # Internal Kilosort correction only when CORRECT_MOTION=False
}

# Quality metrics and curation
CURATION_METHOD = 'allen'  # 'allen', 'ibl', 'strict'

# Processing
N_JOBS = -1              # -1 = all cores

# =============================================================================
# ANALYSIS PIPELINE - Usually no need to modify below
# =============================================================================

from pathlib import Path
import json
import sys

# When used inside this skill, use ../scripts; when copied, use the bundled copy.
script_dir = Path(__file__).resolve().parents[1] / "scripts"
if not (script_dir / "compute_metrics.py").is_file():
    script_dir = Path(__file__).resolve().parent / "neuropixels_scripts"
sys.path.insert(0, str(script_dir))
from compute_metrics import curate_units, METRIC_NAMES
from _common import validate_recording, apply_phase_correction, reference_by_shank

import spikeinterface.full as si
from spikeinterface.exporters import export_to_phy


def main():
    """Run the full analysis pipeline."""

    output_path = Path(OUTPUT_DIR)
    output_path.mkdir(parents=True, exist_ok=True)

    # =========================================================================
    # 1. LOAD DATA
    # =========================================================================
    print("=" * 60)
    print("1. LOADING DATA")
    print("=" * 60)

    if DATA_FORMAT == 'spikeglx':
        recording = si.read_spikeglx(DATA_PATH, stream_name=STREAM_NAME)
    elif DATA_FORMAT == 'openephys':
        recording = si.read_openephys(DATA_PATH, stream_name=STREAM_NAME)
    elif DATA_FORMAT == 'nwb':
        recording = si.read_nwb(DATA_PATH)
    else:
        raise ValueError(f"Unknown format: {DATA_FORMAT}")

    validate_recording(recording)
    si.set_global_job_kwargs(n_jobs=N_JOBS, chunk_duration="1s")

    print(f"Recording: {recording.get_num_channels()} channels")
    print(f"Duration: {recording.get_total_duration():.1f} seconds")
    print(f"Sampling rate: {recording.get_sampling_frequency()} Hz")

    # =========================================================================
    # 2. PREPROCESSING
    # =========================================================================
    print("\n" + "=" * 60)
    print("2. PREPROCESSING")
    print("=" * 60)

    rec = recording

    # Bandpass filter
    print(f"Applying bandpass filter ({FREQ_MIN}-{FREQ_MAX} Hz)...")
    rec = si.bandpass_filter(rec, freq_min=FREQ_MIN, freq_max=FREQ_MAX)

    # Phase shift correction
    if APPLY_PHASE_SHIFT:
        print("Applying phase shift correction...")
        rec = apply_phase_correction(rec)

    # Bad channel detection
    if DETECT_BAD_CHANNELS:
        print("Detecting bad channels...")
        bad_ids, _ = si.detect_bad_channels(rec)
        if len(bad_ids) > 0:
            print(f"  Removing {len(bad_ids)} bad channels")
            rec = rec.remove_channels(bad_ids)

    # Common median reference
    if APPLY_CMR:
        print("Applying common median reference...")
        rec = reference_by_shank(rec)

    # Save preprocessed
    print("Saving preprocessed recording...")
    rec = rec.save(folder=output_path / 'preprocessed', n_jobs=N_JOBS)

    # =========================================================================
    # 3. MOTION CORRECTION
    # =========================================================================
    if CORRECT_MOTION:
        print("\n" + "=" * 60)
        print("3. MOTION CORRECTION")
        print("=" * 60)

        print(f"Estimating and correcting motion (preset: {MOTION_PRESET})...")
        rec = si.correct_motion(
            rec,
            preset=MOTION_PRESET,
            folder=output_path / 'motion',
        )

    # =========================================================================
    # 4. SPIKE SORTING
    # =========================================================================
    print("\n" + "=" * 60)
    print("4. SPIKE SORTING")
    print("=" * 60)

    print(f"Running {SORTER}...")
    sorter_params = SORTER_PARAMS.copy()
    if CORRECT_MOTION:
        # Disable the sorter's own motion stage after external interpolation.
        if SORTER in {"kilosort2_5", "kilosort3", "kilosort4"}:
            sorter_params["do_correction"] = False
        elif SORTER == "spykingcircus2":
            sorter_params["apply_motion_correction"] = False
    sorting = si.run_sorter(
        SORTER,
        rec,
        folder=output_path / f'{SORTER}_output',
        verbose=True,
        **sorter_params,
    )

    print(f"Found {len(sorting.unit_ids)} units")

    # =========================================================================
    # 5. POSTPROCESSING
    # =========================================================================
    print("\n" + "=" * 60)
    print("5. POSTPROCESSING")
    print("=" * 60)

    print("Creating SortingAnalyzer...")
    analyzer = si.create_sorting_analyzer(
        sorting,
        rec,
        format='binary_folder',
        folder=output_path / 'analyzer',
        sparse=True,
    )

    print("Computing extensions...")
    analyzer.compute('random_spikes', max_spikes_per_unit=500)
    analyzer.compute('waveforms', ms_before=1.0, ms_after=2.0)
    analyzer.compute('templates', operators=['average', 'std'])
    analyzer.compute('noise_levels')
    analyzer.compute('spike_amplitudes')
    analyzer.compute('amplitude_scalings')
    analyzer.compute('correlograms', window_ms=50.0, bin_ms=1.0)
    analyzer.compute('unit_locations', method='monopolar_triangulation')

    # =========================================================================
    # 6. QUALITY METRICS
    # =========================================================================
    print("\n" + "=" * 60)
    print("6. QUALITY METRICS")
    print("=" * 60)

    print("Computing quality metrics...")
    metrics = si.compute_quality_metrics(
        analyzer,
        metric_names=METRIC_NAMES,
        n_jobs=N_JOBS,
    )

    metrics.to_csv(output_path / 'quality_metrics.csv')
    print(f"Saved metrics to: {output_path / 'quality_metrics.csv'}")

    # Print summary
    print("\nMetrics summary:")
    for col in ['snr', 'isi_violations_ratio', 'presence_ratio', 'firing_rate']:
        if col in metrics.columns:
            print(f"  {col}: {metrics[col].median():.4f} (median)")

    # =========================================================================
    # 7. CURATION
    # =========================================================================
    print("\n" + "=" * 60)
    print("7. CURATION")
    print("=" * 60)

    labels = curate_units(metrics, method=CURATION_METHOD)

    # Save labels
    with open(output_path / 'curation_labels.json', 'w') as f:
        json.dump({str(uid): label for uid, label in labels.items()}, f, indent=2)

    # Count
    good_count = sum(1 for v in labels.values() if v == 'good')
    mua_count = sum(1 for v in labels.values() if v == 'mua')
    noise_count = sum(1 for v in labels.values() if v == 'noise')

    print(f"\nCuration results:")
    print(f"  Good: {good_count}")
    print(f"  MUA: {mua_count}")
    print(f"  Noise: {noise_count}")
    print(f"  Total: {len(labels)}")

    # =========================================================================
    # 8. EXPORT
    # =========================================================================
    print("\n" + "=" * 60)
    print("8. EXPORT")
    print("=" * 60)

    analyzer.sorting.set_property('curation_label', [labels[uid] for uid in analyzer.sorting.unit_ids])
    good_ids = [uid for uid, label in labels.items() if label == 'good']
    sorting.select_units(good_ids).save(folder=output_path / 'sorting_curated')
    print("Exporting all units with screening labels to Phy...")
    export_to_phy(
        analyzer,
        output_folder=output_path / 'phy_export',
        copy_binary=True,
        additional_properties=['curation_label'],
    )

    print(f"\nAnalysis complete!")
    print(f"Results saved to: {output_path}")
    print(f"\nTo open in Phy:")
    print(f"  phy template-gui {output_path / 'phy_export' / 'params.py'}")


if __name__ == '__main__':
    main()

````

<a id="resource-6a31ed9a5c25c91d"></a>

### `references/AI_CURATION.md`

<!-- embedded-resource: {"path":"references/AI_CURATION.md","encoding":"utf-8","bytes":6507,"sha256":"1c224f1921f8e6055cd4e5ece8db594d9b9728a8449f28d3f2ff121f88e15d4b"} -->
````markdown
# AI-Assisted Curation Reference

Use vision-language models to analyze spike-sorting visualizations for borderline units,
complementing quantitative quality metrics. Reviewed 2026-10-01; HTTP payloads
are documentation-verified only. No paid API calls or scientific classification
validation were performed. Visual suggestions must not auto-accept units.

```
Traditional:  Metrics → Threshold → Labels
AI-Assisted:  Metrics → Render plots → Vision suggestion → Human review → Labels
```

> **Credential safety:** never hardcode API keys in analysis scripts — they end up in
> version control and logs. Read them from environment variables that you set in your shell
> (e.g. `export ANTHROPIC_API_KEY=...`). All examples below follow this pattern.

## Agent integration (no API key needed)

When you run this skill inside an agent (Cursor, Claude Code, etc.), the agent can inspect
images directly. Generate a unit summary figure and ask the agent to assess it:

```python
import spikeinterface.widgets as sw
import matplotlib.pyplot as plt

sw.plot_unit_summary(analyzer, unit_id=0)
plt.savefig("unit_0_summary.png", dpi=150, bbox_inches="tight")
# Then ask the agent: "Is unit 0 a well-isolated single unit, MUA, or noise? Consider
# waveform consistency, the refractory gap in the autocorrelogram, and amplitude stability."
```

The agent can assess waveform shape/consistency, refractory-period violations, amplitude
stability over time, and overall isolation quality.

## Programmatic API access

### Render a unit summary image

```python
import io, base64
import matplotlib.pyplot as plt
import spikeinterface.widgets as sw

def render_unit_image(analyzer, unit_id) -> str:
    """Return a base64-encoded PNG summary for one unit."""
    fig = plt.figure(figsize=(12, 8))
    sw.plot_unit_summary(analyzer, unit_id=unit_id, figure=fig)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("utf-8")
```

### Anthropic (Claude) example

```python
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])  # set in shell, not in code

PROMPT = (
    "You are an expert electrophysiologist curating a spike-sorted unit. "
    "Based on the waveform, template, autocorrelogram, amplitude-over-time, and ISI "
    "histogram, classify this unit as exactly one of: good (well-isolated single unit), "
    "mua (multi-unit), or noise. Reply with the label and a one-sentence justification."
)

def analyze_unit_visually(analyzer, unit_id, model=None):
    model = model or os.environ["ANTHROPIC_VISION_MODEL"]
    img_b64 = render_unit_image(analyzer, unit_id)
    msg = client.messages.create(
        model=model,
        max_tokens=300,
        messages=[{
            "role": "user",
            "content": [
                {"type": "image",
                 "source": {"type": "base64", "media_type": "image/png", "data": img_b64}},
                {"type": "text", "text": PROMPT},
            ],
        }],
    )
    return "\n".join(block.text for block in msg.content if block.type == "text")

print(analyze_unit_visually(analyzer, unit_id=0))
```

### OpenAI example

```python
import os
from openai import OpenAI

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

def analyze_unit_visually_openai(analyzer, unit_id, model=None):
    model = model or os.environ["OPENAI_VISION_MODEL"]
    img_b64 = render_unit_image(analyzer, unit_id)
    resp = client.responses.create(
        model=model,
        input=[{
            "role": "user",
            "content": [
                {"type": "input_text", "text": PROMPT},
                {"type": "input_image", "image_url": f"data:image/png;base64,{img_b64}"},
            ],
        }],
    )
    return resp.output_text
```

> Model names change frequently. Use your provider's current vision-capable model
> (e.g. a current Claude or GPT multimodal model) rather than an old preview ID.

## Cost optimization: only call the model on uncertain units

```python
uncertain = metrics.query(
    "snr > 2 and snr < 8 and isi_violations_ratio > 0.001 and isi_violations_ratio < 0.1"
).index.tolist()

ai_labels = {}
for uid in uncertain:
    ai_labels[uid] = analyze_unit_visually(analyzer, uid)
```

## Keep advisory responses separate

Store unit ID, image hash, model ID, prompt, returned text and reviewer decision.
Do not use arbitrary model prose as a curation label or interpret its stated
confidence as a calibrated isolation probability. AI cannot establish ground truth
from a summary image; inspect omitted channels, epochs and neighboring units.

## What each panel tells you

| Panel | Content | What to look for |
|-------|---------|------------------|
| Waveforms | Individual spike waveforms | Consistency, shape |
| Template | Mean ± std | Clean negative peak, physiological shape |
| Autocorrelogram | Spike timing | Gap at 0 ms (refractory period) |
| Amplitudes | Amplitude over time | Stability, no drift |
| ISI histogram | Inter-spike intervals | Refractory gap < ~1.5 ms |

## Best Practices

1. **Use AI for uncertain cases** — don't spend API calls on obvious good/noise units.
2. **Combine with metrics and model-based curation** — AI supplements, not replaces,
   quantitative measures (see [AUTOMATED_CURATION.md](AUTOMATED_CURATION.md)).
3. **Keep a human in the loop** for important analyses.
4. **Record reasoning** for each decision for reproducibility.
5. **Never commit credentials** — keep keys in environment variables.

## References

- [Anthropic Vision API](https://platform.claude.com/docs/en/build-with-claude/vision)
- [OpenAI Vision/Images](https://developers.openai.com/api/docs/guides/images-vision)
- [SpikeInterface model-based curation](https://spikeinterface.readthedocs.io/en/stable/tutorials/curation/plot_1_automated_curation.html)
- [SpikeAgent](https://github.com/SpikeAgent/SpikeAgent) — AI-powered spike-sorting assistant

Anthropic uses authenticated `POST /v1/messages` with image source `{type: base64,
media_type: image/png, data: ...}` plus text content; the SDK handles its API key
and version header. OpenAI uses bearer-authenticated `POST /v1/responses` with
`input_image.image_url` containing a PNG data URL; read `output_text`. These are
single-response calls without pagination. Select a provider-supported vision model
explicitly through the environment; model access and limits depend on the account.

````

<a id="resource-66124201fb6e4e7c"></a>

### `references/ANALYSIS.md`

<!-- embedded-resource: {"path":"references/ANALYSIS.md","encoding":"utf-8","bytes":11384,"sha256":"d1cf927d7eb3ce9873f79d37c6ebf553f10f4e8c16f54615ab2cab79778e289e"} -->
````markdown
# Post-Processing & Analysis Reference

Targets SI 0.105.0 (reviewed 2026-10-01). Recording-dependent examples are illustrative.
Use [QUALITY_METRICS.md](QUALITY_METRICS.md) for metric dependencies and caveats;
result columns below are not necessarily computation names.

## Sorting Analyzer

The `SortingAnalyzer` is the central object for post-processing.

### Create Analyzer
```python
import spikeinterface.full as si

# Create analyzer
analyzer = si.create_sorting_analyzer(
    sorting,
    recording,
    sparse=True,                    # Use sparse representation
    format='binary_folder',         # Storage format
    folder='analyzer_output'        # Save location
)
```

### Compute Extensions
```python
# Compute all standard extensions
analyzer.compute('random_spikes')       # Random spike selection
analyzer.compute('waveforms')           # Extract waveforms
analyzer.compute('templates')           # Compute templates
analyzer.compute('noise_levels')        # Noise estimation
analyzer.compute('principal_components')  # PCA
analyzer.compute('spike_amplitudes')
analyzer.compute('amplitude_scalings')    # Amplitude per spike
analyzer.compute('correlograms')        # Auto/cross correlograms
analyzer.compute('unit_locations')      # Unit locations
analyzer.compute('spike_locations')     # Per-spike locations
analyzer.compute('template_similarity') # Template similarity matrix
analyzer.compute('quality_metrics', metric_names=['snr', 'isi_violation', 'presence_ratio', 'amplitude_cutoff', 'firing_rate'])     # Quality metrics

# Or compute multiple at once
analyzer.compute([
    'random_spikes', 'waveforms', 'templates', 'noise_levels',
    'principal_components', 'spike_amplitudes', 'amplitude_scalings', 'correlograms',
    'unit_locations', 'quality_metrics'
])
```

### Save and Load
```python
# Save
analyzer.save_as(folder='analyzer_saved', format='binary_folder')

# Load
analyzer = si.load_sorting_analyzer('analyzer_saved')
```

## Quality Metrics

### Compute Metrics
```python
analyzer.compute('quality_metrics', metric_names=['snr', 'isi_violation', 'presence_ratio', 'amplitude_cutoff', 'firing_rate'])
qm = analyzer.get_extension('quality_metrics').get_data()
print(qm)
```

### Available Metrics

| Metric | Description | Good Values |
|--------|-------------|-------------|
| `snr` | Signal-to-noise ratio | > 5 |
| `isi_violations_ratio` | Rate-normalized ISI ratio | < 0.01 (not 1%) |
| `isi_violations_count` | ISI violation count | Low |
| `presence_ratio` | Fraction of recording with spikes | > 0.9 |
| `firing_rate` | Spikes per second | 0.1-50 Hz |
| `amplitude_cutoff` | Estimated missed spikes | < 0.1 |
| `amplitude_median` | Median spike amplitude | - |
| `amplitude_cv` | Coefficient of variation | < 0.5 |
| `drift_ptp` | Peak-to-peak drift (um) | < 40 |
| `drift_std` | Standard deviation of drift | < 10 |
| `drift_mad` | Median absolute deviation | < 10 |
| `sliding_rp_violation` | Sliding refractory period | < 0.05 |
| `sync_spike_2` | Synchrony with other units | < 0.5 |
| `isolation_distance` | Mahalanobis distance | > 20 |
| `l_ratio` | L-ratio (isolation) | < 0.1 |
| `d_prime` | Discriminability | > 5 |
| `nn_hit_rate` | Nearest neighbor hit rate | > 0.9 |
| `nn_miss_rate` | Nearest neighbor miss rate | < 0.1 |
| `silhouette_score` | Cluster silhouette | > 0.5 |

### Compute Specific Metrics
```python
analyzer.compute(
    'quality_metrics',
    metric_names=['snr', 'isi_violation', 'presence_ratio', 'firing_rate']
)
```

### Custom Quality Thresholds
```python
qm = analyzer.get_extension('quality_metrics').get_data()

# Define quality criteria
quality_criteria = {
    'snr': ('>', 5),
    'isi_violations_ratio': ('<', 0.01),
    'presence_ratio': ('>', 0.9),
    'firing_rate': ('>', 0.1),
    'amplitude_cutoff': ('<', 0.1),
}

# Filter good units
good_units = qm.query(
    "(snr > 5) & (isi_violations_ratio < 0.01) & (presence_ratio > 0.9)"
).index.tolist()

print(f"Good units: {len(good_units)}/{len(qm)}")
```

## Waveforms & Templates

### Extract Waveforms
```python
analyzer.compute('random_spikes', max_spikes_per_unit=500, seed=42)
analyzer.compute('waveforms', ms_before=1.5, ms_after=2.5)

# Get waveforms for a unit
waveforms = analyzer.get_extension('waveforms').get_waveforms_one_unit(unit_id=0)
print(f"Shape: {waveforms.shape}")  # (n_spikes, n_samples, n_channels)
```

### Compute Templates
```python
analyzer.compute('templates', operators=['average', 'std', 'median'])

# Get template
templates_ext = analyzer.get_extension('templates')
template = templates_ext.get_unit_template(unit_id=0, operator='average')
```

### Template Similarity
```python
analyzer.compute('template_similarity')
sim = analyzer.get_extension('template_similarity').get_data()
# Matrix of cosine similarities between templates
```

## Unit Locations

### Compute Locations
```python
analyzer.compute('unit_locations', method='monopolar_triangulation')
locations = analyzer.get_extension('unit_locations').get_data()
print(locations)  # x, y coordinates per unit
```

### Spike Locations
```python
analyzer.compute('spike_locations', method='center_of_mass')
spike_locs = analyzer.get_extension('spike_locations').get_data()
```

### Location Methods
- `'center_of_mass'` - Fast, less accurate
- `'monopolar_triangulation'` - More accurate, slower
- `'grid_convolution'` - Good balance

## Correlograms

### Auto-correlograms
```python
analyzer.compute('correlograms', window_ms=50, bin_ms=1)
correlograms, bins = analyzer.get_extension('correlograms').get_data()

# correlograms shape: (n_units, n_units, n_bins)
# Auto-correlogram for unit i: correlograms[i, i, :]
# Cross-correlogram units i,j: correlograms[i, j, :]
```

## Visualization

### Probe Map
```python
si.plot_probe_map(recording, with_channel_ids=True)
```

### Unit Templates
```python
# All units
si.plot_unit_templates(analyzer)

# Specific units
si.plot_unit_templates(analyzer, unit_ids=[0, 1, 2])
```

### Waveforms
```python
# Plot waveforms with template
si.plot_unit_waveforms(analyzer, unit_ids=[0])

# Waveform density
si.plot_unit_waveforms_density_map(analyzer, unit_ids=[0])
```

### Raster Plot
```python
si.plot_rasters(sorting, time_range=(0, 10))  # First 10 seconds
```

### Amplitudes
```python
analyzer.compute('spike_amplitudes')
analyzer.compute('amplitude_scalings')
si.plot_amplitudes(analyzer)

# Distribution
si.plot_all_amplitudes_distributions(analyzer)
```

### Correlograms
```python
# Auto-correlograms
si.plot_autocorrelograms(analyzer, unit_ids=[0, 1, 2])

# Cross-correlograms
si.plot_crosscorrelograms(analyzer, unit_ids=[0, 1])
```

### Quality Metrics
```python
# Summary plot
si.plot_quality_metrics(analyzer)

# Specific metric distribution
import matplotlib.pyplot as plt
qm = analyzer.get_extension('quality_metrics').get_data()
plt.hist(qm['snr'], bins=50)
plt.xlabel('SNR')
plt.ylabel('Count')
```

### Unit Locations on Probe
```python
si.plot_unit_locations(analyzer)
```

### Drift Map
```python
analyzer.compute("spike_locations", method="center_of_mass")
si.plot_drift_raster_map(sorting_analyzer=analyzer)
```

### Summary Plot
```python
# Comprehensive unit summary
si.plot_unit_summary(analyzer, unit_id=0)
```

## LFP Analysis

### Load LFP Data
```python
lfp = si.read_spikeglx('/path/to/data', stream_name='imec0.lf')
print(f"LFP: {lfp.get_sampling_frequency()} Hz")
```

### Basic LFP Processing
```python
# Downsample if needed
lfp_ds = si.resample(lfp, resample_rate=1000)

# Common average reference
lfp_car = si.common_reference(lfp_ds, reference='global', operator='median')
```

### Extract LFP Traces
```python
import numpy as np

# Get traces (samples x channels), in calibrated microvolts
traces = lfp.get_traces(start_frame=0, end_frame=min(30000, lfp.get_num_samples()), return_in_uV=True)

# Specific channels
traces = lfp.get_traces(channel_ids=[0, 1, 2])
```

### Spectral Analysis
```python
from scipy import signal
import matplotlib.pyplot as plt

# Get single channel
trace = lfp.get_traces(channel_ids=[lfp.channel_ids[0]],
                       end_frame=min(lfp.get_num_samples(), int(60 * lfp.get_sampling_frequency())),
                       return_in_uV=True).flatten()
fs = lfp.get_sampling_frequency()

# Power spectrum
freqs, psd = signal.welch(trace, fs, nperseg=4096)
plt.semilogy(freqs, psd)
plt.xlabel('Frequency (Hz)')
plt.ylabel('PSD (uV squared / Hz)')
plt.xlim(0, 100)
```

### Spectrogram
```python
f, t, Sxx = signal.spectrogram(trace, fs, nperseg=2048, noverlap=1024)
plt.pcolormesh(t, f, 10*np.log10(Sxx), shading='gouraud')
plt.ylabel('Frequency (Hz)')
plt.xlabel('Time (s)')
plt.ylim(0, 100)
plt.colorbar(label='Power (dB)')
```

## Export Formats

### Export to Phy
```python
si.export_to_phy(
    analyzer,
    output_folder='phy_export',
    compute_pc_features=True,
    compute_amplitudes=True,
    copy_binary=True
)
# Then: phy template-gui phy_export/params.py
```

### Export to NWB

There is no `spikeinterface.exporters.export_to_nwb` in SI 0.105.0.
Use [NeuroConv's NWBConverter](https://neuroconv.readthedocs.io/en/main/user_guide/nwbconverter.html)
with the source recording and sorting interfaces, then validate the NWB output.
Supply session identity, timezone-aware start time, electrode/probe metadata,
calibration, and a shared clock for ElectricalSeries and units. A units-only
conversion does not preserve raw voltage/electrode metadata automatically. This
optional workflow is documentation-verified, not executed by the bundled scripts.

### Export Report
```python
si.export_report(
    analyzer,
    output_folder='report',
    remove_if_exists=True,
    format='png'
)
```

## Complete Analysis Pipeline

```python
import spikeinterface.full as si

def analyze_sorting(recording, sorting, output_dir):
    """Complete post-processing pipeline."""

    # Create analyzer
    analyzer = si.create_sorting_analyzer(
        sorting, recording,
        sparse=True, format='binary_folder',
        folder=f'{output_dir}/analyzer'
    )

    # Compute all extensions
    print("Computing extensions...")
    analyzer.compute(['random_spikes', 'waveforms', 'templates', 'noise_levels'])
    analyzer.compute(['principal_components', 'spike_amplitudes', 'amplitude_scalings'])
    analyzer.compute(['correlograms', 'unit_locations', 'template_similarity'])
    analyzer.compute('quality_metrics', metric_names=['snr', 'isi_violation', 'presence_ratio', 'amplitude_cutoff', 'firing_rate'])

    # Get quality metrics
    qm = analyzer.get_extension('quality_metrics').get_data()

    # Filter good units
    good_units = qm.query(
        "(snr > 5) & (isi_violations_ratio < 0.01) & (presence_ratio > 0.9)"
    ).index.tolist()

    print(f"Quality filtering: {len(good_units)}/{len(qm)} units passed")

    # Export
    si.export_to_phy(analyzer, f'{output_dir}/phy')
    si.export_report(analyzer, f'{output_dir}/report')

    # Save metrics
    qm.to_csv(f'{output_dir}/quality_metrics.csv')

    return analyzer, qm, good_units

# Usage
analyzer, qm, good_units = analyze_sorting(recording, sorting, 'output/')
```

SpikeInterface 0.105.0 has an observed `read_phy` bug for exported nonnumeric
unit IDs (`np.isnan` TypeError). Phy export preserves `cluster_si_unit_ids.tsv`;
keep that mapping and use a validated importer/fixed release for string-ID
readback. Numeric-ID Phy export/reload was tested on synthetic data.

````

<a id="resource-86e96031e862b3aa"></a>

### `references/AUTOMATED_CURATION.md`

<!-- embedded-resource: {"path":"references/AUTOMATED_CURATION.md","encoding":"utf-8","bytes":6404,"sha256":"3dbc23c62b1c8817e44ab804ab63aa6a0c3086963189a68037b7fa58f41cafcf"} -->
````markdown
# Automated and model-assisted curation

Reviewed 2026-10-01 against SpikeInterface 0.105.0 and the linked upstream
workflows. Threshold screening is tested on synthetic metrics. UnitRefine,
Bombcell and UnitMatch were checked against documentation/source only; no model
download, prediction, or real-data classification was run.

## Reproducible threshold screening

Compute dependencies and metrics in [QUALITY_METRICS.md](QUALITY_METRICS.md), then
use `scripts/compute_metrics.py` or its `curate_units` function. The `allen`,
legacy `ibl`, and `strict` names denote **local presets**, not complete Allen/IBL
pipelines. Missing/nonfinite evidence remains `unsorted`. Keep full metrics, labels,
parameters and original units alongside any selected subset. Validate a sample
of accepted and rejected units manually; visual consensus is not ground truth.

## UnitRefine

The SpikeInterface curation module can load classifiers hosted on Hugging Face.
The two UnitRefine models separate noise/neural, then SUA/MUA. Their required
feature set and extraction parameters are part of the trained model contract.

```python
import spikeinterface.curation as sc

# Prerequisite: analyzer extensions and metrics match the model's model_info.json.
# Inspect the upstream model card before explicitly trusting its serialized types.
labels = sc.model_based_label_units(
    sorting_analyzer=analyzer,
    repo_id="SpikeInterface/UnitRefine_noise_neural_classifier",
    trust_model=True,
    enforce_metric_params=True,
)
# labels is a DataFrame: prediction and probability, indexed by unit ID.
neural = analyzer.remove_units(labels.index[labels["prediction"] == "noise"])
sua_mua = sc.model_based_label_units(
    sorting_analyzer=neural,
    repo_id="SpikeInterface/UnitRefine_sua_mua_classifier",
    trust_model=True,
    enforce_metric_params=True,
)
```

The checked public model metadata specifies SI 0.102.0 and scikit-learn 1.4.2;
`metric_params` is empty for both repositories, so enforcement cannot establish
training-parameter equivalence. Prediction compatibility with 0.105.0 was not tested.
Before using the example, inspect the model card/feature names and compute the
required quality/template metrics, including `spike_locations`/PCA dependencies
when called for. Missing features and version differences must be resolved, not
imputed silently. SI 0.104+ changed template-metric naming (the loader includes compatibility mappings): old UnitRefine models
can request names from an older release. Use the model's compatible environment
or validated feature mapping; do not rename incompatible quantities to satisfy a
column check. `sc.load_model(repo_id=..., trusted=[...])` returns `(model, model_info)`.
`trust_model=True` trusts serialized model types; it is an explicit trust decision,
not a routine security bypass. Record repository revision/download hashes, software
versions, feature extraction settings and classifier probabilities. Probability
is not guaranteed calibrated confidence on a new probe, brain region or animal.

## Bombcell

Install `bombcell` in its own environment (upstream examples use Python 3.11).
Use the current acquisition-specific demo to configure raw-data layout, scaling,
sync channels, sample rate and Kilosort outputs. The checked Python workflow is:

```python
from pathlib import Path
import bombcell as bc

ks_dir = "kilosort_output/"
param = bc.get_default_parameters(ks_dir, raw_file="recording.ap.bin",
                                  meta_file="recording.ap.meta", kilosort_version=4)
quality_metrics, param, unit_type, unit_type_string = bc.run_bombcell(
    ks_dir, Path(ks_dir) / "bombcell", param,
)
```

This is source-verified and illustrative. The return is a four-value tuple, not a
`results["unit_labels"]` dictionary; the raw binary is configured in `param`, not
passed as the second `run_bombcell` argument. There is no verified
`run_bombcell_phy` convenience API. Do not assume any generic Phy export contains
every required Kilosort array/raw waveform field. Join classifications by the
original cluster ID, never row position. Inspect the actual label mapping and
`splitGoodAndMua_NonSomatic` setting: non-somatic waveforms can be separated from
noise, MUA and single somatic units. Waveform classes alone do not prove cell type.

## UnitMatch

The current Python distribution/import is **UnitMatchPy**, not `unitmatch` or
`from unitmatch import UnitMatch`. Its official notebooks use modules such as
`UnitMatchPy.utils`, `UnitMatchPy.overlord`, `UnitMatchPy.bayes_functions` and
`UnitMatchPy.assign_unique_id`. Follow the [current example notebook](https://github.com/EnnyvanBeest/UnitMatch/blob/main/UnitMatchPy/Demo%20Notebooks/UMPy_example.ipynb)
with per-unit raw waveforms, channel positions, session indices and curated IDs.
Do not invent a `UnitMatch(...).run()` interface.

Cross-session matching is probabilistic: keep the session/cluster-to-unique-ID
mapping, rejected matches, probability threshold and within-session validation.
Waveform/position similarity alone does not establish longitudinal identity. The
DeepUnitMatch pretrained model documented upstream is restricted to NP2 four-shank
probes; it is not a general substitute for the standard UnitMatch workflow.

## Manual review and edits

```python
from spikeinterface.curation import CurationSorting
curation = CurationSorting(sorting)
curation.remove_units(noise_unit_ids)
sorting_curated = curation.sorting
```

Similarity matrices include the diagonal and symmetric duplicate pairs. Restrict
to upper-triangle candidates and inspect cross-correlograms, refractory violations,
location and amplitude continuity before merging. Similar templates can belong
to different neurons. Recompute affected metrics after edits.

For Phy, export the full analyzer with screening labels so reviewers can inspect
neighbors; curated `read_phy` output can contain new IDs from splits/merges.
Do not splice labels onto the old sorting by row number or retain stale extensions.

Sources: [SI curation tutorial](https://spikeinterface.readthedocs.io/en/stable/tutorials/curation/plot_1_automated_curation.html),
[UnitRefine model cards](https://huggingface.co/SpikeInterface),
[Bombcell SpikeGLX demo](https://github.com/Julie-Fabre/bombcell/blob/main/py_bombcell/demos/BC_demo_spikeGLX.ipynb),
[UnitMatchPy README](https://github.com/EnnyvanBeest/UnitMatch/tree/main/UnitMatchPy).

````

<a id="resource-408ec41e82332c6d"></a>

### `references/MOTION_CORRECTION.md`

<!-- embedded-resource: {"path":"references/MOTION_CORRECTION.md","encoding":"utf-8","bytes":4703,"sha256":"e27a09f0ab654a3bcecfe71409eb3c6a9e1c1002fcffc3653f2d8f007c18d520"} -->
````markdown
# Motion and drift correction

Reviewed against SpikeInterface 0.105.0 on 2026-10-01. Examples with real
recordings are illustrative; tiny synthetic checks validate API/data contracts,
not the accuracy of a drift estimate.

## Inspect before choosing correction

Use filtered, referenced, **unwhitened** traces with verified contact positions in
micrometers. Select one AP stream and one continuous segment. A cloud of peaks
spanning the probe is population depth, not motion: look for changes over time
in coherent bands. Changing firing rates can confound registration. Separate
shanks before estimating motion when they do not share a displacement field.

```python
import spikeinterface.full as si
from spikeinterface.sortingcomponents.peak_detection import detect_peaks
from spikeinterface.sortingcomponents.peak_localization import localize_peaks

noise = si.get_noise_levels(rec, return_in_uV=False)
peaks = detect_peaks(rec, method='locally_exclusive', method_kwargs={'noise_levels': noise, 'detect_threshold': 5, 'radius_um': 50}, job_kwargs={'n_jobs': 1})
locations = localize_peaks(rec, peaks, method='center_of_mass', job_kwargs={'n_jobs': 1})
si.plot_drift_raster_map(peaks=peaks, peak_locations=locations, recording=rec)
```

Peak fields are `sample_index`, `channel_index`, `amplitude`, `segment_index`.
Sample indices are local to each segment; convert to seconds with that segment's
sampling rate/time origin, rather than overlaying segments at zero.

## Estimate, inspect, then interpolate

`estimate_motion` returns a `Motion` object, not three arrays. `win_scale_um`
controls window size; the older `win_sigma_um` examples are unsupported.

```python
from spikeinterface.sortingcomponents.motion import estimate_motion, interpolate_motion

motion = estimate_motion(rec, peaks, locations, method="decentralized",
                         direction="y", rigid=True, bin_s=2.0,
                         progress_bar=True)
si.plot_motion(motion)
motion.save("motion_estimate/")
motion = si.load("motion_estimate/")
rec_corrected = interpolate_motion(rec, motion, border_mode="remove_channels")
```

The temporal samples and displacements are `motion.temporal_bins_s[segment]`
and `motion.displacement[segment]`; spatial bins are `motion.spatial_bins_um`.
`remove_channels` can change the contact set. Recheck channel IDs, geometry and
probe mapping after interpolation. `force_extrapolate` retains edge contacts but
can extrapolate outside measured support; inspect those channels separately.

## Preset workflow

```python
rec_corrected, motion_info = si.correct_motion(
    rec, preset="nonrigid_fast_and_accurate", folder="motion/",
    output_motion_info=True, n_jobs=1, chunk_duration="1s",
)
si.plot_motion_info(motion_info, recording=rec)
```

In 0.105.0, supported presets are `dredge`, `dredge_fast` (upstream default),
`medicine`, `nonrigid_accurate`, `nonrigid_fast_and_accurate`, `rigid_fast`, and
`kilosort_like`. Names are not guarantees of accuracy. Evaluate residual drift,
waveform stability, edge effects, and unit yield on the experiment. Some methods
need optional dependencies. The bundled pipeline deliberately retains its
explicit `nonrigid_fast_and_accurate` preset for reproducibility.

For estimation only:

```python
motion, motion_info = si.compute_motion(
    rec, preset="nonrigid_fast_and_accurate", output_motion_info=True,
    folder="motion_only/", n_jobs=1,
)
```

There is no `dredge_lfp` preset in this API. LFP registration is a distinct DREDge
workflow: consult its upstream examples, validate filtering, electrode positions
and alignment between AP and LF clocks, then verify the sign/units/time domain
before transferring motion. Do not substitute LF data into an AP peak pipeline.
There is also no public `estimate_motion_from_sorting` helper in this release.

## Avoid applying two motion corrections

```python
sorting = si.run_sorter("kilosort4", rec_corrected, folder="ks4/",
                         do_correction=False)
sorting_cpu = si.run_sorter("spykingcircus2", rec_corrected, folder="sc2/",
                             apply_motion_correction=False)
```

Kilosort 2.5/3 use `do_correction=False` too. Spykingcircus2's
`apply_preprocessing=False` does not disable its separate motion stage. If using
uncorrected input, choose the sorter's own correction instead. Inspect before and
after plots using identical limits; residual activity bands and registration
uncertainty matter more than a universal micrometer cutoff.

Sources: [motion guide](https://spikeinterface.readthedocs.io/en/stable/modules/motion_correction.html),
[API](https://spikeinterface.readthedocs.io/en/stable/api.html),
[DREDge](https://github.com/evarol/DREDge).

````

<a id="resource-f59060a1ac3dd659"></a>

### `references/PREPROCESSING.md`

<!-- embedded-resource: {"path":"references/PREPROCESSING.md","encoding":"utf-8","bytes":4884,"sha256":"3b9f221da2c67d1927320ebfa83e68cb4dc64b09759e7b1563a5de4251d87828"} -->
````markdown
# Neuropixels preprocessing

Targets SpikeInterface 0.105.0, ProbeInterface 0.4.0 and Neo 0.14.5; reviewed
2026-10-01. Real acquisition examples require validation on the supplied files.

## Load the correct stream and preserve its metadata

```python
import spikeinterface.full as si
names, ids = si.get_neo_streams("spikeglx", "raw_data/")
print(names, ids)
recording = si.read_spikeglx("raw_data/", stream_name="imec0.ap")  # Replace with the inspected AP name.
```

Select the inspected AP stream; never assume the first stream, `imec0.ap`, or a
384-channel count is correct for every acquisition. In 0.105, sync is a separate
stream and `read_spikeglx` no longer accepts `load_sync_channel`. Retain the `.meta`
file and check gain/offset, sampling rate, contact positions, shank IDs, channel
order, sample timing, and selected bank. Do not treat sync or auxiliary channels
as electrode signals. ProbeInterface 0.4 uses probe part numbers to obtain geometry.
For Open Ephys, inspect streams using `get_neo_streams("openephys", folder)` and
pass `stream_name` explicitly. For NWB, select the intended `electrical_series_path`.

`get_traces()` returns **samples × channels**, in stored units by default.
`return_in_uV=True` requires calibrated `gain_to_uV` and `offset_to_uV`. Geometry
is in micrometers. Channel IDs are labels, not array indices. Never set a gain of
1 merely to bypass calibration checks. Preserve discontinuities and time origins;
the bundled commands require one continuous segment and a single attached probe.
Referencing requires explicit shank IDs; the pipeline motion stage further requires
one shank. Split multishank recordings explicitly for separate motion estimates.

## Filter, remove bad channels, correct timing, reference per shank

```python
# From the skill root; these are the same checks used by the CLI.
import sys
sys.path.insert(0, "scripts")
from _common import validate_recording, apply_phase_correction, reference_by_shank

validate_recording(recording)
rec = si.highpass_filter(recording, freq_min=400.0)
bad_ids, labels = si.detect_bad_channels(rec, seed=42)
print(dict(zip(rec.channel_ids, labels)))  # labels cover ALL original channels
rec = rec.remove_channels(bad_ids)
rec = apply_phase_correction(rec)
rec = reference_by_shank(rec)
rec = rec.save(folder="preprocessed/", format="binary", n_jobs=1)
```

Apply phase correction from acquisition `inter_sample_shift` metadata, not a rule
that NP2 has one ADC. If metadata is absent, verify the probe/acquisition timing
and explicitly disable the step when appropriate. Do not fabricate timing offsets.
The helper fails rather than guessing. Removing channels retains their mapping.
Common reference `groups` expects **lists of channel IDs**, not one group label per
channel. Reference separate shanks independently; never assume `group` means shank.

A bandpass alternative is `si.bandpass_filter(rec, freq_min=300, freq_max=6000)`;
require `0 < freq_min < freq_max < fs / 2`. Use default filter margins unless
validated otherwise. AP filtering removes low frequencies; keep the original LF
stream for LFP analysis. Notch filtering at 50/60 Hz is usually irrelevant after
an AP highpass and can distort signals when applied indiscriminately.

## Optional operations

```python
# Geometry-based interpolation is an alternative to removing channels.
# Bad-channel IDs must refer to this recording, before their removal.
rec_interpolated = si.interpolate_bad_channels(recording, bad_channel_ids=bad_ids)

# Whitening is sorter-specific; do not use whitened traces for physical amplitudes.
whitened = si.whiten(rec, mode="local", radius_um=100)

# Per-segment lists of stimulus sample indices, not seconds.
artifact_clean = si.remove_artifacts(rec, [[10000, 20000]],
                                    ms_before=0.5, ms_after=3.0, mode="linear")
```

Interpolation changes neighboring noise statistics and is not always preferable
to removal. Review stimulation/saturation windows and mask invalid analysis periods;
there is no `blank_staturation` API. Spatial highpass destriping via
`si.highpass_spatial_filter` needs a depth-ordered single shank and sufficient
contacts; a common median reference alone is not full IBL destriping.

Use [MOTION_CORRECTION.md](MOTION_CORRECTION.md) for motion estimation/interpolation.
Reload a saved extractor with `si.load("preprocessed/")`. Binary caching is a
time/disk tradeoff; estimate storage before writing a full recording. The standalone
preprocessing command puts the extractor in `<output>/preprocessed/`; downstream
commands accept that folder or its parent.

Sources: [Neuropixels how-to](https://spikeinterface.readthedocs.io/en/stable/how_to/analyze_neuropixels.html),
[API](https://spikeinterface.readthedocs.io/en/stable/api.html),
[ProbeInterface catalogue](https://probeinterface.readthedocs.io/en/main/neuropixels_readers.html).

````

<a id="resource-5825924ce8a820bc"></a>

### `references/QUALITY_METRICS.md`

<!-- embedded-resource: {"path":"references/QUALITY_METRICS.md","encoding":"utf-8","bytes":6392,"sha256":"586b3711d3fdff597f0236480746e16214c9272c0340d2632dd87fde8ea138c1"} -->
````markdown
# Quality metrics and screening

Targets SpikeInterface 0.105.0; reviewed 2026-10-01. An apparently clean unit is
not proof of a single neuron. Inspect waveforms, refractory behavior, stability,
spike counts, artifacts and neighboring units together.

## Compute metrics with their dependencies

```python
import spikeinterface.full as si

analyzer = si.create_sorting_analyzer(sorting, recording, sparse=True)
analyzer.compute("random_spikes", max_spikes_per_unit=500, seed=42)
analyzer.compute("waveforms", ms_before=1.0, ms_after=2.0)
analyzer.compute("templates", operators=["average", "std"])
analyzer.compute("noise_levels")
analyzer.compute("spike_amplitudes")
analyzer.compute("amplitude_scalings")
analyzer.compute("quality_metrics",
    metric_names=["firing_rate", "snr", "isi_violation", "presence_ratio", "amplitude_cutoff"],
    metric_params={"isi_violation": {"isi_threshold_ms": 1.5, "min_isi_ms": 0.0},
                   "presence_ratio": {"bin_duration_s": 60.0}},
)
qm = analyzer.get_extension("quality_metrics").get_data()
```

The default presence bin is 60 s: shorter recordings return NaN. Short smoke
fixtures may use shorter bins, but this changes the scientific quantity. An
amplitude cutoff can also be NaN when too few spikes support the histogram.
Never fill these values with a passing score. The bundled classifiers leave any
missing/nonfinite required metric `unsorted`.

## Metric names differ from result columns

Pass the left column to `metric_names`; query the returned right-hand columns.
Inspect `si.get_quality_metric_list()` and `si.get_default_quality_metrics_params()`
for the installed release. Version 0.105 uses nested `metric_params`.

| Metric name | Result column(s) | Additional requirement |
|---|---|---|
| `isi_violation` | `isi_violations_ratio`, `isi_violations_count` | Spike times, recording duration |
| `amplitude_cv` | `amplitude_cv_median`, `amplitude_cv_range` | Spike amplitudes, enough spikes/bins |
| `drift` | `drift_ptp`, `drift_std`, `drift_mad` | `spike_locations` extension |
| `mahalanobis` | `isolation_distance`, `l_ratio` | `principal_components` extension |
| `nearest_neighbor` | `nn_hit_rate`, `nn_miss_rate` | Principal components |
| `silhouette` | Method-dependent silhouette column | Principal components |
| `synchrony` | `sync_spike_2`, `sync_spike_4`, `sync_spike_8` by default | Spike times |
| `snr` | `snr` | Templates and noise levels |
| `amplitude_cutoff` | `amplitude_cutoff` | `amplitude_scalings` (current preferred dependency) |
| `presence_ratio` | `presence_ratio` | Explicit bin duration |
| `firing_rate` | `firing_rate` | Duration in seconds |

```python
analyzer.compute("principal_components", n_components=3, mode="by_channel_local")
analyzer.compute("spike_locations", method="center_of_mass")
analyzer.compute("quality_metrics", metric_names=["mahalanobis", "nearest_neighbor", "drift"],
                 metric_params={"nearest_neighbor": {"n_neighbors": 4}}, n_jobs=1)
```

NaN or inf from sparse clusters, rank-deficient PCA, too few spikes, or too little
recording is a reason to inspect the data, not a threshold to relax automatically.
Do not compute every expensive metric by default.

## Interpret the measurements

- ISI violation **ratio is rate-normalized**, not the fraction of all spikes that
  violate a refractory period and not a percentage contamination estimate. It can
  exceed 1. The chosen refractory/censor windows depend on physiology and sorter
  duplicate handling; 1.5 ms is a convention, not a universal neuronal constant.
- Presence ratio is the fraction of bins meeting an activity criterion. It depends
  on bin size, rate and duration; absence may be real stimulus/state dependence.
- Amplitude cutoff estimates missing spikes under distribution assumptions. Drift,
  multimodality and censoring can make it misleading. It is not a direct recall measurement.
- SNR is template amplitude divided by estimated channel noise; it does not measure
  isolation by itself. Use matched physical scaling and preprocessing.
- Drift from sorted spikes can be confounded by activity changes and incorrect
  assignments. Spatial extent of different neurons is not temporal drift.
- Waveform shape alone does not establish molecular cell type or somatic origin.

## Institutional criteria versus local presets

The AllenSDK Visual Coding tutorial documents default filtering at
`amplitude_cutoff < 0.1`, `presence_ratio > 0.9`, `isi_violations < 0.5`.
SpikeInterface names the last output `isi_violations_ratio`. Allen data releases
and pipelines can use different metrics/parameters; state exactly what was used.

The bundled `allen` preset adds SNR > 3 and is therefore **Allen-inspired**. The
legacy `ibl` name is a local tighter screen, **not** the IBL classifier. IBL's
`brainbox.metrics.single_units.quick_unit_metrics` uses sliding-RP, noise-cutoff
and amplitude criteria; its pass indicator and contamination measures are not
interchangeable with SpikeInterface's Hill ISI ratio.

All three bundled entry points use the same screening behavior:

| Local preset | SNR > | Presence > | ISI ratio < | Amplitude cutoff < | Rate > |
|---|---:|---:|---:|---:|---:|
| `allen` | 3 | 0.9 | 0.5 | 0.1 | — |
| `ibl` (legacy name) | 4 | 0.9 | 0.1 | 0.1 | 0.1 Hz |
| `strict` | 5 | 0.95 | 0.01 | 0.01 | — |

Boundaries fail strict inequalities. Finite SNR < 1.5 is flagged `noise`; excess
ISI ratio is flagged `mua` (strict preset uses > 0.05 for this flag); otherwise
failed screens remain `unsorted`, including low completeness without contamination.
These are screening labels to review, not validated diagnoses.

```python
# Run from the skill root so bundled helpers are importable.
import sys
sys.path.insert(0, "scripts")
from compute_metrics import curate_units
labels = curate_units(qm, method="allen")
good_ids = [uid for uid, label in labels.items() if label == "good"]
```

Keep all metrics and labels, selected IDs, parameter values, package versions,
recording duration, and a review rationale. Never discard the uncurated result.

Sources: [SpikeInterface API](https://spikeinterface.readthedocs.io/en/stable/api.html),
[AllenSDK quality metrics](https://allensdk.readthedocs.io/en/latest/_static/examples/nb/ecephys_quality_metrics.html),
[IBL single-unit metrics](https://docs.internationalbrainlab.org/_autosummary/brainbox.metrics.single_units.html).

````

<a id="resource-ec3c43a768120608"></a>

### `references/SPIKE_SORTING.md`

<!-- embedded-resource: {"path":"references/SPIKE_SORTING.md","encoding":"utf-8","bytes":5960,"sha256":"fe6ca475d623de015a9a45c7097736e8e45be16e8614ef131625177a22c5255f"} -->
````markdown
# Spike sorting

SpikeInterface 0.105.0 wrapper contracts reviewed 2026-10-01. Sorter invocations
below are illustrative: no Kilosort, MATLAB, CUDA, container image or large real
recording was run in this audit. Synthetic tests cover wrapper routing and
postprocessing, not sorter accuracy or performance.

## Choose an implementation and its environment

| Sorter | Requirements and scope |
|---|---|
| Kilosort4 | External `kilosort` and PyTorch; CUDA recommended for Neuropixels-scale work. The SI wrapper also supports `torch_device="cpu"`. |
| Kilosort3 / 2.5 | Legacy external MATLAB or compiled/container environment, with its CUDA requirements. |
| Spykingcircus2 / Tridesclous2 | Implemented in SpikeInterface, but require optional sorting dependencies. They are not the legacy `spykingcircus` package. |
| Mountainsort5 | External `mountainsort5` package; CPU workflow. |

Install only the selected sorter in an isolated environment, following its upstream
instructions. `si.available_sorters()` lists wrappers; `si.installed_sorters()` is
an installation check, not a successful runtime test. Kilosort4's full parameter
list is assembled from the installed Kilosort package. Without it,
`si.get_default_sorter_params("kilosort4")` is incomplete and emits a warning.

## Kilosort4

```python
import spikeinterface.full as si
# Requires a working Kilosort4 installation and a validated AP recording.
params = si.get_default_sorter_params("kilosort4")
print(params)
sorting = si.run_sorter("kilosort4", rec, folder="ks4_output/",
                        do_CAR=False,  # Already referenced externally.
                        do_correction=True,  # Only if input was not motion-corrected.
                        verbose=True)
```

The wrapper obtains sample rate and channel count from the recording. `batch_size`
is in samples; `nblocks` configures internal registration; `Th_universal` and
`Th_learned` are detection thresholds. Do not copy obsolete `spkTh`, `nfilt_factor`
or `save_extra_kwargs` into KS4. Its wrapper calls the last option `save_extra_vars`.
Do not set `skip_kilosort_preprocessing=True` solely because filtering was done:
that also affects whitening and must match the sorter's input assumptions.
The current wrapper can use a binary file or an extractor (`use_binary_file`);
a manual binary cache is a performance/storage choice.

For externally corrected input, set `do_correction=False` (also for KS2.5/KS3).
Kilosort3 uses `car=False`, not the KS4 `do_CAR` spelling. Inspect the wrapper
parameters after any version change. Do not infer duplicate neuron identity from
unit counts or fix apparent over-splitting merely by increasing template spacing.

## CPU options

```python
# Referenced and filtered input; retain the sorter's whitening.
sorting_sc2 = si.run_sorter("spykingcircus2", rec_corrected, folder="sc2/",
                            apply_preprocessing=False, apply_motion_correction=False)
sorting_ms5 = si.run_sorter("mountainsort5", rec_corrected, folder="ms5/",
                            filter=False, whiten=True, scheme="2")
```

Spykingcircus2 detection and selection parameters are nested dictionaries in
0.105.0, not top-level `detect_threshold`/`selection_method`. Get the current
schema first and change only the relevant nested entries. Filtering, referencing,
whitening and motion correction are separate stages; disable only those already
performed. The bundled preprocessing script does **not** whiten.

## Comparisons, segments, and unit identity

```python
comparison = si.compare_multiple_sorters([sorting_a, sorting_b], name_list=["A", "B"])
consensus = comparison.get_agreement_sorting(minimum_agreement_count=2)
```

Agreement does not prove correctness; sorters can share errors. There is no
`si.create_ensemble_sorting` convenience API in this release. Compare matched
spike trains and waveforms, and check the units missed by consensus.

Kilosort4's wrapper requires one segment. To concatenate recordings, first verify
identical sample rate, contact mapping and preprocessing; preserve each original
boundary and time origin. Use `si.concatenate_recordings(recordings)` and
`si.split_sorting(sorting, recording_concat)` when splitting the result back.
Discontinuous sessions need an explicit plan for gaps/artifacts. Independently
sorted chunks do not preserve unit IDs across chunks. For a single recording,
use `recording.frame_slice(start_frame, end_frame)`, not `split_by_times`.

## Save, review, and reload

```python
sorting.save(folder="sorting/")
sorting = si.load("sorting/")
# Or read the wrapper's original output:
sorting = si.read_sorter_folder("ks4_output/")
```

Compute a SortingAnalyzer as described in [ANALYSIS.md](ANALYSIS.md), then export
all units for manual Phy review. `si.read_phy("phy_export/")` returns the curated
sorting including splits/merges; inspect `get_property_keys()` and cluster-group
properties rather than assuming `quality`. Recompute analyzer extensions after
manual changes. There is no `si.apply_phy_curation` helper in this release.

Container invocation uses `docker_image=True` or an explicitly pinned supported
image, or `singularity_image=...`; it still needs the host runtime/GPU setup.
A mutable `latest` tag is not a reproducible environment.

Sources: [SI sorter API](https://spikeinterface.readthedocs.io/en/stable/api.html),
[KS4 wrapper](https://github.com/SpikeInterface/spikeinterface/blob/0.105.0/src/spikeinterface/sorters/external/kilosort4.py),
[Kilosort installation](https://kilosort.readthedocs.io/en/latest/README.html),
[Kilosort parameters](https://github.com/MouseLand/Kilosort/blob/main/kilosort/parameters.py).

SpikeInterface 0.105.0 has an observed `read_phy` bug for exported nonnumeric
unit IDs (`np.isnan` TypeError). Phy export preserves `cluster_si_unit_ids.tsv`;
keep that mapping and use a validated importer/fixed release for string-ID
readback. Numeric-ID Phy export/reload was tested on synthetic data.

````

<a id="resource-e29aeacd294b7670"></a>

### `references/api_reference.md`

<!-- embedded-resource: {"path":"references/api_reference.md","encoding":"utf-8","bytes":8083,"sha256":"7a2a16a78b40275615187c3a875b3cea70a1e8c0a985f9867dfa4484a506ed07"} -->
````markdown
# API Reference (SpikeInterface)

Quick reference for the SpikeInterface functions used throughout this skill. Import with:

```python
import spikeinterface.full as si
import spikeinterface.curation as sc
import spikeinterface.widgets as sw
```

Targets SpikeInterface 0.105.0 (reviewed 2026-10-01). Real-data and sorter examples are illustrative. Set global parallelization once:

```python
si.set_global_job_kwargs(n_jobs=-1, chunk_duration="1s", progress_bar=True)
```

## Loading

### Inspect streams

```python
stream_names, stream_ids = si.get_neo_streams("spikeglx", "/path/to/run_g0/")
# stream_names -> ['imec0.ap', 'imec0.lf', 'nidq']
```

### Readers

```python
si.read_spikeglx(folder_path, stream_name="imec0.ap")
si.read_openephys(folder_path, stream_name=None)
si.read_nwb(file_path)
```

Prefer `stream_name` (a value from `get_neo_streams`) over `stream_id`.

### Recording introspection

```python
recording.get_num_channels()
recording.get_total_duration()        # seconds
recording.get_sampling_frequency()    # Hz
recording.get_channel_locations()
recording.get_probe()
recording.frame_slice(start_frame, end_frame)
```

## Preprocessing

```python
si.highpass_filter(recording, freq_min=400.0)
si.bandpass_filter(recording, freq_min=300.0, freq_max=6000.0)
si.phase_shift(recording)                                  # Requires inter_sample_shift metadata
si.detect_bad_channels(recording)                          # -> (bad_channel_ids, channel_labels)
recording.remove_channels(bad_channel_ids)
si.common_reference(recording, operator="median", reference="global")
si.highpass_spatial_filter(recording)                      # IBL-style destriping
si.get_noise_levels(recording, return_in_uV=False)
recording.save(folder="preprocessed/", format="binary")
```

> `detect_bad_channels` returns a 2-tuple; always unpack both values.

## Drift detection and motion correction

```python
from spikeinterface.sortingcomponents.peak_detection import detect_peaks
from spikeinterface.sortingcomponents.peak_localization import localize_peaks

peaks = detect_peaks(rec, method='locally_exclusive', method_kwargs={'noise_levels': noise_levels, 'detect_threshold': 5, 'radius_um': 50.0})
peak_locations = localize_peaks(rec, peaks, method="center_of_mass")

# One-call correction with a preset
rec_corrected = si.correct_motion(rec, preset="nonrigid_fast_and_accurate", folder="motion/")
```

**Presets:** `rigid_fast`, `kilosort_like`, `nonrigid_accurate`,
`nonrigid_fast_and_accurate`, `dredge`, `dredge_fast` (upstream default), `medicine`.

## Spike sorting

```python
si.installed_sorters()
si.available_sorters()
si.get_default_sorter_params("kilosort4")

sorting = si.run_sorter(
    "kilosort4",            # sorter name
    recording,
    folder="ks4_output",   # NOT output_folder (deprecated)
    verbose=True,
    # sorter-specific kwargs, e.g. Th_universal=9, Th_learned=8, nblocks=5, batch_size=60000
)

# Containerized external sorters (no local install needed)
si.run_sorter("kilosort2_5", recording, folder="ks25/", docker_image=True)

# Read a sorter folder back
sorting = si.read_sorter_folder("ks4_output")
```

**Sorting introspection:**

```python
sorting.unit_ids
sorting.count_total_num_spikes()
sorting.get_unit_spike_train(unit_id)
sorting.select_units(unit_ids)
sorting.to_spike_vector()
```

## Postprocessing: SortingAnalyzer

```python
analyzer = si.create_sorting_analyzer(
    sorting, recording,
    sparse=True,
    format="binary_folder",   # or "memory" / "zarr"
    folder="analyzer/",
)

# Extensions (order matters: random_spikes -> waveforms -> templates -> ...)
analyzer.compute("random_spikes", method="uniform", max_spikes_per_unit=500)
analyzer.compute("waveforms", ms_before=1.0, ms_after=2.0)
analyzer.compute("templates", operators=["average", "std"])
analyzer.compute("noise_levels")
analyzer.compute("spike_amplitudes")
analyzer.compute("amplitude_scalings")
analyzer.compute("correlograms", window_ms=50.0, bin_ms=1.0)
analyzer.compute("unit_locations", method="monopolar_triangulation")
analyzer.compute("spike_locations", method="center_of_mass")
analyzer.compute("template_similarity")
analyzer.compute("principal_components", n_components=5, mode="by_channel_local")

# Or compute several at once
analyzer.compute(["random_spikes", "waveforms", "templates", "noise_levels"])

# Access extension data
analyzer.get_extension("quality_metrics").get_data()
analyzer.get_extension("templates").get_unit_template(unit_id, operator="average")

# Persist / reload / subset
si.load_sorting_analyzer("analyzer/")
analyzer.select_units(unit_ids, folder="analyzer_clean/", format="binary_folder")
analyzer.remove_units(unit_ids)
```

## Quality metrics

```python
metric_names = ["firing_rate", "presence_ratio", "snr", "isi_violation",
                "amplitude_cutoff", "amplitude_cv", "sliding_rp_violation"]
analyzer.compute("quality_metrics", metric_names=metric_names)
metrics = analyzer.get_extension("quality_metrics").get_data()

# Equivalent standalone helper
metrics = si.compute_quality_metrics(analyzer, metric_names=metric_names)
```

**Common columns:** `snr`, `firing_rate`, `presence_ratio`, `amplitude_cutoff`,
`isi_violations_ratio`, `isi_violations_count`. PCA-based metrics
(`mahalanobis`, `d_prime`, `nearest_neighbor` metric names) require
`analyzer.compute("principal_components")` first.

## Curation

### Threshold-based

```python
query = "(amplitude_cutoff < 0.1) & (isi_violations_ratio < 0.5) & (presence_ratio > 0.9)"
good_unit_ids = metrics.query(query).index.values
clean = sorting.select_units(good_unit_ids)
```

### Model-based (UnitRefine / Hugging Face)

```python
import spikeinterface.curation as sc

labels = sc.model_based_label_units(
    sorting_analyzer=analyzer,
    repo_id="SpikeInterface/UnitRefine_noise_neural_classifier",
    trust_model=True,
)
# labels -> DataFrame with 'prediction' and 'probability' columns

# Load a model object explicitly (e.g. to inspect feature_names_in_)
model, model_info = sc.load_model(repo_id="SpikeInterface/toy_tetrode_model", trusted=["numpy.dtype"])
```

### Manual edits

```python
from spikeinterface.curation import CurationSorting
cur = CurationSorting(sorting)
cur.remove_units(noise_unit_ids)
sorting_curated = cur.sorting
```

## Visualization (widgets)

```python
sw.plot_probe_map(recording, with_channel_ids=True)
sw.plot_traces({"filtered": rec1, "cmr": rec2}, backend="matplotlib", clim=(-50, 50))
si.plot_drift_raster_map(peaks=peaks, peak_locations=peak_locations, recording=rec, clim=(-50, 50))
sw.plot_unit_waveforms(analyzer, unit_ids=[0])
sw.plot_unit_templates(analyzer, unit_ids=[0, 1, 2])
sw.plot_autocorrelograms(analyzer, unit_ids=[0])
sw.plot_amplitudes(analyzer, unit_ids=[0], plot_histograms=True)
sw.plot_unit_locations(analyzer)
si.plot_sorting_summary(analyzer, backend="sortingview")  # web-based viewer
```

See [plotting_guide.md](plotting_guide.md) for publication-quality figure recipes.

## Export

```python
si.export_to_phy(analyzer, output_folder="phy_export/",
                 compute_pc_features=True, compute_amplitudes=True, copy_binary=True)
si.export_report(analyzer, "report/", format="png")

si.read_phy("phy_export/")   # load Phy curation back
```

> Note: `export_to_phy` / `export_report` take `output_folder` — this is correct and
> distinct from `run_sorter`/`create_sorting_analyzer`, which take `folder`.

NWB writing is a separate NeuroConv workflow; there is no SI `export_to_nwb` API.
See [ANALYSIS.md](ANALYSIS.md). Use `metric_params` for per-metric options;
see [QUALITY_METRICS.md](QUALITY_METRICS.md) for metric-name/output-column mapping.
UnitRefine examples require checking model feature/version compatibility first;
see [AUTOMATED_CURATION.md](AUTOMATED_CURATION.md).

SpikeInterface 0.105.0 has an observed `read_phy` bug for exported nonnumeric
unit IDs (`np.isnan` TypeError). Phy export preserves `cluster_si_unit_ids.tsv`;
keep that mapping and use a validated importer/fixed release for string-ID
readback. Numeric-ID Phy export/reload was tested on synthetic data.

````

<a id="resource-983cfdaac33340ee"></a>

### `references/plotting_guide.md`

<!-- embedded-resource: {"path":"references/plotting_guide.md","encoding":"utf-8","bytes":11974,"sha256":"ba0877bbe8c6406b9976524367f9d9eb4fba68d1b1b277c05cbec854f3cd4fe6"} -->
````markdown
# Plotting Guide

Targets SI 0.105.0 (reviewed 2026-10-01). Examples assume one continuous segment,
calibrated amplitudes and computed extensions. Real-data figures are illustrative.

## Setup

```python
import matplotlib.pyplot as plt
import numpy as np
import spikeinterface.full as si
import spikeinterface.widgets as sw

# High-quality settings
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 10
plt.rcParams['font.family'] = 'sans-serif'
```

## Drift and Motion Plots

### Basic Drift Map

```python
from spikeinterface.sortingcomponents.peak_detection import detect_peaks
from spikeinterface.sortingcomponents.peak_localization import localize_peaks

noise_levels = si.get_noise_levels(recording, return_in_uV=False)
peaks = detect_peaks(recording, method='locally_exclusive', method_kwargs={'noise_levels': noise_levels, 'detect_threshold': 5, 'radius_um': 50.0})
peak_locations = localize_peaks(recording, peaks, method='center_of_mass')

si.plot_drift_raster_map(
    peaks=peaks,
    peak_locations=peak_locations,
    recording=recording,
    clim=(-50, 50),
)
plt.savefig('drift_raster.png', bbox_inches='tight')
```

### Motion Estimate Visualization

`correct_motion(..., output_motion_info=True)` returns `(recording, motion_info)`. The
`motion_info` dict can be plotted directly with the built-in widget:

```python
rec_corrected, motion_info = si.correct_motion(
    recording, preset='nonrigid_fast_and_accurate', output_motion_info=True, folder='motion/'
)

# Built-in motion visualization (drift raster + motion field)
sw.plot_motion_info(motion_info, recording=recording)
plt.savefig('motion_analysis.png', dpi=300, bbox_inches='tight')

# Or inspect the Motion object directly
motion = motion_info['motion']
displacement = motion.displacement[0]          # (n_temporal_bins, n_spatial_bins)
temporal_bins = motion.temporal_bins_s[0]
plt.figure(figsize=(10, 4))
plt.plot(temporal_bins, displacement, alpha=0.5)
plt.xlabel('Time (s)'); plt.ylabel('Displacement (um)'); plt.title('Estimated Motion')
plt.savefig('motion_traces.png', dpi=300, bbox_inches='tight')
```

## Waveform Plots

### Single Unit Waveforms

```python
unit_id = 0

# Basic waveforms
sw.plot_unit_waveforms(analyzer, unit_ids=[unit_id])
plt.savefig(f'unit_{unit_id}_waveforms.png')

# With density map
sw.plot_unit_waveforms_density_map(analyzer, unit_ids=[unit_id])
plt.savefig(f'unit_{unit_id}_density.png')
```

### Template Comparison

```python
# Compare multiple units
unit_ids = [0, 1, 2, 3]
sw.plot_unit_templates(analyzer, unit_ids=unit_ids)
plt.savefig('template_comparison.png')
```

### Waveforms on Probe

```python
# Show waveforms spatially on probe
sw.plot_unit_waveforms(
    analyzer,
    unit_ids=[unit_id],
    plot_channels=True,
)
plt.savefig(f'unit_{unit_id}_probe.png')
```

## Quality Metrics Visualization

### Metrics Overview

```python
# Built-in quality-metrics widget (scatter matrix of all computed metrics)
sw.plot_quality_metrics(analyzer)
plt.savefig('quality_overview.png', dpi=300, bbox_inches='tight')
```

### Metrics Distribution

```python
fig, axes = plt.subplots(2, 3, figsize=(12, 8))

metric_names = ['snr', 'isi_violations_ratio', 'presence_ratio',
                'amplitude_cutoff', 'firing_rate', 'amplitude_cv_median']

for ax, metric in zip(axes.flat, metric_names):
    if metric in metrics.columns:
        values = metrics[metric].dropna()
        ax.hist(values, bins=30, edgecolor='black', alpha=0.7)
        ax.axvline(values.median(), color='red', linestyle='--', label='median')
        ax.set_xlabel(metric)
        ax.set_ylabel('Count')
        ax.legend()

plt.tight_layout()
plt.savefig('metrics_distribution.png', dpi=300)
```

### Metrics Scatter Matrix

```python
import pandas as pd

key_metrics = ['snr', 'isi_violations_ratio', 'presence_ratio', 'firing_rate']
pd.plotting.scatter_matrix(
    metrics[key_metrics],
    figsize=(10, 10),
    alpha=0.5,
    diagonal='hist',
)
plt.savefig('metrics_scatter.png', dpi=300)
```

### Metrics vs Labels

```python
labels_series = pd.Series(labels)

fig, axes = plt.subplots(1, 3, figsize=(12, 4))

for ax, metric in zip(axes, ['snr', 'isi_violations_ratio', 'presence_ratio']):
    for label in ['good', 'mua', 'noise']:
        mask = labels_series == label
        if mask.any():
            ax.hist(metrics.loc[mask.index[mask], metric],
                   alpha=0.5, label=label, bins=20)
    ax.set_xlabel(metric)
    ax.legend()

plt.tight_layout()
plt.savefig('metrics_by_label.png', dpi=300)
```

## Correlogram Plots

### Autocorrelogram

```python
sw.plot_autocorrelograms(
    analyzer,
    unit_ids=[unit_id],
    window_ms=50,
    bin_ms=1,
)
plt.savefig(f'unit_{unit_id}_acg.png')
```

### Cross-correlograms

```python
analyzer.compute("template_similarity")
unit_pairs = [(0, 1), (0, 2), (1, 2)]
sw.plot_crosscorrelograms(
    analyzer,
    unit_ids=sorted(set(uid for pair in unit_pairs for uid in pair)),
    window_ms=50,
    bin_ms=1,
)
plt.savefig('crosscorrelograms.png')
```

### Correlogram Matrix

```python
sw.plot_autocorrelograms(
    analyzer,
    unit_ids=analyzer.sorting.unit_ids[:10],  # First 10 units
)
plt.savefig('acg_matrix.png')
```

## Spike Train Plots

### Raster Plot

```python
sw.plot_rasters(
    sorting,
    time_range=(0, 30),  # First 30 seconds
    unit_ids=unit_ids[:5],
)
plt.savefig('raster.png')
```

### Firing Rate Over Time

```python
unit_id = 0
spike_train = sorting.get_unit_spike_train(unit_id)
fs = recording.get_sampling_frequency()
times = spike_train / fs

# Compute firing rate histogram
bin_width = 1.0  # seconds
duration = recording.get_total_duration()
bins = np.append(np.arange(0, duration, bin_width), duration)
hist, _ = np.histogram(times, bins=bins)
firing_rate = hist / np.diff(bins)

plt.figure(figsize=(12, 3))
plt.bar(bins[:-1], firing_rate, width=np.diff(bins), align="edge", edgecolor='none')
plt.xlabel('Time (s)')
plt.ylabel('Firing rate (Hz)')
plt.title(f'Unit {unit_id} firing rate')
plt.savefig(f'unit_{unit_id}_firing_rate.png', dpi=300)
```

## Probe and Location Plots

### Probe Layout

```python
sw.plot_probe_map(recording, with_channel_ids=True)
plt.savefig('probe_layout.png')
```

### Unit Locations on Probe

```python
sw.plot_unit_locations(analyzer, with_channel_ids=True)
plt.savefig('unit_locations.png')
```

### Spike Locations

```python
sw.plot_spike_locations(analyzer, unit_ids=[unit_id])
plt.savefig(f'unit_{unit_id}_spike_locations.png')
```

## Amplitude Plots

### Amplitudes Over Time

```python
sw.plot_amplitudes(
    analyzer,
    unit_ids=[unit_id],
    plot_histograms=True,
)
plt.savefig(f'unit_{unit_id}_amplitudes.png')
```

### Amplitude Distribution

```python
amplitudes = analyzer.get_extension('spike_amplitudes').get_data()
spike_vector = sorting.to_spike_vector()
unit_idx = list(sorting.unit_ids).index(unit_id)
unit_mask = spike_vector['unit_index'] == unit_idx
unit_amps = amplitudes[unit_mask]

fig, ax = plt.subplots(figsize=(6, 4))
ax.hist(unit_amps, bins=50, edgecolor='black', alpha=0.7)
ax.axvline(np.median(unit_amps), color='red', linestyle='--', label='median')
ax.set_xlabel('Amplitude (uV)')
ax.set_ylabel('Count')
ax.set_title(f'Unit {unit_id} Amplitude Distribution')
ax.legend()
plt.savefig(f'unit_{unit_id}_amp_dist.png', dpi=300)
```

## ISI Plots

### ISI Histogram

```python
sw.plot_isi_distribution(
    analyzer,
    unit_ids=[unit_id],
    window_ms=100,
    bin_ms=1,
)
plt.savefig(f'unit_{unit_id}_isi.png')
```

### ISI with Refractory Markers

```python
spike_train = sorting.get_unit_spike_train(unit_id)
fs = recording.get_sampling_frequency()
isis = np.diff(spike_train) / fs * 1000  # ms

fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(isis[isis < 100], bins=100, edgecolor='black', alpha=0.7)
ax.axvline(1.5, color='red', linestyle='--', label='1.5ms refractory')
ax.axvline(3.0, color='orange', linestyle='--', label='3ms threshold')
ax.set_xlabel('ISI (ms)')
ax.set_ylabel('Count')
ax.set_title(f'Unit {unit_id} ISI Distribution')
ax.legend()
plt.savefig(f'unit_{unit_id}_isi_detailed.png', dpi=300)
```

## Summary Plots

### Unit Summary Panel

```python
# Built-in one-call summary (waveform, template, ACG, amplitudes, location)
sw.plot_unit_summary(analyzer, unit_id=unit_id)
plt.savefig(f'unit_{unit_id}_summary.png', dpi=300, bbox_inches='tight')
```

### Manual Multi-Panel Summary

```python
fs = sorting.get_sampling_frequency()
fig = plt.figure(figsize=(16, 12))

# Waveforms
ax1 = fig.add_subplot(2, 3, 1)
wfs = analyzer.get_extension('waveforms').get_waveforms_one_unit(unit_id)
for i in range(min(50, wfs.shape[0])):
    ax1.plot(wfs[i, :, 0], 'k', alpha=0.1, linewidth=0.5)
template = wfs.mean(axis=0)[:, 0]
ax1.plot(template, 'b', linewidth=2)
ax1.set_title('Waveforms')

# Template: choose the unit's main channel, not an arbitrary probe channel.
ax2 = fig.add_subplot(2, 3, 2)
templates_ext = analyzer.get_extension('templates')
template = templates_ext.get_unit_template(unit_id, operator='average')
template_std = templates_ext.get_unit_template(unit_id, operator='std')
main_channel = int(np.argmax(np.ptp(template, axis=0)))
x = np.arange(template.shape[0]) / fs * 1000
ax2.plot(x, template[:, main_channel], 'b', linewidth=2)
ax2.fill_between(x, template[:, main_channel] - template_std[:, main_channel],
                 template[:, main_channel] + template_std[:, main_channel], alpha=0.3)
ax2.set_xlabel('Time in waveform window (ms)')
ax2.set_title('Template')

# Autocorrelogram
ax3 = fig.add_subplot(2, 3, 3)
correlograms = analyzer.get_extension('correlograms')
ccg, bins = correlograms.get_data()
unit_idx = list(sorting.unit_ids).index(unit_id)
ax3.bar(bins[:-1], ccg[unit_idx, unit_idx, :], width=bins[1]-bins[0], color='gray')
ax3.axvline(0, color='r', linestyle='--', alpha=0.5)
ax3.set_title('Autocorrelogram')

# Amplitudes
ax4 = fig.add_subplot(2, 3, 4)
amps_ext = analyzer.get_extension('spike_amplitudes')
amps = amps_ext.get_data()
spike_vector = sorting.to_spike_vector()
unit_mask = spike_vector['unit_index'] == unit_idx
unit_times = spike_vector['sample_index'][unit_mask] / fs
unit_amps = amps[unit_mask]
ax4.scatter(unit_times, unit_amps, s=1, alpha=0.3)
ax4.set_xlabel('Time (s)')
ax4.set_ylabel('Amplitude')
ax4.set_title('Amplitudes')

# ISI
ax5 = fig.add_subplot(2, 3, 5)
isis = np.diff(sorting.get_unit_spike_train(unit_id)) / fs * 1000
ax5.hist(isis[isis < 100], bins=50, color='gray', edgecolor='black')
ax5.axvline(1.5, color='r', linestyle='--')
ax5.set_xlabel('ISI (ms)')
ax5.set_title('ISI Distribution')

# Metrics
ax6 = fig.add_subplot(2, 3, 6)
unit_metrics = metrics.loc[unit_id]
text_lines = [f"{k}: {v:.4f}" for k, v in unit_metrics.items() if not np.isnan(v)]
ax6.text(0.1, 0.9, '\n'.join(text_lines[:8]), transform=ax6.transAxes,
         verticalalignment='top', fontsize=10, family='monospace')
ax6.axis('off')
ax6.set_title('Metrics')

plt.tight_layout()
plt.savefig(f'unit_{unit_id}_full_summary.png', dpi=300)
```

## Publication-Quality Settings

### Figure Sizes

```python
# Single column (3.5 inches)
fig, ax = plt.subplots(figsize=(3.5, 3))

# Double column (7 inches)
fig, ax = plt.subplots(figsize=(7, 4))

# Full page
fig, ax = plt.subplots(figsize=(7, 9))
```

### Font Settings

```python
plt.rcParams.update({
    'font.size': 8,
    'axes.titlesize': 9,
    'axes.labelsize': 8,
    'xtick.labelsize': 7,
    'ytick.labelsize': 7,
    'legend.fontsize': 7,
    'font.family': 'Arial',
})
```

### Export Settings

```python
# For publications
plt.savefig('figure.pdf', format='pdf', bbox_inches='tight')
plt.savefig('figure.svg', format='svg', bbox_inches='tight')

# High-res PNG
plt.savefig('figure.png', dpi=600, bbox_inches='tight', facecolor='white')
```

### Color Palettes

```python
# Colorblind-friendly
colors = ['#0072B2', '#E69F00', '#009E73', '#CC79A7', '#F0E442']

# For good/mua/noise
label_colors = {'good': '#2ecc71', 'mua': '#f39c12', 'noise': '#e74c3c'}
```

````

<a id="resource-18bce5582540246a"></a>

### `references/standard_workflow.md`

<!-- embedded-resource: {"path":"references/standard_workflow.md","encoding":"utf-8","bytes":10184,"sha256":"8196eec22f03cbf9a7126665a7bfcca7dc4bed598029115ccc24252221294e7c"} -->
````markdown
# Standard Neuropixels Analysis Workflow

Complete step-by-step guide for analyzing Neuropixels recordings from raw data to curated
units, using SpikeInterface 0.105.0 (reviewed 2026-10-01). Real-data/sorter/model
examples are illustrative; validate acquisition calibration, probe mapping and
segment time origins before running them.

## Overview

```
Raw Recording → Preprocessing → Motion Correction → Spike Sorting →
Postprocessing → Quality Metrics → Curation → Export
```

```python
import spikeinterface.full as si
import spikeinterface.curation as sc

si.set_global_job_kwargs(n_jobs=-1, chunk_duration="1s", progress_bar=True)
```

## 1. Data Loading

### Supported formats

```python
# Inspect streams first
stream_names, stream_ids = si.get_neo_streams("spikeglx", "/path/to/run_g0/")

# SpikeGLX (most common)
recording = si.read_spikeglx("/path/to/run_g0/", stream_name="imec0.ap")

# Open Ephys
recording = si.read_openephys("/path/to/experiment/")

# NWB
recording = si.read_nwb("/path/to/file.nwb")
```

### Verify recording properties

```python
print(f"Channels: {recording.get_num_channels()}")
print(f"Duration: {recording.get_total_duration():.1f}s")
print(f"Sampling rate: {recording.get_sampling_frequency()}Hz")
print(f"Probe: {recording.get_probe()}")
locations = recording.get_channel_locations()
```

## 2. Preprocessing

### Filter/reference chain (single shank; not full IBL destriping)

```python
rec = si.highpass_filter(recording, freq_min=400.0)
bad_channel_ids, channel_labels = si.detect_bad_channels(rec)
rec = rec.remove_channels(bad_channel_ids)
rec = si.phase_shift(rec)                                   # Requires inter_sample_shift metadata
rec = si.common_reference(rec, operator="median", reference="global")
```

A bandpass alternative (some labs prefer an explicit passband):

```python
rec = si.bandpass_filter(recording, freq_min=300.0, freq_max=6000.0)
rec = si.phase_shift(rec)
bad_channel_ids, _ = si.detect_bad_channels(rec)
rec = rec.remove_channels(bad_channel_ids)
rec = si.common_reference(rec, operator="median", reference="global")
```

### Spatial destriping (strong artifacts)

```python
rec = si.highpass_filter(recording, freq_min=400.0)
rec = si.phase_shift(rec)
rec = si.highpass_spatial_filter(rec)                       # destriping
rec = si.common_reference(rec, operator="median", reference="global")
```

### Save preprocessed data

```python
rec = rec.save(folder="preprocessed/", format="binary")
```

## 3. Motion/Drift Correction

### Check whether correction is needed

```python
from spikeinterface.sortingcomponents.peak_detection import detect_peaks
from spikeinterface.sortingcomponents.peak_localization import localize_peaks

noise_levels = si.get_noise_levels(rec, return_in_uV=False)
peaks = detect_peaks(rec, method='locally_exclusive', method_kwargs={'noise_levels': noise_levels, 'detect_threshold': 5, 'radius_um': 50.0})
peak_locations = localize_peaks(rec, peaks, method="center_of_mass")

si.plot_drift_raster_map(peaks=peaks, peak_locations=peak_locations, recording=rec, clim=(-50, 50))
```

### Apply correction

```python
# One-call correction with a preset
rec_corrected = si.correct_motion(rec, preset="nonrigid_fast_and_accurate", folder="motion/")
```

See [MOTION_CORRECTION.md](MOTION_CORRECTION.md) for the full estimate/interpolate pipeline
and DREDge usage.

## 4. Spike Sorting

### Recommended: Kilosort4

```python
sorting = si.run_sorter("kilosort4", rec_corrected, folder="sorting_KS4/", do_correction=False, verbose=True)

# With custom parameters
sorting = si.run_sorter(
    "kilosort4", rec_corrected, folder="sorting_KS4/",
    do_correction=False,  # Input is already motion-corrected.
    Th_universal=9,      # detection threshold
    Th_learned=8,
    batch_size=60000,
)
```

### Alternative sorters

```python
sorting = si.run_sorter("spykingcircus2", rec_corrected, folder="sc2/", apply_motion_correction=False)   # CPU
sorting = si.run_sorter("tridesclous2", rec_corrected, folder="tdc2/")    # CPU
sorting = si.run_sorter("mountainsort5", rec_corrected, folder="ms5/")    # CPU
```

### Compare multiple sorters

```python
sortings = {
    "kilosort4": si.run_sorter("kilosort4", rec_corrected, folder="ks4/", do_correction=False),
    "spykingcircus2": si.run_sorter("spykingcircus2", rec_corrected, folder="sc2/", apply_motion_correction=False),
}

comparison = si.compare_multiple_sorters(list(sortings.values()),
                                         name_list=list(sortings.keys()))
agreement = comparison.get_agreement_sorting(minimum_agreement_count=2)
```

## 5. Postprocessing

### Create analyzer and compute extensions

```python
analyzer = si.create_sorting_analyzer(sorting, rec_corrected, sparse=True,
                                      format="binary_folder", folder="analyzer/")

analyzer.compute("random_spikes", method="uniform", max_spikes_per_unit=500)
analyzer.compute("waveforms", ms_before=1.0, ms_after=2.0)
analyzer.compute("templates", operators=["average", "std"])
analyzer.compute("noise_levels")
analyzer.compute("spike_amplitudes")
analyzer.compute("amplitude_scalings")
analyzer.compute("correlograms", window_ms=50.0, bin_ms=1.0)
analyzer.compute("unit_locations", method="monopolar_triangulation")
analyzer.compute("template_similarity")
```

## 6. Quality Metrics

```python
metric_names = ["snr", "isi_violation", "presence_ratio", "amplitude_cutoff",
                "firing_rate", "amplitude_cv", "sliding_rp_violation"]
analyzer.compute("quality_metrics", metric_names=metric_names)
metrics = analyzer.get_extension("quality_metrics").get_data()
print(metrics.head())
```

### Key metrics

| Metric (column) | Good value | Description |
|-----------------|------------|-------------|
| `snr` | > 5 | Signal-to-noise ratio |
| `isi_violations_ratio` | < 0.5 (strict: < 0.01) | Refractory period violations |
| `presence_ratio` | > 0.9 | Fraction of recording with spikes |
| `amplitude_cutoff` | < 0.1 | Estimated missed spikes |
| `firing_rate` | > 0.1 Hz | Average firing rate |

## 7. Curation

### Threshold-based

```python
query = "(amplitude_cutoff < 0.1) & (isi_violations_ratio < 0.5) & (presence_ratio > 0.9)"
good_unit_ids = metrics.query(query).index.values
```

For local `allen` / legacy `ibl` / `strict` screening presets (not IBL standards) in one call, use `scripts/compute_metrics.py`.

### Model-based (UnitRefine)

First inspect [model compatibility and required features](AUTOMATED_CURATION.md).
The public models advertise SI 0.102.0/sklearn 1.4.2; this environment is untested
for their predictions. Compute model features before calling the illustrative code.

```python
noise_labels = sc.model_based_label_units(
    sorting_analyzer=analyzer,
    repo_id="SpikeInterface/UnitRefine_noise_neural_classifier",
    trust_model=True,
    enforce_metric_params=True,
)
neural = analyzer.remove_units(noise_labels[noise_labels["prediction"] == "noise"].index)
sua_mua = sc.model_based_label_units(
    sorting_analyzer=neural,
    repo_id="SpikeInterface/UnitRefine_sua_mua_classifier",
    trust_model=True,
    enforce_metric_params=True,
)
```

### AI-assisted (uncertain units)

Read API keys from the environment — never hardcode them (see [AI_CURATION.md](AI_CURATION.md)):

```python
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
uncertain = metrics.query("snr > 3 and snr < 8").index.tolist()
# Render each uncertain unit's summary image and ask the model to classify it.
```

## 8. Export Results

### Export to Phy

```python
analyzer_clean = analyzer.select_units(good_unit_ids, folder="analyzer_clean/", format="binary_folder")
si.export_to_phy(analyzer_clean, output_folder="phy_export/",
                 compute_pc_features=True, compute_amplitudes=True)
```

### Export to NWB

Use NeuroConv as described in [ANALYSIS.md](ANALYSIS.md); SI 0.105.0 has no
`export_to_nwb` function.

### Save quality summary

```python
metrics.to_csv("quality_metrics.csv")

import json
labels = {str(uid): ("good" if uid in good_unit_ids else "other") for uid in metrics.index}
with open("curation_labels.json", "w") as f:
    json.dump(labels, f, indent=2)

si.export_report(analyzer_clean, "report/", format="png")
```

## Full Pipeline Example

```python
import spikeinterface.full as si

si.set_global_job_kwargs(n_jobs=-1, chunk_duration="1s", progress_bar=True)

# Load
recording = si.read_spikeglx("/data/experiment/", stream_name="imec0.ap")

# Preprocess
rec = si.highpass_filter(recording, freq_min=400.0)
bad_channel_ids, _ = si.detect_bad_channels(rec)
rec = rec.remove_channels(bad_channel_ids)
rec = si.phase_shift(rec)
rec = si.common_reference(rec, operator="median", reference="global")

# Motion correction
rec = si.correct_motion(rec, preset="nonrigid_fast_and_accurate", folder="motion/")

# Sort
sorting = si.run_sorter("kilosort4", rec, folder="ks4/", do_correction=False)

# Postprocess + metrics
analyzer = si.create_sorting_analyzer(sorting, rec, sparse=True, format="binary_folder", folder="analyzer/")
analyzer.compute(["random_spikes", "waveforms", "templates", "noise_levels",
                  "spike_amplitudes", "correlograms", "unit_locations"])
analyzer.compute("quality_metrics",
                 metric_names=["snr", "isi_violation", "presence_ratio", "amplitude_cutoff", "firing_rate"])
metrics = analyzer.get_extension("quality_metrics").get_data()

# Curate
query = "(amplitude_cutoff < 0.1) & (isi_violations_ratio < 0.5) & (presence_ratio > 0.9)"
good_unit_ids = metrics.query(query).index.values
print(f"Good units: {len(good_unit_ids)}/{len(metrics)}")
```

Or run it as a script:

```bash
python scripts/neuropixels_pipeline.py /data/experiment/ output/ --sorter kilosort4 --curation allen
```

## Tips for Success

1. **Always visualize drift** before deciding on motion correction.
2. **Budget caching** to balance disk use and recomputation.
3. **Compare multiple sorters** for critical experiments.
4. **Review uncertain units manually** — don't trust automated curation blindly.
5. **Document parameters and model repo IDs** for reproducibility.
6. **Use a GPU** for Kilosort4.

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":2748,"sha256":"57911b40b9c66eb33e639bd0af0ab8f364786a3892e369f81b229617407d158e"} -->
````python
"""Recording contracts shared by the bundled Neuropixels commands."""
from pathlib import Path

import numpy as np
import spikeinterface.full as si


def load_saved(path, child):
    """Accept an extractor folder or a bundled command's output parent."""
    path = Path(path)
    return si.load(path / child if (path / child).is_dir() else path)


def validate_recording(recording):
    """These commands process one continuous, calibrated probe recording."""
    if recording.get_num_segments() != 1:
        raise ValueError("Select one recording segment before using this command; preserve its time origin.")
    fs = recording.get_sampling_frequency()
    if not np.isfinite(fs) or fs <= 0 or recording.get_num_samples() == 0:
        raise ValueError("Recording must have samples and a positive finite sampling frequency.")
    locations = recording.get_channel_locations()
    if locations.shape[0] != recording.get_num_channels() or not np.isfinite(locations).all():
        raise ValueError("Every channel needs a finite location in micrometers.")
    if np.unique(locations, axis=0).shape[0] != len(locations):
        raise ValueError("Channel locations must be unique; verify shank geometry and channel mapping.")
    if not recording.has_scaleable_traces():
        raise ValueError("Recording needs calibrated gain_to_uV/offset_to_uV before amplitude analysis.")


def apply_phase_correction(recording):
    """Use recorded ADC offsets, never infer them from a probe-generation label."""
    shifts = recording.get_property('inter_sample_shift')
    if shifts is None or not np.isfinite(shifts).all():
        raise ValueError("Missing inter_sample_shift metadata; verify ADC timing or explicitly skip phase correction.")
    return si.phase_shift(recording)


def reference_by_shank(recording):
    """Median reference each shank using contact-to-device indices, not channel IDs."""
    probe = recording.get_probe()  # Deliberately requires a single attached probe.
    indices = np.asarray(probe.device_channel_indices)
    if sorted(indices.tolist()) != list(range(recording.get_num_channels())):
        raise ValueError("Probe device-channel mapping must cover the selected channels exactly once.")
    if probe.shank_ids is None:
        raise ValueError("Missing probe shank_ids; annotate the verified shank assignment before referencing.")
    shanks = np.asarray(probe.shank_ids)
    groups = [recording.channel_ids[indices[shanks == shank]].tolist() for shank in np.unique(shanks)]
    if any(len(group) < 2 for group in groups):
        raise ValueError("Median reference needs at least two retained channels on every shank.")
    return si.common_reference(recording, operator='median', reference='global', groups=groups)

````

<a id="resource-7b49b64d098de1bc"></a>

### `scripts/compute_metrics.py`

<!-- embedded-resource: {"path":"scripts/compute_metrics.py","encoding":"utf-8","bytes":5629,"sha256":"cbd82c123c30089c8e58d183afd7d3f6c2e1dd12266e6827732fdcb3e29972f9"} -->
````python
#!/usr/bin/env python
"""
Compute quality metrics and curate units.

Usage:
    python compute_metrics.py sorting/ preprocessed/ --output metrics/
"""

import argparse
from pathlib import Path
import json

import numpy as np

from _common import load_saved, validate_recording
import spikeinterface.full as si


# Local screening presets, not reproductions of institutional pipelines.
# "ibl" is a retained legacy name, not IBL's sliding-RP/noise-cutoff classifier.
CURATION_CRITERIA = {
    'allen': {
        'snr': 3.0,
        'isi_violations_ratio': 0.5,
        'presence_ratio': 0.9,
        'amplitude_cutoff': 0.1,
    },
    'ibl': {
        'snr': 4.0,
        'firing_rate': 0.1,
        'isi_violations_ratio': 0.1,
        'presence_ratio': 0.9,
        'amplitude_cutoff': 0.1,
    },
    'strict': {
        'snr': 5.0,
        'isi_violations_ratio': 0.01,
        'presence_ratio': 0.95,
        'amplitude_cutoff': 0.01,
    },
}


METRIC_NAMES = ['snr', 'isi_violation', 'presence_ratio', 'amplitude_cutoff', 'firing_rate', 'amplitude_cv']


def curate_units(metrics, method='allen'):
    """Screen units conservatively; absent/nonfinite evidence is unresolved."""
    if method not in CURATION_CRITERIA:
        raise ValueError(f"unknown curation method {method!r}; choose allen, ibl, or strict")
    criteria = CURATION_CRITERIA[method]
    labels = {}
    for unit_id, row in metrics.iterrows():
        values = {key: row.get(key, np.nan) for key in criteria}
        if not all(np.isfinite(value) for value in values.values()):
            labels[unit_id] = 'unsorted'
        elif values['snr'] < 1.5:
            labels[unit_id] = 'noise'
        elif all(values[key] > limit if key in {'snr', 'presence_ratio', 'firing_rate'}
                 else values[key] < limit for key, limit in criteria.items()):
            labels[unit_id] = 'good'
        elif values['isi_violations_ratio'] > (0.05 if method == 'strict' else criteria['isi_violations_ratio']):
            labels[unit_id] = 'mua'
        else:
            labels[unit_id] = 'unsorted'
    return labels


def compute_metrics(
    sorting_path: str,
    recording_path: str,
    output_dir: str,
    curation_method: str = 'allen',
    n_jobs: int = -1,
):
    """Compute quality metrics and apply curation."""

    print(f"Loading sorting from: {sorting_path}")
    sorting = load_saved(sorting_path, 'sorting')

    print(f"Loading recording from: {recording_path}")
    recording = load_saved(recording_path, 'preprocessed')
    validate_recording(recording)
    si.set_global_job_kwargs(n_jobs=n_jobs, chunk_duration='1s')

    print(f"Units: {len(sorting.unit_ids)}")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Create analyzer
    print("Creating SortingAnalyzer...")
    analyzer = si.create_sorting_analyzer(
        sorting,
        recording,
        format='binary_folder',
        folder=output_path / 'analyzer',
        sparse=True,
    )

    # Compute extensions
    print("Computing waveforms...")
    analyzer.compute('random_spikes', max_spikes_per_unit=500)
    analyzer.compute('waveforms', ms_before=1.0, ms_after=2.0)
    analyzer.compute('templates', operators=['average', 'std'])

    print("Computing additional extensions...")
    analyzer.compute('noise_levels')
    analyzer.compute('spike_amplitudes')
    analyzer.compute('amplitude_scalings')
    analyzer.compute('correlograms', window_ms=50.0, bin_ms=1.0)
    analyzer.compute('unit_locations', method='monopolar_triangulation')
    analyzer.compute('template_similarity')

    # Compute quality metrics
    print("Computing quality metrics...")
    metrics = si.compute_quality_metrics(
        analyzer,
        metric_names=METRIC_NAMES,
        n_jobs=n_jobs,
    )

    # Save metrics
    metrics.to_csv(output_path / 'quality_metrics.csv')
    print(f"Saved metrics to: {output_path / 'quality_metrics.csv'}")

    labels = curate_units(metrics, method=curation_method)

    # Save labels
    with open(output_path / 'curation_labels.json', 'w') as f:
        json.dump({str(uid): label for uid, label in labels.items()}, f, indent=2)

    # Summary
    label_counts = {}
    for label in labels.values():
        label_counts[label] = label_counts.get(label, 0) + 1

    print(f"\nCuration summary:")
    print(f"  Good: {label_counts.get('good', 0)}")
    print(f"  MUA: {label_counts.get('mua', 0)}")
    print(f"  Noise: {label_counts.get('noise', 0)}")
    print(f"  Unsorted: {label_counts.get('unsorted', 0)}")
    print(f"  Total: {len(labels)}")

    # Metrics summary
    print(f"\nMetrics summary:")
    for col in ['snr', 'isi_violations_ratio', 'presence_ratio', 'firing_rate']:
        if col in metrics.columns:
            print(f"  {col}: {metrics[col].median():.4f} (median)")

    return analyzer, metrics, labels


def main():
    parser = argparse.ArgumentParser(description='Compute quality metrics')
    parser.add_argument('sorting', help='Path to sorting directory')
    parser.add_argument('recording', help='Path to preprocessed recording')
    parser.add_argument('--output', '-o', default='metrics/', help='Output directory')
    parser.add_argument('--curation', '-c', default='allen',
                       choices=['allen', 'ibl', 'strict'])
    parser.add_argument('--n-jobs', type=int, default=-1, help='Number of parallel jobs')

    args = parser.parse_args()

    compute_metrics(
        args.sorting,
        args.recording,
        args.output,
        curation_method=args.curation,
        n_jobs=args.n_jobs,
    )


if __name__ == '__main__':
    main()

````

<a id="resource-9c752b72e41cfd62"></a>

### `scripts/explore_recording.py`

<!-- embedded-resource: {"path":"scripts/explore_recording.py","encoding":"utf-8","bytes":5877,"sha256":"08da6d00dfd39450e1108c907ae31e313a1e22fb5b593406b57c8a9d0fe09a7d"} -->
````python
#!/usr/bin/env python3
"""
Quick exploration of Neuropixels recording.

Usage:
    python explore_recording.py /path/to/spikeglx/data
"""

import argparse
import spikeinterface.full as si
import matplotlib.pyplot as plt
import numpy as np
from _common import validate_recording


def explore_recording(data_path: str, stream_name: str = 'imec0.ap'):
    """Explore a Neuropixels recording."""

    print(f"Loading: {data_path}")
    recording = si.read_spikeglx(data_path, stream_name=stream_name)

    validate_recording(recording)

    # Basic info
    print("\n" + "="*50)
    print("RECORDING INFO")
    print("="*50)
    print(f"Channels: {recording.get_num_channels()}")
    print(f"Duration: {recording.get_total_duration():.2f} s ({recording.get_total_duration()/60:.2f} min)")
    print(f"Sampling rate: {recording.get_sampling_frequency()} Hz")
    print(f"Total samples: {recording.get_num_samples()}")

    # Probe info
    probe = recording.get_probe()
    print(f"\nProbe: {probe.manufacturer} {probe.model_name if hasattr(probe, 'model_name') else ''}")
    print(f"Probe shape: {probe.ndim}D")

    # Channel groups
    if recording.get_channel_groups() is not None:
        groups = np.unique(recording.get_channel_groups())
        print(f"Channel groups (shanks): {len(groups)}")

    # Check for bad channels
    print("\n" + "="*50)
    print("BAD CHANNEL DETECTION")
    print("="*50)
    bad_ids, labels = si.detect_bad_channels(recording)
    if len(bad_ids) > 0:
        print(f"Bad channels found: {len(bad_ids)}")
        for ch, label in zip(recording.channel_ids, labels):
            if ch not in bad_ids:
                continue
            print(f"  Channel {ch}: {label}")
    else:
        print("No bad channels detected")

    # Sample traces
    print("\n" + "="*50)
    print("SIGNAL STATISTICS")
    print("="*50)

    # Get 1 second of data
    n_samples = min(int(recording.get_sampling_frequency()), recording.get_num_samples())
    traces = recording.get_traces(start_frame=0, end_frame=n_samples)

    print(f"Sample mean: {np.mean(traces):.2f}")
    print(f"Sample std: {np.std(traces):.2f}")
    print(f"Sample min: {np.min(traces):.2f}")
    print(f"Sample max: {np.max(traces):.2f}")

    return recording


def plot_probe(recording, output_path=None):
    """Plot probe layout."""
    fig, ax = plt.subplots(figsize=(4, 12))
    si.plot_probe_map(recording, ax=ax, with_channel_ids=False)
    ax.set_title('Probe Layout')

    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Saved: {output_path}")
    else:
        plt.show()


def plot_traces(recording, duration=1.0, output_path=None):
    """Plot raw traces."""
    n_samples = min(int(duration * recording.get_sampling_frequency()), recording.get_num_samples())
    if n_samples < 1:
        raise ValueError("Plot duration must contain at least one sample.")
    traces = recording.get_traces(start_frame=0, end_frame=n_samples)

    fig, ax = plt.subplots(figsize=(12, 8))

    # Plot subset of channels
    n_channels = min(20, recording.get_num_channels())
    channel_idx = np.linspace(0, recording.get_num_channels()-1, n_channels, dtype=int)

    time = np.arange(n_samples) / recording.get_sampling_frequency()

    for i, ch in enumerate(channel_idx):
        offset = i * 200  # Offset for visibility
        ax.plot(time, traces[:, ch] + offset, 'k', linewidth=0.5)

    ax.set_xlabel('Time (s)')
    ax.set_ylabel('Stored trace units (offset)')
    ax.set_title(f'Raw Traces ({n_channels} channels)')

    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Saved: {output_path}")
    else:
        plt.show()


def plot_power_spectrum(recording, output_path=None):
    """Plot power spectrum."""
    from scipy import signal

    # Get data from middle channel
    mid_ch = recording.get_num_channels() // 2
    n_samples = min(int(10 * recording.get_sampling_frequency()), recording.get_num_samples())

    traces = recording.get_traces(
        start_frame=0,
        end_frame=n_samples,
        channel_ids=[recording.channel_ids[mid_ch]]
    ).flatten()

    fs = recording.get_sampling_frequency()

    # Compute power spectrum
    freqs, psd = signal.welch(traces, fs, nperseg=4096)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.semilogy(freqs, psd)
    ax.set_xlabel('Frequency (Hz)')
    ax.set_ylabel('Power Spectral Density')
    ax.set_title(f'Power Spectrum (Channel {mid_ch})')
    ax.set_xlim(0, 5000)
    ax.axvline(300, color='r', linestyle='--', alpha=0.5, label='300 Hz')
    ax.axvline(6000, color='r', linestyle='--', alpha=0.5, label='6000 Hz')
    ax.legend()
    ax.grid(True, alpha=0.3)

    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Saved: {output_path}")
    else:
        plt.show()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Explore Neuropixels recording')
    parser.add_argument('data_path', help='Path to SpikeGLX recording')
    parser.add_argument('--stream', default='imec0.ap', help='Stream name (e.g. imec0.ap)')
    parser.add_argument('--plot', action='store_true', help='Generate plots')
    parser.add_argument('--output', default=None, help='Output directory for plots')

    args = parser.parse_args()

    recording = explore_recording(args.data_path, args.stream)

    if args.plot:
        import os
        if args.output:
            os.makedirs(args.output, exist_ok=True)
            plot_probe(recording, f"{args.output}/probe_map.png")
            plot_traces(recording, output_path=f"{args.output}/raw_traces.png")
            plot_power_spectrum(recording, f"{args.output}/power_spectrum.png")
        else:
            plot_probe(recording)
            plot_traces(recording)
            plot_power_spectrum(recording)

````

<a id="resource-ecf152e6f77246c6"></a>

### `scripts/export_to_phy.py`

<!-- embedded-resource: {"path":"scripts/export_to_phy.py","encoding":"utf-8","bytes":2700,"sha256":"2af490e43443a0473af4032c04b7ff5d860bfb45088ccb41c2430996ed0fa01c"} -->
````python
#!/usr/bin/env python
"""
Export sorting results to Phy for manual curation.

Usage:
    python export_to_phy.py metrics/analyzer --output phy_export/
"""

import argparse
from pathlib import Path

import spikeinterface.full as si
from spikeinterface.exporters import export_to_phy


def export_phy(
    analyzer_path: str,
    output_dir: str,
    copy_binary: bool = True,
    compute_amplitudes: bool = True,
    compute_pc_features: bool = True,
    n_jobs: int = -1,
):
    """Export to Phy format."""

    print(f"Loading analyzer from: {analyzer_path}")
    analyzer = si.load_sorting_analyzer(analyzer_path)

    print(f"Units: {len(analyzer.sorting.unit_ids)}")

    output_path = Path(output_dir)

    # Compute required extensions if missing
    if compute_amplitudes and analyzer.get_extension('spike_amplitudes') is None:
        print("Computing spike amplitudes...")
        analyzer.compute('spike_amplitudes')
    analyzer.compute('amplitude_scalings')

    if compute_pc_features and analyzer.get_extension('principal_components') is None:
        print("Computing principal components...")
        analyzer.compute('principal_components', n_components=5, mode='by_channel_local')

    print(f"Exporting to Phy: {output_path}")
    export_to_phy(
        analyzer,
        output_folder=output_path,
        copy_binary=copy_binary,
        compute_amplitudes=compute_amplitudes,
        compute_pc_features=compute_pc_features,
        n_jobs=n_jobs,
    )

    if analyzer.unit_ids.dtype.kind in {"U", "S", "O"}:
        print("[WARN] SpikeInterface 0.105 read_phy may fail on string IDs; preserve cluster_si_unit_ids.tsv for mapping.")
    print("\nExport complete!")
    print(f"To open in Phy, run:")
    print(f"  phy template-gui {output_path / 'params.py'}")


def main():
    parser = argparse.ArgumentParser(description='Export to Phy')
    parser.add_argument('analyzer', help='Path to sorting analyzer')
    parser.add_argument('--output', '-o', default='phy_export/', help='Output directory')
    parser.add_argument('--no-binary', action='store_true', help='Skip copying binary file')
    parser.add_argument('--no-amplitudes', action='store_true', help='Skip amplitude computation')
    parser.add_argument('--no-pc', action='store_true', help='Skip PC feature computation')
    parser.add_argument('--n-jobs', type=int, default=-1, help='Number of parallel jobs')

    args = parser.parse_args()

    export_phy(
        args.analyzer,
        args.output,
        copy_binary=not args.no_binary,
        compute_amplitudes=not args.no_amplitudes,
        compute_pc_features=not args.no_pc,
        n_jobs=args.n_jobs,
    )


if __name__ == '__main__':
    main()

````

<a id="resource-e9369f4efa8c9356"></a>

### `scripts/neuropixels_pipeline.py`

<!-- embedded-resource: {"path":"scripts/neuropixels_pipeline.py","encoding":"utf-8","bytes":12849,"sha256":"43b26e8a8511daf2342bfebb511ec3461ab0de896e817cb8f8b60379a22cb36d"} -->
````python
#!/usr/bin/env python3
"""
Neuropixels Data Analysis Pipeline (Best Practices Version)

Based on SpikeInterface, Allen Institute, and IBL recommendations.

Usage:
    python neuropixels_pipeline.py /path/to/spikeglx/data /path/to/output

References:
    - https://spikeinterface.readthedocs.io/en/stable/how_to/analyze_neuropixels.html
    - https://github.com/AllenInstitute/ecephys_spike_sorting
"""

import argparse
from pathlib import Path
import json
import spikeinterface.full as si
import numpy as np

from _common import validate_recording, apply_phase_correction, reference_by_shank
from compute_metrics import curate_units, METRIC_NAMES


def load_recording(data_path: str, stream_name: str = 'imec0.ap') -> si.BaseRecording:
    """Load a SpikeGLX or Open Ephys recording."""

    data_path = Path(data_path)

    # Auto-detect format
    if any(data_path.rglob('*.ap.bin')) or any(data_path.rglob('*.ap.meta')):
        # SpikeGLX format
        streams, _ = si.get_neo_streams('spikeglx', data_path)
        print(f"Available streams: {streams}")
        recording = si.read_spikeglx(data_path, stream_name=stream_name)
    elif any(data_path.rglob('*.oebin')):
        # Open Ephys format
        recording = si.read_openephys(data_path, stream_name=stream_name)
    else:
        raise ValueError(f"Unknown format in {data_path}")

    validate_recording(recording)
    print(f"Loaded recording:")
    print(f"  Channels: {recording.get_num_channels()}")
    print(f"  Duration: {recording.get_total_duration():.2f} s")
    print(f"  Sampling rate: {recording.get_sampling_frequency()} Hz")

    return recording


def preprocess(
    recording: si.BaseRecording,
    apply_phase_shift: bool = True,
    freq_min: float = 400.,
) -> tuple:
    """
    Apply standard Neuropixels preprocessing.

    Following SpikeInterface recommendations:
    1. High-pass filter at 400 Hz (not 300)
    2. Detect and remove bad channels
    3. Phase shift using acquisition ADC timing metadata
    4. Common median reference
    """
    print("Preprocessing...")

    # Step 1: High-pass filter
    validate_recording(recording)
    rec = si.highpass_filter(recording, freq_min=freq_min)
    print(f"  Applied high-pass filter at {freq_min} Hz")

    # Step 2: Detect bad channels
    bad_channel_ids, channel_labels = si.detect_bad_channels(rec)
    if len(bad_channel_ids) > 0:
        print(f"  Detected {len(bad_channel_ids)} bad channels: {bad_channel_ids}")
        rec = rec.remove_channels(bad_channel_ids)
    else:
        print("  No bad channels detected")

    # Step 3: Phase shift from acquisition timing metadata
    if apply_phase_shift:
        rec = apply_phase_correction(rec)
        print("  Applied phase shift correction")

    # Step 4: Common median reference
    rec = reference_by_shank(rec)
    print("  Applied common median reference")

    return rec, bad_channel_ids


def check_drift(recording: si.BaseRecording, output_folder: str) -> dict:
    """
    Detect peaks and check for drift before spike sorting.
    """
    print("Checking for drift...")

    from spikeinterface.sortingcomponents.peak_detection import detect_peaks
    from spikeinterface.sortingcomponents.peak_localization import localize_peaks

    job_kwargs = dict(n_jobs=8, chunk_duration='1s', progress_bar=True)

    # Get noise levels
    noise_levels = si.get_noise_levels(recording, return_in_uV=False)

    # Detect peaks
    peaks = detect_peaks(recording, method='locally_exclusive', method_kwargs={'noise_levels': noise_levels, 'detect_threshold': 5, 'radius_um': 50.0}, job_kwargs=job_kwargs)
    print(f"  Detected {len(peaks)} peaks")

    # Localize peaks
    peak_locations = localize_peaks(recording, peaks, method='center_of_mass', job_kwargs=job_kwargs)

    # Save drift plot
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(12, 6))

    # Subsample for plotting
    n_plot = min(100000, len(peaks))
    idx = np.random.choice(len(peaks), n_plot, replace=False)

    ax.scatter(
        peaks['sample_index'][idx] / recording.get_sampling_frequency(),
        peak_locations['y'][idx],
        s=1, alpha=0.1, c='k'
    )
    ax.set_xlabel('Time (s)')
    ax.set_ylabel('Depth (μm)')
    ax.set_title('Peak Activity (Check for Drift)')

    plt.savefig(f'{output_folder}/drift_check.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  Saved drift plot to {output_folder}/drift_check.png")

    # Peak depth spread reflects the population's spatial extent, not displacement
    # over time. Use a motion estimator (correct_motion below), not depth percentiles.
    return {
        'peaks': peaks,
        'peak_locations': peak_locations,
    }


def correct_motion(
    recording: si.BaseRecording,
    output_folder: str,
    preset: str = 'nonrigid_fast_and_accurate'
) -> si.BaseRecording:
    """Apply motion correction if needed."""
    print(f"Applying motion correction (preset: {preset})...")

    probe = recording.get_probe()
    if probe.shank_ids is None or len(np.unique(probe.shank_ids)) != 1:
        raise ValueError("Motion estimation in this pipeline requires one verified shank; select channels per shank first.")

    # correct_motion returns just the corrected recording by default. Pass
    # output_motion_info=True only if you also want the motion info dict (a tuple is
    # returned in that case).
    rec_corrected = si.correct_motion(
        recording,
        preset=preset,
        folder=f'{output_folder}/motion',
        n_jobs=8,
        chunk_duration='1s',
        progress_bar=True
    )

    print("  Motion correction complete")
    return rec_corrected


def run_spike_sorting(
    recording: si.BaseRecording,
    output_folder: str,
    sorter: str = 'kilosort4',
    motion_corrected: bool = False,
) -> si.BaseSorting:
    """Run spike sorting."""
    print(f"Running spike sorting with {sorter}...")

    sorter_folder = f'{output_folder}/sorting_{sorter}'
    sorter_params = {}
    if motion_corrected:
        # SpikeInterface 0.105.0 uses different motion flags for these sorters.
        if sorter in {'kilosort2_5', 'kilosort3', 'kilosort4'}:
            sorter_params['do_correction'] = False
        elif sorter == 'spykingcircus2':
            sorter_params['apply_motion_correction'] = False

    sorting = si.run_sorter(
        sorter,
        recording,
        folder=sorter_folder,
        verbose=True,
        **sorter_params,
    )

    print(f"  Found {len(sorting.unit_ids)} units")
    print(f"  Total spikes: {sorting.count_total_num_spikes()}")

    return sorting


def postprocess(
    sorting: si.BaseSorting,
    recording: si.BaseRecording,
    output_folder: str
) -> tuple:
    """Run post-processing and compute quality metrics."""
    print("Post-processing...")

    job_kwargs = dict(n_jobs=8, chunk_duration='1s', progress_bar=True)

    # Create analyzer
    analyzer = si.create_sorting_analyzer(
        sorting, recording,
        sparse=True,
        format='binary_folder',
        folder=f'{output_folder}/analyzer'
    )

    # Compute extensions (order matters)
    print("  Computing waveforms...")
    analyzer.compute('random_spikes', method='uniform', max_spikes_per_unit=500)
    analyzer.compute('waveforms', ms_before=1.5, ms_after=2.0, **job_kwargs)
    analyzer.compute('templates', operators=['average', 'std'])
    analyzer.compute('noise_levels')

    print("  Computing spike features...")
    analyzer.compute('spike_amplitudes', **job_kwargs)
    analyzer.compute('amplitude_scalings', **job_kwargs)
    analyzer.compute('correlograms', window_ms=100, bin_ms=1)
    analyzer.compute('unit_locations', method='monopolar_triangulation')
    analyzer.compute('template_similarity')

    print("  Computing quality metrics...")
    analyzer.compute('quality_metrics', metric_names=METRIC_NAMES)

    qm = analyzer.get_extension('quality_metrics').get_data()

    return analyzer, qm


def export_results(
    analyzer,
    sorting,
    recording,
    labels: dict,
    output_folder: str
):
    """Export results to various formats."""
    print("Exporting results...")

    # Get good units
    good_ids = [u for u, l in labels.items() if l == 'good']
    sorting_good = sorting.select_units(good_ids)
    sorting_good.save(folder=Path(output_folder) / 'sorting_curated')
    analyzer.sorting.set_property('curation_label', [labels[uid] for uid in analyzer.sorting.unit_ids])

    # Export to Phy
    phy_folder = f'{output_folder}/phy_export'
    si.export_to_phy(analyzer, phy_folder,
                     compute_pc_features=True,
                     compute_amplitudes=True, additional_properties=['curation_label'])
    print(f"  Phy export: {phy_folder}")

    # Generate report
    report_folder = f'{output_folder}/report'
    si.export_report(analyzer, report_folder, format='png')
    print(f"  Report: {report_folder}")

    # Save quality metrics
    qm = analyzer.get_extension('quality_metrics').get_data()
    qm.to_csv(f'{output_folder}/quality_metrics.csv')

    # Save labels
    with open(f'{output_folder}/unit_labels.json', 'w') as f:
        json.dump({str(k): v for k, v in labels.items()}, f, indent=2)

    # Save summary
    summary = {
        'total_units': len(sorting.unit_ids),
        'good_units': len(good_ids),
        'total_spikes': int(sorting.count_total_num_spikes()),
        'duration_s': float(recording.get_total_duration()),
        'n_channels': int(recording.get_num_channels()),
    }
    with open(f'{output_folder}/summary.json', 'w') as f:
        json.dump(summary, f, indent=2)

    print(f"  Summary: {summary}")


def run_pipeline(
    data_path: str,
    output_path: str,
    sorter: str = 'kilosort4',
    stream_name: str = 'imec0.ap',
    apply_motion_correction: bool = True,
    curation_method: str = 'allen',
    apply_phase_shift: bool = True
):
    """Run complete Neuropixels analysis pipeline."""

    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=True)

    # 1. Load data
    recording = load_recording(data_path, stream_name)

    # 2. Preprocess
    rec_preprocessed, bad_channels = preprocess(recording, apply_phase_shift=apply_phase_shift)

    # Save preprocessed
    preproc_folder = output_path / 'preprocessed'
    job_kwargs = dict(n_jobs=8, chunk_duration='1s', progress_bar=True)
    rec_preprocessed = rec_preprocessed.save(
        folder=str(preproc_folder),
        format='binary',
        **job_kwargs
    )

    # 3. Check drift
    check_drift(rec_preprocessed, str(output_path))

    # 4. Estimate and correct motion when explicitly enabled by pipeline settings.
    if apply_motion_correction:
        print("Estimating and applying motion correction...")
        rec_final = correct_motion(rec_preprocessed, str(output_path))
    else:
        print("Skipping external motion correction (disabled)")
        rec_final = rec_preprocessed

    # 5. Spike sorting
    sorting = run_spike_sorting(
        rec_final, str(output_path), sorter, motion_corrected=apply_motion_correction
    )

    # 6. Post-processing
    analyzer, qm = postprocess(sorting, rec_final, str(output_path))

    # 7. Curation
    labels = curate_units(qm, method=curation_method)

    # 8. Export
    export_results(analyzer, sorting, rec_final, labels, str(output_path))

    print("\n" + "="*50)
    print("Pipeline complete!")
    print(f"Output directory: {output_path}")
    print("="*50)

    return analyzer, sorting, qm, labels


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Neuropixels analysis pipeline (best practices)'
    )
    parser.add_argument('data_path', help='Path to SpikeGLX/OpenEphys recording')
    parser.add_argument('output_path', help='Output directory')
    parser.add_argument('--sorter', default='kilosort4',
                        choices=['kilosort4', 'kilosort3', 'spykingcircus2', 'mountainsort5'],
                        help='Spike sorter to use')
    parser.add_argument('--stream', default='imec0.ap', help='Stream name')
    parser.add_argument('--no-motion-correction', action='store_true',
                        help='Skip external motion correction; sorter defaults still apply')
    parser.add_argument('--no-phase-shift', action='store_true', help='Skip ADC phase correction after verifying acquisition timing')
    parser.add_argument('--curation', default='allen',
                        choices=['allen', 'ibl', 'strict'],
                        help='Curation method')

    args = parser.parse_args()

    run_pipeline(
        args.data_path,
        args.output_path,
        sorter=args.sorter,
        stream_name=args.stream,
        apply_motion_correction=not args.no_motion_correction,
        curation_method=args.curation,
        apply_phase_shift=not args.no_phase_shift,
    )

````

<a id="resource-4df5a2abc427fa16"></a>

### `scripts/preprocess_recording.py`

<!-- embedded-resource: {"path":"scripts/preprocess_recording.py","encoding":"utf-8","bytes":4794,"sha256":"921262d2ce3fb3b73b2fd0e04aed198b996ae1669fb5063f06e3de52d76d1b40"} -->
````python
#!/usr/bin/env python
"""
Preprocess Neuropixels recording.

Usage:
    python preprocess_recording.py /path/to/data --output preprocessed/ --format spikeglx
"""

import argparse
from pathlib import Path

import spikeinterface.full as si
from _common import validate_recording, apply_phase_correction, reference_by_shank


def preprocess_recording(
    input_path: str,
    output_dir: str,
    format: str = 'auto',
    stream_name: str = None,
    freq_min: float = 300,
    freq_max: float = 6000,
    phase_shift: bool = True,
    common_ref: bool = True,
    detect_bad: bool = True,
    n_jobs: int = -1,
):
    """Preprocess a Neuropixels recording."""

    print(f"Loading recording from: {input_path}")

    # Identify acquisition format explicitly; do not hide reader errors as fallback loads.
    source = Path(input_path)
    if format == 'auto':
        if source.suffix.lower() == '.nwb':
            format = 'nwb'
        elif any(source.rglob('*.ap.meta')):
            format = 'spikeglx'
        elif any(source.rglob('*.oebin')):
            format = 'openephys'
        else:
            format = 'saved'
    if format == 'spikeglx':
        recording = si.read_spikeglx(input_path, stream_name=stream_name or 'imec0.ap')
    elif format == 'openephys':
        recording = si.read_openephys(input_path, stream_name=stream_name)
    elif format == 'nwb':
        recording = si.read_nwb(input_path)
    elif format == 'saved':
        recording = si.load(input_path)
    else:
        raise ValueError(f"Unknown format: {format}")

    validate_recording(recording)
    if not 0 < freq_min < freq_max < recording.get_sampling_frequency() / 2:
        raise ValueError("Require 0 < freq_min < freq_max < Nyquist frequency.")

    print(f"Recording: {recording.get_num_channels()} channels, {recording.get_total_duration():.1f}s")

    # Preprocessing chain
    rec = recording

    # Bandpass filter
    print(f"Applying bandpass filter ({freq_min}-{freq_max} Hz)...")
    rec = si.bandpass_filter(rec, freq_min=freq_min, freq_max=freq_max)

    # Phase shift correction (for Neuropixels ADC)
    if phase_shift:
        print("Applying phase shift correction...")
        rec = apply_phase_correction(rec)

    # Bad channel detection
    if detect_bad:
        print("Detecting bad channels...")
        bad_channel_ids, bad_labels = si.detect_bad_channels(rec)
        if len(bad_channel_ids) > 0:
            print(f"  Removing {len(bad_channel_ids)} bad channels: {bad_channel_ids[:10]}...")
            rec = rec.remove_channels(bad_channel_ids)

    # Common median reference
    if common_ref:
        print("Applying common median reference...")
        rec = reference_by_shank(rec)

    # Save preprocessed
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    print(f"Saving preprocessed recording to: {output_path}")
    rec = rec.save(folder=output_path / 'preprocessed', n_jobs=n_jobs)

    # Save probe info
    probe = rec.get_probe()
    if probe is not None:
        from probeinterface import write_probeinterface
        write_probeinterface(output_path / 'probe.json', probe)

    print("Done!")
    print(f"  Output channels: {rec.get_num_channels()}")
    print(f"  Output duration: {rec.get_total_duration():.1f}s")

    return rec


def main():
    parser = argparse.ArgumentParser(description='Preprocess Neuropixels recording')
    parser.add_argument('input', help='Path to input recording')
    parser.add_argument('--output', '-o', default='preprocessed/', help='Output directory')
    parser.add_argument('--format', '-f', default='auto', choices=['auto', 'spikeglx', 'openephys', 'nwb'])
    parser.add_argument('--stream-name', default=None, help='Stream name for multi-probe recordings (e.g. imec0.ap)')
    parser.add_argument('--freq-min', type=float, default=300, help='Highpass cutoff (Hz)')
    parser.add_argument('--freq-max', type=float, default=6000, help='Lowpass cutoff (Hz)')
    parser.add_argument('--no-phase-shift', action='store_true', help='Skip phase shift correction')
    parser.add_argument('--no-cmr', action='store_true', help='Skip common median reference')
    parser.add_argument('--no-bad-channel', action='store_true', help='Skip bad channel detection')
    parser.add_argument('--n-jobs', type=int, default=-1, help='Number of parallel jobs')

    args = parser.parse_args()

    preprocess_recording(
        args.input,
        args.output,
        format=args.format,
        stream_name=args.stream_name,
        freq_min=args.freq_min,
        freq_max=args.freq_max,
        phase_shift=not args.no_phase_shift,
        common_ref=not args.no_cmr,
        detect_bad=not args.no_bad_channel,
        n_jobs=args.n_jobs,
    )


if __name__ == '__main__':
    main()

````

<a id="resource-3a657697bd1290dc"></a>

### `scripts/run_sorting.py`

<!-- embedded-resource: {"path":"scripts/run_sorting.py","encoding":"utf-8","bytes":2723,"sha256":"dc9c4211949be273587b6d772747e6227f00feb2f4b7f3da5bee8519dbd067a1"} -->
````python
#!/usr/bin/env python
"""
Run spike sorting on preprocessed recording.

Usage:
    python run_sorting.py preprocessed/ --sorter kilosort4 --output sorting/
"""

import argparse
from pathlib import Path

import spikeinterface.full as si
from _common import load_saved, validate_recording


# Default parameters for each sorter
SORTER_DEFAULTS = {
    'kilosort4': {
        'do_CAR': False,
        'batch_size': 60000,
        'nblocks': 1,
        'Th_learned': 8,
        'Th_universal': 9,
    },
    'kilosort3': {
        'car': False,  # Kilosort3 parameter; filtering/whitening stay sorter-specific
    },
    'spykingcircus2': {
        'apply_preprocessing': False,
    },
    'mountainsort5': {
        'filter': False,
        'whiten': True,
    },
}


def run_sorting(
    input_path: str,
    output_dir: str,
    sorter: str = 'kilosort4',
    sorter_params: dict = None,
    n_jobs: int = -1,
):
    """Run spike sorting."""

    print(f"Loading preprocessed recording from: {input_path}")
    recording = load_saved(input_path, 'preprocessed')
    validate_recording(recording)
    si.set_global_job_kwargs(n_jobs=n_jobs, chunk_duration='1s')

    print(f"Recording: {recording.get_num_channels()} channels, {recording.get_total_duration():.1f}s")

    # Get sorter parameters
    params = SORTER_DEFAULTS.get(sorter, {}).copy()
    if sorter_params:
        params.update(sorter_params)

    print(f"Running {sorter} with params: {params}")

    output_path = Path(output_dir)

    # Run sorter (note: parameter is 'folder' not 'output_folder' in newer SpikeInterface)
    sorting = si.run_sorter(
        sorter,
        recording,
        folder=output_path / f'{sorter}_output',
        verbose=True,
        **params,
    )

    print(f"\nSorting complete!")
    print(f"  Units found: {len(sorting.unit_ids)}")
    print(f"  Total spikes: {sorting.count_total_num_spikes()}")

    # Save sorting
    sorting.save(folder=output_path / 'sorting')
    print(f"  Saved to: {output_path / 'sorting'}")

    return sorting


def main():
    parser = argparse.ArgumentParser(description='Run spike sorting')
    parser.add_argument('input', help='Path to preprocessed recording')
    parser.add_argument('--output', '-o', default='sorting/', help='Output directory')
    parser.add_argument('--sorter', '-s', default='kilosort4',
                       choices=['kilosort4', 'kilosort3', 'spykingcircus2', 'mountainsort5'])
    parser.add_argument('--n-jobs', type=int, default=-1, help='Number of parallel jobs')

    args = parser.parse_args()

    run_sorting(
        args.input,
        args.output,
        sorter=args.sorter,
        n_jobs=args.n_jobs,
    )


if __name__ == '__main__':
    main()

````
