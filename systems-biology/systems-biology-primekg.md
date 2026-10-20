---
name: systems-biology-primekg
description: "Queries a pinned Precision Medicine Knowledge Graph (PrimeKG) CSV for typed gene, drug, disease, and phenotype nodes, direct associations, disease context, and one- or two-hop paths. Use for PrimeKG reproducibility, biological association lookup, and hypothesis generation with relation and data provenance preserved."
relations: "systems-biology-arboreto, systems-biology-ncats-arax, systems-biology-pathway-enrichment"
metadata:
  category: "systems-biology"
  display-name: "PrimeKG Knowledge Graph"
  source-file: "systems-biology/systems-biology-primekg.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Queries a pinned Precision Medicine Knowledge Graph (PrimeKG) CSV for typed gene, drug, disease, and phenotype nodes, direct associations, disease context, and one- or two-hop paths."
---

# PrimeKG Knowledge Graph

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize systems-biology-primekg --output /tmp/systems-biology-primekg-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for reproducing PrimeKG analyses, resolving entities in a specific graph artifact,
or exploring recorded gene, drug, disease, phenotype, anatomy, and pathway associations.
A path supports a research hypothesis; it does not establish causality, treatment efficacy,
a prescribing recommendation, or a diagnostic conclusion.

[PrimeKG upstream](https://github.com/mims-harvard/PrimeKG) now recommends OptimusKG for
new work. This skill remains scoped to PrimeKG CSVs; the helper is not an OptimusKG client.
Published PrimeKG integrates 20 resources, with approximately 129,000 nodes and
4.05 million undirected relationships. CSVs contain reverse rows, so row counts differ
from distinct undirected relationship counts. Count the actual pinned artifact.

## 1. Pin and verify the input

The [official dataset](https://doi.org/10.7910/DVN/IXA7BM) remained **V2.1**, published
2022-05-02, at the 2026-10-01 review. Its `kg.csv` has Dataverse file ID **6180620**,
size **981751236 bytes**, and provider MD5 **aac8191d4fbc5bf09cdf8c3c78b4e75f**.
The record declares **CC0 1.0**; upstream construction code is MIT. These are distinct
from this skill's retained license declaration and from terms of individual source
resources used in a rebuild.

Use the [artifact and API reference](#resource-6d355f1074de49ec) to obtain metadata,
verify the file checksum, or distinguish `kg.csv`, `kg_grouped.csv`, features, and PyTDC.
The 2023 construction/OMIM updates in GitHub do not make the published 2022 artifact a
2023 dataset. Record DOI, version, filename, file ID, checksum, retrieval date, and any
subset/rebuild steps with every result.

The helper makes **no remote graph queries**. Download the CSV deliberately after
checking storage and RAM. This full-download example is illustrative; validation used
small HTTP byte ranges and synthetic data, not the 982 MB file:

```bash
curl --fail --location --output kg.csv \
  'https://dataverse.harvard.edu/api/access/datafile/6180620'
export PRIMEKG_DATA="$PWD/kg.csv"
```

`PRIMEKG_DATA` is read when the module is imported; the default is `data/PrimeKG/kg.csv`.
The module reads the whole CSV for each public query. `low_memory` parsing is not a
bounded-memory graph engine. For many queries or limited RAM, build an indexed local
store from the pinned file and validate its node keys, edge multiplicities, and counts.

## 2. Resolve a typed entity before traversal

Run from this skill's directory with pandas installed, so `scripts.query_primekg` is
importable. The following is an illustrative real-data query; no disease result or ID
is promised without inspecting the pinned file:

```python
from scripts.query_primekg import search_nodes, get_neighbors

candidates = search_nodes("Alzheimer", node_type="disease", limit=None)
for node in candidates:
    print(node)  # id, type, name, source, and index when present

# Review the candidates and select the intended disease before calling:
# get_neighbors(selected["id"], node_type=selected["type"],
#               node_source=selected["source"])
```

Search is literal, case insensitive, and returns at most 20 matches by default;
`limit=None` removes that cap. Preserve IDs as strings, including numeric-looking and
underscore-joined IDs. Drug nodes use DrugBank identifiers; diseases can use
`MONDO` or `MONDO_grouped`, including IDs joining multiple diseases. Do not invent EFO,
ChEMBL, Wikidata, or prefixed MONDO IDs from labels. `x_index`/`y_index` are local release
indexes, not ontology accessions and not stable across rebuilds.

The helper identifies a node by **(id, type, source)** and rejects ambiguous bare IDs
or a key mapping to multiple release indexes. Supply `node_type` and `node_source`
from the search result. Equal numeric IDs from different namespaces are different nodes.

## 3. Retrieve associations without losing their meaning

`get_neighbors(node_id, relation_type=None, *, node_type=None, node_source=None)`
collects both stored orientations. Reverse rows are consolidated into one adjacency
per neighboring identity/name, `relation`, and `display_relation`; all original rows
remain in `edge_rows`. Extra CSV evidence columns and release indexes are preserved.
Do not multiply evidence counts by the number of reverse copies.

Use exact stored relation names. Common published relations include:

| `relation` | Interpretation to retain |
| --- | --- |
| `protein_protein` | Protein interaction; not an inferred direction of action |
| `drug_protein` | Inspect `display_relation`: target, enzyme, carrier, or transporter |
| `disease_protein` | Disease-associated gene/protein; not `disease_gene` |
| `indication` | Recorded drug-disease indication |
| `contraindication` | Recorded drug-disease contraindication; never count as treatment support |
| `off-label use` | Separate from indication and contraindication |
| `disease_phenotype_positive` | Recorded phenotype presence |
| `disease_phenotype_negative` | Recorded phenotype absence; retain the sign |
| `disease_disease` | Ontology association/hierarchy, not necessarily comorbidity |

There is no generic `drug_disease`, `disease_phenotype`, or `gwas` relation to assume
in this artifact. The phenotype node type is **`effect/phenotype`**, not `phenotype`.
Inspect the actual relation inventory for other biological scales or custom rebuilds.

Stored x/y orientation is not causal direction: the construction code adds reverse
rows with the same relation label. Hierarchy labels such as `parent-child` cannot be
interpreted from x/y alone in the symmetrized CSV; consult the source ontology.
`x_source`/`y_source` identify node namespaces, not edge-specific studies or evidence
strength. The bundled CSV helper does not retrieve clinical text, publications,
confidence scores, or current approval status.

## 4. Disease summaries and short paths

`get_disease_context(name)` prefers an exact case-insensitive disease name, otherwise
requires a unique substring match. An ambiguous name returns an error and candidates;
it never silently selects the first hit. Results include `associated_genes`,
`associated_drugs`, `phenotypes`, and `related_diseases`. `drug_relations` separates
indication, contraindication, and off-label records. Phenotype records retain positive
versus negative relations; an absent edge means unknown, not a negative association.

`find_paths(start_id, end_id, max_depth=2, ...)` enumerates simple one- and two-hop
**undirected** association paths. Pass `start_node_type`, `start_node_source`,
`end_node_type`, and `end_node_source` to resolve namespaces. Each step retains
`edge_rows` plus explicit `traversal_from` and `traversal_to`; these describe the query's
walk, not biological causation. Depths other than 1 or 2 fail explicitly. More than
`max_paths` (default 1000) raises an error instead of returning a truncated result.

For link prediction, keep a relationship and its reverse in the same train/test split,
check duplicate/multi-relation leakage, and disclose source-date and degree biases.
For repurposing hypotheses, inspect contraindications and independently verify the
relevant source evidence before biological interpretation.

## Validation and citation

The bundled query API was exercised with pandas 3.0.6 on synthetic CSVs, including
namespace collisions, reverse edges, signed phenotypes, ambiguous names, and actual
two-hop paths. Live public metadata and 8192-byte prefixes confirmed file IDs, formats,
and headers. The full graph was not downloaded or checksum-verified in this review;
PyTDC released methods were run with a stubbed loader, not exercised end to end. See
[verification details](#resource-6d355f1074de49ec).

Cite Chandak, Huang, and Zitnik, *Building a knowledge graph to enable precision
medicine*, Scientific Data 10, 67 (2023),
[doi:10.1038/s41597-023-01960-3](https://doi.org/10.1038/s41597-023-01960-3), together with
the pinned [Dataverse record](https://doi.org/10.7910/DVN/IXA7BM).


## Runtime notes

### Environment and dependencies

Requires Python 3.11+ and pandas. Network access is needed only to obtain public metadata/data; local queries need a downloaded PrimeKG CSV and several GB of available RAM.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "tested-pandas": "3.0.6"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/data-contract.md`](#resource-6d355f1074de49ec)
- [`scripts/query_primekg.py`](#resource-3b4dba97621da9cb)

<a id="resource-6d355f1074de49ec"></a>

### `references/data-contract.md`

<!-- embedded-resource: {"path":"references/data-contract.md","encoding":"utf-8","bytes":7665,"sha256":"f6cacb8285f0fc3ff04e56b8f7fb64da384bb3ae660604623186d856dd35c72e"} -->
````markdown
# Published PrimeKG artifact and loader contracts

Reviewed 2026-10-01. Public Harvard Dataverse metadata and bounded file reads were
executed; whole-graph download/rebuild and authenticated services were not.

## Metadata before download

The DOI is `doi:10.7910/DVN/IXA7BM`. The following documented Native API operation
returned JSON with `status="OK"` and `data.versionNumber=2`,
`data.versionMinorNumber=1`, `data.versionState="RELEASED"`:

```bash
curl --fail --location \
  'https://dataverse.harvard.edu/api/datasets/:persistentId/versions/:latest-published?persistentId=doi:10.7910/DVN/IXA7BM'
```

This GET has no body and needs no token for the public published record. It returns one
version object, with `files[]` entries containing `dataFile.id`, `filename`, `filesize`,
`contentType`, `checksum.type`, and `checksum.value`; it is not a paginated graph query.
Pin version `2.1` by replacing `:latest-published` with `2.1`. Distinguish `:latest`
(which may mean a draft for an authorized user) from `:latest-published`.
The collection landing URL `/dataverse/primekg` is not a graph query endpoint.

At review, V2.1 was released 2022-05-02T18:39:28Z and declares CC0 1.0.
Useful artifact identities from that response:

| File | ID | Bytes served by default | Provider MD5 |
| --- | --- | --- | --- |
| `kg.csv` | 6180620 | 981751236 | `aac8191d4fbc5bf09cdf8c3c78b4e75f` |
| `kg_grouped.csv` | 6180626 | 888336264 | `d5a62b57e742786b485302cf1f39450e` |
| `drug_features.tab` | 6180619 | 10030011 | `1eae9bb880675d4a26e9900c400dd4c8` |
| `disease_features.tab` | 6180618 | 113534270 | `8b38e95c5d31044deb207d6892130eb4` |

Do not claim a downloaded file matches these checksums until computing its digest.
For ingested tabular files, inspect whether the provider digest refers to the original
upload versus the generated tab representation; the feature files have distinct
`originalFileName`, `originalFileSize`, and `originalFileFormat` metadata. Match the
representation when checking integrity. For `kg.csv`, `tabularData=false` and the
stored file is directly CSV.

Illustrative full-file verification after downloading `kg.csv`:

```python
import hashlib
from pathlib import Path

path = Path("kg.csv")
assert path.stat().st_size == 981751236
with path.open("rb") as handle:
    digest = hashlib.file_digest(handle, "md5").hexdigest()
assert digest == "aac8191d4fbc5bf09cdf8c3c78b4e75f"
# Also save a locally computed SHA-256 with the analysis provenance.
```

MD5 here checks correspondence to the provider's published artifact; it is not a
modern security signature. The dataset UNF is a logical tabular fingerprint, not the
byte checksum of `kg.csv`.

## Download and schema

File access is `GET https://dataverse.harvard.edu/api/access/datafile/{file_id}`.
The public files above were unrestricted. No query body or API key was needed.
The Data Access API documents `Range: bytes=0-8191`; all four listed files returned
HTTP 206 with matching `Content-Range` sizes during this review. A byte prefix is not
a complete CSV/TSV: discard its final partial record when parsing samples. Do not
assume the server honors Range without checking the response; cap bytes read locally.

The actual `kg.csv` header is:

```text
relation,display_relation,x_index,x_id,x_type,x_name,x_source,y_index,y_id,y_type,y_name,y_source
```

`kg_grouped.csv` contains the relation and node metadata columns but no release
`x_index`/`y_index`. The official build notebook assigns the final indexes after
constructing the grouped graph; related files must come from the same pinned build.
The bundled helper accepts either edge layout but never treats their files as identical.
`edges.csv` alone lacks the node metadata required by this helper.

Default feature downloads are **TSV**, despite the original uploads being CSV.
`?format=original` requests the original representation of an ingested tabular file.
Clinical features are separate data, keyed by `node_index`; they are not returned by
`get_neighbors`. Validate index joins and missing coverage before using them.

The [Dataverse README](https://dataverse.harvard.edu/api/access/datafile/6191270)
describes undirected edges and local node indexes. The
[official build notebook](https://github.com/mims-harvard/PrimeKG/blob/32a3818cf7ff981081c4887c20b2f733ad6ec0a6/knowledge_graph/build_graph.ipynb)
adds reversed rows with unchanged relation/display labels, normalizes many ontology
IDs to numeric strings, and constructs `MONDO_grouped` IDs by joining component IDs
with underscores. Do not split/reformat those identifiers without the grouping map.

## Optional PyTDC route is a different artifact

Released **PyTDC 1.1.15** source was inspected from its checksum-verified PyPI sdist.
Its exact class and base-class modules were also executed with a synthetic, stubbed
loader to verify the keyword, delimiter calls, and lossy graph behavior. This skill
does not require PyTDC. Its full scientific dependency stack and graph download were
not installed/executed here; use a separate compatible environment.

The released `tdc.resource.PrimeKG` class has these contracts:

- `PrimeKG(path="./data")` calls `general_load("primekg", path, ",")`, downloading
  file **6180626**, `kg_grouped.csv`, cached under the loader's `primekg.tab` name.
  The cache suffix is not the delimiter; the loader explicitly uses commas.
- `get_data()` returns the loaded DataFrame.
- `get_node_list(node_type="disease")` is the correct keyword. The `type=` example
  in the upstream overview/README does not match the released Python signature.
- `get_features(feature_type="drug")` and `get_features(feature_type="disease")`
  fetch IDs **6180619** and **6180618**, respectively, parsed as tab-separated data.
- `to_nx()` constructs an undirected `networkx.Graph` keyed by **names** and sets a
  single `relation` edge attribute. It can merge different IDs sharing a name and
  overwrite parallel relation types. It is unsuitable as a lossless scientific
  representation; construct a typed-ID multigraph from the DataFrame when required.

Do not pass PyTDC's numeric node IDs to a name-keyed `to_nx()` graph, and do not assume
its grouped DataFrame includes the feature tables' `node_index` join key. The loader
uses ordinary file downloads; it does not expose a remote search/pagination API.
Its cache existence checks do not replace explicit version/checksum provenance.

## Primary sources and verification boundaries

- [PrimeKG project and publication](https://zitniklab.hms.harvard.edu/projects/PrimeKG/)
- [Current PrimeKG repository, supersession and licensing](https://github.com/mims-harvard/PrimeKG)
- [Live published-version metadata](https://dataverse.harvard.edu/api/datasets/:persistentId/versions/:latest-published?persistentId=doi:10.7910/DVN/IXA7BM)
- [Dataverse Native API](https://guides.dataverse.org/en/latest/api/native-api.html)
- [Dataverse Data Access API](https://guides.dataverse.org/en/latest/api/dataaccess.html)
- [PyTDC release metadata](https://pypi.org/pypi/PyTDC/1.1.15/json)
- [PyTDC PrimeKG class](https://github.com/mims-harvard/TDC/blob/main/tdc/resource/primekg.py)
- [PyTDC file-ID mappings](https://github.com/mims-harvard/TDC/blob/main/tdc/metadata.py)
- [PyTDC overview with stale keyword example](https://tdcommons.ai/resources/overview/)

The Dataverse browser landing page initially presented a JavaScript challenge; the
version-specific JSON API and bounded file downloads subsequently worked anonymously.
No full graph checksum, full-graph counts, real disease query, primary-source rebuild,
OptimusKG compatibility, or authenticated end-to-end clinical-feature use was validated.

````

<a id="resource-3b4dba97621da9cb"></a>

### `scripts/query_primekg.py`

<!-- embedded-resource: {"path":"scripts/query_primekg.py","encoding":"utf-8","bytes":9804,"sha256":"20d80d19440ca3beb3cf2939f226b7d40dbc430fd2bf44e5fb21b3f868d49815"} -->
````python
"""Local, eager pandas queries for a pinned PrimeKG CSV (no network requests).

PrimeKG serializes reverse rows; adjacency is undirected and is not causality.
IDs are opaque strings qualified by type and source. Each logical adjacency
retains all original CSV rows in ``edge_rows`` for orientation/provenance review.
"""

import os
from typing import Dict, List, Optional, Union

import pandas as pd

DATA_PATH = os.environ.get("PRIMEKG_DATA", "data/PrimeKG/kg.csv")
NODE_FIELDS = ("id", "type", "name", "source")
REQUIRED_COLUMNS = {"relation", "display_relation"} | {
    f"{side}_{field}" for side in ("x", "y") for field in NODE_FIELDS
}


def _load_kg():
    """Read the entire CSV; allow several GB of RAM for a full PrimeKG release."""
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"PrimeKG data not found at {DATA_PATH}. Download kg.csv from "
            "https://doi.org/10.7910/DVN/IXA7BM and set PRIMEKG_DATA to its path."
        )
    # Prevent numeric coercion, leading-zero loss, and literal 'NA' -> missing.
    kg = pd.read_csv(DATA_PATH, dtype=str, keep_default_na=False)
    missing = REQUIRED_COLUMNS - set(kg.columns)
    if missing:
        raise ValueError(f"Not a PrimeKG edge CSV; missing columns: {sorted(missing)}")
    for column in REQUIRED_COLUMNS:
        if kg[column].str.strip().eq("").any():
            raise ValueError(f"PrimeKG column {column!r} contains an empty value")
    indexes = {"x_index", "y_index"} & set(kg.columns)
    if indexes and len(indexes) != 2:
        raise ValueError("PrimeKG indexes must include both x_index and y_index")
    if indexes:
        nodes = _nodes(kg)
        if nodes["index"].str.strip().eq("").any():
            raise ValueError("PrimeKG contains an empty release index")
        identity = nodes[["id", "type", "source", "index"]].drop_duplicates()
        if identity.duplicated(["id", "type", "source"]).any():
            raise ValueError("Node ID maps to multiple release indexes; inspect the CSV")
        if identity.duplicated("index").any():
            raise ValueError("Release index maps to multiple node identities; inspect the CSV")
    return kg


def _nodes(kg):
    tables = []
    for side in ("x", "y"):
        fields = list(NODE_FIELDS)
        if f"{side}_index" in kg.columns:
            fields.append("index")
        tables.append(kg[[f"{side}_{field}" for field in fields]].rename(
            columns={f"{side}_{field}": field for field in fields}
        ))
    return pd.concat(tables, ignore_index=True).drop_duplicates()


def _search(kg, query, node_type=None):
    nodes = _nodes(kg)
    mask = nodes["name"].str.contains(query, case=False, regex=False, na=False)
    if node_type is not None:
        mask &= nodes["type"].eq(node_type)
    return nodes[mask].sort_values(["name", "type", "source", "id"])


def search_nodes(name_query: str, node_type: Optional[str] = None,
                 *, limit: Optional[int] = 20) -> List[Dict]:
    """Literal case-insensitive name search; use limit=None for all matches."""
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError("limit must be a positive integer or None")
    matches = _search(_load_kg(), name_query, node_type)
    return (matches if limit is None else matches.head(limit)).to_dict("records")


def _key(node):
    return (str(node["id"]), node["type"], node["source"])


def _resolve(kg, node_id, node_type=None, node_source=None):
    nodes = _nodes(kg)
    mask = nodes["id"].eq(str(node_id))
    if node_type is not None:
        mask &= nodes["type"].eq(node_type)
    if node_source is not None:
        mask &= nodes["source"].eq(node_source)
    matches = nodes[mask]
    keys = {_key(row) for row in matches.to_dict("records")}
    if len(keys) > 1:
        raise ValueError("Ambiguous node ID; specify node_type and node_source")
    # A release index must not map a typed/source ID to multiple distinct nodes.
    if "index" in matches and matches["index"].nunique() > 1:
        raise ValueError("Node ID maps to multiple release indexes; inspect the CSV")
    return next(iter(keys), None)


def _side_mask(kg, side, key):
    return (kg[f"{side}_id"].eq(key[0]) & kg[f"{side}_type"].eq(key[1])
            & kg[f"{side}_source"].eq(key[2]))


def _neighbors(kg, key, relation_type=None):
    grouped = {}
    for side, other in (("x", "y"), ("y", "x")):
        mask = _side_mask(kg, side, key)
        if relation_type is not None:
            mask &= kg["relation"].eq(relation_type)
        for row in kg[mask].drop_duplicates().to_dict("records"):
            neighbor = {field: row[f"{other}_{field}"] for field in NODE_FIELDS}
            # Names remain in the key so inconsistent labels are visible.
            group_key = (*_key(neighbor), neighbor["name"], row["relation"], row["display_relation"])
            if group_key not in grouped:
                grouped[group_key] = {
                    "relation": row["relation"], "display_relation": row["display_relation"],
                    **{f"neighbor_{field}": value for field, value in neighbor.items()},
                    "edge_rows": [],
                }
                if f"{other}_index" in row:
                    grouped[group_key]["neighbor_index"] = row[f"{other}_index"]
            # Preserve stored x/y orientation, indexes and any extra evidence columns.
            if row not in grouped[group_key]["edge_rows"]:
                grouped[group_key]["edge_rows"].append(row)
    return list(grouped.values())


def get_neighbors(node_id: Union[str, int], relation_type: Optional[str] = None,
                  *, node_type: Optional[str] = None,
                  node_source: Optional[str] = None) -> List[Dict]:
    """Undirected adjacency, deduplicating reverse rows but preserving edge_rows.

    Bare IDs work only when unambiguous in this file. ``x_source``/``y_source``
    describe node namespaces, not clinical evidence or the source of an edge.
    """
    kg = _load_kg()
    key = _resolve(kg, node_id, node_type, node_source)
    return [] if key is None else _neighbors(kg, key, relation_type)


def _neighbor_key(neighbor):
    return tuple(neighbor[f"neighbor_{field}"] for field in ("id", "type", "source"))


def _path_edge(neighbor, start, end):
    return {**neighbor["edge_rows"][0], "edge_rows": neighbor["edge_rows"],
            "traversal_from": dict(zip(("id", "type", "source"), start)),
            "traversal_to": dict(zip(("id", "type", "source"), end))}


def find_paths(start_node_id: str, end_node_id: str, max_depth: int = 2, *,
               start_node_type: Optional[str] = None, start_node_source: Optional[str] = None,
               end_node_type: Optional[str] = None, end_node_source: Optional[str] = None,
               max_paths: int = 1000) -> List[List[Dict]]:
    """Enumerate simple undirected one/two-hop relation paths, preserving rows.

    Depths other than 1 or 2 are rejected. Exceeding max_paths raises instead of
    silently returning an incomplete result. Paths are associations, not evidence
    of a drug mechanism, efficacy, or a directed causal chain.
    """
    if type(max_depth) is not int or max_depth not in (1, 2):
        raise ValueError("max_depth must be 1 or 2")
    if type(max_paths) is not int or max_paths < 1:
        raise ValueError("max_paths must be a positive integer")
    kg = _load_kg()
    start = _resolve(kg, start_node_id, start_node_type, start_node_source)
    end = _resolve(kg, end_node_id, end_node_type, end_node_source)
    if start is None or end is None or start == end:
        return []
    start_neighbors = _neighbors(kg, start)
    end_neighbors = _neighbors(kg, end) if max_depth == 2 else []
    by_intermediate = {}
    for neighbor in end_neighbors:
        by_intermediate.setdefault(_neighbor_key(neighbor), []).append(neighbor)
    paths = []
    for first in start_neighbors:
        middle = _neighbor_key(first)
        if middle == end:
            paths.append([_path_edge(first, start, end)])
        elif max_depth == 2 and middle != start:
            for second in by_intermediate.get(middle, []):
                paths.append([_path_edge(first, start, middle), _path_edge(second, middle, end)])
                if len(paths) > max_paths:
                    raise ValueError("Path count exceeds max_paths; narrow the input subgraph")
        if len(paths) > max_paths:
            raise ValueError("Path count exceeds max_paths; narrow the input subgraph")
    return paths


def get_disease_context(disease_name: str) -> Dict:
    """Resolve an exact name or unique substring; report ambiguity explicitly."""
    kg = _load_kg()
    matches = _search(kg, disease_name, "disease")
    exact = matches[matches["name"].str.casefold().eq(disease_name.casefold())]
    if not exact.empty:
        matches = exact
    if matches.empty:
        return {"error": "Disease not found"}
    if len(matches) != 1:
        return {"error": "Ambiguous disease name", "candidates": matches.to_dict("records")}
    disease = matches.iloc[0].to_dict()
    key = _resolve(kg, disease["id"], disease["type"], disease["source"])
    neighbors = _neighbors(kg, key)
    drugs = [n for n in neighbors if n["neighbor_type"] == "drug"]
    return {
        "disease_info": disease,
        "associated_genes": [n for n in neighbors if n["neighbor_type"] == "gene/protein"],
        "associated_drugs": drugs,
        "drug_relations": {r: [n for n in drugs if n["relation"] == r]
                           for r in ("indication", "contraindication", "off-label use")},
        "phenotypes": [n for n in neighbors if n["neighbor_type"] == "effect/phenotype"],
        "related_diseases": [n for n in neighbors if n["neighbor_type"] == "disease"],
    }

````
