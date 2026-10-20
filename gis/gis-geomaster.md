---
name: gis-geomaster
description: "Supports geospatial research workflows for remote sensing, vector and raster GIS, spatial statistics, terrain and network analysis, and machine learning for Earth observation. Use when processing satellite imagery, aligning coordinate systems and raster grids, accessing STAC catalogs, analyzing geospatial time series, or implementing scientific GIS workflows in Python, R, Julia, JavaScript, C++, Java, Go, or Rust."
relations: "gis-analyst, gis-geoai-ml-engineer, gis-geopandas, gis-spatial-data-scientist, machine-learning-scikit-learn, physics-astropy, physics-uncertainty-and-units"
metadata:
  category: "gis"
  display-name: "GeoMaster"
  source-file: "gis/gis-geomaster.md"
  updated: "2026-10-20"
  color: "#1D4ED8"
  vibe: "Supports geospatial research workflows for remote sensing, vector and raster GIS, spatial statistics, terrain and network analysis, and machine learning for Earth observation."
---

# GeoMaster

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize gis-geomaster --output /tmp/gis-geomaster-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Geospatial analysis across vector/raster GIS, remote sensing, spatial ML, terrain,
networks, and scientific applications. Start with the relevant workflow, inspect
input provenance, and load only the reference needed for the task.

## Tested scope and installation

The local recipe suite targets GeoPandas 1.2.0, Rasterio 1.5.2, Shapely 2.1.2,
PyProj 3.8.0, Rioxarray 0.23.0, Xarray 2026.9.0, OSMnx 2.1.1 and
PySTAC Client 0.9.0. See [review and source ledger](#resource-00e67b048597c58b) for
execution limits. Examples requiring actual input files are templates; authenticated
Earth Engine/CDS/commercial services, desktop GIS and GPU training remain illustrative.

```bash
# In a dedicated environment; install only the workflow's optional dependencies.
uv venv --python 3.13
uv pip install geopandas==1.2.0 rasterio==1.5.2 shapely==2.1.2 pyproj==3.8.0
uv pip install rioxarray==0.23.0 xarray==2026.9.0 'dask[array]' scikit-learn==1.9.1
uv pip install pystac-client==0.9.0 planetary-computer==1.0.0 odc-stac
# For osgeo/native CLI or PDAL, use a separate conda-forge environment:
# conda create -n geo-native -c conda-forge python=3.13 gdal pdal python-pdal
```

Install TorchGeo/PyTorch, RSGISLib, Py6S/6S, ArcPy, QGIS or other specialist
runtimes separately when required. A Rasterio wheel includes its own GDAL library;
it does not install `osgeo` or the GDAL command-line programs.

## Workflow

1. Record product/collection ID, acquisition time, processing baseline, license,
   band names, scale/offset, QA meaning, horizontal/vertical CRS and units.
2. Verify CRS from authoritative metadata. `set_crs` labels coordinates;
   `to_crs` transforms them. Never infer an unknown CRS from plausible bounds.
3. Align extent, affine transform, dimensions, pixel registration and resolution.
   Reproject categorical masks with nearest-neighbor resampling; choose an appropriate
   resampler for continuous data. Matching array shape alone does not prove alignment.
4. Preserve nodata, clouds, shadows and saturation masks. Convert unsigned integers
   to floating point before differences; apply the provider's radiometric transform once.
5. Run the analysis at a defensible support/resolution. Keep training labels and
   validation blocks separate. Terrain elevation and horizontal units must agree.
6. Export CRS, transform, valid-data mask, units, model settings and provenance.
   Check numeric expectations on a small known fixture before scaling up.

## Local raster recipes

Import the bundled [raster helper](#resource-1033e659e4ec7541) from its directory
(add that directory to `PYTHONPATH` or run from it). It implements small in-memory
recipes; use windows/Dask for larger data. Writers require a new output path. It does not infer band identities or masks.

### NDVI

```python
from raster_workflows import write_ndvi

# This example assumes a VERIFIED four-band B02/B03/B04/B08 stack whose mask
# already excludes clouds/shadows, and harmonized DN reflectance = DN * 0.0001.
write_ndvi('s2_masked_stack.tif', 'ndvi.tif', red_band=3, nir_band=4,
           scale=0.0001, offset=0.0)
```

Do not use those indices or calibration for an arbitrary `sentinel2.tif`.
SAFE products and STAC assets are often separate single-band rasters. Additive
radiometric offsets affect even NDVI. EVI/SAVI require physical reflectance.
`normalized_difference` keeps undefined ratios and invalid cells as NaN, not zero.

### Terrain

```python
import rasterio
from raster_workflows import terrain_metrics

with rasterio.open('dem_metres.tif') as src:
    slope_deg, aspect_deg, shade = terrain_metrics(
        src.read(1, masked=True), src.transform, src.crs)
```

The helper requires a north-up projected metric grid and elevations in metres.
Aspect points downslope clockwise from north; it is undefined for flat cells.
Slope is resolution-aware; nodata contaminating a derivative stencil stays invalid.
Hillshade is an illumination visualization, not hydrological flow or exposure risk.

### Classification

```python
import geopandas as gpd
from raster_workflows import classify_imagery

training = gpd.read_file('training.gpkg')  # polygons with class_id in 1..65534
model = classify_imagery('masked_features.tif', training, 'classified.tif')
```

The helper checks CRS, geometry, labels, valid training pixels and overlapping
labels, then preserves nodata in a uint16 output. It fits a small demonstration
model; it does not measure accuracy. Use spatial/temporal holdouts at the field,
scene or regional level before reporting predictive performance. See
[machine learning](#resource-b8fb1d51b22a0e0c).

## Vector analysis

```python
import geopandas as gpd

zones = gpd.read_file('zones.geojson')
points = gpd.read_file('points.geojson')
if zones.crs is None or points.crs is None:
    raise ValueError('Resolve missing CRS before analysis')
points = points.to_crs(zones.crs)
joined = gpd.sjoin(points, zones, how='inner', predicate='within')
stats = joined.groupby('zone_id')['value'].agg(['count', 'mean', 'std'])

# Local data only: verify the estimated CRS area of use before accepting it.
metric = zones.to_crs(zones.estimate_utm_crs())
metric['area_m2'] = metric.area
buffers = metric.geometry.buffer(1000).to_crs(zones.crs)
```

`within` excludes boundary points; overlapping zones can duplicate observations.
Choose and document a boundary/overlap policy. A projected CRS need not use metres
or preserve area. UTM suits local regions, not every national, polar or global task.

## Cloud catalogs and Earth Engine

[Data sources](#resource-b5ca706a2828e45e) documents current STAC, CDSE, CDS,
Overpass and geocoding contracts. Discovery is separate from downloading pixels.

```python
from pystac_client import Client
import planetary_computer

catalog = Client.open('https://planetarycomputer.microsoft.com/api/stac/v1',
                      modifier=planetary_computer.sign_inplace)
search = catalog.search(collections=['sentinel-2-l2a'],
                        bbox=[-122.5, 37.7, -122.3, 37.9],
                        datetime='2023-06-01/2023-06-30',
                        query={'eo:cloud_cover': {'lt': 20}}, max_items=5)
items = list(search.items())
if not items:
    raise ValueError('No matching scenes')
# Save item IDs/properties; inspect asset keys, scale/offset and QA before load.
```

`limit` controls page size; `max_items` bounds total traversal. Planetary Computer
signing returns expiring SAS asset URLs; use unsigned IDs/metadata for durable
provenance and sign near the time of access. Earth Engine requires prior
`ee.Authenticate()` and `ee.Initialize(project='your-registered-project')`.
Cloud filters at scene level do not replace per-pixel masks. The
[remote-sensing reference](#resource-d4c50f0d205b65f7) includes SCL masking and
region summaries with an explicit exclusive date end.

## Networks

```python
import osmnx as ox
import networkx as nx
G = ox.graph_from_place('Portland, Maine, USA', network_type='drive')
G = ox.routing.add_edge_speeds(G)
G = ox.routing.add_edge_travel_times(G)
origin = ox.distance.nearest_nodes(G, -70.26, 43.66)
destination = ox.distance.nearest_nodes(G, -70.27, 43.67)
route = nx.shortest_path(G, origin, destination, weight='travel_time')
```

This makes public Nominatim/Overpass requests. Handle no-route results and inspect
imputed speeds; these estimate free-flow time, not observed traffic. Use graph CRS
for nearest-node coordinates and distinguish travel-time seconds from metres.

## Efficient storage

```python
import rioxarray
from rasterio.shutil import copy as rio_copy
from rio_cogeo.cogeo import cog_validate

cube = rioxarray.open_rasterio('large.tif', masked=True,
                             chunks={'band': 1, 'x': 1024, 'y': 1024})
# Compute bounded windows or reductions; do not force the entire cube into memory.
rio_copy('input.tif', 'output_cog.tif', driver='COG', compress='DEFLATE')
valid, errors, warnings = cog_validate('output_cog.tif')
if not valid:
    raise ValueError(errors)
```

Tiling/compression alone does not establish COG layout. Preserve or regenerate
appropriate overviews at COG creation; do not mutate the result in place.

## References

- [Coordinate systems](#resource-c0a7d9d0422724ab): authority, axis order, projections
- [Core libraries](#resource-e6be24469c40525d): GDAL, Rasterio, Fiona, Shapely, PyProj, GeoPandas
- [Remote sensing](#resource-d4c50f0d205b65f7): optical, SAR, hyperspectral, QA and calibration
- [Machine learning](#resource-b8fb1d51b22a0e0c): spatial holdouts, RF/SVM, neural models, XAI
- [GIS software](#resource-a0c41eec379b7abd): QGIS, ArcGIS, GRASS, SAGA
- [Scientific domains](#resource-3e66f75f284c34d2): marine, atmosphere, hydrology, agriculture, forestry
- [Advanced GIS](#resource-589c1b84b0e79850): 3D, trajectories, topology, networks
- [Big data](#resource-d2ecbacb52f8747a): Dask, cloud access, GPU, COG, GeoParquet, Zarr
- [Industry applications](#resource-1754b7be2fa4dd56): urban, hazards, utilities, transportation
- [Specialized topics](#resource-acebbd57d661646b): geostatistics, optimization, privacy, provenance
- [Programming languages](#resource-ecd780232e22429d): R, Julia, JavaScript, C++, Java, Go, Rust
- [Data sources](#resource-b5ca706a2828e45e): catalog and API contracts
- [Troubleshooting](#resource-659ba13304b073f0): common failure modes
- [Code examples](#resource-410156ccfa35c34c): small corrected recipes
- [Review evidence](#resource-00e67b048597c58b): upstream sources and verification boundaries


## Runtime notes

### Environment and dependencies

Core examples require Python 3.12+ and GeoPandas, Rasterio, NumPy and PyProj. Optional workflows require their named packages, native GIS applications, GPU runtimes, or service credentials and network access.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`README.md`](#resource-b335630551682c19)
- [`references/advanced-gis.md`](#resource-589c1b84b0e79850)
- [`references/big-data.md`](#resource-d2ecbacb52f8747a)
- [`references/code-examples.md`](#resource-410156ccfa35c34c)
- [`references/coordinate-systems.md`](#resource-c0a7d9d0422724ab)
- [`references/core-libraries.md`](#resource-e6be24469c40525d)
- [`references/data-sources.md`](#resource-b5ca706a2828e45e)
- [`references/gis-software.md`](#resource-a0c41eec379b7abd)
- [`references/industry-applications.md`](#resource-1754b7be2fa4dd56)
- [`references/machine-learning.md`](#resource-b8fb1d51b22a0e0c)
- [`references/programming-languages.md`](#resource-ecd780232e22429d)
- [`references/remote-sensing.md`](#resource-d4c50f0d205b65f7)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/scientific-domains.md`](#resource-3e66f75f284c34d2)
- [`references/specialized-topics.md`](#resource-acebbd57d661646b)
- [`references/troubleshooting.md`](#resource-659ba13304b073f0)
- [`scripts/raster_workflows.py`](#resource-1033e659e4ec7541)

<a id="resource-b335630551682c19"></a>

### `README.md`

<!-- embedded-resource: {"path":"README.md","encoding":"utf-8","bytes":437,"sha256":"533417f2d4ba9b5b1e9fb0d543866d206028dd4e10e7c8e214c4de235fa07559"} -->
````markdown
# GeoMaster geospatial science skill

Workflows for GIS, Earth observation, spatial statistics, terrain, networks and
scientific applications. See [SKILL.md](SKILL.md) for installation, workflow,
checked raster helpers and the complete reference index.

The [review ledger](references/review.md) distinguishes executed local recipes from
service-, desktop-, GPU- and language-specific templates. Example counts are not a
coverage claim.

````

<a id="resource-589c1b84b0e79850"></a>

### `references/advanced-gis.md`

<!-- embedded-resource: {"path":"references/advanced-gis.md","encoding":"utf-8","bytes":7149,"sha256":"3e96895b000f7ba9eff6db3063e6d0b674fba6934f1f4cf861c599d0ec9c8dea"} -->
````markdown
# Advanced GIS: 3D, time, topology and networks

Local geometry/network contracts are covered by small synthetic tests. Native GDAL
viewshed and external trajectory datasets remain illustrative; see [review.md](review.md).

## 3D geometry and volume

Shapely stores Z but its geometric predicates, buffers and areas are planar: a point
buffer with a height tuple is not a 3D solid. Use a true 3D engine for volumetric
intersection. For Euclidean XYZ distance both horizontal/vertical coordinates must
share units and compatible datums. Polygon coordinates belong to exterior/interior
rings; `polygon.coords` is not implemented.

For DSM-minus-DEM volume, align CRS, affine, shape, pixel registration, vertical datum
and masks first. Convert to floating point before subtraction. A cell's planimetric
area is `abs(transform.a*transform.e - transform.b*transform.d)` in squared CRS units.
Sum valid positive height differences only if that is the defined estimand, and retain
negative differences for QA rather than silently hiding datum/registration errors.
Height bins must cover the intended range; report omitted/nodata area.

## Viewshed

Use the documented algorithm, not a ray sketch that compares each target to itself.
For a projected metric DEM and observer coordinates in that same CRS (illustrative):

```bash
gdal_viewshed -ox 500000 -oy 4200000 -oz 1.7 -tz 0 -md 5000 dem.tif viewshed.tif
```

GDAL's implementation requires projected coordinates for meaningful results and does
not specially handle input nodata. Resolve voids/extent beforehand. Observer and
target heights, Earth curvature/refraction and DSM versus bare-earth DEM change the
meaning; output visibility is conditional on those assumptions.
[GDAL viewshed](https://gdal.org/en/stable/programs/gdal_viewshed.html).

## Trajectories

```python
import movingpandas as mpd
import pandas as pd

# gdf is valid point data with known CRS, track_id and parsed timestamps.
collection = mpd.TrajectoryCollection(gdf, 'track_id', t='timestamp')
segments = mpd.ObservationGapSplitter(collection).split(gap=pd.Timedelta(hours=1))
smoothed = mpd.DouglasPeuckerGeneralizer(segments).generalize(tolerance=10)
stops = mpd.TrajectoryStopDetector(collection).get_stop_points(
    max_diameter=100, min_duration=pd.Timedelta(minutes=5))
moving = mpd.StopSplitter(collection).split(
    max_diameter=100, min_duration=pd.Timedelta(minutes=5), min_length=0)
for trajectory in segments:
    trajectory.add_speed(overwrite=True)
    print(trajectory.id, trajectory.get_length(), trajectory.get_duration())
```

Sort/check duplicate timestamps, timezones, sample gaps and implausible movement.
The splitter returns a trajectory collection, not a `(moving, stops)` pair.
Use metre-based projected coordinates for the tolerance shown and verify each API's
geographic-unit behavior. `get_speed()` is not a scalar trajectory mean; speed is a
per-observation attribute and a mean requires an explicit time/distance weighting.
[MovingPandas API](https://movingpandas.readthedocs.io/en/main/api/trajectorysplitter.html).

## Space-time bins and local statistics

Bin projected x/y and parsed time using a unit-consistent grid. Use lowercase hourly
frequency `h`; check timestamp gaps and empty spatial cells. The cube's row order
must match the spatial weight object. An illustrative per-time local statistic:

```python
import numpy as np
from libpysal.weights import KNN
from esda.getisord import G_Local

# coords are projected centroids, rows aligned with values; choose k scientifically.
w = KNN.from_array(coords, k=4)
local = G_Local(np.asarray(values, dtype=float), w, transform='B', star=True,
                permutations=999, seed=42, n_jobs=1, alternative='two-sided')
```

`G_Local` requires a weight object; `k=` is not a substitute. This example uses binary neighbour weights, includes self, and explicitly requests
two-sided permutation p-values. Adjust for multiplicity,
inspect islands/duplicates and check positive versus negative statistic direction.
Repeated independent Gi* tests are not ArcGIS Emerging Hot Spot Analysis, which
includes a specified space-time neighbourhood/trend classification.

## Planar topology

For an actual planar line network, node intersections before adding edges:

```python
from shapely import node, get_parts
from shapely.geometry import MultiLineString
import networkx as nx

def planar_graph(lines):
    # Single-part, valid LineStrings in one metric CRS; crossings truly connect.
    noded = node(MultiLineString(lines))
    graph = nx.MultiGraph()
    for line in get_parts(noded):
        coords = list(line.coords)
        graph.add_edge(coords[0], coords[-1], length=line.length, geometry=line)
    return graph
```

A road bridge crossing is not a planar junction; preserve grade/access attributes
when that topology matters. For polygon coverage, validate individual geometries,
interior overlap, and gaps relative to an explicit intended boundary. `touches` of a
polygon against the union of all others cannot diagnose gaps. Containment can be an
overlap even when `.overlaps()` is false. Shapely coverage validation can help, but
its gap-width rule and intended extent must be specified.

## Routing, service areas and facility location

Use OSMnx 2.x `ox.routing.add_edge_speeds` followed by `add_edge_travel_times`.
NetworkX shortest paths need nonnegative finite weights and a route-reachability
check; edge lengths are metres and travel times seconds. MultiDiGraph parallel
edges require retaining the selected edge identity for route geometry/cost totals.

Do not normalize each edge to [0,1] then silently claim a distance/time tradeoff:
subtracting a minimum per edge penalizes routes with different edge counts in an
arbitrary way. Define additive generalized costs with explicit unit conversion and
positive coefficients, then sensitivity-test the weights.

`nx.ego_graph(G, origin, radius=600, distance='travel_time')` gives reachable nodes
under the graph model. A hull over their geometry is only a display envelope, not
proof every enclosed location is reachable. Project before reporting hull area.
KMeans centres snapped to candidate sites can duplicate sites and do not solve the
p-median problem; see [specialized-topics.md](specialized-topics.md).

Sources: [Shapely node](https://shapely.readthedocs.io/en/stable/reference/shapely.node.html),
[PySAL G_Local](https://pysal.org/esda/generated/esda.G_Local.html),
[OSMnx](https://osmnx.readthedocs.io/en/stable/user-reference.html).

## Point clouds

LAS/LAZ interpretation requires point-format/version, CRS, XYZ scale/offset, vertical
datum, classification/return flags and acquisition provenance. Laspy reads the file
structure; use its scaled coordinates rather than raw integer XYZ for metric
calculations. PDAL pipelines need the native PDAL library and matching plugins.
Open3D0.20.0 has Python3.13 wheels, but geometry conversion alone does not preserve
LAS attributes/CRS automatically. Keep a separate metadata record, and validate point
count, bounds, units and flags through any conversion. No point-cloud binaries were
installed or processed in this review.

````

<a id="resource-d2ecbacb52f8747a"></a>

### `references/big-data.md`

<!-- embedded-resource: {"path":"references/big-data.md","encoding":"utf-8","bytes":7745,"sha256":"68e4f0d7f523c1b27518895d3e7a9634fce46e06c77948c553a7abcb5a386320"} -->
````markdown
# Big data and cloud geospatial computing

Core local array/storage recipes are tested. Remote clusters, cloud uploads and GPU
examples below are illustrative and require their own runtime/access. See [review.md](review.md).

## Dask-GeoPandas

```python
import dask_geopandas

points = dask_geopandas.read_file('points.gpkg', npartitions=5)
zones = dask_geopandas.read_file('zones.gpkg', npartitions=3)
if points.crs is None or zones.crs is None:
    raise ValueError('CRS must be known')
points = points.to_crs(zones.crs)
points = points.spatial_shuffle()
zones = zones.spatial_shuffle()
joined = points.sjoin(zones, how='inner', predicate='within')
result = joined.compute()
```

`spatial_shuffle` computes spatial partitioning; `set_index(calculate_spatial_partitions=True)`
is not that API. The current distributed spatial join supports inner joins. Its
result can multiply rows for overlapping zones. Perform area/buffer calculations only
after projecting to a justified metric CRS. Partition count alone is not a memory cap.

## Lazy rasters

Dask has no `array.from_rasterio`. Rioxarray constructs chunked arrays and manages file
access; do not close a Rasterio handle that deferred tasks still depend on.

```python
import rioxarray
import numpy as np

cube = rioxarray.open_rasterio('stack.tif', masked=True,
                             chunks={'band': 1, 'x': 1024, 'y': 1024})
# Caller has verified a common-grid four-band B02/B03/B04/B08 reflectance stack.
red, nir = cube.isel(band=2), cube.isel(band=3)
denominator = nir + red
ndvi = ((nir - red) / denominator).where(denominator != 0)
# Global reduction, not a different normalization for each chunk.
low, high = ndvi.min(skipna=True), ndvi.max(skipna=True)
normalized = ((ndvi - low) / (high - low)).where(high > low)
normalized.rio.to_raster('normalized.tif', dtype='float32')
cube.close()
```

Per-chunk min/max creates seams and changes the statistic with chunk layout. Focal
filters need a halo via `map_overlap` or equivalent. Cloud/nodata masks must be applied
before reductions. Clip early; `compute()` on the whole cube can exceed RAM.

Use `with Client(...)`/`with LocalCluster(...)` to close cluster resources. In scripts,
put process-based cluster creation under `if __name__ == '__main__':`. Do not serialize
open HDF5/GDAL handles into process workers; each task should open its own input.

## Cloud platforms

### Earth Engine

Use the SCL-mask template in [remote-sensing.md](remote-sensing.md). For a year,
`filterDate(f'{year}-01-01', f'{year+1}-01-01')` includes all days because the end is
exclusive. A valid-pixel mask goes to `updateMask(mask)`, not `updateMask(mask.Not())`.
Median mosaics are not guaranteed cloud-free and need QA/support inspection.
`ee.batch.Export.image.toDrive` requires image, region, scale/CRS and output settings;
starting the task writes to an external destination and may consume service quota.

### Planetary Computer / ODC

Search with a small bbox and `max_items`; use `list(search.items())`. `odc.stac.load`
accepts `chunks={'x': 1024, 'y': 1024}`, not `chunkx`/`chunky`. Supply the output bbox
as well as resolution to avoid loading full intersecting scenes. Inspect NAIP band
metadata rather than assuming a multi-band `image` asset becomes one scalar band.
Use a common `geobox` or `like=` when independent loads must align exactly. Calibration
and provider-specific asset names are described in the remote-sensing reference.

### S3 and Google Cloud Storage

Rasterio authentication sessions belong to `rasterio.Env`, not an `open(..., session=...)`
keyword. Prefer the environment's credential chain; do not embed keys.

```python
import rasterio
from rasterio.session import AWSSession

# Requires boto3 and existing authorized AWS credential configuration.
with rasterio.Env(AWSSession()):
    with rasterio.open('s3://your-bucket/path.tif') as src:
        subset = src.read(1, window=((0, 128), (0, 128)), masked=True)
```

GCS uses a `GSSession` and configured Google credentials in the same Env pattern.
`google.cloud.storage.Client().bucket(name).blob(key).upload_from_filename(path)`
performs an external upload; validate bucket/key/overwrite intent first. COG range
reads still incur requests/egress and may fail when SAS credentials expire mid-job.

## GPU paths (illustrative, not executed)

CuPy needs compatible GPU/CUDA software; transferring arrays can dominate small work.
Cast to floating point before subtraction and keep the same QA mask/denominator policy
as CPU processing. Do not normalize integer arrays in place.

cuSpatial's `point_in_polygon(points.geometry, polygons.geometry)` returns a boolean
point-by-polygon table, not a joined GeoDataFrame. For larger data use its documented
quadtree workflow. Both inputs need the same coordinate system; output indices require
explicit reconciliation. `join_polygon_points` is not the current documented API.

PyTorch datasets need `__len__`, `__getitem__`, aligned image/label grids and explicit
nodata label handling. Training batches require `optimizer.zero_grad(set_to_none=True)`.
Current AMP APIs are `torch.amp.GradScaler('cuda')` and
`torch.autocast(device_type='cuda')`; the older `torch.cuda.amp` namespace is deprecated.
Keep preprocessing, band order and normalization consistent across training/inference.
See [machine-learning.md](machine-learning.md) for spatial holdouts and tensor shapes.

## Storage

### COG

```python
from rasterio.shutil import copy as rio_copy
from rio_cogeo.cogeo import cog_validate
rio_copy('input.tif', 'output.tif', driver='COG', compress='DEFLATE',
         overview_resampling='NEAREST')  # categorical data; choose appropriately
valid, errors, warnings = cog_validate('output.tif')
assert valid, errors
```

The COG driver constructs the layout; tiled/compressed TIFF alone does not guarantee it.
Use average/bilinear only for suitable continuous data, nearest/mode for classes.
Create overviews as part of conversion. Updating the output afterward can break layout.

### Zarr / Xarray

```python
# ds is an Xarray Dataset with explicit chunks and spatial/time metadata.
ds.to_zarr('data.zarr', mode='w-', zarr_format=2, consolidated=True)
import xarray as xr
restored = xr.open_zarr('data.zarr', consolidated=True)
```

`w-` rejects an existing store; choose replacement explicitly. This selects v2 for
interoperability rather than depending on default format. Zarr 3 uses
`zarr.storage.LocalStore`, not the removed `DirectoryStore`. Verify dataset coordinates,
CRS conventions, chunk boundaries and dtype after round trip.

### GeoParquet

```python
gdf.to_parquet('data.parquet', index=False, compression='snappy',
               write_covering_bbox=True, schema_version='1.1.0')
subset = gpd.read_parquet('data.parquet', bbox=(xmin, ymin, xmax, ymax))
```

The bbox is in the file's CRS. `index=True` stores the pandas index; it does not create
a spatial index. Covering bbox enables spatial filtering; inspect metadata and client
support. Test I/O through the receiving system, especially for multiple geometries.

Sources: [Dask-GeoPandas spatial shuffle](https://dask-geopandas.readthedocs.io/en/stable/docs/reference/api/dask_geopandas.GeoDataFrame.spatial_shuffle.html),
[Rioxarray](https://corteva.github.io/rioxarray/stable/rioxarray.html),
[ODC](https://odc-stac.readthedocs.io/en/latest/_api/odc.stac.load.html),
[Rasterio cloud credentials](https://rasterio.readthedocs.io/en/stable/topics/switch.html),
[cuSpatial](https://docs.rapids.ai/api/cuspatial/stable/api_docs/spatial/),
[PyTorch AMP](https://docs.pytorch.org/docs/stable/amp.html),
[COG](https://gdal.org/en/stable/drivers/raster/cog.html),
[Xarray Zarr](https://docs.xarray.dev/en/stable/generated/xarray.Dataset.to_zarr.html).

````

<a id="resource-410156ccfa35c34c"></a>

### `references/code-examples.md`

<!-- embedded-resource: {"path":"references/code-examples.md","encoding":"utf-8","bytes":7071,"sha256":"158dc22b87f3ee5d717f84b34a8500dadf69f803cea97e1a5ce4db859ed9bf74"} -->
````markdown
# Small geospatial code recipes

Reviewed 2026-10-01. These focus on contracts that caused silent errors in earlier
examples. See [review.md](review.md) for tested versions. Data-dependent fragments
are illustrative; variables such as `gdf`, `polygon` and `zones` must be supplied.
The collection does not claim hundreds of executed examples.

## Coordinates, vector data and maps

```python
import geopandas as gpd
from pyproj import Geod

gdf = gpd.read_file('data.gpkg', layer='features')
if gdf.crs is None:
    raise ValueError('Source CRS is missing')
metric = gdf.to_crs(gdf.estimate_utm_crs())
metric['area_m2'] = metric.geometry.area
buffer_geometry = metric.buffer(1000)
# Keep a single active geometry when exporting to formats that require it.
buffer_gdf = metric.set_geometry(buffer_geometry)
buffer_gdf.to_file('buffers.gpkg', driver='GPKG')

# Geographic azimuth/distance: Geod returns forward azimuth, back azimuth, metres.
azimuth, back_azimuth, metres = Geod(ellps='WGS84').inv(-122.4, 37.7, -122.3, 37.8)
```

`geopy.distance.geodesic` returns distance but has no `initial_bearing` property.
Geopy coordinates are latitude,longitude; GeoJSON/PyProj with `always_xy` use longitude,latitude.
For a geographic BallTree use radians and `metric='haversine'`, then convert angular
distance using an explicit Earth-radius convention. Projected Euclidean k-NN needs
appropriate coordinate units and scaling.

Folium uses `Map(location=[latitude, longitude])` and `GeoJson(gdf.to_crs(4326))`.
Contextily uses `add_basemap(ax, crs=gdf.crs)` and a permitted tile provider. Pass
explicit data/position accessors to Pydeck; an unconfigured layer does not establish
that coordinates are displayed correctly. All web maps require attribution and
compliance with provider access/caching rules.

## Raster I/O and masks

```python
import rasterio
from rasterio.mask import mask

with rasterio.open('raster.tif') as src:
    # polygon must already be in src.crs
    clipped, transform = mask(src, [polygon], crop=True, filled=False)
    profile = src.profile.copy()
profile.update(height=clipped.shape[1], width=clipped.shape[2], transform=transform)
with rasterio.open('clipped.tif', 'w', **profile) as dst:
    dst.write(clipped, masked=True)
```

Do not read from a closed `src`. For resampling, update the affine alongside shape:

```python
from rasterio.enums import Resampling
from affine import Affine
with rasterio.open('raster.tif') as src:
    rows, cols = src.height * 2, src.width * 2
    data = src.read(out_shape=(src.count, rows, cols), masked=True,
                    resampling=Resampling.bilinear)
    transform = src.transform * Affine.scale(src.width / cols, src.height / rows)
```

Bilinear is suitable only for continuous quantities; categories need nearest/mode.
Doubling pixel count does not double actual resolving power. Reprojection needs both
source and destination CRS/transform plus a nodata/resampling policy.

## Spectral indices, classification and terrain

The bundled `raster_workflows.py` contains the maintained implementations; import it
from the skill's scripts directory. See the main skill for examples. It provides:

- `normalized_difference(a,b)`: floating-point subtraction, mask and zero-denominator handling;
- `spectral_indices(...)`: physical-reflectance NDVI/EVI/SAVI/NDWI/MNDWI/NBR/NDBI;
- `terrain_metrics(dem,transform,crs)`: physical gradients, downslope aspect, flat-cell policy;
- `write_ndvi(...)`: explicit bands/calibration, preserved raster georeferencing/nodata;
- `classify_imagery(...)`: known CRS, raster-aligned labels, valid pixels and uint16 class output.

Raster classification requires the raster's actual affine transform when rasterizing
training polygons; a default identity transform can yield wrong or empty training
samples. A Random Forest fitted to pixels has not measured spatial transfer accuracy.
Use blocked validation. Do not label a flat DEM threshold as flood-risk modeling.

## Interpolation and spatial statistics

```python
import numpy as np
from scipy.interpolate import griddata, NearestNDInterpolator, RBFInterpolator
from scipy.stats import gaussian_kde

# points: (n,2) projected coordinates; values: (n,)
linear = griddata(points, values, (xi, yi), method='linear')
nearest = NearestNDInterpolator(points, values)
rbf = RBFInterpolator(points, values, kernel='thin_plate_spline')

# KDE expects dimensions x observations, evaluation dimensions x locations.
grid_x, grid_y = np.mgrid[xmin:xmax:100j, ymin:ymax:100j]
kde = gaussian_kde(points.T)
density = kde(np.vstack([grid_x.ravel(), grid_y.ravel()])).reshape(grid_x.shape)
```

`griddata(method='linear')` is linear triangulation, not IDW.
`NearestNDInterpolator` is nearest neighbour, not natural neighbour.
KDE requires a defined bandwidth and sufficient nondegenerate observations; compare
boundary correction and sampling effort before interpreting density as risk.
For Moran's I, Geary's C and Gi*, align observation order with a chosen spatial weight
matrix. Kriging needs a defensible variogram and spatial holdouts; see
[specialized topics](specialized-topics.md).

## Image watershed versus catchment delineation

```python
from scipy.ndimage import label
from skimage.segmentation import watershed
markers, marker_count = label(local_minima)
segments = watershed(elevation, markers=markers, mask=valid_mask)
```

This is image segmentation. It does not implement hydrological catchment routing,
pour-point snapping or contributing area. `scipy.ndimage.watershed` is not this API.
For hydrology use the domain workflow and documented direction conventions.

## Tiles and network helpers

```python
import mercantile
# Geographic bbox west,south,east,north; zoom is a separate argument.
tiles = list(mercantile.tiles(-122.41, 37.70, -122.40, 37.71, zooms=12))
```

Enumerating tiles does not render/reproject raster pixels. A renderer must produce
each tile's correct Web Mercator bounds/resolution and nodata/alpha behavior. Public
OSM tiles are not a bulk/offline export service.

Use `ox.routing.shortest_path` or NetworkX shortest paths on an OSMnx graph, with
explicit weights/units and no-route handling. Metric reachability is not an edge-count
radius. See [advanced GIS](advanced-gis.md).

## Other languages

The maintained R, Julia, JavaScript, C++, Java, Go and Rust fragments are in
[programming-languages.md](programming-languages.md). In Turf,
`interpolate(points,cellSize,{property:'value',units:'kilometers'})` expects a
FeatureCollection of points with values, not a LineString.

Sources: [PyProj Geod](https://pyproj4.github.io/pyproj/stable/api/geod.html),
[Rasterio resampling](https://rasterio.readthedocs.io/en/stable/topics/resampling.html),
[SciPy interpolation](https://docs.scipy.org/doc/scipy/reference/interpolate.html),
[Scikit-image watershed](https://scikit-image.org/docs/stable/api/skimage.segmentation.html#skimage.segmentation.watershed),
[Mercantile](https://mercantile.readthedocs.io/en/latest/api/mercantile.html),
[Turf interpolation](https://turfjs.org/docs/api/interpolate).

````

<a id="resource-c0a7d9d0422724ab"></a>

### `references/coordinate-systems.md`

<!-- embedded-resource: {"path":"references/coordinate-systems.md","encoding":"utf-8","bytes":9497,"sha256":"926811c999d3974a499cf7050b76fdc792924373a3774fdf636f506d6f61a89e"} -->
````markdown
# Coordinate Reference Systems (CRS)

Coordinate-system reference, reviewed 2026-10-01 against PyProj/PROJ. Code with external data is illustrative. CRS names were checked against the installed PROJ database; a numerical round trip does not establish datum accuracy or grid availability.

## Table of Contents

1. [Fundamentals](#fundamentals)
2. [Common CRS Codes](#common-crs-codes)
3. [Projected vs Geographic](#projected-vs-geographic)
4. [UTM Zones](#utm-zones)
5. [Transformations](#transformations)
6. [Best Practices](#best-practices)

## Fundamentals

### What is a CRS?

A Coordinate Reference System defines how coordinates relate to positions on Earth:

- **Geographic CRS**: Uses angular latitude/longitude; usually degrees, but inspect axis units
- **Projected CRS**: Uses Cartesian coordinates (meters, feet)
- **Vertical CRS**: Defines height/depth (e.g., ellipsoidal heights)

### Components

1. **Datum**: Mathematical model of Earth's shape
   - WGS 84 (EPSG:4326) - Global GPS
   - NAD 83 (EPSG:4269) - North America
   - ETRS89 (EPSG:4258) - Europe

2. **Projection**: Transformation from curved to flat surface
   - Cylindrical (Mercator)
   - Conic (Lambert Conformal)
   - Azimuthal (Polar Stereographic)

3. **Units**: Degrees, meters, feet, etc.

## Common CRS Codes

### Geographic CRS (Lat/Lon)

| EPSG | Name | Area | Notes |
|------|------|------|-------|
| 4326 | WGS 84 | Global | GPS default, use for storage |
| 4269 | NAD83 | North America | USGS data, slightly different from WGS84 |
| 4258 | ETRS89 | Europe | European reference frame |
| 4283 | GDA94 | Australia | Australian datum |

### Projected CRS (Meters)

| EPSG | Name | Area | Distortion | Notes |
|------|------|------|------------|-------|
| 3857 | Web Mercator | Global (85°S-85°N) | High near poles | Web maps (Google, OSM) |
| 32601-32660 | UTM Zone N | 6° longitude zones | Check area of use | Metric calculations |
| 32701-32760 | UTM Zone S | 6° longitude zones | Check area of use | Southern hemisphere |
| 3395 | World Mercator | World | Increases toward poles | Conformal, not equal-area |
| 5070 | CONUS Albers | USA (conterminous) | Low | US national mapping |
| 2154 | Lambert-93 | France | Very low | French national projection |

### Regional Projections

**United States:**
- EPSG:5070 - NAD83 / Conus Albers
- EPSG:3338 - NAD83 / Alaska Albers
- ESRI:102003 - USA Contiguous Albers Equal Area
- EPSG:2227 - California Zone 3 (US Feet)

**Europe:**
- EPSG:3035 - Europe Equal Area 2001
- EPSG:3857 - Web Mercator (web mapping)
- EPSG:2154 - Lambert 93 (France)
- EPSG:25832-25836 - UTM zones (ETRS89)

**Other:**
- EPSG:3112 - GDA94 / Geoscience Australia Lambert (Australia)
- EPSG:2056 - CH1903+ / LV95 (Switzerland)
- EPSG:4326 - WGS 84 (global default)

## Projected vs Geographic

### When to Use Geographic (EPSG:4326)

✅ Storing data (databases, files)
✅ Global datasets
✅ Web APIs (GeoJSON, KML)
✅ Latitude/longitude queries
✅ GPS coordinates

```python
# Bad: Distance calculation in geographic CRS
# Assume gdf already has a verified geographic CRS
distance = gdf.geometry.length  # WRONG! Returns degrees, not meters

# Good: Calculate distance in projected CRS
gdf_projected = gdf.to_crs("EPSG:32633")  # UTM Zone 33N
distance_m = gdf_projected.geometry.length  # Correct: meters
```

### When to Use Projected

✅ Area/distance calculations
✅ Buffer operations
✅ Spatial analysis
✅ High-resolution mapping
✅ Engineering applications

```python
import geopandas as gpd

# Project to appropriate UTM zone
gdf = gdf.to_crs(gdf.estimate_utm_crs())

# Now area and distance are accurate
area_sqm = gdf.geometry.area
buffer_1km = gdf.geometry.buffer(1000)  # 1000 meters
```

### Web Mercator Warning

⚠️ **EPSG:3857 (Web Mercator) for visualization only**

```python
# DON'T use Web Mercator for area calculations
gdf_web = gdf.to_crs("EPSG:3857")
area = gdf_web.geometry.area  # WRONG! Significant distortion

# DO use appropriate projection
gdf_utm = gdf.to_crs("EPSG:32633")  # or estimate_utm_crs()
area = gdf_utm.geometry.area  # Correct
```

## UTM Zones

### Understanding UTM Zones

Earth is divided into 60 zones (6° longitude each):
- Zones 1-60: West to East
- Each zone divided into North (326xx) and South (327xx)

### Finding Your UTM Zone

```python
def get_utm_zone(longitude, latitude):
    """Nominal 6-degree zone only; special Norway/Svalbard zones need registry lookup."""
    import math

    if not (-180 <= longitude <= 180 and -80 <= latitude <= 84):
        raise ValueError('Outside the nominal UTM domain')
    zone = min(60, math.floor((longitude + 180) / 6) + 1)

    if latitude >= 0:
        epsg = 32600 + zone  # Northern hemisphere
    else:
        epsg = 32700 + zone  # Southern hemisphere

    return f"EPSG:{epsg}"

# Example
get_utm_zone(-122.4, 37.7)  # Returns 'EPSG:32610' (Zone 10N)
```

### Auto-Detect UTM Zone with GeoPandas

```python
import geopandas as gpd

# Load data
gdf = gpd.read_file('data.geojson')

# Estimate best UTM zone
utm_crs = gdf.estimate_utm_crs()
print(f"Best UTM CRS: {utm_crs}")

# Reproject
gdf_projected = gdf.to_crs(utm_crs)
```

### Special UTM Cases

**UPS (Universal Polar Stereographic):**
- EPSG:5041 - UPS North (Arctic)
- EPSG:5042 - UPS South (Antarctic)

**Other national grids (not UTM):**
- EPSG:31466-31469 - German Gauss-Krüger zones
- EPSG:2056 - Swiss LV95 (oblique Mercator)

## Transformations

### Basic Transformation

```python
from pyproj import Transformer

# Create transformer
transformer = Transformer.from_crs(
    "EPSG:4326",  # WGS 84 (lat/lon)
    "EPSG:32610", # UTM Zone 10N for this California point
    always_xy=True  # Input: x=lon, y=lat (not y=lat, x=lon)
)

# Transform single point
lon, lat = -122.4, 37.7
x, y = transformer.transform(lon, lat)
print(f"Easting: {x:.2f}, Northing: {y:.2f}")
```

### Batch Transformation

```python
import numpy as np
from pyproj import Transformer

# Arrays of coordinates
lon_array = [-122.4, -122.3]
lat_array = [37.7, 37.8]

transformer = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)
xs, ys = transformer.transform(lon_array, lat_array)
```

### Transformation with PyProj CRS

```python
from pyproj import CRS

# Get CRS information
crs = CRS.from_epsg(32633)

print(f"Name: {crs.name}")
print(f"Type: {crs.type_name}")
print(f"Area of use: {crs.area_of_use.name}")
print(f"Datum: {crs.datum.name}")
print(f"Ellipsoid: {crs.ellipsoid.name}")
```

## Best Practices

### 1. Always Know Your CRS

```python
import geopandas as gpd

gdf = gpd.read_file('data.geojson')

# Check CRS immediately
print(f"CRS: {gdf.crs}")  # Should never be None!

# If absent, obtain the source CRS from metadata; never guess it from bounds.
if gdf.crs is None:
    raise ValueError("Source CRS is unknown")
```

### 2. Verify CRS Before Operations

```python
def ensure_same_crs(gdf1, gdf2):
    """Ensure two GeoDataFrames have same CRS."""
    if gdf1.crs is None or gdf2.crs is None:
        raise ValueError("Source CRS is unknown")
    if gdf1.crs != gdf2.crs:
        gdf2 = gdf2.to_crs(gdf1.crs)
        print(f"Reprojected gdf2 to {gdf1.crs}")
    return gdf1, gdf2

# Use before spatial operations
zones, points = ensure_same_crs(zones_gdf, points_gdf)
result = gpd.sjoin(points, zones, predicate='within')
```

### 3. Use Appropriate Projections

```python
# For local analysis (< 500km extent)
gdf_local = gdf.to_crs(gdf.estimate_utm_crs())

# For national/regional analysis
gdf_us = gdf.to_crs("EPSG:5070")  # NAD83 / Conus Albers
gdf_eu = gdf.to_crs("EPSG:3035")  # Europe Equal Area

# For web visualization
gdf_web = gdf.to_crs("EPSG:3857")  # Web Mercator
```

### 4. Preserve Original CRS

```python
# Keep original as backup
gdf_original = gdf.copy()
original_crs = gdf.crs

# Do analysis in projected CRS
gdf_projected = gdf.to_crs(gdf.estimate_utm_crs())
result = gdf_projected.geometry.buffer(1000)

# Convert back if needed
result = result.to_crs(original_crs)
```

## Common Pitfalls

### Mistake 1: Area in Degrees

```python
# WRONG: Area in square degrees
gdf = gpd.read_file('data.geojson')
area = gdf.geometry.area  # Wrong!

# CORRECT: Use projected CRS
gdf_proj = gdf.to_crs(gdf.estimate_utm_crs())
area_sqm = gdf_proj.geometry.area
area_sqkm = area_sqm / 1_000_000
```

### Mistake 2: Buffer in Geographic CRS

```python
# WRONG: Buffer of 1000 degrees
gdf['buffer'] = gdf.geometry.buffer(1000)

# CORRECT: Project first
gdf_proj = gdf.to_crs("EPSG:32610")
gdf_proj['buffer_km'] = gdf_proj.geometry.buffer(1000)  # 1000 meters
```

### Mistake 3: Mixing CRS

```python
# WRONG: Spatial join without checking CRS
result = gpd.sjoin(gdf1, gdf2, predicate='intersects')

# CORRECT: Ensure same CRS
if gdf1.crs != gdf2.crs:
    gdf2 = gdf2.to_crs(gdf1.crs)
result = gpd.sjoin(gdf1, gdf2, predicate='intersects')
```

## Quick Reference

```python
# Common operations

# Check CRS
gdf.crs
rasterio.open('file.tif').crs

# Reproject
gdf.to_crs("EPSG:32633")

# Auto-detect UTM
gdf.estimate_utm_crs()

# Transform single point
from pyproj import Transformer
tx = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)
x, y = tx.transform(lon, lat)

# Create custom CRS
from pyproj import CRS
custom_crs = CRS.from_proj4(
    "+proj=utm +zone=10 +ellps=WGS84 +datum=WGS84 +units=m +no_defs"
)
```

For more information, see:
- [EPSG Registry](https://epsg.org/)
- [PROJ documentation](https://proj.org/)
- [pyproj documentation](https://pyproj4.github.io/pyproj/)

````

<a id="resource-e6be24469c40525d"></a>

### `references/core-libraries.md`

<!-- embedded-resource: {"path":"references/core-libraries.md","encoding":"utf-8","bytes":7748,"sha256":"8e69ef54c192cd009d21b1657c13847a7c58bdda79abe28f65794c69458db1a9"} -->
````markdown
# Core Geospatial Libraries

Local API reference. File-dependent fragments are illustrative; see [review.md](review.md)
for tested versions. Raster masks, band meaning and grid alignment are prerequisites.
Metric geometry operations require a suitable projected CRS with metre units.

## GDAL (Geospatial Data Abstraction Library)

GDAL is the foundation for geospatial I/O in Python.

```python
from osgeo import gdal
gdal.UseExceptions()

# Open a raster file
ds = gdal.Open('raster.tif')
band = ds.GetRasterBand(1)
data = band.ReadAsArray()

# Get geotransform
geotransform = ds.GetGeoTransform()
origin_x = geotransform[0]
pixel_width = geotransform[1]

# Get projection
proj = ds.GetProjection()
```

## Rasterio

Rasterio provides a cleaner interface to GDAL.

```python
import rasterio
from rasterio.mask import mask
import numpy as np

# Basic reading
with rasterio.open('raster.tif') as src:
    data = src.read(masked=True) # All bands: (bands, rows, columns)
    band1 = src.read(1)         # Single band
    profile = src.profile       # Metadata

# Windowed reading (memory efficient)
with rasterio.open('large.tif') as src:
    window = ((0, 100), (0, 100))
    subset = src.read(1, window=window)

# Writing
with rasterio.open('output.tif', 'w',
                   driver='GTiff',
                   height=data.shape[1],
                   width=data.shape[2],
                   count=data.shape[0],
                   dtype=data.dtype,
                   crs=profile['crs'],
                   transform=profile['transform']) as dst:
    dst.write(data, masked=True)

# Masking
with rasterio.open('raster.tif') as src:
    masked_data, cropped_transform = mask(src, shapes=[polygon], crop=True, filled=False)
```

## Fiona

Fiona handles vector data I/O.

```python
import fiona

# Read features
with fiona.open('data.geojson') as src:
    for feature in src:
        geom = feature['geometry']
        props = feature['properties']

# Get schema and CRS
with fiona.open('data.shp') as src:
    schema = src.schema
    crs = src.crs

# Write data
schema = {'geometry': 'Point', 'properties': {'name': 'str'}}
with fiona.open('output.geojson', 'w', driver='GeoJSON',
                schema=schema, crs='EPSG:4326') as dst:
    dst.write({
        'geometry': {'type': 'Point', 'coordinates': [0, 0]},
        'properties': {'name': 'Origin'}
    })
```

## Shapely

Shapely provides geometric operations.

```python
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union

# Create geometries
point = Point(0, 0)
line = LineString([(0, 0), (1, 1)])
poly = Polygon([(0, 0), (1, 0), (1, 1), (0, 1)])

# Geometric operations
buffered = point.buffer(1)              # Buffer
simplified = poly.simplify(0.01)        # Simplify
centroid = poly.centroid                 # Centroid
intersection = poly1.intersection(poly2) # Intersection

# Spatial relationships
point.within(poly)      # True if point inside polygon
poly1.intersects(poly2) # True if geometries intersect
poly1.contains(poly2)   # True if poly2 inside poly1

# Unary union
combined = unary_union([poly1, poly2, poly3])

# Buffer with different joins
buffer_round = point.buffer(1, quad_segs=16)
buffer_mitre = point.buffer(1, mitre_limit=1, join_style=2)
```

## PyProj

PyProj handles coordinate transformations.

```python
from pyproj import Transformer, CRS

# Consistent longitude/latitude order; these points are in UTM zone 10N.
transformer = Transformer.from_crs('EPSG:4326', 'EPSG:32610', always_xy=True)
x, y = transformer.transform(-122.4, 37.7, errcheck=True)
lon, lat = transformer.transform(x, y, direction='INVERSE', errcheck=True)
x_array, y_array = transformer.transform([-122.4, -122.3], [37.7, 37.8])
# Height is a third transform argument, not an always_z option. A horizontal-only
# transform can leave Z unchanged; vertical conversion needs a suitable compound CRS/grid.

# Get CRS info
crs = CRS.from_epsg(4326)
print(crs.name)  # WGS 84
print(crs.axis_info)  # Axis info

# Custom transformation
transformer = Transformer.from_pipeline(
    'proj=pipeline step inv proj=utm zone=32 ellps=WGS84 step proj=unitconvert xy_in=rad xy_out=deg'
)
```

## GeoPandas

GeoPandas combines pandas with geospatial capabilities.

```python
import geopandas as gpd

# Reading data
gdf = gpd.read_file('data.geojson')
gdf = gpd.read_file('data.shp', encoding='utf-8')
gdf = gpd.read_postgis('SELECT * FROM data', con=engine)

# Writing data
gdf.to_file('output.geojson', driver='GeoJSON')
gdf.to_file('output.gpkg', layer='data', use_arrow=True)

# CRS operations
gdf.crs  # Get CRS
if gdf.crs is None:
    raise ValueError('Confirm the source CRS from authoritative metadata before transforming')
gdf = gdf.to_crs('EPSG:32633')  # Example target: use only within zone 33N
# set_crs labels existing coordinates without transforming them. Use it only when
# the missing source CRS is independently known, before calling to_crs.

# Geometric operations
gdf['area'] = gdf.geometry.area
gdf['length'] = gdf.geometry.length
gdf['buffer'] = gdf.geometry.buffer(100)
gdf['centroid'] = gdf.geometry.centroid

# Spatial joins
joined = gpd.sjoin(gdf1, gdf2, how='inner', predicate='intersects')
joined = gpd.sjoin_nearest(gdf1, gdf2, max_distance=1000)

# Overlay operations
intersection = gpd.overlay(gdf1, gdf2, how='intersection')
union = gpd.overlay(gdf1, gdf2, how='union')
difference = gpd.overlay(gdf1, gdf2, how='difference')

# Dissolve
dissolved = gdf.dissolve(by='region', aggfunc='sum')

# Clipping
clipped = gpd.clip(gdf, mask_gdf)

# Spatial indexing (for performance)
idx = gdf.sindex
possible_matches = idx.intersection(polygon.bounds)
```

## Common Workflows

### Batch Reprojection

```python
import geopandas as gpd
from pathlib import Path

input_dir = Path('input')
output_dir = Path('output')
output_dir.mkdir(parents=True, exist_ok=True)

for shp in input_dir.glob('*.shp'):
    gdf = gpd.read_file(shp)
    gdf = gdf.to_crs('EPSG:32633')
    gdf.to_file(output_dir / shp.name)
```

### Raster to Vector Conversion

```python
import rasterio.features
import geopandas as gpd
from shapely.geometry import shape

with rasterio.open('raster.tif') as src:
    image = src.read(1)
    valid = src.read_masks(1) > 0
    crs = src.crs
    results = (
        {'properties': {'value': v}, 'geometry': s}
        for s, v in rasterio.features.shapes(image, mask=valid, transform=src.transform)
    )

geoms = list(results)
gdf = gpd.GeoDataFrame.from_features(geoms, crs=crs)
```

### Vector to Raster Conversion

```python
from rasterio.features import rasterize
import geopandas as gpd

gdf = gpd.read_file('polygons.gpkg')
shapes = ((geom, 1) for geom in gdf.geometry)

raster = rasterize(
    shapes,
    out_shape=(height, width),
    transform=transform,
    fill=0,
    dtype=np.uint8
)
```

### Combining Multiple Rasters

```python
import rasterio.merge
import rasterio as rio
from contextlib import ExitStack

files = ['tile1.tif', 'tile2.tif', 'tile3.tif']
with ExitStack() as stack:
    datasets = [stack.enter_context(rio.open(f)) for f in files]
    # Verify matching CRS, band count/type and compatible grids before merging.
    merged, transform = rasterio.merge.merge(datasets)
    profile = datasets[0].profile.copy()
    profile.update(transform=transform, height=merged.shape[1], width=merged.shape[2])
    with rio.open('merged.tif', 'w', **profile) as dst:
        dst.write(merged)
```

For more detailed examples, see [code-examples.md](code-examples.md).

Sources: [Rasterio masks](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [PyProj Transformer](https://pyproj4.github.io/pyproj/stable/api/transformer.html), [GeoPandas API](https://geopandas.org/en/stable/docs/reference.html).

````

<a id="resource-b5ca706a2828e45e"></a>

### `references/data-sources.md`

<!-- embedded-resource: {"path":"references/data-sources.md","encoding":"utf-8","bytes":9904,"sha256":"47d149592a34c73ac8d42b10f2a6862d78f8c651f225865dc022fdd746012684"} -->
````markdown
# Geospatial data sources and API contracts

Reviewed 2026-10-01. Public STAC metadata searches were exercised; authenticated
pixel downloads, commercial APIs, CDS jobs and Earth Engine exports were not.

## Satellite, elevation and thematic catalogs

| Data | Official discovery entry point | Selection checks |
|---|---|---|
| Sentinel-1/2/3/5P | [Copernicus Data Space](https://dataspace.copernicus.eu/) | Mission, processing level, mode, polarization, baseline and QA |
| Landsat archive | [USGS EarthExplorer](https://earthexplorer.usgs.gov/) | Collection 2, L1 versus L2, optical versus thermal availability |
| PlanetScope/SkySat | [Planet](https://docs.planet.com/) | Licensed product and asset type; resolution varies by product |
| Maxar, Airbus, Capella | Provider catalogs | Confirm current license, acquisition and processing contract before ordering |
| SRTM, ASTER GDEM, Copernicus DEM | [CDSE DEM](https://documentation.dataspace.copernicus.eu/Data/Additional.html) and producer catalogs | DSM versus bare-earth DEM, void masks, vertical datum and angular pixel spacing |
| AW3D30 | [JAXA](https://www.eorc.jaxa.jp/ALOS/en/aw3d30/) | Product version, DSM interpretation, masks |
| ArcticDEM | [Polar Geospatial Center](https://www.pgc.umn.edu/data/arcticdem/) | Strip versus mosaic, reference frame and acquisition dates |
| WorldCover, MODIS land cover, NLCD | [ESA WorldCover](https://esa-worldcover.org/), [LP DAAC](https://lpdaac.usgs.gov/), [MRLC](https://www.mrlc.gov/) | Legend and year, not a universal class count |
| ERA5, MERRA-2, JRA | [CDS](https://cds.climate.copernicus.eu/), [NASA GMAO](https://gmao.gsfc.nasa.gov/), [JMA](https://jra.kishou.go.jp/) | Dataset-specific temporal coverage, grid, units and accumulation intervals |
| Admin/hydrology/population | [Natural Earth](https://www.naturalearthdata.com/), [GADM](https://gadm.org/), [HydroSHEDS](https://www.hydrosheds.org/), [WorldPop](https://www.worldpop.org/), [HDX](https://data.humdata.org/) | Boundary vintage, population counts versus densities, attribution/license |

Do not use the retired SciHub DHuS endpoint or `SentinelAPI(...scihub...)` for new
workflows. CDSE is a different service; STAC metadata discovery does not imply
unauthenticated access to every linked product. Follow the selected asset's CDSE
S3/OData access instructions rather than inventing a download URL.

## STAC search

| Catalog root | Contract |
|---|---|
| `https://stac.dataspace.copernicus.eu/v1` | CDSE public STAC discovery; inspect collection/queryables and asset access requirements |
| `https://earth-search.aws.element84.com/v1` | Element 84 Earth Search; Sentinel asset keys use names such as `red`, `nir`, `scl` |
| `https://planetarycomputer.microsoft.com/api/stac/v1` | Microsoft Planetary Computer; Sentinel keys include `B04`, `B08`, `SCL`; sign protected Azure assets |

Each supports Item Search under `/search` and returns GeoJSON `FeatureCollection`
with `features` and pagination links. Follow `rel=next` including its method/body;
do not construct page numbers. GeoJSON bbox is west,south,east,north in degrees.
Collection IDs and asset keys are provider-specific even for the same mission.

```python
from pystac_client import Client

catalog = Client.open('https://earth-search.aws.element84.com/v1')
search = catalog.search(collections=['sentinel-2-l2a'],
                        bbox=[-122.5, 37.7, -122.3, 37.9],
                        datetime='2023-06-01/2023-06-30',
                        query={'eo:cloud_cover': {'lt': 20}},
                        limit=2, max_items=5)
items = list(search.items())
if not items:
    raise ValueError('No matching items')
asset_metadata = {k: a.to_dict() for k, a in items[0].assets.items()}
```

`items()` is an iterator that fetches further pages; `item_collection()` materializes
the bounded result. `limit` is per-page, `max_items` is the client total.
Scene cloud percentage is only a coarse filter. Record item IDs, acquisition times,
asset checksums where available, scale/offset and the QA mask rule.

For Planetary Computer pass `modifier=planetary_computer.sign_inplace` to
`Client.open`. `ItemSearch` itself is not iterable; use `search.items()`.
The SDK's SAS token service is `GET /api/sas/v1/token/{account}/{container}`;
it returns `token` and `msft:expiry`. SDK signing appends the expiring SAS query to
Azure asset URLs. Do not log signed URLs or treat them as permanent identifiers.
Public metadata access was tested without a subscription key; access policies and
limits can differ for protected assets.

Sources: [CDSE STAC](https://documentation.dataspace.copernicus.eu/APIs/STAC.html),
[Earth Search](https://element84.com/earth-search/),
[PySTAC Client](https://pystac-client.readthedocs.io/en/latest/api.html),
[Planetary Computer SDK](https://github.com/microsoft/planetary-computer-sdk-for-python/blob/main/planetary_computer/sas.py).

## ERA5 through CDS

Configure CDS using its current personal-access-token setup and accept the chosen
dataset terms. The URL is `https://cds.climate.copernicus.eu/api`;
the old UID:key credential format and `/api/v2` configuration are not the current recipe.
Use the dataset download form's generated request for the exact variables/product.
This illustrative request creates a remote retrieval job:

```python
import cdsapi
client = cdsapi.Client()
client.retrieve('reanalysis-era5-single-levels', {
    'product_type': ['reanalysis'], 'variable': ['2m_temperature'],
    'year': ['2023'], 'month': ['01'], 'day': ['01'], 'time': ['12:00'],
    'area': [37.9, -122.5, 37.7, -122.3],  # north, west, south, east
    'data_format': 'netcdf', 'download_format': 'unarchived',
}, 'era5_temp.nc')
```

`retrieve` handles asynchronous processing and download, not pagination. Inspect
actual NetCDF dimensions (`valid_time` versus `time`) and units before aggregation.
[CDS setup](https://cds.climate.copernicus.eu/how-to-api) recommends current cdsapi;
credentialed retrieval was not run.

## OpenStreetMap, Overpass and Nominatim

OSMnx 2.1.1 uses `ox.features_from_place(place, tags={'building': True})`,
`ox.graph_from_place(place, network_type='drive')` and `ox.geocode_to_gdf(place)`.
These call external services. Cache permitted results, bound areas and obey service
policies. The public Nominatim service requires a meaningful identifying user-agent
and at most one request per second; it is not a bulk or autocomplete endpoint.

```python
import requests
query = '[out:json][timeout:25];way["highway"](37.700,-122.401,37.701,-122.400);out geom;'
response = requests.post('https://overpass-api.de/api/interpreter',
                         data={'data': query}, timeout=40)
response.raise_for_status()
data = response.json()
if data.get('remark'):
    raise RuntimeError(data['remark'])  # A timeout/error can accompany HTTP 200.
elements = data['elements']
```

Overpass bbox is south,west,north,east. It has no generic page parameter; subdivide
large AOIs and reconcile OSM type/ID duplicates. This query is an illustrative public
request, not executed in this refresh. See [OSMnx](https://osmnx.readthedocs.io/en/stable/user-reference.html),
[Overpass](https://wiki.openstreetmap.org/wiki/Overpass_API),
[Nominatim policy](https://operations.osmfoundation.org/policies/nominatim/).

## Geocoding and current weather

These are credentialed illustrative request contracts, not live test results.
Read tokens from an environment variable or credential store; never embed them in a
notebook, output URL or exception log. Use request timeouts and HTTP checks, then
validate the provider's response status before selecting a location.

| API | Method/path and required parameters | Response/limits |
|---|---|---|
| Google Geocoding v3 | GET `https://maps.googleapis.com/maps/api/geocode/json`; `address`, `key` | JSON `status` must be `OK`, nonempty `results`; `geometry.location` is `{lat,lng}`. `ZERO_RESULTS` is distinct from denial/quota errors. No pagination. |
| Mapbox Geocoding v6 | GET `https://api.mapbox.com/search/geocode/v6/forward`; `q`, `access_token`; use `autocomplete=false` for a completed query | GeoJSON `features`, coordinates lon/lat. `limit` is 1..10; no page traversal. v6 does not return POIs; use an address/place, not an assumed landmark lookup. Temporary results cannot be stored; request permitted permanent usage explicitly. |
| OpenWeather current | GET `https://api.openweathermap.org/data/2.5/weather`; `lat`, `lon`, `appid`, optionally `units=metric` | `main.temp`, `dt` (Unix seconds), `timezone` (seconds), `weather`; standard temperature defaults to Kelvin. A current snapshot is not a historical time series. No pagination. |

Sources: [Google request/response](https://developers.google.com/maps/documentation/geocoding/guides-v3/requests-geocoding),
[Mapbox v6](https://docs.mapbox.com/api/search/geocoding/),
[OpenWeather](https://openweathermap.org/api/current).

## Raster quality and elevation downloads

The `elevation` package wraps SRTM acquisition and native GDAL/Make tooling.
`elevation.clip(bounds=..., output=...)` downloads/crops; `elevation.clean()` cleans
temporary cache products, not raster voids. Void filling needs a separately chosen
method and QA. Never call `clean(input, output)` expecting a repaired DEM.

```python
import numpy as np
import rasterio

def assess_data_quality(path):
    with rasterio.open(path) as src:
        data = src.read(masked=True).astype('float64')
        valid = data.compressed()
        valid = valid[np.isfinite(valid)]
        return {'valid_fraction': valid.size / data.size,
                'range': (float(valid.min()), float(valid.max())) if valid.size else None,
                'crs': str(src.crs), 'resolution': src.res}
```

This checks numeric support, not acquisition quality or product correctness.
[Elevation source](https://github.com/bopen/elevation) documents its native dependencies.

````

<a id="resource-a0c41eec379b7abd"></a>

### `references/gis-software.md`

<!-- embedded-resource: {"path":"references/gis-software.md","encoding":"utf-8","bytes":9653,"sha256":"ff8a3386ebe9b2336591cc623288f177e6541af939c651d833644ce7eb387331"} -->
````markdown
# GIS Software Integration

Native GIS integration, reviewed 2026-10-01. All examples are illustrative: these
applications/licenses were not installed or executed. Run them in the GIS vendor's
Python environment, check the installed version and inspect tool help before use.
QGIS's `latest` cookbook currently redirects to 3.44, so use explicit 4.2 material
when targeting its Qt6 runtime.

## QGIS / PyQGIS

### Running Python Scripts in QGIS

```python
# Processing framework script
from qgis.core import (QgsProject, QgsVectorLayer, QgsRasterLayer,
                       QgsProcessingAlgorithm, QgsProcessingParameterRasterLayer)

# Load layers
vector_layer = QgsVectorLayer("path/to/shapefile.shp", "layer_name", "ogr")
raster_layer = QgsRasterLayer("path/to/raster.tif", "raster_name", "gdal")

# Add to project
QgsProject.instance().addMapLayer(vector_layer)
QgsProject.instance().addMapLayer(raster_layer)

# Access features
for feature in vector_layer.getFeatures():
    geom = feature.geometry()
    attrs = feature.attributes()
```

### Processing algorithms

Run inside an initialized QGIS environment with Processing registered. Inspect the
provider's current parameters before assembling a workflow:

```python
import processing
processing.algorithmHelp('native:buffer')
result = processing.run('native:buffer', {
    'INPUT': metric_vector_layer, 'DISTANCE': 100, 'SEGMENTS': 8,
    'END_CAP_STYLE': 0, 'JOIN_STYLE': 0, 'MITER_LIMIT': 2,
    'DISSOLVE': False, 'OUTPUT': 'TEMPORARY_OUTPUT',
})
buffer_layer = result['OUTPUT']
```

For a custom `QgsProcessingAlgorithm`, implement parameter registration,
`processAlgorithm` and `createInstance`, and return the actual produced destination.
A placeholder `destination` variable is not an NDVI implementation. Raster calculations
must use explicit bands, scale/offset, masks and a defined output grid as in the local
raster helper; wire those through registered parameters rather than guessing Sentinel
band positions. Validate `QgsVectorLayer.isValid()`/`QgsRasterLayer.isValid()` before
adding or processing a layer.

### Plugin Development

```python
# __init__.py
def classFactory(iface):
    from .my_plugin import MyPlugin
    return MyPlugin(iface)

# my_plugin.py
from qgis.PyQt.QtCore import QSettings
from qgis.PyQt.QtGui import QAction  # QGIS 4 / Qt6
from qgis.core import QgsProject

class MyPlugin:
    def __init__(self, iface):
        self.iface = iface

    def initGui(self):
        self.action = QAction("My Plugin", self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        self.iface.addPluginToMenu("My Plugin", self.action)

    def run(self):
        # Plugin logic here
        pass

    def unload(self):
        self.iface.removePluginMenu("My Plugin", self.action)
```

## ArcGIS / ArcPy

### Basic ArcPy Operations

```python
import arcpy

# Set workspace
arcpy.env.workspace = "C:/data"

# Set output overwrite
arcpy.env.overwriteOutput = True

# Set scratch workspace
arcpy.env.scratchWorkspace = "C:/data/scratch"

# List features
feature_classes = arcpy.ListFeatureClasses()
rasters = arcpy.ListRasters()
```

### Geoprocessing Workflows

```python
import arcpy
from arcpy.sa import *

# Check out Spatial Analyst extension
arcpy.CheckOutExtension("Spatial")

# Set environment
arcpy.env.workspace = "C:/data"
arcpy.env.cellSize = 10
arcpy.env.extent = "study_area"

# Slope analysis
out_slope = Slope("dem.tif")
out_slope.save("slope.tif")

# Aspect
out_aspect = Aspect("dem.tif")
out_aspect.save("aspect.tif")

# Hillshade
out_hillshade = Hillshade("dem.tif", azimuth=315, altitude=45)
out_hillshade.save("hillshade.tif")

# Viewshed analysis
out_viewshed = Viewshed("dem.tif", "observer_points.shp")  # observer fields follow tool schema
out_viewshed.save("viewshed.tif")

# Cost distance
cost_raster = DistanceAccumulation("source.shp", in_cost_raster="cost.tif")
cost_raster.save("cost_distance.tif")

# Hydrology: Flow direction
flow_dir = FlowDirection("dem.tif")
flow_dir.save("flowdir.tif")

# Flow accumulation
flow_acc = FlowAccumulation(flow_dir)
flow_acc.save("flowacc.tif")

# Stream delineation
stream = Con(flow_acc > 1000, 1)
stream_raster = StreamOrder(stream, flow_dir)
```

### Vector Analysis

```python
# Buffer analysis
arcpy.Buffer_analysis("roads.shp", "roads_buffer.shp", "100 meters")

# Spatial join
arcpy.SpatialJoin_analysis("points.shp", "zones.shp", "points_joined.shp",
                           join_operation="JOIN_ONE_TO_ONE",
                           match_option="HAVE_THEIR_CENTER_IN")

# Dissolve
arcpy.Dissolve_management("parcels.shp", "parcels_dissolved.shp",
                          dissolve_field="OWNER_ID")

# Intersect
arcpy.Intersect_analysis(["layer1.shp", "layer2.shp"], "intersection.shp")

# Clip
arcpy.Clip_analysis("input.shp", "clip_boundary.shp", "output.shp")

# Select by location
arcpy.SelectLayerByLocation_management("points_layer", "HAVE_THEIR_CENTER_IN",
                                      "polygon_layer")

# Feature to raster
arcpy.FeatureToRaster_conversion("landuse.shp", "LU_CODE", "landuse.tif", 10)
```

### ArcGIS Pro Notebooks

```python
# ArcGIS Pro Jupyter Notebook
import arcpy
import pandas as pd
import matplotlib.pyplot as plt

# Use current project's map
aprx = arcpy.mp.ArcGISProject("CURRENT")
m = aprx.listMaps()[0]

# Get layer
layer = m.listLayers("Parcels")[0]

# Read the local ArcPy feature layer through a feature-class source path.
from arcgis.features import GeoAccessor, GeoSeriesAccessor
sdf = pd.DataFrame.spatial.from_featureclass(layer.dataSource)

# Plot
sdf.plot(column='VALUE', cmap='YlOrRd', legend=True)
plt.show()

# Geocode addresses
locator = "C:/data/locators/composite.locator"
results = arcpy.geocoding.GeocodeAddresses(
    "addresses.csv", locator, "Address Address",
    "geocoded_results.gdb/addresses"
)
```

## GRASS GIS

### Python API for GRASS

```python
import grass.script as gscript
import grass.script.array as garray

# Run within an initialized GRASS mapset (for example launch through
# `grass /path/to/location/mapset --exec python workflow.py`). Merely writing
# GISDBASE/LOCATION_NAME/MAPSET with g.gisenv does not initialize a session.

# Import raster
gscript.run_command('r.in.gdal', input='elevation.tif', output='elevation')

# Import vector
gscript.run_command('v.in.ogr', input='roads.shp', output='roads')

# Get raster info
info = gscript.raster_info('elevation')
print(info)

# Match computational region/resolution to the imported DEM.
gscript.run_command('g.region', raster='elevation', align='elevation')
# Slope analysis
gscript.run_command('r.slope.aspect', elevation='elevation',
                    slope='slope', aspect='aspect')

# Buffer
gscript.run_command('v.buffer', input='roads', output='roads_buffer',
                    distance=100)

# Overlay
gscript.run_command('v.overlay', ainput='zones', binput='roads',
                    operator='and', output='zones_roads')

# Calculate statistics
stats = gscript.parse_command('r.univar', map='elevation', flags='g')
```

## SAGA GIS

### Using SAGA via command line

Tool IDs/parameters belong to a specific SAGA release. For the reviewed 9.12.1
slope/aspect/curvature tool, the library is `ta_morphometry`, ID `0`:

```python
import subprocess
subprocess.run(['saga_cmd', 'ta_morphometry', '0',
                '-ELEVATION', 'dem.sgrd', '-SLOPE', 'slope.sgrd',
                '-ASPECT', 'aspect.sgrd', '-UNIT_SLOPE', '1',
                '-UNIT_ASPECT', '1'], check=True)
```

Use `saga_cmd ta_morphometry 0 -h` and the matching version's tool documentation to
confirm inputs/output units and method. For grid calculus/channel networks, discover
the installed library/tool help instead of invented names such as `GridCalculator`
or `ChannelNetworkAndDrainageBasins`. Parameter interfaces can differ across versions.
Check exit status and output metadata; process success does not prove scientific validity.

## Cross-Platform Workflows

### Export QGIS to ArcGIS

```python
import geopandas as gpd

# Read data processed in QGIS
gdf = gpd.read_file('qgis_output.geojson')

# Ensure CRS
gdf = gdf.to_crs('EPSG:32633')

# Export for ArcGIS as GeoPackage (not File Geodatabase)
gdf.to_file('arcgis_input.gpkg', driver='GPKG')
# ArcGIS can read GPKG directly

# Or export to shapefile
gdf.to_file('arcgis_input.shp')
```

### Batch Processing

```python
import geopandas as gpd
from pathlib import Path

# Process multiple files
input_dir = Path('input')
output_dir = Path('output')
output_dir.mkdir(parents=True, exist_ok=True)

for shp in input_dir.glob('*.shp'):
    gdf = gpd.read_file(shp)

    if gdf.crs is None:
        raise ValueError('Source CRS is unknown')
    gdf = gdf.to_crs(gdf.estimate_utm_crs())
    # Process in verified metre units
    gdf['area'] = gdf.geometry.area
    gdf.geometry = gdf.geometry.buffer(100)  # one active geometry for these formats

    # Export for various platforms
    basename = shp.stem
    gdf.to_file(output_dir / f'{basename}_qgis.geojson')
    gdf.to_file(output_dir / f'{basename}_arcgis.shp')
```

For more GIS-specific examples, see [code-examples.md](code-examples.md).

Sources: [QGIS4.2](https://docs.qgis.org/4.2/en/docs/pyqgis_developer_cookbook/plugins/plugins.html), [ArcGIS viewshed](https://doc.esri.com/en/arcgis-pro/latest/tool-reference/spatial-analyst/viewshed.html), [distance accumulation](https://doc.esri.com/en/arcgis-pro/latest/tool-reference/spatial-analyst/distance-accumulation.html), [GRASS](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html), [SAGA9.12 tool0](https://saga-gis.sourceforge.io/saga_tool_doc/9.12.1/ta_morphometry_0.html).

````

<a id="resource-1754b7be2fa4dd56"></a>

### `references/industry-applications.md`

<!-- embedded-resource: {"path":"references/industry-applications.md","encoding":"utf-8","bytes":6631,"sha256":"11734459a8c8dbb252a6ac17be0ea9b401b89f583000fa50c8e8d1c417fbe610"} -->
````markdown
# Industry applications

Workflows below are illustrative study designs; they do not establish operational
hazard, traffic, agronomic or infrastructure decisions. Their geometry/counting
recipes can be tested independently of the domain model.

## Urban land use and population

Land cover and land use are different labels: optical spectra alone do not establish
residential versus commercial use. Combine appropriately licensed imagery, building
attributes and independent labels. Validate raster grids, named bands and QA before
feature extraction. Use a spatial holdout and per-class confusion matrix as in
[machine-learning.md](machine-learning.md).

`skimage.feature.graycomatrix` summarizes the supplied quantized patch. Calling it
once on the full image produces global scalars, not a per-pixel texture map. For
local textures, state window size, quantization and boundary/nodata policy and check
chunk halos. Do not apply `remove_small_objects` directly to a categorical raster
expecting each disconnected class region to be handled independently.

Dasymetric redistribution must conserve each source-zone total. This tested function
allocates a scalar count over nonnegative cell weights for **one source zone**:

```python
import numpy as np

def redistribute_population(total, weights):
    weights = np.asarray(weights, dtype=float)
    if not np.isfinite(total) or total < 0 or not np.isfinite(weights).all() or (weights < 0).any():
        raise ValueError('Population and weights must be finite and nonnegative')
    if weights.sum() == 0:
        if total == 0:
            return np.zeros_like(weights)
        raise ValueError('Positive population has no eligible destination')
    return total * weights / weights.sum()
```

Apply independently within each census zone and assert sums after masking/cropping.
Do not multiply this allocation by the original population raster again. Counts and
densities require different resampling; record rounding and reconciliation policy.

## Disaster management

Flood risk requires a calibrated discharge/scenario, hydraulic model, connected
inundation, exposure and vulnerability. A DEM threshold using invented water levels
for 10/100/500-year events is not a return-period model. Keep hazard probability,
water depth, exposed people/assets and damage separate, with common units and time.
Use [hydrology](scientific-domains.md) for the preprocessing sequence and validate
against observed events; clipping settlements yields exposure, not damage.

Wildfire assessment requires justified fuels, moisture, topography, weather and a
calibrated spread/risk model. An arbitrary product of scaled wind/slope/vegetation is
an illustrative score, not probability. Reclassify NumPy arrays using explicit lookup
or boolean masks; arrays do not have `map_classes`. Keep wind speed/direction and
fuel-model provenance, uncertainty and out-of-domain conditions with any output.

## Utilities and infrastructure

For vegetation corridors, project linework to a locally appropriate metric CRS,
buffer a justified corridor distance, reproject that geometry to the raster CRS,
and pass the **open Rasterio dataset** to `rasterio.mask.mask`, not a NumPy array.
The returned affine transform locates the cropped pixels. Masked height values and
wire height/sag/clearance uncertainty need explicit treatment.

```python
from rasterio.mask import mask
import rasterio

metric_lines = power_lines.to_crs(power_lines.estimate_utm_crs())
corridors = metric_lines.geometry.buffer(buffer_metres)
with rasterio.open('vegetation_height.tif') as src:
    if src.crs is None:
        raise ValueError('Raster CRS missing')
    heights, cropped_transform = mask(src, corridors.to_crs(src.crs), crop=True, filled=False)
# row,column component centres must be transformed through cropped_transform.
```

A chosen canopy threshold marks screening candidates, not regulatory clearance.
Compute area from valid projected-cell support, not a hardcoded 1 m² per pixel.
Export georeferenced findings for review; output generation is not authorization to
create work orders.

For pipeline least-cost routing, encode truly prohibited cells as inaccessible edges,
not merely high finite cost (which can still be selected). Raster costs must have
units, resolution and directional assumptions. Account for diagonal step length and
corner cutting, preserve barriers, check endpoint accessibility and handle no path.
Verify the reconstructed route independently against constraints and cumulative cost.

## Transportation and transit

OSMnx constructs topological street networks from OSM. `graph_from_gdf(roads)` does
not exist: `graph_from_gdfs(nodes, edges)` requires correctly indexed node/edge tables
and CRS, or download a bounded walk/drive graph. Lines that cross on a map may be
bridges/tunnels and must not be automatically connected.

For a walk-time accessibility template on an existing graph:

```python
import networkx as nx

def reachable_walk_nodes(graph, origin, minutes=15, speed_kph=5):
    if minutes < 0 or speed_kph <= 0:
        raise ValueError('Nonnegative time and positive walking speed required')
    graph = graph.copy()
    for _, _, data in graph.edges(data=True):
        length = float(data['length'])
        if not np.isfinite(length) or length < 0:
            raise ValueError('Edge length must be finite nonnegative metres')
        data['walk_seconds'] = length / (speed_kph / 3.6)
    return nx.single_source_dijkstra_path_length(
        graph, origin, cutoff=minutes * 60, weight='walk_seconds')
```

This is fixed-speed walking with the graph's direction/access restrictions. It excludes
transit waiting, timetables, transfers, grade and partial terminal edges. A convex hull
of reachable nodes can include inaccessible water/barriers; label it a visualization
approximation, not a service-area boundary. Edge count is not a travel-time measure.

AADT is vehicles/day, not a peak-hour flow. Do not divide it by vehicles/hour capacity
without a calibrated temporal conversion. Nearby sensor interpolation alone does not
model connectivity, turns or demand; validate predictions on withheld roads/times.

Sources: [Rasterio masking](https://rasterio.readthedocs.io/en/stable/api/rasterio.mask.html),
[OSMnx contracts](https://osmnx.readthedocs.io/en/stable/user-reference.html),
[NetworkX Dijkstra](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.shortest_paths.weighted.single_source_dijkstra_path_length.html),
[Scikit-image GLCM](https://scikit-image.org/docs/stable/api/skimage.feature.html#skimage.feature.graycomatrix).

````

<a id="resource-b8fb1d51b22a0e0c"></a>

### `references/machine-learning.md`

<!-- embedded-resource: {"path":"references/machine-learning.md","encoding":"utf-8","bytes":13020,"sha256":"33be2d79df3c8275e681b475c610b655b71cde87c80f492b0af3260745cefe59"} -->
````markdown
# Machine Learning for Geospatial Data

Machine learning for remote sensing and spatial analysis, reviewed 2026-10-01.
RF arithmetic/masking is tested with synthetic rasters. Neural network, PyG and SHAP
examples are illustrative, source-reviewed templates; no training run or accuracy
claim is made. Install their packages separately. Record feature units, masks, band
order, normalization, labels and spatial/temporal split definitions.

## Traditional Machine Learning

### Random Forest for land cover

Use the bundled `classify_imagery` helper (see the main skill) for a small masked
raster fit/predict exercise. Rasterize labels in the raster CRS using its actual
transform. Exclude nodata from both fitting and prediction, reserve an output nodata
code and verify integer class range before casting.

For assessment, split at independent spatial/temporal units **before** fitting:

```python
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
import numpy as np

# X, y and spatial_block_id have aligned rows, one row per valid labelled sample.
train, validation = next(GroupShuffleSplit(n_splits=1, test_size=0.2,
    random_state=42).split(X, y, groups=spatial_block_id))
if set(np.unique(y[validation])) - set(np.unique(y[train])):
    raise ValueError('Holdout contains classes absent from training')
model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=1)
model.fit(X[train], y[train])
print(classification_report(y[validation], model.predict(X[validation]), zero_division=0))
```

Random pixels from the same labelled polygon in both partitions leak spatial
information. Block size and buffer separation depend on autocorrelation and the
intended transfer region; grouping alone does not prove independence. Also report
held-out sample/area support, imbalance and uncertainty. Feature importance is model
association, not causal evidence.

### Support Vector Machine

```python
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler

def svm_classifier(X_train, y_train):
    """SVM classifier for remote sensing."""

    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)

    # Train SVM
    svm = SVC(
        kernel='rbf',
        C=100,
        gamma='scale',
        class_weight='balanced',
        probability=True
    )
    svm.fit(X_train_scaled, y_train)

    return svm, scaler

# Multi-class classification
def multiclass_svm(X_train, y_train):
    from sklearn.multiclass import OneVsRestClassifier

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)

    svm_ovr = OneVsRestClassifier(
        SVC(kernel='rbf', C=10, probability=True),
        n_jobs=-1
    )
    svm_ovr.fit(X_train_scaled, y_train)

    return svm_ovr, scaler
```

## Deep Learning

### CNN tensor example (PyTorch)

```python
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader

# Define CNN
class LandCoverCNN(nn.Module):
    def __init__(self, in_channels=12, num_classes=10):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Conv2d(in_channels, 64, 3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(64, 128, 3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(128, 256, 3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(),
            nn.MaxPool2d(2),
        )

        self.decoder = nn.Sequential(
            nn.ConvTranspose2d(256, 128, 2, stride=2),
            nn.BatchNorm2d(128),
            nn.ReLU(),

            nn.ConvTranspose2d(128, 64, 2, stride=2),
            nn.BatchNorm2d(64),
            nn.ReLU(),

            nn.ConvTranspose2d(64, num_classes, 2, stride=2),
        )

    def forward(self, x):
        x = self.encoder(x)
        x = self.decoder(x)
        return x

# Training
def train_model(train_loader, val_loader, num_epochs=50):
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = LandCoverCNN().to(device)

    criterion = nn.CrossEntropyLoss(ignore_index=-1)  # explicit nodata label
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

    for epoch in range(num_epochs):
        model.train()
        train_loss = 0

        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)

            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            train_loss += loss.item()

        # Validation
        model.eval()
        val_loss = 0
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                val_loss += loss.item()

        print(f'Epoch {epoch+1}/{num_epochs}, Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}')

    return model
```

### U-Net for Semantic Segmentation

Inputs are `(N,C,H,W)` float tensors; labels are `(N,H,W)` integer class IDs.
This architecture requires H/W divisible by 16; pad/crop with a recorded policy.
The simpler CNN above requires divisibility by 8. Neither model is pretrained.

```python
class UNet(nn.Module):
    def __init__(self, in_channels=4, num_classes=5):
        super().__init__()

        # Encoder
        self.enc1 = self.conv_block(in_channels, 64)
        self.enc2 = self.conv_block(64, 128)
        self.enc3 = self.conv_block(128, 256)
        self.enc4 = self.conv_block(256, 512)

        # Bottleneck
        self.bottleneck = self.conv_block(512, 1024)

        # Decoder
        self.up1 = nn.ConvTranspose2d(1024, 512, 2, stride=2)
        self.dec1 = self.conv_block(1024, 512)

        self.up2 = nn.ConvTranspose2d(512, 256, 2, stride=2)
        self.dec2 = self.conv_block(512, 256)

        self.up3 = nn.ConvTranspose2d(256, 128, 2, stride=2)
        self.dec3 = self.conv_block(256, 128)

        self.up4 = nn.ConvTranspose2d(128, 64, 2, stride=2)
        self.dec4 = self.conv_block(128, 64)

        # Final layer
        self.final = nn.Conv2d(64, num_classes, 1)

    def conv_block(self, in_ch, out_ch):
        return nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, padding=1),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_ch, out_ch, 3, padding=1),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True)
        )

    def forward(self, x):
        # Encoder
        e1 = self.enc1(x)
        e2 = self.enc2(F.max_pool2d(e1, 2))
        e3 = self.enc3(F.max_pool2d(e2, 2))
        e4 = self.enc4(F.max_pool2d(e3, 2))

        # Bottleneck
        b = self.bottleneck(F.max_pool2d(e4, 2))

        # Decoder with skip connections
        d1 = self.dec1(torch.cat([self.up1(b), e4], dim=1))
        d2 = self.dec2(torch.cat([self.up2(d1), e3], dim=1))
        d3 = self.dec3(torch.cat([self.up3(d2), e2], dim=1))
        d4 = self.dec4(torch.cat([self.up4(d3), e1], dim=1))

        return self.final(d4)
```

### Change Detection with Siamese Network

```python
class SiameseNetwork(nn.Module):
    """Siamese network for change detection."""

    def __init__(self):
        super().__init__()
        self.feature_extractor = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(32, 64, 3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(64, 128, 3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
        )

        self.classifier = nn.Sequential(
            nn.Conv2d(384, 128, 3, padding=1),
            nn.ReLU(),
            nn.Conv2d(128, 64, 3, padding=1),
            nn.ReLU(),
            nn.Conv2d(64, 2, 1),  # Binary: change / no change
        )

    def forward(self, x1, x2):
        f1 = self.feature_extractor(x1)
        f2 = self.feature_extractor(x2)

        # Concatenate features
        diff = torch.abs(f1 - f2)
        combined = torch.cat([f1, f2, diff], dim=1)

        logits = self.classifier(combined)
        return F.interpolate(logits, size=x1.shape[-2:], mode='bilinear', align_corners=False)
```

## Graph Neural Networks

### PyTorch Geometric for Spatial Data

```python
import torch
import numpy as np
import torch.nn.functional as F
from torch_geometric.data import Data
from torch_geometric.nn import GCNConv

# Create spatial graph
def create_spatial_graph(points_gdf, feature_columns, k_neighbors=5):
    """Create graph from point data using k-NN."""

    from sklearn.neighbors import NearestNeighbors

    if points_gdf.crs is None or not points_gdf.crs.is_projected:
        raise ValueError('Use a justified metric CRS for Euclidean neighbours')
    if not 1 <= k_neighbors < len(points_gdf):
        raise ValueError('k must be between 1 and n-1')
    coords = np.array([[p.x, p.y] for p in points_gdf.geometry])

    # Find k-nearest neighbors
    nbrs = NearestNeighbors(n_neighbors=k_neighbors + 1).fit(coords)
    distances, indices = nbrs.kneighbors(coords)

    # Create edge index
    edge_index = []
    for i, neighbors in enumerate(indices):
        for j in neighbors:
            if i != j:
                edge_index.append([j, i])  # neighbour sends message to the query node

    edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous()

    # Node features
    features = points_gdf[feature_columns].to_numpy(dtype=float)
    if not np.isfinite(features).all():
        raise ValueError('Features must be finite numeric predictors; exclude target and IDs')
    x = torch.tensor(features, dtype=torch.float)

    return Data(x=x, edge_index=edge_index)

# GCN for spatial prediction
class SpatialGCN(torch.nn.Module):
    def __init__(self, num_features, hidden_channels=64):
        super().__init__()
        self.conv1 = GCNConv(num_features, hidden_channels)
        self.conv2 = GCNConv(hidden_channels, hidden_channels)
        self.conv3 = GCNConv(hidden_channels, 1)

    def forward(self, data):
        x, edge_index = data.x, data.edge_index
        x = self.conv1(x, edge_index).relu()
        x = F.dropout(x, p=0.5, training=self.training)
        x = self.conv2(x, edge_index).relu()
        x = self.conv3(x, edge_index)
        return x
```

## Explainable AI (XAI) for Geospatial

### SHAP for Model Interpretation

```python
import shap
import numpy as np

def explain_model(model, X, feature_names):
    """Explain model predictions using SHAP."""

    # Create explainer
    explainer = shap.Explainer(model, X)

    # Calculate SHAP values
    shap_values = explainer(X)

    # For multiclass outputs, select one class Explanation first.
    if shap_values.values.ndim != 2:
        raise ValueError('Select the intended model output/class before plotting')
    shap.plots.beeswarm(shap_values)
    for i in range(X.shape[1]):
        shap.plots.scatter(shap_values[:, i])

    return shap_values

```

Averaging SHAP values over neighbours is a descriptive spatial summary, not a
correction for autocorrelation or causal explanation. Define a compatible background
sample, model output scale and held-out interpretation set. Explanations can shift
when correlated features or background support change.

### Attention Maps for CNNs

Grad-CAM requires activations and gradients for a chosen layer and a defined scalar
target. Generic `nn.Module` has no `get_gradient` or `get_activation` methods. Register
forward/backward hooks (and remove them), retain the intended target gradient, pool
spatial gradients and combine with the captured activation. For segmentation choose
class and pixel/region explicitly; `argmax` over every output axis is not a class index.
Check shape, zero normalization range and detach before converting to NumPy.

TorchGeo adds geospatial datasets/samplers, not an automatic scientific training
pipeline. Follow its versioned dataset documentation, labels and preprocessing; keep
region/scene separation when defining samplers. No model weights were downloaded.

Sources: [GroupShuffleSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupShuffleSplit.html),
[SHAP plots](https://shap.readthedocs.io/en/latest/generated/shap.plots.beeswarm.html),
[PyTorch Conv2d](https://docs.pytorch.org/docs/stable/generated/torch.nn.Conv2d.html),
[TorchGeo docs](https://torchgeo.readthedocs.io/en/stable/),
[PyG GCNConv](https://pytorch-geometric.readthedocs.io/en/latest/generated/torch_geometric.nn.conv.GCNConv.html).

For more ML examples, see [code-examples.md](code-examples.md).

````

<a id="resource-ecd780232e22429d"></a>

### `references/programming-languages.md`

<!-- embedded-resource: {"path":"references/programming-languages.md","encoding":"utf-8","bytes":12022,"sha256":"9b23081242a6fe86e54c9060f8d6051866d721d61c329a090c801a3492c26b2f"} -->
````markdown
# Multi-Language Geospatial Programming

Geospatial programming across R, Julia, JavaScript, C++, Java, Go, Rust and Python.
Reviewed 2026-10-01 against upstream sources listed below. These are illustrative
language-specific fragments, not compiled/executed cross-language coverage. Python
runtime coverage is recorded separately in [review.md](review.md).

## R Geospatial

### sf (Simple Features)

```r
library(sf)
library(dplyr)
library(ggplot2)

# Read spatial data
roads <- st_read("roads.shp")
zones <- st_read("zones.geojson")

# Basic operations
st_crs(roads)  # Check CRS
roads_utm <- st_transform(roads, 32610)  # Reproject

# Geometric operations
roads_buffer <- st_buffer(roads_utm, dist = 100)  # Buffer
roads_simplify <- st_simplify(roads_utm, dTolerance = 1)  # Simplify
roads_centroid <- st_centroid(roads)  # Centroid

# Spatial joins
joined <- st_join(roads, zones, join = st_intersects)

# Overlay
intersection <- st_intersection(roads, zones)

# Plot
ggplot() +
  geom_sf(data = zones, fill = NA) +
  geom_sf(data = roads, color = "blue") +
  theme_minimal()

# Calculate area
zones$area <- st_area(zones)  # sf returns units; geographic data can use geodesic/S2 area
zones$area_km2 <- units::set_units(st_area(zones), km^2)  # Convert to km2
```

### terra (Raster Processing)

```r
library(terra)

# Load raster
r <- rast("elevation.tif")

# Basic info
r
ext(r)  # Extent
crs(r)  # CRS
res(r)  # Resolution

# Raster calculations
slope <- terrain(r, v = "slope")
aspect <- terrain(r, v = "aspect")

# Multi-raster operations
ndvi <- (nir - red) / (nir + red)  # named, aligned, masked reflectance SpatRasters

# Focal operations
focal_mean <- focal(r, w = matrix(1, 3, 3), fun = mean)
focal_sd <- focal(r, w = matrix(1, 5, 5), fun = sd)

# Zonal statistics
zones <- vect("zones.shp")
zonal_mean <- extract(r, zones, fun = mean, na.rm = TRUE)

# Extract values at points
points <- vect("points.shp")
values <- extract(r, points)

# Write output
writeRaster(slope, "slope.tif", overwrite = TRUE)
```

### R Workflows

```r
# Complete land cover classification
library(sf)
library(terra)
library(randomForest)
library(caret)

# 1. Load data
training <- st_read("training.shp")
s2 <- rast("sentinel2.tif")

# 2. Extract training data
training_points <- st_centroid(training)
training_points <- st_transform(training_points, crs(s2))
values <- extract(s2, vect(training_points), ID = FALSE)

# 3. Combine with labels
df <- data.frame(values)
df$class <- as.factor(training$class_id)

# 4. Train model
set.seed(42)
# Use independently assigned spatial folds from the training table.
train_index <- which(training$fold != "holdout")
train_data <- df[train_index, ]
test_data <- df[-train_index, ]

rf_model <- randomForest(class ~ ., data = train_data, ntree = 100)

# 5. Predict
predicted <- predict(s2, model = rf_model)

# 6. Accuracy
conf_matrix <- confusionMatrix(predict(rf_model, test_data), test_data$class)
print(conf_matrix)

# 7. Export
writeRaster(predicted, "classified.tif", overwrite = TRUE)
```

## Julia Geospatial

### ArchGDAL.jl

```julia
using ArchGDAL

# Work inside the dataset lifetime; do not return borrowed feature geometries.
ArchGDAL.read("countries.shp") do dataset
    layer = ArchGDAL.getlayer(dataset, 0)
    for feature in layer
        geometry = ArchGDAL.getgeom(feature)
        println(ArchGDAL.toWKT(geometry))
    end
end

# Synthetic planar coordinates in chosen map units:
point = ArchGDAL.createpoint(0.0, 0.0)
buffered = ArchGDAL.buffer(point, 100.0)
```

GeoInterface defines interfaces; it is not a general constructor/geometry-operation
namespace. Use an actual geometry backend. Clone borrowed geometries if they must
outlive their owning dataset/feature.

### GeoStats.jl

```julia
using GeoStats
samples = georef((; value=[1., 2., 1.5]), [(0., 0.), (10., 0.), (5., 10.)])
grid = CartesianGrid(10, 10)
result = samples |> Interpolate(grid, model=Kriging(GaussianVariogram(range=10.)))
```

Current GeoStats uses interpolation transforms, not the former `SimulationProblem`
and `solve(OrdinaryKriging(...))` sketches. This uses synthetic Cartesian coordinates
and a chosen variogram, not a fitted geostatistical model. Fit/check an empirical
variogram, validate spatially and define units/support before a scientific result.

## JavaScript (Node.js & Browser)

### Turf.js (Browser/Node)

```javascript
// npm install @turf/turf
const turf = require('@turf/turf');

// Create features
const pt1 = turf.point([-122.4, 37.7]);
const pt2 = turf.point([-122.3, 37.8]);

// Distance (in kilometers)
const distance = turf.distance(pt1, pt2, { units: 'kilometers' });

// Buffer
const buffered = turf.buffer(pt1, 5, { units: 'kilometers' });

// Bounding box
const bbox = turf.bbox(buffered);

// Along a line
const line = turf.lineString([[-122.4, 37.7], [-122.3, 37.8]]);
const along = turf.along(line, 2, { units: 'kilometers' });

// Within
const points = turf.points([
  [-122.4, 37.7],
  [-122.35, 37.75],
  [-122.3, 37.8]
]);
const polygon = turf.polygon([[[-122.4, 37.7], [-122.3, 37.7], [-122.3, 37.8], [-122.4, 37.8], [-122.4, 37.7]]]);
const ptsWithin = turf.pointsWithinPolygon(points, polygon);

// Nearest point
const nearest = turf.nearestPoint(pt1, points);

// Area
const area = turf.area(polygon); // square meters

```

### Leaflet (Web Mapping)

```javascript
// Initialize map
const map = L.map('map').setView([37.7, -122.4], 13);

// Add tile layer
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '© OpenStreetMap contributors'
}).addTo(map);

// Add GeoJSON layer
fetch('data.geojson')
  .then(response => response.json())
  .then(data => {
    L.geoJSON(data, {
      style: function(feature) {
        return { color: feature.properties.color };
      },
      onEachFeature: function(feature, layer) {
        const label = document.createElement('span');
        label.textContent = String(feature.properties.name ?? '');
        layer.bindPopup(label);
      }
    }).addTo(map);
  });

// Add markers
const marker = L.marker([37.7, -122.4]).addTo(map);
marker.bindPopup("Hello!").openPopup();

// Draw circles
const circle = L.circle([37.7, -122.4], {
  color: 'red',
  fillColor: '#f03',
  fillOpacity: 0.5,
  radius: 500
}).addTo(map);
```

## C++ Geospatial

### GDAL C++ API

```cpp
#include "gdal_priv.h"
#include "ogr_api.h"
#include "ogr_spatialref.h"
#include "ogrsf_frmts.h"
#include <stdexcept>

// Inside an application entry point, after GDALAllRegister():
// Open raster
GDALDataset *poDataset = (GDALDataset *) GDALOpen("input.tif", GA_ReadOnly);

if (poDataset == nullptr) throw std::runtime_error("Raster open failed");
// Get band
GDALRasterBand *poBand = poDataset->GetRasterBand(1);

// Read data
int nXSize = poBand->GetXSize();
int nYSize = poBand->GetYSize();
float *pafScanline = (float *) CPLMalloc(sizeof(float) * nXSize);
CPLErr read_status = poBand->RasterIO(GF_Read, 0, 0, nXSize, 1,
                 pafScanline, nXSize, 1, GDT_Float32, 0, 0);
// Check read_status != CE_None and handle I/O errors before using values.

CPLFree(pafScanline);
GDALClose(poDataset);

// Vector data
GDALDataset *poDS = (GDALDataset *) GDALOpenEx("roads.shp",
    GDAL_OF_VECTOR, NULL, NULL, NULL);
if (poDS == nullptr) throw std::runtime_error("Vector open failed");
OGRLayer *poLayer = poDS->GetLayer(0);

OGRFeature *poFeature;
poLayer->ResetReading();
while ((poFeature = poLayer->GetNextFeature()) != NULL) {
    OGRGeometry *poGeometry = poFeature->GetGeometryRef();
    // Process geometry
    OGRFeature::DestroyFeature(poFeature);
}

GDALClose(poDS);
```

## Java Geospatial

### GeoTools

```java
import org.geotools.api.data.FileDataStore;
import org.geotools.api.data.FileDataStoreFinder;
import org.geotools.data.simple.SimpleFeatureCollection;
import org.geotools.data.simple.SimpleFeatureIterator;
import org.geotools.api.data.SimpleFeatureSource;
import org.geotools.geometry.jts.JTS;
import org.geotools.referencing.CRS;
import org.geotools.api.feature.simple.SimpleFeature;
import org.geotools.api.referencing.crs.CoordinateReferenceSystem;

import java.io.File;
import org.geotools.api.referencing.operation.MathTransform;
import org.locationtech.jts.geom.Geometry;
import org.locationtech.jts.geom.Coordinate;
import org.locationtech.jts.geom.GeometryFactory;
import org.locationtech.jts.geom.Point;

// Load shapefile
File file = new File("roads.shp");
FileDataStore store = FileDataStoreFinder.getDataStore(file);
SimpleFeatureSource featureSource = store.getFeatureSource();

// Read features
SimpleFeatureCollection collection = featureSource.getFeatures();
try (SimpleFeatureIterator iterator = collection.features()) {
    while (iterator.hasNext()) {
        SimpleFeature feature = iterator.next();
        Geometry geom = (Geometry) feature.getDefaultGeometryProperty().getValue();
        // Process geometry
    }
}

// Create point
GeometryFactory gf = new GeometryFactory();
Point point = gf.createPoint(new Coordinate(-122.4, 37.7));

// Reproject
CoordinateReferenceSystem sourceCRS = CRS.decode("EPSG:4326", true);
CoordinateReferenceSystem targetCRS = CRS.decode("EPSG:32610", true);
MathTransform transform = CRS.findMathTransform(sourceCRS, targetCRS);
Geometry reprojected = JTS.transform(point, transform);
store.dispose(); // In production use finally to release the datastore even on error.
```

## Go Geospatial

### Orb geometry and spherical metrics

```go
package main

import (
    "fmt"
    "github.com/paulmach/orb"
    "github.com/paulmach/orb/geojson"
    "github.com/paulmach/orb/geo"
)

func main() {
    // Create point
    point := orb.Point{-122.4, 37.7}

    // Create linestring
    line := orb.LineString{
        {-122.4, 37.7},
        {-122.3, 37.8},
    }

    // Create polygon
    polygon := orb.Polygon{
        {{-122.4, 37.7}, {-122.3, 37.7}, {-122.3, 37.8}, {-122.4, 37.8}, {-122.4, 37.7}},
    }

    // GeoJSON feature
    feature := geojson.NewFeature(polygon)
    feature.Properties["name"] = "Zone 1"

    _ = line
    _ = feature
    // Spherical geographic metrics (not planar degrees)
    distance := geo.Distance(point, orb.Point{-122.3, 37.8})

    // Area
    area := geo.Area(polygon)

    fmt.Printf("Distance: %.2f meters\n", distance)
    fmt.Printf("Area: %.2f square meters\n", area)
}
```

For more code examples across all languages, see [code-examples.md](code-examples.md).

## Rust geospatial

This fragment targets the reviewed `geo` 0.33.1 API. Geometry methods are planar and
unitless; use a projected metre grid for the buffer/simplification shown.

```rust
// Cargo.toml: geo = "0.33.1"
use geo::{Point, LineString, Polygon, Buffer, Centroid, Contains, Simplify};
fn main() {
    let polygon = Polygon::new(LineString::from(vec![
        (0., 0.), (100., 0.), (100., 100.), (0., 100.), (0., 0.)
    ]), vec![]);
    let point = Point::new(50., 50.);
    let buffered = polygon.buffer(10.);
    let simplified = polygon.simplify(1.);
    println!("{} {:?}", polygon.contains(&point), buffered.centroid());
    let _ = simplified;
}
```

For CRS conversion, use a compatible `proj` crate/native PROJ version and
`Proj::new_known_crs(source, target, None)` with a verified axis-order contract.
Do not buffer longitude/latitude by 1000 and label it metres. `simplify` can change
topology; validate the result. Pin language dependencies in the actual project.

Sources: [sf unary](https://r-spatial.github.io/sf/reference/geos_unary.html),
[terra extract](https://rspatial.github.io/terra/reference/extract.html),
[ArchGDAL geometry](https://yeesian.com/ArchGDAL.jl/latest/geometries/),
[GeoStats interpolation](https://juliaearth.github.io/GeoStatsDocs/stable/interpolation/),
[GeoTools35 quickstart](https://docs.geotools.org/stable/userguide/tutorial/quickstart/maven.html),
[orb geo](https://pkg.go.dev/github.com/paulmach/orb/geo),
[GeoRust](https://docs.rs/geo/latest/geo/),
[Turf](https://turfjs.org/docs/api/interpolate),
[OSM tile policy](https://operations.osmfoundation.org/policies/tiles/).

````

<a id="resource-d4c50f0d205b65f7"></a>

### `references/remote-sensing.md`

<!-- embedded-resource: {"path":"references/remote-sensing.md","encoding":"utf-8","bytes":10046,"sha256":"aba9c556aed8eada36f646ac988730484ba5f2323b9b32157768d6ddf5622438"} -->
````markdown
# Remote sensing

Reviewed 2026-10-01. Local arithmetic is tested with synthetic rasters. Catalog
metadata was probed; authenticated Earth Engine execution and real-scene scientific
validation remain illustrative. [Source ledger](review.md) records the distinction.

## Missions and product choice

Sentinel-2 optical bands span 10/20/60 m; L2A surface reflectance has no B10.
Landsat 8/9 optical and thermal products have different native supports even when
published on a common grid. MODIS supports range from 250 m to 1 km. Sentinel-1
resolution/revisit depends on constellation, mode and product. Envisat is archival.
PlanetScope and WorldView access/resolution depend on licensed product. Always
select a product/version before treating a marketing resolution as pixel accuracy.

## Sentinel-2 with STAC

Use the bounded search in [data-sources.md](data-sources.md). Earth Search uses
`red`, `nir`, `scl`; Planetary Computer uses `B04`, `B08`, `SCL`; CDSE distinguishes
asset resolution (such as `B04_10m`). Do not assume those asset names are interchangeable.
Inspect `raster:bands`, product XML and the processing baseline: the live Earth Search
2023 item in this review reported scale 0.0001 and offset -0.1. The corresponding
Planetary Computer asset did not expose `raster:bands`, so its calibration must be
resolved from product metadata; a missing offset is not evidence of zero offset.

This illustrative loader requires selected, verified items and explicit calibration:

```python
import odc.stac

# `items` comes from a bounded Planetary Computer search.
# Pixel acquisition is lazy and restricted to this small bbox.
data = odc.stac.load(items, bands=['B04', 'B08', 'SCL'],
    bbox=[-122.405, 37.700, -122.400, 37.705],
    crs='EPSG:32610', resolution=10,
    chunks={'x': 256, 'y': 256},
    resampling={'B04': 'bilinear', 'B08': 'bilinear', 'SCL': 'nearest'})
valid = data.SCL.isin([4, 5, 6]) & (data.B04 != 0) & (data.B08 != 0)
# Read scale/offset per selected product; do not assume odc.stac applied them.
# For products with different calibration, calibrate each scene before compositing.
```

SCL 4/5/6 keeps vegetation/bare soil/water conservatively. Other studies may retain
class 2/7 or snow; state the rule. SCL is 20 m, so nearest-neighbor resampling to 10 m
does not create 10 m cloud information. QA60 is masked for 2022-01-25 through
2024-02-28 in the Earth Engine harmonized archive and is not suitable for that interval.

## Spectral indices

Use `spectral_indices` from the bundled raster helper on aligned, QA-masked physical
reflectance. NBR conventionally uses SWIR2 (Sentinel B12), while NDBI/MNDWI use SWIR1
(B11). NDWI here means the green/NIR McFeeters definition, not the NIR/SWIR moisture
index. An index threshold is a candidate mask requiring field/independent validation.

```python
from raster_workflows import spectral_indices
# Six arrays with known reflectance units and identical spatial grid:
indices = spectral_indices(blue, green, red, nir, swir1, swir2)
```

Avoid unsigned subtraction, arbitrary epsilon denominators and `nan_to_num` on
science outputs. A zero NDVI is a valid observation, not a nodata sentinel.

## Earth Engine Sentinel time series

Authenticate once, initialize a registered project, and use the collection's documented
band names (`B4`, not `B04`). The following is a credential-dependent template:

```python
import ee
import pandas as pd
# ee.Authenticate()  # interactive setup, then persist credentials securely
ee.Initialize(project='your-registered-project')
roi = ee.Geometry.Point([-122.4, 37.7]).buffer(1000)

def prepare_s2(image):
    scl = image.select('SCL')
    keep = scl.eq(4).Or(scl.eq(5)).Or(scl.eq(6))
    red = image.select('B4').multiply(0.0001)
    nir = image.select('B8').multiply(0.0001)
    ndvi = nir.subtract(red).divide(nir.add(red)).rename('NDVI')
    return ndvi.updateMask(keep.And(nir.add(red).neq(0))).copyProperties(
        image, ['system:time_start'])

images = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
          .filterBounds(roi).filterDate('2023-06-01', '2023-07-01')
          .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)).map(prepare_s2))

def summarize(image):
    summary = image.reduceRegion(reducer=ee.Reducer.mean(), geometry=roi,
                                 scale=10, maxPixels=1000000)
    return ee.Feature(None, {'date': image.date().format('YYYY-MM-dd'),
                             'ndvi': summary.get('NDVI')})

# Small bounded interval only. Export a table for large series.
series = ee.FeatureCollection(images.map(summarize)).getInfo()
df = pd.DataFrame([f['properties'] for f in series['features']])
```

The end date is exclusive; keep null reductions and observation counts rather than
imputing zero. Mean over the ROI is different from sampling its centroid. Cloud/QA
masking changes spatial support across dates. `getInfo` downloads results synchronously.
Export construction is not execution: call `task.start()` only when the user intends
to create the remote output, then inspect completion/error status.

## Landsat Collection 2 surface reflectance and temperature

The `LANDSAT/LC08/C02/T1_L2` product supplies calibrated surface temperature after
`ST_B10 * 0.00341802 + 149.0` (Kelvin); subtract 273.15 for Celsius. Do not apply
another brightness-temperature/emissivity correction to this surface-temperature
product. Some L2SR images have masked thermal bands; require `PROCESSING_LEVEL=L2SP`
for temperature analysis and inspect ST QA/emissivity gaps.

```python
def prepare_landsat(image):
    # QA_PIXEL bits 0..5: fill, dilated cloud, cirrus, cloud, shadow, snow.
    keep = image.select('QA_PIXEL').bitwiseAnd(63).eq(0).And(
        image.select('QA_RADSAT').eq(0))
    sr = image.select('SR_B.').multiply(0.0000275).add(-0.2)
    red, nir = sr.select('SR_B4'), sr.select('SR_B5')
    ndvi = nir.subtract(red).divide(nir.add(red)).rename('NDVI')
    ndvi = ndvi.updateMask(nir.add(red).neq(0))
    temperature = image.select('ST_B10').multiply(0.00341802).add(149).subtract(273.15).rename('LST_C')
    return image.addBands(sr, overwrite=True).addBands([ndvi, temperature]).updateMask(keep)
```

Earth Engine `normalizedDifference` masks pixels with negative input bands; this
can silently drop valid low-reflectance Collection 2 pixels after its -0.2 offset.
Explicit arithmetic makes that choice visible; handle physically implausible values
with a documented QC rule rather than silently clipping them.

## SAR

Determine whether the input is raw amplitude, intensity, calibrated linear sigma0,
gamma0, or dB before arithmetic. A raw GRD product needs calibration/geocoding and
terrain handling, not merely `10*log10(DN)`. Earth Engine `COPERNICUS/S1_GRD` is already
calibrated and terrain-corrected in dB; `S1_GRD_FLOAT` is linear power.

```python
import numpy as np

def power_to_db(power):
    power = np.ma.asarray(power, dtype='float64').filled(np.nan)
    out = np.full(power.shape, np.nan)
    np.log10(power, out=out, where=np.isfinite(power) & (power > 0))
    return 10 * out
```

For positive linear power, VV/VH becomes `VV_dB - VH_dB`. Dual-polarization
`4*VH/(VV+VH)` is a radar vegetation proxy, not calibrated biomass or soil moisture.
Speckle filtering must use a named implementation validated on linear power and
respect masks/edges. The former Gaussian “Lee approximation” was not a valid Lee
filter and is intentionally not retained as production code. Match orbit direction,
relative orbit, polarization and incidence angle when comparing acquisitions.

## Hyperspectral

`spectral.io.envi.open(header)` loads ENVI metadata; `.load()` materializes the cube
as rows, columns, bands. Verify wavelength units, monotonicity, bad-band flags,
reflectance scaling and nodata. A red-edge derivative needs wavelength spacing:

```python
import numpy as np

def red_edge_position(cube, wavelengths_nm):
    cube = np.ma.asarray(cube, dtype=float).filled(np.nan)
    wave = np.asarray(wavelengths_nm, dtype=float)
    if cube.ndim != 3 or cube.shape[-1] != wave.size or wave.size < 2:
        raise ValueError('Cube bands must match wavelength coordinates')
    if not np.isfinite(wave).all() or not np.all(np.diff(wave) > 0):
        raise ValueError('Wavelengths must be finite and strictly increasing')
    keep = np.flatnonzero((wave >= 680) & (wave <= 750))
    if keep.size < 2:
        raise ValueError('At least two red-edge bands are required')
    derivative = np.gradient(cube, wave, axis=-1)[..., keep]
    valid = np.isfinite(derivative).all(axis=-1)
    index = np.argmax(np.where(np.isfinite(derivative), derivative, -np.inf), axis=-1)
    return np.where(valid, wave[keep[index]], np.nan)
```

This estimates the sampled derivative maximum, not sub-band spectral precision.

## Atmospheric correction and pan-sharpening

Py6S requires the external 6S executable, measured geometry/atmosphere, a selected
spectral response and `s.atmos_corr = AtmosCorr.AtmosCorrLambertianFromRadiance(radiance)`
before a correction run. Coefficients act on radiance in the modeled units, not raw
DN. Calibrate first, and inspect correction outputs; a default `SixS().run()` is not
a sensor-specific surface-reflectance retrieval.

Pan-sharpening requires a real overlapping panchromatic band and grid/PSF alignment.
Sentinel-2 has no panchromatic band. Do not call an arbitrary per-band contrast
injection “Gram-Schmidt”; use a validated implementation and test spectral distortion.

Sources: [Sentinel-2 catalog](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED),
[Landsat L2](https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LC08_C02_T1_L2),
[normalizedDifference](https://developers.google.com/earth-engine/apidocs/ee-image-normalizeddifference),
[ODC loader](https://odc-stac.readthedocs.io/en/latest/_api/odc.stac.load.html),
[Sentinel-1 processing](https://developers.google.com/earth-engine/guides/sentinel1),
[Py6S parameters](https://py6s.readthedocs.io/en/latest/params.html).

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":6773,"sha256":"d66d7943321b24b9dfcdb856287ac5b0adbdad60a1fe8a0853f6c5849280a20f"} -->
````markdown
# Review scope and sources

Reviewed 2026-10-01. This skill contains broad geospatial references, not one package.
Every preexisting reference was read. Invalid scientific shortcuts were corrected
or replaced with bounded workflows; useful API fragments were retained where verified.

## Evidence boundaries

- The isolated Python 3.13 suite passed 43 tests. Synthetic checks cover masked
  indices/calibration, terrain with known planes, raster output metadata, classification
  masks/labels/CRS, refusal to overwrite existing files, and corrected local recipes.
- Public STAC GET searches at Planetary Computer, Earth Search and CDSE each returned
  two Sentinel-2 L2A items plus next-page links. Separate PySTAC Client searches followed
  pagination and bounded results to three items per catalog, checking collection/cloud
  filters. These are metadata tests, not imagery or authenticated download tests.
- A local ODC-STAC 0.5.3 load preserved raw DN values despite asset scale/offset metadata;
  callers must calibrate explicitly once. Real local COG, GeoParquet and Zarr 2 round trips,
  Dask raster/vector, Fiona, PyKrige, ESDA, MovingPandas, OSMnx and watershed checks passed.
- Desktop QGIS/ArcPy/GRASS/SAGA, native GDAL, R/Julia/Java/Go/Rust, GPUs and real-scene
  ML/physical calibration were not executed. Their examples are illustrative and
  use referenced current interfaces; source review is not runtime validation.
- No authenticated Earth Engine/CDS/Google/Mapbox/OpenWeather calls, service mutations,
  cloud exports, training jobs, commercial image orders or pretrained weights were used.

## Upstream contracts checked

| Surface | Source and result |
|---|---|
| Core GIS | [GeoPandas](https://geopandas.org/en/stable/docs/reference.html), [PyProj](https://pyproj4.github.io/pyproj/stable/api/transformer.html), [Rasterio masks](https://rasterio.readthedocs.io/en/stable/topics/masks.html): axis order, CRS transforms, nodata and array dimensions |
| Raster/COG | [GDAL COG](https://gdal.org/en/stable/drivers/raster/cog.html), [viewshed](https://gdal.org/en/stable/programs/gdal_viewshed.html): actual driver layout, projected coordinates and nodata limitation |
| STAC | [PySTAC Client](https://pystac-client.readthedocs.io/en/latest/api.html), [CDSE](https://documentation.dataspace.copernicus.eu/APIs/STAC.html), [Earth Search](https://element84.com/earth-search/): bounded iterator, pages, collection and asset names |
| Planetary Computer | [SDK signing source](https://github.com/microsoft/planetary-computer-sdk-for-python/blob/main/planetary_computer/sas.py): account/container SAS endpoint, expiry and item modifier |
| Sentinel/Landsat | [S2 SR](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED), [Landsat L2](https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LC08_C02_T1_L2), [normalizedDifference](https://developers.google.com/earth-engine/apidocs/ee-image-normalizeddifference), [SAR](https://developers.google.com/earth-engine/guides/sentinel1): QA, reflectance scales, thermal products, negative values and power/dB |
| Climate APIs | [CDS](https://cds.climate.copernicus.eu/how-to-api): PAT configuration, current API URL and data_format request |
| Other HTTP APIs | [Google](https://developers.google.com/maps/documentation/geocoding/guides-v3/requests-geocoding), [Mapbox](https://docs.mapbox.com/api/search/geocoding/), [OpenWeather](https://openweathermap.org/api/current), [Overpass](https://wiki.openstreetmap.org/wiki/Overpass_API): current routes, query keys, response status/shape and traversal limits |
| OSM services | [OSMnx](https://osmnx.readthedocs.io/en/stable/user-reference.html), [Nominatim policy](https://operations.osmfoundation.org/policies/nominatim/), [tile policy](https://operations.osmfoundation.org/policies/tiles/): 2.x names, free-flow times and service use boundaries |
| Cloud arrays | [ODC](https://odc-stac.readthedocs.io/en/latest/_api/odc.stac.load.html), [Rioxarray](https://corteva.github.io/rioxarray/stable/rioxarray.html), [Xarray Zarr](https://docs.xarray.dev/en/stable/generated/xarray.Dataset.to_zarr.html), [Dask-GeoPandas](https://dask-geopandas.readthedocs.io/en/stable/docs/reference/api/dask_geopandas.GeoDataFrame.spatial_shuffle.html): chunks, spatial shuffle, explicit store format |
| Specialist local APIs | [MovingPandas](https://movingpandas.readthedocs.io/en/main/api/trajectorysplitter.html), [PyKrige](https://geostat-framework.readthedocs.io/projects/pykrige/en/stable/generated/pykrige.ok.OrdinaryKriging.html), [SciPy MILP](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html): current constructors, variance and integer constraints |
| ML/GPU | [group splits](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupShuffleSplit.html), [SHAP](https://shap.readthedocs.io/en/latest/generated/shap.plots.beeswarm.html), [cuSpatial](https://docs.rapids.ai/api/cuspatial/stable/api_docs/spatial/), [PyTorch AMP](https://docs.pytorch.org/docs/stable/amp.html): output types, holdouts and current namespaces |
| Native GIS | [QGIS](https://docs.qgis.org/4.2/en/docs/pyqgis_developer_cookbook/plugins/plugins.html), [ArcGIS viewshed](https://doc.esri.com/en/arcgis-pro/latest/tool-reference/spatial-analyst/viewshed.html), [GRASS](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html), [SAGA](https://saga-gis.sourceforge.io/saga_tool_doc/9.12.1/ta_morphometry_0.html): actual processing contracts |
| Languages | [sf](https://r-spatial.github.io/sf/reference/geos_unary.html), [terra](https://rspatial.github.io/terra/reference/extract.html), [ArchGDAL](https://yeesian.com/ArchGDAL.jl/latest/geometries/), [GeoStats](https://juliaearth.github.io/GeoStatsDocs/stable/interpolation/), [orb](https://pkg.go.dev/github.com/paulmach/orb/geo), [GeoRust](https://docs.rs/geo/latest/geo/), [Turf](https://turfjs.org/docs/api/interpolate): corrected method names, units and ownership boundaries |

The executed core stack included GeoPandas 1.2.0, Shapely 2.1.2, PyProj 3.8.0,
Rasterio 1.5.2, Rioxarray 0.23.0, Xarray 2026.9.0, Dask 2026.8.0,
Dask-GeoPandas 0.5.0, scikit-learn 1.9.1, OSMnx 2.1.1, PySTAC Client 0.9.0,
Planetary Computer 1.0.0, ODC-STAC 0.5.3, PyArrow 25.0.1, Zarr 3.4.0,
MovingPandas 0.23.0, PyKrige 1.7.3, ESDA 2.10.0 and rio-cogeo 7.0.3.
Upstream warnings concerned Rioxarray affine multiplication deprecation and the
absent optional Stone Soup smoother; the tested MovingPandas operations do not use it.

The core environment intentionally excludes heavy GPU/desktop/specialist stacks.
A package being importable or a synthetic check passing does not validate real-world
scientific accuracy, field transfer, calibration or service availability.

````

<a id="resource-3e66f75f284c34d2"></a>

### `references/scientific-domains.md`

<!-- embedded-resource: {"path":"references/scientific-domains.md","encoding":"utf-8","bytes":6593,"sha256":"8d42bd1463beeac8db7c7a85777881b8709a8d1eb949c3ca4df4c632414c56ef"} -->
````markdown
# Scientific domain workflows

These are domain-specific workflows and illustrative recipes, not calibrated
predictive models. Inputs must have known spatial/temporal support, units, masks and
provenance. See [review.md](review.md) for execution boundaries.

## Marine and coastal

For coastal vulnerability, align DEM/bathymetry, shoreline, wave statistics and
sea-level scenarios to compatible horizontal/vertical datums. State whether height
is orthometric, ellipsoidal or tide-referenced. Define exposure and vulnerability
separately; arbitrary weighted overlays do not estimate inundation probability.
Sensitivity-test any expert weights and validate against independent coastal events.

Benthic habitat mapping combines bathymetry, backscatter, slope/rugosity and labeled
surveys. Derive slope using physical cell dimensions. Backscatter depends on sensor,
incidence angle and calibration; thresholds such as -15 dB are not portable habitat
labels. Use spatially withheld surveys and class uncertainty, and keep unsurveyed or
out-of-domain cells explicitly unknown. CHM-style DSM-minus-DEM processing is not
substitute bathymetric datum reconciliation.

## Atmospheric and climate data

ERA5 2 m temperature is Kelvin; convert to Celsius for that variable. Total
precipitation accumulation has dataset-specific time support and units. Summing
hourly temperature or already accumulated precipitation produces invalid metrics.
Inspect coordinates before slicing: ERA5 latitude often decreases, and current files
may use `valid_time` rather than `time`.

```python
import xarray as xr

def subset_temperature(ds, west, south, east, north):
    latitude = ds.latitude
    bounds = slice(north, south) if latitude[0] > latitude[-1] else slice(south, north)
    roi = ds.sel(latitude=bounds, longitude=slice(west, east))
    time = 'valid_time' if 'valid_time' in roi.coords else 'time'
    # This recipe assumes longitude convention already matches the bbox.
    return (roi.t2m - 273.15).resample({time: 'MS'}).mean()
```

Do not label a z-score of rainfall as SPI. SPI requires a documented accumulation
window, reference climatology, fitted distribution including zero precipitation,
seasonal handling and out-of-sample validation. For rasters, select a single time,
set spatial dimensions/CRS from metadata and preserve nodata before `rio.to_raster`.

For PM2.5 kriging, transform sensors to a justified metric CRS first; `1000` means
metres only in that coordinate system. Check station calibration/time alignment,
variogram fit, duplicate coordinates, spatial holdouts and uncertainty. Use
`OrdinaryKriging(..., coordinates_type='euclidean')` on projected coordinates;
geographic mode has different longitude/latitude assumptions. Kriging variance is
conditional on the fitted covariance model, not all measurement/model uncertainty.

## Hydrology

1. Select a hydrologically appropriate DEM with known vertical/horizontal units;
   assess voids, artifacts, bridges/culverts and true depressions.
2. Choose justified filling/breaching, then a named D8 or MFD implementation.
   D8 compares elevation drop divided by neighbour distance, including diagonals.
3. Compute accumulation and retain its units (cells versus contributing area).
4. Snap the outlet to a justified stream cell, preserving original and snapped
   locations. `rasterio.transform.rowcol(transform, x, y)` returns row,column;
   applying the inverse affine directly yields column,row.
5. Delineate and verify basin closure/connectivity, known hydrography and edge effects.

Use established hydrology implementations rather than an incomplete homemade D8 loop.
For an initialized GRASS location/mapset with matching projected DEM (illustrative):

```python
import grass.script as gs
gs.run_command('g.region', raster='dem', align='dem')
gs.run_command('r.watershed', elevation='dem', accumulation='accumulation',
               drainage='drainage', threshold=1000, flags='s')
# flags='s' selects single-flow-direction; threshold is a model choice, not universal.
```

Inspect GRASS drainage conventions before supplying directions to another tool.
The [r.watershed manual](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html)
describes its depression/edge treatment and output meaning.

A flat-water “bathtub” map is only a screening scenario. It requires a water level
in the DEM's vertical datum and a source-connectivity model; it does not estimate a
return period, velocity, drainage response or hydraulic hazard. Validate against
calibrated hydrodynamic modeling and observations before any operational use.

## Agriculture

For crop condition, compare QA-masked NDVI/EVI time series to a locally matched crop,
phenological stage and historical baseline. Record valid observation counts,
compositing interval and missingness. NDVI maximum alone cannot infer tonnes/ha.
Fit yield against measured harvest data with field/year holdouts and uncertainty.

For precision agriculture, align soil chemistry, yield, crop demand and application
history; standardize features before exploratory clustering. KMeans labels are
management-zone candidates, not fertilizer prescriptions. Nutrient recommendations
need locally calibrated agronomic response models, unit reconciliation and applicable
constraints. A yield value in tonnes/ha multiplied by a kg/kg coefficient needs the
explicit tonne-to-kg conversion and does not account for existing soil supply.

## Forestry

Validate DSM/DEM grids and vertical datums before deriving canopy height. At each
survey plot, report valid-cell fraction and physically justified height/cover metrics.
Biomass requires a calibrated allometric/model relation with species, plot design,
units and transfer limits; arbitrary powers of height/cover are not tonnes.

Change detection compares co-registered, seasonally comparable, calibrated imagery
with joint valid support. An NDVI decrease is a vegetation-change candidate, not
proof of deforestation: drought, harvest, cloud/shadow and fire can look similar.
Confirm with independent labels/multitemporal evidence. Derive area from the affine
determinant in a suitable metric/equal-area CRS, not a fixed 900 m² assumption.

Sources: [ERA5 single levels](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels),
[PyKrige](https://geostat-framework.readthedocs.io/projects/pykrige/en/stable/generated/pykrige.ok.OrdinaryKriging.html),
[Rasterio transforms](https://rasterio.readthedocs.io/en/stable/topics/transforms.html),
[GRASS hydrology](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html).

````

<a id="resource-acebbd57d661646b"></a>

### `references/specialized-topics.md`

<!-- embedded-resource: {"path":"references/specialized-topics.md","encoding":"utf-8","bytes":10733,"sha256":"418091a59ed796dce2b52e7a21345084a37e6cd3cd375187c927432372e1724a"} -->
````markdown
# Specialized Topics

Geostatistics, optimization, privacy and provenance. Reviewed 2026-10-01. Data-dependent fragments remain illustrative; small numerical functions are exercised by the recipe suite. All Euclidean coordinates below require a suitable metric CRS.

## Geostatistics

### Variogram Analysis

```python
import numpy as np
from scipy.spatial.distance import pdist, squareform
import matplotlib.pyplot as plt

def empirical_variogram(points, values, max_lag=None, n_lags=15):
    """
    Calculate empirical variogram.
    """
    points = np.asarray(points, dtype=float)
    values = np.asarray(values, dtype=float)
    if points.ndim != 2 or values.shape != (len(points),) or len(points) < 2:
        raise ValueError('At least two points with one value each are required')
    if not np.isfinite(points).all() or not np.isfinite(values).all():
        raise ValueError('Inputs must be finite')
    distances = pdist(points)  # unique unordered pairs; no self-pairs
    differences = pdist(values[:, None], metric='sqeuclidean')
    max_lag = distances.max() / 2 if max_lag is None else max_lag
    if not np.isfinite(max_lag) or max_lag <= 0 or n_lags < 1:
        raise ValueError('Positive finite maximum lag and positive lag count required')
    edges = np.linspace(0, max_lag, n_lags + 1)
    centers, semivariance = [], []
    for i, (low, high) in enumerate(zip(edges[:-1], edges[1:])):
        keep = (distances >= low) & ((distances <= high) if i == n_lags - 1 else (distances < high))
        if keep.any():
            centers.append(distances[keep].mean())
            semivariance.append(0.5 * differences[keep].mean())
    return np.asarray(centers), np.asarray(semivariance)

# Fit variogram model
def fit_variogram_model(lags, gammas, model='spherical'):
    """
    Fit theoretical variogram model.
    """
    from scipy.optimize import curve_fit

    def spherical(h, nugget, sill, range_):
        """Spherical model; sill argument is partial sill, total sill=nugget+sill."""
        h = np.asarray(h)
        gamma = np.where(h < range_,
                        nugget + sill * (1.5 * h/range_ - 0.5 * (h/range_)**3),
                        nugget + sill)
        return gamma

    def exponential(h, nugget, sill, range_):
        """Exponential model."""
        return nugget + sill * (1 - np.exp(-3 * h / range_))

    def gaussian(h, nugget, sill, range_):
        """Gaussian model."""
        return nugget + sill * (1 - np.exp(-3 * (h/range_)**2))

    models = {
        'spherical': spherical,
        'exponential': exponential,
        'gaussian': gaussian
    }

    # Fit model
    popt, _ = curve_fit(models[model], lags, gammas,
                        p0=[np.min(gammas), np.max(gammas), np.max(lags)/2],
                        bounds=([0, 0, 1e-12], [np.inf, np.inf, np.inf]))

    return popt, models[model]
```

### Kriging Interpolation

```python
from pykrige.ok import OrdinaryKriging
import numpy as np

def ordinary_kriging(x, y, z, grid_resolution=100):
    """
    Perform ordinary kriging interpolation.
    """
    # Create grid
    gridx = np.linspace(x.min(), x.max(), grid_resolution)
    gridy = np.linspace(y.min(), y.max(), grid_resolution)

    # Fit variogram
    OK = OrdinaryKriging(
        x, y, z,
        variogram_model='spherical',
        verbose=False,
        enable_plotting=False,
        coordinates_type='euclidean',
    )

    # Interpolate
    zinterp, sigmasq = OK.execute('grid', gridx, gridy)

    return zinterp, sigmasq, gridx, gridy

# Cross-validation
def kriging_cross_validation(x, y, z, groups, n_folds=5):
    """
    Perform k-fold cross-validation for kriging.
    """
    from sklearn.model_selection import GroupKFold

    kf = GroupKFold(n_splits=n_folds)
    errors = []

    for train_idx, test_idx in kf.split(z, groups=groups):
        # Train
        OK = OrdinaryKriging(
            x[train_idx], y[train_idx], z[train_idx],
            variogram_model='spherical',
            verbose=False
        )

        # Predict at test locations
        predictions, _ = OK.execute('points',
                                    x[test_idx], y[test_idx])

        # Calculate error
        rmse = np.sqrt(np.mean((predictions - z[test_idx])**2))
        errors.append(rmse)

    return np.mean(errors), np.std(errors)
```

## Spatial Optimization

### Location-allocation: explicit p-median formulation

SLSQP over thresholded fractional variables is not a binary facility solver. For a
small candidate set, use binary open-site variables `y_j` and assignment variables
`x_ij`, minimize `sum(demand_i * cost_ij * x_ij)`, and constrain:

- `sum_j x_ij = 1` for every demand point;
- `x_ij <= y_j`;
- `sum_j y_j = p`;
- all variables in {0,1}.

Use `scipy.optimize.milp` with `integrality=1`, `Bounds(0, 1)` and explicit
`LinearConstraint` objects, then require solver success and verify feasibility,
objective and chosen site count. Costs may be network travel times, not straight-line
distance; unreachable pairs must be prohibited. Weighted demand needs explicit units.
KMeans/snapping is a heuristic and can select duplicate sites.

### Routing optimization

For a small connected undirected road graph, build a shortest-path metric closure
before a TSP heuristic. `G[current][candidate]` assumes a direct edge and fails on
ordinary sparse road graphs. NetworkX `traveling_salesman_problem(G, nodes=stops,
weight='length', cycle=True)` computes a closure and expands the tour back onto
original graph paths. Report it as approximate; repeated intermediate nodes are
normal. Directed routing needs strong reachability and a compatible heuristic.

Vehicle routing additionally constrains capacity, depot starts/ends, customer demand,
service time, time windows and fleet. Cluster-first routes that never inspect a
`capacity` argument are not a capacity-constrained VRP solution. Use an appropriate
routing optimizer and verify each route against the constraints afterward.

## Ethics and Privacy

### Privacy-preserving geospatial analysis

Independent metre-scale noise added directly to longitude/latitude is dimensionally
wrong and does not establish a privacy guarantee. Define protected units, adjacency,
release mechanism, sensitivity and composition before claiming differential privacy.
Use a reviewed mechanism appropriate to location data and a threat model; geographic
projection/extent and side information matter. For descriptive maps, aggregate to
justified cells and suppress sparse groups, while reporting that aggregation alone
does not prove anonymity.

Line simplification is not k-anonymity: it does not create k indistinguishable people
or protect sensitive places. Audit re-identification risk and consent/access controls;
preserve sensitive raw trajectories separately from permitted outputs.

### Data Provenance

```python
# Track geospatial data lineage
import pandas as pd

class DataLineage:
    def __init__(self):
        self.history = []

    def record_transformation(self, input_data, operation, output_data, params):
        """Record data transformation."""
        record = {
            'timestamp': pd.Timestamp.now(),
            'input': input_data,
            'operation': operation,
            'output': output_data,
            'parameters': params
        }
        self.history.append(record)

    def get_lineage(self, data_id):
        """Traverse recorded edges without infinite recursion on cycles."""
        lineage, seen, pending = [], set(), [data_id]
        while pending:
            current = pending.pop()
            if current in seen:
                continue
            seen.add(current)
            for record in self.history:
                if record['output'] == current:
                    lineage.append(record)
                    pending.append(record['input'])
        return lineage
```

## Best Practices

### Reproducible Research

```python
# Use environment.yml for dependencies
# environment.yml:
"""
name: geomaster
dependencies:
  - python=3.13
  - geopandas
  - rasterio
  - scikit-learn
  - pip
  - pip:
    - torchgeo
"""

# Capture session info
def capture_environment():
    """Capture software and data versions."""
    import platform
    import geopandas as gpd
    import rasterio
    import numpy as np
    import pandas as pd

    info = {
        'os': platform.platform(),
        'python': platform.python_version(),
        'geopandas': gpd.__version__,
        'rasterio': rasterio.__version__,
        'numpy': np.__version__,
        'pandas': pd.__version__,
        'timestamp': pd.Timestamp.now()
    }

    return info

# Save with output
import json
with open('processing_info.json', 'w') as f:
    json.dump(capture_environment(), f, indent=2, default=str)
```

### Code Organization

```python
# Project structure
"""
project/
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
├── notebooks/
├── src/
│   ├── __init__.py
│   ├── data_loading.py
│   ├── preprocessing.py
│   ├── analysis.py
│   └── visualization.py
├── tests/
├── config.yaml
└── README.md
"""

# Configuration management
import yaml

with open('config.yaml') as f:
    config = yaml.safe_load(f)

# Access parameters
crs = config['projection']['output_crs']
resolution = config['data']['resolution']
```

### Performance Optimization

```python
# Memory profiling
import memory_profiler

@memory_profiler.profile
def process_large_dataset(data_path):
    """Profile memory usage."""
    data = load_data(data_path)
    result = process(data)
    return result

# Vectorization vs loops
# BAD: Iterating rows
for idx, row in gdf.iterrows():
    gdf.loc[idx, 'buffer'] = row.geometry.buffer(100)

# GOOD: Vectorized
gdf['buffer'] = gdf.geometry.buffer(100)

# Chunked processing
def process_in_chunks(gdf, func, chunk_size=1000):
    """Process GeoDataFrame in chunks."""
    results = []
    for i in range(0, len(gdf), chunk_size):
        chunk = gdf.iloc[i:i+chunk_size]
        result = func(chunk)
        results.append(result)
    return pd.concat(results)
```

For more code examples, see [code-examples.md](code-examples.md).

Sources: [SciPy MILP](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html), [PyKrige](https://geostat-framework.readthedocs.io/projects/pykrige/en/stable/generated/pykrige.ok.OrdinaryKriging.html), [NetworkX TSP](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.approximation.traveling_salesman.traveling_salesman_problem.html), [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html).

````

<a id="resource-659ba13304b073f0"></a>

### `references/troubleshooting.md`

<!-- embedded-resource: {"path":"references/troubleshooting.md","encoding":"utf-8","bytes":6539,"sha256":"f6179065efbdd9906450ea10f3b875d65050256cc5591957ddc31ebf9dc1d0d7"} -->
````markdown
# GeoMaster troubleshooting

Reviewed 2026-10-01. Diagnose the specific contract before changing data. Preserve
original inputs and report excluded/changed records.

## Installation and ABI

Use one coherent wheel or conda-forge stack. Rasterio wheels bundle GDAL; they do
not supply `from osgeo import gdal` or every native driver. Building GDAL bindings
requires compatible native GDAL and headers. Avoid unverified third-party wheel
indexes or mixing independently built GEOS/GDAL/PROJ binaries into one environment.
Use the official package installation guides and capture actual runtime versions.

```python
import sys, rasterio, geopandas, pyproj
print(sys.version)
print('GeoPandas', geopandas.__version__)
print('Rasterio', rasterio.__version__, 'GDAL', rasterio.__gdal_version__)
print('PyProj', pyproj.__version__, 'PROJ', pyproj.proj_version_str)
```

`gdal.VersionInfo('PROJ')` is not the way to query the PROJ version.
QGIS/ArcPy/GRASS need their application environment; `pip install` is not a substitute
for native runtime initialization or a licensed ArcGIS installation.

## CRS and units

- Unknown CRS: retrieve authoritative metadata. Plausible lon/lat bounds do not prove
  EPSG:4326, and `estimate_utm_crs()` cannot infer an unknown source CRS.
- `set_crs` assigns a label without moving points; `to_crs` transforms known coordinates.
- Use `Transformer.from_crs(..., always_xy=True)` for explicit x/y order and
  `errcheck=True` for failures. `always_z` is not a Transformer option.
- `GeoDataFrame.to_crs` has no `geometry_precision` argument. Simplification/precision
  reduction changes geometry and must be an explicit separate operation in known units.
- Check area of use, units, datum epochs and transformation grids. A round trip is a
  numerical consistency check, not proof of geographic accuracy.

```python
from pyproj import Transformer, Geod

forward = Transformer.from_crs(4326, 32610, always_xy=True)
inverse = Transformer.from_crs(32610, 4326, always_xy=True)
x, y = forward.transform(-122.4, 37.7, errcheck=True)
lon2, lat2 = inverse.transform(x, y, errcheck=True)
_, _, roundtrip_metres = Geod(ellps='WGS84').inv(-122.4, 37.7, lon2, lat2)
assert roundtrip_metres < 0.001
```

Do not measure geographic-coordinate `.distance()` then print the degree result as metres.

## Geometry failures

```python
report = {'missing': int(gdf.geometry.isna().sum()),
          'empty': int(gdf.geometry.is_empty.sum()),
          'invalid': int((~gdf.geometry.is_valid & gdf.geometry.notna()).sum()),
          'types': gdf.geom_type.value_counts().to_dict()}
repaired = gdf.copy()
repaired.geometry = repaired.geometry.make_valid()
```

Inspect the repair: it can split polygons or produce GeometryCollections/lines.
Compare area/type/count against the original and retain failed features separately.
`buffer(0)` is not a guaranteed equivalent repair. Missing and empty geometries are
different; `.is_empty` does not identify every null geometry. `.x`/`.y` apply to
points, not arbitrary polygons/lines.

Spatial join predicates encode meaning: `within` excludes boundary points,
`intersects` includes them. Nearest joins need suitable projected units and may return
multiple equidistant matches. Indexing accelerates candidates but does not fix wrong
CRS or unwanted duplicate matches.

## Memory and storage

Read windows or use `rioxarray.open_rasterio(..., chunks=...)`. Dask has no
`array.from_rasterio`. A lazy object can still force a full in-memory array via
`.values`, `.compute()` or output drivers. Bound spatial extent as well as chunk size.
Global statistics and focal filters must be independent of arbitrary chunk boundaries.

Rasterio mask/crop returns a new affine transform. Update height/width/transform
when writing cropped/resampled data. Store arrays as `(bands, rows, columns)`;
`dst.write(array, 1)` expects a 2D single-band array, while `dst.write(array)` expects
3D. Update dtype/count/nodata together. Categorical outputs must not inherit NaN
nodata in an integer dtype or a reflectance nodata code that collides with a class.

Compression and tiling do not certify a COG. Use the COG driver or rio-cogeo, then
validate. Zarr v3 removed `DirectoryStore`; use `LocalStore` or an Xarray path with
explicit format. In GeoParquet, pandas `index=True` is not a spatial index.

## Optical/SAR data

Band positions are not universal Sentinel names. Inspect descriptions/assets and
record the stack manifest. Separate optical DN calibration from SCL categorical
codes; do not scale QA bands. Apply product-specific additive offsets before ratios,
and physical reflectance before EVI/SAVI. Unsigned subtraction can wrap.

```python
import numpy as np
# NumPy SCL array: invalid is True for the listed classes.
invalid = np.isin(scl_array, [0, 1, 3, 8, 9, 10])
# Earth Engine equivalent uses image remap or explicit comparisons, not .isin().
keep = scl_image.eq(4).Or(scl_image.eq(5)).Or(scl_image.eq(6))
clean = ee_image.updateMask(keep)
```

Decide separately how to treat dark/unclassified/snow cells. Scene cloud percentage
is not a per-pixel mask. QA60 has a documented historical gap in harmonized S2 SR;
use SCL or a suitable supported cloud product for that interval.

SAR dB inputs must not be passed through `10*log10` again. Calibrate raw inputs before
linear power ratios; handle nonpositive/masked cells. A VV/VH ratio is not a measured
soil-moisture fraction.

## API and result debugging

- Empty STAC search: inspect bbox order, dates, collection IDs, item geometry and
  filter extension support. Use `.items()`; `limit` is a page size.
- Expired Planetary Computer URLs: re-sign near access time; retain unsigned item
  provenance. Missing calibration metadata requires product-level verification.
- Earth Engine: authenticate, register/initialize the correct project, keep server-side
  objects server-side, and inspect export task status. Constructor success is not output.
- CDS: current PAT configuration and dataset terms are required. Use `data_format`
  and the download form's current generated request.
- Google geocoder: HTTP200 with non-OK JSON status is a service error/empty result,
  not a usable first location. Keep ambiguity rather than silently selecting a result.
- OSM services: comply with documented use limits and identity; do not retry tight
  loops or mistake timeout/partial results for a complete AOI.

See [data-sources.md](data-sources.md) for reviewed endpoints and official links;
[core-libraries.md](core-libraries.md) for current local APIs.

````

<a id="resource-1033e659e4ec7541"></a>

### `scripts/raster_workflows.py`

<!-- embedded-resource: {"path":"scripts/raster_workflows.py","encoding":"utf-8","bytes":8011,"sha256":"084a14749d8d42863051ae7a92fc67d87c75c2c3eb680cf06243aa61c57dd8de"} -->
````python
"""Small, in-memory geospatial recipes; caller supplies scientific provenance.

Import from the skill's scripts directory. No downloads or model fitting occur on import.
"""
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import rasterize


def as_float(values):
    """Preserve masked cells and nonfinite values as NaN before arithmetic."""
    return np.ma.asarray(values, dtype=np.float64).filled(np.nan)


def ratio(numerator, denominator):
    numerator, denominator = np.broadcast_arrays(as_float(numerator), as_float(denominator))
    result = np.full(numerator.shape, np.nan)
    valid = np.isfinite(numerator) & np.isfinite(denominator) & (denominator != 0)
    np.divide(numerator, denominator, out=result, where=valid)
    return result


def normalized_difference(a, b):
    a, b = as_float(a), as_float(b)
    if a.shape != b.shape:
        raise ValueError('Bands must have identical shapes on a verified common grid')
    return ratio(a - b, a + b)


def spectral_indices(blue, green, red, nir, swir1, swir2):
    """Input is aligned, masked physical reflectance, NOT unscaled digital numbers."""
    bands = [as_float(x) for x in (blue, green, red, nir, swir1, swir2)]
    if len({x.shape for x in bands}) != 1:
        raise ValueError('Bands must have identical shapes')
    blue, green, red, nir, swir1, swir2 = bands
    return {
        'NDVI': normalized_difference(nir, red),
        'EVI': 2.5 * ratio(nir - red, nir + 6 * red - 7.5 * blue + 1),
        'SAVI': 1.5 * ratio(nir - red, nir + red + 0.5),
        'NDWI': normalized_difference(green, nir),
        'MNDWI': normalized_difference(green, swir1),
        'NBR': normalized_difference(nir, swir2),
        'NDBI': normalized_difference(swir1, nir),
    }


def terrain_metrics(dem, transform, crs, *, azimuth=315, altitude=45):
    """Finite-difference slope/aspect/hillshade for north-up metric DEMs.

    Elevations MUST be metres. Aspect is downslope, clockwise from north; flat
    pixels have undefined (NaN) aspect. This is not a hydrological flow algorithm.
    """
    from pyproj import CRS
    crs = CRS.from_user_input(crs)
    if not crs.is_projected or any(abs(a.unit_conversion_factor - 1) > 1e-12 for a in crs.axis_info[:2]):
        raise ValueError('A projected CRS with metre horizontal units is required')
    if not np.isfinite(tuple(transform)).all() or transform.b != 0 or transform.d != 0 or transform.a <= 0 or transform.e >= 0:
        raise ValueError('A finite north-up, unrotated transform is required')
    if not np.isfinite([azimuth, altitude]).all() or not 0 <= altitude <= 90:
        raise ValueError('Finite azimuth and altitude in [0, 90] required')
    z = as_float(dem)
    if z.ndim != 2 or min(z.shape) < 2:
        raise ValueError('DEM must be a two-dimensional array with at least 2 cells per axis')
    dz_dy, dz_dx = np.gradient(z, transform.e, transform.a)
    norm = np.hypot(dz_dx, dz_dy)
    slope = np.arctan(norm)
    aspect = np.mod(np.arctan2(-dz_dx, -dz_dy), 2 * np.pi)
    az, alt = np.deg2rad([azimuth, altitude])
    shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    valid = np.isfinite(z) & np.isfinite(norm)
    return (np.where(valid, np.rad2deg(slope), np.nan),
            np.where(valid & (norm > 0), np.rad2deg(aspect), np.nan),
            np.where(valid, np.clip(shade, 0, 1), np.nan))


def write_ndvi(input_path, output_path, *, red_band, nir_band, scale, offset):
    """Verified stack band indices and provider-specific common scale/offset required.

    Input mask must already incorporate cloud/shadow QA. Rasterio does not infer
    Sentinel band positions. A supplied scale/offset is applied exactly once.
    """
    if Path(output_path).exists() or Path(output_path).is_symlink():
        raise ValueError('Output already exists; select a new path')
    if red_band == nir_band:
        raise ValueError('Red and NIR must be distinct bands')
    if Path(input_path).resolve() == Path(output_path).resolve():
        raise ValueError('Input and output paths must differ')
    if not np.isfinite([scale, offset]).all() or scale <= 0:
        raise ValueError('Scale must be positive and scale/offset must be finite')
    with rasterio.open(input_path) as src:
        if src.crs is None:
            raise ValueError('Input CRS is missing')
        for band in (red_band, nir_band):
            if isinstance(band, bool) or not isinstance(band, int) or not 1 <= band <= src.count:
                raise ValueError('Band positions are one-based integers within the stack')
        red = src.read(red_band, masked=True).astype('float64') * scale + offset
        nir = src.read(nir_band, masked=True).astype('float64') * scale + offset
        result = normalized_difference(nir, red).astype('float32')
        profile = src.profile.copy()
    profile.update(driver='GTiff', count=1, dtype='float32', nodata=np.nan)
    with rasterio.open(output_path, 'w', **profile) as dst:
        dst.write(result, 1)
        dst.set_band_description(1, 'NDVI')
    return result


def classify_imagery(raster_path, training_gdf, output_path, *, random_state=42):
    """Small in-memory RF fit/predict recipe. Accuracy must be assessed separately.

    Reject overlapping training pixel centres and require labels 1..65534; 0 is output
    nodata. Align labels to raster CRS, preserve masks, and return the fitted model.
    """
    from sklearn.ensemble import RandomForestClassifier
    if Path(output_path).exists() or Path(output_path).is_symlink():
        raise ValueError('Output already exists; select a new path')
    if Path(raster_path).resolve() == Path(output_path).resolve():
        raise ValueError('Input and output paths must differ')
    with rasterio.open(raster_path) as src:
        if src.crs is None or training_gdf.crs is None:
            raise ValueError('Both raster and training data need known CRS')
        if training_gdf.empty or training_gdf.geometry.isna().any() or training_gdf.geometry.is_empty.any() or not training_gdf.is_valid.all():
            raise ValueError('Training geometries must be nonempty and valid')
        if not training_gdf.geom_type.isin(['Polygon', 'MultiPolygon']).all():
            raise ValueError('Training geometries must be polygons')
        labels = np.asarray(training_gdf['class_id'], dtype=float)
        if not np.isfinite(labels).all() or np.any(labels != np.floor(labels)) or np.any((labels < 1) | (labels > 65534)):
            raise ValueError('class_id must be an integer from 1 to 65534')
        training = training_gdf.to_crs(src.crs)
        image = as_float(src.read(masked=True))
        valid = np.isfinite(image).all(axis=0)
        targets = np.zeros(image.shape[1:], dtype='uint16')
        occupied = np.zeros_like(targets, dtype=bool)
        for geom, label in zip(training.geometry, labels):
            cells = rasterize([(geom, 1)], out_shape=targets.shape, transform=src.transform, dtype='uint8').astype(bool)
            if not np.any(cells & valid):
                raise ValueError('A training polygon contains no valid pixel centres')
            if np.any(occupied & cells):
                raise ValueError('Training polygons overlap at raster pixel centres')
            occupied |= cells
            targets[cells] = int(label)
        train_mask = occupied & valid
        if np.unique(targets[train_mask]).size < 2:
            raise ValueError('At least two observed classes are required')
        model = RandomForestClassifier(n_estimators=100, random_state=random_state, n_jobs=1)
        model.fit(image[:, train_mask].T, targets[train_mask])
        prediction = np.zeros(targets.shape, dtype='uint16')
        prediction[valid] = model.predict(image[:, valid].T)
        profile = src.profile.copy()
    profile.update(driver='GTiff', dtype='uint16', nodata=0, count=1)
    with rasterio.open(output_path, 'w', **profile) as dst:
        dst.write(prediction, 1)
    return model

````
