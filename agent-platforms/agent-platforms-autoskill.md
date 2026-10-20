---
name: agent-platforms-autoskill
description: "Analyzes user-requested Screenpipe history windows to detect repeated research workflows, match existing scientific skills, and stage new skill drafts or composition recipes for review. Requires a reachable Screenpipe HTTP API, normally on localhost:3030. Detection and embedding inference run locally; the selected LLM receives redacted app/title cluster summaries and matched skill descriptions. Use only when the user explicitly asks to analyze their recent work and propose skills."
relations: "agent-platforms-pi-agent, engineering-developer-tooling-engineer, specialized-mcp-builder"
metadata:
  category: "agent-platforms"
  display-name: "autoskill"
  source-file: "agent-platforms/agent-platforms-autoskill.md"
  updated: "2026-10-20"
  color: "#1D4ED8"
  vibe: "Analyzes user-requested Screenpipe history windows to detect repeated research workflows, match existing scientific skills, and stage new skill drafts or composition recipes for review."
---

# autoskill

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize agent-platforms-autoskill --output /tmp/agent-platforms-autoskill-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Native-layout helper boundary

The embedded autoskill authoring helpers target native directory-based loaders, not this single-file catalog. They are reference workflows, not the maintenance authority for this collection. Do not run their default discovery/promotion settings against this collection or its parent directory. Use an explicitly authorized separate native-layout target for those workflows; use `collection.sh` to maintain this collection. History capture, model calls, and proposal promotion remain opt-in and require the original privacy safeguards.

> **Requires a running [screenpipe](https://github.com/screenpipe/screenpipe) daemon.** This skill has no alternate data source — it reads exclusively from the local screenpipe HTTP API (default `http://localhost:3030`). If the daemon isn't running, `run()` raises `ScreenpipeUnreachable` with install instructions.

> **Network access & environment variables.** This skill makes authenticated HTTP requests to (a) the user's local screenpipe daemon on loopback, and (b) the user-configured LLM backend — one of `http://localhost:1234/v1` (LM Studio, default), `https://api.anthropic.com` (opt-in Claude), or a user-supplied BYOK Foundry gateway. The adapters read `SCREENPIPE_TOKEN`, `LM_API_TOKEN`, `ANTHROPIC_API_KEY`, and `FOUNDRY_API_KEY` for the corresponding configured service. HTTPX also honors its standard proxy and CA environment settings; sentence-transformers uses Hugging Face cache/download settings. Opt-in cloud backends receive redacted cluster summaries and matched skill descriptions. Embedding-model installation may also download public model files; local inference does not imply zero network access.

## Overview

Turn the user's own workflow history — captured passively by the local [screenpipe](https://github.com/screenpipe/screenpipe) daemon — into new skills. This skill is on-demand: the user invokes it with a time window, it queries screenpipe's local HTTP API, clusters repeated workflow patterns, compares each pattern against the existing skills in this repo, and produces a staged folder of proposals the user can review, edit, and promote.

## When to Use This Skill

Invoke this skill when the user asks to:
- "Analyze my last 4 hours / day / week and propose new skills."
- "Look at what I've been doing and tell me what's not covered yet."
- "Draft a skill from my recent workflow."
- "Find composition recipes for workflows I repeat."

Do **not** invoke it for one-off questions about screenpipe itself, for real-time screen queries, or without an explicit user request — the skill analyzes sensitive local content and must stay explicitly user-triggered.

## Privacy Posture

- **Configure capture filtering in Screenpipe before collecting history.** `references/screenpipe-config.yaml` is a checklist of literal, case-insensitive app/title substrings, not a Screenpipe-importable YAML file. Apply them in Screenpipe settings or as repeated `--ignored-windows` arguments; `*` is not a glob. Check exclusions with synthetic windows. Filtering cannot remove sensitive material already captured or guarantee complete exclusion.
- **Raw OCR is not sent to the synthesis backend by this pipeline.** `scripts/fetch_window.py` pulls data over localhost HTTP. `scripts/cluster.py` reduces the timeline to app/duration/title summaries. `scripts/redact.py` scrubs recognizable emails, API keys, bearer tokens, and selected phone formats as defense-in-depth before any cluster summary reaches the LLM.
- **LLM backend defaults to `local`.** Use an already installed chat model served by [LM Studio](https://lmstudio.ai/); its exact server model ID belongs in `local.model`. Summaries stay on the machine only while this endpoint is loopback. A remote HTTPS endpoint also sends summaries off-host. Cloud backends (`claude`, `foundry`) remain opt-in. Detection and embedding inference run locally regardless of backend choice.
- **Dry-run mode** (`--dry-run`) skips skill matching and LLM synthesis and writes a clustered `plan.md`. Review the retained app names and window titles before selecting a cloud backend; the regex scrubber does not guarantee anonymization or removal of unpublished research details.
- **TLS for localhost** (optional, for corporate policy): see `references/https-proxy.md` for the Caddy pattern.

## Prerequisites

### 1. Screenpipe daemon

Either install the official release or build from source. Either way the daemon binds HTTP on `localhost:3030` by default.

**From source** (recommended if you want the CLI daemon without the desktop GUI):

```bash
git clone --depth 1 https://github.com/screenpipe/screenpipe.git
cd screenpipe
cargo build -p screenpipe-engine --release
# System deps (macOS): cmake + full Xcode.app (not just Command Line Tools).
#   brew install cmake
#   # if xcodebuild plug-ins error: sudo xcodebuild -runFirstLaunch
./target/release/screenpipe doctor   # confirm permissions + ffmpeg
./target/release/screenpipe record --disable-audio --use-pii-removal \
  --ignored-windows "1Password" --ignored-windows "Bitwarden" \
  --ignored-windows "Private Browsing" --ignored-windows "Incognito"
```

This source-build example is illustrative and was not compiled in the API review. Check the installed `screenpipe record --help`; permissions and system dependencies vary by platform/release. On macOS, grant the requested Screen Recording/Accessibility permissions and relaunch. Review the full deny-list before real capture.

### 2. Screenpipe API token

Current Screenpipe enables API auth by default; protected routes such as `/search` require a bearer token even on loopback. `/health` is exempt, so a successful health check does not validate search authorization. For an authenticated instance, retrieve its local API token:

```bash
export SCREENPIPE_TOKEN="$(screenpipe auth token)"
```

(Or set `screenpipe.token` directly in `config.yaml` — env var is preferred since it keeps secrets out of version control.)

Screenpipe connections permit HTTP only on loopback; remote endpoints require HTTPS.
Generated draft names must be valid skill names, so model output cannot write outside the proposal directory.

### 3. Python environment

Create a separate environment; do not add scientific dependencies to the repository environment:

```bash
uv venv .venv-autoskill --python 3.12
uv pip install --python .venv-autoskill/bin/python httpx==0.28.1 pyyaml==6.0.3 sentence-transformers==6.1.0
source .venv-autoskill/bin/activate
```

The public `sentence-transformers/all-MiniLM-L6-v2` model downloads on first use. For an existing cache, set `embeddings.local_files_only: true` to prevent download attempts. Its 384-dimensional embeddings truncate inputs beyond 256 word pieces; long summaries may lose detail. Similarity is a retrieval heuristic, not proof of workflow equivalence.

### 4. Local LLM (default path) — LM Studio

- Install [LM Studio](https://lmstudio.ai/).
- Choose a chat model already installed on your machine (`lms ls`). Match the context length to its supported limits and available memory; no particular GPU fit is assumed.
- Load it with a stable identifier and start the API server explicitly:

```bash
lms load <installed-model-key> --identifier autoskill-local
lms server start --port 1234
lms server status
```

This setup is illustrative; no model was downloaded or inferred during this review. `lms load` does not itself start the HTTP server. If LM Studio's **Require Authentication** option is enabled (0.4.0+), set `LM_API_TOKEN` to a token created in its server settings. `doctor` checks the configured ID against `/v1/models`; the list can include JIT-loadable models and does not prove inference succeeds.

### 5. Cloud LLM backends (optional, opt-in)

Only if you explicitly opt out of local:
- `claude`: set `ANTHROPIC_API_KEY`, flip `backend: claude` in `config.yaml`.
- `foundry`: set `FOUNDRY_API_KEY`, flip `backend: foundry`, and set `foundry.endpoint` to `https://<resource>.services.ai.azure.com/anthropic` (or a gateway with that same Messages contract). Set `foundry.model` to the deployment name. This adapter supports API-key auth, not Entra token acquisition; Entra-only deployments need a different client.

## Architecture

```
screenpipe daemon (user-installed)
        │  HTTP on localhost:3030
        ▼
scripts/fetch_window.py    → normalized timeline events
scripts/redact.py          → regex scrub (defense-in-depth)
scripts/cluster.py         → sessions + clusters (local only)
scripts/match_skills.py    → top-k vs discovered skills (local embeddings)
scripts/synthesize.py      → LLM judge: reuse / compose / novel
        │
        ▼
~/.autoskill/proposed/<timestamp>/        (default; override with --out)
  ├── report.md
  ├── composition-recipes/<name>/SKILL.md
  └── new-skills/<name>/SKILL.md

scripts/promote.py         → user-approved proposal → skills/<name>/
```

## Workflow

The skill ships a unified CLI at `scripts/autoskill.py` with three subcommands:

```bash
python scripts/autoskill.py doctor --config config.yaml --skills-dir skills
python scripts/autoskill.py run --start <ISO-start> --end <ISO-end> --config config.yaml
python scripts/autoskill.py promote --proposed <proposal-dir> --skills-dir skills --name <skill>
```

### 0. Preflight with `doctor`

Before a full run, check connectivity and backend configuration:

```bash
python scripts/autoskill.py doctor \
  --config config.yaml \
  --skills-dir skills
```

The report covers `config` (backend choice valid), `skills_dir` (exists), `screenpipe` (public health endpoint reachable), and `llm` (LM Studio lists the configured model, or a cloud API key is present). It does not fetch history, verify Screenpipe search auth, test cloud credentials, run inference, or load embedding weights. Non-zero exit on any failure, with the offending line marked `error`.

### 1. Run the pipeline

```bash
export SCREENPIPE_TOKEN="$(screenpipe auth token)"
python scripts/autoskill.py run \
  --start "2026-04-17T00:00:00Z" \
  --end   "2026-04-17T23:59:59Z" \
  --config config.yaml \
  --skills-dir skills
```

Proposals land in `~/.autoskill/proposed/<timestamp>/` by default, keeping experimental output out of the skills repo. Pass `--out PATH` to override.

Internally:
1. **Fetch** — `fetch_window` uses `/search` with a fixed time window and limit/offset pagination, explicitly disables cloud results, frame images, and API `filter_pii` (which can call a remote enclave). It normalizes OCR/UI/accessibility/input/audio rows to `{ts, app, window_title, text, content_type}`. Memory/parsed records are skipped with a warning because they are not activity events. Malformed or incomplete pagination fails instead of producing a silently partial report.
2. **Redact** — `redact` scrubs recognizable secret patterns from event text, app names, and window titles as defense-in-depth over screenpipe's own PII removal.
3. **Cluster** — `segment_sessions` splits on idle gaps (default 10 min) and drops short sessions; `cluster_sessions` groups sessions by the ordered list of distinct apps and keeps clusters of size `min_cluster_size` (default 2).
4. **Match** — `load_skill_descriptions` reads frontmatter from every `SKILL.md` in `skills/`; `top_k_matches` ranks each cluster against all skills using local `sentence-transformers` embeddings (cosine similarity).
5. **Synthesize** — `synthesize` prompts the configured LLM backend to classify each cluster as `reuse`, `compose`, or `novel` and emit a SKILL.md body where appropriate.
6. **Report** — writes `<out_dir>/<ts>/report.md`, plus `new-skills/<name>/SKILL.md` or `composition-recipes/<name>/SKILL.md` for each proposal.

Add `--dry-run` to stop after clustering; this skips the LLM (and the sentence-transformers load), writing only `plan.md` for inspection.

### 2. Review and promote

Open `~/.autoskill/proposed/<ts>/report.md`, edit drafts in place, delete anything you don't want. Then:

```bash
python scripts/autoskill.py promote \
  --proposed ~/.autoskill/proposed/2026-04-17T14-30-00 \
  --skills-dir skills \
  --name zotero-pubmed-helper
```

# Packaging checks: run ./collection.sh check from the collection root; original scientific test harness is not bundled.

`promote` moves the directory into `skills/<name>/`, refusing to overwrite an existing skill. Exits non-zero with a friendly error if the proposal isn't found or the target already exists.

## Configuration

See `config.yaml` for the full shape. Default values (local-first):

```yaml
backend: local
local:
  endpoint: http://localhost:1234/v1   # LM Studio's Developer server
  model: autoskill-local

screenpipe:
  url: http://localhost:3030           # or https://screenpipe.local via Caddy

cluster:
  min_session_minutes: 5
  idle_gap_minutes: 10
  min_cluster_size: 2
```

To opt into a cloud backend:

```yaml
backend: claude                         # or foundry
claude:
  model: claude-opus-4-7
```

## Composition recipes vs new skills

- **compose**: the LLM judged that chaining existing skills covers the workflow. The emitted SKILL.md is intentionally thin — frontmatter + a "Workflow" section that invokes existing skills in order. The same agent runtime that discovered the skill can then invoke it end-to-end.
- **novel**: no combination of existing skills covers it. A fuller SKILL.md is drafted, still following repo conventions (frontmatter, Overview, When to Use, Workflow). The user should always review new-skill drafts before promoting.

## Testing

The skill is covered by a pytest suite at `tests/autoskill/` in the repository root. Each script is unit-tested in isolation with dependency injection (mock HTTP transport, stub backend, stub embedder):

```bash
uv run --with pytest python -m pytest tests/autoskill -q
# Packaging checks: run ./collection.sh check from the collection root; original scientific test harness is not bundled.
```

The 2026-09-30 review used synthetic events, mock HTTP transports, and a local fixture server. No real Screenpipe history, authenticated cloud inference, live LM Studio inference, or embedding-model download was used. See [API contract and source review](#resource-b156e4605934327b) for endpoint details and validation limits.

## Composition with other skills in this repo

The autoskill's embedding index discovers sibling `SKILL.md` files from the configured skills directory at run time. Workflows that look like scientific writing will match `scientific-writing` / `literature-review` / `citation-management`; figure work will match `scientific-schematics` / `generate-image` / `infographics`; slide prep matches `scientific-slides` / `pptx`; etc. When a cluster scores high against two or three sibling skills the emitted composition recipe names them explicitly, so the user's future agent invocations use the optimized paths already documented in this repo.


## Runtime notes

### Environment and dependencies

Requires Python 3.10+ with httpx, PyYAML, and sentence-transformers; Screenpipe and a local LM Studio server or an opt-in cloud LLM. Initial model installation needs network access.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "openclaw": {
    "primaryEnv": "SCREENPIPE_TOKEN",
    "envVars": [
      {
        "name": "SCREENPIPE_TOKEN",
        "required": false,
        "description": "Bearer token when the selected Screenpipe daemon has authentication enabled."
      },
      {
        "name": "LM_API_TOKEN",
        "required": false,
        "description": "Bearer token if the selected LM Studio server requires authentication."
      },
      {
        "name": "ANTHROPIC_API_KEY",
        "required": false,
        "description": "For Claude API calls during skill drafting."
      },
      {
        "name": "FOUNDRY_API_KEY",
        "required": false,
        "description": "Optional Foundry access for drafting."
      }
    ]
  }
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`.gitignore`](#resource-bc37d034bad56458)
- [`config.yaml`](#resource-d8d0422389f03d78)
- [`references/api-contracts.md`](#resource-b156e4605934327b)
- [`references/https-proxy.md`](#resource-802372ac410ecca2)
- [`references/screenpipe-config.yaml`](#resource-3b06d4dec1fa9a82)
- [`scripts/autoskill.py`](#resource-1d33eb6f7c7df9f2)
- [`scripts/backends.py`](#resource-f94af3f4044faf28)
- [`scripts/cluster.py`](#resource-01c38da1c2f950fd)
- [`scripts/doctor.py`](#resource-92afdcb4f2cf8229)
- [`scripts/fetch_window.py`](#resource-51b48f4ca2ede373)
- [`scripts/match_skills.py`](#resource-5fe3fe17f3507649)
- [`scripts/promote.py`](#resource-c9709c6aa54bc63a)
- [`scripts/redact.py`](#resource-2ad09ff198f9b911)
- [`scripts/run.py`](#resource-31f00059cd1ed0d3)
- [`scripts/synthesize.py`](#resource-7fe1d095357f0c6a)

<a id="resource-bc37d034bad56458"></a>

### `.gitignore`

<!-- embedded-resource: {"path":".gitignore","encoding":"utf-8","bytes":34,"sha256":"6f4ff2992c4e2558837e2e09c39ed2bba140658755b22d046aab810ea2c90ca0"} -->
````text
__pycache__/
*.pyc
.pytest_cache/

````

<a id="resource-d8d0422389f03d78"></a>

### `config.yaml`

<!-- embedded-resource: {"path":"config.yaml","encoding":"utf-8","bytes":2172,"sha256":"3c3a726ea464df52472964dfc1e67a1adcc08f6e0e5ec60facdd681cbceb3276"} -->
````yaml
# autoskill configuration
#
# LLM backend for skill synthesis. Detection/clustering always runs locally;
# only redacted cluster summaries are sent to the LLM.
#
# Local is the default; summaries stay local when the endpoint is loopback.
# Cloud backends (claude, foundry) are available for users who explicitly
# opt in; see the backend sections below.
backend: local    # local | claude | foundry

# Per-backend settings. Only the selected backend's block is used.
local:
  # LM Studio exposes an OpenAI-compatible server. Start it from the
  # "Developer" tab; the default port is 1234.
  endpoint: http://localhost:1234/v1
  # Load your installed model with --identifier autoskill-local, or use its
  # exact /v1/models ID. Set LM_API_TOKEN if server auth is enabled.
  model: autoskill-local

claude:
  model: claude-opus-4-7
  # api_key read from ANTHROPIC_API_KEY env var

foundry:
  endpoint: https://your-resource.services.ai.azure.com/anthropic
  model: claude-opus-4-7
  # model must be your deployment name; API-key authentication only.
  # api_key read from FOUNDRY_API_KEY env var

# Screenpipe HTTP endpoint. For TLS, point this at your local Caddy proxy
# (see references/https-proxy.md).
screenpipe:
  url: http://localhost:3030
  # Screenpipe requires a bearer token for its local API. Either set `token`
  # here, or export SCREENPIPE_TOKEN in your environment (preferred — keeps
  # the token out of version control). Retrieve with: `screenpipe auth token`.
  # token: your-token-here

# Embedding model for matching against existing scientific skills.
# Inference is local; initial installation can download from Hugging Face.
embeddings:
  model: sentence-transformers/all-MiniLM-L6-v2
  local_files_only: false  # true requires a pre-existing local model/cache

# Clustering thresholds.
cluster:
  min_session_minutes: 5        # skip sessions shorter than this
  idle_gap_minutes: 10          # new session after this much inactivity
  min_cluster_size: 2           # need this many similar sessions before proposing

# Local redaction is always applied to event text, app names, and titles.
# It is defense-in-depth, not complete anonymization.

````

<a id="resource-b156e4605934327b"></a>

### `references/api-contracts.md`

<!-- embedded-resource: {"path":"references/api-contracts.md","encoding":"utf-8","bytes":7579,"sha256":"7740d32a16705b888c03e14dce9dd69630b5e2601504a75de624a0a4fd549b75"} -->
````markdown
# Autoskill API contract review

Reviewed 2026-09-30. These adapters consume a user's already configured services.
No Screenpipe history was read during maintenance. Tests use invented events,
mock transports, and an ephemeral loopback HTTP fixture. Provider docs and
upstream source checks are not authenticated production verification.

## Screenpipe

Source snapshot: [screenpipe 1e77db8](https://github.com/screenpipe/screenpipe/tree/1e77db8243b6f774d5ba816ca7b2c4e909e24eba), specifically
[search](https://github.com/screenpipe/screenpipe/blob/1e77db8243b6f774d5ba816ca7b2c4e909e24eba/crates/screenpipe-engine/src/routes/search.rs),
[auth middleware](https://github.com/screenpipe/screenpipe/blob/1e77db8243b6f774d5ba816ca7b2c4e909e24eba/crates/screenpipe-engine/src/server.rs), and
[CLI arguments](https://github.com/screenpipe/screenpipe/blob/1e77db8243b6f774d5ba816ca7b2c4e909e24eba/crates/screenpipe-engine/src/cli/mod.rs).
The generated [search reference](https://docs.screenpipe.com/api-reference/search/search-screen-and-audio-content)
is useful but lags source for newer query options. No daemon release was installed,
started, built, or queried in this review.

- `GET /search`: `start_time`, `end_time`, `limit`, `offset`; JSON `data[]` with
  tagged `{type, content}` records and `pagination.{limit,offset,total}`.
  Autoskill requests `content_type=all`; advances by the raw row count, including
  skipped rows, until the total is reached. A fixed historical end time reduces
  drift, but limit/offset pagination is not an atomic snapshot; capture, backfill,
  or deletions can still change a running query. Narrow and rerun inconsistent windows.
- Explicit `include_cloud=false`, `include_frames=false`, `filter_pii=false` keep
  this query from requesting cloud results, images, or remote PII processing.
  Source describes `filter_pii` as enclave-backed, so do not enable it to achieve
  a supposedly local redaction pass. Already synced records present in the local
  database may still be searchable; configure Screenpipe itself separately.
- OCR/UI records use `timestamp`, `app_name`, `window_name`, `text`; input rows
  use `window_title`/`text_content`; audio can use `transcription` and has no app.
  Null optional strings normalize to empty strings. Memory records have creation
  times rather than activity timestamps; they and other non-timeline variants
  are skipped with a warning, not treated as screen sessions.
- Auth-enabled `/search` requires `Authorization: Bearer <local API token>`,
  including loopback. CLI comments about an unconditional localhost exemption
  are stale relative to actual middleware. `screenpipe auth token` resolves the
  local API key, not the separate cloud-session JWT. Some older/custom daemons
  can disable authentication; the client can omit its token in that case.
- `GET /health` is public. `doctor` checks reachability only and never probes
  `/search`; it does not prove credentials, capture permissions, or event flow.
- Capture exclusions use repeated `--ignored-windows` substring patterns,
  optionally `App::Title`. The bundled YAML is a checklist, not a daemon config.
  Do not claim that the prior invented `ignored_apps`/`content_types` keys or
  wildcard-wrapped titles protect captured data.

## LM Studio

[Chat Completions](https://lmstudio.ai/docs/developer/openai-compat/chat-completions),
[model list](https://lmstudio.ai/docs/developer/openai-compat/models),
[authentication](https://lmstudio.ai/docs/developer/core/authentication),
[model loading](https://lmstudio.ai/docs/cli/local-models/load).

- Base `http://localhost:1234/v1`; `POST /chat/completions` appends to that base
  (actual path `/v1/chat/completions`). Body includes the exact server model ID,
  one user message, and `stream=false`; read `choices[0].message.content`.
  Truncated, tool-call, non-text, or missing/null `finish_reason` responses fail
  instead of becoming drafts.
- LM Studio 0.4.0+ can require `Authorization: Bearer <API token>`.
  Set `LM_API_TOKEN` for both `/models` preflight and chat calls.
- `GET /v1/models` returns `data[].id`. With JIT loading, listed models need not
  be loaded. `doctor` verifies visibility of the selected ID, not generation,
  available memory, context capacity, or completion quality.
- `lms load` and `lms server start` are separate actions. The `autoskill-local`
  identifier is a user-assigned alias, not a claim that a model was installed.
  Choosing another model or a smaller context is a user setup decision.

## Anthropic and Microsoft Foundry

[Messages](https://platform.claude.com/docs/en/api/messages/create),
[model lifecycle](https://platform.claude.com/docs/en/about-claude/model-deprecations),
[Foundry API](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-claude).

- Anthropic: `POST https://api.anthropic.com/v1/messages`, `x-api-key`,
  `anthropic-version: 2023-06-01`, JSON `model`, `max_tokens=4096`, `messages`.
  Opus 4.7 remains an active model in the reviewed lifecycle table; this review
  does not silently migrate the user's configured model.
- Responses contain typed `content` blocks, potentially including thinking.
  Collect only `type=text` blocks, preserving their order. Reject non-final stop
  reasons (including `max_tokens`, `tool_use`, and `pause_turn`), missing/null
  `stop_reason`, and empty text. Non-streaming replies require a final stop reason.
  A normal stop is still not proof that generated SKILL.md satisfies the spec.
- Foundry API-key mode uses base
  `https://<resource>.services.ai.azure.com/anthropic`, appending `/v1/messages`;
  same `x-api-key` and version header. `model` means deployment name. Generic
  gateways must implement this contract. No OpenAI-style endpoint is implied.
  Entra bearer acquisition is not implemented; Entra-only models are unsupported
  by this adapter. Cloud `doctor` checks configuration/key presence only.
- Requests are synchronous, single-response calls, so there is no completion
  pagination. HTTP failures propagate without automatic paid retries. No paid
  requests or real credentials were used to verify these adapters.

## Local embeddings and TLS

[SentenceTransformer API](https://sbert.net/docs/package_reference/sentence_transformer/model.html)
was checked against sentence-transformers 6.1.0 release metadata. Construction
accepts `local_files_only`; `encode(str)` returns an embedding usable by the
existing cosine ranking. The
[all-MiniLM-L6-v2 model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
documents 384 dimensions and truncation at 256 word pieces. Runtime tests use a
stub embedder; no learned weights or scientific matching quality were validated.
The index now parses YAML so folded descriptions and nested credential metadata
do not replace the skill's top-level name/description.

HTTPX 0.28.1 uses verified HTTPS and accepts `SSL_CERT_FILE` for a custom CA.
[Caddy local HTTPS](https://caddyserver.com/docs/automatic-https) does not guarantee
its CA is trusted by every Python environment. See [proxy setup](https-proxy.md).

The final-response checks also follow the provider SDK schemas:
[Anthropic Message](https://github.com/anthropics/anthropic-sdk-python/blob/main/src/anthropic/types/message.py)
requires a non-null stop reason outside streaming; the
[Chat Completion choice schema](https://github.com/openai/openai-python/blob/main/src/openai/types/chat/chat_completion.py)
requires a finish reason. Missing fields in mocks are not evidence of a valid
finished production response.

````

<a id="resource-802372ac410ecca2"></a>

### `references/https-proxy.md`

<!-- embedded-resource: {"path":"references/https-proxy.md","encoding":"utf-8","bytes":2222,"sha256":"29c2dc05ec8de7f3b36cb79a79b50b49a66772be3f2ad0bf3d97f6e524bd2bb1"} -->
````markdown
# Optional: TLS for localhost screenpipe access

Screenpipe's HTTP server (Axum, binding `localhost:3030`) speaks plain HTTP. Loopback HTTP is supported for same-host use. Keep the listener on loopback; transport encryption does not replace endpoint authentication or protect against other processes on the host.

TLS on localhost is only useful when:

- A corporate security policy mandates "TLS everywhere" regardless of transport.
- The screenpipe endpoint is tunneled or exposed off-host.
- A browser client requires a "secure context" (Service Workers, WebCrypto).

The example below keeps the proxy loopback-only. Caddy's `tls internal` creates a local CA and attempts to install it into local trust stores when permitted. Python's HTTPX may use a different trust store.

## Caddy

Install:

```bash
brew install caddy   # macOS
# or see https://caddyserver.com/docs/install
```

Add to your `Caddyfile`:

```caddyfile
screenpipe.local {
    bind 127.0.0.1
    tls internal
    reverse_proxy localhost:3030
}
```

Ensure `screenpipe.local` resolves to loopback (add to `/etc/hosts`):

```
127.0.0.1   screenpipe.local
```

Start Caddy:

```bash
caddy run
```

Then update autoskill's `config.yaml`:

```yaml
screenpipe:
  url: https://screenpipe.local
```

HTTPX verifies HTTPS by default and normally uses certifi, which may not include
Caddy's local CA. Set `SSL_CERT_FILE` to a PEM CA bundle trusted for this service
(including the Caddy root, and public roots if the same process calls a cloud LLM).
Do not disable certificate verification to work around trust errors. A Caddy
proxy bound off-host also needs access controls; TLS alone is not authorization.
The Screenpipe bearer token is still required for protected API routes.

This configuration was documentation-reviewed, not deployed during maintenance.
Sources: [Caddy local HTTPS](https://caddyserver.com/docs/automatic-https) and
[HTTPX SSL configuration](https://www.python-httpx.org/advanced/ssl/).

## mkcert (alternative)

If you prefer managing the cert yourself instead of Caddy's internal CA:

```bash
brew install mkcert
mkcert -install
mkcert localhost 127.0.0.1
```

Then terminate TLS with nginx, Caddy, or stunnel using the generated cert.

````

<a id="resource-3b06d4dec1fa9a82"></a>

### `references/screenpipe-config.yaml`

<!-- embedded-resource: {"path":"references/screenpipe-config.yaml","encoding":"utf-8","bytes":1410,"sha256":"3c1b911ff3bbfd55601655b1dbe3a080e04050880a51dde5f194598d6507ffd6"} -->
````yaml
# Review checklist for Screenpipe capture exclusions, NOT an importable config.
# Screenpipe does not consume this YAML, ignored_apps, or content_types.
# Apply each value through the app's capture exclusion settings or repeat:
#   screenpipe record --disable-audio --ignored-windows "1Password" \
#     --ignored-windows "Bitwarden" --ignored-windows "Incognito"
# Current CLI: --ignored-windows performs case-insensitive substring matching
# on app names/window titles. Do not wrap entries in wildcard '*'.
# App::Title scopes a title to one app; App:: excludes the entire app.
# Source: https://github.com/screenpipe/screenpipe/blob/main/crates/screenpipe-engine/src/cli/mod.rs
# Reviewed 2026-09-30. Inspect your installed `screenpipe record --help`.
# Verify with synthetic windows before real collection. Existing captures are
# not retroactively removed; exclusions and regex redaction are not guarantees.

ignored_window_substrings:
  # Password managers
  - "1Password"
  - "Bitwarden"
  - "Dashlane"
  - "Keeper"
  - "LastPass"
  - "KeePassXC"
  # Messaging and email: adjust to the user's explicit capture preferences.
  - "Signal"
  - "Telegram"
  - "WhatsApp"
  - "iMessage"
  - "Messages"
  - "Mail"
  - "Outlook"
  # Browser titles: literal substrings, not glob expressions.
  - "login"
  - "Sign in"
  - "Private Browsing"
  - "Incognito"
  - "online banking"
  - "bank"
  - "account settings"

````

<a id="resource-1d33eb6f7c7df9f2"></a>

### `scripts/autoskill.py`

<!-- embedded-resource: {"path":"scripts/autoskill.py","encoding":"utf-8","bytes":1158,"sha256":"324c7fec82fcffa73f61f2646e9b47b3500b1788abd22dbc48e99247baa23e44"} -->
````python
"""Unified CLI for the autoskill skill.

Subcommands:
  run      — detect workflows and draft proposed skills
  doctor   — verify screenpipe + LM Studio + config + skills dir
  promote  — move an approved proposal into skills/
"""

import argparse
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(prog="autoskill", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["run", "doctor", "promote"],
                        help="subcommand to run")
    parser.add_argument("rest", nargs=argparse.REMAINDER,
                        help="arguments forwarded to the subcommand")
    args = parser.parse_args(argv)

    if args.command == "run":
        import run as _run
        return _run.main(args.rest)
    if args.command == "doctor":
        import doctor as _doctor
        return _doctor.main(args.rest)
    if args.command == "promote":
        import promote as _promote
        return _promote.main(args.rest)
    raise AssertionError(f"unreachable: {args.command!r}")


if __name__ == "__main__":
    sys.exit(main())

````

<a id="resource-f94af3f4044faf28"></a>

### `scripts/backends.py`

<!-- embedded-resource: {"path":"scripts/backends.py","encoding":"utf-8","bytes":5268,"sha256":"5f54c149da71150f36d81a34eb92295e555c861fb4c0d98275445ecbb9ee614f"} -->
````python
import ipaddress
import os
import sys
from urllib.parse import urlparse

import httpx


def _is_loopback(host):
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def check_remote_endpoint(endpoint, label):
    """Reject cleartext transport to a remote host, and name the destination.

    This backend sends summaries derived from the user's screen-capture history.
    The endpoint is read from config.yaml, so it is worth being explicit about
    where that data is about to go, and refusing to send it -- along with an API
    key header -- over plaintext HTTP to anything but the local machine.
    """
    parsed = urlparse(endpoint)
    host = parsed.hostname or ""

    if (parsed.scheme not in ("http", "https") or not host
            or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment):
        raise ValueError(
            f"{label} endpoint must be an http:// or https:// base URL with a host, "
            "without credentials, query, or fragment"
        )

    if parsed.scheme == "http" and not _is_loopback(host):
        raise ValueError(
            f"{label} endpoint {endpoint!r} uses plaintext HTTP to a remote host. "
            "Screen-derived content and your API key would cross the network "
            "unencrypted. Use https://, or point the endpoint at localhost."
        )

    if not _is_loopback(host):
        print(
            f"[autoskill] sending screen-derived summaries to {parsed.scheme}://{host}",
            file=sys.stderr,
        )

    return endpoint


class ClaudeBackend:
    def __init__(self, api_key, model, client=None):
        self.api_key = api_key
        self.model = model
        self.client = client or httpx.Client(base_url="https://api.anthropic.com", timeout=60.0)

    def __call__(self, prompt):
        response = self.client.post(
            "/v1/messages",
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": self.model,
                "max_tokens": 4096,
                "messages": [{"role": "user", "content": prompt}],
            },
        )
        response.raise_for_status()
        payload = response.json()
        reason = payload.get("stop_reason")
        if reason not in ("end_turn", "stop_sequence"):
            raise RuntimeError(f"Claude synthesis did not finish normally: {reason}")
        text = "".join(block["text"] for block in payload.get("content", [])
                       if block.get("type") == "text" and isinstance(block.get("text"), str))
        if not text.strip():
            raise RuntimeError("Claude synthesis returned no text content")
        return text


class LocalBackend:
    def __init__(self, endpoint, model, client=None, api_key=None):
        self.endpoint = endpoint
        self.model = model
        self.api_key = api_key
        self.client = client or httpx.Client(base_url=endpoint, timeout=120.0)

    def __call__(self, prompt):
        response = self.client.post(
            "/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"} if self.api_key else {},
            json={
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
            },
        )
        response.raise_for_status()
        payload = response.json()
        choices = payload.get("choices", [])
        if not choices:
            raise RuntimeError("Local synthesis returned no choices")
        choice = choices[0]
        reason = choice.get("finish_reason")
        if reason != "stop":
            raise RuntimeError(f"Local synthesis did not finish normally: {reason}")
        text = choice.get("message", {}).get("content")
        if not isinstance(text, str) or not text.strip():
            raise RuntimeError("Local synthesis returned no text content")
        return text


def make_backend(config):
    kind = config.get("backend")
    if kind == "claude":
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError("ANTHROPIC_API_KEY environment variable not set")
        model = config.get("claude", {}).get("model", "claude-opus-4-7")
        return ClaudeBackend(api_key=api_key, model=model)

    if kind == "foundry":
        api_key = os.environ.get("FOUNDRY_API_KEY")
        if not api_key:
            raise RuntimeError("FOUNDRY_API_KEY environment variable not set")
        f = config.get("foundry", {})
        endpoint = check_remote_endpoint(f["endpoint"], "foundry")
        client = httpx.Client(base_url=endpoint, timeout=60.0)
        return ClaudeBackend(api_key=api_key, model=f.get("model", "claude-opus-4-7"), client=client)

    if kind == "local":
        l = config.get("local", {})
        return LocalBackend(endpoint=check_remote_endpoint(l["endpoint"], "local"), model=l["model"],
                            api_key=os.environ.get("LM_API_TOKEN"))

    raise ValueError(f"unknown backend: {kind!r}")

````

<a id="resource-01c38da1c2f950fd"></a>

### `scripts/cluster.py`

<!-- embedded-resource: {"path":"scripts/cluster.py","encoding":"utf-8","bytes":1723,"sha256":"64197a28649734e72ab3f2430afe092595f2214bbc0b4087aac415f2fe2b8024"} -->
````python
from collections import defaultdict


def segment_sessions(events, idle_gap_seconds, min_session_seconds):
    if not events:
        return []
    events = sorted(events, key=lambda e: e["ts"])
    groups = [[events[0]]]
    for prev, curr in zip(events, events[1:]):
        if curr["ts"] - prev["ts"] > idle_gap_seconds:
            groups.append([curr])
        else:
            groups[-1].append(curr)

    sessions = []
    for group in groups:
        duration = group[-1]["ts"] - group[0]["ts"]
        if duration < min_session_seconds:
            continue
        apps, seen = [], set()
        for evt in group:
            if evt["app"] not in seen:
                seen.add(evt["app"])
                apps.append(evt["app"])
        sessions.append({
            "start_ts": group[0]["ts"],
            "end_ts": group[-1]["ts"],
            "duration_seconds": duration,
            "apps": apps,
            "window_titles": [e["window_title"] for e in group if e.get("window_title")],
        })
    return sessions


def cluster_sessions(sessions, min_cluster_size):
    buckets = defaultdict(list)
    for s in sessions:
        buckets[tuple(s["apps"])].append(s)

    clusters = []
    for apps, members in buckets.items():
        if len(members) < min_cluster_size:
            continue
        example_titles = []
        for m in members:
            if m["window_titles"]:
                example_titles.append(m["window_titles"][0])
        clusters.append({
            "apps": list(apps),
            "session_count": len(members),
            "total_duration_seconds": sum(m["duration_seconds"] for m in members),
            "example_titles": example_titles,
        })
    return clusters

````

<a id="resource-92afdcb4f2cf8229"></a>

### `scripts/doctor.py`

<!-- embedded-resource: {"path":"scripts/doctor.py","encoding":"utf-8","bytes":4602,"sha256":"4aa139e548860d44aec7abac43863c723667612455a7316a8ce0eba3938fda5b"} -->
````python
import argparse
import os
import sys
from pathlib import Path

import httpx

from backends import check_remote_endpoint

_VALID_BACKENDS = {"local", "claude", "foundry"}


def default_screenpipe_probe(config):
    sp = config.get("screenpipe", {})
    try:
        url = check_remote_endpoint(sp.get("url", "http://localhost:3030"), "screenpipe")
    except ValueError as exc:
        return ("error", str(exc))
    token = sp.get("token") or os.environ.get("SCREENPIPE_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        r = httpx.get(f"{url.rstrip('/')}/health", headers=headers, timeout=5.0)
        if r.status_code == 200:
            return ("ok", f"{url} reachable; /health is public, search auth not verified")
        return ("error", f"{url} returned HTTP {r.status_code}")
    except httpx.HTTPError as e:
        return ("error", f"{url}: {e}")


def default_llm_probe(config):
    kind = config.get("backend")
    if kind == "local":
        endpoint = config.get("local", {}).get("endpoint", "http://localhost:1234/v1")
        try:
            endpoint = check_remote_endpoint(endpoint, "local")
            token = os.environ.get("LM_API_TOKEN")
            headers = {"Authorization": f"Bearer {token}"} if token else {}
            r = httpx.get(f"{endpoint.rstrip('/')}/models", headers=headers, timeout=5.0)
            if r.status_code == 200:
                model = config.get("local", {}).get("model")
                models = r.json().get("data", [])
                if not model or model not in {m.get("id") for m in models}:
                    return ("error", "local.model is not listed by /models; load it or use its exact ID")
                return ("ok", f"{endpoint}: model visible; inference not probed")
            return ("error", f"{endpoint} returned HTTP {r.status_code}")
        except (ValueError, TypeError, AttributeError) as e:
            return ("error", f"invalid local endpoint or models response: {e}")
        except httpx.HTTPError as e:
            return ("error", f"{endpoint}: {e}")
    if kind == "claude":
        if not os.environ.get("ANTHROPIC_API_KEY"):
            return ("error", "ANTHROPIC_API_KEY not set")
        return ("ok", "ANTHROPIC_API_KEY present (not probed)")
    if kind == "foundry":
        try:
            check_remote_endpoint(config.get("foundry", {}).get("endpoint", ""), "foundry")
        except ValueError as e:
            return ("error", str(e))
        if not os.environ.get("FOUNDRY_API_KEY"):
            return ("error", "FOUNDRY_API_KEY not set")
        return ("ok", "FOUNDRY_API_KEY present (not probed)")
    return ("error", f"unknown backend: {kind!r}")


def check(config, *, skills_dir, screenpipe_probe, llm_probe):
    result = {}

    kind = config.get("backend")
    if kind in _VALID_BACKENDS:
        result["config"] = ("ok", f"backend={kind}")
    else:
        result["config"] = ("error", f"unknown backend: {kind!r}")

    skills_dir = Path(skills_dir)
    if skills_dir.is_dir():
        result["skills_dir"] = ("ok", str(skills_dir))
    else:
        result["skills_dir"] = ("error", f"not a directory: {skills_dir}")

    result["screenpipe"] = screenpipe_probe(config)
    result["llm"] = llm_probe(config)
    return result


def _format_report(result: dict) -> str:
    lines = ["autoskill doctor", "================"]
    for key in ("config", "skills_dir", "screenpipe", "llm"):
        status, detail = result[key]
        lines.append(f"  {key:12s}: {status:5s}  {detail}")
    return "\n".join(lines)


def main(argv=None):
    import yaml

    parser = argparse.ArgumentParser(
        prog="autoskill-doctor",
        description="Check that screenpipe, LM Studio, config, and skills dir are ready.",
    )
    parser.add_argument("--config", required=True,
                        help="path to autoskill config.yaml")
    parser.add_argument("--skills-dir", required=True,
                        help="path to skills/")
    args = parser.parse_args(argv)

    config = yaml.safe_load(Path(args.config).read_text())
    result = check(
        config,
        skills_dir=args.skills_dir,
        screenpipe_probe=default_screenpipe_probe,
        llm_probe=default_llm_probe,
    )

    report = _format_report(result)
    print(report)

    any_error = any(status == "error" for status, _ in result.values())
    if any_error:
        print("\ndoctor: one or more checks failed", file=sys.stderr)
        return 1
    print("\ndoctor: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-51b48f4ca2ede373"></a>

### `scripts/fetch_window.py`

<!-- embedded-resource: {"path":"scripts/fetch_window.py","encoding":"utf-8","bytes":2863,"sha256":"899c813f58ded81c44a71e37482be8ad0702efd8f816c4dfb762e19fc42bbe1e"} -->
````python
import warnings

_MAX_PAGES = 10_000  # bounded exit: hard ceiling so the loop cannot spin forever


def fetch_window(client, start_time, end_time, page_size=50, token=None):
    """Fetch local timeline rows; memories/parsed records are not activity events."""
    if isinstance(page_size, bool) or not isinstance(page_size, int) or page_size < 1:
        raise ValueError("page_size must be a positive integer")
    events = []
    skipped_types = set()
    offset = 0
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    for _page in range(_MAX_PAGES):
        response = client.get("/search", params={
            "start_time": start_time,
            "end_time": end_time,
            "limit": page_size,
            "offset": offset,
            "content_type": "all",
            "include_frames": "false",
            "include_cloud": "false",
            # Upstream filter_pii can use a remote enclave. Redact locally instead.
            "filter_pii": "false",
        }, headers=headers)
        response.raise_for_status()
        payload = response.json()
        data = payload.get("data")
        pagination = payload.get("pagination", {})
        total = pagination.get("total")
        if (not isinstance(data, list) or isinstance(total, bool)
                or not isinstance(total, int) or total < 0):
            raise ValueError("Screenpipe /search must return data[] and pagination.total")
        if pagination.get("offset", offset) != offset:
            raise ValueError("Screenpipe /search returned an unexpected pagination offset")

        for item in data:
            content = item.get("content", {})
            kind = item.get("type", "").lower()
            if kind not in {"ocr", "ui", "accessibility", "input", "audio"}:
                skipped_types.add(kind or "unknown")
                continue
            if not content.get("timestamp"):
                raise ValueError(f"Screenpipe {kind} row has no timestamp")
            events.append({
                "ts": content.get("timestamp"),
                "app": content.get("app_name") or "",
                "window_title": content.get("window_name") or content.get("window_title") or "",
                "text": content.get("text") or content.get("transcription") or content.get("text_content") or "",
                "content_type": kind,
            })

        offset += len(data)
        if offset >= total:
            break
        if not data:
            raise RuntimeError("Screenpipe search ended before pagination.total; rerun a fixed time window")
    else:
        raise RuntimeError("Screenpipe search exceeded the page limit; request a smaller time window")
    if skipped_types:
        warnings.warn("Skipped non-timeline Screenpipe types: " + ", ".join(sorted(skipped_types)),
                      stacklevel=2)
    return events

````

<a id="resource-5fe3fe17f3507649"></a>

### `scripts/match_skills.py`

<!-- embedded-resource: {"path":"scripts/match_skills.py","encoding":"utf-8","bytes":1274,"sha256":"d28f5f4aabb70d9a8068c978d352014cfe6fa27762885e87d553cbf8f762bdeb"} -->
````python
import math
from pathlib import Path

import yaml


def _parse_frontmatter(content: str) -> dict:
    if not content.startswith("---\n"):
        return {}
    _, _, rest = content.partition("---\n")
    block, _, _ = rest.partition("\n---")
    parsed = yaml.safe_load(block)
    return parsed if isinstance(parsed, dict) else {}


def load_skill_descriptions(skills_dir):
    skills_dir = Path(skills_dir)
    skills = []
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        fm = _parse_frontmatter(skill_md.read_text())
        if all(isinstance(fm.get(key), str) and fm[key].strip() for key in ("name", "description")):
            skills.append({"name": fm["name"], "description": fm["description"]})
    return skills


def _cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def top_k_matches(query, skills, embedder, k):
    q = embedder(query)
    scored = [
        {"name": s["name"], "description": s["description"],
         "score": _cosine(q, embedder(s["description"]))}
        for s in skills
    ]
    scored.sort(key=lambda r: r["score"], reverse=True)
    return scored[:k]

````

<a id="resource-c9709c6aa54bc63a"></a>

### `scripts/promote.py`

<!-- embedded-resource: {"path":"scripts/promote.py","encoding":"utf-8","bytes":1559,"sha256":"aa975bfbdc7c64c1989445627382bd4f7dfd79ab289d75d2997de67ad8ce7ba7"} -->
````python
import argparse
import shutil
import sys
from pathlib import Path


class PromoteError(Exception):
    pass


_KINDS = ("new-skills", "composition-recipes")


def promote(proposed_path, skills_dir, name):
    proposed_path = Path(proposed_path)
    skills_dir = Path(skills_dir)

    source = None
    for kind in _KINDS:
        candidate = proposed_path / kind / name
        if candidate.is_dir():
            source = candidate
            break
    if source is None:
        raise PromoteError(f"proposed skill {name!r} not found under {proposed_path}")

    target = skills_dir / name
    if target.exists():
        raise PromoteError(f"target {target} already exists")

    shutil.move(str(source), str(target))
    return target


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="autoskill-promote",
        description="Move a proposed skill from _proposed/<ts>/ into skills/",
    )
    parser.add_argument("--proposed", required=True,
                        help="path to the _proposed/<ts>/ directory")
    parser.add_argument("--skills-dir", required=True,
                        help="path to skills/")
    parser.add_argument("--name", required=True, help="skill name to promote")
    args = parser.parse_args(argv)

    try:
        target = promote(args.proposed, args.skills_dir, args.name)
    except PromoteError as e:
        print(f"promote failed: {e}", file=sys.stderr)
        return 1

    print(f"promoted: {args.name} -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-2ad09ff198f9b911"></a>

### `scripts/redact.py`

<!-- embedded-resource: {"path":"scripts/redact.py","encoding":"utf-8","bytes":1647,"sha256":"825febf3dc143c371c1d95cd959d27b5204070d887f77246553b9713f2cca854"} -->
````python
import re

# Order matters: multi-line and prefixed patterns run before narrower ones.
_PATTERNS = [
    (re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----[\s\S]*?-----END [A-Z ]+PRIVATE KEY-----"),
     "[REDACTED:private_key]"),

    # Known-env-var secret assignments: NAME=value  (catches long values only)
    (re.compile(
        r"\b(?:AWS_SECRET_ACCESS_KEY|AWS_ACCESS_KEY_ID|GITHUB_TOKEN|HF_TOKEN"
        r"|ANTHROPIC_API_KEY|OPENAI_API_KEY|FOUNDRY_API_KEY|SCREENPIPE_TOKEN|LM_API_TOKEN"
        r"|GOOGLE_API_KEY|SLACK_TOKEN|DEEPGRAM_API_KEY)"
        r"\s*=\s*[^\s\"']+"
    ), "[REDACTED:kv_secret]"),

    (re.compile(r"Bearer\s+[A-Za-z0-9_\-\.=]+"), "[REDACTED:bearer]"),

    (re.compile(r"\beyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+"),
     "[REDACTED:jwt]"),

    (re.compile(r"\bxox[bpars]-[A-Za-z0-9\-]{10,}"), "[REDACTED:api_key]"),
    (re.compile(r"\bhf_[A-Za-z0-9]{32,}"), "[REDACTED:api_key]"),
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}"), "[REDACTED:api_key]"),
    (re.compile(r"\b(?:sk|pk|rk)_live_[A-Za-z0-9]{24,}"), "[REDACTED:api_key]"),
    (re.compile(r"\bghp_[A-Za-z0-9]{36}\b"), "[REDACTED:api_key]"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED:api_key]"),
    (re.compile(r"\bAIza[A-Za-z0-9_\-]{35}\b"), "[REDACTED:api_key]"),

    (re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"),
     "[REDACTED:email]"),

    (re.compile(r"\(\d{3}\)\s*\d{3}-\d{4}"), "[REDACTED:phone]"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[REDACTED:ssn]"),
]


def redact(text: str) -> str:
    for pattern, placeholder in _PATTERNS:
        text = pattern.sub(placeholder, text)
    return text

````

<a id="resource-31f00059cd1ed0d3"></a>

### `scripts/run.py`

<!-- embedded-resource: {"path":"scripts/run.py","encoding":"utf-8","bytes":7579,"sha256":"a1864b8a79f16bd693eb93301effccb52abadb0527c8c7dadc449001529e8f45"} -->
````python
import datetime as _dt
from pathlib import Path

import httpx

from cluster import cluster_sessions, segment_sessions
from fetch_window import fetch_window
from match_skills import load_skill_descriptions, top_k_matches
from redact import redact
from synthesize import synthesize


class ScreenpipeUnreachable(RuntimeError):
    """Raised when the screenpipe daemon cannot be reached.

    The autoskill skill cannot run without screenpipe. Install it from
    https://github.com/screenpipe/screenpipe and start the daemon before
    invoking this skill.
    """


def _default_now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")


def _cluster_query(cluster: dict) -> str:
    parts = ["apps: " + ", ".join(cluster["apps"])]
    if cluster.get("example_titles"):
        parts.append("titles: " + "; ".join(cluster["example_titles"]))
    return " | ".join(parts)


def _write_plan(proposed_path: Path, clusters: list[dict]) -> None:
    lines = ["# Dry-run plan", ""]
    for i, c in enumerate(clusters, 1):
        lines += [
            f"## Cluster {i}",
            f"- apps: {', '.join(c['apps'])}",
            f"- sessions: {c['session_count']}",
            f"- total_duration_seconds: {c['total_duration_seconds']}",
            f"- example titles: {'; '.join(c.get('example_titles', []))}",
            "",
        ]
    (proposed_path / "plan.md").write_text("\n".join(lines))


def _write_report(proposed_path: Path, results: list[dict]) -> None:
    lines = ["# autoskill report", ""]
    if not results:
        lines.append("No clusters met the minimum size threshold. Nothing to propose.")
    for r in results:
        c = r["cluster"]
        lines += [
            f"## {', '.join(c['apps'])} — {c['session_count']}× ({c['total_duration_seconds']}s)",
            f"- verdict: **{r['verdict']}**",
        ]
        if r["verdict"] == "reuse":
            lines.append(f"- matched skill: `{r['target']}`")
        else:
            lines.append(f"- draft: `{r['draft_path']}`")
        lines.append("- top matches:")
        for s in r["top_k"]:
            lines.append(f"  - `{s['name']}` (score={s['score']:.2f})")
        lines.append("")
    (proposed_path / "report.md").write_text("\n".join(lines))


def run(config, *, start_time, end_time, out_dir,
        screenpipe_client, backend, embedder, skills_dir,
        screenpipe_token=None, now=None, dry_run=False):
    now = now or _default_now
    try:
        events = fetch_window(screenpipe_client, start_time, end_time,
                              token=screenpipe_token)
    except (httpx.ConnectError, httpx.ConnectTimeout) as e:
        base = getattr(screenpipe_client, "base_url", "http://localhost:3030")
        raise ScreenpipeUnreachable(
            f"cannot reach screenpipe at {base}: {e}. "
            "Install and start the daemon — see "
            "https://github.com/screenpipe/screenpipe — "
            "or point config.yaml's screenpipe.url at your instance."
        ) from e

    for e in events:
        e["text"] = redact(e.get("text", ""))
        e["window_title"] = redact(e.get("window_title", ""))
        e["app"] = redact(e.get("app", ""))

    cluster_cfg = config.get("cluster", {})
    idle_gap = cluster_cfg.get("idle_gap_minutes", 10) * 60
    min_session = cluster_cfg.get("min_session_minutes", 5) * 60
    min_cluster = cluster_cfg.get("min_cluster_size", 2)

    # fetch_window returns ts as ISO strings; convert to epoch for segmentation
    for e in events:
        if isinstance(e["ts"], str):
            e["ts"] = int(_dt.datetime.fromisoformat(e["ts"].replace("Z", "+00:00")).timestamp())

    sessions = segment_sessions(events, idle_gap_seconds=idle_gap, min_session_seconds=min_session)
    clusters = cluster_sessions(sessions, min_cluster_size=min_cluster)

    proposed_path = Path(out_dir) / now()
    proposed_path.mkdir(parents=True, exist_ok=True)

    if dry_run:
        _write_plan(proposed_path, clusters)
        return proposed_path

    if not clusters:
        _write_report(proposed_path, [])
        return proposed_path

    skills = load_skill_descriptions(Path(skills_dir))
    results = []
    for cluster in clusters:
        query = _cluster_query(cluster)
        top_k = top_k_matches(query, skills, embedder=embedder, k=5)
        decision = synthesize(cluster, top_k, backend=backend)

        entry = {"cluster": cluster, "top_k": top_k, "verdict": decision["verdict"]}
        if decision["verdict"] == "reuse":
            entry["target"] = decision.get("target")
        else:
            kind = "new-skills" if decision["verdict"] == "novel" else "composition-recipes"
            name = decision["name"]
            draft_dir = proposed_path / kind / name
            draft_dir.mkdir(parents=True)
            (draft_dir / "SKILL.md").write_text(decision["skill_body"])
            entry["draft_path"] = str(draft_dir.relative_to(proposed_path))
        results.append(entry)

    _write_report(proposed_path, results)
    return proposed_path


def main(argv=None):
    import argparse
    import sys

    import httpx
    import yaml

    from backends import check_remote_endpoint, make_backend

    parser = argparse.ArgumentParser(prog="autoskill")
    parser.add_argument("--start", required=True, help="ISO start time, e.g. 2026-04-17T00:00:00Z")
    parser.add_argument("--end", required=True, help="ISO end time")
    parser.add_argument("--config", default=str(Path(__file__).resolve().parent.parent / "config.yaml"))
    parser.add_argument("--out", default=None,
                        help="output directory for proposals (default: ~/.autoskill/proposed)")
    parser.add_argument("--skills-dir", default=None,
                        help="path to skills/ (default: parent of this skill's dir)")
    parser.add_argument("--dry-run", action="store_true",
                        help="stop after clustering; do not call the LLM backend")
    args = parser.parse_args(argv)

    config = yaml.safe_load(Path(args.config).read_text())

    here = Path(__file__).resolve()
    skills_dir = Path(args.skills_dir) if args.skills_dir else here.parent.parent.parent
    out_dir = Path(args.out) if args.out else Path.home() / ".autoskill" / "proposed"

    import os
    screenpipe_cfg = config.get("screenpipe", {})
    screenpipe_url = check_remote_endpoint(
        screenpipe_cfg.get("url", "http://localhost:3030"), "screenpipe"
    )
    screenpipe_token = (screenpipe_cfg.get("token")
                        or os.environ.get("SCREENPIPE_TOKEN"))
    screenpipe_client = httpx.Client(base_url=screenpipe_url, timeout=60.0)

    if args.dry_run:
        backend = None
        embedder = None
    else:
        backend = make_backend(config)
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(
            config.get("embeddings", {}).get("model", "sentence-transformers/all-MiniLM-L6-v2"),
            local_files_only=config.get("embeddings", {}).get("local_files_only", False),
        )

        def embedder(text: str):
            return list(map(float, model.encode(text)))

    proposed = run(
        config,
        start_time=args.start, end_time=args.end, out_dir=out_dir,
        screenpipe_client=screenpipe_client, backend=backend, embedder=embedder,
        skills_dir=skills_dir, screenpipe_token=screenpipe_token,
        dry_run=args.dry_run,
    )
    print(f"proposals written to: {proposed}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-7fe1d095357f0c6a"></a>

### `scripts/synthesize.py`

<!-- embedded-resource: {"path":"scripts/synthesize.py","encoding":"utf-8","bytes":2785,"sha256":"c11c422aad20b9d7fde98152432a4ab7c3ca977fdb85883c4059271710655e6f"} -->
````python
import json
import re

VALID_VERDICTS = {"reuse", "compose", "novel"}


class SynthesisError(Exception):
    pass


def _build_prompt(cluster, top_k_skills):
    apps = ", ".join(cluster["apps"])
    titles = "; ".join(cluster.get("example_titles", []))
    candidates = "\n".join(
        f"- {s['name']} (score={s['score']:.2f}): {s['description']}"
        for s in top_k_skills
    )
    return f"""You are classifying an observed user workflow against an existing skill library.

Cluster:
- apps: {apps}
- sessions: {cluster['session_count']}
- total_duration_seconds: {cluster['total_duration_seconds']}
- example titles: {titles}

Candidate existing skills (ranked by semantic similarity):
{candidates}

Decide one of:
- "reuse": an existing skill already covers this workflow.
- "compose": no single skill covers it, but chaining existing skills does. Draft a thin SKILL.md that invokes them in order.
- "novel": not covered; draft a full new SKILL.md.

Respond with a single JSON object:
- reuse: {{"verdict": "reuse", "target": "<skill-name>"}}
- compose: {{"verdict": "compose", "name": "<new-skill-name>", "skill_body": "<SKILL.md body>"}}
- novel: {{"verdict": "novel", "name": "<new-skill-name>", "skill_body": "<SKILL.md body>"}}
"""


def _extract_json(text: str) -> dict:
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence:
        candidate = fence.group(1)
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise SynthesisError(f"no JSON object found in response: {text!r}")
        candidate = text[start:end + 1]
    try:
        return json.loads(candidate)
    except json.JSONDecodeError as e:
        raise SynthesisError(f"invalid JSON in response: {e}") from e


def synthesize(cluster, top_k_skills, backend):
    prompt = _build_prompt(cluster, top_k_skills)
    response = backend(prompt)
    payload = _extract_json(response)

    verdict = payload.get("verdict")
    if verdict not in VALID_VERDICTS:
        raise SynthesisError(f"unknown verdict: {verdict!r}")

    result = {"verdict": verdict, "skill_body": None}
    if verdict == "reuse":
        result["target"] = payload.get("target")
    else:
        name = payload.get("name")
        body = payload.get("skill_body")
        if (not isinstance(name, str) or not 1 <= len(name) <= 64
                or re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) is None):
            raise SynthesisError("draft name must be a valid skill name, not a path")
        if not isinstance(body, str) or not body.strip():
            raise SynthesisError("draft skill_body must be a non-empty string")
        result["name"] = name
        result["skill_body"] = body
    return result

````
