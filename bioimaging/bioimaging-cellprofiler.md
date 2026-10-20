---
name: bioimaging-cellprofiler
description: "Runs reproducible CellProfiler microscopy pipelines for nuclear segmentation, cell counts, and per-object fluorescence measurements. Supports image/channel manifests, headless batch execution, segmentation overlays, and measurement QC for 2D fluorescence assays."
relations: "bioimaging-histolab, bioimaging-omero-integration"
metadata:
  category: "bioimaging"
  display-name: "CellProfiler quantitative microscopy"
  source-file: "bioimaging/bioimaging-cellprofiler.md"
  updated: "2026-10-20"
  color: "#7C3AED"
  vibe: "Runs reproducible CellProfiler microscopy pipelines for nuclear segmentation, cell counts, and per-object fluorescence measurements."
---

# CellProfiler quantitative microscopy

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioimaging-cellprofiler --output /tmp/bioimaging-cellprofiler-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Use this skill when a user needs a repeatable CellProfiler `.cppipe`, nuclear counts, nuclear
fluorescence, or batch microscopy measurements. The bundled assay accepts **one 2D grayscale
TIFF nuclear channel per field**, with black-is-zero (MINISBLACK) pixels and bright nuclei on a
dark background. Palette and white-is-zero TIFFs need an explicit conversion. For volumetric
segmentation, multichannel cell painting, or tissue-specific models, design a separate pipeline
and validate those assumptions rather than silently projecting or splitting the images.

The official application and manual remain **4.2.8**. PyPI publishes **4.2.8.1**; its seven
modules used here and embedded Threshold module match the 4.2.8 source, but this review did
not execute that native distribution. Keep the helper environment separate from CellProfiler's
older dependency stack; see the runtime reference for the verification boundary.

## Workflow

1. Establish the acquisition unit: plate, well, site, time point if present, pixel size, nuclear
   channel identity, camera bit depth, exposure, and biological replicate. Keep original image
   intensities. Convert proprietary formats explicitly with Bio-Formats before using this helper.
2. Create the CSV manifest below. `image_path` is absolute or relative to the manifest; sample IDs use letters, digits, dots, dashes, or underscores; sample IDs
   and plate/well/site combinations are unique. Use a nonnumeric sample ID such as `sample_001`:
   LoadData infers column types and can otherwise turn `001` into `1`. Avoid surrounding
   whitespace in identifiers. TIFFs must be uint8 or uint16, single plane/series/resolution, and
   nonconstant. The helper rejects RGB, z-stacks, and float images rather than guessing channels.
3. Use [assets/nuclei.cppipe](#resource-2d6cbfe31cae6ccb) as a starting pipeline: LoadData →
   IdentifyPrimaryObjects → intensity/size measurements → outline overlay → CSV export.
   The initial diameter range is 8–80 **pixels**, with global Otsu thresholding, no threshold
   smoothing, and border objects excluded. Calibrate this
   range from representative images and acquisition pixel size before comparing conditions.
4. Run a small pilot spanning controls, low/high density, dim images, and plate edges. Inspect
   saved overlays for missed nuclei, splits, merges, and edge exclusions. Adjust thresholding
   and declumping in CellProfiler, export the tuned `.cppipe`, and pass `--pipeline` to preserve
   it. Do not choose settings separately for each treatment to make their counts agree.
5. Freeze the tuned pipeline and analyze the batch. Review input saturation warnings, zero
   counts, count/area distributions, and control behavior. Aggregation for inference belongs at
   the biological replicate level; thousands of cells from one well are not independent wells.

## Run the bounded assay

From this skill directory, create `images.csv`:

```csv
sample_id,image_path,plate,well,site
control_A01_1,images/control_A01_1_DAPI.tif,Plate1,A01,1
```

```bash
python scripts/nuclei_assay.py prepare images.csv load_data.csv
python scripts/nuclei_assay.py run images.csv results --executable cellprofiler
python scripts/nuclei_assay.py summarize results
```

`run` requires a fresh/empty output directory and executes CellProfiler with `-c -r`, a saved
pipeline copy, `--data-file`, output folder, and `--done-file`. Success requires exit code zero,
a `Complete` marker, and valid measurement tables. It records the command, pipeline checksum,
input image checksums, and sample QC in `assay_qc.json` before execution, retaining `failed`
status and the error if execution or output validation fails. CellProfiler output goes to
`cellprofiler.log`. Rerun in a new output folder. `summarize` checks CSV contents independently;
it does not prove an engine run completed.

Custom pipelines must preserve `DNA`, `Nuclei`, `Metadata_Sample`, integer-dtype scaling, and
the unprefixed single-object `Image.csv`/`Nuclei.csv` export contract. Keep the required
intensity/area measurements. A renamed object set or different intensity scale needs a
corresponding helper adaptation, not an unchecked `--pipeline` substitution.

The executable can also be the CellProfiler application launcher or a local container launcher;
see [references/runtime-and-qc.md](#resource-bf65963327926a84) for the container target,
filesystem mapping, and verification evidence. `prepare` and `summarize` work without CellProfiler.

## Interpret the outputs

- `Image.csv`: one image/field row, including `Count_Nuclei` and acquisition metadata.
- `Nuclei.csv`: one accepted object per row, with mean/integrated DNA intensity, area, and shape.
- `*_nuclei.png`: green nuclear boundaries over the input image for visual QC.
- `pipeline.cppipe` and `cellprofiler.done`: the exact pipeline copy and engine completion marker.
- `assay_qc.json`: run status, unique image/object keys, exact counts, finite mean/integrated
  intensity and positive area checks, field mean area in pixels, and storage saturation flags.

LoadData ignores camera metadata for scaling in this asset and divides by the integer storage
maximum: uint8 → 255, uint16 → 65535. A 12-bit camera stored in uint16 therefore has a maximum
near 0.0625. Do not compare intensities across different bit depths, exposures, gains, or staining
batches without an explicit calibration. A saturated image can pass segmentation while its
intensity measurement is unusable. Illumination correction and background subtraction are
assay-specific additions; this starter does neither.

The saturation fraction only counts pixels at the **storage maximum**. A 12-bit detector may
saturate at 4095 while the uint16 storage maximum is 65535; inspect the known acquisition ceiling
separately. Integrated intensity sums pixel values and may exceed 1; only per-pixel mean
intensity is constrained to 0–1. The field's mean nuclear intensity weights each nucleus
equally, rather than weighting each pixel equally.

A count check cannot prove correct segmentation. Inspect overlays and independently annotated
fields; report boundary exclusions and segmentation errors alongside the biological result.
The optional synthetic engine test targets a known three-nucleus example, not assay performance
on unseen cell types. It was skipped in the current review because no engine was configured.

## Sources

- [Official example pipelines](https://cellprofiler.org/examples): choose an assay-specific starting point.
- [CellProfiler 4.2.8 manual](https://cellprofiler-manual.s3.amazonaws.com/CellProfiler-4.2.8/index.html): module settings and interpretation.
- [Headless batch processing](https://cellprofiler-manual.s3.amazonaws.com/CellProfiler-4.2.8/help/other_batch.html): command-line execution.
- [Current application download](https://cellprofiler.org/releases) and [PyPI distribution](https://pypi.org/project/cellprofiler/): distinct release targets.

## Runtime notes

### Environment and dependencies

Python 3.12+ with numpy and tifffile for current helper-only dependencies; a separate CellProfiler 4.2.8 application/container for segmentation. Full CellProfiler has older native dependencies. Network access is needed for installation only. No credentials required.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "4.2.8"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/nuclei.cppipe`](#resource-2d6cbfe31cae6ccb)
- [`references/runtime-and-qc.md`](#resource-bf65963327926a84)
- [`scripts/nuclei_assay.py`](#resource-2659ff39d87ba5db)

<a id="resource-2d6cbfe31cae6ccb"></a>

### `assets/nuclei.cppipe`

<!-- embedded-resource: {"path":"assets/nuclei.cppipe","encoding":"utf-8","bytes":5663,"sha256":"9e1564f79d5a54171aad28d366ef17b88f2003dfceded1055cac521743bdb568"} -->
````text
CellProfiler Pipeline: http://www.cellprofiler.org
Version:5
DateRevision:428
GitHash:
ModuleCount:7
HasImagePlaneDetails:False

LoadData:[module_num:1|svn_version:'Unknown'|variable_revision_number:6|show_window:False|notes:[]|batch_state:array([], dtype=uint8)|enabled:True|wants_pause:False]
    Input data file location:Elsewhere...|
    Name of the file:load_data.csv
    Load images based on this data?:Yes
    Base image location:Default Input Folder|
    Process just a range of rows?:No
    Rows to process:1,100000
    Group images by metadata?:No
    Select metadata tags for grouping:
    Rescale intensities?:No

IdentifyPrimaryObjects:[module_num:2|svn_version:'Unknown'|variable_revision_number:15|show_window:False|notes:[]|batch_state:array([], dtype=uint8)|enabled:True|wants_pause:False]
    Select the input image:DNA
    Name the primary objects to be identified:Nuclei
    Typical diameter of objects, in pixel units (Min,Max):8,80
    Discard objects outside the diameter range?:Yes
    Discard objects touching the border of the image?:Yes
    Method to distinguish clumped objects:Shape
    Method to draw dividing lines between clumped objects:Intensity
    Size of smoothing filter:10
    Suppress local maxima that are closer than this minimum allowed distance:7.0
    Speed up by using lower-resolution image to find local maxima?:Yes
    Fill holes in identified objects?:After both thresholding and declumping
    Automatically calculate size of smoothing filter for declumping?:Yes
    Automatically calculate minimum allowed distance between local maxima?:Yes
    Handling of objects if excessive number of objects identified:Continue
    Maximum number of objects:500
    Use advanced settings?:Yes
    Threshold setting version:12
    Threshold strategy:Global
    Thresholding method:Otsu
    Threshold smoothing scale:0.0
    Threshold correction factor:1.0
    Lower and upper bounds on threshold:0.0,1.0
    Manual threshold:0.0
    Select the measurement to threshold with:None
    Two-class or three-class thresholding?:Two classes
    Log transform before thresholding?:No
    Assign pixels in the middle intensity class to the foreground or the background?:Foreground
    Size of adaptive window:50
    Lower outlier fraction:0.05
    Upper outlier fraction:0.05
    Averaging method:Mean
    Variance method:Standard deviation
    # of deviations:2.0
    Thresholding method:Minimum Cross-Entropy

MeasureObjectIntensity:[module_num:3|svn_version:'Unknown'|variable_revision_number:4|show_window:False|notes:[]|batch_state:array([], dtype=uint8)|enabled:True|wants_pause:False]
    Select images to measure:DNA
    Select objects to measure:Nuclei

MeasureObjectSizeShape:[module_num:4|svn_version:'Unknown'|variable_revision_number:3|show_window:False|notes:[]|batch_state:array([], dtype=uint8)|enabled:True|wants_pause:False]
    Select object sets to measure:Nuclei
    Calculate the Zernike features?:Yes
    Calculate the advanced features?:No

OverlayOutlines:[module_num:5|svn_version:'Unknown'|variable_revision_number:4|show_window:False|notes:[]|batch_state:array([], dtype=uint8)|enabled:True|wants_pause:False]
    Display outlines on a blank image?:No
    Select image on which to display outlines:DNA
    Name the output image:NucleiOverlay
    Outline display mode:Color
    Select method to determine brightness of outlines:Max of image
    How to outline:Inner
    Select outline color:Green
    Select objects to display:Nuclei

SaveImages:[module_num:6|svn_version:'Unknown'|variable_revision_number:16|show_window:False|notes:[]|batch_state:array([], dtype=uint8)|enabled:True|wants_pause:False]
    Select the type of image to save:Image
    Select the image to save:NucleiOverlay
    Select method for constructing file names:Single name
    Select image name for file prefix:DNA
    Enter single file name:\g<Sample>_nuclei
    Number of digits:4
    Append a suffix to the image file name?:No
    Text to append to the image name:_nuclei
    Saved file format:png
    Output file location:Default Output Folder|
    Image bit depth:8-bit integer
    Overwrite existing files without warning?:No
    When to save:Every cycle
    Record the file and path information to the saved image?:No
    Create subfolders in the output folder?:No
    Base image folder:Elsewhere...|
    How to save the series:T (Time)
    Save with lossless compression?:Yes

ExportToSpreadsheet:[module_num:7|svn_version:'Unknown'|variable_revision_number:13|show_window:False|notes:[]|batch_state:array([], dtype=uint8)|enabled:True|wants_pause:False]
    Select the column delimiter:Comma (",")
    Add image metadata columns to your object data file?:No
    Add image file and folder names to your object data file?:No
    Select the measurements to export:No
    Calculate the per-image mean values for object measurements?:No
    Calculate the per-image median values for object measurements?:No
    Calculate the per-image standard deviation values for object measurements?:No
    Output file location:Default Output Folder|
    Create a GenePattern GCT file?:No
    Select source of sample row name:Metadata
    Select the image to use as the identifier:None
    Select the metadata to use as the identifier:None
    Export all measurement types?:Yes
    Press button to select measurements:
    Representation of Nan/Inf:NaN
    Add a prefix to file names?:No
    Filename prefix:MyExpt_
    Overwrite existing files without warning?:No
    Data to export:Do not use
    Combine these object measurements with those of the previous object?:No
    File name:DATA.csv
    Use the object name for the file name?:Yes

````

<a id="resource-bf65963327926a84"></a>

### `references/runtime-and-qc.md`

<!-- embedded-resource: {"path":"references/runtime-and-qc.md","encoding":"utf-8","bytes":7703,"sha256":"960863799dd94485ce6105271854db899d3b1fd309c2923d3a21076fc21384b1"} -->
````markdown
# Runtime and assay verification

## CellProfiler 4.2.8

The pipeline targets the full **CellProfiler 4.2.8**, not merely `cellprofiler-core`:
IdentifyPrimaryObjects and measurement modules live in the full package. The official image
`cellprofiler/cellprofiler:4.2.8` is a Linux amd64 environment. Its digest, rechecked against
the official registry on 2026-09-30, is
`sha256:fec440caa2b44edf80f9bd440a3d8c6b214d72437332ad2586a32d79e2eae2a4`.
Apple Silicon runs that image with `--platform linux/amd64` under emulation.
The image is about 1.54 GB compressed; allow space for its expanded layers before pulling.

The application download and manual still advertise 4.2.8, while PyPI offers **4.2.8.1**
(2026-03-09). Released wheels were inspected without installing their native stack. All seven
pipeline modules, plus Threshold, are byte-identical to the tagged 4.2.8 source. The CLI source
diff adds Wayland display detection; `-c -r -p`, `--data-file`, `-o`, and `--done-file` are
unchanged. This source comparison is not a 4.2.8.1 engine execution test.

For containers, run the helper **inside** a mounted working directory or mount input images,
manifest, pipeline, and outputs at the same absolute paths as the host. LoadData CSV file URLs
must resolve inside the container. A relative path inside a manifest is resolved before export;
a host file URL does not automatically become `/work/...` when mounted there.

Example container pattern, from a working directory containing `images.csv`, `images/`, and a
copy of this skill directory called `cellprofiler-skill/`:

```bash
docker run --rm --platform linux/amd64 --entrypoint python \
  -v "$PWD:/work" -w /work cellprofiler/cellprofiler:4.2.8 \
  cellprofiler-skill/scripts/nuclei_assay.py run images.csv results
```

The image supplies its own numpy and tifffile versions. Do not upgrade those in place to the
helper test versions. Native helper-only verification uses Python 3.12, `numpy==2.5.3`, and
`tifffile==2026.9.20` in a separate environment. Full native CellProfiler has additional Java,
GUI/build, and database client dependencies; follow the
[official installation instructions](https://github.com/CellProfiler/CellProfiler/wiki).
The current 4.2.8.1 PyPI metadata still pins `mysqlclient==1.4.6`, `scipy==1.9.0`,
`scikit-image==0.18.3`, `scikit-learn<1`, and `tifffile<2022.4.22`. A previous development
installation stopped on missing `mysql_config`; a fresh native installation was not attempted
in this review. The container command above is an execution pattern requiring an available
Docker engine and image; it was not rerun during this review.

## Input and output contracts

The released LoadData implementation accepts `URL_DNA` with `file:` URLs and
`Metadata_Sample/Plate/Well/Site`. `--data-file` overrides its configured CSV. It infers metadata
types across each column; quote marks in CSV do not force strings. Prefix sample and plate
identifiers with text when leading zeros matter. Use canonical site numbers and well names
such as `A01` to keep acquisition identities unambiguous.

The starter sets LoadData `Rescale intensities?` to `No`, which ignores camera-range metadata
and divides unsigned image pixels by their integer storage maximum. It does not preserve raw
integer intensity units in measurements. The TIFF helper rejects additional pages/series and
pyramids so a reader cannot silently choose the first image or level.

ExportToSpreadsheet's single-object CSV uses `ImageNumber` and `ObjectNumber` as keys; object
numbers run from 1 to `Count_Nuclei` within each image. The helper rejects duplicate keys,
orphan rows, missing object indices, fractional counts, nonfinite mean/integrated intensities,
and nonpositive/nonfinite areas. An image with zero nuclei remains present, with `null` means
and an explicit warning. Shape area is in square pixels, not square micrometres.

In the released CLI, `--done-file` records the pipeline's `Exit_Status`. Without that switch,
some non-complete statuses can still produce exit code zero. The helper therefore requests
the marker and requires `Complete`, then separately checks `ModuleError_*` and table contents.
`status: complete` means these execution/consistency checks passed; it does not assert that
segmentation is biologically accurate. The log and `assay_qc.json` remain available after a
process or output-validation failure. If the helper itself is killed, a `running` report is
incomplete evidence and must not be treated as success.

## Scientific checks

- Establish a manually counted set of fields across the acquisition range. Assess precision,
  missed objects, splits, and merges, not only mean count correlation.
- Compare nuclear area distributions with plausible biology. Inflated area may indicate merges
  or illumination background; many tiny objects may be debris or threshold noise.
- Check boundary policy. This starter excludes objects touching an image edge; overlapping
  acquisition tiles need a deliberate deduplication/edge policy.
- Flat-field correction uses a separately estimated illumination function. Do not independently
  normalize each image to its own minimum/maximum before intensity comparisons.
- Review out-of-focus and saturated fields. A >1% saturation warning is a triage heuristic,
  not a universal acceptance limit; set acceptance criteria for the assay.
- Preserve field identities and experimental replicates when aggregating cells to wells.

## Verification scope

The original development record reports that the asset was serialized by CellProfiler 4.2.8
module APIs and executed headlessly on a synthetic
uint16 TIFF with three separated disks (radius 10 pixels; intensities 20,000, 30,000, 40,000).
The regression asserts three nuclei, mean normalized intensity near 30,000/65,535, and a saved
outline PNG. That engine run was **not repeated** in the 2026-09-30 review. Current tests execute
manifest/TIFF handling and CSV QC with synthetic data, and simulate the subprocess contract to
test completion and failure reporting. These tests do not execute CellProfiler segmentation.

To repeat the real integration test in a repository checkout, set
`CELLPROFILER_TEST_EXECUTABLE` to an installed `cellprofiler` executable or a launcher that forwards
all arguments and mounts the paths unchanged. Run only `tests/cellprofiler/` in that pytest
process. The test is explicitly skipped without that executable; helper tests still run.

## Review sources

- [Official application release](https://cellprofiler.org/releases),
  [4.2.8.1 PyPI metadata](https://pypi.org/pypi/cellprofiler/4.2.8.1/json), and
  [official container tags](https://hub.docker.com/r/cellprofiler/cellprofiler/tags).
- [Tagged CLI source](https://github.com/CellProfiler/CellProfiler/blob/v4.2.8/cellprofiler/__main__.py):
  command flags and completion semantics; compared with the current PyPI wheel.
- [Tagged LoadData source](https://github.com/CellProfiler/core/blob/v4.2.8/cellprofiler_core/modules/loaddata.py):
  URL input, type inference, and storage-range rescaling.
- [File-processing manual](https://cellprofiler-manual.s3.amazonaws.com/CellProfiler-4.2.8/modules/fileprocessing.html):
  CSV and single-object exports, metadata, and 2D LoadData restriction.
- [Measurement manual](https://cellprofiler-manual.s3.amazonaws.com/CellProfiler-4.2.8/modules/measurement.html)
  and [object-processing manual](https://cellprofiler-manual.s3.amazonaws.com/CellProfiler-4.2.8/modules/objectprocessing.html):
  mean versus integrated intensity, pixel area, and nuclear identification assumptions.
- [tifffile documentation](https://www.cgohlke.com/docs/tifffile/): TIFF pages, series, levels,
  `TiffFile`, and array reading.

````

<a id="resource-2659ff39d87ba5db"></a>

### `scripts/nuclei_assay.py`

<!-- embedded-resource: {"path":"scripts/nuclei_assay.py","encoding":"utf-8","bytes":11283,"sha256":"2578f242515eec87a3d78926e33d2f0763094a834e3733353a92878cc5a83037"} -->
````python
#!/usr/bin/env python3
"""Validate a microscopy manifest, run CellProfiler, and check nuclei measurements."""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
import re
from pathlib import Path
import subprocess


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _csv_rows(path: Path, required: set[str]) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        names = reader.fieldnames or []
        if len(names) != len(set(names)) or not required.issubset(names):
            raise ValueError(f"{path.name}: requires unique columns including {sorted(required)}")
        rows = list(reader)
    for row in rows:
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"{path.name}: row length differs from header")
        if any(not row[key].strip() for key in required):
            raise ValueError(f"{path.name}: empty required value")
    return rows


def prepare(manifest: Path, destination: Path) -> dict:
    """Make LoadData CSV without altering image pixels."""
    import numpy as np
    import tifffile

    rows = _csv_rows(manifest, {"sample_id", "image_path", "plate", "well", "site"})
    if not rows:
        raise ValueError("Manifest contains no images")
    output, qc, seen, fields_seen, paths_seen = [], [], set(), set(), set()
    for row in rows:
        if any(row[key] != row[key].strip() for key in ("sample_id", "plate", "well", "site")):
            raise ValueError("Manifest identifiers must not contain surrounding whitespace")
        sample = row["sample_id"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", sample):
            raise ValueError("Sample IDs must be filename-safe letters, digits, dots, dashes or underscores")
        try:
            float(sample)
        except ValueError:
            pass
        else:
            raise ValueError("Sample IDs must not be numeric; use a prefix such as sample_001")
        field = (row["plate"], row["well"], row["site"])
        if sample in seen or field in fields_seen:
            raise ValueError(f"Duplicate sample or plate/well/site: {sample}")
        seen.add(sample)
        fields_seen.add(field)
        path = Path(row["image_path"])
        path = (manifest.parent / path).resolve() if not path.is_absolute() else path.resolve()
        if path in paths_seen:
            raise ValueError(f"Repeated image file: {path}")
        paths_seen.add(path)
        with tifffile.TiffFile(path) as tif:
            if len(tif.series) != 1 or len(tif.pages) != 1 or len(tif.series[0].levels) != 1:
                raise ValueError(f"{sample}: requires a single TIFF plane, series and resolution level")
            if tif.pages[0].photometric != 1 or tif.pages[0].samplesperpixel != 1:
                raise ValueError(f"{sample}: requires black-is-zero grayscale TIFF (MINISBLACK)")
            image = tif.asarray()
        if image.ndim != 2 or image.dtype not in (np.dtype("uint8"), np.dtype("uint16")):
            raise ValueError(f"{sample}: requires single-plane grayscale uint8/uint16 TIFF")
        if min(image.shape) < 16 or np.ptp(image) == 0:
            raise ValueError(f"{sample}: image too small or constant")
        maximum = np.iinfo(image.dtype).max
        qc.append({"sample_id": sample, "shape": list(image.shape), "dtype": str(image.dtype),
                   "saturated_fraction": float(np.mean(image == maximum)),
                   "sha256": _sha256(path)})
        output.append({"URL_DNA": path.as_uri(), "Metadata_Sample": sample,
                       "Metadata_Plate": row["plate"], "Metadata_Well": row["well"],
                       "Metadata_Site": row["site"]})
    if destination.resolve() in paths_seen | {manifest.resolve()}:
        raise ValueError("LoadData destination must not overwrite the manifest or an input image")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    return {"images": qc, "intensity_scaling": "integer dtype maximum (255 or 65535)",
            "warnings": [f"{x['sample_id']}: pixels at storage maximum" for x in qc if x["saturated_fraction"] > 0.01]}


def _integer(value: str, name: str, minimum: int = 1) -> int:
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{name} must be an integer") from exc
    if not number.is_finite() or number != number.to_integral_value() or number < minimum:
        raise ValueError(f"{name} must be a finite integer >= {minimum}")
    return int(number)


def summarize(directory: Path, expected_samples: list[str] | None = None) -> dict:
    images = _csv_rows(directory / "Image.csv", {"ImageNumber", "Metadata_Sample", "Count_Nuclei"})
    objects = _csv_rows(directory / "Nuclei.csv", {
        "ImageNumber", "ObjectNumber", "Intensity_MeanIntensity_DNA",
        "Intensity_IntegratedIntensity_DNA", "AreaShape_Area",
    })
    if not images:
        raise ValueError("CellProfiler produced no image measurements")
    actual_samples = [r["Metadata_Sample"] for r in images]
    if len(actual_samples) != len(set(actual_samples)):
        raise ValueError("Duplicate image metadata in output")
    if expected_samples is not None and set(actual_samples) != set(expected_samples):
        raise ValueError("Output sample identities differ from the input manifest")
    image_numbers = [_integer(row["ImageNumber"], "ImageNumber") for row in images]
    if len(set(image_numbers)) != len(image_numbers):
        raise ValueError("Duplicate ImageNumber in output")
    by_image = {number: {} for number in image_numbers}
    for obj in objects:
        image_number = _integer(obj["ImageNumber"], "ImageNumber")
        object_number = _integer(obj["ObjectNumber"], "ObjectNumber")
        if image_number not in by_image:
            raise ValueError("Orphan object row")
        if object_number in by_image[image_number]:
            raise ValueError("Duplicate ImageNumber/ObjectNumber pair")
        by_image[image_number][object_number] = obj
    measurements, warnings = [], []
    for row, image_number in zip(images, image_numbers):
        if any(float(value) != 0 for key, value in row.items() if key.startswith("ModuleError_")):
            raise ValueError("CellProfiler reported a failed module; inspect cellprofiler.log")
        subset = list(by_image[image_number].values())
        count = _integer(row["Count_Nuclei"], "Count_Nuclei", minimum=0)
        if count != len(subset) or set(by_image[image_number]) != set(range(1, count + 1)):
            raise ValueError("Image count and per-object rows disagree")
        intensities = [float(obj["Intensity_MeanIntensity_DNA"]) for obj in subset]
        if any(not math.isfinite(v) or not 0 <= v <= 1 for v in intensities):
            raise ValueError("Nonfinite or out-of-range normalized intensities")
        areas = [float(obj["AreaShape_Area"]) for obj in subset]
        integrated = [float(obj["Intensity_IntegratedIntensity_DNA"]) for obj in subset]
        if any(not math.isfinite(v) or v <= 0 for v in areas):
            raise ValueError("Nonfinite or nonpositive nuclear areas")
        if any(not math.isfinite(v) or v < 0 for v in integrated):
            raise ValueError("Nonfinite or negative integrated intensities")
        if count == 0:
            warnings.append(f"{row['Metadata_Sample']}: zero nuclei; inspect overlay and threshold")
        measurements.append({"sample_id": row["Metadata_Sample"], "nuclei": count,
                             "mean_nuclear_intensity": sum(intensities) / count if count else None,
                             "mean_nuclear_area_pixels": sum(areas) / count if count else None})
    return {"measurements": measurements, "warnings": warnings}


def run(manifest: Path, output: Path, executable: str, pipeline: Path) -> dict:
    if output.exists() and any(output.iterdir()):
        raise ValueError("Use an empty output directory to keep runs distinct")
    output.mkdir(parents=True, exist_ok=True)
    qc = prepare(manifest.resolve(), output / "load_data.csv")
    snapshot = output / "pipeline.cppipe"
    snapshot.write_bytes(pipeline.read_bytes())
    done_file = output / "cellprofiler.done"
    command = [executable, "-c", "-r", "-p", str(snapshot.resolve()), "--data-file",
               str((output / "load_data.csv").resolve()), "-o", str(output.resolve()),
               "--done-file", str(done_file.resolve())]
    result = {"status": "running", "input_qc": qc, "command": command,
              "pipeline_sha256": _sha256(snapshot)}
    report = output / "assay_qc.json"
    report.write_text(json.dumps(result, indent=2) + "\n")
    try:
        with (output / "cellprofiler.log").open("w") as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
        if not done_file.is_file() or done_file.read_text().strip() != "Complete":
            raise ValueError("CellProfiler completion marker is missing or not Complete")
        result.update(summarize(output, [r["sample_id"] for r in qc["images"]]))
        result["status"] = "complete"
    except (ValueError, OSError, KeyError, csv.Error, subprocess.CalledProcessError) as exc:
        result.update({"status": "failed", "error": str(exc)})
        raise
    finally:
        report.write_text(json.dumps(result, indent=2) + "\n")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    prep = sub.add_parser("prepare", help="Validate CSV manifest and create LoadData CSV")
    prep.add_argument("manifest", type=Path)
    prep.add_argument("output_csv", type=Path)
    analysis = sub.add_parser("run", help="Execute CellProfiler and check its exported measurements")
    analysis.add_argument("manifest", type=Path)
    analysis.add_argument("output", type=Path)
    analysis.add_argument("--executable", default="cellprofiler")
    analysis.add_argument("--pipeline", type=Path,
                          default=Path(__file__).resolve().parents[1] / "assets" / "nuclei.cppipe")
    summary = sub.add_parser("summarize", help="Check existing Image.csv and Nuclei.csv")
    summary.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            result = prepare(args.manifest, args.output_csv)
        elif args.action == "run":
            result = run(args.manifest, args.output, args.executable, args.pipeline)
        else:
            result = summarize(args.output)
    except (ValueError, OSError, KeyError, csv.Error, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Error: {exc}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

````
