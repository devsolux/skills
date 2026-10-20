---
name: research-statistical-power
description: "Calculates sample sizes and statistical power for study planning. Applies when someone asks \"how many subjects/samples/replicates do I need\", wants an a priori power analysis, a minimum detectable effect (MDE), a power curve, or needs to justify a sample size for a grant, IRB protocol, or pre-registration. Covers closed-form power for t-tests, ANOVA, proportions, correlations, chi-square, and regression, plus simulation-based (Monte Carlo) power for complex designs — logistic/Poisson regression, mixed models, cluster-randomized trials, survival, and interactions. Also handles requests that only mention an effect size, alpha, or \"80% power\" without saying \"power analysis\" explicitly. For laying out the study (randomization, blocking, factorial/DOE, crossover, sequential designs) use experimental-design; for analyzing data already collected and reporting it use statistical-analysis."
relations: "academic-statistician, data-science-statistical-analysis, data-science-statsmodels, machine-learning-pymc, preclinical-relsa-severity-assessment, research-experimental-design, research-hypothesis-generation"
metadata:
  category: "research"
  display-name: "Statistical Power & Sample Size"
  source-file: "research/research-statistical-power.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Calculates sample sizes and statistical power for study planning."
---

# Statistical Power & Sample Size

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize research-statistical-power --output /tmp/research-statistical-power-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Power analysis plans the probability of rejecting a specified null under an assumed alternative. It answers **how many independent experimental units are needed to detect a scientifically important effect**, or what effects a feasible sample could detect. Choose the inferential goal first: precision, equivalence, noninferiority, or sequential monitoring need their own calculations; the bundled superiority-test helpers do not cover them.

Four quantities are locked together for any given test: **sample size (n)**, **effect size**, **significance level (α)**, and **power (1 − β)**. For a fixed design, analysis, and nuisance parameters, fixing three permits solving for the fourth when a solution exists. Every calculation in this skill is some rearrangement of that relationship.

This skill covers the two ways to do power analysis:
- **Analytical** power calculations (exact under some standard-test assumptions; asymptotic approximations for others) — see `references/closed_form_recipes.md`.
- **Simulation / Monte Carlo** (requires a credible data-generating process and a calibrated planned analysis) — see `references/simulation_based_power.md`.

For choosing and converting effect sizes — usually the hardest part — see `references/effect_sizes.md`.

## When to Use This Skill

- Determining required sample size before collecting data (a priori power analysis)
- Finding the minimum detectable effect (MDE) for a fixed, already-determined sample size
- Producing power curves (power vs. n, or power vs. effect size) for a grant or protocol
- Justifying a sample size for an IRB submission, grant, or pre-registration
- Powering designs with unequal group sizes or non-1:1 allocation
- Planning complex mixed models, GLMs, clustering, survival, mediation, and interactions through simulation when simpler approximations do not fit
- Accounting for multiple comparisons, attrition/dropout, or clustering in the sample-size estimate

## Installation

The local examples were checked on Python 3.13 with statsmodels 0.15.0, SciPy
1.18.1, NumPy 2.5.3, pandas 2.3.3, and Matplotlib 3.11.2. Use an environment
separate from the repository's development environment:

```bash
uv venv --python 3.13 .venv-power
uv pip install --python .venv-power/bin/python "statsmodels==0.15.0" "scipy==1.18.1" "numpy==2.5.3" "pandas==2.3.3" "matplotlib==3.11.2"
# Optional comparison / survival methods (also checked for current API use):
uv pip install --python .venv-power/bin/python "pingouin==0.7.0" "lifelines==0.30.3"
```

On Windows use `.venv-power/Scripts/python.exe`. Lifelines 0.30.3 requires
`pandas<3`; the tested pin above accommodates it. Mixed models and GLMs are
included in statsmodels. Record versions and seeds with the output; numerical
smoke tests do not establish a study's effect assumptions or Type I error control.

---

## The one decision that drives everything: the effect size

Power calculations are only as trustworthy as the effect size you feed them. **Do not invent a number.** Use, in rough order of preference:

1. A **minimally important effect** — the smallest effect that would actually change a decision or matter scientifically/clinically (the "smallest effect size of interest", SESOI). This is the most defensible basis: you power to detect what matters, not what you hope to see.
2. A **pilot or prior-study estimate**, with uncertainty and selection bias considered. Small pilots are imprecise; publication or significance-based selection can inflate effects. Use a justified uncertainty model or sensitivity range instead of an arbitrary shrinkage factor.
3. A **convention** (Cohen's small/medium/large) only as a last resort, and say so explicitly.

Whatever you pick, run a **sensitivity analysis**: report how required n changes across a plausible range of effect sizes, not a single point. A power analysis presented as one number hides its biggest source of uncertainty. See `references/effect_sizes.md` for benchmarks and conversions between d, f, r, η², odds ratios, and Cohen's h/w.

> **Avoid post-hoc ("observed") power.** Computing power from the effect size you just estimated is circular: for standard tests it largely restates the test statistic/p-value and adds no independent evidence of adequacy. If a study is already done and you want to know what it could have detected, report a **sensitivity analysis** (MDE at the achieved n) or, better, the confidence interval around the observed effect. This is a common reviewer complaint — do not produce observed power even if asked without flagging the issue.

---

## Quick recipes (closed-form)

The bundled `scripts/power.py` wraps statsmodels and SciPy into one consistent interface so you don't have to remember which solver belongs to which test. Run from `scripts/` or add that directory to `sys.path`.

```python
from power import sample_size, power, mde, power_curve

# 1. How many per group to detect Cohen's d = 0.5, two-sided, 80% power?
sample_size(test="t_ind", effect_size=0.5, power=0.80, alpha=0.05)
# -> 64 in sample 1; equal allocation gives 64 in sample 2

# 2. Two groups, 3:1 allocation (e.g. more controls than cases)
sample_size(test="t_ind", effect_size=0.5, power=0.80, ratio=3.0)

# 3. Fixed n=30/group — what's the minimum detectable d at 80% power?
mde(test="t_ind", nobs1=30, power=0.80, alpha=0.05)

# 4. One-way ANOVA, 4 groups, detect Cohen's f = 0.25
sample_size(test="anova", effect_size=0.25, k_groups=4, power=0.80)

# 5. Two proportions: 0.40 vs 0.55 (auto-converts to Cohen's h)
sample_size(test="two_proportions", prop1=0.40, prop2=0.55, power=0.80)

# 6. Correlation: detect r = 0.30
sample_size(test="correlation", effect_size=0.30, power=0.80)

# 7. Power curve for the grant figure
power_curve(test="t_ind", effect_size=0.5, n_range=range(10, 120, 5),
            save="power_curve.png")
```

For two-sample tests the return is **n1**, with `n2 = ceil(ratio * n1)`; `ratio=n2/n1`. Recheck power using the realized integer ratio. ANOVA rounds total n to a multiple of `k_groups`; paired n counts pairs. One-sided alternatives use signed effects and `"larger"`/`"smaller"`. Proportion MDEs return signed Cohen's h and need a baseline to convert to feasible probabilities.

Supported `test=` values: `t_ind` (two independent means), `t_paired`/`t_one` (paired or one-sample mean), `anova` (one-way), `two_proportions`, `one_proportion`, `correlation`, `chi2` (goodness-of-fit / contingency via effect size *w*), `linear_regression` (R² increment / f²). Full argument tables and the underlying statsmodels calls are in `references/closed_form_recipes.md`.

---

## When analytical assumptions do not fit: simulate

Use an analytical method when its design and assumptions match the planned analysis. For **logistic/Poisson regression, mixed-effects / repeated-measures models, cluster-randomized trials, survival analysis, mediation, or multi-way interactions**, simulation is often useful when available approximations omit material design features. The logic is always the same three steps:

1. **Simulate** a dataset from your assumed truth (the effect you want to detect, plus realistic noise, baseline rates, cluster structure, etc.).
2. **Analyze** it with the *exact* test/model you plan to use on the real data.
3. **Repeat** many times (≥1,000; 5,000–10,000 for a stable estimate near 80%). Power is the fraction of replicates in which the test is significant.

`scripts/simulate_power.py` provides a reusable harness plus worked examples (two-group difference, logistic regression, cluster-randomized trial with an ICC, and a linear mixed model). The core is just:

```python
from simulate_power import simulate_power, example_two_group_difference

# Runnable software check: n is per group, effect is a raw mean difference.
gen_and_test = example_two_group_difference(effect=0.5, sd=1.0, alpha=0.05)
est = simulate_power(gen_and_test, n=64, n_sims=2000, alpha=0.05, seed=0)
print(est)  # power, 95% Monte Carlo CI, failure and warning counts
```

The callback must return a boolean rejection decision using the planned alpha internally. The harness's `alpha` argument does not threshold returned p-values or pass alpha into the callback; returning a raw p-value now raises `TypeError` instead of counting a nonzero float as rejection. The harness rejects nonpositive sample/replicate counts and invalid search bounds; an unmet target at the sample-size cap raises an explicit error. The examples check convergence and finite p-values. Expected failures raise `SimulationFitError`; the harness counts them as non-rejections and reports `n_failures`/`failure_reasons`, retaining every replicate in the denominator. It also reports warning counts; unexpected errors propagate. First check Type I error under the null. A noisy bisection search yields a candidate n: verify nearby sizes with more replicates and a fresh seed.

Report the **Monte Carlo confidence interval** on the estimate (the harness returns it) to quantify simulation sampling error; it does not cover uncertainty in the assumed effect, model, or adaptively chosen n. See `references/simulation_based_power.md` for the full patterns, including how to search for the n that hits target power and how to model dropout and clustering.

---

## Adjustments people forget

These routinely make the difference between an adequately powered study and an underpowered one. Apply them explicitly and state that you did.

- **Multiple comparisons.** If the analysis tests *m* hypotheses with a Bonferroni-style correction, power each test at the corrected α (e.g. α/m), which raises n. Better: power on the family-wise or FDR-controlled procedure directly via simulation. Specify which primary, co-primary, secondary, or interaction claims need adequate power and which multiplicity procedure applies; secondary endpoints need not all be confirmatory.
- **Attrition / dropout / unusable samples.** Power gives the n you need *analyzed*. Inflate the *enrolled* n: `n_enroll = ceil(n_analyzed / (1 − dropout_rate))`. A 20% dropout rate means enrolling 25% more than the formula returns.
- **Clustering (design effect).** For equal-size parallel clusters with exchangeable correlation, `DEFF = 1 + (m − 1)·ICC` is a planning approximation. It is not a universal adjustment for repeated-measures contrasts, unequal cluster sizes, or few clusters. Model those structures directly. Treating clustered data as independent is **pseudoreplication** and badly overstates power — for cluster-randomized designs, simulate instead.
- **One- vs. two-sided.** Two-sided is the default and almost always the right choice; a one-sided test buys power only by refusing to detect an effect in the unexpected direction. Justify any one-sided test.
- **Unequal allocation.** Equal groups are most efficient for the equal-variance, equal-cost two-mean design used here; different costs or variances can change the optimum. If allocation is fixed by design (e.g. 2:1 treatment:control), pass `ratio=` so the calculation reflects it.

---

## Workflow

1. **State the design and the planned analysis.** Define the estimand, independent experimental unit, allocation, direction, nuisance assumptions, and exact planned analysis; choose a matching analytical method or simulation.
2. **Choose the effect size** on a defensible basis (SESOI > shrunk pilot > convention) and write down the justification.
3. **Set α and target power.** Conventional defaults are α = 0.05 (two-sided) and power = 0.80; 0.90 is common for confirmatory/clinical work. State them.
4. **Compute** with `scripts/power.py` (closed-form) or `scripts/simulate_power.py` (simulation).
5. **Sensitivity analysis.** Recompute across a range of plausible effect sizes and produce a power curve. This is the deliverable, not a single number.
6. **Apply adjustments** for dropout, clustering, and multiplicity.
7. **Report** following the template below.

---

## Reporting template

A defensible power statement contains every input, so a reader could reproduce it. Adapt:

```
A priori power analysis was conducted to determine the sample size needed to detect
a [between-group difference of Cohen's d = 0.50], which we considered the smallest
effect of clinical interest. With α = .05 (two-sided) and power = .80, a two-sample
equal-variance t-test requires n = 64 per group (128 total; statsmodels 0.15.0).
Allowing for 20% attrition, we will enrol 160 participants. A sensitivity analysis
showed required n ranges from 45 to 100 per group across plausible effects
d = 0.40–0.60 (Figure X).
```

The numerical example above does not establish that d = 0.50 is clinically important. For simulation: also state the data-generating assumptions (baseline rate, residual SD, ICC, cluster sizes), the number of simulations, and the Monte Carlo CI.

---

## Common pitfalls

1. **Inventing the effect size** or copying an inflated pilot estimate — the most common way power analyses go wrong.
2. **Reporting a single n** instead of a sensitivity range / power curve.
3. **Post-hoc / observed power** — circular and uninformative; use sensitivity analysis or the effect-size CI instead.
4. **Ignoring clustering** (pseudoreplication) — counting cells/measurements as if they were independent subjects.
5. **Forgetting dropout** — powering the analyzed n but enrolling the same number.
6. **Confusing α with power**, or one-sided with two-sided.
7. **Powering only the primary endpoint** while reporting secondary/interaction tests that need far larger n.
8. **Using a t-test formula for a model you won't actually fit** (e.g. planning a logistic regression with a means-based calculation) — match the power method to the planned analysis.

---

## Resources

### Scripts
- `scripts/power.py` — unified closed-form interface (`sample_size`, `power`, `mde`, `power_curve`) over statsmodels/SciPy for all standard tests.
- `scripts/simulate_power.py` — Monte Carlo power harness with `simulate_power()` and `find_sample_size()`, plus worked examples (two-group, logistic regression, cluster-randomized, linear mixed model).

### References
- `references/closed_form_recipes.md` — per-test argument conventions and tested statsmodels/Pingouin calls, including proportions, chi-square, and regression.
- `references/simulation_based_power.md` — full simulation patterns for GLMs, mixed models, cluster designs, survival, and dropout.
- `references/effect_sizes.md` — choosing effect sizes (SESOI), Cohen's benchmarks, and conversions between d, f, r, η²/f², OR, h, and w.

### Related skills
- **experimental-design** — once you know n, lay out the actual study (randomization, blocking, factorial/DOE, crossover, sequential designs).
- **statistical-analysis** — assumption checks, running the test, effect sizes, and APA reporting after data collection.
- **statsmodels** / **pymc** — fitting the models referenced here.

### Key references
- Cohen, J. (1988). *Statistical Power Analysis for the Behavioral Sciences* (2nd ed.).
- Lakens, D. (2022). [Sample Size Justification](https://doi.org/10.1525/collabra.33267). Collabra: Psychology, 8(1).
- Arnold, B. F. et al. (2011). [Simulation methods to estimate design power](https://doi.org/10.1186/1471-2288-11-94). *BMC Medical Research Methodology*, 11:94.
- Current upstream API/source links and approximation limits are recorded in the three references above.


## Runtime notes

### Environment and dependencies

Requires Python >=3.12 with statsmodels, scipy, numpy, pandas, and matplotlib. Optional comparison uses pingouin; survival extensions use lifelines (requires pandas<3). Installation needs network access unless packages are cached. Calculations run locally without credentials.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/closed_form_recipes.md`](#resource-9eb64234f85c4c90)
- [`references/effect_sizes.md`](#resource-97f62ccb1d048181)
- [`references/simulation_based_power.md`](#resource-1d2b3cf67501cd63)
- [`scripts/power.py`](#resource-41d654a4576ceb0a)
- [`scripts/simulate_power.py`](#resource-79e591292feea780)

<a id="resource-9eb64234f85c4c90"></a>

### `references/closed_form_recipes.md`

<!-- embedded-resource: {"path":"references/closed_form_recipes.md","encoding":"utf-8","bytes":11159,"sha256":"c303aa5b5103077304254f48309169609a3b0537748c68e0df4abd33cb9d4384"} -->
````markdown
# Closed-Form Power Recipes

Argument conventions and the underlying statsmodels/scipy calls for every test
the `scripts/power.py` helper supports. Use this when you need to call statsmodels
directly, understand an argument, or handle a case the wrapper doesn't cover.

The four solver quantities — `effect_size`, sample size, `alpha`, `power` — obey
a test-specific equation: set exactly one to `None` for `solve_power`. Check that the requested solution exists and re-evaluate power after rounding. The wrapper requires `alpha < target_power < 1`, validates domains, and rejects unexpected keyword arguments. All examples below were executed with statsmodels 0.15.0 / SciPy 1.18.1 on 2026-10-01.

## Table of contents
- [Two independent means (t-test)](#two-independent-means)
- [Paired / one-sample mean](#paired--one-sample-mean)
- [One-way ANOVA](#one-way-anova)
- [Two proportions](#two-proportions)
- [One proportion](#one-proportion)
- [Correlation](#correlation)
- [Chi-square (goodness-of-fit / contingency)](#chi-square)
- [Multiple regression (R² increment)](#multiple-regression)
- [Effect-size argument cheat sheet](#effect-size-units-per-test)

---

## Two independent means

Effect size = **Cohen's d** = (μ₁ − μ₂) / σ_pooled.

```python
from statsmodels.stats.power import TTestIndPower
analysis = TTestIndPower()

# n per group for d=0.5, 80% power, two-sided
n1 = analysis.solve_power(effect_size=0.5, alpha=0.05, power=0.80,
                          ratio=1.0, alternative="two-sided")

# achieved power at n1=64 per group
pw = analysis.solve_power(effect_size=0.5, nobs1=64, alpha=0.05,
                          ratio=1.0, alternative="two-sided")

# minimum detectable d at n1=30 per group, 80% power
d_min = analysis.solve_power(nobs1=30, alpha=0.05, power=0.80, ratio=1.0,
                             alternative="two-sided")
```

`ratio = nobs2 / nobs1`. For 2:1 allocation set `ratio=2.0`; the returned `nobs1`
is the smaller group for that ratio. Return n1, then enroll `ceil(ratio*n1)` in group 2 and recheck with the realized ratio. The helper assumes equal variances; Welch/heteroskedastic or clustered designs need a matching method. Effects are signed as mean1 minus mean2. `alternative` ∈ `"two-sided"`, `"larger"`, `"smaller"`.

## Paired / one-sample mean

Effect size = **Cohen's dz** for paired (mean difference / SD of the differences),
or d for one-sample. Use `TTestPower` (single-sample solver); `nobs` is the number
of pairs / observations.

```python
from statsmodels.stats.power import TTestPower
TTestPower().solve_power(effect_size=0.4, alpha=0.05, power=0.80,
                         alternative="two-sided")  # -> number of pairs
```

Note: for paired designs dz depends on the within-pair correlation ρ:
`dz = d / sqrt(2*(1-rho))` only if the two marginal SDs are equal and d uses that common SD. Generally `SD(diff) = sqrt(SD1**2 + SD2**2 - 2*rho*SD1*SD2)`. Higher ρ ⇒ larger dz ⇒ smaller n. If you only know
the raw mean difference and SDs, estimate ρ or simulate.

## One-way ANOVA

Effect size = **Cohen's f** = sqrt(η² / (1 − η²)). `nobs` here is **total** n
across all groups under equal allocation and common within-group variance. Round per-group n up, then multiply by `k_groups`; the wrapper performs this balanced rounding.

```python
import math
from statsmodels.stats.power import FTestAnovaPower
total_n = FTestAnovaPower().solve_power(effect_size=0.25, k_groups=4,
                                        alpha=0.05, power=0.80)
per_group = math.ceil(total_n / 4)
total_enrolled = 4 * per_group
```

Conversions: f = 0.10 (small), 0.25 (medium), 0.40 (large). From η²:
`f = sqrt(eta2/(1-eta2))`. From R²: same formula with R².

## Two proportions

Effect size = **Cohen's h** = 2·asin(√p₁) − 2·asin(√p₂). Convert proportions to h,
then use the normal approximation `NormalIndPower`.

```python
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
h = proportion_effectsize(0.40, 0.55)
n1 = NormalIndPower().solve_power(effect_size=h, alpha=0.05, power=0.80,
                                  ratio=1.0, alternative="two-sided")
```

Alternative **normal approximation for a pooled-null / unpooled-alternative z-test**, not the same arcsine calculation and not an exact binomial test:

```python
from statsmodels.stats.proportion import (
    samplesize_proportions_2indep_onetail, power_proportions_2indep,
)
n1 = samplesize_proportions_2indep_onetail(
    diff=0.55 - 0.40, prop2=0.40, power=0.80, ratio=1,
    alpha=0.05, alternative="two-sided",
)
pw = power_proportions_2indep(
    diff=0.15, prop2=0.40, nobs1=n1, ratio=1, alpha=0.05,
    alternative="two-sided", return_results=False,
)
```

`samplesize_proportions_2indep_onetail` accepts two-sided alternatives but neglects the distant rejection tail when solving n. Pass the intended alpha directly; it handles tail selection internally. Only a null difference of zero is currently supported.

For small samples or rare events, prefer **simulation** with the exact test you'll
run (Fisher's exact, or a chi-square with continuity correction).

## One proportion

Test p against a fixed reference p₀. Convert both to the arcsine scale via Cohen's h
and select statsmodels' single-sample branch (`ratio=0` is a special switch, not an allocation ratio). This is an arcsine-normal approximation, not the exact binomial test.

```python
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
h = proportion_effectsize(0.60, 0.50)
n = NormalIndPower().solve_power(effect_size=h, alpha=0.05, power=0.80, ratio=0.0)
```

For exact binomial planning, enumerate binomial outcomes or simulate using `scipy.stats.binomtest(k, n, p=prop0, alternative=...)`. Its alternatives are `"two-sided"`, `"greater"`, `"less"`; power can change irregularly with integer n because of discrete rejection regions. Cohen's h is only an effect transform, not an exact-test power calculation.

`mde("one_proportion", nobs=100)` and `mde("two_proportions", nobs1=100)` return h; omit proportions. To convert a signed h at baseline p0, let `theta = asin(sqrt(p0)) + h/2`. A feasible p1 exists only when `0 <= theta <= pi/2`; then `p1 = sin(theta)**2`. Squaring sine outside that interval gives a spurious probability. For two-sided h, examine both signs and baseline feasibility.

## Correlation

Effect size = **Pearson r**. No statsmodels solver; use the Fisher z transform
(implemented in `power.py`). A familiar approximate n for r at power 1-beta, two-sided (neglecting the far tail), is:

```
z_r = arctanh(r)
n   = ((z_{1-α/2} + z_{1-β}) / z_r)^2 + 3
```

The helper inverts its complete Fisher-z rejection probability so `sample_size`, `power`, and `mde` use the same approximation. It requires `n > 3` and `abs(r) < 1`. For `"larger"` only the upper tail contributes; for `"smaller"` only the lower. At r=0, each returns alpha. A signed effect opposite a one-sided alternative cannot attain target power above alpha.

`pingouin.power_corr(r=0.3, power=0.8, alternative="two-sided")` uses a bias-corrected Fisher transform and t-derived critical correlation; it is **not numerically identical** (84.07364 versus about 84.92761 before rounding; both round to 85). Pingouin 0.7.0 uses `"greater"`/`"less"` for directional alternatives, unlike the wrapper's `"larger"`/`"smaller"`. Neither method covers partial/rank correlations or arbitrary non-normal dependence without further assumptions.

## Chi-square

Effect size = **Cohen's w** = sqrt(Σ (p_i − p0_i)² / p0_i). For a contingency table,
`w = sqrt(χ²/N)` and equals Cramér's V·sqrt(min(r−1, c−1)). Degrees of freedom:
goodness-of-fit `dof = k − 1` when no null parameters are fitted (subtract fitted parameter df when appropriate); contingency `dof = (r−1)(c−1)`. `n_bins = dof + 1`.

```python
from statsmodels.stats.power import GofChisquarePower
n = GofChisquarePower().solve_power(effect_size=0.3, n_bins=5, alpha=0.05, power=0.80)
```

w benchmarks: 0.10 (small), 0.30 (medium), 0.50 (large).

## Multiple regression

Effect size = **Cohen's f²** = R²/(1−R²) for the overall model, or
ΔR²/(1−R²_full) for a set of added predictors. `power.py` solves this directly via
the noncentral F with the declared planning convention `lambda = f2*n`. The assumed f² must match the tested block after conditioning on nuisance predictors; for a specified fixed covariate matrix use its actual noncentrality or simulate.

Statsmodels 0.15.0 includes `FTestPowerF2` with f² units and correctly named df arguments. Legacy `FTestPower` uses f (not f²) and reversed df names. In `FTestPowerF2`, `lambda=f2*(df_num+df_denom+ncc)`; matching this wrapper for a tested subset needs `ncc=k_total-df_num+1`, not blindly its default 1.

```python
from power import sample_size, power
# detect f^2 = 0.15 from 3 tested predictors (3 total in the model)
sample_size("linear_regression", effect_size=0.15, df_num=3, k_total=3, power=0.80)
```

- `df_num` = number of predictors being **tested** (the numerator df).
- `k_total` = total non-intercept predictor columns in the full model (including controls and dummy/interaction columns, not merely named variables). `df_denom = n − k_total − 1`.

The wrapper rejects nonpositive residual df and searches integer n up to 1,000,000; `round_up=False` still returns an integer for regression. It raises if the cap cannot reach the target.

f² benchmarks: 0.02 (small), 0.15 (medium), 0.35 (large).

## Effect-size units per test

| Test | `power.py` `test=` | Effect size | Small / Medium / Large |
|------|--------------------|-------------|------------------------|
| Two independent means | `t_ind` | Cohen's d | 0.2 / 0.5 / 0.8 |
| Paired / one-sample | `t_paired`, `t_one` | Cohen's d (dz) | 0.2 / 0.5 / 0.8 |
| One-way ANOVA | `anova` | Cohen's f | 0.1 / 0.25 / 0.4 |
| Two proportions | `two_proportions` | Cohen's h (auto from props) | 0.2 / 0.5 / 0.8 |
| One proportion | `one_proportion` | Cohen's h (auto) | 0.2 / 0.5 / 0.8 |
| Correlation | `correlation` | Pearson r | 0.1 / 0.3 / 0.5 |
| Chi-square | `chi2` | Cohen's w | 0.1 / 0.3 / 0.5 |
| Regression (ΔR²) | `linear_regression` | Cohen's f² | 0.02 / 0.15 / 0.35 |

Benchmarks are last-resort conventions — prefer a smallest-effect-of-interest.
See `effect_sizes.md`.


## Current primary API/source references

- [statsmodels power source, v0.15.0](https://github.com/statsmodels/statsmodels/blob/v0.15.0/statsmodels/stats/power.py): t, normal, ANOVA, chi-square and FTestPowerF2 contracts.
- [statsmodels proportion source, v0.15.0](https://github.com/statsmodels/statsmodels/blob/v0.15.0/statsmodels/stats/proportion.py): h and proportion-z approximations.
- [Pingouin power source, v0.7.0](https://github.com/raphaelvallat/pingouin/blob/v0.7.0/src/pingouin/power.py): correlation approximation/direction.
- [SciPy binomtest](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html) and [noncentral F](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ncf.html).

````

<a id="resource-97f62ccb1d048181"></a>

### `references/effect_sizes.md`

<!-- embedded-resource: {"path":"references/effect_sizes.md","encoding":"utf-8","bytes":6110,"sha256":"b2e3c9578dce59222797ea55e9bc2c3883764adfdfdc0eed3793fb4d71fbf0a7"} -->
````markdown
# Choosing and Converting Effect Sizes

The effect size is the input that makes or breaks a power analysis, and it is the
one people most often get wrong. Power computed from a guessed or inflated effect
is worse than no power analysis, because it carries false authority. This file
covers how to pick a defensible value and how to convert between the metrics
different tests use.

## How to choose (in order of preference)

### 1. Smallest effect size of interest (SESOI) — best
Power to detect the smallest effect that would actually **change a decision** or
matter scientifically/clinically, not the effect you hope or expect to see. Ways to
set it:
- **Anchor-based:** the smallest difference patients/users can perceive or that
  crosses a clinical threshold (e.g. a 5-point change on a validated scale).
- **Resource/decision-based:** the smallest effect that would justify adopting the
  intervention given its cost.
- **Benchmark-based:** an effect smaller than which you'd treat the result as
  practically null.

Powering on the SESOI is the most defensible choice: if the true effect is larger,
you're even better powered; if it's smaller, you've decided it doesn't matter.

### 2. Prior estimate — but shrink it
Pilot estimates are often very uncertain. Publication or significance-based
selection can bias an available estimate upward; it does not make every pilot
upward-biased. Use a relevant synthesis, justified shrinkage/assurance model, or
plausible range. A confidence-bound safeguard needs a prespecified confidence
level and direction. If the interval includes zero, no finite sample achieves
high power against every value in it; do not take an absolute negative endpoint
and call it conservative. There is no universal pilot-size cutoff that makes
effect estimation reliable.

### 3. Convention — last resort, and say so
Cohen's small/medium/large are arbitrary and field-blind. They were never meant as
substitutes for domain knowledge. Use them only when nothing better exists, state
explicitly that you did and examine several values. A generic "small" label is
not a scientific justification for any particular field.

## Always do a sensitivity analysis
Whatever you pick, report how required n varies across a plausible range of effects
(e.g. a power curve, or a small table of n at d = 0.3, 0.4, 0.5). A single n hides
the dominant source of uncertainty. This is the actual deliverable of a good power
analysis.

## Benchmark table (Cohen's conventions)

| Metric | Used for | Small | Medium | Large |
|--------|----------|-------|--------|-------|
| d | mean differences (t-tests) | 0.20 | 0.50 | 0.80 |
| f | ANOVA | 0.10 | 0.25 | 0.40 |
| f² | regression / multiple R² | 0.02 | 0.15 | 0.35 |
| r | correlation | 0.10 | 0.30 | 0.50 |
| η² (eta-squared) | ANOVA variance explained | 0.01 | 0.06 | 0.14 |
| h | proportions (arcsine) | 0.20 | 0.50 | 0.80 |
| w | chi-square | 0.10 | 0.30 | 0.50 |
Odds ratios have no universal small/medium/large thresholds. The same OR implies
different absolute risk differences at different baseline risks; use a justified
baseline and direction.

## Conversions

**d ↔ r** (population/two-group planning conversion to point-biserial r,
equal allocation and common within-group variance; not a general Pearson-r
conversion or an exact finite-sample correction)
```
r = d / sqrt(d^2 + 4)            # equal groups
d = 2r / sqrt(1 - r^2)
```

**d ↔ Cohen's f**  (k groups; for two equal groups f = d/2)
```
f = abs(d) / 2                   # two equal groups; f is nonnegative
```

**f ↔ η²**
```
f   = sqrt(eta2 / (1 - eta2))
eta2 = f^2 / (1 + f^2)
```

**f² ↔ R²**  (regression)
```
f2 = R2 / (1 - R2)               # whole model
f2 = dR2 / (1 - R2_full)         # increment from added predictors
```

**proportions → Cohen's h**
```
h = 2*asin(sqrt(p1)) - 2*asin(sqrt(p2))
```
In Python: `statsmodels.stats.proportion.proportion_effectsize(p1, p2)`.

**proportions → Cohen's w** (for chi-square, against expected p0_i)
```
w = sqrt( sum( (p_i - p0_i)^2 / p0_i ) )
```
For a Pearson chi-square statistic without continuity correction, `w = sqrt(chi2 / N)`, and `w = V * sqrt(min(r-1, c-1))` where V is
Cramér's V.

**odds ratio → log-odds** (for logistic-regression power by simulation)
```
beta = log(OR)                   # log-odds change per specified predictor unit
```

For a continuous predictor, OR per SD is `exp(beta * SD_x)`; for a binary
predictor it compares x=1 against x=0. With an intercept-only baseline `p0`,
`intercept=log(p0/(1-p0))` gives the conditional risk at x=0, not generally the
marginal population risk after adding covariate effects.

**standardized → raw**
A standardized effect is only as good as the SD you divide by. If you know the raw
difference and the SD, work in raw units and convert at the end:
`d = (mean1 - mean2) / sd_pooled`. For paired designs, `dz` uses the SD of the
*differences*, which depends on the within-pair correlation — see
`closed_form_recipes.md`.

## Common mistakes

- **Using the observed/expected effect instead of the SESOI** — you end up powered
  for your hopes, not for what matters.
- **Ignoring prior-estimate uncertainty and selection bias** — an optimistic effect can understate required n.
- **Mixing up d and f, or η² and f²** — they differ by the conversions above; a
  factor-of-2 error in d quadruples or quarters the required n.
- **Reporting one number** — always show the sensitivity range.
- **Treating Cohen's benchmarks as truth** — they're conventions, not measurements.


Reviewed 2026-10-01 against [Lakens (2022), Sample Size Justification](https://doi.org/10.1525/collabra.33267),
[statsmodels proportion_effectsize](https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.proportion_effectsize.html),
and [statsmodels one-way effect-size definitions](https://www.statsmodels.org/stable/generated/statsmodels.stats.oneway.effectsize_oneway.html).
These are planning assumptions and algebraic conversions, not validation of a
scientific SESOI, pilot population, or clinical decision threshold.

````

<a id="resource-1d2b3cf67501cd63"></a>

### `references/simulation_based_power.md`

<!-- embedded-resource: {"path":"references/simulation_based_power.md","encoding":"utf-8","bytes":10163,"sha256":"963fd56791e6db1bffb94efda7c9bef9c3195e3dec3e2a9918d17f3536ec150f"} -->
````markdown
# Simulation-Based (Monte Carlo) Power

Simulation estimates a specified analysis procedure under an assumed
data-generating process. It is useful when analytical methods omit important
design features; it is only as credible as those assumptions. Several GLM,
cluster, repeated-measures, and survival designs do have analytical approximations.
Use one when it matches the estimand and planned analysis; otherwise simulate.

## The recipe (always the same)

1. **Simulate** a dataset of size *n* from your assumed truth: the effect you want
   to detect, plus realistic structure (baseline rates, residual SD, cluster random
   effects, dropout, covariate distributions).
2. **Analyze** it with the *exact* model/test planned for the real study.
3. **Repeat** R times. Power = fraction of replicates where the test is significant.
   Use R ≥ 1,000; use 5,000–10,000 for a stable estimate near the 80% decision point.

Always report the **Monte Carlo confidence interval** on the estimate (the
`scripts/simulate_power.py` harness returns a Wilson interval). With R = 1,000 the
±2 SE width near p = 0.8 is roughly ±0.025, so don't over-interpret 0.81 vs 0.79.

## Using the harness

`scripts/simulate_power.py` gives you `simulate_power()` and `find_sample_size()`.
You supply a function `gen_and_test(n, rng) -> bool` that builds one dataset, runs
the analysis, and returns whether it was significant. The `rng` is a seeded
`numpy.random.Generator` so each replicate consumes fresh pseudorandom draws. Reproduction also requires
recording software versions; seeded generator streams need not be identical
across future NumPy versions.

```python
from simulate_power import (simulate_power, find_sample_size,
                            example_two_group_difference)

alpha = 0.05
# n is per group; use this as a runnable template and replace the generator/test.
gen_and_test = example_two_group_difference(effect=0.5, sd=1.0, alpha=alpha)
est = simulate_power(gen_and_test, n=64, n_sims=2000, alpha=alpha, seed=0)
print(est)

# A candidate, not a guarantee of globally minimal n under Monte Carlo noise.
n, est = find_sample_size(gen_and_test, target_power=0.80, n_sims=1000,
                          alpha=alpha, lo=40, hi=100, seed=0, verbose=False)
# Check neighboring sizes with more replicates and an independent seed.
checks = [simulate_power(gen_and_test, n=j, n_sims=5000,
                         alpha=alpha, seed=2026) for j in (n - 1, n, n + 1)]
```

The file ships four adaptable examples: two-group difference (a sanity check
against the closed-form t-test), logistic regression, a cluster-randomized trial
with an ICC, and a repeated-measures linear mixed model. Copy the closest one and
edit the data-generating block.

## When simulation is useful

| Design / analysis | Features to include | What to simulate |
|-------------------|----------------|------------------|
| Logistic / Poisson regression | Power depends on the full covariate distribution | Generate predictors, compute the linear predictor, draw the outcome, fit the GLM |
| Mixed-effects / repeated measures | Random effects + within-subject correlation | Draw subject/cluster random effects, then observations; fit `mixedlm` |
| Cluster-randomized trial | ICC inflates variance; clusters are the unit | Cluster random intercepts via ICC; fit the planned cluster-aware analysis; check small-cluster inference |
| Survival (Cox / log-rank) | Censoring and event-time distribution | Draw event and censoring times; fit `lifelines` CoxPH or run a log-rank test |
| Interaction terms | The target is the interaction contrast, not either main effect | Generate the factorial structure and the interaction effect; test that coefficient |
| Mediation | Product-of-coefficients null is non-normal | Simulate the path model; bootstrap or test the indirect effect |
| Non-standard / custom test | Analytical assumptions do not match the design | Whatever your analysis script does |

## Key correctness points

- **Analyze exactly as planned.** If the real analysis adjusts for covariates,
  include them in the simulation. If it uses a robust SE or a specific correction,
  apply it in `gen_and_test`. The whole value of simulation is fidelity to the plan.
- **Handle estimation failures explicitly.** The bundled examples check convergence,
  separation/Hessian failures, and finite p-values. They raise `SimulationFitError`
  for anticipated failures; the harness retains those runs in the denominator as
  non-rejections and reports `n_failures` plus `failure_reasons`. Unexpected
  exceptions propagate. Counting failures this way defines an unconditional
  operational rejection rate; it does not prove valid statistical inference.
  Frequent failures require revising the planned analysis/design, not silently
  dropping replicates. Warnings are summarized in `n_warned` and `warning_counts`;
  inspect their categories even when a fit reports convergence.
- **Watch Type I error too.** As a check, simulate under the *null* (effect = 0)
  and confirm the rejection rate ≈ α. If it's inflated (common with small-cluster
  mixed models or naive cluster SEs), your planned analysis is anticonservative and
  the power number is meaningless until you fix the analysis.
- **Separate search from confirmation.** A fixed seed makes results reproducible,
  but does not remove noise or make power monotone in n. Bisection is only a
  heuristic for a design with increasing power. Confirm the selected n and nearby
  feasible allocations with larger runs and fresh seeds. The ordinary Wilson CI
  at an adaptively selected n is not selection-adjusted. If discrete tests,
  allocation rounding, or failures cause nonmonotonicity, inspect a grid instead.
- **Keep alpha in the callback.** The harness validates its `alpha` argument but
  does not forward it or threshold p-values. The callback must return bool, and
  must use the same planned threshold/procedure; raw p-values raise `TypeError`.
- **Distinguish conditional assumptions.** Logistic `beta` is per raw predictor
  unit; `base_rate` is risk at x=0. `n` is total observations for that example,
  clusters per arm for the cluster example, and subjects for repeated measures.
  The mixed-model examples use REML random intercepts and asymptotic Wald tests;
  they do not implement small-sample df corrections or random slopes.

## Modeling realistic complications

- **Dropout.** Either simulate missingness directly (drop rows / occasions under
  the assumed mechanism, then apply the planned missing-data analysis — estimates rejection rates
  under that assumed mechanism, but does not itself estimate bias or validate MAR/MNAR assumptions), or compute the analyzed n and inflate the enrolled n by
  `1/(1−dropout)`.
- **Clustering / ICC.** Split total variance into between-cluster (τ²) and residual
  (σ²) with `ICC = τ²/(τ²+σ²)`, draw a cluster random effect ~ N(0, τ), add it to
  every member of the cluster. See `example_cluster_randomized`.
- **Unequal allocation / stratification.** Generate the exact group sizes and strata
  the design will produce; don't assume balance the design won't deliver.
- **Repeated measures.** Subject random intercept (and slope, if relevant) plus a
  within-subject residual; the correlation is `τ²/(τ²+σ²)` only for the random-intercept, independent-homoskedastic-residual example. Time-dependent residual correlation/random slopes require a richer generator and fit.

## Reporting a simulation-based power analysis

State enough that someone could rerun it:

```text
Power was estimated at [n and its unit] with [R] independent replicates at each
prespecified sample size. The generator assumed [effect in raw units], [covariate
distribution], [conditional baseline risk / residual variance], [ICC, cluster sizes],
and [dropout/censoring]. The analysis used [model, estimand, test, multiplicity rule],
matching the protocol. At alpha [value], [hits]/[all R] runs rejected the null
([power], 95% Wilson Monte Carlo CI [low, high]); [failures] fits failed and were
retained as non-rejections. Warning categories were [counts]. Null simulations
at the same design gave [Type I error and MC CI]. Candidate n was confirmed with
[fresh seed and R]. Assumption sensitivity covered [ranges]. Code/versions: [link].
```

Replace every bracket with executed results; this template contains no invented
study outcome. Monte Carlo CIs quantify sampling noise at fixed assumptions,
not uncertainty in effects, nuisance parameters, or population transportability.

## Current primary sources and execution scope

Reviewed 2026-10-01; all four bundled generators ran on small synthetic data with
statsmodels 0.15.0 / SciPy 1.18.1 / NumPy 2.5.3 / pandas 2.3.3. The pooled t-test
has a native null/power calibration check; small smoke runs of other models verify
software mechanics only, not study-specific Type I error or sample-size adequacy.

- [SciPy ttest_ind](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html): pooled variance is `equal_var=True`; Welch is a different analysis.
- [statsmodels Logit.fit](https://www.statsmodels.org/stable/generated/statsmodels.discrete.discrete_model.Logit.fit.html), [MixedLM.fit](https://www.statsmodels.org/stable/generated/statsmodels.regression.mixed_linear_model.MixedLM.fit.html), and [fit pitfalls](https://www.statsmodels.org/stable/pitfalls.html).
- [NumPy Generator](https://numpy.org/doc/stable/reference/random/generator.html): RNG methods and version compatibility.
- [lifelines statistics](https://lifelines.readthedocs.io/en/latest/lifelines.statistics.html): logrank tests and `sample_size_necessary_under_cph` / `power_under_cph` offer specific proportional-hazards approximations. [CoxPHFitter](https://lifelines.readthedocs.io/en/latest/fitters/regression/CoxPHFitter.html) supports right-censored time/event fitting. These survival extensions are guidance, not a bundled calibrated survival generator; informative censoring and nonproportional hazards require additional modeling.
- [Arnold et al. (2011)](https://doi.org/10.1186/1471-2288-11-94): simulation design and reporting.

````

<a id="resource-41d654a4576ceb0a"></a>

### `scripts/power.py`

<!-- embedded-resource: {"path":"scripts/power.py","encoding":"utf-8","bytes":19966,"sha256":"9124b7c657ccbfe8b41c777bd9e17ae076641939e4ae93b4ba17f2de18284b7d"} -->
````python
"""Unified closed-form power / sample-size interface over statsmodels and scipy.

One function each for the three things people actually want:
  - sample_size(...)  : solve for n given effect size, alpha, power
  - power(...)        : solve for achieved power given n and effect size
  - mde(...)          : solve for the minimum detectable effect given n and power
  - power_curve(...)  : plot power vs. n for planning figures

Every call routes to the right statsmodels solver based on `test=`, so callers
don't need to remember which Power class belongs to which test. All four solver
quantities (effect_size, nobs, alpha, power) obey the identity "fix three, solve
the fourth"; these helpers just expose that cleanly.

Supported tests:
  t_ind          two independent means (Cohen's d)
  t_paired/t_one paired or one-sample mean (Cohen's d)
  anova          one-way ANOVA, k groups (Cohen's f)
  two_proportions  two independent proportions (give prop1, prop2; uses Cohen's h)
  one_proportion   one proportion vs. a reference (give prop1, prop0)
  correlation    Pearson r (give effect_size=r)
  chi2           goodness-of-fit / contingency (Cohen's w; give dof)
  linear_regression  added predictors via Cohen's f^2 (give f2 as effect_size, df_num)

Tested with statsmodels 0.15.0, scipy 1.18.1, numpy 2.5.3, matplotlib 3.11.2.
"""

from __future__ import annotations

import math
from numbers import Integral, Real
import warnings

import numpy as np
from statsmodels.stats.power import (
    FTestAnovaPower,
    GofChisquarePower,
    NormalIndPower,
    TTestIndPower,
    TTestPower,
)
from statsmodels.stats.proportion import proportion_effectsize
from statsmodels.tools.sm_exceptions import ConvergenceWarning


def _finite(value, name):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


def _positive_integer(value, name, minimum=1):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Integral) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return int(value)


def _target(alpha, target):
    if not alpha < _finite(target, "power") < 1:
        raise ValueError("target power must be strictly between alpha and 1")


def _sample_n(test, nobs1, nobs, base):
    if nobs1 is not None and nobs is not None:
        raise ValueError("provide only one of nobs1= or nobs=")
    n = nobs1 if nobs1 is not None else nobs
    if n is None:
        raise ValueError("provide nobs1= (sample 1) or nobs= (total observations/pairs)")
    n = _finite(n, "sample size")
    minimum = 0
    if test in ("t_one", "t_paired"):
        minimum = 1
    elif test == "t_ind":
        minimum = max(1, 1 / base["ratio"])
    elif test == "correlation":
        minimum = 3
    elif test == "anova":
        minimum = base["k_groups"]
    elif test == "linear_regression":
        minimum = base["k_total"] + 1
    if n <= minimum:
        raise ValueError(f"sample size for {test} must be > {minimum:g}")
    return n


# --------------------------------------------------------------------------- #
# internal: build the statsmodels solver and the kwargs for the given test
# --------------------------------------------------------------------------- #
def _resolve(test, effect_size, alpha, alternative, *, solving_effect=False, **kw):
    """Return (solver, base_kwargs, n_key) for a test.

    n_key is the keyword the solver uses for "number of observations" so the
    sample_size/power/mde wrappers can fill in the right argument generically.
    """
    test = test.lower()
    allowed = {
        "t_ind": {"ratio"}, "t_one": set(), "t_paired": set(),
        "anova": {"k_groups"}, "two_proportions": {"prop1", "prop2", "ratio"},
        "one_proportion": {"prop1", "prop0"}, "correlation": set(),
        "chi2": {"dof"}, "linear_regression": {"df_num", "k_total"},
    }
    if test not in allowed:
        raise ValueError(f"unknown test '{test}'")
    if set(kw) - allowed[test]:
        raise ValueError(f"unexpected arguments for {test}: {sorted(set(kw) - allowed[test])}")
    if not 0 < _finite(alpha, "alpha") < 1:
        raise ValueError("alpha must lie strictly between 0 and 1")
    if alternative not in ("two-sided", "larger", "smaller"):
        raise ValueError("alternative must be 'two-sided', 'larger', or 'smaller'")
    if test in ("anova", "chi2", "linear_regression") and alternative != "two-sided":
        raise ValueError(f"{test} is an omnibus upper-tail test; omit alternative")
    if "ratio" in kw and _finite(kw["ratio"], "ratio") <= 0:
        raise ValueError("ratio must be positive for a two-sample test")
    if effect_size is not None:
        effect_size = _finite(effect_size, "effect_size")
        if test in ("anova", "chi2", "linear_regression") and effect_size < 0:
            raise ValueError("f, w, and f-squared effect sizes cannot be negative")
        if test == "correlation" and not -1 < effect_size < 1:
            raise ValueError("correlation must lie strictly between -1 and 1")
        if test in ("one_proportion", "two_proportions") and abs(effect_size) > math.pi:
            raise ValueError("Cohen's h must lie between -pi and pi")
    elif not solving_effect and test not in ("one_proportion", "two_proportions"):
        raise ValueError("provide effect_size=")

    if test == "t_ind":
        solver = TTestIndPower()
        es = effect_size
        base = dict(effect_size=es, alpha=alpha, alternative=alternative,
                    ratio=kw.get("ratio", 1.0))
        return solver, base, "nobs1"

    if test in ("t_paired", "t_one"):
        solver = TTestPower()
        base = dict(effect_size=effect_size, alpha=alpha, alternative=alternative)
        return solver, base, "nobs"

    if test == "anova":
        solver = FTestAnovaPower()
        k = kw.get("k_groups")
        if k is None:
            raise ValueError("anova requires k_groups=")
        k = _positive_integer(k, "k_groups", 2)
        base = dict(effect_size=effect_size, alpha=alpha, k_groups=k)
        return solver, base, "nobs"  # nobs = TOTAL n across all groups

    if test in ("two_proportions", "one_proportion"):
        # convert proportions to Cohen's h, then use the normal approximation
        reference = "prop2" if test == "two_proportions" else "prop0"
        p1, p2 = kw.get("prop1"), kw.get(reference)
        if solving_effect:
            if p1 is not None or p2 is not None:
                raise ValueError("MDE returns Cohen's h; omit proportions, then check baseline feasibility")
            h = None
        elif effect_size is not None:
            if p1 is not None or p2 is not None:
                raise ValueError("provide Cohen's h or proportions, not both")
            h = effect_size
        else:
            if p1 is None or p2 is None:
                raise ValueError(f"{test} requires prop1= and {reference}= (or effect_size=h)")
            if not all(0 <= _finite(p, "proportion") <= 1 for p in (p1, p2)):
                raise ValueError("proportions must lie in [0, 1]")
            h = float(proportion_effectsize(p1, p2))
        solver = NormalIndPower()
        base = dict(effect_size=h, alpha=alpha, alternative=alternative,
                    ratio=kw.get("ratio", 1.0) if test == "two_proportions" else 0.0)
        # ratio=0 is statsmodels' explicit single-sample branch.
        return solver, base, "nobs1"

    if test == "correlation":
        # Power for Pearson r via Fisher z; handled analytically below, but we
        # still route through a solver-shaped object for a uniform interface.
        return "correlation", dict(effect_size=effect_size, alpha=alpha,
                                   alternative=alternative), "nobs"

    if test == "chi2":
        solver = GofChisquarePower()
        dof = kw.get("dof")
        if dof is None:
            raise ValueError("chi2 requires dof= (n_bins-1, or (r-1)(c-1))")
        dof = _positive_integer(dof, "dof")
        base = dict(effect_size=effect_size, alpha=alpha, n_bins=dof + 1)
        return solver, base, "nobs"

    if test == "linear_regression":
        # Explicit total n keeps nuisance predictors in the residual df and
        # in the assumed noncentrality f^2 * n. See _reg_* helpers below.
        df_num = kw.get("df_num")
        if df_num is None:
            raise ValueError("linear_regression requires df_num= (number of tested predictors)")
        df_num = _positive_integer(df_num, "df_num")
        k_total = _positive_integer(kw.get("k_total", df_num), "k_total")
        if df_num > k_total:
            raise ValueError("df_num must not exceed k_total (excluding intercept)")
        return "regression", dict(effect_size=effect_size, alpha=alpha,
                                  df_num=df_num, k_total=k_total), "nobs"

    raise ValueError(f"unknown test '{test}'")


# --------------------------------------------------------------------------- #
# correlation power (Fisher z transform) -- normal approximation
# --------------------------------------------------------------------------- #
def _corr_power(r, n, alpha, alternative):
    from scipy import stats
    z = math.atanh(r)
    se = 1.0 / math.sqrt(n - 3)
    if alternative == "two-sided":
        zc = stats.norm.ppf(1 - alpha / 2)
        return float(stats.norm.cdf(z / se - zc) + stats.norm.cdf(-z / se - zc))
    else:
        zc = stats.norm.ppf(1 - alpha)
        direction = 1 if alternative == "larger" else -1
        return float(stats.norm.cdf(direction * z / se - zc))


def _corr_sample_size(r, alpha, power, alternative):
    # Invert the same Fisher-z approximation as power(), including both tails.
    # Solve for n-3, then shift; NormalIndPower(ddof=3)'s default n search
    # starts outside its domain and can return a spurious n near 3.
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        n = float(3 + NormalIndPower().solve_power(
            effect_size=math.atanh(r), alpha=alpha, power=power,
            ratio=0, alternative=alternative))
    if (not math.isfinite(n) or n <= 3 or
            not math.isclose(_corr_power(r, n, alpha, alternative), power, abs_tol=1e-5)):
        raise RuntimeError("correlation sample-size solution failed the power round-trip check")
    return n


# --------------------------------------------------------------------------- #
# multiple-regression power via the noncentral F (Cohen's f^2)
# --------------------------------------------------------------------------- #
def _reg_power(f2, n, df_num, k_total, alpha):
    """Power of the F-test for df_num tested predictors in a model with k_total
    total predictors, total sample size n. Noncentrality lambda = f^2 * n."""
    from scipy import stats
    df_denom = n - k_total - 1
    if df_denom <= 0:
        raise ValueError("regression requires positive residual degrees of freedom")
    ncp = f2 * n
    crit = stats.f.ppf(1 - alpha, df_num, df_denom)
    # SciPy 1.18.1 ncf.sf(..., nc=0) returns a negative result; use central F.
    if ncp == 0:
        return float(stats.f.sf(crit, df_num, df_denom))
    result = float(1 - stats.ncf.cdf(crit, df_num, df_denom, ncp))
    if not math.isfinite(result) or not 0 <= result <= 1:
        raise RuntimeError("regression power calculation returned a nonfinite or out-of-range value")
    return result


def _reg_sample_size(f2, df_num, k_total, alpha, power):
    lo, hi = k_total + 2, 1_000_000
    if lo > hi or _reg_power(f2, hi, df_num, k_total, alpha) < power:
        raise RuntimeError("sample size did not converge below 1e6")
    while lo < hi:
        mid = (lo + hi) // 2
        if _reg_power(f2, mid, df_num, k_total, alpha) >= power:
            hi = mid
        else:
            lo = mid + 1
    return lo


def _reg_mde(n, df_num, k_total, alpha, power):
    """Smallest detectable f^2 at fixed n, with a checked upper bracket."""
    from scipy.optimize import brentq
    hi = 1.0
    while _reg_power(hi, n, df_num, k_total, alpha) < power:
        hi *= 2
        if hi > 1e6:
            raise RuntimeError("MDE did not converge below f-squared=1e6")
    return brentq(lambda f2: _reg_power(f2, n, df_num, k_total, alpha) - power, 0, hi)


# --------------------------------------------------------------------------- #
# public API
# --------------------------------------------------------------------------- #
def sample_size(test, effect_size=None, alpha=0.05, power=0.80,
                alternative="two-sided", round_up=True, **kw):
    """Solve for required sample size.

    For two-sample tests returns n1; n2 = ratio * n1 before integer allocation.
    ANOVA returns balanced TOTAL n (rounded to a multiple of k_groups).
    For paired tests n counts pairs; for other tests n counts observations.
    Regression always searches integer n, even when round_up=False.
    """
    solver, base, n_key = _resolve(test, effect_size, alpha, alternative, **kw)
    _target(alpha, power)
    es = base["effect_size"]
    if es == 0 or (alternative == "larger" and es < 0) or (alternative == "smaller" and es > 0):
        raise ValueError("a nonzero effect in the tested direction is required for target power > alpha")

    if solver == "correlation":
        n = _corr_sample_size(effect_size, alpha, power, alternative)
        return math.ceil(n) if round_up else n

    if solver == "regression":
        return _reg_sample_size(base["effect_size"], base["df_num"],
                                base["k_total"], alpha, power)

    base["power"] = power
    base[n_key] = None
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        n = float(solver.solve_power(**base))
    if not math.isfinite(n) or n <= 0:
        raise RuntimeError("sample-size solver did not return a finite positive value")
    _sample_n(test.lower(), n, None, base)
    check = dict(base, **{n_key: n})
    check.pop("power")
    if not math.isclose(float(solver.power(**check)), power, abs_tol=1e-5):
        raise RuntimeError("sample-size solution failed the power round-trip check")
    if round_up:
        multiple = base["k_groups"] if test.lower() == "anova" else 1
        n = multiple * math.ceil(n / multiple)
    return n


def power(test, effect_size=None, nobs1=None, nobs=None, alpha=0.05,
          alternative="two-sided", **kw):
    """Solve for achieved power given the sample size.

    Pass nobs1 for per-group tests (t_ind, two_proportions), nobs for total-n tests.
    """
    solver, base, n_key = _resolve(test, effect_size, alpha, alternative, **kw)

    n = _sample_n(test.lower(), nobs1, nobs, base)

    if solver == "correlation":
        return _corr_power(effect_size, n, alpha, alternative)

    if solver == "regression":
        return _reg_power(base["effect_size"], n, base["df_num"],
                          base["k_total"], alpha)

    base[n_key] = n
    result = float(solver.power(**base))
    if not math.isfinite(result) or not 0 <= result <= 1:
        raise RuntimeError("power calculation returned a nonfinite or out-of-range value")
    return result


def mde(test, nobs1=None, nobs=None, alpha=0.05, power=0.80,
        alternative="two-sided", **kw):
    """Solve for the minimum detectable effect (standardized) at a fixed n.

    Returns the effect size in the test's native units (d, f, h, w, r, ...).
    A 'smaller' directional MDE is negative; two-sided returns magnitude.
    Proportions return Cohen's h without needing prop1/prop2/prop0.
    """
    solver, base, n_key = _resolve(test, None, alpha, alternative, solving_effect=True, **kw)
    _target(alpha, power)

    n = _sample_n(test.lower(), nobs1, nobs, base)
    sign = -1 if alternative == "smaller" else 1

    if solver == "correlation":
        with warnings.catch_warnings():
            warnings.simplefilter("error", ConvergenceWarning)
            z = NormalIndPower().solve_power(nobs1=n - 3, power=power, alpha=alpha,
                        ratio=0, alternative="larger" if sign < 0 else alternative)
        r = float(math.tanh(z))
        if not math.isfinite(r) or not 0 <= r < 1:
            raise RuntimeError("MDE is nonfinite or too close to |r|=1 to represent numerically")
        if not math.isclose(_corr_power(sign * r, n, alpha, alternative), power, abs_tol=1e-5):
            raise RuntimeError("correlation MDE solution failed the power round-trip check")
        return sign * r

    if solver == "regression":
        return _reg_mde(n, base["df_num"], base["k_total"], alpha, power)

    base["power"] = power
    base["effect_size"] = None
    base[n_key] = n
    if sign < 0:
        base["alternative"] = "larger"
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        effect = float(solver.solve_power(**base))
    if not math.isfinite(effect) or effect < 0:
        raise RuntimeError("MDE solver did not return a finite nonnegative magnitude")
    if test.lower() in ("one_proportion", "two_proportions") and effect > math.pi:
        raise ValueError("requested power requires an impossible Cohen's h > pi")
    check = dict(base, effect_size=effect)
    check.pop("power")
    if not math.isclose(float(solver.power(**check)), power, abs_tol=1e-5):
        raise RuntimeError("MDE solution failed the power round-trip check")
    return sign * effect


def power_curve(test, effect_size=None, n_range=None, alpha=0.05, power_target=0.80,
                alternative="two-sided", save=None, show=False, **kw):
    """Plot power vs. sample size. Returns (n_array, power_array).

    n_range iterates sample-1 n for two-sample tests, pairs for paired tests,
    observations otherwise (ANOVA: balanced total n).
    """
    import matplotlib.pyplot as plt

    test = test.lower()
    if n_range is None:
        n_range = range(5, 205, 5)
    ns = np.array(list(n_range), dtype=float)

    pwr = []
    for n in ns:
        if test in ("t_ind", "two_proportions"):
            pwr.append(power(test, effect_size=effect_size, nobs1=n, alpha=alpha,
                             alternative=alternative, **kw))
        else:
            pwr.append(power(test, effect_size=effect_size, nobs=n, alpha=alpha,
                             alternative=alternative, **kw))
    pwr = np.array(pwr)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(ns, pwr, lw=2)
    ax.axhline(power_target, ls="--", color="crimson", lw=1,
               label=f"target power = {power_target:g}")
    unit = " (sample 1)" if test in ("t_ind", "two_proportions") else " (total)"
    if test == "t_paired":
        unit = " (pairs)"
    ax.set_xlabel("Sample size" + unit)
    ax.set_ylabel("Power (1 - β)")
    ax.set_ylim(0, 1.02)
    es_label = effect_size if effect_size is not None else ""
    ax.set_title(f"Power curve: {test} (effect = {es_label}, α = {alpha:g})")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()

    if save:
        fig.savefig(save, dpi=150)
    if show:
        plt.show()
    plt.close(fig)
    return ns, pwr


if __name__ == "__main__":
    # quick smoke test of the main paths
    print("t_ind  d=0.5, 80% power -> n/group =",
          sample_size("t_ind", effect_size=0.5, power=0.80))
    print("anova  f=0.25, k=4, 80% -> total n =",
          sample_size("anova", effect_size=0.25, k_groups=4, power=0.80))
    print("2 props 0.40 vs 0.55, 80% -> n/group =",
          sample_size("two_proportions", prop1=0.40, prop2=0.55, power=0.80))
    print("correlation r=0.30, 80% -> n =",
          sample_size("correlation", effect_size=0.30, power=0.80))
    print("MDE for t_ind at n=30/group, 80% power -> d =",
          round(mde("t_ind", nobs1=30, power=0.80), 3))
    print("power for t_ind d=0.5 at n=64/group ->",
          round(power("t_ind", effect_size=0.5, nobs1=64), 3))

````

<a id="resource-79e591292feea780"></a>

### `scripts/simulate_power.py`

<!-- embedded-resource: {"path":"scripts/simulate_power.py","encoding":"utf-8","bytes":13193,"sha256":"bfbe75908ca071528b7b02aa1ed53949a7291f928f30634abe29b3ce23c564f4"} -->
````python
"""Monte Carlo power when analytical assumptions do not match the design.

Simulation can represent features omitted by simple analytical approximations
for logistic/Poisson regression, mixed models, clustering, survival, mediation,
or interactions:

    1. simulate a dataset under the assumed truth
    2. analyze it with the EXACT test/model you will use on real data
    3. repeat many times; power = fraction of replicates that reach significance

This module provides the harness (`simulate_power`, `find_sample_size`) plus four
worked, runnable examples. Copy an example and swap in your own data-generating
process and analysis -- that is the intended workflow.

Requires: numpy, scipy, pandas, statsmodels. Survival extensions can use lifelines.
"""

from __future__ import annotations

import math
from numbers import Integral
from dataclasses import dataclass, field
import warnings

import numpy as np


@dataclass
class PowerEstimate:
    power: float
    n_sims: int
    n: int
    ci_low: float
    ci_high: float
    n_failures: int = 0
    failure_reasons: dict[str, int] = field(default_factory=dict)
    n_warned: int = 0
    warning_counts: dict[str, int] = field(default_factory=dict)

    def __str__(self):
        return (f"n={self.n}: power={self.power:.3f} "
                f"(95% MC CI {self.ci_low:.3f}-{self.ci_high:.3f}, {self.n_sims} sims; "
                f"{self.n_failures} failed, {self.n_warned} warned)")


class SimulationFitError(RuntimeError):
    """An anticipated fitting failure, counted separately and as non-rejection."""


def _fit_decision(fit, coefficient, alpha):
    """Require convergence and a finite p-value from a statsmodels fit."""
    from statsmodels.tools.sm_exceptions import (
        HessianInversionWarning, PerfectSeparationError, PerfectSeparationWarning,
    )
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", PerfectSeparationWarning)
            warnings.simplefilter("error", HessianInversionWarning)
            result = fit()
    except (np.linalg.LinAlgError, PerfectSeparationError, PerfectSeparationWarning,
            HessianInversionWarning, FloatingPointError) as exc:
        raise SimulationFitError(type(exc).__name__) from exc
    converged = (result.converged if hasattr(result, "converged")
                 else result.mle_retvals.get("converged", False))
    if not converged:
        raise SimulationFitError("nonconvergence")
    pvalue = result.pvalues[coefficient]
    if not np.isfinite(pvalue) or not 0 <= pvalue <= 1:
        raise SimulationFitError("invalid p-value")
    return bool(pvalue < alpha)


def _check_example(alpha, **positive):
    if not np.isfinite(alpha) or not 0 < alpha < 1:
        raise ValueError("alpha must lie strictly between 0 and 1")
    for name, value in positive.items():
        if not np.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive")


def _wilson_ci(k, n, z=1.96):
    """Wilson interval for a simulated rate conditional on fixed assumptions."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def simulate_power(gen_and_test, n, n_sims=2000, alpha=0.05, seed=0):
    """Estimate power at sample size `n`.

    gen_and_test(n, rng) -> bool : build a dataset of size n under the assumed
        effect, run the planned analysis, and return True iff it is significant.
        It receives a numpy Generator `rng` so results are reproducible and each
        replicate consumes fresh pseudorandom draws. Alpha must be used inside
        the callback; the harness alpha argument is validated but not forwarded.
        Raise SimulationFitError for an expected fit failure: it counts as a
        non-rejection in the full denominator and is reported separately.
        Other exceptions propagate so programming errors are not hidden.

    Returns a PowerEstimate including a Wilson confidence interval, so you can
    tell whether 0.81 vs 0.79 is real or just simulation noise.
    """
    if any(isinstance(value, bool) or not isinstance(value, Integral) or value < 1
           for value in (n, n_sims)):
        raise ValueError("n and n_sims must be positive integers")
    if not 0 < alpha < 1:
        raise ValueError("alpha must lie strictly between 0 and 1")
    rng = np.random.default_rng(seed)
    hits = 0
    failures = {}
    warning_counts = {}
    n_warned = 0
    for _ in range(n_sims):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                rejected = gen_and_test(n, rng)
            except SimulationFitError as exc:
                reason = str(exc) or "unspecified fit failure"
                failures[reason] = failures.get(reason, 0) + 1
                rejected = False
        if caught:
            n_warned += 1
        for warning in caught:
            name = warning.category.__name__
            warning_counts[name] = warning_counts.get(name, 0) + 1
        if not isinstance(rejected, (bool, np.bool_)):
            raise TypeError("gen_and_test must return a boolean rejection decision, not a p-value")
        if rejected:
            hits += 1
    lo, hi = _wilson_ci(hits, n_sims)
    return PowerEstimate(power=hits / n_sims, n_sims=n_sims, n=n,
                         ci_low=lo, ci_high=hi, n_failures=sum(failures.values()),
                         failure_reasons=failures, n_warned=n_warned,
                         warning_counts=warning_counts)


def find_sample_size(gen_and_test, target_power=0.80, n_sims=2000, alpha=0.05,
                     lo=10, hi=2000, seed=0, verbose=True):
    """Candidate n reaching estimated target power, via noisy bisection over n.

    Requires a design whose power increases with n; discrete designs, rounding,
    and fit failures can violate this. A fixed seed makes the search reproducible
    but not monotone or noise-free. Validate the candidate and neighboring n with
    more replicates and a fresh seed. Returns (n, PowerEstimate); the reported CI
    at an adaptively selected n is not a selection-adjusted assurance interval.
    """
    if any(isinstance(value, bool) or not isinstance(value, Integral)
           for value in (lo, hi)) or not 1 <= lo <= hi <= 1_000_000:
        raise ValueError("bounds must be integers with 1 <= lo <= hi <= 1000000")
    if not 0 < target_power <= 1:
        raise ValueError("target_power must lie in (0, 1]")
    # expand hi until it clears target (guards against too-small upper bound)
    while True:
        est_hi = simulate_power(gen_and_test, hi, n_sims, alpha, seed)
        if est_hi.power >= target_power:
            break
        if hi >= 1_000_000:
            raise ValueError("target power not reached by the sample-size cap of 1000000")
        lo, hi = hi, min(hi * 2, 1_000_000)

    best = est_hi
    while lo < hi:
        mid = (lo + hi) // 2
        est = simulate_power(gen_and_test, mid, n_sims, alpha, seed)
        if verbose:
            print(est)
        if est.power >= target_power:
            hi, best = mid, est
        else:
            lo = mid + 1
    return hi, best


# ========================================================================== #
# Worked examples -- run this file directly to see them.
# Each is a `gen_and_test(n, rng)` you can adapt.
# ========================================================================== #

def example_two_group_difference(effect=0.5, sd=1.0, alpha=0.05):
    """Two-group difference in means (sanity check vs. the closed-form t-test)."""
    from scipy import stats
    _check_example(alpha, sd=sd)
    if not np.isfinite(effect):
        raise ValueError("effect must be finite")

    def gen_and_test(n, rng):  # n per group
        if n < 2:
            raise ValueError("two-group t-test needs at least two observations per group")
        a = rng.normal(0.0, sd, n)
        b = rng.normal(effect, sd, n)
        _, p = stats.ttest_ind(a, b, equal_var=True, alternative="two-sided")
        return p < alpha

    return gen_and_test


def example_logistic_regression(beta=0.8, base_rate=0.2, x_sd=1.0, alpha=0.05):
    """Power for a single coefficient in logistic regression.

    beta is the log-odds change per one raw unit of x (SD is x_sd).
    base_rate is P(y=1 | x=0), not the marginal event rate.
    """
    import statsmodels.api as sm
    from scipy.special import expit

    _check_example(alpha, x_sd=x_sd)
    if not np.isfinite(beta) or not np.isfinite(base_rate) or not 0 < base_rate < 1:
        raise ValueError("beta must be finite and base_rate must lie in (0, 1)")

    intercept = math.log(base_rate / (1 - base_rate))

    def gen_and_test(n, rng):
        if n < 3:
            raise ValueError("logistic example requires at least three observations")
        x = rng.normal(0, x_sd, n)
        logit = intercept + beta * x
        p = expit(logit)
        y = rng.binomial(1, p)
        X = sm.add_constant(x)
        return _fit_decision(lambda: sm.Logit(y, X).fit(disp=0), 1, alpha)

    return gen_and_test


def example_cluster_randomized(effect=0.3, icc=0.05, cluster_size=20,
                               resid_sd=1.0, alpha=0.05):
    """Cluster-randomized trial: clusters (not individuals) are randomized.

    Ignoring the clustering (analyzing individuals as independent) would badly
    overstate power -- that is pseudoreplication. Here `n` is the number of
    clusters PER ARM; the analysis is a mixed model with a random cluster intercept.
    """
    import statsmodels.formula.api as smf
    import pandas as pd
    _check_example(alpha, resid_sd=resid_sd)
    if not np.isfinite(effect) or not np.isfinite(icc) or not 0 <= icc < 1:
        raise ValueError("effect must be finite and icc must lie in [0, 1)")
    if isinstance(cluster_size, bool) or not isinstance(cluster_size, Integral) or cluster_size < 2:
        raise ValueError("cluster_size must be an integer >= 2")

    # split total variance into between-cluster (tau^2) and residual by the ICC
    tau = math.sqrt(icc * resid_sd**2 / (1 - icc)) if icc > 0 else 0.0

    def gen_and_test(n, rng):  # n clusters per arm
        if n < 2:
            raise ValueError("cluster example requires at least two clusters per arm")
        rows = []
        cid = 0
        for arm in (0, 1):
            for _ in range(n):
                u = rng.normal(0, tau)  # cluster random effect
                for _ in range(cluster_size):
                    y = effect * arm + u + rng.normal(0, resid_sd)
                    rows.append((y, arm, cid))
                cid += 1
        df = pd.DataFrame(rows, columns=["y", "arm", "cluster"])
        return _fit_decision(
            lambda: smf.mixedlm("y ~ arm", df, groups=df["cluster"]).fit(reml=True),
            "arm", alpha)

    return gen_and_test


def example_linear_mixed_repeated(effect=0.4, n_timepoints=3, subj_sd=0.7,
                                  resid_sd=1.0, alpha=0.05):
    """Repeated-measures: a linear time trend within subjects, random intercepts.

    `n` is the number of subjects; each is measured at n_timepoints occasions.
    `effect` is the slope per time unit. Tests whether the time slope != 0.
    """
    import statsmodels.formula.api as smf
    import pandas as pd
    _check_example(alpha, resid_sd=resid_sd)
    if not np.isfinite(effect) or not np.isfinite(subj_sd) or subj_sd < 0:
        raise ValueError("effect must be finite and subj_sd finite and nonnegative")
    if isinstance(n_timepoints, bool) or not isinstance(n_timepoints, Integral) or n_timepoints < 2:
        raise ValueError("n_timepoints must be an integer >= 2")

    def gen_and_test(n, rng):  # n subjects
        if n < 2:
            raise ValueError("repeated-measures example requires at least two subjects")
        rows = []
        for s in range(n):
            b0 = rng.normal(0, subj_sd)
            for t in range(n_timepoints):
                y = b0 + effect * t + rng.normal(0, resid_sd)
                rows.append((y, t, s))
        df = pd.DataFrame(rows, columns=["y", "time", "subj"])
        return _fit_decision(
            lambda: smf.mixedlm("y ~ time", df, groups=df["subj"]).fit(reml=True),
            "time", alpha)

    return gen_and_test


if __name__ == "__main__":
    print("== two-group difference (compare to closed-form t-test n/group=64) ==")
    g = example_two_group_difference(effect=0.5)
    print(simulate_power(g, n=64, n_sims=2000))

    print("\n== logistic regression, beta=0.8 ==")
    g = example_logistic_regression(beta=0.8, base_rate=0.2)
    print(simulate_power(g, n=150, n_sims=1000))

    print("\n== search: subjects needed for repeated-measures slope=0.4 ==")
    g = example_linear_mixed_repeated(effect=0.4, n_timepoints=3)
    n, est = find_sample_size(g, target_power=0.80, n_sims=500, lo=10, hi=60,
                              verbose=False)
    print(f"-> candidate n={n} subjects; confirm with fresh simulations ({est})")

````
