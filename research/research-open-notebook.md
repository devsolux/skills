---
name: research-open-notebook
description: "Organizes research with the self-hosted Open Notebook alternative to NotebookLM. Supports source ingestion (PDFs, web pages, audio, video, and Office documents), cited document chat, text and vector search, notes, custom transformations, and multi-speaker podcasts. Use when automating Open Notebook through its REST API or configuring its local or cloud AI providers, including OpenAI, Anthropic, Google, Ollama, Groq, and Mistral."
relations: "science-communication-citation-management, science-communication-literature-review"
metadata:
  category: "research"
  display-name: "Open Notebook"
  source-file: "research/research-open-notebook.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Organizes research with the self-hosted Open Notebook alternative to NotebookLM."
---

# Open Notebook

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize research-open-notebook --output /tmp/research-open-notebook-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Open Notebook organizes sources, notes, and AI conversations into research notebooks.
It supports several AI providers through Esperanto, full-text and vector search,
custom transformations, and podcast generation with speaker profiles. Application
storage is self-hosted; content sent to configured cloud models is not local-only.

This skill targets the latest published release observed on 2026-09-30,
[v1.14.0](https://github.com/lfnovo/open-notebook/releases/tag/v1.14.0).
Request/response contracts were checked against its official source and current main
commit `3127f14ea9dbb519f0e4ddc64a0742ca644ba6ef`. Bundled helpers have mocked HTTP
regression tests; deployment, ingestion, and paid AI calls were not run against a
live instance. Deployment and remote workflow examples are illustrative.

## Quick Start

### Installation

Use Docker Desktop/Engine with Compose. The upstream docker-compose file configures
SurrealDB v2 and the `lfnovo/open_notebook:v1-latest` application image. It mounts
`./notebook_data` at `/app/data` and `./surreal_data` at `/mydata`.

```bash
curl --fail --location --output docker-compose.yml \
  https://raw.githubusercontent.com/lfnovo/open-notebook/v1.14.0/docker-compose.yml
```

Before starting, edit the downloaded Compose file: replace the literal
`OPEN_NOTEBOOK_ENCRYPTION_KEY=change-me-to-a-secret-string` value, or change it to
`${OPEN_NOTEBOOK_ENCRYPTION_KEY:?Set OPEN_NOTEBOOK_ENCRYPTION_KEY}` and supply that
variable. Exporting a shell variable alone does **not** replace the upstream literal.
Retain the key across restarts; it encrypts provider credentials, not source documents.
Set `OPEN_NOTEBOOK_PASSWORD` in the application's container environment when password
protection is wanted; clients then send `Authorization: Bearer <instance-password>`.
For a reproducible deployment, resolve and record an image digest; `v1-latest` moves.

```bash
docker compose up -d
docker compose logs --tail=100 open_notebook
```

- Web UI: `http://localhost:8502`
- Backend: `http://localhost:5055`; API base: `http://localhost:5055/api`
- Instance contracts: `/docs`, `/redoc`, `/openapi.json`

Source installation is also supported; it needs a separate processing worker.
See [configuration](#resource-6d80a05867c68e64) for persistence and provider setup.

### Configure AI providers

In **Manage → Models**, add a configuration/credential, test it, discover models,
and register the particular models needed. Assign chat and embedding defaults;
assign speech models separately for transcription/podcasts. OpenAI, Anthropic,
Google, Ollama, Groq, and Mistral have different modalities. Discover support from
the instance's `/api/models/providers`; do not infer speech support from LLM support.

Credential discovery returns `discovered[]` with `name` and `provider`, often without
a usable `model_type`. Registration requires `models[]` containing `name`, `provider`,
and an explicitly chosen `model_type`. The four types are `language`, `embedding`,
`speech_to_text`, and `text_to_speech`. They are not `llm`, `stt`, or `tts`.
See the [API reference](#resource-e29aeacd294b7670) and
[credential example](#resource-6d80a05867c68e64).

### Use the bundled helpers

Resolve this skill's directory and run from its `scripts/` directory, or add that
directory to the Python import path. Install requests in a dedicated environment,
for example `uv run --isolated --with requests python notebook_management.py --help`.
Each CLI only lists records; creation, AI calls, and deletion are explicit functions.
Set `OPEN_NOTEBOOK_URL` to the backend origin (an existing `/api` suffix is also
accepted). Set `OPEN_NOTEBOOK_PASSWORD` only if the instance requires authentication.

```python
from notebook_management import create_notebook
from source_ingestion import add_text_source, wait_for_processing
from chat_interaction import build_context, create_chat_session, send_chat_message

notebook = create_notebook("Methods review", "Compare reported experimental designs")
source = add_text_source(
    notebook["id"], "Pilot study excerpt",
    "Illustrative study: 24 samples were randomized to two treatments.",
    process_async=True, embed=False,
)
wait_for_processing(source["id"])
built = build_context(notebook["id"], source_ids=[source["id"]], note_ids=[])
if not built["context"]["sources"]:
    raise RuntimeError("No source content was included")
session = create_chat_session(notebook["id"], "Methods discussion")
answer = send_chat_message(
    session["id"], "What design was reported? Cite the source and identify gaps.",
    built["context"],
)
ai_messages = [m for m in answer["messages"] if m["type"] == "ai"]
```

## Core Features and Workflow

### Notebooks and notes

Create a notebook with `POST /api/notebooks` and JSON `name`, `description`.
Use `POST /api/notes` with `content`, optional `title`, `notebook_id`, and
`note_type="human"` or `"ai"`. A missing title on an AI note invokes a model.
Notebook deletion removes notes and chat sessions; source deletion is controlled by
`delete_exclusive_sources`. Inspect `/delete-preview` before intentional deletion.

### Source ingestion

`POST /api/sources` takes form fields, including **required** `type`: `link`, `upload`,
or `text`. Supply respectively `url`, multipart `file`, or `content`. Use `notebooks`
as a JSON-encoded list in form data. `async_processing` and `embed` both default to
false. The fields `text` and `process_async` do not implement these options.
Use `/api/sources/json` for JSON bodies; the form endpoint does not accept arbitrary JSON.

Wait for `/api/sources/{id}/status`; a failed job must not flow into analysis as if
it succeeded. Inspect `full_text` after extraction, especially for scanned PDFs,
tables, and transcripts. Vector retrieval additionally needs `embed=true`, a default
embedding model, and completed embeddings (`embedded_chunks > 0`). Source list pages
are limited to 100; use `iter_sources` for a stable collection. It defaults to a
1,000-page cap and raises on repeated IDs, malformed pages, or an exhausted cap.
Discard partial results after an error; raise `max_pages` explicitly if needed.

### Context-aware chat

Call `/api/chat/context` with `notebook_id` and `context_config`, whose `sources` and
`notes` maps associate IDs with `"full content"`, `"insights"` (sources), or
`"not in context"`. An empty config includes all notebook items in short form;
explicit empty maps select nothing. Review returned items and `token_count`.
Send the returned **context object** to `/api/chat/execute` with `session_id` and
`message`. It returns JSON `{session_id, messages}`; message fields include `type`
(`human`/`ai`) and `content`. `include_sources` flags do not build context.

### Search and Ask

`POST /api/search` uses `query`, `type="text"` or `"vector"`, `limit` (1–1000),
`search_sources`, `search_notes`, and `minimum_score` (0–1, vector only).
Read `total_count`, the returned-hit count rather than a corpus-wide total.
On v1.14.0 search and Ask are global; sending unsupported `source_ids`/`note_ids`
does not filter results. Main after v1.14.0 adds notebook scoping, but check the
installed OpenAPI schema before relying on it. Use selected-source chat when
scope must be guaranteed on the release API.

Ask requires `question`, `strategy_model`, `answer_model`, and `final_answer_model`
with registered model record IDs, plus an embedding model. `/api/search/ask/simple`
returns `{answer, question}`. `/api/search/ask` streams SSE, including error events.

### Transformations and podcasts

Create transformations with `name`, `title`, `description`, `prompt`, and optional
`apply_default`/`model_id`. Execute with `transformation_id`, `input_text`, optional
`model_id`; read `output`. Treat generated findings as drafts and verify numerical
claims and citations against the extracted source.

Podcast generation requires `episode_profile` and `speaker_profile` **names**, an
`episode_name`, and explicit `content` or `notebook_id`. One speaker profile holds
multiple speakers. It returns a `job_id`; poll its job with a deadline, and read
`result.episode_id` on success before downloading episode audio. Review the script
for unsupported scientific claims before sharing it. See
[worked examples](#resource-ef82de067f639b47).

## Environment Variables and Architecture

`OPEN_NOTEBOOK_ENCRYPTION_KEY` belongs on the server; API clients do not need it.
`SURREAL_PASSWORD` (not `SURREAL_PASS`) configures the database password. Preserve
both database and `/app/data`, including uploads, podcasts, and SQLite chat state.
The backend uses FastAPI, SurrealDB, LangChain/LangGraph, and Esperanto; the UI uses
Next.js. Background jobs need the worker even when the API health check succeeds.
See [architecture](#resource-f7104cd1b7b7b64a).

Self-hosting controls application storage. Configured cloud LLM, embedding,
transcription, speech, and extraction services can receive research content. For
local-only processing, configure every relevant stage locally; a local chat model
alone is insufficient. Reconcile extraction completeness, context membership,
retrieval coverage, and source citations before using outputs as scientific evidence.


## Runtime notes

### Environment and dependencies

Requires a running Open Notebook backend and worker; Python 3.11+ with requests for bundled helpers. Docker Compose is the documented deployment option. Network access to the instance and any configured providers is required.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "openclaw": {
    "envVars": [
      {
        "name": "OPEN_NOTEBOOK_URL",
        "required": false,
        "description": "Backend origin, default http://localhost:5055, not the web UI URL."
      },
      {
        "name": "OPEN_NOTEBOOK_PASSWORD",
        "required": false,
        "description": "Instance password used as the Bearer token when auth is enabled."
      }
    ]
  },
  "package-version": "1.14.0"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/api_reference.md`](#resource-e29aeacd294b7670)
- [`references/architecture.md`](#resource-f7104cd1b7b7b64a)
- [`references/configuration.md`](#resource-6d80a05867c68e64)
- [`references/examples.md`](#resource-ef82de067f639b47)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/chat_interaction.py`](#resource-5926bb0b85ce7e1d)
- [`scripts/notebook_management.py`](#resource-3cbd946544515bf5)
- [`scripts/source_ingestion.py`](#resource-4a07e426acd9662c)

<a id="resource-e29aeacd294b7670"></a>

### `references/api_reference.md`

<!-- embedded-resource: {"path":"references/api_reference.md","encoding":"utf-8","bytes":19312,"sha256":"fc4412ed1fd332aa7a145d38f695a5fc472c2fb7ac853e72920ee5802ad8ce71"} -->
````markdown
# Open Notebook API Reference

Reviewed 2026-09-30 against **v1.14.0** and main commit
`3127f14ea9dbb519f0e4ddc64a0742ca644ba6ef`. Routes below are from the official
[router source](https://github.com/lfnovo/open-notebook/tree/v1.14.0/api/routers),
[request/response models](https://github.com/lfnovo/open-notebook/blob/v1.14.0/api/models.py),
and [podcast service](https://github.com/lfnovo/open-notebook/blob/v1.14.0/api/podcast_service.py).
Source verification and local mocked tests are not authenticated end-to-end tests.
The installed instance's `/openapi.json` is authoritative for its version.

## Transport and authentication

Base: `http://localhost:5055/api`. Tables use full `/api` paths. Interactive docs
are `/docs` and `/redoc` on the backend origin, not below `/api`.
If `OPEN_NOTEBOOK_PASSWORD` is set on the server, send
`Authorization: Bearer <instance-password>` on every protected request, including
downloads. Otherwise authentication is disabled. The encryption key is for server
credential storage; it is neither a bearer token nor a client requirement.

The [middleware configuration](https://github.com/lfnovo/open-notebook/blob/v1.14.0/api/main.py)
excludes `/`, `/health`, `/docs`, `/openapi.json`, `/redoc`, `/api/auth/status`, and
`/api/config`; CORS `OPTIONS` is also exempt. There is no OAuth token exchange in
this password mechanism.

Use finite HTTP timeouts, check status before parsing, preserve record IDs returned
by the server (`notebook:...`, `source:...`, `model:...`), and URL-encode path segments.
Mutating requests have no documented idempotency-key contract; do not blindly retry
a timed-out creation or generation request. Check for an existing record/job first.
Most responses are JSON with success status 200; credential creation is 201.

## Notebooks

| Method and path | Inputs and response |
| --- | --- |
| `GET /api/notebooks` | Optional `archived` boolean; `order_by` defaults to `updated desc`, accepts `name`, `created`, `updated` with optional `asc`/`desc`. Returns an array; no limit/offset. |
| `POST /api/notebooks` | JSON required `name`, optional `description` default `""`; returns notebook. |
| `GET /api/notebooks/{notebook_id}` | Returns notebook; also records its last-viewed timestamp. |
| `PUT /api/notebooks/{notebook_id}` | JSON optional `name`, `description`, `archived`; returns notebook. |
| `GET /api/notebooks/{notebook_id}/delete-preview` | Returns `notebook_id`, `notebook_name`, `note_count`, `exclusive_source_count`, `shared_source_count`. |
| `DELETE /api/notebooks/{notebook_id}` | Query `delete_exclusive_sources=false`. Always removes associated notes/chat sessions, unlinks shared sources, optionally deletes exclusive sources. Returns `message`, `deleted_notes`, `deleted_sources`, `unlinked_sources`, `deleted_chat_sessions`. |
| `POST /api/notebooks/{notebook_id}/sources/{source_id}` | No body; links source and returns `message`. Verify membership before repeated calls; do not depend on duplicate-link prevention. |
| `DELETE /api/notebooks/{notebook_id}/sources/{source_id}` | No body; removes association, returns `message`. Does not delete the source. |

Notebook objects have `id`, `name`, `description`, `archived`, `created`, `updated`,
`source_count`, and `note_count`. There is no `updated_at` sort field or
`delete_sources` query parameter. The source-link handler's existing-reference
lookup uses the reverse edge direction from its insertion at this reviewed version;
its advertised idempotence is therefore not treated as a reliable contract here.

## Sources

| Method and path | Inputs and response |
| --- | --- |
| `GET /api/sources` | Optional `notebook_id`; `limit=50` (1–100), `offset=0` (nonnegative), `sort_by=updated`, `sort_order=desc`. Allowed sorts: `type`, `title`, `created`, `updated`, `insights_count`, `embedded`. Array of summaries, no total/cursor. |
| `POST /api/sources` | Form fields below; multipart when uploading bytes. Returns source. |
| `POST /api/sources/json` | JSON `SourceCreate` with equivalent native booleans/lists; legacy supported JSON route. Server `file_path` is allowed only within its uploads directory; local client paths do not upload files. |
| `GET /api/sources/{source_id}` | Full source including `full_text`, notebook associations and processing fields; records a view. |
| `PUT /api/sources/{source_id}` | JSON optional `title`, `topics` (list of strings, plural); returns source. |
| `DELETE /api/sources/{source_id}` | Deletes source; returns `message`. |
| `GET /api/sources/{source_id}/status` | Returns nullable `status`, `message`, nullable `processing_info`, nullable `command_id`. |
| `GET /api/sources/{source_id}/download` | Binary original uploaded file; 404 if missing, 403 if outside allowed storage. |
| `HEAD /api/sources/{source_id}/download` | 200 without body if file is available; same access/existence checks. |
| `POST /api/sources/{source_id}/retry` | No body; returns newly queued source with `command_id`. Requires notebook association and reusable content. Retry requests embeddings regardless of original `embed`. |
| `GET /api/sources/{source_id}/insights` | Array with `id`, `source_id`, `insight_type`, `content`, nullable `created`/`updated`. |

Form contract:

| Field | Meaning |
| --- | --- |
| `type` | Required: `link`, `upload`, or `text`. |
| `url` | Required for `link`; server fetches it and rejects disallowed destinations. |
| `file` | Multipart bytes for `upload`. |
| `content` | Required for `text`; `text` is not this field. |
| `title` | Optional source title. |
| `notebooks` | JSON-encoded list of notebook IDs, max 50. |
| `notebook_id` | Deprecated single-notebook alternative; do not combine with `notebooks`. |
| `transformations` | JSON-encoded list of transformation IDs, max 50; default `[]`. |
| `embed` | String boolean, default `false`; explicitly enable for vector retrieval. |
| `delete_source` | String boolean, default `false`; deletes original uploaded file after processing when enabled. |
| `async_processing` | String boolean, default `false`; `process_async` is ignored. |

Source objects include `id`, nullable `title`, `topics`, `asset` (`file_path`, `url`),
`full_text`, `embedded`, `embedded_chunks`, nullable `file_available`, `created`,
`updated`, nullable `command_id`, `status`, `processing_info`, and `notebooks`.
List summaries omit `full_text`/`notebooks` and include `insights_count`.
Paginate until a short/empty page, using fixed sort order; offset pages can shift
if the collection is modified during traversal.

For asynchronous processing, expect new/queued/running/completed/failed states; other
worker states can appear. Only completed is a positive job result. Unknown/missing
statuses must not imply success. A synchronous/legacy source may have `status=null`
and no command: fetch it and inspect text. Successful extraction is distinct from
embedding completion. Inspect errors before an explicit retry; the reviewed retry
handler can swallow its own active-job check, so clients should refuse active jobs.

## Notes

| Method and path | Inputs and response |
| --- | --- |
| `GET /api/notes` | Optional `notebook_id`; array, no pagination. |
| `POST /api/notes` | JSON required `content`; optional `title`, `note_type` default `human`, `notebook_id`. Returns note. |
| `GET /api/notes/{note_id}` | Returns note. |
| `PUT /api/notes/{note_id}` | JSON optional `title`, `content`, `note_type`; returns note. |
| `DELETE /api/notes/{note_id}` | Deletes note; returns `message`. |

Use `human` or `ai` for `note_type`. An AI note with content and no title invokes a
model to generate the title. Responses have `id`, nullable `title`, `content`,
`note_type`, `created`, `updated`, and nullable `command_id` for background work.

## Chat

| Method and path | Inputs and response |
| --- | --- |
| `GET /api/chat/sessions` | **Required** query `notebook_id`; returns session array. |
| `POST /api/chat/sessions` | JSON required `notebook_id`, optional `title`, `model_override`; returns session. |
| `GET /api/chat/sessions/{session_id}` | Session plus `messages[]`. |
| `PUT /api/chat/sessions/{session_id}` | JSON optional `title`, `model_override`; returns session. |
| `DELETE /api/chat/sessions/{session_id}` | Returns `{success, message}`. |
| `POST /api/chat/context` | Required JSON `notebook_id`, `context_config`; returns `{context, token_count, char_count}`. |
| `POST /api/chat/execute` | Required JSON `session_id`, `message`, `context`; optional `model_override`; returns `{session_id, messages}` JSON. |

A session has `id`, `title`, nullable `notebook_id`, `created`, `updated`, nullable
`message_count` and `model_override`. Messages use `id`, `type` (`human`/`ai`),
`content`, nullable `timestamp`—not a `role` key. Execute returns updated history;
take the last AI message rather than expecting a top-level `response` string.

Explicit context configuration:

```json
{
  "notebook_id": "notebook:example",
  "context_config": {
    "sources": {"source:example": "full content"},
    "notes": {}
  }
}
```

Source states are `full content`, `insights`, `not in context`; notes support full
content or exclusion. `{}` requests all notebook items with short context;
`{"sources": {}, "notes": {}}` selects none. The server can skip unavailable IDs
without failing the request. Check returned IDs/content and token count. Pass
only the returned `context` member into Execute. `include_sources`/`include_notes`
and top-level source/note ID lists are not a context-building protocol.

## Search and Ask

| Method and path | Inputs and response |
| --- | --- |
| `POST /api/search` | JSON below; returns `{results: [...], total_count, search_type}`. |
| `POST /api/search/ask/simple` | Required `question`, `strategy_model`, `answer_model`, `final_answer_model`; returns `{answer, question}`. |
| `POST /api/search/ask` | Same Ask body; returns `text/event-stream`. |

```json
{
  "query": "treatment allocation",
  "type": "vector",
  "limit": 10,
  "search_sources": true,
  "search_notes": true,
  "minimum_score": 0.2
}
```

`type` defaults to `text`; vector mode requires a configured default embedding
model and embedded content. `limit` is 1–1000 (default 100), `minimum_score` is 0–1
(default 0.2). `total_count` is the length of the returned list, not the total number
of matching corpus records. Results are dictionaries; vector results can include
`similarity`. No offset/cursor pagination is exposed by this search endpoint.

The v1.14.0 schema has **no notebook or source filters**. `search_type`,
`source_ids`, `note_ids`, and `min_similarity` in request bodies can be silently
ignored. Current main adds `notebook_id` and `notebook_ids` (max 50) to both Search
and Ask; omit/empty means global. This is a post-v1.14.0 addition, verified in
[main's schema at the reviewed commit](https://github.com/lfnovo/open-notebook/blob/3127f14ea9dbb519f0e4ddc64a0742ca644ba6ef/api/models.py).
Check the **deployed** schema before relying on scope; never silently retry globally.

Ask's three model values must be registered `model:...` IDs; using the same language
model for all three is allowed. Ask also requires an embedding model. Streaming
messages are `data: <JSON>` events with `type`: `strategy`, `answer`, `final_answer`,
`complete`, or `error`. Read `content` for answer events, `final_answer` on complete,
and `message` on error. An HTTP 200 stream can still end in an error event.

## Podcasts

| Method and path | Inputs and response |
| --- | --- |
| `GET /api/episode-profiles` | Array of profile records, including `name`; choose an existing profile. |
| `GET /api/speaker-profiles` | Array of profiles with `name` and `speakers`; one profile can contain multiple speakers. |
| `POST /api/podcasts/generate` | Body below; returns `job_id`, `status="submitted"`, `message`, `episode_profile`, `episode_name`. |
| `GET /api/podcasts/jobs/{job_id}` | `job_id`, `status`, nullable `result`, `error_message`, `created`, `updated`, `progress`. Completed result contains `episode_id`. |
| `GET /api/podcasts/episodes` | Array; no pagination/filter contract. |
| `GET /api/podcasts/episodes/{episode_id}` | Episode including `id`, `name`, profile snapshots, `briefing`, optional audio/transcript/outline, `job_status`, `error_message`. |
| `GET /api/podcasts/episodes/{episode_id}/audio` | Binary `audio/mpeg`; 404 if audio missing. |
| `POST /api/podcasts/episodes/{episode_id}/retry` | Only failed/error episodes; deletes failed episode/audio and submits a new job. Returns `{job_id, message}`; prior episode ID is not retained. |
| `DELETE /api/podcasts/episodes/{episode_id}` | Deletes episode and audio; returns `{message, episode_id}`. |

```json
{
  "episode_profile": "Existing episode profile name",
  "speaker_profile": "Existing speaker profile name",
  "episode_name": "Methods review",
  "content": "Reviewed research text to narrate"
}
```

`episode_profile`, `speaker_profile`, and `episode_name` are required. Profiles are
selected by **name**, not `episode_profile_id`/`speaker_profile_ids`. `content` or
`notebook_id` supplies material; `briefing_suffix` is optional. Prefer explicit
reviewed content: the notebook-only path has an upstream fallback to a string/ID if
context gathering fails. Poll with a deadline and handle failed/error/unknown
states; do not access a top-level `episode_id` on the job response.

## Transformations

| Method and path | Inputs and response |
| --- | --- |
| `GET /api/transformations` | Array, no pagination. |
| `POST /api/transformations` | Required `name`, `title`, `description`, `prompt`; optional `apply_default=false`, `model_id`; returns transformation. |
| `GET /api/transformations/{transformation_id}` | Transformation object. |
| `PUT /api/transformations/{transformation_id}` | Same fields, all optional; returns transformation. |
| `DELETE /api/transformations/{transformation_id}` | Returns `message`. |
| `POST /api/transformations/execute` | Required `transformation_id`, `input_text`; optional `model_id`; returns `output`, `transformation_id`, nullable `model_id`. |
| `GET /api/transformations/default-prompt` | Returns `{transformation_instructions}`. |
| `PUT /api/transformations/default-prompt` | Required JSON `transformation_instructions`; returns same shape. |

Transformation records add `id`, `created`, and `updated` to their input fields.
Executing raw text returns output; it does not automatically create a persisted
note or insight. Preserve provenance when saving generated text.

## Models

| Method and path | Inputs and response |
| --- | --- |
| `GET /api/models` | Optional query `type`: `language`, `embedding`, `speech_to_text`, `text_to_speech`; array. |
| `POST /api/models` | JSON required `name`, `provider`, `type`; optional credential record ID in `credential`. Returns model; duplicates fail. |
| `DELETE /api/models/{model_id}` | Returns `message`. |
| `POST /api/models/{model_id}/test` | No body; returns `success`, `message`, nullable `details`; can contact the provider. |
| `GET /api/models/defaults` | Default slot object below. |
| `PUT /api/models/defaults` | Partial object of slots; omitted fields unchanged, explicit null clears optional slots. Chat/embedding cannot be cleared. |
| `GET /api/models/providers` | `{available: [...], unavailable: [...], supported_types: {provider: [...]}}`. |
| `GET /api/models/discover/{provider}` | Array of `{name, provider, model_type, description}`; no registration. |
| `POST /api/models/sync/{provider}` | Discovers/registers models; returns `{provider, discovered, new, existing}` counts. |
| `POST /api/models/sync` | Returns `{results: {provider: counts}, total_discovered, total_new}`. |
| `POST /api/models/auto-assign` | Assigns only empty **chat and embedding** required slots; returns `{assigned, skipped, missing}`. |
| `GET /api/models/count/{provider}` | `{provider, counts: {type: count}, total}`. |
| `GET /api/models/by-provider/{provider}` | Array of registered model records. |

Model records have `id`, `name`, `provider`, `type`, nullable `credential`, `created`,
`updated`. Use registered IDs for chat/Ask/default assignments, provider model names
for model registration. Default slots are `default_chat_model`,
`default_transformation_model`, `large_context_model`, `default_text_to_speech_model`,
`default_speech_to_text_model`, `default_embedding_model`, `default_tools_model`.
There are no `podcast` or `summary` slots. Explicitly assign optional speech models;
auto-assign does not populate them. Verify provider data flow before assigning defaults.

## Credentials

| Method and path | Inputs and response |
| --- | --- |
| `GET /api/credentials/status` | `{configured: {provider: bool}, source: {provider: database/environment/none}, encryption_configured}`. |
| `GET /api/credentials/env-status` | Map of provider to environment-configuration boolean. |
| `GET /api/credentials` | Optional `provider`; array of safe credential records. |
| `GET /api/credentials/by-provider/{provider}` | Credential array for provider. |
| `POST /api/credentials` | Required JSON `name`, `provider`; provider-specific settings below. 201 credential record. |
| `GET /api/credentials/{credential_id}` | Safe credential record. |
| `PUT /api/credentials/{credential_id}` | Optional mutable settings; provider cannot be changed. Returns safe record. |
| `DELETE /api/credentials/{credential_id}` | Optional query `migrate_to` credential ID; otherwise **cascade-deletes linked models**. Returns `{message, deleted_models}`. |
| `POST /api/credentials/{credential_id}/test` | `{provider, success, message}`; check success, not just HTTP status. Some provider tests only validate key format. |
| `POST /api/credentials/{credential_id}/discover` | `{credential_id, provider, discovered: [{name, provider, model_type, description}]}`; model_type can be null. |
| `POST /api/credentials/{credential_id}/register-models` | JSON `{models: [{name, provider, model_type}]}`; returns `{created, existing}` counts. |

Settings include `modalities`, `api_key`, `base_url`; Azure has `endpoint`,
`api_version`; separate endpoints may use `endpoint_llm`, `endpoint_embedding`,
`endpoint_stt`, `endpoint_tts`; Vertex uses `project`, `location`, `credentials_path`;
Ollama supports `num_ctx`. Validate the chosen provider in the instance schema;
requirements differ by provider. Stored API keys are encrypted server-side and
never returned. Responses expose `has_api_key`, `model_count`, and nullable
`decryption_error` plus non-secret configuration and timestamps. Do not print
credential request bodies or copy keys into examples.

## Errors

Always check HTTP status before parsing a success shape. FastAPI validation uses
422 with a `detail` list of field errors; other handlers commonly return a `detail`
string. Not every failure has the same JSON structure. Expected categories include
400 invalid input, 401 missing/invalid instance password, 403 denied file access,
404 missing resource, 413 oversized upload, 422 schema/configuration failure,
429 provider rate limits, 500 backend/job submission errors, and 502 provider errors.
A queued source, HTTP 200 test response with `success=false`, and SSE `error` event
are unsuccessful operations despite their HTTP response being successful.

````

<a id="resource-f7104cd1b7b7b64a"></a>

### `references/architecture.md`

<!-- embedded-resource: {"path":"references/architecture.md","encoding":"utf-8","bytes":5046,"sha256":"11fa25e90605dd1644be25bc4894ff271e60b7b2fa7e352d84e03cabc6563f5b"} -->
````markdown
# Open Notebook Architecture

Reviewed 2026-09-30 using
[application wiring](https://github.com/lfnovo/open-notebook/blob/v1.14.0/api/main.py),
[storage paths](https://github.com/lfnovo/open-notebook/blob/v1.14.0/open_notebook/config.py),
and [source installation](https://github.com/lfnovo/open-notebook/blob/v1.14.0/docs/1-INSTALLATION/from-source.md).
These are source-level findings, not live deployment verification.

## Runtime components

- **Next.js/React frontend:** Docker exposes port 8502; source development uses 3000.
- **FastAPI backend:** default port 5055, business routes below `/api`, live schemas
  at `/openapi.json`. Pydantic models validate known fields, but extra request fields
  may be silently ignored. Use the deployed schema when relying on a filter.
- **SurrealDB v2:** notebook/source/note/model/credential records, graph relations,
  full-text/vector retrieval, background command records, and schema migrations.
  The upstream Compose file persists its RocksDB data under `/mydata`.
- **Background worker:** `surreal-commands-worker` processes extraction, embeddings,
  and podcast work. It is a separate process even when bundled in the app container.
  API health alone cannot demonstrate processing readiness.
- **LangChain/LangGraph:** AI chains and conversation state. Chat checkpoint state
  also uses SQLite under the application data directory, not just SurrealDB.
- **Esperanto and processing libraries:** connect to independently configured
  language, embedding, transcription, speech, and extraction providers.

## Ingestion and evidence

1. A request specifies link/upload/text content and notebook associations.
2. The backend validates content type and path/URL policy, creates a source, and
   either runs processing synchronously or submits a background command.
3. Extraction produces text; optional transformations produce insights; requested
   embeddings enable vector retrieval.
4. Poll status and retrieve the source to inspect text, errors, and embedding
   coverage. A successful queue submission does not show completion.

PDF extraction, OCR, tables, and transcripts can lose important scientific detail.
Compare extracted measurements, units, and section boundaries with the original
before using an AI summary as evidence. Preserve source IDs and selected context
with analysis outputs; generated notes are derivative material, not independent data.

## Chat versus Ask

Notebook chat first builds a context object from explicit source/note selections,
then submits that object with a message to `/api/chat/execute`. The endpoint returns
JSON message history. An empty context configuration has special meaning: it
includes all notebook items in short form. Explicit ID selections and verification
of returned content prevent accidental reliance on missing/full-text-free context.
The context builder can skip individual unavailable records without failing.

Ask searches the knowledge base with an embedding model and uses strategy, answer,
and final-answer language models. It can return JSON or an SSE stream depending on
the route. The release v1.14.0 Search/Ask API is global. Current main adds notebook
scoping; a field silently ignored by an older server cannot enforce that boundary.

## Podcasts and persistence

Podcast jobs combine an episode profile, one multi-speaker profile, supplied
content, language models for scripts, and speech models for audio. They create an
episode and audio under `/app/data/podcasts` in the container. A retry of a failed
episode deletes its record/audio and starts a new job. Inspect the returned job
result for the new episode ID.

Back up SurrealDB **and** `/app/data`, which contains uploads, podcasts, SQLite
checkpoints, and caches. Stored provider keys use the server's
`OPEN_NOTEBOOK_ENCRYPTION_KEY`; changing or losing it can make credentials unreadable.
This is not encryption of every stored document.

## Data boundaries

Self-hosted storage and local AI inference are separate choices. Cloud models,
embedding providers, transcription, speech, or external extraction services can
receive research content. Source ingestion can also fetch public URLs from the
server. Use only intended source URLs and inspect the selected provider for each
stage. The password middleware is instance-wide bearer-password protection; it
does not create per-notebook user permissions.

## Source navigation

| Upstream location | Responsibility |
| --- | --- |
| `api/main.py`, `api/auth.py` | Router mounting, middleware, password checks |
| `api/models.py`, `api/routers/` | Request/response schemas and endpoints |
| `api/podcast_service.py` | Podcast submission and job-result contract |
| `open_notebook/domain/` | Notebook/source/note records and relationships |
| `open_notebook/graphs/` | Chat, Ask, transformation and processing flows |
| `open_notebook/utils/context_builder.py` | Source/note context selection |
| `commands/` | Background jobs |
| `frontend/` | Next.js client |
| `docker-compose.yml` | Services and persistent mounts |

````

<a id="resource-6d80a05867c68e64"></a>

### `references/configuration.md`

<!-- embedded-resource: {"path":"references/configuration.md","encoding":"utf-8","bytes":9439,"sha256":"712e0c3a94b331c7a8e9c96bf6a9786e0493b59e0b20396c9bce528a9c3909c5"} -->
````markdown
# Open Notebook Configuration Guide

Reviewed against [v1.14.0 Compose](https://github.com/lfnovo/open-notebook/blob/v1.14.0/docker-compose.yml),
[current environment reference](https://github.com/lfnovo/open-notebook/blob/3127f14ea9dbb519f0e4ddc64a0742ca644ba6ef/docs/5-CONFIGURATION/environment-reference.md),
and [source installation](https://github.com/lfnovo/open-notebook/blob/v1.14.0/docs/1-INSTALLATION/from-source.md)
on 2026-09-30. Commands below are illustrative deployment examples; no containers
or authenticated provider calls were launched for this review.

## Docker deployment and persistence

Use the upstream `docker-compose.yml`, which has services **`surrealdb`** and
**`open_notebook`**, rather than substituting an unverified image location. The
reviewed application image is `lfnovo/open_notebook:v1-latest`, and the database
image is `surrealdb/surrealdb:v2`. Record resolved image digests for reproducibility;
these tags can change. Do not replace the database with an arbitrary `latest` major.

```bash
curl --fail --location --output docker-compose.yml \
  https://raw.githubusercontent.com/lfnovo/open-notebook/v1.14.0/docker-compose.yml
```

The downloaded file contains a **literal** encryption-key placeholder. Replace it
in the file, or change that environment entry to
`OPEN_NOTEBOOK_ENCRYPTION_KEY=${OPEN_NOTEBOOK_ENCRYPTION_KEY:?Set a key}` and supply
the variable through your deployment's secret mechanism. A shell export alone
cannot override a literal Compose environment entry. Add the password to the
application environment if authentication is needed; it is not in the default
Compose application environment automatically.

```bash
docker compose up -d
docker compose logs --tail=100 open_notebook
docker compose stop
```

Application UI/API ports are 8502/5055. For a local-only installation bind them to
`127.0.0.1`; use HTTPS and authenticated access when operating remotely. The upstream
SurrealDB debug port binds to loopback, while the application reaches it on the
Compose network. Use matching database credentials for both services.

Persistent mounts in this file are:

| Host directory | Container path | Content |
| --- | --- | --- |
| `./surreal_data` | `/mydata` | SurrealDB data using RocksDB |
| `./notebook_data` | `/app/data` | Uploads, podcasts, SQLite chat checkpoints, runtime caches |

The source uses `./data/uploads`, not an `UPLOAD_DIR=/app/uploads` configuration.
Preserving only uploads loses podcast files and chat checkpoints.

## Environment variables

| Variable | Scope and meaning |
| --- | --- |
| `OPEN_NOTEBOOK_ENCRYPTION_KEY` | Server secret for stored provider credentials. Keep unchanged and back it up separately; it does not encrypt source documents. `_FILE` supports Docker secrets. |
| `OPEN_NOTEBOOK_PASSWORD` | Optional server instance password. API uses `Authorization: Bearer <password>`. Authentication is disabled if unset. `_FILE` is supported server-side. |
| `SURREAL_URL` | Compose connection `ws://surrealdb:8000/rpc`. |
| `SURREAL_USER`, `SURREAL_PASSWORD` | Must match database service; local upstream defaults are root/root. `SURREAL_PASS` is not the variable. |
| `SURREAL_NAMESPACE`, `SURREAL_DATABASE` | Upstream Compose values `open_notebook`. |
| `API_URL` | Browser-visible backend location when configured. Do not use a container-only hostname here for remote browsers. |
| `INTERNAL_API_URL` | Backend used by Next.js server-side proxying; default localhost:5055 in the combined container. |
| `OPEN_NOTEBOOK_MAX_UPLOAD_SIZE_MB` | Server body limit, default 100; a reverse proxy may impose a smaller limit. |
| `OPEN_NOTEBOOK_WORKER_MAX_TASKS` | Worker concurrency, default 5; set in worker process/container environment. |
| `OPEN_NOTEBOOK_ENABLE_DOCLING` | Optional heavy document/OCR runtime; default false, first start downloads dependencies. |
| `OPEN_NOTEBOOK_ENABLE_CRAWL4AI` | Optional local crawling runtime; default false. |

The bundled Python **client helpers** additionally read `OPEN_NOTEBOOK_URL`
(default backend `http://localhost:5055`) and `OPEN_NOTEBOOK_PASSWORD`. They do not
need database credentials or the encryption key. `OPEN_NOTEBOOK_URL` is a helper
setting, not a replacement for the server's `API_URL`.

Provider key environment variables such as `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`,
`GOOGLE_API_KEY`, and `GROQ_API_KEY` remain legacy fallbacks. Upstream now deprecates
that mechanism; configure stored credentials through **Manage → Models** or the
credential API for new automation.

## AI provider setup

Use the UI to add a configuration, test it, discover models, and select models for
registration. A provider supporting language models does not necessarily support
embeddings, transcription, or speech. Inspect `/api/models/providers` and the
chosen model's capabilities. Model/credential tests may invoke paid provider APIs.

The following Python example is illustrative. Run from the skill's `scripts/`
directory. It reads an existing provider secret from the environment only to submit
it to the user's own Open Notebook credential store; it does not print the secret.
Choose a **language-model name returned by discovery** before calling the function.
Do not automatically register every discovered name as a language model.

```python
import os
from _common import record_path, request_json


def register_openai_language_model(selected_name):
    credential = request_json("POST", "/credentials", json={
        "name": "Research provider", "provider": "openai",
        "api_key": os.environ["OPENAI_API_KEY"],
        "modalities": ["language"],
    })
    credential_path = "/credentials/" + record_path(credential["id"])
    check = request_json("POST", credential_path + "/test")
    if not check["success"]:
        raise RuntimeError(check["message"])
    discovery = request_json("POST", credential_path + "/discover")
    selected = next(
        model for model in discovery["discovered"] if model["name"] == selected_name
    )
    registered = request_json("POST", credential_path + "/register-models", json={
        "models": [{"name": selected["name"], "provider": selected["provider"],
                    "model_type": "language"}],
    })
    return credential["id"], registered
```

Discovery returns `discovered`, not `models`; those objects have names, not model
record IDs. Registration returns counts, not IDs. Retrieve registered records with
`GET /api/models?type=language` and choose the matching name, provider, and credential.
Register a suitable embedding model separately. Explicitly assign defaults using
`PUT /api/models/defaults`, for example `default_chat_model` and
`default_embedding_model` with their registered IDs. `/api/models/auto-assign` fills
only these two required slots and can select a cloud provider; review that selection.
Speech and other optional slots need explicit assignment when desired.

Deleting a credential without `migrate_to` also deletes its linked models; a failed
connection test is not a reason to delete an existing credential automatically.

## Ollama and local processing

Use upstream's [Ollama Compose example](https://github.com/lfnovo/open-notebook/blob/v1.14.0/examples/docker-compose-ollama.yml)
for a matching network and volume definition. A provider URL such as
`http://ollama:11434` works only when that service name exists on the application's
network. A model server on the Docker host needs the appropriate host route rather
than `localhost` inside the application container. Register both a language and
an embedding model actually installed in the local server.

Local inference avoids provider API charges, but still consumes local compute.
Check all stages: content extraction, transcription, embeddings, chat, and speech
can use separate remote providers. Confirm these settings before restricted data
is ingested or a podcast is generated.

## Running from source

Docker is a convenient deployment, not a mandatory application runtime. Follow
upstream's source installation and its lockfile for interpreter/dependency versions.
Its documented setup uses `uv sync`, a SurrealDB service, a Next.js frontend, and
separate API/worker processes. In the upstream checkout, after configuring `.env`:

```bash
make api
```

In a separate terminal:

```bash
make worker
```

A working `/health` endpoint does not prove the worker is running. Without it,
background ingestion/embedding/podcast jobs remain pending. The source frontend's
development port is 3000, unlike Docker's 8502. No separate Python client SDK is
required by this skill; the bundled requests wrappers call the REST API directly.

## Backup and restore

Keep a consistent copy of **both** persistent directories and retain the encryption
key separately. For a local deployment using the upstream bind mounts, a cold
filesystem backup is an illustrative option: stop both services, archive the data,
then restart. Use a fresh backup path; do not overwrite the only prior backup.

```bash
docker compose stop
tar -czf open-notebook-backup-YYYYMMDD.tar.gz notebook_data surreal_data
docker compose start
```

To restore, stop the services, preserve the current directories, restore the archive
into the same Compose directory, and use the same encryption key and compatible
image/database versions before starting. Test restoration on a separate deployment.
A database-only export is insufficient for files and SQLite conversation state.

````

<a id="resource-ef82de067f639b47"></a>

### `references/examples.md`

<!-- embedded-resource: {"path":"references/examples.md","encoding":"utf-8","bytes":8426,"sha256":"ee4790482f9d12a19170609033bc217c7c575088670559a8d0e224157c8486f2"} -->
````markdown
# Open Notebook Examples

These examples target the official **v1.14.0** contracts documented in
[the API reference](api_reference.md). Run from this skill's `scripts/` directory
with `requests` installed and `OPEN_NOTEBOOK_URL` pointing to the backend.
The shared client adds `OPEN_NOTEBOOK_PASSWORD` as a Bearer token when set,
checks HTTP errors, and uses finite timeouts. Examples are illustrative for a live
instance; mocked tests verify request bodies, pagination, status handling, and
response parsing without performing real ingestion or model calls.

## Research workflow with explicit context

The caller supplies an accessible source URL. Respect access rights; an abstract
page or a paywall response is not the full paper. Set `embed=True` only when a
configured embedding model should process the text. This example uses full text
for chat and keyword search, so it does not request embeddings.

```python
from _common import record_path, request_json
from notebook_management import create_notebook
from source_ingestion import add_url_source, wait_for_processing
from chat_interaction import build_context, create_chat_session, send_chat_message


def research_workflow(source_url):
    notebook = create_notebook("Study design review", "Inspect primary methods evidence")
    source = add_url_source(notebook["id"], source_url, embed=False)
    wait_for_processing(source["id"])
    extracted = request_json("GET", "/sources/" + record_path(source["id"]))
    if not (extracted.get("full_text") or "").strip():
        raise RuntimeError("Extraction produced no research text")
    built = build_context(notebook["id"], source_ids=[source["id"]], note_ids=[])
    selected = built["context"]["sources"]
    if not selected or not any(item.get("full_text") for item in selected):
        raise RuntimeError("Full source text was not included in chat context")
    session = create_chat_session(notebook["id"], "Methods review")
    answer = send_chat_message(
        session["id"], "Extract the study design and sample size; cite the source. "
        "State what is missing and distinguish reported facts from inference.",
        built["context"],
    )
    ai_messages = [m for m in answer["messages"] if m["type"] == "ai"]
    if not ai_messages:
        raise RuntimeError("Chat returned no AI message")
    note = request_json("POST", "/notes", json={
        "notebook_id": notebook["id"], "title": "Methods extraction - unverified draft",
        "note_type": "ai", "content": ai_messages[-1]["content"],
    })
    return {"notebook": notebook, "source": extracted, "note": note,
            "context_tokens": built["token_count"]}
```

Review source extraction and citations before interpreting the note as evidence.
For sensitive projects, inspect the assembled context before invoking chat. Keep
records after the workflow for provenance; cleanup is an explicit later action.

## Uploads and complete source listing

```python
from source_ingestion import upload_file_source, wait_for_processing, iter_sources


def upload_papers(notebook_id, file_paths):
    uploaded = []
    for path in file_paths:
        source = upload_file_source(notebook_id, path, process_async=True, embed=False)
        wait_for_processing(source["id"])
        uploaded.append(source["id"])
    return uploaded


def all_notebook_sources(notebook_id):
    return list(iter_sources(notebook_id, page_size=100))
```

The upload helper sends `type=upload` and multipart bytes; it never assumes that
a client file path exists on the server. Long audio/video or OCR may require a
longer polling deadline and optional extraction dependencies. A completed source
can still lack embeddings; inspect `embedded_chunks` before vector retrieval.

## Search and Ask

```python
from _common import request_json
from chat_interaction import search_knowledge_base, ask_question


def search_and_answer(query):
    results = search_knowledge_base(query, search_type="vector", limit=10)
    defaults = request_json("GET", "/models/defaults")
    model_id = defaults.get("default_chat_model")
    if not model_id or not defaults.get("default_embedding_model"):
        raise RuntimeError("Configure chat and embedding models first")
    answer = ask_question(query, model_id, model_id, model_id)
    return results["total_count"], results["results"], answer["answer"]
```

This searches **all** eligible materials on v1.14.0. The Ask call performs its own
retrieval; it does not synthesize only the ten preceding search results. Do not
pass `source_ids` and claim source-restricted retrieval. Main after the release
adds notebook scoping, but it must be verified in the installed OpenAPI schema.
Select explicit source context for a bounded notebook chat on v1.14.0 instead.

## Custom transformation

```python
from _common import request_json


def extract_methods(text, model_id):
    transformation = request_json("POST", "/transformations", json={
        "name": "review_methods", "title": "Review Methods",
        "description": "Extract reported methods with provenance and omissions",
        "prompt": "Extract study design, sample size, variables and statistical "
                  "methods. Quote short supporting passages. Mark missing details; "
                  "do not invent values or infer a design from the conclusions.",
        "apply_default": False,
    })
    result = request_json("POST", "/transformations/execute", json={
        "transformation_id": transformation["id"], "input_text": text,
        "model_id": model_id,
    })
    return result["output"]
```

Select `model_id` from `GET /api/models?type=language`, matching a suitable registered
model. Execution returns text without automatically persisting a note. Record the
source/model/transformation IDs with any saved analysis and verify quantitative
claims against original tables, figures, and units.

## Podcast generation from reviewed text

Choose names from `GET /api/episode-profiles` and `GET /api/speaker-profiles`.
One speaker profile contains the cast; the API does not accept a speaker ID list.
The profile's language and speech models must already be configured. This operation
can incur provider charges.

```python
from pathlib import Path
import time
from _common import record_path, request, request_json


def generate_podcast(content, episode_profile, speaker_profile, output_path,
                     timeout=1800):
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    job = request_json("POST", "/podcasts/generate", json={
        "episode_profile": episode_profile, "speaker_profile": speaker_profile,
        "episode_name": "Reviewed methods discussion", "content": content,
    })
    deadline = time.monotonic() + timeout
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"Podcast job {job['job_id']} still pending")
        status = request_json("GET", "/podcasts/jobs/" + record_path(job["job_id"]),
                              timeout=min(30, remaining))
        if status["status"] in {"failed", "error", "canceled", "cancelled"}:
            raise RuntimeError(status.get("error_message") or "Podcast generation failed")
        if status["status"] == "completed":
            episode_id = (status.get("result") or {}).get("episode_id")
            if not episode_id:
                raise RuntimeError("Completed job returned no episode_id")
            break
        time.sleep(min(5, max(0, deadline - time.monotonic())))
    audio_path = "/podcasts/episodes/" + record_path(episode_id) + "/audio"
    with request("GET", audio_path, stream=True) as response:
        content_type = response.headers.get("Content-Type", "").split(";", 1)[0]
        if content_type != "audio/mpeg":
            raise RuntimeError(f"Unexpected podcast content type: {content_type}")
        with Path(output_path).open("xb") as handle:
            for chunk in response.iter_content(chunk_size=65536):
                if chunk:
                    handle.write(chunk)
    return episode_id
```

Use a new output filename. A download interrupted after writing begins leaves a
partial file; inspect it before reuse. Fetch the episode and review its transcript
and scientific claims before distributing the audio. A timed-out generation request
may still run on the server—inspect jobs/episodes rather than submitting duplicates.

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":1536,"sha256":"490bf90903022ecfa618bd80684bf35b88fd66b8c3bd1d2aae921f5fcdbbc702"} -->
````python
"""Small requests client shared by the Open Notebook examples (v1.14.0)."""

import os
from urllib.parse import quote

import requests


def api_url():
    """Accept the backend origin or an origin already ending in /api."""
    base = os.getenv("OPEN_NOTEBOOK_URL", "http://localhost:5055").rstrip("/")
    return base if base.endswith("/api") else base + "/api"


def record_path(record_id):
    """Encode a server-returned record ID as one URL path segment."""
    return quote(str(record_id), safe="")


def request(method, path, **kwargs):
    """Send an authenticated request; fail before decoding a non-success response."""
    headers = dict(kwargs.pop("headers", {}))
    password = os.getenv("OPEN_NOTEBOOK_PASSWORD")
    if password:
        headers["Authorization"] = f"Bearer {password}"
    kwargs.setdefault("timeout", (10, 300))
    # A redirect is not expected for these exact routes. Do not forward a secret
    # or a mutation body to a different path/deployment implicitly.
    response = requests.request(
        method, api_url() + path, headers=headers, allow_redirects=False, **kwargs
    )
    try:
        response.raise_for_status()
    except requests.HTTPError:
        response.close()
        raise
    if 300 <= response.status_code < 400:
        response.close()
        raise requests.HTTPError("Unexpected Open Notebook redirect", response=response)
    return response


def request_json(method, path, **kwargs):
    with request(method, path, **kwargs) as response:
        return response.json()

````

<a id="resource-5926bb0b85ce7e1d"></a>

### `scripts/chat_interaction.py`

<!-- embedded-resource: {"path":"scripts/chat_interaction.py","encoding":"utf-8","bytes":3596,"sha256":"e51c8718c866d353f7f8f133a38acc3947a95ef116b5914e17d636c9607a4bc2"} -->
````python
"""Context-aware chat and search helpers for Open Notebook v1.14.0.

Requires requests. CLI lists a notebook's chat sessions; AI calls are explicit
Python function calls. Set OPEN_NOTEBOOK_URL and optional OPEN_NOTEBOOK_PASSWORD.
"""

import argparse
import json

from _common import record_path, request_json


def create_chat_session(notebook_id, title, model_override=None):
    payload = {"notebook_id": notebook_id, "title": title}
    if model_override:
        payload["model_override"] = model_override
    return request_json("POST", "/chat/sessions", json=payload)


def list_chat_sessions(notebook_id):
    return request_json("GET", "/chat/sessions", params={"notebook_id": notebook_id})


def build_context(notebook_id, source_ids=None, note_ids=None):
    """Build explicit full-text context from selected IDs.

    None/None requests upstream's default short context for all notebook items.
    Empty lists select no items. Check returned IDs/content: upstream can skip
    unavailable records without failing the whole request.
    """
    config = {}
    if source_ids is not None or note_ids is not None:
        config = {
            "sources": {sid: "full content" for sid in source_ids or []},
            "notes": {nid: "full content" for nid in note_ids or []},
        }
    return request_json("POST", "/chat/context", json={
        "notebook_id": notebook_id, "context_config": config,
    })


def send_chat_message(session_id, message, context, model_override=None):
    """Send the built context dict (not the wrapper and not include_* flags)."""
    if not isinstance(context, dict) or not {"sources", "notes"}.issubset(context):
        raise ValueError("Pass build_context(...)[\"context\"] with sources and notes")
    payload = {"session_id": session_id, "message": message, "context": context}
    if model_override:
        payload["model_override"] = model_override
    result = request_json("POST", "/chat/execute", json=payload)
    for msg in reversed(result["messages"]):
        if msg["type"] == "ai":
            print(msg["content"])
            break
    return result


def get_session_history(session_id):
    return request_json("GET", f"/chat/sessions/{record_path(session_id)}")


def search_knowledge_base(query, search_type="vector", limit=5, minimum_score=0.2):
    """Search globally on v1.14.0; unknown scope fields would be ignored there."""
    if search_type not in {"text", "vector"}:
        raise ValueError("search_type must be text or vector")
    if not 1 <= limit <= 1000 or not 0 <= minimum_score <= 1:
        raise ValueError("limit must be 1..1000 and minimum_score must be 0..1")
    return request_json("POST", "/search", json={
        "query": query, "type": search_type, "limit": limit,
        "search_sources": True, "search_notes": True, "minimum_score": minimum_score,
    })


def ask_question(question, strategy_model, answer_model, final_answer_model):
    """Use registered model record IDs for all three required Ask stages."""
    return request_json("POST", "/search/ask/simple", json={
        "question": question, "strategy_model": strategy_model,
        "answer_model": answer_model, "final_answer_model": final_answer_model,
    })


def delete_chat_session(session_id):
    return request_json("DELETE", f"/chat/sessions/{record_path(session_id)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notebook_id")
    args = parser.parse_args()
    print(json.dumps(list_chat_sessions(args.notebook_id), indent=2))


if __name__ == "__main__":
    main()

````

<a id="resource-3cbd946544515bf5"></a>

### `scripts/notebook_management.py`

<!-- embedded-resource: {"path":"scripts/notebook_management.py","encoding":"utf-8","bytes":2691,"sha256":"b36fae39f077aeb79cdb86e0a1a7b70ec1140ee2cd5e1b23917fe267f92ed6ea"} -->
````python
"""Notebook helpers using requests; running this file lists notebooks only.

Usage: uv run --isolated --with requests python notebook_management.py --help
Set OPEN_NOTEBOOK_URL to the backend origin and OPEN_NOTEBOOK_PASSWORD if enabled.
"""

import argparse
import json

from _common import record_path, request_json


def create_notebook(name, description=""):
    return request_json("POST", "/notebooks", json={
        "name": name, "description": description,
    })


def list_notebooks(archived=None):
    """Return all notebooks; a supplied bool filters active/archived notebooks."""
    params = {} if archived is None else {"archived": str(archived).lower()}
    return request_json("GET", "/notebooks", params=params)


def get_notebook(notebook_id):
    return request_json("GET", f"/notebooks/{record_path(notebook_id)}")


def update_notebook(notebook_id, name=None, description=None, archived=None):
    payload = {key: value for key, value in {
        "name": name, "description": description, "archived": archived,
    }.items() if value is not None}
    return request_json("PUT", f"/notebooks/{record_path(notebook_id)}", json=payload)


def delete_notebook(notebook_id, delete_sources=False):
    """Delete notebook, its notes/chats, and optionally its exclusive sources.

    The Python argument is retained for compatibility; the API query parameter is
    delete_exclusive_sources. Inspect the returned counts, not a guessed count.
    """
    path = f"/notebooks/{record_path(notebook_id)}"
    preview = request_json("GET", path + "/delete-preview")
    print(f"Deleting {preview['note_count']} notes; "
          f"{preview['exclusive_source_count']} exclusive and "
          f"{preview['shared_source_count']} shared sources affected")
    return request_json("DELETE", path, params={
        "delete_exclusive_sources": str(delete_sources).lower(),
    })


def link_source_to_notebook(notebook_id, source_id):
    """Associate a source; verify membership before repeatedly linking it."""
    return request_json("POST", f"/notebooks/{record_path(notebook_id)}"
                        f"/sources/{record_path(source_id)}")


def unlink_source_from_notebook(notebook_id, source_id):
    return request_json("DELETE", f"/notebooks/{record_path(notebook_id)}"
                        f"/sources/{record_path(source_id)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archived", choices=["true", "false"])
    args = parser.parse_args()
    archived = None if args.archived is None else args.archived == "true"
    print(json.dumps(list_notebooks(archived), indent=2))


if __name__ == "__main__":
    main()

````

<a id="resource-4a07e426acd9662c"></a>

### `scripts/source_ingestion.py`

<!-- embedded-resource: {"path":"scripts/source_ingestion.py","encoding":"utf-8","bytes":6148,"sha256":"d51943cd35847040a5b9689c9a4d297b6a08536afeca8c1cef3f436dd41832fd"} -->
````python
"""Source ingestion helpers; CLI lists sources without creating demo records.

Requires requests and a running Open Notebook backend with a processing worker.
Set OPEN_NOTEBOOK_URL and, when enabled, OPEN_NOTEBOOK_PASSWORD.
"""

import argparse
import json
import math
from pathlib import Path
import time

from _common import record_path, request_json


def _source_fields(notebook_id, source_type, process_async, embed):
    return {
        "type": source_type,
        "notebooks": json.dumps([notebook_id]),
        "async_processing": str(process_async).lower(),
        "embed": str(embed).lower(),
    }


def add_url_source(notebook_id, url, process_async=True, embed=False):
    data = _source_fields(notebook_id, "link", process_async, embed)
    data["url"] = url
    return request_json("POST", "/sources", data=data)


def add_text_source(notebook_id, title, text, process_async=False, embed=False):
    data = _source_fields(notebook_id, "text", process_async, embed)
    data.update(title=title, content=text)
    return request_json("POST", "/sources", data=data)


def upload_file_source(notebook_id, file_path, process_async=True, embed=False):
    path = Path(file_path)
    with path.open("rb") as handle:
        return request_json("POST", "/sources",
                            data=_source_fields(notebook_id, "upload", process_async, embed),
                            files={"file": (path.name, handle)})


def wait_for_processing(source_id, poll_interval=5, timeout=300):
    """Return completed status; raise on failure, unknown legacy state or timeout.

    Status=None with no command can describe synchronous/legacy sources. Confirm
    full_text exists before treating those as complete. Embeddings need a separate
    embedded_chunks check if vector retrieval is required.
    """
    if not all(math.isfinite(value) and value > 0 for value in (timeout, poll_interval)):
        raise ValueError("timeout and poll_interval must be finite and positive")
    deadline = time.monotonic() + timeout
    path = f"/sources/{record_path(source_id)}"
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"Source {source_id} processing timed out")
        status = request_json("GET", path + "/status", timeout=min(30, remaining))
        state = status.get("status")
        if state == "completed":
            return status
        if state in {"failed", "error", "canceled", "cancelled"}:
            raise RuntimeError(f"Source {source_id} processing {state}: {status.get('message', '')}")
        if state is None and not status.get("command_id"):
            source = request_json("GET", path, timeout=max(0.001, min(30, deadline - time.monotonic())))
            if source.get("full_text"):
                return status
            raise RuntimeError(f"Source {source_id} has no command and no extracted text")
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"Source {source_id} processing timed out")
        time.sleep(min(poll_interval, remaining))


def list_sources(notebook_id=None, limit=20, offset=0):
    """Return one page. /sources supports 1..100 rows and zero-based offsets."""
    if not 1 <= limit <= 100 or offset < 0:
        raise ValueError("limit must be 1..100 and offset must be nonnegative")
    params = {"limit": limit, "offset": offset, "sort_by": "created", "sort_order": "asc"}
    if notebook_id:
        params["notebook_id"] = notebook_id
    return request_json("GET", "/sources", params=params)


def iter_sources(notebook_id=None, page_size=100, max_pages=1000):
    """Paginate a stable collection, raising on malformed/repeated pages or the cap.

    Writes during iteration may shift pages. Discard partial results after an error;
    an empty or short page is required to establish completion within max_pages.
    """
    if not isinstance(max_pages, int) or isinstance(max_pages, bool) or max_pages < 1:
        raise ValueError("max_pages must be a positive integer")
    offset = 0
    seen_ids = set()
    for _ in range(max_pages):
        page = list_sources(notebook_id, page_size, offset)
        if not isinstance(page, list) or len(page) > page_size:
            raise RuntimeError("Invalid source page: expected a list within the requested limit")
        page_ids = []
        for source in page:
            source_id = source.get("id") if isinstance(source, dict) else None
            if not isinstance(source_id, str) or not source_id:
                raise RuntimeError("Invalid source page: each record must have a nonempty string id")
            page_ids.append(source_id)
        if len(set(page_ids)) != len(page_ids) or seen_ids.intersection(page_ids):
            raise RuntimeError("Repeated source IDs: collection changed or pagination did not advance")
        seen_ids.update(page_ids)
        yield from page
        if len(page) < page_size:
            return
        offset += len(page)
    raise RuntimeError("Source pagination reached max_pages; completeness is unknown")


def get_source_insights(source_id):
    return request_json("GET", f"/sources/{record_path(source_id)}/insights")


def retry_failed_source(source_id):
    """Retry once after inspecting failure; upstream retry always requests embedding."""
    path = f"/sources/{record_path(source_id)}"
    status = request_json("GET", path + "/status")
    if status.get("status") not in {"failed", "error"}:
        raise ValueError("Retry only a confirmed failed source; inspect active/unknown jobs first")
    return request_json("POST", path + "/retry")


def delete_source(source_id):
    return request_json("DELETE", f"/sources/{record_path(source_id)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notebook-id")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--offset", type=int, default=0)
    args = parser.parse_args()
    print(json.dumps(list_sources(args.notebook_id, args.limit, args.offset), indent=2))


if __name__ == "__main__":
    main()

````
