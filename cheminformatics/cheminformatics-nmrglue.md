---
name: cheminformatics-nmrglue
description: "Processes calibrated one-dimensional complex NMR free-induction decays with nmrglue into phased spectra, peak candidates, and signed integration regions. Use for raw 1D NMR processing, ppm-axis verification, apodization, Fourier transformation, manual phasing, baseline correction, or reproducible spectral integration."
relations: "physics-uncertainty-and-units, proteomics-matchms, regulatory-analytical-method-validation"
metadata:
  category: "cheminformatics"
  display-name: "nmrglue: calibrated 1D FID processing"
  source-file: "cheminformatics/cheminformatics-nmrglue.md"
  updated: "2026-10-20"
  color: "#BE123C"
  vibe: "Processes calibrated one-dimensional complex NMR free-induction decays with nmrglue into phased spectra, peak candidates, and signed integration regions."
---

# nmrglue: calibrated 1D FID processing

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize cheminformatics-nmrglue --output /tmp/cheminformatics-nmrglue-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for a uniformly sampled complex 1D FID whose acquisition parameters and complex
frequency convention are available. The helper produces a descending ppm spectrum,
positive peak candidates, signed region integrals, and a reproducible processing report.
It does not identify compounds or assign resonances.

The executable accepts a NumPy `.npz` containing exactly one complex `fid` array or a
canonical 1D complex time-domain NMRPipe file. NMRPipe reading is tested with a synthetic
write/read round trip, known-spectrum recovery, and a small upstream NMRPipe-generated
binary fixture. Experimental Bruker, Varian, and JEOL
imports are **not verified by this suite**. For those formats, first inspect the relevant
nmrglue reader and acquisition metadata. Opening a converted file does not validate the
original acquisition decoding.
Read [references/acquisition-and-validation.md](#resource-27f666bf4c963ecd)
for conversion boundaries, axis calibration, and quantitative limits.

## Workflow

1. Preserve the raw FID. Establish spectral width in Hz, positive observation frequency
   in MHz, carrier in ppm, observed nucleus, and the sign convention from the acquisition
   or a known reference. Determine whether digital-filter/group-delay removal has already
   occurred. Do not infer these from array length or typical instrument defaults.
2. Copy [assets/processing.json](#resource-4131f91dadc0bdc2) and replace its synthetic example
   values with the measured parameters and explicit processing choices. Its sign `-i`
   means a resonance at offset `f = (ppm - carrier_ppm) * observation_mhz` has time
   dependence `exp(-2*pi*i*f*t)`. Select `+i` only for the opposite convention; the helper
   conjugates it before processing. Validate with a known reference peak.
3. Choose nonnegative exponential line broadening (Hz), an even zero-filled size at
   least as large as the acquired FID, first-point scaling, and phase angles.
   Zero filling improves interpolation, not acquired spectral resolution.
   First-point scaling `0.5` is suitable for the supplied causal synthetic example;
   acquisition and prior preprocessing may require another value.
4. Run the helper, inspect the real and imaginary spectra, and revise manual phase if
   needed. `phase0_deg + phase1_deg * index / zero_fill_points` is applied after FT;
   index zero is the high-ppm edge. There is no implicit pivot or automatic phase estimate.
5. Only fit a linear baseline when explicitly supplied ppm regions are signal-free.
   Set `baseline` to `linear` and add `baseline_regions_ppm` containing at least two
   regions. Inspect residuals and broad peaks; fitting through signals biases integrals.
6. Compare peak positions with references, inspect peak candidates for artifacts, and
   integrate specified regions. Report overlapped peaks as overlapped. Preserve negative
   areas as diagnostic evidence of phase/baseline problems instead of taking absolute values.

## Execute

Tested with Python 3.12, nmrglue 0.12, NumPy 2.5.3, and SciPy 1.18.1:

```bash
uv run --no-project --python 3.12 --with nmrglue==0.12 --with numpy==2.5.3 --with scipy==1.18.1 \
  python scripts/process_1d.py fid.npz processing.json nmr-result
```

Paths assume the collection root. Adjust them when installed elsewhere. The output
directory must be new, so repeated processing keeps previous results reviewable.

For an existing 1D NMRPipe FID, add `--input-format nmrpipe` and supply its path in place
of `fid.npz`. The helper requires the canonical FDF2 direct dimension, complex quadrature,
a time-domain flag, and agreement between header and JSON spectral width, observation
frequency, and carrier. JSON settings remain explicit; a mismatch fails instead of silently
recalibrating. `FDF2TDSIZE` must equal the stored complex-point count, and `FDF2CENTER` /
`FDF2ORIG` must describe a canonical centered axis. Previously zero-filled, truncated,
or recentered files need a separate acquisition-aware workflow. The nucleus/complex sign
and previous digital-filter corrections still need acquisition evidence. A time-domain
flag alone does not establish an unprocessed FID.

This executable synthetic example matches the supplied settings, generates resonances
at 3 and 7 ppm in a 1:2 amplitude ratio, and does not represent an experimental sample:

```python
import numpy as np

t = np.arange(8192) / 4000.0
fid = sum(a * np.exp(-np.pi * 2.0 * t)
          * np.exp(-2j * np.pi * (ppm - 5.0) * 400.0 * t)
          for ppm, a in [(3.0, 1.0), (7.0, 2.0)])
np.savez("fid.npz", fid=fid)
```

Run it with `assets/processing.json` as the settings argument. The repository suite
executes this signal and the CLI, checks both peak locations within 0.001 ppm, checks
integral ratio and analytic area, and checks phase and baseline recovery. The NMRPipe
round-trip test writes this FID using `ng.pipe.create_dic`/`ng.pipe.write`, reads it through
the CLI, and verifies the recovered peaks and integral ratio. Processed frequency-domain
files and conflicting calibration metadata are rejected.

The 2,176-byte upstream fixture checks complex sample order and header calibration using
a file generated by NMRPipe's `simTimeND` / `SET` tools. Those native tools were not run
in this review; this is fixture compatibility, not a live NMRPipe processing comparison.

## Deliverables and interpretation

- `spectrum.csv`: descending ppm, real signal after baseline correction, phased imaginary
  signal, and the fitted real baseline. Plot NMR with the high-ppm end on the left.
- `report.json`: input/settings SHA-256, package versions, all settings, acquired duration,
  zero-filled digital spacing, positive peak candidates, and signed region areas.

Integrals use endpoint interpolation and trapezoidal integration along increasing ppm;
area units are arbitrary signal times ppm, independent of display direction. Regions
outside the sampled ppm axis fail rather than being silently clipped. Peak prominence
is a fraction of the largest positive real intensity; it is not a noise-derived detection
limit. Strong solvent signals can obscure weak candidates at the default threshold.

For quantitative NMR, additionally establish relaxation delay, pulse angle, saturation,
receiver behavior, internal/external reference amount, and integration uncertainty.
The helper does not calculate concentrations or correct unequal relaxation. Preserve
these limits with the result rather than converting arbitrary areas to molecule counts.

## Upstream contracts

- [Processing functions](https://nmrglue.readthedocs.io/en/latest/reference/proc_base.html):
  exponential apodization, zero filling, FFT, and phase operations.
- [File and axis utilities](https://nmrglue.readthedocs.io/en/latest/reference/fileiobase.html):
  unit conversion uses spectral width in Hz, observation frequency in MHz, carrier in Hz.
- [NMRPipe reader/writer](https://nmrglue.readthedocs.io/en/latest/reference/pipe.html):
  the validated ingestion path is a synthetic canonical 1D time-domain round trip.
- [nmrglue project](https://github.com/jjhelmus/nmrglue): upstream source and format readers.

The hosted `latest` documentation identified itself as 0.9-dev when checked; the actual
0.12 package APIs and numerical behavior were tested. Its `proc_base.fft` uses the
negative-exponent NumPy FFT followed by `fftshift`; NMRPipe's FT convention corresponds
to `fft_positive`, so do not substitute it without revisiting the FID sign and phase.
See the [v0.12 processing source](https://github.com/jjhelmus/nmrglue/blob/v0.12/nmrglue/process/proc_base.py).
Multidimensional processing, nonuniform sampling, automated assignment, and experimental vendor imports remain outside
this helper's validated scope.

## Runtime notes

### Environment and dependencies

Requires Python 3.12+, nmrglue, NumPy 2+, and SciPy. Installation needs network access; processing is local and needs no credentials.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "tested-package-version": "0.12"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/processing.json`](#resource-4131f91dadc0bdc2)
- [`references/acquisition-and-validation.md`](#resource-27f666bf4c963ecd)
- [`scripts/process_1d.py`](#resource-ae4fd8060a5ea3f0)

<a id="resource-4131f91dadc0bdc2"></a>

### `assets/processing.json`

<!-- embedded-resource: {"path":"assets/processing.json","encoding":"utf-8","bytes":364,"sha256":"127f6796efaf47a8349f1061c01f31202b34fe20fd4baba13d4f4dc8982feb1b"} -->
````json
{
  "spectral_width_hz": 4000.0,
  "observation_mhz": 400.0,
  "carrier_ppm": 5.0,
  "nucleus": "1H",
  "fid_sign": "-i",
  "line_broadening_hz": 1.0,
  "zero_fill_points": 32768,
  "first_point_scale": 0.5,
  "phase0_deg": 0.0,
  "phase1_deg": 0.0,
  "baseline": "none",
  "integration_regions_ppm": [[2.7, 3.3], [6.7, 7.3]],
  "peak_prominence_fraction": 0.05
}

````

<a id="resource-27f666bf4c963ecd"></a>

### `references/acquisition-and-validation.md`

<!-- embedded-resource: {"path":"references/acquisition-and-validation.md","encoding":"utf-8","bytes":6157,"sha256":"0d220724cff854d39aeabdab4fa20ae7b9c73f38fe7a1aa653082985e9fae736"} -->
````markdown
# Acquisition evidence and integration checks

## Before converting a vendor file

A readable array is not proof that it is a correctly decoded FID. Confirm complex
quadrature, direct-dimension length, acquisition order, digital filtering/group delay,
spectral width, observation frequency, transmitter offset, and observed nucleus from
vendor parameters. Keep the vendor files alongside the conversion record. Hash the
source acquisition files and record the reader/version and any corrections; the helper
hashes the supplied NPZ or NMRPipe file and processing JSON, not an earlier vendor acquisition.

A processed frequency-domain file must not be fed through this FID pipeline. Echo,
nonuniform sampling, real-only acquisition, indirect dimensions, and data requiring
receiver-specific phase cycling need a different processing derivation. The bundled
helper rejects real arrays and multidimensional arrays but cannot distinguish an
incorrectly labeled complex spectrum from a complex FID.

For Bruker, digital-filter removal is an acquisition-specific operation, not a universal
first step. Determine whether it has already been applied; applying it twice distorts
phase. Upstream `bruker.read` and `bruker.remove_digital_filter` are possible building
blocks, but no vendor-reader workflow is claimed as tested here. Consult the
[Bruker reference](https://nmrglue.readthedocs.io/en/latest/reference/bruker.html) before
adapting it and verify against a trusted processed reference.
`remove_digital_filter(dic, data, truncate=True, post_proc=False)` returns data, not a
`(dictionary, data)` pair. `post_proc=True` returns a frequency-domain correction and
must not be passed into this FID helper. Its default truncation may discard useful data;
record the resulting point count and correction settings.

## Verify frequency sign before fitting phase

The helper pairs `proc_base.fft` with the descending `unit_conversion.ppm_scale()` axis.
The canonical FID therefore uses the negative complex exponential for positive ppm
offsets. If a known reference appears mirrored about the carrier, revisit quadrature
and sign convention. Reversing a plotted axis does not correct the data-to-ppm mapping.
A reference offset correction should update the carrier and be recorded, rather than
moving a plotted label without moving integration limits.

For the even zero-filled size `N`, the first sample is
`carrier_ppm + spectral_width_hz / (2 * observation_mhz)` and each step is
`-spectral_width_hz / (N * observation_mhz)` ppm. The final sample is one digital
step above the lower bandwidth edge; the two Nyquist edges are not both sampled.
`unit_conversion` receives carrier in Hz, whereas the NMRPipe `FDF2CAR` header is ppm.
`proc_base.em` receives `line_broadening_hz / spectral_width_hz`, not Hz directly.
`proc_base.ps` multiplies the complex spectrum by the positive phase exponential in
degrees; first-order phase is measured across indices, with no implicit pivot.

## Processing comparisons that change conclusions

- Reprocess with less line broadening to see whether nearby peaks remain separable.
- Compare no-baseline and justified signal-free baseline regions; broad resonances can
  be mistaken for a baseline. First-order polynomial correction is intentionally narrow.
- Inspect the imaginary channel during manual phase adjustment. A visually positive
  spectrum alone does not establish absorption-mode phase across the full bandwidth.
- Vary integration bounds and baseline anchors to assess area stability. Overlap,
  truncation ringing, solvent suppression, and acquisition dead time may dominate error.
- Treat automatic local maxima as candidate peaks. Negative peaks, multiplet grouping,
  line-shape fitting, isotope patterns, and assignments are not performed.

The synthetic regression signal has two exponentially decaying components with identical
linewidth and known amplitude ratio. Its exact area benchmark is a mathematical processing
check, not external validation of a spectrometer, sample preparation, or quantitative assay.

## Supported NMRPipe boundary

The NMRPipe reader requires one direct FDF2 dimension, complex samples, an untransformed
FTFLAG, and a header size matching the decoded complex array. Spectral width (Hz),
observation frequency (MHz), and carrier (ppm) must match the explicit processing JSON
within float32 header rounding tolerance. Selected header fields are preserved in the
report. The sign convention is still explicit: the file format alone does not establish
the acquisition's physical frequency sign or whether vendor conversion conjugated it.

`FDF2TDSIZE` must also match the stored point count. This prevents known prior zero
filling or truncation from being reported as acquired time. The centered axis checks
use `CENTER = floor(N / 2) + 1` and
`ORIG = CAR * OBS - SW * (N - CENTER) / N`, following
[nmrglue 0.12's NMRPipe source](https://github.com/jjhelmus/nmrglue/blob/v0.12/nmrglue/fileio/pipe.py).
The ORIG tolerance allows float32 header rounding, including cancellation near zero.
An inconsistent ORIG cannot be ignored: `pipe.make_uc` uses it to derive the carrier.
Headers can still be wrong or incomplete; these checks do not authenticate acquisition
history. For NPZ input, acquired duration assumes every supplied point was acquired.

Synthetic canonical files generated with nmrglue were round-trip validated. An upstream
2,176-byte fixture generated with `simTimeND` / `nmrPipe -fn SET` separately verifies
stored real/imaginary order and calibration. Its source and checksum are recorded in
the repository test fixtures. This exercises the actual binary reader and recovered
spectral coordinates, but does not establish that every experimental converter writes
equivalent headers or samples.
Digital-filter removal and earlier apodization are not inferred or undone. Check the
upstream acquisition and conversion record before applying the processing settings.
Neither `nmrPipe` nor `nmrDraw` was available for an independent live comparison.
Linear baseline least squares is tested; resonance line-shape fitting and automatic
phase fitting are outside this helper's scope.

````

<a id="resource-ae4fd8060a5ea3f0"></a>

### `scripts/process_1d.py`

<!-- embedded-resource: {"path":"scripts/process_1d.py","encoding":"utf-8","bytes":10787,"sha256":"8268bd1b0b445c373e4d105faae6485dee1b41506d09cec9cd7ba8c307e6c81d"} -->
````python
#!/usr/bin/env python3
"""Process a calibrated complex 1D FID; no acquisition settings are inferred."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import nmrglue as ng
import numpy as np
import scipy
from scipy.signal import find_peaks


def finite_number(value, name, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    number = float(value)
    if not np.isfinite(number) or (positive and number <= 0):
        raise ValueError(f"{name} must be finite" + (" and positive" if positive else ""))
    return number


def regions_in_axis(regions, ppm):
    result = []
    for region in regions:
        if len(region) != 2:
            raise ValueError("Each region needs two ppm bounds")
        low, high = sorted(finite_number(v, "region bound") for v in region)
        if low == high or low < ppm.min() or high > ppm.max():
            raise ValueError("Region must have width and lie wholly inside the ppm axis")
        result.append((low, high))
    return result


def process(fid, settings):
    fid = np.asarray(fid)
    if fid.ndim != 1 or len(fid) < 16 or not np.iscomplexobj(fid):
        raise ValueError("fid must be a one-dimensional complex array with at least 16 points")
    if not np.isfinite(fid).all():
        raise ValueError("fid contains nonfinite values")
    allowed = {"spectral_width_hz", "observation_mhz", "carrier_ppm", "nucleus", "fid_sign",
               "line_broadening_hz", "zero_fill_points", "first_point_scale", "phase0_deg",
               "phase1_deg", "baseline", "baseline_regions_ppm", "integration_regions_ppm",
               "peak_prominence_fraction"}
    if set(settings) - allowed:
        raise ValueError(f"Unknown settings: {sorted(set(settings) - allowed)}")
    required = allowed - {"baseline_regions_ppm"}
    if required - set(settings):
        raise ValueError(f"Missing explicit settings: {sorted(required - set(settings))}")
    sw = finite_number(settings["spectral_width_hz"], "spectral_width_hz", True)
    obs = finite_number(settings["observation_mhz"], "observation_mhz", True)
    car = finite_number(settings["carrier_ppm"], "carrier_ppm")
    if not isinstance(settings["nucleus"], str) or not settings["nucleus"].strip():
        raise ValueError("nucleus must identify the observed nucleus")
    if settings["fid_sign"] not in ("-i", "+i"):
        raise ValueError("fid_sign must be '-i' or '+i'")
    lb = finite_number(settings["line_broadening_hz"], "line_broadening_hz")
    if lb < 0:
        raise ValueError("Negative line broadening is unsupported")
    size = settings["zero_fill_points"]
    if isinstance(size, bool) or not isinstance(size, int) or size < len(fid) or size % 2:
        raise ValueError("zero_fill_points must be an even integer at least the FID length")
    first = finite_number(settings["first_point_scale"], "first_point_scale")
    if not 0 <= first <= 1:
        raise ValueError("first_point_scale must be between zero and one")
    p0 = finite_number(settings["phase0_deg"], "phase0_deg")
    p1 = finite_number(settings["phase1_deg"], "phase1_deg")
    fraction = finite_number(settings["peak_prominence_fraction"], "peak_prominence_fraction", True)
    if fraction > 1:
        raise ValueError("peak_prominence_fraction must be at most one")
    data = fid.astype(np.complex128, copy=True)
    if settings["fid_sign"] == "+i":
        data = data.conj()
    data[0] *= first
    data = ng.proc_base.em(data, lb=lb / sw)
    spectrum = ng.proc_base.ps(ng.proc_base.fft(ng.proc_base.zf_size(data, size)), p0=p0, p1=p1)
    ppm = ng.fileiobase.unit_conversion(size, False, sw, obs, car * obs).ppm_scale()
    raw_real = spectrum.real.copy()
    baseline = np.zeros(size)
    regions = regions_in_axis(settings.get("baseline_regions_ppm", []), ppm)
    if settings["baseline"] == "linear":
        mask = np.zeros(size, dtype=bool)
        for low, high in regions:
            mask |= (ppm >= low) & (ppm <= high)
        if mask.sum() < 4 or len(regions) < 2:
            raise ValueError("Linear baseline needs at least two signal-free regions and four points")
        baseline = np.polyval(np.polyfit(ppm[mask], raw_real[mask], 1), ppm)
    elif settings["baseline"] != "none":
        raise ValueError("baseline must be 'none' or 'linear'")
    elif regions:
        raise ValueError("baseline_regions_ppm requires baseline='linear'")
    real = raw_real - baseline
    prominence = fraction * max(float(real.max()), 0)
    indices, properties = find_peaks(real, height=0, prominence=max(prominence, np.finfo(float).tiny))
    peaks = [{"ppm": float(ppm[i]), "height": float(real[i]), "prominence": float(p)}
             for i, p in zip(indices, properties["prominences"])]
    integrals = []
    for low, high in regions_in_axis(settings["integration_regions_ppm"], ppm):
        axis, values = ppm[::-1], real[::-1]
        inside = (axis > low) & (axis < high)
        x = np.concatenate(([low], axis[inside], [high]))
        y = np.concatenate(([np.interp(low, axis, values)], values[inside], [np.interp(high, axis, values)]))
        integrals.append({"low_ppm": low, "high_ppm": high, "area_signal_ppm": float(np.trapezoid(y, x))})
    return {"ppm": ppm, "real": real, "imaginary": spectrum.imag, "baseline": baseline,
            "peaks": peaks, "integrals": integrals, "acquired_points": len(fid),
            "acquisition_time_s": len(fid) / sw, "digital_spacing_hz": sw / size}


def load_fid(input_path, settings, input_format):
    if input_format == "npz":
        with np.load(input_path, allow_pickle=False) as archive:
            if set(archive.files) != {"fid"}:
                raise ValueError("NPZ archive must contain exactly the complex array 'fid'")
            return archive["fid"], {"format": "npz"}
    if input_format != "nmrpipe":
        raise ValueError("input_format must be npz or nmrpipe")
    header, fid = ng.pipe.read(str(input_path))
    if header["FDDIMCOUNT"] != 1 or header["FDDIMORDER"][0] != 2 or fid.ndim != 1:
        raise ValueError("Only canonical 1D NMRPipe direct-dimension FDF2 files are supported")
    if header["FDF2FTFLAG"] != 0 or header["FDF2QUADFLAG"] != 0 or not np.iscomplexobj(fid):
        raise ValueError("NMRPipe input must be complex and time-domain (FTFLAG=0, QUADFLAG=0)")
    if len(fid) < 16:
        raise ValueError("NMRPipe FID must contain at least 16 complex points")
    if header["FDSIZE"] != len(fid):
        raise ValueError("NMRPipe header size disagrees with the decoded FID")
    if header["FDF2TDSIZE"] != len(fid):
        raise ValueError("NMRPipe FDF2TDSIZE must equal the stored FID length; prior zero filling or truncation is unsupported")
    for field, key in (("FDF2SW", "spectral_width_hz"), ("FDF2OBS", "observation_mhz"), ("FDF2CAR", "carrier_ppm")):
        value = finite_number(settings[key], key)
        if not np.isclose(header[field], value, rtol=1e-6, atol=1e-6):
            raise ValueError(f"NMRPipe {field} disagrees with explicit {key}")
    # Match the centered, unextracted axis constructed by pipe.create_dic.
    # CAR alone is insufficient: make_uc derives its carrier from ORIG instead.
    center = len(fid) // 2 + 1
    origin = header["FDF2CAR"] * header["FDF2OBS"] - header["FDF2SW"] * (len(fid) - center) / len(fid)
    origin_atol = 1e-6 * max(abs(header["FDF2CAR"] * header["FDF2OBS"]), abs(header["FDF2SW"]), 1.0)
    if header["FDF2CENTER"] != center or not np.isclose(header["FDF2ORIG"], origin, rtol=1e-6, atol=origin_atol):
        raise ValueError("NMRPipe FDF2CENTER/FDF2ORIG must describe a canonical centered axis")
    recorded = {key: header[key] for key in ("FDDIMCOUNT", "FDSIZE", "FDF2SW", "FDF2OBS", "FDF2CAR",
                                            "FDF2LABEL", "FDF2FTFLAG", "FDF2QUADFLAG", "FDF2P0", "FDF2P1",
                                            "FDF2TDSIZE", "FDF2CENTER", "FDF2ORIG")}
    return fid, {"format": "nmrpipe", "header": recorded,
                 "reader_validation": "synthetic 1D round trip and upstream NMRPipe-generated fixture; no experimental vendor validation"}


def run(input_path, settings_path, output_dir, input_format="npz"):
    input_path, settings_path, output_dir = map(Path, (input_path, settings_path, output_dir))
    if output_dir.exists():
        raise ValueError("Output directory already exists; choose a new output directory")
    settings = json.loads(settings_path.read_text())
    fid, input_metadata = load_fid(input_path, settings, input_format)
    result = process(fid, settings)
    report = {"schema_version": 1, "input": input_metadata, "input_sha256": hashlib.sha256(input_path.read_bytes()).hexdigest(),
              "settings_sha256": hashlib.sha256(settings_path.read_bytes()).hexdigest(),
              "versions": {"nmrglue": ng.__version__, "numpy": np.__version__, "scipy": scipy.__version__},
              "settings": settings, "acquired_points": result["acquired_points"],
              "acquisition_time_s": result["acquisition_time_s"],
              "digital_spacing_hz": result["digital_spacing_hz"],
              "ppm_order": "descending", "fft_normalization": "unnormalized",
              "phase_law_deg": "phase0_deg + phase1_deg * index / zero_fill_points",
              "peaks": result["peaks"], "integrals": result["integrals"],
              "limits": ["Peak candidates are not assignments", "Integrals are signed arbitrary signal times ppm; no concentration calibration"]}
    output_dir.mkdir(parents=True)
    with (output_dir / "spectrum.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["ppm", "real", "imaginary", "baseline"])
        writer.writerows(zip(result["ppm"], result["real"], result["imaginary"], result["baseline"]))
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Complex FID: NPZ or canonical 1D NMRPipe")
    parser.add_argument("--input-format", choices=("npz", "nmrpipe"), default="npz")
    parser.add_argument("settings", type=Path, help="Explicit acquisition and processing JSON")
    parser.add_argument("output", type=Path, help="New output directory")
    args = parser.parse_args()
    try:
        report = run(args.input, args.settings, args.output, args.input_format)
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps({"output": str(args.output), "peak_candidates": len(report["peaks"])}))


if __name__ == "__main__":
    main()

````
