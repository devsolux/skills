---
name: protein-design-tamarind
description: "Provides access to a collection of open-source molecular design and structural biology tools on the Tamarind Bio platform, via its REST API or MCP server — no local GPUs required. Tamarind bundles popular open-source models for structure prediction (AlphaFold, Boltz, Chai, ESMFold), protein, binder, and de novo design (RFdiffusion, ProteinMPNN, BoltzGen), antibody and nanobody design and developability, protein-ligand docking (DiffDock, Autodock Vina), binding-affinity prediction, MSA generation, and molecular dynamics. Use when the user mentions Tamarind or tamarind.bio, wants to run any of these open-source tools in the cloud, references app.tamarind.bio/api or the x-api-key header, or needs to submit batches of sequences for structural or biophysical characterization."
relations: "cheminformatics-diffdock, cheminformatics-rdkit, lab-automation-adaptyv, materials-chemistry-molecular-dynamics, materials-chemistry-rowan, protein-design-esm, protein-design-glycoengineering, protein-design-relion"
metadata:
  category: "protein-design"
  display-name: "Tamarind Bio"
  source-file: "protein-design/protein-design-tamarind.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Provides access to a collection of open-source molecular design and structural biology tools on the Tamarind Bio platform, via its REST API or MCP server — no local GPUs required."
---

# Tamarind Bio

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize protein-design-tamarind --output /tmp/protein-design-tamarind-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Tamarind runs molecular-design and structural-biology tools on managed compute:
structure prediction, protein and antibody design, docking, binding-affinity
prediction, MSA generation, and molecular dynamics. Use it when the user requests
Tamarind, its REST API/MCP server, or cloud execution of these scientific tools.
For local sequence processing or molecular descriptors, use a local library.

## Sources and review scope

The REST contracts and public catalog were reviewed on **2026-09-30**. Examples are
illustrative until validated against the user's account; this review did not run
authenticated jobs or establish scientific accuracy for any model.

- [API index](https://app.tamarind.bio/llms.txt) and
  [complete guide](https://app.tamarind.bio/llms-full.txt).
- [Current OpenAPI](https://app.tamarind.bio/api/openapi.json) includes discovery,
  validation, jobs, files, and newer pipeline/custom-tool surfaces.
  [openapi.yaml](https://app.tamarind.bio/openapi.yaml) is also available. Check that
  needed paths exist: the merged spec can return HTTP 200 with only its classic
  surface when the backend spec cannot be fetched.
- [Public catalog](https://app.tamarind.bio/tools.json) needs no key; query `?type=`
  or `?tag=`. It documents public tools and conditional required settings, not
  every optional parameter or account entitlement.
- [Product documentation index](https://docs.tamarind.bio/llms.txt) links to
  Markdown pages, including the [MCP guide](https://docs.tamarind.bio/tamarind/mcp-server.md).

Fetch the account's current schemas before composing a run. Where the prose guide
and OpenAPI differ, prefer the operation/schema for field shapes, and record any
unresolved difference rather than guessing.

## Access

1. Use the user's Tamarind deployment. The shared base is
   `https://app.tamarind.bio/api`; a dedicated organization deployment has its own
   host and account data. Every relative REST path below is under `/api`.
2. Obtain a key from the deployment's API settings and read it from
   `TAMARIND_API_KEY`; send it as `x-api-key`. Keep keys out of files and logs.
3. Check the account's current allowance and compute budget before scaling up.
   Free usage is a monthly allowance, not an unconditional promise of ten jobs
   forever; billing and entitlements can change.

```bash
# Public discovery requires no credential.
curl --fail-with-body 'https://app.tamarind.bio/tools.json?type=alphafold'
# Account-scoped discovery:
curl --fail-with-body 'https://app.tamarind.bio/api/tools' \
  -H "x-api-key: $TAMARIND_API_KEY"
```

For REST examples install `requests` in the execution environment. The official
CLI distribution is **`tamarind-cli`**, and its Custom Tools Python client imports
as `from tamarind import Tamarind`; the unrelated package named `tamarind` is not
this client. See the [SDK reference](https://app.tamarind.bio/api-docs/custom-tools-sdk-reference).
Core job recipes below use HTTP directly.

## Workflow

1. **Discover.** Read `GET /tools` and match the user's scientific task to the tool
   description. Built-ins return an array; `?custom=true` lists legacy custom
   tools only. Current custom deployments can be missing from this list: use the
   known deployed name and its schema before concluding that it is unavailable.
2. **Read the schema.** `GET /tools/{name}/schema` returns a JSON Schema for the
   `settings` object. `GET /tools` also supplies a trimmed `settings` parameter
   list. Check task-dependent fields, file extensions, list values, and defaults.
3. **Validate.** Send `POST /validate-job` with `type`, `settings`, and optional
   `jobName`. Check HTTP status first, then JSON `valid`. On success, inspect and
   use `normalized` as the settings to submit. Address `unrecognized_settings`
   if returned, even alongside `valid: true`: an optional-field typo can otherwise
   silently leave the default in effect. Validation checks fields, not all submit
   policies, queue limits, or deployment readiness.
4. **Submit once.** `POST /submit-job` takes `jobName`, `type`, `settings`, optional
   `version` for a custom-tool build, and optional/organization-required
   `projectTag`. Persist the submitted name and settings. A successful response
   is plain text, not a JSON receipt. Use the returned stored name.
5. **Poll.** `GET /jobs?jobName=...` returns a row directly. Single-job terminal
   states are `Complete`, `Stopped`, and `Failed`; handle legacy `Deleted` or an
   exact-lookup error without looping indefinitely. Poll batch parents using
   `batchStatus`, and poll newer pipelines on their own run endpoint.
6. **Download and inspect.** `POST /result` returns a JSON string URL on **200**,
   or **202** with `status: "preparing"`. Retry result retrieval after 202, without
   resubmitting compute. GET the signed URL without the Tamarind API-key header.
   Download the archive only for successful runs; request `fileName: "output.log"`
   for stopped/failed jobs. Verify the scientific outputs after downloading.

[Workflow recipes](#resource-87638ec0985efc91) implement validation, stored names,
bounded polling, 202 handling, batch validation, and pagination. They are locally
smoke-tested with simulated responses; authenticated execution remains untested.

## Picking tools and interpreting results

Select by inputs, intended output, and modeling assumptions, then confirm the
candidate in the live catalog. These are anchors, not a guaranteed catalog:

| Task | Candidates and decisions |
|---|---|
| Protein/complex structure | `alphafold` for AF2 monomers/multimers; `boltz`, `chai`, or `protenix` for cofolding including ligands/nucleic acids; `esmfold` for fast single-sequence protein folding. Check `esmfold2` separately: its current catalog includes protein, DNA, RNA, and ligand complexes. |
| Binder/motif design | `bindcraft`, `boltzgen`, `rfdiffusion`; choose by target type, scaffold constraints, and required structure inputs. |
| Inverse folding | `proteinmpnn`/`ligandmpnn` consume structures and design sequences. Re-fold designs and compare to the intended backbone/interface. |
| Small-molecule docking | `autodock-vina` for a fixed receptor and search box; `diffdock` for diffusion docking; `boltz`/`chai` for cofolding. Choose the modeling approach for the task, not to avoid supplying a required input. |
| Antibody/developability/MSA/MD | Filter descriptions and schemas for the specific task; availability and inputs differ by tool. |

Confidence scores describe model confidence, not experimental binding, specificity,
or affinity. Compare designed backbones, interfaces, clashes, chain/residue mapping,
and developability. Check ligand chemistry and stereochemistry; docking scores
are not interchangeable with measured binding free energies. Record tool/model,
input provenance, chain mapping, seeds/samples, MSA/template choices, normalized
settings, and any user-selected filtering thresholds.

Honor the user's selected tool and budget. Use authorized defaults for routine
choices; surface unresolved choices that materially affect the scientific task or
compute scope before a large campaign. Never silently substitute a different
scientific task because its inputs are easier to supply.

## File inputs and chaining

- Upload a structure with `PUT /upload/{filename}` (binary body; follow the
  documented redirect), then reference the registered relative name, e.g.
  `target.pdb` or `inputs/target.pdb` when `?folder=inputs` was used.
- Confirm names using `GET /files`; it returns a non-paginated array for the
  selected folder, not a list of a job's outputs.
- Prefer these paths over inline file content. The current guide says redundant
  account-email prefixes are stripped; there is no longer a universal
  double-prefix failure. Arbitrary strings are not necessarily file references.
- Reuse a completed job's file as `JobName/path/to/file.ext`, matching the next
  parameter's supported extensions and list/scalar shape. Do not guess filenames.
- ProteinMPNN designs must feed a folding tool's **sequence** field. A structural
  template field does not mean "fold this designed sequence". Read generated
  FASTA/CSV sequences and validate one folding settings object per sequence.
- Do not author internal fields such as `submit_method`, `msa`, or `monomer_msa`.

## Batches and pipelines

`POST /submit-batch` accepts one `type`, a nonempty `settings` array, `batchName`,
and optional parallel `jobNames`. Validate **every** row using array-mode
`/validate-job` (up to 1,000 rows per call), and use each row's normalized settings.
Submission allows up to **30,000 expanded jobs**, counting design fan-out, and
has a separate approximately **4.5 MB** request limit. Split on both constraints.
Do not assume old `weightedHoursBudget`, `maxRuntimeSeconds`, or `gpuType` request
fields enforce a cap: they are absent from the current batch schema. Use confirmed
account controls and an agreed job/sample count.

Poll `GET /jobs?jobName=<batchName>` until `batchStatus` is `Complete`, `Stopped`,
or `AggregationFailed`. Subjobs can finish before aggregation. Fetch the archive
through `/result` and handle 202; `resultUrl` is optional and is not a reliable
readiness signal. Page `GET /jobs?batch=...` using `startKey` to inspect children.

For new saved workflows use the template/run API under `/pipelines`: read the
current pipeline graph contract, validate the proposed run with
`POST /pipelines/validate`, submit with `POST /pipelines/submit` (required
`name`, `bindings`, and one of `templateId`/`pipeline`), and poll
`GET /pipelines/runs/{run_id}`. Its statuses are lowercase and separate from job
statuses. The legacy `/submit-pipeline` and `/run-pipeline` remain documented;
[API reference](#resource-e29aeacd294b7670) gives their actual required fields.

## MCP alternative

Connect to `https://mcp.tamarind.bio/mcp` with OAuth 2.1 or the `x-api-key` header.
The official guide confirms `submitJob`, `submitBatch`, `getJobs`, `getResult`,
`uploadFile`, and `getFiles`. Read the connected server's `tools/list` schemas
before using signatures or interpreting result envelopes.

If the connection advertises discovery/validation helpers such as
`getAvailableTools`, `getJobSchema`, or `validateJob`, use their current schemas.
Extra helpers, filter vocabularies, `submitBatch(fromJob=...)`, and upload-through-
MCP variants are not guaranteed by the public guide. This review's anonymous
`tools/list` request returned 401, so their current contracts were not verified.
Use the documented REST equivalents when needed.

## Recovery

HTTP auth failures differ by route: classic endpoints can answer **400**, jobs
can answer **401** or gateway **403**, and usage can answer **401**. A 403 is not
proof of a budget error. Check status and the actual response body before changing
settings. Submission errors may be JSON or plain text regardless of Content-Type.

A timeout/5xx on submit does not prove that nothing queued. Look up the persisted
name before retrying; for campaigns use `POST /jobs/search` with up to 1,000 names
per request. Respect rate limits and avoid one-request-per-job polling at scale.
A 413 rejects the oversized request before creating jobs; split the body or upload
file content separately. `DELETE /delete-job` is a **soft delete**: it hides the
job and leaves stored result files intact.

## Reference files

- [API reference](#resource-e29aeacd294b7670): endpoint shapes, validation,
  pagination, authentication differences, and legacy/new pipeline boundaries.
- [Tool catalog](#resource-ef74eb33f108a17f): schema interpretation and discovery.
- [Examples](#resource-ef82de067f639b47): current catalog-backed settings examples
  and tool-specific caveats, explicitly bounded by verification scope.
- [Workflows](#resource-87638ec0985efc91): executable HTTP recipes with local mocked
  verification; no authenticated scientific jobs were run for this review.

## Runtime notes

### Environment and dependencies

Requires Python 3.10+, a Tamarind Bio account, and an API key from app.tamarind.bio. Uses the `requests` library against the public REST API (these recipes use HTTP directly). Network access required. Optional MCP server at mcp.tamarind.bio/mcp for agent hosts.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "trigger-keywords": "protein structure prediction, AlphaFold, Boltz, Chai, ESMFold, protein design, binder design, de novo design, antibody design, nanobody, protein-ligand docking, DiffDock, Autodock Vina, binding affinity, MSA generation, inverse folding, ProteinMPNN, RFdiffusion, BoltzGen, cloud GPU biology, structure prediction API, x-api-key, developability, adme, enzyme, peptide, protein language models, molecular design",
  "openclaw": {
    "primaryEnv": "TAMARIND_API_KEY",
    "envVars": [
      {
        "name": "TAMARIND_API_KEY",
        "required": true,
        "description": "Tamarind Bio API key sent as the x-api-key header."
      }
    ]
  }
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/api_reference.md`](#resource-e29aeacd294b7670)
- [`references/examples.md`](#resource-ef82de067f639b47)
- [`references/tool_catalog.md`](#resource-ef74eb33f108a17f)
- [`references/workflows.md`](#resource-87638ec0985efc91)

<a id="resource-e29aeacd294b7670"></a>

### `references/api_reference.md`

<!-- embedded-resource: {"path":"references/api_reference.md","encoding":"utf-8","bytes":12434,"sha256":"79006c624fdd027952bc97785e7190acd0ef7df6f3586f7a11a458def4e1b4cc"} -->
````markdown
# Tamarind Bio REST API reference

Reviewed 2026-09-30 against the [current OpenAPI](https://app.tamarind.bio/api/openapi.json),
[REST guide](https://app.tamarind.bio/llms-full.txt), and
[public catalog](https://app.tamarind.bio/tools.json). These are documentation
checks, not authenticated endpoint tests.

All paths below are relative to `https://app.tamarind.bio/api`, or the user's
organization deployment's `/api` base. Requests use `x-api-key` except public
catalog discovery. Do not send the key when downloading a signed storage URL.

## Endpoint map

| Method | Path | Request and response |
|---|---|---|
| GET | `/tools-catalog` | Public catalog; also at host-level `/tools.json`. Optional `type`/`tag` filters; `tools` contains public types and conditional required settings. |
| GET | `/tools` | Account-scoped array with `name`, descriptions, trimmed `settings`, and optional output metadata. `custom=true` selects legacy custom tools only. |
| GET | `/tools/{name}/schema` | JSON Schema for the settings object. Optional `version` pins a custom build. 404 covers missing, inaccessible, and mid-deploy tools. |
| POST | `/validate-job` | `type`, object/array `settings`; optional `jobName` (single), `jobNames` (array), `version`. HTTP 200 contains a `valid` verdict. |
| POST | `/submit-job` | `jobName`, `type`, object `settings`; optional `version`, `projectTag`. 200 is a **plain-text** confirmation. |
| POST | `/submit-batch` | `batchName`, `type`, array `settings`; optional parallel `jobNames`, `version`, `projectTag`. 200 schema has `batchName`, `jobs`, `totalJobs`. |
| GET | `/jobs` | Exact lookup or cursor-paginated listing; shapes below. |
| POST | `/jobs/search` | `jobNames` (up to 1,000), optional `organization`, `includeSubjobs`, `jobEmail`. Returns `jobs`, `notFound`, `statuses`. |
| POST | `/result` | `jobName`; optional `fileName`, `pdbsOnly`, `jobEmail`, `noAsync`. 200 JSON string URL or 202 preparing object. |
| POST | `/stop-job` | `jobName`; stops queued/running work, including stoppable batch children. Returns `message`, `stoppedCount`. |
| DELETE | `/delete-job` | `jobName`; soft-deletes the job/batch children from listings. Result files remain. Unknown name: 400. |
| PUT | `/upload/{filename}` | Binary body; optional `folder`. This route redirects to the upload service; follow redirects. |
| GET | `/files` | Optional `folder`, `includeFolders=true`; complete array of name strings for that folder, no pagination. |
| DELETE | `/delete-file` | Query `filePath` **or** `folder`. A folder request removes its files. |
| GET | `/usage-statistics` | `statistic=hours\|weighted_hours\|jobs`, `scope=user\|organization`; details below. |
| POST | `/submit-pipeline` | Legacy inline execution: `jobName`, `stages`, conditional `initialInputs`, optional `projectTag`. |
| POST | `/run-pipeline` | Legacy saved execution: `jobName`, `pipelineName`, nonempty `initialInputs` array, optional `version`. |

## Discovery and validation

`/tools` is an array, not `{"tools": [...]}`. Each trimmed parameter has `name`
and `required`; optional metadata includes `type`, `description`, `default`,
`options`, `extension`, and `list`. Filter built-ins client-side; arbitrary search
query parameters are not documented. `/tools?custom=true` does not discover
current custom deployments: use the deployed name and `/tools/{name}/schema`.

The latter is a **JSON Schema document**, not the trimmed parameter array and not
an MCP `parameters` envelope. Domain strings may carry `x-tamarind-type`. Numeric
strings and sequence normalization are not fully checked by JSON Schema bounds;
use `/validate-job` for domain validation and file existence. Keep `version`
consistent across schema, validate, and submit for a pinned custom build.

For valid credentials, `/validate-job` returns 200 whether valid or invalid:

- Single success: `{"valid": true, "normalized": {...}}`. Current `normalized`
  contains cleaned settings and defaults intended for submission. Inspect these
  defaults for model/sample-count changes, then submit that settings object.
- Single failure: `valid: false`, `error`, possibly `missing_fields` and `code`.
  `missing_fields` may be empty despite failure. Do not interpret quota/policy
  codes as sequence-format errors.
- `job_name` reflects name normalization when `jobName` was supplied;
  `job_name_changed` indicates a change. Persist this stored name.
- The guide additionally documents `unrecognized_settings`: correct every typo,
  even if `valid` is true. Unknown settings sent directly to submit are carried
  through and may silently leave the intended optional field at its default.
- For array input, inspect **presence of `results`**, not just `valid`.
  `results` holds one verdict per row, with its `index`, and top-level `valid`
  aggregates all rows. If `results` is absent, the whole request was rejected and
  top-level `error` explains why. Array validation supports at most 1,000 rows
  per call and approximately 4.5 MB; large normalized responses can also require
  smaller chunks. Validate all rows, not a representative sample.

Field validation does not reserve compute or re-check every organization policy,
queue constraint, or custom-tool deployment state. A valid verdict can still be
rejected at submission. Do not manually add internal routing settings.

## Names, projects, and batches

Names are sanitized: whitespace becomes `_` and characters outside
`[A-Za-z0-9_.-]` are removed. Send an already-clean, nonempty name of at most 200
characters so exact job lookup works; this is a compatibility limit, not a
100-character submit validator. Parse the actual name from the successful
`<stored-name> submitted to queue.` response. On a lost response, check that
persisted clean name before retrying.

`projectTag` accepts an organization project ID or name. It is normally optional
but required under an organization's project policy. A refusal may include
`availableProjects`; absence does not establish that no projects exist.

Batch `settings` must be a nonempty array. If `jobNames` is supplied it must have
the same length, with no duplicates or child name equal to the parent. Stored
child names may be prefixed/rewritten; enumerate `/jobs?batch=...` rather than
assuming names. The batch cap is **30,000 jobs after design fan-out**, plus a
separate approximately **4.5 MB** request cap. The older `{tool, jobs:[...]}`
alternative is not the current documented contract. Do not rely on undocumented
`weightedHoursBudget`, `maxRuntimeSeconds`, or `gpuType` keys for limits.

## Jobs, status, and pagination

`GET /jobs` query fields: `jobName`, `batch`, `limit` (1–1,000; default 1,000),
`startKey`, `batchOnly`, `includeSubjobs`, `includeSequences`, `organization`, and
`jobEmail`. Use lowercase string `true` for boolean query values.

- Own-account exact `jobName`: row directly, without a `jobs` wrapper.
- Listing or `batch`: `{"jobs": [...], "statuses": {...}, "startKey": ...}`.
  Follow nonempty `startKey` even when a page is short. Batch children paginate.
- `organization=true` exact-name collisions have a legacy exceptional response
  shape; prefer a known owner with `jobEmail`. `/jobs/search` instead selects the
  newest visible match for each requested name, not every member's match.
- `includeSubjobs=true` includes children in ordinary listings. `batchOnly=true`
  selects parents. `includeSequences` is retained for compatibility; do not
  assume it controls `Settings` presence.
- Page `statuses` is generally page-local, but organization queries may return a
  collection-wide tally. Do not sum those tallies to infer batch completion.

Rows require `JobName`, `JobStatus`, `Created`. Other fields are optional:
`Type`, `Started`, `Completed`, `Batch`, `WeightedHours`, `Settings`, `Score`,
`User`, `batchStatus`, `AggregationError`, and result/aggregation metadata.
`Settings` can be JSON text or a structured value; `Score` may be a string,
number, or null. Do not assume every successful tool emits pLDDT or any score.
`/jobs/search` omits large settings/scores/errors and result URLs; fetch individual
details only when needed.

Single-job terminal states are `Complete`, `Stopped`, `Failed`. Handle legacy
`Deleted` and lookup errors; a deleted/missing job need not remain pollable.
A batch parent uses `batchStatus`: `Running`, `Aggregating`, `Complete`, `Stopped`,
`AggregationFailed`. Discriminate by `Type == "batch"`/`batchStatus`, not
`statuses`, which also appears for a single job.

The guide and schema disagree about whether compatibility rows expose a signed
`resultUrl`; the schema makes it optional. Use `/result` for all downloads.

## Results and uploads

Check HTTP status **before** decoding `/result`:

- **200:** `response.json()` is the signed URL string; download with a separate
  GET, no API key. File requests return that file instead of an archive.
- **202:** object with `status: "preparing"`, `jobName`, and `message`; wait and
  repeat the same result call. Do not resubmit compute.
- `noAsync: true` changes a not-yet-built archive to a 400 instead of 202.
- A result request can wait up to approximately 290 seconds for archive assembly;
  use an adequate read timeout and persist the job name to resume later.
- `fileName: "output.log"` is permitted for failed/stopped jobs before completion.

Upload uses `Content-Type: application/octet-stream`; `curl -L --data-binary`
follows the documented upload redirect. The schema describes success fields
`message`, `fileUrl`, `signedUrl`, but verify registered names with `/files` and
pass the **relative stored path** (`target.pdb` or `inputs/target.pdb`) to a tool.
The current guide says a redundant account-email prefix is stripped. Prefer the
relative path; do not construct internal storage keys. Prior results use
`JobName/path/to/file.ext`. Inline text can cause side effects/large bodies during
validation; prefer uploaded paths.

## Usage and pipeline boundaries

Usage defaults to `statistic=hours`, `scope=organization`. The response has
`users` (each with `email`, `total`, per-tool `tools`), `lastUpdated`, and
`metadata.statistic`/`metadata.scope`. Unauthorized organization scope can narrow
to the user: read the applied scope. Weighted hours depend on compute resources;
inspect the current account report rather than assuming a per-job price.

Legacy `/submit-pipeline` requires `jobName` and `stages`; every stage requires
`task` and nonempty `toolSettings` keyed by tool name. `initialInputs` is required
when the first stage uses the `"pipe"` placeholder; file/sequence inputs must
match that stage. Filter names must be in the tool's published `filterMetrics`.
`/run-pipeline` requires `jobName`, `pipelineName`, and `initialInputs` (array of
uploaded PDB filenames or raw sequences with unique basenames), not an `inputs`
alias. Both return plain-text submission confirmations.

For new integrations, consult the [pipeline guide](https://docs.tamarind.bio/tamarind/pipelines.md):
`POST /pipelines/templates` creates a template; `POST /pipelines/validate` checks
the same run body accepted by `POST /pipelines/submit`: required `name`,
`bindings`, and exactly one of `templateId` or inline `pipeline`, plus optional
version and permitted per-node overrides. `idempotencyKey` enables safe retries
on this newer submit surface. Poll
`GET /pipelines/runs/{run_id}` with its lowercase statuses:
`queued`, `running`, `finished`, `partial`, `stopped`, `failed`. Terminal partial
runs need per-step inspection. Pipeline runs are not visible through `/jobs`.
Check the live spec for graph/binding shapes and account feature availability.

## Errors and safe retries

Classic auth rejection is often 400 recovery JSON; jobs use 401 problem JSON or
an earlier gateway 403; usage can return 401. A 403 can also mean policy, quota,
or tool access. Parse the actual error; do not treat every 403 as a budget cap.
Exact unknown job lookup is 400, not a guaranteed 404.

Submit 400 errors may be JSON or plain text, independent of Content-Type.
Ordinary duplicate-name checks return 400; concurrent locks can return 409.
A 413 means the request was rejected before jobs were created (body shape varies
by deployment); split it or upload files. For timeout/5xx ambiguity, inspect the
stored name before retrying a submit. Back off on rate limits, and use batched
status/validation requests instead of flooding per-job calls.

````

<a id="resource-ef82de067f639b47"></a>

### `references/examples.md`

<!-- embedded-resource: {"path":"references/examples.md","encoding":"utf-8","bytes":5438,"sha256":"a539a62824b1d2960cdc86e730ec362c1025c3ea7169d8a74400d12d55953c87"} -->
````markdown
# Tamarind Bio illustrative settings and output interpretation

Reviewed **2026-09-30** using the [live public catalog](https://app.tamarind.bio/tools.json),
[REST contract](https://app.tamarind.bio/api/openapi.json), and tool documentation.
These examples are **not authenticated `validate-job` results**. Replace file
placeholders, read `GET /tools/{name}/schema`, then validate each settings object
before a compute submission. Historical exact error messages are not a contract.

## Authentication and discovery check

This read-only check does not submit jobs. Supply the user's deployment and key:

```python
import os
import requests

base = os.environ.get("TAMARIND_BASE_URL", "https://app.tamarind.bio/api").rstrip("/")
headers = {"x-api-key": os.environ["TAMARIND_API_KEY"]}
response = requests.get(f"{base}/tools", headers=headers, timeout=(10, 60))
response.raise_for_status()
tools = response.json()
assert isinstance(tools, list)
print("[OK] Account tool catalog returned", len(tools), "entries")
```

To check a payload next, use `/validate-job` as shown in [workflows](workflows.md).
That call requires authentication even though it does not spend a compute job.

## AlphaFold monomer and multimer

`sequence` is the public catalog's required setting for `alphafold`:

```json
{"sequence": "MQIFVKTLTGKTITLEVEPSDTIENVKAKIQDKEGIPPDQQRLIFAGKQLEDGRTLSDYNIQKESTLHLVLRLRGG"}
```

For a homodimer, this illustrative short sequence pair shows colon separation:

```json
{"sequence": "MKTAYIAKQRQISFVKSHFSRQLEERLGLIE:MKTAYIAKQRQISFVKSHFSRQLEERLGLIE"}
```

It does not establish that these chains interact. Read optional model-count,
recycle, MSA, and template fields from the account schema instead of assuming
string versus numeric representations or defaults.

## Boltz and Chai sequence modes

```json
{"inputFormat": "sequence", "sequence": "MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQVKVKALP"}
```

The current public catalog makes `inputFormat` **optional with default
`"sequence"`** for both tools. Boltz advertises `sequence`, `list`, `molecules`,
and `yaml`; Chai advertises `sequence`, `molecules`, and `list` (no YAML mode in
this catalog). Set a mode explicitly when useful, then supply its conditional
fields. Do not claim that omitting `inputFormat` universally fails validation.

## DiffDock with a SMILES ligand

```json
{"proteinFile": "target.pdb", "ligandFormat": "SMILES",
 "ligandSmiles": "CC(=O)Oc1ccccc1C(=O)O"}
```

Upload an actual target first. The current `proteinFile` declaration accepts PDB
and CIF extensions. `ligandFormat` defaults to `"sdf/mol2 file"`; set `"SMILES"`
to activate `ligandSmiles`. The file branch uses `ligandFile` with SDF/MOL2.

## AutoDock Vina with a SMILES ligand

```json
{"receptorFile": "receptor.pdb", "ligandFormat": "smiles",
 "ligandSmiles": "CC(=O)Oc1ccccc1C(=O)O"}
```

This is the **catalog-backed minimum branch**, not a complete scientific docking
protocol. Vina uses `receptorFile`, accepts PDB/CIF, and its `ligandFormat` values
are lowercase `"sdf"`/`"smiles"` with default `"sdf"`. Determine a meaningful
search box from the receptor/pocket and read its current fields, units, and
sampling settings from the full account schema. The public required-settings
catalog does not verify optional box parameter names or their defaults; do not
reuse coordinates from an unrelated target or claim arbitrary example coordinates
are required API settings.

## ProteinMPNN inverse folding

```json
{"pdbFile": "backbone.pdb", "designedResidues": {"A": "1 2 3 4 5"}}
```

The selected residues must exist on chain A of the uploaded structure. The
catalog currently declares PDB/CIF input and a space-separated residue-list
representation. Its empty-map default does not justify assuming which chains or
residues will be redesigned. Inspect the full schema to choose a model variant,
sample count, and explicit design region, then validate. Fold generated sequences
through the folding tool's `sequence` field, not a template parameter.

## Outputs and failure interpretation

- `Score` is optional and can be JSON text, a number, or null; parse by actual
  type. Metrics and output filenames depend on the tool/task/version.
- `/tools` can expose `outputs.mainCSV`, task-specific `outputs.byTask`, column
  metadata, and `filterMetrics`. Use these and the actual archive to find data;
  do not assume every folder emits `rank_*.pdb` or every tool has pLDDT.
- pLDDT, pTM, and interface confidence are model confidence estimates, not proof
  of affinity, specificity, or experimental validation. Assess geometries and
  chemical validity and compare only compatible metrics/scales.
- `Complete` permits result retrieval but does not prove usable scientific
  output. `Stopped`/`Failed` require log inspection (`fileName: "output.log"`).
- `/result` 202 means archive preparation: wait and repeat retrieval. It is not
  an instruction to run the scientific job again.
- `/validate-job` success returns the normalized settings to submit. An unknown
  key warning still needs correction; a typo in an optional field can otherwise
  run with the wrong default.
- Relative uploaded paths and `JobName/path/to/file.ext` references are distinct
  from inline content. Avoid inventing storage keys or treating arbitrary text
  as an existing file. Current documentation says redundant email prefixes are
  stripped; older double-prefix errors are no longer universal.

````

<a id="resource-ef74eb33f108a17f"></a>

### `references/tool_catalog.md`

<!-- embedded-resource: {"path":"references/tool_catalog.md","encoding":"utf-8","bytes":3983,"sha256":"6e624c5becaefa1feb528e0959a6422f4775dbeeb56f7af9249f5b0b17fd0511"} -->
````markdown
# Tamarind Bio tool discovery and schemas

Reviewed 2026-09-30 against the [public catalog](https://app.tamarind.bio/tools.json)
and [OpenAPI](https://app.tamarind.bio/api/openapi.json). Catalog presence is not
proof of account entitlement or of a model's suitability for a scientific task.

## Three distinct discovery shapes

1. **Public** `https://app.tamarind.bio/tools.json` (or `/api/tools-catalog`): object
   containing `tools`, counts, and tags. Entries use **`type`**, `displayName`,
   `description`, `tags`, and `requiredSettings`. Filter with `?type=` or `?tag=`.
   Required settings may carry `tasks`, `conditionals`, and a `taskSetting`
   selector: alternative branches are not one combined required-field list.
2. **Authenticated** `GET /api/tools`: array of entries keyed by **`name`**, with
   trimmed `settings` parameters. Filter name/description client-side.
   `?custom=true` lists legacy custom tools, not all current custom deployments.
3. **Authenticated** `GET /api/tools/{name}/schema`: standard **JSON Schema** for
   settings, with requiredness, supported properties, enums, bounds, and domain
   hints such as `x-tamarind-type`. Optional `version` pins a custom build.

Do not confuse public `requiredSettings`, REST `settings`, and the JSON Schema
object. The public catalog is useful before obtaining credentials but omits
optional settings and restricted/custom tools. A known current custom tool can
be submittable even if `/tools` does not list it; check its schema directly.

In trimmed REST parameters, only `name` and `required` are guaranteed. Read
`type`, `default`, `description`, `options`, `extension`, and `list` defensively.
A type such as `pdb` need not mean only PDB files: `extension` may include `cif`.
A `list: true` parameter takes an array. Consult JSON Schema and domain validation
instead of reimplementing all UI gating from a trimmed parameter list.

## Task anchors

| Goal | Example catalog types | Modeling distinction |
|---|---|---|
| Protein/complex folding | `alphafold`, `boltz`, `chai`, `protenix`, `esmfold`, `esmfold2` | AF2, cofolding, single-sequence, and complex-capable models have different inputs and assumptions. ESMFold2 is not simply an alias for single-sequence ESMFold. |
| De novo binder/design | `rfdiffusion`, `boltzgen`, `bindcraft` | Motif scaffolding, target type, and available target structures determine fit. |
| Inverse folding | `proteinmpnn`, `ligandmpnn` | Structure to designed sequence; re-fold and assess the result. |
| Docking | `autodock-vina`, `diffdock`, `boltz`, `chai` | Fixed-receptor docking and cofolding answer different modeling questions. |
| Antibody/developability | Search descriptions/tags for antibody, nanobody, stability, solubility | Check sequence versus structure input and applicable molecule types. |
| MSA, MD, scoring | Search the relevant operation | Read required upstream inputs and compute settings. |

## Outputs and chaining

Current `/tools` can publish `taskType`, `outputTypes`, `filterMetrics`, and an
`outputs` block with `mainCSV`, `produces`, and `columns`. Missing declarations
mean unknown output, not no output. `outputs.byTask` overrides the cross-task
summary for a task-dependent tool; use the selected task's contract.

Distinguish a molecule generated by a tool from input data echoed into a scores
CSV. Use `filterMetrics` for allowed pipeline filter names; not every output
column is filterable. Read `lowIsGood` and units when present, then verify the
actual downloaded output. Avoid ranking all metric fields in the same direction.

## MCP discovery

The public [MCP guide](https://docs.tamarind.bio/tamarind/mcp-server.md) does not
specify the complete live tool schemas. If the connected server advertises
`getAvailableTools`, `getJobSchema`, modality/tag helpers, or `exampleJob`, read
those live definitions. Do not infer MCP envelopes/parameter names from REST.
Authenticated MCP tool discovery was not tested during this review.

````

<a id="resource-87638ec0985efc91"></a>

### `references/workflows.md`

<!-- embedded-resource: {"path":"references/workflows.md","encoding":"utf-8","bytes":11662,"sha256":"4b7c809e30f1e5c4bdd2645e8a1fb8f233f58520edeef3a6dd8b4fab53d16095"} -->
````markdown
# Tamarind Bio HTTP workflow recipes

These Python recipes target the official REST contracts reviewed **2026-09-30**.
They were smoke-tested locally using simulated responses, including failure,
normalization, pagination, and asynchronous-result cases. They have **not** been
executed against an authenticated Tamarind account. Scientific submissions below
are illustrative and consume compute when run.

Use Python 3.10+ and `requests`; set `TAMARIND_API_KEY` outside code. On a dedicated
organization deployment set `TAMARIND_BASE_URL` to that host's `/api` base. Save
job names so long runs can be checked in a later session.

## Common helpers

Copy this block into the working script. Validation is part of submission; the
result downloader only handles retrieval and never creates a replacement job.

```python
import json
import os
import re
import time
from pathlib import Path

import requests

BASE = os.environ.get("TAMARIND_BASE_URL", "https://app.tamarind.bio/api").rstrip("/")
HEADERS = {"x-api-key": os.environ["TAMARIND_API_KEY"]}
TERMINAL = {"Complete", "Stopped", "Failed", "Deleted"}


def api(method, path, *, timeout=(10, 60), **kwargs):
    response = requests.request(method, BASE + path, headers=HEADERS,
                                timeout=timeout, **kwargs)
    response.raise_for_status()  # inspect response body on HTTPError
    return response


def clean_name(name):
    # Use conservative names that exact GET /jobs can address.
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,200}", name):
        raise ValueError("Use a nonempty clean name of at most 200 characters")
    return name


def validate_settings(tool_type, settings, name=None):
    payload = {"type": tool_type, "settings": settings}
    if name is not None:
        payload["jobName"] = clean_name(name)
    verdict = api("POST", "/validate-job", json=payload).json()
    if not verdict.get("valid") or verdict.get("unrecognized_settings"):
        raise ValueError(f"Validation needs attention: {verdict}")
    return verdict


def submit_checked(tool_type, settings, name, project_tag=None):
    verdict = validate_settings(tool_type, settings, name)
    stored_name = clean_name(verdict.get("job_name", name))
    payload = {"jobName": stored_name, "type": tool_type,
               "settings": verdict["normalized"]}
    if project_tag is not None:
        payload["projectTag"] = project_tag
    # Persist before submitting; a timeout may still have queued the job.
    Path(f"{stored_name}.submission.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8")
    response = api("POST", "/submit-job", json=payload)
    suffix = " submitted to queue."
    if not response.text.endswith(suffix):
        raise RuntimeError("Unexpected receipt; inspect the persisted name before retrying")
    return clean_name(response.text[:-len(suffix)])


def wait_job(name, *, batch=False, max_seconds=3600, interval=30):
    deadline = time.monotonic() + max_seconds
    while time.monotonic() < deadline:
        row = api("GET", "/jobs", params={"jobName": name}).json()
        if batch:
            status = row.get("batchStatus")
            if status == "Complete":
                return row
            if status in {"Stopped", "AggregationFailed"} or row.get("JobStatus") in {
                "Stopped", "Failed", "Deleted"
            }:
                raise RuntimeError(f"Batch {name}: {row.get('AggregationError') or status}")
        else:
            status = row.get("JobStatus")
            if status in TERMINAL:
                return row
        time.sleep(interval)
    raise TimeoutError(f"Still pending: {name}; resume lookup later, do not resubmit")


def download_result(name, destination, *, file_name=None, max_seconds=3600):
    payload = {"jobName": name}
    if file_name is not None:
        payload["fileName"] = file_name
    deadline = time.monotonic() + max_seconds
    while time.monotonic() < deadline:
        # /result may wait about 290 seconds while assembling an archive.
        response = api("POST", "/result", json=payload, timeout=(10, 310))
        if response.status_code == 202:
            if response.json().get("status") != "preparing":
                raise RuntimeError("Unexpected asynchronous result response")
            time.sleep(30)
            continue
        if response.status_code != 200:
            raise RuntimeError(f"Unexpected result status: {response.status_code}")
        url = response.json()  # JSON string, not .text.strip('"')
        if not isinstance(url, str) or not url.startswith("https://"):
            raise ValueError("Result response did not contain an HTTPS download URL")
        # No Tamarind API key on a storage request. Stream potentially large zips.
        with requests.get(url, stream=True, timeout=(10, 120)) as download:
            download.raise_for_status()
            with Path(destination).open("wb") as handle:
                for chunk in download.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        handle.write(chunk)
        return
    raise TimeoutError(f"Archive still preparing for {name}; retry retrieval later")


def iter_jobs(**selectors):
    params = {"limit": 1000, **selectors}
    while True:
        page = api("GET", "/jobs", params=params).json()
        yield from page["jobs"]
        cursor = page.get("startKey")
        if not cursor:
            return
        params["startKey"] = cursor
```

A timeout is a local waiting limit, not cancellation. Inspect the persisted name
before retrying a submission. The helpers deliberately do not automatically
retry a state-changing request.

## 1. Discover, inspect, and fold a sequence

```python
tools = api("GET", "/tools").json()
tool = next(t for t in tools if t["name"] == "alphafold")
schema = api("GET", f"/tools/{tool['name']}/schema").json()
# Inspect schema and selected defaults before executing this illustrative job.
sequence = "MQIFVKTLTGKTITLEVEPSDTIENVKAKIQDKEGIPPDQQRLIFAGKQLEDGRTLSDYNIQKESTLHLVLRLRGG"
name = submit_checked(tool["name"], {"sequence": sequence}, "ubiquitin-fold")
print("[OK] Submitted", name)
```

Check in a later session, or use bounded polling for a short run:

```python
name = "ubiquitin-fold"  # use the stored name returned at submission
row = wait_job(name)
if row["JobStatus"] == "Complete":
    download_result(name, f"{name}.zip")
elif row["JobStatus"] in {"Stopped", "Failed"}:
    download_result(name, f"{name}.log", file_name="output.log")
else:
    print("[FAIL] Job was deleted; no result download attempted")
```

For AF2 multimers join actual chain sequences with `:`. For Boltz/Chai, inspect
the current task selector and schema: sequence is currently the default mode;
YAML/list/molecule modes take different fields. Do not submit literal `...` as a
sequence or substitute a filename into a sequence field.

## 2. Upload a structure

The official upload route redirects; `curl -L` follows it. No folder means the
reference is `target.pdb`; this example uses `inputs/target.pdb`.

```bash
curl --fail-with-body -L -X PUT \
  'https://app.tamarind.bio/api/upload/target.pdb?folder=inputs' \
  -H "x-api-key: $TAMARIND_API_KEY" \
  -H 'Content-Type: application/octet-stream' \
  --data-binary @target.pdb
```

Confirm `GET /files?folder=inputs`, then set the schema's file parameter to the
registered relative path. DiffDock's SMILES branch uses `proteinFile`,
`ligandFormat: "SMILES"`, and `ligandSmiles`; Vina uses `receptorFile` and lowercase
`ligandFormat: "smiles"`. Read the tool's full schema for search-box/default
settings rather than copying parameter names across tools.

## 3. Validate and submit a batch

This example uses the same `sequence` defined above twice to demonstrate request
shape. Real screens should use the intended independent candidate sequences.
Validate at most 1,000 rows per call, splitting further when request or normalized
response sizes require it. Submission also counts design fan-out toward 30,000.

```python
settings = [{"sequence": sequence}, {"sequence": sequence}]
job_names = ["candidate-1", "candidate-2"]
verdict = api("POST", "/validate-job", json={
    "type": "alphafold", "settings": settings, "jobNames": job_names,
}).json()
if "results" not in verdict:
    raise ValueError(verdict.get("error", "Batch validation request was refused"))
rows = verdict["results"]
if (len(rows) != len(settings) or not verdict.get("valid")
        or any(not r.get("valid") or r.get("unrecognized_settings") for r in rows)
        or [r["index"] for r in rows] != list(range(len(settings)))):
    raise ValueError(f"Fix batch validation: {verdict}")
payload = {
    "batchName": "binder-screen", "type": "alphafold", "jobNames": job_names,
    "settings": [r["normalized"] for r in rows],
}
# Add a confirmed organization projectTag if required by account policy.
Path("binder-screen.submission.json").write_text(json.dumps(payload), encoding="utf-8")
receipt = api("POST", "/submit-batch", json=payload).json()
batch_name = receipt.get("batchName", payload["batchName"])
print("[OK] Batch submitted", batch_name)
```

Later, `wait_job(batch_name, batch=True)` waits for aggregation, then
`download_result(batch_name, "binder-screen.zip")` handles archive preparation.
Use `list(iter_jobs(batch=batch_name))` to collect every child page. Stored child
names may differ from the proposed `jobNames`; use the returned rows.

## 4. Resume a campaign with batched status lookups

Persist exact names as JSON after collecting submission receipts. This is a
read-only lookup for up to 1,000 names per call, useful after a lost submission
response as well as during normal polling:

```python
names = json.loads(Path("pending_jobs.json").read_text(encoding="utf-8"))
completed, failed, pending, missing = [], [], [], []
for offset in range(0, len(names), 1000):
    page = api("POST", "/jobs/search", json={"jobNames": names[offset:offset + 1000]}).json()
    missing.extend(page["notFound"])
    for row in page["jobs"]:
        status = row["JobStatus"]
        destination = completed if status == "Complete" else failed if status in TERMINAL else pending
        destination.append(row["JobName"])
print({"complete": len(completed), "failed": len(failed),
       "pending": len(pending), "not_found": len(missing)})
```

Download only `completed` archives, and fetch logs for stopped/failed names after
reading details. Investigate `notFound` (owner, deployment, normalized name,
deletion) before deciding to retry. `/jobs/search` omits `Settings`, `Score`, and
aggregation errors; fetch details only for candidates that need inspection.

## 5. Chain design and evaluation

1. Fold or obtain the target/backbone and inspect its chain/residue numbering.
2. Validate a ProteinMPNN settings object with `pdbFile` set to an uploaded path
   or actual prior-job output, and `designedResidues` mapped to that structure.
3. Download the completed design results and read their generated FASTA/CSV
   sequences. Do not assume a fixed filename; use published output metadata and
   inspect the archive (or a file-list MCP helper if advertised).
4. Submit the sequences as validated folding settings, using the batch recipe.
5. Compare re-folded designs to intended backbone/interface geometry, confidence,
   clashes, and relevant developability criteria. Confidence alone is not binding.

For reusable pipelines read the current graph schema and use the separate
`/pipelines/validate`, `/pipelines/submit`, and `/pipelines/runs/{run_id}` routes.
Do not poll a pipeline run through `/jobs` or assume the same status vocabulary.

````
