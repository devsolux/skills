---
name: systems-biology-tellurium
description: "Simulates biochemical kinetic models from SBML or Antimony with Tellurium and libRoadRunner, checks model units, compares deterministic parameter perturbations, and exports and replays SBML plus SED-ML COMBINE archives. Use for reaction-network time courses, kinetic parameters, concentration dynamics and reproducible simulation experiments; steady-state constraint-based metabolic flux analysis belongs to cobrapy."
relations: "systems-biology-13c-metabolic-flux, systems-biology-cobrapy, systems-biology-pathway-enrichment"
metadata:
  category: "systems-biology"
  display-name: "Tellurium kinetic experiments"
  source-file: "systems-biology/systems-biology-tellurium.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Simulates biochemical kinetic models from SBML or Antimony with Tellurium and libRoadRunner, checks model units, compares deterministic parameter perturbations, and exports and replays SBML plus SED-ML COMBINE archives."
---

# Tellurium kinetic experiments

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize systems-biology-tellurium --output /tmp/systems-biology-tellurium-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use this skill for deterministic reaction-network trajectories and independent parameter conditions
from a local model. The helper performs SBML consistency checks, CVODE integration and an actual
COMBINE archive replay. It exports each condition's exact SBML and the SED-ML experiment rather
than handing off an unrecorded notebook state.

## Runtime

```bash
uv venv --python 3.11 kinetic-env
uv pip install --python kinetic-env/bin/python tellurium==2.2.13.1 libroadrunner==2.10.0 \
  antimony==3.2.0 python-libsbml==5.21.2 python-libsedml==2.0.34 python-libcombine==0.2.20
```

The full workflow ran with these packages on macOS ARM64. It constructs SED-ML with libSEDML and
archives with Tellurium/libCombine; PhraSEDML is not required by this helper. Headless runs can set
`MPLBACKEND=Agg`. No plotting window is opened by the helper.

The six pinned releases were rechecked against official PyPI metadata on 2026-10-01. RoadRunner's
documentation site still displays an old version banner; the solver settings below were also
checked against released 2.10.0 source and the installed native runtime.

## Workflow

1. Inspect the supplied model's compartments, species, initial conditions, boundary species,
   reactions, parameter definitions and rules/events. Identify the scientific question and
   distinguish a mechanistic kinetic model from a flux-balance reconstruction. Record the
   source model, version and any literature parameters; do not treat an example model as
   experimentally calibrated.
2. Check units before interpreting a trajectory. SBML reaction rates have amount/time units;
   species may have concentration or amount semantics. In a fixed-volume first-order model,
   `k*A*cell` converts concentration dependence into amount/time. The helper checks SBML
   consistency and retains every warning, including undefined units. Undefined units are
   reported as empty/indeterminable, not silently assumed to mean SI.
3. Select concentration outputs and an experiment in the JSON format described in
   [references/experiments.md](#resource-4ea534fc0645821e). Time values use the model's own time
   units. The tested helper outputs concentration for species with `hasOnlySubstanceUnits=false`;
   it rejects amount-only selections to avoid changing their meaning during SED-ML replay.
   Zero-dimensional compartments and rate-rule models are also rejected; the latter need a separate
   tolerance workflow because RoadRunner 2.10.0 can order scalar tolerances differently from states.
4. Run baseline and desired constant-global-parameter changes. Every scenario starts from a
   fresh SBML model, so previous final concentrations cannot leak into the next condition.
   Changes to species initial values, compartment volume, assignment rules or time-varying
   inputs require explicit model changes and corresponding tests; they are not parameter
   mutations hidden in this helper.
5. Examine finite outputs, signs, relevant conservation relations and timescales. Check solver
   sensitivity by repeating at stricter tolerances when the scientific interpretation depends
   on small differences. A smooth curve or zero archive-replay error does not establish model
   validity or parameter identifiability. Never clip negative concentrations to hide solver
   or model problems.
6. Review the COMBINE replay comparison, model warnings and units in `report.json`. The helper
   replays the archive it generated and compares every selected value against the direct
   trajectories. Deliver the archive, report, source model, experiment config and CSV curves.

## Run the executable reference

[assets/first-order.ant](#resource-0c0c088c267f4bb3) defines the closed reaction A → B in a constant
1-L compartment, initially A=1 and B=0 mol/L, with k=0.2 per second.
[assets/experiment.json](#resource-04582c0f63504ed1) runs baseline and k=0.4 per second from 0 to 10 s.
From the skill directory, point the interpreter to the environment created above:

```bash
MPLBACKEND=Agg kinetic-env/bin/python scripts/kinetic_experiment.py \
  --model assets/first-order.ant --format antimony --experiment assets/experiment.json \
  --output kinetic-reference

# The SBML branch was also exercised; replace these filenames with actual user inputs.
MPLBACKEND=Agg kinetic-env/bin/python scripts/kinetic_experiment.py \
  --model model.xml --format sbml --experiment experiment.json --output kinetic-analysis
```

Output directories must be new. The reference was executed, including Antimony-to-SBML conversion,
libSBML checks, both direct integrations, SED-ML creation and COMBINE replay. Both conditions matched
the analytical `A(t)=exp(-k*t)`, `B(t)=1-A(t)` within 2e-8 absolute/relative tolerance; A+B was
conserved within 1e-10, and archive replay matched direct output exactly on the tested stack.
Additional checks use a 5-L compartment and an initial amount of 10 mol (2 mol/L), resolve every
SED-ML species XPath against its actual SBML file, and verify the solver tolerance scaling.
That verifies this controlled example; arbitrary SBML packages, events, delays or stochastic models
are not covered by those tests.

## Artifacts

| File | Contents |
| --- | --- |
| `baseline.csv`, other scenario CSVs | Time and selected concentrations, with bracketed species headers |
| `model_<scenario>.xml` | Exact independent SBML condition used by both execution routes |
| `experiment.sedml` | Uniform time course, CVODE/tolerances, models, tasks and output selections |
| `experiment.omex` | Those SBML files plus the master SED-ML and archive manifest |
| `report.json` | Versions, input/archive checksums, parameters, units, validation findings, initial state tolerance vectors, minimum concentrations and replay differences |

The libSEDML findings in the report are **parse diagnostics**. Successful execution and equality
provide additional evidence that this generated uniform-course experiment works in Tellurium;
they do not certify every SED-ML feature or every simulator's compatibility.

In RoadRunner 2.10.0, the JSON `absolute_tolerance` value is a **scalar adjustment factor** for
state/amount tolerances, not a uniform concentration error bound. The archive records that meaning
as `KISAO:0000571`; inspect `initial_state_absolute_tolerances` and the detailed explanation in
[references/experiments.md](#resource-4ea534fc0645821e). Declared SBML XPath namespaces and explicit
stiff/uniform-output settings prevent successful Tellurium replay from hiding missing archive context.

## Primary references

- [Tellurium model loading and export methods](https://tellurium.readthedocs.io/en/latest/tellurium_methods.html)
- [Antimony unit and reaction semantics](https://tellurium.readthedocs.io/en/latest/antimony.html)
- [Tellurium SED-ML implementation](https://tellurium.readthedocs.io/en/latest/_modules/tellurium/sedml/tesedml.html)
- [SED-ML Level 1 Version 3 specification](https://sed-ml.org/documents/sed-ml-L1V3.pdf)
- [RoadRunner 2.10.0 CVODE implementation](https://github.com/sys-bio/roadrunner/blob/v2.10.0/source/CVODEIntegrator.cpp)
- [KiSAO algorithm and parameter definitions](https://github.com/SED-ML/KiSAO/blob/master/kisao.owl)

## Runtime notes

### Environment and dependencies

Requires Python 3.11 with Tellurium 2.2.13.1, libRoadRunner 2.10.0, Antimony 3.2.0, python-libsbml 5.21.2, python-libsedml 2.0.34 and python-libcombine 0.2.20. Network is needed for installation only. Native wheels were tested on macOS ARM64. No credentials or external services.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "2.2.13.1"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/experiment.json`](#resource-04582c0f63504ed1)
- [`assets/first-order.ant`](#resource-0c0c088c267f4bb3)
- [`references/experiments.md`](#resource-4ea534fc0645821e)
- [`scripts/kinetic_experiment.py`](#resource-0d61b2800422e170)

<a id="resource-04582c0f63504ed1"></a>

### `assets/experiment.json`

<!-- embedded-resource: {"path":"assets/experiment.json","encoding":"utf-8","bytes":195,"sha256":"e5e7e30c107a945647bb016a62d00096f9a5f3bc5e2877f95e3638984c08ab53"} -->
````json
{
  "end_time": 10.0,
  "points": 101,
  "relative_tolerance": 1e-9,
  "absolute_tolerance": 1e-12,
  "species": ["A", "B"],
  "scenarios": {
    "baseline": {},
    "double_k": {"k": 0.4}
  }
}

````

<a id="resource-0c0c088c267f4bb3"></a>

### `assets/first-order.ant`

<!-- embedded-resource: {"path":"assets/first-order.ant","encoding":"utf-8","bytes":464,"sha256":"caac37179fc5465990c06ab1666b2b3b4457bd7f3e2011558ee085d7afff7dd6"} -->
````text
// Synthetic closed, constant-volume first-order conversion; concentrations in mol/L.
model first_order()
  compartment cell = 1;
  cell has litre;
  species A in cell, B in cell;
  A = 1; A has molar;
  B = 0; B has molar;
  k = 0.2; k has per_second;
  conversion: A -> B; k*A*cell;
  const cell, k;
  unit molar = mole / litre;
  unit per_second = 1 / second;
  unit substance = mole;
  unit extent = mole;
  unit volume = litre;
  unit time_unit = second;
end

````

<a id="resource-4ea534fc0645821e"></a>

### `references/experiments.md`

<!-- embedded-resource: {"path":"references/experiments.md","encoding":"utf-8","bytes":7362,"sha256":"08e9a95d1f39774dc9928a74ee9f0e6f177fa7f4894dce65d9352646b2ac5ae2"} -->
````markdown
# Experiment semantics and reproducibility

The JSON accepts exactly these keys:

| Key | Meaning |
| --- | --- |
| `end_time` | Positive end of integration, in the model's time unit; initial and output start are zero |
| `points` | Number of saved samples including both endpoints, integer >=2 |
| `relative_tolerance` | Positive CVODE relative error-control setting |
| `absolute_tolerance` | Positive RoadRunner scalar tolerance adjustment factor; see scaling below |
| `species` | Nonempty JSON list of unique SBML IDs to report as concentrations |
| `scenarios` | Named mappings of constant global parameter IDs to finite numeric values; includes `baseline: {}` |

Scenario names must be SBML-style identifiers. Parameter changes are applied to independent cloned
SBML documents before RoadRunner loads them, and the modified files become the archive models.
The helper rejects nonexistent/nonconstant parameters and parameters with initial assignments,
because setting a numeric field there would not necessarily implement the requested perturbation.
A fresh model per condition avoids ambiguity between RoadRunner reset variants and persistent
parameter changes. Duplicate JSON keys are rejected, including repeated scenario or parameter names,
so parsing cannot silently discard a requested condition.

The supplied two-condition first-order model is synthetic. Its units are explicit: time in seconds,
volume in liters, species concentrations in mol/L and k in inverse seconds. Reaction flux is
`k*A*cell` mol/s. Unit annotations describe dimensions; merely changing a unit label does not rescale
a numeric initial value or kinetic constant. Check dimensional consistency and magnitudes together.

For a closed constant-volume A→B model, the conserved amount is compartment volume times A+B.
The example's volume is exactly 1 L, so its concentration sum also stays numerically one. In a
variable-volume model, open system, synthesis/degradation model or chemostatted network, the same
concentration-sum check would be invalid. Choose invariants from the actual stoichiometry and
boundary conditions rather than treating total species sum as universally conserved.

## SBML and solver checks

libSBML parses the source and runs consistency checks before simulation. Errors/fatal diagnostics
stop execution; warnings remain in the report for review. Missing units do not prevent numerical
execution but prevent a claim of dimensional validation. Confirm the units of every reported
concentration and parameter. The helper reports the minimum concentration per scenario rather than
clipping negatives. Small negatives near zero may reflect tolerance; significant negatives require
investigating the equations, initial state and solver behavior.

CVODE uses stiff integration with explicit relative tolerance and absolute-tolerance scaling. Output samples are not
internal integration steps. Repeat selected scientifically relevant cases at tighter tolerances and
compare outputs, conservation residuals and event timing. For concentrations near zero, the absolute
tolerance vector rather than relative tolerance dominates.

In RoadRunner 2.10.0, a scalar `integrator.absolute_tolerance` multiplies nonzero state magnitudes.
For a floating species at zero it uses the compartment size instead; non-species zero rate-rule
states use the scalar directly. Internal species states are amounts. For example, A=2 mol/L and
B=0 in a 5-L compartment give initial amount tolerances `[10*f, 5*f]` for scalar factor `f`.
The report records the initial vector returned by `getAbsoluteToleranceVector()` with state IDs.
It is an initial-state diagnostic: recomputation after state changes can return different values.
This setting is neither a fixed concentration tolerance nor a bound on global trajectory error.
Very different species scales may require an explicit amount-tolerance vector workflow beyond
this helper. Retain the JSON key for compatibility, but preserve its adjustment-factor meaning.

The helper rejects rate-rule models. In the tested 2.10.0 release, the scalar tolerance-vector
constructor puts floating species before rate-rule variables, while the LLVM state vector puts
rate-rule variables first. Mixing them can apply a tolerance to the wrong state; successful replay
would reproduce the same defect. Such models need separate state-order and explicit-vector checks.
See the released [CVODE tolerance constructor](https://github.com/sys-bio/roadrunner/blob/v2.10.0/source/CVODEIntegrator.cpp)
and [LLVM state-vector implementation](https://github.com/sys-bio/roadrunner/blob/v2.10.0/source/llvm/LLVMExecutableModel.cpp).
Zero-dimensional compartments are rejected for concentration outputs because concentration/density
is not defined there.

The script is scoped to deterministic concentration trajectories. Stochastic counts, amount-only
species, event-rich models, delay equations, external SBML comp references and arbitrary package
extensions require separate verification before extending these guarantees. No model or data is
uploaded to an external solver.

## Archive experiment

The helper writes SED-ML Level 1 Version 3 with one uniform simulation, one model/task per scenario,
and a report with data generators for time and each selected species. It encodes CVODE as
`KISAO:0000019`, relative tolerance as `KISAO:0000209`, and the absolute tolerance adjustment factor
as `KISAO:0000571`. `KISAO:0000671=true` requests stiff integration. Tellurium maps
`KISAO:0000656=false` to RoadRunner's `variable_step_size=false`, which requests uniform saved
output; CVODE still adapts its internal integration steps. These settings are applied to both
execution routes, with conserved-moiety reduction disabled to match Tellurium's uniform-course route.
SED-ML `numberOfPoints` is **intervals**, so the script writes `points - 1` to retain exactly the
number of samples requested by RoadRunner.

COMBINE entries use local filenames and one master SED-ML. `executeCombineArchive` replays only
this newly generated archive; the helper is not an arbitrary archive extraction interface. Every
replayed data generator is compared to the corresponding direct trajectory before the run reports
success. A baseline-only archive does not represent perturbations, so all condition-specific SBML
files are included. The `sbml` prefix is declared using the source document's actual SBML namespace.
Tellurium 2.2.13.1 resolves these species paths by string parsing, so its successful replay alone
would not detect an undeclared XPath prefix; the tests additionally resolve targets as XML paths.
Export/replay was verified without optional PhraSEDML.

Replay tests reproducibility of the represented experiment on this runtime. It does not test
biological plausibility, independent model calibration, cross-simulator numerical agreement or
interoperability of unexercised SED-ML features. Preserve the source model, full config and report
alongside the archive, including warnings and exact runtime versions.

These are local Python/library interfaces. SBML/SED-ML namespace URLs, language URNs and COMBINE
format identifiers are identifiers, not HTTP API endpoints to call. The helper uses no service
authentication, pagination or remote model-download API. External model references remain outside
the tested workflow; use self-contained local models.

````

<a id="resource-0d61b2800422e170"></a>

### `scripts/kinetic_experiment.py`

<!-- embedded-resource: {"path":"scripts/kinetic_experiment.py","encoding":"utf-8","bytes":12598,"sha256":"4f48b80db653a98520be4bcd99bd0b5087373c3286aa22eaa4658cd846bedd62"} -->
````python
"""Simulate local SBML/Antimony models and verify replay of a generated COMBINE archive."""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import platform
import re


def model_document(path, model_format):
    import libsbml
    import tellurium as te
    if model_format not in {"antimony", "sbml"}:
        raise ValueError("model_format must be antimony or sbml")
    source = Path(path).read_text(encoding="utf-8")
    sbml = te.antimonyToSBML(source) if model_format == "antimony" else source
    document = libsbml.readSBMLFromString(sbml)
    if document.getModel() is None:
        raise ValueError("Input has no SBML model")
    document.checkConsistency()
    issues = [{"id": document.getError(i).getErrorId(), "severity": document.getError(i).getSeverityAsString(),
               "message": document.getError(i).getMessage().strip()} for i in range(document.getNumErrors())]
    if any(issue["severity"] in {"Error", "Fatal"} for issue in issues):
        raise ValueError("SBML validation errors: " + json.dumps(issues))
    return document, issues


def validate_experiment(config, model):
    allowed = {"end_time", "points", "relative_tolerance", "absolute_tolerance", "species", "scenarios"}
    if not isinstance(config, dict) or set(config) != allowed:
        raise ValueError(f"Experiment requires exactly {sorted(allowed)}")
    if any(rule.isRate() for rule in model.getListOfRules()):
        raise ValueError("Rate-rule models require a separate validated tolerance workflow; "
                         "RoadRunner 2.10.0 scalar tolerance and state-vector orders can differ")
    for name in ("end_time", "relative_tolerance", "absolute_tolerance"):
        value = config[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be positive and finite")
    if isinstance(config["points"], bool) or not isinstance(config["points"], int) or config["points"] < 2:
        raise ValueError("points must be an integer >=2 (including both endpoints)")
    species = config["species"]
    if (not isinstance(species, list) or not species
            or any(not isinstance(s, str) for s in species)
            or len(set(species)) != len(species) or any(model.getSpecies(s) is None for s in species)):
        raise ValueError("species must be a nonempty list of unique SBML species IDs")
    # SED-ML species targets below use SBML concentration semantics.
    if any(model.getSpecies(s).getHasOnlySubstanceUnits() for s in species):
        raise ValueError("This archive workflow selects concentrations; amount-only species need an explicit amount workflow")
    if any(model.getCompartment(model.getSpecies(s).getCompartment()).getSpatialDimensions() == 0 for s in species):
        raise ValueError("Concentration selections require compartments with nonzero spatial dimensions")
    scenarios = config["scenarios"]
    if not isinstance(scenarios, dict) or scenarios.get("baseline") != {}:
        raise ValueError("scenarios must include an unchanged baseline mapping")
    for name, changes in scenarios.items():
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) or not isinstance(changes, dict):
            raise ValueError("Scenario names must be SBML-style identifiers and changes must be a mapping")
        for symbol, value in changes.items():
            if not isinstance(symbol, str):
                raise ValueError("Parameter IDs must be strings")
            parameter = model.getParameter(symbol)
            if parameter is None or not parameter.getConstant() or model.getInitialAssignmentBySymbol(symbol) is not None:
                raise ValueError(f"{symbol}: perturbations require a constant global parameter without an initial assignment")
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"{symbol}: perturbation must be a finite number")
    return config


def unique_json_object(pairs):
    """Do not silently discard a duplicated scientific setting or condition."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def make_sedml(config, names, sbml_namespace):
    import libsedml
    namespaces = libsedml.SedNamespaces(1, 3)
    namespaces.getNamespaces().add(sbml_namespace, "sbml")
    sed = libsedml.SedDocument(namespaces)
    simulation = sed.createUniformTimeCourse(); simulation.setId("simulation")
    simulation.setInitialTime(0.); simulation.setOutputStartTime(0.)
    simulation.setOutputEndTime(config["end_time"]); simulation.setNumberOfPoints(config["points"] - 1)
    algorithm = simulation.createAlgorithm(); algorithm.setKisaoID("KISAO:0000019")
    # RoadRunner's scalar absolute_tolerance scales a state/amount tolerance vector.
    # KiSAO 571 captures that adjustment-factor meaning; 211 would claim a fixed tolerance.
    for kisao, value in (("KISAO:0000209", config["relative_tolerance"]),
                         ("KISAO:0000571", config["absolute_tolerance"]),
                         ("KISAO:0000671", "true"), ("KISAO:0000656", "false")):
        parameter = algorithm.createAlgorithmParameter(); parameter.setKisaoID(kisao); parameter.setValue(str(value))
    for scenario in names:
        model = sed.createModel(); model.setId(f"model_{scenario}")
        model.setSource(f"model_{scenario}.xml"); model.setLanguage("urn:sedml:language:sbml")
        task = sed.createTask(); task.setId(f"task_{scenario}")
        task.setModelReference(f"model_{scenario}"); task.setSimulationReference("simulation")
        report = sed.createReport(); report.setId(f"report_{scenario}")
        for index, symbol in enumerate(["time"] + config["species"]):
            generator = sed.createDataGenerator(); generator.setId(f"dg_{scenario}_{index}")
            variable = generator.createVariable(); variable.setId(f"v_{scenario}_{index}")
            variable.setTaskReference(f"task_{scenario}")
            if index == 0:
                variable.setSymbol("urn:sedml:symbol:time")
            else:
                variable.setTarget(f"/sbml:sbml/sbml:model/sbml:listOfSpecies/sbml:species[@id='{symbol}']")
            generator.setMath(libsedml.parseFormula(variable.getId()))
            dataset = report.createDataSet(); dataset.setId(f"ds_{scenario}_{index}")
            dataset.setLabel(symbol); dataset.setDataReference(generator.getId())
    return sed


def run(model_path, model_format, experiment_path, output):
    import libsbml
    import libsedml
    import numpy as np
    import tellurium as te
    model_path, experiment_path, output = Path(model_path), Path(experiment_path), Path(output)
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}")
    document, issues = model_document(model_path, model_format)
    config = validate_experiment(json.loads(experiment_path.read_text(encoding="utf-8"),
                                           object_pairs_hook=unique_json_object), document.getModel())
    output.mkdir(parents=True)
    selections = ["time"] + [f"[{s}]" for s in config["species"]]
    results, model_files, initial_tolerances = {}, [], {}
    for scenario, changes in config["scenarios"].items():
        # Fresh SBML per condition avoids reset/state carryover ambiguity.
        condition = document.clone()
        for symbol, value in changes.items():
            condition.getModel().getParameter(symbol).setValue(value)
        sbml = libsbml.writeSBMLToString(condition)
        model_file = output / f"model_{scenario}.xml"; model_file.write_text(sbml); model_files.append(model_file)
        runner = te.loadSBMLModel(sbml)
        runner.conservedMoietyAnalysis = False
        runner.setIntegrator("cvode")
        integrator = runner.getIntegrator()
        integrator.relative_tolerance = config["relative_tolerance"]
        integrator.absolute_tolerance = config["absolute_tolerance"]
        integrator.stiff = True
        integrator.variable_step_size = False
        initial_tolerances[scenario] = {
            runner.model.getStateVectorId(i): float(value)
            for i, value in enumerate(integrator.getAbsoluteToleranceVector())}
        values = np.asarray(runner.simulate(start=0., end=config["end_time"], points=config["points"],
                                           selections=selections))
        if values.shape != (config["points"], len(selections)) or not np.isfinite(values).all():
            raise RuntimeError(f"{scenario}: invalid simulation output")
        results[scenario] = values
        with (output / f"{scenario}.csv").open("w", newline="") as handle:
            writer = csv.writer(handle); writer.writerow(selections); writer.writerows(values)
    sed = make_sedml(config, config["scenarios"], document.getModel().getURI())
    sed_path = output / "experiment.sedml"
    libsedml.writeSedMLToFile(sed, str(sed_path))
    parsed_sed = libsedml.readSedMLFromFile(str(sed_path))
    sed_issues = [{"severity": parsed_sed.getError(i).getSeverityAsString(), "message": parsed_sed.getError(i).getMessage()}
                  for i in range(parsed_sed.getNumErrors())]
    if any(issue["severity"] in {"Error", "Fatal"} for issue in sed_issues):
        raise ValueError("Generated SED-ML failed validation")
    archive = output / "experiment.omex"
    te.createCombineArchive(str(archive), [str(p) for p in model_files] + [str(sed_path)],
        [p.name for p in model_files] + [sed_path.name],
        ["http://identifiers.org/combine.specifications/sbml"] * len(model_files) + ["http://identifiers.org/combine.specifications/sed-ml"],
        [False] * len(model_files) + [True])
    # Replay only this generated archive; no arbitrary archive extraction entry point.
    replay = te.executeCombineArchive(str(archive), createOutputs=False)
    if len(replay) != 1:
        raise RuntimeError("Expected one SED-ML document in generated archive")
    generators = next(iter(replay.values()))["dataGenerators"]
    replay_errors = {}
    for scenario, values in results.items():
        replayed = np.column_stack([generators[f"dg_{scenario}_{i}"].reshape(-1) for i in range(len(selections))])
        np.testing.assert_allclose(replayed, values, rtol=config["relative_tolerance"] * 10,
                                   atol=config["absolute_tolerance"] * 10)
        replay_errors[scenario] = float(np.max(np.abs(replayed - values)))
    model = document.getModel()
    units = {"time": model.getTimeUnits(), "substance": model.getSubstanceUnits(), "volume": model.getVolumeUnits(),
             "species": {s: libsbml.UnitDefinition.printUnits(model.getSpecies(s).getDerivedUnitDefinition()) for s in config["species"]}}
    report = {"versions": {**dict(te.getVersionInfo()), "libcombine": importlib.metadata.version("python-libcombine"),
                           "python": platform.python_version(), "numpy": np.__version__}, "integrator": "cvode", "stiff": True, "experiment": config,
              "absolute_tolerance_semantics": "RoadRunner scalar adjustment factor, not fixed concentration error",
              "initial_state_absolute_tolerances": initial_tolerances,
              "source_model_sha256": hashlib.sha256(model_path.read_bytes()).hexdigest(),
              "experiment_sha256": hashlib.sha256(experiment_path.read_bytes()).hexdigest(),
              "sbml_validation_findings": issues, "sedml_parse_findings": sed_issues, "units": units,
              "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
              "archive_replay_max_absolute_difference": replay_errors,
              "minimum_concentration": {s: float(v[:, 1:].min()) for s, v in results.items()}}
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--format", choices=["sbml", "antimony"], required=True)
    parser.add_argument("--experiment", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.model, args.format, args.experiment, args.output), indent=2))


if __name__ == "__main__":
    main()

````
