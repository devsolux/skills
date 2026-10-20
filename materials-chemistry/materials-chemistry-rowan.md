---
name: materials-chemistry-rowan
description: "Rowan is a cloud-native molecular modeling and medicinal-chemistry workflow platform with a Python API. Use for pKa and macropKa prediction, conformer and tautomer ensembles, docking and analogue docking, protein-ligand cofolding, MSA generation, molecular dynamics, permeability, descriptor workflows, and related small-molecule or protein modeling tasks. Ideal for programmatic batch screening, multi-step chemistry pipelines, and workflows that would otherwise require maintaining local HPC/GPU infrastructure."
relations: "cheminformatics-diffdock, cheminformatics-rdkit, materials-chemistry-molecular-dynamics, materials-chemistry-pycalphad, materials-chemistry-pymatgen, protein-design-tamarind"
metadata:
  category: "materials-chemistry"
  display-name: "Rowan: Cloud-Native Molecular-Modeling and Drug-Design Workflows"
  source-file: "materials-chemistry/materials-chemistry-rowan.md"
  updated: "2026-10-20"
  color: "#6D28D9"
  vibe: "Rowan is a cloud-native molecular modeling and medicinal-chemistry workflow platform with a Python API."
---

# Rowan: Cloud-Native Molecular-Modeling and Drug-Design Workflows

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize materials-chemistry-rowan --output /tmp/materials-chemistry-rowan-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Rowan is a cloud-native workflow platform for molecular simulation, medicinal chemistry, and structure-based design. Its Python API exposes a unified interface for small-molecule modeling, property prediction, docking, molecular dynamics, and AI structure workflows.

Use Rowan when you want to run medicinal-chemistry or molecular-design workflows programmatically without maintaining local HPC infrastructure, GPU provisioning, or a collection of separate modeling tools. The service manages hosted compute and results; available workflows depend on the account.

## When to use Rowan

**Rowan is a good fit for:**

- Quantum chemistry, semiempirical methods, or neural network potentials
- Batch property prediction (pKa, descriptors, permeability, solubility)
- Conformer and tautomer ensemble generation
- Docking workflows (single-ligand, analogue series, pose refinement)
- Protein-ligand cofolding and MSA generation
- Multi-step chemistry pipelines (e.g., tautomer search → docking → pose analysis)
- Batch medicinal-chemistry campaigns where you need consistent, scalable infrastructure

**Rowan is not the right fit for:**
- Simple molecular I/O (use RDKit directly)
- Methods or element/charge regimes outside the selected engine's documented support

## Quick start

```bash
uv pip install "rowan-python==3.2.0"
```

```python
import rowan
# Reads ROWAN_API_KEY from the environment.

# Descriptors require a 3D Molecule, not a bare SMILES string.
mol = rowan.Molecule.from_smiles("CC(=O)Oc1ccccc1C(=O)O")
wf = rowan.submit_descriptors_workflow(mol, name="aspirin")
result = wf.result()

print(result.descriptors["MW"])       # exact/monoisotopic mass
print(result.descriptors["SLogP"])
print(result.descriptors["TopoPSA"])  # topological PSA
```

This submits a hosted calculation and consumes credits. Examples target
[`rowan-python` 3.2.0](https://pypi.org/project/rowan-python/3.2.0/), reviewed
2026-09-30 against the released SDK and [official reference](https://docs.rowansci.com/api/python/v3/).
Local schema/serialization smoke tests used `stjames` 0.0.279. Hosted examples
are illustrative: no authenticated workflows were run for this refresh. Lock
both package versions for a reproducible campaign.

## Installation

```bash
uv pip install "rowan-python==3.2.0"
# Lock dependencies in your own environment; do not install the unrelated "rowan" package.
```

## Authentication and account access

### Authentication

Set an API key via environment variable (recommended):

```bash
export ROWAN_API_KEY="your_api_key_here"
```

Or set directly in Python:

```python
import rowan
rowan.api_key = "your_api_key_here"
```

Verify authentication:

```python
import rowan
user = rowan.whoami()  # Returns user info if authenticated
print(f"User: {user.email}")
print(f"Credits available: {user.credits_available_string()}")
print(user.enabled_workflows)  # Account-specific backend workflow slugs
```

## Molecule input formats

Use SMILES for topology-based methods and real 3D structures for geometry-based
methods. SMARTS is a substructure-query language, not a general workflow molecule
input; convert InChI with a chemistry toolkit before passing a supported input.
Record stereochemistry, charge, protonation state, and the original identifier.
Canonicalization alone does not resolve these scientific choices.

### SMILES strings versus molecule objects

- pKa: `starling` and `chemprop_nevolianis2025` require a SMILES string;
  `gxtb_wagen2026` (default) and `aimnet2_wagen2024` require coordinates.
- Conformer search: SMILES works with OpenConf (default) or ETKDG; CREST/MCMM
  require a 3D molecule.
- Membrane permeability: `gnn-mtl` requires SMILES; `pypermm` requires a 3D molecule.
- ADMET, LogP, macropKa, and solubility are SMILES-based; pose-analysis MD needs
  ligand SMILES **and a protein complex containing its bound pose**.
- Descriptors, tautomers, docking, analogue docking, BDE, NMR, and Fukui need a
  `rowan.Molecule`, `stjames.Molecule`, or RDKit molecule with a conformer.
  `Chem.MolFromSmiles()` alone has no coordinates. Generate them explicitly with
  `rowan.Molecule.from_smiles()` or import an existing geometry. For analogue
  docking, preserve the reference pose in the receptor's coordinate frame.

**Tip:** Use RDKit to validate SMILES before submission:

```python
from rdkit import Chem
smiles = "CCO"
mol = Chem.MolFromSmiles(smiles)
if mol is None:
    raise ValueError(f"Invalid SMILES: {smiles}")
```

## Core usage pattern

Most Rowan tasks follow the same three-step pattern:

1. **Submit** a workflow
2. **Wait** for completion (with optional streaming)
3. **Retrieve** typed results with convenience properties

```python
import rowan

# 1. Submit — named functions build and validate workflow-specific payloads
workflow = rowan.submit_descriptors_workflow(
    rowan.Molecule.from_smiles("CC(=O)Oc1ccccc1C(=O)O"),
    name="aspirin descriptors",
)

# 2. & 3. Wait and retrieve
result = workflow.result()  # Blocks until done (default: wait=True, poll_interval=5)
print(result.data)              # Raw dict
print(result.descriptors["MW"]) # exact mass; no result.molecular_weight property
```

For long-running workflows, use streaming:

```python
for partial in workflow.stream_result(poll_interval=5):
    print(f"Complete: {partial.complete}")  # bool, not a percentage
    print(partial.data)
```

### result() vs. stream_result()

| Pattern | Use when |
|---|---|
| `result()` | The process can block for completion |
| `stream_result()` | Polling snapshots are useful while the job runs |

`stream_result()` polls; it is not a server-pushed event stream. Partial typed
properties may be unavailable, so inspect `.data` until `.complete` is true.
`result(wait=False)` can return partial data or raise `WorkflowError` if no data
exists yet. `done()` includes failed and stopped runs, not only successes.

## Working with results

Rowan's API includes **typed workflow result objects** with convenience properties.

### Using typed properties and .data

Results have two access patterns:

1. **Convenience properties** (recommended first): `result.descriptors`, `result.best_pose`, `result.scores`. Result classes differ: conformer search uses `get_energies()` and `get_conformers()` methods.
2. **Raw fallback**: `result.data` — raw dictionary from the API

Example:

```python
result = rowan.submit_descriptors_workflow(
    rowan.Molecule.from_smiles("CCO"),
    name="ethanol",
).result()

# Convenience property (returns all descriptors):
print(result.descriptors["MW"])       # exact/monoisotopic mass
print(result.descriptors["SLogP"])
print(result.descriptors["TopoPSA"])  # usual topological PSA

# Raw data fallback:
print(result.data["descriptors"])
```

**Note:** `DescriptorsResult` does **not** have a `molecular_weight` property.
`MW` is exact/monoisotopic mass, not average molecular weight. `TPSA` is a 3D
charged-surface descriptor; use `TopoPSA` for the usual topological polar
surface area used in drug-likeness rules.

### Cache invalidation

Some result properties are lazily loaded (e.g., conformer geometries, protein structures). To refresh:

```python
result.clear_cache()
new_structures = result.get_conformers()  # Refetched for ConformerSearchResult
```

## Projects, folders, and organization

For nontrivial campaigns, use projects and folders to keep work organized.

### Projects

Rowan 3.2.0 has an unresolved `Folder.created_at` type annotation; initialize
the model once as below before folder operations (see troubleshooting).

```python
import rowan
from datetime import datetime
rowan.Folder.model_rebuild(_types_namespace={"datetime": datetime})

# Create a project
project = rowan.create_project(name="CDK2 lead optimization")
rowan.project_uuid = project.uuid
folder = rowan.create_folder(name="descriptors", parent_uuid=project.root_folder_uuid)

# Pass the destination folder explicitly on submissions
wf = rowan.submit_descriptors_workflow(
    rowan.Molecule.from_smiles("CCO"), name="test compound", folder=folder
)

# parent_uuid is a folder UUID, not a project UUID.
project = rowan.retrieve_project(project.uuid)
workflows = rowan.list_workflows(parent_uuid=project.root_folder_uuid, page=0, size=50)
# This lists only workflows directly in the root folder. List folder.uuid for the above job.
```

### Folders

Illustrative: `protein`, `pocket`, and the 3D `ligand` must be prepared first.
Run the `Folder.model_rebuild` initialization above first. `get_folder()` creates
missing path segments; `create_folder()` creates one folder.

```python
# Create a hierarchical folder structure
folder = rowan.get_folder("docking/batch_1/screening")

wf = rowan.submit_docking_workflow(
    protein=protein, pocket=pocket, initial_molecule=ligand,
    folder=folder,
    name="compound_001",
)

# List workflows in a folder
results = rowan.list_workflows(parent_uuid=folder.uuid, page=0, size=50)
```

List helpers return one page. Increment the zero-based `page` until an empty
page; `size` is page size, not a promise to return every match. Folder listing
is not recursive: walk child folders separately when inventorying a campaign.

## Workflow decision trees

### pKa vs. MacropKa

**Use microscopic pKa when:**

- You need the pKa of a single ionizable group
- You're interested in acid–base transitions and protonation thermodynamics
- The molecule has one or two ionizable sites
- A specific microscopic transition is the scientific question

**Use macropKa when:**

- You need pH-dependent behavior across a physiologically relevant range (e.g., 0–14)
- You want aggregated charge and protonation-state populations across pH
- The molecule has multiple ionizable groups with coupled protonation
- You need downstream properties like aqueous solubility at different pH

**Example decision:**

```text
Phenol (pKa ~10): Use microscopic pKa
Amine (pKa ~9–10): Use microscopic pKa
Multi-ionizable drug (N, O, acidic group): Use macropKa
ADME assessment across GI pH: Use macropKa
```

### Conformer search vs. tautomer search

**Use conformer search when:**

- A single tautomeric form is known
- You need a diverse 3D ensemble for docking, MD, or SAR analysis
- Rotatable bonds dominate the chemical space

**Use tautomer search when:**

- Tautomeric equilibrium is uncertain (e.g., heterocycles, keto–enol systems)
- You need same-formula proton-shift isomers; enumerate charge/protonation states separately
- Downstream calculations (docking, pKa) depend on tautomeric form

**Combined workflow:**

```python
# Step 1: Find best tautomer
taut_wf = rowan.submit_tautomer_search_workflow(
    initial_molecule=rowan.Molecule.from_smiles("O=c1cccc[nH]1"),
    name="2-pyridone tautomers",
)
best_taut = taut_wf.result().best_tautomer  # Molecule or None, not SMILES
if best_taut is None:
    raise RuntimeError("No weighted tautomer structure was returned")

# Step 2: Generate conformers from best tautomer
conf_wf = rowan.submit_conformer_search_workflow(
    initial_molecule=best_taut,
    name="2-pyridone conformers",
)
```

### Docking vs. analogue docking vs. cofolding

| Workflow | Use When | Input | Output |
|----------|----------|-------|--------|
| Docking | Single ligand, known pocket | Protein + 3D ligand + pocket coords | Poses and scoring records |
| Analogue docking | Related compounds sharing a scaffold | Protein + SMILES list + bound reference pose | Poses and scores keyed by SMILES |
| Protein-ligand cofolding | Sequence + ligand, no crystal structure | Protein sequence + SMILES | ML-predicted bound complex |

## Protein utilities

### Upload proteins

Illustrative API calls below require an authenticated account and the named local file; they have not been re-run against the service for this documentation correction. Verify each PDB accession against its target before building a docking campaign: [1M17 is EGFR bound to erlotinib](https://www.rcsb.org/structure/1M17).

```python
# From local PDB file
protein = rowan.upload_protein(
    name="egfr_kinase_domain",
    file_path="egfr_kinase.pdb",
)

# From PDB database
protein_from_pdb = rowan.create_protein_from_pdb_id(
    name="EGFR (1M17)",
    code="1M17",
)

# Retrieve previously uploaded protein
protein = rowan.retrieve_protein("protein-uuid")

# List the first page of proteins
my_proteins = rowan.list_proteins(page=0, size=20)
```

### Protein preparation guidance

- **File format**: `upload_protein` selects mmCIF for `.cif`/`.mmcif`, PDB otherwise.
- **Preparation**: Upload/import stores a structure; it does not establish docking readiness.
  Inspect chain selection, alternate locations, missing atoms/residues, protonation,
  waters, metals, cofactors, and retained ligands for the chosen workflow.
- **Multi-chain structures**: Select the intended chains explicitly when appropriate.
- **Preparation workflow**: `submit_protein_preparation_workflow` exposes pH, missing-atom
  completion, and non-polymer retention; inspect those settings before using its defaults.
- **Pocket**: Derive coordinates from the prepared receptor or its bound ligand. Arbitrary
  example coordinates are not transferable between structures. Validate docking by
  redocking a known ligand and inspecting geometry; scores are not measured binding free energies.

## Workflow catalog

Nine common workflow categories — descriptors, microscopic pKa, MacropKa, conformer
search, tautomer search, docking, analogue docking, MSA generation, and protein-ligand
cofolding — each with submission code and result shapes, plus a directory of
workflow functions (core modeling, structure-based design, advanced computational
chemistry, reaction chemistry, advanced properties, binding free energy, and sequence and
structural biology) are in
[references/workflow_catalog.md](#resource-468e86604e310b85).

## Batch submission, webhooks, and asynchronous work

Batch submit/poll/retrieve, the non-blocking fire-and-check pattern, webhook setup,
secret creation and rotation, signature verification (with a FastAPI
handler), and the limits of the published payload contract are in
[references/batch_and_webhooks.md](#resource-d776f4e691c3eb5a).

## Access, pricing, and credits

Account access, dated published credit rates, and campaign budget guidance are in
[references/access_and_pricing.md](#resource-b74303c914d8d871).

## Worked example and troubleshooting

A full lead-optimization campaign — project setup, tautomers, pKa across an analogue
series, result collection, and a docking follow-up — is in
[references/end_to_end_example.md](#resource-a6a8de95fbda5896).

Common errors with their fixes, and debugging tips, are in
[references/troubleshooting.md](#resource-659ba13304b073f0).

## Recommended usage patterns

- **Prefer Rowan-native workflows** over low-level assembly when they exist
- **Use projects and folders** for any nontrivial campaign (>5 workflows)
- **Use `result()` to block until complete** (default: `wait=True, poll_interval=5`)
- **Use typed result properties first**, fall back to `.data` for unmapped fields
- **Use batch submission** for compound libraries or analogue series
- **Chain workflows** for multi-step chemistry campaigns:
  - `pKa → macropKa → permeability` (ADME assessment)
  - `tautomer search → docking → pose-analysis MD` (pose refinement)
  - `MSA generation → protein-ligand cofolding` (AI structure prediction)
- **Use webhooks** for long-running campaigns (>50 workflows) or asynchronous pipelines
- **Use streaming** for interactive feedback on large conformer/docking searches

## Summary

Use Rowan when your workflow requires cloud execution for molecular-design tasks, especially when you want one unified API and consistent result handling across small-molecule modeling, proteins, docking, ADME prediction, and ML structure generation.

Rowan is a molecular-design workflow platform, not just a remote chemistry engine. It handles infrastructure scaling, result persistence, and multi-step pipeline orchestration so you can focus on science.

## Runtime notes

### Environment and dependencies

Python 3.12+ with rowan-python and its RDKit/stjames dependencies. Requires network access and ROWAN_API_KEY for hosted workflows.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "trigger-keywords": "pKa prediction, molecular docking, conformer search, chemistry workflow, drug discovery, SMILES, protein structure, batch molecular modeling, cloud chemistry",
  "openclaw": {
    "primaryEnv": "ROWAN_API_KEY",
    "envVars": [
      {
        "name": "ROWAN_API_KEY",
        "required": true,
        "description": "Rowan computational chemistry API key."
      }
    ]
  },
  "package-version": "rowan-python 3.2.0"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/access_and_pricing.md`](#resource-b74303c914d8d871)
- [`references/batch_and_webhooks.md`](#resource-d776f4e691c3eb5a)
- [`references/end_to_end_example.md`](#resource-a6a8de95fbda5896)
- [`references/troubleshooting.md`](#resource-659ba13304b073f0)
- [`references/workflow_catalog.md`](#resource-468e86604e310b85)

<a id="resource-b74303c914d8d871"></a>

### `references/access_and_pricing.md`

<!-- embedded-resource: {"path":"references/access_and_pricing.md","encoding":"utf-8","bytes":1595,"sha256":"17509f5c4f9de6830297ac6d7a58e1f6eaa0eee5cf55e3c21f8db7f4bed720a3"} -->
````markdown
# Access, Pricing, and Credits

Reviewed 2026-09-30 against [Rowan's official pricing page](https://rowansci.com/pricing).
These are dated published terms, not a live account quote.

- All users can create API keys. Free access covers core workflows; it does not
  include every function exported by the Python package.
- The public FAQ lists 500 signup credits and 20 credits per week for the general
  free tier. Academic/team allowances differ; inspect the account's plan.
- Listed compute rates are 1 credit/minute for CPU, 3 for GPU, and 7 for H100/H200.
- The page lists purchased credits at US$0.04 each, expiring up to one year after purchase.
- Advanced access includes macropKa, MSA, membrane permeability, protein/pose MD,
  and batch docking; FEP is listed under enterprise/group offerings.

Check the current account rather than inferring entitlement from the importable SDK:

```python
import rowan
user = rowan.whoami()
print(user.credits_available_string())
print(user.enabled_workflows)
# These are backend slugs; for example protein MD is molecular_dynamics.
```

There is no validated per-workflow runtime/cost table in this skill. Molecular
size, conformer counts, model/hardware, settings, and downstream calculations
change usage. Use a representative pilot and inspect its charged credits, then
budget the full campaign. Submission `max_credits` is a per-workflow ceiling;
set it explicitly where appropriate, but do not mistake it for a campaign-wide
limit or a guarantee the job can finish within that amount. Confirm account
limits and current terms before scaling up.

````

<a id="resource-d776f4e691c3eb5a"></a>

### `references/batch_and_webhooks.md`

<!-- embedded-resource: {"path":"references/batch_and_webhooks.md","encoding":"utf-8","bytes":8804,"sha256":"23db22ce9b76acd18b1fae33137f42ad9f8a85729ea3f5d2ac608cc37a82bd4e"} -->
````markdown
# Batch Submission, Webhooks, and Asynchronous Workflows

Targets `rowan-python` 3.2.0. Hosted calls below are illustrative; this refresh
verified SDK contracts and local signature checks without submitting paid work.
See the [workflow reference](https://docs.rowansci.com/api/python/v3/api/workflow/)
and [webhook reference](https://docs.rowansci.com/api/python/v3/api/webhooks/).

## Submit and reconnect to a batch

Prefer named submit functions: they construct and validate each workflow's input
model. Generic `submit_workflow` and `batch_submit_workflow` still exist; they
require the exact workflow schema and are not universally broken. An HTTP 422
is a request-validation failure, not evidence that these functions are disabled.

```python
import json
from pathlib import Path
import rowan

# Work around the Folder annotation defect in SDK 3.2.0.
from datetime import datetime
rowan.Folder.model_rebuild(_types_namespace={"datetime": datetime})

# ROWAN_API_KEY is read from the environment. Use the intended active project.
folder = rowan.get_folder("screening/descriptors")
compounds = {"ethanol": "CCO", "acetic_acid": "CC(=O)O", "phenol": "c1ccccc1O"}
# Durable progress: a retry loads existing identifiers instead of re-submitting them.
manifest = Path("submitted_workflows.json")
submitted = json.loads(manifest.read_text()) if manifest.exists() else {}
for name, smiles in compounds.items():
    if name in submitted:
        continue
    wf = rowan.submit_descriptors_workflow(
        rowan.Molecule.from_smiles(smiles), name=name, folder=folder, max_credits=10,
    )
    submitted[name] = {"uuid": wf.uuid, "smiles": smiles}
    # Save after each acknowledged submission; do not wait until the entire loop finishes.
    manifest.write_text(json.dumps(submitted, indent=2))
```

The example's per-job ceiling is an illustrative budget choice, not a runtime
estimate. Persist the full settings and environment lockfile in a real campaign.
A lost response or crash between acceptance and recording still leaves an
ambiguous submission: reconcile the folder before retrying. The SDK does not
provide an idempotency key in these submission signatures.

```python
# Run later, after loading the same manifest.
uuids = [record["uuid"] for record in submitted.values()]
counts = rowan.batch_poll_status(uuids)
print(counts)  # Aggregate lower-case status counts, not a UUID-to-status mapping.
# Do not infer individual success from an invented count-key schema.
# Check each saved UUID below; returned count keys are server-defined.
```

Inspect individual workflows to collect results and distinguish failures:

```python
results = []
for name, record in submitted.items():
    wf = rowan.retrieve_workflow(record["uuid"])
    if not wf.done():
        print(name, wf.get_status())
        continue
    try:
        result = wf.result(wait=False)
    except rowan.WorkflowError as exc:
        # done() also includes FAILED and STOPPED.
        print(name, str(exc))
        continue
    results.append({"name": name, "uuid": wf.uuid, "data": result.data})
```

## Webhook secrets and submission

Secret management returns a string, or `None` from `get_webhook_secret()` when
unset. Perform provisioning separately from a web server's import/startup path:

```python
secret = rowan.get_webhook_secret()
if secret is None:
    secret = rowan.create_webhook_secret()  # Idempotent if one already exists.
# Store securely for the receiver; never print or commit this secret.
# Explicit rotation invalidates the old secret:
# secret = rowan.rotate_webhook_secret()
```

Named submit functions expose `webhook_url`:

```python
wf = rowan.submit_descriptors_workflow(
    rowan.Molecule.from_smiles("CCO"),
    name="ethanol callback",
    webhook_url="https://example.org/rowan_callback",  # Replace with your receiver.
    max_credits=10,
)
```

The SDK's signature header format is:

```text
X-Rowan-Signature: t=<unix_timestamp>,sha256=<hex_digest>
```

The HMAC-SHA256 message is `timestamp + b"." + raw_body`, not the JSON body
alone. `verify_webhook_secret(raw_body, signature_header, secret,
max_age_seconds=300)` checks the digest and timestamp freshness. Verify the
original bytes before parsing; re-encoding JSON changes the signature input.
The current helper can raise `ValueError` for a non-integer timestamp, so a
receiver must treat that as invalid authentication.

## Minimal receiver (FastAPI)

Requires `fastapi` and an ASGI server in the receiver's own environment.
`ROWAN_WEBHOOK_SECRET` here is receiver configuration populated during the
provisioning step; it is not an SDK-discovered environment variable.

```python
import os
import json
from fastapi import FastAPI, Request, HTTPException
import rowan

app = FastAPI()
webhook_secret = os.environ["ROWAN_WEBHOOK_SECRET"]
if not webhook_secret:
    raise RuntimeError("Missing webhook receiver secret")

@app.post("/rowan_callback")
async def handle_rowan_webhook(request: Request):
    body = await request.body()
    signature = request.headers.get("X-Rowan-Signature", "")
    try:
        valid = rowan.verify_webhook_secret(body, signature, webhook_secret)
    except (ValueError, OverflowError):
        valid = False
    if not valid:
        raise HTTPException(status_code=401, detail="Invalid webhook signature")
    try:
        payload = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        raise HTTPException(status_code=400, detail="Invalid JSON")
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Expected JSON object")
    # Demonstration receiver only: add durable event storage or queueing here.
    # Reconcile your saved workflow UUIDs through retrieve_workflow().result().
    return {"status": "received"}
```

The official public webhook reference specifies signing but does not publish a
complete event schema or retry schedule. Do not assume fields such as
`workflow_uuid`, `status`, or an embedded `data` result based on a fabricated
sample. Establish the actual event schema in an integration test, then validate
it and deduplicate events. Persist before acknowledging in production, return
promptly, and retrieve authoritative workflow results using your saved UUIDs.

## SDK transport and pagination contracts

These are verified against the released SDK source, not an authenticated server
probe. The default base is `https://api.rowansci.com`, with `X-API-Key`
authentication and no guessed `/v1` prefix. Prefer SDK calls over hand-built requests.

| Operation | Transport and response |
|---|---|
| Named workflow submission | `POST /workflow`; JSON includes `workflow_type`, validated `workflow_data`, applicable molecule/SMILES input, `name`, `folder_uuid`, `max_credits`, `webhook_url`, `is_draft`; response parses as `Workflow` |
| Retrieve/poll | `GET /workflow/{uuid}`; wire keys include `object_status`, `object_type`, `object_data`; SDK exposes `.status`, `.workflow_type`, `.data` |
| Batch status | `POST /workflow/batch_status` with `{"uuids": [...]}`; aggregate counts |
| List workflows | `GET /workflow`; `parent_uuid` is a folder; `page=0`, `size=10` by default; wire response has `workflows`; SDK returns a list |
| Account | `GET /user/me`; returns `User`, including account-specific `enabled_workflows` |
| Webhook secret | `GET`/`POST /user/me/webhook_secret`; rotation is `POST /user/me/webhook_secret/rotate`; SDK unwraps `webhook_secret` |
| Projects | `POST /project` with `name`; `GET /project/{uuid}`; listing uses zero-based `page`/`size` and a `projects` envelope |
| Default project | `GET /user/me/default_project`; returns its root folder UUID for folder/list helpers when no project is active |
| Folders | `POST /folder` with `name` and a parent folder UUID; `GET /folder` lists one page under a parent (`folders` envelope); `get_folder` resolves/creates each path component |
| Protein import | `POST /convert/pdb_file_to_protein` or `/convert/mmcif_file_to_protein` with `name`/`text`, then `POST /protein` with `protein_data`; PDB IDs use `/convert/pdb_id_to_protein?pdb_id=...` |
| Protein retrieve/list | `GET /protein/{uuid}` (optional `workflow_uuid` access context); `GET /protein` with `page=0`, `size=20` defaults and a `proteins` envelope |
| Lazy structures | Calculation retrieval uses `GET /calculation/{uuid}/stjames`; protein results use `GET /protein/{uuid}`; convenience access can therefore cause more requests |
| MSA archives | `GET /workflow/{uuid}/get_msa_files?msa_format=colabfold` (or `chai`/`boltz`); binary tar.gz, not JSON |

List functions fetch one page, not the complete collection. Advance `page` until
empty and traverse subfolders explicitly. Do not convert numeric wire statuses
to invented strings; use the SDK enum names (`COMPLETED_OK`, `FAILED`, `STOPPED`).

````

<a id="resource-a6a8de95fbda5896"></a>

### `references/end_to_end_example.md`

<!-- embedded-resource: {"path":"references/end_to_end_example.md","encoding":"utf-8","bytes":4886,"sha256":"5e83a545e024878216aec81e5a7a875be2268c51ce4386a5900fed53d5343995"} -->
````markdown
# Example: Tautomer-Aware Analogue Triage

This illustrative campaign preserves molecule objects through geometry workflows,
uses SMILES only for a SMILES pKa method, and records workflow identifiers.
The toy aminopyridines below are not claimed to be active against a target.
Hosted results and docking accuracy were not tested in this refresh.

Requires `rowan-python==3.2.0`, pandas, a configured `ROWAN_API_KEY`, and a
prepared receptor plus validated pocket coordinates for the optional follow-up.

```python
from pathlib import Path
import json
import pandas as pd
import rowan

# Work around the Folder annotation defect in SDK 3.2.0.
from datetime import datetime
rowan.Folder.model_rebuild(_types_namespace={"datetime": datetime})

project = rowan.create_project(name="Analogue triage example")
rowan.project_uuid = project.uuid
folder = rowan.create_folder(name="round_1", parent_uuid=project.root_folder_uuid)
compounds = {"fluoro": "Nc1ncc(F)cc1", "chloro": "Nc1ncc(Cl)cc1", "methoxy": "Nc1ncc(OC)cc1"}

rows = []
selected_tautomers = {}
workflow_ids = {}

def remember(compound, step, workflow):
    workflow_ids.setdefault(compound, {})[step] = workflow.uuid
    Path("campaign_workflows.json").write_text(json.dumps(workflow_ids, indent=2))

for compound, smiles in compounds.items():
    try:
        taut_wf = rowan.submit_tautomer_search_workflow(
            rowan.Molecule.from_smiles(smiles), name=f"{compound} tautomers", folder=folder,
        )
        remember(compound, "tautomers", taut_wf)
        tautomer = taut_wf.result().best_tautomer  # Molecule or None
        if tautomer is None or not tautomer.smiles:
            rows.append({"compound": compound, "error": "No weighted tautomer with SMILES"})
            continue
        selected_tautomers[compound] = tautomer

        pka_wf = rowan.submit_pka_workflow(
            tautomer.smiles, method="starling", name=f"{compound} pKa", folder=folder,
        )
        remember(compound, "pka", pka_wf)
        desc_wf = rowan.submit_descriptors_workflow(
            tautomer, name=f"{compound} descriptors", folder=folder,
        )
        remember(compound, "descriptors", desc_wf)
        pka = pka_wf.result()
        desc = desc_wf.result().descriptors
        if desc is None:
            raise ValueError("Completed descriptor workflow returned no descriptors")
        rows.append({
            "compound": compound,
            "tautomer_smiles": tautomer.smiles,
            "strongest_acid": pka.strongest_acid,
            "strongest_base": pka.strongest_base,
            "exact_mass": desc.get("MW"),
            "topological_psa": desc.get("TopoPSA"),
            "logp": desc.get("SLogP"),
        })
    except rowan.WorkflowError as exc:
        rows.append({"compound": compound, "error": str(exc)})

summary = pd.DataFrame(rows)
summary.to_csv("triage.csv", index=False)
print(summary.to_string(index=False))
```

Do not automatically rank compounds by the smallest pKa: the relevant acid/base
site, desired charge at assay pH, permeability, solubility, and target interactions
all matter. A single highest-weight tautomer is a triage simplification. Carry
multiple populated tautomers/protomers into docking when warranted.

After reviewing the table and experimental objectives, supply `candidate.txt`
with the selected compound identifier, `prepared_receptor.pdb`, and `pocket.json`
containing `[[cx, cy, cz], [sx, sy, sz]]` in Å for that exact receptor:

```python
candidate = Path("candidate.txt").read_text().strip()
if candidate not in selected_tautomers:
    raise ValueError("Selected candidate has no usable tautomer structure")
pocket = json.loads(Path("pocket.json").read_text())
protein = rowan.upload_protein(
    name="prepared target", file_path="prepared_receptor.pdb", project_uuid=project.uuid,
)
docking_wf = rowan.submit_docking_workflow(
    protein=protein,
    pocket=pocket,
    initial_molecule=selected_tautomers[candidate],
    docking_settings=rowan.VinaSettings(scoring_function="vinardo"),
    do_pose_refinement=True,
    name=f"{candidate} docking",
    folder=folder,
)
remember(candidate, "docking", docking_wf)
dock = docking_wf.result()
if not dock.scores:
    raise RuntimeError("No successful docking poses")
print(f"Docking score: {dock.scores[0].score:.2f} kcal/mol")
Path("best_pose.xyz").write_text(dock.best_pose.to_xyz())
if dock.scores[0].complex_pdb:
    dock.get_complex(0).download_structure(name="docked_complex", file_format="mmcif")
```

Set per-workflow `max_credits` to the campaign's agreed limits before execution.
Inspect poses, stereochemistry, clashes, and retained waters/cofactors; validate
with a known ligand where possible. Neither a docking score nor a cofolding
confidence score establishes biological activity. For restartable batches and
submission ambiguity, see [batch_and_webhooks.md](batch_and_webhooks.md).

````

<a id="resource-659ba13304b073f0"></a>

### `references/troubleshooting.md`

<!-- embedded-resource: {"path":"references/troubleshooting.md","encoding":"utf-8","bytes":5516,"sha256":"8b1840d7ce5652014bac3e78c31a3fd77117f46a5aaf208c031afe11fa52759c"} -->
````markdown
# Error Handling and Troubleshooting

Common errors — invalid SMILES, missing API keys, HTTP/API failures, failed
workflows, and polling. Contracts were checked against `rowan-python` 3.2.0
source and offline tests; hosted calls below are illustrative.

## Actual exception classes

`rowan.ValidationError`, `rowan.AuthenticationError`, and
`rowan.InsufficientCreditsError` do **not** exist in SDK 3.2.0. Referencing one
in an `except` clause raises `AttributeError` while handling the original
failure.

| Failure | Exception |
|---|---|
| Missing coordinates, method/input mismatch, invalid settings | `ValueError` (including Pydantic validation errors), sometimes `TypeError` for unsupported objects |
| No configured API key | `ValueError` before sending a request |
| Authentication, credit, or other HTTP/API failure | `httpx.HTTPStatusError` |
| Failed/stopped workflow, draft result request, or no result data yet | `rowan.WorkflowError` |
| Network/timeout error | `httpx.RequestError` |
| Generic submission rejected by an account feature gate | `PermissionError` (named submitters can still raise `HTTPStatusError`) |

## Validate molecules before submission

```python
from rdkit import Chem

smiles = "CCCC(CC"
mol = Chem.MolFromSmiles(smiles)
if mol is None:
    raise ValueError(f"Invalid SMILES: {smiles}")
```

Input types vary by workflow. For example, descriptors require a molecule
with coordinates, while pKa requires a SMILES string only for `starling` or
`chemprop_nevolianis2025` (the default `gxtb_wagen2026` requires 3D):

```python
import rowan

try:
    rowan.submit_descriptors_workflow("CCO")
except ValueError as exc:
    print(f"Input problem: {exc}")

wf = rowan.submit_descriptors_workflow(rowan.Molecule.from_smiles("CCO"))
```

## Authentication and API errors

```python
import httpx
import rowan

try:
    user = rowan.whoami()
except httpx.HTTPStatusError as exc:
    if exc.response.status_code == 401:
        print("Bad or missing API key — check ROWAN_API_KEY")
    else:
        # Includes credit limits and other API failures; inspect the response.
        print(exc.response.status_code)  # Inspect response details privately; they can contain inputs.
        raise
```

The SDK treats an environment variable set to an **empty string** as present.
It can therefore send an empty credential instead of raising a missing-key
error locally. Check that `ROWAN_API_KEY` is non-empty without printing the key:

```python
import os

api_key = os.environ.get("ROWAN_API_KEY")
if not api_key:
    raise RuntimeError("ROWAN_API_KEY is missing or empty")
```

Use `max_credits=N` on submission calls for a per-workflow ceiling, and track
campaign totals separately. `rowan.api_credentials(key, project_uuid=...)` offers
context-local credentials in a shared process; it rejects an empty key.

## Server-side workflow failures

```python
try:
    result = wf.result()
except rowan.WorkflowError as exc:
    print(f"Workflow failed: {exc}")
    print(f"Status: {wf.get_status()}")
    # exc.logfile holds backend diagnostics; review privately if needed.
```

## Polling and non-blocking checks

```python
# Block and poll every five seconds.
result = wf.result(wait=True, poll_interval=5)

# Or check without blocking.
if not wf.done():
    print(f"Still running: {wf.get_status()}")
else:
    try:
        result = wf.result(wait=False)
    except rowan.WorkflowError as exc:
        print(f"Finished without a successful result: {exc}")
```

`WorkflowResult.complete` is a boolean, not a percent-done value. For coarse
status, use `wf.get_status()`. `wf.fetch_latest()` returns a refreshed copy by
default; assign it back or pass `in_place=True`. `done()` also includes failed
and stopped workflows. Neither polling method provides an overall deadline;
use an application-controlled deadline for bounded monitoring.

## Debugging tips

- Inspect `result.data` when a convenience property is unavailable.
- Save workflow UUIDs and reconnect with `rowan.retrieve_workflow(uuid)`.
- Use `dir(result)` to discover properties for that result class; they differ.
- Validate SMILES locally with RDKit before any paid submission.

## Completed-result schema mismatch

In 3.2.0, a completed response that fails the installed `stjames` model raises
`ValueError` with a schema-mismatch message. Record both package versions and
the workflow UUID, then check compatible releases. Do not silently replace
missing scientific values with zero. For a still-running response, use `.data`
until typed fields become available. Clearing a result's structure cache does
not refresh the underlying workflow snapshot; retrieve a new result for that.

Do not blindly retry a submission after a transport timeout: it may already
have been accepted. Reconcile the saved campaign folder/UUIDs first.

## Rowan 3.2.0 Folder initialization defect

With the released 3.2.0 source and Pydantic 2.13.5, `Folder` construction raises
`PydanticUserError: Folder is not fully defined`. The SDK imports `datetime`
only under `TYPE_CHECKING` while using it in a runtime Pydantic field. This was
reproduced locally without API access. Until using an upstream release that
fixes it, initialize the model once before folder operations:

```python
import rowan
from datetime import datetime

rowan.Folder.model_rebuild(_types_namespace={"datetime": datetime})
```

This resolves the missing type without changing the installed package. The
project, batch, and campaign examples include this locally tested workaround.

````

<a id="resource-468e86604e310b85"></a>

### `references/workflow_catalog.md`

<!-- embedded-resource: {"path":"references/workflow_catalog.md","encoding":"utf-8","bytes":14541,"sha256":"eb3c5ccbefa809dcaaabfcf17531087243dc2634fc4f9f1ba5a9f862d95e8f40"} -->
````markdown
# Rowan Workflow Catalog

Submission code, options, and result shapes for the common workflow categories, followed
by the SDK workflow directory. Hosted calls are illustrative, not authenticated service tests.
The source baseline is [rowan-python 3.2.0](https://pypi.org/project/rowan-python/3.2.0/);
see the [official workflow reference](https://docs.rowansci.com/api/python/v3/).

## Common workflow categories

### 1. Descriptors

A lightweight entry point for batch triage, SAR, or exploratory scripts.

```python
wf = rowan.submit_descriptors_workflow(
    rowan.Molecule.from_smiles("CC(=O)Oc1ccccc1C(=O)O"),
    name="aspirin descriptors",
)

result = wf.result()
print(result.descriptors["MW"])       # exact/monoisotopic mass
print(result.descriptors["SLogP"])    # model-dependent value
print(result.descriptors["TopoPSA"])  # topological PSA
print(result.descriptors["nHBAcc"])   # H-bond acceptor count
```

**Common descriptor keys:**

| Key | Description | Typical drug range |
|-----|-------------|-------------------|
| `MW` | Exact/monoisotopic mass (Da), not average MW | Do not substitute for average MW in strict filters |
| `SLogP` | Calculated LogP (lipophilicity) | -2 to +5 |
| `TopoPSA` | Topological polar surface area (Å²) | <140 for oral bioavailability |
| `TPSA` | 3D charged surface area, not topological PSA | — |
| `nHBDon` | H-bond donor count | ≤5 (Lipinski) |
| `nHBAcc` | H-bond acceptor count | ≤10 (Lipinski) |
| `nRot` | Rotatable bond count | <10 for oral drugs |
| `nRing` | Ring count | — |
| `nHeavyAtom` | Heavy atom count | — |
| `FilterItLogS` | Estimated aqueous solubility (LogS) | >-4 preferred |
| `Lipinski` | Lipinski Ro5 pass (1.0) or fail (0.0) | — |

The descriptor count and available keys depend on the service calculation; do not
hardcode a count. `result.descriptors` may be `None` before completion. For average
molecular weight, calculate it separately (for example, RDKit `MolWt`).

### 2. Microscopic pKa

For protonation-state energetics and acid/base behavior of a specific structure.

Four methods are available:

| Method | Input | Speed | Covers | Use when |
|--------|-------|-------|--------|----------|
| `chemprop_nevolianis2025` | SMILES string | Fast | Deprotonation only | Acidic groups only; quick screening |
| `starling` | SMILES string | Fast | Acid + base | SMILES-based acid/base site prediction |
| `aimnet2_wagen2024` | 3D molecule object | Slower | Acid + base | You already have a 3D structure |
| `gxtb_wagen2026` (**default**) | 3D molecule object | Slower | Acid + base | Current SDK default; set `method=` explicitly for reproducibility |

```python
# Fast path: SMILES input with full acid+base coverage (use starling method when available)
wf = rowan.submit_pka_workflow(
    initial_molecule="c1ccccc1O",       # phenol SMILES; param is initial_molecule, not initial_smiles
    method="starling",   # fast SMILES method, covers acid+base; chemprop_nevolianis2025 is deprotonation-only
    name="phenol pKa",
)

result = wf.result()
print(result.strongest_acid)    # float or None; do not treat a past prediction as a guarantee
print(result.strongest_base)    # None when no basic site is found
print(result.conjugate_bases)   # list of pKaMicrostate objects
# Each microstate has .pka and .atom_index. SMILES methods populate .smiles;
# 3D methods populate .delta_g (kcal/mol); Chemprop also populates .uncertainty.
```

### 3. MacropKa

For pH-dependent protonation behavior across a range.

```python
wf = rowan.submit_macropka_workflow(
    initial_smiles="c1ncc[nH]1",  # imidazole
    method="starling",  # 3.2.0 also accepts starling_ii; pin the intended model
    min_pH=0,
    max_pH=14,
    min_charge=-2,  # default
    max_charge=2,   # default
    compute_aqueous_solubility=True,  # default
    name="imidazole macropKa",
)

result = wf.result()
print([(v.initial_charge, v.final_charge, v.pka) for v in result.pka_values])
print(result.logd_by_ph)               # list of (pH, logD) pairs
print(result.aqueous_solubility_by_ph) # list of (pH, log-solubility) pairs
print(result.isoelectric_point)        # isoelectric point
print(result.data)
# Raw keys use pKa_values, logD_by_pH, aqueous_solubility_by_pH.
# Consult the method documentation before interpreting solubility units.
```

### 4. Conformer search

For 3D ensemble generation when ensemble quality matters.

```python
wf = rowan.submit_conformer_search_workflow(
    initial_molecule="CCOC(=O)N1CCC(CC1)Oc1ncnc2ccccc12",
    name="conformer search",
)

result = wf.result()
print(result.num_conformers)
print(result.get_energies())    # absolute energies in Hartree
print(result.get_energies(relative=True))  # relative kcal/mol, minimum is zero
print(result.get_conformers())  # list of 3D molecules
print(result.get_conformer(0).molecule)  # get_conformer returns a Calculation

# There is no num_conformers submit parameter. Configure the generator and
# ensemble through conf_gen_settings.
```

### 5. Tautomer search

For heterocycles and systems where tautomer state affects downstream modeling.

```python
wf = rowan.submit_tautomer_search_workflow(
    initial_molecule=rowan.Molecule.from_smiles("O=c1cccc[nH]1"),
    name="2-pyridone tautomers",
)

result = wf.result()
print(result.best_tautomer)  # highest-weight Molecule, or None
print(result.tautomers)      # Tautomer records: energy (Hartree), weight, structure_uuids
print(result.molecules)      # List of molecule objects
```

### 6. Docking

For protein-ligand docking with optional pose refinement and conformer generation.

```python
# Upload protein once, reuse in multiple workflows
protein = rowan.upload_protein(
    name="CDK2",
    file_path="cdk2.pdb",
)

# Supply a validated pocket for this exact prepared receptor.
# pocket.json contains [[center_x, center_y, center_z], [size_x, size_y, size_z]] in Å.
import json
from pathlib import Path
pocket = json.loads(Path("pocket.json").read_text())

# Submit docking
wf = rowan.submit_docking_workflow(
    protein=protein,
    pocket=pocket,
    initial_molecule=rowan.Molecule.from_smiles(
        "Nc1ncc(F)cc1"
    ),
    docking_settings=rowan.VinaSettings(scoring_function="vinardo"),
    do_pose_refinement=True,
    do_csearch=True,
    name="lead docking",
)

result = wf.result()
print([s.score for s in result.scores])  # DockingScore records; .score is kcal/mol
print(result.best_pose)  # Mol object with 3D coordinates
print(result.data)  # Raw result dict
```

**Protein preparation tips:**

- Choose waters, metals, cofactors, protonation, and chains deliberately during preparation
- Compare scores within a consistent protocol; a docking score is not experimental affinity
- Use the same protein object across a docking series for consistency
- If you have a PDB ID, use `rowan.create_protein_from_pdb_id()` instead

### 7. Analogue docking

For placing a compound series into a shared binding context.

```python
# Toy analogue series; these are not validated binders.
analogues = ["Nc1ncc(F)cc1", "Nc1ncc(Cl)cc1", "Nc1ncc(OC)cc1"]
# From the preceding docking workflow or a crystallographic bound ligand:
reference_pose = result.best_pose  # Keep coordinates in the receptor frame.

wf = rowan.submit_analogue_docking_workflow(
    analogues=analogues,
    initial_molecule=reference_pose,  # aligned bound template, not newly embedded SMILES
    protein=protein,
    name="SAR series docking",
)
# Analogue docking does not accept a pocket parameter in SDK 3.2.0.

result = wf.result()
print(result.analogue_scores)  # dict[str, list[DockingScore]], keyed by SMILES
print(result.best_poses)       # dict[str, Molecule]; absent/failed analogues are omitted
```

### 8. MSA generation

For multiple-sequence alignment (useful for downstream cofolding). The short
sequence below demonstrates the schema; use the complete intended biological
construct for a scientific calculation.

```python
wf = rowan.submit_msa_workflow(
    initial_protein_sequences=[
        "MENFQKVEKIGEGTYGVVYKARNKLTGEVVALKKIRLDTETEGVP"
    ],
    output_formats={"colabfold", "chai", "boltz"},
    name="target MSA",
)

result = wf.result()
result.download_files(path=f"msa/{wf.uuid}")  # one tar.gz per requested format
```

### 9. Protein-ligand cofolding

For AI-based bound-complex prediction when no crystal structure is available.
The short example sequence is illustrative, not a validated folding target;
use the actual construct and inspect model-specific confidence and geometry.

```python
wf = rowan.submit_protein_cofolding_workflow(
    initial_protein_sequences=[
        "MENFQKVEKIGEGTYGVVYKARNKLTGEVVALKKIRLDTETEGVP"
    ],
    initial_smiles_list=[
        "Nc1ncc(F)cc1"
    ],
    model="boltz_2",
    name="protein-ligand cofolding",
)

result = wf.result()
print(result.predictions)  # CofoldingResult records with scores and structure UUIDs
print(result.messages)  # Model metadata/warnings

predicted_structure = result.get_predicted_structure()
if predicted_structure is None:
    raise RuntimeError("No predicted structure was returned")
predicted_structure.download_structure(name="predicted_complex", file_format="mmcif")
```

## Workflow directory

Named submit functions below use `POST /workflow`, build a workflow-specific
`workflow_data` payload, and expose `folder`/`folder_uuid`, `webhook_url`, and
`max_credits`. Availability is account-dependent. This directory covers the reviewed
SDK, not a guarantee that every account can run every workflow.

### Core molecular modeling workflows

| Workflow | Function | When to use |
|----------|----------|-------------|
| Descriptors | `submit_descriptors_workflow` | First-pass triage: exact mass, LogP, TopoPSA, HBA/HBD, Lipinski filter |
| pKa | `submit_pka_workflow` | Single ionizable group; need protonation thermodynamics |
| MacropKa | `submit_macropka_workflow` | Multi-ionizable drugs; pH-dependent charge/LogD/solubility |
| Conformer Search | `submit_conformer_search_workflow` | 3D ensemble for docking, MD, or SAR; known tautomer |
| Tautomer Search | `submit_tautomer_search_workflow` | Heterocycles, keto–enol; uncertain tautomeric form |
| LogP | `submit_logp_workflow` | Octanol/water partition coefficient |
| Solubility | `submit_solubility_workflow` | Aqueous or solvent-specific solubility prediction |
| Membrane Permeability | `submit_membrane_permeability_workflow` | Caco-2, PAMPA, BBB, plasma permeability |
| ADMET | `submit_admet_workflow` | Broad drug-likeness and ADMET property sweep |

### Structure-based design workflows

| Workflow | Function | When to use |
|----------|----------|-------------|
| Protein Preparation | `submit_protein_preparation_workflow` | Missing-atom completion and protonation |
| Pocket Detection | `submit_pocket_detection_workflow` | Candidate pocket detection for review |
| Binding Affinity | `submit_binding_affinity_workflow` | Model-specific complex scoring |
| Docking | `submit_docking_workflow` | Single ligand, known binding pocket |
| Analogue Docking | `submit_analogue_docking_workflow` | SAR series (5–100+ compounds) in a shared pocket |
| Batch Docking | `submit_batch_docking_workflow` | Fast library screening; large compound sets |
| Protein MD | `submit_protein_md_workflow` | Long-timescale dynamics; conformational sampling |
| Pose Analysis MD | `submit_pose_analysis_md_workflow` | MD refinement of a docking pose |
| Protein Cofolding | `submit_protein_cofolding_workflow` | No crystal structure; AI-predicted bound complex |
| Protein Binder Design | `submit_protein_binder_design_workflow` | De novo binder generation against a protein target |

### Advanced computational chemistry

| Workflow | Function | When to use |
|----------|----------|-------------|
| Basic Calculation | `submit_basic_calculation_workflow` | QM/ML geometry optimization or single-point energy |
| Electronic Properties | `submit_electronic_properties_workflow` | Dipole, partial charges, HOMO-LUMO, ESP |
| BDE | `submit_bde_workflow` | Bond dissociation energies; metabolic soft-spot prediction |
| Redox Potential | `submit_redox_potential_workflow` | Oxidation/reduction potentials |
| Spin States | `submit_spin_states_workflow` | Spin-state energy ordering for organometallics/radicals |
| Strain | `submit_strain_workflow` | Conformational strain relative to global minimum |
| Scan | `submit_scan_workflow` | PES scans; torsion profiles |
| Multistage Optimization | `submit_multistage_optimization_workflow` | Progressive optimization across levels of theory |

### Reaction chemistry

| Workflow | Function | When to use |
|----------|----------|-------------|
| Covalent Inhibitor Scan | `submit_covalent_inhibitor_scan_workflow` | Covalent reaction-coordinate scans |
| Double-Ended TS Search | `submit_double_ended_ts_search_workflow` | Transition state between two known structures |
| IRC | `submit_irc_workflow` | Confirm TS connectivity; intrinsic reaction coordinate |

### Advanced properties

| Workflow | Function | When to use |
|----------|----------|-------------|
| NMR | `submit_nmr_workflow` | Predicted 1H/13C chemical shifts for structure verification |
| Ion Mobility | `submit_ion_mobility_workflow` | Collision cross-section (CCS) for MS method development |
| Hydrogen Bond Strength | `submit_hydrogen_bond_donor_acceptor_strength_workflow` | H-bond donor/acceptor strength for formulation/solubility |
| Fukui | `submit_fukui_workflow` | Site reactivity indices for electrophilic/nucleophilic attack |
| Interaction Energy Decomposition | `submit_interaction_energy_decomposition_workflow` | Fragment-level interaction analysis |

### Binding free energy

| Workflow | Function | When to use |
|----------|----------|-------------|
| RBFE/FEP | `submit_relative_binding_free_energy_perturbation_workflow` | Relative ΔΔG for congeneric series |
| RBFE Graph | `submit_relative_binding_free_energy_graph_workflow` | Build and optimize an RBFE perturbation network |

### Sequence and structural biology

| Workflow | Function | When to use |
|----------|----------|-------------|
| MSA | `submit_msa_workflow` | Multiple sequence alignment for cofolding (ColabFold, Chai, Boltz) |
| Solvent-Dependent Conformers | `submit_solvent_dependent_conformers_workflow` | Solvation-aware conformer ensembles |

`submit_hydrogen_bond_basicity_workflow` remains a compatibility alias for the
donor/acceptor-strength function. For signatures of table-only workflows, consult
the matching page in the official reference; do not infer arguments from another workflow.

````
