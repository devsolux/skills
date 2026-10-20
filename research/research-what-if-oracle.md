---
name: research-what-if-oracle
description: "Supports structured what-if scenario analysis for research planning, experimental contingencies, and scientific project decisions. Explores favorable, reference, adverse, wild-card, contrarian, and second-order scenarios with explicit assumptions, evidence, and decision triggers. Use to stress-test a research plan under uncertainty; scenario narratives do not estimate causal effects or calibrated forecast probabilities."
relations: "research-consciousness-council, research-hypothesis-generation, research-scientific-brainstorming"
metadata:
  category: "research"
  display-name: "What-If Oracle — Research Scenario Planning"
  source-file: "research/research-what-if-oracle.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Supports structured what-if scenario analysis for research planning, experimental contingencies, and scientific project decisions."
---

# What-If Oracle — Research Scenario Planning

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize research-what-if-oracle --output /tmp/research-what-if-oracle-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Explore a bounded set of possible futures before committing research resources. The output is a scenario comparison, an evidence ledger, and a contingency plan. It does not cover the full possibility space or establish that a narrated mechanism will occur.

The six branch prompts and **0·IF·1** mnemonic come from the upstream What-If framework. Treat the mnemonic as a framing aid: a potential change (**0**), a stated condition (**IF**), and a resulting scenario (**1**). It is not a scientific law or a computational model.

The author's [What-If Paradigm](https://doi.org/10.5281/zenodo.18736841) and [Unified Theory of Digital Consciousness](https://doi.org/10.5281/zenodo.18807387) are catalogued by Zenodo as preprints. Their deposit and DOI establish provenance, not forecasting accuracy or empirical validation of this workflow.

## When to use

Use for questions such as:

- What if sample attrition is higher than planned?
- What if a method fails to transfer to a new instrument, cohort, or site?
- What if a key reagent, dataset, or measurement becomes unavailable?
- Which research option remains feasible under competing hypotheses or resource constraints?

Keep the analysis attached to a scientific decision. This is not a general business, personal advice, or software architecture skill. If the question requires an intervention effect, a power calculation, or a numerical simulation, identify the required design/model and evidence; do not manufacture those results with scenario prose.

No package, API endpoint, credential, or network connection is required for the qualitative workflow. Verify current external facts when they matter, or label the analysis as based only on supplied material. For research-specific prompts and a worked example, see [references/scenario-templates.md](#resource-e90b5186824a7208).

## Phase 1 — Frame the question and evidence

Write one operational question containing:

- **Decision and comparator:** what can be changed, and what happens under the current plan?
- **Perturbation:** the main variable, magnitude, units, and any coupled changes. Do not assume other variables remain fixed when the mechanism links them.
- **Horizon and system:** population, site, protocol, and time window to which the answer applies.
- **Outcome and constraints:** measurable success/failure criteria, budget, capacity, and irreversible consequences.
- **Baseline:** observations and their dates, separated from assumptions and desired targets.

For example: "If the usable-sample fraction is 60% rather than the planned 80%, can a batch of 100 samples deliver 80 usable samples this month, and which contingency should we prepare?" Both fractions may be planning assumptions until supported by data.

Use the user's supplied framing when sufficient. State reasonable working assumptions and proceed; ask for a missing fact only when it materially changes the analysis.

Maintain a short evidence ledger: claim, source or data version/date, relevant population/protocol, uncertainty, and status (**observed**, **model-derived**, or **assumed**). Record conflicting evidence. An LLM-generated rationale is not an additional observation or an independent expert assessment.

## Phase 2 — Explore scenario branches

Select distinct scenarios suited to the question, usually four to six. A short screening can use favorable, reference, and adverse scenarios. The labels below are exploration lenses, not mutually exclusive outcomes or a probability distribution.

| Lens | What to examine | Scientific boundary |
| --- | --- | --- |
| **Ω Favorable (best case)** | Favorable conditions within justified bounds | Not a proven upper limit; specify whose outcome improves |
| **α Reference case** | A stated baseline or central set of assumptions | Call it "likely" only if comparative evidence supports that ranking |
| **Δ Adverse (worst case)** | Plausible failures, including dependent failures | Not a proven lower limit or the worst imaginable outcome |
| **Ψ Wild card** | A concrete disruption outside the main assumptions | Do not claim to enumerate unknowable events or assign a rarity from the label |
| **Φ Contrarian** | An alternative to a dominant hypothesis | Evaluate supporting and disconfirming evidence; disagreement alone is not support |
| **∞ Second order** | Downstream effects, delays, feedback, or changed behavior | Can occur within any other scenario; mark untested mechanisms as hypotheses |

Retain important shared drivers and correlations across branches. Avoid implausible combinations created by independently toggling quantities that share a cause. Use descriptive scenario names in the final output so favorable/adverse labels do not substitute for evaluation.

## Phase 3 — Analyze and challenge each branch

Use a compact record:

```text
Scenario: [name and lens]
Condition and horizon: [operational definition]
Assumptions: [including dependencies and boundary conditions]
Evidence: [source/data version, supporting and conflicting observations]
Mechanism: [conditional narrative; identify untested causal links]
Consequences: [outcomes, units, range, and relevant time points]
Likelihood: [not estimated, or justified estimate with method and uncertainty]
Evidence confidence: [reasoned assessment, separate from event likelihood]
Discriminating observation: [what would weaken this scenario or favor another]
Trigger and response: [observable measure, threshold, review time, owner, action]
Residual risk: [what this response does not resolve]
```

For quantitative claims, show inputs, units, method, assumptions, and whether the calculation was executed. Distinguish variation in future outcomes from uncertainty in the inputs or model. Sensitivity checks should vary decision-critical assumptions, including plausible joint changes, and identify where the preferred action changes.

For causal claims, specify the intervention, comparator, population, outcome, and horizon. An observational association or a changed prediction is not by itself an intervention effect. State the identification assumptions and supporting design; for observational adjustment these include consistency, exchangeability, and positivity. A scenario can motivate a controlled pilot or measurement, but cannot replace that evidence. See the author's maintained [Causal Inference: What If](https://miguelhernan.org/whatifbook), especially Chapters 1–3, for this distinction.

## Phase 4 — Compare responses and define the next check

Compare candidate actions against the scenarios using a table of outcome, cost, feasibility, reversibility, and unresolved assumptions. Include the current plan. State which objective or trade-off determines the recommendation.

- **Robust actions:** identify actions that remain acceptable across the tested scenarios, with their costs and exceptions. Robustness within the tested set is not a guarantee across all futures.
- **Contingencies:** specify conditional actions and lead times; account for the cost of preparing a backup even when it is never used.
- **Decision triggers:** record the measurement, threshold, review date, and responsible role. A trigger can be a practical operating rule without being a statistical test or proof of a mechanism.
- **Next evidence:** identify the smallest feasible pilot, control, or observation that could change the choice. If none of the current evidence distinguishes scenarios, say so.

Do not turn a recommendation into an executed experiment, purchase, or protocol change. The deliverable is the analysis and proposed response unless the user separately requested execution.

## Probability and confidence

Use **"not estimated"** when evidence cannot support a numerical probability. If a probability is useful, define the event and horizon, identify a relevant base rate or fitted model, and record estimation uncertainty and transfer limitations. Qualitative plausibility is not a hidden numeric score. Confidence concerns the strength and consistency of evidence; it is not the probability that an event happens. This distinction is also used in the [IPCC uncertainty guidance](https://www.ipcc.ch/site/assets/uploads/2017/08/AR5_Uncertainty_Guidance_Note.pdf).

Normalize only a mutually exclusive, collectively exhaustive outcome partition under the same conditioning assumptions and horizon. For example, the final number of usable samples from one fixed batch of 100 can be partitioned as 0–59, 60–79, and 80–100. That defines valid outcome bins, but supplies no probabilities for them. The six scenario lenses do not form such a partition.

Keep resource allocation separate from event likelihood. A 61.8/38.2 golden-ratio allocation is not justified by this workflow. Choose allocations from evidence, consequences, costs, capacity, reversibility, and the stated objective.

## Modes

- **Quick screening:** three distinct scenarios, critical assumptions, and the next observation. Brevity does not establish evidence quality.
- **Detailed analysis:** more scenarios and explicit sensitivity/decision comparisons; allocate time to evidence gathering as needed, without promising a high-stakes analysis in minutes.
- **Scenario chain:** expand a decision-relevant branch, including adverse or ambiguous ones. Keep each child conditional on its parent. For probabilities, use `P(A and B) = P(A) × P(B given A)`, not a product of marginal probabilities without justified independence. Stop when added detail cannot change the action or lacks evidence.
- **Reverse planning:** work backward from a target to candidate prerequisites and test their feasibility. A plausible path is not proof of necessity, sufficiency, or likelihood.
- **Stakeholder comparison:** evaluate the same scientific scenarios from researcher, participant, facility, or funder perspectives. Different preferences are not independent corroborating evidence.

## Method and source boundaries

The current [Government Office for Science Futures Toolkit](https://www.gov.uk/government/publications/futures-toolkit-for-policy-makers-and-analysts/the-futures-toolkit-html) distinguishes scenarios from predictions and describes stress-testing options across possible futures. This skill adapts those general distinctions to research contingencies; the toolkit does not validate these six particular lenses, their probabilities, or a prescribed number of branches.

This documentation-only skill contains no forecast engine or causal estimator. Its worked example is synthetic and illustrates planning arithmetic, not demonstrated improvement in real research outcomes.

## License and adaptation

© 2026 Ashraf Hussein Kahoush / AHK Strategies. Licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Commercial use requires a license from the author. This repository adaptation narrows the workflow to research planning and revises evidence, probability, and causal-claim guidance; it preserves attribution to the upstream framework and preprints.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/scenario-templates.md`](#resource-e90b5186824a7208)

<a id="resource-e90b5186824a7208"></a>

### `references/scenario-templates.md`

<!-- embedded-resource: {"path":"references/scenario-templates.md","encoding":"utf-8","bytes":8238,"sha256":"96c3312154be3884fbcd323fad82417a9ae9f8d6d2a27dcc2828b12c3ad7e379"} -->
````markdown
# What-If Oracle — Research Scenario Templates

Use the template that matches the scientific decision. Treat all example values and mechanisms below as illustrative assumptions unless the user supplies relevant evidence.

## Experimental yield or sample attrition

> "What if [usable-sample fraction / recruitment / retention] changes from [baseline] to [range] by [date]? Our target is [measurable outcome], with [capacity and budget]. Which responses remain feasible?"

Check the denominator and experimental unit: participants, independent biological samples, technical replicates, or batches. More technical replicates do not automatically replace independent samples. Track failure mechanisms and whether missingness differs by group or outcome; a sufficient retained count does not establish unbiased inference or adequate power.

Compare favorable, reference, adverse, and second-order scenarios. A reagent issue may reduce yield and increase reruns simultaneously, coupling capacity and cost.

## Method transfer across sites or instruments

> "What if the measurement/model performance changes on [target site/cohort/instrument] relative to [validation setting]? Which evidence would justify proceeding, recalibrating, or collecting a new validation set?"

Specify outcome metric, units, target population, protocol version, and acceptance criterion. Distinguish measurement drift, changed population composition, batch effects, and genuine biological change. A central assumption of unchanged performance is not a validated forecast. Use controls or independent target-setting data to challenge it, and keep evaluation data separate from method selection.

## Reagent, instrument, or data-access disruption

> "What if [critical dependency] is unavailable for [duration] during [research milestone]? What is affected, what can continue, and what would trigger the backup plan?"

Record lead time, sample stability, backup compatibility, and rerun capacity. A replacement instrument or reagent can change the measurement process; include validation time in the recovery scenario. Do not treat a vendor estimate as a guarantee or availability of a backup as evidence that its results are interchangeable.

## Competing hypotheses and research direction

> "If [hypothesis A] and [hypothesis B] both explain current observations, which feasible measurement would lead to different predictions under the two hypotheses? What happens to the project under each result?"

Describe each hypothesis's conditional prediction, assumptions, and observations that would weaken it. Include ambiguous results and assay failure. A contrarian hypothesis earns attention through testable differences, not novelty alone. Predefine how the measurement affects the choice; do not select only a favorable branch after seeing results.

## Worked example: usable-sample planning

**Synthetic setup:** a one-month batch has capacity for 100 independent samples. The planning target is 80 samples passing a prespecified QC rule. Usable fraction assumptions are 0.90, 0.80, and 0.60. No empirical failure history is supplied.

**Question:** if the usable fraction falls to 0.60, which contingency should be investigated before the main batch?

| Scenario | Assumed usable fraction | Expected usable count from 100 | Planning implication |
| --- | --- | --- | --- |
| Favorable yield | 0.90 | 90 | Expected count exceeds the target; individual batches can still miss it |
| Reference yield | 0.80 | 80 | Expected count equals the target; this is not assurance of reaching it |
| Adverse yield | 0.60 | 60 | Expected count is 20 below target; the current capacity is insufficient in expectation |
| Second-order capacity loss | Not estimated | Not calculated | Rework could consume capacity; estimate a joint yield/rework model before quantifying |

The arithmetic is `expected usable count = processed count × assumed usable probability`. At 0.60, `ceil(80 / 0.60) = 134` processed samples gives an expected 80.4 usable samples, which exceeds the current capacity of 100. It does **not** guarantee at least 80 usable samples. These expectations do not require independence if each sample has the stated marginal probability, but a binomial distribution for the final count additionally requires independent trials with a common fixed probability. Batch-wide failures or uncertain yield can invalidate that model.

**Likelihood:** not estimated for any scenario. There is no evidence for assigning branch probabilities. A probability of meeting the target would require a justified outcome model, information about dependence, and uncertainty in the yield estimate.

**Evidence confidence:** limited; the fractions are assumptions. QC criteria, independent sample counts, and failure causes must be recorded before transfer to a real study.

**Compare responses:** retain the 100-sample plan, evaluate an upstream QC pilot, or investigate additional capacity. The pilot consumes resources and may not improve yield. Extra capacity is useful only if its cost, timing, and measurement comparability are acceptable. Record those trade-offs rather than declaring any option universally beneficial.

**Illustrative trigger:** at the agreed pilot review, a measured yield below the planning threshold prompts a review of failure causes and the capacity plan. Set the pilot size, threshold, review time, and responsible role before observing results; quantify sampling uncertainty before treating a threshold crossing as evidence that the process changed.

**Next evidence:** a representative pilot with fixed QC criteria and batch identifiers, plus a capacity/lead-time estimate. If attrition depends on biological group or outcome, assess that bias separately. Reaching 80 usable samples alone does not establish statistical power, causal identification, or representativeness.

## Chained scenarios and forecast tracking

Expand a branch because it could change the decision, not because it has the most appealing story. Record the parent conditions at every step; alternatives and shared causes remain relevant. For an illustrative dependency calculation, `P(A)=0.4` and `P(B given A)=0.7` imply `P(A and B)=0.28`. They do not establish `P(B)` or justify multiplying `P(A)` by an unrelated marginal estimate.

When producing repeated numerical forecasts, retain the original event definition, horizon, estimate, information available at forecast time, and resolution rule before observing outcomes. Evaluate calibration and forecasting performance on resolved forecasts; a plausible narrative, normalized numbers, or confidence label is not calibration evidence. A single outcome cannot demonstrate calibration.

## Sources and provenance

Reviewed 2026-10-01:

- [Upstream What-If Oracle](https://github.com/ashrafkahoush-ux/Claude-consciousness-skills/tree/main/what-if-oracle): source of the branch-lens format, adapted here for scientific planning. Upstream's probability and golden-ratio recommendations are not treated as validated decision rules.
- [Zenodo What-If record](https://zenodo.org/records/18736841) and [IDNA record](https://zenodo.org/records/18807387): titles, author, DOI, and preprint classification verified through the public record metadata. These are provenance sources, not independent validation.
- [Government Office for Science Futures Toolkit](https://www.gov.uk/government/publications/futures-toolkit-for-policy-makers-and-analysts/the-futures-toolkit-html): scenarios and option stress-testing; no claim of validation of this skill's six lenses.
- [IPCC uncertainty guidance](https://www.ipcc.ch/site/assets/uploads/2017/08/AR5_Uncertainty_Guidance_Note.pdf): distinction between evidence confidence and assessed likelihood. Do not import climate-specific likelihood labels as an unannounced universal scale.
- [Hernán and Robins, Causal Inference: What If](https://miguelhernan.org/whatifbook): causal contrasts and identification assumptions; use the author's current download because the online text can be revised.

No API, SDK, executable script, or authenticated service is part of this skill. The arithmetic above was checked locally; the synthetic scenarios are not an empirical evaluation of forecasting quality.

````
