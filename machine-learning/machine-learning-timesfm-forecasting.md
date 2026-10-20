---
name: machine-learning-timesfm-forecasting
description: "Performs zero-shot time-series forecasting with Google's TimesFM, including regular-grid CSV preparation, quantile forecasts, XReg covariates, and held-out evaluation. Uses the Apache-licensed TimesFM 2.5 checkpoint by default and documents the distinct TimesFM 3.0 multivariate API and weight-license requirements."
relations: "data-science-statsmodels, machine-learning-aeon, preclinical-relsa-severity-assessment"
metadata:
  category: "machine-learning"
  display-name: "TimesFM Forecasting"
  source-file: "machine-learning/machine-learning-timesfm-forecasting.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Performs zero-shot time-series forecasting with Google's TimesFM, including regular-grid CSV preparation, quantile forecasts, XReg covariates, and held-out evaluation."
---

# TimesFM Forecasting

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize machine-learning-timesfm-forecasting --output /tmp/machine-learning-timesfm-forecasting-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Choose the model/API first

The **Python package version is 3.0.2**; checkpoint versions are separate.

| Checkpoint | Interface | Quantile output | Usage terms |
| --- | --- | --- | --- |
| 2.5, 200M | `timesfm.TimesFM_2p5_200M_torch`, `compile`, `forecast` | mean + 9 deciles, median index 5 | Apache-2.0 weights; bundled CLI default |
| 3.0, about 330M | `timesfm3.TimesFM3Forecaster`, `predict` / `predict_batch` | 9 deciles, median index 4 | Downloaded weights restricted to non-commercial, non-production use |

Upstream identifies 3.0 as the latest model. This skill retains 2.5 as its default
local workflow because its Apache-licensed weights have different usage terms.
For 3.0 multivariate targets, past-only covariates or Apple MLX, read
[references/timesfm3.md](#resource-564c2e519d12558d) before adapting code. Authorized
Google Cloud services have separate terms; a Cloud entitlement does not change
the license of downloaded weights. See the [upstream license notice](https://github.com/google-research/timesfm#license-notice-for-pretrained-weights).

Use TimesFM for forecasting an ordered temporal target without task-specific
model training. It is not a causal effect estimator, clinical detector, or
physics-based climate model. Zero-shot describes fitting; it does not establish
absence of benchmark overlap in pretraining or good accuracy in a new domain.

## Workflow

1. Establish cadence, units, forecast origin, horizon, known-at-origin covariates,
   evaluation cutoffs and a naive/seasonal-naive baseline.
2. Validate a sorted, unique, regular time grid. Do not `dropna()` internal gaps:
   that changes temporal spacing. Reject nonfinite inputs, or explicitly impute
   inside each training history. Never fill using held-out future targets.
3. Run `python scripts/check_system.py` before downloading/loading weights.
   Its available-RAM and cache-volume thresholds are heuristics, not a guarantee
   against OOM. Start with batch size 1; measure actual peak usage.
4. Load the chosen checkpoint with a recorded immutable revision. For 2.5,
   compile explicit positive context/horizon settings; zero does **not** mean
   “use the maximum.” Keep patch-rounded context + horizon <=16,384 and horizon
   <=1,024 when using the continuous quantile head.
5. Forecast, validate shapes/finite values/quantile ordering and export the
   forecast origin, frequency, configuration and checkpoint revision.
6. Evaluate across rolling origins with preprocessing fitted independently per
   origin. Report accuracy, interval coverage and interval width by horizon;
   label quantile intervals **nominal** until calibrated on relevant data.

## Installation

Run in a separate environment. The commands below target the reviewed release.
Shell extras and version constraints must be quoted, particularly in zsh.

```bash
uv venv .venv-timesfm
uv pip install --python .venv-timesfm/bin/python "timesfm[torch]==3.0.2" numpy pandas
.venv-timesfm/bin/python scripts/check_system.py
```

Use the current [PyTorch installation selector](https://pytorch.org/get-started/locally/)
for a CUDA wheel matching the host. The 2.5 loader in this release chooses
`cuda:0` if CUDA exists, otherwise CPU; detecting MPS does **not** enable MPS
inference. Do not use `model.to(...)` on the wrapper as if it were an `nn.Module`.
For CPU-only XReg, install `jax` and `scikit-learn` alongside the PyTorch profile;
the upstream `[xreg]` extra requests `jax[cuda]`, which is not appropriate for macOS.
Flax is a separate optional backend; it is not required by the bundled scripts.

```python
from importlib.metadata import version
import timesfm
print(version("timesfm"))  # package has no guaranteed timesfm.__version__
assert hasattr(timesfm, "TimesFM_2p5_200M_torch")
```

## TimesFM 2.5 quick start

The checkpoint-load examples are illustrative: validation of this refresh used
native package code with tiny random models and controlled decode fixtures,
without downloading pretrained weights. That verifies mechanics, not accuracy.

```python
import numpy as np
import timesfm

model = timesfm.TimesFM_2p5_200M_torch.from_pretrained(
    "google/timesfm-2.5-200m-pytorch",
    revision="1d952420fba87f3c6dee4f240de0f1a0fbc790e3",
    torch_compile=False,  # avoid compilation startup during an initial smoke run
)
model.compile(timesfm.ForecastConfig(
    max_context=512, max_horizon=128, per_core_batch_size=1,
    normalize_inputs=True, use_continuous_quantile_head=True,
    force_flip_invariance=True, infer_is_positive=False,
    fix_quantile_crossing=True,
))
histories = [np.sin(np.linspace(0, 20, 200)).astype(np.float32)]
# 2.5 may append dummy series to its input list during batching; pass a fresh list.
point, q = model.forecast(horizon=24, inputs=list(histories))
assert point.shape == (1, 24) and q.shape == (1, 24, 10)
assert np.isfinite(q).all() and np.all(np.diff(q[..., 1:], axis=-1) >= 0)
assert np.allclose(point, q[..., 5])
lower_80, upper_80 = q[..., 1], q[..., 9]  # q10-q90: nominal 80% PI
lower_60, upper_60 = q[..., 2], q[..., 8]  # q20-q80: nominal 60% PI
```

Set `infer_is_positive=True` only for a target domain that is truly nonnegative.
A positive observed window does not establish that temperature anomalies,
returns or residuals cannot become negative. Monotonic quantiles and a
continuous quantile head do not establish interval calibration.

## CSV helper

```bash
python scripts/forecast_csv.py monthly_sales.csv \
  --date-col date --freq MS --value-cols sales,revenue \
  --horizon 12 --batch-size 1 --nonnegative --output forecasts.csv
```

`forecast_csv.py` validates before loading, sorts dates, rejects duplicate
headers/dates, checks the complete regular grid and preserves missing positions.
Missing values fail by default; `--missing interpolate` fills only internal gaps,
never leading/trailing values. Without `--date-col`, row order is assumed to be
the regular grid and output uses steps. Numeric IDs must be excluded using
`--value-cols`. `--max-context` controls history truncation; `--horizon` is limited
to 1..1,024 for this quantile-head workflow.

Outputs retain `forecast`, `median`, `lower_80`, `upper_80`, `lower_60`, `upper_60`.
A `.metadata.json` sidecar records origin, cadence, model revision and config.
Old skill releases mislabeled q10-q90/q20-q80 as 90%/80%; migrate old outer
`*_90` to `*_80` and old inner `*_80` to `*_60` simultaneously. Old generated
example forecasts were removed because their mapping/provenance was invalid.

## Covariates and anomaly screening

For 2.5 XReg, compile `return_backcast=True`, retain targets and covariates on
identical grids and provide dynamic covariates over context **and** horizon.
`"xreg + timesfm"` fits regression on targets, then forecasts regression residuals.
`"timesfm + xreg"` forecasts first, then fits regression on backcast residuals.
The latter needs more than one input patch (32 observations). In package 3.0.2,
the implementation returns **lists of combined point and quantile forecasts**;
an inherited docstring incorrectly describes the second return as XReg-only.
See [references/api_reference.md](#resource-e29aeacd294b7670) for the complete call.

Quantile exceedances may screen for unusual observations, but even calibrated
80% intervals exclude about 20% of ordinary observations marginally. They do
not supply anomaly probabilities, familywise control or validated alarm severity.
Retrospective detrended Z scores also differ from prospective anomaly detection.

## References and examples

- [API reference](#resource-e29aeacd294b7670): 2.5 loader, compile, forecast and XReg contracts.
- [Output/config](#resource-a4c336f83d189a8b): all real ForecastConfig fields and interval indexing.
- [Data preparation](#resource-d1d6015dbb452fa8): grid, missingness, covariate timing and format recipes.
- [Workflows](#resource-87638ec0985efc91): held-out and rolling-origin validation, baseline comparisons.
- [System requirements](#resource-e33b2e00cda91395): resource checks and backend requirements.
- [Performance tuning](#resource-e73649f31acc47d8): measured batch/context tuning.
- [Examples and validation](#resource-af7065c71d818e2a): example commands and testing scope.
- [TimesFM 3.0](#resource-564c2e519d12558d): multivariate API, 9-decile layout and usage boundary.

Primary review sources: [official source](https://github.com/google-research/timesfm),
[3.0.2 distribution](https://pypi.org/project/timesfm/3.0.2/),
[2.5 model card](https://huggingface.co/google/timesfm-2.5-200m-pytorch),
[3.0 model card](https://huggingface.co/google/timesfm-3.0-pytorch).

## Runtime notes

### Environment and dependencies

Requires Python 3.10+ and timesfm 3.0.2 with PyTorch; CSV tooling also needs NumPy and pandas. Network access and cache space are needed for initial Hugging Face checkpoint download. Optional XReg needs JAX and scikit-learn; current JAX requires Python 3.12+.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "tested-package": "timesfm 3.0.2"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`examples/anomaly-detection/detect_anomalies.py`](#resource-03d419ecf7a2ce2e)
- [`examples/covariates-forecasting/demo_covariates.py`](#resource-9593417a5cdec075)
- [`examples/global-temperature/README.md`](#resource-c1dd06bb7faed19a)
- [`examples/global-temperature/generate_animation_data.py`](#resource-651333cbaddf8f6a)
- [`examples/global-temperature/generate_gif.py`](#resource-b2b2df96a9951713)
- [`examples/global-temperature/generate_html.py`](#resource-c9de6ac83577f5d8)
- [`examples/global-temperature/run_example.sh`](#resource-0409dc07505ce2cc)
- [`examples/global-temperature/run_forecast.py`](#resource-eb4de1b836ce8f61)
- [`examples/global-temperature/temperature_anomaly.csv`](#resource-71d24c1e190f3fdf)
- [`examples/global-temperature/visualize_forecast.py`](#resource-9710167cfec1785c)
- [`references/api_reference.md`](#resource-e29aeacd294b7670)
- [`references/data_preparation.md`](#resource-d1d6015dbb452fa8)
- [`references/examples_and_validation.md`](#resource-af7065c71d818e2a)
- [`references/output_and_config.md`](#resource-a4c336f83d189a8b)
- [`references/performance_tuning.md`](#resource-e73649f31acc47d8)
- [`references/system_requirements.md`](#resource-e33b2e00cda91395)
- [`references/timesfm3.md`](#resource-564c2e519d12558d)
- [`references/workflows.md`](#resource-87638ec0985efc91)
- [`scripts/check_system.py`](#resource-5490d5b0259d32cc)
- [`scripts/forecast_csv.py`](#resource-2ab78e6690e0c920)

<a id="resource-03d419ecf7a2ce2e"></a>

### `examples/anomaly-detection/detect_anomalies.py`

<!-- embedded-resource: {"path":"examples/anomaly-detection/detect_anomalies.py","encoding":"utf-8","bytes":17923,"sha256":"b72da2b712f0615d6441cd7544886a0cac9265aec87d07d8249e8ac901fd8159"} -->
````python
#!/usr/bin/env python3
"""Illustrative retrospective Z-score and forecast-band exceedance screens.

Input values have unverified source provenance; no climate or alarm validation.
CRITICAL/WARNING are illustrative labels, not calibrated anomaly probabilities.
"""

from __future__ import annotations

import argparse
import sys
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from forecast_csv import load_csv, load_model, prepare_inputs, run_preflight, validate_forecast

HORIZON = 12
DATA_FILE = (
    Path(__file__).parent.parent / "global-temperature" / "temperature_anomaly.csv"
)
OUTPUT_DIR = Path(__file__).parent / "output"

CRITICAL_Z = 3.0
WARNING_Z = 2.0

# quant_fc index mapping: 0=mean, 1=q10, 2=q20, ..., 9=q90
IDX_Q10, IDX_Q20, IDX_Q80, IDX_Q90 = 1, 2, 8, 9

CLR = {"CRITICAL": "#e02020", "WARNING": "#f08030", "NORMAL": "#4a90d9"}


# ---------------------------------------------------------------------------
# Phase 1: context anomaly detection
# ---------------------------------------------------------------------------


def detect_context_anomalies(
    values: np.ndarray,
    dates: list,
) -> tuple[list[dict], np.ndarray, np.ndarray, float]:
    """Linear detrend + Z-score anomaly detection on context period.

    Returns
    -------
    records    : list of dicts, one per month
    trend_line : fitted linear trend values (same length as values)
    residuals  : actual - trend_line
    res_std    : std of residuals (used as sigma for threshold bands)
    """
    values = np.asarray(values, dtype=float)
    if values.ndim != 1 or len(values) < 3 or len(dates) != len(values) or not np.isfinite(values).all():
        raise ValueError("need >=3 finite values with aligned dates")
    n = len(values)
    idx = np.arange(n, dtype=float)

    coeffs = np.polyfit(idx, values, 1)
    trend_line = np.polyval(coeffs, idx)
    residuals = values - trend_line
    res_std = residuals.std()

    records = []
    for i, (d, v, r) in enumerate(zip(dates, values, residuals)):
        z = r / res_std if res_std > 0 else 0.0
        if abs(z) >= CRITICAL_Z:
            severity = "CRITICAL"
        elif abs(z) >= WARNING_Z:
            severity = "WARNING"
        else:
            severity = "NORMAL"
        records.append(
            {
                "date": str(d)[:7],
                "value": round(float(v), 4),
                "trend": round(float(trend_line[i]), 4),
                "residual": round(float(r), 4),
                "z_score": round(float(z), 3),
                "severity": severity,
            }
        )
    return records, trend_line, residuals, res_std


# ---------------------------------------------------------------------------
# Phase 2: synthetic future + forecast anomaly detection
# ---------------------------------------------------------------------------


def build_synthetic_future(
    context: np.ndarray,
    n: int,
    seed: int = 42,
) -> tuple[np.ndarray, list[int]]:
    """Build a plausible future with 3 injected anomalies.

    Injected months: 3, 8, 11 (0-indexed within the 12-month horizon).
    Returns (future_values, injected_indices).
    """
    rng = np.random.default_rng(seed)
    trend = np.linspace(context[-6:].mean(), context[-6:].mean() + 0.05, n)
    noise = rng.normal(0, 0.1, n)
    future = trend + noise

    injected = [i for i in (3, 8, 11) if i < n]
    for i, offset in ((3, 0.7), (8, -0.65), (11, 0.45)):
        if i < n:
            future[i] += offset

    return future.astype(np.float32), injected


def detect_forecast_anomalies(
    future_values: np.ndarray,
    point: np.ndarray,
    quant_fc: np.ndarray,
    future_dates: list,
    injected_at: list[int],
) -> list[dict]:
    """Classify each forecast month by which PI band it falls outside.

    CRITICAL = outside 80% PI (q10-q90)
    WARNING  = outside 60% PI (q20-q80) but inside 80% PI
    NORMAL   = inside 60% PI
    """
    if quant_fc.shape != (10, len(point)) or len(future_values) != len(point) or len(future_dates) != len(point):
        raise ValueError("misaligned detection inputs")
    validate_forecast(np.asarray(point)[None, :], np.asarray(quant_fc).T[None, ...], 1, len(point))
    if not np.isfinite(future_values).all():
        raise ValueError("nonfinite actuals")
    q10 = quant_fc[IDX_Q10]
    q20 = quant_fc[IDX_Q20]
    q80 = quant_fc[IDX_Q80]
    q90 = quant_fc[IDX_Q90]

    records = []
    for i, (d, fv, pt) in enumerate(zip(future_dates, future_values, point)):
        outside_80 = fv < q10[i] or fv > q90[i]
        outside_60 = fv < q20[i] or fv > q80[i]

        if outside_80:
            severity = "CRITICAL"
        elif outside_60:
            severity = "WARNING"
        else:
            severity = "NORMAL"

        records.append(
            {
                "date": str(d)[:7],
                "actual": round(float(fv), 4),
                "forecast": round(float(pt), 4),
                "q10": round(float(q10[i]), 4),
                "q20": round(float(q20[i]), 4),
                "q80": round(float(q80[i]), 4),
                "q90": round(float(q90[i]), 4),
                "severity": severity,
                "was_injected": i in injected_at,
            }
        )
    return records


# ---------------------------------------------------------------------------
# Visualization
# ---------------------------------------------------------------------------


def plot_results(
    context_dates: list,
    context_values: np.ndarray,
    ctx_records: list[dict],
    trend_line: np.ndarray,
    residuals: np.ndarray,
    res_std: float,
    future_dates: list,
    future_values: np.ndarray,
    point_fc: np.ndarray,
    quant_fc: np.ndarray,
    fc_records: list[dict],
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 10), gridspec_kw={"hspace": 0.42})
    fig.suptitle(
        "Illustrative Screening -- Retrospective Z Scores and Nominal Forecast Bands", fontsize=14, fontweight="bold"
    )

    # -----------------------------------------------------------------------
    # Panel 1 — full timeline
    # -----------------------------------------------------------------------
    ctx_x = [pd.Timestamp(d) for d in context_dates]
    fut_x = [pd.Timestamp(d) for d in future_dates]
    divider = ctx_x[-1]

    # context: blue line + trend + 2sigma band
    ax1.plot(
        ctx_x,
        context_values,
        color=CLR["NORMAL"],
        lw=2,
        marker="o",
        ms=4,
        label="Illustrative context (source unverified)",
    )
    ax1.plot(ctx_x, trend_line, color="#aaaaaa", lw=1.5, ls="--", label="Linear trend")
    ax1.fill_between(
        ctx_x,
        trend_line - 2 * res_std,
        trend_line + 2 * res_std,
        alpha=0.15,
        color=CLR["NORMAL"],
        label="+/-2sigma band",
    )

    # context anomaly markers
    seen_ctx: set[str] = set()
    for rec in ctx_records:
        if rec["severity"] == "NORMAL":
            continue
        d = pd.Timestamp(rec["date"])
        v = rec["value"]
        sev = rec["severity"]
        lbl = f"Context {sev}" if sev not in seen_ctx else None
        seen_ctx.add(sev)
        ax1.scatter(d, v, marker="D", s=90, color=CLR[sev], zorder=6, label=lbl)
        ax1.annotate(
            f"z={rec['z_score']:+.1f}",
            (d, v),
            textcoords="offset points",
            xytext=(0, 9),
            fontsize=7.5,
            ha="center",
            color=CLR[sev],
        )

    # forecast section
    q10 = quant_fc[IDX_Q10]
    q20 = quant_fc[IDX_Q20]
    q80 = quant_fc[IDX_Q80]
    q90 = quant_fc[IDX_Q90]

    ax1.plot(fut_x, future_values, "k--", lw=1.5, label="Synthetic future (truth)")
    ax1.plot(
        fut_x,
        point_fc,
        color=CLR["CRITICAL"],
        lw=2,
        marker="s",
        ms=4,
        label="TimesFM point forecast",
    )
    ax1.fill_between(fut_x, q10, q90, alpha=0.15, color=CLR["CRITICAL"], label="Nominal 80% PI")
    ax1.fill_between(fut_x, q20, q80, alpha=0.25, color=CLR["CRITICAL"], label="Nominal 60% PI")

    seen_fc: set[str] = set()
    for i, rec in enumerate(fc_records):
        if rec["severity"] == "NORMAL":
            continue
        d = pd.Timestamp(rec["date"])
        v = rec["actual"]
        sev = rec["severity"]
        mk = "X" if sev == "CRITICAL" else "^"
        lbl = f"Forecast {sev}" if sev not in seen_fc else None
        seen_fc.add(sev)
        ax1.scatter(d, v, marker=mk, s=100, color=CLR[sev], zorder=6, label=lbl)

    ax1.axvline(divider, color="#555555", lw=1.5, ls=":")
    ax1.text(
        divider,
        ax1.get_ylim()[1] if ax1.get_ylim()[1] != 0 else 1.5,
        "  <- Context | Forecast ->",
        fontsize=8.5,
        color="#555555",
        style="italic",
        va="top",
    )

    ax1.annotate(
        "Context: D = Z-score anomaly | Forecast: X = CRITICAL, ^ = WARNING",
        xy=(0.01, 0.04),
        xycoords="axes fraction",
        fontsize=8,
        bbox=dict(boxstyle="round", fc="white", ec="#cccccc", alpha=0.9),
    )

    ax1.set_ylabel("Temperature Anomaly (C)", fontsize=10)
    ax1.legend(ncol=2, fontsize=7.5, loc="upper left")
    ax1.grid(True, alpha=0.22)

    # -----------------------------------------------------------------------
    # Panel 2 — deviation bars across all 48 months
    # -----------------------------------------------------------------------
    all_labels: list[str] = []
    bar_colors: list[str] = []
    bar_heights: list[float] = []

    for rec in ctx_records:
        all_labels.append(rec["date"])
        bar_heights.append(rec["residual"])
        bar_colors.append(CLR[rec["severity"]])

    fc_deviations: list[float] = []
    for rec in fc_records:
        all_labels.append(rec["date"])
        dev = rec["actual"] - rec["forecast"]
        fc_deviations.append(dev)
        bar_heights.append(dev)
        bar_colors.append(CLR[rec["severity"]])

    xs = np.arange(len(all_labels))
    n_context = len(ctx_records)
    ax2.bar(xs[:n_context], bar_heights[:n_context], color=bar_colors[:n_context], alpha=0.8)
    ax2.bar(xs[n_context:], bar_heights[n_context:], color=bar_colors[n_context:], alpha=0.8)

    # threshold lines for context section only
    ax2.hlines(
        [2 * res_std, -2 * res_std], -0.5, n_context - 0.5, colors=CLR["NORMAL"], lw=1.2, ls="--"
    )
    ax2.hlines(
        [3 * res_std, -3 * res_std], -0.5, n_context - 0.5, colors=CLR["NORMAL"], lw=1.0, ls=":"
    )

    # PI bands for forecast section
    fc_xs = xs[n_context:]
    ax2.fill_between(
        fc_xs,
        q10 - point_fc,
        q90 - point_fc,
        alpha=0.12,
        color=CLR["CRITICAL"],
        step="mid",
    )
    ax2.fill_between(
        fc_xs,
        q20 - point_fc,
        q80 - point_fc,
        alpha=0.20,
        color=CLR["CRITICAL"],
        step="mid",
    )

    ax2.axvline(n_context - 0.5, color="#555555", lw=1.5, ls="--")
    ax2.axhline(0, color="black", lw=0.8, alpha=0.6)

    ax2.text(
        10,
        ax2.get_ylim()[0] * 0.85 if ax2.get_ylim()[0] < 0 else -0.05,
        "<- Context: delta from linear trend",
        fontsize=8,
        style="italic",
        color="#555555",
        ha="center",
    )
    ax2.text(
        41,
        ax2.get_ylim()[0] * 0.85 if ax2.get_ylim()[0] < 0 else -0.05,
        "Forecast: delta from TimesFM ->",
        fontsize=8,
        style="italic",
        color="#555555",
        ha="center",
    )

    tick_every = 3
    ax2.set_xticks(xs[::tick_every])
    ax2.set_xticklabels(all_labels[::tick_every], rotation=45, ha="right", fontsize=7)
    ax2.set_ylabel("Delta from expected (C)", fontsize=10)
    ax2.grid(True, alpha=0.22, axis="y")

    legend_patches = [
        mpatches.Patch(color=CLR["CRITICAL"], label="CRITICAL"),
        mpatches.Patch(color=CLR["WARNING"], label="WARNING"),
        mpatches.Patch(color=CLR["NORMAL"], label="Normal"),
    ]
    ax2.legend(handles=legend_patches, fontsize=8, loc="upper right")

    output_path = OUTPUT_DIR / "anomaly_detection.png"
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"\n  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    global OUTPUT_DIR
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    OUTPUT_DIR = args.output_dir
    print("=" * 68)
    print("  TIMESFM ANOMALY DETECTION - TWO-PHASE METHOD")
    print("=" * 68)

    # --- Load context data ---------------------------------------------------
    df, cols, _ = load_csv(str(DATA_FILE), "date", ["anomaly_c"], "MS")

    context_values = prepare_inputs(df, cols)[0]
    context_dates = [pd.Timestamp(d) for d in df["date"].tolist()]
    start_str = context_dates[0].strftime('%Y-%m') if not pd.isnull(context_dates[0]) else '?'
    end_str   = context_dates[-1].strftime('%Y-%m') if not pd.isnull(context_dates[-1]) else '?'
    print(f"\n  Context: {len(context_values)} months  ({start_str} - {end_str})")

    # --- Phase 1: context anomaly detection ----------------------------------
    ctx_records, trend_line, residuals, res_std = detect_context_anomalies(
        context_values, context_dates
    )
    ctx_critical = [r for r in ctx_records if r["severity"] == "CRITICAL"]
    ctx_warning = [r for r in ctx_records if r["severity"] == "WARNING"]
    print(f"\n  [Phase 1] Context anomalies (Z-score, sigma={res_std:.3f} C):")
    print(f"    CRITICAL (|Z|>={CRITICAL_Z}): {len(ctx_critical)}")
    for r in ctx_critical:
        print(f"      {r['date']}  {r['value']:+.3f} C  z={r['z_score']:+.2f}")
    print(f"    WARNING  (|Z|>={WARNING_Z}): {len(ctx_warning)}")
    for r in ctx_warning:
        print(f"      {r['date']}  {r['value']:+.3f} C  z={r['z_score']:+.2f}")

    # --- Load TimesFM --------------------------------------------------------
    run_preflight()
    model = load_model(horizon=HORIZON, nonnegative=False)
    point_out, quant_out = model.forecast(horizon=HORIZON, inputs=[context_values])
    point_out, quant_out = validate_forecast(point_out, quant_out, 1, HORIZON)
    point_fc = point_out[0]  # shape (HORIZON,)
    quant_fc = quant_out[0].T  # shape (10, HORIZON)

    # --- Build synthetic future + Phase 2 detection --------------------------
    future_values, injected = build_synthetic_future(context_values, HORIZON)
    last_date = context_dates[-1]
    future_dates = [last_date + pd.DateOffset(months=i + 1) for i in range(HORIZON)]

    fc_records = detect_forecast_anomalies(
        future_values, point_fc, quant_fc, future_dates, injected
    )
    fc_critical = [r for r in fc_records if r["severity"] == "CRITICAL"]
    fc_warning = [r for r in fc_records if r["severity"] == "WARNING"]

    print(f"\n  [Phase 2] Forecast anomalies (quantile PI, horizon={HORIZON} months):")
    print(f"    CRITICAL (outside 80% PI): {len(fc_critical)}")
    for r in fc_critical:
        print(
            f"      {r['date']}  actual={r['actual']:+.3f}  "
            f"fc={r['forecast']:+.3f}  injected={r['was_injected']}"
        )
    print(f"    WARNING  (outside 60% PI): {len(fc_warning)}")
    for r in fc_warning:
        print(
            f"      {r['date']}  actual={r['actual']:+.3f}  "
            f"fc={r['forecast']:+.3f}  injected={r['was_injected']}"
        )

    # --- Plot ----------------------------------------------------------------
    print("\n  Generating 2-panel visualization...")
    plot_results(
        context_dates,
        context_values,
        ctx_records,
        trend_line,
        residuals,
        res_std,
        future_dates,
        future_values,
        point_fc,
        quant_fc,
        fc_records,
    )

    # --- Save JSON -----------------------------------------------------------
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = {
        "method": "two_phase",
        "limitations": "Illustrative input; retrospective context fit and nominal forecast bands, not validated alarm severity",
        "context_method": "linear_detrend_zscore",
        "forecast_method": "quantile_prediction_intervals",
        "thresholds": {
            "critical_z": CRITICAL_Z,
            "warning_z": WARNING_Z,
            "pi_critical_pct": 80,
            "pi_warning_pct": 60,
        },
        "context_summary": {
            "total": len(ctx_records),
            "critical": len(ctx_critical),
            "warning": len(ctx_warning),
            "normal": len([r for r in ctx_records if r["severity"] == "NORMAL"]),
            "res_std": round(float(res_std), 5),
        },
        "forecast_summary": {
            "total": len(fc_records),
            "critical": len(fc_critical),
            "warning": len(fc_warning),
            "normal": len([r for r in fc_records if r["severity"] == "NORMAL"]),
        },
        "context_detections": ctx_records,
        "forecast_detections": fc_records,
    }
    json_path = OUTPUT_DIR / "anomaly_detection.json"
    with open(json_path, "w") as f:
        json.dump(out, f, indent=2)
    print(f"  Saved: {json_path}")

    print("\n" + "=" * 68)
    print("  SUMMARY")
    print("=" * 68)
    print(
        f"  Context  ({len(ctx_records)} months): "
        f"{len(ctx_critical)} CRITICAL, {len(ctx_warning)} WARNING"
    )
    print(
        f"  Forecast ({len(fc_records)} months): "
        f"{len(fc_critical)} CRITICAL, {len(fc_warning)} WARNING"
    )
    print("=" * 68)


if __name__ == "__main__":
    main()

````

<a id="resource-9593417a5cdec075"></a>

### `examples/covariates-forecasting/demo_covariates.py`

<!-- embedded-resource: {"path":"examples/covariates-forecasting/demo_covariates.py","encoding":"utf-8","bytes":19081,"sha256":"58a1a831a9f06ce63f8940fca87ec2c1557ad6251660ec957598db5138b83de2"} -->
````python
#!/usr/bin/env python3
"""Synthetic retail covariate generator and TimesFM 2.5 XReg recipe.

Plots show components used to generate the data, not estimated causal effects
or improved forecast accuracy. Default run generates data only, with no weights.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["text.parse_math"] = False
import numpy as np
import pandas as pd

EXAMPLE_DIR = Path(__file__).parent
OUTPUT_DIR = EXAMPLE_DIR / "output"

N_STORES = 3
CONTEXT_LEN = 24
HORIZON_LEN = 12
TOTAL_LEN = CONTEXT_LEN + HORIZON_LEN  # 36


def generate_sales_data() -> dict:
    """Generate synthetic retail sales data with covariate components stored separately.

    Returns a dict with:
      stores:     {store_id: {sales, config}}
      covariates: {price, promotion, holiday, week_of_year, store_type, region}
      components: {store_id: {base, price_effect, promo_effect, holiday_effect}}

    Components let us show 'what would sales look like without covariates?' --
    the gap between 'base' and 'sales' IS the covariate signal.

    BUG FIX v3: Previous versions had variable-shadowing where inner dict
    comprehension `{store_id: ... for store_id in stores}` overwrote the outer
    loop variable causing all stores to get identical covariate arrays.
    Fixed by accumulating per-store arrays separately before building covariate dict.
    """
    rng = np.random.default_rng(42)

    stores = {
        "store_A": {"type": "premium", "region": "urban", "base_sales": 1000},
        "store_B": {"type": "standard", "region": "suburban", "base_sales": 750},
        "store_C": {"type": "discount", "region": "rural", "base_sales": 500},
    }
    base_prices = {"store_A": 12.0, "store_B": 10.0, "store_C": 7.5}

    data: dict = {"stores": {}, "covariates": {}, "components": {}}

    prices_by_store: dict[str, np.ndarray] = {}
    promos_by_store: dict[str, np.ndarray] = {}
    holidays_by_store: dict[str, np.ndarray] = {}
    week_by_store: dict[str, np.ndarray] = {}

    for store_id, config in stores.items():
        bp = base_prices[store_id]
        weeks = np.arange(TOTAL_LEN)

        trend = config["base_sales"] * (1 + 0.005 * weeks)
        seasonality = 80 * np.sin(2 * np.pi * weeks / 52)
        noise = rng.normal(0, 40, TOTAL_LEN)
        base = (trend + seasonality + noise).astype(np.float32)

        price = (bp + rng.uniform(-0.5, 0.5, TOTAL_LEN)).astype(np.float32)
        price_effect = (-20 * (price - bp)).astype(np.float32)

        holidays = np.zeros(TOTAL_LEN, dtype=np.float32)
        for hw in [0, 11, 23, 35]:
            if hw < TOTAL_LEN:
                holidays[hw] = 1.0
        holiday_effect = (200 * holidays).astype(np.float32)

        promotion = rng.choice([0.0, 1.0], TOTAL_LEN, p=[0.8, 0.2]).astype(np.float32)
        promo_effect = (150 * promotion).astype(np.float32)

        week_of_year = (weeks % 52).astype(
            np.int32
        )

        sales = np.maximum(base + price_effect + holiday_effect + promo_effect, 50.0)

        data["stores"][store_id] = {"sales": sales, "config": config}
        data["components"][store_id] = {
            "base": base,
            "price_effect": price_effect,
            "promo_effect": promo_effect,
            "holiday_effect": holiday_effect,
        }

        prices_by_store[store_id] = price
        promos_by_store[store_id] = promotion
        holidays_by_store[store_id] = holidays
        week_by_store[store_id] = week_of_year

    data["covariates"] = {
        "price": prices_by_store,
        "promotion": promos_by_store,
        "holiday": holidays_by_store,
        "week_of_year": week_by_store,
        "store_type": {sid: stores[sid]["type"] for sid in stores},
        "region": {sid: stores[sid]["region"] for sid in stores},
    }
    return data


def create_visualization(data: dict) -> None:
    """
    2x2 figure -- ALL panels share x-axis = weeks 0-35.

    (0,0) Sales by store -- context solid, horizon dashed
    (0,1) Store A: actual vs baseline (no covariates), with event overlays showing uplift
    (1,0) Price covariate for all stores -- full 36 weeks including horizon
    (1,1) Covariate effect decomposition for Store A (stacked fill_between)

    Each panel has a conclusion annotation box explaining what the data shows.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    store_colors = {"store_A": "#1a56db", "store_B": "#057a55", "store_C": "#c03221"}
    weeks = np.arange(TOTAL_LEN)

    fig, axes = plt.subplots(
        2,
        2,
        figsize=(16, 11),
        sharex=True,
        gridspec_kw={"hspace": 0.42, "wspace": 0.32},
    )
    fig.suptitle(
        "Synthetic Retail Covariates -- Generator Components (No Forecast Executed)\n"
        "Shared x-axis: Week 0-23 = context (observed) | Week 24-35 = forecast horizon",
        fontsize=13,
        fontweight="bold",
        y=1.01,
    )

    def add_divider(ax, label_top=True):
        ax.axvline(CONTEXT_LEN - 0.5, color="#9ca3af", lw=1.3, ls="--", alpha=0.8)
        ax.axvspan(
            CONTEXT_LEN - 0.5, TOTAL_LEN - 0.5, alpha=0.06, color="grey", zorder=0
        )
        if label_top:
            ax.text(
                CONTEXT_LEN + 0.3,
                1.01,
                "<- horizon ->",
                transform=ax.get_xaxis_transform(),
                fontsize=7.5,
                color="#6b7280",
                style="italic",
            )

    # -- (0,0): Sales by Store ---------------------------------------------------
    ax = axes[0, 0]
    base_price_labels = {"store_A": "$12", "store_B": "$10", "store_C": "$7.50"}
    for sid, store_data in data["stores"].items():
        sales = store_data["sales"]
        c = store_colors[sid]
        lbl = f"{sid} ({store_data['config']['type']}, {base_price_labels[sid]} base)"
        ax.plot(
            weeks[:CONTEXT_LEN],
            sales[:CONTEXT_LEN],
            color=c,
            lw=2,
            marker="o",
            ms=3,
            label=lbl,
        )
        ax.plot(
            weeks[CONTEXT_LEN:],
            sales[CONTEXT_LEN:],
            color=c,
            lw=1.5,
            ls="--",
            marker="o",
            ms=3,
            alpha=0.6,
        )
    add_divider(ax)
    ax.set_ylabel("Weekly Sales (units)", fontsize=10)
    ax.set_title("Sales by Store", fontsize=11, fontweight="bold")
    ax.legend(fontsize=7.5, loc="upper left")
    ax.grid(True, alpha=0.22)
    ratio = (
        data["stores"]["store_A"]["sales"][:CONTEXT_LEN].mean()
        / data["stores"]["store_C"]["sales"][:CONTEXT_LEN].mean()
    )
    ax.annotate(
        f"Store A earns {ratio:.1f}x Store C\n(premium vs discount pricing)\n"
        f"Generator assigns different store baselines",
        xy=(0.97, 0.05),
        xycoords="axes fraction",
        ha="right",
        fontsize=8,
        bbox=dict(boxstyle="round", fc="#fffbe6", ec="#d4a017", alpha=0.95),
    )

    # -- (0,1): Store A actual vs baseline ---------------------------------------
    ax = axes[0, 1]
    comp_A = data["components"]["store_A"]
    sales_A = data["stores"]["store_A"]["sales"]
    base_A = comp_A["base"]
    promo_A = data["covariates"]["promotion"]["store_A"]
    holiday_A = data["covariates"]["holiday"]["store_A"]

    ax.plot(
        weeks[:CONTEXT_LEN],
        base_A[:CONTEXT_LEN],
        color="#9ca3af",
        lw=1.8,
        ls="--",
        label="Baseline (no covariates)",
    )
    ax.fill_between(
        weeks[:CONTEXT_LEN],
        base_A[:CONTEXT_LEN],
        sales_A[:CONTEXT_LEN],
        where=(sales_A[:CONTEXT_LEN] > base_A[:CONTEXT_LEN]),
        alpha=0.35,
        color="#22c55e",
        label="Covariate uplift",
    )
    ax.fill_between(
        weeks[:CONTEXT_LEN],
        sales_A[:CONTEXT_LEN],
        base_A[:CONTEXT_LEN],
        where=(sales_A[:CONTEXT_LEN] < base_A[:CONTEXT_LEN]),
        alpha=0.30,
        color="#ef4444",
        label="Price suppression",
    )
    ax.plot(
        weeks[:CONTEXT_LEN],
        sales_A[:CONTEXT_LEN],
        color=store_colors["store_A"],
        lw=2,
        label="Actual sales (Store A)",
    )

    for w in range(CONTEXT_LEN):
        if holiday_A[w] > 0:
            ax.axvspan(w - 0.45, w + 0.45, alpha=0.22, color="darkorange", zorder=0)
    promo_weeks = [w for w in range(CONTEXT_LEN) if promo_A[w] > 0]
    if promo_weeks:
        ax.scatter(
            promo_weeks,
            sales_A[promo_weeks],
            marker="^",
            color="#16a34a",
            s=70,
            zorder=6,
            label="Promotion week",
        )

    add_divider(ax)
    ax.set_ylabel("Weekly Sales (units)", fontsize=10)
    ax.set_title(
        "Store A -- Actual vs Baseline (No Covariates)", fontsize=11, fontweight="bold"
    )
    ax.legend(fontsize=7.5, loc="upper left", ncol=2)
    ax.grid(True, alpha=0.22)

    hm = holiday_A[:CONTEXT_LEN] > 0
    pm = promo_A[:CONTEXT_LEN] > 0
    h_lift = (
        (sales_A[:CONTEXT_LEN][hm] - base_A[:CONTEXT_LEN][hm]).mean() if hm.any() else 0
    )
    p_lift = (
        (sales_A[:CONTEXT_LEN][pm] - base_A[:CONTEXT_LEN][pm]).mean() if pm.any() else 0
    )
    ax.annotate(
        f"Holiday weeks: +{h_lift:.0f} units avg\n"
        f"Promotion weeks: +{p_lift:.0f} units avg\n"
        f"Future event schedules must be known for XReg",
        xy=(0.97, 0.05),
        xycoords="axes fraction",
        ha="right",
        fontsize=8,
        bbox=dict(boxstyle="round", fc="#fffbe6", ec="#d4a017", alpha=0.95),
    )

    # -- (1,0): Price covariate -- full 36 weeks ---------------------------------
    ax = axes[1, 0]
    for sid in data["stores"]:
        ax.plot(
            weeks,
            data["covariates"]["price"][sid],
            color=store_colors[sid],
            lw=2,
            label=sid,
            alpha=0.85,
        )
    add_divider(ax, label_top=False)
    ax.set_xlabel("Week", fontsize=10)
    ax.set_ylabel("Price ($)", fontsize=10)
    ax.set_title(
        "Price Covariate -- Context + Forecast Horizon", fontsize=11, fontweight="bold"
    )
    ax.legend(fontsize=8, loc="upper right")
    ax.grid(True, alpha=0.22)
    ax.annotate(
        "Prices are planned -- known for forecast horizon\n"
        "Generator coefficient: +$1 -> -20 units\n"
        "Store A ($12) consistently more expensive than C ($7.50)",
        xy=(0.97, 0.05),
        xycoords="axes fraction",
        ha="right",
        fontsize=8,
        bbox=dict(boxstyle="round", fc="#fffbe6", ec="#d4a017", alpha=0.95),
    )

    # -- (1,1): Covariate effect decomposition -----------------------------------
    ax = axes[1, 1]
    pe = comp_A["price_effect"]
    pre = comp_A["promo_effect"]
    he = comp_A["holiday_effect"]

    ax.fill_between(
        weeks,
        0,
        pe,
        alpha=0.65,
        color="steelblue",
        step="mid",
        label=f"Price effect (max +/-{np.abs(pe).max():.0f} units)",
    )
    ax.fill_between(
        weeks,
        pe,
        pe + pre,
        alpha=0.70,
        color="#22c55e",
        step="mid",
        label="Promotion effect (+150 units)",
    )
    ax.fill_between(
        weeks,
        pe + pre,
        pe + pre + he,
        alpha=0.70,
        color="darkorange",
        step="mid",
        label="Holiday effect (+200 units)",
    )
    total = pe + pre + he
    ax.plot(weeks, total, "k-", lw=1.5, alpha=0.75, label="Total covariate effect")
    ax.axhline(0, color="black", lw=0.9, alpha=0.6)
    add_divider(ax, label_top=False)
    ax.set_xlabel("Week", fontsize=10)
    ax.set_ylabel("Effect on sales (units)", fontsize=10)
    ax.set_title(
        "Store A -- Covariate Effect Decomposition", fontsize=11, fontweight="bold"
    )
    ax.legend(fontsize=7.5, loc="upper right")
    ax.grid(True, alpha=0.22, axis="y")
    ax.annotate(
        f"Holidays (+200) and promotions (+150) dominate\n"
        f"Price effect (+/-{np.abs(pe).max():.0f} units) is minor by comparison\n"
        f"These effects were assigned by the generator",
        xy=(0.97, 0.55),
        xycoords="axes fraction",
        ha="right",
        fontsize=8,
        bbox=dict(boxstyle="round", fc="#fffbe6", ec="#d4a017", alpha=0.95),
    )

    tick_pos = list(range(0, TOTAL_LEN, 4))
    for row in [0, 1]:
        for col in [0, 1]:
            axes[row, col].set_xticks(tick_pos)

    output_path = OUTPUT_DIR / "covariates_data.png"
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"\n Saved visualization: {output_path}")


def build_covariates(data: dict) -> dict:
    """Keep store order identical across target and full-length feature arrays."""
    ids = list(data["stores"])
    return {
        "inputs": [data["stores"][sid]["sales"][:CONTEXT_LEN].copy() for sid in ids],
        "dynamic_numerical_covariates": {
            name: [data["covariates"][name][sid].copy() for sid in ids]
            for name in ("price", "promotion", "holiday")
        },
        "static_categorical_covariates": {
            "store_type": [data["covariates"]["store_type"][sid] for sid in ids]
        },
    }


def demonstrate_api() -> None:
    print("""
# CPU XReg requires timesfm[torch]==3.0.2, jax and scikit-learn.
# Run preflight, then load the 2.5 model via forecast_csv.load_model with
# return_backcast=True, nonnegative=False, horizon=HORIZON_LEN.
# `data` comes from generate_sales_data(); future schedules are assumed known.
# point_list, quantile_list = model.forecast_with_covariates(
#     **build_covariates(data), xreg_mode="xreg + timesfm", ridge=1.0,
#     force_on_cpu=True,
# )
# point_list[i].shape == (12,); quantile_list[i].shape == (12,10)
# This generator does not execute the pretrained call or evaluate accuracy.
""")


def explain_xreg_modes() -> None:
    print('"xreg + timesfm": regression on targets, then TimesFM on residuals (default).')
    print('"timesfm + xreg": TimesFM first, then regression on backcast residuals.')
    print('Both need return_backcast=True; second mode needs context >32 points.')


def main() -> None:
    global OUTPUT_DIR
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    OUTPUT_DIR = args.output_dir
    print("=" * 70)
    print("  TIMESFM COVARIATES (XREG) EXAMPLE")
    print("=" * 70)

    print("\n Generating synthetic retail sales data...")
    data = generate_sales_data()

    print(f"   Stores:         {list(data['stores'].keys())}")
    print(f"   Context length: {CONTEXT_LEN} weeks")
    print(f"   Horizon length: {HORIZON_LEN} weeks")
    print(f"   Covariates:     {list(data['covariates'].keys())}")

    demonstrate_api()
    explain_xreg_modes()

    print("\n Creating 2x2 visualization (shared x-axis)...")
    create_visualization(data)

    print("\n Saving output data...")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    records = []
    for store_id, store_data in data["stores"].items():
        for i in range(TOTAL_LEN):
            records.append(
                {
                    "store_id": store_id,
                    "week": i,
                    "split": "context" if i < CONTEXT_LEN else "horizon",
                    "sales": round(float(store_data["sales"][i]), 2),
                    "base_sales": round(
                        float(data["components"][store_id]["base"][i]), 2
                    ),
                    "price": round(float(data["covariates"]["price"][store_id][i]), 4),
                    "price_effect": round(
                        float(data["components"][store_id]["price_effect"][i]), 2
                    ),
                    "promotion": int(data["covariates"]["promotion"][store_id][i]),
                    "holiday": int(data["covariates"]["holiday"][store_id][i]),
                    "week_of_year": int(data["covariates"]["week_of_year"][store_id][i]),
                    "store_type": data["covariates"]["store_type"][store_id],
                    "region": data["covariates"]["region"][store_id],
                }
            )

    df = pd.DataFrame(records)
    csv_path = OUTPUT_DIR / "sales_with_covariates.csv"
    df.to_csv(csv_path, index=False)
    print(f"   Saved: {csv_path}  ({len(df)} rows x {len(df.columns)} cols)")

    metadata = {
        "description": "Synthetic retail sales data with covariates for TimesFM XReg demo",
        "note_on_real_data": (
            "For real datasets (e.g., Kaggle Rossmann Store Sales), download to "
            "tempfile.mkdtemp() -- do NOT commit to this repo."
        ),
        "stores": {
            sid: {
                **sdata["config"],
                "mean_sales_context": round(
                    float(sdata["sales"][:CONTEXT_LEN].mean()), 1
                ),
            }
            for sid, sdata in data["stores"].items()
        },
        "dimensions": {
            "context_length": CONTEXT_LEN,
            "horizon_length": HORIZON_LEN,
            "total_length": TOTAL_LEN,
            "num_stores": N_STORES,
            "csv_rows": len(df),
        },
        "covariates": {
            "dynamic_numerical": ["price"],
            "dynamic_categorical": ["promotion", "holiday", "week_of_year"],
            "static_categorical": ["store_type", "region"],
        },
        "effect_magnitudes": {
            "holiday": "+200 units per holiday week",
            "promotion": "+150 units per promotion week",
            "price": "-20 units per $1 above base price",
        },
        "xreg_modes": {
            "xreg + timesfm": "TimesFM on regression residuals (default)",
            "timesfm + xreg": "Regression on TimesFM backcast residuals",
        },
        "bug_fixes_history": [
            "v1: Variable-shadowing -- all stores had identical covariates",
            "v2: Fixed shadowing; CONTEXT_LEN 48->24",
            "v3: Added component decomposition (base, price/promo/holiday effects); 2x2 sharex viz",
        ],
    }

    meta_path = OUTPUT_DIR / "covariates_metadata.json"
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"   Saved: {meta_path}")

    print("\n" + "=" * 70)
    print("  COVARIATES EXAMPLE COMPLETE")
    print("=" * 70)
    print("""
Key points:
  1. Requires package3.0.2 + TimesFM2.5 + JAX/scikit-learn for actual inference
  2. Dynamic covariates need values for BOTH context AND horizon (future must be known!)
  3. Static covariates: one value per series (store_type, region)
  4. All 4 visualization panels share the same week x-axis (0-35)
  5. Effect decomposition shows holidays/promotions dominate over price variation

Output files:
  output/covariates_data.png         -- 2x2 visualization with conclusions
  output/sales_with_covariates.csv   -- 108-row compact dataset
  output/covariates_metadata.json    -- metadata + effect magnitudes
""")


if __name__ == "__main__":
    main()

````

<a id="resource-c1dd06bb7faed19a"></a>

### `examples/global-temperature/README.md`

<!-- embedded-resource: {"path":"examples/global-temperature/README.md","encoding":"utf-8","bytes":1768,"sha256":"85d4dc8a83b6710bb0849b194340ae925df004ae14621a6369e9f0b68262a651"} -->
````markdown
# Illustrative temperature-shaped forecast

The small bundled CSV has no recorded retrieval/revision provenance. It is
retained as illustrative numerical input, not as verified NASA GISTEMP or NOAA
observations. No claim about 2025 climate, a cooling trend or an anomalous
September is justified from this example. Use a cited versioned authoritative
data release for scientific analysis.

The scripts now use the Apache-licensed 2.5 checkpoint with package 3.0.2 and
correct deciles: mean at index 0, q10..q90 at 1..9, nominal 80%/60% bands.
Old generated CSV/JSON/PNG/GIF/HTML outputs were removed. New output requires
explicit regeneration; no pretrained inference was executed in this refresh.

From the skill root, after installing dependencies and checking resources:

```bash
python examples/global-temperature/run_forecast.py --output-dir /tmp/timesfm-demo
python examples/global-temperature/visualize_forecast.py --output-dir /tmp/timesfm-demo
python examples/global-temperature/generate_animation_data.py --output-dir /tmp/timesfm-demo
python examples/global-temperature/generate_gif.py --output-dir /tmp/timesfm-demo
python examples/global-temperature/generate_html.py --output-dir /tmp/timesfm-demo
```

Animations forecast from each prefix only. All-history/final-forecast background
layers are labeled retrospective references and are never model inputs. Band
axes use all steps, avoiding clipping wider early forecasts. New-schema checks
reject old unvalidated animation/forecast JSON rather than silently relabel it.
The HTML embeds data but loads pinned Chart.js from a CDN, so it needs network
access and is not a self-contained offline artifact. Its interpolation is linear
to avoid suggesting extra forecast structure between monthly observations.

````

<a id="resource-651333cbaddf8f6a"></a>

### `examples/global-temperature/generate_animation_data.py`

<!-- embedded-resource: {"path":"examples/global-temperature/generate_animation_data.py","encoding":"utf-8","bytes":2665,"sha256":"68aedbe20bcdb6ae737a88f36e0152b115acd62955fe95735c0b0f19511738ea"} -->
````python
#!/usr/bin/env python3
"""Generate successive-origin forecasts using only each origin's history."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from forecast_csv import MODEL_ID, MODEL_REVISION, load_csv, load_model, prepare_inputs, run_preflight, validate_forecast

INPUT_FILE = Path(__file__).parent / "temperature_anomaly.csv"


def run(output_dir: Path, min_context: int = 12, final_horizon: int = 12):
    df, cols, _ = load_csv(str(INPUT_FILE), "date", ["anomaly_c"], "MS")
    values = prepare_inputs(df, cols)[0]
    if not 1 <= min_context <= len(values) or final_horizon < 1:
        raise ValueError("invalid minimum context or final horizon")
    total = len(values) + final_horizon
    run_preflight()
    model = load_model(horizon=total - min_context, nonnegative=False)
    steps = []
    for n in range(min_context, len(values) + 1):
        horizon = total - n
        point, q = model.forecast(horizon=horizon, inputs=[values[:n].copy()])
        point, q = validate_forecast(point, q, 1, horizon)
        future = pd.date_range(df.date.iloc[n - 1], periods=horizon + 1, freq="MS")[1:]
        steps.append({"step": len(steps) + 1, "n_points": n, "horizon": horizon,
                      "last_historical_date": df.date.iloc[n - 1].strftime("%Y-%m"),
                      "historical_dates": df.date.iloc[:n].dt.strftime("%Y-%m").tolist(),
                      "historical_values": values[:n].tolist(), "forecast_dates": future.strftime("%Y-%m").tolist(),
                      "point_forecast": point[0].tolist(),
                      **{f"q{i * 10}": q[0, :, i].tolist() for i in (1, 2, 8, 9)}})
    payload = {"schema_version": "2.5-deciles-v1",
               "metadata": {"model": MODEL_ID, "revision": MODEL_REVISION,
                            "data_source": "Illustrative values; provenance unverified", "total_steps": len(steps)},
               "actual_data": {"dates": df.date.dt.strftime("%Y-%m").tolist(), "values": values.tolist()},
               "animation_steps": steps}
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "animation_data.json").write_text(json.dumps(payload, indent=2, allow_nan=False), encoding="utf-8")
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--min-context", type=int, default=12)
    args = parser.parse_args()
    run(args.output_dir, args.min_context)


if __name__ == "__main__":
    main()

````

<a id="resource-b2b2df96a9951713"></a>

### `examples/global-temperature/generate_gif.py`

<!-- embedded-resource: {"path":"examples/global-temperature/generate_gif.py","encoding":"utf-8","bytes":7332,"sha256":"0e5d0d0cdc3c41e90ac442db307b534b933301bee635b2a0dd0fc14898c2c355"} -->
````python
#!/usr/bin/env python3
"""
Generate animated GIF showing forecast evolution.

Creates a GIF animation showing how the TimesFM forecast changes
as more historical data points are added. Shows the full actual data as a background layer.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd
from PIL import Image

# Configuration
EXAMPLE_DIR = Path(__file__).parent
DATA_FILE = EXAMPLE_DIR / "output" / "animation_data.json"
OUTPUT_FILE = EXAMPLE_DIR / "output" / "forecast_animation.gif"
DURATION_MS = 500  # Time per frame in milliseconds


def create_frame(
    ax,
    step_data: dict,
    actual_data: dict,
    final_forecast: dict,
    total_steps: int,
    x_min,
    x_max,
    y_min,
    y_max,
) -> None:
    """Create a single frame of the animation with fixed axes."""
    ax.clear()

    # Parse dates
    historical_dates = pd.to_datetime(step_data["historical_dates"])
    forecast_dates = pd.to_datetime(step_data["forecast_dates"])
    
    # Get final forecast dates for full extent
    final_forecast_dates = pd.to_datetime(final_forecast["forecast_dates"])
    
    # All actual dates for full background
    all_actual_dates = pd.to_datetime(actual_data["dates"])
    all_actual_values = np.array(actual_data["values"])

    # ========== BACKGROUND LAYER: Full actual data (faded) ==========
    ax.plot(
        all_actual_dates,
        all_actual_values,
        color="#9ca3af",
        linewidth=1,
        marker="o",
        markersize=2,
        alpha=0.3,
        label="Full history (retrospective reference)",
        zorder=1,
    )
    
    # ========== BACKGROUND LAYER: Final forecast (faded) ==========
    ax.plot(
        final_forecast_dates,
        final_forecast["point_forecast"],
        color="#fca5a5",
        linewidth=1,
        linestyle="--",
        marker="s",
        markersize=2,
        alpha=0.3,
        label="Final forecast",
        zorder=2,
    )

    # ========== FOREGROUND LAYER: Historical data used (bright) ==========
    ax.plot(
        historical_dates,
        step_data["historical_values"],
        color="#3b82f6",
        linewidth=2.5,
        marker="o",
        markersize=5,
        label="Data used",
        zorder=10,
    )

    # ========== FOREGROUND LAYER: Current forecast (bright) ==========
    # Nominal 80% PI (outer)
    ax.fill_between(
        forecast_dates,
        step_data["q10"],
        step_data["q90"],
        alpha=0.15,
        color="#ef4444",
        zorder=5,
        label="Nominal 80% PI",
    )
    
    # Nominal 60% PI (inner)
    ax.fill_between(
        forecast_dates,
        step_data["q20"],
        step_data["q80"],
        alpha=0.25,
        color="#ef4444",
        zorder=6,
        label="Nominal 60% PI",
    )
    
    # Forecast line
    ax.plot(
        forecast_dates,
        step_data["point_forecast"],
        color="#ef4444",
        linewidth=2.5,
        marker="s",
        markersize=5,
        label="Forecast",
        zorder=7,
    )

    # ========== Vertical line at forecast boundary ==========
    ax.axvline(
        x=historical_dates[-1],
        color="#6b7280",
        linestyle="--",
        linewidth=1.5,
        alpha=0.7,
        zorder=8,
    )

    # ========== Formatting ==========
    ax.set_xlabel("Date", fontsize=11)
    ax.set_ylabel("Temperature Anomaly (°C)", fontsize=11)
    ax.set_title(
        f"TimesFM Forecast Evolution\n"
        f"Step {step_data['step']}/{total_steps}: {step_data['n_points']} points → "
        f"forecast from {step_data['last_historical_date']}",
        fontsize=13,
        fontweight="bold",
    )
    
    ax.grid(True, alpha=0.3, zorder=0)
    ax.legend(loc="upper left", fontsize=8, ncol=2)
    
    # FIXED AXES - same for all frames
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    
    # Format x-axis
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha="right")


def main() -> None:
    global DATA_FILE, OUTPUT_FILE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    DATA_FILE = args.output_dir / "animation_data.json"
    OUTPUT_FILE = args.output_dir / "forecast_animation.gif"
    print("=" * 60)
    print("  GENERATING ANIMATED GIF")
    print("=" * 60)
    
    # Load data
    with open(DATA_FILE) as f:
        data = json.load(f)
    if data.get("schema_version") != "2.5-deciles-v1":
        raise ValueError("Regenerate legacy animation data with corrected quantile mapping")
    
    total_steps = len(data["animation_steps"])
    print(f"\nData: Total frames: {total_steps}")
    
    # Get the final forecast step for reference
    final_forecast = data["animation_steps"][-1]
    
    # Calculate fixed axis extents from ALL data
    all_actual_dates = pd.to_datetime(data["actual_data"]["dates"])
    all_actual_values = np.array(data["actual_data"]["values"])
    
    final_forecast_dates = pd.to_datetime(final_forecast["forecast_dates"])
    final_forecast_values = np.array(final_forecast["point_forecast"])
    
    # X-axis: from first actual date to last forecast date
    x_min = all_actual_dates[0]
    x_max = final_forecast_dates[-1]
    
    # Y-axis: min/max across all actual + all forecasts with CIs
    all_forecast_q10 = np.array(final_forecast["q10"])
    all_forecast_q90 = np.array(final_forecast["q90"])
    
    all_values = np.concatenate([all_actual_values] + [
        np.asarray(step[key]) for step in data["animation_steps"]
        for key in ("point_forecast", "q10", "q90")
    ])
    y_min = all_values.min() - 0.05
    y_max = all_values.max() + 0.05
    
    print(f"   X-axis: {x_min.strftime('%Y-%m')} to {x_max.strftime('%Y-%m')}")
    print(f"   Y-axis: {y_min:.2f}°C to {y_max:.2f}°C")
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Generate frames
    frames = []
    
    for i, step in enumerate(data["animation_steps"]):
        print(f"   Frame {i + 1}/{total_steps}...")
        
        create_frame(
            ax,
            step,
            data["actual_data"],
            final_forecast,
            total_steps,
            x_min,
            x_max,
            y_min,
            y_max,
        )
        
        # Save frame to buffer
        fig.tight_layout()
        fig.canvas.draw()
        
        # Convert to PIL Image
        buf = fig.canvas.buffer_rgba()
        width, height = fig.canvas.get_width_height()
        img = Image.frombytes("RGBA", (width, height), buf)
        frames.append(img.convert("RGB"))
    
    plt.close()
    
    # Save as GIF
    print(f"\nSaving GIF: {OUTPUT_FILE}")
    frames[0].save(
        OUTPUT_FILE,
        save_all=True,
        append_images=frames[1:],
        duration=DURATION_MS,
        loop=0,  # Loop forever
    )
    
    # Get file size
    size_kb = OUTPUT_FILE.stat().st_size / 1024
    print(f"   File size: {size_kb:.1f} KB")
    print(f"\n[OK] Done!")


if __name__ == "__main__":
    main()

````

<a id="resource-c9de6ac83577f5d8"></a>

### `examples/global-temperature/generate_html.py`

<!-- embedded-resource: {"path":"examples/global-temperature/generate_html.py","encoding":"utf-8","bytes":21918,"sha256":"f4f6004450e0808c9bda4187fc0ffbb1f997425c366389350b596376197983f1"} -->
````python
#!/usr/bin/env python3
"""
Generate a data-embedded HTML file with embedded animation data.

This creates a single HTML file that can be opened directly in any browser
without needing a server or external JSON file (CORS-safe).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

EXAMPLE_DIR = Path(__file__).parent
DATA_FILE = EXAMPLE_DIR / "output" / "animation_data.json"
OUTPUT_FILE = EXAMPLE_DIR / "output" / "interactive_forecast.html"


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TimesFM Interactive Forecast Animation</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.5.1/dist/chart.umd.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #e0e0e0;
            padding: 20px;
        }}
        
        .container {{ max-width: 1200px; margin: 0 auto; }}
        
        header {{ text-align: center; margin-bottom: 30px; }}
        
        h1 {{
            font-size: 2rem;
            margin-bottom: 10px;
            background: linear-gradient(90deg, #60a5fa, #a78bfa);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        
        .subtitle {{ color: #9ca3af; font-size: 1.1rem; }}
        
        .chart-container {{
            background: rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
        }}
        
        #chart {{ width: 100% !important; height: 450px !important; }}
        
        .controls {{
            display: flex;
            flex-direction: column;
            gap: 20px;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            padding: 20px;
        }}
        
        .slider-container {{ display: flex; flex-direction: column; gap: 10px; }}
        
        .slider-label {{ display: flex; justify-content: space-between; align-items: center; }}
        .slider-label span {{ font-size: 0.9rem; color: #9ca3af; }}
        .slider-label .value {{ font-weight: 600; color: #60a5fa; font-size: 1.1rem; }}
        
        input[type="range"] {{
            width: 100%; height: 8px; border-radius: 4px;
            background: #374151; outline: none; -webkit-appearance: none;
        }}
        
        input[type="range"]::-webkit-slider-thumb {{
            -webkit-appearance: none;
            width: 24px; height: 24px; border-radius: 50%;
            background: linear-gradient(135deg, #60a5fa, #a78bfa);
            cursor: pointer;
            box-shadow: 0 2px 10px rgba(96, 165, 250, 0.5);
        }}
        
        .buttons {{ display: flex; gap: 10px; flex-wrap: wrap; }}
        
        button {{
            flex: 1; min-width: 100px;
            padding: 12px 20px;
            border: none; border-radius: 8px;
            font-size: 1rem; font-weight: 600;
            cursor: pointer; transition: all 0.2s ease;
        }}
        
        .btn-primary {{
            background: linear-gradient(135deg, #60a5fa, #a78bfa);
            color: white;
        }}
        .btn-primary:hover {{ transform: translateY(-2px); box-shadow: 0 4px 15px rgba(96, 165, 250, 0.4); }}
        
        .btn-secondary {{ background: #374151; color: #e0e0e0; }}
        .btn-secondary:hover {{ background: #4b5563; }}
        
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }}
        
        .stat-card {{
            background: rgba(255, 255, 255, 0.05);
            border-radius: 12px;
            padding: 15px;
            text-align: center;
        }}
        .stat-card .label {{ font-size: 0.8rem; color: #9ca3af; margin-bottom: 5px; }}
        .stat-card .value {{ font-size: 1.3rem; font-weight: 600; color: #60a5fa; }}
        
        .legend {{
            display: flex;
            justify-content: center;
            gap: 20px;
            flex-wrap: wrap;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid rgba(255, 255, 255, 0.1);
        }}
        
        .legend-item {{ display: flex; align-items: center; gap: 8px; font-size: 0.85rem; }}
        .legend-color {{ width: 16px; height: 16px; border-radius: 4px; }}
        
        footer {{
            text-align: center;
            margin-top: 30px;
            color: #6b7280;
            font-size: 0.9rem;
        }}
        footer a {{ color: #60a5fa; text-decoration: none; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>TimesFM Forecast Evolution</h1>
            <p class="subtitle">Watch the forecast evolve as more data is added — successive historical origins; illustrative input, uncalibrated bands</p>
        </header>
        
        <div class="chart-container">
            <canvas id="chart"></canvas>
        </div>
        
        <div class="controls">
            <div class="slider-container">
                <div class="slider-label">
                    <span>Data Points Used</span>
                    <span class="value" id="points-value">12 / 36</span>
                </div>
                <input type="range" id="slider" min="0" max="24" value="0" step="1">
                <div class="slider-label">
                    <span>2022-01</span>
                    <span id="date-end">Using data through 2022-12</span>
                </div>
            </div>
            
            <div class="buttons">
                <button class="btn-primary" id="play-btn">▶ Play</button>
                <button class="btn-secondary" id="reset-btn">↺ Reset</button>
            </div>
            
            <div class="stats">
                <div class="stat-card">
                    <div class="label">Forecast Mean</div>
                    <div class="value" id="stat-mean">0.86°C</div>
                </div>
                <div class="stat-card">
                    <div class="label">Forecast Horizon</div>
                    <div class="value" id="stat-horizon">36 months</div>
                </div>
                <div class="stat-card">
                    <div class="label">Forecast Max</div>
                    <div class="value" id="stat-max">--</div>
                </div>
                <div class="stat-card">
                    <div class="label">Forecast Min</div>
                    <div class="value" id="stat-min">--</div>
                </div>
            </div>
            
            <div class="legend">
                <div class="legend-item">
                    <div class="legend-color" style="background: #9ca3af;"></div>
                    <span>Full history (retrospective reference)</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background: #fca5a5;"></div>
                    <span>Final Forecast (reference)</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background: #3b82f6;"></div>
                    <span>Data Used</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background: #ef4444;"></div>
                    <span>Current Forecast</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background: rgba(239, 68, 68, 0.25);"></div>
                    <span>Nominal 80% and 60% PI</span>
                </div>
            </div>
        </div>
        
        <footer>
            <p>TimesFM 2.5 (200M) PyTorch • <a href="https://github.com/google-research/timesfm">Google Research</a></p>
        </footer>
    </div>

    <script>
        // Embedded animation data (no external fetch needed)
        const animationData = {data_json};
        
        let chart = null;
        let isPlaying = false;
        let playInterval = null;
        let currentStep = 0;

        // Fixed axis extents
        let allDates = [];
        let yMin = 0.7;
        let yMax = 1.55;

        function initChart() {{
            const ctx = document.getElementById('chart').getContext('2d');
            
            // Calculate fixed extents
            const finalStep = animationData.animation_steps[animationData.animation_steps.length - 1];
            allDates = [
                ...animationData.actual_data.dates,
                ...finalStep.forecast_dates
            ];
            
            // Y extent from all values
            const allValues = [
                ...animationData.actual_data.values,
                ...animationData.animation_steps.flatMap(step => [...step.point_forecast, ...step.q10, ...step.q90])
            ];
            yMin = Math.min(...allValues) - 0.05;
            yMax = Math.max(...allValues) + 0.05;
            
            chart = new Chart(ctx, {{
                type: 'line',
                data: {{
                    labels: allDates,
                    datasets: [
                        {{
                            label: 'All Observed',
                            data: animationData.actual_data.values.map((v, i) => ({{x: animationData.actual_data.dates[i], y: v}})),
                            borderColor: '#9ca3af',
                            borderWidth: 1,
                            pointRadius: 2,
                            pointBackgroundColor: '#9ca3af',
                            fill: false,
                            tension: 0,
                            order: 1,
                        }},
                        {{
                            label: 'Final Forecast',
                            data: [...Array(animationData.actual_data.dates.length).fill(null), ...finalStep.point_forecast],
                            borderColor: '#fca5a5',
                            borderWidth: 1,
                            borderDash: [4, 4],
                            pointRadius: 2,
                            pointBackgroundColor: '#fca5a5',
                            fill: false,
                            tension: 0,
                            order: 2,
                        }},
                        {{
                            label: 'Data Used',
                            data: [],
                            borderColor: '#3b82f6',
                            backgroundColor: 'rgba(59, 130, 246, 0.1)',
                            borderWidth: 2.5,
                            pointRadius: 4,
                            pointBackgroundColor: '#3b82f6',
                            fill: false,
                            tension: 0,
                            order: 10,
                        }},
                        {{
                            label: 'Nominal 80% PI Lower',
                            data: [],
                            borderColor: 'transparent',
                            backgroundColor: 'rgba(239, 68, 68, 0.08)',
                            fill: '+1',
                            pointRadius: 0,
                            tension: 0,
                            order: 5,
                        }},
                        {{
                            label: 'Nominal 80% PI Upper',
                            data: [],
                            borderColor: 'transparent',
                            backgroundColor: 'rgba(239, 68, 68, 0.08)',
                            fill: false,
                            pointRadius: 0,
                            tension: 0,
                            order: 5,
                        }},
                        {{
                            label: 'Nominal 60% PI Lower',
                            data: [],
                            borderColor: 'transparent',
                            backgroundColor: 'rgba(239, 68, 68, 0.2)',
                            fill: '+1',
                            pointRadius: 0,
                            tension: 0,
                            order: 6,
                        }},
                        {{
                            label: 'Nominal 60% PI Upper',
                            data: [],
                            borderColor: 'transparent',
                            backgroundColor: 'rgba(239, 68, 68, 0.2)',
                            fill: false,
                            pointRadius: 0,
                            tension: 0,
                            order: 6,
                        }},
                        {{
                            label: 'Forecast',
                            data: [],
                            borderColor: '#ef4444',
                            backgroundColor: 'rgba(239, 68, 68, 0.1)',
                            borderWidth: 2.5,
                            pointRadius: 4,
                            pointBackgroundColor: '#ef4444',
                            fill: false,
                            tension: 0,
                            order: 7,
                        }},
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {{ intersect: false, mode: 'index' }},
                    plugins: {{
                        legend: {{ display: false }},
                        tooltip: {{
                            backgroundColor: 'rgba(0, 0, 0, 0.8)',
                            titleColor: '#fff',
                            bodyColor: '#fff',
                            padding: 12,
                        }},
                    }},
                    scales: {{
                        x: {{
                            grid: {{ color: 'rgba(255, 255, 255, 0.05)' }},
                            ticks: {{ color: '#9ca3af', maxRotation: 45, minRotation: 45 }},
                        }},
                        y: {{
                            grid: {{ color: 'rgba(255, 255, 255, 0.05)' }},
                            ticks: {{
                                color: '#9ca3af',
                                callback: v => v.toFixed(2) + '°C'
                            }},
                            min: yMin,
                            max: yMax,
                        }},
                    }},
                    animation: {{ duration: 150 }},
                }},
            }});
        }}

        function updateChart(stepIndex) {{
            if (!animationData || !chart) return;
            
            const step = animationData.animation_steps[stepIndex];
            const finalStep = animationData.animation_steps[animationData.animation_steps.length - 1];
            const actual = animationData.actual_data;
            
            // Build data arrays for each dataset
            const nHist = step.historical_dates.length;
            const nForecast = step.forecast_dates.length;
            const nActual = actual.dates.length;
            const nFinalForecast = finalStep.forecast_dates.length;
            const totalPoints = nActual + nFinalForecast;
            
            // Dataset 0: All observed (always full)
            chart.data.datasets[0].data = actual.values.map((v, i) => ({{x: actual.dates[i], y: v}}));
            
            // Dataset 1: Final forecast reference (always full)
            chart.data.datasets[1].data = [
                ...Array(nActual).fill(null),
                ...finalStep.point_forecast
            ];
            
            // Dataset 2: Data used (historical only)
            const dataUsed = [];
            for (let i = 0; i < totalPoints; i++) {{
                if (i < nHist) {{
                    dataUsed.push(step.historical_values[i]);
                }} else {{
                    dataUsed.push(null);
                }}
            }}
            chart.data.datasets[2].data = dataUsed;
            
            // Datasets 3-6: CIs (forecast only)
            const forecastOffset = nHist;
            const q90Lower = [];
            const q90Upper = [];
            const q80Lower = [];
            const q80Upper = [];
            
            for (let i = 0; i < totalPoints; i++) {{
                const forecastIdx = i - forecastOffset;
                if (forecastIdx >= 0 && forecastIdx < nForecast) {{
                    q90Lower.push(step.q10[forecastIdx]);
                    q90Upper.push(step.q90[forecastIdx]);
                    q80Lower.push(step.q20[forecastIdx]);
                    q80Upper.push(step.q80[forecastIdx]);
                }} else {{
                    q90Lower.push(null);
                    q90Upper.push(null);
                    q80Lower.push(null);
                    q80Upper.push(null);
                }}
            }}
            chart.data.datasets[3].data = q90Lower;
            chart.data.datasets[4].data = q90Upper;
            chart.data.datasets[5].data = q80Lower;
            chart.data.datasets[6].data = q80Upper;
            
            // Dataset 7: Forecast line
            const forecastData = [];
            for (let i = 0; i < totalPoints; i++) {{
                const forecastIdx = i - forecastOffset;
                if (forecastIdx >= 0 && forecastIdx < nForecast) {{
                    forecastData.push(step.point_forecast[forecastIdx]);
                }} else {{
                    forecastData.push(null);
                }}
            }}
            chart.data.datasets[7].data = forecastData;
            
            chart.update('none');
            
            // Update UI
            document.getElementById('slider').value = stepIndex;
            document.getElementById('points-value').textContent = `${{step.n_points}} / ${{actual.dates.length}}`;
            document.getElementById('date-end').textContent = `Using data through ${{step.last_historical_date}}`;
            
            // Stats
            const mean = (step.point_forecast.reduce((a, b) => a + b, 0) / step.point_forecast.length).toFixed(3);
            const max = Math.max(...step.point_forecast).toFixed(3);
            const min = Math.min(...step.point_forecast).toFixed(3);
            
            document.getElementById('stat-mean').textContent = mean + '°C';
            document.getElementById('stat-horizon').textContent = step.horizon + ' months';
            document.getElementById('stat-max').textContent = max + '°C';
            document.getElementById('stat-min').textContent = min + '°C';
            
            currentStep = stepIndex;
        }}

        document.getElementById('slider').addEventListener('input', e => {{
            updateChart(parseInt(e.target.value));
        }});

        document.getElementById('play-btn').addEventListener('click', () => {{
            const btn = document.getElementById('play-btn');
            if (isPlaying) {{
                clearInterval(playInterval);
                btn.textContent = '▶ Play';
                isPlaying = false;
            }} else {{
                btn.textContent = '⏸ Pause';
                isPlaying = true;
                if (currentStep >= animationData.animation_steps.length - 1) currentStep = 0;
                playInterval = setInterval(() => {{
                    if (currentStep >= animationData.animation_steps.length - 1) {{
                        clearInterval(playInterval);
                        document.getElementById('play-btn').textContent = '▶ Play';
                        isPlaying = false;
                    }} else {{
                        currentStep++;
                        updateChart(currentStep);
                    }}
                }}, 400);
            }}
        }});

        document.getElementById('reset-btn').addEventListener('click', () => {{
            if (isPlaying) {{
                clearInterval(playInterval);
                document.getElementById('play-btn').textContent = '▶ Play';
                isPlaying = false;
            }}
            updateChart(0);
        }});

        // Initialize on load
        document.getElementById("slider").max = animationData.animation_steps.length - 1;
        initChart();
        updateChart(0);
    </script>
</body>
</html>
"""


def main() -> None:
    global DATA_FILE, OUTPUT_FILE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    DATA_FILE = args.output_dir / "animation_data.json"
    OUTPUT_FILE = args.output_dir / "interactive_forecast.html"
    print("=" * 60)
    print("  GENERATING DATA-EMBEDDED HTML")
    print("=" * 60)

    # Load animation data
    with open(DATA_FILE) as f:
        data = json.load(f)
    if data.get("schema_version") != "2.5-deciles-v1":
        raise ValueError("Regenerate legacy animation data with corrected quantile mapping")

    # Generate HTML with embedded data
    html_content = HTML_TEMPLATE.format(data_json=json.dumps(data, indent=2, allow_nan=False).replace("<", "\\u003c"))

    # Write output
    with open(OUTPUT_FILE, "w") as f:
        f.write(html_content)

    size_kb = OUTPUT_FILE.stat().st_size / 1024
    print(f"\n[OK] Generated: {OUTPUT_FILE}")
    print(f"   File size: {size_kb:.1f} KB")
    print(f"   Embedded data; requires network for pinned Chart.js CDN")


if __name__ == "__main__":
    main()

````

<a id="resource-0409dc07505ce2cc"></a>

### `examples/global-temperature/run_example.sh`

<!-- embedded-resource: {"path":"examples/global-temperature/run_example.sh","encoding":"utf-8","bytes":435,"sha256":"e4dca4db1f6f7d9f172d26d7232b0d967e93fef28389b4ae204a6278ca051aff"} -->
````bash
#!/bin/bash
# Run from an installed TimesFM environment; output goes to an explicit external directory.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="${1:?Usage: run_example.sh OUTPUT_DIR}"
python3 "$SCRIPT_DIR/run_forecast.py" --output-dir "$OUTPUT_DIR"
python3 "$SCRIPT_DIR/visualize_forecast.py" --output-dir "$OUTPUT_DIR"
echo "[OK] Illustrative forecast and plot written to $OUTPUT_DIR"

````

<a id="resource-eb4de1b836ce8f61"></a>

### `examples/global-temperature/run_forecast.py`

<!-- embedded-resource: {"path":"examples/global-temperature/run_forecast.py","encoding":"utf-8","bytes":2628,"sha256":"e365895dbe5c13f19caeac7eca029c79344e47ae65fc6d840f45a1af3edb2204"} -->
````python
#!/usr/bin/env python3
"""Illustrative temperature-shaped CSV workflow; bundled values have unverified provenance."""
from __future__ import annotations

import argparse
import json
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from forecast_csv import MODEL_ID, MODEL_REVISION, load_csv, load_model, prepare_inputs, run_preflight, validate_forecast

INPUT_FILE = Path(__file__).parent / "temperature_anomaly.csv"


def run(output_dir: Path, horizon: int = 12):
    df, cols, _ = load_csv(str(INPUT_FILE), "date", ["anomaly_c"], "MS")
    histories = prepare_inputs(df, cols)
    run_preflight()
    model = load_model(horizon=horizon, nonnegative=False)
    point, q = model.forecast(horizon=horizon, inputs=list(histories))
    point, q = validate_forecast(point, q, 1, horizon)
    dates = pd.date_range(df["date"].iloc[-1], periods=horizon + 1, freq="MS")[1:]
    payload = {
        "schema_version": "2.5-deciles-v1",
        "model": MODEL_ID, "revision": MODEL_REVISION, "package": version("timesfm"),
        "input": {"source": "Bundled illustrative values; original source unverified",
                  "n_observations": len(df), "date_range": f"{df.date.iloc[0]:%Y-%m} to {df.date.iloc[-1]:%Y-%m}"},
        "forecast": {"horizon": horizon, "dates": dates.strftime("%Y-%m").tolist(),
                     "point": point[0].tolist(),
                     "quantiles": {f"{i * 10}%": q[0, :, i].tolist() for i in range(1, 10)}},
        "summary": {"forecast_mean_c": float(point.mean()),
                    "vs_last_year_mean": float(point.mean() - df.anomaly_c.iloc[-12:].mean())},
        "limitations": "Nominal intervals; no calibration or climate validation. Not an observed-data publication.",
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "forecast_output.json").write_text(json.dumps(payload, indent=2, allow_nan=False), encoding="utf-8")
    pd.DataFrame({"date": dates, "point_forecast": point[0], "mean": q[0, :, 0],
                  **{f"q{i * 10}": q[0, :, i] for i in range(1, 10)}}).to_csv(output_dir / "forecast_output.csv", index=False)
    print(f"[OK] Wrote illustrative forecast to {output_dir}")
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--horizon", type=int, default=12)
    args = parser.parse_args()
    run(args.output_dir, args.horizon)


if __name__ == "__main__":
    main()

````

<a id="resource-71d24c1e190f3fdf"></a>

### `examples/global-temperature/temperature_anomaly.csv`

<!-- embedded-resource: {"path":"examples/global-temperature/temperature_anomaly.csv","encoding":"utf-8","bytes":591,"sha256":"3a32b67453575fe786983efb9cad4c491b69ee69903cd9d36b58eb04204161a7"} -->
````csv
date,anomaly_c
2022-01-01,0.89
2022-02-01,0.89
2022-03-01,1.02
2022-04-01,0.88
2022-05-01,0.85
2022-06-01,0.88
2022-07-01,0.88
2022-08-01,0.90
2022-09-01,0.88
2022-10-01,0.95
2022-11-01,0.77
2022-12-01,0.78
2023-01-01,0.87
2023-02-01,0.98
2023-03-01,1.21
2023-04-01,1.00
2023-05-01,0.94
2023-06-01,1.08
2023-07-01,1.18
2023-08-01,1.24
2023-09-01,1.47
2023-10-01,1.32
2023-11-01,1.18
2023-12-01,1.16
2024-01-01,1.22
2024-02-01,1.35
2024-03-01,1.34
2024-04-01,1.26
2024-05-01,1.15
2024-06-01,1.20
2024-07-01,1.24
2024-08-01,1.30
2024-09-01,1.28
2024-10-01,1.27
2024-11-01,1.22
2024-12-01,1.20

````

<a id="resource-9710167cfec1785c"></a>

### `examples/global-temperature/visualize_forecast.py`

<!-- embedded-resource: {"path":"examples/global-temperature/visualize_forecast.py","encoding":"utf-8","bytes":3891,"sha256":"fe718aff95b212d5a1472a8462d1806cb72041b6e852ab06710d0b8c617ab7f9"} -->
````python
#!/usr/bin/env python3
"""
Visualize TimesFM forecast results for global temperature anomaly.

Generates a publication-quality figure showing:
- Historical data (2022-2024)
- Point forecast (2025)
- 60% and 80% nominal prediction intervals (fan chart)

Usage:
    python visualize_forecast.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Configuration
EXAMPLE_DIR = Path(__file__).parent
INPUT_FILE = EXAMPLE_DIR / "temperature_anomaly.csv"
FORECAST_FILE = EXAMPLE_DIR / "output" / "forecast_output.json"
OUTPUT_FILE = EXAMPLE_DIR / "output" / "forecast_visualization.png"


def main() -> None:
    global FORECAST_FILE, OUTPUT_FILE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    FORECAST_FILE = args.output_dir / "forecast_output.json"
    OUTPUT_FILE = args.output_dir / "forecast_visualization.png"
    # Load historical data
    df = pd.read_csv(INPUT_FILE, parse_dates=["date"])

    # Load forecast results
    with open(FORECAST_FILE) as f:
        forecast = json.load(f)
    if forecast.get("schema_version") != "2.5-deciles-v1":
        raise ValueError("Regenerate legacy output with the corrected forecast script")

    # Extract forecast data
    dates = pd.to_datetime(forecast["forecast"]["dates"])
    point = np.array(forecast["forecast"]["point"])
    q10 = np.array(forecast["forecast"]["quantiles"]["10%"])
    q20 = np.array(forecast["forecast"]["quantiles"]["20%"])
    q80 = np.array(forecast["forecast"]["quantiles"]["80%"])
    q90 = np.array(forecast["forecast"]["quantiles"]["90%"])

    # Create figure
    fig, ax = plt.subplots(figsize=(12, 6))

    # Plot historical data
    ax.plot(
        df["date"],
        df["anomaly_c"],
        color="#2563eb",
        linewidth=1.5,
        marker="o",
        markersize=3,
        label="Illustrative history (unverified source)",
    )

    # Plot Nominal 80% PI (outer band)
    ax.fill_between(dates, q10, q90, alpha=0.2, color="#dc2626", label="Nominal 80% PI")

    # Plot Nominal 60% PI (inner band)
    ax.fill_between(dates, q20, q80, alpha=0.3, color="#dc2626", label="Nominal 60% PI")

    # Plot point forecast
    ax.plot(
        dates,
        point,
        color="#dc2626",
        linewidth=2,
        marker="s",
        markersize=4,
        label="TimesFM Forecast",
    )

    # Add vertical line at forecast boundary
    ax.axvline(
        x=df["date"].max(), color="#6b7280", linestyle="--", linewidth=1, alpha=0.7
    )

    # Formatting
    ax.set_xlabel("Date", fontsize=12)
    ax.set_ylabel("Temperature Anomaly (°C)", fontsize=12)
    ax.set_title(
        f"TimesFM Forecast Example\n{len(df)}-month Illustrative History → {len(dates)}-month Forecast",
        fontsize=14,
        fontweight="bold",
    )

    # Add annotations
    ax.annotate(
        f"Mean forecast: {forecast['summary']['forecast_mean_c']:.2f}°C\n"
        f"vs last 12 observations: {forecast['summary']['vs_last_year_mean']:+.2f}°C",
        xy=(dates[len(dates)//2], point[len(dates)//2]),
        xytext=(0.53, 0.9),
        textcoords="axes fraction",
        fontsize=10,
        arrowprops=dict(arrowstyle="->", color="#6b7280", lw=1),
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#6b7280"),
    )

    # Grid and legend
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left", fontsize=10)


    # Rotate x-axis labels
    plt.xticks(rotation=45, ha="right")

    # Tight layout
    plt.tight_layout()

    # Save
    fig.savefig(OUTPUT_FILE, dpi=150, bbox_inches="tight")
    print(f"[OK] Saved visualization to: {OUTPUT_FILE}")

    plt.close()


if __name__ == "__main__":
    main()

````

<a id="resource-e29aeacd294b7670"></a>

### `references/api_reference.md`

<!-- embedded-resource: {"path":"references/api_reference.md","encoding":"utf-8","bytes":6232,"sha256":"e56d8921fa04b2312b49cf52ecd8814bbf4a9016a46ceab7f8aad3e6774d639e"} -->
````markdown
# TimesFM 2.5 API in package 3.0.2

Reviewed 2026-10-01 against the released wheel and identical official source at
[commit e51928e](https://github.com/google-research/timesfm/tree/e51928e27119cb17bebc005be2696b75e0a9e688/src/timesfm).
This profile is separate from the `timesfm3` namespace.

## Loader

```python
model = timesfm.TimesFM_2p5_200M_torch.from_pretrained(
    "google/timesfm-2.5-200m-pytorch",  # or a local safetensors directory
    revision="1d952420fba87f3c6dee4f240de0f1a0fbc790e3",
    cache_dir=None,
    force_download=False,
    local_files_only=False,
    torch_compile=False,
)
```

The public method is inherited from `PyTorchModelHubMixin`; `revision`, `cache_dir`,
`force_download`, `local_files_only` and `token` are Hub arguments. Never print tokens.
The checkpoint uses `model.safetensors`; the old claim that it requires
`torch_model.ckpt` came from using the incompatible v1 loader. Loader default
`torch_compile=True` is distinct from the mandatory `model.compile(ForecastConfig)`.
The wrapper has no documented device parameter: the inner module chooses CUDA:0
if available, otherwise CPU. Public weights need no account token for normal
public downloads. Hub failures, permissions and local cache misses still propagate.

## Compile and forecast

`compile(forecast_config, **kwargs)` constructs a decode callable. Context is
rounded up to a multiple of 32; horizon to a multiple of 128. Use positive explicit
values, ideally already rounded: zero is not a sentinel for the model maximum.
Rounded context + horizon cannot exceed 16,384. The continuous quantile head
rejects rounded horizons over 1,024. Invalid configurations can raise `ValueError`.

`forecast(horizon: int, inputs: list[np.ndarray])` needs compilation first. With
`return_backcast=False`, output is `(point, q)`, shapes `(B,H)` and `(B,H,10)`.
Point equals `q[...,5]`; `q[...,0]` is the separately trained mean output, not a
decile. With `return_backcast=True`, outputs prepend a backcast of length
`max_context - 32` (including padded context positions). Slice the last H for
future-only results; a backcast is not a held-out accuracy measurement.

The implementation copies each array, strips leading NaNs and uses `np.interp`
for other NaNs (including last-value extension at the trailing edge). All-NaN
and empty inputs are not a reliable scientific input contract: validate and
reject them yourself. Internal gaps must retain positions, and interpolation
must never span a train/test cutoff. The batching implementation appends padding
series to the supplied list; pass `list(histories)` if retaining it for reuse.

## XReg

Native CPU regression requires JAX and scikit-learn, even with the torch backend.
On CPU/macOS use `uv pip install jax scikit-learn`; upstream `timesfm[xreg]`
requests CUDA JAX. Current JAX 0.11.2 requires Python >=3.12.

Illustrative checkpoint example (shape/return behavior tested without weights):

```python
import numpy as np
import timesfm

# model is the loaded 2.5 wrapper, histories is an ordered list of target arrays.
H = 12
model.compile(timesfm.ForecastConfig(
    max_context=512, max_horizon=128, per_core_batch_size=1,
    normalize_inputs=True, use_continuous_quantile_head=True,
    infer_is_positive=False, fix_quantile_crossing=True, return_backcast=True,
))
# Prices and holiday schedules must be known at this forecast origin.
# Each dynamic array i has len(histories[i]) + H entries.
point_list, quantile_list = model.forecast_with_covariates(
    inputs=list(histories),
    dynamic_numerical_covariates={"price": price_arrays},
    dynamic_categorical_covariates={"holiday": holiday_arrays},
    static_numerical_covariates={"floor_area": store_areas},
    static_categorical_covariates={"region": region_labels},
    xreg_mode="xreg + timesfm",
    normalize_xreg_target_per_input=True,
    ridge=1.0, max_rows_per_col=0, force_on_cpu=True,
)
assert len(point_list) == len(histories)
assert quantile_list[0].shape == (H, 10)
```

| Argument | Contract |
| --- | --- |
| `inputs` | One finite target context per series; keep its exact origin/length |
| `dynamic_numerical_covariates` | Name -> list of numeric context+future arrays |
| `dynamic_categorical_covariates` | Name -> list of context+future categories; int or string |
| `static_numerical_covariates` | Name -> one numeric value per series |
| `static_categorical_covariates` | Name -> one category per series |
| `xreg_mode` | `"xreg + timesfm"` (default) or `"timesfm + xreg"` |
| `normalize_xreg_target_per_input` | Default True; target scaling per series |
| `ridge` | Default 0.0; positive values regularize the pooled regression |
| `max_rows_per_col` | Default 0; positive value may subsample regression rows |
| `force_on_cpu` | Default False; controls regression device, not TimesFM device |

Both modes require `return_backcast=True`. `xreg + timesfm` fits regression
on target contexts then TimesFM on residuals. `timesfm + xreg` obtains backcasts
then fits their residuals; require context >32 and avoid contexts longer than
the compiled context in that mode so residual lengths remain aligned.
Horizon is inferred from the first dynamic covariate's length minus context;
all features must agree. With only static covariates it uses the **compiled,
patch-rounded** max_horizon, so do not assume the unrounded requested value.

The 3.0.2 implementation returns `(list[point array], list[quantile array])`,
**not** `(combined forecast, regression forecast)` despite its stale docstring.
Validate shapes, finiteness and ordered deciles after the regression shift.
Future realized weather/prices are leakage unless those values were known at
origin. Covariate scenarios condition the prediction; their own uncertainty and
regression estimation uncertainty are not automatically covered by model bands.

## Other checkpoints

The supported Flax class is `timesfm.TimesFM_2p5_200M_flax` with
`google/timesfm-2.5-200m-flax`. This refresh did not execute Flax/TPU/CUDA.
Legacy 1.0/2.0 use package 1.3.0 and a different `TimesFmHparams` API; they are
not drop-in checkpoint IDs for these helpers. Transformers and MLX adapters
also have separate configurations and outputs; do not transplant indices blindly.

````

<a id="resource-d1d6015dbb452fa8"></a>

### `references/data_preparation.md`

<!-- embedded-resource: {"path":"references/data_preparation.md","encoding":"utf-8","bytes":3489,"sha256":"3bb3910e541f5d81307e2f41b3d4f1f991c34af431d974dbeaacb99db8cdeb94"} -->
````markdown
# Prepare a forecast without changing its time axis

TimesFM 2.5 sees positions, not timestamps. Give a list of finite one-dimensional
float arrays, one regular univariate history per array. Variable lengths are
allowed; each series needs its own known cadence and forecast origin. A batch
horizon of 12 means 12 steps, not a shared wall-clock duration across cadences.

## CSV/DataFrame recipe

The bundled helper sorts dates, validates uniqueness and checks the full grid.
Use it directly for CSVs; when adapting DataFrames apply the same checks.

```python
# Run from the skill scripts directory, or put that directory on sys.path.
from forecast_csv import load_csv, prepare_inputs
frame, columns, date_column = load_csv(
    "monthly_sales.csv", date_col="date", value_cols=["sales"], freq="MS"
)
inputs = prepare_inputs(frame, columns, missing="error")
```

Select target columns explicitly when numeric IDs/metadata exist. Two or fewer
dates cannot establish a unique frequency, so declare it. Do not silently
resample: a sum for counts, mean for intensities and last value for stock levels
represent different targets. Record timezone and daylight-saving decisions.
For long-format data, group by series ID, validate each grid separately and
retain a parallel ordered ID list. Do not use `.dropna()` to build histories.

Pandas input adapters: `read_excel(..., engine="openpyxl")` needs openpyxl;
`read_parquet(..., engine="pyarrow")` needs pyarrow. These optional adapters were
source-checked, not exercised in this refresh. JSON/NumPy input must still be
checked for finite values, shape, cadence and origin.

## Missing values and transformations

The release's base forecast strips leading NaNs and interpolates later NaNs,
including trailing last-value extension. This is computational convenience,
not a missing-data model. Reject all-missing, empty, infinite or overflowed
float32 inputs. Choose a documented missingness policy before forecasting.

The CLI rejects missing data by default. `--missing interpolate` fills internal
gaps only and retains the same array length; leading/trailing gaps fail because
they make the forecast origin or observed history ambiguous. Impute separately
inside each training cutoff. Interpolation across a held-out target leaks future
information. Imputed observations should not become “actuals” for coverage.

Validate clipping/outlier handling scientifically; do not erase real events to
improve a score. Fit scalers, detrending and feature selection on training data
only, reverse transformations for evaluation, and retain units. Constant or short
series deserve a naive baseline; there is no universal 32-point model minimum
or guarantee that more history improves accuracy.

## XReg inputs

For each series i with context length Li and requested horizon H:

- target is `(Li,)`, containing only observations available at origin;
- each dynamic feature is `(Li+H,)`, with the future segment known at origin;
- each static feature supplies one value per series;
- feature names, series order, time positions and inferred horizons agree.

A weather forecast issued at origin can be a future covariate; the weather later
observed at that date cannot be used for a realistic backtest. Planned prices
and holiday schedules are conditional assumptions, not causal effects. Numeric
and categorical covariates are processed by pooled linear XReg, not native
multivariate target attention. The distinct 3.0 API supports past-only features.

````

<a id="resource-af7065c71d818e2a"></a>

### `references/examples_and_validation.md`

<!-- embedded-resource: {"path":"references/examples_and_validation.md","encoding":"utf-8","bytes":3339,"sha256":"f4ac3f35f5c58339ddaa82a882173df13a81810c37a59973cc0d2ce6e7240d4c"} -->
````markdown
# Examples and validation scope

Run all commands from the skill root in the isolated TimesFM environment.
Choose output directories outside the shipped skill tree. Plots require
Matplotlib; GIF generation also requires Pillow.

```bash
python examples/global-temperature/run_forecast.py --output-dir /tmp/timesfm-temperature
python examples/global-temperature/visualize_forecast.py --output-dir /tmp/timesfm-temperature
python examples/global-temperature/generate_animation_data.py --output-dir /tmp/timesfm-temperature
python examples/global-temperature/generate_gif.py --output-dir /tmp/timesfm-temperature
python examples/global-temperature/generate_html.py --output-dir /tmp/timesfm-temperature
python examples/anomaly-detection/detect_anomalies.py --output-dir /tmp/timesfm-anomalies
python examples/covariates-forecasting/demo_covariates.py --output-dir /tmp/timesfm-covariates
```

Global-temperature and anomaly scripts download/use the pinned 2.5 checkpoint
and run preflight. The bundled temperature-shaped values have unverified
provenance; they are illustrative input, not a current NASA/NOAA data release.
Retired generated results were removed instead of relabeling incorrect bands.
The corrected schema rejects legacy results in plot/animation tools.

The covariate demo generates 108 synthetic rows (3 stores x 36 weeks) and plots
known generator components. It does not execute pretrained forecasting or
establish that adding covariates improves a model. Its 24-point context supports
the `xreg + timesfm` example; `timesfm + xreg` requires a longer history (>32).

## Checks before reporting a result

- Check model/package/revision, cadence, target units and forecast origins.
- Retain positions for missing timestamps/values; fit transformations per origin.
- Check all forecast values are finite, output dimensions match, and quantiles
  are ordered. For 2.5 point=q[...,5], while 3.0 point=q[...,4].
- Report nominal interval level correctly: q10-q90 is 80%, q20-q80 is 60%.
- Evaluate against held-out actuals and naive baselines; report coverage **and**
  width by horizon, not only mean accuracy.
- Qualify illustrative retrospective screens and synthetic injected events;
  observed flags do not validate alarm severity or clinical/climate meaning.
- Plot every band's extent and align each successive forecast with its own
  historical cutoff. A final forecast is only a retrospective reference layer.

## Executed checks for this refresh

The repository suite covers strict CSV/date handling, missingness, quantile
indices/shapes, system checks, native 2.5 preprocessing/compile/XReg with a
controlled lightweight decoder, tiny random 2.5 native transformer/decode, and
tiny random 3.0 native save/load/inference.
Example plots and animations are tested with clearly synthetic model outputs.
These verify API mechanics and file/visual alignment, not pretrained accuracy,
calibration, cloud availability or GPU/MLX performance. Checkpoint-load snippets
remain illustrative until run against the real weights for the user's data.

From the repository root:

```bash
# Packaging checks: run ./collection.sh check from the collection root; original scientific test harness is not bundled.
# Packaging checks: run ./collection.sh check from the collection root; original scientific test harness is not bundled.
```

````

<a id="resource-a4c336f83d189a8b"></a>

### `references/output_and_config.md`

<!-- embedded-resource: {"path":"references/output_and_config.md","encoding":"utf-8","bytes":2372,"sha256":"3f261ac97ca9ec4b1c1ccf6f688010a2ee5603ee2eae80dfa33399f13d26a908"} -->
````markdown
# Output and configuration (2.5 model, package 3.0.2)

With `return_backcast=False`, `forecast()` returns `(B,H)` point and `(B,H,10)`
quantile arrays. Index 0 is a separately trained mean; indices 1..9 correspond
to q10..q90. The point is q50 at index 5. The model does not return q05/q95 or
q99 in this interface. Nine quantiles are not a full predictive distribution.

| Band | Slice indices | Nominal coverage |
| --- | --- | --- |
| q10-q90 | 1, 9 | 80% |
| q20-q80 | 2, 8 | 60% |
| q50 | 5 | median, equals point |

A 90% central interval would need q05/q95, not a relabeled decile pair.
Calibration must be evaluated for the data, origin and horizon of interest.
Pointwise nominal coverage does not give simultaneous coverage over a trajectory.

`ForecastConfig` is a frozen dataclass; these are its actual fields:

| Field | Default | Effect |
| --- | --- | --- |
| `max_context` | 0 | Set positive; left padding / last-window truncation, rounded to 32 |
| `max_horizon` | 0 | Set positive; rounded to 128; requested H must not exceed it |
| `normalize_inputs` | False | Optional extra normalization for numerical scale; compare on held-out data |
| `window_size` | 0 | Reserved/unimplemented; leave at 0 |
| `per_core_batch_size` | 1 | Start at 1 and measure before raising |
| `use_continuous_quantile_head` | False | Separate quantile-spread head; supports <=1,024 rounded horizon |
| `force_flip_invariance` | True | Symmetric positive/negative input averaging; increases compute |
| `infer_is_positive` | True | If entire input is nonnegative, clips outputs at zero; domain decision |
| `fix_quantile_crossing` | False | Enforces ordering about the median; does not calibrate coverage |
| `return_backcast` | False | Prepends context backcast; required by XReg |

`quantiles` and `decode_index` belong to the checkpoint definition, **not**
ForecastConfig. Fields such as `stride`, `d_model`, `seed`, `dtype` and
`input_patch_len` are not ForecastConfig arguments. The old diagram showed
unsupported arguments and must not be used as an API reference.

Check all outputs for finite values and shape, test `point == q[...,5]`, and
check `np.diff(q[...,1:], axis=-1) >= 0`. Exclude index 0 from that ordering test.
With backcasts enabled, slice future positions before evaluating accuracy.
TimesFM 3.0 has no mean slot; its median is index 4, see `timesfm3.md`.

````

<a id="resource-e73649f31acc47d8"></a>

### `references/performance_tuning.md`

<!-- embedded-resource: {"path":"references/performance_tuning.md","encoding":"utf-8","bytes":1759,"sha256":"59a622f82572937e055c2306298e0b4f67da5ba7df6f9825797ef86c87de61b2"} -->
````markdown
# Tune the actual workload

Start with `per_core_batch_size=1`, a context such as 512 and a horizon rounded
to 128. Record wall time and peak resident/device memory for representative
lengths before increasing batch size. No table can guarantee a batch size from
VRAM alone: contexts, horizon, copies, backend, compiler and concurrent work matter.

The 2.5 `torch_compile` loader option defaults True. Use False for first-load
smokes; separately benchmark whether compilation pays off for repeated calls.
`model.compile(ForecastConfig(...))` is still needed with either setting.
The continuous quantile head supports <=1,024 horizon. Symmetric flip averaging
adds a second decode pass. Reduce context only after evaluating its accuracy cost.

For CUDA float32 matmul, `torch.set_float32_matmul_precision("high")` can trade
internal precision for speed on supported hardware; it is not a universal
accuracy-preserving setting and does not make CPU/MPS use CUDA. Use
`torch.cuda.get_device_properties(0).total_memory`, not `.total_mem`.

Process many series in outer chunks if input/output arrays are large; persist
outputs as you go instead of retaining every array. Passing a copied list avoids
2.5's in-place padding-list growth. `gc.collect()` or `torch.cuda.empty_cache()`
does not free live model tensors or fix an oversized workload. After OOM,
reduce the actual context/batch/horizon allocation and rerun the representative
smoke, then reassess forecast quality.

Backend details: [TimesFM torch source](https://github.com/google-research/timesfm/blob/e51928e27119cb17bebc005be2696b75e0a9e688/src/timesfm/timesfm_2p5/timesfm_2p5_torch.py),
[PyTorch precision API](https://docs.pytorch.org/docs/stable/generated/torch.set_float32_matmul_precision.html).

````

<a id="resource-e33b2e00cda91395"></a>

### `references/system_requirements.md`

<!-- embedded-resource: {"path":"references/system_requirements.md","encoding":"utf-8","bytes":3199,"sha256":"cd0d4612452062cc49c07594b79ab08a26c43ea9b68cd5ec60a6f698eb362d72"} -->
````markdown
# Resource and backend checks

Run `python scripts/check_system.py --model v2.5` before initial model loading.
Use `--json` for machine-readable output; exit 1 indicates a failed threshold.
`--model v3.0` provides a separate resource estimate; it does not grant permission
to use restricted weights or validate the 3.0 API.

The checker measures total/available RAM, CUDA or MPS availability, free space
on the configured Hub cache volume, Python and package importability. On macOS
`vm_stat` uses the page size reported by the OS (often 16,384 bytes), not a fixed
4,096-byte multiplier. Unknown measurements warn instead of fabricating RAM.

Thresholds are local heuristics, not published hardware minima or peak-RSS
predictions. For 2.5 they block below 2 GiB available RAM or 2 GiB free cache
space and warn below 4 GiB available RAM. Batch size recommendation is always 1
until the user measures the actual workload. Temporary copies, compiler caches,
activations, other processes and model/backend changes may require much more.
No preflight can guarantee the process will avoid OOM.

## Devices

The 2.5 torch loader automatically uses CUDA:0 when CUDA is available, otherwise
CPU. It does not auto-select Apple MPS even if PyTorch detects it. MPS detection
is reported as informational/warning, and the effective 2.5 mode stays CPU.
A tiny CUDA device may still OOM; its reported VRAM is total, not necessarily
free. Multi-device count affects the upstream batch calculation; do not infer
that this wrapper distributes weights across GPUs.

3.0 supports an explicit torch device and a separate MLX backend. See
`timesfm3.md`. Neither GPU nor MLX performance was tested in this refresh.

## Install and cache

Package 3.0.2 declares Python >=3.10, NumPy >=1.26.4,
huggingface_hub >=0.28.0 and safetensors >=0.5.3. Its torch extra declares
PyTorch >=2.0.0. The tested CPU stack uses Python 3.13, PyTorch 2.14.1,
NumPy 2.5.3 and pandas 3.0.6. Platform wheel/interpreter support depends on
those selected releases; do not equate the package's minimum with every backend's.

XReg needs JAX and scikit-learn, not Flax. Current JAX 0.11.2 requires Python
>=3.12. On macOS install CPU `jax`, not `jax[cuda]`. The upstream Flax extra
also requests CUDA JAX; a CPU Flax setup needs individually compatible packages
and was not runtime-tested here. Matplotlib/Pillow are for optional plots/GIFs.

Cache precedence is `HF_HUB_CACHE`, otherwise `HF_HOME/hub`, otherwise
`XDG_CACHE_HOME/huggingface/hub` (default `~/.cache/huggingface/hub`). The checker
uses the nearest existing ancestor to check the correct filesystem before a
new directory exists. The 2.5 float32 checkpoint is roughly 0.8 GB; this excludes
framework packages, temporary files and compiler artifacts.

```bash
# Public model; network/download needed only when it is not already cached.
hf download google/timesfm-2.5-200m-pytorch \
  --revision 1d952420fba87f3c6dee4f240de0f1a0fbc790e3
```

Use `local_files_only=True` for offline loading of a populated cache. Do not
force-download a checkpoint routinely. The [Hub CLI](https://huggingface.co/docs/huggingface_hub/en/guides/cli)
is `hf`, replacing the old `huggingface-cli` spelling.

````

<a id="resource-564c2e519d12558d"></a>

### `references/timesfm3.md`

<!-- embedded-resource: {"path":"references/timesfm3.md","encoding":"utf-8","bytes":4318,"sha256":"9c43ae9428a6022195c4bed1ca6a9d6189f69360b10b68bb203fc40865f7fb00"} -->
````markdown
# TimesFM 3.0: distinct API and output layout

Reviewed package 3.0.2 against the [released distribution](https://pypi.org/project/timesfm/3.0.2/)
and [official source](https://github.com/google-research/timesfm/tree/e51928e27119cb17bebc005be2696b75e0a9e688/src/timesfm3).
The 3.0 checkpoint adds joint multivariate targets and native covariates. Its
weights use the [TimesFM Non-Commercial License](https://huggingface.co/google/timesfm-3.0-pytorch/blob/main/LICENSE):
downloaded/self-hosted weights are restricted to non-commercial, non-production
use. Authorized Google Cloud use has separate service terms. The code remains
Apache-2.0; do not confuse that code license with the weight license.

## PyTorch

Illustrative pretrained load; a tiny random model's native CPU save/load/predict
was tested, not the downloaded 330M checkpoint or its predictive performance.

```python
import numpy as np
from timesfm3 import TimesFM3Forecaster

forecaster = TimesFM3Forecaster.from_pretrained(
    "google/timesfm-3.0-pytorch",
    revision="43046b85ec22d584a13f8098c2ed39c889e129c2",
    device="cpu", per_core_batch_size=1,
)
history = np.sin(np.linspace(0, 20, 128)).astype(np.float32)
out = forecaster.predict(history, horizon=24, return_quantiles=True)
assert out.forecast.shape == (24,)
assert out.quantiles.shape == (24, 9)
assert np.allclose(out.forecast, out.quantiles[:, 4])
lower_80, upper_80 = out.quantiles[:, 0], out.quantiles[:, 8]
```

There is no 2.5-style `compile(ForecastConfig)` step. `TimesFM3Evaluator(ModelConfig(...))`
is another public wrapper; prefer the forecaster interface shown here for local
array inference. Hub options include `revision`, `cache_dir`, `force_download`,
`local_files_only` and `token`; cache/download semantics follow Hugging Face Hub.
Never print credentials. A local `save_pretrained` directory is also accepted.

## Multivariate targets and covariates

```python
T, H = 128, 24
rng = np.random.default_rng(7)
target = rng.normal(size=(2, T)).astype(np.float32)
past_only = rng.normal(size=(1, T)).astype(np.float32)
# Illustrative planned feature; in real evaluation all H values must be known at origin.
past_future = np.sin(np.arange(T + H) / 7)[None, :].astype(np.float32)
out = forecaster.predict(
    target, horizon=H,
    past_only_covariates=past_only,
    past_future_covariates=past_future,
    return_quantiles=True,
    make_positive=False, sort_quantiles=True,
    use_symmetric_averaging=False, use_znorm=False, padding_mode="none",
)
assert out.forecast.shape == (2, H)
assert out.quantiles.shape == (2, H, 9)
```

Targets use `(target_variates, time)`; covariates use `(feature_channels, time)`.
Past-only time length is T; past-future length is T+H. All channels share the
same regular grid. Validate finite values, nonempty targets, positive H, lengths
and known-at-origin availability yourself; permissive interpolation is not a
missingness model. Covariates are numerical arrays; this is not the 2.5 static/
categorical XReg dictionary API.

`predict_batch(contexts=[...], horizon=H, ...)` yields `ForecastOutput` objects.
Parallel optional lists are `past_only_covariates`, `past_future_covariates` and
`ts_ids`. All contexts in a batch must have the same number of target variates;
keep 1D/2D conventions consistent. `return_quantiles=False` yields `quantiles=None`.
Default output contains q10..q90 only, so median is index 4 and there is no mean
slot. Sorting quantiles enforces order, not calibration.

The context cap is 15,360 with the official 32-point patch; older points are
truncated. Horizon is rounded internally to 64-point patches and sliced back
on output. `padding_mode="none"` avoids inventing future feature values; `"edge"`
extends covariates for internal patch padding. `make_positive=False` is the
default; enable it only if the target domain cannot be negative.

## MLX / Apple silicon

Upstream package 3.0.2 offers `timesfm[mlx]` (MLX >=0.32):
`from timesfm3.mlx import TimesFM3Forecaster`, with corresponding `from_pretrained`,
`predict` and `predict_batch`. This is separate from the 2.5 torch wrapper's CPU
fallback on Apple hardware. MLX mechanics/performance were source-reviewed but
not executed in this refresh. Do not extrapolate published hardware benchmarks
to the user's context length, horizon or memory budget.

````

<a id="resource-87638ec0985efc91"></a>

### `references/workflows.md`

<!-- embedded-resource: {"path":"references/workflows.md","encoding":"utf-8","bytes":2803,"sha256":"fc702f51534461c7c1225287102366a1926cc2ee5e875205ddcfa875c615e5f7"} -->
````markdown
# Forecast and evaluate on withheld future observations

## Single or many independent series

Validate inputs before expensive loading. Use `forecast_csv.py` for a regular
wide CSV. For manually batched arrays preserve IDs/origins separately and pass
a fresh list to 2.5 `model.forecast` because it appends dummy batch-padding series.
Use `return_backcast=False` for ordinary forecasting. Do not join different
series end-to-end or imply a univariate batch is a joint multivariate model.

## Rolling-origin validation

Illustrative pretrained recipe; no pretrained accuracy was evaluated in this refresh.
Choose origins/horizon before model tuning and keep a final untouched evaluation
period. Here `values` is a finite regular-grid series and `model` is compiled
for at least H; it must have `return_backcast=False`.

```python
import numpy as np

H, season = 12, 12
origins = range(60, len(values) - H + 1, H)
records = []
for origin in origins:
    train = values[:origin].copy()
    actual = values[origin:origin + H]
    # Fit any imputation/transformation on this train slice only.
    point, q = model.forecast(horizon=H, inputs=[train])
    pred = point[0]
    baseline = np.tile(train[-season:], int(np.ceil(H / season)))[:H]
    assert np.isfinite(q).all() and np.isfinite(actual).all()
    lower, upper = q[0, :, 1], q[0, :, 9]
    records.append({
        "origin": origin,
        "mae": float(np.mean(np.abs(actual - pred))),
        "rmse": float(np.sqrt(np.mean((actual - pred)**2))),
        "seasonal_naive_mae": float(np.mean(np.abs(actual - baseline))),
        "nominal_80_coverage": float(np.mean((actual >= lower) & (actual <= upper))),
        "mean_interval_width": float(np.mean(upper - lower)),
    })
if not records:
    raise ValueError("not enough history for the prespecified origins")
```

Report origin count, observed target count and aggregation units; pooled points,
series-weighted means and origin-weighted means are different estimands. For
multiple horizons also report per-horizon MAE, pinball loss, coverage and width.
Do not divide by zeros/near-zero targets for MAPE. For scaled errors use a
training-only baseline denominator and report when it is zero.

Overlapping origins generate dependent errors; naive IID confidence intervals
are not justified. Tune context, feature sets and post-hoc calibration on a
validation period, then assess the frozen procedure on a later test period.
Model-pretraining overlap is separate from leakage in your local split.

For interval screening, outside q10-q90 is a nominal 80% band exceedance, not
“90% confidence of anomaly.” Validate alarm rates, temporal dependence and the
costs of false alarms in the intended application. The example Z-score screen
fits on the entire context and is explicitly retrospective.

````

<a id="resource-5490d5b0259d32cc"></a>

### `scripts/check_system.py`

<!-- embedded-resource: {"path":"scripts/check_system.py","encoding":"utf-8","bytes":16858,"sha256":"3fabbf00a3882bd73fd8a2c65e4c161386ea995e2dd322690f1e1f149a1fb590"} -->
````python
#!/usr/bin/env python3
"""TimesFM System Requirements Preflight Checker.

MANDATORY: Run this script before loading TimesFM for the first time.
It checks RAM, GPU/VRAM, disk space, Python version, and package
installation. Thresholds are advisory heuristics, not an OOM guarantee.

Usage:
    python check_system.py
    python check_system.py --model v2.5   # default
    python check_system.py --model v2.0   # archived 500M model
    python check_system.py --model v1.0   # archived 200M model
    python check_system.py --json         # machine-readable output
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import platform
import shutil
import re
from importlib.metadata import version as package_version, PackageNotFoundError
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Model requirement profiles
# ---------------------------------------------------------------------------

MODEL_PROFILES: dict[str, dict[str, Any]] = {
    "v3.0": {
        "name": "TimesFM 3.0 (330M)", "params": "330M",
        "min_ram_gb": 4.0, "recommended_ram_gb": 8.0,
        "min_vram_gb": 4.0, "recommended_vram_gb": 8.0,
        "disk_gb": 3.0, "hf_repo": "google/timesfm-3.0-pytorch",
    },
    "v2.5": {
        "name": "TimesFM 2.5 (200M)",
        "params": "200M",
        "min_ram_gb": 2.0,
        "recommended_ram_gb": 4.0,
        "min_vram_gb": 2.0,
        "recommended_vram_gb": 4.0,
        "disk_gb": 2.0,  # model weights + overhead
        "hf_repo": "google/timesfm-2.5-200m-pytorch",
    },
    "v2.0": {
        "name": "TimesFM 2.0 (500M)",
        "params": "500M",
        "min_ram_gb": 8.0,
        "recommended_ram_gb": 16.0,
        "min_vram_gb": 4.0,
        "recommended_vram_gb": 8.0,
        "disk_gb": 4.0,
        "hf_repo": "google/timesfm-2.0-500m-pytorch",
    },
    "v1.0": {
        "name": "TimesFM 1.0 (200M)",
        "params": "200M",
        "min_ram_gb": 4.0,
        "recommended_ram_gb": 8.0,
        "min_vram_gb": 2.0,
        "recommended_vram_gb": 4.0,
        "disk_gb": 2.0,
        "hf_repo": "google/timesfm-1.0-200m-pytorch",
    },
}


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------


@dataclass
class CheckResult:
    name: str
    status: str  # "pass", "warn", "fail"
    detail: str
    value: str = ""

    @property
    def icon(self) -> str:
        return {"pass": "[OK]", "warn": "[WARN]", "fail": "[FAIL]"}.get(self.status, "[?]")

    def __str__(self) -> str:
        return f"[{self.name:<10}] {self.value:<40} {self.icon} {self.status.upper()}"


@dataclass
class SystemReport:
    model: str
    checks: list[CheckResult] = field(default_factory=list)
    verdict: str = ""
    verdict_detail: str = ""
    recommended_batch_size: int = 1
    mode: str = "cpu"  # "cpu", "gpu", "mps"

    @property
    def passed(self) -> bool:
        return all(c.status != "fail" for c in self.checks)

    def to_dict(self) -> dict[str, Any]:
        return {
            "model": self.model,
            "passed": self.passed,
            "mode": self.mode,
            "recommended_batch_size": self.recommended_batch_size,
            "verdict": self.verdict,
            "verdict_detail": self.verdict_detail,
            "checks": [
                {
                    "name": c.name,
                    "status": c.status,
                    "detail": c.detail,
                    "value": c.value,
                }
                for c in self.checks
            ],
        }


# ---------------------------------------------------------------------------
# Individual checks
# ---------------------------------------------------------------------------


def _get_total_ram_gb() -> float:
    """Return total physical RAM in GB, cross-platform."""
    try:
        if sys.platform == "linux":
            with open("/proc/meminfo") as f:
                for line in f:
                    if line.startswith("MemTotal"):
                        return int(line.split()[1]) / (1024 * 1024)
        elif sys.platform == "darwin":
            import subprocess

            result = subprocess.run(
                ["sysctl", "-n", "hw.memsize"],
                capture_output=True,
                text=True,
                check=True,
            )
            return int(result.stdout.strip()) / (1024**3)
        elif sys.platform == "win32":
            import ctypes

            kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(stat)
            kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            return stat.ullTotalPhys / (1024**3)
    except Exception:
        pass

    return 0.0  # Unknown; never infer physical memory from pointer width.


def _get_available_ram_gb() -> float:
    """Return available RAM in GB."""
    try:
        if sys.platform == "linux":
            with open("/proc/meminfo") as f:
                for line in f:
                    if line.startswith("MemAvailable"):
                        return int(line.split()[1]) / (1024 * 1024)
        elif sys.platform == "darwin":
            import subprocess

            # Use vm_stat for available memory on macOS
            result = subprocess.run(
                ["vm_stat"], capture_output=True, text=True, check=True
            )
            free = 0
            match = re.search(r"page size of (\d+) bytes", result.stdout)
            if not match:
                return 0.0
            page_size = int(match.group(1))
            for line in result.stdout.split("\n"):
                if "Pages free" in line or "Pages inactive" in line:
                    val = line.split(":")[1].strip().rstrip(".")
                    free += int(val) * page_size
            return free / (1024**3)
        elif sys.platform == "win32":
            import ctypes

            kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(stat)
            kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            return stat.ullAvailPhys / (1024**3)
    except Exception:
        pass
    return 0.0


def check_ram(profile: dict[str, Any]) -> CheckResult:
    """Check if system has enough RAM."""
    total = _get_total_ram_gb()
    available = _get_available_ram_gb()
    min_ram = profile["min_ram_gb"]
    rec_ram = profile["recommended_ram_gb"]

    value = f"Total: {total:.1f} GB | Available: {available:.1f} GB"

    if total <= 0 or available <= 0:
        return CheckResult("RAM", "warn", "RAM measurement unavailable; check manually.", value)
    if min(total, available) < min_ram:
        return CheckResult(
            name="RAM",
            status="fail",
            detail=(
                f"System has {total:.1f} GB total / {available:.1f} GB available RAM but {profile['name']} uses a preflight threshold of "
                f"at least {min_ram:.0f} GB. The model will likely fail to load "
                f"or cause the system to swap heavily and become unresponsive."
            ),
            value=value,
        )
    elif min(total, available) < rec_ram:
        return CheckResult(
            name="RAM",
            status="warn",
            detail=(
                f"System has {total:.1f} GB total / {available:.1f} GB available RAM. Preflight recommends "
                f"{rec_ram:.0f} GB. It may work with small batch sizes but could "
                f"be tight. Use per_core_batch_size=4 or lower."
            ),
            value=value,
        )
    else:
        return CheckResult(
            name="RAM",
            status="pass",
            detail=f"Available RAM {available:.1f} GB meets the {rec_ram:.0f} GB preflight recommendation.",
            value=value,
        )


def check_gpu() -> CheckResult:
    """Check GPU availability and VRAM."""
    # Try CUDA first
    try:
        import torch

        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            vram = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            return CheckResult(
                name="GPU",
                status="pass",
                detail=f"{name} with {vram:.1f} GB VRAM detected.",
                value=f"{name} | VRAM: {vram:.1f} GB",
            )
        elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return CheckResult(
                name="GPU",
                status="warn",
                detail="MPS is available, but the 2.5 loader selects CPU when CUDA is absent.",
                value="Apple Silicon MPS",
            )
        else:
            return CheckResult(
                name="GPU",
                status="warn",
                detail=(
                    "No GPU detected. TimesFM will run on CPU (slower but functional). "
                    "Install CUDA-enabled PyTorch for GPU acceleration."
                ),
                value="None (CPU only)",
            )
    except ImportError:
        return CheckResult(
            name="GPU",
            status="warn",
            detail="PyTorch not installed — cannot check GPU. Install torch first.",
            value="Unknown (torch not installed)",
        )


def check_disk(profile: dict[str, Any]) -> CheckResult:
    """Check available disk space for model download."""
    # Check HuggingFace cache dir or home dir
    hf_home = os.environ.get("HF_HOME", str(Path(os.environ.get("XDG_CACHE_HOME", "~/.cache")).expanduser() / "huggingface"))
    hf_cache = os.environ.get("HF_HUB_CACHE", str(Path(hf_home).expanduser() / "hub"))
    check_dir = Path(hf_cache).expanduser().resolve()
    while not check_dir.exists():
        check_dir = check_dir.parent

    usage = shutil.disk_usage(str(check_dir))
    free_gb = usage.free / (1024**3)
    required = profile["disk_gb"]

    value = f"Free: {free_gb:.1f} GB (in {check_dir})"

    if free_gb < required:
        return CheckResult(
            name="Disk",
            status="fail",
            detail=(
                f"Only {free_gb:.1f} GB free in {check_dir}. "
                f"Need at least {required:.0f} GB for model weights. "
                f"Free up space or set HF_HOME to a larger volume."
            ),
            value=value,
        )
    else:
        return CheckResult(
            name="Disk",
            status="pass",
            detail=f"{free_gb:.1f} GB available, exceeds {required:.0f} GB requirement.",
            value=value,
        )


def check_python() -> CheckResult:
    """Check Python version >= 3.10."""
    version = sys.version.split()[0]
    major, minor = sys.version_info[:2]

    if (major, minor) < (3, 10):
        return CheckResult(
            name="Python",
            status="fail",
            detail=f"Python {version} detected. TimesFM requires Python >= 3.10.",
            value=version,
        )
    else:
        return CheckResult(
            name="Python",
            status="pass",
            detail=f"Python {version} meets >= 3.10 requirement.",
            value=version,
        )


def check_package(pkg_name: str, import_name: str | None = None) -> CheckResult:
    """Check if a Python package is installed."""
    import_name = import_name or pkg_name
    try:
        mod = importlib.import_module(import_name)
        try:
            version = package_version(pkg_name)
        except PackageNotFoundError:
            version = getattr(mod, "__version__", "unknown")
        return CheckResult(
            name=pkg_name,
            status="pass",
            detail=f"{pkg_name} {version} is installed.",
            value=f"Installed ({version})",
        )
    except ImportError:
        return CheckResult(
            name=pkg_name,
            status="warn",
            detail=f"{pkg_name} is not installed. Run: uv pip install {pkg_name}",
            value="Not installed",
        )


# ---------------------------------------------------------------------------
# Batch size recommendation
# ---------------------------------------------------------------------------


def recommend_batch_size(report: SystemReport) -> int:
    """Recommend per_core_batch_size based on available resources."""
    # Context, horizon, compilation and workload dominate peak allocation.
    # Start one series at a time; measured tuning belongs to the caller.
    return 1


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def run_checks(model_version: str = "v2.5") -> SystemReport:
    """Run all system checks and return a report."""
    profile = MODEL_PROFILES[model_version]
    report = SystemReport(model=profile["name"])

    # Run checks
    report.checks.append(check_ram(profile))
    report.checks.append(check_gpu())
    report.checks.append(check_disk(profile))
    report.checks.append(check_python())
    report.checks.append(check_package("timesfm"))
    report.checks.append(check_package("torch"))

    # Determine mode
    gpu_check = next((c for c in report.checks if c.name == "GPU"), None)
    if gpu_check and gpu_check.status == "pass":
        if "MPS" in gpu_check.value:
            report.mode = "mps"
        else:
            report.mode = "gpu"
    else:
        report.mode = "cpu"

    # Batch size
    report.recommended_batch_size = recommend_batch_size(report)

    # Verdict
    if report.passed:
        report.verdict = (
            f"[OK] Preflight thresholds passed for {profile['name']} ({report.mode.upper()} mode)"
        )
        report.verdict_detail = (
            f"Start with per_core_batch_size={report.recommended_batch_size}; "
            "this does not guarantee available peak memory or package compatibility."
        )
    else:
        failed = [c for c in report.checks if c.status == "fail"]
        report.verdict = f"[FAIL] System does NOT meet requirements for {profile['name']}"
        report.verdict_detail = "; ".join(c.detail for c in failed)

    return report


def print_report(report: SystemReport) -> None:
    """Print a human-readable report to stdout."""
    print(f"\n{'=' * 50}")
    print(f"  TimesFM System Requirements Check")
    print(f"  Model: {report.model}")
    print(f"{'=' * 50}\n")

    for check in report.checks:
        print(f"  {check}")
    print()

    print(f"  VERDICT: {report.verdict}")
    if report.verdict_detail:
        print(f"  {report.verdict_detail}")
    print()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Check system requirements for TimesFM."
    )
    parser.add_argument(
        "--model",
        choices=list(MODEL_PROFILES.keys()),
        default="v2.5",
        help="Model version to check requirements for (default: v2.5)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON (machine-readable)",
    )
    args = parser.parse_args()

    report = run_checks(args.model)

    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print_report(report)

    # Exit with non-zero if any check failed
    sys.exit(0 if report.passed else 1)


if __name__ == "__main__":
    main()

````

<a id="resource-2ab78e6690e0c920"></a>

### `scripts/forecast_csv.py`

<!-- embedded-resource: {"path":"scripts/forecast_csv.py","encoding":"utf-8","bytes":11263,"sha256":"1f2969934ea6273a83fdc33fbf3e2e3e34b3fa416421977ea35c5ef669dd0b9b"} -->
````python
#!/usr/bin/env python3
"""Validated regular-grid CSV forecasting using the Apache-licensed TimesFM 2.5.

Targets timesfm==3.0.2. Forecasts are nominal quantiles, not calibrated intervals.
No model is downloaded until CSV validation and the resource preflight complete.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd

MODEL_ID = "google/timesfm-2.5-200m-pytorch"
MODEL_REVISION = "1d952420fba87f3c6dee4f240de0f1a0fbc790e3"


def run_preflight() -> dict:
    """Run the advisory resource check; stop on a failed resource threshold."""
    from check_system import run_checks
    report = run_checks("v2.5")
    if not report.passed:
        print(f"[ERROR] System check FAILED: {report.verdict_detail}")
        sys.exit(1)
    return report.to_dict()


def forecast_config(horizon: int = 256, max_context: int = 1024,
                    batch_size: int = 1, nonnegative: bool = False,
                    return_backcast: bool = False):
    """Validate and construct the release's supported quantile-head config."""
    if not 1 <= horizon <= 1024:
        raise ValueError("horizon must be 1..1024 with the 2.5 continuous quantile head")
    if max_context < 1 or batch_size < 1:
        raise ValueError("max_context and batch_size must be positive")
    context = ((max_context + 31) // 32) * 32
    max_horizon = ((horizon + 127) // 128) * 128
    if context + max_horizon > 16384:
        raise ValueError("patch-rounded context + horizon must be <= 16384")
    import timesfm
    return timesfm.ForecastConfig(
        max_context=context, max_horizon=max_horizon,
        normalize_inputs=True, per_core_batch_size=batch_size,
        use_continuous_quantile_head=True, force_flip_invariance=True,
        infer_is_positive=nonnegative, fix_quantile_crossing=True,
        return_backcast=return_backcast,
    )


def load_model(batch_size: int = 1, horizon: int = 256, max_context: int = 1024,
               nonnegative: bool = False, revision: str = MODEL_REVISION,
               return_backcast: bool = False):
    """Load pinned safetensors, without torch.compile startup overhead."""
    import timesfm
    config = forecast_config(horizon, max_context, batch_size, nonnegative, return_backcast)
    print(f"Loading {MODEL_ID} at {revision}...")
    model = timesfm.TimesFM_2p5_200M_torch.from_pretrained(
        MODEL_ID, revision=revision, torch_compile=False,
    )
    model.compile(config)
    return model


def regular_frequency(dates: pd.Series, freq: str | None = None) -> str:
    """Require a sorted unique complete grid; never invent a missing timestamp."""
    idx = pd.DatetimeIndex(dates)
    if idx.empty or idx.hasnans or not idx.is_unique or not idx.is_monotonic_increasing:
        raise ValueError("dates must be nonempty, finite, unique, and increasing")
    if freq is None:
        freq = pd.infer_freq(idx) if len(idx) >= 3 else None
    if freq is None:
        raise ValueError("cannot infer a regular time grid; supply --freq and repair gaps")
    expected = pd.date_range(idx[0], periods=len(idx), freq=freq)
    if not idx.equals(expected):
        raise ValueError("dates do not match the declared regular grid")
    return pd.tseries.frequencies.to_offset(freq).freqstr


def load_csv(path: str, date_col: str | None = None,
             value_cols: list[str] | None = None, freq: str | None = None
             ) -> tuple[pd.DataFrame, list[str], str | None]:
    with open(path, newline="", encoding="utf-8-sig") as handle:
        header = next(csv.reader(handle), [])
    if len(header) != len(set(header)):
        raise ValueError("duplicate CSV column names are not allowed")
    df = pd.read_csv(path)
    if df.empty:
        raise ValueError("CSV has no observations")
    if date_col:
        if date_col not in df:
            raise ValueError(f"date column {date_col!r} not found")
        df[date_col] = pd.to_datetime(df[date_col], errors="raise")
        df = df.sort_values(date_col, kind="stable").reset_index(drop=True)
        df.attrs["frequency"] = regular_frequency(df[date_col], freq)
    elif freq:
        raise ValueError("--freq requires --date-col")
    if value_cols is None:
        value_cols = [c for c in df.select_dtypes(include=[np.number]) if c != date_col]
    if not value_cols or len(value_cols) != len(set(value_cols)):
        raise ValueError("select at least one unique numeric value column")
    for col in value_cols:
        if col not in df or col == date_col:
            raise ValueError(f"value column {col!r} is missing or is the date column")
        df[col] = pd.to_numeric(df[col], errors="raise")
    return df, value_cols, date_col


def prepare_inputs(df: pd.DataFrame, value_cols: list[str], missing: str = "error") -> list[np.ndarray]:
    """Preserve grid positions. Optional interpolation stays inside each history."""
    if missing not in {"error", "interpolate"}:
        raise ValueError("missing must be error or interpolate")
    inputs = []
    for col in value_cols:
        series = pd.to_numeric(df[col], errors="raise")
        values = series.to_numpy(dtype=np.float32, copy=True)
        if values.size == 0 or np.isinf(values).any():
            raise ValueError(f"{col}: empty series or infinite values")
        if np.isnan(values).any():
            if missing == "error":
                raise ValueError(f"{col}: missing values; choose an explicit missing-data policy")
            if np.isnan(values[0]) or np.isnan(values[-1]):
                raise ValueError(f"{col}: leading/trailing missing values change the forecast origin")
            values = pd.Series(values).interpolate(limit_area="inside").to_numpy(dtype=np.float32)
        if not np.isfinite(values).all():
            raise ValueError(f"{col}: nonfinite input after preprocessing")
        inputs.append(values)
    return inputs


def validate_forecast(point, quantiles, batch: int, horizon: int) -> tuple[np.ndarray, np.ndarray]:
    point, quantiles = np.asarray(point), np.asarray(quantiles)
    if point.shape != (batch, horizon) or quantiles.shape != (batch, horizon, 10):
        raise ValueError("unexpected TimesFM 2.5 output shape; check return_backcast and model version")
    if not np.isfinite(point).all() or not np.isfinite(quantiles).all():
        raise ValueError("nonfinite model output")
    if np.any(np.diff(quantiles[..., 1:], axis=-1) < 0):
        raise ValueError("crossed quantiles")
    if not np.allclose(point, quantiles[..., 5]):
        raise ValueError("point forecast does not match q50")
    return point, quantiles


def forecast_series(model, df: pd.DataFrame, value_cols: list[str], horizon: int,
                    missing: str = "error") -> dict[str, dict]:
    if horizon < 1:
        raise ValueError("horizon must be positive")
    inputs = prepare_inputs(df, value_cols, missing)
    # The upstream 2.5 batching code appends padding series to the input list.
    point, quantiles = model.forecast(horizon=horizon, inputs=list(inputs))
    point, quantiles = validate_forecast(point, quantiles, len(value_cols), horizon)
    return {
        col: {"forecast": point[i].tolist(), "lower_80": quantiles[i, :, 1].tolist(),
              "lower_60": quantiles[i, :, 2].tolist(), "median": quantiles[i, :, 5].tolist(),
              "upper_60": quantiles[i, :, 8].tolist(), "upper_80": quantiles[i, :, 9].tolist()}
        for i, col in enumerate(value_cols)
    }


def write_csv_output(results, output_path, df, date_col, horizon) -> None:
    future_dates = None
    if date_col:
        freq = regular_frequency(df[date_col], df.attrs.get("frequency"))
        future_dates = pd.date_range(df[date_col].iloc[-1], periods=horizon + 1, freq=freq)[1:]
    rows = []
    for col, data in results.items():
        for h in range(horizon):
            row = {"series": col, "step": h + 1, **{key: values[h] for key, values in data.items()}}
            if future_dates is not None:
                row["date"] = future_dates[h]
            rows.append(row)
    pd.DataFrame(rows).to_csv(output_path, index=False)
    print(f"[OK] Wrote {len(rows)} forecast rows to {output_path}")


def write_json_output(results, output_path) -> None:
    with open(output_path, "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2, allow_nan=False)
    print(f"[OK] Wrote forecasts for {len(results)} series to {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Input CSV")
    parser.add_argument("--horizon", type=int, required=True)
    parser.add_argument("--date-col")
    parser.add_argument("--freq", help="Pandas frequency, e.g. MS, D, h; required for <3 dates")
    parser.add_argument("--value-cols", help="Comma-separated numeric columns")
    parser.add_argument("--output", default="forecasts.csv")
    parser.add_argument("--format", choices=["csv", "json"])
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--max-context", type=int, default=1024)
    parser.add_argument("--missing", choices=["error", "interpolate"], default="error")
    parser.add_argument("--nonnegative", action="store_true", help="Use only for a truly nonnegative target domain")
    parser.add_argument("--revision", default=MODEL_REVISION, help="Immutable HF revision for reproducibility")
    parser.add_argument("--skip-check", action="store_true")
    args = parser.parse_args()
    try:
        cols = [c.strip() for c in args.value_cols.split(",")] if args.value_cols else None
        df, cols, date_col = load_csv(args.input, args.date_col, cols, args.freq)
        prepare_inputs(df, cols, args.missing)
        config = forecast_config(args.horizon, args.max_context, args.batch_size, args.nonnegative)
        if Path(args.input).resolve() == Path(args.output).resolve():
            raise ValueError("output must differ from input")
        if not args.skip_check:
            run_preflight()
        model = load_model(args.batch_size, args.horizon, args.max_context, args.nonnegative, args.revision)
        results = forecast_series(model, df, cols, args.horizon, args.missing)
        out_format = args.format or ("json" if args.output.lower().endswith(".json") else "csv")
        if out_format == "json":
            write_json_output(results, args.output)
        else:
            write_csv_output(results, args.output, df, date_col, args.horizon)
        import dataclasses
        metadata = {
            "model": MODEL_ID, "revision": args.revision, "package": version("timesfm"),
            "config": dataclasses.asdict(config), "horizon": args.horizon,
            "frequency": df.attrs.get("frequency"), "missing_policy": args.missing,
            "forecast_origin": str(df[date_col].iloc[-1]) if date_col else None,
            "intervals": "nominal q10-q90 (80%) and q20-q80 (60%); calibration unverified",
        }
        Path(args.output + ".metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

````
