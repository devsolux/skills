---
name: bioinformatics-flowkit
description: "Analyzes flow cytometry data with FlowKit, including spillover compensation, logicle and biexponential transforms, hierarchical gating, GatingML strategies, and supported FlowJo 10 workspaces. Use for reproducible gate counts, population percentages, gated fluorescence summaries, or reproducing a FlowJo analysis in Python. For FCS metadata inspection or file-format repair alone, use FlowIO."
relations: "bioinformatics-flowio, bioinformatics-scanpy, data-science-statistical-analysis"
metadata:
  category: "bioinformatics"
  display-name: "FlowKit"
  source-file: "bioinformatics/bioinformatics-flowkit.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Analyzes flow cytometry data with FlowKit, including spillover compensation, logicle and biexponential transforms, hierarchical gating, GatingML strategies, and supported FlowJo 10 workspaces."
---

# FlowKit

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-flowkit --output /tmp/bioinformatics-flowkit-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use FlowKit to apply or build cytometry gating strategies, analyze batches of
FCS samples, or reproduce supported FlowJo workspace analyses. It supports
GatingML 2.0 and a **subset of FlowJo 10 features**. Import success alone does
not establish agreement with FlowJo.

The examples and bundled helper target **FlowKit 1.3.2 on Python 3.13**.
Upstream supports additional Python versions; those were not exercised here.
The helper and examples were tested on synthetic FCS data, including a public
FlowJo 10.7.1 synthetic workspace fixture. They are not biological validation.

## Install

Use a separate environment; FlowKit 1.3.2 requires NumPy >2 and pandas <3:

```bash
uv venv --python 3.13 .venv-flowkit
uv pip install --python .venv-flowkit/bin/python "flowkit==1.3.2"
.venv-flowkit/bin/python -c "import flowkit; print(flowkit.__version__)"
```

The scientific package is BSD-3-Clause licensed; this skill is MIT licensed.

## Workflow

1. **Identify the analysis definition.** Use `Session` for a programmatic or
   GatingML strategy; use `Workspace` for FlowJo sample-specific gates,
   compensation, and transforms. Request the actual strategy or controls when
   biological thresholds have not been supplied.
2. **Inspect samples and channel identities.** Match detector/PnN labels to
   compensation matrices and gate dimensions; PnS marker names may be empty or
   repeated. Verify sample IDs: the default is FCS `$FIL`, which can differ
   from the current filename. Reject ID collisions before loading a batch.
3. **Establish the coordinate system.** Determine whether the supplied events
   are already compensated. Apply compensation before nonlinear transforms;
   match gate thresholds to the same transformed or untransformed coordinates.
   See [compensation and gating](#resource-06eb8bbf59f5ff0d).
4. **Check the hierarchy.** Preserve parent gates and full gate paths, including
   `root`. For a study, review acquisition/time stability, debris exclusion,
   singlets, viability, and phenotype gates as appropriate to its panel. Use
   single-stain controls for compensation and suitable negative/FMO controls
   for positivity; demonstration thresholds are not transferable biology.
5. **Analyze and inspect.** Run on all events, then check gate overlays and
   sample-level QC. A plot's subsample is not the population denominator.
   Review warnings and compare representative imported results to FlowJo.
6. **Export counts with denominators and provenance.** Keep gate paths,
   sample IDs, total event counts, input hashes, package versions, and the
   analysis definition. Keep biological replicates identifiable; events from
   one specimen are not independent experimental replicates.

## Apply an existing strategy

Set `FLOWKIT_SKILL_DIR` to this skill's installed directory. From the repository
root it is `.`. Paths below represent the user's local inputs.

```bash
FLOWKIT_SKILL_DIR="."
uv run --no-project --python 3.13 --with "flowkit==1.3.2" \
  python "$FLOWKIT_SKILL_DIR/scripts/analyze_gates.py" \
  --gatingml gates.xml --fcs sample.fcs --output-dir results-gatingml
```

For a FlowJo workspace, supply **every FCS file in the selected group**:

```bash
uv run --no-project --python 3.13 --with "flowkit==1.3.2" \
  python "$FLOWKIT_SKILL_DIR/scripts/analyze_gates.py" \
  --workspace study.wsp --group "Study" \
  --fcs sample-a.fcs sample-b.fcs --output-dir results-workspace
```

The helper writes `gate_report.csv` and `provenance.json` to a new directory.
Each row includes `sample_event_count`, `parent_event_count`, and a full
`population_path`; empty-parent percentages are blank and flagged with
`relative_percent_defined=False`.
It rejects duplicate sample IDs, missing/extra workspace-group samples,
zero-event samples, and strategies without gates. It uses explicit input files,
does not follow paths embedded in the workspace, and runs without
multiprocessing or transformed-event caching. It still loads each sample into
memory; use manageable batches via the Python API for large studies.

`--filename-as-id` deliberately switches from `$FIL` to file basenames. Use it
only when those names match the analysis definition. See
[workspace analysis](#resource-05274a9790412d31) for partial-group
analysis, result interpretation, and fluorescence summaries.

## Build a strategy in Python

This runnable example uses `sample.fcs` with `FSC-A`, `FL1-A`, and `FL2-A`.
The matrix, thresholds, and transform parameters are **synthetic teaching
values**. Replace them with the study's validated settings.

```python
import flowkit as fk
import numpy as np

sample = fk.Sample("sample.fcs")
strategy = fk.GatingStrategy()
strategy.add_comp_matrix(
    "spill", fk.Matrix(
        np.array([[1.0, 0.1], [0.2, 1.0]]), ["FL1-A", "FL2-A"],
        fluorochromes=["FITC", "PE"],
    )
)
logicle = fk.transforms.LogicleTransform(
    param_t=262144, param_w=0.5, param_m=4.5, param_a=0
)
strategy.add_transform("logicle", logicle)
strategy.add_gate(
    fk.gates.RectangleGate("Cells", [
        fk.Dimension("FSC-A", range_min=50, range_max=300)
    ]),
    gate_path=("root",),
)
thresholds = logicle.apply(np.array([50.0, 600.0]))
strategy.add_gate(
    fk.gates.RectangleGate("Positive", [
        fk.Dimension(
            "FL1-A", compensation_ref="spill", transformation_ref="logicle",
            range_min=float(thresholds[0]), range_max=float(thresholds[1]),
        )
    ]),
    gate_path=("root", "Cells"),
)
session = fk.Session(gating_strategy=strategy, fcs_samples=[sample])
session.analyze_samples(use_mp=False)
report = session.get_analysis_report()
print(report[["sample_id", "gate_path", "gate_name", "count",
              "absolute_percent", "relative_percent"]])
with open("gates.xml", "xb") as handle:
    session.export_gml(handle)
```

GatingML exports a template by default. When custom per-sample gates exist,
use `session.export_gml(handle, sample_id=sample.id)` for that sample's strategy.
A single template export does not preserve every sample-specific override.

## Interpretation checks

- `count` is the number of events passing the gate and its ancestors.
- `absolute_percent` is percent of all sample events; `relative_percent` is
  percent of the immediate parent. These are percentages, not fractions.
- Gate names can repeat under different parents. In the helper's output use
  `(sample_id, population_path)` as the identifier. Paths are JSON arrays
  inside CSV cells. FlowKit's native report stores a quadrant's owner
  separately in `quadrant_parent`; its `gate_path` alone omits that owner.
- A zero-event parent makes a child percentage biologically undefined;
  FlowKit 1.3.2 reports zero for ordinary children and NaN for quadrants.
  The helper exports both as blank with an explicit false flag. This differs
  from a defined 0% for an empty gate whose parent contains events.
- Compensated negative fluorescence is legitimate. Do not clip it to zero or
  discard those events merely to permit a logarithmic transform.
- Define whether “MFI” means mean or median and name the event source.
  A transformed display value is not an intensity on the original scale.

## References

- [Compensation and gating](#resource-06eb8bbf59f5ff0d): event
  sources, detector order, transform semantics, gate paths, and plotting.
- [Workspaces and results](#resource-05274a9790412d31): sample
  matching, missing FCS files, FlowJo limits, and gated fluorescence summaries.
- [FlowKit API](https://flowkit.readthedocs.io/en/latest/api.html) and
  [versioned source](https://github.com/whitews/FlowKit/tree/1.3.2): consult
  signatures when moving beyond the tested release.
- [FlowKit publication](https://doi.org/10.3389/fimmu.2021.768541): cite the
  software and version in scientific methods when used for analysis.

## Runtime notes

### Environment and dependencies

Requires Python 3.13 with flowkit==1.3.2 for the tested environment. Dependencies include FlowIO, FlowUtils, NumPy, pandas, SciPy, lxml, and Bokeh. Installation needs network access; analysis uses local FCS/XML/WSP files without credentials. FlowUtils needs a C compiler if a compatible wheel is unavailable.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/compensation-and-gating.md`](#resource-06eb8bbf59f5ff0d)
- [`references/workspaces-and-results.md`](#resource-05274a9790412d31)
- [`scripts/analyze_gates.py`](#resource-7e6aef90ce664d12)

<a id="resource-06eb8bbf59f5ff0d"></a>

### `references/compensation-and-gating.md`

<!-- embedded-resource: {"path":"references/compensation-and-gating.md","encoding":"utf-8","bytes":4878,"sha256":"d9a84ff2a42a3148c8e90e50a8b39fbfd8a30e52852edb98103f66cc21db80f0"} -->
````markdown
# Compensation, transforms, and gates

## Event sources are different representations

FlowKit `Sample` uses FlowIO preprocessing by default: gain, logarithmic FCS
encoding, and time scaling are applied when loading. Consequently,
`sample.get_events(source="raw")` is **before compensation/transforms**, not
necessarily the values encoded in the FCS DATA segment. Reserve
`preprocess=False` for explicitly investigating encoding; it changes the
coordinate system and may make an existing strategy inappropriate.

`source="comp"` requires compensation to have been applied to the Sample;
`source="xform"` requires transformation. The default event source is `xform`,
so specify the source instead of relying on it. Gating a Sample through a
`GatingStrategy` processes its own event arrays; do not assume that it also
populates the Sample's `comp` or `xform` arrays.

## Compensation

Construct `fk.Matrix(spill_data_or_file, detectors, fluorochromes=None)` using
detector/PnN names in the matrix's order. Inputs can be a NumPy matrix, an FCS
spillover keyword string, or supported spillover text. Marker/PnS labels are
annotations and do not replace detector identity. Confirm that all detectors
are present, the matrix is finite and nonsingular, and the fluorescence panel
matches the controls. An identity matrix means no cross-channel spillover; it
is not a fallback for a missing matrix.

For GatingML export in 1.3.2, supply nonempty `fluorochromes` labels as well.
Omitting them leaves empty labels in the exported XML, which fails GatingML
schema validation on re-import even though in-memory gating works. Use the
panel's actual fluorochrome names in matrix order and verify the round-trip.

For a programmatic strategy, register it with
`strategy.add_comp_matrix("spill", matrix)` and set
`compensation_ref="spill"` on the relevant `Dimension`s. The special reference
`"FCS"` uses spillover metadata from each sample; check that every sample has
the intended metadata before using it. The default dimension reference is
`"uncompensated"`. Merely registering a matrix does not apply it to all gates.

For direct fluorescence summaries, use `sample.apply_compensation(matrix)`
and explicitly read `source="comp"`. This starts from that Sample's raw event
array. It cannot detect that the FCS itself was exported already compensated;
verify export provenance to avoid compensating such data a second time.

Classical spillover compensation is not a general replacement for spectral
unmixing. Confirm how spectral-instrument data were unmixed and exported.

## Transform and threshold coordinates

`LogicleTransform(param_t, param_w, param_m, param_a)` handles signed
fluorescence. Match parameters to the acquisition and analysis definition;
the values in the quick start are illustrative. FlowJo's
`WSPBiexTransform` is a distinct transform; substituting logicle or an
arbitrary arcsinh cofactor can change imported gate membership.

Register transforms with `strategy.add_transform(id, transform)` and reference
that ID on each dimension needing it. Gate vertices/bounds must be in the
coordinates of that dimension. If a scientifically justified threshold is on
the untransformed compensated scale, transform that threshold with the same
object used for the data, as the quick start does. Do not transform imported
workspace gates again; the workspace parser handles their coordinates.

## Hierarchy and visual checks

Top-level gates have path `("root",)`. A child of `Cells` has path
`("root", "Cells")`; the gate's own name is excluded from its path. Rectangle
lower bounds are inclusive and upper bounds exclusive. Missing bounds are
unbounded. Polygon boundaries and events near thresholds require particular
care when comparing software implementations.

Get Boolean event masks using
`session.get_gate_membership(sample_id, gate_name, gate_path=path)`. Masks
retain the original sample's event order and cover the entire sample. Their
sum should match the reported count, and child masks should be subsets of
their parents. Boolean/overlapping gates need not sum to the parent count;
mutually exclusive quadrants should be checked as a partition when applicable.

`session.plot_gate(sample_id, gate_name, gate_path=path)` returns a Bokeh plot.
Save it with `bokeh.plotting.save`, using `bokeh.resources.INLINE` when the
HTML must work offline. Inspect events and gate boundaries in matching
coordinates; plotting uses subsampling for large samples, while analysis
uses full event arrays. Plotting is not evidence that controls support a gate.

## Primary sources

- [Sample API](https://flowkit.readthedocs.io/en/latest/sample.html)
- [Matrix API](https://flowkit.readthedocs.io/en/latest/matrix.html)
- [Dimension API](https://flowkit.readthedocs.io/en/latest/dimension.html)
- [GatingStrategy API](https://flowkit.readthedocs.io/en/latest/gating_strategy.html)

````

<a id="resource-05274a9790412d31"></a>

### `references/workspaces-and-results.md`

<!-- embedded-resource: {"path":"references/workspaces-and-results.md","encoding":"utf-8","bytes":6505,"sha256":"c864c2a5ff1c953e0374b6e44f162da59710c81edce50168547862d1fe034b7c"} -->
````markdown
# Workspaces and result interpretation

## Match samples before interpreting results

Use explicit FCS files and inspect the workspace's sample groups. Retaining
missing-file metadata is essential: otherwise missing samples may be removed
from group membership during construction and a partial analysis can look
complete. `load_missing_file_data=True` retains workspace metadata for missing
FCS files; it does not supply those files' events.

The following example is exercised with the repository's synthetic FlowJo
fixture. Replace paths, group name, and sample identity for real work:

```python
import flowkit as fk

workspace = fk.Workspace(
    "study.wsp",
    fcs_samples=["data_set_simple_line_100.fcs"],
    load_missing_file_data=True,
    find_fcs_files_from_wsp=False,
)
print(workspace.get_sample_groups())
group = "my_group"
expected = set(workspace.get_sample_ids(group_name=group, loaded_only=False))
loaded = set(workspace.get_sample_ids(group_name=group, loaded_only=True))
if not expected or expected != loaded:
    raise ValueError(f"Empty group or missing FCS samples: {sorted(expected - loaded)}")
workspace.analyze_samples(group_name=group, use_mp=False)
print(workspace.get_analysis_report(group_name=group))
```

FCS `$FIL`, filesystem basename, and workspace sample name can disagree after
renaming/export. Inspect these identities rather than matching by position.
`filename_as_id=True` is useful only when current basenames match the workspace.
When an explicit, reviewed mapping is necessary, construct
`fk.Sample(path, sample_id=workspace_id, use_flowjo_labels=True)` objects and
pass those to `Workspace`. Check uniqueness before building the list.

For an intentionally partial group, use `analyze_samples(sample_id=...)` for
the explicitly selected IDs and report included and missing IDs. The bundled
CLI deliberately requires the complete named group.

## Report paths and denominators

FlowKit 1.3.2 reports individual quadrants with `gate_path` equal to the
owning `QuadrantGate`'s path and puts that gate's name in `quadrant_parent`.
For example, quadrant `High` in `Split` below `Cells` has report path
`("root", "Cells")`, but strategy path `("root", "Cells", "Split")`.
Its percentage denominator is the `Cells` count; `Split` is a collection of
quadrants, not another population. A gate below `High` uses the full parent
path `("root", "Cells", "Split", "High")`.

The CLI adds a full `population_path`, including the population's own name
and any quadrant owner, plus `sample_event_count` and `parent_event_count`.
Use sample ID plus that path to join results. An empty parent gives an
undefined percentage even when the child count is zero: the helper writes a
blank `relative_percent` and `relative_percent_defined=False`. A zero-count
gate under a nonempty parent retains its valid 0% value.

The 1.3.2 membership API cannot disambiguate a repeated quadrant name across
different owning QuadrantGates, even with a path; it raises `ValueError`.
Use unique quadrant names when constructing strategies. For imported
strategies, inspect the report and preserve its owner column; do not silently
rename gates or use the wrong population's mask. The CLI's report export does
not call this membership API and retains both populations correctly.

## FlowJo compatibility

FlowKit supports a subset of FlowJo 10: documented transformations and
polygon, rectangle, ellipse, quadrant, and Boolean gates. Plugins, derived
parameters, specialized models, or other unsupported workspace features may
not reproduce. Review parser warnings and imported gate inventories. Compare
counts, percentages, and overlays against the original FlowJo export on
representative samples, including sample-specific overrides and rare gates.
Record both software versions and any mismatch; importing without an
exception is insufficient.

Prefer the original workspace for reproduction. A single GatingML template
does not encode all custom sample gates. FlowKit's WSP exporter is not a
guaranteed round-trip: in the tested 1.3.2 environment, re-importing a synthetic
compensated `Session.export_wsp` result failed to resolve a `Comp-FL1-A`
channel. Native FlowJo fixture import was tested separately. Validate any
conversion independently before relying on it.

## Fluorescence summaries

Choose mean or median explicitly, retain sample and gate path, and report the
number of events. For a programmatic `Session`, obtain the gate mask, then
apply the intended matrix to the Sample and summarize the desired detector
from `source="comp"`. This keeps compensation separate from display transforms.

For a `Workspace`, `get_gate_events(sample_id, gate_name, gate_path=path,
source="comp")` applies the workspace matrix without display transforms.
If `workspace.get_comp_matrix(sample_id)` is `None`, this silently returns
raw events instead; confirm that this is the intended analysis provenance.
Its default `source=None` uses the workspace's compensation **and transforms**,
so choose the source explicitly for an untransformed intensity summary.
The returned DataFrame has a string `sample_id` column and channel columns
formed by joining PnN and PnS labels. Inspect those labels and select the
intended detector before calculating a numeric summary.

There is an API asymmetry: `Session.get_gate_events(...)` defaults to raw
events unless `matrix` and/or `transform` are supplied. It does not
automatically choose the preprocessing of the gate's dimensions. Therefore,
identical-looking calls on Session and Workspace can summarize different
numbers. Do not compare them until their coordinate systems agree.

Empty gates have no defined mean/median; return missing values with count zero.
Negative compensated values make geometric means inappropriate without a
separately justified method. Across samples, account for panel, instrument,
batch, controls, and calibration before interpreting intensity differences.

## Primary sources

- [Workspace API](https://flowkit.readthedocs.io/en/latest/workspace.html)
- [Session API](https://flowkit.readthedocs.io/en/latest/session.html)
- [GatingResults API](https://flowkit.readthedocs.io/en/latest/gating_results.html)
- [Released report implementation](https://github.com/whitews/FlowKit/blob/1.3.2/src/flowkit/_models/gating_results.py)
- [Released gating and percentage implementation](https://github.com/whitews/FlowKit/blob/1.3.2/src/flowkit/_models/gating_strategy.py)
- [Upstream feature scope](https://github.com/whitews/FlowKit)

````

<a id="resource-7e6aef90ce664d12"></a>

### `scripts/analyze_gates.py`

<!-- embedded-resource: {"path":"scripts/analyze_gates.py","encoding":"utf-8","bytes":8777,"sha256":"b186ca0b7c17bda61471dace814bbb60af001a06f66dacb801fb21f1bbf689f8"} -->
````python
#!/usr/bin/env python3
"""Apply a supplied GatingML strategy or FlowJo workspace to explicit FCS files."""

from __future__ import annotations

import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path


def file_record(path: Path) -> dict:
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    return {"path": str(path.resolve()), "sha256": digest}


def add_denominators(report, event_counts: dict[str, int]):
    """Attach population identities and denominators, including quadrant children."""
    import pandas as pd

    report = report.copy()
    population_paths = []
    counts = {}
    for row in report.itertuples(index=False):
        # FlowKit reports a quadrant at its owning QuadrantGate's path, with
        # that gate stored separately in quadrant_parent. Its children use
        # the full strategy path, so include the owner when building the LUT.
        path = tuple(row.gate_path)
        if pd.notna(row.quadrant_parent):
            path += (row.quadrant_parent,)
        path += (row.gate_name,)
        key = (row.sample_id, path)
        if key in counts:
            raise ValueError(f"Duplicate population in analysis report: {key!r}")
        counts[key] = int(row.count)
        population_paths.append(path)

    parent_counts = []
    for row in report.itertuples(index=False):
        path = tuple(row.gate_path)
        if path == ("root",):
            parent_count = event_counts[row.sample_id]
        else:
            key = (row.sample_id, path)
            if key not in counts:
                raise ValueError(f"Missing parent population in analysis report: {key!r}")
            parent_count = counts[key]
        if not 0 <= row.count <= parent_count <= event_counts[row.sample_id]:
            raise ValueError(f"Inconsistent gate/parent/sample counts for {row.gate_name!r}")
        parent_counts.append(parent_count)

    report["population_path"] = population_paths
    report["sample_event_count"] = report["sample_id"].map(event_counts)
    report["parent_event_count"] = parent_counts
    report["relative_percent_defined"] = report["parent_event_count"] > 0
    # FlowKit 1.3.2 returns zero for ordinary gates below an empty parent and
    # NaN for quadrants. Neither is a defined percentage; CSV writes blank.
    report.loc[~report["relative_percent_defined"], "relative_percent"] = float("nan")
    return report


def analyze(
    *,
    fcs_paths: list[Path],
    definition: Path,
    mode: str,
    output_dir: Path,
    group: str | None = None,
    filename_as_id: bool = False,
) -> dict:
    """Analyze all supplied samples; reject incomplete workspace groups and ID collisions."""
    import flowkit as fk

    if mode not in {"gatingml", "workspace"}:
        raise ValueError("mode must be gatingml or workspace")
    if (mode == "workspace") != (group is not None):
        raise ValueError("A group is required for workspace mode and only valid there")
    if output_dir.exists():
        raise FileExistsError(f"Output directory already exists: {output_dir}")
    if not fcs_paths:
        raise ValueError("Supply at least one FCS file")
    for path in [definition, *fcs_paths]:
        if not path.is_file():
            raise ValueError(f"Expected a local file: {path}")

    # Hash the actual inputs, not paths or metadata supplied by a workspace.
    definition_record = file_record(definition)
    samples = []
    records = []
    seen_ids = set()
    for path in fcs_paths:
        record = file_record(path)
        sample = fk.Sample(
            path,
            filename_as_id=filename_as_id,
            use_flowjo_labels=(mode == "workspace"),
        )
        if sample.id in seen_ids:
            raise ValueError(f"Duplicate sample ID: {sample.id!r}; check FCS $FIL values")
        if sample.event_count == 0:
            raise ValueError(f"Sample has no events: {sample.id!r}")
        seen_ids.add(sample.id)
        samples.append(sample)
        record.update(sample_id=sample.id, event_count=sample.event_count)
        records.append(record)

    if mode == "gatingml":
        strategy = fk.parse_gating_xml(str(definition))
        if not strategy.get_gate_ids():
            raise ValueError("GatingML strategy has no gates")
        analysis = fk.Session(strategy, fcs_samples=samples)
        analysis.analyze_samples(use_mp=False, cache_events=False)
        report = analysis.get_analysis_report()
    else:
        analysis = fk.Workspace(
            str(definition),
            fcs_samples=samples,
            # Retain missing-sample gate metadata so completeness can be checked.
            load_missing_file_data=True,
            find_fcs_files_from_wsp=False,
        )
        expected = set(analysis.get_sample_ids(group_name=group, loaded_only=False))
        if not expected:
            raise ValueError(f"Workspace group is empty: {group!r}")
        if expected != seen_ids:
            raise ValueError(
                "FCS inputs must exactly match the selected workspace group; "
                f"missing IDs={sorted(expected - seen_ids)}, "
                f"unexpected IDs={sorted(seen_ids - expected)}"
            )
        for sample_id in sorted(expected):
            if not analysis.get_gate_ids(sample_id):
                raise ValueError(f"Workspace sample has no gates: {sample_id!r}")
        analysis.analyze_samples(group_name=group, use_mp=False, cache_events=False)
        report = analysis.get_analysis_report(group_name=group)

    if report.empty or set(report["sample_id"]) != seen_ids:
        raise ValueError("Analysis did not produce gate results for every input sample")
    report = add_denominators(report, {sample.id: sample.event_count for sample in samples})
    # Preserve path components without inventing an additional separator.
    for column in ("gate_path", "population_path"):
        report[column] = report[column].map(lambda path: json.dumps(list(path)))
    manifest = {
        "mode": mode,
        "group": group,
        "filename_as_id": filename_as_id,
        "definition": definition_record,
        "samples": records,
        "versions": {
            package: version(package)
            for package in ("flowkit", "flowio", "flowutils", "numpy", "pandas")
        },
        "report": "gate_report.csv",
        "percentages": {
            "absolute_percent": "100 * gate count / total sample events",
            "relative_percent": "100 * gate count / parent population count",
            "empty_parent": "relative_percent is blank; relative_percent_defined is false",
        },
        "population_identity": "sample_id plus population_path (JSON array including gate name and quadrant owner)",
        "event_processing": "FlowKit FCS preprocessing; compensation and transforms from gate definitions",
        "use_mp": False,
    }
    output_dir.mkdir(parents=True, exist_ok=False)
    report.to_csv(output_dir / "gate_report.csv", index=False)
    (output_dir / "provenance.json").write_text(
        json.dumps(manifest, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    definitions = parser.add_mutually_exclusive_group(required=True)
    definitions.add_argument("--gatingml", type=Path, help="GatingML 2.0 XML strategy")
    definitions.add_argument("--workspace", type=Path, help="FlowJo 10 .wsp file")
    parser.add_argument("--fcs", nargs="+", type=Path, required=True, help="Explicit local FCS files")
    parser.add_argument("--group", help="Workspace group; all its FCS files must be supplied")
    parser.add_argument("--output-dir", type=Path, required=True, help="New results directory")
    parser.add_argument(
        "--filename-as-id", action="store_true",
        help="Use current file basenames instead of FCS $FIL metadata for sample IDs",
    )
    args = parser.parse_args(argv)
    if bool(args.workspace) != (args.group is not None):
        parser.error("--workspace requires --group; --group is not valid with --gatingml")
    try:
        manifest = analyze(
            fcs_paths=args.fcs,
            definition=args.workspace or args.gatingml,
            mode="workspace" if args.workspace else "gatingml",
            output_dir=args.output_dir,
            group=args.group,
            filename_as_id=args.filename_as_id,
        )
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(2, f"Analysis failed: {exc}\n")
    print(f"Analyzed {len(manifest['samples'])} samples: {args.output_dir / 'gate_report.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````
