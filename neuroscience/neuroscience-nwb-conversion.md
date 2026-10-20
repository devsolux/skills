---
name: neuroscience-nwb-conversion
description: "Converts neuroscience acquisition data to Neurodata Without Borders files with NeuroConv and PyNWB, preserves metadata and timebases, checks evidence-based clock alignment, and produces schema validation, NWB Inspector findings and round-trip checks. Use for NWB conversion and synchronization of planar single-channel two-photon TIFF imaging plus timestamped behavioral position CSV; this skill does not perform spike sorting or claim tested support for arbitrary acquisition formats."
relations: "healthcare-ai-neurokit2, machine-learning-aeon, neuroscience-bids, neuroscience-neuropixels-analysis"
metadata:
  category: "neuroscience"
  display-name: "Validated NWB conversion"
  source-file: "neuroscience/neuroscience-nwb-conversion.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Converts neuroscience acquisition data to Neurodata Without Borders files with NeuroConv and PyNWB, preserves metadata and timebases, checks evidence-based clock alignment, and produces schema validation, NWB Inspector…"
---

# Validated NWB conversion

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize neuroscience-nwb-conversion --output /tmp/neuroscience-nwb-conversion-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Supported streams

The executable workflow covers two explicit input streams in one session:

| Input | NWB representation | Tested constraints |
| --- | --- | --- |
| Two-photon grayscale multi-page TIFF + frame timestamps CSV | Acquisition `TwoPhotonSeries` named `Imaging` through NeuroConv | One channel, one plane, one 2D image per page, fixed shape and dtype |
| Calibrated position CSV (`time_s,x,y`) | Behavior `Position` / `SpatialSeries` through PyNWB | Coordinates in m, cm or mm; converted to meters without temporal resampling |

Other acquisition readers require their own format-specific tests. In particular, this helper does
not decode SpikeGLX, Open Ephys, multichannel TIFF, volumetric TIFF, compressed video, or pixel-to-world
calibration. Do not rename an arbitrary numeric table to a supported stream.

## Install the tested environment

```bash
uv venv --python 3.12 nwb-env
uv pip install --python nwb-env/bin/python 'neuroconv[tiff]==0.10.2' pynwb==4.2.0 \
  nwbinspector==0.7.2 roiextractors==0.10.0 tifffile==2026.9.20 \
  zarr==2.18.7 hdmf-zarr==0.11.3
```

Keep both Zarr pins even for an HDF5-only conversion: NeuroConv 0.10.2 imports its backend
configuration modules at startup, and the tested unconstrained Zarr 3.4.0 installation failed on
`zarr.codec_registry`. The pinned environment ran the real conversion, PyNWB validation and
Inspector successfully on macOS ARM64. The dependency resolver supplies NumPy and HDF5 support.
These are compatibility pins, not claims that Zarr 2 and hdmf-zarr 0.11.3 are the latest releases.
Current interface checks and the tested dependency exception are recorded in
[references/upstream-review.md](#resource-5f31da6e225648dd).

## Workflow

1. Inventory the actual inputs and acquisition metadata. Identify image plane/channel, optical
   settings, subject/session identifiers, timezone, behavior coordinate system, units and the
   timestamp clock for every stream. Preserve originals. Do not replace missing metadata with
   plausible defaults from a sample config.
2. Copy [assets/session-template.json](#resource-f00fad91511d3cec) beside the raw data and
   replace the explicitly synthetic values. Paths resolve from that JSON file. Read
   [references/input-contract.md](#resource-c90e988207c3cff4) for the exact CSV and metadata
   contract and the pulse-pair variant. TIFF pixels are retained as acquired; a raw arbitrary-unit
   intensity does not become a photon count merely by changing its unit label.
3. Establish the common timebase from acquisition evidence. Frame timestamps must already be
   reference-clock seconds since the timezone-aware session start. For position, provide either
   a documented shared clock or matched synchronization pulses. The helper fits one affine clock
   transform, checks its residual against a specified tolerance, and refuses extrapolation beyond
   the pulse range. It never estimates synchronization from coincident-looking neural/behavioral
   signals. Clock resets or nonlinear drift require an explicitly validated piecewise mapping.
4. Execute the converter. Inputs must have finite, strictly increasing timestamps and matching
   image/timestamp counts. Explicitly declare one channel and one plane; known TIFF channel/plane
   metadata must agree. Grayscale pages alone cannot exclude undocumented interleaving.
   The acquisition samples stay intact; only coordinate units and, when
   evidenced, behavior timestamps are transformed.
5. Read the `.validation.json` alongside the NWB file. Schema compliance, Inspector findings and
   data equality answer different questions. The script exits with an error for schema failures
   and flags critical Inspector findings for review in the report. Review all findings in context;
   successful validation cannot establish that anatomical labels, pulse pairing or calibration
   supplied by the user are correct.
6. Deliver the NWB, validation JSON, original conversion config and an explanation of remaining
   metadata gaps or Inspector findings. No upload or archive submission is part of this workflow.

## Execute

Run the following from the skill directory, with paths to the actual analysis files:

```bash
nwb-env/bin/python scripts/convert_session.py /path/to/session.json --output /path/to/session.nwb
```

`nwb-env` must point to the environment created above; the absolute example input paths are
illustrative. The command requires a `.nwb` output and refuses to overwrite an existing NWB or
validation report. Output contains source and converter checksums,
package versions, full supplied metadata, units and clock-fit provenance in both a scratch record
and the validation report. When adapting this command for large data, TIFF writes are iterative
and equality checking loads one frame at a time; position CSV currently loads into memory.
Round-trip checks also verify dtype, unit scaling, optical-channel links, subject metadata,
position reference frame, common time origin and embedded provenance. Inspector findings requiring
review appear in the CLI summary; exit zero alone does not mean the file is scientifically correct.
An exception during writing or round-trip checks can leave an incomplete NWB without a report;
retain the error and use a fresh output path after correcting the cause.

The real-library test converts eight non-square uint16 images with irregular frame timing plus
four position samples, asserts exact pixel and timestamp round trips, and checks centimeter-to-meter
conversion. A second integration test recovers a known 1000-ppm clock drift and 50-ms offset from
three matched pulses. Duplicate timestamps, mismatched frame counts, absent clock evidence,
nonlinear pulse disagreement and missing timezone are rejection cases. The mapping is
TIFF `(time,y,x)` to NWB `(time,x,y)`, explicitly checked against every transposed source page. NWB Inspector flags the short fixture
with a critical orientation heuristic because width exceeds frame count; the report retains that
finding and adds the exact frame/timestamp equality evidence. No transpose is performed merely to
satisfy a longest-axis heuristic.

## Primary references

- [NeuroConv TIFF conversion](https://neuroconv.readthedocs.io/en/stable/conversion_examples_gallery/imaging/tiff.html)
- [NeuroConv temporal alignment](https://neuroconv.readthedocs.io/en/stable/user_guide/temporal_alignment.html)
- [PyNWB](https://github.com/NeurodataWithoutBorders/pynwb)
- [NWB Inspector and its relation to schema validation](https://github.com/NeurodataWithoutBorders/nwbinspector)

## Runtime notes

### Environment and dependencies

Requires Python 3.12 with neuroconv[tiff] 0.10.2, PyNWB 4.2.0, NWB Inspector 0.7.2, roiextractors 0.10.0, tifffile 2026.9.20, zarr 2.18.7 and hdmf-zarr 0.11.3. Local HDF5 file access is required. Network is needed only for installation; no credentials.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-neuroconv": "0.10.2",
  "package-pynwb": "4.2.0",
  "package-nwbinspector": "0.7.2"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/session-template.json`](#resource-f00fad91511d3cec)
- [`references/input-contract.md`](#resource-c90e988207c3cff4)
- [`references/upstream-review.md`](#resource-5f31da6e225648dd)
- [`scripts/convert_session.py`](#resource-ea9100bb3455d4f4)

<a id="resource-f00fad91511d3cec"></a>

### `assets/session-template.json`

<!-- embedded-resource: {"path":"assets/session-template.json","encoding":"utf-8","bytes":1340,"sha256":"efe7d85508eec5fe49fba5bfc5c0c6785ffe1fe2588e7b55bb2838016992c9d9"} -->
````json
{
  "identifier": "synthetic-demonstration-session",
  "session_description": "Synthetic TIFF and position conversion demonstration; replace all experimental metadata",
  "session_start_time": "2020-01-01T12:00:00+00:00",
  "experimenter": [
    "Synthetic Example"
  ],
  "institution": "Synthetic test institution",
  "lab": "Synthetic test lab",
  "subject": {
    "subject_id": "synthetic",
    "species": "Mus musculus",
    "sex": "U",
    "age": "P90D"
  },
  "tiff": "imaging.tif",
  "frame_times_csv": "frames.csv",
  "position_csv": "position.csv",
  "position_unit": "cm",
  "position_reference_frame": "Origin at lower-left arena corner, x right, y up",
  "position_description": "Synthetic calibrated animal position",
  "synchronization": {
    "shared_clock_evidence": "Synthetic fixture: both timestamp vectors generated from one clock"
  },
  "imaging": {
    "num_channels": 1,
    "num_planes": 1,
    "device": "SyntheticMicroscope",
    "device_description": "Synthetic two-photon imaging source",
    "description": "Synthetic single-plane single-channel frames",
    "indicator": "synthetic fluorescence",
    "location": "synthetic test plane",
    "unit": "a.u.",
    "excitation_nm": 920.0,
    "emission_nm": 510.0,
    "optical_channel_description": "Synthetic green channel",
    "modality": "two-photon"
  }
}

````

<a id="resource-c90e988207c3cff4"></a>

### `references/input-contract.md`

<!-- embedded-resource: {"path":"references/input-contract.md","encoding":"utf-8","bytes":4842,"sha256":"9677db406ecfd6bff0c77db55bc7db41648fab87dd58f55e25ccddc5d3eb4074"} -->
````markdown
# Input contract and clock evidence

Use `assets/session-template.json` as a shape template only. Every experimental field is synthetic.
The helper requires timezone-aware ISO 8601 `session_start_time`, a stable unique `identifier`,
session description, experimenter list, lab, institution and a PyNWB Subject mapping. Keep subject
IDs pseudonymous where the dataset requires it. Do not confuse wall-clock time with elapsed sample
seconds or infer a timezone from the computer running the conversion.

`imaging.modality` must explicitly equal `two-photon`; other or missing modalities are rejected.
`imaging` supplies device name/description, series/plane description, indicator, anatomical location,
intensity unit, excitation and emission wavelengths in **nanometers**, and optical-channel description.
The helper implements a two-photon series; optical metadata must describe that actual acquisition.
Subject fields are passed through to PyNWB and retained in the full provenance config.
The optional `subject.date_of_birth` uses timezone-aware ISO 8601 text, converted to a datetime for
PyNWB. Session and position descriptions, optical text fields, and every experimenter name must be
nonempty. The position reference frame must describe the calibrated coordinates actually supplied.

Set integer `imaging.num_channels: 1` and `imaging.num_planes: 1` only after checking the acquisition
layout. The helper rejects multiple TIFF series, color/palette samples, or explicit non-singleton
channel/depth axes. Missing TIFF layout metadata does not prove a single channel or plane: a stack
of interleaved grayscale pages can look identical to a time sequence. Resolve that from microscope
metadata before conversion. OME multi-channel or volumetric input needs a separately tested reader.

Image timestamps CSV has exactly one column:

```csv
time_s
0.0
0.1
0.203
```

There must be one row per grayscale TIFF page. Dropped frames are represented by gaps in the actual
timestamps, not by silently reindexing to a nominal rate. The nominal rate supplied internally to
NeuroConv is only an initial reader parameter; every recorded frame receives its explicit timestamp.
A reordered TIFF must be paired with correspondingly reordered acquisition timestamps before use.

Position CSV has exactly these columns:

```csv
time_s,x,y
0.0,10.0,20.0
0.2,10.3,20.2
0.4,10.8,20.1
```

Every CSV row must have exactly the header's number of fields. Extra values, missing fields,
nonfinite values and nonincreasing time values are rejected rather than silently discarded.

`position_unit` is `m`, `cm` or `mm`; `position_reference_frame` describes origin and axis directions,
and `position_description` records measurement/calibration context. Pixel inputs are rejected because
a scale, lens correction and coordinate transform cannot be inferred from the CSV alone. Coordinates
are converted once to meters and written with `unit="meters"` and default conversion 1.0.

For a real shared clock, record the acquisition evidence, for example a shared DAQ counter that
actually timestamps both streams. Similar nominal sampling rates and matching file creation dates
are not evidence of shared timing.

```json
"synchronization": {
  "shared_clock_evidence": "Both vectors are acquisition DAQ counter timestamps, converted with its recorded tick rate"
}
```

For separate clocks, provide **already matched** pulse pairs; this helper does not discover
correspondences or correct missing pulses. The CSV columns are `device_time_s,reference_time_s`.
At least three distinct, increasing pairs must span the entire behavior interval. Specify the
maximum acceptable residual in seconds from the experiment's timing precision requirement:

```json
"synchronization": {
  "pulse_pairs_csv": "sync.csv",
  "max_residual_s": 0.001
}
```

The fitted map is `reference_seconds = slope * device_seconds + offset_seconds`.
Evaluation centers device times at the first pulse to reduce loss of numerical precision. The
report preserves that origin, the centered intercept, each pulse residual and both clocks' support
intervals. All reference seconds use the explicit NWB `timestamps_reference_time`, equal to this
converter's `session_start_time`; device seconds must use the same device origin in behavior and
pulse CSVs. A shared clock requires a shared epoch as well as a shared tick rate.
Inspect residuals and drift over the session before choosing the tolerance. A small least-squares
residual from only three pulses does not rule out unobserved clock jumps between them; record pulse
coverage and acquisition interruptions. Pulse extrapolation is rejected even when a linear fit is
excellent. If pulses fail the model, segment on evidence or use dense event timestamps with an
independently tested converter; do not loosen the tolerance just to make validation pass.

````

<a id="resource-5f31da6e225648dd"></a>

### `references/upstream-review.md`

<!-- embedded-resource: {"path":"references/upstream-review.md","encoding":"utf-8","bytes":4023,"sha256":"41bd3978155c6558069d56c42d706dddd81a3f6097121ca2291fc3997b28f47c"} -->
````markdown
# Upstream review: 2026-10-01

This skill targets NeuroConv 0.10.2, PyNWB 4.2.0, NWB Inspector 0.7.2, roiextractors 0.10.0
and tifffile 2026.9.20. Release metadata was checked against official PyPI records; public current
documentation and installed release source were checked separately. There are no remote service
endpoints, authentication or pagination in this local conversion workflow.

## Interfaces used

- [TIFF conversion](https://neuroconv.readthedocs.io/en/stable/conversion_examples_gallery/imaging/tiff.html):
  `TiffImagingInterface(file_paths=..., sampling_frequency=..., num_channels=1, num_planes=1,
  metadata_key=...)` uses the multi-page extractor. Use `file_paths`, since singular `file_path` is
  deprecated in the installed release. The helper deliberately supports only planar single-channel
  data; it does not infer interleaving from page dimensions. Some published TIFF examples describe
  `CZT` as the default while the installed 0.10.2 signature has `ZCT`; this distinction has no effect
  when both channel and plane counts are one. Do not generalize this helper to multi-plane inputs.
- [Optical metadata](https://neuroconv.readthedocs.io/en/stable/how_to/annotate_ophys_metadata.html):
  metadata dictionaries use `Devices`, `Ophys.ImagingPlanes`, and `Ophys.MicroscopySeries`, linked by
  `device_metadata_key` and `imaging_plane_metadata_key`. Runtime round trips verify the resulting
  device and optical channel, rather than treating a populated dictionary as proof of correct links.
- [Temporal alignment](https://neuroconv.readthedocs.io/en/stable/user_guide/temporal_alignment.html):
  `set_aligned_timestamps(aligned_timestamps=...)` assigns explicit common-clock seconds.
  `add_to_nwbfile(..., always_write_timestamps=True)` preserves irregular frame times. The helper's
  residual-checked affine fit is its own method, not NeuroConv's piecewise interpolation API.
- [PyNWB optical physiology](https://pynwb.readthedocs.io/en/stable/pynwb.ophys.html):
  TwoPhotonSeries data uses time, x, y axes; optical excitation/emission wavelengths are nanometers.
  [SpatialSeries](https://pynwb.readthedocs.io/en/stable/pynwb.behavior.html) uses time by coordinate;
  data already converted to meters retains conversion 1 and offset 0. No spatial image calibration
  is invented from pixel indices.
- [PyNWB validation](https://pynwb.readthedocs.io/en/stable/validation.html):
  `validate(path=...)` checks the stored schema and returns errors in PyNWB 4.2.0. The helper reads
  the written file within the `NWBHDF5IO` context while datasets are accessible.
- [NWB Inspector](https://github.com/NeurodataWithoutBorders/nwbinspector):
  installed 0.7.2 `inspect_nwbfile(path, skip_validate=True)` yields InspectorMessage objects after
  separate schema validation. Messages retain importance, check name, location and explanation.
  Inspection errors and critical findings are review flags; Inspector does not establish correct
  subject identity, source calibration or pulse matching. The documentation host was inaccessible
  during review; the released package source and real inspection were checked instead.

## Dependency compatibility and verification boundary

Zarr 3.4.0 and hdmf-zarr 0.14.0 are newer than this skill's compatibility pins. NeuroConv 0.10.2's
backend configuration imports `zarr.codec_registry`, which is absent in the tested Zarr 3 stack.
Retain Zarr 2.18.7 and hdmf-zarr 0.11.3 for this release even for HDF5 writes. This is a tested
compatibility exception, not a recommendation for other Zarr workflows.

The suite uses tiny synthetic TIFF/CSV inputs with actual library conversion, schema validation,
Inspector and pixel/time/metadata round trips. It also exercises pulse drift, invalid layouts,
malformed CSVs and metadata rejection. It does not validate real acquisition hardware, anatomical
labels, channel identity, missing-pulse correspondence, nonlinear clock drift, cloud archives,
large-file performance or conversion formats outside the stated scope.

````

<a id="resource-ea9100bb3455d4f4"></a>

### `scripts/convert_session.py`

<!-- embedded-resource: {"path":"scripts/convert_session.py","encoding":"utf-8","bytes":16098,"sha256":"8de66511b2adb49bd02e1a9a2a6c1953626a09452275b306bbf2bf8bf24453e7"} -->
````python
"""Convert planar TIFF imaging and timestamped position CSV to validated NWB."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
import hashlib
import importlib.metadata
import json
from pathlib import Path


def digest(path):
    checksum = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def read_numeric_csv(path, columns):
    import numpy as np
    with Path(path).open(newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != columns:
            raise ValueError(f"{path}: expected exactly {columns}")
        try:
            rows = []
            for row in reader:
                if None in row or any(row[k] is None for k in columns):
                    raise ValueError("Row width differs from the header")
                rows.append([float(row[k]) for k in columns])
            values = np.asarray(rows, dtype=float)
        except (TypeError, ValueError) as error:
            raise ValueError(f"{path}: nonnumeric or missing data") from error
    if values.ndim != 2 or len(values) < 2 or not np.isfinite(values).all():
        raise ValueError(f"{path}: need at least two finite rows")
    if (np.diff(values[:, 0]) <= 0).any():
        raise ValueError(f"{path}: timestamps must be strictly increasing")
    return values


def align_behavior(times, synchronization, base):
    import numpy as np
    times = np.asarray(times, dtype=float)
    if times.ndim != 1 or len(times) < 2 or not np.isfinite(times).all() or (np.diff(times) <= 0).any():
        raise ValueError("Behavior timestamps must be finite and strictly increasing")
    shared = synchronization.get("shared_clock_evidence")
    pulses = synchronization.get("pulse_pairs_csv")
    if bool(shared) == bool(pulses):
        raise ValueError("Supply either shared_clock_evidence or pulse_pairs_csv")
    if shared:
        if not isinstance(shared, str) or not shared.strip():
            raise ValueError("Shared-clock evidence must be a nonempty description")
        return times.copy(), {"method": "shared_clock", "evidence": shared, "slope": 1., "offset_s": 0.}
    pairs = read_numeric_csv(base / pulses, ["device_time_s", "reference_time_s"])
    if len(pairs) < 3 or (np.diff(pairs[:, 1]) <= 0).any():
        raise ValueError("At least three ordered, matched pulse pairs are required")
    tolerance = float(synchronization["max_residual_s"])
    if not np.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("max_residual_s must be finite and positive")
    # Center the device clock to avoid fitting against a large absolute origin.
    device_origin, reference_origin = pairs[0]
    slope, centered_offset = np.polyfit(pairs[:, 0] - device_origin, pairs[:, 1] - reference_origin, 1)
    offset = reference_origin + centered_offset - slope * device_origin
    residuals = slope * (pairs[:, 0] - device_origin) + centered_offset - (pairs[:, 1] - reference_origin)
    residual = float(np.max(np.abs(residuals)))
    if not np.isfinite([slope, offset, residual]).all() or slope <= 0 or residual > tolerance:
        raise ValueError(f"Clock fit failed: maximum residual {residual:g} s")
    if times[0] < pairs[0, 0] or times[-1] > pairs[-1, 0]:
        raise ValueError("Behavior times exceed pulse support; affine extrapolation is not validated")
    aligned = slope * (times - device_origin) + centered_offset + reference_origin
    if not np.isfinite(aligned).all() or (np.diff(aligned) <= 0).any():
        raise ValueError("Clock mapping produced invalid or indistinguishable timestamps")
    return aligned, {"method": "matched_pulse_affine", "slope": float(slope),
           "offset_s": float(offset), "max_residual_s": residual, "tolerance_s": tolerance,
           "device_origin_s": float(device_origin), "reference_origin_s": float(reference_origin),
           "centered_offset_s": float(centered_offset), "pulse_residuals_s": residuals.tolist(),
           "device_support_s": pairs[[0, -1], 0].tolist(), "reference_support_s": pairs[[0, -1], 1].tolist(),
           "pulse_pairs": len(pairs), "pulse_sha256": digest(base / pulses)}


def convert(config_path, output):
    import numpy as np
    import tifffile
    from neuroconv.datainterfaces import TiffImagingInterface
    from pynwb import NWBFile, NWBHDF5IO, validate
    from pynwb.behavior import Position, SpatialSeries
    from pynwb.file import Subject
    from nwbinspector import inspect_nwbfile

    config_path, output = Path(config_path), Path(output)
    config = json.loads(config_path.read_text())
    base = config_path.resolve().parent
    if output.suffix.lower() != ".nwb":
        raise ValueError("Output must use the .nwb extension")
    report_path = output.with_suffix(".validation.json")
    for path in (output, report_path):
        if path.exists():
            raise FileExistsError(f"Refusing to overwrite {path}")
    start = datetime.fromisoformat(config["session_start_time"])
    if start.utcoffset() is None:
        raise ValueError("session_start_time needs an explicit timezone")
    for field in ("identifier", "session_description", "institution", "lab", "position_reference_frame", "position_description"):
        if not isinstance(config.get(field), str) or not config[field].strip():
            raise ValueError(f"Missing {field}")
    if not isinstance(config.get("experimenter"), list) or not config["experimenter"] or any(
        not isinstance(name, str) or not name.strip() for name in config["experimenter"]
    ):
        raise ValueError("experimenter must be a nonempty list of names")
    optics = config["imaging"]
    for key in ("num_channels", "num_planes"):
        if type(optics.get(key)) is not int or optics[key] != 1:
            raise ValueError(f"imaging.{key} must explicitly equal 1; interleaved channels/planes are unsupported")
    tiff_path = base / config["tiff"]
    frame_times = read_numeric_csv(base / config["frame_times_csv"], ["time_s"])[:, 0]
    behavior = read_numeric_csv(base / config["position_csv"], ["time_s", "x", "y"])
    with tifffile.TiffFile(tiff_path) as tiff:
        if len(tiff.pages) != len(frame_times) or len(tiff.pages[0].shape) != 2:
            raise ValueError("Expected one grayscale 2D TIFF page per frame timestamp")
        shape, dtype = tiff.pages[0].shape, tiff.pages[0].dtype
        if any(p.shape != shape or p.dtype != dtype for p in tiff.pages):
            raise ValueError("TIFF pages differ in shape or dtype")
        if any(p.samplesperpixel != 1 or p.photometric not in (0, 1) for p in tiff.pages):
            raise ValueError("TIFF pages must contain grayscale intensity samples")
        if len(tiff.series) != 1 or any(
            size > 1 and axis in "CZS" for axis, size in zip(tiff.series[0].axes, tiff.series[0].shape)
        ):
            raise ValueError("TIFF metadata identifies multiple series, channels, samples or depth planes")
    position_units = {"m": 1., "cm": .01, "mm": .001}
    if config["position_unit"] not in position_units:
        raise ValueError("Position unit must be m, cm or mm; pixels require calibrated coordinates")
    position_m = behavior[:, 1:] * position_units[config["position_unit"]]
    aligned, alignment = align_behavior(behavior[:, 0], config["synchronization"], base)
    if min(frame_times[0], aligned[0]) < 0:
        raise ValueError("This converter requires nonnegative seconds since session_start_time")
    if optics.get("modality") != "two-photon":
        raise ValueError("imaging.modality must explicitly be two-photon for this converter")
    for key in ("device", "device_description", "description", "indicator", "location", "unit", "optical_channel_description"):
        if not isinstance(optics.get(key), str) or not optics[key].strip():
            raise ValueError(f"Missing imaging.{key}; do not invent acquisition metadata")
    for key in ("excitation_nm", "emission_nm"):
        if not np.isfinite(float(optics[key])) or float(optics[key]) <= 0:
            raise ValueError(f"imaging.{key} must be positive and finite")
    subject_metadata = dict(config["subject"])
    if "date_of_birth" in subject_metadata:
        birth = datetime.fromisoformat(subject_metadata["date_of_birth"])
        if birth.utcoffset() is None:
            raise ValueError("subject.date_of_birth needs an explicit timezone")
        subject_metadata["date_of_birth"] = birth
    nwb = NWBFile(session_description=config["session_description"], identifier=config["identifier"],
                  session_start_time=start, timestamps_reference_time=start, experimenter=config["experimenter"],
                  institution=config["institution"], lab=config["lab"], subject=Subject(**subject_metadata))
    interface = TiffImagingInterface(file_paths=[str(tiff_path)], sampling_frequency=float(1 / np.median(np.diff(frame_times))),
                                     num_channels=1, num_planes=1, metadata_key="imaging", verbose=False)
    interface.set_aligned_timestamps(aligned_timestamps=frame_times)
    metadata = interface.get_metadata()
    metadata["Devices"] = {"microscope": {"name": optics["device"], "description": optics["device_description"]}}
    metadata["Ophys"]["ImagingPlanes"] = {"plane": {
        "name": "ImagingPlane", "description": optics["description"], "device_metadata_key": "microscope",
        "excitation_lambda": float(optics["excitation_nm"]), "indicator": optics["indicator"], "location": optics["location"],
        "optical_channel": [{"name": "channel", "description": optics["optical_channel_description"],
                             "emission_lambda": float(optics["emission_nm"])}]}}
    metadata["Ophys"]["MicroscopySeries"]["imaging"].update(
        name="Imaging", description=optics["description"], unit=optics["unit"], imaging_plane_metadata_key="plane")
    interface.add_to_nwbfile(nwbfile=nwb, metadata=metadata, always_write_timestamps=True)
    series = SpatialSeries(name="Position", data=position_m, timestamps=aligned,
                           unit="meters", reference_frame=config["position_reference_frame"],
                           description=f"Source coordinates in {config['position_unit']}; converted to meters. {config['position_description']}")
    nwb.create_processing_module(name="behavior", description="Measured animal position").add(Position(spatial_series=series))
    provenance = {"source_sha256": {key: digest(base / config[key]) for key in ("tiff", "frame_times_csv", "position_csv")},
                  "config_sha256": digest(config_path), "configuration": config, "alignment": alignment,
                  "converter_sha256": digest(__file__), "timestamps_reference_time": start.isoformat(),
                  "axis_mapping": "TIFF (time,y,x) -> NWB (time,x,y)",
                  "versions": {name: importlib.metadata.version(name) for name in ("neuroconv", "pynwb", "nwbinspector", "roiextractors", "tifffile", "zarr", "hdmf-zarr")}}
    nwb.add_scratch(json.dumps(provenance), name="conversion_provenance", description="Source metadata, checksums and clock mapping")
    output.parent.mkdir(parents=True, exist_ok=True)
    with NWBHDF5IO(str(output), "w-") as io:
        io.write(nwb)
    errors = [str(error) for error in validate(path=str(output))]
    findings = []
    for message in inspect_nwbfile(output, skip_validate=True):
        if message is not None:
            findings.append({"importance": message.importance.name, "check": message.check_function_name,
                             "message": message.message, "location": message.location})
    with NWBHDF5IO(str(output), "r") as io, tifffile.TiffFile(tiff_path) as tiff:
        restored = io.read()
        image = restored.acquisition["Imaging"]
        np.testing.assert_array_equal(image.timestamps[:], frame_times)
        for index, page in enumerate(tiff.pages):
            np.testing.assert_array_equal(image.data[index], page.asarray().T)
        restored_position = restored.processing["behavior"]["Position"]["Position"]
        np.testing.assert_array_equal(restored_position.data[:], position_m)
        np.testing.assert_array_equal(restored_position.timestamps[:], aligned)
        if image.unit != optics["unit"] or restored_position.unit != "meters":
            raise ValueError("Units changed during round trip")
        if image.data.dtype != dtype or any(s.conversion != 1.0 or s.offset != 0.0 for s in (image, restored_position)):
            raise ValueError("Data dtype or unit scaling changed during round trip")
        plane = image.imaging_plane
        if (plane.device.name != optics["device"] or plane.location != optics["location"]
            or plane.device.description != optics["device_description"] or plane.description != optics["description"]
            or plane.indicator != optics["indicator"] or plane.excitation_lambda != float(optics["excitation_nm"])
            or len(plane.optical_channel) != 1
            or plane.optical_channel[0].description != optics["optical_channel_description"]
            or plane.optical_channel[0].emission_lambda != float(optics["emission_nm"])):
            raise ValueError("Optical metadata changed during round trip")
        if restored_position.reference_frame != config["position_reference_frame"]:
            raise ValueError("Position reference frame changed during round trip")
        if (restored.identifier != config["identifier"] or restored.session_start_time != start
            or restored.timestamps_reference_time != start):
            raise ValueError("Session metadata changed during round trip")
        for key in ("session_description", "institution", "lab"):
            if getattr(restored, key) != config[key]:
                raise ValueError(f"Session {key} changed during round trip")
        if list(restored.experimenter) != config["experimenter"]:
            raise ValueError("Experimenter metadata changed during round trip")
        for key in subject_metadata:
            if getattr(restored.subject, key) != getattr(nwb.subject, key):
                raise ValueError(f"Subject {key} changed during round trip")
        if json.loads(restored.scratch["conversion_provenance"].data) != provenance:
            raise ValueError("Conversion provenance changed during round trip")
    for finding in findings:
        if finding["check"] == "check_data_orientation" and finding["location"] == "/acquisition/Imaging":
            finding["review_evidence"] = "Time axis verified against all frame timestamps and every source TIFF page; short recordings can trigger the longest-axis heuristic"
    report = {**provenance, "schema_errors": errors, "inspector_findings": findings,
              "inspector_requires_review": any(f["importance"] in {"ERROR", "PYNWB_VALIDATION", "CRITICAL"} for f in findings),
              "roundtrip": {"all_frames_equal": True, "position_equal": True, "timestamps_equal": True,
                            "metadata_equal": True, "provenance_equal": True, "identity_unit_scaling": True,
                            "frame_count": len(frame_times), "position_samples": len(behavior)}}
    with report_path.open("x") as handle:
        handle.write(json.dumps(report, indent=2) + "\n")
    if errors:
        raise ValueError("NWB schema validation failed; inspect the validation JSON")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = convert(args.config, args.output)
    print(json.dumps({"output": str(args.output), "schema_errors": report["schema_errors"],
                      "inspector_requires_review": report["inspector_requires_review"],
                      "inspector_findings": len(report["inspector_findings"]), "roundtrip": report["roundtrip"]}, indent=2))


if __name__ == "__main__":
    main()

````
