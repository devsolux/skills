---
name: protein-design-glycoengineering
description: "Analyzes and engineers protein glycosylation by scanning canonical N-glycosylation sequons, describing S/T-rich regions, checking curated glycan evidence, and preparing NetNGlyc, NetOGlyc and GlycoSHIELD workflows. Use for glycoprotein engineering, antibody Fc glycosylation, glycan shielding, and site-specific glycoproteomics interpretation."
relations: "lab-automation-adaptyv, protein-design-esm, protein-design-tamarind"
metadata:
  category: "protein-design"
  display-name: "Glycoengineering"
  source-file: "protein-design/protein-design-glycoengineering.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Analyzes and engineers protein glycosylation by scanning canonical N-glycosylation sequons, describing S/T-rich regions, checking curated glycan evidence, and preparing NetNGlyc, NetOGlyc and GlycoSHIELD workflows."
---

# Glycoengineering

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize protein-design-glycoengineering --output /tmp/protein-design-glycoengineering-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use for canonical N-glycosylation candidate analysis, O-GalNAc candidate triage,
antibody glycoform comparison, or structural glycan shielding. Keep four kinds of
result separate: sequence motif, prediction, experimentally supported occupancy,
and glycan structure/composition. None alone establishes all the others.

This workflow focuses on eukaryotic secretory-pathway N-glycosylation and mucin-type
O-GalNAc. O-GlcNAc, O-mannose, O-fucose and other O-linked modifications require
appropriate evidence and predictors; S/T enrichment does not identify the type.

## Workflow

1. Record the protein accession, isoform/version, exact sequence, expression host,
   signal peptide/transmembrane topology and construct boundaries. Preserve a
   mapping from submitted sequence coordinates to mature protein, PDB chain/residue
   identifiers and antibody numbering where relevant.
2. Scan canonical N-X-[S/T] candidates with X not Pro. Retain overlaps: `NNST`
   has candidates starting at 1 and 2. A missing canonical motif does not rule out
   unusual N-glycosylation; a present motif does not establish occupancy.
3. Prioritize secreted/luminal/extracellular regions using topology and curated
   evidence. Sequence-only results in a cytoplasmic region are not evidence of
   secretory-pathway glycosylation.
4. For O-GalNAc, use S/T density only as a descriptive feature, then inspect a
   suitable predictor and cell/transferase context. **Do not exclude SP/TP motifs**:
   adjacent Pro can be favorable, depending on the GalNAc-transferase and context.
   See [the GalNAc-T substrate study](https://doi.org/10.1093/glycob/cwu089).
5. Propose explicitly numbered mutations, list every changed residue and rescan
   the full product for lost/created overlapping motifs. Evaluate structural and
   expression effects independently of glycosylation.
6. Validate occupancy and glycoforms experimentally, with localization evidence,
   glycan composition/structure confidence, and the biological assay required by
   the engineering objective. For biosimilar comparisons, match sample handling,
   analytical coverage and quantification before comparing glycan percentages.

## Local sequence analysis

The standard-library helper [scripts/glycoengineering_tools.py](#resource-2c147bac6b95af47)
replaces copied snippets. Import it with this skill's `scripts/` directory on
`PYTHONPATH`, or run Python from that directory. It accepts raw canonical
20-amino-acid sequences, normalizes whitespace/case, and rejects FASTA headers,
gaps, unknown residues and empty input. Parse FASTA records first; do not remove
unknown residues because that changes coordinates. Coordinates are 1-based in the
normalized submitted sequence.

```python
from glycoengineering_tools import (
    normalize_sequence, find_n_glycosylation_sequons,
    eliminate_glycosite, add_glycosite, find_st_rich_sites,
)

sequence = normalize_sequence("NNST")
sites = find_n_glycosylation_sequons(sequence)
assert [site["position"] for site in sites] == [1, 2]

mutant = eliminate_glycosite(sequence, 1, "Q")
assert mutant == "QNST"  # the overlapping sequon at position 2 remains
assert [site["position"] for site in find_n_glycosylation_sequons(mutant)] == [2]

# Three intended changes: A1N, P2A, A3T. P->A must be explicit.
parent = "APA"
product = add_glycosite(parent, 1, "T", allow_proline_substitution=True)
changes = [(i, before, after) for i, (before, after) in
           enumerate(zip(parent, product), 1) if before != after]
assert product == "NAT" and len(changes) == 3

# Density is a fraction of residues, not an O-glycosylation probability.
o_candidates = find_st_rich_sites("STPST", window=7, min_st_fraction=0.4)
assert [site["position"] for site in o_candidates] == [1, 2, 4, 5]
```

`eliminate_glycosite` requires a complete canonical sequon and a one-residue
replacement other than N. `add_glycosite` can alter up to three residues; it retains
an existing S/T at +2. Neither function predicts a mutant's fold, glycan occupancy,
function or tolerability. An N-to-Q substitution can change protein behavior even
without a glycan effect.

The S/T density window must be a positive odd integer. Terminal windows shorten,
and their denominator is the actual window length. Dense regions may help triage
mucin-like sequence; isolated real O-GalNAc sites can be missed.

For batch analysis, keep identifiers and normalized sequence lengths:

```python
sequences = {"overlap": "NNST", "control": "APAA", "mucin_like": "STPST"}
rows = []
for name, raw_sequence in sequences.items():
    seq = normalize_sequence(raw_sequence)
    positions = [site["position"] for site in find_n_glycosylation_sequons(seq)]
    rows.append({"protein": name, "length": len(seq),
                 "n_sequon_positions": positions,
                 "n_sequons_per_100_residues": 100 * len(positions) / len(seq),
                 "st_rich_positions": [site["position"] for site in find_st_rich_sites(seq)]})
```

## Prediction services

Use the official forms, which accept FASTA and return web results; this skill does
not provide a stable submission API or job-polling endpoint. Saving a CGI URL is
not a submitted job. Preserve the output, input and service version together.

| Service | Current documented scope and interpretation |
| --- | --- |
| [NetNGlyc 1.0](https://services.healthtech.dtu.dk/services/NetNGlyc-1.0/) | Human N-glycosylation; reports network potential and jury agreement. Default threshold 0.5; not a calibrated occupancy probability. Up to 2,000 sequences / 200,000 residues total / 4,000 per sequence. SignalP runs, but extracellular topology is not checked. The server may score N-P-S/T; exclude these from the canonical candidate set unless independent evidence warrants review. |
| [NetOGlyc 4.0](https://services.healthtech.dtu.dk/services/NetOGlyc-4.0/) | Mammalian mucin-type O-GalNAc; outputs GFF2 confidence scores, with scores **greater than** 0.5 marked positive. Up to 50 sequences / 200,000 residues total / 4,000 per sequence. Prefer full sequence including signal peptide; isolated sites need 15 residues of flanking context on both sides. A positive supports regional likelihood, not guaranteed site occupancy or glycan type beyond this model's O-GalNAc scope. |

The service documentation and sample output were reviewed; new prediction jobs
were not submitted during this refresh.

## Structural shielding with GlycoSHIELD

[GlycoSHIELD](https://gitlab.mpcdf.mpg.de/dioscuri-biophysics/glycoshield-md/)
grafts pre-simulated glycan conformers onto protein structures and filters steric
clashes. It does not predict which sequons are occupied or run fresh molecular
dynamics for each query. See [Tsai et al., 2024](https://doi.org/10.1016/j.cell.2024.01.034).

Read [references/glycoshield.md](#resource-91911b701728b137) for the pinned source,
installation, direct Python API, input mapping and SASA analysis. **The reviewed
upstream CLI silently ignores several parsed options, including `--mode`,
`--threshold` and `--dryrun`; use the documented direct API workaround.** Outputs
include per-site PDB/XTC ensembles and shielding encoded in a PDB B-factor column;
those values are not crystallographic temperature factors.

## Database evidence and glycan notation

Read [references/glycan_databases.md](#resource-abafd851e80e932d) for the live
GlyTouCan SPARQL lookup, GlyConnect access limitations, curated resources and
notation. Query exact accessions and preserve dataset/source dates, species,
tissue/cell context and supporting publications. Missing records or service errors
cannot establish that a protein is unglycosylated.

A monosaccharide composition such as `Hex:5 HexNAc:4 dHex:1` does not resolve
linkages, branch positions, or distinguish GlcNAc from GalNAc. A cartoon without
linkages is schematic, not IUPAC condensed notation. Use an actual sequence
(WURCS/GlycoCT/IUPAC with its uncertainty retained) and accession when available.
Core fucose attaches to the innermost GlcNAc of an N-glycan, not to core mannose.

## Antibody engineering decisions

Number Fc mutations in an explicit scheme (commonly EU), then map them to the
actual construct. EU N297 is not residue 297 of an isolated Fc FASTA. Fc glycans
and any Fab glycans must be distinguished analytically.

| Objective | Candidate strategy | Required interpretation |
| --- | --- | --- |
| Increase FcγRIIIa engagement / ADCC | Reduce Fc core fucosylation while preserving the glycan | Effect size depends on antibody, receptor and assay; do not assume a universal fold gain. [Structural evidence](https://pubmed.ncbi.nlm.nih.gov/22023369/). |
| Remove canonical Fc N-glycosylation | N297Q/A/D or disrupt the +2 residue with T299A | Sequon disruption; not a guarantee of otherwise unchanged structure or effector function. Verify the actual product. |
| Alter serum persistence | Characterize glycoform-specific clearance with the relevant protein | IgG high-mannose clearance can increase; sialylation is not a universal IgG half-life recipe. [Human PK study](https://pubmed.ncbi.nlm.nih.gov/21421994/). |
| Investigate anti-inflammatory Fc activity | Compare defined sialylated glycoforms | Linkage, preparation and biological model matter. Positive results in particular models do not establish a universal IVIG mechanism. [Defined Fc study](https://pubmed.ncbi.nlm.nih.gov/18420934/). |
| Reduce non-human glycan epitopes | Measure α-Gal and Neu5Gc and select compatible production conditions | Sequence editing alone does not control the host's glycan processing. |
| Study epitope accessibility | Introduce or remove a mapped surface sequon | Confirm occupancy, folding, binding and antigenicity; shielding calculations are geometric hypotheses. |

Fc sequence variants such as S298A/E333A/K334A or F243L-containing combinations
can alter both receptor interaction and host-dependent glycan processing. Do not
label F243L alone as a deterministic defucosylation switch. See the
[2026 Fc-variant glycan study](https://pubmed.ncbi.nlm.nih.gov/41873859/).

## Experimental interpretation and verification boundary

Glycopeptide searches can support peptide identity, composition and sometimes
site localization, without resolving a full glycan structure. Review localization
fragments, competing assignments, search-space choices and error control. In
[Byonic](https://support.proteinmetrics.com/hc/en-us/articles/18139992247060-Byonic-O-Linked-Glycopeptide-Analysis),
composition does not determine topology; O-glycosite ambiguity may remain even
with an identified glycopeptide. Relative signal among detected glycoforms is not
automatically absolute site occupancy; occupancy needs the appropriate modified
and unmodified denominator and analytical response considerations.

Local sequence behavior is covered by synthetic tests. Public accession lookup
was executed; API error handling was mocked. GlycoSHIELD source/argument handling
was checked, but full conformer grafting, GROMACS SASA, DTU jobs, commercial MS
software and biological performance were not executed. Supporting references
record the service/source review date and unresolved access gaps.

## Runtime notes

### Environment and dependencies

Local sequence helpers require Python 3.10+. Public GlyTouCan lookup requires requests and network access. DTU predictors use a browser; optional GlycoSHIELD needs a separate source installation, glycan libraries, and GROMACS for SASA analysis.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/glycan_databases.md`](#resource-abafd851e80e932d)
- [`references/glycoshield.md`](#resource-91911b701728b137)
- [`scripts/glycoengineering_tools.py`](#resource-2c147bac6b95af47)
- [`scripts/glytoucan_lookup.py`](#resource-6e5197d295112243)

<a id="resource-abafd851e80e932d"></a>

### `references/glycan_databases.md`

<!-- embedded-resource: {"path":"references/glycan_databases.md","encoding":"utf-8","bytes":8363,"sha256":"331fa0228959f17488d658a2e048d9a3e4cf613f67f925d9d68b857de506976b"} -->
````markdown
# Glycan databases, evidence and notation

Reviewed 2026-10-01. Public read-only probes below did not use credentials or
submit sequences, structures or private data. A successful transport probe is not
evidence that a database's scientific content is current or complete.

## GlyTouCan: accession to WURCS

[GlyTouCan](https://glytoucan.org/) assigns identifiers to glycan descriptions,
including descriptions with unresolved features. An accession alone does not
establish a fully resolved structure or biological occurrence.

The former example `https://api.glytoucan.org/glycan/{id}` is unsupported here
(the G00055MO probe returned 404). Use the project's documented
[SPARQL structure query](https://code.glytoucan.org/rdf-ontology/sparql-queries/),
restricted to the desired accession:

```python
from glytoucan_lookup import lookup_wurcs

sequences = lookup_wurcs("G00055MO")
print(sequences)
# Live review returned one sequence beginning WURCS=2.0/2,2,1/...
```

Import [scripts/glytoucan_lookup.py](../scripts/glytoucan_lookup.py) from the
skill's scripts directory. Tested with requests 2.34.2.

| Contract | Verified behavior |
| --- | --- |
| Request | Public `GET https://ts.glytoucan.org/sparql`; URL-encoded `query` and `format=application/sparql-results+json`, plus the matching `Accept` header. No API version path or credentials used. |
| Data selection | Named graphs `http://rdf.glytoucan.org/core` and `http://rdf.glytoucan.org/sequence/wurcs`; exact `VALUES ?PrimaryId` match. Accession validation prevents interpolating arbitrary SPARQL. |
| Response | JSON `head.vars` and `results.bindings`; each binding has `PrimaryId.value` and `Sequence.value`. Keep WURCS uncertainty. |
| Pagination | Single-accession lookup has no client pagination or artificial LIMIT. Bulk queries use SPARQL `ORDER BY` and explicit `LIMIT`/`OFFSET`, not a REST cursor. Do not claim a changing dataset was completely enumerated without a stable snapshot. |
| Failure | HTTP, timeout, invalid JSON and schema errors remain errors. An empty binding list means no matching WURCS in the queried graphs, not proof of absence from GlyTouCan. |

The helper sets connection/read timeouts, raises for HTTP failures, checks the
response type, validates the returned accession, and retains all distinct WURCS
sequences. It does not validate WURCS chemistry or register glycans.

## GlyConnect: protein, site and glycan evidence

[GlyConnect](https://glyconnect.expasy.org/) links glycan and protein evidence.
Use its search interface with a UniProt accession, then check species, isoform,
site, glycan/composition, experimental context and publication. The homepage
reports version 2.6.0 dated 2025-11-21; older linked pages still show 1.3.0.
Do not infer one synchronized release across these surfaces.

REST access is currently **unverified**: the official
[Swagger entry point](https://glyconnect.expasy.org/api/docs) redirects with a
schema URL `/api/assets/swagger.json`, which returned 404. The old
`/api/proteins/uniprot/P00533` returned 500; `/api/compositions/protein/1` returned
404. These failures establish neither a supported schema nor no biological data.
The previous functions returning `{}` or `[]` on these errors have been removed.
Do not invent replacements, response envelopes, auth requirements or pagination.

The official [RDF documentation](https://glyconnect.expasy.org/rdf) supports a
SPARQL alternative. This **transport check**, with explicit response negotiation,
was executed and returned one RDF schema triple:

```python
import requests

response = requests.post(
    "https://glyconnect.expasy.org/sparql",
    data="SELECT * { ?s ?p ?o } LIMIT 1",
    headers={"Content-Type": "application/sparql-query",
             "Accept": "application/sparql-results+json"},
    timeout=(10, 45),
)
response.raise_for_status()
if not response.headers.get("Content-Type", "").startswith("application/sparql-results+json"):
    raise ValueError("SPARQL service did not return negotiated JSON")
rows = response.json()["results"]["bindings"]
print(rows)
```

It is a read query despite HTTP POST; no credentials were needed. Form-encoded
`format=json` alone returned CSV during review, so retain the headers above.
JSON follows SPARQL binding objects, not a `data` list. Pagination, when needed,
belongs in the query with stable ordering and `LIMIT`/`OFFSET`; no cursor was
advertised. The live endpoint returned no rows for a bounded UniProt-object probe
and no named graphs for a bounded graph query. Linked protein/site sample query
files also failed. **Protein/site/composition retrieval was not established**;
a successful generic query must not be reported as a successful glycoprotein
lookup. Consult the current ontology/examples and verify actual records before
automating scientific extraction.

## Other resources and tools

| Resource | Use and limits |
| --- | --- |
| [KEGG GLYCAN](https://www.genome.jp/kegg/glycan/) | Glycan G-number records linked to biosynthesis/pathway maps; composition, name and ID search. A pathway association does not demonstrate occupancy on a given protein. |
| [CAZy](https://www.cazy.org/) | Carbohydrate-active enzyme families for enzyme candidate research. Family membership does not uniquely determine substrate specificity. Direct page access returned 403 during review, so current data/release was not verified. |
| [UniCarb-DR](https://unicarb-dr.glycosmos.org/) | Non-curated repository of annotated glycomic MS/MS data with MIRAGE metadata, distinct from curated UniCarb-DB. Review original spectra and experimental context. |
| [GlycoWorkbench archive](https://code.google.com/archive/p/glycoworkbench/) | Legacy Java glycan drawing/mass-spectrum annotation tool; use the official archive linked by UniCarb-DR's [MIRAGE protocol](https://unicarb-dr.glycosmos.org/assets/samplefiles/MIRAGEprotocolv2.0.pdf), not third-party installer mirrors. Modern OS/Java execution was not tested. |
| [Byonic](https://www.proteinmetrics.com/products/byonic) | Commercial glycopeptide database search and spectral annotation. It is not generally a de novo full glycan-structure solver; see the entrypoint's composition/localization caveats. |
| [Mascot](https://www.matrixscience.com/help/o-fucosylated_cid_spectra.html) | Modification-aware peptide search; glycan neutral-loss behavior and residue specificity must be modeled. A generic modification hit is not complete glycan structural assignment. |
| [GlycoMine study](https://pubmed.ncbi.nlm.nih.gov/25568279/) | Historical N-, C- and O-linked site predictor for the human proteome. The publication does not justify claiming separate validated predictions for every O-glycan initiation type; a current hosted service was not verified. |

The former `unicarbkb.org` URL now serves unrelated educational/product content;
it was not retained as an active curated glycan database. The previous unsourced
“SymLink” predictor and generic Skyline glycan-database integration claim could
not be verified from primary documentation and are not actionable workflows here.
No REST routes are asserted for these catalog resources.

## Nomenclature and reporting

Use [SNFG](https://www.ncbi.nlm.nih.gov/glycans/snfg.html) for symbolic figures:

| Residue | Symbol |
| --- | --- |
| Glc / glucose | Blue circle |
| Man / mannose | Green circle |
| Gal / galactose | Yellow circle |
| GlcNAc / N-acetylglucosamine | Blue square |
| GalNAc / N-acetylgalactosamine | Yellow square |
| Neu5Ac / N-acetylneuraminic acid | Purple diamond |
| Fuc / fucose | Red triangle |

Oxford-style Fc shorthand such as G0F, G1F, G2F and G2FS1 describes common glycan
classes. Define the convention, antennae, core fucose, bisection and sialic-acid
linkages; shorthand can leave isomers unresolved. M5 denotes Man5GlcNAc2, whereas
a generic Hex5HexNAc2 composition alone does not identify every monosaccharide or
linkage. Store full WURCS/GlycoCT/IUPAC descriptions when supported by evidence.

For protein sites, always state the numbering system and sequence accession:
precursor, mature protein, isolated Fc, fusion construct and EU positions differ.
Avoid transferring therapeutic site numbers or glycosite counts between constructs
without sequence alignment and experimental evidence. Record observed occupancy,
possible sequons and ambiguous glycopeptide localizations separately.

````

<a id="resource-91911b701728b137"></a>

### `references/glycoshield.md`

<!-- embedded-resource: {"path":"references/glycoshield.md","encoding":"utf-8","bytes":6510,"sha256":"9d1ed3ac48caaf3643a67d45011c5b585853f1bbbd841c98e8a208ae3d9a967a"} -->
````markdown
# GlycoSHIELD source workflow

Reviewed 2026-10-01 against upstream commit
[`f1ca31aa88a2902ca1962edc7571e8b3eb14d933`](https://gitlab.mpcdf.mpg.de/dioscuri-biophysics/glycoshield-md/-/tree/f1ca31aa88a2902ca1962edc7571e8b3eb14d933).
No release tags were returned; setup.py identifies version 0.1. The PyPI
`glycoshield` package endpoint returned 404. Use the source checkout, not an
unrelated or assumed PyPI distribution.

## Installation and input preparation

Illustrative installation, not performed in this refresh:

```bash
git clone https://gitlab.mpcdf.mpg.de/dioscuri-biophysics/glycoshield-md.git
cd glycoshield-md
git checkout f1ca31aa88a2902ca1962edc7571e8b3eb14d933
uv venv .venv
uv pip install --python .venv/bin/python -e .
```

Upstream declares numpy, scipy, matplotlib and MDAnalysis without version pins.
Record a working environment; compatibility with the newest stack is unverified.
SASA requires a working `gmx` executable from GROMACS on `PATH`, installed
separately. Obtain only the glycan conformer libraries needed, following the
upstream downloader/library instructions; no library download was performed here.
Run from a directory containing only the intended inputs and new outputs; the
SASA code uses fixed scratch filenames in its output directory.

The source input file has one whitespace-separated line per site, with comma
lists within the alignment fields:

```text
A 462,463,464 1,2,3 GLYCAN_LIBRARY/Man5.pdb GLYCAN_LIBRARY/Man5_dt1000.xtc A_463.pdb A_463.xtc
A 491,492,493 1,2,3 GLYCAN_LIBRARY/Man5.pdb GLYCAN_LIBRARY/Man5_dt1000.xtc A_492.pdb A_492.xtc
```

These are upstream N-cadherin examples, not universal residue numbers. Align the
protein chain's flanking residue triplet to the library's corresponding triplet.
Verify PDB residue identifiers, missing residues, insertion codes and glycan
attachment geometry explicitly. FASTA offsets are not PDB residue IDs. Preserve
library identity and frame sampling; accepted counts depend on the library and
clash cutoff and are not measured occupancy or a thermodynamic probability.

## CLI forwarding defect and direct API

At the reviewed commit, `GlycoSHIELD.py:run_glycoshield` accepts threshold, mode,
zmin/zmax, dryrun, shuffle_sugar and ignorewarn, but passes **none of them** into
`glycoshield(...)`. A source-execution check with a stub constructor confirmed the
omission. Consequently, `--mode All --threshold 0.7 --dryrun` still uses class
defaults CG / 3.5 Å / dryrun=False. Do not rely on its parsed options.

Use the implementation directly. This call was signature-checked and exercised
with a mock constructor; scientific execution remains **illustrative**:

```python
from glycoshield import glycoshield

gs = glycoshield(
    protpdb="protein.pdb", protxtc=None, inputfile="sequons_input",
    threshold=0.7, mode="All", zmin=None, zmax=None,
    dryrun=True, shuffle_sugar=False, ignorewarn=False,
    skip=1, path="./",
)
accepted_counts = gs.run()
print(accepted_counts)
```

`All` checks against all protein atoms and the upstream recommended cutoff is
0.7 Å; `CG` checks Cα atoms and pairs with 3.5 Å. These are clash heuristics, not
interchangeable physical models. A direct-API dry run still performs calculations
but suppresses the principal ensemble output. Check the library, counts and
geometry before rerunning explicitly with `dryrun=False` in a dedicated output
directory; ancillary behavior was not tested end-to-end. The current `get_sugar_frames`
shuffles a discarded list, so `shuffle_sugar=True` does not randomize the returned
frame order; the example explicitly leaves it disabled.

## SASA analysis

After real PDB/XTC ensembles exist, use matching per-site lists and identical
protein atom order. Probe radii are in **nm**, unlike clash cutoffs in Å. Three
source defects affect the command-line route:

- `--probelist` defaults to a float, then `.split(',')` is called on it.
- `GMXTEST` passes literal `|`, `grep` and `GROMACS version` tokens to `gmx`,
  because its `Popen` call does not invoke a shell.
- `--endframe` / the library's `maxframe` is passed to `gmx sasa -e`, which is an
  **end time in ps**, not a conformer count. Check XTC timestamps before setting it.
  See the [GROMACS SASA options](https://manual.gromacs.org/current/onlinehelp/gmx-sasa.html).

Illustrative direct call with a local, checked version probe replacing the broken
upstream preflight; only signature and mocked argument forwarding were tested:

```python
import subprocess
import glycoshield.lib as gs_lib


def checked_gromacs():
    subprocess.run(["gmx", "--version"], check=True, capture_output=True, text=True)


original_check = gs_lib.GMXTEST
try:
    gs_lib.GMXTEST = checked_gromacs
    results = gs_lib.glycosasa(
        pdblist=["A_463.pdb", "A_492.pdb"],
        xtclist=["A_463.xtc", "A_492.xtc"],
        plottrace=True, probelist=[0.14, 0.25], ndots=24,
        mode="max", keepoutput=False, maxframe=100.0,
        path="./", run_parallel=False,
    )
finally:
    gs_lib.GMXTEST = original_check
```

The 100.0 ps end time is an example, not a validated frame selection. Keep
`plottrace=True`: the reviewed implementation otherwise uses an uninitialized
`residues` variable. `max` selects the maximum of the separate per-glycan relative
SASA reductions at each residue; it is not the joint shielding of all simultaneous
glycans. The PDB B-factor column holds this reduction multiplied by 100. Its
occupancy column marks whether bare-protein SASA was nonzero, **not biological
glycan occupancy**. Check probe/conformer convergence and finite outputs.
Protein motion, glycoform heterogeneity and library coverage remain separate
uncertainties. Full scientific execution and current GROMACS compatibility were
not established by the source/mocked checks.

Sources inspected: upstream [README](https://gitlab.mpcdf.mpg.de/dioscuri-biophysics/glycoshield-md/-/blob/f1ca31aa88a2902ca1962edc7571e8b3eb14d933/README.md),
[CLI](https://gitlab.mpcdf.mpg.de/dioscuri-biophysics/glycoshield-md/-/blob/f1ca31aa88a2902ca1962edc7571e8b3eb14d933/GlycoSHIELD.py),
[implementation](https://gitlab.mpcdf.mpg.de/dioscuri-biophysics/glycoshield-md/-/blob/f1ca31aa88a2902ca1962edc7571e8b3eb14d933/glycoshield/lib.py),
[SASA CLI](https://gitlab.mpcdf.mpg.de/dioscuri-biophysics/glycoshield-md/-/blob/f1ca31aa88a2902ca1962edc7571e8b3eb14d933/GlycoSASA.py),
and [setup.py](https://gitlab.mpcdf.mpg.de/dioscuri-biophysics/glycoshield-md/-/blob/f1ca31aa88a2902ca1962edc7571e8b3eb14d933/setup.py).

````

<a id="resource-2c147bac6b95af47"></a>

### `scripts/glycoengineering_tools.py`

<!-- embedded-resource: {"path":"scripts/glycoengineering_tools.py","encoding":"utf-8","bytes":4956,"sha256":"e47977c4b873aeac963fccd5856184b645eaa9d90dc703c4d846a823d5e5ca0a"} -->
````python
"""Canonical sequon and S/T-density helpers; no occupancy prediction or network calls."""

import math


AMINO_ACIDS = frozenset("ACDEFGHIKLMNPQRSTVWY")


def normalize_sequence(sequence: str) -> str:
    """Normalize raw sequence whitespace/case; reject FASTA, gaps and ambiguity."""
    if not isinstance(sequence, str):
        raise TypeError("sequence must be a string of canonical amino acids")
    sequence = "".join(sequence.split())
    if not sequence.isascii():
        raise ValueError("sequence must use ASCII amino-acid letters")
    sequence = sequence.upper()
    if not sequence or set(sequence) - AMINO_ACIDS:
        raise ValueError("provide a nonempty raw sequence using the 20 canonical amino acids")
    return sequence


def _index(sequence: str, position: int, width: int = 1) -> int:
    if isinstance(position, bool) or not isinstance(position, int):
        raise ValueError("position must be a 1-based integer")
    if not 1 <= position <= len(sequence) - width + 1:
        raise ValueError("position must leave enough residues for the complete sequon")
    return position - 1


def find_n_glycosylation_sequons(sequence: str) -> list[dict]:
    """Return overlapping N-X-[ST], X != P, candidates in 1-based coordinates."""
    seq = normalize_sequence(sequence)
    return [
        {
            "position": i + 1,
            "motif": seq[i:i + 3],
            "context": seq[max(0, i - 3):i + 6],
            "sequon_type": "NX" + seq[i + 2],
        }
        for i in range(len(seq) - 2)
        if seq[i] == "N" and seq[i + 1] != "P" and seq[i + 2] in "ST"
    ]


def eliminate_glycosite(sequence: str, position: int, replacement: str = "Q") -> str:
    """Replace the Asn of a canonical sequon, without claiming biological occupancy."""
    seq = normalize_sequence(sequence)
    idx = _index(seq, position, 3)
    replacement = normalize_sequence(replacement)
    if len(replacement) != 1 or replacement == "N":
        raise ValueError("replacement must be one canonical amino acid other than N")
    if not find_n_glycosylation_sequons(seq[idx:idx + 3]):
        raise ValueError("position is not the Asn of a canonical N-glycosylation sequon")
    return seq[:idx] + replacement + seq[idx + 1:]


def add_glycosite(
    sequence: str,
    position: int,
    flanking_context: str = "S",
    *,
    allow_proline_substitution: bool = False,
) -> str:
    """Introduce a complete sequon; P->A at +1 requires explicit opt-in.

    Existing S/T at +2 is preserved. Otherwise +2 becomes flanking_context.
    Up to three residues may change; rescan the entire product for collateral motifs.
    """
    seq = normalize_sequence(sequence)
    idx = _index(seq, position, 3)
    if not isinstance(flanking_context, str) or flanking_context.upper() not in ("S", "T"):
        raise ValueError("flanking_context must be S or T")
    if not isinstance(allow_proline_substitution, bool):
        raise ValueError("allow_proline_substitution must be a boolean")
    if seq[idx + 1] == "P" and not allow_proline_substitution:
        raise ValueError("the +1 Pro requires an explicit P->A substitution decision")
    product = list(seq)
    product[idx] = "N"
    if product[idx + 1] == "P":
        product[idx + 1] = "A"
    if product[idx + 2] not in "ST":
        product[idx + 2] = flanking_context.upper()
    return "".join(product)


def find_st_rich_sites(
    sequence: str, window: int = 7, min_st_fraction: float = 0.4
) -> list[dict]:
    """Describe S/T density at S/T residues; this is not an O-glycosylation score.

    Windows truncate at sequence termini; the denominator is the actual window
    length. Proline at +1 is not an exclusion criterion for O-GalNAc.
    """
    seq = normalize_sequence(sequence)
    if isinstance(window, bool) or not isinstance(window, int) or window < 1 or window % 2 == 0:
        raise ValueError("window must be a positive odd integer")
    if (
        isinstance(min_st_fraction, bool)
        or not isinstance(min_st_fraction, (float, int))
        or not 0 <= min_st_fraction <= 1
        or not math.isfinite(min_st_fraction)
    ):
        raise ValueError("min_st_fraction must be finite and between 0 and 1")
    candidates = []
    half = window // 2
    for i, residue in enumerate(seq):
        if residue not in "ST":
            continue
        start, end = max(0, i - half), min(len(seq), i + half + 1)
        segment = seq[start:end]
        fraction = sum(aa in "ST" for aa in segment) / len(segment)
        if fraction >= min_st_fraction:
            candidates.append({
                "position": i + 1,
                "residue": residue,
                "st_fraction": fraction,
                "window_start": start + 1,
                "window_end": end,
                "segment": segment,
            })
    return candidates


if __name__ == "__main__":
    print(find_n_glycosylation_sequons("NNST"))
    print(find_st_rich_sites("STPST"))

````

<a id="resource-6e5197d295112243"></a>

### `scripts/glytoucan_lookup.py`

<!-- embedded-resource: {"path":"scripts/glytoucan_lookup.py","encoding":"utf-8","bytes":2657,"sha256":"f0478bbe3bf1566c51e0115d5fd6a11e41d84618464ce730d5ca32f2d6033e59"} -->
````python
"""Read a GlyTouCan accession's WURCS via the documented public SPARQL service."""

import re

import requests


ENDPOINT = "https://ts.glytoucan.org/sparql"


def lookup_wurcs(accession: str) -> list[str]:
    """Return distinct WURCS sequences; raise on transport/schema failures.

    [] means this query returned no WURCS, not that the glycan does not exist.
    No authentication, uploads, registration, or automatic retries are used.
    """
    if not isinstance(accession, str) or not re.fullmatch(r"G[0-9]{5}[A-Z]{2}", accession):
        raise ValueError("expected a GlyTouCan accession such as G00055MO")
    query = f'''
PREFIX glycan: <http://purl.jp/bio/12/glyco/glycan#>
PREFIX glytoucan: <http://www.glytoucan.org/glyco/owl/glytoucan#>
SELECT DISTINCT ?PrimaryId ?Sequence
FROM <http://rdf.glytoucan.org/core>
FROM <http://rdf.glytoucan.org/sequence/wurcs>
WHERE {{
  VALUES ?PrimaryId {{ "{accession}" }}
  ?Saccharide glytoucan:has_primary_id ?PrimaryId ;
              glycan:has_glycosequence ?GlycoSequence .
  ?GlycoSequence glycan:has_sequence ?Sequence ;
    glycan:in_carbohydrate_format glycan:carbohydrate_format_wurcs .
}}
ORDER BY ?PrimaryId ?Sequence
'''
    response = requests.get(
        ENDPOINT,
        params={"query": query, "format": "application/sparql-results+json"},
        headers={"Accept": "application/sparql-results+json"},
        timeout=(10, 45),
    )
    response.raise_for_status()
    media_type = response.headers.get("Content-Type", "").split(";")[0].strip().lower()
    if media_type not in ("application/sparql-results+json", "application/json"):
        raise ValueError("GlyTouCan returned a non-JSON response")
    body = response.json()
    if not isinstance(body, dict) or not isinstance(body.get("results"), dict):
        raise ValueError("GlyTouCan returned an unexpected SPARQL result")
    rows = body["results"].get("bindings")
    if not isinstance(rows, list):
        raise ValueError("SPARQL bindings must be a list")
    sequences = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("SPARQL binding must be an object")
        primary_id, sequence = row.get("PrimaryId"), row.get("Sequence")
        if (
            not isinstance(primary_id, dict)
            or primary_id.get("value") != accession
            or not isinstance(sequence, dict)
            or not isinstance(sequence.get("value"), str)
            or not sequence["value"].startswith("WURCS=")
        ):
            raise ValueError("SPARQL accession/sequence binding did not match the request")
        sequences.add(sequence["value"])
    return sorted(sequences)

````
