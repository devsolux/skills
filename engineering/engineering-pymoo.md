---
name: engineering-pymoo
description: "Solves and validates single-, multi-, and many-objective optimization with pymoo, including NSGA-II, NSGA-III, MOEA/D, constraints, Pareto approximations, reference directions, and ZDT/DTLZ benchmarks for engineering and research problems."
relations: "engineering-cantera, engineering-fluidsim, engineering-pybamm, engineering-simpy, specialized-supply-chain-strategist"
metadata:
  category: "engineering"
  display-name: "Pymoo - Multi-Objective Optimization in Python"
  source-file: "engineering/engineering-pymoo.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Solves and validates single-, multi-, and many-objective optimization with pymoo, including NSGA-II, NSGA-III, MOEA/D, constraints, Pareto approximations, reference directions, and ZDT/DTLZ benchmarks for engineering and…"
---

# Pymoo - Multi-Objective Optimization in Python

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize engineering-pymoo --output /tmp/engineering-pymoo-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Pymoo is a comprehensive Python framework for optimization with emphasis on multi-objective problems. Solve single and multi-objective optimization using state-of-the-art algorithms (NSGA-II/III, MOEA/D, SPEA2), benchmark problems (ZDT, DTLZ), customizable genetic operators, and multi-criteria decision making methods. Excels at finding trade-off solutions (Pareto fronts) for problems with conflicting objectives. Targets stable **pymoo 0.6.2**, reviewed 2026-10-01 against current official docs and native toy runs.

## Installation

```bash
uv pip install "pymoo==0.6.2"
```

For reproducible environments, pin a version: `uv pip install "pymoo==0.6.2"`.

**Dependencies:** The released 0.6.2 wheel requires NumPy, SciPy, moocore, autograd, cma, matplotlib, alive_progress, and Deprecated. NumPy 2.x is supported. The current installation prose describes some dependencies as optional; the released package metadata governs installation. Joblib, Optuna and dill are separate dependencies for the corresponding recipes.

**Documentation:** https://pymoo.org/ — LLM-friendly index: https://pymoo.org/llms.txt

## When to Use This Skill

This skill should be used when:
- Solving optimization problems with one or multiple objectives
- Finding Pareto-optimal solutions and analyzing trade-offs
- Implementing evolutionary algorithms (GA, DE, PSO, NSGA-II/III)
- Working with constrained optimization problems
- Benchmarking algorithms on standard test problems (ZDT, DTLZ, WFG)
- Customizing genetic operators (crossover, mutation, selection)
- Visualizing high-dimensional optimization results
- Making decisions from multiple competing solutions
- Handling binary, discrete, continuous, or mixed-variable problems

## Core Concepts

### The Unified Interface

Pymoo uses a consistent `minimize()` function for all optimization tasks:

```python
from pymoo.optimize import minimize

result = minimize(
    problem,        # What to optimize
    algorithm,      # How to optimize
    termination,    # When to stop
    seed=1,
    verbose=True
)
```

**Result object contains:**
- `result.X`: Decision variables of optimal solution(s)
- `result.F`: Objective values of optimal solution(s)
- `result.G`: Raw inequality values (`g(x) <= 0` is feasible)
- `result.H`: Raw equality residuals
- `result.CV`: Aggregated constraint violation under the configured tolerances
- `result.algorithm`: Final algorithm state; history is retained when requested

**Check feasibility before plotting or selecting:** If no feasible solution was found, `result.X` and `result.F` can be `None`. With `return_least_infeasible=True`, a returned candidate can still violate constraints; report its `CV` and residuals instead of calling it feasible. Re-evaluate chosen candidates against the original physical constraints after any normalization or repair. See the [result contract](https://pymoo.org/interface/result.html).

### Problem Definition Styles

Pymoo supports three problem definition styles:

- **`Problem`**: Vectorized — `_evaluate` receives a batch of solutions (matrix)
- **`ElementwiseProblem`**: One solution per call — recommended for custom problems and parallel evaluation
- **`FunctionalProblem`**: Define objectives and constraints as separate functions without subclassing

### Problem Types

**Single-objective:** One objective to minimize; negate a maximization objective and record the conversion
**Multi-objective:** 2-3 conflicting objectives → Pareto front
**Many-objective:** 4+ objectives → High-dimensional Pareto front
**Constrained:** Objectives + inequality/equality constraints
**Mixed-variable:** Continuous, integer, binary, and categorical variables in one problem
**Dynamic:** Time-varying objectives or constraints

## Quick Start Workflows

Nine workflows and context-dependent adaptation snippets are in
[references/quick_start_workflows.md](#resource-61a05eedd8f0f353):

| # | Workflow | Use when |
| --- | --- | --- |
| 1 | Single-objective optimization | one objective, GA or DE |
| 2 | Multi-objective (2-3 objectives) | NSGA-II and a Pareto front |
| 3 | Many-objective (4+ objectives) | NSGA-III or reference-direction methods |
| 4 | Custom problem definition | subclassing `Problem` / `ElementwiseProblem` |
| 5 | Constraint handling | inequality and equality constraints |
| 6 | Decision making from a Pareto front | scalarization and MCDM selection |
| 7 | Visualization | scatter, PCP, radviz, and heatmap views |
| 8 | Parallel evaluation | threads or joblib for expensive objectives |
| 9 | Mixed-variable optimization | integer, binary, and categorical variables |

## Algorithm Selection Guide

### Single-Objective Problems

| Algorithm | Best For | Key Features |
|-----------|----------|--------------|
| **GA** | General-purpose | Flexible, customizable operators |
| **DE** | Continuous optimization | Good global search |
| **PSO** | Smooth landscapes | Fast convergence |
| **CMA-ES** | Difficult/noisy problems | Self-adapting |

### Multi-Objective Problems (2-3 objectives)

| Algorithm | Best For | Key Features |
|-----------|----------|--------------|
| **NSGA-II** | Standard benchmark | Fast, reliable, well-tested |
| **SPEA2** | Strength/density survival | Strength-based fitness, truncation for diversity |
| **R-NSGA-II** | Preference regions | Reference point guidance |
| **MOEA/D** | Decomposable problems | Scalarization approach |

### Many-Objective Problems (4+ objectives)

| Algorithm | Best For | Key Features |
|-----------|----------|--------------|
| **NSGA-III** | 4-15 objectives | Reference direction-based |
| **RVEA** | Adaptive search | Reference vector evolution |
| **AGE-MOEA** | Complex landscapes | Adaptive geometry |

### Constrained Problems

| Approach | Algorithm | When to Use |
|----------|-----------|-------------|
| Feasibility-first | NSGA-II, GA and compatible algorithms | Feasible candidates available |
| Specialized | SRES, ISRES | Heavy constraints |
| Penalty | GA + penalty | Algorithm compatibility |

Algorithm choices are starting points, not performance guarantees. Pymoo MOEA/D does not support constraints directly.

**See:** `references/algorithms.md` for algorithm parameters and restrictions

## Benchmark Problems

### Quick problem access:
```python
from pymoo.problems import get_problem

# Single-objective
problem = get_problem("rastrigin", n_var=10)
problem = get_problem("rosenbrock", n_var=10)

# Multi-objective
problem = get_problem("zdt1")        # Convex front
problem = get_problem("zdt2")        # Non-convex front
problem = get_problem("zdt3")        # Disconnected front

# Many-objective
problem = get_problem("dtlz2", n_obj=5, n_var=12)
problem = get_problem("dtlz7", n_obj=4)
```

**See:** `references/problems.md` for complete test problem reference

## Genetic Operator Customization

### Standard operator configuration:
```python
from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM

algorithm = GA(
    pop_size=100,
    crossover=SBX(prob=0.9, eta=15),
    mutation=PM(eta=20),
    eliminate_duplicates=True
)
```

### Operator selection by variable type:

**Continuous variables:**
- Crossover: SBX (Simulated Binary Crossover)
- Mutation: PM (Polynomial Mutation)

**Binary variables:**
- Crossover: TwoPointCrossover, UniformCrossover
- Mutation: BitflipMutation

**Permutations (TSP, scheduling):**
- Crossover: OrderCrossover (OX)
- Mutation: InversionMutation

**See:** `references/operators.md` for comprehensive operator reference

## Performance and Troubleshooting

### Common issues and solutions:

**Problem: Algorithm not converging**
- Increase population size
- Increase number of generations
- Check if problem is multimodal (try different algorithms)
- Verify constraints are correctly formulated

**Problem: Poor Pareto front distribution**
- For NSGA-III: Adjust reference directions
- Increase population size
- Check for duplicate elimination
- Verify problem scaling

**Problem: Few feasible solutions**
- Use constraint-as-objective approach
- Apply repair operators
- Try SRES/ISRES for constrained problems
- Check constraint formulation (should be g <= 0)

**Problem: High computational cost**
- Reduce population size
- Decrease number of generations
- Use simpler operators
- Enable parallel evaluation via `elementwise_runner` (see Workflow 8)

### Best practices:

1. **Use consistent scales** and minimization signs; resolve constant objective columns before normalization
2. **Record seeds and versions**, then compare multiple seeds at matched evaluation budgets
3. **Use callbacks** for lightweight diagnostics; `save_history=True` deep-copies algorithm states
4. **Visualize results** to understand solution quality
5. **Compare with true Pareto front** when available
6. **Use appropriate termination criteria** (generations, evaluations, tolerance)
7. **Tune operator parameters** for problem characteristics

## Resources

This skill includes comprehensive reference documentation and executable examples:

### references/
Detailed documentation for in-depth understanding:

- **algorithms.md**: Complete algorithm reference with parameters, usage, and selection guidelines
- **problems.md**: Benchmark test problems (ZDT, DTLZ, WFG) with characteristics
- **operators.md**: Genetic operators (sampling, selection, crossover, mutation) with configuration
- **visualization.md**: All visualization types with examples and selection guide
- **constraints_mcdm.md**: Constraint handling techniques and multi-criteria decision making methods
- **parallelization.md**: Parallel evaluation with StarmapParallelization and JoblibParallelization
- [**lifecycle.md**](#resource-0ed12a6a5b086c62): Termination, callbacks, algorithm copying, checkpoint/resume, and stochastic validation

**Search patterns for references:**
- Algorithm details: `grep -r "NSGA-II\|NSGA-III\|MOEA/D" references/`
- Constraint methods: `grep -r "Feasibility First\|Penalty\|Repair" references/`
- Visualization types: `grep -r "Scatter\|PCP\|Petal" references/`

### scripts/
Executable examples demonstrating common workflows:

- **single_objective_example.py**: Basic single-objective optimization with GA
- **multi_objective_example.py**: Multi-objective optimization with NSGA-II, visualization
- **many_objective_example.py**: Many-objective optimization with NSGA-III, reference directions
- **custom_problem_example.py**: Defining custom problems (constrained and unconstrained)
- **decision_making_example.py**: Multi-criteria decision making with different preferences

The bundled demos use bounded populations/generations and do not establish convergence. Native verification covered serial GA/NSGA-II/III, constraint equations, operators, MCDM/indicators, thread runners, and checkpoint continuity. Process/distributed workers, dynamic algorithms, video encoding, and expensive external models were not executed. Pymoo is a local Python library; no remote API endpoint or credential is required for these workflows.

**Run examples from the skill directory** (use `MPLBACKEND=Agg` for headless plotting):
```bash
python3 scripts/single_objective_example.py
python3 scripts/multi_objective_example.py
python3 scripts/many_objective_example.py
python3 scripts/custom_problem_example.py
python3 scripts/decision_making_example.py
```

Official review sources: [release notes](https://pymoo.org/versions.html), [problem definition](https://pymoo.org/interface/problem.html), [result](https://pymoo.org/interface/result.html), and sources linked in each reference.

## Additional Notes

**Common patterns:**
- Use `ElementwiseProblem` for custom problems (or `FunctionalProblem` for function-based definitions)
- Use `vars` dict with typed variables for mixed-variable problems
- Constraints formulated as `g(x) <= 0` and `h(x) = 0`
- Reference directions required for NSGA-III
- Normalize objectives before MCDM
- Use bounded termination such as `('n_gen', N)` or `DefaultMultiObjectiveTermination(ftol=0.001, n_max_gen=100)`; the `f_tol` factory name is obsolete
- Das-Dennis direction count is `C(p + m - 1, m - 1)`; budget population size before choosing partitions
- An obtained nondominated set is a Pareto approximation, not a global optimality certificate
- PseudoWeights matches pseudo-weight vectors, not a weighted sum; validate weights and finite, varying objective columns


## Runtime notes

### Environment and dependencies

Requires Python 3.10+ and pymoo 0.6.2 with its NumPy, SciPy, matplotlib and autograd dependencies. Optional joblib for parallel runners, optuna for its algorithm wrapper, and dill for checkpoints. Network needed for installation only.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "0.6.2"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/algorithms.md`](#resource-1a85c2f5be6d8b1b)
- [`references/constraints_mcdm.md`](#resource-625981a32d1287a4)
- [`references/lifecycle.md`](#resource-0ed12a6a5b086c62)
- [`references/operators.md`](#resource-8a816ab976d449e0)
- [`references/parallelization.md`](#resource-f7ef2f192efcc47d)
- [`references/problems.md`](#resource-5f3205194c9e4f53)
- [`references/quick_start_workflows.md`](#resource-61a05eedd8f0f353)
- [`references/visualization.md`](#resource-00df5cf15abd2f31)
- [`scripts/custom_problem_example.py`](#resource-8d8af5411d44308a)
- [`scripts/decision_making_example.py`](#resource-df90bd98603dd7f9)
- [`scripts/many_objective_example.py`](#resource-9c9af599e7e03726)
- [`scripts/multi_objective_example.py`](#resource-0cce01fa8ff1a460)
- [`scripts/single_objective_example.py`](#resource-58014cf46f25899e)

<a id="resource-1a85c2f5be6d8b1b"></a>

### `references/algorithms.md`

<!-- embedded-resource: {"path":"references/algorithms.md","encoding":"utf-8","bytes":9405,"sha256":"c60fac31687128d0b12719a01c6a24ebe18966f3ade34b45714ffb8ae2c45020"} -->
````markdown
# Pymoo Algorithms Reference

Reference for pymoo 0.6.2. Selection guidance is heuristic; compare seeds at matched evaluation budgets. Continuous defaults do not automatically support every variable type.

## Single-Objective Optimization Algorithms

### Genetic Algorithm (GA)
**Purpose:** General-purpose single-objective evolutionary optimization
**Best for:** Continuous problems with default operators; discrete types require compatible operators
**Algorithm type:** (μ+λ) genetic algorithm

**Key parameters:**
- `pop_size`: Population size (default: 100)
- `sampling`: Initial population generation strategy
- `selection`: Parent selection mechanism (default: Tournament)
- `crossover`: Recombination operator (default: SBX)
- `mutation`: Variation operator (default: Polynomial)
- `eliminate_duplicates`: Remove redundant solutions (default: True)
- `n_offsprings`: Offspring per generation

**Usage:**
```python
from pymoo.algorithms.soo.nonconvex.ga import GA
algorithm = GA(pop_size=100, eliminate_duplicates=True)
```

### Differential Evolution (DE)
**Purpose:** Single-objective continuous optimization
**Best for:** Continuous parameter optimization with good global search
**Algorithm type:** Population-based differential evolution

**Variants:** Multiple DE strategies available (rand/1/bin, best/1/bin, etc.)

### Particle Swarm Optimization (PSO)
**Purpose:** Single-objective optimization through swarm intelligence
**Best for:** Continuous problems, fast convergence on smooth landscapes

### CMA-ES
**Purpose:** Covariance Matrix Adaptation Evolution Strategy
**Best for:** Continuous optimization, particularly for noisy or ill-conditioned problems

### Pattern Search
**Purpose:** Direct search method
**Best for:** Problems where gradient information is unavailable

### Nelder-Mead
**Purpose:** Simplex-based optimization
**Best for:** Local optimization of continuous functions

### MixedVariableGA
**Purpose:** Single-objective optimization with mixed variable types
**Best for:** Problems with continuous, integer, binary, and categorical variables

**Usage:**
```python
from pymoo.core.mixed import MixedVariableGA
from pymoo.core.variable import Real, Integer, Choice, Binary

# Define problem with vars dict (see mixed-variable docs)
algorithm = MixedVariableGA(pop_size=20)
```

For multi-objective mixed-variable problems, pass a survival operator:
```python
from pymoo.operators.survival.rank_and_crowding import RankAndCrowding
algorithm = MixedVariableGA(pop_size=20, survival=RankAndCrowding())
```

### Optuna (Mixed-Variable SOO)
**Purpose:** Single-objective mixed-variable search via Optuna wrapper
**Best for:** Hyperparameter-style mixed search when Optuna's TPE/samplers are preferred

**Usage:**
```python
from pymoo.algorithms.soo.nonconvex.optuna import Optuna
algorithm = Optuna()
```

Requires Optuna installed separately: `uv pip install optuna`

## Multi-Objective Optimization Algorithms

### NSGA-II (Non-dominated Sorting Genetic Algorithm II)
**Purpose:** Multi-objective optimization with 2-3 objectives
**Best for:** Bi- and tri-objective problems requiring well-distributed Pareto fronts
**Selection strategy:** Non-dominated sorting + crowding distance

**Key features:**
- Fast non-dominated sorting
- Crowding distance for diversity
- Elitist approach
- Binary tournament mating selection

**Key parameters:**
- `pop_size`: Population size (default: 100)
- `sampling`: Initial population strategy
- `crossover`: Default SBX for continuous
- `mutation`: Default Polynomial Mutation
- `survival`: RankAndCrowding

**Usage:**
```python
from pymoo.algorithms.moo.nsga2 import NSGA2
algorithm = NSGA2(pop_size=100)
```

**When to use:**
- 2-3 objectives
- Need for distributed solutions across Pareto front
- Standard multi-objective benchmark

### SPEA2 (Strength Pareto Evolutionary Algorithm 2)
**Purpose:** Multi-objective optimization using strength and density survival
**Best for:** Bi- and tri-objective problems; alternative to NSGA-II for strength/density selection
**Selection strategy:** Strength-based fitness + k-nearest-neighbor density estimation

**Key features:**
- Strength/density survival in the current population; no separate persistent external archive is configured by this constructor
- Strength value measures how many solutions a point dominates
- Improved in pymoo 0.6.1.6

**Usage:**
```python
from pymoo.algorithms.moo.spea2 import SPEA2
algorithm = SPEA2(pop_size=100)
```

**When to use:**
- 2-3 objectives
- Prefer strength/density survival over crowding distance
- Compare against NSGA-II on benchmark problems

### NSGA-III
**Purpose:** Many-objective optimization (4+ objectives)
**Best for:** Problems with 4 or more objectives requiring uniform Pareto front coverage
**Selection strategy:** Reference direction-based diversity maintenance

**Key features:**
- Reference directions guide population
- Maintains diversity in high-dimensional objective spaces
- Niche preservation through reference points
- Underrepresented reference direction selection

**Key parameters:**
- `ref_dirs`: Reference directions (REQUIRED)
- `pop_size`: Defaults to number of reference directions
- `crossover`: Default SBX
- `mutation`: Default Polynomial Mutation

**Usage:**
```python
from pymoo.algorithms.moo.nsga3 import NSGA3
from pymoo.util.ref_dirs import get_reference_directions

ref_dirs = get_reference_directions("das-dennis", 4, n_partitions=3)  # n_dim is positional
algorithm = NSGA3(ref_dirs=ref_dirs)
```

**NSGA-II vs NSGA-III:**
- Use NSGA-II for 2-3 objectives
- Use NSGA-III for 4+ objectives
- NSGA-III aims to spread candidates over chosen directions; coverage is not guaranteed
- NSGA-II has lower computational overhead

### R-NSGA-II (Reference Point Based NSGA-II)
**Purpose:** Multi-objective optimization with preference articulation
**Best for:** When decision maker has preferred regions of Pareto front

### U-NSGA-III (Unified NSGA-III)
**Purpose:** Improved version handling various scenarios
**Best for:** Many-objective problems with additional robustness

### MOEA/D (Multi-Objective Evolutionary Algorithm based on Decomposition)
**Purpose:** Decomposition-based multi-objective optimization
**Best for:** Unconstrained problems where decomposition into scalar subproblems is effective

Supply `ref_dirs` explicitly (the constructor uses their count). The 0.6.2 implementation rejects constraints. Choose `n_neighbors` no greater than the direction count and compatible with parent selection. Transforming constraints into objectives changes the problem and requires final feasibility checks.

### AGE-MOEA
**Purpose:** Adaptive geometry estimation
**Best for:** Multi and many-objective problems with adaptive mechanisms

### RVEA (Reference Vector guided Evolutionary Algorithm)
**Purpose:** Reference vector-based many-objective optimization
**Best for:** Many-objective problems with adaptive reference vectors

### SMS-EMOA
**Purpose:** S-Metric Selection Evolutionary Multi-objective Algorithm
**Best for:** Problems where hypervolume indicator is critical
**Selection:** Uses dominated hypervolume contribution

## Dynamic Multi-Objective Algorithms

### D-NSGA-II
**Purpose:** Dynamic multi-objective problems
**Best for:** Time-varying objective functions or constraints

### KGB-DMOEA
**Purpose:** Knowledge-guided dynamic multi-objective optimization
**Best for:** Dynamic problems leveraging historical information

## Constrained Optimization

### SRES (Stochastic Ranking Evolution Strategy)
**Purpose:** Single-objective constrained optimization
**Best for:** Heavily constrained problems

### ISRES (Improved SRES)
**Purpose:** Enhanced constrained optimization
**Best for:** Complex constraint landscapes

## Algorithm Selection Guidelines

**For single-objective problems:**
- Start with GA for general problems
- Use DE for continuous optimization
- Try PSO for faster convergence on smooth problems
- Use CMA-ES for difficult/noisy landscapes

**For multi-objective problems:**
- 2-3 objectives: NSGA-II or SPEA2
- 4+ objectives: NSGA-III
- Preference articulation: R-NSGA-II
- Decomposition-friendly: MOEA/D
- Hypervolume focus: SMS-EMOA

**For constrained problems:**
- Check algorithm support: feasibility-based survival is common, but MOEA/D rejects constrained problems
- Heavy constraints: SRES/ISRES
- Penalty methods for algorithm compatibility

**For dynamic problems:**
- Time-varying: D-NSGA-II
- Historical knowledge useful: KGB-DMOEA

For Das-Dennis directions, `get_reference_directions("das-dennis", m, n_partitions=p)` creates `C(p+m-1,m-1)` points on the simplex. With five objectives, p=3 gives 35 directions whereas p=12 gives 1820; NSGA-III defaults its population to this count. Reference directions are not feasible decision vectors or guaranteed Pareto points. NSGA-III also works with two/three objectives; four objectives is a routing heuristic, not an API minimum.

Reviewed 2026-10-01 against [algorithm catalogue](https://pymoo.org/algorithms/list.html), [NSGA-III](https://pymoo.org/algorithms/moo/nsga3.html), [MOEA/D](https://pymoo.org/algorithms/moo/moead.html), [mixed variables](https://pymoo.org/customization/mixed.html), and released source. GA/DE/PSO, mixed/Optuna, NSGA-II/III, and MOEA/D received bounded native checks; the other algorithms are documentation/source-reviewed choices, not performance-validated recommendations.

````

<a id="resource-625981a32d1287a4"></a>

### `references/constraints_mcdm.md`

<!-- embedded-resource: {"path":"references/constraints_mcdm.md","encoding":"utf-8","bytes":9168,"sha256":"ad257ccf535479d9b90126c5e5a631bc37beaaf7295b0605d81bdccfb44e169c"} -->
````markdown
# Constraints and decision making (pymoo 0.6.2)

## Encode and test the original constraints

All objectives are minimized. Negate a maximization objective and keep that sign
conversion with the result. Inequalities use `G <= 0`; equalities use `H = 0`.
`n_ieq_constr` and `n_eq_constr` declare the separate counts.

```python
import numpy as np
from pymoo.core.problem import ElementwiseProblem

class ConstrainedProblem(ElementwiseProblem):
    def __init__(self):
        super().__init__(n_var=2, n_obj=2, n_ieq_constr=2, n_eq_constr=1,
                         xl=np.zeros(2), xu=np.full(2, 5.0))

    def _evaluate(self, x, out, *args, **kwargs):
        out["F"] = [np.sum(x**2), np.sum((x - 1)**2)]
        # x0 + x1 >= 5; x0**2 + x1**2 <= 25
        out["G"] = [5 - x[0] - x[1], np.sum(x**2) - 25]
        out["H"] = [x[0] - 2*x[1]]

problem = ConstrainedProblem()
F, G, H = problem.evaluate(np.array([[4.0, 2.0], [0.0, 0.0]]),
                           return_values_of=["F", "G", "H"])
assert np.all(G[0] <= 0) and H[0, 0] == 0
assert G[1, 0] > 0
```

For vectorized `Problem`, return arrays of shape `(n_candidates, n_obj)`,
`(n_candidates, n_ieq_constr)`, and `(n_candidates, n_eq_constr)`. For
`ElementwiseProblem`, return one vector of each kind per candidate.

The default individual configuration has inequality tolerance 0, equality
residual tolerance `1e-4`, and `cv_eps=0`. Thus exact floating-point equality is
not the solver's feasibility test. Normalize constraint residuals by documented
positive physical scales before aggregating them: otherwise a large-unit
constraint can dominate violation rankings. Scaling also changes the physical
meaning of an equality tolerance. Re-evaluate original units at the final design.

## Choose a supported handling method

- `NSGA2` uses feasibility-first comparisons and constrained survival. This is
  common, not universal: pymoo's `MOEAD` rejects constrained problems.
- `SRES` and `ISRES` provide stochastic ranking for single-objective constraints.
- `ConstraintsAsObjective(problem)` removes solver constraints and **prepends**
  CV to `F`: `[CV, f1, ...]`. Its default `append=True` adds an objective;
  `append=False` optimizes only CV. Infeasible trade-offs may remain in the result.
- `ConstraintsAsPenalty(problem, penalty=...)` is demonstrated here only for
  single-objective problems. In 0.6.2 its implementation reshapes CV to `F.shape`
  and fails for ordinary multi-objective arrays. Penalties require unit/scale
  choices and do not guarantee feasibility.
- A `Repair._do(problem, X, **kwargs)` returns repaired decision vectors. Clipping
  to box bounds repairs only those bounds; it does not repair arbitrary `G/H`.
- `AdaptiveEpsilonConstraintHandling(algorithm, perc_eps_until=0.5)` is the
  epsilon wrapper in `pymoo.constraints.eps`; temporary tolerance relaxation is
  not a license to report a final infeasible design as feasible.

When calling a wrapper directly, use `return_values_of=["F", "G", "H"]` and
`return_as_dictionary=True`, then retrieve `["F"]`. Its implementation deletes both
constraint keys: omitted keys or requesting a returned G/H tuple can raise
`KeyError`. The normal optimizer evaluator uses the dictionary path. These snippets
assume an existing problem of the indicated objective count:

```python
from pymoo.constraints.as_obj import ConstraintsAsObjective
problem_with_cv = ConstraintsAsObjective(problem)
transformed = problem_with_cv.evaluate(np.array([[4.0, 2.0]]),
    return_values_of=["F", "G", "H"], return_as_dictionary=True)["F"]
# Recompute problem.evaluate(X, return_values_of=["F", "G", "H"])
# on any candidate selected from problem_with_cv before reporting feasibility.
```

A run without a feasible optimum normally returns `result.F is None` and
`result.X is None`. `return_least_infeasible=True` returns a diagnostic candidate,
not a feasible solution. The transformed wrappers remove constraints, so their
reported CV cannot certify the original problem. For ordinary unwrapped MOO
results use `result.opt.get("FEAS").ravel()` after the None check; single-objective
`X/F/CV` can be one-dimensional.

## Prepare candidates for decision making

Use a finite, feasible, nondominated candidate set and keep row alignment with
`X`. An optimizer's nondominated set is an approximation, not proof of the true
Pareto front. Do not silently turn failed evaluations into valid objective values.

Choose ideal/nadir bounds from scientific requirements or a common reference set.
Bounds estimated separately for each run can conceal scale and convergence
changes. For an individual candidate set:

```python
from pymoo.problems import get_problem
F = get_problem("zdt1").pareto_front()
ideal, nadir = F.min(axis=0), F.max(axis=0)
span = nadir - ideal
if not np.isfinite(F).all() or np.any(span <= 0):
    raise ValueError("Resolve nonfinite or constant objectives before normalization")
F_norm = (F - ideal) / span
```

A single feasible candidate needs no preference ranking. For constant objectives,
explicitly remove them and revise weights, or select a scientifically justified
fixed scale. Do not divide by zero or mask NaNs to obtain an arbitrary index.

## Pseudo-weights

`PseudoWeights` compares the desired weight vector with normalized distances from
the worst values. It minimizes L1 distance between pseudo-weight vectors; it does
**not** minimize a weighted sum. Pseudo-weights need not reproduce weighted-sum
solutions on nonconvex fronts, and increasing one weight does not guarantee a
monotone response on every finite candidate set.

```python
from pymoo.mcdm.pseudo_weights import PseudoWeights
weights = np.array([0.3, 0.7])  # nonnegative, finite, sum to one
selected, achieved = PseudoWeights(weights).do(F, return_pseudo_weights=True)
assert np.isclose(achieved[selected].sum(), 1.0)
selected_objectives = F[selected]
```

The bundled `scripts/decision_making_example.py` validates candidate/weight shapes,
feasibility, nondominance, and constant columns before selection. Its conservative
CV guard assumes the default final feasibility configuration; for custom
`cv_eps`, explicitly validate the original physical tolerances first.

## Scalarization and high trade-off points

For compromise programming, use a working decomposition such as `ASF`. The
0.6.2 `CompromiseProgramming` class is unfinished and does not return a usable
selection. ASF divides by its supplied weights: to make larger preference weights
penalize an objective more strongly, pass reciprocal preferences after normalization.

```python
from pymoo.decomposition.asf import ASF
preferences = np.array([0.3, 0.7])  # strictly positive for this recipe
selected_asf = int(ASF().do(F_norm, 1.0 / preferences).argmin())
```

The supported trade-off method is `pymoo.mcdm.high_tradeoff.HighTradeoffPoints`,
not `pymoo.mcdm.knee.KneePoint`. It can return no selected indices and can be
sensitive to sampling density, duplicates, and normalization. Its existence does
not establish a unique scientific knee. The 0.6.2 source currently hardcodes the
neighborhood epsilon inside `_do`; do not claim that its constructor's `epsilon`
changes the calculation. This method is source-reviewed, not part of the executed
selection recipe.

## Hypervolume and reference-front indicators

All indicator inputs use the same minimization orientation, units, and fixed
normalization across runs. For HV choose a fixed reference point worse (larger)
than the relevant candidate objectives. Points beyond it contribute no useful
volume. A large reference point can substantially change algorithm rankings.

```python
from pymoo.indicators.hv import HV
from pymoo.indicators.igd import IGD
from pymoo.indicators.igd_plus import IGDPlus

small_front = np.array([[0.0, 1.0], [0.5, 0.5], [1.0, 0.0]])
hv = HV(ref_point=np.array([2.0, 2.0]))
assert np.isclose(hv(small_front), 3.25)
# Exact leave-one-out contributions for a SMALL set; HV has no calc_contributions.
contributions = np.array([
    hv(small_front) - hv(np.delete(small_front, i, axis=0))
    for i in range(len(small_front))
])
assert np.allclose(contributions, [0.5, 0.25, 0.5])
assert IGD(small_front)(small_front) == 0
assert IGDPlus(small_front)(small_front) == 0
```

Higher HV is better; lower GD/IGD/IGD+ is better. IGD depends on the coverage and
density of a credible reference front; a pooled approximation is not a true front.
Leave-one-out HV costs repeated indicator evaluations and grows expensive with
many objectives. Selecting the top individual contributions is a heuristic, not
an optimal size-k subset. Compare matched evaluation budgets over multiple seeds,
report distributions and feasible-run rates, and verify promising designs with
the original model. A stable indicator or termination flag alone is not convergence
or a global optimality certificate.

Sources reviewed 2026-10-01: [constraints](https://pymoo.org/constraints/index.html),
[CV objective](https://pymoo.org/constraints/as_obj.html),
[CV penalty](https://pymoo.org/constraints/as_penalty.html),
[MCDM](https://pymoo.org/mcdm/index.html),
[indicators](https://pymoo.org/misc/indicators.html), and the released 0.6.2 source.

````

<a id="resource-0ed12a6a5b086c62"></a>

### `references/lifecycle.md`

<!-- embedded-resource: {"path":"references/lifecycle.md","encoding":"utf-8","bytes":5353,"sha256":"652a89b856d92557dba427e677399328a617d4598f2b4303a844256189013912"} -->
````markdown
# Execution, termination, and reproducibility (pymoo 0.6.2)

## Bounded runs and callbacks

`minimize` deep-copies the algorithm and termination by default. Inspect the state
at `result.algorithm`, not the original object. For fresh runs use a fresh
algorithm or the default copy behavior; reusing an already initialized algorithm
can resume it instead of starting over.

```python
import numpy as np
from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.core.callback import Callback
from pymoo.optimize import minimize
from pymoo.problems import get_problem
from pymoo.termination.default import DefaultSingleObjectiveTermination

class Progress(Callback):
    def __init__(self):
        super().__init__()
        self.data["trace"] = []

    def notify(self, algorithm):
        self.data["trace"].append((algorithm.n_gen,
            algorithm.evaluator.n_eval, float(algorithm.opt.get("F").min())))

problem = get_problem("sphere", n_var=3)
termination = DefaultSingleObjectiveTermination(
    xtol=1e-8, cvtol=1e-6, ftol=1e-6, period=10,
    n_max_gen=20, n_max_evals=400)
result = minimize(problem, GA(pop_size=20), termination,
                  seed=7, callback=Progress(), save_history=False)
trace = result.algorithm.callback.data["trace"]
assert trace[-1][1] == result.algorithm.evaluator.n_eval
assert result.algorithm.n_gen == trace[-1][0] + 1
```

`n_gen` counts the initialization as the first generation. After a completed run
the algorithm's counter has advanced to the next iteration; callback/history
entries contain the completed generation numbers. `save_history=True` stores deep
copies and can be costly; callbacks can retain only scalar diagnostics.

Valid `get_termination` names include `n_gen`, `n_eval`/`n_evals`, `time`, `fmin`,
`soo`, and `moo`. `get_termination("f_tol", ...)` is obsolete. For multi-objective
tolerance stopping use `DefaultMultiObjectiveTermination(ftol=..., period=...,
n_max_gen=..., n_max_evals=...)` or compose the explicit termination classes.

Termination is checked at iteration boundaries: evaluation/time limits may be
exceeded by a generation or a slow objective call. They do not interrupt a running
external simulator. The default combined criteria use OR logic. Larger tolerance
values make convergence stopping easier; they do **not** disable a criterion,
despite conflicting prose on the current upstream termination page. For a pure
budget use `("n_gen", N)` or `("n_eval", N)` directly. MOO objective termination
tracks normalized ideal/nadir changes and inter-generation IGD; it is not an HV
or global-optimality test.

## Resume an algorithm checkpoint

Install optional `dill` (`uv pip install dill`) for the upstream checkpoint recipe.
The 0.6.2 algorithm contains decorated functions that failed standard-library
`pickle` in the tested stack; the `dill` round trip below was tested against an
uninterrupted run. Only load checkpoints you trust, and record the
package versions, problem code, transforms, seed protocol, and objective inputs.
Python object serialization is not a portable cross-version interchange format.

```python
import dill
from pathlib import Path
from pymoo.termination import get_termination

first = minimize(problem, GA(pop_size=20), ("n_gen", 3), seed=7)
checkpoint_path = Path("checkpoint.pkl")
checkpoint_path.write_bytes(dill.dumps(first.algorithm))
checkpoint = dill.loads(checkpoint_path.read_bytes())
checkpoint.termination = get_termination("n_gen", 6)  # new total generation limit
resumed = minimize(problem, checkpoint, copy_algorithm=False)
assert resumed.algorithm.evaluator.n_eval == 120
```

Save `result.algorithm` when default copying is enabled. Alternatively set
`copy_algorithm=False` on the initial call and save that actual running object.
Replace an already satisfied termination object before resuming. Preserve the
algorithm's RNG state; do not reseed workers or regenerate stochastic objective
outputs accidentally. A table of `X/F/G/H` is biased initialization, not a full
checkpoint: it lacks algorithm and RNG state. Re-evaluate any imported table if
its problem/units/constraints differ. Serial checkpoint equality was tested; live
workers, remote solvers, and changes of dependency versions were not.

## Validation before scientific use

1. Evaluate known feasible/infeasible points and analytic objective values.
2. Check finite outputs, bounds, types, constraint signs, and shape contracts.
3. Inspect raw residuals and the feasible-run rate; failed or infeasible runs are
   part of the result, not observations to discard silently.
4. For multi-objective output, verify nondominance within the returned set and
   compare against a credible analytic/reference front if one exists.
5. Compare repeated seeds at equal evaluation budgets and common normalization.
   Report spread, evaluation count, time, and indicator/reference-point choices.
   Seed equality in one pinned environment does not imply cross-version or
   parallel stochastic reproducibility.

Sources reviewed 2026-10-01: [minimize](https://pymoo.org/interface/minimize.html),
[callback](https://pymoo.org/interface/callback.html),
[termination](https://pymoo.org/interface/termination.html),
[checkpoint](https://pymoo.org/misc/checkpoint.html), and released source under
`pymoo/core/algorithm.py`, `pymoo/termination/`, and `pymoo/optimize.py`.

````

<a id="resource-8a816ab976d449e0"></a>

### `references/operators.md`

<!-- embedded-resource: {"path":"references/operators.md","encoding":"utf-8","bytes":5031,"sha256":"6dca5b73eed994a8fdaa24be71c87299cd7d2422bdf930f24da0ebbe77357da7"} -->
````markdown
# Genetic operators (pymoo 0.6.2)

Use instantiated operators. Historical strings such as `"real_sbx"`,
`"real_random"`, and `"real_pm"` are not accepted by current GA execution.

## Continuous variables

```python
from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.operators.sampling.lhs import LHS
from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM

algorithm = GA(pop_size=40, sampling=LHS(),
               crossover=SBX(prob=0.9, eta=15),
               mutation=PM(prob=0.9, prob_var=None, eta=20),
               eliminate_duplicates=True)
```

- Sampling: `FloatRandomSampling()` or `LHS()`. LHS stratifies marginal samples;
  it does not guarantee superior optimizer performance.
- SBX `prob` is the probability of applying crossover to a mating. Its separate
  `prob_var` controls variable exchange (default 0.5). Larger `eta` tends to
  produce offspring closer to their parents.
- PM `prob` is the probability of mutating an **individual**, default 0.9.
  `prob_var` is the per-variable mutation probability. `None` gives
  `min(0.5, 1/problem.n_var)` in 0.6.2. `PM(prob=None)` is not the default-rate
  recipe and can fail during mutation. Larger `eta` concentrates perturbations.
- DE uses its own variation. Configure `DE(variant="DE/rand/1/bin", CR=0.7, F=0.5)`
  from `pymoo.algorithms.soo.nonconvex.de`; do not substitute a string for GA's
  crossover object.

## Binary variables

```python
from pymoo.operators.sampling.rnd import BinaryRandomSampling
from pymoo.operators.crossover.pntx import TwoPointCrossover
from pymoo.operators.mutation.bitflip import BitflipMutation

binary_ga = GA(pop_size=40, sampling=BinaryRandomSampling(),
               crossover=TwoPointCrossover(),
               mutation=BitflipMutation(prob=1.0, prob_var=0.05))
```

`SinglePointCrossover`, `TwoPointCrossover`, `PointCrossover(n_points=...)`,
`UniformCrossover`, and `HalfUniformCrossover` cover common binary recombination.
`UniformCrossover(prob=0.9)` applies crossover to 90% of matings; the internal
per-gene swap probability is fixed at 0.5. `BitflipMutation.prob_var`, not `prob`,
is the per-bit probability. Bitflip expects Boolean decision arrays.

## Integers and mixed variables

```python
from pymoo.operators.sampling.rnd import IntegerRandomSampling
from pymoo.operators.repair.rounding import RoundingRepair

integer_ga = GA(pop_size=40, sampling=IntegerRandomSampling(),
    crossover=SBX(prob=0.9, eta=15, vtype=float, repair=RoundingRepair()),
    mutation=PM(eta=20, vtype=float, repair=RoundingRepair()))
```

Use integral bounds; rounding alone does not impose nonlinear constraints.
For heterogeneous variables, define `vars` using `Real`, `Integer`, `Choice`,
`Binary` and use `MixedVariableGA` or explicit mixed mating. Merely setting a
problem's type does not replace incompatible continuous operators.

## Permutations

```python
from pymoo.operators.sampling.rnd import PermutationRandomSampling
from pymoo.operators.crossover.ox import OrderCrossover
from pymoo.operators.mutation.inversion import InversionMutation

permutation_ga = GA(pop_size=40, sampling=PermutationRandomSampling(),
                    crossover=OrderCrossover(), mutation=InversionMutation())
```

`EdgeRecombinationCrossover` is also available in
`pymoo.operators.crossover.erx`. PMX and scramble mutation are not shipped
operators in 0.6.2; implement and validate a custom operator if required. Preserve
one occurrence of each item, and separately repair domain constraints such as
route precedence.

## Selection and repair

GA and NSGA-II supply algorithm-specific tournament comparators. A bare
`TournamentSelection()` raises an error; a custom instance requires `func_comp`.
For the standard single-objective comparator:

```python
from pymoo.algorithms.soo.nonconvex.ga import comp_by_cv_and_fitness
from pymoo.operators.selection.tournament import TournamentSelection
selection = TournamentSelection(func_comp=comp_by_cv_and_fitness, pressure=2)
```

Use a multi-objective comparator for multi-objective survival/ranking.
`RandomSelection()` from `pymoo.operators.selection.rnd` selects uniformly.

```python
import numpy as np
from pymoo.core.repair import Repair

class BoxRepair(Repair):
    def _do(self, problem, X, **kwargs):
        return np.clip(X, problem.xl, problem.xu)
```

This repairs bounds only. A custom operator should accept `**kwargs`; randomized
operators should use the supplied `random_state` (a NumPy Generator in 0.6.2),
not an unseeded global RNG. Validate bounds, types, and problem-specific invariants
after operator changes, then compare matched budgets over multiple seeds.

Sources reviewed 2026-10-01: [selection](https://pymoo.org/operators/selection.html),
[crossover](https://pymoo.org/operators/crossover.html),
[mutation](https://pymoo.org/operators/mutation.html),
[discrete variables](https://pymoo.org/customization/discrete.html), and released
0.6.2 operator source. Code recipes were instantiated and exercised on toy inputs.

````

<a id="resource-f7ef2f192efcc47d"></a>

### `references/parallelization.md`

<!-- embedded-resource: {"path":"references/parallelization.md","encoding":"utf-8","bytes":2696,"sha256":"e805bbb21a5280e1a6b079617df1a40953ced7a0d11748b28c2dbff0d6623433"} -->
````markdown
# Parallel evaluation (pymoo 0.6.2)

Use a runner when individual evaluations dominate overhead. `ElementwiseProblem`
sets `elementwise=True`; no `elementwise_evaluation` argument is needed. Its
`_evaluate` receives one candidate, while the runner schedules multiple candidates.
Vectorized `Problem` evaluates a matrix directly and may be faster for NumPy models.

## Threads or processes

```python
from multiprocessing.pool import ThreadPool
from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.core.problem import ElementwiseProblem
from pymoo.optimize import minimize
from pymoo.parallelization.starmap import StarmapParallelization

class MyProblem(ElementwiseProblem):
    def __init__(self, **kwargs):
        super().__init__(n_var=3, n_obj=1, xl=-5, xu=5, **kwargs)

    def _evaluate(self, x, out, *args, **kwargs):
        out["F"] = (x**2).sum()

if __name__ == "__main__":
    with ThreadPool(2) as pool:
        problem = MyProblem(elementwise_runner=StarmapParallelization(pool.starmap))
        result = minimize(problem, GA(pop_size=20), ("n_gen", 5), seed=1)
```

The native test checks serial/thread equality on deterministic evaluations.
For CPU-bound Python functions, substitute `multiprocessing.get_context("spawn").Pool(2)`
inside the main guard. Keep worker classes/functions at importable module scope.
That process-pool variant is illustrative; it was not executed in this refresh.
Threads suit I/O and native code that releases the GIL. Avoid nested oversubscription
from BLAS or model runtimes. Context managers release workers on exceptions.

## Joblib

```python
from pymoo.parallelization.joblib import JoblibParallelization
runner = JoblibParallelization(n_jobs=2, backend="threading")
problem = MyProblem(elementwise_runner=runner)
result = minimize(problem, GA(pop_size=20), ("n_gen", 5), seed=1)
```

Install `joblib` separately. The constructor accepts `n_jobs` and joblib keyword
arguments; it does not take a lambda that manually wraps `Parallel`. The default
backend is joblib's process-based `loky`. Threading was executed here; distributed
and GPU evaluation require separate validation for the user's model and resources.

Optimizer seeds do not automatically seed stochastic external simulations or
worker-local RNGs. Supply deterministic per-evaluation seeds when appropriate and
record the evaluation protocol. Serialization of an algorithm does not preserve
live pools, remote clients, or external simulator state; recreate those resources
when resuming a checkpoint.

Sources: [Starmap](https://pymoo.org/parallelization/starmap.html),
[Joblib](https://pymoo.org/parallelization/joblib.html), and released 0.6.2 source;
reviewed 2026-10-01.

````

<a id="resource-5f3205194c9e4f53"></a>

### `references/problems.md`

<!-- embedded-resource: {"path":"references/problems.md","encoding":"utf-8","bytes":7813,"sha256":"8047432597222b4c2bfa62d922ab12c40b56d57428745fe7a74ed22b5f829102"} -->
````markdown
# Pymoo Test Problems Reference

Reference for pymoo 0.6.2 benchmark problems. Dimensions below are defaults unless specified. Custom parameter choices can change the benchmark. The built-in Sphere is sum((x - 0.5)**2) on [0, 1], not sum(x**2) about the origin.

## Single-Objective Test Problems

### Ackley Function
**Characteristics:**
- Highly multimodal
- Many local optima
- Tests algorithm's ability to escape local minima
- Continuous variables

### Griewank Function
**Characteristics:**
- Multimodal with regularly distributed local minima
- Product term introduces interdependencies between variables
- Global minimum at origin

### Rastrigin Function
**Characteristics:**
- Highly multimodal with regularly spaced local minima
- Challenging for gradient-based methods
- Tests global search capability

### Rosenbrock Function
**Characteristics:**
- Unimodal but narrow valley to global optimum
- Tests algorithm's convergence in difficult landscape
- Classic benchmark for continuous optimization

### Zakharov Function
**Characteristics:**
- Unimodal
- Single global minimum
- Tests basic convergence capability

## Multi-Objective Test Problems (2-3 objectives)

### ZDT Test Suite
**Purpose:** Standard benchmark for bi-objective optimization
**Construction:** f₂(x) = g(x) · h(f₁(x), g(x)) where g(x) = 1 at Pareto-optimal solutions

#### ZDT1
- **Variables:** 30 continuous
- **Bounds:** [0, 1]
- **Pareto front:** Convex
- **Purpose:** Basic convergence and diversity test

#### ZDT2
- **Variables:** 30 continuous
- **Bounds:** [0, 1]
- **Pareto front:** Non-convex (concave)
- **Purpose:** Tests handling of non-convex fronts

#### ZDT3
- **Variables:** 30 continuous
- **Bounds:** [0, 1]
- **Pareto front:** Disconnected (5 separate regions)
- **Purpose:** Tests diversity maintenance across discontinuous front

#### ZDT4
- **Variables:** 10 continuous (x₁ ∈ [0,1], x₂₋₁₀ ∈ [-5,5])
- **Pareto front:** Convex
- **Difficulty:** 21⁹ local Pareto fronts
- **Purpose:** Tests global search with many local optima

#### ZDT5
- **Variables:** 80 Boolean entries in pymoo by default (11 bitstring groups)
- **Encoding:** x₁ uses 30 bits, x₂₋₁₁ use 5 bits each
- **Pareto front:** Convex
- **Purpose:** Tests discrete optimization and deceptive landscapes

#### ZDT6
- **Variables:** 10 continuous
- **Bounds:** [0, 1]
- **Pareto front:** Non-convex with non-uniform density
- **Purpose:** Tests handling of biased solution distributions

**Usage:**
```python
from pymoo.problems.multi import ZDT1, ZDT2, ZDT3, ZDT4, ZDT5, ZDT6
problem = ZDT1()  # or ZDT2(), ZDT3(), etc.
```

### BNH (Binh and Korn)
**Characteristics:**
- 2 objectives
- 2 variables
- Constrained problem
- Tests constraint handling in multi-objective context

### OSY (Osyczka and Kundu)
**Characteristics:**
- 2 objectives
- 6 variables
- Multiple constraints
- Real-world inspired

### TNK (Tanaka)
**Characteristics:**
- 2 objectives
- 2 variables
- Disconnected feasible region
- Tests handling of disjoint search spaces

### Truss2D
**Characteristics:**
- Structural engineering problem
- Bi-objective (weight vs displacement)
- Practical application test

### Welded Beam
**Characteristics:**
- Engineering design problem
- Multiple constraints
- Practical optimization scenario

### Omni-test
**Characteristics:**
- Configurable test problem
- Various difficulty levels
- Systematic testing

### SYM-PART
**Characteristics:**
- Symmetric problem structure
- Tests specific algorithmic behaviors

## Many-Objective Test Problems (4+ objectives)

### DTLZ Test Suite
**Purpose:** Scalable many-objective benchmarks
**Objectives:** Configurable (typically 3-15)
**Variables:** Scalable

#### DTLZ1
- **Pareto front:** Linear (hyperplane)
- **Difficulty:** 11^k - 1 local Pareto fronts
- **Purpose:** Tests convergence with many local optima

#### DTLZ2
- **Pareto front:** Spherical (concave)
- **Difficulty:** Straightforward convergence
- **Purpose:** Basic many-objective diversity test

#### DTLZ3
- **Pareto front:** Spherical
- **Difficulty:** Multimodal distance term shared with DTLZ1
- **Purpose:** Combines DTLZ1's multimodality with DTLZ2's geometry

#### DTLZ4
- **Pareto front:** Spherical with biased density
- **Difficulty:** Non-uniform solution distribution
- **Purpose:** Tests diversity maintenance with bias

#### DTLZ5
- **Pareto front:** Degenerate; the standard three-objective case is a curve
- **Purpose:** Tests handling of degenerate fronts

#### DTLZ6
- **Pareto front:** Degenerate; inspect the selected objective count
- **Difficulty:** Harder convergence than DTLZ5
- **Purpose:** Challenging degenerate front

#### DTLZ7
- **Pareto front:** Disconnected regions
- **Difficulty:** 2^(M-1) disconnected regions
- **Purpose:** Tests diversity across disconnected fronts

**Usage:**
```python
from pymoo.problems.many import DTLZ1, DTLZ2
problem = DTLZ1(n_var=7, n_obj=3)  # 7 variables, 3 objectives
```

### WFG Test Suite
**Purpose:** Walking Fish Group scalable benchmarks
**Features:** More complex than DTLZ, various front shapes and difficulties

**Variants:** WFG1-WFG9 with different characteristics
- Non-separable
- Deceptive
- Multimodal
- Biased
- Scaled fronts

## Constrained Multi-Objective Problems

### MW Test Suite
**Purpose:** Multi-objective problems with various constraint types
**Features:** Different constraint difficulty levels

### DAS-CMOP
**Purpose:** Difficulty-adjustable and scalable constrained multi-objective problems
**Features:** Tunable constraint difficulty

### MODAct
**Purpose:** Multi-objective optimization with active constraints
**Features:** Realistic constraint scenarios

## Dynamic Multi-Objective Problems

### DF Test Suite
**Purpose:** CEC2018 Competition dynamic multi-objective benchmarks
**Features:**
- Time-varying objectives
- Changing Pareto fronts
- Tests algorithm adaptability

**Variants:** DF1-DF14 with different dynamics

## Custom Problem Definition

Define custom problems by extending base classes:

```python
from pymoo.core.problem import ElementwiseProblem
import numpy as np

class MyProblem(ElementwiseProblem):
    def __init__(self):
        super().__init__(
            n_var=2,           # number of variables
            n_obj=2,           # number of objectives
            n_ieq_constr=0,    # inequality constraints
            n_eq_constr=0,     # equality constraints
            xl=np.array([0, 0]),   # lower bounds
            xu=np.array([1, 1])    # upper bounds
        )

    def _evaluate(self, x, out, *args, **kwargs):
        # Define objectives
        f1 = x[0]**2 + x[1]**2
        f2 = (x[0]-1)**2 + x[1]**2

        out["F"] = [f1, f2]

        # Optional: constraints
        # out["G"] = constraint_values  # <= 0
        # out["H"] = equality_constraints  # == 0
```

## Problem Selection Guidelines

**For algorithm development:**
- Simple convergence: DTLZ2, ZDT1
- Multimodal: ZDT4, DTLZ1, DTLZ3
- Non-convex: ZDT2
- Disconnected: ZDT3, DTLZ7

**For comprehensive testing:**
- ZDT suite for bi-objective
- DTLZ suite for many-objective
- WFG for complex landscapes
- MW/DAS-CMOP for constraints

**For real-world validation:**
- Engineering problems (Truss2D, Welded Beam)
- Match problem characteristics to application domain

**Variable types:**
- Continuous: Most problems
- Discrete: ZDT5
- Mixed: Define custom problem

Reviewed 2026-10-01 against native problem objects and [ZDT](https://pymoo.org/problems/multi/zdt.html), [OSY](https://pymoo.org/problems/multi/osy.html), and [DTLZ](https://pymoo.org/problems/many/dtlz.html). Benchmark engineering equations are synthetic validation cases, not validated physical designs. A known Pareto-front helper is not available for every custom problem or parameterization; never fabricate a reference front.

````

<a id="resource-61a05eedd8f0f353"></a>

### `references/quick_start_workflows.md`

<!-- embedded-resource: {"path":"references/quick_start_workflows.md","encoding":"utf-8","bytes":7443,"sha256":"5a097ef9475a33ca8a0d37c07d98bcd93212cae72d4c7d725ed5d35d4b3fb908"} -->
````markdown
# Quick start workflows (pymoo 0.6.2)

These bounded examples illustrate API use; short runs do not establish convergence.
All objectives are minimized, so negate a maximization objective explicitly.
For headless execution use `MPLBACKEND=Agg`. Full recipes live in the linked
references; copied snippets need their displayed imports and prerequisite objects.

## 1. Single-objective optimization

```python
from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.problems import get_problem
from pymoo.optimize import minimize

problem = get_problem("sphere", n_var=5)  # minimum at x = 0.5
result = minimize(problem, GA(pop_size=40), ("n_gen", 25), seed=1)
assert result.F is not None
print(result.X, result.F, result.algorithm.evaluator.n_eval)
```

Start with a declared evaluation budget and known-value checks of the objective.
Choose GA/DE/PSO according to model structure and compare multiple seeds.

## 2. Multi-objective optimization

```python
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.problems import get_problem
from pymoo.optimize import minimize
from pymoo.visualization.scatter import Scatter

problem = get_problem("zdt1", n_var=5)
result = minimize(problem, NSGA2(pop_size=40), ("n_gen", 40), seed=1)
plot = Scatter(legend=True)
plot.add(result.F, label="Approximation")
plot.add(problem.pareto_front(), label="Analytic front", alpha=0.3)
plot.save("zdt1.png", dpi=150)
```

ZDT1's analytic front satisfies `f2 = 1 - sqrt(f1)`, not a straight line.
Nondominance within the returned set does not certify convergence to that curve.

## 3. Many-objective optimization

```python
from pymoo.algorithms.moo.nsga3 import NSGA3
from pymoo.problems import get_problem
from pymoo.optimize import minimize
from pymoo.util.ref_dirs import get_reference_directions

problem = get_problem("dtlz2", n_obj=5)
ref_dirs = get_reference_directions("das-dennis", 5, n_partitions=3)
assert ref_dirs.shape == (35, 5)
result = minimize(problem, NSGA3(ref_dirs=ref_dirs), ("n_gen", 30), seed=1)
```

The population defaults to the number of directions. At five objectives,
12 partitions would produce 1820 directions; budget this combinatorial growth
before choosing a lattice. Directions guide diversity, not feasibility or
convergence. See [algorithms.md](algorithms.md).

## 4. Custom problem definition

```python
import numpy as np
from pymoo.core.problem import ElementwiseProblem

class MyProblem(ElementwiseProblem):
    def __init__(self):
        super().__init__(n_var=2, n_obj=2, xl=np.zeros(2), xu=np.full(2, 5.0))

    def _evaluate(self, x, out, *args, **kwargs):
        out["F"] = [np.sum(x**2), np.sum((x - 1)**2)]

problem = MyProblem()
np.testing.assert_allclose(problem.evaluate(np.array([[0, 0], [1, 1]])), [[0, 2], [2, 0]])
```

Use `Problem` for vectorized evaluation (one output row per input candidate),
`ElementwiseProblem` for individual simulations, or
`pymoo.problems.functional.FunctionalProblem` for callable objectives. Pass numeric decision vectors as NumPy arrays; elementwise callbacks can receive
plain lists unchanged if you supply lists. Check shapes and signs analytically
before optimizing.

## 5. Constraint handling

```python
import numpy as np
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.optimize import minimize
from pymoo.problems import get_problem

problem = get_problem("bnh")
result = minimize(problem, NSGA2(pop_size=40), ("n_gen", 20), seed=1)
if result.F is None:
    raise RuntimeError("No feasible solution was found")
feasible = result.opt.get("FEAS").ravel()
F, G = problem.evaluate(result.X, return_values_of=["F", "G"])
assert np.all(G[feasible] <= 0)
```

Declare `n_ieq_constr`/`n_eq_constr`; return inequalities `G <= 0` and equality
residuals `H = 0`. Equality feasibility uses a tolerance. Wrapping constraints as
objectives or penalties removes the solver's original constraint checks; recheck
physical residuals before selection. See [constraints_mcdm.md](constraints_mcdm.md)
for tested definitions and the single-objective limit of the penalty wrapper.

## 6. Select from a candidate front

```python
import numpy as np
from pymoo.mcdm.pseudo_weights import PseudoWeights
from pymoo.problems import get_problem

# An analytic front is used here to isolate preference selection from convergence.
F = get_problem("zdt1").pareto_front()
weights = np.array([0.3, 0.7])
assert np.isfinite(F).all() and np.all(np.ptp(F, axis=0) > 0)
selected = PseudoWeights(weights).do(F)
print(selected, F[selected])
```

PseudoWeights normalizes distances from estimated worst values internally and
matches a weight vector; it is not weighted-sum minimization. For optimizer output
validate feasibility, finite values, aligned X/F rows, nondominance, and varying
columns first. A single candidate needs no ranking. The bundled decision-making
script performs these checks. See [constraints_mcdm.md](constraints_mcdm.md) for ASF,
HV/IGD, scale choices, and preference sensitivity.

## 7. Visualize trade-offs

For two/three objectives use `Scatter`; for many objectives use `PCP` with common
bounds. `Heatmap` displays objective values by candidate, not solution density.
`Petal` requires bounds. The complete runnable plotting recipes are in
[visualization.md](visualization.md). Plot only feasible candidates unless
infeasible points are deliberately distinguished and labeled.

## 8. Parallel evaluation

Pass `elementwise_runner=StarmapParallelization(pool.starmap)` to an
`ElementwiseProblem`, or use `JoblibParallelization(n_jobs=2, backend="threading")`.
Keep pool lifetime inside a context manager; a process runner additionally needs
importable workers and a `__main__` guard. See [parallelization.md](parallelization.md)
for the executed deterministic thread recipes and stochastic-seed limitations.

## 9. Mixed-variable optimization

```python
from pymoo.core.problem import ElementwiseProblem
from pymoo.core.variable import Real, Integer, Choice, Binary
from pymoo.core.mixed import MixedVariableGA
from pymoo.optimize import minimize

class MixedProblem(ElementwiseProblem):
    def __init__(self, **kwargs):
        variables = {"b": Binary(), "x": Choice(options=["nothing", "multiply"]),
                     "y": Integer(bounds=(0, 2)), "z": Real(bounds=(0, 5))}
        super().__init__(vars=variables, n_obj=1, **kwargs)

    def _evaluate(self, X, out, *args, **kwargs):
        value = X["z"] + X["y"]
        if X["b"]:
            value *= 100
        if X["x"] == "multiply":
            value *= 10
        out["F"] = value

result = minimize(MixedProblem(), MixedVariableGA(pop_size=20),
                  ("n_eval", 100), seed=1)
```

For MOO mixed variables supply compatible survival, for example
`from pymoo.operators.survival.rank_and_crowding import RankAndCrowding` and
`MixedVariableGA(pop_size=20, survival=RankAndCrowding())`. For single-objective
mixed search the `pymoo.algorithms.soo.nonconvex.optuna.Optuna` wrapper requires
optional Optuna. Evaluation termination is checked after iterations, so the
reported evaluation count is authoritative and may exceed the requested threshold.

Reviewed 2026-10-01 against the current [getting started guide](https://pymoo.org/getting_started/index.html),
[mixed-variable guide](https://pymoo.org/customization/mixed.html), and the specific
sources in the linked references. These recipes were exercised on bounded native
problems; model-specific scientific validation remains necessary.

````

<a id="resource-00df5cf15abd2f31"></a>

### `references/visualization.md`

<!-- embedded-resource: {"path":"references/visualization.md","encoding":"utf-8","bytes":4835,"sha256":"1e799c45a7cf1fb01a7c86cf959c9561b82497921d45165326e5de66fbd2d5e4"} -->
````markdown
# Visualization (pymoo 0.6.2)

Plot finite feasible objective arrays after checking for `result.F is None`.
Plots show approximations and trade-offs; visual proximity does not prove
convergence. A 2D projection can conceal dominance relationships in higher
objective dimensions. All objectives supplied to the optimizer are minimized;
label any sign reversal back to physical units explicitly.

The snippets below share synthetic data and were rendered with Matplotlib's Agg
backend. Replace `F` only after validating the candidate set and common bounds.

```python
import numpy as np
F = np.array([[0.0, 1.0, 0.6], [0.5, 0.5, 0.3], [1.0, 0.0, 0.1]])
bounds = [np.zeros(3), np.ones(3)]
labels = ["Cost", "Mass", "Error"]
```

## Scatter and parallel coordinates

```python
from pymoo.visualization.scatter import Scatter
from pymoo.visualization.pcp import PCP

scatter = Scatter(title="Candidate objectives", labels=labels, legend=True)
scatter.add(F, label="Candidates", color="blue", alpha=0.6)
scatter.save("candidates.png", dpi=150)

pcp = PCP(bounds=bounds, labels=labels, normalize_each_axis=True)
pcp.add(F, color="blue", alpha=0.5)
pcp.save("parallel_coordinates.png", dpi=150)
```

Scatter uses 2D or 3D according to input columns, and pairwise panels for more
than three objectives. Legends default to False: request `legend=True`. Use
`plot_type="line"` when connecting a sorted analytic front; do not connect across
a disconnected front. PCP normalization changes the visual scale, not the data's
scientific meaning. Use shared fixed bounds when comparing runs.

## Heatmap

```python
from pymoo.visualization.heatmap import Heatmap
heatmap = Heatmap(bounds=bounds, labels=labels, cmap="Blues",
                  order_by_objectives=0, reverse=True)
heatmap.add(F)
heatmap.save("objective_values.png", dpi=150)
```

Rows are solutions and columns are objectives. Cell color represents a normalized
**objective value**, not a binned solution density. There is no `bins` constructor
parameter. Only one matrix may be added to a Heatmap; stack comparable candidate
matrices first and retain source labels. `reverse=True` makes lower values darker
under the default Blues colormap. For actual density, use a separately defined
histogram with a documented binning rule.

## Petal, radar, Radviz, and star coordinates

```python
from pymoo.visualization.petal import Petal
from pymoo.visualization.radar import Radar
from pymoo.visualization.radviz import Radviz
from pymoo.visualization.star_coordinate import StarCoordinate

petal = Petal(bounds=bounds, labels=labels, reverse=True)
petal.add(F[:2])
petal.save("petal.png", dpi=150)
radar = Radar(bounds=bounds, labels=labels)
radar.add(F[:2])
radar.save("radar.png", dpi=150)
Radviz(bounds=bounds, labels=labels).add(F).save("radviz.png", dpi=150)
StarCoordinate(bounds=bounds, labels=labels).add(F).save("star.png", dpi=150)
```

Petal requires explicit bounds. Its `reverse` flag reverses all normalized
objectives, not a separate arbitrary direction per objective; make any mixed
orientation transform explicitly. Petal creates panels rather than overlaid
polygons for multiple solutions. Set positive spans or resolve constant columns
before interpreting radial or normalized views. Radviz/star projection positions
are descriptive; their clusters and distances do not certify Pareto quality.

## Convergence and animation

Use callback traces for scalar time/evaluation/indicator histories. If the
optimization used `save_history=True`, each `result.history` item is an algorithm
snapshot. Valid indices run from 0 to `len(result.history)-1`, not through
`result.algorithm.n_gen`.

```python
# Context-dependent: result is a completed MOO run with save_history=True.
plot = Scatter(title="Approximation over generations", legend=True)
indices = np.unique(np.linspace(0, len(result.history) - 1, 4, dtype=int))
for index in indices:
    entry = result.history[index]
    feasible = entry.opt.get("FEAS").ravel()
    if feasible.any():
        plot.add(entry.opt.get("F")[feasible], alpha=0.4,
                 label=f"Generation {entry.n_gen}")
plot.save("convergence.png", dpi=150)
```

For animations upstream uses optional `pyrecorder.recorder.Recorder` with
`pyrecorder.writers.video.Video`, recording plots inside the writer context.
There is no `pymoo.visualization.video.Video(result.algorithm)` interface.
Follow the [video guide](https://pymoo.org/visualization/video.html) and validate the
selected writer/codec on the target machine. Video encoding and interactive
streaming were not executed in this refresh; static plots were.

Sources reviewed 2026-10-01: [visualization](https://pymoo.org/visualization/index.html),
[Heatmap](https://pymoo.org/visualization/heatmap.html),
[Petal](https://pymoo.org/visualization/petal.html), and released plotting source.

````

<a id="resource-8d8af5411d44308a"></a>

### `scripts/custom_problem_example.py`

<!-- embedded-resource: {"path":"scripts/custom_problem_example.py","encoding":"utf-8","bytes":5130,"sha256":"d3e20ca36e019b6de5cda28fe8f0e05ad79abcd43821f4ae6171fd6db1212b3a"} -->
````python
"""
Custom problem definition example using pymoo.

This script demonstrates how to define a custom optimization problem
and solve it using pymoo.
"""

from pymoo.core.problem import ElementwiseProblem
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.optimize import minimize
from pymoo.visualization.scatter import Scatter
import numpy as np


class MyBiObjectiveProblem(ElementwiseProblem):
    """
    Custom bi-objective optimization problem.

    Minimize:
        f1(x) = x1^2 + x2^2
        f2(x) = (x1-1)^2 + (x2-1)^2

    Subject to:
        0 <= x1 <= 5
        0 <= x2 <= 5
    """

    def __init__(self):
        super().__init__(
            n_var=2,                    # Number of decision variables
            n_obj=2,                    # Number of objectives
            n_ieq_constr=0,            # Number of inequality constraints
            n_eq_constr=0,             # Number of equality constraints
            xl=np.array([0, 0]),       # Lower bounds
            xu=np.array([5, 5])        # Upper bounds
        )

    def _evaluate(self, x, out, *args, **kwargs):
        """Evaluate objectives for a single solution."""
        # Objective 1: Distance from origin
        f1 = x[0]**2 + x[1]**2

        # Objective 2: Distance from (1, 1)
        f2 = (x[0] - 1)**2 + (x[1] - 1)**2

        # Return objectives
        out["F"] = [f1, f2]


class ConstrainedProblem(ElementwiseProblem):
    """
    Custom constrained bi-objective problem.

    Minimize:
        f1(x) = x1
        f2(x) = (1 + x2) / x1

    Subject to:
        x2 + 9*x1 >= 6          (g1 <= 0)
        -x2 + 9*x1 >= 1         (g2 <= 0)
        0.1 <= x1 <= 1
        0 <= x2 <= 5
    """

    def __init__(self):
        super().__init__(
            n_var=2,
            n_obj=2,
            n_ieq_constr=2,            # Two inequality constraints
            xl=np.array([0.1, 0.0]),
            xu=np.array([1.0, 5.0])
        )

    def _evaluate(self, x, out, *args, **kwargs):
        """Evaluate objectives and constraints."""
        # Objectives
        f1 = x[0]
        f2 = (1 + x[1]) / x[0]

        out["F"] = [f1, f2]

        # Inequality constraints (g <= 0)
        # Convert g1: x2 + 9*x1 >= 6  →  -(x2 + 9*x1 - 6) <= 0
        g1 = -(x[1] + 9 * x[0] - 6)

        # Convert g2: -x2 + 9*x1 >= 1  →  -(-x2 + 9*x1 - 1) <= 0
        g2 = -(-x[1] + 9 * x[0] - 1)

        out["G"] = [g1, g2]


def solve_custom_problem():
    """Solve custom bi-objective problem."""

    print("="*60)
    print("CUSTOM PROBLEM - UNCONSTRAINED")
    print("="*60)

    # Define custom problem
    problem = MyBiObjectiveProblem()

    # Configure algorithm
    algorithm = NSGA2(pop_size=40)

    # Solve
    result = minimize(
        problem,
        algorithm,
        ('n_gen', 50),
        seed=1,
        verbose=False
    )

    print(f"Number of solutions: {len(result.F)}")
    print(f"Objective space range:")
    print(f"  f1: [{result.F[:, 0].min():.3f}, {result.F[:, 0].max():.3f}]")
    print(f"  f2: [{result.F[:, 1].min():.3f}, {result.F[:, 1].max():.3f}]")

    # Visualize
    plot = Scatter(title="Custom Bi-Objective Problem")
    plot.add(result.F, color="blue", alpha=0.7)
    plot.show()

    return result


def solve_constrained_problem():
    """Solve custom constrained problem."""

    print("\n" + "="*60)
    print("CUSTOM PROBLEM - CONSTRAINED")
    print("="*60)

    # Define constrained problem
    problem = ConstrainedProblem()

    # Configure algorithm
    algorithm = NSGA2(pop_size=40)

    # Solve
    result = minimize(
        problem,
        algorithm,
        ('n_gen', 50),
        seed=1,
        verbose=False
    )

    # A constrained run can return no feasible optimum.
    if result.F is None:
        print("[FAIL] No feasible solution was found.")
        return result
    feasible = result.opt.get("FEAS").ravel()
    # Recheck the original equations, not only aggregated CV.
    _, G = problem.evaluate(result.X, return_values_of=["F", "G"])
    if not np.all(G[feasible] <= 0):
        raise ValueError("Selected candidates violate the original constraints")

    print(f"Total solutions: {len(result.F)}")
    print(f"Feasible solutions: {np.sum(feasible)}")
    print(f"Infeasible solutions: {np.sum(~feasible)}")

    if np.any(feasible):
        F_feasible = result.F[feasible]
        print(f"\nFeasible objective space range:")
        print(f"  f1: [{F_feasible[:, 0].min():.3f}, {F_feasible[:, 0].max():.3f}]")
        print(f"  f2: [{F_feasible[:, 1].min():.3f}, {F_feasible[:, 1].max():.3f}]")

        # Visualize feasible solutions
        plot = Scatter(title="Constrained Problem - Feasible Solutions")
        plot.add(F_feasible, color="green", alpha=0.7, label="Feasible")

        if np.any(~feasible):
            plot.add(result.F[~feasible], color="red", alpha=0.3, s=10, label="Infeasible")

        plot.show()

    return result


if __name__ == "__main__":
    # Run both examples
    result1 = solve_custom_problem()
    result2 = solve_constrained_problem()

    print("\n" + "="*60)
    print("EXAMPLES COMPLETED")
    print("="*60)

````

<a id="resource-df90bd98603dd7f9"></a>

### `scripts/decision_making_example.py`

<!-- embedded-resource: {"path":"scripts/decision_making_example.py","encoding":"utf-8","bytes":6148,"sha256":"95b03a494d9397be16d1c41fe09de825984d880a55b49ec4e0efc29e703c948a"} -->
````python
"""
Multi-criteria decision making example using pymoo.

This script demonstrates how to select preferred solutions from
an approximate Pareto front using various MCDM methods.
"""

from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.problems import get_problem
from pymoo.optimize import minimize
from pymoo.mcdm.pseudo_weights import PseudoWeights
from pymoo.visualization.scatter import Scatter
from pymoo.visualization.petal import Petal
import numpy as np


def run_optimization_for_decision_making():
    """Run optimization to obtain approximate Pareto front."""

    print("Running optimization to obtain approximate Pareto front...")

    # Solve ZDT1 problem
    problem = get_problem("zdt1")
    algorithm = NSGA2(pop_size=40)

    result = minimize(
        problem,
        algorithm,
        ('n_gen', 50),
        seed=1,
        verbose=False
    )

    print(f"Obtained {len(result.F)} solutions in approximate Pareto front\n")

    return problem, result


def apply_pseudo_weights(result, weights):
    """Apply pseudo-weights MCDM method."""

    print(f"Applying Pseudo-Weights with weights: {weights}")

    if result.F is None or result.X is None:
        raise ValueError("No feasible candidates are available for selection")
    F = np.asarray(result.F, dtype=float)
    weights = np.asarray(weights, dtype=float)
    if F.ndim != 2 or len(F) == 0 or not np.isfinite(F).all():
        raise ValueError("Expected a nonempty, finite multi-objective matrix")
    if len(result.X) != len(F):
        raise ValueError("Candidate X and F rows must remain aligned")
    if weights.shape != (F.shape[1],) or not np.isfinite(weights).all():
        raise ValueError("Supply one finite weight per objective")
    if np.any(weights < 0) or not np.isclose(weights.sum(), 1.0):
        raise ValueError("Weights must be nonnegative and sum to one")
    if result.CV is not None and np.asarray(result.CV).shape != (len(F), 1):
        raise ValueError("Expected one constraint-violation value per candidate")
    if result.CV is not None and (
        not np.isfinite(result.CV).all() or np.any(np.asarray(result.CV) > 0)
    ):
        raise ValueError("Recheck and filter infeasible candidates before selection")
    from pymoo.util.nds.non_dominated_sorting import NonDominatedSorting
    if len(NonDominatedSorting().do(F, only_non_dominated_front=True)) != len(F):
        raise ValueError("Filter dominated candidates before preference selection")
    if len(F) == 1:
        selected_idx = 0
    else:
        if np.any(np.ptp(F, axis=0) <= 0):
            raise ValueError("Remove constant objectives and revise weights explicitly")
        # PseudoWeights normalizes distances from the nadir internally.
        # It matches pseudo-weight vectors, not a weighted sum of objectives.
        selected_idx = int(PseudoWeights(weights).do(F))

    selected_x = result.X[selected_idx]
    selected_f = result.F[selected_idx]

    print(f"Selected solution (decision variables): {selected_x}")
    print(f"Selected solution (objectives): {selected_f}")
    print()

    return selected_idx, selected_x, selected_f


def compare_different_preferences(result):
    """Compare selections with different preference weights."""

    print("="*60)
    print("COMPARING DIFFERENT PREFERENCE WEIGHTS")
    print("="*60 + "\n")

    # Define different preference scenarios
    scenarios = [
        ("Equal preference", np.array([0.5, 0.5])),
        ("Prefer f1", np.array([0.8, 0.2])),
        ("Prefer f2", np.array([0.2, 0.8])),
    ]

    selections = {}

    for name, weights in scenarios:
        print(f"Scenario: {name}")
        idx, x, f = apply_pseudo_weights(result, weights)
        selections[name] = (idx, f)

    # Visualize all selections
    plot = Scatter(title="Decision Making - Different Preferences")
    plot.add(result.F, color="lightgray", alpha=0.5, s=20, label="Approximate Front")

    colors = ["red", "blue", "green"]
    for (name, (idx, f)), color in zip(selections.items(), colors):
        plot.add(f, color=color, s=100, marker="*", label=name)

    plot.show()

    return selections


def visualize_selected_solutions(result, selections):
    """Visualize selected solutions using petal diagram."""

    # Get objective bounds for normalization
    f_min = result.F.min(axis=0)
    f_max = result.F.max(axis=0)

    plot = Petal(
        title="Selected Solutions Comparison",
        bounds=[f_min, f_max],
        labels=["f1", "f2"]
    )

    colors = ["red", "blue", "green"]
    for (name, (idx, f)), color in zip(selections.items(), colors):
        plot.add(f, color=color, label=name)

    plot.show()


def find_extreme_solutions(result):
    """Find extreme solutions (best in each objective)."""

    print("\n" + "="*60)
    print("EXTREME SOLUTIONS")
    print("="*60 + "\n")

    # Best f1 (minimize f1)
    best_f1_idx = np.argmin(result.F[:, 0])
    print(f"Best f1 solution: {result.F[best_f1_idx]}")
    print(f"  Decision variables: {result.X[best_f1_idx]}\n")

    # Best f2 (minimize f2)
    best_f2_idx = np.argmin(result.F[:, 1])
    print(f"Best f2 solution: {result.F[best_f2_idx]}")
    print(f"  Decision variables: {result.X[best_f2_idx]}\n")

    return best_f1_idx, best_f2_idx


def main():
    """Main execution function."""

    # Step 1: Run optimization
    problem, result = run_optimization_for_decision_making()

    # Step 2: Find extreme solutions
    best_f1_idx, best_f2_idx = find_extreme_solutions(result)

    # Step 3: Compare different preference weights
    selections = compare_different_preferences(result)

    # Step 4: Visualize selections with petal diagram
    visualize_selected_solutions(result, selections)

    print("="*60)
    print("DECISION MAKING EXAMPLE COMPLETED")
    print("="*60)
    print("\nKey Takeaways:")
    print("1. Different weights lead to different selected solutions")
    print("2. Weight sensitivity must be checked on the actual candidate set")
    print("3. Visualization helps understand trade-offs")
    print("4. MCDM methods help formalize decision maker preferences")


if __name__ == "__main__":
    main()

````

<a id="resource-9c9af599e7e03726"></a>

### `scripts/many_objective_example.py`

<!-- embedded-resource: {"path":"scripts/many_objective_example.py","encoding":"utf-8","bytes":2329,"sha256":"4f6053cb0c00c44c31ab91c72e82555936ef81bcc7c9f356b813f5def9ff426b"} -->
````python
"""
Many-objective optimization example using pymoo.

This script demonstrates many-objective optimization (4+ objectives)
using NSGA-III on the DTLZ2 benchmark problem.
"""

from pymoo.algorithms.moo.nsga3 import NSGA3
from pymoo.problems import get_problem
from pymoo.optimize import minimize
from pymoo.util.ref_dirs import get_reference_directions
from pymoo.visualization.pcp import PCP
import numpy as np


def run_many_objective_optimization():
    """Run many-objective optimization example."""

    # Define the problem - DTLZ2 with 5 objectives
    n_obj = 5
    problem = get_problem("dtlz2", n_obj=n_obj)

    # Generate reference directions for NSGA-III
    # Das-Dennis simplex lattice: C(3 + 5 - 1, 5 - 1) = 35 directions.
    # This bounded demo does not establish convergence or full front coverage.
    # The dimension is positional: the factory's first argument is n_dim, and
    # passing it as n_obj= raises TypeError.
    ref_dirs = get_reference_directions("das-dennis", n_obj, n_partitions=3)

    print(f"Number of reference directions: {len(ref_dirs)}")

    # Configure NSGA-III algorithm
    algorithm = NSGA3(
        ref_dirs=ref_dirs,
        eliminate_duplicates=True
    )

    # Run optimization
    result = minimize(
        problem,
        algorithm,
        ('n_gen', 60),
        seed=1,
        verbose=True
    )

    # Print results summary
    print("\n" + "="*60)
    print("MANY-OBJECTIVE OPTIMIZATION RESULTS")
    print("="*60)
    print(f"Number of objectives: {n_obj}")
    print(f"Number of solutions: {len(result.F)}")
    print(f"Completed generations: {result.algorithm.n_gen - 1}")
    print(f"Number of function evaluations: {result.algorithm.evaluator.n_eval}")

    # Show objective space statistics
    print("\nObjective space statistics:")
    print(f"Minimum values per objective: {result.F.min(axis=0)}")
    print(f"Maximum values per objective: {result.F.max(axis=0)}")
    print("="*60)

    # Visualize using Parallel Coordinate Plot
    plot = PCP(
        title=f"DTLZ2 ({n_obj} objectives) - NSGA-III Results",
        labels=[f"f{i+1}" for i in range(n_obj)],
        normalize_each_axis=True
    )
    plot.add(result.F, alpha=0.3, color="blue")
    plot.show()

    return result


if __name__ == "__main__":
    result = run_many_objective_optimization()

````

<a id="resource-0cce01fa8ff1a460"></a>

### `scripts/multi_objective_example.py`

<!-- embedded-resource: {"path":"scripts/multi_objective_example.py","encoding":"utf-8","bytes":1757,"sha256":"57b9cb1a7084ab3fcbae81b41f0639af61c2b13f66f89028ab587895928709e8"} -->
````python
"""
Multi-objective optimization example using pymoo.

This script demonstrates multi-objective optimization using
NSGA-II on the ZDT1 benchmark problem.
"""

from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.problems import get_problem
from pymoo.optimize import minimize
from pymoo.visualization.scatter import Scatter
import matplotlib.pyplot as plt


def run_multi_objective_optimization():
    """Run multi-objective optimization example."""

    # Define the problem - ZDT1 (bi-objective)
    problem = get_problem("zdt1")

    # Configure NSGA-II algorithm
    algorithm = NSGA2(
        pop_size=40,
        eliminate_duplicates=True
    )

    # Run optimization
    result = minimize(
        problem,
        algorithm,
        ('n_gen', 50),
        seed=1,
        verbose=True
    )

    # Print results summary
    print("\n" + "="*60)
    print("MULTI-OBJECTIVE OPTIMIZATION RESULTS")
    print("="*60)
    print(f"Number of solutions in approximate Pareto front: {len(result.F)}")
    print(f"Completed generations: {result.algorithm.n_gen - 1}")
    print(f"Number of function evaluations: {result.algorithm.evaluator.n_eval}")
    print("\nFirst 5 solutions (decision variables):")
    print(result.X[:5])
    print("\nFirst 5 solutions (objective values):")
    print(result.F[:5])
    print("="*60)

    # Visualize results
    plot = Scatter(title="ZDT1 - NSGA-II Results")
    plot.add(result.F, color="red", alpha=0.7, s=30, label="Approximate Front")

    # Add true approximate Pareto front for comparison
    pf = problem.pareto_front()
    plot.add(pf, color="black", alpha=0.3, label="Analytic Pareto Front")

    plot.show()

    return result


if __name__ == "__main__":
    result = run_multi_objective_optimization()

````

<a id="resource-58014cf46f25899e"></a>

### `scripts/single_objective_example.py`

<!-- embedded-resource: {"path":"scripts/single_objective_example.py","encoding":"utf-8","bytes":1641,"sha256":"324bf358fc7049c07149b9154f201016e22d9ebe8115886f7756686c55f27582"} -->
````python
"""
Single-objective optimization example using pymoo.

This script demonstrates basic single-objective optimization
using the Genetic Algorithm on the Sphere function.
"""

from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.problems import get_problem
from pymoo.optimize import minimize
from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM
from pymoo.operators.sampling.rnd import FloatRandomSampling
from pymoo.termination import get_termination
import numpy as np


def run_single_objective_optimization():
    """Run single-objective optimization example."""

    # Define the problem - Sphere function (sum of squared distances from 0.5)
    problem = get_problem("sphere", n_var=10)

    # Configure the algorithm
    algorithm = GA(
        pop_size=40,
        sampling=FloatRandomSampling(),
        crossover=SBX(prob=0.9, eta=15),
        mutation=PM(eta=20),
        eliminate_duplicates=True
    )

    # Define termination criteria
    termination = get_termination("n_gen", 50)

    # Run optimization
    result = minimize(
        problem,
        algorithm,
        termination,
        seed=1,
        verbose=True
    )

    # Print results
    print("\n" + "="*60)
    print("OPTIMIZATION RESULTS")
    print("="*60)
    print(f"Best solution: {result.X}")
    print(f"Best objective value: {result.F[0]:.6f}")
    print(f"Completed generations: {result.algorithm.n_gen - 1}")
    print(f"Number of function evaluations: {result.algorithm.evaluator.n_eval}")
    print("="*60)

    return result


if __name__ == "__main__":
    result = run_single_objective_optimization()

````
