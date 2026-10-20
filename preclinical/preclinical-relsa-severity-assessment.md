---
name: preclinical-relsa-severity-assessment
description: "Supports multivariate severity assessment and exploratory endpoint-time score forecasting for laboratory animal studies using the RELSA (RELative Severity Assessment) score and ARIMA-based foRcast forecasting. Use when combining welfare readouts — body weight or weight loss, body temperature, clinical or nesting scores, biomarkers, activity, heart rate, burrowing, wheel running — into one severity score per animal per day, when asking which animals are at risk of reaching a humane endpoint at a specified future observation time, when defining attention/danger zones or thresholds on a severity scale by kernel density estimation, or when reporting severity for a 3Rs, refinement, animal-welfare, or EU Directive 2010/63/EU severity-assessment context. Covers directionality (\"turned\" variables), baseline normalization, reference sets, RELSA weights, ARIMA prediction intervals, and RMSE/PICP/MPIW evaluation."
relations: "data-science-scientific-visualization, data-science-statistical-analysis, data-science-statsmodels, machine-learning-timesfm-forecasting, regulatory-iso-standards-readiness, research-experimental-design, research-statistical-power"
metadata:
  category: "preclinical"
  display-name: "RELSA severity assessment and exploratory score forecasting"
  source-file: "preclinical/preclinical-relsa-severity-assessment.md"
  updated: "2026-10-20"
  color: "#7C3AED"
  vibe: "Supports multivariate severity assessment and exploratory endpoint-time score forecasting for laboratory animal studies using the RELSA (RELative Severity Assessment) score and ARIMA-based foRcast forecasting."
---

# RELSA severity assessment and exploratory score forecasting

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize preclinical-relsa-severity-assessment --output /tmp/preclinical-relsa-severity-assessment-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

This skill computes reference-relative multivariate scores and exploratory ARIMA forecasts.
It targets the equations and printed example of [RELSA 0.0.1.9000](https://github.com/mytalbot/RELSA)
(commit `e68e8451e8719ccc3600179f55900cd7254ede9d`, current upstream at review), plus the
published [foRcast methodology](https://doi.org/10.3389/fphys.2026.1869563).
The Python forecast helper is an independent nonseasonal approximation, not an exact R port.

RELSA is the RMS of directional deviations divided by each variable's reference maximum
**deviation**. Zero means no measured worsening in those directions; it does not establish
normal welfare. One is a reference scale unit, not a universal endpoint or an upper bound.
Different variables may attain their reference extrema in different animals or at different
times, so the reference cohort need not contain a score of exactly one.

Forecasts estimate a **score at a specified time**, not time-to-endpoint or probability of death.
Keep the approved study's observation schedule and humane endpoint criteria separate from
these exploratory outputs. See [Boundaries](#boundaries-state-these-when-you-report).

## When to use this skill

- Combining weight loss, temperature, clinical scoring, biomarkers, or telemetry into a single
  per-animal severity score
- Asking which animals in a cohort are at risk of reaching a humane endpoint, or predicting
  the severity score at a coming time point
- Comparing severity between treatment groups, interventions, or animal models on a common
  relative scale
- Defining thresholds or zones on a severity scale from the data
- Writing the severity-assessment section of an animal welfare report, a 3Rs/refinement
  analysis, or an application under EU Directive 2010/63/EU

For general forecasting of a time series that is not a severity score, use
**timesfm-forecasting** or **statsmodels**. For study design and sample size, use
**experimental-design** and **statistical-power**.

## Installation

```bash
uv venv --python 3.13 .venv-relsa
uv pip install --python .venv-relsa/bin/python numpy==2.5.3 pandas==3.0.6 scipy==1.18.1 statsmodels==0.15.0 matplotlib==3.11.2
source .venv-relsa/bin/activate
```

Run the examples from this skill directory. `relsa_score.py` needs numpy/pandas;
`kde_thresholds.py` additionally needs scipy; statsmodels is required
for forecasting and matplotlib only for figures.

## Data format

One row per animal per time point, in a CSV:

| id | treatment | condition | day | temp | weight | score | il6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M01 | treated | endpoint | -1 | 37.15 | 25.17 | 0 | 35.1 |
| M01 | treated | endpoint | 0 | 37.26 | 25.25 | 0 | 39.5 |
| M01 | treated | endpoint | 1 | 35.83 | 23.12 | 4 | 162.0 |

- `id` and a time column (`day`, `time`, `hour`, …) are required; `treatment` and `condition`
  are optional labels used for grouping and for selecting the reference set.
- Time must be finite, with one consistent unit and origin across cohorts. Forecast training and
  target times must align with the chosen regular grid; disable interpolation only on regular observations. The RELSA
  convention codes the baseline time point as `-1`.
- **One row per animal per time point.** Average hourly telemetry to one value per interval
  first (the published models average heart rate, HRV, and temperature, and sum activity).
- Preserve lexical animal IDs (including leading zeros). Duplicate IDs/times, nonnumeric
  measurements and infinities are rejected. Leave missing measurements empty. They are dropped from the score, never imputed — a
  missing value treated as "no deviation" biases severity downward.

`assets/example_cohort.csv` is a small synthetic cohort (6 mice, 9 days, temperature, body
weight, an 0–8 clinical score, and an IL-6-like biomarker) used by every command below, so
each one is runnable as written.

## The four decisions that determine the result

Make these explicitly and write them into the methods. Nothing else about the procedure
matters as much.

**1. Directionality — which variables rise under worsening?** Falling is the default (body
weight, activity, food intake, burrowing, wheel running). Variables that *rise* must be
declared as `--turned`: clinical scores, inflammatory biomarkers, fever, tachycardia. Get
this wrong and the variable contributes nothing at all, silently, because deviations in the
"wrong" direction are floored at zero. Body temperature is model-dependent — it *falls* in
sepsis and endotoxaemia, *rises* in fever models. Nothing in the data can settle this for you:
in the published sepsis model activity legitimately swings further above baseline than below,
so only a variable that *never once* moves the declared way is detectable, and
`build_reference()` warns about exactly that case.

**2. The reference set — relative to what?** RELSA scores mean nothing without it. Choose a scientifically characterized reference and document its burden; the 2026
forecasting study uses the group assumed to carry the greatest burden in each model. A mild reference can push new scores
above 1; too severe compresses everything toward 0. Save it with `--save-reference` and reuse
it with `--load-reference` so later cohorts stay on the same scale. New CLI reference files
also store and reuse normalization, ordinal mappings, baseline selection and rounding; conflicting
options are rejected. Legacy references lack that contract and require the original options.

**3. Scores with a zero baseline.** A clinical score of 0 in a healthy animal cannot be
ratio-normalized — `0/0` is undefined. Use `--score-scale score=8` to map the score's scale
instead (healthy → 100%, worst possible → 200%), which also marks it as turned. This assumes meaningful numeric spacing between ordinal categories. An affine rescaling
applied identically to reference and target cancels in the weight ratio before rounding; the
category encoding, healthy anchor and reference cohort still matter. State those choices. The alternative is to keep the score out of RELSA and use it as an
independent endpoint criterion.

**4. Which variables are measured throughout.** Because the score averages over whichever
variables are available, a variable that appears or disappears mid-trajectory moves the score
by itself. An intermittent measure joining only at the endpoint can lower or raise the composite
without any change in the other observed measures.
`relsa_scores()` warns when composition changes; score the variables present throughout.

## Workflow

### Step 1 — compute RELSA scores

```bash
python scripts/relsa_score.py assets/example_cohort.csv \
    --variables weight,temp,score,il6 \
    --normalize weight,temp,il6 \
    --turned il6 \
    --score-scale score=8 \
    --baseline-time -1 \
    --reference-group condition=endpoint \
    --save-reference reference.json \
    --out relsa_scores.csv
```

The reference model is echoed so the scale is auditable:

```
reference model: assets/example_cohort.csv [condition=endpoint]
  animals=2  rows=18  baseline_time=-1.0
  variable      turned   max reached   max delta
  weight            no         82.40       17.60
  temp              no         92.79        7.21
  score            yes        187.50       87.50
  il6              yes        797.72      697.72
```

`relsa_scores.csv` holds each variable's weight alongside the score, which is what makes a
score explainable — here M01 deteriorating to its endpoint, M03 peaking on day 3 and
recovering:

```
 id  time  weight  temp  score  il6  n_vars  relsa
M01     1    0.46  0.49   0.57 0.52       4   0.51
M01     3    0.84  0.76   1.00 0.89       4   0.88
M01     5    1.00  1.00   1.00 1.00       4   1.00
M03     3    0.56  0.44   0.57 0.54       4   0.53
M03     5    0.35  0.26   0.43 0.32       4   0.35
M03     7    0.12  0.06   0.14 0.11       4   0.11
```

A weight of 1.00 means that variable hit the reference maximum; `n_vars` is how many
variables entered the score at that time point.

Same thing from Python, when you need the objects:

```python
import sys; sys.path.insert(0, "scripts")
from _common import read_relsa_table, score_to_percent
from relsa_score import prepare, build_reference, relsa_scores

frame = read_relsa_table("assets/example_cohort.csv")
frame["score"] = score_to_percent(frame["score"], max_score=8)   # 0-8 clinical score
VARS, TURNED = ["weight", "temp", "score", "il6"], ["score", "il6"]

prepared  = prepare(frame, normalize=["weight", "temp", "il6"], baseline_time=-1)
reference = build_reference(prepared[prepared.condition == "endpoint"],
                           variables=VARS, turned=TURNED, baseline_time=-1,
                           label="endpoint-reaching animals")
scores    = relsa_scores(prepared, reference)
```

### Step 2 — forecast a score at a known evaluation time

For retrospective evaluation, use recorded endpoint times and train only on earlier
observations. This synthetic example predicts scores at designated times; it does not
validate humane endpoint detection:

```bash
python scripts/forecast_relsa.py relsa_scores.csv \
    --animals M01,M02 --endpoints M01=5 --endpoints M02=6 \
    --group-col condition --plot-dir figs \
    --out forecasts.csv --summary-out forecast_metrics.csv
```

The CSV includes the selected order, point forecast and bounds. Numerical values can change
with the fitted model and library release. Report RMSE, PICP and MPIW together, including
counts and forecast failures. High coverage with wide intervals can be uninformative.

For prospective evaluation, freeze the RELSA reference set and any KDE thresholds using a separate development cohort before forecasting held-out animals. Do not estimate normalization maxima or thresholds from their future endpoint observations. Label analyses that reuse endpoint data to define the scale as retrospective; use an animal-level split so repeated observations from one animal do not cross evaluation partitions.

For rolling retrospective evaluation, forecast each next observed time using only its history:

```bash
python scripts/forecast_relsa.py relsa_scores.csv --mode rolling --animals M03
```

Interpolation defaults to 0.1 **input time units** for published-method exploration. It creates
no independent information, changes autocorrelation and can narrow intervals without valid
calibration. Use `--interpolate-step 0` for regular observed data and compare interpolation
sensitivity on held-out animals. Off-grid targets and irregular uninterpolated observations
are rejected rather than silently relabeled. Unconverged fits are not selected. Bounds are
Gaussian model intervals clipped at zero, conditional on fitted parameters and the frozen
scale; they exclude reference, preprocessing and model-selection uncertainty.

ARIMA represents linear dependence after differencing; it does not anticipate abrupt
unobserved deterioration. Inspect both interval width and upper bound alongside observed
welfare signs and approved criteria. No bound is an automatic intervention rule.

### Step 3 — put the score in context with severity zones

```bash
python scripts/kde_thresholds.py relsa_scores.csv \
    --group treatment=treated --n-thresholds 2 --plot zones.png --json zones.json
```

```
KDE on 33 RELSA scores  (bandwidth = 0.1502)
  candidate thresholds (density minima): 0.703
  density modes: 0.264, 0.866
  normal    [0.000, 0.703)  n=25 (75.8%)
  danger    >= 0.703  n=8 (24.2%)
```

The example deliberately filters to treated animals; choose the target population explicitly.
Thresholds are the *minima* of the score density — the sparse valleys between clusters of
scores. A development population may include endpoint animals, survivors and shams, but sampling
frequency, follow-up duration and their proportions change the density. Freeze that choice
before evaluation; do not pool incompatible reference frames.

**Check bandwidth and sampling sensitivity.** See `references/thresholds-and-zones.md`.
An empty threshold list is legitimate. Minima are properties of the sampled score density;
zone names do not establish welfare states. The thin-zone filter is this implementation's
heuristic, not a published validated threshold rule.

## Boundaries: state these when you report

- RELSA and forecasts support assessment; observed distress and approved humane endpoint
  criteria take precedence. No low score authorizes delaying care or extending a procedure.
- KDE zones are not EU severity categories. The [Commission severity framework](https://environment.ec.europa.eu/topics/chemicals/animals-science_en)
  distinguishes prospective classification, monitoring and actual experienced severity;
  there is no official RELSA-to-category conversion.
- Comparisons require the same frozen reference, variable panel, encoding, baseline and
  measurement methods. The original paper explored cross-model comparisons in a common
  frame; independently scaled models cannot be ranked by their raw RELSA numbers.
- The 2026 paper evaluates 13 endpoint-time forecasts. Its reported 96% PICP is consistent
  with averaging seven model rows (six 100%, one 75%), not pooled animal coverage:
  12/13 is 92.3%. Its 1.69 MPIW is likewise a model-row mean; this helper pools predictions.
- False negatives and false positives can both matter. Predefine monitoring responses with
  the study's responsible personnel; do not turn a candidate KDE minimum into an endpoint.

## Reporting checklist

A severity analysis is reproducible only if all of this is stated:

1. Outcome measures, their units, and their **directionality** (which were turned, and why).
2. The **baseline** time point or window, and which variables were normalized.
3. Any **score mapping** applied to ordinal variables, with its scale.
4. The **reference set**: which animals, which group, how many, and why they are assumed to
   carry the greatest burden.
5. Humane endpoint criteria actually applied in the study, separately from the RELSA score.
6. For forecasts: interpolation step, the selected ARIMA order per animal, and RMSE, PICP,
   *and* MPIW.
7. For thresholds: the bandwidth, the number of scores, and a bandwidth sensitivity sweep.
8. Software versions, and the statement that thresholds are model-specific and not regulatory
   gradings.

## Common pitfalls

1. **Wrong directionality** — a rising variable not listed in `--turned` contributes exactly
   zero, silently, and no warning is possible unless it never once falls. Check the reference
   model table yourself: `max reached` should be below 100 for a falling variable and above 100
   for a turned one, and `max delta` should be a plausible size for that measure.
2. **Confusing percent encodings** — 90% of baseline, -10% change and 10% loss differ.
   RELSA needs baseline 100: convert change with `100 + change`, loss with `100 - loss`.
   Re-normalizing baseline-100 values is redundant; using a zero-centered change as baseline is invalid.
3. **A zero baseline** — a clinical score of 0 makes the ratio undefined; the variable becomes
   all-NaN with a warning. Use `--score-scale`.
4. **A reference set that does not express the burden** — a variable that never deviates in it
   raises an error rather than dividing by zero, and one that barely deviates inflates every
   score. Reference extrema are sensitive to outliers and measurement errors.
5. **Changing variable composition along a trajectory** — see decision 4 above.
6. **Reading MPIW as a good thing** — a wide interval raises PICP while destroying the
   forecast's usefulness.
7. **Reporting a KDE threshold without its bandwidth** — thresholds can appear or vanish as
   bandwidth changes.
8. **Treating the forecast as permission to wait** — the model cannot see abrupt
   deterioration, and the humane endpoint criteria of the protocol always take precedence.
9. **Comparing RELSA scores between models** — requires one reference frame and harmonized measurements.

## Resources

### Scripts

- `scripts/relsa_score.py` — the RELSA procedure: `prepare()`, `build_reference()`,
  `relsa_scores()`, `relsa_weights()`, and a `ReferenceModel` that serialises to JSON.
  Matches the R package's printed worked example to two decimals; native R was not run.
- `scripts/forecast_relsa.py` — the independent foRcast-style helper: `auto_arima()` (Hyndman–Khandakar stepwise
  AICc selection), `forecast_animal()`, `predict_endpoint()`, `rolling_forecast()`,
  `forecast_indirect()`, `summarize()`, and trajectory plots.
- `scripts/kde_thresholds.py` — severity zones: `bw_nrd0()` (R's bandwidth), `density_curve()`,
  `find_thresholds()`, zone assignment, and density plots.
- `scripts/_common.py` — RELSA-format I/O, validation, `score_to_percent()`,
  `percent_of_baseline()`, and `forecast_metrics()` (RMSE/PICP/MPIW).

### References

- `references/relsa-method.md` — the four steps in full, the score/zero-baseline problem, the
  variable-composition trap, parity notes against the R package, and current upstream API/source limitations.
- `references/forecasting.md` — ARIMA selection, why interpolation is a distortion, direct vs
  indirect prediction, the metrics, the published Table 1, and the limits of this implementation.
- `references/thresholds-and-zones.md` — KDE method, published thresholds, the bandwidth
  sensitivity sweep, the regulatory boundary, and alternatives when KDE gives nothing.

### Assets

- `assets/example_cohort.csv` — synthetic 6-mouse cohort with temperature, body weight, a
  clinical score, and a biomarker; illustrative only, not real data.

### Related skills

- **experimental-design**, **statistical-power** — designing the study and sizing the groups.
- **statsmodels**, **timesfm-forecasting** — general time-series modelling.
- **statistical-analysis**, **scientific-visualization** — group comparisons and figures.

### Key references

- Talbot, S. R. et al. (2022). RELSA — a multidimensional procedure for the comparative
  assessment of well-being and the quantitative determination of severity in experimental
  procedures. *Front. Vet. Sci.* 9:937711. R package: <https://github.com/mytalbot/RELSA>
- Lutscher, S. et al. (2026). Refining humane endpoint detection by time-series forecasting
  and threshold definition using a multivariate severity score. *Front. Physiol.* 17:1869563.
- Hyndman, R. J. & Khandakar, Y. (2008). Automatic time series forecasting: the forecast
  package for R. *J. Stat. Softw.* 27, 1–22.
- EU Commission (2010). Directive 2010/63/EU on the protection of animals used for scientific
  purposes.


## Runtime notes

### Environment and dependencies

Requires Python >=3.12 with numpy, pandas, scipy, statsmodels and matplotlib. Local analysis needs no network or credentials; installation and upstream review need network access.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/example_cohort.csv`](#resource-355ab90cff931ee2)
- [`references/forecasting.md`](#resource-764dfbc6dbc48e6a)
- [`references/relsa-method.md`](#resource-f3b843f55244e2e9)
- [`references/thresholds-and-zones.md`](#resource-8babe2f48c346ff2)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/forecast_relsa.py`](#resource-37dee7f77b008804)
- [`scripts/kde_thresholds.py`](#resource-fa9671a6de1fd1ee)
- [`scripts/relsa_score.py`](#resource-ac862a6d9ae328df)

<a id="resource-355ab90cff931ee2"></a>

### `assets/example_cohort.csv`

<!-- embedded-resource: {"path":"assets/example_cohort.csv","encoding":"utf-8","bytes":2166,"sha256":"8becb57b62367de1cf03e287ae002f9a3361396b73c6d1385466738b4efff86e"} -->
````csv
id,treatment,condition,day,temp,weight,score,il6
M01,treated,endpoint,-1,37.15,25.17,0,35.1
M01,treated,endpoint,0,37.26,25.25,0,39.5
M01,treated,endpoint,1,35.83,23.12,4,162.0
M01,treated,endpoint,2,35.29,21.82,5,218.8
M01,treated,endpoint,3,35.12,21.44,7,252.8
M01,treated,endpoint,4,35.22,20.92,7,266.9
M01,treated,endpoint,5,34.47,20.74,7,280.0
M01,treated,endpoint,6,,,,
M01,treated,endpoint,7,,,,
M02,treated,endpoint,-1,37.37,21.87,0,48.5
M02,treated,endpoint,0,37.32,21.94,0,51.4
M02,treated,endpoint,1,36.13,20.15,3,194.1
M02,treated,endpoint,2,35.72,19.31,5,280.2
M02,treated,endpoint,3,35.39,18.82,6,317.3
M02,treated,endpoint,4,34.86,18.49,7,343.6
M02,treated,endpoint,5,35.01,18.29,7,368.0
M02,treated,endpoint,6,35.2,18.11,7,372.2
M02,treated,endpoint,7,,,,
M03,treated,survivor,-1,37.29,24.65,0,39.1
M03,treated,survivor,0,37.28,24.74,0,32.9
M03,treated,survivor,1,36.61,23.2,2,117.3
M03,treated,survivor,2,36.17,22.61,3,165.0
M03,treated,survivor,3,36.11,22.22,4,187.0
M03,treated,survivor,4,36.54,22.45,3,162.8
M03,treated,survivor,5,36.6,23.12,3,126.1
M03,treated,survivor,6,36.49,23.46,2,104.0
M03,treated,survivor,7,37.13,24.11,1,70.4
M04,treated,survivor,-1,37.09,24.99,0,36.1
M04,treated,survivor,0,36.88,24.98,0,37.1
M04,treated,survivor,1,36.57,23.95,1,93.4
M04,treated,survivor,2,36.6,23.55,2,118.1
M04,treated,survivor,3,36.27,23.08,3,138.1
M04,treated,survivor,4,36.09,23.38,3,151.1
M04,treated,survivor,5,36.46,23.51,2,100.4
M04,treated,survivor,6,36.52,24.11,2,86.4
M04,treated,survivor,7,36.94,24.76,1,58.1
S01,sham,sham,-1,37.49,25.34,0,49.6
S01,sham,sham,0,37.67,25.39,0,58.1
S01,sham,sham,1,37.1,25.39,1,74.9
S01,sham,sham,2,37.27,24.88,0,75.6
S01,sham,sham,3,37.02,24.89,0,72.0
S01,sham,sham,4,37.17,25.23,1,78.6
S01,sham,sham,5,37.51,25.12,1,88.2
S01,sham,sham,6,37.53,25.03,0,75.9
S01,sham,sham,7,37.47,25.21,0,44.4
S02,sham,sham,-1,37.18,24.96,0,36.6
S02,sham,sham,0,37.19,25.0,0,51.9
S02,sham,sham,1,36.68,24.88,0,51.8
S02,sham,sham,2,36.99,24.77,1,44.5
S02,sham,sham,3,36.7,24.65,1,66.5
S02,sham,sham,4,37.19,24.75,0,60.5
S02,sham,sham,5,37.07,24.98,1,50.0
S02,sham,sham,6,36.83,24.95,0,50.5
S02,sham,sham,7,37.26,24.67,0,38.2

````

<a id="resource-764dfbc6dbc48e6a"></a>

### `references/forecasting.md`

<!-- embedded-resource: {"path":"references/forecasting.md","encoding":"utf-8","bytes":6756,"sha256":"329605e6087025d4a256e211add766bdf00b2ca6c30d42ce03125fadb16aef4d"} -->
````markdown
# Exploratory ARIMA forecasts of RELSA

The [2026 foRcast paper](https://doi.org/10.3389/fphys.2026.1869563) predicts a RELSA score at
an already specified future observation time. It does not fit a survival model, estimate a
probability of death, or establish a validated time-to-humane-endpoint predictor.

The bundled Python helper is an independent nonseasonal approximation of that workflow.
Current [R forecast::auto.arima documentation](https://pkg.robjhyndman.com/forecast/reference/auto.arima.html)
includes seasonality, separate mean/drift controls, transformations, alternative unit-root
tests and approximation policies not replicated here. Do not label results R/foRcast-equivalent.

## Selection and time semantics

`auto_arima()` chooses differencing via KPSS, then searches bounded p/q orders using AICc.
`stepwise=False` searches the configured p/q grid at the selected d. The SARIMAX likelihood,
KPSS lag selection and neighbor search differ from R. The helper now uses statsmodels'
`results.aicc` (effective observations and parameter accounting), rejects unconverged fits,
and disallows a constant when d > 1. A constant at d=0 is an intercept; at d=1 it is drift.
A finite criterion and numerical convergence do not establish stationarity, calibration or
biological adequacy. Inspect residuals and compare against a simple last-observation forecast
on held-out animals. Do not select a model from its evaluation endpoint errors.

[statsmodels SARIMAXResults](https://www.statsmodels.org/stable/generated/statsmodels.tsa.statespace.sarimax.SARIMAXResults.html)
provides `get_forecast(steps=...)`; `conf_int(alpha=...)` is read from that prediction result,
not from parameter confidence intervals on the fitted results object.

- Training and requested targets must use one finite time unit and unique observation times.
- Interpolation defaults to 0.1 **input time units**. All finite observed times and targets
  must align with that grid. Off-grid requests fail, rather than receive a neighboring
  horizon's forecast labeled with the requested time.
- With `interpolate_step=None` (CLI `--interpolate-step 0`), observed times must be regular,
  and each target must be an integer observation step after the last training observation.
- Missing measurements are excluded; interpolation bridges only gaps between available
  training points. Inspect gap length and missingness before fitting. Never interpolate
  using an observation later than the forecast cutoff.
- The two-observation minimum under interpolation is a computational allowance, not evidence
  of forecast reliability. Fewer than four genuine observations generate a warning.
- `predict_endpoint(..., endpoints={id: time})` uses only times strictly earlier than each
  recorded endpoint. Omitting `endpoints` evaluates the last available observation and warns
  that it is not necessarily a humane endpoint. `rolling_forecast` sorts times first.

## Uncertainty and validation

Interpolation adds no independent observations. It imposes smoothness and changes the fitted
correlation structure, so extra grid points cannot justify stronger confidence. Narrowing an
interval does not itself improve coverage. Compare results across defensible interpolation
steps, aggregation intervals and observed-only models where enough observations exist.

The returned Gaussian prediction interval is conditional on the fitted model, parameters,
preprocessing and reference. It omits reference-estimation and model-selection uncertainty.
The default floors means and bounds at zero to match the score's nonnegative support; this
is clipping, not a fitted truncated probability distribution. Use `clip_at_zero=False` to
inspect the raw Gaussian output. Reference scores and forecasts are not capped at one.

Inspect the upper bound and interval width as well as observed welfare signs; no bound is
an automatic care, euthanasia or wait decision. A smooth trajectory cannot predict an
unobserved abrupt deterioration. Handling must follow the approved study criteria.

Before prospective evaluation, freeze reference extrema, measurement encodings, baseline
rules and candidate KDE thresholds using development animals. Split at animal level, and
where relevant cage/study level, before tuning. Endpoint-selected calibration on evaluation
animals is retrospective leakage. Repeated observations do not increase the independent
animal sample size. Evaluate missed endpoints, false alerts, lead time and failure rates
under a prespecified monitoring policy before claiming operational utility.

`forecast_indirect()` separately forecasts measurements then recomputes the composite. It
accepts exactly one animal, warns on failed component fits and supplies a point forecast only;
it does not propagate joint uncertainty or covariance. Inspect missing components before
comparing against a direct forecast. The paper's direct-versus-indirect result is specific
to its sepsis analysis, not a general dominance theorem.

## Metrics and the published aggregation caveat

Report `n` (point-evaluable), `n_interval` (interval-evaluable) and forecast failures with:

- RMSE: square root of mean squared point error on finite actual/prediction pairs.
- PICP: percentage of actual values inside finite ordered bounds on evaluable predictions.
- MPIW: mean bound width on the same interval-evaluable predictions, in RELSA units.

A single forecast has either 0% or 100% observed coverage; neither establishes calibration.
Group comparisons must disclose pooled-observation versus equal-animal weighting. Include
uncertainty using animal-level resampling, not independent resampling of repeated time points.

The paper's Table 1 contains the following historical results (not reproduced in this review):

| Model | Animals | RMSE | PICP (%) | MPIW |
| --- | --- | --- | --- | --- |
| Sepsis | 2 | 0.009 | 100 | 0.30 |
| 1.5% DSS + restraint | 2 | 0.007 | 100 | 0.66 |
| 1% DSS + blood sampling | 4 | 0.046 | 75 | 0.53 |
| 1.5% DSS + blood sampling | 2 | 0.065 | 100 | 0.84 |
| 1.5% DSS | 1 | 0.095 | 100 | 1.64 |
| Pancreatic cancer | 1 | 0.177 | 100 | 7.35 |
| Neurosurgery | 1 | 0.082 | 100 | 0.54 |
| Published overall | 13 | 0.069 | 96 | 1.69 |

The overall values are consistent with unweighted means of model rows: PICP is 96.43%,
whereas pooled animal coverage is 12/13 = 92.31%. The helper's summary pools predictions and
will not recreate the published overall row merely by reproducing individual forecasts.
MPIW 1.69 means 1.69 reference scale units, not 169% of a bounded biological severity range.
Native Python synthetic tests validate arithmetic and mechanics only. R is not installed in
this review environment; native R forecasting and full published datasets remain unexecuted.

````

<a id="resource-f3b843f55244e2e9"></a>

### `references/relsa-method.md`

<!-- embedded-resource: {"path":"references/relsa-method.md","encoding":"utf-8","bytes":7532,"sha256":"d1cd8963db2761e2b9555f466111b6752ea48564e4b4cb1976e00ae304c80b74"} -->
````markdown
# RELSA equations and current upstream contract

Reviewed 2026-10-01 against the [official RELSA repository](https://github.com/mytalbot/RELSA),
version 0.0.1.9000, commit `e68e8451e8719ccc3600179f55900cd7254ede9d`, and the
[primary methods paper](https://doi.org/10.3389/fvets.2022.937711).
This skill implements the equations independently in Python. Source inspection and agreement
with the published worked example do not establish exhaustive native R parity.

## Preparation

For each animal and ratio-compatible variable, use a prespecified healthy baseline:

```
x_norm(t) = 100 * x(t) / mean(x at the selected baseline times)
```

The baseline must be finite and positive for the intended ratio interpretation. Missing or
nonpositive baselines produce missing trajectories with a warning. A multi-time window uses
available finite values; inspect completeness before accepting that mean. Select it before
looking at outcome trajectories and before the forecast cutoff. With no explicit baseline,
the Python helper uses the earliest time per animal. Never silently use a first post-treatment
observation as a healthy baseline. Units must match between cohorts. Ratios of Celsius
temperatures are origin-dependent; preserve and disclose the published unit convention if
replicating it, and do not claim physical percentage temperature loss is unit-invariant.

RELSA expects 100 at baseline. A percentage of baseline of 90 is already suitable; a signed
change of -10 requires `100 + change`, and a positive loss of 10 requires `100 - loss`.
They are not interchangeable input columns.

For an ordinal score use `score_to_percent(values, max_score, baseline_score=0)`:

```
100 + 100 * (score - baseline_score) / (max_score - baseline_score)
```

The mapped variable is always turned (higher mapped values mean worsening). `max_score`
can be below baseline for a lower-is-worse instrument. Out-of-range values are rejected;
missing scores stay missing. This local convention assumes numerical distances between
categories. A common affine multiplier cancels between numerator and reference denominator
before rounding; it does not independently tune the variable's final weight. Category
encoding, healthy anchor, rounding and the chosen reference remain consequential.

## Direction and reference

Declare worsening direction from the experimental model and validated measurement meaning.
Default variables fall; `turned` variables rise. Neither fever nor hypothermia is a universal
temperature direction. A unidirectional score ignores deviation the other way; if both
extremes matter, this implementation does not supply a validated bidirectional transformation.

For a frozen reference cohort on the normalized scale:

```
maxsev_i   = min(reference_i)           # max for turned variables
maxdelta_i = abs(100 - maxsev_i)
delta_i(t) = max(100 - x_norm_i(t), 0)  # max(x_norm_i(t) - 100, 0) if turned
RW_i(t)    = delta_i(t) / maxdelta_i
RELSA(t)   = sqrt(sum(RW_i(t)^2) / n_present)
```

The default rounds deltas, weights and the final score to two decimals, following current
upstream source. `round_digits=None` disables rounding. Fix that choice across cohorts.
Reference variables must be unique and have finite, nonzero denominators. Unknown turned or
dropped variable names fail. A direction mismatch with no baseline row can still produce
an opposite-direction reference extreme; the helper warns. Such a reference requires review.
A reference whose variable never worsens should not be used to calibrate that variable.

Reference extrema may occur in different animals and at different times. Consequently the
largest **observed reference composite** can be below 1. In full precision, reaching 1 while
all component weights are at most 1 requires every present weight to equal 1. A new composite
above 1 implies at least one reference-scaled deviation exceeds 1; a single exceeded component
can still be diluted to a composite below 1. A value of 0.73 is an RMS ratio, not 73% of an
animal's burden or of a legal severity category. Zero also includes observations on the
non-worsening side of baseline; it does not prove normal welfare.

## Missingness and time

Only observed variables enter the RMS. An entirely missing row stays missing. Changing the
panel changes the estimand even if physiology does not change; inspect `n_vars` and the actual
variable identities, and use a stable panel for comparisons. Informative loss to observation,
euthanasia and survival-related censoring affect both trajectories and density estimates.
Do not fill post-endpoint rows with zero, interpolate across an endpoint, or treat unobserved
recovery as established. Preserve reasons for missingness outside the numeric score table.

Use one row per animal per observation interval. Duplicate times are rejected. Aggregate
telemetry using a declared interval and measurement-appropriate rule (e.g. mean temperature,
sum activity); include observation counts and missing intervals in provenance. Aggregation can
hide short severe episodes, which remain relevant to welfare assessment.

## Current R APIs and differences

Official source signatures:

- `relsa_norm(set, normthese=NULL, ontime=1)`: `ontime` is a **one-based within-animal row
  index**, despite its time-point wording, not the day value. Python `baseline_time` instead
  selects actual time values and supports windows.
- `relsa_baselines(dataset=NULL, bslday=-1, variables=NULL, turnvars=NULL)`: `bslday` selects
  stored baseline rows; extrema are computed over the entire supplied normalized dataset.
- `relsa(set, bsl, a=1, drop=NULL, turnvars=NULL, relsaNA=NA)`: `a` indexes the unique IDs;
  measurements are selected positionally after the first metadata columns. The composite is
  returned under `$relsa$rms`, not `$relsa$wf`.
- `relsa_levels(refset, mypath, filename=NULL, bsl=bsl, drops=NULL, turns=NULL, ..., k=4)`:
  documents k-means-derived levels from a reference set. Nested R data-frame column handling
  and this clustering path were not executed here. The original paper's clustering of
  animal-level maxima also differs from KDE of all longitudinal observations.

The checked `relsa()` source divides the auxiliary `wf` by the missing-variable count, then
uses its missingness to mask `rms`. At complete baseline rows this can return NA. The official
README/vignette prints zero, which the Python formula and tests preserve intentionally.
R's positional layout and row-index normalization differ from the Python named-column APIs.

The existing regression fixture transcribes the published `Ca_001` normalized values and
weights, and scores 0.00, 0.73, 0.55, 0.44, 0.44, 0.41. It tests printed-example agreement,
not a fresh R execution or equivalence for arbitrary inputs. This refresh uses only tiny
synthetic runtime data; it does not repeat earlier full published-cohort analyses.

## Persisting a scale

The CLI applies identical ordinal mappings and normalization to `--reference-data` and target
data. New reference JSON stores the preprocessing contract and `--load-reference` reuses it;
conflicting explicit options fail. Legacy JSON or programmatic `ReferenceModel` objects may
lack this contract: reproduce preprocessing explicitly and retain that provenance. JSON
contains extrema, direction, cohort counts and a label, not raw cohort records. Archive the
reference selection, units, specimen population, instrument definitions and input hashes
separately. Changing any of them requires a new declared calibration and evaluation.

````

<a id="resource-8babe2f48c346ff2"></a>

### `references/thresholds-and-zones.md`

<!-- embedded-resource: {"path":"references/thresholds-and-zones.md","encoding":"utf-8","bytes":4910,"sha256":"6dba2a68f3d32835b5a5ffd8ec5b1d4fc6e600c9dc94637eb07322ea4604eaaa"} -->
````markdown
# Candidate RELSA zones from a score density

The [primary foRcast paper](https://doi.org/10.3389/fphys.2026.1869563) explores local minima
of a Gaussian KDE over longitudinal RELSA scores. These valleys describe the **sampled score
distribution**. They do not establish transitions between normal welfare and distress.
The legacy output names `normal`, `attention`, `danger` are descriptive labels only.

## Kernel, bandwidth and implementation differences

`bw_nrd0()` uses R's rule `0.9 * min(sd, IQR/1.349) * n^(-1/5)` with the zero-spread fallback.
The [official R density documentation](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/density.html)
uses a Gaussian default, 512 grid points and an extent of three bandwidths beyond the data.
R performs an FFT-based approximation and its `old.coords` compatibility option changes
historical behavior. The Python helper evaluates SciPy's Gaussian KDE directly, with an
analytic Gaussian for constant samples. It matches the bandwidth convention, not bitwise
R density output or the paper's exact thresholds. SciPy's named `silverman` bandwidth factor
is a different convention and must not be substituted silently.

Input scores must be nonnegative. Missing scores are omitted. Fewer than two finite scores
cannot define a KDE. Constant samples produce no usable interior threshold. A bandwidth must
be finite and positive. `n_thresholds` is a maximum count, not a demand to invent boundaries.
The default `min_zone_fraction=0.02` removes minima isolating fewer than 2% of observations;
this is a local heuristic, not a published or welfare-validated cutoff. Set it to zero to
inspect raw minima. Zone assignment includes equality in the higher zone; threshold JSON
preserves full precision so its decisions agree with CSV labels.

The paper gives sepsis thresholds 0.337/0.643 in Results/Figure 3 but 0.337/0.647 in the
abstract. These are historical model-specific observations, not transferable clinical limits.
Earlier skill notes included full-cohort reproduction and bandwidth-sweep numbers; those
analyses are not repeated by this refresh and are not presented as current execution evidence.

## Population and sampling are part of the model

Use a development population that represents the intended comparison: endpoint animals,
survivors and controls where scientifically appropriate. Explain exclusions, baseline-row
inclusion, measurement cadence, variable panel and reference scale. More frequent observations
and longer-lived animals contribute more KDE mass. Endpoint-related truncation changes that
mixture; 239 measurements from seven animals are not 239 independent animals.

Sensitivity analyses should vary bandwidth, sampling/aggregation and baseline inclusion;
assess threshold stability with animal-level resampling or held-out cohorts. Pool only
measurements sharing one calibration and measurement interpretation. Select thresholds on
development data and freeze them before evaluation. Candidate zones cannot be tuned until
held-out endpoint classification looks favorable.

## Runnable synthetic workflow

After the scoring command in `SKILL.md`, run from the skill directory:

```bash
python scripts/kde_thresholds.py relsa_scores.csv --n-thresholds 2 \
  --plot zones.png --json zones.json --label-out zoned.csv

for f in 0.8 0.9 1.0 1.1 1.2; do
  python - "$f" <<'PY'
import sys, pandas as pd
sys.path.insert(0, "scripts")
from kde_thresholds import find_thresholds, bw_nrd0
v = pd.read_csv("relsa_scores.csv")["relsa"].dropna()
bw = bw_nrd0(v.to_numpy()) * float(sys.argv[1])
print(sys.argv[1], [round(t, 3) for t in find_thresholds(v, bandwidth=bw).thresholds])
PY
done
```

An empty result is legitimate. Do not keep shrinking bandwidth until minima appear. A
stable minimum still needs independent welfare relevance; a bimodal sampling mixture alone
can create it. The official R `relsa_levels` path was source-reviewed but not executed here, so it is
not a tested fallback. Animal-level RELSA maxima used in the original
paper's clustering are a different quantity from all-time-point KDE inputs.

## Welfare and regulatory interpretation

The [European Commission severity assessment framework](https://environment.ec.europa.eu/topics/chemicals/animals-science_en)
addresses prospective classification, monitoring during procedures and actual experienced
severity. The [Directive](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32010L0063)
uses non-recovery, mild, moderate and severe categories with procedure-specific assessment.
No reviewed official guidance maps a RELSA value or KDE zone directly to these categories.
A KDE output cannot replace the approved humane endpoint criteria or assessment by responsible
personnel. No low score, empty threshold list or reassuring forecast establishes permission
to wait when observed welfare signs require action. Record that distinction in reports.

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":14245,"sha256":"78c14602ff937e16ac9e609f24d76c4bd0edf14295ea4df09cf0c9c7e1b3d513"} -->
````python
"""Shared I/O, validation, and variable-preparation helpers for the RELSA workflow.

The RELSA long format is one row per animal per time point:

    id   treatment   condition   time   var_1 ... var_n

``id`` and ``time`` are required; ``treatment`` and ``condition`` are optional
grouping labels carried through untouched. Time may be days, hours, or minutes
as long as it increases monotonically per animal. The RELSA convention codes the
baseline time point as -1, but any value works when it is named explicitly.
"""

from __future__ import annotations

import warnings
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
import pandas as pd

ID_COL = "id"
TIME_COL = "time"
META_COLS = ("treatment", "condition")

# Time-column aliases accepted on input; all are renamed to ``time`` internally.
TIME_ALIASES = ("time", "day", "days", "hour", "hours", "timepoint", "t")


class RelsaDataError(ValueError):
    """Raised when input data cannot support a RELSA calculation."""


# --------------------------------------------------------------------------- #
# loading
# --------------------------------------------------------------------------- #
def read_relsa_table(
    path: str | Path,
    sep: str | None = None,
    id_col: str = ID_COL,
    time_col: str | None = None,
) -> pd.DataFrame:
    """Read a RELSA-format table from CSV/TSV and return it with canonical names.

    ``sep=None`` chooses tab for .txt/.tsv/.tab, comma otherwise. An unnamed index column (as written
    by R's ``write.table``, and present in the published RELSA raw data) is
    dropped. The time column is detected from ``TIME_ALIASES`` unless named.
    """
    path = Path(path)
    if sep is None:
        sep = "\t" if path.suffix.lower() in {".txt", ".tsv", ".tab"} else ","
    with path.open(newline="") as handle:
        header = next(csv.reader(handle, delimiter=sep))
    if len(header) != len(set(header)):
        raise RelsaDataError("duplicate column names in input")
    frame = pd.read_csv(path, sep=sep, dtype={id_col: "string"},
                        keep_default_na=False, na_values=[""])

    unnamed = [c for c in frame.columns if str(c).startswith("Unnamed:")]
    frame = frame.drop(columns=unnamed)

    return canonicalize(frame, id_col=id_col, time_col=time_col)


def canonicalize(
    frame: pd.DataFrame,
    id_col: str = ID_COL,
    time_col: str | None = None,
) -> pd.DataFrame:
    """Rename the id/time columns to ``id``/``time`` and sort by animal and time."""
    frame = frame.copy()
    if not frame.columns.is_unique:
        raise RelsaDataError("duplicate column names")

    if id_col != ID_COL:
        if id_col not in frame.columns:
            raise RelsaDataError(f"id column {id_col!r} not in {list(frame.columns)}")
        if ID_COL in frame.columns:
            raise RelsaDataError("renaming the id column would overwrite 'id'")
        frame = frame.rename(columns={id_col: ID_COL})
    if ID_COL not in frame.columns:
        raise RelsaDataError(f"no {ID_COL!r} column in {list(frame.columns)}")

    if time_col is None:
        found = [c for c in frame.columns if str(c).lower() in TIME_ALIASES]
        if not found:
            raise RelsaDataError(
                "no time column found; expected one of "
                f"{TIME_ALIASES} or an explicit time_col"
            )
        if len(found) != 1:
            raise RelsaDataError("multiple time columns; specify time_col explicitly")
        time_col = found[0]
    elif time_col not in frame.columns:
        raise RelsaDataError(f"time column {time_col!r} not in {list(frame.columns)}")
    if time_col != TIME_COL:
        if TIME_COL in frame.columns:
            raise RelsaDataError("renaming the time column would overwrite 'time'")
        frame = frame.rename(columns={time_col: TIME_COL})

    frame[TIME_COL] = pd.to_numeric(frame[TIME_COL], errors="coerce")
    if not np.isfinite(frame[TIME_COL]).all():
        raise RelsaDataError("time column must contain finite numeric values")
    if frame[ID_COL].isna().any() or frame[ID_COL].astype(str).str.strip().eq("").any():
        raise RelsaDataError("animal IDs must be nonempty")

    return frame.sort_values([ID_COL, TIME_COL], kind="stable").reset_index(drop=True)


def variable_columns(frame: pd.DataFrame) -> list[str]:
    """Every numeric measurement column: not id, time, or a metadata label."""
    reserved = {ID_COL, TIME_COL, *META_COLS}
    return [c for c in frame.columns if c not in reserved]


# --------------------------------------------------------------------------- #
# validation
# --------------------------------------------------------------------------- #
def validate(frame: pd.DataFrame, variables: Sequence[str]) -> None:
    """Check the invariants RELSA depends on, raising or warning as appropriate.

    Duplicate (id, time) rows are fatal: normalization and forecasting both
    assume one measurement per animal per time point. Everything else is a
    warning, because RELSA is explicitly designed to tolerate missing data.
    """
    if not frame.columns.is_unique or not frame.index.is_unique:
        raise RelsaDataError("column names and row index must be unique")
    if not variables or len(set(variables)) != len(variables):
        raise RelsaDataError("variables must be nonempty and unique")
    if ID_COL not in frame or TIME_COL not in frame:
        raise RelsaDataError("id and time columns are required")
    if frame[ID_COL].isna().any() or frame[ID_COL].astype(str).str.strip().eq("").any():
        raise RelsaDataError("animal IDs must be nonempty")
    if not np.isfinite(pd.to_numeric(frame[TIME_COL], errors="coerce")).all():
        raise RelsaDataError("time column must contain finite numeric values")
    missing = [v for v in variables if v not in frame.columns]
    if missing:
        raise RelsaDataError(f"variables not in data: {missing}")

    dup = frame.duplicated([ID_COL, TIME_COL], keep=False)
    if dup.any():
        offenders = (
            frame.loc[dup, [ID_COL, TIME_COL]].astype(str).agg(" @ ".join, axis=1).unique()
        )
        raise RelsaDataError(
            "multiple rows share an (id, time) pair, so normalization would be "
            f"ambiguous: {list(offenders)[:5]}. Aggregate per time point first "
            "(the published models average hourly telemetry to one value per day)."
        )

    for var in variables:
        col = pd.to_numeric(frame[var], errors="coerce")
        if (frame[var].notna() & col.isna()).any() or np.isinf(col).any():
            raise RelsaDataError(f"variable {var!r} has nonnumeric or infinite measurements")
        if col.notna().sum() == 0:
            warnings.warn(f"variable {var!r} is entirely missing", stacklevel=2)

    per_animal = frame.groupby(ID_COL)[TIME_COL].size()
    if per_animal.nunique() > 1:
        warnings.warn(
            "animals have different numbers of time points; RELSA handles this, "
            "but check that gaps are genuinely missing data and not misaligned time axes",
            stacklevel=2,
        )


# --------------------------------------------------------------------------- #
# variable preparation
# --------------------------------------------------------------------------- #
def score_to_percent(
    values: Iterable[float],
    max_score: float,
    baseline_score: float = 0.0,
) -> np.ndarray:
    """Map an ordinal severity score onto the RELSA percent scale.

    RELSA normalizes by dividing each measurement by its own baseline, which is
    undefined for a clinical score whose healthy baseline is 0. This maps the
    score's *scale* instead of its ratio: ``baseline_score`` becomes 100 and
    ``max_score`` becomes 200, so the variable behaves like any other "turned"
    parameter (rises above 100 as the animal worsens) and one full score point
    is worth ``100 / |max_score - baseline_score|`` percent.

    ``max_score`` may lie *below* ``baseline_score`` for scales where a lower
    number is worse — a nesting score where a well-built nest scores 5 and no
    nest scores 0 is ``score_to_percent(nesting, max_score=0,
    baseline_score=5)``. Either way the mapped variable is "turned".

    Pass the resulting column straight to the RELSA calculation, list it in
    ``turned``, and leave it out of ``normalize`` — it is already normalized.
    """
    values = np.asarray(list(values), dtype=float)
    span = float(max_score) - float(baseline_score)
    if not np.isfinite([max_score, baseline_score]).all() or span == 0:
        raise RelsaDataError(
            f"max_score ({max_score}) must differ from baseline_score ({baseline_score})"
        )
    finite = values[np.isfinite(values)]
    lo, hi = sorted((float(max_score), float(baseline_score)))
    if np.isinf(values).any() or np.any((finite < lo) | (finite > hi)):
        raise RelsaDataError("ordinal score lies outside its declared scale")
    return 100.0 + 100.0 * (values - float(baseline_score)) / span


def percent_of_baseline(
    frame: pd.DataFrame,
    variables: Sequence[str],
    baseline_time: float | Sequence[float] | None = None,
) -> pd.DataFrame:
    """Express each variable as a percentage of that animal's own baseline.

    ``baseline_time`` selects the baseline: a single time value, several time
    values (averaged, i.e. a baseline window), or ``None`` for each animal's
    first time point. Animals whose baseline is missing or zero yield all-NaN
    for that variable, with a warning — a zero baseline makes the ratio
    undefined, which is what ``score_to_percent`` exists to avoid.
    """
    validate(frame, variables)
    out = frame.copy()
    if baseline_time is None:
        window: list[float] | None = None
    elif np.isscalar(baseline_time):
        window = [float(baseline_time)]  # type: ignore[arg-type]
    else:
        window = [float(t) for t in baseline_time]  # type: ignore[union-attr]
    if window is not None and (not window or not np.isfinite(window).all()):
        raise RelsaDataError("baseline window must contain finite times")

    for var in variables:
        out[var] = pd.to_numeric(out[var], errors="raise").astype(float)

    problems: list[str] = []
    for animal, block in out.groupby(ID_COL, sort=False):
        if window is None:
            rows = block.index[block[TIME_COL] == block[TIME_COL].min()]
        else:
            rows = block.index[block[TIME_COL].isin(window)]
            if len(rows) == 0:
                problems.append(f"{animal} (no baseline time point)")
                out.loc[block.index, list(variables)] = np.nan
                continue
        for var in variables:
            window_values = out.loc[rows, var].to_numpy(dtype=float)
            finite = window_values[np.isfinite(window_values)]
            base = float(finite.mean()) if finite.size else np.nan
            if not np.isfinite(base) or base <= 0:
                problems.append(f"{animal}/{var} (baseline {base})")
                out.loc[block.index, var] = np.nan
                continue
            out.loc[block.index, var] = out.loc[block.index, var] / base * 100.0

    if problems:
        warnings.warn(
            "baseline missing or nonpositive, variable set to NaN for: "
            + ", ".join(problems[:8])
            + ("..." if len(problems) > 8 else "")
            + ". For scores whose healthy baseline is 0, use score_to_percent().",
            stacklevel=2,
        )
    return out


def parse_list(value: str | None) -> list[str]:
    """Split a comma-separated CLI option into a clean list."""
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


# --------------------------------------------------------------------------- #
# metrics
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class ForecastMetrics:
    """The three error metrics reported in Lutscher et al. (2026), Table 1."""

    n: int
    rmse: float
    picp: float
    mpiw: float
    n_interval: int = 0

    def as_dict(self) -> dict[str, float]:
        return {"n": self.n, "n_interval": self.n_interval,
                "rmse": self.rmse, "picp": self.picp, "mpiw": self.mpiw}


def forecast_metrics(
    actual: Iterable[float],
    predicted: Iterable[float],
    lower: Iterable[float] | None = None,
    upper: Iterable[float] | None = None,
) -> ForecastMetrics:
    """RMSE, prediction-interval coverage probability, and mean interval width.

    RMSE and PICP answer different questions and are reported together on
    purpose: a model can widen its intervals until PICP hits 100% without
    predicting anything, which is why MPIW (the mean width, in RELSA units)
    has to be read alongside the coverage.
    """
    a = np.asarray(list(actual), dtype=float)
    p = np.asarray(list(predicted), dtype=float)
    if a.ndim != 1 or a.shape != p.shape:
        raise ValueError(f"actual {a.shape} and predicted {p.shape} differ in length")

    ok = np.isfinite(a) & np.isfinite(p)
    rmse = float(np.sqrt(np.mean((a[ok] - p[ok]) ** 2))) if ok.any() else float("nan")

    picp = float("nan")
    mpiw = float("nan")
    n_interval = 0
    if (lower is None) != (upper is None):
        raise ValueError("supply both lower and upper intervals")
    if lower is not None and upper is not None:
        lo = np.asarray(list(lower), dtype=float)
        hi = np.asarray(list(upper), dtype=float)
        if lo.shape != a.shape or hi.shape != a.shape:
            raise ValueError("interval arrays must match actual and predicted")
        if np.any(lo > hi):
            raise ValueError("lower interval exceeds upper interval")
        band = ok & np.isfinite(lo) & np.isfinite(hi)
        n_interval = int(band.sum())
        if band.any():
            mpiw = float(np.mean(hi[band] - lo[band]))
        cov = band & np.isfinite(a)
        if cov.any():
            inside = (a[cov] >= lo[cov]) & (a[cov] <= hi[cov])
            picp = float(100.0 * np.mean(inside))

    return ForecastMetrics(n=int(ok.sum()), rmse=rmse, picp=picp, mpiw=mpiw,
                           n_interval=n_interval)

````

<a id="resource-37dee7f77b008804"></a>

### `scripts/forecast_relsa.py`

<!-- embedded-resource: {"path":"scripts/forecast_relsa.py","encoding":"utf-8","bytes":31831,"sha256":"a1c83e8779078a7abd51cca0dfd839d5fb806cf9a66a12c010b228690cbfe06a"} -->
````python
#!/usr/bin/env python3
"""foRcast — ARIMA forecasting of RELSA severity trajectories.

Independent nonseasonal approximation of the published foRcast methodology
(Lutscher et al., 2026, Front. Physiol. 17:1869563), using statsmodels SARIMAX.
Predicts a score at a specified future observation time, not time-to-endpoint.
Interpolation adds no independent information and may understate uncertainty.
A forecast cannot override observed welfare signs or approved humane endpoints.
"""

from __future__ import annotations

import argparse
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import (  # noqa: E402
    ID_COL,
    TIME_COL,
    ForecastMetrics,
    forecast_metrics,
    parse_list,
    read_relsa_table,
    validate,
)

DEFAULT_STEP = 0.1
MIN_TRAIN_POINTS = 4


def _trajectory(times, values) -> tuple[np.ndarray, np.ndarray]:
    t, y = np.asarray(list(times), dtype=float), np.asarray(list(values), dtype=float)
    if t.ndim != 1 or t.shape != y.shape or not np.isfinite(t).all() or np.isinf(y).any():
        raise ValueError("times/values must be matching vectors; times finite, values finite or NaN")
    order = np.argsort(t)
    t, y = t[order], y[order]
    if np.any(np.diff(t) <= 0):
        raise ValueError("duplicate observation times")
    return t, y


# --------------------------------------------------------------------------- #
# interpolation
# --------------------------------------------------------------------------- #
def interpolate_series(
    times: Iterable[float],
    values: Iterable[float],
    step: float = DEFAULT_STEP,
) -> tuple[np.ndarray, np.ndarray]:
    """Linearly interpolate a sparse trajectory onto a regular ``step`` grid.

    Leading and trailing missing values are dropped rather than extrapolated.
    Returns the grid times and interpolated values.
    """
    t, y = _trajectory(times, values)
    if not np.isfinite(step) or step <= 0:
        raise ValueError("interpolation step must be finite and positive")
    ok = np.isfinite(t) & np.isfinite(y)
    t, y = t[ok], y[ok]
    if t.size < 2:
        raise ValueError("need at least 2 observed points to interpolate")
    order = np.argsort(t)
    t, y = t[order], y[order]
    offsets = (t - t[0]) / step
    if not np.allclose(offsets, np.round(offsets), rtol=0, atol=1e-7):
        raise ValueError("observation times must align with the interpolation grid")
    if offsets[-1] > 100000:
        raise ValueError("interpolation grid exceeds 100000 steps")
    grid = t[0] + np.arange(int(round(offsets[-1])) + 1) * step
    return grid, np.interp(grid, t, y)


# --------------------------------------------------------------------------- #
# automatic ARIMA
# --------------------------------------------------------------------------- #
@dataclass
class ArimaFit:
    """A selected ARIMA model and the information criterion that chose it."""

    order: tuple[int, int, int]
    drift: bool
    aicc: float
    aic: float
    n_obs: int
    results: object = field(repr=False, default=None)

    def label(self) -> str:
        p, d, q = self.order
        term = " with intercept" if d == 0 else " with drift"
        return f"ARIMA({p},{d},{q})" + (term if self.drift else "")


def _select_d(y: np.ndarray, max_d: int) -> int:
    """Choose the differencing order by successive KPSS tests, as auto.arima does."""
    from statsmodels.tsa.stattools import kpss

    series = np.asarray(y, dtype=float)
    for d in range(max_d + 1):
        if series.size < 8 or np.allclose(series, series[0]):
            return d
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                p_value = kpss(series, regression="c", nlags="auto")[1]
        except Exception:
            return d
        if p_value > 0.05:  # KPSS null is stationarity -> stop differencing
            return d
        series = np.diff(series)
    return max_d


def _fit_one(
    y: np.ndarray, order: tuple[int, int, int], drift: bool
) -> ArimaFit | None:
    from statsmodels.tsa.statespace.sarimax import SARIMAX

    k = sum(order[::2]) + (1 if drift else 0) + 1
    if y.size - order[1] <= k + 2:
        return None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model = SARIMAX(
                y,
                order=order,
                trend="c" if drift else "n",
                enforce_stationarity=True,
                enforce_invertibility=True,
            )
            res = model.fit(disp=False, maxiter=200)
    except Exception:
        return None
    aic, aicc = float(res.aic), float(res.aicc)
    if not res.mle_retvals.get("converged", False) or not np.isfinite([aic, aicc]).all():
        return None
    n = int(res.nobs)
    return ArimaFit(order=order, drift=drift, aicc=aicc, aic=aic,
                    n_obs=n, results=res)


def auto_arima(
    y: Iterable[float],
    max_p: int = 5,
    max_q: int = 5,
    max_d: int = 2,
    d: int | None = None,
    allow_drift: bool = True,
    stepwise: bool = True,
) -> ArimaFit:
    """Select an ARIMA model by minimising AICc (Hyndman–Khandakar stepwise).

    Approximates the nonseasonal search in ``forecast::auto.arima``: KPSS, then
    four seed models — (2,d,2), (0,d,0), (1,d,0), (0,d,1) — followed by a
    hill-climb over neighbouring (p, q) and the drift term. ``stepwise=False``
    searches the full grid, which is slower and rarely changes the answer.

    The best model found is not guaranteed to be the globally best one: the
    search covers a bounded range of p, d, q, which the paper notes as a
    limitation of the approach rather than of one implementation.
    """
    series = np.asarray(list(y), dtype=float)
    if series.ndim != 1 or not np.isfinite(series).all():
        raise ValueError("ARIMA input must be a finite, regular series")
    if any(int(v) != v or v < 0 for v in (max_p, max_q, max_d)):
        raise ValueError("ARIMA maximum orders must be nonnegative integers")
    if d is not None and (int(d) != d or d < 0 or d > max_d):
        raise ValueError("d must be an integer between zero and max_d")
    if series.size < MIN_TRAIN_POINTS:
        raise ValueError(
            f"need at least {MIN_TRAIN_POINTS} finite points to fit ARIMA, got {series.size}"
        )

    order_d = _select_d(series, max_d) if d is None else int(d)
    drifts = (True, False) if allow_drift and order_d <= 1 else (False,)

    tried: dict[tuple[tuple[int, int, int], bool], ArimaFit | None] = {}

    def attempt(order: tuple[int, int, int], drift: bool) -> ArimaFit | None:
        if order[0] > max_p or order[2] > max_q or min(order[0], order[2]) < 0:
            return None
        key = (order, drift)
        if key not in tried:
            tried[key] = _fit_one(series, order, drift)
        return tried[key]

    candidates: list[ArimaFit] = []
    if not stepwise:
        for p in range(max_p + 1):
            for q in range(max_q + 1):
                for drift in drifts:
                    fit = attempt((p, order_d, q), drift)
                    if fit:
                        candidates.append(fit)
    else:
        seeds = [(2, order_d, 2), (0, order_d, 0), (1, order_d, 0), (0, order_d, 1)]
        for seed in seeds:
            for drift in drifts:
                fit = attempt(seed, drift)
                if fit:
                    candidates.append(fit)
        if candidates:
            best = min(candidates, key=lambda f: f.aicc)
            improved = True
            while improved:
                improved = False
                p, dd, q = best.order
                neighbours = [
                    ((p + 1, dd, q), best.drift),
                    ((p - 1, dd, q), best.drift),
                    ((p, dd, q + 1), best.drift),
                    ((p, dd, q - 1), best.drift),
                    ((p + 1, dd, q + 1), best.drift),
                    ((p - 1, dd, q - 1), best.drift),
                    ((p, dd, q), not best.drift),
                ]
                for order, drift in neighbours:
                    if drift and (not allow_drift or order_d > 1):
                        continue
                    fit = attempt(order, drift)
                    if fit and fit.aicc < best.aicc - 1e-8:
                        best, improved = fit, True
                        break
            candidates.append(best)

    if not candidates:
        # Nothing converged (usually a near-constant or very short series):
        # Try the simplest model at the selected differencing order.
        fit = _fit_one(series, (0, order_d, 0), False)
        if fit is None:
            raise RuntimeError("no ARIMA model could be fitted to this series")
        return fit
    return min(candidates, key=lambda f: f.aicc)


# --------------------------------------------------------------------------- #
# forecasting one animal
# --------------------------------------------------------------------------- #
@dataclass
class Forecast:
    """A forecast of one animal's RELSA trajectory."""

    animal: str
    fit: ArimaFit
    times: np.ndarray
    predicted: np.ndarray
    lower: np.ndarray
    upper: np.ndarray
    actual: np.ndarray | None = None
    train_times: np.ndarray | None = None
    train_values: np.ndarray | None = None
    interpolated: bool = True
    alpha: float = 0.05
    warnings: list[str] = field(default_factory=list)

    def metrics(self) -> ForecastMetrics:
        if self.actual is None:
            raise ValueError("no actual values to score this forecast against")
        return forecast_metrics(self.actual, self.predicted, self.lower, self.upper)

    def to_frame(self) -> pd.DataFrame:
        data = {
            ID_COL: self.animal,
            TIME_COL: self.times,
            "predicted": self.predicted,
            "lower": self.lower,
            "upper": self.upper,
            "model": self.fit.label(),
            "alpha": self.alpha,
            "interpolated": self.interpolated,
            "n_observed": len(self.train_times) if self.train_times is not None else None,
            "notes": "; ".join(self.warnings),
        }
        if self.actual is not None:
            data["actual"] = self.actual
        return pd.DataFrame(data)


def forecast_animal(
    times: Iterable[float],
    values: Iterable[float],
    target_times: Iterable[float] | None = None,
    animal: str = "",
    interpolate_step: float | None = DEFAULT_STEP,
    alpha: float = 0.05,
    clip_at_zero: bool = True,
    **arima_kwargs,
) -> Forecast:
    """Fit ARIMA to one RELSA trajectory and forecast the requested time points.

    ``target_times`` defaults to one observation-spacing step beyond the last
    training point. With ``interpolate_step`` set, the model is fitted on the
    interpolated grid and the horizon is converted to grid steps, so targets
    must lie exactly on that grid.

    ``clip_at_zero`` floors the forecast and its interval at 0, since RELSA is
    non-negative by construction; the raw Gaussian interval can dip below.
    """
    t, y = _trajectory(times, values)
    if not np.isfinite(alpha) or not 0 < alpha < 1:
        raise ValueError("alpha must be between zero and one")
    if clip_at_zero and np.any(y < 0):
        raise ValueError("observed RELSA scores must be nonnegative")
    if interpolate_step is not None and (not np.isfinite(interpolate_step) or interpolate_step <= 0):
        raise ValueError("interpolate_step must be positive or None")
    ok = np.isfinite(t) & np.isfinite(y)
    t, y = t[ok], y[ok]
    order = np.argsort(t)
    t, y = t[order], y[order]
    notes: list[str] = []

    if t.size < 2:
        raise ValueError(f"animal {animal!r}: fewer than 2 observed RELSA scores")

    spacing = float(np.median(np.diff(t))) if t.size > 1 else 1.0
    if target_times is None:
        targets = np.array([t[-1] + spacing], dtype=float)
    else:
        targets = np.asarray(list(target_times), dtype=float)
    if targets.ndim != 1 or not targets.size or not np.isfinite(targets).all():
        raise ValueError("target times must be a nonempty finite vector")
    if np.any(targets <= t[-1]):
        raise ValueError(
            f"animal {animal!r}: target times must be after the last training point "
            f"({t[-1]}); got {targets.tolist()}"
        )

    if interpolate_step:
        grid, series = interpolate_series(t, y, step=interpolate_step)
        step = interpolate_step
        origin = grid[-1]
        notes.append(
            f"fitted on {series.size} points interpolated at {interpolate_step} "
            f"time units from {t.size} observations; prediction intervals are "
            "conditional on the interpolated series, not independent observations"
        )
    else:
        if not np.allclose(np.diff(t), spacing, rtol=1e-6, atol=1e-9):
            raise ValueError("uneven observation times require an explicit regular interpolation grid")
        series = y
        step = spacing
        origin = t[-1]

    if t.size < MIN_TRAIN_POINTS:
        notes.append(
            f"only {t.size} observed points before the forecast — the paper's "
            "own weakest predictions come from exactly this situation; treat the "
            "interval, not the point estimate, as the message"
        )

    offsets = (targets - origin) / step
    if not np.allclose(offsets, np.round(offsets), rtol=0, atol=1e-7):
        raise ValueError("target times must align exactly with forecast grid steps")
    steps = int(round(offsets.max()))
    if steps > 100000:
        raise ValueError("forecast horizon exceeds 100000 steps")
    fit = auto_arima(series, **arima_kwargs)
    forecast = fit.results.get_forecast(steps=steps)  # type: ignore[union-attr]
    mean = np.asarray(forecast.predicted_mean, dtype=float)
    conf = np.asarray(forecast.conf_int(alpha=alpha), dtype=float)

    idx = np.round(offsets).astype(int) - 1
    predicted, lower, upper = mean[idx], conf[idx, 0], conf[idx, 1]
    if clip_at_zero:
        predicted = np.clip(predicted, 0.0, None)
        lower = np.clip(lower, 0.0, None)
        upper = np.clip(upper, 0.0, None)

    return Forecast(
        animal=animal,
        fit=fit,
        times=targets,
        predicted=predicted,
        lower=lower,
        upper=upper,
        train_times=t,
        train_values=y,
        interpolated=bool(interpolate_step),
        alpha=alpha,
        warnings=notes,
    )


# --------------------------------------------------------------------------- #
# endpoint prediction across a cohort
# --------------------------------------------------------------------------- #
def predict_endpoint(
    scores: pd.DataFrame,
    endpoints: dict[str, float] | None = None,
    score_col: str = "relsa",
    **kwargs,
) -> list[Forecast]:
    """Predict each animal's RELSA score at its humane endpoint.

    This is the paper's primary evaluation: every measurement *up to the time
    point immediately before* the endpoint trains the model, which then predicts
    the score at the endpoint itself, where the actual score is known and can be
    compared. ``endpoints`` maps animal id to endpoint time; omit it to use each
    animal's last observed time point.
    """
    validate(scores, [score_col])
    if endpoints is not None:
        unknown = set(endpoints) - set(scores[ID_COL].astype(str))
        if unknown or not np.isfinite(list(endpoints.values())).all():
            raise ValueError("endpoint IDs must exist and endpoint times must be finite")
    else:
        warnings.warn("using last observed times as evaluation targets; these are not verified humane endpoints", stacklevel=2)
    out: list[Forecast] = []
    for animal, block in scores.groupby(ID_COL, sort=False):
        block = block.dropna(subset=[score_col]).sort_values(TIME_COL)
        if block.empty:
            warnings.warn(f"animal {animal}: no finite RELSA scores", stacklevel=2)
            continue
        endpoint = (
            float(block[TIME_COL].iloc[-1])
            if endpoints is None
            else endpoints.get(str(animal))
        )
        if endpoint is None:
            continue
        train = block[block[TIME_COL] < endpoint]
        truth = block[block[TIME_COL] == endpoint]
        if len(train) < 2:
            warnings.warn(
                f"animal {animal}: only {len(train)} points before the endpoint, skipping",
                stacklevel=2,
            )
            continue
        forecast = forecast_animal(
            train[TIME_COL], train[score_col], target_times=[endpoint],
            animal=str(animal), **kwargs,
        )
        if not truth.empty:
            forecast.actual = np.array([float(truth[score_col].iloc[0])])
        out.append(forecast)
    return out


def forecast_indirect(
    prepared: pd.DataFrame,
    reference,
    target_time: float,
    animal: str = "",
    score_col: str = "relsa",
    **kwargs,
) -> dict[str, object]:
    """The *indirect* prediction: forecast each variable, then score the forecasts.

    ``prepared`` is the normalized measurement table for one animal (percent
    scale) and ``reference`` a ``relsa_score.ReferenceModel``. Each variable is
    forecast to ``target_time`` independently, and the RELSA score is computed
    from those forecasts.

    The paper found this worse than forecasting RELSA directly (median deviation
    -0.240 vs -0.002, d = 1.42): each variable's forecast error propagates into
    the score, whereas the direct forecast carries only its own error. Use this
    to reproduce that comparison, not as the working method.
    """
    from relsa_score import relsa_scores

    validate(prepared, list(reference.variables))
    if prepared[ID_COL].nunique() != 1:
        raise ValueError("indirect forecasting requires exactly one animal")
    block = prepared.sort_values(TIME_COL)
    animal = animal or str(block[ID_COL].iloc[0])
    train = block[block[TIME_COL] < target_time]
    row: dict[str, object] = {ID_COL: animal, TIME_COL: target_time}
    predicted_row = {ID_COL: animal, TIME_COL: target_time}
    for var in reference.variables:
        series = train[[TIME_COL, var]].dropna()
        if len(series) < 2:
            predicted_row[var] = np.nan
            continue
        try:
            forecast = forecast_animal(
                series[TIME_COL], series[var], target_times=[target_time],
                animal=f"{animal}:{var}", clip_at_zero=False, **kwargs,
            )
            predicted_row[var] = float(forecast.predicted[0])
        except Exception as exc:
            warnings.warn(f"indirect variable {var!r} failed: {exc}", stacklevel=2)
            predicted_row[var] = np.nan
    scored = relsa_scores(pd.DataFrame([predicted_row]), reference, keep_meta=False)
    row["predicted"] = float(scored[score_col].iloc[0])
    row.update({f"pred_{k}": v for k, v in predicted_row.items()
                if k not in (ID_COL, TIME_COL)})
    truth = block[np.isclose(block[TIME_COL], target_time)]
    if not truth.empty:
        actual = relsa_scores(truth, reference, keep_meta=False)
        row["actual"] = float(actual[score_col].iloc[0])
    return row


def rolling_forecast(
    times: Iterable[float],
    values: Iterable[float],
    min_train: int = 3,
    animal: str = "",
    **kwargs,
) -> pd.DataFrame:
    """One-step-ahead forecast at every time point, refitting as data accrue.

    This is how the paper compares predictability across outcome measures
    (Figure 2): at each time point, forecast the next one and record the
    deviation from what actually happened.
    """
    t, y = _trajectory(times, values)
    if min_train < 2:
        raise ValueError("min_train must be at least two")
    rows: list[dict[str, object]] = []
    for cut in range(min_train, len(t)):
        train_t, train_y = t[:cut], y[:cut]
        if np.isfinite(train_y).sum() < 2:
            continue
        try:
            forecast = forecast_animal(
                train_t, train_y, target_times=[t[cut]], animal=animal, **kwargs
            )
        except Exception as exc:  # a single failed refit must not stop the sweep
            rows.append({ID_COL: animal, TIME_COL: t[cut], "predicted": np.nan,
                         "lower": np.nan, "upper": np.nan, "actual": y[cut],
                         "model": f"failed: {type(exc).__name__}"})
            continue
        rows.append({
            ID_COL: animal,
            TIME_COL: float(t[cut]),
            "predicted": float(forecast.predicted[0]),
            "lower": float(forecast.lower[0]),
            "upper": float(forecast.upper[0]),
            "actual": float(y[cut]),
            "model": forecast.fit.label(),
            "alpha": forecast.alpha,
            "interpolated": forecast.interpolated,
            "n_observed": len(forecast.train_times) if forecast.train_times is not None else cut,
            "notes": "; ".join(forecast.warnings),
        })
    return pd.DataFrame(rows)


def summarize(forecasts: Sequence[Forecast], group: dict[str, str] | None = None) -> pd.DataFrame:
    """Per-animal and overall RMSE / PICP / MPIW, in the layout of the paper's Table 1."""
    rows: list[dict[str, object]] = []
    actual: list[float] = []
    predicted: list[float] = []
    lower: list[float] = []
    upper: list[float] = []
    for forecast in forecasts:
        if forecast.actual is None:
            continue
        metrics = forecast.metrics()
        rows.append({
            "group": (group or {}).get(forecast.animal, ""),
            ID_COL: forecast.animal,
            "model": forecast.fit.label(),
            "n": metrics.n, "n_interval": metrics.n_interval,
            "rmse": round(metrics.rmse, 4),
            "picp": round(metrics.picp, 1),
            "mpiw": round(metrics.mpiw, 3),
        })
        actual.extend(forecast.actual.tolist())
        predicted.extend(forecast.predicted.tolist())
        lower.extend(forecast.lower.tolist())
        upper.extend(forecast.upper.tolist())

    frame = pd.DataFrame(rows)
    if not actual:
        return frame
    overall = forecast_metrics(actual, predicted, lower, upper)
    if not frame.empty and frame["group"].astype(bool).any():
        for label, block in frame.groupby("group"):
            if not label:
                continue
            sub = [f for f in forecasts if f.animal in set(block[ID_COL])]
            agg = forecast_metrics(
                np.concatenate([f.actual for f in sub]),  # type: ignore[arg-type]
                np.concatenate([f.predicted for f in sub]),
                np.concatenate([f.lower for f in sub]),
                np.concatenate([f.upper for f in sub]),
            )
            frame = pd.concat([frame, pd.DataFrame([{
                "group": label, ID_COL: f"-- {label} --", "model": "",
                "n": agg.n, "n_interval": agg.n_interval, "rmse": round(agg.rmse, 4),
                "picp": round(agg.picp, 1), "mpiw": round(agg.mpiw, 3),
            }])], ignore_index=True)
    return pd.concat([frame, pd.DataFrame([{
        "group": "", ID_COL: "OVERALL", "model": "",
        "n": overall.n, "n_interval": overall.n_interval, "rmse": round(overall.rmse, 4),
        "picp": round(overall.picp, 1), "mpiw": round(overall.mpiw, 3),
    }])], ignore_index=True)


def plot_forecast(
    forecast: Forecast,
    path: str | Path,
    endpoint_threshold: float | None = None,
    zones: Sequence[float] = (),
    title: str | None = None,
) -> Path:
    """Trajectory, forecast, and interval in the style of the paper's Figure 1."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(5.6, 3.8), constrained_layout=True)
    if forecast.train_times is not None:
        ax.plot(forecast.train_times, forecast.train_values, "-o", color="black",
                ms=4, lw=1.3, label="actual RELSA")
    ax.fill_between(
        np.concatenate([[forecast.train_times[-1]], forecast.times]),
        np.concatenate([[forecast.train_values[-1]], forecast.lower]),
        np.concatenate([[forecast.train_values[-1]], forecast.upper]),
        color="#4fc3c7", alpha=0.45,
        label=f"{100 * (1 - forecast.alpha):.0f}% prediction interval",
    )
    ax.plot(forecast.times, forecast.predicted, "o--", color="#1f7a7d", ms=5,
            label="predicted RELSA")
    if forecast.actual is not None:
        ax.plot(forecast.times, forecast.actual, "o", color="black", ms=5)
    if endpoint_threshold is not None:
        ax.axhline(endpoint_threshold, ls="--", color="#c1453b", lw=1.2)
        ax.annotate("user-supplied comparison line", xy=(0.02, endpoint_threshold),
                    xycoords=("axes fraction", "data"), xytext=(0, 4),
                    textcoords="offset points", color="#c1453b", fontsize=8)
    for zone in zones:
        ax.axhline(zone, ls=":", color="#666666", lw=1.0)
    ax.set_xlabel("time")
    ax.set_ylabel("RELSA score")
    ax.set_title(title or f"{forecast.animal}  —  {forecast.fit.label()}", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    path = Path(path)
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Explore RELSA forecasts with nonseasonal ARIMA (foRcast-style).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("scores", help="CSV of RELSA scores (output of relsa_score.py)")
    parser.add_argument("--score-col", default="relsa")
    parser.add_argument(
        "--mode", choices=("endpoint", "rolling"), default="endpoint",
        help="endpoint: predict the score at each animal's endpoint; "
        "rolling: one-step-ahead forecast at every time point",
    )
    parser.add_argument(
        "--endpoints", metavar="ID=TIME", action="append", default=[],
        help="humane-endpoint time per animal, repeatable "
        "(default: last-observation evaluation only, not a verified endpoint)",
    )
    parser.add_argument("--animals", help="comma-separated ids to restrict to")
    parser.add_argument(
        "--interpolate-step", type=float, default=DEFAULT_STEP,
        help="grid for linear interpolation before fitting; 0 disables it",
    )
    parser.add_argument("--alpha", type=float, default=0.05,
                        help="1 - alpha is the prediction interval level")
    parser.add_argument("--max-p", type=int, default=5)
    parser.add_argument("--max-q", type=int, default=5)
    parser.add_argument("--max-d", type=int, default=2)
    parser.add_argument("--full-grid", action="store_true",
                        help="exhaustive p/q search instead of the stepwise hill-climb")
    parser.add_argument("--group-col", help="column labelling model/intervention, for the summary")
    parser.add_argument("--out", help="write per-forecast rows to this CSV")
    parser.add_argument("--summary-out", help="write the metric summary to this CSV")
    parser.add_argument("--plot-dir", help="write one figure per animal into this directory")
    parser.add_argument("--endpoint-line", type=float, default=None,
                        help="user-supplied comparison line; not an automatically inferred endpoint")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    frame = read_relsa_table(args.scores)
    for col in (ID_COL, TIME_COL):
        if col not in frame.columns:
            raise SystemExit(f"column {col!r} missing from {args.scores}")
    if args.score_col not in frame.columns:
        raise SystemExit(f"score column {args.score_col!r} missing from {args.scores}")
    validate(frame, [args.score_col])

    keep = parse_list(args.animals)
    if keep:
        frame = frame[frame[ID_COL].astype(str).isin(keep)]
        if frame.empty:
            raise SystemExit(f"no rows for animals {keep}")

    endpoints: dict[str, float] | None = None
    if args.endpoints:
        endpoints = {}
        for pair in args.endpoints:
            if "=" not in pair:
                raise SystemExit(f"--endpoints expects ID=TIME, got {pair!r}")
            animal, value = pair.split("=", 1)
            endpoints[animal] = float(value)

    groups = None
    if args.group_col:
        if args.group_col not in frame.columns:
            raise SystemExit(f"--group-col {args.group_col!r} not in data")
        groups = (
            frame.groupby(ID_COL)[args.group_col].first().astype(str).to_dict()
        )
        groups = {str(k): v for k, v in groups.items()}

    step = args.interpolate_step or None
    arima_kwargs = dict(
        interpolate_step=step,
        alpha=args.alpha,
        max_p=args.max_p,
        max_q=args.max_q,
        max_d=args.max_d,
        stepwise=not args.full_grid,
    )

    if args.mode == "rolling":
        rows = []
        for animal, block in frame.groupby(ID_COL, sort=False):
            block = block.dropna(subset=[args.score_col]).sort_values(TIME_COL)
            rows.append(
                rolling_forecast(
                    block[TIME_COL], block[args.score_col], animal=str(animal),
                    **arima_kwargs,
                )
            )
        table = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
        if table.empty:
            raise SystemExit("no forecasts could be produced")
        metrics = forecast_metrics(
            table["actual"], table["predicted"], table["lower"], table["upper"]
        )
        print(table.to_string(index=False))
        print(
            f"\nrolling one-step-ahead: n={metrics.n} n_interval={metrics.n_interval}  RMSE={metrics.rmse:.4f}  "
            f"PICP={metrics.picp:.1f}%  MPIW={metrics.mpiw:.3f}"
        )
        if args.out:
            table.to_csv(args.out, index=False)
            print(f"wrote {args.out}", file=sys.stderr)
        return 0

    forecasts = predict_endpoint(
        frame, endpoints=endpoints, score_col=args.score_col, **arima_kwargs
    )
    if not forecasts:
        raise SystemExit("no animal had enough data to forecast")

    detail = pd.concat([f.to_frame() for f in forecasts], ignore_index=True)
    print(detail.to_string(index=False))
    summary = summarize(forecasts, group=groups)
    print("\n" + summary.to_string(index=False))

    for forecast in forecasts:
        for note in forecast.warnings:
            print(f"note [{forecast.animal}]: {note}", file=sys.stderr)

    if args.out:
        detail.to_csv(args.out, index=False)
        print(f"wrote {args.out}", file=sys.stderr)
    if args.summary_out:
        summary.to_csv(args.summary_out, index=False)
        print(f"wrote {args.summary_out}", file=sys.stderr)
    if args.plot_dir:
        directory = Path(args.plot_dir)
        directory.mkdir(parents=True, exist_ok=True)
        for index, forecast in enumerate(forecasts, 1):
            safe_id = "".join(c if c.isalnum() or c in "-_." else "_" for c in forecast.animal)
            written = plot_forecast(
                forecast, directory / f"{index}-{safe_id}.png",
                endpoint_threshold=args.endpoint_line,
            )
            print(f"wrote {written}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-fa9671a6de1fd1ee"></a>

### `scripts/kde_thresholds.py`

<!-- embedded-resource: {"path":"scripts/kde_thresholds.py","encoding":"utf-8","bytes":15546,"sha256":"b58db3e1ff0168dbccce659ced2a2eed5cb741881864ac8a5c0cecf5d946d4d5"} -->
````python
#!/usr/bin/env python3
"""Kernel-density thresholds on the RELSA scale (severity zones).

Lutscher et al. (2026) define candidate severity thresholds by estimating the
probability density of the RELSA scores observed in a model and taking the
*minima* of that density — the sparsely populated valleys between clusters of
scores. Two minima split the scale into three zones: normal, attention, danger.

The published sepsis analysis (n = 7 mice, 239 scores) yields minima at
RELSA = 0.337 and 0.643. This KDE uses the same Gaussian kernel, ``bw.nrd0``
bandwidth and grid extent as R; direct SciPy evaluation differs from R's
FFT approximation, so numerical parity is not promised.

Thresholds are **model-specific and bandwidth-sensitive**, and they are not the
severity categories of EU Directive 2010/63/EU. Report them as candidate zones
for one model with the reference set and bandwidth stated, never as a
regulatory grading.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
import pandas as pd

DEFAULT_GRID = 512
DEFAULT_CUT = 3.0
IQR_TO_SIGMA = 1.349  # R's bw.nrd0 uses this literal, not 1.34898


def bw_nrd0(values: np.ndarray) -> float:
    """Silverman's rule of thumb exactly as R's ``bw.nrd0`` computes it.

    ``0.9 * min(sd, IQR/1.349) * n^(-1/5)``, with R's fallback chain when the
    spread estimate collapses to zero. scipy's own ``'silverman'`` factor is a
    *different* formula, so passing it would shift every threshold.
    """
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if values.size < 2:
        raise ValueError("need at least 2 finite values to estimate a bandwidth")
    sd = float(np.std(values, ddof=1))
    q75, q25 = np.percentile(values, [75, 25])  # linear interpolation == R type 7
    lo = min(sd, float(q75 - q25) / IQR_TO_SIGMA)
    if lo == 0:
        lo = sd or abs(float(values[0])) or 1.0
    return 0.9 * lo * values.size ** (-0.2)


@dataclass
class ThresholdResult:
    """Density minima on the RELSA scale plus the zones they imply."""

    thresholds: list[float]
    modes: list[float]
    bandwidth: float
    n: int
    grid: np.ndarray = field(repr=False)
    density: np.ndarray = field(repr=False)
    zone_counts: dict[str, int] = field(default_factory=dict)

    def zone_edges(self) -> list[tuple[float, float]]:
        edges = [0.0, *self.thresholds, float("inf")]
        return list(zip(edges[:-1], edges[1:]))

    def zone_names(self) -> list[str]:
        n_zones = len(self.thresholds) + 1
        if n_zones == 1:
            return ["all"]
        if n_zones == 2:
            return ["normal", "danger"]
        if n_zones == 3:
            return ["normal", "attention", "danger"]
        return [f"zone{i + 1}" for i in range(n_zones)]

    def assign(self, values: Iterable[float]) -> list[str]:
        """Label each RELSA score with the zone it falls in."""
        names = self.zone_names()
        out: list[str] = []
        for value in values:
            if not np.isfinite(value):
                out.append("undefined")
                continue
            index = int(np.searchsorted(self.thresholds, value, side="right"))
            out.append(names[index])
        return out

    def describe(self) -> str:
        lines = [
            f"KDE on {self.n} RELSA scores  (bandwidth = {self.bandwidth:.4f})",
            "  candidate thresholds (density minima): "
            + (", ".join(f"{t:.3f}" for t in self.thresholds) or "none found"),
            "  density modes: " + ", ".join(f"{m:.3f}" for m in self.modes),
        ]
        for name, (low, high) in zip(self.zone_names(), self.zone_edges()):
            span = f"[{low:.3f}, {high:.3f})" if np.isfinite(high) else f">= {low:.3f}"
            count = self.zone_counts.get(name)
            tail = f"  n={count} ({100 * count / self.n:.1f}%)" if count is not None else ""
            lines.append(f"  {name:<10}{span}{tail}")
        return "\n".join(lines)

    def as_dict(self) -> dict:
        return {
            "thresholds": [float(t) for t in self.thresholds],
            "modes": [round(float(m), 4) for m in self.modes],
            "bandwidth": round(float(self.bandwidth), 6),
            "n": self.n,
            "zones": {
                name: {
                    "low": float(low),
                    "high": None if not np.isfinite(high) else float(high),
                    "n": self.zone_counts.get(name),
                }
                for name, (low, high) in zip(self.zone_names(), self.zone_edges())
            },
        }


def density_curve(
    values: Iterable[float],
    bandwidth: float | None = None,
    grid_size: int = DEFAULT_GRID,
    cut: float = DEFAULT_CUT,
) -> tuple[np.ndarray, np.ndarray, float]:
    """Gaussian KDE on R's grid: ``[min - cut*bw, max + cut*bw]``, ``grid_size`` points."""
    from scipy.stats import gaussian_kde

    data = np.asarray(list(values), dtype=float)
    if data.ndim != 1 or np.isinf(data).any():
        raise ValueError("scores must be a vector of finite values or NaN")
    data = data[np.isfinite(data)]
    if data.size < 2:
        raise ValueError("need at least 2 finite RELSA scores")

    if np.any(data < 0):
        raise ValueError("RELSA scores must be nonnegative")
    bw = float(bandwidth) if bandwidth is not None else bw_nrd0(data)
    if not np.isfinite(bw) or bw <= 0:
        raise ValueError("bandwidth must be finite and positive")
    if int(grid_size) != grid_size or grid_size < 3:
        raise ValueError("grid_size must be an integer of at least three")
    if not np.isfinite(cut) or cut <= 0:
        raise ValueError("cut must be finite and positive")
    # gaussian_kde scales its factor by the sample sd, so divide it back out.
    sd = float(np.std(data, ddof=1))
    grid = np.linspace(data.min() - cut * bw, data.max() + cut * bw, grid_size)
    if sd == 0:
        # A repeated constant has one Gaussian mode; SciPy covariance is singular.
        density = np.exp(-0.5 * ((grid - data[0]) / bw) ** 2) / (bw * np.sqrt(2 * np.pi))
        return grid, density, bw
    kde = gaussian_kde(data, bw_method=bw / sd)
    return grid, kde(grid), bw


def _zone_counts(data: np.ndarray, thresholds: Sequence[float]) -> list[int]:
    edges = [-np.inf, *thresholds, np.inf]
    return [
        int(np.sum((data >= low) & (data < high)))
        for low, high in zip(edges[:-1], edges[1:])
    ]


def _prune_thin_zones(
    data: np.ndarray,
    minima: list[tuple[float, float]],
    min_zone_fraction: float,
) -> list[tuple[float, float]]:
    """Drop thresholds that carve off a zone holding almost no observations.

    A finite sample's density estimate wiggles in the tails, and a wiggle can
    produce a minimum that separates one stray observation from the rest. That
    is a property of the smoother, not a severity zone. Each surviving zone must
    hold at least ``min_zone_fraction`` of the scores; when one does not, the
    shallowest threshold bounding it is removed and the check repeats.
    """
    if min_zone_fraction <= 0 or not minima:
        return minima
    kept = sorted(minima)
    floor = min_zone_fraction * data.size
    while kept:
        counts = _zone_counts(data, [m[0] for m in kept])
        thinnest = int(np.argmin(counts))
        if counts[thinnest] >= floor:
            break
        # Zone i is bounded by thresholds i-1 and i; drop the shallower one.
        bounding = [j for j in (thinnest - 1, thinnest) if 0 <= j < len(kept)]
        kept.pop(max(bounding, key=lambda j: kept[j][1]))
    return kept


def find_thresholds(
    values: Iterable[float],
    bandwidth: float | None = None,
    grid_size: int = DEFAULT_GRID,
    cut: float = DEFAULT_CUT,
    n_thresholds: int | None = None,
    within_data: bool = True,
    min_zone_fraction: float = 0.02,
) -> ThresholdResult:
    """Locate density minima and turn them into severity zones.

    ``n_thresholds`` keeps only the *deepest* k minima (the paper keeps two);
    ``within_data`` discards minima outside the observed score range, which the
    padded grid can otherwise produce; ``min_zone_fraction`` discards thresholds
    that would isolate a near-empty zone (see ``_prune_thin_zones``).

    When the density is unimodal there are no interior minima and the result
    carries an empty threshold list — a real answer, meaning this cohort's
    scores form one cluster and give no data-driven place to cut.
    """
    if n_thresholds is not None and (int(n_thresholds) != n_thresholds or n_thresholds < 0):
        raise ValueError("n_thresholds must be a nonnegative integer")
    if not np.isfinite(min_zone_fraction) or not 0 <= min_zone_fraction <= 1:
        raise ValueError("min_zone_fraction must be between zero and one")
    data = np.asarray(list(values), dtype=float)
    if data.ndim != 1 or np.isinf(data).any():
        raise ValueError("scores must be a vector of finite values or NaN")
    data = data[np.isfinite(data)]
    grid, dens, bw = density_curve(data, bandwidth, grid_size, cut)

    lower, upper = float(data.min()), float(data.max())
    minima: list[tuple[float, float]] = []
    maxima: list[float] = []
    for i in range(1, len(grid) - 1):
        if dens[i] <= dens[i - 1] and dens[i] < dens[i + 1]:
            if not within_data or lower <= grid[i] <= upper:
                minima.append((float(grid[i]), float(dens[i])))
        elif dens[i] >= dens[i - 1] and dens[i] > dens[i + 1]:
            if not within_data or lower <= grid[i] <= upper:
                maxima.append(float(grid[i]))

    minima = _prune_thin_zones(data, minima, min_zone_fraction)
    if n_thresholds is not None and len(minima) > n_thresholds:
        minima = sorted(sorted(minima, key=lambda m: m[1])[:n_thresholds])

    thresholds = [m[0] for m in sorted(minima)]
    result = ThresholdResult(
        thresholds=thresholds,
        modes=maxima,
        bandwidth=bw,
        n=int(data.size),
        grid=grid,
        density=dens,
    )
    labels = result.assign(data)
    result.zone_counts = {
        name: int(sum(1 for label in labels if label == name))
        for name in result.zone_names()
    }
    return result


def plot_thresholds(
    result: ThresholdResult,
    values: Iterable[float],
    path: str | Path,
    title: str = "RELSA severity zones",
) -> Path:
    """Density curve with the minima marked, in the style of the paper's Figure 3."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    data = np.asarray(list(values), dtype=float)
    data = data[np.isfinite(data)]

    fig, ax = plt.subplots(figsize=(5.5, 4.0), constrained_layout=True)
    ax.plot(result.grid, result.density, color="#333333", lw=1.6)
    ax.fill_between(result.grid, result.density, color="#333333", alpha=0.08)
    colors = ["#4c9f70", "#e0a458", "#c1453b", "#7b3f9e"]
    edges = [result.grid.min(), *result.thresholds, result.grid.max()]
    for i, (low, high) in enumerate(zip(edges[:-1], edges[1:])):
        band = (result.grid >= low) & (result.grid <= high)
        ax.fill_between(
            result.grid[band], result.density[band], color=colors[i % len(colors)], alpha=0.30
        )
    for threshold in result.thresholds:
        ax.axvline(threshold, ls="--", lw=1.2, color="black")
        ax.annotate(
            f"{threshold:.3f}",
            xy=(threshold, ax.get_ylim()[1]),
            xytext=(3, -12),
            textcoords="offset points",
            fontsize=9,
        )
    ax.plot(data, np.full_like(data, -0.02 * result.density.max()), "|", color="#444444",
            ms=6, alpha=0.6)
    ax.set_xlabel("RELSA score")
    ax.set_ylabel("density")
    ax.set_title(f"{title}  (n={result.n}, bw={result.bandwidth:.3f})", fontsize=10)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    path = Path(path)
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Find candidate RELSA severity thresholds by kernel density estimation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("scores", help="CSV of RELSA scores (output of relsa_score.py)")
    parser.add_argument("--column", default="relsa", help="column holding the RELSA score")
    parser.add_argument(
        "--group", action="append", default=[], metavar="COL=VALUE",
        help="restrict to a subset before estimating the density, repeatable",
    )
    parser.add_argument(
        "--n-thresholds", type=int, default=None,
        help="keep only the k deepest minima (the paper keeps 2)",
    )
    parser.add_argument("--bandwidth", type=float, default=None,
                        help="override the bw.nrd0 bandwidth")
    parser.add_argument("--grid-size", type=int, default=DEFAULT_GRID)
    parser.add_argument(
        "--include-outside", action="store_true",
        help="keep minima outside the observed score range",
    )
    parser.add_argument(
        "--min-zone-fraction", type=float, default=0.02,
        help="discard a threshold that would isolate a zone holding less than "
        "this fraction of the scores (tail wiggle in the density estimate)",
    )
    parser.add_argument("--plot", help="write a density figure to this path")
    parser.add_argument("--json", help="write the thresholds to this JSON file")
    parser.add_argument(
        "--label-out", help="write the input scores back out with a zone column"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    frame = pd.read_csv(args.scores)
    if args.column not in frame.columns:
        raise SystemExit(f"column {args.column!r} not in {list(frame.columns)}")

    for pair in args.group:
        if "=" not in pair:
            raise SystemExit(f"--group expects col=value, got {pair!r}")
        col, value = pair.split("=", 1)
        if col not in frame.columns:
            raise SystemExit(f"--group column {col!r} not in data")
        frame = frame[frame[col].astype(str) == value]
    if frame.empty:
        raise SystemExit("no rows left after --group filtering")

    values = pd.to_numeric(frame[args.column], errors="coerce")
    result = find_thresholds(
        values,
        bandwidth=args.bandwidth,
        grid_size=args.grid_size,
        n_thresholds=args.n_thresholds,
        within_data=not args.include_outside,
        min_zone_fraction=args.min_zone_fraction,
    )
    print(result.describe())
    print(
        "\nThese are candidate, model-specific zones on the RELSA scale. They are "
        "not\nseverity categories under EU Directive 2010/63/EU and are not "
        "comparable\nacross models or reference sets.",
        file=sys.stderr,
    )

    if args.plot:
        print(f"wrote {plot_thresholds(result, values, args.plot)}", file=sys.stderr)
    if args.json:
        Path(args.json).write_text(json.dumps(result.as_dict(), indent=2) + "\n")
        print(f"wrote {args.json}", file=sys.stderr)
    if args.label_out:
        labelled = frame.copy()
        labelled["zone"] = result.assign(values)
        labelled.to_csv(args.label_out, index=False)
        print(f"wrote {args.label_out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-ac862a6d9ae328df"></a>

### `scripts/relsa_score.py`

<!-- embedded-resource: {"path":"scripts/relsa_score.py","encoding":"utf-8","bytes":22360,"sha256":"25729f9d53b4efd46f3f9930d33594284cb2c0ccdecf791ce2960fb04679bd1a"} -->
````python
#!/usr/bin/env python3
"""RELSA (RELative Severity Assessment) score — an independent Python implementation.

Implements the four-step procedure of Talbot et al. (2022), Front. Vet. Sci.
9:937711, as coded in the R package ``mytalbot/RELSA``:

1. directionality — variables that *rise* under duress are "turned";
2. normalization — each variable divided by that animal's own baseline (100%);
3. reference set — the cohort of assumed greatest burden fixes the scale;
4. weights and score — per-variable deviation relative to the reference
   maximum, combined by a root-mean-square:

       delta_i(t)  = 100 - x_i(t)            (turned: x_i(t) - 100), floored at 0
       RW_i(t)     = delta_i(t) / |100 - max_i,ref|
       RELSA(t)    = sqrt( mean_i RW_i(t)^2 )   over non-missing i

RELSA = 0 means no measured deviation in the declared worsening directions.
RELSA = 1 is a unit RMS of per-variable reference-scaled deviations, not a
universal endpoint or necessarily the reference cohort's observed maximum. Missing variables are
dropped from the mean rather than imputed, so a score is defined whenever at
least one variable was measured.

Numerically reproduces the R package's published worked example (surgery
dataset, animal Ca_001) to the two decimals the package prints; see
``tests/relsa-severity-assessment/``.
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import (  # noqa: E402
    ID_COL,
    TIME_COL,
    RelsaDataError,
    parse_list,
    percent_of_baseline,
    read_relsa_table,
    score_to_percent,
    validate,
    variable_columns,
)

BASELINE_PCT = 100.0


# --------------------------------------------------------------------------- #
# reference model
# --------------------------------------------------------------------------- #
@dataclass
class ReferenceModel:
    """The severity scale RELSA scores are relative to.

    ``maxsev`` is the most extreme normalized value each variable reached
    anywhere in the reference cohort (minimum, or maximum for turned
    variables); ``maxdelta`` is its distance from baseline, the denominator of
    every weight. A RELSA score is only interpretable together with the
    reference set that produced it, so record ``label`` in any report.
    """

    variables: tuple[str, ...]
    turned: tuple[str, ...]
    maxsev: dict[str, float]
    maxdelta: dict[str, float]
    n_animals: int
    n_rows: int
    label: str = ""
    baseline_time: float | list[float] | None = None
    notes: dict[str, str] = field(default_factory=dict)
    preprocessing: dict | None = None

    def __post_init__(self) -> None:
        if not self.variables or len(set(self.variables)) != len(self.variables):
            raise RelsaDataError("reference variables must be nonempty and unique")
        if set(self.turned) - set(self.variables):
            raise RelsaDataError("turned variables must belong to the reference")
        if set(self.maxsev) != set(self.variables) or set(self.maxdelta) != set(self.variables):
            raise RelsaDataError("reference extrema must cover exactly its variables")
        for var in self.variables:
            delta = self.maxdelta[var]
            if not np.isfinite([self.maxsev[var], delta]).all() or delta <= 0:
                raise RelsaDataError(f"invalid reference denominator for {var!r}")
            if not np.isclose(delta, abs(BASELINE_PCT - self.maxsev[var])):
                raise RelsaDataError(f"inconsistent reference denominator for {var!r}")

    def to_json(self, path: str | Path) -> None:
        payload = {
            "variables": list(self.variables),
            "turned": list(self.turned),
            "maxsev": self.maxsev,
            "maxdelta": self.maxdelta,
            "n_animals": self.n_animals,
            "n_rows": self.n_rows,
            "label": self.label,
            "baseline_time": self.baseline_time,
            "notes": self.notes,
            "preprocessing": self.preprocessing,
        }
        Path(path).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")

    @classmethod
    def from_json(cls, path: str | Path) -> "ReferenceModel":
        payload = json.loads(Path(path).read_text())
        return cls(
            variables=tuple(payload["variables"]),
            turned=tuple(payload["turned"]),
            maxsev={k: float(v) for k, v in payload["maxsev"].items()},
            maxdelta={k: float(v) for k, v in payload["maxdelta"].items()},
            n_animals=int(payload["n_animals"]),
            n_rows=int(payload["n_rows"]),
            label=payload.get("label", ""),
            baseline_time=payload.get("baseline_time"),
            notes=payload.get("notes", {}),
            preprocessing=payload.get("preprocessing"),
        )

    def describe(self) -> str:
        rows = [
            f"reference model: {self.label or '(unlabelled)'}",
            f"  animals={self.n_animals}  rows={self.n_rows}  "
            f"baseline_time={self.baseline_time}",
            f"  {'variable':<12}{'turned':>8}{'max reached':>14}{'max delta':>12}",
        ]
        for var in self.variables:
            rows.append(
                f"  {var:<12}{'yes' if var in self.turned else 'no':>8}"
                f"{self.maxsev[var]:>14.2f}{self.maxdelta[var]:>12.2f}"
            )
        return "\n".join(rows)


def build_reference(
    frame: pd.DataFrame,
    variables: Sequence[str],
    turned: Sequence[str] = (),
    baseline_time: float | Sequence[float] | None = None,
    label: str = "",
) -> ReferenceModel:
    """Derive the reference scale from an already-normalized cohort.

    ``frame`` must be on the percent scale (baseline = 100) — run
    ``prepare`` or ``_common.percent_of_baseline`` first. ``turned`` names the
    variables whose *increase* signals worsening.
    """
    variables = list(variables)
    if set(turned) - set(variables):
        raise RelsaDataError("turned variables must belong to variables")
    turned = list(turned)
    validate(frame, variables)

    maxsev: dict[str, float] = {}
    maxdelta: dict[str, float] = {}
    degenerate: list[str] = []
    for var in variables:
        col = pd.to_numeric(frame[var], errors="coerce").to_numpy(dtype=float)
        if not np.isfinite(col).any():
            raise RelsaDataError(
                f"variable {var!r} has no finite values in the reference set"
            )
        extreme = float(np.nanmax(col)) if var in turned else float(np.nanmin(col))
        maxsev[var] = extreme
        maxdelta[var] = abs(BASELINE_PCT - extreme)
        if maxdelta[var] == 0:
            degenerate.append(var)

    if degenerate:
        raise RelsaDataError(
            f"variables {degenerate} never deviate from baseline in the reference "
            "set, so their weight would divide by zero. Drop them, or choose a "
            "reference cohort that actually expresses the burden (the published "
            "models use the treatment group of assumed greatest severity)."
        )

    wrong_way = [
        v for v in variables if (maxsev[v] > BASELINE_PCT) != (v in turned)
    ]
    if wrong_way:
        warnings.warn(
            f"variables {wrong_way} deviate in the opposite direction to their "
            "declared directionality — check the `turned` list. A variable that "
            "only ever rises must be turned; one that only falls must not be.",
            stacklevel=2,
        )

    return ReferenceModel(
        variables=tuple(variables),
        turned=tuple(turned),
        maxsev=maxsev,
        maxdelta=maxdelta,
        n_animals=int(frame[ID_COL].nunique()),
        n_rows=int(len(frame)),
        label=label,
        baseline_time=(
            None
            if baseline_time is None
            else (float(baseline_time) if np.isscalar(baseline_time) else [float(t) for t in baseline_time])  # type: ignore[arg-type]
        ),
    )


# --------------------------------------------------------------------------- #
# score
# --------------------------------------------------------------------------- #
def relsa_weights(
    frame: pd.DataFrame,
    reference: ReferenceModel,
    drop: Sequence[str] = (),
    round_digits: int | None = 2,
) -> pd.DataFrame:
    """Per-variable RELSA weights (RW) for every animal and time point.

    Rounding to two decimals is the R package's behaviour and is applied to the
    deltas and to the weights, before the root-mean-square. Pass
    ``round_digits=None`` for full precision (scores then differ from R in the
    third decimal).
    """
    if set(drop) - set(reference.variables):
        raise RelsaDataError("drop contains unknown reference variables")
    used = [v for v in reference.variables if v not in set(drop)]
    if not used:
        raise RelsaDataError("every reference variable was dropped")
    missing = [v for v in used if v not in frame.columns]
    if missing:
        raise RelsaDataError(
            f"variables {missing} are in the reference model but not in the data. "
            "The test set must carry the same variable names as the reference."
        )
    validate(frame, used)

    out = frame[[ID_COL, TIME_COL]].copy()
    for var in used:
        values = pd.to_numeric(frame[var], errors="coerce").to_numpy(dtype=float)
        delta = (
            values - BASELINE_PCT if var in reference.turned else BASELINE_PCT - values
        )
        delta = np.where(np.isfinite(delta), np.clip(delta, 0.0, None), np.nan)
        if round_digits is not None:
            delta = np.round(delta, round_digits)
        weight = delta / reference.maxdelta[var]
        if round_digits is not None:
            weight = np.round(weight, round_digits)
        out[var] = weight
    return out


def _warn_on_composition_change(scored: pd.DataFrame, used: Sequence[str]) -> None:
    """Warn when the set of available variables changes along an animal's trajectory.

    RELSA averages over whichever variables were measured, so a variable that
    appears or disappears mid-trajectory moves the score even when the animal's
    state is unchanged. In the published sepsis data, body weight is recorded
    only on the day of euthanasia; including it drops that animal's endpoint
    score from 0.93 to 0.83 purely by changing the mean's composition. Score the
    variables that are measured throughout, and keep the rest as separate
    endpoint criteria.
    """
    offenders: list[str] = []
    for animal, block in scored.groupby(ID_COL, sort=False):
        present = block[list(used)].notna()
        signatures = {tuple(row) for row in present.itertuples(index=False)}
        signatures.discard(tuple([False] * len(used)))  # fully missing rows are fine
        if len(signatures) > 1:
            varying = [
                var for var in used if present[var].nunique(dropna=False) > 1
            ]
            offenders.append(f"{animal}: {', '.join(varying)}")
    if offenders:
        warnings.warn(
            "the set of measured variables changes across time points, so RELSA "
            "scores along these trajectories are not strictly comparable — a "
            "variable appearing or disappearing shifts the score by itself: "
            + "; ".join(offenders[:5])
            + ("..." if len(offenders) > 5 else ""),
            stacklevel=3,
        )


def relsa_scores(
    frame: pd.DataFrame,
    reference: ReferenceModel,
    drop: Sequence[str] = (),
    round_digits: int | None = 2,
    keep_meta: bool = True,
) -> pd.DataFrame:
    """RELSA score per animal per time point, with the weights that produced it.

    Returns ``id``, ``time``, any metadata columns, one column per variable
    holding its weight, ``n_vars`` (variables available at that time point), and
    ``relsa``. Rows where every variable is missing get ``relsa = NaN``.
    """
    weights = relsa_weights(frame, reference, drop=drop, round_digits=round_digits)
    used = [c for c in weights.columns if c not in (ID_COL, TIME_COL)]

    matrix = weights[used].to_numpy(dtype=float)
    available = np.isfinite(matrix).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean_square = np.nansum(matrix**2, axis=1) / available
    score = np.sqrt(mean_square)
    score = np.where(available == 0, np.nan, score)
    if round_digits is not None:
        score = np.round(score, round_digits)

    out = weights.copy()
    out["n_vars"] = available
    out["relsa"] = score

    _warn_on_composition_change(out, used)

    if keep_meta:
        meta = [c for c in ("treatment", "condition") if c in frame.columns]
        if meta:
            labels = frame[[ID_COL, TIME_COL, *meta]]
            out = out.merge(labels, on=[ID_COL, TIME_COL], how="left")
            order = [ID_COL, TIME_COL, *meta, *used, "n_vars", "relsa"]
            out = out[order]
    return out


def prepare(
    frame: pd.DataFrame,
    normalize: Sequence[str] = (),
    baseline_time: float | Sequence[float] | None = None,
) -> pd.DataFrame:
    """Normalize the named variables to each animal's own baseline (= 100%).

    Variables *not* named are left untouched — that is the RELSA convention and
    it matters: body-weight change (bwc) and scores mapped with
    ``score_to_percent`` already sit on the percent scale, and normalizing baseline-100 values again is redundant and can change the
    anchor if a different baseline window is selected.
    """
    if not normalize:
        return frame.copy()
    return percent_of_baseline(frame, list(normalize), baseline_time=baseline_time)


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def _filter_group(frame: pd.DataFrame, pairs: Sequence[str]) -> pd.DataFrame:
    for pair in pairs:
        if "=" not in pair:
            raise SystemExit(f"--reference-group expects col=value, got {pair!r}")
        col, value = pair.split("=", 1)
        if col not in frame.columns:
            raise SystemExit(f"--reference-group column {col!r} not in data")
        frame = frame[frame[col].astype(str) == value]
        if frame.empty:
            raise SystemExit(f"--reference-group {pair!r} selected no rows")
    return frame


def _parse_score_scale(spec: str, frame: pd.DataFrame) -> tuple[str, tuple[float, float]]:
    """Parse ``COL=MAX`` or ``COL=MAX:BASELINE`` from --score-scale."""
    if "=" not in spec:
        raise SystemExit(f"--score-scale expects COL=MAX[:BASELINE], got {spec!r}")
    column, bounds = spec.split("=", 1)
    if column not in frame.columns:
        raise SystemExit(f"--score-scale column {column!r} not in data")
    parts = bounds.split(":")
    if len(parts) > 2:
        raise SystemExit("--score-scale accepts exactly MAX or MAX:BASELINE")
    try:
        max_score = float(parts[0])
        baseline = float(parts[1]) if len(parts) > 1 else 0.0
    except ValueError:
        raise SystemExit(f"--score-scale bounds must be numeric, got {bounds!r}") from None
    return column, (max_score, baseline)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Compute RELSA severity scores for a RELSA-format table.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("data", help="CSV/TSV in RELSA long format (id, time, variables)")
    parser.add_argument(
        "--variables",
        help="comma-separated variables to score (default: every measurement column)",
    )
    parser.add_argument(
        "--turned",
        help="comma-separated variables that RISE under worsening severity "
        "(clinical scores, biomarkers, fever, tachycardia)",
    )
    parser.add_argument(
        "--normalize",
        help="comma-separated variables to divide by their own baseline; omit any "
        "variable already on a percent scale (bwc, mapped scores)",
    )
    parser.add_argument(
        "--score-scale",
        action="append",
        default=[],
        metavar="COL=MAX[:BASELINE]",
        help="map an ordinal severity score onto the percent scale, where MAX is "
        "the worst possible score and BASELINE the healthy one (default 0). "
        "Required for scores whose baseline is 0, which cannot be ratio-normalized. "
        "Implies the variable is turned and not normalized. Repeatable.",
    )
    parser.add_argument(
        "--baseline-time",
        help="time value(s) defining the baseline, comma-separated to average a "
        "window (default: each animal's first time point)",
    )
    parser.add_argument(
        "--reference-group",
        action="append",
        default=[],
        metavar="COL=VALUE",
        help="restrict the reference set, repeatable (e.g. treatment=CLP)",
    )
    parser.add_argument(
        "--reference-data",
        help="separate table for the reference set (default: the same file)",
    )
    parser.add_argument(
        "--load-reference", help="reuse a reference model saved by --save-reference"
    )
    parser.add_argument("--save-reference", help="write the reference model to JSON")
    parser.add_argument("--drop", help="comma-separated variables to exclude from scoring")
    parser.add_argument(
        "--full-precision",
        action="store_true",
        help="skip the 2-decimal rounding the R package applies",
    )
    parser.add_argument("--out", help="write scores to this CSV (default: stdout)")
    parser.add_argument("--id-col", default=ID_COL)
    parser.add_argument("--time-col", help="name of the time column, if not auto-detected")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    digits = None if args.full_precision else 2

    reference = ReferenceModel.from_json(args.load_reference) if args.load_reference else None
    if reference is not None and (args.reference_data or args.reference_group):
        raise SystemExit("--load-reference cannot be combined with reference selection")
    saved = reference.preprocessing if reference is not None else None
    if saved:
        supplied = {
            "normalize": parse_list(args.normalize) if args.normalize is not None else None,
            "score_scale": args.score_scale or None,
            "baseline_time": args.baseline_time,
        }
        for key, value in supplied.items():
            if value is not None and value != saved[key]:
                raise SystemExit(f"{key} conflicts with the saved preprocessing contract")
        if args.full_precision and saved["round_digits"] is not None:
            raise SystemExit("--full-precision conflicts with the saved reference")
        normalize = saved["normalize"]
        score_specs = saved["score_scale"]
        baseline_spec = saved["baseline_time"]
        digits = saved["round_digits"]
    else:
        normalize = parse_list(args.normalize)
        score_specs = args.score_scale
        baseline_spec = args.baseline_time
        if reference is not None:
            warnings.warn("legacy reference has no preprocessing contract; explicitly repeat "
                          "the original normalization and score mappings", stacklevel=2)
    frame = read_relsa_table(args.data, id_col=args.id_col, time_col=args.time_col)
    variables = parse_list(args.variables) or (list(reference.variables) if reference else variable_columns(frame))
    if reference and tuple(variables) != reference.variables:
        raise SystemExit("--variables conflicts with the loaded reference")
    turned = parse_list(args.turned) if args.turned is not None else (list(reference.turned) if reference else [])
    baseline_time: float | list[float] | None = None
    if baseline_spec:
        times = [float(t) for t in parse_list(baseline_spec)]
        baseline_time = times[0] if len(times) == 1 else times

    def transform(raw: pd.DataFrame) -> pd.DataFrame:
        result = raw.copy()
        for spec in score_specs:
            column, bounds = _parse_score_scale(spec, result)
            result[column] = score_to_percent(result[column], *bounds)
        return prepare(result, normalize=normalize, baseline_time=baseline_time)

    for spec in score_specs:
        column, _ = _parse_score_scale(spec, frame)
        if column not in turned:
            turned.append(column)
        if column in normalize:
            normalize = [v for v in normalize if v != column]
        if column not in variables:
            variables.append(column)
    if reference and set(turned) != set(reference.turned):
        raise SystemExit("--turned conflicts with the loaded reference")
    if set(normalize) - set(variables):
        raise SystemExit("--normalize contains unscored variables")
    validate(frame, variables)
    prepared = transform(frame)
    if reference is None:
        ref_frame = transform(read_relsa_table(args.reference_data, id_col=args.id_col,
                                              time_col=args.time_col)) if args.reference_data else prepared
        ref_frame = _filter_group(ref_frame, args.reference_group)
        label = args.reference_data or args.data
        if args.reference_group:
            label = f"{label} [{', '.join(args.reference_group)}]"
        reference = build_reference(ref_frame, variables=variables, turned=turned,
                                    baseline_time=baseline_time, label=label)
        reference.preprocessing = {
            "normalize": normalize, "score_scale": score_specs,
            "baseline_time": baseline_spec, "round_digits": digits,
        }
    if args.save_reference:
        reference.to_json(args.save_reference)

    print(reference.describe(), file=sys.stderr)

    scores = relsa_scores(
        prepared, reference, drop=parse_list(args.drop), round_digits=digits
    )
    if args.out:
        scores.to_csv(args.out, index=False)
        print(f"wrote {len(scores)} rows to {args.out}", file=sys.stderr)
    else:
        scores.to_csv(sys.stdout, index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````
