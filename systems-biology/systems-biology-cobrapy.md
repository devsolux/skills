---
name: systems-biology-cobrapy
description: "Performs constraint-based metabolic modeling with COBRApy, including FBA, pFBA, FVA, gene knockouts, flux sampling, growth media, production envelopes, gap filling, and SBML model validation for systems biology and metabolic engineering."
relations: "systems-biology-13c-metabolic-flux, systems-biology-pathway-enrichment, systems-biology-tellurium"
metadata:
  category: "systems-biology"
  display-name: "COBRApy - Constraint-Based Reconstruction and Analysis"
  source-file: "systems-biology/systems-biology-cobrapy.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Performs constraint-based metabolic modeling with COBRApy, including FBA, pFBA, FVA, gene knockouts, flux sampling, growth media, production envelopes, gap filling, and SBML model validation for systems biology and metabolic…"
---

# COBRApy - Constraint-Based Reconstruction and Analysis

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize systems-biology-cobrapy --output /tmp/systems-biology-cobrapy-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for loading/building metabolic networks, optimizing their steady-state fluxes,
knockout screens, medium design, feasible-space sampling, and gap-filling hypotheses.
FBA is a constraint-based prediction; it does not infer kinetic rates or establish
experimental growth, thermodynamic feasibility, or flux identifiability.

## Setup and reproducibility

Targets **cobra 0.32.1** (import `cobra`), checked against its released source and
[current documentation](https://cobrapy.readthedocs.io/en/latest/).

```bash
uv pip install "cobra==0.32.1"
# Optional SciPy support for MATLAB I/O and array operations:
uv pip install "cobra[array]==0.32.1"
```

Plotting examples additionally require matplotlib, pandas, and seaborn. The
`cobra[chrr]` extra supplies hopsy for the new CHRR sampler; that optional backend
was documentation-reviewed, not executed in this refresh. In 0.32.1, `sample()`
defaults to `method="auto"` (CHRR when hopsy is installed, otherwise OptGP).
Choose the method explicitly to avoid environment-dependent changes.

Record model source/version/checksum, cobra and solver versions, objective,
medium, bounds, tolerances, and any random seed with each analysis. GLPK handles
the examples below; inspect `cobra.util.solver.solvers` before choosing an
optional solver. Use `"hybrid"` for its HiGHS/OSQP interface when installed;
the legacy `"osqp"` alias is deprecated. QP methods require a suitable backend.
Start with `processes=1`; scripts using multiprocessing need a guarded entry point.

## Workflow

### 1. Load, inspect, and validate a model

```python
from cobra.io import load_model

# These names are bundled: textbook, iJO1366, salmonella.
model = load_model("textbook")  # model.id is e_coli_core; 95 reactions
model.solver = "glpk"
print(model.id, len(model.reactions), len(model.metabolites), len(model.genes))
print(model.reactions.get_by_id("PFK").reaction)
print(model.reactions.PFK.gene_reaction_rule)
print(model.medium)

solution = model.optimize(raise_error=True)
assert solution.status == "optimal"
print(solution.objective_value, solution.fluxes["PFK"])
# error_value=None raises on a failed solve; the default instead returns NaN.
baseline = model.slim_optimize(error_value=None)
assert baseline > 0
```

`e_coli_core` is a remote BiGG identifier, **not** a bundled alias for `textbook`.
The released remote adapters encounter redirects on current BiGG/BioModels URLs;
see [model I/O](#resource-919d38abfaaab50e) for verified download routes
and local SBML loading. Do not assume `load_model` caches: its 0.32.1 implementation
accepts `cache` but does not use it. Save source files for reproducibility.

Check chemical formulas/charges and boundary annotations separately from solver
feasibility. Review excluded biomass/pseudo reactions and missing chemistry;
an empty imbalance dictionary alone cannot establish a chemically valid model.
The [validation workflow](#resource-87638ec0985efc91) distinguishes those cases.

### 2. Compare FBA, pFBA, and FVA under stated constraints

```python
from cobra.flux_analysis import pfba, geometric_fba, flux_variability_analysis

biomass_id = "Biomass_Ecoli_core"  # inspect IDs/objective for each new model
parsimonious = pfba(model)
print(parsimonious.fluxes[biomass_id])
# parsimonious.objective_value is the minimized total flux, not biomass growth.
centered = geometric_fba(model, processes=1)

fva = flux_variability_analysis(
    model, reaction_list=["PFK", "FBA", "PGI"],
    fraction_of_optimum=0.9, processes=1,
)
loopless_fva = flux_variability_analysis(
    model, reaction_list=["PFK", "FBA", "PGI"],
    fraction_of_optimum=0.9, loopless="fastSNP", processes=1,
)
print(fva)  # index: reaction ID; columns: minimum, maximum
```

FVA extrema are optimized separately and need not be jointly achievable.
`loopless="fastSNP"` computes loopless bounds; `"cycleFreeFlux"` is an alternative
that need not find the optimal bounds. Boolean `loopless` arguments are deprecated.
Loop removal does not impose measured Gibbs energies or metabolite concentrations.
Fractional objective thresholds here assume a positive biomass maximization
objective; use an explicit constraint for other objective signs/directions.

### 3. Knockouts and media

```python
from cobra.flux_analysis import single_gene_deletion
from cobra.medium import minimal_medium

results = single_gene_deletion(model, processes=1)
valid = results[results.status.eq("optimal") & results.growth.notna()]
low_growth = valid[valid.growth < 0.01 * baseline]  # declared 1% criterion
unresolved = results[~results.index.isin(valid.index)]
print(low_growth[["ids", "growth"]], unresolved[["ids", "status"]])

with model:
    medium = model.medium
    medium["EX_o2_e"] = 0.0
    model.medium = medium  # editing the returned dict alone does not change model
    anaerobic = model.optimize()
    print(anaerobic.status, anaerobic.objective_value)

min_medium = minimal_medium(model, 0.5 * baseline, minimize_components=True)
if min_medium is None:
    raise RuntimeError("No medium found at the requested growth target")
with model:
    model.medium = min_medium.to_dict()
    assert model.slim_optimize(error_value=None) >= 0.5 * baseline - 1e-6
```

Deletion results contain `ids` **sets**, `growth`, and `status`; the index is not a
pair MultiIndex. Double-deletion results also contain singleton sets (self-pairs).
Classify failed/infeasible solves separately from feasible low-growth mutants.
A knockout's `growth` column means the model's objective, so ensure it is biomass.

`model.medium` values are positive import bounds, not measured concentrations.
Exchange flux signs depend on reaction stoichiometry; the textbook's one-reactant
exchanges use negative flux for uptake. `open_exchanges=False` retains the allowed
nutrient universe while the optimizer selects a nutrient subset and its import
bounds; it does not fix the selected nutrients or amounts. `open_exchanges=True`
expands that universe and can choose unintended carbon sources. Minimal media can
be nonunique; validate the returned medium with the intended growth objective.

### 4. Sample the same feasible region as the FVA comparison

```python
from cobra.sampling import OptGPSampler

with model:
    model.reactions.get_by_id(biomass_id).lower_bound = 0.9 * baseline
    # The growth floor is already installed. fraction=0 adds no stronger optimum.
    sampled_fva = flux_variability_analysis(
        model, reaction_list=["PFK"], fraction_of_optimum=0.0, processes=1,
    )
    sampler = OptGPSampler(model, processes=1, thinning=100, seed=7)
    samples = sampler.sample(200)
    codes = sampler.validate(samples)
    assert (codes == "v").all(), "Inspect bound/equality violations"
    assert (samples[biomass_id] >= 0.9 * baseline - 1e-6).all()
print(samples["PFK"].describe(), sampled_fva)
```

FVA does not leave its objective-fraction constraint on the model; sampling a
fresh/unconstrained model explores a different space. Feasible samples are not
a confidence interval for measured biology. Inspect independent chains,
autocorrelation and effective sample size before interpreting distributions;
200 samples are a smoke test. Sampling can include internal cycles.

### 5. Production envelopes and design hypotheses

```python
from cobra.flux_analysis import production_envelope

with model:
    model.reactions.get_by_id(biomass_id).lower_bound = 0.1 * baseline
    envelope = production_envelope(
        model, reactions=["EX_glc__D_e"], objective="EX_ac_e",
        carbon_sources=["EX_glc__D_e"], points=8,
    )
print(envelope[["EX_glc__D_e", "flux_minimum", "flux_maximum"]])
```

These are acetate **flux** extrema; `carbon_yield_*` and `mass_yield_*` are
separate outputs, potentially NaN when inputs or formulas are unsuitable.
A multi-reaction grid needs a surface/heatmap, not an arbitrary connected line.
When zero flux is already allowed for the affected reactions, a knockout only
removes feasible states and cannot improve the global product maximum under
otherwise identical constraints. Check that knockout bound replacement does not
relax an original forced nonzero flux. The [design workflow](#resource-87638ec0985efc91)
screens the minimum product flux at a common growth requirement and also reports
maximum growth, an explicit model-based coupling hypothesis requiring validation.

### 6. Build and gap-fill carefully

Use `Model`, `Reaction`, `Metabolite`, `model.add_reactions([reaction])`, and
`reaction.gene_reaction_rule` to build the network. Set formulas and charges;
include water/protons when needed for balanced chemistry. Exchanges belong to
external metabolites, demands remove metabolites, and sinks permit both directions.
Do not add arbitrary ATP sources to make a model grow.

[The API reference](#resource-919d38abfaaab50e) includes a balanced toy
network and a gap-fill example with a known missing reaction. `gapfill` returns
**a list of reaction lists**, one per iteration; it does not modify the input
model. Candidate additions are hypotheses: check evidence, directionality,
chemistry, energy-generating cycles, and growth after adding copied reactions.

## Export and troubleshooting

Prefer SBML for exchange, JSON for interoperable tooling, YAML for inspection.
Round-trip the file and compare reaction IDs, bounds, objective, and growth.
Use context managers for temporary objective/bound/GPR changes. Inspect statuses
before reading fluxes; do not turn NaN or every solver failure into zero growth.
When debugging infeasibility, test medium changes inside `with model:` and record
which constraints changed. Feasibility after opening all nutrients does not
establish biological validity. Keep CSV/PNG output in the task's chosen directory.

- [API contracts and current download routes](#resource-919d38abfaaab50e)
- [Executed local workflows and their interpretation](#resource-87638ec0985efc91)
- [Release notes](https://github.com/opencobra/cobrapy/releases/tag/0.32.1)


## Runtime notes

### Environment and dependencies

Requires Python 3.9+ and cobra; examples tested with Python 3.12 and cobra 0.32.1. GLPK installs via swiglpk; commercial solvers need separate installation/licensing. Remote model downloads need network access; bundled textbook examples run offline.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/api_quick_reference.md`](#resource-919d38abfaaab50e)
- [`references/workflows.md`](#resource-87638ec0985efc91)

<a id="resource-919d38abfaaab50e"></a>

### `references/api_quick_reference.md`

<!-- embedded-resource: {"path":"references/api_quick_reference.md","encoding":"utf-8","bytes":16368,"sha256":"5cb2aae6ec45947e41e703fc25f2e0fc049001c3613c1da41b0c110b95e5c23c"} -->
````markdown
# COBRApy API reference

Checked against cobra **0.32.1** installed signatures/source and current official
docs. Examples with `model` assume a fresh `load_model("textbook")`; placeholders
such as `filename` are illustrative, not standalone runnable commands.

## Model I/O and repository contracts

```python
from cobra.io import (
    load_model, read_sbml_model, write_sbml_model,
    load_json_model, save_json_model, load_yaml_model, save_yaml_model,
    load_matlab_model, save_matlab_model,
)

model = load_model("textbook")  # Local, model.id == "e_coli_core"
# Also local: load_model("iJO1366"), load_model("salmonella")
# Remote illustrative calls; adapters may fail at redirects (see below):
# model = load_model("e_coli_core")
# model = load_model("iML1515")

# Illustrative file I/O: use your actual paths.
# model = read_sbml_model("model.xml.gz")
# write_sbml_model(model, "model.xml")
# save_json_model(model, "model.json", pretty=True)
# model = load_json_model("model.json")
# save_yaml_model(model, "model.yml")
# model = load_yaml_model("model.yml")
# save_matlab_model(model, "model.mat", varname="model")
# model = load_matlab_model("model.mat", variable_name="model")
```

MATLAB I/O needs SciPy (`cobra[array]`). Keep the default SBML `f_replace` mapping
unless intentionally preserving SBML-encoded IDs; `f_replace={}` disables prefix
and character conversion. Verify identifiers after round-trip before selecting an
objective. Formats may not retain arbitrary custom solver constraints; store those
separately and reconstruct them on reload.

`load_model(model_id, repositories=..., cache=True)` searches bundled data, BiGG,
then BioModels. In released 0.32.1 the `cache` argument is unused despite its
docstring: save downloaded files explicitly. A non-404 HTTP failure aborts lookup;
it does not necessarily fall through to the next provider. Repository-specific
IDs are not interchangeable. The BioModels adapter only supports a directly listed
XML file; OMEX-only records require an explicitly chosen SBML extraction workflow.

Verified unauthenticated provider routes (2026-09-30):

| Provider | Request and response | Current adapter caveat |
| --- | --- | --- |
| BiGG | `GET https://bigg.ucsd.edu/static/models/{id}.xml.gz` returns gzip-compressed SBML; iML1515 parsed as 2,712 reactions | 0.32.1 uses HTTP and does not follow the HTTP-to-HTTPS redirect |
| BioModels files | `GET https://www.biomodels.org/model/files/{id}` with `Accept: application/json`; `main` is a list of file records with `name` and `fileSize` | 0.32.1 uses the bare hostname and does not follow its listing redirect |
| BioModels download | `GET https://www.biomodels.org/model/download/{id}?filename={name}` returns the selected file; follow redirects | Select an actual XML name from the listing, not an invented name or arbitrary first file |

These are single-model/file operations with no pagination or credentials. The
`MODEL1510010000` listing and selected XML download were executed and parsed. That BioModels file lacked an optimization objective and many explicit flux bounds,
so its successful parse is not a validated FBA model. SDK
remote failures were observed separately; they do not mean the services retired.

A bounded BiGG fallback, executed on iML1515:

```python
from pathlib import Path
from urllib.request import urlopen
from cobra.io import read_sbml_model

path = Path("iML1515.xml.gz")  # Use the task's output directory.
with urlopen("https://bigg.ucsd.edu/static/models/iML1515.xml.gz", timeout=30) as response:
    data = response.read(16 * 1024 * 1024 + 1)
if len(data) > 16 * 1024 * 1024:
    raise ValueError("Model exceeds this example's 16 MiB download limit")
path.write_bytes(data)
model = read_sbml_model(path)
assert len(model.reactions) == 2712
```

For BioModels, fetch the JSON listing, choose `main` entries whose `name` ends in
`.xml`, URL-encode that filename using `urllib.parse.urlencode`, and use the download
route in the table with the same finite timeout/size check. Save the original file,
retrieval date and checksum. Do not assume every SBML record is a constraint-based
metabolic model with the required objective and flux bounds.

## Core objects and editing

```python
from cobra import Model, Reaction, Metabolite, Gene
from cobra.io import load_model

model = load_model("textbook")
reaction = model.reactions.get_by_id("PFK")
metabolite = model.metabolites.get_by_id("atp_c")
print(reaction.bounds, reaction.gene_reaction_rule, metabolite.formula)
print(model.exchanges, model.demands, model.sinks, model.boundary)

# DictList.query uses a regular expression, case-sensitive by default.
import re
matches = model.reactions.query(re.compile("atp", re.IGNORECASE))
glycolytic = model.reactions.query(lambda r: r.subsystem == "Glycolysis")
assert "PFK" in model.reactions

# Temporary changes are restored when the model context exits.
with model:
    reaction.bounds = (0, 5)
    reaction.gene_reaction_rule = "gene1 and (gene2 or gene3)"
    model.genes.get_by_id("gene1").knock_out()
    solution = model.optimize()
```

Use `add_reactions([reaction])`, not removed `add_reaction`. Set GPRs on reactions
so associated genes and reverse links are updated; do not mutate `model.genes`
directly to remove genes. For permanent deletion use
`cobra.manipulation.remove_genes(model, ["gene_id"], remove_reactions=True)` and
inspect affected GPRs/reactions. `remove_reactions([...])` accepts IDs or objects;
`remove_metabolites([...], destructive=False)` removes them from stoichiometries
and needs biological review.

`model.copy()` creates an independent model. To form a subset, copy each reaction:
`new_model.add_reactions([r.copy() for r in chosen_reactions])`; adding the same
Reaction objects to another model risks moving their model/solver associations.
A reaction is reversible when **both** `lower_bound < 0` and `upper_bound > 0`.

### Balanced toy network and gap filling

A mass/charge-balanced isomerization illustrates building without creating an
unphysical ATP source. Boundary reactions deliberately connect the model to its
environment. The toy's demand objective is product export, not a growth rate.

```python
from cobra import Model, Reaction, Metabolite
from cobra.flux_analysis import gapfill

model = Model("toy")
model.solver = "glpk"
a_e = Metabolite("a_e", formula="C6H12O6", charge=0, compartment="e")
a_c = Metabolite("a_c", formula="C6H12O6", charge=0, compartment="c")
b_c = Metabolite("b_c", formula="C6H12O6", charge=0, compartment="c")
transport = Reaction("T", lower_bound=0, upper_bound=1000)
transport.add_metabolites({a_e: -1, a_c: 1})
conversion = Reaction("A_TO_B", lower_bound=0, upper_bound=1000)
conversion.add_metabolites({a_c: -1, b_c: 1})
conversion.gene_reaction_rule = "(gene1 and gene2) or gene3"
model.add_reactions([transport, conversion])
model.add_boundary(a_e, type="exchange", lb=-10, ub=1000)
model.add_boundary(b_c, type="demand")
model.objective = "DM_b_c"
assert conversion.check_mass_balance() == {}
assert abs(model.slim_optimize(error_value=None) - 10) < 1e-6

universal = Model("candidates")
universal.add_reactions([conversion.copy()])
model.remove_reactions(["A_TO_B"])
assert abs(model.slim_optimize(error_value=None)) < 1e-6
solutions = gapfill(
    model, universal=universal, lower_bound=1.0,
    demand_reactions=False, exchange_reactions=False, iterations=1,
)
# Each entry is a LIST of Reaction objects; input model remains unchanged.
assert [[r.id for r in candidate] for candidate in solutions] == [["A_TO_B"]]
with model:
    model.add_reactions([r.copy() for r in solutions[0]])
    assert model.slim_optimize(error_value=None) >= 1 - 1e-6
```

`gapfill(..., penalties=None)` supports reaction-ID and category penalties
(`universal`, `exchange`, `demand`). Defaults permit added demand reactions but not
exchanges. `iterations=5` reuses one GapFiller and increases costs of used reactions;
five fresh calls do not preserve that penalty history or guarantee unique answers.
For real data, use a curated universal reaction model with matched metabolite IDs,
compartments, chemistry and directionality. Do not treat a MILP-selected reaction
as evidence that the organism encodes it.

## Optimization and solution interpretation

```python
from cobra.io import load_model
from cobra.flux_analysis import pfba, geometric_fba

model = load_model("textbook")
solution = model.optimize(raise_error=True)
print(solution.status, solution.objective_value)
print(solution.fluxes, solution.shadow_prices, solution.reduced_costs)
value = model.slim_optimize(error_value=None)
with model:
    model.objective = "ATPM"  # Also accepts Reaction or {Reaction: coefficient}.
    model.objective_direction = "max"
    atp_solution = model.optimize(raise_error=True)
    print("ATPM flux:", atp_solution.objective_value)  # Not biomass growth.

parsimonious = pfba(model, fraction_of_optimum=1.0)
centered = geometric_fba(model, epsilon=1e-6, max_tries=200, processes=1)
```

`pfba` first optimizes the specified objective, then minimizes total absolute flux.
Its returned objective is that secondary sum. Read the biomass flux explicitly.
Dual values are solver/problem dependent; integer problems need not provide them.
A default `slim_optimize()` failure returns NaN; use `error_value=None` to raise.
Do not label any feasible objective as growth unless it is the growth objective.

`model.solver.configuration` exposes `timeout`, `verbosity` and supported tolerance
settings. Inspect `cobra.util.solver.solvers` before selecting `glpk`, `hybrid`,
`cplex`, or `gurobi`. Optional commercial solvers require installation/licensing;
GLPK does not support quadratic objectives. Set and report realistic tolerances,
not a silently unsupported solver-specific setting.

## Analysis contracts

| Operation | Relevant arguments | Return and interpretation |
| --- | --- | --- |
| `flux_variability_analysis` | `reaction_list=None`, `loopless=None`, `fraction_of_optimum=1.0`, `pfba_factor=None`, `processes=1` | DataFrame indexed by reaction ID, `minimum`/`maximum`; extrema optimized independently |
| `single_gene_deletion` | `gene_list=None`, `method="fba"`, `solution=None`, `processes=1` | DataFrame columns `ids` (set), `growth`, `status` |
| `single_reaction_deletion` | `reaction_list=None`, same method/solution/process arguments | Same schema; objective must be growth to call the result growth |
| `double_gene_deletion` | `gene_list1`, `gene_list2`, method/solution/process arguments | Same schema; singleton sets are self-pairs, not double mutants |
| `double_reaction_deletion` | `reaction_list1`, `reaction_list2`, method/solution/process arguments | Same schema; no MultiIndex assumption |
| `find_blocked_reactions` | `reaction_list=None`, `zero_cutoff=None`, `open_exchanges=False`, `processes=1` | List of **ID strings** in released implementation; cutoff cannot be smaller than model tolerance |
| `find_essential_genes` / `find_essential_reactions` | `threshold=None`, `processes=1` | Sets of Gene / Reaction objects; default cutoff is 1% of objective optimum; inspect failed solves separately |
| `production_envelope` | `reactions`, `objective=None`, `carbon_sources=None`, `points=20`, `threshold=None` | Grid DataFrame with reaction coordinates, `flux_minimum`, `flux_maximum`, `carbon_yield_*`, `mass_yield_*`, `carbon_source` |

FVA loopless choices are `"fastSNP"` (optimal loopless bounds) and
`"cycleFreeFlux"` (loop removal without guaranteed optimal bounds); booleans are
deprecated. A `pfba_factor` greater than one caps the total flux relative to pFBA.
Loopless does not mean full thermodynamic consistency with measured energies.

`production_envelope` accepts IDs or reaction objects for scanned reactions.
The grid has `points ** len(reactions)` rows, so bound its dimension and resolution.
`threshold` is a numerical zero cutoff, not a minimum objective requirement;
default uses model tolerance. Set growth requirements explicitly. Yields need a
single interpretable output objective and suitable carbon/formula annotations;
missing or zero denominators can produce NaN. Two-axis plots should visualize the
objective value as a surface/color, not only scatter the input coordinates.

### Sampling

```python
from cobra.io import load_model
from cobra.sampling import sample, OptGPSampler, ACHRSampler

model = load_model("textbook")
samples = sample(model, n=20, method="achr", thinning=100, seed=7)
sampler = OptGPSampler(model, processes=1, thinning=100, seed=7)
samples = sampler.sample(20)
validation = sampler.validate(samples)
assert (validation == "v").all()
for batch in sampler.batch(10, 2):
    assert len(batch) == 10
```

`sample(..., method="auto")` now chooses CHRR if hopsy is installed, otherwise
OptGP. Use `"optgp"`, `"achr"`, or optional `"chrr"` explicitly. ACHR uses one
process; OptGP can return more than `n` samples when `n` is not divisible by
`processes`. CHRR requires `cobra[chrr]` and incurs an initial rounding cost;
that backend was not executed here. Validation codes `v`, `l`, `u`, `e` indicate
valid, lower-bound, upper-bound and equality checks; codes may combine violations.
Thinning and a passing feasibility check do not establish chain convergence.

### Media

```python
from cobra.medium import minimal_medium

medium = model.medium
medium["EX_glc__D_e"] = 10.0
medium["EX_o2_e"] = 20.0
model.medium = medium
min_medium = minimal_medium(
    model, min_objective_value=0.1, exports=False,
    minimize_components=False, open_exchanges=False,
)
```

There is **no `penalties` argument** to `minimal_medium` in 0.32.1. Its default
minimizes total import flux; `minimize_components=True` uses MILP to minimize
component count. With `open_exchanges=False`, the allowed nutrient universe stays
fixed but the optimizer selects the subset and import bounds within it. An integer
greater than one asks for alternative media. The
return is a Series, a DataFrame of alternatives, or None on failure. `exports`
controls whether exporting fluxes appear in the returned medium; it does not
control whether secretion is allowed in the model. The medium mapping lists
positive import bounds; assigning it closes omitted import directions while
retaining export bounds.

## Validation and summaries

`reaction.check_mass_balance()` returns elemental/charge imbalances or an empty
dict, but missing formulas or charges can prevent a meaningful check. The
`cobra.manipulation.check_mass_balance(model)` helper excludes annotated
boundary/biomass/pseudo reactions. `check_metabolite_compartment_formula(model)`
only checks whether nonempty formulas are alphanumeric: despite its name it does
not comprehensively validate chemical formulas, compartment assignment, or charges.
Use the explicit missing-data and exception reporting in [workflows](workflows.md).

`model.summary()`, `model.metabolites.atp_c.summary()` and
`model.reactions.PFK.summary()` return summary objects. `model.summary(fva=0.95)`
adds FVA at that fraction. Summaries often compute pFBA internally; state the
constraints and objective rather than treating them as measured fluxes.

## Official sources and release/source distinctions

- [0.32.1 release](https://github.com/opencobra/cobrapy/releases/tag/0.32.1)
- [Model I/O](https://cobrapy.readthedocs.io/en/latest/io.html)
- [Released model loader](https://github.com/opencobra/cobrapy/blob/0.32.1/src/cobra/io/web/load.py)
- [Released BiGG adapter](https://github.com/opencobra/cobrapy/blob/0.32.1/src/cobra/io/web/bigg_models_repository.py)
- [Released BioModels adapter](https://github.com/opencobra/cobrapy/blob/0.32.1/src/cobra/io/web/biomodels_repository.py)
- [BiGG iML1515 record](https://bigg.ucsd.edu/models/iML1515)
- [Model methods](https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/core/model/index.html)
- [Flux analysis](https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/flux_analysis/index.html)
- [Minimal medium signature](https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/medium/minimal_medium/index.html)
- [Released sampler selection](https://github.com/opencobra/cobrapy/blob/0.32.1/src/cobra/sampling/sampling.py)

Some generated API prose still describes the old deletion index or blocked-reaction
object type. The released implementation, tutorial tables and executed return
values are the authority for the schemas recorded here.

````

<a id="resource-87638ec0985efc91"></a>

### `references/workflows.md`

<!-- embedded-resource: {"path":"references/workflows.md","encoding":"utf-8","bytes":16071,"sha256":"7af68f9a4afd6cd14f2df92743e7b0226debf778dede50627be071093767fbc3"} -->
````markdown
# COBRApy workflows

The five Python workflows below were executed with cobra 0.32.1, GLPK, and Python
3.12 on the bundled textbook model. They are small demonstrations, not validated
predictions for an organism or condition. Run this setup first, then each workflow
independently; each loads a fresh model. Plotting needs matplotlib/seaborn. Choose
`OUTDIR` from the task context; authorization to produce outputs covers those files.

```python
from pathlib import Path
import cobra

OUTDIR = Path("cobrapy_output")
OUTDIR.mkdir(parents=True, exist_ok=True)
cobra.Configuration().solver = "glpk"
cobra.Configuration().processes = 1
```

## Workflow 1: Knockouts and synthetic-lethal candidates

The 1% wild-type growth threshold is an analysis choice. Separate successful
low-growth predictions from infeasible, numerical, or other unresolved solves.
The `ids` column contains sets, including singletons for self-pairs. Never derive
identifiers from the integer row index. GPR redundancy means one gene need not
correspond to one reaction. A bounded subset is a screen, not an exhaustive study.

```python
import pandas as pd
import matplotlib.pyplot as plt
from cobra.io import load_model
from cobra.flux_analysis import single_gene_deletion, double_gene_deletion

model = load_model("textbook")
baseline = model.slim_optimize(error_value=None)
assert baseline > 0
threshold = 0.01 * baseline
single_results = single_gene_deletion(model, processes=1)
valid_single = single_results[
    single_results.status.eq("optimal") & single_results.growth.notna()
].copy()
valid_single["gene"] = valid_single.ids.map(lambda ids: next(iter(ids)))
single_by_gene = valid_single.set_index("gene")["growth"]
low_growth = valid_single[valid_single.growth < threshold]
unresolved_single = single_results.drop(valid_single.index)
target_genes = sorted(single_by_gene[single_by_gene >= 0.5 * baseline].index)[:30]
double_results = double_gene_deletion(
    model, gene_list1=target_genes, gene_list2=target_genes, processes=1,
)
synthetic_lethals = double_results[
    double_results.status.eq("optimal")
    & double_results.growth.lt(threshold)
    & double_results.ids.map(
        lambda ids: len(ids) == 2
        and all(single_by_gene.get(g, float("nan")) >= 0.5 * baseline for g in ids)
    )
].copy()

fig, ax = plt.subplots()
valid_single.growth.hist(bins=25, ax=ax)
ax.axvline(baseline, color="red", linestyle="--", label="Wild type")
ax.set(xlabel="Predicted growth (1/h)", ylabel="Number of genes")
ax.legend()
fig.savefig(OUTDIR / "single_deletion_distribution.png", dpi=150)
plt.close(fig)
# Sort identifiers for reproducible, human-readable CSVs.
for name, table in [("single", single_results), ("double", double_results),
                    ("synthetic_lethals", synthetic_lethals)]:
    exported = table.assign(ids=table.ids.map(lambda ids: ";".join(sorted(ids))))
    exported.sort_values("ids").to_csv(OUTDIR / f"{name}_deletions.csv", index=False)
print("Low-growth single mutants:", len(low_growth))
print("Unresolved single mutants:", len(unresolved_single))
print("Candidate synthetic-lethal pairs:", len(synthetic_lethals))
```

## Workflow 2: Minimal and custom media

With `open_exchanges=False`, the **allowed nutrient universe stays fixed**. The
optimizer still **selects the nutrient subset and its import bounds** within that
universe; the selected nutrients and amounts are not fixed. This workflow therefore
minimizes component count within allowed nutrients, then rechecks the selected
medium. Opening all exchanges expands the allowed universe, permits alternative
carbon sources, and defines a different experiment. Minimal media may be nonunique; integer tolerances can affect tiny
imports. Report the objective, growth target and tested uptake units.

```python
import pandas as pd
from cobra.io import load_model
from cobra.medium import minimal_medium

model = load_model("textbook")
baseline = model.slim_optimize(error_value=None)
assert baseline > 0
minimal_media = {}
rechecked_growth = {}
for fraction in [0.25, 0.5, 0.75, 0.95]:
    target = fraction * baseline
    medium = minimal_medium(
        model, min_objective_value=target,
        minimize_components=True, open_exchanges=False,
    )
    if medium is None:
        raise RuntimeError(f"No medium found for growth {target}")
    with model:
        model.medium = medium.to_dict()
        growth = model.slim_optimize(error_value=None)
        assert growth >= target - 1e-6
    minimal_media[fraction] = medium
    rechecked_growth[fraction] = growth
pd.DataFrame(minimal_media).fillna(0).to_csv(OUTDIR / "minimal_media.csv")

# Retain valid IDs and other nutrients in this model; textbook has no EX_so4_e.
custom_medium = model.medium
custom_medium["EX_glc__D_e"] = 5.0
custom_medium["EX_o2_e"] = 0.0
with model:
    model.medium = custom_medium
    custom_growth = model.slim_optimize(error_value=None)
    limiting = []
    if custom_growth > model.tolerance:
        for exchange, bound in custom_medium.items():
            if bound <= 0:  # Doubling zero is not nutrient supplementation.
                continue
            with model:
                altered = model.medium
                altered[exchange] = 2 * bound
                model.medium = altered
                growth = model.slim_optimize(error_value=None)
                if growth > 1.01 * custom_growth:
                    limiting.append((exchange, growth / custom_growth - 1))
print("Custom growth:", custom_growth, "Candidate limiting imports:", limiting)
```

## Workflow 3: Matched FVA and sampling

FVA constraints are temporary. Explicitly install the growth floor **before**
creating the sampler. Compare samples with FVA from that same constrained model.
OptGP feasibility checks do not measure convergence; use independent seeds/chains,
trace plots and effective sample size for scientific inference. Correlation from
stoichiometric constraints is not evidence of regulation or causation.

```python
import matplotlib.pyplot as plt
import seaborn as sns
from cobra.io import load_model
from cobra.flux_analysis import flux_variability_analysis
from cobra.sampling import OptGPSampler

model = load_model("textbook")
biomass_id = "Biomass_Ecoli_core"
baseline = model.slim_optimize(error_value=None)
key_reactions = ["PFK", "FBA", "TPI", "GAPD", "PGK", "PGM", "ENO", "PYK"]
fva_optimal = flux_variability_analysis(
    model, reaction_list=key_reactions, fraction_of_optimum=1.0, processes=1,
)
with model:
    model.reactions.get_by_id(biomass_id).lower_bound = 0.9 * baseline
    fva_sampled = flux_variability_analysis(
        model, reaction_list=key_reactions, fraction_of_optimum=0.0, processes=1,
    )
    sampler = OptGPSampler(model, processes=1, thinning=100, seed=7)
    samples = sampler.sample(500)
    assert (sampler.validate(samples) == "v").all()
    assert (samples[biomass_id] >= 0.9 * baseline - 1e-6).all()

for reaction_id in key_reactions:
    assert samples[reaction_id].min() >= fva_sampled.loc[reaction_id, "minimum"] - 1e-6
    assert samples[reaction_id].max() <= fva_sampled.loc[reaction_id, "maximum"] + 1e-6
fig, ax = plt.subplots()
samples.PFK.hist(bins=25, ax=ax)
for bound in fva_sampled.loc["PFK", ["minimum", "maximum"]]:
    ax.axvline(bound, color="red", linestyle="--")
ax.set(xlabel="PFK flux (mmol/gDW/h)", ylabel="Frequency")
fig.savefig(OUTDIR / "matched_flux_distribution.png", dpi=150)
plt.close(fig)
correlation = samples[key_reactions].corr()
fig, ax = plt.subplots()
sns.heatmap(correlation, vmin=-1, vmax=1, center=0, cmap="coolwarm", ax=ax)
fig.tight_layout()
fig.savefig(OUTDIR / "flux_correlations.png", dpi=150)
plt.close(fig)
samples.to_csv(OUTDIR / "flux_samples.csv", index=False)
fva_optimal.to_csv(OUTDIR / "fva_optimal.csv")
fva_sampled.to_csv(OUTDIR / "fva_sampled.csv")
```

## Workflow 4: Product coupling at a common growth floor

For affected reactions whose bounds already allow zero, deletion removes feasible
flux states; it cannot increase the global product maximum if other constraints
are identical. Verify this premise: resetting a forced nonzero reaction to zero
can instead relax an original requirement. Instead, this screen asks whether
minimum acetate secretion increases at the **same absolute growth floor**, while
recording growth capacity and maximum secretion. A higher minimum is a conditional
coupling prediction, not proof of better experimental production. Ranking only one
arbitrary FBA solution can mistake alternate optima for improved production.

```python
import pandas as pd
import matplotlib.pyplot as plt
from cobra.io import load_model
from cobra.flux_analysis import production_envelope, flux_variability_analysis

model = load_model("textbook")
biomass_id = "Biomass_Ecoli_core"  # Explicit model-specific objective, not solver variable order.
product_id = "EX_ac_e"
baseline = model.slim_optimize(error_value=None)
growth_floor = 0.1 * baseline
with model:
    model.reactions.get_by_id(biomass_id).lower_bound = growth_floor
    envelope = production_envelope(
        model, reactions=["EX_glc__D_e"], objective=product_id,
        carbon_sources=["EX_glc__D_e"], points=12,
    )
    wt_range = flux_variability_analysis(
        model, reaction_list=[product_id], fraction_of_optimum=0.0, processes=1,
    ).loc[product_id]
    records = []
    for gene in sorted(model.genes, key=lambda g: g.id):
        with model:
            gene.knock_out()
            growth_solution = model.optimize()
            record = {"gene": gene.id, "status": growth_solution.status}
            if growth_solution.status == "optimal":
                product_range = flux_variability_analysis(
                    model, reaction_list=[product_id], fraction_of_optimum=0.0,
                    processes=1,
                ).loc[product_id]
                record.update(max_growth=growth_solution.objective_value,
                              product_min=product_range.minimum,
                              product_max=product_range.maximum)
            records.append(record)
knockout_results = pd.DataFrame(records)
feasible = knockout_results[knockout_results.status.eq("optimal")].copy()
# Bounds can differ by solver tolerance, but a strict subset cannot raise the maximum.
assert (feasible.product_max <= wt_range.maximum + 1e-6).all()
candidates = feasible[feasible.product_min > wt_range.minimum + 1e-6]
candidates = candidates.sort_values("product_min", ascending=False)
knockout_results.to_csv(OUTDIR / "product_coupling_screen.csv", index=False)

plot_data = envelope.assign(uptake=-envelope.EX_glc__D_e).sort_values("uptake")
fig, ax = plt.subplots()
ax.plot(plot_data.uptake, plot_data.flux_maximum, label="Maximum acetate flux")
ax.plot(plot_data.uptake, plot_data.flux_minimum, label="Minimum acetate flux")
ax.set(xlabel="Glucose uptake (mmol/gDW/h)", ylabel="Acetate secretion (mmol/gDW/h)")
ax.legend()
fig.savefig(OUTDIR / "production_envelope.png", dpi=150)
plt.close(fig)
print("Conditional coupling candidates:", len(candidates))
```

Do not automatically combine the best single knockouts: rerun combined genotypes
under the identical medium and growth requirement. Report failed statuses and any
trade-off in growth or secretion bounds. Yield requires a nonzero, correctly
oriented substrate flux; flux units are not yield units.

## Workflow 5: Validation and bounded diagnostics

Feasibility, chemistry, connectivity, and loop constraints answer different
questions. Missing formulas/charges make chemical validation incomplete. Boundary,
biomass and pseudoreactions have deliberate bookkeeping exceptions; inspect them
rather than declaring every nonzero imbalance an error. A direction-aware local
dead-end screen is only a topology heuristic, not flux consistency.

```python
import pandas as pd
from cobra.io import load_model
from cobra.flux_analysis import find_blocked_reactions, flux_variability_analysis

model = load_model("textbook")
solution = model.optimize()
status = solution.status
objective_value = solution.objective_value if status == "optimal" else None
missing_chemistry = [m.id for m in model.metabolites if not m.formula or m.charge is None]
excluded_sbo = {"SBO:0000627", "SBO:0000628", "SBO:0000629", "SBO:0000631", "SBO:0000632"}
excluded_ids = {"Biomass_Ecoli_core"} | {r.id for r in model.boundary}
unbalanced = {}
unchecked = []
for reaction in model.reactions:
    if reaction.id in excluded_ids or reaction.annotation.get("sbo") in excluded_sbo:
        continue
    if any(m.id in missing_chemistry for m in reaction.metabolites):
        unchecked.append(reaction.id)
        continue
    try:
        imbalance = reaction.check_mass_balance()
    except ValueError:
        unchecked.append(reaction.id)
        continue
    if imbalance:
        unbalanced[reaction.id] = imbalance

tol = model.tolerance
dead_end_candidates = []
for met in model.metabolites:
    producers, consumers = set(), set()
    for reaction in met.reactions:
        coefficient = reaction.metabolites[met]
        if (coefficient > 0 and reaction.upper_bound > tol) or (coefficient < 0 and reaction.lower_bound < -tol):
            producers.add(reaction.id)
        if (coefficient < 0 and reaction.upper_bound > tol) or (coefficient > 0 and reaction.lower_bound < -tol):
            consumers.add(reaction.id)
    if not producers or not consumers:
        dead_end_candidates.append(met.id)

# Exact stoichiometric duplicates only; compare bounds/GPRs before merging anything.
seen, duplicates = {}, []
for reaction in model.reactions:
    key = tuple(sorted((m.id, c) for m, c in reaction.metabolites.items()))
    if key in seen:
        duplicates.append((seen[key], reaction.id))
    else:
        seen[key] = reaction.id
orphan_genes = [g.id for g in model.genes if not g.reactions]
blocked, loop_sensitive = None, None
if status == "optimal":
    blocked = find_blocked_reactions(model, open_exchanges=False, processes=1)
    subset = ["PFK", "FRD7", "SUCDi"]
    ordinary = flux_variability_analysis(model, subset, processes=1)
    loopless = flux_variability_analysis(model, subset, loopless="fastSNP", processes=1)
    loop_sensitive = [rid for rid in subset if
                      ordinary.loc[rid, "maximum"] > loopless.loc[rid, "maximum"] + 1e-6
                      or ordinary.loc[rid, "minimum"] < loopless.loc[rid, "minimum"] - 1e-6]
else:
    print("[FAIL] Original model status:", status)
    with model:
        medium = {r.id: 1000.0 for r in model.exchanges}
        model.medium = medium
        diagnostic = model.optimize()
        print("Open-import diagnostic status:", diagnostic.status)
    # Do not overwrite the original status or claim a structural cause from this alone.
report = {
    "model_id": model.id, "status": status, "objective_value": objective_value,
    "missing_chemistry": len(missing_chemistry), "unchecked_internal": len(unchecked),
    "unbalanced_internal": len(unbalanced), "dead_end_candidates": len(dead_end_candidates),
    "exact_duplicate_pairs": len(duplicates), "orphan_genes": len(orphan_genes),
    "blocked_in_current_medium": None if blocked is None else len(blocked),
    "loop_sensitive_in_tested_subset": None if loop_sensitive is None else len(loop_sensitive),
}
pd.DataFrame([report]).to_csv(OUTDIR / "validation_report.csv", index=False)
print(report)
```

A negative loop screen on three reactions is not a whole-model thermodynamic
certificate. Growth, knockouts, media, and sampling all depend on the model's
objective, uptake bounds, maintenance costs, and solver tolerances.

## Official sources

- [Deletion tutorial](https://cobrapy.readthedocs.io/en/latest/deletions.html)
- [Media tutorial](https://cobrapy.readthedocs.io/en/latest/media.html)
- [Sampling tutorial](https://cobrapy.readthedocs.io/en/latest/sampling.html)
- [FVA API and loopless methods](https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/flux_analysis/variability/index.html)
- [Production-envelope API](https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/flux_analysis/phenotype_phase_plane/index.html)

````
