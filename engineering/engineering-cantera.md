---
name: engineering-cantera
description: "Runs Cantera homogeneous chemical reactors and evaluates ignition delay with mechanism provenance, conservation checks, and numerical refinement. Use for combustion kinetics, closed adiabatic ideal-gas constant-volume or constant-pressure ignition, temperature histories, or mechanism-specific ignition-delay comparisons."
relations: "engineering-fluidsim, engineering-pybamm, engineering-pymoo"
metadata:
  category: "engineering"
  display-name: "Cantera: homogeneous ignition calculations"
  source-file: "engineering/engineering-cantera.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Runs Cantera homogeneous chemical reactors and evaluates ignition delay with mechanism provenance, conservation checks, and numerical refinement."
---

# Cantera: homogeneous ignition calculations

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize engineering-cantera --output /tmp/engineering-cantera-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for a closed, adiabatic, homogeneous ideal-gas reactor with a known kinetic mechanism,
initial temperature, pressure, and mole composition. The bundled helper runs both constant
volume and constant pressure cases and reports a precisely defined temperature-based delay.
It is not a flame solver or a general reactor-network builder.

A calculation completing successfully establishes numerical execution, not mechanism
validity for the fuel, pressure, temperature, diluent, or measured ignition observable.
Read [references/interpretation.md](#resource-a20675adf7dd6b08) when choosing a mechanism,
comparing experiments, or interpreting unresolved/two-stage ignition.

## Workflow

1. Identify the mechanism and its validated condition range. Preserve its source, version,
   citation, and any modifications. Check that its phase is `ideal-gas` and that every
   reactant, diluent, and tracked species exists. For custom YAML with imports, retain the
   original dependency files as well as the generated phase snapshot. Custom Python rate
   extensions additionally need their original code and environment for replay.
2. Choose constant volume or constant pressure from the physical experiment. Supply K,
   Pa, seconds, and mole amounts explicitly. `mole_amounts` is normalized to mole fractions;
   it is not a mass-fraction mapping. The report includes the normalized initial composition.
3. Copy [assets/hydrogen-ignition.json](#resource-c1b9e1e9f04c55f6) and change its conditions.
   The supplied H2/O2/Ar case uses Cantera's bundled `h2o2.yaml` for an executable numerical
   example; it is not a recommendation for every hydrogen experiment.
4. Set a time horizon long enough to observe the temperature rise and the decline of the
   heating-rate peak. Choose output spacing fine enough to locate that peak. Set a minimum
   temperature rise to distinguish ignition from negligible heating or numerical noise.
5. Run the helper and inspect all four histories and the report. Refine again if the delay
   changes materially, if the maximum approaches a time boundary, or if conservation fails.
   Compare the temperature and tracked-species histories with the actual ignition definition.
6. Report the condition set, mechanism hash, reactor constraint, delay definition, output
   spacing, numerical changes, and scientific limits together with the delay.

## Execute the tested example

From the collection root:

```bash
uv run --no-project --python 3.12 --with cantera==3.2.0 --with numpy==2.5.3 \
  python scripts/ignition_delay.py \
  assets/hydrogen-ignition.json hydrogen-result
```

Tested on Python 3.12, Cantera 3.2.0, and NumPy 2.5.3. No external solver executable or
credentials are needed. Local relative mechanism paths resolve against the configuration
file directory before Cantera's built-in data search. Use a new output directory each run.

The 1000 K, 101325 Pa, H2:O2:Ar = 2:1:7 constant-volume example gives about **0.313 ms**
using the stated `max(dT/dt)` definition. At 3 ms its temperature is approximately
2920.67 K and agrees with a separate `UV` equilibrium calculation. These are package
regression values, not experimental validation data.

## Exact delay and refinement contract

Delay is the time of the global maximum of `numpy.gradient(T, time, edge_order=2)` on
a uniform output grid. It is reported only if the maximum temperature rise reaches
`minimum_temperature_rise_k` and the maximum is at least two sample indices from each
boundary. Otherwise `delay_s` is null and a status explains why. No delay beyond the
simulation horizon is extrapolated.

The helper explicitly uses Cantera 3.2's `clone=True` and reads evolving properties from
`reactor.phase`. The original `Solution` retains the initial state; do not read it as
the reactor's final state. `ReactorNet.advance(t)` requests an absolute time, and no
advance limits are configured, so the output grid remains uniform.

It runs four independent fresh reactors:

| Run | Change from configured conditions |
| --- | --- |
| baseline | Original settings |
| finer_output | Half output spacing, same horizon and solver controls |
| tighter_solver | Both solver tolerances divided by ten; maximum internal time step halved |
| longer_horizon | Twice the horizon with the original output spacing |

`numerically_resolved` requires all runs to yield delays, relative delay changes within
`delay_relative_tolerance`, and all conservation checks to pass. Agreement on a discrete
grid is not a statistical error bar: also report the output spacing. The baseline samples
must be between 11 and 50000, leaving room for refinement. Runtime grows with mechanism
size, stiffness, and the chosen horizon; integration failures retain Cantera's error text.

## Outputs and checks

- `report.json`: all input settings, package versions, configuration and mechanism hashes,
  normalized starting composition, four delay estimates, numerical changes, conservation,
  and mechanism thermodynamic temperature bounds.
- `baseline.csv`, `finer_output.csv`, `tighter_solver.csv`, `longer_horizon.csv`: time,
  temperature, pressure, volume, mass, total internal energy, total enthalpy, and requested
  species mole fractions.
- `mechanism.yaml`: a Cantera-written snapshot of the loaded phase, species, and reactions.
  The helper requests `write_yaml(precision=17)` and saves the exact UTF-8 bytes it hashes,
  without platform newline conversion. The report also hashes the located original
  mechanism file. Imported source dependencies are not separately hashed; the snapshot
  captures the loaded model. Its generated header includes a date, so the snapshot hash
  identifies the saved artifact and need not match between otherwise identical reruns.

Closed reactors conserve mass and elemental mass fractions. The constant-volume case
checks total internal energy; the constant-pressure case checks total enthalpy. Energy
error is divided by `max(abs(initial_energy_J), 1 J)`. Diagnostic tolerances are mass
relative drift <1e-8, elemental absolute drift <1e-8, energy scaled drift <1e-6, species
mass-fraction sum error <1e-8, and species mass fractions >-1e-10. These checks expose
numerical issues and do not measure kinetic-model uncertainty.

Check `within_thermo_temperature_range` separately: it checks saved output states, not
every internal integration state. Numerical resolution does not mean species thermodynamic
fits stayed within their temperature bounds. The helper cannot assess pressure-dependent
kinetic validity from these bounds.

## Scope and upstream references

The suite covers both reactor constraints, conservation, final-state agreement with
independent Cantera equilibrium, nonigniting conditions, unresolved boundary maxima,
refinement, snapshot replay, and invalid composition/conditions. It does not validate
shock-tube heat loss, real-gas effects, surfaces, flow devices, flames, or multistage
experimental ignition definitions. Build those models only with the necessary physics
and their own checks; do not relabel this helper's result as one of them.

- [Reactor model equations](https://cantera.org/stable/reference/reactors/index.html)
- [Python reactor API](https://cantera.org/stable/python/zerodim.html)
- [Thermodynamic properties and equilibrium](https://cantera.org/stable/python/thermo.html)
- [Phase serialization API](https://cantera.org/stable/python/importing.html#cantera.Solution.write_yaml)
- [Custom extension registration](https://cantera.org/stable/python/utilities.html#cantera.extension)
- [Cantera 3.2 release notes](https://cantera.org/stable/reference/releasenotes/v3.2.html)
- [Upstream ignition example](https://cantera.org/stable/examples/python/reactors/non_ideal_shock_tube.html)
  uses a species mass-fraction peak; its delay definition differs from this helper's dT/dt peak.

## Runtime notes

### Environment and dependencies

Requires Python 3.12-3.14, Cantera 3.2.0, and NumPy. Installation needs network access; simulations run locally without credentials. Custom mechanisms must be available as Cantera YAML files.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "tested-package-version": "3.2.0"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/hydrogen-ignition.json`](#resource-c1b9e1e9f04c55f6)
- [`references/interpretation.md`](#resource-a20675adf7dd6b08)
- [`scripts/ignition_delay.py`](#resource-13f41058ed71f9e7)

<a id="resource-c1b9e1e9f04c55f6"></a>

### `assets/hydrogen-ignition.json`

<!-- embedded-resource: {"path":"assets/hydrogen-ignition.json","encoding":"utf-8","bytes":416,"sha256":"f26f46596235763c25efc27f6879e43d388a6fc1e58c284117b93d83cf3ca90e"} -->
````json
{
  "mechanism": "h2o2.yaml",
  "phase": "ohmech",
  "reactor": "constant-volume",
  "temperature_k": 1000.0,
  "pressure_pa": 101325.0,
  "mole_amounts": {"H2": 2.0, "O2": 1.0, "AR": 7.0},
  "end_time_s": 0.003,
  "samples": 3001,
  "rtol": 1e-9,
  "atol": 1e-15,
  "max_time_step_s": 1e-5,
  "minimum_temperature_rise_k": 200.0,
  "tracked_species": ["H2", "O2", "H2O", "OH"],
  "delay_relative_tolerance": 0.01
}

````

<a id="resource-a20675adf7dd6b08"></a>

### `references/interpretation.md`

<!-- embedded-resource: {"path":"references/interpretation.md","encoding":"utf-8","bytes":3273,"sha256":"57919a187c1f48d23c2fe5906ce0cf69b026ed7acf92823cf615d3d529f94d4f"} -->
````markdown
# Model selection and ignition interpretation

## Match the observable

A maximum in dT/dt, a maximum in OH mole fraction, an OH* chemiluminescence onset,
a fixed temperature rise, and a pressure-based delay are different observables. The
helper implements only the global maximum dT/dt, guarded by a specified temperature
rise. Tracked species are exported to support inspection; their maxima do not silently
replace the configured definition. OH and excited OH* are distinct species and may
not both exist in the mechanism.

For a species-based delay, specify mole fraction (`X`) or mass fraction (`Y`): their
peaks can differ as mixture molecular weight changes. The linked upstream shock-tube
example uses the maximum species mass fraction, while this helper exports mole fractions
and determines delay only from temperature.

Two-stage ignition may have an early weak heat-release peak and a later stronger one.
The global-maximum definition selects the strongest heating peak in the modeled horizon.
If the user needs first-stage delay, define and validate a separate event detector and
report both. Extending the horizon can change which peak is largest; the automatic
longer-horizon run checks this possibility but cannot prove no later event exists.

## Numerical diagnosis

An interior derivative maximum can still be sampled coarsely. Inspect peak width,
compare the finer output grid, and increase samples until the uncertainty is adequate
for the intended comparison. Internal solver tolerance and output sampling are distinct:
a tightly integrated trajectory can yield a poorly located derivative on a coarse output
grid. The tighter-solver run also halves the allowed internal time step; its comparison
therefore tests those controls together.

Unreached temperature rise means only that the threshold was not observed in this model
and horizon. It does not establish nonflammability, an infinite physical delay, or a
lower bound under a different ignition definition. Review conditions and extend the
horizon when scientifically justified.

Species thermochemistry extrapolation can produce smooth numerical trajectories. Check
the reported thermodynamic temperature interval and the mechanism's original kinetic
validation sources. Small mass, energy, and element residuals do not detect a poor
reaction mechanism, missing pathways, incorrect third-body efficiencies, or a wrong
composition basis.

## Model boundaries

The helper assumes initially 1 m3, closed adiabatic walls, ideal-gas behavior, homogeneous
composition, and no reacting surfaces. Homogeneous ignition time is independent of
this arbitrary initial volume in the modeled system; extensive energies and mass scale
with it. Constant-pressure volume expansion is allowed, so its conserved energy is
enthalpy. Constant-volume pressure rises, so comparison with a nominal constant-pressure
experiment requires a different reactor setting.

Shock tubes, rapid compression machines, and engines may need measured volume histories,
heat transfer, facility effects, or nonideal equations of state. Those are physics changes,
not tolerance adjustments. Use the appropriate upstream reactor class or customized model
and verify the additional terms before interpreting agreement with an experiment.

````

<a id="resource-13f41058ed71f9e7"></a>

### `scripts/ignition_delay.py`

<!-- embedded-resource: {"path":"scripts/ignition_delay.py","encoding":"utf-8","bytes":10719,"sha256":"a9e8d25fec9c2159e08b85db7f146955cbe7053e7d18171e27da4b399fa7f51b"} -->
````python
#!/usr/bin/env python3
"""Run closed adiabatic ideal-gas ignition with numerical and conservation checks."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import cantera as ct
import numpy as np


def number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not np.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a finite positive number")
    return float(value)


def validate(config):
    keys = {"mechanism", "phase", "reactor", "temperature_k", "pressure_pa", "mole_amounts",
            "end_time_s", "samples", "rtol", "atol", "max_time_step_s", "minimum_temperature_rise_k",
            "tracked_species", "delay_relative_tolerance"}
    if set(config) != keys:
        raise ValueError(f"Missing settings: {sorted(keys-set(config))}; unknown: {sorted(set(config)-keys)}")
    for name in keys - {"mechanism", "phase", "reactor", "mole_amounts", "samples", "tracked_species"}:
        number(config[name], name)
    n = config["samples"]
    if isinstance(n, bool) or not isinstance(n, int) or not 11 <= n <= 100000:
        raise ValueError("samples must be an integer from 11 through 100000")
    if config["reactor"] not in ("constant-volume", "constant-pressure"):
        raise ValueError("reactor must be constant-volume or constant-pressure")
    if not isinstance(config["mole_amounts"], dict) or not config["mole_amounts"]:
        raise ValueError("mole_amounts must be a nonempty species-to-amount mapping")
    amounts = config["mole_amounts"]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v) or v < 0 for v in amounts.values()) or sum(amounts.values()) <= 0:
        raise ValueError("mole_amounts must be finite, nonnegative, and have a positive sum")
    if not isinstance(config["tracked_species"], list) or len(set(config["tracked_species"])) != len(config["tracked_species"]):
        raise ValueError("tracked_species must be a list of unique names")


def load_gas(config):
    gas = ct.Solution(config["mechanism"], config["phase"])
    if gas.thermo_model != "ideal-gas":
        raise ValueError("This helper supports only ideal-gas phases")
    unknown = (set(config["mole_amounts"]) | set(config["tracked_species"])) - set(gas.species_names)
    if unknown:
        raise ValueError(f"Unknown species: {sorted(unknown)}")
    gas.TPX = config["temperature_k"], config["pressure_pa"], config["mole_amounts"]
    return gas


def delay_from_history(time, temperature, minimum_rise):
    rise = float(np.max(temperature) - temperature[0])
    rate = np.gradient(temperature, time, edge_order=2)
    index = int(np.argmax(rate))
    status = "resolved"
    if rise < minimum_rise:
        status = "temperature-rise-not-reached"
    elif index < 2 or index >= len(time) - 2:
        status = "derivative-maximum-at-boundary"
    return {"status": status, "delay_s": float(time[index]) if status == "resolved" else None,
            "maximum_temperature_rise_k": rise, "peak_heating_rate_k_per_s": float(rate[index]),
            "output_spacing_s": float(time[1] - time[0])}


def simulate(config):
    validate(config)
    gas = load_gas(config)
    reactor_type = ct.IdealGasReactor if config["reactor"] == "constant-volume" else ct.IdealGasConstPressureReactor
    reactor = reactor_type(gas, energy="on", volume=1.0, clone=True)
    network = ct.ReactorNet([reactor])
    network.rtol, network.atol = config["rtol"], config["atol"]
    network.max_time_step = config["max_time_step_s"]
    network.max_steps = 100000
    times = np.linspace(0, config["end_time_s"], config["samples"])
    rows, elements = [], []
    species_indices = [gas.species_index(name) for name in config["tracked_species"]]
    minimum_y = 0.0
    normalization_error = 0.0
    for time in times:
        if time:
            network.advance(float(time))
        phase = reactor.phase
        rows.append([time, reactor.T, phase.P, reactor.volume, reactor.mass,
                     reactor.mass * phase.int_energy_mass, reactor.mass * phase.enthalpy_mass,
                     *phase.X[species_indices]])
        elements.append([phase.elemental_mass_fraction(name) for name in phase.element_names])
        minimum_y = min(minimum_y, float(phase.Y.min()))
        normalization_error = max(normalization_error, abs(float(phase.Y.sum()) - 1))
    history = np.asarray(rows)
    if not np.isfinite(history).all():
        raise ValueError("Integrator returned a nonfinite state")
    energy_col = 5 if config["reactor"] == "constant-volume" else 6
    conserved = history[:, energy_col]
    conservation = {
        "mass_relative_drift": float(np.max(np.abs(history[:, 4] / history[0, 4] - 1))),
        "element_mass_fraction_absolute_drift": float(np.max(np.abs(np.asarray(elements) - elements[0]))),
        "conserved_quantity": "total_internal_energy_j" if energy_col == 5 else "total_enthalpy_j",
        "energy_scaled_drift": float(np.max(np.abs(conserved - conserved[0])) / max(abs(conserved[0]), 1.0)),
        "energy_denominator_j": max(abs(float(conserved[0])), 1.0),
        "minimum_species_mass_fraction": minimum_y,
        "mass_fraction_sum_error": normalization_error,
    }
    conservation["passed"] = (conservation["mass_relative_drift"] < 1e-8 and
                               conservation["element_mass_fraction_absolute_drift"] < 1e-8 and
                               conservation["energy_scaled_drift"] < 1e-6 and
                               minimum_y > -1e-10 and normalization_error < 1e-8)
    result = delay_from_history(history[:, 0], history[:, 1], config["minimum_temperature_rise_k"])
    result.update(conservation=conservation, final_temperature_k=float(history[-1, 1]),
                  samples=config["samples"], rtol=config["rtol"], atol=config["atol"],
                  max_time_step_s=config["max_time_step_s"], end_time_s=config["end_time_s"],
                  thermo_temperature_range_k=[gas.min_temp, gas.max_temp],
                  within_thermo_temperature_range=bool(history[:, 1].min() >= gas.min_temp and history[:, 1].max() <= gas.max_temp))
    return history, result


def run(config_path, output_dir):
    config_path, output_dir = Path(config_path), Path(output_dir)
    if output_dir.exists():
        raise ValueError("Output directory exists; choose a new directory")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    validate(config)
    if config["samples"] > 50000:
        raise ValueError("CLI samples must be at most 50000 to permit refinement runs")
    # Local relative mechanism paths resolve against the configuration, before built-in lookup.
    local = config_path.parent / config["mechanism"]
    effective = dict(config)
    if local.is_file():
        effective["mechanism"] = str(local.resolve())
    gas = load_gas(effective)
    # Hash the exact bytes written, including on platforms with CRLF text translation.
    snapshot = gas.write_yaml(precision=17).encode("utf-8")
    source = next((Path(d) / effective["mechanism"] for d in ct.get_data_directories()
                   if (Path(d) / effective["mechanism"]).is_file()), None)
    variants = {
        "baseline": effective,
        "finer_output": {**effective, "samples": 2 * effective["samples"] - 1},
        "tighter_solver": {**effective, "rtol": effective["rtol"] / 10,
                           "atol": effective["atol"] / 10,
                           "max_time_step_s": effective["max_time_step_s"] / 2},
        "longer_horizon": {**effective, "end_time_s": 2 * effective["end_time_s"],
                           "samples": 2 * effective["samples"] - 1},
    }
    results, histories = {}, {}
    for name, conditions in variants.items():
        history, summary = simulate(conditions)
        histories[name], results[name] = history, summary
    baseline_delay = results["baseline"]["delay_s"]
    sensitivity = {}
    for name, result in results.items():
        if name == "baseline":
            continue
        delay = result["delay_s"]
        sensitivity[name] = (abs(delay - baseline_delay) / baseline_delay
                             if baseline_delay is not None and delay is not None else None)
    converged = all(value is not None and value <= config["delay_relative_tolerance"] for value in sensitivity.values())
    report = {
        "versions": {"cantera": ct.__version__, "numpy": np.__version__}, "settings": config,
        "config_sha256": hashlib.sha256(config_path.read_bytes()).hexdigest(),
        "mechanism": {"requested": config["mechanism"], "phase": gas.name,
                      "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest() if source else None,
                      "snapshot_sha256": hashlib.sha256(snapshot).hexdigest(),
                      "species_count": gas.n_species, "reaction_count": gas.n_reactions,
                      "initial_normalized_mole_fractions": {name: float(x) for name, x in zip(gas.species_names, gas.X) if x > 0}},
        "definition": "Time of global maximum finite-difference dT/dt on a uniform output grid; requires the specified temperature rise and an interior maximum",
        "runs": results, "delay_relative_changes": sensitivity,
        "numerically_resolved": converged and all(r["conservation"]["passed"] for r in results.values()),
        "mechanism_experimental_validity": "not_assessed",
    }
    output_dir.mkdir(parents=True)
    (output_dir / "mechanism.yaml").write_bytes(snapshot)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    for name, history in histories.items():
        with (output_dir / f"{name}.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["time_s", "temperature_k", "pressure_pa", "volume_m3", "mass_kg",
                             "internal_energy_j", "enthalpy_j", *[f"X_{s}" for s in config["tracked_species"]]])
            writer.writerows(history)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("output", type=Path, help="New output directory")
    args = parser.parse_args()
    try:
        report = run(args.config, args.output)
    except (ValueError, OSError, KeyError, TypeError, ct.CanteraError) as error:
        parser.error(str(error))
    print(json.dumps({"output": str(args.output), "numerically_resolved": report["numerically_resolved"],
                      "delay_s": report["runs"]["baseline"]["delay_s"]}))


if __name__ == "__main__":
    main()

````
