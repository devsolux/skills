---
name: bioinformatics-bioservices
description: "Provides a Python interface to bioinformatics services including UniProt, KEGG, ChEMBL, Reactome, QuickGO, and UniChem. Used for cross-database protein annotation, pathway retrieval, chemical identifier mapping, and integrated biological data workflows with BioServices."
relations: "bioinformatics-gget, bioinformatics-ontology-term-resolution, research-database-lookup"
metadata:
  category: "bioinformatics"
  display-name: "BioServices"
  source-file: "bioinformatics/bioinformatics-bioservices.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Provides a Python interface to bioinformatics services including UniProt, KEGG, ChEMBL, Reactome, QuickGO, and UniChem."
---

# BioServices

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-bioservices --output /tmp/bioinformatics-bioservices-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use BioServices when combining protein annotation, gene/pathway membership,
compound cross-references, or genomic resources in Python. Its service clients
share transport helpers, but their request parameters and return types differ.
Use [the service reference](#resource-478c9999a6c8497e) before composing
clients; method names from PubChemPy, mygene, or older BioServices are not portable.

Targets **bioservices 1.16.0**, the current PyPI release at review. Package metadata
allows Python >=3.9,<4; the bundled tests were run in an isolated Python 3.13
environment. The previous 3.12 upper bound was not a package requirement.

```bash
uv pip install "bioservices==1.16.0"
```

## Workflow

1. Resolve the requested organism and entity to stable accessions. Review search
   hits before selecting one; gene symbols and compound names may be ambiguous.
2. Inspect the service's actual response type, including pagination and errors.
   BioServices can return an integer-like HTTP error or `None`, not only raise.
3. Preserve one-to-many mappings, failed identifiers, taxonomy, database release,
   query parameters, and retrieval date alongside derived tables.
4. Distinguish annotations and inferred associations from experimental evidence.
   Pathway membership alone is not an enrichment analysis or causal finding.
5. Run a small lookup before batching; honor provider limits and retain failures
   separately from confirmed empty results.

## Protein search, sequence retrieval, and mapping

```python
from bioservices import UniProt

u = UniProt(verbose=False)
u.services.TIMEOUT = 30
rows = u.search(
    "gene_exact:ZAP70 AND organism_id:9606 AND reviewed:true",
    frmt="tsv", columns="accession,gene_names,organism_name,length",
    limit=5, size=5,
)
if not isinstance(rows, str):
    raise RuntimeError("UniProt search failed")
print(rows)
fasta = u.retrieve("P43403", frmt="fasta")
record = u.retrieve("P43403", frmt="json")

mapping = u.mapping(fr="UniProtKB_AC-ID", to="KEGG", query="P43403")
if not isinstance(mapping, dict) or "results" not in mapping:
    raise RuntimeError("Mapping incomplete or failed")
kegg_ids = [row["to"] for row in mapping["results"] if row["from"] == "P43403"]
print(kegg_ids, mapping.get("failedIds", []))
```

Use `frmt="tsv"`, not `"tab"`; current field names include `accession`,
`gene_names`, `organism_name`, `protein_name`, `go_id`, and `xref_pdb`.
`mapping()` returns a `results`/`failedIds` envelope, **not** a source-to-list
dictionary. Mapping **to** UniProt uses `to="UniProtKB"` and returns full records
in `row["to"]`; extract `primaryAccession`. `UniProtKB_AC-ID` is a source code.
See [identifier mapping](#resource-bf7dd859f1267353) for allowed pairs,
normalization, and limits. For bounded searches set `size=limit` (at most 500);
1.16.0 mixes the two values in its pagination loop.

## KEGG pathways and networks

```python
from bioservices import KEGG

k = KEGG(verbose=False)
k.services.url = "https://rest.kegg.jp"
pathway_names = k.get_pathway_by_gene("7535", "hsa")  # dict: pathway ID -> name
print(pathway_names)
kgml = k.parse_kgml_pathway("hsa04660")
entries = {entry["id"]: entry for entry in kgml["entries"]}
for relation in kgml["relations"][:5]:
    print(entries[relation["entry1"]]["name"], relation["name"],
          entries[relation["entry2"]]["name"])
```

The reviewed `/list/organism` endpoint returned HTTP 400 despite remaining in
the manual. SDK methods that validate against that catalogue can fail. The
bundled compound and pathway-list scripts use the documented scoped endpoints
through `k.services.http_get` to avoid that unrelated catalogue dependency.

KEGG `get` permits at most ten entries; KGML permits one pathway per request.
Keep requests at or below three per second. `list`/`find` return TSV strings;
`get` returns a flat-file string unless an option changes the representation.
KGML entries include genes, compounds, groups, and maps. A relation can produce
several subtype records; those counts are neither unique genes nor independent
physical interactions. Entry IDs are local to each pathway. The bundled SIF
export namespaces them as `pathway#entry` so combining pathways cannot merge
unrelated nodes. `pathway2sif(..., uniprot=False)` is an optional lossy projection
of gene-to-gene activation/inhibition, not a complete pathway network.

## Compound cross-references

```python
from bioservices import UniChem

uc = UniChem(verbose=False)
response = uc.get_compounds("CHEBI:15365", "chebi")  # aspirin
if not isinstance(response, dict) or "compounds" not in response:
    raise RuntimeError("UniChem request failed")
chembl_ids = sorted({source["compoundId"]
    for match in response["compounds"] for source in match.get("sources", [])
    if source.get("shortName") == "chembl"})
print(chembl_ids)
```

UniChem 2 uses `POST /api/v1/compounds` with a JSON body; BioServices assembles it.
Discover source names through `uc.source_ids`; KEGG is absent at review. From a
KEGG compound, preserve every ChEBI cross-reference and use only a uniquely
resolved, structurally reviewed candidate. Check charge, stereochemistry, salts,
and parent forms before merging data. Multiple unresolved name hits or mappings remain
unresolved in the bundled compound script. Empty results do not prove absence.

## QuickGO annotations

```python
from bioservices import QuickGO

g = QuickGO(verbose=False)
terms = g.get_go_terms("GO:0003824")  # list of term dictionaries
page = g.Annotation(geneProductId="UniProtKB:P43403", includeFields="goName",
                    limit=100, page=1)
if not isinstance(page, dict) or "results" not in page:
    raise RuntimeError("QuickGO request failed")
for annotation in page["results"][:5]:
    print(annotation["goId"], annotation["goName"], annotation["goAspect"])
print(page["pageInfo"])  # current, total, resultsPerPage
```

`Term`, `Annotation(protein=..., format="tsv")`, and fixed TSV column offsets
belong to the old API. Fetch pages 1 through `pageInfo.total`; the SDK permits
1–100 rows per page. Preserve qualifiers, evidence codes, references and taxon.
The protein script summarizes distinct positive terms and excludes `NOT`
assertions; its summary is not a raw annotation export or an enrichment test.

## Sequence similarity and associations

`NCBIblast` wraps **EMBL-EBI Job Dispatcher**, not NCBI's BLAST URL API.
The SDK's current methods are `get_status`, `get_result`, `get_result_types`,
and `get_parameter_details`. Contact email is required by EMBL-EBI; this skill's
`NCBI_EMAIL` variable is a local convention, not automatically read by the SDK.
The submission example is illustrative; no live BLAST job was submitted in review.

```python
import os
from bioservices import NCBIblast

blast = NCBIblast(verbose=False)
blast.services.url = "https://www.ebi.ac.uk/Tools/services/rest/ncbiblast"
# protein_sequence must contain the actual query sequence.
job_id = blast.run(program="blastp", sequence=protein_sequence, stype="protein",
                   database="uniprotkb", email=os.environ["NCBI_EMAIL"])
status = blast.get_status(job_id)
if status == "FINISHED":
    result_types = blast.get_result_types(job_id)
    report = blast.get_result(job_id, "out")
```

Poll with a delay and deadline. Stop on `FAILURE`, `ERROR`, or `NOT_FOUND`;
only retrieve completed jobs. Retain the job ID when a local wait times out.
Use the bundled script's bounded polling rather than an unbounded loop.

`PSICQUIC` is absent from 1.16.0. Use `STRING.get_interaction_partners` for
scored associations and provide the verified taxonomy ID; this is a different
evidence source, not an equivalent PSICQUIC replacement. STRING's default
functional edges can be indirect and do not establish physical binding.

## Bundled workflows

Run from this skill directory after installation:

```bash
python scripts/protein_analysis_workflow.py P43403 --skip-blast
python scripts/pathway_analysis.py hsa output_directory/ --limit 2
python scripts/compound_cross_reference.py Geldanamycin
python scripts/batch_id_converter.py input_ids.txt --from UniProtKB_AC-ID --to KEGG
python scripts/batch_id_converter.py --list-databases
```

- [Protein analysis](#resource-cc474271fdb3c7d1): UniProt, optional
  BLAST, all mapped KEGG genes, STRING associations, paginated QuickGO terms.
  Prefer a stable accession; free-text searches display and use the first hit.
- [Pathway analysis](#resource-56b6801795bea697): KGML entry/subtype counts and
  CSV/SIF exports. Missing KGML is reported and skipped.
- [Compound lookup](#resource-b95ea852d2240108): unique exact KEGG name match (or sole hit),
  all ChEBI candidates, guarded UniChem mapping, ChEBI/ChEMBL properties.
- [Batch converter](#resource-a1e613587e9c2fde): preserves multiple targets;
  CSV distinguishes `Success`, explicit `Unmapped`, and request/incomplete `Failed`.

See [workflow patterns](#resource-8fc025580d83cc6c) for integration examples.
Network smoke tests covered the public core lookups; unit tests use current
response fixtures. Genome-scale downloads, paid/authenticated resources, and
live BLAST submissions were not tested. Service availability is not guaranteed.

## Sources and service limits

Current signatures were checked against the [1.16.0 SDK documentation](https://bioservices.readthedocs.io/en/main/references.html)
and installed source. Provider contracts: [UniProt mapping fields](https://rest.uniprot.org/configure/idmapping/fields),
[KEGG API](https://www.kegg.jp/kegg/rest/keggapi.html),
[QuickGO API](https://www.ebi.ac.uk/QuickGO/api/index.html),
[Job Dispatcher](https://www.ebi.ac.uk/jdispatcher/docs/webservices/),
[STRING API](https://string-db.org/help/api/).
Configure timeouts on the actual transport, e.g. `k.services.TIMEOUT = 30`;
`k.TIMEOUT = 30` merely creates an unused attribute on many wrapper classes.
Use `cache=True` in supported constructors; `CACHE`/`DELAY` are not uniform
BioServices controls. STRING 1.16.0 issues direct requests without the transport's
timeout or rate limiter; bound large workflows externally and use provider
bulk downloads when appropriate.


## Runtime notes

### Environment and dependencies

Requires Python >=3.9,<4 with bioservices==1.16.0 and internet access. EMBL-EBI BLAST submission requires a real contact email; the bundled script reads NCBI_EMAIL or an explicit parameter.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "openclaw": {
    "envVars": [
      {
        "name": "NCBI_EMAIL",
        "required": false,
        "description": "Contact email for the EMBL-EBI hosted NCBI BLAST service."
      }
    ]
  }
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/identifier_mapping.md`](#resource-bf7dd859f1267353)
- [`references/services_reference.md`](#resource-478c9999a6c8497e)
- [`references/workflow_patterns.md`](#resource-8fc025580d83cc6c)
- [`scripts/batch_id_converter.py`](#resource-a1e613587e9c2fde)
- [`scripts/compound_cross_reference.py`](#resource-b95ea852d2240108)
- [`scripts/pathway_analysis.py`](#resource-56b6801795bea697)
- [`scripts/protein_analysis_workflow.py`](#resource-cc474271fdb3c7d1)

<a id="resource-bf7dd859f1267353"></a>

### `references/identifier_mapping.md`

<!-- embedded-resource: {"path":"references/identifier_mapping.md","encoding":"utf-8","bytes":6581,"sha256":"934ad3a80c2397b5373eb2ffa751ac2e49909e1f1c75c2056da9a0e5f3fbdb96"} -->
````markdown
# Identifier mapping with BioServices 1.16.0

Reviewed 2026-09-30. Resolve species and identifier namespace before mapping;
identical gene symbols across organisms are not equivalent entities.

## UniProt request and response

```python
from bioservices import UniProt
u = UniProt(verbose=False)
source, target = "UniProtKB_AC-ID", "KEGG"
if target not in u.valid_mapping.get(source, []):
    raise ValueError("Unsupported mapping pair")
response = u.mapping(fr=source, to=target, query="P43403,P04637")
if not isinstance(response, dict) or "results" not in response:
    raise RuntimeError("UniProt mapping did not complete")
by_source = {}
for row in response["results"]:
    by_source.setdefault(row["from"], []).append(row["to"])
print(by_source)
print("Explicitly unmapped:", response.get("failedIds", []))
```

The SDK submits form data to `https://rest.uniprot.org/idmapping/run`, gets a
`jobId`, polls `idmapping/status/{jobId}`, and follows result links. The response
is `results` plus optional `failedIds`. A live P43403 -> KEGG lookup returned
`{"from": "P43403", "to": "hsa:7535"}` within `results`. Do not call
`response.get("P43403")` or merge envelopes with `dict.update` across batches.

A reverse lookup uses `fr="KEGG", to="UniProtKB", query="hsa:7535"`. Its `to`
value is a full protein record; normalize with `row["to"]["primaryAccession"]`.
The source code `UniProtKB_AC-ID` is not a valid target. Alias `--to uniprot`
in the bundled converter becomes `UniProtKB`, while `--from uniprot` becomes
`UniProtKB_AC-ID`.

`u.valid_mapping` is populated from the live
[mapping catalogue](https://rest.uniprot.org/configure/idmapping/fields).
Its rules constrain allowed pairs; a database can be source-only or target-only.
Common current codes include KEGG, Ensembl, Ensembl_Protein,
Ensembl_Transcript, GeneID, RefSeq_Protein, RefSeq_Nucleotide, HGNC, PDB,
Reactome, STRING, and BioGRID. HGNC expects an HGNC identifier, not a bare symbol.
GO, Pfam, InterPro, PRIDE and PaxDb were **absent** from the reviewed mapping
catalogue; retrieve their cross-references or annotation fields from UniProt
records instead of inventing a mapping job.

```python
record = u.retrieve("P43403", frmt="json")
links = [item for item in record["uniProtKBCrossReferences"]
         if item["database"] in {"GO", "Pfam", "InterPro"}]
```

The service permits up to 100,000 input IDs per job; output/enrichment/filter
limits differ. Small chunks of 50–100 in the bundled converter are a workflow
choice, not the provider's maximum. `max_waiting_time` bounds the SDK wait and
may yield `None`. A `failedIds`-only completion can time out in 1.16.0 because
its loop expects `results`; classify that as unresolved, not proven absent.
For large jobs, use the provider's explicit job/status/details/results workflow
so the job ID can be retained and resumed.

[SDK mapping implementation](https://bioservices.readthedocs.io/en/main/_modules/bioservices/uniprot.html)
and [UniProt mapping help](https://www.uniprot.org/help/id_mapping) describe the
job contract. Search a symbol with `gene_exact:ZAP70 AND organism_id:9606` and
review all candidate accessions before conversion. Searching reviewed records
is useful when appropriate, but excludes unreviewed biology by design.

## Bundled batch converter

```bash
python scripts/batch_id_converter.py ids.txt --from UniProtKB_AC-ID --to KEGG -o mapping.csv
python scripts/batch_id_converter.py kegg_ids.txt --from KEGG --to UniProtKB --save-failed
```

`mapping_to_lists` normalizes current result rows, preserves distinct targets,
and extracts `primaryAccession`, `uniParcId`, or `id` from supported record
targets. Unknown record shapes fail explicitly. Its internal values are:

| Value | CSV status | Meaning |
| --- | --- | --- |
| Nonempty target list | Success | One or more returned mappings |
| `[]` | Unmapped | ID explicitly present in `failedIds` |
| `None` | Failed | Request failed, timed out, or omitted the ID |

`--save-failed` includes both Unmapped and Failed identifiers for later review.
The CSV preserves unique input IDs, not duplicate input row multiplicity. Never
report a mapping rate using only returned successful rows as the denominator.

## KEGG links

The REST API returns TSV for `/conv/{target}/{source}` and `/link/{target}/{source}`.
BioServices converts these to dictionaries, which can lose repeated source
keys. For one-to-many membership preserve the raw rows:

```python
from bioservices import KEGG
k = KEGG(verbose=False)
k.services.url = "https://rest.kegg.jp"
raw = k.services.http_get("link/pathway/hsa:7535", frmt="txt")
if not isinstance(raw, str):
    raise RuntimeError("KEGG links request failed")
pairs = [tuple(line.split("\t")) for line in raw.splitlines() if line]
```

`get_pathway_by_gene("7535", "hsa")` parses the PATHWAY section to a dictionary;
use `.items()`, not list slicing. To retrieve pathway genes, `k.parse(k.get(id))`
provides the `GENE` section; a hand-written loop can accidentally skip the first
GENE line. For a compound, preserve every DBLINKS ChEBI candidate. KEGG's PubChem
cross-reference uses a **SID**, not necessarily a CID.
[KEGG conversion/link semantics](https://www.kegg.jp/kegg/rest/keggapi.html).

## UniChem compound mapping

```python
from bioservices import UniChem
uc = UniChem(verbose=False)
response = uc.get_compounds("BSYNRYMUTXBXSQ-UHFFFAOYSA-N", "inchikey")
if not isinstance(response, dict) or "compounds" not in response:
    raise RuntimeError("UniChem lookup failed")
pairs = sorted({(source["shortName"], source["compoundId"])
                for match in response["compounds"]
                for source in match.get("sources", [])})
print(pairs)
```

The aspirin InChIKey and `("CHEBI:15365", "chebi")` queries yielded CHEMBL25
in review. `get_compounds` sends JSON to `/unichem/api/v1/compounds` with
`compound`, `type`, `sourceID`; it is a search POST, not an external mutation.
Discover supported names through `source_ids`; do not reuse historical numeric
source IDs or assume KEGG is accepted. Some legacy UniChem methods remain in the
SDK, but the examples here use the current API v1 route.

Mapping must preserve chemical identity. KEGG C00022, for example, links multiple
ChEBI forms; selecting the first can mix a neutral acid and an anion. The bundled
compound script leaves multiple KEGG search hits, multiple ChEBI forms, or
multiple ChEMBL mappings unresolved. Review salts, stereochemistry, protonation,
and connectivity before joining potency or physicochemical data.
[UniChem API](https://www.ebi.ac.uk/unichem/api/docs).

````

<a id="resource-478c9999a6c8497e"></a>

### `references/services_reference.md`

<!-- embedded-resource: {"path":"references/services_reference.md","encoding":"utf-8","bytes":15662,"sha256":"2d1df028ed478f8a3cff3ae0541f1e77e354d1283f2a475f1ef43c49aaf26599"} -->
````markdown
# BioServices service contracts

Reviewed 2026-09-30 against bioservices 1.16.0, the
[official SDK reference](https://bioservices.readthedocs.io/en/main/references.html),
its linked source, and representative unauthenticated provider reads. These are
service-specific contracts, not a promise that all providers are always available.
JSON field names below refer to the response, not to a uniform BioServices model.

## Core clients

### UniProt

Base: `https://rest.uniprot.org`. `search(query, frmt="tsv", columns=None,
limit=None, size=25, ...)` calls `GET /uniprotkb/search`; `columns` becomes
`fields`. Current fields include `accession,id,gene_names,organism_name,length,
protein_name,go_id,xref_pdb`. Search supports TSV/JSON/FASTA/GFF/XLSX, not `tab`,
XML or plain text. Use `organism_id:9606` in queries. The removed
`searchUniProtId` helper is not available.

`retrieve(accession, frmt="json")` calls the legacy `/uniprot/{id}.{format}`
route, which was verified redirecting to `/uniprotkb/{id}.{format}`. JSON gives
one entry dictionary (`primaryAccession`, `organism.taxonId`); FASTA/TXT/XML
return text. `retrieve(..., frmt="tab")` is invalid.

`mapping(fr, to, query, polling_interval_seconds=3, max_waiting_time=100,
progress=True)` submits form fields `from`, `to`, `ids` to `POST /idmapping/run`,
polls `/idmapping/status/{jobId}`, follows results pagination, and returns
`{"results": [{"from": ..., "to": ...}], "failedIds": [...]}`. Timeout may
return `None`; a target may be a record rather than an ID. See
[identifier mapping](identifier_mapping.md). `valid_mapping` retrieves
`GET /configure/idmapping/fields`; use it to check a pair before submission.

The SDK's search pagination mixes `limit` and `size` and removes its `sort`
parameter before transmission. For small bounded lookups use `size=limit<=500`.
For a full search use `limit=None` with a supported page size and verify counts;
do not describe a bounded result as exhaustive or assume SDK `sort` is applied.

Sources: [SDK source](https://bioservices.readthedocs.io/en/main/_modules/bioservices/uniprot.html),
[live mapping configuration](https://rest.uniprot.org/configure/idmapping/fields).

### KEGG

Set `k.services.url = "https://rest.kegg.jp"` because 1.16.0 initializes HTTP.
`list(database, organism=None)` calls `/list/{database}[/{organism}]`;
`find(database, query, option=None)` calls `/find/{database}/{query}[/{option}]`.
Both return TSV strings. At review `/list/organism` returned HTTP 400 despite
being documented. This breaks `organism` assignment and `find`/`conv`/`link`
validation in 1.16.0. Prefer scoped requests through `k.services.http_get` when
this catalogue is unavailable; the bundled scripts demonstrate that workaround. `get(entries, option=None, parse=False)` calls
`/get/{entries}[/{option}]`; default output is flat-file text. `parse` returns a
dictionary. `lookfor_organism`/`lookfor_pathway` filter the downloaded lists;
`get_pathway_by_gene(gene, organism)` parses the gene's `PATHWAY` section into
an ID-to-name dictionary (or `None`), not a list.

`conv(target, source)` and `link(target, source)` call the respective REST
operations; the wrapper reduces them to a dictionary and can overwrite repeated
source rows. Preserve raw TSV when one-to-many relationships matter.
`parse_kgml_pathway(id)` retrieves `/get/{id}/kgml` and returns `entries` and
`relations`. A relation subtype is a separate row (`entry1`, `entry2`, `link`,
`name`, `value`); subtype-less relations have `name=None`. Nodes have `id`,
`name`, `type`, `gene_names`, and `link`. Local numeric node IDs are not gene IDs.

`pathway2sif(id, uniprot=False)` returns lists `[source, 1 or -1, target]` for
PPrel activation/inhibition between gene entries. It discards other relation
classes and group nodes. The default UniProt conversion selects the first gene
from multi-gene entries; use the explicit `False` form and review multiplicity.

Use <=3 requests/sec. `get` allows ten flat-file entries per call and one KGML
pathway. API access is limited to academic use; consult provider licensing for
other use. Sources: [REST manual](https://www.kegg.jp/kegg/rest/keggapi.html),
[access rules](https://www.kegg.jp/kegg/rest/), [KGML](https://www.kegg.jp/kegg/xml/docs/).

### QuickGO

Base: `https://www.ebi.ac.uk/QuickGO/services`.
`get_go_terms("GO:0003824")` calls `/ontology/go/terms/{ids}` and extracts the
`results` list. `go_search(query, limit=600, page=1)` calls `/ontology/go/search`
and also extracts a list, losing pagination metadata.
`Annotation(geneProductId="UniProtKB:P43403", includeFields="goName",
limit=100, page=1, ...)` calls `/annotation/search` and returns the full JSON
object with `numberOfHits`, `results`, and `pageInfo`. Increment `page` through
`pageInfo.total`; the SDK limits annotation page size to 100.

Annotation rows use `goId`, `goName`, `goAspect` (full names such as
`biological_process`), `qualifier`, `evidenceCode`, `reference`, and `taxonId`.
There is no `Term` method or `protein`, `format` argument to `Annotation`.
Do not reuse the stale SDK docstring's `limit=-1` advice: its code rejects it.
[Provider API](https://www.ebi.ac.uk/QuickGO/api/index.html),
[SDK source](https://bioservices.readthedocs.io/en/main/_modules/bioservices/quickgo.html).

### ChEBI, ChEMBL, and UniChem

| Client | Current methods and requests | Response and caveats |
| --- | --- | --- |
| ChEBI | `getCompleteEntity(id)` -> `GET https://www.ebi.ac.uk/chebi/backend/api/public/compound/{numeric_id}`; `getLiteEntity(search, maximumResults=...)` -> `GET /es_search/?term=...&size=...` | REST `ChebiEntity` dict-like wrapper retains aliases `chebiId`, `chebiAsciiName`, `formula`, `mass`. `getCompleteEntityByList(ids)` loops single requests. Lite search's `searchCategory` and `stars` arguments are ignored by this backend; never claim a filter was applied. |
| ChEMBL | Base `https://www.ebi.ac.uk/chembl/api/data`; `get_molecule("CHEMBL25")`, `get_target(id)`, `get_assay(...)`; `get_similarity(structure, similarity=80, limit=20, offset=0)`, `get_substructure(structure, ...)` | Single molecule is a dict; `molecule_properties` and `molecule_structures` may be null. Collection calls (`query=None`) return lists, may fetch 1,000 rows before trimming to `limit`, and expose `page_meta` on the client. `filters` is a string or list of `field=value` strings, not a dictionary. `get_assays` does not exist. `get_molecule_form` retrieves hierarchy/form relations, not full properties. |
| UniChem | `get_sources()` -> `GET https://www.ebi.ac.uk/unichem/api/v1/sources`; `get_compounds(compound, source_type)` -> `POST /api/v1/compounds` | JSON body has `compound`, `type` (`inchi`, `inchikey`, `uci`, or `sourceID`), and `sourceID`. Source names map through `source_ids`. Traverse `compounds[*].sources[*]` for `shortName`/`compoundId`; preserve all structures and source IDs. KEGG is not in the reviewed source catalogue. |

Sources: [ChEBI API](https://www.ebi.ac.uk/chebi/backend/api/docs/),
[ChEMBL API](https://www.ebi.ac.uk/chembl/api/data/docs),
[UniChem API](https://www.ebi.ac.uk/unichem/api/docs),
[SDK chemical clients](https://bioservices.readthedocs.io/en/main/references.html#chebi).

### BLAST and interaction resources

`NCBIblast` is the EMBL-EBI hosted NCBI BLAST program. Set
`services.url="https://www.ebi.ac.uk/Tools/services/rest/ncbiblast"`.
`get_parameters()` and `get_parameter_details(name)` query `/parameters` and
`/parameterdetails/{name}`; discover supported programs/databases. `run(...)`
submits form data to `/run` (program, sequence, email, stype, database) and returns
a job-ID string. `get_status` reads `/status/{id}`; `get_result_types` reads
`/resulttypes/{id}`; `get_result(id, kind)` reads `/result/{id}/{kind}`.
The SDK supports `out/error/sequence/ids/xml` retrieval types; check advertised
result types before choosing. Completed status is `FINISHED`; `FAILURE`, `ERROR`,
and `NOT_FOUND` terminate a bounded wait. `getStatus` and `getResult` are absent.
No live job was submitted. [Job Dispatcher guide](https://www.ebi.ac.uk/jdispatcher/docs/webservices/).

`PSICQUIC` is not exported by 1.16.0; no executable legacy PSICQUIC example is
supported here. These alternatives answer different scientific questions:

- `STRING.get_interaction_partners(ids, species=taxon_id, required_score=700,
  limit=10)` -> `https://string-db.org/api/json/interaction_partners`; list of
  edges with stable STRING IDs, names, combined and evidence-channel scores.
  `required_score` uses 0–1000; JSON scores use 0–1. Functional associations need
  not imply physical binding. Pin a versioned host for reproducible production
  use; this SDK builds URLs from `STRING._url`, not `services.url`, and bypasses
  transport timeout/rate controls. [STRING API](https://string-db.org/help/api/).
- `IntactComplex.search(query, first=0, number=10)` ->
  `https://www.ebi.ac.uk/intact/complex-ws/search/{query}`; JSON `elements`,
  `totalNumberOfResults`. `details(complex_ac)` uses `/details/{accession}`.
  Set its `services.url` to HTTPS. Complex membership is not pairwise evidence.
- `OmniPath.get_interactions(query)`/`get_ptms(query)` exist, but the 1.16.0
  path-style filter is unsafe: `/interactions/P43403` returned the full dataset
  in review. Use documented query parameters through its transport instead:

```python
from bioservices import OmniPath
op = OmniPath(verbose=False)
op.services.url = "https://omnipathdb.org"
rows = op.services.http_get("interactions", frmt="json", params={
    "partners": "P43403", "format": "json", "fields": "sources,references",
})
assert isinstance(rows, list)
assert all(row["source"] == "P43403" or row["target"] == "P43403" for row in rows)
```

For enzyme/substrate modifications use the `/enzsub` endpoint described in
[OmniPath's webservice guide](https://pypath.omnipathdb.org/webservice.html), not
the legacy `/ptms/{query}` route. Check evidence sources and direction separately.

## Additional documented clients

These signatures were checked in the SDK; representative reads were verified
where indicated. Examples not exercised end-to-end remain illustrative.

| Client | Correct SDK entry points | Service contract / review limitation |
| --- | --- | --- |
| HGNC | `search("symbol", "ZAP70")`, `fetch("symbol", "ZAP70")` | `https://rest.genenames.org/search/{field}/{query}` and `/fetch/{field}/{query}`; `response.docs` and `response.numFound`. First `fetch` argument is field, not output format. Configure HTTPS via `services.url`. |
| MyGeneInfo | `get_one_gene("7535")`, `get_genes(ids)`, `get_one_query(query, size=10, _from=0)`, `get_queries(query, scopes=..., species=...)` | `https://mygene.info/v3/gene/{id}`, GET/POST `/query`, POST `/gene`. Single gene gives a dict; query search gives `hits`/`total`; batch is a list. `getgene` and `querymany` belong to the separate mygene package. |
| PubChem | `get_compound_by_cid(2244)`, `get_compound_by_name("aspirin")`, `get_properties(2244, properties="MolecularFormula,MolecularWeight")` | `https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/{namespace}/{id}/.../JSON`; compound has `PC_Compounds`, properties have `PropertyTable.Properties`. `identifier` is the first property-method argument; no `get_compounds` method. |
| Reactome | `search_query("ZAP70")`, `get_pathway_containedEvents("R-HSA-5673001")`, `get_mapping_identifier_pathways("UniProt", "P43403")` | `https://reactome.org/ContentService/search/query?query=...`, `/data/pathway/{id}/containedEvents`, `/data/mapping/{resource}/{id}/pathways`. Search returns grouped `results` plus counts; event/mapping results are lists. No `search_pathway`/`get_pathway_by_id` methods. Search wrapper lacks page controls; use provider API for complete pagination. |
| BioMart | `datasets("ENSEMBL_MART_ENSEMBL")`, `attributes("hsapiens_gene_ensembl")`, `query(xml)` | `/biomart/martservice`: GET `type=datasets&mart=...`, GET `type=attributes&dataset=...`; POST form `query=<XML>`. `datasets` takes a mart name, not a dataset. The reviewed Ensembl host redirected to an archive and returned an HTML service-unavailable page with HTTP 200; inspect body, pin a usable host/release before analysis. |
| ArrayExpress | `search(query, page=1, page_size=20)`, `get_study(accession)`, `get_files(accession)` | BioStudies `https://www.ebi.ac.uk/biostudies/api/v1/search?collection=arrayexpress&query=...`; `/studies/{accession}`. Search has `hits`, `totalHits`, `isTotalHitsExact`, paging fields; study has nested sections. `queryExperiments(keywords="...")` is a compatibility alias, not positional keywords. Large BioStudies searches support cursor pagination; this wrapper exposes only page numbers. |
| ENA | `get_data("FN433596.1", "fasta")` | `/ena/browser/api/{format}/{accession}`; FASTA is text. No `search_data`/`retrieve_data` methods. `get_data` in 1.16.0 ignores optional range/header/download arguments: do not rely on them. Search requires ENA Portal API, not this browser retrieval wrapper. |
| PDB | `search(query, request_options=..., return_type="entry")` | POST JSON to `https://search.rcsb.org/rcsbsearch/v2/query`; `result_set[*].identifier`, `total_count`. Provide query tree and return_type; paginate using `request_options.paginate`. No `get_file` method; structure downloads are a separate RCSB service. |
| Pfam | Do not use the legacy `Pfam` wrapper for new work | Its only data method `get_protein` still targets retired `pfam.xfam.org`. `searchSequence`/`getPfamEntry` do not exist. Use current InterPro API or BioServices `InterPro`; Pfam entries are an InterPro member database. |
| BioModels | `get_model(id)`, `get_model_files(id)`, `get_model_download(id, filename=...)` | SDK base `https://www.ebi.ac.uk/biomodels` redirects to `https://www.biomodels.org`. `/{id}?format=json` returns metadata, `/model/files/{id}` lists files, `/model/download/{id}?filename=...` downloads content. Inspect model files before choosing SBML; `get_model` is not SBML text. |
| COG | `get_cog_definition_by_cog_id("COG0001")` | `https://www.ncbi.nlm.nih.gov/research/cog/api/cogdef/?cog=COG0001`; JSON `count,next,previous,results`. Other list helpers may auto-page when `page=None`; verify scope before requesting whole datasets. |
| BiGG | `models` property, `get_model("e_coli_core")` | `https://bigg.ucsd.edu/api/v2/models`; wrapper extracts `results` for `models`. `/models/{id}` returns metadata, not the metabolic model file. Use `download` for the file. No `list_models` method. |

References for these clients: [SDK methods and linked implementation](https://bioservices.readthedocs.io/en/main/references.html),
[HGNC REST](https://www.genenames.org/help/rest/),
[MyGene API](https://docs.mygene.info/en/latest/doc/query_service.html),
[PubChem PUG REST](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest),
[Reactome Content Service](https://reactome.org/ContentService/),
[BioStudies API](https://www.ebi.ac.uk/biostudies/help#api),
[RCSB Search API](https://search.rcsb.org/),
[InterPro API](https://www.ebi.ac.uk/interpro/api/),
[Pfam transition](https://www.ebi.ac.uk/training/events/finding-pfam-protein-families-data-interpro-website/).

## Transport behavior

For composed wrappers use `client.services.TIMEOUT`, `client.services.url`, and
`client.services.requests_per_sec`; direct REST subclasses such as ChEBI expose
those properties directly. `cache=True` is a constructor option where supported;
the transport property is `CACHING`, not `CACHE`. No universal `DELAY` attribute
exists. Inspect type and shape before treating a truthy integer HTTP status as
valid data; HTML at status 200 is also not a successful scientific response.

````

<a id="resource-8fc025580d83cc6c"></a>

### `references/workflow_patterns.md`

<!-- embedded-resource: {"path":"references/workflow_patterns.md","encoding":"utf-8","bytes":8136,"sha256":"99bfa77835f255ba2d8c490cbf183d6c98954405657e6992baf8f87534a675cf"} -->
````markdown
# BioServices workflow patterns

These workflows target 1.16.0. Core public lookups were smoke-tested on
2026-09-30; BLAST submission and exhaustive organism-wide analyses remain
illustrative. Record the query, database release and retrieval date for every
export. See [service contracts](services_reference.md) for endpoint details.

## Protein characterization

1. Use a stable UniProt accession where possible. A broad free-text query can
   return multiple species, isoforms, fragments, or similarly named proteins.
2. Retrieve the entry JSON and FASTA. Use `primaryAccession` and
   `organism.taxonId` in downstream requests, and check the sequence header.
3. Map UniProt to KEGG using `results[*].from/to`, preserving all gene mappings.
   `get_pathway_by_gene` returns a dictionary of pathway IDs to names.
4. Retrieve QuickGO annotation JSON across every `pageInfo.total` page. Keep
   evidence and qualifiers in a raw export; separately summarize distinct terms.
5. Use STRING with the verified taxon for associations. Preserve evidence-channel
   scores and distinguish physical evidence from the default functional network.
6. Submit EMBL-EBI BLAST only if sequence comparison is needed and an actual
   contact address is available. Poll to a deadline; save the job ID and retrieve
   only after `FINISHED`.

```bash
python scripts/protein_analysis_workflow.py P43403 --skip-blast
# Optional job submission, illustrative (uses your real contact address):
export NCBI_EMAIL=you@lab.org
python scripts/protein_analysis_workflow.py P43403
```

The script reports console summaries. It is not a durable raw-data archive.
The QuickGO summary excludes NOT-qualified annotations and deduplicates GO IDs;
it must not be treated as an annotation evidence table or enrichment result.
The helper bounds pagination to 1,000 pages and rejects malformed or changing
page metadata instead of returning a partial summary. A pagination error requires
rerunning the query; the function returns no partial result.
The search fallback uses the first displayed hit, so pass a verified accession
for unattended work. PSICQUIC is absent in the targeted release.

## Annotation table with pandas and Biopython

```python
from io import StringIO
import pandas as pd
from Bio import SeqIO
from bioservices import UniProt

u = UniProt(verbose=False)
tsv = u.search("gene_exact:ZAP70 AND organism_id:9606 AND reviewed:true",
               frmt="tsv", columns="accession,gene_names,length,organism_name",
               size=5, limit=5)
if not isinstance(tsv, str):
    raise RuntimeError("Search failed")
table = pd.read_csv(StringIO(tsv), sep="\t")
print(table)
fasta = u.retrieve("P43403", frmt="fasta")
if not isinstance(fasta, str) or not fasta.startswith(">"):
    raise RuntimeError("Sequence retrieval failed")
record = SeqIO.read(StringIO(fasta), "fasta")
assert len(record.seq) > 0
print(record.id, len(record.seq))
```

`size=limit` avoids the 1.16.0 pagination mismatch for a bounded query. A query
that reaches its limit may be incomplete; preserve that fact in reports.

## KEGG pathway export

```bash
python scripts/pathway_analysis.py hsa output_directory/ --limit 2
```

The script produces a CSV summary, combined SIF, and per-pathway relation CSVs.
The summary labels are `Num_Entries` and `Num_Relation_Records`: entries include
compounds, groups, and linked maps; multiple subtypes expand one relation into
multiple rows. Counts summed across pathways are not counts of unique genes.
The combined SIF uses `pathway#local_entry_id`; look up biological identifiers
through the corresponding KGML entry `name`, retaining multi-gene/group semantics.

For a small inspection:

```python
from bioservices import KEGG
k = KEGG(verbose=False)
k.services.url = "https://rest.kegg.jp"
ids = [line.split("\t", 1)[0] for line in
       k.services.http_get("list/pathway/hsa", frmt="txt").splitlines()]
kgml = k.parse_kgml_pathway("hsa04660")
entries = {entry["id"]: entry for entry in kgml["entries"]}
for relation in kgml["relations"][:5]:
    print(relation["link"], relation["name"],
          entries[relation["entry1"]]["name"], entries[relation["entry2"]]["name"])
```

Some pathways lack KGML. Report skipped pathways instead of implying full
coverage. `pathway2sif(..., uniprot=False)` is a smaller activation/inhibition
projection; its output is not equivalent to all KGML relations.

## Compound identity before property joins

```bash
python scripts/compound_cross_reference.py Geldanamycin --output compound_report.txt
```

The script requires a unique exact KEGG name/synonym match, or a sole search hit. It retrieves the flat-file
entry and preserves all ChEBI cross-references. A unique ChEBI candidate can be
queried through UniChem; a unique resulting ChEMBL ID permits a molecule lookup.
The report retains unresolved ChEBI candidates. Its optional ChEBI/ChEMBL detail
lookups are console output, not a complete property archive.

Names and cross-references alone do not prove the intended stereochemistry or
salt form. Review structural identity before downstream scientific use. ChEBI
uses its REST API in 1.16.0; `getCompleteEntity` returns a dict-like entity with
legacy attribute aliases. ChEMBL's molecule properties and structures can be null.
A failed request must not become a claim that no chemical mapping exists.

## Batch mapping

```bash
python scripts/batch_id_converter.py ids.txt --from UniProtKB_AC-ID --to KEGG \
    --chunk-size 100 --delay 0.5 --save-failed -o mapping.csv
```

The input is one ID per line; blank lines and `#` comments are ignored. The
converter normalizes current UniProt response envelopes and produces one row per
unique source with semicolon-separated target IDs. `Success`, `Unmapped` and
`Failed` are different states. Individual retries after batch failure are bounded
by the input list; do not repeatedly rerun large failed batches during outages.
See [mapping guide](identifier_mapping.md) for target-record handling.

## Association network with stable identifiers

This small export pattern is illustrative; choose species and evidence settings
for the study, and record the STRING version before publication.

```python
from bioservices import STRING
import networkx as nx

client = STRING(verbose=False)
version = client.get_version()
rows = client.get_interactions(["P43403", "P06239", "O43561"], species=9606,
                               required_score=700, network_type="functional",
                               caller_identity="single-file-agent-collection-bioservices")
if not isinstance(rows, list):
    raise RuntimeError("STRING request failed")
network = nx.Graph()
for row in rows:
    network.add_edge(row["stringId_A"], row["stringId_B"], score=row["score"])
network.graph["string_version"] = str(version.get("string_version", "unknown"))
nx.write_gml(network, "protein_network.gml")
```

Do not substitute gene-name aliases for stable IDs when merging networks.
STRING scores are association confidence, not effect sizes; an undirected graph
cannot encode causal direction. An absent edge can reflect thresholds or coverage.

## Comparing organisms

Retrieve `/list/pathway/{organism}` through the KEGG transport and inspect
pathway names. The SDK's organism setter and `lookfor_pathway` depend on the
organism catalogue, which returned HTTP 400 in review. A missing keyword match does not establish biological
absence, and similarly named pathways are not evidence of orthology. Compare
explicit pathway/ortholog identifiers and annotation coverage before conclusions.

## Failures and provenance

BioServices may return `None`, integer-like HTTP errors, HTML, strings, lists or
dictionaries. Validate the expected shape before counting or parsing. Persist raw
responses and unresolved IDs separately from derived summaries when the work
will be reused. Configure the actual transport's timeout (`client.services.TIMEOUT`
for composed clients), preserve release information, and obey each provider's
rate and access rules. The STRING wrapper bypasses those shared controls in
1.16.0; its request timeout must be bounded by the surrounding application.

````

<a id="resource-a1e613587e9c2fde"></a>

### `scripts/batch_id_converter.py`

<!-- embedded-resource: {"path":"scripts/batch_id_converter.py","encoding":"utf-8","bytes":11599,"sha256":"1ad67f3a083ba39f95eb72b5e3bbc2d46a642a8ce7997d953059c86f3c98d869"} -->
````python
#!/usr/bin/env python3
"""
Batch Identifier Converter

This script converts multiple identifiers between biological databases
using UniProt's mapping service. Supports batch processing with
automatic chunking and error handling.

Usage:
    python batch_id_converter.py INPUT_FILE --from DB1 --to DB2 [options]

Examples:
    python batch_id_converter.py uniprot_ids.txt --from UniProtKB_AC-ID --to KEGG
    python batch_id_converter.py gene_ids.txt --from GeneID --to UniProtKB --output mapping.csv
    python batch_id_converter.py ids.txt --from UniProtKB_AC-ID --to Ensembl --chunk-size 50

Input file format:
    One identifier per line (plain text)

Common database codes:
    UniProtKB_AC-ID  - UniProt accession/ID
    KEGG             - KEGG gene IDs
    GeneID           - NCBI Gene (Entrez) IDs
    Ensembl          - Ensembl gene IDs
    Ensembl_Protein  - Ensembl protein IDs
    RefSeq_Protein   - RefSeq protein IDs
    PDB              - Protein Data Bank IDs
    HGNC             - HGNC identifiers (not gene symbols)
"""

import sys
import argparse
import csv
import time
from pathlib import Path
from bioservices import UniProt


# Common database code mappings
DATABASE_CODES = {
    'uniprot': 'UniProtKB_AC-ID',
    'uniprotkb': 'UniProtKB_AC-ID',
    'kegg': 'KEGG',
    'geneid': 'GeneID',
    'entrez': 'GeneID',
    'ensembl': 'Ensembl',
    'ensembl_protein': 'Ensembl_Protein',
    'ensembl_transcript': 'Ensembl_Transcript',
    'refseq': 'RefSeq_Protein',
    'refseq_protein': 'RefSeq_Protein',
    'pdb': 'PDB',
    'hgnc': 'HGNC',
    'mgi': 'MGI',
    'reactome': 'Reactome',
    'string': 'STRING',
    'biogrid': 'BioGRID'
}


def normalize_database_code(code, target=False):
    """Normalize database code to official format."""
    if target and code.lower() in {"uniprot", "uniprotkb"}:
        return "UniProtKB"
    # Try exact match first
    if code in DATABASE_CODES.values():
        return code

    # Try lowercase lookup
    lowercase = code.lower()
    if lowercase in DATABASE_CODES:
        return DATABASE_CODES[lowercase]

    # Return as-is if not found (may still be valid)
    return code


def read_ids_from_file(filename):
    """Read identifiers from file (one per line)."""
    print(f"Reading identifiers from {filename}...")

    ids = []
    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                ids.append(line)

    print(f"[OK] Read {len(ids)} identifier(s)")

    return ids


def mapping_to_lists(response):
    """Normalize the 1.16 mapping envelope without losing one-to-many matches.

    UniProtKB targets are records; KEGG and many other targets are strings.
    A missing/invalid envelope is a service failure, not an unmapped result.
    """
    if not isinstance(response, dict) or not ({"results", "failedIds"} & response.keys()):
        raise ValueError("UniProt mapping did not return results/failedIds")
    mapping = {}
    for row in response.get("results", []):
        source, target = row["from"], row["to"]
        if isinstance(target, dict):
            target = target.get("primaryAccession") or target.get("uniParcId") or target.get("id")
        if not isinstance(source, str) or not isinstance(target, str) or not target:
            raise ValueError("Unsupported mapping record; preserve and inspect the raw response")
        values = mapping.setdefault(source, [])
        if target not in values:
            values.append(target)
    for identifier in response.get("failedIds", []):
        mapping.setdefault(identifier, [])
    return mapping


def batch_convert(ids, from_db, to_db, chunk_size=100, delay=0.5):
    """Return mapping and unresolved IDs; [] means explicitly unmapped, None failed."""
    if chunk_size < 1 or chunk_size > 100000 or delay < 0:
        raise ValueError("chunk_size must be 1..100000 and delay nonnegative")
    u = UniProt(verbose=False)
    all_results = {}
    for i in range(0, len(ids), chunk_size):
        chunk = ids[i:i + chunk_size]
        try:
            result = mapping_to_lists(u.mapping(fr=from_db, to=to_db, query=",".join(chunk)))
            all_results.update({identifier: result.get(identifier) for identifier in chunk})
        except Exception as error:
            print(f"[FAIL] Batch lookup: {error}; retrying individual identifiers")
            for identifier in chunk:
                try:
                    result = mapping_to_lists(u.mapping(fr=from_db, to=to_db, query=identifier))
                    all_results[identifier] = result.get(identifier)
                except Exception as retry_error:
                    print(f"[FAIL] {identifier}: {retry_error}")
                    all_results[identifier] = None
                if delay:
                    time.sleep(delay)
        if delay and i + chunk_size < len(ids):
            time.sleep(delay)
    failed_ids = [identifier for identifier in dict.fromkeys(ids) if not all_results.get(identifier)]
    print(f"[OK] Mapped {sum(bool(v) for v in all_results.values())}/{len(all_results)} unique IDs")
    return all_results, failed_ids


def save_mapping_csv(mapping, output_file, from_db, to_db):
    """Save mapping results to CSV."""
    print(f"\nSaving results to {output_file}...")

    with open(output_file, 'w', newline='') as f:
        writer = csv.writer(f)

        # Header
        writer.writerow(['Source_ID', 'Source_DB', 'Target_IDs', 'Target_DB', 'Mapping_Status'])

        # Data
        for source_id, target_ids in sorted(mapping.items()):
            if target_ids:
                target_str = ";".join(target_ids)
                status = "Success"
            else:
                target_str = ""
                status = "Unmapped" if target_ids == [] else "Failed"

            writer.writerow([source_id, from_db, target_str, to_db, status])

    print(f"[OK] Results saved")


def save_failed_ids(failed_ids, output_file):
    """Save failed IDs to file."""
    if not failed_ids:
        return

    print(f"\nSaving failed IDs to {output_file}...")

    with open(output_file, 'w') as f:
        for id_ in failed_ids:
            f.write(f"{id_}\n")

    print(f"[OK] Saved {len(failed_ids)} failed ID(s)")


def print_mapping_summary(mapping, from_db, to_db):
    """Print summary of mapping results."""
    print(f"\n{'='*70}")
    print("MAPPING SUMMARY")
    print(f"{'='*70}")

    total = len(mapping)
    mapped = len([v for v in mapping.values() if v])
    failed = total - mapped

    print(f"\nSource database: {from_db}")
    print(f"Target database: {to_db}")
    print(f"\nTotal identifiers: {total}")
    print(f"Successfully mapped: {mapped} ({mapped/total*100 if total else 0:.1f}%)")
    print(f"Failed to map: {failed} ({failed/total*100 if total else 0:.1f}%)")

    # Show some examples
    if mapped > 0:
        print(f"\nExample mappings (first 5):")
        count = 0
        for source_id, target_ids in mapping.items():
            if target_ids:
                target_str = ", ".join(target_ids[:3])
                if len(target_ids) > 3:
                    target_str += f" ... +{len(target_ids)-3} more"
                print(f"  {source_id} -> {target_str}")
                count += 1
                if count >= 5:
                    break

    # Show multiple mapping statistics
    multiple_mappings = [v for v in mapping.values() if v and len(v) > 1]
    if multiple_mappings:
        print(f"\nMultiple target mappings: {len(multiple_mappings)} ID(s)")
        print(f"  (These source IDs map to multiple target IDs)")

    print(f"{'='*70}")


def list_common_databases():
    """Print list of common database codes."""
    print("\nCommon Database Codes:")
    print("-" * 70)
    print(f"{'Alias':<20} {'Official Code':<30}")
    print("-" * 70)

    for alias, code in sorted(DATABASE_CODES.items()):
        if alias != code.lower():
            print(f"{alias:<20} {code:<30}")

    print("-" * 70)
    print("\nNote: Many other database codes are supported.")
    print("See UniProt documentation for complete list.")


def main():
    """Main conversion workflow."""
    parser = argparse.ArgumentParser(
        description="Batch convert biological identifiers between databases",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python batch_id_converter.py uniprot_ids.txt --from UniProtKB_AC-ID --to KEGG
  python batch_id_converter.py ids.txt --from GeneID --to UniProtKB -o mapping.csv
  python batch_id_converter.py ids.txt --from uniprot --to ensembl --chunk-size 50

Common database codes:
  UniProtKB_AC-ID, KEGG, GeneID, Ensembl, Ensembl_Protein,
  RefSeq_Protein, PDB, HGNC, Reactome

Use --list-databases to see all supported aliases.
        """
    )
    parser.add_argument("input_file", nargs="?", help="Input file with IDs (one per line)")
    parser.add_argument("--from", dest="from_db",
                       help="Source database code")
    parser.add_argument("--to", dest="to_db",
                       help="Target database code")
    parser.add_argument("-o", "--output", default=None,
                       help="Output CSV file (default: mapping_results.csv)")
    parser.add_argument("--chunk-size", type=int, default=100,
                       help="Number of IDs per batch (default: 100)")
    parser.add_argument("--delay", type=float, default=0.5,
                       help="Delay between batches in seconds (default: 0.5)")
    parser.add_argument("--save-failed", action="store_true",
                       help="Save failed IDs to separate file")
    parser.add_argument("--list-databases", action="store_true",
                       help="List common database codes and exit")

    args = parser.parse_args()

    # List databases and exit
    if args.list_databases:
        list_common_databases()
        sys.exit(0)

    if not args.input_file or not args.from_db or not args.to_db:
        parser.error("input_file, --from and --to are required unless --list-databases is used")
    if not 1 <= args.chunk_size <= 100000 or args.delay < 0:
        parser.error("--chunk-size must be 1..100000 and --delay nonnegative")

    print("=" * 70)
    print("BIOSERVICES: Batch Identifier Converter")
    print("=" * 70)

    # Normalize database codes
    from_db = normalize_database_code(args.from_db)
    to_db = normalize_database_code(args.to_db, target=True)

    if from_db != args.from_db:
        print(f"\nNote: Normalized '{args.from_db}' -> '{from_db}'")
    if to_db != args.to_db:
        print(f"Note: Normalized '{args.to_db}' -> '{to_db}'")

    # Read input IDs
    try:
        ids = read_ids_from_file(args.input_file)
    except Exception as e:
        print(f"\n[FAIL] Error reading input file: {e}")
        sys.exit(1)

    if not ids:
        print("\n[FAIL] No IDs found in input file")
        sys.exit(1)

    # Perform conversion
    mapping, failed_ids = batch_convert(
        ids,
        from_db,
        to_db,
        chunk_size=args.chunk_size,
        delay=args.delay
    )

    # Print summary
    print_mapping_summary(mapping, from_db, to_db)

    # Save results
    output_file = args.output or "mapping_results.csv"
    save_mapping_csv(mapping, output_file, from_db, to_db)

    # Save failed IDs if requested
    if args.save_failed and failed_ids:
        failed_file = str(Path(output_file).with_name(Path(output_file).stem + "_failed.txt"))
        save_failed_ids(failed_ids, failed_file)

    print(f"\n[OK] Done!")


if __name__ == "__main__":
    main()

````

<a id="resource-b95ea852d2240108"></a>

### `scripts/compound_cross_reference.py`

<!-- embedded-resource: {"path":"scripts/compound_cross_reference.py","encoding":"utf-8","bytes":14175,"sha256":"0425079cb5d26570ddb1fd17bd9cd689e357aeddc8a14a36984cd5bcf3d2507e"} -->
````python
#!/usr/bin/env python3
"""
Compound Cross-Database Search

This script searches for a compound by name and retrieves identifiers
from multiple databases:
- KEGG Compound
- ChEBI
- ChEMBL (via UniChem)
- Basic compound properties

Usage:
    python compound_cross_reference.py COMPOUND_NAME [--output FILE]

Examples:
    python compound_cross_reference.py Geldanamycin
    python compound_cross_reference.py "Adenosine triphosphate"
    python compound_cross_reference.py Aspirin --output aspirin_info.txt
"""

import sys
import argparse
from urllib.parse import quote
from bioservices import KEGG, UniChem, ChEBI, ChEMBL


def search_kegg_compound(compound_name):
    """Search KEGG for compound by name."""
    print(f"\n{'='*70}")
    print("STEP 1: KEGG Compound Search")
    print(f"{'='*70}")

    k = KEGG()
    k.services.url = "https://rest.kegg.jp"

    print(f"Searching KEGG for: {compound_name}")

    try:
        results = k.services.http_get("find/compound/" + quote(compound_name, safe=""), frmt="txt")

        if not isinstance(results, str):
            raise ValueError(f"KEGG search failed: {results!r}")
        if not results.strip():
            print(f"[FAIL] No results found in KEGG")
            return k, None

        # Parse results
        lines = results.strip().split("\n")
        print(f"[OK] Found {len(lines)} result(s):\n")

        for i, line in enumerate(lines[:5], 1):
            parts = line.split("\t")
            kegg_id = parts[0]
            description = parts[1] if len(parts) > 1 else "No description"
            print(f"  {i}. {kegg_id}: {description}")

        exact_matches = [line for line in lines if len(line.split("\t", 1)) == 2
                         and compound_name.casefold() in {
                             name.strip().casefold() for name in line.split("\t", 1)[1].split(";")}]
        if len(exact_matches) == 1:
            lines = exact_matches
        if len(lines) > 1:
            print("[SKIP] Ambiguous compound name; refine the query before mapping")
            return k, None

        # Use the unique result
        first_result = lines[0].split("\t")
        kegg_id = first_result[0].replace("cpd:", "")

        print(f"\nUsing: {kegg_id}")

        return k, kegg_id

    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return k, None


def get_kegg_info(kegg, kegg_id):
    """Retrieve detailed KEGG compound information."""
    print(f"\n{'='*70}")
    print("STEP 2: KEGG Compound Details")
    print(f"{'='*70}")

    try:
        print(f"Retrieving KEGG entry for {kegg_id}...")

        entry = kegg.get(f"cpd:{kegg_id}")

        if not entry:
            print("[FAIL] Failed to retrieve entry")
            return None

        # Parse entry
        compound_info = {
            'kegg_id': kegg_id,
            'name': None,
            'formula': None,
            'exact_mass': None,
            'mol_weight': None,
            'chebi_id': None,
            'chebi_ids': [],
            'pathways': []
        }

        current_section = None

        for line in entry.split("\n"):
            # KEGG field names start in column 1 and their continuation lines are
            # indented. A new field therefore ends any multi-line section --
            # without this reset, the indented DBLINKS lines that follow PATHWAY
            # would be collected as pathways.
            if line and not line.startswith(" "):
                current_section = None

            if line.startswith("NAME"):
                compound_info['name'] = line.replace("NAME", "").strip().rstrip(";")

            elif line.startswith("FORMULA"):
                compound_info['formula'] = line.replace("FORMULA", "").strip()

            elif line.startswith("EXACT_MASS"):
                compound_info['exact_mass'] = line.replace("EXACT_MASS", "").strip()

            elif line.startswith("MOL_WEIGHT"):
                compound_info['mol_weight'] = line.replace("MOL_WEIGHT", "").strip()

            elif "ChEBI:" in line:
                parts = line.split("ChEBI:")
                if len(parts) > 1:
                    for identifier in parts[1].strip().split():
                        if identifier not in compound_info['chebi_ids']:
                            compound_info['chebi_ids'].append(identifier)

            elif line.startswith("PATHWAY"):
                current_section = "pathway"
                pathway = line.replace("PATHWAY", "").strip()
                if pathway:
                    compound_info['pathways'].append(pathway)

            elif current_section == "pathway" and line.startswith("            "):
                pathway = line.strip()
                if pathway:
                    compound_info['pathways'].append(pathway)

            elif line.startswith(" ") and not line.startswith("            "):
                current_section = None

        # A KEGG entry can link distinct protonation or structural forms.
        # Preserve every candidate; the legacy singular field is unique only.
        if len(compound_info['chebi_ids']) == 1:
            compound_info['chebi_id'] = compound_info['chebi_ids'][0]
        elif compound_info['chebi_ids']:
            print("[SKIP] Multiple ChEBI cross-references; review structures before mapping: "
                  + ", ".join(compound_info['chebi_ids']))

        # Display information
        print(f"\n[OK] KEGG Compound Information:")
        print(f"  ID: {compound_info['kegg_id']}")
        print(f"  Name: {compound_info['name']}")
        print(f"  Formula: {compound_info['formula']}")
        print(f"  Exact Mass: {compound_info['exact_mass']}")
        print(f"  Molecular Weight: {compound_info['mol_weight']}")

        if compound_info['chebi_id']:
            print(f"  ChEBI ID: {compound_info['chebi_id']}")

        if compound_info['pathways']:
            print(f"  Pathways: {len(compound_info['pathways'])} found")

        return compound_info

    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return None


def get_chembl_id(kegg_id, chebi_id=None):
    """Resolve a KEGG entry's ChEBI cross-reference with UniChem 2.

    KEGG is not a supported UniChem 2 source. Preserve the original KEGG ID
    for provenance and use only the ChEBI ID recorded in that KEGG entry.
    """
    print(f"\n{'='*70}")
    print("STEP 3: ChEMBL Mapping (via UniChem)")
    print(f"{'='*70}")
    if not chebi_id:
        print(f"[SKIP] KEGG:{kegg_id} has no unique ChEBI cross-reference; mapping unavailable")
        return None
    chebi_id = str(chebi_id)
    if not chebi_id.startswith("CHEBI:"):
        chebi_id = f"CHEBI:{chebi_id}"
    try:
        response = UniChem().get_compounds(chebi_id, "chebi")
        identifiers = sorted({
            source["compoundId"]
            for match in response.get("compounds", [])
            for source in match.get("sources", [])
            if source.get("shortName") == "chembl" and source.get("compoundId")
        })
        if len(identifiers) == 1:
            print(f"[OK] {chebi_id} -> ChEMBL ID: {identifiers[0]}")
            return identifiers[0]
        if identifiers:
            print(f"[SKIP] Ambiguous ChEMBL mappings: {', '.join(identifiers)}; review structures")
        else:
            print("[SKIP] No ChEMBL mapping returned; this does not prove absence")
    except Exception as error:
        print(f"[FAIL] UniChem lookup failed: {error}")
    return None


def get_chebi_info(chebi_id):
    """Retrieve ChEBI compound information."""
    print(f"\n{'='*70}")
    print("STEP 4: ChEBI Details")
    print(f"{'='*70}")

    if not chebi_id:
        print("[SKIP] No ChEBI ID available")
        return None

    try:
        c = ChEBI()

        print(f"Retrieving ChEBI entry for {chebi_id}...")

        # Ensure proper format
        if not chebi_id.startswith("CHEBI:"):
            chebi_id = f"CHEBI:{chebi_id}"

        entity = c.getCompleteEntity(chebi_id)

        if entity:
            print(f"\n[OK] ChEBI Information:")
            print(f"  ID: {entity.chebiId}")
            print(f"  Name: {entity.chebiAsciiName}")

            if hasattr(entity, 'formula') and entity.formula:
                print(f"  Formula: {entity.formula}")

            if hasattr(entity, 'mass') and entity.mass:
                print(f"  Mass: {entity.mass}")

            if hasattr(entity, 'charge') and entity.charge:
                print(f"  Charge: {entity.charge}")

            return {
                'chebi_id': entity.chebiId,
                'name': entity.chebiAsciiName,
                'formula': entity.formula if hasattr(entity, 'formula') else None,
                'mass': entity.mass if hasattr(entity, 'mass') else None
            }
        else:
            print("[FAIL] Failed to retrieve ChEBI entry")
            return None

    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return None


def get_chembl_info(chembl_id):
    """Retrieve ChEMBL compound information."""
    print(f"\n{'='*70}")
    print("STEP 5: ChEMBL Details")
    print(f"{'='*70}")

    if not chembl_id:
        print("[SKIP] No ChEMBL ID available")
        return None

    try:
        c = ChEMBL()

        print(f"Retrieving ChEMBL entry for {chembl_id}...")

        # `get_compound_by_chemblId` was a pre-1.6 name; current releases expose
        # the same lookup as `get_molecule`.
        compound = c.get_molecule(chembl_id)

        if compound:
            print(f"\n[OK] ChEMBL Information:")
            print(f"  ID: {chembl_id}")

            if 'pref_name' in compound and compound['pref_name']:
                print(f"  Preferred Name: {compound['pref_name']}")

            if 'molecule_properties' in compound:
                props = compound['molecule_properties'] or {}

                if 'full_mwt' in props:
                    print(f"  Molecular Weight: {props['full_mwt']}")

                if 'alogp' in props:
                    print(f"  LogP: {props['alogp']}")

                if 'hba' in props:
                    print(f"  H-Bond Acceptors: {props['hba']}")

                if 'hbd' in props:
                    print(f"  H-Bond Donors: {props['hbd']}")

            if 'molecule_structures' in compound:
                structs = compound['molecule_structures'] or {}

                if isinstance(structs.get('canonical_smiles'), str):
                    smiles = structs['canonical_smiles']
                    print(f"  SMILES: {smiles[:60]}{'...' if len(smiles) > 60 else ''}")

            return compound
        else:
            print("[FAIL] Failed to retrieve ChEMBL entry")
            return None

    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return None


def save_results(compound_name, kegg_info, chembl_id, output_file):
    """Save results to file."""
    print(f"\n{'='*70}")
    print(f"Saving results to {output_file}")
    print(f"{'='*70}")

    with open(output_file, 'w') as f:
        f.write("=" * 70 + "\n")
        f.write(f"Compound Cross-Reference Report: {compound_name}\n")
        f.write("=" * 70 + "\n\n")

        # KEGG information
        if kegg_info:
            f.write("KEGG Compound\n")
            f.write("-" * 70 + "\n")
            f.write(f"ID: {kegg_info['kegg_id']}\n")
            f.write(f"Name: {kegg_info['name']}\n")
            f.write(f"Formula: {kegg_info['formula']}\n")
            f.write(f"Exact Mass: {kegg_info['exact_mass']}\n")
            f.write(f"Molecular Weight: {kegg_info['mol_weight']}\n")
            f.write(f"Pathways: {len(kegg_info['pathways'])} found\n")
            f.write("\n")

        # Database IDs
        f.write("Cross-Database Identifiers\n")
        f.write("-" * 70 + "\n")
        if kegg_info:
            f.write(f"KEGG: {kegg_info['kegg_id']}\n")
            if kegg_info['chebi_id']:
                f.write(f"ChEBI: {kegg_info['chebi_id']}\n")
            elif kegg_info.get('chebi_ids'):
                f.write("ChEBI candidates (unresolved): "
                        + ", ".join(kegg_info['chebi_ids']) + "\n")
        if chembl_id:
            f.write(f"ChEMBL: {chembl_id}\n")
        f.write("\n")

    print(f"[OK] Results saved")


def main():
    """Main workflow."""
    parser = argparse.ArgumentParser(
        description="Search compound across multiple databases",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python compound_cross_reference.py Geldanamycin
  python compound_cross_reference.py "Adenosine triphosphate"
  python compound_cross_reference.py Aspirin --output aspirin_info.txt
        """
    )
    parser.add_argument("compound", help="Compound name to search")
    parser.add_argument("--output", default=None,
                       help="Output file for results (optional)")

    args = parser.parse_args()

    print("=" * 70)
    print("BIOSERVICES: Compound Cross-Database Search")
    print("=" * 70)

    # Step 1: Search KEGG
    kegg, kegg_id = search_kegg_compound(args.compound)
    if not kegg_id:
        print("\n[FAIL] Failed to find compound. Exiting.")
        sys.exit(1)

    # Step 2: Get KEGG details
    kegg_info = get_kegg_info(kegg, kegg_id)

    # Step 3: Map to ChEMBL
    chembl_id = get_chembl_id(kegg_id, (kegg_info or {}).get("chebi_id"))

    # Step 4: Get ChEBI details
    chebi_info = None
    if kegg_info and kegg_info['chebi_id']:
        chebi_info = get_chebi_info(kegg_info['chebi_id'])

    # Step 5: Get ChEMBL details
    chembl_info = None
    if chembl_id:
        chembl_info = get_chembl_info(chembl_id)

    # Summary
    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    print(f"  Compound: {args.compound}")
    if kegg_info:
        print(f"  KEGG ID: {kegg_info['kegg_id']}")
        if kegg_info['chebi_id']:
            print(f"  ChEBI ID: {kegg_info['chebi_id']}")
    if chembl_id:
        print(f"  ChEMBL ID: {chembl_id}")
    print(f"{'='*70}")

    # Save to file if requested
    if args.output:
        save_results(args.compound, kegg_info, chembl_id, args.output)


if __name__ == "__main__":
    main()

````

<a id="resource-56b6801795bea697"></a>

### `scripts/pathway_analysis.py`

<!-- embedded-resource: {"path":"scripts/pathway_analysis.py","encoding":"utf-8","bytes":10002,"sha256":"2c8e32efa43c6a2423a9779a7a0ddcecd227cee7773e604b9447363a387a3489"} -->
````python
#!/usr/bin/env python3
"""
KEGG Pathway Network Analysis

This script analyzes all pathways for an organism and extracts:
- Pathway sizes (number of KGML entries)
- KGML relation subtype records
- Interaction type distributions
- Network data in various formats (CSV, SIF)

Usage:
    python pathway_analysis.py ORGANISM OUTPUT_DIR [--limit N]

Examples:
    python pathway_analysis.py hsa ./human_pathways
    python pathway_analysis.py mmu ./mouse_pathways --limit 50

Organism codes:
    hsa = Homo sapiens (human)
    mmu = Mus musculus (mouse)
    dme = Drosophila melanogaster
    sce = Saccharomyces cerevisiae (yeast)
    eco = Escherichia coli
"""

import sys
import os
import argparse
import csv
from urllib.parse import quote
from collections import Counter
from bioservices import KEGG


def get_all_pathways(kegg, organism):
    """Get all pathway IDs for organism."""
    print(f"\nRetrieving pathways for {organism}...")

    raw = kegg.services.http_get("list/pathway/" + quote(organism, safe=""), frmt="txt")
    if not isinstance(raw, str) or (raw.strip() and "\t" not in raw):
        raise ValueError("KEGG pathway listing failed or returned an unexpected response")
    pathway_ids = [line.split("\t", 1)[0] for line in raw.splitlines() if line]

    print(f"[OK] Found {len(pathway_ids)} pathways")

    return pathway_ids


def analyze_pathway(kegg, pathway_id):
    """Analyze single pathway for size and interactions."""
    try:
        # Parse KGML pathway
        kgml = kegg.parse_kgml_pathway(pathway_id)

        entries = kgml.get('entries', [])
        relations = kgml.get('relations', [])

        # Count relation types
        relation_types = Counter()
        for rel in relations:
            rel_type = rel.get('name') or 'unknown'
            relation_types[rel_type] += 1

        # Get pathway name
        try:
            entry = kegg.get(pathway_id)
            pathway_name = "Unknown"
            for line in entry.split("\n"):
                if line.startswith("NAME"):
                    pathway_name = line.replace("NAME", "").strip()
                    break
        except:
            pathway_name = "Unknown"

        result = {
            'pathway_id': pathway_id,
            'pathway_name': pathway_name,
            'num_entries': len(entries),
            'num_relations': len(relations),
            'relation_types': dict(relation_types),
            'entries': entries,
            'relations': relations
        }

        return result

    except Exception as e:
        print(f"  [FAIL] Error analyzing {pathway_id}: {e}")
        return None


def analyze_all_pathways(kegg, pathway_ids, limit=None):
    """Analyze all pathways."""
    if limit:
        pathway_ids = pathway_ids[:limit]
        print(f"\n[WARN] Limiting analysis to first {limit} pathways")

    print(f"\nAnalyzing {len(pathway_ids)} pathways...")

    results = []
    for i, pathway_id in enumerate(pathway_ids, 1):
        print(f"  [{i}/{len(pathway_ids)}] {pathway_id}", end="\r")

        result = analyze_pathway(kegg, pathway_id)
        if result:
            results.append(result)

    print(f"\n[OK] Successfully analyzed {len(results)}/{len(pathway_ids)} pathways")

    return results


def save_pathway_summary(results, output_file):
    """Save pathway summary to CSV."""
    print(f"\nSaving pathway summary to {output_file}...")

    with open(output_file, 'w', newline='') as f:
        writer = csv.writer(f)

        # Header
        writer.writerow([
            'Pathway_ID',
            'Pathway_Name',
            'Num_Entries',
            'Num_Relation_Records',
            'Activation',
            'Inhibition',
            'Phosphorylation',
            'Binding',
            'Other'
        ])

        # Data
        for result in results:
            rel_types = result['relation_types']

            writer.writerow([
                result['pathway_id'],
                result['pathway_name'],
                result['num_entries'],
                result['num_relations'],
                rel_types.get('activation', 0),
                rel_types.get('inhibition', 0),
                rel_types.get('phosphorylation', 0),
                rel_types.get('binding/association', 0),
                sum(v for k, v in rel_types.items()
                    if k not in ['activation', 'inhibition', 'phosphorylation', 'binding/association'])
            ])

    print(f"[OK] Summary saved")


def save_interactions_sif(results, output_file):
    """Save all interactions in SIF format."""
    print(f"\nSaving interactions to {output_file}...")

    with open(output_file, 'w') as f:
        for result in results:
            pathway_id = result['pathway_id']

            for rel in result['relations']:
                entry1 = rel.get('entry1', '')
                entry2 = rel.get('entry2', '')
                interaction_type = rel.get('name') or 'interaction'

                # Write SIF format: source\tinteraction\ttarget
                f.write(f"{pathway_id}#{entry1}\t{interaction_type}\t{pathway_id}#{entry2}\n")

    print(f"[OK] Interactions saved")


def save_detailed_pathway_info(results, output_dir):
    """Save detailed information for each pathway."""
    print(f"\nSaving detailed pathway files to {output_dir}/pathways/...")

    pathway_dir = os.path.join(output_dir, "pathways")
    os.makedirs(pathway_dir, exist_ok=True)

    for result in results:
        pathway_id = result['pathway_id'].replace(":", "_")
        filename = os.path.join(pathway_dir, f"{pathway_id}_interactions.csv")

        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Source', 'Target', 'Interaction_Type', 'Link_Type'])

            for rel in result['relations']:
                writer.writerow([
                    rel.get('entry1', ''),
                    rel.get('entry2', ''),
                    rel.get('name') or 'unknown',
                    rel.get('link', 'unknown')
                ])

    print(f"[OK] Detailed files saved for {len(results)} pathways")


def print_statistics(results):
    """Print analysis statistics."""
    print(f"\n{'='*70}")
    print("PATHWAY ANALYSIS STATISTICS")
    print(f"{'='*70}")

    # Total stats
    total_pathways = len(results)
    total_interactions = sum(r['num_relations'] for r in results)
    total_genes = sum(r['num_entries'] for r in results)

    print(f"\nOverall:")
    print(f"  Total pathways: {total_pathways}")
    print(f"  Total KGML entries (including groups/compounds/maps): {total_genes}")
    print(f"  Total relation subtype records: {total_interactions}")

    # Largest pathways
    print(f"\nLargest pathways (by entry count):")
    sorted_by_size = sorted(results, key=lambda x: x['num_entries'], reverse=True)
    for i, result in enumerate(sorted_by_size[:10], 1):
        print(f"  {i}. {result['pathway_id']}: {result['num_entries']} entries")
        print(f"     {result['pathway_name']}")

    # Most connected pathways
    print(f"\nMost connected pathways (by interactions):")
    sorted_by_connections = sorted(results, key=lambda x: x['num_relations'], reverse=True)
    for i, result in enumerate(sorted_by_connections[:10], 1):
        print(f"  {i}. {result['pathway_id']}: {result['num_relations']} interactions")
        print(f"     {result['pathway_name']}")

    # Interaction type distribution
    print(f"\nInteraction type distribution:")
    all_types = Counter()
    for result in results:
        for rel_type, count in result['relation_types'].items():
            all_types[rel_type] += count

    for rel_type, count in all_types.most_common():
        percentage = (count / total_interactions) * 100 if total_interactions > 0 else 0
        print(f"  {rel_type}: {count} ({percentage:.1f}%)")


def main():
    """Main analysis workflow."""
    parser = argparse.ArgumentParser(
        description="Analyze KEGG pathways for an organism",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python pathway_analysis.py hsa ./human_pathways
  python pathway_analysis.py mmu ./mouse_pathways --limit 50

Organism codes:
  hsa = Homo sapiens (human)
  mmu = Mus musculus (mouse)
  dme = Drosophila melanogaster
  sce = Saccharomyces cerevisiae (yeast)
  eco = Escherichia coli
        """
    )
    parser.add_argument("organism", help="KEGG organism code (e.g., hsa, mmu)")
    parser.add_argument("output_dir", help="Output directory for results")
    parser.add_argument("--limit", type=int, default=None,
                       help="Limit analysis to first N pathways")

    args = parser.parse_args()

    print("=" * 70)
    print("BIOSERVICES: KEGG Pathway Network Analysis")
    print("=" * 70)

    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)

    # Initialize KEGG
    kegg = KEGG()
    kegg.services.url = "https://rest.kegg.jp"

    # Get all pathways
    pathway_ids = get_all_pathways(kegg, args.organism)

    if not pathway_ids:
        print(f"\n[FAIL] No pathways found for {args.organism}")
        sys.exit(1)

    # Analyze pathways
    results = analyze_all_pathways(kegg, pathway_ids, args.limit)

    if not results:
        print("\n[FAIL] No pathways successfully analyzed")
        sys.exit(1)

    # Print statistics
    print_statistics(results)

    # Save results
    summary_file = os.path.join(args.output_dir, "pathway_summary.csv")
    save_pathway_summary(results, summary_file)

    sif_file = os.path.join(args.output_dir, "all_interactions.sif")
    save_interactions_sif(results, sif_file)

    save_detailed_pathway_info(results, args.output_dir)

    # Final summary
    print(f"\n{'='*70}")
    print("OUTPUT FILES")
    print(f"{'='*70}")
    print(f"  Summary: {summary_file}")
    print(f"  Interactions: {sif_file}")
    print(f"  Detailed: {args.output_dir}/pathways/")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()

````

<a id="resource-cc474271fdb3c7d1"></a>

### `scripts/protein_analysis_workflow.py`

<!-- embedded-resource: {"path":"scripts/protein_analysis_workflow.py","encoding":"utf-8","bytes":13304,"sha256":"ac3fb679e753d16f59735487f7b0469205600ef91d64b4cf3ac434605baf62dc"} -->
````python
#!/usr/bin/env python3
"""
Complete Protein Analysis Workflow

This script performs a comprehensive protein analysis pipeline:
1. UniProt search and identifier retrieval
2. FASTA sequence retrieval
3. BLAST similarity search
4. KEGG pathway discovery
5. STRING association lookup
6. GO annotation retrieval

Usage:
    export NCBI_EMAIL=you@lab.org
    python protein_analysis_workflow.py PROTEIN_NAME [EMAIL] [--skip-blast]

Examples:
    python protein_analysis_workflow.py ZAP70_HUMAN
    python protein_analysis_workflow.py P43403 user@example.com --skip-blast

Note: BLAST searches can take several minutes. Use --skip-blast to skip this step.
Email is read from NCBI_EMAIL when the optional EMAIL argument is omitted.
"""

import os
import re
import sys
import time
import argparse
from bioservices import UniProt, KEGG, NCBIblast, QuickGO, STRING
from batch_id_converter import mapping_to_lists

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def resolve_ncbi_email(cli_email=None):
    """Return a validated EMBL-EBI BLAST contact email from CLI or NCBI_EMAIL."""
    email = (cli_email or os.environ.get("NCBI_EMAIL", "")).strip()
    if email and _EMAIL_RE.match(email):
        return email
    return None


def search_protein(query):
    """Search UniProt for protein and retrieve basic information."""
    print(f"\n{'='*70}")
    print("STEP 1: UniProt Search")
    print(f"{'='*70}")

    u = UniProt(verbose=False)

    print(f"Searching for: {query}")

    # Try direct retrieval first (if query looks like accession)
    if re.fullmatch(r"[A-Z0-9]{6}|[A-Z0-9]{10}", query):
        try:
            entry = u.retrieve(query, frmt="json")
            if isinstance(entry, dict) and entry.get("primaryAccession"):
                uniprot_id = entry["primaryAccession"]
                print(f"[OK] Found UniProt entry: {uniprot_id}")
                return u, uniprot_id
        except:
            pass

    # Otherwise search
    results = u.search(query, frmt="tsv", columns="accession,gene_names,organism_name,length,protein_name", limit=5, size=5)

    if not isinstance(results, str) or not results.strip():
        print("[FAIL] Search failed or returned no results")
        return u, None

    lines = results.strip().split("\n")
    if len(lines) < 2:
        print("[FAIL] No entries found")
        return u, None

    # Display results
    print(f"\n[OK] Found {len(lines)-1} result(s):")
    for i, line in enumerate(lines[1:], 1):
        fields = line.split("\t")
        print(f"  {i}. {fields[0]} - {fields[1]} ({fields[2]})")

    # Use first result
    first_entry = lines[1].split("\t")
    uniprot_id = first_entry[0]
    gene_names = first_entry[1] if len(first_entry) > 1 else "N/A"
    organism = first_entry[2] if len(first_entry) > 2 else "N/A"
    length = first_entry[3] if len(first_entry) > 3 else "N/A"
    protein_name = first_entry[4] if len(first_entry) > 4 else "N/A"

    print(f"\nUsing first result:")
    print(f"  UniProt ID: {uniprot_id}")
    print(f"  Gene names: {gene_names}")
    print(f"  Organism: {organism}")
    print(f"  Length: {length} aa")
    print(f"  Protein: {protein_name}")

    return u, uniprot_id


def retrieve_sequence(uniprot, uniprot_id):
    """Retrieve FASTA sequence for protein."""
    print(f"\n{'='*70}")
    print("STEP 2: FASTA Sequence Retrieval")
    print(f"{'='*70}")

    try:
        sequence = uniprot.retrieve(uniprot_id, frmt="fasta")

        if isinstance(sequence, str) and sequence.startswith(">"):
            # Extract sequence only (remove header)
            lines = sequence.strip().split("\n")
            header = lines[0]
            seq_only = "".join(lines[1:])

            print(f"[OK] Retrieved sequence:")
            print(f"  Header: {header}")
            print(f"  Length: {len(seq_only)} residues")
            print(f"  First 60 residues: {seq_only[:60]}...")

            return seq_only
        else:
            print("[FAIL] Failed to retrieve sequence")
            return None

    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return None


def run_blast(sequence, email, skip=False):
    """Run BLAST similarity search."""
    print(f"\n{'='*70}")
    print("STEP 3: BLAST Similarity Search")
    print(f"{'='*70}")

    if skip:
        print("[SKIP] Skipped (--skip-blast flag)")
        return None

    if not email:
        print("[SKIP] Skipped (set NCBI_EMAIL or pass email for BLAST)")
        return None

    try:
        print(f"Submitting BLASTP job...")
        print(f"  Database: uniprotkb")
        print(f"  Sequence length: {len(sequence)} aa")

        s = NCBIblast(verbose=False)
        s.services.url = "https://www.ebi.ac.uk/Tools/services/rest/ncbiblast"

        jobid = s.run(
            program="blastp",
            sequence=sequence,
            stype="protein",
            database="uniprotkb",
            email=email
        )

        if not isinstance(jobid, str) or not jobid.startswith("ncbiblast-"):
            raise ValueError(f"Invalid BLAST job response: {jobid!r}")
        print(f"[OK] Job submitted: {jobid}")
        print(f"  Waiting for completion...")

        # Poll for completion
        max_wait = 300  # 5 minutes
        start_time = time.time()

        while time.time() - start_time < max_wait:
            status = s.get_status(jobid)
            elapsed = int(time.time() - start_time)
            print(f"  Status: {status} (elapsed: {elapsed}s)", end="\r")

            if status == "FINISHED":
                print(f"\n[OK] BLAST completed in {elapsed}s")

                # Retrieve results
                results = s.get_result(jobid, "out")

                # Parse and display summary
                lines = results.split("\n")
                print(f"\n  Results preview:")
                for line in lines[:20]:
                    if line.strip():
                        print(f"    {line}")

                return results

            elif status in {"ERROR", "FAILURE", "NOT_FOUND"}:
                print(f"\n[FAIL] BLAST job failed")
                return None

            time.sleep(5)

        print(f"\n[FAIL] Timeout after {max_wait}s")
        return None

    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return None


def discover_pathways(uniprot, kegg, uniprot_id):
    """Discover KEGG pathways for protein."""
    print(f"\n{'='*70}")
    print("STEP 4: KEGG Pathway Discovery")
    print(f"{'='*70}")

    try:
        # Map UniProt → KEGG
        print(f"Mapping {uniprot_id} to KEGG...")
        kegg_mapping = mapping_to_lists(uniprot.mapping(
            fr="UniProtKB_AC-ID", to="KEGG", query=uniprot_id))
        kegg_ids = kegg_mapping.get(uniprot_id) or []
        if not kegg_ids:
            print("[SKIP] No KEGG mapping returned")
            return []
        pathway_info = {}
        for kegg_id in kegg_ids:
            organism, gene_id = kegg_id.split(":", 1)
            found = kegg.get_pathway_by_gene(gene_id, organism)
            if found is None:
                continue
            if not isinstance(found, dict):
                raise ValueError("Unexpected KEGG PATHWAY response")
            pathway_info.update(found)
        for pathway_id, name in pathway_info.items():
            print(f"  {pathway_id}: {name}")
        return list(pathway_info.items())

    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return []


def find_interactions(protein_query, taxon_id=None):
    """Return up to ten STRING associations, retaining scores and stable IDs."""
    if taxon_id is None:
        print("[SKIP] STRING lookup needs the protein's verified taxonomy ID")
        return []
    try:
        results = STRING(verbose=False).get_interaction_partners(
            protein_query, species=taxon_id, required_score=700, limit=10,
            caller_identity="single-file-agent-collection-bioservices")
        if not isinstance(results, list):
            raise ValueError("Unexpected STRING response")
        print(f"[OK] {len(results)} STRING associations (not necessarily physical binding)")
        return results
    except Exception as error:
        print(f"[FAIL] STRING lookup: {error}")
        return []


def get_go_annotations(uniprot_id, max_pages=1000):
    """Fetch all QuickGO pages and group distinct positive terms by aspect.

    NOT-qualified annotations are not positive assertions. Evidence and complete
    raw records should be retained separately for downstream enrichment.
    """
    if type(max_pages) is not int or max_pages < 1:
        raise ValueError("max_pages must be a positive integer")
    g = QuickGO(verbose=False)
    aspects = {"P": [], "F": [], "C": []}
    aspect_codes = {"biological_process": "P", "molecular_function": "F",
                    "cellular_component": "C"}
    expected_total = None
    for page in range(1, max_pages + 1):
        payload = g.Annotation(geneProductId=f"UniProtKB:{uniprot_id}",
                               includeFields="goName", limit=100, page=page)
        if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
            raise ValueError("QuickGO lookup failed; annotations are incomplete")
        page_info = payload.get("pageInfo")
        if not isinstance(page_info, dict):
            raise ValueError("QuickGO response lacks pagination metadata")
        total_pages = page_info.get("total")
        if type(total_pages) is not int or not 0 <= total_pages <= max_pages:
            raise ValueError("QuickGO page total is invalid or exceeds max_pages; annotations are incomplete")
        current = page_info.get("current", page)
        if type(current) is not int or current != page:
            raise ValueError("QuickGO returned the wrong page; annotations are incomplete")
        if expected_total is not None and total_pages != expected_total:
            raise ValueError("QuickGO page total changed; rerun to obtain complete annotations")
        expected_total = total_pages
        if total_pages == 0 and payload["results"]:
            raise ValueError("QuickGO zero-page response contains results")
        for record in payload["results"]:
            if "NOT" in str(record.get("qualifier", "")).split("|"):
                continue
            aspect = aspect_codes.get(record.get("goAspect"))
            term = (record.get("goId"), record.get("goName", ""))
            if aspect and term[0] and term not in aspects[aspect]:
                aspects[aspect].append(term)
        if page >= total_pages:
            break
    print(f"[OK] {sum(map(len, aspects.values()))} distinct positive GO terms")
    return aspects


def main():
    """Main workflow."""
    parser = argparse.ArgumentParser(
        description="Complete protein analysis workflow using BioServices",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  export NCBI_EMAIL=you@lab.org
  python protein_analysis_workflow.py ZAP70_HUMAN
  python protein_analysis_workflow.py P43403 user@example.com --skip-blast
        """
    )
    parser.add_argument("protein", help="Protein name or UniProt ID")
    parser.add_argument(
        "email",
        nargs="?",
        default=None,
        help="EMBL-EBI BLAST contact email (optional if NCBI_EMAIL is set)",
    )
    parser.add_argument("--skip-blast", action="store_true",
                       help="Skip BLAST search (faster)")

    args = parser.parse_args()

    print("=" * 70)
    print("BIOSERVICES: Complete Protein Analysis Workflow")
    print("=" * 70)

    # Step 1: Search protein
    uniprot, uniprot_id = search_protein(args.protein)
    if not uniprot_id:
        print("\n[FAIL] Failed to find protein. Exiting.")
        sys.exit(1)

    # Step 2: Retrieve sequence
    sequence = retrieve_sequence(uniprot, uniprot_id)
    if not sequence:
        print("\n[WARN] Warning: Could not retrieve sequence")

    # Step 3: BLAST search
    ncbi_email = resolve_ncbi_email(args.email)
    blast_results = None
    if sequence:
        blast_results = run_blast(sequence, ncbi_email, args.skip_blast)

    # Step 4: Pathway discovery
    kegg = KEGG()
    kegg.services.url = "https://rest.kegg.jp"
    pathways = discover_pathways(uniprot, kegg, uniprot_id)

    # Step 5: Interaction mapping
    entry = uniprot.retrieve(uniprot_id, frmt="json")
    taxon_id = entry.get("organism", {}).get("taxonId") if isinstance(entry, dict) else None
    interactions = find_interactions(uniprot_id, taxon_id)

    # Step 6: GO annotations
    try:
        go_terms = get_go_annotations(uniprot_id)
    except Exception as error:
        print(f"[FAIL] {error}")
        go_terms = None

    # Summary
    print(f"\n{'='*70}")
    print("WORKFLOW SUMMARY")
    print(f"{'='*70}")
    print(f"  Protein: {args.protein}")
    print(f"  UniProt ID: {uniprot_id}")
    print(f"  Sequence: {'[OK]' if sequence else '[FAIL]'}")
    print(f"  BLAST: {'[OK]' if blast_results else '[SKIP/FAIL]'}")
    print(f"  Pathways: {len(pathways)} found")
    print(f"  Interactions: {len(interactions)} found")
    print(f"  GO terms: {sum(map(len, go_terms.values())) if go_terms is not None else 'unavailable'}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()

````
