---
name: bioinformatics-depmap
description: "Retrieves and analyzes Cancer Dependency Map (DepMap) release data, including CRISPR Chronos gene effects, cancer model annotations, omics biomarkers, and PRISM drug sensitivity. Supports cancer-selective dependency, co-essentiality, and candidate synthetic-lethality analyses with release-aware identifiers and statistical checks."
relations: "bioinformatics-mageck, cheminformatics-pytdc, systems-biology-pathway-enrichment"
metadata:
  category: "bioinformatics"
  display-name: "DepMap — Cancer Dependency Map"
  source-file: "bioinformatics/bioinformatics-depmap.md"
  updated: "2026-10-20"
  color: "#B45309"
  vibe: "Retrieves and analyzes Cancer Dependency Map (DepMap) release data, including CRISPR Chronos gene effects, cancer model annotations, omics biomarkers, and PRISM drug sensitivity."
---

# DepMap — Cancer Dependency Map

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize bioinformatics-depmap --output /tmp/bioinformatics-depmap-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use this skill to rank dependencies in cancer models, compare prespecified biomarker
cohorts, inspect co-essentiality, or relate genetic dependencies to PRISM compound
response. These analyses generate target and synthetic-lethality hypotheses; they
do not establish clinical efficacy, a therapeutic window, or a causal interaction.

DepMap integrates Broad and Sanger CRISPR screens and hosts independent RNAi and
drug-screen datasets. Match each question to its assay and pinned release. RNAi
DEMETER2 is a different perturbation modality, not an older CRISPR scoring method.

## 1. Discover a release, then obtain its files

Use [DepMap Downloads](https://depmap.org/portal/data_page/) and the selected
release's README and release notes. On review, the live catalogue's latest
`DepMap Public` release was **26Q1**, dated 2026-04-01. Rediscover before new work;
a release name or expected quarter is not evidence a release is available.

### Verified public endpoint

`GET https://depmap.org/portal/api/no-captcha/download/files` returns a complete
CSV catalogue, with no request body, API key, or pagination parameters. Required
metadata columns are `release`, `release_date`, `filename`, and `md5_hash`.
The live response also has `url`: **older files can have links, while recent
release rows have blank links**. All 85 entries for 26Q1 had blank `url` values at
review. Treat availability per row, not per endpoint.

The [staff announcement](https://forum.depmap.org/t/provide-an-open-endpoint-for-latest-version-retrieval/4652)
introduced this metadata route in July 2026. The older
`https://depmap.org/portal/api/download/files` catalogue can supply download links
but returned an HTML verification page during review, including with HTTP 200.
Validate content before parsing. Obtain current files through the portal when
verification is required. Refresh expiring signed links immediately before use;
do not fabricate storage URLs or assume every new release is on Figshare.

No supported contract was verified for the former `/api/gene?gene_id=...` or
`/api/data/gene_dependency` examples. Use local release matrices for gene slices.
Do not assume a Python package named `depmap` is an official portal client.

From the skill root, use the bundled [helpers](#resource-e8239fd39261c80a):

```python
from scripts.depmap_data import fetch_catalogue, select_file, verify_md5

catalogue = fetch_catalogue()
public = catalogue[catalogue["release"].str.startswith("DepMap Public ")]
print(public[["release", "release_date"]].drop_duplicates()
      .sort_values("release_date", ascending=False).head(12))

# Explicit example pin; inspect discovery output before selecting your release.
release = "DepMap Public 26Q1"
record = select_file(catalogue, release, "CRISPRGeneEffect.csv")
print(record[["release", "filename", "md5_hash"]])
# After obtaining this file from the portal:
# verify_md5("CRISPRGeneEffect.csv", record["md5_hash"])
```

Save the selected metadata, retrieval date, release citation, local checksum, and
README alongside analysis outputs. Record source dataset terms separately from
this skill's license; newer release terms differ from older Figshare releases.
For a missing published checksum, retain a local SHA-256 and explicitly state
that it was not compared with a publisher checksum.

## 2. Inspect file contracts before joining

The following names were verified in the 26Q1 catalogue. Check that release's
README for units and identifier level before treating a file as a numeric matrix.

| File | Use and important contract |
|---|---|
| `CRISPRGeneEffect.csv` | Integrated, model-level Chronos effects; rows are ModelID, columns preserve `Symbol (EntrezID)` |
| `CRISPRGeneEffectUncorrected.csv` | Uncorrected effects; not interchangeable with corrected effects |
| `CRISPRGeneDependency.csv` | Release-specific dependency statistics; confirm probability/FDR definition and direction in the README |
| `Model.csv` | Model metadata keyed by `ModelID` |
| `ModelCondition.csv` | Growth/treatment conditions keyed by `ModelConditionID`, mapping to `ModelID` |
| `ScreenGeneEffect.csv`, `ScreenSequenceMap.csv`, `CRISPRScreenMap.csv` | Screen-level effects and mappings; multiple screens can belong to one model |
| `OmicsExpressionTPMLogp1HumanProteinCodingGenes.csv` | Expression output with sequencing/model metadata and default-entry flags; exclude metadata columns from expression calculations |
| `OmicsSomaticMutationsMatrixDamaging.csv`, `OmicsSomaticMutationsMatrixHotspot.csv` | Distinct mutation annotations; damaging and hotspot calls answer different biological questions |
| `OmicsCNGeneWGS.csv`, `OmicsCNGeneMC_WES.csv` | Separate WGS/WES copy-number products; do not concatenate as one uniformly processed cohort |
| `PortalOmicsCNGeneLog2.csv` | Transformed portal copy-number product; establish the exact transform before inversion |
| `OmicsProfiles.csv`, `Gene.csv` | Omics provenance/mappings and gene annotations |
| `AchillesScreenQCReport.csv`, `AchillesSequenceQCReport.csv` | Screen/sequence QC; apply documented eligibility rules rather than invented universal cutoffs |

Current model annotations include `CellLineName`, `OncotreeLineage`,
`OncotreePrimaryDisease`, and `OncotreeSubtype`. Legacy `sample_info.csv` fields
(`DepMap_ID`, `lineage`, `primary_disease`) require an explicit conversion.
`Model.csv` includes models without CRISPR measurements: absence from the effect
matrix is not a nondependency score.

Omics may be indexed by `SequencingID`, `ModelConditionID`, or `ModelID`. For a
basal model analysis, use the release's `IsDefaultEntryForModel == Yes` flag,
then require one row per `ModelID`. The condition-level flag
`IsDefaultEntryForMC` answers a different question. Subset the assay/datatype
before selecting defaults from a mapping table. Never average repeated conditions
or count them as independent models without an explicit scientific design.

See the [mapping guide source](https://github.com/broadinstitute/depmap-portal/blob/master/frontend/packages/portal-frontend/src/dataPage/components/MapSection.tsx)
and [metadata definitions](https://forum.depmap.org/t/depmap-metadata/3694).

## 3. Interpret Chronos and inspect a target

Chronos gene effect is continuous and unbounded. More negative values indicate
stronger loss of fitness. In the normalized release matrix, approximately 0 is
the nonessential-control anchor and −1 is the common-essential-control anchor;
−1 is not a dependency boundary. A filter such as ≤ −0.5 is exploratory, not a
p-value, FDR, or probability cutoff. Positive effects may reflect growth advantage
or technical noise and need validation.

For binary calls, inspect the selected file's statistic and direction. A high
dependency probability and a low FDR are different rules. Do not silently convert
between them. Use release-matched positive/negative control lists and QC outputs.
See [score and QC caveats](#resource-3e9cbdbe813475ce).

The following local-data examples are illustrative until run against your chosen
files. Helper behavior is tested using synthetic fixtures; current bulk matrices
were not downloaded during this review.

```python
from scripts.depmap_data import load_gene_effect, load_models, gene_profile

effects = load_gene_effect("CRISPRGeneEffect.csv")
models = load_models("Model.csv")
profile = gene_profile(effects, models, "KRAS (3845)")
print(profile[["CellLineName", "OncotreeLineage", "gene_effect"]].head(20))

# Inspect actual annotation values, then choose an exact cohort.
print(profile["OncotreeLineage"].value_counts())
known = profile.dropna(subset=["OncotreeLineage"])
lung = known.loc[known["OncotreeLineage"].eq("Lung"), "gene_effect"]
other = known.loc[~known["OncotreeLineage"].eq("Lung"), "gene_effect"]
if lung.empty or other.empty:
    raise ValueError("Both cohorts require observed effects and known lineage")
print({"n_lung": len(lung), "n_other": len(other),
       "other_minus_lung_mean": other.mean() - lung.mean(),
       "lung_fraction_below_exploratory_cutoff": (lung <= -0.5).mean()})
```

This is a descriptive comparison against other cancer models, not against normal
tissue. Keep the denominator and missingness counts. Preserve complete gene labels;
a symbol can be ambiguous, and the helper refuses ambiguous symbol resolution.

## 4. Test biomarker associations

1. Define the alteration before inspecting target scores. A damaging-call matrix
   does not establish biallelic loss; activating KRAS hotspots require a different
   definition from generic damaging mutations.
2. Map profiles to the correct model/condition. Use `0` only for an assayed negative,
   `1` for the prespecified biomarker, and missing for unknown status.
3. Restrict to scientifically comparable models (lineage, culture conditions,
   screen source and related-patient structure). Inspect confounding before testing.
4. Test every eligible gene in the planned family, then adjust all its p-values
   before selecting hits. Report group sizes, effect sizes, p-values, and q-values.
5. Validate candidate synthetic lethality with matched/isogenic perturbations and
   rescue or orthogonal evidence; association alone is insufficient.

```python
import pandas as pd
from scripts.depmap_data import biomarker_scan

# User-prepared, release-matched annotation after the mapping and curation above.
status = pd.read_csv("curated_biomarker_status.csv", index_col="ModelID")["status"]
results = biomarker_scan(effects, status, min_n=5)
# Positive effect_size means stronger dependency in biomarker-positive models.
candidates = results.loc[(results["qval"] < 0.1) & (results["effect_size"] > 0)]
```

This one-sided Mann–Whitney screen is exploratory and does not adjust for
covariates. `min_n=5` is an explicit example floor, not a power guarantee. For
inference across lineages, fit an appropriate adjusted model and inspect effect
stability within lineages; do not report the helper's q-value as confounder-adjusted.

## 5. Co-essentiality and drug sensitivity

```python
from scripts.depmap_data import coessentiality

correlates = coessentiality(effects, "KRAS (3845)", min_n=500)
print(correlates[["gene", "n", "r", "pval", "qval"]].head(20))
```

`min_n` is configurable and should be prespecified for the analysis. Sparse genes
can dominate rankings with spurious correlations; always retain the pairwise
sample count. The helper uses pairwise complete observations and skips constant
genes. Pearson/BH output still needs lineage, library, and screen-quality checks;
co-essentiality is not proof of a physical interaction or shared pathway.
The [DepMap team's discussion](https://forum.depmap.org/t/crispr-co-depency-top-hits-obscured-by-newly-added-screens/4503)
documents this specific sparse-coverage failure mode.

For PRISM, first select the exact screen/release and endpoint. Treatment-info CSVs
are annotations, not sensitivity values. The original primary screen's
`primary-screen-replicate-collapsed-logfold-change.csv` has response rows keyed by
cell-line `row_name` and columns keyed by treatment `column_name`. Join the
corresponding cell-line and treatment-info files; retain compound, dose, and
screen identity. Lower log2 fold change indicates greater loss of viability.
Secondary-screen AUC comes from dose-response curve parameters and is not the
same quantity as single-dose log fold change. See the
[PRISM workflow](#resource-3e9cbdbe813475ce) before loading these files.

## Validation and sources

Before reporting: verify release/file identity, unique joins, identifier level,
complete gene labels, cohort membership, missingness, screen eligibility, score
units/direction, multiple-testing family, and whether evidence is observational.
Expression, copy number, and CRISPR can share technical confounders; low expression
does not guarantee a measured score of zero. Broad essentiality motivates normal
cell/selectivity studies; it does not by itself prove a target is undruggable.

- [26Q1 release notes](https://forum.depmap.org/t/announcing-the-26q1-release/4606): library correction and updated annotations.
- [25Q2 release notes](https://forum.depmap.org/t/announcing-the-25q2-release/4257): omics/default mapping and WGS/WES changes.
- [Chronos upstream](https://github.com/broadinstitute/chronos): normalization, copy-number correction, and hit-calling definitions.
- [Dempster et al., Genome Biology 22:343 (2021)](https://doi.org/10.1186/s13059-021-02540-7): Chronos method, PMID 34930405.
- [Original PRISM Repurposing resource](https://depmap.org/repurposing/): release-specific data and READMEs.

The live no-captcha catalogue and original PRISM READMEs were fetched successfully.
The helper uses Python urllib, which succeeded at review; the same public endpoint
returned HTTP 403 with a default requests client. Surface access failures instead
of treating an error page as data.
Protected portal endpoints returned verification pages; authenticated downloads
and current-matrix end-to-end analysis remain unverified. This review makes no
claim of a working bearer-token API or undocumented gene-query endpoints.

## Runtime notes

### Environment and dependencies

Requires Python 3.10+ with numpy, pandas, and scipy>=1.11 for the bundled helpers. Network access is needed for release discovery; downloading current data may require browser verification through the DepMap portal.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/dependency_analysis.md`](#resource-3e9cbdbe813475ce)
- [`scripts/depmap_data.py`](#resource-e8239fd39261c80a)

<a id="resource-3e9cbdbe813475ce"></a>

### `references/dependency_analysis.md`

<!-- embedded-resource: {"path":"references/dependency_analysis.md","encoding":"utf-8","bytes":10165,"sha256":"4bf745e94ff70da89f8c3d67c3de625d2d06b24812012fe446fa9d9c2422cd96"} -->
````markdown
# DepMap dependency analysis contracts

## Release and score provenance

Pin the release, filenames, checksums, README, and cohort/filter rules. A portal
view can use a newer release or a different condition than a saved matrix.
Use the release citation from the dataset entry, alongside the method paper.
Do not transfer the license of this skill to downloaded data.

The [public metadata route](https://depmap.org/portal/api/no-captcha/download/files)
returns one complete CSV, not JSON or a paginated dataset API. As of 2026-09-30 it
contained 1,436 rows. The `url` column was populated for some older resources but
empty for all 26Q1 and 25Q3 release entries. A blank URL does not mean the dataset
is absent: use [portal downloads](https://depmap.org/portal/data_page/) to obtain
protected release files. The original catalogue route may return HTML with HTTP
200; never save that response as a successful matrix download.

The [July 2026 access announcement](https://forum.depmap.org/t/provide-an-open-endpoint-for-latest-version-retrieval/4652)
described bearer-token access as future work. Do not invent authentication headers
or attempt to bypass verification. A direct signed URL obtained through authorized
portal access can expire; retrieve a fresh one when needed.

Chronos normalization sets global control reference levels near 0 (nonessential)
and −1 (common-essential). It is not a universal per-cell cutoff. Prefer the
release-matched `AchillesCommonEssentialControls.csv` and
`AchillesNonessentialControls.csv` over ad hoc lists of ribosomal or unexpressed
genes. Unexpressed genes and safe-harbor loci are not interchangeable controls.
Do not apply universal rules such as “skewness < −1 and AUC > 0.85” to screen QC;
use the release's reported metrics, flags, and eligibility definition.

There is a documentation ambiguity worth resolving for any binary hit call:
[DepMap staff describes CRISPRGeneDependency as dependency probability](https://forum.depmap.org/t/meaning-of-efficacy-column-in-crisprinferredguideefficacy-csv-a-few-other-questions/3473),
while the [Chronos README](https://github.com/broadinstitute/chronos) describes
publishing `fdr_from_probabilities` under that filename. These have opposite
cutoff directions. The current protected release README/data were not fetched
for this review. Inspect that release's definition and controls before thresholding;
do not infer probability versus FDR from values lying in [0, 1]. The local helpers
analyze gene effect and do not choose a dependency-statistic cutoff.

## Correct unit of observation

A model is not a screen or sequencing library. Model metadata include
`ModelID`, `CellLineName`, `OncotreeLineage`, and `OncotreePrimaryDisease`.
Patient-related models, replicate screens, and multiple growth conditions can
violate independence assumptions. Record which unit is being compared.

Current omics files may have multiple `SequencingID` rows per model. After
choosing an assay, select the appropriate default flag and check uniqueness:

```python
import pandas as pd
from scripts.depmap_data import default_model_rows

# Illustrative until the selected release's headers and values are inspected.
raw = pd.read_csv("OmicsExpressionTPMLogp1HumanProteinCodingGenes.csv")
print(raw.columns[:10].tolist())
expression_by_model = default_model_rows(raw, flag="IsDefaultEntryForModel")
# Select gene columns using Gene.csv / the release schema before calculations;
# SequencingID, ModelConditionID and default flags are not expression measurements.
```

For a condition-specific analysis, select `IsDefaultEntryForMC` and use
`ModelConditionID` as the observation key instead; the model-level helper is
intentionally inappropriate. A unique default per model does not make different
assays interchangeable. See [current mapping guidance](https://github.com/broadinstitute/depmap-portal/blob/master/frontend/packages/portal-frontend/src/dataPage/components/MapSection.tsx)
and [why multiple sequences exist](https://forum.depmap.org/t/multiple-omics-expression-profiles/4585).

Use explicit mappings from `ScreenSequenceMap.csv`, `CRISPRScreenMap.csv`,
`ModelCondition.csv`, and `OmicsProfiles.csv`. Never recover ModelID by casually
splitting every identifier: naming conventions vary between files. In 26Q1,
`CRISPRInferredModelEfficacy.csv` is a documented exception whose misleading
`ModelID` column actually contains composite replicate-sequence identifiers.
[Staff provides its parsing contract](https://forum.depmap.org/t/how-should-crisprinferredmodelefficacy-csv-identifiers-be-mapped-in-depmap-public-26q1/4653);
consult that explanation if using this QC output. It is not the effect matrix.

## Mutation and copy-number contrasts

A `1` in the damaging mutation matrix identifies that annotation class, not
confirmed biallelic gene loss. A `0` is not necessarily “wild type” for every
possible alteration: hotspots, fusions, copy-number changes, regulatory changes,
and assay coverage need separate consideration. Missing/untested calls remain
missing. The helper deliberately excludes them from both comparison groups.

For synthetic-lethality hypotheses, define loss of function using the scientific
question and supporting annotation (allele, zygosity/LOH, transcript consequence,
expression, copy number). Predefine which models are eligible. Stratification or
covariate adjustment is required where mutation status tracks lineage, library,
culture conditions, or related patients. Report the unfiltered tested family as
well as the selected candidates; an empty eligible family is a valid result.

The 25Q2 pipeline separated WGS and WES copy-number outputs because the new WGS
method is not compatible with the WES method. In 26Q1,
`OmicsCNGeneWGS.csv` gives **linear copy number relative to model ploidy**: about 1
can represent an unaltered locus in either a diploid or tetraploid model. It is
not absolute two-copy dosage. Inspect transforms for portal log products before
inverting them, and do not label a universal ratio cutoff as homozygous loss.
Sources: [25Q2 changes](https://forum.depmap.org/t/announcing-the-25q2-release/4257),
[26Q1 normalization clarification](https://forum.depmap.org/t/26q1-omicscngenewgs-csv-normalization/4656).

## Co-essentiality

Use pairwise nonmissing measurements and report `n` for every correlation. The
bundled helper rejects duplicate observation IDs, skips constant vectors, and
applies BH correction across all eligible correlations to the chosen target.
This corrects the stated family only; scanning many target genes requires a
broader prespecified family. Different pairs may use different model sets, so
check rankings on a common cohort and across lineage/library strata.

The example minimum of 500 models is a conservative configurable analysis choice,
not a claim that every portal dataset has that coverage or that the portal's
current implementation uses that threshold. [DepMap staff](https://forum.depmap.org/t/crispr-co-depency-top-hits-obscured-by-newly-added-screens/4503)
has documented sparse single-library genes producing misleading top correlations.
A small p-value cannot remove shared lineage or technical confounding.

## PRISM response versus annotation

For the **original** [PRISM Repurposing resource](https://depmap.org/repurposing/):

| Input | Role and keys |
|---|---|
| `primary-screen-replicate-collapsed-logfold-change.csv` | Numeric log2 response; row IDs match `row_name`, columns match `column_name` |
| `primary-screen-cell-line-info.csv` | `row_name` to `depmap_id`; includes STR identity/QC annotations |
| `primary-screen-replicate-collapsed-treatment-info.csv` | `column_name` to `broad_id`, compound name, dose in µM, and `screen_id` |
| `secondary-screen-dose-response-curve-parameters.csv` | Long table keyed by compound/model/screen, with `auc`, `ic50`, `ec50`, `convergence`, and `r2` |

Matrix columns identify experimental conditions, not simply compound names.
Do not split a guessed `broad_id::name::dose` format; join treatment metadata.
Check axis overlap and mapping uniqueness before merging. Handle replicate or
screen duplicates with an explicit policy and retain dose. Use STR-QC annotations
and the corrected model identity where supplied.

A minimal axis check (illustrative with your downloaded original-primary files):

```python
import pandas as pd

response = pd.read_csv("primary-screen-replicate-collapsed-logfold-change.csv", index_col=0)
cells = pd.read_csv("primary-screen-cell-line-info.csv").set_index("row_name")
treatments = pd.read_csv("primary-screen-replicate-collapsed-treatment-info.csv").set_index("column_name")
if not cells.index.is_unique or not treatments.index.is_unique:
    raise ValueError("Duplicate PRISM metadata identifiers")
if not response.index.is_unique or not response.columns.is_unique:
    raise ValueError("Duplicate PRISM matrix identifiers")
if len(response.index.difference(cells.index)) or len(response.columns.difference(treatments.index)):
    raise ValueError("PRISM axes do not match the selected metadata files")
# Keep response numeric; join cells/treatments only after selecting the question.
```

Lower primary log2 fold change means greater growth suppression relative to
controls. For secondary AUC, examine curve-fit convergence, coverage of the
concentration range, and fit quality; compare like endpoints and doses. IC50 can
be unidentifiable or beyond the assayed range. Avoid treating nonconverged/missing
fits as resistance. A compound's annotated target does not prove that target
mediates the response.

The original secondary screen tested 1,448 compounds in an eight-dose series;
the previous “~8,000 compounds” claim was incorrect. Later PRISM releases have
different sample sizes and structures. The original landing page and secondary
README disagree on cell-line counts, so derive counts after documented QC from
the chosen files rather than copying a global count. Consult the
[primary README](https://ndownloader.figshare.com/files/20237700) and
[secondary README](https://ndownloader.figshare.com/files/20238123) for their
specific processing and technical-redo rules.

````

<a id="resource-e8239fd39261c80a"></a>

### `scripts/depmap_data.py`

<!-- embedded-resource: {"path":"scripts/depmap_data.py","encoding":"utf-8","bytes":9237,"sha256":"28604159f7c87d7e5a5002a0512af100a440d73f0fa5f2ba6794ccafce66ebfb"} -->
````python
"""Validated release discovery and local DepMap analysis helpers.

The catalogue is metadata; recent rows may deliberately omit download URLs.
Analysis functions expect independent, model-level observations selected by the caller.
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from scipy import stats

CATALOGUE_URL = "https://depmap.org/portal/api/no-captcha/download/files"


def fetch_catalogue() -> pd.DataFrame:
    """Fetch the complete public CSV catalogue; reject HTML verification pages."""
    with urlopen(CATALOGUE_URL, timeout=60) as response:
        content_type = response.headers.get("Content-Type", "").lower()
        text = response.read().decode("utf-8-sig")
    if "html" in content_type or text.lstrip().startswith("<"):
        raise ValueError("Received HTML, not DepMap catalogue CSV; use the portal downloads page")
    frame = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
    required = {"release", "release_date", "filename", "md5_hash"}
    if not required.issubset(frame.columns) or frame.empty:
        raise ValueError("Unrecognized or empty DepMap catalogue")
    return frame


def select_file(catalogue: pd.DataFrame, release: str, filename: str) -> pd.Series:
    """Require exactly one filename within an explicitly pinned release."""
    rows = catalogue.loc[catalogue["release"].eq(release) & catalogue["filename"].eq(filename)]
    if len(rows) != 1:
        raise ValueError(f"Expected one catalogue row for {release!r}/{filename!r}; found {len(rows)}")
    return rows.iloc[0]


def verify_md5(path: str | Path, expected: str) -> str:
    """Verify published file identity; MD5 is an integrity check, not authentication."""
    if not re.fullmatch(r"[0-9a-fA-F]{32}", expected):
        raise ValueError("A valid published MD5 is required")
    digest = hashlib.md5(usedforsecurity=False)
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    if actual != expected.lower():
        raise ValueError(f"MD5 mismatch for {Path(path).name}")
    return actual


def _unique_index(frame: pd.DataFrame | pd.Series) -> None:
    if not frame.index.is_unique or frame.index.isna().any():
        raise ValueError("Observation IDs must be unique and nonmissing")


def _numeric(frame: pd.DataFrame) -> pd.DataFrame:
    _unique_index(frame)
    if frame.empty:
        raise ValueError("Expected a nonempty measurement matrix")
    if not frame.columns.is_unique:
        raise ValueError("Feature identifiers must be unique")
    numeric = frame.apply(pd.to_numeric, errors="raise")
    if np.isinf(numeric.to_numpy(dtype=float)).any():
        raise ValueError("Infinite measurements are invalid; retain missing values as NaN")
    return numeric


def load_gene_effect(path: str | Path) -> pd.DataFrame:
    """Read model-level CRISPRGeneEffect, preserving Symbol (EntrezID) labels."""
    with open(path, encoding="utf-8-sig", newline="") as stream:
        header = next(csv.reader(stream))
    # Check before pandas can silently mangle duplicate CSV column names.
    if len(header) != len(set(header)):
        raise ValueError("Duplicate CSV header")
    frame = pd.read_csv(path, index_col=0)
    if not frame.index.astype(str).str.fullmatch(r"ACH-\d+").all():
        raise ValueError("Expected model IDs (ACH-...); map screen/condition IDs explicitly")
    if not all(re.fullmatch(r".+ \(\d+\)", str(c)) for c in frame.columns):
        raise ValueError("Expected complete Symbol (EntrezID) gene labels")
    frame.index.name = "ModelID"
    return _numeric(frame)


def load_models(path: str | Path) -> pd.DataFrame:
    """Read current Model.csv; legacy sample_info needs a deliberate conversion."""
    frame = pd.read_csv(path, dtype={"ModelID": str})
    required = {"ModelID", "CellLineName", "OncotreeLineage", "OncotreePrimaryDisease"}
    if not required.issubset(frame.columns):
        raise ValueError(f"Model.csv must contain {sorted(required)}")
    frame = frame.set_index("ModelID")
    _unique_index(frame)
    return frame


def default_model_rows(frame: pd.DataFrame, flag: str = "IsDefaultEntryForModel") -> pd.DataFrame:
    """Select current omics default rows; refuse ambiguous per-model duplication.

    Pass the actual flag column for the pinned release. A 'Yes' flag does not
    decide which assay/datatype to analyze: subset the datatype first.
    """
    values = frame[flag].astype("string").str.strip().str.lower()
    if not values.dropna().isin(["yes", "no", "true", "false", "1", "0"]).all():
        raise ValueError("Unrecognized default-entry flag values")
    selected = frame.loc[values.isin(["yes", "true", "1"])].copy()
    if selected.empty:
        raise ValueError("No default entries found")
    selected = selected.set_index("ModelID")
    _unique_index(selected)
    return selected


def gene_column(frame: pd.DataFrame, identifier: str) -> str:
    """Resolve exact label, symbol, or Entrez ID without collapsing collisions."""
    if not frame.columns.is_unique:
        raise ValueError("Duplicate gene identifiers")
    if identifier in frame.columns:
        return identifier
    matches = []
    for column in frame.columns:
        match = re.fullmatch(r"(.+) \((\d+)\)", str(column))
        if match and identifier in match.groups():
            matches.append(column)
    if len(matches) != 1:
        raise ValueError(f"Gene {identifier!r} resolves to {len(matches)} columns; use an exact label")
    return matches[0]


def gene_profile(effects: pd.DataFrame, models: pd.DataFrame, gene: str) -> pd.DataFrame:
    """Return all observed effects plus a checked one-to-one Model.csv join."""
    _unique_index(effects)
    _unique_index(models)
    missing = effects.index.difference(models.index)
    if len(missing):
        raise ValueError(f"{len(missing)} effect rows lack Model.csv metadata")
    scores = effects[gene_column(effects, gene)].dropna().rename("gene_effect")
    return scores.to_frame().join(models, validate="one_to_one").sort_values("gene_effect")


def biomarker_scan(effects: pd.DataFrame, status: pd.Series, min_n: int = 5) -> pd.DataFrame:
    """Exploratory one-sided mutant-vs-assayed-negative Mann-Whitney tests.

    1 = prespecified biomarker present, 0 = assayed negative, NaN = unknown.
    BH is applied to every eligible gene before any result filtering. This does
    not adjust for lineage, batch, ploidy, or related models.
    """
    if min_n < 2:
        raise ValueError("min_n must be at least 2")
    effects = _numeric(effects)
    _unique_index(status)
    status = pd.to_numeric(status, errors="raise")
    if not status.dropna().isin([0, 1]).all():
        raise ValueError("Biomarker must be 0, 1, or missing")
    common = effects.index.intersection(status.dropna().index)
    statuses = status.loc[common]
    result = []
    for gene in effects.columns:
        observed = effects.loc[common, gene].dropna()
        mutated = observed.loc[statuses.reindex(observed.index).eq(1)]
        negative = observed.loc[statuses.reindex(observed.index).eq(0)]
        if min(len(mutated), len(negative)) < min_n:
            continue
        pvalue = stats.mannwhitneyu(mutated, negative, alternative="less", method="auto").pvalue
        result.append({"gene": gene, "n_mutated": len(mutated), "n_assayed_negative": len(negative),
                       "mean_mutated": mutated.mean(), "mean_assayed_negative": negative.mean(),
                       "effect_size": negative.mean() - mutated.mean(), "pval": pvalue})
    columns = ["gene", "n_mutated", "n_assayed_negative", "mean_mutated", "mean_assayed_negative", "effect_size", "pval", "qval"]
    output = pd.DataFrame(result, columns=columns)
    if not output.empty:
        output["qval"] = stats.false_discovery_control(output["pval"].to_numpy(), method="bh")
        output = output.sort_values(["qval", "effect_size"], ascending=[True, False])
    return output


def coessentiality(effects: pd.DataFrame, gene: str, min_n: int = 500) -> pd.DataFrame:
    """Exploratory Pearson associations with pairwise n and BH-adjusted p-values."""
    if min_n < 3:
        raise ValueError("min_n must be at least 3")
    effects = _numeric(effects)
    target = gene_column(effects, gene)
    result = []
    for column in effects.columns:
        if column == target:
            continue
        pair = effects[[target, column]].dropna()
        if len(pair) < min_n or pair.nunique().min() < 2:
            continue
        correlation = stats.pearsonr(pair[target], pair[column])
        if np.isfinite(correlation.statistic) and np.isfinite(correlation.pvalue):
            result.append({"gene": column, "n": len(pair), "r": correlation.statistic, "pval": correlation.pvalue})
    output = pd.DataFrame(result, columns=["gene", "n", "r", "pval", "qval"])
    if not output.empty:
        output["qval"] = stats.false_discovery_control(output["pval"].to_numpy(), method="bh")
        output = output.sort_values("r", ascending=False)
    return output

````
