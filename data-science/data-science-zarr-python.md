---
name: data-science-zarr-python
description: "Stores and queries chunked N-D scientific arrays with Zarr-Python 3, including codecs, sharding, S3/GCS storage, and NumPy/Dask/Xarray integration. Use for array layout, bounded I/O, format migration, or scientific metadata preservation."
relations: "bioinformatics-anndata, data-science-dask, data-science-polars, data-science-vaex"
metadata:
  category: "data-science"
  display-name: "Zarr Python"
  source-file: "data-science/data-science-zarr-python.md"
  updated: "2026-10-20"
  color: "#0369A1"
  vibe: "Stores and queries chunked N-D scientific arrays with Zarr-Python 3, including codecs, sharding, S3/GCS storage, and NumPy/Dask/Xarray integration."
---

# Zarr Python

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize data-science-zarr-python --output /tmp/data-science-zarr-python-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for chunked scientific arrays, hierarchical stores, codecs, sharding, partial reads,
cloud object storage, and NumPy/Dask/Xarray interoperability. This community guide targets
**Zarr-Python 3.4.0**, released **2026-09-15**, with Python 3.12+. The package version and
on-disk format are separate: this release reads/writes formats 2 and 3; new arrays default
to format 3. Keep downstream packages that require `zarr<3` in their own environments.

## Install

```bash
uv pip install "zarr==3.4.0" "numpy==2.5.3"
# Optional remote backends and migration CLI:
uv pip install "zarr[remote,cli]==3.4.0" "fsspec==2026.9.0" "s3fs==2026.9.0" "gcsfs==2026.8.1"
```

Commit the project's resolved lockfile. Optional integration versions exercised here:
Dask 2026.8.0, Xarray 2026.9.0, h5py 3.16.0, NumCodecs 0.17.0, obstore 0.11.1.
Local examples below and in the references use tiny synthetic arrays; remote snippets
are illustrative and require a real authorized store. This does not establish cloud
permissions, production throughput, or compatibility of every downstream reader.

## Workflow

1. Inspect shape, dtype, axis names, coordinates, units, missing-value convention, format,
   codec availability, and intended readers. Preserve sample IDs and axis order.
2. Choose chunks for actual selections and a memory budget. For sharding, choose shard
   dimensions that are multiples of chunk dimensions. Benchmark representative data.
3. Create a new destination (`overwrite=False` or `mode="w-"`). Use `mode="r"` for
   inspection; `"a"` can create a missing store and `"w"` destroys existing content.
4. Write bounded blocks. Assign one writer per stored chunk, or per **shard** when
   sharded; serialize metadata, append, and resize operations.
5. Reopen read-only and compare values, dtype, shape, coordinates, units, masks and
   metadata. An unwritten or missing chunk normally reads as `fill_value`; a successful
   open alone does not prove data completeness.
6. For a completed group hierarchy, optionally consolidate metadata. Format-3
   consolidation is experimental; refresh it after metadata changes and verify the
   actual consumers. Publish a completed store only after validation.

## Basic array roundtrip

```python
import numpy as np
import zarr
from zarr.codecs import BloscCodec

expected = np.arange(96, dtype="float32").reshape(12, 8)
z = zarr.create_array(
    "array.zarr", shape=expected.shape, dtype=expected.dtype,
    chunks=(4, 4), zarr_format=3,
    compressors=BloscCodec(cname="zstd", clevel=5, shuffle="bitshuffle"),
    dimension_names=("sample", "feature"),
    attributes={"units": "arbitrary", "source": "synthetic example"},
)
for start in range(0, z.shape[0], 4):
    z[start:start + 4] = expected[start:start + 4]

reopened = zarr.open_array("array.zarr", mode="r")
np.testing.assert_array_equal(reopened[:], expected)
assert reopened.dtype == expected.dtype
assert reopened.metadata.dimension_names == ("sample", "feature")
assert reopened.attrs["units"] == "arbitrary"
subset = reopened[2:6, 1:4]  # Only this selection is materialized.
```

`create_array` takes either `data=` or `shape=` plus `dtype=`; do not combine `data=`
with explicit shape/dtype. The format-3 numeric default is a bytes serializer followed
by **ZstdCodec**, not Blosc. Set a codec explicitly for reproducibility.

## Creation and indexing

```python
import numpy as np
import zarr

z = zarr.create_array(None, data=np.arange(80).reshape(10, 8), chunks=(2, 4))
zeros = zarr.zeros((10, 8), chunks=(2, 4), dtype="f4")
ones = zarr.ones((10, 8), chunks=(2, 4), dtype="f4")
filled = zarr.full((10, 8), fill_value=42, chunks=(2, 4), dtype="i4")
like = zarr.zeros_like(z)
np.testing.assert_array_equal(filled[:], np.full((10, 8), 42))

# Coordinate indexing pairs corresponding coordinates; orthogonal indexing is a product.
np.testing.assert_array_equal(z.vindex[[0, 5], [2, 7]], [2, 47])
np.testing.assert_array_equal(z.get_coordinate_selection(([0, 5], [2, 7])), [2, 47])
assert z.oindex[[0, 5], [2, 7]].shape == (2, 2)
assert z.blocks[0, 0].shape == (2, 4)
z[0, :] = np.arange(8)
```

Negative-step slices are unsupported. Array reads return NumPy data in the default CPU
configuration. `np.asarray(z)`, `np.sum(z)`, `z[:]`, or a Dask `.compute()` of a full array
can materialize the entire logical dataset; use bounded selections or lazy reductions.

## Resize and append

```python
import numpy as np
import zarr

series = zarr.create_array(None, shape=(0, 8), chunks=(2, 8), dtype="f4")
series.append(np.ones((2, 8), dtype="f4"), axis=0)
series.resize((4, 8))  # A tuple; append must match all non-appended dimensions.
assert series.shape == (4, 8)
np.testing.assert_array_equal(series[2:], np.zeros((2, 8)))
```

Coordinate resize/append centrally. Shrinking removes chunks outside the new shape,
but values in retained boundary chunks can reappear on re-expansion; resize is not
secure erasure or a missingness policy. Record time/sample coordinates alongside data.

## Groups and attributes

```python
import numpy as np
import zarr

root = zarr.open_group("hierarchy.zarr", mode="w-", zarr_format=3)
temperature = root.create_group("temperature")
temp = temperature.create_array(
    "t2m", data=np.full((3, 4, 6), 280, dtype="f4"), chunks=(1, 4, 6),
    dimension_names=("time", "lat", "lon"), attributes={"units": "K"},
)
root.require_group("quality")
root.require_array("count", shape=(3,), chunks=(3,), dtype="i4")
root.attrs.update({"project": "synthetic climate example", "processing_version": "1.0"})
loaded = zarr.open_group("hierarchy.zarr", mode="r")
assert loaded["temperature/t2m"].attrs["units"] == "K"
assert loaded.attrs["processing_version"] == "1.0"
print(loaded.tree())  # Logical group/array tree, not physical metadata files.
```

Use `create_array` / `require_array`; `create_dataset` / `require_dataset` are removed.
Attributes belong to the specific node on which they are set and must be JSON-compatible.
Names/units are declarations, not unit conversion or scientific validation.
`require_array` checks an existing array's compatibility; it does not rechunk it.

## References

- [Chunking and compression](#resource-62355f115f439273): measured layout
  decisions, default codecs, sharding, experimental rectilinear grids.
- [Storage backends](#resource-f4028358ed62ff33): local, memory, ZIP, ObjectStore,
  fsspec, S3/GCS/HTTP paths and credentials.
- [Integration](#resource-8ee0d4fde6ab7f67): bounded NumPy/Dask operations, Xarray
  dimensions and masks, concurrent writes, consolidation.
- [Performance and patterns](#resource-9062c75baa66cd1c): storage sizing,
  appendable data, bounded HDF5/NumPy conversion, validation.
- [API reference](#resource-e29aeacd294b7670): current callable forms and exceptions.
- [Migration](#resource-8c1cfae1e5f26a5c): API versus format migration, metadata-only
  CLI behavior and a copied-store verification workflow.
- [Review evidence](#resource-00e67b048597c58b): release sources and execution boundaries.

Official sources: [release notes](https://zarr.readthedocs.io/en/stable/release-notes/),
[documentation](https://zarr.readthedocs.io/en/stable/),
[format specification](https://zarr-specs.readthedocs.io/),
[released source](https://github.com/zarr-developers/zarr-python/tree/v3.4.0).


## Runtime notes

### Environment and dependencies

Requires Python 3.12+ and zarr 3.4.0 with NumPy 2+. Remote I/O needs network access, zarr[remote] and the protocol backend; private stores need provider credentials. CLI migration needs zarr[cli].

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "3.4.0"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/api_reference.md`](#resource-e29aeacd294b7670)
- [`references/chunking_and_compression.md`](#resource-62355f115f439273)
- [`references/integration.md`](#resource-8ee0d4fde6ab7f67)
- [`references/performance_and_patterns.md`](#resource-9062c75baa66cd1c)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/storage_backends.md`](#resource-f4028358ed62ff33)
- [`references/v3_migration.md`](#resource-8c1cfae1e5f26a5c)

<a id="resource-e29aeacd294b7670"></a>

### `references/api_reference.md`

<!-- embedded-resource: {"path":"references/api_reference.md","encoding":"utf-8","bytes":4931,"sha256":"cae3f3d04560d7443694c2ddc6d8ec845932f66bdf8a4288cd1da6559eaf6b23"} -->
````markdown
# Zarr-Python 3.4.0 API reference

These are selected callable forms, not exhaustive copied signatures. Explicitly select
format/mode when behavior matters; defaults can also be affected by runtime configuration.

| Operation | Current form / behavior |
|---|---|
| New array | `zarr.create_array(store, shape=..., dtype=..., chunks="auto", shards=None, compressors="auto", overwrite=False)`; `store=None` gives memory. |
| From NumPy | `zarr.create_array(store, data=values, chunks=...)`; omit both shape and dtype. |
| Copy array | `zarr.from_array(store, data=source, chunks="keep", shards="keep")`; preserve tested source semantics, validate destination after copying. |
| Convenience | `zarr.zeros(shape, **kwargs)`, `ones`, `empty`, `full(shape, fill_value, **kwargs)`, `array(data, **kwargs)`, `zeros_like(source, **kwargs)`. `empty` does not establish scientifically meaningful values. |
| Open array | `zarr.open_array(store, mode="r", path="", zarr_format=None, storage_options=None)`; mode is forwarded through kwargs. |
| Open unknown node | `zarr.open(store, mode="r")` detects array/group; default signature mode is `None`, resolved from store writability (normally `"a"`). |
| Open group | `zarr.open_group(store, mode="r", path=None, use_consolidated=None)`; `None` uses consolidation if available, `False` bypasses, `True` requires it. |
| Create/require child | `group.create_array(name, ...)`, `require_array(name, shape=..., dtype=...)`, `create_group(name)`, `require_group(name)`. |
| Resize/append | `array.resize(new_shape_tuple)` returns None; `array.append(data, axis=0)` returns the new shape. |
| Metadata | `array.attrs`, `group.attrs` hold JSON-compatible values; native v3 `dimension_names` are not coordinate arrays. |
| Sizing | `array.nbytes` is logical bytes; **`array.nbytes_stored()`** computes stored bytes. `array.info` is metadata; `array.info_complete()` obtains storage-dependent details. |
| Consolidate | `zarr.consolidate_metadata(store, path=None, zarr_format=None)` returns Group; supply a configured store for credentials. |
| Require consolidation | `zarr.open_consolidated(store, mode="r", ...)` returns Group, not Array. |

Modes: `r` existing read-only; `r+` existing read/write; `a` open or create; `w` replace;
`w-` create only. Creation flags are not distributed exclusive-writer locks.

On an existing array, `open_array(..., config=...)` does not forward that configuration
in 3.4.0. Use a `zarr.config.set` context before opening when enforcing missing-chunk
policy; see the tested example in [performance](performance_and_patterns.md).

## Selection semantics

For a 2-D array, `z.vindex[[0, 5], [2, 7]]` pairs coordinates and returns two values;
`z.oindex[[0, 5], [2, 7]]` returns a 2-by-2 Cartesian product. Explicit coordinate
selection takes a tuple of per-axis coordinate arrays:
`z.get_coordinate_selection(([0, 5], [2, 7]))`. `z.blocks[i, j]` selects chunks.
Negative-step slices are unsupported. Rectilinear grids require an experimental flag;
`Array.chunks` cannot describe every rectilinear layout with one tuple.

## Stores and codecs

`LocalStore`, `MemoryStore`, `ZipStore`, `FsspecStore`, and `ObjectStore` live in
`zarr.storage`. ObjectStore requires obstore; FsspecStore requires fsspec plus the
selected protocol backend. `FsspecStore.from_url(url, storage_options=None,
read_only=False)` resolves the URI. Old DirectoryStore/FSStore names are replaced;
legacy database/N5 stores are removed. S3Map/GCSMap are backend mappings, not newly
supported Zarr store classes.

For format 3, use `zarr.codecs.BloscCodec`, `GzipCodec`, `ZstdCodec`;
pass `shuffle="bitshuffle"` to BloscCodec (the BloscShuffle enum is deprecated).
`compressors=None` disables compression, not serialization. Format-2 arrays use
NumCodecs (e.g. `numcodecs.Blosc`) through `compressors=` in `create_array`. Numeric
format-3 defaults are Zstd; use `"auto"`, not the invalid `"default"` string.

## Exceptions and coordination

Missing nodes use `NodeNotFoundError` / `ArrayNotFoundError` / `GroupNotFoundError`;
`PathNotFoundError` and `ReadOnlyError` are not exported by this release. Read-only
mutation raises ValueError. `UnknownCodecError` subclasses ValueError; malformed
metadata may raise `MetadataValidationError`. Preserve the original error context;
authentication errors must not be treated as missing chunks.

Use one writer per stored object (per **shard** if sharded), including boundaries.
No working v2 synchronizers are provided. Neither consolidation nor `require_array`
is a transaction or a lock. Current concurrency configuration keys include
`async.concurrency` and `threading.max_workers`.

Sources: [API](https://zarr.readthedocs.io/en/stable/api/zarr/),
[released sync API](https://github.com/zarr-developers/zarr-python/blob/v3.4.0/src/zarr/api/synchronous.py),
[released errors](https://github.com/zarr-developers/zarr-python/blob/v3.4.0/src/zarr/errors.py).

````

<a id="resource-62355f115f439273"></a>

### `references/chunking_and_compression.md`

<!-- embedded-resource: {"path":"references/chunking_and_compression.md","encoding":"utf-8","bytes":4732,"sha256":"f35187bf6584171b800e5bdeae474e7c3680969c717fa77fbe8d76852d440843"} -->
````markdown
# Chunking and compression

Targets Zarr-Python 3.4.0. These examples are local synthetic roundtrips, not benchmarks.

## Match layout to queries and memory

A chunk is the unit decoded for a read; a shard packs multiple chunks into one stored
object. Count the chunks touched by representative slices and benchmark latency,
throughput, object requests, and peak memory. Approximately 1 MiB uncompressed per chunk
is a useful starting experiment for Blosc, not a universal minimum or optimum. For
float32, `(512, 512)` is 1 MiB. Larger cloud objects can amortize requests; sharding lets
small read chunks coexist with larger stored objects. There is no universal 5–100 MB
cloud optimum or fixed codec ranking.

For row reads, `(small_rows, all_columns)` often reduces touched chunks; for column
reads, reverse that geometry. For a full `[:, y, x]` trace, long time-axis chunks can
help; for `[t, :, :]` images, short time-axis chunks can help. State the selection before
claiming a layout is faster. Budget concurrent decoded chunks, output buffers, codec
scratch memory, and compressed shard buffers; do not assume only one chunk is resident.

## Sharding

```python
import numpy as np
import zarr

expected = np.arange(256, dtype="i4").reshape(16, 16)
z = zarr.create_array("sharded.zarr", data=expected, chunks=(2, 2), shards=(8, 8))
assert z.chunks == (2, 2) and z.shards == (8, 8)
z.oindex[[1, 3], [2, 4]] = [[1000, 1001], [1002, 1003]]
expected[np.ix_([1, 3], [2, 4])] = [[1000, 1001], [1002, 1003]]
np.testing.assert_array_equal(zarr.open_array("sharded.zarr", mode="r")[:], expected)
```

Shard dimensions must be multiples of chunk dimensions. Assign a single writer to each
shard even when workers update different inner chunks. Partial writes may rewrite a
shard; backend byte-range reads and coalescing affect performance. Measure with the
actual backend rather than promising fewer requests for every selection.

## Rectilinear chunks are experimental

Nested per-axis lengths require an explicit opt-in. They are not ordinary Dask regular
chunks; use `dask_array.chunksize` for a regular grid, not its nested `.chunks` tuple.
An unsharded rectilinear array has no single uniform `Array.chunks` shape.

```python
import numpy as np
import zarr

with zarr.config.set({"array.rectilinear_chunks": True}):
    rect = zarr.create_array(
        "rectilinear.zarr", shape=(6, 10), dtype="f4",
        chunks=([1, 2, 3], [5, 5]),
    )
    rect[:] = np.arange(60, dtype="f4").reshape(6, 10)
    np.testing.assert_array_equal(rect[1:4], np.arange(60).reshape(6, 10)[1:4])
```

Validate consumer compatibility before choosing this extension. Resize uses the grid's
own rules: explicit lengths preserve rectilinear identity even if initially uniform.

## Codec selection

Format-3 numeric defaults use `BytesCodec` plus `ZstdCodec(level=0)` in this release.
`compressors="auto"` selects defaults. `compressors=None` removes compression while
retaining serialization. A format-3 codec must implement the relevant Zarr codec
interface; plain format-2 `numcodecs.Blosc` is not accepted as a format-3 compressor.

```python
import numpy as np
import zarr
from zarr.codecs import BloscCodec, GzipCodec, ZstdCodec

values = np.linspace(-1, 1, 64, dtype="f4").reshape(8, 8)
codecs = [
    BloscCodec(cname="zstd", clevel=5, shuffle="bitshuffle"),
    BloscCodec(cname="lz4", clevel=1),
    GzipCodec(level=6), ZstdCodec(level=3), None,
]
for codec in codecs:
    arr = zarr.create_array(None, data=values, chunks=(4, 4), compressors=codec)
    np.testing.assert_array_equal(arr[:], values)
    print(arr.compressors)
```

These codecs are lossless for the tested numeric data. Benchmark speed and stored bytes;
Gzip is not inherently the best compression ratio. Available Blosc backends depend on
the build; inspect `numcodecs.blosc.list_compressors()` instead of assuming Snappy exists.
Lossy quantization/casting needs a declared error budget and downstream scientific
validation; byte checksums alone cannot validate the resulting measurements.

For format 2, use NumCodecs:

```python
import numpy as np
import zarr
from numcodecs import Blosc

legacy = zarr.create_array(
    "format2.zarr", data=np.arange(12, dtype="i4"), chunks=(4,), zarr_format=2,
    compressors=Blosc(cname="zstd", clevel=5, shuffle=Blosc.BITSHUFFLE),
)
np.testing.assert_array_equal(zarr.open_array("format2.zarr", mode="r")[:], np.arange(12))
```

Sources: [performance](https://zarr.readthedocs.io/en/stable/user-guide/performance/),
[rectilinear example](https://zarr.readthedocs.io/en/stable/user-guide/examples/rectilinear_chunks/),
[released array implementation](https://github.com/zarr-developers/zarr-python/blob/v3.4.0/src/zarr/core/array.py).

````

<a id="resource-8ee0d4fde6ab7f67"></a>

### `references/integration.md`

<!-- embedded-resource: {"path":"references/integration.md","encoding":"utf-8","bytes":6382,"sha256":"7eb3df9e64673cb8cc8cd991980e20138add108541d5fe3224710f01777ee62c"} -->
````markdown
# Integration, parallelism, and consolidated metadata

Tested with Zarr 3.4.0, NumPy 2.5.3, Dask 2026.8.0, and Xarray 2026.9.0.

## NumPy and Dask

NumPy conversion is eager. Dask can read and reduce by chunks, but `.compute()` still
materializes its **result**; a full 100000-by-100000 float64 result needs about 80 GB.
Write large results directly to a new store. Align Dask task boundaries to whole stored
chunks/shards and budget all concurrent task/codec buffers.

```python
import numpy as np
import zarr
import dask.array as da

expected = np.arange(96, dtype="f4").reshape(12, 8)
z = zarr.create_array("dask-input.zarr", data=expected, chunks=(4, 4))
lazy = da.from_zarr("dask-input.zarr")
np.testing.assert_allclose(lazy.mean(axis=0).compute(), expected.mean(axis=0))
da.to_zarr(lazy * 2, "dask-output.zarr", mode="w-", zarr_format=3)
np.testing.assert_array_equal(zarr.open_array("dask-output.zarr", mode="r")[:], expected * 2)
```

Dask `to_zarr` defaults to `mode="a"`; choose `"w-"` for new outputs. Known regular chunk
sizes are required for this path. Rechunking may involve large intermediate transfers;
benchmark it separately and don't assume a lazy graph is memory-free.

## Xarray: labeled data and missingness

`xr.open_zarr` opens a **group** with dimension metadata, not an arbitrary bare Zarr
array. Format 3 uses native `dimension_names`; format 2 conventionally uses the
`_ARRAY_DIMENSIONS` attribute. Prefer Xarray's writer to create a labeled dataset and
preserve coordinates, units, calendar and missing-value encodings together.

```python
import numpy as np
import xarray as xr

values = np.arange(24, dtype="f4").reshape(3, 2, 4)
values[1, 0, 1] = np.nan
expected = xr.Dataset(
    {"temperature": (("time", "lat", "lon"), values, {"units": "K"})},
    coords={
        "time": np.array(["2026-01-01", "2026-01-02", "2026-01-03"], dtype="datetime64[ns]"),
        "lat": [30.0, 60.0], "lon": [0.0, 90.0, 180.0, 270.0],
    },
    attrs={"source": "synthetic example"},
)
expected.to_zarr(
    "climate.zarr", mode="w-", zarr_format=3, consolidated=False,
    encoding={"temperature": {"chunks": (1, 2, 4), "_FillValue": np.nan}},
)
with xr.open_zarr("climate.zarr", consolidated=False) as actual:
    xr.testing.assert_identical(actual.compute(), expected)
    subset = actual.sel(time="2026-01-02", lat=slice(30, 60)).compute()
    assert subset.temperature.shape == (2, 4)
```

Storage `fill_value` and scientific `_FillValue` are different concepts in format 3.
With default Xarray behavior, a format-3 storage fill of zero is not automatically
missing; `_FillValue` controls masking. Format 2 normally interprets storage fill as
missing. Check `use_zarr_fill_value_as_mask`, decoding and dtype when opening; never
silently convert valid zeros to NaNs. A missing chunk can look like valid fill data,
so validate written coverage independently. Ascending versus descending coordinate
order changes which slice bounds select data; calendars and longitude conventions must
be explicit. Labels alone do not make a CF-compliant climate product.

For append/region writes, validate coordinates and existing schema first. Xarray's
`safe_chunks=True` checks a subset of chunk alignment constraints; it does not provide
locks or a multi-array transaction. Do not disable it merely to silence a warning.

## Parallel writes and concurrency

Concurrent reads of a stable store are supported; readers are not promised a snapshot
during writes. Assign disjoint stored objects to writers: chunks for unsharded arrays,
**shards** for sharded arrays. Independent inner chunks can share one shard. Serialize
append/resize/attribute changes and external publication. ZIP is not a concurrent store.
Zarr-Python 3 has no functioning `ThreadSynchronizer` or `ProcessSynchronizer`; an old
`synchronizer=` argument may warn and be ignored, not protect writes.

```python
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import zarr

z = zarr.create_array("parallel.zarr", shape=(16, 8), dtype="i4", chunks=(2, 4), shards=(8, 8))
def write_shard(start):
    target = zarr.open_array("parallel.zarr", mode="r+")
    target[start:start + 8, :] = start + 1

with zarr.config.set({"async.concurrency": 4, "threading.max_workers": 4}):
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(write_shard, [0, 8]))
read = zarr.open_array("parallel.zarr", mode="r")[:]
np.testing.assert_array_equal(read[:8], np.full((8, 8), 1))
np.testing.assert_array_equal(read[8:], np.full((8, 8), 9))
```

This is a local two-writer smoke test, not a distributed failure-recovery guarantee.
Dask worker threads multiply pressure on the store; tune internal concurrency alongside
worker count, memory and backend rate limits. The 3.4 default async concurrency is 10.

## Consolidation is group metadata caching

Format 2 writes `.zmetadata`; format 3 embeds consolidated metadata in the root group's
`zarr.json` and remains experimental. `tree()` shows logical nodes, not those files.
Do not consolidate a standalone array root or assume all later opens see fresh metadata.

```python
import numpy as np
import zarr

root = zarr.open_group("consolidated.zarr", mode="w-", zarr_format=2)
root.create_array("a", data=np.arange(8), chunks=(4,))
zarr.consolidate_metadata(root.store)
read = zarr.open_consolidated(root.store, mode="r")
np.testing.assert_array_equal(read["a"][:], np.arange(8))
# When freshness matters, explicitly bypass cached hierarchy metadata:
fresh = zarr.open_group(root.store, mode="r", use_consolidated=False)
assert fresh["a"].shape == (8,)
```

Consolidate only after metadata writers finish. Use `use_consolidated=False` for mutable
hierarchies and reconsolidate completed revisions. A cached hierarchy may omit newly
created children or stale array shapes/attributes; actual chunk data is not cached there.
Pass a configured FsspecStore for cloud consolidation: `consolidate_metadata` has no
`storage_options` argument. Reopen with the same backend authorization.

Sources: [Dask writer](https://docs.dask.org/en/stable/generated/dask.array.to_zarr.html),
[Xarray writer](https://docs.xarray.dev/en/stable/generated/xarray.Dataset.to_zarr.html),
[Xarray reader](https://docs.xarray.dev/en/stable/generated/xarray.open_zarr.html),
[consolidated metadata](https://zarr.readthedocs.io/en/stable/user-guide/consolidated_metadata/).

````

<a id="resource-9062c75baa66cd1c"></a>

### `references/performance_and_patterns.md`

<!-- embedded-resource: {"path":"references/performance_and_patterns.md","encoding":"utf-8","bytes":6580,"sha256":"39e1887400b3f5f7d912293ded8d78fa33ab2a6de9bc765cb5da15d4223f72fd"} -->
````markdown
# Performance, patterns, and validation

## Storage sizing

```python
import numpy as np
import zarr

z = zarr.create_array(None, data=np.ones((8, 8), dtype="f4"), chunks=(4, 4))
print(z.info)             # Cheap metadata summary.
print(z.info_complete())  # May list/read storage to compute complete information.
stored = z.nbytes_stored()  # Method, not a numeric property.
assert stored > 0
print({"logical_bytes": z.nbytes, "stored_bytes": stored, "logical_to_stored": z.nbytes / stored})
```

Stored bytes include metadata and initialized objects; uninitialized fill chunks may
consume no chunk bytes. The logical/stored ratio is not a pure codec compression ratio,
especially for tiny or sparse arrays. Record dtype, chunk/shard shape, codec settings,
backend, actual read selections, cold/warm cache state and concurrent workers when
benchmarking. Remove unsupported claims of universal codec or layout superiority.

## Appendable time series

```python
import numpy as np
import zarr

root = zarr.open_group("timeseries.zarr", mode="w-", zarr_format=3)
data = root.create_array("value", shape=(0, 4), chunks=(2, 4), dtype="f4")
time = root.create_array("time", shape=(0,), chunks=(2,), dtype="i8")
time.attrs["units"] = "seconds since 2026-01-01T00:00:00Z"
# A single coordinator owns both appends; they are not an atomic pair.
new_time = np.array([0, 60], dtype="i8")
new_values = np.arange(8, dtype="f4").reshape(2, 4)
assert len(new_time) == len(new_values) and np.all(np.diff(new_time) > 0)
data.append(new_values, axis=0)
time.append(new_time, axis=0)
assert data.shape[0] == time.shape[0]
np.testing.assert_array_equal(root["value"][:], new_values)
```

For real streams, check the previous last timestamp too, stage batches and retain a
completion manifest. Recover interrupted batches before readers treat them as complete.
Do not compress missing time intervals by dropping observations and relabeling positions.

## Bounded numeric HDF5 conversion

This worked example copies one homogeneous numeric dataset and selected metadata. It
is not a general HDF5 hierarchy, reference, compound/vlen type, dimension-scale, link,
or compression-filter converter. Validate such cases explicitly before conversion.

```python
import h5py
import numpy as np
import zarr

expected = np.arange(96, dtype="f4").reshape(12, 8)
with h5py.File("input.h5", "w") as h5:
    source = h5.create_dataset("measurements", data=expected, chunks=(4, 4))
    source.attrs["units"] = "K"
with h5py.File("input.h5", "r") as h5:
    source = h5["measurements"]
    dest = zarr.create_array(
        "converted.zarr", shape=source.shape, dtype=source.dtype, chunks=(4, 4),
        attributes={"units": str(source.attrs["units"])},
        dimension_names=("sample", "feature"),
    )
    for row in range(0, source.shape[0], 4):
        for col in range(0, source.shape[1], 4):
            selection = (slice(row, row + 4), slice(col, col + 4))
            dest[selection] = source[selection]
reopened = zarr.open_array("converted.zarr", mode="r")
np.testing.assert_array_equal(reopened[:], expected)
assert reopened.dtype == expected.dtype and reopened.attrs["units"] == "K"
```

Do not use `dataset[:]` for a large input. HDF5 handles must stay open while being read;
process workers cannot share a serialized h5py dataset safely. Attribute conversion must
preserve meaning: don't blindly stringify arrays, units or identifiers.

## NumPy and NetCDF

```python
import numpy as np
import zarr

np.save("input.npy", np.arange(96, dtype="f4").reshape(12, 8))
source = np.load("input.npy", mmap_mode="r", allow_pickle=False)
dest = zarr.create_array("from-numpy.zarr", shape=source.shape, dtype=source.dtype, chunks=(4, 4))
for row in range(0, source.shape[0], 4):
    for col in range(0, source.shape[1], 4):
        selection = (slice(row, row + 4), slice(col, col + 4))
        dest[selection] = source[selection]
np.testing.assert_array_equal(dest[:], source)
```

For NetCDF, start with a labeled Xarray group and a separately selected NetCDF engine.
`xr.open_zarr` cannot recover missing dimensions/coordinates from a bare numeric array.
`Dataset.to_netcdf` is illustrative here: engine-specific dtypes, calendars, fill encodings
and roundtrip equality must be checked before claiming a faithful conversion.

## Missing chunks and scientific validity

Default fill reads are valid for deliberately sparse/unwritten arrays, but can hide an
incomplete transfer. Keep expected object counts/checksums or a write-coverage manifest.
For an array required to have every chunk physically stored, create with
`config={"write_empty_chunks": True}` and open under a runtime configuration context:

```python
import numpy as np
import zarr

zarr.create_array("complete.zarr", data=np.zeros(8, dtype="i4"), chunks=(4,),
                  config={"write_empty_chunks": True})
with zarr.config.set({"array.read_missing_chunks": False}):
    strict = zarr.open_array("complete.zarr", mode="r")
    np.testing.assert_array_equal(strict[:], np.zeros(8))
```

In 3.4.0, `open_array(..., config={"read_missing_chunks": False})` silently ignores
that keyword on an existing array; the context above is the tested alternative. This
policy intentionally rejects absent fill chunks and is inappropriate for ordinary
sparse stores. It is not a transaction or proof that all expected samples exist.

Verify representative edge chunks, shapes/dtypes, NaNs, signedness, valid zeros, IDs,
axis order, units, coordinates, and provenance. Exact lossless value equality verifies
storage mechanics, not calibration or biological correctness. Lossy codecs need
application-specific numerical and scientific checks.

## Troubleshooting

- **High memory:** count task outputs and concurrent chunk/shard buffers; reduce both
  worker count and async concurrency before increasing object sizes.
- **Slow queries:** measure chunk overlap and request count for the actual slices;
  changing compressors cannot repair a poor axis layout.
- **Stale hierarchy:** reopen with `use_consolidated=False`, then reconsolidate after
  writers finish.
- **Conflicting writes:** partition by whole stored chunks/shards and serialize metadata;
  distinct element slices are not enough.
- **Unknown codec:** inspect metadata and install the known codec package in the target
  environment; do not reinterpret encoded bytes or silently substitute another codec.

Source: [released Array API](https://github.com/zarr-developers/zarr-python/blob/v3.4.0/src/zarr/core/array.py),
[h5py datasets](https://docs.h5py.org/en/stable/high/dataset.html).

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":2528,"sha256":"2760cdb7cc1d5b621655f92ffb090fc40c08320cfcf8454ec867696d43218a92"} -->
````markdown
# Review evidence and scope

Reviewed 2026-10-01 against Zarr-Python 3.4.0 (2026-09-15). Official PyPI release
metadata and version-tagged source were checked; 15 Zarr runtime source files matched
the installed wheel byte for byte. Six additional backend/integration files
(s3fs, gcsfs including credentials, fsspec HTTP, Xarray and Dask) also matched their
released source. Rolling documentation is interpreted through that
release's source and native behavior.

The repository tests execute every local Python example and the migration CLI example,
plus independent checks of codecs, local/ZIP/memory/obstore/fsspec adapters, indexing,
rectilinear gating, shard writes, dtype/NaN/zero preservation, Xarray/Dask/HDF5 conversion,
metadata-only migration, stale consolidation, missing chunks and read-only failures.
Small synthetic fixtures test mechanics, not throughput, calibration or scientific validity.

Remote S3/GCS/HTTP examples are illustrative. Provider constructor options and backend
request/pagination code were reviewed; memory-protocol and loopback HTTP tests exercise
adapters without external credentials. No authenticated cloud requests, remote writes,
public bucket datasets, distributed scheduler, GPU, lossy codec, general HDF5 hierarchy
conversion or NetCDF engine roundtrip is claimed.

## Primary sources

- [Zarr 3.4.0 PyPI metadata](https://pypi.org/pypi/zarr/3.4.0/json)
- [Zarr release notes](https://zarr.readthedocs.io/en/stable/release-notes/)
- [Zarr v3.4.0 source](https://github.com/zarr-developers/zarr-python/tree/v3.4.0/src/zarr)
- [Storage guide](https://zarr.readthedocs.io/en/stable/user-guide/storage/)
- [Performance guide](https://zarr.readthedocs.io/en/stable/user-guide/performance/)
- [CLI guide](https://zarr.readthedocs.io/en/stable/user-guide/cli/)
- [Migration guide](https://zarr.readthedocs.io/en/stable/user-guide/v3_migration/)
- [Consolidation guide](https://zarr.readthedocs.io/en/stable/user-guide/consolidated_metadata/)
- [s3fs 2026.9.0 source](https://github.com/fsspec/s3fs/blob/2026.9.0/s3fs/core.py)
- [gcsfs 2026.8.1 source](https://github.com/fsspec/gcsfs/blob/2026.8.1/gcsfs/core.py)
- [fsspec HTTP source](https://github.com/fsspec/filesystem_spec/blob/2026.9.0/fsspec/implementations/http.py)
- [Xarray 2026.9.0 Zarr backend](https://github.com/pydata/xarray/blob/v2026.09.0/xarray/backends/zarr.py)
- [Dask 2026.8.0 array I/O](https://github.com/dask/dask/blob/2026.8.0/dask/array/core.py)
- [h5py datasets](https://docs.h5py.org/en/stable/high/dataset.html)

````

<a id="resource-f4028358ed62ff33"></a>

### `references/storage_backends.md`

<!-- embedded-resource: {"path":"references/storage_backends.md","encoding":"utf-8","bytes":5580,"sha256":"7bdb667451cef86a94a996b6331cec3cd7e4b421da833805cd6bdb4362750272"} -->
````markdown
# Storage backends

Targets Zarr-Python 3.4.0. `zarr.storage` provides asynchronous store I/O behind the
synchronous array API. A store is not a plain v2 `MutableMapping`.

## Local and memory stores

```python
import numpy as np
import zarr
from zarr.storage import LocalStore, MemoryStore

for store in [LocalStore("local.zarr"), MemoryStore()]:
    z = zarr.create_array(store, data=np.arange(12), chunks=(4,))
    np.testing.assert_array_equal(zarr.open_array(store, mode="r")[:], np.arange(12))
```

A path creates a LocalStore automatically. MemoryStore data persists only as long as the
backing in-memory objects remain. Choose explicit read-only store/array modes for reads.

## ZIP archives

```python
import numpy as np
import zarr
from zarr.storage import ZipStore

with ZipStore("array.zip", mode="w") as store:
    z = zarr.create_array(store, data=np.arange(12), chunks=(4,))
with ZipStore("array.zip", mode="r") as store:
    np.testing.assert_array_equal(zarr.open_array(store, mode="r")[:], np.arange(12))
```

Close ZIP stores (the context manager does this). Write each chunk/metadata entry once;
ZIP lacks deletion and repeated updates create duplicate archive entries. Stage changing
data in a directory store, then archive the completed store. Do not share a writable ZIP
between independent processes.

## Fsspec and ObjectStore

`FsspecStore.from_url(url, storage_options=..., read_only=...)` resolves the protocol and
wraps supported synchronous filesystems when needed. Supplying an explicit filesystem
to `FsspecStore` requires its async-compatible form. This native memory-protocol example
checks the adapter without making a network request:

```python
import numpy as np
import zarr
from zarr.storage import FsspecStore

store = FsspecStore.from_url("memory://zarr-skill-example")
z = zarr.create_array(store, data=np.arange(12), chunks=(4,))
np.testing.assert_array_equal(zarr.open_array(store, mode="r")[:], np.arange(12))
```

ObjectStore is a separate obstore-backed adapter. Optional `obstore==0.11.1` was exercised
locally; its provider credential configuration differs from fsspec.

```python
import numpy as np
import zarr
from obstore.store import MemoryStore as ObMemoryStore
from zarr.storage import ObjectStore

store = ObjectStore(ObMemoryStore())
z = zarr.create_array(store, data=np.arange(6), chunks=(3,))
np.testing.assert_array_equal(zarr.open_array(store, mode="r")[:], np.arange(6))
```

## S3, GCS and HTTP

The following **illustrative remote examples** are source/API reviewed, not authenticated
cloud tests. Replace placeholders only with the intended authorized bucket and prefix.
Prefer read-only opens first; never put keys/tokens in notebooks, logs or attributes.

```python
# Illustrative remote: needs authorized existing stores and network access.
import zarr
from zarr.storage import FsspecStore

s3_store = FsspecStore.from_url(
    "s3://my-bucket/path/data.zarr", storage_options={"anon": False}, read_only=True,
)
s3_group = zarr.open_group(s3_store, mode="r", use_consolidated=False)
gcs_array = zarr.open_array(
    "gs://my-bucket/path/array.zarr", mode="r",
    storage_options={"project": "my-project", "token": "google_default"},
)
# Known array path: HTTP directory listing is not required for this bounded read.
http_array = zarr.open_array("https://example.org/array.zarr", mode="r")
subset = http_array[:10]
```

| Backend | URI/options and authentication | I/O contract |
|---|---|---|
| S3 / s3fs 2026.9.0 | `s3://bucket/key`; `anon=False` uses SDK credentials (roles/profiles preferred), `anon=True` for public buckets. Optional `endpoint_url` is an explicitly supplied S3-compatible endpoint, not a bucket path. | SDK GetObject byte/range reads, PutObject writes, HeadObject metadata, ListObjectsV2 pagination. Signed requests use the backend's region/credential configuration. |
| GCS / gcsfs 2026.8.1 | `gs://bucket/key` or `gcs://`; `token="google_default"` selects application-default credentials, `token="anon"` public access. `project` identifies the project, not authorization. | Backend object metadata/list/media requests; listing follows `nextPageToken`/`pageToken`. Writes may use multipart/resumable upload. |
| HTTP(S) / fsspec | Existing array or consolidated hierarchy URL; install remote dependencies. Server must support the required object and byte-range access. | Read-only HTTP GET/HEAD; no generic directory listing or write API is implied. Servers ignoring Range may force full-object reads or fail. |

Zarr has no universal hosted REST service, API key, pagination parameter or JSON query
endpoint. The backend handles object requests and pagination; metadata JSON and encoded
chunk bytes are distinct payloads. FsspecStore maps missing objects to missing chunks;
authentication/network failures must not be interpreted as scientific missing values.
Source review covers these backend contracts; no public example bucket, credentials,
remote write, permission policy, or object-version snapshot was validated here.

Use immutable/versioned prefixes for completed outputs when consistency matters. Listing,
metadata consolidation, append and multi-object writes do not form a transaction.
Consolidation requires a **group**, not an array root; see [integration](integration.md).

Sources: [Zarr stores](https://zarr.readthedocs.io/en/stable/user-guide/storage/),
[s3fs](https://s3fs.readthedocs.io/en/latest/), [gcsfs](https://gcsfs.readthedocs.io/en/latest/),
[fsspec HTTP](https://filesystem-spec.readthedocs.io/en/latest/api.html#fsspec.implementations.http.HTTPFileSystem).

````

<a id="resource-8c1cfae1e5f26a5c"></a>

### `references/v3_migration.md`

<!-- embedded-resource: {"path":"references/v3_migration.md","encoding":"utf-8","bytes":3993,"sha256":"b1016328d4a83b414fa12381201aa4fde7f2c4147b8774aafb2405b7fbbafc3c"} -->
````markdown
# Zarr-Python 3 migration

Targets **3.4.0**. Separate upgrading the Python package, migrating application APIs,
and changing an existing store's on-disk format. Choosing `zarr_format=2` when creating
with Zarr-Python 3 does not make its Python API compatible with code written for v2.
Some scientific consumers still require a separate environment pinned to Zarr-Python 2.

| Older API | Current guidance |
|---|---|
| `DirectoryStore` / `FSStore` | `zarr.storage.LocalStore` / `FsspecStore` |
| `TempStore` | `tempfile.TemporaryDirectory` plus LocalStore |
| `group.create_dataset` / `require_dataset` | `create_array` / `require_array` |
| `group.foo` | `group["foo"]` |
| `resize(n, m)` | `resize((n, m))` |
| `compressor=` legacy creation | `compressors=` with the codec family appropriate to the on-disk format |
| `synchronizer`, separate `chunk_store` | Not implemented for the v3 API; coordinate ownership externally |
| `copy`, `copy_all`, `copy_store`, `Group.move` | Not implemented; use explicit validated copying in a new destination |

Python 3.12+ and NumPy 2+ are required for the current package. Upstream states the
Zarr-Python 2 support window ended; choosing an exact legacy pin is a compatibility
choice, not a claim of current maintenance. Do not invent a Python upper bound for all
v2 releases. Generic object dtype is ambiguous; choose a supported explicit dtype and
validate consumer support for variable-length/string/extension data.

## Format-2 creation with the current package

```python
import numpy as np
import zarr
from numcodecs import Blosc

legacy = zarr.create_array(
    "legacy.zarr", data=np.arange(24, dtype="i4").reshape(6, 4), chunks=(2, 2),
    zarr_format=2, compressors=Blosc(cname="zstd"),
    attributes={"units": "counts"},
)
assert legacy.metadata.zarr_format == 2
```

## The CLI migrates metadata, not chunk data

Install `zarr[cli]==3.4.0`. `zarr migrate v3 input.zarr output.zarr` writes new
`zarr.json` metadata at the destination **without copying chunk payloads**. That output
can open successfully while reading fill values instead of original data. Do not report
it as a converted dataset. Test a **complete copy** of the source, then migrate in place
on that copy; preserve the original until all consumers pass.

Continuing the synthetic example above, copy the small closed local store:

```python
from shutil import copytree
copytree("legacy.zarr", "migration-copy.zarr")
```

```bash
zarr migrate v3 migration-copy.zarr --dry-run
zarr migrate v3 migration-copy.zarr
```

Then verify both formats against the original source, including non-fill data:

```python
import numpy as np
import zarr

original = zarr.open_array("legacy.zarr", mode="r", zarr_format=2)
converted = zarr.open_array("migration-copy.zarr", mode="r", zarr_format=3)
np.testing.assert_array_equal(converted[:], original[:])
assert converted.dtype == original.dtype
assert dict(converted.attrs) == dict(original.attrs)
```

Only after validation and consumer compatibility checks, retire v2 metadata on the copy:

```bash
zarr remove-metadata v2 migration-copy.zarr --dry-run
zarr remove-metadata v2 migration-copy.zarr
```

This is a local homogeneous numeric example, not a guarantee for all codecs/dtypes or
remote hierarchies. Back up complete objects; list/metadata operations aren't snapshots.
When both v2/v3 metadata exist, specify the intended format on open. For full conversion
with changed chunks/codecs, create a new store and copy bounded selections, preserving
scientific metadata deliberately.

Rectilinear chunks remain experimental (`array.rectilinear_chunks=True`), and format-3
consolidation remains experimental. Don't make either an accidental migration default.

Sources: [migration guide](https://zarr.readthedocs.io/en/stable/user-guide/v3_migration/),
[CLI](https://zarr.readthedocs.io/en/stable/user-guide/cli/),
[released migration code](https://github.com/zarr-developers/zarr-python/blob/v3.4.0/src/zarr/metadata/migrate_v3.py).

````
