---
name: bioimaging-histolab
description: "Extracts and preprocesses whole-slide histology image tiles with Histolab. Use for WSI inspection, tissue masks, random/grid/score-based tile extraction, H&E stain normalization, and tile dataset preparation. For multiplexed imaging or deep learning inference pipelines, use pathml."
relations: "bioimaging-cellprofiler, bioimaging-deepspot-m, bioimaging-omero-integration, bioimaging-pathml"
metadata:
  category: "bioimaging"
  display-name: "Histolab"
  source-file: "bioimaging/bioimaging-histolab.md"
  updated: "2026-10-20"
  color: "#7C3AED"
  vibe: "Extracts and preprocesses whole-slide histology image tiles with Histolab."
---

# Histolab

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioimaging-histolab --output /tmp/bioimaging-histolab-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use Histolab to inspect WSI metadata, identify tissue, extract image tiles, and
standardize H&E staining. Its masks and scores are image-processing heuristics;
they do not diagnose cancer, count individual cells, or establish image quality.

## Installation

Histolab 0.7.0 remains the latest published release as of the review date. Its
[release constraints](https://github.com/histolab/histolab/blob/v0.7.0/pyproject.toml)
require Python <3.12, NumPy <=1.24.4, scikit-image <0.19.4, SciPy <1.10.1,
Pillow <11, and openslide-python 1.3.1. Keep this stack isolated from modern
scientific environments. Windows is not supported by this Histolab release.

Install [native OpenSlide](https://openslide.org/download/) for your system,
then create a dedicated environment (Python 3.10 was tested):

```bash
uv venv --python 3.10 .venv-histolab
uv pip install --python .venv-histolab/bin/python 'histolab==0.7.0' pooch matplotlib
.venv-histolab/bin/python -c 'import openslide; print(openslide.__library_version__)'
```

On macOS with Homebrew, `brew install openslide` installs the native library.
If the older Python binding cannot find it, launch Python with the library path
set immediately before Python starts:

```bash
env DYLD_FALLBACK_LIBRARY_PATH="$(brew --prefix openslide)/lib" .venv-histolab/bin/python -c 'import openslide; print(openslide.__library_version__)'
```

`pooch` is optional for remote examples. Start with a local slide or the tiny
bundled `cmu_small_region` sample; other sample functions may download hundreds
of megabytes. Exact `mpp` extraction also needs `large-image` and a matching
source plugin; see [slide management](#resource-584b842ad9e0bf3d).

## Workflow

1. Inspect `slide.dimensions`, `slide.levels` (a list), and
   `slide.level_dimensions(level)` (a method). Check both MPP axes in metadata.
2. Select physical field of view and pixel resolution; level numbers are not
   interchangeable across scanners. Preserve level-0 coordinate bounds.
3. Choose `TissueMask` for all tissue sections or `BiggestTissueBoxMask` for the
   largest section's bounding box. Inspect the mask at its actual resolution.
4. Configure a tiler and preview with the **same mask** passed to extraction.
   Preview methods return a Pillow image; save or display that return value.
5. Extract into a distinct per-slide/per-strategy directory. Count saved files,
   inspect representative tiles, and retain parameters, source IDs and QC flags.
6. Split datasets by patient before training/validation/test tile assignment.
   Fit stain normalization targets on training data only and validate on held-out
   scanners. A seed reproduces sampling; it does not prevent patient leakage.

## Quick start

Illustrative for a user-provided slide; the same API path is tested with small
local fixtures. `n_tiles` is an upper bound, not a promise of 100 valid tiles.

```python
from pathlib import Path
from histolab.slide import Slide
from histolab.masks import TissueMask
from histolab.tiler import RandomTiler

output = Path("output/random_tiles")
output.mkdir(parents=True, exist_ok=True)
slide = Slide("slide.svs", processed_path=output)
mask = TissueMask()
slide.locate_mask(mask).save(output / "mask_preview.png")

tiler = RandomTiler(
    tile_size=(512, 512), n_tiles=100, level=0, seed=42,
    check_tissue=True, tissue_percent=80.0, prefix="random_",
)
tiler.locate_tiles(slide, extraction_mask=mask).save(output / "tile_preview.png")
tiler.extract(slide, extraction_mask=mask)
print("[OK] Saved tiles:", len(list(output.glob("random_tile_*.png"))))
```

`extraction_mask` belongs to `extract()` and `locate_tiles()`, not to the tiler
constructor. `locate_tiles()` has no `n_tiles` argument. Previewing runs tile
selection again, so it may be expensive; use a separate small tiler for initial
exploration, then preview the final configuration before committing a large run.

## Choose a strategy

| Tiler | Selection | Important limitation |
| --- | --- | --- |
| `RandomTiler` | Seeded sampling, at most `n_tiles`, up to `max_iter` attempts | May overlap, repeat, or miss rare structures |
| `GridTiler` | Grid within the extraction mask | Boundary tiles and tissue checks can leave gaps |
| `ScoreTiler` | Scores all eligible grid candidates; saves top `n_tiles` | Lower output count does not avoid scoring all candidates |

For grids, stride in each axis is tile size minus `pixel_overlap`; positive
values must be smaller than both tile dimensions. Negative overlap leaves gaps.
`ScoreTiler(n_tiles=0)` saves all eligible ranked tiles.

Nuclei and cellularity scores estimate stain-derived area fractions. They are
not calibrated tumor probabilities or blur/focus scores. Score reports contain
exactly `filename,score,scaled_score`; record coordinate bounds and physical
resolution separately. Equal raw scores can make `scaled_score` undefined in
0.7.0, so inspect raw scores and finiteness before plotting or comparing them.

## Troubleshooting and scientific checks

- **No/few tiles:** inspect mask and output counts, dimensions, level, and
  `max_iter`. Lowering `tissue_percent` relaxes QC; validate the added tiles.
- **Missing sections:** the default biggest-region box excludes other sections.
  Pass `TissueMask()` explicitly to both preview and extraction.
- **Slow extraction:** benchmark valid coarser levels (larger level numbers).
  Higher tissue thresholds can increase random rejections; ScoreTiler still
  examines the full candidate grid. Avoid assuming lower output count is faster.
- **Mask/thumbnail mismatch:** 0.7.0 selects the larger of the thumbnail and
  1/32-scale image for slide masks. Resize categorical masks with nearest-neighbor
  interpolation when overlaying them; never reinterpret mask pixels as level 0.
- **Normalization artifacts:** inspect target/source tissue coverage and finite
  output. Near-constant or blank tiles can make stain estimates degenerate.
  HED channel scaling alone is not a validated RGB stain normalization method.
- **Across-scale alignment:** the same random seed at different levels does
  not align coordinates. Reuse explicit level-0 boxes/centers instead.

## References and verification scope

- [Core API map](#resource-3d90ddd5ca1f5ddc)
- [Slides, pyramid levels, MPP and sample data](#resource-584b842ad9e0bf3d)
- [Tissue masks, custom ROIs and annotation exclusion](#resource-47728bca4d9d9db8)
- [Tilers, scorers, reports and spatial alignment](#resource-d39255cb2573b205)
- [Filters and stain normalization](#resource-c19665682ddd10fa)
- [Visualization and report plots](#resource-00df5cf15abd2f31)
- [Complete workflows](#resource-0a354734bf54505a)

The review checked the published 0.7.0 source because the current Read the Docs
pages still display 0.6.0 and omit the 0.7.0 mask-resolution change.
Local tests exercise the documented recipes on synthetic images and the bundled
small SVS with native OpenSlide. Large WSI cohorts, remote sample downloads and
optional exact-MPP backends remain illustrative, not end-to-end validated.


## Runtime notes

### Environment and dependencies

Requires Python 3.8–3.11 and histolab 0.7.0 on Linux or macOS, plus native OpenSlide. Python 3.10 avoids scikit-image 0.19 source builds on macOS ARM. Optional pooch downloads samples; matplotlib plots results; large-image plus a tile source enables MPP extraction.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "0.7.0"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/core_capabilities.md`](#resource-3d90ddd5ca1f5ddc)
- [`references/filters_preprocessing.md`](#resource-c19665682ddd10fa)
- [`references/slide_management.md`](#resource-584b842ad9e0bf3d)
- [`references/tile_extraction.md`](#resource-d39255cb2573b205)
- [`references/tissue_masks.md`](#resource-47728bca4d9d9db8)
- [`references/typical_workflows.md`](#resource-0a354734bf54505a)
- [`references/visualization.md`](#resource-00df5cf15abd2f31)

<a id="resource-3d90ddd5ca1f5ddc"></a>

### `references/core_capabilities.md`

<!-- embedded-resource: {"path":"references/core_capabilities.md","encoding":"utf-8","bytes":1824,"sha256":"4fe619353f18b777bdf06802c47d6dfcd986dc0c2c9897110b343e77b378b61c"} -->
````markdown
# Histolab core API map

The skill targets published Histolab 0.7.0. Read the per-topic reference for
executable examples and scientific limitations; placeholder WSI paths require
user data. Upstream [API index](https://histolab.readthedocs.io/en/latest/py-modindex.html)
currently labels itself 0.6.0, so use the linked 0.7.0 source for release-specific
behavior.

| Capability | Public API | Key contract |
| --- | --- | --- |
| Slide inspection | `histolab.slide.Slide` | `levels` is a list; `level_dimensions(level)` is a method |
| Tissue detection | `histolab.masks.TissueMask`, `BiggestTissueBoxMask`, `BinaryMask` | Boolean mask; custom filters are positional |
| Tiling | `histolab.tiler.RandomTiler`, `GridTiler`, `ScoreTiler` | Mask passed to methods; preview returns Pillow image |
| Ranking | `histolab.scorer.NucleiScorer`, `CellularityScorer` | Stain-derived area heuristics, not cell counts or diagnosis |
| Filters | `histolab.filters.image_filters.Compose` and filter classes | Preserve Pillow/NumPy type transitions |
| Normalization | `histolab.stain_normalizer.MacenkoStainNormalizer`, `ReinhardStainNormalizer` | `fit(target)` then `transform(source)` |
| Spatial provenance | `histolab.types.CoordinatePair`, `Tile.coords` | Four level-0 pixel coordinates |

The slide-management reference covers native OpenSlide, exact MPP backend
requirements and small versus remote sample data. The tissue-mask reference
provides ROI conversion and pen-mask examples. The tile-extraction reference
covers strategy choice, CSV schema and concentric multi-resolution patches.
The filters reference covers type-correct compositions and stain normalization.
The visualization reference provides aligned mask overlays, mosaics and score
plots. The typical-workflows reference combines these APIs into extraction runs.

````

<a id="resource-c19665682ddd10fa"></a>

### `references/filters_preprocessing.md`

<!-- embedded-resource: {"path":"references/filters_preprocessing.md","encoding":"utf-8","bytes":7632,"sha256":"69a8a29ad4a3a7f7cef339829d2537128a01bc8b0d38a7e86bed17de067a78c0"} -->
````markdown
# Filters and preprocessing (Histolab 0.7.0)

Sources: [image filters](https://github.com/histolab/histolab/blob/v0.7.0/histolab/filters/image_filters.py),
[morphology](https://github.com/histolab/histolab/blob/v0.7.0/histolab/filters/morphological_filters.py),
[Tile](https://github.com/histolab/histolab/blob/v0.7.0/histolab/tile.py), and
[stain normalizers](https://github.com/histolab/histolab/blob/v0.7.0/histolab/stain_normalizer.py).

## Types matter

Import `Compose` from **`histolab.filters.image_filters`**, not
`histolab.filters.compositions`. The latter provides `FiltersComposition`, an
internal/default-pipeline dispatcher. `Compose` applies a list of callables in
sequence; it does not adapt incompatible return/input types automatically.

| Filter | Output | Practical use |
| --- | --- | --- |
| `RgbToGrayscale()` | Pillow L image | Input to intensity thresholds |
| `RgbToHsv()`, `RgbToHed()` | Floating NumPy array | Color or stain analysis; not RGB display data |
| `HematoxylinChannel()`, `EosinChannel()`, `DABChannel()` | Pillow RGB image | Visualized stain channel |
| `OtsuThreshold()` | Boolean array, darker pixels by default | Binary foreground mask |
| `LocalOtsuThreshold(disk_size=3)` | Pillow local threshold map | Compare grayscale intensities to thresholds explicitly |
| `StretchContrast()`, `HistogramEqualization()`, `AdaptiveEqualization()` | Pillow image | Contrast visualization, not stain calibration |
| `Invert()` | Pillow image | Intensity inversion |
| `BinaryDilation`, `BinaryErosion`, `BinaryOpening`, `BinaryClosing` | Boolean array | Mask morphology; `disk_size` in input mask pixels |
| `RemoveSmallObjects`, `RemoveSmallHoles` | Boolean array | Area threshold in mask pixels |

Histolab 0.7.0 has no `AdaptiveThreshold` class. `LocalOtsuThreshold` is not
adaptive mean thresholding with `block_size`/`offset`. Its implementation returns
the local threshold values, despite docstrings suggesting a binary mask:

<!-- recipe: local-otsu -->
```python
import numpy as np
from histolab.filters.image_filters import RgbToGrayscale, LocalOtsuThreshold

def local_dark_mask(rgb_image):
    gray = RgbToGrayscale()(rgb_image)
    thresholds = LocalOtsuThreshold(disk_size=3)(gray)
    return np.asarray(gray) < np.asarray(thresholds)
```

## Tissue pipeline

<!-- recipe: filter-pipeline -->
```python
from histolab.filters.image_filters import Compose, RgbToGrayscale, OtsuThreshold
from histolab.filters.morphological_filters import (
    BinaryDilation, RemoveSmallHoles, RemoveSmallObjects,
)
from histolab.masks import TissueMask

tissue_filters = [
    RgbToGrayscale(), OtsuThreshold(), BinaryDilation(disk_size=2),
    RemoveSmallHoles(area_threshold=100),
    RemoveSmallObjects(min_size=64, avoid_overmask=False),
]
tissue_detection = Compose(tissue_filters)
custom_mask = TissueMask(*tissue_filters)
```

Apply `tissue_detection(rgb_image)` to a Pillow RGB image. These thresholds are
illustrative, not universal. Larger removal thresholds discard all components
below the size cutoff, including small real tissue, not just artifacts.
`RemoveSmallObjects` uses `min_size`; `RemoveSmallHoles` uses `area_threshold`.
With `avoid_overmask=True` (the default), `RemoveSmallObjects` can recursively
reduce its cutoff; disable that behavior for a fixed-size rule.

## Lambda filters and stain channels

<!-- recipe: lambda-filters -->
```python
import numpy as np
from PIL import Image
from histolab.filters.image_filters import Lambda, Compose, HematoxylinChannel, RgbToGrayscale, HistogramEqualization

brightness_filter = Lambda(lambda image: Image.fromarray(
    np.clip(np.asarray(image, dtype=float) * 1.2, 0, 255).astype(np.uint8)
))
red_channel_filter = Lambda(lambda image: np.asarray(image)[:, :, 0])
nuclei_view = Compose([
    HematoxylinChannel(), RgbToGrayscale(), HistogramEqualization(),
])
```

Pillow images do not support NumPy-style slicing or multiplication; convert
explicitly. Do not pass an HED ndarray directly into a filter expecting Pillow.
An HED array needs the matching inverse color transformation to return to RGB.
Arbitrary per-channel means/stds without a fitted target, finite checks, and an
inverse transformation are not stain normalization.

The `BluePenFilter`, `GreenPenFilter` and `RedPenFilter` return RGB images with
detected ink pixels blacked out. Derive a Boolean exclusion mask by comparing
filtered and original pixels; see the tissue-mask reference. Simple color rules
can remove real stain, and blacked-out pixels are not restored tissue.

## Tile filtering

<!-- recipe: tile-filter -->
```python
from histolab.tile import Tile
from histolab.types import CoordinatePair
from histolab.filters.image_filters import Compose, RgbToGrayscale, StretchContrast

# pil_image is an existing Pillow RGB tile at level 0.
width, height = pil_image.size
tile = Tile(pil_image, CoordinatePair(0, 0, width, height), level=0)
processed_tile = tile.apply_filters(Compose([RgbToGrayscale(), StretchContrast()]))
assert processed_tile.coords == tile.coords
```

`apply_filters` returns a new Tile and preserves coordinates/level. A binary
filter chain produces a mask image in the returned Tile, not a normalized RGB
tile. Do not replace model RGB inputs with masks accidentally.

## Stain normalization

Both normalizers fit a representative **target** image and transform source
images. Fit on training data only and preserve the target image/hash and method
parameters. This is tested with synthetic varying-color images; that verifies
API behavior, not stain fidelity on a real cohort.

<!-- recipe: normalize -->
```python
import numpy as np
from histolab.stain_normalizer import MacenkoStainNormalizer, ReinhardStainNormalizer

# target_image and source_image are Pillow RGB images with varied tissue colors.
normalized_images = {}
for normalizer_class in (MacenkoStainNormalizer, ReinhardStainNormalizer):
    normalizer = normalizer_class()
    normalizer.fit(target_image.convert("RGB"))
    normalized = normalizer.transform(source_image.convert("RGB"))
    pixels = np.asarray(normalized)
    if normalized.size != source_image.size or not np.isfinite(pixels).all():
        raise ValueError("Normalization produced an invalid image")
    normalized_images[normalizer_class.__name__] = normalized
```

Check meaningful tissue coverage and color variation before fitting. Blank or
nearly constant channels can cause singular stain estimates or zero variance.
Finite uint8 output alone does not detect clipped or implausible color transfer;
visually inspect the result and compare downstream performance. Macenko is an
H&E-oriented stain-matrix method; validate any other staining protocol separately.
Keep original tiles. Contrast equalization and normalization can alter quantitative
intensity measurements and should not be applied blindly to biomarker analysis.

## Tissue percentage QC

<!-- recipe: coverage -->
```python
import numpy as np
from histolab.filters.image_filters import Compose, RgbToGrayscale, OtsuThreshold

def tissue_coverage(image):
    mask = Compose([RgbToGrayscale(), OtsuThreshold()])(image)
    return float(np.count_nonzero(mask) / mask.size * 100)
```

This is a simple Otsu dark-pixel fraction. It differs from `Tile.tissue_ratio`
and `has_enough_tissue`, which use the tile mask pipeline and additional tissue
checks. Record the definition with the number; do not interchange these metrics.

For local contrast experiments and interactive sliders, keep display-only
transforms separate from extraction and record parameter choices. The optional
OpenCV blur recipe appears in the tile-extraction reference.

````

<a id="resource-584b842ad9e0bf3d"></a>

### `references/slide_management.md`

<!-- embedded-resource: {"path":"references/slide_management.md","encoding":"utf-8","bytes":6169,"sha256":"ca00855c4d5f07ea4800d846c2f0e7479b8500e8e6e355c81e527ac5e736ed9b"} -->
````markdown
# Slide management (Histolab 0.7.0)

Examples using `slide.svs` are illustrative until a real slide is supplied.
The API operations below are also exercised on tiny local fixtures in the skill
suite. Source: [0.7.0 Slide implementation](https://github.com/histolab/histolab/blob/v0.7.0/histolab/slide.py).

## Load and inspect

```python
from pathlib import Path
from histolab.slide import Slide

output = Path("output/inspection")
output.mkdir(parents=True, exist_ok=True)
slide = Slide("slide.svs", processed_path=output)
print(slide.name, slide.dimensions)
print("Available levels:", slide.levels)
print("Number of levels:", len(slide.levels))
for level in slide.levels:
    print(level, slide.level_dimensions(level))
slide.thumbnail.save(output / "thumbnail.png")
slide.scaled_image(scale_factor=32).save(output / "downsampled.png")
```

`slide.levels` is a list such as `[0, 1, 2]`, not a count.
`slide.level_dimensions(level)` is a method, not an indexable tuple.
Histolab has no public `slide.level_downsamples` attribute. To read the actual
backend factors, use the documented OpenSlide API with a separate managed handle:

```python
import openslide

with openslide.open_slide("slide.svs") as wsi:
    downsamples = tuple(wsi.level_downsamples)
    print(wsi.level_dimensions, downsamples)
```

`openslide.open_slide` may fall back to a Pillow `ImageSlide` for ordinary raster
files. Those are useful for software tests but have no scanner MPP calibration.
Histolab `Slide` does not expose a public close/context-manager API in 0.7.0;
avoid keeping a whole cohort of lazy open slides alive simultaneously.

## Physical scale and metadata

`slide.properties` exposes OpenSlide metadata. Check `openslide.mpp-x` and
`openslide.mpp-y` independently; values are strings and can be missing.
`slide.base_mpp` is micrometers per pixel, **not** optical objective power. It
uses the X resolution and some vendor fallbacks, and raises when calibration
cannot be inferred. Do not assume that this scalar proves isotropic pixels.

For a level with downsample `d`, a `(w, h)` tile covers approximately
`(w * d * mpp_x, h * d * mpp_y)` micrometers. Record native metadata,
actual downsample, output size and any resampling. Missing or inconsistent MPP
requires review; a level number or "20x" filename cannot supply calibration.

`mpp` takes precedence over `level` in extraction. Exact-MPP reads use
`large_image`, even though level reads always use OpenSlide. Install the
[`large-image` package and a matching tile source](https://girder.github.io/large_image/)
(e.g. `large-image-source-openslide`) into a compatible isolated environment and
construct `Slide(..., use_largeimage=True)`. This optional path is source-verified
only here; its current dependency stack was not installed or executed.
Do not install every backend merely to access one slide format. Histolab 0.7.0
mutates internal tile dimensions and grid overlap during MPP extraction;
construct a fresh tiler per run and do not assume an MPP preview before extraction
matches saved coordinates. Check output geometry against saved bounds.

```python
# Illustrative: requires the optional large_image backend and calibrated metadata.
from histolab.slide import Slide
from histolab.tiler import GridTiler
from histolab.masks import TissueMask

slide = Slide("slide.svs", processed_path="output/mpp", use_largeimage=True)
tiler = GridTiler(tile_size=(256, 256), mpp=0.5, check_tissue=True)
tiler.extract(slide, extraction_mask=TissueMask())
```

## Explicit coordinate extraction

`CoordinatePair` contains `(x_ul, y_ul, x_br, y_br)` **in level-0 pixels**.
`tile_size` is the output width/height at the requested level. Never pass a
2-tuple in place of a bounding box.

```python
from histolab.types import CoordinatePair

# A 256 x 256 level-0 patch (must lie inside this slide).
coords = CoordinatePair(100, 200, 356, 456)
tile = slide.extract_tile(coords=coords, tile_size=(256, 256), level=0)
assert tile.image.size == (256, 256)
print(tile.coords, tile.level)
```

For coarser levels, expand the level-0 box by the actual downsample. The level
path reads `tile_size` starting from the upper-left point; it does not crop to
an arbitrarily supplied lower-right corner. Keep the box consistent with the
size and level so provenance and previews describe the pixels actually read.

## Sample data

The [data API](https://histolab.readthedocs.io/en/latest/api/data.html) returns
`(openslide_handle, local_path)`, not just an image. Close that handle when only
the path is needed. This tiny SVS is bundled with the distribution:

```python
from histolab.data import cmu_small_region
from histolab.slide import Slide

sample_handle, sample_path = cmu_small_region()
sample_handle.close()
slide = Slide(sample_path, processed_path="output/sample")
```

Other examples include `prostate_tissue`, `ovarian_tissue`, `breast_tissue`,
`heart_tissue`, and **`ihc_kidney`** (there is no `kidney_tissue`). Prostate,
ovarian and breast samples use public TCGA/GDC downloads; heart uses the
OpenSlide test repository; kidney is an IHC image from IDR. They are not all
TCGA or H&E data. `pooch` fetches and checks hashes against the release registry.
Review download sizes before invoking these functions; no large remote samples
were fetched in this review. Legacy remote URLs can move independently of the
release; preserve provenance and never silently substitute a different slide.
At this review, GDC metadata confirmed the three listed TCGA files as open and
released, and a header-only heart-file probe redirected to HTTPS successfully.
The IDR kidney download URL entered a redirect loop; `ihc_kidney()` was therefore
not verified usable. Obtain a provenance-matched local image if that helper fails.
These metadata/header probes do not verify complete download bytes or hashes.

See the [release data source](https://github.com/histolab/histolab/blob/v0.7.0/histolab/data/__init__.py)
and [URL/hash registry](https://github.com/histolab/histolab/blob/v0.7.0/histolab/data/_registry.py)
for the actual sample mappings. Histolab core processing has no remote service,
authentication, pagination or REST request body.

````

<a id="resource-d39255cb2573b205"></a>

### `references/tile_extraction.md`

<!-- embedded-resource: {"path":"references/tile_extraction.md","encoding":"utf-8","bytes":7726,"sha256":"2ccc97eb7e41aa5c2cf2f3c2e6de37b82279bc653df707d411fc4569159df656"} -->
````markdown
# Tile extraction (Histolab 0.7.0)

Source: [release tiler code](https://github.com/histolab/histolab/blob/v0.7.0/histolab/tiler.py)
and [scorers](https://github.com/histolab/histolab/blob/v0.7.0/histolab/scorer.py).
Examples with `slide` assume a loaded `Slide` and a dedicated output directory.

## Parameters and strategy

All tilers accept `tile_size=(width, height)`, `level=0`, `check_tissue=True`,
`tissue_percent=80.0`, `prefix=""`, `suffix=".png"`, and optional `mpp=None`.
`mpp` overrides `level` and needs the optional backend described in slide
management. `tile_size` is required. `extraction_mask` belongs to the
`extract` and `locate_tiles` methods, not any constructor.

| Class | Additional constructor parameters | Behavior |
| --- | --- | --- |
| `RandomTiler` | Required `n_tiles`; `seed=7`, `max_iter=10000` | Up to requested count, stopping at attempt limit |
| `GridTiler` | `pixel_overlap=0` | Grid candidates within mask, then tissue checks |
| `ScoreTiler` | Required `scorer`; `n_tiles=0`, `pixel_overlap=0` | Ranks eligible grid candidates and saves top count; 0 saves all |

`max_iter >= n_tiles` is required. Seeds make same-slide, same-configuration
sampling reproducible; random tiles can overlap and are not independent samples.
Grid stride is `(width - overlap, height - overlap)` at output resolution. Keep
positive overlap below both dimensions to avoid invalid/zero strides. A negative
value adds a gap. Mask boundaries, partial tiles and tissue checks can leave
uncovered tissue even with zero overlap.

<!-- recipe: tilers -->
```python
from histolab.tiler import RandomTiler, GridTiler, ScoreTiler
from histolab.scorer import NucleiScorer
from histolab.masks import TissueMask

mask = TissueMask()
random_tiler = RandomTiler(
    tile_size=(256, 256), n_tiles=20, level=0, seed=42,
    check_tissue=True, tissue_percent=80.0, prefix="random_",
)
grid_tiler = GridTiler(
    tile_size=(256, 256), level=0, pixel_overlap=0,
    check_tissue=True, tissue_percent=80.0, prefix="grid_",
)
score_tiler = ScoreTiler(
    tile_size=(256, 256), scorer=NucleiScorer(), n_tiles=10,
    level=0, check_tissue=True, prefix="score_",
)
```

Choose one and extract into a fresh directory. Existing filenames may be
overwritten on repeated extraction; keep run outputs distinct.

```python
preview = random_tiler.locate_tiles(slide, extraction_mask=mask)
preview.save("random_locations.png")
random_tiler.extract(slide, extraction_mask=mask, log_level="INFO")
```

`locate_tiles` returns a Pillow image and has **no `n_tiles` argument**. Use a
separately constructed smaller tiler for a small preview. Score previews still
score all candidates, and preview followed by extraction repeats this work.
Do not assume the `tiles` argument accepts bare Tile objects in 0.7.0: the
implementation indexes coordinate pairs from `(tile_or_score, coords)` entries,
despite the older API annotation. Use the normal automatic preview path unless
you have verified the release-specific structure.

## What the scores measure

- `NucleiScorer()` estimates an H&E nuclear **area fraction**, multiplied by
  `tanh(tissue_fraction)`, using hematoxylin extraction, Yen thresholding and
  morphology. It does not count nuclei, classify tumors or measure mitoses.
- `CellularityScorer(consider_tissue=True)` divides thresholded hematoxylin area
  by detected tissue area (or total tile area when False). A blank/degenerate
  tissue mask can produce non-finite values; artifacts can dominate either score.
- A custom scorer is any callable accepting a `Tile` and returning a finite
  numeric score. For example, variance emphasizes texture, not validated focus:

<!-- recipe: variance-scorer -->
```python
import numpy as np

class ColorVarianceScorer:
    def __call__(self, tile):
        rgb = np.asarray(tile.image.convert("RGB"), dtype=float)
        return float(rgb.var(axis=(0, 1)).sum())
```

Validate whether the chosen score selects scientifically relevant tissue.
Rare but informative low-scoring regions can disappear under top-k selection.
Lower `n_tiles` reduces saved output but not the full grid-scoring cost.

## CSV report contract

```python
score_tiler.extract(slide, extraction_mask=mask, report_path="tiles_report.csv")
```

The file contains only these columns:

```csv
filename,score,scaled_score
score_tile_0_level0_100-200-356-456.png,0.12,1.0
```

The row above illustrates schema and filename form, not a measured result.
The report describes saved tiles, not every candidate, and does not include
`tissue_percent`, separate coordinates, slide ID or MPP. Filename bounds are
level-0 coordinates in `{prefix}tile_{index}_level{level}_{x0}-{y0}-{x1}-{y1}{suffix}`.
When extracting by MPP, the filename's level is not sufficient resolution
provenance: store the requested MPP and resampling separately.

`scaled_score` is min-max scaling over the full candidate score set, which is
slide-specific and not a cross-slide probability. In 0.7.0 equal scores cause
undefined scaling (including a possible division error). Prefer raw scores;
inspect scores and catch/report failed extraction instead of fabricating zeros.
An empty eligible grid raises `RuntimeError`. Count saved files and report rows;
log counters are not a reliable substitute for output accounting.

## Aligned extraction across levels

The same seed at different levels does **not** produce aligned locations.
Persist explicit level-0 centers. The following function makes concentric
patches with the same output pixel size and different fields of view, given
actual backend downsample factors. It is tested with a small pyramid backend;
registration of real multilevel slides remains user data dependent.

<!-- recipe: concentric-tiles -->
```python
import math
from histolab.types import CoordinatePair

def concentric_tiles(slide, center, tile_size, downsamples, levels):
    width, height = slide.dimensions
    result = []
    for level in levels:
        if level not in slide.levels:
            raise ValueError("Unavailable slide level")
        scale = float(downsamples[level])
        if not math.isfinite(scale) or scale <= 0:
            raise ValueError("Downsample must be positive and finite")
        span_x = round(tile_size[0] * scale)
        span_y = round(tile_size[1] * scale)
        x0 = round(center[0] - span_x / 2)
        y0 = round(center[1] - span_y / 2)
        box = CoordinatePair(x0, y0, x0 + span_x, y0 + span_y)
        if not (0 <= box.x_ul < box.x_br <= width and 0 <= box.y_ul < box.y_br <= height):
            raise ValueError("Requested field of view extends beyond the slide")
        result.append(slide.extract_tile(box, tile_size=tile_size, level=level))
    return result
```

This preserves centers, not equal physical field of view. Equal field of view
requires adjusting output pixel dimensions or explicit resampling. Record any
rounding offset. For independent multilevel datasets, use distinct prefixes or
folders and verify that each level exists before extraction.

## Non-destructive blur QC

OpenCV is optional; this example is illustrative and not exercised by the
Histolab-only suite. Calibrate the threshold for stain, resolution and scanner;
variance of the Laplacian is not a universal clinical quality measure.

```python
from pathlib import Path
from PIL import Image
import cv2
import numpy as np

qc_rows = []
for path in sorted(Path("output/tiles").glob("*.png")):
    with Image.open(path) as image:
        gray = np.asarray(image.convert("L"))
    score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    qc_rows.append({"filename": path.name, "laplacian_variance": score})
# Save/review these scores; retain originals rather than deleting low-score tiles.
```

````

<a id="resource-47728bca4d9d9db8"></a>

### `references/tissue_masks.md`

<!-- embedded-resource: {"path":"references/tissue_masks.md","encoding":"utf-8","bytes":5815,"sha256":"86e6ae5bc9b0016da8d67cd09dfc03e0ef73de28da103976aca586494ad4081b"} -->
````markdown
# Tissue masks (Histolab 0.7.0)

Source: [0.7.0 masks](https://github.com/histolab/histolab/blob/v0.7.0/histolab/masks.py)
and [default compositions](https://github.com/histolab/histolab/blob/v0.7.0/histolab/filters/compositions.py).

## Choose a mask

- `TissueMask()` keeps the detected tissue across all sections.
- `BiggestTissueBoxMask()` selects the bounding box of the largest connected
  region. It is the tiler default, and the rectangle can include background.
- `BinaryMask` is the abstract base for custom masks. Implement `_mask(slide)`
  and return a two-dimensional Boolean array, not a grayscale image.

The slide default pipeline is grayscale, Otsu (darker pixels), dilation,
small-hole filling and small-object removal. Tile defaults differ: smaller
dilation and hole filling. Neither pipeline guarantees removal of folds,
bubbles, pen ink or all non-tissue artifacts. Review masks on varied stains.

## Custom filters are positional

<!-- recipe: custom-mask -->
```python
from histolab.masks import TissueMask
from histolab.filters.image_filters import RgbToGrayscale, OtsuThreshold
from histolab.filters.morphological_filters import (
    BinaryDilation, RemoveSmallHoles, RemoveSmallObjects,
)

mask_filters = [
    RgbToGrayscale(), OtsuThreshold(), BinaryDilation(disk_size=2),
    RemoveSmallHoles(area_threshold=100),
    RemoveSmallObjects(min_size=64, avoid_overmask=False),
]
custom_mask = TissueMask(*mask_filters)
```

`TissueMask(filters=...)` is invalid. A `Compose` object can also be supplied as
one positional callable. Area thresholds are **mask pixels**, not level-0 pixels
or square micrometers. `RemoveSmallObjects` normally retries with smaller
thresholds when the mask removes too much (`avoid_overmask=True`); disable that
behavior when a fixed threshold is scientifically required.

## Mask coordinate frame and display

In 0.7.0, slide masks use whichever has more pixels: `slide.thumbnail` or
`slide.scaled_image(scale_factor=32)`. Do not assume that a mask matches the
thumbnail size. This function reproduces the release's choice for custom masks:

<!-- recipe: mask-image -->
```python
def mask_image(slide):
    thumbnail = slide.thumbnail
    scaled = slide.scaled_image(scale_factor=32)
    return thumbnail if thumbnail.width * thumbnail.height > scaled.width * scaled.height else scaled
```

`slide.locate_mask(mask)` returns a Pillow preview; it does not open a window.
Save the returned image, or use `plt.imshow(...)` or notebook `display(...)`.
For exact categorical overlays, resize the Boolean mask with nearest-neighbor
interpolation; see the visualization reference.

## Level-0 rectangular ROI

This reusable class converts a level-0 box to the actual mask image grid.
Intersect it with a tissue mask when the rectangle alone includes background.
ROI examples must use the same slide orientation as the underlying pixels.

<!-- recipe: rectangular-mask -->
```python
import math
import numpy as np
from histolab.masks import BinaryMask, TissueMask
from histolab.types import CoordinatePair

class RectangularMask(BinaryMask):
    def __init__(self, bounds):
        self.bounds = bounds

    def _mask(self, slide):
        image = mask_image(slide)
        width, height = slide.dimensions
        x0, y0, x1, y1 = self.bounds
        if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
            raise ValueError("ROI must be a nonempty box within level-0 slide bounds")
        left = math.floor(x0 * image.width / width)
        top = math.floor(y0 * image.height / height)
        right = math.ceil(x1 * image.width / width)
        bottom = math.ceil(y1 * image.height / height)
        roi = np.zeros((image.height, image.width), dtype=bool)
        roi[top:bottom, left:right] = True
        return roi

roi_mask = RectangularMask(CoordinatePair(100, 200, 1000, 1200))
```

Rasterization can expand the ROI by a mask pixel at its boundary; retain original
level-0 bounds and validate saved tile coordinates if strict containment is
required. Histolab's grid mask test and tissue fraction test are separate gates.

## Exclude pen-colored pixels

Histolab's native pen filters return RGB images with detected ink pixels set to
black. Compare those images with the original to obtain an exclusion mask in
the same image frame:

<!-- recipe: pen-mask -->
```python
from histolab.masks import BinaryMask, TissueMask
from histolab.filters.image_filters import Compose, BluePenFilter, GreenPenFilter, RedPenFilter
import numpy as np

class AnnotationExclusionMask(BinaryMask):
    def _mask(self, slide):
        image = mask_image(slide)
        tissue = TissueMask()(slide)
        cleaned = Compose([BluePenFilter(), GreenPenFilter(), RedPenFilter()])(image)
        changed = np.any(np.asarray(cleaned) != np.asarray(image), axis=2)
        return tissue & ~changed
```

These color heuristics can reject valid blue/purple H&E tissue. They are an
illustrative starting point, not a validated annotation detector. A separately
supplied annotation polygon must be registered to level-0 coordinates and
rasterized to the same mask grid before Boolean combination. Excluding a few
mask pixels does not ensure that a saved tile has zero ink; inspect extracted
tiles or enforce a tile-level exclusion criterion as well.

## Use the same mask for preview and extraction

```python
from histolab.tiler import RandomTiler
from histolab.masks import TissueMask

mask = TissueMask()
tiler = RandomTiler(tile_size=(512, 512), n_tiles=100, level=0, seed=42)
preview = tiler.locate_tiles(slide, extraction_mask=mask)
preview.save("locations.png")
tiler.extract(slide, extraction_mask=mask)
```

Do not place `extraction_mask` in the tiler constructor. If extraction fails,
check for an empty mask and inspect the actual slide image before lowering QC.

````

<a id="resource-0a354734bf54505a"></a>

### `references/typical_workflows.md`

<!-- embedded-resource: {"path":"references/typical_workflows.md","encoding":"utf-8","bytes":4756,"sha256":"2cea51e844087bc215aa5c78de6317d19425ca8265cdd5929416a0c01f0f4660"} -->
````markdown
# Typical workflows (Histolab 0.7.0)

These recipes use local inputs and distinct output directories. They are tested
with a small bundled SVS and synthetic images; parameter choices still need
validation for the user's tissue, scanner and study. Paths below are illustrative.
Do not derive train/validation/test splits from tiles after extraction: assign
patients first and preserve the mapping throughout preparation.

## Random, grid and scored extraction

This shared function previews the exact extraction mask and configuration,
separates previews from tiles, and verifies output rather than trusting logs.

<!-- recipe: extract-run -->
```python
from pathlib import Path
from histolab.slide import Slide
from histolab.masks import TissueMask
from histolab.tiler import ScoreTiler

def extract_run(slide_path, output_dir, tiler, mask=None):
    if tiler.mpp is not None:
        raise ValueError("This helper supports level-based extraction only")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=False)
    tiles_dir = output_dir / "tiles"
    tiles_dir.mkdir()
    slide = Slide(slide_path, processed_path=tiles_dir)
    if tiler.level not in slide.levels:
        raise ValueError("Choose an available slide level")
    mask = TissueMask() if mask is None else mask
    slide.thumbnail.save(output_dir / "thumbnail.png")
    slide.locate_mask(mask).save(output_dir / "mask.png")
    tiler.locate_tiles(slide, extraction_mask=mask).save(output_dir / "locations.png")
    options = {"extraction_mask": mask}
    if isinstance(tiler, ScoreTiler):
        options["report_path"] = str(output_dir / "scores.csv")
    tiler.extract(slide, **options)
    paths = sorted(tiles_dir.glob(f"*{tiler.suffix}"))
    if not paths:
        raise RuntimeError("No tiles saved; inspect mask, size, level and tissue threshold")
    return paths
```

The fresh-directory requirement preserves earlier runs. Failed extraction may
leave a partial new directory; inspect it before retrying into another directory.
This helper targets **level-based extraction**; configure and validate optional
MPP backends separately.

```python
from histolab.tiler import RandomTiler, GridTiler, ScoreTiler
from histolab.scorer import NucleiScorer

# Choose one recipe; each processes its input slide independently.
random_tiles = extract_run("slide.svs", "output/random", RandomTiler(
    tile_size=(256, 256), n_tiles=20, level=0, seed=42,
    check_tissue=True, tissue_percent=80.0,
))
grid_tiles = extract_run("slide.svs", "output/grid", GridTiler(
    tile_size=(256, 256), level=0, pixel_overlap=0,
    check_tissue=True, tissue_percent=80.0,
))
scored_tiles = extract_run("slide.svs", "output/scored", ScoreTiler(
    tile_size=(256, 256), level=0, n_tiles=10, scorer=NucleiScorer(),
    check_tissue=True,
))
```

Use the score-report plot in the visualization reference on `scores.csv`.
NucleiScorer selects nuclear-stain-rich regions, not validated high-quality or
malignant tissue. ScoreTiler evaluates the whole eligible grid even for ten
output tiles and can fail for degenerate constant scores.

## Cohort processing

```python
from pathlib import Path
from histolab.tiler import RandomTiler

for slide_path in sorted(Path("slides").glob("*.svs")):
    tiler = RandomTiler(tile_size=(256, 256), n_tiles=20, level=0, seed=42)
    paths = extract_run(slide_path, Path("output/cohort") / slide_path.stem, tiler)
    print("[OK]", slide_path.name, len(paths))
```

Resolve duplicate slide stems in the input manifest before using them as keys.
For every run, store the source slide ID/hash, patient and split, software
versions, level/MPP metadata, output pixel size, mask/filter parameters,
tiler/scorer parameters, seed, expected/actual tile count and any QC rejection.
Across scanners, equal level numbers do not imply equal physical resolution.
This sequential example does not validate parallel access or cohort-scale memory.

## Custom detection

Construct `TissueMask(*mask_filters)` using the filters reference and pass that
same object as `mask=custom_mask` to `extract_run`. Larger morphology thresholds
may discard small real tissue; compare results before and after the change.
`BiggestTissueBoxMask()` can instead restrict extraction to a largest-region
rectangle, at the cost of excluding other sections.

## Optional normalization

After extracting and inspecting RGB tiles, fit a Macenko or Reinhard normalizer
on a representative training-only target. Transform each tile, save to a distinct
normalized directory with the same source tile identifier, and preserve original
tiles and target provenance. Do not fit on held-out patient tissue or normalize
quantitative IHC measurements without a validated assay-specific protocol.

````

<a id="resource-00df5cf15abd2f31"></a>

### `references/visualization.md`

<!-- embedded-resource: {"path":"references/visualization.md","encoding":"utf-8","bytes":6598,"sha256":"b5d07ffb9e88ab2d78536072800653da8f1167bf11afe6dc5bacec074e7168bc"} -->
````markdown
# Visualization (Histolab 0.7.0)

Matplotlib is optional for these recipes. Histolab's `locate_mask` and
`locate_tiles` return Pillow images; they do not draw into an existing Matplotlib
axes or display a window automatically. Source:
[Slide](https://github.com/histolab/histolab/blob/v0.7.0/histolab/slide.py) and
[Tiler](https://github.com/histolab/histolab/blob/v0.7.0/histolab/tiler.py).

## Save and display previews

```python
from pathlib import Path
import matplotlib.pyplot as plt
from histolab.masks import TissueMask
from histolab.tiler import RandomTiler

output = Path("output/previews")
output.mkdir(parents=True, exist_ok=True)
mask = TissueMask()
tiler = RandomTiler(tile_size=(256, 256), n_tiles=20, seed=42)
mask_preview = slide.locate_mask(mask)
tile_preview = tiler.locate_tiles(slide, extraction_mask=mask)
mask_preview.save(output / "mask.png")
tile_preview.save(output / "tiles.png")
fig, axes = plt.subplots(1, 2, figsize=(12, 6))
axes[0].imshow(mask_preview)
axes[1].imshow(tile_preview)
for ax in axes:
    ax.axis("off")
fig.savefig(output / "previews.png", dpi=150, bbox_inches="tight")
plt.close(fig)
```

Grid and score tilers have the same preview signature; no preview method accepts
`n_tiles`. Set the count in the RandomTiler/ScoreTiler constructor. ScoreTiler
previews rank the full eligible grid even when only a few boxes are shown.

## Correctly align mask overlays

The mask shape can exceed the thumbnail shape in 0.7.0. Resample labels with
nearest-neighbor interpolation and use the same image extent for both layers.

<!-- recipe: mask-overlay -->
```python
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from histolab.masks import TissueMask

def plot_mask_overlay(slide, mask=None):
    mask = TissueMask() if mask is None else mask
    thumbnail = slide.thumbnail
    raw_mask = mask(slide)
    resized = Image.fromarray(raw_mask.astype(np.uint8)).resize(
        thumbnail.size, Image.Resampling.NEAREST,
    )
    labels = np.asarray(resized, dtype=bool)
    fig, ax = plt.subplots()
    ax.imshow(thumbnail)
    ax.imshow(np.ma.masked_where(~labels, labels), cmap="Reds", alpha=0.35, vmin=0, vmax=1)
    ax.set_title("Detected tissue")
    ax.axis("off")
    return fig
```

For custom coordinate overlays, scale X and Y independently from level-0 slide
bounds to the displayed image. Use the actual saved coordinate box width and
height; a fixed 512-pixel box is wrong at other levels or resolutions.

## Tile mosaic (not a spatial reconstruction)

<!-- recipe: mosaic -->
```python
from pathlib import Path
from PIL import Image
import matplotlib.pyplot as plt

def create_tile_mosaic(tile_dir, grid_size=(4, 4), pattern="*.png"):
    rows, columns = grid_size
    if rows <= 0 or columns <= 0:
        raise ValueError("Mosaic dimensions must be positive")
    paths = sorted(Path(tile_dir).glob(pattern))[:rows * columns]
    fig, axes = plt.subplots(rows, columns, figsize=(3 * columns, 3 * rows), squeeze=False)
    for ax in axes.ravel():
        ax.axis("off")
    for ax, path in zip(axes.ravel(), paths):
        with Image.open(path) as tile_image:
            ax.imshow(tile_image.convert("RGB"))
        ax.set_title(path.stem, fontsize=7)
    fig.tight_layout()
    return fig
```

Use a tile filename pattern or a directory containing only tiles so previews
are not counted as samples. Sorted filename order is not slide spatial order.
The function also handles 1x1 grids, empty directories, and fewer files than cells.

## Tile mask visualization

```python
# tile is a Tile returned by slide.extract_tile(...).
import matplotlib.pyplot as plt

tile.calculate_tissue_mask()
fig, axes = plt.subplots(1, 2)
axes[0].imshow(tile.image)
axes[1].imshow(tile.tissue_mask, cmap="gray")
axes[1].set_title(f"Detected tissue: {tile.tissue_ratio:.1%}")
for ax in axes:
    ax.axis("off")
plt.close(fig)
```

Mask fraction is an algorithm-dependent area estimate, not histological cell
fraction. `Tile` construction needs a four-coordinate `CoordinatePair`, as in
the filters reference.

## Score plots and saved tile inspection

Only `filename`, `score` and `scaled_score` are supplied in ScoreTiler CSVs.
There is no `tissue_percent` or `tile_name` column. Use the raw score histogram;
normalized scores can be non-finite when candidate scores are constant and are
not comparable probabilities across slides.

<!-- recipe: score-plot -->
```python
import csv
import math
import matplotlib.pyplot as plt

def plot_score_report(report_path):
    with open(report_path, newline="") as stream:
        rows = list(csv.DictReader(stream))
    scores = [float(row["score"]) for row in rows]
    if not scores or not all(math.isfinite(value) for value in scores):
        raise ValueError("Report needs nonempty, finite raw scores")
    fig, ax = plt.subplots()
    ax.hist(scores, bins=min(20, len(scores)))
    ax.set_xlabel("Raw tile score")
    ax.set_ylabel("Saved tile count")
    return fig
```

To inspect extremes, sort these rows by `float(row["score"])` and open
`Path(slide.processed_path) / row["filename"]`. The report contains only saved
winners: its lowest row may still be high-ranked in the full candidate pool.
Calculate any tissue-coverage scatter data separately with a named algorithm.

## Slide comparisons, figures and PDF reports

For cohort QC, record each slide's mask fraction (`mask.mean() * 100`) alongside
stain, scanner, mask resolution and parameters; differing mask resolution can
change morphology and the resulting fraction. Do not hold all slides open at
once. A high DPI export improves labels but adds no WSI image detail to a small
thumbnail.

<!-- recipe: pdf-preview -->
```python
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

def save_preview_pdf(slide, mask, tiler, path):
    images = [
        ("Slide thumbnail", slide.thumbnail),
        ("Mask", slide.locate_mask(mask)),
        ("Tile positions", tiler.locate_tiles(slide, extraction_mask=mask)),
    ]
    with PdfPages(path) as pdf:
        for title, image in images:
            fig, ax = plt.subplots(figsize=(8, 8))
            ax.imshow(image)
            ax.set_title(title)
            ax.axis("off")
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)
```

This explicitly draws the returned preview on each axes before saving, avoiding
blank tile-location PDF pages. Notebook users may call `display(preview)`.
Optional widget UIs should rebuild a `Compose` chain from `image_filters` when
parameters change; they were not executed in this review.

````
