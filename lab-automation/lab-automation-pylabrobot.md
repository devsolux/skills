---
name: lab-automation-pylabrobot
description: "Develops and reviews PyLabRobot lab-automation resources, liquid-handling plans, offline simulations, and supported-device integrations. Supports PyLabRobot protocols and API questions; keep physical execution behind an explicit operator safety gate."
relations: "lab-automation-opentrons-integration, lab-automation-protocolsio-integration"
metadata:
  category: "lab-automation"
  display-name: "PyLabRobot"
  source-file: "lab-automation/lab-automation-pylabrobot.md"
  updated: "2026-10-20"
  color: "#BE123C"
  vibe: "Develops and reviews PyLabRobot lab-automation resources, liquid-handling plans, offline simulations, and supported-device integrations."
---

# PyLabRobot

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize lab-automation-pylabrobot --output /tmp/lab-automation-pylabrobot-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Use PyLabRobot's hardware-agnostic frontends, resource tree, trackers, and
device-specific backends to develop laboratory automation. Default to local
manifest validation, bookkeeping, and the software-only chatterbox backend.

## Verified snapshot

- PyPI stable: **`PyLabRobot==0.2.2`**, released **2026-07-30**.
- Upstream requirement: **Python >=3.9**; runtime checks here used **Python 3.13**.
- Hosted `/stable/` pages mix 0.2.1 API pages with development documentation.
  GitHub has no `v0.2.2` tag and its changelog has no 0.2.2 section. Use the
  released wheel/source distribution for the tested contract, not the URL label.
- Released liquid-handler backends include `STARBackend`, `VantageBackend`,
  `EVOBackend`, `OpentronsOT2Backend`, and the software-only
  `LiquidHandlerChatterboxBackend`.
- MicroSpin and `Plate.stacking_z_height` **are present in 0.2.2**, despite
  being listed under `Unreleased` in the current changelog. Newer development
  APIs, including the `track=` Hamilton deck keyword, are not this release.
- See the [release and transport review](#resource-00e67b048597c58b) for source
  hashes, tested behavior, and the known OT-2 cancellation mismatch.

## Non-negotiable hardware boundary

Never connect to, initialize, home, move, heat, shake, spin, pump, open/close,
or otherwise command physical equipment automatically. Do not turn a simulation
plan into a live backend merely by changing an environment variable, config
value, or import.

Before any separately authorized live run, require a trained human to:

1. Explicitly confirm the exact backend, device identity, firmware, transport,
   deck, and protocol revision.
2. Reconcile the physical deck against the resource tree, including carriers,
   adapters, lids, plates, tip racks, waste, labware orientation, barcodes, and
   every occupied coordinate.
3. Verify calibration, teaching, motion envelopes, collision risks, gripper or
   channel clearances, and all aspiration/dispense coordinates.
4. Review source identity and actual fill volume, dead volume, destination
   capacity, tip type/capacity/filter compatibility, channel mapping, units,
   heights, rates, liquid class, blowout/mixing, and contamination boundaries.
5. Confirm guards, doors, waste capacity, containment, emergency stop readiness,
   PPE, biosafety/chemical controls, and a safe abort/recovery procedure.
6. Approve a slow dry run or nonhazardous commissioning run when anything is
   new or changed.

Tracker state is **bookkeeping**, not sensing. It cannot prove that liquid or a
tip is physically present. After a backend error, tracker rollback describes
software state; it does not reverse a physical aspiration, dispense, or tip
movement that partly completed. Preserve the error/channel details and have the
operator reconcile tips and source/destination volumes before resuming. Do not
blindly retry the failed operation from the pre-error plan. The
[0.2.2 liquid-handler implementation](https://pypi.org/project/PyLabRobot/0.2.2/#files)
commits or rolls back trackers according to reported operation success. The Visualizer renders resource/tracker events; it
does not model physics. Chatterbox prints planned operations; it does not prove
calibration, reachability, collision freedom, liquid behavior, or device state.

## Required intake

Do not guess any of these:

- Exact device model, installed options, firmware, computer/OS, and transport.
- Stable PyLabRobot version and required extras.
- Deck/deck origin, carriers, adapters, resource definitions, dimensions,
  coordinates, orientations, and motion clearances.
- Plate/tube/reservoir capacities and dead volumes; initial physical volumes.
- Tip model, filter, fitting, capacity, rack state, channel count, and channel
  mapping.
- Transfer units (`uL`, `mm`, `uL/s`, `s`), heights, rates, mixing, air gaps,
  blowout, liquid properties, and validated vendor liquid class.
- Contamination policy, controls, waste handling, operator interventions,
  acceptance criteria, and recovery procedure.

If information is missing, produce an assumptions/blockers list and an offline
draft only.

## Reproducible install

For offline API inspection and chatterbox simulation:

```bash
uv venv --python 3.13 .venv-pylabrobot
uv pip install --python .venv-pylabrobot/bin/python "PyLabRobot==0.2.2"
```

On Windows, use `.venv-pylabrobot\Scripts\python.exe`. Do not install hardware
extras until the user names the device and explicitly approves its transport
dependencies. Then inspect the matching release source and device page before considering a
pin such as `"PyLabRobot[serial]==0.2.2"` or `"PyLabRobot[usb]==0.2.2"`.

## Offline-first workflow

Run from the repository root. Every bundled CLI uses strict, bounded UTF-8
JSON/CSV, local non-symlink paths, fixed allowlists, and JSON output. None can
select a live backend.

```bash
python3 scripts/validate_manifest.py \
  --input tests/pylabrobot/fixtures/protocol_manifest.json

python3 scripts/check_deck_geometry.py \
  --input tests/pylabrobot/fixtures/protocol_manifest.json

python3 scripts/plan_transfers.py \
  --manifest tests/pylabrobot/fixtures/protocol_manifest.json \
  --transfers tests/pylabrobot/fixtures/transfers.csv

python3 scripts/generate_simulation_plan.py \
  --manifest tests/pylabrobot/fixtures/protocol_manifest.json \
  --transfers tests/pylabrobot/fixtures/transfers.csv

python3 scripts/inspect_backends.py \
  --expected-version 0.2.2 --strict
```

The geometry checker uses conservative static axis-aligned boxes; it is not a
motion planner. The transfer planner requires one new tip per row and checks
explicit source and destination starting volumes, dead volume, tip capacity, wells, channels, heights, rates,
units, and allowlists. Review
`assets/protocol-manifest.schema.json` and the synthetic fixtures before making
a project-specific manifest.

## Verified software-only example

The exact backend below is software-only. Do not substitute a hardware backend.
This example uses notebook top-level `await`; in a script, wrap it in
`async def main()` and call `asyncio.run(main())`. The round trip returns an
empty simulated tip to its original spot; production tip disposal follows the
reviewed contamination policy, and the planner uses a new tip for every row.

```python
from pylabrobot.liquid_handling import LiquidHandler
from pylabrobot.liquid_handling.backends import LiquidHandlerChatterboxBackend
from pylabrobot.resources import (
    cor_96_wellplate_360uL_Fb,
    PLT_CAR_L5AC_A00,
    TIP_CAR_480_A00,
    hamilton_96_tiprack_1000uL_filter,
    set_tip_tracking,
    set_volume_tracking,
)
from pylabrobot.resources.hamilton import STARLetDeck

set_tip_tracking(True)
set_volume_tracking(True)

deck = STARLetDeck()
tip_carrier = TIP_CAR_480_A00(name="tip_carrier")
tips = hamilton_96_tiprack_1000uL_filter(name="tips")
tip_carrier[0] = tips
plate_carrier = PLT_CAR_L5AC_A00(name="plate_carrier")
source = cor_96_wellplate_360uL_Fb(name="source")
destination = cor_96_wellplate_360uL_Fb(name="destination")
plate_carrier[0] = source
plate_carrier[1] = destination
deck.assign_child_resource(tip_carrier, rails=3)
deck.assign_child_resource(plate_carrier, rails=15)
source.get_well("A1").tracker.set_volume(100.0)  # planned state, not sensing
destination.get_well("A1").tracker.set_volume(0.0)  # explicitly empty fixture

lh = LiquidHandler(backend=LiquidHandlerChatterboxBackend(), deck=deck)
await lh.setup()  # safe here only because the backend above is software-only
try:
    await lh.pick_up_tips(tips["A1"])
    await lh.aspirate(source["A1"], vols=[10.0])
    await lh.dispense(destination["A1"], vols=[10.0])
    await lh.return_tips()
finally:
    await lh.stop()
```

## API rules that prevent stale code

- Current names are `STARBackend`, `VantageBackend`, `EVOBackend`, and
  `OpentronsOT2Backend`; do not use stale `STAR`, `TecanBackend`,
  `OpentronsBackend`, or `ChatterboxBackend` imports.
- Use `LiquidHandlerChatterboxBackend` for generic offline liquid-handler
  testing. `ChatterBoxBackend` is a separate legacy-named export; do not
  conflate the two.
- `Visualizer(resource=...)` is valid, followed by `await vis.setup()` and
  `await vis.stop()`; it starts localhost HTTP/WebSocket servers and may open a
  browser.
- There is no generic `from pylabrobot.liquid_handling import LiquidClass` in
  0.2.2. Stable liquid classes are vendor-specific, for example
  `pylabrobot.liquid_handling.liquid_classes.hamilton.HamiltonLiquidClass`.
- Machine frontends support `async with` after construction; it calls `setup()`
  and `stop()`. Use it only with the literal software backend for offline tests.
  Cleanup runs after successful entry; a failed setup may need backend-specific
  recovery and does not prove a physical instrument is safe.
- Most frontend methods are async. Backend kwargs and capabilities are
  vendor/model specific; a shared frontend does not imply identical behavior.

## References

- [Liquid handling](#resource-1cf92c662a18fb55) — operations, tips, tracking,
  liquid classes, units, and validation.
- [Resources](#resource-1ce74f0bb24d3ead) — decks, coordinates, plates, tip racks,
  collisions, state, and serialization.
- [Hardware backends](#resource-bed5bf5d2fb95645) — verified names,
  support levels, capabilities, and live-run gate.
- [Analytical equipment](#resource-d37615beb3976cc1) — plate readers
  and scales.
- [Material handling](#resource-2c1247593328e9fa) — pumps, heaters,
  shakers, temperature control, storage, and centrifuges.
- [Visualization](#resource-00df5cf15abd2f31) — chatterbox, Visualizer,
  localhost services, and simulation limits.

## Dated upstream sources

Reviewed **2026-10-01** against [PyPI 0.2.2 release files](https://pypi.org/project/PyLabRobot/0.2.2/#files),
[current documentation](https://docs.pylabrobot.org/stable/), and the
[official repository](https://github.com/PyLabRobot/pylabrobot).
The [review ledger](#resource-00e67b048597c58b) identifies documentation drift and
separates native software tests from source inspection and physical validation.


## Runtime notes

### Environment and dependencies

Verified against PyLabRobot 0.2.2 on Python 3.9+. Bundled planning CLIs require only Python 3.11+ and make no serial, USB, or network connections. Physical devices need model-specific extras, configuration, calibration, and trained operator approval.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "pylabrobot-version": "0.2.2"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/protocol-manifest.schema.json`](#resource-77d8ab9d255acc68)
- [`references/analytical-equipment.md`](#resource-d37615beb3976cc1)
- [`references/hardware-backends.md`](#resource-bed5bf5d2fb95645)
- [`references/liquid-handling.md`](#resource-1cf92c662a18fb55)
- [`references/material-handling.md`](#resource-2c1247593328e9fa)
- [`references/resources.md`](#resource-1ce74f0bb24d3ead)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/visualization.md`](#resource-00df5cf15abd2f31)
- [`scripts/__init__.py`](#resource-64edd7fc2be5076d)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/check_deck_geometry.py`](#resource-7416b5f352e8736e)
- [`scripts/generate_simulation_plan.py`](#resource-325fdf77383a0427)
- [`scripts/inspect_backends.py`](#resource-83c70cc82f7c4b35)
- [`scripts/plan_transfers.py`](#resource-184583a8df47ae53)
- [`scripts/validate_manifest.py`](#resource-690a7dc3e8440b6c)

<a id="resource-77d8ab9d255acc68"></a>

### `assets/protocol-manifest.schema.json`

<!-- embedded-resource: {"path":"assets/protocol-manifest.schema.json","encoding":"utf-8","bytes":8070,"sha256":"ba9d2a52b5e5eb76b1e0ae88b30c6a16e89b22fd0b9b6019d90f09640b16ec17"} -->
````json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:pylabrobot-skill:protocol-manifest:1.0",
  "title": "Offline PyLabRobot protocol manifest",
  "description": "Documentation schema for the dependency-free validator. The bundled Python validator additionally enforces numeric bounds, unique names, well bounds, allowlists, and safety invariants without fetching this URI or any remote reference.",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "schema_version",
    "protocol_id",
    "mode",
    "units",
    "deck",
    "resources",
    "constraints"
  ],
  "properties": {
    "schema_version": {
      "const": "1.0"
    },
    "protocol_id": {
      "$ref": "#/$defs/name"
    },
    "mode": {
      "const": "offline"
    },
    "units": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "volume",
        "length",
        "rate",
        "time"
      ],
      "properties": {
        "volume": {
          "const": "uL"
        },
        "length": {
          "const": "mm"
        },
        "rate": {
          "const": "uL/s"
        },
        "time": {
          "const": "s"
        }
      }
    },
    "deck": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "name",
        "size_mm"
      ],
      "properties": {
        "name": {
          "$ref": "#/$defs/name"
        },
        "size_mm": {
          "$ref": "#/$defs/positive_xyz"
        }
      }
    },
    "resources": {
      "type": "array",
      "minItems": 1,
      "maxItems": 256,
      "items": {
        "oneOf": [
          {
            "$ref": "#/$defs/liquid_resource"
          },
          {
            "$ref": "#/$defs/tip_rack"
          },
          {
            "$ref": "#/$defs/waste"
          }
        ]
      }
    },
    "constraints": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "allowed_liquid_classes",
        "allowed_tip_types",
        "channels",
        "requires_human_confirmation",
        "max_transfer_uL",
        "max_rate_uL_s"
      ],
      "properties": {
        "allowed_liquid_classes": {
          "$ref": "#/$defs/name_list"
        },
        "allowed_tip_types": {
          "$ref": "#/$defs/name_list"
        },
        "channels": {
          "type": "integer",
          "minimum": 1,
          "maximum": 96
        },
        "requires_human_confirmation": {
          "const": true
        },
        "max_transfer_uL": {
          "$ref": "#/$defs/positive_volume"
        },
        "max_rate_uL_s": {
          "type": "number",
          "exclusiveMinimum": 0,
          "maximum": 10000
        }
      }
    }
  },
  "$defs": {
    "name": {
      "type": "string",
      "pattern": "^[A-Za-z][A-Za-z0-9_-]{0,63}$"
    },
    "well": {
      "type": "string",
      "pattern": "^[A-Z]{1,2}[1-9][0-9]{0,2}$"
    },
    "positive_volume": {
      "type": "number",
      "exclusiveMinimum": 0,
      "maximum": 1000000
    },
    "name_list": {
      "type": "array",
      "minItems": 1,
      "maxItems": 256,
      "uniqueItems": true,
      "items": {
        "$ref": "#/$defs/name"
      }
    },
    "location_xyz": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "x",
        "y",
        "z"
      ],
      "properties": {
        "x": {
          "type": "number",
          "minimum": 0,
          "maximum": 5000
        },
        "y": {
          "type": "number",
          "minimum": 0,
          "maximum": 5000
        },
        "z": {
          "type": "number",
          "minimum": 0,
          "maximum": 5000
        }
      }
    },
    "positive_xyz": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "x",
        "y",
        "z"
      ],
      "properties": {
        "x": {
          "type": "number",
          "exclusiveMinimum": 0,
          "maximum": 5000
        },
        "y": {
          "type": "number",
          "exclusiveMinimum": 0,
          "maximum": 5000
        },
        "z": {
          "type": "number",
          "exclusiveMinimum": 0,
          "maximum": 5000
        }
      }
    },
    "liquid_grid": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "rows",
        "columns",
        "well_capacity_uL",
        "dead_volume_uL",
        "well_depth_mm"
      ],
      "properties": {
        "rows": {
          "type": "integer",
          "minimum": 1,
          "maximum": 384
        },
        "columns": {
          "type": "integer",
          "minimum": 1,
          "maximum": 384
        },
        "well_capacity_uL": {
          "$ref": "#/$defs/positive_volume"
        },
        "dead_volume_uL": {
          "type": "number",
          "minimum": 0,
          "maximum": 1000000
        },
        "well_depth_mm": {
          "type": "number",
          "exclusiveMinimum": 0,
          "maximum": 5000
        }
      }
    },
    "tip_grid": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "rows",
        "columns",
        "tip_capacity_uL"
      ],
      "properties": {
        "rows": {
          "type": "integer",
          "minimum": 1,
          "maximum": 384
        },
        "columns": {
          "type": "integer",
          "minimum": 1,
          "maximum": 384
        },
        "tip_capacity_uL": {
          "$ref": "#/$defs/positive_volume"
        }
      }
    },
    "liquid_resource": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "name",
        "kind",
        "location_mm",
        "size_mm",
        "grid",
        "initial_volumes_uL"
      ],
      "properties": {
        "name": {
          "$ref": "#/$defs/name"
        },
        "kind": {
          "enum": [
            "plate",
            "reservoir",
            "tube_rack"
          ]
        },
        "location_mm": {
          "$ref": "#/$defs/location_xyz"
        },
        "size_mm": {
          "$ref": "#/$defs/positive_xyz"
        },
        "grid": {
          "$ref": "#/$defs/liquid_grid"
        },
        "initial_volumes_uL": {
          "type": "object",
          "propertyNames": {
            "$ref": "#/$defs/well"
          },
          "additionalProperties": {
            "type": "number",
            "minimum": 0,
            "maximum": 1000000
          },
          "description": "Declared initial volumes, including explicit zero for every empty destination. The planner rejects any source or destination well absent from this map."
        }
      }
    },
    "tip_rack": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "name",
        "kind",
        "location_mm",
        "size_mm",
        "grid",
        "tip_type",
        "tips_available"
      ],
      "properties": {
        "name": {
          "$ref": "#/$defs/name"
        },
        "kind": {
          "const": "tip_rack"
        },
        "location_mm": {
          "$ref": "#/$defs/location_xyz"
        },
        "size_mm": {
          "$ref": "#/$defs/positive_xyz"
        },
        "grid": {
          "$ref": "#/$defs/tip_grid"
        },
        "tip_type": {
          "$ref": "#/$defs/name"
        },
        "tips_available": {
          "type": "array",
          "minItems": 1,
          "uniqueItems": true,
          "items": {
            "$ref": "#/$defs/well"
          }
        }
      }
    },
    "waste": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "name",
        "kind",
        "location_mm",
        "size_mm"
      ],
      "properties": {
        "name": {
          "$ref": "#/$defs/name"
        },
        "kind": {
          "const": "waste"
        },
        "location_mm": {
          "$ref": "#/$defs/location_xyz"
        },
        "size_mm": {
          "$ref": "#/$defs/positive_xyz"
        }
      }
    }
  }
}

````

<a id="resource-d37615beb3976cc1"></a>

### `references/analytical-equipment.md`

<!-- embedded-resource: {"path":"references/analytical-equipment.md","encoding":"utf-8","bytes":7483,"sha256":"81fed2dfcafde79a8d5c319c1a8ecc4d47130dadee3f1c0f8ec0c1900b53b5e0"} -->
````markdown
# Analytical equipment

Verified against **PyLabRobot 0.2.2** on **2026-10-01**. This reference describes
APIs without connecting to or commanding instruments.

## Plate-reader frontend

Stable imports include:

```python
from pylabrobot.plate_reading import (
    CLARIOstarBackend,
    Cytation5Backend,
    PlateReader,
    PlateReaderChatterboxBackend,
)
```

`PlateReader` is a resource and requires dimensions plus a backend:

```text
PlateReader(name, size_x, size_y, size_z, backend, rotation=None,
            category="plate_reader", model=None,
            child_location=Coordinate(...), preferred_pickup_location=None)
```

Do not copy the stale constructor
`PlateReader(name="CLARIOstar", backend=CLARIOstarBackend())`; the stable
frontend requires `size_x`, `size_y`, and `size_z`.

Verified frontend methods include:

```text
open(**backend_kwargs)
close(**backend_kwargs)
read_absorbance(wavelength, wells=None, use_new_return_type=False,
                **backend_kwargs)
read_fluorescence(excitation_wavelength, emission_wavelength, focal_height,
                  wells=None, use_new_return_type=False, **backend_kwargs)
read_luminescence(focal_height, wells=None, use_new_return_type=False,
                  **backend_kwargs)
```

In 0.2.2 `use_new_return_type=False` returns the first measurement's nested
`data` matrix, despite the annotated `List[Dict]` return type. Set
`use_new_return_type=True` to retain measurement dictionaries, timestamps,
wavelengths and temperature. Chatterbox returns synthetic zero measurements,
`None` for unselected wells and a `NaN` temperature; strict JSON exporters must
represent missing temperature explicitly. An empty `wells=[]` means all wells
because the frontend uses `wells or plate.get_all_items()`.

Record exact arguments, plate/well mapping, settings, raw response, and package
version. Wavelengths are nm and focal height is mm. The legacy default discards
additional measurement records; do not use it for kinetics or multi-read data.

`PlateReader` does not expose a universal `set_temperature` method in the
verified 0.2.2 frontend. Temperature, shaking, injectors, kinetics, pathlength,
read mode, and optics are backend/model-specific; do not infer them from another
reader.

## Offline interface checks

`PlateReaderChatterboxBackend` is available for software-only frontend testing.
It can exercise method calls and resource state without an instrument, but it
does not simulate optics, plate seating, thermal behavior, gain, focus,
measurement noise, or assay chemistry.

For import and method-presence checks without backend construction:

```bash
python3 scripts/inspect_backends.py \
  --expected-version 0.2.2 --strict
```

The inspector does not call `setup()` and makes no transport connection.

## Released plate-reader inventory

The 0.2.2 module exports `CLARIOstarBackend`, `Cytation5Backend`,
`SynergyH1Backend`, Byonoy and SpectraMax drivers, plus
`ExperimentalTecanInfinite200ProBackend` and `ExperimentalSparkBackend`.
The `Experimental` names remain significant. Verify the exact import and
required serial/FTDI/USB/SiLA/microscopy extra without constructing a device.

The current hosted machine table describes development drivers, including
Cytation 1 microscopy and Cytation 5 multi-mode reading. Its model labels do
not establish matching modalities or firmware compatibility for every 0.2.2
backend. Avoid copying the old blanket Cytation 1 absorbance/fluorescence/
luminescence claim; check the exact model, optics, plate and implementation.

## Plate-reader live-run checklist

Before a separately authorized connection or read:

1. Confirm instrument model, serial/device ID, firmware, approved transport,
   exclusive control, and current calibration/QC.
2. Confirm plate manufacturer/catalog, format, material, bottom, lid/seal,
   orientation, barcode, and correct seating.
3. Confirm read mode and units: wavelength(s), focal height, gain, flashes,
   integration, shaking, temperature, kinetics, injectors, well selection, and
   read direction as applicable.
4. Check tray/door state and robot/manual transfer path; prevent closing on an
   obstruction or moving a plate while a device is active.
5. Include blanks, standards, controls, expected ranges, saturation rules, and
   acceptance criteria.
6. Save raw data and complete settings before derived analysis.

Opening/closing a tray is physical motion. Never call it merely to test
connectivity.

## Scales

Stable frontend:

```python
from pylabrobot.scales import Scale
```

Verified methods are:

```text
read_weight(**backend_kwargs) -> float
tare(**backend_kwargs)
zero(**backend_kwargs)
```

`get_weight()` is a deprecated alias. `read_weight()` reports grams; stability
and timeout semantics depend on the selected backend. The scale constructor
requires a name, dimensions, and backend.

The released package provides the model-specific backend:

```python
from pylabrobot.scales import MettlerToledoWXS205SDUBackend
```

The old `pylabrobot.scales.mettler_toledo` module is absent in 0.2.2.
`MettlerToledoWXS205SDU` is a deprecated class that raises on construction; use
the `Backend`-suffixed class. Do not instantiate it or call `setup()` during planning. The current inventory distinguishes models and suffixes; its Full entry is
WXS205SDU/15, not a claim about every WXS205 variant.

Before live weighing, verify:

- model, port, units, resolution, range, calibration, leveling, warm-up, and
  environmental limits;
- tare container, stability/status flags, vibration, drafts, static, and
  evaporation;
- whether returned values are stable/net/gross and how errors are represented;
- physical placement/removal route and collision clearance.

Mass is not automatically volume. Converting grams to microlitres requires a
validated density at the relevant temperature and uncertainty propagation. Do
not assume water density equals exactly `1 g/mL`.

## Coordinating liquid handlers and analytical devices

Treat each device as a separate state machine:

- never overlap motion unless the workcell has an approved interlock and
  scheduler;
- transfer ownership of a plate explicitly between deck, arm, reader, scale,
  and operator;
- verify doors/trays/buckets are in the required state;
- use unique plate IDs and record handoff timestamps;
- stop safely on partial failure; do not blindly retry a measurement or move;
- distinguish software resource assignment from physical plate location.

An async Python call does not create a physical safety interlock.

## Data integrity

For every measurement, retain:

- protocol and manifest revisions;
- PyLabRobot/backend version and instrument identity/firmware;
- plate/barcode and well map;
- complete acquisition settings and units;
- calibration/QC status, blanks/controls, timestamps, and error/status fields;
- unmodified raw output plus checksums;
- transformation code/version and rejected/out-of-range values.

Validate dimensions and well labels before joining measurement data to sample
metadata.

## Sources

Reviewed **2026-10-01**: [0.2.2 released source files](https://pypi.org/project/PyLabRobot/0.2.2/#files)
(`plate_reading/plate_reader.py`, `plate_reading/chatterbox.py`, `scales/scale.py`),
[current machine inventory](https://docs.pylabrobot.org/stable/user_guide/machines.html),
and [release review](review.md). Native chatterbox tests cover selected-well
masking and both return contracts; no reader, microscope or scale was connected.

````

<a id="resource-bed5bf5d2fb95645"></a>

### `references/hardware-backends.md`

<!-- embedded-resource: {"path":"references/hardware-backends.md","encoding":"utf-8","bytes":7644,"sha256":"941017fa621157fed9b0bc4eaae38c4d7c8a82f15122303f6d26fcd36d4eca14"} -->
````markdown
# Hardware backends and supported robots

Verified against **PyLabRobot 0.2.2** on **2026-10-01**. Released exports were inspected without constructing hardware backends. Hosted
`/stable/` support tables now describe development APIs; see [review](review.md).

## Architecture

PyLabRobot separates:

- a frontend such as `LiquidHandler`, which validates and records standard
  operations;
- a backend, which translates those operations for one device family;
- a resource/deck tree, which supplies geometry and state.

A common frontend does not guarantee identical channels, tools, operations,
parameters, calibration, error semantics, timing, or firmware support.
Backend-specific kwargs must be reviewed against the exact release implementation and model page.

## Verified stable liquid-handler names

```python
from pylabrobot.liquid_handling import LiquidHandler
from pylabrobot.liquid_handling.backends import (
    EVOBackend,
    LiquidHandlerChatterboxBackend,
    OpentronsOT2Backend,
    STARBackend,
    VantageBackend,
)
```

Do not use stale names from older skill text:

- `STAR` is not the stable high-level backend name; use `STARBackend`.
- `TecanBackend` is not the 0.2.2 EVO backend; use `EVOBackend`.
- `OpentronsBackend` is stale; use `OpentronsOT2Backend`.
- `ChatterboxBackend` has incorrect naming/capitalization for the recommended
  generic liquid-handler testing backend; use
  `LiquidHandlerChatterboxBackend`.
- `ChatterBoxBackend` (capital `B`) is a separate exported legacy-named class.
  Avoid it when the stable docs specifically call for
  `LiquidHandlerChatterboxBackend`.

## Released exports and current support listings

The 0.2.2 wheel exposes STAR, Vantage, EVO and OT-2 backends listed above.
The current hosted machine table labels STAR **Full**, Vantage **Mostly**,
EVO **Basic**, OT-2 **Mostly**, Nimbus **Mostly**, and Prep **WIP**. These are
upstream development-support assessments, not validation of the 0.2.2 wheel,
firmware, attachments, or a protocol. Nimbus/Prep entries do not establish a
portable released backend import. Read the exact device source before using it.

The hosted table also distinguishes v0 and v1 drivers; these labels are not
PyLabRobot release numbers. Never infer a released capability from that table
alone or from inherited method presence.

## Offline backend

```python
from pylabrobot.liquid_handling import LiquidHandler
from pylabrobot.liquid_handling.backends import LiquidHandlerChatterboxBackend
from pylabrobot.resources.hamilton import STARLetDeck

lh = LiquidHandler(
    backend=LiquidHandlerChatterboxBackend(num_channels=8),
    deck=STARLetDeck(),
)
await lh.setup()
try:
    # Build resources and exercise planned operations only.
    ...
finally:
    await lh.stop()
```

This backend prints operations and updates software state. It does not connect
to a robot and does not model robot physics. Keep the backend construction
literal; never choose a live class from a string, plugin, environment variable,
or untrusted config.

## Capability/version inspection without connection

```bash
python3 scripts/inspect_backends.py \
  --expected-version 0.2.2 --strict
```

The inspector:

- imports a fixed allowlist of stable classes only after argument parsing;
- reads installed distribution metadata;
- inspects class signatures/method presence;
- creates zero backend instances;
- never calls `setup()`;
- performs no serial, USB, HID, FTDI, Modbus, or network operation.

Method presence is not proof that a model implements the operation; some
backends deliberately raise `NotImplementedError`.

## Extras and transports

Base `PyLabRobot==0.2.2` keeps hardware dependencies optional. The release metadata lists extras including:

- `serial`
- `usb`
- `ftdi`
- `hid`
- `modbus`
- `opentrons`
- `sila`
- `microscopy`
- `pico`
- `all`

Install only the exact reviewed extra for a named device and keep the top-level
pin:

```bash
# Example form only; do not run until the device and transport are approved.
uv pip install "PyLabRobot[serial]==0.2.2"
```

`all` intentionally does not include microscopy in stable 0.2.2 because of its
separate NumPy/SDK constraints. Optional transport packages can enumerate or
communicate with devices; installation does not authorize their use.

## Live-run gate

Do not instantiate a live backend or call `setup()` until a trained operator has
explicitly confirmed:

1. Backend class, exact robot model/serial number, firmware, options, and
   transport.
2. Vendor/organization permission, warranty implications, maintenance state,
   access controls, and exclusive control of the device.
3. Deck definition, carriers/adapters, resources, coordinates, orientation,
   clearances, and collision/motion review.
4. Calibration, teaching, tip/head compatibility, channel mapping, units,
   heights, rates, liquid classes, and all backend kwargs.
5. Source/dead/destination volumes, physical liquid identity, tip state,
   contamination policy, waste, lids/seals, tubing/cables, and operator steps.
6. Guards/doors, emergency stop readiness, PPE, containment, dry-run plan,
   abort path, and recovery/resume rules.

Never make a live run conditional only on `USE_HARDWARE=true`, a CLI flag, or an
IP/serial value. Confirmation must be tied to the reviewed protocol and current
physical setup.

## Backend-specific cautions

### Hamilton STAR/Vantage

These are direct firmware drivers. Upstream states that PyLabRobot is not
endorsed or supported by robot manufacturers and that firmware-driver use may
affect warranty. Review USB permissions, device selection, cover/arm/head
configuration, firmware ranges, liquid-level detection, channels, CO-RE tips,
and all device-specific errors.

### Tecan EVO

The current hosted EVO support label remains **Basic**. Use `EVOBackend`; verify which LiHa/RoMa
commands, arms, tips, carriers, and firmware paths are implemented. Never infer
Hamilton behavior or liquid classes.

### Opentrons OT-2

`OpentronsOT2Backend(host, port=31950)` uses the optional pinned
`opentrons-http-api-client==0.2.1`. Its `setup(skip_home=False)` creates an HTTP
run and homes by default; `skip_home=True` still creates a run and queries the
robot. Neither is an offline connectivity check. Current 0.2.2 `stop()` tries
cancellation paths not in the current official HTTP specification and swallows
failures. **Do not treat successful cleanup as confirmation that a robot stopped.**
The [transport review](review.md) records exact paths and the supported API
contract. No robot HTTP request was made during this review.

## Stable versus development

The tested pin is 0.2.2. No `v0.2.2` GitHub tag was listed at review time,
and the changelog did not have a 0.2.2 section. MicroSpin and plate stacking
metadata are in the released wheel despite remaining under `Unreleased` in
the changelog. Prefer the PyPI source artifact plus executable checks.

When considering a later release:

1. Confirm it exists on PyPI and is not a prerelease.
2. Compare `Requires-Python`, extras, tag, changelog, and source.
3. Run import/signature and software-only tests in an isolated environment.
4. Revalidate each target model/firmware and repeat commissioning.

## Sources

Reviewed **2026-10-01**: [PyPI release files and extras](https://pypi.org/project/PyLabRobot/0.2.2/#files),
[current supported machines](https://docs.pylabrobot.org/stable/user_guide/machines.html),
[official Opentrons HTTP specification](https://docs.opentrons.com/http/api_reference.html),
and the [release/transport evidence ledger](review.md). Support listings and
physical firmware compatibility were not tested on instruments.

````

<a id="resource-1cf92c662a18fb55"></a>

### `references/liquid-handling.md`

<!-- embedded-resource: {"path":"references/liquid-handling.md","encoding":"utf-8","bytes":8878,"sha256":"ff768f3c947fb58a03281d3568efa6e546384c7c33414cb17beb06476a87f4d9"} -->
````markdown
# Liquid handling

Verified against **PyLabRobot 0.2.2** on **2026-10-01**. Examples in this
reference are planning or chatterbox-only. They are not authorization to connect
to a robot.

## Stable frontend and backend

```python
from pylabrobot.liquid_handling import LiquidHandler
from pylabrobot.liquid_handling.backends import LiquidHandlerChatterboxBackend
from pylabrobot.resources.hamilton import STARLetDeck

lh = LiquidHandler(
    backend=LiquidHandlerChatterboxBackend(num_channels=8),
    deck=STARLetDeck(),
)
await lh.setup()  # prints operations; no hardware transport
```

For 0.2.2, the important frontend signatures are:

```text
pick_up_tips(tip_spots, use_channels=None, offsets=None, **backend_kwargs)
drop_tips(tip_spots, use_channels=None, offsets=None,
          allow_nonzero_volume=False, **backend_kwargs)
return_tips(use_channels=None, allow_nonzero_volume=False, offsets=None,
            **backend_kwargs)
aspirate(resources, vols, use_channels=None, flow_rates=None, offsets=None,
         liquid_height=None, blow_out_air_volume=None, spread="wide",
         mix=None, **backend_kwargs)
dispense(resources, vols, use_channels=None, flow_rates=None, offsets=None,
         liquid_height=None, blow_out_air_volume=None, spread="wide",
         mix=None, **backend_kwargs)
```

Volumes are microlitres (`uL`), coordinates/heights are millimetres (`mm`), and
flow rates are `uL/s` unless the exact backend page says otherwise. Use lists
whose lengths agree with selected resources/channels; do not rely on scalar
broadcasting copied from an older example.

## Safe operation shape

With the software-only backend and already assigned resources:

```python
source.get_well("A1").tracker.set_volume(100.0)  # bookkeeping only
destination.get_well("A1").tracker.set_volume(0.0)

await lh.pick_up_tips(tips["A1"])
await lh.aspirate(
    source["A1"],
    vols=[25.0],
    use_channels=[0],
    flow_rates=[50.0],
    liquid_height=[1.0],
)
await lh.dispense(
    destination["A1"],
    vols=[25.0],
    use_channels=[0],
    flow_rates=[75.0],
    liquid_height=[2.0],
)
await lh.return_tips()
```

Before translating this to any physical system, verify:

- resource and well identity, actual position, orientation, dimensions, and
  reachability;
- source fill volume **and dead volume**; destination capacity and headspace;
- tip model, fitting, filter, capacity, rack state, liquid compatibility, and
  channel compatibility;
- 0-based `use_channels` mapping against the physical head and mounted tools;
- volume, length, rate, and time units;
- aspiration/dispense height, offset, rate, settling, blowout, mixing, air gaps,
  surface behavior, and validated liquid class;
- contamination grouping, filtered-tip requirement, tip reuse prohibition or
  validated policy, waste route, and carryover controls.

The bundled transfer planner makes the conservative choice of one new tip per
CSV row.

## `transfer()` is not the old plate-copy API

In 0.2.2 the verified signature is:

```text
transfer(source: Well, targets: List[Well], source_vol=None, ratios=None,
         target_vols=None, aspiration_flow_rate=None,
         dispense_flow_rates=None, **backend_kwargs)
```

It represents distribution from one source to multiple targets. Old examples
that pass parallel `source=source_plate["A1:H12"]`, `dest=...`, and `vols=...`
do not match this stable signature. For one-to-one transfers, plan explicit
aspirate/dispense pairs and validate channel/tip state.

## Tip tracking

Enable tracking before operations:

```python
from pylabrobot.resources import set_tip_tracking

set_tip_tracking(True)
```

Tip racks normally start populated; supported factories accept
`with_tips=False`, and `TipRack.fill()`, `empty()`, and `set_tip_state(...)`
modify planned state. `return_tips()` depends on operation history. Tip tracking
can catch inconsistent planned operations, but it cannot detect whether a tip
is physically present, seated, blocked, damaged, or the expected type.

Never disable tracking merely to bypass `NoTipError` or `HasTipError`. Reconcile
the physical deck and planned state instead.

## Volume tracking is bookkeeping

```python
from pylabrobot.resources import set_volume_tracking

set_volume_tracking(True)
well.tracker.set_volume(200.0)
used_uL = well.tracker.get_used_volume()
free_uL = well.tracker.get_free_volume()
```

`set_volume()` and `load_state()` do not validate the initial physical value
against capacity. Validate finite, nonnegative starting volumes and capacity
before seeding trackers. The tracker does not track chemical composition:
deprecated `get_liquids()` returns unknown liquid identity.

The `VolumeTracker` updates planned volumes and can reject under-aspiration,
tip overfill, or well overfill. It does **not** measure a meniscus or confirm
liquid identity. Initial state must come from a trusted preparation record and
human reconciliation.

Keep dead volume separate from geometric capacity. The tracker may allow a
withdrawal that is physically unreliable because of vessel shape, tilt,
surface tension, foam, viscosity, or required submersion.

### Physical liquid detection is backend-specific

Hamilton STAR liquid-level detection is a separate physical feature. Stable
STAR docs expose backend kwargs such as `lld_mode`, `immersion_depth`, and
`surface_following_distance`. It is not portable to all backends and is not
enabled by volume tracking. Validate the model, sensors, consumables, conductive
properties, firmware behavior, failure handling, and channel-specific values
before considering it.

## Liquid classes

There is no stable generic import:

```python
# Invalid in 0.2.2:
# from pylabrobot.liquid_handling import LiquidClass
```

Hamilton liquid classes are vendor-specific:

```python
from pylabrobot.liquid_handling.liquid_classes.hamilton import HamiltonLiquidClass
from pylabrobot.liquid_handling.liquid_classes.hamilton.star import (
    HighVolumeFilter_Water_DispenseSurface_Part,
)

await lh.aspirate(
    source["A1"],
    vols=[100.0],
    hamilton_liquid_classes=[
        HighVolumeFilter_Water_DispenseSurface_Part
    ],
)
```

This STAR example is **illustrative and source-verified only**; it was not
executed on hardware. The keyword is not a universal frontend contract.
`TecanLiquidClass` and `get_liquid_class` exist under
`pylabrobot.liquid_handling.liquid_classes.tecan`, but are a different
vendor-specific system.

Do not select a class from its name alone. Review liquid, tip, head, volume
range, jet/surface mode, vessel geometry, calibration curve, flow, settling,
transport air, blowout, and firmware/model applicability. Custom classes need
documented gravimetric or assay validation and operator approval.

## Mixing, serial dilution, and multichannel work

- Make every aspirate/dispense pair explicit in the plan.
- Check the tip's current planned volume before mixing.
- Keep the mix volume below both tip capacity and usable well volume.
- For serial dilutions, define where a tip may be reused and where a fresh tip
  is mandatory; do not infer contamination safety from row order.
- Confirm well order and channel order. A plate slice is not proof that the
  physical channels align with those wells.
- Include residual volume, pre-wet cycles, adsorption, foaming, and carryover in
  the acceptance criteria.

## Deterministic preflight

```bash
python3 scripts/plan_transfers.py \
  --manifest tests/pylabrobot/fixtures/protocol_manifest.json \
  --transfers tests/pylabrobot/fixtures/transfers.csv
```

The CSV header is exact and fixed. Unknown columns, duplicate IDs, unsupported
tip policies, missing source or destination starting volumes, non-finite numbers, out-of-grid wells,
unallowlisted liquid classes/tips, excess rates/heights/volumes, channel
mismatches, dead-volume violations, destination overflow, and insufficient tips
fail closed.

## Sources

Checked **2026-10-01**:

- [Hosted basic Hamilton tutorial](https://docs.pylabrobot.org/stable/user_guide/00_liquid-handling/hamilton-star/basic.html)
  — 0.2.1 historical guide; 0.2.2 signatures verified from released source.
- [Hosted liquid-handling API](https://docs.pylabrobot.org/stable/api/pylabrobot.liquid_handling.html)
  — frontend/backend split and `LiquidHandlerChatterboxBackend`.
- [Hosted tracker guide](https://docs.pylabrobot.org/stable/user_guide/machine-agnostic-features/using-trackers.html)
  — tip/volume tracker behavior.
- [Hosted Hamilton liquid classes](https://docs.pylabrobot.org/stable/user_guide/00_liquid-handling/hamilton-star/hamilton-liquid-classes.html)
  and [STAR liquid-level detection](https://docs.pylabrobot.org/stable/user_guide/00_liquid-handling/hamilton-star/star_lld.html).
- [released 0.2.2 liquid-handler source](https://pypi.org/project/PyLabRobot/0.2.2/#files)
  — signatures and import verification; released 2026-07-30.

````

<a id="resource-2c1247593328e9fa"></a>

### `references/material-handling.md`

<!-- embedded-resource: {"path":"references/material-handling.md","encoding":"utf-8","bytes":8570,"sha256":"f15304af03ed28e3e95b56c1db8243716e7ce1609eae0cbff5001578ff486b98"} -->
````markdown
# Material handling, pumps, and environmental devices

Verified against **PyLabRobot 0.2.2** on **2026-10-01**. Every operation in
this domain can create physical motion, pressure, heat, or stored energy. The
snippets below identify APIs only; they do not connect to devices.

## Pumps

Stable frontend and one stable backend export:

```python
from pylabrobot.pumps import MasterflexBackend, Pump
```

Verified `Pump` methods:

```text
run_revolutions(num_revolutions)
run_continuously(speed)
run_for_duration(speed, duration)
pump_volume(speed, volume)
halt()
```

`pump_volume()` requires a `PumpCalibration`, converting requested volume to
time or revolutions. It is an open-loop estimate, not a measured delivery.
`start` and `calibrate(duration=..., speed=..., volume=...)` are not these
frontend methods. `stop()` closes the backend; `halt()` requests halted flow.
`run_for_duration()` does not halt in a `finally` block if its sleep is
cancelled. Review interruption handling with the exact backend before live use.

`MasterflexBackend(com_port)` is transport-specific. Do not instantiate it
during discovery. The current development machine table labels listed Masterflex L/S models
and Agrowtek Pump Array **Full**; this is separate from release/firmware support.

### Pump safety

Before a separately authorized run, verify:

- exact pump/head/tubing model, material, inner diameter, direction, occlusion,
  fittings, valves, clamps, and destination;
- calibrated relationship among command speed/revolutions/time and delivered
  volume for the current fluid, tubing age, backpressure, and temperature;
- prime/purge route, bubbles, siphoning, dead volume, residual volume, maximum
  pressure/flow, leak containment, and waste capacity;
- chemical/biological compatibility, cross-contamination controls, and tubing
  change policy;
- an accessible stop and safe behavior on disconnect, timeout, or partial
  delivery.

A time/speed command is not a measured volume. Record the calibration and
uncertainty; use a validated scale/flow sensor if closed-loop confirmation is
required.

## Heater shakers and shakers

Stable frontend imports:

```python
from pylabrobot.heating_shaking import (
    HamiltonHeaterShakerBackend,
    HeaterShaker,
    InhecoThermoshakeBackend,
)
from pylabrobot.shaking import Shaker
```

The stable class is `InhecoThermoshakeBackend` (lowercase `s` in
`Thermoshake`), not the stale `InhecoThermoShakeBackend`.

Verified `HeaterShaker` methods:

```text
set_temperature(temperature, passive=False)
get_temperature()
shake(speed, duration=None, **backend_kwargs)
stop_shaking(**backend_kwargs)
lock_plate(**backend_kwargs)
unlock_plate(**backend_kwargs)
```

The old names `set_shake_rate` and `set_temperature(None)` are not the verified
0.2.2 frontend signatures. Use the exact device page for deactivation/cooling
and do not substitute zero/`None` unless documented for that backend.

`HeaterShaker` construction requires `name`, dimensions, backend, and a
`child_location`. Backend construction is also device topology-specific:
`HamiltonHeaterShakerBackend(index, interface)` and
`InhecoThermoshakeBackend(index, control_box)` require approved shared
interfaces/controllers.

The current hosted development inventory labels Inheco Thermoshake variants
**WIP**, Hamilton Heater Shaker and QInstruments BioShake **Full**, and the
Opentrons Heater-Shaker Module **Full**. The old blanket **Full** claim for
Inheco was stale. A 0.2.2 import does not establish current device support.

### Heater/shaker safety

Confirm plate compatibility, mass, balance, lid/seal, locking, condensation,
spillage containment, orbit/speed limits, thermal limits, ramp/equilibration,
sensor calibration, and safe unlock temperature. Never unlock or move a plate
while shaking. Treat a requested setpoint as a command, not proof that the
sample has reached that temperature.

## Temperature controllers

Stable frontend:

```python
from pylabrobot.temperature_controlling import TemperatureController
```

Verified methods:

```text
set_temperature(temperature, passive=False)
get_temperature()
deactivate()
```

The current development inventory includes Inheco CPAC and the Opentrons
Temperature Module; these support labels do not establish 0.2.2 compatibility. Validate active cooling, condensation,
plate/adapter contact, setpoint range, ramp, sensor placement, overshoot, and
sample-versus-block temperature. `set_temperature()` does not await thermal
equilibration; use `wait_for_temperature(timeout=..., tolerance=...)` for the
block sensor. In 0.2.2 `passive=True` below the current temperature only skips a
new setpoint command: it does not deactivate prior heating. Do not equate it
with a verified safe cooling action.

## Centrifuges

Stable imports:

```python
from pylabrobot.centrifuge import Access2Backend, Centrifuge, VSpinBackend
```

Verified frontend:

```text
open_door()
close_door()
lock_door()
unlock_door()
spin(g, duration, **backend_kwargs)
```

The stable method takes relative centrifugal force `g`, not the stale
`speed=...` RPM argument. Converting RPM to RCF requires the correct rotor
radius; never guess it.

The current development table labels both Agilent VSpin and its Access2 loader
**Full**; older tables called VSpin **Mostly**. Released constructors are:

`VSpinBackend(device_id=None)` and `Access2Backend(device_id, timeout=60)` are
device-specific. Do not use placeholder IDs in a live script.

The released 0.2.2 wheel includes `MicroSpin(name, host, port=1000, timeout=30.0,
backend=None)` and `pylabrobot.centrifuge.highres.MicroSpinBackend`. The changelog
still lists them under `Unreleased`, so it cannot decide release availability.
The driver speaks ASCII over TCP; `setup()` opens a connection and `stop()`
closes it without stopping a spinning rotor. `status` can block until spin-down.
These contracts were source-inspected only; the [review ledger](review.md)
records framing and limits. No factory or hardware backend was instantiated.

### Centrifuge safety

Require human verification of rotor/bucket/adapter model, plate rating,
orientation, balance, maximum RCF, duration, acceleration/deceleration, lid/door
interlocks, loading position, clearance, maintenance, and emergency procedure.
Never open/unlock while rotating or issue movement merely to test a connection.
On timeout or disconnect, assume the rotor may still be moving until physically
verified safe.

## Storage/incubation

The current development inventory includes Thermo Fisher/Heraeus Cytomat
models with differing support levels and Inheco Incubator Shaker/SCILA. Their APIs
are model-specific; do not use stale generic examples such as
`from pylabrobot.incubation import Incubator` without verifying that exact
symbol in the pinned wheel.

Storage moves require explicit plate identity, slot mapping, occupancy state,
door/hatch/interlock state, orientation, environmental setpoints, and recovery
from an interrupted handoff. Software occupancy is not physical detection.

## Multi-device orchestration

Do not independently `gather()` hardware operations just because frontends are
async. Safe concurrency requires approved workcell interlocks and a scheduler
that owns:

- device and plate state;
- collision zones and transfer ownership;
- door/tray/bucket/lock preconditions;
- timeouts, retries, idempotency, and partial-completion handling;
- emergency stop and restart/reconciliation behavior.

Default sequence:

1. Validate manifests and transfers offline.
2. Generate a non-executable simulation plan.
3. Exercise software-only frontends where available.
4. Review every handoff with the operator.
5. Obtain explicit confirmation for the exact live protocol.
6. Commission one device/move at a time under site procedures.

## No-connection inspection

```bash
python3 scripts/inspect_backends.py \
  --expected-version 0.2.2 --strict
```

This checks a fixed set of frontend symbols and methods without constructing
devices or calling `setup()`.

## Sources

Reviewed **2026-10-01**: constructors, methods and transports in the
[official 0.2.2 source distribution](https://pypi.org/project/PyLabRobot/0.2.2/#files),
[current machine inventory](https://docs.pylabrobot.org/stable/user_guide/machines.html),
and [release review](review.md). Source files inspected include `pumps/pump.py`,
`heating_shaking/heater_shaker.py`, `temperature_controlling/temperature_controller.py`,
`centrifuge/centrifuge.py`, and `centrifuge/highres/microspin_backend.py`.
Physical control and transport behavior remain untested.

````

<a id="resource-1ce74f0bb24d3ead"></a>

### `references/resources.md`

<!-- embedded-resource: {"path":"references/resources.md","encoding":"utf-8","bytes":9303,"sha256":"487dfe2c28704fe3d8a15205889b67ad72c9b4d8e1863d95d44e7cd06b8a7d1d"} -->
````markdown
# Resources, decks, state, and serialization

Verified against **PyLabRobot 0.2.2** on **2026-10-01**.

## Resource model

PyLabRobot represents a workcell as a resource tree. Typical nodes are:

- `LiquidHandler` / `Deck`
- carriers, adapters, sites, and modules
- `Plate`, `TipRack`, reservoirs, tube racks, and `Trash`
- `Well`, `TipSpot`, and `Tip`

Every resource has a unique name, dimensions in millimetres, an optional
location relative to its parent, and parent/child relationships. Names are how
`Deck.get_resource(name)` resolves nested resources, so duplicates are unsafe.

```python
from pylabrobot.resources import Coordinate, Resource

resource = Resource(
    name="fixture",
    size_x=100.0,
    size_y=50.0,
    size_z=20.0,
)
parent.assign_child_resource(
    resource,
    location=Coordinate(x=10.0, y=20.0, z=0.0),
)
```

The coordinate origin and usable envelope depend on the parent/deck definition.
Do not copy coordinates across robots, carriers, adapters, or labware revisions.

## Use stable built-in definitions

Stable 0.2.2 exports vendor/model resource factories. The Hamilton getting
started tutorial uses:

```python
from pylabrobot.resources import (
    cor_96_wellplate_360uL_Fb,
    PLT_CAR_L5AC_A00,
    TIP_CAR_480_A00,
    hamilton_96_tiprack_1000uL_filter,
)
from pylabrobot.resources.hamilton import STARLetDeck
```

Names are case-sensitive. Old examples such as `Cos_96_DW_1mL` may not identify
the intended current factory. Search the installed 0.2.2 resource namespace or
stable resource docs and verify manufacturer, catalog number, dimensions,
bottom geometry, capacity, lid/adapter, and revision.

Carrier sites are commonly assigned before the carrier is placed on the deck:

```python
tip_carrier = TIP_CAR_480_A00(name="tip_carrier")
tip_carrier[0] = tips = hamilton_96_tiprack_1000uL_filter(name="tips")

plate_carrier = PLT_CAR_L5AC_A00(name="plate_carrier")
plate_carrier[0] = plate = cor_96_wellplate_360uL_Fb(name="plate")

deck = STARLetDeck()
deck.assign_child_resource(tip_carrier, rails=3)
deck.assign_child_resource(plate_carrier, rails=15)
```

Rail placement is Hamilton-specific. Other decks use their own sites,
coordinates, fixtures, and constraints.

## Plates, wells, tip racks, and tips

Stable accessors include:

```python
well = plate.get_well("A1")
wells = plate.get_wells(["A1", "B1"])
selected_wells = plate["A1"]  # list[Well], even for one identifier
tip_spot = tips.get_item("A1")
selected_tip_spots = tips["A1"]  # list[TipSpot]
tip = tip_spot.get_tip()
```

Relevant stable constructors/attributes include:

- `Well(..., max_volume=..., height_volume_data=...)`
- `Tip(has_filter, total_tip_length, maximal_volume, fitting_depth, ...)`
- `TipRack(..., with_tips=True)`
- `TipSpot(..., make_tip=...)`

`Tip.maximal_volume` is only one compatibility dimension. Also validate fitting,
length, filter, head/tool, pickup/drop geometry, rack model, and vendor support.

Well capacity is geometric bookkeeping. Usable aspiration volume is smaller
when dead volume, well shape, tilt, liquid properties, required immersion, or
assay constraints apply. `height_volume_data` supports interpolation for
definitions that provide it; it is not a sensor and is only as accurate as the
definition/calibration.

## Coordinate and collision checks

For every resource, verify:

1. Dimensions and units (`mm`).
2. Location relative to the correct parent and absolute location on the deck.
3. Orientation/rotation, lid, adapter, nesting, and stacking height.
4. Static overlap with neighboring resources.
5. Dynamic envelopes for channels, tips, grippers, arms, doors, trays, buckets,
   cables, tubing, and manually handled items.
6. Manufacturing tolerance, calibration, teaching, and clearance margin.

Hamilton deck assignment performs collision checks and exposes an
`ignore_collision` escape hatch. Do not set `ignore_collision=True` to make a
layout pass. Resolve the definition or placement and repeat physical review.
Generic resource assignment alone is not a complete collision or motion check.
Released 0.2.2 takes `rails=`; the newer documentation may use `track=`, which
is not a keyword in this release.

The bundled checker provides an independent deterministic screen:

```bash
python3 scripts/check_deck_geometry.py \
  --input tests/pylabrobot/fixtures/protocol_manifest.json
```

It checks deck bounds and pairwise axis-aligned box overlap. It intentionally
does not claim to model rotation, motion, lids, tubing, cables, tolerances, or
vendor firmware paths.

## Tip and volume state

```python
from pylabrobot.resources import set_tip_tracking, set_volume_tracking

set_tip_tracking(True)
set_volume_tracking(True)

tips.fill()
tips.get_item("A1").tracker.has_tip
plate.get_well("A1").tracker.set_volume(200.0)
plate.get_well("A1").tracker.get_used_volume()
plate.get_well("A1").tracker.get_free_volume()
```

Trackers model expected software state and operation history. They do not
physically detect tips, liquid, liquid identity, clogs, seals, lids, or
misloaded labware. Reconcile tracker state against a trusted preparation record
and the physical deck before any live run.

Keep these separate:

- maximum geometric well volume;
- declared initial volume;
- minimum dead/residual volume;
- transfer amount;
- maximum tip volume and currently held tip volume;
- destination headspace;
- physical liquid-level detection, if a particular backend supports it.

## Definition and state serialization

Verified 0.2.2 methods include:

```python
resource.save("deck.json", indent=2)
loaded = Resource.load_from_json_file("deck.json")

state = resource.serialize_all_state()
resource.load_all_state(state)
resource.save_state_to_file("state.json", indent=2)
resource.load_state_from_file("state.json")
```

Only deserialize an allowlisted **resource-only** tree. Machine serialization
also contains a backend and may reconstruct it; `allow_marshal=False` is not a
ban on hardware backend construction. Never load an unreviewed `LiquidHandler`
or device node while claiming an offline resource import.

`Resource.serialize()` stores a definition; `serialize_state()` and
`serialize_all_state()` store tracker/resource state. Keep definition and state
with protocol version, PyLabRobot version, checksums, device/deck identity, and
preparation metadata.

Treat serialized files as untrusted input:

- accept only bounded UTF-8 JSON from an approved local path;
- reject duplicate/unknown keys and non-finite values;
- never load arbitrary Python, pickle, plugins, or user-selected classes;
- keep `Resource.deserialize(..., allow_marshal=False)` at its safe default;
- validate names, resource types, dimensions, locations, capacities, and state
  against an allowlist before constructing a workcell;
- do not let a saved state replace physical deck reconciliation.

The bundled tools do not deserialize PyLabRobot classes. They use a small,
strict manifest schema:

- `assets/protocol-manifest.schema.json`
- `tests/pylabrobot/fixtures/protocol_manifest.json`

The Python validator adds bounds and cross-field checks beyond the documentation
schema:

```bash
python3 scripts/validate_manifest.py \
  --input tests/pylabrobot/fixtures/protocol_manifest.json
```

Inputs must remain under the current working directory, be regular non-symlink
files, use the expected extension, stay under 2 MB, and have at most 64 JSON
nesting levels. Every transferred-to well needs an explicit starting volume,
including `0.0` for an intentionally empty destination. The validator never
assumes an undeclared destination is empty.

## Custom labware

Do not invent a `Plate` or `Well` from nominal SBS footprint alone. Obtain and
review:

- exact manufacturer/catalog/revision;
- external dimensions, skirt and flange, nesting/stacking, lid and adapter;
- well centres, pitch, top/bottom geometry, depth, material thickness, and
  height/volume behavior;
- robot-specific pickup, gripping, carrier/site, and clearance data;
- empirical calibration and acceptance results.

Use upstream's current resource-definition contributor tooling and tests. Keep
custom definitions versioned and independently reviewed before commissioning.

## Sources

Checked **2026-10-01**:

- [Hosted resource management](https://docs.pylabrobot.org/stable/resources/introduction.html)
  and [hosted resources API](https://docs.pylabrobot.org/stable/api/pylabrobot.resources.html)
  — development resource guide; release signatures verified from the wheel.
- [Hosted Hamilton tutorial](https://docs.pylabrobot.org/stable/user_guide/00_liquid-handling/hamilton-star/basic.html)
  — verified factories, carrier sites, rails, and deck summary.
- [Hosted tracker guide](https://docs.pylabrobot.org/stable/user_guide/machine-agnostic-features/using-trackers.html)
  — tip/volume state and errors.
- [released 0.2.2 resources source](https://pypi.org/project/PyLabRobot/0.2.2/#files)
  — constructor, serialization, tracker, and collision signatures; released
  2026-07-30.
- [Release review](review.md) — `height_volume_data` remains supported;
  `Plate.stacking_z_height` and `plate_type` round-trip in 0.2.2 even though the
  changelog lists stacking under `Unreleased`. Native tests confirm bare-plate
  stacking height and resource/state round trips.

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":6406,"sha256":"1b99979ebe35c23840d80e3f347b75b8e5200034c342431d904e52184d68b10c"} -->
````markdown
# Release and transport review

Reviewed **2026-10-01**, targeting **PyLabRobot 0.2.2** on Python 3.13.
This review used imports, class inspection, resource serialization, chatterbox
frontends and mocked failure paths. It made no device connections or commands.

## Release evidence and documentation drift

- [PyPI 0.2.2 metadata](https://pypi.org/pypi/pylabrobot/0.2.2/json) reports
  release 2026-07-30, Python >=3.9 and optional hardware extras.
- The official [release artifacts](https://pypi.org/project/PyLabRobot/0.2.2/#files)
  were inspected. Source archive SHA-256:
  `ec5c6308dae5280a36dd08dc50b709230efea11f23135ea625d238386083efde`.
  Wheel SHA-256:
  `18f61a943301bc448500c9f4babf28ecbd8a520fcdc2d01dfa8c8c5c71be66e2`.
- [Official tags](https://api.github.com/repos/PyLabRobot/pylabrobot/tags?per_page=100)
  listed `v0.2.1`, `v0.2.0`, and `paper-tag`; there was no `v0.2.2` tag.
- [Changelog](https://github.com/PyLabRobot/pylabrobot/blob/main/CHANGELOG.md)
  has no 0.2.2 release heading. MicroSpin and `Plate.stacking_z_height` appear
  under `Unreleased` but are present in the wheel. Do not infer absence from
  that heading or invent a release-tag URL.
- The hosted [installation](https://docs.pylabrobot.org/stable/user_guide/_getting-started/installation.html)
  and [liquid-handler API](https://docs.pylabrobot.org/stable/api/pylabrobot.liquid_handling.html)
  identify 0.2.1, while [machines](https://docs.pylabrobot.org/stable/user_guide/machines.html)
  and [trackers](https://docs.pylabrobot.org/stable/user_guide/machine-agnostic-features/using-trackers.html)
  serve development content. The released source resolves this conflict.

## Native contracts verified

- `LiquidHandler` with literal `LiquidHandlerChatterboxBackend`: async lifecycle,
  resource/carrier assignment, fresh tip pickup, aspiration, dispense, return,
  and exact 100 -> 90 uL source / 0 -> 10 uL destination ledger.
- A synthetic backend exception rolls back pending volumes. Underfilled source
  is rejected before the mocked aspiration backend runs. These tests do not
  reproduce partial physical success or vendor/channelized errors.
- `cor_96_wellplate_360uL_Fb` replaces deprecated `Cor_96_wellplate_360ul_Fb`.
  Released Hamilton decks use `rails=`, not development `track=`.
- A trusted resource-only tree and separate volume state round-trip through
  JSON at `allow_marshal=False`; plate nesting metadata round-trips and three
  20 mm plates with 15 mm nesting pitch produce 50 mm stack height.
- Reader chatterbox: selected-well masks, full-plate behavior for `wells=[]`,
  legacy matrix versus explicit `use_new_return_type=True` records.
- Pump volume conversion delegates to duration using an explicit calibration;
  no pump backend was constructed. `pump_volume()` exists in 0.2.2.
- Scale `read_weight()` is current; `get_weight()` is deprecated. Use
  `pylabrobot.scales.MettlerToledoWXS205SDUBackend`; the old module is absent
  and the old unsuffixed class raises on construction. Synthetic scale
  readings use `ScaleChatterboxBackend`, never a hardware backend.

## Transport contracts inspected, without transport execution

The skill's CLIs have no endpoint or transport operations. API inspection
imports a fixed set of symbols without backend construction. The following
upstream behavior matters when reviewing a future, separately authorized run.

### OT-2 HTTP

Released `liquid_handling/backends/opentrons_backend.py` uses optional
`opentrons-http-api-client==0.2.1`. Its source sends plain HTTP to the configured
host on port 31950 with `Opentrons-Version: 3`; it has no built-in bearer-token
configuration or explicit request timeout. `setup()` creates a run via
`POST /runs` (extracting `data.id`), loads mounted pipettes, reads `GET /health`
(`api_version`), and homes unless `skip_home=True`. Commands are submitted as
`data.commandType`, `data.params`, and `data.intent` under
`POST /runs/{id}/commands`; responses provide command IDs and status. A submitted
command is not proof of completed physical execution.

The released `stop()` tries `POST /runs/{id}/cancel`, then
`POST /runs/{id}/actions/cancel`, then `DELETE /runs/{id}`, swallowing failures.
The [official HTTP specification](https://docs.opentrons.com/http/api_reference.html)
has `POST /runs/{runId}/actions` and `DELETE /runs/{runId}`, not those two cancel
paths. The [official action model](https://github.com/Opentrons/opentrons/blob/edge/robot-server/robot_server/runs/action_models.py)
defines `data.actionType="stop"`; the [router](https://github.com/Opentrons/opentrons/blob/edge/robot-server/robot_server/runs/router/actions_router.py)
returns an action record (201) and checks robot-control authorization in current
source. No compatibility with a particular robot software/auth configuration
is established. Do not use the released cleanup return as evidence of physical
halt or silently patch/retry live commands. Resolve the integration under the
site's commissioning process. Listing/pagination APIs are not used by the skill.

### MicroSpin TCP

Released `centrifuge/highres/microspin_backend.py` specifies persistent TCP
port 1000 and ASCII commands terminated by CRLF. Responses correlate an ACK
and command ID with `OK!`, `ERROR!`, or `ABORTED!` terminal records.
`status` may block until the spindle stops. `setup()` connects; `stop()` only
closes the socket. Neither a closed socket nor a software timeout proves halt.
The driver references HighRes manual 1058675; that manufacturer's manual and
physical firmware were not independently obtained/validated. The in-package
mock server was not started. No network scanning or device probe occurred.

### Other devices and Visualizer

STAR/Vantage and EVO use model-specific firmware over USB; Masterflex takes a
serial `com_port`; VSpin/Access2 use device-specific FTDI interfaces. Imports
and signatures were checked without optional USB/serial/FTDI/HID discovery.
The generic frontends do not establish baud rates, USB identity, firmware,
liquid classes, interlocks, or supported physical options.

Visualizer source keeps loopback host, WS 2121, HTTP 1337 defaults and async
`setup()`/`stop()`. It serves resource/state events, not physical simulation.
Its browser and socket lifecycle were source-inspected, not executed. No
analytical measurement, calibration, mechanical motion or temperature control
was validated in this review.

````

<a id="resource-00df5cf15abd2f31"></a>

### `references/visualization.md`

<!-- embedded-resource: {"path":"references/visualization.md","encoding":"utf-8","bytes":6642,"sha256":"a72904f39d413f72d42af8c291d8125dbdb6dd9efac2923464d31ce30328e980"} -->
````markdown
# Visualization and software-only simulation

Verified against **PyLabRobot 0.2.2** on **2026-10-01**.

## Three different layers

Do not conflate:

1. **Manifest/ledger planning** — the bundled dependency-free CLIs validate
   bounded JSON/CSV and produce non-executable JSON.
2. **Chatterbox backend** — PyLabRobot validates frontend/tracker operations and
   prints them instead of sending hardware commands.
3. **Visualizer** — a browser renderer that receives resource and tracker events
   over localhost HTTP/WebSocket services.

None is a robot physics simulator, collision-motion planner, liquid-dynamics
model, or physical sensor.

## Chatterbox backend

The verified stable import is:

```python
from pylabrobot.liquid_handling import LiquidHandler
from pylabrobot.liquid_handling.backends import LiquidHandlerChatterboxBackend
from pylabrobot.resources.hamilton import STARLetDeck

lh = LiquidHandler(
    backend=LiquidHandlerChatterboxBackend(num_channels=8),
    deck=STARLetDeck(),
)
await lh.setup()
try:
    # Assign resources, seed tracker state, and execute planned calls.
    ...
finally:
    await lh.stop()
```

`setup()` above is offline only because the backend is constructed literally as
`LiquidHandlerChatterboxBackend`. Never replace it from a config string,
environment variable, plugin, or auto-detected device.

The stable docs sometimes use the generic phrase `ChatterboxBackend`, but the
verified liquid-handler class/import is `LiquidHandlerChatterboxBackend`.
`ChatterBoxBackend` (capital `B`) is a distinct exported legacy-named class.

## Visualizer API

Source-verified illustrative usage; server startup/browser rendering was not
run during this refresh:

```python
from pylabrobot.visualizer import Visualizer

vis = Visualizer(
    resource=lh,
    host="127.0.0.1",
    ws_port=2121,
    fs_port=1337,
    open_browser=False,
)
await vis.setup()
try:
    # Exercise the software-only liquid handler.
    ...
finally:
    await vis.stop()
```

Corrections to stale examples:

- `Visualizer` requires a root `resource`; `Visualizer()` alone is incomplete.
- Use `setup()` / `stop()`, not `start()`.
- Do not assign `lh.visualizer = vis`; pass `lh` as the Visualizer resource.
- Stable defaults are WebSocket port 2121 and file-server port 1337, not 1234.

The Visualizer starts two local servers and can open a browser. It therefore
uses localhost networking even when the liquid handler is software-only.
Do not use it where the requirement is "no network." Bind only to loopback,
keep `open_browser=False` for controlled tests, avoid shared/untrusted hosts,
and stop both services reliably.

The bundled CLIs and tests do **not** start the Visualizer or any socket.

## What the Visualizer does

It:

- renders a `Resource` tree;
- receives assignment/unassignment callbacks;
- renders tracker state such as planned tips and volumes;
- updates as frontend operations change state.

It does not:

- calculate physical trajectories or clearances;
- detect an incorrect/missing physical resource, tip, or liquid;
- model meniscus, viscosity, foam, pressure, carryover, or pipetting error;
- emulate firmware timing, sensors, interlocks, doors, arms, or failures;
- validate liquid classes or calibrations;
- authorize a live run.

Upstream's contributor guide explicitly describes the browser as passive: it
renders messages and does not perform simulation logic.

## Tracker setup

```python
from pylabrobot.resources import set_tip_tracking, set_volume_tracking

set_tip_tracking(True)
set_volume_tracking(True)
source.get_well("A1").tracker.set_volume(100.0)
```

Set initial state from a synthetic fixture for tests. For later live work,
reconcile planned state with the physical deck; do not infer physical presence
from what the browser draws.

## Deterministic no-network plan

Generate a JSON plan without importing PyLabRobot:

```bash
python3 scripts/generate_simulation_plan.py \
  --manifest tests/pylabrobot/fixtures/protocol_manifest.json \
  --transfers tests/pylabrobot/fixtures/transfers.csv
```

The output:

- fixes the target at `PyLabRobot==0.2.2`;
- names only `LiquidHandlerChatterboxBackend`;
- marks live backends as forbidden;
- records zero connection attempts and no serial/USB/network access;
- expands each transfer into tip pickup, aspirate, dispense, and tip disposal;
- includes final planned volumes, tip counts, limitations, and a mandatory human
  review checklist.

It intentionally produces data, not executable Python.

## Test strategy

Use layers of evidence:

1. Strict manifest schema validation.
2. Static deck bounds and axis-aligned overlap screen.
3. Transfer/dead-volume/destination/tip/channel/rate/height ledger.
4. Non-executable simulation plan review.
5. Pinned 0.2.2 import/signature inspection with zero backend instances.
6. Chatterbox-only protocol smoke with synthetic resources.
7. Optional Visualizer review on an approved loopback host.
8. Independent physical commissioning only after explicit operator approval.

Test failures should be deterministic. Do not catch broad errors and continue;
do not disable trackers; do not mutate expected state to make a failed
assertion pass.

Run the skill's tests without bytecode:

```bash
# Packaging checks: run ./collection.sh check from the collection root; original scientific test harness is not bundled.
```

## Stable versus development

Use the released wheel/source for pinned 0.2.2 behavior. Hosted `/stable/` now
mixes older API pages with development pages; `/dev/` and repository `main` may
change event payloads, serialization or the UI. See [review](review.md).
Do not copy development examples without checking the installed release.

## Sources

Checked **2026-10-01**:

- [Hosted Visualizer guide](https://docs.pylabrobot.org/stable/user_guide/machine-agnostic-features/using-the-visualizer.html)
  — development guide; released constructor and ports checked in source.
- [Visualizer contributor architecture](https://docs.pylabrobot.org/stable/contributor_guide/visualizer.html)
  — passive rendering, file server, WebSocket server, and callbacks.
- [Hosted tracker guide](https://docs.pylabrobot.org/stable/user_guide/machine-agnostic-features/using-trackers.html)
  — planned tip/volume state.
- [Hosted liquid-handling API](https://docs.pylabrobot.org/stable/api/pylabrobot.liquid_handling.html)
  — `LiquidHandlerChatterboxBackend`.
- [released 0.2.2 Visualizer source](https://pypi.org/project/PyLabRobot/0.2.2/#files)
  and [chatterbox source](https://pypi.org/project/PyLabRobot/0.2.2/#files)
  — exact constructor/method verification; released 2026-07-30.

````

<a id="resource-64edd7fc2be5076d"></a>

### `scripts/__init__.py`

<!-- embedded-resource: {"path":"scripts/__init__.py","encoding":"utf-8","bytes":72,"sha256":"d1a981fe4edf160c2ed51409244c623b0bb6d73b1ffc9b50e6b729303c640cca"} -->
````python
"""Offline, deterministic helpers bundled with the PyLabRobot skill."""

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":27774,"sha256":"48cce3a8ea9ee313e657ca1fd63176448ef6f0e30bdb73472c494d4c0c5c23ef"} -->
````python
"""Dependency-free validation and planning helpers for the PyLabRobot skill.

These helpers never import PyLabRobot, open sockets, enumerate hardware, or access
serial/USB devices. All file inputs are bounded, local to the current working
directory, regular files, and non-symlinks.
"""

from __future__ import annotations

import csv
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Iterable, Sequence

SCHEMA_VERSION = "1.0"
PYLABROBOT_VERSION = "0.2.2"
MAX_FILE_BYTES = 2_000_000
MAX_JSON_DEPTH = 64
MAX_RESOURCES = 256
MAX_TRANSFERS = 10_000
MAX_DIMENSION_MM = 5_000.0
MAX_VOLUME_UL = 1_000_000.0
MAX_RATE_UL_S = 10_000.0
MAX_CHANNELS = 96

NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,63}$")
WELL_RE = re.compile(r"^([A-Z]{1,2})([1-9][0-9]{0,2})$")
INT_TEXT_RE = re.compile(r"^(0|[1-9][0-9]*)$")

RESOURCE_KINDS = frozenset({"plate", "reservoir", "tube_rack", "tip_rack", "waste"})
LIQUID_KINDS = frozenset({"plate", "reservoir", "tube_rack"})
TRANSFER_HEADERS = (
    "transfer_id",
    "source",
    "destination",
    "volume_uL",
    "tip_policy",
    "tip_type",
    "liquid_class",
    "aspiration_height_mm",
    "dispense_height_mm",
    "aspiration_rate_uL_s",
    "dispense_rate_uL_s",
    "channel",
)


class ValidationError(ValueError):
  """A deterministic, user-correctable validation failure."""


def _reject_constant(value: str) -> None:
  raise ValidationError(f"non-finite JSON number is forbidden: {value}")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
  result: dict[str, Any] = {}
  for key, value in pairs:
    if key in result:
      raise ValidationError(f"duplicate JSON key: {key}")
    result[key] = value
  return result


def safe_input_path(raw_path: str, allowed_suffixes: Sequence[str]) -> Path:
  """Resolve a bounded local input path and reject symlinks/path traversal."""
  base = Path.cwd().resolve()
  candidate = Path(raw_path)
  unresolved = candidate if candidate.is_absolute() else base / candidate
  try:
    lexical_relative = unresolved.relative_to(base)
  except ValueError as exc:
    raise ValidationError("input path must stay inside the current working directory") from exc
  if ".." in lexical_relative.parts:
    raise ValidationError("parent-directory traversal is forbidden")

  cursor = base
  for part in lexical_relative.parts:
    cursor = cursor / part
    if cursor.is_symlink():
      raise ValidationError(f"symlink paths are forbidden: {raw_path}")

  resolved = unresolved.resolve(strict=False)
  try:
    resolved.relative_to(base)
  except ValueError as exc:
    raise ValidationError("input path must stay inside the current working directory") from exc

  if resolved.suffix.lower() not in {suffix.lower() for suffix in allowed_suffixes}:
    allowed = ", ".join(sorted(allowed_suffixes))
    raise ValidationError(f"input must use one of these suffixes: {allowed}")
  if not resolved.exists() or not resolved.is_file():
    raise ValidationError(f"input is not a regular file: {raw_path}")
  size = resolved.stat().st_size
  if size > MAX_FILE_BYTES:
    raise ValidationError(f"input exceeds {MAX_FILE_BYTES} bytes")
  return resolved


def load_json(raw_path: str) -> dict[str, Any]:
  path = safe_input_path(raw_path, (".json",))
  try:
    text = path.read_text(encoding="utf-8")
  except UnicodeDecodeError as exc:
    raise ValidationError("JSON input must be UTF-8") from exc
  try:
    data = json.loads(
        text,
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
    )
  except json.JSONDecodeError as exc:
    raise ValidationError(f"invalid JSON at line {exc.lineno}, column {exc.colno}") from exc
  except (RecursionError, ValueError) as exc:
    if isinstance(exc, ValidationError):
      raise
    raise ValidationError("JSON nesting or numeric representation exceeds supported limits") from exc
  if not isinstance(data, dict):
    raise ValidationError("JSON root must be an object")
  pending = [(data, 1)]
  while pending:
    value, depth = pending.pop()
    if depth > MAX_JSON_DEPTH:
      raise ValidationError(f"JSON nesting exceeds {MAX_JSON_DEPTH} levels")
    if isinstance(value, dict):
      pending.extend((item, depth + 1) for item in value.values())
    elif isinstance(value, list):
      pending.extend((item, depth + 1) for item in value)
  return data


def load_csv(raw_path: str) -> list[dict[str, str]]:
  path = safe_input_path(raw_path, (".csv",))
  try:
    with path.open("r", encoding="utf-8", newline="") as handle:
      reader = csv.DictReader(handle)
      if tuple(reader.fieldnames or ()) != TRANSFER_HEADERS:
        raise ValidationError(
            "CSV header must exactly match: " + ",".join(TRANSFER_HEADERS)
        )
      rows: list[dict[str, str]] = []
      for line_number, row in enumerate(reader, start=2):
        if None in row:
          raise ValidationError(f"CSV line {line_number} has extra columns")
        normalized = {key: (value or "").strip() for key, value in row.items()}
        if any(value == "" for value in normalized.values()):
          raise ValidationError(f"CSV line {line_number} contains an empty field")
        rows.append(normalized)
        if len(rows) > MAX_TRANSFERS:
          raise ValidationError(f"CSV exceeds {MAX_TRANSFERS} transfer rows")
  except UnicodeDecodeError as exc:
    raise ValidationError("CSV input must be UTF-8") from exc
  except csv.Error as exc:
    raise ValidationError("CSV structure or field length exceeds supported limits") from exc
  if not rows:
    raise ValidationError("CSV must contain at least one transfer row")
  return rows


def _exact_keys(
    obj: Any,
    required: Iterable[str],
    optional: Iterable[str],
    where: str,
) -> dict[str, Any]:
  if not isinstance(obj, dict):
    raise ValidationError(f"{where} must be an object")
  required_set = set(required)
  allowed = required_set | set(optional)
  missing = sorted(required_set - set(obj))
  unknown = sorted(set(obj) - allowed)
  if missing:
    raise ValidationError(f"{where} missing keys: {', '.join(missing)}")
  if unknown:
    raise ValidationError(f"{where} has unknown keys: {', '.join(unknown)}")
  return obj


def _name(value: Any, where: str) -> str:
  if not isinstance(value, str) or NAME_RE.fullmatch(value) is None:
    raise ValidationError(f"{where} must match {NAME_RE.pattern}")
  return value


def _number(
    value: Any,
    where: str,
    *,
    minimum: float = 0.0,
    maximum: float,
    minimum_inclusive: bool = True,
) -> float:
  if isinstance(value, bool) or not isinstance(value, (int, float)):
    raise ValidationError(f"{where} must be a number")
  try:
    result = float(value)
  except OverflowError as exc:
    raise ValidationError(f"{where} must be a finite bounded number") from exc
  if not math.isfinite(result):
    raise ValidationError(f"{where} must be finite")
  too_small = result < minimum if minimum_inclusive else result <= minimum
  if too_small or result > maximum:
    bracket = "[" if minimum_inclusive else "("
    raise ValidationError(f"{where} must be in {bracket}{minimum}, {maximum}]")
  return result


def _integer(value: Any, where: str, minimum: int, maximum: int) -> int:
  if isinstance(value, bool) or not isinstance(value, int):
    raise ValidationError(f"{where} must be an integer")
  if value < minimum or value > maximum:
    raise ValidationError(f"{where} must be in [{minimum}, {maximum}]")
  return value


def _string_list(value: Any, where: str, maximum_items: int = 256) -> list[str]:
  if not isinstance(value, list) or not value or len(value) > maximum_items:
    raise ValidationError(f"{where} must be a non-empty list with at most {maximum_items} items")
  result: list[str] = []
  for index, item in enumerate(value):
    result.append(_name(item, f"{where}[{index}]"))
  if len(set(result)) != len(result):
    raise ValidationError(f"{where} must not contain duplicates")
  return result


def _xyz(value: Any, where: str, *, positive: bool) -> dict[str, float]:
  obj = _exact_keys(value, ("x", "y", "z"), (), where)
  minimum_inclusive = not positive
  return {
      axis: _number(
          obj[axis],
          f"{where}.{axis}",
          minimum=0.0,
          maximum=MAX_DIMENSION_MM,
          minimum_inclusive=minimum_inclusive,
      )
      for axis in ("x", "y", "z")
  }


def row_index(row_letters: str) -> int:
  index = 0
  for character in row_letters:
    index = index * 26 + ord(character) - ord("A") + 1
  return index - 1


def validate_well(well: str, rows: int, columns: int, where: str) -> str:
  match = WELL_RE.fullmatch(well)
  if match is None:
    raise ValidationError(f"{where} must be an uppercase well such as A1")
  row, column_text = match.groups()
  if row_index(row) >= rows or int(column_text) > columns:
    raise ValidationError(f"{where}={well} lies outside the declared grid")
  return well


def _validate_grid(value: Any, kind: str, where: str) -> dict[str, Any]:
  if kind == "tip_rack":
    obj = _exact_keys(value, ("rows", "columns", "tip_capacity_uL"), (), where)
    return {
        "rows": _integer(obj["rows"], f"{where}.rows", 1, 384),
        "columns": _integer(obj["columns"], f"{where}.columns", 1, 384),
        "tip_capacity_uL": _number(
            obj["tip_capacity_uL"],
            f"{where}.tip_capacity_uL",
            maximum=MAX_VOLUME_UL,
            minimum_inclusive=False,
        ),
    }
  obj = _exact_keys(
      value,
      ("rows", "columns", "well_capacity_uL", "dead_volume_uL", "well_depth_mm"),
      (),
      where,
  )
  capacity = _number(
      obj["well_capacity_uL"],
      f"{where}.well_capacity_uL",
      maximum=MAX_VOLUME_UL,
      minimum_inclusive=False,
  )
  dead = _number(
      obj["dead_volume_uL"],
      f"{where}.dead_volume_uL",
      maximum=capacity,
  )
  if dead >= capacity:
    raise ValidationError(f"{where}.dead_volume_uL must be below well capacity")
  return {
      "rows": _integer(obj["rows"], f"{where}.rows", 1, 384),
      "columns": _integer(obj["columns"], f"{where}.columns", 1, 384),
      "well_capacity_uL": capacity,
      "dead_volume_uL": dead,
      "well_depth_mm": _number(
          obj["well_depth_mm"],
          f"{where}.well_depth_mm",
          maximum=MAX_DIMENSION_MM,
          minimum_inclusive=False,
      ),
  }


def validate_manifest(data: dict[str, Any]) -> dict[str, Any]:
  """Validate and normalize protocol manifest schema v1.0."""
  top = _exact_keys(
      data,
      ("schema_version", "protocol_id", "mode", "units", "deck", "resources", "constraints"),
      (),
      "manifest",
  )
  if top["schema_version"] != SCHEMA_VERSION:
    raise ValidationError(f"schema_version must be {SCHEMA_VERSION!r}")
  protocol_id = _name(top["protocol_id"], "protocol_id")
  if top["mode"] != "offline":
    raise ValidationError("mode must be 'offline'; live execution is not supported")

  units = _exact_keys(top["units"], ("volume", "length", "rate", "time"), (), "units")
  expected_units = {"volume": "uL", "length": "mm", "rate": "uL/s", "time": "s"}
  if units != expected_units:
    raise ValidationError(f"units must exactly equal {expected_units}")

  deck_obj = _exact_keys(top["deck"], ("name", "size_mm"), (), "deck")
  deck = {
      "name": _name(deck_obj["name"], "deck.name"),
      "size_mm": _xyz(deck_obj["size_mm"], "deck.size_mm", positive=True),
  }

  resources_value = top["resources"]
  if (
      not isinstance(resources_value, list)
      or not resources_value
      or len(resources_value) > MAX_RESOURCES
  ):
    raise ValidationError(f"resources must contain 1 to {MAX_RESOURCES} objects")

  resources: list[dict[str, Any]] = []
  resource_names: set[str] = set()
  for index, raw_resource in enumerate(resources_value):
    where = f"resources[{index}]"
    base = _exact_keys(
        raw_resource,
        ("name", "kind", "location_mm", "size_mm"),
        ("grid", "initial_volumes_uL", "tip_type", "tips_available"),
        where,
    )
    name = _name(base["name"], f"{where}.name")
    if name in resource_names:
      raise ValidationError(f"duplicate resource name: {name}")
    resource_names.add(name)
    kind = base["kind"]
    if not isinstance(kind, str) or kind not in RESOURCE_KINDS:
      raise ValidationError(f"{where}.kind must be one of {sorted(RESOURCE_KINDS)}")
    normalized: dict[str, Any] = {
        "name": name,
        "kind": kind,
        "location_mm": _xyz(base["location_mm"], f"{where}.location_mm", positive=False),
        "size_mm": _xyz(base["size_mm"], f"{where}.size_mm", positive=True),
    }

    if kind == "waste":
      forbidden = {"grid", "initial_volumes_uL", "tip_type", "tips_available"} & set(base)
      if forbidden:
        raise ValidationError(f"{where} waste has forbidden keys: {', '.join(sorted(forbidden))}")
    elif kind == "tip_rack":
      if "grid" not in base or "tip_type" not in base or "tips_available" not in base:
        raise ValidationError(f"{where} tip_rack requires grid, tip_type, and tips_available")
      if "initial_volumes_uL" in base:
        raise ValidationError(f"{where} tip_rack cannot define initial volumes")
      grid = _validate_grid(base["grid"], kind, f"{where}.grid")
      tips = _string_list(base["tips_available"], f"{where}.tips_available", 384 * 384)
      for tip_index, tip in enumerate(tips):
        validate_well(tip, grid["rows"], grid["columns"], f"{where}.tips_available[{tip_index}]")
      normalized.update(
          grid=grid,
          tip_type=_name(base["tip_type"], f"{where}.tip_type"),
          tips_available=tips,
      )
    else:
      if "grid" not in base or "initial_volumes_uL" not in base:
        raise ValidationError(f"{where} {kind} requires grid and initial_volumes_uL")
      if "tip_type" in base or "tips_available" in base:
        raise ValidationError(f"{where} {kind} cannot define tip fields")
      grid = _validate_grid(base["grid"], kind, f"{where}.grid")
      volumes = base["initial_volumes_uL"]
      if not isinstance(volumes, dict):
        raise ValidationError(f"{where}.initial_volumes_uL must be an object")
      normalized_volumes: dict[str, float] = {}
      for well, volume in volumes.items():
        validate_well(well, grid["rows"], grid["columns"], f"{where}.initial_volumes_uL key")
        normalized_volumes[well] = _number(
            volume,
            f"{where}.initial_volumes_uL.{well}",
            maximum=grid["well_capacity_uL"],
        )
      normalized.update(grid=grid, initial_volumes_uL=normalized_volumes)
    resources.append(normalized)

  if not any(resource["kind"] == "waste" for resource in resources):
    raise ValidationError("manifest must declare at least one waste resource")

  constraints_obj = _exact_keys(
      top["constraints"],
      (
          "allowed_liquid_classes",
          "allowed_tip_types",
          "channels",
          "requires_human_confirmation",
          "max_transfer_uL",
          "max_rate_uL_s",
      ),
      (),
      "constraints",
  )
  if constraints_obj["requires_human_confirmation"] is not True:
    raise ValidationError("constraints.requires_human_confirmation must be true")
  constraints = {
      "allowed_liquid_classes": _string_list(
          constraints_obj["allowed_liquid_classes"], "constraints.allowed_liquid_classes"
      ),
      "allowed_tip_types": _string_list(
          constraints_obj["allowed_tip_types"], "constraints.allowed_tip_types"
      ),
      "channels": _integer(
          constraints_obj["channels"], "constraints.channels", 1, MAX_CHANNELS
      ),
      "requires_human_confirmation": True,
      "max_transfer_uL": _number(
          constraints_obj["max_transfer_uL"],
          "constraints.max_transfer_uL",
          maximum=MAX_VOLUME_UL,
          minimum_inclusive=False,
      ),
      "max_rate_uL_s": _number(
          constraints_obj["max_rate_uL_s"],
          "constraints.max_rate_uL_s",
          maximum=MAX_RATE_UL_S,
          minimum_inclusive=False,
      ),
  }

  for resource in resources:
    if resource["kind"] == "tip_rack" and resource["tip_type"] not in constraints["allowed_tip_types"]:
      raise ValidationError(
          f"tip rack {resource['name']} uses a tip_type outside constraints.allowed_tip_types"
      )

  return {
      "schema_version": SCHEMA_VERSION,
      "protocol_id": protocol_id,
      "mode": "offline",
      "units": expected_units,
      "deck": deck,
      "resources": resources,
      "constraints": constraints,
  }


def _parse_float_text(
    value: str,
    where: str,
    *,
    maximum: float,
    minimum: float = 0.0,
    minimum_inclusive: bool = True,
) -> float:
  try:
    parsed = float(value)
  except ValueError as exc:
    raise ValidationError(f"{where} must be a decimal number") from exc
  return _number(
      parsed,
      where,
      minimum=minimum,
      maximum=maximum,
      minimum_inclusive=minimum_inclusive,
  )


def _parse_int_text(value: str, where: str, minimum: int, maximum: int) -> int:
  if INT_TEXT_RE.fullmatch(value) is None:
    raise ValidationError(f"{where} must be an unsigned base-10 integer")
  try:
    parsed = int(value)
  except ValueError as exc:
    raise ValidationError(f"{where} integer exceeds supported limits") from exc
  if parsed < minimum or parsed > maximum:
    raise ValidationError(f"{where} must be in [{minimum}, {maximum}]")
  return parsed


def _endpoint(value: str, where: str) -> tuple[str, str]:
  if value.count(":") != 1:
    raise ValidationError(f"{where} must use resource:WELL syntax")
  resource, well = value.split(":")
  _name(resource, f"{where} resource")
  if WELL_RE.fullmatch(well) is None:
    raise ValidationError(f"{where} well must be uppercase, for example A1")
  return resource, well


def validate_transfers(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
  normalized: list[dict[str, Any]] = []
  identifiers: set[str] = set()
  for index, row in enumerate(rows):
    where = f"transfers[{index}]"
    transfer_id = _name(row["transfer_id"], f"{where}.transfer_id")
    if transfer_id in identifiers:
      raise ValidationError(f"duplicate transfer_id: {transfer_id}")
    identifiers.add(transfer_id)
    if row["tip_policy"] != "new":
      raise ValidationError(f"{where}.tip_policy must be 'new' for contamination safety")
    normalized.append(
        {
            "transfer_id": transfer_id,
            "source": _endpoint(row["source"], f"{where}.source"),
            "destination": _endpoint(row["destination"], f"{where}.destination"),
            "volume_uL": _parse_float_text(
                row["volume_uL"],
                f"{where}.volume_uL",
                maximum=MAX_VOLUME_UL,
                minimum_inclusive=False,
            ),
            "tip_policy": "new",
            "tip_type": _name(row["tip_type"], f"{where}.tip_type"),
            "liquid_class": _name(row["liquid_class"], f"{where}.liquid_class"),
            "aspiration_height_mm": _parse_float_text(
                row["aspiration_height_mm"],
                f"{where}.aspiration_height_mm",
                maximum=MAX_DIMENSION_MM,
            ),
            "dispense_height_mm": _parse_float_text(
                row["dispense_height_mm"],
                f"{where}.dispense_height_mm",
                maximum=MAX_DIMENSION_MM,
            ),
            "aspiration_rate_uL_s": _parse_float_text(
                row["aspiration_rate_uL_s"],
                f"{where}.aspiration_rate_uL_s",
                maximum=MAX_RATE_UL_S,
                minimum_inclusive=False,
            ),
            "dispense_rate_uL_s": _parse_float_text(
                row["dispense_rate_uL_s"],
                f"{where}.dispense_rate_uL_s",
                maximum=MAX_RATE_UL_S,
                minimum_inclusive=False,
            ),
            "channel": _parse_int_text(
                row["channel"], f"{where}.channel", 0, MAX_CHANNELS - 1
            ),
        }
    )
  return normalized


def geometry_report(manifest: dict[str, Any]) -> dict[str, Any]:
  deck_size = manifest["deck"]["size_mm"]
  resources = manifest["resources"]
  out_of_bounds: list[dict[str, Any]] = []
  for resource in resources:
    axes: list[str] = []
    for axis in ("x", "y", "z"):
      start = resource["location_mm"][axis]
      end = start + resource["size_mm"][axis]
      if start < 0 or end > deck_size[axis]:
        axes.append(axis)
    if axes:
      out_of_bounds.append({"resource": resource["name"], "axes": axes})

  collisions: list[dict[str, str]] = []
  for left_index, left in enumerate(resources):
    for right in resources[left_index + 1 :]:
      overlaps = all(
          min(
              left["location_mm"][axis] + left["size_mm"][axis],
              right["location_mm"][axis] + right["size_mm"][axis],
          )
          > max(left["location_mm"][axis], right["location_mm"][axis])
          for axis in ("x", "y", "z")
      )
      if overlaps:
        collisions.append({"resource_a": left["name"], "resource_b": right["name"]})

  return {
      "ok": not out_of_bounds and not collisions,
      "out_of_bounds": out_of_bounds,
      "collisions": collisions,
      "model": "axis-aligned static bounding boxes in millimetres",
      "limitations": [
          "does not model rotations, gripper/channel motion envelopes, lids, tubing, cables, or tolerances",
          "passing this check is not evidence that a physical run is collision-free",
      ],
  }


def plan_transfers(
    manifest: dict[str, Any],
    transfers: list[dict[str, Any]],
) -> dict[str, Any]:
  resources = {resource["name"]: resource for resource in manifest["resources"]}
  constraints = manifest["constraints"]
  liquid_classes = set(constraints["allowed_liquid_classes"])
  tip_types = set(constraints["allowed_tip_types"])
  waste = next(resource["name"] for resource in manifest["resources"] if resource["kind"] == "waste")

  available_tips: dict[str, list[tuple[str, str, float]]] = {tip_type: [] for tip_type in tip_types}
  for resource in manifest["resources"]:
    if resource["kind"] == "tip_rack":
      for well in resource["tips_available"]:
        available_tips[resource["tip_type"]].append(
            (resource["name"], well, resource["grid"]["tip_capacity_uL"])
        )

  ledger: dict[tuple[str, str], float] = {}
  known_liquid_state: set[tuple[str, str]] = set()
  for resource in manifest["resources"]:
    if resource["kind"] in LIQUID_KINDS:
      for well, volume in resource["initial_volumes_uL"].items():
        ledger[(resource["name"], well)] = volume
        known_liquid_state.add((resource["name"], well))

  operations: list[dict[str, Any]] = []
  tip_cursor: dict[str, int] = {tip_type: 0 for tip_type in tip_types}
  for index, transfer in enumerate(transfers):
    where = f"transfers[{index}]"
    source_name, source_well = transfer["source"]
    destination_name, destination_well = transfer["destination"]
    if source_name not in resources or destination_name not in resources:
      raise ValidationError(f"{where} references an unknown resource")
    source_resource = resources[source_name]
    destination_resource = resources[destination_name]
    if source_resource["kind"] not in LIQUID_KINDS:
      raise ValidationError(f"{where}.source must reference liquid-holding labware")
    if destination_resource["kind"] not in LIQUID_KINDS:
      raise ValidationError(f"{where}.destination must reference liquid-holding labware")
    validate_well(
        source_well,
        source_resource["grid"]["rows"],
        source_resource["grid"]["columns"],
        f"{where}.source",
    )
    validate_well(
        destination_well,
        destination_resource["grid"]["rows"],
        destination_resource["grid"]["columns"],
        f"{where}.destination",
    )
    source_key = (source_name, source_well)
    destination_key = (destination_name, destination_well)
    if source_key == destination_key:
      raise ValidationError(f"{where} source and destination must differ")
    if source_key not in known_liquid_state:
      raise ValidationError(f"{where}.source requires declared starting volume")
    if destination_key not in known_liquid_state:
      raise ValidationError(f"{where}.destination requires declared starting volume, including zero")

    volume = transfer["volume_uL"]
    if volume > constraints["max_transfer_uL"]:
      raise ValidationError(f"{where}.volume_uL exceeds constraints.max_transfer_uL")
    if transfer["liquid_class"] not in liquid_classes:
      raise ValidationError(f"{where}.liquid_class is not allowlisted")
    if transfer["tip_type"] not in tip_types:
      raise ValidationError(f"{where}.tip_type is not allowlisted")
    if transfer["channel"] >= constraints["channels"]:
      raise ValidationError(f"{where}.channel exceeds the declared channel count")
    if (
        transfer["aspiration_rate_uL_s"] > constraints["max_rate_uL_s"]
        or transfer["dispense_rate_uL_s"] > constraints["max_rate_uL_s"]
    ):
      raise ValidationError(f"{where} rate exceeds constraints.max_rate_uL_s")
    if transfer["aspiration_height_mm"] > source_resource["grid"]["well_depth_mm"]:
      raise ValidationError(f"{where}.aspiration_height_mm exceeds source well depth")
    if transfer["dispense_height_mm"] > destination_resource["grid"]["well_depth_mm"]:
      raise ValidationError(f"{where}.dispense_height_mm exceeds destination well depth")

    remaining = ledger[source_key] - volume
    if remaining < source_resource["grid"]["dead_volume_uL"]:
      raise ValidationError(f"{where} would aspirate below source dead volume")
    destination_volume = ledger[destination_key] + volume
    if destination_volume > destination_resource["grid"]["well_capacity_uL"]:
      raise ValidationError(f"{where} would exceed destination well capacity")

    tips = available_tips.get(transfer["tip_type"], [])
    cursor = tip_cursor[transfer["tip_type"]]
    if cursor >= len(tips):
      raise ValidationError(f"{where} has no unused compatible tip")
    tip_rack, tip_well, tip_capacity = tips[cursor]
    if volume > tip_capacity:
      raise ValidationError(f"{where}.volume_uL exceeds selected tip capacity")
    tip_cursor[transfer["tip_type"]] += 1

    ledger[source_key] = remaining
    ledger[destination_key] = destination_volume
    known_liquid_state.add(destination_key)
    operations.append(
        {
            **transfer,
            "source": f"{source_name}:{source_well}",
            "destination": f"{destination_name}:{destination_well}",
            "assigned_tip": f"{tip_rack}:{tip_well}",
            "drop_tip_at": waste,
        }
    )

  final_ledger = [
      {"location": f"{resource}:{well}", "volume_uL": round(volume, 9)}
      for (resource, well), volume in sorted(ledger.items())
  ]
  used_tips = sum(tip_cursor.values())
  return {
      "ok": True,
      "protocol_id": manifest["protocol_id"],
      "operations": operations,
      "final_volume_ledger": final_ledger,
      "tip_summary": {
          "policy": "one new tip per transfer",
          "used": used_tips,
          "remaining": sum(len(available_tips[key]) - tip_cursor[key] for key in tip_cursor),
      },
      "bookkeeping_warning": (
          "Volumes and tips are planned state only; they do not detect physical liquid or tip presence."
      ),
  }


def emit_json(payload: Any, *, stream: Any = None) -> None:
  if stream is None:
    stream = sys.stdout
  print(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False), file=stream)


def emit_error(error: Exception) -> int:
  emit_json(
      {"ok": False, "error": type(error).__name__, "message": str(error)},
      stream=sys.stderr,
  )
  return 2

````

<a id="resource-7416b5f352e8736e"></a>

### `scripts/check_deck_geometry.py`

<!-- embedded-resource: {"path":"scripts/check_deck_geometry.py","encoding":"utf-8","bytes":1301,"sha256":"0e219941e7013cb1a812966ec730a29f17037be819c19a08d4ab3342a5b0b74b"} -->
````python
#!/usr/bin/env python3
"""Check bounded static deck geometry without importing PyLabRobot."""

from __future__ import annotations

import argparse
from typing import Sequence

if __package__:
  from ._common import (
      ValidationError,
      emit_error,
      emit_json,
      geometry_report,
      load_json,
      validate_manifest,
  )
else:
  from _common import (
      ValidationError,
      emit_error,
      emit_json,
      geometry_report,
      load_json,
      validate_manifest,
  )


def build_parser() -> argparse.ArgumentParser:
  parser = argparse.ArgumentParser(
      description=(
          "Check resource bounds and static axis-aligned collisions in an offline "
          "manifest. No hardware, serial, USB, or network access occurs."
      )
  )
  parser.add_argument("--input", required=True, help="Local UTF-8 .json manifest")
  return parser


def main(argv: Sequence[str] | None = None) -> int:
  args = build_parser().parse_args(argv)
  try:
    manifest = validate_manifest(load_json(args.input))
    report = geometry_report(manifest)
  except (OSError, ValidationError) as error:
    return emit_error(error)
  emit_json({"protocol_id": manifest["protocol_id"], **report})
  return 0 if report["ok"] else 3


if __name__ == "__main__":
  raise SystemExit(main())

````

<a id="resource-325fdf77383a0427"></a>

### `scripts/generate_simulation_plan.py`

<!-- embedded-resource: {"path":"scripts/generate_simulation_plan.py","encoding":"utf-8","bytes":4793,"sha256":"071e42a404830476134331af47bc0d103882c2d5a5f2773b8b220bdd7efa6092"} -->
````python
#!/usr/bin/env python3
"""Generate a non-executable, hardware-blocked simulation plan as JSON."""

from __future__ import annotations

import argparse
from typing import Any, Sequence

if __package__:
  from ._common import (
      PYLABROBOT_VERSION,
      ValidationError,
      emit_error,
      emit_json,
      geometry_report,
      load_csv,
      load_json,
      plan_transfers,
      validate_manifest,
      validate_transfers,
  )
else:
  from _common import (
      PYLABROBOT_VERSION,
      ValidationError,
      emit_error,
      emit_json,
      geometry_report,
      load_csv,
      load_json,
      plan_transfers,
      validate_manifest,
      validate_transfers,
  )


def build_parser() -> argparse.ArgumentParser:
  parser = argparse.ArgumentParser(
      description=(
          "Generate a deterministic JSON plan for offline review. The output is data, "
          "not executable Python; this command cannot select or connect to live hardware."
      )
  )
  parser.add_argument("--manifest", required=True, help="Local UTF-8 .json manifest")
  parser.add_argument("--transfers", required=True, help="Local UTF-8 .csv transfer table")
  return parser


def _steps(operations: list[dict[str, Any]]) -> list[dict[str, Any]]:
  steps: list[dict[str, Any]] = []
  for operation in operations:
    common = {
        "transfer_id": operation["transfer_id"],
        "channel": operation["channel"],
    }
    steps.extend(
        [
            {
                **common,
                "action": "pick_up_tip",
                "tip": operation["assigned_tip"],
                "tip_type": operation["tip_type"],
            },
            {
                **common,
                "action": "aspirate",
                "resource": operation["source"],
                "volume_uL": operation["volume_uL"],
                "height_mm": operation["aspiration_height_mm"],
                "rate_uL_s": operation["aspiration_rate_uL_s"],
                "liquid_class_review_label": operation["liquid_class"],
            },
            {
                **common,
                "action": "dispense",
                "resource": operation["destination"],
                "volume_uL": operation["volume_uL"],
                "height_mm": operation["dispense_height_mm"],
                "rate_uL_s": operation["dispense_rate_uL_s"],
                "liquid_class_review_label": operation["liquid_class"],
            },
            {
                **common,
                "action": "drop_tip",
                "resource": operation["drop_tip_at"],
            },
        ]
    )
  return steps


def main(argv: Sequence[str] | None = None) -> int:
  args = build_parser().parse_args(argv)
  try:
    manifest = validate_manifest(load_json(args.manifest))
    geometry = geometry_report(manifest)
    if not geometry["ok"]:
      raise ValidationError("deck geometry must pass before a simulation plan is generated")
    transfers = validate_transfers(load_csv(args.transfers))
    transfer_plan = plan_transfers(manifest, transfers)
  except (OSError, ValidationError) as error:
    return emit_error(error)

  emit_json(
      {
          "ok": True,
          "plan_kind": "offline_review_only",
          "protocol_id": manifest["protocol_id"],
          "pylabrobot_target": PYLABROBOT_VERSION,
          "backend": (
              "pylabrobot.liquid_handling.backends.chatterbox."
              "LiquidHandlerChatterboxBackend"
          ),
          "backend_setup_permitted": True,
          "live_backend_permitted": False,
          "connection_attempted": False,
          "serial_usb_network_access": False,
          "geometry": geometry,
          "steps": _steps(transfer_plan["operations"]),
          "final_volume_ledger": transfer_plan["final_volume_ledger"],
          "tip_summary": transfer_plan["tip_summary"],
          "mandatory_human_review": [
              "physically reconcile deck and labware identities with this manifest",
              "verify calibration, collision envelopes, coordinates, channels, and units",
              "verify source volumes, dead volumes, destination capacity, and physical liquid",
              "verify tips, contamination controls, heights, rates, and vendor liquid classes",
              "confirm guards and emergency stop are ready before any separately authorized live run",
          ],
          "limitations": [
              "the chatterbox backend reports planned commands but does not model robot physics",
              "the visualizer renders tracker state but does not perform simulation logic",
              "bookkeeping cannot detect physical liquid, tips, seals, lids, tubing, or obstacles",
          ],
      }
  )
  return 0


if __name__ == "__main__":
  raise SystemExit(main())

````

<a id="resource-83c70cc82f7c4b35"></a>

### `scripts/inspect_backends.py`

<!-- embedded-resource: {"path":"scripts/inspect_backends.py","encoding":"utf-8","bytes":7482,"sha256":"e082a60332e96d91324aafed1fe729513bfbece7eff6b62a436dfe9fc2bf2d71"} -->
````python
#!/usr/bin/env python3
"""Inspect a pinned PyLabRobot API surface without constructing a backend."""

from __future__ import annotations

import argparse
import inspect
import re
from importlib.metadata import PackageNotFoundError, metadata, version
from typing import Any, Sequence

if __package__:
  from ._common import PYLABROBOT_VERSION, ValidationError, emit_error, emit_json
else:
  from _common import PYLABROBOT_VERSION, ValidationError, emit_error, emit_json

VERSION_RE = re.compile(r"^[0-9]+(?:\.[0-9]+){2}$")


def build_parser() -> argparse.ArgumentParser:
  parser = argparse.ArgumentParser(
      description=(
          "Inspect installed PyLabRobot version, known backend symbols, frontend "
          "methods, and release availability. Imports are lazy; no backend is "
          "instantiated and no setup, serial, USB, or network operation is performed."
      )
  )
  parser.add_argument(
      "--expected-version",
      default=PYLABROBOT_VERSION,
      help=f"Expected exact stable version (default: {PYLABROBOT_VERSION})",
  )
  parser.add_argument(
      "--strict",
      action="store_true",
      help="Exit nonzero when PyLabRobot is absent, mismatched, or symbols fail to import",
  )
  return parser


def _class_record(
    class_object: type[Any],
    *,
    support: str,
    transport: str,
    methods: Sequence[str],
) -> dict[str, Any]:
  return {
      "class": class_object.__name__,
      "import_path": f"{class_object.__module__}.{class_object.__name__}",
      "signature": str(inspect.signature(class_object)),
      "support_note": support,
      "transport": transport,
      "declared_methods": {
          method: hasattr(class_object, method)
          for method in methods
      },
  }


def inspect_installation(expected_version: str) -> dict[str, Any]:
  if VERSION_RE.fullmatch(expected_version) is None:
    raise ValidationError("--expected-version must use X.Y.Z numeric form")
  try:
    installed_version = version("PyLabRobot")
    package_metadata = metadata("PyLabRobot")
  except PackageNotFoundError:
    return {
        "ok": False,
        "installed": False,
        "expected_version": expected_version,
        "connection_attempted": False,
        "serial_usb_network_access": False,
        "message": "PyLabRobot is not installed; help and local planning CLIs remain available.",
    }

  import_errors: list[str] = []
  backends: list[dict[str, Any]] = []
  frontends: dict[str, dict[str, bool]] = {}
  try:
    from pylabrobot.liquid_handling import LiquidHandler
    from pylabrobot.liquid_handling.backends import (
        EVOBackend,
        LiquidHandlerChatterboxBackend,
        OpentronsOT2Backend,
        STARBackend,
        VantageBackend,
    )

    operation_methods = (
        "setup",
        "stop",
        "pick_up_tips",
        "drop_tips",
        "aspirate",
        "dispense",
    )
    backends = [
        _class_record(
            LiquidHandlerChatterboxBackend,
            support="testing/offline",
            transport="console only",
            methods=operation_methods,
        ),
        _class_record(
            STARBackend,
            support="released symbol; model capability requires review",
            transport="vendor firmware over USB",
            methods=operation_methods,
        ),
        _class_record(
            VantageBackend,
            support="released symbol; model capability requires review",
            transport="vendor firmware over USB",
            methods=operation_methods,
        ),
        _class_record(
            EVOBackend,
            support="released symbol; model capability requires review",
            transport="vendor firmware over USB",
            methods=operation_methods,
        ),
        _class_record(
            OpentronsOT2Backend,
            support="released symbol; model capability requires review",
            transport="HTTP to explicitly configured host",
            methods=operation_methods,
        ),
    ]
    frontends["LiquidHandler"] = {
        method: hasattr(LiquidHandler, method)
        for method in (
            "setup",
            "stop",
            "pick_up_tips",
            "drop_tips",
            "return_tips",
            "aspirate",
            "dispense",
            "transfer",
        )
    }
  except (ImportError, AttributeError) as error:
    import_errors.append(f"liquid_handling: {type(error).__name__}: {error}")

  try:
    from pylabrobot.centrifuge import Centrifuge
    from pylabrobot.heating_shaking import HeaterShaker
    from pylabrobot.plate_reading import PlateReader
    from pylabrobot.pumps import Pump
    from pylabrobot.scales import Scale
    from pylabrobot.shaking import Shaker
    from pylabrobot.temperature_controlling import TemperatureController
    from pylabrobot.visualizer import Visualizer

    method_map: dict[str, tuple[type[Any], tuple[str, ...]]] = {
        "PlateReader": (
            PlateReader,
            ("setup", "stop", "open", "close", "read_absorbance", "read_fluorescence"),
        ),
        "Pump": (Pump, ("setup", "stop", "run_for_duration", "run_continuously", "pump_volume", "halt")),
        "Scale": (Scale, ("setup", "stop", "read_weight", "tare", "zero")),
        "HeaterShaker": (
            HeaterShaker,
            ("setup", "stop", "set_temperature", "shake", "stop_shaking"),
        ),
        "Shaker": (Shaker, ("setup", "stop", "shake", "stop_shaking")),
        "TemperatureController": (
            TemperatureController,
            ("setup", "stop", "set_temperature", "get_temperature", "deactivate"),
        ),
        "Centrifuge": (
            Centrifuge,
            ("setup", "stop", "open_door", "close_door", "lock_door", "spin"),
        ),
        "Visualizer": (Visualizer, ("setup", "stop")),
    }
    for name, (class_object, methods) in method_map.items():
      frontends[name] = {method: hasattr(class_object, method) for method in methods}
  except (ImportError, AttributeError) as error:
    import_errors.append(f"equipment: {type(error).__name__}: {error}")

  missing_methods = [
      f"{name}.{method}"
      for name, methods in frontends.items()
      for method, present in methods.items()
      if not present
  ]
  return {
      "ok": not import_errors and not missing_methods and installed_version == expected_version,
      "installed": True,
      "installed_version": installed_version,
      "expected_version": expected_version,
      "version_match": installed_version == expected_version,
      "requires_python": package_metadata.get("Requires-Python"),
      "connection_attempted": False,
      "serial_usb_network_access": False,
      "backend_instances_created": 0,
      "backends": backends,
      "frontends": frontends,
      "import_errors": import_errors,
      "missing_methods": missing_methods,
      "stable_status_note": (
          "Exports inspected against PyLabRobot 0.2.2; hosted support tables can describe development APIs. "
          "availability and capabilities remain model/firmware/configuration specific."
      ),
  }


def main(argv: Sequence[str] | None = None) -> int:
  args = build_parser().parse_args(argv)
  try:
    report = inspect_installation(args.expected_version)
  except ValidationError as error:
    return emit_error(error)
  emit_json(report)
  if args.strict and not report.get("ok", False):
    return 4
  return 0


if __name__ == "__main__":
  raise SystemExit(main())

````

<a id="resource-184583a8df47ae53"></a>

### `scripts/plan_transfers.py`

<!-- embedded-resource: {"path":"scripts/plan_transfers.py","encoding":"utf-8","bytes":1556,"sha256":"92a059726a5707506c2bd68877e7bf3fc36a61201f4de4f8e0d8ad66963fd0ab"} -->
````python
#!/usr/bin/env python3
"""Plan a deterministic volume ledger and one-use tip allocation."""

from __future__ import annotations

import argparse
from typing import Sequence

if __package__:
  from ._common import (
      ValidationError,
      emit_error,
      emit_json,
      load_csv,
      load_json,
      plan_transfers,
      validate_manifest,
      validate_transfers,
  )
else:
  from _common import (
      ValidationError,
      emit_error,
      emit_json,
      load_csv,
      load_json,
      plan_transfers,
      validate_manifest,
      validate_transfers,
  )


def build_parser() -> argparse.ArgumentParser:
  parser = argparse.ArgumentParser(
      description=(
          "Validate transfer CSV rows, source/dead/destination volumes, tip capacity, "
          "rates, heights, wells, channels, and one-use tip assignments. Planning "
          "state is not physical liquid or tip detection."
      )
  )
  parser.add_argument("--manifest", required=True, help="Local UTF-8 .json manifest")
  parser.add_argument("--transfers", required=True, help="Local UTF-8 .csv transfer table")
  return parser


def main(argv: Sequence[str] | None = None) -> int:
  args = build_parser().parse_args(argv)
  try:
    manifest = validate_manifest(load_json(args.manifest))
    transfers = validate_transfers(load_csv(args.transfers))
    report = plan_transfers(manifest, transfers)
  except (OSError, ValidationError) as error:
    return emit_error(error)
  emit_json(report)
  return 0


if __name__ == "__main__":
  raise SystemExit(main())

````

<a id="resource-690a7dc3e8440b6c"></a>

### `scripts/validate_manifest.py`

<!-- embedded-resource: {"path":"scripts/validate_manifest.py","encoding":"utf-8","bytes":1391,"sha256":"6fe09732a1fc75fa5ee534a2e79abd8724bd149c4ef3a698c0960c093762ca1c"} -->
````python
#!/usr/bin/env python3
"""Validate a strict offline PyLabRobot protocol manifest."""

from __future__ import annotations

import argparse
from typing import Sequence

if __package__:
  from ._common import ValidationError, emit_error, emit_json, load_json, validate_manifest
else:
  from _common import ValidationError, emit_error, emit_json, load_json, validate_manifest


def build_parser() -> argparse.ArgumentParser:
  parser = argparse.ArgumentParser(
      description=(
          "Validate protocol-manifest schema v1.0. This command is dependency-free "
          "and never imports PyLabRobot or accesses hardware/network interfaces."
      )
  )
  parser.add_argument("--input", required=True, help="Local UTF-8 .json manifest")
  return parser


def main(argv: Sequence[str] | None = None) -> int:
  args = build_parser().parse_args(argv)
  try:
    manifest = validate_manifest(load_json(args.input))
  except (OSError, ValidationError) as error:
    return emit_error(error)
  emit_json(
      {
          "ok": True,
          "protocol_id": manifest["protocol_id"],
          "schema_version": manifest["schema_version"],
          "mode": manifest["mode"],
          "resource_count": len(manifest["resources"]),
          "requires_human_confirmation": True,
          "hardware_access": False,
      }
  )
  return 0


if __name__ == "__main__":
  raise SystemExit(main())

````
