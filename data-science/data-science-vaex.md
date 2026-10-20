---
name: data-science-vaex
description: "Processes large tabular scientific datasets with Vaex expressions, filtered views, streamed statistics, binned visualizations, and file conversion. Use for larger-than-RAM HDF5, Arrow, CSV, or Parquet analysis, virtual feature engineering, or Vaex ML preprocessing; distinguishes these operations from estimators and conversions that materialize data."
relations: "data-science-dask, data-science-polars, data-science-zarr-python"
metadata:
  category: "data-science"
  display-name: "Vaex"
  source-file: "data-science/data-science-vaex.md"
  updated: "2026-10-20"
  color: "#0369A1"
  vibe: "Processes large tabular scientific datasets with Vaex expressions, filtered views, streamed statistics, binned visualizations, and file conversion."
---

# Vaex

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize data-science-vaex --output /tmp/data-science-vaex-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use Vaex for columnar analysis on a single machine when data exceeds RAM, especially
repeated reductions and histograms over local Vaex HDF5 or Arrow files. Expressions
and virtual columns defer computation; reductions normally execute immediately.
Out-of-core storage does not make every operation memory bounded: sorting, joins,
large group dictionaries, materialization, and many estimator fits need substantial RAM.

## Installation and verified scope

Use a separate environment; the repository's default Python is newer than this release supports:

```bash
uv venv --python 3.12 .venv-vaex
uv pip install --python .venv-vaex/bin/python "vaex-core==4.19.0" "vaex-hdf5==0.15.0" "vaex-viz==0.6.0"
# Optional ML (also installs its declared estimator dependencies):
uv pip install --python .venv-vaex/bin/python "vaex-ml==0.19.0"
```

On Windows use `.venv-vaex\Scripts\python.exe` as the interpreter path. The `vaex`
4.19.0 metapackage installs more integrations; it is not needed for the core workflow.
Core 4.19.0 declares Python `>=3.9,<3.13`, pandas `<3`, Dask `<2024.9`, and NumPy
`<3`. Do not upgrade these constraints independently. Arrow support is in core;
FITS needs `vaex-astro`. Compatible binary wheels determine platform availability;
compiling the optional `annoy` dependency requires a C++ toolchain, not just Python headers.

Native checks used Python 3.12, core 4.19.0, HDF5 0.15.0, viz 0.6.0, ML 0.19.0,
NumPy 2.5.3, pandas 2.3.3, PyArrow 25.0.1 and Matplotlib 3.11.2 on macOS ARM.
See [review and verification](#resource-00e67b048597c58b) for evidence and optional-integration limits.
These are correctness checks on small synthetic inputs, not performance benchmarks.

## Workflow

1. Establish row identity, units, schema, missing-value codes, and expected counts.
   Inspect CSV raw headers before parsers rename duplicates; supply explicit types
   for IDs and late-appearing values. Keep dates, time zones, and sampling cadence explicit.
2. Open files with `vaex.open`. HDF5 must use a compatible table layout; arbitrary
   HDF5 scientific arrays are not automatically a Vaex table. CSV opening performs
   indexing/schema work; Parquet must decode compressed data. Neither is an instant,
   zero-memory operation.
3. Select needed columns and use expressions for derived values. A virtual column
   avoids a full stored array but still needs expression metadata and evaluation buffers.
4. Record filters/selections and missingness before reductions. Batch independent
   statistics with `delay=True`, then `df.execute()` and each promise's `.get()`.
5. Validate counts, units, join cardinality, and numerical results against a small
   independently computed subset. Binned or approximate summaries need explicit limits/resolution.
6. Plot aggregated grids or a bounded sample. A count heatmap and a mean heatmap
   answer different questions; show coverage and avoid hiding rare/extreme observations silently.
7. Export directly in chunks; exporting evaluates virtual columns without needing
   `materialize()` first. Reopen and check counts/schema/values before replacing source data.

## Small executable example

Run in a writable working directory; output names must not refer to existing data.

```python
from pathlib import Path
import numpy as np
import vaex

out = Path('vaex-example.hdf5')
if out.exists():
    raise FileExistsError(out)
df = vaex.from_arrays(
    x=np.arange(1., 7.), y=np.arange(6.) ** 2,
    category=np.array(['A', 'B', 'A', 'B', 'A', 'B']),
)
df['energy'] = df.x ** 2 + df.y
selected = df[df.x >= 3]
mean_task = selected.energy.mean(delay=True)
count_task = selected.count(delay=True)
selected.execute()
assert count_task.get() == 4
assert np.isclose(mean_task.get(), 35.0)
summary = df.groupby('category', agg={
    'rows': vaex.agg.count(), 'energy_sum': vaex.agg.sum('energy'),
})
assert int(summary.rows.sum()) == len(df)
df.export_hdf5(str(out), chunk_size=2)
reopened = vaex.open(str(out))
assert reopened.get_column_names() == df.get_column_names()
assert np.allclose(reopened.energy.to_numpy(), df.energy.to_numpy())
```

For a large real input, replace the in-memory fixture with `vaex.open('input.hdf5')`.
The small `.to_numpy()` comparison above is a fixture check; do not apply it to a
whole larger-than-RAM dataset. Compare sampled rows and streamed summaries instead.

## Reference map

- [Core DataFrames](#resource-a8d4260734b90660): loaders, expression/array distinctions, inspection and schema.
- [Data processing](#resource-276c6d0819aca340): filtering, missingness, strings/dates, grouped statistics and joins.
- [Performance](#resource-3741cda40509d811): delayed/async execution, caching, buffers, materialization and profiling.
- [Visualization](#resource-00df5cf15abd2f31): supported `df.viz` methods, grid geometry, finite plotting limits and widgets.
- [Machine learning](#resource-3880cb39d55dd1e5): train-only fitting, native transformers, estimator memory and state transfer.
- [I/O](#resource-c1c28303f09df650): chunked CSV conversion, HDF5/Arrow/Parquet round trips and remote boundaries.

## Failure checks

- `df.x.mean()` returns a computed result; it is not a lazy expression.
- Use `df.percentile_approx('x', percentage=50)` for approximate percentiles;
  `Expression.quantile` is not a core 4.19.0 API.
- Use explicit `vaex.agg` objects to name grouped outputs. Do not assume pandas
  dictionary aggregation or arbitrary group callbacks have the same contract.
- `join` defaults to left; declare `how`, validate keys, and extract filtered inputs
  when the filter must define join membership. Joins accept one key expression per side.
- `.values`, `.to_numpy()`, unchunked `.to_pandas_df()`, `.materialize()`, and
  ordinary sklearn `Predictor.fit()` can allocate full arrays.
- State files carry transformations and potentially serialized executable objects;
  load only trusted artifacts. They do not carry the original dataset or prove its provenance.


## Runtime notes

### Environment and dependencies

Requires Python 3.9-3.12 for vaex-core 4.19.0; tested on Python 3.12. Install vaex-core plus vaex-hdf5, vaex-viz, or vaex-ml as needed. Package installation and remote data need network access; local workflows need no credentials.

### Declared tool interfaces

`Read Write Edit Bash Grep Glob`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/core_dataframes.md`](#resource-a8d4260734b90660)
- [`references/data_processing.md`](#resource-276c6d0819aca340)
- [`references/io_operations.md`](#resource-c1c28303f09df650)
- [`references/machine_learning.md`](#resource-3880cb39d55dd1e5)
- [`references/performance.md`](#resource-3741cda40509d811)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/visualization.md`](#resource-00df5cf15abd2f31)

<a id="resource-a8d4260734b90660"></a>

### `references/core_dataframes.md`

<!-- embedded-resource: {"path":"references/core_dataframes.md","encoding":"utf-8","bytes":4707,"sha256":"4703eee22f1b2fa6635560f162c1f4c0b3c1ff30dc7dcbb38bbee0ccca419fd4"} -->
````markdown
# Core DataFrames and loading

Targets core 4.19.0. [API](https://vaex.io/docs/api.html),
[I/O guide](https://vaex.io/docs/guides/io.html), and the released package source
were checked on 2026-10-01. Examples in each reference run sequentially unless marked illustrative.

## Construct and inspect a small fixture

```python
import numpy as np
import pandas as pd
import pyarrow as pa
import vaex

df = vaex.from_arrays(x=np.arange(6.), y=np.arange(6.) ** 2,
                      category=np.array(['A', 'B'] * 3))
from_dict = vaex.from_dict({'x': [1, 2], 'label': ['a', 'b']})
from_arrow = vaex.from_arrow_table(pa.table({'x': [1, 2], 'y': [3, 4]}))
from_pandas = vaex.from_pandas(pd.DataFrame({'x': [1, 2]}), copy_index=False)
assert from_dict.shape == (2, 2)
assert from_arrow.x.tolist() == [1, 2]
assert from_pandas.get_column_names() == ['x']
print(df.shape, len(df), df.get_column_names(), df.dtypes)
print(df.head(2))                  # Vaex DataFrame, not pandas
print(df.tail(2))
row = dict(zip(df.get_column_names(), df[0]))  # integer indexing returns a list
assert row['x'] == 0
```

These constructors start from in-memory objects. Wrapping a pandas frame or Arrow
table does not retroactively make its existing allocation out of core. Object columns
must have consistent types; verify null and timestamp representations after conversion.
`df.describe()` executes summary work and may be expensive across many columns.
`df.byte_size()` estimates column bytes; it is not process RSS, peak memory, or OS page-cache usage.

## Open existing data

Illustrative file paths (create or obtain compatible files first):

```python
hdf = vaex.open('measurements.hdf5')
arrow = vaex.open('measurements.arrow')
parquet = vaex.open('measurements.parquet')
csv = vaex.open('measurements.csv')
parts = vaex.open('part-*.hdf5')
explicit_parts = vaex.open_many(['part-001.hdf5', 'part-002.hdf5'])
```

Local compatible HDF5 and uncompressed Arrow buffers can be memory mapped; metadata
and accessed pages still use memory. Parquet decoding/compression and compressed
Feather require buffers. Lazy CSV indexes the file and infers a schema, then reparses
needed chunks. It is not a no-read open; compressed CSV is unsupported by that lazy reader.
Use explicit types for identifiers and mixed/missing columns. See [I/O](io_operations.md).

`vaex.example()` is an N-body satellite-accretion simulation, not NYC taxi data.
`vaex.datasets.iris()` and `.titanic()` may download/cache data. Use synthetic fixtures
when network access or a dataset download is unnecessary; record dataset provenance
when using an example scientifically.

## Expressions versus arrays

```python
expr = df.x ** 2 + df.y
assert 'energy' not in df.get_column_names()
df['energy'] = expr
assert 'energy' in df.virtual_columns
assert 'energy' not in df.get_column_names(virtual=False)
assert np.isclose(df.energy.mean(), 55 / 3)  # computes now
preview = df[:3].energy.to_numpy()          # bounds rows before evaluation
assert preview.tolist() == [0., 2., 8.]
```

Expressions defer the per-row calculation, but reductions without `delay=True`
execute. `.values` may return NumPy, masked NumPy, or Arrow depending on dtype;
`.to_numpy()`, `.tolist()` and `.to_pandas_df()` materialize their requested data.
For larger-than-RAM data, select a bounded subset or iterate chunks before conversion.
A filter is a view with its own selection/mask state, not a guarantee of zero allocation.

## Copies, columns and rows

```python
copy = df.copy()                     # shares underlying data
subset = df[['x', 'energy']][:3]      # column selection and row slice
assert subset.shape == (3, 2)
renamed = df.copy()
new_name = renamed.rename('x', 'distance')  # mutates names; returns the new name
assert new_name == 'distance'
assert 'distance' in renamed.get_column_names()
assert 'x' in df.get_column_names()
reduced = df.drop('category')
assert 'category' not in reduced.get_column_names()
combined = vaex.concat([df[:2], df[2:]])
assert len(combined) == len(df)
sample = df.sample(n=3, random_state=7).to_pandas_df()
assert len(sample) == 3
```

Use bracket access for columns that collide with frame methods, such as `df['label']`.
`copy(deep=True)` and `df.row()` are not core 4.19.0 methods. Export and reopen a
snapshot for independent persisted data; explicit array copies are only suitable for
bounded datasets. For horizontal combination, validate row IDs/order or perform an
explicit key join. Assigning another frame's expression is not an identity alignment.
`vaex.concat` resolves schemas; inspect types and counts rather than assuming exact
schema equality. Record units outside a plain numeric column when the source carries them.

````

<a id="resource-276c6d0819aca340"></a>

### `references/data_processing.md`

<!-- embedded-resource: {"path":"references/data_processing.md","encoding":"utf-8","bytes":7287,"sha256":"d9d8167532d9859a54098964cce1fa9cb062789cf9e333b4a34a1fc8a8b345a0"} -->
````markdown
# Processing, statistics and joins

Targets core 4.19.0. Sources: [API](https://vaex.io/docs/api.html),
[missing-data guide](https://vaex.io/docs/guides/missing_or_invalid_data.html), and released
`expression.py`, `functions.py`, `agg.py`, `groupby.py`, and `join.py`.

## Filters, selections and missing values

```python
import numpy as np
import pyarrow as pa
import vaex

df = vaex.from_arrays(
    x=np.array([1., 2., 3., 4., 5., 6.]),
    y=np.array([1., 4., 9., 16., 25., 36.]),
    group=np.array(['A', 'B', 'A', 'B', 'A', 'B']),
    value=pa.array([1., None, float('nan'), 4., 5., 6.]),
    text=np.array([' Alice ', 'Bob', 'Cara', 'Dan', 'Eve', 'Frank']),
    timestamp=np.array(['2024-01-01', '2024-01-02', '2024-02-01',
                        '2024-02-02', '2024-03-01', '2024-03-02'], dtype='datetime64[ns]'),
)
filtered = df[(df.x >= 2) & (df.x < 5)]
assert filtered.x.tolist() == [2., 3., 4.]
df.select(df.x >= 4, name='high')
assert df.count(selection='high') == 3
assert df.mean('x', selection='high') == 5
assert df[df.group.isin(['A'])].count() == 3
assert df.value.isna().sum() == 2       # null/masked or NaN
assert df.value.ismissing().sum() == 1  # null/masked
assert df.value.isnan().sum() == 1      # IEEE NaN
df['filled'] = df.value.fillna(0)
assert df.filled.tolist() == [1., 0., 0., 4., 5., 6.]
```

Named selections affect operations using `selection=...`; creating one does not
remove rows from the frame. Boolean expressions need `&`, `|`, `~` and parentheses.
Use explicit inequalities for intervals; there is no `Expression.between` method.
`fillna(value)` does not accept pandas `method='ffill'`. Forward/backward filling
requires explicit ordering, group boundaries and time-gap policy outside that API.
Never silently impute scientific measurements to zero; the value above is a mechanics example.

## Virtual numeric, text and date transformations

```python
df['squared'] = df.x ** 2
df['log_x'] = df.x.log()  # x is strictly positive in this fixture
df['radius'] = (df.x ** 2 + df.y ** 2).sqrt()
df['band'] = (df.x >= 4).where('high', 'low')
df['clean_name'] = df.text.str.strip().str.lower()
df['starts_a'] = df.clean_name.str.startswith('a')
df['padded'] = df.group.str.pad(width=4, side='left', fillchar='0')
df['year'] = df.timestamp.dt.year
df['month'] = df.timestamp.dt.month
df['weekday'] = df.timestamp.dt.dayofweek
df['next_day'] = df.timestamp + np.timedelta64(1, 'D')
df['bin'] = df.x.digitize([2., 4., 6.])
assert df.bin.tolist() == [0, 1, 1, 2, 2, 3]
assert df.band.tolist() == ['low'] * 3 + ['high'] * 3
assert df.clean_name.tolist()[0] == 'alice'
assert df.month.tolist() == [1, 1, 2, 2, 3, 3]
```

`str.replace(pat, repl, regex=False)` defaults to literal replacement. `str.split`
returns list-valued rows; indexing the resulting expression with `[0]` selects a row,
not the first token in every row. Do not treat it as pandas `.str` list indexing.
For token extraction prefer a verified regex/extraction path or a bounded Arrow operation.
Datetime casting is not a general free-form parser: normalize format/time zone first,
preserve the original field, and verify timezone/DST and invalid-date handling.
`digitize` returns bin indices including underflow/overflow; define labels and edges
explicitly instead of discarding these rows. `vaex.vrange` generates virtual numeric
values; it is not a groupby binning instruction.

## Reductions and approximate percentiles

```python
assert df.x.sum() == 21
assert np.isclose(df.x.var(), np.var(np.arange(1., 7.), ddof=0))
assert np.isclose(df.x.std(), np.std(np.arange(1., 7.), ddof=0))
assert df.count() == 6
assert df.value.count() == 4
assert df.x.minmax().tolist() == [1., 6.]
assert df.group.nunique() == 2
correlation = df.correlation('x', 'y')
assert 0.9 < correlation <= 1
# Histogram-based approximation, not NumPy's exact linear-interpolation quantile:
quartiles = df.percentile_approx('x', percentage=[25, 50, 75], percentile_shape=4096)
assert np.all(np.diff(quartiles) >= 0)
assert 1 <= quartiles[0] <= quartiles[-1] <= 6
pending = [df.x.mean(delay=True), df.y.sum(delay=True)]
df.execute()
assert [p.get().item() for p in pending] == [3.5, 91.0]
```

`std`/`var` use the population denominator here (ddof=0), despite an imprecise
"sample variance" docstring. For an unbiased sample variance, compute the valid
count and multiply population variance by `n/(n-1)` only when `n>1`; this does not
address weights, clustering or dependence. NaNs/nulls are skipped by many reductions;
report the valid count for the exact expression and selection. Infinity is a separate
case. `unique()` and high-cardinality groups allocate outputs proportional to cardinality.
There is no `.quantile()` or `.prod()` expression method in this release.

## Grouped and binned statistics

```python
summary = df.groupby('group', agg={
    'rows': vaex.agg.count(),
    'valid': vaex.agg.count('value'),
    'sum_x': vaex.agg.sum('x'),
    'mean_x': vaex.agg.mean('x'),
    'range_x': vaex.agg.max('x') - vaex.agg.min('x'),
}).sort('group')
assert summary.rows.tolist() == [3, 3]
assert summary.sum_x.tolist() == [9., 12.]
assert summary.range_x.tolist() == [4., 4.]
monthly = df.groupby(['year', 'month'], agg={'sum_x': vaex.agg.sum('x')})
assert monthly.sum_x.sum() == 21
counts = df.count(binby=['x', 'y'], limits=[[0., 7.], [0., 37.]], shape=(7, 4))
means = df.mean('x', binby=['x', 'y'], limits=[[0., 7.], [0., 37.]], shape=(7, 4))
assert counts.shape == (7, 4)
assert counts.sum() == 6
assert np.all(np.isnan(means[counts == 0]))
```

Keys in the aggregation dictionary name output columns; explicit aggregator objects
bind each expression. Do not pass pandas-style `lambda group:` functions. Group
order is not observation order. Sort a small summary by the real time coordinate,
and represent missing time bins explicitly before drawing connecting lines.
For grids, limits are intervals, not bin centers, and the last upper edge is excluded.
Validate retained counts, including missing and out-of-range rows.

## Joins, duplicates and filters

```python
lookup = vaex.from_arrays(group=np.array(['A', 'B']), offset=np.array([10., 20.]))
assert lookup.group.nunique() == len(lookup)
# extract fixes the row membership of the filtered view before joining.
left = df[df.x >= 4].extract()
joined = left.join(lookup, on='group', how='left')
assert len(joined) == 3
assert joined.offset.tolist() == [20., 10., 20.]
inner = left.join(lookup[lookup.group == 'A'].extract(), on='group', how='inner')
assert inner.x.tolist() == [5.]
```

Vaex `join` defaults to `how='left'`, supports left/right/inner, and uses one key
expression per side (`on`, or `left_on`/`right_on`). Lists of key names are not a
composite-key API. Use a documented upstream database/Arrow join for real composite
keys, or a collision-free encoding with an explicit validation contract; concatenating
strings with a separator can collide. Filter semantics are subtle: released docs warn
that underlying rows may participate, so extract the intended populations first.
Right-side duplicates can raise unless `allow_duplication=True`; enabling it can expand
rows. Check row counts, unmatched/null keys, duplicates and scientific identity afterwards.
Sorting and join indices consume RAM, even with memory-mapped source columns.

````

<a id="resource-c1c28303f09df650"></a>

### `references/io_operations.md`

<!-- embedded-resource: {"path":"references/io_operations.md","encoding":"utf-8","bytes":7742,"sha256":"675e9c2bda6fa87214d47e4e7888faaa51dbc173c30cdce667417b91d8bdca88"} -->
````markdown
# File I/O and remote data

Targets core 4.19.0 / HDF5 0.15.0. [Official I/O guide](https://vaex.io/docs/guides/io.html)
and released readers/writers define these contracts.

## Local format round trips

This small fixture uses a temporary directory. Real exports overwrite existing paths
by default: choose a new destination, verify it, then manage replacement explicitly.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import numpy as np
import pyarrow as pa
import pyarrow.csv as pacsv
import vaex

workspace = TemporaryDirectory()
root = Path(workspace.name)
df = vaex.from_arrays(id=np.array(['001', '002', '003']), x=np.array([1., 2., 3.]))
df['twice'] = 2 * df.x
paths = {ext: root / ('data.' + ext) for ext in ['hdf5', 'arrow', 'feather', 'parquet', 'csv']}
df.export_hdf5(str(paths['hdf5']), chunk_size=2)
df.export_arrow(str(paths['arrow']), chunk_size=2)  # Arrow IPC stream by default
df.export_feather(str(paths['feather']), compression='lz4')
df.export_parquet(str(paths['parquet']), compression='snappy', chunk_size=2)
df.export_csv(str(paths['csv']), index=False, chunk_size=2)
for ext in ['hdf5', 'arrow', 'feather', 'parquet']:
    reopened = vaex.open(str(paths[ext]))
    assert reopened.id.tolist() == ['001', '002', '003']
    assert reopened.twice.tolist() == [2., 4., 6.]
# Arrow stream and Arrow file readers differ:
with pa.input_stream(str(paths['arrow'])) as source:
    table = pa.ipc.open_stream(source).read_all()  # this small fixture fits in RAM
assert table.num_rows == 3
```

HDF5 means the Vaex tabular layout, not arbitrary HDF5. `export_hdf5` has no
`compression=` keyword. `mode='a'` appends a **different group**, not rows to the same
table. Do not implement incremental row export by repeatedly writing `/table` in append
mode. For compression use a tested Parquet/Feather format and verify type/null fidelity.
Nested Arrow structures and multidimensional columns have format-specific limits;
round-trip a representative fixture before a full conversion.

`export_arrow` defaults to a stream (`as_stream=True`); request `as_stream=False`
when an Arrow IPC file is required. `export_feather` uses its own Feather writer and
can materialize a table; do not assume its memory profile matches chunked Arrow export.
Compressed buffers cannot provide the same memory-map behavior as uncompressed columns.

## CSV types, chunking and conversion

```python
# Check raw column names before a CSV parser silently renames duplicates.
with paths['csv'].open(newline='', encoding='utf-8') as handle:
    headers = next(csv.reader(handle))
assert len(headers) == len(set(headers))
options = pacsv.ConvertOptions(column_types={'id': pa.string(), 'x': pa.float64(), 'twice': pa.float64()})
lazy = vaex.from_csv_arrow(str(paths['csv']), lazy=True, convert_options=options,
                           chunk_size='1MiB')
assert lazy.id.tolist() == ['001', '002', '003']
# pandas-backed reader is eager unless chunk_size or conversion is requested.
eager = vaex.from_csv(str(paths['csv']), dtype={'id': str})
assert eager.id.tolist() == ['001', '002', '003']
part_paths = []
for index, chunk in enumerate(vaex.from_csv(str(paths['csv']), chunk_size=2, dtype={'id': str})):
    chunk['offset'] = chunk.x + 10
    path = root / f'part-{index:04d}.hdf5'
    chunk.export_hdf5(str(path))
    part_paths.append(str(path))
combined = vaex.open_many(part_paths)
assert combined.offset.tolist() == [11., 12., 13.]
converted = vaex.from_csv(str(paths['csv']), convert=str(root / 'converted.hdf5'),
                          chunk_size=2, dtype={'id': str})
assert converted.id.tolist() == ['001', '002', '003']
```

Use `vaex.from_csv(..., chunk_size=...)` for the iterator; there is no public
`from_csv_chunked` function. `from_csv(..., convert=...)` writes intermediate parts
and a combined file, so budget temporary disk space as well as the final output.
Lazy CSV does schema/index work and does not support compressed CSV files in this
release. `convert_options` is the correct parameter for Arrow column type hints.
Inspect null spellings, delimiter, quoting, encoding and units. The metadata cache and
conversion-reuse logic are conveniences, not content-addressed provenance: record source
checksums and use a fresh destination when inputs change.

For SQL, use a bounded pandas/SQLAlchemy chunk iterator and export each chunk to a
separate file, then `vaex.open_many`. Collecting all chunks in a list retains all data
in RAM. SQL import/export is not a native Vaex database endpoint; parameter binding,
transactions and schema belong to the chosen database client. Never interpolate user
values into SQL or put passwords in examples/logs.

## State is separate from data

```python
state_path = root / 'expressions.json'
df.state_write(str(state_path))
fresh = vaex.from_arrays(id=np.array(['001', '002', '003']), x=np.array([1., 2., 3.]))
fresh.state_load(str(state_path), set_filter=False, trusted=True)
assert fresh.twice.tolist() == [2., 4., 6.]
workspace.cleanup()
```

A state file stores definitions, variables, selections and serialized functions; it is
not a data backup. Loading it can alter filters/columns and execute deserialized Python
objects. Use only trusted state plus matching schema/units/software versions.
`set_filter=False` prevents importing the training filter; validate target row count
and identities after transfer. Models appear only after their prediction transform is
attached to the saved DataFrame. See [ML](machine_learning.md).

## Remote/cloud I/O: source-verified, not service-tested

Core has native S3 handling through PyArrow with an s3fs fallback and GCS handling
through gcsfs. `fs_options` keys are backend-specific; an explicit `fs` object and
`fs_options` should not be combined. Remote reads may create a local file cache.
Examples below are illustrative and require an accessible object plus credentials
configured outside the code. They were checked against source, not run against accounts.

```python
s3 = vaex.open('s3://example-bucket/measurements.parquet',
               fs_options={'profile': 'research', 'region': 'us-east-1'})
gcs = vaex.open('gs://example-bucket/measurements.parquet',
                fs_options={'project': 'research-project'})
```

Do not assume installing `adlfs` makes an `az://` URI understood by every Vaex reader.
For another backend, configure its filesystem and verify a representative read with
`fs=` using that backend's current documentation. Native HDF5 writer is path/h5py based;
it does not offer `fs`/`fs_options` and should not be advertised as a cloud writer.
Stage locally, verify, and upload with the authorized storage client. Arrow/Parquet
writers expose filesystem options, but authenticated writes were not tested in this review.

## Vaex server: separate optional package

The current server guide and vaex-server 0.10.0 source use `vaex server`:

```bash
# Illustrative: requires vaex-server and a compatible file; local interface only.
vaex server --host 127.0.0.1 --port 9000 measurements=measurements.hdf5
```

```python
# Illustrative: server must already be running.
remote = vaex.open('ws://127.0.0.1:9000/measurements')
remote_mean = remote.mean('x')
```

The Python client uses the WebSocket protocol, not a guessed REST `/data` endpoint.
The name here is the explicit `measurements=` alias. Use the server's schema/docs
for REST clients; the skill does not define custom endpoints or pagination. External
access needs deployment-specific authentication and TLS; the basic CLI is not a
production authentication setup. Server startup/client compatibility and authenticated
remote operations were not executed here. [Server guide](https://vaex.io/docs/guides/server.html).

````

<a id="resource-3880cb39d55dd1e5"></a>

### `references/machine_learning.md`

<!-- embedded-resource: {"path":"references/machine_learning.md","encoding":"utf-8","bytes":10023,"sha256":"949bc57da3339971f1c5d3f161075c40f2f84279697f0e4344de802378760955"} -->
````markdown
# Machine learning and state transfer

Targets vaex-ml 0.19.0, core 4.19.0. See [official tutorial](https://vaex.io/docs/tutorial_ml.html)
and [released ML source](https://github.com/vaexio/vaex/tree/v4.19.0/packages/vaex-ml/vaex/ml).
Current package wheels are the runtime authority when the website or repository differs.

## Fit only on training observations

Split by the scientific sampling unit (participant, batch, site, or time) before any
imputation, scaling, feature selection, encoder fitting or resampling. Vaex's
`df.ml.train_test_split` slices an already shuffled frame; it does not guarantee a
random, stratified, grouped or temporal split. Model selection needs validation data
separate from the final test set. Target encoding on the same rows used to estimate
target means leaks labels; use out-of-fold training encodings and training-only
mappings for held-out rows. No Vaex target encoder here automatically cross-fits.

The following is a deterministic mechanics example, not an accuracy benchmark:

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import vaex
import vaex.ml
from vaex.ml.sklearn import Predictor, IncrementalPredictor
from sklearn.linear_model import LinearRegression, SGDRegressor

x = np.linspace(-1, 1, 60)
df = vaex.from_arrays(x=x, x2=x**2, target=3*x-2,
                      category=np.array(['A', 'B', 'C'] * 20),
                      binary=(x > 0).astype(int))
train, test = df[:40], df[40:]  # illustrative chronological split
scaler = vaex.ml.StandardScaler(features=['x'], prefix='scaled_')
train_scaled = scaler.fit_transform(train)
test_scaled = scaler.transform(test)
assert np.isclose(train_scaled.scaled_x.mean(), 0, atol=1e-12)
assert np.isclose(scaler.mean_[0], train.x.mean())
assert not np.isclose(test_scaled.scaled_x.mean(), 0)
model = Predictor(model=LinearRegression(), features=['scaled_x'], target='target',
                  prediction_name='prediction')
model.fit(train_scaled)
scored = model.transform(test_scaled)
assert np.allclose(scored.prediction.to_numpy(), test.target.to_numpy())
```

`Predictor.fit()` materializes the full feature matrix and target; wrapping sklearn
in Vaex does not make its fit out of core. `transform()` attaches a lazy prediction
expression; evaluating all predictions still allocates their full result. For
incremental training, choose an estimator whose `partial_fit` genuinely supports the
problem and configure batches/epochs explicitly:

```python
incremental = IncrementalPredictor(
    model=SGDRegressor(random_state=7, learning_rate='constant', eta0=0.01),
    features=['scaled_x'], target='target', batch_size=8, num_epochs=2,
    prediction_name='online_prediction', shuffle=False,
)
incremental.fit(train_scaled)
assert np.isfinite(incremental.transform(test_scaled).online_prediction.to_numpy()).all()
```

A classifier usually needs `partial_fit_kwargs={'classes': ...}` with the fixed
class set. Vaex's `shuffle=True` shuffles within a batch, not necessarily across the
whole dataset. Batch training can differ from a single full fit; assess convergence,
ordering effects and held-out calibration rather than merely checking finite predictions.

## Transformers: current classes and behavior

Transformations generally return a shallow copy with virtual output columns. Fitting
still computes statistics/mappings, and these may allocate substantial state. Explicit
prefixes make feature references unambiguous; inspect actual output names.

```python
for transformer in [
    vaex.ml.MinMaxScaler(features=['x'], feature_range=(-1, 1)),
    vaex.ml.MaxAbsScaler(features=['x']),
    vaex.ml.RobustScaler(features=['x']),
    vaex.ml.LabelEncoder(features=['category']),
    vaex.ml.OneHotEncoder(features=['category']),
    vaex.ml.FrequencyEncoder(features=['category'], unseen='nan'),
    vaex.ml.KBinsDiscretizer(features=['x'], n_bins=3, strategy='uniform'),
]:
    transformed_train = transformer.fit_transform(train)
    transformed_test = transformer.transform(test)
    assert len(transformed_train) == len(train)
    assert len(transformed_test) == len(test)
    assert len(transformed_test.get_column_names()) > len(test.get_column_names())
# One scalar period per transformer, not a list of periods.
cycle = vaex.ml.CycleTransformer(features=['x'], n=24)
cyclic = cycle.fit_transform(train)
assert np.allclose(cyclic.x_x.to_numpy()**2 + cyclic.x_y.to_numpy()**2, 1)
pca = vaex.ml.PCA(features=['x', 'x2'], n_components=2)
pca.fit(train)
projected = pca.transform(test)
assert projected[['PCA_0', 'PCA_1']].values.shape == (20, 2)
assert np.isclose(sum(pca.explained_variance_ratio_), 1)
random_projection = vaex.ml.RandomProjections(features=['x', 'x2'], n_components=2)
assert len(random_projection.fit_transform(train)) == len(train)
```

- `RandomProjections` is plural; `KBinsDiscretizer` replaces the nonexistent `Discretizer` example.
- `MaxAbsScaler` uses the default `absmax_scaled_` prefix. One-hot outputs depend on
  fitted category values; do not infer a fixed naming/schema contract from a toy example.
- Labels encode categories as integers without establishing a scientific order.
  One-hot state can be very large for high cardinality; define unseen/missing policy.
- `BayesianTargetEncoder(features=[...], target=..., weight=..., unseen='nan')`
  is the current class. Unseen choices are `'nan'` or `'zero'`, not automatically
  the global mean. `WeightOfEvidenceEncoder` requires a meaningful binary target
  and training-only estimates. Neither repairs label leakage.
- Standard scaling divides by standard deviation, not variance. Check zero/near-zero
  dispersion, missingness and nonfinite results before model fitting.
- RobustScaler and quantile discretization use approximate percentile machinery;
  their boundaries need independent scientific checks. PCA covariance state is
  quadratic in feature count; scale comparable quantities when appropriate and
  retain loadings/explained variance. Component signs may flip without changing the subspace.

## K-means

```python
from vaex.ml.cluster import KMeans
clusterer = KMeans(features=['x', 'x2'], n_clusters=2, max_iter=10,
                   random_state=7, prediction_label='cluster')
clusterer.fit(train)
clusters = clusterer.transform(test)
assert len(clusterer.cluster_centers) == 2
assert set(clusters.cluster.tolist()) <= {0, 1}
```

The class lives in `vaex.ml.cluster`; fitted centers are `cluster_centers`, without
an underscore. Default prediction name is `prediction_kmeans`. It uses Numba kernels
and repeated passes. Empty clusters, scaling, seeds and convergence require checking;
finite labels in a toy test do not demonstrate useful clusters or biological subtypes.

## Boosting adapters

Current classes live in `vaex.ml.xgboost.XGBoostModel`,
`vaex.ml.lightgbm.LightGBMModel`, and `vaex.ml.catboost.CatBoostModel`.
`params` and `num_boost_round` belong in the constructor, not as duplicate keywords
to `.fit`. Tiny native fits were run with XGBoost 3.4.1, LightGBM 4.7.0 and CatBoost
1.2.10; these establish API execution only.

```python
from vaex.ml.xgboost import XGBoostModel
booster = XGBoostModel(
    features=['x'], target='target', prediction_name='boost_prediction',
    params={'objective': 'reg:squarederror', 'max_depth': 2, 'nthread': 2},
    num_boost_round=3,
)
booster.fit(train)
boosted = booster.transform(test)
assert np.isfinite(boosted.boost_prediction.to_numpy()).all()
```

XGBoost and LightGBM adapters construct full in-memory training matrices; their
Vaex wrappers do not imply external-memory learning. LightGBM fit accepts
`valid_sets`/`valid_names` and converts its callback options internally. CatBoost
accepts `evals` and optional `batch_size`; its batch mechanism trains/sums models,
which is not interchangeable with one full-data fit. Set prediction semantics
explicitly: CatBoost defaults to `prediction_type='Probability'`; labels and probabilities
are different outputs. For regression set `prediction_type='RawFormulaVal'`; the
default probability mode can produce two columns even for an RMSE-trained model. For sklearn use `prediction_type='predict_proba'` when needed,
and choose the desired class column using the fitted estimator's `classes_`.

## TensorFlow: source-verified only

There is no `vaex.ml.keras` module in 0.19.0. `vaex.ml.tensorflow.KerasModel` wraps a
**fitted** model for inference; its `.fit()` deliberately raises `NotImplementedError`.
Train with TensorFlow's own API or the optional `df.ml.tensorflow.to_keras_generator`
after checking that integration against the actual TensorFlow/Keras version. TensorFlow
was not installed or executed for this review. Do not promise a `target`/`epochs`
training interface on this wrapper or model serialization portability across Keras versions.

## Save attached predictions and preserve target rows

```python
# Fitting alone does not attach prediction expressions to the frame being saved.
train_with_prediction = model.transform(train_scaled)
with TemporaryDirectory() as directory:
    state = Path(directory) / 'pipeline.json'
    train_with_prediction.state_write(str(state))
    fresh = df[40:].copy()
    fresh.state_load(str(state), set_filter=False, trusted=True)
    assert len(fresh) == len(test)
    assert fresh.x.tolist() == test.x.tolist()
    assert np.allclose(fresh.prediction.to_numpy(), scored.prediction.to_numpy())
```

Only load trusted state: models/functions can use pickle-like executable serialization.
State restores transformations, not raw data or experimental provenance. Confirm names,
types, units, row membership, class order and package versions on load; a training
filter must not silently become an inference filter. Evaluate with design-appropriate
held-out metrics and uncertainty; fold standard deviation is not a confidence interval.
Resampling/weights and feature selection belong inside training folds, never on the test
population. Exact row alignment must be preserved between targets and predictions.

````

<a id="resource-3741cda40509d811"></a>

### `references/performance.md`

<!-- embedded-resource: {"path":"references/performance.md","encoding":"utf-8","bytes":5191,"sha256":"e5bec7956026b38471c48c1d546f666a151e6bff176d8330bee5a0374aeed65e"} -->
````markdown
# Performance and memory

Targets core 4.19.0. See [caching](https://vaex.io/docs/guides/caching.html),
[configuration](https://vaex.io/docs/conf.html), and released executor/cache source.

## Batch independent reductions

```python
import asyncio
import numpy as np
import vaex

df = vaex.from_arrays(x=np.arange(10.), y=np.arange(10.) ** 2)
df['derived'] = df.x ** 2 + df.y
pending = [df.derived.mean(delay=True), df.x.std(delay=True), df.y.sum(delay=True)]
df.execute()
values = [task.get().item() for task in pending]
assert np.allclose(values, [57., np.std(np.arange(10.)), 285.])

async def compute(frame):
    mean = frame.x.mean(delay=True)
    count = frame.count(delay=True)
    await frame.execute_async()
    return mean.get().item(), count.get().item()

assert asyncio.run(compute(df)) == (4.5, 10)
```

In a notebook with a running event loop, use `await compute(df)` instead of
`asyncio.run`. Defining an expression or virtual column defers per-row evaluation;
ordinary reductions execute now. Promises must be executed before `.get()`.
There is no public `vaex.execute([tasks])` collection API. Batching compatible tasks
can share scans, but "one pass" is not universal: limits, means, variance or dependant
tasks can need preliminary work. Measure actual data passes and timing on the target workload.

## Memory boundaries

| Operation | Allocation to plan for |
| --- | --- |
| HDF5/Arrow open | Metadata, handles, mapped/address space and accessed pages |
| Virtual columns | Expression metadata and per-chunk temporary arrays |
| Filters/selections | Boolean masks and selection/cache metadata |
| Reductions/grids | Chunk buffers and grid accumulators; grid size grows with dimensions |
| Groupby/unique/join/sort | Cardinality dictionaries, output tables and/or row index arrays |
| `.values`, `.to_numpy()`, unchunked pandas conversion | Requested full arrays |
| `.materialize()` | Full selected virtual columns in memory |
| sklearn `Predictor.fit` | Full feature matrix and target, plus estimator allocations |

`df.byte_size()` describes data bytes, not resident memory or a process limit.
`df.is_local()` tells whether the frame is local rather than a remote server frame;
it accepts no column argument and does not indicate virtual columns or memory mapping.
Use `df.virtual_columns` to inspect derived definitions. `df.copy()` is shallow.

```python
assert 'derived' in df.virtual_columns
assert df.is_local()
materialized = df.materialize('derived')  # small fixture only
assert 'derived' not in materialized.virtual_columns
assert np.allclose(materialized.derived.to_numpy(), 2 * np.arange(10.) ** 2)
rows = 0
for start, stop, chunk in df[['x', 'derived']].to_pandas_df(chunk_size=3):
    assert len(chunk) == stop - start
    rows += len(chunk)
assert rows == 10
```

Export already evaluates virtual columns in chunks. Materializing first is not a fix
for an out-of-memory export. Reduce selected columns/chunk size, bound group cardinality,
check disk capacity and profile the actual operation instead. Avoid collecting all
pandas chunks into a list, which reconstructs the full allocation.

## Explicit caching and timing

`vaex.cache` starts disabled unless configured. A repeated mean is not guaranteed to
be cached. Optional `cachetools` supplies the bounded in-memory cache below:

```python
import time
import vaex.cache

with vaex.cache.memory(maxsize='8MiB', clear=True):
    first = df.x.mean()
    second = df.x.mean()
    assert first == second
with vaex.cache.off():
    start = time.perf_counter()
    result = df.y.sum()
    elapsed = time.perf_counter() - start
assert result == 285
print({'elapsed_seconds': elapsed, 'column_bytes': df.byte_size()})
```

Cache budget is not a total-RSS cap. Cached results, operating-system file cache and
warm compiled kernels can change timing; report warm/cold conditions, package versions,
row/column counts, dtype, hardware, storage and workload. No universal billion-rows-per-second
claim applies to arbitrary expressions or files. Use Python profiling tools or timing;
`with vaex.profiler():` is not a supported context manager.

Set `VAEX_NUM_THREADS` in the process environment before starting Python for repeatable
thread limits. Avoid oversubscription with BLAS/Numba/estimator threads. More threads
can increase per-worker buffers and do not guarantee faster I/O.

## Other execution engines

Core 4.19.0 does not have `to_dask_dataframe()`. Its documented Dask integration is
`to_dask_array()` for numerical arrays; that alone does not provision a distributed
cluster. Core pins Dask `<2024.9`, so current standalone Dask recommendations cannot
be transplanted into this environment without compatibility work. [Dask guide](https://vaex.io/docs/guides/dask.html).

For custom functions, prefer built-in expression operations. `df.apply(function,
arguments=[...], vectorize=True)` calls the function on array chunks and can allocate
chunk outputs; `vectorize=False` has different, row-function behavior. Verify types,
nulls and independent numerical results. JIT compilation does not create a nonexistent
`Expression.custom_agg` API, and compilation time is separate from steady-state timing.

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":4620,"sha256":"0fcbb7428daa8652c2e7229086e7674e74971ef07974efd07f72c84047b54e17"} -->
````markdown
# Release review and verification

Reviewed 2026-10-01 against current primary documentation, PyPI release metadata and
released source. This skill documents Vaex 4.19.0/core 4.19.0, HDF5 0.15.0, viz 0.6.0
and ML 0.19.0. The core wheel requires Python `>=3.9,<3.13`; meta-package version and
upload date alone do not establish interpreter or NumPy support.

## Native evidence

Python 3.12.10 on macOS ARM; NumPy 2.5.3, pandas 2.3.3, PyArrow 25.0.1,
Matplotlib 3.11.2, scikit-learn 1.9.1, Dask 2024.8.2, Numba 0.68.0,
XGBoost 3.4.1, LightGBM 4.7.0, CatBoost 1.2.10, cachetools 7.2.0.
Dependencies were installed in a separate environment, never the project environment.

The repository suite executes 23 runnable Python documentation blocks and additional
behavior checks (18 tests total): numerical expressions, filters/nulls/NaNs, population
variance, approximate percentiles, explicit grouped aggregators, grid orientation and
upper-edge exclusion, extracted joins with duplicate keys, async reductions, bounded
pandas conversion, cache controls, five local file formats, HDF5 group append, scalers,
encoders, PCA/projections, KMeans, sklearn full/incremental fits, three boosting adapters,
probability class axis, trusted model-state transfer without importing the training
filter, vectorized apply, and numerical Dask-array conversion. Histogram/scatter/grid
PNGs were rendered and visually checked for axes, labels, transposition and cropping.

The heatmap failure with current Matplotlib was reproduced: Vaex calls removed
`matplotlib.cm.get_cmap`. The documented fallback uses Vaex's bounded grid aggregation
and native Matplotlib `pcolormesh`; no monkeypatch or legacy plotting claim is made.
CatBoost's default Probability output was also observed on an RMSE-trained model;
regression checks explicitly use `RawFormulaVal`.

These tiny checks establish API mechanics and numerical invariants, not billion-row
performance, memory peaks, statistical calibration, model convergence or scientific validity.
Approximate percentiles need not match NumPy's interpolation convention. No data
were obtained from external scientific datasets and no cloud/server write occurred.

## Source-only boundaries

The installed contents of 23 core, HDF5, viz and ML modules were compared byte-for-byte
with the official `v4.19.0` tag and matched. Additional current server 0.10.0 and
Jupyter 0.9.0 wheel sources were inspected for commands/accessors. Their optional
integrations remain illustrative:

- S3/GCS filesystem handling and authentication-option routing were inspected;
  no authenticated cloud reads/writes, Azure integration or provider endpoint was tested.
- Vaex server uses `vaex server` and a named WebSocket DataFrame URL. No running
  server, TLS/auth deployment or Python-client round trip was validated. The skill
  does not invent REST endpoints or pagination semantics.
- Widget accessor names were checked in Jupyter source; no notebook frontend was tested.
- TensorFlow `KerasModel.fit` is intentionally unimplemented; inference-wrapper source
  was checked but no TensorFlow installation/training/inference/serialization was run.
- FITS/vaex-astro, arbitrary external HDF5 schemas, large remote data and other
  platforms remain unexecuted. Use small representative round trips before production use.

## Primary sources

- [Core 4.19.0 metadata and wheels](https://pypi.org/project/vaex-core/4.19.0/)
- [Vaex 4.19.0 meta-package](https://pypi.org/project/vaex/4.19.0/)
- [ML 0.19.0](https://pypi.org/project/vaex-ml/0.19.0/)
- [HDF5 0.15.0](https://pypi.org/project/vaex-hdf5/0.15.0/)
- [Viz 0.6.0](https://pypi.org/project/vaex-viz/0.6.0/)
- [Official tagged source](https://github.com/vaexio/vaex/tree/v4.19.0/packages)
- [API reference](https://vaex.io/docs/api.html)
- [I/O guide](https://vaex.io/docs/guides/io.html)
- [Missing values](https://vaex.io/docs/guides/missing_or_invalid_data.html)
- [Async execution](https://vaex.io/docs/guides/async.html)
- [Caching](https://vaex.io/docs/guides/caching.html)
- [Dask arrays](https://vaex.io/docs/guides/dask.html)
- [ML tutorial](https://vaex.io/docs/tutorial_ml.html)
- [Server guide](https://vaex.io/docs/guides/server.html)
- [Notebook integration](https://vaex.io/docs/tutorial_jupyter.html)
- [Matplotlib 3.9 API removals](https://matplotlib.org/stable/api/prev_api_changes/api_changes_3.9.0.html)

Earlier references mixed pandas/NumPy conventions with unsupported Vaex calls.
This refresh preserves the six existing capability areas, consolidates repeated
examples and removes unsupported APIs rather than claiming them as untested recipes.

````

<a id="resource-00df5cf15abd2f31"></a>

### `references/visualization.md`

<!-- embedded-resource: {"path":"references/visualization.md","encoding":"utf-8","bytes":5087,"sha256":"c04a5655f3262cf789c9d38579bab3282099d686acefe33e88cbacc1c1b8d458"} -->
````markdown
# Visualization without full-data arrays

Vaex can aggregate all eligible rows into a small grid; resolution and range still
hide within-bin detail and excluded observations. A density plot is not a lossless
representation. Sources: [Vaex plotting](https://vaex.io/docs/guides/advanced_plotting.html)
and [Matplotlib API removal](https://matplotlib.org/stable/api/prev_api_changes/api_changes_3.9.0.html).

## Current compatibility and supported names

`df.viz.histogram`, `df.viz.heatmap`, and `df.viz.scatter` are the supported accessor
names. `plot1d`/`plot` are deprecated aliases. Use `what='mean(z)'`, `'std(z)'`,
`'sum(z)'`, or `'count(*)'`; calling `df.z.mean()` first produces a scalar, not a
binned statistic instruction. A 1D histogram uses `.histogram`, not a one-axis heatmap.

**Verified limitation:** core 4.19.0's default heatmap reduction calls removed
`matplotlib.cm.get_cmap`, raising `AttributeError` under Matplotlib 3.11.2. An old
plotting environment may run it, but was not tested here. Use the executed grid
recipe below with current Matplotlib; do not patch global Matplotlib functions silently.
The high-level heatmap also does not accept generic `ax=`, `dpi=`, or `alpha=` kwargs.

## Histogram and bounded scatter

```python
import numpy as np
import vaex
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
x = rng.normal(size=1000)
y = 0.5 * x + rng.normal(size=1000)
df = vaex.from_arrays(x=x, y=y, z=x + y)
plt.figure(figsize=(6, 4))
df.viz.histogram('x', limits=[-4, 4], shape=32, show=False,
                 xlabel='x (arbitrary units)', ylabel='Count')
plt.savefig('vaex-histogram.png', dpi=120, bbox_inches='tight')
plt.close()
sample = df.sample(n=100, random_state=7)
plt.figure(figsize=(6, 4))
sample.viz.scatter('x', 'y', s=8, alpha=0.6)
plt.xlabel('x (arbitrary units)')
plt.ylabel('y (arbitrary units)')
plt.savefig('vaex-scatter.png', dpi=120, bbox_inches='tight')
plt.close()
```

Always bound rows before conversion: `df[:1000].x.to_numpy()`, not
`df.x.values[:1000]`, which evaluates the full column first. A scatter plot is a
sample; state how it was selected. Higher image DPI does not add information to a grid.

## Count and mean grids with correct coordinates

```python
limits = [[-4., 4.], [-4., 4.]]
shape = (32, 24)  # x bins, y bins
count_task = df.count(binby=['x', 'y'], limits=limits, shape=shape, delay=True)
mean_task = df.mean('z', binby=['x', 'y'], limits=limits, shape=shape, delay=True)
df.execute()
counts, means = count_task.get(), mean_task.get()
in_range = ((df.x >= -4) & (df.x < 4) & (df.y >= -4) & (df.y < 4))
retained = int(df.count(selection=in_range))
assert int(counts.sum()) == retained
x_edges = np.linspace(*limits[0], shape[0] + 1)
y_edges = np.linspace(*limits[1], shape[1] + 1)
fig, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
count_image = axes[0].pcolormesh(x_edges, y_edges, np.log10(counts.T + 1),
                                 shading='flat', cmap='viridis')
mean_image = axes[1].pcolormesh(x_edges, y_edges, np.ma.masked_where(counts.T == 0, means.T),
                                shading='flat', cmap='coolwarm')
fig.colorbar(count_image, ax=axes[0], label='log10(count + 1)')
fig.colorbar(mean_image, ax=axes[1], label='Mean z (arbitrary units)')
for ax in axes:
    ax.set(xlabel='x (arbitrary units)', ylabel='y (arbitrary units)')
axes[0].set_title(f'Count: {retained}/{len(df)} rows within limits')
axes[1].set_title('Mean z; empty bins masked')
fig.savefig('vaex-grids.png', dpi=120, bbox_inches='tight')
plt.close(fig)
```

Vaex grid order follows `binby`: transpose for plotting rows=y, columns=x.
`pcolormesh` receives edges. For contours/quiver compute centers as
`(edges[:-1] + edges[1:]) / 2`; endpoints are not centers. Supply the same grid/limits
to every layer. Mean vectors show averaged components, not individually observed paths.

`limits='99.7%'` is a percentile range, not a universal three-standard-deviation or
confidence interval rule. Report exclusions; use prespecified/common limits and color
scales for comparisons. Means in sparsely populated bins may be unstable: retain counts
and mask according to a justified count threshold. Show zero counts distinctly from
missing means. Saving PDF/SVG does not make raster heatmap cells infinite-resolution data.

## Notebook interactivity: illustrative only

Optional `vaex-jupyter` 0.9.0 registers `df.widget`; current source exposes:

```python
import vaex.jupyter
histogram_widget = df.widget.histogram('x', limits=[-4, 4])
heatmap_widget = df.widget.heatmap('x', 'y', limits=[[-4, 4], [-4, 4]], shape=64)
selection_widget = df.widget.selection_expression(initial_value='x > 0')
```

These widgets require a functioning Jupyter frontend and its compatible widget
extensions; source verification is not browser interaction testing. The old
`plot_widget`/`scatter_widget` examples are not this accessor's current contract.
For Plotly/other renderers, send only the aggregated grid plus centers/edges and
coverage metadata; do not materialize the entire DataFrame to make a heatmap.

````
