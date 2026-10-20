---
name: lab-automation-benchling-integration
description: "Benchling Python SDK and REST API integration for registry entities, inventory, ELN entries, workflows, Benchling Apps, and Data Warehouse queries. Use when automating lab data with benchling-sdk or the v2 API."
relations: "bioinformatics-lamindb, lab-automation-adaptyv, lab-automation-ginkgo-cloud-lab, lab-automation-labarchive-integration, lab-automation-protocolsio-integration"
metadata:
  category: "lab-automation"
  display-name: "Benchling Integration"
  source-file: "lab-automation/lab-automation-benchling-integration.md"
  updated: "2026-10-20"
  color: "#BE123C"
  vibe: "Benchling Python SDK and REST API integration for registry entities, inventory, ELN entries, workflows, Benchling Apps, and Data Warehouse queries."
---

# Benchling Integration

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize lab-automation-benchling-integration --output /tmp/lab-automation-benchling-integration-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use this skill for Benchling registry entities, sequence imports, inventory, ELN entries,
workflow tasks, apps, event-driven integrations, and warehouse analytics.

**Reviewed 2026-09-30:** examples target the released **benchling-sdk 1.25.0** and its
stable **v2** API models. The [current authentication guide](https://docs.benchling.com/docs/authentication)
recommends V3 for new development, while the [V3 guide](https://docs.benchling.com/docs/v3-api-overview)
still describes endpoint-specific early access. Confirm your tenant's V3 availability and
stability before migrating; these v2 SDK examples must not be mechanically rewritten to V3.

SDK imports, model serialization, and request construction were checked locally against
1.25.0. Tenant-dependent examples are **illustrative**: no authenticated requests,
mutations, AWS deployment, or warehouse connection were run.

## Workflow

1. Identify the tenant, API version, identity, and permissions. Use OAuth app credentials
   for background integrations; use delegated authorization when acting as an individual
   user. See [authentication](#resource-d4d2984564811cc2).
2. Read the relevant schema and resolve actual folder, registry, status, and dropdown IDs.
   Preserve sequence alphabet/topology and sample units. A valid Python model does not
   establish biological correctness or satisfaction of a tenant's required fields.
3. Read a small filtered page before writing. Use typed SDK methods and check their
   actual parameter names; not all services share the same CRUD naming convention.
4. Construct and serialize a representative payload. For imports, retain external IDs
   and returned Benchling IDs so a retry can reconcile a partial run without duplicates.
5. Perform the requested operation and read back the result. Check terminal async status;
   completed polling can still mean `FAILED`.

## Setup and a read-only query

```bash
uv pip install "benchling-sdk==1.25.0"
```

```python
import os
from benchling_sdk.benchling import Benchling
from benchling_sdk.auth.client_credentials_oauth2 import ClientCredentialsOAuth2

tenant_url = os.environ["BENCHLING_TENANT_URL"].rstrip("/")
benchling = Benchling(
    url=tenant_url,
    auth_method=ClientCredentialsOAuth2(
        client_id=os.environ["BENCHLING_CLIENT_ID"],
        client_secret=os.environ["BENCHLING_CLIENT_SECRET"],
        token_url=f"{tenant_url}/oauth/token",
    ),
)
for page in benchling.dna_sequences.list(page_size=10, name_includes="plasmid"):
    for sequence in page:
        print(sequence.id, sequence.name)
    break  # deliberate first-page connectivity/permission check
```

A successful empty page is a valid connectivity result. It does not imply access to
all projects. There is no documented v2 `users/me` route or SDK `users.get_me()`.

## Important SDK conventions

- Import `fields` from `benchling_sdk.helpers.serialization_helpers`. Its input is
  `{"field_name": {"value": value}}`, including the inner `value` mapping.
- Use `dna_sequence_id` for DNA updates and `workflow_task_id` for workflow updates.
  Workflow task creation requires a `workflow_task_group_id`.
- Entry methods are `create_entry`, `get_entry_by_id`, `list_entries`, and `update_entry`.
- `list()` usually returns pages; iterate twice to reach the objects. `estimated_count`
  is a property that can raise `NotImplementedError`, not a method or guaranteed count.
- Moving a tube uses `ContainerUpdate(parent_storage_id=...)`. Material transfer is a
  separate operation; it changes contents and quantities.
- Register on creation with `registry_id` plus **either** `entity_registry_id` (a human
  registry identifier) **or** `naming_strategy`. Do not confuse those with the registry's ID.

## Common use cases

### Import FASTA sequences

Install Biopython separately (`uv pip install biopython`). This illustrative import
creates unregistered linear DNA; choose topology and resolve collisions before running.

```python
from Bio import SeqIO
from benchling_sdk.models import DnaSequenceCreate

for record in SeqIO.parse("sequences.fasta", "fasta"):
    payload = DnaSequenceCreate(
        name=record.id,
        bases=str(record.seq),
        is_circular=False,
        folder_id="lib_example",
    )
    created = benchling.dna_sequences.create(payload)
    print(record.id, created.id)  # persist this mapping for restart/reconciliation
```

### Audit inventory under a location

```python
for page in benchling.containers.list(ancestor_storage_id="box_example"):
    for container in page:
        print(container.id, container.name, container.barcode)
```

`ancestor_storage_id` includes descendants. For immediate children only, inspect the
returned parent storage or use the documented storage-contents service.

### Export sequences for one schema

```python
import csv

with open("sequences.csv", "w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=["id", "name", "bases", "length"])
    writer.writeheader()
    for page in benchling.dna_sequences.list(schema_id="ts_example"):
        for seq in page:
            writer.writerow({
                "id": seq.id, "name": seq.name,
                "bases": seq.bases, "length": len(seq.bases),
            })
```

## References

- [Core capabilities](#resource-3d90ddd5ca1f5ddc): scientific workflows and boundaries.
- [SDK reference](#resource-360d7d384c518463): validated constructors, updates, inventory,
  entries, workflow tasks, retries, and async handling.
- [REST reference](#resource-f31fd327ddc0c9b7): endpoint paths, payloads, filters,
  response envelopes, pagination, and rate limits.
- [Authentication](#resource-d4d2984564811cc2): app credentials, personal keys,
  delegated authorization, legacy OIDC, and HTTP clients.
- [EventBridge](#resource-c4787b5c22c825f4): supported event types, payloads, setup,
  and recovery; webhook differences.
- [Official SDK 1.25.0](https://benchling.com/sdk-docs/1.25.0/index.html)
- [Official REST reference](https://benchling.com/api/reference)


## Runtime notes

### Environment and dependencies

Requires Python 3.9+, benchling-sdk 1.25.0, network access, a Benchling tenant with API access, and API key or OAuth app credentials.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "openclaw": {
    "primaryEnv": "BENCHLING_API_KEY",
    "envVars": [
      {
        "name": "BENCHLING_TENANT_URL",
        "required": true,
        "description": "Benchling tenant base URL."
      },
      {
        "name": "BENCHLING_API_KEY",
        "required": false,
        "description": "API key auth (alternative to OAuth)."
      },
      {
        "name": "BENCHLING_CLIENT_ID",
        "required": false,
        "description": "OAuth app client id."
      },
      {
        "name": "BENCHLING_CLIENT_SECRET",
        "required": false,
        "description": "OAuth app client secret."
      },
      {
        "name": "BENCHLING_PROD_TENANT_URL",
        "required": false,
        "description": "Production tenant URL (multi-env setups)."
      },
      {
        "name": "BENCHLING_PROD_API_KEY",
        "required": false,
        "description": "Production API key (multi-env setups)."
      },
      {
        "name": "BENCHLING_STAGING_TENANT_URL",
        "required": false,
        "description": "Staging tenant URL (multi-env setups)."
      },
      {
        "name": "BENCHLING_STAGING_API_KEY",
        "required": false,
        "description": "Staging API key (multi-env setups)."
      }
    ]
  }
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/api_endpoints.md`](#resource-f31fd327ddc0c9b7)
- [`references/authentication.md`](#resource-d4d2984564811cc2)
- [`references/core_capabilities.md`](#resource-3d90ddd5ca1f5ddc)
- [`references/eventbridge.md`](#resource-c4787b5c22c825f4)
- [`references/sdk_reference.md`](#resource-360d7d384c518463)

<a id="resource-f31fd327ddc0c9b7"></a>

### `references/api_endpoints.md`

<!-- embedded-resource: {"path":"references/api_endpoints.md","encoding":"utf-8","bytes":13946,"sha256":"3e36448c905777440689a54cc8667fe58fd40553deb39e5466af90d214a73d20"} -->
````markdown
# Benchling REST API Reference

Reviewed 2026-09-30 against the [official reference](https://benchling.com/api/reference),
platform guides, and generated **benchling-api-client 2.0.434**, resolved alongside SDK **1.25.0**.
The public reference is a JavaScript application; the published Python client supplied
the endpoint/parameter/model definitions for this audit. Check your tenant's interactive
reference before executing writes, especially on a validated/restricted release.
No authenticated endpoint calls were made. Payloads below are illustrative.

## Version and authentication

This reference covers `https://{tenant}.benchling.com/api/v2`. V3 also exists;
consult its [availability/stability guide](https://docs.benchling.com/docs/v3-api-overview)
and tenant documentation rather than replacing `/v2` with `/v3` in these paths.

Use HTTPS and either Basic auth (API key as username, empty password) or OAuth Bearer
auth. JSON writes use `Content-Type: application/json`. Token exchanges are form encoded
at `/oauth/token`; the SDK's legacy `/api/v2/token` path still works. See
[authentication](authentication.md) for identity, expiry, and token acquisition.

## Responses, pagination, and filters

Single-resource endpoints generally return a resource object; `GET /entries/{id}` is an
exception with an `entry` wrapper. Creation usually returns HTTP 201 and the created
resource. List responses use a **resource-specific collection key**, never a universal `results` key:

```json
{
  "dnaSequences": [{"id": "seq_example", "name": "Construct 001", "bases": "ATCG"}],
  "nextToken": "opaque-token"
}
```

Most paginated lists accept `pageSize` (default 50, maximum 100) and `nextToken`. Preserve
filters when requesting the next page; stop on an empty token. Some lists differ:
`GET /registries` returns `registries` without the standard pagination arguments.
`GET /events` has additional polling semantics described below.

Filters are endpoint-specific. On DNA sequences, `name` matches the full name;
`nameIncludes` supports substring search. `modifiedAt` and `createdAt` are string filters;
consult the tenant reference for their comparison syntax rather than assuming every
timestamp filter is inclusive. Use `archiveReason` for archival filtering according to
the endpoint definition; `archived=false` is not a supported replacement.

### Collection and resource routes

All paths in this table are relative to `/api/v2`. A `GET` collection returns the named
collection; `POST` creates one resource with the type's create model. A resource `GET`
returns one object (with the entry wrapper noted above) and `PATCH` applies its update model.

| Collection | Collection methods | Collection key | Resource path and methods |
|---|---|---|---|
| `/dna-sequences` | GET, POST | `dnaSequences` | `/dna-sequences/{dnaSequenceId}` GET, PATCH |
| `/rna-sequences` | GET, POST | `rnaSequences` | `/rna-sequences/{rnaSequenceId}` GET, PATCH |
| `/aa-sequences` | GET, POST | `aaSequences` | `/aa-sequences/{aaSequenceId}` GET, PATCH |
| `/custom-entities` | GET, POST | `customEntities` | `/custom-entities/{customEntityId}` GET, PATCH |
| `/mixtures` | GET, POST | `mixtures` | `/mixtures/{mixtureId}` GET, PATCH |
| `/containers` | GET, POST | `containers` | `/containers/{containerId}` GET, PATCH |
| `/boxes` | GET, POST | `boxes` | `/boxes/{boxId}` GET, PATCH |
| `/locations` | GET, POST | `locations` | `/locations/{locationId}` GET, PATCH |
| `/plates` | GET, POST | `plates` | `/plates/{plateId}` GET, PATCH |
| `/entries` | GET, POST | `entries` | `/entries/{entryId}` GET, PATCH |
| `/workflow-tasks` | GET, POST | `workflowTasks` | `/workflow-tasks/{workflowTaskId}` GET, PATCH |
| `/folders` | GET, POST | `folders` | `/folders/{folderId}` GET |
| `/projects` | GET | `projects` | `/projects/{projectId}` GET |
| `/users` | GET | `users` | `/users/{userId}` GET |
| `/teams` | GET | `teams` | `/teams/{teamId}` GET |
| `/registries` | GET | `registries` | `/registries/{registryId}` GET |

This is a task-oriented subset, not a claim that these are each service's only methods.
There is no documented `/users/me` endpoint; test auth against an accessible resource.

### Schema routes

Use `GET` on each collection or append `/{schemaId}` for one schema:

| Collection | Collection key |
|---|---|
| `/entity-schemas` | `entitySchemas` |
| `/entry-schemas` | `entrySchemas` |
| `/container-schemas` | `containerSchemas` |
| `/box-schemas` | `boxSchemas` |
| `/location-schemas` | `locationSchemas` |
| `/plate-schemas` | `plateSchemas` |
| `/workflow-task-schemas` | `workflowTaskSchemas` |

There is no generic stable-v2 `/schemas?entityType=...` route. The SDK exposes these as
`benchling.schemas.list_entity_schemas()`, `get_entity_schema_by_id(id)`, and analogous
resource-specific methods. Schema definitions determine field names, value types,
required values, units, and valid workflow statuses.

## Entity create/update/archive

A registered DNA sequence create body for `POST /dna-sequences`:

```json
{
  "name": "Construct 001",
  "bases": "ATCGATCG",
  "isCircular": true,
  "folderId": "lib_example",
  "schemaId": "ts_example",
  "registryId": "src_example",
  "namingStrategy": "NEW_IDS",
  "fields": {"gene_name": {"value": "GFP"}}
}
```

Omit registration arguments to create an unregistered entity. To assign a human registry
identifier explicitly, supply `entityRegistryId` **instead of** `namingStrategy`, together
with `registryId`. These are different concepts, not interchangeable IDs.

`POST /rna-sequences` uses `bases` (RNA alphabet) and `isCircular`.
`POST /aa-sequences` uses `aminoAcids`. `POST /custom-entities` uses `name`, `schemaId`,
`folderId`, and applicable fields. Do not coerce numeric fields to strings globally.
A partial update uses the same field-value envelope, for example:

```json
{"fields": {"passage_number": {"value": 16}}}
```

Sequence filters include `folderId`, `schemaId`, `name`, `nameIncludes`, `modifiedAt`,
`createdAt`, `registryId`, and `archiveReason`; `schemaId` is an optional custom-entity
filter rather than a requirement to list all accessible entities.

Archival endpoints are `POST /dna-sequences:archive`, `/rna-sequences:archive`,
`/aa-sequences:archive`, `/custom-entities:archive`, and `/mixtures:archive`.
Use the appropriate array key (`dnaSequenceIds`, `rnaSequenceIds`, `aaSequenceIds`,
`customEntityIds`, or `mixtureIds`) and an allowed reason:

```json
{"dnaSequenceIds": ["seq_example"], "reason": "Retired"}
```

Allowed `EntityArchiveReason` values in this release include `Made in error`, `Retired`,
`Expended`, `Shipped`, `Contaminated`, `Expired`, `Missing`, and `Other`. Free-form
reasons such as `Cleanup` are not the enum. Read the archival response rather than
assuming deletion; archival preserves records and can affect related data.

For mixture creation, each ingredient uses a separate amount and unit:

```json
{
  "name": "Example formulation",
  "schemaId": "ts_mixture",
  "folderId": "lib_example",
  "ingredients": [{
    "componentEntityId": "bfi_component",
    "amount": "100",
    "units": "mg",
    "catalogIdentifier": null,
    "componentLotContainerId": null,
    "componentLotEntityId": null,
    "componentLotText": null,
    "notes": null
  }]
}
```

## Inventory payloads and actions

For container/box/plate creation, `schemaId` is required. Location creation requires
`name` and `schemaId`. Depending on storage type, add `parentStorageId`, `barcode`,
`name`, or schema `fields`. Query containers and boxes by `ancestorStorageId` and
`barcodes` (comma-separated); `parentStorageId` and singular `barcode` are not the list
filters shown in this SDK. Ancestor filters include nested descendants.

Move a container physically with `PATCH /containers/{containerId}`:

```json
{"parentStorageId": "loc_destination"}
```

Check out with `POST /containers:check-out`:

```json
{"containerIds": ["con_example"], "assigneeId": "usr_example", "comment": "At bench"}
```

Check in with `POST /containers:check-in`:

```json
{"containerIds": ["con_example"], "comments": "Returned"}
```

These operations return HTTP 200 with an empty JSON object `{}` on success. There is no `locationId` parameter
for check-in. Notice the hyphen in each route and different `comment`/`comments` keys.

**Material transfer** has two distinct operations:

- `POST /containers/{destinationContainerId}:transfer`: `ContainerTransfer` body,
  including `destinationContents` plus the applicable source/quantity fields; HTTP 200 with `{}`
  on success.
- `POST /transfers`: a `transfers` array of `MultipleContainersTransfer` objects;
  returns HTTP 202 with a `taskId` for async processing. Limit: 5000 transfers per request.

Illustrative batch body:

```json
{
  "transfers": [{
    "sourceContainerId": "con_source",
    "destinationContainerId": "con_destination",
    "transferQuantity": {"value": 5.0, "units": "uL"}
  }]
}
```

Neither `/containers:transfer` nor `/containers:bulk-transfer` is the corresponding
stable-v2 route. Never use material transfer to represent moving a tube to a box.

Plate creation `wells` is a mapping of positions to well properties, not an array of
`{"position": "A1", "entityId": ...}`. Create/read the plate first, resolve its well
container IDs, then load biological contents through transfer APIs. Storage schema and
well positions must match the actual plate configuration.

## Entries, workflow tasks, folders

`POST /entries` requires `name` and `folderId`; `entryTemplateId`, `initialTables`,
`schemaId`, and `fields` support appropriate template/schema workflows. `PATCH /entries/{id}`
updates supported metadata and schema fields; it is not a general rich-text editor.
`GET /entries` supports `projectId`, `schemaId`, `modifiedAt`, and other documented
filters, but does not expose `folderId` in the stable SDK's list method.
`GET /entry-templates` and `/entry-templates/{entryTemplateId}` discover templates.
There is no general `entry_links` service to attach arbitrary objects to an entry.

`POST /workflow-tasks` requires a task group:

```json
{"workflowTaskGroupId": "wtg_example", "assigneeId": "usr_example"}
```

`GET /workflow-tasks` accepts comma-separated `workflowTaskGroupIds`, `statusIds`, and
`assigneeIds`, plus `schemaId` and pagination. `PATCH /workflow-tasks/{workflowTaskId}`
can set `statusId`, `assigneeId`, `scheduledOn`, and `fields`. Status IDs come from the
workflow task schema; there is no `workflowId` create/list field here.

`POST /folders` takes `name` and `parentFolderId`; the parent determines the project.
Do not add a `projectId` to `FolderCreate`. Folder listing does accept `projectId` and
`parentFolderId` filters.

## Async jobs and events

`GET /tasks/{taskId}` polls an asynchronous server job; it is not the workflow-task
CRUD endpoint. Responses contain `status` (`RUNNING`, `SUCCEEDED`, `FAILED`) and
operation-specific `response`, `errors`, or `message` when applicable. Timeout on the
client does not cancel the job. Keep the task ID and check its final outcome.

`GET /events` returns `events` with `nextToken`. Filters include `createdAt.gte`,
`startingAfter` (event ID), `eventTypes` (comma-separated), `poll`, and `pageSize`.
The SDK spelling is `created_atgte`. Events are sorted by processing order, not by
`createdAt`; never terminate recovery early merely because a timestamp is out of order.
See [event recovery](eventbridge.md) for retention and deduplication.

## Field values

The `fields` mapping is keyed by actual schema field names, with a `value` member:

```json
{
  "passage_number": {"value": 15},
  "comment": {"value": "QC passed"},
  "linked_entities": {"value": ["seq_example"]},
  "selection": {"value": ["sfso_example"]}
}
```

Use schema-defined scalar/list multiplicity. Dropdown values are option IDs, not
human option labels. Numeric fields accept numeric values; date/datetime formats depend
on the field definition. `null` is distinct from omission and may clear a value.
See [schema field types](https://docs.benchling.com/docs/schemas).

## Errors and limits

Failures normally use an `error` object with `message`, `type`, and sometimes
`userMessage`. Do not assume exception-class names like `RateLimitError` appear in JSON.
Check HTTP status before reading success data: 400 invalid request, 401 authentication,
403 permission, 404 missing/inaccessible resource, 429 throttling, and 5xx server errors.
A successful check-in or single-container transfer returns an empty JSON object.

The [V2 limits guide](https://docs.benchling.com/docs/rate-limiting) currently lists
60 requests/30 seconds across user keys per tenant, 300/30 seconds per app, and
1000/30 seconds across apps per tenant. There are separate dynamic throughput limits.
The response headers are `x-rate-limit-limit`, `x-rate-limit-remaining`, and
`x-rate-limit-reset`; **reset is seconds remaining, not an epoch timestamp**.

Use bounded exponential backoff with jitter for 429/transient server failures and honor
server retry guidance when present. Do not invent a JSON `retryAfter` field or recurse
without an attempt limit. Reconcile ambiguous write failures before repeating creates.

## Direct pagination example

This illustrative read-only example uses `httpx`, checks status, and preserves filters:

```python
import os
import httpx

with httpx.Client(
    base_url=os.environ["BENCHLING_TENANT_URL"].rstrip("/") + "/api/v2/",
    auth=(os.environ["BENCHLING_API_KEY"], ""),
    timeout=30.0,
) as client:
    params = {"pageSize": 100, "schemaId": "ts_example"}
    while True:
        response = client.get("dna-sequences", params=params)
        response.raise_for_status()
        data = response.json()
        for sequence in data["dnaSequences"]:
            print(sequence["id"], sequence["name"])
        next_token = data.get("nextToken")
        if not next_token:
            break
        params["nextToken"] = next_token
```

````

<a id="resource-d4d2984564811cc2"></a>

### `references/authentication.md`

<!-- embedded-resource: {"path":"references/authentication.md","encoding":"utf-8","bytes":6425,"sha256":"3cadedf79a54997708f838e0342463b2e53457d80cd566e1b8d83fa875c9ed5b"} -->
````markdown
# Benchling Authentication

Reviewed 2026-09-30. See the [official authentication guide](https://docs.benchling.com/docs/authentication)
and [app setup guide](https://docs.benchling.com/docs/getting-started-benchling-apps).
Examples target SDK 1.25.0; tenant authentication was not exercised.

## Choose the identity

| Method | Identity and use |
|---|---|
| OAuth client credentials | App identity for scheduled syncs and background integrations |
| Delegated OAuth authorization code | Individual user's permissions and audit attribution |
| Personal API key | Key owner's identity; temporary scripts/testing |
| External OIDC bearer token | Legacy integration configured with Benchling Support |

Do not describe client credentials as acting on behalf of the person using your app.
Grant the app explicit access to the required projects, teams, or organizations.
API access requires permission to both the operation and the relevant data.

## OAuth app credentials

```python
import os
from benchling_sdk.benchling import Benchling
from benchling_sdk.auth.client_credentials_oauth2 import ClientCredentialsOAuth2

tenant_url = os.environ["BENCHLING_TENANT_URL"].rstrip("/")
benchling = Benchling(
    url=tenant_url,
    auth_method=ClientCredentialsOAuth2(
        client_id=os.environ["BENCHLING_CLIENT_ID"],
        client_secret=os.environ["BENCHLING_CLIENT_SECRET"],
        token_url=f"{tenant_url}/oauth/token",
    ),
)
```

The released SDK accepts a **fully qualified** `token_url`. Its default
`/api/v2/token` remains supported; `/oauth/token` avoids tying token acquisition to V2.
It requests/replaces access tokens automatically. This grant does not return a refresh
token. Respect the returned `expires_in` (current documentation: 900 seconds).

Illustrative direct exchange; avoid recording tokens or verbose authorization headers:

```bash
curl --fail-with-body --request POST \
  "${BENCHLING_TENANT_URL%/}/oauth/token" \
  --header 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=client_credentials' \
  --data-urlencode "client_id=${BENCHLING_CLIENT_ID}" \
  --data-urlencode "client_secret=${BENCHLING_CLIENT_SECRET}"
```

Production token exchanges should run inside the application or secrets-aware tooling
rather than placing credentials in shell history/process arguments. Store access tokens
in memory or a protected store, and send them in `Authorization: Bearer <access_token>`.

## Personal API keys

```python
from benchling_sdk.auth.api_key_auth import ApiKeyAuth

benchling = Benchling(
    url=os.environ["BENCHLING_TENANT_URL"],
    auth_method=ApiKeyAuth(os.environ["BENCHLING_API_KEY"]),
)
```

HTTP Basic authentication uses the API key as username and an empty password.
Generate/rotate keys in Profile Settings. Keys created after **2026-08-07** expire
30 days after creation; earlier keys are documented as non-expiring. Plan rotation
from the key's actual creation/expiration state instead of assuming a 90-day lifetime.

## Delegated authorization and legacy OIDC

Delegated auth uses `GET /oauth/authorize` with `client_id`, an allowed `redirect_uri`,
`response_type=code`, and a session-bound random `state`. Verify returned state. Exchange
the code via `POST /oauth/token` with `grant_type=authorization_code`, client credentials,
`redirect_uri`, and `code`. Keep each user's tokens isolated.

Refresh using the same token endpoint with `grant_type=refresh_token`, client credentials,
and the stored refresh token. Refresh tokens rotate on use: persist the replacement
atomically. Current docs specify 15-minute access tokens and 30-day refresh tokens.
SDK 1.25.0 does not implement this authorization/refresh flow; manage it in the app layer.
Check tenant availability, app format, and redirect configuration in the official guide.

OIDC remains supported but is legacy. It uses an external IdP-issued ID token and
requires Benchling Support configuration and a matching existing user. There is no
`benchling_sdk.auth.oidc_auth.OidcAuth` in this release. A manually managed token can
be passed as Bearer auth, but token acquisition/renewal remains the integration's job.
Prefer delegated auth for new user-facing integrations.

## Read-only connectivity check

```python
# An empty first page is valid; it still establishes a successful authorized request.
first_page = next(iter(benchling.projects.list(page_size=1)))
print("[OK] Project list request succeeded")
```

There is no documented v2 `/users/me` route or SDK `users.get_me()` method. Check access
to the intended resource, not an invented current-user endpoint. A 401 indicates an
authentication problem; 403 usually requires a permissions review. Do not print secrets,
headers, or full response bodies while troubleshooting.

## HTTP clients and multiple environments

The Benchling constructor parameter is `httpx_client`, not `http_client`:

```python
import httpx
from benchling_sdk.benchling import Benchling
from benchling_sdk.auth.api_key_auth import ApiKeyAuth

with httpx.Client(timeout=30.0) as http_client:
    client = Benchling(
        url=os.environ["BENCHLING_TENANT_URL"],
        auth_method=ApiKeyAuth(os.environ["BENCHLING_API_KEY"]),
        httpx_client=http_client,
    )
    page = next(iter(client.projects.list(page_size=1)))
```

Keep certificate verification enabled; configure the organization's trusted CA when
required. `ClientCredentialsOAuth2` has its own `httpx_client` parameter for token
requests if custom TLS/proxy/transport settings must cover that exchange as well.

Use separate clients and named credentials for production and staging
(`BENCHLING_PROD_TENANT_URL`/`BENCHLING_PROD_API_KEY` and
`BENCHLING_STAGING_TENANT_URL`/`BENCHLING_STAGING_API_KEY`). Read only the needed
variables. Never send credentials to an arbitrary URL supplied in data or an event;
resolve objects through the configured tenant client. Warehouse logins are separate
from these HTTP authentication methods.

## Verification sources

- [Authentication](https://docs.benchling.com/docs/authentication): identity, expiration,
  delegated flow, legacy OIDC, token path.
- [Apps](https://docs.benchling.com/docs/getting-started-benchling-apps): app setup and access.
- [SDK 1.25.0](https://benchling.com/sdk-docs/1.25.0/index.html): constructor and auth signatures.
- [Warehouse connection](https://docs.benchling.com/docs/getting-started): separate SQL credentials.

````

<a id="resource-3d90ddd5ca1f5ddc"></a>

### `references/core_capabilities.md`

<!-- embedded-resource: {"path":"references/core_capabilities.md","encoding":"utf-8","bytes":5073,"sha256":"f1e886764a21a46f6d22fce0b13efc8728f56a97303e8126151d87ab2be432f3"} -->
````markdown
# Core Capabilities

Reviewed against Benchling's current platform documentation and SDK 1.25.0 on
2026-09-30. Executable patterns are centralized in [SDK reference](sdk_reference.md);
all tenant-specific writes are illustrative and require actual schemas and permissions.

## 1. Authentication and setup

Use OAuth app credentials for scheduled jobs and integration services. Actions are
attributed to the app, not an end user. Use delegated authorization for user attribution.
Personal API keys remain available for temporary use. See [authentication](authentication.md)
for current expiration rules, token paths, and legacy OIDC boundaries.

Start with a small list query for an accessible project/resource. An empty authorized
response is valid; do not use nonexistent `users.get_me()` as a connectivity check.

## 2. Registry and entity management

Manage DNA, RNA, AA sequences, custom entities, and mixtures using their typed SDK
services. Read the relevant entity schema through `benchling.schemas` first.

For create-and-register, supply a registry ID plus either a human entity registry ID or
a naming strategy. Preserve the distinction between an API entity ID, a human registry
identifier, and a registry ID. Required fields and naming rules are tenant-specific.

For sequence imports, preserve the original record identifier and evidence of alphabet,
length, topology, translation frame, and any transformations. A successfully registered
construct does not establish the correctness of the sequence or biological annotation.
Use returned IDs to reconcile interrupted imports and avoid accidental duplication.

## 3. Inventory

Containers hold biological contents; locations, boxes, and plates organize storage.
Schema IDs are required for creation of these inventory types. A physical container move
updates `parent_storage_id`; material transfer changes contents/amounts and is performed
through transfer APIs. Check-in/out tracks custody and does not substitute for either.

Resolve storage position/well IDs from actual records. Check quantity units and source
availability before transfers. Do not represent tracked volume or content concentration
by writing a similarly named custom text field. Read back quantities and contents after
an operation, and preserve sample provenance through splits, pooling, and aliquoting.

## 4. Notebook and documentation

Use `entries.create_entry`, `get_entry_by_id`, `list_entries`, and `update_entry`.
Entry creation supports templates and initial tables; metadata updates are not general
rich-text editing. Inspect the supported entry/template models before promising an
arbitrary notebook modification. There is no general `entry_links` service in 1.25.0.

Relationships should use the applicable schema field, table, result, or template
mechanism. Keep experiment provenance linked to the underlying entity and result IDs.

## 5. Workflows and automation

Workflow tasks belong to workflow task groups. Create with `workflow_task_group_id`,
filter with `workflow_task_group_ids` and `status_ids`, and update with
`workflow_task_id`. Resolve statuses from the workflow schema rather than assuming
literal strings such as `pending` or `complete` are IDs.

Workflow tasks (`/workflow-tasks`) are distinct from async processing jobs (`/tasks/{id}`).
Polling returns at completion even if the job failed. Retain a job's ID after timeouts,
inspect its status, and reconcile results before resubmitting a mutation.

## 6. Events and integrations

Benchling recommends webhooks for new apps; AWS EventBridge remains useful for existing
AWS integrations. Payloads, subscription mechanisms, event names, and permissions differ.
Do not substitute generic DNA-created/updated names for documented EventBridge event
names. See [EventBridge](eventbridge.md) for examples using `v2.entity.registered`,
`v2.entry.created`, `v2.entry.updated.fields`, and `v2.workflowTask.updated.status`.

Deduplicate by Benchling event ID, allow out-of-order delivery, and re-fetch authoritative
state. Recover historical EventBridge events within their retention window; recovery is
not a complete backup or an alternative to a reconciliation query.

## 7. Warehouse and analytics

The [warehouse](https://docs.benchling.com/docs/getting-started) is read-only PostgreSQL
with separately issued credentials. It is not a REST endpoint, and API OAuth tokens do
not authenticate database connections. Use the exact host, database, user, TLS settings,
and permissions provided for your tenant; do not invent table names from REST paths.

For scientific exports, record query text, extraction time, schema version, relevant
entity IDs, units, and inclusion/exclusion of archived records. Warehouse replication is
not real-time, so use API reads for immediate post-write validation. Consult the
[warehouse tables](https://docs.benchling.com/docs/wh-registry) for joins and archived/raw
views, and [limits](https://docs.benchling.com/docs/rate-limiting) for connection and
transaction guidance. Keep transactions short and avoid high-frequency polling.

````

<a id="resource-c4787b5c22c825f4"></a>

### `references/eventbridge.md`

<!-- embedded-resource: {"path":"references/eventbridge.md","encoding":"utf-8","bytes":10098,"sha256":"6cf423ddd027f90909b336d178b1c35db4f79fdda9b373d0b827cfd7fd8c4e6e"} -->
````markdown
# Benchling Events via AWS EventBridge

Integrations that react to supported Benchling changes, including entity registration and
workflow updates. Reviewed 2026-09-30. Payloads and AWS deployment snippets are illustrative;
no tenant subscription or deployment was tested. Event names below were checked against
the current EventBridge reference and SDK 1.25.0 event models.

**Official docs:**
- [Getting Started with Events](https://docs.benchling.com/docs/events-getting-started)
- [Events Reference (payloads and event types)](https://docs.benchling.com/docs/events-reference)
- [Events FAQs](https://docs.benchling.com/docs/events-faqs)
- [List Events API](https://benchling.com/api/reference#/Events/listEvents)

**Delivery methods:** Benchling supports **Webhooks** (recommended for new apps) and **AWS EventBridge** (customer-owned event bus). EventBridge payloads are **hydrated** (full v2 API objects in `detail`); webhooks use thinner payloads. See the getting-started guide for trade-offs.

---

## Setup checklist

1. **Tenant admin** enables Developer Platform access and opens [Event Subscriptions](https://your-tenant.benchling.com/event-subscriptions) (Feature settings → Developer Console → Events).
2. Create a subscription with:
   - AWS account ID and region
   - Event bus name (e.g. `benchling-integrations`)
   - Event types to receive (see [Events Reference](https://docs.benchling.com/docs/events-reference))
3. **Immediately** associate the partner event source with a new EventBridge bus in AWS (within ~12 days or the source expires).
4. Create EventBridge rules with `detail-type` / `detail` filters and targets (Lambda, SQS, SNS, CloudWatch Logs).
5. Grant invoke permissions (`AWS::Lambda::Permission`, queue policies, etc.).
6. Validate with a CloudWatch Logs rule on the bus `source`, then trigger a test action in Benchling.

Subscription statuses: `Pending` (needs bus association), `Active`, `Expired` (resubscribe in Benchling).

---

## EventBridge event envelope

All EventBridge deliveries share this top-level shape. The resource body lives under `detail` under a key that varies by event (for example `entry`, `assayRun`, `request`).

```json
{
  "version": "0",
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "detail-type": "v2.request.created",
  "source": "aws.partner/benchling.com/your-tenant/your-subscription-name",
  "account": "123456789012",
  "time": "2026-09-29T14:30:00.000000+00:00",
  "region": "us-west-2",
  "resources": [],
  "detail": {
    "id": "evt_abc123",
    "eventType": "v2.request.created",
    "createdAt": "2026-09-29T14:30:00.000000+00:00",
    "deprecated": false,
    "excludedProperties": [],
    "schema": {
      "id": "ts_abc123",
      "name": "Validated Request"
    },
    "request": {
      "id": "req_example",
      "name": "Sequencing request",
      "apiURL": "https://your-tenant.benchling.com/api/v2/requests/req_example"
    }
  }
}
```

**Naming:** `detail-type` and `detail.eventType` follow `<version>.<resource>.<action>` (for example `v2.request.created`, `v2.workflowTask.updated.status`).

**Do not treat payloads as authoritative.** Events may arrive late or out of order. Re-fetch objects with the SDK/API when you need current state.

**Truncated events:** Benchling documents a 256 KB EventBridge payload threshold.
Inspect `detail.excludedProperties`. Re-fetch by ID through the configured tenant SDK;
do not send credentials to an arbitrary `apiURL` from an event.

---

## Minimal EventBridge rule (CloudFormation)

Route `v2.request.created` events for a specific request schema to a Lambda:

```yaml
AWSTemplateFormatVersion: "2010-09-09"
Transform: AWS::Serverless-2016-10-31
Description: Benchling request.created → Lambda

Parameters:
  BenchlingEventBusName:
    Type: String
    Description: Partner event bus name from Benchling subscription

Resources:
  RequestCreatedRule:
    Type: AWS::Events::Rule
    Properties:
      Name: benchling-request-created
      EventBusName: !Ref BenchlingEventBusName
      State: ENABLED
      EventPattern:
        detail-type:
          - v2.request.created
        detail:
          schema:
            name:
              - Validated Request
      Targets:
        - Id: HandleRequestCreated
          Arn: !GetAtt HandleEventLambda.Arn

  HandleEventLambda:
    Type: AWS::Serverless::Function
    Properties:
      Handler: app.handler
      Runtime: python3.12
      CodeUri: src/
      Timeout: 30

  AllowEventBridgeInvoke:
    Type: AWS::Lambda::Permission
    Properties:
      Action: lambda:InvokeFunction
      FunctionName: !Ref HandleEventLambda
      Principal: events.amazonaws.com
      SourceArn: !GetAtt RequestCreatedRule.Arn
```

**Other filter examples** (from Benchling docs):

```json
{
  "detail-type": ["v2.assayRun.updated.fields"],
  "detail": {
    "updates": ["fields.my_field"]
  }
}
```

```json
{
  "detail-type": ["v2.entity.registered"],
  "detail": {
    "entity": {
      "schema": {
        "id": ["ts_MySchemaId"]
      }
    }
  }
}
```

---

## Lambda handler skeleton (Python)

```python
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Optional: re-fetch via SDK when payload may be stale or truncated
# import os
# from benchling_sdk.benchling import Benchling
# from benchling_sdk.auth.api_key_auth import ApiKeyAuth
#
# benchling = Benchling(
#     url=os.environ["BENCHLING_TENANT_URL"],
#     auth_method=ApiKeyAuth(os.environ["BENCHLING_API_KEY"]),
# )


def handler(event, context):
    """Process a single Benchling EventBridge delivery."""
    detail_type = event.get("detail-type")
    detail = event.get("detail") or {}

    logger.info(
        "benchling_event",
        extra={
            "detail_type": detail_type,
            "event_id": detail.get("id"),
            "benchling_event_type": detail.get("eventType"),
        },
    )

    if detail.get("deprecated"):
        logger.warning("deprecated_event_type: %s", detail_type)

    if detail.get("excludedProperties"):
        logger.warning(
            "truncated_payload excluded=%s", detail.get("excludedProperties")
        )

    if detail_type == "v2.request.created":
        request = detail.get("request") or {}
        request_id = request.get("id")
        if not request_id:
            raise ValueError("missing request.id in event detail")
        # Prefer API lookup for authoritative data:
        # current = benchling.requests.get_by_id(request_id)
        return {"status": "observed", "request_id": request_id}

    if detail_type == "v2.workflowTask.updated.status":
        task = detail.get("workflowTask") or {}
        return {"status": "ok", "task_id": task.get("id")}

    logger.info("no_handler_for_detail_type: %s", detail_type)
    return {"status": "ignored", "detail_type": detail_type}
```

This skeleton only validates/routes a payload. Add persistent deduplication keyed by
`detail.id` before side effects: delivery is at least once and can be out of order. Mark
an event complete only after processing succeeds. Configure retries and a dead-letter
queue; do not rely on a Lambda return value to acknowledge a business operation.

For serverless timeouts, `benchling.tasks.wait_for_task` defaults to 600 seconds. Use a
shorter explicit deadline or enqueue work; a server-side job continues after polling times out.

---

## Validation steps

1. **Subscription active:** In Benchling, subscription status is `Active` (not `Pending` or `Expired`).
2. **Partner source associated:** In AWS EventBridge → Partner event sources, source is associated with your bus.
3. **Log all events:** Add a catch-all rule targeting a CloudWatch log group, filtering on your bus `source` (shown in Benchling subscription UI).
4. **Trigger a test event:** Create or update an object matching your rule filter (for example register a DNA sequence).
5. **Inspect logs:** Confirm `detail-type`, `detail.id`, and resource IDs match expectations.
6. **Re-fetch check:** Call the SDK/API for the resource ID and confirm it matches your integration logic.

---

## Recovering missed events

Benchling does **not** replay EventBridge deliveries. After an outage:

1. Get the affected time window from Benchling support.
2. List historical events with the [List Events API](https://benchling.com/api/reference#/Events/listEvents) (retained ~2 weeks).
3. Re-route recovered events through your own infrastructure.

SDK 1.25.0 example (`created_atgte` is the actual parameter spelling):

```python
events = benchling.events.list(
    created_atgte="2026-09-29T00:00:00+00:00",
    event_types="v2.request.created",
)

for page in events:
    for evt in page:
        print(evt.event_type, evt.id)
```

Events are ordered by processing order, not `createdAt`. Persist `starting_after`
checkpoints only after successful processing and deduplicate overlapping recovery
windows. Historical API results are event objects, not AWS envelopes; if feeding the
handler above, explicitly adapt them to its `detail` and `detail-type` structure.

---

## EventBridge vs Webhooks

| | EventBridge | Webhooks |
|---|-------------|----------|
| Setup | Benchling console + AWS bus/rules | Benchling App configuration |
| Payload | Hydrated v2 API objects | Thin IDs + metadata |
| Filtering | EventBridge `EventPattern` | App code |
| Permissions | Not permissioned at delivery | Inherited from app |

For new Benchling Apps, Benchling recommends **webhooks** unless you already standardize on EventBridge in AWS. See [Getting Started with Webhooks](https://docs.benchling.com/docs/getting-started-with-webhooks).

Do not assume event names are interchangeable between delivery mechanisms. Stable
EventBridge uses `v2.entry.updated.fields`, not a generic `v2.entry.updated`; the current
EventBridge reference does not list `v2.dnaSequence.created` or `v2.dnaSequence.updated`.
For entity registration use `v2.entity.registered` and its `entity` payload. For webhooks,
verify the signature and app-specific payload against the separate
[webhook reference](https://benchling.com/webhooks/reference).

````

<a id="resource-360d7d384c518463"></a>

### `references/sdk_reference.md`

<!-- embedded-resource: {"path":"references/sdk_reference.md","encoding":"utf-8","bytes":12366,"sha256":"32bef847f715376d97e47fe2938402c6b2c9f7d4d626ee1d9dae6f206b1da56e"} -->
````markdown
# Benchling Python SDK Reference

Targets **1.25.0**, the stable release verified on 2026-09-30. Python requirement:
`>=3.9,<4`. Install with `uv pip install "benchling-sdk==1.25.0"`.
Examples assume an initialized `benchling` client from [authentication](authentication.md).
All IDs and schema fields are placeholders. Model serialization and request construction
were tested offline; server behavior remains illustrative until checked in your tenant.

Source of truth: [versioned SDK reference](https://benchling.com/sdk-docs/1.25.0/index.html)
and the released `benchling-sdk` / `benchling-api-client` Python packages. The
[interaction guide](https://docs.benchling.com/docs/common-sdk-interactions-and-examples)
explains the patterns; use installed signatures when guide snippets differ.

## Schemas and fields

```python
from benchling_sdk.helpers.serialization_helpers import fields

custom_fields = fields({
    "concentration": {"value": 100.0},
    "notes": {"value": "QC passed"},
})
schema = benchling.schemas.get_entity_schema_by_id("ts_example")
```

Use actual field names, numeric types, units, multiplicity, and dropdown **option IDs**
from the schema. `fields()` is a serializer, not schema validation. A field named
`concentration` may be a custom number; it is not the inventory contents concentration.
Omitting a field preserves it on a partial update; `{"value": None}` explicitly clears it
when allowed. Do not confuse `fields` with the free-text `custom_fields` property.

## Registry entities

### DNA: create, register, read, update, archive

```python
from benchling_sdk.models import (
    DnaSequenceCreate, DnaSequenceUpdate, EntityArchiveReason, NamingStrategy,
)
from benchling_sdk.helpers.serialization_helpers import fields

payload = DnaSequenceCreate(
    name="Construct-001",
    bases="ATCGATCG",
    is_circular=True,
    folder_id="lib_example",
    schema_id="ts_example",
    registry_id="src_example",
    naming_strategy=NamingStrategy.NEW_IDS,
    fields=fields({"gene_name": {"value": "GFP"}}),
)
sequence = benchling.dna_sequences.create(payload)
print(sequence.id, sequence.entity_registry_id)
sequence = benchling.dna_sequences.get_by_id(sequence.id)
updated = benchling.dna_sequences.update(
    dna_sequence_id=sequence.id,
    dna_sequence=DnaSequenceUpdate(
        fields=fields({"gene_name": {"value": "mCherry"}}),
    ),
)
```

For an unregistered entity omit `registry_id` and the naming arguments. For an explicit
human registry ID, replace `naming_strategy` with `entity_registry_id="CONSTRUCT001"`.
These are mutually exclusive. Required schema fields are enforced during registration.
`sequence.id` is the API ID; `sequence.entity_registry_id` is the human registry ID.

Archival is a separate requested operation, with an iterable of IDs and an enum:

```python
benchling.dna_sequences.archive(
    dna_sequence_ids=["seq_example"],
    reason=EntityArchiveReason.RETIRED,
)
```

### RNA, proteins, and custom entities

```python
from benchling_sdk.models import (
    RnaSequenceCreate, RnaSequenceUpdate, AaSequenceCreate,
    CustomEntityCreate, CustomEntityUpdate,
)

rna = benchling.rna_sequences.create(RnaSequenceCreate(
    name="gRNA-001", bases="AUCGAUCG", is_circular=False,
    folder_id="lib_example",
))
benchling.rna_sequences.update(
    rna_sequence_id=rna.id,
    rna_sequence=RnaSequenceUpdate(name="gRNA-001-validated"),
)
protein = benchling.aa_sequences.create(AaSequenceCreate(
    name="Peptide-001", amino_acids="MSKGEELFTGVVPIL",
    folder_id="lib_example",
))
cell_line = benchling.custom_entities.create(CustomEntityCreate(
    name="HEK293T-Clone5", schema_id="ts_cellline", folder_id="lib_example",
    fields=fields({"passage_number": {"value": 15}}),
))
benchling.custom_entities.update(
    entity_id=cell_line.id,
    entity=CustomEntityUpdate(fields=fields({"passage_number": {"value": 16}})),
)
```

### Mixtures

`IngredientWriteParams` uses separate amount and units, with explicit nullable provenance
fields. There is no `IngredientCreate` in this release.

```python
from benchling_sdk.models import MixtureCreate, IngredientWriteParams, IngredientMeasurementUnits

ingredient = IngredientWriteParams(
    component_entity_id="bfi_component",
    amount="100", units=IngredientMeasurementUnits.MG,
    catalog_identifier=None, component_lot_container_id=None,
    component_lot_entity_id=None, component_lot_text=None, notes=None,
)
mixture = benchling.mixtures.create(MixtureCreate(
    name="Example formulation", schema_id="ts_mixture", folder_id="lib_example",
    ingredients=[ingredient],
))
```

Resolve ingredient identity/lot and measurement dimensions before transfer or formulation;
serialization does not establish material balance or concentration correctness.

## Inventory

### Storage and physical movement

```python
from benchling_sdk.models import ContainerCreate, ContainerUpdate, BoxCreate, LocationCreate

location = benchling.locations.create(LocationCreate(
    name="Freezer A - Shelf 2", schema_id="locsch_example",
    parent_storage_id="loc_freezer",
))
box = benchling.boxes.create(BoxCreate(
    name="Box 01", schema_id="boxsch_example", parent_storage_id=location.id,
))
container = benchling.containers.create(ContainerCreate(
    name="Sample 001", schema_id="consch_example", parent_storage_id=box.id,
))
moved = benchling.containers.update(
    container_id=container.id,
    container=ContainerUpdate(parent_storage_id="loc_destination"),
)
for page in benchling.containers.list(ancestor_storage_id=box.id):
    for item in page:
        print(item.id, item.name)
```

When placing a container into a box, resolve the supported box position identifier from
the box contents/reference; don't guess coordinates or assume every box has free space.

### Check out and in

```python
from benchling_sdk.models import ContainersCheckout, ContainersCheckin

benchling.containers.checkout(ContainersCheckout(
    assignee_id="usr_example", container_ids=["con_example"], comment="At bench",
))
benchling.containers.checkin(ContainersCheckin(
    container_ids=["con_example"], comments="Returned",
))
```

Check-in does not take a `location_id`. Change physical storage separately if needed.

### Plates and material transfer

```python
from benchling_sdk.models import PlateCreate

plate = benchling.plates.create(PlateCreate(
    name="PCR plate", schema_id="pltsch_example", barcode="PLATE001",
))
```

`PlateCreate.wells`, when used, is a `PlateCreateWells` mapping of positions to well
creation properties (for example barcodes), not a list of `WellCreate` entity assignments.
Read back well/container IDs, then transfer contents with the container service.

```python
from benchling_sdk.models import MultipleContainersTransfer, ContainerQuantity, ContainerQuantityUnits

transfer_task = benchling.containers.transfer_into_containers([
    MultipleContainersTransfer(
        source_container_id="con_source",
        destination_container_id="con_destination",
        transfer_quantity=ContainerQuantity(units=ContainerQuantityUnits.UL, value=5.0),
    ),
])
completion = transfer_task.wait_for_completion(max_wait_seconds=60)
if not completion.success:
    raise RuntimeError("Benchling material transfer failed; inspect completion.errors")
```

This calls `POST /api/v2/transfers` and returns a `TaskHelper`. Check `completion.success` and
`completion.errors` before consuming `completion.response`. Single-destination transfer uses
`transfer_into_container(destination_container_id, ContainerTransfer(...))`, with
`destination_contents`; it is a different payload. Neither method moves a tube to a box.

## Notebook

```python
from benchling_sdk.models import EntryCreate, EntryUpdate

entry = benchling.entries.create_entry(EntryCreate(
    name="Cloning experiment", folder_id="lib_example",
))
entry = benchling.entries.get_entry_by_id(entry.id)
updated_entry = benchling.entries.update_entry(
    entry_id=entry.id, entry=EntryUpdate(name="Cloning experiment - reviewed"),
)
for page in benchling.entries.list_entries(project_id="src_project", page_size=10):
    for item in page:
        print(item.id, item.name)
    break
```

Use `entry_template_id` and `initial_tables` for supported template-based creation.
`EntryUpdate` updates metadata/schema fields; it is not arbitrary rich-text editing.
There is no `benchling.entry_links` service in 1.25.0. Use supported schema link fields
or template/table mechanisms for the intended relationship. Discover actual template
requirements with `entries.get_entry_template_by_id` and `entries.list_entry_templates`.

## Workflow tasks versus async tasks

```python
from benchling_sdk.models import WorkflowTaskCreate, WorkflowTaskUpdate

task = benchling.workflow_tasks.create(WorkflowTaskCreate(
    workflow_task_group_id="wtg_example", assignee_id="usr_example",
))
updated_task = benchling.workflow_tasks.update(
    workflow_task_id=task.id,
    workflow_task=WorkflowTaskUpdate(status_id="wts_complete"),
)
for page in benchling.workflow_tasks.list(
    workflow_task_group_ids=["wtg_example"], status_ids=["wts_pending"],
):
    for item in page:
        print(item.id)
```

Resolve status IDs from the workflow task schema. There is no `workflow_id` filter or
`name`/`schema_id` constructor field on `WorkflowTaskCreate` in this SDK. The task group
provides workflow context. Validate scientific completion before changing a status.

Async server jobs are a separate service and endpoint:

```python
from benchling_sdk.models import AsyncTaskStatus
from benchling_sdk.errors import WaitForTaskExpiredError

try:
    finished = benchling.tasks.wait_for_task(
        task_id="task_example", interval_wait_seconds=2, max_wait_seconds=60,
    )
    if finished.status != AsyncTaskStatus.SUCCEEDED:
        raise RuntimeError(f"Benchling job ended with {finished.status}")
except WaitForTaskExpiredError:
    # The server job can continue after the local timeout. Save its ID for later polling.
    print("[FAIL] Polling deadline reached; inspect task_example before resubmission")
```

The default polling deadline is 600 seconds. `wait_for_task` returns on terminal failure
as well as success; do not treat return alone as a successful operation.

## Pagination, errors, and retries

```python
sequences = benchling.dna_sequences.list(schema_id="ts_example", page_size=50)
try:
    total = sequences.estimated_count
except NotImplementedError:
    total = None
for page in sequences:
    for seq in page:
        print(seq.id, seq.name)
```

The iterator is consumable once; create another for another pass. Count access may fetch
a page and counts are approximate. `returning` can omit model attributes; do not access
an unrequested property as if it were a complete resource.

```python
from benchling_sdk.errors import BenchlingError

try:
    sequence = benchling.dna_sequences.get_by_id("seq_example")
except BenchlingError as error:
    print(f"[FAIL] Benchling HTTP status {error.status_code}")
    raise
```

`BenchlingError` covers HTTP failures; transport and parsing errors can still surface
separately. Avoid logging request headers or sensitive response bodies.

```python
from benchling_sdk.helpers.retry_helpers import RetryStrategy

retry_strategy = RetryStrategy(max_tries=3, backoff_factor=1.0)
```

Pass this to `Benchling(..., retry_strategy=retry_strategy)`. Default `max_tries=5`
counts total attempts; default retry codes are 429, 502, 503, and 504. Set
`retry_strategy=None` to disable. Retrying a write after an ambiguous failure requires
reconciliation; do not assume every create is idempotent.

## Direct requests and model compatibility

For a documented endpoint not wrapped by a service, use its exact path and response
shape. `api.get_response` returns a `Response` whose `parsed` value is a dictionary:

```python
response = benchling.api.get_response(url="/api/v2/projects?pageSize=1")
projects = response.parsed["projects"]
```

`get_modeled(url, target_type)` and `post_modeled(url, target_type, body=...)` use
SDK deserializable models. Use the endpoint's actual response model; a list envelope is not a single resource. Unknown enums/polymorphic responses are preserved where
supported, but new values still need application handling; successful deserialization
does not mean the integration understands their scientific meaning.

````
