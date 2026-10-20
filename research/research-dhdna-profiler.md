---
name: research-dhdna-profiler
description: "Applies the DHDNA framework as an exploratory rubric for reasoning and writing patterns in supplied text. Used for explicit requests for DHDNA, cognitive-style reflection, a thinking-pattern profile, or comparisons of textual reasoning. Scores describe evidence in the sample, not validated psychological traits or personal identity."
relations: "research-scholar-evaluation, research-scientific-critical-thinking"
metadata:
  category: "research"
  display-name: "DHDNA Profiler — Text Pattern Annotation"
  source-file: "research/research-dhdna-profiler.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Applies the DHDNA framework as an exploratory rubric for reasoning and writing patterns in supplied text."
---

# DHDNA Profiler — Text Pattern Annotation

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize research-dhdna-profiler --output /tmp/research-dhdna-profiler-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

An exploratory rubric for describing a supplied text using Digital Human DNA (DHDNA) terminology. Its cognitive-fingerprint language is a framework metaphor; it does not establish a unique, stable, or identifiable psychological signature.

Use this workflow for requested reflection on writing. It requires no package, credentials, API call, or MindBook account. It does not reproduce MindBook's scoring engine.

## Sources and scope

The [current publisher page](https://www.ahkstrategies.net/dhdna) names twelve public dimensions as a design vocabulary. The table below maps those names to the existing skill's annotation labels. The observation criteria and score anchors are local conventions, not an upstream validated scoring instrument.

The [DHDNA preprint](https://doi.org/10.5281/zenodo.18736629), *DHDNA: A Framework for Ethical Digital Identity as Inheritable Heritage* (February 23, 2026), states in section 6.3 that validation was limited to internal testing. The [IDNA v2 preprint](https://doi.org/10.5281/zenodo.18807387), *Toward a Unified Theory of Digital Consciousness* (February 27, 2026), proposes the tension pairs in section 4.3/Table 3 and the temporal-attractor model in section 2. Neither source establishes psychometric validity for this skill's annotations. A DOI, product demonstration, or journal submission is not evidence of such validity.

Describe observable reasoning and rhetorical choices. Genre, task, language proficiency, editing, collaboration, and AI assistance can change those choices. Do not infer intelligence, diagnosis, honesty, latent emotions, or a person's stable cognitive architecture from them.

## The 12 annotation dimensions

| # | Skill label | Current publisher label | Evidence to describe in the sample |
| --- | --- | --- | --- |
| 1 | Analytical Depth | Reasoning style | Explicit premises, alternatives, causal arguments, and checks of conclusions |
| 2 | Creative Range | Creative synthesis | Connections, analogies, alternative framings; novelty needs a stated comparison context |
| 3 | Emotional Processing | Emotional architecture | Expressed affect and consideration of others' feelings; not inferred internal emotion |
| 4 | Linguistic Precision | Linguistic signature | Defined terms, clear references, and controlled ambiguity; simple prose can be precise |
| 5 | Ethical Reasoning | Ethical reasoning | Explicit values, affected parties, tradeoffs, and consequences; not moral character |
| 6 | Strategic Thinking | Strategic cognition | Stated goals, constraints, contingencies, and action sequences |
| 7 | Memory Integration | Memory topology | Use of past events or precedents; not memory capacity or historical truth |
| 8 | Social Intelligence | Social intelligence | Audience adaptation and represented perspectives; not actual interpersonal ability |
| 9 | Domain Expertise | Domain expertise | Relevant technical explanations and qualified claims; jargon alone is insufficient, accuracy needs independent checking |
| 10 | Intuitive Reasoning | Intuitive processing | Explicit reliance on impressions or heuristics; missing reasoning alone is not intuition |
| 11 | Temporal Orientation | Temporal awareness | Stated time horizons and links between past, present, and future |
| 12 | Metacognition | Metacognition | Explicit uncertainty, assumptions, limitations, and revision of reasoning |

### The 6 proposed tension pairs

The IDNA preprint proposes these pairings. They are prompts for comparison, not established negative correlations or complementary scales. Rate both independently; both may be high, low, or N/A. Do not derive one score by subtracting the other from ten.

| Pair | Compare the sample's evidence for |
| --- | --- |
| 1 and 10 | Analytical Depth and Intuitive Reasoning |
| 3 and 6 | Emotional Processing and Strategic Thinking |
| 2 and 5 | Creative Range and Ethical Reasoning |
| 4 and 12 | Linguistic Precision and Metacognition |
| 7 and 11 | Memory Integration and Temporal Orientation |
| 8 and 9 | Social Intelligence and Domain Expertise |

## Workflow

### 1. Establish the sample

Use only the text designated for this request. Record a sample label, paragraph or line references, genre, purpose, language, and known editing context. Mark missing context unknown. Distinguish the author's assertions from quoted speech, fictional characters, and copied material; do not attribute all voices to the author.

If the user explicitly requests analysis of specified conversation turns, state that source scope and proceed. If the request leaves the source ambiguous, ask which text to use before expanding to earlier conversations or unrelated files.

### 2. Collect evidence

For each dimension, identify specific quotations and how they support the observation. Include contrary evidence where present. Distinguish lack of expression from lack of opportunity to express it. Do not manufacture quotations or use a fictional narrator as evidence about the writer's personality.

### 3. Annotate all twelve dimensions

Use qualitative observations by default. If numeric scoring is requested, use whole numbers on the local 1–10 rubric with these declared anchors:

- **1–3:** Relevant but limited or weakly developed expression in this sample.
- **4–7:** Explicit, developed expression with some supporting context.
- **8–10:** Sustained, elaborated expression across several relevant passages.
- **N/A:** No suitable evidence or no opportunity to assess; never impute zero or a midpoint.

Explain each numeric choice against the dimension's evidence criterion. These are ordinal judgments, not equal-interval measurements, percentiles, calibrated probabilities, or rankings of ability. Short samples may warrant only a few observations and many N/A entries. Do not force all scores or a dominant pattern.

Attach annotation confidence to each observation: HIGH for multiple unambiguous passages, MEDIUM for a clear but limited example, LOW for ambiguous evidence. Confidence concerns the textual interpretation, not a stable trait. If uncertainty prevents a defensible observation, use N/A instead of speculative scoring.

### 4. Synthesize the text pattern

Identify two or three most evidenced dimensions only when the sample supports them. Discuss the six proposed pairings only where both sides have evidence. A numeric gap, if requested, is a difference between local annotations; it does not identify inner conflict or predict behavior.

Describe the **argument structure** with examples: a sequence of premises, revisiting an idea, connecting topics, or contrasting alternatives. Labels such as linear, spiral, web, dialectic, or fractal are optional metaphors; they are neither exhaustive categories nor a model of the author's mind.

Describe **stated decision steps** only when choices are actually discussed. The order of sentences cannot establish whether a person privately felt, reasoned, or decided first.

### 5. Review and return

Verify every quotation against the sample, every observation against the cited passage, and every N/A against the available context. Check that the synthesis stays about the text. Return a profile in the conversation; export it only when requested.

Use this output template, including all twelve dimensions:

```text
DHDNA TEXT PATTERN PROFILE
Sample: [label and source scope]
Context: [genre, purpose, language, editing context or unknown]
Method: [qualitative, or local ordinal 1–10 rubric]

Dimension | Observation | Score or N/A if requested | Confidence | Quote/location
[one row per dimension; missing evidence remains N/A]

Most evidenced patterns: [supported patterns, or insufficient evidence]
Proposed pair comparisons: [both sides supported, or not assessed]
Argument structure: [description with passage references]
Stated decision steps: [description, or not expressed]
Context and limitations: [alternative explanations and missing evidence]
```

## Worked example

Synthetic sample, one paragraph:

> We could repeat the measurement or replace the sensor. I favor repeating it because the control failed. If the control fails again, we will inspect the wiring. This explanation is tentative: temperature was not recorded.

A manual application supports Analytical Depth (alternatives and a reason), Strategic Thinking (a conditional next step), and Metacognition (a stated limitation). Emotional Processing and Memory Integration are N/A: this sample offers no suitable evidence for them. Intuitive Reasoning is N/A, not a low score inferred from the presence of analysis. Linguistic Precision can be discussed from the explicit referents and conditional wording. Domain accuracy remains unchecked; the paragraph does not establish the writer's expertise. There is insufficient material to characterize a stable thinking style or predict a choice.

This is an illustrative annotation, not a validated reference profile or a benchmark of rater agreement.

## Comparing samples

First compare genre, prompt, length, language, editing context, and opportunities to express each dimension. When these differ, describe the resulting sample differences without attributing them to authors. Compare evidence dimension by dimension; preserve N/A and avoid composite totals, average-person rankings, predicted compatibility, or imagined interpersonal conversations presented as findings.

For self-reflection, state which designated turns or samples were used. Conversational writing for an AI may differ from other writing. For repeated samples, keep the annotation protocol and context comparable and distinguish observed changes from changes in elicitation or rater judgment. See [advanced profiling](#resource-69474f5d7e5efb11) for genre lenses, longitudinal limits, and compact notation.

## Boundaries

- Analyze the supplied text, including third-party text, as text. State that observations do not establish attributes of its author.
- Do not use this rubric for hiring, promotion, admission, clinical, disciplinary, or credit decisions. Offer direct, task-relevant review of the writing or evidence instead.
- Do not retrieve extra personal material, upload samples to MindBook or other services, or save profiles without the user's instruction. This skill makes no offline-processing or retention guarantee about its host application.
- Do not describe changing sample annotations as cognitive growth, decline, identity, or a diagnosis. Neither a high score nor a low score is a measure of intelligence or human worth.

## Attribution

Original skill author: [AHK Strategies](https://www.ahkstrategies.net/). Related product: [MindBook](https://themindbook.app/). These public links are references, not service integrations. The skill's MIT license does not relicense the linked research or product.

## Runtime notes

### Declared tool interfaces

`Read Write`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/advanced-profiling.md`](#resource-69474f5d7e5efb11)

<a id="resource-69474f5d7e5efb11"></a>

### `references/advanced-profiling.md`

<!-- embedded-resource: {"path":"references/advanced-profiling.md","encoding":"utf-8","bytes":4412,"sha256":"b9cec781d2899e31092ef3cb6533922063a415a80d853a5da62e1406a6b46b3a"} -->
````markdown
# DHDNA Profiler — Advanced Reference

## Genre lenses

These are local reading prompts, not empirically established genre norms or expected profiles. Review all twelve dimensions; a focus list never justifies filling the others with low scores. Do not assume a topology from the genre.

| Context | Useful dimensions | Evidence to inspect |
| --- | --- | --- |
| Academic writing | Analytical Depth, Linguistic Precision, Domain Expertise, Metacognition | Argument structure, defined terms, justified methods, limitations; check cited sources separately |
| Creative writing | Creative Range, Emotional Processing, Linguistic Precision, Intuitive Reasoning | Analogies, narrative structure, expressed affect, explicitly intuitive choices; separate narrator, character, and author |
| Business communication | Strategic Thinking, Social Intelligence, Temporal Orientation, Analytical Depth | Alternatives, stakeholders, contingencies, and time horizons |
| Technical documentation | Analytical Depth, Domain Expertise, Linguistic Precision, Metacognition | Explanations, disambiguation, prerequisites, and acknowledged failure modes; verify technical correctness independently |
| Personal reflection | Emotional Processing, Metacognition, Memory Integration, Temporal Orientation | Expressed affect, revisions, recollections, and time references; do not infer health status |

## Dispersion of annotated scores

Prefer showing the per-dimension observations and missing entries. The local 1–10 scores are ordinal and cover different constructs; equal spacing and cross-dimension comparability have not been established. Their mean or standard deviation can change with arbitrary coding choices and should not be presented as a psychological summary.

If a user explicitly requests arithmetic dispersion, state this assumption and list the included dimensions, N/A exclusions, and whether population or sample SD was used. Never substitute zero for N/A. A single observed dimension cannot supply sample SD; an empty set supplies neither mean nor SD. No 1.5/3.0 cutoff establishes specialization, innovation, vulnerability, or blind spots. Standard deviation is not information-theoretic entropy.

## Repeated samples and the 4D-DHDNA proposal

The [IDNA v2 preprint](https://doi.org/10.5281/zenodo.18807387), section **2**, introduces the fourth-string temporal-attractor theory. This theoretical extension is not a validated longitudinal measurement or forecasting procedure. A time series of this skill's annotations does not implement its model or estimate its parameters.

For requested repeated-sample reflection:

1. Record the dates, designated source passages, prompt, genre, length, language, editing context, and annotation convention.
2. Describe each sample's evidence separately before comparing it.
3. Compare only dimensions with suitable evidence in both samples; preserve missingness.
4. Discuss context and rater changes that could explain the difference. When multiple raters are used, retain their separate annotations and disagreements rather than hiding them in a mean.
5. State changes as changes in the observed writing. Do not extrapolate a future psychological state, cognitive growth, or decline.

## Compact notation

Prefer dimension numbers from the main skill to avoid ambiguity between local labels and the publisher's updated names. Include a legend and sample identifier. The following is a **synthetic notation example**, not a psychological result:

```text
Sample S1; local ordinal rubric; scores supplied for illustration
D1=7 D2=NA D3=NA D4=6 D5=NA D6=7
D7=NA D8=NA D9=NA D10=NA D11=5 D12=7
```

The notation is only a compact record of annotations. It does not replace quotations, per-dimension confidence, source context, or a rationale. It cannot identify an occupation or individual.

## Review provenance

Reviewed September 30, 2026 against the [publisher's twelve public dimensions](https://www.ahkstrategies.net/dhdna), the [DHDNA preprint record](https://zenodo.org/records/18736629) and PDF (section 6.3), and the [IDNA v2 record](https://zenodo.org/records/18807387) and PDF (section 2 and section 4.3/Table 3). Both Zenodo records describe preprints; the IDNA file is `AHK_IDNA_Consolidation_v2.pdf`. The source proposals establish terminology, not the validity of this skill's local score anchors. No public MindBook scoring API is used or specified here.

````
