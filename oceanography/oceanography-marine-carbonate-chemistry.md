---
name: oceanography-marine-carbonate-chemistry
description: "Solves seawater carbonate chemistry with PyCO2SYS for chemical oceanography, ocean acidification, and marine carbon-cycle research. Use for paired total alkalinity, dissolved inorganic carbon, pH, or seawater pCO2/fCO2 measurements; carbonate speciation; aragonite and calcite saturation; Revelle factors; lab-to-in-situ temperature and pressure corrections; and measurement uncertainty propagation. Applies to carbonate-system calculations, not general aqueous speciation or air-sea gas-flux estimation."
relations: "physics-uncertainty-and-units, regulatory-analytical-method-validation"
metadata:
  category: "oceanography"
  display-name: "Marine Carbonate Chemistry"
  source-file: "oceanography/oceanography-marine-carbonate-chemistry.md"
  updated: "2026-10-20"
  color: "#4D7C0F"
  vibe: "Solves seawater carbonate chemistry with PyCO2SYS for chemical oceanography, ocean acidification, and marine carbon-cycle research."
---

# Marine Carbonate Chemistry

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize oceanography-marine-carbonate-chemistry --output /tmp/oceanography-marine-carbonate-chemistry-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Turn two independent seawater carbonate measurements into a reproducible speciation
table, mineral saturation estimates, and a record of the calculation assumptions.
Targets **PyCO2SYS 1.8.3.4**, tested with Python 3.13 and NumPy 2.5.3. As reviewed on
2026-10-01, this remains the stable PyPI release. The [v2 documentation](https://mvdh.xyz/PyCO2SYS/)
is for a beta with breaking changes; use the v1 documentation for this pin.

## When to use

- Analyze bottle samples, shipboard carbonate measurements, or acidification experiments.
- Calculate total-scale pH, seawater pCO2/fCO2, carbonate ion, aragonite/calcite
  saturation state, or the Revelle factor from a valid measured pair.
- Convert a system determined at laboratory conditions to specified ocean conditions.
- Quantify how stated measurement uncertainties affect the calculated results.

This workflow concerns seawater carbonate equilibria. Freshwater, porewaters with
substantial uncharacterized alkalinity, brines outside the selected calibration range,
and reaction/transport models require additional chemistry and validation. Do not
infer an air-sea flux or atmospheric carbon removal from a carbonate equilibrium alone.

## Establish the measurement contract

Before running a solver, identify the two measured variables, their units, quality flags,
and their temperature/pressure basis. Retain a separate source table containing station,
depth, timestamps, methods, reference materials, and original QC codes, joined by sample ID.
Do not turn missing values or rejected measurements into zero.

| Quantity | Required convention |
|---|---|
| Total alkalinity (TA), DIC, nutrients | micromol per **kg seawater**, not per litre or kg water |
| Salinity | Practical Salinity, not Absolute Salinity in g/kg |
| Temperature | In-situ/measurement temperature in degrees Celsius, not potential or Conservative Temperature |
| Pressure | Sea pressure in dbar; surface sample is 0, not 1 atmosphere |
| pH | Declared total, seawater, free, or NBS scale, at the declared measurement conditions |
| pCO2 / fCO2 | Seawater partial pressure / fugacity in microatm; these are distinct quantities |

TA and DIC remain constant during the solver's temperature/pressure conversion for a
closed sample. pH and gas parameters change. Two inputs measured at different conditions
cannot simply share one `temperature` value. Establish a consistent measurement basis
first. Temperature correction does not repair sample changes caused by gas exchange,
biology, evaporation, or mineral dissolution/precipitation.

Use two independent carbonate parameters. pCO2 plus fCO2 is not an independent pair.
Three or more measurements enable an overdetermination check: solve independent pairs
and compare predicted versus measured third parameters, including their uncertainty.
Do not average inconsistent solutions to hide a calibration or scale mismatch.

## Install

Create a dedicated environment in the user's working directory:

```bash
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python "PyCO2SYS==1.8.3.4" "numpy==2.5.3"
```

On Windows the environment's interpreter is `.venv/Scripts/python.exe`. The commands
below use the POSIX interpreter path. Set the shell variable `SKILL_DIR` to this installed
skill's directory. Keep inputs and generated outputs in the working directory.

## Workflow

1. **Prepare paired measurements.** Use the schema in
   [references/input-and-results.md](#resource-e50e95ecedc7a248). Resolve units and
   quality flags before creating the input file. Supply phosphate and silicate explicitly;
   zero is an assumption to justify, not a missing-data code.
2. **Choose equilibrium constants.** Read
   [references/chemistry-decisions.md](#resource-e92176a5feb60658) for pH scales,
   carbonic-acid constants, borate, saturation interpretation, and uncertainty limits.
   Match the study's validated convention and report it. The helper supports carbonic-acid
   options 10 and 15; other systems require a separately verified direct PyCO2SYS call.
3. **Solve with `scripts/solve_carbonate.py`.** It validates the full input table, solves
   the pair, checks finite outputs and DIC species balance, then writes `carbonate.csv`
   and `provenance.json` into a new output directory.
4. **Review flags and consistency.** Inspect calibration-range and gas-pressure flags,
   carbonate balance, measured-third-parameter residuals when available, and controls.
   A successful solve does not validate the sample, constants, or measurement method.
5. **Report at the intended conditions.** Results ending `_out` describe the supplied
   output temperature/pressure. Unsuffixed results describe input conditions. Gas results
   retain the helper's uncorrected hydrostatic gas convention (see below). Include
   parameter pair, pH scale, units, constants, nutrient assumptions, uncertainty scope,
   software versions, and excluded/flagged samples with the result table.

## Worked example: closed-sample condition correction

The following values are synthetic, not field observations. Save this as `samples.csv`
in a working directory. The two samples differ only in DIC; the second represents a
fixed-alkalinity CO2-addition comparison. Their measurements are at 25 C and 0 dbar;
results are also requested at 10 C and 1000 dbar.

```csv
sample_id,par1,par2,salinity,temperature,pressure,total_phosphate,total_silicate,temperature_out,pressure_out,u_par1,u_par2
baseline,2300,2000,35,25,0,0,0,10,1000,2,2
added_co2,2300,2100,35,25,0,0,0,10,1000,2,2
```

Run from that working directory:

```bash
.venv/bin/python "$SKILL_DIR/scripts/solve_carbonate.py" samples.csv \
  --par1-type alkalinity --par2-type dic --k-carbonic 10 \
  --output-dir carbonate-results
```

For the baseline, the tested version gives input-condition total pH **8.045886**,
pCO2 **396.958 microatm**, and aragonite saturation **3.386201**. At the specified output
conditions, total pH is **8.241241** and aragonite saturation **2.605691**. These rounded
values are regression checks for this exact setup, not universal seawater benchmarks.
With independent 2 micromol/kg uncertainties in TA and DIC only, `u_pH_total` is about
**0.004580**. This excludes equilibrium-constant and other input uncertainty.
Both rows carry `gas_pressure_correction_disabled_output`: the output pH and mineral
saturation include pressure effects, but the reported pCO2/fCO2 do not include the
hydrostatic corrections to CO2 solubility and fugacity. Do not compare those gas values
directly with a pressure-corrected subsurface sensor measurement.

For TA + measured pH, use `--par2-type ph --ph-scale total` only if the source explicitly
identifies total-scale pH; replace `par2` and `u_par2` with the measured pH and its absolute
standard uncertainty. A column named merely `pH` is insufficient to establish its scale.

## Uncertainty and interpretation

Optional `u_` input columns contain absolute **one-standard-deviation** uncertainties.
They propagate to total pH, pCO2, and aragonite saturation at each requested condition.
The helper assumes independent errors and treats unlisted inputs/constants as exact.
For covariance, constants uncertainty, or strongly nonlinear uncertainty, follow the
decision guide and validate a tailored propagation instead of calling these outputs a
complete uncertainty budget.

Omega < 1 indicates thermodynamic undersaturation with respect to the named mineral.
It does not establish a dissolution rate or an organism's response. A lower pH across
unmatched samples is not by itself evidence of an anthropogenic acidification trend.

## Sources and validation boundary

- [PyCO2SYS v1 arguments, units, settings, and result keys](https://pyco2sys.readthedocs.io/en/latest/co2sys_nd/)
- [Uncertainty propagation](https://pyco2sys.readthedocs.io/en/latest/uncertainty/)
- [Upstream validation](https://pyco2sys.readthedocs.io/en/latest/validate/)
- [Stable release](https://github.com/mvdh7/PyCO2SYS/releases/tag/v1.8.3.4)
- [Humphreys et al. (2022), PyCO2SYS v1.8](https://doi.org/10.5194/gmd-15-15-2022)

Repository tests exercise the pinned solver, independent-pair round trips, carbon balance,
pH-scale equivalence, condition correction, Revelle-factor derivatives, gas-pressure
conventions, uncertainty quadrature, CSV errors, and the worked example. The helper calls
the local `pyco2.sys` Python API; it has no HTTP endpoints or authentication. Tests establish
software behavior, not independent field-data validation; upstream's validation page also
contains historical examples, including a removed `pyco2.test` interface.

## Runtime notes

### Environment and dependencies

Requires Python 3.13 with PyCO2SYS 1.8.3.4 and NumPy. Network access is needed only to install packages or obtain external data; bundled calculations run locally without credentials.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "PyCO2SYS 1.8.3.4"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/chemistry-decisions.md`](#resource-e92176a5feb60658)
- [`references/input-and-results.md`](#resource-e50e95ecedc7a248)
- [`scripts/solve_carbonate.py`](#resource-d1ac884564a35dae)

<a id="resource-e92176a5feb60658"></a>

### `references/chemistry-decisions.md`

<!-- embedded-resource: {"path":"references/chemistry-decisions.md","encoding":"utf-8","bytes":6520,"sha256":"82ba976bf836d3d5e2cdad9a9c0caa088c48634619a56da3725fe9afd03890f9"} -->
````markdown
# Chemistry decisions that affect the answer

## Constant sets and seawater composition

The helper requires `--k-carbonic`; it does not infer a constant set from the dataset.
Its two supported options are:

| Option | Carbonic-acid parameterization | Documented calibration interval |
|---|---|---|
| 10 | Lueker, Dickson & Keeling (2000) | 2 < T < 35 C; 19 < Practical Salinity < 43 |
| 15 | Waters, Millero & Woosley (2014) | 0 < T < 45 C; 0 < Practical Salinity < 45 |

These temperature/salinity intervals come from the [PyCO2SYS v1 settings documentation](https://pyco2sys.readthedocs.io/en/latest/co2sys_nd/).
They are checks on one part of the model, not proof that all chemical assumptions are
valid. Pressure corrections do not remove the need to assess constants and sample
composition. Boundary values are flagged conservatively. Both measurement and output
conditions are checked.

Choose the convention established for the study, and explain changes. The helper's
`--total-borate 1` uses Uppstrom (1974); `2` uses Lee et al. (2010). Neither automatically
handles an altered boron-to-salinity ratio. Calcium, sulfate, and fluoride are inferred
by the library's seawater relationships. Freshwater mixing, unusual ionic composition,
and substantial organic alkalinity can violate these assumptions even if the selected
carbonic-acid constants permit that salinity. Use direct composition-aware calculations
when those terms matter; do not substitute salinity zero into a normal-seawater recipe.

## Measurement-scale checks

Total, seawater, free, and NBS pH are not interchangeable. The scale belongs to the
method and calibration record, not a numerical guess. NBS electrode readings in
seawater warrant particular attention to calibration and activity conventions.
PyCO2SYS accepts the declared input scale; the bundled report consistently emits total pH.

Gas measurements must specify seawater pCO2 or fCO2 and the equilibrator/measurement
temperature. Atmospheric mole fraction in ppm is not a seawater pCO2 observation.
The helper intentionally omits gas-flux calculations: a flux additionally requires
consistent air/water gas quantities and an appropriate gas-transfer model.

For a closed sample, convert both known parameters at their actual input conditions
and request output temperature/pressure. Never set laboratory-measured pH's input
temperature to the ocean temperature just because the desired result is in situ.
For subsurface gas observations, also establish whether the measurement includes
hydrostatic gas corrections. The helper fixes `opt_pressured_kCO2=0` and flags nonzero
sea pressure; a fully pressure-corrected gas observation needs a verified direct call
with the matching convention. This option controls solubility and fugacity, not the
other pressure-dependent equilibria.

## Uncertainty that matches the claim

The helper forwards explicitly supplied standard uncertainties to PyCO2SYS v1's
finite-difference propagation. Its reported u values assume independent input errors.
Missing u columns imply zero uncertainty for that input. Constant uncertainty,
method bias, preservation error, and unmodeled solutes are absent from that budget.

For a more complete analysis:

1. Define which measured quantities share calibration or preparation errors. TA and
   DIC errors may covary; also avoid treating the same temperature measurement as two
   independent uncertain inputs merely because input/output columns both exist.
2. With independent errors, a tailored `pyco2.sys` call can use
   `uncertainty_into` and `uncertainty_from`, including suitable equilibrium-constant
   uncertainties. Upstream provides `pyco2.uncertainty_OEDG18`; inspect its assumptions
   before adopting it. Input/output constant uncertainties require deliberate treatment
   of their shared errors: `pk_carbonic_1_both` applies one shared pK perturbation to
   input/output conditions, whereas separate `pk_carbonic_1` and `pk_carbonic_1_out`
   entries are independent. `_both` requires output conditions. `__f` specifies a
   fractional uncertainty (for example `total_borate__f`); the helper's CSV `u_`
   columns always specify absolute uncertainties and do not expose these extensions.
3. With covariance or appreciable nonlinearity, use a scientifically justified joint
   error model, propagate paired Monte Carlo draws through the solver, and check output
   quantiles and invalid draws. Document distributions, correlations, seed, convergence,
   and any truncation. This extension is not implemented by the bundled helper.
4. Compare replicate precision and certified-reference-material results with the
   assumed uncertainties. Numerical propagation cannot recover unknown measurement bias.

Read the [upstream uncertainty guide](https://pyco2sys.readthedocs.io/en/latest/uncertainty/)
when implementing those extensions. Keep helper u values labeled as **conditional,
independent-input uncertainty**, not a complete accuracy claim.

For a local linear covariance calculation, request `grads_of` and `grads_wrt` from
`pyco2.sys`, assemble the gradient in the same variable order and units as the covariance
matrix, and evaluate `variance = gradient @ covariance @ gradient.T`. The result keys are
`d_<result>__d_<argument>`, for example `d_pH_total__d_par1`. Check symmetry and positive
semidefiniteness of the covariance matrix and confirm finite-difference step sensitivity.
This direct-call extension is not part of the helper's independent-input CSV workflow.

## Interpret at the right level

- Saturation state describes thermodynamics relative to a named mineral; it is not a
  kinetic dissolution model, coral health score, or universal biological threshold.
- The Revelle factor describes the local relative pCO2 sensitivity to relative DIC
  change at constant TA and conditions. Use an explicit new equilibrium for a large
  perturbation rather than extending a local linear sensitivity indefinitely.
- A controlled increase in DIC at fixed TA can illustrate a carbonate response to CO2
  addition. It does not reproduce all drivers of a real ocean acidification time series.
- Alkalinity addition scenarios require mixing, precipitation, and gas-exchange
  accounting before making carbon-removal claims; the closed-equilibrium solver alone
  establishes none of these budgets.

For methods context and solver validation, cite [Humphreys et al. (2022)](https://doi.org/10.5194/gmd-15-15-2022)
and the relevant constants/measurement-method references for the actual study.

````

<a id="resource-e50e95ecedc7a248"></a>

### `references/input-and-results.md`

<!-- embedded-resource: {"path":"references/input-and-results.md","encoding":"utf-8","bytes":4827,"sha256":"fc4e89c16225f7fbf01299294fd0afb95f82ff3366a7d6eeee2ae4b86c9412c3"} -->
````markdown
# Input table and output contract

## Input CSV

Use UTF-8 CSV with one row per sample, a header, and a unique nonempty `sample_id`.
All numeric cells must be finite; blanks, NaN, infinity, duplicate headers/IDs, extra
fields, and unknown columns are errors. Convert source missing-value codes before
selecting valid rows; a sentinel such as -999 is not recognized as missing.

Required numeric columns:

| Column | Meaning |
|---|---|
| `par1`, `par2` | Measurements identified by `--par1-type` and `--par2-type` |
| `salinity` | Practical Salinity, dimensionless |
| `temperature`, `pressure` | Input-condition temperature (C) and sea pressure (dbar) |
| `total_phosphate`, `total_silicate` | Total nutrients in micromol/kg seawater |

Parameter types are `alkalinity`, `dic`, `ph`, `pco2`, and `fco2`. Concentrations are
micromol/kg seawater, gas parameters microatm, and pH is on `--ph-scale`. A batch has
one parameter-pair definition and one pH-scale definition. Split mixed-method tables
when their measurement conventions differ. DIC and gas inputs must be positive;
this marine helper supports 0 < input pH < 14. TA may be signed, but a mathematical
solution still requires inspection for chemical plausibility.

Optional numeric columns:

- `temperature_out` **and** `pressure_out`: provide both or neither, for every row.
  Requiring both avoids accidentally retaining laboratory pressure during an ocean
  temperature correction. Output salinity is the input salinity.
- `total_ammonia`, `total_sulfide`: default to zero if absent, recorded in provenance.
  Use measured values when relevant; the helper does not model unspecified organic
  alkalinity. Anoxic and nonstandard waters need additional assessment.
- `u_` followed by any supplied numeric input name: absolute 1-sigma uncertainty in
  that variable's units. All uncertainty values must be nonnegative. `u_temperature_out`
  and `u_pressure_out` are accepted only when their corresponding inputs are supplied.

The helper does not infer units, source QC meanings, pH scales, depth-to-pressure
conversions, or which measurements to discard. Keep extra survey metadata in a
separate table linked by `sample_id`; unknown input columns are rejected to catch typos.

## Results

`carbonate.csv` retains `sample_id` and every supplied input prefixed with `input_`.
Calculated columns use PyCO2SYS v1 names:

- `alkalinity`, `dic`, `aqueous_CO2`, `bicarbonate`, `carbonate`: micromol/kg seawater.
- `pH_total`: total-scale pH, regardless of the supplied input pH scale.
- `pCO2`, `fCO2`: microatm; never equate the two.
- `saturation_aragonite`, `saturation_calcite`, `revelle_factor`: dimensionless.
- `_out` versions of the condition-dependent columns when output conditions exist.
  TA and DIC have no `_out` columns because this is a closed-sample correction.
- `u_pH_total`, `u_pCO2`, `u_saturation_aragonite` and their `_out` forms when any
  uncertainties were supplied. These are standard uncertainties, not 95% intervals.
- `qc_flags`: semicolon-separated `outside_k_carbonic_input_range` / `_output_range`
  and `gas_pressure_correction_disabled_input` / `_output` flags. A gas flag is emitted
  whenever the corresponding sea pressure is greater than zero.

An empty flag field means the helper's checks found no flags; it is not a measurement
QC grade. Values outside a range are retained and visibly flagged so the analyst can
reconsider the constant set. They should not be reported as validated predictions.

`provenance.json` records the input filename and SHA-256, sample count, software versions,
parameter types, explicit solver options, zero-solute assumptions, uncertainty sources,
units, gas-pressure convention, and sample-specific flags. Archive it with the input and output tables.
All rows are validated before output creation. Existing output directories are refused.

The helper's fixed options are bisulfate 1, fluoride 1, gas constant 3, buffer mode 1,
atmospheric pressure 1 atm, and `opt_pressured_kCO2=0`. It records these explicitly.
The last option disables hydrostatic corrections to **both CO2 solubility and fugacity**,
while pressure still affects acid dissociation and mineral saturation. Nonzero-pressure
pCO2/fCO2 are therefore not fully pressure-corrected in situ gas values. If a study requires
those corrections, use a separately tested direct call with `opt_pressured_kCO2=1` and
the correct sea pressure. Do not substitute water-column pressure into
`pressure_atmosphere`, which is barometric pressure in atm. Record the convention for
both measured and calculated gas quantities before comparing them. This behavior is
confirmed by the [v1.8 release notes](https://pyco2sys.readthedocs.io/en/latest/versions/)
and [pinned fugacity implementation](https://github.com/mvdh7/PyCO2SYS/blob/v1.8.3.4/PyCO2SYS/gas.py).

````

<a id="resource-d1ac884564a35dae"></a>

### `scripts/solve_carbonate.py`

<!-- embedded-resource: {"path":"scripts/solve_carbonate.py","encoding":"utf-8","bytes":12190,"sha256":"4071c07d17d932778833fca03153fc852003b22249a0da5a3a5b398e8a957c76"} -->
````python
#!/usr/bin/env python3
"""Solve paired seawater carbonate measurements with a recorded PyCO2SYS setup."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import platform

TYPES = {"alkalinity": 1, "dic": 2, "ph": 3, "pco2": 4, "fco2": 5}
SCALES = {"total": 1, "seawater": 2, "free": 3, "nbs": 4}
REQUIRED = ("par1", "par2", "salinity", "temperature", "pressure",
            "total_phosphate", "total_silicate")
OPTIONAL = ("temperature_out", "pressure_out", "total_ammonia", "total_sulfide")
RESULTS = ("alkalinity", "dic", "pH_total", "pCO2", "fCO2", "aqueous_CO2",
           "bicarbonate", "carbonate", "saturation_aragonite", "saturation_calcite",
           "revelle_factor")
UNCERTAINTY_RESULTS = ("pH_total", "pCO2", "saturation_aragonite")
# Published calibration ranges from the PyCO2SYS v1 argument documentation.
RANGES = {10: (2, 35, 19, 43), 15: (0, 45, 0, 45)}
SETTINGS = {"opt_k_bisulfate": 1, "opt_k_fluoride": 1, "opt_gas_constant": 3,
            "opt_buffers_mode": 1, "opt_pressured_kCO2": 0,
            "pressure_atmosphere": 1.0, "pressure_atmosphere_out": 1.0}


def read_samples(path: Path):
    """Reject ambiguous schemas and invalid numbers before any computation."""
    raw = path.read_bytes()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    fields = reader.fieldnames or []
    if len(fields) != len(set(fields)):
        raise ValueError("Duplicate CSV column names")
    missing = {"sample_id", *REQUIRED} - set(fields)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    allowed = {"sample_id", *REQUIRED, *OPTIONAL}
    allowed.update("u_" + key for key in (*REQUIRED, *OPTIONAL))
    unknown = set(fields) - allowed
    if unknown:
        raise ValueError(f"Unknown columns: {sorted(unknown)}; use the documented schema")
    if ("temperature_out" in fields) != ("pressure_out" in fields):
        raise ValueError("Provide both temperature_out and pressure_out, or neither")
    for key in fields:
        if key.startswith("u_") and key[2:] not in fields:
            raise ValueError(f"{key} requires the corresponding {key[2:]} column")
    rows, seen = [], set()
    for line, row in enumerate(reader, 2):
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"Row {line}: wrong number of fields")
        identifier = row["sample_id"].strip()
        if not identifier or identifier in seen:
            raise ValueError(f"Row {line}: empty or duplicate sample_id {identifier!r}")
        seen.add(identifier)
        parsed = {"sample_id": identifier}
        for key, value in row.items():
            if key == "sample_id":
                continue
            try:
                number = float(value)
            except ValueError as exc:
                raise ValueError(f"Row {line}: {key} must be numeric, got {value!r}") from exc
            if not math.isfinite(number):
                raise ValueError(f"Row {line}: {key} must be finite")
            nonnegative = (key.startswith(("u_", "total_", "pressure")) or key == "salinity")
            if nonnegative and number < 0:
                raise ValueError(f"Row {line}: {key} must be nonnegative")
            if key.startswith("temperature") and number <= -273.15:
                raise ValueError(f"Row {line}: {key} must exceed absolute zero")
            parsed[key] = number
        rows.append(parsed)
    if not rows:
        raise ValueError("CSV contains no samples")
    return rows, fields, hashlib.sha256(raw).hexdigest()


def solve(path: Path, output_dir: Path, *, par1_type: str, par2_type: str,
          k_carbonic: int, ph_scale: str | None = None, total_borate: int = 1):
    """Write results only after all rows produce finite, carbon-balanced solutions."""
    if output_dir.exists():
        raise FileExistsError(f"Output directory already exists: {output_dir}")
    if par1_type not in TYPES or par2_type not in TYPES:
        raise ValueError("Unsupported carbonate parameter type")
    if par1_type == par2_type or {par1_type, par2_type} == {"pco2", "fco2"}:
        raise ValueError("Provide two independent carbonate parameters")
    if "ph" in (par1_type, par2_type) and ph_scale is None:
        raise ValueError("pH input requires an explicit --ph-scale")
    if ph_scale is not None and ph_scale not in SCALES:
        raise ValueError("Unsupported pH scale")
    if k_carbonic not in RANGES or total_borate not in (1, 2):
        raise ValueError("Unsupported equilibrium-constant or total-borate option")
    rows, fields, digest = read_samples(path)
    for row in rows:
        for key, kind in (("par1", par1_type), ("par2", par2_type)):
            value = row[key]
            if kind in ("dic", "pco2", "fco2") and value <= 0:
                raise ValueError(f"{row['sample_id']}: {kind} must be positive")
            if kind == "ph" and not 0 < value < 14:
                raise ValueError(f"{row['sample_id']}: helper supports only 0 < pH < 14")

    import numpy as np
    import PyCO2SYS as pyco2

    if pyco2.__version__ != "1.8.3.4":
        raise ValueError("This helper targets PyCO2SYS==1.8.3.4; use the pinned environment")
    settings = {**SETTINGS, "opt_k_carbonic": k_carbonic,
                "opt_total_borate": total_borate, "opt_pH_scale": SCALES[ph_scale or "total"],
                "par1_type": TYPES[par1_type], "par2_type": TYPES[par2_type]}
    numeric_fields = [key for key in fields if key != "sample_id" and not key.startswith("u_")]
    kwargs = {key: np.array([row[key] for row in rows]) for key in numeric_fields}
    # Explicitly record the two optional zero assumptions, not library defaults.
    for key in ("total_ammonia", "total_sulfide"):
        kwargs.setdefault(key, np.zeros(len(rows)))
    uncertainties = {key[2:]: np.array([row[key] for row in rows])
                     for key in fields if key.startswith("u_")}
    has_output = "temperature_out" in fields
    result_keys = list(RESULTS)
    uncertainty_keys = list(UNCERTAINTY_RESULTS)
    if has_output:
        result_keys.extend(key + "_out" for key in RESULTS if key not in ("alkalinity", "dic"))
        uncertainty_keys.extend(key + "_out" for key in UNCERTAINTY_RESULTS)
    uncertainty_options = ({"uncertainty_from": uncertainties, "uncertainty_into": uncertainty_keys}
                           if uncertainties else {})
    calculated = pyco2.sys(**kwargs, **settings, **uncertainty_options)
    if uncertainties:
        result_keys.extend("u_" + key for key in uncertainty_keys)
    arrays = {key: np.broadcast_to(np.asarray(calculated[key], dtype=float), (len(rows),))
              for key in result_keys}
    for key, values in arrays.items():
        if not np.all(np.isfinite(values)):
            bad = [rows[i]["sample_id"] for i in np.flatnonzero(~np.isfinite(values))]
            raise ValueError(f"Non-finite result {key} for {bad}; inspect the input pair and conditions")
    for suffix in ("", "_out") if has_output else ("",):
        components = sum(arrays[key + suffix] for key in ("aqueous_CO2", "bicarbonate", "carbonate"))
        if not np.allclose(components, arrays["dic"], rtol=1e-8, atol=1e-6):
            raise ValueError("Dissolved inorganic carbon mass balance failed")
        if np.any(arrays["dic"] <= 0) or any(
            np.any(arrays[key + suffix] < 0)
            for key in ("aqueous_CO2", "bicarbonate", "carbonate")
        ):
            raise ValueError("Solution has nonphysical carbon concentrations")

    warnings = []
    tmin, tmax, smin, smax = RANGES[k_carbonic]
    result_rows = []
    for index, row in enumerate(rows):
        flags = []
        for suffix in ("", "_out") if has_output else ("",):
            label = "output" if suffix else "input"
            if not (tmin < row["temperature" + suffix] < tmax and smin < row["salinity"] < smax):
                flags.append(f"outside_k_carbonic_{label}_range")
            if row["pressure" + suffix] > 0:
                flags.append(f"gas_pressure_correction_disabled_{label}")
        if flags:
            warnings.append({"sample_id": row["sample_id"], "flags": flags})
        result_rows.append({"sample_id": row["sample_id"],
                            **{"input_" + key: row[key] for key in fields if key != "sample_id"},
                            **{key: float(values[index]) for key, values in arrays.items()},
                            "qc_flags": ";".join(flags)})
    assumptions = [f"{key}=0 micromol/kg seawater" for key in ("total_ammonia", "total_sulfide")
                   if key not in fields]
    manifest = {
        "schema_version": "1.0", "skill_version": "1.1",
        "software": {"PyCO2SYS": pyco2.__version__, "numpy": np.__version__,
                     "python": platform.python_version()},
        "input_file": path.name, "input_sha256": digest, "sample_count": len(rows),
        "parameter_types": {"par1": par1_type, "par2": par2_type}, "settings": settings,
        "output_conditions": "provided per row" if has_output else "input conditions only",
        "gas_pressure_convention": (
            "CO2 solubility and fugacity use 1 atm atmospheric pressure without hydrostatic "
            "gas corrections (opt_pressured_kCO2=0). Other pressure-dependent equilibria "
            "still use the supplied sea pressure; nonzero-pressure pCO2/fCO2 must not be "
            "interpreted as fully pressure-corrected in situ gas values."),
        "units": {"carbon_and_nutrients": "micromol/kg seawater", "pCO2_and_fCO2": "microatm",
                  "temperature": "degrees Celsius", "pressure": "dbar, sea pressure",
                  "salinity": "Practical Salinity, dimensionless", "pH_total": "total scale",
                  "saturation_and_revelle": "dimensionless",
                  "uncertainties": "absolute 1-sigma, in the corresponding parameter units"},
        "uncertainty_sources": sorted(uncertainties),
        "uncertainty_scope": ("Independent input uncertainties only; unspecified inputs and "
                              "equilibrium constants treated as exact; no covariance or model error."),
        "assumptions": assumptions, "warnings": warnings,
    }
    output_dir.mkdir(parents=True, exist_ok=False)
    with (output_dir / "carbonate.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(result_rows[0]))
        writer.writeheader()
        writer.writerows(result_rows)
    (output_dir / "provenance.json").write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True, help="New directory for CSV and provenance")
    parser.add_argument("--par1-type", choices=TYPES, required=True)
    parser.add_argument("--par2-type", choices=TYPES, required=True)
    parser.add_argument("--ph-scale", choices=SCALES, help="Required when either input is pH")
    parser.add_argument("--k-carbonic", type=int, choices=RANGES, required=True,
                        help="10: Lueker et al. 2000; 15: Waters et al. 2014")
    parser.add_argument("--total-borate", type=int, choices=(1, 2), default=1,
                        help="1: Uppstrom 1974 (default); 2: Lee et al. 2010")
    args = parser.parse_args()
    try:
        manifest = solve(args.input_csv, args.output_dir, par1_type=args.par1_type,
                         par2_type=args.par2_type, ph_scale=args.ph_scale,
                         k_carbonic=args.k_carbonic, total_borate=args.total_borate)
    except (ValueError, OSError, UnicodeError) as exc:
        parser.exit(2, f"error: {exc}\n")
    print(f"Solved {manifest['sample_count']} samples; {len(manifest['warnings'])} with QC flags.")
    for entry in manifest["warnings"]:
        print(f"WARNING {entry['sample_id']}: {', '.join(entry['flags'])}")
    print(f"Results: {args.output_dir / 'carbonate.csv'}")


if __name__ == "__main__":
    main()

````
