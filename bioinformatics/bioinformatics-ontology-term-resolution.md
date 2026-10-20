---
name: bioinformatics-ontology-term-resolution
description: "Resolves free-text scientific labels to ontology term IDs and validates existing CURIEs against the EBI Ontology Lookup Service (OLS4). Also looks up prefixes in Bioregistry, resolves compact identifiers via Identifiers.org, maps lab shorthand with ZOOMA, and builds Ontobee term pages. Use whenever an ontology identifier must be produced or checked - annotating tissue, cell type, disease, phenotype, assay, chemical, organism, sex, or developmental stage fields; preparing metadata for GEO, ENA, BioSamples, CELLxGENE, HCA, or ISA-Tab submission; auditing a metadata table of term IDs; checking whether a term is obsolete and what replaced it; or deciding HPO vs HP. Triggers include \"ontology term\", \"ontology ID\", \"CURIE\", \"controlled vocabulary\", \"UBERON\", \"CL:\", \"MONDO\", \"HPO\", \"EFO\", \"ChEBI\", \"NCBITaxon\", \"GO term\", \"PATO\", \"Zooma\", \"Bioregistry\", \"Identifiers.org\", \"Ontobee\", \"annotate this tissue/cell type/disease\", and any request to emit or verify an identifier shaped like PREFIX:0001234."
relations: "bioinformatics-anndata, bioinformatics-bioservices, bioinformatics-gget, bioinformatics-lamindb, data-science-datalad, research-database-lookup"
metadata:
  category: "bioinformatics"
  display-name: "Ontology Term Resolution"
  source-file: "bioinformatics/bioinformatics-ontology-term-resolution.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Resolves free-text scientific labels to ontology term IDs and validates existing CURIEs against the EBI Ontology Lookup Service (OLS4)."
---

# Ontology Term Resolution

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-ontology-term-resolution --output /tmp/bioinformatics-ontology-term-resolution-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Any time an ontology identifier is about to be written down or trusted: annotating a metadata
column, filling a submission template, auditing a table someone else produced, or checking whether
an ID in an old file is still current.

## The rule

**Never write an ontology ID from memory, and never accept one without checking it.**

Ontology IDs are memorable in form and arbitrary in detail. A plausible-looking `UBERON:0002108`
is a real term (small intestine) that is not the liver, and nothing downstream will catch the
substitution — the ID is well-formed, the ontology is right, and the metadata is silently wrong.
Reviewers cannot spot it either, which is why these errors persist into published datasets.

OLS search and ZOOMA emit **candidates**. Validate each selected ID with OLS term detail,
then check its definition against the sample and the target schema before accepting it.
Bioregistry, Identifiers.org, ZOOMA, and Ontobee answer prefix, landing-page, and shorthand
questions — they do not replace that OLS check.

## Which service

| Question | Script | Authority |
| --- | --- | --- |
| What is the term for "left ventricle"? | `scripts/resolve_terms.py` | OLS |
| OLS missed lab shorthand (`PBMC`, `WT`) | `scripts/map_terms.py`, then `validate_terms.py` | ZOOMA proposes; OLS validates the term |
| Is `EFO:0001067` real, current, correctly labelled? | `scripts/validate_terms.py` | OLS |
| Is `HPO` a real prefix? Does `HP:notanid` match the pattern? | `scripts/lookup_prefix.py` | Bioregistry |
| Which landing page should this CURIE open? | `scripts/lookup_prefix.py` | Identifiers.org + Ontobee URLs |

All four scripts take single values or files, emit TSV or JSON, and need no packages beyond the
standard library. Full traps for the non-OLS services are in `references/companion-apis.md`.

## Resolve text to terms

```bash
cd scripts

# one string, constrained to the ontology that should define it
python3 resolve_terms.py "liver" --ontology uberon
```

```
query   rank  curie           iri                                               label  ontology  match_type   strategy  defining_ontology
liver   1     UBERON:0002107  http://purl.obolibrary.org/obo/UBERON_0002107       liver  uberon    exact_label  exact     true
```

```bash
# a column of tissue names; anything not an exact hit is reported, not guessed
python3 resolve_terms.py --input tissues.txt --ontology uberon \
    --exact-only --format tsv -o resolved.tsv

# accept fuzzy fallbacks, then review the partial hits by hand
python3 resolve_terms.py "left ventrical of heart" --ontology uberon --top 3
```

The search escalates `exact` (label and synonym) → `token` → `fulltext` and stops at the first
strategy that returns candidates, reporting which one fired. `--exact-only` disables the ladder
and locally rejects partial, related, broad, narrow, and unscoped synonym matches. Searches
are bounded candidate lists (`--top`), not exhaustive ambiguity checks.
`--branch UBERON:0000465` uses OLS hierarchical ancestry, including part-of/develops-from.

**Read `match_type` before using a result.** `exact_label` and `exact_synonym` establish lexical
agreement (the latter also requires an exact synonym annotation), not correct sample context.
`related_synonym`, `broad_synonym`, `narrow_synonym`, `unspecified_synonym`, and `partial` require
curation. Validate every selected ID; search does not expose obsolescence in its records.
`unresolved` is a legitimate output. See `references/curation-rules.md` before normalising input.

## Validate existing IDs

```bash
python3 validate_terms.py UBERON:0002107 EFO:0001067 UBERON:9999999
```

```
id              status     actual_label                  ontology  replacement     detail
UBERON:0002107  ok         liver                         uberon
EFO:0001067     obsolete   obsolete_parasitic infection  efo       MONDO:0005135   obsolete; replaced by MONDO:0005135
UBERON:9999999  not_found                                                          no such term in the ontology this prefix names
```

Exit code is 1 if anything failed, 0 otherwise, 2 on usage or network trouble — so it works as a
CI gate on a metadata file:

```bash
# id + label columns; catches IDs that exist but are labelled as something else
python3 validate_terms.py --input metadata.tsv --strict

# a tissue column must hold UBERON anatomical entities and nothing else
python3 validate_terms.py --input tissue_ids.tsv \
    --branch UBERON:0000465 --expect-ontology uberon
```

| Status | Meaning | Verdict |
| --- | --- | --- |
| `ok` | Exists, current, consistent with everything asserted | pass |
| `matched_synonym` | Claimed label is a synonym; primary label differs | warn |
| `imported_only` | No defining copy was verified in OLS | warn |
| `not_a_class` | Term is a property or individual | warn |
| `not_found` | No such term | fail |
| `obsolete` | Obsoleted; `replacement` gives the successor when one exists | fail |
| `label_mismatch` | Claimed label matches neither primary label nor recorded synonyms | fail |
| `wrong_ontology` | Right kind of ID, wrong ontology for this column | fail |
| `wrong_branch` | Not a descendant of the required root | fail |
| `malformed_curie` | Not of the form `PREFIX:local` | fail |

`--strict` promotes warnings to failures. `--expect-ontology` checks the identifier namespace,
so a CL term imported into UBERON cannot pass a UBERON-only column. OLS ontology ids and
Bioregistry preferred prefixes are not interchangeable (ORPHA/Orphanet uses OLS `ordo`).
Use `--branch-relation is-a` for subclass-only validation; the default `hierarchical` also
includes part-of/develops-from. A missing/obsolete branch root is a usage error, not a negative
scientific result. `not_found` means absent from this OLS lookup, not proof of global nonexistence.

## Check a prefix or compact identifier

```bash
python3 lookup_prefix.py HP HPO HP:0001250 HPO:0001250
```

```
query        status          preferred_prefix  canonical_curie  pattern    detail
HP           ok              HP                                 ^\d{7}$
HPO          synonym_prefix  HP                                 ^\d{7}$    'HPO' is a synonym of preferred prefix HP
HP:0001250   ok              HP                HP:0001250       ^\d{7}$
HPO:0001250  synonym_prefix  HP                HP:0001250       ^\d{7}$    'HPO' is a synonym of preferred prefix HP
```

Bioregistry accepts synonym prefixes. Identifiers.org does not — `HPO:0001250` is HTTP 400.
Use the preferred prefix for Bioregistry, then verify the OLS namespace/IRI. The bundled
validator handles both `ORPHA:558` and OLS’s `Orphanet:558`; this is not a universal alias rule. Landing-page columns come from
Bioregistry mappings (`providers.miriam`, `mappings.ontobee`), not from templating that
preferred prefix: `ORPHA:558` is a 400, `orphanet:558` is a 200, and OBA has no Identifiers.org
namespace at all. Empty cells mean the service does not host the prefix. This script does
**not** say the term exists; that is still `validate_terms.py`.

## Map lab shorthand (ZOOMA)

```bash
# after resolve_terms.py returned unresolved / partial
python3 map_terms.py PBMC --ontology cl --high-confidence-only
```

`--ontology` is required by this client; it requests defining terms in the selected ontologies.
The public v2 compatibility endpoint remains supported, while current ZOOMA docs also expose v3.
HIGH/GOOD are ranking buckets, not calibrated probabilities or exact matches. The legacy `safe`
column and `zooma_safe` label mean only HIGH/GOOD; `--exact-only` remains an alias for the
confidence filter. `evidence`/`source` come from underlying `derivedFrom` provenance, because
the outer wrapper can say `ZOOMA_INFERRED_FROM_CURATED` even for embedding matches.
Run `validate_terms.py` and review the meaning before accepting a candidate.

## API behaviour that will mislead you

Reviewed on 2026-10-01 against current official documentation/source and public HTTP probes.
Counts and records are lookup-date snapshots. Full detail in `references/ols4-api.md`.

| Trap | Consequence |
| --- | --- |
| `exact=true` is exact **token** matching | `liver` returns 161 hits in UBERON; adding `queryFields=label` returns 1 |
| `/search` never returns `is_obsolete` or `term_replaced_by` | Named in `fieldList` they are dropped silently; only term detail can answer "is this ID still current" |
| `ontology=efo` returns MONDO and CL hits | Ontologies import each other; filter on the CURIE prefix yourself |
| The same term appears once per importing ontology | Deduplicate on `obo_id`, keep `is_defining_ontology: true` |
| An `obo_id` query can miss a term | IRI fallback remains necessary for Orphanet; the former MONDO index gap is now fixed |
| `obsoletes=true` on the v1 search API | Currently selects obsolete-only results; the helper merges two queries when inclusion is requested |
| `synonym` combines scopes | `iecur` is a related synonym of liver; it must not become an exact synonym match |
| IRIs are not all OBO PURLs | EFO and Orphanet use their own namespaces — resolve IRIs, do not template them |
| OxO has changed | OxO2 is live and supports compatibility routes; inspect mapping predicates and provenance, not just cross-reference reachability |
| A branch check does not exclude cell types from anatomy | CARO puts `cell` under `anatomical structure`; constrain the prefix too |
| ZOOMA confidence and provenance | HIGH can be lexical and GOOD can be a narrower organ part; confidence is not an acceptance decision |
| Identifiers.org synonym prefixes | `HPO:0001250` is HTTP 400; Bioregistry accepted the same CURIE |
| Identifiers.org encoded colon | `HP%3A0001250` is HTTP 400; the path must keep `:` |
| Bioregistry `preferred_prefix` is not the Identifiers.org namespace | `ORPHA:558` is 400; `orphanet:558` is 200. `hp:0001250` and `chebi:15377` are 400 because those namespaces embed the prefix in the LUI. Use `providers.miriam` from `/api/reference/{CURIE}`; omit the URL when that mapping is missing (OBA, XAO, ECTO) |
| Ontobee search | HTML page only — no JSON API; do not scrape it |

## Choosing the ontology

MONDO for disease, HP for phenotype, UBERON for tissue, CL for cell type, EFO for assay, ChEBI for
compounds and NCBITaxon for organism. PATO sex/`normal` terms are appropriate only when the
target schema permits them and the source data establish the relevant state; missing disease
or a control-group label does not establish health. Prefix-to-OLS-id mappings (`HP`
is served as `hp`, `Orphanet` as `ordo`), branch roots for `--branch`, and the overlapping-ontology
judgement calls are in `references/ontology-registry.md`.

## Reporting results

Give the ID **and** the label, and say how each was matched. A table of bare IDs cannot be
reviewed. State unresolved terms explicitly rather than filling them with the nearest hit.

Record the lookup date, ontology identifier, and ontology version IRI or release metadata
when available, alongside the original input and selected term IRI. OLS serves changing
ontology releases, so a live validation is evidence for that lookup date; preserve the
response or exported mapping when an analysis must be reproduced. Fetch `GET https://www.ebi.ac.uk/ols4/api/ontologies/{ontology}` for `config.versionIri`,
`config.version`, and `loaded`/`updated`; these may be null. A live OLS check does not validate
against an archive’s pinned ontology release. Use that release and its validator for submission.

## References

- `references/ols4-api.md` — endpoints, parameters, response fields, and every verified OLS trap.
- `references/companion-apis.md` — Bioregistry, Identifiers.org, ZOOMA, and Ontobee: when to use
  each, and the traps that make an unfiltered or synonym-prefix call look successful.
- `references/ontology-registry.md` — prefix/ontology-id table, branch roots, which ontology owns
  which concept.
- `references/curation-rules.md` — candidate-selection procedure, normalisations to retry,
  auditing an existing table, obsolete terms, cross-ontology mapping.


## Runtime notes

### Environment and dependencies

Requires Python 3.11+. Scripts use only the standard library - no third-party packages. Needs network access to https://www.ebi.ac.uk/ols4, https://bioregistry.io, https://resolver.api.identifiers.org, and https://www.ebi.ac.uk/spot/zooma (all public, no API key).

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/companion-apis.md`](#resource-9154d5b5880cafc2)
- [`references/curation-rules.md`](#resource-9f4a98b34bd2ac64)
- [`references/ols4-api.md`](#resource-b99b94e8345fc24f)
- [`references/ontology-registry.md`](#resource-3cb77643c8813693)
- [`scripts/id_client.py`](#resource-a53bbce1efeddf3e)
- [`scripts/lookup_prefix.py`](#resource-c02cf41091b5ffc8)
- [`scripts/map_terms.py`](#resource-4063d0fd9df5ab2e)
- [`scripts/ols_client.py`](#resource-f31a1621d8a42708)
- [`scripts/resolve_terms.py`](#resource-06b454811796e933)
- [`scripts/validate_terms.py`](#resource-053ae84e9565ba7f)
- [`scripts/zooma_client.py`](#resource-a87fa2355c98d2f9)

<a id="resource-9154d5b5880cafc2"></a>

### `references/companion-apis.md`

<!-- embedded-resource: {"path":"references/companion-apis.md","encoding":"utf-8","bytes":9592,"sha256":"1f5d3aa7027fc4d144c838d17645f2665a54793ead7d59ef7f10aa7fd369573a"} -->
````markdown
# Companion identifier services

OLS verifies terms in its loaded ontology releases. The four services below answer
different questions. Reviewed 2026-10-01 against official schemas/source and public
read-only requests; endpoint results and registry mappings can change.

| Service | Use it for | Do not use it for |
| --- | --- | --- |
| Bioregistry | Is this prefix real? Does the local id match the recorded pattern? What is the preferred prefix? | Whether the term exists or is obsolete |
| Identifiers.org | Landing-page URLs from Bioregistry `providers.miriam` | Synonym prefixes (`HPO:…`); templating `preferred_prefix`; existence checks |
| ZOOMA | Mapping lab shorthand OLS cannot lexical-match | Unfiltered annotate; writing an ID without OLS validation |
| Ontobee | The OBO Foundry HTML/RDF page for a term IRI | Search, validation, or routine resolution — there is no JSON search API |

## Bioregistry

Base URL: `https://bioregistry.io/api`. No API key. Official
[usage guide](https://bioregistry.io/usage) and [OpenAPI schema](https://bioregistry.io/openapi.json).
These are individual-resource lookups and an unpaged prefix search, not paginated term searches.

| Endpoint | Question |
| --- | --- |
| `GET /registry/{prefix}` | What is this prefix? Accepts synonyms. |
| `GET /reference/{CURIE}` | Is the local id well-formed, and which providers resolve it? |
| `GET /search?q=` | Prefix search. Returns `[[canonical, synonym], …]`. |

Useful record fields: `prefix` (canonical, usually lowercase), `preferred_prefix`
(`HP`, `CHEBI`), `pattern` (regex for the **local** id only), `example`,
`uri_format` (`$1` is the local id), `synonyms`, `mappings.ols`,
`mappings.ontobee`, `mappings.miriam`.

`lookup_prefix.py` wraps the first two endpoints.

### Trap — synonym prefixes resolve here and fail elsewhere

```
GET /registry/HPO          -> 200, prefix=hp, preferred_prefix=HP, synonyms=["hpo"]
GET /reference/HPO:0001250 -> 200, same providers as HP:0001250
GET https://resolver.api.identifiers.org/HPO:0001250
                           -> 400, "NOT A NAMESPACE"
```

If a metadata file writes `HPO:0001250`, Bioregistry will accept the synonym while
Identifiers.org rejects it. `HP:0001250` works for both OLS and Identifiers.org. Do not
generalize this to every prefix: Bioregistry prefers `ORPHA`, OLS uses `Orphanet`/`ordo`,
and Identifiers.org uses `orphanet`. Verify the mapping and IRI, not only capitalization.

### Trap — 404 is two different failures

`/reference/{CURIE}` returns HTTP 404 with a JSON `detail` for both:

- unknown prefix: `"Prefix not found: …"`
- known prefix, bad local id: `"invalid identifier: hp:notanid for pattern ^\\d{7}$"`

Read `detail`. Treating both as "no such prefix" hides a well-formed-prefix,
malformed-local-id error. Client-side `re.fullmatch(pattern, local)` is the
same check and does not need a network call once you have the record.

### Trap — `pattern` is the local id, not the CURIE

`HP` has `pattern: ^\d{7}$`. `0001250` matches; `HP:0001250` does not. Never
run the regex against the whole CURIE.

## Identifiers.org

Resolver: `https://resolver.api.identifiers.org/{CURIE}`. [Resolver API documentation](https://docs.identifiers.org/pages/api.html). No API key.
This returns provider URLs in one response, not paginated ontology terms. No provider
URL or successful resolver response proves that the term exists in its underlying database.

A successful body is `{apiVersion, errorMessage: null, payload: {resolvedResources: […]}}`.
Each resource has `compactIdentifierResolvedUrl`, `providerCode`, `official`,
and `recommendation.recommendationIndex`.

### Trap — preferred prefix is not the Identifiers.org namespace

Bioregistry `preferred_prefix`, OLS CURIE spelling, and MIRIAM namespaces can differ,
and not every prefix has a MIRIAM mapping:

```
GET /reference/orphanet:558  -> providers.miriam = https://identifiers.org/orphanet:558
GET resolver/ORPHA:558       -> 400 NOT A NAMESPACE   (preferred_prefix is ORPHA)
GET resolver/orphanet:558    -> 200
GET /reference/OBA:0000001   -> no providers.miriam   (OBA, XAO, ECTO have none)
GET resolver/hp:0001250      -> 400                   (namespace embeds HP: in the LUI)
GET resolver/CHEBI:15377     -> 200
GET resolver/chebi:15377     -> 400
```

Always take the landing page from `/api/reference/{CURIE}` `providers.miriam`.
Leave the column empty when that mapping is missing. Do not template
`https://identifiers.org/{preferred_prefix}:{local}` — that is how
`ORPHA:558` and `OBA:0000001` become dead links next to a rejection note.

### Trap — do not encode the colon

`https://resolver.api.identifiers.org/HP:0001250` works.
`https://resolver.api.identifiers.org/HP%3A0001250` is HTTP 400
("NOT A NAMESPACE"). Leave `:` unencoded in the path.

A 400 body still parses as JSON — `errorMessage` is set and
`resolvedResources` is null. That is a rejected compact identifier, not a
transport failure. Timeouts, malformed JSON and 5xx responses are service failures;
`lookup_prefix.py` retains the registry-supplied URL and labels it unverified rather than
claiming the identifier was rejected. Only a resolver rejection blanks that URL.

## ZOOMA

Bundled compatibility route: `GET https://www.ebi.ac.uk/spot/zooma/v2/api/services/annotate`.
No API key or pagination. The client uses a 60-second timeout and limits returned rows locally.
Current [official docs source](https://github.com/EBISPOT/zooma2/blob/dev/frontend/src/pages/docs/api.tsx)
also describes v3 JSON mapping/streaming routes; this client deliberately retains the supported
[v2 contract](https://github.com/EBISPOT/zooma2/blob/dev/backend/src/main/java/uk/ac/ebi/zooma2/api/v2/ZoomaApiV2.java).

| Parameter | Effect |
| --- | --- |
| `propertyValue` | Free-text string. |
| `propertyType` | Optional context such as `organism part` or `cell type`. |
| `filter` | The client requires `ontologies:[uberon],defining_only:[true]`; the service itself allows omission. |

Ontology restrictions select targets; `defining_only:[true]` excludes imported namespaces.
Omitting `required` permits available curated sources. The older `required:[none]` was not a
requirement of the API and is no longer sent. Do not use `ontologies:[none]` to disable ontology
matching: the current v2 adapter interprets that legacy sentinel as no ontology restriction.

Hits contain `confidence` (`HIGH`, `GOOD`, `MEDIUM`, `LOW`), `semanticTags` (IRIs),
`annotatedProperty`, `provenance`, and often `derivedFrom`. Unknown IRI namespaces remain
unconverted rather than being turned into plausible CURIEs by splitting a URL.

### Confidence and provenance are not curation verdicts

Current v2 source assigns HIGH to full curated/label/synonym matches; other scores are bucketed.
These are ranking categories, not calibrated correctness probabilities. In the review's live
`liver` query, the organ was HIGH while several narrower liver parts were GOOD.

The v2 outer wrapper always uses `ZOOMA_INFERRED_FROM_CURATED`, including underlying
`OLS_TEXT_TAGGER` and `OLS_EMBEDDING` matches. `flatten_hit()` reports evidence/source from
`derivedFrom` and retains the full available provenance chain in JSON. Do not infer human
curation from the outer evidence label. See the official
[annotation adapter](https://github.com/EBISPOT/zooma2/blob/dev/backend/src/main/java/uk/ac/ebi/zooma2/api/v2/dto/V2AnnotationDto.java)
and [confidence logic](https://github.com/EBISPOT/zooma2/blob/dev/backend/src/main/java/uk/ac/ebi/zooma2/api/v2/dto/V2ConfidenceLevel.java).

`map_terms.py --high-confidence-only` retains HIGH/GOOD candidates. `--exact-only` is a legacy
alias for that confidence filter, unrelated to OLS lexical exactness. Legacy output names
`safe` and `zooma_safe` also mean only HIGH/GOOD. Always check each candidate's OLS term detail,
definition, synonym scope, schema and sample context before writing the annotation.

## Ontobee

Ontobee is the default linked-data server for most OBO Foundry ontologies.
It serves an HTML page and RDF for a term IRI. It is not a resolver and it
has no JSON search API.

Term page:

```
https://ontobee.org/ontology/{PREFIX}?iri={url-encoded IRI}
```

`lookup_prefix.py` builds this only when the registry record has
`mappings.ontobee`, using that value (not `preferred_prefix`) plus
`uri_format`. Example: `HP:0001250` →
`https://ontobee.org/ontology/HP?iri=http%3A%2F%2Fpurl.obolibrary.org%2Fobo%2FHP_0001250`.
Orphanet has no `mappings.ontobee` — the templated `ORPHA` / `ORDO` page is
HTTP 500 — so that cell stays empty.

HTML keyword search (`/search?ontology=UBERON&keywords=liver`) is a browser
page, not an API — do not scrape it. For text → ID use OLS (or ZOOMA for
shorthand). For ID → verdict use OLS.

SPARQL is available at the Hegroup endpoint documented on
https://ontobee.org/tutorial/sparql, for axiom queries OLS does not expose.
The graph URI pattern (`http://purl.obolibrary.org/obo/merged/FOO`) is not
reliable; do not put SPARQL in a routine resolve/validate path.

## Which call to make

1. Prefix looks wrong, or you need a landing page → `lookup_prefix.py`.
2. Free text, expected ontology known → `resolve_terms.py` (OLS).
3. OLS returned unresolved / partial on lab shorthand → `map_terms.py`, then
   `validate_terms.py` on every CURIE you might keep.
4. You already have a CURIE → `validate_terms.py` (OLS). Optionally
   `lookup_prefix.py` first if the prefix itself might be a synonym.
5. You want the OBO Foundry page for a known IRI → the Ontobee URL from
   `lookup_prefix.py`, not a new search.

````

<a id="resource-9f4a98b34bd2ac64"></a>

### `references/curation-rules.md`

<!-- embedded-resource: {"path":"references/curation-rules.md","encoding":"utf-8","bytes":6081,"sha256":"3f5a7fa7eafb4b0bd40cebfe53df6886705ae788454f378f3f22e1238d67bd69"} -->
````markdown
# Curation rules

How to choose among candidates, and what to do when the honest answer is "no term".

## The decision procedure

Run it per string. Stop at the first step that gives a defensible answer.

1. **Exact label match in the expected ontology, from its defining ontology.** Check its
   definition, current term detail, organism/context and target-schema constraints before accepting.
   Multiple exact candidates require disambiguation; a bounded top-hit list is not exhaustive.
2. **Exact synonym match with an exact synonym annotation.** Apply the same context checks and
   record the primary label. A related/broad/narrow or unscoped synonym is a curation candidate,
   even when its spelling exactly matches the input.
3. **Exact match, wrong ontology.** Usually a category error in the source column, not a naming
   problem — `hepatocyte` in a tissue field means the column mixes tissue and cell type. Fix the
   column, do not force a match.
4. **Partial match only.** Do not accept silently. Either:
   - normalise the input and retry (see below), or
   - present the top candidates with their labels and let a human choose, or
   - mark it unresolved.
5. **Nothing.** Mark unresolved and say so. An unresolved row is a correct output.

`resolve_terms.py` implements steps 1–4's search side and labels every hit `exact_label`,
`exact_synonym`, scoped/unscoped synonym matches, or `partial`. The judgement about a match is yours;
the tool will not make it for you.

## Normalisations worth retrying

Cheap rewrites that convert a `partial` into an `exact_label`, in rough order of yield:

- Separate preparation and donor notes from anatomy, preserving them in other fields. Do not
  reduce `Liver - left lobe [FFPE]` to `liver`: the left-lobe qualifier carries anatomy.
- Expand lab shorthand: `PBMC` → `peripheral blood mononuclear cell`, `WT` → the actual genotype,
  `M`/`F` → `male`/`female` only with an explicit source codebook.
- Reverse an inverted phrase: `ventricle, left` → `left ventricle`, `cortex, kidney` → `kidney
  cortex`.
- Singularise: `hepatocytes` → `hepatocyte`. Check the actual label; labels are not universally singular.
- Anglicise or Americanise: ontology labels vary; try both `oesophagus` and `esophagus`.
- Strip species prefixes: `human liver` → `liver` (species belongs in a separate NCBITaxon field).

Do **not** normalise away hyphens, Greek letters, digits, or capitalised gene symbols — `CD4-positive`
and `alpha-beta T cell` mean what they say, and `normalize_label()` deliberately folds only case and
whitespace.

When plain search keeps failing on lab shorthand, run `map_terms.py` with `--ontology` set
(see `companion-apis.md`). ZOOMA can combine curated, lexical and embedding evidence. Inspect underlying provenance;
its v2 wrapper can call non-curated matches `ZOOMA_INFERRED_FROM_CURATED`. Every HIGH/GOOD
CURIE still goes through `validate_terms.py` before it is written down.

## What "unresolved" should look like

Never invent an ID to fill a cell. An unresolved row carries the original string, an empty ID, and
the reason. Downstream that is a visible gap; an invented `UBERON:0002108` is a silent error that
survives review because it looks exactly like a real ID.

If a concept genuinely has no term and the project depends on it, the route is a new-term request
to the ontology (GitHub issue on the ontology's tracker, with a definition and a reference), not a
locally minted identifier.

## Auditing an existing metadata table

The high-yield checks, in order:

1. **Every ID exists.** `validate_terms.py --input table.tsv`.
2. **No obsolete IDs.** Obsolete terms carry `term_replaced_by` often enough that the fix is
   straightforward — but apply replacements deliberately, since a replacement can be broader or
   narrower than the original.
3. **Labels match IDs.** Supply the label column. Mismatches are where copy-paste drift and
   hallucinated IDs surface: the ID is real, the label is real, and they describe different things.
4. **Right ontology per column.** `--expect-ontology`.
5. **Right branch per column.** `--branch`, remembering it does not exclude cell types from
   anatomy (`ontology-registry.md`).

`--strict` turns warnings into failures, which is the right setting for a CI gate. Warnings are
`matched_synonym` (label is a synonym rather than the primary label), `imported_only` (no defining copy verified by this lookup), and `not_a_class`.

## Obsolete terms

Obsoletion is not deletion — the ID keeps resolving, and its label is usually prefixed
`obsolete_`. That prefix is a useful smell in any metadata file:

```
EFO:0001067  obsolete_parasitic infection  ->  replaced by MONDO:0005135
```

Some obsolete terms have no replacement, only a `consider` annotation or nothing at all. Then the
term must be re-curated by hand; there is no automatic answer.

## Cross-ontology mapping

[OxO2](https://github.com/EBISPOT/oxo2) is live with compatibility APIs. The bundled scripts
do not perform cross-ontology mapping; two source-grounded routes are:

- **Term cross-references.** `term_detail(curie)["annotation"]["database_cross_reference"]` lists
  cross-reference candidates — `UBERON:0002107` carries `MESH:D008099`, `NCIT:C12392`, `FMA:7197`, `UMLS:C0023884`,
  and more.
- **SSSOM mapping sets** published by Monarch and the OBO community, when provenance and mapping
  predicates (`skos:exactMatch` vs `closeMatch`) matter.

Cross-references are asserted by curators at varying confidence and are not all `exactMatch`.
Treat a single xref as a lead, not a proof, when the mapping drives analysis rather than display.

```python
from ols_client import term_detail
xrefs = (term_detail("UBERON:0002107") or {}).get("annotation", {}).get(
    "database_cross_reference", []
)
```

## Reporting

When you hand back resolved terms, give the ID *and* the label, and say how each was matched. A
table of bare IDs cannot be reviewed — no reader can tell `UBERON:0002107` from `UBERON:0002108`
by eye, which is precisely why invented IDs survive review.

````

<a id="resource-b99b94e8345fc24f"></a>

### `references/ols4-api.md`

<!-- embedded-resource: {"path":"references/ols4-api.md","encoding":"utf-8","bytes":7673,"sha256":"5587c100ac32e5c0889c1f1940987002619c7b1f48a26f61337d4228b75d3260"} -->
````markdown
# EBI OLS4 API reference

Reviewed 2026-10-01 against the [official OpenAPI description](https://www.ebi.ac.uk/ols4/v3/api-docs),
[compatibility API guide](https://www.ebi.ac.uk/ols4/ols3help),
[current implementation](https://github.com/EBISPOT/ols4/tree/dev/backend/src/main/java/uk/ac/ebi/spot/ols/controller/api/v1),
and unauthenticated public requests. The bundled client uses the OLS3-compatible `/api`
interface; `/api/v2` is a different response contract. No API key is needed.

Base URL: `https://www.ebi.ac.uk/ols4/api`. Send a descriptive User-Agent, keep concurrency low,
and back off on 429 or transient server errors. Treat HTML or malformed JSON as service failure,
not an empty scientific result. The client retries transient failures three times.

## `GET /search` — text to candidates

| Parameter | Effect |
| --- | --- |
| `q` | Required query text. |
| `ontology` | Comma-separated OLS ids (`uberon`, `ordo`), selecting ontology documents, including imports. |
| `type` | Entity type; the helper requests `class`. |
| `queryFields` | `label,synonym` for a restricted lexical search; omitted for all indexed fields. |
| `exact` | Match mode, not proof of exact label equality; check the returned strings locally. |
| `obsoletes` | Current v1 implementation filters on this boolean: `false` current-only, `true` obsolete-only. |
| `local` | `true` excludes imported copies; not enabled by the bundled search by default. |
| `allChildrenOf` | Term IRI, encoded once by query serialization. Hierarchical descendants include is-a, part-of, develops-from. |
| `childrenOf` | Current v1 implementation uses the same hierarchical-ancestor filter as `allChildrenOf`; do not assume direct-child-only semantics. |
| `rows`, `start` | Page length and zero-based result offset, not a page number. |
| `fieldList` | Fields to return, comma-separated. |
| `groupField` | Current implementation groups by IRI for any value other than `false`; the helper instead deduplicates locally. |

Response: `response.numFound`, `response.start`, `response.docs`. The helper requests `iri`,
`obo_id`, `label`, `synonym`, scoped `exact_synonyms`, `related_synonyms`, `broad_synonyms`,
`narrow_synonyms`, `ontology_name`, `is_defining_ontology`, `type`, `short_form`.
The plural scoped synonym fields are now supported. `synonym` is their combined lexical list.

A live snapshot illustrates why local classification matters:

```text
q=liver&ontology=uberon&exact=true                   -> 161 hits
q=liver&ontology=uberon&exact=true&queryFields=label -> 1 hit
```

`iecur` and `jecur` are **related** synonyms of liver in the reviewed release. Matching their
spelling does not make the synonym relation exact. `--exact-only` retains exact labels and
explicit exact-synonym matches, rejecting other scopes and partial matches.

`is_obsolete` and `term_replaced_by` are still omitted from search records, even if requested.
The public description says `obsoletes=true` includes obsolete terms, but the current source
and live probe show an obsolete-only filter. `search(..., include_obsolete=True)` therefore
merges a current-only query and an obsolete-only query (up to `rows` from each).

`ontology=uberon&q=hepatocyte` returns imported `CL:0000182`; adding `local=true` removes it.
A search restricted to an ontology document does not enforce a required CURIE namespace.
Use term validation with `--expect-ontology` before accepting the result.

The same IRI can occur in several ontology documents. Deduplicate and prefer defining copies,
but remember that a bounded search can miss competing exact matches or the defining copy.
Do not treat the first result or an exact spelling as an automatic annotation decision.

## `GET /ontologies/{ontology}/terms?obo_id={CURIE}` — term detail

Returns `_embedded.terms`; a missing term can return 404. Inspect `is_obsolete`,
`term_replaced_by`, `is_defining_ontology`, the definition, and `obo_synonym` (including scope).
OLS is a lookup index of ontology releases, not proof that an annotation fits a sample.

```text
EFO:0001067 -> obsolete_parasitic infection
is_obsolete: true
term_replaced_by: http://purl.obolibrary.org/obo/MONDO_0005135
```

Replacement values are IRIs. The helper converts only recognized OBO/EFO/Orphanet namespaces;
unknown replacement IRIs remain visible unchanged. Never split an arbitrary URL's last
underscore and assume it is an ontology CURIE. Replacements and `consider` annotations need
separate review; do not assume they are semantically interchangeable with the obsolete term.

## `GET /terms?iri={IRI}` — copies and index fallback

A missing `obo_id` index entry is not proof of nonexistence. The client tries known IRI patterns,
queries OLS, follows all HAL `_links.next` pages, and prefers the home defining copy.
`_resolved_via` and `_home_ontology` record that choice.

`MONDO:0000001` now resolves directly by `obo_id`; the older index-hole example is fixed.
`Orphanet:558` still required IRI fallback at review. `ORPHA:558` (Bioregistry's preferred form)
and `Orphanet:558` use home ontology `ordo` and the same Orphanet IRI template.
An imported-only result warns; it does not prove the source ontology deleted the term.
A failed fallback means not found **in this OLS lookup**, not in every ontology source.

| Namespace | Candidate IRI pattern, requiring subsequent OLS confirmation |
| --- | --- |
| OBO | `http://purl.obolibrary.org/obo/{PREFIX}_{local}` |
| EFO | `http://www.ebi.ac.uk/efo/EFO_{local}` |
| Orphanet / ORPHA | `http://www.orpha.net/ORDO/Orphanet_{local}` |

Other namespace conventions need a registry-supplied or original IRI, not speculative rewriting.

## Hierarchy and release provenance

Follow term `_links.hierarchicalAncestors.href` for all hierarchical relations; follow
`_links.ancestors.href` for subclass/is-a ancestry only. The client follows pagination,
upgrades service-generated HTTP links to HTTPS, and fails on incomplete traversal rather than
returning a false `wrong_branch`. An empty ancestor set is meaningful only after a successful
complete response. `validate_terms.py --branch-relation is-a` selects subclass-only checks;
the default and search `--branch` include hierarchical relations.

A part of an organ is not necessarily a subclass of that organ. CARO also places cell under
anatomical structure, so even a valid ancestry test cannot enforce a tissue-only namespace.
Use both branch and namespace constraints. The validator accepts the branch root itself;
search descendant filtering need not include the root. The root must be current.

`GET /ontologies/{id}/terms/roots` is a presentation of ontology roots, which may include imported
upper-level terms. Use explicit schema-approved roots instead of interpreting this as a category
contract. `GET /ontologies/{id}` provides `config.versionIri`, `config.version`, `loaded`, and
`updated` (nullable). Preserve these, lookup time, original input, selected IRI and raw responses.
OLS's currently loaded release can differ from a submission schema's pinned release.

## Related services

See `companion-apis.md` for Bioregistry, Identifiers.org, ZOOMA and Ontobee.
[OxO2](https://github.com/EBISPOT/oxo2) is now live at `https://www.ebi.ac.uk/spot/oxo/`;
the legacy `/api/search` route returned HAL JSON in this review. The blanket statement that
OxO is retired and every API route returns HTML is incorrect. This skill does not implement
an OxO client. For cross-ontology work inspect the current service contract, mapping predicate,
provenance and inference distance, or use a published SSSOM mapping set. Bare database xrefs
are leads, not guaranteed `skos:exactMatch` assertions.

````

<a id="resource-3cb77643c8813693"></a>

### `references/ontology-registry.md`

<!-- embedded-resource: {"path":"references/ontology-registry.md","encoding":"utf-8","bytes":6285,"sha256":"87db030511c7ffbde8e049e1219bd98113fa3d87d95bd454aedec097c0e8125c"} -->
````markdown
# Ontology registry

Which ontology owns which kind of term, what OLS calls it, and a branch root to constrain against.
Branch IDs/labels below were rechecked through public OLS on 2026-10-01. These are
starting points, not a substitute for the target schema's ontology/release constraints.

## Prefix to OLS ontology id

The OLS ontology id is almost always the lowercased CURIE prefix. Note the exceptions.

| CURIE prefix | OLS id | Covers |
| --- | --- | --- |
| `UBERON` | `uberon` | Anatomy, tissues, organs, body fluids (cross-species) |
| `CL` | `cl` | Cell types |
| `CLO` | `clo` | Cell lines |
| `MONDO` | `mondo` | Diseases (the merged disease ontology; prefer over DOID/NCIT) |
| `DOID` | `doid` | Human Disease Ontology (largely subsumed by MONDO) |
| `HP` | `hp` | Human phenotypic abnormalities — **id is `hp`, not `hpo`**. `HPO` is a Bioregistry synonym; Identifiers.org rejects `HPO:…` |
| `EFO` | `efo` | Experimental factors, assays, platforms, cell lines |
| `CHEBI` | `chebi` | Chemical entities, drugs, metabolites |
| `NCBITaxon` | `ncbitaxon` | Organisms |
| `GO` | `go` | Biological process, molecular function, cellular component |
| `OBI` | `obi` | Assays, devices, protocols, study design |
| `PATO` | `pato` | Qualities — sex, colour, magnitude, `normal` |
| `SO` | `so` | Sequence features |
| `HsapDv` | `hsapdv` | Human developmental stages |
| `MmusDv` | `mmusdv` | Mouse developmental stages |
| `ENVO` | `envo` | Environmental materials and biomes |
| `FOODON` | `foodon` | Food |
| `NCIT` | `ncit` | NCI Thesaurus (clinical/oncology breadth) |
| `MS` | `ms` | Mass spectrometry instruments and methods |
| `BAO` | `bao` | BioAssay descriptions |
| `Orphanet` | **`ordo`** | Rare diseases — id is `ordo`, prefix in CURIEs is `Orphanet`, and OLS reports `preferredPrefix: ORDO` |

For **Cellosaurus** cell-line identity and contamination information, use the
[official Cellosaurus API documentation](https://api.cellosaurus.org/) when OLS does not
carry the needed record. Check service coverage rather than assuming every scientific
vocabulary or accession is an OLS class.

## Branch roots for constraint checks

Pass these to `--branch` to assert a term is the right *kind* of thing.

| Root | Label | Use for |
| --- | --- | --- |
| `UBERON:0001062` | anatomical entity | any anatomy |
| `UBERON:0000465` | material anatomical entity | tissues and organs |
| `CL:0000000` | cell | cell types |
| `MONDO:0700096` | human disease | human disease fields |
| `HP:0000118` | Phenotypic abnormality | phenotype fields |
| `CHEBI:24431` | chemical entity | compounds |
| `NCBITaxon:1` | root | organisms |
| `OBI:0000070` | assay | assay fields |
| `PATO:0000001` | quality | qualities including sex |
| `GO:0008150` | biological_process | GO BP only |
| `GO:0003674` | molecular_function | GO MF only |
| `GO:0005575` | cellular_component | GO CC only |
| `EFO:0000001` | experimental factor | EFO breadth |
| `SO:0000110` | sequence_feature | sequence features |
| `HsapDv:0000001` | life cycle | human developmental stage |
| `MmusDv:0000001` | life cycle | mouse developmental stage |
| `ENVO:00010483` | environmental material | environmental samples |
| `CLO:0000031` | cell line | cell lines |
| `NCIT:C7057` | Disease, Disorder or Finding | NCIT disease subtree |
| `DOID:4` | disease | DOID subtree |

`MONDO:0000001` (`disease`) now resolves by `obo_id`; `MONDO:0700096` is the narrower
human-disease root. Neither is a universal root for nonhuman studies.

A branch check does not substitute for a prefix check. CARO places `cell` under
`anatomical structure`, so cell types pass an anatomy branch test. Constrain both.

## Choosing between overlapping ontologies

- **Disease: MONDO.** It is the merge target for DOID, Orphanet, OMIM, and NCIT disease terms, and
  it carries cross-references back to all of them. Use DOID or NCIT only when a downstream
  consumer demands that namespace.
- **Disease vs phenotype.** MONDO for the diagnosis (`asthma`), HP for the observed abnormality
  (`Wheezing`). Metadata fields usually want one or the other, not either.
- **Tissue vs cell type.** UBERON for the sample's anatomical origin, CL for what the cells are.
  `liver` is UBERON, `hepatocyte` is CL — even though a search for `hepatocyte` restricted to
  `uberon` will return the CL term as an imported copy.
- **Assay: EFO first, OBI second.** Genomics platforms and library strategies are richer in EFO;
  OBI is better for general laboratory assay classes.
- **Chemicals: ChEBI** for anything with a structure. Drug products by trade name belong in
  a drug vocabulary (RxNorm, DrugBank), not ChEBI.
- **Sex: PATO** (`PATO:0000384` male, `PATO:0000383` female) when required by the target
  schema. Preserve distinctions among phenotypic sex, chromosomal sex and gender; do not
  infer one from another or guess from ambiguous codes.
- **"Normal" / healthy control:** some schemas explicitly permit `PATO:0000461` (`normal`)
  for a documented non-diseased state. It is not a filler for missing disease data. A control
  arm, untreated sample, or unknown diagnosis is not sufficient evidence of health.

## Common metadata fields and their expected ontology

These are common choices; both field names and permitted ontologies can change by archive:

| Concept | Ontology |
| --- | --- |
| tissue / organ / anatomical site | UBERON |
| cell type | CL |
| cell line | CLO, or Cellosaurus for identity and contamination status |
| disease | MONDO; schema-specific normal/missing values |
| phenotype | HP |
| organism | NCBITaxon |
| assay / platform | EFO |
| developmental stage | HsapDv, MmusDv |
| sex | PATO |
| chemical / treatment compound | ChEBI |
| environmental material | ENVO |

Submission schemas — CELLxGENE, HCA, ENA/BioSamples checklists, ISA-Tab configurations — pin both
the field names and the permitted ontologies, and they revise them. Read the schema version the
submission targets rather than relying on this table or on memory. A currently valid OLS term can fail a schema
pinned to an older release or restricted subset. For example, consult the current
[CELLxGENE schema source](https://github.com/chanzuckerberg/single-cell-curation/tree/main/schema)
and the specific version used by the submission.

````

<a id="resource-a53bbce1efeddf3e"></a>

### `scripts/id_client.py`

<!-- embedded-resource: {"path":"scripts/id_client.py","encoding":"utf-8","bytes":11815,"sha256":"846c07f686984a4424b9413d2f53ff827a698f480e0aa6321431e240e89acabc"} -->
````python
#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Prefix and compact-identifier helpers for Bioregistry and Identifiers.org.

OLS checks whether a term is present and current in its loaded release. These
services answer a different question: is this prefix real, is the local id
well-formed, and which landing pages resolve it?

Standard library only. Network access to https://bioregistry.io and
https://resolver.api.identifiers.org is required for the request functions;
helpers below the ``--- pure helpers ---`` mark are offline.

Reviewed against official schemas and live APIs on 2026-10-01 (see
``references/companion-apis.md``):

* ``/api/registry/{prefix}`` accepts synonyms (``HPO`` → ``hp``) and returns
  the canonical record. A 404 body is ``{"detail": "Prefix not found: ..."}``.
* ``/api/reference/{CURIE}`` validates the local id against ``pattern``. A
  404 body of ``{"detail": "invalid identifier: ..."}`` means the prefix is
  known and the local part is wrong — not that the prefix is unknown.
* Identifiers.org rejects synonym prefixes (``HPO:0001250`` → HTTP 400) and
  also rejects Bioregistry's preferred prefix when that is not the MIRIAM
  namespace (``ORPHA:558`` → 400; ``orphanet:558`` → 200). Landing pages
  come from ``/api/reference/{CURIE}`` ``providers.miriam`` and the
  registry ``mappings.ontobee`` field — never from templating
  ``preferred_prefix``.
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

BIOREGISTRY_BASE = "https://bioregistry.io/api"
IDENTIFIERS_RESOLVER = "https://resolver.api.identifiers.org"
ONTOBEE_TERM = "https://ontobee.org/ontology/{prefix}?iri={iri}"
USER_AGENT = "single-file-agent-collection-ontology-term-resolution/1.4"
TIMEOUT = 30
MAX_ATTEMPTS = 3
RETRY_STATUS = {429, 500, 502, 503, 504}

CURIE_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_.]*):(.+)$")
PREFIX_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_.]*$")


class IdError(RuntimeError):
    """A request to Bioregistry or Identifiers.org failed unrecoverably."""


class NotFoundError(IdError):
    """The remote service answered 404 with a JSON ``detail`` body."""

    def __init__(self, detail: str, url: str):
        super().__init__(detail)
        self.detail = detail
        self.url = url


def _request(url: str, *, return_rejection: bool = False) -> dict:
    """GET a JSON document, retrying transient failures."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    last: Exception | None = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                payload = json.load(response)
            if not isinstance(payload, dict):
                raise IdError(f"Expected a JSON object from {url}")
            return payload
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            if return_rejection and exc.code == 400:
                try:
                    payload = json.loads(body)
                except json.JSONDecodeError as error:
                    raise IdError(f"Non-JSON rejection from {url}") from error
                if isinstance(payload, dict) and payload.get("errorMessage"):
                    return payload
                raise IdError(f"Malformed rejection from {url}") from exc
            if exc.code == 404:
                detail = _detail_from_body(body) or f"HTTP 404 for {url}"
                raise NotFoundError(detail, url) from exc
            last = exc
            if exc.code not in RETRY_STATUS:
                raise IdError(f"HTTP {exc.code} for {url}: {body[:200]}") from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last = exc
        if attempt < MAX_ATTEMPTS - 1:
            time.sleep(1.5 * (attempt + 1))
    raise IdError(f"request failed after {MAX_ATTEMPTS} attempts: {url} ({last})")


def _detail_from_body(body: str) -> str:
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        return body.strip()[:200]
    if isinstance(payload, dict):
        return str(payload.get("detail") or payload.get("errorMessage") or body[:200])
    return body.strip()[:200]


def get_resource(prefix: str) -> dict:
    """Return the Bioregistry record for a prefix or synonym, or raise NotFoundError."""
    encoded = urllib.parse.quote(prefix, safe="")
    return _request(f"{BIOREGISTRY_BASE}/registry/{encoded}")


def get_reference(curie: str) -> dict:
    """Resolve a CURIE to provider URLs, validating the local id.

    Raises ``NotFoundError`` when the prefix is unknown *or* the local id
    fails the recorded pattern — inspect ``detail`` to tell them apart.
    """
    encoded = urllib.parse.quote(curie, safe="")
    return _request(f"{BIOREGISTRY_BASE}/reference/{encoded}")


def identifiers_resolver_url(curie: str) -> str:
    """Build the Identifiers.org resolver URL.

    The colon in ``PREFIX:local`` must stay a colon. Encoding it as ``%3A``
    is HTTP 400: ``NOT A NAMESPACE`` for a CURIE the service otherwise accepts.
    """
    encoded = urllib.parse.quote(curie, safe=":")
    return f"{IDENTIFIERS_RESOLVER}/{encoded}"


def resolve_identifiers(curie: str) -> dict:
    """Ask Identifiers.org for landing pages. Returns the JSON payload.

    A rejected compact identifier comes back as HTTP 400 with
    ``errorMessage`` set and ``payload.resolvedResources`` null — that is
    returned as a dict, not raised, so the caller can report it.
    """
    return _request(identifiers_resolver_url(curie), return_rejection=True)


# --- pure helpers -----------------------------------------------------------


def split_query(value: str) -> tuple[str, str | None]:
    """Split ``PREFIX`` or ``PREFIX:local`` into ``(prefix, local_or_None)``."""
    text = value.strip()
    match = CURIE_RE.match(text)
    if match:
        return match.group(1), match.group(2)
    return text, None


def is_prefix(value: str) -> bool:
    """True for a bare registry prefix, false for CURIEs and junk."""
    return bool(PREFIX_RE.match(value.strip())) and ":" not in value.strip()


def local_matches_pattern(local: str, pattern: str | None) -> bool | None:
    """Check a local unique id against a Bioregistry regex.

    Returns ``None`` when the registry has no pattern, so the caller can
    distinguish "unchecked" from "failed".
    """
    if not pattern:
        return None
    try:
        return re.fullmatch(pattern, local) is not None
    except re.error:
        return None


def apply_uri_format(uri_format: str | None, local: str) -> str | None:
    """Fill a Bioregistry ``uri_format`` template (``$1`` is the local id)."""
    if not uri_format or "$1" not in uri_format:
        return None
    return uri_format.replace("$1", local)


def ontobee_url(ontobee_prefix: str | None, iri: str | None) -> str | None:
    """Build the Ontobee HTML/RDF page for a term IRI.

    ``ontobee_prefix`` is Bioregistry ``mappings.ontobee``, not
    ``preferred_prefix``. Ontobee has no JSON search API. The page is the
    product: HTML for humans, RDF when the same IRI is dereferenced as
    linked data.
    """
    if not ontobee_prefix or not iri:
        return None
    return ONTOBEE_TERM.format(
        prefix=ontobee_prefix,
        iri=urllib.parse.quote(iri, safe=""),
    )


def compact_id_from_identifiers_url(url: str) -> str | None:
    """``https://identifiers.org/orphanet:558`` → ``orphanet:558``."""
    if not url:
        return None
    path = urllib.parse.urlparse(url).path.lstrip("/")
    return path or None


def landing_page_urls(
    resource: dict | None,
    reference: dict | None,
    iri: str | None,
) -> tuple[str, str]:
    """Return ``(identifiers_org, ontobee)`` from mappings, never templates.

    Identifiers.org comes from ``/api/reference/{CURIE}`` ``providers.miriam``.
    Ontobee comes from the registry ``mappings.ontobee`` field plus ``iri``.
    Either side is empty when that mapping is missing — Bioregistry's
    preferred prefix is not a substitute.
    """
    identifiers = ""
    if reference:
        providers = reference.get("providers") or {}
        if isinstance(providers, dict):
            identifiers = providers.get("miriam") or ""
    ontobee = ""
    if resource:
        mappings = resource.get("mappings") or {}
        ontobee = ontobee_url(mappings.get("ontobee"), iri) or ""
    return identifiers, ontobee


def identifiers_landing_pages(payload: dict) -> list[dict[str, Any]]:
    """Flatten Identifiers.org ``resolvedResources`` into compact rows."""
    resources = (payload.get("payload") or {}).get("resolvedResources") or []
    rows = []
    for item in resources:
        rec = item.get("recommendation") or {}
        rows.append(
            {
                "provider": item.get("providerCode") or "official",
                "url": item.get("compactIdentifierResolvedUrl") or "",
                "official": bool(item.get("official")),
                "score": rec.get("recommendationIndex"),
            }
        )
    rows.sort(key=lambda row: (not row["official"], -(row["score"] or 0)))
    return rows


def classify_prefix_query(
    query: str,
    resource: dict | None,
    *,
    local: str | None,
    reference_detail: str | None = None,
) -> dict:
    """Build the status record for one prefix or CURIE lookup.

    Pure: callers supply the Bioregistry payload (or ``None`` on 404).
    """
    prefix, parsed_local = split_query(query)
    local = local if local is not None else parsed_local
    result = {
        "query": query,
        "status": "ok",
        "preferred_prefix": "",
        "canonical_curie": "",
        "pattern": "",
        "example": "",
        "name": "",
        "default_iri": "",
        "identifiers_org": "",
        "ontobee": "",
        "ols_id": "",
        "detail": "",
    }
    if resource is None:
        result["status"] = "unknown_prefix"
        result["detail"] = reference_detail or f"no Bioregistry record for {prefix!r}"
        return result

    preferred = resource.get("preferred_prefix") or resource.get("prefix") or ""
    canonical_prefix = resource.get("prefix") or ""
    result["preferred_prefix"] = preferred
    result["pattern"] = resource.get("pattern") or ""
    result["example"] = resource.get("example") or ""
    result["name"] = resource.get("name") or ""
    mappings = resource.get("mappings") or {}
    result["ols_id"] = mappings.get("ols") or ""

    queried = prefix
    accepted = {canonical_prefix.casefold(), preferred.casefold()} - {""}
    if queried.casefold() not in accepted:
        result["status"] = "synonym_prefix"
        result["detail"] = f"{queried!r} is a synonym of preferred prefix {preferred}"

    if local is None:
        return result

    matched = local_matches_pattern(local, result["pattern"] or None)
    if matched is False or (reference_detail and "invalid identifier" in reference_detail):
        result["status"] = "invalid_local"
        result["detail"] = (
            reference_detail
            or f"{local!r} does not match pattern {result['pattern']}"
        )
        return result

    canonical = f"{preferred}:{local}" if preferred else f"{canonical_prefix}:{local}"
    result["canonical_curie"] = canonical
    iri = apply_uri_format(resource.get("uri_format"), local)
    result["default_iri"] = iri or ""
    # Landing pages are filled by the caller from /api/reference providers
    # and mappings.ontobee. Templating preferred_prefix here emits dead URLs
    # (ORPHA:558, OBA:0000001).
    return result

````

<a id="resource-c02cf41091b5ffc8"></a>

### `scripts/lookup_prefix.py`

<!-- embedded-resource: {"path":"scripts/lookup_prefix.py","encoding":"utf-8","bytes":6435,"sha256":"be91630513617fe271b2173e208ca7669474b6a764da34284af91b2692275893"} -->
````python
#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Look up ontology prefixes and check CURIEs against Bioregistry.

Use this when the *shape* of an identifier is in doubt — ``HPO`` vs ``HP``,
a local id that does not match the recorded pattern, or which landing page
to open. It does not say whether the term exists; run ``validate_terms.py``
for that.

Examples:
    uv run lookup_prefix.py HP HPO HP:0001250 HPO:0001250
    uv run lookup_prefix.py --input prefixes.txt --format tsv
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from id_client import (  # noqa: E402
    IdError,
    NotFoundError,
    classify_prefix_query,
    compact_id_from_identifiers_url,
    get_reference,
    get_resource,
    is_prefix,
    landing_page_urls,
    resolve_identifiers,
    split_query,
)

TSV_COLUMNS = (
    "query",
    "status",
    "preferred_prefix",
    "canonical_curie",
    "pattern",
    "example",
    "name",
    "default_iri",
    "identifiers_org",
    "ontobee",
    "ols_id",
    "detail",
)

FAIL_STATUSES = {"unknown_prefix", "invalid_local", "malformed"}


def read_inputs(args: argparse.Namespace) -> list[str]:
    """Collect prefix/CURIE strings from positional args, a file, or stdin."""
    values: list[str] = list(args.value)
    if args.input:
        raw = (
            sys.stdin.read()
            if args.input == "-"
            else Path(args.input).read_text(encoding="utf-8")
        )
        for line in raw.splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                values.append(line)
    if not values and not sys.stdin.isatty():
        for line in sys.stdin.read().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                values.append(line)
    seen: set[str] = set()
    unique = []
    for value in values:
        if value not in seen:
            seen.add(value)
            unique.append(value)
    return unique


def lookup_one(value: str) -> dict:
    """Resolve one prefix or CURIE through Bioregistry, then Identifiers.org."""
    prefix, local = split_query(value)
    if not is_prefix(prefix) and local is None:
        return {
            "query": value,
            "status": "malformed",
            "preferred_prefix": "",
            "canonical_curie": "",
            "pattern": "",
            "example": "",
            "name": "",
            "default_iri": "",
            "identifiers_org": "",
            "ontobee": "",
            "ols_id": "",
            "detail": "not a prefix or PREFIX:local CURIE",
        }

    resource = None
    reference = None
    reference_detail = None
    try:
        resource = get_resource(prefix)
    except NotFoundError as exc:
        return classify_prefix_query(value, None, local=local, reference_detail=exc.detail)

    if local is not None:
        try:
            reference = get_reference(value)
        except NotFoundError as exc:
            reference_detail = exc.detail

    result = classify_prefix_query(
        value, resource, local=local, reference_detail=reference_detail
    )
    if result["status"] not in {"ok", "synonym_prefix"}:
        return result

    identifiers, ontobee = landing_page_urls(
        resource, reference, result["default_iri"] or None
    )
    result["identifiers_org"] = identifiers
    result["ontobee"] = ontobee

    compact = compact_id_from_identifiers_url(result["identifiers_org"])
    if not compact:
        return result

    try:
        payload = resolve_identifiers(compact)
    except IdError:
        extra = f"Identifiers.org resolver unavailable; landing page for {compact!r} unverified"
        result["detail"] = f"{result['detail']}; {extra}" if result["detail"] else extra
        return result
    if payload.get("errorMessage"):
        result["identifiers_org"] = ""
        extra = f"Identifiers.org rejected {compact!r}: {payload['errorMessage']}"
        result["detail"] = f"{result['detail']}; {extra}" if result["detail"] else extra
    return result


def write_output(results: list[dict], fmt: str, output: str | None) -> None:
    stream = open(output, "w", encoding="utf-8", newline="") if output else sys.stdout
    try:
        if fmt == "json":
            json.dump(results, stream, indent=2)
            stream.write("\n")
        else:
            writer = csv.DictWriter(
                stream, fieldnames=TSV_COLUMNS, delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(results)
    finally:
        if output:
            stream.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Look up ontology prefixes and check CURIEs against Bioregistry. "
            "Does not say whether the term exists — use validate_terms.py for that."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("value", nargs="*", help="prefixes or CURIEs")
    parser.add_argument(
        "--input",
        help="file with one prefix or CURIE per line ('-' for stdin); # lines are comments",
    )
    parser.add_argument(
        "--format", choices=("tsv", "json"), default="tsv", help="output format"
    )
    parser.add_argument("-o", "--output", help="write here instead of stdout")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    values = read_inputs(args)
    if not values:
        print("No prefixes or CURIEs given. See --help.", file=sys.stderr)
        return 2

    results = []
    for value in values:
        try:
            results.append(lookup_one(value))
        except IdError as exc:
            print(f"Prefix lookup failed for {value!r}: {exc}", file=sys.stderr)
            return 2

    write_output(results, args.format, args.output)
    failed = [r for r in results if r["status"] in FAIL_STATUSES]
    synonyms = [r for r in results if r["status"] == "synonym_prefix"]
    print(
        f"{len(results)} checked, {len(failed)} failed, {len(synonyms)} synonym prefixes",
        file=sys.stderr,
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-4063d0fd9df5ab2e"></a>

### `scripts/map_terms.py`

<!-- embedded-resource: {"path":"scripts/map_terms.py","encoding":"utf-8","bytes":7521,"sha256":"db3b73918c2df8509b15caf7d9e308c569eeb3499557656347e64be701eff361"} -->
````python
#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Map lab shorthand to ontology terms via EBI ZOOMA.

Use this after ``resolve_terms.py`` returns ``unresolved`` or only ``partial``
hits on strings like ``PBMC`` or ``WT``. Every HIGH/GOOD hit is still only a
candidate — run ``validate_terms.py`` on the CURIE before writing it down.

``--ontology`` is required. Unfiltered ZOOMA annotate returns FOODON, XAO, and
BTO alongside UBERON for ``liver``, all at HIGH confidence.

Examples:
    uv run map_terms.py PBMC --ontology cl
    uv run map_terms.py liver --ontology uberon --property-type "organism part"
    uv run map_terms.py --input shorthand.txt --ontology uberon,cl --high-confidence-only
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zooma_client import (  # noqa: E402
    ZoomaError,
    annotate,
    flatten_hit,
)

TSV_COLUMNS = (
    "query",
    "rank",
    "curie",
    "iri",
    "confidence",
    "safe",
    "evidence",
    "source",
    "property_type",
    "match_type",
)


def read_inputs(args: argparse.Namespace) -> list[str]:
    """Collect query strings from positional args, a file, or stdin."""
    values: list[str] = list(args.text)
    if args.input:
        raw = (
            sys.stdin.read()
            if args.input == "-"
            else Path(args.input).read_text(encoding="utf-8")
        )
        for line in raw.splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                values.append(line)
    if not values and not sys.stdin.isatty():
        for line in sys.stdin.read().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                values.append(line)
    seen: set[str] = set()
    unique = []
    for value in values:
        if value not in seen:
            seen.add(value)
            unique.append(value)
    return unique


def map_one(
    text: str,
    *,
    ontologies: list[str],
    property_type: str | None,
    top: int,
    safe_only: bool,
) -> dict:
    """Annotate one string and return ranked, flattened candidates."""
    hits = annotate(text, ontologies=ontologies, property_type=property_type)
    candidates: list[dict] = []
    for hit in hits:
        candidates.extend(flatten_hit(hit))
    if safe_only:
        candidates = [row for row in candidates if row["safe"]]
    # HIGH before GOOD before MEDIUM/LOW; preserve server order within a tier.
    rank = {"HIGH": 0, "GOOD": 1, "MEDIUM": 2, "LOW": 3}
    candidates.sort(key=lambda row: rank.get(row["confidence"], 9))
    return {"query": text, "candidates": candidates[:top]}


def to_rows(results: list[dict]) -> list[dict]:
    rows: list[dict] = []
    for result in results:
        if not result["candidates"]:
            rows.append(
                {
                    "query": result["query"],
                    "rank": 1,
                    "curie": "",
                    "iri": "",
                    "confidence": "",
                    "safe": "",
                    "evidence": "",
                    "source": "",
                    "property_type": "",
                    "match_type": "unresolved",
                }
            )
            continue
        for position, candidate in enumerate(result["candidates"], start=1):
            rows.append(
                {
                    "query": result["query"],
                    "rank": position,
                    "curie": candidate["curie"],
                    "iri": candidate["iri"],
                    "confidence": candidate["confidence"],
                    "safe": str(candidate["safe"]).lower(),
                    "evidence": candidate["evidence"],
                    "source": candidate["source"],
                    "property_type": candidate["property_type"],
                    "match_type": "zooma_safe" if candidate["safe"] else "zooma_weak",
                }
            )
    return rows


def write_output(results: list[dict], fmt: str, output: str | None) -> None:
    stream = open(output, "w", encoding="utf-8", newline="") if output else sys.stdout
    try:
        if fmt == "json":
            json.dump(results, stream, indent=2)
            stream.write("\n")
        else:
            writer = csv.DictWriter(
                stream, fieldnames=TSV_COLUMNS, delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(to_rows(results))
    finally:
        if output:
            stream.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Map lab shorthand to ontology terms via EBI ZOOMA. "
            "--ontology is required. Validate every CURIE with validate_terms.py "
            "before writing it down."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("text", nargs="*", help="strings to map")
    parser.add_argument(
        "--input",
        help="file with one string per line ('-' for stdin); # lines are comments",
    )
    parser.add_argument(
        "--ontology",
        required=True,
        help="OLS ontology ids to filter on, comma separated (e.g. uberon,cl)",
    )
    parser.add_argument(
        "--property-type",
        help='ZOOMA property type, e.g. "organism part" or "cell type"',
    )
    parser.add_argument(
        "--top", type=int, default=5, help="candidates to report per query (default 5)"
    )
    parser.add_argument(
        "--high-confidence-only", "--exact-only", dest="exact_only",
        action="store_true",
        help="only HIGH/GOOD candidates (legacy --exact-only alias; not lexical exactness or validation)",
    )
    parser.add_argument(
        "--format", choices=("tsv", "json"), default="tsv", help="output format"
    )
    parser.add_argument("-o", "--output", help="write here instead of stdout")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.top < 1:
        print("--top must be positive.", file=sys.stderr)
        return 2
    queries = read_inputs(args)
    if not queries:
        print("No input strings given. See --help.", file=sys.stderr)
        return 2

    ontologies = [item.strip() for item in args.ontology.split(",") if item.strip()]
    if not ontologies:
        print("--ontology needs at least one OLS ontology id.", file=sys.stderr)
        return 2

    results = []
    for query in queries:
        try:
            results.append(
                map_one(
                    query,
                    ontologies=ontologies,
                    property_type=args.property_type,
                    top=args.top,
                    safe_only=args.exact_only,
                )
            )
        except ZoomaError as exc:
            print(f"ZOOMA lookup failed for {query!r}: {exc}", file=sys.stderr)
            return 2

    write_output(results, args.format, args.output)
    unresolved = [r["query"] for r in results if not r["candidates"]]
    if unresolved:
        print(
            f"{len(unresolved)}/{len(results)} unresolved: "
            + ", ".join(repr(q) for q in unresolved[:10]),
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-f31a1621d8a42708"></a>

### `scripts/ols_client.py`

<!-- embedded-resource: {"path":"scripts/ols_client.py","encoding":"utf-8","bytes":15843,"sha256":"37a4f3df685aae2ddc69953d8107b5727ca15d2194e273c67f07c3e916f20e4f"} -->
````python
#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Minimal EBI OLS4 client plus the pure helpers the two CLIs share.

Standard library only. Network access to https://www.ebi.ac.uk/ols4 is required
for the request functions; every helper below the ``--- pure helpers ---`` mark
is offline and independently testable.

Design notes that matter for correctness (all verified against the live API):

* ``/search`` with ``exact=true`` is exact *token* matching, not exact label
  matching. Restrict ``queryFields`` to ``label`` (or ``label,synonym``) and
  verify lexical equality and synonym scope locally. See ``references/ols4-api.md``.
* ``/search`` never returns ``is_obsolete`` or ``term_replaced_by``, even when
  they are named in ``fieldList``. Only the term-detail endpoint carries them.
* IRI fallback templates are hypotheses only; a live term response is required.
  EFO and Orphanet use their own namespaces.
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Iterable

OLS_BASE = "https://www.ebi.ac.uk/ols4/api"
USER_AGENT = "single-file-agent-collection-ontology-term-resolution/1.4"
TIMEOUT = 30
MAX_ATTEMPTS = 3
RETRY_STATUS = {429, 500, 502, 503, 504}

# OLS4 now exposes the plural scoped synonym fields as well as the flat union.
SEARCH_FIELDS = ("iri,obo_id,label,synonym,exact_synonyms,related_synonyms,"
                 "broad_synonyms,narrow_synonyms,ontology_name,is_defining_ontology,type,short_form")

# OLS ontology ids that are not simply the lowercased CURIE prefix.
ONTOLOGY_ID_OVERRIDES = {
    "orphanet": "ordo",
    "orpha": "ordo",
}

# IRI templates for prefixes that do not live under the OBO PURL namespace.
# Only used by the term-detail fallback below, never to mint an IRI we then
# trust: a wrong guess simply resolves to nothing.
IRI_TEMPLATES = {
    "efo": "http://www.ebi.ac.uk/efo/EFO_{local}",
    "orphanet": "http://www.orpha.net/ORDO/Orphanet_{local}",
    "orpha": "http://www.orpha.net/ORDO/Orphanet_{local}",
}
DEFAULT_IRI_TEMPLATE = "http://purl.obolibrary.org/obo/{prefix}_{local}"


class OlsError(RuntimeError):
    """A request to OLS failed in a way the caller cannot paper over."""


def _request(path: str, params: dict[str, Any] | None = None) -> dict:
    """GET a JSON document from OLS, retrying transient failures."""
    url = f"{OLS_BASE}/{path.lstrip('/')}"
    if params:
        clean = {k: v for k, v in params.items() if v is not None}
        url = f"{url}?{urllib.parse.urlencode(clean)}"
    return _request_url(url)


def _request_url(url: str) -> dict:
    """Fetch an OLS HAL link, upgrading the service's HTTP links to HTTPS."""
    parsed = urllib.parse.urlsplit(urllib.parse.urljoin(OLS_BASE + "/", url))
    base = urllib.parse.urlsplit(OLS_BASE)
    if parsed.netloc != base.netloc or not parsed.path.startswith(base.path + "/"):
        raise OlsError("OLS returned a link outside its API")
    url = urllib.parse.urlunsplit(parsed._replace(scheme="https"))
    request = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"}
    )

    last: Exception | None = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                payload = json.load(response)
            if not isinstance(payload, dict):
                raise OlsError("OLS returned a non-object JSON response")
            return payload
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise
            last = exc
            if exc.code not in RETRY_STATUS:
                break
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last = exc
        if attempt < MAX_ATTEMPTS - 1:
            time.sleep(1.5 * (attempt + 1))
    raise OlsError(f"OLS request failed after {MAX_ATTEMPTS} attempts: {url} ({last})")


def search(
    text: str,
    *,
    ontology: str | None = None,
    query_fields: str | None = "label,synonym",
    exact: bool = True,
    subtree_iri: str | None = None,
    rows: int = 10,
    include_obsolete: bool = False,
) -> list[dict]:
    """Search OLS and return the raw ``response.docs`` list.

    ``query_fields=None`` widens the search to every indexed field. The current
    v1 compatibility API's ``obsoletes=true`` selects obsolete terms only, so
    ``include_obsolete=True`` merges separate current and obsolete queries.
    """
    docs = _request(
        "search",
        {
            "q": text,
            "ontology": ontology,
            "queryFields": query_fields,
            "exact": "true" if exact else None,
            "allChildrenOf": subtree_iri,
            "rows": rows,
            "obsoletes": "false",
            "type": "class",
            "fieldList": SEARCH_FIELDS,
        },
    )
    def search_docs(payload: dict) -> list[dict]:
        response = payload.get("response")
        if not isinstance(response, dict) or not isinstance(response.get("docs"), list):
            raise OlsError("OLS returned an invalid search response")
        return response["docs"]

    found = list(search_docs(docs))
    if include_obsolete:
        obsolete = _request("search", {
            "q": text, "ontology": ontology, "queryFields": query_fields,
            "exact": "true" if exact else None, "allChildrenOf": subtree_iri,
            "rows": rows, "obsoletes": "true", "type": "class", "fieldList": SEARCH_FIELDS,
        })
        found += search_docs(obsolete)
    return found


def candidate_iris(curie: str) -> list[str]:
    """IRIs a CURIE might correspond to, for the term-detail fallback."""
    match = CURIE_RE.match(curie.strip())
    if not match:
        return []
    prefix, local = match.group(1), match.group(2)
    template = IRI_TEMPLATES.get(prefix.lower())
    if template:
        return [template.format(prefix=prefix, local=local)]
    return [DEFAULT_IRI_TEMPLATE.format(prefix=prefix, local=local)]


def _terms_by_iri(iri: str) -> list[dict]:
    """Every copy of a term across ontologies, looked up by IRI."""
    try:
        payload = _request("terms", {"iri": iri, "size": 100})
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return []
        raise OlsError(f"OLS returned HTTP {exc.code} for {iri}") from exc
    return _all_terms(payload)


def _all_terms(payload: dict) -> list[dict]:
    """Consume a HAL term collection without silently truncating later pages."""
    terms: list[dict] = []
    seen: set[str] = set()
    while True:
        page_terms = (payload.get("_embedded") or {}).get("terms")
        if page_terms is None and (payload.get("page") or {}).get("totalElements") == 0:
            page_terms = []
        if not isinstance(page_terms, list):
            raise OlsError("OLS returned an invalid term collection")
        terms.extend(page_terms)
        href = payload.get("_links", {}).get("next", {}).get("href")
        if not href:
            return terms
        if href in seen:
            raise OlsError("OLS pagination repeated a next link")
        seen.add(href)
        try:
            payload = _request_url(href)
        except urllib.error.HTTPError as exc:
            raise OlsError(f"OLS pagination failed: HTTP {exc.code}") from exc


def term_detail(curie: str) -> dict | None:
    """Fetch the authoritative copy of a term by CURIE, or None if unknown.

    This is the only endpoint that reports ``is_obsolete`` and
    ``term_replaced_by``, so validation must come through here.

    The ``obo_id`` index is preferred. A verified IRI fallback also handles
    missing index entries and Orphanet/ORPHA aliases. The returned dict carries ``_resolved_via`` and
    ``_home_ontology`` so callers can tell the two paths apart.
    """
    ontology = curie_to_ontology_id(curie)
    if not ontology:
        return None

    try:
        payload = _request(f"ontologies/{ontology}/terms", {"obo_id": curie})
        terms = _all_terms(payload)
        if terms:
            found = dict(terms[0])
            found["_resolved_via"] = "obo_id"
            found["_home_ontology"] = ontology
            return found
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise OlsError(f"OLS returned HTTP {exc.code} for {curie}") from exc

    copies: list[dict] = []
    for iri in candidate_iris(curie):
        copies.extend(_terms_by_iri(iri))
    if not copies:
        return None

    home = [c for c in copies if c.get("ontology_name") == ontology]
    defining = [c for c in copies if c.get("is_defining_ontology")]
    best = (
        next((c for c in home if c.get("is_defining_ontology")), None)
        or (home[0] if home else None)
        or (defining[0] if defining else None)
        or copies[0]
    )
    found = dict(best)
    found["_resolved_via"] = "iri"
    found["_home_ontology"] = ontology
    return found


def iri_for(curie: str) -> str | None:
    """Resolve a CURIE to its IRI via the API rather than by string templating."""
    term = term_detail(curie)
    return term.get("iri") if term else None


def ancestor_curies(curie: str, *, relation: str = "hierarchical") -> set[str]:
    """Return ancestors; hierarchical also traverses part-of/develops-from.

    ``relation='is-a'`` uses the subclass-only ``ancestors`` relation.
    """
    if relation not in {"hierarchical", "is-a"}:
        raise ValueError("relation must be hierarchical or is-a")
    term = term_detail(curie)
    if not term:
        raise OlsError(f"cannot check ancestors of unknown term {curie}")
    href = (
        term.get("_links", {})
        .get("hierarchicalAncestors" if relation == "hierarchical" else "ancestors", {})
        .get("href")
    )
    if not href:
        raise OlsError(f"OLS omitted the ancestor link for {curie}")
    url = f"{href}{'&' if '?' in href else '?'}size=500"
    try:
        terms = _all_terms(_request_url(url))
    except urllib.error.HTTPError as exc:
        raise OlsError(f"ancestor lookup failed for {curie}: HTTP {exc.code}") from exc
    return {entry.get("obo_id") or iri_to_curie(entry.get("iri", ""))
            for entry in terms} - {None, ""}


# --- pure helpers -----------------------------------------------------------

CURIE_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_.]*):([A-Za-z0-9_.\-]+)$")


def is_curie(value: str) -> bool:
    """True for ``PREFIX:local`` strings, false for IRIs, labels, and junk."""
    return bool(CURIE_RE.match(value.strip()))


def curie_to_ontology_id(curie: str) -> str | None:
    """Map a CURIE to the OLS ontology id that defines it.

    Lowercasing the prefix is right for almost every ontology; the exceptions
    live in ``ONTOLOGY_ID_OVERRIDES`` (``Orphanet:558`` is served by ``ordo``).
    """
    match = CURIE_RE.match(curie.strip())
    if not match:
        return None
    prefix = match.group(1).lower()
    return ONTOLOGY_ID_OVERRIDES.get(prefix, prefix)


def iri_to_curie(iri: str) -> str | None:
    """Convert a recognized namespace IRI to a CURIE; unknown IRIs stay unknown.

    Handles the three IRI shapes in use -- OBO PURLs, EFO's own namespace, and
    Orphanet's -- plus multi-underscore prefixes such as ``APOLLO_SV_00000001``.
    """
    if not isinstance(iri, str) or not iri:
        return None
    namespaces = ("http://purl.obolibrary.org/obo/", "http://www.ebi.ac.uk/efo/EFO_",
                  "http://www.orpha.net/ORDO/Orphanet_")
    namespace = next((value for value in namespaces if iri.startswith(value)), None)
    if not namespace or "/" in iri[len(namespace):]:
        return None
    tail = iri.rsplit("/", 1)[-1]
    if "_" not in tail:
        return None
    prefix, local = tail.rsplit("_", 1)
    if not prefix or not local:
        return None
    candidate = f"{prefix}:{local}"
    return candidate if is_curie(candidate) else None


def normalize_label(text: str) -> str:
    """Fold case and whitespace for label comparison, changing nothing else.

    Deliberately conservative: hyphens, Greek letters, and digits carry meaning
    in ontology labels, so only case and spacing are normalised.
    """
    return re.sub(r"\s+", " ", text.strip()).casefold()


def synonyms_of(doc: dict) -> list[str]:
    """Collect synonyms from a search doc or a term-detail doc.

    ``/search`` returns them under ``synonym`` when requested via ``fieldList``
    and under ``exact_synonyms`` / ``related_synonyms`` otherwise; term detail
    uses ``synonyms``.
    """
    collected: list[str] = []
    for key in ("synonym", "synonyms", "exact_synonyms", "related_synonyms", "broad_synonyms", "narrow_synonyms"):
        value = doc.get(key)
        if isinstance(value, str):
            collected.append(value)
        elif isinstance(value, Iterable):
            collected.extend(str(item) for item in value)
    return collected


def synonym_scope(query: str, doc: dict) -> str | None:
    """Retain semantic scope rather than treating every lexical synonym as exact."""
    wanted = normalize_label(query)
    for scope in ("exact", "related", "broad", "narrow"):
        values = doc.get(f"{scope}_synonyms") or []
        if isinstance(values, str):
            values = [values]
        values = list(values) + [entry.get("name", "") for entry in (doc.get("obo_synonym") or [])
                                 if entry.get("scope") == f"has{scope.title()}Synonym"]
        if any(normalize_label(value) == wanted for value in values):
            return scope
    return "unspecified" if any(normalize_label(s) == wanted for s in synonyms_of(doc)) else None


def match_type(query: str, doc: dict) -> str:
    """Classify a lexical hit and retain its synonym relation scope.

    OLS ranks partial hits alongside exact ones, so the caller -- not the
    server -- decides whether a match is exact.
    """
    target = normalize_label(query)
    if normalize_label(doc.get("label") or "") == target:
        return "exact_label"
    scope = synonym_scope(query, doc)
    if scope:
        return "exact_synonym" if scope == "exact" else f"{scope}_synonym"
    return "partial"


def dedupe_candidates(docs: list[dict]) -> list[dict]:
    """Collapse repeats of the same term, keeping the defining ontology's copy.

    A search for ``liver`` returns ``UBERON:0002107`` once per ontology that
    imports it. Only the copy with ``is_defining_ontology`` is canonical.
    """
    best: dict[str, dict] = {}
    order: list[str] = []
    for doc in docs:
        key = doc.get("obo_id") or doc.get("iri") or doc.get("short_form")
        if not key:
            continue
        if key not in best:
            best[key] = doc
            order.append(key)
        elif doc.get("is_defining_ontology") and not best[key].get("is_defining_ontology"):
            best[key] = doc
    return [best[key] for key in order]


def rank_candidates(query: str, docs: list[dict]) -> list[dict]:
    """Annotate hits with ``match_type`` and sort exact matches to the front.

    Within a match tier the server's relevance order is preserved, and terms
    from their defining ontology outrank imported copies.
    """
    tier = {"exact_label": 0, "exact_synonym": 1, "related_synonym": 2,
            "broad_synonym": 2, "narrow_synonym": 2, "unspecified_synonym": 2, "partial": 3}
    annotated = []
    for position, doc in enumerate(dedupe_candidates(docs)):
        enriched = dict(doc)
        enriched["match_type"] = match_type(query, doc)
        annotated.append((tier[enriched["match_type"]], 0 if doc.get("is_defining_ontology") else 1, position, enriched))
    annotated.sort(key=lambda row: row[:3])
    return [row[3] for row in annotated]

````

<a id="resource-06b454811796e933"></a>

### `scripts/resolve_terms.py`

<!-- embedded-resource: {"path":"scripts/resolve_terms.py","encoding":"utf-8","bytes":8516,"sha256":"84e39155511dd6f8101260de27e5164d38747bd81701be2ba42e8b95c6ac191d"} -->
````python
#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Resolve free-text labels to ontology terms via EBI OLS4.

Never emit an ontology ID from memory -- run this instead. Each input string is
searched with an escalating strategy and every returned candidate is labelled
with how it actually matched, so a partial hit can never be mistaken for an
exact one.

Strategies, tried in order until one returns candidates:

    exact       exact=true restricted to label and synonym fields
    token       exact=true across all indexed fields (whole-word match)
    fulltext    unrestricted relevance search

Examples:
    # single term, constrained to the ontology that should define it
    uv run resolve_terms.py "liver" --ontology uberon

    # a column of tissue names, requiring anatomical entities only
    uv run resolve_terms.py --input tissues.txt \\
        --ontology uberon --branch UBERON:0000465 --format tsv -o resolved.tsv

    # accept exact matches only; unresolved rows are reported, not guessed
    uv run resolve_terms.py "kidney cortex" "left ventrical" --exact-only
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ols_client import (  # noqa: E402
    OlsError,
    iri_for,
    is_curie,
    rank_candidates,
    search,
)

STRATEGIES = (
    ("exact", {"exact": True, "query_fields": "label,synonym"}),
    ("token", {"exact": True, "query_fields": None}),
    ("fulltext", {"exact": False, "query_fields": None}),
)

TSV_COLUMNS = (
    "query",
    "rank",
    "curie",
    "iri",
    "label",
    "ontology",
    "match_type",
    "strategy",
    "defining_ontology",
)


def read_inputs(args: argparse.Namespace) -> list[str]:
    """Collect query strings from positional args, a file, or stdin."""
    values: list[str] = list(args.text)
    if args.input:
        raw = (
            sys.stdin.read()
            if args.input == "-"
            else Path(args.input).read_text(encoding="utf-8")
        )
        for line in raw.splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                values.append(line)
    if not values and not sys.stdin.isatty():
        for line in sys.stdin.read().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                values.append(line)
    # Preserve order, drop duplicates.
    seen: set[str] = set()
    unique = []
    for value in values:
        if value not in seen:
            seen.add(value)
            unique.append(value)
    return unique


def resolve_one(
    text: str,
    *,
    ontology: str | None,
    subtree_iri: str | None,
    rows: int,
    exact_only: bool,
) -> dict:
    """Run the strategy ladder for one string and return ranked candidates."""
    strategies = STRATEGIES[:1] if exact_only else STRATEGIES
    for name, options in strategies:
        docs = search(
            text,
            ontology=ontology,
            subtree_iri=subtree_iri,
            rows=rows,
            **options,
        )
        ranked = rank_candidates(text, docs)
        if exact_only:
            ranked = [candidate for candidate in ranked
                      if candidate["match_type"] in {"exact_label", "exact_synonym"}]
        if ranked:
            return {"query": text, "strategy": name, "candidates": ranked[:rows]}
    return {"query": text, "strategy": strategies[-1][0], "candidates": []}


def to_rows(results: list[dict]) -> list[dict]:
    """Flatten results into one row per candidate, or one row if unresolved."""
    rows: list[dict] = []
    for result in results:
        if not result["candidates"]:
            rows.append(
                {
                    "query": result["query"],
                    "rank": 1,
                    "curie": "",
                    "iri": "",
                    "label": "",
                    "ontology": "",
                    "match_type": "unresolved",
                    "strategy": result["strategy"],
                    "defining_ontology": "",
                }
            )
            continue
        for position, candidate in enumerate(result["candidates"], start=1):
            rows.append(
                {
                    "query": result["query"],
                    "rank": position,
                    "curie": candidate.get("obo_id", ""),
                    "iri": candidate.get("iri", ""),
                    "label": candidate.get("label", ""),
                    "ontology": candidate.get("ontology_name", ""),
                    "match_type": candidate["match_type"],
                    "strategy": result["strategy"],
                    "defining_ontology": str(
                        bool(candidate.get("is_defining_ontology"))
                    ).lower(),
                }
            )
    return rows


def write_output(results: list[dict], fmt: str, output: str | None) -> None:
    """Emit TSV or JSON to a path or stdout."""
    stream = open(output, "w", encoding="utf-8", newline="") if output else sys.stdout
    try:
        if fmt == "json":
            json.dump(results, stream, indent=2)
            stream.write("\n")
        else:
            writer = csv.DictWriter(
                stream, fieldnames=TSV_COLUMNS, delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(to_rows(results))
    finally:
        if output:
            stream.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Resolve free-text labels to ontology terms via EBI OLS4.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("text", nargs="*", help="strings to resolve")
    parser.add_argument(
        "--input",
        help="file with one string per line ('-' for stdin); # lines are comments",
    )
    parser.add_argument(
        "--ontology",
        help="restrict to OLS ontology ids, comma separated (e.g. uberon,cl)",
    )
    parser.add_argument(
        "--branch",
        help="require candidates to be descendants of this CURIE (e.g. UBERON:0000465)",
    )
    parser.add_argument(
        "--top", type=int, default=5, help="candidates to report per query (default 5)"
    )
    parser.add_argument(
        "--exact-only",
        action="store_true",
        help="only exact label/synonym matches; report anything else as unresolved",
    )
    parser.add_argument(
        "--format", choices=("tsv", "json"), default="tsv", help="output format"
    )
    parser.add_argument("-o", "--output", help="write here instead of stdout")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.top < 1:
        print("--top must be positive.", file=sys.stderr)
        return 2
    queries = read_inputs(args)
    if not queries:
        print("No input strings given. See --help.", file=sys.stderr)
        return 2

    subtree_iri = None
    if args.branch:
        if not is_curie(args.branch):
            print(f"--branch expects a CURIE, got {args.branch!r}", file=sys.stderr)
            return 2
        try:
            subtree_iri = iri_for(args.branch)
        except OlsError as exc:
            print(f"Could not resolve --branch {args.branch}: {exc}", file=sys.stderr)
            return 2
        if not subtree_iri:
            print(f"--branch term not found in OLS: {args.branch}", file=sys.stderr)
            return 2

    results = []
    for query in queries:
        try:
            results.append(
                resolve_one(
                    query,
                    ontology=args.ontology,
                    subtree_iri=subtree_iri,
                    rows=args.top,
                    exact_only=args.exact_only,
                )
            )
        except OlsError as exc:
            print(f"OLS lookup failed for {query!r}: {exc}", file=sys.stderr)
            return 2

    write_output(results, args.format, args.output)

    unresolved = [r["query"] for r in results if not r["candidates"]]
    if unresolved:
        print(
            f"{len(unresolved)}/{len(results)} unresolved: "
            + ", ".join(repr(q) for q in unresolved[:10]),
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-053ae84e9565ba7f"></a>

### `scripts/validate_terms.py`

<!-- embedded-resource: {"path":"scripts/validate_terms.py","encoding":"utf-8","bytes":10969,"sha256":"34374eac5dcbe6b56061bc7f2929e6457e8728fbb85827c5811d09e9a4d641dc"} -->
````python
#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Validate ontology CURIEs against EBI OLS4 before they leave the machine.

This is the gate that catches invented IDs. For each term it reports whether the
ID exists at all, whether it has been obsoleted (and what replaced it), whether a
claimed label actually belongs to it, and optionally whether it sits in the
branch and ontology the metadata field requires.

Statuses: ``ok`` and ``matched_synonym`` pass, ``not_found``, ``obsolete``,
``label_mismatch``, ``wrong_branch``, ``wrong_ontology`` fail, and
``not_a_class`` warns. Exit code is 1 if anything failed, 0 otherwise, 2 on
usage or network trouble. ``--strict`` promotes warnings to failures.

Examples:
    # spot-check three IDs
    uv run validate_terms.py UBERON:0002107 CL:0000182 UBERON:9999999

    # verify id/label pairs a pipeline wrote, as a CI gate
    uv run validate_terms.py --input metadata.tsv --strict

    # a tissue column must hold anatomical entities from UBERON
    uv run validate_terms.py --input tissue_ids.tsv \\
        --branch UBERON:0000465 --expect-ontology uberon
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ols_client import (  # noqa: E402
    OlsError,
    ancestor_curies,
    curie_to_ontology_id,
    is_curie,
    iri_to_curie,
    normalize_label,
    synonym_scope,
    term_detail,
)

FAIL_STATUSES = {
    "not_found",
    "obsolete",
    "label_mismatch",
    "wrong_branch",
    "wrong_ontology",
    "malformed_curie",
}
WARN_STATUSES = {"not_a_class", "matched_synonym", "imported_only"}

TSV_COLUMNS = ("id", "status", "actual_label", "ontology", "replacement", "detail")

ID_HEADERS = {"id", "curie", "term_id", "ontology_term_id", "obo_id"}
LABEL_HEADERS = {"label", "term_label", "name", "ontology_term_label"}


def read_pairs(args: argparse.Namespace) -> list[tuple[str, str | None]]:
    """Collect (curie, expected_label) pairs from positional args or a file."""
    pairs: list[tuple[str, str | None]] = [(value, None) for value in args.term]
    if not args.input:
        return pairs

    raw = (
        sys.stdin.read()
        if args.input == "-"
        else Path(args.input).read_text(encoding="utf-8")
    )
    lines = [line for line in raw.splitlines() if line.strip()]
    if not lines:
        return pairs

    delimiter = "\t" if "\t" in lines[0] else ","
    rows = list(csv.reader(lines, delimiter=delimiter))
    header = [cell.strip().lower() for cell in rows[0]]
    id_index, label_index = 0, 1

    if any(cell in ID_HEADERS for cell in header):
        id_index = next(i for i, cell in enumerate(header) if cell in ID_HEADERS)
        label_index = next(
            (i for i, cell in enumerate(header) if cell in LABEL_HEADERS), None
        )
        rows = rows[1:]

    for row in rows:
        if not row or row[0].lstrip().startswith("#"):
            continue
        if len(row) <= id_index or not row[id_index].strip():
            raise ValueError("input row has a missing or empty identifier column")
        curie = row[id_index].strip()
        if curie.startswith("#"):
            continue
        label = None
        if label_index is not None and len(row) > label_index:
            label = row[label_index].strip() or None
        pairs.append((curie, label))
    return pairs


def check_term(
    curie: str,
    expected_label: str | None,
    *,
    branch: str | None,
    expect_ontologies: set[str] | None,
    branch_relation: str = "hierarchical",
) -> dict:
    """Validate one CURIE and return a result record."""
    result = {
        "id": curie,
        "status": "ok",
        "actual_label": "",
        "ontology": "",
        "replacement": "",
        "detail": "",
    }

    if not is_curie(curie):
        result["status"] = "malformed_curie"
        result["detail"] = "not of the form PREFIX:local"
        return result

    term = term_detail(curie)
    if term is None:
        result["status"] = "not_found"
        result["detail"] = "no such term in the ontology this prefix names"
        return result

    result["actual_label"] = term.get("label") or ""
    result["ontology"] = term.get("ontology_name") or ""

    if term.get("is_obsolete"):
        replacements = term.get("term_replaced_by") or []
        if isinstance(replacements, str):
            replacements = [replacements]
        replacement = "; ".join(iri_to_curie(iri) or iri for iri in replacements)
        result["status"] = "obsolete"
        result["replacement"] = replacement
        result["detail"] = (
            f"obsolete; replaced by {replacement}"
            if replacement
            else "obsolete with no stated replacement"
        )
        return result

    namespace_ontology = curie_to_ontology_id(curie)
    if expect_ontologies and namespace_ontology not in expect_ontologies:
        result["status"] = "wrong_ontology"
        result["detail"] = (
            f"identifier namespace maps to {namespace_ontology!r}, expected one of "
            + ",".join(sorted(expect_ontologies))
        )
        return result

    warnings: list[tuple[str, str]] = []

    if expected_label is not None:
        wanted = normalize_label(expected_label)
        if normalize_label(result["actual_label"]) != wanted:
            scope = synonym_scope(expected_label, term)
            if scope:
                warnings.append(
                    (
                        "matched_synonym",
                        f"{expected_label!r} is a {scope} synonym; primary label is "
                        f"{result['actual_label']!r}",
                    )
                )
            else:
                result["status"] = "label_mismatch"
                result["detail"] = (
                    f"claimed {expected_label!r}, actual {result['actual_label']!r}"
                )
                return result

    if branch:
        ancestors = ancestor_curies(curie, relation=branch_relation) if branch != curie else set()
        if branch not in ancestors and branch != curie:
            result["status"] = "wrong_branch"
            result["detail"] = f"not a descendant of {branch}"
            return result

    # Importers can hold stale copies; lack of a defining copy requires review,
    # but does not prove deletion in the source ontology.
    home = term.get("_home_ontology")
    if not term.get("is_defining_ontology"):
        warnings.append(
            (
                "imported_only",
                f"no defining copy verified for {home}; found a copy in "
                f"{result['ontology']!r}",
            )
        )

    if term.get("type") not in (None, "class"):
        warnings.append(
            ("not_a_class", f"term type is {term.get('type')!r}, not a class")
        )

    if warnings:
        order = {"imported_only": 0, "not_a_class": 1, "matched_synonym": 2}
        warnings.sort(key=lambda item: order[item[0]])
        result["status"] = warnings[0][0]
        result["detail"] = "; ".join(detail for _, detail in warnings)

    return result


def write_output(results: list[dict], fmt: str, output: str | None) -> None:
    """Emit TSV or JSON to a path or stdout."""
    stream = open(output, "w", encoding="utf-8", newline="") if output else sys.stdout
    try:
        if fmt == "json":
            json.dump(results, stream, indent=2)
            stream.write("\n")
        else:
            writer = csv.DictWriter(
                stream, fieldnames=TSV_COLUMNS, delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(results)
    finally:
        if output:
            stream.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate ontology CURIEs against EBI OLS4.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("term", nargs="*", help="CURIEs to validate")
    parser.add_argument(
        "--input",
        help="TSV/CSV with an id column and an optional label column ('-' for stdin)",
    )
    parser.add_argument(
        "--branch", help="require every term to be a descendant of this CURIE"
    )
    parser.add_argument(
        "--branch-relation", choices=("hierarchical", "is-a"), default="hierarchical",
        help="hierarchical includes part-of/develops-from; is-a checks subclass ancestry only",
    )
    parser.add_argument(
        "--expect-ontology",
        help="comma-separated OLS ontology ids every term must come from",
    )
    parser.add_argument(
        "--strict", action="store_true", help="treat warnings as failures"
    )
    parser.add_argument(
        "--format", choices=("tsv", "json"), default="tsv", help="output format"
    )
    parser.add_argument("-o", "--output", help="write here instead of stdout")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        pairs = read_pairs(args)
    except (ValueError, OSError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    if not pairs:
        print("No terms given. See --help.", file=sys.stderr)
        return 2

    if args.branch and not is_curie(args.branch):
        print(f"--branch expects a CURIE, got {args.branch!r}", file=sys.stderr)
        return 2
    if args.branch:
        try:
            root = term_detail(args.branch)
        except OlsError as exc:
            print(f"Could not resolve --branch: {exc}", file=sys.stderr)
            return 2
        if not root or root.get("is_obsolete"):
            print("--branch must resolve to a current OLS term.", file=sys.stderr)
            return 2

    expect_ontologies = (
        {value.strip().lower() for value in args.expect_ontology.split(",") if value.strip()}
        if args.expect_ontology
        else None
    )

    results = []
    for curie, label in pairs:
        try:
            results.append(
                check_term(
                    curie,
                    label,
                    branch=args.branch,
                    expect_ontologies=expect_ontologies,
                    branch_relation=args.branch_relation,
                )
            )
        except OlsError as exc:
            print(f"OLS lookup failed for {curie}: {exc}", file=sys.stderr)
            return 2

    write_output(results, args.format, args.output)

    failed = [r for r in results if r["status"] in FAIL_STATUSES]
    warned = [r for r in results if r["status"] in WARN_STATUSES]
    summary = f"{len(results)} checked, {len(failed)} failed, {len(warned)} warned"
    print(summary, file=sys.stderr)
    if failed or (args.strict and warned):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-a87fa2355c98d2f9"></a>

### `scripts/zooma_client.py`

<!-- embedded-resource: {"path":"scripts/zooma_client.py","encoding":"utf-8","bytes":5374,"sha256":"a69b297af37765e2df0a2da902b6638e61fce795e24a26657a0f3b3377bbc400"} -->
````python
#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""EBI ZOOMA annotate client.

ZOOMA maps free text to ontology IRIs using curated annotation history. It is
a fallback when OLS lexical search fails on lab shorthand (``PBMC``, ``WT``),
not a replacement for OLS.

Unfiltered annotate is unusable — ``propertyValue=liver`` returns FOODON,
XAO, BTO, and UBERON as equally HIGH hits. Always pass an ontology filter.

Standard library only. Reuses ``iri_to_curie`` from ``ols_client`` so IRI
shapes stay consistent with the rest of the skill.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from ols_client import iri_to_curie

ZOOMA_ANNOTATE = "https://www.ebi.ac.uk/spot/zooma/v2/api/services/annotate"
USER_AGENT = "single-file-agent-collection-ontology-term-resolution/1.4"
TIMEOUT = 60
MAX_ATTEMPTS = 3
RETRY_STATUS = {429, 500, 502, 503, 504}

# Legacy output field ``safe`` means this confidence bucket only. Neither HIGH
# nor GOOD proves semantic equivalence, curation, currency or correct context.
SAFE_CONFIDENCE = {"HIGH", "GOOD"}


class ZoomaError(RuntimeError):
    """A request to ZOOMA failed in a way the caller cannot paper over."""


def ontology_filter(ontologies: list[str]) -> str:
    """Build the ``filter`` query value ZOOMA requires.

    Empty required sources permit all curated sources. Ontology ids are
    lowercase OLS ids (``uberon``, ``cl``); defining_only excludes imports.
    """
    ids = ",".join(item.strip().lower() for item in ontologies if item.strip())
    if not ids:
        raise ZoomaError("ZOOMA annotate requires at least one ontology id")
    if "none" in ids.split(","):
        raise ZoomaError("'none' removes the server's ontology restriction; use a real ontology id")
    if any(not item or not all(c.isalnum() or c in "_.-" for c in item) for item in ids.split(",")):
        raise ZoomaError("invalid OLS ontology id")
    return f"ontologies:[{ids}],defining_only:[true]"


def annotate(
    text: str,
    *,
    ontologies: list[str],
    property_type: str | None = None,
) -> list[dict]:
    """Call ``/annotate`` and return the raw hit list.

    ``ontologies`` is required. Calling this without a filter is how you get
    ``FOODON:03309772`` for ``liver``.
    """
    params: dict[str, Any] = {
        "propertyValue": text,
        "filter": ontology_filter(ontologies),
    }
    if property_type:
        params["propertyType"] = property_type
    url = f"{ZOOMA_ANNOTATE}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})

    last: Exception | None = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                payload = json.load(response)
            if not isinstance(payload, list):
                raise ZoomaError(f"ZOOMA returned a non-list body for {text!r}")
            return payload
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code not in RETRY_STATUS:
                raise ZoomaError(f"ZOOMA HTTP {exc.code} for {text!r}") from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last = exc
        if attempt < MAX_ATTEMPTS - 1:
            time.sleep(1.5 * (attempt + 1))
    raise ZoomaError(f"ZOOMA request failed after {MAX_ATTEMPTS} attempts: {url} ({last})")


def flatten_hit(hit: dict) -> list[dict]:
    """Turn one ZOOMA annotation into one row per semantic tag."""
    confidence = (hit.get("confidence") or "").upper()
    prop = hit.get("annotatedProperty") or {}
    chain = []
    origin = hit
    while isinstance(origin, dict):
        if origin.get("provenance"):
            chain.append(origin["provenance"])
        origin = origin.get("derivedFrom")
    # The v2 compatibility wrapper always says INFERRED_FROM_CURATED, even for
    # lexical or embedding hits. Report the underlying source's evidence.
    provenance = chain[-1] if chain else {}
    source = provenance.get("source") or {}
    rows = []
    tags = hit.get("semanticTags") or []
    if not tags:
        return [
            {
                "iri": "",
                "curie": "",
                "confidence": confidence or "UNKNOWN",
                "safe": False,
                "evidence": provenance.get("evidence") or "",
                "source": source.get("name") or "",
                "property_type": prop.get("propertyType") or "",
                "property_value": prop.get("propertyValue") or "",
                "provenance_chain": chain,
            }
        ]
    for iri in tags:
        iri = str(iri)
        rows.append(
            {
                "iri": iri,
                "curie": iri_to_curie(iri) or "",
                "confidence": confidence or "UNKNOWN",
                "safe": confidence in SAFE_CONFIDENCE,
                "evidence": provenance.get("evidence") or "",
                "source": source.get("name") or "",
                "property_type": prop.get("propertyType") or "",
                "property_value": prop.get("propertyValue") or "",
                "provenance_chain": chain,
            }
        )
    return rows

````
