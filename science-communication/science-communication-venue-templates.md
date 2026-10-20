---
name: science-communication-venue-templates
description: "Prepares journal manuscripts, conference papers, research posters, and grant documents using venue-specific formatting guidance and bundled LaTeX scaffolds. Supports selecting an official template, checking current page or anonymity rules, adapting academic writing to a venue, or inspecting a submission PDF."
relations: "science-communication-peer-review, science-communication-scientific-writing"
metadata:
  category: "science-communication"
  display-name: "Venue Templates"
  source-file: "science-communication/science-communication-venue-templates.md"
  updated: "2026-10-20"
  color: "#0F766E"
  vibe: "Prepares journal manuscripts, conference papers, research posters, and grant documents using venue-specific formatting guidance and bundled LaTeX scaffolds."
---

# Venue Templates

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize science-communication-venue-templates --output /tmp/science-communication-venue-templates-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Prepare publication and funding documents without treating stale formatting details as authoritative. This skill combines:

- a verification-first workflow for current venue rules;
- bundled LaTeX scaffolds for a small, explicit set of document types;
- writing-style and reviewer-expectation guides; and
- local helpers for discovering, copying, and inspecting templates.

## Mandatory Currency Rule

Venue requirements are time-sensitive. Before giving exact page limits, deadlines, style-file names, anonymity rules, or required sections:

1. Identify the exact venue, year or funding cycle, track, and article or proposal type.
2. Open the official author instructions, call, solicitation, notice of funding opportunity (NOFO), or policy guide.
3. Record the source URL and the date checked.
4. Distinguish initial submission, revision/rebuttal, and camera-ready rules.
5. Treat bundled files as scaffolds unless this skill explicitly says they are a copy of an official template.

Never infer a current style-file name by changing the year in an old filename. Never present a generic scaffold as an official venue template.

## When to Use

Use this skill for:

- locating official journal or conference author instructions;
- checking page limits, required sections, anonymity, supplemental-material rules, or citation style;
- choosing and adapting a bundled LaTeX scaffold;
- preparing NSF, NIH, DOE, DARPA, or foundation proposal documents;
- designing a research poster after checking event-specific dimensions;
- adapting prose to a venue's audience and reviewer expectations; or
- inspecting a PDF's page count and embedded fonts.

## Verification-First Workflow

### 1. Resolve the exact target

Ask for or derive:

- venue or funding agency;
- year/cycle and track;
- document type, such as research article, short paper, main track, R01, or R21;
- submission stage; and
- authoring format, such as LaTeX or Word.

Do not combine rules from similarly named venues or tracks.

### 2. Consult the right reference

| Need | Reference |
|---|---|
| Journal submission and official publisher resources | `references/journals_formatting.md` |
| Conference rules and 2026 verified snapshots | `references/conferences_formatting.md` |
| Poster sizes, layout, and accessibility | `references/posters_guidelines.md` |
| NSF, NIH, DOE, DARPA, and foundation proposals | `references/grants_requirements.md` |
| Cross-venue writing comparison | `references/venue_writing_styles.md` |
| Nature and Science writing | `references/nature_science_style.md` |
| Cell Press writing | `references/cell_press_style.md` |
| Medical journal writing | `references/medical_journal_styles.md` |
| ML and computer-vision conference writing | `references/ml_conference_style.md` |
| ACL, EMNLP, CHI, and other CS writing | `references/cs_conference_style.md` |
| Review criteria and rebuttals | `references/reviewer_expectations.md` |

Reference files summarize rules but do not override the current official source.

### 3. Capture a compliance note

Before editing, write a short note in the working document or task log:

```text
Target: ICML 2026 main track, initial submission
Official source: https://icml.cc/Conferences/2026/AuthorInstructions
Checked: 2026-10-01
Main-text limit: 8 pages
References/appendices: additional pages allowed in the same PDF
Anonymity: required
Official template: ICML 2026 style package linked by the author instructions
```

This makes later validation reproducible.

### 4. Start from the official template

For annual conferences and publisher-managed workflows:

1. Download the template from the official source.
2. Keep its class/style files unchanged.
3. Add content without overriding margins, font sizes, spacing, or headers.
4. Use a bundled scaffold only for drafting or when the official source explicitly permits it.

For grants, many components are entered or uploaded separately. Do not submit a combined bundled `.tex` file as if it were an agency-issued form.

### 5. Validate manually and mechanically

Verify at least:

- main-text and total-file page rules;
- font, margin, line-spacing, and paper-size rules;
- anonymity and metadata;
- required sections, statements, checklists, and disclosures;
- figure/table placement and accessibility;
- reference and supplemental-material treatment; and
- source-package and PDF requirements.

The helper counts PDF pages and reads Poppler font-embedding flags. It reports
nonembedded fonts as failures, but cannot prove margin, font-size, excluded-section,
or anonymity compliance. A zero exit status means no automated failure was found;
manual and skipped inspections still require attention.

## Bundled Assets

The repository intentionally bundles only the following templates. Other venues listed in references require an official external template.

### Journal and conference scaffolds

| File | Status |
|---|---|
| `assets/journals/nature_article.tex` | Generic Nature-oriented writing scaffold; not an official Nature template |
| `assets/journals/plos_one.tex` | PLOS ONE-oriented scaffold; compare with the current official PLOS LaTeX package |
| `assets/journals/neurips_article.tex` | NeurIPS 2026 wrapper; requires the official `neurips_2026.sty` |
| `assets/journals/elsarticle-template-num.tex` | Elsevier `elsarticle` numeric example |
| `assets/journals/elsarticle-template-num-names.tex` | Elsevier `elsarticle` numbered/name example |
| `assets/journals/elsarticle-template-harv.tex` | Elsevier `elsarticle` author-year example |

The matching Elsevier `.bst` files are in `assets/journals/`.

### Grant scaffolds

| File | Status |
|---|---|
| `assets/grants/nsf_proposal_template.tex` | Planning scaffold for common NSF narrative components; upload components separately |
| `assets/grants/nih_specific_aims.tex` | Writing scaffold for a one-page NIH Specific Aims attachment |

Use SciENcv and agency-provided common forms where required. Do not recreate biosketch or current-support forms in LaTeX. NSF DMSPs now use the Research.gov tool under Supplement 2; the bundled narrative is only a planning aid.

### Poster scaffold

| File | Status |
|---|---|
| `assets/posters/beamerposter_academic.tex` | Venue-agnostic beamerposter scaffold; set dimensions from the event's current presenter instructions |

## Common Workflows

### Annual conference paper

1. Open `references/conferences_formatting.md`.
2. Follow the official link for the exact year and track.
3. Download the official author kit.
4. Draft in the official template.
5. Keep identifying information out of every submitted file when review is blind. Inspect supplementary archives and linked code/data in addition to the PDF: author names, notebook outputs, local paths, repository ownership, and revision history can disclose identity. Follow the venue's exact link and freeze rules; for example, ICML 2026 requires an anonymous code-repository branch that is not modified after the submission deadline.
6. Check the paper checklist, supplement, rebuttal, and camera-ready rules separately.

For NeurIPS 2026, the bundled wrapper can be copied after downloading the official style file:

```bash
python scripts/customize_template.py \
  --template neurips_article.tex \
  --output my_neurips_2026_paper.tex
```

### Journal manuscript

1. Resolve the exact journal and article type.
2. Determine whether initial submission is format-flexible.
3. Use the journal's official template or submission format when required.
4. Apply the appropriate writing-style reference.
5. Recheck final-production instructions only after acceptance or revision.

Do not apply a publisher-wide template when the journal provides its own Guide for Authors.

### Grant proposal

1. Read the solicitation or NOFO before general agency guidance.
2. Confirm the effective policy guide and form set.
3. Map every required component to its page limit and upload field.
4. Use agency systems and common forms for biosketches and support disclosures.
5. Use bundled `.tex` files only as drafting aids.
6. Have the institution's sponsored-research office review the final package.

### Research poster

1. Read the event's presenter instructions.
2. Confirm physical dimensions, orientation, file format, and upload deadline.
3. Set the poster dimensions in the scaffold.
4. Use readable type, high contrast, color-independent encodings, and a logical reading order.
5. Export and inspect the PDF at final size.

## Helper Scripts

Run scripts from the skill directory. Python helpers use only the standard library.
Network access is needed to obtain current official instructions and author kits; the
helpers themselves make no network requests. See `references/current_sources.md`
for the 2026-10-01 source audit and executed compilation coverage.

### List bundled templates

```bash
python scripts/query_template.py --list-all
python scripts/query_template.py --venue NeurIPS --requirements
python scripts/query_template.py --type grants
```

The query helper reports only assets that exist in this skill and includes source/currency notes.

### Copy and customize a scaffold

```bash
python scripts/customize_template.py \
  --template nature_article.tex \
  --title "Your Paper Title" \
  --authors "First Author, Second Author" \
  --affiliations "Institution Name" \
  --output my_paper.tex
```

Values are literal LaTeX source: escape text such as `&` as `\&` yourself.
The helper replaces recognized placeholders only; it does not restructure PLOS
per-author affiliation mappings or fill the empty fields in official Elsevier samples.
Review every replacement and compile before adding substantial content.

### Inspect a PDF

Use a dated initial-submission preset (grant presets apply only to the named
narrative attachment). Later-stage allowances require an explicit limit and source:

```bash
python scripts/validate_format.py \
  --file paper.pdf \
  --venue icml-2026 \
  --content-pages 8 \
  --check page-count,fonts
```

Or provide an explicit limit and source:

```bash
python scripts/validate_format.py \
  --file proposal.pdf \
  --max-pages 15 \
  --content-pages 15 \
  --source-url "https://www.nsf.gov/policies/pappg" \
  --check page-count,fonts \
  --report validation.txt
```

`--content-pages` must be counted according to the official rule. The script does not infer where references or appendices begin. Do not combine `--venue` and `--max-pages`; use an explicit limit for a different year, track, stage, or solicitation.

## Final Compliance Checklist

- [ ] Exact venue, year/cycle, track, article type, and stage identified
- [ ] Official source URL recorded with date checked
- [ ] Official template or form used where required
- [ ] Page-limit scope understood, including excluded sections
- [ ] Required statements, checklists, and disclosures present
- [ ] Blind-review files and PDF metadata checked for identity leaks
- [ ] Figures and tables are legible and accessible
- [ ] References, appendices, and supplements follow current rules
- [ ] PDF and source package compile cleanly
- [ ] Submission portal preview reviewed before final submission

## Maintenance

This skill was reviewed on 2026-10-01. Annual conference snapshots are labeled with their year and are not automatically the next open submission cycle. The source ledger records inaccessible current rules instead of retaining unverified numerical limits. When updating:

1. replace year-specific claims only after checking official sources;
2. avoid adding links to assets that are not bundled;
3. keep generic guidance separate from official requirements;
4. update helper presets and examples together; and
5. increment `metadata.version`.


## Runtime notes

### Environment and dependencies

Requires Python 3.11+ for helper scripts; LaTeX and Poppler command-line tools are optional for compilation and PDF inspection. Needs network access to verify current venue instructions.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`assets/examples/cell_summary_example.md`](#resource-7ec00ef2f135a1e5)
- [`assets/examples/medical_structured_abstract.md`](#resource-3f6414da07ab92fb)
- [`assets/examples/nature_abstract_examples.md`](#resource-49ec211c3593a57e)
- [`assets/examples/neurips_introduction_example.md`](#resource-9b0317a9f2f5b763)
- [`assets/grants/nih_specific_aims.tex`](#resource-c7b25bb24e09a70c)
- [`assets/grants/nsf_proposal_template.tex`](#resource-c6d6a1fee187b79a)
- [`assets/journals/elsarticle-harv.bst`](#resource-561521819d3df4b9)
- [`assets/journals/elsarticle-num-names.bst`](#resource-bb676e382a5b2e57)
- [`assets/journals/elsarticle-num.bst`](#resource-46a018ac24f8257d)
- [`assets/journals/elsarticle-template-harv.tex`](#resource-449ee1e70e30bd1e)
- [`assets/journals/elsarticle-template-num-names.tex`](#resource-791c6c9aed09c80a)
- [`assets/journals/elsarticle-template-num.tex`](#resource-7084bbf229d94941)
- [`assets/journals/nature_article.tex`](#resource-3f1e06b92e2b5869)
- [`assets/journals/neurips_article.tex`](#resource-f49ac7514ef563b1)
- [`assets/journals/plos_one.tex`](#resource-fc851984fce5bd7d)
- [`assets/posters/beamerposter_academic.tex`](#resource-2a7dd4b2e05e848e)
- [`references/cell_press_style.md`](#resource-8d2381017a3b36b1)
- [`references/conferences_formatting.md`](#resource-754a078c82c32a9e)
- [`references/cs_conference_style.md`](#resource-a299115f188089f0)
- [`references/current_sources.md`](#resource-a4fc36aad9c4fe72)
- [`references/grants_requirements.md`](#resource-3eac316a89158070)
- [`references/journals_formatting.md`](#resource-c1b791ca75859e14)
- [`references/medical_journal_styles.md`](#resource-4fb547631933e6e3)
- [`references/ml_conference_style.md`](#resource-e99e85a0e15427e5)
- [`references/nature_science_style.md`](#resource-933eb21b8bfe22a0)
- [`references/posters_guidelines.md`](#resource-000317ff605f2dd2)
- [`references/reviewer_expectations.md`](#resource-93c4dddf707d9049)
- [`references/venue_writing_styles.md`](#resource-1612c59dd217f17c)
- [`scripts/customize_template.py`](#resource-afde410a53998e99)
- [`scripts/query_template.py`](#resource-f3c27177a2220eb5)
- [`scripts/validate_format.py`](#resource-313565c57e064b83)

<a id="resource-7ec00ef2f135a1e5"></a>

### `assets/examples/cell_summary_example.md`

<!-- embedded-resource: {"path":"assets/examples/cell_summary_example.md","encoding":"utf-8","bytes":2366,"sha256":"ec939d99d836d3f4cfd23a74c17fee238d712a42b2de4c613668de492f158b6a"} -->
````markdown
# Cell Summary, Highlights, and eTOC Drafting Example

**Reviewed: 2026-10-01.** Illustrative, unexecuted prose with placeholders; no
experimental result or named researcher's finding is asserted.

Current Cell sources:
- https://www.cell.com/cell/information-for-authors/revise-manuscript
- https://www.cell.com/cell/information-for-authors/final-submission

## Summary

Cell permits one paragraph of at most 150 words, without citations. Replace every
bracketed item with a supported statement and count the completed draft.

```text
[Process] contributes to [biological function], but [specific gap] remains
unresolved. Here, we examine [question] in [actual model system]. Using
[approach and controls], we find [principal result]. [Independent evidence]
supports [bounded mechanistic interpretation]. [Contrasting condition or
limitation] defines where the effect was not established. These findings
clarify [specific biological insight] and motivate [next research question].
```

## Highlights

Use up to four, each no more than 85 characters including spaces. Count the
actual finding text after replacement; do not count a typographic bullet as a
word in an abstract.

```text
[Component] changes [measured outcome] in [tested system]
[Control or perturbation] distinguishes [tested mechanisms]
[Condition] limits the observed effect
[Resource] enables [validated reuse]
```

## eTOC / In Brief

These are two names for the same short component in the current Cell guide:
at most 50 words, two sentences, written in third person.

```text
[Authors] investigate [question] and identify [supported finding] in [system].
The results clarify [mechanism or relationship] while leaving [scope limit]
for future study.
```

## Graphical abstract

Depict the tested system, intervention or comparison, observations, and supported
interpretation. Mark hypotheses distinctly from established links. Avoid a
cartoon of a cured patient or rejuvenated animal unless those outcomes were
actually demonstrated. Use the current target-journal final-file dimensions.

## Final checks

- Counts are computed from completed text, not these placeholders.
- Every number, reagent name, and mechanistic link agrees with the study.
- Highlights state different findings without exceeding the evidence.
- The Summary and eTOC do not imply human efficacy from preclinical evidence.

````

<a id="resource-3f6414da07ab92fb"></a>

### `assets/examples/medical_structured_abstract.md`

<!-- embedded-resource: {"path":"assets/examples/medical_structured_abstract.md","encoding":"utf-8","bytes":3482,"sha256":"ace206511ac555421ad43a8adfada7b4fc49546903c3822bc6b89e5f31455697"} -->
````markdown
# Medical Structured Abstract Drafting Examples

**Reviewed: 2026-10-01.** Illustrative and unexecuted. These templates contain no
invented clinical trial results, treatment recommendations, or fabricated
funding/registration records. Fill them only from a verified study report.

Resolve the article type and current limit using `medical_journal_styles.md`
under `references/`. Do not use one journal's headings for another by default.

## Four-part research pattern

```text
BACKGROUND
[Clinical question and evidence gap, without overstating current knowledge.]

METHODS
[Design, setting, eligibility, actual sample size, intervention/exposure,
comparator, prespecified primary outcome, follow-up, and analysis population.]

RESULTS
[Numbers enrolled and analyzed; primary-outcome counts/denominators by group;
effect estimate with uncertainty and time horizon; relevant harms; missing data.]

CONCLUSIONS
[Conclusion at the scope supported by the design and interval estimates.]
```

NEJM-style research often uses these headings, but its current article-type page
controls. For The Lancet's research pattern, use Findings and Interpretation in
place of Results and Conclusions and include Funding as required. The funding
statement and trial registry must be real records, not template defaults.

## JAMA original-data pattern

```text
IMPORTANCE
[Why the question matters.]
OBJECTIVE
[Specific objective and prespecified hypothesis, if applicable.]
DESIGN, SETTING, AND PARTICIPANTS
[Design, dates, setting, selection, numbers, and follow-up.]
INTERVENTIONS or EXPOSURES
[Only the heading applicable to the actual design.]
MAIN OUTCOMES AND MEASURES
[Prespecified outcome definitions and assessment times.]
RESULTS
[Actual participant characteristics, estimates, uncertainty, and relevant harms.]
CONCLUSIONS AND RELEVANCE
[Supported interpretation and applicability.]
TRIAL REGISTRATION (when applicable)
[Registry and actual identifier.]
```

JAMA's current original-data abstract maximum is 350 words. Its restrictions on
AI assistance differ by article type; this research template is not a workaround
for its Opinion, Letter, or Online Comment policy.

## The BMJ research pattern

```text
OBJECTIVES
[Question.]
DESIGN
[Study design.]
SETTING
[Care setting, location, and period.]
PARTICIPANTS
[Eligibility, selection, and numbers entering/completing the study.]
INTERVENTIONS (if applicable)
[What was delivered, when, and for how long.]
MAIN OUTCOME MEASURES
[Prespecified outcomes and assessment times.]
RESULTS
[Group denominators, estimates, uncertainty, and harms where applicable.]
CONCLUSIONS
[Interpretation that does not go beyond the data.]
TRIAL REGISTRATION (if applicable)
[Actual registry record.]
```

The BMJ ordinarily requests 250–300 words, allowing up to 400 when needed for a
CONSORT/PRISMA abstract. “What is already known” and “What this study adds” are
separate summary boxes, not extra abstract headings.

## Numerical consistency checks

Compare every count, denominator, percentage, effect direction, unit, time point,
and confidence level with the underlying analysis. Do not infer equivalence or
safety from a non-significant result. Do not compute NNT from a hazard ratio.
Trial-flow exclusions and missing outcomes must match the analysis strategy.

Sources:
- https://jamanetwork.com/journals/jama/pages/instructions-for-authors
- https://www.bmj.com/about-bmj/resources-authors/article-types
- https://www.consort-spirit.org/

````

<a id="resource-49ec211c3593a57e"></a>

### `assets/examples/nature_abstract_examples.md`

<!-- embedded-resource: {"path":"assets/examples/nature_abstract_examples.md","encoding":"utf-8","bytes":3167,"sha256":"a612f01502410614472a34adcbcede740fa954a1c0c8cb1921fc423d2b7eec62"} -->
````markdown
# Nature / Science Summary Drafting Examples

**Reviewed: 2026-10-01.** These are illustrative, unexecuted writing scaffolds.
Bracketed content must be replaced by findings from the author's actual study.
They are not quotations, published abstracts, or evidence for a scientific claim.

Nature Articles use a referenced summary paragraph, ideally no more than 200
words, with few nonessential numbers or abbreviations. Science and other journals
have different article-type rules; verify them before adapting the text.

Source: https://www.nature.com/nature/for-authors/formatting-guide

## Example 1: Biological mechanism

```text
[Biological process] is important for [specific function], but the role of
[component] remains unresolved [verified background citation]. Here we show
that [actual principal finding] in [tested system]. We combined [approach]
with [appropriate independent evidence] to distinguish [tested explanations].
The results support [bounded interpretation], while [alternative or limitation]
remains unresolved. These findings clarify [specific advance] and motivate
[proposed next test, clearly distinguished from an established application].
```

Use an accessible question and enough model-system context to avoid implying a
human or whole-organism result from a cell assay. Do not add named genes, disease
benefits, or percentages merely to make the summary sound concrete.

## Example 2: Materials research

```text
[Material property] limits [application or scientific question]. Existing
measurements leave uncertainty about [specific mechanism] [verified citation].
Here we report [measured property] under [temperature, pressure, composition,
and measurement conditions]. [Independent measurement or control] supports
[interpretation] within [stated uncertainty and scope]. The findings establish
[what the evidence actually establishes], without yet demonstrating [untested
performance, operating regime, or application].
```

Report pressure and temperature accurately. Zero resistance alone does not
establish bulk superconductivity, and gigapascal pressure is not ambient pressure.
Check a real example's correction/retraction status before using it as evidence.

## Example 3: Environmental observation

```text
[Environmental process] affects [system], but its response to [driver] is
uncertain [verified citation]. We measured [quantity] across [actual sites and
period]. [Analysis] identified [estimated relationship and uncertainty], with
[coverage or confounding limitation]. These observations constrain [model or
hypothesis] under [conditions]. Extrapolation to [future scenario] requires
[remaining assumption or validation].
```

Separate measured observations from model projections. Do not invent a multi-year
experiment or an optimistic climate implication to complete the narrative.

## Adapting to another journal

Check required headings, word count, citation policy, and numerical detail at the
target venue. Count the final text; these placeholder examples do not demonstrate
that a completed abstract meets its limit. See `nature_science_style.md` under
`references/` for the source-grounded writing guidance.

````

<a id="resource-9b0317a9f2f5b763"></a>

### `assets/examples/neurips_introduction_example.md`

<!-- embedded-resource: {"path":"assets/examples/neurips_introduction_example.md","encoding":"utf-8","bytes":2649,"sha256":"c1075000483674576c2685a8ac56b872b84207c4507e4f33112318edc918c910"} -->
````markdown
# ML Conference Introduction Drafting Example

**Reviewed: 2026-10-01.** Illustrative, unexecuted writing scaffold. “ExampleKernel”
is fictional; bracketed measurements, proofs, citations, and release links must
be replaced by real evidence. No FlashAttention result or implementation is claimed.

## Problem and gap

```text
[Application] requires processing [input regime] under [resource constraints].
Existing approaches address [part of the problem], but [specific, source-supported
limitation] remains in [setting]. We investigate whether [testable question].
```

State the bottleneck actually measured. Dense attention has quadratic arithmetic
in sequence length for fixed head dimension, but an optimized kernel need not
store an N-by-N matrix. Do not equate matrix size with total arithmetic cost or
assume every modern accelerator is memory-bound for every workload.

## Approach

```text
ExampleKernel uses [specific idea] to address [measured bottleneck]. The method
preserves [tested semantics or proved property] under [explicit assumptions].
It changes [implementation/design choice], with [known tradeoff].
```

Name a complexity result only if it has been proved, with its model of computation,
parameters, and assumptions. Do not recycle an incorrect symbolic IO bound to
make a writing example look rigorous.

## Contributions (optional structure)

```text
Our contributions are:
- [Method or analysis], with its difference from [verified prior work].
- [Theorem or diagnostic] under [assumptions], established in [section].
- [Measured result] against [baseline/version] on [workload], with [uncertainty].
- [Actually available resource] under [access/license conditions].
```

Contribution bullets are a convention, not a universal NeurIPS/ICML rule.
A negative result or explanatory analysis need not promise a benchmark win.

## Evidence checks

- Report absolute metrics and distinguish percentage points from relative percent.
- State workload, batch size, precision, hardware, and software for runtime claims.
- Report mean/dispersion over actual independent runs; do not invent three seeds.
- Keep setup, tuning, and accuracy constraints comparable across baselines.
- State code availability only after verifying the real artifact and review-link policy.

Use the official year's author kit. The 2026 NeurIPS and ICML initial limits are
9 and 8 content pages respectively; they do not prescribe the introduction's
length or authorize moving evidence essential to review into optional appendices.

Sources:
- https://neurips.cc/Conferences/2026/MainTrackHandbook
- https://icml.cc/Conferences/2026/AuthorInstructions

````

<a id="resource-c7b25bb24e09a70c"></a>

### `assets/grants/nih_specific_aims.tex`

<!-- embedded-resource: {"path":"assets/grants/nih_specific_aims.tex","encoding":"utf-8","bytes":2634,"sha256":"e6d95aabd8ba9dd709bfeb45b811b7930b6c3678779fc84c86754e356075dd7f"} -->
````latex
% NIH Specific Aims writing scaffold; not an agency-issued form.
% Reviewed: 2026-10-01. This compact draft compiles to one page with the supplied
% placeholders; actual content must be counted again. The NOFO controls.
% https://grants.nih.gov/grants-process/write-application/how-to-apply-application-guide/page-limits
% https://grants.nih.gov/grants-process/write-application/how-to-apply-application-guide/format-attachments
\documentclass[11pt,letterpaper]{article}
\usepackage[margin=0.5in]{geometry}
\usepackage{helvet}
\renewcommand{\familydefault}{\sfdefault}
\pagestyle{empty}
\setlength{\parindent}{0pt}
\setlength{\parskip}{8pt}

\begin{document}
\begin{center}
\textbf{Your Project Title Here: Concise and Descriptive}
\end{center}

\textbf{Significance and gap.} [Describe the important problem and the specific
unresolved issue using verified evidence. Explain why the proposed work is needed
without inventing disease-burden statistics or promising an established cure.]

\textbf{Objective and premise.} [State the objective of this proposal and the
hypothesis or other guiding premise appropriate to the mechanism. Explain the
rationale and feasibility using actual prior evidence or preliminary work where
applicable. Exploratory mechanisms do not universally require preliminary data.]

\textbf{Aim 1: [State a specific objective].}
[Describe the approach, the evidence it will produce, and how that evidence will
address the objective. State an expected outcome as a prediction, not a completed
result. Identify the principal alternative or decision criterion.]

\textbf{Aim 2: [State a related, testable objective].}
[Describe the approach and expected contribution. Explain how this aim remains
informative if Aim 1 has an unexpected result, where relevant.]

% Add or remove aims to fit the mechanism and scientific scope, not a fixed quota.
% \textbf{Aim 3: [Optional objective].} [Approach and expected contribution.]

\textbf{Expected impact.} [Explain what the completed work would establish, what
would remain unresolved, and how the result enables the next scientific step.]

\end{document}

% Current general NIH attachment requirements:
% - Specific Aims: generally one page, unless the NOFO specifies otherwise.
% - Text at least 11 pt; at most 15 characters per linear inch and six lines per
%   vertical inch. Smaller text in graphics is allowed if legible at 100%.
% - At least 0.5 inch margins; no added header/footer/page number unless requested.
% - Confirm the rendered PDF; a font family/package name does not prove compliance.
% - Do not shrink fonts or spacing to make an overlong draft fit.

````

<a id="resource-c6d6a1fee187b79a"></a>

### `assets/grants/nsf_proposal_template.tex`

<!-- embedded-resource: {"path":"assets/grants/nsf_proposal_template.tex","encoding":"utf-8","bytes":14550,"sha256":"5f24239bc977c04a2e2ebe7d4441809430d4576b423b4745ce53f3a09aa97410"} -->
````latex
% NSF Research Proposal Template
% Planning scaffold for common NSF research-proposal narrative components
% Reviewed: 2026-10-01
% Based on NSF PAPPG 24-1 plus Supplements 1 (26-200) and 2 (26-202).
% Recheck https://www.nsf.gov/policies/pappg and the solicitation.
% This combined file is not an NSF-issued upload package. Submit components
% separately through Research.gov or Grants.gov as instructed.

\documentclass[11pt,letterpaper]{article}

% Required formatting
\usepackage[margin=1in]{geometry}  % 1 inch margins required
% Default Computer Modern at 11pt is permitted by the reviewed PAPPG.
% Times New Roman at 11pt or larger is also permitted.
\usepackage{graphicx}
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{cite}
\usepackage{hyperref}

% Single spacing (NSF allows single spacing)
\usepackage{setspace}
\singlespacing

% Page numbers
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\rhead{\thepage}
\renewcommand{\headrulewidth}{0pt}
\setlength{\headheight}{14pt}

\begin{document}

% ====================
% PROJECT SUMMARY (1 page maximum)
% ====================

\section*{Project Summary}

\subsection*{Overview}
Provide a concise 1-2 paragraph description of the proposed research. This should be understandable to a scientifically literate reader who is not a specialist in your field.

\subsection*{Intellectual Merit}
Describe how the project advances knowledge within its field and across different fields. Address:
\begin{itemize}
    \item How the project advances understanding in the field
    \item Innovative aspects of the research
    \item Qualifications of the research team
    \item Adequacy of resources
\end{itemize}

\subsection*{Broader Impacts}
Describe the potential benefits to society and contributions to desired societal outcomes. Address one or more of the following:
\begin{itemize}
    \item Advancing discovery and understanding while promoting teaching and learning
    \item Broadening participation of underrepresented groups in STEM
    \item Disseminating broadly to enhance scientific and technological understanding
    \item Benefits to society (economic development, health, quality of life, national security, etc.)
    \item Developing the scientific workforce and enhancing research infrastructure
\end{itemize}

\newpage

% ====================
% PROJECT DESCRIPTION (15 pages maximum)
% ====================

\section*{Project Description}

\section{Introduction and Background}
\subsection{Current State of Knowledge}
Provide context for your proposed research. Review relevant literature and establish what is currently known in the field.

\subsection{Knowledge Gap}
Clearly identify the gap in current knowledge or understanding that your project will address. Explain why this gap is significant.

\subsection{Preliminary Work and Feasibility}
Describe any preliminary work that demonstrates the feasibility of your approach. Highlight your team's qualifications and prior accomplishments.

\section{Research Objectives and Hypotheses}
\subsection{Overall Goal}
State the overarching long-term goal of your research program.

\subsection{Specific Objectives}
List 2-4 specific, measurable objectives for this project:
\begin{enumerate}
    \item \textbf{Objective 1:} Clearly stated objective
    \item \textbf{Objective 2:} Second objective
    \item \textbf{Objective 3:} Third objective
\end{enumerate}

\subsection{Hypotheses}
State your testable hypotheses explicitly.

\section{Research Plan}
\subsection{Objective 1: [Title]}
\subsubsection{Rationale}
Explain why this objective is important and how it addresses the knowledge gap.

\subsubsection{Approach and Methods}
Describe in detail how you will accomplish this objective. Include:
\begin{itemize}
    \item Experimental design or computational approach
    \item Methods and procedures
    \item Data collection and analysis
    \item Controls and validation
\end{itemize}

\subsubsection{Expected Outcomes}
Describe what results you expect and how they will advance the field.

\subsubsection{Potential Challenges and Alternatives}
Identify potential obstacles and describe alternative approaches.

\subsection{Objective 2: [Title]}
[Repeat same structure as Objective 1]

\subsection{Objective 3: [Title]}
[Repeat same structure as Objective 1]

\section{Timeline and Milestones}
Provide a detailed timeline showing when each objective will be addressed:

\begin{center}
\begin{tabular}{|l|p{3cm}|p{3cm}|p{3cm}|}
\hline
\textbf{Activity} & \textbf{Year 1} & \textbf{Year 2} & \textbf{Year 3} \\
\hline
Objective 1 activities & Months 1-6: ... & & \\
\hline
Objective 2 activities & Months 7-12: ... & Months 13-18: ... & \\
\hline
Objective 3 activities & & Months 19-24: ... & Months 25-36: ... \\
\hline
Publications & & Submit paper 1 & Submit papers 2-3 \\
\hline
\end{tabular}
\end{center}

\section{Broader Impacts}
\textit{Note: Broader Impacts must be substantive, not perfunctory. Integrate throughout proposal.}

\subsection{Educational Activities}
Describe specific educational activities integrated with the research:
\begin{itemize}
    \item Curriculum development
    \item Training of graduate and undergraduate students
    \item K-12 outreach programs
    \item Public science communication
\end{itemize}

\subsection{Broadening Participation}
Describe concrete efforts to broaden participation of underrepresented groups:
\begin{itemize}
    \item Recruitment strategies
    \item Mentoring programs
    \item Partnerships with minority-serving institutions
    \item Measurable outcomes
\end{itemize}

\subsection{Dissemination and Outreach}
Describe plans for broad dissemination:
\begin{itemize}
    \item Open-access publications
    \item Data and code sharing (repositories, licenses)
    \item Conference presentations and workshops
    \item Public engagement activities
\end{itemize}

\subsection{Societal Benefits}
Explain potential benefits to society:
\begin{itemize}
    \item Economic development
    \item Health and quality of life improvements
    \item Environmental sustainability
    \item National security (if applicable)
\end{itemize}

\subsection{Assessment of Broader Impacts}
Describe how you will measure the success of broader impacts activities. Include specific, measurable outcomes.

\section{Results from Prior NSF Support}
\textit{Required for any current NSF funding, including no-cost extensions, or an award ending in the past five years; apply the exact PAPPG award-selection rules}

\subsection{Award Title and Number}
Award Number: NSF-XXXXX, Amount: \$XXX,XXX, Period: MM/YY - MM/YY

\subsection{Intellectual Merit}
Summarize research accomplishments and findings from prior award.

\subsection{Broader Impacts}
Describe broader impacts activities and outcomes from prior award.

\subsection{Publications}
List publications resulting from the selected prior NSF award with complete bibliographic records here or in References Cited; do not impose a five-publication cap:
\begin{enumerate}
    \item Author, A.A., et al. (Year). Title. \textit{Journal}, vol(issue), pages.
\end{enumerate}

\newpage

% ====================
% REFERENCES CITED (No page limit)
% ====================

\section*{References Cited}

\begin{thebibliography}{99}

\bibitem{ref1}
[Verified author list, year, title, journal, volume, pages, and DOI.]

\bibitem{ref2}
[Verified author list, year, book title, and publisher.]

\bibitem{ref3}
[Verified bibliographic record. These placeholders are not real sources.]

% Add more references as needed

\end{thebibliography}

\newpage

% ====================
% BUDGET JUSTIFICATION
% Note: Budget is submitted separately in NSF's systems
% Follow the current PAPPG and solicitation for content and length.
% ====================

\section*{Budget Justification}

\subsection*{A. Senior Personnel}
\textbf{PI Name (X\% academic year, Y summer months):} Justify percent effort and role in project. For a nine-month appointment, multiply the institutional base salary by the actual summer person-months divided by nine; apply current agency and institutional salary policies.

\textbf{Co-PI Name (X\% academic year):} Justify role and effort.

\subsection*{B. Other Personnel}
\textbf{Postdoctoral Researcher (1.0 FTE, Years 1-3):} Justify need for postdoc, qualifications required, and role in project. Salary: \$XX,XXX/year.

\textbf{Graduate Student (2 students, Years 1-3):} Justify need, training opportunities, and project contributions. Stipend: \$XX,XXX/year per student.

\textbf{Undergraduate Researchers (2 students/year):} Describe research training opportunities. Hourly wage: \$XX/hour.

\subsection*{C. Fringe Benefits}
List fringe benefit rates for each personnel category as determined by institution.

\subsection*{D. Equipment}
Apply the current agency and institutional capitalization/allowability rules.
\textbf{Instrument Name (\$XX,XXX):} Justify need, explain why existing equipment inadequate, describe how it enables proposed research.

\subsection*{E. Travel}
\textbf{Domestic Conference Travel (\$X,XXX/year):} Justify conference attendance for dissemination (1-2 conferences/year for PI and students).

\textbf{Field Work Travel (\$X,XXX):} If applicable, justify field site visits.

\subsection*{F. Participant Support Costs}
\textit{If hosting workshop, summer program, etc.}

Stipends, travel, and per diem for XX participants attending [workshop/program name].

\subsection*{G. Other Direct Costs}
\textbf{Materials and Supplies (\$X,XXX/year):} Itemize major categories (e.g., chemicals, consumables, software licenses).

\textbf{Publication Costs (\$X,XXX):} Budget for open-access publication fees (estimate X papers @ \$X,XXX each).

\textbf{Subaward (\$XX,XXX):} Identify the partner institution and justify the collaboration and amount.

\textbf{Other:} Justify any other costs.

\subsection*{H. Indirect Costs}
Calculated at XX\% of Modified Total Direct Costs (institution's negotiated rate).

\newpage

% ====================
% DATA MANAGEMENT AND SHARING PLAN (planning notes only)
% Use the required Research.gov DMSP tool under NSF 26-202, available April 27, 2026.
% ====================

\section*{Data Management and Sharing Plan -- Planning Notes}
Transfer the relevant information to the current Research.gov DMSP tool. This
section is not a substitute two-page PDF upload.

\subsection*{Types of Data}
Describe the types of data to be generated by the project:
\begin{itemize}
    \item Experimental data (e.g., measurements, observations)
    \item Computational data (e.g., simulation results, models)
    \item Metadata describing data collection and processing
\end{itemize}

\subsection*{Data and Metadata Standards}
Describe standards to be used for data format and metadata:
\begin{itemize}
    \item File formats (e.g., HDF5, NetCDF, CSV)
    \item Metadata standards (e.g., Dublin Core, domain-specific standards)
    \item Documentation of data collection and processing
\end{itemize}

\subsection*{Policies for Access and Sharing}
Describe how data will be made accessible:
\begin{itemize}
    \item Repository for data deposition (e.g., Dryad, Zenodo, domain-specific archive)
    \item Data supporting NSF-funded publications shared at publication; document and justify permitted exceptions
    \item Access restrictions (if any) and justification
    \item Embargo periods (if applicable)
\end{itemize}

\subsection*{Policies for Re-use, Redistribution}
Describe terms for re-use:
\begin{itemize}
    \item Licensing (e.g., CC0, CC-BY, specific data use agreement)
    \item Attribution requirements
    \item Restrictions on commercial use (if any)
\end{itemize}

\subsection*{Plans for Archiving and Preservation}
Describe long-term preservation strategy:
\begin{itemize}
    \item Repository selection (long-term, stable repositories)
    \item Preservation period justified by funder, repository, and institutional requirements
    \item Data formats for long-term preservation
    \item Institutional commitments
\end{itemize}

\subsection*{Roles and Responsibilities}
Identify who is responsible for data management implementation.

\end{document}

% ====================
% ADDITIONAL DOCUMENTS (submitted separately in NSF system)
% ====================

% 1. BIOGRAPHICAL SKETCH
%    - Generate the required compliant PDF in SciENcv
%    - The obsolete three-page cap no longer applies
%    - Do not place Synergistic Activities inside the biosketch

% 2. CURRENT AND PENDING SUPPORT
%    - Generate and certify in SciENcv for each senior/key person
%    - Disclose all proposals, active projects, and required in-kind support
%    - Check for overlap with proposed project

% 3. SYNERGISTIC ACTIVITIES
%    - Separate document for each senior/key person
%    - Up to one page and up to five distinct examples

% 4. FACILITIES, EQUIPMENT, AND OTHER RESOURCES
%    - Describe available facilities and equipment
%    - Computational resources
%    - Laboratory space
%    - Other resources supporting the project

% ====================
% FORMATTING CHECKLIST
% ====================

% ☐ Margins: 1 inch on all sides
% ☐ Font: an explicitly permitted family and size from the current PAPPG
% ☐ Line spacing: Single spacing acceptable
% ☐ Project Summary: 1 page, includes Overview, Intellectual Merit, Broader Impacts
% ☐ Project Description: 15 pages maximum
% ☐ References Cited: No page limit, consistent formatting
% ☐ Biographical Sketches: generated and certified in SciENcv
% ☐ Synergistic Activities: separate one-page document per senior/key person
% ☐ Budget Justification: follows current PAPPG and solicitation
% ☐ Data Management and Sharing Plan: completed using the required Research.gov tool
% ☐ Current & Pending: generated, complete, and certified in SciENcv
% ☐ Facilities: Adequate resources described
% ☐ Broader Impacts: Substantive and integrated throughout
% ☐ All required sections included

% ====================
% SUBMISSION NOTES
% ====================

% 1. Recheck the current PAPPG, supplements, and solicitation before use
% 2. Submit required components separately through Research.gov or Grants.gov
% 3. Follow your institution's internal deadlines
% 4. Obtain institutional approval before submission
% 5. Ensure all senior/key personnel can complete required portal certifications
% 6. Prepare the budget in NSF's system, separate from this document
% 7. Apply program-specific requirements when they differ from the PAPPG
% 8. Contact the Program Officer only as permitted and appropriate


````

<a id="resource-561521819d3df4b9"></a>

### `assets/journals/elsarticle-harv.bst`

<!-- embedded-resource: {"path":"assets/journals/elsarticle-harv.bst","encoding":"utf-8","bytes":29297,"sha256":"2e699d0e20d5199dae7be383de8ac4b5daa1869fb0f536a58d2e669c98219194"} -->
````text

ENTRY
  { address
    archive
    author
    booktitle
    chapter
    collaboration
    edition
    editor
    howpublished
    institution
    journal
    key
    month
    note
    number
    organization
    pages
    publisher
    school
    series
    title
    type
    volume
    year
    url
    doi
    eprint
    pubmed
  }
  {}
  { label extra.label sort.label short.list }

INTEGERS { output.state before.all mid.sentence after.sentence after.block }

STRINGS { urlprefix doiprefix eprintprefix pubmedprefix }

FUNCTION {init.web.variables}
{
 "\URLprefix "     'urlprefix :=
 "\DOIprefix"      'doiprefix :=
 "\ArXivprefix  "   'eprintprefix :=
 "\Pubmedprefix "  'pubmedprefix :=
}

FUNCTION {init.state.consts}
{ #0 'before.all :=
  #1 'mid.sentence :=
  #2 'after.sentence :=
  #3 'after.block :=
}
STRINGS { s t}
FUNCTION {output.comma}
{ ", " * write$}
   
FUNCTION {output.nonnull}
{ 's :=
  output.state mid.sentence =
    { ". " * write$ }
    { output.state after.block =
        { add.period$ write$
          newline$
          "\newblock " write$
        }
        { output.state before.all =
            'write$
            { ", " * write$ }
          if$
        }
      if$
      mid.sentence 'output.state :=
    }
  if$
  s
}
FUNCTION {output.commanull}
{ 's :=
  output.state mid.sentence =
    { ", " * write$ }
    { output.state after.block =
        { ", " * write$
          newline$
          "\newblock " write$
        }
        { output.state before.all =
            'write$
            { add.period$ " " * write$ }
          if$
        }
      if$
      mid.sentence 'output.state :=
    }
  if$
  s
}
FUNCTION {output}
{ duplicate$ empty$
    'pop$
    'output.nonnull
  if$
}
FUNCTION {output.check}
{ 't :=
  duplicate$ empty$
    { pop$ "empty " t * " in " * cite$ * warning$ }
    'output.nonnull
  if$
}
FUNCTION {output.book.check}
{ 't :=
  duplicate$ empty$
    { pop$ "empty " t * " in " * cite$ * warning$ }
    'output.nonnull
  if$
}
FUNCTION {fin.entry}
{ add.period$
  write$
  newline$
}

FUNCTION {new.block}
{ output.state before.all =
    'skip$
    { after.block 'output.state := }
  if$
}
FUNCTION {new.sentence}
{ output.state after.block =
    'skip$
    { output.state before.all =
        'skip$
        { after.sentence 'output.state := }
      if$
    }
  if$
}
FUNCTION {add.blank}
{  " " * before.all 'output.state :=
}

FUNCTION {date.block}
{
  new.block
}

FUNCTION {not}
{   { #0 }
    { #1 }
  if$
}
FUNCTION {and}
{   'skip$
    { pop$ #0 }
  if$
}
FUNCTION {or}
{   { pop$ #1 }
    'skip$
  if$
}
FUNCTION {new.block.checkb}
{ empty$
  swap$ empty$
  and
    'skip$
    'new.block
  if$
}
FUNCTION {field.or.null}
{ duplicate$ empty$
    { pop$ "" }
    'skip$
  if$
}
FUNCTION {emphasize}
{ duplicate$ empty$
    { pop$ "" }
    { "\textit{" swap$ * "}" * }
  if$
}
FUNCTION {tie.or.space.prefix}
{ duplicate$ text.length$ #3 <
    { "~" }
    { " " }
  if$
  swap$
}

FUNCTION {capitalize}
{ "u" change.case$ "t" change.case$ }

FUNCTION {space.word}
{ " " swap$ * " " * }
 % Here are the language-specific definitions for explicit words.
 % Each function has a name bbl.xxx where xxx is the English word.
 % The language selected here is ENGLISH
FUNCTION {bbl.and}
{ "and"}

FUNCTION {bbl.etal}
{ "et~al." }

FUNCTION {bbl.editors}
{ "Eds." }

FUNCTION {bbl.editor}
{ "Ed." }

FUNCTION {bbl.edby}
{ "edited by" }

FUNCTION {bbl.edition}
{ "ed." }

FUNCTION {bbl.volume}
{ "volume" }

FUNCTION {bbl.of}
{ "of" }

FUNCTION {bbl.number}
{ "number" }

FUNCTION {bbl.nr}
{ "no." }

FUNCTION {bbl.in}
{ "in" }

FUNCTION {bbl.pages}
{ "pp." }

FUNCTION {bbl.page}
{ "p." }

FUNCTION {bbl.chapter}
{ "chapter" }

FUNCTION {bbl.techrep}
{ "Technical Report" }

FUNCTION {bbl.mthesis}
{ "Master's thesis" }

FUNCTION {bbl.phdthesis}
{ "Ph.D. thesis" }

MACRO {jan} {"January"}

MACRO {feb} {"February"}

MACRO {mar} {"March"}

MACRO {apr} {"April"}

MACRO {may} {"May"}

MACRO {jun} {"June"}

MACRO {jul} {"July"}

MACRO {aug} {"August"}

MACRO {sep} {"September"}

MACRO {oct} {"October"}

MACRO {nov} {"November"}

MACRO {dec} {"December"}

MACRO {acmcs} {"ACM Comput. Surv."}

MACRO {acta} {"Acta Inf."}

MACRO {cacm} {"Commun. ACM"}

MACRO {ibmjrd} {"IBM J. Res. Dev."}

MACRO {ibmsj} {"IBM Syst.~J."}

MACRO {ieeese} {"IEEE Trans. Software Eng."}

MACRO {ieeetc} {"IEEE Trans. Comput."}

MACRO {ieeetcad}
 {"IEEE Trans. Comput. Aid. Des."}

MACRO {ipl} {"Inf. Process. Lett."}

MACRO {jacm} {"J.~ACM"}

MACRO {jcss} {"J.~Comput. Syst. Sci."}

MACRO {scp} {"Sci. Comput. Program."}

MACRO {sicomp} {"SIAM J. Comput."}

MACRO {tocs} {"ACM Trans. Comput. Syst."}

MACRO {tods} {"ACM Trans. Database Syst."}

MACRO {tog} {"ACM Trans. Graphic."}

MACRO {toms} {"ACM Trans. Math. Software"}

MACRO {toois} {"ACM Trans. Office Inf. Syst."}

MACRO {toplas} {"ACM Trans. Progr. Lang. Syst."}

MACRO {tcs} {"Theor. Comput. Sci."}

FUNCTION {bibinfo.check}
{ swap$
  duplicate$ missing$
    {
      pop$ pop$
      ""
    }
    { duplicate$ empty$
        {
          swap$ pop$
        }
        { swap$
          "\bibinfo{" swap$ * "}{" * swap$ * "}" *
        }
      if$
    }
  if$
}
FUNCTION {bibinfo.warn}
{ swap$
  duplicate$ missing$
    {
      swap$ "missing " swap$ * " in " * cite$ * warning$ pop$
      ""
    }
    { duplicate$ empty$
        {
          swap$ "empty " swap$ * " in " * cite$ * warning$
        }
        { swap$
          pop$
        }
      if$
    }
  if$
}

STRINGS  { bibinfo}

INTEGERS { nameptr namesleft numnames }

FUNCTION {format.names}
{ 'bibinfo :=
  duplicate$ empty$ 'skip$ {
  's :=
  "" 't :=
  #1 'nameptr :=
  s num.names$ 'numnames :=
  numnames 'namesleft :=
    { namesleft #0 > }
    { s nameptr
      "{vv~}{ll}{, jj}{, f{.}.}"
      format.name$
      bibinfo bibinfo.check
      't :=
      nameptr #1 >
        {
          namesleft #1 >
            { ", " * t * }
            {
              "," *
              s nameptr "{ll}" format.name$ duplicate$ "others" =
                { 't := }
                { pop$ }
              if$
              t "others" =
                {
                  " " * bbl.etal *
                }
                { " " * t * }
              if$
            }
          if$
        }
        't
      if$
      nameptr #1 + 'nameptr :=
      namesleft #1 - 'namesleft :=
    }
  while$
  } if$
}
FUNCTION {format.names.ed}
{
  format.names
}
FUNCTION {format.key}
{ empty$
    { key field.or.null }
    { "" }
  if$
}

FUNCTION {format.authors}
{ author "author" format.names
    duplicate$ empty$ 'skip$
    { collaboration "collaboration" bibinfo.check
      duplicate$ empty$ 'skip$
        { " (" swap$ * ")" * }
      if$
      *
    }
  if$
}

FUNCTION {get.bbl.editor}
{ editor num.names$ #1 > 'bbl.editors 'bbl.editor if$ }

FUNCTION {format.editors}
{ editor "editor" format.names duplicate$ empty$ 'skip$
    {
      " " *
      get.bbl.editor
      capitalize
   "(" swap$ * ")" *
      *
    }
  if$
}
FUNCTION {format.note}
{
 note empty$
    { "" }
    { note #1 #1 substring$
      duplicate$ "{" =
        'skip$
        { output.state mid.sentence =
          { "l" }
          { "u" }
        if$
        change.case$
        }
      if$
      note #2 global.max$ substring$ * "note" bibinfo.check
    }
  if$
}

FUNCTION {format.title}
{ title
  duplicate$ empty$ 'skip$
    { "t" change.case$ }
  if$
  "title" bibinfo.check
}
FUNCTION {format.full.names}
{'s :=
 "" 't :=
  #1 'nameptr :=
  s num.names$ 'numnames :=
  numnames 'namesleft :=
    { namesleft #0 > }
    { s nameptr
      "{vv~}{ll}" format.name$
      't :=
      nameptr #1 >
        {
          namesleft #1 >
            { ", " * t * }
            {
              s nameptr "{ll}" format.name$ duplicate$ "others" =
                { 't := }
                { pop$ }
              if$
              t "others" =
                {
                  " " * bbl.etal *
                }
                {
                  bbl.and
                  space.word * t *
                }
              if$
            }
          if$
        }
        't
      if$
      nameptr #1 + 'nameptr :=
      namesleft #1 - 'namesleft :=
    }
  while$
}

FUNCTION {author.editor.key.full}
{ author empty$
    { editor empty$
        { key empty$
            { cite$ #1 #3 substring$ }
            'key
          if$
        }
        { editor format.full.names }
      if$
    }
    { author format.full.names }
  if$
}

FUNCTION {author.key.full}
{ author empty$
    { key empty$
         { cite$ #1 #3 substring$ }
          'key
      if$
    }
    { author format.full.names }
  if$
}

FUNCTION {editor.key.full}
{ editor empty$
    { key empty$
         { cite$ #1 #3 substring$ }
          'key
      if$
    }
    { editor format.full.names }
  if$
}

FUNCTION {make.full.names}
{ type$ "book" =
  type$ "inbook" =
  or
    'author.editor.key.full
    { type$ "proceedings" =
        'editor.key.full
        'author.key.full
      if$
    }
  if$
}

FUNCTION {output.bibitem}
{ newline$
  "\bibitem[{" write$
  label write$
  ")" make.full.names duplicate$ short.list =
     { pop$ }
     { * }
   if$
  "}]{" * write$
  cite$ write$
  "}" write$
  newline$
  ""
  before.all 'output.state :=
}

FUNCTION {n.dashify}
{
  't :=
  ""
    { t empty$ not }
    { t #1 #1 substring$ "-" =
        { t #1 #2 substring$ "--" = not
            { "--" *
              t #2 global.max$ substring$ 't :=
            }
            {   { t #1 #1 substring$ "-" = }
                { "-" *
                  t #2 global.max$ substring$ 't :=
                }
              while$
            }
          if$
        }
        { t #1 #1 substring$ *
          t #2 global.max$ substring$ 't :=
        }
      if$
    }
  while$
}

FUNCTION {word.in}
{ bbl.in %capitalize
  ":" *
  " " * }

FUNCTION {format.date}
{ year "year" bibinfo.check duplicate$ empty$
    {
    }
    'skip$
  if$
  extra.label *
  before.all 'output.state :=
  ", " swap$ *
}
FUNCTION {format.btitle}
{ title "title" bibinfo.check
  duplicate$ empty$ 'skip$
    {
    }
  if$
}
FUNCTION {either.or.check}
{ empty$
    'pop$
    { "can't use both " swap$ * " fields in " * cite$ * warning$ }
  if$
}
FUNCTION {format.bvolume}
{ volume empty$
    { "" }
    { bbl.volume volume tie.or.space.prefix
      "volume" bibinfo.check * *
      series "series" bibinfo.check
      duplicate$ empty$ 'pop$
        { swap$ bbl.of space.word * swap$
          emphasize * }
      if$
      "volume and number" number either.or.check
    }
  if$
}
FUNCTION {format.number.series}
{ volume empty$
    { number empty$
        { series field.or.null }
        { series empty$
            { number "number" bibinfo.check }
        { output.state mid.sentence =
            { bbl.number }
            { bbl.number capitalize }
          if$
          number tie.or.space.prefix "number" bibinfo.check * *
          bbl.in space.word *
          series "series" bibinfo.check *
        }
      if$
    }
      if$
    }
    { "" }
  if$
}

FUNCTION {format.edition}
{ edition duplicate$ empty$ 'skip$
    {
      output.state mid.sentence =
        { "l" }
        { "t" }
      if$ change.case$
      "edition" bibinfo.check
      " " * bbl.edition *
    }
  if$
}
INTEGERS { multiresult }
FUNCTION {multi.page.check}
{ 't :=
  #0 'multiresult :=
    { multiresult not
      t empty$ not
      and
    }
    { t #1 #1 substring$
      duplicate$ "-" =
      swap$ duplicate$ "," =
      swap$ "+" =
      or or
        { #1 'multiresult := }
        { t #2 global.max$ substring$ 't := }
      if$
    }
  while$
  multiresult
}
%FUNCTION {format.pages}
%{ pages duplicate$ empty$ 'skip$
%    { duplicate$ multi.page.check
%        {
%          n.dashify
%        }
%        {
%        }
%      if$
%      "pages" bibinfo.check
%    }
%  if$
%}

FUNCTION {format.pages}
{ pages duplicate$ empty$ 'skip$
    { duplicate$ multi.page.check
        {
          bbl.pages swap$
          n.dashify
        }
        {
          bbl.page swap$
        }
      if$
      tie.or.space.prefix
      "pages" bibinfo.check
      * *
    }
  if$
}

FUNCTION {format.journal.pages}
{ pages duplicate$ empty$ 'pop$
    { swap$ duplicate$ empty$
        { pop$ pop$ format.pages }
        {
          ", " *
          swap$
          n.dashify
          "pages" bibinfo.check
          *
        }
      if$
    }
  if$
}
FUNCTION {format.vol.num.pages}
{ volume field.or.null
  duplicate$ empty$ 'skip$
    {
      "volume" bibinfo.check
    }
  if$
}

FUNCTION {format.chapter.pages}
{ chapter empty$
    { "" }
    { type empty$
        { bbl.chapter }
        { type "l" change.case$
          "type" bibinfo.check
        }
      if$
      chapter tie.or.space.prefix
      "chapter" bibinfo.check
      * *
    }
  if$
}

FUNCTION {format.booktitle}
{
  booktitle "booktitle" bibinfo.check
}
FUNCTION {format.in.ed.booktitle}
{ format.booktitle duplicate$ empty$ 'skip$
    {
      editor "editor" format.names.ed duplicate$ empty$ 'pop$
        {
          " " *
          get.bbl.editor
          capitalize
          "(" swap$ * "), " *
          * swap$
          * }
      if$
      word.in swap$ *
    }
  if$
}
FUNCTION {format.thesis.type}
{ type duplicate$ empty$
    'pop$
    { swap$ pop$
      "t" change.case$ "type" bibinfo.check
    }
  if$
}
FUNCTION {format.tr.number}
{ number "number" bibinfo.check
  type duplicate$ empty$
    { pop$ bbl.techrep }
    'skip$
  if$
  "type" bibinfo.check
  swap$ duplicate$ empty$
    { pop$ "t" change.case$ }
    { tie.or.space.prefix * * }
  if$
}
FUNCTION {format.article.crossref}
{
  word.in
  " \cite{" * crossref * "}" *
}
FUNCTION {format.book.crossref}
{ volume duplicate$ empty$
    { "empty volume in " cite$ * "'s crossref of " * crossref * warning$
      pop$ word.in
    }
    { bbl.volume
      capitalize
      swap$ tie.or.space.prefix "volume" bibinfo.check * * bbl.of space.word *
    }
  if$
  " \cite{" * crossref * "}" *
}
FUNCTION {format.incoll.inproc.crossref}
{
  word.in
  " \cite{" * crossref * "}" *
}
FUNCTION {format.org.or.pub}
{ 't :=
  ""
  address empty$ t empty$ and
    'skip$
    {
      t empty$
        { address "address" bibinfo.check *
        }
        { t *
          address empty$
            'skip$
            { ", " * address "address" bibinfo.check * }
          if$
        }
      if$
    }
  if$
}
FUNCTION {format.publisher.address}
{ publisher "publisher" bibinfo.check format.org.or.pub
}

FUNCTION {format.organization.address}
{ organization "organization" bibinfo.check format.org.or.pub
}

FUNCTION {print.url}
 {url duplicate$ empty$
   { pop$ "" }
   { new.sentence
     urlprefix "\url{" * swap$  * "}" *
   }
   if$
 }

FUNCTION {print.doi}
 {doi duplicate$ empty$
   { pop$ "" }
   { new.sentence
     doiprefix "\doi{" * swap$  * "}" *
   }
   if$
 }

FUNCTION {print.eprint}
 {eprint duplicate$ empty$
   { pop$ "" }
   { new.sentence
     duplicate$ "\href{http://arxiv.org/abs/" swap$ * "}{{\tt arXiv:" * swap$ * "}}" *   }
   if$
 }

FUNCTION {print.pubmed}
 {pubmed duplicate$ empty$
   { pop$ "" }
   { new.sentence
     pubmedprefix "\Pubmed{" * swap$  * "}" *
   }
   if$
 }

FUNCTION {webpage}
{ "%Type = Webpage" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  author empty$
  {
    format.title "title" output.check
    new.block
    format.date "year" output.check
    date.block
  }
  {
    format.date "year" output.check
    date.block
    format.title "title" output.check
    new.block
}
  if$
  print.url output
  fin.entry
}


FUNCTION {article}
{ "%Type = Article" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  format.date "year" output.check
  date.block
  format.title "title" output.check
  new.block
  crossref missing$
    {
      journal
      "journal" bibinfo.check
      "journal" output.check
      add.blank
      format.vol.num.pages output
    }
    { format.article.crossref output.nonnull
    }
  if$
  format.journal.pages
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {book}
{ "%Type = Book" write$
  output.bibitem
  author empty$
    { format.editors "author and editor" output.check
      editor format.key output
    }
    { format.authors output.nonnull
      crossref missing$
        { "author and editor" editor either.or.check }
        'skip$
      if$
    }
  if$
  format.date "year" output.check
  date.block
  format.btitle "title" output.check
  crossref missing$
    { format.bvolume output
      new.block
      format.number.series output
      format.edition output
      new.sentence
      format.publisher.address output
    }
    {
      new.block
      format.book.crossref output.nonnull
    }
  if$
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {booklet}
{ "%Type = Booklet" write$
  output.bibitem
  format.authors output
  author format.key output
  format.date "year" output.check
  date.block
  format.title "title" output.check
  new.block
  howpublished "howpublished" bibinfo.check output
  address "address" bibinfo.check output
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {inbook}
{ "%Type = Inbook" write$
  output.bibitem
  author empty$
    { format.editors "author and editor" output.check
      editor format.key output
    }
    { format.authors output.nonnull
      crossref missing$
        { "author and editor" editor either.or.check }
        'skip$
      if$
    }
  if$
  format.date "year" output.check
  date.block
  format.btitle "title" output.check
  format.edition output
  crossref missing$
    {
      format.publisher.address output
      format.bvolume output
      format.chapter.pages "chapter and pages" output.check
      new.block
      format.number.series output
      new.sentence
    }
    {
      format.chapter.pages "chapter and pages" output.check
      new.block
      format.book.crossref output.nonnull
    }
  if$
  format.pages "pages" output.check
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {incollection}
{ "%Type = Incollection" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  format.date "year" output.check
  date.block
  format.title "title" output.book.check
  new.sentence
  crossref missing$
    { format.in.ed.booktitle "booktitle" output.book.check
      format.edition output
      format.publisher.address output
      format.bvolume output
      format.number.series output
      format.chapter.pages output
      new.sentence
    }
    { format.incoll.inproc.crossref output.nonnull
      format.chapter.pages output
    }
  if$
  format.pages "pages" output.check
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {inproceedings}
{ "%Type = Inproceedings" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  format.date "year" output.check
  date.block
  format.title "title" output.book.check
  new.sentence
  crossref missing$
    { format.in.ed.booktitle "booktitle" output.check
      new.sentence
      publisher empty$
        { format.organization.address output }
        { organization "organization" bibinfo.check output
          format.publisher.address output
        }
      if$
%      format.bvolume output
%      format.number.series output
%      format.pages output
    }
    { format.incoll.inproc.crossref output.nonnull
      format.pages output
    }
  if$
  format.pages "pages" output.check
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {conference} { inproceedings }

FUNCTION {manual}
{ "%Type = Manual" write$
  output.bibitem
  format.authors output
  author format.key output
  format.date "year" output.check
  date.block
  format.btitle "title" output.check
  format.edition output
  organization address new.block.checkb
  organization "organization" bibinfo.check output
  address "address" bibinfo.check output
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {mastersthesis}
{ "%Type = Masterthesis" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  format.date "year" output.check
  date.block
  format.btitle
  "title" output.check
  new.block
  bbl.mthesis format.thesis.type output.nonnull
  school "school" bibinfo.warn output
  address "address" bibinfo.check output
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {misc}
{ "%Type = Misc" write$
  output.bibitem
  format.authors output
  author format.key output
  format.date "year" output.check
  date.block
  format.title output
  new.block
  howpublished "howpublished" bibinfo.check output
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {phdthesis}
{ "%Type = Phdthesis" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  format.date "year" output.check
  date.block
  format.btitle
  "title" output.check
  new.block
  bbl.phdthesis format.thesis.type output.nonnull
  school "school" bibinfo.warn output
  address "address" bibinfo.check output
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {proceedings}
{ "%Type = Proceedings" write$
  output.bibitem
  format.editors output
  editor format.key output
  format.date "year" output.check
  date.block
  format.btitle "title" output.check
  format.bvolume output
  format.number.series output
  new.sentence
  publisher empty$
    { format.organization.address output }
    { organization "organization" bibinfo.check output
      format.publisher.address output
    }
  if$
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {techreport}
{ "%Type = Techreport" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  format.date "year" output.check
  date.block
  format.btitle
  "title" output.check
  new.block
  format.tr.number output.nonnull
  institution "institution" bibinfo.warn output
  address "address" bibinfo.check output
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {unpublished}
{ "%Type = Unpublished" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  format.date "year" output.check
  date.block
  format.title "title" output.check
  new.block
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note "note" output.check
  fin.entry
}

FUNCTION {default.type} { misc }
READ
FUNCTION {sortify}
{ purify$
  "l" change.case$
}
INTEGERS { len }
FUNCTION {chop.word}
{ 's :=
  'len :=
  s #1 len substring$ =
    { s len #1 + global.max$ substring$ }
    's
  if$
}
FUNCTION {format.lab.names}
{ 's :=
  "" 't :=
  s #1 "{vv~}{ll}" format.name$
  s num.names$ duplicate$
  #2 >
    { pop$
      " " * bbl.etal *
    }
    { #2 <
        'skip$
        { s #2 "{ff }{vv }{ll}{ jj}" format.name$ "others" =
            {
              " " * bbl.etal *
            }
            { bbl.and space.word * s #2 "{vv~}{ll}" format.name$
              * }
          if$
        }
      if$
    }
  if$
}

FUNCTION {author.key.label}
{ author empty$
    { key empty$
        { cite$ #1 #3 substring$ }
        'key
      if$
    }
    { author format.lab.names }
  if$
}

FUNCTION {author.editor.key.label}
{ author empty$
    { editor empty$
        { key empty$
            { cite$ #1 #3 substring$ }
            'key
          if$
        }
        { editor format.lab.names }
      if$
    }
    { author format.lab.names }
  if$
}

FUNCTION {editor.key.label}
{ editor empty$
    { key empty$
        { cite$ #1 #3 substring$ }
        'key
      if$
    }
    { editor format.lab.names }
  if$
}

FUNCTION {calc.short.authors}
{ type$ "book" =
  type$ "inbook" =
  or
    'author.editor.key.label
    { type$ "proceedings" =
        'editor.key.label
        'author.key.label
      if$
    }
  if$
  'short.list :=
}

FUNCTION {calc.label}
{ calc.short.authors
  short.list
  "("
  *
  year duplicate$ empty$
  short.list key field.or.null = or
     { pop$ "" }
     'skip$
  if$
  *
  'label :=
}

FUNCTION {sort.format.names}
{ 's :=
  #1 'nameptr :=
  ""
  s num.names$ 'numnames :=
  numnames 'namesleft :=
    { namesleft #0 > }
    { s nameptr
      "{ll{ }}{  f{ }}{  jj{ }}"
      format.name$ 't :=
      nameptr #1 >
        {
          "   "  *
          namesleft #1 = t "others" = and
            { "zzzzz" * }
            { t sortify * }
          if$
        }
        { t sortify * }
      if$
      nameptr #1 + 'nameptr :=
      namesleft #1 - 'namesleft :=
    }
  while$
}

FUNCTION {sort.format.title}
{ 't :=
  "A " #2
    "An " #3
      "The " #4 t chop.word
    chop.word
  chop.word
  sortify
  #1 global.max$ substring$
}
FUNCTION {author.sort}
{ author empty$
    { key empty$
        { "to sort, need author or key in " cite$ * warning$
          ""
        }
        { key sortify }
      if$
    }
    { author sort.format.names }
  if$
}
FUNCTION {author.editor.sort}
{ author empty$
    { editor empty$
        { key empty$
            { "to sort, need author, editor, or key in " cite$ * warning$
              ""
            }
            { key sortify }
          if$
        }
        { editor sort.format.names }
      if$
    }
    { author sort.format.names }
  if$
}
FUNCTION {editor.sort}
{ editor empty$
    { key empty$
        { "to sort, need editor or key in " cite$ * warning$
          ""
        }
        { key sortify }
      if$
    }
    { editor sort.format.names }
  if$
}
FUNCTION {presort}
{ calc.label
  label sortify
  "    "
  *
  type$ "book" =
  type$ "inbook" =
  or
    'author.editor.sort
    { type$ "proceedings" =
        'editor.sort
        'author.sort
      if$
    }
  if$
  #1 entry.max$ substring$
  'sort.label :=
  sort.label
  *
  "    "
  *
  title field.or.null
  sort.format.title
  *
  #1 entry.max$ substring$
  'sort.key$ :=
}

ITERATE {presort}
SORT
STRINGS { last.label next.extra }
INTEGERS { last.extra.num number.label }
FUNCTION {initialize.extra.label.stuff}
{ #0 int.to.chr$ 'last.label :=
  "" 'next.extra :=
  #0 'last.extra.num :=
  #0 'number.label :=
}
FUNCTION {forward.pass}
{ last.label label =
    { last.extra.num #1 + 'last.extra.num :=
      last.extra.num int.to.chr$ 'extra.label :=
    }
    { "a" chr.to.int$ 'last.extra.num :=
      "" 'extra.label :=
      label 'last.label :=
    }
  if$
  number.label #1 + 'number.label :=
}
FUNCTION {reverse.pass}
{ next.extra "b" =
    { "a" 'extra.label := }
    'skip$
  if$
  extra.label 'next.extra :=
  extra.label
  duplicate$ empty$
    'skip$
%    { "{\natexlab{" swap$ * "}}" * }
    { "" swap$ * "" * }
  if$
  'extra.label :=
  label extra.label * 'label :=
}
EXECUTE {initialize.extra.label.stuff}
ITERATE {forward.pass}
REVERSE {reverse.pass}
FUNCTION {bib.sort.order}
{ sort.label
  "    "
  *
  year field.or.null sortify
  *
  "    "
  *
  title field.or.null
  sort.format.title
  *
  #1 entry.max$ substring$
  'sort.key$ :=
}
ITERATE {bib.sort.order}
SORT
FUNCTION {begin.bib}
{ preamble$ empty$
    'skip$
    { preamble$ write$ newline$ }
  if$
  "\begin{thebibliography}{" number.label int.to.str$ * "}" *
  write$ newline$
  "\expandafter\ifx\csname natexlab\endcsname\relax\def\natexlab#1{#1}\fi"
  write$ newline$
  "\providecommand{\url}[1]{\texttt{#1}}"
  write$ newline$
  "\providecommand{\href}[2]{#2}"
  write$ newline$
  "\providecommand{\path}[1]{#1}"
  write$ newline$
  "\providecommand{\DOIprefix}{doi:}"
  write$ newline$
  "\providecommand{\ArXivprefix}{arXiv:}"
  write$ newline$
  "\providecommand{\URLprefix}{URL: }"
  write$ newline$
  "\providecommand{\Pubmedprefix}{pmid:}"
  write$ newline$
  "\providecommand{\doi}[1]{\href{http://dx.doi.org/#1}{\path{#1}}}"
  write$ newline$
  "\providecommand{\Pubmed}[1]{\href{pmid:#1}{\path{#1}}}"
  write$ newline$
  "\providecommand{\bibinfo}[2]{#2}"
  write$ newline$
	"\ifx\xfnm\relax \def\xfnm[#1]{\unskip,\space#1}\fi"
  write$ newline$
}
EXECUTE {begin.bib}
EXECUTE {init.state.consts}
EXECUTE {init.web.variables} 
ITERATE {call.type$}
FUNCTION {end.bib}
{ newline$
  "\end{thebibliography}" write$ newline$
}
EXECUTE {end.bib}
%% End of customized bst file
%%
%% End of file `elsarticle-harv.bst'.
%%
%% Change log:
%% -----------
%% 22.04.2011
%%
%% 10.08.2012
%%   a. doi, url, eprint, pmid added
%%   b. Bibtype `webpage' defined
%%
%% 30.08.2012
%%   a. collaboration added.
%%



````

<a id="resource-bb676e382a5b2e57"></a>

### `assets/journals/elsarticle-num-names.bst`

<!-- embedded-resource: {"path":"assets/journals/elsarticle-num-names.bst","encoding":"utf-8","bytes":28174,"sha256":"40a09eeb8a44d9076c46bac4a7cdb5180c0e33bce82ba54f72b8b42a7941c63d"} -->
````text

ENTRY
  { address
    author
    booktitle
    chapter
    collaboration
    edition
    editor
    howpublished
    institution
    journal
    key
    month
    note
    number
    organization
    pages
    publisher
    school
    series
    title
    type
    volume
    year
    url
    doi
    eprint
    pubmed
  }
  {}
  { label extra.label sort.label short.list }

INTEGERS { output.state before.all mid.sentence after.sentence after.block }

STRINGS { urlprefix doiprefix eprintprefix pubmedprefix }

FUNCTION {init.web.variables}
{
 "\URLprefix "     'urlprefix :=
 "\DOIprefix"      'doiprefix :=
 "\ArXivprefix  "   'eprintprefix :=
 "\Pubmedprefix "  'pubmedprefix :=
}

FUNCTION {init.state.consts}
{ #0 'before.all :=
  #1 'mid.sentence :=
  #2 'after.sentence :=
  #3 'after.block :=
}
STRINGS { s t}
FUNCTION {output.nonnull}
{ 's :=
  output.state mid.sentence =
    { ", " * write$ }
    { output.state after.block =
%        { add.period$ write$
        { ", " * write$
          newline$
          "\newblock " write$
        }
        { output.state before.all =
            'write$
            { add.period$ " " * write$ }
          if$
        }
      if$
      mid.sentence 'output.state :=
    }
  if$
  s
}
FUNCTION {output}
{ duplicate$ empty$
    'pop$
    'output.nonnull
  if$
}
FUNCTION {output.check}
{ 't :=
  duplicate$ empty$
    { pop$ "empty " t * " in " * cite$ * warning$ }
    'output.nonnull
  if$
}
FUNCTION {fin.entry}
{ add.period$
  write$
  newline$
}

FUNCTION {new.block}
{ output.state before.all =
    'skip$
    { after.block 'output.state := }
  if$
}
FUNCTION {new.sentence}
{ output.state after.block =
    'skip$
    { output.state before.all =
        'skip$
        { after.sentence 'output.state := }
      if$
    }
  if$
}
FUNCTION {add.blank}
{  " " * before.all 'output.state :=
}

FUNCTION {date.block}
{
  skip$
}

FUNCTION {not}
{   { #0 }
    { #1 }
  if$
}
FUNCTION {and}
{   'skip$
    { pop$ #0 }
  if$
}
FUNCTION {or}
{   { pop$ #1 }
    'skip$
  if$
}
FUNCTION {new.block.checkb}
{ empty$
  swap$ empty$
  and
    'skip$
    'new.block
  if$
}
FUNCTION {field.or.null}
{ duplicate$ empty$
    { pop$ "" }
    'skip$
  if$
}
FUNCTION {emphasize}
{ duplicate$ empty$
    { pop$ "" }
    { "\textit{" swap$ * "}" * }
  if$
}
FUNCTION {tie.or.space.prefix}
{ duplicate$ text.length$ #3 <
    { "~" }
    { " " }
  if$
  swap$
}

FUNCTION {capitalize}
{ "u" change.case$ "t" change.case$ }

FUNCTION {space.word}
{ " " swap$ * " " * }
 % Here are the language-specific definitions for explicit words.
 % Each function has a name bbl.xxx where xxx is the English word.
 % The language selected here is ENGLISH
FUNCTION {bbl.and}
{ "and"}

FUNCTION {bbl.etal}
{ "et~al." }

FUNCTION {bbl.editors}
{ "eds." }

FUNCTION {bbl.editor}
{ "ed." }

FUNCTION {bbl.edby}
{ "edited by" }

FUNCTION {bbl.edition}
{ "ed." }

FUNCTION {bbl.volume}
{ "volume" }

FUNCTION {bbl.of}
{ "of" }

FUNCTION {bbl.number}
{ "number" }

FUNCTION {bbl.nr}
{ "no." }

FUNCTION {bbl.in}
{ "in" }

FUNCTION {bbl.pages}
{ "pp." }

FUNCTION {bbl.page}
{ "p." }

FUNCTION {bbl.chapter}
{ "chapter" }

FUNCTION {bbl.techrep}
{ "Technical Report" }

FUNCTION {bbl.mthesis}
{ "Master's thesis" }

FUNCTION {bbl.phdthesis}
{ "Ph.D. thesis" }

MACRO {jan} {"January"}

MACRO {feb} {"February"}

MACRO {mar} {"March"}

MACRO {apr} {"April"}

MACRO {may} {"May"}

MACRO {jun} {"June"}

MACRO {jul} {"July"}

MACRO {aug} {"August"}

MACRO {sep} {"September"}

MACRO {oct} {"October"}

MACRO {nov} {"November"}

MACRO {dec} {"December"}

MACRO {acmcs} {"ACM Comput. Surv."}

MACRO {acta} {"Acta Inf."}

MACRO {cacm} {"Commun. ACM"}

MACRO {ibmjrd} {"IBM J. Res. Dev."}

MACRO {ibmsj} {"IBM Syst.~J."}

MACRO {ieeese} {"IEEE Trans. Software Eng."}

MACRO {ieeetc} {"IEEE Trans. Comput."}

MACRO {ieeetcad}
 {"IEEE Trans. Comput. Aid. Des."}

MACRO {ipl} {"Inf. Process. Lett."}

MACRO {jacm} {"J.~ACM"}

MACRO {jcss} {"J.~Comput. Syst. Sci."}

MACRO {scp} {"Sci. Comput. Program."}

MACRO {sicomp} {"SIAM J. Comput."}

MACRO {tocs} {"ACM Trans. Comput. Syst."}

MACRO {tods} {"ACM Trans. Database Syst."}

MACRO {tog} {"ACM Trans. Graphic."}

MACRO {toms} {"ACM Trans. Math. Software"}

MACRO {toois} {"ACM Trans. Office Inf. Syst."}

MACRO {toplas} {"ACM Trans. Progr. Lang. Syst."}

MACRO {tcs} {"Theor. Comput. Sci."}

FUNCTION {bibinfo.check}
{ swap$
  duplicate$ missing$
    {
      pop$ pop$
      ""
    }
    { duplicate$ empty$
        {
          swap$ pop$
        }
        { swap$
          "\bibinfo{" swap$ * "}{" * swap$ * "}" *
        }
      if$
    }
  if$
}
FUNCTION {bibinfo.warn}
{ swap$
  duplicate$ missing$
    {
      swap$ "missing " swap$ * " in " * cite$ * warning$ pop$
      ""
    }
    { duplicate$ empty$
        {
          swap$ "empty " swap$ * " in " * cite$ * warning$
        }
        { swap$
          pop$
        }
      if$
    }
  if$
}
STRINGS  { bibinfo}
INTEGERS { nameptr namesleft numnames }

FUNCTION {format.names}
{ 'bibinfo :=
  duplicate$ empty$ 'skip$ {
  's :=
  "" 't :=
  #1 'nameptr :=
  s num.names$ 'numnames :=
  numnames 'namesleft :=
    { namesleft #0 > }
    { s nameptr
      "{f.~}{vv~}{ll}{, jj}"
      format.name$
      bibinfo bibinfo.check
      't :=
      nameptr #1 >
        {
          namesleft #1 >
            { ", " * t * }
            {
              "," *
              s nameptr "{ll}" format.name$ duplicate$ "others" =
                { 't := }
                { pop$ }
              if$
              t "others" =
                {
                  " " * bbl.etal *
                }
                { " " * t * }
              if$
            }
          if$
        }
        't
      if$
      nameptr #1 + 'nameptr :=
      namesleft #1 - 'namesleft :=
    }
  while$
  } if$
}
FUNCTION {format.names.ed}
{
  format.names
}
FUNCTION {format.key}
{ empty$
    { key field.or.null }
    { "" }
  if$
}

%FUNCTION {format.authors}
%{ author "author" format.names
%}

FUNCTION {format.authors}
{ author "author" format.names
    duplicate$ empty$ 'skip$
    { collaboration "collaboration" bibinfo.check
      duplicate$ empty$ 'skip$
        { " (" swap$ * ")" * }
      if$
      *
    }
  if$
}

FUNCTION {get.bbl.editor}
{ editor num.names$ #1 > 'bbl.editors 'bbl.editor if$ }

FUNCTION {format.editors}
{ editor "editor" format.names duplicate$ empty$ 'skip$
    {
      " " *
      get.bbl.editor
      capitalize
   "(" swap$ * ")" *
      *
    }
  if$
}
FUNCTION {format.note}
{
 note empty$
    { "" }
    { note #1 #1 substring$
      duplicate$ "{" =
        'skip$
        { output.state mid.sentence =
          { "l" }
          { "u" }
        if$
        change.case$
        }
      if$
      note #2 global.max$ substring$ * "note" bibinfo.check
    }
  if$
}

FUNCTION {format.title}
{ title
  duplicate$ empty$ 'skip$
    { "t" change.case$ }
  if$
  "title" bibinfo.check
}

FUNCTION {format.full.names}
{'s :=
 "" 't :=
 #1 'nameptr :=
 s num.names$ 'numnames :=
 numnames 'namesleft :=
   { namesleft #0 > }
   { s nameptr
     "{vv~}{ll}" format.name$
     't :=
     nameptr #1 >
       {
         namesleft #1 >
           { ", " * t * }
           {
             s nameptr "{ll}" format.name$ duplicate$ "others" =
               { 't := }
               { pop$ }
             if$
             t "others" =
               {
                 " " * bbl.etal *
               }
               {
                 numnames #2 >
                   { "," * }
                   'skip$
                 if$
                 bbl.and
                 space.word * t *
               }
             if$
           }
         if$
       }
       't
     if$
     nameptr #1 + 'nameptr :=
     namesleft #1 - 'namesleft :=
   }
 while$
}

FUNCTION {author.editor.key.full}
{ author empty$
   { editor empty$
       { key empty$
           { cite$ #1 #3 substring$ }
           'key
         if$
       }
       { editor format.full.names }
     if$
   }
   { author format.full.names }
 if$
}

FUNCTION {author.key.full}
{ author empty$
   { key empty$
        { cite$ #1 #3 substring$ }
         'key
     if$
   }
   { author format.full.names }
 if$
}

FUNCTION {editor.key.full}
{ editor empty$
   { key empty$
        { cite$ #1 #3 substring$ }
         'key
     if$
   }
   { editor format.full.names }
 if$
}

FUNCTION {make.full.names}
{ type$ "book" =
 type$ "inbook" =
 or
   'author.editor.key.full
   { type$ "proceedings" =
       'editor.key.full
       'author.key.full
     if$
   }
 if$
}

FUNCTION {output.bibitem}
{ newline$
 "\bibitem[{" write$
 label write$
 ")" make.full.names duplicate$ short.list =
    { pop$ }
    { * }
  if$
 "}]{" * write$
 cite$ write$
 "}" write$
 newline$
 ""
 before.all 'output.state :=
}

FUNCTION {n.dashify}
{
  't :=
  ""
    { t empty$ not }
    { t #1 #1 substring$ "-" =
        { t #1 #2 substring$ "--" = not
            { "--" *
              t #2 global.max$ substring$ 't :=
            }
            {   { t #1 #1 substring$ "-" = }
                { "-" *
                  t #2 global.max$ substring$ 't :=
                }
              while$
            }
          if$
        }
        { t #1 #1 substring$ *
          t #2 global.max$ substring$ 't :=
        }
      if$
    }
  while$
}

FUNCTION {word.in}
{ bbl.in
  ":" *
  " " * }

FUNCTION {format.date}
{ year "year" bibinfo.check duplicate$ empty$
    {
      "empty year in " cite$ * "; set to ????" * warning$
       pop$ "????"
    }
    'skip$
  if$
  extra.label *
}
FUNCTION{format.year}
{ year "year" bibinfo.check duplicate$ empty$
    {  "empty year in " cite$ *
       "; set to ????" *
       warning$
       pop$ "????"
    }
    {
    }
  if$
  extra.label *
  " (" swap$ * ")" *
}
FUNCTION {format.btitle}
{ title "title" bibinfo.check
  duplicate$ empty$ 'skip$
    {
    }
  if$
}
FUNCTION {either.or.check}
{ empty$
    'pop$
    { "can't use both " swap$ * " fields in " * cite$ * warning$ }
  if$
}
FUNCTION {format.bvolume}
{ volume empty$
    { "" }
    { bbl.volume volume tie.or.space.prefix
      "volume" bibinfo.check * *
      series "series" bibinfo.check
      duplicate$ empty$ 'pop$
        { swap$ bbl.of space.word * swap$
          emphasize * }
      if$
      "volume and number" number either.or.check
    }
  if$
}
FUNCTION {format.number.series}
{ volume empty$
    { number empty$
        { series field.or.null }
        { series empty$
            { number "number" bibinfo.check }
        { output.state mid.sentence =
            { bbl.number }
            { bbl.number capitalize }
          if$
          number tie.or.space.prefix "number" bibinfo.check * *
          bbl.in space.word *
          series "series" bibinfo.check *
        }
      if$
    }
      if$
    }
    { "" }
  if$
}

FUNCTION {format.edition}
{ edition duplicate$ empty$ 'skip$
    {
      output.state mid.sentence =
        { "l" }
        { "t" }
      if$ change.case$
      "edition" bibinfo.check
      " " * bbl.edition *
    }
  if$
}
INTEGERS { multiresult }
FUNCTION {multi.page.check}
{ 't :=
  #0 'multiresult :=
    { multiresult not
      t empty$ not
      and
    }
    { t #1 #1 substring$
      duplicate$ "-" =
      swap$ duplicate$ "," =
      swap$ "+" =
      or or
        { #1 'multiresult := }
        { t #2 global.max$ substring$ 't := }
      if$
    }
  while$
  multiresult
}
FUNCTION {format.pages}
{ pages duplicate$ empty$ 'skip$
    { duplicate$ multi.page.check
        {
          bbl.pages swap$
          n.dashify
        }
        {
          bbl.page swap$
        }
      if$
      tie.or.space.prefix
      "pages" bibinfo.check
      * *
    }
  if$
}
FUNCTION {format.journal.pages}
{ pages duplicate$ empty$ 'pop$
    { swap$ duplicate$ empty$
        { pop$ pop$ format.pages }
        {
          " " *
          swap$
          n.dashify
          "pages" bibinfo.check
          *
        }
      if$
    }
  if$
}
FUNCTION {format.vol.num.pages}
{ volume field.or.null
  duplicate$ empty$ 'skip$
    {
      "volume" bibinfo.check
    }
  if$
  format.year *
}

FUNCTION {format.chapter.pages}
{ chapter empty$
    { "" }
    { type empty$
        { bbl.chapter }
        { type "l" change.case$
          "type" bibinfo.check
        }
      if$
      chapter tie.or.space.prefix
      "chapter" bibinfo.check
      * *
    }
  if$
}

FUNCTION {format.booktitle}
{
  booktitle "booktitle" bibinfo.check
}
FUNCTION {format.in.ed.booktitle}
{ format.booktitle duplicate$ empty$ 'skip$
    {
      editor "editor" format.names.ed duplicate$ empty$ 'pop$
        {
          " " *
          get.bbl.editor
          capitalize
          "(" swap$ * "), " *
          * swap$
          * }
      if$
      word.in swap$ *
    }
  if$
}
FUNCTION {format.thesis.type}
{ type duplicate$ empty$
    'pop$
    { swap$ pop$
      "t" change.case$ "type" bibinfo.check
    }
  if$
}
FUNCTION {format.tr.number}
{ number "number" bibinfo.check
  type duplicate$ empty$
    { pop$ bbl.techrep }
    'skip$
  if$
  "type" bibinfo.check
  swap$ duplicate$ empty$
    { pop$ "t" change.case$ }
    { tie.or.space.prefix * * }
  if$
}
FUNCTION {format.article.crossref}
{
  word.in
  " \cite{" * crossref * "}" *
}
FUNCTION {format.book.crossref}
{ volume duplicate$ empty$
    { "empty volume in " cite$ * "'s crossref of " * crossref * warning$
      pop$ word.in
    }
    { bbl.volume
      swap$ tie.or.space.prefix "volume" bibinfo.check * * bbl.of space.word *
    }
  if$
  " \cite{" * crossref * "}" *
}
FUNCTION {format.incoll.inproc.crossref}
{
  word.in
  " \cite{" * crossref * "}" *
}
FUNCTION {format.org.or.pub}
{ 't :=
  ""
  address empty$ t empty$ and
    'skip$
    {
      t empty$
        { address "address" bibinfo.check *
        }
        { t *
          address empty$
            'skip$
            { ", " * address "address" bibinfo.check * }
          if$
        }
      if$
    }
  if$
}
FUNCTION {format.publisher.address}
{ publisher "publisher" bibinfo.check format.org.or.pub
}

FUNCTION {format.organization.address}
{ organization "organization" bibinfo.check format.org.or.pub
}

FUNCTION {print.url}
 {url duplicate$ empty$
   { pop$ "" }
   { new.sentence
     urlprefix "\url{" * swap$  * "}" *
   }
   if$
 }

FUNCTION {print.doi}
 {doi duplicate$ empty$
   { pop$ "" }
   { new.sentence
     doiprefix "\doi{" * swap$  * "}" *
   }
   if$
 }

FUNCTION {print.eprint}
 {eprint duplicate$ empty$
   { pop$ "" }
   { new.sentence
     duplicate$ "\href{http://arxiv.org/abs/" swap$ * "}{{\tt arXiv:" * swap$ * "}}" *
   }
   if$
 }

FUNCTION {print.pubmed}
 {pubmed duplicate$ empty$
   { pop$ "" }
   { new.sentence
     pubmedprefix "\Pubmed{" * swap$  * "}" *
   }
   if$
 }

FUNCTION {webpage}
{ "%Type = Webpage" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  author empty$
  {
    format.title "title" output.check
    new.block
    format.date "year" output.check
    date.block
  }
  {
    format.date "year" output.check
    date.block
    format.title "title" output.check
    new.block
}
  if$
  print.url output
  fin.entry
}


FUNCTION {article}
{ "%Type = Article" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  new.block
  format.title "title" output.check
  new.block
  crossref missing$
    {
      journal
      "journal" bibinfo.check
      "journal" output.check
      add.blank
      format.vol.num.pages output
    }
    { format.article.crossref output.nonnull
    }
  if$
  format.journal.pages
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}
FUNCTION {book}
{ "%Type = Book" write$
  output.bibitem
  author empty$
    { format.editors "author and editor" output.check
      editor format.key output
    }
    { format.authors output.nonnull
      crossref missing$
        { "author and editor" editor either.or.check }
        'skip$
      if$
    }
  if$
  format.btitle "title" output.check
  crossref missing$
    { format.bvolume output
      format.number.series output
      format.edition output
      format.publisher.address output
    }
    {
      format.book.crossref output.nonnull
    }
  if$
  format.date "year" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}
FUNCTION {booklet}
{ "%Type = Booklet" write$
  output.bibitem
  format.authors output
  author format.key output
  format.title "title" output.check
  howpublished "howpublished" bibinfo.check output
  address "address" bibinfo.check output
  format.date "year" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {inbook}
{ "%Type = Inbook" write$
  output.bibitem
  author empty$
    { format.editors "author and editor" output.check
      editor format.key output
    }
    { format.authors output.nonnull
      crossref missing$
        { "author and editor" editor either.or.check }
        'skip$
      if$
    }
  if$
  format.btitle "title" output.check
  crossref missing$
    {
      format.bvolume output
      format.number.series output
      format.edition output
      format.publisher.address output
    }
    {
      format.book.crossref output.nonnull
    }
  if$
  format.date "year" output.check
  format.pages "pages" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {incollection}
{ "%Type = Incollection" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  new.block
  format.title "title" output.check
  new.block
  crossref missing$
    { format.in.ed.booktitle "booktitle" output.check
      format.bvolume output
      format.number.series output
      format.edition output
      format.publisher.address output
    }
    { format.incoll.inproc.crossref output.nonnull
    }
  if$
  format.date "year" output.check
  format.pages "pages" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}
FUNCTION {inproceedings}
{ "%Type = Inproceedings" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  new.block
  format.title "title" output.check
  new.block
  crossref missing$
    { format.in.ed.booktitle "booktitle" output.check
      format.bvolume output
      format.number.series output
      publisher empty$
        { format.organization.address output }
        { organization "organization" bibinfo.check output
          format.publisher.address output
        }
      if$
    }
    { format.incoll.inproc.crossref output.nonnull
    }
  if$
  format.date output
  format.pages "pages" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}
FUNCTION {conference} { inproceedings }
FUNCTION {manual}
{ "%Type = Manual" write$
  output.bibitem
  format.authors output
  author format.key output
  format.btitle "title" output.check
  format.edition output
  organization "organization" bibinfo.check output
  address "address" bibinfo.check output
  format.date "year" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {mastersthesis}
{ "%Type = Masterthesis" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  format.btitle
  "title" output.check
  bbl.mthesis format.thesis.type output.nonnull
  school "school" bibinfo.warn output
  address "address" bibinfo.check output
  format.date "year" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {misc}
{ "%Type = Misc" write$
  output.bibitem
  format.authors output
  author format.key output
  format.title output
  howpublished "howpublished" bibinfo.check output
  format.date "year" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}
FUNCTION {phdthesis}
{ "%Type = Phdthesis" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  format.btitle
  "title" output.check
  bbl.phdthesis format.thesis.type output.nonnull
  school "school" bibinfo.warn output
  address "address" bibinfo.check output
  format.date "year" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {proceedings}
{ "%Type = Proceedings" write$
  output.bibitem
  format.editors output
  editor format.key output
  format.btitle "title" output.check
  format.bvolume output
  format.number.series output
  publisher empty$
    { format.organization.address output }
    { organization "organization" bibinfo.check output
      format.publisher.address output
    }
  if$
  format.date "year" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {techreport}
{ "%Type = Techreport" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  format.btitle
  "title" output.check
  format.tr.number output.nonnull
  institution "institution" bibinfo.warn output
  address "address" bibinfo.check output
  format.date "year" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note output
  fin.entry
}

FUNCTION {unpublished}
{ "%Type = Unpublished" write$
  output.bibitem
  format.authors "author" output.check
  author format.key output
  format.title "title" output.check
  format.date "year" output.check
  new.sentence
  print.url output
  print.doi output
  print.eprint output
  print.pubmed output
  format.note "note" output.check
  fin.entry
}

FUNCTION {default.type} { misc }
READ
FUNCTION {sortify}
{ purify$
  "l" change.case$
}
INTEGERS { len }
FUNCTION {chop.word}
{ 's :=
  'len :=
  s #1 len substring$ =
    { s len #1 + global.max$ substring$ }
    's
  if$
}
FUNCTION {format.lab.names}
{ 's :=
  "" 't :=
  s #1 "{vv~}{ll}" format.name$
  s num.names$ duplicate$
  #2 >
    { pop$
      " " * bbl.etal *
    }
    { #2 <
        'skip$
        { s #2 "{ff }{vv }{ll}{ jj}" format.name$ "others" =
            {
              " " * bbl.etal *
            }
            { bbl.and space.word * s #2 "{vv~}{ll}" format.name$
              * }
          if$
        }
      if$
    }
  if$
}

FUNCTION {author.key.label}
{ author empty$
    { key empty$
        { cite$ #1 #3 substring$ }
        'key
      if$
    }
    { author format.lab.names }
  if$
}

FUNCTION {author.editor.key.label}
{ author empty$
    { editor empty$
        { key empty$
            { cite$ #1 #3 substring$ }
            'key
          if$
        }
        { editor format.lab.names }
      if$
    }
    { author format.lab.names }
  if$
}

FUNCTION {editor.key.label}
{ editor empty$
    { key empty$
        { cite$ #1 #3 substring$ }
        'key
      if$
    }
    { editor format.lab.names }
  if$
}

FUNCTION {calc.short.authors}
{ type$ "book" =
  type$ "inbook" =
  or
    'author.editor.key.label
    { type$ "proceedings" =
        'editor.key.label
        'author.key.label
      if$
    }
  if$
  'short.list :=
}

FUNCTION {calc.label}
{ calc.short.authors
  short.list
  "("
  *
  year duplicate$ empty$
     { pop$ "????" }
     { purify$ #-1 #4 substring$ }
  if$
  *
  'label :=
}

FUNCTION {sort.format.names}
{ 's :=
  #1 'nameptr :=
  ""
  s num.names$ 'numnames :=
  numnames 'namesleft :=
    { namesleft #0 > }
    { s nameptr
      "{vv{ } }{ll{ }}{  f{ }}{  jj{ }}"
      format.name$ 't :=
      nameptr #1 >
        {
          "   "  *
          namesleft #1 = t "others" = and
            { "zzzzz" * }
            { t sortify * }
          if$
        }
        { t sortify * }
      if$
      nameptr #1 + 'nameptr :=
      namesleft #1 - 'namesleft :=
    }
  while$
}

FUNCTION {sort.format.title}
{ 't :=
  "A " #2
    "An " #3
      "The " #4 t chop.word
    chop.word
  chop.word
  sortify
  #1 global.max$ substring$
}
FUNCTION {author.sort}
{ author empty$
    { key empty$
        { "to sort, need author or key in " cite$ * warning$
          ""
        }
        { key sortify }
      if$
    }
    { author sort.format.names }
  if$
}
FUNCTION {author.editor.sort}
{ author empty$
    { editor empty$
        { key empty$
            { "to sort, need author, editor, or key in " cite$ * warning$
              ""
            }
            { key sortify }
          if$
        }
        { editor sort.format.names }
      if$
    }
    { author sort.format.names }
  if$
}
FUNCTION {editor.sort}
{ editor empty$
    { key empty$
        { "to sort, need editor or key in " cite$ * warning$
          ""
        }
        { key sortify }
      if$
    }
    { editor sort.format.names }
  if$
}
FUNCTION {presort}
{ calc.label
  label sortify
  "    "
  *
  type$ "book" =
  type$ "inbook" =
  or
    'author.editor.sort
    { type$ "proceedings" =
        'editor.sort
        'author.sort
      if$
    }
  if$
  #1 entry.max$ substring$
  'sort.label :=
  sort.label
  *
  "    "
  *
  title field.or.null
  sort.format.title
  *
  #1 entry.max$ substring$
  'sort.key$ :=
}

ITERATE {presort}
%SORT
STRINGS { last.label next.extra }
INTEGERS { last.extra.num number.label }
FUNCTION {initialize.extra.label.stuff}
{ #0 int.to.chr$ 'last.label :=
  "" 'next.extra :=
  #0 'last.extra.num :=
  #0 'number.label :=
}
FUNCTION {forward.pass}
{ last.label label =
    { last.extra.num #1 + 'last.extra.num :=
      last.extra.num int.to.chr$ 'extra.label :=
    }
    { "a" chr.to.int$ 'last.extra.num :=
      "" 'extra.label :=
      label 'last.label :=
    }
  if$
  number.label #1 + 'number.label :=
}
FUNCTION {reverse.pass}
{ next.extra "b" =
    { "a" 'extra.label := }
    'skip$
  if$
  extra.label 'next.extra :=
  extra.label
  duplicate$ empty$
    'skip$
    { "{\natexlab{" swap$ * "}}" * }
  if$
  'extra.label :=
  label extra.label * 'label :=
}
EXECUTE {initialize.extra.label.stuff}
ITERATE {forward.pass}
REVERSE {reverse.pass}
FUNCTION {bib.sort.order}
{ sort.label
  "    "
  *
  year field.or.null sortify
  *
  "    "
  *
  title field.or.null
  sort.format.title
  *
  #1 entry.max$ substring$
  'sort.key$ :=
}
ITERATE {bib.sort.order}
%SORT
FUNCTION {begin.bib}
{ preamble$ empty$
    'skip$
    { preamble$ write$ newline$ }
  if$
  "\begin{thebibliography}{" number.label int.to.str$ * "}" *
  write$ newline$
  "\expandafter\ifx\csname natexlab\endcsname\relax\def\natexlab#1{#1}\fi"
  write$ newline$
  "\providecommand{\url}[1]{\texttt{#1}}"
  write$ newline$
  "\providecommand{\href}[2]{#2}"
  write$ newline$
  "\providecommand{\path}[1]{#1}"
  write$ newline$
  "\providecommand{\DOIprefix}{doi:}"
  write$ newline$
  "\providecommand{\ArXivprefix}{arXiv:}"
  write$ newline$
  "\providecommand{\URLprefix}{URL: }"
  write$ newline$
  "\providecommand{\Pubmedprefix}{pmid:}"
  write$ newline$
  "\providecommand{\doi}[1]{\href{http://dx.doi.org/#1}{\path{#1}}}"
  write$ newline$
  "\providecommand{\Pubmed}[1]{\href{pmid:#1}{\path{#1}}}"
  write$ newline$
  "\providecommand{\bibinfo}[2]{#2}"
  write$ newline$
	"\ifx\xfnm\relax \def\xfnm[#1]{\unskip,\space#1}\fi"
  write$ newline$
}
EXECUTE {begin.bib}
EXECUTE {init.state.consts}
EXECUTE {init.web.variables} 
ITERATE {call.type$}
FUNCTION {end.bib}
{ newline$
  "\end{thebibliography}" write$ newline$
}
EXECUTE {end.bib}
%% End of customized bst file
%%
%% End of file `elsarticle-num-names.bst'.
%%
%%
%% Change log:
%% -----------
%% 22.04.2011
%%
%% 10.08.2012
%%   a. doi, url, eprint, pmid added
%%   b. Bibtype `webpage' defined
%%
%% 30.08.2012
%%   a. collaboration added.



````

<a id="resource-46a018ac24f8257d"></a>

### `assets/journals/elsarticle-num.bst`

<!-- embedded-resource: {"path":"assets/journals/elsarticle-num.bst","encoding":"utf-8","bytes":28712,"sha256":"b8265ea43fa065c03b62f89664cf20ba2391fc96d103e1cf06eb2b579e604582"} -->
````text

ENTRY
  { address
    author
    booktitle
    chapter
    edition
    editor
    howpublished
    institution
    journal
    key
    month
    note
    number
    organization
    pages
    publisher
    school
    series
    title
    type
    volume
    year
    eprint % urlbst
    doi % urlbst
    url % urlbst
    lastchecked % urlbst
  }
  {}
  { label }

INTEGERS { output.state before.all mid.sentence after.sentence after.block }

STRINGS { urlintro eprinturl eprintprefix doiprefix doiurl openinlinelink closeinlinelink } % urlbst...
INTEGERS { hrefform inlinelinks makeinlinelink addeprints adddoiresolver }
FUNCTION {init.urlbst.variables}
{
  "Available from: " 'urlintro := % prefix before URL
  "http://arxiv.org/abs/" 'eprinturl := % prefix to make URL from eprint ref
  "arXiv:" 'eprintprefix := % text prefix printed before eprint ref
  "https://doi.org/" 'doiurl := % prefix to make URL from DOI
  "doi:" 'doiprefix :=      % text prefix printed before DOI ref
  #1 'addeprints :=         % 0=no eprints; 1=include eprints
  #1 'adddoiresolver :=     % 0=no DOI resolver; 1=include it
  #2 'hrefform :=           % 0=no crossrefs; 1=hypertex xrefs; 2=hyperref refs
  #1 'inlinelinks :=        % 0=URLs explicit; 1=URLs attached to titles
  % the following are internal state variables, not config constants
  #0 'makeinlinelink :=     % state variable managed by setup.inlinelink
  "" 'openinlinelink :=     % ditto
  "" 'closeinlinelink :=    % ditto
}
INTEGERS {
  bracket.state
  outside.brackets
  open.brackets
  within.brackets
  close.brackets
}
FUNCTION {init.state.consts}
{ #0 'outside.brackets := % urlbst
  #1 'open.brackets :=
  #2 'within.brackets :=
  #3 'close.brackets :=

  #0 'before.all :=
  #1 'mid.sentence :=
  #2 'after.sentence :=
  #3 'after.block :=
}

STRINGS { s t }

FUNCTION {output.nonnull.original}
{ 's :=
  output.state mid.sentence =
    { ", " * write$ }
    { output.state after.block =
        { add.period$ write$
          newline$
          "\newblock " write$
        }
        { output.state before.all =
            'write$
            { add.period$ " " * write$ }
          if$
        }
      if$
      mid.sentence 'output.state :=
    }
  if$
  s
}

FUNCTION {setup.inlinelink}
{ makeinlinelink
    { hrefform #1 = % hypertex
        { "\special {html:<a href=" quote$ * url * quote$ * "> }{" * 'openinlinelink :=
          "\special {html:</a>}" 'closeinlinelink :=
          }
        { hrefform #2 = % hyperref
            { "\href{" url * "}{" * 'openinlinelink :=
              "}" 'closeinlinelink :=
              }
            'skip$
          if$ % hrefform #2 =
        }
      if$ % hrefform #1 =
      #0 'makeinlinelink :=
    }
    'skip$
 if$ % makeinlinelink
}
FUNCTION {add.inlinelink}
{ openinlinelink empty$
    'skip$
    { openinlinelink swap$ * closeinlinelink *
      "" 'openinlinelink :=
      }
  if$
}
FUNCTION {output.nonnull}
{ % Save the thing we've been asked to output
  's :=
  % If the bracket-state is close.brackets, then add a close-bracket to
  % what is currently at the top of the stack, and set bracket.state
  % to outside.brackets
  bracket.state close.brackets =
    { "]" *
      outside.brackets 'bracket.state :=
    }
    'skip$
  if$
  bracket.state outside.brackets =
    { % We're outside all brackets -- this is the normal situation.
      % Write out what's currently at the top of the stack, using the
      % original output.nonnull function.
      s
      add.inlinelink
      output.nonnull.original % invoke the original output.nonnull
    }
    { % Still in brackets.  Add open-bracket or (continuation) comma, add the
      % new text (in s) to the top of the stack, and move to the close-brackets
      % state, ready for next time (unless inbrackets resets it).  If we come
      % into this branch, then output.state is carefully undisturbed.
      bracket.state open.brackets =
        { " [" * }
        { ", " * } % bracket.state will be within.brackets
      if$
      s *
      close.brackets 'bracket.state :=
    }
  if$
}

FUNCTION {inbrackets}
{ bracket.state close.brackets =
    { within.brackets 'bracket.state := } % reset the state: not open nor closed
    { open.brackets 'bracket.state := }
  if$
}

FUNCTION {format.lastchecked}
{ lastchecked empty$
    { "" }
    { inbrackets "cited " lastchecked * }
  if$
}

FUNCTION {output}
{ duplicate$ empty$
    'pop$
    'output.nonnull
  if$
}

FUNCTION {output.check}
{ 't :=
  duplicate$ empty$
    { pop$ "empty " t * " in " * cite$ * warning$ }
    'output.nonnull
  if$
}

FUNCTION {fin.entry.original}
{ add.period$
  write$
  newline$
}

FUNCTION {new.block}
{ output.state before.all =
    'skip$
    { after.block 'output.state := }
  if$
}

FUNCTION {new.sentence}
{ output.state after.block =
    'skip$
    { output.state before.all =
        'skip$
        { after.sentence 'output.state := }
      if$
    }
  if$
}

FUNCTION {add.blank}
{  " " * before.all 'output.state :=
}

FUNCTION {date.block}
{
  add.blank
}

FUNCTION {not}
{   { #0 }
    { #1 }
  if$
}

FUNCTION {and}
{   'skip$
    { pop$ #0 }
  if$
}

FUNCTION {or}
{   { pop$ #1 }
    'skip$
  if$
}

FUNCTION {new.block.checka}
{ empty$
    'skip$
    'new.block
  if$
}

FUNCTION {new.block.checkb}
{ empty$
  swap$ empty$
  and
    'skip$
    'new.block
  if$
}

FUNCTION {new.sentence.checka}
{ empty$
    'skip$
    'new.sentence
  if$
}

FUNCTION {new.sentence.checkb}
{ empty$
  swap$ empty$
  and
    'skip$
    'new.sentence
  if$
}

FUNCTION {field.or.null}
{ duplicate$ empty$
    { pop$ "" }
    'skip$
  if$
}

FUNCTION {emphasize}
{ skip$ }

FUNCTION {capitalize}
{ "u" change.case$ "t" change.case$ }

FUNCTION {space.word}
{ " " swap$ * " " * }

 % Here are the language-specific definitions for explicit words.
 % Each function has a name bbl.xxx where xxx is the English word.
 % The language selected here is ENGLISH
FUNCTION {bbl.and}
{ "and"}

FUNCTION {bbl.etal}
{ "et~al." }

FUNCTION {bbl.editors}
{ "Eds." }

FUNCTION {bbl.editor}
{ "Ed." }

FUNCTION {bbl.edby}
{ "edited by" }

FUNCTION {bbl.edition}
{ "Edition" }

FUNCTION {bbl.volume}
{ "Vol." }

FUNCTION {bbl.of}
{ "of" }

FUNCTION {bbl.number}
{ "no." }

FUNCTION {bbl.nr}
{ "no." }

FUNCTION {bbl.in}
{ "in" }

FUNCTION {bbl.pages}
{ "pp." }

FUNCTION {bbl.page}
{ "p." }

FUNCTION {bbl.chapter}
{ "Ch." }

FUNCTION {bbl.techrep}
{ "Tech. Rep." }

FUNCTION {bbl.mthesis}
{ "Master's thesis" }

FUNCTION {bbl.phdthesis}
{ "Ph.D. thesis" }

FUNCTION {bbl.first}
{ "1st" }

FUNCTION {bbl.second}
{ "2nd" }

FUNCTION {bbl.third}
{ "3rd" }

FUNCTION {bbl.fourth}
{ "4th" }

FUNCTION {bbl.fifth}
{ "5th" }

FUNCTION {bbl.st}
{ "st" }

FUNCTION {bbl.nd}
{ "nd" }

FUNCTION {bbl.rd}
{ "rd" }

FUNCTION {bbl.th}
{ "th" }

MACRO {jan} {"Jan."}

MACRO {feb} {"Feb."}

MACRO {mar} {"Mar."}

MACRO {apr} {"Apr."}

MACRO {may} {"May"}

MACRO {jun} {"Jun."}

MACRO {jul} {"Jul."}

MACRO {aug} {"Aug."}

MACRO {sep} {"Sep."}

MACRO {oct} {"Oct."}

MACRO {nov} {"Nov."}

MACRO {dec} {"Dec."}

FUNCTION {eng.ord}
{ duplicate$ "1" swap$ *
  #-2 #1 substring$ "1" =
     { bbl.th * }
     { duplicate$ #-1 #1 substring$
       duplicate$ "1" =
         { pop$ bbl.st * }
         { duplicate$ "2" =
             { pop$ bbl.nd * }
             { "3" =
                 { bbl.rd * }
                 { bbl.th * }
               if$
             }
           if$
          }
       if$
     }
   if$
}

MACRO {acmcs} {"ACM Comput. Surv."}

MACRO {acta} {"Acta Inf."}

MACRO {cacm} {"Commun. ACM"}

MACRO {ibmjrd} {"IBM J. Res. Dev."}

MACRO {ibmsj} {"IBM Syst.~J."}

MACRO {ieeese} {"IEEE Trans. Softw. Eng."}

MACRO {ieeetc} {"IEEE Trans. Comput."}

MACRO {ieeetcad}
 {"IEEE Trans. Comput.-Aided Design Integrated Circuits"}

MACRO {ipl} {"Inf. Process. Lett."}

MACRO {jacm} {"J.~ACM"}

MACRO {jcss} {"J.~Comput. Syst. Sci."}

MACRO {scp} {"Sci. Comput. Programming"}

MACRO {sicomp} {"SIAM J. Comput."}

MACRO {tocs} {"ACM Trans. Comput. Syst."}

MACRO {tods} {"ACM Trans. Database Syst."}

MACRO {tog} {"ACM Trans. Gr."}

MACRO {toms} {"ACM Trans. Math. Softw."}

MACRO {toois} {"ACM Trans. Office Inf. Syst."}

MACRO {toplas} {"ACM Trans. Prog. Lang. Syst."}

MACRO {tcs} {"Theoretical Comput. Sci."}

FUNCTION {write.url}
{ url empty$
    { skip$ }
    { "\newline\urlprefix\url{" url * "}" * write$ newline$ }
  if$
}

INTEGERS { nameptr namesleft numnames }

FUNCTION {format.names}
{ 's :=
  #1 'nameptr :=
  s num.names$ 'numnames :=
  numnames 'namesleft :=
    { namesleft #0 > }
    { s nameptr
      "{f.~}{vv~}{ll}{, jj}" format.name$
    't :=
      nameptr #1 >
        {
          namesleft #1 >
            { ", " * t * }
            {
              "," *
              s nameptr "{ll}" format.name$ duplicate$ "others" =
                { 't := }
                { pop$ }
              if$
              t "others" =
                {
                  " " * bbl.etal *
                }
                { " " * t * }
              if$
            }
          if$
        }
        't
      if$
      nameptr #1 + 'nameptr :=
      namesleft #1 - 'namesleft :=
    }
  while$
}
FUNCTION {format.names.ed}
{ format.names }
FUNCTION {format.authors}
{ author empty$
    { "" }
    { author format.names }
  if$
}

FUNCTION {format.editors}
{ editor empty$
    { "" }
    { editor format.names
      editor num.names$ #1 >
        { " (" * bbl.editors * ")" * }
        { " (" * bbl.editor * ")" * }
      if$
    }
  if$
}

FUNCTION {format.in.editors}
{ editor empty$
    { "" }
    { editor format.names.ed
      editor num.names$ #1 >
        { " (" * bbl.editors * ")" * }
        { " (" * bbl.editor * ")" * }
      if$
    }
  if$
}

FUNCTION {format.note}
{
 note empty$
    { "" }
    { note #1 #1 substring$
      duplicate$ "{" =
        'skip$
        { output.state mid.sentence =
          { "l" }
          { "u" }
        if$
        change.case$
        }
      if$
      note #2 global.max$ substring$ *
    }
  if$
}

FUNCTION {format.title}
{ title empty$
    { "" }
    { title "t" change.case$
    }
  if$
}

FUNCTION {output.bibitem.original}
{ newline$
  "\bibitem{" write$
  cite$ write$
  "}" write$
  newline$
  ""
  before.all 'output.state :=
}

FUNCTION {n.dashify}
{
  't :=
  ""
    { t empty$ not }
    { t #1 #1 substring$ "-" =
        { t #1 #2 substring$ "--" = not
            { "--" *
              t #2 global.max$ substring$ 't :=
            }
            {   { t #1 #1 substring$ "-" = }
                { "-" *
                  t #2 global.max$ substring$ 't :=
                }
              while$
            }
          if$
        }
        { t #1 #1 substring$ *
          t #2 global.max$ substring$ 't :=
        }
      if$
    }
  while$
}

FUNCTION {word.in}
{ bbl.in
  ":" *
  " " * }

FUNCTION {format.date}
{ year empty$
    { month empty$
        { "" }
        { "there's a month but no year in " cite$ * warning$
          month
        }
      if$
    }
    { month empty$
        'year
        { month " " * year * }
      if$
    }
  if$
  duplicate$ empty$
    'skip$
    {
      before.all 'output.state :=
    " (" swap$ * ")" *
    }
  if$
}

FUNCTION{format.year}
{ year duplicate$ empty$
    { "empty year in " cite$ * warning$ pop$ "" }
    { "(" swap$ * ")" * }
  if$
}

FUNCTION {format.btitle}
{ title
}

FUNCTION {tie.or.space.connect}
{ duplicate$ text.length$ #3 <
    { "~" }
    { " " }
  if$
  swap$ * *
}

FUNCTION {either.or.check}
{ empty$
    'pop$
    { "can't use both " swap$ * " fields in " * cite$ * warning$ }
  if$
}

FUNCTION {format.bvolume}
{ volume empty$
    { "" }
    { bbl.volume volume tie.or.space.connect
      series empty$
        'skip$
        { bbl.of space.word * series emphasize * }
      if$
      "volume and number" number either.or.check
    }
  if$
}

FUNCTION {format.number.series}
{ volume empty$
    { number empty$
        { series field.or.null }
        { output.state mid.sentence =
            { bbl.number }
            { bbl.number capitalize }
          if$
          number tie.or.space.connect
          series empty$
            { "there's a number but no series in " cite$ * warning$ }
            { bbl.in space.word * series * }
          if$
        }
      if$
    }
    { "" }
  if$
}

FUNCTION {is.num}
{ chr.to.int$
  duplicate$ "0" chr.to.int$ < not
  swap$ "9" chr.to.int$ > not and
}

FUNCTION {extract.num}
{ duplicate$ 't :=
  "" 's :=
  { t empty$ not }
  { t #1 #1 substring$
    t #2 global.max$ substring$ 't :=
    duplicate$ is.num
      { s swap$ * 's := }
      { pop$ "" 't := }
    if$
  }
  while$
  s empty$
    'skip$
    { pop$ s }
  if$
}

FUNCTION {convert.edition}
{ edition extract.num "l" change.case$ 's :=
  s "first" = s "1" = or
    { bbl.first 't := }
    { s "second" = s "2" = or
        { bbl.second 't := }
        { s "third" = s "3" = or
            { bbl.third 't := }
            { s "fourth" = s "4" = or
                { bbl.fourth 't := }
                { s "fifth" = s "5" = or
                    { bbl.fifth 't := }
                    { s #1 #1 substring$ is.num
                        { s eng.ord 't := }
                        { edition 't := }
                      if$
                    }
                  if$
                }
              if$
            }
          if$
        }
      if$
    }
  if$
  t
}

FUNCTION {format.edition}
{ edition empty$
    { "" }
    { output.state mid.sentence =
        { convert.edition "l" change.case$ " " * bbl.edition * }
        { convert.edition "t" change.case$ " " * bbl.edition * }
      if$
    }
  if$
}

INTEGERS { multiresult }

FUNCTION {multi.page.check}
{ 't :=
  #0 'multiresult :=
    { multiresult not
      t empty$ not
      and
    }
    { t #1 #1 substring$
      duplicate$ "-" =
      swap$ duplicate$ "," =
      swap$ "+" =
      or or
        { #1 'multiresult := }
        { t #2 global.max$ substring$ 't := }
      if$
    }
  while$
  multiresult
}

FUNCTION {format.pages}
{ pages empty$
    { "" }
    { pages multi.page.check
        { bbl.pages pages n.dashify tie.or.space.connect }
        { bbl.page pages tie.or.space.connect }
      if$
    }
  if$
}

FUNCTION {format.journal.pages}
{ pages empty$
    'skip$
    { duplicate$ empty$
        { pop$ format.pages }
        {
          " " *
          format.year * " " *
          pages n.dashify *
        }
      if$
    }
  if$
}

FUNCTION {format.vol.num.pages}
{
  % volume field.or.null
  " "
  volume empty$
    { pop$ "" }
    { volume * }
  if$
  number empty$
    'skip$
    {
      "~(" number * ")" * *
      volume empty$
        { "there's a number but no volume in " cite$ * warning$ }
        'skip$
      if$
    }
  if$
}

FUNCTION {format.chapter.pages}
{ chapter empty$
    { "" }
    { type empty$
        { bbl.chapter }
        { type "l" change.case$ }
      if$
      chapter tie.or.space.connect
    }
  if$
}

FUNCTION {format.in.ed.booktitle}
{ booktitle empty$
    { "" }
    { editor empty$
        { word.in booktitle * }
        { word.in format.in.editors * ", " *
          booktitle * }
      if$
    }
  if$
}

FUNCTION {empty.misc.check}
{ author empty$ title empty$ howpublished empty$
  month empty$ year empty$ note empty$
  and and and and and
    { "all relevant fields are empty in " cite$ * warning$ }
    'skip$
  if$
}

FUNCTION {format.thesis.type}
{ type empty$
    'skip$
    { pop$
      type "t" change.case$
    }
  if$
}

FUNCTION {format.tr.number}
{ type empty$
    { bbl.techrep }
    'type
  if$
  number empty$
    { "t" change.case$ }
    { number tie.or.space.connect }
  if$
}

FUNCTION {format.article.crossref}
{
  key empty$
    { journal empty$
        { "need key or journal for " cite$ * " to crossref " * crossref *
          warning$
          ""
        }
        { word.in journal emphasize * }
      if$
    }
    { word.in key * " " *}
  if$
  " \cite{" * crossref * "}" *
}

FUNCTION {format.crossref.editor}
{ editor #1 "{vv~}{ll}" format.name$
  editor num.names$ duplicate$
  #2 >
    { pop$
      " " * bbl.etal *
    }
    { #2 <
        'skip$
        { editor #2 "{ff }{vv }{ll}{ jj}" format.name$ "others" =
            {
              " " * bbl.etal *
            }
            { bbl.and space.word * editor #2 "{vv~}{ll}" format.name$
              * }
          if$
        }
      if$
    }
  if$
}

FUNCTION {format.book.crossref}
{ volume empty$
    { "empty volume in " cite$ * "'s crossref of " * crossref * warning$
      word.in
    }
    { bbl.volume volume tie.or.space.connect
      bbl.of space.word *
    }
  if$
  editor empty$
  editor field.or.null author field.or.null =
  or
    { key empty$
        { series empty$
            { "need editor, key, or series for " cite$ * " to crossref " *
              crossref * warning$
              "" *
            }
            { series emphasize * }
          if$
        }
        { key * }
      if$
    }
    { format.crossref.editor * }
  if$
  " \cite{" * crossref * "}" *
}

FUNCTION {format.incoll.inproc.crossref}
{
  editor empty$
  editor field.or.null author field.or.null =
  or
    { key empty$
        { booktitle empty$
            { "need editor, key, or booktitle for " cite$ * " to crossref " *
              crossref * warning$
              ""
            }
            { word.in booktitle * }
          if$
        }
        { word.in key * " " *}
      if$
    }
    { word.in format.crossref.editor * " " *}
  if$
  " \cite{" * crossref * "}" *
}

FUNCTION {format.org.or.pub}
{ 't :=
  ""
  year empty$
    { "empty year in " cite$ * warning$ }
    'skip$
  if$
  address empty$ t empty$ and
  year empty$ and
    'skip$
    {
      t empty$
        { address empty$
          'skip$
          { address * }
          if$
        }
        { t *
          address empty$
            'skip$
            { ", " * address * }
          if$
        }
      if$
      year empty$
        'skip$
        { t empty$ address empty$ and
            'skip$
            { ", " * }
          if$
          year *
        }
      if$
    }
  if$
}

FUNCTION {format.publisher.address}
{ publisher empty$
    { "empty publisher in " cite$ * warning$
      ""
    }
    { publisher }
  if$
  format.org.or.pub
}

FUNCTION {format.organization.address}
{ organization empty$
    { "" }
    { organization }
  if$
  format.org.or.pub
}

FUNCTION {make.href.null}
{
  pop$
}
FUNCTION {make.href.hypertex}
{
  "\special {html:<a href=" quote$ *
  swap$ * quote$ * "> }" * swap$ *
  "\special {html:</a>}" *
}
FUNCTION {make.href.hyperref}
{
  "\href {" swap$ * "} {\path{" * swap$ * "}}" *
}
FUNCTION {make.href}
{ hrefform #2 =
    'make.href.hyperref      % hrefform = 2
    { hrefform #1 =
        'make.href.hypertex  % hrefform = 1
        'make.href.null      % hrefform = 0 (or anything else)
      if$
    }
  if$
}

FUNCTION {format.url}
{ inlinelinks #1 = url empty$ or
   { "" }
   { hrefform #1 =
       { % special case -- add HyperTeX specials
         urlintro "\url{" url * "}" * url make.href.hypertex * }
       { urlintro "\url{" * url * "}" * }
     if$
   }
  if$
}

FUNCTION {format.eprint}
{ eprint empty$
    { "" }
    { eprintprefix eprint * eprinturl eprint * make.href }
  if$
}

FUNCTION {format.doi}
{ doi empty$
    { "" }
    { doiprefix doi * doiurl doi * make.href }
  if$
}

FUNCTION {output.url}
{ url empty$
    'skip$
    { new.block
      format.url output
      format.lastchecked output
    }
  if$
}

FUNCTION {output.web.refs}
{
  new.block
  output.url
  addeprints eprint empty$ not and
    { format.eprint output.nonnull }
    'skip$
  if$
  adddoiresolver doi empty$ not and
    { format.doi output.nonnull }
    'skip$
  if$
}

FUNCTION {output.bibitem}
{ outside.brackets 'bracket.state :=
  output.bibitem.original
  inlinelinks url empty$ not and
    { #1 'makeinlinelink := }
    { #0 'makeinlinelink := }
  if$
}

FUNCTION {fin.entry}
{ output.web.refs  % urlbst
  makeinlinelink       % ooops, it appears we didn't have a title for inlinelink
    { setup.inlinelink % add some artificial link text here, as a fallback
      "[link]" output.nonnull }
    'skip$
  if$
  bracket.state close.brackets = % urlbst
    { "]" * }
    'skip$
  if$
  fin.entry.original
}

FUNCTION {webpage}
{ output.bibitem
  author empty$
    { editor empty$
        'skip$  % author and editor both optional
        { format.editors output.nonnull }
      if$
    }
    { editor empty$
        { format.authors output.nonnull }
        { "can't use both author and editor fields in " cite$ * warning$ }
      if$
    }
  if$
  new.block
  title empty$ 'skip$ 'setup.inlinelink if$
  format.title "title" output.check
  inbrackets "online" output
  new.block
  year empty$
    'skip$
    { format.date "year" output.check }
  if$
  % We don't need to output the URL details ('lastchecked' and 'url'),
  % because fin.entry does that for us, using output.web.refs.  The only
  % reason we would want to put them here is if we were to decide that
  % they should go in front of the rather miscellaneous information in 'note'.
  new.block
  note output
  fin.entry
}

FUNCTION {article}
{ output.bibitem
  format.authors "author" output.check
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.title "title" output.check
  crossref missing$
    { journal
      "journal" output.check
      % add.blank
  before.all 'output.state :=
      format.vol.num.pages output
    }
    { format.article.crossref output.nonnull
      format.pages output
    }
  if$
  format.journal.pages
  format.note output
  pages empty$  
	  { format.date "year" output.check }
    'skip$ 
  if$
  fin.entry
  write.url
}

FUNCTION {book}
{ output.bibitem
  author empty$
    { format.editors "author and editor" output.check
    }
    { format.authors output.nonnull
      crossref missing$
        { "author and editor" editor either.or.check }
        'skip$
      if$
    }
  if$
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.btitle "title" output.check
  crossref missing$
    { format.edition output
      format.bvolume output
      format.number.series output
      format.publisher.address output
    }
    {
      format.book.crossref output.nonnull
    }
  if$
  format.note output
  fin.entry
  write.url
}

FUNCTION {booklet}
{ output.bibitem
  format.authors output
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.title "title" output.check
  howpublished output
  address output
  format.note output
  format.date "year" output.check
  fin.entry
  write.url
}

FUNCTION {inbook}
{ output.bibitem
  author empty$
    { format.editors "author and editor" output.check
    }
    { format.authors output.nonnull
      crossref missing$
        { "author and editor" editor either.or.check }
        'skip$
      if$
    }
  if$
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.btitle "title" output.check
  crossref missing$
    {
      format.edition output
      format.bvolume output
      format.number.series output
      format.publisher.address output
      format.chapter.pages "chapter and pages" output.check
    }
    {
      format.chapter.pages "chapter and pages" output.check
      format.book.crossref output.nonnull
    }
  if$
  format.pages "pages" output.check
  format.note output
  fin.entry
  write.url
}

FUNCTION {incollection}
{ output.bibitem
  format.authors "author" output.check
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.title "title" output.check
  crossref missing$
    { format.in.ed.booktitle "booktitle" output.check
      format.edition output
      format.bvolume output
      format.number.series output
      format.publisher.address output
      format.chapter.pages output
    }
    { format.incoll.inproc.crossref output.nonnull
      format.chapter.pages output
    }
  if$
  format.pages "pages" output.check
  format.note output
  fin.entry
  write.url
}

FUNCTION {inproceedings}
{ output.bibitem
  format.authors "author" output.check
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.title "title" output.check
  crossref missing$
    { format.in.ed.booktitle "booktitle" output.check
      format.edition output
      format.bvolume output
      format.number.series output
      publisher empty$
        { format.organization.address output }
        { organization output
          format.publisher.address output
        }
      if$
    }
    { format.incoll.inproc.crossref output.nonnull
    }
  if$
  format.pages "pages" output.check
  format.note output
  fin.entry
  write.url
}

FUNCTION {conference} { inproceedings }

FUNCTION {manual}
{ output.bibitem
  author empty$
    { organization empty$
        'skip$
        { organization output.nonnull
          address output
        }
      if$
    }
    { format.authors output.nonnull }
  if$
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.btitle "title" output.check
  author empty$
    { organization empty$
    {
          address output
        }
        'skip$
      if$
    }
    {
      organization output
      address output
    }
  if$
  format.edition output
  format.note output
  format.date "year" output.check
  fin.entry
  write.url
}

FUNCTION {mastersthesis}
{ output.bibitem
  format.authors "author" output.check
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.title "title" output.check
  bbl.mthesis format.thesis.type output.nonnull
  school "school" output.check
  address output
  format.note output
  format.date "year" output.check
  fin.entry
  write.url
}

FUNCTION {misc}
{ output.bibitem
  format.authors output
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.title output
  howpublished output
  format.note output
  format.date "year" output.check
  fin.entry
  write.url
  empty.misc.check
}

FUNCTION {phdthesis}
{ output.bibitem
  format.authors "author" output.check
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.title "title" output.check
  bbl.phdthesis format.thesis.type output.nonnull
  school "school" output.check
  address output
  format.note output
  format.date "year" output.check
  fin.entry
  write.url
}

FUNCTION {proceedings}
{ output.bibitem
  editor empty$
    { organization output }
    { format.editors output.nonnull }
  if$
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.btitle "title" output.check
  format.bvolume output
  format.number.series output
  editor empty$
    { publisher empty$
        'skip$
        {
          format.publisher.address output
        }
      if$
    }
    { publisher empty$
        {
          format.organization.address output }
        {
          organization output
          format.publisher.address output
        }
      if$
     }
  if$
  format.note output
  fin.entry
  write.url
}

FUNCTION {techreport}
{ output.bibitem
  format.authors "author" output.check
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.title "title" output.check
  format.tr.number output.nonnull
  institution "institution" output.check
  address output
  format.note output
  format.date "year" output.check
  fin.entry
  write.url
}

FUNCTION {unpublished}
{ output.bibitem
  format.authors "author" output.check
  title empty$ 'skip$ 'setup.inlinelink if$ % urlbst
  format.title "title" output.check
  format.note "note" output.check
  format.date "year" output.check
  fin.entry
  write.url
}

FUNCTION {default.type} { misc }

READ

STRINGS { longest.label }

INTEGERS { number.label longest.label.width }

FUNCTION {initialize.longest.label}
{ "" 'longest.label :=
  #1 'number.label :=
  #0 'longest.label.width :=
}

FUNCTION {longest.label.pass}
{ number.label int.to.str$ 'label :=
  number.label #1 + 'number.label :=
  label width$ longest.label.width >
    { label 'longest.label :=
      label width$ 'longest.label.width :=
    }
    'skip$
  if$
}

EXECUTE {initialize.longest.label}

ITERATE {longest.label.pass}

FUNCTION {begin.bib}
{ preamble$ empty$
    'skip$
    { preamble$ write$ newline$ }
  if$
  "\begin{thebibliography}{"  longest.label  * "}" *
  write$ newline$
  "\expandafter\ifx\csname url\endcsname\relax"
  write$ newline$
  "  \def\url#1{\texttt{#1}}\fi"
  write$ newline$
  "\expandafter\ifx\csname urlprefix\endcsname\relax\def\urlprefix{URL }\fi"
  write$ newline$
  "\expandafter\ifx\csname href\endcsname\relax"
  write$ newline$
  "  \def\href#1#2{#2} \def\path#1{#1}\fi"
  write$ newline$
}

EXECUTE {begin.bib}

EXECUTE {init.urlbst.variables}
EXECUTE {init.state.consts}

ITERATE {call.type$}

FUNCTION {end.bib}
{ newline$
  "\end{thebibliography}" write$ newline$
}

EXECUTE {end.bib}
%% End of customized bst file
%%
%% End of file `elsarticle-num.bst'.



````

<a id="resource-449ee1e70e30bd1e"></a>

### `assets/journals/elsarticle-template-harv.tex`

<!-- embedded-resource: {"path":"assets/journals/elsarticle-template-harv.tex","encoding":"utf-8","bytes":7805,"sha256":"dd9d52b38592b85069aea91965bf7446ea79c0c2d71d95e5cfeb3a4856dea351"} -->
````latex

\documentclass[preprint,12pt,authoryear]{elsarticle}

%% Use the option review to obtain double line spacing
%% \documentclass[authoryear,preprint,review,12pt]{elsarticle}

%% Use the options 1p,twocolumn; 3p; 3p,twocolumn; 5p; or 5p,twocolumn
%% for a journal layout:
%% \documentclass[final,1p,times,authoryear]{elsarticle}
%% \documentclass[final,1p,times,twocolumn,authoryear]{elsarticle}
%% \documentclass[final,3p,times,authoryear]{elsarticle}
%% \documentclass[final,3p,times,twocolumn,authoryear]{elsarticle}
%% \documentclass[final,5p,times,authoryear]{elsarticle}
%% \documentclass[final,5p,times,twocolumn,authoryear]{elsarticle}

%% For including figures, graphicx.sty has been loaded in
%% elsarticle.cls. If you prefer to use the old commands
%% please give \usepackage{epsfig}

%% The amssymb package provides various useful mathematical symbols
\usepackage{amssymb}
%% The amsmath package provides various useful equation environments.
\usepackage{amsmath}
%% The amsthm package provides extended theorem environments
%% \usepackage{amsthm}

%% The lineno packages adds line numbers. Start line numbering with
%% \begin{linenumbers}, end it with \end{linenumbers}. Or switch it on
%% for the whole article with \linenumbers.
%% \usepackage{lineno}

\journal{Nuclear Physics B}

\begin{document}

\begin{frontmatter}

%% Title, authors and addresses

%% use the tnoteref command within \title for footnotes;
%% use the tnotetext command for theassociated footnote;
%% use the fnref command within \author or \affiliation for footnotes;
%% use the fntext command for theassociated footnote;
%% use the corref command within \author for corresponding author footnotes;
%% use the cortext command for theassociated footnote;
%% use the ead command for the email address,
%% and the form \ead[url] for the home page:
%% \title{Title\tnoteref{label1}}
%% \tnotetext[label1]{}
%% \author{Name\corref{cor1}\fnref{label2}}
%% \ead{email address}
%% \ead[url]{home page}
%% \fntext[label2]{}
%% \cortext[cor1]{}
%% \affiliation{organization={},
%%            addressline={}, 
%%            city={},
%%            postcode={}, 
%%            state={},
%%            country={}}
%% \fntext[label3]{}

\title{} %% Article title

%% use optional labels to link authors explicitly to addresses:
%% \author[label1,label2]{}
%% \affiliation[label1]{organization={},
%%             addressline={},
%%             city={},
%%             postcode={},
%%             state={},
%%             country={}}
%%
%% \affiliation[label2]{organization={},
%%             addressline={},
%%             city={},
%%             postcode={},
%%             state={},
%%             country={}}

\author{} %% Author name

%% Author affiliation
\affiliation{organization={},%Department and Organization
            addressline={}, 
            city={},
            postcode={}, 
            state={},
            country={}}

%% Abstract
\begin{abstract}
%% Text of abstract
Abstract text.
\end{abstract}

%%Graphical abstract
\begin{graphicalabstract}
%\includegraphics{grabs}
\end{graphicalabstract}

%%Research highlights
\begin{highlights}
\item Research highlight 1
\item Research highlight 2
\end{highlights}

%% Keywords
\begin{keyword}
%% keywords here, in the form: keyword \sep keyword

%% PACS codes here, in the form: \PACS code \sep code

%% MSC codes here, in the form: \MSC code \sep code
%% or \MSC[2008] code \sep code (2000 is the default)

\end{keyword}

\end{frontmatter}

%% Add \usepackage{lineno} before \begin{document} and uncomment 
%% following line to enable line numbers
%% \linenumbers

%% main text
%%

%% Use \section commands to start a section
\section{Example Section}
\label{sec1}
%% Labels are used to cross-reference an item using \ref command.

Section text. See Subsection \ref{subsec1}.

%% Use \subsection commands to start a subsection.
\subsection{Example Subsection}
\label{subsec1}

Subsection text.

%% Use \subsubsection, \paragraph, \subparagraph commands to 
%% start 3rd, 4th and 5th level sections.
%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Document_Structure#Sectioning_commands

\subsubsection{Mathematics}
%% Inline mathematics is tagged between $ symbols.
This is an example for the symbol $\alpha$ tagged as inline mathematics.

%% Displayed equations can be tagged using various environments. 
%% Single line equations can be tagged using the equation environment.
\begin{equation}
f(x) = (x+a)(x+b)
\end{equation}

%% Unnumbered equations are tagged using starred versions of the environment.
%% amsmath package needs to be loaded for the starred version of equation environment.
\begin{equation*}
f(x) = (x+a)(x+b)
\end{equation*}

%% align or eqnarray environments can be used for multi line equations.
%% & is used to mark alignment points in equations.
%% \\ is used to end a row in a multiline equation.
\begin{align}
 f(x) &= (x+a)(x+b) \\
      &= x^2 + (a+b)x + ab
\end{align}

\begin{eqnarray}
 f(x) &=& (x+a)(x+b) \nonumber\\ %% If equation numbering is not needed for a row use \nonumber.
      &=& x^2 + (a+b)x + ab
\end{eqnarray}

%% Unnumbered versions of align and eqnarray
\begin{align*}
 f(x) &= (x+a)(x+b) \\
      &= x^2 + (a+b)x + ab
\end{align*}

\begin{eqnarray*}
 f(x)&=& (x+a)(x+b) \\
     &=& x^2 + (a+b)x + ab
\end{eqnarray*}

%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Mathematics
%% https://en.wikibooks.org/wiki/LaTeX/Advanced_Mathematics

%% Use a table environment to create tables.
%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Tables
\begin{table}[t]%% placement specifier
%% Use tabular environment to tag the tabular data.
%% https://en.wikibooks.org/wiki/LaTeX/Tables#The_tabular_environment
\centering%% For centre alignment of tabular.
\begin{tabular}{l c r}%% Table column specifiers
%% Tabular cells are separated by &
  1 & 2 & 3 \\ %% A tabular row ends with \\
  4 & 5 & 6 \\
  7 & 8 & 9 \\
\end{tabular}
%% Use \caption command for table caption and label.
\caption{Table Caption}\label{fig1}
\end{table}


%% Use figure environment to create figures
%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Floats,_Figures_and_Captions
\begin{figure}[t]%% placement specifier
%% Use \includegraphics command to insert graphic files. Place graphics files in 
%% working directory.
\centering%% For centre alignment of image.
\includegraphics{example-image-a}
%% Use \caption command for figure caption and label.
\caption{Figure Caption}\label{fig1}
%% https://en.wikibooks.org/wiki/LaTeX/Importing_Graphics#Importing_external_graphics
\end{figure}


%% The Appendices part is started with the command \appendix;
%% appendix sections are then done as normal sections
\appendix
\section{Example Appendix Section}
\label{app1}

Appendix text.

%% For citations use: 
%%       \citet{<label>} ==> Lamport (1994)
%%       \citep{<label>} ==> (Lamport, 1994)
%%
Example citation, See \citet{lamport94}.

%% If you have bib database file and want bibtex to generate the
%% bibitems, please use
%%
%%  \bibliographystyle{elsarticle-harv} 
%%  \bibliography{<your bibdatabase>}

%% else use the following coding to input the bibitems directly in the
%% TeX file.

%% Refer following link for more details about bibliography and citations.
%% https://en.wikibooks.org/wiki/LaTeX/Bibliography_Management

\begin{thebibliography}{00}

%% For authoryear reference style
%% \bibitem[Author(year)]{label}
%% Text of bibliographic item

\bibitem[Lamport(1994)]{lamport94}
  Leslie Lamport,
  \textit{\LaTeX: a document preparation system},
  Addison Wesley, Massachusetts,
  2nd edition,
  1994.

\end{thebibliography}
\end{document}

\endinput
%%
%% End of file `elsarticle-template-harv.tex'.



````

<a id="resource-791c6c9aed09c80a"></a>

### `assets/journals/elsarticle-template-num-names.tex`

<!-- embedded-resource: {"path":"assets/journals/elsarticle-template-num-names.tex","encoding":"utf-8","bytes":7715,"sha256":"3398ea7142f73559964bdfac2937ecd7635791033fb2f245c3e58038b25feac5"} -->
````latex

\documentclass[preprint,12pt]{elsarticle}

%% Use the option review to obtain double line spacing
%% \documentclass[preprint,review,12pt]{elsarticle}

%% Use the options 1p,twocolumn; 3p; 3p,twocolumn; 5p; or 5p,twocolumn
%% for a journal layout:
%% \documentclass[final,1p,times]{elsarticle}
%% \documentclass[final,1p,times,twocolumn]{elsarticle}
%% \documentclass[final,3p,times]{elsarticle}
%% \documentclass[final,3p,times,twocolumn]{elsarticle}
%% \documentclass[final,5p,times]{elsarticle}
%% \documentclass[final,5p,times,twocolumn]{elsarticle}

%% For including figures, graphicx.sty has been loaded in
%% elsarticle.cls. If you prefer to use the old commands
%% please give \usepackage{epsfig}

%% The amssymb package provides various useful mathematical symbols
\usepackage{amssymb}
%% The amsmath package provides various useful equation environments.
\usepackage{amsmath}
%% The amsthm package provides extended theorem environments
%% \usepackage{amsthm}

%% The lineno packages adds line numbers. Start line numbering with
%% \begin{linenumbers}, end it with \end{linenumbers}. Or switch it on
%% for the whole article with \linenumbers.
%% \usepackage{lineno}

\journal{Nuclear Physics B}

\begin{document}

\begin{frontmatter}

%% Title, authors and addresses

%% use the tnoteref command within \title for footnotes;
%% use the tnotetext command for theassociated footnote;
%% use the fnref command within \author or \affiliation for footnotes;
%% use the fntext command for theassociated footnote;
%% use the corref command within \author for corresponding author footnotes;
%% use the cortext command for theassociated footnote;
%% use the ead command for the email address,
%% and the form \ead[url] for the home page:
%% \title{Title\tnoteref{label1}}
%% \tnotetext[label1]{}
%% \author{Name\corref{cor1}\fnref{label2}}
%% \ead{email address}
%% \ead[url]{home page}
%% \fntext[label2]{}
%% \cortext[cor1]{}
%% \affiliation{organization={},
%%             addressline={},
%%             city={},
%%             postcode={},
%%             state={},
%%             country={}}
%% \fntext[label3]{}

\title{} %% Article title

%% use optional labels to link authors explicitly to addresses:
%% \author[label1,label2]{}
%% \affiliation[label1]{organization={},
%%             addressline={},
%%             city={},
%%             postcode={},
%%             state={},
%%             country={}}
%%
%% \affiliation[label2]{organization={},
%%             addressline={},
%%             city={},
%%             postcode={},
%%             state={},
%%             country={}}

\author{} %% Author name

%% Author affiliation
\affiliation{organization={},%Department and Organization
            addressline={}, 
            city={},
            postcode={}, 
            state={},
            country={}}

%% Abstract
\begin{abstract}
%% Text of abstract
Abstract text.
\end{abstract}

%%Graphical abstract
\begin{graphicalabstract}
%\includegraphics{grabs}
\end{graphicalabstract}

%%Research highlights
\begin{highlights}
\item Research highlight 1
\item Research highlight 2
\end{highlights}

%% Keywords
\begin{keyword}
%% keywords here, in the form: keyword \sep keyword

%% PACS codes here, in the form: \PACS code \sep code

%% MSC codes here, in the form: \MSC code \sep code
%% or \MSC[2008] code \sep code (2000 is the default)

\end{keyword}

\end{frontmatter}

%% Add \usepackage{lineno} before \begin{document} and uncomment 
%% following line to enable line numbers
%% \linenumbers

%% main text
%%

%% Use \section commands to start a section
\section{Example Section}
\label{sec1}
%% Labels are used to cross-reference an item using \ref command.

Section text. See Subsection \ref{subsec1}.

%% Use \subsection commands to start a subsection.
\subsection{Example Subsection}
\label{subsec1}

Subsection text.

%% Use \subsubsection, \paragraph, \subparagraph commands to 
%% start 3rd, 4th and 5th level sections.
%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Document_Structure#Sectioning_commands

\subsubsection{Mathematics}
%% Inline mathematics is tagged between $ symbols.
This is an example for the symbol $\alpha$ tagged as inline mathematics.

%% Displayed equations can be tagged using various environments. 
%% Single line equations can be tagged using the equation environment.
\begin{equation}
f(x) = (x+a)(x+b)
\end{equation}

%% Unnumbered equations are tagged using starred versions of the environment.
%% amsmath package needs to be loaded for the starred version of equation environment.
\begin{equation*}
f(x) = (x+a)(x+b)
\end{equation*}

%% align or eqnarray environments can be used for multi line equations.
%% & is used to mark alignment points in equations.
%% \\ is used to end a row in a multiline equation.
\begin{align}
 f(x) &= (x+a)(x+b) \\
      &= x^2 + (a+b)x + ab
\end{align}

\begin{eqnarray}
 f(x) &=& (x+a)(x+b) \nonumber\\ %% If equation numbering is not needed for a row use \nonumber.
      &=& x^2 + (a+b)x + ab
\end{eqnarray}

%% Unnumbered versions of align and eqnarray
\begin{align*}
 f(x) &= (x+a)(x+b) \\
      &= x^2 + (a+b)x + ab
\end{align*}

\begin{eqnarray*}
 f(x)&=& (x+a)(x+b) \\
     &=& x^2 + (a+b)x + ab
\end{eqnarray*}

%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Mathematics
%% https://en.wikibooks.org/wiki/LaTeX/Advanced_Mathematics

%% Use a table environment to create tables.
%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Tables
\begin{table}[t]%% placement specifier
%% Use tabular environment to tag the tabular data.
%% https://en.wikibooks.org/wiki/LaTeX/Tables#The_tabular_environment
\centering%% For centre alignment of tabular.
\begin{tabular}{l c r}%% Table column specifiers
%% Tabular cells are separated by &
  1 & 2 & 3 \\ %% A tabular row ends with \\
  4 & 5 & 6 \\
  7 & 8 & 9 \\
\end{tabular}
%% Use \caption command for table caption and label.
\caption{Table Caption}\label{fig1}
\end{table}


%% Use figure environment to create figures
%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Floats,_Figures_and_Captions
\begin{figure}[t]%% placement specifier
%% Use \includegraphics command to insert graphic files. Place graphics files in 
%% working directory.
\centering%% For centre alignment of image.
\includegraphics{example-image-a}
%% Use \caption command for figure caption and label.
\caption{Figure Caption}\label{fig1}
%% https://en.wikibooks.org/wiki/LaTeX/Importing_Graphics#Importing_external_graphics
\end{figure}


%% The Appendices part is started with the command \appendix;
%% appendix sections are then done as normal sections
\appendix
\section{Example Appendix Section}
\label{app1}

Appendix text.

%% For citations use: 
%%       \citet{<label>} ==> Lamport [21]
%%       \citep{<label>} ==> [21]
%%
Example citation, See \citet{lamport94}.

%% If you have bib database file and want bibtex to generate the
%% bibitems, please use
%%
%%  \bibliographystyle{elsarticle-num-names} 
%%  \bibliography{<your bibdatabase>}

%% else use the following coding to input the bibitems directly in the
%% TeX file.

%% Refer following link for more details about bibliography and citations.
%% https://en.wikibooks.org/wiki/LaTeX/Bibliography_Management

\begin{thebibliography}{00}

%% For authoryear reference style
%% \bibitem[Author(year)]{label}
%% Text of bibliographic item

\bibitem[Lamport(1994)]{lamport94}
  Leslie Lamport,
  \textit{\LaTeX: a document preparation system},
  Addison Wesley, Massachusetts,
  2nd edition,
  1994.

\end{thebibliography}
\end{document}

\endinput
%%
%% End of file `elsarticle-template-num-names.tex'.

````

<a id="resource-7084bbf229d94941"></a>

### `assets/journals/elsarticle-template-num.tex`

<!-- embedded-resource: {"path":"assets/journals/elsarticle-template-num.tex","encoding":"utf-8","bytes":7621,"sha256":"a8c81f4492c870ad90a49b2abac706fe273eaa65f317dc9c9e4fbf2d02608005"} -->
````latex
\documentclass[preprint,12pt]{elsarticle}

%% Use the option review to obtain double line spacing
%% \documentclass[authoryear,preprint,review,12pt]{elsarticle}

%% Use the options 1p,twocolumn; 3p; 3p,twocolumn; 5p; or 5p,twocolumn
%% for a journal layout:
%% \documentclass[final,1p,times]{elsarticle}
%% \documentclass[final,1p,times,twocolumn]{elsarticle}
%% \documentclass[final,3p,times]{elsarticle}
%% \documentclass[final,3p,times,twocolumn]{elsarticle}
%% \documentclass[final,5p,times]{elsarticle}
%% \documentclass[final,5p,times,twocolumn]{elsarticle}

%% For including figures, graphicx.sty has been loaded in
%% elsarticle.cls. If you prefer to use the old commands
%% please give \usepackage{epsfig}

%% The amssymb package provides various useful mathematical symbols
\usepackage{amssymb}
%% The amsmath package provides various useful equation environments.
\usepackage{amsmath}
%% The amsthm package provides extended theorem environments
%% \usepackage{amsthm}

%% The lineno packages adds line numbers. Start line numbering with
%% \begin{linenumbers}, end it with \end{linenumbers}. Or switch it on
%% for the whole article with \linenumbers.
%% \usepackage{lineno}

\journal{Nuclear Physics B}

\begin{document}

\begin{frontmatter}

%% Title, authors and addresses

%% use the tnoteref command within \title for footnotes;
%% use the tnotetext command for theassociated footnote;
%% use the fnref command within \author or \affiliation for footnotes;
%% use the fntext command for theassociated footnote;
%% use the corref command within \author for corresponding author footnotes;
%% use the cortext command for theassociated footnote;
%% use the ead command for the email address,
%% and the form \ead[url] for the home page:
%% \title{Title\tnoteref{label1}}
%% \tnotetext[label1]{}
%% \author{Name\corref{cor1}\fnref{label2}}
%% \ead{email address}
%% \ead[url]{home page}
%% \fntext[label2]{}
%% \cortext[cor1]{}
%% \affiliation{organization={},
%%             addressline={},
%%             city={},
%%             postcode={},
%%             state={},
%%             country={}}
%% \fntext[label3]{}

\title{}

%% use optional labels to link authors explicitly to addresses:
%% \author[label1,label2]{}
%% \affiliation[label1]{organization={},
%%             addressline={},
%%             city={},
%%             postcode={},
%%             state={},
%%             country={}}
%%
%% \affiliation[label2]{organization={},
%%             addressline={},
%%             city={},
%%             postcode={},
%%             state={},
%%             country={}}

\author{} %% Author name

%% Author affiliation
\affiliation{organization={},%Department and Organization
            addressline={}, 
            city={},
            postcode={}, 
            state={},
            country={}}

%% Abstract
\begin{abstract}
%% Text of abstract
Abstract text.
\end{abstract}

%%Graphical abstract
\begin{graphicalabstract}
%\includegraphics{grabs}
\end{graphicalabstract}

%%Research highlights
\begin{highlights}
\item Research highlight 1
\item Research highlight 2
\end{highlights}

%% Keywords
\begin{keyword}
%% keywords here, in the form: keyword \sep keyword

%% PACS codes here, in the form: \PACS code \sep code

%% MSC codes here, in the form: \MSC code \sep code
%% or \MSC[2008] code \sep code (2000 is the default)

\end{keyword}

\end{frontmatter}

%% Add \usepackage{lineno} before \begin{document} and uncomment 
%% following line to enable line numbers
%% \linenumbers

%% main text
%%

%% Use \section commands to start a section
\section{Example Section}
\label{sec1}
%% Labels are used to cross-reference an item using \ref command.

Section text. See Subsection \ref{subsec1}.

%% Use \subsection commands to start a subsection.
\subsection{Example Subsection}
\label{subsec1}

Subsection text.

%% Use \subsubsection, \paragraph, \subparagraph commands to 
%% start 3rd, 4th and 5th level sections.
%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Document_Structure#Sectioning_commands

\subsubsection{Mathematics}
%% Inline mathematics is tagged between $ symbols.
This is an example for the symbol $\alpha$ tagged as inline mathematics.

%% Displayed equations can be tagged using various environments. 
%% Single line equations can be tagged using the equation environment.
\begin{equation}
f(x) = (x+a)(x+b)
\end{equation}

%% Unnumbered equations are tagged using starred versions of the environment.
%% amsmath package needs to be loaded for the starred version of equation environment.
\begin{equation*}
f(x) = (x+a)(x+b)
\end{equation*}

%% align or eqnarray environments can be used for multi line equations.
%% & is used to mark alignment points in equations.
%% \\ is used to end a row in a multiline equation.
\begin{align}
 f(x) &= (x+a)(x+b) \\
      &= x^2 + (a+b)x + ab
\end{align}

\begin{eqnarray}
 f(x) &=& (x+a)(x+b) \nonumber\\ %% If equation numbering is not needed for a row use \nonumber.
      &=& x^2 + (a+b)x + ab
\end{eqnarray}

%% Unnumbered versions of align and eqnarray
\begin{align*}
 f(x) &= (x+a)(x+b) \\
      &= x^2 + (a+b)x + ab
\end{align*}

\begin{eqnarray*}
 f(x)&=& (x+a)(x+b) \\
     &=& x^2 + (a+b)x + ab
\end{eqnarray*}

%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Mathematics
%% https://en.wikibooks.org/wiki/LaTeX/Advanced_Mathematics

%% Use a table environment to create tables.
%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Tables
\begin{table}[t]%% placement specifier
%% Use tabular environment to tag the tabular data.
%% https://en.wikibooks.org/wiki/LaTeX/Tables#The_tabular_environment
\centering%% For centre alignment of tabular.
\begin{tabular}{l c r}%% Table column specifiers
%% Tabular cells are separated by &
  1 & 2 & 3 \\ %% A tabular row ends with \\
  4 & 5 & 6 \\
  7 & 8 & 9 \\
\end{tabular}
%% Use \caption command for table caption and label.
\caption{Table Caption}\label{fig1}
\end{table}


%% Use figure environment to create figures
%% Refer following link for more details.
%% https://en.wikibooks.org/wiki/LaTeX/Floats,_Figures_and_Captions
\begin{figure}[t]%% placement specifier
%% Use \includegraphics command to insert graphic files. Place graphics files in 
%% working directory.
\centering%% For centre alignment of image.
\includegraphics{example-image-a}
%% Use \caption command for figure caption and label.
\caption{Figure Caption}\label{fig1}
%% https://en.wikibooks.org/wiki/LaTeX/Importing_Graphics#Importing_external_graphics
\end{figure}


%% The Appendices part is started with the command \appendix;
%% appendix sections are then done as normal sections
\appendix
\section{Example Appendix Section}
\label{app1}

Appendix text.

%% For citations use: 
%%       \cite{<label>} ==> [1]

%%
Example citation, See \cite{lamport94}.

%% If you have bib database file and want bibtex to generate the
%% bibitems, please use
%%
%%  \bibliographystyle{elsarticle-num} 
%%  \bibliography{<your bibdatabase>}

%% else use the following coding to input the bibitems directly in the
%% TeX file.

%% Refer following link for more details about bibliography and citations.
%% https://en.wikibooks.org/wiki/LaTeX/Bibliography_Management

\begin{thebibliography}{00}

%% For numbered reference style
%% \bibitem{label}
%% Text of bibliographic item

\bibitem{lamport94}
  Leslie Lamport,
  \textit{\LaTeX: a document preparation system},
  Addison Wesley, Massachusetts,
  2nd edition,
  1994.

\end{thebibliography}
\end{document}

\endinput
%%
%% End of file `elsarticle-template-num.tex'.

````

<a id="resource-3f1e06b92e2b5869"></a>

### `assets/journals/nature_article.tex`

<!-- embedded-resource: {"path":"assets/journals/nature_article.tex","encoding":"utf-8","bytes":6661,"sha256":"57b6f7fc332c1ff596df1440ee8c9f36f9bb24b5257ce39187af9c1f2ed8d0e6"} -->
````latex
% Nature Journal Article Template
% Drafting aid for Nature; other Nature Portfolio journals differ
% Reviewed: 2026-10-01
% Generic writing scaffold, not an official Nature template.
% Check the exact journal, article type, and submission stage at:
% https://www.nature.com/nature/for-authors/initial-submission

\documentclass[12pt]{article}

% Packages
\usepackage[margin=2.5cm]{geometry}
\usepackage{times}
\usepackage{graphicx}
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{hyperref}
\usepackage{lineno}  % Line numbers for review
\usepackage[super]{natbib}  % Superscript citations

% Line numbering (required for submission)
\linenumbers

% Title and Authors
\title{Insert Your Title Here: Concise and Descriptive}

\author{
First Author\textsuperscript{1}, Second Author\textsuperscript{1,2}, Third Author\textsuperscript{2,*}
}

\date{}

\begin{document}

\maketitle

% Affiliations
\noindent
\textsuperscript{1}Department Name, Institution Name, City, State/Province, Postal Code, Country \\
\textsuperscript{2}Second Department/Institution \\
\textsuperscript{*}Correspondence: [email protected]

% Abstract
\begin{abstract}
\noindent
Write a referenced summary paragraph, ideally no more than 200 words, for a Nature Article. Summarize the actual findings, significance, and conclusions. The abstract should be self-contained and understandable without reading the full paper. Focus on what you did, what you found, and why it matters. Avoid jargon and abbreviations where possible.
\end{abstract}

% Main Text
\section*{Introduction}
% 2-3 paragraphs setting the context
Provide background on the research area, establish the importance of the problem, and identify the knowledge gap your work addresses. Nature papers should emphasize broad significance beyond a narrow specialty.

State your main research question or objective clearly.

Briefly preview your approach and key findings.

\section*{Results}
% Primary results section
% Organize by finding, not by experiment
% Reference figures/tables as you describe results

\subsection*{First major finding}
Describe your first key result. Reference Figure~\ref{fig:example} to support your findings.

\begin{figure}[ht]
\centering
% Include your figure here
% \includegraphics[width=0.7\textwidth]{figure1.pdf}
\caption{{\bf Figure title in bold.} Detailed figure caption explaining what is shown, experimental conditions, sample sizes (n), statistical tests, and significance levels. Panels should be labeled (a), (b), etc. if multiple panels are present.}
\label{fig:example}
\end{figure}

\subsection*{Second major finding}
Describe your second key result objectively, without interpretation.

\subsection*{Third major finding}
Describe additional results as needed.

\section*{Discussion}
% Interpret results, compare to literature, acknowledge limitations

\subsection*{Main findings and interpretation}
Summarize your key findings and explain their significance. How do they advance our understanding?

\subsection*{Comparison to previous work}
Compare and contrast your results with existing literature\cite{example2023}.

\subsection*{Implications}
Discuss the broader implications of your work for the field and beyond.

\subsection*{Limitations and future directions}
Honestly acknowledge limitations and suggest future research directions.

\section*{Conclusions}
Provide a concise conclusion summarizing the main take-home messages of your work.

\section*{Data availability}
State the actual repository/accession, supporting files, or justified restrictions. Follow required repository deposition rules; available-on-request is not a universal alternative.

\section*{Code availability}
If applicable, provide information on code availability (GitHub, Zenodo, etc.).

\section*{Acknowledgements}
Acknowledge non-author contributions accurately.

\section*{Funding}
State the actual funding sources and grant identifiers in the required separate funding statement.

\section*{Author contributions}
Describe the actual contributions of each author, for example study design, methods, investigation, analysis, and writing.

\section*{Competing interests}
Declare any financial or non-financial competing interests. If none, state "The authors declare no competing interests."

% References
% Optionally use a verified bibliography style and your real .bib file instead
% of the manual placeholder list below; do not enable both approaches.
% \bibliographystyle{naturemag}
% \bibliography{references}

% Alternatively, manually format references:
\begin{thebibliography}{99}

\bibitem{example2023}
Replace with the verified bibliographic record supporting the cited claim.

% Add more references as needed

\end{thebibliography}

% Figure Legends (if not included with figures)
\section*{Figure Legends}

\textbf{Figure 1 | Figure title.} Comprehensive figure legend describing all panels, experimental conditions, sample sizes, and statistical analyses.

\textbf{Figure 2 | Second figure title.} Another detailed legend.

\section*{Methods}
% Detailed methods allowing reproducibility
% Nature house organization places Methods after figure legends in the main file.
% Confirm the current submission-stage organization.

\subsection*{Experimental design}
Describe overall experimental design, including controls.

\subsection*{Sample preparation}
Detail procedures for sample collection, preparation, and handling.

\subsection*{Data collection}
Describe instrumentation, measurement procedures, and data collection protocols.

\subsection*{Data analysis}
Explain analytical methods, statistical tests, and software used. State sample sizes, replication, and significance thresholds.

\subsection*{Ethical approval}
Include relevant ethical approval statements (human subjects, animal use, biosafety).

% Extended Data Figures (optional)
\section*{Extended Data}

\textbf{Extended Data Figure 1 | Supplementary data title.} Description of supplementary figure supporting main findings.

\end{document}

% Notes for Authors:
% 1. Exact length depends on article type and stage; published-layout examples are not a universal word cap
% 2. Use superscript numbered citations (1, 2, 3)
% 3. Use the current figure guide at final physical size; retain editable artwork
% 4. Nature encourages combined text/figures for initial review; production differs
% 5. Follow the current stage-specific spacing instructions
% 6. Include line numbers using \linenumbers
% 7. Follow Nature's specific author guidelines for your target journal
% 8. Methods section can be quite detailed and placed after main text
% 9. Check word limits and specific requirements for your Nature family journal


````

<a id="resource-f49ac7514ef563b1"></a>

### `assets/journals/neurips_article.tex`

<!-- embedded-resource: {"path":"assets/journals/neurips_article.tex","encoding":"utf-8","bytes":9685,"sha256":"10f5bbc3259ef3a9e56563941ef26253314bccde77adac8f690603e77eca7ea8"} -->
````latex
% NeurIPS Conference Paper Template
% For submission to Neural Information Processing Systems (NeurIPS)
% Reviewed: 2026-10-01
% Note: Download the complete official NeurIPS 2026 package from:
% https://neurips.cc/Conferences/2026/CallForPapers

\documentclass{article}

% Required package from the official NeurIPS 2026 author kit
\usepackage{neurips_2026}

% Recommended packages
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{amsthm}
\usepackage{graphicx}
\usepackage{algorithm}
\usepackage{algorithmic}
\usepackage{hyperref}
\usepackage{url}
\usepackage{booktabs}  % For better tables
\usepackage{multirow}
\usepackage{microtype}  % Improved typography
\usepackage{xcolor}  % Required by the NeurIPS Paper Checklist

% Theorems, lemmas, etc.
\newtheorem{theorem}{Theorem}
\newtheorem{lemma}{Lemma}
\newtheorem{proposition}{Proposition}
\newtheorem{corollary}{Corollary}
\newtheorem{definition}{Definition}

% Title and Authors
\title{Your Paper Title: Concise and Descriptive \\ (Maximum Two Lines)}

% Authors - ANONYMIZED for initial submission
% For initial submission (double-blind review):
\author{
  Anonymous Authors \\
  Anonymous Institution(s) \\
}

% For camera-ready version (after acceptance):
% \author{
%   First Author \\
%   Department of Computer Science \\
%   University Name \\
%   City, State, Postal Code \\
%   \texttt{first.author@university.edu} \\
%   \And
%   Second Author \\
%   Company/Institution Name \\
%   Address \\
%   \texttt{second.author@company.com} \\
%   \And
%   Third Author \\
%   Institution \\
%   \texttt{third.author@institution.edu}
% }

\begin{document}

\maketitle

\begin{abstract}
Write a concise one-paragraph abstract under the current portal instructions summarizing your contributions. The abstract should clearly state: (1) the problem you address, (2) your approach/method, (3) key results/findings, and (4) significance/implications. Make it accessible to a broad machine learning audience.
\end{abstract}

\section{Introduction}
\label{sec:introduction}

Introduce the problem you're addressing and its significance in machine learning or AI. Motivate why this problem is important and challenging.

\subsection{Background and Motivation}
Provide necessary background for understanding your work. Explain the gap in current methods or knowledge.

\subsection{Contributions}
State the actual contributions. This optional list is a drafting aid, not a required section or quota:
\begin{itemize}
    \item {[Contribution and supporting evidence.]}
    \item {[Additional contribution, if supported.]}
    \item {[Scope and limitations of the contribution.]}
\end{itemize}

\subsection{Paper Organization}
Briefly describe the structure of the remainder of the paper.

\section{Related Work}
\label{sec:related}

Discuss relevant prior work and how your work differs. Organize by themes or approaches rather than chronologically. Be fair and accurate in describing others' work.

Cite key papers \cite{lecun2015deep, vaswani2017attention, devlin2019bert} and explain how your work builds upon or differs from them.

\section{Problem Formulation}
\label{sec:problem}

Formally define the problem you're solving. Include mathematical notation and definitions.

\subsection{Notation}
Define your notation clearly. For example:
\begin{itemize}
    \item $\mathcal{X}$: input space
    \item $\mathcal{Y}$: output space
    \item $f: \mathcal{X} \rightarrow \mathcal{Y}$: function to learn
    \item $\mathcal{D} = \{(x_i, y_i)\}_{i=1}^n$: training dataset
\end{itemize}

\subsection{Objective}
State your learning objective formally, e.g.:
\begin{equation}
\min_{\theta} \mathbb{E}_{(x,y) \sim \mathcal{D}} \left[ \mathcal{L}(f_\theta(x), y) \right]
\end{equation}
where $\mathcal{L}$ is the loss function and $\theta$ are model parameters.

\section{Method}
\label{sec:method}

Adapt these illustrative method and experiment sections to the actual contribution; theoretical and other paper types need different evidence.

\subsection{Model Architecture}
Describe the architecture of your model with sufficient detail for reproduction. Include figures if helpful.

\begin{figure}[t]
\centering
% \includegraphics[width=0.8\textwidth]{architecture.pdf}
\caption{Model architecture diagram. Describe the key components and data flow. Use colorblind-safe colors.}
\label{fig:architecture}
\end{figure}

\subsection{Training Procedure}
If relevant, describe the actual training procedure. The following unexecuted SGD pseudocode is illustrative only, not evidence of a trained model:
\begin{algorithm}[t]
\caption{Training Algorithm}
\label{alg:training}
\begin{algorithmic}[1]
\STATE \textbf{Input:} Training data $\mathcal{D}$, learning rate $\alpha$
\STATE \textbf{Output:} Trained parameters $\theta$
\STATE Initialize $\theta$ randomly
\FOR{epoch $= 1$ to $T$}
    \FOR{batch $(x, y)$ in $\mathcal{D}$}
        \STATE Compute loss: $\mathcal{L} = \mathcal{L}(f_\theta(x), y)$
        \STATE Update: $\theta \leftarrow \theta - \alpha \nabla_\theta \mathcal{L}$
    \ENDFOR
\ENDFOR
\RETURN $\theta$
\end{algorithmic}
\end{algorithm}

\subsection{Key Components}
Describe key technical innovations or components in detail.

\section{Theoretical Analysis}
\label{sec:theory}

If applicable, provide theoretical analysis of your method.

\begin{theorem}
\label{thm:main}
State your main theoretical result here.
\end{theorem}

\begin{proof}
Provide proof or sketch of proof. Full proofs can go in the appendix.
\end{proof}

\section{Experiments}
\label{sec:experiments}

Describe your experimental setup and results.

\subsection{Experimental Setup}
\textbf{Datasets:} Describe datasets used (e.g., ImageNet, CIFAR-10, etc.).

\textbf{Baselines:} List baseline methods for comparison.

\textbf{Implementation Details:} Provide implementation details including hyperparameters, hardware, training time.

\textbf{Evaluation Metrics:} Define metrics used (accuracy, F1, AUC, etc.).

\subsection{Main Results}
Present your main experimental results.

\begin{table}[t]
\centering
\caption{Illustrative layout only. Replace every numeric cell with actual results and specify the number of independent runs and the meaning of uncertainty. Bold should identify the prespecified comparison criterion.}
\label{tab:main_results}
\begin{tabular}{lcccc}
\toprule
Method & Dataset 1 & Dataset 2 & Dataset 3 & Average \\
\midrule
Baseline 1 & $85.3 \pm 0.5$ & $72.1 \pm 0.8$ & $90.2 \pm 0.3$ & 82.5 \\
Baseline 2 & $87.2 \pm 0.4$ & $74.5 \pm 0.6$ & $91.1 \pm 0.5$ & 84.3 \\
\textbf{Our Method} & $\mathbf{91.7 \pm 0.3}$ & $\mathbf{79.8 \pm 0.5}$ & $\mathbf{94.3 \pm 0.2}$ & \textbf{88.6} \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Ablation Studies}
When component-effect claims warrant ablations, report fair controlled comparisons and relevant interactions.

\subsection{Analysis}
Provide deeper analysis of results, failure cases, limitations, etc.

\section{Discussion}
\label{sec:discussion}

Discuss your findings, limitations, and broader implications.

\subsection{Limitations}
Honestly acknowledge limitations of your work.

\subsection{Broader Impacts}
Discuss potential positive and negative societal impacts when relevant. NeurIPS 2026
does not require a separately titled Broader Impacts section; ensure the required
Paper Checklist points to the relevant discussion.

\section{Conclusion}
\label{sec:conclusion}

Summarize your main contributions and findings. Suggest future research directions.

% The official ack environment hides acknowledgments in submission mode.
\begin{ack}
Thank collaborators, funding sources (with grant numbers), and compute resources.
\end{ack}

% References
\bibliographystyle{plainnat}  % or other NeurIPS-compatible style
\bibliography{references}  % Your .bib file

% Appendix (optional, unlimited pages)
\appendix

\section{Additional Proofs}
\label{app:proofs}

Provide full proofs of theorems here.

\section{Additional Experimental Results}
\label{app:experiments}

Include additional experiments, more ablations, qualitative results, etc.

\section{Hyperparameters}
\label{app:hyperparameters}

List all hyperparameters used in experiments for reproducibility.

\begin{table}[h]
\centering
\caption{Illustrative hyperparameter fields; replace with the actual configuration}
\begin{tabular}{ll}
\toprule
Hyperparameter & Value \\
\midrule
Learning rate & [value] \\
Batch size & [value] \\
Optimizer & [optimizer] \\
Weight decay & [value] \\
Epochs & [value] \\
\bottomrule
\end{tabular}
\end{table}

\section{Code and Data}
\label{app:code}

Provide links to code repository (anonymized for review, e.g., anonymous GitHub):
\begin{itemize}
    \item Code: [verified permitted anonymous artifact or repository]
    \item Data: [actual access conditions and repository/accession, if applicable]
\end{itemize}

% Required for NeurIPS 2026. Keep checklist.tex from the official author kit.
\input{checklist}

\end{document}

% Notes for Authors:
% 1. Main content: 9 pages maximum, including figures
% 2. References, checklist, and optional technical appendices are excluded.
%    Omit acknowledgments during review; camera-ready main content permits 10 pages.
% 3. Appendices are optional reading for reviewers
% 4. Omit final and preprint options for the anonymized initial submission
% 5. Keep the complete required NeurIPS Paper Checklist
% 6. Anonymize submitted code, data, links, and supplementary material
% 7. Use the complete official NeurIPS 2026 package; do not rename an old style
% 8. Do not override formatting enforced by the style file
% 9. Use accessible, color-independent figures
% 10. Recheck the Call for Papers and Main Track Handbook before submission


````

<a id="resource-fc851984fce5bd7d"></a>

### `assets/journals/plos_one.tex`

<!-- embedded-resource: {"path":"assets/journals/plos_one.tex","encoding":"utf-8","bytes":12169,"sha256":"6dbecd4786ae01155e7bb163d416719efaea733a17943a36bb392ce277f11a5e"} -->
````latex
% PLOS ONE Article Template
% PLOS ONE drafting scaffold; other PLOS journals have independent instructions
% Reviewed: 2026-10-01
% Drafting scaffold, not the official PLOS LaTeX package.
% Check https://journals.plos.org/plosone/s/submission-guidelines
% and the current journal-specific LaTeX package before submission.

\documentclass[10pt,letterpaper]{article}

% Packages
\usepackage[top=0.85in,left=2.75in,footskip=0.75in]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{changepage}
\usepackage[utf8]{inputenc}
\usepackage{textcomp,marvosym}
\usepackage{cite}
\usepackage{nameref,hyperref}
\usepackage[right]{lineno}
\usepackage{microtype}
\usepackage{graphicx}
\usepackage[table]{xcolor}
\usepackage{array}
\usepackage{authblk}
\usepackage{setspace}
\doublespacing

% Line numbering
\linenumbers

% Set up authblk for PLOS format
\renewcommand\Authfont{\fontsize{12}{14}\selectfont}
\renewcommand\Affilfont{\fontsize{9}{11}\selectfont}

% Title
\title{Your Article Title Here: Concise and Descriptive}

% Authors and Affiliations
\author[1]{First Author}
\author[1,2]{Second Author}
\author[2,$\dagger$]{Third Author}

\affil[1]{Department of Biology, University Name, City, State, Country}
\affil[2]{Institute of Research, Institution Name, City, Country}

% Corresponding author
\affil[$\dagger$]{Corresponding author. E-mail: [email protected]}

\date{}

\begin{document}

\maketitle

% Abstract
\begin{abstract}
\noindent
Write an abstract of no more than 300 words; use the study-type structure required by the current instructions. The abstract should be accessible to a broad readership and should clearly state: (1) background/rationale, (2) objectives, (3) methods, (4) principal findings with key data, and (5) conclusions and significance. Do not include citations in the abstract.
\end{abstract}

% Introduction
\section*{Introduction}

Provide background and context for your study. The introduction should:
\begin{itemize}
    \item Present the rationale for your study
    \item Clearly state what is currently known about the topic
    \item Identify the knowledge gap your study addresses
    \item State your research objectives or hypotheses
    \item Explain the significance of the research
\end{itemize}

Review relevant literature \cite{smith2023,jones2022}, setting your work in context.

State your main research question or objective at the end of the introduction.

% Materials and Methods
\section*{Materials and Methods}

Provide sufficient detail to allow reproduction of your work.

\subsection*{Study Design}
Describe the overall study design (e.g., prospective cohort, randomized controlled trial, observational study, etc.).

\subsection*{Participants/Samples}
Describe your study population, sample collection, or experimental subjects:
\begin{itemize}
    \item Sample size and how it was determined (power analysis)
    \item Inclusion and exclusion criteria
    \item Demographic information
    \item For animal studies: species, strain, age, sex, housing conditions
\end{itemize}

\subsection*{Procedures}
Detail all experimental procedures, measurements, and interventions. Include:
\begin{itemize}
    \item Equipment and reagents (with manufacturer, catalog numbers)
    \item Protocols and procedures (step-by-step if novel)
    \item Controls used
    \item Blinding and randomization (if applicable)
\end{itemize}

\subsection*{Data Collection}
Describe how data were collected, including instruments, assays, and measurements.

\subsection*{Statistical Analysis}
Clearly describe statistical methods used:
\begin{itemize}
    \item Software and version actually used, including package versions
    \item Statistical tests performed (e.g., t-tests, ANOVA, regression)
    \item Significance level ($\alpha$, typically 0.05)
    \item Corrections for multiple testing
    \item Sample size justification
\end{itemize}

\subsection*{Ethical Approval}
Include relevant ethical approval statements:
\begin{itemize}
    \item Human subjects: IRB approval, protocol number, consent procedures
    \item Animal research: IACUC approval, protocol number, welfare considerations
    \item Field studies: Permits and permissions
\end{itemize}

Example: "This study was approved by the Institutional Review Board of University Name (Protocol [actual approval identifier]). All participants provided written informed consent."

% Results
\section*{Results}

Present your findings in a logical sequence. Refer to figures and tables as you describe results. Do not interpret results in this section (save for Discussion).

\subsection*{First Major Finding}
Describe your first key result. Statistical results should include effect sizes and confidence intervals in addition to p-values.

As shown in Figure~\ref{fig:results1}, [report the actual estimate, uncertainty, denominators, and analysis].

\begin{figure}[!ht]
\centering
% \includegraphics[width=0.75\textwidth]{figure1.png}
\caption{{\bf Figure 1. Title of first figure.}
Detailed figure legend describing what is shown. Include: (A) Description of panel A. (B) Description of panel B. Sample sizes (n), error bars represent [SD, SEM, 95\% CI], and statistical significance indicated by asterisks (* p < 0.05, ** p < 0.01, *** p < 0.001). Statistical test used should be stated.}
\label{fig:results1}
\end{figure}

\subsection*{Second Major Finding}
Describe your second key result, referencing Table~\ref{tab:results1}.

\begin{table}[!ht]
\centering
\caption{{\bf Table 1. Title of table.}}
\label{tab:results1}
\begin{tabular}{lccc}
\hline
\textbf{Condition} & \textbf{Measurement 1} & \textbf{Measurement 2} & \textbf{p-value} \\
\hline
Control & [estimate] & [estimate] & -- \\
Treatment A & [estimate] & [estimate] & [result] \\
Treatment B & [estimate] & [estimate] & [result] \\
\hline
\end{tabular}
\begin{flushleft}
Define estimates, uncertainty, sample sizes, experimental units, and actual statistical comparisons. These cells are placeholders, not data.
\end{flushleft}
\end{table}

\subsection*{Additional Results}
Present additional findings as needed.

% Discussion
\section*{Discussion}

Interpret your results and place them in the context of existing literature.

\subsection*{Principal Findings}
Summarize your main findings concisely.

\subsection*{Interpretation}
Interpret your findings and explain their significance. How do they advance understanding of the topic? Compare and contrast with previous studies \cite{brown2021,williams2020}.

\subsection*{Strengths and Limitations}
Replace the prompts below with demonstrated strengths and limitations. Sample size alone does not establish adequate power, and PLOS ONE does not require a claim of novelty:

\textbf{Strengths:}
\begin{itemize}
    \item {[Actual design or precision advantage, with supporting evidence.]}
    \item {[What the implemented controls establish.]}
    \item {[Other supported methodological strength.]}
\end{itemize}

\textbf{Limitations:}
\begin{itemize}
    \item {[Study-design limitations on interpretation.]}
    \item {[Population or setting limiting generalizability.]}
    \item {[Relevant residual confounding or other uncertainty.]}
\end{itemize}

\subsection*{Implications}
Discuss the practical or theoretical implications of your findings.

\subsection*{Future Directions}
Suggest directions for future research.

% Conclusions
\section*{Conclusions}

Provide a concise conclusion summarizing the main findings and their significance. Avoid repeating the abstract.

% Acknowledgments
\section*{Acknowledgments}

Acknowledge individuals who contributed but do not meet authorship criteria, technical assistance, and writing assistance. Example: "We thank Dr. Jane Doe for technical assistance with microscopy and Dr. John Smith for helpful discussions."

% References
\section*{References}

% Using BibTeX
% To use BibTeX, obtain the style from the current official PLOS package and
% replace the manual placeholder bibliography below. Do not enable both.
% \bibliographystyle{plos2015}
% \bibliography{references}

% Or manually formatted (Vancouver style, numbered):
\begin{thebibliography}{99}

\bibitem{smith2023}
Replace with the verified source for the cited claim.

\bibitem{jones2022}
Replace with the verified source for the cited claim.

\bibitem{brown2021}
Replace with the verified source for the cited claim.

\bibitem{williams2020}
Replace with the verified source for the cited claim.

\end{thebibliography}

% Supporting Information
\section*{Supporting Information}

List all supporting information files (captions provided separately during submission):

\paragraph{S1 Fig.}
\textbf{Title of supplementary figure 1.} Brief description.

\paragraph{S2 Fig.}
\textbf{Title of supplementary figure 2.} Brief description.

\paragraph{S1 Table.}
\textbf{Title of supplementary table 1.} Brief description.

\paragraph{S1 Dataset.}
\textbf{Raw data.} Complete dataset used in analysis (CSV format).

\paragraph{S1 File.}
\textbf{Supplementary methods.} Additional methodological details.

% Author Contributions (CRediT taxonomy recommended)
\section*{Author Contributions}

Use CRediT (Contributor Roles Taxonomy):
\begin{itemize}
    \item \textbf{Conceptualization:} FA, SA
    \item \textbf{Data curation:} FA
    \item \textbf{Formal analysis:} FA, SA
    \item \textbf{Funding acquisition:} TA
    \item \textbf{Investigation:} FA, SA
    \item \textbf{Methodology:} FA, SA, TA
    \item \textbf{Project administration:} TA
    \item \textbf{Resources:} TA
    \item \textbf{Software:} FA
    \item \textbf{Supervision:} TA
    \item \textbf{Validation:} FA, SA
    \item \textbf{Visualization:} FA
    \item \textbf{Writing – original draft:} FA
    \item \textbf{Writing – review \& editing:} FA, SA, TA
\end{itemize}

(FA = First Author, SA = Second Author, TA = Third Author)

% Data Availability Statement (REQUIRED)
\section*{Data Availability}

Choose one of the following:

\textbf{Option 1 (Public repository):} 
All data are available in the [repository name] repository at [URL/DOI].

\textbf{Option 2 (Supporting Information):}
All relevant data are within the paper and its Supporting Information files.

\textbf{Option 3 (Justified restricted access):}
For ethical or legal restrictions allowed by the PLOS data policy, state the specific reason. Data are available from the [independent institutional contact or access committee] (contact via [email]) for researchers who meet the criteria for access to confidential data.

\textbf{Option 4 (Third-party):}
Data are available from [third party] (contact: [details]) for researchers who meet criteria for access.

% Funding Statement (REQUIRED)
\section*{Funding}

State all funding sources including grant numbers. If no funding, state "The authors received no specific funding for this work."

Example: "This work was supported by the National Science Foundation (NSF) [actual award number and recipient] and the National Institutes of Health (NIH) [actual award number and recipient]. The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."

% Competing Interests (REQUIRED)
\section*{Competing Interests}

Declare any financial or non-financial competing interests. If none, state: "The authors have declared that no competing interests exist."

If competing interests exist, declare them explicitly: "Author TA is a consultant for Company X. This does not alter our adherence to PLOS ONE policies on sharing data and materials."

\end{document}

% Notes for Authors:
% 1. PLOS ONE has no length limit - be concise but thorough
% 2. Use Vancouver style for citations [1], [2], [3]
% 3. Check current PLOS figure instructions: https://journals.plos.org/plosone/s/figures
% 4. A data availability statement is required; follow PLOS policy for justified access restrictions
% 5. Include line numbers for review
% 6. PLOS ONE focuses on scientific rigor, not novelty or impact
% 7. Include the required reporting checklist for the actual study type
% 8. Ethical approval required for human/animal studies
% 9. All authors must agree to submission
% 10. Submit via PLOS online submission system


````

<a id="resource-2a7dd4b2e05e848e"></a>

### `assets/posters/beamerposter_academic.tex`

<!-- embedded-resource: {"path":"assets/posters/beamerposter_academic.tex","encoding":"utf-8","bytes":4921,"sha256":"721558f66dd60e6d0711a361b4b5fc3ae141eda989d6b744d008951b8cb15194"} -->
````latex
% Academic poster writing scaffold; not an event-issued template.
% Reviewed: 2026-10-01. Confirm physical dimensions and export rules with the event.
% Compile: pdflatex -no-shell-escape beamerposter_academic.tex
\documentclass[final]{beamer}
% Custom width/height values use centimetres. Do not resize after setting type.
\usepackage[size=a0,scale=1.24,orientation=portrait]{beamerposter}
\usepackage[utf8]{inputenc}
\usepackage{graphicx,booktabs}
\usepackage{qrcode}
\usetheme{default}
\definecolor{OIdarkblue}{RGB}{0,114,178}
\definecolor{OIvermillion}{RGB}{213,94,0}
\setbeamercolor{headline}{fg=white,bg=OIdarkblue}
\setbeamercolor{block title}{fg=white,bg=OIdarkblue}
\setbeamercolor{block body}{fg=black,bg=white}
\setbeamercolor{block alerted title}{fg=white,bg=OIvermillion}
\setbeamercolor{block alerted body}{fg=black,bg=white}
\setbeamerfont{title}{size=\VeryHuge,series=\bfseries}
\setbeamerfont{author}{size=\Large}
\setbeamerfont{institute}{size=\large}
\setbeamerfont{block title}{size=\Large,series=\bfseries}
\setbeamerfont{block body}{size=\normalsize}
\setbeamertemplate{navigation symbols}{}
\setbeamertemplate{footline}{}

\title{Your Research Title Here: A Concise and Descriptive Title}
\author{First Author\inst{1}, Second Author\inst{1,2}, Third Author\inst{2}}
\institute[shortinst]{%
\inst{1} Department of Science, University Name, City, State, Country\\
\inst{2} Institute of Research, Institution Name, City, Country}

\begin{document}
\begin{frame}[t]
% Explicit title area: merely declaring \title does not display it in a frame.
\begin{beamercolorbox}[wd=\textwidth,sep=1.4cm,center]{headline}
{\usebeamerfont{title}\inserttitle\par}
\vspace{1cm}
{\usebeamerfont{author}\insertauthor\par}
\vspace{0.6cm}
{\usebeamerfont{institute}\insertinstitute\par}
\end{beamercolorbox}
\vspace{1.5cm}

\begin{columns}[t,onlytextwidth]
\begin{column}{.48\textwidth}
\begin{block}{Research question}
[State the scientific question and why resolving it matters.]
\vspace{0.6cm}
\begin{itemize}
\item \textbf{Established evidence:} [Relevant verified background.]
\item \textbf{Gap:} [What remains unresolved.]
\item \textbf{Objective:} [The specific question tested here.]
\end{itemize}
\end{block}
\vspace{1cm}

\begin{block}{Methods}
\begin{itemize}
\item \textbf{Design and units:} [Design, sampling frame, and independent experimental units.]
\item \textbf{Samples:} [Actual sample sizes, exclusions, and relevant characteristics.]
\item \textbf{Measurements:} [Intervention, comparator, outcomes, and timing.]
\item \textbf{Analysis:} [Estimand, model, uncertainty, missing-data handling, and software versions actually used.]
\end{itemize}
\vspace{1cm}
\centering
\fbox{\parbox[c][12cm][c]{.88\linewidth}{\centering
Replace with a labelled study-design diagram.\\[0.8cm]
Show the actual sampling, measurement, and analysis sequence.}}
\end{block}
\vspace{1cm}

\begin{block}{Evidence and limitations}
[Explain controls, sensitivity checks, and the assumptions needed to interpret the result.]
\vspace{0.6cm}
\begin{itemize}
\item {[Principal source of uncertainty or bias.]}
\item {[Boundary on generalization or causal interpretation.]}
\item {[What the present evidence cannot establish.]}
\end{itemize}
\end{block}
\end{column}

\begin{column}{.48\textwidth}
\begin{block}{Main result}
[Write one conclusion supported by the displayed data.]
\vspace{1cm}
\centering
% Replace the framed placeholder with an actual figure, for example:
% \includegraphics[width=.95\linewidth]{figure1.pdf}
\fbox{\parbox[c][20cm][c]{.88\linewidth}{\centering
Insert the main data figure.\\[0.8cm]
Label quantities, units, group sizes, and uncertainty.\\[0.8cm]
Use redundant labels or shapes so color is not the only cue.}}\par
\vspace{0.7cm}
\raggedright
\noindent\textbf{Figure 1.} [Describe the actual comparison. Define the uncertainty bars,
independent sample size, and any statistical annotations. No results are supplied
by this scaffold.]
\end{block}
\vspace{1cm}

\begin{alertblock}{Take-home message}
[State what was learned, with the scope and uncertainty warranted by the study.]
\end{alertblock}
\vspace{1cm}

\begin{block}{References, acknowledgments, and access}
[Add essential verified references, funding, disclosures, and contributor credits.]\par
\vspace{1cm}
\textbf{Contact:} [email protected]\\
\textbf{Paper or materials:} [Short, verified public URL or access instructions.]
% Optional QR: replace example.invalid with the intended permitted destination,
% then enable and test the code on the final exported PDF and a printed crop.
% \qrcode[height=7cm]{https://example.invalid/replace-before-use}
\end{block}
\end{column}
\end{columns}
\end{frame}
\end{document}

% Inspect a full-size printed crop for text and figure readability.
% Confirm PDF page dimensions, embedded fonts, QR destination, and print profile.
% A compilation pass is not proof of accessibility or event compliance.

````

<a id="resource-8d2381017a3b36b1"></a>

### `references/cell_press_style.md`

<!-- embedded-resource: {"path":"references/cell_press_style.md","encoding":"utf-8","bytes":6090,"sha256":"f8f30f312b2c098d9c5fc0b0cc2ab93e44c5d1f511c314171c193bd42ce2905e"} -->
````markdown
# Cell Press Writing Style

**Reviewed: 2026-10-01.** The verified requirements below concern **Cell**;
Neuron, Immunity, Molecular Cell, Developmental Cell, Cell Reports, and other
Cell Press journals have their own article types and instructions.

## Official sources and stage

- [Cell author hub](https://www.cell.com/cell/authors)
- [Revision instructions](https://www.cell.com/cell/information-for-authors/revise-manuscript)
- [Final submission](https://www.cell.com/cell/information-for-authors/final-submission)
- [Key Resources Table author tool](https://star-methods.com/)

The author hub separates initial submission, revision, and final production.
Do not impose all production files on a format-flexible first submission.
The Cell revision and final pages were extracted in full during this review.

## Summary, Highlights, and eTOC

| Element | Cell instruction | Drafting approach |
|---|---|---|
| Summary | One paragraph, at most 150 words, no citations | Context, question, principal findings, bounded significance |
| Highlights | Up to four; each at most 85 characters including spaces | One independently understandable finding per bullet |
| eTOC / In Brief | At most 50 words, two sentences, third person | Explain the finding and its relevance to non-specialists |

“In Brief” and eTOC are names for the same short summary in the current Cell
instructions. Do not manufacture a separate one-sentence requirement or a
30-word minimum. Count actual text, not approximate visual line length.

Avoid unsupported priority claims such as “first” and “novel.” The Summary
should stand alone without abbreviations the reader cannot interpret.
Illustrative, unexecuted templates are in `assets/examples/cell_summary_example.md`
(relative to the skill root); they contain placeholders, not reported experiments.

## Graphical abstract

Use the current final-file checklist and graphical-abstract instructions linked
by the target journal. Show the evidence-supported relationship or mechanism,
identify uncertainty, and ensure labels remain readable when reduced. Do not
imply whole-organism rejuvenation from a cellular assay. The current [Cell final-file checklist](https://www.cell.com/pb-assets/journals/EM/MasterFFCs/CELLFFC-1790092533770.pdf) specifies a 1200 × 1200 pixel graphical abstract at 300 dpi, supplied as TIFF, PDF, or JPG. This Cell final-submission requirement is not a publisher-wide rule; follow the current checklist linked by the target journal.

## Writing the scientific narrative

Cell readers span biological specialties. Define specialized terms even when
technical methods matter to the argument. A useful sequence is:

1. Establish the biological question and the specific evidence gap.
2. State the tested hypothesis or research objective.
3. Organize Results by supported finding, with figures and controls tied to claims.
4. Explain which results discriminate among mechanisms and which remain correlational.
5. Discuss alternative explanations and a specific Limitations of the Study section.

Choose section length and figure count to fit the actual study and article type.
There is no universal five-to-eight-section, six-to-eight-figure, or animal-study
requirement across Cell Press. Computational, observational, and methods studies
need evidence appropriate to their claims, not an unrelated in vivo experiment.

## Methods and resources

Cell requires STAR Methods for revision and acceptance. Use the official article
template for section order. Keep Resource Availability with its Lead Contact,
Materials Availability, and Data and Code Availability subsections, and follow
current instructions for the Key Resources Table and STAR Methods.

The Key Resources Table identifies resources essential to reproduction; it is
not an inventory of every standard buffer. Record verified supplier identifiers,
RRIDs where required, software versions, and data accessions. Do not copy example
catalogue numbers as if they identified a real reagent. Resources in the table
must also be described in the methods.

For quantitative results, report the experimental unit, biological/technical
replicates, exclusions, analysis, uncertainty, and multiple-comparison handling.
Hundreds of cells from three cultures do not establish hundreds of independent
biological replicates. State what error bars represent.

## Figures and legends

Use uppercase panel letters (A, B, C) for the Cell convention, and check the exact
journal's final artwork guide. Legends should define conditions, sample sizes,
scale bars, estimands, uncertainty, and statistical methods. Keep supplementary
figures identified according to Cell's supplemental-information instructions;
Nature's “Extended Data” convention is not a general Cell convention.

Do not infer image resolution or physical dimensions from a remembered pixel
count. Check the production guide at the intended display size.

## References and declarations

Current Cell uses sequential reference numbers and superscript in-text citations.
The legacy author-year recommendation is obsolete. Generate the selected current
Cell reference style with a reference manager and verify each record against its
source. Preserve accurate publication status and use the published version when
it supersedes a preprint.

Check Resource Availability, author contributions, interests, funding,
Limitations of the Study, and applicable AI-use declarations. A declaration is
not a substitute for accuracy, authorship responsibility, or journal permission.
Use CRediT if appropriate; do not infer author roles from author order.

## Final review

- Confirm the exact journal, article type, and submission stage.
- Check Summary, Highlights, and eTOC limits separately.
- Compare figure files and editable tables with the final-file checklist.
- Confirm each mechanistic claim has evidence and appropriate controls.
- Check resource identifiers and data/code access conditions.
- Use numbered citations and the journal's current style.
- Review the compiled submission preview and every supplementary file.

````

<a id="resource-754a078c82c32a9e"></a>

### `references/conferences_formatting.md`

<!-- embedded-resource: {"path":"references/conferences_formatting.md","encoding":"utf-8","bytes":8879,"sha256":"3babe847025e4d4eb4f469119739031ea9709ad48936150177eb941130d08ae7"} -->
````markdown
# Conference Formatting Requirements

Current-year conference rules change independently by track. Use this guide to find the authoritative source and to understand the scope of the rule; do not carry a page limit or style file into another year.

**Reviewed:** 2026-10-01

## How to Use This Guide

For every submission, record:

1. conference year and track;
2. initial, rebuttal, or camera-ready stage;
3. official author-instruction URL and date checked;
4. page-limit scope, including references and appendices;
5. anonymity and external-link policy; and
6. exact official template package.

Official instructions and files override every summary below.

## Verified 2026 ML and Vision Snapshots

### NeurIPS 2026 — Main Track

**Official sources**

- Call for Papers: https://neurips.cc/Conferences/2026/CallForPapers
- Main Track Handbook: https://neurips.cc/Conferences/2026/MainTrackHandbook
- Official formatting package: linked from the Call for Papers

**Initial submission**

- Up to **9 content pages**, including figures.
- References, optional technical appendices, and the mandatory checklist are outside the initial content limit; acknowledgments must be omitted for review.
- Camera-ready main content may use **10 pages**. The `neurips-2026` helper preset remains the 9-page initial limit.
- Omit both the `final` and `preprint` style options; the official style then anonymizes the submission and adds line numbers.
- Do not include acknowledgments in the anonymized submission.
- The **NeurIPS Paper Checklist is required**; omitting it can cause desk rejection.
- Technical appendices may be included after the references. Reviewers are not required to rely on them.

**Template rule**

Use the exact NeurIPS 2026 package. The bundled `assets/journals/neurips_article.tex` is only a wrapper and requires the official `neurips_2026.sty` and checklist files.

### ICML 2026 — Main Track

**Official sources**

- Author Instructions: https://icml.cc/Conferences/2026/AuthorInstructions
- Call for Papers: https://icml.cc/Conferences/2026/CallForPapers
- Official style package: https://media.icml.cc/Conferences/ICML2026/Styles/icml2026.zip

**Initial submission**

- Main body: up to **8 pages**.
- References and appendices may use additional pages and remain in the same PDF.
- Submissions must use LaTeX, be anonymized, and follow the official style.
- The camera-ready version permits one extra main-body page.
- Material essential to evaluation belongs in the main body; reviewers may decline to read appendices or separate supplements.

### ICLR 2026

**Official source**

- Author Guide: https://iclr.cc/Conferences/2026/AuthorGuide

**Initial submission**

- Main text: up to **9 pages**.
- References do not count toward the limit.
- Appendices may use additional pages, but reviewers are not required to read them.
- Submissions are double blind; identifying information in the paper or supplement can cause desk rejection.
- Use the `iclr2026` package linked by the Author Guide.

**Later stages**

- The discussion/rebuttal and camera-ready limit increases to **10 main-text pages**.
- Do not apply that later-stage allowance to the initial submission.

### CVPR 2026

**Official source**

- Author Guidelines: https://cvpr.thecvf.com/Conferences/2026/AuthorGuidelines

**Initial submission**

- Main paper: up to **8 pages**, including figures and tables.
- Additional pages may contain cited references only.
- Use the official CVPR 2026 author kit linked by the Author Guidelines.
- Papers must be anonymized. Identifying acknowledgments, grant IDs, videos, attached papers, or external links can violate anonymity.
- External links that expand submitted content or bypass length restrictions are prohibited.

**Rebuttal**

- The rebuttal is a one-page PDF using the rebuttal template from the author kit.
- CVPR discourages new contributions or unrequested experimental results in rebuttals; a general recommendation to add new experiments does not override this policy.
- It must remain anonymous and may not add external material.

## ARR and CHI 2026

- [ARR current call](https://aclrollingreview.org/cfp): long/short papers use 8/4 content pages; Limitations are required after the conclusion, outside the content limit. Verify appendix and ethical-considerations placement in the call. ARR reviews are not public merely because the system uses OpenReview. The October 2026 cycle introduces a qualified service-contributor requirement and capacity caps; check the call before promising review.
- [CHI 2026 papers](https://chi2026.acm.org/authors/papers/) and [publication formats](https://chi2026.acm.org/chi-publication-formats/): review uses a single-column anonymous manuscript. For LaTeX, use `\documentclass[manuscript,review,anonymous]{acmart}`, not the legacy `sigchi` option. Final production goes through TAPS.

## Other Conference Families

The following links are discovery starting points, not cached requirements.

| Venue/family | Official starting point | Template rule |
|---|---|---|
| AAAI | https://aaai.org/conference/aaai/ | Use the target year's author kit |
| IJCAI | https://www.ijcai.org/ | Use the target year's call and style |
| ACL / ARR | https://aclrollingreview.org/ | Check ARR submission requirements and the committing venue |
| EMNLP | https://sigdat.org/ | Check the current call and ACL style package |
| ACM CHI | https://chi.acm.org/ | Check the current papers track and ACM workflow |
| ACM SIGKDD | https://kdd.org/ | Check the exact track; limits differ |
| ACM SIGIR | https://sigir.org/ | Check the target year's call |
| USENIX Security | https://www.usenix.org/conferences/security | Check the current submission cycle and artifact rules |
| ISMB | https://www.iscb.org/conferences-events/about-ismb | Check the proceedings track and journal instructions |
| RECOMB | https://www.recomb.org/ | Check the target year's Springer/author kit |
| PSB | https://psb.stanford.edu/ | Check the current author instructions |
| IEEE conferences | https://conferences.ieeeauthorcenter.ieee.org/ | Use the conference-selected IEEE template |
| ICRA | https://www.ieee-ras.org/conferences-workshops/fully-sponsored/icra | Check the current author kit and page charges |

Do not assume that last year's page limit, review model, supplement policy, or class options survived unchanged.

## Official Template Workflow

1. Download the package from the conference's official author page.
2. Keep all `.sty`, `.cls`, bibliography, and checklist files together.
3. Compile the sample before editing.
4. Copy the sample and replace content without changing layout commands.
5. Preserve submission mode for review; enable camera-ready options only after acceptance.
6. Re-download the package if the organizers announce a revision.

Avoid unofficial mirrors when an official package exists. Do not rename an old style file to a new year.

## Blind-Review Checklist

Check the manuscript, supplement, source archive, PDF metadata, figures, and linked resources.

- Remove names, affiliations, emails, acknowledgments, grant numbers, and institution-identifying text when required.
- Follow the venue's self-citation policy; do not automatically replace every self-citation with “Anonymous.”
- Remove identifying paths, usernames, comments, Git metadata, document properties, and image metadata.
- Use only external links permitted by the current policy.
- Ensure code and data packages are anonymized if submitted for review.
- Do not disclose the submission's venue status where the conference prohibits it.

## Page-Limit Interpretation

“Eight pages” is incomplete without scope. Record whether the limit applies to:

- main text only;
- figures and tables;
- acknowledgments;
- references;
- appendices;
- checklists or impact statements; and
- the combined PDF or a separate supplement.

When using `scripts/validate_format.py`, supply `--content-pages` after manually counting according to this scope. Total PDF pages alone cannot establish compliance.

## Supplementary Material

- Put claims essential to acceptance in the main paper.
- Treat appendices as optional reading unless the current instructions say otherwise.
- Apply the same anonymity rules to supplements.
- Check file count, type, and size limits.
- Do not use links or supplements to evade the main-paper limit.
- Confirm whether code/data uploads share the paper deadline.

## Camera-Ready Preparation

After acceptance:

1. switch to the official final/camera-ready mode;
2. add authors and permitted acknowledgments;
3. apply the camera-ready page allowance, if any;
4. complete rights, licensing, accessibility, and metadata forms;
5. include only accepted and permitted supplementary material; and
6. inspect the publisher or proceedings proof.

Submission and camera-ready rules are different contracts. Re-verify both.

````

<a id="resource-a299115f188089f0"></a>

### `references/cs_conference_style.md`

<!-- embedded-resource: {"path":"references/cs_conference_style.md","encoding":"utf-8","bytes":6442,"sha256":"5cca948eef8aef571f6c5eb2b3a25b338c60fbac297eec5907e5d6e32d448c96"} -->
````markdown
# CS Conference Writing Style

**Reviewed: 2026-10-01.** ACL/ARR, EMNLP, NAACL, CHI, CSCW, UIST, KDD,
WWW, and SIGIR differ by track and cycle. The points below describe drafting
choices; they do not impose one empirical-paper structure on all CS research.

## NLP: ACL, ARR, EMNLP, NAACL

Primary source: https://aclrollingreview.org/cfp

ARR is a reviewing service followed by commitment to a participating publication
venue. Its OpenReview reviews are not public by default. Verify the cycle and
committing venue separately. Current ARR requires a Limitations section and
provides a Responsible NLP checklist. Starting with the October 2026 cycle,
review capacity and qualified service-contributor rules also affect submissions.
See `conferences_formatting.md` for the current content-page scope.

A useful empirical NLP paper explains the task, gap, method, evaluation, and
error analysis. Theory, surveys, position papers, resource work, and negative
results may need different structures; ARR explicitly admits several of these.
A short paper should make a focused contribution, not merely omit necessary
parts of a long paper.

### Evaluation

- Choose evaluations matching the task, language coverage, population, and claims.
- Report dataset versions, licences, train/dev/test splits, preprocessing, and
  leakage controls, including possible benchmark contamination where relevant.
- Compare appropriate baselines under comparable tuning and compute conditions.
- Define metrics and averaging; aggregate F1, BLEU, or ROUGE does not establish
  factuality, safety, or utility on its own.
- Report run-to-run variability and use uncertainty methods appropriate to paired
  items, repeated participants, or other dependencies in the design.

For human evaluation, report recruitment, qualifications, instructions, sampling,
compensation, consent/ethics review, and analysis. Choose an agreement measure
suited to the annotation scale and number of raters; Cohen's kappa is not a
universal statistic for a three-rater ordinal task. Distinguish agreement from
validity of the annotations.

### Anonymity and citation

Follow the current two-way anonymization rules for papers, supplements, and links.
Use third-person self-citations when appropriate; do not remove relevant prior
work. ARR's preprint policy and its binding no-preprint choice are distinct.
Do not promise an anonymous public repository without checking its contents,
metadata, ownership, and the call's link requirements.

## HCI: CHI, CSCW, UIST

Primary CHI 2026 sources:

- https://chi2026.acm.org/authors/papers/
- https://chi2026.acm.org/chi-publication-formats/
- https://chi2026.acm.org/guide-to-a-successful-submission/
- https://chi2026.acm.org/papers-review-process/

CHI 2026 paper review uses a single-column anonymized manuscript. The LaTeX
configuration is `\documentclass[manuscript,review,anonymous]{acmart}`; the old `sigchi` option is not the current
papers-review recipe. TAPS produces publication outputs after acceptance.
Other HCI tracks and venues may use different formats and review models.

### Contribution and method

Describe the contribution to understanding, designing, or evaluating interaction.
Empirical, artifact, methodological, theoretical, and other contributions need
evidence appropriate to their claims; not every contribution requires the same
user-study design or a business-impact metric.

For participant research, document the ethics review, exemption, or applicable
institutional process accurately. Do not imply an IRB is the name of every
country's review body or invent approval for a study that did not receive it.
Report recruitment, relevant demographics, consent, compensation, setting, and
analysis, with privacy-aware presentation.

For qualitative work, explain sampling, data collection, analytic method,
researcher positioning where relevant, and how evidence supports interpretations.
Use actual participant quotations with appropriate consent and anonymization;
never fill a placeholder with a fictional quotation presented as study data.

For system/design work, explain the rationale and evaluate claims at their actual
scope. A short laboratory evaluation does not establish long-term deployment
benefit. State limits and identify which design implications follow from evidence.

### Accessibility and author information

Provide meaningful figure descriptions and readable encodings following the
current ACM/venue instructions. Verify contribution-statement requirements rather
than assuming one mandatory per-author section across all HCI venues. Check the
final PDF and HTML proofs generated by TAPS.

## Mining and IR: KDD, WWW, SIGIR

KDD 2026 Research Track source:
https://kdd2026.kdd.org/research-track-call-for-papers/

Separate Research, Applied Data Science, Datasets and Benchmarks, AI for Sciences,
and other tracks. KDD's research review setting uses
`\documentclass[sigconf,anonymous,review]{acmart}`,
which is intentionally different from CHI's single-column review setting.
Use the actual current call for WWW/SIGIR and for other KDD tracks.

For scalability claims, report problem size, data properties, complexity
assumptions, hardware, software, runtime, and peak memory. “Billion-edge scale”
without end-to-end workload and resource measurements is not a reproducible
performance result. Mark timeouts and out-of-memory failures with the comparison
budget and conditions.

Industry deployment and online experiments are useful where they support the
contribution, not universal requirements. Report business or user effects only
when the study design and access permissions support them. AUC or benchmark
accuracy does not establish production cost savings or causal user benefit.

## Drafting pattern (illustrative, unexecuted)

```text
Problem: [task and setting]
Gap: [specific limitation, with verified prior work]
Contribution: [method / evidence / resource / design knowledge]
Evidence: [study or analysis with actual results and uncertainty]
Scope: [population, languages, workload, or conditions evaluated]
Limitations: [remaining uncertainty and unsupported settings]
Availability: [actual code/data/material access conditions]
```

A contribution list is optional writing structure unless the call says otherwise.
See `reviewer_expectations.md` for preparing a response under the actual review
rules, and `ml_conference_style.md` for quantitative ML evaluation details.

````

<a id="resource-a4fc36aad9c4fe72"></a>

### `references/current_sources.md`

<!-- embedded-resource: {"path":"references/current_sources.md","encoding":"utf-8","bytes":12121,"sha256":"648984f031181a1e5cf431677f2095af5771f6757eb050de00b8c417053922b0"} -->
````markdown
# Source and execution ledger

Reviewed **2026-10-01**. These are dated snapshots, not a promise that the next
submission cycle has identical rules. This skill has no remote API client:
its Python helpers only read local templates/PDFs and invoke Poppler. Publisher
and conference links are human-facing documentation or template downloads, not
submission endpoints.

## Journal sources

| Primary source | Verified scope and correction |
|---|---|
| [Nature initial submissions](https://www.nature.com/nature/for-authors/initial-submission), [formatting guide](https://www.nature.com/nature/for-authors/formatting-guide) | Format-flexible initial review within reason; referenced Article summary ideally at most 200 words; Methods in the main file after legends; separate funding statement. Published print lengths are not one universal submission cap. |
| [PLOS ONE submission guidelines](https://journals.plos.org/plosone/s/submission-guidelines), [LaTeX instructions](https://journals.plos.org/plosone/s/latex) | Abstract at most 300 words, no citations; double-spaced single-column manuscript with continuous line/page numbering. The official package controls actual LaTeX submission. |
| [Cell revision instructions](https://www.cell.com/cell/information-for-authors/revise-manuscript), [final instructions](https://www.cell.com/cell/information-for-authors/final-submission), [linked final-file checklist](https://www.cell.com/pb-assets/journals/EM/MasterFFCs/CELLFFC-1790092533770.pdf) | Summary at most 150 words; up to four Highlights of at most 85 characters each; eTOC/In Brief at most 50 words, two sentences, third person. References use numbered superscripts. Resource Availability, STAR Methods, and the Key Resources Table have distinct roles. Final graphical abstract: 1200 × 1200 pixels at 300 dpi, TIFF/PDF/JPG. These are Cell rules, not all Cell Press journals. |
| [STAR Methods resources](https://star-methods.com/) | Current author tool and resources for the Key Resources Table; no automated submission integration tested. |
| [Elsevier LaTeX instructions](https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions), [CTAN elsarticle](https://ctan.org/pkg/elsarticle) | Official elsarticle 3.5 (2026-01-09). All three bundled `.tex` samples and three `.bst` files match this release; LPPL notices retained. Editorial Manager source files need a single folder level. Journal instructions select class and citation mode. |
| [JAMA author instructions](https://jamanetwork.com/journals/jama/pages/instructions-for-authors) | Original-data abstract maximum 350 words, prescribed headings; article-type rules differ. AI drafting restrictions for Opinion, Letters, and Online Comments and the advice against AI-generated/formatted references are venue-specific. |
| [The BMJ article types](https://www.bmj.com/about-bmj/resources-authors/article-types) | No fixed research main-text word cap; abstract normally 250–300 words, up to 400 for CONSORT/PRISMA reporting. |
| [The Lancet author hub](https://www.thelancet.com/lancet/information-for-authors), [August 2026 instructions](https://www.thelancet.com/pb-assets/Lancet/authors/tl-info-for-authors-1787150940677.pdf) | Original research has a five-paragraph summary of at most 300 words and a Research in Context panel; apply the exact article category rather than publisher-wide limits. |

Discovery hubs were reviewed for their role, not treated as uniform formatting
rules: [IEEE templates](https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/authoring-tools-and-templates/tools-for-ieee-authors/ieee-article-templates/),
[BMC](https://link.springer.com/brands/bmc/why-publish-with-bmc),
[Frontiers](https://www.frontiersin.org/guidelines/author-guidelines),
[PNAS](https://www.pnas.org/author-center), and [APS](https://journals.aps.org/authors).

## Conference sources

| Primary source | Verified scope |
|---|---|
| [NeurIPS 2026 CFP](https://neurips.cc/Conferences/2026/CallForPapers), [Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook) | Initial main content 9 pages, camera-ready 10; references, technical appendices, and checklist excluded. Review omits acknowledgments. The official author ZIP provides `neurips_2026.sty` and `checklist.tex`; default submission mode is anonymous. No universal separately titled Broader Impacts section. |
| [ICML 2026 author instructions](https://icml.cc/Conferences/2026/AuthorInstructions), [CFP](https://icml.cc/Conferences/2026/CallForPapers) | Initial 8 pages, final 9; references/appendices additional in the same PDF. Anonymous code branch freezes at deadline. No revised manuscript during author feedback. |
| [ICLR 2026 author guide](https://iclr.cc/Conferences/2026/AuthorGuide) | Initial 9 pages, discussion/camera-ready 10; references/appendices excluded. This is a 2026 snapshot, not a verified 2027 rule. |
| [CVPR 2026 author guidelines](https://cvpr.thecvf.com/Conferences/2026/AuthorGuidelines) | Initial 8 pages plus cited references; anonymous one-page rebuttal, no external links, new contributions/unrequested experimental results discouraged. |
| [ARR current CFP](https://aclrollingreview.org/cfp) | 8/4-page long/short content; required Limitations after the conclusion and outside that count. Reviews are not public simply because ARR uses OpenReview. Check current October 2026 service/capacity policy. |
| [CHI 2026 papers](https://chi2026.acm.org/authors/papers/), [publication formats](https://chi2026.acm.org/chi-publication-formats/), [review process](https://chi2026.acm.org/papers-review-process/) | Single-column anonymous `acmart` manuscript for review; current TAPS production. Do not use the old `sigchi` option. |
| [KDD 2026 research CFP](https://kdd2026.kdd.org/research-track-call-for-papers/) | Research track uses `sigconf,anonymous,review`; other tracks have their own instructions. Theory need not claim empirical state of the art. |

Other families remain discovery links with no cached limits. The broken USENIX
and ISMB generic URLs were replaced with [USENIX conferences](https://www.usenix.org/conferences/security)
and [ISMB series](https://www.iscb.org/conferences-events/about-ismb); EMNLP resolves
through [SIGDAT](https://sigdat.org/). AAAI, IJCAI, KDD, SIGIR, RECOMB, PSB, and IEEE
conference/ICRA hubs were checked; select the actual year's call before drafting.

## Grants and reporting

- [NSF PAPPG](https://www.nsf.gov/policies/pappg) and [Chapter II](https://www.nsf.gov/policies/pappg/24-1/ch-2-proposal-preparation): 24-1 remains the effective base, with [26-200](https://www.nsf.gov/policies/document/pappg24-1-supplement-1) and [26-202](https://www.nsf.gov/policies/document/pappg24-1-supplement-2). The Research.gov DMSP tool supersedes the old two-page PDF process from 2026-04-27. Common-form/SciENcv workflows replace obsolete biosketch layouts. Prior-support publication lists are not capped at five publications.
- NIH [page limits](https://grants.nih.gov/grants-process/write-application/how-to-apply-application-guide/page-limits) and [attachment formatting](https://grants.nih.gov/grants-process/write-application/how-to-apply-application-guide/format-attachments): generally one-page Aims, R01 Strategy 12 pages, R21 Strategy 6; body text at least 11 points, margins at least half an inch, density limits apply. Actual PDF and NOFO remain controlling.
- NIH [Common Form](https://www.grants.nih.gov/grants-process/write-application/forms-directory/biographical-sketch-common-form) and [26-079](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-079.html): implementation for 2026-01-25 due dates, system enforcement from 2026-05-08, research-security-training certification for 2026-05-25 due dates. These are separate dates.
- [DOE Office of Science guidance](https://science.osti.gov/grants/Policy-and-Guidance) and [DARPA Heilmeier questions](https://www.darpa.mil/about/heilmeier-catechism) are starting points; the active office-specific call determines submission system and limits.
- [CONSORT/SPIRIT](https://www.consort-spirit.org/): current core guidelines are 2025, not CONSORT 2010/SPIRIT 2013. [STROBE](https://www.strobe-statement.org/), [PRISMA](https://www.prisma-statement.org/), and [STARD](https://www.equator-network.org/reporting-guidelines/stard/) require design-appropriate checklists/extensions, not a universal medical-paper structure.

## Tool and template execution

The maintained helpers require only Python's standard library. Poppler's
`pdffonts` table includes **all** font rows and an `emb` flag; a listed name alone
is not proof of embedding. Local `pdfinfo`/`pdffonts` execution checked both
embedded-font PDFs and an intentionally nonembedded Helvetica fixture.
The inspector still cannot certify point sizes, margins, reading order,
anonymity, or the manually supplied content-page boundary.

Native pdfLaTeX (TeX Live 2025), with shell escape disabled, compiled all nine
bundled `.tex` files. The NeurIPS wrapper used the actual 2026 author kit and a
synthetic bibliography fixture; it is not a paper ready to submit. Elsevier used
the current 3.5 class generated from upstream source. BibTeX separately exercised
all three bundled styles. Plain `elsarticle-num` does not supply author names
for `\citet`; the numeric-with-names and author-year styles do.

The Elsevier samples are unmodified upstream copies and repeat `fig1` on a table
and figure, producing a duplicate-label warning. Assign unique labels in the
working manuscript. Their empty graphical-abstract/highlight placeholders are
also examples, not completed content. Nonfatal epstopdf shell-escape warnings
are expected with no external conversion enabled; PLOS's microtype/footnote
patch warning and tikzposter's nullfont diagnostic were recorded during review.

[beamerposter](https://ctan.org/pkg/beamerposter),
[tikzposter](https://ctan.org/pkg/tikzposter), and
[qrcode](https://ctan.org/pkg/qrcode) package documentation informed the poster
workflow. The beamerposter/tikzposter preambles and local QR generation compiled. A separate baposter preamble compatibility check also compiled using a cached archival v2.0 class dated 2011-11-26 from the [mloesch mirror](https://github.com/mloesch/baposter/tree/eabd151901a0f005faf0ff06e1f3ab88773a287f); this is not evidence of a current maintained upstream release.
The NIH Aims placeholder is one page; the poster is one A0 portrait page with a
visible title. Actual authored content must be recompiled and visually checked.
Poster layout/type-size advice is heuristic. [WCAG contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
is a web accessibility criterion, not certification that a printed poster or PDF
is accessible. Color simulations and asset-library links are optional author
resources, not tested integrations or permission to redistribute their artwork.

## Verification boundaries

- Fresh [Science instructions](https://www.science.org/content/page/instructions-authors) could not be retrieved. [NEJM](https://www.nejm.org/author-center/new-manuscripts) and [Annals](https://www.acpjournals.org/journal/aim/authors) returned navigation without complete article-type instructions. Unverified fixed numerical limits were removed; retrieve current full instructions before submitting.
- The generic ACM/CHI hubs blocked automated access; official CHI and KDD 2026 instructions supplied the current `acmart` workflow evidence.
- `baposter.cls` is absent from the installed TeX distribution and its current package page could not be retrieved. The short preamble has only the archival compatibility check described above; no baposter class/template is bundled.
- Browser-based design services, submission portals, authenticated SciENcv/Research.gov workflows, print-shop output, and real submission acceptance were not exercised. Source verification and local compilation are different evidence.
- All prose examples contain placeholders. They neither report executed experiments nor establish scientific validity, journal fit, or acceptance.

````

<a id="resource-3eac316a89158070"></a>

### `references/grants_requirements.md`

<!-- embedded-resource: {"path":"references/grants_requirements.md","encoding":"utf-8","bytes":11765,"sha256":"d08680fdcdd0c122a25b9bdf97169f081f9cdf8a8049fadd69f9c06fce9805c8"} -->
````markdown
# Grant Proposal Requirements

Funding requirements are controlled by the current solicitation or notice of funding opportunity (NOFO), the effective agency guide, and the submission portal. A general agency summary never overrides the call.

**Reviewed:** 2026-10-01

## Required Order of Authority

Use sources in this order:

1. current solicitation, NOFO, or Broad Agency Announcement (BAA);
2. amendments and agency notices;
3. effective agency application guide and form set;
4. submission-portal validation; and
5. institutional sponsored-research guidance.

Record the source URLs, versions, and date checked in the proposal workspace.

## NSF

### Current policy basis

- PAPPG landing page: https://www.nsf.gov/policies/pappg
- Proposal preparation overview: https://www.nsf.gov/funding/preparing-proposal
- Current PAPPG Chapter II: follow the version marked current on the landing page
- SciENcv: https://www.ncbi.nlm.nih.gov/sciencv/

As reviewed on 2026-10-01, **NSF 24-1** remains the current PAPPG for proposals submitted or due on or after 2024-05-20, with [Supplement 1 (26-200)](https://www.nsf.gov/policies/document/pappg24-1-supplement-1) and [Supplement 2 (26-202)](https://www.nsf.gov/policies/document/pappg24-1-supplement-2). Recheck this status for every deadline.

### Verified common research-proposal rules

Unless the solicitation modifies them:

| Component | Current general rule |
|---|---|
| Project Summary | No more than 1 page; include Overview, Intellectual Merit, and Broader Impacts |
| Project Description | Up to 15 pages for a standard research proposal |
| References Cited | Separate section; follow PAPPG content rules |
| Data Management and Sharing Plan | Create using the Research.gov DMSP tool; Supplement 2 supersedes the old two-page PDF-upload rule from 2026-04-27 |
| Biographical Sketch | Generated in SciENcv for each senior/key person; no old three-page cap |
| Current and Pending (Other) Support | Generated and certified in SciENcv |
| Synergistic Activities | Separate document, up to 1 page and up to 5 examples per senior/key person |

**General formatting**

- Times New Roman or Computer Modern at 11 points or larger under the current general rule.
- No more than six lines of text in one vertical inch.
- Margins of at least one inch in every direction.
- Portal-generated forms and solicitation-specific instructions may control individual sections.

### Important change from older guidance

Do not use the obsolete “three-page NSF biosketch with Synergistic Activities inside it” pattern.

Current workflow:

1. prepare and certify the Biographical Sketch in SciENcv;
2. prepare and certify Current and Pending (Other) Support in SciENcv; and
3. upload Synergistic Activities as its own one-page document.

### Project Summary

Clearly label:

- **Overview** — proposed activity, objectives, and methods;
- **Intellectual Merit** — potential to advance knowledge; and
- **Broader Impacts** — potential to benefit society and produce desired societal outcomes.

The summary should be understandable to a broad scientific audience and is not merely the proposal abstract.

### Project Description

A practical drafting structure is:

1. problem, prior work, and gap;
2. objectives or hypotheses;
3. research plan and methods;
4. expected outcomes, risks, and alternatives;
5. timeline and team roles;
6. Intellectual Merit and Broader Impacts; and
7. Results from Prior NSF Support when required.

This is writing guidance, not a required section order. Follow the solicitation.

### Data Management and Sharing Plan

Use the Research.gov tool and current program prompts. Data supporting NSF-funded
publications must be shared at publication unless an exception is justified in the
plan. Do not upload the bundled prose as an assumed two-page substitute.

Address applicable plans for:

- data and other research products;
- standards and metadata;
- access, sharing, and any justified restrictions;
- reuse and redistribution;
- preservation and archiving; and
- roles and responsibilities.

Directorate, office, division, or program guidance may add requirements.

### Bundled NSF scaffold

`assets/grants/nsf_proposal_template.tex` is a planning scaffold for common narrative components. It is not an NSF-issued upload package. Split content into the appropriate Research.gov or Grants.gov fields and use SciENcv/common forms where required.

## NIH

### Current policy basis

- Application Guide: https://grants.nih.gov/grants-process/write-application/how-to-apply-application-guide
- Attachment formatting: https://grants.nih.gov/grants-process/write-application/how-to-apply-application-guide/format-attachments
- Page limits: https://grants.nih.gov/grants-process/write-application/how-to-apply-application-guide/page-limits

Use the form set and instructions applicable to the due date. The NOFO always takes precedence over general page-limit tables.

### Verified common page limits

As reviewed on 2026-10-01:

| Attachment | General limit unless the NOFO says otherwise |
|---|---|
| Specific Aims | 1 page |
| R01 Research Strategy | 12 pages |
| R21 Research Strategy | 6 pages; combined mechanisms can differ |
| Introduction to resubmission/revision | 1 page |
| Project Summary/Abstract | 30 lines |
| Project Narrative | 3 sentences for most activity codes |
| Legacy Biographical Sketch | Historical only; do not select this for a current application merely because it remains in the page-limit table |
| Biographical Sketch Common Form and Supplement | No hard page limit; length is controlled through SciENcv data entry |

Not every activity code uses every attachment. Check the NOFO and activity-code instructions.

### Attachment formatting

Verify the current guide for:

- accepted PDF format;
- paper size and margins;
- approved fonts and minimum size;
- file naming;
- hyperlinks;
- headers, footers, and page numbers; and
- whether a format page or common form is mandatory.

The current NIH attachment guide requires text of at least 11 points, at most
15 characters per linear inch, at most six lines per vertical inch, and margins of
at least half an inch. Smaller legible text is permitted in graphics. Helvetica
is among the recommended fonts; Arial is not uniquely required. Do not add
headers or footers/page numbers unless the attachment instructions request them.
Do not compress text or figures to evade a page limit.

### Specific Aims

A useful writing pattern is:

1. significance and unresolved gap;
2. long-term goal and proposal objective;
3. central hypothesis or guiding premise;
4. concise aims with approach and expected outcome; and
5. impact and next-step payoff.

The pattern is not an NIH-mandated outline. Adapt it to the mechanism and science.

`assets/grants/nih_specific_aims.tex` is a writing scaffold for the one-page attachment. Confirm the current font, margin, and PDF rules before use.

### Research Strategy

For R01-style research applications, organize around:

- Significance;
- Innovation; and
- Approach.

Address rigor, feasibility, analysis, expected outcomes, potential problems, alternatives, milestones, and relevant biological variables where applicable. Mechanism- and NOFO-specific instructions can add or replace requirements.

### Biosketch and common forms

Use the [Biographical Sketch Common Form and NIH supplement](https://www.grants.nih.gov/grants-process/write-application/forms-directory/biographical-sketch-common-form) through SciENcv for current applications. NIH implemented Common Forms for due dates on or after 2026-01-25; [NOT-OD-26-079](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-079.html) sets system enforcement from 2026-05-08. The research-security-training certification starts on 2026-05-25, a separate date. Consult current form instructions and certifications. A legacy five-page row in the general limits table is not authorization to use the old form.

## DOE

### Official starting points

- Office of Science funding opportunities: https://science.osti.gov/grants
- DOE funding opportunities: https://www.energy.gov/funding-financing
- Office of Science current calls: https://science.osti.gov/grants/FOAs/Open
- Office of Science submission guidance: https://science.osti.gov/grants/Policy-and-Guidance
- SAM.gov: https://sam.gov/content/opportunities

DOE requirements vary substantially by Funding Opportunity Announcement. Extract exact rules for:

- pre-application or concept paper;
- project narrative;
- resumes/biosketches and support disclosures;
- data management or data-sharing plan;
- budget files and cost sharing;
- current/pending support;
- milestones, deliverables, and technology readiness; and
- submission system.

Submission systems are office- and stage-specific; Office of Science guidance
uses PAMS/Grants.gov, while other offices can use their own exchanges. Follow
the active call. No DOE template is bundled in this skill.

## DARPA

### Official starting points

- Opportunities: https://www.darpa.mil/work-with-us/opportunities
- SAM.gov: https://sam.gov/content/opportunities

Every BAA defines its own volumes, page limits, abstract/full-proposal stages, security markings, cost package, and submission channel. Do not apply a generic “20–25 page DARPA proposal” limit.

Use the [official Heilmeier Catechism](https://www.darpa.mil/about/heilmeier-catechism) as a thinking aid when relevant:

- What are you trying to do?
- How is it done today, and what are the limits?
- What is new, and why might it succeed?
- Who cares, and what difference will success make?
- What are the risks, cost, schedule, and measurable tests?

The BAA controls the actual proposal structure. No DARPA template is bundled.

## Private Foundations

Foundation programs change frequently. Start from the exact open call and capture:

- eligibility and geographic restrictions;
- concept-note or invitation stage;
- narrative questions and character limits;
- indirect-cost policy;
- budget template and currency;
- required partners or letters;
- data, open-science, and intellectual-property terms; and
- portal deadline and timezone.

Do not use remembered award sizes or historical success rates as current facts.

## Proposal Compliance Matrix

Create a matrix before drafting:

| Requirement | Source and section | Limit/format | Owner | Status |
|---|---|---|---|---|
| Project narrative | NOFO §IV | Example: 12 pages | PI | Drafting |
| Biosketch | Agency guide | SciENcv common form | Each senior/key person | Pending |
| Budget justification | NOFO §IV | Portal PDF | Administrator | Pending |
| Data plan | Policy + NOFO | Example: 2 pages | Data lead | Drafting |

Use the exact source language rather than paraphrasing ambiguous limits.

## General Proposal Checklist

- [ ] Solicitation/NOFO number and amendment date recorded
- [ ] Effective agency guide and form set confirmed
- [ ] Eligibility and registration complete
- [ ] Every component mapped to a portal field
- [ ] Page, character, font, margin, and file rules verified
- [ ] Biosketch/support forms use the required current system
- [ ] Budget and cost-sharing rules reviewed institutionally
- [ ] Human/animal subjects, export control, security, and data rules addressed
- [ ] Required letters and certifications collected
- [ ] Portal validation and institutional review completed before the deadline

## Timing

Begin compliance mapping before writing. Build in time for:

- collaborator and subaward documents;
- SciENcv/common-form certification;
- institutional budget and compliance review;
- PDF conversion and portal validation; and
- correction of errors before the deadline.

Never use a generic template as evidence that the final package is compliant.

````

<a id="resource-c1b791ca75859e14"></a>

### `references/journals_formatting.md`

<!-- embedded-resource: {"path":"references/journals_formatting.md","encoding":"utf-8","bytes":10086,"sha256":"aa456055e03b90a01d58846939d039221dcd05b134da3a8b48dc5293e22effaf"} -->
````markdown
# Journal Formatting Requirements

Journal requirements vary by journal, article type, and submission stage. Publisher-wide conventions are useful for discovery but do not replace the target journal's current Guide for Authors.

**Reviewed:** 2026-10-01

## Verification Workflow

Before formatting:

1. identify the exact journal and article type;
2. open the journal's official author instructions;
3. determine whether the initial submission is format-flexible;
4. distinguish initial-submission rules from revised/final-production rules;
5. record length, abstract, display-item, data/code, reporting, and disclosure requirements; and
6. use the official template only when the journal requires or recommends it.

Do not apply rules from a flagship journal to every journal in the same publisher family.

## Nature Portfolio

### Nature

**Official resources**

- Author hub: https://www.nature.com/nature/for-authors
- Initial submission: https://www.nature.com/nature/for-authors/initial-submission
- Formatting guide: https://www.nature.com/nature/for-authors/formatting-guide

Nature states that initial submissions are flexible in format within reason. Authors are encouraged to combine text and figures in one Word file or PDF for review. The formatting guide describes article formats and typical final print lengths; these are not a generic “five-page submission limit.”

For Articles, the formatting guide describes:

- a fully referenced summary paragraph, ideally no more than 200 words;
- typical final print lengths that differ for physical-science and biological/clinical/social-science papers; and
- detailed figure, reference, methods, and reporting requirements.

Use `assets/journals/nature_article.tex` only as a writing scaffold. It is not an official Nature class or a guarantee of compliance.

### Other Nature Portfolio journals

Open the exact journal's **Submission Guidelines**. Some Nature Portfolio journals explicitly accept PDF, Word, or compiled TeX/LaTeX for a format-flexible initial submission, while others provide journal-specific structure and final-format instructions.

Do not assume that Nature, Nature Communications, Scientific Reports, and subject journals share one word limit or template.

## Science Family

**Official starting point**

- Science author instructions: https://www.science.org/content/page/instructions-authors

Resolve the exact journal and contribution type before applying length, abstract, reference, or supplementary-material rules. Fresh Science author-page retrieval was blocked in this audit; this skill therefore does not assert a current Science word or reference limit. Science, Science Advances, and specialist journals have different workflows.

No Science template is bundled in this skill. Use the official instructions and files provided by the target journal.

## PLOS

**Official resources**

- PLOS ONE submission guidelines: https://journals.plos.org/plosone/s/submission-guidelines
- PLOS ONE LaTeX package: https://journals.plos.org/plosone/s/latex

PLOS supplies an official LaTeX package and BibTeX style for LaTeX submissions. Follow the target PLOS journal's package and upload instructions; manuscript and figure-file handling can be specific to the journal and submission stage.

`assets/journals/plos_one.tex` is a drafting scaffold, not a substitute for the current PLOS package.

## Cell Press

**Official starting point**

- Cell author resources: https://www.cell.com/cell/authors

Check the exact journal and article type for:

- Summary and Highlights limits;
- graphical abstract or eTOC requirements;
- STAR Methods or other methods structure;
- Resource Availability and Lead Contact sections;
- Limitations of the Study;
- data/code availability declarations; and
- generative-AI or AI-assisted-technology declarations.

No Cell Press LaTeX template is bundled. Use `references/cell_press_style.md` for writing guidance and the official author resources for submission requirements. Current Cell reference citations are numbered superscripts, not the older author-year style.

## IEEE

**Official resources**

- IEEE journal templates: https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/authoring-tools-and-templates/tools-for-ieee-authors/ieee-article-templates
- IEEE Template Selector: https://template-selector.ieee.org/

Use the Template Selector to resolve the publication-specific Word or LaTeX package. Page limits, review layout, biographies, open-access declarations, and overlength charges vary by journal.

No IEEE template is bundled in this skill.

## ACM

**Official resources**

- ACM LaTeX preparation: https://authors.acm.org/proceedings/production-information/preparing-your-article-with-latex
- ACM journals submission process: https://authors.acm.org/journals/submission-process

ACM uses the `acmart` class with publication-specific options and the TAPS production workflow. The review format selected by a conference or journal may differ from the final TAPS output.

No ACM template is bundled. Use the official ACM Master Article Template and the target publication's instructions.

## Elsevier

**Official resource**

- LaTeX instructions: https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions

Elsevier documents the `elsarticle` class and provides separate CAS single- and double-column templates. The exact journal's Guide for Authors determines word limits, article structure, reference style, highlights, graphical abstracts, and whether PDF-only initial submission is accepted.

Bundled examples:

| File | Citation mode | Matching bibliography style |
|---|---|---|
| `assets/journals/elsarticle-template-num.tex` | numeric | `elsarticle-num.bst` |
| `assets/journals/elsarticle-template-num-names.tex` | numeric with author names | `elsarticle-num-names.bst` |
| `assets/journals/elsarticle-template-harv.tex` | author-year | `elsarticle-harv.bst` |

The six bundled Elsevier files match the official CTAN `elsarticle` 3.5 bundle (2026-01-09); their LPPL notices are preserved. `elsarticle-num-names.bst` supports author names with numeric citations; sorting and compression are separate natbib options. The plain numeric style does not provide author metadata for `\citet`; use the numeric-with-names style when textual author citations are required. The current upstream sample repeats the label `fig1` for a table and figure: assign unique labels in your working copy. The class itself is not bundled. Compile with the current class and target journal settings. Elsevier Editorial Manager requires source files at one folder level; confirm journal upload item types, and include a compiled PDF when permitted.

Official package: https://ctan.org/pkg/elsarticle

## Other Publisher and Society Starting Points

| Publisher or journal | Official starting point | Key caution |
|---|---|---|
| Springer Nature journals | Target journal's “Submission Guidelines” | Template and reference style vary by journal |
| BMC | https://link.springer.com/brands/bmc/why-publish-with-bmc | Article type and declaration sections vary |
| Frontiers | https://www.frontiersin.org/guidelines/author-guidelines | Check article-type limits and required statements |
| PNAS | https://www.pnas.org/author-center | Check article type and current significance-statement rules |
| APS / PRL | https://journals.aps.org/authors | Use current REVTeX and journal-specific length rules |
| NEJM | https://www.nejm.org/author-center | Use article-type instructions and reporting guidelines |
| The Lancet | https://www.thelancet.com/what-we-publish | Use journal and article-type author guidance |

## What to Extract From Author Instructions

### Manuscript structure

- article type and section order;
- structured or unstructured abstract;
- word, character, display-item, and reference limits;
- required methods, limitations, reporting, and availability sections; and
- title-page and contributor information.

### Files and formatting

- accepted initial manuscript format;
- whether figures are embedded or uploaded separately;
- official Word/LaTeX package;
- line numbering, page numbering, and spacing;
- figure dimensions, color mode, and resolution;
- editable table requirements; and
- source archive requirements after acceptance.

### Policy and declarations

- authorship and contributor roles;
- competing interests and funding;
- ethics approval, consent, and trial registration;
- data, code, and materials availability;
- preprint and related-manuscript policy;
- reporting guideline/checklist; and
- use of generative AI or AI-assisted tools.

## Initial Submission Versus Production

Many journals accept a readable, format-flexible initial PDF and impose detailed house style only after revision or acceptance. Formatting a first submission to mimic the published two-column layout may add work without improving compliance.

Use this order:

1. satisfy the current initial-submission requirements;
2. preserve editable source and high-quality figures;
3. wait for journal-specific revision or production instructions; and
4. reformat only when requested or required.

## Bundled Asset Inventory

Only these journal-oriented assets are present:

- `assets/journals/nature_article.tex`
- `assets/journals/plos_one.tex`
- `assets/journals/neurips_article.tex`
- three Elsevier `elsarticle` examples and their `.bst` files

If a template is not in this list, obtain it from the official source. Do not invent a relative asset path.

## Final Journal Checklist

- [ ] Exact journal and article type confirmed
- [ ] Official instructions checked and dated
- [ ] Initial versus revised/final rules distinguished
- [ ] Official template used if required
- [ ] Length and display-item limits checked
- [ ] Required reporting guideline and checklist included
- [ ] Ethics, consent, trial registration, and disclosures complete
- [ ] Data/code/materials statements complete
- [ ] Figures and tables meet current technical requirements
- [ ] Source archive and PDF reviewed in the submission portal

````

<a id="resource-4fb547631933e6e3"></a>

### `references/medical_journal_styles.md`

<!-- embedded-resource: {"path":"references/medical_journal_styles.md","encoding":"utf-8","bytes":7847,"sha256":"e27800194f8d4ca3428533c9ad20d8934b43eda2214137d6fde8b0b494047a88"} -->
````markdown
# Medical Journal Writing Style

**Reviewed: 2026-10-01.** Resolve journal, article type, study design, and stage
before applying a numerical limit. A publisher family is not one author contract.

## Official author sources

| Target | Source and verification scope |
|---|---|
| NEJM | https://www.nejm.org/author-center — fresh retrieval returned navigation rather than complete article-type instructions; obtain the current full instructions before setting a word limit |
| The Lancet | https://www.thelancet.com/lancet/information-for-authors — the August 2026 [Information for Authors](https://www.thelancet.com/pb-assets/Lancet/authors/tl-info-for-authors-1787150940677.pdf) specifies a five-paragraph summary up to 300 words for original research and requires Research in Context; check the exact article category |
| JAMA | https://jamanetwork.com/journals/jama/pages/instructions-for-authors — original-data abstracts have a 350-word maximum and specified headings |
| The BMJ | https://www.bmj.com/about-bmj/resources-authors/article-types — research has no fixed main-text word limit; abstracts ordinarily use 250–300 words, with up to 400 for CONSORT/PRISMA reporting |
| Annals of Internal Medicine | https://www.acpjournals.org/journal/aim/authors — retrieval returned site navigation, not usable current instructions; verify article type before setting limits |

The previous generic 250/300/350/300/325 abstract table mixed article types and
unverified rules. Do not copy its numbers into a submission. JAMA's original
investigation requirements do not apply to every JAMA Network journal or section.

## Abstract structure

Choose the actual journal's headings; the following are writing patterns, not
universal required labels:

- **NEJM-style research:** Background, Methods, Results, Conclusions.
- **Lancet-style research:** Background, Methods, Findings, Interpretation, Funding.
- **JAMA original data:** Importance; Objective; Design, Setting, and Participants;
  Interventions or Exposures; Main Outcomes and Measures; Results; Conclusions
  and Relevance; applicable trial registration.
- **The BMJ research:** Objectives, Design, Setting, Participants, Interventions
  where relevant, Main Outcome Measures, Results, Conclusions, Trial Registration.

Summary boxes such as The BMJ's “What is already known” and “What this study adds”
are distinct from the structured abstract. Do not import BMJ Open's template or
its separate strengths-and-limitations box into The BMJ without checking.

Use `assets/examples/medical_structured_abstract.md` (relative to the skill root)
for placeholder-based drafting. It intentionally contains no simulated drug
trial outcomes that could be mistaken for published clinical evidence.

## Match claims to evidence

Write the precise population, intervention/exposure, comparator, outcome, time
horizon, and estimand. Randomization supports causal interpretation when its
assumptions and execution hold; it does not automatically remove bias from
nonadherence, missing outcomes, outcome measurement, or selective reporting.
Small trials are not automatically “associational” merely because of size.

For observational analyses, use association language unless a causal estimand,
identification assumptions, design, and sensitivity analysis justify a carefully
qualified causal interpretation. Do not claim benefit from a case report.

A non-significant result does not establish equivalence or “similar safety.”
Describe the interval and which important benefit/harm values remain compatible
with it. Equivalence/noninferiority requires the relevant design, margin, and
analysis. Avoid stock claims about residual confounding as the main limitation
of a randomized intention-to-treat contrast; identify the actual source of bias.

## Numerical reporting

- Give group denominators, event counts, follow-up, effect estimates, and
  uncertainty appropriate to the prespecified analysis.
- For binary outcomes, provide absolute risks/differences alongside relative
  measures when estimable. A hazard ratio is not a risk ratio.
- State the confidence level and whether intervals/tests are adjusted for
  multiplicity. A point estimate plus a P value is insufficient.
- Report exact P values where practical and follow the journal's small-value
  convention. Statistical significance alone does not establish clinical value.
- Give NNT/NNH only when meaningful from an absolute effect at a stated time
  horizon and baseline-risk context. Do not invert a hazard ratio or a
  significance threshold to obtain NNT. If the risk-difference interval crosses
  zero, the reciprocal interval is discontinuous; do not invent a finite range.
- Report prespecified outcomes regardless of direction or significance. Label
  exploratory and post hoc analyses. Report adverse events systematically.

## Manuscript workflow

1. Establish the clinical question and the gap the design addresses.
2. Describe study design, setting, participants, recruitment, intervention or
   exposure, outcomes, sample-size rationale, and prespecified analysis.
3. Report ethics review/consent or the documented exemption, and registration
   where required. Never invent an approval number, funding source, or registry ID.
4. Show participant flow and analysis populations, including missing outcomes.
   Loss to follow-up does not automatically justify excluding randomized people
   from an intention-to-treat analysis.
5. Report results in the prespecified hierarchy, with uncertainty and harms.
6. Discuss strengths, bias, precision, generalizability, and clinical relevance
   without extending conclusions beyond the data.

For diagnostic and prediction studies, specify the intended use, reference
standard/outcome timing, validation design, calibration, discrimination, and
threshold-dependent tradeoffs. A high AUC alone does not show patient benefit.

## Reporting guidelines

Use the current guideline and the applicable design extension. Check the
journal's requested checklist version rather than silently substituting one.

| Design | Current primary starting point |
|---|---|
| Randomized trial results | [CONSORT 2025](https://www.consort-spirit.org/), 30-item core checklist plus flow diagram |
| Randomized trial protocol | [SPIRIT 2025](https://www.consort-spirit.org/), 34-item core checklist |
| Observational cohort/case-control/cross-sectional | [STROBE](https://www.strobe-statement.org/), 22 items |
| Systematic review/meta-analysis | [PRISMA 2020](https://www.prisma-statement.org/), plus appropriate extensions |
| Diagnostic accuracy | [STARD 2015](https://www.equator-network.org/reporting-guidelines/stard/); check STARD-AI when applicable |

Reporting completeness does not establish low risk of bias, causal validity,
or adequate precision. These require assessment of what was actually done.

## Venue-specific AI policy

JAMA's current instructions prohibit AI drafting for Opinion, Letters, and
Online Comments, and advise against AI generation or formatting of references
(standard reference managers remain permitted). Check the exact requested work
against that policy; disclosure alone does not resolve a venue prohibition.
For allowed work, follow journal-specific disclosure and human-accountability
requirements. Other journals' policies must be checked independently.

## Final check

- Verify the exact headings and limits from the target article-type page.
- Match abstract numbers to the manuscript, tables, analysis, and registry.
- Keep study-design language, estimand, population, and time horizon consistent.
- Check flow denominators, missing-data reporting, prespecified outcomes, and harms.
- Include required checklist, data-sharing, funding, authorship, and interest statements.
- Inspect the uploaded preview, not just the local draft.

````

<a id="resource-e99e85a0e15427e5"></a>

### `references/ml_conference_style.md`

<!-- embedded-resource: {"path":"references/ml_conference_style.md","encoding":"utf-8","bytes":6573,"sha256":"b8cc82fe8d78e8b96eeabeab99b2e0f964705db1a33337fe645b7ece68c99aef"} -->
````markdown
# ML Conference Writing Style

**Reviewed: 2026-10-01.** Applies to drafting for NeurIPS, ICML, ICLR, CVPR,
and related ML/vision venues. The exact year, track, and submission stage control
formatting. ICCV and ECCV have independent instructions.

## Primary sources

- https://neurips.cc/Conferences/2026/MainTrackHandbook
- https://icml.cc/Conferences/2026/AuthorInstructions
- https://iclr.cc/Conferences/2026/AuthorGuide
- https://cvpr.thecvf.com/Conferences/2026/AuthorGuidelines

See `conferences_formatting.md` for the dated limits and official author-kit
workflow. A 2026 snapshot is not a rule for an upcoming 2027 submission.

## Choose the contribution before the prose template

ML venues admit theory, methods, analysis, datasets, applications, and other
contribution types. Match evidence to the contribution. A theory result need
not be forced into a benchmark-and-ablation paper; a careful negative result
need not claim state-of-the-art accuracy. Research, position, and evaluations/
datasets tracks can have different contracts.

A useful abstract covers the problem, limitation of prior work, approach or
analysis, principal supported result, and scope. Include quantitative evidence
when material, with dataset, metric, comparator, and evaluation conditions.
Avoid invented improvements, unqualified “optimal” claims, and a universal
150–250-word requirement; use the actual template/portal limit.

## Introduction and contribution statement

1. Define the problem and why it matters.
2. Identify the precise gap using relevant prior work.
3. Explain the key idea at the level needed to understand the contribution.
4. State what the paper establishes and where its evidence appears.

Contribution bullets are a useful convention, **not a universal conference
requirement**. Do not call a method novel unless its difference from prior work
has been established. An introduction has no universal two-to-three-page quota.

Example, intentionally unexecuted and placeholder-based:

```text
We study [problem] in [setting]. Existing approaches leave [specific gap].
Our contribution is [method, theorem, analysis, or resource]. Under [conditions],
we establish [supported result], evaluated against [appropriate comparator].
The evidence does not yet establish [important limitation].
```

For a worked drafting pattern, use `assets/examples/neurips_introduction_example.md`
(relative to the skill root). Its method name and placeholders are illustrative.
Do not attribute fictional results or pseudocode to FlashAttention or any other
real project.

## Methods and theory

Define symbols, input/output semantics, assumptions, and the precise objective.
Separate implementation complexity from asymptotic analysis; specify what is
held fixed. For an attention example, materializing one N-by-N float32 matrix
uses `4*N*N` bytes, but computational work also depends on head dimension and
other operations, and fused exact-attention kernels need not materialize that
matrix. Do not equate matrix entries with total FLOPs.

State theorem assumptions next to the claim. A proof outline is not an executable
implementation, and an omitted normalization/scaling term can invalidate an
algorithm. Use tested project code or accurate pseudocode rather than filling a
venue template with a purported implementation of a named method.

## Empirical evidence

For empirical claims, report:

- dataset versions, provenance, licensing, splits, preprocessing, and exclusions;
- unit of splitting and protection against subject/group/time or benchmark leakage;
- appropriate current and simple strong baselines, with justified selection;
- tuning budgets, stopping rules, model selection, and held-out evaluation;
- metrics and uncertainty, with the number and meaning of independent runs;
- hardware, software versions, memory, training/inference time, and comparison conditions;
- failure cases and the population or task scope not covered by the study.

A standard deviation across seeds is not a confidence interval for a new dataset
or population. “3.2% improvement” must distinguish percentage points from relative
percent. Small improvements can be important; magnitude alone is not a rejection
criterion. An older baseline can still be the right comparator.

Use ablations or sensitivity analyses where needed to assess the claimed
mechanism. Report null or adverse ablations too; the purpose is to discover which
components matter, not to ensure every component looks beneficial. Theory,
observational analysis, and resource papers may need different validation.

## Reproducibility and limitations

Keep details essential to evaluation in the main paper. References and appendices
can be outside the main-text page budget, but reviewers may not read optional
material. Report resource access conditions honestly; promise public code/data
only when the authors can actually release it.

Follow the actual checklist or statement used by the venue. NeurIPS 2026 requires
the Paper Checklist. It does not universally require a separately titled Broader
Impacts section, but authors must address relevant impacts and the checklist.
Describe limitations precisely: unsupported regimes, dataset coverage, compute
constraints, failed assumptions, or unresolved validation.

## Figures and citations

Show legible labels at final column width, uncertainty and units on quantitative
plots, and consistent visual encodings. Use vector output where supported;
convert SVG when the chosen LaTeX toolchain cannot include it directly. Raster
resolution must be assessed at the final physical size.

Cite the work needed to understand and evaluate the contribution, including
relevant contemporaneous and foundational research. Use the official style's
citation mode rather than imposing one style across all ML venues.

## Review, rebuttal, and final version

- Use anonymous review mode and inspect all supplementary and linked materials.
- Follow the venue's self-citation, code-link, and frozen-repository rules.
- Prioritize substantive reviewer misunderstandings and concerns.
- Add experiments or revised manuscripts only where the current response rules
  permit them. CVPR 2026 restricts new contributions/unrequested experiments;
  ICML 2026 does not permit a revised paper during author feedback.
- State what was changed or tested accurately. Do not turn a planned experiment
  into a completed one in a rebuttal example.
- Recheck the camera-ready allowance before enabling `final`; the helper presets
  describe initial submission, not final acceptance.

````

<a id="resource-933eb21b8bfe22a0"></a>

### `references/nature_science_style.md`

<!-- embedded-resource: {"path":"references/nature_science_style.md","encoding":"utf-8","bytes":5926,"sha256":"439c2ee29f44de59c4a1d5fa4fb721e2458a5c51392db61d04f765f96b3b9d1a"} -->
````markdown
# Nature and Science Writing Style

**Reviewed: 2026-10-01.** Writing suggestions here are not mandatory paragraph
counts or evidence of acceptance. Nature, Science, Nature Communications,
Science Advances, and PNAS have distinct author instructions.

## Nature: verified submission conventions

Primary sources:

- https://www.nature.com/nature/for-authors/initial-submission
- https://www.nature.com/nature/for-authors/formatting-guide

Nature permits reasonable flexibility at initial submission. Submit a readable
PDF for a LaTeX-authored manuscript before acceptance, with numbered lines.
Its Article summary is a **referenced paragraph**, ideally no more than 200
words, understandable beyond the specialty. Do not apply the citation-free
abstract rule used by many other journals to this summary.

Methods belong in the main manuscript file following the figure legends for
Nature's specified organization. They form part of the online article; they are
not automatically Supplementary Information. Extended Data and Supplementary
Information are distinct categories. For production, use the editor's current
figure guide rather than a cached universal DPI or column-width rule.

The page/word relationships in Nature's formatting guide describe typical
published layouts. They are not a universal 3,000-word cap or five-page initial
submission limit. Other article types and Nature Portfolio journals differ.

## Science and related journals

Start at https://www.science.org/content/page/instructions-authors and select
the exact journal and article type. Fresh access to Science's instructions was
blocked in this audit. Consequently this guide does not assert current abstract
limits, reference-title omissions, or Methods placement for Science. Obtain the
current instructions before adapting a manuscript.

PNAS has a separate author center at https://www.pnas.org/author-center. Do not
transfer Nature's summary format to PNAS's abstract/significance components.

## Writing for readers outside the specialty

Begin with the specific scientific problem, then explain the unresolved issue
and how the study addresses it. Define unavoidable technical terms. Broad
interest should emerge from supported implications, not sweeping priority or
clinical-translation claims.

A useful summary sequence is:

1. Context accessible to the target readership.
2. The exact knowledge gap.
3. The principal result and supporting approach.
4. What the result changes, with the relevant limits.

For Nature's summary, include only essential numbers and abbreviations. In
results and legends, retain quantitative detail, uncertainty, and units.

`assets/examples/nature_abstract_examples.md` (relative to the skill root)
contains illustrative placeholder-based examples, not scientific findings.
Never convert a plausible teaching example into a cited result or reference.

## Introduction

Move from the problem to the research question and contribution. The required
length follows the article type, not a fixed three-to-five-paragraph formula.
Select the prior work needed to establish the gap and distinguish the advance;
do not force a percentage reduction in jargon or remove necessary definitions.

Avoid fabricated historical statistics or claims such as “all of sequence
space” when evaluation covers a restricted benchmark. Qualify the domain of
applicability and give the evidence that supports broader implications.

## Results and Discussion

Organize Results around findings rather than a diary of experiments. Each
finding should link to its analysis, figure, and relevant controls. State
observed effects and uncertainty before interpretation. Replication units,
exclusions, multiplicity, and missingness matter more than a stock significance
asterisk.

In the Discussion, distinguish observation, mechanistic inference, and
speculation. Compare alternative explanations and prior studies fairly.
Acknowledge limitations where they affect a claim, rather than using a generic
closing disclaimer. Do not assert an essential biological role from a single
knockout result without considering viability, off-target effects, rescue, and
other relevant explanations.

## Methods

Provide enough detail for interpretation and reproduction: design, independent
units, sample-size rationale, exclusions, blinding/randomization where relevant,
protocols, instrumentation, analysis, and software versions actually used.
Reference established methods while describing departures from them.

Report ethics and consent status accurately. Record required data/code
availability and any justified access restrictions; “available on request” is
not a universal alternative to a required repository deposition.

## Figures and references

Use an explanatory schematic when it helps readers understand the model or
workflow, alongside the data needed to evaluate it. A schematic is not a
substitute for evidence. Caption symbols, panels, units, scale bars, sample
sizes, error bars, and analyses. Preserve quantitative integrity and editable
artwork for production.

Use the target journal's reference style and verified bibliographic records.
For Nature, numbered superscript citations and article titles are appropriate.
Avoid invented example references with realistic titles, DOIs, or page ranges.
Use the published version when it supersedes the cited preprint, and check for
corrections or retractions before using a real paper as a model.

## Pre-submission review

- Is the significance understandable without overstating scope?
- Are quantitative and causal claims supported by the actual design and data?
- Does the summary follow this article type's citation and length rules?
- Are Methods, Extended Data, and Supplementary Information correctly separated?
- Are reporting, funding, contribution, interests, and availability statements complete?
- Does the PDF match the current initial-submission instructions?

````

<a id="resource-000317ff605f2dd2"></a>

### `references/posters_guidelines.md`

<!-- embedded-resource: {"path":"references/posters_guidelines.md","encoding":"utf-8","bytes":19037,"sha256":"d0f34c6f27917c09368d3cacafdb0f61c189e3d97c0a89393992cd3a26986c11"} -->
````markdown
# Research Poster Guidelines

Comprehensive guidelines for creating effective academic research posters including sizing, layout, typography, and design best practices.

**Reviewed**: 2026-10-01

Poster dimensions and upload rules are event-specific. Confirm the current presenter instructions before choosing a size, orientation, or file format. Numerical layout, typography, and content proportions below are adjustable design heuristics, not venue mandates or accessibility certification. Check readability at the actual printed size.

Primary package sources: https://ctan.org/pkg/beamerposter , https://ctan.org/pkg/tikzposter , https://ctan.org/pkg/qrcode . The beamerposter custom width/height options use centimetres. The beamerposter and tikzposter preambles below were compiled in the review environment; no tikzposter template is bundled. The baposter preamble received a bounded compatibility check with an archival 2011 class supplied separately in the test workspace; current upstream availability was not verified. No baposter class is bundled.

---

## Standard Poster Sizes

### International Sizes (ISO 216)

| Size | Dimensions (mm) | Dimensions (inches) | Common Use |
|------|----------------|---------------------|------------|
| **A0** | 841 × 1189 | 33.1 × 46.8 | ISO paper size; event may specify another |
| **A1** | 594 × 841 | 23.4 × 33.1 | Smaller conferences, travel-friendly |
| **A2** | 420 × 594 | 16.5 × 23.4 | Mini posters, small venues |

### US Sizes

| Size | Dimensions (inches) | Dimensions (mm) | Common Use |
|------|-------------------|-----------------|------------|
| **36" × 48"** | 36 × 48 | 914 × 1219 | Common US conference size (portrait) |
| **42" × 56"** | 42 × 56 | 1067 × 1422 | Large format US posters |
| **48" × 36"** | 48 × 36 | 1219 × 914 | Landscape orientation |
| **48" × 96"** | 48 × 96 | 1219 × 2438 | Extra-wide format |

### Other Common Sizes

| Size | Dimensions | Notes |
|------|-----------|-------|
| **90 cm × 120 cm** | 900 × 1200 mm / 35.4 × 47.2 in | Common in Europe |
| **40" × 30"** | 1016 × 762 mm | Landscape format |
| **3 ft × 4 ft** | 914 × 1219 mm / 36 × 48 in | Same as 36×48 |

### Orientation

- **Portrait**: height > width
  - Better for long visual flows (top to bottom)
  - Examples: A0, 36"×48"
- **Landscape**: width > height
  - Better for wide content, timelines
  - Examples: 48"×36", 40"×30"

**Always verify**: Check conference specifications before designing!

---

## Typography and Font Sizes

### Recommended Font Sizes by Distance

Posters are viewed from 3-6 feet (1-2 meters) away:

| Element | Size Range | Recommended |
|---------|-----------|-------------|
| **Title** | 60-85 pt | 72-85 pt |
| **Author Names** | 48-60 pt | 54 pt |
| **Affiliations** | 32-40 pt | 36 pt |
| **Section Headers** | 36-48 pt | 42 pt |
| **Body Text** | 24-32 pt | 28 pt |
| **Figure Captions** | 20-24 pt | 22 pt |
| **References** | 18-22 pt | 20 pt |

### Font Families

**Sans-Serif (Recommended for Posters)**:
- Arial
- Helvetica
- Calibri
- Futura
- Gill Sans
- **Why**: Clean, readable at distance

**Serif (Use Sparingly)**:
- Times New Roman
- Georgia
- Palatino
- **When**: Body text if preferred, but sans-serif better for headers

**Monospace**:
- Courier New
- Consolas
- **When**: Code snippets only

### Typography Best Practices

1. **Limit fonts**: Use 1-2 font families maximum
2. **Hierarchy**: Establish clear size hierarchy
3. **Weight**: Use bold for emphasis, not italics
4. **Alignment**: Left-align body text, center title
5. **Spacing**: Generous line spacing (1.2-1.5)
6. **Consistency**: Same fonts for similar elements

---

## Layout and Design Principles

### Grid-Based Layouts

**Column Structures**:

| Layout | Columns | Best For |
|--------|---------|----------|
| **Single Column** | 1 | Simple, linear flow; timeline posters |
| **Two Column** | 2 | Most common; balanced layout |
| **Three Column** | 3 | Dense content; multi-part studies |
| **Four Column** | 4 | Very dense; avoid if possible |

**Recommended**: **2 or 3 columns** for most research posters

### Visual Flow

**Reading Order** (Western conventions):
1. Top to bottom
2. Left to right
3. Z-pattern or F-pattern

**Section Ordering** (typical):
```
+----------------------------------+
|            TITLE                 |
|     Authors, Affiliations        |
+----------------------------------+
| Introduction | Results           |
|              |                   |
| Methods      | Discussion        |
|              |                   |
| [Optional]   | Conclusions       |
+----------------------------------+
|         References / QR Code     |
+----------------------------------+
```

### Spacing and Margins

- **Outer margins**: 1-2 inches (2.5-5 cm) all sides
- **Column spacing**: 0.5-1 inch (1.3-2.5 cm)
- **Inter-section spacing**: 0.5-1 inch
- **White space**: 30-40% of poster should be white space

**Avoid**: Dense, text-heavy layouts with minimal white space

---

## Color Schemes

### Colorblind-Safe Palettes

Use colorblind-friendly color combinations:

**Okabe-Ito Palette** (Recommended):
- Orange: `#E69F00`
- Sky Blue: `#56B4E9`
- Bluish Green: `#009E73`
- Yellow: `#F0E442`
- Blue: `#0072B2`
- Vermillion: `#D55E00`
- Reddish Purple: `#CC79A7`
- Black: `#000000`
- Gray: `#999999`

**Viridis Palette** (sequential):
- Good for heatmaps and gradients
- Colorblind-safe and perceptually uniform

### Color Usage Guidelines

**Background**:
- **White or light gray**: Most common, professional
- **Light colored**: Pale blue, beige (use cautiously)
- **Avoid dark backgrounds**: Harder to read, expensive to print

**Text**:
- **Dark on light**: Black or dark gray text on white/light backgrounds
- **Contrast ratio**: Use the WCAG text-contrast criterion as a design aid: 4.5:1 for ordinary text, 3:1 for large text; it is a web-content criterion, not proof of printed-poster accessibility

**Accent Colors**:
- Use 2-3 accent colors maximum
- Section headers, key findings
- Consistent throughout poster

**Figures**:
- Colorblind-safe palettes
- Sufficient contrast
- Test in grayscale

### Color Contrast Tools
- WebAIM Contrast Checker: https://webaim.org/resources/contrastchecker/
- Coblis (Color Blindness Simulator): https://www.color-blindness.com/coblis-color-blindness-simulator/

---

## Content Structure

### Essential Sections

#### 1. Title Section
- **Title**: Clear, specific, engaging
- **Authors**: Names (underline presenting author)
- **Affiliations**: Institutions, departments
- **Logo**: Institutional logo (corner)
- **Contact**: Email, QR code to paper/website

#### 2. Introduction/Background
- **Purpose**: Context and motivation
- **Length**: 100-200 words
- **Include**: 
  - Problem statement
  - Research gap
  - Objectives/hypothesis

#### 3. Methods
- **Purpose**: How you did the study
- **Format**: 
  - Bullet points preferred
  - Flow diagram if complex
  - Key parameters
- **Include**: Sample size, procedures, analysis

#### 4. Results
- **Purpose**: What you found
- **Format**: Primarily visual (figures, tables, charts)
- **Include**:
  - Key findings (2-4 main results)
  - Statistical significance
  - Visual evidence

#### 5. Discussion/Conclusions
- **Purpose**: What it means
- **Length**: 100-200 words
- **Include**:
  - Interpretation
  - Implications
  - Limitations
  - Future work

#### 6. References
- **Format**: Small font, abbreviated citations
- **Include**: Key citations only (5-10)
- **Style**: Any consistent style

### Optional Sections
- **Abstract**: Sometimes included, often omitted
- **Acknowledgments**: Funding, collaborators
- **Future Work**: Next steps

---

## Visual Elements

### Figures and Plots

**Principles**:
1. **Simplify**: Remove clutter, emphasize key points
2. **Enlarge**: Make larger than in paper
3. **Label clearly**: Large axis labels, legends
4. **Standalone**: Each figure tells a complete story
5. **Raster resolution**: Follow print-provider requirements at final physical size

**Figure Types**:
- **Photographs**: High quality, cropped appropriately
- **Graphs**: Bar charts, line plots, scatter plots
- **Heatmaps**: Use colorblind-safe colormaps
- **Schematics**: Diagrams, flowcharts
- **Tables**: Simple tables (complex tables → figure)

### Tables

**When to Use**:
- Precise numerical values needed
- Comparisons across conditions
- Summary statistics

**Best Practices**:
- **Keep simple**: 3-5 columns, 5-10 rows maximum
- **Large fonts**: Same size as body text
- **Clear headers**: Bold column/row headers
- **Alternating rows**: Light shading for readability
- **Minimal lines**: Horizontal lines only (no vertical)

### Icons and Graphics

**Use**:
- Icons for visual interest (methods, concepts)
- Simple graphics to break text
- Arrows to guide flow

**Sources**:
- Noun Project: https://thenounproject.com/
- BioRender: https://biorender.com/ (scientific illustrations)
- Font Awesome: https://fontawesome.com/ (icons)

**Caution**: Check the license and publication permissions for each asset. A tool subscription does not imply unrestricted redistribution rights.

---

## LaTeX Poster Packages

### beamerposter

**Description**: Extension of Beamer for posters  
**Best For**: Academic conferences, classic layout  
**Pros**: 
- Familiar to Beamer users
- Clean, professional appearance
- Many themes available

**Cons**:
- Less flexible than tikzposter
- Can be verbose

**Template**: `assets/posters/beamerposter_academic.tex`

**Example Usage**:
```latex
\documentclass[final]{beamer}
\usepackage[size=a0,scale=1.24]{beamerposter}
\usetheme{Berlin}
```

---

### tikzposter

**Description**: Modern poster package using TikZ  
**Best For**: Colorful, modern designs  
**Pros**:
- Highly customizable
- Modern, attractive themes
- Block-based layout

**Cons**:
- Steeper learning curve
- Can be slow to compile

**Bundled template**: None. Start from the current `tikzposter` package documentation or an event-provided template.

**Example Usage**:
```latex
\documentclass[25pt, a0paper, portrait]{tikzposter}
\usetheme{Autumn}
\usecolorstyle{Denmark}
```

---

### baposter

**Description**: Box-and-poster system  
**Best For**: Structured, multi-column layouts  
**Pros**:
- Excellent column control
- Header boxes, structured layout
- Good for dense content

**Cons**:
- Complex syntax
- Less commonly used

**Bundled template**: None. Start from the current `baposter` package documentation or an event-provided template.

**Example Usage**:
```latex
\documentclass[a0paper,portrait]{baposter}
```

---

## Printing and File Preparation

### File Format

**For Printing**:
- **PDF**: Universal standard
- **Raster resolution**: Follow the print provider at final physical size; retain vector text and plots where possible
- **Color space**: Use the profile and color mode specified by the print provider
- **Embed fonts**: Ensure all fonts embedded
- **Transparency**: Inspect the print proof; flatten only when required by the provider or output standard

### Print Quality Checks

Before printing:
1. **Proofread**: Check for typos, errors
2. **Colors**: Check in print preview
3. **Resolution**: Zoom to 100%, check figure quality
4. **Margins**: Verify nothing cut off
5. **Test print**: Print a reduced proof for layout and an actual-size crop for type/figure readability

### Print Providers

**Options**:
1. **University print shop**: Often cheapest, convenient
2. **FedEx Office**: Widely available
3. **Online services**: 
   - Vistaprint
   - Printful
   - Academic Poster Printing (specialized)

**Cost**: Obtain a current quote for size, material, turnaround, and delivery.

### Paper Types

| Paper Type | Description | Best For |
|-----------|-------------|----------|
| **Matte** | Non-reflective finish | Well-lit venues, minimal glare |
| **Glossy** | Shiny, vibrant colors | Photos, colorful figures |
| **Satin/Semi-gloss** | Between matte and glossy | Balanced option (recommended) |
| **Fabric** | Wrinkle-resistant, rollable | Travel, re-use |

**Recommendation**: **Satin or matte** for most academic posters

---

## QR Codes

### What to Include

Generate QR codes linking to:
- **Paper PDF**: Published or preprint
- **Supplementary materials**: Data, code, videos
- **Personal website**: Lab or researcher page
- **Video abstract**: 1-2 minute video summary
- **Online version**: Interactive poster

### Placement

- **Common locations**: 
  - Bottom right corner
  - Next to references
  - Near contact information
- **Size**: 3-4 inches (7-10 cm) square
- **Label**: "Scan for paper" or "More info"

### QR Code Generation
The [qrcode package](https://ctan.org/pkg/qrcode) generates a static code locally in LaTeX. Replace the illustrative URL before enabling the template code, then scan the final exported PDF and a print-size crop. A successful compile does not establish that the destination exists or is appropriate to share.

---

## Design Best Practices

### Do's

✓ **Use large fonts** (28pt+ for body text)  
✓ **Keep text minimal** (30-40% of poster)  
✓ **Use visuals** (60-70% figures, plots, images)  
✓ **Tell a story** (clear narrative flow)  
✓ **Colorblind-safe colors**  
✓ **Test readability** (view from 6 feet away)  
✓ **Include contact info** (email, QR code)  
✓ **Proofread** (multiple times!)

### Don'ts

✗ **Don't use small fonts** (<24pt body text)  
✗ **Don't overcrowd** (leave white space)  
✗ **Don't use complex tables** (simplify or visualize)  
✗ **Don't use full paragraphs** (use bullets)  
✗ **Don't use many fonts** (1-2 max)  
✗ **Don't use low-res images** (<300 dpi)  
✗ **Don't use red-green contrasts** (colorblind issue)  
✗ **Don't make it a paper** (posters ≠ papers)

---

## Poster Presentation Tips

### During the Poster Session

1. **Stand by your poster**: Be available, engaged
2. **Elevator pitch ready**: 1-2 minute summary prepared
3. **Different depths**: Short version (1 min), medium (3 min), deep dive (10 min)
4. **Engage visitors**: Ask questions, invite discussion
5. **Business cards**: Have them ready
6. **Notebook**: Record feedback, questions
7. **Handouts**: Optional 1-page summary (with QR code)

### Talking Through Your Poster

**30-second version**:
- What is the problem?
- What did you do?
- What did you find?

**2-minute version**:
- Background + motivation
- Methods (briefly)
- Key result (show main figure)
- Conclusion + implications

**5+ minute version**:
- Full walkthrough
- Address specific questions
- Discuss limitations, future work

---

## Accessibility Considerations

### Visual Accessibility

1. **Color contrast**: Measure text/background contrast; WCAG 2.2 uses 4.5:1 for ordinary text and 3:1 for large text (https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html). Print conditions and viewing distance still need testing.
2. **Colorblind-safe**: Use Okabe-Ito or similar palettes
3. **Font size**: Large enough to read from distance
4. **Font choice**: Clear, sans-serif fonts
5. **Alt text**: Consider providing text description

### Physical Accessibility

1. **Mounting height**: Low enough for wheelchair users to read bottom
2. **QR codes**: Provide alternative (short URL, handout)

---

## Checklist Before Printing

- [ ] Proofread all text (typos, grammar)
- [ ] Check author names and affiliations
- [ ] Verify all figures are high resolution (300+ dpi)
- [ ] Ensure colorblind-safe color schemes
- [ ] Test actual-size text and figure crops at the intended viewing distance
- [ ] Verify poster dimensions match conference requirements
- [ ] Check that fonts are embedded in PDF
- [ ] Include contact information (email, QR code)
- [ ] Add institutional logo
- [ ] Verify references are accurate
- [ ] Ensure figures have clear labels and captions
- [ ] Check that layout is not too dense (adequate white space)
- [ ] Verify QR codes work (test scan)
- [ ] Confirm file is high-resolution PDF
- [ ] Get feedback from colleagues

---

## Example Poster Layouts

### Layout 1: Two-Column (Recommended for Most)

```
+----------------------------------------+
|              TITLE                     |
|      Authors & Affiliations            |
+----------------------------------------+
|  INTRO    |  RESULTS                   |
|           |                            |
|  METHODS  |  RESULTS (cont.)           |
|           |                            |
|           |  DISCUSSION/CONCLUSIONS    |
+----------------------------------------+
|        REFERENCES    |    QR CODE      |
+----------------------------------------+
```

### Layout 2: Three-Column

```
+---------------------------------------+
|              TITLE                    |
|      Authors & Affiliations           |
+---------------------------------------+
| INTRO  | RESULTS | DISCUSSION         |
|        |         |                    |
| METHOD | RESULTS | CONCLUSIONS        |
|        |         |                    |
|        | RESULTS | FUTURE WORK        |
+---------------------------------------+
|    REFERENCES       |   QR CODE       |
+---------------------------------------+
```

### Layout 3: Horizontal Flow

```
+----------------------------------------+
|              TITLE                     |
|      Authors & Affiliations            |
+----------------------------------------+
|  INTRODUCTION    |    METHODS          |
+----------------------------------------+
|           RESULTS                      |
|    (large figure spanning width)       |
+----------------------------------------+
|  DISCUSSION      |   CONCLUSIONS       |
+----------------------------------------+
|        REFERENCES    |    QR CODE      |
+----------------------------------------+
```

---

## Resources

### LaTeX Templates
- `assets/posters/beamerposter_academic.tex`

This is the only poster template bundled with the skill. `tikzposter` and `baposter` remain possible external authoring packages, but no local templates are provided for them.

### Online Resources
- Better Posters Blog: https://betterposters.blogspot.com/
- Colorblind Safe Palettes: https://colorbrewer2.org/
- BioRender (scientific illustrations): https://biorender.com/
- Poster Design Guide (Colin Purrington): https://colinpurrington.com/tips/poster-design/

### Tools
- **Inkscape**: Free vector graphics editor
- **PowerPoint**: Surprisingly popular for posters
- **Illustrator**: Professional design tool
- **LaTeX**: Best for reproducibility, version control

---

## Summary

**Key Takeaways**:

1. **Size**: Verify conference requirements (typically A0 or 36"×48")
2. **Fonts**: Large (28pt+ body, 72pt+ title)
3. **Layout**: 2-3 columns, generous white space
4. **Visuals**: 60-70% visual content
5. **Colors**: Colorblind-safe, high contrast
6. **Content**: Tell a story, keep text minimal
7. **Quality**: 300+ dpi, test print
8. **Accessibility**: Readable from distance, clear hierarchy

**Remember**: A poster is **not a paper** - it's a visual summary designed to spark conversations!


````

<a id="resource-93c4dddf707d9049"></a>

### `references/reviewer_expectations.md`

<!-- embedded-resource: {"path":"references/reviewer_expectations.md","encoding":"utf-8","bytes":5372,"sha256":"67537d2d6e8e9efe112677405fcee119a5d4e84cdbc291002e6dd4b9cb20e6ed"} -->
````markdown
# Reviewer Expectations and Rebuttals

**Reviewed: 2026-10-01.** This is a self-review aid, not a prediction of scores,
acceptance, reviewer counts, or turnaround times. Obtain the actual review form
for the venue, contribution type, and cycle.

## Primary sources

- Nature editorial criteria: https://www.nature.com/nature/for-authors/editorial-criteria-and-processes
- Cell author instructions: https://www.cell.com/cell/authors
- NeurIPS 2026 handbook: https://neurips.cc/Conferences/2026/MainTrackHandbook
- ICML 2026 instructions: https://icml.cc/Conferences/2026/AuthorInstructions
- ICLR 2026 guide: https://iclr.cc/Conferences/2026/AuthorGuide
- CVPR 2026 guidelines: https://cvpr.thecvf.com/Conferences/2026/AuthorGuidelines
- CHI 2026 review process: https://chi2026.acm.org/papers-review-process/
- ARR current call: https://aclrollingreview.org/cfp
- Medical reporting resources: `medical_journal_styles.md`

## Evaluate the contribution on its terms

| Contribution | Questions to ask |
|---|---|
| Multidisciplinary finding | Is its significance clear outside the specialty? Are claims supported by appropriate controls and uncertainty? |
| Mechanistic biology | Which alternatives does the design distinguish? Are perturbation, rescue, measurement, and replication appropriate? |
| Clinical research | Are design, estimand, population, precision, harms, bias, and applicability clear? |
| ML method or analysis | Are assumptions, comparisons, tuning, evaluation, and reproducibility adequate for the claim? |
| HCI | Does evidence support the stated empirical, design, theoretical, or methodological contribution? |
| NLP | Are tasks/languages, data, metrics, human evaluation where relevant, and failure modes properly characterized? |
| Mining/IR systems | Are scale, resource use, effectiveness, and real-world claims evaluated under stated conditions? |

Do not assign invented fixed “Critical/High/Moderate” official weights. Scientific
soundness is not demonstrated by checklist completion, a large sample alone, a
small P value, animal work, or a state-of-the-art benchmark win. Novel insight,
negative findings, theoretical work, and other contributions may be in scope.

## Common substantive concerns

- Claims exceed the design, analysis, data coverage, or uncertainty.
- Important controls, assumptions, alternative explanations, or baselines are missing.
- Data splitting, tuning, exclusions, missingness, or outcome selection compromise inference.
- Methods are insufficiently specified for interpretation or reproduction.
- Related work, overlapping submissions, or access restrictions are misrepresented.
- Ethical review, consent, disclosures, or privacy protections are inadequately reported.

A failure to beat a benchmark, a small numeric improvement, an older comparator,
or one dataset is not by itself a universal rejection rule. Judge whether the
evidence is adequate for the actual claim.

## Rebuttal contract comes first

Check the response format, anonymity, word/page limit, permitted links, new-data
policy, revision policy, and deadline before drafting. Examples:

- ICML 2026 permits author responses but no revised paper during author feedback;
  its instructions explicitly encourage prioritizing substantive concerns.
- CVPR 2026 uses a one-page anonymous rebuttal and restricts external links and
  new contributions or unrequested experimental results.
- ICLR 2026 allows documented revisions under its discussion rules.
- CHI 2026 has a specified revise-and-resubmit process for invited papers.

A general suggestion to “do every requested experiment now” must not override
these rules or the authors' research scope.

## Evidence-based response workflow

1. Separate factual misunderstandings, unclear exposition, methodological
   problems, and requests for expanded scope.
2. Identify what can be corrected, clarified, or tested within the allowed stage.
3. Give the evidence and exact manuscript location for each material response.
4. Label new analyses, planned work, and untested hypotheses distinctly.
5. State remaining limitations without promising nonexistent results.
6. Check all response and supplementary files for identity leaks when required.

Illustrative response pattern:

```text
Concern: [reviewer's substantive point]
Response: [agreement, clarification, or justified disagreement]
Evidence: [existing analysis or actually completed allowed new analysis]
Change: [specific text/table/figure and location, if revisions are allowed]
Remaining limit: [what the evidence still does not establish]
```

For a precision concern, give the prespecified sample-size rationale and the
observed confidence interval. Do not use observed/post hoc power or the favorable
direction of a noisy estimate as proof of adequate evidence. For a method concern,
show the relevant diagnostic or bounded correction; do not fabricate a rescue
experiment, deployment, participant quotation, or benchmark comparison.

## Human and policy responsibilities

Authors remain responsible for accurate responses and submission decisions.
Follow the venue's rules on AI use and confidential material. This guide does not
authorize an agent to submit a review, contact reviewers, or upload a manuscript.
Journal-specific policies may restrict permitted assistance; see the medical
reference for JAMA's current exceptions.

````

<a id="resource-1612c59dd217f17c"></a>

### `references/venue_writing_styles.md`

<!-- embedded-resource: {"path":"references/venue_writing_styles.md","encoding":"utf-8","bytes":4370,"sha256":"40da3f71c383d2fcbf1755a5101ef33c0af8a5e03fe39ec58c07daa327bd1faf"} -->
````markdown
# Writing Across Venues

**Reviewed: 2026-10-01.** These are drafting choices, not official acceptance
criteria or mandatory structures. Follow the exact journal/track instructions
in `journals_formatting.md` and `conferences_formatting.md`.

## Match audience and contribution

| Audience | What to make explicit | Specialist reference |
|---|---|---|
| Multidisciplinary science | The scientific problem and supported implications outside the specialty | `nature_science_style.md` |
| Biological research | The question, evidence for mechanism, resources, and alternatives | `cell_press_style.md` |
| Clinical research | Population, design, estimand, uncertainty, harms, and clinical relevance | `medical_journal_styles.md` |
| ML and vision research | Contribution, assumptions, evaluation conditions, and reproducibility | `ml_conference_style.md` |
| NLP, HCI, mining/IR | Contribution appropriate to the track, evaluation, participants/data, and implications | `cs_conference_style.md` |

Venue choice should not change the underlying evidence. Do not upgrade an
association to a causal mechanism, remove uncertainty to sound confident, or
invent benchmark wins to imitate a conference abstract.

## Abstract and summary

Resolve the article type before choosing headings or numerical limits.
Nature's referenced Article summary differs from Cell's citation-free Summary.
Medical journals have different structured headings; a publisher-wide IMRaD
formula is insufficient. Cell's eTOC/In Brief is a separate short summary from
its Summary, and Highlights have character limits.

For a broad audience, use fewer unexplained terms and explain why the finding
matters. For specialists, preserve the technical conditions required to assess
the claim. Neither choice requires removing essential methods or quantitative
results. Replace stock adjectives with the actual supported contribution.

## Structure

Choose sections that expose the reasoning and evidence. An empirical paper may
use Introduction, Methods, Results, and Discussion; a theory paper may place
assumptions, theorem, proof, and implications at its center. A qualitative HCI
paper may organize findings by themes with an explicit analytic method.

Contribution bullets, conceptual figures, separate related-work sections, and
paragraph counts are optional conventions unless the exact call requires them.
Use the space needed for evaluation rather than filling a fixed template quota.

## Evidence language

- Use “we observed” for the measured result and distinguish the interpretation.
- Use causal language only when the design and stated identification assumptions
  support it; neither sample size nor journal prestige grants causality.
- Report uncertainty and failed or null findings alongside positive findings.
- Make the scope explicit: population, task, measurement, setting, and time horizon.
- Avoid “similar,” “equivalent,” or “safe” based only on non-significant tests.

## Adapting a manuscript

1. Check the target's overlap, prior-publication, and simultaneous-submission policy.
2. Preserve the research question, data provenance, analyses, and claim strength.
3. Restructure for the new audience and page/word budget.
4. Keep evidence essential to evaluation in the main text; use supplements as allowed.
5. Recheck citation style, reporting checklists, declarations, and anonymization.
6. Inspect the rendered result and submission preview.

Changing venue is not permission to recycle a published paper without disclosure,
conceal a related submission, or invent additional experiments.

## Voice and graphics

Prefer direct sentences with a clear subject. First person and passive voice can
both be appropriate; there is no publisher-wide requirement that IEEE prose be
passive or all medical prose avoid first person. Follow an actual house rule if
one applies.

Use graphics to explain evidence or the argument, not as decoration. A conceptual
model should show which links are established and which are hypotheses. Figures
must remain readable, quantitatively honest, and understandable without relying
on color alone.

The bundled examples use placeholders and fictional drafting situations. They
are unexecuted writing demonstrations and must not be cited as research evidence.
See `reviewer_expectations.md` for evidence-focused self-review and rebuttals.

````

<a id="resource-afde410a53998e99"></a>

### `scripts/customize_template.py`

<!-- embedded-resource: {"path":"scripts/customize_template.py","encoding":"utf-8","bytes":7446,"sha256":"4ccb452b44583d48845216da4688c11f436342d81f54ea59bf2c72b8f5e689cb"} -->
````python
#!/usr/bin/env python3
"""
Customize Template Script
Customize LaTeX templates with author information and project details.

Usage:
    python customize_template.py --template nature_article.tex --output my_paper.tex
    python customize_template.py --template nature_article.tex --title "My Research" --output my_paper.tex
    python customize_template.py --interactive
"""

import argparse
import re
from pathlib import Path

def get_skill_path():
    """Get the path to the venue-templates skill directory."""
    script_dir = Path(__file__).parent
    skill_dir = script_dir.parent
    return skill_dir

def find_template(template_name):
    """Find template file in assets directory."""
    if Path(template_name).name != template_name or not template_name.endswith('.tex'):
        return None
    skill_path = get_skill_path()
    assets_path = skill_path / "assets"
    
    # Search in all subdirectories
    for subdir in ["journals", "posters", "grants"]:
        template_path = assets_path / subdir / template_name
        if template_path.is_file():
            return template_path
    
    return None

def customize_template(template_path, output_path, **kwargs):
    """Customize a template with provided information."""
    
    # Read template
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace placeholders
    replacements = {
        'title': (
            [r'Insert Your Title Here[^}]*', r'Your [^}]*Title[^}]*Here[^}]*',
             r'Your Paper Title: Concise and Descriptive \\\\ \(Maximum Two Lines\)'],
            kwargs.get('title', '')
        ),
        'authors': (
            [re.escape(r'First Author\textsuperscript{1}, Second Author\textsuperscript{1,2}, Third Author\textsuperscript{2,*}'),
             re.escape(r'First Author\inst{1}, Second Author\inst{1,2}, Third Author\inst{2}')],
            kwargs.get('authors', '')
        ),
        'affiliations': (
            [r'Department Name, Institution Name, City, State[^\\}\n]*',
             r'Department of [^,}\n]*, University Name[^\\}\n]*'],
            kwargs.get('affiliations', '')
        ),
        'email': (
            [r'first\.author@university\.edu',
             r'\[email protected\]'],
            kwargs.get('email', '')
        )
    }
    
    # Apply replacements
    modified = False
    for key, (patterns, replacement) in replacements.items():
        if replacement:
            for pattern in patterns:
                if re.search(pattern, content):
                    # A function replacement preserves literal LaTeX backslashes;
                    # a replacement string would interpret \1, \t, or \n.
                    content = re.sub(pattern, lambda _match: replacement, content, count=1)
                    modified = True
                    print(f"[OK] Replaced {key}")
                    break
    
    # Write output
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    if modified:
        print(f"\n[OK] Customized template saved to: {output_path}")
    else:
        print(f"\n[WARN]  Template copied to: {output_path}")
        print("   No customizations applied (no matching placeholders found or no values provided)")
    
    print(f"\nNext steps:")
    print(f"1. Open {output_path} in your LaTeX editor")
    print(f"2. Replace remaining placeholders")
    print(f"3. Add your content")
    print(f"4. Compile with pdflatex or your preferred LaTeX compiler")

def interactive_mode():
    """Run in interactive mode."""
    print("\n=== Template Customization (Interactive Mode) ===\n")
    
    # List available templates
    skill_path = get_skill_path()
    assets_path = skill_path / "assets"
    
    print("Available templates:\n")
    templates = []
    for i, subdir in enumerate(["journals", "posters", "grants"], 1):
        subdir_path = assets_path / subdir
        if subdir_path.exists():
            print(f"{subdir.upper()}:")
            for j, template_file in enumerate(sorted(subdir_path.glob("*.tex")), 1):
                templates.append(template_file)
                print(f"  {len(templates)}. {template_file.name}")
    
    print()
    
    # Select template
    while True:
        try:
            choice = int(input(f"Select template (1-{len(templates)}): "))
            if 1 <= choice <= len(templates):
                template_path = templates[choice - 1]
                break
            else:
                print(f"Please enter a number between 1 and {len(templates)}")
        except ValueError:
            print("Please enter a valid number")
    
    print(f"\nSelected: {template_path.name}\n")
    
    # Get customization info
    title = input("Paper title (press Enter to skip): ").strip()
    authors = input("Authors (e.g., 'John Doe, Jane Smith') (press Enter to skip): ").strip()
    affiliations = input("Affiliations (press Enter to skip): ").strip()
    email = input("Corresponding email (press Enter to skip): ").strip()
    
    # Output file
    default_output = f"my_{template_path.stem}.tex"
    output = input(f"Output filename [{default_output}]: ").strip()
    if not output:
        output = default_output
    
    output_path = Path(output)
    
    # Customize
    print()
    customize_template(
        template_path,
        output_path,
        title=title,
        authors=authors,
        affiliations=affiliations,
        email=email
    )

def main():
    parser = argparse.ArgumentParser(
        description="Customize LaTeX templates with author and project information",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --interactive
  %(prog)s --template nature_article.tex --output my_paper.tex
  %(prog)s --template neurips_article.tex --title "My ML Research" --output my_neurips.tex
        """
    )
    
    parser.add_argument('--template', type=str, help='Template filename')
    parser.add_argument('--output', type=str, help='Output filename')
    parser.add_argument('--title', type=str, help='Paper title')
    parser.add_argument('--authors', type=str, help='Author names')
    parser.add_argument('--affiliations', type=str, help='Institutions/affiliations')
    parser.add_argument('--email', type=str, help='Corresponding author email')
    parser.add_argument('--interactive', action='store_true', help='Run in interactive mode')
    
    args = parser.parse_args()
    
    # Interactive mode
    if args.interactive:
        interactive_mode()
        return 0
    
    # Command-line mode
    if not args.template or not args.output:
        print("Error: --template and --output are required (or use --interactive)")
        parser.print_help()
        return 2
    
    # Find template
    template_path = find_template(args.template)
    if not template_path:
        print(f"Error: Template '{args.template}' not found")
        print("\nSearched in:")
        skill_path = get_skill_path()
        for subdir in ["journals", "posters", "grants"]:
            print(f"  - {skill_path}/assets/{subdir}/")
        return 2
    
    # Customize
    output_path = Path(args.output)
    customize_template(
        template_path,
        output_path,
        title=args.title,
        authors=args.authors,
        affiliations=args.affiliations,
        email=args.email
    )
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-f3c27177a2220eb5"></a>

### `scripts/query_template.py`

<!-- embedded-resource: {"path":"scripts/query_template.py","encoding":"utf-8","bytes":8048,"sha256":"80b6de787685b723d28831fa0271ee56866f2f0e31cb33bab0c1fb484dae7c7a"} -->
````python
#!/usr/bin/env python3
"""List and query the templates actually bundled with venue-templates.

Examples:
    python scripts/query_template.py --list-all
    python scripts/query_template.py --venue NeurIPS --requirements
    python scripts/query_template.py --type grants
    python scripts/query_template.py --keyword author-year
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


CHECKED_DATE = "2026-10-01"

TEMPLATES = {
    "journals": {
        "nature": {
            "file": "nature_article.tex",
            "full_name": "Nature-oriented article scaffold",
            "status": "Generic writing scaffold; not an official Nature template.",
            "source": "https://www.nature.com/nature/for-authors/initial-submission",
            "requirements": "Initial submissions are format-flexible within reason; check the exact article type.",
        },
        "plos-one": {
            "file": "plos_one.tex",
            "full_name": "PLOS ONE-oriented article scaffold",
            "status": "Drafting scaffold; compare with the current official PLOS LaTeX package.",
            "source": "https://journals.plos.org/plosone/s/submission-guidelines",
            "requirements": "Follow the current PLOS ONE submission and file-upload instructions.",
        },
        "neurips-2026": {
            "file": "neurips_article.tex",
            "full_name": "NeurIPS 2026 paper wrapper",
            "status": "Requires the official neurips_2026.sty and checklist files.",
            "source": "https://neurips.cc/Conferences/2026/MainTrackHandbook",
            "requirements": (
                "Main track initial submission: 9 content pages; references, checklist, "
                "and optional technical appendices do not count. Initial submission is anonymous."
            ),
        },
        "elsevier-numeric": {
            "file": "elsarticle-template-num.tex",
            "full_name": "Elsevier elsarticle numeric example",
            "status": "Bundled example; the journal's Guide for Authors controls.",
            "source": "https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions",
            "requirements": "Numeric citations using the bundled elsarticle-num.bst.",
        },
        "elsevier-numeric-names": {
            "file": "elsarticle-template-num-names.tex",
            "full_name": "Elsevier elsarticle numeric-with-names example",
            "status": "Bundled example; the journal's Guide for Authors controls.",
            "source": "https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions",
            "requirements": "Numeric citations with author names supported by elsarticle-num-names.bst; sorting/compression is a natbib option.",
        },
        "elsevier-author-year": {
            "file": "elsarticle-template-harv.tex",
            "full_name": "Elsevier elsarticle author-year example",
            "status": "Bundled example; the journal's Guide for Authors controls.",
            "source": "https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions",
            "requirements": "Author-year citations using the bundled elsarticle-harv.bst.",
        },
    },
    "posters": {
        "beamerposter": {
            "file": "beamerposter_academic.tex",
            "full_name": "Venue-agnostic beamerposter scaffold",
            "status": "Set dimensions and orientation from the event's current presenter instructions.",
            "source": None,
            "requirements": "A0 portrait by default; customize size before use.",
        }
    },
    "grants": {
        "nsf": {
            "file": "nsf_proposal_template.tex",
            "full_name": "NSF narrative planning scaffold",
            "status": "Not an NSF-issued upload package; split components in the submission portal.",
            "source": "https://www.nsf.gov/policies/pappg",
            "requirements": (
                "Check the current PAPPG and solicitation. Use SciENcv for required "
                "senior/key-person forms."
            ),
        },
        "nih-specific-aims": {
            "file": "nih_specific_aims.tex",
            "full_name": "NIH Specific Aims writing scaffold",
            "status": "Drafting scaffold; the NOFO and current application guide control.",
            "source": (
                "https://grants.nih.gov/grants-process/write-application/"
                "how-to-apply-application-guide/page-limits"
            ),
            "requirements": "Specific Aims is generally limited to one page unless the NOFO says otherwise.",
        },
    },
}


def skill_path() -> Path:
    return Path(__file__).resolve().parent.parent


def template_path(category: str, filename: str) -> Path:
    return skill_path() / "assets" / category / filename


def search_templates(
    venue: str | None = None,
    template_type: str | None = None,
    keyword: str | None = None,
) -> list[dict]:
    results = []
    for category_name, category in TEMPLATES.items():
        if template_type and template_type != "all" and category_name != template_type:
            continue

        for template_id, template in category.items():
            searchable = json.dumps(
                {"id": template_id, "category": category_name, **template}
            ).lower()
            if venue and venue.lower() not in searchable:
                continue
            if keyword and keyword.lower() not in searchable:
                continue

            results.append(
                {
                    "id": template_id,
                    "category": category_name,
                    **template,
                }
            )
    return results


def print_template(template: dict, detailed: bool = True) -> None:
    path = template_path(template["category"], template["file"])
    print(f"\n{template['full_name']}")
    print(f"  ID: {template['id']}")
    print(f"  Category: {template['category']}")
    print(f"  File: {path}")
    print(f"  Exists: {'yes' if path.is_file() else 'NO'}")
    if not detailed:
        return

    print(f"  Status: {template['status']}")
    print(f"  Requirements note: {template['requirements']}")
    if template["source"]:
        print(f"  Official source: {template['source']}")
        print(f"  Source checked: {CHECKED_DATE}; recheck before submission")
    else:
        print("  Official source: event-specific presenter instructions required")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Query templates actually bundled with venue-templates"
    )
    parser.add_argument("--venue", help="Venue or agency name")
    parser.add_argument(
        "--type",
        choices=["journals", "posters", "grants", "all"],
        dest="template_type",
        help="Template category",
    )
    parser.add_argument("--keyword", help="Search all template metadata")
    parser.add_argument("--list-all", action="store_true", help="List every template")
    parser.add_argument(
        "--requirements",
        action="store_true",
        help="Show status, requirement note, and official source",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not any([args.list_all, args.venue, args.template_type, args.keyword]):
        print("Specify --list-all, --venue, --type, or --keyword.")
        return 2

    results = search_templates(
        venue=args.venue,
        template_type="all" if args.list_all else args.template_type,
        keyword=args.keyword,
    )
    if not results:
        print("No bundled templates match the query.")
        print("Use the venue's official author instructions when no asset is bundled.")
        return 1

    print(f"Bundled templates: {len(results)}")
    for result in results:
        print_template(result, detailed=args.requirements or not args.list_all)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-313565c57e064b83"></a>

### `scripts/validate_format.py`

<!-- embedded-resource: {"path":"scripts/validate_format.py","encoding":"utf-8","bytes":11755,"sha256":"8909d963c7308f380eee9277ee4652570e736d837505730e77e046dc94e95c91"} -->
````python
#!/usr/bin/env python3
"""Inspect a submission PDF using a verified limit or an explicit source.

This tool does not infer where references or appendices begin and cannot prove
margin or font-size compliance. Supply --content-pages after counting pages
according to the official venue rule.

Examples:
    python scripts/validate_format.py --file paper.pdf --venue icml-2026 \
        --content-pages 8
    python scripts/validate_format.py --file proposal.pdf --max-pages 15 \
        --content-pages 15 --source-url https://www.nsf.gov/policies/pappg
"""

from __future__ import annotations

import argparse
import subprocess
from datetime import datetime, timezone
from pathlib import Path


PRESETS = {
    "neurips-2026": {
        "max_content_pages": 9,
        "excluded": "references, checklist, and optional technical appendices; omit acknowledgments for review",
        "source": "https://neurips.cc/Conferences/2026/MainTrackHandbook",
        "checked": "2026-10-01",
    },
    "icml-2026": {
        "max_content_pages": 8,
        "excluded": "references and appendices",
        "source": "https://icml.cc/Conferences/2026/AuthorInstructions",
        "checked": "2026-10-01",
    },
    "iclr-2026": {
        "max_content_pages": 9,
        "excluded": "references and appendices",
        "source": "https://iclr.cc/Conferences/2026/AuthorGuide",
        "checked": "2026-10-01",
    },
    "cvpr-2026": {
        "max_content_pages": 8,
        "excluded": "cited references only",
        "source": "https://cvpr.thecvf.com/Conferences/2026/AuthorGuidelines",
        "checked": "2026-10-01",
    },
    "nsf-standard": {
        "max_content_pages": 15,
        "excluded": "all separately uploaded proposal components",
        "source": "https://www.nsf.gov/policies/pappg",
        "checked": "2026-10-01",
    },
    "nih-r01": {
        "max_content_pages": 12,
        "excluded": "all attachments outside the Research Strategy",
        "source": (
            "https://grants.nih.gov/grants-process/write-application/"
            "how-to-apply-application-guide/page-limits"
        ),
        "checked": "2026-10-01",
    },
}


def run_poppler(command: str, pdf_path: Path) -> subprocess.CompletedProcess[str] | None:
    try:
        return subprocess.run(
            [command, str(pdf_path.resolve())],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
    except FileNotFoundError:
        return None
    except subprocess.TimeoutExpired as error:
        raise RuntimeError(f"{command} timed out after 30 seconds") from error
    except subprocess.CalledProcessError as error:
        message = error.stderr.strip() or str(error)
        raise RuntimeError(f"{command} failed: {message}") from error


def pdf_info(pdf_path: Path) -> dict[str, str] | None:
    result = run_poppler("pdfinfo", pdf_path)
    if result is None:
        return None

    info = {}
    for line in result.stdout.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            info[key.strip()] = value.strip()
    return info


def embedded_fonts(pdf_path: Path) -> list[dict[str, str | bool]] | None:
    """Read all font rows, including fonts whose Poppler `emb` column is no."""
    result = run_poppler("pdffonts", pdf_path)
    if result is None:
        return None

    fonts = []
    for line in result.stdout.splitlines()[2:]:
        fields = line.split()
        if not fields:
            continue
        # Type can contain spaces ("CID TrueType", "Type 1"). The last
        # five columns are always emb, sub, uni, object number, generation.
        if len(fields) < 7 or fields[-5] not in {"yes", "no"}:
            raise RuntimeError("Unrecognized pdffonts row; inspect font output manually")
        fonts.append({"name": fields[0], "embedded": fields[-5] == "yes"})
    return fonts


def page_count_result(
    total_pages: int | None,
    content_pages: int | None,
    max_content_pages: int | None,
    excluded: str | None,
) -> dict[str, str]:
    if total_pages is None:
        return {
            "status": "skip",
            "message": "pdfinfo is unavailable; install Poppler to inspect the PDF.",
        }
    if max_content_pages is None:
        return {
            "status": "info",
            "message": (
                f"Total PDF pages: {total_pages}. No limit was supplied; verify the "
                "official instructions manually."
            ),
        }
    if content_pages is None:
        exclusion_note = f" Excluded scope: {excluded}." if excluded else ""
        return {
            "status": "manual",
            "message": (
                f"Total PDF pages: {total_pages}; maximum content pages: "
                f"{max_content_pages}.{exclusion_note} Re-run with --content-pages "
                "after counting according to the official rule."
            ),
        }
    if content_pages > total_pages:
        return {
            "status": "fail",
            "message": (
                f"Reported content pages ({content_pages}) exceed total PDF pages "
                f"({total_pages})."
            ),
        }
    if content_pages > max_content_pages:
        return {
            "status": "fail",
            "message": (
                f"Content-page limit exceeded: {content_pages}/{max_content_pages}."
            ),
        }
    return {
        "status": "pass",
        "message": (
            f"Content-page count is within the supplied limit: "
            f"{content_pages}/{max_content_pages}. Total PDF pages: {total_pages}."
        ),
    }


def font_result(fonts: list[dict[str, str | bool]] | None) -> dict[str, str]:
    if fonts is None:
        return {
            "status": "skip",
            "message": "pdffonts is unavailable; install Poppler to list embedded fonts.",
        }
    if not fonts:
        return {
            "status": "manual",
            "message": "No font rows were reported; text may be outlined or rasterized. Inspect manually.",
        }
    missing = sorted({str(font["name"]) for font in fonts if not font["embedded"]})
    if missing:
        return {
            "status": "fail",
            "message": "Fonts not embedded: " + ", ".join(missing) + ". Re-export with fonts embedded.",
        }
    return {
        "status": "info",
        "message": (
            "Embedded font names: "
            + ", ".join(sorted({str(font["name"]) for font in fonts}))
            + ". This does not verify font family or point size compliance."
        ),
    }


def metadata_result(info: dict[str, str] | None) -> dict[str, str]:
    if info is None:
        return {
            "status": "skip",
            "message": "pdfinfo is unavailable; metadata was not inspected.",
        }
    fields = ["Title", "Author", "Creator", "Producer"]
    values = [f"{field}={info[field]!r}" for field in fields if info.get(field)]
    if not values:
        return {"status": "info", "message": "No common identity metadata fields were set."}
    return {
        "status": "manual",
        "message": (
            "PDF metadata: "
            + "; ".join(values)
            + ". Check these fields for blind-review identity leaks."
        ),
    }


def write_report(
    report_path: Path,
    pdf_path: Path,
    source_url: str | None,
    checked: str | None,
    results: dict[str, dict[str, str]],
) -> None:
    lines = [
        "Submission PDF Inspection",
        "=" * 60,
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        f"File: {pdf_path}",
        f"Official source: {source_url or 'not supplied'}",
        f"Preset checked: {checked or 'not applicable'}",
        "",
    ]
    for name, result in results.items():
        lines.extend(
            [
                name.upper(),
                f"Status: {result['status']}",
                result["message"],
                "",
            ]
        )
    report_path.write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inspect page count, fonts, and metadata without claiming full compliance"
    )
    parser.add_argument("--file", required=True, help="PDF file to inspect")
    limits = parser.add_mutually_exclusive_group()
    limits.add_argument("--venue", choices=sorted(PRESETS), help="Dated initial-submission preset")
    limits.add_argument("--max-pages", type=int, help="Explicit maximum content pages")
    parser.add_argument(
        "--content-pages",
        type=int,
        help="Content pages counted manually according to the official rule",
    )
    parser.add_argument("--source-url", help="Official source for an explicit limit")
    parser.add_argument(
        "--check",
        default="page-count,fonts,metadata",
        help="Comma-separated: page-count, fonts, metadata, all",
    )
    parser.add_argument("--report", help="Write a text report")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    pdf_path = Path(args.file)
    if not pdf_path.is_file():
        print(f"Error: file not found: {pdf_path}")
        return 2
    if pdf_path.suffix.lower() != ".pdf":
        print(f"Error: expected a PDF file: {pdf_path}")
        return 2
    if args.max_pages is not None and args.max_pages < 1:
        print("Error: --max-pages must be positive.")
        return 2
    if args.content_pages is not None and args.content_pages < 0:
        print("Error: --content-pages cannot be negative.")
        return 2

    preset = PRESETS.get(args.venue, {})
    max_content_pages = args.max_pages or preset.get("max_content_pages")
    source_url = args.source_url or preset.get("source")
    excluded = preset.get("excluded")
    checked = preset.get("checked")

    if args.max_pages is not None and not source_url:
        print("Warning: supply --source-url so the explicit limit is auditable.")

    checks = {item.strip() for item in args.check.split(",") if item.strip()}
    if not checks:
        print("Error: --check must select at least one inspection.")
        return 2
    allowed = {"page-count", "fonts", "metadata", "all"}
    unknown = checks - allowed
    if unknown:
        print(f"Error: unknown checks: {', '.join(sorted(unknown))}")
        return 2
    if "all" in checks:
        checks = {"page-count", "fonts", "metadata"}

    try:
        info = pdf_info(pdf_path)
        total_pages = int(info["Pages"]) if info and info.get("Pages") else None
        results = {}
        if "page-count" in checks:
            results["page-count"] = page_count_result(
                total_pages,
                args.content_pages,
                max_content_pages,
                excluded,
            )
        if "fonts" in checks:
            results["fonts"] = font_result(embedded_fonts(pdf_path))
        if "metadata" in checks:
            results["metadata"] = metadata_result(info)
    except (RuntimeError, ValueError) as error:
        print(f"Error: {error}")
        return 2

    print(f"File: {pdf_path}")
    if args.venue:
        print(f"Preset: {args.venue} (checked {checked})")
    print(f"Official source: {source_url or 'not supplied'}")
    for name, result in results.items():
        print(f"\n{name.upper()} [{result['status'].upper()}]")
        print(result["message"])

    if args.report:
        report_path = Path(args.report)
        write_report(report_path, pdf_path, source_url, checked, results)
        print(f"\nReport saved to: {report_path}")

    return 1 if any(result["status"] == "fail" for result in results.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())

````
