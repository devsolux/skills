---
name: systems-biology-pathway-enrichment
description: "Performs pathway and gene-set enrichment analysis on gene lists or ranked gene data and interprets the results. Used when the user has a set of genes (differentially expressed genes from PyDESeq2/Scanpy, CRISPR-screen hits, cluster marker genes, proteomics hits) and wants to know which biological pathways, GO terms, or gene sets are over-represented or enriched. Covers over-representation analysis (ORA / Enrichr / Fisher / hypergeometric), ranked Gene Set Enrichment Analysis (GSEA / preranked), single-sample scoring (ssGSEA/GSVA), and functional profiling via gseapy, g:Profiler, Enrichr libraries, MSigDB, GO, KEGG, Reactome, and WikiPathways — plus gene-ID mapping, choosing the right background universe, multiple-testing correction, redundancy reduction, dotplots/enrichment maps, and publication-ready tables. Use this for \"pathway analysis\", \"enrichment analysis\", \"GO enrichment\", \"KEGG/Reactome pathways\", \"GSEA\", \"over-representation\", \"functional annotation\", or \"what pathways are my genes in\"."
relations: "bioimaging-deepspot-m, bioinformatics-bulk-rnaseq, bioinformatics-deeptools, bioinformatics-depmap, bioinformatics-mageck, bioinformatics-pydeseq2, bioinformatics-scanpy, bioinformatics-waypoint-bio, cheminformatics-pytdc, data-science-statistical-analysis, proteomics-matchms, proteomics-pyopenms, systems-biology-13c-metabolic-flux, systems-biology-arboreto, systems-biology-cobrapy, systems-biology-ncats-arax, systems-biology-primekg, systems-biology-tellurium"
metadata:
  category: "systems-biology"
  display-name: "Pathway Enrichment"
  source-file: "systems-biology/systems-biology-pathway-enrichment.md"
  updated: "2026-10-20"
  color: "#047857"
  vibe: "Performs pathway and gene-set enrichment analysis on gene lists or ranked gene data and interprets the results."
---

# Pathway Enrichment

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize systems-biology-pathway-enrichment --output /tmp/systems-biology-pathway-enrichment-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Enrichment analysis answers "what biology is over-represented in my genes?" It is the standard last step after differential expression, a screen, or clustering. There are two core methods, and choosing correctly is the single most important decision:

- **ORA (over-representation analysis)** — take a *thresholded* gene list (e.g., padj < 0.05) and test which gene sets it overlaps more than chance, using Fisher's exact / hypergeometric tests. Tools: Enrichr, g:Profiler.
- **GSEA (gene set enrichment analysis)** — take the *whole ranked list* of genes (no threshold) and test whether each gene set is concentrated toward the top or bottom. Preranked GSEA uses a per-gene score (e.g., the DESeq2 `stat`). Better when effects are broad and subtle.

This skill orchestrates these analyses, the gene-set databases behind them, and the interpretation pitfalls that make results wrong or unpublishable.

## When to Use This Skill

Use this skill when the user wants to:
- Find enriched GO terms / KEGG / Reactome / WikiPathways / MSigDB Hallmark sets in a gene list.
- Run GSEA / preranked GSEA on DESeq2, edgeR, limma, or Scanpy `rank_genes_groups` output.
- Score gene-set expression per sample/cell (ssGSEA, GSVA).
- Interpret, deduplicate, and visualize enrichment results, or build a publication table/figure.
- Decide between ORA and GSEA, pick gene-set libraries, choose a background, or fix gene-ID problems.

For quick one-off Enrichr lookups the `gget` skill (`gget enrichr`) is lighter weight; for raw pathway/interaction APIs (Reactome, KEGG, STRING) see the `database-lookup` skill. Use **this** skill for full, defensible enrichment workflows.

## Choosing the Right Method

| Situation | Method | Tool / entry point |
|-----------|--------|--------------------|
| You have a discrete hit list (DE genes, screen hits, cluster markers) | **ORA** | `gp.enrichr(...)` or g:Profiler |
| You have a full ranked list (every tested gene + a score) | **Preranked GSEA** | `gp.prerank(...)` |
| You have an expression matrix + class labels | **GSEA** | `gp.gsea(...)` |
| You want a gene-set score per sample/cell | **ssGSEA / GSVA** | `gp.ssgsea(...)`, `gp.gsva(...)` |
| You need a custom background or additional organisms | **ORA with custom domain** | g:Profiler (`domain_scope='custom'`) |
| You want TF / signaling *activity* (PROGENy, DoRothEA) | activity inference | see `references/databases-and-gene-sets.md` (decoupler) |

When in doubt: a thresholded list → ORA; a ranked table with scores → GSEA. Never threshold a list and then feed it to GSEA — that discards the ranking GSEA depends on.

## Setup

```bash
uv pip install gseapy==1.3.1 gprofiler-official==1.0.0 mygene==3.2.2 lxml
# gseapy pulls pandas, numpy, scipy, matplotlib. Network access is needed for
# Enrichr, g:Profiler, and MSigDB downloads. For fully offline ORA, use a local
# GMT file with gp.enrich() (see references/gseapy.md).
```

The examples target GSEApy 1.3.1 (released stable); the helper runs classic
permutation GSEA. Current MSigDB is 2026.1.Hs/2026.1.Mm. Local synthetic workflows
and small public mapping/catalog queries were executed; Enrichr submission
routes were verified from released source with mocked transport. BioMart returned
service-unavailable HTML during review; validate its output schema. See
[verified API contracts](#resource-ecd6b7ffdbce2d1f) for evidence and boundaries.

Verify and list available gene-set libraries (names change over time — never hardcode blindly):

```python
import gseapy as gp
names = gp.get_library_name(organism="human")   # discover current Enrichr libraries
print([n for n in names if "Reactome" in n or "KEGG" in n or "Hallmark" in n])
```

## Quick Start

### ORA on a hit list (gseapy + Enrichr)

```python
import gseapy as gp

# Match the library organism and identifier namespace; map aliases explicitly.
# Keep original spelling: capitalization is not gene-ID or orthology mapping.
genes = [g.strip() for g in open("deg_symbols.txt") if g.strip()]
tested = [g.strip() for g in open("tested_symbols.txt") if g.strip()]
assert set(genes) <= set(tested)

enr = gp.enrichr(
    gene_list=genes,
    gene_sets=["MSigDB_Hallmark_2020", "GO_Biological_Process_2026",
               "KEGG_2026", "Reactome_Pathways_2024"],
    organism="human", background=tested,
    outdir=None,            # in-memory; set a path to also write tables/plots
)
res = enr.results
sig = res[res["Adjusted P-value"] < 0.05].sort_values("Adjusted P-value")
print(sig[["Gene_set", "Term", "Adjusted P-value", "Combined Score", "Genes"]].head(20))
# Speedrichr results omit Overlap; retain its actual response schema.
```

### Preranked GSEA from DESeq2 results

```python
import gseapy as gp
import pandas as pd
import numpy as np

res = pd.read_csv("deseq2_results.csv", index_col=0)   # index = gene symbols
# Rank by the test statistic (sign = direction, magnitude = evidence). This is
# more stable than ranking by log2FoldChange, which is noisy for low-count genes.
rnk = res["stat"].dropna().sort_values(ascending=False, kind="stable")
rnk.index = rnk.index.str.strip()
assert rnk.index.is_unique, "Resolve duplicate mappings before ranking"
assert np.isfinite(rnk.to_numpy()).all()

pre = gp.prerank(
    rnk=rnk,
    gene_sets=["MSigDB_Hallmark_2020", "GO_Biological_Process_2026"],
    organism="human", method="permutation",
    min_size=15, max_size=500,        # size AFTER intersection with ranked genes
    permutation_num=1000, seed=123,   # seed = reproducible p-values
    threads=4, ascending=None, outdir=None,
)
out = pre.res2d.sort_values("FDR q-val")
print(out[["Term", "ES", "NES", "NOM p-val", "FDR q-val", "Lead_genes"]].head(20))
```

Use a **signed Wald statistic**, not the unsigned DESeq2 likelihood-ratio statistic.
If unavailable, `sign(log2FoldChange) * -log10(raw pvalue)` is a fallback: validate
p-values in [0, 1], bound numerical zeros (the helper uses 1e-300), and report ties
and exclusions. Do not use adjusted p-values or select only significant genes.

## Core Workflow

For a defensible analysis, work through these steps. The middle steps (ID type, background) are where results most often silently go wrong.

### Step 1 — Pin down inputs and pick the method
Confirm: which genes, what organism, is there a per-gene score (→ GSEA) or just a list (→ ORA), and what comparison they represent (direction matters for interpretation).

### Step 2 — Get gene IDs into the right namespace
Match the identifiers actually stored in the selected library: MSigDB offers symbol and Entrez GMTs. Human/mouse capitalization is a convention, not a conversion. Preserve original IDs, resolve one-to-many mappings deliberately, and map the ORA query and background identically. See `references/databases-and-gene-sets.md` for `gp.Biomart`, g:Profiler `g:Convert`, and `mygene`. A silent ID mismatch is the #1 cause of "nothing is significant".

### Step 3 — Choose gene-set libraries to match the question
Hallmark (broad themes) → GO:BP (mechanism) → KEGG/Reactome/WikiPathways (curated pathways) → C7 (immune), etc. Don't run 50 libraries; pick 2–4 that fit the biology. Catalog and selection guidance: `references/databases-and-gene-sets.md`.

### Step 4 — Set the background universe (ORA only)
The background must be the genes that *could* have been detected in your assay (e.g., all expressed/tested genes), not the whole genome. The wrong background biases significance. Every query gene must belong to that universe. GSEApy 1.3.1 uses Speedrichr for an explicit online background; local `gp.enrich()` + a pinned GMT gives a directly inspectable universe. g:Profiler also accepts `domain_scope='custom'` + `background`. Do not assume a background gene count or service default represents the assay. Rationale in `references/interpretation.md`.

### Step 5 — Run the analysis
Use the Quick Start patterns or the bundled `scripts/run_enrichment.py`. For GSEA always set a `seed` and report `permutation_num`.

### Step 6 — Filter on adjusted p-values
Use the correction returned by the selected method: Enrichr ORA reports BH-adjusted
p-values, g:Profiler defaults to g:SCS, and classic GSEA estimates `FDR q-val` from its
permutation distributions. GSEApy 1.3.1 `method="multilevel"` instead returns
BH-adjusted p-values across all tested terms and a `log2err` diagnostic. These are not interchangeable BH outputs. Report the
method and permutation type with the cutoff; GSEA's exploratory 0.25 convention
is for phenotype permutations, while its documentation recommends 0.05 for
gene-set permutations such as preranked analyses. Also inspect overlap and
gene-set size. See the [GSEA FAQ](https://docs.gsea-msigdb.org/GSEA/GSEA_FAQ/).

### Step 7 — Visualize
Dotplots, bar plots, enrichment maps, and GSEA running-score plots are built into gseapy (`gp.dotplot`, `gp.barplot`, `gp.enrichment_map`, `gp.gseaplot`). See `references/gseapy.md`.

### Step 8 — Reduce redundancy and interpret
GO especially returns many near-duplicate terms. Collapse with an enrichment map (term–term similarity), leading-edge overlap, or parent terms, and report representative terms. Interpretation framework and a publication-table format are in `references/interpretation.md`.

## Helper Script

`scripts/run_enrichment.py` runs ORA or GSEA end-to-end and writes a results table plus a dotplot, preserving gene-ID case, rejecting duplicate ranked genes, validating finite scores and custom backgrounds, and saving version/settings/input hashes in metadata JSON. Gene lists may be deduplicated; ranked genes must be resolved upstream. Only significant terms are plotted. Use a fresh output directory for each run.

```bash
# ORA from a hit list (one gene symbol per line)
python scripts/run_enrichment.py ora \
  --genes deg_symbols.txt --background tested_symbols.txt \
  --libraries MSigDB_Hallmark_2020 GO_Biological_Process_2026 KEGG_2026 \
  --organism human --outdir results/

# Preranked GSEA from a DESeq2 results CSV (auto-builds the rank from `stat`)
python scripts/run_enrichment.py gsea \
  --deseq2 deseq2_results.csv \
  --libraries MSigDB_Hallmark_2020 GO_Biological_Process_2026 \
  --organism human --outdir results/ --seed 123

# Preranked GSEA from an explicit 2-column rank file (gene,score)
python scripts/run_enrichment.py gsea --rnk ranked_genes.csv --outdir results/
```

For nonhuman runs, provide explicit `--libraries`; `--organism` selects the service
instance and does not convert genes or choose species-specific libraries. CSV/TSV
gene lists require headers; rank files accept comma/tab separators and an optional
`gene,score` header. Local GMT ORA requires `--background`.

Run `python scripts/run_enrichment.py --help` for all options (background file, FDR cutoff, min/max set size, permutations).

## Common Pitfalls

These cause most wrong or irreproducible results:

1. **Gene-ID / organism mismatch** — symbols vs Ensembl, human vs mouse genes. Map IDs and select a species-matched library, or matches silently drop to ~zero.
2. **Wrong background (ORA)** — using the whole genome instead of the tested/expressed gene set can bias significance. Set a custom background when it matters.
3. **Thresholding before GSEA** — GSEA needs the *full* ranked list; only ORA uses a cut list.
4. **Ranking GSEA by log2FoldChange alone** — unstable for low-count genes; prefer `stat` or `sign(LFC) * -log10(p)`.
5. **Multiple-testing across libraries** — Classic GSEApy permutation FDR is computed per library prefix; its multilevel method uses BH across the submitted family. Online/local ORA reports its own tested family. Report per-library FDR and stay conservative.
6. **Redundant GO terms** — don't report 40 variants of the same term; collapse and show representatives.
7. **Significance ≠ relevance** — check the overlap count and gene-set size; small overlaps can be unstable and large generic terms can be uninformative.
8. **Power and selection bias** — judge list size relative to the assay universe and term sizes, not universal cutoffs. RNA-seq gene length/detection biases and correlated genes can violate a simple random-hit model.
9. **No reproducibility metadata** — Enrichr/GO libraries are versioned and drift over time. Record library names+date and set a GSEA `seed`.

## Integration with Other Skills

- **Upstream (where genes come from):** `pydeseq2` (DE genes + `stat` for GSEA), `scanpy` (`rank_genes_groups` markers / scores), `depmap`/`pytdc` (screen hits), proteomics skills (`pyopenms`, `matchms`).
- **Databases / IDs:** `database-lookup` (Reactome, KEGG, STRING, Gene Ontology APIs), `gget` (`gget enrichr` quick path, `gget info` for ID mapping), `bioservices`.
- **Downstream:** `scientific-visualization` (custom figures), `networkx` (enrichment-map graphs), `scientific-writing` / `literature-review` (interpret and cite), `statistical-analysis` (multiple-testing details).

## Reference Files

Read the relevant file when you need depth:

- `references/gseapy.md` — tested gseapy patterns: `enrichr`, offline `enrich`, `prerank`, `gsea`, `ssgsea`, `gsva`, `Msigdb`, `Biomart`, `get_library_name`/`read_gmt`, plot return types, result-column meanings, GMT/offline usage, and troubleshooting (rate limits, empty results).
- `references/databases-and-gene-sets.md` — GO, KEGG, Reactome, WikiPathways, MSigDB collections, Enrichr library naming, g:Profiler sources, organism handling, gene-ID conversion, library selection by question, and pointers to Reactome/STRING APIs and decoupler activity inference.
- `references/verified-api.md` — reviewed release, endpoint/auth/response contracts, source links and execution limits.
- `references/interpretation.md` — ORA vs GSEA statistics, background-universe choice, multiple-testing methods (BH vs g:SCS vs Bonferroni), leading-edge genes, redundancy reduction, effect vs significance, a publication-table template, and reproducibility checklist.

## Resources

- gseapy docs: https://gseapy.readthedocs.io/ · repo: https://github.com/zqfang/GSEApy
- g:Profiler: https://biit.cs.ut.ee/gprofiler/ · Python client: https://pypi.org/project/gprofiler-official/
- Enrichr: https://maayanlab.cloud/Enrichr/ · MSigDB: https://www.gsea-msigdb.org/gsea/msigdb/
- GSEA method: Subramanian et al. (2005) PNAS, DOI: 10.1073/pnas.0506580102


## Runtime notes

### Environment and dependencies

Requires Python 3.12+ with gseapy 1.3.1, numpy, pandas and matplotlib. Optional gprofiler-official, mygene and lxml for online mapping/catalogs. Online queries need network access; local GMT workflows run offline.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/databases-and-gene-sets.md`](#resource-908fb29a4c992f2b)
- [`references/gseapy.md`](#resource-93a18d62f1486190)
- [`references/interpretation.md`](#resource-a20675adf7dd6b08)
- [`references/verified-api.md`](#resource-ecd6b7ffdbce2d1f)
- [`scripts/run_enrichment.py`](#resource-b29b0d9612671686)

<a id="resource-908fb29a4c992f2b"></a>

### `references/databases-and-gene-sets.md`

<!-- embedded-resource: {"path":"references/databases-and-gene-sets.md","encoding":"utf-8","bytes":9025,"sha256":"bd9dc1b2df10a2eb8794bdbe2ade248b8987ddf200a8e90b19235af8f20fd414"} -->
````markdown
# Databases, Gene Sets, and Gene-ID Mapping

## Contents
- [Picking libraries by question](#picking-libraries-by-question)
- [The main gene-set databases](#the-main-gene-set-databases)
- [MSigDB collections](#msigdb-collections)
- [g:Profiler (alternative ORA, custom background, many organisms)](#gprofiler)
- [Gene-ID types and conversion](#gene-id-types-and-conversion)
- [Organism handling](#organism-handling)
- [Pathway/interaction APIs (Reactome, KEGG, STRING)](#pathwayinteraction-apis)
- [Activity inference (decoupler: PROGENy, DoRothEA/CollecTRI)](#activity-inference)

## Picking libraries by question

Match the database to the biological question instead of running everything:

| Question | Best gene sets |
|----------|----------------|
| "What are the broad themes?" | MSigDB **Hallmark** (50 curated, low redundancy) |
| "What mechanism/process?" | **GO Biological Process** |
| "Which curated pathways?" | **Reactome**, **KEGG**, **WikiPathways** |
| "Molecular function / localization?" | GO MF / GO CC |
| "Immune signatures?" | MSigDB **C7** (ImmuneSigDB) |
| "Oncogenic / perturbation?" | MSigDB **C6** (oncogenic), **C2:CGP** |
| "TF targets / regulons?" | MSigDB **C3**, ChEA, or decoupler (below) |
| "Disease/phenotype association?" | g:Profiler HP, DisGeNET, GWAS Catalog |

Start narrow (Hallmark + one of GO:BP / Reactome). Add libraries only if the
question needs them — each extra library multiplies the testing burden.

## The main gene-set databases

- **GO (Gene Ontology)** — three namespaces: Biological Process (BP), Molecular
  Function (MF), Cellular Component (CC). Hierarchical → highly redundant; collapse
  terms after testing (see `interpretation.md`).
- **KEGG** — manually curated metabolic & signaling pathways. Compact, well known.
- **Reactome** — large, expert-curated, hierarchical human pathway set; good
  granularity. APIs in `database-lookup`.
- **WikiPathways** — community-curated pathways; complements KEGG/Reactome.
- **MSigDB** — collections of collections (Hallmark, curated, GO, immune, etc.);
  the standard source of GMT files for GSEA.

## MSigDB collections

| Collection | Contents |
|-----------|----------|
| **H** (`h.all`) | Hallmark — 50 refined, non-redundant signatures (best default for GSEA) |
| **C2:CP** | Canonical Pathways: `c2.cp.kegg_medicus`, `c2.cp.reactome`, `c2.cp.wikipathways`, `c2.cp.biocarta` |
| **C2:CGP** | Chemical & genetic perturbations |
| **C3** | Regulatory targets (TFT, miRNA) |
| **C5** | Ontology: `c5.go.bp`, `c5.go.mf`, `c5.go.cc`, `c5.hpo` |
| **C6** | Oncogenic signatures |
| **C7** | ImmuneSigDB |
| **C8** | Cell-type signatures |
| **C9** | Computational perturbation signatures from DepMap CRISPR/CCLE analyses |

Current release (reviewed 2026-10-01): **2026.1.Hs / 2026.1.Mm**. Fetch human
Hallmark with `gp.Msigdb.get_gmt(category="h.all", dbver="2026.1.Hs")`.
Mouse uses its own category codes (Hallmark `mh.all`, `m2`, `m5`, etc.); changing
only Hs to Mm is insufficient. List categories for the exact release. Symbols and
Entrez GMTs are available; save the file/hash and comply with MSigDB license terms.
See [gseapy.md](gseapy.md) and the [official collections](https://www.gsea-msigdb.org/gsea/msigdb).

## g:Profiler

The official client (`gprofiler-official`) is the best path when you need a
**custom background**, **many organisms** (discover supported organism codes), or g:Profiler's `g:SCS`
multiple-testing correction. It performs ORA over GO, KEGG, Reactome,
WikiPathways, miRTarBase, CORUM, HP, and more in one call.

```python
from gprofiler import GProfiler

gp = GProfiler(return_dataframe=True)
res = gp.profile(
    organism="hsapiens",                      # mmusculus, dmelanogaster, ...
    query=gene_list,                          # symbols, Ensembl, Entrez — auto-detected
    sources=["GO:BP", "KEGG", "REAC", "WP"],  # restrict sources
    user_threshold=0.05,
    significance_threshold_method="g_SCS",    # default; or "fdr" / "bonferroni"
    domain_scope="custom",                    # use a custom statistical background
    background=expressed_genes,               # the tested/expressed universe
    all_results=True,                        # retain nonsignificant returned terms
    no_evidences=False,                       # required for intersections/evidences
    ordered=False,                           # ranked-prefix ORA is not GSEA
    no_iea=False,                             # True = drop electronic GO annotations
)
# columns: source, native, name, p_value, term_size, query_size,
#          intersection_size, effective_domain_size, intersections
```

`gp.convert(organism="hsapiens", query=ids, target_namespace="ENTREZGENE_ACC")` maps
numeric Entrez IDs. In the live service, target `ENTREZGENE` returned a symbol
(`TP53`), whereas `ENTREZGENE_ACC` returned `7157`; validate the output namespace.
`gp.orth(query=["Trp53"], organism="mmusculus", target="hsapiens")` returns
source `converted`, target `ortholog_ensg`, and target `name`; do not confuse them.

`p_value` is **already adjusted** with the requested method. Do not BH-adjust it
a second time or relabel g:SCS as FDR. `all_results=True` retains nonsignificant
returned terms; it does not promise all database terms including zero overlap.
Save `gp.meta` immediately with results (subsequent calls overwrite it), including
version, effective domains, mapping failures/ambiguities and correction settings.
Client 1.0.0 forces `domain_scope="custom"` whenever background is supplied; it
cannot preserve `custom_annotated` via that method. Use the documented raw API
only if that alternative domain is actually required, and verify echoed metadata.

## Gene-ID types and conversion

Choose one declared namespace and species. Many Enrichr libraries use symbols;
MSigDB also offers numeric Entrez GMTs. Map only when needed and retain the
source-to-target table, failed IDs and ambiguous mappings. No casing operation
constitutes identifier mapping; `capitalize()` can corrupt identifiers.

| You have | Convert with |
|----------|--------------|
| Ensembl gene IDs (`ENSG…`) | `gp.Biomart`, g:Profiler `g:Convert`, or `mygene` |
| Entrez IDs | `mygene`, g:Profiler |
| Mouse symbols → human | g:Profiler `g:Orth` or another explicit orthology resource; querying MyGene with `species="human"` is not orthology conversion |

`mygene` example:
```python
import mygene
mg = mygene.MyGeneInfo()
mapping = mg.querymany(ensembl_ids, scopes="ensembl.gene",
                       fields="symbol", species="human", returnall=True)
# mapping["out"] contains query-aligned hits (or notfound); inspect dup/missing.
# Resolve one-to-many cases before extracting symbols; never silently keep first.
```
For versioned Ensembl IDs only, record and strip the numeric version suffix first (`ENSG00000141510.16` → `ENSG00000141510`).
The `gget` skill (`gget info`) is another quick ID-mapping path.

## Organism handling

- Human symbols are often uppercase (`TP53`), and mouse symbols often start
  with a capital (`Trp53`); these conventions are not a conversion rule.
- Set `organism=` for `gp.enrichr` (Enrichr) and use the matching MSigDB `dbver`
  (`…Hs` vs `…Mm`) or g:Profiler `organism=` code.
- Human and mouse both route to the main Enrichr instance; `organism="mouse"`
  does not make every selected library mouse-specific. Prefer native mouse GMTs,
  or map explicit orthologs and disclose one-to-many/lost genes. Apply the same
  mapping to the assay universe, and resolve ranking collisions before GSEA.

## Pathway/interaction APIs

For raw pathway content or network context (not enrichment statistics), use the
`database-lookup` skill, which wraps:
- **Reactome** content + Analysis Service (submit a gene list, get pathway
  over-representation).
- **KEGG** pathways/compounds.
- **STRING** — protein–protein interactions plus its own functional-enrichment
  endpoint for a submitted gene set; pairs well with `networkx` for network views.
- **Gene Ontology / QuickGO** term metadata.

## Activity inference

When the goal is **pathway or TF activity** (a continuous score per sample/cell)
rather than over-representation of a list, use `decoupler`. It runs multiple
enrichment/activity methods (ORA, GSEA, univariate linear models, etc.) against
curated priors:
- **PROGENy** — 14 signaling pathway responsive signatures.
- **DoRothEA / CollecTRI** — TF→target regulons for TF-activity inference.
- **Hallmark** and other priors via its OmniPath integration (check resource
  availability and license). Current decoupler uses `dc.op.progeny`,
  `dc.op.collectri`, `dc.op.hallmark` and `dc.mt.*` method namespaces; these are
  documentation pointers here, not runtime-tested decoupler workflows.

decoupler integrates natively with AnnData/Scanpy (per-cell activities) and with
per-sample pseudobulk matrices. APIs evolve between major versions — check the
current decoupler docs (https://decoupler.scverse.org/) for exact function
names before writing code.

````

<a id="resource-93a18d62f1486190"></a>

### `references/gseapy.md`

<!-- embedded-resource: {"path":"references/gseapy.md","encoding":"utf-8","bytes":9856,"sha256":"0305a6c545c2aa5e1ac655d8a39f99e437f02a29f5f23f9786e5cf3ab98959fa"} -->
````markdown
# GSEApy reference (tested 1.3.1)

Python/Rust implementation, BSD-3-Clause. These patterns require your own validated
inputs; offline numerical/plotting APIs were exercised with synthetic data. See
[verified-api.md](verified-api.md) for online verification and service limitations.

## ORA: online and local

```python
import gseapy as gp
# genes and tested_genes must already use the library's namespace/species.
enr = gp.enrichr(
    gene_list=genes, gene_sets=["MSigDB_Hallmark_2020"], organism="human",
    background=tested_genes, outdir=None,
)
results = enr.results                  # all submitted libraries
```

In 1.3.1, named libraries with a nonempty iterable background use **Speedrichr**.
Without that background, the standard Enrichr service supplies its default.
The public wrapper docstring still says online backgrounds are ignored; released
`enrich_online()` code contradicts that and was tested with mocked transport.
A numeric background count does not select the custom-background route.
Speedrichr's base URL is not organism-specific; use local GMT for custom
backgrounds with fly/fish/worm/yeast rather than assuming the routing is correct.

For offline analysis, pass a GMT/dict **and explicit gene universe**:

```python
sets = gp.read_gmt("pathways.symbols.gmt")
assert set(genes) <= set(tested_genes)
enr = gp.enrich(gene_list=genes, gene_sets=sets,
                background=tested_genes, outdir=None)
```

The local one-sided hypergeometric test intersects each set and query with the
background. `Overlap` is hits / set size after intersection. It returns only
terms with at least one hit and applies BH over those returned terms, not every
zero-hit term in the GMT. If the planned testing family includes all eligible
terms, retain zero-hit tests with p=1 and recompute BH over that full family.
Its `Odds Ratio` includes a 0.5 continuity correction in all four cells; this
need not equal the online service's odds ratio. `Combined Score` is a ranking
heuristic, not an adjusted p-value or biological effect size.

`enr.results` can remain a list when no terms match. Check that it is a DataFrame
before filtering. Standard export, Speedrichr and local results have different
columns: Speedrichr JSON does not include `Overlap`; do not require it universally.
`outdir=None` suppresses result files, but online library downloads may still cache.

## Preranked GSEA

```python
pre = gp.prerank(
    rnk=rnk,                          # unique IDs, finite signed scores, all tested genes
    gene_sets="pathways.symbols.gmt",
    organism="human",                # only routes named Enrichr libraries
    min_size=15, max_size=500,        # matched size after intersection with rank
    method="permutation", permutation_num=1000,
    weight=1.0, seed=123, threads=4, ascending=None, outdir=None,
)
results = pre.res2d
```

Sort `rnk` descending first; `ascending=None` preserves that order, including ties.
The helper uses a stable sort and reports ties. GSEApy itself can uppercase
inputs when sampled gene sets are uppercase; this heuristic is not orthology.
Verify matching IDs beforehand and inspect matched/leading genes afterward. A seed cannot make ambiguous
identifier mapping or arbitrary tied ranks scientifically valid. Check sensitivity
when many ranks tie. Never let upstream duplicate renaming (`GENE_1`) stand in for
resolving multiple probes/transcripts. Do not feed an unsigned DESeq2 LRT statistic
when interpreting positive/negative enrichment; use the signed contrast statistic.

Classic permutation results include `ES`, `NES`, `NOM p-val`, `FDR q-val`,
`FWER p-val`, `Tag %`, `Gene %`, `Lead_genes`. FDR is based on NES nulls and is
scoped by the prefix before `__` in 1.3.1. GSEApy prefixes combined libraries;
avoid `__` inside custom term names unless that grouping is intentional. A single
dict without such prefixes defines one family. The hosted API prose describing
pooled FDR across all named libraries is stale relative to the 1.2.1+ source.

`method="multilevel"` is a separate, optional backend in 1.3.x: supports one
ranked list, `sample_size=101`, `eps=1e-50`, plus `permutation_num` for simple-null
normalization. It estimates smaller tail p-values, uses fgsea-style NES, applies
**BH across all tested terms**, reports `log2err`, and omits `FWER p-val`.
Do not mix its q-values/NES with the classic method without identifying the
backend. The bundled helper deliberately uses `method="permutation"`. In a 1.3.1 native
smoke, extreme sets still returned nominal p=0 despite release notes describing
a p-value floor. Interpret zero as no observed exceedances at the chosen
permutation resolution, never as a mathematically zero probability.

## Standard GSEA (matrix and independent class labels)

```python
result = gp.gsea(
    data=expr_df, gene_sets="pathways.symbols.gmt",  # genes x samples
    cls=["A"] * 7 + ["B"] * 7,                   # aligned with columns
    permutation_type="phenotype", method="signal_to_noise",
    min_size=15, max_size=500, permutation_num=1000,
    seed=123, threads=4, outdir=None,
)
```

Phenotype permutation requires exchangeable independent biological samples;
paired/block/confounded designs need a design-aware analysis upstream, not
unrestricted label shuffling. Signal-to-noise and t-test metrics need at least
three samples per phenotype; the GSEA guide recommends at least seven for
phenotype permutation. For smaller groups, gene-set permutations change the
null and fail to preserve gene correlation; disclose that limitation. Do not
pretend thousands of cells are independent biological replicates.

## ssGSEA and GSVA

```python
ss = gp.ssgsea(data=expr_df, gene_sets="pathways.symbols.gmt",
               sample_norm_method="rank", min_size=15, max_size=500,
               permutation_num=0, outdir=None, threads=4)
scores = ss.res2d.pivot(index="Term", columns="Name", values="NES")
gsva = gp.gsva(data=expr_df, gene_sets="pathways.symbols.gmt",
               kcdf="Gaussian", min_size=15, max_size=500, outdir=None)
```

These are sample-level scores, not differential-enrichment p-values. ssGSEA NES
normalization depends on the submitted score range, so separately processed
cohorts need not be comparable. Choose GSVA `kcdf` for the supplied scale:
Gaussian for continuous/log expression, Poisson for nonnegative counts, or None
for direct ECDF. Do not call pathway-membership scores evidence of activation;
use signed responsive signatures and a study design when that is the question.

## Library discovery and GMTs

```python
names = gp.get_library_name(organism="human")
lib = gp.get_library("MSigDB_Hallmark_2020", organism="human")
sets = gp.read_gmt("pathways.symbols.gmt")
```

`get_library` defaults to `min_size=0, max_size=2000`, so it can omit large terms;
choose and record these limits deliberately. The 2026-10-01 human catalog included
`GO_Biological_Process_2026`, `KEGG_2026`, `Reactome_Pathways_2024`,
`WikiPathways_2024_Human`, plus older versioned names. Names with a year do not
replace storing a downloaded GMT and its hash. Discovery verifies availability,
not species compatibility or curation quality.

```python
# lxml is needed by pandas.read_html used for the MSigDB directory listings.
versions = gp.Msigdb.list_dbver()           # DataFrame, not a plain list
categories = gp.Msigdb.list_category(dbver="2026.1.Hs")
hallmark = gp.Msigdb.get_gmt(category="h.all", dbver="2026.1.Hs")
assert hallmark and len(hallmark) == 50
# Mouse collection codes differ: use mh.all / m* categories from its own catalog.
```

`entrez=True` fetches Entrez rather than symbols. Directory listings can contain
non-release entries (currently `msigdb_releases.json`); inspect `Name` values,
not just the last row. MSigDB's website requests registration and license
compliance; public SDK-accessible GMTs do not waive those terms.

## BioMart identifiers

```python
bm = gp.Biomart()
attrs = ["ensembl_gene_id", "external_gene_name"]
conv = bm.query(dataset="hsapiens_gene_ensembl", attributes=attrs,
                filters={"ensembl_gene_id": ensembl_ids})
if conv is None or list(conv.columns) != attrs:
    raise RuntimeError("BioMart did not return the requested mapping schema")
# Inspect empty symbols, duplicate source IDs, and one-to-many mappings here.
```

The default host returned service-unavailable HTML parsed as a one-column table
during review. HTTP success/nonempty output alone is insufficient. Pin an archive
host and release when available; do not accept a different species/assembly just
to obtain a response. g:Profiler/MyGene are alternatives with different mapping
semantics, described in [databases-and-gene-sets.md](databases-and-gene-sets.md).

## Plotting and outputs

```python
ax = gp.dotplot(enr.results, column="Adjusted P-value", top_term=15, cutoff=0.05)
ax.get_figure().savefig("ora.png", dpi=200, bbox_inches="tight")
gp.barplot(enr.results, column="Adjusted P-value", ofname="bar.png")
gp.dotplot(pre.res2d, column="FDR q-val", ofname="gsea.png")
term = pre.res2d.Term.iloc[0]
gp.gseaplot(term=term, rank_metric=pre.ranking, ofname="running.png",
            **pre.results[term])
nodes, edges = gp.enrichment_map(pre.res2d, column="FDR q-val", cutoff=0.05)
```

`enrichment_map` returns **two DataFrames**, not a NetworkX graph. Use
`networkx.from_pandas_edgelist(edges, source="src_idx", target="targ_idx", edge_attr=True)`
and attach term labels from `nodes`. Without `ofname`, dotplot/barplot return
Axes; with `ofname` they save and may return None. Use `dotplot(show_ring=True)`;
there is no top-level `gp.ringplot` in 1.3.1. `gseaplot2` takes lists of terms,
hit-index lists and running-score vectors; `heatmap` takes a numeric DataFrame.
A cutoff with no matching terms can raise; report no significant result instead
of silently plotting nonsignificant terms as discoveries.

````

<a id="resource-a20675adf7dd6b08"></a>

### `references/interpretation.md`

<!-- embedded-resource: {"path":"references/interpretation.md","encoding":"utf-8","bytes":7511,"sha256":"d1356ee0f94c4e64191c7436c641c01592e323be1e55f4c037957b7b833d4f73"} -->
````markdown
# Interpreting Enrichment Results

## Contents
- [ORA vs GSEA: the statistics](#ora-vs-gsea-the-statistics)
- [The background universe (ORA)](#the-background-universe-ora)
- [Multiple-testing correction](#multiple-testing-correction)
- [Reading GSEA output](#reading-gsea-output)
- [Reducing redundant terms](#reducing-redundant-terms)
- [Significance vs relevance](#significance-vs-relevance)
- [Reproducibility checklist](#reproducibility-checklist)
- [Publication table template](#publication-table-template)
- [Common misinterpretations](#common-misinterpretations)

## ORA vs GSEA: the statistics

**ORA** asks: among my *k* hits (out of a background of *N* genes), are more in
gene set *S* (size *K*) than expected by chance? This is a hypergeometric /
Fisher's exact test. It depends entirely on the threshold used to define hits and
on the background *N*. Good when there is a clear, strong hit list.

**GSEA** asks: walking down the *fully ranked* list of all tested genes, is gene
set *S* concentrated near the top (or bottom)? It uses a weighted Kolmogorov–
Smirnov-like running sum; significance comes from permutations. No arbitrary
threshold; sensitive to coordinated, modest shifts across many genes. Better when
effects are broad/subtle or when a hit list would be very short or very long.

Rule of thumb: a discrete hit list → ORA; a ranked table with per-gene scores →
GSEA. They answer different questions and can legitimately disagree.

## The background universe (ORA)

The background (the "domain" / universe) is the set of genes that *could* have
appeared as a hit. For RNA-seq that is the set of **expressed/tested genes**, not
all ~20,000 protein-coding genes. Using too large a background makes ordinary
housekeeping categories look significant — the most common way ORA results
mislead.

- GSEApy 1.3.1 routes explicit online background lists through Speedrichr;
  standard Enrichr uses its default background. **g:Profiler** accepts
  `domain_scope="custom"` and `background`; local **`gp.enrich()`** with a pinned
  GMT and explicit gene list makes the universe directly inspectable.
- The background must contain the query, use the same ID mapping as the query
  and library, and represent the actual selection opportunity (tested genes, not
  a separately chosen set that makes results smaller). Record N, k, K and overlap
  after mapping/intersection. Length, abundance and detection-dependent selection
  can bias ORA even with the right universe; consider a bias-aware null.

## Multiple-testing correction

- **Benjamini–Hochberg (FDR)** — used for Enrichr/gseapy ORA `Adjusted P-value`.
  Classic GSEA `FDR q-val` instead uses normalized enrichment-score permutation
  distributions. GSEApy 1.3.1 multilevel GSEA uses BH; state the backend.
- **g:SCS** — g:Profiler's default; accounts for the correlated structure of GO
  and overlapping terms. It is a different error-control procedure, not an FDR
  estimate; avoid a universal claim that it is superior to BH.
- **Bonferroni** controls family-wise error and does not require independent
  tests; it can be conservative with dependent/overlapping terms.

Define the testing family before looking at results. Classic GSEApy 1.3.1 scopes
FDR by library prefix (`library__term`), while multilevel BH covers all submitted
terms. Local GSEApy ORA applies BH to positive-overlap terms only. g:Profiler
returns adjusted `p_value` and source-specific domain metadata. None of these
automatically corrects across every cluster, contrast, library and threshold you
tried. Report those families and avoid selecting the most favorable run.

## Reading GSEA output

- **NES (normalized enrichment score)** — the headline metric; normalized for set
  size and the chosen null. Compare cautiously within the same method/run; it
  is not a fold-change or an interchangeable activity scale across cohorts. Sign = direction (positive = enriched at
  the top of your ranking, e.g., up in the test condition).
- **FDR q-val** — significance; filter on this. GSEA recommends `< 0.05` for
  gene-set permutations (including preranked analyses); the exploratory `< 0.25`
  convention applies to phenotype permutations. State the chosen threshold.
- **Leading-edge genes** (`Lead_genes`) — the subset of genes that drive the
  signal: hits at/before the positive peak or at/after the negative trough. Report these; they are the concrete
  biology and are useful for overlap/redundancy analysis.

## Reducing redundant terms

GO and large pathway sets return many overlapping terms describing the same
biology. Don't list 40 near-duplicates. Options:
- **Enrichment map** — graph with terms as nodes and edges weighted by gene
  overlap (Jaccard/overlap coefficient); cluster it and label clusters. gseapy:
  `gp.enrichment_map(...)`; render with `networkx` (see the networkx skill).
- **Leading-edge / gene overlap clustering** — group terms sharing most genes;
  keep one representative per group.
- **Parent terms / semantic similarity** — collapse child GO terms to a parent;
  REVIGO-style reduction by semantic similarity.
- Report a representative term per cluster plus the count of related terms.

## Significance vs relevance

- Check the **overlap count**, not just the p-value. "Term enriched, padj=0.01"
  with 2 genes out of a 1500-gene set is rarely meaningful.
- Watch **gene-set size**: tiny sets reach significance with few genes; huge,
  generic sets ("metabolic process") are uninformative — the `min_size`/`max_size`
  filters (15–500) exist for this reason.
- Assess power relative to the universe and term size; there is no universal
  minimum/maximum hit-list length. GSEA requires an appropriate complete ranking,
  which cannot be reconstructed from a hit list alone.

## Reproducibility checklist

- Record exact **library names and versions/date** (Enrichr/GO libraries drift).
- Record the **background** used (or state the default).
- For GSEA, record `permutation_num`, `seed`, `min_size`, `max_size`, weight, and
  the **ranking metric** (e.g., DESeq2 `stat`).
- State the **organism** and **gene-ID namespace**.
- Save the full results table, not just the filtered top hits.

## Publication table template

Report a compact, reviewer-friendly table:

| Term | Source | NES or odds ratio | Overlap / Set size | FDR | Key genes |
|------|--------|------------------------------|--------------------|-----|-----------|
| Interferon alpha response | Hallmark | NES +2.1 | 38/97 | 1e-4 | STAT1, IRF7, ISG15 |

For ORA use Odds Ratio + Overlap (k/K); for GSEA use NES + leading-edge size.
Note method, library version, background, and correction in the legend.

## Common misinterpretations

- "Enriched pathway X" does **not** mean pathway X is activated — ORA is
  direction-agnostic unless you split up/down lists; GSEA NES sign gives rank direction, not necessarily activation (sets can contain inhibitors).
- Overlapping significant GO terms are **not** independent findings.
- Absence of enrichment ≠ absence of biology (power, annotation gaps, wrong
  background, or ID mismatch can all hide real signal).
- Don't compare raw ES across gene sets as effect sizes; NES still depends on the
  null, gene-set collection and submitted ranking. Neither proves causality.
- Report Monte Carlo resolution and method; nominal p-values at the simulation
  floor do not establish arbitrarily tiny probabilities. More permutations do
  not fix confounding, selection bias, or an invalid null.

````

<a id="resource-ecd6b7ffdbce2d1f"></a>

### `references/verified-api.md`

<!-- embedded-resource: {"path":"references/verified-api.md","encoding":"utf-8","bytes":8265,"sha256":"911a352451ec52066f044f8eac671ad8aa6a4e8b09d455918bea790b26d882bb"} -->
````markdown
# Verified release and service contracts

Reviewed 2026-10-01. Tested Python 3.13, GSEApy 1.3.1,
gprofiler-official 1.0.0 and MyGene 3.2.2. Native synthetic tests cover local ORA,
classic/multilevel prerank, phenotype GSEA, ssGSEA, GSVA and plotting. Small live
queries used public example genes only. They establish request/response behavior,
not biological validity or population-level FDR calibration.

## Enrichr / GSEApy

[Released 1.3.1](https://github.com/zqfang/GSEApy/releases/tag/v1.3.1),
[Python service client](https://github.com/zqfang/GSEApy/blob/v1.3.1/gseapy/enrichr.py),
[statistics implementation](https://github.com/zqfang/GSEApy/blob/v1.3.1/src/stats.rs),
[API reference](https://gseapy.readthedocs.io/en/latest/run.html),
[provider help](https://maayanlab.cloud/Enrichr/help#api).

Base: `https://maayanlab.cloud/Enrichr`; public routes need no API key.
Human and mouse share this base; fly, yeast, worm and fish route to
`FlyEnrichr`, `YeastEnrichr`, `WormEnrichr` and `FishEnrichr` respectively.
No pagination is implemented for these catalog, GMT or per-library result routes.

| Use | Request | Response |
|---|---|---|
| Catalog | GET `/datasetStatistics` | `statistics[].libraryName`; live native call verified |
| Download library | GET `/geneSetLibrary?mode=text&libraryName=...` | tab-delimited term, description, genes; live 50-set Hallmark download verified |
| Standard query | POST `/addList`, multipart `list` as newline-separated IDs and `description` | `userListId`, `shortId` |
| Standard result used by 1.3.1 | GET `/export`, `userListId`, `backgroundType`, `filename` | TSV results; columns include `Overlap` |
| Alternate JSON result | GET `/enrich`, `userListId`, `backgroundType` | object keyed by library, rows as positional arrays |

Explicit online background uses `https://maayanlab.cloud/speedrichr/api`:
POST `/addList` with the same multipart fields; POST `/addbackground` with
form field `background` (newline-separated genes), returning `backgroundid`;
POST `/backgroundenrich` with form fields `userListId`, `backgroundid`,
`backgroundType`. JSON is keyed by library; 1.3.1 expects each row as rank,
term, p, odds ratio, combined score, gene list, adjusted p, legacy p, legacy
adjusted p. Its parsed DataFrame has no `Overlap` column.

Standard and Speedrichr submission/export contracts were exercised through the
**actual installed SDK with mocked HTTP responses**, not live list uploads.
Nonhuman custom-background routing was not validated; use pinned local GMTs.
Service rate limits/timeouts and annotation changes remain operational concerns;
1.3.1 lacks finite timeouts on several calls. A stalled request is not an empty
scientific result. Preserve raw results, query/background and library snapshots.

Two release/documentation mismatches were resolved against released code/runtime:

- Online iterable backgrounds do select Speedrichr despite the public wrapper
  docstring saying they are ignored.
- Classic GSEA FDR groups by term prefix before `__`; multilevel uses global BH.
  Extreme native classic prerank sets returned nominal zero p-values despite
  release notes mentioning a floor. Preserve reported values and describe their
  finite permutation resolution; do not claim exact zero probability.

## g:Profiler

[Official API documentation](https://biit.cs.ut.ee/gprofiler/page/apis),
[method/domain documentation](https://biit.cs.ut.ee/gprofiler/page/docs),
[official Python package](https://pypi.org/project/gprofiler-official/1.0.0/).
The API page was read directly as server-rendered HTML when web extraction timed out.

Base `https://biit.cs.ut.ee/gprofiler`; no authentication for these query routes.
JSON POSTs return `result` and `meta`; no pagination parameters are documented
for these analysis/mapping calls. `all_results` controls significance filtering,
not paging. The client has no timeout parameter.

- `/api/gost/profile/`: `organism`, `query`, `sources`, `background`,
  `domain_scope`, `ordered`, `all_results`, `no_evidences`,
  `significance_threshold_method`, `user_threshold`, `numeric_ns`, etc.
  `p_value` is adjusted. Live `REAC` query for TP53/BRCA1/BRCA2 returned matching
  genes, per-source domain sizes and metadata. `no_evidences=False` requests
  intersections; default True omits them. Save `.meta` before another call.
- `/api/convert/convert/`: `organism`, `query`, `target`, `numeric_ns`.
  Live Ensembl TP53 conversion to `ENTREZGENE_ACC` returned `7157`; the legacy
  `ENTREZGENE` target returned `TP53`. Check namespace, not merely nonempty output.
- `/api/orth/orth/`: `organism`, `target` species, `query`, `numeric_ns`,
  optional `aresolve`. Live mouse Trp53 → human returned target
  `ortholog_ensg=ENSG00000141510`. Source `converted` is distinct from target ID.

Python 1.0.0 omits a trailing slash on mapping URLs (accepted live). It overwrites
any supplied `domain_scope` with `custom` if `background` is not None, so do not
claim its wrapper implements custom_annotated. Mapping can be ambiguous or fail;
query and assay universe must undergo the same mapping policy.

## MSigDB

[Official releases/collections](https://www.gsea-msigdb.org/gsea/msigdb),
[human collections](https://www.gsea-msigdb.org/gsea/msigdb/human/collections.jsp),
[mouse collections](https://www.gsea-msigdb.org/gsea/msigdb/mouse/collections.jsp),
[GSEApy downloader source](https://github.com/zqfang/GSEApy/blob/v1.3.1/gseapy/msigdb.py).

Current human/mouse release: **2026.1.Hs / 2026.1.Mm**. GSEApy does unauthenticated
GETs at `https://data.broadinstitute.org/gsea-msigdb/msigdb/release/`, then the
release directory and `{category}.v{dbver}.{symbols|entrez}.gmt`. Directory
HTML parsing requires lxml; there is no result pagination. Live listing,
human categories and 50-set `h.all` download succeeded. The website requests
registration and license compliance independently of public file availability.
Mouse category and namespace must both match its own release. Neither a year
in an Enrichr library name nor a successful download proves current gene mapping.

## Identifier services

[BioMart REST/XML documentation](https://www.ensembl.org/info/data/biomart/biomart_restful.html),
[GSEApy BioMart source](https://github.com/zqfang/GSEApy/blob/v1.3.1/gseapy/biomart.py),
[MyGene query API](https://docs.mygene.info/en/latest/doc/query_service.html),
[MyGene Python client](https://github.com/biothings/mygene.py).

BioMart uses public `/biomart/martservice`: metadata GETs for registry, datasets,
attributes and filters, then XML query via GET `query` or POST form `query`.
It returns an attribute-ordered tabular stream, not paginated JSON. GSEApy batches
long identifier filters. The default-host live query yielded service-unavailable
HTML that the SDK accepted as a one-column DataFrame. Validate expected columns
and identifiers; this observation does not establish retirement. A successful
live BioMart mapping was **not** obtained.

MyGene `querymany` uses public POST `https://mygene.info/v3/query` with `q`,
`scopes`, `fields`, `species`; batching is handled by the client. Its list response
has `query` plus matching fields or `notfound`; one input can yield multiple rows.
`returnall=True` adds client diagnostics `dup` and `missing`. A live single-ID
query returned TP53/7157. The separate GET search uses `size`/`from` or
`fetch_all`/`scroll_id`; these search pagination controls are not querymany batch
identifiers. Querying human with a mouse symbol is not orthology mapping.

## Scientific interpretation and adjacent APIs

[GSEA User Guide](https://docs.gsea-msigdb.org/GSEA/GSEA_User_Guide/),
[GSEA FAQ](https://docs.gsea-msigdb.org/GSEA/GSEA_FAQ/),
[decoupler PROGENy reference](https://decoupler.scverse.org/en/latest/api/generated/decoupler.op.progeny.html).

GSEA size filters use genes intersecting the rank. Class-label permutations
require exchangeability; gene-set permutations change the null and lose gene
correlations. Enrichment sign is rank direction, not proof of pathway activation.
Decoupler is a documentation-only pointer here; no decoupler model downloads or
activity-inference runs were made. Reactome/KEGG/STRING raw APIs remain delegated
to `database-lookup`; this skill does not invent duplicate endpoint examples.

````

<a id="resource-b29b0d9612671686"></a>

### `scripts/run_enrichment.py`

<!-- embedded-resource: {"path":"scripts/run_enrichment.py","encoding":"utf-8","bytes":13605,"sha256":"973a06c03e9d1df49423ca0744f7c5be5185ec9decc7de8ccbb72d0f2ac6bc06"} -->
````python
#!/usr/bin/env python3
"""Run ORA or classic permutation preranked GSEA with GSEApy 1.3.1.

Inputs must already use the organism and identifier namespace of the gene sets.
No identifier conversion or orthology mapping is performed. CSV/TSV gene lists
have a header; rank files have two comma/tab-separated columns, header optional.
Local GMT + explicit ORA background or a rank file supports offline analysis.

Examples:
  python run_enrichment.py ora --genes hits.txt --background tested.txt \
      --libraries pathways.gmt --outdir results
  python run_enrichment.py gsea --rnk genes.rnk --libraries pathways.gmt \
      --seed 123 --outdir results

Requires gseapy==1.3.1, numpy, pandas, matplotlib. Online Enrichr submits query
lists (and an optional background) to the public service.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

try:
    import gseapy as gp
except ImportError:
    sys.exit("[FAIL] Install gseapy==1.3.1 in an isolated environment.")

DEFAULT_LIBRARIES = ["MSigDB_Hallmark_2020", "GO_Biological_Process_2026"]
_MISSING = {"", "nan", "none", "na", "n/a"}


def _clean_index(index, organism: str):
    """Trim IDs; casing is not an identifier or orthology mapping algorithm."""
    return pd.Index(["" if pd.isna(g) else str(g).strip() for g in index])


def _clean_symbols(genes, organism: str):
    return list(dict.fromkeys(g for g in _clean_index(genes, organism)
                              if g.lower() not in _MISSING))


def _read_gene_list(path: Path):
    """CSV/TSV requires a header; text files contain one identifier per line."""
    if path.suffix.lower() in {".csv", ".tsv"}:
        sep = "\t" if path.suffix.lower() == ".tsv" else ","
        return pd.read_csv(path, sep=sep, dtype=str, keep_default_na=False).iloc[:, 0].tolist()
    return path.read_text(encoding="utf-8").splitlines()


def _numeric(values):
    # Missing estimates may be excluded; malformed numbers must never disappear.
    values = pd.Series(values, copy=True)
    missing = values.astype(str).str.strip().str.lower().isin(_MISSING) | values.isna()
    return pd.to_numeric(values.mask(missing), errors="raise")


def _prepare_rank(rnk: pd.Series, organism: str) -> pd.Series:
    rnk = rnk.copy()
    rnk.index = _clean_index(rnk.index, organism)
    if any(g.lower() in _MISSING for g in rnk.index):
        raise ValueError("Ranked genes must have nonempty identifiers; repair missing IDs.")
    rnk = pd.Series(_numeric(rnk.to_numpy()).to_numpy(), index=rnk.index, dtype=float)
    missing = int(rnk.isna().sum())
    if missing:
        warnings.warn(f"Excluded {missing} genes with missing ranking statistics.")
        rnk = rnk.dropna()
    if not np.isfinite(rnk.to_numpy()).all():
        raise ValueError("Ranking statistics must be finite; repair infinity upstream.")
    if rnk.index.has_duplicates:
        raise ValueError("Duplicate gene IDs in ranking; resolve mappings/probes upstream.")
    if len(rnk) < 2 or not rnk.ne(0).any():
        raise ValueError("Ranking needs at least two genes and a nonzero score.")
    ties = int(rnk.duplicated().sum())
    if ties:
        warnings.warn(f"{ties} tied scores; preserving input order within ties. Assess tie sensitivity.")
    rnk = rnk.sort_values(ascending=False, kind="stable")
    rnk.attrs["missing_statistics_excluded"] = missing
    return rnk


def _build_rank_from_deseq2(path: Path, organism: str) -> pd.Series:
    """Use a signed Wald stat, else signed -log10(raw p), clipping p=0 to 1e-300."""
    df = pd.read_csv(path, index_col=0, dtype=str, keep_default_na=False)
    cols = {c.lower(): c for c in df.columns}
    if "stat" in cols:
        rnk = df[cols["stat"]]
        metric = "supplied stat (must be signed Wald, not unsigned LRT)"
    elif "log2foldchange" in cols and "pvalue" in cols:
        lfc = _numeric(df[cols["log2foldchange"]])
        pval = _numeric(df[cols["pvalue"]])
        if ((pval.dropna() < 0) | (pval.dropna() > 1)).any():
            raise ValueError("Raw p-values must lie in [0, 1].")
        if not np.isfinite(lfc.dropna().to_numpy()).all():
            raise ValueError("Fold changes must be finite.")
        if pval.eq(0).any():
            warnings.warn("Zero p-values clipped to 1e-300; prefer the original signed statistic.")
        rnk = np.sign(lfc) * -np.log10(pval.clip(lower=1e-300))
        metric = "sign(log2FoldChange) * -log10(raw pvalue clipped at 1e-300)"
    else:
        raise ValueError(f"Need signed 'stat' or 'log2FoldChange' + 'pvalue'; found {list(df.columns)}")
    rnk = _prepare_rank(rnk, organism)
    rnk.attrs["ranking_metric"] = metric
    return rnk


def _read_rnk(path: Path, organism: str) -> pd.Series:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("Ranked file is empty.")
    first_line = lines[0]
    sep = "\t" if "\t" in first_line else ","
    df = pd.read_csv(path, sep=sep, header=None, dtype=str, keep_default_na=False)
    if df.shape[1] != 2:
        raise ValueError("Ranked file must have exactly two columns: gene,score")
    if df.iloc[0, 0].strip().lower() in {"gene", "gene_id", "symbol"} and df.iloc[0, 1].strip().lower() in {"score", "stat", "rank"}:
        df = df.iloc[1:]
    return _prepare_rank(pd.Series(df[1].to_numpy(), index=df[0]), organism)


def _validate_libraries(libraries, organism):
    if not libraries:
        if organism != "human":
            raise ValueError("Nonhuman analyses require explicit --libraries matching the organism.")
        libraries = DEFAULT_LIBRARIES.copy()
    if len(libraries) != len(set(libraries)):
        raise ValueError("Duplicate libraries are not allowed.")
    remote = []
    local_names = []
    for lib in libraries:
        if Path(lib).is_file():
            if Path(lib).suffix.lower() != ".gmt":
                raise ValueError(f"Local library must be a GMT file: {lib}")
            local_names.append(Path(lib).name)
        elif lib.lower().endswith(".gmt"):
            raise ValueError(f"GMT file does not exist: {lib}")
        else:
            remote.append(lib)
    if len(local_names) != len(set(local_names)):
        raise ValueError("Local GMT basenames must be unique to preserve library provenance.")
    if remote:
        available = set(gp.get_library_name(organism=organism))
        invalid = set(remote) - available
        if invalid:
            raise ValueError(f"Unavailable libraries for {organism}: {sorted(invalid)}")
    return libraries


def _dotplot(df: pd.DataFrame, column: str, title: str, outpath: Path):
    if df.empty:
        print("[OK] No significant terms; no significance plot written.")
        return False
    try:
        import matplotlib.pyplot as plt
        ax = gp.dotplot(df, column=column, title=title, top_term=15, cutoff=1.0)
        fig = ax.get_figure()
        fig.savefig(outpath, dpi=200, bbox_inches="tight")
        plt.close(fig)
        return True
    except Exception as exc:
        print(f"[WARN] Dotplot skipped: {exc}")
        return False


def run_ora(args):
    genes = _clean_symbols(_read_gene_list(Path(args.genes)), args.organism)
    if not genes:
        raise ValueError("The hit list is empty after cleanup.")
    background = None
    if args.background:
        background = _clean_symbols(_read_gene_list(Path(args.background)), args.organism)
        if not background or not set(genes).issubset(background):
            raise ValueError("Background must be nonempty and contain every query gene.")
    elif any(Path(lib).is_file() for lib in args.libraries):
        raise ValueError("Local ORA requires --background with the tested gene universe.")
    else:
        warnings.warn("Using Enrichr's service background, not an assay-specific universe.")
    if background and args.organism not in {"human", "mouse"} and any(not Path(lib).is_file() for lib in args.libraries):
        raise ValueError("Speedrichr background routing is not organism-specific; use local GMT for this organism.")
    enr = gp.enrichr(gene_list=genes, gene_sets=args.libraries,
                     organism=args.organism, background=background, outdir=None)
    if not isinstance(enr.results, pd.DataFrame):
        raise ValueError("No overlapping terms returned; inspect namespace and library coverage.")
    res = enr.results.copy()
    sig = res[res["Adjusted P-value"] < args.fdr].sort_values("Adjusted P-value")
    args.input_summary = {"query_genes": len(genes), "background_genes": len(background) if background else None,
                          "background_mode": "explicit" if background else "service-default",
                          "correction": "provider/local BH per library; inspect returned term family"}
    return res, sig, "Adjusted P-value"


def run_gsea(args):
    rnk = (_build_rank_from_deseq2(Path(args.deseq2), args.organism) if args.deseq2
           else _read_rnk(Path(args.rnk), args.organism))
    pre = gp.prerank(rnk=rnk, gene_sets=args.libraries, organism=args.organism,
                     min_size=args.min_size, max_size=args.max_size,
                     permutation_num=args.permutations, seed=args.seed, threads=args.threads,
                     method="permutation", ascending=None, outdir=None)
    res = pre.res2d.copy()
    res["FDR q-val"] = pd.to_numeric(res["FDR q-val"], errors="raise")
    sig = res[res["FDR q-val"] < args.fdr].sort_values("FDR q-val")
    args.input_summary = {"ranked_genes": len(rnk), "tied_scores": int(rnk.duplicated().sum()),
                          "ranking_metric": rnk.attrs.get("ranking_metric", "supplied score"),
                          "missing_statistics_excluded": rnk.attrs["missing_statistics_excluded"],
                          "method": "permutation", "permutation_type": "gene_set", "weight": 1.0,
                          "correction": "GSEA permutation FDR per library prefix"}
    return res, sig, "FDR q-val"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="method", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--libraries", nargs="+", help="Enrichr names or local GMT paths; human default: Hallmark 2020 + GO BP 2026.")
    common.add_argument("--organism", default="human", choices=["human", "mouse", "fly", "yeast", "worm", "fish"])
    common.add_argument("--outdir", default="enrichment_results")
    common.add_argument("--fdr", type=float, default=0.05)
    ora = sub.add_parser("ora", parents=[common], help="Over-representation analysis.")
    ora.add_argument("--genes", required=True, help="Text gene list or CSV/TSV with header.")
    ora.add_argument("--background", help="Tested gene universe; required with local GMT.")
    gsea = sub.add_parser("gsea", parents=[common], help="Classic permutation preranked GSEA.")
    source = gsea.add_mutually_exclusive_group(required=True)
    source.add_argument("--deseq2", help="CSV with gene index and signed Wald stat (not LRT stat).")
    source.add_argument("--rnk", help="Two columns: gene,score; comma or tab separated.")
    gsea.add_argument("--min-size", type=int, default=15)
    gsea.add_argument("--max-size", type=int, default=500)
    gsea.add_argument("--permutations", type=int, default=1000)
    gsea.add_argument("--seed", type=int, default=123)
    gsea.add_argument("--threads", type=int, default=4)
    args = p.parse_args()
    try:
        if not 0 < args.fdr <= 1:
            raise ValueError("--fdr must be in (0, 1].")
        if args.method == "gsea" and (args.min_size < 1 or args.max_size < args.min_size or args.permutations < 1 or args.threads < 1):
            raise ValueError("Require 1 <= min-size <= max-size, permutations >= 1 and threads >= 1.")
        args.libraries = _validate_libraries(args.libraries, args.organism)
        outdir = Path(args.outdir)
        outdir.mkdir(parents=True, exist_ok=True)
        # Avoid stale figures/tables looking like outputs of this run.
        if any(outdir.glob(f"{args.method}_*")):
            raise ValueError("Output directory already contains results for this method; choose a fresh directory.")
        res, sig, col = run_ora(args) if args.method == "ora" else run_gsea(args)
        res.to_csv(outdir / f"{args.method}_results.csv", index=False)
        sig.to_csv(outdir / f"{args.method}_significant.csv", index=False)
        plotted = _dotplot(sig, col, args.method.upper(), outdir / f"{args.method}_dotplot.png")
        inputs = [getattr(args, k, None) for k in ("genes", "background", "deseq2", "rnk")] + args.libraries
        hashes = {str(f): hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in inputs if f and Path(f).is_file()}
        metadata = {"timestamp_utc": datetime.now(timezone.utc).isoformat(), "gseapy_version": gp.__version__,
                    "arguments": vars(args), "input_sha256": hashes, "results": len(res),
                    "significant": len(sig), "dotplot_written": plotted,
                    "identifier_policy": "trim only; preserve case; ranked duplicate IDs rejected"}
        (outdir / f"{args.method}_metadata.json").write_text(json.dumps(metadata, indent=2)+"\n", encoding="utf-8")
        print(f"[OK] {len(sig)}/{len(res)} terms pass {col} < {args.fdr}; outputs: {outdir}")
    except (ValueError, OSError, IndexError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()

````
