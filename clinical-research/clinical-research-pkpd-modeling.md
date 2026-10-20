---
name: clinical-research-pkpd-modeling
description: "Pharmacokinetic and pharmacodynamic modelling and simulation - non-compartmental analysis, compartmental and population PK, PK/PD and exposure-response, TMDD, PBPK orientation, bioequivalence, allometric scaling and first-in-human dose, drug interaction prediction, and Bayesian therapeutic drug monitoring. Use when analysing concentration-time data, deriving exposure metrics, fitting PK or PD models, or evaluating dosing regimens. Triggers include \"pharmacokinetics\", \"pharmacodynamics\", \"PK/PD\", \"NCA\", \"non-compartmental\", \"AUC\", \"Cmax\", \"lambda z\", \"half-life\", \"clearance\", \"volume of distribution\", \"compartmental model\", \"population PK\", \"popPK\", \"NONMEM\", \"nlmixr2\", \"Pharmpy\", \"Monolix\", \"exposure-response\", \"Emax\", \"EC50\", \"indirect response\", \"effect compartment\", \"TMDD\", \"PBPK\", \"bioequivalence\", \"RSABE\", \"ABEL\", \"allometric scaling\", \"first-in-human\", \"MABEL\", \"drug-drug interaction\", \"DDI\", \"ICH M12\", \"concentration-QTc\", \"therapeutic drug monitoring\", \"MIPD\", and \"dosing regimen\"."
relations: "cheminformatics-pytdc, clinical-research-clinical-decision-support, regulatory-analytical-method-validation"
metadata:
  category: "clinical-research"
  display-name: "Pharmacokinetic and Pharmacodynamic Modelling"
  source-file: "clinical-research/clinical-research-pkpd-modeling.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Pharmacokinetic and pharmacodynamic modelling and simulation - non-compartmental analysis, compartmental and population PK, PK/PD and exposure-response, TMDD, PBPK orientation, bioequivalence, allometric scaling and…"
---

# Pharmacokinetic and Pharmacodynamic Modelling

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize clinical-research-pkpd-modeling --output /tmp/clinical-research-pkpd-modeling-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for concentration-time analysis, structural and population PK workflows, exposure-response,
regimen simulation, bioequivalence planning, DDI screening, and research TDM calculations.
Version 2.0 rejects unsupported replicate/scaled BE and oral/infusion closed-form summaries;
model-target dose and lowest-HED output labels replace clinical recommendation labels.
This skill computes exploratory quantities and documents assumptions; it does not establish
clinical safety, recommend a patient dose, or certify a regulatory submission.

## Fix the question and conventions first

1. Record the analyte (free/total drug, metabolite or complex), matrix, dose history, actual times,
   units, population, and assay/LLOQ. With dose in mg, volume in L and time in h, concentrations
   are mg/L and CL is L/h. Convert before fitting; mg/L equals micrograms/mL, not ng/mL.
2. Pre-specify the exposure metric: AUC(0-t), AUC(0-inf), and steady-state AUC(0-tau) differ.
   State BLQ handling, missing-data rules, terminal selection and observed/predicted Clast.
3. Separate structural, residual-variability and covariate models. Convergence and a small residual
   sum of squares do not establish identifiability. Inspect sensitivity rank, local uncertainty,
   correlations, plausible bounds, multiple starts and profile likelihoods when needed.
4. Match validation to intended use. Analytical recovery and synthetic tests verify numerical
   behavior; they do not validate a model in a patient population or establish clinical evidence.

## Environment and output

The bundled scripts were exercised with NumPy 2.5.3 and SciPy 1.18.1 on Python 3.13.
Use an isolated environment; no network, credentials or proprietary engine is needed at runtime.

```bash
cd scripts
```

All scripts accept `--format table|tsv|json`. Table/TSV data go to stdout and notes/findings to
stderr; JSON includes all four components on stdout and uses `null` for unavailable diagnostics.
Exit 0 means no findings, 1 means findings, and 2 means invalid input. Dataset validation defaults
to failing on errors; `--strict` also fails on warnings. Inspect findings even when exit 0.

Commands below using CSV inputs are invocation templates; supply the indicated columns and a
suitable study design. Tests under `tests/pkpd-modeling/` execute the numerical paths with small
synthetic fixtures. Do not copy the illustrative doses or targets into clinical care.

## Workflow

### 1. Non-compartmental analysis

```bash
python3 nca.py -i profile.csv --dose 100 --route extravascular --partial-auc 0-24
```

Input: `id,time,conc` (id optional), plus optional `dose,tau,tinf,blq`. Times must be non-negative
and distinct per profile. `BLQ`, `<LLOQ`, a blank concentration, or `blq=1` invokes the chosen
BLQ convention; blanks are therefore not a general missing-sample code. Preprocess missing
samples separately. `--blq-rule zero|half-lloq|missing` applies globally, not separately by position.

Choose `--auc-method linear|linup-logdown|log`. The log rule accepts positive increasing or
decreasing endpoints, with linear fallback for zeros/equal values. AUC starts at the first
retained sample; no dose-time extrapolation is added. Late first draws therefore bias reported
CL/volume; inspect the finding. Partial AUC boundaries must be within the sampled range.

The helper's automatic lambda_z selection extends backwards from at least three positive,
non-BLQ points strictly after Tmax, keeping a larger window only when adjusted R² improves by
more than 0.0001. This is **not Phoenix Best Fit**, which favors longer windows within its
0.0001 tolerance. Manual windows also require at least three post-Tmax points and a declining
slope. An IV bolus C0 could be eligible in other software; this helper deliberately excludes Tmax.

Inspect the selected time range, span in half-lives, residuals and percent extrapolation. The
20% extrapolation, 0.8 adjusted R² and two-half-life flags are screening conventions, not universal
acceptance rules. For a manual tail ending early, predicted Clast is evaluated at the actual last
quantifiable time. Report AUCinf_obs or AUCinf_pred explicitly.

`--tau` requires a sampled single interval [0,tau] and assumes demonstrated steady state. It
reports AUCtau, Cavg and CLss(/F), withholds single-dose AUCinf/CL/Vz/Vss, and emits a finding
about that assumption. A good terminal regression cannot demonstrate steady state by itself.
See [NCA conventions](#resource-c86e9bfb91f4b49e) and [report checklist](#resource-c77a7045dc09c539).

### 2. Individual compartmental fitting

```bash
python3 fit_compartmental.py -i profile.csv --dose 500 --route iv-bolus --compare 1cmt,2cmt,3cmt
```

Input: `time,conc`, optional `id` for separate individual fits. This is not NLME estimation.
Oral fits identify apparent CL/F and volumes/F; F cannot be separated without external information.
Positive parameters are fitted on the log scale. The default `1/y2` uses observed concentrations
and can bias estimates when noisy low observations receive extreme weight. Compare against
`uniform`/other justified fixed weights; prediction-dependent WLS options are rejected because
the omitted variance-normalization term is needed for a full likelihood.

The weighted-SSR AIC/BIC scores are conditional on the same records and fixed weights. The
compartment F p-values are exploratory: an absent compartment lies on a boundary with nuisance
parameters unidentified, so a nominal F test is not a confirmatory compartment-selection rule.
Prefer residual inspection, physiological plausibility, sensitivity/profile checks and suitable
bootstrap or simulation-based comparisons. Rank-deficient fits cannot return reliable covariance.

Nonrandom residual signs can reflect structure, serial dependence or timing errors. A runs test
does not identify the cause. The local Gauss-Newton intervals are not profile likelihoods.
See [structural models](#resource-9dd0d00d00e5b8c6).

### 3. Population PK

```bash
python3 check_popk_dataset.py -i nmdata.csv --covariates WT,CRCL --time-varying WT
```

Keep numeric IDs contiguous, preserve actual event order, and use TIME from a common subject or
occasion origin, with TAD as a separate derived variable. Do not reset TIME after each dose.
NONMEM `RATE=-1` uses modelled **rate** Rn; `RATE=-2` uses modelled **duration** Dn.
A constant steady-state infusion (AMT=0, positive RATE, SS) is an exception to positive-II rules.

Never rely on nonnumeric DV parsing to encode censoring. Use a numeric DV plus BLQ/LLOQ flags
and a likelihood specified in the model. Same-time pre-dose observations belong before the dose;
post-dose observations after it. Do not invent small offsets to conceal unknown event order.

The checker is a partial schema/sanity check, not an NM-TRAN emulator. Advanced SS/MDV/reset,
placebo or pure PD datasets need model-specific review. Use NONMEM, Monolix, nlmixr2 or another
qualified NLME engine for estimation, not the individual least-squares helper.
See [population PK](#resource-8ed6defccd73119f), [dataset standards](#resource-3c54ff777cab92be)
and [analysis plan](#resource-9851657697a17611).

### 4. Regimen simulation

```bash
python3 simulate_regimen.py --cl 5 --v 40 --dose 500 --interval 12 --n-doses 10 --steady-state
python3 simulate_regimen.py --cl 5 --v 40 --dose 500 --interval 12 --n-doses 10 --simulate 2000 --omega-cl 0.35 --omega-v 0.25 --target-trough 4
```

Linear time-invariant PK permits superposition; Michaelis-Menten PK requires ODE integration.
Dose events and infusion boundaries split the ODE solve. Nonlinear lag and mixed-route inputs are
not implemented. Closed-form `--steady-state` and `--compare` currently accept IV bolus only;
simulate oral/infusion regimens with their actual ka/F/duration and check convergence across cycles.
The simulated final interval is not necessarily steady state.

Monte Carlo omega inputs are CV fractions, transformed internally to log SDs; CL and V draws are
independent. TDM's omega inputs, by contrast, are log SDs. Target attainment depends on the target,
population model, correlations, covariates, parameter uncertainty and between-occasion variation.
Omitted variability can raise or lower attainment. Assay noise is not true-exposure variability.

### 5. Exposure-response and QT

```bash
python3 exposure_response.py --emax -i er.csv --sigmoid
python3 exposure_response.py --cqtc -i qt.csv --cmax 250
```

Input: `exposure,response`. Emax fits flag an unobserved plateau and deficient covariance.
Logistic fits require both outcomes, exposure variation and no complete/quasi-complete separation.
These are independent-observation models; repeated samples need a suitable joint/mixed model.
Exposure is observational even within a randomized-dose study: assess clearance/prognosis
confounding, time-varying exposure and the exposure-estimation uncertainty.

C-QTc input must already be placebo-corrected change from baseline. The screening model reports
a two-sided 90% CI at the specified exposure; an upper bound **below** 10 ms is the relevant
E14 exclusion criterion, together with adequate design, exposure coverage and model assessment.
An ordinary regression is not sufficient for a regulatory repeated-measures analysis, and does
not establish absence of arrhythmic risk. See [PD/ER](#resource-297e212dccd033e8).

### 6. Bioequivalence

```bash
python3 bioequivalence.py -i be.csv --design 2x2 --metric AUC
python3 bioequivalence.py --power --cv 0.30 --gmr 0.95 --target-power 0.80
```

Input: `subject,sequence,period,treatment,value`; 2x2 needs complete RT/TR sequences, periods 1/2,
and exactly one T and one R per subject. Parallel ABE needs one independent value per subject.
Limits are prespecified; `--nti` only changes limits and does not implement FDA NTI analysis.

Replicate/reference-scaled analysis and replicate power are rejected by this helper. They need
period/sequence-adjusted reference variance, treatment contrasts and design-specific covariance.
Use FDA's May 2026 statistical BE guidance and validated design-specific software (e.g. replicateBE,
PowerTOST); averaging subject replicates does not remove arbitrary period effects.
The retained scalar ABEL/RSABE functions are arithmetic aids, not an analysis of raw replicate data.

For a balanced 2x2, CV 0.30, GMR 0.95 and 80% power, the numerical power calculation gives N=40
evaluable subjects. It uses a finite quantile grid, not an exact Owen-Q routine. Check sensitivity
to CV/GMR and inflate for dropout. See [BE guidance](#resource-845d29a446c4290f).

### 7. Scaling and first-in-human orientation

```bash
python3 allometry_and_fih.py --scale --cl 5 --volume 40 --weight-from 70 --weight-to 6 --pma-weeks 44
python3 allometry_and_fih.py --fih --noael rat=50,dog=10 --safety-factor 10
```

Size and maturation are separate, but neither fixed allometry nor a generic maturation curve is
valid for every drug. The default TM50/Hill values are illustrative; justify pathway-specific
ontogeny, organ function and reference-population maturity. Volume may need developmental
covariates even though this helper applies its maturation multiplier to clearance only.

NOAEL/Km/safety-factor arithmetic gives an illustrative MRSD. Clinical starting-dose selection
integrates species relevance, exposure, pharmacologically active dose, MABEL and uncertainty.
`--mabel` only inverts a simple Emax/equilibrium occupancy curve and returns a **dose rate**.
Functional EC50 is not generally a binding Kd; concentration times CL is amount/time, not an initial
bolus dose. See [special populations](#resource-58e54b8b5e8712de).

### 8. Drug interaction screening

```bash
python3 ddi_static.py --basic --ki 0.5 --imax 2 --fu 0.05 --dose 0.4
python3 ddi_static.py --msm --ki 0.5 --imax 2 --fu 0.05 --dose 0.4 --fm 0.9 --fg 0.7
```

Use matched amount/L units: for micromolar concentrations give dose in micromoles. Ki/KI/EC50 and
transporter IC50 must use the appropriate **unbound** assay basis. ka, kinact and kdeg are per min;
hepatic flow 97 L/h and enterocyte flow 18 L/h are fixed illustrative adult defaults.

ICH M12: TDI uses **5 × Cmax,u**; induction's basic kinetic model uses 10 × Cmax,u. OAT1/3/OCT2
use 0.1; MATE1/2-K and systemic P-gp/BCRP use 0.02; intestinal oral P-gp/BCRP uses dose/250 mL
with ratio cutoff 10. Select `--transporter renal|mate|systemic-efflux|intestinal|hepatic-uptake`.
Measured fu <0.01 requires demonstrated reliability; otherwise the CLI uses 0.01. Use
`--fu-validated` only with that evidence.

The MSM uses inlet/enterocyte concentrations, not the basic model's luminal concentration. Its
combined inhibition ceiling is 1/[(1-fm)Fg]; 1/(1-fm) is the hepatic component alone. Investigate
inhibition and induction separately as well as jointly to avoid cancellation masking a risk.
Outputs are conditional screening results; negative signals do not rule out mechanisms outside
the model or compensate for uncertain inputs. See [DDI/QT](#resource-7c56ea0f6c6b980a).

### 9. Research therapeutic drug monitoring

```bash
python3 tdm_bayes.py --model vancomycin-adult --weight 80 --crcl 75 --dose 1500 --interval 12 --doses-given 20 --level 18.2@11.5 --level 42@2 --target-auc24 500
```

Levels are concentration@hours after the latest dose **start**. The helper assumes identical,
evenly spaced IV doses; default 20 doses does not establish steady state. It cannot represent
missed doses, changing renal function or irregular dose history. Use a suitable event-based model.

MAP estimation combines the prior with a Gaussian likelihood including its log-variance term.
One concentration cannot identify CL and V independently; the prior supplies missing information.
The bundled vancomycin prior is explicitly illustrative. Output has no posterior interval and
must not be described as a validated individualized dose recommendation. The model-target dose
calculation is separate from the clinical choice. The 400–600 target is total-drug AUC24 in
mg·h/L for serious MRSA with assumed broth-microdilution MIC 1 mg/L, not a universal free-AUC target.
See [antimicrobial/TDM](#resource-71b3c7f8447d5868).

## Software, provenance and specialist references

Pharmpy 2.2.0 transformations were executed locally; it requires Python >=3.12 (excluding 3.14.1).
`set_unit` became `annotate_unit`; transformations return new models and must be assigned.
Licensed NONMEM/Monolix and R/PBPK workflows are documentation-verified orientation, not executed
clinical workflows. ICH M13B is now EMA Step 5 (adopted September 2026, effective March 2027), and
M15 is effective in the EU from July 2026. Check regional implementation for each intended use.

- [Software ecosystem](#resource-efc540fc5f2f2aa2) and [source ledger](#resource-54460c2a3ad756be)
- [Regulatory guidance](#resource-bb6f0f7b5c6a5a9f)
- [TMDD and biologics](#resource-f05d7ba8c18a0b24): analyte mapping and identifiability
- [PBPK](#resource-5ee7fb59602558fe): context of use, model verification and sensitivity analysis


## Runtime notes

### Environment and dependencies

Requires Python 3.12+ with NumPy 2+ and SciPy. No network access and no proprietary software. The estimation tools this skill orients you towards (NONMEM, Monolix, Phoenix, Simcyp, GastroPlus) are licensed separately and are never invoked by these scripts.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/nca-reporting-checklist.md`](#resource-c77a7045dc09c539)
- [`assets/popk-analysis-plan.md`](#resource-9851657697a17611)
- [`references/antimicrobial-and-tdm.md`](#resource-71b3c7f8447d5868)
- [`references/bioequivalence.md`](#resource-845d29a446c4290f)
- [`references/dataset-standards.md`](#resource-3c54ff777cab92be)
- [`references/ddi-and-qt.md`](#resource-7c56ea0f6c6b980a)
- [`references/nca-conventions.md`](#resource-c86e9bfb91f4b49e)
- [`references/pbpk.md`](#resource-5ee7fb59602558fe)
- [`references/pd-and-exposure-response.md`](#resource-297e212dccd033e8)
- [`references/population-pk.md`](#resource-8ed6defccd73119f)
- [`references/regulatory-guidance.md`](#resource-bb6f0f7b5c6a5a9f)
- [`references/software-ecosystem.md`](#resource-efc540fc5f2f2aa2)
- [`references/source-ledger.md`](#resource-54460c2a3ad756be)
- [`references/special-populations.md`](#resource-58e54b8b5e8712de)
- [`references/structural-models.md`](#resource-9dd0d00d00e5b8c6)
- [`references/tmdd-and-biologics.md`](#resource-f05d7ba8c18a0b24)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/_models.py`](#resource-a42e87a4e4d4e06b)
- [`scripts/allometry_and_fih.py`](#resource-1832f2191e5674d7)
- [`scripts/bioequivalence.py`](#resource-165fef1c775c3660)
- [`scripts/check_popk_dataset.py`](#resource-f94d09c76ba2687b)
- [`scripts/ddi_static.py`](#resource-add9ab467c082759)
- [`scripts/exposure_response.py`](#resource-b1f21a353e73e22e)
- [`scripts/fit_compartmental.py`](#resource-18d17e6dee23ba7d)
- [`scripts/nca.py`](#resource-9253158763bbb3d4)
- [`scripts/simulate_regimen.py`](#resource-67ca2b84ae1ce4f6)
- [`scripts/tdm_bayes.py`](#resource-ef95a2451c706d61)

<a id="resource-c77a7045dc09c539"></a>

### `assets/nca-reporting-checklist.md`

<!-- embedded-resource: {"path":"assets/nca-reporting-checklist.md","encoding":"utf-8","bytes":3572,"sha256":"1777b648b3acb5dea8812b5e6e54fa7261ac59d531c45647e83e2022920f5fa2"} -->
````markdown
# NCA reporting checklist

Record the applicable conventions and provenance below. The bundled helper uses one global BLQ
rule, so location-dependent handling requires documented preprocessing.

## The four conventions that change the answer

- [ ] **Trapezoidal rule**: linear / linear-up-log-down / log-linear
- [ ] **BLQ handling**, stated separately for each position:
  - leading (before the first quantifiable sample): [ zero / excluded ]
  - embedded: [ zero / LLOQ÷2 / excluded ]
  - trailing: [ excluded / other ]
- [ ] **Lambda_z selection**: the rule, the minimum number of points, whether Tmax was excluded, and
      the window and point count actually used **for each subject**
- [ ] **AUCinf basis**: observed Clast or predicted Clast

## Data

- [ ] Analyte, matrix, assay, LLOQ, and the bioanalytical validation report reference
- [ ] Actual elapsed times used, not nominal — and nominal times used only for grouping
- [ ] Dose actually administered per subject, including any deviations
- [ ] Records excluded, with the reason, and confirmation the criteria were set before unblinding
- [ ] Deviations in sampling time above [ ]% of the nominal time, and how they were handled

## Parameters reported

- [ ] Cmax and Tmax as **observed** values, never interpolated
- [ ] AUClast, AUCinf (both observed- and predicted-based, or one with the basis stated)
- [ ] % AUC extrapolated, per subject
- [ ] lambda_z, t½, and the number of points and time span of the terminal fit, per subject
- [ ] CL or CL/F, Vz or Vz/F — with `/F` used for every extravascular route
- [ ] Vss **only** for intravenous data
- [ ] At steady state: AUC(0-tau), Cavg, Cmin, PTF%, accumulation ratio — and **not** AUCinf
- [ ] Partial AUCs, if pre-specified, with their intervals

## Terminal-phase quality, per subject

- [ ] Adjusted r-squared of the lambda_z regression
- [ ] Span ratio (window duration ÷ t½); below 2 is a screening flag, not a universal exclusion
- [ ] % AUC extrapolated; above 20% is a screening flag, not a universal exclusion
- [ ] Number of points in the fit; flag below 3
- [ ] Subjects for whom lambda_z was not estimable, and how they were handled in the summary

## Summary statistics

- [ ] Exposure metrics (AUC, Cmax) as **geometric mean and geometric CV%**
- [ ] Tmax as **median and range**
- [ ] Arithmetic mean, SD and CV% where relevant to the estimand, with the summary basis stated
- [ ] n for each parameter, since it differs when lambda_z fails for some subjects

## Presentation

- [ ] Individual concentration-time profiles on both linear and semi-logarithmic axes
- [ ] Mean profiles with a stated rule for handling BLQ in the mean
- [ ] A table of individual parameters, not only summary statistics

## Method and provenance

- [ ] Software and version
- [ ] Units for every parameter, and confirmation that dose and concentration units are consistent
- [ ] Whether the analysis was pre-specified, and the reference to the plan
- [ ] Any deviation from the plan, with its reason

## The traps this checklist exists to catch

1. Reporting AUCinf from a truncated steady-state profile.
2. Interpolating Cmax, or reporting a mean Tmax.
3. Quoting Vz as if it were Vss, or reporting Vss from oral data.
4. Applying one BLQ rule to the test arm and another to the reference.
5. Using a summary basis that does not match the estimand or comparing incompatible summaries.
6. Summarising across subjects without saying that lambda_z failed for some of them.
7. Omitting the lambda_z window, which makes the half-life unreproducible.

````

<a id="resource-9851657697a17611"></a>

### `assets/popk-analysis-plan.md`

<!-- embedded-resource: {"path":"assets/popk-analysis-plan.md","encoding":"utf-8","bytes":5140,"sha256":"818b72fb306b9ccd511480be3aa51ec8b74466ae8e17f39912ca001cf3859c88"} -->
````markdown
# Population Pharmacokinetic Analysis Plan

> Template. Every bracketed field is a decision to make and record **before** the analysis starts.
> A plan written after the modelling is not an analysis plan, and the difference is visible to a
> reviewer.

**Study/programme:** [ ]  **Compound:** [ ]  **Plan version and date:** [ ]
**Author:** [ ]  **Reviewers:** [ ]

---

## 1. Objectives

Primary objective: [ ]

Each objective must name the decision it informs — a dose for the next study, a label statement, a
covariate adjustment, a waiver. "Characterise the population pharmacokinetics" is not an objective;
it is an activity.

Secondary objectives: [ ]

**Intended use of the model:** [ ] — regulators evaluate a model against its intended use, and the
required rigour follows from it.

## 2. Data

| Item | Specification |
| --- | --- |
| Studies included | [ ] |
| Analysis population | [ ] |
| Analyte and matrix | [ ] |
| Assay and LLOQ | [ ] (see the bioanalytical validation report) |
| Time reference | actual elapsed time from a subject/occasion origin; TAD separate |
| Dataset specification | [ reference the document ] |
| Derivation script | [ path / repository ] |

**Exclusions**, defined now and applied blind to the model:

- [ ] Records with no matching dose record
- [ ] Concentrations flagged by the bioanalytical laboratory
- [ ] Subjects with documented non-compliance
- [ ] Pre-dose concentrations in a first-dose profile above [ ]% of Cmax
- [ ] Other: [ ]

**BLQ handling:** [ M1 / M3 / other ]. Justification: [ ]. Expected BLQ fraction: [ ]%.
Prespecified sensitivity analysis for alternative censoring assumptions: [ ].

**Missing covariates:** [ imputation rule, or exclusion ]. Missingness will be tabulated before
imputation.

## 3. Software

| | |
| --- | --- |
| Estimation | [ NONMEM 7.x / Monolix / nlmixr2 ] version [ ] |
| Orchestration and post-processing | [ Pharmpy / PsN / R ] version [ ] |
| Estimation method | [ FOCE-I / SAEM followed by IMP ] |
| Environment | [ container / lockfile reference ] |

## 4. Structural model

Starting point: [ ] compartments, [ ] absorption, [ ] elimination.

Candidate structures to be evaluated: [ ]

Parameterisation is clearance-based (CL, V, Q, Vp) in all candidates.

Selection criteria: [physiological plausibility, residual patterns, uncertainty, predictive checks,
and justified model-comparison method]. Boundary parameters and unidentified nuisance parameters
can invalidate a nominal likelihood-ratio reference distribution; specify calibration/simulation
where needed. Do not replace identifiability assessment with an arbitrary RSE cutoff.

## 5. Between-subject and between-occasion variability

- IIV on: [ ] Distribution: [ exponential ]
- Correlations estimated between: [ ]
- IOV on: [ ], with an occasion defined as [ ]
- Rule for removing a variance component: [ ]

## 6. Residual error

Candidates: [ proportional / additive / combined / log-transform-both-sides ]. Separate error
models by [ study / assay / matrix ]: [ yes / no, with justification ].

## 7. Covariate model

**Covariates included a priori on mechanistic grounds, not tested:**

- Body size: allometric scaling on CL (exponent [0.75], [fixed]) and V (exponent [1.0], [fixed])
- Maturation, if paediatric subjects are included: [ function, parameters, fixed or estimated ]
- Other: [ ]

**Covariates to be evaluated:**

| Covariate | Parameter(s) | Functional form | Rationale |
| --- | --- | --- | --- |
| [ ] | [ ] | [ ] | [ ] |

**Procedure:** [ stepwise covariate modelling / full model estimation ].
If stepwise: forward inclusion at p < [0.05] (ΔOFV > 3.84), backward elimination at p < [0.001]
(ΔOFV > 10.83). Note that stepwise selection biases effect sizes upward and narrows intervals; a
full-model approach is preferred where the objective is to quantify an effect.

Clinical relevance threshold: a covariate effect is reported as relevant if it changes [ exposure
metric ] by more than [ ]% across the [5th–95th] percentile of the covariate.

## 8. Model evaluation

- Goodness-of-fit: DV vs PRED and IPRED; CWRES vs time and vs PRED; |IWRES| vs IPRED
- Eta shrinkage reported for every eta, with SD/variance convention and limitations for covariate plots
- Prediction-corrected VPC, [ n ] replicates, stratified by [ ]
- NPDE with tests of mean, variance and normality
- Parameter uncertainty by [ covariance step / bootstrap (n = ) / SIR / log-likelihood profiling ]
- Sensitivity rank, condition number with scaling, boundaries and profile checks reported

**Acceptance criteria for the final model:** [ ]

## 9. Simulations

Purpose: [ ]  Scenarios: [ ]  Replicates: [ ]  Population sampled from: [ ]
Uncertainty in fixed effects propagated: [ yes / no ]  Endpoint summarised: [ ]

## 10. Deviations

Any departure from this plan is recorded in the report with its reason and the date it was decided.
Post hoc analyses are labelled as such and reported separately from the pre-specified analysis.

---

**Approvals**

| Role | Name | Signature | Date |
| --- | --- | --- | --- |
| Author | | | |
| Reviewer | | | |
| Clinical pharmacology | | | |

````

<a id="resource-71b3c7f8447d5868"></a>

### `references/antimicrobial-and-tdm.md`

<!-- embedded-resource: {"path":"references/antimicrobial-and-tdm.md","encoding":"utf-8","bytes":3177,"sha256":"d5d1ed437fe4d6c806b17640777725834bdcf68eb1fb8f5c278df70771aaf411"} -->
````markdown
# Antimicrobial PK/PD and research TDM

## Define the target before computing attainment

A target needs the drug, organism, infection, endpoint, patient population, assay/MIC method,
exposure interval and free/total concentration basis. AUC/MIC has time units unless the convention
explicitly normalizes them; Cmax/MIC is a ratio, and fT>MIC is a time fraction or percent.
A preclinical stasis target, clinical efficacy target and toxicity threshold are different endpoints.
Do not transfer a numeric target between those settings without evidence.

For serious MRSA, the 2020 ASHP/IDSA/PIDS/SIDP vancomycin consensus recommends total-drug AUC24
400–600 mg·h/L assuming broth-microdilution MIC 1 mg/L. That is not a universal antimicrobial target,
not a free-AUC target, and not an instruction to increase exposure indefinitely with a higher MIC.
[IDSA guideline](https://www.idsociety.org/practice-guideline/vancomycin/).

## Bayesian estimation

MAP estimation combines the population prior with the observation likelihood. The local helper
uses log CL and log V normal priors (omega inputs are log SDs) and a combined Gaussian residual
model whose objective includes log variance. It reports a point estimate, not a posterior credible
interval. One level does not independently identify both CL and V; the prior can dominate.

The vancomycin-adult parameterization is illustrative, not a validated clinical population model.
Before applying any published model, check population, assay, parameter units, covariates,
renal-function equation, dosing history, external validation and relevant clinical workflow.
A numerically converged fit to one or two levels does not validate those assumptions.

## Bundled dose history and exposure

Levels are entered as concentration@hours after the latest dose start. The helper assumes identical
doses spaced by the stated interval and duration. `--doses-given 20` is a finite history, not a
steady-state guarantee. Missed doses, variable intervals, changing renal function and dialysis are
outside this implementation. Use full event-based modeling for those data.

For a linear one-compartment steady-state system, `AUC24=24*D/(CL*tau)`; peak/trough account for
infusion duration. These exact steady-state calculations are distinct from the finite-dose
concentrations used to fit observations. The model-target dose output is an amount that matches
the requested model AUC, not an individualized clinical recommendation.

## Simulation and target attainment

The simulation helper draws CL and V independently from lognormal distributions specified by CV.
Its omega convention differs from TDM's log SD. It does not propagate population-parameter
uncertainty, correlations, changing physiology or between-occasion variability. Their omission can
raise or lower attainment. Assay error affects observed levels, not the underlying true exposure.

Check multiple intervals for convergence, event-boundary behavior, reproducibility and numerical
integration tolerance. Report the fraction meeting a prespecified target together with sampling
uncertainty and model limitations; simulated attainment is not evidence of patient benefit.

````

<a id="resource-845d29a446c4290f"></a>

### `references/bioequivalence.md`

<!-- embedded-resource: {"path":"references/bioequivalence.md","encoding":"utf-8","bytes":3293,"sha256":"8c5f17ea97e3c60ab90f0c832fac4bbf2495c2be9c8fc6f6c63cfa98a6ddb320"} -->
````markdown
# Bioequivalence: design before arithmetic

## Conventional average BE

Log-transform each prespecified positive PK metric and estimate the test/reference contrast under
the actual design. Back-transform the 90% confidence interval. Conventional 80–125% limits are
not universal; select metric, design, region and product-specific guidance before analyzing data.

The helper supports complete two-period RT/TR crossover and independent parallel observations.
Crossover requires exactly one T and one R per subject, correct period/sequence labels and both
sequences. It accounts for sequence in the within-subject contrasts. Parallel analysis requires one
value per subject. Neither path handles missing-period replicate data, carryover, multiple groups,
adaptive designs or repeated independent-looking values.

## Reference scaling

Replicate BE needs a design-specific statistical model. Period/sequence-adjusted reference
variance and treatment-contrast uncertainty cannot generally be obtained by pooling each subject's
raw replicate variance or averaging repeats. The CLI therefore rejects replicate analysis and
reference scaling; it must not output a regulatory pass from those shortcuts.

FDA's May 2026 guidance replaces the 2001 statistical guidance. Appendix G supplies HVD models:
`sWR >= 0.294`, a reference-scaled upper-bound criterion and an 80–125% point-estimate constraint.
In its scalar bound, `x=estimate²-SE²` and the negative variance term's bound uses the **0.95**
chi-square quantile. The retained `rsabe_bound` helper only combines externally justified scalar
inputs; it cannot fit the required design or determine applicability. FDA NTI analysis is distinct;
`--nti` merely changes this CLI's conventional limits.
[FDA statistical guidance](https://www.fda.gov/media/163638/download).

EMA widening for eligible highly variable Cmax uses `exp(±0.760*sWR)`, capped at CVwR 50%, with
80–125% point-estimate constraints and prespecified clinical justification. It is not generic
permission to widen AUC or NTI limits. ABEL and FDA RSABE are different procedures. The scalar
`abel_limits` is arithmetic only; use a qualified design-specific implementation.
[EMA BE guideline](https://www.ema.europa.eu/en/documents/scientific-guideline/guideline-investigation-bioequivalence-rev1_en.pdf).

## Planning

Power depends on GMR, within-subject CV, allocation, design, dropout and analysis assumptions.
The bundled calculation integrates over estimated variance using a finite quantile grid. It is a
numerical approximation, not an exact Owen-Q implementation. With balanced 2x2, CV 30%, GMR 0.95
and target power 80%, it returns N=40 evaluable participants in synthetic checks. Probe sensitivity,
then independently check the intended design using [PowerTOST](https://cran.r-project.org/web/packages/PowerTOST/vignettes/vignette.html).

## Current harmonization boundary

ICH M13A concerns immediate-release solid oral products; EU implementation began 25  January 2025.
Regional provisions for replicate and NTI studies still require attention. M13B is now EMA Step 5,
adopted  September 2026 with effect  March 2027; it concerns additional-strength biowaivers, not HVD
statistics. M13C remains under development. See [regulatory guidance](regulatory-guidance.md).

````

<a id="resource-3c54ff777cab92be"></a>

### `references/dataset-standards.md`

<!-- embedded-resource: {"path":"references/dataset-standards.md","encoding":"utf-8","bytes":3328,"sha256":"186b07e11132cf028e2c132cc8141cabfaab50f95eb40acc0dc867a73acf96bd"} -->
````markdown
# Population PK event data

## Preserve event meaning

Keep one record per event/observation with numeric ID and a time basis interpretable across the
complete subject history. TIME generally advances from a subject/occasion origin; TAD is separate.
NONMEM reset events (EVID 3/4) can restart the model/time; do not treat every dose as a reset.
IDs must remain contiguous in the file. Sorting by TIME alone can corrupt tied-event order.

| Field | Meaning and common checks |
| --- | --- |
| ID | Numeric subject identifier in NONMEM; do not concatenate discontinuous blocks silently |
| TIME | Actual event time; units consistent with CL, Q, ka and infusion rate |
| DV | Numeric observation when MDV=0; missing placeholders only under declared semantics |
| EVID | 0 observation, 1 dose, 2 other, 3 reset, 4 reset+dose (ordinary cases) |
| MDV | Whether DV contributes to likelihood; advanced values are engine-specific |
| AMT | Amount administered, with stated units and input compartment |
| RATE | 0 bolus; positive infusion rate; -1 modeled rate Rn; -2 modeled duration Dn |
| II/ADDL | Interval and additional doses; ADDL requires a meaningful positive interval |
| SS | Engine-specific steady-state instruction; does not prove real-world steady state |
| CMT | Model compartment, not an assay or analyte label |
| BLQ/LLOQ | Separate censoring indicator and assay threshold |

For an ongoing constant steady-state infusion, SS with AMT=0 and positive RATE uses II=0;
a blanket rule requiring AMT>0 and II>0 would reject valid data. Other advanced dosing conventions
must be checked against the installed engine manual. NONMEM was not run in this refresh.
[Vendor platform and documentation access](https://www.iconplc.com/solutions/technologies/nonmem).

## Ordering and missingness

A pre-dose sample belongs before the same-time dose; a post-dose sample belongs after it. Infer
order from collection/administration records, not an arbitrary epsilon. The checker cannot resolve
unknown order. Do not invent dose history from nominal schedules when actual doses are available.

Nonnumeric DV is not a safe representation of BLQ. Use documented numeric placeholders plus
censoring flags and a model likelihood. The parser's treatment of tokens depends on engine/data
configuration; there is no universal guarantee that text becomes zero. Genuine missing samples,
BLQ observations and data excluded for a prespecified reason are separate categories.

Carry units and provenance for covariates (weight, age, renal function estimate, genotype).
Time-varying weight or organ function should not silently become baseline constants. Renal
estimates in mL/min and mL/min/1.73m² are not interchangeable; record the equation and indexing.

## What the bundled checker establishes

`check_popk_dataset.py` checks common row consistency, finite numeric values, subject blocks,
time/reset ordering, dosing fields, observation count, covariates and duplicate/tied records.
It is not an NM-TRAN validator, dose reconstruction engine, censoring-likelihood check or proof that
a particular control stream interprets the data correctly. Pure PD, placebo, multi-analyte and
advanced dosing workflows need a tailored schema. Keep the derivation code and compare model
predictions around event boundaries using an independent simple case.

````

<a id="resource-7c56ea0f6c6b980a"></a>

### `references/ddi-and-qt.md`

<!-- embedded-resource: {"path":"references/ddi-and-qt.md","encoding":"utf-8","bytes":3054,"sha256":"7ba492eac23455a18eb9e13f017068cbf873245bd0c6cc6db2ee7fca123f782d"} -->
````markdown
# DDI screening and concentration-QTc

## ICH M12 basic models

Use the current [M12 guideline](https://www.pmda.go.jp/files/000268574.pdf), with measured inputs,
units and assay binding basis recorded. A positive screen calls for further evaluation; it is not a
predicted clinical effect size. A negative screen does not exclude unmodeled mechanisms.

| Mechanism | Quantity | Screening trigger |
| --- | --- | --- |
| Reversible CYP | `1+Cmax,u/Ki,u` | >=1.02 |
| Oral gut CYP | `1+(dose/0.25L)/Ki,u` | >=11 |
| Time-dependent inhibition | `1+(kinact*I/(KI,u+I))/kdeg`, I=5*Cmax,u | >=1.25 |
| Kinetic induction | `1/(1+Emax*I/(EC50,u+I))`, I=10*Cmax,u | <=0.8 |
| OAT1/3, OCT2 | `Cmax,u/IC50,u` | >=0.1 |
| MATE1/2-K; systemic P-gp/BCRP | `Cmax,u/IC50,u` | >=0.02 |
| Intestinal P-gp/BCRP, oral | `(dose/0.25L)/IC50` | >=10 |
| OATP1B1/1B3 | `Iin,max,u/IC50,u` | >=0.1 |

Induction also requires interpretation of the experimental mRNA concentration-response evidence;
the kinetic formula alone is not a complete induction assessment. For measured plasma fu<0.01,
use 0.01 unless reliability at the low fraction has been demonstrated.

## Mechanistic static model and units

The CLI's ka is per minute and Qh=97 L/hour, so multiply ka by 60 before combining them.
`Ih=fu*(Cmax+Fa*Fg*ka_hour*dose/(Qh*RB))`; `Ig=Fa*ka_hour*dose/Qen`, Qen=18 L/hour.
These inlet/enterocyte values differ from basic luminal `dose/0.25L`.
Dose must use the same amount unit as concentration times liters (micromolar -> micromoles).
The model separates hepatic/gut reversible inhibition, inactivation and induction:

```
AUCR = 1/(Ag*Bg*Cg*(1-Fg)+Fg) / (Ah*Bh*Ch*fm + 1-fm)
```

Its full-inhibition ceiling is `1/((1-fm)*Fg)`, while `1/(1-fm)` is hepatic only. Run inhibition
alone, induction alone and combined so cancellation cannot hide a signal. This implementation
uses shared illustrative kinetic inputs and fixed adult flows; it does not implement every M12
case, metabolite contribution, transporter-enzyme coupling or time-dependent dosing profile.
Escalate to qualified PBPK/clinical evaluation when the question needs those features.

## QT concentration-response

The CLI regresses supplied placebo-corrected change from baseline QTc on concentration and reports
a two-sided 90% CI at a specified exposure. Verify correction, units, timing, delayed effects,
linearity, range coverage and influence. It assumes independent observations and is not the mixed
model normally needed for repeated trial data. A nonzero intercept needs explanation, but is not
an automatic model rejection rule.

The relevant E14 exclusion threshold is an upper confidence bound **below 10 ms**, in a study with
adequate exposure/design and model assessment. A result meeting that threshold is not proof of no
arrhythmia risk. Integrated nonclinical evidence has additional best-practice requirements.
[E14/S7B Q&A](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/e14-and-s7b-clinical-and-nonclinical-evaluation-qtqtc-interval-prolongation-and-proarrhythmic).

````

<a id="resource-c86e9bfb91f4b49e"></a>

### `references/nca-conventions.md`

<!-- embedded-resource: {"path":"references/nca-conventions.md","encoding":"utf-8","bytes":3326,"sha256":"4344d0dc6dc1c86df37195ade9e55013936740581ee2cdd47ba2657a87b2c7cf"} -->
````markdown
# NCA conventions and reproducibility

## Define the estimand before integration

Record dose, analyte, matrix, actual times, concentration units, assay/LLOQ and dose history.
AUC(0-t), AUC(0-inf) after a single dose, and AUC(0-tau) at steady state are different quantities.
The helper integrates from the first retained sample and does not extrapolate to time zero.
For an IV bolus this omits early exposure if C0 was not sampled or independently estimated.

| Decision | Bundled implementation | Report |
| --- | --- | --- |
| Trapezoids | Linear, linear-up/log-down, or log for any positive unequal endpoints | Rule and zero/equal-endpoint fallback |
| BLQ | Global zero, half-LLOQ, or missing | Location-dependent preprocessing, if applied |
| Missing values | Blank concentration is treated as BLQ | Remove truly missing samples before analysis |
| Lambda_z | At least three positive non-BLQ post-Tmax points; negative slope | Selected times, count, adjusted R², span in half-lives |
| Tail | Observed and predicted Clast alternatives | Which AUCinf drove CL/F and Vz/F |
| Partial AUC | Interpolate only inside sampled bounds | Prespecified boundaries and interpolation rule |

The log-down AUC segment is `dt*(C1-C2)/log(C1/C2)`. Equal endpoints require the linear limit.
AUMC uses integration of t*C, not the trapezoidal rule on transformed log concentrations.
Sorting is explicit: NumPy's `trapezoid` integrates in the supplied order and does not sort.
[NumPy documentation](https://numpy.org/doc/stable/reference/generated/numpy.trapezoid.html).

## Terminal phase

Automatic selection begins with the last three eligible points and extends backwards only when
adjusted R² improves by more than 0.0001. This differs from Phoenix Best Fit, which favors a longer
window within its tolerance of the best score. Tmax exclusion here applies even to IV bolus.
Use a manual window when scientifically justified; it still needs three declining post-Tmax points.
A predicted Clast is evaluated at the last quantifiable time, even if the selected window ends earlier.
[Phoenix 8.4 guide](https://onlinehelp.certara.com/phoenix/8.4/responsive_html5_%21MasterPage%21/WinNonlin_Guide.pdf).

A good regression can reflect absorption-limited decline, distribution or assay artifacts rather
than elimination. Plot the fit. Screening flags (20% extrapolated AUC, adjusted R² below 0.8,
span below two half-lives) are not universal exclusion criteria. State any exclusion rule prospectively.

## Parameter identities and route

- `t_half=log(2)/lambda_z`; `AUCinf=AUClast+Clast/lambda_z`.
- Single-dose `CL=D/AUCinf` for IV, `CL/F=D/AUCinf` for extravascular input.
- `Vz=CL/lambda_z` differs from `Vss=CL*MRT`.
- IV infusion MRT needs correction for mean input time (duration/2 for constant infusion).
- Oral MRT contains mean absorption time; it cannot directly determine Vss.
- At demonstrated steady state, `CLss(/F)=D/AUCtau` and `Cavg=AUCtau/tau`.

With `--tau`, provide exactly one sampled interval including its boundaries. The helper withholds
single-dose AUCinf/CL/Vz/Vss and explicitly records the steady-state assumption. It does not test
whether the patient or simulated system has actually reached steady state. BLQ substitution and
unmeasured early exposure remain sensitivity analyses, not biological measurements.

````

<a id="resource-5ee7fb59602558fe"></a>

### `references/pbpk.md`

<!-- embedded-resource: {"path":"references/pbpk.md","encoding":"utf-8","bytes":3542,"sha256":"b2fbe935e236cbcac03fd42fcc818aed31cb1b7400049be22e020714fc2091ef"} -->
````markdown
# PBPK: context of use and verification

PBPK links physiology, drug properties and mechanistic disposition. System parameters can be
fixed, population-distributed, calibrated or uncertain; they are not inherently known. Use it when
the intended extrapolation benefits from mechanisms such as enzyme/transporter DDI, absorption,
organ function, maturation or tissue distribution. Population PK and PBPK can complement each
other; neither is automatically superior for every in-range or out-of-range question.

## Platforms

PK-Sim/MoBi in Open Systems Pharmacology Suite 12 Update 3 (PK-Sim/MoBi 12.3) provide an open
platform with an R interface. Vendor suites include Simcyp and GastroPlus. Select according to
required mechanisms, population/model availability, qualification evidence and reproducibility;
no platform name alone establishes regulatory acceptance. The current `ospsuite` 12.3.2 release
notes should be checked for matching runtime and platform requirements before installation.
[OSP releases](https://github.com/Open-Systems-Pharmacology/Suite/releases),
[OSPSuite-R news](https://github.com/Open-Systems-Pharmacology/OSPSuite-R/blob/main/NEWS.md).
These platforms and interfaces were documentation-reviewed, not run in this refresh.

## Construction checks

1. Specify blood/plasma basis, unbound fractions, amount/concentration units, organ volumes/flows,
   partition model and elimination routes. Do not mix plasma fu and whole-blood clearance without
   the blood/plasma conversion.
2. For perfusion-limited distribution, use a consistent partition basis in
   `Vt*dCt/dt=Qt*(Ca-Ct/Kt)`. Permeability-limited systems need separate vascular/extravascular
   states and transfer terms; a tissue name alone does not choose the correct approximation.
3. Scale intrinsic clearance with traceable protein/cell abundance and organ-size inputs.
   Well-stirred hepatic blood clearance is `Qh*fu_b*CLint/(Qh+fu_b*CLint)` under its assumptions.
4. Distinguish measured, predicted, fixed and fitted parameters. Tissue partition methods and
   empirical IVIVE scaling factors are modeling choices, not direct observations.
5. Check mass balance, numerical tolerance, dose/input events and sensitivity to uncertain binding,
   fm, Ki, CLint, permeability and physiological inputs.

## Credibility for the intended decision

Separate calibration data from verification evidence where feasible. Evaluate relevant routes,
doses, temporal profiles and challenging conditions; agreement with one AUC does not validate a
mechanism. For DDI, interrogate both perpetrator and substrate components and alternatives.
Predicted tissue exposure can remain uncertain despite agreement with plasma concentrations.

There is no universal twofold acceptance rule. Prespecify context-appropriate criteria and quantify
parameter, structural and population uncertainty. An organ-impairment prediction does not
automatically replace a clinical study. Explain why verification supports the specific extrapolation.
[ICH M15 FDA guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/m15-general-principles-model-informed-drug-development)
and [ICH M12](https://www.ema.europa.eu/en/scientific-guidelines/ich-m12-drug-interaction-studies)
provide relevant decision frameworks.

Archive the model, software/library versions, population definition, calibration/verification data,
parameter sources, sensitivity design and simulation seeds. The bundled one-to-three-compartment
models are empirical PK, not PBPK implementations.

````

<a id="resource-297e212dccd033e8"></a>

### `references/pd-and-exposure-response.md`

<!-- embedded-resource: {"path":"references/pd-and-exposure-response.md","encoding":"utf-8","bytes":3293,"sha256":"c86dae45a411caecf328017a00c0275f7c5db0f7b534bf4b501213bb66aedcb0"} -->
````markdown
# PD and exposure-response workflow

## Choose a structure the observations can distinguish

| Structure | Equation/role | Main identification concern |
| --- | --- | --- |
| Direct Emax | `E0 + Emax*C/(EC50+C)` | Without a plateau, Emax and EC50 trade off |
| Sigmoid Emax | `E0 + Emax*C^h/(EC50^h+C^h)` | Hill, EC50 and Emax need concentration-range support |
| Effect compartment | `dCe/dt=ke0*(C-Ce)` | Delay can also arise from sampling, metabolites or turnover |
| Indirect response | Production/loss modulated by drug | Baseline turnover and drug effect can be confounded |
| Logistic | `logit(p)=a+b*exposure` | Separation, confounding and repeated observations |

Effect-compartment Ce is a link variable, not an additional drug mass. Indirect response models I–IV
inhibit/stimulate production or loss. An inhibitory fraction must stay between zero and one;
stimulation terms must not make rates negative. Estimate/fix turnover with independent evidence
where possible. Similar hysteresis loops do not uniquely select one mechanism.

The ODE and regression helpers check finite inputs and solver/optimizer outcomes, but local
standard errors are not evidence of structural identifiability. A converged fit with a deficient
Jacobian must not imply precise parameters. Check profiles, bounds, starting-value sensitivity and
predictions under perturbation, especially when the sampled range never reaches a plateau.

## Exposure-response is not automatically causal

Randomized dose does not randomize realized exposure. Clearance can covary with disease severity,
body size, adherence and prognosis. Derived exposure carries estimation error; time-varying
clearance and survival-dependent sampling can induce bias. Define the estimand, temporal ordering,
confounders, missingness and sensitivity analyses before interpreting a slope as a dose benefit.
Balance efficacy and safety outcomes rather than maximizing a single modeled response.
[FDA exposure-response guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/exposure-response-relationships-study-design-data-analysis-and-regulatory-applications).

`exposure_response.py` uses independent observations. Repeated longitudinal responses, count or
time-to-event endpoints need models with appropriate distributions and dependence. Logistic data
must contain both outcomes and exposure variation; complete/quasi-complete separation is rejected
rather than returning a misleading finite estimate. C-QTc limitations are in [DDI/QT](ddi-and-qt.md).

## Pharmpy model construction

These transformations were executed independently on the bundled example model under Pharmpy 2.2.0.
They return new models; they do not estimate parameters or establish adequacy:

```python
import pharmpy.modeling as m
base = m.load_example_model("pheno")
direct = m.set_direct_effect(base, expr="sigmoid")
link = m.add_effect_compartment(base, expr="emax")
turnover = m.add_indirect_effect(base, expr="emax", prod=True)
```

`prod=True` targets production; `False` targets elimination. Inspect the resulting symbolic model,
observation mapping, parameter signs and baseline conditions before fitting it to actual data.
[Pharmpy modeling API](https://pharmpy.github.io/latest/api/pharmpy.modeling.add_indirect_effect.html).

````

<a id="resource-8ed6defccd73119f"></a>

### `references/population-pk.md`

<!-- embedded-resource: {"path":"references/population-pk.md","encoding":"utf-8","bytes":3613,"sha256":"50bb41419ecace56a2f86c24af7f7b4b093b11fada20298073808d0b39dd239c"} -->
````markdown
# Population PK: estimation and diagnostic limits

## Plan and construct data

State the context of use, populations, analytes, estimands, exclusions and decisions before model
selection. Reconcile dose records, actual sampling times, route, infusion duration, assay and BLQ
flags. Keep missing/censored observations distinct. See [dataset standards](dataset-standards.md)
and [analysis plan](../assets/popk-analysis-plan.md).

Use an NLME engine (NONMEM, Monolix, nlmixr2 or a qualified alternative) to estimate population
parameters, between-subject/occasion variability and residual error. Fitting subjects separately
with this skill's WLS helper is not population estimation. Record estimator, approximation,
starting values, bounds, seed, covariance method and software version.

## Structural and variability model

Use identifiable structure supported by the sampling design. Lognormal individual parameters are
convenient for positive CL/V, but are not universally correct. Check random-effect correlations,
occasion definitions, time-varying covariates and residual variance assumptions. High condition
numbers depend on scaling; a universal cutoff does not establish identifiability.

BLQ exclusion (M1), substitution and censored-likelihood (commonly M3) can differ materially.
Select by censoring pattern, assay and intended use, then examine sensitivity. A fixed BLQ fraction
alone is insufficient to choose a method. Missing DV is not interchangeable with a censored DV.

Covariate inference needs uncertainty, plausible ranges, multiplicity/selection considerations and
clinical relevance. Sparse empirical Bayes estimates can hide or manufacture covariate patterns.
Do not select the final model using an arbitrary shrinkage threshold alone.

## Diagnostics

- Plot observed vs population/individual predictions and appropriate residuals by time, predictions,
  assay, dose, subgroup and study. Residual definitions depend on estimation method.
- Report shrinkage convention: SD shrinkage `1-SD(eta_hat)/omega` differs from variance shrinkage
  `1-Var(eta_hat)/omega²`. Pharmpy defaults to variance (`sd=False`); use `sd=True` for SD.
- Simulation diagnostics (VPC/pcVPC, NPC/NPDE where appropriate) must reproduce dose, sampling,
  covariates and censoring. Prediction correction itself has assumptions.
- Assess uncertainty with covariance, bootstrap, likelihood profiles or another justified method;
  record failures and boundary estimates, not only successful replicates.
- Evaluate predictive performance in data independent of calibration when available and relevant.
  Good internal fit does not establish performance in a new population or dosing scenario.

The [FDA 2022 population PK guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/population-pharmacokinetics)
frames evaluation around intended application; [ICH M15](regulatory-guidance.md) adds a general
model-informed development framework. Neither turns diagnostic thresholds into automatic approval.

## Pharmpy shrinkage interface

Documentation-verified call; it needs real fitted outputs and was not executed against an NLME fit:

```python
# Illustrative: model and both estimates tables must come from the same fit.
from pharmpy.modeling import calculate_eta_shrinkage
shrinkage = calculate_eta_shrinkage(model, parameter_estimates, individual_estimates, sd=True)
```

`parameter_estimates` is a pandas Series; `individual_estimates` is a DataFrame. Check parameter
names and individual alignment. [API](https://pharmpy.github.io/latest/api/pharmpy.modeling.calculate_eta_shrinkage.html).

````

<a id="resource-bb6f0f7b5c6a5a9f"></a>

### `references/regulatory-guidance.md`

<!-- embedded-resource: {"path":"references/regulatory-guidance.md","encoding":"utf-8","bytes":3821,"sha256":"148897e9be984a95e54e04ec524f1cc5de583cfe44b1ab109db4dbc98c3b6df9"} -->
````markdown
# Regulatory guidance: scope and dates

Reviewed 2026-10-01. ICH adoption and regional implementation are distinct; an EU effective date
is not a worldwide effective date. Product-specific guidance and intended use can change the
analysis. Check the applicable authority before submission.

| Document | Current verified boundary | Primary source |
| --- | --- | --- |
| ICH M12 | Step 4 2024; EU effective 30 November 2024; enzyme/transporter DDI framework | [EMA](https://www.ema.europa.eu/en/scientific-guidelines/ich-m12-drug-interaction-studies) |
| ICH M13A | Immediate-release solid oral BE; EU effective 25 January 2025; transition leaves regional replicate/NTI provisions | [EMA](https://www.ema.europa.eu/en/scientific-guidelines/ich-guideline-m13a-bioequivalence-immediate-release-solid-oral-dosage-forms) |
| ICH M13B | EMA Step 5 adopted 17 September 2026, effective 17 March 2027; additional-strength biowaivers | [Final PDF](https://www.ema.europa.eu/en/documents/scientific-guideline/ich-m13b-guideline-bioequivalence-immediate-release-solid-oral-dosage-forms-additional-strengths-biowaiver-step-5_en.pdf) |
| ICH M13C | Under development; do not describe as adopted harmonized HVD/NTI rules | [ICH workplan](https://database.ich.org/sites/default/files/ICH52_M13_EWG_WorkPlan_2026_0318_0.pdf) |
| ICH M15 | General model-informed development; EU effective 23 July 2026; FDA final June 2026 | [EMA PDF](https://www.ema.europa.eu/en/documents/scientific-guideline/ich-m15-guideline-general-principles-model-informed-drug-development-step-5_en.pdf), [FDA](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/m15-general-principles-model-informed-drug-development) |
| ICH E11A | Pediatric extrapolation framework; exposure criteria justified for context | [FDA](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/e11a-pediatric-extrapolation) |
| FDA statistical BE | Final May 2026; replaces 2001; Appendix G includes HVD replicate statistics | [FDA](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/statistical-approaches-establishing-bioequivalence) |
| FDA population PK | Final February 2022; intended-use model development/evaluation | [FDA](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/population-pharmacokinetics) |
| E14/S7B Q&A | 2022 integrated QT/proarrhythmia assessment; clinical/nonclinical evidence requirements | [FDA](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/e14-and-s7b-clinical-and-nonclinical-evaluation-qtqtc-interval-prolongation-and-proarrhythmic) |
| FDA starting dose | 2005 healthy-adult MRSD framework; not a universal MABEL calculator | [FDA](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/estimating-maximum-safe-starting-dose-initial-clinical-trials-therapeutics-adult-healthy-volunteers) |

## Apply the relevant question

- NCA/BE: identify formulation, fasting/fed state, metric, sampling and jurisdiction; M13A is not a
  substitute for every special-design or product-specific requirement.
- Population PK/ER: predefine the decision, data provenance, model assumptions, uncertainty and
  evaluation relevant to that use. Synthetic fit recovery is software evidence, not clinical evidence.
- DDI: distinguish screening trigger from AUCR prediction and clinical action. Input uncertainty,
  metabolites and pathways outside the simplified model remain material.
- Pediatrics/FIH: integrate biology, exposure-response, species/population relevance and safety;
  a numerical exposure match or conservative calculator output alone is insufficient.

No licensed estimation engine, prospective study, patient outcome or regulatory submission was
validated by this skill refresh. The helper outputs do not certify compliance.

````

<a id="resource-efc540fc5f2f2aa2"></a>

### `references/software-ecosystem.md`

<!-- embedded-resource: {"path":"references/software-ecosystem.md","encoding":"utf-8","bytes":3964,"sha256":"a9274de6fc560d57fc6123e8eff3e3ecf4b008cceaaaa7e77a228b4f557d99ac"} -->
````markdown
# PK/PD software interfaces reviewed 2026-10-01

Choose a tool by required model, diagnostics and verification evidence. Neither programming
language nor vendor establishes suitability for a regulatory or clinical context. Bundled scripts
are tested exploratory implementations, not a validated clinical platform.

## Executed Python interfaces

NumPy 2.5.3 and SciPy 1.18.1 were used for isolated tests. NumPy2+ provides `np.trapezoid`; it does
not sort sample times. SciPy `least_squares`, `minimize`, `solve_ivp` and distribution functions
supply numerical primitives; optimizer/solver success alone is not scientific validation.

Pharmpy 2.2.0 (26 August 2026) requires Python>=3.12, excluding 3.14.1. Installed signatures and seven
independent transformations were checked. Important changes: dataset indices begin at 1 since 2.0;
`add_placebo_model` became `set_placebo_model` in 2.1; `set_unit` became `annotate_unit` in 2.2.
Annotation declares a unit; `convert_unit` changes values. Inspect observation IDs because
`get_observations` includes all DVIDs by default.
[Changelog](https://pharmpy.github.io/latest/changelog.html).

```python
# Executed independently on Pharmpy 2.2.0's bundled model; no estimation engine required.
import pharmpy.modeling as m
base = m.load_example_model("pheno")
tmdd = m.set_tmdd(base, type="qss")
turnover = m.add_indirect_effect(base, expr="emax", prod=True)
direct = m.set_direct_effect(base, expr="sigmoid")
link = m.add_effect_compartment(base, expr="emax")
size = m.add_allometry(base, allometric_variable="WGT", reference_value=70)
transit = m.set_transit_compartments(base, n=3, keep_depot=True)
nonlinear = m.set_michaelis_menten_elimination(base)
```

Transformations return new models; unassigned calls leave the original unchanged. A successful
transformation is not a fitted/validated model. `set_tmdd` observation mapping is described in
[TMDD](tmdd-and-biologics.md), and shrinkage's `sd` convention in [population PK](population-pk.md).

The installed tools include run_allometry, run_amd, run_bootstrap, run_covsearch, run_estmethod,
run_iivsearch, run_iovsearch, run_linearize, run_modelfit, run_modelrank, run_modelsearch,
run_pdsearch, run_qa, run_retries, run_ruvsearch, run_simulation, run_structsearch, run_tool and
run_vpc. Engine-backed runs require separately configured estimation software and were not executed.
[Tool documentation](https://pharmpy.github.io/latest/tools.html).

## Specialist tools reviewed through official documentation

| Task | Tools and boundary |
| --- | --- |
| NLME | NONMEM 7.6, Monolix, nlmixr2; select estimation/diagnostics appropriate to data |
| NCA | Phoenix WinNonlin, PKNCA; predefine conventions and qualify the implementation |
| Simulation | rxode2, mrgsolve, Simulx; preserve event semantics and residual/IIV distinctions |
| BE | PowerTOST for planning; validated replicate-design analysis for ABEL/RSABE |
| PBPK | PK-Sim/MoBi 12.3, Simcyp, GastroPlus; context-specific verification |

CRAN nlmixr2 currently reports 7.0.1 with R>=4.1 and rxode2>=5.0.0. Match companion-package
versions; recent rxode2 serialization changes mean old saved objects may need conversion/refitting.
[CRAN package](https://cran.r-project.org/web/packages/nlmixr2/index.html),
[rxode2 news](https://nlmixr2.github.io/rxode2/news/index.html).
NONMEM 7.6 includes ADVAN16/17 for delay equations; consult its installed manual for control-stream
semantics. [Vendor overview](https://www.iconplc.com/solutions/technologies/nonmem).

PKPy's [author repository](https://github.com/Gumgo91/PKPy) describes its Python PK workflow;
`pkpy` returned 404 from PyPI during review, so do not assume that package name is installable there.
`chi-drm`1.0.3, PINTS0.6.1 and lmfit1.3.4 metadata were checked, but no API examples or model fits
for them were executed. They are optional alternatives, not dependencies of these scripts.
See [source ledger](source-ledger.md) for evidence boundaries.

````

<a id="resource-54460c2a3ad756be"></a>

### `references/source-ledger.md`

<!-- embedded-resource: {"path":"references/source-ledger.md","encoding":"utf-8","bytes":4325,"sha256":"e0cfcccf0bbc011ace1c563f6f2f04ad08430baa20f6ee0c1fff3268b48f2db7"} -->
````markdown
# Source ledger — reviewed 2026-10-01

## Execution evidence

The bundled CLI suite and synthetic smoke examples were run in isolated Python with NumPy 2.5.3
and SciPy 1.18.1. Tests cover analytical linear-PK identities, NCA, individual fitting, ordinary BE,
DDI arithmetic, TDM, scaling, event validation and PD helpers. Analytical and synthetic agreement
is numerical verification, not clinical validation or qualification for a regulatory application.

Pharmpy 2.2.0 was installed in a separate isolated environment. Seven transformations on the bundled
pheno model executed: QSS TMDD, indirect/direct/effect-compartment PD, allometry, transit absorption
and Michaelis-Menten elimination. Signatures for those methods, annotate_unit and
calculate_eta_shrinkage were inspected. Nineteen run_* tools were enumerated. No licensed NLME
estimation, R workflow or PBPK simulation was executed.

## Current interfaces and package metadata

- [Pharmpy changelog](https://pharmpy.github.io/latest/changelog.html):2.2.0, Python>=3.12 except 3.14.1,
  annotate_unit rename; [tools](https://pharmpy.github.io/latest/tools.html),
  [TMDD API](https://pharmpy.github.io/latest/api/pharmpy.modeling.set_tmdd.html),
  [shrinkage API](https://pharmpy.github.io/latest/api/pharmpy.modeling.calculate_eta_shrinkage.html).
- [NumPy trapezoid](https://numpy.org/doc/stable/reference/generated/numpy.trapezoid.html),
  [SciPy least_squares](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html),
  [solve_ivp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html).
- [nlmixr2 CRAN](https://cran.r-project.org/web/packages/nlmixr2/index.html):7.0.1, R>=4.1,
  rxode2>=5.0.0; [rxode2 changes](https://nlmixr2.github.io/rxode2/news/index.html).
- [OSP releases](https://github.com/Open-Systems-Pharmacology/Suite/releases):Suite 12 Update 3;
  [R interface news](https://github.com/Open-Systems-Pharmacology/OSPSuite-R/blob/main/NEWS.md):12.3.2.
- [ICON NONMEM](https://www.iconplc.com/solutions/technologies/nonmem):7.6 capabilities. Vendor
  legacy guide endpoints could not be fully fetched; no installed licensed engine was available.
- [PKPy authors](https://github.com/Gumgo91/PKPy); PyPI pkpy returned 404 at review. PyPI JSON
  metadata confirmed chi-drm1.0.3, pints0.6.1 and lmfit1.3.4; their APIs were not exercised.

## Scientific/regulatory corrections and primary evidence

- [ICH M12 full text](https://www.pmda.go.jp/files/000268574.pdf): TDI5×Cmax,u, distinct MATE/systemic
  efflux cutoffs, fu reliability, inlet/enterocyte concentrations and separate mechanism evaluation.
  Per-minute/per-hour consistency and full-inhibition ceilings were checked algebraically.
- [FDA BE  May 2026](https://www.fda.gov/media/163638/download): design-specific replicate models,
  squared-contrast bias correction and upper chi-square quantile. The CLI now rejects unsupported
  raw replicate/scaled analysis. [PowerTOST](https://cran.r-project.org/web/packages/PowerTOST/vignettes/vignette.html)
  informs planning comparisons; the bundled quantile-grid method remains an approximation.
- [Phoenix8.4 guide](https://onlinehelp.certara.com/phoenix/8.4/responsive_html5_%21MasterPage%21/WinNonlin_Guide.pdf):
  automatic terminal selection differs from the helper's strict extension-improvement rule.
- [Vancomycin consensus](https://www.idsociety.org/practice-guideline/vancomycin/): serious MRSA,
  total AUC24 400–600 mg·h/L with MIC 1 mg/L assumption; not a universal antimicrobial index target.
- E11A, E14/S7B, FIH, M13A/B/C and M15 primary sources and regional dates are listed in
  [regulatory guidance](regulatory-guidance.md). M13B is now EMA Step 5, not draft Step 2b.

## Deliberate boundaries

No script calls a remote clinical/data API; it reads local CSV/CLI values. External URLs are
primary documentation links, not service/authentication endpoints. Phantom endpoints were not
introduced. No patient data, outcome validation, licensed engine run, prospective clinical workflow
or submission review was performed. Product-specific guidance is not enumerated. Sparse-data
identifiability, priors, censoring assumptions, parameter uncertainty and extrapolation remain the
analyst's responsibility; the supplied tools cannot resolve them from convergence alone.

````

<a id="resource-58e54b8b5e8712de"></a>

### `references/special-populations.md`

<!-- embedded-resource: {"path":"references/special-populations.md","encoding":"utf-8","bytes":3123,"sha256":"4f13904dd4942b39184d78047d27625b44f20de9466c318f48fa0df2420b720b"} -->
````markdown
# Scaling, extrapolation and first-in-human calculations

## Size is not maturation

The helper uses `CL=CLref*(WT/WTref)^b` and an optional sigmoidal postmenstrual-age multiplier.
The default b=0.75 for clearance and 1 for volume are modeling conventions, not universal biological
laws. Drug/pathway-specific ontogeny, disease, organ function and binding can change the relation.
Generic TM50/Hill values are illustrative; justify them before predicting neonatal exposure.
Maturation of volume is not implemented by the helper's clearance-only multiplier.

A log-log interspecies slope estimates an association conditional on species/data selection.
Small-sample intervals use t degrees of freedom, but that does not resolve species relevance,
protein binding, transporter differences or nonlinear kinetics. Report the species, weight,
clearance basis, assay, uncertainty and extrapolation range. Do not turn an exponent cutoff into a
automatic correction method.

## Pediatrics and organ function

ICH E11A asks how disease, pharmacology and treatment response support extrapolation between
reference and target populations. Exposure matching can be appropriate with supporting evidence;
80–125% is not a universal pediatric acceptance requirement. Prespecify justified exposure
criteria, uncertainty and safety evaluation for the intended population.
[E11A FDA guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/e11a-pediatric-extrapolation).

Renal-function measures differ by equation and indexing. Creatinine clearance, eGFR indexed to
1.73m² and absolute mL/min are not interchangeable. Likewise, hepatic impairment is not fully
summarized by one enzyme value. Changing physiology, dialysis and critical illness need models
that represent those mechanisms and time courses; weight scaling alone is insufficient.

## Starting-dose arithmetic

The FDA 2005 healthy-adult framework uses NOAEL, species relevance, human-equivalent dose and a
safety factor. The helper applies its Km table and reports the calculation, not clinical safety.
Verify the species/body-weight applicability and exposure margins; additional uncertainty can need
a larger safety factor. [FDA starting-dose guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/estimating-maximum-safe-starting-dose-initial-clinical-trials-therapeutics-adult-healthy-volunteers).

MABEL reasoning integrates target biology, species relevance, binding/function, human cell data,
PK and uncertainty. It is not simply choosing the smaller of two calculator outputs. The helper's
`--mabel` inverts an Emax or equilibrium occupancy curve at a requested fractional effect, then
multiplies concentration by clearance (systemic F=1 assumption) to give a **dose rate**. Functional EC50 is not generally
binding Kd. Dose rate is not a bolus starting dose; duration/regimen and absorption are additional
assumptions. High-risk agonism and complex biologics can invalidate this simple relationship.
[EMA first-in-human revision](https://www.ema.europa.eu/en/news/revised-guideline-first-human-clinical-trials).

````

<a id="resource-9dd0d00d00e5b8c6"></a>

### `references/structural-models.md`

<!-- embedded-resource: {"path":"references/structural-models.md","encoding":"utf-8","bytes":4305,"sha256":"02c58b3e155cdd547cfa472bb3189b68b0b6ccb4c1554308106a8c395247b3ea"} -->
````markdown
# Structural PK models and identifiability

## Parameters and units

Clearance/volume parameterization is convenient for interpretation: CL and Q are volume/time,
V is volume, and ka is 1/time. Microconstants (CL/V, Q/V) and exponential coefficients can also
be valid estimation parameterizations; none guarantees identifiability. Physiological plausibility
and covariate relationships depend on the drug, population and estimand.

`_models.disposition()` constructs a linear mammillary rate matrix and obtains exponential
components by eigendecomposition. The library supports any number of peripheral compartments;
the individual fitting CLI offers one through three. Positive finite CL, volumes and Q are required.

For an IV dose D, the central concentration is `D*sum(coef_i*exp(lambda_i*t))`.
The infusion response convolves this with a finite constant input; oral first-order input adds ka
and F. At `ka=-lambda_i`, evaluate the removable limit `t*exp(lambda_i*t)` within the convolution.
The library includes that branch. Analytical checks include:

```
AUC_iv(0,inf) = D/CL
Vss = Vcentral + sum(Vperipheral)
MRT_iv_bolus = Vss/CL
AUC_ss(0,tau) = D/CL
```

Multicompartment accumulation depends on the metric. The terminal half-life alone does not give
the peak, trough or interval-AUC accumulation ratio. Closed-form metrics in the simulation CLI
are restricted to IV bolus; oral or infusion inputs require their actual input model.

## Oral and nonlinear models

Oral data alone generally identify apparent CL/F and V/F. For a one-compartment first-order model,
interchanging absorption and elimination rates with an adjusted apparent volume can reproduce the
same curve. A slow observed terminal phase can therefore reflect absorption. Do not interpret Vz/F
as an independently identified physiological volume without supporting absorption information.

The transit helper convolves a gamma-shaped input with disposition on a numerical grid. It uses
`lgamma` to avoid factorial overflow; this does not make the convolution exact. Check grid/horizon
sensitivity for narrow absorption distributions. An additional post-transit ka is not implemented
and is rejected. Lag and transit can both be justified in some models, but require data that identify
their distinct roles.

Michaelis-Menten elimination uses `Vmax*C/(Km+C)`: Vmax is amount/time, Km concentration.
At low C its approximate clearance is Vmax/Km. Superposition does not hold. Nonlinear dose
proportionality has other possible causes (bioavailability, binding, absorption, assay), so it does
not by itself identify a saturable elimination mechanism.

The ODE library splits at dose starts and infusion boundaries and checks solver success. Select
tolerances by sensitivity of the requested exposure/effect output, not by a solver-success flag.
[SciPy solve_ivp documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html).

## Fitting and model choice

`fit_compartmental.py` performs separate individual fits on log-positive parameters. Fixed observed
weights are supported. Prediction-dependent weights are rejected because the implemented WLS
objective lacks the variance-normalization term of their likelihood. Observed 1/y² weights can
strongly bias noisy low concentrations; justify the residual model.

Inspect dose/time accuracy, residual dependence, multiple starts, boundary estimates, sensitivity
rank and parameter profiles. Local Gauss-Newton covariance is not a profile likelihood; singular
information does not support finite uncertainty. AIC/BIC comparisons require identical records and
weight conventions. Extra-compartment parameters lie on boundaries under the simpler model, so the
nominal F comparison is exploratory. Residual runs do not uniquely diagnose the cause of misfit.
[SciPy least_squares documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html).

For NONMEM translation, choose and verify the ADVAN/TRANS combination in the installed vendor
manual, including compartment numbering, F, scaling and input. ADVAN16/17 address delay equations;
they are not interchangeable with ordinary ODE ADVANs. No NONMEM execution was performed here.
[ICON NONMEM platform](https://www.iconplc.com/solutions/technologies/nonmem).

````

<a id="resource-f05d7ba8c18a0b24"></a>

### `references/tmdd-and-biologics.md`

<!-- embedded-resource: {"path":"references/tmdd-and-biologics.md","encoding":"utf-8","bytes":3392,"sha256":"bd4241e64522f54b62ed4a50e4af7c4d69192d0ace4fe3c9af5d8e798127c915"} -->
````markdown
# TMDD and biologics: analyte mapping before fitting

## Mechanistic state and units

A basic full TMDD model represents free drug L, free target R and complex LR:

```
dL/dt  = input - kel*L - kon*L*R + koff*LR
dR/dt  = ksyn - kdeg*R - kon*L*R + koff*LR
dLR/dt = kon*L*R - (koff+kint)*LR
```

These equations assume compatible molar concentrations and binding stoichiometry. A mass dose
and molar target cannot be combined without molecular-weight conversion. Full TMDD still assumes
a structural system, compartments, turnover and observation mapping; it is not assumption-free.
Binding constants have different units, so ratios such as kon/kel do not directly diagnose stiffness.
Assess solver/tolerance behavior. The helper uses adaptive LSODA integration.

`_models.simulate_tmdd()` supports IV input only and returns free drug, free target, complex and
total drug separately. Match each assay to the state it actually measures. Ligand-binding assays
can measure free, total or other operational fractions depending on reagents and conditions;
there is no universal rule that they report total drug.

## Approximations and identification

Equilibrium uses `Kd=koff/kon`; quasi-steady state uses `Kss=(koff+kint)/kon` under a timescale
approximation. Those assumptions must hold over the intended concentration range. Constant-target,
irreversible-binding and Michaelis-Menten reductions discard additional information. Choose based
on available observations and model purpose, not a mandatory hierarchy.

Drug-only observations often poorly identify binding, internalization and target turnover separately.
Measure target/complex where feasible, fix independently supported parameters with uncertainty,
and inspect sensitivity rank and profiles. A low residual error does not validate binding kinetics.
Dose-normalized profiles failing to overlap suggest nonlinear disposition, not TMDD uniquely;
apparent overlap within a noisy limited range does not prove target saturation.

Pharmpy 2.2.0 API `set_tmdd(model, type=...)` accepts full, ib, cr, crib, qss, wagner and mmapp.
`dv_types` maps drug, drug_tot, target, target_tot and complex to integer observation IDs. Assign
its returned model and inspect the resulting observation equations. The QSS transformation was
executed locally; no TMDD clinical estimation engine was run.
[Pharmpy TMDD API](https://pharmpy.github.io/latest/api/pharmpy.modeling.set_tmdd.html).

## Broader biologic considerations

FcRn recycling, proteolysis, target binding, subcutaneous absorption and immunogenicity can affect
antibody PK. Neither a fixed half-life range nor a blanket lack of renal/organ effects establishes
plausibility for a specific engineered molecule or disease population. Evaluate the molecule and
population, including protein loss and inflammation when relevant.

ADA may alter clearance, neutralization and assay behavior. Use timing, titre, drug tolerance and
missingness, not only a baseline binary flag; apparent ADA/exposure associations can be bidirectional.
For ADCs, distinguish conjugated antibody, total antibody and unconjugated payload, accounting for
drug-to-antibody distribution and analyte-specific efficacy/safety relevance. A concentration
ratio alone does not identify deconjugation. Bispecific/ternary-complex systems can show hook
effects; a monotone Emax or ordinary binary TMDD model need not represent them.

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":11971,"sha256":"4afa7f0b5043d81e5fd6bcdcd8124b526b893b57cc78fada80593aa287ad4081"} -->
````python
"""Shared I/O, formatting, and reporting helpers for the pkpd-modeling scripts.

Every script in this skill follows the same contract:

* data goes to **stdout**, provenance and findings go to **stderr**, so
  ``script.py ... > out.tsv`` keeps them apart;
* ``--format table|tsv|json`` selects the stdout rendering, and ``json`` is
  self-contained (it carries findings and notes too, because a machine reading
  stdout should not have to also parse stderr);
* exit status is ``0`` when nothing was flagged, ``1`` when at least one
  finding was raised, and ``2`` for unusable input — so any script can gate a
  pipeline.

Nothing here does pharmacology. The numerics live in ``_models.py`` and in the
individual scripts; this module only moves tables around.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

EXIT_OK = 0
EXIT_FINDINGS = 1
EXIT_INPUT = 2

_MISSING = {"", ".", "na", "n/a", "nan", "null", "none", "-"}


class InputError(Exception):
    """Unusable input. Callers map this to exit code 2."""


# --------------------------------------------------------------- formatting


def fmt(value: Any, digits: int = 6) -> str:
    """Render a value for a fixed-width table without lying about precision."""
    if value is None:
        return "n/a"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, str):
        return value
    if isinstance(value, (int,)):
        return str(value)
    try:
        x = float(value)
    except (TypeError, ValueError):
        return str(value)
    if math.isnan(x):
        return "n/a"
    if math.isinf(x):
        return "inf" if x > 0 else "-inf"
    if x == 0:
        return "0"
    return f"{x:.{digits}g}"


def parse_float(text: Any, field_name: str = "value", allow_missing: bool = False):
    """Parse a float, treating the usual missing-value spellings as ``None``."""
    if text is None:
        if allow_missing:
            return None
        raise InputError(f"{field_name}: missing")
    if isinstance(text, (int, float)):
        x = float(text)
        if math.isnan(x) and allow_missing:
            return None
        if not math.isfinite(x):
            raise InputError(f"{field_name}: must be finite")
        return x
    s = str(text).strip()
    if s.lower() in _MISSING:
        if allow_missing:
            return None
        raise InputError(f"{field_name}: missing")
    try:
        x = float(s)
        if not math.isfinite(x):
            raise InputError(f"{field_name}: must be finite")
        return x
    except ValueError as exc:
        raise InputError(f"{field_name}: {s!r} is not a number") from exc


def parse_positive(text: Any, field_name: str) -> float:
    x = parse_float(text, field_name)
    if x is None or x <= 0:
        raise InputError(f"{field_name}: must be greater than zero, got {text!r}")
    return x


# ------------------------------------------------------------------- tables


def _sniff_delimiter(sample: str, path: Path) -> str:
    if path.suffix.lower() in {".tsv", ".tab"}:
        return "\t"
    if path.suffix.lower() == ".csv":
        return ","
    counts = {d: sample.count(d) for d in (",", "\t", ";")}
    return max(counts, key=lambda d: counts[d]) if max(counts.values()) else ","


def read_table(source: str | Path) -> list[dict[str, str]]:
    """Read a delimited table into a list of row dicts.

    Accepts ``-`` for stdin. Column names are lower-cased and stripped so a
    file with ``Time`` and one with ``TIME`` behave the same; blank lines and
    lines beginning with ``#`` are skipped, which lets a fixture carry a
    provenance header.
    """
    if str(source) == "-":
        text = sys.stdin.read()
        path = Path("stdin.csv")
    else:
        path = Path(source)
        if not path.is_file():
            raise InputError(f"no such file: {path}")
        text = path.read_text(encoding="utf-8-sig")

    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    if not lines:
        raise InputError(f"{path}: no data rows")

    delimiter = _sniff_delimiter(lines[0], path)
    reader = csv.DictReader(lines, delimiter=delimiter)
    if not reader.fieldnames:
        raise InputError(f"{path}: no header row")

    fieldnames = [(name or "").strip().lower() for name in reader.fieldnames]
    if len(set(fieldnames)) != len(fieldnames):
        dupes = sorted({n for n in fieldnames if fieldnames.count(n) > 1})
        raise InputError(f"{path}: duplicate column names: {', '.join(dupes)}")

    rows: list[dict[str, str]] = []
    for raw in reader:
        row = {}
        for key, value in zip(fieldnames, (raw.get(orig) for orig in reader.fieldnames)):
            row[key] = (value or "").strip()
        rows.append(row)
    if not rows:
        raise InputError(f"{path}: header only, no data rows")
    return rows


def require_columns(rows: Sequence[Mapping[str, Any]], required: Iterable[str], where: str) -> None:
    present = set(rows[0].keys())
    missing = [c for c in required if c not in present]
    if missing:
        raise InputError(
            f"{where}: missing required column(s): {', '.join(missing)}. "
            f"Found: {', '.join(sorted(present))}"
        )


def column(rows: Sequence[Mapping[str, Any]], name: str, allow_missing: bool = False) -> list:
    return [parse_float(r.get(name), f"{name} (row {i + 1})", allow_missing) for i, r in enumerate(rows)]


def group_by(rows: Sequence[Mapping[str, Any]], key: str) -> dict[str, list[Mapping[str, Any]]]:
    """Stable grouping that preserves first-seen order of the keys."""
    out: dict[str, list[Mapping[str, Any]]] = {}
    for row in rows:
        out.setdefault(str(row.get(key, "")).strip(), []).append(row)
    return out


# ------------------------------------------------------------------ reports


@dataclass
class Table:
    title: str
    rows: list[dict[str, Any]]
    columns: list[str] | None = None

    def headers(self) -> list[str]:
        if self.columns:
            return list(self.columns)
        seen: list[str] = []
        for row in self.rows:
            for key in row:
                if key not in seen:
                    seen.append(key)
        return seen


@dataclass
class Report:
    """Accumulates output, then renders it once at the end.

    Findings are the reason a script exits non-zero. They are deliberately
    plain sentences rather than codes: they are read by a person deciding
    whether an analysis is defensible.
    """

    tables: list[Table] = field(default_factory=list)
    findings: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    scalars: dict[str, Any] = field(default_factory=dict)

    def table(self, title: str, rows: Sequence[Mapping[str, Any]], columns: Sequence[str] | None = None) -> None:
        self.tables.append(Table(title, [dict(r) for r in rows], list(columns) if columns else None))

    def scalar(self, name: str, value: Any) -> None:
        self.scalars[name] = value

    def note(self, text: str) -> None:
        self.notes.append(text)

    def finding(self, text: str) -> None:
        self.findings.append(text)

    # -- rendering

    def _render_table(self, table: Table) -> str:
        headers = table.headers()
        cells = [[fmt(row.get(h)) for h in headers] for row in table.rows]
        widths = [len(h) for h in headers]
        for line in cells:
            for i, value in enumerate(line):
                widths[i] = max(widths[i], len(value))
        out = [""]
        if table.title:
            out.append(table.title)
        out.append("  ".join(h.ljust(widths[i]) for i, h in enumerate(headers)).rstrip())
        for line in cells:
            out.append("  ".join(v.ljust(widths[i]) for i, v in enumerate(line)).rstrip())
        return "\n".join(out)

    def emit(self, fmt_name: str, stream=None, err=None) -> int:
        stream = stream or sys.stdout
        err = err or sys.stderr

        if fmt_name == "json":
            payload = {
                "scalars": self.scalars,
                "tables": [
                    {"title": t.title, "columns": t.headers(), "rows": t.rows} for t in self.tables
                ],
                "findings": self.findings,
                "notes": self.notes,
            }
            print(json.dumps(_json_finite(payload), indent=2, allow_nan=False, default=_json_default), file=stream)
        elif fmt_name == "tsv":
            for key, value in self.scalars.items():
                print(f"{key}\t{fmt(value)}", file=stream)
            for table in self.tables:
                headers = table.headers()
                print("\t".join(headers), file=stream)
                for row in table.rows:
                    print("\t".join(fmt(row.get(h)) for h in headers), file=stream)
        else:
            if self.scalars:
                width = max(len(k) for k in self.scalars)
                for key, value in self.scalars.items():
                    print(f"{key.ljust(width)}  {fmt(value)}", file=stream)
            for table in self.tables:
                print(self._render_table(table), file=stream)

        if fmt_name != "json":
            for note in self.notes:
                print(f"note: {note}", file=err)
            for finding in self.findings:
                print(f"finding: {finding}", file=err)

        return EXIT_FINDINGS if self.findings else EXIT_OK


def _json_finite(obj: Any) -> Any:
    """Missing numerical diagnostics become JSON null, never nonstandard NaN/Infinity."""
    if isinstance(obj, dict):
        return {k: _json_finite(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_finite(v) for v in obj]
    if hasattr(obj, "tolist"):
        return _json_finite(obj.tolist())
    if isinstance(obj, float) and not math.isfinite(obj):
        return None
    return obj


def validate_numeric_args(args: argparse.Namespace) -> None:
    """Reject nonfinite CLI scalars before they enter a numerical model."""
    for name, value in vars(args).items():
        values = value if isinstance(value, (list, tuple)) else [value]
        if any(isinstance(v, float) and not math.isfinite(v) for v in values):
            raise InputError(f"--{name.replace('_', '-')}: must be finite")


def _json_default(obj: Any) -> Any:
    if hasattr(obj, "item"):  # numpy scalar
        return obj.item()
    if hasattr(obj, "tolist"):  # numpy array
        return obj.tolist()
    if isinstance(obj, float) and math.isnan(obj):
        return None
    raise TypeError(f"not JSON serialisable: {type(obj).__name__}")


# --------------------------------------------------------------------- CLI


def add_format_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--format",
        choices=("table", "tsv", "json"),
        default="table",
        help="stdout rendering (default: table). json is self-contained.",
    )


def main_wrapper(func, argv: Sequence[str] | None = None) -> int:
    """Run a script body, mapping InputError to exit code 2.

    Keeps the ``if __name__`` block in every script down to one line and makes
    the exit-code contract impossible to get wrong in one script and right in
    another.
    """
    try:
        return func(argv)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_INPUT
    except BrokenPipeError:  # `| head`
        return EXIT_OK


__all__ = [
    "EXIT_OK",
    "EXIT_FINDINGS",
    "EXIT_INPUT",
    "InputError",
    "Report",
    "Table",
    "add_format_argument",
    "column",
    "fmt",
    "group_by",
    "main_wrapper",
    "parse_float",
    "parse_positive",
    "read_table",
    "require_columns",
]

````

<a id="resource-a42e87a4e4d4e06b"></a>

### `scripts/_models.py`

<!-- embedded-resource: {"path":"scripts/_models.py","encoding":"utf-8","bytes":27973,"sha256":"4c4239811dc7ca5e20ca0e5cfaca46fa33a5cb6fb8a7853bafd534d573858a66"} -->
````python
"""Structural PK and PD model library.

Linear mammillary models are solved **analytically**, not numerically. The
disposition of any 1-, 2-, or 3-compartment model is reduced once to a sum of
exponentials by eigendecomposition of the rate matrix, and every input type
(bolus, zero-order infusion, first-order absorption) is then the convolution of
that impulse response with the input function, in closed form. This matters for
three reasons:

* fitting calls the model thousands of times, and a closed form is ~10^3 faster
  than an ODE solve;
* an ODE solver's tolerance shows up as noise in the objective function, which
  makes gradients unreliable and covariance matrices optimistic;
* the singular cases have exact limits (see ``_absorption_term``), whereas a
  solver silently returns whatever the step size gives.

Nonlinear structures — Michaelis-Menten elimination and target-mediated drug
disposition — have no closed form and are integrated with LSODA, which switches
to a stiff method on its own. TMDD is stiff by construction: binding is orders
of magnitude faster than elimination.

Parameterization uses clearances and volumes for interpretation. Microconstants
are also valid parameterizations; neither choice guarantees identifiability.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Sequence

import numpy as np

try:  # pragma: no cover - exercised only when scipy is absent
    from scipy.integrate import solve_ivp
except ImportError:  # pragma: no cover
    solve_ivp = None


# --------------------------------------------------------------- disposition


@dataclass(frozen=True)
class Disposition:
    """Impulse response of a linear mammillary model, in concentration units.

    ``concentration(t)`` for a unit IV bolus is ``sum(coef * exp(lam * t))``.
    ``lam`` are the negative eigenvalues (``-alpha``, ``-beta``, ``-gamma``)
    sorted from fastest to slowest, so ``lam[-1]`` is the terminal slope.
    """

    lam: np.ndarray
    coef: np.ndarray
    cl: float
    v1: float
    q: tuple[float, ...] = ()
    vp: tuple[float, ...] = ()

    @property
    def n_compartments(self) -> int:
        return 1 + len(self.q)

    @property
    def half_lives(self) -> np.ndarray:
        return np.log(2.0) / -self.lam

    @property
    def terminal_half_life(self) -> float:
        return float(np.log(2.0) / -self.lam[-1])

    @property
    def vss(self) -> float:
        return float(self.v1 + sum(self.vp))

    @property
    def auc_unit_dose(self) -> float:
        """AUC(0-inf) after a unit IV bolus; equals 1/CL for any linear model."""
        return float(np.sum(self.coef / -self.lam))

    @property
    def mrt_iv(self) -> float:
        """Mean residence time after an IV bolus; equals Vss/CL."""
        aumc = float(np.sum(self.coef / self.lam**2))
        return aumc / self.auc_unit_dose


def disposition(cl: float, v1: float, q: Sequence[float] = (), vp: Sequence[float] = ()) -> Disposition:
    """Build the impulse response for a mammillary model.

    ``q`` and ``vp`` are the intercompartmental clearances and peripheral
    volumes; pass none for one-compartment, one each for two, two each for
    three. All values are in consistent units (e.g. L/h and L).
    """
    q = tuple(float(x) for x in q)
    vp = tuple(float(x) for x in vp)
    if len(q) != len(vp):
        raise ValueError(f"got {len(q)} intercompartmental clearances but {len(vp)} peripheral volumes")
    if not all(math.isfinite(x) for x in (cl, v1, *q, *vp)):
        raise ValueError("disposition parameters must be finite")
    if cl <= 0 or v1 <= 0:
        raise ValueError("CL and V1 must be positive")
    if any(x <= 0 for x in q + vp):
        raise ValueError("Q and Vp must be positive")

    n = 1 + len(q)
    a = np.zeros((n, n))
    a[0, 0] = -cl / v1
    for j, (qj, vpj) in enumerate(zip(q, vp), start=1):
        k1j = qj / v1
        kj1 = qj / vpj
        a[0, 0] -= k1j
        a[0, j] = kj1
        a[j, 0] = k1j
        a[j, j] = -kj1

    if n == 1:
        lam = np.array([a[0, 0]])
        coef = np.array([1.0 / v1])
    else:
        # A mammillary rate matrix is similar to a symmetric matrix, so its
        # eigenvalues are real and negative. eig() can still return a tiny
        # imaginary part from round-off; discard it rather than propagate a
        # complex concentration.
        values, vectors = np.linalg.eig(a)
        values = np.real(values)
        vectors = np.real(vectors)
        inverse = np.linalg.inv(vectors)
        coef = vectors[0, :] * inverse[:, 0] / v1
        lam = values

    order = np.argsort(lam)  # most negative (fastest) first
    lam, coef = lam[order], coef[order]
    if np.any(lam >= 0):
        raise ValueError("non-negative eigenvalue: parameters do not describe a stable model")
    return Disposition(lam=lam, coef=coef, cl=float(cl), v1=float(v1), q=q, vp=vp)


def micro_constants(d: Disposition) -> dict[str, float]:
    """Micro-constants and macro-constants, for reporting only."""
    out = {"k10": d.cl / d.v1}
    for j, (qj, vpj) in enumerate(zip(d.q, d.vp), start=1):
        out[f"k1{j + 1}"] = qj / d.v1
        out[f"k{j + 1}1"] = qj / vpj
    for i, (lam, coef) in enumerate(zip(d.lam, d.coef)):
        out[f"lambda{i + 1}"] = -lam
        out[f"coef{i + 1}_per_dose"] = coef
        out[f"t_half_{i + 1}"] = math.log(2.0) / -lam
    return out


# --------------------------------------------------------------- input terms


def _absorption_term(lam: np.ndarray, ka: float, t: np.ndarray) -> np.ndarray:
    """(exp(lam t) - exp(-ka t)) / (ka + lam), with the removable singularity handled.

    When ``ka`` approaches ``-lam`` the denominator vanishes. The limit is
    ``t * exp(lam t)``. This is not a corner case: it is exactly the
    flip-flop boundary where absorption and elimination rates coincide, and a
    fitter walking through it produces inf or nan without this branch.
    """
    denom = ka + lam[None, :]
    near = np.abs(denom) < 1e-8
    safe = np.where(near, 1.0, denom)
    regular = (np.exp(lam[None, :] * t[:, None]) - np.exp(-ka * t)[:, None]) / safe
    limit = t[:, None] * np.exp(lam[None, :] * t[:, None])
    return np.where(near, limit, regular)


def conc_bolus(t: np.ndarray, dose: float, d: Disposition) -> np.ndarray:
    t = np.atleast_1d(np.asarray(t, dtype=float))
    out = dose * np.exp(d.lam[None, :] * t[:, None]) @ d.coef
    return np.where(t < 0, 0.0, out)


def conc_infusion(t: np.ndarray, dose: float, duration: float, d: Disposition) -> np.ndarray:
    """Zero-order input of ``dose`` over ``duration``, starting at t = 0."""
    t = np.atleast_1d(np.asarray(t, dtype=float))
    if duration <= 0:
        return conc_bolus(t, dose, d)
    rate = dose / duration
    t_in = np.clip(t, 0.0, duration)          # time spent infusing
    t_post = np.maximum(t - duration, 0.0)    # time since infusion ended
    ramp = (1.0 - np.exp(d.lam[None, :] * t_in[:, None])) / -d.lam[None, :]
    decay = np.exp(d.lam[None, :] * t_post[:, None])
    return np.where(t < 0, 0.0, rate * (ramp * decay) @ d.coef)


def conc_oral(t: np.ndarray, dose: float, ka: float, d: Disposition, f: float = 1.0, tlag: float = 0.0) -> np.ndarray:
    """First-order absorption from a depot with bioavailable fraction ``f``."""
    t = np.atleast_1d(np.asarray(t, dtype=float))
    shifted = np.maximum(t - tlag, 0.0)
    out = f * dose * ka * (_absorption_term(d.lam, ka, shifted) @ d.coef)
    return np.where(t <= tlag, 0.0, out)


def conc_transit(
    t: np.ndarray, dose: float, mtt: float, n: float, d: Disposition, f: float = 1.0, ka: float | None = None
) -> np.ndarray:
    """Savic transit-compartment absorption, evaluated with the log-gamma form.

    The literal factorial form overflows for ``n`` above ~20, and a fitted
    transit number routinely lands there. Using ``lgamma`` keeps it finite.
    ``n`` need not be an integer: it is estimated as a continuous parameter.
    """
    t = np.atleast_1d(np.asarray(t, dtype=float))
    if mtt <= 0 or n < 0:
        raise ValueError("MTT must be positive and n non-negative")
    ktr = (n + 1.0) / mtt
    if ka is not None:
        raise ValueError("conc_transit models gamma input directly into central; a separate depot ka is not implemented")
    # Input rate into the central compartment, convolved numerically with the
    # analytic disposition on a fine grid: the transit chain has no compact
    # closed form once it is combined with a multi-exponential disposition.
    grid = np.linspace(0.0, float(np.max(t)) if np.max(t) > 0 else 1.0, 4096)
    with np.errstate(divide="ignore", invalid="ignore"):
        log_rate = (
            math.log(f * dose) + math.log(ktr) + n * np.log(np.maximum(grid, 1e-300) * ktr) - ktr * grid - math.lgamma(n + 1.0)
        )
    rate = np.where(grid > 0, np.exp(log_rate), 0.0)
    step = grid[1] - grid[0]
    out = np.zeros_like(t)
    for i, ti in enumerate(t):
        if ti <= 0:
            continue
        mask = grid <= ti
        tau = grid[mask]
        response = np.exp(d.lam[None, :] * (ti - tau)[:, None]) @ d.coef
        out[i] = np.trapezoid(rate[mask] * response, dx=step)
    return out


# ------------------------------------------------------------------- dosing


@dataclass(frozen=True)
class Dose:
    """One dosing event.

    ``duration`` of 0 with ``route='iv'`` is a bolus; a positive duration is a
    zero-order infusion. ``route='oral'`` uses first-order absorption and
    applies ``f`` and ``tlag``.
    """

    time: float
    amount: float
    duration: float = 0.0
    route: str = "iv"

    def __post_init__(self) -> None:
        if self.route not in {"iv", "oral"}:
            raise ValueError(f"route must be 'iv' or 'oral', got {self.route!r}")
        if not all(math.isfinite(x) for x in (self.time, self.amount, self.duration)):
            raise ValueError("dose event values must be finite")
        if self.time < 0 or self.duration < 0:
            raise ValueError("dose time and duration must be non-negative")
        if self.route == "oral" and self.duration:
            raise ValueError("oral infusion input is not implemented")
        if self.amount < 0:
            raise ValueError("dose amount must not be negative")


def build_regimen(
    amount: float,
    interval: float | None = None,
    n_doses: int = 1,
    start: float = 0.0,
    duration: float = 0.0,
    route: str = "iv",
    loading: float | None = None,
) -> list[Dose]:
    """Evenly spaced doses, optionally with a different first dose."""
    if n_doses < 1:
        raise ValueError("n_doses must be at least 1")
    if n_doses > 1 and (interval is None or interval <= 0):
        raise ValueError("a multiple-dose regimen needs a positive interval")
    doses = []
    for i in range(n_doses):
        amt = loading if (i == 0 and loading is not None) else amount
        doses.append(Dose(start + i * (interval or 0.0), amt, duration, route))
    return doses


def simulate_linear(
    times: Sequence[float],
    regimen: Sequence[Dose],
    d: Disposition,
    ka: float | None = None,
    f: float = 1.0,
    tlag: float = 0.0,
) -> np.ndarray:
    """Concentration-time profile by superposition.

    Superposition is exact for a linear model and is what makes multiple-dose
    and irregular-interval simulation cheap. It is **not** valid once any
    element of the model is nonlinear — Michaelis-Menten elimination,
    saturable binding, time-varying clearance — which is the single most common
    way a hand-rolled multiple-dose simulation goes wrong.
    """
    times = np.atleast_1d(np.asarray(times, dtype=float))
    total = np.zeros_like(times)
    for dose in regimen:
        offset = times - dose.time
        if dose.route == "oral":
            if ka is None:
                raise ValueError("oral dosing needs ka")
            total += conc_oral(offset, dose.amount, ka, d, f=f, tlag=tlag)
        elif dose.duration > 0:
            total += conc_infusion(offset, dose.amount, dose.duration, d)
        else:
            total += conc_bolus(offset, dose.amount, d)
    return total


def steady_state_metrics(d: Disposition, dose: float, interval: float, f: float = 1.0) -> dict[str, float]:
    """Closed-form steady-state summaries for a linear model.

    Accumulation ratio is computed per exponential rather than from the
    terminal slope alone. For a two-compartment drug given at an interval
    short relative to the distribution phase, the terminal-slope shortcut
    ``1/(1 - exp(-lambda_z tau))`` overstates accumulation, sometimes badly.
    """
    if interval <= 0:
        raise ValueError("interval must be positive")
    auc_tau = f * dose * d.auc_unit_dose
    cavg = auc_tau / interval
    # Cmax/Cmin at steady state for a bolus: sum over exponentials of the
    # geometric series for repeated dosing.
    ss_coef = d.coef / (1.0 - np.exp(d.lam * interval))
    cmax_ss = float(f * dose * np.sum(ss_coef))
    cmin_ss = float(f * dose * np.sum(ss_coef * np.exp(d.lam * interval)))
    single_cmax = float(f * dose * np.sum(d.coef))
    return {
        "auc_tau_ss": auc_tau,
        "cavg_ss": cavg,
        "cmax_ss_bolus": cmax_ss,
        "cmin_ss_bolus": cmin_ss,
        "accumulation_ratio_auc": d.auc_unit_dose / float(np.sum(d.coef * (-np.expm1(d.lam * interval)) / -d.lam)),
        "accumulation_ratio_cmax_bolus": cmax_ss / single_cmax if single_cmax else float("nan"),
        "peak_trough_fluctuation_pct": 100.0 * (cmax_ss - cmin_ss) / cavg if cavg else float("nan"),
        "time_to_90pct_ss": -math.log(0.10) / -d.lam[-1],
        "time_to_95pct_ss": -math.log(0.05) / -d.lam[-1],
    }


# ------------------------------------------------------ nonlinear structures


def _require_scipy(what: str) -> None:
    if solve_ivp is None:  # pragma: no cover
        raise RuntimeError(f"{what} needs scipy; install scipy to use this model")


def _integrate_with_doses(
    rhs: Callable[[float, np.ndarray], np.ndarray],
    y0: np.ndarray,
    times: np.ndarray,
    regimen: Sequence[Dose],
    dose_compartment: int,
    rtol: float = 1e-8,
    atol: float = 1e-10,
) -> np.ndarray:
    """Integrate across dose events by restarting at each one.

    Bolus doses are state discontinuities. Handing them to a solver as part of
    the right-hand side (a narrow spike, or a conditional) is how people get
    doses silently skipped when the adaptive step jumps over them. Restarting
    the integration at every event makes that impossible.
    """
    _require_scipy("ODE-based models")
    if times.ndim != 1 or not times.size or not np.all(np.isfinite(times)) or np.any(times < 0):
        raise ValueError("integration times must be nonempty, finite and non-negative")
    events = sorted(regimen, key=lambda x: x.time)
    infusions = [(e.time, e.time + e.duration, e.amount / e.duration) for e in events if e.duration > 0]

    def rhs_with_infusions(t: float, y: np.ndarray) -> np.ndarray:
        dy = np.asarray(rhs(t, y), dtype=float)
        for start, end, rate in infusions:
            if start <= t < end:
                dy[dose_compartment] += rate
        return dy

    breakpoints = sorted({0.0, *(e.time for e in events), *(e.time + e.duration for e in events if e.duration > 0), float(np.max(times))})
    breakpoints = [b for b in breakpoints if b <= np.max(times) + 1e-12]

    out = np.zeros((len(times), len(y0)))
    state = np.array(y0, dtype=float)
    for index, start in enumerate(breakpoints):
        for event in events:
            if math.isclose(event.time, start, rel_tol=0, abs_tol=1e-12) and event.duration == 0:
                state[dose_compartment] += event.amount
        stop = breakpoints[index + 1] if index + 1 < len(breakpoints) else float(np.max(times))
        window = (times >= start - 1e-12) & (times <= stop + 1e-12)
        if stop <= start:
            out[window] = state
            continue
        solution = solve_ivp(
            rhs_with_infusions,
            (start, stop),
            state,
            method="LSODA",
            rtol=rtol,
            atol=atol,
            dense_output=True,
            max_step=(stop - start),
        )
        if not solution.success:  # pragma: no cover - solver failure path
            raise RuntimeError(f"integration failed between t={start} and t={stop}: {solution.message}")
        if np.any(window):
            out[window] = solution.sol(np.clip(times[window], start, stop)).T
        state = solution.y[:, -1]
    return out


def simulate_michaelis_menten(
    times: Sequence[float],
    regimen: Sequence[Dose],
    vmax: float,
    km: float,
    v1: float,
    q: Sequence[float] = (),
    vp: Sequence[float] = (),
    ka: float | None = None,
    f: float = 1.0,
) -> np.ndarray:
    """Concentration with saturable (Michaelis-Menten) elimination.

    ``vmax`` is an amount per unit time, ``km`` a concentration. Doubling the
    dose of such a drug does not double exposure, and no amount of
    superposition will reproduce that — this must be integrated.
    """
    times = np.atleast_1d(np.asarray(times, dtype=float))
    q = tuple(q)
    vp = tuple(vp)
    if len(q) != len(vp) or any(x <= 0 or not math.isfinite(x) for x in (vmax, km, v1, *q, *vp)):
        raise ValueError("positive finite MM parameters and paired peripherals are required")
    routes = {event.route for event in regimen}
    if routes - {"oral" if ka is not None else "iv"}:
        raise ValueError("MM simulation needs a single route matching ka; mixed routes are not implemented")
    n_periph = len(q)
    depot = 1 if ka is not None else 0
    size = 1 + n_periph + depot

    def rhs(_t: float, y: np.ndarray) -> np.ndarray:
        dy = np.zeros(size)
        central = y[depot]
        conc = central / v1
        elimination = vmax * conc / (km + conc)
        dy[depot] -= elimination
        if depot:
            dy[0] = -ka * y[0]
            dy[depot] += f * ka * y[0]
        for j in range(n_periph):
            idx = depot + 1 + j
            flux = q[j] * (conc - y[idx] / vp[j])
            dy[depot] -= flux
            dy[idx] += flux
        return dy

    y0 = np.zeros(size)
    states = _integrate_with_doses(rhs, y0, times, regimen, dose_compartment=0 if depot else 0)
    return states[:, depot] / v1


def _qss_free(total_drug, total_target, kss):
    """Positive quadratic root without cancellation when target greatly exceeds drug."""
    drug = np.asarray(total_drug, dtype=float)
    b = drug - np.asarray(total_target, dtype=float) - kss
    radical = np.hypot(b, 2.0 * np.sqrt(kss) * np.sqrt(drug))
    direct = 0.5 * (b + radical)
    denominator = radical - b
    stable = np.divide(2.0 * kss * drug, denominator, out=np.zeros_like(drug), where=denominator > 0)
    return np.where(b >= 0, direct, stable)


def simulate_tmdd(
    times: Sequence[float],
    regimen: Sequence[Dose],
    cl: float,
    v1: float,
    kon: float,
    koff: float,
    kint: float,
    ksyn: float,
    kdeg: float,
    q: float | None = None,
    vp: float | None = None,
    approximation: str = "full",
) -> dict[str, np.ndarray]:
    """Target-mediated drug disposition.

    ``approximation`` is ``full`` (Mager-Jusko) or ``qss`` (quasi-steady-state,
    Gibiansky). The system can be stiff; adaptive LSODA integration is used.
    Verify tolerances against the requested output and kinetic timescales.

    Returns free drug, free target, complex, and total drug concentrations. The
    assay must be mapped to its actual analyte. Ligand-binding assays can
    report free, total or operational fractions depending on their design.
    """
    times = np.atleast_1d(np.asarray(times, dtype=float))
    if approximation not in {"full", "qss"}:
        raise ValueError("approximation must be 'full' or 'qss'")
    if any(event.route != "iv" for event in regimen):
        raise ValueError("TMDD helper supports IV doses only")
    if (q is None) != (vp is None):
        raise ValueError("TMDD peripheral clearance and volume must be paired")
    if any(not math.isfinite(x) or x <= 0 for x in (cl, v1, kon, kdeg)) or any(not math.isfinite(x) or x < 0 for x in (koff, kint, ksyn)):
        raise ValueError("invalid TMDD kinetic parameters")
    if approximation == "qss" and koff + kint <= 0:
        raise ValueError("QSS needs a positive Kss")
    if q is not None and (not math.isfinite(q) or not math.isfinite(vp) or q <= 0 or vp <= 0):
        raise ValueError("TMDD peripheral Q and volume must be finite and positive")
    has_periph = q is not None and vp is not None
    kel = cl / v1
    kd_qss = (koff + kint) / kon

    if approximation == "full":
        # y = [free drug amount, free target conc, complex conc, (peripheral amount)]
        size = 4 if has_periph else 3

        def rhs(_t: float, y: np.ndarray) -> np.ndarray:
            drug = max(y[0], 0.0) / v1
            target, complex_ = max(y[1], 0.0), max(y[2], 0.0)
            binding = kon * drug * target - koff * complex_
            dy = np.zeros(size)
            dy[0] = -kel * y[0] - binding * v1
            dy[1] = ksyn - kdeg * target - binding
            dy[2] = binding - kint * complex_
            if has_periph:
                flux = q * (drug - y[3] / vp)
                dy[0] -= flux
                dy[3] = flux
            return dy

        y0 = np.zeros(size)
        y0[1] = ksyn / kdeg
        states = _integrate_with_doses(rhs, y0, times, regimen, dose_compartment=0)
        free = states[:, 0] / v1
        target = states[:, 1]
        complex_ = states[:, 2]
        return {"free_drug": free, "free_target": target, "complex": complex_, "total_drug": free + complex_}

    # QSS: quasi-steady complex relation, solved from the total-drug quadratic.
    size = 3 if has_periph else 2

    def rhs_qss(_t: float, y: np.ndarray) -> np.ndarray:
        total_drug = max(y[0], 0.0) / v1
        total_target = max(y[1], 0.0)
        free = float(_qss_free(total_drug, total_target, kd_qss))
        complex_ = total_target * free / (kd_qss + free) if (kd_qss + free) > 0 else 0.0
        dy = np.zeros(size)
        dy[0] = -kel * free * v1 - kint * complex_ * v1
        dy[1] = ksyn - kdeg * (total_target - complex_) - kint * complex_
        if has_periph:
            flux = q * (free - y[2] / vp)
            dy[0] -= flux
            dy[2] = flux
        return dy

    y0 = np.zeros(size)
    y0[1] = ksyn / kdeg
    states = _integrate_with_doses(rhs_qss, y0, times, regimen, dose_compartment=0)
    total_drug = states[:, 0] / v1
    total_target = states[:, 1]
    free = _qss_free(np.maximum(total_drug, 0.0), np.maximum(total_target, 0.0), kd_qss)
    complex_ = total_target * free / (kd_qss + free)
    return {
        "free_drug": free,
        "free_target": np.maximum(total_target - complex_, 0.0),
        "complex": complex_,
        "total_drug": total_drug,
    }


# ------------------------------------------------------------------- PD models


def emax(conc: np.ndarray, e0: float, emax_value: float, ec50: float, hill: float = 1.0) -> np.ndarray:
    """Sigmoid Emax. ``hill = 1`` is the ordinary Emax model."""
    conc = np.maximum(np.asarray(conc, dtype=float), 0.0)
    if hill == 1.0:
        return e0 + emax_value * conc / (ec50 + conc)
    powered = np.power(conc, hill)
    return e0 + emax_value * powered / (np.power(ec50, hill) + powered)


def imax(conc: np.ndarray, e0: float, imax_value: float, ic50: float, hill: float = 1.0) -> np.ndarray:
    """Inhibitory sigmoid model; ``imax_value`` of 1 permits complete inhibition."""
    conc = np.maximum(np.asarray(conc, dtype=float), 0.0)
    powered = np.power(conc, hill)
    return e0 * (1.0 - imax_value * powered / (np.power(ic50, hill) + powered))


def effect_compartment(times: Sequence[float], conc: Sequence[float], ke0: float) -> np.ndarray:
    """Hysteresis-collapsing effect compartment, integrated on the observed grid.

    Solved exactly per interval under a linear interpolation of plasma
    concentration, so the result does not depend on how densely the profile
    was sampled — the usual explicit-Euler version does, and understates Ce
    peaks on sparse grids.
    """
    times = np.asarray(times, dtype=float)
    conc = np.asarray(conc, dtype=float)
    if times.shape != conc.shape:
        raise ValueError("times and conc must have the same length")
    if not np.all(np.isfinite(times)) or not np.all(np.isfinite(conc)) or np.any(np.diff(times) <= 0):
        raise ValueError("effect-compartment times must increase and inputs must be finite")
    if ke0 <= 0:
        raise ValueError("ke0 must be positive")
    ce = np.zeros_like(times)
    for i in range(1, len(times)):
        dt = times[i] - times[i - 1]
        if dt <= 0:
            ce[i] = ce[i - 1]
            continue
        c0, c1 = conc[i - 1], conc[i]
        slope = (c1 - c0) / dt
        decay = math.exp(-ke0 * dt)
        # Exact solution of dCe/dt = ke0 (c0 + slope*t - Ce) over [0, dt].
        ce[i] = ce[i - 1] * decay + (c0 - slope / ke0) * (1.0 - decay) + slope * dt
    return ce


IDR_TYPES = {
    1: "inhibition of production (kin)",
    2: "inhibition of loss (kout)",
    3: "stimulation of production (kin)",
    4: "stimulation of loss (kout)",
}


def indirect_response(
    times: Sequence[float],
    conc_fn: Callable[[float], float],
    kin: float,
    kout: float,
    idr_type: int,
    max_effect: float,
    c50: float,
    hill: float = 1.0,
) -> np.ndarray:
    """Dayneka-Jusko indirect response models I-IV.

    Baseline is ``kin / kout`` by construction, so the four models differ in
    *how* the drug perturbs turnover, not in where the response starts. This is
    the whole point: a direct Emax fit to a delayed biomarker will absorb the
    delay into a falsely large EC50, and the two are distinguishable only by
    the shape of the return to baseline.

    ``max_effect`` is Imax for types I-II (bounded by 1 for complete
    inhibition) and Emax for types III-IV (unbounded).
    """
    _require_scipy("indirect response models")
    if idr_type not in IDR_TYPES:
        raise ValueError(f"idr_type must be one of {sorted(IDR_TYPES)}")
    if kin <= 0 or kout <= 0 or c50 <= 0:
        raise ValueError("kin, kout and C50 must be positive")

    if max_effect < 0 or hill <= 0 or (idr_type in (1, 2) and max_effect > 1):
        raise ValueError("IDR inhibition must be in [0,1]; stimulation non-negative and Hill positive")

    def drive(t: float) -> float:
        conc = max(float(conc_fn(t)), 0.0)
        powered = conc**hill
        return max_effect * powered / (c50**hill + powered)

    def rhs(t: float, y: np.ndarray) -> np.ndarray:
        fraction = drive(t)
        if idr_type == 1:
            return np.array([kin * (1.0 - fraction) - kout * y[0]])
        if idr_type == 2:
            return np.array([kin - kout * (1.0 - fraction) * y[0]])
        if idr_type == 3:
            return np.array([kin * (1.0 + fraction) - kout * y[0]])
        return np.array([kin - kout * (1.0 + fraction) * y[0]])

    times = np.atleast_1d(np.asarray(times, dtype=float))
    span = (float(min(times.min(), 0.0)), float(times.max()))
    solution = solve_ivp(
        rhs, span, [kin / kout], method="LSODA", rtol=1e-8, atol=1e-10, dense_output=True, max_step=max(span[1] / 200.0, 1e-6)
    )
    if not solution.success:  # pragma: no cover
        raise RuntimeError(f"indirect response integration failed: {solution.message}")
    return solution.sol(times)[0]


__all__ = [
    "Disposition",
    "Dose",
    "IDR_TYPES",
    "build_regimen",
    "conc_bolus",
    "conc_infusion",
    "conc_oral",
    "conc_transit",
    "disposition",
    "effect_compartment",
    "emax",
    "imax",
    "indirect_response",
    "micro_constants",
    "simulate_linear",
    "simulate_michaelis_menten",
    "simulate_tmdd",
    "steady_state_metrics",
]

````

<a id="resource-1832f2191e5674d7"></a>

### `scripts/allometry_and_fih.py`

<!-- embedded-resource: {"path":"scripts/allometry_and_fih.py","encoding":"utf-8","bytes":16823,"sha256":"6370bb60c71fd9411d6e8ce220fc0ab2a4e770b838c8e660f6a6ef0b6f59adbd"} -->
````python
#!/usr/bin/env python3
"""Allometric scaling, maturation, and first-in-human starting dose.

Two different jobs share this script because they share a failure mode: taking
a number derived for one purpose and using it for another. An HED is not a
starting dose. A NOAEL-derived MRSD is insufficient alone for high-risk
immunomodulators. Fixed allometry and generic maturation need drug-specific
justification and uncertainty assessment before extrapolation.

    python3 allometry_and_fih.py --scale --cl 5 --weight-from 70 --weight-to 15
    python3 allometry_and_fih.py --scale --cl 5 --weight-from 70 --weight-to 6 --pma-weeks 44
    python3 allometry_and_fih.py --exponent -i species.csv
    python3 allometry_and_fih.py --fih --noael rat=50,dog=10 --safety-factor 10 --human-weight 60
    python3 allometry_and_fih.py --mabel --ec50 2.5 --target-occupancy 0.2 --cl 0.2

``--exponent`` input is a table of ``species,weight,cl`` for cross-species
regression.
"""

from __future__ import annotations

import argparse
import math
from typing import Sequence

import numpy as np
from scipy.stats import t as t_dist

from _common import (
    InputError,
    Report,
    add_format_argument,
    main_wrapper,
    parse_float,
    read_table,
    require_columns,
)

# FDA, "Estimating the Maximum Safe Starting Dose in Initial Clinical Trials
# for Therapeutics in Adult Healthy Volunteers" (July 2005), Table 1. Km is the
# body-weight-to-surface-area factor; HED in mg/kg = animal mg/kg * Km_animal /
# Km_human.
KM_FACTORS = {
    "human-adult": (60.0, 37.0),
    "human-child": (20.0, 25.0),
    "mouse": (0.020, 3.0),
    "hamster": (0.080, 5.0),
    "rat": (0.150, 6.0),
    "ferret": (0.300, 7.0),
    "guinea-pig": (0.400, 8.0),
    "rabbit": (1.8, 12.0),
    "dog": (10.0, 20.0),
    "monkey": (3.0, 12.0),
    "marmoset": (0.350, 6.0),
    "squirrel-monkey": (0.600, 7.0),
    "baboon": (12.0, 20.0),
    "micro-pig": (20.0, 27.0),
    "mini-pig": (40.0, 35.0),
}

# Anderson & Holford sigmoidal maturation on post-menstrual age. The defaults
# are the widely used generic clearance values; a drug with a known
# ontogeny profile should override them.
DEFAULT_TM50_WEEKS = 54.2
DEFAULT_MATURATION_HILL = 3.92


def maturation_fraction(pma_weeks: float, tm50: float = DEFAULT_TM50_WEEKS, hill: float = DEFAULT_MATURATION_HILL) -> float:
    """Fraction of adult clearance attributable to enzyme maturation."""
    if pma_weeks <= 0:
        raise InputError("post-menstrual age must be positive")
    return pma_weeks**hill / (tm50**hill + pma_weeks**hill)


def allometric(value: float, weight_from: float, weight_to: float, exponent: float) -> float:
    return value * (weight_to / weight_from) ** exponent


def hed_mg_per_kg(animal_dose_mg_kg: float, species: str) -> float:
    if species not in KM_FACTORS:
        raise InputError(f"unknown species {species!r}; known: {', '.join(sorted(KM_FACTORS))}")
    _, km_animal = KM_FACTORS[species]
    _, km_human = KM_FACTORS["human-adult"]
    return animal_dose_mg_kg * km_animal / km_human


# ---------------------------------------------------------------- exponent


def fit_exponent(weights: np.ndarray, values: np.ndarray) -> dict[str, float]:
    """Log-log regression of a parameter on body weight across species."""
    if len(weights) < 3 or np.ptp(weights) <= 0:
        raise InputError("cross-species regression needs at least 3 species and varied weights")
    x = np.log(weights)
    y = np.log(values)
    n = len(x)
    slope, intercept = np.polyfit(x, y, 1)
    fitted = intercept + slope * x
    ss_res = float(np.sum((y - fitted) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    se_slope = math.sqrt(ss_res / (n - 2) / float(np.sum((x - x.mean()) ** 2))) if n > 2 else float("nan")
    return {
        "exponent": float(slope),
        "coefficient": float(math.exp(intercept)),
        "se_exponent": se_slope,
        "ci95_low": float(slope - float(t_dist.ppf(0.975, n - 2)) * se_slope),
        "ci95_high": float(slope + float(t_dist.ppf(0.975, n - 2)) * se_slope),
        "r2": 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan"),
        "n_species": n,
    }


def rule_of_exponents(exponent: float) -> str:
    """Mahmood & Balian's rule of exponents, stated with its own caveat."""
    if exponent < 0.55:
        return "below 0.55: simple allometry is unreliable; human clearance is likely overpredicted"
    if exponent <= 0.70:
        return "0.55-0.70: simple allometry"
    if exponent <= 1.00:
        return "0.71-1.00: historical rule suggests lifespan scaling; do not apply without drug-specific justification"
    return "above 1.00: historical rule suggests brain-weight scaling; do not apply without drug-specific justification"


# --------------------------------------------------------------------- CLI


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Allometric scaling, paediatric maturation, and first-in-human dose estimation.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    mode = parser.add_argument_group("mode (choose one)")
    mode.add_argument("--scale", action="store_true", help="scale parameters between two body weights")
    mode.add_argument("--exponent", action="store_true", help="estimate the allometric exponent from species data")
    mode.add_argument("--fih", action="store_true", help="NOAEL-based human equivalent dose and MRSD")
    mode.add_argument("--mabel", action="store_true", help="illustrative equilibrium occupancy/dose-rate calculation; not a complete MABEL")

    parser.add_argument("-i", "--input", help="species table for --exponent (species,weight,cl)")
    parser.add_argument("--cl", type=float, help="clearance at the reference weight")
    parser.add_argument("--volume", type=float, help="volume at the reference weight")
    parser.add_argument("--weight-from", type=float, default=70.0, help="reference weight, kg (default: 70)")
    parser.add_argument("--weight-to", type=float, help="target weight, kg")
    parser.add_argument("--cl-exponent", type=float, default=0.75)
    parser.add_argument("--v-exponent", type=float, default=1.0)
    parser.add_argument("--pma-weeks", type=float, help="post-menstrual age; adds a maturation factor")
    parser.add_argument("--tm50", type=float, default=DEFAULT_TM50_WEEKS)
    parser.add_argument("--maturation-hill", type=float, default=DEFAULT_MATURATION_HILL)

    parser.add_argument("--noael", help="comma-separated species=mg/kg, e.g. rat=50,dog=10")
    parser.add_argument("--safety-factor", type=float, default=10.0)
    parser.add_argument("--human-weight", type=float, default=60.0, help="kg, for converting MRSD to a total dose")

    parser.add_argument("--ec50", type=float, help="in vitro potency (same units as the target concentration)")
    parser.add_argument("--target-occupancy", type=float, default=0.10, help="fraction of target engagement to aim for")
    parser.add_argument("--weight", type=float, default=70.0)
    parser.add_argument("--mabel-safety-factor", type=float, default=1.0)
    add_format_argument(parser)
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from _common import validate_numeric_args
    validate_numeric_args(args)
    chosen = [m for m in ("scale", "exponent", "fih", "mabel") if getattr(args, m)]
    if len(chosen) != 1:
        raise InputError("choose exactly one of --scale, --exponent, --fih, --mabel")
    report = Report()
    for name in ("weight_from", "weight_to", "human_weight", "weight", "safety_factor", "mabel_safety_factor", "tm50", "maturation_hill", "cl", "volume", "ec50", "pma_weeks"):
        value = getattr(args, name)
        if value is not None and value <= 0:
            raise InputError(f"--{name.replace('_', '-')} must be positive")

    if args.scale:
        if args.weight_to is None:
            raise InputError("--scale needs --weight-to")
        if args.cl is None and args.volume is None:
            raise InputError("--scale needs --cl and/or --volume")
        rows = []
        maturation = maturation_fraction(args.pma_weeks, args.tm50, args.maturation_hill) if args.pma_weeks else 1.0
        if args.cl is not None:
            size_only = allometric(args.cl, args.weight_from, args.weight_to, args.cl_exponent)
            rows.append(
                {
                    "parameter": "CL",
                    "reference": args.cl,
                    "exponent": args.cl_exponent,
                    "size_scaled": size_only,
                    "maturation_factor": maturation,
                    "final": size_only * maturation,
                }
            )
        if args.volume is not None:
            size_only = allometric(args.volume, args.weight_from, args.weight_to, args.v_exponent)
            rows.append(
                {
                    "parameter": "V",
                    "reference": args.volume,
                    "exponent": args.v_exponent,
                    "size_scaled": size_only,
                    "maturation_factor": 1.0,
                    "final": size_only,
                }
            )
        report.table(f"scaled from {args.weight_from} kg to {args.weight_to} kg", rows)
        report.note("This helper applies maturation to clearance only; developmental volume changes need a separate justified model.")
        if args.pma_weeks:
            report.scalar("post_menstrual_age_weeks", args.pma_weeks)
            report.scalar("maturation_fraction_of_adult_cl", maturation)
            report.note(
                f"maturation uses TM50 = {args.tm50} weeks PMA and Hill = {args.maturation_hill} "
                "(illustrative). Justify drug/pathway-specific ontogeny and uncertainty before extrapolation."
            )
        else:
            if args.weight_to < 20:
                report.finding(
                    "scaling below 20 kg using size alone; assess age, drug-specific maturation and organ function. A generic PMA multiplier does not validate the prediction."
                )
        report.note("allometry is a covariate model for size, not evidence of a mechanism")

    elif args.exponent:
        if not args.input:
            raise InputError("--exponent needs -i with columns species,weight,cl")
        rows = read_table(args.input)
        require_columns(rows, ["weight", "cl"], str(args.input))
        weights = np.asarray([parse_float(r["weight"], "weight") for r in rows], dtype=float)
        values = np.asarray([parse_float(r["cl"], "cl") for r in rows], dtype=float)
        if np.any(weights <= 0) or np.any(values <= 0):
            raise InputError("weights and clearances must be positive")
        fit = fit_exponent(weights, values)
        for key, value in fit.items():
            report.scalar(key, value)
        report.scalar("rule_of_exponents", rule_of_exponents(fit["exponent"]))
        report.table(
            "observed vs fitted",
            [
                {
                    "species": r.get("species", f"#{i + 1}"),
                    "weight_kg": w,
                    "cl_observed": v,
                    "cl_fitted": fit["coefficient"] * w ** fit["exponent"],
                    "fold_error": (fit["coefficient"] * w ** fit["exponent"]) / v,
                }
                for i, (r, w, v) in enumerate(zip(rows, weights, values))
            ],
        )
        if fit["n_species"] < 4:
            report.finding(
                f"exponent estimated from {fit['n_species']} species; the confidence interval "
                f"({fit['ci95_low']:.2f} to {fit['ci95_high']:.2f}) is too wide to distinguish 0.75 from "
                "most alternatives"
            )
        if not (fit["ci95_low"] <= 0.75 <= fit["ci95_high"]):
            report.note("the 95% interval excludes 0.75; a fixed-exponent model would be misspecified here")
        report.note(
            "Cross-species allometry depends on species relevance, binding, pathways and input uncertainty. It is one exploratory input, not a validated starting-dose prediction."
        )

    elif args.fih:
        if not args.noael:
            raise InputError("--fih needs --noael, e.g. --noael rat=50,dog=10")
        entries = []
        for chunk in args.noael.split(","):
            if "=" not in chunk:
                raise InputError(f"--noael entries look like species=mg/kg; got {chunk!r}")
            species, dose_text = chunk.split("=", 1)
            species = species.strip().lower()
            dose = parse_float(dose_text, f"NOAEL for {species}")
            if dose is None or dose <= 0:
                raise InputError(f"NOAEL for {species} must be positive")
            hed = hed_mg_per_kg(dose, species)
            weight, km = KM_FACTORS[species]
            entries.append(
                {
                    "species": species,
                    "noael_mg_kg": dose,
                    "reference_weight_kg": weight,
                    "km": km,
                    "divide_by": KM_FACTORS["human-adult"][1] / km,
                    "hed_mg_kg": hed,
                }
            )
        report.table("human equivalent dose by species", entries)
        most_sensitive = min(entries, key=lambda e: e["hed_mg_kg"])
        mrsd = most_sensitive["hed_mg_kg"] / args.safety_factor
        report.scalar("lowest_hed_species", most_sensitive["species"])
        report.scalar("lowest_hed_mg_kg", most_sensitive["hed_mg_kg"])
        report.scalar("safety_factor", args.safety_factor)
        report.scalar("mrsd_mg_kg", mrsd)
        report.scalar("mrsd_total_mg", mrsd * args.human_weight)
        report.note(
            "HED conversion uses body-surface-area scaling from FDA's 2005 maximum-safe-starting-dose "
            "guidance, Table 1. It applies to small molecules; for biologics whose clearance is not "
            "surface-area-related, mg/kg or exposure matching is generally more appropriate."
        )
        report.note(
            "The calculator selects the lowest numerical HED. Establish pharmacological/toxicological species relevance before choosing a starting-dose basis."
        )
        if args.safety_factor < 10:
            report.finding(
                f"safety factor of {args.safety_factor} is below the default 10; a reduction has to be "
                "justified, and an increase is expected for steep dose-response, irreversible toxicity, "
                "novel targets, or nonlinear PK"
            )
        report.finding(
            "MRSD from a NOAEL is not appropriate on its own for agonist immunomodulators or other "
            "agents with a plausible risk of severe on-target toxicity. Integrate NOAEL, pharmacologically active dose, MABEL, exposure and uncertainty; --mabel is only a simplified calculation"
        )

    else:  # --mabel
        if args.ec50 is None:
            raise InputError("--mabel needs --ec50")
        if not 0 < args.target_occupancy < 1:
            raise InputError("--target-occupancy must be between 0 and 1")
        if args.cl is None:
            raise InputError("--mabel needs --cl to calculate a model-implied dose rate")
        target_conc = args.ec50 * args.target_occupancy / (1.0 - args.target_occupancy)
        # Steady-state-equivalent dose to reach the target average concentration.
        dose_rate = target_conc * args.cl
        report.scalar("ec50", args.ec50)
        report.scalar("target_fractional_effect_or_occupancy", args.target_occupancy)
        report.scalar("target_concentration", target_conc)
        report.scalar("clearance", args.cl)
        report.scalar("dose_rate_for_target_concentration", dose_rate)
        report.scalar("dose_rate_with_safety_factor", dose_rate / args.mabel_safety_factor)
        report.note(
            "This simplified calculation inverts a fractional Emax/equilibrium occupancy curve. A full MABEL assessment integrates human biology, exposure, target engagement and uncertainty."
        )
        report.note(
            "The EC50 formula describes a fractional Emax response. For receptor occupancy, supply a justified Kd instead: functional EC50 need not equal Kd. Concentration times CL is amount/time (e.g. mg/L times L/h gives mg/h), not an initial dose. TMDD and time-varying target require a mechanistic model."
        )
        report.finding(
            "MABEL requires human-cell in vitro potency, target expression in the relevant tissue, and "
            "a defined concentration-occupancy relationship. Confirm all three are drug-specific before "
            "using this number."
        )

    return report.emit(args.format)


if __name__ == "__main__":
    raise SystemExit(main_wrapper(run))

````

<a id="resource-165fef1c775c3660"></a>

### `scripts/bioequivalence.py`

<!-- embedded-resource: {"path":"scripts/bioequivalence.py","encoding":"utf-8","bytes":18062,"sha256":"d5090621efb01faccd60e5bd20895f90fa6591abefa2309b6e26996a6e97e85d"} -->
````python
#!/usr/bin/env python3
"""Conventional average bioequivalence and numerical sample-size planning.

The CLI supports complete RT/TR 2x2 crossover and independent parallel data.
It rejects replicate/reference-scaled analysis, which requires a design-specific
model. Retained scalar scaling functions are arithmetic aids only.

    python3 bioequivalence.py -i be.csv --design 2x2 --metric auc
    python3 bioequivalence.py --power --cv 0.30 --gmr 0.95 --target-power 0.80

Input: subject,treatment(T/R),value, plus sequence and period for crossover.
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from _common import (
    InputError,
    Report,
    add_format_argument,
    main_wrapper,
    parse_float,
    read_table,
    require_columns,
)

try:
    from scipy.stats import chi2, norm
    from scipy.stats import t as t_dist
except ImportError as exc:  # pragma: no cover
    raise SystemExit("bioequivalence.py needs scipy: uv pip install scipy") from exc


# The FDA regulatory constant: ln(1.25) / 0.25, the point at which the scaled
# criterion coincides with the conventional limits at sigma_w0 = 0.25.
THETA_FDA = math.log(1.25) / 0.25
# EMA's ABEL widening coefficient, and the CVwR at which widening is capped.
K_ABEL = 0.760
CV_ABEL_CAP = 0.50
SWR_ABEL_CAP = math.sqrt(math.log(1.0 + CV_ABEL_CAP**2))
CV_SCALING_THRESHOLD = 0.30


def cv_from_s2(s2: float) -> float:
    return math.sqrt(math.exp(s2) - 1.0)


def s2_from_cv(cv: float) -> float:
    return math.log(1.0 + cv**2)


# ------------------------------------------------------------------ average BE


@dataclass
class AverageBE:
    gmr: float
    ci_low: float
    ci_high: float
    df: int
    se: float
    cv_within: float | None
    n_subjects: int
    method: str


def crossover_2x2(records: list[dict], design: str = "2x2") -> AverageBE:
    """Crossover analysis via within-subject period differences.

    Averaging the sequence-specific mean differences cancels the period effect
    exactly, which is the whole reason a crossover is run. The estimate and its
    standard error are identical to what a sequence/subject(sequence)/period/
    treatment ANOVA gives on balanced or unbalanced data, without building the
    design matrix.

    Replicate designs are rejected; repeated treatments need a different model.
    """
    if design != "2x2":
        raise InputError("replicate designs need a design-specific period/sequence model; use FDA Appendix G or validated replicateBE tooling")
    by_subject: dict[str, dict[str, list[float]]] = {}
    sequences: dict[str, str] = {}
    for row in records:
        by_subject.setdefault(row["subject"], {}).setdefault(row["treatment"], []).append(row["logvalue"])
        if row.get("sequence"):
            sequences[row["subject"]] = row["sequence"]

    for subject, treatments in by_subject.items():
        if set(treatments) != {"T", "R"} or any(len(v) != 1 for v in treatments.values()):
            raise InputError(f"subject {subject}: 2x2 analysis requires exactly one T and one R; handle incomplete records explicitly")
        if sequences.get(subject) not in {"RT", "TR"}:
            raise InputError("2x2 analysis requires RT/TR sequence and periods 1/2")
        subject_rows = [r for r in records if r["subject"] == subject]
        if {str(r.get("period")) for r in subject_rows} != {"1", "2"}:
            raise InputError(f"subject {subject}: expected periods 1 and 2")
        if any(r.get("sequence") != sequences[subject] or r["treatment"] != sequences[subject][int(r["period"])-1] for r in subject_rows):
            raise InputError(f"subject {subject}: treatment, period and sequence disagree")
    if set(sequences.values()) != {"RT", "TR"}:
        raise InputError("both RT and TR sequences are required to separate period and treatment")
    differences: dict[str, list[float]] = {}
    for subject, treatments in by_subject.items():
        if "T" not in treatments or "R" not in treatments:
            continue  # incomplete subject: dropped, as in the standard analysis
        diff = float(np.mean(treatments["T"])) - float(np.mean(treatments["R"]))
        sequence = sequences.get(subject, "?")
        differences.setdefault(sequence, []).append(diff)

    total = sum(len(v) for v in differences.values())
    if total < 3:
        raise InputError("fewer than 3 subjects completed both treatments")

    means = {seq: float(np.mean(v)) for seq, v in differences.items()}
    estimate = float(np.mean(list(means.values())))
    pooled_num = sum(float(np.var(v, ddof=1)) * (len(v) - 1) for v in differences.values() if len(v) > 1)
    pooled_den = sum(len(v) - 1 for v in differences.values())
    s2d = pooled_num / pooled_den
    se = math.sqrt(s2d / 4.0 * sum(1.0 / len(v) for v in differences.values()))
    df = pooled_den
    s2w = s2d / 2.0
    method = "2x2 crossover (period effect removed)"

    crit = float(t_dist.ppf(0.95, df))
    return AverageBE(
        gmr=math.exp(estimate),
        ci_low=math.exp(estimate - crit * se),
        ci_high=math.exp(estimate + crit * se),
        df=df,
        se=se,
        cv_within=cv_from_s2(s2w) if s2w > 0 else None,
        n_subjects=total,
        method=method,
    )


def parallel_design(records: list[dict]) -> AverageBE:
    if len({r["subject"] for r in records}) != len(records):
        raise InputError("parallel analysis requires one independent record per subject")
    test = np.asarray([r["logvalue"] for r in records if r["treatment"] == "T"])
    ref = np.asarray([r["logvalue"] for r in records if r["treatment"] == "R"])
    if len(test) < 2 or len(ref) < 2:
        raise InputError("a parallel design needs at least 2 subjects per arm")
    n1, n2 = len(test), len(ref)
    pooled = ((n1 - 1) * test.var(ddof=1) + (n2 - 1) * ref.var(ddof=1)) / (n1 + n2 - 2)
    se = math.sqrt(pooled * (1.0 / n1 + 1.0 / n2))
    df = n1 + n2 - 2
    estimate = float(test.mean() - ref.mean())
    crit = float(t_dist.ppf(0.95, df))
    return AverageBE(
        gmr=math.exp(estimate),
        ci_low=math.exp(estimate - crit * se),
        ci_high=math.exp(estimate + crit * se),
        df=df,
        se=se,
        cv_within=cv_from_s2(float(pooled)),  # total, not within-subject
        n_subjects=n1 + n2,
        method="parallel (pooled variance; the CV shown is total, not within-subject)",
    )


# -------------------------------------------------------------- scaled BE


@dataclass
class ReferenceVariability:
    s2wr: float
    df: int
    n_subjects: int

    @property
    def swr(self) -> float:
        return math.sqrt(self.s2wr)

    @property
    def cvwr(self) -> float:
        return cv_from_s2(self.s2wr)


def reference_variability(records: list[dict]) -> ReferenceVariability:
    """Descriptive unadjusted replicate variance; NOT design-adjusted BE variance.

    Period/sequence effects contaminate this quantity. Do not supply it to a
    regulatory scaled analysis; the CLI rejects that unsupported workflow.
    """
    numerator = 0.0
    df = 0
    subjects = 0
    for subject in {r["subject"] for r in records}:
        values = [r["logvalue"] for r in records if r["subject"] == subject and r["treatment"] == "R"]
        if len(values) < 2:
            continue
        numerator += float(np.var(values, ddof=1)) * (len(values) - 1)
        df += len(values) - 1
        subjects += 1
    if df == 0:
        raise InputError(
            "no subject received the reference more than once. Reference-scaling requires a replicate "
            "design (partial replicate RRT/RTR/TRR or full replicate RTRT/TRTR) - it cannot be applied "
            "to a 2x2 study whatever the observed variability."
        )
    return ReferenceVariability(s2wr=numerator / df, df=df, n_subjects=subjects)


def abel_limits(rv: ReferenceVariability) -> tuple[float, float, bool]:
    """EMA widened acceptance limits. Returns (low, high, widened)."""
    if rv.cvwr <= CV_SCALING_THRESHOLD:
        return 0.80, 1.25, False
    swr = min(rv.swr, SWR_ABEL_CAP)
    return math.exp(-K_ABEL * swr), math.exp(K_ABEL * swr), True


def rsabe_bound(estimate: float, se: float, df_point: int, rv: ReferenceVariability) -> dict[str, float]:
    """Scalar FDA 2026 Appendix G bound; inputs must come from its design model.

    This does not establish the HVD applicability threshold, point-estimate
    constraint or validity of externally supplied variance/degrees of freedom.
    """
    if not all(math.isfinite(v) for v in (estimate, se, df_point, rv.s2wr, rv.df)) or se < 0 or df_point <= 0 or rv.s2wr < 0 or rv.df <= 0:
        raise InputError("scaled bound requires finite contrast, non-negative SE/variance and positive degrees of freedom")
    e_point = estimate**2 - se**2
    e_bound = (abs(estimate) + float(t_dist.ppf(0.95, df_point)) * se) ** 2
    h_point = -(THETA_FDA**2) * rv.s2wr
    h_bound = -(THETA_FDA**2) * rv.s2wr * rv.df / float(chi2.ppf(0.95, rv.df))
    upper = e_point + h_point + math.sqrt((e_bound - e_point) ** 2 + (h_bound - h_point) ** 2)
    return {
        "criterion_point_estimate": e_point + h_point,
        "criterion_95_upper_bound": upper,
        "passes_scaled_criterion": float(upper <= 0.0),
    }


# ------------------------------------------------------------- power / N


def tost_power(n_total: int, cv: float, gmr: float, design: str = "2x2", limits: tuple[float, float] = (0.80, 1.25)) -> float:
    """Approximate TOST power by a finite quantile grid over estimated variance.

    Equal allocation and normal log-endpoints are assumed. This is not an
    exact Owen-Q routine; verify borderline planning decisions independently.
    """
    if design not in {"2x2", "parallel"}:
        raise InputError("replicate power needs a specified sequence design and variance model; use PowerTOST")
    if not math.isfinite(cv) or cv <= 0 or not math.isfinite(gmr) or gmr <= 0:
        raise InputError("CV and GMR must be positive and finite")
    if n_total < 4 or n_total % 2:
        raise InputError("power calculation requires an even total N >= 4 for equal allocation")
    sigma = math.sqrt(s2_from_cv(cv))
    delta = math.log(gmr)
    theta_low, theta_high = math.log(limits[0]), math.log(limits[1])

    if design == "parallel":
        df = n_total - 2
        factor = math.sqrt(2.0 / (n_total / 2.0))  # equal arms
    elif design == "2x2":
        df = n_total - 2
        factor = math.sqrt(2.0 / n_total)
    if df < 1:
        return 0.0

    crit = float(t_dist.ppf(0.95, df))
    # s^2 * df / sigma^2 ~ chi2_df
    grid = np.linspace(1e-6, 1 - 1e-6, 2001)
    chi_values = chi2.ppf(grid, df)
    s_values = np.sqrt(chi_values / df) * sigma
    se_values = s_values * factor
    upper = (theta_high - crit * se_values - delta) / (sigma * factor)
    lower = (theta_low + crit * se_values - delta) / (sigma * factor)
    conditional = np.clip(norm.cdf(upper) - norm.cdf(lower), 0.0, 1.0)
    return float(np.mean(conditional))


def sample_size(cv: float, gmr: float, target: float, design: str = "2x2", limits: tuple[float, float] = (0.80, 1.25)) -> tuple[int, float]:
    if not 0 < target < 1:
        raise InputError("target power must be in (0,1)")
    step = 2
    for n in range(4, 5002, step):
        power = tost_power(n, cv, gmr, design, limits)
        if power >= target:
            return n, power
    raise InputError("no sample size below 5000 reaches the target power; the GMR is too far from 1")


# --------------------------------------------------------------------- CLI


def load_records(args: argparse.Namespace) -> list[dict]:
    rows = read_table(args.input)
    require_columns(rows, [args.subject_column, args.treatment_column, args.value_column], str(args.input))
    records = []
    for index, row in enumerate(rows, start=1):
        treatment = row[args.treatment_column].strip().upper()
        if treatment in {"T", "TEST"}:
            treatment = "T"
        elif treatment in {"R", "REF", "REFERENCE"}:
            treatment = "R"
        else:
            raise InputError(f"row {index}: treatment must be T or R, got {row[args.treatment_column]!r}")
        value = parse_float(row[args.value_column], f"{args.value_column} (row {index})")
        if value is None or value <= 0:
            raise InputError(f"row {index}: value must be positive to log-transform, got {value!r}")
        records.append(
            {
                "subject": row[args.subject_column].strip(),
                "treatment": treatment,
                "value": value,
                "logvalue": math.log(value),
                "sequence": (row.get("sequence") or "").strip().upper(),
                "period": (row.get("period") or "").strip(),
            }
        )
    return records


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Average, reference-scaled, and prospective bioequivalence calculations.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("-i", "--input")
    parser.add_argument("--design", choices=("2x2", "parallel", "replicate"), default="2x2")
    parser.add_argument("--metric", default="", help="label for the metric being tested, used in output only")
    parser.add_argument("--subject-column", default="subject")
    parser.add_argument("--treatment-column", default="treatment")
    parser.add_argument("--value-column", default="value")
    parser.add_argument(
        "--scaling",
        choices=("none", "abel", "rsabe", "both"),
        default="none",
        help="unsupported: requires external design-specific analysis",
    )
    parser.add_argument("--limits", default="0.80,1.25", help="acceptance limits for average BE (default: 0.80,1.25)")
    parser.add_argument("--nti", action="store_true", help="narrow therapeutic index: apply 90.00-111.11%% limits")
    parser.add_argument("--power", action="store_true", help="prospective power / sample size instead of an analysis")
    parser.add_argument("--cv", type=float, help="assumed within-subject CV (as a fraction) for --power")
    parser.add_argument("--gmr", type=float, default=0.95, help="assumed true GMR for --power (default: 0.95)")
    parser.add_argument("--target-power", type=float, default=0.80)
    parser.add_argument("--n", type=int, help="compute power at this N instead of solving for N")
    add_format_argument(parser)
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from _common import validate_numeric_args
    validate_numeric_args(args)
    report = Report()

    limits = (0.90, 1.1111) if args.nti else tuple(parse_float(x, "acceptance limit") for x in args.limits.split(","))
    if len(limits) != 2 or not all(math.isfinite(x) and x > 0 for x in limits) or limits[0] >= limits[1]:
        raise InputError(f"--limits must be low,high with low < high; got {args.limits!r}")

    if args.design == "replicate" or args.scaling != "none":
        raise InputError("replicate/reference-scaling requires a design-specific validated analysis (FDA 2026 Appendix G, replicateBE); this CLI supports 2x2 and parallel ABE only")
    if args.power:
        if args.cv is None:
            raise InputError("--power needs --cv")
        if args.n:
            power = tost_power(args.n, args.cv, args.gmr, args.design, limits)
            report.scalar("n_total", args.n)
            report.scalar("power", power)
        else:
            n, power = sample_size(args.cv, args.gmr, args.target_power, args.design, limits)
            report.scalar("n_total_required", n)
            report.scalar("achieved_power", power)
        report.scalar("assumed_cv_within", args.cv)
        report.scalar("assumed_gmr", args.gmr)
        report.scalar("acceptance_limits", f"{limits[0]:.4f}-{limits[1]:.4f}")
        report.note(
            "Power is approximated by numerical integration over the sampling distribution of the estimated "
            "standard deviation; the normal approximation overstates it at these sample sizes."
        )
        report.note(
            "Planning depends jointly on GMR, CV, allocation and dropout. Assess plausible GMR/CV scenarios and inflate for dropout; the returned N is evaluable subjects."
        )
        return report.emit(args.format)

    if not args.input:
        raise InputError("give -i INPUT for an analysis, or --power for a sample-size calculation")

    records = load_records(args)
    label = args.metric or args.value_column

    result = parallel_design(records) if args.design == "parallel" else crossover_2x2(records, args.design)
    passes = limits[0] <= result.ci_low and result.ci_high <= limits[1]

    report.scalar("metric", label)
    report.scalar("design", args.design)
    report.scalar("analysis", result.method)
    report.scalar("n_subjects", result.n_subjects)
    report.scalar("gmr_pct", 100.0 * result.gmr)
    report.scalar("ci90_low_pct", 100.0 * result.ci_low)
    report.scalar("ci90_high_pct", 100.0 * result.ci_high)
    report.scalar("acceptance_limits_pct", f"{100 * limits[0]:.2f}-{100 * limits[1]:.2f}")
    report.scalar("average_be_met", passes)
    report.scalar("degrees_of_freedom", result.df)
    if result.cv_within is not None:
        report.scalar(
            "cv_within_pct",
            100.0 * result.cv_within,
        )

    if not passes:
        report.finding(
            f"{label}: the 90% CI ({100 * result.ci_low:.2f}-{100 * result.ci_high:.2f}%) is not contained "
            f"in {100 * limits[0]:.2f}-{100 * limits[1]:.2f}%; average bioequivalence is not demonstrated"
        )
    if args.nti:
        report.note("narrow therapeutic index limits applied (90.00-111.11%)")

    report.note("all statistics computed on the natural-log scale; ratios are geometric means")
    return report.emit(args.format)


if __name__ == "__main__":
    raise SystemExit(main_wrapper(run))

````

<a id="resource-f94d09c76ba2687b"></a>

### `scripts/check_popk_dataset.py`

<!-- embedded-resource: {"path":"scripts/check_popk_dataset.py","encoding":"utf-8","bytes":18138,"sha256":"21113e33185cd1ba5dc612eceddb89e704122f5f5a794663ed7dad0b146fa1fd"} -->
````python
#!/usr/bin/env python3
"""Check common NONMEM-style population PK dataset conventions.

This is a partial sanity checker, not an NM-TRAN emulator. Verify actual event
ordering, numeric/censored DV conventions, dose history and the model's input
mapping. Advanced MDV/SS, pure PD and multi-analyte datasets need tailored checks.

    python3 check_popk_dataset.py -i nmdata.csv
    python3 check_popk_dataset.py -i nmdata.csv --covariates WT,CRCL --time-varying WT

Exit 1 means a finding at or above --fail-on; --strict also fails on warnings.
"""

from __future__ import annotations

import argparse
import math
from collections import Counter
from typing import Sequence

from _common import (
    Report,
    add_format_argument,
    main_wrapper,
    read_table,
)

SEVERITY_ORDER = {"note": 0, "warning": 1, "error": 2}

# NONMEM data item conventions. EVID 3 resets the system, 4 resets and doses.
EVID_MEANINGS = {
    "0": "observation",
    "1": "dose",
    "2": "other-type event (no dose, no observation)",
    "3": "reset",
    "4": "reset and dose",
}

MISSING = {"", ".", "na", "n/a", "nan", "null", "none"}


def _num(value: str) -> float | None:
    text = (value or "").strip()
    if text.lower() in MISSING:
        return None
    try:
        value = float(text)
        return value if math.isfinite(value) else None
    except ValueError:
        return None


def _is_missing(value: str) -> bool:
    return (value or "").strip().lower() in MISSING


class Findings:
    def __init__(self) -> None:
        self.items: list[dict[str, object]] = []

    def add(self, severity: str, check: str, detail: str, rows: Sequence[int] = ()) -> None:
        listed = list(rows)[:8]
        self.items.append(
            {
                "severity": severity,
                "check": check,
                "detail": detail,
                "n_records": len(rows),
                "example_rows": ", ".join(str(r) for r in listed) + ("..." if len(rows) > 8 else ""),
            }
        )

    def max_severity(self) -> int:
        return max((SEVERITY_ORDER[i["severity"]] for i in self.items), default=-1)


# ------------------------------------------------------------------ checks


def check_dataset(rows: list[dict[str, str]], args: argparse.Namespace) -> tuple[Findings, dict]:
    found = Findings()
    columns = list(rows[0].keys())
    upper = {c.lower(): c for c in columns}

    def col(name: str) -> str | None:
        return upper.get(name.lower())

    id_col = col(args.id_column)
    time_col = col(args.time_column)
    dv_col = col(args.dv_column)
    amt_col = col(args.amt_column)
    evid_col, mdv_col = col("evid"), col("mdv")
    rate_col, ss_col, ii_col, addl_col = col("rate"), col("ss"), col("ii"), col("addl")

    for required, name in ((id_col, args.id_column), (time_col, args.time_column), (dv_col, args.dv_column)):
        if required is None:
            found.add("error", "required column", f"no '{name}' column; NONMEM cannot build a dataset without it")
    if amt_col is None:
        found.add("error", "required column", "no AMT column: without it no dose is ever administered")
    if evid_col is None:
        found.add(
            "warning",
            "EVID absent",
            "no EVID column. NONMEM then infers events from AMT, which works only if every dose "
            "record has AMT>0 and every observation has AMT=0 or missing. Supplying EVID is safer.",
        )
    if not id_col or not time_col:
        return found, {}

    # ---- column-name hazards
    long_names = [c for c in columns if len(c) > 20]
    if long_names:
        found.add("note", "column names", f"unusually long column name(s): {', '.join(long_names[:4])}")
    non_alnum = [c for c in columns if not c.replace("_", "").isalnum()]
    if non_alnum:
        found.add(
            "warning",
            "column names",
            f"column name(s) with characters NM-TRAN will reject in $INPUT: {', '.join(non_alnum[:6])}",
        )

    # ---- per-record checks
    bad_dv_text, neg_time, neg_conc, bad_evid = [], [], [], []
    dose_without_amt, obs_with_amt, obs_missing_dv, mdv_conflict = [], [], [], []
    rate_issues, ss_missing_ii, addl_missing_ii, zero_ii = [], [], [], []

    subjects: dict[str, list[tuple[int, dict[str, str]]]] = {}
    for index, row in enumerate(rows, start=2):  # header is line 1
        subject = (row.get(id_col) or "").strip()
        subjects.setdefault(subject, []).append((index, row))

        evid = (row.get(evid_col) or "0").strip() if evid_col else None
        if evid_col and evid not in EVID_MEANINGS and not _is_missing(evid):
            bad_evid.append(index)

        time = _num(row.get(time_col, ""))
        if time is None:
            found.add("error", "TIME not numeric", f"row {index}: TIME is {row.get(time_col)!r}", [index])
        elif time < 0 and not args.allow_negative_time:
            neg_time.append(index)

        dv_raw = row.get(dv_col, "") if dv_col else ""
        amt = _num(row.get(amt_col, "")) if amt_col else None
        is_dose = (evid in {"1", "4"}) if evid_col else bool(amt and amt > 0)
        is_obs = (evid == "0") if evid_col else not is_dose

        if is_obs:
            if not _is_missing(dv_raw) and _num(dv_raw) is None:
                bad_dv_text.append(index)
            value = _num(dv_raw)
            if value is not None and value < 0:
                neg_conc.append(index)
            mdv = (row.get(mdv_col) or "0").strip() if mdv_col else "0"
            if _is_missing(dv_raw) and mdv != "1":
                obs_missing_dv.append(index)
            if not _is_missing(dv_raw) and mdv == "1":
                mdv_conflict.append(index)
            if amt not in (None, 0.0):
                obs_with_amt.append(index)
        if is_dose and (amt is None or amt <= 0) and not (ss_col and (_num(row.get(ss_col, "")) or 0) > 0 and rate_col and (_num(row.get(rate_col, "")) or 0) > 0):
            dose_without_amt.append(index)

        if rate_col and not _is_missing(row.get(rate_col, "")):
            rate = _num(row.get(rate_col, ""))
            if rate is None or (rate < 0 and rate not in (-1.0, -2.0)):
                rate_issues.append(index)
        if ss_col and (row.get(ss_col) or "0").strip() not in {"0", "", "."}:
            ii = _num(row.get(ii_col, "")) if ii_col else None
            constant_infusion = amt in (None, 0.0) and (_num(row.get(rate_col, "")) or 0) > 0
            if (ii is None or ii <= 0) and not constant_infusion:
                ss_missing_ii.append(index)
        if addl_col and (_num(row.get(addl_col, "")) or 0) > 0:
            ii = _num(row.get(ii_col, "")) if ii_col else None
            if ii is None:
                addl_missing_ii.append(index)
            elif ii <= 0:
                zero_ii.append(index)

    if bad_dv_text:
        found.add(
            "error",
            "non-numeric DV",
            "DV contains nonnumeric or nonfinite text (for example BLQ). Do not rely on parsing or "
            "automatic recoding to represent censoring. Recode to a numeric "
            "value plus a BLQ flag column and choose an M-method.",
            bad_dv_text,
        )
    if neg_time:
        found.add("error", "negative TIME", "TIME before zero without --allow-negative-time", neg_time)
    if neg_conc:
        found.add("warning", "negative DV", "negative concentrations in observation records", neg_conc)
    if bad_evid:
        found.add("error", "invalid EVID", f"EVID outside {sorted(EVID_MEANINGS)}", bad_evid)
    if dose_without_amt:
        found.add("error", "dose without AMT", "EVID marks a dose but AMT is missing or not positive", dose_without_amt)
    if obs_with_amt:
        found.add(
            "warning",
            "observation carries AMT",
            "records marked as observations also carry a non-zero AMT; if EVID is dropped from $INPUT "
            "these become doses",
            obs_with_amt,
        )
    if obs_missing_dv:
        found.add("error", "missing DV with MDV=0", "observation record has no DV but is not flagged MDV=1", obs_missing_dv)
    if mdv_conflict:
        found.add("warning", "MDV=1 with a DV present", "the observation will be ignored by the estimation", mdv_conflict)
    if rate_issues:
        found.add("error", "invalid RATE", "RATE must be 0 (bolus), >0 (known infusion rate), -1 (modelled rate), or -2 (modelled duration)", rate_issues)
    if ss_missing_ii:
        found.add("error", "SS without II", "a steady-state record needs a positive II", ss_missing_ii)
    if addl_missing_ii:
        found.add("error", "ADDL without II", "ADDL needs positive II; invalid events must be corrected before NM-TRAN/PREDPP", addl_missing_ii)
    if zero_ii:
        found.add("error", "ADDL with II<=0", "II must be positive for ADDL to place additional doses", zero_ii)

    seen_ids, previous_id = set(), None
    for row in rows:
        sid = row.get(id_col, "")
        if sid != previous_id and sid in seen_ids:
            found.add("error", "noncontiguous ID", f"subject {sid} occurs in separate blocks")
        seen_ids.add(sid)
        previous_id = sid
        if _num(sid) is None:
            found.add("error", "ID not numeric", "NONMEM ID must be numeric")

    # ---- per-subject checks
    no_obs, no_dose, unsorted, duplicated, first_not_dose = [], [], [], [], []
    obs_counts, dose_counts = [], []
    for subject, records in subjects.items():
        if subject == "":
            found.add("error", "blank ID", "records with an empty ID column", [r[0] for r in records])
            continue
        times = []
        n_obs = n_dose = 0
        for index, row in records:
            time = _num(row.get(time_col, ""))
            times.append((time, index))
            evid = (row.get(evid_col) or "0").strip() if evid_col else None
            amt = _num(row.get(amt_col, "")) if amt_col else None
            if (evid in {"1", "4"}) if evid_col else bool(amt and amt > 0):
                n_dose += 1
            elif (evid == "0") if evid_col else True:
                if not _is_missing(row.get(dv_col, "")) and (not mdv_col or _num(row.get(mdv_col, "0")) in (0, None)):
                    n_obs += 1
        obs_counts.append(n_obs)
        dose_counts.append(n_dose)
        if n_obs == 0:
            no_obs.append(subject)
        if n_dose == 0:
            no_dose.append(subject)
        numeric = [t for t, _ in times if t is not None]
        previous_time = None
        decreased = False
        for _, row in records:
            current_time = _num(row.get(time_col, ""))
            reset = evid_col and row.get(evid_col) in {"3", "4"}
            if current_time is not None and previous_time is not None and current_time < previous_time and not reset:
                decreased = True
            if current_time is not None:
                previous_time = current_time
        if decreased:
            unsorted.append(subject)
        counts = Counter(numeric)
        if any(v > 1 for v in counts.values()):
            duplicated.append(subject)
        if records:
            first_evid = (records[0][1].get(evid_col) or "0").strip() if evid_col else None
            first_amt = _num(records[0][1].get(amt_col, "")) if amt_col else None
            is_dose_first = (first_evid in {"1", "4"}) if evid_col else bool(first_amt and first_amt > 0)
            if not is_dose_first:
                first_not_dose.append(subject)

    if no_obs:
        found.add(
            "error",
            "subject with no observations",
            f"{len(no_obs)} subject(s) contribute no DV: {', '.join(no_obs[:6])}. Their ETAs are drawn "
            "entirely from the prior and they inflate the apparent N of the analysis.",
        )
    if no_dose:
        found.add("error", "subject with no dose", f"{len(no_dose)} subject(s) have observations but no dose: {', '.join(no_dose[:6])}")
    if unsorted:
        found.add("error", "TIME not sorted", f"{len(unsorted)} subject(s) have out-of-order TIME: {', '.join(unsorted[:6])}")
    if duplicated:
        found.add(
            "warning",
            "duplicate TIME within a subject",
            f"{len(duplicated)} subject(s) have records sharing a timestamp: {', '.join(duplicated[:6])}. "
            "NONMEM applies them in file order, so a dose and an observation at the same time give a "
            "pre-dose or post-dose value depending purely on which row came first.",
        )
    if first_not_dose:
        found.add(
            "note",
            "first record is not a dose",
            f"{len(first_not_dose)} subject(s) start with a non-dose record: {', '.join(first_not_dose[:6])}. "
            "Fine for a pre-dose baseline; wrong if a dose is missing.",
        )

    # ---- covariates
    for name in args.covariates:
        cov_col = col(name)
        if cov_col is None:
            found.add("error", "covariate absent", f"--covariates names '{name}' but there is no such column")
            continue
        missing_rows, non_numeric = [], []
        per_subject_values: dict[str, set[str]] = {}
        for index, row in enumerate(rows, start=2):
            raw = row.get(cov_col, "")
            subject = (row.get(id_col) or "").strip()
            per_subject_values.setdefault(subject, set()).add(raw.strip())
            if _is_missing(raw):
                missing_rows.append(index)
            elif _num(raw) is None:
                non_numeric.append(index)
        if missing_rows:
            found.add(
                "error",
                f"covariate {name} missing",
                f"{len(missing_rows)} record(s) have no value. A blank or '.' is read as 0, not as "
                f"missing, so those records enter the covariate model with {name} = 0 - a 0 kg "
                "body weight, a 0 mL/min creatinine clearance - rather than being excluded.",
                missing_rows,
            )
        if non_numeric:
            found.add("error", f"covariate {name} non-numeric", "values NM-TRAN cannot read as numbers", non_numeric)
        varying = [s for s, values in per_subject_values.items() if len(values) > 1]
        if varying and name.lower() not in {t.lower() for t in args.time_varying}:
            found.add(
                "warning",
                f"covariate {name} varies within subject",
                f"{len(varying)} subject(s) have more than one value: {', '.join(varying[:6])}. "
                "If this is intended, list it in --time-varying; if not, the model will use whichever "
                "value is on the record being evaluated.",
            )

    summary = {
        "records": len(rows),
        "subjects": len(subjects),
        "observations": sum(obs_counts),
        "dose_records": sum(dose_counts),
        "median_observations_per_subject": sorted(obs_counts)[len(obs_counts) // 2] if obs_counts else 0,
        "subjects_with_one_observation": sum(1 for c in obs_counts if c == 1),
        "columns": len(columns),
    }
    if summary["subjects"] and summary["observations"] / max(summary["subjects"], 1) < 2:
        found.add(
            "note",
            "sparse sampling",
            "fewer than two observations per subject on average. A structural model with an absorption "
            "phase is unlikely to be identifiable; consider fixing parameters from a richer study.",
        )
    return found, summary


# --------------------------------------------------------------------- CLI


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate a population PK dataset against NONMEM/nlmixr2 data conventions.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("-i", "--input", required=True)
    parser.add_argument("--id-column", default="ID")
    parser.add_argument("--time-column", default="TIME")
    parser.add_argument("--dv-column", default="DV")
    parser.add_argument("--amt-column", default="AMT")
    parser.add_argument("--covariates", default="", help="comma-separated covariate columns to check")
    parser.add_argument("--time-varying", default="", help="covariates that are expected to change within a subject")
    parser.add_argument("--allow-negative-time", action="store_true")
    parser.add_argument(
        "--fail-on",
        choices=("note", "warning", "error"),
        default="error",
        help="lowest severity that makes the exit code 1 (default: error)",
    )
    parser.add_argument("--strict", action="store_true", help="shorthand for --fail-on warning")
    add_format_argument(parser)
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from _common import validate_numeric_args
    validate_numeric_args(args)
    args.covariates = [c.strip() for c in args.covariates.split(",") if c.strip()]
    args.time_varying = [c.strip() for c in args.time_varying.split(",") if c.strip()]
    if args.strict:
        args.fail_on = "warning"

    rows = read_table(args.input)
    found, summary = check_dataset(rows, args)

    report = Report()
    for key, value in summary.items():
        report.scalar(key, value)
    if found.items:
        ordered = sorted(found.items, key=lambda i: -SEVERITY_ORDER[str(i["severity"])])
        report.table("dataset findings", ordered)
    else:
        report.table("dataset findings", [{"severity": "none", "check": "all checks passed", "detail": "", "n_records": 0, "example_rows": ""}])

    report.note(
        "This checks data conventions, not pharmacology. A dataset that passes can still be wrong: "
        "verify units, time origin, and that DV is the quantity the model predicts."
    )
    threshold = SEVERITY_ORDER[args.fail_on]
    for item in found.items:
        if SEVERITY_ORDER[str(item["severity"])] >= threshold:
            report.finding(f"[{item['severity']}] {item['check']}: {item['detail']}")
    return report.emit(args.format)


if __name__ == "__main__":
    raise SystemExit(main_wrapper(run))

````

<a id="resource-add9ab467c082759"></a>

### `scripts/ddi_static.py`

<!-- embedded-resource: {"path":"scripts/ddi_static.py","encoding":"utf-8","bytes":18886,"sha256":"015fe3cfc3fcb6a4fa7527b9c922ef30f81b54579aba0bb8d452eb7ea649a3b9"} -->
````python
#!/usr/bin/env python3
"""Drug-drug interaction prediction: ICH M12 basic models and the mechanistic static model.

ICH M12 (Step 4, 2024) sets out a stepwise risk assessment: in vitro data feed
basic models whose cut-offs trigger further evaluation, and a
mechanistic static or PBPK model can be used to refine a positive basic-model
signal. The basic models are deliberately conservative — they are designed to
over-predict under their assumptions. Uncertain inputs or unmodeled mechanisms
can invalidate a negative screen; a positive screen needs further evaluation.

    python3 ddi_static.py --basic --ki 0.5 --imax 2.0 --fu 0.05 --dose 100
    python3 ddi_static.py --basic --tdi --ki-inact 1.2 --kinact 0.04 --imax 2.0 --fu 0.05
    python3 ddi_static.py --msm --ki 0.5 --imax 2.0 --fu 0.05 --dose 100 --fm 0.9 --fg 0.7

All concentrations are in the same molar or mass units as Ki, KI and EC50. The
script does not know your units and cannot check them; a Ki in micromolar
against an Imax in ng/mL is a silent, and common, error.
"""

from __future__ import annotations

import argparse
import math
from typing import Sequence

from _common import InputError, Report, add_format_argument, main_wrapper

# ICH M12 basic-model cut-offs.
CUTOFF_R1_HEPATIC = 1.02
CUTOFF_R1_GUT = 11.0
CUTOFF_R2_TDI = 1.25
CUTOFF_R3_INDUCTION = 0.80
CUTOFF_TRANSPORTER_HEPATIC_UPTAKE = 1.1
CUTOFF_TRANSPORTER_INTESTINAL = 10.0
CUTOFF_TRANSPORTER_RENAL = 0.1
CUTOFF_TRANSPORTER_MATE = 0.02

# Default intestinal dissolution volume used to form the nominal gut
# concentration, and the hepatic blood flow used for the inlet concentration.
GUT_VOLUME_ML = 250.0
HEPATIC_BLOOD_FLOW_L_H = 97.0
DEFAULT_KDEG_HEPATIC = 0.0005  # per minute; roughly a 23 h enzyme half-life


def r1_reversible(i_conc: float, ki: float) -> float:
    """Basic reversible inhibition ratio, ``1 + [I]/Ki``."""
    if ki <= 0:
        raise InputError("Ki must be positive")
    return 1.0 + i_conc / ki


def r2_time_dependent(i_conc: float, ki_inact: float, kinact: float, kdeg: float) -> float:
    """Basic TDI ratio, ``(kobs + kdeg) / kdeg``."""
    if ki_inact <= 0 or kdeg <= 0:
        raise InputError("KI and kdeg must be positive")
    kobs = kinact * i_conc / (ki_inact + i_conc)
    return (kobs + kdeg) / kdeg


def r3_induction(i_conc: float, emax: float, ec50: float, scaling: float = 1.0) -> float:
    """Basic induction ratio; values at or below 0.80 flag a potential inducer."""
    if ec50 <= 0:
        raise InputError("EC50 must be positive")
    return 1.0 / (1.0 + scaling * emax * i_conc / (ec50 + i_conc))


def inlet_concentration(imax: float, fu: float, dose: float, fa: float, fg: float, ka: float, blood_ratio: float = 1.0) -> float:
    """Maximum unbound hepatic inlet concentration.

    ``Iu,inlet,max = fu * (Imax + Fa*Fg*ka*Dose / (Qh*RB))``. This is the
    estimated inlet concentration under these assumptions, rather than
    measured systemic Imax and is what M12 asks for in hepatic uptake-transporter
    assessments.
    """
    portal = fa * fg * (ka * 60.0) * dose / (HEPATIC_BLOOD_FLOW_L_H * blood_ratio)
    return fu * (imax + portal)


def mechanistic_static(
    ih: float,
    ig: float,
    fm: float,
    fg: float,
    ki: float | None = None,
    ki_inact: float | None = None,
    kinact: float | None = None,
    kdeg_h: float = DEFAULT_KDEG_HEPATIC,
    kdeg_g: float = 0.0005,
    ind_emax: float = 0.0,
    ind_ec50: float | None = None,
    ind_scaling: float = 1.0,
) -> dict[str, float]:
    """Mechanistic static model AUC ratio, combining reversible, TDI and induction terms.

    ``AUCR = 1/(Ag*Bg*Cg*(1-Fg) + Fg) * 1/(Ah*Bh*Ch*fm + (1-fm))``

    The two fractions that dominate the answer are ``fm`` (the fraction of
    systemic clearance through the affected enzyme) and ``Fg`` (the fraction
    escaping gut metabolism). Hepatic inhibition alone is limited
    by ``1/(1-fm)``; including gut inhibition gives ``1/((1-fm)*Fg)``, so an fm assumed at 1.0 when it is
    really 0.7 changes an unbounded prediction into a 3.3-fold ceiling.
    """
    if not all(math.isfinite(x) for x in (ih, ig, fm, fg, kdeg_h, kdeg_g, ind_emax, ind_scaling)):
        raise InputError("MSM inputs must be finite")
    if ih < 0 or ig < 0 or not 0 <= fm <= 1 or not 0 < fg <= 1 or min(kdeg_h, kdeg_g) <= 0 or min(ind_emax, ind_scaling) < 0:
        raise InputError("MSM concentrations/fm/induction must be non-negative, Fg in (0,1], fm <= 1, and kdeg positive")
    for value in (ki, ki_inact, ind_ec50):
        if value is not None and (not math.isfinite(value) or value <= 0):
            raise InputError("Ki, KI and EC50 must be finite and positive when supplied")
    if (ki_inact is None) != (kinact is None) or (kinact is not None and (not math.isfinite(kinact) or kinact < 0)):
        raise InputError("TDI requires paired KI and non-negative kinact")
    def terms(i_conc: float, kdeg: float) -> tuple[float, float, float]:
        a = 1.0 / (1.0 + i_conc / ki) if ki else 1.0
        if ki_inact and kinact:
            b = kdeg / (kdeg + kinact * i_conc / (ki_inact + i_conc))
        else:
            b = 1.0
        c = 1.0 + ind_scaling * ind_emax * i_conc / (ind_ec50 + i_conc) if ind_ec50 else 1.0
        return a, b, c

    ah, bh, ch = terms(ih, kdeg_h)
    ag, bg, cg = terms(ig, kdeg_g)
    gut = 1.0 / (ag * bg * cg * (1.0 - fg) + fg)
    hepatic = 1.0 / (ah * bh * ch * fm + (1.0 - fm))
    return {
        "Ah_reversible": ah,
        "Bh_tdi": bh,
        "Ch_induction": ch,
        "Ag_reversible": ag,
        "Bg_tdi": bg,
        "Cg_induction": cg,
        "gut_component": gut,
        "hepatic_component": hepatic,
        "auc_ratio": gut * hepatic,
        "maximum_possible_auc_ratio": 1.0 / ((1.0 - fm) * fg) if fm < 1 else float("inf"),
        "hepatic_only_auc_ceiling": 1.0 / (1.0 - fm) if fm < 1 else float("inf"),
    }


def classify(auc_ratio: float) -> str:
    """FDA/ICH perpetrator classification bands for an AUC ratio."""
    if auc_ratio >= 5.0:
        return "strong inhibitor (AUCR >= 5)"
    if auc_ratio >= 2.0:
        return "moderate inhibitor (2 <= AUCR < 5)"
    if auc_ratio >= 1.25:
        return "weak inhibitor (1.25 <= AUCR < 2)"
    if auc_ratio > 0.8:
        return "within the 0.8-1.25 screening band; clinical relevance requires substrate-specific assessment"
    if auc_ratio > 0.5:
        return "weak inducer (0.5 < AUCR <= 0.8)"
    if auc_ratio > 0.2:
        return "moderate inducer (0.2 < AUCR <= 0.5)"
    return "strong inducer (AUCR <= 0.2)"


# --------------------------------------------------------------------- CLI


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="ICH M12 basic DDI models and the mechanistic static model.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--basic", action="store_true", help="run the basic models and report against their cut-offs")
    parser.add_argument("--msm", action="store_true", help="run the mechanistic static model")

    parser.add_argument("--imax", type=float, help="maximum total systemic plasma concentration of the perpetrator")
    parser.add_argument("--fu-validated", action="store_true", help="accuracy and precision of fu < 0.01 demonstrated")
    parser.add_argument("--fu", type=float, default=1.0, help="unbound fraction in plasma (default: 1.0)")
    parser.add_argument("--dose", type=float, help="perpetrator amount; use micromoles when concentrations are micromolar (amount/L)")
    parser.add_argument("--ka", type=float, default=0.1, help="perpetrator absorption rate constant, per min (default: 0.1)")
    parser.add_argument("--fa", type=float, default=1.0, help="fraction absorbed (default: 1.0)")
    parser.add_argument("--fg-perpetrator", type=float, default=1.0, help="perpetrator gut availability (default: 1.0)")
    parser.add_argument("--blood-ratio", type=float, default=1.0, help="blood-to-plasma ratio (default: 1.0)")

    parser.add_argument("--ki", type=float, help="reversible inhibition constant")
    parser.add_argument("--tdi", action="store_true", help="evaluate time-dependent inhibition")
    parser.add_argument("--ki-inact", type=float, help="KI for time-dependent inactivation")
    parser.add_argument("--kinact", type=float, help="maximum inactivation rate constant, per min")
    parser.add_argument("--kdeg", type=float, default=DEFAULT_KDEG_HEPATIC, help="hepatic enzyme degradation rate, per min")
    parser.add_argument("--ind-emax", type=float, default=0.0, help="maximum fold induction minus one")
    parser.add_argument("--ind-ec50", type=float, help="induction EC50")
    parser.add_argument("--ind-scaling", type=float, default=1.0, help="induction scaling factor d (default: 1.0)")

    parser.add_argument("--fm", type=float, help="fraction of victim clearance via the affected enzyme")
    parser.add_argument("--fg", type=float, default=1.0, help="victim fraction escaping gut metabolism (default: 1.0)")
    parser.add_argument("--transporter", choices=("hepatic-uptake", "intestinal", "renal", "mate", "systemic-efflux"), help="also run the transporter basic model")
    parser.add_argument("--transporter-ki", type=float)
    add_format_argument(parser)
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from _common import validate_numeric_args
    validate_numeric_args(args)
    if args.basic == args.msm:
        raise InputError("choose exactly one of --basic or --msm")
    if args.imax is None:
        raise InputError("--imax is required")
    if not 0 < args.fu <= 1:
        raise InputError("--fu must be in (0, 1]")

    report = Report()
    for name in ("imax", "dose", "kinact", "ind_emax", "ind_scaling"):
        value = getattr(args, name)
        if value is not None and value < 0:
            raise InputError(f"--{name.replace('_', '-')} must be non-negative")
    for name in ("ki", "ki_inact", "ind_ec50", "transporter_ki", "ka", "kdeg", "blood_ratio"):
        value = getattr(args, name)
        if value is not None and value <= 0:
            raise InputError(f"--{name.replace('_', '-')} must be positive")
    if not 0 <= args.fa <= 1 or not 0 <= args.fg_perpetrator <= 1:
        raise InputError("--fa and --fg-perpetrator must be in [0, 1]")
    if args.fu < 0.01 and not args.fu_validated:
        report.finding("fu below 0.01 without demonstrated assay reliability: using M12's 0.01 floor")
        args.fu = 0.01
    if args.tdi and (args.ki_inact is None or args.kinact is None):
        raise InputError("--tdi needs --ki-inact and --kinact")
    if (args.ind_emax > 0) != (args.ind_ec50 is not None):
        raise InputError("supply --ind-emax > 0 together with --ind-ec50")
    unbound = args.imax * args.fu
    gut = (args.dose / (GUT_VOLUME_ML / 1000.0)) if args.dose is not None else None
    report.scalar("imax_total", args.imax)
    report.scalar("imax_unbound", unbound)
    if gut is not None:
        report.scalar("gut_concentration", gut)
    report.note(
        "Units are not checked. Ki, KI, EC50, Imax and dose must all be expressed on the same molar "
        "basis; the gut concentration is dose divided by 250 mL."
    )

    if args.basic:
        rows = []
        if args.ki:
            r1 = r1_reversible(unbound, args.ki)
            rows.append(
                {
                    "model": "reversible inhibition, hepatic",
                    "value": r1,
                    "cutoff": f">= {CUTOFF_R1_HEPATIC}",
                    "triggers_study": r1 >= CUTOFF_R1_HEPATIC,
                    "basis": "1 + Imax,u/Ki",
                }
            )
            if gut is not None:
                r1g = r1_reversible(gut, args.ki)
                rows.append(
                    {
                        "model": "reversible inhibition, intestinal (CYP3A4)",
                        "value": r1g,
                        "cutoff": f">= {CUTOFF_R1_GUT}",
                        "triggers_study": r1g >= CUTOFF_R1_GUT,
                        "basis": "1 + Igut/Ki, Igut = dose/250 mL",
                    }
                )
        if args.tdi:
            if args.ki_inact is None or args.kinact is None:
                raise InputError("--tdi needs --ki-inact and --kinact")
            r2 = r2_time_dependent(unbound * 5.0, args.ki_inact, args.kinact, args.kdeg)
            rows.append(
                {
                    "model": "time-dependent inhibition, hepatic",
                    "value": r2,
                    "cutoff": f">= {CUTOFF_R2_TDI}",
                    "triggers_study": r2 >= CUTOFF_R2_TDI,
                    "basis": "(kobs + kdeg)/kdeg at 5 x Imax,u",
                }
            )
        if args.ind_ec50 and args.ind_emax:
            r3 = r3_induction(unbound * 10.0, args.ind_emax, args.ind_ec50, args.ind_scaling)
            rows.append(
                {
                    "model": "induction",
                    "value": r3,
                    "cutoff": f"<= {CUTOFF_R3_INDUCTION}",
                    "triggers_study": r3 <= CUTOFF_R3_INDUCTION,
                    "basis": "1/(1 + d*Emax*I/(EC50+I)) at 10 x Imax,u",
                }
            )
        if args.transporter:
            if not args.transporter_ki:
                raise InputError("--transporter needs --transporter-ki")
            if args.transporter == "hepatic-uptake":
                if args.dose is None:
                    raise InputError("hepatic uptake needs --dose for the inlet concentration")
                conc = inlet_concentration(args.imax, args.fu, args.dose, args.fa, args.fg_perpetrator, args.ka, args.blood_ratio)
                value = 1.0 + conc / args.transporter_ki
                cutoff, triggers = CUTOFF_TRANSPORTER_HEPATIC_UPTAKE, value >= CUTOFF_TRANSPORTER_HEPATIC_UPTAKE
                basis = "1 + Iu,inlet,max/Ki,u (OATP1B1/1B3)"
            elif args.transporter == "intestinal":
                if gut is None:
                    raise InputError("intestinal transporter assessment needs --dose")
                value = gut / args.transporter_ki
                cutoff, triggers = CUTOFF_TRANSPORTER_INTESTINAL, value >= CUTOFF_TRANSPORTER_INTESTINAL
                basis = "Igut/IC50 (P-gp, BCRP)"
            else:
                value = unbound / args.transporter_ki
                cutoff = CUTOFF_TRANSPORTER_MATE if args.transporter in {"mate", "systemic-efflux"} else CUTOFF_TRANSPORTER_RENAL
                triggers = value >= cutoff
                basis = "Imax,u/IC50,u (MATE1/2-K or systemic P-gp/BCRP)" if cutoff == CUTOFF_TRANSPORTER_MATE else "Imax,u/IC50,u (OAT1/3, OCT2)"
            rows.append(
                {
                    "model": f"transporter inhibition, {args.transporter}",
                    "value": value,
                    "cutoff": f">= {cutoff}",
                    "triggers_study": triggers,
                    "basis": basis,
                }
            )
        if not rows:
            raise InputError("--basic needs at least one of --ki, --tdi, or --ind-ec50 with --ind-emax")
        report.table("ICH M12 basic models", rows)
        for row in rows:
            if row["triggers_study"]:
                report.finding(
                    f"{row['model']}: {row['value']:.4g} meets the cut-off {row['cutoff']} - a clinical "
                    "DDI study or a refined mechanistic/PBPK assessment is indicated"
                )
        report.note(
            "Basic models are intentionally conservative. A result below the cut-off supports not "
            "studying the interaction; a result above it is a trigger for further evaluation, not a "
            "prediction of clinical magnitude."
        )

    else:
        if args.fm is None:
            raise InputError("--msm needs --fm")
        if not 0 < args.fm <= 1:
            raise InputError("--fm must be in (0, 1]")
        if not 0 < args.fg <= 1:
            raise InputError("--fg must be in (0, 1]")
        if args.dose is None:
            raise InputError("--msm needs --dose (use 0 for a systemic-only scenario)")
        ih = inlet_concentration(args.imax, args.fu, args.dose, args.fa, args.fg_perpetrator, args.ka, args.blood_ratio)
        ig = args.fa * args.ka * 60.0 * args.dose / 18.0
        report.scalar("msm_hepatic_inlet_unbound", ih)
        report.scalar("msm_enterocyte_concentration", ig)
        result = mechanistic_static(
            ih=ih,
            ig=ig,
            fm=args.fm,
            fg=args.fg,
            ki=args.ki,
            ki_inact=args.ki_inact if args.tdi else None,
            kinact=args.kinact if args.tdi else None,
            kdeg_h=args.kdeg,
            ind_emax=args.ind_emax,
            ind_ec50=args.ind_ec50,
            ind_scaling=args.ind_scaling,
        )
        report.table("mechanistic static model", [{"term": k, "value": v} for k, v in result.items()])
        report.scalar("predicted_auc_ratio", result["auc_ratio"])
        report.scalar("classification", classify(result["auc_ratio"]))
        report.note(
            f"With fm = {args.fm} and Fg = {args.fg}, the combined hepatic/gut inhibition ceiling is "
            f"{result['maximum_possible_auc_ratio']:.2f}-fold. If the prediction approaches that "
            "ceiling, fm is doing more work than the inhibition constants."
        )
        if gut is None:
            report.note("no --dose given, so the intestinal component was evaluated at zero inhibitor concentration")
        if args.fm > 0.95:
            report.finding(
                f"fm = {args.fm} implies almost all clearance goes through one enzyme. This is rarely "
                "established and it drives the prediction; state the evidence for it or run a sensitivity "
                "analysis across a plausible range."
            )
        if result["auc_ratio"] >= 2.0:
            report.finding(
                f"predicted AUC ratio {result['auc_ratio']:.2f} - {classify(result['auc_ratio'])}; "
                "this screening prediction needs confirmation before clinical or labelling conclusions"
            )
        report.note(
            "The mechanistic static model assumes a single constant perpetrator concentration and no "
            "time course. It is a screening refinement; where the interaction is decision-relevant, "
            "ICH M12 points to PBPK with a verified perpetrator model."
        )

    if args.msm and args.ind_emax and (args.ki is not None or args.tdi):
        report.finding("Run inhibition-only and induction-only scenarios separately as well: combined effects can mask either mechanism (ICH M12 7.5.1.1)")
    return report.emit(args.format)


if __name__ == "__main__":
    raise SystemExit(main_wrapper(run))

````

<a id="resource-b1f21a353e73e22e"></a>

### `scripts/exposure_response.py`

<!-- embedded-resource: {"path":"scripts/exposure_response.py","encoding":"utf-8","bytes":16294,"sha256":"9f1473cfaa8b0e60e519562fb2faec026529869592850f37badde40ee59a48c6"} -->
````python
#!/usr/bin/env python3
"""Exposure-response analysis: Emax, logistic, concentration-QTc, and exposure quartiles.

Exposure-response is where dose selection is actually decided, and where the
most consequential statistical mistakes are made. Two dominate. The first is
fitting Emax to data that never approached the plateau, which produces an Emax
and EC50 that are individually meaningless but jointly reproduce the observed
slope. The second is reading an exposure-response relationship causally when
exposure is itself a consequence of the patient's condition — sicker patients
clear drug differently, so a flat or inverted E-R curve can be confounding
rather than pharmacology.

    python3 exposure_response.py --emax -i er.csv
    python3 exposure_response.py --logistic -i er.csv --response-column responder
    python3 exposure_response.py --cqtc -i qt.csv --cmax 250
    python3 exposure_response.py --quartiles -i er.csv --response-column response

Default columns are ``exposure`` and ``response``.
"""

from __future__ import annotations

import argparse
import math
from typing import Sequence

import numpy as np

from _common import (
    InputError,
    Report,
    add_format_argument,
    main_wrapper,
    parse_float,
    read_table,
    require_columns,
)

try:
    from scipy.optimize import least_squares, minimize
    from scipy.stats import norm
    from scipy.stats import t as t_dist
except ImportError as exc:  # pragma: no cover
    raise SystemExit("exposure_response.py needs scipy: uv pip install scipy") from exc

# ICH E14's threshold of regulatory concern: an upper bound of the two-sided
# 90% confidence interval for placebo-corrected change-from-baseline QTc above
# 10 ms.
QTC_THRESHOLD_MS = 10.0


def fit_emax(exposure: np.ndarray, response: np.ndarray, sigmoid: bool) -> dict:
    """Fit E0 + Emax*C^h/(EC50^h + C^h) by least squares on the log of positive parameters."""
    if len(exposure) <= (4 if sigmoid else 3) or np.ptp(exposure) <= 0:
        raise InputError("Emax needs more observations than parameters and varied exposures")
    e0_init = float(np.min(response))
    emax_init = float(np.max(response) - np.min(response)) or 1.0
    ec50_init = float(np.median(exposure[exposure > 0])) if np.any(exposure > 0) else 1.0

    def unpack(theta: np.ndarray) -> tuple[float, float, float, float]:
        e0 = theta[0]
        emax_value = theta[1]
        ec50 = math.exp(theta[2])
        hill = math.exp(theta[3]) if sigmoid else 1.0
        return e0, emax_value, ec50, hill

    def predict(theta: np.ndarray, x: np.ndarray) -> np.ndarray:
        e0, emax_value, ec50, hill = unpack(theta)
        # Logistic evaluation avoids overflow of C**hill and EC50**hill.
        z = hill * (np.log(np.maximum(x, np.finfo(float).tiny)) - math.log(ec50))
        fraction = np.exp(-np.logaddexp(0.0, -z))
        return e0 + emax_value * np.where(x > 0, fraction, 0.0)

    start = [e0_init, emax_init, math.log(max(ec50_init, 1e-9))] + ([0.0] if sigmoid else [])
    result = least_squares(lambda th: predict(th, exposure) - response, start, max_nfev=20000)
    e0, emax_value, ec50, hill = unpack(result.x)

    n, p = len(exposure), len(result.x)
    residuals = response - predict(result.x, exposure)
    ssr = float(np.sum(residuals**2))
    sigma2 = ssr / max(n - p, 1)
    try:
        _, s, vt = np.linalg.svd(result.jac, full_matrices=False)
        threshold = np.finfo(float).eps * max(result.jac.shape) * s[0]
        if np.count_nonzero(s > threshold) < p:
            raise np.linalg.LinAlgError("rank-deficient Emax sensitivity")
        s_inv = 1.0 / s
        cov = (vt.T * s_inv**2) @ vt * sigma2
        se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    except np.linalg.LinAlgError:  # pragma: no cover
        se = np.full(p, np.nan)

    max_observed = float(np.max(exposure))
    return {
        "converged": bool(result.success),
        "identifiable_local_covariance": bool(np.all(np.isfinite(se))),
        "e0": e0,
        "emax": emax_value,
        "ec50": ec50,
        "hill": hill,
        "se_e0": float(se[0]),
        "se_emax": float(se[1]),
        "rse_ec50_pct": 100.0 * float(se[2]),
        "rse_hill_pct": 100.0 * float(se[3]) if sigmoid else float("nan"),
        "residual_sd": math.sqrt(sigma2),
        "n": n,
        "max_observed_exposure": max_observed,
        "ec50_over_max_exposure": ec50 / max_observed if max_observed else float("nan"),
        "predicted_effect_at_max_exposure": float(predict(result.x, np.array([max_observed]))[0]),
        "fraction_of_emax_reached": float(
            (predict(result.x, np.array([max_observed]))[0] - e0) / emax_value
        )
        if emax_value
        else float("nan"),
    }


def fit_logistic(exposure: np.ndarray, response: np.ndarray) -> dict:
    """Maximum-likelihood logistic regression of a binary response on exposure."""
    unique = set(np.unique(response).tolist())
    if not unique <= {0.0, 1.0}:
        raise InputError("logistic exposure-response needs a 0/1 response column")

    if unique != {0.0, 1.0} or np.ptp(exposure) <= 0:
        raise InputError("logistic regression needs both outcomes and varied exposures")
    zero, one = exposure[response == 0], exposure[response == 1]
    if zero.max() <= one.min() or one.max() <= zero.min():
        raise InputError("complete or quasi-complete separation: unpenalized logistic slope is not finite")

    def neg_loglik(theta: np.ndarray) -> float:
        eta = theta[0] + theta[1] * exposure
        # log(1+exp(eta)) computed stably
        return float(np.sum(np.logaddexp(0.0, eta) - response * eta))

    result = minimize(neg_loglik, np.array([0.0, 0.0]), method="BFGS")
    intercept, slope = result.x
    try:
        cov = result.hess_inv
        se = np.sqrt(np.maximum(np.diag(np.asarray(cov)), 0.0))
    except (ValueError, TypeError):  # pragma: no cover
        se = np.array([float("nan"), float("nan")])

    ec50 = -intercept / slope if slope else float("nan")
    return {
        "converged": bool(result.success),
        "intercept": float(intercept),
        "slope": float(slope),
        "se_slope": float(se[1]),
        "slope_z": float(slope / se[1]) if se[1] else float("nan"),
        "slope_p": float(2 * (1 - norm.cdf(abs(slope / se[1])))) if se[1] else float("nan"),
        "odds_ratio_per_unit": float(math.exp(slope)),
        "exposure_at_50pct_probability": float(ec50),
        "n": len(exposure),
        "n_responders": int(response.sum()),
        "neg_loglik": float(result.fun),
    }


def fit_cqtc(conc: np.ndarray, delta_qtc: np.ndarray, cmax: float | None) -> dict:
    """Linear concentration-QTc model with the two-sided 90% CI of the predicted effect.

    ICH E14 asks whether the **upper bound of the two-sided 90% confidence
    interval** for placebo-corrected change-from-baseline QTc is below 10 ms at
    the clinically relevant exposure. Reporting the point estimate, or a 95%
    interval, answers a different question than the guideline asks.
    """
    n = len(conc)
    if n < 4:
        raise InputError("concentration-QTc analysis needs at least 4 observations")
    if np.ptp(conc) <= 0:
        raise InputError("concentration-QTc needs varied concentrations")
    design = np.column_stack([np.ones(n), conc])
    coefficients, *_ = np.linalg.lstsq(design, delta_qtc, rcond=None)
    fitted = design @ coefficients
    residuals = delta_qtc - fitted
    dof = n - 2
    sigma2 = float(residuals @ residuals) / dof
    xtx_inv = np.linalg.inv(design.T @ design)
    se = np.sqrt(np.diag(xtx_inv) * sigma2)
    crit = float(t_dist.ppf(0.95, dof))  # two-sided 90%

    out = {
        "intercept_ms": float(coefficients[0]),
        "slope_ms_per_conc": float(coefficients[1]),
        "se_slope": float(se[1]),
        "slope_ci90_low": float(coefficients[1] - crit * se[1]),
        "slope_ci90_high": float(coefficients[1] + crit * se[1]),
        "residual_sd_ms": math.sqrt(sigma2),
        "n": n,
        "degrees_of_freedom": dof,
    }
    if cmax is not None:
        x0 = np.array([1.0, cmax])
        prediction = float(x0 @ coefficients)
        se_mean = math.sqrt(float(x0 @ xtx_inv @ x0) * sigma2)
        out.update(
            {
                "exposure_evaluated": cmax,
                "predicted_delta_delta_qtc_ms": prediction,
                "ci90_low_ms": prediction - crit * se_mean,
                "ci90_high_ms": prediction + crit * se_mean,
                "upper_bound_exceeds_10ms": float((prediction + crit * se_mean) >= QTC_THRESHOLD_MS),
            }
        )
        if cmax > float(np.max(conc)) or cmax < float(np.min(conc)):
            out["extrapolated_beyond_observed"] = 1.0
    return out


def quartile_summary(exposure: np.ndarray, response: np.ndarray, n_bins: int) -> list[dict]:
    edges = np.quantile(exposure, np.linspace(0, 1, n_bins + 1))
    edges[-1] = np.nextafter(edges[-1], np.inf)
    rows = []
    for i in range(n_bins):
        mask = (exposure >= edges[i]) & (exposure < edges[i + 1])
        if not np.any(mask):
            continue
        values = response[mask]
        rows.append(
            {
                "bin": i + 1,
                "exposure_range": f"{edges[i]:.4g} - {edges[i + 1]:.4g}",
                "n": int(mask.sum()),
                "median_exposure": float(np.median(exposure[mask])),
                "mean_response": float(values.mean()),
                "sd_response": float(values.std(ddof=1)) if len(values) > 1 else float("nan"),
                "responder_fraction": float(values.mean()) if set(np.unique(values).tolist()) <= {0.0, 1.0} else float("nan"),
            }
        )
    return rows


# --------------------------------------------------------------------- CLI


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Exposure-response modelling: Emax, logistic, concentration-QTc, quartiles.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--emax", action="store_true")
    parser.add_argument("--sigmoid", action="store_true", help="estimate the Hill coefficient too")
    parser.add_argument("--logistic", action="store_true")
    parser.add_argument("--cqtc", action="store_true")
    parser.add_argument("--quartiles", action="store_true")
    parser.add_argument("-i", "--input", required=True)
    parser.add_argument("--exposure-column", default="exposure")
    parser.add_argument("--response-column", default="response")
    parser.add_argument("--cmax", type=float, help="exposure at which to evaluate the C-QTc prediction")
    parser.add_argument("--bins", type=int, default=4)
    add_format_argument(parser)
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from _common import validate_numeric_args
    validate_numeric_args(args)
    if args.bins < 1 or (args.cmax is not None and args.cmax < 0):
        raise InputError("--bins must be positive and --cmax non-negative")
    modes = [m for m in ("emax", "logistic", "cqtc", "quartiles") if getattr(args, m)]
    if len(modes) != 1:
        raise InputError("choose exactly one of --emax, --logistic, --cqtc, --quartiles")

    rows = read_table(args.input)
    require_columns(rows, [args.exposure_column, args.response_column], str(args.input))
    exposure = np.asarray([parse_float(r[args.exposure_column], "exposure") for r in rows], dtype=float)
    response = np.asarray([parse_float(r[args.response_column], "response") for r in rows], dtype=float)
    if np.any(exposure < 0):
        raise InputError("exposure must not be negative")

    report = Report()
    report.note(
        "Exposure-response is observational even inside a randomised trial: patients are randomised to "
        "dose, not to exposure. Differences across exposure quantiles can reflect the covariates that "
        "drive clearance rather than the drug."
    )

    if args.emax:
        fit = fit_emax(exposure, response, args.sigmoid)
        report.table("Emax model", [{"parameter": k, "value": v} for k, v in fit.items()])
        if fit["fraction_of_emax_reached"] < 0.5:
            report.finding(
                f"the highest observed exposure reaches only {100 * fit['fraction_of_emax_reached']:.0f}% "
                "of the estimated Emax. Emax and EC50 are then extrapolations, strongly correlated with "
                "each other, and should not be quoted as independent estimates."
            )
        if fit["ec50_over_max_exposure"] > 1.0:
            report.finding(
                f"EC50 ({fit['ec50']:.4g}) exceeds the highest observed exposure "
                f"({fit['max_observed_exposure']:.4g}); the plateau is entirely outside the data"
            )
        if math.isfinite(fit["rse_ec50_pct"]) and fit["rse_ec50_pct"] > 50:
            report.finding(f"EC50 has {fit['rse_ec50_pct']:.0f}% relative standard error")
        report.note("a linear-looking E-R relationship is the low-concentration limb of an Emax curve; the two are not distinguishable without data near the plateau")

    elif args.logistic:
        fit = fit_logistic(exposure, response)
        report.table("logistic exposure-response", [{"parameter": k, "value": v} for k, v in fit.items()])
        if fit["n_responders"] < 10 or fit["n"] - fit["n_responders"] < 10:
            report.finding(
                f"{fit['n_responders']} responders out of {fit['n']}; with fewer than about 10 events "
                "per covariate the slope estimate is unstable and its confidence interval unreliable"
            )
        if math.isfinite(fit["slope_p"]) and fit["slope_p"] > 0.05:
            report.note(f"the exposure slope is not statistically distinguishable from zero (p = {fit['slope_p']:.3f})")

    elif args.cqtc:
        fit = fit_cqtc(exposure, response, args.cmax)
        report.table("concentration-QTc", [{"parameter": k, "value": v} for k, v in fit.items()])
        report.note(
            "ICH E14 evaluates the upper bound of the two-sided 90% confidence interval for "
            "placebo-corrected change-from-baseline QTc against a 10 ms threshold. The response column "
            "must already be that placebo-corrected change; this script does not compute it."
        )
        if fit.get("upper_bound_exceeds_10ms"):
            report.finding(
                f"the 90% upper bound at the evaluated exposure is {fit['ci90_high_ms']:.2f} ms, above "
                "the 10 ms threshold of regulatory concern"
            )
        if fit.get("extrapolated_beyond_observed"):
            report.finding(
                f"the evaluated exposure ({fit['exposure_evaluated']:.4g}) is above the highest observed "
                "concentration; the prediction is an extrapolation and the interval understates its uncertainty"
            )
        report.note(
            "This is an ordinary linear model. A regulatory C-QTc analysis uses a mixed model with a "
            "random intercept and slope per subject and a treatment-specific intercept; use this for "
            "screening and exploration, not for submission."
        )

    else:
        rows_out = quartile_summary(exposure, response, args.bins)
        report.table(f"exposure {args.bins}-quantile summary", rows_out)
        if len(rows_out) >= 2:
            first, last = rows_out[0]["mean_response"], rows_out[-1]["mean_response"]
            report.scalar("response_change_across_range", last - first)
        report.note(
            "Quantile summaries are descriptive. They do not adjust for the covariates that determine "
            "exposure, and a monotone trend across quantiles is not by itself evidence of a causal "
            "dose-response relationship."
        )

    if (args.emax or args.logistic) and not fit["converged"]:
        report.finding("optimizer did not converge; estimates and Wald intervals are unreliable")
    if args.emax and not fit["identifiable_local_covariance"]:
        report.finding("rank-deficient Emax sensitivity; covariance unavailable, use profile likelihood or a simpler model")
    return report.emit(args.format)


if __name__ == "__main__":
    raise SystemExit(main_wrapper(run))

````

<a id="resource-18d17e6dee23ba7d"></a>

### `scripts/fit_compartmental.py`

<!-- embedded-resource: {"path":"scripts/fit_compartmental.py","encoding":"utf-8","bytes":22593,"sha256":"954e02a29dd03217652b6fb351aba0f6c9d5a9c6cf4d13d52c7094c4ca9ad812"} -->
````python
#!/usr/bin/env python3
"""Fit compartmental PK models to concentration-time data, with identifiability diagnostics.

The fit itself is the easy part. What decides whether the result means anything
is: was the residual error model right, is the extra compartment actually
supported, and are the parameters identifiable from these data at all. This
script reports all three, and flags the cases where a converged fit is still
uninterpretable.

    python3 fit_compartmental.py -i profile.csv --dose 100 --route iv-bolus --model 2cmt
    python3 fit_compartmental.py -i profile.csv --dose 100 --route oral --compare 1cmt,2cmt
    python3 fit_compartmental.py -i profile.csv --dose 500 --route iv-infusion --tinf 1 \
        --model 2cmt --weight 1/y2

Input columns default to ``time`` and ``conc``; an ``id`` column fits each
subject separately. Parameters are estimated on the log scale, so they cannot
go negative and their confidence intervals come out asymmetric, which is the
honest shape for a clearance or a volume.
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from typing import Callable, Sequence

import numpy as np

from _common import (
    EXIT_INPUT,
    InputError,
    Report,
    add_format_argument,
    group_by,
    main_wrapper,
    parse_float,
    read_table,
    require_columns,
)
from _models import Dose, build_regimen, disposition, simulate_linear

try:
    from scipy.optimize import least_squares
    from scipy.stats import f as f_dist
    from scipy.stats import t as t_dist
except ImportError as exc:  # pragma: no cover
    raise SystemExit("fit_compartmental.py needs scipy: uv pip install scipy") from exc


MODELS = {
    "1cmt": ["CL", "V1"],
    "2cmt": ["CL", "V1", "Q2", "V2"],
    "3cmt": ["CL", "V1", "Q2", "V2", "Q3", "V3"],
}

WEIGHTS = {
    "uniform": "constant variance (additive error)",
    "1/y": "variance proportional to the observation",
    "1/y2": "constant CV (proportional error) - the usual PK default",
    "1/yhat": "variance proportional to the prediction",
    "1/yhat2": "constant CV against the prediction",
}


# ------------------------------------------------------------------- model


@dataclass
class FitSpec:
    model: str
    route: str
    dose: float
    tinf: float | None
    interval: float | None
    n_doses: int
    absorption: str
    estimate_lag: bool

    @property
    def parameter_names(self) -> list[str]:
        names = list(MODELS[self.model])
        if self.route == "oral":
            names = [f"{n}/F" for n in names]
            names.append("MTT" if self.absorption == "transit" else "ka")
            if self.absorption == "transit":
                names.append("Ntr")
            if self.estimate_lag:
                names.append("tlag")
        return names


def _regimen(spec: FitSpec) -> list[Dose]:
    return build_regimen(
        spec.dose,
        interval=spec.interval,
        n_doses=spec.n_doses,
        duration=spec.tinf or 0.0,
        route="oral" if spec.route == "oral" else "iv",
    )


def predictor(spec: FitSpec) -> Callable[[np.ndarray, np.ndarray], np.ndarray]:
    """Return f(times, theta) -> predicted concentration."""
    regimen = _regimen(spec)
    n_disp = len(MODELS[spec.model])

    def predict(times: np.ndarray, theta: np.ndarray) -> np.ndarray:
        cl, v1 = theta[0], theta[1]
        q = tuple(theta[2:n_disp:2])
        vp = tuple(theta[3:n_disp:2])
        disp = disposition(cl, v1, q, vp)
        if spec.route != "oral":
            return simulate_linear(times, regimen, disp)
        extra = theta[n_disp:]
        if spec.absorption == "transit":
            mtt, ntr = extra[0], extra[1]
            tlag = extra[2] if spec.estimate_lag else 0.0
            from _models import conc_transit  # local: only this branch needs it

            total = np.zeros_like(times, dtype=float)
            for dose in regimen:
                total += conc_transit(np.maximum(times - dose.time - tlag, 0.0), dose.amount, mtt, ntr, disp)
            return total
        ka = extra[0]
        tlag = extra[1] if spec.estimate_lag else 0.0
        return simulate_linear(times, regimen, disp, ka=ka, f=1.0, tlag=tlag)

    return predict


# ------------------------------------------------------------------ fitting


@dataclass
class FitResult:
    theta: np.ndarray
    names: list[str]
    se_log: np.ndarray
    wssr: float
    n: int
    p: int
    correlation: np.ndarray
    condition: float
    predicted: np.ndarray
    residuals: np.ndarray
    weighted_residuals: np.ndarray
    sigma: float
    success: bool
    message: str

    @property
    def aic(self) -> float:
        return self.n * math.log(max(self.wssr / self.n, np.finfo(float).tiny)) + 2 * self.p

    @property
    def bic(self) -> float:
        return self.n * math.log(max(self.wssr / self.n, np.finfo(float).tiny)) + self.p * math.log(self.n)


def _weights(y: np.ndarray, yhat: np.ndarray, scheme: str) -> np.ndarray:
    floor = 1e-12
    if scheme == "uniform":
        return np.ones_like(y)
    if scheme == "1/y":
        return 1.0 / np.maximum(np.abs(y), floor)
    if scheme == "1/y2":
        return 1.0 / np.maximum(y**2, floor)
    if scheme == "1/yhat":
        return 1.0 / np.maximum(np.abs(yhat), floor)
    if scheme == "1/yhat2":
        return 1.0 / np.maximum(yhat**2, floor)
    raise InputError(f"unknown weighting scheme {scheme!r}")


def initial_estimates(spec: FitSpec, time: np.ndarray, conc: np.ndarray) -> np.ndarray:
    """Heuristic starting values from the shape of the data.

    Bad initial estimates are the usual cause of a 'model that will not fit'.
    These come from the same quantities NCA would give: the terminal slope sets
    the slow disposition, the AUC sets clearance, and the peak sets the central
    volume.
    """
    positive = conc > 0
    t, c = time[positive], conc[positive]
    if len(t) < 3:
        raise InputError("need at least 3 positive concentrations to fit")
    tail = slice(max(len(t) - 3, 0), len(t))
    slope = np.polyfit(t[tail], np.log(c[tail]), 1)[0]
    lam = max(-slope, 1e-4)
    auc = float(np.trapezoid(c, t)) + c[-1] / lam
    cl = spec.dose / max(auc, 1e-9)
    cmax = float(c.max())
    v1 = spec.dose / cmax if spec.route == "iv-bolus" else cl / lam
    v1 = max(v1, 1e-6)

    theta = [cl, v1]
    if spec.model in {"2cmt", "3cmt"}:
        theta += [cl, v1 * 2.0]
    if spec.model == "3cmt":
        theta += [cl / 3.0, v1 * 5.0]
    if spec.route == "oral":
        tmax = float(t[int(np.argmax(c))])
        if spec.absorption == "transit":
            theta += [max(tmax * 0.7, 1e-3), 3.0]
        else:
            theta += [max(2.0 / max(tmax, 1e-3), 1e-3)]
        if spec.estimate_lag:
            theta += [max(float(t.min()) * 0.5, 1e-3)]
    return np.asarray(theta, dtype=float)


def fit_one(
    spec: FitSpec,
    time: np.ndarray,
    conc: np.ndarray,
    scheme: str,
    starts: int = 5,
    seed: int = 20260727,
) -> FitResult:
    predict = predictor(spec)
    names = spec.parameter_names
    p = len(names)
    n = len(time)
    if n <= p:
        raise InputError(f"{n} observations cannot support {p} parameters")

    base = initial_estimates(spec, time, conc)
    rng = np.random.default_rng(seed)

    def residual(log_theta: np.ndarray) -> np.ndarray:
        theta = np.exp(log_theta)
        try:
            yhat = predict(time, theta)
        except (ValueError, np.linalg.LinAlgError):
            return np.full(n, 1e6)
        if not np.all(np.isfinite(yhat)):
            return np.full(n, 1e6)
        w = _weights(conc, yhat, scheme)
        return np.sqrt(w) * (conc - yhat)

    best = None
    for attempt in range(max(1, starts)):
        start = base if attempt == 0 else base * np.exp(rng.normal(0.0, 0.5, size=p))
        try:
            candidate = least_squares(
                residual,
                np.log(np.maximum(start, 1e-12)),
                method="trf",
                x_scale="jac",
                max_nfev=5000 * p,
            )
        except (ValueError, np.linalg.LinAlgError):
            continue
        if best is None or candidate.cost < best.cost:
            best = candidate
    if best is None:  # pragma: no cover - every start failed
        raise InputError("optimiser failed from every starting point; check dose, units and route")

    theta = np.exp(best.x)
    yhat = predict(time, theta)
    weights = _weights(conc, yhat, scheme)
    residuals = conc - yhat
    weighted = np.sqrt(weights) * residuals
    wssr = float(np.sum(weighted**2))
    dof = n - p
    sigma2 = wssr / dof

    jac = best.jac
    try:
        # Covariance on the log scale from the Gauss-Newton approximation.
        _, s, vt = np.linalg.svd(jac, full_matrices=False)
        threshold = np.finfo(float).eps * max(jac.shape) * (s[0] if s.size else 0.0)
        if np.count_nonzero(s > threshold) < p:
            raise np.linalg.LinAlgError("rank-deficient sensitivity matrix; covariance is not identifiable")
        s_inv = 1.0 / s
        cov = (vt.T * s_inv**2) @ vt * sigma2
        se_log = np.sqrt(np.maximum(np.diag(cov), 0.0))
        outer = np.outer(se_log, se_log)
        with np.errstate(divide="ignore", invalid="ignore"):
            corr = np.where(outer > 0, cov / np.where(outer > 0, outer, 1.0), np.nan)
        # NONMEM's condition number: largest over smallest eigenvalue of the
        # *correlation* matrix of the estimates. Reported this way so the
        # familiar ">1000 is ill-conditioned" rule of thumb actually applies;
        # the condition number of the Jacobian is a different quantity on a
        # different scale, and the two get confused constantly.
        if np.all(np.isfinite(corr)):
            eigenvalues = np.linalg.eigvalsh(corr)
            smallest = float(eigenvalues.min())
            condition = float(eigenvalues.max() / smallest) if smallest > 0 else float("inf")
        else:
            condition = float("inf")
    except np.linalg.LinAlgError:  # pragma: no cover
        se_log = np.full(p, np.nan)
        corr = np.full((p, p), np.nan)
        condition = float("inf")

    return FitResult(
        theta=theta,
        names=names,
        se_log=se_log,
        wssr=wssr,
        n=n,
        p=p,
        correlation=corr,
        condition=condition,
        predicted=yhat,
        residuals=residuals,
        weighted_residuals=weighted,
        sigma=math.sqrt(sigma2),
        success=bool(best.success),
        message=str(best.message),
    )


# -------------------------------------------------------------- derivations


def secondary_parameters(spec: FitSpec, theta: np.ndarray) -> dict[str, float]:
    n_disp = len(MODELS[spec.model])
    cl, v1 = theta[0], theta[1]
    q = tuple(theta[2:n_disp:2])
    vp = tuple(theta[3:n_disp:2])
    disp = disposition(cl, v1, q, vp)
    suffix = "/F" if spec.route == "oral" else ""
    out = {
        f"Vss{suffix}": disp.vss,
        "MRT_iv": disp.mrt_iv,
        "terminal_t_half": disp.terminal_half_life,
    }
    for i, half in enumerate(disp.half_lives, start=1):
        out[f"t_half_phase{i}"] = float(half)
    if spec.route == "oral" and spec.absorption != "transit":
        ka = theta[n_disp]
        out["absorption_t_half"] = math.log(2.0) / ka
        if ka < 1.0 / disp.terminal_half_life * math.log(2.0):
            out["flip_flop_suspected"] = 1.0
    if spec.interval:
        from _models import steady_state_metrics

        out.update({k: v for k, v in steady_state_metrics(disp, spec.dose, spec.interval).items()})
    return out


def runs_test_p(residuals: np.ndarray) -> float:
    """Two-sided Wald-Wolfowitz runs test on residual signs."""
    signs = np.sign(residuals)
    signs = signs[signs != 0]
    n = len(signs)
    if n < 8:
        return float("nan")
    n_pos = int(np.sum(signs > 0))
    n_neg = n - n_pos
    if n_pos == 0 or n_neg == 0:
        return 0.0
    runs = 1 + int(np.sum(signs[1:] != signs[:-1]))
    mean = 2.0 * n_pos * n_neg / n + 1.0
    var = (mean - 1.0) * (mean - 2.0) / (n - 1.0)
    if var <= 0:
        return float("nan")
    z = (runs - mean) / math.sqrt(var)
    return float(2.0 * (1.0 - 0.5 * (1.0 + math.erf(abs(z) / math.sqrt(2.0)))))


# --------------------------------------------------------------------- CLI


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fit 1/2/3-compartment models with identifiability and model-selection diagnostics.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("-i", "--input", required=True)
    parser.add_argument("--dose", type=float, required=True)
    parser.add_argument("--route", choices=("iv-bolus", "iv-infusion", "oral"), default="iv-bolus")
    parser.add_argument("--model", choices=sorted(MODELS), default="1cmt")
    parser.add_argument("--compare", help="comma-separated models to compare, e.g. 1cmt,2cmt,3cmt")
    parser.add_argument("--tinf", type=float, help="infusion duration for --route iv-infusion")
    parser.add_argument("--interval", type=float, help="dosing interval for a multiple-dose profile")
    parser.add_argument("--n-doses", type=int, default=1)
    parser.add_argument("--absorption", choices=("first-order", "transit"), default="first-order")
    parser.add_argument("--lag", action="store_true", help="estimate an absorption lag time")
    parser.add_argument("--weight", choices=sorted(WEIGHTS), default="1/y2")
    parser.add_argument("--starts", type=int, default=5, help="random restarts (default: 5)")
    parser.add_argument("--time-column", default="time")
    parser.add_argument("--conc-column", default="conc")
    parser.add_argument("--subject-column", default="id")
    parser.add_argument("--max-rse", type=float, default=50.0, help="flag %%RSE above this (default: 50)")
    parser.add_argument("--max-corr", type=float, default=0.95, help="flag |correlation| above this (default: 0.95)")
    parser.add_argument("--predictions", action="store_true", help="also emit the observed/predicted table")
    add_format_argument(parser)
    return parser


def _fit_and_report(spec: FitSpec, args, subject: str, time, conc, report: Report) -> FitResult:
    result = fit_one(spec, time, conc, args.weight, starts=args.starts)
    label = f"subject {subject}" if subject else "fit"

    rows = []
    crit = t_dist.ppf(0.975, max(result.n - result.p, 1))
    for i, name in enumerate(result.names):
        se = result.se_log[i]
        rows.append(
            {
                "parameter": name,
                "estimate": result.theta[i],
                "rse_pct": 100.0 * se if math.isfinite(se) else float("nan"),
                "ci95_low": result.theta[i] * math.exp(-crit * se) if math.isfinite(se) else float("nan"),
                "ci95_high": result.theta[i] * float(np.exp(min(crit * se, 709.0))) if math.isfinite(se) else float("nan"),
            }
        )
        if math.isfinite(se) and 100.0 * se > args.max_rse:
            report.finding(
                f"{label}: {name} has {100 * se:.0f}% RSE - not estimable from these data at this model size"
            )
    report.table(f"{label}: {spec.model} {spec.route} parameters", rows)

    secondary = secondary_parameters(spec, result.theta)
    report.table(f"{label}: secondary parameters", [{"parameter": k, "value": v} for k, v in secondary.items()])
    if secondary.get("flip_flop_suspected"):
        report.finding(
            f"{label}: ka is slower than the terminal disposition rate - the fit is in the flip-flop "
            "branch, where ka and k are numerically exchangeable. Without IV data the assignment is a "
            "modelling assumption, not an estimate."
        )

    report.table(
        f"{label}: fit statistics",
        [
            {
                "statistic": "observations",
                "value": result.n,
            },
            {"statistic": "parameters", "value": result.p},
            {"statistic": "weighted SSR", "value": result.wssr},
            {"statistic": "residual SD", "value": result.sigma},
            {"statistic": "AIC", "value": result.aic},
            {"statistic": "BIC", "value": result.bic},
            {"statistic": "condition number", "value": result.condition},
            {"statistic": "runs-test p (residual signs)", "value": runs_test_p(result.weighted_residuals)},
            {"statistic": "converged", "value": result.success},
        ],
    )

    with np.errstate(invalid="ignore"):
        for i in range(result.p):
            for j in range(i + 1, result.p):
                rho = result.correlation[i, j]
                if math.isfinite(rho) and abs(rho) > args.max_corr:
                    report.finding(
                        f"{label}: {result.names[i]} and {result.names[j]} are correlated at "
                        f"{rho:+.3f} - the data cannot separate them; consider a simpler model"
                    )
    if not math.isfinite(result.condition) or result.condition > 1000:
        report.finding(
            f"{label}: condition number {result.condition:.0f} exceeds 1000 - the model is "
            "ill-conditioned or rank deficient; standard errors do not establish identifiability"
        )
    runs_p = runs_test_p(result.weighted_residuals)
    if math.isfinite(runs_p) and runs_p < 0.05:
        report.finding(
            f"{label}: residual signs are not random (runs test p = {runs_p:.4f}) - a structural "
            "pattern needing review of structure, time ordering, serial dependence and error model"
        )
    if not result.success:
        report.finding(f"{label}: optimiser did not report convergence ({result.message})")

    if args.predictions:
        report.table(
            f"{label}: observed vs predicted",
            [
                {
                    "time": float(t),
                    "observed": float(o),
                    "predicted": float(p),
                    "residual": float(r),
                    "weighted_residual": float(w),
                }
                for t, o, p, r, w in zip(time, conc, result.predicted, result.residuals, result.weighted_residuals)
            ],
        )
    return result


def run(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from _common import validate_numeric_args
    validate_numeric_args(args)
    if args.weight in {"1/yhat", "1/yhat2"}:
        raise InputError("prediction-dependent WLS omits the likelihood variance term; use a full likelihood/error-model tool")
    if args.dose <= 0 or args.n_doses < 1 or (args.interval is not None and args.interval <= 0):
        raise InputError("dose, dose count and interval must be positive")
    if args.route == "iv-infusion" and (args.tinf is None or args.tinf <= 0):
        print("error: --route iv-infusion needs --tinf", file=sys.stderr)
        return EXIT_INPUT

    rows = read_table(args.input)
    require_columns(rows, [args.time_column, args.conc_column], str(args.input))
    subjects = group_by(rows, args.subject_column) if args.subject_column in rows[0] else {"": rows}

    report = Report()
    report.note(f"weighting: {args.weight} ({WEIGHTS[args.weight]})")
    report.note("parameters estimated on the log scale; intervals are local Gauss-Newton approximations, not profile likelihood intervals")
    report.note("Observed-concentration weights can bias estimates; compare error models. AIC/BIC here are weighted-SSR scores, conditional on fixed weights. Compartment F p-values are exploratory: boundary/nonidentifiability invalidate a general nominal F-test.")
    if args.route == "oral":
        report.note(
            "extravascular data alone identify CL/F and V/F, never CL and V separately. "
            "Bioavailability requires an intravenous reference."
        )

    models = [m.strip() for m in args.compare.split(",")] if args.compare else [args.model]
    for name in models:
        if name not in MODELS:
            raise InputError(f"unknown model {name!r}; choose from {', '.join(sorted(MODELS))}")

    for subject, subject_rows in subjects.items():
        time = np.asarray([parse_float(r[args.time_column], "time") for r in subject_rows], dtype=float)
        conc = np.asarray([parse_float(r[args.conc_column], "conc") for r in subject_rows], dtype=float)
        order = np.argsort(time)
        time, conc = time[order], conc[order]
        keep = conc > 0
        if np.sum(keep) < len(conc):
            report.note(f"subject {subject or '1'}: dropped {int(np.sum(~keep))} non-positive concentration(s)")
        time, conc = time[keep], conc[keep]

        fits = {}
        for name in models:
            spec = FitSpec(
                model=name,
                route=args.route,
                dose=args.dose,
                tinf=args.tinf,
                interval=args.interval,
                n_doses=args.n_doses,
                absorption=args.absorption,
                estimate_lag=args.lag,
            )
            fits[name] = _fit_and_report(spec, args, subject, time, conc, report)

        if len(models) > 1:
            comparison = []
            ordered = sorted(fits.items(), key=lambda kv: kv[1].p)
            for index, (name, fit) in enumerate(ordered):
                entry = {"model": name, "parameters": fit.p, "wssr": fit.wssr, "aic": fit.aic, "bic": fit.bic}
                if index > 0:
                    simpler_name, simpler = ordered[index - 1]
                    d_p = fit.p - simpler.p
                    if d_p > 0 and fit.wssr > 0 and fit.n - fit.p > 0:
                        f_stat = ((simpler.wssr - fit.wssr) / d_p) / (fit.wssr / (fit.n - fit.p))
                        entry["f_vs_simpler"] = f_stat
                        entry["f_p_value"] = float(1.0 - f_dist.cdf(f_stat, d_p, fit.n - fit.p)) if f_stat > 0 else 1.0
                        entry["compared_with"] = simpler_name
                comparison.append(entry)
            report.table(f"subject {subject or '1'}: model comparison", comparison)
            best = min(fits.items(), key=lambda kv: kv[1].aic)[0]
            report.note(
                f"subject {subject or '1'}: lowest AIC is {best}. AIC and BIC are comparable here only "
                "because every candidate was fitted to the same observations with the same weighting."
            )

    return report.emit(args.format)


if __name__ == "__main__":
    raise SystemExit(main_wrapper(run))

````

<a id="resource-9253158763bbb3d4"></a>

### `scripts/nca.py`

<!-- embedded-resource: {"path":"scripts/nca.py","encoding":"utf-8","bytes":24915,"sha256":"1e28fe000a4e3f9492ef93430c93b0d05a611be9ee810e1cbcfb0ffe4669b4af"} -->
````python
#!/usr/bin/env python3
"""Non-compartmental analysis of concentration-time data.

NCA looks arithmetically trivial and is not. Essentially every disagreement
between two NCA results traces to one of four choices that are rarely written
down: how lambda_z was selected, which trapezoidal rule was used, what happened
to BLQ values, and whether AUCinf was based on observed or predicted Clast.
This script makes all four explicit, reports the diagnostics that decide
whether the result is reportable, and refuses to hide them behind a default.

    python3 nca.py -i profile.csv --dose 100 --route extravascular
    python3 nca.py -i profile.csv --dose-column dose --route iv-infusion --tinf 1
    python3 nca.py -i ss.csv --dose 50 --route extravascular --tau 12
    python3 nca.py -i profile.csv --dose 100 --partial-auc 0-24 --partial-auc 0-72

Input is a table with subject, time, and concentration columns (default names
``id``, ``time``, ``conc``). Concentrations below the limit of quantification
may be given as the text ``BLQ`` / ``BQL`` / ``<LLOQ``, or as blanks, or as a
separate 0/1 ``blq`` column.
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from _common import (
    EXIT_INPUT,
    InputError,
    Report,
    add_format_argument,
    main_wrapper,
    parse_float,
    read_table,
    require_columns,
)

BLQ_TOKENS = {"blq", "bql", "<lloq", "lloq", "bloq", "nq", "<loq"}

ROUTES = {
    "iv-bolus": "intravenous bolus",
    "iv-infusion": "intravenous infusion (zero order)",
    "extravascular": "extravascular (oral, SC, IM, ...)",
}


# ----------------------------------------------------------------- parsing


@dataclass
class Profile:
    subject: str
    time: np.ndarray
    conc: np.ndarray
    is_blq: np.ndarray
    dose: float
    tau: float | None = None
    tinf: float | None = None


def _parse_conc(raw: str, lloq: float | None, rule: str) -> tuple[float | None, bool]:
    """Return (value, is_blq). ``None`` means 'drop this record'."""
    text = (raw or "").strip()
    lowered = text.lower()
    blq = lowered in BLQ_TOKENS or lowered.startswith("<") or lowered == ""
    if blq:
        if rule == "missing":
            return None, True
        if rule == "half-lloq":
            if lloq is None:
                raise InputError("--blq-rule half-lloq needs --lloq")
            return lloq / 2.0, True
        return 0.0, True
    value = parse_float(text, "conc")
    if value is None:
        return None, True
    if value < 0:
        raise InputError("concentrations must be non-negative")
    if lloq is not None and value < lloq:
        if rule == "missing":
            return None, True
        return (lloq / 2.0 if rule == "half-lloq" else 0.0), True
    return value, False


def load_profiles(args: argparse.Namespace) -> list[Profile]:
    rows = read_table(args.input)
    require_columns(rows, [args.time_column, args.conc_column], str(args.input))
    has_subject = args.subject_column in rows[0]
    if args.dose is None and args.dose_column not in rows[0]:
        raise InputError(
            f"give a dose with --dose, or a per-subject '{args.dose_column}' column in the input"
        )

    buckets: dict[str, list[dict]] = {}
    for row in rows:
        subject = row[args.subject_column].strip() if has_subject else "1"
        buckets.setdefault(subject or "1", []).append(row)

    profiles = []
    for subject, subject_rows in buckets.items():
        times, concs, blqs = [], [], []
        for index, row in enumerate(subject_rows):
            time = parse_float(row.get(args.time_column), f"{args.time_column} (row {index + 1})")
            flagged = str(row.get("blq", "")).strip() in {"1", "y", "yes", "true"}
            value, is_blq = _parse_conc(row.get(args.conc_column, ""), args.lloq, args.blq_rule)
            if flagged and not is_blq:
                value, is_blq = _parse_conc("BLQ", args.lloq, args.blq_rule)
            if value is None:
                continue
            times.append(time)
            concs.append(value)
            blqs.append(is_blq)
        if not times:
            raise InputError(f"subject {subject}: no usable concentration records")

        order = np.argsort(np.asarray(times, dtype=float), kind="stable")
        time_array = np.asarray(times, dtype=float)[order]
        conc_array = np.asarray(concs, dtype=float)[order]
        blq_array = np.asarray(blqs, dtype=bool)[order]

        if args.dose is not None:
            dose = args.dose
        else:
            dose = parse_float(subject_rows[0].get(args.dose_column), args.dose_column)
        if dose is None or dose <= 0:
            raise InputError(f"subject {subject}: dose must be positive")

        tau = args.tau
        if args.tau is None and "tau" in subject_rows[0]:
            tau = parse_float(subject_rows[0].get("tau"), "tau", allow_missing=True)
        tinf = args.tinf
        if args.tinf is None and "tinf" in subject_rows[0]:
            tinf = parse_float(subject_rows[0].get("tinf"), "tinf", allow_missing=True)

        if np.any(time_array < 0) or np.any(np.diff(time_array) <= 0):
            raise InputError(f"subject {subject}: times must be non-negative and distinct")
        if tau is not None and (not math.isfinite(tau) or tau <= 0):
            raise InputError("tau must be finite and positive")
        if args.route == "iv-infusion" and (tinf is None or not math.isfinite(tinf) or tinf <= 0):
            raise InputError("iv-infusion needs a positive --tinf or tinf column")
        profiles.append(Profile(subject, time_array, conc_array, blq_array, float(dose), tau, tinf))
    return profiles


# ------------------------------------------------------------- trapezoidal


def _segment(t0: float, t1: float, c0: float, c1: float, method: str) -> tuple[float, float]:
    """AUC and AUMC over one interval. Returns (auc, aumc)."""
    dt = t1 - t0
    if dt <= 0:
        return 0.0, 0.0
    use_log = (
        method in {"linup-logdown", "log"}
        and c0 > 0
        and c1 > 0
        and (c1 < c0 or method == "log")
        and not math.isclose(c0, c1)
    )
    if not use_log:
        return (c0 + c1) / 2.0 * dt, (t0 * c0 + t1 * c1) / 2.0 * dt
    k = math.log(c0 / c1) / dt
    auc = (c0 - c1) / k
    aumc = (t0 * c0 - t1 * c1) / k + (c0 - c1) / (k * k)
    return auc, aumc


def cumulative_auc(time: np.ndarray, conc: np.ndarray, method: str) -> tuple[np.ndarray, np.ndarray]:
    auc = np.zeros_like(time)
    aumc = np.zeros_like(time)
    for i in range(1, len(time)):
        d_auc, d_aumc = _segment(time[i - 1], time[i], conc[i - 1], conc[i], method)
        auc[i] = auc[i - 1] + d_auc
        aumc[i] = aumc[i - 1] + d_aumc
    return auc, aumc


def interpolate(time: np.ndarray, conc: np.ndarray, target: float, method: str) -> float:
    """Concentration at an arbitrary time, consistent with the AUC rule."""
    if target <= time[0]:
        return float(conc[0])
    if target >= time[-1]:
        return float(conc[-1])
    i = int(np.searchsorted(time, target))
    t0, t1, c0, c1 = time[i - 1], time[i], conc[i - 1], conc[i]
    use_log = method in {"linup-logdown", "log"} and c0 > 0 and c1 > 0 and (c1 < c0 or method == "log")
    if not use_log:
        return float(c0 + (c1 - c0) * (target - t0) / (t1 - t0))
    k = math.log(c0 / c1) / (t1 - t0)
    return float(c0 * math.exp(-k * (target - t0)))


def partial_auc(time: np.ndarray, conc: np.ndarray, start: float, end: float, method: str) -> float:
    if start < time[0] or end > time[-1] or end <= start:
        raise InputError("partial AUC needs both boundaries within sampled times and end > start")
    inner = [t for t in time if start < t < end]
    knots = [start, *inner, end]
    values = [interpolate(time, conc, t, method) for t in knots]
    total = 0.0
    for i in range(1, len(knots)):
        total += _segment(knots[i - 1], knots[i], values[i - 1], values[i], method)[0]
    return total


# --------------------------------------------------------------- lambda_z


@dataclass
class LambdaZ:
    lam: float | None = None
    intercept: float | None = None
    r2: float | None = None
    r2_adj: float | None = None
    n_points: int = 0
    t_first: float | None = None
    t_last: float | None = None
    clast_pred: float | None = None
    reason: str = ""
    excluded_cmax: bool = True

    @property
    def half_life(self) -> float | None:
        return math.log(2.0) / self.lam if self.lam and self.lam > 0 else None


def _loglinear_fit(t: np.ndarray, c: np.ndarray) -> tuple[float, float, float]:
    """Slope, intercept, r2 of ln(C) on time."""
    if len(t) < 2 or np.ptp(t) <= 0:
        raise InputError("lambda_z needs distinct sample times")
    y = np.log(c)
    tbar, ybar = t.mean(), y.mean()
    sxx = float(np.sum((t - tbar) ** 2))
    slope = float(np.sum((t - tbar) * (y - ybar)) / sxx)
    intercept = float(ybar - slope * tbar)
    fitted = intercept + slope * t
    ss_res = float(np.sum((y - fitted) ** 2))
    ss_tot = float(np.sum((y - ybar) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return slope, intercept, r2


def estimate_lambda_z(
    time: np.ndarray,
    conc: np.ndarray,
    is_blq: np.ndarray,
    tmax: float,
    min_points: int = 3,
    manual: tuple[float, float] | None = None,
) -> LambdaZ:
    """Select the terminal window by best adjusted r-squared.

    This helper starts from the last three quantifiable points, extends
    backwards, and retains a longer window only when adjusted r-squared
    improves by more than 0.0001. Unlike Phoenix Best Fit, it does not favor
    the longer window when scores are within that tolerance. Neither plain
    nor adjusted r-squared is monotonic as observations are added.

    Points at or before Tmax are never eligible in this helper. Distribution
    and absorption can still contaminate the tail; bias direction is not fixed.
    """
    if min_points < 3:
        raise InputError("lambda_z requires at least 3 points")
    eligible = (~is_blq) & (conc > 0) & (time > tmax)
    idx = np.flatnonzero(eligible)
    if manual is not None:
        lo, hi = manual
        idx = np.flatnonzero(eligible & (time >= lo) & (time <= hi))
        if len(idx) < 3:
            return LambdaZ(reason=f"manual window {lo}-{hi} contains {len(idx)} quantifiable points")
        slope, intercept, r2 = _loglinear_fit(time[idx], conc[idx])
        if slope >= 0:
            return LambdaZ(reason="manual terminal slope is not negative", n_points=len(idx))
        n = len(idx)
        r2_adj = 1.0 - (1.0 - r2) * (n - 1) / (n - 2) if n > 2 else float("nan")
        return LambdaZ(
            lam=-slope,
            intercept=intercept,
            r2=r2,
            r2_adj=r2_adj,
            n_points=n,
            t_first=float(time[idx][0]),
            t_last=float(time[idx][-1]),
            clast_pred=float(math.exp(intercept + slope * time[np.flatnonzero((~is_blq) & (conc > 0))[-1]])),
            reason="manual window",
            excluded_cmax=bool(np.all(time[idx] > tmax)),
        )

    if len(idx) < min_points:
        return LambdaZ(reason=f"only {len(idx)} quantifiable points after Tmax; need {min_points}")

    best: LambdaZ | None = None
    for start in range(len(idx) - min_points, -1, -1):
        window = idx[start:]
        n = len(window)
        slope, intercept, r2 = _loglinear_fit(time[window], conc[window])
        if n <= 2 or not math.isfinite(r2) or slope >= 0:
            continue
        r2_adj = 1.0 - (1.0 - r2) * (n - 1) / (n - 2)
        candidate = LambdaZ(
            lam=-slope,
            intercept=intercept,
            r2=r2,
            r2_adj=r2_adj,
            n_points=n,
            t_first=float(time[window][0]),
            t_last=float(time[window][-1]),
            clast_pred=float(math.exp(intercept + slope * time[window][-1])),
            reason="best adjusted r2",
        )
        if best is None or (candidate.r2_adj or -math.inf) > (best.r2_adj or -math.inf) + 1e-4:
            best = candidate
    if best is None:
        return LambdaZ(reason="no window of at least 3 points could be fitted")
    if best.lam is not None and best.lam <= 0:
        return LambdaZ(reason=f"terminal slope is not negative (lambda_z = {best.lam:.4g})", n_points=best.n_points)
    return best


# ------------------------------------------------------------------- NCA


def analyse(profile: Profile, args: argparse.Namespace) -> tuple[dict, LambdaZ, list[str]]:
    findings: list[str] = []
    time, conc, is_blq = profile.time, profile.conc, profile.is_blq
    quantifiable = (~is_blq) & (conc > 0)

    if not np.any(quantifiable):
        findings.append(f"subject {profile.subject}: every sample is BLQ; no parameters computed")
        return {"id": profile.subject}, LambdaZ(reason="all BLQ"), findings

    peak = int(np.argmax(np.where(quantifiable, conc, -np.inf)))
    cmax, tmax = float(conc[peak]), float(time[peak])
    last = int(np.flatnonzero(quantifiable)[-1])
    clast, tlast = float(conc[last]), float(time[last])

    if time[0] > 0:
        findings.append(f"subject {profile.subject}: first sample is at {time[0]:g}; AUC starts there, not at dose time 0; CL and volume estimates omit early exposure")
    auc_cum, aumc_cum = cumulative_auc(time, conc, args.auc_method)
    auc_last, aumc_last = float(auc_cum[last]), float(aumc_cum[last])

    lz = estimate_lambda_z(time, conc, is_blq, tmax, args.lambda_z_points, args.lambda_z_window)

    row: dict[str, object] = {
        "id": profile.subject,
        "dose": profile.dose,
        "n_obs": int(len(time)),
        "n_blq": int(np.sum(is_blq)),
        "cmax": cmax,
        "tmax": tmax,
        "clast": clast,
        "tlast": tlast,
        "auc_last": auc_last,
    }
    if profile.tau:
        row["auc_tau"] = partial_auc(time, conc, 0.0, profile.tau, args.auc_method)

    if lz.lam and profile.tau is None:
        lam = lz.lam
        row["lambda_z"] = lam
        row["t_half"] = lz.half_life
        row["r2_adj"] = lz.r2_adj
        row["lambda_z_n"] = lz.n_points
        auc_inf_obs = auc_last + clast / lam
        auc_inf_pred = auc_last + (lz.clast_pred or clast) / lam
        aumc_inf = aumc_last + tlast * clast / lam + clast / lam**2
        row["auc_inf_obs"] = auc_inf_obs
        row["auc_inf_pred"] = auc_inf_pred
        row["pct_auc_extrap"] = 100.0 * (auc_inf_obs - auc_last) / auc_inf_obs
        row["pct_aumc_extrap"] = 100.0 * (aumc_inf - aumc_last) / aumc_inf if aumc_inf > 0 else float("nan")

        mrt = aumc_inf / auc_inf_obs
        if args.route == "iv-infusion" and profile.tinf:
            mrt -= profile.tinf / 2.0
        row["mrt"] = mrt

        clearance = profile.dose / auc_inf_obs
        row["cl_f" if args.route == "extravascular" else "cl"] = clearance
        row["vz_f" if args.route == "extravascular" else "vz"] = clearance / lam
        if args.route != "extravascular":
            row["vss"] = clearance * mrt

        span = (lz.t_last - lz.t_first) / lz.half_life
        row["span_ratio"] = span

        prefix = f"subject {profile.subject}"
        if row["pct_auc_extrap"] > args.max_extrap:
            findings.append(
                f"{prefix}: {row['pct_auc_extrap']:.1f}% of AUCinf is extrapolated "
                f"(above {args.max_extrap:.0f}%); AUCinf is driven by the lambda_z fit, not by data"
            )
        if lz.r2_adj is not None and lz.r2_adj < args.min_r2_adj:
            findings.append(
                f"{prefix}: terminal-phase adjusted r2 is {lz.r2_adj:.4f} (below {args.min_r2_adj}); "
                "half-life, Vz and AUCinf inherit that uncertainty"
            )
        if span < args.min_span:
            findings.append(
                f"{prefix}: lambda_z window spans {span:.2f} half-lives (below {args.min_span}); "
                "the terminal phase may not have been reached"
            )
        if lz.n_points < 3:
            findings.append(f"{prefix}: lambda_z estimated from {lz.n_points} points")
    elif not lz.lam:
        findings.append(f"subject {profile.subject}: lambda_z not estimable - {lz.reason}")

    if profile.tau:
        if np.any(time > profile.tau):
            raise InputError("--tau input must contain only one interval [0, tau]")
        findings.append(f"subject {profile.subject}: --tau assumes demonstrated steady state; AUCinf and single-dose CL/Vz/Vss are withheld")
        tau = profile.tau
        auc_tau = float(row["auc_tau"])
        cmin = float(np.min(conc[(time >= 0) & (time <= tau) & quantifiable])) if np.any(quantifiable) else float("nan")
        cavg = auc_tau / tau
        row["cavg_ss"] = cavg
        row["cmin_ss"] = cmin
        row["ptf_pct"] = 100.0 * (cmax - cmin) / cavg if cavg else float("nan")
        row["swing"] = (cmax - cmin) / cmin if cmin else float("nan")
        row["cl_ss_f" if args.route == "extravascular" else "cl_ss"] = profile.dose / auc_tau
        if lz.lam:
            row["terminal_slope_accumulation_index"] = 1.0 / (-math.expm1(-lz.lam * tau))
            findings.append("terminal-slope accumulation index is a monoexponential heuristic, not the observed AUC/peak accumulation ratio")

    for start, end in args.partial_auc:
        if end > tlast:
            findings.append(
                f"subject {profile.subject}: partial AUC {start:g}-{end:g} extends past the last "
                f"quantifiable sample at {tlast:g}; integration uses the declared BLQ substitutions beyond Clast"
            )
        row[f"auc_{start:g}_{end:g}"] = partial_auc(time, conc, start, end, args.auc_method)

    prefix = f"subject {profile.subject}"
    if peak == len(time) - 1:
        findings.append(f"{prefix}: Cmax is the last sample; the peak and the terminal phase are not characterised")
    if peak == 0 and args.route == "extravascular":
        findings.append(f"{prefix}: Cmax is the first sample; the true peak may precede the first draw")
    if is_blq[:peak].any() and args.blq_rule == "zero":
        row["leading_blq_set_to_zero"] = int(np.sum(is_blq[:peak]))

    return row, lz, findings


# --------------------------------------------------------------- summaries


def summarise(rows: Sequence[dict], keys: Sequence[str]) -> list[dict]:
    out = []
    for key in keys:
        values = [float(r[key]) for r in rows if isinstance(r.get(key), (int, float)) and math.isfinite(float(r[key]))]
        if len(values) < 1:
            continue
        arr = np.asarray(values)
        entry: dict[str, object] = {
            "parameter": key,
            "n": len(arr),
            "mean": float(arr.mean()),
            "sd": float(arr.std(ddof=1)) if len(arr) > 1 else float("nan"),
            "cv_pct": float(100.0 * arr.std(ddof=1) / arr.mean()) if len(arr) > 1 and arr.mean() else float("nan"),
            "median": float(np.median(arr)),
            "min": float(arr.min()),
            "max": float(arr.max()),
        }
        if np.all(arr > 0):
            logs = np.log(arr)
            entry["geo_mean"] = float(np.exp(logs.mean()))
            entry["geo_cv_pct"] = (
                float(100.0 * math.sqrt(math.exp(float(logs.var(ddof=1))) - 1.0)) if len(arr) > 1 else float("nan")
            )
        out.append(entry)
    return out


# --------------------------------------------------------------------- CLI


def _partial_spec(text: str) -> tuple[float, float]:
    try:
        start, end = text.split("-", 1)
        lo, hi = float(start), float(end)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"partial AUC must look like 0-24, got {text!r}") from exc
    if hi <= lo:
        raise argparse.ArgumentTypeError(f"partial AUC end must exceed start, got {text!r}")
    return lo, hi


def _window_spec(text: str) -> tuple[float, float]:
    return _partial_spec(text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Non-compartmental analysis with explicit lambda_z, BLQ, and trapezoidal choices.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("-i", "--input", required=True, help="concentration-time table (CSV/TSV, or - for stdin)")
    parser.add_argument("--dose", type=float, help="dose given to every subject")
    parser.add_argument("--dose-column", default="dose", help="per-subject dose column (default: dose)")
    parser.add_argument("--subject-column", default="id")
    parser.add_argument("--time-column", default="time")
    parser.add_argument("--conc-column", default="conc")
    parser.add_argument(
        "--route",
        choices=sorted(ROUTES),
        default="extravascular",
        help="route; decides whether CL/Vz are apparent (/F) and whether Vss is reported",
    )
    parser.add_argument("--tinf", type=float, help="infusion duration, for --route iv-infusion")
    parser.add_argument("--tau", type=float, help="dosing interval; requests steady-state parameters")
    parser.add_argument(
        "--auc-method",
        choices=("linup-logdown", "linear", "log"),
        default="linup-logdown",
        help="trapezoidal rule (default: linup-logdown, the usual regulatory choice)",
    )
    parser.add_argument("--lloq", type=float, help="lower limit of quantification")
    parser.add_argument(
        "--blq-rule",
        choices=("zero", "half-lloq", "missing"),
        default="zero",
        help="how BLQ samples enter the AUC (default: zero)",
    )
    parser.add_argument("--lambda-z-points", type=int, default=3, help="minimum points in the terminal fit (default: 3)")
    parser.add_argument("--lambda-z-window", type=_window_spec, help="force the terminal window, e.g. 8-48")
    parser.add_argument("--partial-auc", type=_partial_spec, action="append", default=[], help="e.g. --partial-auc 0-24")
    parser.add_argument("--min-r2-adj", type=float, default=0.80, help="flag terminal fits below this (default: 0.80)")
    parser.add_argument("--max-extrap", type=float, default=20.0, help="flag %%AUC extrapolated above this (default: 20)")
    parser.add_argument("--min-span", type=float, default=2.0, help="flag lambda_z spans below this many half-lives (default: 2)")
    parser.add_argument("--no-summary", action="store_true", help="per-subject table only")
    add_format_argument(parser)
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from _common import validate_numeric_args
    validate_numeric_args(args)
    if args.lloq is not None and args.lloq <= 0:
        raise InputError("--lloq must be positive")

    profiles = load_profiles(args)
    report = Report()
    report.note(f"route: {ROUTES[args.route]}")
    report.note(f"trapezoidal rule: {args.auc_method}; BLQ rule: {args.blq_rule}")
    report.note(
        "AUCinf_obs uses the observed Clast; AUCinf_pred uses the value predicted by the "
        "lambda_z fit. Report which one you used - they are not interchangeable."
    )

    rows, diagnostics, all_findings = [], [], []
    for profile in profiles:
        row, lz, findings = analyse(profile, args)
        rows.append(row)
        diagnostics.append(
            {
                "id": profile.subject,
                "lambda_z": lz.lam,
                "t_half": lz.half_life,
                "n_points": lz.n_points,
                "window_start": lz.t_first,
                "window_end": lz.t_last,
                "r2": lz.r2,
                "r2_adj": lz.r2_adj,
                "clast_pred": lz.clast_pred,
                "basis": lz.reason,
            }
        )
        all_findings.extend(findings)

    report.table("per-subject parameters", rows)
    report.table("lambda_z diagnostics", diagnostics)

    if not args.no_summary and len(rows) > 1:
        candidates = [
            "cmax",
            "tmax",
            "auc_last",
            "auc_inf_obs",
            "t_half",
            "cl_f",
            "cl",
            "vz_f",
            "vz",
            "vss",
            "mrt",
            "auc_tau",
            "cavg_ss",
        ]
        keys = [k for k in candidates if any(k in r for r in rows)]
        keys += [k for k in rows[0] if k.startswith("auc_") and k not in keys and k not in {"auc_last", "auc_tau"}]
        report.table("summary statistics", summarise(rows, keys))
        report.note(
            "Exposure metrics (AUC, Cmax) are conventionally summarised as geometric mean with "
            "geometric CV%; Tmax as median and range. Arithmetic statistics are shown alongside."
        )

    for finding in all_findings:
        report.finding(finding)
    return report.emit(args.format)


if __name__ == "__main__":
    raise SystemExit(main_wrapper(run))

````

<a id="resource-67ca2b84ae1ce4f6"></a>

### `scripts/simulate_regimen.py`

<!-- embedded-resource: {"path":"scripts/simulate_regimen.py","encoding":"utf-8","bytes":17629,"sha256":"145d8eebfea3ad569b2fa18878e13d616ddef88dcd3ebfaeb34f9265e0921fca"} -->
````python
#!/usr/bin/env python3
"""Simulate dosing regimens, with or without between-subject variability.

Deterministic and population simulations answer different questions. Target
attainment depends on the supplied population, target, omitted correlations
and uncertainty; a typical profile is not a distribution of patient outcomes.

    python3 simulate_regimen.py --cl 5 --v 40 --dose 500 --interval 12 --n-doses 10
    python3 simulate_regimen.py --cl 5 --v 40 --q 8 --v2 60 --dose 500 --interval 8 \\
        --route oral --ka 1.2 --f 0.7 --n-doses 10
    python3 simulate_regimen.py --cl 5 --v 40 --dose 500 --interval 12 --simulate 2000 \\
        --omega-cl 0.35 --omega-v 0.25 --target-trough 2.0
    python3 simulate_regimen.py --vmax 200 --km 5 --v 40 --dose 300 --interval 24 \\
        --n-doses 7 --nonlinear
    python3 simulate_regimen.py --compare "500@12,750@8,1000@24" --cl 5 --v 40
"""

from __future__ import annotations

import argparse
import math
from typing import Sequence

import numpy as np

from _common import InputError, Report, add_format_argument, main_wrapper

from _models import (
    build_regimen,
    disposition,
    simulate_linear,
    simulate_michaelis_menten,
    steady_state_metrics,
)


def summarise_interval(evaluate, start: float, end: float, points: int = 4001) -> dict[str, float]:
    """Summarise one dosing interval on its own dedicated grid.

    The interval is closed at the start (immediately *after* that dose) and
    open at the end (immediately *before* the next one). Subsetting a shared
    grid instead gets both ends wrong: a point landing exactly on the next dose
    reports that dose's peak as this interval's Cmax, and a point landing on
    this interval's own dose can be read as the previous trough.
    """
    window_t = np.linspace(start, end, points)
    window_t[-1] = end - 1e-9  # pre-dose trough, not the next dose's peak
    window_c = np.asarray(evaluate(window_t), dtype=float)
    auc = float(np.trapezoid(window_c, window_t))
    cmax = float(window_c.max())
    cmin = float(window_c.min())
    cavg = auc / (end - start)
    return {
        "auc_tau": auc,
        "cmax": cmax,
        "tmax": float(window_t[int(np.argmax(window_c))] - start),
        "cmin": cmin,
        "cavg": cavg,
        "peak_trough_fluctuation_pct": 100.0 * (cmax - cmin) / cavg if cavg else float("nan"),
        "swing": (cmax - cmin) / cmin if cmin > 0 else float("nan"),
    }


def _regimen_spec(text: str) -> tuple[float, float]:
    if "@" not in text:
        raise argparse.ArgumentTypeError(f"regimen must look like 500@12 (dose@interval), got {text!r}")
    dose_text, interval_text = text.split("@", 1)
    try:
        return float(dose_text), float(interval_text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"could not parse regimen {text!r}") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Simulate single- and multiple-dose regimens, deterministically or with IIV.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--cl", type=float, help="clearance")
    parser.add_argument("--v", type=float, required=True, help="central volume")
    parser.add_argument("--q", type=float, action="append", default=[], help="intercompartmental clearance (repeatable)")
    parser.add_argument("--v2", type=float, action="append", default=[], help="peripheral volume (repeatable, pairs with --q)")
    parser.add_argument("--route", choices=("iv-bolus", "iv-infusion", "oral"), default="iv-bolus")
    parser.add_argument("--ka", type=float, help="absorption rate constant for --route oral")
    parser.add_argument("--f", type=float, default=1.0, help="bioavailable fraction (default: 1.0)")
    parser.add_argument("--tlag", type=float, default=0.0)
    parser.add_argument("--tinf", type=float, default=0.0, help="infusion duration for --route iv-infusion")

    parser.add_argument("--dose", type=float, help="dose amount")
    parser.add_argument("--interval", type=float, help="dosing interval")
    parser.add_argument("--n-doses", type=int, default=1)
    parser.add_argument("--loading", type=float, help="different first dose")
    parser.add_argument("--steady-state", action="store_true", help="report closed-form steady-state metrics")
    parser.add_argument("--compare", help="comma-separated dose@interval regimens to compare")

    parser.add_argument("--nonlinear", action="store_true", help="Michaelis-Menten elimination instead of linear")
    parser.add_argument("--vmax", type=float, help="maximum elimination rate (amount/time) for --nonlinear")
    parser.add_argument("--km", type=float, help="Michaelis constant (concentration) for --nonlinear")

    parser.add_argument("--simulate", type=int, help="number of virtual subjects for a Monte Carlo simulation")
    parser.add_argument("--omega-cl", type=float, default=0.0, help="between-subject CV of clearance")
    parser.add_argument("--omega-v", type=float, default=0.0, help="between-subject CV of volume")
    parser.add_argument("--seed", type=int, default=20260727)
    parser.add_argument("--target-trough", type=float, help="report the fraction of subjects above this trough")
    parser.add_argument("--target-peak-below", type=float, help="report the fraction of subjects with a peak below this")
    parser.add_argument("--target-auc", type=float, help="report the fraction of subjects above this AUC over the interval")

    parser.add_argument("--profile", action="store_true", help="also emit the concentration-time profile")
    parser.add_argument("--profile-points", type=int, default=25)
    add_format_argument(parser)
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from _common import validate_numeric_args
    validate_numeric_args(args)
    if len(args.q) != len(args.v2):
        raise InputError(f"{len(args.q)} --q values but {len(args.v2)} --v2 values; they pair up")
    if args.route == "oral" and args.ka is None:
        raise InputError("--route oral needs --ka")
    if args.route == "iv-infusion" and args.tinf <= 0:
        raise InputError("--route iv-infusion needs a positive --tinf")
    if args.nonlinear and (args.vmax is None or args.km is None):
        raise InputError("--nonlinear needs --vmax and --km")
    if not args.nonlinear and args.cl is None:
        raise InputError("--cl is required for a linear model")

    report = Report()
    if any(x <= 0 for x in args.q + args.v2) or (args.loading is not None and args.loading < 0) or args.profile_points < 2:
        raise InputError("peripheral Q/V must be positive, loading non-negative and profile-points >= 2")
    if args.nonlinear and (args.vmax <= 0 or args.km <= 0):
        raise InputError("Vmax and Km must be positive")
    if args.v <= 0 or (args.cl is not None and args.cl <= 0) or not 0 < args.f <= 1:
        raise InputError("CL, V must be positive; F must be in (0,1]")
    if args.n_doses < 1 or (args.dose is not None and args.dose <= 0) or (args.interval is not None and args.interval <= 0):
        raise InputError("dose count, dose and interval must be positive")
    if args.tlag < 0 or args.tinf < 0 or (args.ka is not None and args.ka <= 0):
        raise InputError("lag and infusion must be non-negative; ka positive")
    if args.route != "oral" and args.f != 1:
        raise InputError("IV bioavailability is 1; --f applies only to oral dosing")
    if args.route != "iv-infusion" and args.tinf:
        raise InputError("--tinf applies only to iv-infusion")
    if args.nonlinear and (args.tlag or args.steady_state):
        raise InputError("nonlinear lag/steady-state calculations are not implemented")
    if (args.compare or args.steady_state) and args.route != "iv-bolus":
        raise InputError("closed-form --compare/--steady-state supports iv-bolus only; simulate the actual oral/infusion regimen without those flags")
    if args.steady_state and args.interval is None:
        raise InputError("--steady-state needs --interval")
    if args.simulate is not None and args.simulate <= 0:
        raise InputError("--simulate must be positive")
    if args.omega_cl < 0 or args.omega_v < 0:
        raise InputError("variability CVs must be non-negative")

    # ---- regimen comparison
    if args.compare:
        regimens = [_regimen_spec(chunk.strip()) for chunk in args.compare.split(",")]
        if args.nonlinear:
            raise InputError("--compare currently supports linear models only")
        disp = disposition(args.cl, args.v, args.q, args.v2)
        rows = []
        for dose, interval in regimens:
            metrics = steady_state_metrics(disp, dose, interval, f=args.f)
            rows.append(
                {
                    "regimen": f"{dose:g} q{interval:g}h",
                    "daily_dose": dose * 24.0 / interval,
                    "auc_tau_ss": metrics["auc_tau_ss"],
                    "cavg_ss": metrics["cavg_ss"],
                    "cmax_ss_bolus": metrics["cmax_ss_bolus"],
                    "cmin_ss_bolus": metrics["cmin_ss_bolus"],
                    "ptf_pct": metrics["peak_trough_fluctuation_pct"],
                    "accumulation_ratio_auc": metrics["accumulation_ratio_auc"],
                }
            )
        report.table("steady-state comparison", rows)
        report.note(
            "Cmax and Cmin here are the bolus-equivalent extremes. Average concentration depends only "
            "on the daily dose and clearance, so regimens matched on daily dose differ in fluctuation, "
            "not in Cavg."
        )
        return report.emit(args.format)

    if args.dose is None or (args.n_doses > 1 and not args.interval):
        raise InputError("--dose is required, and a multiple-dose regimen needs --interval")
    interval = args.interval or 0.0

    regimen = build_regimen(
        args.dose,
        interval=args.interval,
        n_doses=args.n_doses,
        duration=args.tinf,
        route="oral" if args.route == "oral" else "iv",
        loading=args.loading,
    )
    horizon = interval * args.n_doses if args.n_doses > 1 else max(interval, 1.0) * 10
    times = np.linspace(0.0, horizon, max(200 * max(args.n_doses, 1), 400) + 1)

    # ---- deterministic profile
    if args.nonlinear:
        def evaluate(grid: np.ndarray) -> np.ndarray:
            return simulate_michaelis_menten(
                grid,
                regimen,
                vmax=args.vmax,
                km=args.km,
                v1=args.v,
                q=args.q,
                vp=args.v2,
                ka=args.ka if args.route == "oral" else None,
                f=args.f,
            )

        conc = evaluate(times)
        report.note(
            "Michaelis-Menten elimination: exposure is not proportional to dose and superposition does "
            "not apply, so multiple-dose behaviour cannot be inferred from a single-dose profile."
        )
        cl_at_steady = args.vmax / (args.km + float(conc.max())) if conc.size else float("nan")
        report.scalar("clearance_at_peak_concentration", cl_at_steady)
    else:
        disp = disposition(args.cl, args.v, args.q, args.v2)

        def evaluate(grid: np.ndarray) -> np.ndarray:
            return simulate_linear(grid, regimen, disp, ka=args.ka, f=args.f, tlag=args.tlag)

        conc = evaluate(times)
        report.scalar("terminal_half_life", disp.terminal_half_life)
        report.scalar("vss", disp.vss)
        report.scalar("mrt_iv", disp.mrt_iv)
        for i, half in enumerate(disp.half_lives, start=1):
            report.scalar(f"t_half_phase{i}", float(half))

    if args.n_doses > 1:
        last = summarise_interval(evaluate, (args.n_doses - 1) * interval, args.n_doses * interval)
        first = summarise_interval(evaluate, 0.0, interval)
        report.table(
            "dosing-interval summary",
            [
                {"interval": "first", **first},
                {"interval": f"last (#{args.n_doses})", **last},
                {
                    "interval": "accumulation (last/first)",
                    "auc_tau": last["auc_tau"] / first["auc_tau"] if first["auc_tau"] else float("nan"),
                    "cmax": last["cmax"] / first["cmax"] if first["cmax"] else float("nan"),
                    "cmin": last["cmin"] / first["cmin"] if first["cmin"] > 0 else float("nan"),
                    "cavg": last["cavg"] / first["cavg"] if first["cavg"] else float("nan"),
                },
            ],
        )
    else:
        report.scalar("cmax", float(conc.max()))
        report.scalar("tmax", float(times[int(np.argmax(conc))]))
        report.scalar("auc_over_horizon", float(np.trapezoid(conc, times)))

    if args.steady_state and not args.nonlinear:
        metrics = steady_state_metrics(disposition(args.cl, args.v, args.q, args.v2), args.dose, interval, f=args.f)
        report.table("closed-form steady state", [{"metric": k, "value": v} for k, v in metrics.items()])
        if args.n_doses > 1 and args.n_doses * interval < metrics["time_to_95pct_ss"]:
            report.finding(
                f"the simulation covers {args.n_doses * interval:g} time units but 95% of steady state "
                f"is not reached until {metrics['time_to_95pct_ss']:.1f}; the last interval shown is not "
                "steady state"
            )

    # ---- Monte Carlo
    if args.simulate:
        if args.nonlinear:
            raise InputError("--simulate currently supports linear models only")
        if args.omega_cl <= 0 and args.omega_v <= 0:
            raise InputError("--simulate needs at least one of --omega-cl or --omega-v above zero")
        rng = np.random.default_rng(args.seed)
        n = args.simulate
        sd_cl = math.sqrt(math.log(1.0 + args.omega_cl**2)) if args.omega_cl > 0 else 0.0
        sd_v = math.sqrt(math.log(1.0 + args.omega_v**2)) if args.omega_v > 0 else 0.0
        cl_draws = args.cl * np.exp(rng.normal(0.0, sd_cl, n)) if sd_cl else np.full(n, args.cl)
        v_draws = args.v * np.exp(rng.normal(0.0, sd_v, n)) if sd_v else np.full(n, args.v)

        start = (args.n_doses - 1) * interval if args.n_doses > 1 else 0.0
        end = args.n_doses * interval if args.n_doses > 1 else horizon
        window = np.linspace(start, end, 401)
        troughs = np.empty(n)
        peaks = np.empty(n)
        aucs = np.empty(n)
        for i in range(n):
            disp_i = disposition(cl_draws[i], v_draws[i], args.q, args.v2)
            profile = simulate_linear(window, regimen, disp_i, ka=args.ka, f=args.f, tlag=args.tlag)
            troughs[i] = profile[-1] if args.n_doses > 1 else profile.min()
            peaks[i] = profile.max()
            aucs[i] = float(np.trapezoid(profile, window))

        def percentiles(values: np.ndarray, label: str) -> dict:
            return {
                "metric": label,
                "p5": float(np.percentile(values, 5)),
                "p25": float(np.percentile(values, 25)),
                "median": float(np.percentile(values, 50)),
                "p75": float(np.percentile(values, 75)),
                "p95": float(np.percentile(values, 95)),
                "geo_mean": float(np.exp(np.mean(np.log(np.maximum(values, 1e-12))))),
            }

        report.table(
            f"simulated population (n = {n})",
            [percentiles(peaks, "peak"), percentiles(troughs, "trough"), percentiles(aucs, "auc_over_interval")],
        )

        attainment = []
        if args.target_trough is not None:
            fraction = float(np.mean(troughs >= args.target_trough))
            attainment.append({"target": f"trough >= {args.target_trough:g}", "fraction_attaining": fraction})
        if args.target_peak_below is not None:
            fraction = float(np.mean(peaks <= args.target_peak_below))
            attainment.append({"target": f"peak <= {args.target_peak_below:g}", "fraction_attaining": fraction})
        if args.target_auc is not None:
            fraction = float(np.mean(aucs >= args.target_auc))
            attainment.append({"target": f"AUC >= {args.target_auc:g}", "fraction_attaining": fraction})
        if args.target_trough is not None and args.target_peak_below is not None:
            both = float(np.mean((troughs >= args.target_trough) & (peaks <= args.target_peak_below)))
            attainment.append({"target": "both trough and peak targets", "fraction_attaining": both})
        if attainment:
            report.table("probability of target attainment", attainment)
            for row in attainment:
                if row["fraction_attaining"] < 0.9:
                    report.finding(
                        f"{row['target']}: only {100 * row['fraction_attaining']:.1f}% of simulated "
                        "subjects attain this target"
                    )
        report.note(
            "Between-subject variability only, with independent CL/V draws and fixed population parameters. Between-occasion variability and parameter uncertainty may raise or lower attainment. Assay noise belongs to observed-level predictions, not latent true exposure."
        )

    if args.profile:
        step = max(len(times) // max(args.profile_points, 1), 1)
        report.table(
            "concentration-time profile",
            [{"time": float(t), "conc": float(c)} for t, c in zip(times[::step], conc[::step])],
        )

    return report.emit(args.format)


if __name__ == "__main__":
    raise SystemExit(main_wrapper(run))

````

<a id="resource-ef95a2451c706d61"></a>

### `scripts/tdm_bayes.py`

<!-- embedded-resource: {"path":"scripts/tdm_bayes.py","encoding":"utf-8","bytes":13300,"sha256":"c17cfc052bd3bbec01536290fca580c00ebc8f36d6a0f55ac51c55b5cb7e9716"} -->
````python
#!/usr/bin/env python3
"""Research MAP fitting for a simple one-compartment prior and fixed IV regimen.

Assumes identical evenly spaced doses, fixed physiology and Gaussian residual
error. The included vancomycin prior is illustrative, not clinically validated.
No posterior interval or patient-specific dose recommendation is provided.

    python3 tdm_bayes.py --custom --cl-pop 5 --v-pop 40 --dose 1000 --interval 12 --level 15@10
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from _common import InputError, Report, add_format_argument, main_wrapper

from _models import build_regimen, disposition, simulate_linear

try:
    from scipy.optimize import minimize
except ImportError as exc:  # pragma: no cover
    raise SystemExit("tdm_bayes.py needs scipy: uv pip install scipy") from exc


@dataclass
class PopulationModel:
    name: str
    description: str
    cl_pop: float          # L/h at the reference covariates
    v_pop: float           # L
    omega_cl: float        # apparent CV of between-subject variability
    omega_v: float
    prop_error: float
    add_error: float
    target: str
    reference: str

    def individualise(self, weight: float | None, crcl: float | None) -> tuple[float, float]:
        return self.cl_pop, self.v_pop


@dataclass
class VancomycinAdult(PopulationModel):
    def individualise(self, weight: float | None, crcl: float | None) -> tuple[float, float]:
        if weight is None or crcl is None:
            raise InputError("the vancomycin model needs --weight and --crcl")
        # A conventional two-covariate adult parameterisation: clearance
        # proportional to creatinine clearance, volume proportional to weight.
        return 0.048 * crcl, 0.72 * weight


LIBRARY: dict[str, PopulationModel] = {
    "vancomycin-adult": VancomycinAdult(
        name="vancomycin-adult",
        description="Adult vancomycin, one compartment, CL from creatinine clearance and V from weight",
        cl_pop=3.6,
        v_pop=58.0,
        omega_cl=0.27,
        omega_v=0.25,
        prop_error=0.15,
        add_error=1.0,
        target="AUC24/MIC 400-600 with an assumed MIC of 1 mg/L (2020 consensus guideline)",
        reference="illustrative parameterisation - substitute the model validated for your population",
    ),
}


def map_estimate(
    model: PopulationModel,
    cl_prior: float,
    v_prior: float,
    dose: float,
    interval: float,
    n_doses: int,
    infusion: float,
    levels: list[tuple[float, float]],
) -> dict:
    """Minimise the MAP objective: weighted residuals plus the prior penalty.

    The objective is ``sum((obs - pred)^2 / var_i) + sum(eta_k^2 / omega_k^2)``.
    The second term is what makes this Bayesian rather than a two-point fit,
    and it is the reason a single trough can still yield a usable individual
    estimate.
    """
    last_dose_time = (n_doses - 1) * interval

    def predict(eta: np.ndarray, times: np.ndarray) -> np.ndarray:
        cl = cl_prior * math.exp(eta[0])
        v = v_prior * math.exp(eta[1])
        disp = disposition(cl, v)
        regimen = build_regimen(dose, interval=interval, n_doses=n_doses, duration=infusion)
        return simulate_linear(times + last_dose_time, regimen, disp)

    times = np.asarray([t for _, t in levels], dtype=float)
    observed = np.asarray([c for c, _ in levels], dtype=float)

    def objective(eta: np.ndarray) -> float:
        predicted = predict(eta, times)
        variance = (model.prop_error * predicted) ** 2 + model.add_error**2
        residual = float(np.sum((observed - predicted) ** 2 / variance + np.log(variance)))
        prior = float((eta[0] / model.omega_cl) ** 2 + (eta[1] / model.omega_v) ** 2)
        return residual + prior

    best = minimize(objective, np.zeros(2), method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-10, "maxiter": 4000})
    eta = best.x
    cl = cl_prior * math.exp(eta[0])
    v = v_prior * math.exp(eta[1])
    predicted = predict(eta, times)
    return {
        "cl_individual": cl,
        "v_individual": v,
        "eta_cl": float(eta[0]),
        "eta_v": float(eta[1]),
        "cl_fold_vs_population": cl / cl_prior,
        "v_fold_vs_population": v / v_prior,
        "half_life": math.log(2.0) * v / cl,
        "objective": float(best.fun),
        "predictions": predicted,
        "observed": observed,
        "times": times,
        "converged": bool(best.success),
    }


def exposure_metrics(cl: float, v: float, dose: float, interval: float, infusion: float) -> dict:
    k = cl / v
    accumulation = -math.expm1(-k * interval)
    peak = dose / v / accumulation if infusion == 0 else dose / (infusion * cl) * (-math.expm1(-k * infusion)) / accumulation
    trough = peak * math.exp(-k * (interval - infusion))
    auc_tau = dose / cl
    per_day = 24.0 / interval
    return {
        "auc_tau": auc_tau,
        "auc_24h": auc_tau * per_day,
        "cmax_ss": peak,
        "cmin_ss": trough,
        "cavg_ss": auc_tau / interval,
    }


def recommend_dose(cl: float, target_auc24: float) -> float:
    """Model-implied total daily dose under linear steady-state PK, not clinical advice."""
    return target_auc24 * cl


# --------------------------------------------------------------------- CLI


def _level(text: str) -> tuple[float, float]:
    if "@" not in text:
        raise argparse.ArgumentTypeError(f"--level must look like 18.2@11.5 (conc@time), got {text!r}")
    conc_text, time_text = text.split("@", 1)
    try:
        conc, time = float(conc_text), float(time_text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"could not parse --level {text!r}") from exc
    if not math.isfinite(conc) or not math.isfinite(time) or conc <= 0 or time < 0:
        raise argparse.ArgumentTypeError("concentration must be positive and time non-negative")
    return conc, time


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="MAP Bayesian individualisation of a population PK model from measured levels.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--model", choices=sorted(LIBRARY), help="a bundled population model")
    parser.add_argument("--custom", action="store_true", help="supply population parameters directly")
    parser.add_argument("--cl-pop", type=float)
    parser.add_argument("--v-pop", type=float)
    parser.add_argument("--omega-cl", type=float, default=0.30)
    parser.add_argument("--omega-v", type=float, default=0.25)
    parser.add_argument("--prop-error", type=float, default=0.15)
    parser.add_argument("--add-error", type=float, default=0.5)
    parser.add_argument("--weight", type=float)
    parser.add_argument("--crcl", type=float, help="creatinine clearance, mL/min")
    parser.add_argument("--dose", type=float, required=True)
    parser.add_argument("--interval", type=float, required=True)
    parser.add_argument("--infusion", type=float, default=1.0, help="infusion duration, h (default: 1)")
    parser.add_argument("--doses-given", type=int, default=20, help="doses administered before the levels (default: 20)")
    parser.add_argument("--level", type=_level, action="append", required=True, help="conc@time-after-last-dose")
    parser.add_argument("--target-auc24", type=float, help="target AUC24 for an illustrative dose calculation")
    add_format_argument(parser)
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    from _common import validate_numeric_args
    validate_numeric_args(args)
    if bool(args.model) == bool(args.custom):
        raise InputError("choose either --model NAME or --custom")
    if args.custom:
        if args.cl_pop is None or args.v_pop is None:
            raise InputError("--custom needs --cl-pop and --v-pop")
        model = PopulationModel(
            name="custom",
            description="user-supplied population parameters",
            cl_pop=args.cl_pop,
            v_pop=args.v_pop,
            omega_cl=args.omega_cl,
            omega_v=args.omega_v,
            prop_error=args.prop_error,
            add_error=args.add_error,
            target="",
            reference="user supplied",
        )
        cl_prior, v_prior = args.cl_pop, args.v_pop
    else:
        model = LIBRARY[args.model]
        cl_prior, v_prior = model.individualise(args.weight, args.crcl)

    if cl_prior <= 0 or v_prior <= 0 or model.omega_cl <= 0 or model.omega_v <= 0:
        raise InputError("population CL, V and log-scale omega SDs must be positive")
    if model.prop_error < 0 or model.add_error <= 0:
        raise InputError("proportional error must be non-negative and additive SD positive")
    if args.doses_given < 1 or args.infusion < 0 or (args.target_auc24 is not None and args.target_auc24 <= 0):
        raise InputError("invalid dose count, infusion duration or target AUC")
    if args.interval <= 0 or args.dose <= 0:
        raise InputError("dose and interval must be positive")
    if args.infusion >= args.interval:
        raise InputError("infusion duration must be shorter than the dosing interval")
    for _, time in args.level:
        if time > args.interval:
            raise InputError(f"a level at {time} h is beyond the {args.interval} h dosing interval")

    result = map_estimate(
        model, cl_prior, v_prior, args.dose, args.interval, args.doses_given, args.infusion, args.level
    )

    report = Report()
    report.scalar("model", model.name)
    report.scalar("doses_given", args.doses_given)
    report.note("Levels use hours after the latest dose START; history is identical evenly spaced IV doses. Default 20 doses does not guarantee steady state. No posterior intervals or clinical model validation are provided.")
    report.scalar("population_cl", cl_prior)
    report.scalar("population_v", v_prior)
    report.scalar("individual_cl", result["cl_individual"])
    report.scalar("individual_v", result["v_individual"])
    report.scalar("eta_cl", result["eta_cl"])
    report.scalar("eta_v", result["eta_v"])
    report.scalar("individual_half_life", result["half_life"])

    report.table(
        "observed vs individual prediction",
        [
            {
                "time_after_dose": float(t),
                "observed": float(o),
                "predicted": float(p),
                "residual": float(o - p),
                "pct_error": 100.0 * (o - p) / o if o else float("nan"),
            }
            for t, o, p in zip(result["times"], result["observed"], result["predictions"])
        ],
    )

    current = exposure_metrics(result["cl_individual"], result["v_individual"], args.dose, args.interval, args.infusion)
    report.table("predicted exposure on the current regimen", [{"metric": k, "value": v} for k, v in current.items()])

    if args.target_auc24:
        daily = recommend_dose(result["cl_individual"], args.target_auc24)
        per_dose = daily / (24.0 / args.interval)
        report.scalar("target_auc24", args.target_auc24)
        report.scalar("model_target_total_daily_dose", daily)
        report.scalar("model_target_dose_per_interval", per_dose)
        report.note(
            "The model target calculation assumes linear pharmacokinetics, so AUC scales exactly with dose. "
            "It says nothing about whether the target itself is right for this patient."
        )

    if abs(result["eta_cl"]) > 2 * model.omega_cl:
        report.finding(
            f"the individual clearance is {result['cl_fold_vs_population']:.2f}-fold the population "
            f"value (eta = {result['eta_cl']:+.2f}, more than 2 omega). Either this patient is genuinely "
            "atypical, or a level was drawn at a mis-recorded time, or the population model does not "
            "apply to them. Check the sampling times before acting on the estimate."
        )
    if len(args.level) == 1:
        report.finding(
            "a single concentration cannot separate clearance from volume; the estimate of whichever "
            "parameter the sample is uninformative about has simply been pulled back to the population value"
        )
    trough_only = all(time > 0.7 * args.interval for _, time in args.level)
    if trough_only and len(args.level) > 1:
        report.note(
            "all levels are late in the interval, so volume is weakly identified. A peak (1-2 h after "
            "the end of the infusion) plus a trough constrains both parameters."
        )
    if not result["converged"]:
        report.finding("the MAP optimiser did not converge; treat the individual estimates as unreliable")

    if model.target:
        report.note(f"target: {model.target}")
    report.note(f"population model provenance: {model.reference}")
    report.note(
        "This is a modelling aid, not a dosing decision. Any change to a patient's regimen is the "
        "responsibility of the treating clinician and depends on the clinical picture, the assay, the "
        "organism, and local protocol."
    )
    return report.emit(args.format)


if __name__ == "__main__":
    raise SystemExit(main_wrapper(run))

````
