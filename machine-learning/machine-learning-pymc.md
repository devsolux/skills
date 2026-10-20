---
name: machine-learning-pymc
description: "Builds and checks Bayesian models with PyMC, including hierarchical models, NUTS MCMC, variational inference, mutable-data predictions, posterior predictive checks, diagnostics, and PSIS-LOO model comparison. Use for probabilistic modeling and uncertainty inference in PyMC."
relations: "data-science-statistical-analysis, data-science-statsmodels, research-experimental-design, research-statistical-power"
metadata:
  category: "machine-learning"
  display-name: "PyMC Bayesian Modeling"
  source-file: "machine-learning/machine-learning-pymc.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Builds and checks Bayesian models with PyMC, including hierarchical models, NUTS MCMC, variational inference, mutable-data predictions, posterior predictive checks, diagnostics, and PSIS-LOO model comparison."
---

# PyMC Bayesian Modeling

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize machine-learning-pymc --output /tmp/machine-learning-pymc-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Version and scope

Targets **PyMC 6.3.2**, **PyTensor 3.3.2**, and **ArviZ 1.3.0**. These are
local Python APIs, with no service endpoint, credentials, or remote inference
required. The native tests use the PyMC NUTS sampler on small synthetic models.
Optional nutpie/JAX samplers, SMC, and production-scale convergence are not
validated by those tests. Record the complete resolved environment, backend,
seeds, preprocessing, and data provenance for a scientific run.

Local macOS validation used `PYTENSOR_FLAGS="cxx="` after the C linker failed
with `library 'd64' not found`; this disables PyTensor C compilation for that
process. The Python library workflows passed under that setting; it does not
establish that the C backend works on this host.

ArviZ 1 splits into base/stats/plots packages, re-exported by `import arviz as az`.
PyMC returns an xarray `DataTree` despite the legacy `return_inferencedata` option
name. `az.summary(..., round_to="none")` returns numerical columns; the default
formats for display. Use `az.plot_ppc_dist`, `az.plot_dist`, and
`az.plot_trace_dist`; save their returned `PlotCollection`, not a separate pyplot
figure. `az.hdi(..., prob=.95)` uses `prob`, with bounds along `ci_bound`.

## Workflow

1. Define the estimand and predictive unit: another measurement, a new patient or
   group, or a future time block. Preserve units, missingness assumptions and
   grouping. Fit any scaling only on training data; reject constant columns.
2. Build a generative model with scientifically calibrated priors and named
   dimensions. Check likelihood support, finite initial log probability,
   design rank, confounding and symmetries before sampling.
3. Run a **prior predictive check** and inspect domain-relevant summaries before
   fitting. A broad prior is not automatically noninformative or plausible.
4. Fit several independent chains with explicit seeds. For reproducible backend
   selection use `nuts_sampler="pymc"`; the automatic choice can prefer installed
   nutpie. `nuts={...}` replaces deprecated `nuts_sampler_kwargs`.
5. Inspect rank R-hat, bulk/tail ESS, estimand-specific MCSE, divergences, energy
   BFMI and sampler-specific tree depth. Fix geometry and initialization before
   simply increasing draws. A clean screen does **not** prove convergence.
6. Generate posterior predictive replicates and inspect residual structure,
   tails, zeros, group effects and time dependence relevant to the question.
   In-sample agreement is not external validation or parameter identifiability.
7. Compare prior sensitivity and parameter recovery on synthetic data. Weakly
   informed scales, correlated parameters, separated logistic data, or mixture
   label switching can survive good MCMC diagnostics. A proper prior may make a
   posterior finite without the likelihood identifying its parameters.
8. Predict using the correct training transform and uncertainty levels. Keep
   `predictions` separate from in-sample `posterior_predictive`. Restore model
   data before recomputing training likelihoods.

See [standard_workflow.md](#resource-18bce5582540246a) for a complete
bounded API smoke example, [workflows.md](#resource-87638ec0985efc91) for missing
values, scaling, predictive scoring and serialization, and
[model_patterns.md](#resource-3fe3b7fcba702615) for model structures.

## Runnable templates

From the skill directory, run the synthetic linear or hierarchical template:

```bash
uv run --isolated --with "pymc==6.3.2" --with "arviz==1.3.0" --with "pytensor==3.3.2" --with matplotlib --with pandas --with h5netcdf --with h5py python assets/linear_regression_template.py --draws 80 --tune 80 --chains 2 --output-dir linear_smoke
uv run --isolated --with "pymc==6.3.2" --with "arviz==1.3.0" --with "pytensor==3.3.2" --with matplotlib --with pandas --with h5netcdf --with h5py python assets/hierarchical_model_template.py --draws 80 --tune 80 --chains 2 --output-dir hierarchical_smoke
```

These short commands intentionally test execution and artifacts; they are not
adequate evidence of converged scientific estimates. For a real analysis,
inspect priors before fitting and budget chains/draws around diagnostics and
required MCSE. The templates default to four chains and longer runs, but those
counts are not acceptance criteria by themselves.

The hierarchical template predicts an unseen group by drawing group effects
from every hyperposterior draw, sharing each group effect across that group's
new rows, then adding observation noise. Using only population means omits
between-group uncertainty. Centered, non-centered, and partial parameterizations
can each be appropriate; non-centering is not universally superior.

## Diagnostic and comparison helpers

Import the modules from this skill's `scripts/` directory (add that directory to
`sys.path` when working elsewhere). Example fragments below assume fitted data:

```python
from scripts.model_diagnostics import check_diagnostics, create_diagnostic_report
result = check_diagnostics(idata, var_names=["alpha", "beta", "sigma"])
create_diagnostic_report(idata, var_names=["alpha", "beta", "sigma"], output_dir="diagnostics")
```

`check_diagnostics` flags nonfinite statistics and insufficient chains. It reports
missing HMC statistics as unavailable rather than claiming zero divergences.
It uses recorded `reached_max_treedepth`, or an explicit `max_treedepth` matching
the actual sampler; never infer the configured limit from the maximum observed
value. The default ESS floor of 400 is pooled across chains, a screening floor,
not a universal precision target. BFMI below 0.3 is a warning heuristic.

```python
from scripts.model_comparison import compare_models, check_loo_reliability, model_averaging
models = {"linear": idata_linear, "robust": idata_robust}
check_loo_reliability(models, var_name="y_obs")
comparison = compare_models(models, var_name="y_obs")
mixture_draws, weights = model_averaging(models, var_name="y_obs", random_seed=42)
```

Compute pointwise log likelihood while the model contains the training data:
`pm.compute_log_likelihood(idata, model=model)`. Passing `log_likelihood`
through `idata_kwargs` still works in 6.3.2 but now emits a deprecation warning. ArviZ 1 `az.compare` ranks
PSIS-LOO ELPD and has no `ic=` argument. The helper retains `ic="loo"` as an
explicit compatibility option. WAIC is separate and is not a remedy for failed
PSIS diagnostics. Use each LOO result's `good_k` threshold, refit influential
holdouts or choose structured cross-validation when needed.

Comparisons require identical outcomes, ordering, scale, likelihood measure and
predictive unit. A higher ELPD is preferable for that target; inspect paired score
uncertainty and diagnostics before ranking. Stacking weights are predictive
combination weights, **not posterior model probabilities**.

**Version 2 behavior change:** `model_averaging` now samples a predictive mixture
with shape `(sample, *prediction_dimensions)`, preserving both within-model and
between-model variation. It returns weights in input model order and rejects
missing/misaligned predictions or invalid weights. Pointwise averages of paired
posterior draws are not draws from a mixture. Use an explicit `group="predictions"`
for new data; the default is `posterior_predictive`.

## Distribution and inference choices

- Continuous outcomes: Normal or Student-t with scale calibrated to units.
- Counts: Poisson for equidispersion, NegativeBinomial for overdispersion; audit
  the zero-generating mechanism before adding a hurdle or zero-inflation term.
- Binary outcomes: Bernoulli with `logit_p`; priors must remain plausible on the
  probability scale, especially under separation.
- Positive scales: HalfNormal, Exponential or Gamma with domain-specific scales.
- Covariance: `LKJCholeskyCov`; ordinary `dims` labels do not align PyTensor math.
- VI: `pm.fit` provides approximations that can miss modes and underestimate
  uncertainty. Finite ELBO and good ESS on approximation draws do not establish
  posterior accuracy. Compare against MCMC on a feasible representative model.

See [distributions.md](#resource-62864a0eb4044833) for parameter conventions and
[sampling_inference.md](#resource-69c478d0adaab032) for NUTS, discrete
sampling, variational inference, prediction semantics and limitations.

## Primary sources

Reviewed 2026-10-01: [PyMC sampling](https://www.pymc.io/projects/docs/en/stable/api/generated/pymc.sample.html),
[data containers](https://www.pymc.io/projects/docs/en/stable/api/generated/pymc.Data.html),
[forward sampling source](https://www.pymc.io/projects/docs/en/stable/_modules/pymc/sampling/forward.html),
[ArviZ LOO](https://python.arviz.org/projects/stats/en/stable/api/generated/arviz_stats.loo.html),
[comparison](https://python.arviz.org/projects/stats/en/stable/api/generated/arviz_stats.compare.html),
[predictive plots](https://python.arviz.org/projects/plots/en/stable/api/generated/arviz_plots.plot_ppc_dist.html).


## Runtime notes

### Environment and dependencies

Requires Python 3.12+ with PyMC 6.3.2, PyTensor 3.3.2 and ArviZ 1.3-compatible dependencies; NumPy, pandas, Matplotlib, h5netcdf and h5py for bundled helpers/artifacts. Network access for installation only. Optional nutpie, NumPyro and BlackJAX samplers need separate dependencies.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/hierarchical_model_template.py`](#resource-7bb7a01ff8aa5760)
- [`assets/linear_regression_template.py`](#resource-46a783fd7ca106e5)
- [`references/distributions.md`](#resource-62864a0eb4044833)
- [`references/model_patterns.md`](#resource-3fe3b7fcba702615)
- [`references/sampling_inference.md`](#resource-69c478d0adaab032)
- [`references/standard_workflow.md`](#resource-18bce5582540246a)
- [`references/workflows.md`](#resource-87638ec0985efc91)
- [`scripts/model_comparison.py`](#resource-b155ce0644f0e2de)
- [`scripts/model_diagnostics.py`](#resource-f2170873aa968dad)

<a id="resource-7bb7a01ff8aa5760"></a>

### `assets/hierarchical_model_template.py`

<!-- embedded-resource: {"path":"assets/hierarchical_model_template.py","encoding":"utf-8","bytes":5794,"sha256":"62c482d984830329cf8b6a112e37ef3189a05e243777670a800ca7136067d4fe"} -->
````python
"""Synthetic hierarchical regression with existing- and new-group predictions.

Targets PyMC 6.3.2 / ArviZ 1.3. This model assumes independent group intercept
and slope effects. For correlated effects use an LKJ Cholesky model instead.
Short runs exercise APIs, not scientific validation.
"""

import argparse
from pathlib import Path

import arviz as az
import matplotlib.pyplot as plt
import numpy as np
import pymc as pm


def build_model(x, groups, y, group_names):
    with pm.Model(coords={'groups': group_names, 'obs': np.arange(len(y))}) as model:
        x_data = pm.Data('X_data', x, dims='obs')
        groups_data = pm.Data('groups_data', groups, dims='obs')
        mu_alpha = pm.Normal('mu_alpha', mu=0, sigma=5)
        sigma_alpha = pm.HalfNormal('sigma_alpha', sigma=2)
        mu_beta = pm.Normal('mu_beta', mu=0, sigma=2)
        sigma_beta = pm.HalfNormal('sigma_beta', sigma=1)
        alpha_offset = pm.Normal('alpha_offset', 0, 1, dims='groups')
        beta_offset = pm.Normal('beta_offset', 0, 1, dims='groups')
        alpha = pm.Deterministic('alpha', mu_alpha + sigma_alpha * alpha_offset, dims='groups')
        beta = pm.Deterministic('beta', mu_beta + sigma_beta * beta_offset, dims='groups')
        sigma = pm.HalfNormal('sigma', 1)
        mu = alpha[groups_data] + beta[groups_data] * x_data
        pm.Normal('y_obs', mu, sigma=sigma, observed=y, shape=x_data.shape[0], dims='obs')
    return model


def predict_new_group(idata, x_new, random_seed=42):
    """Predict several observations sharing ONE previously unseen group.

    Draw new group effects once per posterior draw and reuse across x_new;
    add independent residual noise per observation. Returns (mean, outcome)
    arrays with shape (chain, draw, new_observation).
    """
    x_new = np.asarray(x_new, dtype=float)
    if x_new.ndim != 1 or not np.isfinite(x_new).all():
        raise ValueError("x_new must be a finite vector")
    rng = np.random.default_rng(random_seed)
    posterior = idata.posterior
    mu_a, mu_b = posterior['mu_alpha'].values, posterior['mu_beta'].values
    alpha_new = mu_a + posterior['sigma_alpha'].values * rng.normal(size=mu_a.shape)
    beta_new = mu_b + posterior['sigma_beta'].values * rng.normal(size=mu_b.shape)
    mean = alpha_new[..., None] + beta_new[..., None] * x_new
    outcome = mean + posterior['sigma'].values[..., None] * rng.normal(size=mean.shape)
    return mean, outcome


def run(draws=1000, tune=1000, chains=4, output_dir='hierarchical_results'):
    rng = np.random.default_rng(42)
    n_groups, n_per_group = 6, 12
    group_names = [f'group_{i}' for i in range(n_groups)]
    groups = np.repeat(np.arange(n_groups), n_per_group)
    x = rng.normal(size=len(groups))
    alpha = rng.normal(1, .6, n_groups)
    beta = rng.normal(1.5, .3, n_groups)
    y = alpha[groups] + beta[groups] * x + rng.normal(0, .5, len(x))
    model = build_model(x, groups, y, group_names)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    def save(collection, name):
        collection.savefig(output / name, dpi=150, bbox_inches='tight')
        plt.close(collection.viz['figure'].item())

    with model:
        prior = pm.sample_prior_predictive(draws=100, random_seed=40)
    save(az.plot_ppc_dist(prior, group='prior_predictive', num_samples=30), 'prior_predictive.png')
    # Inspect prior implications before fitting real data.
    with model:
        idata = pm.sample(draws=draws, tune=tune, chains=chains, cores=1,
                          nuts_sampler='pymc', target_accept=.95, random_seed=42,
                          progressbar=False)
        pm.compute_log_likelihood(idata, progressbar=False)
        pm.sample_posterior_predictive(idata, extend_inferencedata=True,
                                      random_seed=43, progressbar=False)
    variables = ['mu_alpha', 'sigma_alpha', 'mu_beta', 'sigma_beta', 'sigma']
    summary = az.summary(idata, var_names=variables + ['alpha', 'beta'],
                         round_to='none', ci_kind='hdi', ci_prob=.95)
    print(summary)
    print('[INFO] Inspect diagnostics and prior sensitivity; six groups weakly constrain group scales.')
    save(az.plot_trace_dist(idata, var_names=variables), 'trace.png')
    save(az.plot_ppc_dist(idata, num_samples=30), 'posterior_predictive.png')
    save(az.plot_forest(idata, var_names=['alpha', 'beta'], combined=True,
                        ci_kind='hdi', ci_probs=[.5, .95]), 'group_parameters.png')
    new_x, new_groups = np.array([-1., 0., 1.]), np.array([0, 2, 4])
    with model:
        pm.set_data({'X_data': new_x, 'groups_data': new_groups}, coords={'obs': np.arange(3)})
        predictions = pm.sample_posterior_predictive(idata, predictions=True,
                                                   random_seed=44, progressbar=False)
        pm.set_data({'X_data': x, 'groups_data': groups}, coords={'obs': np.arange(len(y))})
    interval = az.hdi(predictions.predictions['y_obs'], prob=.95)
    interval.to_dataframe(name='prediction_interval').to_csv(output / 'existing_group_intervals.csv')
    new_mean, new_outcome = predict_new_group(idata, new_x)
    np.savez(output / 'new_group_predictions.npz', x=new_x, mean=new_mean, outcome=new_outcome)
    idata.to_netcdf(output / 'posterior.nc')
    predictions.to_netcdf(output / 'predictions.nc')
    summary.to_csv(output / 'summary.csv')
    return idata, predictions, model


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draws', type=int, default=1000)
    parser.add_argument('--tune', type=int, default=1000)
    parser.add_argument('--chains', type=int, default=4)
    parser.add_argument('--output-dir', default='hierarchical_results')
    run(**vars(parser.parse_args()))

````

<a id="resource-46a783fd7ca106e5"></a>

### `assets/linear_regression_template.py`

<!-- embedded-resource: {"path":"assets/linear_regression_template.py","encoding":"utf-8","bytes":4740,"sha256":"0461fe20e6c5b51f811572f4a71ca9c87b2ea04d50f165788da7ab6eaa565794"} -->
````python
"""Runnable synthetic PyMC 6.3.2 / ArviZ 1.3 linear regression template.

Replace the synthetic data with your measurements, preserve training scaling,
and choose priors in outcome units. Short runs only exercise the workflow.
"""

import argparse
from pathlib import Path

import arviz as az
import matplotlib.pyplot as plt
import numpy as np
import pymc as pm


def standardize_predictors(x):
    """Fit a scaling transform to finite, nonconstant training columns."""
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or not np.isfinite(x).all():
        raise ValueError("Predictors must be a finite 2D array")
    mean, scale = x.mean(axis=0), x.std(axis=0)
    if (scale == 0).any():
        raise ValueError("Remove constant columns before standardizing")
    return (x - mean) / scale, mean, scale


def build_model(x_scaled, y, predictor_names):
    coords = {'predictors': predictor_names, 'obs_id': np.arange(len(y))}
    with pm.Model(coords=coords) as model:
        x_data = pm.Data('X_scaled', x_scaled, dims=('obs_id', 'predictors'))
        alpha = pm.Normal('alpha', mu=0, sigma=1)
        beta = pm.Normal('beta', mu=0, sigma=1, dims='predictors')
        sigma = pm.HalfNormal('sigma', sigma=1)
        mu = pm.Deterministic('mu', alpha + pm.math.dot(x_data, beta), dims='obs_id')
        pm.Normal('y_obs', mu=mu, sigma=sigma, observed=y,
                  shape=x_data.shape[0], dims='obs_id')
    return model


def run(draws=1000, tune=1000, chains=4, output_dir='linear_results'):
    rng = np.random.default_rng(42)
    x = rng.normal(size=(60, 3))
    y = 0.5 + x @ np.array([1.5, -0.8, 2.1]) + rng.normal(0, 0.5, len(x))
    x_scaled, x_mean, x_scale = standardize_predictors(x)
    names = ['predictor1', 'predictor2', 'predictor3']
    model = build_model(x_scaled, y, names)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    def save(collection, name):
        collection.savefig(output / name, dpi=150, bbox_inches='tight')
        plt.close(collection.viz['figure'].item())

    with model:
        prior = pm.sample_prior_predictive(draws=100, random_seed=41)
    save(az.plot_ppc_dist(prior, group='prior_predictive', num_samples=30), 'prior_predictive.png')
    # Inspect the prior predictive plot before fitting real data.
    with model:
        idata = pm.sample(draws=draws, tune=tune, chains=chains, cores=1,
                          nuts_sampler='pymc', target_accept=0.9, random_seed=42,
                          progressbar=False)
        pm.compute_log_likelihood(idata, progressbar=False)
        pm.sample_posterior_predictive(idata, extend_inferencedata=True,
                                      random_seed=43, progressbar=False)
    summary = az.summary(idata, var_names=['alpha', 'beta', 'sigma'], round_to='none',
                         ci_kind='hdi', ci_prob=0.95)
    print(summary)
    print('[INFO] Check R-hat, bulk/tail ESS, MCSE, divergences and BFMI before interpretation.')
    save(az.plot_trace_dist(idata, var_names=['alpha', 'beta', 'sigma']), 'trace.png')
    save(az.plot_ppc_dist(idata, num_samples=30), 'posterior_predictive.png')
    save(az.plot_dist(idata, var_names=['alpha', 'beta', 'sigma'], ci_kind='hdi', ci_prob=.95), 'posterior.png')
    save(az.plot_forest(idata, var_names=['beta'], combined=True, ci_kind='hdi', ci_probs=[.5, .95]), 'coefficients.png')

    x_new = rng.normal(size=(5, 3))
    with model:
        pm.set_data({'X_scaled': (x_new - x_mean) / x_scale},
                    coords={'obs_id': np.arange(len(x_new))})
        predictions = pm.sample_posterior_predictive(
            idata, var_names=['mu', 'y_obs'], predictions=True, random_seed=44,
            progressbar=False)
        # Restore the fitting state before any further training log-likelihood work.
        pm.set_data({'X_scaled': x_scaled}, coords={'obs_id': np.arange(len(y))})
    # mu is conditional mean uncertainty; y_obs includes observation noise.
    interval = az.hdi(predictions.predictions['y_obs'], prob=.95)
    interval.to_dataframe(name='prediction_interval').to_csv(output / 'prediction_intervals.csv')
    idata.to_netcdf(output / 'posterior.nc')
    predictions.to_netcdf(output / 'predictions.nc')
    summary.to_csv(output / 'summary.csv')
    np.savez(output / 'training_scaling.npz', mean=x_mean, scale=x_scale)
    return idata, predictions, model


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draws', type=int, default=1000)
    parser.add_argument('--tune', type=int, default=1000)
    parser.add_argument('--chains', type=int, default=4)
    parser.add_argument('--output-dir', default='linear_results')
    run(**vars(parser.parse_args()))

````

<a id="resource-62864a0eb4044833"></a>

### `references/distributions.md`

<!-- embedded-resource: {"path":"references/distributions.md","encoding":"utf-8","bytes":14893,"sha256":"8c65dfa852e63b132cd7d9690b59ebddd1480b6965d355939d9c4e0816db3386"} -->
````markdown
# PyMC Distributions Reference

Targets PyMC 6.3.2, reviewed 2026-10-01. This reference provides a selected catalog of probability distributions available in PyMC, organized by category. Use this to select appropriate distributions for priors and likelihoods when building Bayesian models.

## Continuous Distributions

Continuous distributions define probability densities over real-valued domains.

### Common Continuous Distributions

**`pm.Normal(name, mu, sigma)`**
- Normal (Gaussian) distribution
- Parameters: `mu` (mean), `sigma` (standard deviation)
- Support: (-∞, ∞)
- Common uses: Default prior for unbounded parameters, likelihood for continuous data with additive noise

**`pm.HalfNormal(name, sigma)`**
- Half-normal distribution (positive half of normal)
- Parameters: `sigma` (underlying Normal scale; not the half-normal standard deviation)
- Support: [0, ∞)
- Common uses: Prior for scale/standard deviation parameters

**`pm.Uniform(name, lower, upper)`**
- Uniform distribution
- Parameters: `lower`, `upper` (bounds)
- Support: [lower, upper]
- Common uses: Weakly informative prior when parameter must be bounded

**`pm.Beta(name, alpha, beta)`**
- Beta distribution
- Parameters: `alpha`, `beta` (shape parameters)
- Support: [0, 1]
- Common uses: Prior for probabilities and proportions

**`pm.Gamma(name, alpha, beta)`**
- Gamma distribution
- Parameters: `alpha` (shape), `beta` (rate)
- Support: (0, ∞)
- Common uses: Prior for positive parameters, rate parameters

**`pm.Exponential(name, lam)`**
- Exponential distribution
- Parameters: `lam` (rate parameter)
- Support: [0, ∞)
- Common uses: Prior for scale parameters, waiting times

**`pm.LogNormal(name, mu, sigma)`**
- Log-normal distribution
- Parameters: `mu`, `sigma` (parameters of underlying normal)
- Support: (0, ∞)
- Common uses: Prior for positive parameters with multiplicative effects

**`pm.StudentT(name, nu=nu, mu=mu, sigma=sigma)`**
- Student's t-distribution
- Parameters: `nu` (degrees of freedom), `mu` (location), `sigma` (scale)
- Support: (-∞, ∞)
- Common uses: Robust alternative to normal for outlier-resistant models

**`pm.Cauchy(name, alpha, beta)`**
- Cauchy distribution
- Parameters: `alpha` (location), `beta` (scale)
- Support: (-∞, ∞)
- Common uses: Heavy-tailed alternative to normal

**`pm.HalfStudentT(name, nu, sigma)`**
- Positive half-Student-t distribution
- Common uses: Heavy-tailed prior for scale parameters

### Specialized Continuous Distributions

**`pm.Laplace(name, mu, b)`** - Laplace (double exponential) distribution

**`pm.AsymmetricLaplace(name, kappa, mu, b)`** - Asymmetric Laplace distribution

**`pm.InverseGamma(name, alpha, beta)`** - Inverse gamma distribution

**`pm.Weibull(name, alpha, beta)`** - Weibull distribution for reliability analysis

**`pm.Logistic(name, mu, s)`** - Logistic distribution

**`pm.LogitNormal(name, mu, sigma)`** - Logit-normal distribution for (0,1) support

**`pm.Pareto(name, alpha, m)`** - Pareto distribution for power-law phenomena

**`pm.ChiSquared(name, nu)`** - Chi-squared distribution

**`pm.ExGaussian(name, mu=mu, sigma=sigma, nu=nu)`** - Exponentially modified Gaussian

**`pm.VonMises(name, mu, kappa)`** - Von Mises (circular normal) distribution

**`pm.SkewNormal(name, mu=mu, sigma=sigma, alpha=alpha)`** - Skew-normal distribution

**`pm.Triangular(name, lower=lower, c=c, upper=upper)`** - Triangular distribution

**`pm.Gumbel(name, mu, beta)`** - Gumbel distribution for extreme values

**`pm.PolyaGamma(name, h, z)`** - Polya-gamma distribution for data augmentation patterns

**`pm.Rice(name, nu, sigma)`** - Rice (Rician) distribution

**`pm.Moyal(name, mu, sigma)`** - Moyal distribution

**`pm.Kumaraswamy(name, a, b)`** - Kumaraswamy distribution (Beta alternative)

**`pm.Wald(name, mu, lam)`** - Wald / inverse Gaussian distribution

**`pm.Interpolated(name, x_points, pdf_points)`** - Custom distribution from interpolation

## Discrete Distributions

Discrete distributions define probabilities over integer-valued domains.

### Common Discrete Distributions

**`pm.Bernoulli(name, p)`**
- Bernoulli distribution (binary outcome)
- Parameters: `p` (success probability)
- Support: {0, 1}
- Common uses: Binary classification, coin flips

**`pm.Binomial(name, n, p)`**
- Binomial distribution
- Parameters: `n` (number of trials), `p` (success probability)
- Support: {0, 1, ..., n}
- Common uses: Number of successes in fixed trials

**`pm.Poisson(name, mu)`**
- Poisson distribution
- Parameters: `mu` (rate parameter)
- Support: {0, 1, 2, ...}
- Common uses: Count data, rates, occurrences

**`pm.Categorical(name, p)`**
- Categorical distribution
- Parameters: `p` (probability vector)
- Support: {0, 1, ..., K-1}
- Common uses: Multi-class classification

**`pm.DiscreteUniform(name, lower, upper)`**
- Discrete uniform distribution
- Parameters: `lower`, `upper` (bounds)
- Support: {lower, ..., upper}
- Common uses: Uniform prior over finite integers

**`pm.NegativeBinomial(name, mu, alpha)`**
- Negative binomial distribution
- Parameters: `mu` (mean), `alpha` (dispersion)
- Support: {0, 1, 2, ...}
- Common uses: Overdispersed count data

**`pm.Geometric(name, p)`**
- Geometric distribution
- Parameters: `p` (success probability)
- Support: {1, 2, 3, ...}
- Common uses: Trial count through the first success (includes that success)

### Specialized Discrete Distributions

**`pm.BetaBinomial(name, alpha, beta, n)`** - Beta-binomial (overdispersed binomial)

**`pm.HyperGeometric(name, N, k, n)`** - Hypergeometric distribution

**`pm.DiscreteWeibull(name, q, beta)`** - Discrete Weibull distribution

**`pm.OrderedLogistic(name, eta, cutpoints)`** - Ordered logistic for ordinal data

**`pm.OrderedProbit(name, eta, cutpoints)`** - Ordered probit for ordinal data

## Multivariate Distributions

Multivariate distributions define joint probability distributions over vector-valued random variables.

### Common Multivariate Distributions

**`pm.MvNormal(name, mu, cov)`**
- Multivariate normal distribution
- Parameters: `mu` (mean vector), `cov` (covariance matrix)
- Common uses: Correlated continuous variables, Gaussian processes

**`pm.Dirichlet(name, a)`**
- Dirichlet distribution
- Parameters: `a` (concentration parameters)
- Support: Simplex (sums to 1)
- Common uses: Prior for probability vectors, topic modeling

**`pm.Multinomial(name, n, p)`**
- Multinomial distribution
- Parameters: `n` (number of trials), `p` (probability vector)
- Common uses: Count data across multiple categories

**`pm.DirichletMultinomial(name, n, a)`**
- Dirichlet-multinomial distribution
- Common uses: Overdispersed categorical counts

**`pm.MvStudentT(name, nu=nu, mu=mu, scale=scale)`**
- Multivariate Student's t-distribution
- Parameters: `nu` (degrees of freedom), `mu` (location), `scale` (scale matrix; covariance is nu/(nu-2) times this matrix for nu > 2)
- Common uses: Robust multivariate modeling

### Specialized Multivariate Distributions

**`pm.LKJCorr(name, n, eta)`** - LKJ correlation matrix prior (for correlation matrices)

**`pm.LKJCholeskyCov(name, n=n, eta=eta, sd_dist=sd_dist)`** - LKJ prior with Cholesky decomposition

**`pm.OrderedMultinomial(name, eta, cutpoints, n)`** - Ordered multinomial outcomes

**`pm.StickBreakingWeights(name, alpha, K)`** - Stick-breaking weights for mixture models

**`pm.ZeroSumNormal(name, sigma)`** - Normal prior constrained to sum to zero

**`pm.Wishart(name, nu, V)`** - Wishart distribution (for covariance matrices; prefer LKJ-based priors for most covariance models)

There is no public `pm.InverseWishart` in PyMC 6.3.2. Prefer an explicit
scientifically justified covariance model, usually LKJ with marginal scales.

**`pm.WishartBartlett(name, S, nu)`** - Wishart with Bartlett decomposition

**`pm.MatrixNormal(name, mu=mu, rowcov=rowcov, colcov=colcov)`** - Matrix normal distribution

**`pm.KroneckerNormal(name, mu=mu, covs=covs, sigma=sigma)`** - Kronecker-structured normal

**`pm.CAR(name, mu, W, alpha, tau)`** - Conditional autoregressive (spatial)

**`pm.ICAR(name, W, sigma)`** - Intrinsic conditional autoregressive (spatial)

## Mixture Distributions

Mixture distributions combine multiple component distributions.

**`pm.Mixture(name, w, comp_dists)`**
- General mixture distribution
- Parameters: `w` (weights), `comp_dists` (component distributions)
- Common uses: Clustering, multi-modal data

**`pm.NormalMixture(name, w, mu, sigma)`**
- Mixture of normal distributions
- Common uses: Mixture of Gaussians clustering

### Zero-Inflated and Hurdle Models

**`pm.ZeroInflatedPoisson(name, psi, mu)`** - Excess zeros in count data

**`pm.ZeroInflatedBinomial(name, psi, n, p)`** - Zero-inflated binomial

**`pm.ZeroInflatedNegativeBinomial(name, psi, mu, alpha)`** - Zero-inflated negative binomial

**`pm.HurdlePoisson(name, psi, mu)`** - Hurdle Poisson (two-part model)

**`pm.HurdleNegativeBinomial(name, psi, mu, alpha)`** - Hurdle negative binomial for overdispersed counts with structural zeros

**`pm.HurdleGamma(name, psi, alpha, beta)`** - Hurdle gamma

**`pm.HurdleLogNormal(name, psi, mu, sigma)`** - Hurdle log-normal

## Time Series Distributions

Distributions designed for temporal data and sequential modeling.

**`pm.AR(name, rho=rho, sigma=sigma, init_dist=init_dist)`**
- Autoregressive process
- Parameters: `rho` (AR coefficients), `sigma` (innovation std), `init_dist` (initial distribution)
- Common uses: Time series modeling, sequential data

**`pm.GaussianRandomWalk(name, mu=mu, sigma=sigma, init_dist=init_dist)`**
- Gaussian random walk
- Parameters: `mu` (drift), `sigma` (step size), `init_dist` (initial value)
- Common uses: Cumulative processes, random walk priors

**`pm.MvGaussianRandomWalk(name, mu=mu, cov=cov, init_dist=init_dist)`**
- Multivariate Gaussian random walk

**`pm.MvStudentTRandomWalk(name, nu=nu, mu=mu, scale=scale, init_dist=init_dist)`**
- Heavy-tailed multivariate random walk

**`pm.GARCH11(name, omega=omega, alpha_1=alpha_1, beta_1=beta_1, initial_vol=initial_vol)`**
- GARCH(1,1) volatility model
- Common uses: Financial time series, volatility modeling

**`pm.EulerMaruyama(name, dt, sde_fn, sde_pars, init_dist=init_dist)`**
- Stochastic differential equation via Euler-Maruyama discretization
- Common uses: Continuous-time processes

## Special Distributions

**`pm.Deterministic(name, var)`**
- Deterministic transformation (not a random variable)
- Use for computed quantities derived from other variables

**`pm.Potential(name, logp)`**
- Add arbitrary log-probability contribution; ignored by prior/posterior forward
  sampling, so a Potential alone does not define a generative likelihood
- Use for custom likelihood components or constraints

**`pm.Flat(name)`**
- Improper flat prior (constant density); cannot draw prior predictive samples
- Use sparingly; can cause sampling issues

**`pm.HalfFlat(name)`**
- Improper flat prior on positive reals; cannot draw prior predictive samples
- Use sparingly; can cause sampling issues

## Distribution Modifiers

**`pm.Truncated(name, dist, lower, upper)`**
- Truncate a supported univariate `.dist()` distribution to specified bounds;
  support and inverse-CDF/rejection-sampling limitations depend on the base distribution

**`pm.Censored(name, dist, lower, upper)`**
- Handle censored observations (observed bounds, not exact values)

**`pm.CustomDist(name, ..., logp, random)`**
- Define custom distributions with user-specified log-probability and random sampling functions

**`pm.Simulator(name, fn, params, ...)`**
- Custom distributions via simulation (for likelihood-free inference)

## Usage Tips

### Choosing Priors

1. **Scale parameters** (σ, τ): Use `HalfNormal`, `HalfCauchy`, `Exponential`, or `Gamma`
2. **Probabilities**: Use `Beta` or `Uniform(0, 1)`
3. **Unbounded parameters**: Use `Normal` or `StudentT` (for robustness)
4. **Positive parameters**: Use `LogNormal`, `Gamma`, or `Exponential`
5. **Correlation/covariance matrices**: Prefer `LKJCholeskyCov` for covariance models; use `LKJCorr` when only correlations are needed
6. **Count data**: Use `Poisson` or `NegativeBinomial` (for overdispersion)

### Shape Broadcasting

PyMC distributions support NumPy-style broadcasting. Use the `shape` parameter to create vectors or arrays of random variables:

```python
# Vector of 5 independent normals
beta = pm.Normal('beta', mu=0, sigma=1, shape=5)

# 3x4 matrix of independent gammas
tau = pm.Gamma('tau', alpha=2, beta=1, shape=(3, 4))
```

### Using dims for Named Dimensions

Instead of shape, use `dims` for more readable models:

```python
with pm.Model(coords={'predictors': ['age', 'income', 'education']}) as model:
    beta = pm.Normal('beta', mu=0, sigma=1, dims='predictors')
```

## Parameterization and scientific caveats

- Entries list important parameters, not exhaustive positional signatures. Prefer
  keywords: several distributions have keyword-only parameters. Catalog names and
  constructor signatures were checked against released source; specialized
  distributions were not all fit or sampled in this review.
- NegativeBinomial has variance `mu + mu**2 / alpha`. InverseGamma `beta` is a
  scale, while Gamma `beta` is a rate. PolyaGamma needs the optional `polyagamma`
  package for relevant numerical operations.
- In zero-inflated models `psi` is the weight on the ordinary count component,
  not the probability of a structural zero. In hurdle models it is the weight
  on the positive component. HurdleGamma/HurdleLogNormal are intended as observed
  likelihoods or forward-sampled RVs; ordinary MCMC does not correctly sample
  their mixed point-mass/continuous latent support.
- `LKJCholeskyCov(..., compute_corr=True)` returns `(chol, corr, stds)` by default.
  `LKJCorr` ordinarily returns packed upper-triangle correlations, not a full
  correlation matrix. `eta=1` is uniform over correlation matrices, not uniform
  independent marginal correlations for arbitrary dimension.
- `pm.Censored` is not `pm.Truncated`: censoring puts probability mass at recorded
  limits; truncation conditions on being included inside limits. Selection and
  measurement processes decide the correct likelihood.
- A density definition without a `random`/generative implementation can support
  fitting but not meaningful forward simulation. Check `CustomDist` event/batch
  shapes, log-density normalization and gradient behavior independently.
- Ordinary `dims` names annotate arrays; they do not align symbolic arithmetic.
  Multivariate event dimensions and batch dimensions have different meanings.

Sources: [distribution catalog](https://www.pymc.io/projects/docs/en/stable/api/distributions.html),
[released distribution source](https://github.com/pymc-devs/pymc/tree/v6.3.2/pymc/distributions),
[forward sampling source](https://www.pymc.io/projects/docs/en/stable/_modules/pymc/sampling/forward.html).

````

<a id="resource-3fe3b7fcba702615"></a>

### `references/model_patterns.md`

<!-- embedded-resource: {"path":"references/model_patterns.md","encoding":"utf-8","bytes":4627,"sha256":"7a6e83919e7e0d0985ff0df3e51e8c4c7810f48b80a0956288efaa0cf973783a"} -->
````markdown
# Common Model Patterns and Comparison

Reusable model structures (hierarchical, regression variants, mixtures, time series) and
then predictive model comparison. Targets PyMC 6.3.2 / ArviZ 1.3.0.
Fragments below are illustrative and require the named data/dimensions; native
regression and hierarchical template execution is tested separately.

## Common Model Patterns

### Linear Regression

For continuous outcomes with linear relationships:

```python
with pm.Model() as linear_model:
    alpha = pm.Normal('alpha', mu=0, sigma=10)
    beta = pm.Normal('beta', mu=0, sigma=10, shape=n_predictors)
    sigma = pm.HalfNormal('sigma', sigma=1)

    mu = alpha + pm.math.dot(X, beta)
    y = pm.Normal('y', mu=mu, sigma=sigma, observed=y_obs)
```

**Use template:** `assets/linear_regression_template.py`

### Logistic Regression

For binary outcomes:

```python
with pm.Model() as logistic_model:
    alpha = pm.Normal('alpha', mu=0, sigma=10)
    beta = pm.Normal('beta', mu=0, sigma=10, shape=n_predictors)

    logit_p = alpha + pm.math.dot(X, beta)
    y = pm.Bernoulli('y', logit_p=logit_p, observed=y_obs)
```

### Hierarchical Models

For grouped data (non-centering is often helpful for weakly informed group effects):

```python
with pm.Model(coords={'groups': group_names}) as hierarchical_model:
    # Hyperpriors
    mu_alpha = pm.Normal('mu_alpha', mu=0, sigma=10)
    sigma_alpha = pm.HalfNormal('sigma_alpha', sigma=1)

    # Group-level (non-centered)
    alpha_offset = pm.Normal('alpha_offset', mu=0, sigma=1, dims='groups')
    alpha = pm.Deterministic('alpha', mu_alpha + sigma_alpha * alpha_offset, dims='groups')

    # Observation-level
    mu = alpha[group_idx]
    sigma = pm.HalfNormal('sigma', sigma=1)
    y = pm.Normal('y', mu=mu, sigma=sigma, observed=y_obs)
```

**Use template:** `assets/hierarchical_model_template.py`

**Check geometry:** Compare centered/non-centered parameterizations when necessary;
non-centering is not a guarantee against divergences or weak identification.

### Poisson Regression

For count data:

```python
with pm.Model() as poisson_model:
    alpha = pm.Normal('alpha', mu=0, sigma=10)
    beta = pm.Normal('beta', mu=0, sigma=10, shape=n_predictors)

    log_lambda = alpha + pm.math.dot(X, beta)
    y = pm.Poisson('y', mu=pm.math.exp(log_lambda), observed=y_obs)
```

For overdispersed counts, use `NegativeBinomial` instead.

### Time Series

For autoregressive processes:

```python
with pm.Model() as ar_model:
    sigma = pm.HalfNormal('sigma', sigma=1)
    rho = pm.Normal('rho', mu=0, sigma=0.5, shape=ar_order)
    init_dist = pm.Normal.dist(mu=0, sigma=sigma)

    y = pm.AR('y', rho=rho, sigma=sigma, init_dist=init_dist, observed=y_obs)
```

## Model Comparison

### Comparing Models

Use PSIS-LOO for this helper; ArviZ 1 `compare` does not accept a WAIC selector:

```python
from scripts.model_comparison import compare_models, check_loo_reliability

# Fit models with log_likelihood
models = {
    'Model1': idata1,
    'Model2': idata2,
    'Model3': idata3
}

# Compare using LOO
comparison = compare_models(models, ic='loo')

# Check reliability
check_loo_reliability(models)
```

**Interpretation:** ArviZ 1 reports `elpd_diff` relative to the best model;
0 is best, and negative values are lower predictive scores. Interpret paired
score differences with their uncertainty and the scientific predictive target.
Fixed difference thresholds do not establish evidence for a causal mechanism.

**Check Pareto-k values:** Use the threshold reported by the installed ArviZ version and inspect influential observations when the importance-sampling diagnostic fails. Refit problematic leave-one-out cases or use appropriately structured K-fold validation; switching to WAIC is not a repair for unreliable PSIS-LOO. Record the predictive unit (observation, patient/group, or future time block), because holding out rows can answer a different question from predicting new groups or future data.

### Model Averaging

To combine predictive distributions, sample a mixture (weights are not model probabilities):

```python
from scripts.model_comparison import model_averaging

averaged_pred, weights = model_averaging(models, var_name='y_obs', random_seed=42)
```

For AR models, unconstrained independent Normal coefficients do not enforce
stationarity. Define initial conditions and the desired stationary/nonstationary
process explicitly; future-block validation generally differs from leaving out
individual time points. Wide Normal priors on log/logit coefficients can imply
extreme rates/probabilities: inspect their prior predictive implications.

````

<a id="resource-69c478d0adaab032"></a>

### `references/sampling_inference.md`

<!-- embedded-resource: {"path":"references/sampling_inference.md","encoding":"utf-8","bytes":8044,"sha256":"f55cec6f7c3e623a5039ae3893e59e7a1b93e923ad8d961bb5132f285f804212"} -->
````markdown
# PyMC Sampling and Inference

Targets PyMC 6.3.2 / PyTensor 3.3.2 / ArviZ 1.3.0, reviewed 2026-10-01.
Fragments requiring `model` or data variables below are illustrative patterns;
NUTS, ADVI, predictive sampling and the complete workflow have bounded native
smoke tests. Alternative samplers are source-checked, not runtime-validated here.

## Sampling contract

```python
with model:
    idata = pm.sample(draws=1000, tune=1000, chains=4, cores=4,
                      nuts_sampler="pymc", random_seed=42,
                      nuts={"target_accept": .9})
    pm.compute_log_likelihood(idata)
```

- `draws` counts retained samples **per chain**; warmup is additional and discarded
  by default. Choose counts from diagnostics and the estimand's precision target.
- Omitted `cores` is capped at four CPUs; omitted `chains` is at least two and
  otherwise based on cores. Set both explicitly to bound resources.
- `nuts_sampler=None` can select installed nutpie; `"pymc"` forces the native
  implementation. Alternatives are `"nutpie"`, `"numpyro"`, `"blackjax"`; optional
  implementations need compatible dependencies and entirely continuous models.
- `backend` chooses graph execution (`"numba"`, `"c"`, `"jax"`) and is distinct
  from the sampler. Not every model op supports every backend.
- Use `nuts={...}` for sampler-specific settings; `nuts_sampler_kwargs` is
  deprecated. PyMC NUTS tree-depth options are not portable assumptions for
  other implementations.
- `init="auto"` currently chooses `jitter+adapt_diag` for PyMC NUTS. Initialization
  settings do not carry over identically to every alternative sampler.
- A seed supports replay in a fixed environment; it is not cross-version/backend
  bitwise reproducibility. Retain resolved package versions and numerical backend.
- `return_inferencedata=True` returns an xarray `DataTree` in PyMC 6. Some API
  prose still says InferenceData; the released annotations and runtime establish
  the DataTree behavior. `False` requests the legacy MultiTrace route.

## Geometry and diagnostics

Use rank-normalized R-hat near 1 (flag values above 1.01), bulk/tail ESS, and
MCSE for the quantity being reported. ESS in `az.summary` is pooled over chains;
400 is only a screening floor, not assurance that a rare-event probability is
accurate. Multiple modes may remain undiscovered even when chains agree.

Inspect divergences at their parameter locations, posterior correlations, scale
priors and parameterization. Higher `target_accept` can reduce integration error
but cannot identify an unidentifiable model. A lack of divergence flags does not
prove exploration. Energy **overlap**, not separation, is the useful visual
comparison; `az.bfmi` below about 0.3 merits investigation. Check the actual
configured tree-depth limit or recorded `reached_max_treedepth`, not the maximum
observed tree depth.

For weakly informed hierarchical effects, non-centering often helps:

```python
with pm.Model(coords={"group": group_names}) as model:
    population_mean = pm.Normal("population_mean", 0, sigma=2)
    group_scale = pm.HalfNormal("group_scale", sigma=1)
    offset = pm.Normal("offset", 0, sigma=1, dims="group")
    theta = pm.Deterministic("theta", population_mean + group_scale * offset,
                             dims="group")
    pm.Normal("y", theta[group_idx], sigma=1, observed=y)
```

For strongly informed effects, a centered form may be more efficient. Do not
"non-center" an observed likelihood by placing parameter-dependent transformed
data in `observed`; that changes the density and drops the necessary Jacobian.
Non-center latent effects while preserving the observation model.

QR can reduce predictor correlation but changes priors unless transformed
consistently. Use `pytensor.tensor.linalg.solve(R, beta_tilde)` for a symbolic
solve, check full column rank, and record the implied original-coefficient prior.
An independent Normal prior on QR coefficients is not automatically the original
independent Normal prior on regression coefficients.

## Discrete and non-gradient inference

For mixed models PyMC can assign compound samplers; explicitly assigning a
step method is also supported:

```python
with model:
    idata = pm.sample(step=[pm.NUTS(vars=[continuous_parameter]),
                            pm.Metropolis(vars=[discrete_parameter])],
                      draws=1000, tune=1000, chains=4, random_seed=42)
```

Marginalize discrete latent variables when feasible. Binary/categorical Gibbs
methods may be more appropriate than generic Metropolis. Slice sampling handles
some univariate non-gradient targets and adapts its width during tuning; it is
not a no-tuning algorithm. HMC-only diagnostics may be absent for these methods.

`pm.sample_smc` supports Sequential Monte Carlo and can explore difficult modes;
its marginal likelihood requires proper, normalized priors and repeated runs to
assess Monte Carlo stability. It is not automatically a reliable evidence estimate.

## Variational inference

```python
with model:
    approx = pm.fit(n=10000, method="advi", random_seed=42,
                    progressbar=False)
    variational_draws = approx.sample(draws=1000, random_seed=43)
```

`pm.fit` supports `advi`, `fullrank_advi`, `svgd` and `asvgd`. Mean-field ADVI can
miss dependence and underestimate uncertainty. Full-rank approximations capture
Gaussian correlations but need not recover modes or tails. SVGD also has no
guarantee of recovering multimodality. Inspect the optimization history, restart
with multiple seeds and compare important marginals/contrasts with MCMC where
possible. Ordinary chain R-hat and ESS on independently generated VI draws
measure draws from the approximation, not its accuracy relative to the posterior.

For optional PyMC NUTS ADVI initialization use the documented `init="advi+adapt_diag"`
path. Do not casually use `approx.sample(...)[0]`: a `MultiTrace` returns point
objects under a different contract than DataTree, and transformed/free-variable
names and independent initializations matter. Starting from ADVI is not required.

Minibatch VI must pair predictors/outcomes in a shared batch and provide the
correct full-data `total_size` on the likelihood. It changes optimization noise,
not the scientific sampling design; biased batches or group leakage remain biased.

## Forward sampling

`pm.sample_prior_predictive(draws=...)` samples the generative model before fitting.
`pm.sample_posterior_predictive(idata, predictions=False)` creates replicated
outcomes; `predictions=True` stores new-data results in a separate group.

PyMC 6 forward sampling distinguishes **returned** variables (`var_names`) from
explicitly **resampled** variables (`sample_vars`). Trace variables are matched by
name and compatible shape/coordinates. Changed-data deterministics are recomputed;
review volatile-variable warnings for random variables. Use `freeze_vars` only
when conditioning on the original posterior variable is intended. A `Potential`
only contributes to log probability: forward samples ignore it, so custom
likelihoods need a compatible generative/random path for meaningful PPCs.

## MAP

`pm.find_MAP()` finds a local mode, not posterior uncertainty or evidence. Official
PyMC guidance advises against using it to initialize NUTS; use `pm.sample`'s
initialization. MAP is parameterization-dependent and can be misleading in
hierarchical models or near boundaries.

## Primary sources

- [Sampling](https://www.pymc.io/projects/docs/en/stable/api/generated/pymc.sample.html)
- [NUTS initialization](https://www.pymc.io/projects/docs/en/stable/api/generated/pymc.init_nuts.html)
- [Variational fit](https://www.pymc.io/projects/docs/en/stable/api/generated/pymc.fit.html)
- [MAP limitations](https://www.pymc.io/projects/docs/en/stable/api/generated/pymc.find_MAP.html)
- [Forward sampling source](https://www.pymc.io/projects/docs/en/stable/_modules/pymc/sampling/forward.html)
- [ArviZ diagnostics](https://python.arviz.org/projects/stats/en/stable/api/generated/arviz_stats.bfmi.html)

````

<a id="resource-18bce5582540246a"></a>

### `references/standard_workflow.md`

<!-- embedded-resource: {"path":"references/standard_workflow.md","encoding":"utf-8","bytes":4889,"sha256":"acf52b6bd774f9e189cd864c584c56e44b572caaab6b5b1d963aaee042ae7654"} -->
````markdown
# Standard Bayesian Workflow

This self-contained example was executed with PyMC 6.3.2, PyTensor 3.3.2 and
ArviZ 1.3.0. It tests the API and changing prediction row counts with small
synthetic data. Two short chains cannot validate a scientific inference.
For a real analysis, stop after the prior predictive plot to inspect it, and
choose sampling effort using numerical diagnostics and the estimand's MCSE.

```python
import arviz as az
import numpy as np
import pymc as pm

rng = np.random.default_rng(7)
x = np.linspace(-1, 1, 30)
y = 0.5 + 1.2 * x + rng.normal(0, 0.3, len(x))
with pm.Model(coords={"obs_id": np.arange(len(y))}) as model:
    x_data = pm.Data("x", x, dims="obs_id")
    alpha = pm.Normal("alpha", 0, sigma=1)
    beta = pm.Normal("beta", 0, sigma=1)
    sigma = pm.HalfNormal("sigma", sigma=1)
    mu = pm.Deterministic("mu", alpha + beta * x_data, dims="obs_id")
    pm.Normal("y_obs", mu, sigma=sigma, observed=y,
              shape=x_data.shape[0], dims="obs_id")
    prior = pm.sample_prior_predictive(draws=50, random_seed=7)

prior_plot = az.plot_ppc_dist(prior, group="prior_predictive", num_samples=20)
with model:
    idata = pm.sample(draws=80, tune=80, chains=2, cores=1,
                      nuts_sampler="pymc", target_accept=.9,
                      random_seed=7, progressbar=False)
    pm.compute_log_likelihood(idata, progressbar=False)
    pm.sample_posterior_predictive(idata, extend_inferencedata=True,
                                  random_seed=8, progressbar=False)

summary = az.summary(idata, var_names=["alpha", "beta", "sigma"], round_to="none")
print(summary)
posterior_plot = az.plot_ppc_dist(idata, num_samples=20)
assert idata.log_likelihood["y_obs"].shape == (2, 80, 30)

x_new = np.array([-0.5, 0., 0.5, 1.5])
with model:
    pm.set_data({"x": x_new}, coords={"obs_id": np.arange(len(x_new))})
    predictions = pm.sample_posterior_predictive(
        idata, var_names=["mu", "y_obs"], predictions=True,
        random_seed=9, progressbar=False)
    pm.set_data({"x": x}, coords={"obs_id": np.arange(len(x))})

assert predictions.predictions["y_obs"].shape == (2, 80, 4)
mean = predictions.predictions["y_obs"].mean(("chain", "draw"))
interval = az.hdi(predictions.predictions["y_obs"], prob=.95)
print(mean, interval.sel(ci_bound="lower"), interval.sel(ci_bound="upper"))
```

For saved figures use `prior_plot.savefig("prior.png")` and the equivalent for
the posterior plot. For Matplotlib, close the actual figure with
`plt.close(prior_plot.viz["figure"].item())` after importing `matplotlib.pyplot`.
The runnable templates save/close plots and serialize posterior and prediction
trees separately.

## Data and prediction contract

`pm.Data` can change values and shape, but not array rank. With ordinary PyMC
`dims`, labels document axes; they do not perform xarray-style symbolic alignment.
Tie the likelihood's row count to the predictor shape, and supply replacement
coordinates when a named dimension changes length. Update all data containers
sharing that dimension in one `pm.set_data` call. `mutable=True`, `MutableData`,
and `coords_mutable` are unnecessary legacy patterns for this target.

Store out-of-sample results in the `predictions` group. `var_names` selects
returned variables; it does not force posterior variables to be resampled.
Deterministics depending on changed data are recomputed. `sample_vars` explicitly
resamples named variables and `freeze_vars` deliberately reuses them; review
warnings about changed data and posterior variables rather than suppressing them.

`mu` represents uncertainty about the conditional mean; `y_obs` also includes
observation noise. Neither automatically accounts for model misspecification,
selection bias, or distribution shift at extrapolated predictors.

## Diagnostics and scientific interpretation

Use the bundled diagnostic helper with the selected parameters, inspect traces
and joint posteriors, and evaluate MCSE for the actual scientific contrast. R-hat
needs multiple independent chains. A NaN R-hat, absent sampler statistics or a
constant parameter is not a pass. Low ESS calls for investigating geometry as
well as increasing sampling effort. Divergences require explanation and repair;
there is no generally acceptable nonzero quota.

Prior predictive checks test implied assumptions; posterior predictive checks
can reveal inadequacy of those assumptions. Neither proves parameter
identifiability or generalization. Use prior sensitivity, simulated recovery and
appropriate held-out validation where the scientific conclusion requires them.

Sources: [Data](https://www.pymc.io/projects/docs/en/stable/api/generated/pymc.Data.html),
[forward sampling](https://www.pymc.io/projects/docs/en/stable/_modules/pymc/sampling/forward.html),
[log likelihood](https://www.pymc.io/projects/docs/en/stable/api/generated/pymc.stats.compute_log_likelihood.html).

````

<a id="resource-87638ec0985efc91"></a>

### `references/workflows.md`

<!-- embedded-resource: {"path":"references/workflows.md","encoding":"utf-8","bytes":7753,"sha256":"02210930a621675676988ba92fce3f441f1e0e38b4e8721614273b137ab43323"} -->
````markdown
# PyMC Workflows and Scientific Checks

Targets PyMC 6.3.2 / ArviZ 1.3.0. The complete regression workflow is in
`standard_workflow.md`; runnable linear and hierarchical templates are under
`assets/` at the skill root. The fragments here are illustrative building blocks
requiring the displayed inputs. Missing-predictor assembly and log predictive
scoring have small numerical tests; these are not missingness-model validation.

## Train-only scaling and units

Estimate means/scales inside each training split, retain the values, and apply
them unchanged to held-out or prediction data. Reject zero-scale columns and
check design rank; standardization does not remove collinearity. Do not blindly
standardize binary/categorical codes, exposure offsets, or scientifically fixed
reference scales. Centering/scaling outcomes changes the meaning of prior scales
and predicted quantities.

For `x_scaled = (x - x_mean) / x_scale`, transform posterior coefficients as
`beta_original = beta_scaled / x_scale` and
`alpha_original = alpha_scaled - sum(beta_scaled * x_mean / x_scale)` when the
outcome is unchanged. If the outcome is standardized too, multiply coefficients
by its training scale and add its training mean to the intercept.

## Missing predictors

`pm.Data` rejects NaN/masked inputs; it does not automatically create a predictor
imputation model. Model the missing values explicitly and assemble them with
PyTensor indexed assignment:

```python
import numpy as np
import pymc as pm
import pytensor.tensor as pt

x = np.array([[1., np.nan], [2., 3.], [np.nan, 4.]])
mask = np.isnan(x)
with pm.Model() as model:
    missing = pm.Normal("x_missing", 0, sigma=1, shape=int(mask.sum()))
    x_complete = pt.set_subtensor(pt.as_tensor_variable(np.nan_to_num(x))[mask], missing)
    # Use x_complete in the scientific likelihood.
```

A `switch(mask, missing_vector, full_array)` does not broadcast or place the
missing values correctly. The independent Normal imputation above is only an
illustration: predictors can need joint distributions and missing-not-at-random
mechanisms. NaNs supplied directly to supported likelihood `observed` arrays
can trigger automatic imputation; inspect resulting variables and likelihood
factorization before LOO. Missing outcomes are not extra measured observations.

## Hierarchical and mixture identification

Check that group IDs map to integer positions consistently at training and
prediction time. Predictions for existing groups condition on those group
posteriors. Predictions for new groups integrate over the population distribution
and its uncertainty. Reuse each sampled new group effect across all rows of that
group, and separately add observation noise. Independent new effects for every
row accidentally model separate groups.

In mixture models, exchanging component labels can leave the likelihood
unchanged. Raw component means and R-hat can be misleading; use scientifically
justified identification constraints or label-invariant predictive quantities.
A good predictive fit can coexist with unresolved component labels or parameter
combinations. Simulated recovery checks should cover the actual data design and
noise scale, not only a favorable toy case.

## Model comparison and held-out scoring

`pm.compute_log_likelihood(idata, model=model)` adds pointwise contributions for
observed RVs while the model contains the current data. It does not automatically
turn a `Potential` into pointwise likelihood. Inspect dimensions and confirm one
contribution per intended holdout unit. Time series, multivariate observations,
imputation, and hierarchical groups need particular care.

ArviZ 1 uses:

```python
loo = az.loo(idata, var_name="y_obs", pointwise=True)
problem_units = (~np.isfinite(loo.pareto_k)) | (loo.pareto_k > loo.good_k)
comparison = az.compare({"model_a": idata_a, "model_b": idata_b},
                        var_name="y_obs", round_to="none")
```

ELPD is a predictive score, not a Bayes factor. Stacking weights optimize a
predictive combination, not posterior model probabilities. Compare models on the
same observed values, ordering, density measure and predictive unit. If responses
were transformed differently, include the log-Jacobian to return to a common
scale. High Pareto-k requires investigation, exact refits/moment matching where
supported, or suitable K-fold validation. WAIC is not a fallback cure.

For K-fold, split by the independent scientific unit and fit preprocessing only
on training data. `KFold(..., random_state=42)` uses `random_state`, not
`random_seed`; group or temporal splitters are often needed instead of random
rows. After a model is fitted and diagnosed, update **both** predictor and
outcome data containers to the held-out fold and resize their shared coordinates.
Compute held-out likelihood without overwriting the training likelihood group:

```python
with fitted_model:
    pm.set_data({"x": x_test, "y_data": y_test},
                coords={"obs_id": np.arange(len(y_test))})
    heldout = pm.compute_log_likelihood(idata, extend_inferencedata=False,
                                        progressbar=False)
```

The likelihood must have been defined with `observed=pm.Data("y_data", ...)`.
This fragment is schematic and needs the corresponding training model. Restore
training values/coordinates afterward. For independent held-out rows:

```python
from scipy.special import logsumexp
log_lik = heldout["y_obs"].stack(sample=("chain", "draw"))
log_predictive = logsumexp(log_lik.values, axis=-1) - np.log(log_lik.sizes["sample"])
elpd = log_predictive.sum()
```

Integrate over posterior uncertainty using **log mean exp**, not the mean or sum
of log likelihoods over draws. For a joint held-out group, first sum within-group
log likelihood for each posterior draw, then integrate. New-group scoring must
also integrate new group effects. A row-level score and a group-level score
answer different questions. Retain per-unit paired differences and uncertainty.

## Predictive combinations

For a predictive mean, align model weights by name and sum weighted mean
predictions. For intervals or full predictive draws, sample a model using its
weight, then a full predictive draw from that model. Averaging unrelated draw
pairs shrinks variance and can invent unsupported outcomes between modes. The
bundled `model_averaging` implements the mixture and validates matching
coordinates. Evaluate the ensemble on held-out data when possible.

## Saving and reporting

```python
idata.to_netcdf("posterior.nc")
predictions.to_netcdf("predictions.nc")
loaded = az.from_netcdf("posterior.nc")
```

DataTree files contain draws/data, not an executable model definition. Keep model
source, dependency lockfile, priors/units, training preprocessing, data versions,
seeds, sampler/backend configuration, diagnostics and failed checks beside them.
Rebuild a model from source for predictions. Pickled model graphs are not a stable
cross-version interchange format.

Report uncertainty with the interval kind and probability (`ci_kind="hdi"`,
`ci_prob=.95` for summaries; `prob=.95` for `az.hdi`). Do not label an ArviZ
default equal-tail interval as an HDI. Posterior checks, model comparison,
convergence diagnostics and external scientific validation answer distinct
questions and should be reported separately.

Sources: [log likelihood](https://www.pymc.io/projects/docs/en/stable/api/generated/pymc.stats.compute_log_likelihood.html),
[LOO](https://python.arviz.org/projects/stats/en/stable/api/generated/arviz_stats.loo.html),
[comparison](https://python.arviz.org/projects/stats/en/stable/api/generated/arviz_stats.compare.html),
[summary](https://python.arviz.org/projects/stats/en/stable/api/generated/arviz_stats.summary.html).

````

<a id="resource-b155ce0644f0e2de"></a>

### `scripts/model_comparison.py`

<!-- embedded-resource: {"path":"scripts/model_comparison.py","encoding":"utf-8","bytes":14760,"sha256":"6d9f7e7abf53d1499e999d1d6308a2903729c31c30b0da447ce4c83b780841ae"} -->
````python
"""
PyMC Model Comparison Script

Utilities for comparing multiple Bayesian models using information criteria
and cross-validation metrics.

Usage:
    from scripts.model_comparison import compare_models, plot_model_comparison

    # Compare multiple models
    comparison = compare_models(
        {'model1': idata1, 'model2': idata2, 'model3': idata3},
        ic='loo'
    )

    # Visualize comparison
    plot_model_comparison(comparison, output_path='model_comparison.png')
"""

import arviz as az
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from typing import Any, Dict


#: ArviZ 1.x compares models on PSIS-LOO ELPD only; there is no `ic=` switch and
#: no deviance scale. WAIC is still available on its own via `az.waic()`.
SUPPORTED_IC = ('loo', 'elpd')


def compare_models(models_dict: Dict[str, Any],
                   ic='loo',
                   verbose=True, var_name=None):
    """
    Compare multiple models by expected log pointwise predictive density.

    Parameters
    ----------
    models_dict : dict
        Dictionary mapping model names to PyMC posterior objects.
        All models must have log_likelihood computed.
    ic : str
        Information criterion. Only 'loo' (equivalently 'elpd') is supported:
        ArviZ 1.x ranks models on PSIS-LOO ELPD.
    verbose : bool
        Print detailed comparison results (default: True)

    Returns
    -------
    pd.DataFrame
        Comparison DataFrame with model rankings and statistics, on the ELPD
        scale (higher is better, so `elpd_diff` is 0 for the best model and
        negative for the others).

    Notes
    -----
    Models must have a log_likelihood group, computed during sampling or
    afterwards with pm.compute_log_likelihood(idata).
    """
    if ic.lower() not in SUPPORTED_IC:
        raise ValueError(
            f"unknown information criterion {ic!r}: ArviZ 1.x ranks models on "
            "PSIS-LOO ELPD, so pass ic='loo'. For WAIC, call az.waic() per "
            "model directly."
        )

    if verbose:
        print("="*70)
        print(" " * 25 + "MODEL COMPARISON (LOO)")
        print("="*70)

    _validate_comparable_observations(models_dict, var_name)

    # round_to='none' keeps the columns numeric; the default formats them for
    # display, which turns every comparison below into a string comparison.
    comparison = az.compare(models_dict, var_name=var_name, round_to='none')

    if verbose:
        print("\nModel Rankings:")
        print("-"*70)
        print(comparison.to_string())

        print("\n" + "="*70)
        print("INTERPRETATION GUIDE")
        print("="*70)
        print("- rank:       Model ranking (0 = best)")
        print("- elpd:       PSIS-LOO ELPD estimate (higher is better)")
        print("- p:          Effective number of parameters")
        print("- elpd_diff:  ELPD minus the best model's ELPD (0 for the best)")
        print("- weight:     Predictive stacking weight (not model probability)")
        print("- se:         Standard error of the ELPD estimate")
        print("- dse:        Standard error of the difference")
        print("- p_worse:    Probability the model is worse than the best one")
        print("- diag_elpd:  Reliability diagnostic for the ELPD estimate")

        print("\n" + "="*70)
        print("MODEL SELECTION GUIDELINES")
        print("="*70)

        best_model = comparison.index[0]
        print(f"\n[OK] Best model: {best_model}")

        # Check for a clear winner. Vehtari et al. recommend treating an ELPD
        # difference below 4 as small, and otherwise judging it against the
        # standard error of the difference.
        if len(comparison) > 1:
            delta = abs(comparison.iloc[1]['elpd_diff'])
            delta_se = comparison.iloc[1]['dse']

            if delta < 4:
                print(f"  -> Models are SIMILAR (ELPD difference {delta:.1f} < 4)")
                print("    Consider model averaging or choose based on simplicity")
            elif delta > 2 * delta_se:
                print(
                    f"  -> Larger estimated predictive score for {best_model} "
                    f"(ELPD difference {delta:.1f} > 2 SE)"
                )
            else:
                print(
                    f"  -> Uncertain estimated advantage for {best_model} "
                    f"(ELPD difference {delta:.1f}, within 2 SE)"
                )

        # Reliability. ArviZ 1.x reports this per row as a diagnostic string
        # instead of the old boolean `warning` column.
        flagged = [
            name
            for name, diagnostic in comparison['diag_elpd'].items()
            if isinstance(diagnostic, str) and diagnostic.strip() not in ('', 'ok')
        ]
        if flagged:
            print("\n[WARN]  WARNING: Some models have reliability issues")
            print(f"   Models with warnings: {', '.join(flagged)}")
            print("   -> Check Pareto-k diagnostics with check_loo_reliability()")

    return comparison


def _validate_comparable_observations(models_dict, var_name=None):
    """Reject mismatched observed values/order; predictive-unit choice remains scientific."""
    if not models_dict:
        raise ValueError("At least one model is required")
    reference = None
    reference_layout = None
    selected_name = var_name
    for name, idata in models_dict.items():
        if not hasattr(idata, 'log_likelihood') or not hasattr(idata, 'observed_data'):
            raise ValueError(f"{name}: log_likelihood and observed_data groups are required")
        names = list(idata.log_likelihood.data_vars)
        if selected_name is None:
            if len(names) != 1:
                raise ValueError("Specify var_name when there are multiple likelihoods")
            selected_name = names[0]
        if selected_name not in idata.log_likelihood or selected_name not in idata.observed_data:
            raise ValueError(f"{name}: missing likelihood/observations for {selected_name}")
        observed = idata.observed_data[selected_name]
        loglik = idata.log_likelihood[selected_name]
        if not np.isfinite(loglik.values).all():
            raise ValueError(f"{name}: log likelihood contains nonfinite values")
        if not {'chain', 'draw'}.issubset(loglik.dims):
            raise ValueError(f"{name}: log likelihood needs chain and draw dimensions")
        layout = loglik.isel(chain=0, draw=0, drop=True)
        if reference is None:
            reference = observed
            reference_layout = layout
        elif not observed.identical(reference):
            raise ValueError("Models must use identical observed outcomes, dimensions and coordinates")
        elif layout.dims != reference_layout.dims or layout.sizes != reference_layout.sizes or not layout.coords.equals(reference_layout.coords):
            raise ValueError("Pointwise likelihood dimensions and coordinates must match")
    return selected_name


def check_loo_reliability(models_dict: Dict[str, Any], threshold=None,
                          verbose=True, var_name=None):
    """Report PSIS diagnostics; default to each result's sample-size-aware good_k.

    A custom threshold may be stricter. Nonfinite k values are always flagged.
    This checks importance sampling, not convergence or the chosen predictive unit.
    """
    if threshold is not None and not np.isfinite(threshold):
        raise ValueError("threshold must be finite or None")
    _validate_comparable_observations(models_dict, var_name)
    results = {}
    for name, idata in models_dict.items():
        loo_result = az.loo(idata, pointwise=True, var_name=var_name)
        pareto_k = np.asarray(loo_result.pareto_k.values)
        cutoff = float(loo_result.good_k if threshold is None else threshold)
        invalid = ~np.isfinite(pareto_k)
        n_high = int(((pareto_k > cutoff) | invalid).sum())
        results[name] = {
            'pareto_k': pareto_k, 'n_high': n_high,
            'n_very_high': int((pareto_k > 1).sum()),
            'n_nonfinite': int(invalid.sum()), 'threshold': cutoff,
            'max_k': float(pareto_k.max()), 'loo': loo_result,
        }
        if verbose:
            print(f"{name}: {n_high} observations fail Pareto-k <= {cutoff:.3f}")
            if n_high:
                print('[WARN] Investigate influential units; refit LOO cases or use structured K-fold CV.')
                print('Switching to WAIC does not repair unreliable PSIS-LOO.')
    return results


def plot_model_comparison(comparison, output_path=None, show=True):
    """
    Visualize model comparison results.

    Parameters
    ----------
    comparison : pd.DataFrame
        Comparison DataFrame from az.compare()
    output_path : str, optional
        If provided, save plot to this path
    show : bool
        Whether to display plot (default: True)

    Returns
    -------
    matplotlib.figure.Figure
        The comparison figure
    """
    # ArviZ 1.x returns a PlotCollection and does not draw into pyplot's
    # current figure, so the figure has to come back out of the collection --
    # plt.savefig() would write a blank image.
    collection = az.plot_compare(comparison)
    fig = collection.viz['figure'].item()
    fig.suptitle('Model Comparison', fontsize=14, fontweight='bold')

    if output_path:
        fig.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Comparison plot saved to {output_path}")

    if show:
        plt.show()
    else:
        plt.close(fig)

    return fig


def model_averaging(models_dict: Dict[str, Any], weights=None, var_name='y_obs',
                    ic='loo', *, group='posterior_predictive', n_samples=None,
                    random_seed=None):
    """Sample a predictive mixture, preserving within-draw dependence and variance.

    Returns (draws, weights_in_input_model_order). Draws have shape
    (n_samples, *prediction_dimensions), not (chain, draw, ...). Each draw selects
    one model then one complete joint predictive draw. It never averages paired
    draws. Stacking weights are predictive weights, not posterior model probabilities.
    All models must provide the same explicit group, variable, dimensions and
    coordinates; missing predictions and invalid weights raise ValueError.
    """
    names = list(models_dict)
    if not names:
        raise ValueError("At least one model is required")
    if weights is None:
        comparison = compare_models(models_dict, ic=ic, verbose=False)
        weights = comparison.loc[names, 'weight'].to_numpy()
    weights = np.asarray(weights, dtype=float)
    if weights.shape != (len(names),) or not np.isfinite(weights).all() or (weights < 0).any():
        raise ValueError("Supply one finite nonnegative weight per model")
    if weights.sum() <= 0 or not np.isfinite(weights.sum()):
        raise ValueError("Weights must have a finite positive sum")
    weights = weights / weights.sum()
    predictions, reference = [], None
    for name in names:
        idata = models_dict[name]
        if not hasattr(idata, group) or var_name not in idata[group]:
            raise ValueError(f"{name}: missing {group}/{var_name}")
        pred = idata[group][var_name]
        if not {'chain', 'draw'}.issubset(pred.dims):
            raise ValueError(f"{name}: predictions need chain and draw dimensions")
        dims = [d for d in pred.dims if d not in ('chain', 'draw')]
        ordered = pred.transpose('chain', 'draw', *dims)
        layout = ordered.isel(chain=0, draw=0, drop=True)
        if reference is None:
            reference = layout
        elif layout.dims != reference.dims or layout.sizes != reference.sizes or not layout.coords.equals(reference.coords):
            raise ValueError("Prediction dimensions and coordinates must match exactly")
        values = ordered.values.reshape((-1, *layout.shape))
        if not np.isfinite(values).all():
            raise ValueError(f"{name}: nonfinite predictive draws")
        predictions.append(values)
    if n_samples is None:
        n_samples = min(len(p) for p in predictions)
    if not isinstance(n_samples, (int, np.integer)) or n_samples <= 0:
        raise ValueError("n_samples must be a positive integer")
    rng = np.random.default_rng(random_seed)
    choices = rng.choice(len(names), size=n_samples, p=weights)
    mixture = np.empty((n_samples, *reference.shape), dtype=np.result_type(*predictions))
    for index, pred in enumerate(predictions):
        mask = choices == index
        mixture[mask] = pred[rng.integers(len(pred), size=int(mask.sum()))]
    return mixture, weights


def cross_validation_comparison(models_dict: Dict[str, Any], k=10, verbose=True):
    """Print a conceptual K-fold guide; this function does not fit or score models."""
    if not isinstance(k, int) or k < 2:
        raise ValueError("k must be an integer >= 2")
    if verbose:
        print(f"K-fold guide: {k} folds; no fits have been performed.")
        print("Choose independent units (rows, groups, or future time blocks) before splitting.")
        print("For each fold: fit preprocessing and model only on training data; diagnose it.")
        print("Update predictor AND observed pm.Data containers and coordinates for held-out data.")
        print("Compute held-out log likelihood with extend_inferencedata=False to preserve training groups.")
        print("For each held-out unit, compute logsumexp(log_lik over posterior draws) - log(n_draws).")
        print("Sum these log predictive densities over units; do NOT sum log likelihood over draws.")
        print("For a joint held-out group, sum log likelihood within that group BEFORE logsumexp.")
        print("Compare paired fold/unit scores and uncertainty on the same outcome scale.")


# Example usage
if __name__ == '__main__':
    print("This script provides model comparison utilities for PyMC.")
    print("\nExample usage:")
    print("""
    import pymc as pm
    from scripts.model_comparison import compare_models, check_loo_reliability

    # Fit multiple models (must include log_likelihood)
    with pm.Model() as model1:
        # ... define model 1 ...
        idata1 = pm.sample()
        pm.compute_log_likelihood(idata1)

    with pm.Model() as model2:
        # ... define model 2 ...
        idata2 = pm.sample()
        pm.compute_log_likelihood(idata2)

    # Compare models
    models = {'Simple': idata1, 'Complex': idata2}
    comparison = compare_models(models, ic='loo')

    # Check reliability
    reliability = check_loo_reliability(models)

    # Visualize
    plot_model_comparison(comparison, output_path='comparison.png')

    # Model averaging
    averaged_pred, weights = model_averaging(models, var_name='y_obs')
    """)

````

<a id="resource-f2170873aa968dad"></a>

### `scripts/model_diagnostics.py`

<!-- embedded-resource: {"path":"scripts/model_diagnostics.py","encoding":"utf-8","bytes":9199,"sha256":"32fa8260161de387955345f51a0c3698943aa1eb8184d3176f4a1f4fafb6ebf1"} -->
````python
"""
PyMC Model Diagnostics Script

Comprehensive diagnostic checks for PyMC models.
Run this after sampling to validate results before interpretation.

Usage:
    from scripts.model_diagnostics import check_diagnostics, create_diagnostic_report

    # Quick check
    check_diagnostics(idata)

    # Full report with plots
    create_diagnostic_report(idata, var_names=['alpha', 'beta', 'sigma'], output_dir='diagnostics/')
"""

import arviz as az
import matplotlib.pyplot as plt
from pathlib import Path


def check_diagnostics(idata, var_names=None, ess_threshold=400, rhat_threshold=1.01,
                      max_treedepth=None, bfmi_threshold=0.3):
    """Screen MCMC draws; a clean screen is not proof of convergence or identification.

    Targets PyMC 6 / ArviZ 1 DataTree objects. ESS is pooled across chains.
    Supply the sampler's configured max_treedepth when it does not record
    reached_max_treedepth. Missing HMC statistics are reported as unavailable,
    not silently counted as zero. VI draws are not independent MCMC chains.
    """
    import numpy as np

    if ess_threshold <= 0 or not np.isfinite(ess_threshold):
        raise ValueError("ess_threshold must be finite and positive")
    if not np.isfinite(rhat_threshold) or rhat_threshold < 1:
        raise ValueError("rhat_threshold must be finite and at least 1")
    if max_treedepth is not None and (max_treedepth <= 0 or int(max_treedepth) != max_treedepth):
        raise ValueError("max_treedepth must be a positive integer or None")
    if not np.isfinite(bfmi_threshold) or bfmi_threshold <= 0:
        raise ValueError("bfmi_threshold must be finite and positive")
    if not hasattr(idata, 'posterior') or not idata.posterior.data_vars:
        raise ValueError("A nonempty posterior group is required")
    summary = az.summary(idata, var_names=var_names, round_to="none")
    if summary.empty:
        raise ValueError("No posterior variables selected")
    issues, unavailable = [], []
    results = {'summary': summary, 'issues': issues, 'unavailable': unavailable}
    if idata.posterior.sizes.get('chain', 0) < 2:
        issues.append('insufficient_chains')
    diagnostic_columns = ['r_hat', 'ess_bulk', 'ess_tail']
    if not np.isfinite(summary[diagnostic_columns].to_numpy()).all():
        issues.append('nonfinite_diagnostics')
    if (summary['r_hat'] > rhat_threshold).any():
        issues.append('convergence')
    if (summary[['ess_bulk', 'ess_tail']] < ess_threshold).any().any():
        issues.append('low_ess')

    stats = getattr(idata, 'sample_stats', None)
    if stats is not None and 'diverging' in stats:
        divergences = stats['diverging'].values
        if not np.isfinite(divergences).all():
            issues.append('nonfinite_sampler_stats')
        else:
            count = int(divergences.sum())
            if count:
                results['n_divergences'] = count
                issues.append('divergences')
    else:
        unavailable.append('divergences')

    if stats is not None and 'reached_max_treedepth' in stats:
        hit_values = stats['reached_max_treedepth'].values
        if not np.isfinite(hit_values).all():
            issues.append('nonfinite_sampler_stats')
        elif hit_values.any():
            issues.append('max_treedepth')
    elif stats is not None and 'tree_depth' in stats and max_treedepth is not None:
        depth = stats['tree_depth'].values
        if not np.isfinite(depth).all():
            issues.append('nonfinite_sampler_stats')
        elif (depth >= max_treedepth).any():
            issues.append('max_treedepth')
    else:
        unavailable.append('max_treedepth')

    if stats is not None and 'energy' in stats:
        # ArviZ 1.x returns a DataTree with one energy BFMI value per chain.
        bfmi = np.asarray(az.bfmi(idata)['energy'].values)
        results['bfmi'] = bfmi
        if not np.isfinite(bfmi).all():
            issues.append('nonfinite_bfmi')
        elif (bfmi < bfmi_threshold).any():
            issues.append('low_bfmi')
    else:
        unavailable.append('bfmi')
    results['has_issues'] = bool(issues)
    print('[WARN] Diagnostic flags: ' + ', '.join(issues) if issues else
          '[OK] No flags in the available numerical diagnostics')
    if unavailable:
        print('[INFO] Unavailable checks: ' + ', '.join(unavailable))
    print('Inspect traces, MCSE for the estimand, prior sensitivity and predictive checks.')
    print('This screen does not establish convergence, identifiability or model validity.')
    return results


def create_diagnostic_report(idata, var_names=None, output_dir='diagnostics/', show=False):
    """
    Create comprehensive diagnostic report with plots.

    Parameters
    ----------
    idata : xarray.DataTree
        Posterior object from pm.sample()
    var_names : list, optional
        Variables to plot. If None, uses all model parameters
    output_dir : str
        Directory to save diagnostic plots
    show : bool
        Whether to display plots (default: False, just save)

    Returns
    -------
    dict
        Diagnostic results from check_diagnostics
    """
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Run diagnostic checks
    results = check_diagnostics(idata, var_names=var_names)

    print(f"\nGenerating diagnostic plots in '{output_dir}'...")

    # ArviZ 1.x plots return a PlotCollection and do not draw into pyplot's
    # current figure, so the figure must be saved through the collection --
    # plt.savefig() would write a blank image.
    def _save(plot_collection, filename, label):
        plot_collection.savefig(
            output_path / filename, dpi=300, bbox_inches='tight'
        )
        print(f"  [OK] Saved {label}")
        if show:
            plt.show()
        else:
            plt.close(plot_collection.viz['figure'].item())

    # 1. Trace plots
    _save(
        az.plot_trace_dist(idata, var_names=var_names),
        'trace_plots.png',
        'trace plots',
    )

    # 2. Rank plots (check mixing)
    _save(
        az.plot_rank(idata, var_names=var_names),
        'rank_plots.png',
        'rank plots',
    )

    # 3. Autocorrelation plots
    _save(
        az.plot_autocorr(idata, var_names=var_names),
        'autocorr_plots.png',
        'autocorrelation plots',
    )

    # 4. Energy plot (if available)
    if hasattr(idata, 'sample_stats') and 'energy' in idata.sample_stats:
        _save(az.plot_energy(idata), 'energy_plot.png', 'energy plot')

    # 5. ESS plot. ArviZ 1.x offers 'local' and 'quantile'; the old
    # 'evolution' kind no longer exists.
    _save(
        az.plot_ess(idata, var_names=var_names, kind='local'),
        'ess_local.png',
        'local ESS plot',
    )

    # Save summary to CSV
    results['summary'].to_csv(output_path / 'summary_statistics.csv')
    print(f"  [OK] Saved summary statistics")

    print(f"\nDiagnostic report complete! Files saved in '{output_dir}'")

    return results


def compare_prior_posterior(idata, prior_idata, var_names=None, output_path=None):
    """
    Compare prior and posterior distributions.

    Parameters
    ----------
    idata : xarray.DataTree
        Posterior object with posterior samples
    prior_idata : xarray.DataTree
        Prior object with prior samples
    var_names : list, optional
        Variables to compare. Defaults to the first three posterior variables.
    output_path : str, optional
        If provided, save plot to this path

    Returns
    -------
    arviz_plots.PlotCollection
        The overlaid prior/posterior figure.
    """
    if var_names is None:
        var_names = list(idata.posterior.data_vars)[:3]

    # ArviZ 1.x plot functions take a DataTree and a group name, not a flat
    # array plus an axis. Passing the first call's PlotCollection back into the
    # second is what overlays the two distributions on the same axes.
    collection = az.plot_dist(
        prior_idata,
        group='prior',
        var_names=var_names,
        visuals={'dist': {'color': 'blue'}},
    )
    az.plot_dist(
        idata,
        group='posterior',
        var_names=var_names,
        plot_collection=collection,
        visuals={'dist': {'color': 'green'}},
    )

    if output_path:
        collection.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Prior-posterior comparison saved to {output_path}")
        print("Prior is blue, posterior is green")
    else:
        plt.show()

    return collection


# Example usage
if __name__ == '__main__':
    print("This script provides diagnostic functions for PyMC models.")
    print("\nExample usage:")
    print("""
    import pymc as pm
    from scripts.model_diagnostics import check_diagnostics, create_diagnostic_report

    # After sampling
    with pm.Model() as model:
        # ... define model ...
        idata = pm.sample()

    # Quick diagnostic check
    results = check_diagnostics(idata)

    # Full diagnostic report with plots
    create_diagnostic_report(
        idata,
        var_names=['alpha', 'beta', 'sigma'],
        output_dir='my_diagnostics/'
    )
    """)

````
