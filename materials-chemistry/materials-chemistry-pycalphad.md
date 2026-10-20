---
name: materials-chemistry-pycalphad
description: "Computes finite-temperature CALPHAD equilibria, phase fractions, and phase compositions from thermodynamic TDB databases using pycalphad. Use for alloy phase stability, equilibrium temperature sweeps, tie lines, lever-rule checks, or reproducible phase-fraction calculations with explicit components and mole-fraction conditions."
relations: "materials-chemistry-molecular-dynamics, materials-chemistry-pymatgen, materials-chemistry-rowan"
metadata:
  category: "materials-chemistry"
  display-name: "pycalphad: TDB equilibrium calculations"
  source-file: "materials-chemistry/materials-chemistry-pycalphad.md"
  updated: "2026-10-20"
  color: "#6D28D9"
  vibe: "Computes finite-temperature CALPHAD equilibria, phase fractions, and phase compositions from thermodynamic TDB databases using pycalphad."
---

# pycalphad: TDB equilibrium calculations

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize materials-chemistry-pycalphad --output /tmp/materials-chemistry-pycalphad-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for equilibrium phase fractions and compositions at a fixed bulk elemental mole
composition, specified pressure, and a list of finite temperatures. The bundled helper
executes real pycalphad equilibria, checks mass balance, repeats at greater sampling
density, and exports each stable composition set separately.

Equilibrium is constrained by the selected database, components, phases, and conditions.
It does not predict precipitation rates, retained metastable microstructures, or properties
of phases missing from the database. Successful numerical checks do not establish the
database's experimental accuracy.

## Workflow

1. Identify the TDB's source, license, assessment/publication, valid temperature/pressure
   and composition range, and required elements. Use the user's database for real alloys.
   The bundled [assets/ideal-cu-ni.tdb](#resource-0883f67f5c7a157b) is an original hypothetical
   teaching model, **not an assessed Cu-Ni database**.
2. Inspect database elements and phases. Select the relevant phases deliberately; record
   exclusions because they can turn the calculation into a metastable constrained result.
   Include `VA` where required by sublattice models. Vacancies are not an independent bulk
   mole fraction. Keep coupled order/disorder definitions in the TDB, but do not select
   both partners as separate candidates when the ordered model already includes the
   disordered contribution; the helper rejects such filtered candidate lists.
3. Copy [assets/equilibrium.json](#resource-003857d459811b73). Specify exactly N-1 elemental
   mole fractions and one dependent non-vacancy element. The dependent fraction is
   `1 - sum(independent fractions)`; fractions are not silently normalized. Set K and Pa.
   Convert weight percentages or mass fractions before using this helper.
4. Declare the database temperature interval from its assessment if known, or set
   `database_temperature_range_k` to null if unknown. This is user-supplied evidence,
   not a range automatically inferred from every TDB function. Requests outside a declared
   interval fail. Check pressure and composition validity separately.
5. Run the calculation. Check finite Gibbs energies, phase fractions summing to one,
   reconstructed bulk composition, and stability to doubled `pdens` (phase-constitution
   sampling density). Near transitions, refine temperatures and sampling density further.
6. Deliver phase fractions with their **molar** basis, phase compositions, database hash,
   conditions, excluded phases, and any numerical or assessment limitations.

Read [references/model-and-validation.md](#resource-bcceab7ea330dba6) for the
analytic example, basis conversion, native Model/Workspace/property/plot contracts,
miscibility-gap handling, and convergence limits.

## Execute the tested example

From the collection root:

```bash
uv run --no-project --python 3.12 --with pycalphad==0.11.2 --with numpy==2.5.3 \
  python scripts/equilibrate.py \
  assets/ideal-cu-ni.tdb \
  assets/equilibrium.json equilibrium-result
```

Tested on Python 3.12, pycalphad 0.11.2, and NumPy 2.5.3. Use a new output directory.
All thermodynamic calculations are local; the script does not upload a TDB.

For the supplied hypothetical model at X(Ni)=0.5 and 101325 Pa:

| Temperature | Equilibrium result |
| --- | --- |
| 900 K | FCC_A1 only |
| 1100 K | 0.5 FCC_A1 + 0.5 LIQUID; X(Ni) approximately 0.527307 and 0.472693 respectively |
| 1300 K | LIQUID only |

The suite verifies analytic common-tangent compositions, a noncentral lever-rule case,
Gibbs energy, mass balance, both single-phase limits, and actual same-phase miscibility
gap vertices. These validate the computational workflow, not real Cu-Ni metallurgy.

## Outputs and acceptance

- `report.json`: settings and versions, TDB/settings SHA-256, excluded database phases,
  requested, solver-imposed, and reconstructed bulk compositions, per-temperature
  baseline/refined results, and checks. Experimental validity is not evaluated by the helper.
- `phase-equilibria.csv`: one row per stable vertex per temperature and sampling run,
  including phase name, molar phase fraction, and elemental mole fractions. Its Gibbs
  energy column is the **whole-system molar Gibbs energy**, repeated for each vertex;
  it is not the individual phase energy.

Unused pycalphad vertices have blank names and NaN values; those are omitted. Named
vertices with invalid values cause failure. Multiple vertices with the same phase name
are retained because a miscibility gap can contain two composition sets of one phase.
Vertex indices do not track the same physical phase continuously across temperatures.

In stable 0.11.2, pycalphad clips independent mole fractions to `[1e-10, 1-1e-10]`.
Each result records `solver_bulk_mole_fractions` and the largest absolute difference
from the requested bulk in `composition_condition_adjustment_absolute_error`.
Mass-balance checks still compare against the **requested** composition; a tighter
tolerance can therefore fail at an endpoint. Do not claim exact pure-component or
ultratrace results from a clipped multicomponent calculation.

`all_checks_passed` requires each run's phase-sum and bulk-composition residuals within
`mass_balance_tolerance`, phase totals stable within `phase_fraction_tolerance`, and
system Gibbs energy stable within `gibbs_energy_tolerance_j_per_mol` when `pdens` doubles.
This comparison does not certify the global minimum or track individual composition-set
movement within a same-phase miscibility gap; inspect their exported compositions too.
Failed checks remain visible in the report rather than being relabeled as convergence.

## Boundaries and upstream contracts

The helper handles elemental mole fractions, one composition, one pressure, and up to
1000 explicit positive temperatures. It validates selected phases through pycalphad's
phase-compatibility rules; incompatible or automatically filtered order/disorder phase
sets produce an explicit error. It does not silently remove requested phases.

Charged-species constraints, externally imposed chemical potentials, custom models,
activity reference-state changes, and database optimization require additional modeling
and are outside this helper's tested scope. Do not extrapolate the pedagogical asset to
real material selection or heat-treatment decisions.

- [Equilibrium dataset semantics](https://pycalphad.org/docs/latest/examples/3_High_Throughput_Analysis/2_UsingCalculationResults.html)
- [Phase fractions and composition basis](https://pycalphad.org/docs/latest/examples/2_Computing_Properties/1_PhaseCompositions.html)
- [Equilibrium and sampling API](https://pycalphad.org/docs/latest/api/pycalphad.core.html)
- [Ordering examples](https://pycalphad.org/docs/latest/examples/2_Computing_Properties/4_EquilibriumWithOrdering.html)
- [Stable 0.11.2 source](https://github.com/pycalphad/pycalphad/tree/0.11.2/pycalphad)

Upstream `latest` documentation currently describes 0.11.3 development builds. The
bundled helper and the reference's native examples were exercised against stable
0.11.2 on 2026-10-01; the release's source was checked against the installed wheel.
No remote thermodynamic calculation or database-fetch API is used. `Database` loads a
local path, file-like object, or TDB text; a URL is not a supported download shortcut.

## Runtime notes

### Environment and dependencies

Requires Python 3.12+, pycalphad 0.11.2, and NumPy. Installation needs network access; calculations run locally without credentials. Real-material predictions require a suitable licensed thermodynamic database.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "tested-package-version": "0.11.2"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/equilibrium.json`](#resource-003857d459811b73)
- [`assets/ideal-cu-ni.tdb`](#resource-0883f67f5c7a157b)
- [`references/model-and-validation.md`](#resource-bcceab7ea330dba6)
- [`scripts/equilibrate.py`](#resource-287eb991c73701f2)

<a id="resource-003857d459811b73"></a>

### `assets/equilibrium.json`

<!-- embedded-resource: {"path":"assets/equilibrium.json","encoding":"utf-8","bytes":443,"sha256":"b44ad449b3946ae6becdf20bcde0e3c5e76146cc63b385f2e88a5f80f155ddf9"} -->
````json
{
  "components": ["CU", "NI", "VA"],
  "phases": ["FCC_A1", "LIQUID"],
  "composition_basis": "mole_fraction",
  "dependent_component": "CU",
  "independent_mole_fractions": {"NI": 0.5},
  "temperatures_k": [900.0, 1100.0, 1300.0],
  "pressure_pa": 101325.0,
  "database_temperature_range_k": [298.15, 2000.0],
  "pdens": 500,
  "mass_balance_tolerance": 1e-7,
  "phase_fraction_tolerance": 1e-6,
  "gibbs_energy_tolerance_j_per_mol": 0.01
}

````

<a id="resource-0883f67f5c7a157b"></a>

### `assets/ideal-cu-ni.tdb`

<!-- embedded-resource: {"path":"assets/ideal-cu-ni.tdb","encoding":"utf-8","bytes":640,"sha256":"c860267405f047e098b877d30400560d3cb587b5dd4f6823d3afd860a22d988a"} -->
````text
$ Hypothetical ideal CU-NI model. NOT assessed copper-nickel thermodynamics.
$ G(FCC) = ideal mixing; G(LIQUID) adds (1-x)*(10000-10*T)+x*(12000-10*T).
$ Energies J/mol, T K. Defined range 298.15 to 2000 K. No pressure dependence.
ELEMENT CU FCC_A1 63.546 0 0 !
ELEMENT NI FCC_A1 58.6934 0 0 !
ELEMENT VA VACUUM 0 0 0 !
TYPE_DEFINITION % SEQ * !
PHASE FCC_A1 % 1 1 !
CONSTITUENT FCC_A1 :CU,NI: !
PARAMETER G(FCC_A1,CU;0) 298.15 0; 2000 N !
PARAMETER G(FCC_A1,NI;0) 298.15 0; 2000 N !
PHASE LIQUID % 1 1 !
CONSTITUENT LIQUID :CU,NI: !
PARAMETER G(LIQUID,CU;0) 298.15 10000-10*T; 2000 N !
PARAMETER G(LIQUID,NI;0) 298.15 12000-10*T; 2000 N !

````

<a id="resource-bcceab7ea330dba6"></a>

### `references/model-and-validation.md`

<!-- embedded-resource: {"path":"references/model-and-validation.md","encoding":"utf-8","bytes":10031,"sha256":"d8424550c09d4b9569326097f228a1e4036c34cdba27acbc59c54bf82414c06b"} -->
````markdown
# Composition basis and equilibrium validation

## Original pedagogical database

`assets/ideal-cu-ni.tdb` was written for this skill and is released under the skill's
MIT license. Cu and Ni are labels for a hypothetical ideal binary; there are no fitted
experimental data. The file defines one substitutional sublattice in FCC_A1 and LIQUID,
with no excess mixing terms or pressure dependence. Its functions span 298.15–2000 K.

With x = X(Ni), energies in J/mol, and R in J/(mol K):

- G(FCC_A1) = R T [x ln x + (1-x) ln(1-x)].
- G(LIQUID) = G(FCC_A1) + (1-x)(10000-10T) + x(12000-10T).

At T=1100 K the liquid endmember offsets are -1000 and +1000 J/mol. Equality of both
component chemical potentials gives x_liquid = 1/(1+exp(1000/(RT))) and
x_solid = 1-x_liquid. The phase fraction of solid at bulk x between those endpoints is
(x_bulk-x_liquid)/(x_solid-x_liquid). This is an independent analytic check of the
numerical common tangent, phase compositions, and lever rule. The tests use pycalphad's
R=8.3145 J/(mol K); the listed decimal values are package/model-specific regression values.

The database intentionally lacks realistic heat capacities, lattice stabilities, excess
mixing, magnetic terms, and pressure effects. Its apparent transitions are synthetic.
Do not fit a real experiment to it or replace an assessed database with this example.

## Basis conversions

For measured elemental mass fractions w_i and molar masses M_i, calculate
x_i = (w_i/M_i) / sum_j(w_j/M_j), including the dependent element. Weight percent is
first divided by 100. Store the original composition, molar masses, and converted values
with the run. The helper accepts only the resulting mole fractions and rejects a
`mass_fraction` basis instead of treating weight percent as atomic fraction.

`NP` is a molar phase fraction at total N=1. A mass phase fraction requires each phase's
composition-weighted molar mass: w_phase = NP_phase*M_phase / sum(NP_j*M_j).
Volume fractions require appropriate phase densities or molar volumes as well. Do not
compare molar fractions directly to microscopy area fractions without explaining the
conversion and sampling assumptions.

For this elemental workflow, molar energies and amounts use a mole of non-vacancy
atoms, not a mole of an arbitrary compound formula unit. `Model.GM` is normalized on
that basis; `Model.G` is formula energy and can differ with sublattice site ratios.
Site fractions `v.Y(phase, sublattice_index, species)` are internal degrees of freedom,
not bulk mole fractions. Sublattice indices are zero-based.

The tested conversion API is `v.get_mole_fractions({v.W('NI'): 0.5}, 'CU', db)`;
it uses the TDB elemental masses and returns a condition mapping keyed by `v.X('NI')`.
For the bundled masses, 50 wt% Ni is X(Ni)=0.5198487558, not 0.5. No conversion is
performed by the JSON helper itself.

## Native model, property, and plotting contracts

These examples were executed with pycalphad 0.11.2. Paths below are relative to the
collection root. `Database(path)` parses local thermodynamic data; successful parsing
does not establish that the assessment or every model feature is suitable. Review TDB
warnings rather than suppressing all warnings. `db.elements`, `db.phases`, and each
phase's `constituents`, `sublattices`, and `model_hints` expose the modeled system.

`Model(db, components, phase)` builds a symbolic energy model, not an equilibrium.
`calculate(..., output='GM', T=..., P=..., pdens=...)` samples its phase-constitution
surface. Its `points` columns are ordered internal site fractions: use the model's
`site_fractions` order; do not pass overall alloy compositions as points for a
multisublattice model. In the one-sublattice teaching FCC model only, `[0.5, 0.5]`
coincides with 50:50 bulk composition. `calculate` does not minimize across phases.
Pass sampling options to `equilibrium` or `Workspace` through `calc_opts`, not as
top-level `pdens`; unused equilibrium keyword arguments merely produce a warning.

```python
import numpy as np
from pycalphad import Database, Workspace, variables as v

db = Database('assets/ideal-cu-ni.tdb')
components = ['CU', 'NI', 'VA']
phases = ['FCC_A1', 'LIQUID']
conditions = {v.T: [900, 1100, 1300], v.P: 101325, v.N: 1, v.X('NI'): 0.5}
wks = Workspace(db, components, phases, conditions, calc_opts={'pdens': 500})
temperature = wks.get(v.T)
phase_amounts = wks.get_dict('NP(*)')
gm = wks.get('GM')                  # system molar Gibbs energy, J/mol
x_solid = wks.get(v.X('FCC_A1', 'NI'))
assert np.allclose(temperature, [900, 1100, 1300])
assert np.isfinite(gm).all()
assert np.isnan(x_solid[-1])         # absent solid; NaN is not a failed equilibrium
```

Use `get_dict` when phase multiplicity can change. A request such as `NP(FCC_A1)`
or `X(FCC_A1,NI)` expands to `#1`, `#2`, ... properties for a miscibility gap; `get`
can consequently return a list of arrays rather than one array. Preserve those sets
and only sum their amounts when a total phase-name fraction is intended. Suffixes
identify solver composition sets, not permanent ordered/disordered identities.
Inspect compositions and site fractions before assigning physical labels. Property
arrays squeeze singleton condition axes; use `wks.condition_axis_order` for grids.

`GM` and `HM` are J/mol; `SM` and `CPM` are J/(mol K). A phase-qualified property,
such as `GM(FCC_A1)`, is that stable composition set's property, whereas unqualified
`GM` is phase-amount-weighted. `CPM` differentiates the model at fixed constitution;
`wks.get('HM.T')` differentiates equilibrium enthalpy as temperature changes, including
phase amounts and internal relaxation. They need not agree. At 1100 K the hypothetical
two-phase example has `CPM=0` but `HM.T` approximately 1005.08 J/(mol K), matching a
small central difference of equilibrium enthalpy. Derivatives at phase boundaries or
invariant points require special care; a finite derivative is not a latent-heat integral.

For a small binary phase diagram, the current top-level `binplot` uses the mapping API:

```python
import matplotlib.pyplot as plt
from pycalphad import binplot

ax, strategy = binplot(
    db, components, phases,
    {v.T: (900, 1300, 100), v.P: 101325, v.N: 1, v.X('NI'): (0.3, 0.7, 0.1)},
    return_strategy=True,
)
ax.set_title('Hypothetical ideal binary; not assessed Cu-Ni')
ax.figure.savefig('hypothetical-binary.png', dpi=150, bbox_inches='tight')
plt.close(ax.figure)
```

The default return is an Axes; `return_strategy=True` returns `(Axes, BinaryStrategy)`.
Pass plot options in `plot_kwargs`; other keywords configure the mapper. `binplot`
requires one varying composition and one varying potential coordinate. A fixed-bulk
temperature sweep is better plotted directly from `Workspace` properties or the CSV.
For `equilibrium`/`Workspace`, a tuple is `(start, stop, step)` with an excluded stop;
a list is explicit values. Mapping uses tuple bounds and increments to follow phase
boundaries, not just a Cartesian equilibrium grid. A smooth plot alone does not
validate all stable fields; check representative points and refine difficult boundaries.

Official sources checked for these contracts:

- [Stable Model and variables source](https://github.com/pycalphad/pycalphad/tree/0.11.2/pycalphad)
- [Stable Workspace and composition conditions](https://github.com/pycalphad/pycalphad/tree/0.11.2/pycalphad/core)
- [Stable property framework](https://github.com/pycalphad/pycalphad/tree/0.11.2/pycalphad/property_framework)
- [Stable mapping compatibility API](https://github.com/pycalphad/pycalphad/blob/0.11.2/pycalphad/mapping/compat_api.py)
- [Current property and ordering workflow](https://pycalphad.org/docs/latest/examples/2_Computing_Properties/4_EquilibriumWithOrdering.html)

## Phase selection and solver checks

`VA` supports vacancy sublattices and is omitted from overall elemental mass balance.
Select actual elements present in the database. A required vacancy or other constituent
missing from every active species in one sublattice can make a phase unavailable.
The helper rejects phase lists that pycalphad filters, including redundant coupled
order/disorder selections, so the agent can review rather than silently alter them.

Excluding a phase can lower the number of stable phases and change apparent solubility.
An excluded phase list is therefore scientific provenance. Preserve each composition
set in miscibility gaps: summing fractions by phase name is useful for totals but loses
the two distinct tie-line endpoints. Never use a vertex index as a persistent phase ID.

Mass balance, phase-sum checks, and finite Gibbs energy are necessary but not sufficient.
Doubled `pdens` only tests one initialization-density change. Repeat with more density,
inspect nearby conditions, compare alternative candidate phase sets, or use a trusted
reference calculation when the result affects a scientific conclusion. Degenerate phase
fractions at invariant points may be nonunique even when Gibbs energies agree. The
helper's flags should be interpreted with that thermodynamic context.

The native regression suite also loads the small `alni_dupin_2001.tdb` shipped in
pycalphad 0.11.2, checks order/disorder filtering, and verifies an Al-Ni equilibrium
point at 1000 K and X(Al)=0.25. That is a release integration check, not independent
experimental validation of the database. No proprietary database is bundled or used.

Parameter uncertainty is separate from numerical sampling sensitivity. Without an
assessment's covariance/posterior or another justified uncertainty model, doubled
`pdens` cannot yield confidence intervals. Database coverage, omitted phases, reference
states, and extrapolation can dominate errors even when two numerical runs agree.

Preserve the actual TDB with the output under its licensing terms. A SHA-256 identifies
bytes but does not document assessment quality, reference-state conventions, or the
validity range. Include the database authors' citation and uncertainty/coverage limits
in the final scientific report.

````

<a id="resource-287eb991c73701f2"></a>

### `scripts/equilibrate.py`

<!-- embedded-resource: {"path":"scripts/equilibrate.py","encoding":"utf-8","bytes":11112,"sha256":"f69618d7831c35a02c287ace6ea2a26d3868a785af5b97974c7271da63031885"} -->
````python
#!/usr/bin/env python3
"""Compute TDB-based equilibria at one bulk mole composition over temperatures."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pycalphad as pc
from pycalphad import variables as v
from pycalphad.core.utils import filter_phases, unpack_species


def finite(value, name, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not np.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if positive and value <= 0:
        raise ValueError(f"{name} must be positive")
    return float(value)


def validate(db, settings):
    keys = {"components", "phases", "composition_basis", "dependent_component", "independent_mole_fractions",
            "temperatures_k", "pressure_pa", "database_temperature_range_k", "pdens",
            "mass_balance_tolerance", "phase_fraction_tolerance", "gibbs_energy_tolerance_j_per_mol"}
    if set(settings) != keys:
        raise ValueError(f"Missing settings: {sorted(keys-set(settings))}; unknown: {sorted(set(settings)-keys)}")
    for key in ("components", "phases"):
        values = settings[key]
        if not isinstance(values, list) or not values or any(not isinstance(s, str) for s in values) or len(set(values)) != len(values):
            raise ValueError(f"{key} must be a nonempty list of unique names")
    comps = settings["components"]
    phases = settings["phases"]
    if set(comps) - db.elements:
        raise ValueError(f"Components absent from database elements: {sorted(set(comps) - db.elements)}")
    if set(phases) - set(db.phases):
        raise ValueError(f"Unknown phases: {sorted(set(phases) - set(db.phases))}")
    active = filter_phases(db, unpack_species(db, comps), phases)
    if set(active) != set(phases):
        raise ValueError(f"Incompatible or order-disorder-filtered phases: {sorted(set(phases) - set(active))}")
    if settings["composition_basis"] != "mole_fraction":
        raise ValueError("Only elemental mole_fraction conditions are accepted; convert mass fractions explicitly")
    material = set(comps) - {"VA"}
    dependent = settings["dependent_component"]
    if dependent not in material:
        raise ValueError("dependent_component must be a non-vacancy selected element")
    fractions = settings["independent_mole_fractions"]
    if not isinstance(fractions, dict) or set(fractions) != material - {dependent}:
        raise ValueError("Specify exactly one mole fraction for each nondependent, non-vacancy component")
    fractions = {name: finite(value, name) for name, value in fractions.items()}
    if any(value < 0 or value > 1 for value in fractions.values()) or sum(fractions.values()) > 1:
        raise ValueError("Mole fractions must be in [0,1] and sum to at most one")
    bulk = {**fractions, dependent: 1 - sum(fractions.values())}
    temperatures = settings["temperatures_k"]
    if not isinstance(temperatures, list) or not temperatures or len(temperatures) > 1000:
        raise ValueError("temperatures_k must contain between 1 and 1000 explicit temperatures")
    for temperature in temperatures:
        finite(temperature, "temperature_k", True)
    if len(set(temperatures)) != len(temperatures):
        raise ValueError("Duplicate temperatures are not accepted")
    bounds = settings["database_temperature_range_k"]
    if bounds is not None:
        if not isinstance(bounds, list) or len(bounds) != 2:
            raise ValueError("database_temperature_range_k must be [low, high] or null if unknown")
        low, high = [finite(x, "database temperature bound", True) for x in bounds]
        if low >= high or min(temperatures) < low or max(temperatures) > high:
            raise ValueError("Requested temperatures lie outside the declared database range")
    for name in ("pressure_pa", "mass_balance_tolerance", "phase_fraction_tolerance", "gibbs_energy_tolerance_j_per_mol"):
        finite(settings[name], name, True)
    pdens = settings["pdens"]
    if isinstance(pdens, bool) or not isinstance(pdens, int) or not 10 <= pdens <= 10000:
        raise ValueError("pdens must be an integer from 10 through 10000")
    return bulk


def solve_point(db, settings, bulk, temperature, pdens):
    conditions = {v.T: temperature, v.P: settings["pressure_pa"], v.N: 1}
    conditions.update({v.X(name): value for name, value in settings["independent_mole_fractions"].items()})
    result = pc.equilibrium(db, settings["components"], settings["phases"], conditions, calc_opts={"pdens": pdens})
    # pycalphad clips independent composition conditions near zero and one.
    # Preserve the actual imposed coordinates without replacing the requested bulk.
    solver_bulk = {name: float(result.coords[str(v.X(name))].values.item())
                   for name in settings["independent_mole_fractions"]}
    solver_bulk[settings["dependent_component"]] = 1 - sum(solver_bulk.values())
    condition_adjustment = max(abs(solver_bulk[name] - bulk[name]) for name in bulk)
    energy = float(result.GM.values.item())
    names = result.Phase.values.ravel()
    amounts = result.NP.values.ravel()
    components = [str(c) for c in result.component.values]
    compositions = result.X.values.reshape(-1, len(components))
    if not np.isfinite(energy) or set(components) != set(bulk):
        raise ValueError("Equilibrium failed: nonfinite energy or unexpected output components")
    vertices = []
    reconstructed = {name: 0.0 for name in bulk}
    phase_sums = {name: 0.0 for name in settings["phases"]}
    for index, (name, amount, composition) in enumerate(zip(names, amounts, compositions)):
        if name == "":
            continue  # pycalphad pads unused vertices with blank names and NaN amounts.
        if name not in phase_sums or not np.isfinite(amount) or not np.isfinite(composition).all():
            raise ValueError("Equilibrium contains an invalid or fictitious stable vertex")
        if amount < -1e-10 or amount > 1 + 1e-10 or np.min(composition) < -1e-10 or abs(composition.sum() - 1) > 1e-7:
            raise ValueError("Equilibrium has invalid phase fraction or composition")
        fractions = dict(zip(components, map(float, composition)))
        vertices.append({"vertex": index, "phase": str(name), "mole_phase_fraction": float(amount), "mole_fractions": fractions})
        phase_sums[str(name)] += float(amount)
        for component, fraction in fractions.items():
            reconstructed[component] += float(amount) * fraction
    if not vertices:
        raise ValueError("Equilibrium produced no stable phases")
    amount_error = abs(sum(phase_sums.values()) - 1)
    mass_error = max(abs(reconstructed[c] - bulk[c]) for c in bulk)
    return {"temperature_k": temperature, "gibbs_energy_j_per_mol": energy, "vertices": vertices,
            "phase_totals": phase_sums, "reconstructed_bulk_mole_fractions": reconstructed,
            "solver_bulk_mole_fractions": solver_bulk,
            "composition_condition_adjustment_absolute_error": condition_adjustment,
            "phase_fraction_sum_error": amount_error, "mass_balance_absolute_error": mass_error,
            "balance_passed": amount_error <= settings["mass_balance_tolerance"] and mass_error <= settings["mass_balance_tolerance"]}


def calculate(db, settings):
    bulk = validate(db, settings)
    points = []
    for temperature in settings["temperatures_k"]:
        baseline = solve_point(db, settings, bulk, temperature, settings["pdens"])
        refined = solve_point(db, settings, bulk, temperature, 2 * settings["pdens"])
        fraction_change = max(abs(baseline["phase_totals"][p] - refined["phase_totals"][p]) for p in settings["phases"])
        energy_change = abs(baseline["gibbs_energy_j_per_mol"] - refined["gibbs_energy_j_per_mol"])
        points.append({"baseline": baseline, "refined": refined,
                       "maximum_phase_fraction_change": fraction_change,
                       "gibbs_energy_change_j_per_mol": energy_change,
                       "checks_passed": baseline["balance_passed"] and refined["balance_passed"] and
                       fraction_change <= settings["phase_fraction_tolerance"] and energy_change <= settings["gibbs_energy_tolerance_j_per_mol"]})
    return {"bulk_mole_fractions": bulk, "points": points,
            "all_checks_passed": all(point["checks_passed"] for point in points),
            "excluded_database_phases": sorted(set(db.phases) - set(settings["phases"]))}


def run(database_path, settings_path, output_dir):
    database_path, settings_path, output_dir = map(Path, (database_path, settings_path, output_dir))
    if output_dir.exists():
        raise ValueError("Output directory already exists; choose a new directory")
    settings = json.loads(settings_path.read_text())
    db = pc.Database(str(database_path))
    report = calculate(db, settings)
    report.update(versions={"pycalphad": pc.__version__, "numpy": np.__version__}, settings=settings,
                  database_sha256=hashlib.sha256(database_path.read_bytes()).hexdigest(),
                  settings_sha256=hashlib.sha256(settings_path.read_bytes()).hexdigest(),
                  phase_fraction_basis="molar, N=1; vacancies excluded from bulk composition",
                  database_experimental_validity="not_evaluated_by_helper",
                  refinement="pdens doubled; phase totals and GM compared; not a proof of the global minimum")
    output_dir.mkdir(parents=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    with (output_dir / "phase-equilibria.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        components = sorted(report["bulk_mole_fractions"])
        writer.writerow(["run", "temperature_k", "vertex", "phase", "mole_phase_fraction", "gibbs_energy_j_per_mol", *[f"X_{c}" for c in components]])
        for point in report["points"]:
            for variant in ("baseline", "refined"):
                result = point[variant]
                for vertex in result["vertices"]:
                    writer.writerow([variant, result["temperature_k"], vertex["vertex"], vertex["phase"],
                                     vertex["mole_phase_fraction"], result["gibbs_energy_j_per_mol"],
                                     *[vertex["mole_fractions"][c] for c in components]])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="Thermodynamic TDB database")
    parser.add_argument("settings", type=Path, help="Conditions JSON")
    parser.add_argument("output", type=Path, help="New output directory")
    args = parser.parse_args()
    try:
        report = run(args.database, args.settings, args.output)
    except (ValueError, OSError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps({"output": str(args.output), "all_checks_passed": report["all_checks_passed"]}))


if __name__ == "__main__":
    main()

````
