---
name: bioinformatics-genomic-intelligence
description: "Predicts regulatory features, gene structure, and expression directly from DNA sequence using Genomic Intelligence's hosted transformer DNA language models — no local GPU or model weights. Six tasks over a REST API and a hosted MCP server (keyless public demo): promoter regions, splice donor/acceptor sites, enhancer activity, chromatin state, sequence-to-expression (log TPM), and de-novo gene annotation, plus a composite find-genes-then-predict-expression workflow. Use when the user has a gene symbol, a genomic region, or a DNA/FASTA sequence and wants any of these predictions, mentions Genomic Intelligence, genomicintelligence.ai, api.genomicintelligence.ai, or mcp.genomicintelligence.ai."
relations: "bioinformatics-alphagenome, bioinformatics-genomic-coordinates, bioinformatics-pysam"
metadata:
  category: "bioinformatics"
  display-name: "Genomic Intelligence — DNA Sequence Models"
  source-file: "bioinformatics/bioinformatics-genomic-intelligence.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Predicts regulatory features, gene structure, and expression directly from DNA sequence using Genomic Intelligence's hosted transformer DNA language models — no local GPU or model weights."
---

# Genomic Intelligence — DNA Sequence Models

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-genomic-intelligence --output /tmp/bioinformatics-genomic-intelligence-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Genomic Intelligence (GI) serves transformer DNA language models over six
sequence-analysis tasks on managed GPUs. Give it a **gene symbol**, a **genomic
region**, or a **DNA/FASTA sequence**; it returns structured predictions —
promoter regions, splice sites, enhancer activity, chromatin state, expression
(log TPM), and de-novo gene annotation. Nothing runs locally: no model weights,
no GPU, no heavy Python stack. It is a thin client over a hosted, versioned
inference API.

**Official docs:** [docs.genomicintelligence.ai](https://docs.genomicintelligence.ai) ·
REST contract at [api.genomicintelligence.ai/v1/openapi.json](https://api.genomicintelligence.ai/v1/openapi.json) ·
hosted MCP server at `https://mcp.genomicintelligence.ai/mcp`

## When to use this skill

Use GI when the user has DNA and wants a model prediction:

- **Find promoters** in a genomic region (`promoter`)
- **Predict splice** donor/acceptor sites (`splice`)
- **Score enhancer activity** — developmental & housekeeping (`enhancer`)
- **Annotate chromatin state** across hundreds of tracks (`chromatin`)
- **Predict expression** as log(TPM+1) from a sequence + cell-type context (`expression`)
- **Annotate genes/transcripts** de novo, no reference needed (`annotation`)
- **Find the genes in a region and predict each one's expression** (composite)

Not for local alignment, variant calling, or file I/O — use a local tool
(BioPython, bcftools) for those. GI is for **model inference from sequence**.

> Research and development use. Not for clinical or diagnostic decisions.

## Two ways to call GI

### Hosted MCP server (keyless; preferred on MCP hosts)

GI hosts an MCP server at `https://mcp.genomicintelligence.ai/mcp` (Streamable
HTTP). When your agent host supports MCP, prefer it: it works **keyless** against
a rate- and concurrency-limited public demo tier, and an optional `gi_` bearer
key raises those limits. It exposes acquisition tools that return a **sequence handle**
(`sequence_ref`) and `predict_*` tools that take that handle, so large sequences
stay out of the context. See [MCP workflow](#mcp-workflow-handle-based) below and
`references/mcp.md`.

### REST API (universal)

Plain HTTP with `requests` against `https://api.genomicintelligence.ai/v1`. The
REST path **requires** a `GI_API_KEY` (a `gi_` bearer). Use it on any host, in
scripts, or when you need the raw envelope. See [Core REST workflow](#core-rest-workflow).

## Access and authentication

1. The **hosted MCP demo is keyless** — try it with nothing set.
2. REST prediction and job operations need a key, sent as `Authorization: Bearer <key>`.
   Public `GET /v1/tasks/{task}/models` discovery needs no key and is rate-limited
   by source IP; inspect model windows and bounds before requesting access.
   See the [current authentication contract](https://docs.genomicintelligence.ai/).
   Request a prediction key at [contact@genomicintelligence.ai](mailto:contact@genomicintelligence.ai).
3. **Never hardcode the key.** Read it from the `GI_API_KEY` environment variable
   (or a `.env` via `python-dotenv`). Never commit keys.

```bash
export GI_API_KEY="gi_yourkeyhere"     # optional for MCP; required for REST
export GI_BASE_URL="https://api.genomicintelligence.ai"   # override for staging
```

Keys are scoped to a partner tier with concurrency and per-minute caps. A `429`
means you hit a cap — back off and retry, or ask GI to raise your tier.

## The six tasks

Each task is **its own published operation** with its own request schema, its own
minimum length, and its own closed `options` object — `POST
/v1/tasks/promoter/predict`, `/v1/tasks/splice/predict`,
`/v1/tasks/enhancer/predict`, `/v1/tasks/chromatin/predict`,
`/v1/tasks/annotation/predict`, `/v1/tasks/expression/predict`. Each path is a
literal string, so nothing needs to be constructed, and there is no shared
`PredictRequest` schema. Body is `{sequence, sequence_name?, model?,
options?}`, returning a `{data, meta}` envelope. What differs per task:

| Task | Recommended mode | Accepted length | `context_window_bp` | Notes |
|---|---|---|---|---|
| `promoter` | sync | 300–500,000 bp | 2,000 bp | sliding-window promoter regions |
| `splice` | sync | 100–500,000 bp | 15,000 bp | donor/acceptor sites (long-context BigBird); strand-specific — feed transcript orientation |
| `enhancer` | sync | 50–500,000 bp | 249 bp | dev + housekeeping scores (DeepSTARR, *Drosophila*) |
| `chromatin` | sync | 200–500,000 bp | 1,000 bp | hundreds of tracks (DeepSEA) |
| `expression` | sync | **9,198–500,000 bp** | n/a (`trained_window_bp` 9,198) | log(TPM+1); needs `tss_index` unless exactly 9,198 bp, plus a cell-type `description` |
| `annotation` | async | 1,000–500,000 bp | n/a | de-novo transcripts; submit + poll; sync JSON above 200,000 bp is `413 sync_too_large` |

`Recommended mode` is guidance, not a constraint — every task accepts both. Omit `Prefer` for a synchronous `200`; send `Prefer: respond-async` for a `202` plus `GET /v1/tasks/jobs/{job_id}`. The one enforced limit is per operation: where `/v1/openapi.json` publishes `x-sync-limit-bp` on a `POST`, a synchronous JSON request above that length is `413 sync_too_large` — 200,000 bp on `annotation` and 50,000 bp on the composite workflow in contract revision 16. Read the field rather than memorising the numbers. Annotation BED/GFF3 stays synchronous at any admitted length and can time out; the other five predict tasks have no hard sync cap.

**The minimum is admission control, not regime.** A request above the floor but
shorter than the selected model's `bio_spec.context_window_bp` is *accepted and
scored* — against a window padded out to the context window. Enhancer is the
sharp case: the floor is 50 bp but the context window is 249 bp, so 50–248 bp is
scored mostly on padding. Compare your length against
`context_window_bp` from `GET /v1/tasks/{task}/models` to know whether the model
saw real sequence. Longer-than-context input is fine — the scanner steps a
prediction window at a time and pads only the final partial window.

Under the floor and over the 500,000 bp cap are **both `422 validation_failed`**
at `loc ["body","sequence"]`; over-length is *not* a `413`. All lengths are
measured after whitespace is stripped, so a line-wrapped FASTA body can be pasted
verbatim (a `>` header line still fails the alphabet check).

`options` is typed and **closed** (`additionalProperties: false`) per task — an
unknown key is a hard `422 validation_failed` with `type: "extra_forbidden"`,
never ignored:

| Task | `options` keys |
|---|---|
| promoter | `threshold` (0–1, default 0.5) |
| splice | `threshold` (0–1, default 0.5), `site_types` (subset of `["donor","acceptor"]`, default both) |
| enhancer | *(none)* |
| chromatin | `threshold` (0–1, default 0.5) |
| annotation | `batch_size` (1–128, default 8), `shift_coordinates`, `reverse_complement` (default true) |
| expression | `description` — **required**, and the only key |

`Prefer: respond-async` is a declared header on **all six** predict operations
and on the composite, not just `annotation` — see [Async](#async-any-task-recommended-for-annotation).

**Omit `model` and the API uses the task's default** — that is the recommended
call. Default model IDs are intentionally **not** documented here: defaults
change and retired IDs fail hard, so never hardcode one. To pin a model, or to
pick a non-human one (Drosophila, yeast, and Arabidopsis models exist for several
tasks), discover IDs at call time with `GET /v1/tasks/{task}/models` (REST) or
`list_models` (MCP) — and **never invent one**. Full per-task output shapes are
in `references/tasks.md`.

`expression` is the strictest of the six: alone among them its schema requires
`options` as well as `sequence`. Three hard rules it enforces — every violation
is a `422`, nothing is padded or clamped, and there is no opt-out flag, header,
or query parameter:

- **It always scores exactly one 9,198 bp TSS-centred window** —
  `sequence[tss_index-4599 : tss_index+4599]`. The endpoint itself accepts
  **9,198–500,000 bp**; anything below 9,198 bp is rejected outright.
- **`tss_index` is required unless the sequence is exactly 9,198 bp.** It is the
  0-based TSS offset into the **whitespace-stripped** sequence, bounded by
  `4599 ≤ tss_index ≤ len(sequence) − 4599`. At exactly 9,198 bp it defaults to
  4,599, the only legal value there. So you may submit a whole locus (up to
  500 kb) and let the server cut the window — but the server does **not**
  discover the TSS for you (that is the composite workflow's job), and does
  **not** reverse-complement: submit gene-sense sequence.
- **`options.description`** — a cell-type / assay string (e.g. `"K562 cells"`) —
  is required, and is the **only** key `expression` accepts inside `options`.
  Unknown top-level body fields are rejected too.

> Note: the legal `tss_index` range is wide, so an offset that is merely
> *wrong* (counted over raw FASTA characters including newlines, or relative to
> a locus start rather than the submitted slice) does not error — it returns a
> confident `200` for the wrong window. Assert on
> `meta.task_specific_counts.scored_window` / `.tss_index` in the response.
> The submitted length is `meta.sequence_length`; the scored width is always
> 9,198, i.e. `scored_window[1] - scored_window[0]`. In revision 16,
> `data.input` contains only `sequence_name`, `description`, and `tss_index`;
> it does not contain the submitted length or scored window.
>
> Both `tss_index` violations — "required unless exactly 9,198 bp" and the range
> check — come from a whole-model validator, so they surface at the body level
> rather than under `tss_index`. Match on `error.code == "validation_failed"`
> and use the message for display only. Any `loc` tuple quoted in this skill is
> illustrative of that shape, not part of the contract: it is not published in
> the schema and must not be branched on.

## Sequence acquisition

You rarely start from a raw 9,198 bp string. Acquire sequence first:

- **From a gene symbol** → MCP `fetch_ensembl_sequence(gene=...)`; **from
  coordinates** → `fetch_region(region=...)`. Both acquire public reference sequence (no key), using a bundled coordinate
  catalog, cache, UCSC, or Ensembl; retain the returned provenance. REST users can query Ensembl REST directly. (`find_genes` is
  the annotation task, not an acquisition tool.)
- **For `expression`** → use the TSS-centred fetch so the window is exactly
  9,198 bp. MCP: `fetch_gene_for_expression` (handles the centring). Otherwise
  fetch a wider locus and pass the TSS as `tss_index` so the server cuts the
  window — but compute that offset on the stripped nucleotide string, not on
  file characters.
- **From a local FASTA** → MCP `store_inline_sequence`, or read the file yourself
  for REST. (`load_local_fasta` exists only in local deployments, not on the
  hosted server.)
- **A demo sequence** → MCP `load_demo_sequence(name=...)` returns a ready handle
  for a keyless smoke test; `name` is required.

See `references/sequence-acquisition.md` for the exact Ensembl calls and the
expression-window math.

## Core REST workflow

The following transport recipe was tested with mocked responses, not authenticated
inference. Supply a task-appropriate `seq` before calling it. Use the exact
expression-context wording consistently when comparing predictions.

```python
import os
import time
import requests

BASE = os.environ.get("GI_BASE_URL", "https://api.genomicintelligence.ai").rstrip("/")
HEADERS = {"Authorization": f"Bearer {os.environ['GI_API_KEY']}"}
TASKS = {"promoter", "splice", "enhancer", "chromatin", "annotation", "expression"}

def predict(task, sequence, sequence_name, model=None, options=None, tss_index=None):
    if task not in TASKS:
        raise ValueError("Unknown GI task")
    body = {"sequence": sequence, "sequence_name": sequence_name}
    if model is not None:
        body["model"] = model
    if options is not None:
        body["options"] = options
    if tss_index is not None:
        if task != "expression":
            raise ValueError("tss_index is expression-only")
        body["tss_index"] = tss_index
    r = requests.post(f"{BASE}/v1/tasks/{task}/predict", headers=HEADERS,
                      json=body, timeout=(10, 300))
    r.raise_for_status()
    if r.status_code != 200:
        raise RuntimeError(f"Unexpected prediction status {r.status_code}")
    return r.json()

# After acquiring and checking an appropriate promoter sequence:
# out = predict("promoter", seq, "TP53_region")
# print(out["meta"]["task_specific_counts"]["regions_found"])

# A validated gene-sense expression window, or longer locus with known TSS:
# out = predict("expression", locus_seq, "HBB", tss_index=tss_offset,
#               options={"description": "polyA plus RNA-seq; Homo sapiens K562"})
# assert out["meta"]["sequence_length"] == len("".join(locus_seq.split()))
# assert out["meta"]["task_specific_counts"]["scored_window"] == [tss_offset-4599, tss_offset+4599]
# print(out["data"]["prediction"]["expression_log_tpm"])
```

`data.summary` is for display: its keys may change without a contract revision.
Use the declared fields in `data` and `meta.task_specific_counts` for computation.
A timeout or proxy error may have a non-JSON body; it does not establish that the
inference never ran. Preserve the request ID and avoid blind POST resubmission.

### Async (any task; recommended for annotation)

Send `Prefer: respond-async` on any of the six tasks or the composite. A `202`
is `{data: {job_id, status: "accepted", links}, meta}`. `Content-Location` and
`X-Job-Id` identify the same job. Async is JSON-only; text format plus async is
`400`. Save the job ID before polling. This bounded polling example surfaces
HTTP failures (including `429` and `410`) for the caller to handle:

```python
def submit_annotation(sequence, sequence_name):
    r = requests.post(f"{BASE}/v1/tasks/annotation/predict",
                      headers={**HEADERS, "Prefer": "respond-async"},
                      json={"sequence": sequence, "sequence_name": sequence_name},
                      timeout=(10, 30))
    r.raise_for_status()
    if r.status_code != 202:
        raise RuntimeError(f"Unexpected submission status {r.status_code}")
    return r.json()["data"]["job_id"]

def wait_for_job(job_id, max_polls=120):
    if max_polls < 1:
        raise ValueError("max_polls must be positive")
    for attempt in range(max_polls):
        r = requests.get(f"{BASE}/v1/tasks/jobs/{job_id}", headers=HEADERS,
                         timeout=(10, 30))
        r.raise_for_status()  # failed job -> its underlying 4xx/5xx, not 200
        if r.status_code == 200:
            return r.json()
        if r.status_code != 202:
            raise RuntimeError(f"Unexpected polling status {r.status_code}")
        if attempt + 1 < max_polls:
            time.sleep(5)
    raise TimeoutError(f"Polling stopped; resume this job rather than resubmit: {job_id}")

# job_id = submit_annotation(seq, "TP53_region")  # persist this ID
# result = wait_for_job(job_id)
# assert result["data"]["task"] == "annotation"
# transcripts = result["data"]["transcripts"]
```

`200` is completion; `202` contains `data.status` and `data.progress`.
Unknown/not-owned jobs are `404`; expired jobs are `410 job_expired`.
Results are documented as retained 24 hours from last activity; save results
locally. Job listing is a recent, bounded list, not a paginated archive.

## MCP workflow (handle-based)

On an MCP host, acquire a handle, then predict against it — sequences stay out of
the context:

```
# 1. Acquire a sequence handle (each returns data.ref, passed as sequence_ref):
load_demo_sequence(name="promoter_tp53")  # keyless smoke test; name is required
fetch_ensembl_sequence(gene="TP53", flank_bp=5000)  # include regulatory context
fetch_region(region="chr11:5,225,000-5,235,000")   # coordinates -> handle
fetch_gene_for_expression(gene="HBB")     # TSS-centred 9,198 bp handle for expression

# 2. Predict against the handle:
predict_promoter(sequence_ref=<ref>)
predict_expression(sequence_ref=<ref>, description="K562 cells")
predict_splice(sequence_ref=<ref>)        # + predict_enhancer / predict_chromatin

# 3. Annotation on MCP is `find_genes` (there is no predict_annotation).
#    It takes a handle, not a region, and runs async internally:
find_genes(sequence_ref=<ref>)            # wait=True (default) returns the result
find_genes(sequence_ref=<ref>, wait=False)  # own key only -> job_id; poll get_job(job_id)

# Acquisition returns data.ref; use that value as sequence_ref.
# Discover models with list_models(task); reference context lives in the
# gi://models, gi://docs/tasks, and gi://account MCP resources.
```

The shared demo disables `get_job`, `list_jobs`, and detached `wait=False`.
Keep `wait=True` there; a wait timeout is an error, not a recoverable job handle.
See [MCP details](#resource-dc33490778092425) for resources, result envelopes and lifetimes.

## Composite: find genes, then predict expression

To answer "what genes are in this region and how are they expressed?", use the
composite:

- **MCP:** `find_genes_and_predict_expression(sequence_ref=..., description=...)`
  — takes a **handle, not a region** (acquire one with `fetch_region` first);
  `description` is required. Finds genes in the sequence and returns an
  expression prediction for each.
- **REST:** one call — `POST /v1/workflows/find-genes-and-predict-expression`,
  body `{sequence, options}` with `sequence` 1,000–500,000 bp and
  `options.description` (cell type / assay) required; a missing or empty
  description is a `422 validation_failed`. It annotates, centres a 9,198 bp
  window on each discovered gene's TSS (padding with `N` up to half the window
  rather than dropping an edge gene), and returns a prediction per gene.
  `meta.task_specific_counts` = `{genes_found, genes_predicted, genes_skipped}`
  with `genes_predicted + genes_skipped == genes_found`; per-gene causes in
  `data.expression_predictions[].skip_reason`. Above **50,000 bp** (its `x-sync-limit-bp`) it forces
  async: a synchronous request over that size is `413 sync_too_large` with
  `error.details = {sequence_length, threshold}` — retry the same body with
  `Prefer: respond-async`.

The API also publishes a separate, under-development VCF workflow. Its outputs
are not established model results when `meta.model` is absent; see
[the bounded contract note](#resource-6de3abf621c3cd29).

## Errors

| Code | `error.code` | Meaning | Action |
|---|---|---|---|
| 400 | `bad_request` | Malformed request | Check the body shape |
| 401 / 403 | `unauthorized` / `forbidden` | Missing/invalid key (REST) | Set `GI_API_KEY`; or use the keyless MCP demo |
| 404 | `not_found` | **Unknown task** (`/v1/tasks/bogus/predict`) or unknown job | Check the task name — an unrecognised task is a 404, not a 422 |
| 413 | `payload_too_large` | Raw request body over **16 MiB** | Split the input — this is the body cap, not the sequence cap |
| 410 | `job_expired` | Result retention elapsed | Recover saved results or deliberately submit new work |
| 413 | `sync_too_large` | Synchronous JSON request above the operation's `x-sync-limit-bp` (200,000 bp on `annotation`, 50,000 bp on the composite) | Retry with `Prefer: respond-async` |
| 415 | `unsupported_format` | Unsupported `format` query value | Use a format the task supports; there is no silent fallback to JSON |
| 422 | `validation_failed` | The most common failure: sequence **under the task floor or over 500,000 bp**, expression below 9,198 bp, a missing/out-of-range `tss_index`, a missing `options.description`, or **any unknown body or `options` key**; also the splice response cap | Read the message; fix the body |
| 429 | `rate_limited` / `too_many_requests` | Rate / concurrency cap | Back off (honour `Retry-After`); ask GI to raise your tier |
| 5xx | `internal_error` / `service_unavailable` / `model_loading` / `timeout` | Server error | Preserve request/job IDs; retry polling with backoff, avoid blind POST resubmission |

`error.code` is a closed 21-value enum (`bad_request`, `unauthorized`,
`forbidden`, `not_found`, `conflict`, `job_expired`, `payload_too_large`,
`sync_too_large`, `unsupported_format`, `validation_failed`,
`too_many_requests`, `rate_limited`, `internal_error`, `timeout`,
`insufficient_memory`, `model_not_found`, `task_not_supported_by_model`,
`model_loading`, `service_unavailable`, `http_error`, `unknown`); treat an
unlisted value as a generic failure, not a parse error.

**Branch first on `code`, never on message text or `loc`.** Pydantic request
failures usually carry `details.errors`; the splice response cap instead carries
`record_count`, `maximum_records`, `sequence_length`, and `threshold`. Handle
these as distinct optional detail shapes. More than 20,000 splice records causes
`422 validation_failed`, not a truncated result; raise the threshold and record
that changed analysis setting. See [task caveats](#resource-ff8e04a5fbde73d4).

For correlation, `error.request_id` and the `X-Request-Id` **header** are both
documented on API responses, and success envelopes carry `meta.request_id`. Reading
the header first remains a safe default.
API responses document `RateLimit-Limit`, `RateLimit-Remaining`,
`RateLimit-Reset`, `RateLimit-Policy`; a `429` adds `Retry-After`. The limit is a
burst bucket, not rpm: the published `x-rate-limit-burst-divisor` is 6, so the
sustained minute allowance is six times that header. Proxy failures may omit
these headers and the usual JSON error envelope.

Reviewed 2026-10-01 against live OpenAPI `info.version` **2026.09.22.2
(af902d84)**, `x-contract-revision: 16`, and `gi-mcp` **0.1.0a21**.
Record the contract revision, resolved model ID, assembly, strand/TSS
provenance, options, and experimental description with results. Hash the exact
submitted bases when available. A handle-only MCP acquisition returns a preview,
not the full bases or a checksum: preserve its acquisition parameters and source
release metadata, and do not invent a hash or claim byte-level verification.
[Review evidence and limits](#resource-00e67b048597c58b) distinguish public discovery,
source review, and mocked examples from inference validation.

## Reference files

- `references/tasks.md` — per-task output shapes, model registries, the async
  annotation contract.
- `references/api-and-auth.md` — REST endpoints, the `{data, meta}` envelope,
  auth, base-URL override, tiers.
- `references/mcp.md` — the hosted MCP tool list, the handle-based flow, and the
  `gi://` resources.
- `references/sequence-acquisition.md` — Ensembl fetch calls and the
  expression-window (9,198 bp, TSS-centred) math, including `tss_index`.

## Runtime notes

### Environment and dependencies

Python 3.10+ with the `requests` library for the REST examples. Network access required. The REST `/v1` API needs a `GI_API_KEY` (a `gi_` bearer); the hosted MCP server at mcp.genomicintelligence.ai/mcp works keyless against a rate- and concurrency-limited public demo tier, key optional.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "trigger-keywords": "DNA sequence prediction, regulatory genomics, promoter prediction, splice site prediction, enhancer activity, chromatin state, gene expression prediction, sequence to expression, log TPM, gene annotation, transcript prediction, DNA language model, genomic intelligence, hosted inference, Ensembl sequence, FASTA prediction, cis-regulatory, TSS window, DeepSEA, DeepSTARR, BigBird splice, MCP genomics",
  "openclaw": {
    "primaryEnv": "GI_API_KEY",
    "envVars": [
      {
        "name": "GI_API_KEY",
        "required": false,
        "description": "Optional gi_ bearer key for the REST /v1 API and higher MCP rate and concurrency limits. The hosted MCP demo runs keyless; request a key at contact@genomicintelligence.ai."
      }
    ]
  }
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/api-and-auth.md`](#resource-6de3abf621c3cd29)
- [`references/mcp.md`](#resource-dc33490778092425)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/sequence-acquisition.md`](#resource-dec77479f227dc43)
- [`references/tasks.md`](#resource-ff8e04a5fbde73d4)

<a id="resource-6de3abf621c3cd29"></a>

### `references/api-and-auth.md`

<!-- embedded-resource: {"path":"references/api-and-auth.md","encoding":"utf-8","bytes":8372,"sha256":"4644e9986e698fd0706d02d2e3e41cb7591e3e62bed8c4c9021e625d0496903e"} -->
````markdown
# REST API & Authentication

Base URL: `https://api.genomicintelligence.ai` (override with `GI_BASE_URL` for
staging). Live contract: <https://api.genomicintelligence.ai/v1/openapi.json>.

## Authentication

Prediction and job REST calls need a partner bearer key, sent as
`Authorization: Bearer <key>`. Public routes needing no key: `/health`, `/docs`,
`/redoc`, `/v1/openapi.json`, and `GET /v1/tasks/{task}/models`. The
[official overview](https://docs.genomicintelligence.ai/) documents capability
discovery as public and rate-limited per source IP.

```bash
export GI_API_KEY="gi_yourkeyhere"
```

Keys begin with `gi_`. Request one at contact@genomicintelligence.ai. Read the
key from the environment (or a `.env` via `python-dotenv`); never hardcode or
commit it.

> The hosted **MCP** server (`mcp.genomicintelligence.ai/mcp`) is different: it
> runs **keyless** against a rate- and concurrency-limited public demo tier, with
> the key optional for higher limits. REST prediction requires a key, but
> public model discovery does not. See `mcp.md`.

## Endpoints

Twelve operations are published in contract revision 16. The six predict paths are **literal, one per
task**; the published document has no templated `/v1/tasks/{task}/predict`
operation.

| Method | Path | Purpose |
|---|---|---|
| POST | `/v1/tasks/promoter/predict` | `PromoterPredictRequest` |
| POST | `/v1/tasks/splice/predict` | `SplicePredictRequest` |
| POST | `/v1/tasks/enhancer/predict` | `EnhancerPredictRequest` |
| POST | `/v1/tasks/chromatin/predict` | `ChromatinPredictRequest` |
| POST | `/v1/tasks/annotation/predict` | `AnnotationPredictRequest` |
| POST | `/v1/tasks/expression/predict` | `ExpressionPredictRequest` (also requires `options`) |
| POST | `/v1/workflows/find-genes-and-predict-expression` | Composite: find genes, predict each one's expression |
| GET | `/v1/tasks/jobs` | Recent own jobs, `limit=1..500` (default 50); flat `{jobs, count}`, no cursor/offset |
| GET | `/v1/tasks/jobs/{job_id}` | Poll an async job (202 running → 200 terminal) |
| GET | `/v1/tasks/{task}/models` | List available model IDs for a task |
| GET | `/health` | Public liveness; does not validate a prediction key |
| POST | `/v1/workflows/genomic-variant-interpretation` | Separate async-only VCF workflow; see boundary below |

There is no usable templated route to fall back on: the six literal paths are
matched first, and any other task segment is `404 not_found`
(`"Unknown task: bogus"`), never a `422`.

`Prefer: respond-async` is a declared header parameter on all six predict
operations and on the composite — it is not an annotation-only extra. Omit it
for a synchronous `200`; send it for a `202` carrying
`{data: {job_id, status: "accepted", links}, meta}`, with the id also in
`Content-Location` and `X-Job-Id`, then poll `GET /v1/tasks/jobs/{job_id}`.
Async is JSON-only: combining it with a text `format` is a `400`.

## Request / response

Request body: `{sequence, sequence_name?, model?, options?}` — but there is no
longer a shared `PredictRequest`. Each task has its own request model with its own
`minLength` (promoter 300, splice 100, enhancer 50, chromatin 200, annotation
1,000, expression 9,198, composite 1,000; `maxLength` 500,000 for all), and every
one is `additionalProperties: false`. `options` is likewise typed and closed per
task, so an unknown key is `422 validation_failed` with `type: "extra_forbidden"`
at `loc ["body","options","<key>"]`.

**`expression` differs further**: its body is
`{sequence, options, tss_index?, sequence_name?, model?}`, `options` is required
(`ExpressionOptions.required = ["description"]`, the only key it accepts), and
`tss_index` is required unless `sequence` is exactly 9,198 bp. See
`tasks.md#expression`.

Hand-built requests are unaffected. A client **generated** from an older OpenAPI
document must be regenerated against the current one: the shared `PredictRequest`
model such clients were built from is not in the published document.

Success is a `{data, meta}` envelope; `data` is task-specific (see `tasks.md`),
`meta` carries model + request info. **Exceptions:** job listing is flat `{jobs, count}`; `GET /v1/tasks/{task}/models`
is also *not* enveloped — it returns a flat
`{task, default_model, models: [{id, name, description, is_default, bio_spec}]}`.

Errors use an `{error}` envelope carrying `code`, `message`, `request_id` and an
optional `details`; the most common is `422 validation_failed` (wrong sequence
length — under the floor *or* over 500,000 bp; over-length is not a `413`).

## `bio_spec` (from `GET /v1/tasks/{task}/models`)

- `request_max_bp` — the enforced ceiling: 500,000 for every model.
- `context_window_bp` — the model's own sliding window; `null` for annotation and
  expression. The promoter default reports 2,000 (the 300 bp promoter models
  report 300), splice 15,000, enhancer 249, chromatin 1,000. Compare your sequence
  length against this to know whether the model scored real sequence or padding.
- `trained_window_bp` — fixed receptive field; 9,198 for the expression model,
  `null` for sliding-window models.
- The legacy `max_seq_length_bp` is not part of `bio_spec` and is absent from the
  response. It was ambiguous — it read 9,198 for the expression model, the trained
  window rather than a request cap, so gating on it wrongly rejected the
  9,198–500,000 bp range expression accepts. Use `request_max_bp`.

There is no `strand_sensitive` flag. The splice model is strand-specific in
practice — feed transcript orientation.

## Partner tiers

Keys are scoped to a tier with concurrency and per-minute caps. A `429` means a
cap was hit — back off and retry, or ask GI to raise the tier.

## Job lifecycle and response stability

`GET /v1/tasks/jobs/{job_id}` returns 202 while accepted/running, 200 for a
successful result, the underlying 4xx/5xx for a failed job, 404 for unknown or
not-owned work, and 410 for expiration. Completed bodies differ across the six
tasks, the composite, and VCF receipts: branch on **`data.task`**, not first-match
union deserialization. Results are documented as retained 24 hours from last
activity; listing is only a recent list, not a way to page through all history.

`data.summary` keys can change without a revision. `data.input` is an input-label
echo, not a general metadata bag: expression has `sequence_name`, `description`,
`tss_index`; the other five have only `sequence_name`. Use
`meta.sequence_length` and expression's `meta.task_specific_counts.scored_window`.

Record both `info.version` and top-level `x-contract-revision`. The latter is
16 in the reviewed deployment and is the intended contract-change indicator.
`x-sync-limit-bp` applies to JSON delivery. Annotation text formats stay sync
above the threshold and may hit gateway timeouts. An edge-generated 504/reset
may carry no API JSON envelope. Bounded requests and polling do not cancel
server-side work or make a POST retry idempotent.

## VCF workflow boundary

The official API also publishes `POST /v1/workflows/genomic-variant-interpretation`.
This is distinct from calling variants or the sequence tasks above. It requires
bearer auth and `Prefer: respond-async`; its closed request contains `input`
(`type: "s3_object"`, `uri` naming a VCF), required `options.genome_build`
(currently **GRCh37 only**), and optional `client_ref`. Optional settings include
`window` (1–100,000; default 5,000), `tissues` (1–16 strings), and `genes`
(1–1,000 symbols/Ensembl gene IDs; omit for all nearby genes, never an empty list).
The service reads the object and writes an annotated copy beside it; use the
returned `data.output.uri` rather than constructing a filename.

This workflow is **under development** in the current official guide. When
`meta.model` is absent, per-tissue values are not established model results;
an HTTP 200 receipt is not biological validation. Its input build differs from
the GRCh38 default used by human sequence acquisition. Identical requests reuse
a job; changing `client_ref` changes submission identity. Do not infer that
idempotency rule for the six sequence tasks. No VCF submission or object-storage
write was executed in this review. Read the [current workflow contract](https://docs.genomicintelligence.ai/tasks#genomic-variant-interpretation)
before attempting this separate workflow.

````

<a id="resource-dc33490778092425"></a>

### `references/mcp.md`

<!-- embedded-resource: {"path":"references/mcp.md","encoding":"utf-8","bytes":6018,"sha256":"eaecc14ec4abd21d4b715341c58b9324ad8d2e10df000c43935be78b13be3c6c"} -->
````markdown
# Hosted MCP server

Connect a Streamable HTTP client to `https://mcp.genomicintelligence.ai/mcp`.
Anonymous calls use a shared, rate-limited demo principal. For own quotas and job
access send `Authorization: Bearer <GI_API_KEY>` (or the documented `X-GI-Key`
header). Local `gi-mcp` is a thin client: sequences used for predictions still
travel to the hosted REST inference service.

Reviewed hosted discovery on 2026-10-01: 15 tools and six static resources.
Initialize/retain the MCP session and let the host negotiate protocol support;
the read-only probe negotiated `2025-11-25`. Do not assume another server's
protocol version or HTTP framing. The reviewed local package is `gi-mcp`
0.1.0a21 (Python >=3.10); source below a18 has a minus-strand expression-window
one-base shift. Pin a reviewed release when using a local deployment.

## Acquisition and handles

| Tool | Required | Notes |
|---|---|---|
| `fetch_ensembl_sequence` | `gene` | Gene symbol or supported Ensembl ID; optional `species`, nonnegative `flank_bp`. For direct stable-ID REST lookup use `/lookup/id/{id}`. |
| `fetch_region` | `region` | 1-based inclusive range; optional `species`, `strand` (1 or -1), `flank_bp`. Plus strand is the default. |
| `fetch_gene_for_expression` | `gene` | Gene-sense 9,198 bp window; verify `data.tss_source`, strand, assembly and source metadata. |
| `load_demo_sequence` | `name` | Discover task-specific names from `gi://sequences`; avoid ambiguous gene aliases (HBB has both splice and expression demos). |
| `store_inline_sequence` | `sequence` | Optional `name`; whitespace stripped. The inline bases necessarily pass through the calling context. |

Acquisition returns a GI envelope **`{data: {ref, name, length, ...}, meta}`**.
Use `data.ref` as the next tool's `sequence_ref`; it is not a top-level `ref`.
At the MCP transport layer this is inside `result.structuredContent` on the
reviewed server, also serialized in text content. Check MCP `isError` and any
GI error object before reading a success payload: an HTTP 200 can be a tool
failure. Hosted demo job listing, for example, returns `isError: true` and
`code: unavailable`, outside the REST error-code enum.

Handles are server/session-local, in memory, TTL/capacity-limited, and disappear
on restart or eviction. They are not durable sequence accessions. Preserve
acquisition parameters and sequence provenance so a lost handle can be recreated.
The hosted tool list excludes `load_local_fasta`; that tool is local-only.
The handle summary contains only a sequence preview and no checksum. In this
handle-only workflow verify returned length/TSS/strand/source metadata and tool
errors; do not claim to have checked every base or computed a sequence hash.
For exact byte-level provenance, separately acquire and hash the full reference
bases from the recorded assembly/region, checking that source provenance matches.

Despite acquisition tool names, bases can come from the bundled cache, UCSC,
or Ensembl. `meta.source`, `meta.locus_source`, `meta.assembly`,
`meta.catalog_release`, and optional stale metadata reveal this; `data.source`
may be only the acquisition channel. See [sequence acquisition](sequence-acquisition.md).

## Prediction

`predict_promoter`, `predict_splice`, `predict_enhancer`, `predict_chromatin`,
`predict_expression` each take **exactly one** of `sequence_ref` or `sequence`,
plus optional `model` and `sequence_name`. With a handle, its stored name wins.
Expression also needs `description` and, for longer-than-9,198-bp input,
`tss_index`. These two semantic requirements are described by the tools even
where JSON Schema does not mark the arguments required.

Current hosted prediction schemas do **not** expose REST `options.threshold`,
`site_types`, `format`, or an async preference. Use REST when those controls are
needed; do not invent corresponding MCP keyword arguments.

Annotation is `find_genes`, not `predict_annotation`. It takes a sequence or
handle, not a `region`. `find_genes_and_predict_expression` likewise takes a
sequence/handle plus required experimental `description`, with no region or
`tss_index` argument. Both run async internally. `wait=True` (default) returns
the result or a timeout error, not a detached job handle.

**The anonymous demo disables `get_job`, `list_jobs`, and `wait=False`.** With
an own-key session, `wait=False` returns `{data: {job_id, status: "submitted"}}`
to poll with `get_job(job_id)`. This MCP status differs from REST submission's
`"accepted"`. `list_jobs(limit=...)` accepts 1–100 (default 20), whereas REST
allows up to 500. Neither surface exposes pagination.

## Discovery and resources

`list_models(task)` returns the flat `{task, default_model, models}` object.
Discover and record the resolved model ID, organism, window and request bounds.
Resources are `gi://models`, `gi://docs/tasks`, `gi://openapi.json`,
`gi://sequences`, `gi://jobs/recent`, and `gi://account`. The account resource
identifies demo/byok mode; recent jobs is unavailable in demo mode. A resource
being listed does not prove that the current principal may read its content.

## Worked sequence of tool calls

This is host pseudocode, not a Python SDK. Discovery/acquisition was exercised;
the inference calls below are illustrative and consume inference quota.

```text
h = fetch_region(region="chr11:5,225,000-5,235,000")
find_genes(sequence_ref=h.data.ref, wait=True)
find_genes_and_predict_expression(sequence_ref=h.data.ref,
    description="polyA plus RNA-seq; Homo sapiens K562", wait=True)

w = fetch_gene_for_expression(gene="HBB")
# Check w.data.length == 9198 and w.data.tss_source == "canonical-transcript".
# Retain w.meta assembly/source and w.data strand/TSS/region.
predict_expression(sequence_ref=w.data.ref,
    description="polyA plus RNA-seq; Homo sapiens K562")

# No inference: inspect/load the public positive-control sequence.
d = load_demo_sequence(name="promoter_tp53")
# Inference only when requested:
predict_promoter(sequence_ref=d.data.ref)
```

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":4223,"sha256":"dfd1e491e566df6057a8fc0b8410223b17d806e30203e5c0127234641114f0a0"} -->
````markdown
# Contract review — 2026-10-01

Reviewed all five original skill/reference files against the deployed OpenAPI,
current official guides, live MCP discovery, and released `gi-mcp` source.
The served API identifies itself as **2026.09.22.2 (af902d84)** with
**`x-contract-revision: 16`**; the released local adapter is **0.1.0a21**.

## Primary sources

- [Live OpenAPI](https://api.genomicintelligence.ai/v1/openapi.json): all 12
  operations, auth exceptions, literal task requests, options, response schemas,
  job status/limit semantics, extension fields, and VCF boundary.
- [REST guide](https://docs.genomicintelligence.ai/rest-api): transport,
  text-format restrictions, input/output envelopes and contract revision.
- [Task guide](https://docs.genomicintelligence.ai/tasks): interpretation,
  strand/token-span limitations, description sensitivity, composite behavior,
  and VCF workflow's unfinished scientific output.
- [Limits](https://docs.genomicintelligence.ai/reference/limits) and
  [errors](https://docs.genomicintelligence.ai/reference/errors): 20,000-site
  splice response cap, error-details exception, burst/rpm distinction,
  timeouts and retention. The splice cap is not structurally declared in the
  reviewed OpenAPI; do not infer its absence from the schema alone.
- [MCP guide](https://docs.genomicintelligence.ai/mcp), hosted
  `https://mcp.genomicintelligence.ai/mcp` self-description, and
  [gi-mcp 0.1.0a21](https://pypi.org/project/gi-mcp/0.1.0a21/): acquisition
  envelopes, demo restrictions, cached/UCSC reference sources, canonical-TSS
  fallback, and fixed minus-strand window math. Published wheel SHA-256 was
  checked before source inspection.
- Ensembl [symbol lookup](https://rest.ensembl.org/documentation/info/symbol_lookup),
  [ID lookup](https://rest.ensembl.org/documentation/info/lookup), and
  [region sequence](https://rest.ensembl.org/documentation/info/sequence_region):
  public routes, species aliases, expanded transcripts and sequence bounds.
  Current indexed official docs were readable; direct requests failed below.

## What was executed

- Public `/health`, live schema and all six `/v1/tasks/{task}/models` calls
  returned HTTP 200; discovery output was checked against the served schema.
- Empty-body unauthenticated POSTs to all eight task/workflow operations and
  GETs to both protected job endpoints returned HTTP 401 error envelopes.
  These verify auth behavior only, not predictions or input validation.
- Hosted MCP initialize, tools/resources/prompts discovery, model lookup,
  four resource reads and three reference acquisition calls succeeded at the
  transport layer. Acquisition payloads confirmed `data.ref`, lengths and HBB
  minus-strand TSS geometry. Demo recent-jobs/resource and list-jobs behavior
  returned the documented unavailable error rather than any user's history.
- Direct Ensembl HBB symbol lookup, stable-ID lookup and a 100-bp region call
  returned HTTP 500. Hosted HBB acquisition used catalog/cache; the small region
  used UCSC, so those successes do not establish Ensembl availability.
- 24 local checks exercised the documented Python blocks with mocked HTTP,
  including all six URLs/bodies, expression context/index, bounded 202-to-200
  polling, timeout/failed-job behavior, strand-dependent coordinate identity,
  and validation of recorded public responses.

- Released adapter functions were exercised with synthetic reference bytes:
  both strand-dependent TSS windows, both canonical/gene-body fallback flags,
  and IUPAC reverse-complement behavior passed without upstream requests.

## Limits of this review

No authenticated GI inference, free-demo inference, variant workflow, object
storage write, model weights or biological benchmark was run. Biological
outputs, timing claims, runtime 422s, text exports and paid tiers are supported
by the current published contract/guides, not end-to-end inference evidence.
MCP deployment and released adapter source are separate evidence; a version
number alone cannot establish that every deployment behavior matches a wheel.
Canonical transcript provenance and correct coordinate math do not validate an
active tissue-specific TSS or a model's scientific accuracy.

````

<a id="resource-dec77479f227dc43"></a>

### `references/sequence-acquisition.md`

<!-- embedded-resource: {"path":"references/sequence-acquisition.md","encoding":"utf-8","bytes":6252,"sha256":"200d7f914c2a4b2cb39f0e27f359fbc6b2df46f36a775af6c0aaec66623b87f4"} -->
````markdown
# Sequence acquisition and TSS coordinates

Acquire reference sequence by gene or genomic region, then submit it to GI.
Ensembl REST is public; GI REST prediction needs a key. `find_genes` is a
prediction tool, **not** a sequence acquisition tool.

## What the MCP acquisition tools actually retrieve

In reviewed `gi-mcp` 0.1.0a21, gene metadata first uses a bundled coordinate
catalog, then cached/live Ensembl lookup with stale-cache fallback. Sequence
bytes use cache, UCSC, Ensembl, then stale cache. The server may therefore answer
without a current Ensembl request. Record `meta.source`, `locus_source`,
`assembly`, `catalog_release`, and any stale indicators, along with `data.region`,
`strand`, and gene/transcript identifiers. Hosted HBB expression acquisition in
this review returned a catalog locus and cached GRCh38 bases; a 100-bp region
returned UCSC bases. Neither was a live Ensembl lookup.

The default human assembly is GRCh38. Use explicit Ensembl production names
for portable non-human requests (for example `mus_musculus`,
`drosophila_melanogaster`). Some aliases such as `human` and `mouse` are accepted;
the old blanket claim that `mouse` is rejected was incorrect. Do not silently
substitute assemblies: the GI VCF workflow separately targets GRCh37.

Reference acquisition does not incorporate a sample's variants or edits. Supply
validated local sequence for variant-bearing, synthetic or non-reference input.
The acquisition layer can admit broader IUPAC bases than the prediction API's
A/C/G/T/N alphabet. For raw-base input check before prediction and record any
deliberate masking; a handle-only preview cannot establish the whole alphabet.
For handles, surface any prediction-time alphabet failure and reacquire the
bases if a correction is needed rather than guessing from the preview.

## Direct Ensembl REST routes

| Purpose | Public GET route | Important parameters/result |
|---|---|---|
| Gene symbol | `/lookup/symbol/{species}/{symbol}` | `expand=1` includes transcripts; JSON contains gene coordinates, strand and assembly |
| Stable ID | `/lookup/id/{id}` | `expand=1` for gene transcripts; verify returned object type/species |
| Sequence region | `/sequence/region/{species}/{region}` | Region `11:5222473..5231670:-1`; request `Content-Type: text/plain` or FASTA and parse exactly one record |

Coordinates are **1-based, inclusive**; sequence length is `end - start + 1`.
A `strand=-1` region returns the reverse complement, so do not reverse it again.
Ensembl documents a 10-Mb region maximum; GI still accepts only up to 500,000 bp.
Use bounded HTTP timeouts, honor rate-limit responses, and validate status,
content type, alphabet and exact length before passing a response as DNA.
A successful HTML response is not sequence.

The [symbol lookup](https://rest.ensembl.org/documentation/info/symbol_lookup),
[ID lookup](https://rest.ensembl.org/documentation/info/lookup), and
[region sequence](https://rest.ensembl.org/documentation/info/sequence_region)
contracts were source-reviewed. Direct Ensembl documentation and sequence
probes returned HTTP 500 during this review; the equivalent hosted acquisition
checks succeeded through its cache/UCSC paths. Treat direct-network availability
as unverified, not a reason to claim the endpoint is retired.

## Expression: select a transcript, then build the window

Expression scores one half-open slice
`sequence[tss_index - 4599 : tss_index + 4599]`. In a 9,198-bp gene-sense
window the **TSS base is at offset 4,599**: 4,599 upstream bases, the TSS base,
and 4,598 downstream bases. Its asymmetry reverses in genomic coordinates.

Use the intended transcript, or explicitly choose Ensembl's canonical transcript
from the expanded lookup. On plus strand its TSS is transcript start; on minus
strand it is transcript end. Gene-body boundaries can differ substantially and
are not a substitute. Canonical status is a reference convention, not evidence
that this transcript is active in the assayed cell type.

The MCP helper prefers a canonical transcript but **falls back to the gene
boundary if none is available**. Check `data.tss_source == "canonical-transcript"`
or resolve the intended transcript yourself; an exact 9,198-bp length alone
does not establish correct TSS placement.

```python
def expression_region(tss, strand):
    """Return 1-based inclusive genomic bounds with gene-sense TSS offset 4599."""
    if not isinstance(tss, int) or isinstance(tss, bool) or tss < 1:
        raise ValueError("tss must be a positive 1-based integer")
    if isinstance(strand, bool) or strand not in (-1, 1):
        raise ValueError("strand must be +1 or -1")
    start, end = ((tss - 4599, tss + 4598) if strand == 1
                  else (tss - 4598, tss + 4599))
    if start < 1:
        raise ValueError("TSS window extends before chromosome start")
    return start, end

# HBB minus-strand canonical TSS in the reviewed GRCh38 reference:
assert expression_region(5227071, -1) == (5222473, 5231670)
# After fetching with strand=-1, 5231670 - 4599 == 5227071.
```

Also reject a chromosome-end truncation: check the returned length is exactly
9,198 and preserve the transcript accession/version, assembly and fetch region.
For a wider gene-sense locus, compute `tss_index = tss - start` on plus strand
or `end - tss` on minus strand, after stripping sequence whitespace. Require
`4599 <= tss_index <= len(sequence) - 4599`. Direct expression does not pad or
find TSSs. Verify `meta.sequence_length`, `data.input.tss_index`, and
`meta.task_specific_counts.scored_window` against those expected values.

## Other tasks

Gene-body sequence is appropriate only when it includes the relevant regulatory
context. For promoter work fetch upstream/flanking sequence or a TSS-centered
region; an unflanked gene body can omit the promoter. For splice, keep transcript
orientation and sufficient locus context. For annotation and the composite,
plus-strand genomic input gives straightforward coordinate mapping while models
can find transcripts on both strands. Match the chosen model's organism and
context window (2,000/15,000/249/1,000 bp for current promoter/splice/enhancer/
chromatin defaults); a request above its admission floor can still be padded.

````

<a id="resource-ff8e04a5fbde73d4"></a>

### `references/tasks.md`

<!-- embedded-resource: {"path":"references/tasks.md","encoding":"utf-8","bytes":12924,"sha256":"094dc336002abd1d8396c48ccafb1c11b4ba5a19e5612d4ab14ead4b1d19fe18"} -->
````markdown
# Tasks Reference

Six DNA-sequence tasks, each its own published REST operation —
`POST /v1/tasks/promoter/predict`, `/v1/tasks/splice/predict`,
`/v1/tasks/enhancer/predict`, `/v1/tasks/chromatin/predict`,
`/v1/tasks/annotation/predict`, `/v1/tasks/expression/predict` — with body
`{sequence, sequence_name?, model?, options?}`, returning a `{data, meta}`
envelope. Each path is a literal string, and each carries its own request schema,
its own `minLength`, and its own closed `options` object; there is no shared
`PredictRequest`. On MCP, use `predict_<task>(sequence_ref=...)`, except annotation is
`find_genes(sequence_ref=...)`.

**Omit `model` to get the task's default** — the API resolves it server-side
(`model` is optional: *"If omitted, the task's default model is used."*). Default
model **IDs are deliberately not listed here**: defaults change and old IDs are
retired, so a hardcoded ID is a future hard failure. Discover them at call time
with `GET /v1/tasks/{task}/models` (REST) or `list_models(task)` (MCP), and
**never invent one**.

Source of truth for bounds: the live OpenAPI at
<https://api.genomicintelligence.ai/v1/openapi.json>.

| Task | Recommended mode | Accepted length | `context_window_bp` | Default architecture |
|---|---|---|---|---|
| promoter | sync | 300–500,000 bp | 2,000 bp | sliding-window; human/mammalian |
| splice | sync | 100–500,000 bp | 15,000 bp | BigBird (long-context) |
| enhancer | sync | 50–500,000 bp | 249 bp | DeepSTARR — ***Drosophila*** |
| chromatin | sync | 200–500,000 bp | 1,000 bp | DeepSEA — hundreds of tracks |
| expression | sync | **9,198–500,000 bp** (scores one 9,198 bp window) | n/a (`trained_window_bp` 9,198) | log(TPM+1) |
| annotation | async | 1,000–500,000 bp | n/a | de-novo transcripts; sync JSON above 200,000 bp (`x-sync-limit-bp`) is `413 sync_too_large` |

`Recommended mode` is guidance, not a constraint — every task accepts both. Omit `Prefer` for a synchronous `200`; send `Prefer: respond-async` for a `202` plus `GET /v1/tasks/jobs/{job_id}`. The one enforced limit is per operation: where `/v1/openapi.json` publishes `x-sync-limit-bp` on a `POST`, a synchronous JSON request above that length is `413 sync_too_large` — 200,000 bp on `annotation` and 50,000 bp on the composite workflow in contract revision 16. Read the field rather than memorising the numbers. Annotation BED/GFF3 remains synchronous above its JSON cap and can time out; the other five predict tasks have no hard sync cap.

The minimum is published as `minLength` on each task's request schema and enforced
before any model loads. There are **no per-model floors**: a task's floor is the
strictest its models need, and every model stays listed and loadable.

**Floor ≠ regime.** A request above the floor but shorter than the selected
model's `bio_spec.context_window_bp` is accepted and scored — against a window
padded out to the context window. Enhancer is the sharp case: the floor is 50 bp
while the context window is 249 bp, so 50–248 bp is scored mostly on padding.
Compare your length against `context_window_bp` to know whether the model saw
real sequence.
Longer-than-context input is fine — the scanner steps a prediction window at a
time and pads only the final partial window.

Under the floor and over the cap are both `422 validation_failed` at
`loc ["body","sequence"]`; over-length is **not** a `413`. All lengths are
measured after whitespace is stripped.

`options` is typed and closed (`additionalProperties: false`) per task — an
unknown key is a hard `422` (`type: "extra_forbidden"`), never ignored:

| Task | `options` keys |
|---|---|
| promoter | `threshold` (0–1, default 0.5) |
| splice | `threshold` (0–1, default 0.5), `site_types` (subset of `["donor","acceptor"]`, default both) |
| enhancer | *(none)* |
| chromatin | `threshold` (0–1, default 0.5) |
| annotation | `batch_size` (1–128, default 8), `shift_coordinates`, `reverse_complement` (default true) |
| expression | `description` — **required**, and the only key |
| composite | `description`, `annotation_model`, `expression_model`, `batch_size`, `shift_coordinates` |

Per-task output `format` values (an unsupported one is `415 unsupported_format`,
never a silent fallback to JSON; text formats are synchronous-only): promoter
`json|bed|bedgraph`, splice `json|bed|gff3`, enhancer `json|bedgraph`, chromatin
`json|bed`, annotation `json|bed|gff3`, expression JSON only.

## Reading outputs

Narrow on `data.task`. The six tasks declare `data.model`, `data.input`, and
`data.summary`; **summary keys are deliberately outside the stable contract**.
Nested region/window/site records are open objects, so inspect actual records
instead of assuming every record has `name` or `strand`. Preserve input
coordinates and orientation separately. Stable counts live in
`meta.task_specific_counts`, not summary aliases:

| Task | Declared data fields | Declared counts |
|---|---|---|
| promoter | `regions`, `window_details` | `windows_processed`, `regions_found` |
| splice | `sites`, `tracks`, `window_details` | `windows_processed`, `sites_found` |
| enhancer | `windows`, `tracks` | `windows_processed` |
| chromatin | `windows`, `tracks` | `windows_processed`, `total_annotations` |
| annotation | `transcripts` | `transcripts_found` |
| expression | `prediction` | `tss_index`, `scored_window` (schema permits null; check before use) |

## promoter

Sliding-window classification, with promoter regions and individual window scores.
Current public discovery includes human, Drosophila, yeast, and Arabidopsis
models. Check the chosen model's organism and window; the default is human.
A predicted region is a model output, not experimentally established promoter
activity or a transcription start site annotation.

## splice

The default BigBird model is strand-specific. Submit transcript orientation;
reverse-complement a minus-strand locus before scoring. The official contract
warns that wrong-strand input still yields plausible, high-scoring sites.
Neither confidence, count, nor the presence of GT/AG motifs validates orientation.
There is no promised strand field on a site; track orientation caller-side.

`start`/`end` bound a scored BPE **token span**, typically 4–8 bases, with
`token_index` identifying the token. They do not identify a base-resolution
junction. GFF3 exports retain this span semantics. Do not report an invented
single-base donor/acceptor coordinate or treat overlap with a reference junction
as exact localization.

More than **20,000 emitted sites** causes `422 validation_failed`; the service
rejects the request rather than returning a truncated list. The check occurs
during inference, so an accepted input length does not guarantee success.
`details` can contain `record_count`, `maximum_records`, `sequence_length`, and
`threshold` instead of `details.errors`. Avoid threshold zero: the official
limits guide recommends `1e-3` for low-threshold exploration. Increasing a
threshold changes recall; record it and do not equate a filtered list with every
biological splice site. This cap is documented in the guide but not represented
as an `x-` extension or typed detail schema in revision 16.

## enhancer

Current DeepSTARR models target **Drosophila**, returning continuous developmental
and housekeeping activity scores per window. The scores are not calibrated
probabilities or human enhancer evidence. `data.windows` and `data.tracks` are
the declared outputs; summary aliases are display-only.

## chromatin

The current DeepSEA models score 919 ENCODE features, grouped into eight track
categories (DNase, CTCF, Pol2, c-Myc, H3K27ac, H3K27me3, H3K4me1, Other).
The API declares `data.windows` and `data.tracks`; do not promise an unfiltered
919-column matrix. `options.threshold` gates reported labels and
`meta.task_specific_counts.total_annotations` counts reported annotations.

## expression
Expression as **log(TPM+1)** from a fixed window. Its operation is
`POST /v1/tasks/expression/predict`, schema `ExpressionPredictRequest` — alone
among the six it requires `options` as well as `sequence`. Body:
`{sequence, options, tss_index?, sequence_name?, model?}`, closed to unknown
fields. Three enforced requirements, each a `422` when violated:

1. **9,198–500,000 bp.** The model scores exactly one 9,198 bp window
   **centred on the TSS** — `sequence[tss_index-4599 : tss_index+4599]` — but
   the endpoint accepts up to 500 kb and slices for you. Below 9,198 bp is
   rejected; nothing is padded or truncated.
2. **`tss_index`** — 0-based TSS offset into the **whitespace-stripped**
   sequence. Required unless the sequence is exactly 9,198 bp (where it defaults
   to 4,599, the only legal value). Bounds:
   `4599 ≤ tss_index ≤ len(sequence) − 4599`. The server does not find the TSS
   for you and does not reverse-complement — submit gene-sense.
3. **`options.description`** — a cell-type / assay string (e.g. `"K562 cells"`).
   Required, and the only key `options` accepts here.

Whitespace is stripped before lengths and `tss_index` are interpreted, so a
line-wrapped FASTA *body* can be pasted verbatim — but a `>` header line cannot
(it fails the A/C/G/T/N alphabet check), and offsets must be counted on the
stripped string, not on file characters.

Result: `data.prediction.expression_log_tpm` (and `expression_tpm`).
`meta.task_specific_counts` carries `tss_index` and `scored_window`
(`[start, end]`, always 9,198 wide) — assert on it, because an in-range but
wrong `tss_index` scores the wrong window with a `200`. `data.input` echoes only `sequence_name`, `description`, and `tss_index`
in revision 16. Read the submitted length from `meta.sequence_length` and the
window from `meta.task_specific_counts.scored_window`; do not read removed
`data.input.scored_window` or `data.input.submitted_sequence_length` fields.
The exact description text conditions the score: hold it fixed in comparisons.
Canonical transcript selection is a reference convention, not proof of the
biologically active TSS in the assayed cell type.

Both `tss_index` failures come from a whole-model validator and so report at
`loc: ["body"]`, **never** `body.tss_index`. Match on
`error.code == "validation_failed"` — never on `loc`.

## annotation
De-novo gene / transcript structure — transcript intervals and strand, no
reference annotation. **Run it async** (`Prefer: respond-async` is available on
every predict operation; annotation is the one that most often needs it):
submit with
`Prefer: respond-async` → `job_id`; poll `GET /v1/tasks/jobs/{job_id}` until it
returns `200`. `data.transcripts` lists each transcript with `name`, `start`,
`end`, `strand`, `score`, plus structure fields (`length`, `tss_position`,
`polya_position`, `transcript_type`, `exons`, `introns`, `cds`).

## Composite: find genes + predict expression
"What genes are in this region, and how are they expressed?" — MCP
`find_genes_and_predict_expression(sequence_ref, description)` takes a **handle,
not a region** (acquire one with `fetch_region` first); `description` is
required. It finds genes in the sequence
and returns an expression prediction per gene. The composite does its own gene
finding and windowing, so it has **no** 9,198 bp floor and takes **no**
`tss_index`.

Over REST it is a single published operation:
`POST /v1/workflows/find-genes-and-predict-expression`, request
`FindGenesAndPredictExpressionRequest` — `sequence` 1,000–500,000 bp and
`options` both required, and `options.description` required in `FindGenesAndPredictExpressionOptions` in revision 16.
A missing/empty description fails validation. Optional: `annotation_model`,
`expression_model`, `batch_size` (1–128, default 8), `shift_coordinates`.

It cuts a TSS-centred 9,198 bp window per discovered gene, padding with `N` up to
half the window rather than dropping an edge gene — the direct expression route
refuses to pad at all. `meta.task_specific_counts` =
`{genes_found, genes_predicted, genes_skipped}` with
`genes_predicted + genes_skipped == genes_found`; per-gene causes in
`data.expression_predictions[].skip_reason`. Check `skipped` before interpreting
the per-gene `expression` (log(TPM+1)) and `expression_tpm` fields; there is no
required nested `prediction` object on a composite gene record.

Above **50,000 bp** (its `x-sync-limit-bp`) it forces async: a synchronous JSON
request over that size is `413 sync_too_large` with
`error.details = {sequence_length, threshold}`. Retry the same body with
`Prefer: respond-async`. `annotation` carries the same guard at 200,000 bp; no
other predict task publishes one today.

The equivalent by hand is `annotation` to discover genes, then one `expression`
call per gene with that gene's window and `tss_index` — useful when you want
per-gene control, though you then own the TSS-centring the composite does for
you.

````
