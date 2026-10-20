---
name: protein-design-relion
description: "Validates and executes RELION single-particle cryo-EM refinement and half-map postprocessing. Supports STAR optics/acquisition checks, particle-stack consistency, gold-standard half sets, soft-mask validation, diagnostic Fourier shell correlation, and restart guidance."
relations: "materials-chemistry-molecular-dynamics, protein-design-tamarind"
metadata:
  category: "protein-design"
  display-name: "RELION single-particle refinement"
  source-file: "protein-design/protein-design-relion.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Validates and executes RELION single-particle cryo-EM refinement and half-map postprocessing."
---

# RELION single-particle refinement

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize protein-design-relion --output /tmp/protein-design-relion-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Use for a RELION single-particle project, especially extracted particles → homogeneous selected
particle subset → gold-standard refinement → half-map validation and postprocessing. The bundled
runner starts from **CTF-annotated extracted particles and an initial 3D reference**. It does not
replace motion correction, picking, 2D/3D selection, or a biological interpretation of map quality.
For tomography, helical reconstruction, Blush, or heterogeneous-state modeling, use the appropriate
upstream workflow rather than forcing those data into this bounded SPA runner.

## Preserve acquisition and coordinate conventions

Read [references/acquisition-and-restarts.md](#resource-de1826e4c83ea357) when starting
from movies or resuming jobs. Confirm pixel size in **Å/pixel**, voltage in **kV**, spherical
aberration in **mm**, defocus in **Å**, amplitude contrast as a fraction, and the symmetry justified
by the specimen. Do not “correct” a suspicious value by guessing its units.

`data_optics` describes acquisition/image groups; `data_particles` references them through
`_rlnOpticsGroup`. Particle filenames use **one-based** `index@stack.mrcs`; leading zeros such as
`00000001@stack.mrcs` are valid. Relative paths resolve
from the RELION project directory, not the STAR file's directory. Keep optics groups when merging
or subsetting STAR files. `_rlnOriginXAngst`/`_rlnOriginYAngst` are Å translations, not pixels.

Run from this skill directory with paths to the real project:

```bash
python scripts/spa_workflow.py validate-star project/particles.star --project project
```

This opens referenced stacks and checks optics membership, finite acquisition/CTF values, indices,
box sizes, duplicate particle references and existing half-set assignments. Use `--metadata-only`
only when stacks are genuinely unavailable; the JSON records `stack_checks_performed: false`.
It does not scan every particle pixel for corruption or establish correct image normalization.
Physical-range warnings are review prompts, not proof that unusual microscope settings are wrong.

## Refine a selected particle population

Before running, inspect representative particles and class averages, defocus distributions, CTF
fits, particle orientation distribution, and the initial reference. Ensure the map and particle
boxes/pixel sizes agree after any downsampling. The runner deliberately supports one effective
box/pixel size across optics groups; handle heterogeneous sampling with an explicit upstream
resampling workflow. Use conventionally extracted, normalized particles that have not already
been phase-flipped or Wiener-filtered; this runner does not configure those special input cases.

```bash
python scripts/spa_workflow.py refine \
  --star project/particles.star --reference project/initial.mrc \
  --project project --diameter 180 --symmetry C1 \
  --initial-lowpass 40 --mpi-ranks 3 --threads 2 --output project/RefinePilot
```

The diameter and low-pass filter above are illustrative **Å** values. Use specimen-appropriate
values. Refinement executes `mpirun -np 3 relion_refine_mpi` with `--auto_refine`,
`--split_random_halves`, `--ctf`, and a low-pass starting reference. Gold-standard splitting
requires MPI; the plain sequential `relion_refine` executable cannot perform this split.
Use odd ranks ≥3 (master plus balanced half-set workers), with a matching MPI installation.
The CPU command is useful for a bounded pilot; choose a documented GPU/MPI launch for full data.

The runner keeps the command, native version and log in a new output directory, records an
explicit random seed (default 1), surfaces runtime warnings, stops on process failure, and
requires converged unfiltered half maps before reporting success. It does not automatically retry
expensive jobs or silently discard failed-job artifacts. Keep `_optimiser.star`, model/sampling
STAR files, and referenced particle paths for restart. Use the original job's optimiser rather
than starting a new random split from a partially processed table.

## Inspect independent half maps

Use the two independently refined **unfiltered** half maps, never two copies of the combined,
sharpened map. Matching headers cannot establish statistical independence; the independent
particle assignments and refinement history provide that evidence. Inspect directional
anisotropy, preferred orientation and local resolution as well as a global FSC curve.

```bash
python scripts/spa_workflow.py fsc \
  project/RefinePilot/run_half1_class001_unfil.mrc \
  project/RefinePilot/run_half2_class001_unfil.mrc --output diagnostic-fsc.tsv
```

This checks map dimensions, finite values, pixel size, origin, axis order and duplicate maps, then
writes an **unmasked diagnostic FSC**. The reported 0.143 crossing uses linear interpolation;
`null` means no downward crossing was detected, not infinite resolution. Nyquist resolution is
2 × pixel size. This diagnostic is limited to even cubic maps ≤256³; use RELION's native
`relion_image_handler --fsc` for larger maps. It does not substitute for mask-corrected FSC.
The helper requires real-space maps with canonical axes, zero MRC start indices and orthogonal
cell angles. Convert other grids explicitly with provenance; merely editing headers can misalign
density. Matching headers and FSC cannot determine absolute handedness.

## Postprocess with a soft mask

Construct the solvent mask from an appropriately low-pass-filtered density, with an expanded
boundary and a smooth edge. Inspect all slices; a tight mask can inflate correlation. Avoid a
mask derived from high-frequency noise shared between half maps.

```bash
python scripts/spa_workflow.py postprocess \
  --half1 project/RefinePilot/run_half1_class001_unfil.mrc \
  --half2 project/RefinePilot/run_half2_class001_unfil.mrc \
  --mask project/soft_mask.mrc --output project/PostProcessPilot
```

The helper checks a nonconstant mask in [0,1], soft-edge voxels and matching map grids, then runs
`relion_postprocess` with explicit half maps, mask and pixel size. RELION performs its own
mask/randomization correction and writes `postprocess.star`. The bounded command leaves the
B-factor at zero (no automatic B-factor estimation); add automatic/manual sharpening only after choosing a defensible fit
range and inspecting map quality. A valid range and some fractional mask voxels do not prove the
mask is scientifically appropriate. Inspect the phase-randomized masked FSC near the reported
resolution: residual correlation calls for a smoother/wider mask and another postprocessing run.

See [references/runtime-and-validation.md](#resource-8a9700bd0fc1eb41) for the tested
native utilities and the distinction between pipeline execution and reconstruction validation.

## Primary references

- [RELION 5.0 installation](https://relion.readthedocs.io/en/release-5.0/Installation.html).
- [STAR and map conventions](https://relion.readthedocs.io/en/release-5.0/Reference/Conventions.html).
- [Single-particle tutorial](https://relion.readthedocs.io/en/release-5.0/SPA_tutorial/index.html).
- [Gold-standard refinement](https://relion.readthedocs.io/en/release-5.0/SPA_tutorial/Refine3D.html).
- [Mask creation and postprocessing](https://relion.readthedocs.io/en/release-5.0/SPA_tutorial/Mask.html).

## Runtime notes

### Environment and dependencies

Python 3.12+ with numpy, mrcfile and starfile for bundled validation; RELION 5.0.1 CPU/MPI executables for refinement and postprocessing. Native workflows require MPI, OpenMP and an FFT library (FFTW or MKL). GPU builds require their supported accelerator stack. Network is needed for installation only.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "5.0.1"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/acquisition-and-restarts.md`](#resource-de1826e4c83ea357)
- [`references/runtime-and-validation.md`](#resource-8a9700bd0fc1eb41)
- [`scripts/spa_workflow.py`](#resource-9d8007337de40134)

<a id="resource-de1826e4c83ea357"></a>

### `references/acquisition-and-restarts.md`

<!-- embedded-resource: {"path":"references/acquisition-and-restarts.md","encoding":"utf-8","bytes":6113,"sha256":"0d69ce1609182c9a5ca2758294db26de3a93022a62a63b7b973c9e2afa958b77"} -->
````markdown
# Acquisition, job selection, and restart decisions

## Before extracted particles

Keep the project's movie/micrograph paths, optics groups, dose information, and gain/detector
metadata. For movies, confirm physical and super-resolution pixel sizes separately; a factor-of-two
pixel-size error propagates into defocus, extraction diameter, map scale and reported resolution.
For dose weighting, confirm dose per frame and pre-exposure rather than copying another dataset's
settings. Inspect drift trajectories, damaged frames and residual motion after correction.

RELION has an internal CPU motion-correction implementation and wrappers for external tools.
For CTF estimation, RELION 5.0 documentation specifies CTFFIND 4.1.x, not CTFFIND 5.x. A successful
wrapper launch does not validate a CTF fit: inspect Thon rings, astigmatism, fit resolution, and
defocus against acquisition expectations. Rejecting all high-defocus particles can introduce a
selection bias; use documented criteria appropriate to the specimen and target resolution.

Before 3D auto-refine, select a reasonably homogeneous particle population using actual 2D/3D
classification results. Do not interpret class occupancy as quantitative state populations without
considering selection and alignment bias. Avoid imposing high symmetry solely because it improves
nominal resolution. Use C1 when symmetry is unknown and test a justified alternative separately.

## Path and sampling invariants

A STAR file in `Extract/job010/` often points to paths relative to the project root. Moving only the
STAR file does not move its dependencies. The bundled validator takes `--project` to make this
explicit. It checks stack indices/box dimensions; optics pixel size is the sampling authority for
particle processing and still needs acquisition/re-extraction verification.

After resizing a particle box, adjust image pixel size to preserve physical field of view and
resample the initial reference consistently. Do not merely edit an MRC header to make a mismatch
disappear. Keep translations in their declared units (`Origin*Angst` versus legacy pixel fields).
For RELION's centered coordinate conventions, follow the official conventions page rather than
interpreting map array indices as laboratory coordinates.

`_rlnCoordinateX`/`_rlnCoordinateY` are pixels in the aligned, summed micrograph, not the movie's
super-resolution grid. RELION's Euler angles rotate the reference into the observed particle;
origin offsets shift the observation into the reference projection, before rotation. The actual
5.0.1 labels are `_rlnOriginXAngst`/`_rlnOriginYAngst` (the conventions page spells the suffix out
as `Angstrom`; the [label definitions](https://github.com/3dem/relion/blob/5.0.1/src/metadata_label.h)
are authoritative). Avoid sign changes or Å-to-pixel conversion by intuition.

When merging optics tables, reconcile group **names** and acquisition settings, then remap IDs;
the same numeric ID in two projects need not denote the same group. The validator is read-only
and does not merge tables. RELION distinguishes maps (`.mrc`) from particle stacks (`.mrcs`),
and the helper supports real-valued MRC modes including float16 mode 12. Native RELION can read
packed mode 101, but `mrcfile` cannot; convert that input with a suitable native utility first.

RELION uses right-handed coordinates, but reconstruction handedness still requires independent
assessment (for example, recognizable helix chirality at sufficient resolution or tilt data).
FSC alone cannot choose the hand. If a justified hand inversion is needed, transform both half
maps, mask and downstream coordinates consistently, and preserve the original maps.

## Restart a stopped refinement

A completed iteration's `_optimiser.star` points to the sampling/model/data state required for
continuation. Keep those referenced files and their relative paths together. Preserve the original
half-set split. An example continuation, from the same project root with the original MPI runtime:

```bash
mpirun -np 3 relion_refine_mpi \
  --continue RefinePilot/run_it005_optimiser.star \
  --o RefineContinue/run --j 2
```

The iteration filename is illustrative: use the last intact checkpoint actually present and a new
output prefix. Inspect the failing job log before deciding whether the cause was transient I/O,
insufficient memory, invalid CTF metadata, an absent external tool, or scientific nonconvergence.
Change one relevant condition, preserve the old job, and resume that checkpoint. Do not repeatedly
restart a deterministic invalid-input failure.

The [GUI's Continue operation](https://relion.readthedocs.io/en/release-5.0/Reference/Using-RELION.html)
uses the existing job directory; refinement continuations get prefixes such as `run_ct23`.
The illustrative direct command above instead requests a separate output prefix. It does not
register a job in `default_pipeline.star`, so retain the command, version/build, output prefix
and source checkpoint alongside the results. This helper neither submits scheduler jobs nor
implements RELION's External-job marker/output-node contract. Use the native GUI or
[Schemes](https://relion.readthedocs.io/en/release-5.0/Reference/Schemes.html) when pipeline tracking
is required; no remote service, HTTP API, authentication or pagination is involved here.

## Reporting resolution

Report the FSC threshold and mask correction, pixel size, particle count, imposed symmetry and
processing version. Keep both original half maps, the postprocessing STAR/PDF and mask. A scalar
FSC estimate can hide preferred orientation and regional flexibility; inspect local and directional
resolution and map-model validation before making structural claims. A high unmasked correlation
from duplicated or coupled half maps is a failure of independence, not a high-resolution result.
Independent half-set histories must also survive re-extraction and restart: renumbering particles
or copying stacks does not create independent observations. The helper detects repeated references,
not duplicate image content stored under distinct filenames.

````

<a id="resource-8a9700bd0fc1eb41"></a>

### `references/runtime-and-validation.md`

<!-- embedded-resource: {"path":"references/runtime-and-validation.md","encoding":"utf-8","bytes":7103,"sha256":"777970158870b98a757a9e1896357d1e5d019a0b18f9939c08760f6fd85eb2be"} -->
````markdown
# Runtime and verification scope

## Targeted build

The workflow targets **RELION 5.0.1**, source tag `5.0.1`, commit
`d476e6f6a4f1f37627c06ace5227fc374c0c2b05` from the
[official repository](https://github.com/3dem/relion/tree/5.0.1).
The latest official stable release was still 5.0.1 at the 2026-10-01 review. The Python helper was
retested with Python 3.12, numpy 2.5.3, mrcfile 1.5.4 and starfile 0.5.13. NumPy 2.5.3 requires
Python 3.12 or newer. These packages validate local formats; they do not install the C++ programs.

The previous native integration record used a CPU-only, GUI-disabled build on Apple Silicon: AppleClang, OpenMPI
5.0.11, FFTW, OpenMP, and CMake 3.26. The build disabled optional model-weight downloads;
Blush, DynaMight, ModelAngelo and GPU paths were not installed or exercised. AppleClang required
explicit OpenMP include/library flags for the installed libomp. Use the official installation
instructions for the platform, and ensure the MPI runtime matches the binary's build.
Those native integrations were not rerun during this review because the executables were absent
from PATH. The current isolated suite runs the portable tests and skips three opt-in native cases.

The build targets are `image_handler`, `postprocess`, and `refine_mpi`; resulting executable names
are `relion_image_handler`, `relion_postprocess`, and `relion_refine_mpi`. MPI remains a dependency
of the RELION 5.0.1 source configuration even when acceleration and GUI support are disabled.
Keep native build artifacts outside the skill directory.
The current installation guide still requires CMake earlier than 3.27 for this tag; check this
before building with a modern system CMake. FFTW is the default FFT library, with MKL as an
alternative. CUDA, HIP/ROCm and SYCL builds require their corresponding supported toolchains;
the native source build should not be confused with installing the Python validation dependencies.

## Portable regression checks rerun in this review

- Real STAR parsing, optics-group/CTF checks and opening tiny particle stacks.
- Failure cases for undefined optics, invalid particle indices, duplicate references after path
  normalization, nonfinite metadata, reversed defocus signs, and invalid half-set assignments.
- Zero-padded native image indices, project-relative stack lookup from a nested STAR location,
  read-only STAR handling, explicit metadata-only reporting, and float16 particle stacks.
- Rejection of scalar STAR blocks, complex data, noncanonical stack/map axes, nonzero map starts,
  nonorthogonal map cells and mismatched origins; invalid low-pass/seed values fail before launch.
- Diagnostic FSC on two independently generated noisy 32³ maps sharing a smooth signal: high
  low-frequency correlation and a noise floor at high frequencies.
- Rejection of duplicated half maps, inconsistent sampling, and hard-edged masks.
- Exact version-token gating and retention of previous output directories (mocked process checks).

## Earlier native integration record (not rerun in this review)

- The native `relion_image_handler --i half1.mrc --fsc half2.mrc --angpix 1.5` utility on those maps,
  with its shell curve compared to the Python diagnostic.
- Real `relion_postprocess` execution through the helper, using a smooth solvent mask, and a
  finite reported resolution in `postprocess.star`.
- A tiny native MPI auto-refine run with 32 noisy 16×16 synthetic projections, verifying the
  executable launch, final half maps and preservation of both particle half sets. The rotationally
  symmetric toy signal is not a physical CTF simulation; native alignment warnings are expected
  and its nominal resolution is not meaningful.

These small synthetic maps establish executable/format/FSC behavior, not a validated biological
reconstruction or mask-selection strategy. Full production-data refinement, external motion
correction/CTF programs and GPU acceleration require verification on the actual installation and
representative experimental data. Example particle diameters, resolutions and checkpoint names
in the entry point are illustrative.

## Reproduce native utility regression tests

In a repository checkout, use an isolated Python environment containing the three Python packages
above and pytest. Set `RELION_IMAGE_HANDLER_TEST_EXECUTABLE` and
`RELION_POSTPROCESS_TEST_EXECUTABLE` to the corresponding native binaries. Set
`RELION_REFINE_TEST_EXECUTABLE` to `relion_refine_mpi` for the additional MPI smoke test with
`mpirun` on PATH, then run
`python -m pytest tests/relion -q`. The suite constructs the synthetic STAR/MRC data in a temporary
folder. Without those variables, only the explicit native integration cases are skipped; local
scientific validation and CLI tests run normally.

A native diagnostic command writes its FSC STAR table to standard output:

```bash
relion_image_handler --i half1.mrc --fsc half2.mrc --angpix 1.5 > unmasked-fsc.star
```

Use the actual image sampling. Compare the resulting curve with corrected FSC from postprocessing;
they answer different questions. The Python diagnostic uses shell-rounded radii and conjugate
weights for an rFFT. The native utility's Fourier-grid conventions can produce small shell-wise
differences on tiny maps; the regression checks agreement within 0.06 rather than bitwise identity.

## Source and interface audit, 2026-10-01

All native arguments emitted by the helper and the restart example were checked in tagged
[ml_optimiser.cpp](https://github.com/3dem/relion/blob/5.0.1/src/ml_optimiser.cpp),
[ml_optimiser_mpi.cpp](https://github.com/3dem/relion/blob/5.0.1/src/ml_optimiser_mpi.cpp),
[postprocessing.cpp](https://github.com/3dem/relion/blob/5.0.1/src/postprocessing.cpp) and
[image_handler.cpp](https://github.com/3dem/relion/blob/5.0.1/src/apps/image_handler.cpp).
`--offset_range`/`--offset_step` are pixels, while `--particle_diameter` and `--ini_high` are Å.
`--i2` explicitly selects the second postprocessing half map. `--auto_bfac` is opt-in;
`--adhoc_bfac` defaults to zero and FSC weighting remains enabled. The native FSC output is a
STAR table, while the helper's diagnostic is TSV. No HTTP endpoints are used by this workflow.

[FileName::compose/decompose](https://github.com/3dem/relion/blob/5.0.1/src/filename.cpp) confirms
zero-padded stack indices, and [rwMRC.h](https://github.com/3dem/relion/blob/5.0.1/src/rwMRC.h)
writes canonical axes, zero start indices and 90-degree cells. The helper intentionally rejects
other map grids rather than guessing how to reinterpret them. Reading loops with
`starfile.read(..., always_dict=True)` and reading MRC data/headers with `mrcfile.mmap` were
cross-checked against the [starfile API](https://teamtomo.org/starfile/) and
[mrcfile guide](https://mrcfile.readthedocs.io/en/stable/usage_guide.html), then exercised on local
synthetic files. Native source review validates option names and defaults, not the result of a
new reconstruction. Scheduler, GUI, Schemes, GPU/model workflows, CTFFIND integration and
biological map/model validation remain outside the executed portable test scope.

````

<a id="resource-9d8007337de40134"></a>

### `scripts/spa_workflow.py`

<!-- embedded-resource: {"path":"scripts/spa_workflow.py","encoding":"utf-8","bytes":17110,"sha256":"119270dd08e0afac7916657a9fd0532db4c0ae787819c14210f981afb9c85547"} -->
````python
#!/usr/bin/env python3
"""Validate RELION SPA inputs, run refinement/postprocessing, and inspect half-map FSC."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import re
import subprocess


def read_map(path: Path, max_voxels: int | None = None):
    import mrcfile
    import numpy as np
    with mrcfile.mmap(path, permissive=False) as handle:
        if np.iscomplexobj(handle.data):
            raise ValueError(f'{path}: expected a real-space density map, not complex MRC data')
        if max_voxels is not None and handle.data.size > max_voxels:
            raise ValueError("Python diagnostic limited to 256-cubed maps; use relion_image_handler --fsc for larger maps")
        data = handle.data.copy()
        voxel = tuple(float(handle.voxel_size[axis]) for axis in ('x', 'y', 'z'))
        origin = tuple(float(handle.header.origin[axis]) for axis in ('x', 'y', 'z'))
        axes = tuple(int(handle.header[axis]) for axis in ('mapc', 'mapr', 'maps'))
        starts = tuple(int(handle.header[axis]) for axis in ('nxstart', 'nystart', 'nzstart'))
        angles = tuple(float(handle.header.cellb[axis]) for axis in ('alpha', 'beta', 'gamma'))
    if data.ndim != 3 or len(set(data.shape)) != 1 or min(data.shape) < 4 or data.shape[0] % 2:
        raise ValueError(f'{path}: expected an even-sized cubic 3D map')
    if not np.isfinite(data).all() or not all(math.isfinite(x) for x in voxel + origin):
        raise ValueError(f'{path}: nonfinite map or header')
    if min(voxel) <= 0 or not np.allclose(voxel, voxel[0], rtol=1e-5):
        raise ValueError(f'{path}: positive isotropic voxel size required')
    if axes != (1, 2, 3):
        raise ValueError(f'{path}: noncanonical map axes; explicitly reorder before analysis')
    if starts != (0, 0, 0) or not np.allclose(angles, 90, rtol=0, atol=1e-4):
        raise ValueError(f'{path}: this runner requires zero MRC start indices and orthogonal cell angles; verify the grid before conversion')
    return data, voxel[0], origin


def validate_star(path: Path, project: Path, check_stacks: bool = True) -> dict:
    import mrcfile
    import numpy as np
    import starfile
    blocks = starfile.read(path, always_dict=True)
    if not {'optics', 'particles'}.issubset(blocks):
        raise ValueError('Requires RELION 3.1+ data_optics and data_particles blocks')
    optics, particles = blocks['optics'], blocks['particles']
    if not hasattr(optics, 'columns') or not hasattr(particles, 'columns'):
        raise ValueError('Optics and particles must be STAR loop tables')
    needed_optics = {'rlnOpticsGroup', 'rlnVoltage', 'rlnSphericalAberration', 'rlnAmplitudeContrast',
                     'rlnImagePixelSize', 'rlnImageSize', 'rlnImageDimensionality'}
    needed_particles = {'rlnOpticsGroup', 'rlnImageName', 'rlnDefocusU', 'rlnDefocusV', 'rlnDefocusAngle'}
    if not needed_optics.issubset(optics.columns) or not needed_particles.issubset(particles.columns):
        raise ValueError('Missing optics/acquisition/CTF columns for a 2D-particle SPA refinement')
    if len(optics) == 0 or len(particles) == 0 or optics.rlnOpticsGroup.duplicated().any():
        raise ValueError('Empty tables or duplicate optics group IDs')
    optional_numeric = {'rlnOriginXAngst', 'rlnOriginYAngst', 'rlnAngleRot', 'rlnAngleTilt',
                        'rlnAnglePsi', 'rlnCoordinateX', 'rlnCoordinateY', 'rlnPhaseShift'}
    for frame, columns in [(optics, needed_optics),
                           (particles, (needed_particles - {'rlnImageName'}) | (optional_numeric & set(particles.columns)))]:
        for column in columns:
            values = np.asarray(frame[column], dtype=float)
            if not np.isfinite(values).all():
                raise ValueError(f'Nonfinite values in {column}')
    if any(optics.rlnOpticsGroup <= 0) or any(optics.rlnOpticsGroup % 1):
        raise ValueError('Optics group IDs must be positive integers')
    if not set(particles.rlnOpticsGroup).issubset(set(optics.rlnOpticsGroup)):
        raise ValueError('Particle references an undefined optics group')
    if any(optics.rlnImagePixelSize <= 0) or any(optics.rlnVoltage <= 0) or any(optics.rlnSphericalAberration < 0):
        raise ValueError('Pixel size/voltage must be positive and spherical aberration nonnegative')
    if any((optics.rlnAmplitudeContrast < 0) | (optics.rlnAmplitudeContrast >= 1)):
        raise ValueError('Amplitude contrast must be in [0,1)')
    if any(optics.rlnImageDimensionality != 2) or any(optics.rlnImageSize < 4) or any(optics.rlnImageSize % 2):
        raise ValueError('This runner requires 2D particles with an even box size >=4')
    if any(particles.rlnDefocusU <= 0) or any(particles.rlnDefocusV <= 0):
        raise ValueError('Underfocus values must be positive Angstroms; verify CTF import units/sign')
    if particles.rlnImageName.duplicated().any():
        raise ValueError('Duplicate particle image references can leak between half sets')
    subsets = None
    if 'rlnRandomSubset' in particles:
        values = set(particles.rlnRandomSubset)
        if values != {1, 2}:
            raise ValueError('Existing rlnRandomSubset must contain both half sets, encoded 1 and 2')
        subsets = {str(k): int(v) for k, v in particles.rlnRandomSubset.value_counts().items()}
    groups = optics.set_index('rlnOpticsGroup')
    stack_cache, canonical_images = {}, set()
    for row in particles.itertuples(index=False):
        match = re.fullmatch(r'([0-9]+)@(.+)', str(row.rlnImageName))
        if not match or int(match[1]) < 1:
            raise ValueError(f'Expected 1-based index@stack.mrcs: {row.rlnImageName}')
        index, stack_name = int(match[1]), match[2]
        stack = Path(stack_name)
        stack = (stack if stack.is_absolute() else project / stack).resolve()
        identity = (index, stack)
        if identity in canonical_images:
            raise ValueError('Duplicate particle image after path normalization')
        canonical_images.add(identity)
        if check_stacks:
            if stack not in stack_cache:
                with mrcfile.mmap(stack, permissive=False) as handle:
                    if np.iscomplexobj(handle.data):
                        raise ValueError(f'{stack}: expected real-space particle images')
                    if tuple(int(handle.header[a]) for a in ('mapc', 'mapr', 'maps')) != (1, 2, 3):
                        raise ValueError(f'{stack}: noncanonical particle stack axes')
                    shape = handle.data.shape
                    # MRC may expose a single image as 2D rather than a stack of length one.
                    stack_cache[stack] = ((1, *shape) if len(shape) == 2 else shape)
            shape = stack_cache[stack]
            box = int(groups.loc[row.rlnOpticsGroup, 'rlnImageSize'])
            if len(shape) != 3 or index > shape[0] or shape[1:] != (box, box):
                raise ValueError(f'Particle stack index/box does not agree with optics: {row.rlnImageName}')
    warnings = []
    if any((optics.rlnVoltage < 60) | (optics.rlnVoltage > 400)):
        warnings.append('Unusual voltage; confirm kV rather than V')
    if any(particles.rlnDefocusU > 100000) or any(particles.rlnDefocusV > 100000):
        warnings.append('Defocus exceeds 10 micrometers; inspect CTF fits and units')
    return {'particles': len(particles), 'optics_groups': len(optics), 'half_sets': subsets,
            'stack_checks_performed': check_stacks,
            'pixel_sizes_angstrom': sorted(set(float(x) for x in optics.rlnImagePixelSize)),
            'box_sizes': sorted(set(int(x) for x in optics.rlnImageSize)), 'warnings': warnings}


def check_halves(first: Path, second: Path, mask: Path | None = None, max_voxels: int | None = None):
    import numpy as np
    a, pixel, origin = read_map(first, max_voxels)
    b, other_pixel, other_origin = read_map(second, max_voxels)
    if a.shape != b.shape or not np.isclose(pixel, other_pixel) or not np.allclose(origin, other_origin):
        raise ValueError('Half maps disagree in grid, pixel size, or origin')
    if np.array_equal(a, b):
        raise ValueError('Half maps are identical; provide independent unfiltered half reconstructions')
    if a.min() == a.max() or b.min() == b.max():
        raise ValueError('Constant half map has no measurable signal')
    if mask:
        m, mp, mo = read_map(mask)
        if m.shape != a.shape or not np.isclose(pixel, mp) or not np.allclose(origin, mo):
            raise ValueError('Mask grid differs from half maps')
        if m.min() < 0 or m.max() > 1 or m.max() == m.min():
            raise ValueError('Mask must be nonconstant and lie in [0,1]')
        if not np.any((m > 0) & (m < 1)):
            raise ValueError('Mask has no soft edge; generate a soft solvent mask')
    return a, b, pixel


def fsc(first: Path, second: Path, output: Path) -> dict:
    import numpy as np
    a, b, pixel = check_halves(first, second, max_voxels=256**3)
    n = a.shape[0]
    fa, fb = np.fft.rfftn(a), np.fft.rfftn(b)
    z, y, x = np.ogrid[-n//2:n-n//2, -n//2:n-n//2, 0:n//2+1]
    shells = np.floor(np.sqrt(z*z+y*y+x*x)+0.5).astype(int)
    # Shift only the fully represented axes; weight interior rFFT x planes twice.
    fa, fb = np.fft.fftshift(fa, axes=(0,1)), np.fft.fftshift(fb, axes=(0,1))
    weights = np.ones(fa.shape); weights[:,:,1:-1] = 2
    cross = np.bincount(shells.ravel(), weights=(weights*(fa*np.conj(fb)).real).ravel())
    power_a = np.bincount(shells.ravel(), weights=(weights*abs(fa)**2).ravel())
    power_b = np.bincount(shells.ravel(), weights=(weights*abs(fb)**2).ravel())
    counts = np.bincount(shells.ravel(), weights=weights.ravel())
    denominator = np.sqrt(power_a*power_b)
    values = np.divide(cross, denominator, out=np.full_like(cross, np.nan), where=denominator>0)
    rows = [{'shell': k, 'frequency_inv_angstrom': k/(n*pixel),
             'fsc': float(values[k]) if np.isfinite(values[k]) else None,
             'fourier_samples': int(counts[k])} for k in range(n//2+1)]
    crossing = None
    for previous, current in zip(rows[1:], rows[2:]):
        a_fsc, b_fsc = previous['fsc'], current['fsc']
        if a_fsc is not None and b_fsc is not None and a_fsc >= 0.143 > b_fsc:
            frequency = previous['frequency_inv_angstrom'] + (0.143-a_fsc)/(b_fsc-a_fsc)/(n*pixel)
            crossing = 1/frequency
            break
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter='\t')
        writer.writeheader(); writer.writerows(rows)
    return {'unmasked_diagnostic_fsc_0143_angstrom': crossing, 'nyquist_angstrom': 2*pixel,
            'warning': 'Diagnostic unmasked FSC; use corrected RELION postprocessing FSC for reported global resolution',
            'shells': len(rows)}


def run_native_command(command: list[str], output: Path, project: Path, executable: str) -> None:
    if output.exists() and any(output.iterdir()):
        raise ValueError('Use an empty output directory; preserve prior jobs for restart/provenance')
    version = subprocess.run([executable, '--version'], capture_output=True, text=True, check=True)
    version_text = version.stdout + version.stderr
    if not re.search(r'(?<![\w.])5\.0\.1(?![\w.])', version_text):
        raise ValueError('This runner targets RELION5.0.1; verify the installed executable before adapting it')
    output.mkdir(parents=True, exist_ok=True)
    (output/'version.txt').write_text(version_text)
    (output/'command.json').write_text(json.dumps(command, indent=2)+'\n')
    with (output/'run.log').open('w') as log:
        subprocess.run(command, cwd=project, stdout=log, stderr=subprocess.STDOUT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    star = sub.add_parser('validate-star')
    star.add_argument('star', type=Path); star.add_argument('--project', type=Path, default=Path.cwd())
    star.add_argument('--metadata-only', action='store_true', help='Explicitly omit opening particle stacks')
    comparison = sub.add_parser('fsc')
    comparison.add_argument('half1', type=Path); comparison.add_argument('half2', type=Path)
    comparison.add_argument('--output', type=Path, required=True)
    refine = sub.add_parser('refine')
    refine.add_argument('--star', type=Path, required=True); refine.add_argument('--reference', type=Path, required=True)
    refine.add_argument('--diameter', type=float, required=True, help='Particle diameter in Angstroms')
    refine.add_argument('--symmetry', default='C1'); refine.add_argument('--initial-lowpass', type=float, default=40.0)
    refine.add_argument('--threads', type=int, default=1); refine.add_argument('--executable', default='relion_refine_mpi')
    refine.add_argument('--mpirun', default='mpirun'); refine.add_argument('--mpi-ranks', type=int, default=3)
    refine.add_argument('--seed', type=int, default=1)
    refine.add_argument('--project', type=Path, default=Path.cwd()); refine.add_argument('--output', type=Path, required=True)
    post = sub.add_parser('postprocess')
    post.add_argument('--half1', type=Path, required=True); post.add_argument('--half2', type=Path, required=True)
    post.add_argument('--mask', type=Path, required=True); post.add_argument('--output', type=Path, required=True)
    post.add_argument('--executable', default='relion_postprocess')
    args = parser.parse_args()
    try:
        if args.action == 'validate-star':
            result = validate_star(args.star, args.project, not args.metadata_only)
        elif args.action == 'fsc':
            result = fsc(args.half1, args.half2, args.output)
        elif args.action == 'refine':
            result = validate_star(args.star, args.project)
            reference, pixel, _ = read_map(args.reference)
            if result['box_sizes'] != [reference.shape[0]] or any(abs(p-pixel)>1e-5*pixel for p in result['pixel_sizes_angstrom']):
                raise ValueError('Reference box/pixel size must match all particle optics groups for this bounded runner')
            if (not math.isfinite(args.diameter) or not math.isfinite(args.initial_lowpass)
                    or not 0 < args.diameter < reference.shape[0]*pixel or args.initial_lowpass < 2*pixel
                    or args.threads < 1 or args.mpi_ranks < 3 or args.mpi_ranks % 2 == 0
                    or not 0 <= args.seed <= 2147483647):
                raise ValueError('Invalid diameter, lowpass, threads, seed (0..2147483647) or MPI ranks (use odd ranks >=3)')
            if not re.fullmatch(r'(?:[CD][1-9][0-9]*|[TO]|I[1-4]?)', args.symmetry):
                raise ValueError('Use an explicit supported RELION point-group symmetry such as C1, D2, O, I1')
            command = [args.mpirun, '-np', str(args.mpi_ranks), args.executable, '--o', str(args.output.resolve()/'run'), '--i', str(args.star.resolve()),
                       '--ref', str(args.reference.resolve()), '--auto_refine', '--split_random_halves', '--ctf',
                       '--firstiter_cc', '--ini_high', str(args.initial_lowpass), '--sym', args.symmetry,
                       '--particle_diameter', str(args.diameter), '--flatten_solvent', '--zero_mask',
                       '--oversampling', '1', '--healpix_order', '2', '--auto_local_healpix_order', '4',
                       '--offset_range', '5', '--offset_step', '2', '--j', str(args.threads), '--random_seed', str(args.seed)]
            run_native_command(command, args.output.resolve(), args.project.resolve(), args.executable)
            if not all((args.output/f'run_half{k}_class001_unfil.mrc').is_file() for k in (1,2)):
                raise ValueError('Refinement exited without converged unfiltered half maps; inspect run.log/optimiser')
            result['refined_particles'] = validate_star(args.output/'run_data.star', args.project)
            result['runtime_warnings'] = list(dict.fromkeys(line.split('WARNING:', 1)[1].strip()
                for line in (args.output/'run.log').read_text().splitlines() if 'WARNING:' in line))
            result['command'] = command
        else:
            _, _, pixel = check_halves(args.half1, args.half2, args.mask)
            command = [args.executable, '--i', str(args.half1.resolve()), '--i2', str(args.half2.resolve()),
                       '--mask', str(args.mask.resolve()), '--angpix', str(pixel), '--o', str(args.output.resolve()/'postprocess')]
            run_native_command(command, args.output.resolve(), Path.cwd(), args.executable)
            if not (args.output/'postprocess.star').is_file():
                raise ValueError('Postprocess did not produce postprocess.star')
            result = {'command': command, 'pixel_size_angstrom': pixel}
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'Error: {exc}\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()

````
