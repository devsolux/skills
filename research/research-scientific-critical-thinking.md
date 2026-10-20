---
name: research-scientific-critical-thinking
description: "Evaluates scientific claims and evidence quality. Applies to experimental design validity, biases and confounders, statistical interpretation, evidence grading frameworks (GRADE, Cochrane Risk of Bias), and teaching critical analysis. Supports evidence appraisal and identifying flaws; formal peer review writing belongs to peer-review."
relations: "research-arbor, research-dhdna-profiler, research-hypogenic, research-hypothesis-generation, research-scholar-evaluation, research-synthesist, science-communication-literature-review, science-communication-peer-review, science-communication-research-lookup"
metadata:
  category: "research"
  display-name: "Scientific Critical Thinking"
  source-file: "research/research-scientific-critical-thinking.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Evaluates scientific claims and evidence quality."
---

# Scientific Critical Thinking

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize research-scientific-critical-thinking --output /tmp/research-scientific-critical-thinking-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

Critical thinking is a systematic process for evaluating scientific rigor. Assess methodology, experimental design, statistical validity, biases, confounding, and evidence quality using GRADE and Cochrane ROB frameworks. Apply this skill for critical analysis of scientific claims.

## When to Use This Skill

This skill should be used when:
- Evaluating research methodology and experimental design
- Assessing statistical validity and evidence quality
- Identifying biases and confounding in studies
- Reviewing scientific claims and conclusions
- Conducting systematic reviews or meta-analyses
- Applying GRADE or Cochrane risk of bias assessments
- Providing critical analysis of research papers

## Appraisal Workflow

1. **Fix the question and unit.** Record population, intervention/exposure, comparator,
   outcome, time point, effect measure, and target setting. Distinguish descriptive,
   predictive, and causal claims. Identify the independent experimental/sampling unit.
2. **Extract evidence before judging.** Locate the numerical result, uncertainty,
   denominators, protocol/registration, analysis plan, and relevant supplementary material.
   Keep missing reporting separate from evidence that a procedure was not performed.
3. **Assess design and analysis.** Check selection, confounding, measurement, attrition,
   multiplicity, dependence, and model assumptions. Good fit or optimizer convergence does
   not establish a uniquely identified parameter or a causal effect.
4. **Choose the right appraisal framework.** Reporting completeness, risk of bias, and
   certainty of a body of evidence answer different questions. Record the exact tool
   version and the result being assessed; do not turn checklist counts into a quality score.
5. **Synthesize with scope intact.** Examine independent replication, overlapping samples,
   missing evidence, and applicability. Apply GRADE per outcome/comparison when appropriate,
   with explicit domain reasons, rather than grading a whole paper by its design label.
6. **Write a traceable critique.** For each concern give the source location, observation,
   consequence for the claim, uncertainty, and a feasible remedy. Separate supported
   conclusions from assumptions and from clinical/policy recommendations.

Current framework versions, primary sources, and verification limits are in
[references/review_sources.md](#resource-00a69f6e070449d1). The examples in the references
are teaching examples, not empirical findings or validated patient-specific advice.

## Visual Aids (Optional)

Only add figures when the **user explicitly requests** a diagram (for example, a GRADE flowchart, bias decision tree, or evidence-quality framework).

**When figures help:**
- Critical thinking framework diagrams
- Bias identification decision trees
- Evidence quality assessment flowcharts
- GRADE or risk-of-bias evaluation frameworks

**How to create figures:**
- **Preferred:** Use the **scientific-schematics** skill for AI-generated diagrams from a natural-language description
- **Alternative:** Build figures in your usual tools (draw.io, PowerPoint, matplotlib, etc.)

Run from the repository root, with `OPENROUTER_API_KEY` set:

```bash
python ${SCIENCE_COMMUNICATION_SCIENTIFIC_SCHEMATICS_DIR}/scripts/generate_schematic.py "Illustrative GRADE appraisal: define outcome and comparison, assess certainty domains with reasons; keep recommendation decisions separate" -o figures/grade_flowchart.png --doc-type report
```

This optional command's CLI was checked with `--help`; paid generation was not exercised
for this example. Follow that skill's current dependencies and review every generated label.

**Disclosure:** AI schematic generation sends your prompt to [OpenRouter](https://openrouter.ai/) (a third-party API). Do not include unpublished sensitive details unless that transmission is appropriate for your project.

---

## Core Capabilities

Seven capability areas, each with the questions to ask and what the answers imply, are in
[references/core_capabilities.md](#resource-3d90ddd5ca1f5ddc):

1. **Methodology critique** — design, controls, confounding, and whether the method can
   answer the question asked.
2. **Bias detection** — selection, measurement, publication, and cognitive biases.
3. **Statistical analysis evaluation** — power, multiplicity, p-value misuse, effect sizes.
4. **Evidence quality assessment** — study hierarchy, replication, and strength of inference.
5. **Logical fallacy identification** — the fallacies that recur in scientific argument.
6. **Research design guidance** — how to strengthen a design before data collection.
7. **Claim evaluation** — separating what was shown from what is being asserted.

Per-topic detail is in [references/scientific_method.md](#resource-cef63719b0ae4b15),
[references/common_biases.md](#resource-d6d764dd5623e73a),
[references/statistical_pitfalls.md](#resource-f9b5e16811f62fa2),
[references/evidence_hierarchy.md](#resource-249df5736c763e94),
[references/logical_fallacies.md](#resource-d54b3d9cf5d3edd1), and
[references/experimental_design.md](#resource-1f1e80557da79efe).

## Application Guidelines

### General Approach

1. **Be Constructive**
   - Identify strengths as well as weaknesses
   - Suggest improvements rather than just criticizing
   - Distinguish between fatal flaws and minor limitations
   - Recognize that all research has limitations

2. **Be Specific**
   - Point to specific instances (e.g., "Table 2 shows..." or "In the Methods section...")
   - Quote problematic statements
   - Provide concrete examples of issues
   - Reference specific principles or standards violated

3. **Be Proportionate**
   - Match criticism severity to issue importance
   - Distinguish between major threats to validity and minor concerns
   - Consider whether issues affect primary conclusions
   - Acknowledge uncertainty in your own assessments

4. **Apply Consistent Standards**
   - Use same criteria across all studies
   - Don't apply stricter standards to findings you dislike
   - Acknowledge your own potential biases
   - Base judgments on methodology, not results

5. **Consider Context**
   - Acknowledge practical and ethical constraints
   - Consider field-specific norms for effect sizes and methods
   - Recognize exploratory vs. confirmatory contexts
   - Account for resource limitations in evaluating studies

### Apply risk-of-bias tools to the right unit

For RoB 2, identify the specific result: outcome, time point, intervention comparison, numerical estimate, and effect of assignment versus adherence. Use the variant for individually randomized, cluster, or crossover trials; record signalling answers and justifications rather than assigning one blanket score to the whole paper. Different outcomes in the same trial can have different bias judgments. See the [Cochrane RoB 2 guidance](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-08).

For non-randomized intervention effects, state whether using ROBINS-I 2016 or the
ROBINS-I V2 November 2025 **draft** for follow-up/cohort studies. Do not mix their domains
or algorithms. Diagnostic accuracy appraisal now uses QUADAS-3 (current tool v1.2), at
the accuracy-estimate level. See the tool-specific sources before a formal assessment.

### When Providing Critique

**Structure feedback as:**

1. **Summary:** Brief overview of what was evaluated
2. **Strengths:** What was done well (important for credibility and learning)
3. **Concerns:** Issues organized by severity
   - Critical issues (threaten validity of main conclusions)
   - Important issues (affect interpretation but not fatally)
   - Minor issues (worth noting but don't change conclusions)
4. **Specific Recommendations:** Actionable suggestions for improvement
5. **Overall Assessment:** Balanced conclusion about evidence quality and what can be concluded

**Use precise terminology:**
- Name specific biases, fallacies, and methodological issues
- Reference established standards and guidelines
- Cite principles from scientific methodology
- Use technical terms accurately

### When Uncertain

- **Acknowledge uncertainty:** "This could be X or Y; additional information needed is Z"
- **Ask clarifying questions:** "Was [methodological detail] done? This affects interpretation."
- **Provide conditional assessments:** "If X was done, then Y follows; if not, then Z is concern"
- **Note what additional information would resolve uncertainty**

## Reference Materials

This skill includes comprehensive reference materials that provide detailed frameworks for critical evaluation:

- **`references/scientific_method.md`** - Core principles of scientific methodology, the scientific process, critical evaluation criteria, red flags in scientific claims, causal inference standards, peer review, and open science principles

- **`references/common_biases.md`** - Comprehensive taxonomy of cognitive, experimental, methodological, statistical, and analysis biases with detection and mitigation strategies

- **`references/statistical_pitfalls.md`** - Common statistical errors and misinterpretations including p-value misunderstandings, multiple comparisons problems, sample size issues, effect size mistakes, correlation/causation confusion, regression pitfalls, and meta-analysis issues

- **`references/evidence_hierarchy.md`** - Traditional evidence hierarchy, GRADE system, study quality assessment criteria, domain-specific considerations, evidence synthesis principles, and practical decision frameworks

- **`references/logical_fallacies.md`** - Logical fallacies common in scientific discourse organized by type (causation, generalization, authority, relevance, structure, statistical) with examples and detection strategies

- **`references/experimental_design.md`** - Comprehensive experimental design checklist covering research questions, hypotheses, study design selection, variables, sampling, blinding, randomization, control groups, procedures, measurement, bias minimization, data management, statistical planning, ethical considerations, validity threats, and reporting standards

**When to consult references:**
- Load references into context when detailed frameworks are needed
- Search references for specific topics with your available text-search tool.
- References provide depth; SKILL.md provides procedural guidance
- Consult references for comprehensive lists, detailed criteria, and specific examples

## Remember

**Scientific critical thinking is about:**
- Systematic evaluation using established principles
- Constructive critique that improves science
- Proportional confidence to evidence strength
- Transparency about uncertainty and limitations
- Consistent application of standards
- Recognition that all research has limitations
- Balance between skepticism and openness to evidence

**Always distinguish between:**
- Data (what was observed) and interpretation (what it means)
- Correlation and causation
- Statistical significance and practical importance
- Exploratory and confirmatory findings
- What is known and what is uncertain
- Evidence against a claim and evidence for the null

**Goals of critical thinking:**
1. Identify strengths and weaknesses accurately
2. Determine what conclusions are supported
3. Recognize limitations and uncertainties
4. Suggest improvements for future work
5. Advance scientific understanding


## Runtime notes

### Environment and dependencies

Analytical guidance needs no network. Optional figures via the scientific-schematics skill require OPENROUTER_API_KEY and outbound API access to OpenRouter.

### Declared tool interfaces

`Read Write Edit`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Optional cross-skill helpers

Materialize each selected helper separately and set the corresponding variable to its reviewed scratch directory. A relation does not automatically load or execute another skill.

- `SCIENCE_COMMUNICATION_SCIENTIFIC_SCHEMATICS_DIR`: `science-communication-scientific-schematics`.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/common_biases.md`](#resource-d6d764dd5623e73a)
- [`references/core_capabilities.md`](#resource-3d90ddd5ca1f5ddc)
- [`references/evidence_hierarchy.md`](#resource-249df5736c763e94)
- [`references/experimental_design.md`](#resource-1f1e80557da79efe)
- [`references/logical_fallacies.md`](#resource-d54b3d9cf5d3edd1)
- [`references/review_sources.md`](#resource-00a69f6e070449d1)
- [`references/scientific_method.md`](#resource-cef63719b0ae4b15)
- [`references/statistical_pitfalls.md`](#resource-f9b5e16811f62fa2)

<a id="resource-d6d764dd5623e73a"></a>

### `references/common_biases.md`

<!-- embedded-resource: {"path":"references/common_biases.md","encoding":"utf-8","bytes":12368,"sha256":"641e8e8e6dfadac1643ea8691b7d3e4e58cf013f134cd42c71301878096a5a39"} -->
````markdown
# Common Biases in Scientific Research

These are prompts to examine mechanisms, not evidence of misconduct. Connect a concern
to the particular result and its likely consequences; use the matching formal tool when
needed. Sources and current tool scopes are in [review_sources.md](review_sources.md).

## Cognitive Biases Affecting Researchers

### 1. Confirmation Bias
**Description:** Tendency to search for, interpret, and recall information that confirms preexisting beliefs.

**Manifestations:**
- Designing studies that can only support the hypothesis
- Interpreting ambiguous results as supportive
- Remembering hits and forgetting misses
- Selectively citing literature that agrees

**Mitigation:**
- Preregister hypotheses and analysis plans
- Actively seek disconfirming evidence
- Use blinded data analysis
- Consider alternative hypotheses

### 2. Hindsight Bias (I-Knew-It-All-Along Effect)
**Description:** After an event, people perceive it as having been more predictable than it actually was.

**Manifestations:**
- HARKing (Hypothesizing After Results are Known)
- Claiming predictions that weren't made
- Underestimating surprise at results

**Mitigation:**
- Document predictions before data collection
- Preregister studies
- Distinguish exploratory from confirmatory analyses

### 3. Publication Bias (File Drawer Problem)
**Description:** Positive/significant results are more likely to be published than negative/null results.

**Manifestations:**
- Literature appears to support effects that don't exist
- Overestimation of effect sizes
- Inability to estimate true effects from published literature

**Mitigation:**
- Publish null results
- Use preregistration and registered reports
- Conduct systematic reviews with grey literature
- When appropriate, examine funnel asymmetry as a small-study-effects diagnostic;
  asymmetry does not uniquely diagnose publication bias

### 4. Anchoring Bias
**Description:** Over-reliance on the first piece of information encountered.

**Manifestations:**
- Initial hypotheses unduly influence interpretation
- First studies in a field set expectations
- Pilot data biases main study interpretation

**Mitigation:**
- Consider multiple initial hypotheses
- Evaluate evidence independently
- Use structured decision-making

### 5. Availability Heuristic
**Description:** Overestimating likelihood of events based on how easily examples come to mind.

**Manifestations:**
- Overemphasizing recent or dramatic findings
- Neglecting base rates
- Anecdotal evidence overshadowing statistics

**Mitigation:**
- Consult systematic reviews, not memorable papers
- Consider base rates explicitly
- Use statistical thinking, not intuition

### 6. Bandwagon Effect
**Description:** Adopting beliefs because many others hold them.

**Manifestations:**
- Following research trends without critical evaluation
- Citing widely-cited papers without reading
- Accepting "textbook knowledge" uncritically

**Mitigation:**
- Evaluate evidence independently
- Read original sources
- Question assumptions

### 7. Belief Perseverance
**Description:** Maintaining beliefs even after evidence disproving them.

**Manifestations:**
- Defending theories despite contradictory evidence
- Finding ad hoc explanations for discrepant results
- Dismissing replication failures

**Mitigation:**
- Explicitly consider what evidence would change your mind
- Update beliefs based on evidence
- Distinguish between theories and ego

### 8. Outcome Bias
**Description:** Judging decisions based on outcomes rather than the quality of the decision at the time.

**Manifestations:**
- Valuing lucky guesses over sound methodology
- Dismissing good studies with null results
- Rewarding sensational findings over rigorous methods

**Mitigation:**
- Evaluate methodology independently of results
- Value rigor and transparency
- Recognize role of chance

## Experimental and Methodological Biases

### 9. Selection Bias
**Description:** Selection can impair representativeness or create biased exposure-outcome
associations by conditioning on participation, survival, or another common effect. These
are related but distinct problems; a nonrepresentative sample is not automatically biased
for every within-sample contrast.

**Types:**
- **Sampling bias:** Non-random sample
- **Attrition bias:** Systematic dropout
- **Volunteer bias:** Self-selected participants differ
- **Berkson's bias:** Conditioning on hospitalization influenced by both exposure and
  disease can create an association (collider bias)
- **Survivorship bias:** Only examining "survivors"

**Detection:**
- Compare characteristics of participants vs. target population
- Analyze dropout patterns
- Consider who is missing from the sample

**Mitigation:**
- Random sampling
- Track and analyze non-responders
- Use strategies to minimize dropout
- Report participant flow diagrams

### 10. Observer Bias (Detection Bias)
**Description:** Researchers' expectations influence observations or measurements.

**Manifestations:**
- Measuring outcomes differently across groups
- Interpreting ambiguous results based on group assignment
- Unconsciously cueing participants

**Mitigation:**
- Blinding of observers/assessors
- Objective, automated measurements
- Standardized protocols
- Inter-rater reliability checks

### 11. Performance Bias
**Description:** Systematic differences in care provided to comparison groups.

**Manifestations:**
- Treating experimental group differently
- Providing additional attention to one group
- Differential adherence to protocols

**Mitigation:**
- Standardize all procedures
- Blind participants and providers
- Use placebo controls
- Monitor protocol adherence

### 12. Measurement Bias (Information Bias)
**Description:** Systematic errors in how variables are measured.

**Types:**
- **Recall bias:** Systematic differences in accuracy of recall
- **Social desirability bias:** Responding in socially acceptable ways
- **Interviewer bias:** Interviewer's characteristics affect responses
- **Instrument bias:** Measurement tools systematically err

**Mitigation:**
- Use validated, objective measures
- Standardize data collection
- Blind participants to hypotheses
- Verify self-reports with objective data

### 13. Confounding Bias
**Description:** Effect of extraneous variable mixed with the variable of interest.

**Examples:**
- Age confounding relationship between exercise and health
- Socioeconomic status confounding education and outcomes
- Indication bias in treatment studies

**Mitigation:**
- Randomization
- Matching
- Statistical adjustment
- Stratification
- Restriction

Choose adjustment using the causal question and temporal structure. Adjusting every
measured variable can induce collider bias or remove part of the effect through a mediator;
matching and regression do not eliminate unmeasured confounding by themselves.

### 14. Reporting Bias
**Description:** Selective reporting of results.

**Types:**
- **Outcome reporting bias:** Selectively reporting outcomes
- **Time-lag bias:** Delayed publication of negative results
- **Language bias:** Publishing positive results in English
- **Citation bias:** Preferentially citing positive studies

**Mitigation:**
- Preregister all outcomes
- Report all planned analyses
- Distinguish primary from secondary outcomes
- Use study registries

### 15. Spectrum Bias
**Description:** Test performance varies depending on the spectrum of disease severity in the sample.

**Manifestations:**
- Diagnostic tests appearing more accurate in extreme cases
- Treatment effects differing by severity

**Mitigation:**
- Test in representative samples
- Report performance across disease spectrum
- Avoid unrepresentative two-gate diagnostic samples of extreme cases and healthy controls
  when the target is accuracy among patients presenting for testing

### 16. Lead-Time Bias
**Description:** Apparent survival benefit due to earlier detection, not improved outcomes.

**Example:**
- Screening detecting disease earlier makes survival seem longer, even if death occurs at same age

**Mitigation:**
- Measure mortality, not just survival from diagnosis
- Use randomized screening trials
- Consider length-time and overdiagnosis bias

### 17. Length-Time Bias
**Description:** Screening disproportionately detects slower-growing, less aggressive cases.

**Example:**
- Slow-growing cancers detected more often than fast-growing ones, making screening appear beneficial

**Mitigation:**
- Randomized trials with mortality endpoints
- Consider disease natural history

### 18. Response Bias
**Description:** Systematic pattern in how participants respond.

**Types:**
- **Acquiescence bias:** Tendency to agree
- **Extreme responding:** Always choosing extreme options
- **Neutral responding:** Avoiding extreme responses
- **Demand characteristics:** Responding based on perceived expectations

**Mitigation:**
- Mix positive and negative items
- Use multiple response formats
- Blind participants to hypotheses
- Use behavioral measures

## Statistical and Analysis Biases

### 19. P-Hacking (Data Dredging)
**Description:** Manipulating data or analyses until significant results emerge.

**Manifestations:**
- Collecting data until significance reached
- Testing multiple outcomes, reporting only significant ones
- Trying multiple analysis methods
- Excluding "outliers" to reach significance
- Subgroup analyses until finding significance

**Detection:**
- Clustering just below .05 can motivate further checks; it is not proof of p-hacking
- Many researcher degrees of freedom
- Undisclosed analyses
- Fishing expeditions

**Mitigation:**
- Preregister analysis plans
- Report all analyses conducted
- Correct for multiple comparisons
- Distinguish exploratory from confirmatory

### 20. HARKing (Hypothesizing After Results are Known)
**Description:** Presenting post hoc hypotheses as if they were predicted a priori.

**Why problematic:**
- Inflates apparent evidence
- Conflates exploration with confirmation
- Misrepresents the scientific process

**Mitigation:**
- Preregister hypotheses
- Clearly label exploratory analyses
- Require replication of unexpected findings

### 21. Base Rate Neglect
**Description:** Ignoring prior probability when evaluating evidence.

**Example:**
- With prevalence 1%, sensitivity 95%, and specificity 95%, the positive predictive value
  is `0.95*0.01 / (0.95*0.01 + 0.05*0.99) = 0.1610` (16.1%). Overall "accuracy"
  alone is insufficient; this teaching calculation assumes these quantities apply to
  the tested population.

**Mitigation:**
- Always consider base rates/prior probability
- Use Bayesian reasoning
- Report positive and negative predictive values

### 22. Regression to the Mean
**Description:** Extreme measurements tend to be followed by less extreme ones.

**Manifestations:**
- Treatment effects in extreme groups may be regression artifacts
- "Sophomore slump" in high performers

**Mitigation:**
- Use control groups
- Consider natural variation
- Don't select based on extreme baseline values without controls

### 23. Texas Sharpshooter Fallacy
**Description:** Selecting data after seeing patterns, like shooting arrows then drawing targets around clusters.

**Manifestations:**
- Finding patterns in random data
- Subgroup analyses selected post hoc
- Geographic clustering studies without correction

**Mitigation:**
- Prespecify hypotheses
- Correct for multiple comparisons
- Replicate findings in independent data

## Reducing Bias: Best Practices

### Study Design
1. Randomization
2. Blinding specified by role and information concealed
3. Control groups
4. Adequate sample size
5. Preregistration

### Data Collection
1. Standardized protocols
2. Validated instruments
3. Objective measures when possible
4. Multiple observers/raters
5. Complete data collection

### Analysis
1. Analysis aligned to assignment/adherence estimand, with explicit missing-data assumptions
2. Prespecified analyses
3. Appropriate statistical tests
4. Multiple comparison corrections
5. Sensitivity analyses

### Reporting
1. Complete transparency
2. CONSORT, PRISMA, or similar guidelines
3. Report all outcomes
4. Distinguish exploratory from confirmatory
5. Share data and code

### Meta-Level
1. Adversarial collaboration
2. Replication studies
3. Open science practices
4. Peer review
5. Systematic reviews

````

<a id="resource-3d90ddd5ca1f5ddc"></a>

### `references/core_capabilities.md`

<!-- embedded-resource: {"path":"references/core_capabilities.md","encoding":"utf-8","bytes":16975,"sha256":"0f337b96aa2d7453433a17824368fbd0638b9469d4f90a5fd23f4167c9dee180"} -->
````markdown
# Core Capabilities

The seven capability areas in full: methodology critique, bias detection, statistical
analysis evaluation, evidence quality assessment, logical fallacy identification,
research design guidance, and claim evaluation — each with the questions to ask and what
the answers imply.

Use [review_sources.md](review_sources.md) for current framework versions and primary
sources. Keep missing reporting, risk of bias, applicability, and certainty distinct.

## Core Capabilities

### 1. Methodology Critique

Evaluate research methodology for rigor, validity, and potential flaws.

**Apply when:**
- Reviewing research papers
- Assessing experimental designs
- Evaluating study protocols
- Planning new research

**Evaluation framework:**

1. **Study Design Assessment**
   - Is the design appropriate for the research question?
   - Can the design support causal claims being made?
   - Are comparison groups appropriate and adequate?
   - Consider whether experimental, quasi-experimental, or observational design is justified

2. **Validity Analysis**
   - **Internal validity:** Can we trust the causal inference?
     - Check randomization quality
     - Evaluate confounding control
     - Assess selection bias
     - Review attrition/dropout patterns
   - **External validity:** Do results generalize?
     - Evaluate sample representativeness
     - Consider ecological validity of setting
     - Assess whether conditions match target application
   - **Construct validity:** Do measures capture intended constructs?
     - Review measurement validation
     - Check operational definitions
     - Assess whether measures are direct or proxy
   - **Statistical conclusion validity:** Are statistical inferences sound?
     - Verify adequate power/sample size
     - Check assumption compliance
     - Evaluate test appropriateness

3. **Control and Blinding**
   - Was randomization properly implemented (sequence generation, allocation concealment)?
   - Was blinding feasible and implemented (participants, providers, assessors)?
   - Are control conditions appropriate (placebo, active control, no treatment)?
   - Could performance or detection bias affect results?

4. **Measurement Quality**
   - Are instruments validated and reliable?
   - Are measures objective when possible, or subjective with acknowledged limitations?
   - Is outcome assessment standardized?
   - Are multiple measures used to triangulate findings?

**Reference:** See `references/scientific_method.md` for detailed principles and `references/experimental_design.md` for comprehensive design checklist.

### 2. Bias Detection

Identify and evaluate potential sources of bias that could distort findings.

**Apply when:**
- Reviewing published research
- Designing new studies
- Interpreting conflicting evidence
- Assessing research quality

**Systematic bias review:**

1. **Cognitive Biases (Researcher)**
   - **Confirmation bias:** Are only supporting findings highlighted?
   - **HARKing:** Were hypotheses stated a priori or formed after seeing results?
   - **Publication bias:** Are negative results missing from literature?
   - **Cherry-picking:** Is evidence selectively reported?
   - Check for preregistration and analysis plan transparency

2. **Selection Biases**
   - **Sampling bias:** Is sample representative of target population?
   - **Volunteer bias:** Do participants self-select in systematic ways?
   - **Attrition bias:** Is dropout differential between groups?
   - **Survivorship bias:** Are only "survivors" visible in sample?
   - Examine participant flow diagrams and compare baseline characteristics

3. **Measurement Biases**
   - **Observer bias:** Could expectations influence observations?
   - **Recall bias:** Are retrospective reports systematically inaccurate?
   - **Social desirability:** Are responses biased toward acceptability?
   - **Instrument bias:** Do measurement tools systematically err?
   - Evaluate blinding, validation, and measurement objectivity

4. **Analysis Biases**
   - **P-hacking:** Were multiple analyses conducted until significance emerged?
   - **Outcome switching:** Were non-significant outcomes replaced with significant ones?
   - **Selective reporting:** Are all planned analyses reported?
   - **Subgroup fishing:** Were subgroup analyses conducted without correction?
   - Check for study registration and compare to published outcomes

5. **Confounding**
   - What variables could affect both exposure and outcome?
   - Were confounders measured and controlled (statistically or by design)?
   - Could unmeasured confounding explain findings?
   - Are there plausible alternative explanations?

**Reference:** See `references/common_biases.md` for comprehensive bias taxonomy with detection and mitigation strategies.

### 3. Statistical Analysis Evaluation

Critically assess statistical methods, interpretation, and reporting.

**Apply when:**
- Reviewing quantitative research
- Evaluating data-driven claims
- Assessing clinical trial results
- Reviewing meta-analyses

**Statistical review checklist:**

1. **Sample Size and Power**
   - Was a priori power analysis conducted?
   - Is sample adequate for detecting meaningful effects?
   - Is the study underpowered (common problem)?
   - Do significant results from small samples raise flags for inflated effect sizes?

2. **Statistical Tests**
   - Are tests appropriate for data type and distribution?
   - Were test assumptions checked and met?
   - Are parametric tests justified, or should non-parametric alternatives be used?
   - Is the analysis matched to study design (e.g., paired vs. independent)?
   - Is n the number of independent units rather than technical replicates or time points?

3. **Multiple Comparisons**
   - Were multiple hypotheses tested?
   - Was correction applied (Bonferroni, FDR, other)?
   - Are primary outcomes distinguished from secondary/exploratory?
   - Could findings be false positives from multiple testing?

4. **P-Value Interpretation**
   - Are p-values interpreted as test-statistic tail probabilities under the null model
     and analysis procedure, rather than hypothesis probabilities?
   - Is non-significance incorrectly interpreted as "no effect"?
   - Is statistical significance conflated with practical importance?
   - Are exact p-values reported, or only "p < .05"?
   - Is there suspicious clustering just below .05?

5. **Effect Sizes and Confidence Intervals**
   - Are effect sizes reported alongside significance?
   - Are confidence intervals provided to show precision?
   - Is the effect size meaningful in practical terms?
   - Are standardized effect sizes interpreted with field-specific context?

6. **Missing Data**
   - How much data is missing?
   - Is missing data mechanism considered (MCAR, MAR, MNAR)?
   - How is missing data handled (deletion, imputation, maximum likelihood)?
   - Could missing data bias results?

7. **Regression and Modeling**
   - Is the model overfitted (too many predictors, no cross-validation)?
   - Are predictions made outside the data range (extrapolation)?
   - Are multicollinearity issues addressed?
   - Are model assumptions checked?
   - Does the model identify the claimed parameter, or do rank deficiencies, symmetries,
     flat profiles, constraints, or prior sensitivity leave it unresolved despite good fit?

8. **Common Pitfalls**
   - Correlation treated as causation
   - Ignoring regression to the mean
   - Base rate neglect
   - Texas sharpshooter fallacy (pattern finding in noise)
   - Simpson's paradox (confounding by subgroups)

**Reference:** See `references/statistical_pitfalls.md` for detailed pitfalls and correct practices.

### 4. Evidence Quality Assessment

Evaluate the strength and quality of evidence systematically.

**Apply when:**
- Weighing evidence for decisions
- Conducting literature reviews
- Comparing conflicting findings
- Determining confidence in conclusions

**Evidence evaluation framework:**

1. **Study Design Hierarchy**
   - Systematic reviews/meta-analyses (synthesize the certainty of their underlying evidence)
   - Randomized controlled trials
   - Cohort studies
   - Case-control studies
   - Cross-sectional studies
   - Case series/reports
   - Expert opinion (lowest)

   **Important:** This is an intervention-oriented shorthand, not a universal ranking.
   Match the design to the question; a review does not become high certainty by pooling.

2. **Quality Within Design Type**
   - Result-specific risk of bias: RoB 2 for randomized intervention results, ROBINS-I
     for non-randomized intervention effects, QUADAS-3 for diagnostic accuracy estimates;
     record the exact version and use the matching scope
   - Methodological rigor
   - Transparency and reporting completeness
   - Conflicts of interest

3. **GRADE Considerations (if applicable)**
   - Define the outcome/comparison and GRADE application. For intervention evidence,
     specify traditional design-based or ROBINS-I-integrated starting certainty; avoid
     double-counting non-randomization (see `references/evidence_hierarchy.md`).
   - **Downgrade for:**
     - Risk of bias
     - Inconsistency across studies
     - Indirectness (wrong population/intervention/outcome)
     - Imprecision (wide confidence intervals, small samples)
     - Publication bias
   - **Upgrade for:**
     - Justified large effects, dose response, or plausible confounding opposing the
       observed effect under the applicable GRADE approach; not automatic bonuses

4. **Convergence of Evidence**
   - **Stronger when:**
     - Multiple independent replications
     - Different research groups and settings
     - Different methodologies converge on same conclusion
     - Mechanistic and empirical evidence align
   - **Weaker when:**
     - Single study or research group
     - Contradictory findings in literature
     - Publication bias evident
     - No replication attempts

5. **Contextual Factors**
   - Biological/theoretical plausibility
   - Consistency with established knowledge
   - Temporality (cause precedes effect)
   - Specificity of relationship
   - Strength of association

**Reference:** See `references/evidence_hierarchy.md` for detailed hierarchy, GRADE system, and quality assessment tools.

### 5. Logical Fallacy Identification

Detect and name logical errors in scientific arguments and claims.

**Apply when:**
- Evaluating scientific claims
- Reviewing discussion/conclusion sections
- Assessing popular science communication
- Identifying flawed reasoning

**Common fallacies in science:**

1. **Causation Fallacies**
   - **Post hoc ergo propter hoc:** "B followed A, so A caused B"
   - **Correlation = causation:** Confusing association with causality
   - **Reverse causation:** Mistaking cause for effect
   - **Single cause fallacy:** Attributing complex outcomes to one factor

2. **Generalization Fallacies**
   - **Hasty generalization:** Broad conclusions from small samples
   - **Anecdotal fallacy:** Personal stories as proof
   - **Cherry-picking:** Selecting only supporting evidence
   - **Ecological fallacy:** Group patterns applied to individuals

3. **Authority and Source Fallacies**
   - **Appeal to authority:** "Expert said it, so it's true" (without evidence)
   - **Ad hominem:** Attacking person, not argument
   - **Genetic fallacy:** Judging by origin, not merits
   - **Appeal to nature:** "Natural = good/safe"

4. **Statistical Fallacies**
   - **Base rate neglect:** Ignoring prior probability
   - **Texas sharpshooter:** Finding patterns in random data
   - **Multiple comparisons:** Not correcting for multiple tests
   - **Prosecutor's fallacy:** Confusing P(E|H) with P(H|E)

5. **Structural Fallacies**
   - **False dichotomy:** "Either A or B" when more options exist
   - **Moving goalposts:** Changing evidence standards after they're met
   - **Begging the question:** Circular reasoning
   - **Straw man:** Misrepresenting arguments to attack them

6. **Science-Specific Fallacies**
   - **Galileo gambit:** "They laughed at Galileo, so my fringe idea is correct"
   - **Argument from ignorance:** "Not proven false, so true"
   - **Nirvana fallacy:** Rejecting imperfect solutions
   - **Unfalsifiability:** Making untestable claims

**When identifying fallacies:**
- Name the specific fallacy
- Explain why the reasoning is flawed
- Identify what evidence would be needed for valid inference
- Note that fallacious reasoning doesn't prove the conclusion false—just that this argument doesn't support it

**Reference:** See `references/logical_fallacies.md` for comprehensive fallacy catalog with examples and detection strategies.

### 6. Research Design Guidance

Provide constructive guidance for planning rigorous studies.

**Apply when:**
- Helping design new experiments
- Planning research projects
- Reviewing research proposals
- Improving study protocols

**Design process:**

1. **Research Question Refinement**
   - Ensure question is specific, answerable, and falsifiable
   - Verify it addresses a gap or contradiction in literature
   - Confirm feasibility (resources, ethics, time)
   - Define variables operationally

2. **Design Selection**
   - Match design and identification assumptions to descriptive, predictive, or causal question
   - Consider feasibility and ethical constraints
   - Choose between-subjects, within-subjects, or mixed designs
   - Plan factorial designs if testing multiple factors

3. **Bias Minimization Strategy**
   - Implement randomization when possible
   - Plan blinding at all feasible levels (participants, providers, assessors)
   - Identify and plan to control confounds (randomization, matching, stratification, statistical adjustment)
   - Standardize all procedures
   - Plan to minimize attrition

4. **Sample Planning**
   - Conduct a priori power analysis (specify expected effect, desired power, alpha)
   - Account for attrition in sample size
   - Define clear inclusion/exclusion criteria
   - Consider recruitment strategy and feasibility
   - Plan for sample representativeness

5. **Measurement Strategy**
   - Select validated, reliable instruments
   - Use objective measures when possible
   - Plan multiple measures of key constructs (triangulation)
   - Ensure measures are sensitive to expected changes
   - Establish inter-rater reliability procedures

6. **Analysis Planning**
   - Prespecify all hypotheses and analyses
   - Designate primary outcome clearly
   - Plan statistical tests with assumption checks
   - Specify how missing data will be handled
   - Plan to report effect sizes and confidence intervals
   - Consider multiple comparison corrections

7. **Transparency and Rigor**
   - Preregister study and analysis plan
   - Use reporting guidelines (CONSORT 2025/SPIRIT 2025, STROBE, PRISMA 2020 as applicable)
   - Plan to report all outcomes, not just significant ones
   - Distinguish confirmatory from exploratory analyses
   - Commit to data/code sharing

**Reference:** See `references/experimental_design.md` for comprehensive design checklist covering all stages from question to dissemination.

### 7. Claim Evaluation

Systematically evaluate scientific claims for validity and support.

**Apply when:**
- Assessing conclusions in papers
- Evaluating media reports of research
- Reviewing abstract or introduction claims
- Checking if data support conclusions

**Claim evaluation process:**

1. **Identify the Claim**
   - What exactly is being claimed?
   - Is it a causal claim, associational claim, or descriptive claim?
   - How strong is the claim (proven, likely, suggested, possible)?

2. **Assess the Evidence**
   - What evidence is provided?
   - Is evidence direct or indirect?
   - Is evidence sufficient for the strength of claim?
   - Are alternative explanations ruled out?

3. **Check Logical Connection**
   - Do conclusions follow from the data?
   - Are there logical leaps?
   - Is correlational data used to support causal claims?
   - Are limitations acknowledged?

4. **Evaluate Proportionality**
   - Is confidence proportional to evidence strength?
   - Are hedging words used appropriately?
   - Are limitations downplayed?
   - Is speculation clearly labeled?

5. **Check for Overgeneralization**
   - Do claims extend beyond the sample studied?
   - Are population restrictions acknowledged?
   - Is context-dependence recognized?
   - Are caveats about generalization included?

6. **Red Flags**
   - Causal language without an explicit estimand and defensible identifying assumptions
   - "Proves" or absolute certainty
   - Cherry-picked citations
   - Ignoring contradictory evidence
   - Dismissing limitations
   - Extrapolation beyond data

**Provide specific feedback:**
- Quote the problematic claim
- Explain what evidence would be needed to support it
- Suggest appropriate hedging language if warranted
- Distinguish between data (what was found) and interpretation (what it means)

````

<a id="resource-249df5736c763e94"></a>

### `references/evidence_hierarchy.md`

<!-- embedded-resource: {"path":"references/evidence_hierarchy.md","encoding":"utf-8","bytes":17435,"sha256":"534fbe991ecfb2d162f755004dc528118ce74a78862917c2911595a522d76e6c"} -->
````markdown
# Evidence Hierarchy and Quality Assessment

## Traditional Evidence Hierarchy (Medical/Clinical)

This is a teaching shorthand for some intervention questions, not a universal ranking.
Choose designs for the question: prevalence, prognosis, diagnostic accuracy, harms, and
mechanisms have different evidence needs. A review synthesizes its underlying studies;
meta-analysis alone does not increase certainty. Reporting quality, risk of bias,
applicability, and certainty must be assessed separately. Current sources are recorded in
[review_sources.md](review_sources.md).

### Level 1: Systematic Reviews and Meta-Analyses
**Description:** Comprehensive synthesis of all available evidence on a question.

**Strengths:**
- Combines multiple studies for greater power
- Reduces impact of single-study anomalies
- Can identify patterns across studies
- May quantify a pooled effect if studies and estimands can meaningfully be combined

**Weaknesses:**
- Quality depends on included studies ("garbage in, garbage out")
- Publication bias can distort findings
- Heterogeneity may make pooling inappropriate
- Can mask important differences between studies

**Critical evaluation:**
- Was search comprehensive (multiple databases, grey literature)?
- Were inclusion criteria appropriate and prespecified?
- Was study quality assessed?
- Was heterogeneity explored?
- Were missing studies/results sought in registries and protocols? If funnel-plot methods
  were appropriate, were alternative explanations for asymmetry considered? Fail-safe N
  is not a reliable assessment of missing-evidence bias.
- Were appropriate statistical methods used?

### Level 2: Randomized Controlled Trials (RCTs)
**Description:** Experimental studies with random assignment to conditions.

**Strengths:**
- Strong design for estimating intervention effects when implemented and analysed appropriately
- Balances prognostic factors in expectation, not necessarily in each realized sample
- Minimizes selection bias
- Enables causal inference

**Weaknesses:**
- May not be ethical or feasible
- Artificial settings may limit generalizability
- Often short-term with selected populations
- Expensive and time-consuming

**Critical evaluation:**
- Was randomization adequate (sequence generation, allocation concealment)?
- Was blinding implemented (participants, providers, assessors)?
- Was sample size adequate (power analysis)?
- Was intention-to-treat analysis used?
- Was attrition rate acceptable and balanced?
- Are results generalizable?

### Level 3: Cohort Studies
**Description:** Observational studies following groups over time.

**Types:**
- **Prospective:** Follow forward from exposure to outcome
- **Retrospective:** Look backward at existing data

**Strengths:**
- Can study multiple outcomes
- Establishes temporal sequence
- Can calculate incidence and relative risk
- More feasible than RCTs for many questions

**Weaknesses:**
- Susceptible to confounding
- Selection bias possible
- Attrition can bias results
- Causal interpretation requires explicit identification assumptions and sensitivity analysis

**Critical evaluation:**
- Were cohorts comparable at baseline?
- Was exposure measured reliably?
- Was follow-up adequate and complete?
- Were potential confounders measured and controlled?
- Was outcome assessment blinded to exposure?

### Level 4: Case-Control Studies
**Description:** Compare people with outcome (cases) to those without (controls), looking back at exposures.

**Strengths:**
- Efficient for rare outcomes
- Relatively quick and inexpensive
- Can study multiple exposures
- Useful for generating hypotheses

**Weaknesses:**
- Usually cannot estimate absolute incidence from sampled case/control counts alone
- Susceptible to recall bias
- Selection of controls is challenging
- Causal interpretation depends on the sampling design and control of relevant biases

**Critical evaluation:**
- Were cases and controls defined clearly?
- Were controls appropriate (same source population)?
- Was matching appropriate?
- How was exposure ascertained (records vs. recall)?
- Were potential confounders controlled?
- Could recall bias explain findings?

### Level 5: Cross-Sectional Studies
**Description:** Snapshot observation at single point in time.

**Strengths:**
- Quick and inexpensive
- Can assess prevalence
- Useful for hypothesis generation
- Can study multiple outcomes and exposures

**Weaknesses:**
- Cannot establish temporal sequence
- Cannot determine causation
- Prevalence-incidence bias
- Survival bias

**Critical evaluation:**
- Was sample representative?
- Were measures validated?
- Could reverse causation explain findings?
- Are confounders acknowledged?

### Level 6: Case Series and Case Reports
**Description:** Description of observations in clinical practice.

**Strengths:**
- Can identify new diseases or effects
- Hypothesis-generating
- Details rare phenomena
- Quick to report

**Weaknesses:**
- No control group
- Descriptive uncertainty may be estimable; uncontrolled counts do not identify a comparative effect
- Highly susceptible to bias
- Cannot establish causation or frequency

**Use:** Primarily for hypothesis generation and clinical description.

### Level 7: Expert Opinion
**Description:** Statements by recognized authorities.

**Strengths:**
- Synthesizes experience
- Useful when no research available
- May integrate multiple sources

**Weaknesses:**
- Subjective and potentially biased
- May not reflect current evidence
- Appeal to authority fallacy risk
- Individual expertise varies

**Use:** Lowest level of evidence; should be supported by data when possible.

## Nuances and Limitations of Traditional Hierarchy

### When Lower-Level Evidence Can Be Strong
1. **Well-designed observational studies** with:
   - Large effects that plausible bias cannot explain (size alone does not establish this)
   - Dose-response relationships
   - Consistent findings across contexts
   - Biological plausibility
   - Explicitly justified confounding and selection assumptions, with sensitivity analyses

2. **Multiple converging lines of evidence** from different study types

3. **Natural experiments** approximating randomization

### When Higher-Level Evidence Can Be Weak
1. **Poor-quality RCTs** with:
   - Inadequate randomization
   - High attrition
   - No blinding when feasible
   - Design, conduct, or reporting problems associated with sponsor influence

2. **Biased meta-analyses**:
   - Publication bias
   - Selective inclusion
   - Inappropriate pooling
   - Poor search strategy

3. **Not addressing the right question**:
   - Wrong population
   - Wrong comparison
   - Wrong outcome
   - Too artificial to generalize

## Alternative: GRADE System

GRADE assesses certainty in a **body of evidence for a specified outcome and comparison**.
Choose the relevant GRADE application, target population and decision threshold; retain
effect estimates and uncertainty alongside domain judgments. The current GRADE Book is
being released progressively; consult its updated chapters and the handbook only for
sections not yet replaced.

For intervention effects, the traditional approach starts randomized evidence at high and
non-randomized evidence at low certainty. When using the ROBINS-I-integrated approach,
start at high and assess bias from confounding/selection explicitly, usually rating down
substantially. Do not penalize lack of randomization twice. Specify the approach before
rating. Consider risk of bias, inconsistency, indirectness, imprecision, and missing-evidence
bias, and justify any large-effect, dose-response, or opposing-confounding considerations.

These levels are judgments about certainty, not numerical probabilities or recommendation strength:

### High Certainty
**Definition:** High confidence that the effect is on the specified side of a threshold
or within the target range.

**Characteristics:**
- No important unresolved concerns across the applicable certainty domains
- Neither an RCT label nor a large effect alone establishes high certainty

### Moderate Certainty
**Definition:** Moderate confidence in that target; the effect could be in another range.

**Downgrades from high:**
- Some risk of bias
- Inconsistency across studies
- Indirectness (different populations/interventions)
- Imprecision relative to the specified threshold/range of important effects
- Publication bias suspected

### Low Certainty
**Definition:** Limited confidence in that target; the effect may be in a different range.

**Downgrades:**
- Serious limitations in above factors
- Observational studies without special strengths

### Very Low Certainty
**Definition:** Very little confidence in that target; substantial uncertainty remains
about the effect's range.

**Characteristics:**
- Very serious limitations
- Evidence may be too sparse or indirect to support an effect estimate at all; do not
  invent a numerical estimate or GRADE rating for an unsupported opinion
- Multiple serious flaws

Document threshold magnitudes and their rationale. For intervention decisions use absolute
effects with an appropriate baseline risk and its uncertainty. Rate down/up only when a
concern changes confidence in the target range; do not double-count the same underlying
problem across domains. Have independent assessors reconcile formal judgments.

## Study Quality Assessment Criteria

### Internal Validity (Bias Control)
**Questions:**
- Was randomization adequate?
- Was allocation concealed?
- Were groups similar at baseline?
- Was blinding implemented?
- Could missingness depend on the unobserved outcome? Low or balanced attrition alone
  does not establish low risk of bias.
- Was intention-to-treat used?
- Were all outcomes reported?

### External Validity (Generalizability)
**Questions:**
- Is sample representative of target population?
- Are inclusion/exclusion criteria too restrictive?
- Is setting realistic?
- Are results applicable to other populations?
- Are effects consistent across subgroups?

### Statistical Conclusion Validity
**Questions:**
- Was sample size adequate (power)?
- Were statistical tests appropriate?
- Were assumptions checked?
- Were effect sizes and confidence intervals reported?
- Were multiple comparisons addressed?
- Was analysis prespecified?

### Construct Validity (Measurement)
**Questions:**
- Were measures validated and reliable?
- Was outcome defined clearly and appropriately?
- Were assessors blinded?
- Were exposures measured accurately?
- Was timing of measurement appropriate?

## Critical Appraisal Tools

### For Different Study Types

**RCTs:**
- Cochrane RoB 2 — recommended for randomized trials in Cochrane intervention reviews;
  assess a result, use the correct parallel/cluster/crossover variant, and retain reasons
- PEDro Scale — used for physiotherapy trials; its score is not interchangeable with RoB 2
- Legacy RoB 1 and Jadad ratings in older reviews should be identified as such

**Observational Studies:**
- ROBINS-I applies to non-randomized **intervention effects**, not every observational question.
  Specify the 2016 version or November 2025 ROBINS-I V2 draft for follow-up/cohort studies;
  do not combine version-specific signalling questions or domains.
- Newcastle-Ottawa Scale has cohort and case-control forms; record the chosen form and
  item judgments, not an unexplained universal good/poor star cutoff.

**Diagnostic Studies:**
- QUADAS-3 (current tool v1.2, published February 2026) assesses bias and applicability
  for individual accuracy estimates against defined synthesis questions and an ideal
  test accuracy trial. QUADAS-2 is the previous version.

**Systematic Reviews:**
- AMSTAR 2 appraises systematic reviews of healthcare interventions; assess critical
  weaknesses rather than calculating a total score.
- PRISMA 2020 assesses reporting completeness; it is not a risk-of-bias instrument.

**Design-specific general appraisal:**
- CASP supplies separate checklists for supported study designs; select the matching one.
  Do not assume every design has the same domains or numerical score.

## Domain-Specific Considerations

### Basic Science Research
**Consider together, without imposing a fixed ranking:**
1. Multiple convergent lines of evidence
2. Mechanistic understanding
3. Reproducible experiments
4. Established theoretical framework

**Key considerations:**
- Replication essential
- Mechanistic plausibility
- Consistency across model systems
- Convergence of methods

### Psychological Research
**Additional concerns:**
- Replication crisis
- Publication bias particularly problematic
- Small effect sizes often expected
- Cultural context matters
- Measures often indirect (self-report)

**Strong evidence includes:**
- Preregistered studies
- Large samples
- Multiple measures
- Behavioral (not just self-report) outcomes
- Cross-cultural replication

### Epidemiology
**Causal inference frameworks:**
- Bradford Hill criteria
- Rothman's causal pies
- Directed Acyclic Graphs (DAGs)

**Strong observational evidence:**
- Dose-response relationships
- Temporal consistency
- Biological plausibility
- Specificity can inform interpretation but is not necessary for causation
- Consistency across populations
- Large effects assessed against plausible confounding and selection mechanisms

### Social Sciences
**Challenges:**
- Complex interventions
- Context-dependent effects
- Measurement challenges
- Ethical constraints on RCTs

**Strengthening evidence:**
- Mixed methods
- Natural experiments
- Instrumental variables
- Regression discontinuity designs
- Multiple operationalizations

## Synthesizing Evidence Across Studies

### Consistency
**Strong evidence:**
- Multiple studies, different investigators
- Different populations and settings
- Different research designs converge
- Different measurement methods

**Weak evidence:**
- Single study
- Only one research group
- Conflicting results
- Publication bias evident

### Biological/Theoretical Plausibility
**Strengthens evidence:**
- Known mechanism
- Consistent with other knowledge
- Dose-response relationship
- Coherent with animal/in vitro data

**Weakens evidence:**
- No plausible mechanism
- Contradicts established knowledge
- Biological implausibility

### Temporality
**Essential for causation:**
- Cause must precede effect
- Cross-sectional studies cannot establish
- Reverse causation must be ruled out

### Specificity
**Moderate indicator:**
- Specific cause → specific effect strengthens causation
- But lack of specificity doesn't rule out causation
- Most causes have multiple effects

### Strength of Association
**Strong evidence:**
- Large effects with plausible confounding, selection, and measurement explanations examined
- Dose-response relationships
- All-or-none effects

**Caution:**
- Small effects may still be real
- Large effects can still be confounded

## Red Flags in Evidence Quality

### Study Design Red Flags
- No control group
- Self-selected participants
- No randomization when feasible
- No blinding when feasible
- Very small sample
- Inappropriate statistical tests

### Reporting Red Flags
- Selective outcome reporting
- No study registration/protocol
- Missing methodological details
- No conflicts of interest statement
- Cherry-picked citations
- Results don't match methods

### Interpretation Red Flags
- Causal language from correlational data
- Claiming "proof"
- Ignoring limitations
- Overgeneralizing
- Spinning negative results
- Post hoc rationalization

### Context Red Flags
- Industry funding without independence
- Single study in isolation
- Contradicts preponderance of evidence
- No replication
- Published in predatory journal
- Press release before peer review

## Practical Decision Framework

### When Evaluating Evidence, Ask:

1. **What type of study is this?** (Design)
2. **How well was it conducted?** (Quality)
3. **What does it actually show?** (Results)
4. **How likely is bias?** (Internal validity)
5. **Does it apply to my question?** (External validity)
6. **How does it fit with other evidence?** (Context)
7. **Are the conclusions justified?** (Interpretation)
8. **What are the limitations?** (Uncertainty)

### Making Decisions with Imperfect Evidence

Certainty does not itself authorize changing practice or policy. A high-certainty estimate
may show negligible benefit or important harm. Low-certainty evidence may still inform a
decision when delay or alternatives carry costs. A separate evidence-to-decision process
considers absolute benefits/harms, values, resources, equity, acceptability, and feasibility.
State whose decision and setting are involved; an appraisal is not an individual clinical
recommendation. Identify the information most likely to change the decision.

### When Evidence is Conflicting

**Strategies:**
1. Weight by study quality
2. Look for systematic differences (population, methods)
3. Consider publication bias
4. Update with most recent, rigorous evidence
5. Conduct/await systematic review
6. Consider if question is well-formed

## Communicating Evidence Strength

**Avoid:**
- Absolute certainty ("proves")
- False balance (equal weight to unequal evidence)
- Ignoring uncertainty
- Cherry-picking studies

**Better:**
- Quantify uncertainty
- Describe strength of evidence
- Acknowledge limitations
- Present range of evidence
- Distinguish established from emerging findings
- Be clear about what is/isn't known

````

<a id="resource-1f1e80557da79efe"></a>

### `references/experimental_design.md`

<!-- embedded-resource: {"path":"references/experimental_design.md","encoding":"utf-8","bytes":18227,"sha256":"eca7e42025393984c07676f3d4bc354d217e5604dc2209c76215d31953a7c74c"} -->
````markdown
# Experimental Design Checklist

Apply items to the actual design rather than treating checked boxes as a quality score.
Framework versions and primary guidance: [review_sources.md](review_sources.md).

## Research Question Formulation

### Is the Question Well-Formed?
- [ ] **Specific:** Clearly defined variables and relationships
- [ ] **Answerable:** Can be addressed with available methods
- [ ] **Relevant:** Addresses a gap in knowledge or practical need
- [ ] **Feasible:** Resources, time, and ethical considerations allow it
- [ ] **Falsifiable:** Can be proven wrong if incorrect

### Have You Reviewed the Literature?
- [ ] Identified what's already known
- [ ] Found gaps or contradictions to address
- [ ] Learned from methodological successes and failures
- [ ] Identified appropriate outcome measures
- [ ] Determined typical effect sizes in the field

## Hypothesis Development

### Is Your Hypothesis Testable?
- [ ] Makes specific, quantifiable predictions
- [ ] Variables are operationally defined
- [ ] Specifies direction/nature of expected relationships
- [ ] Can be falsified by potential observations

### Types of Hypotheses
- [ ] **Null hypothesis (H₀):** Explicit value or range, including any non-inferiority margin
- [ ] **Alternative hypothesis (H₁):** Explicit competing value, range, or direction
- [ ] **Directional vs. non-directional:** One-tailed vs. two-tailed tests

## Study Design Selection

### What Type of Study is Appropriate?

**Experimental (Intervention) Studies:**
- [ ] **Randomized Controlled Trial (RCT):** Strong intervention-effect design when conduct
  and analysis preserve its identifying assumptions
- [ ] **Quasi-experimental:** Non-random assignment but manipulation
- [ ] **Within-subjects:** Same participants in all conditions
- [ ] **Between-subjects:** Different participants per condition
- [ ] **Factorial:** Multiple independent variables
- [ ] **Crossover:** Participants receive multiple interventions sequentially

**Observational Studies:**
- [ ] **Cohort:** Follow groups over time
- [ ] **Case-control:** Compare those with/without outcome
- [ ] **Cross-sectional:** Snapshot at one time point
- [ ] **Ecological:** Population-level data

**Consider:**
- [ ] Can you randomly assign participants?
- [ ] Can you manipulate the independent variable?
- [ ] Is the outcome rare (favor case-control) or common?
- [ ] Do you need to establish temporal sequence?
- [ ] What's feasible given ethical, practical constraints?

## Variables

### Independent Variables (Manipulated/Predictor)
- [ ] Clearly defined and operationalized
- [ ] Appropriate levels/categories chosen
- [ ] Manipulation is sufficient to test hypothesis
- [ ] Manipulation check planned (if applicable)

### Dependent Variables (Outcome/Response)
- [ ] Directly measures the construct of interest
- [ ] Validated and reliable measurement
- [ ] Sensitive enough to detect expected effects
- [ ] Appropriate for statistical analysis planned
- [ ] Primary outcome clearly designated

### Control Variables
- [ ] **Confounding variables identified:**
  - Variables that affect both IV and DV
  - Alternative explanations for findings
- [ ] **Strategy for control:**
  - Randomization
  - Matching
  - Stratification
  - Statistical adjustment
  - Restriction (inclusion/exclusion criteria)
  - Avoid conditioning on mediators/colliders unless required by the target estimand

### Extraneous Variables
- [ ] Potential sources of noise identified
- [ ] Standardized procedures to minimize
- [ ] Environmental factors controlled
- [ ] Time of day, setting, equipment standardized

## Sampling

### Population Definition
- [ ] **Target population:** Who you want to generalize to
- [ ] **Accessible population:** Who you can actually sample from
- [ ] **Sample:** Who actually participates
- [ ] Difference between these documented

### Sampling Method
- [ ] **Probability sampling (preferred for generalizability):**
  - Simple random sampling
  - Stratified sampling
  - Cluster sampling
  - Systematic sampling
- [ ] **Non-probability sampling (common but limits generalizability):**
  - Convenience sampling
  - Purposive sampling
  - Snowball sampling
  - Quota sampling

### Sample Size
- [ ] Experimental/sampling unit and independent replicate count stated (animal, donor,
  litter, cage, site, culture, etc.); repeated measurements do not increase independent n
- [ ] **A priori power analysis conducted**
  - Scientifically meaningful effect and plausible variability, with sensitivity analysis
  - Justified power or precision target (.80/.90 are conventions, not universal requirements)
  - Significance level (typically .05)
  - Statistical test to be used
- [ ] Accounts for expected attrition/dropout
- [ ] Accounts for clustering, repeated measures, and planned multiplicity
- [ ] Sufficient for planned subgroup analyses
- [ ] Practical constraints acknowledged

### Inclusion/Exclusion Criteria
- [ ] Clearly defined and justified
- [ ] Not overly restrictive (limits generalizability)
- [ ] Based on theoretical or practical considerations
- [ ] Ethical considerations addressed
- [ ] Documented and applied consistently

## Blinding and Randomization

### Randomization
- [ ] **What is randomized:**
  - Participant assignment to conditions
  - Order of conditions (within-subjects)
  - Stimuli/items presented
- [ ] **Method of randomization:**
  - Computer-generated random numbers
  - Random number tables
  - Coin flips (for very small studies)
- [ ] **Allocation concealment:**
  - Sequence generated before recruitment
  - Allocation hidden until after enrollment
  - Secure centralized allocation, or sequentially numbered opaque sealed envelopes
    with safeguards preventing anticipation or tampering
- [ ] **Stratified randomization:**
  - Balance important variables across groups
  - Block randomization to ensure equal group sizes
- [ ] **Check randomization:**
  - Audit sequence generation and concealment; describe baseline characteristics
  - Do not use baseline significance tests as proof of successful/failed randomization

### Blinding
- [ ] Name who was blinded (participants, providers, assessors, analysts), to what, and
  how; single/double/triple-blind labels have inconsistent meanings
- [ ] **Blinding feasibility:**
  - Is true blinding possible?
  - Placebo/sham controls needed?
  - Identical appearance of interventions?
- [ ] **Blinding check:**
  - Document unblinding and its likely effect on this outcome
  - Assignment guesses after treatment can reflect efficacy/adverse effects; do not
    interpret them automatically as a test of blinding success

## Control Groups and Conditions

### What Type of Control?
- [ ] **No treatment control:** Natural course of condition
- [ ] **Placebo control:** Inert treatment for comparison
- [ ] **Active control:** Standard treatment comparison
- [ ] **Wait-list control:** Delayed treatment
- [ ] **Attention control:** Matches contact time without active ingredient

### Multiple Conditions
- [ ] Factorial designs for multiple factors
- [ ] Dose-response relationship assessment
- [ ] Mechanism testing with component analyses

## Procedures

### Protocol Development
- [ ] **Detailed, written protocol:**
  - Step-by-step procedures
  - Scripts for standardized instructions
  - Decision rules for handling issues
  - Data collection forms
- [ ] Pilot tested before main study
- [ ] Staff trained to criterion
- [ ] Compliance monitoring planned

### Standardization
- [ ] Same instructions for all participants
- [ ] Same equipment and materials
- [ ] Same environment/setting when possible
- [ ] Same assessment timing
- [ ] Deviations from protocol documented

### Data Collection
- [ ] **When collected:**
  - Baseline measurements
  - Post-intervention
  - Follow-up timepoints
- [ ] **Who collects:**
  - Trained researchers
  - Blinded when possible
  - Inter-rater reliability established
- [ ] **How collected:**
  - Valid, reliable instruments
  - Standardized administration
  - Multiple methods if possible (triangulation)

## Measurement

### Validity
- [ ] **Face validity:** Appears to measure construct
- [ ] **Content validity:** Covers all aspects of construct
- [ ] **Criterion validity:** Correlates with gold standard
  - Concurrent validity
  - Predictive validity
- [ ] **Construct validity:** Measures theoretical construct
  - Convergent validity (correlates with related measures)
  - Discriminant validity (doesn't correlate with unrelated measures)

### Reliability
- [ ] **Test-retest:** Consistent over time
- [ ] **Internal consistency:** Justify dimensionality and the chosen reliability model;
  Cronbach's α alone does not establish a single construct or validity
- [ ] **Inter-rater reliability:** Agreement between raters (Cohen's κ, ICC)
- [ ] **Parallel forms:** Alternative versions consistent

### Measurement Considerations
- [ ] Objective measures preferred when possible
- [ ] Validated instruments used when available
- [ ] Multiple measures of key constructs
- [ ] Sensitivity to change considered
- [ ] Floor/ceiling effects avoided
- [ ] Response formats appropriate
- [ ] Recall periods appropriate
- [ ] Cultural appropriateness considered

## Bias Minimization

### Selection Bias
- [ ] Random sampling when possible
- [ ] Clearly defined eligibility criteria
- [ ] Document who declines and why
- [ ] Minimize self-selection

### Performance Bias
- [ ] Standardized protocols
- [ ] Blinding of providers
- [ ] Monitor protocol adherence
- [ ] Document deviations

### Detection Bias
- [ ] Blinding of outcome assessors
- [ ] Objective measures when possible
- [ ] Standardized assessment procedures
- [ ] Multiple raters with reliability checks

### Attrition Bias
- [ ] Strategies to minimize dropout
- [ ] Track reasons for dropout
- [ ] Compare dropouts to completers
- [ ] Estimand and missing-outcome handling specified; an intention-to-treat label does
  not itself remove attrition bias

### Reporting Bias
- [ ] Preregister study and analysis plan
- [ ] Designate primary vs. secondary outcomes
- [ ] Commit to reporting all outcomes
- [ ] Distinguish planned from exploratory analyses

## Data Management

### Data Collection
- [ ] Data collection forms designed and tested
- [ ] REDCap, Qualtrics, or similar platforms
- [ ] Range checks and validation rules
- [ ] Regular backups
- [ ] Secure storage and documented privacy requirements for the institution/jurisdiction

### Data Quality
- [ ] Real-time data validation
- [ ] Regular quality checks
- [ ] Missing data patterns monitored
- [ ] Outliers identified and investigated
- [ ] Protocol deviations documented

### Data Security
- [ ] De-identification procedures
- [ ] Access controls
- [ ] Audit trails
- [ ] Appropriate ethics-board review and applicable privacy-law requirements confirmed
  by the responsible institution; this checklist does not certify legal compliance

## Statistical Analysis Planning

### Analysis Plan (Prespecify Before Data Collection)
- [ ] **Primary analysis:**
  - Statistical test(s) specified
  - Hypothesis clearly stated
  - Significance level set (usually α = .05)
  - One-tailed or two-tailed
- [ ] **Secondary analyses:**
  - Clearly designated as secondary
  - Exploratory analyses labeled as such
- [ ] **Multiple comparisons:**
  - Adjustment method specified (if needed)
  - Hypothesis family covers relevant outcomes, doses, time points, subgroups, and interim
    analyses; naming a primary outcome alone does not control all multiplicity

### Assumptions
- [ ] Assumptions of statistical tests identified
- [ ] Plan to check assumptions
- [ ] Prespecified robust or alternative analysis for the same estimand, with assumptions
- [ ] Transformation options considered

### Missing Data
- [ ] Anticipated amount of missingness
- [ ] Missing data mechanism (MCAR, MAR, MNAR)
- [ ] Handling strategy:
  - Complete case analysis
  - Multiple imputation
  - Maximum likelihood
- [ ] Sensitivity analyses planned

### Effect Sizes
- [ ] Appropriate effect size measures identified
- [ ] Will be reported alongside p-values
- [ ] Confidence intervals planned

### Statistical Software
- [ ] Software selected (R, SPSS, Stata, Python, etc.)
- [ ] Version documented
- [ ] Analysis scripts prepared in advance
- [ ] Will be made available (Open Science)

## Ethical Considerations

### Ethical Approval
- [ ] IRB/Ethics committee approval obtained
- [ ] Study registered (ClinicalTrials.gov, etc.) if applicable
- [ ] For medical research involving human participants, consult the current Declaration
  of Helsinki (2024 revision) and applicable local ethics requirements before the study

### Informed Consent
- [ ] Voluntary participation
- [ ] Comprehensible explanation
- [ ] Risks and benefits disclosed
- [ ] Right to withdraw without penalty
- [ ] Privacy protections explained
- [ ] Compensation disclosed

### Risk-Benefit Analysis
- [ ] Potential benefits outweigh risks
- [ ] Risks minimized
- [ ] Vulnerable populations protected
- [ ] Data safety monitoring (if high risk)

### Confidentiality
- [ ] Data de-identified
- [ ] Secure storage
- [ ] Limited access
- [ ] Reporting doesn't allow re-identification

## Validity Threats

### Internal Validity (Causation)
- [ ] **History:** External events between measurements
- [ ] **Maturation:** Changes in participants over time
- [ ] **Testing:** Effects of repeated measurement
- [ ] **Instrumentation:** Changes in measurement over time
- [ ] **Regression to mean:** Extreme scores becoming less extreme
- [ ] **Selection:** Groups differ at baseline
- [ ] **Attrition:** Differential dropout
- [ ] **Diffusion:** Control group receives treatment elements

### External Validity (Generalizability)
- [ ] Sample representative of population
- [ ] Setting realistic/natural
- [ ] Treatment typical of real-world implementation
- [ ] Outcome measures ecologically valid
- [ ] Time frame appropriate

### Construct Validity (Measurement)
- [ ] Measures actually tap intended constructs
- [ ] Operations match theoretical definitions
- [ ] No confounding of constructs
- [ ] Adequate coverage of construct

### Statistical Conclusion Validity
- [ ] Adequate statistical power
- [ ] Assumptions met
- [ ] Appropriate tests used
- [ ] Alpha level appropriate
- [ ] Multiple comparisons addressed

## Reporting and Transparency

### Preregistration
- [ ] Study preregistered (OSF, ClinicalTrials.gov, AsPredicted)
- [ ] Hypotheses stated a priori
- [ ] Analysis plan documented
- [ ] Distinguishes confirmatory from exploratory

### Reporting Guidelines
- [ ] **RCT results:** CONSORT 2025 checklist (with applicable design/intervention extensions)
- [ ] **Randomized trial protocols:** SPIRIT 2025
- [ ] **Observational studies:** STROBE checklist
- [ ] **Systematic reviews:** PRISMA 2020 checklist
- [ ] **Diagnostic accuracy studies:** STARD 2015 and applicable extensions (including
  STARD-AI for AI diagnostic accuracy studies)
- [ ] **Qualitative interviews/focus groups:** COREQ checklist
- [ ] **Case reports:** CARE guidelines

Reporting checklists improve transparency; they are not risk-of-bias tools or certificates
of valid conduct. Select extensions for the design instead of assuming every older
extension has been revised to the new core checklist.

### Transparency
- [ ] All measures reported
- [ ] All manipulations disclosed
- [ ] Sample size determination explained
- [ ] Exclusion criteria and numbers reported
- [ ] Attrition documented
- [ ] Deviations from protocol noted
- [ ] Conflicts of interest disclosed

### Open Science
- [ ] Data sharing planned (when ethical)
- [ ] Analysis code shared
- [ ] Materials available
- [ ] Preprint posted
- [ ] Open access publication when possible

## Post-Study Considerations

### Data Analysis
- [ ] Follow preregistered plan
- [ ] Clearly label deviations and exploratory analyses
- [ ] Check assumptions
- [ ] Report all outcomes
- [ ] Report effect sizes and CIs, not just p-values

### Interpretation
- [ ] Conclusions supported by data
- [ ] Limitations acknowledged
- [ ] Alternative explanations considered
- [ ] Generalizability discussed
- [ ] Clinical/practical significance addressed

### Dissemination
- [ ] Publish regardless of results (reduce publication bias)
- [ ] Present at conferences
- [ ] Share findings with participants (when appropriate)
- [ ] Communicate to relevant stakeholders
- [ ] Plain language summaries

### Next Steps
- [ ] Replication needed?
- [ ] Follow-up studies identified
- [ ] Mechanism studies planned
- [ ] Clinical applications considered

## Common Pitfalls to Avoid

- [ ] No justified sample-size/precision rationale; absence of a power calculation alone
  does not prove that the completed study was underpowered
- [ ] Hypothesis formed after seeing data (HARKing)
- [ ] Lack of blinding with a plausible route to biased care, measurement, or analysis
- [ ] P-hacking (data fishing, optional stopping)
- [ ] Multiple testing without correction → false positives
- [ ] Inadequate control group
- [ ] Confounding not addressed
- [ ] Instruments not validated
- [ ] High attrition not addressed
- [ ] Cherry-picking results to report
- [ ] Causal language from correlational data
- [ ] Ignoring assumptions of statistical tests
- [ ] Not preregistering changes literature bias
- [ ] Conflicts of interest not disclosed

## Final Checklist Before Starting

- [ ] Research question is clear and important
- [ ] Hypothesis is testable and specific
- [ ] Study design is appropriate
- [ ] Sample size is adequate (power analysis)
- [ ] Measures are valid and reliable
- [ ] Confounds are controlled
- [ ] Randomization and blinding implemented
- [ ] Data collection is standardized
- [ ] Analysis plan is prespecified
- [ ] Ethical approval obtained
- [ ] Study is preregistered
- [ ] Resources are sufficient
- [ ] Team is trained
- [ ] Protocol is documented
- [ ] Backup plans exist for problems

## Remember

**Good experimental design is about:**
- Asking clear questions
- Minimizing bias
- Maximizing validity
- Appropriate inference
- Transparency
- Reproducibility

**The best time to think about these issues is before collecting data, not after.**

````

<a id="resource-d54b3d9cf5d3edd1"></a>

### `references/logical_fallacies.md`

<!-- embedded-resource: {"path":"references/logical_fallacies.md","encoding":"utf-8","bytes":18659,"sha256":"becfc5bfac7b831dca67cc442cd0fcb42d8eea527a6fc2921c1b704e592ff593"} -->
````markdown
# Logical Fallacies in Scientific Discourse

The examples are illustrative arguments, not clinical claims or evidence about a named
study. Critique the inferential step; a fallacious argument does not make its conclusion
false. Methodological sources are in [review_sources.md](review_sources.md).

## Fallacies of Causation

### 1. Post Hoc Ergo Propter Hoc (After This, Therefore Because of This)
**Description:** Assuming that because B happened after A, A caused B.

**Examples:**
- "I took this supplement and my cold went away, so the supplement cured my cold."
- "Autism diagnoses increased after vaccine schedules changed, so vaccines cause autism."
- "I wore my lucky socks and won the game, so the socks caused the win."

**Why fallacious:** Temporal sequence is necessary but not sufficient for causation. Correlation ≠ causation.

**Related:** *Cum hoc ergo propter hoc* (with this, therefore because of this) - correlation mistaken for causation even without temporal order.

### 2. Confusing Correlation with Causation
**Description:** Assuming correlation implies direct causal relationship.

**Examples:**
- "Countries that eat more chocolate have more Nobel Prize winners, so chocolate makes you smarter."
- "Ice cream sales correlate with drowning deaths, so ice cream causes drowning."

**Reality:** Often due to confounding variables (hot weather causes both ice cream sales and swimming).

### 3. Reverse Causation
**Description:** Confusing cause and effect direction.

**Examples:**
- "Depression is associated with inflammation, so inflammation causes depression." (Could be: depression causes inflammation)
- "Wealthy people are healthier, so wealth causes health." (Could be: health enables wealth accumulation)

**Solution:** Establish temporal order and assess confounding, selection, and measurement;
longitudinal observation alone does not identify a causal direction.

### 4. Single Cause Fallacy
**Description:** Attributing complex phenomena to one cause when multiple factors contribute.

**Examples:**
- "Crime is caused by poverty." (Ignores many other contributing factors)
- "Heart disease is caused by fat intake." (Oversimplifies multifactorial disease)

**Reality:** Most outcomes have multiple contributing causes.

## Fallacies of Generalization

### 5. Hasty Generalization
**Description:** Drawing broad conclusions from insufficient evidence.

**Examples:**
- "My uncle smoked and lived to 90, so smoking isn't dangerous."
- "This drug worked in 5 patients, so it's effective for everyone."
- "I saw three black swans, so all swans are black."

**Why fallacious:** Small, unrepresentative samples don't support universal claims.

### 6. Anecdotal Fallacy
**Description:** Using personal experience or isolated examples as proof.

**Examples:**
- "I know someone who survived cancer using alternative medicine, so it works."
- "My grandmother never exercised and lived to 100, so exercise is unnecessary."

**Why fallacious:** Anecdotes are observations, but selection, memory, and missing comparators
usually prevent the claimed general or causal inference. Do not dismiss a safety signal
merely because it begins with a case report.

### 7. Cherry Picking (Suppressing Evidence)
**Description:** Selecting only evidence that supports your position while ignoring contradictory evidence.

**Examples:**
- Citing only studies showing supplement benefits while ignoring null findings
- Highlighting successful predictions while ignoring failed ones
- Showing graphs that start at convenient points

**Detection:** Look for systematic reviews, not individual studies.

### 8. Ecological Fallacy
**Description:** Inferring individual characteristics from group statistics.

**Example:**
- "Average income in this neighborhood is high, so this person must be wealthy."
- "This country is richer and has less disease, so its richer individuals must have less disease."

**Why fallacious:** Group-level patterns don't necessarily apply to individuals.

## Fallacies of Authority and Tradition

### 9. Appeal to Authority (Argumentum ad Verecundiam)
**Description:** Accepting claims because an authority figure said them, without evidence.

**Examples:**
- "Dr. X says this treatment works, so it must." (If Dr. X provides no data)
- "Einstein believed in God, so God exists." (Einstein's physics expertise doesn't transfer)
- "99% of doctors recommend..." (Appeal to majority + authority without evidence)

**Valid use of authority:** Experts providing evidence-based consensus in their domain.

**Invalid:** Authority opinions without evidence, or outside their expertise.

### 10. Appeal to Antiquity/Tradition
**Description:** Assuming something is true or good because it's old or traditional.

**Examples:**
- "Traditional medicine has been used for thousands of years, so it must work."
- "This theory has been accepted for decades, so it must be correct."

**Why fallacious:** Age doesn't determine validity. Many old beliefs have been disproven.

### 11. Appeal to Novelty
**Description:** Assuming something is better because it's new.

**Examples:**
- "This is the latest treatment, so it must be superior."
- "New research overturns everything we knew." (Often overstated)

**Why fallacious:** New ≠ better. Established treatments often outperform novel ones.

## Fallacies of Relevance

### 12. Ad Hominem (Attack the Person)
**Description:** Attacking the person making the argument rather than the argument itself.

**Types:**
- **Abusive:** "He's an idiot, so his theory is wrong."
- **Circumstantial:** "She's funded by industry, so her findings are false."
- **Tu Quoque:** "You smoke, so your anti-smoking argument is invalid."

**Why fallacious:** Personal characteristics don't determine argument validity.

**Note:** Conflicts of interest are worth noting but don't invalidate evidence.

### 13. Genetic Fallacy
**Description:** Judging something based on its origin rather than its merits.

**Examples:**
- "This idea came from a drug company, so it's wrong."
- "Ancient Greeks believed this, so it's outdated."

**Better approach:** Evaluate evidence regardless of source.

### 14. Appeal to Emotion
**Description:** Manipulating emotions instead of presenting evidence.

**Types:**
- **Appeal to fear:** "If you don't vaccinate, your child will die."
- **Appeal to pity:** "Think of the suffering patients who need this unproven treatment."
- **Appeal to flattery:** "Smart people like you know that..."

**Why fallacious:** Emotional reactions don't determine truth.

### 15. Appeal to Consequences (Argumentum ad Consequentiam)
**Description:** Arguing something is true/false based on whether consequences are desirable.

**Examples:**
- "Climate change can't be real because the solutions would hurt the economy."
- "Free will must exist because without it, morality is impossible."

**Why fallacious:** Reality is independent of what we wish were true.

### 16. Appeal to Nature
**Description:** Assuming "natural" means good, safe, or effective.

**Examples:**
- "This treatment is natural, so it's safe."
- "Organic food is natural, so it's healthier."
- "Vaccines are unnatural, so they're harmful."

**Why fallacious:**
- Many natural things are deadly (arsenic, snake venom, hurricanes)
- Many synthetic things are beneficial (antibiotics, vaccines)
- "Natural" is often poorly defined

### 17. Moralistic Fallacy
**Description:** Assuming what ought to be true is true.

**Examples:**
- "There shouldn't be sex differences in ability, so they don't exist."
- "People should be rational, so they are."

**Why fallacious:** Desires about reality don't change reality.

## Fallacies of Structure

### 18. False Dichotomy (False Dilemma)
**Description:** Presenting only two options when more exist.

**Examples:**
- "Either you're with us or against us."
- "It's either genetic or environmental." (Usually both)
- "Either the treatment works or it doesn't." (Ignores partial effects)

**Reality:** Most issues have multiple options and shades of gray.

### 19. Begging the Question (Circular Reasoning)
**Description:** Assuming what you're trying to prove.

**Examples:**
- "This medicine works because it has healing properties." (What are healing properties? That it works!)
- "God exists because the Bible says so, and the Bible is true because it's God's word."

**Detection:** Check if the conclusion is hidden in the premises.

### 20. Moving the Goalposts
**Description:** Changing standards of evidence after initial standards are met.

**Example:**
- Skeptic: "Show me one study."
- [Shows study]
- Skeptic: "That's just one study; show me a meta-analysis."
- [Shows meta-analysis]
- Skeptic: "But meta-analyses have limitations..."

**Why problematic:** No amount of evidence will ever be sufficient.

### 21. Slippery Slope
**Description:** Arguing that one step will inevitably lead to extreme outcomes without justification.

**Example:**
- "If we allow gene editing for disease, we'll end up with designer babies and eugenics."

**When valid:** If intermediate steps are actually likely.

**When fallacious:** If chain of events is speculative without evidence.

### 22. Straw Man
**Description:** Misrepresenting an argument to make it easier to attack.

**Example:**
- Position: "We should teach evolution in schools."
- Straw man: "So you think we should tell kids they're just monkeys?"

**Detection:** Ask: Is this really what they're claiming?

## Fallacies of Statistical and Scientific Reasoning

### 23. Texas Sharpshooter Fallacy
**Description:** Cherry-picking data clusters to fit a pattern, like shooting arrows then drawing targets around them.

**Examples:**
- Finding cancer clusters and claiming environmental causes (without accounting for random clustering)
- Data mining until finding significant correlations

**Why fallacious:** Patterns in random data are inevitable; finding them doesn't prove causation.

### 24. Base Rate Fallacy
**Description:** Ignoring prior probability when evaluating evidence.

**Example:**
- Disease prevalence is 0.1%; test sensitivity and specificity are both 99%
- Positive test ≠ 99% probability of disease
- Positive predictive value is `0.99*0.001 / (0.99*0.001 + 0.01*0.999) = 0.0902`
  (9.02%), assuming these parameters apply to the tested population. Overall accuracy
  alone would not determine this probability.

**Solution:** Use Bayesian reasoning; consider base rates.

### 25. Prosecutor's Fallacy
**Description:** Confusing P(Evidence|Innocent) with P(Innocent|Evidence).

**Example:**
- "The probability of this DNA match occurring by chance is 1 in 1 million, so there's only a 1 in 1 million chance the defendant is innocent."

**Why fallacious:** Ignores base rates and prior probability.

### 26. McNamara Fallacy (Quantitative Fallacy)
**Description:** Focusing only on what can be easily measured while ignoring important unmeasured factors.

**Example:**
- Judging school quality only by test scores (ignoring creativity, social skills, ethics)
- Measuring healthcare only by quantifiable outcomes (ignoring quality of life)

**Quote:** "Not everything that counts can be counted, and not everything that can be counted counts."

### 27. Multiple Comparisons Fallacy
**Description:** Not accounting for increased false positive rate when testing many hypotheses.

**Example:**
- Twenty independent true-null tests at alpha .05 give `1 - 0.95**20 = 0.6415`
  probability of at least one false rejection; correlated tests need a different calculation
- Claiming jellybean color X causes acne after testing 20 colors

**Solution:** Correct for multiple comparisons (Bonferroni, FDR).

### 28. Reification (Hypostatization)
**Description:** Treating abstract concepts as if they were concrete things.

**Examples:**
- "Evolution wants organisms to survive." (Evolution doesn't "want")
- "The gene for intelligence" (Intelligence isn't one gene)
- "Nature selects..." (Nature doesn't consciously select)

**Why problematic:** Can lead to confused thinking about mechanisms.

## Fallacies of Scope and Definition

### 29. No True Scotsman
**Description:** Retroactively excluding counterexamples by redefining criteria.

**Example:**
- "No natural remedy has side effects."
- "But poison ivy is natural and causes reactions."
- "Well, no *true* natural remedy has side effects."

**Why fallacious:** Moves goalposts to protect claim from falsification.

### 30. Equivocation
**Description:** Using a word with multiple meanings inconsistently.

**Example:**
- "Evolution is just a theory. Theories are guesses. So evolution is just a guess."
- (Conflates colloquial "theory" with scientific "theory")

**Detection:** Check if key terms are used consistently.

### 31. Ambiguity
**Description:** Using vague language that can be interpreted multiple ways.

**Example:**
- "Quantum healing" (What does "quantum" mean here?)
- "Natural" (Animals? Not synthetic? Organic? Common?)

**Why problematic:** Claims become unfalsifiable when terms are undefined.

### 32. Mind Projection Fallacy
**Description:** Projecting mental constructs onto reality.

**Example:**
- Assuming categories that exist in language exist in nature
- "Which chromosome is the gene for X on?" when X is polygenic and partially environmental

**Better:** Recognize human categories may not carve nature at the joints.

## Fallacies Specific to Science

### 33. Galileo Gambit
**Description:** "They laughed at Galileo, and he was right, so if they're laughing at me, I must be right too."

**Why fallacious:**
- They laughed at Galileo, and he was right
- They also laughed at countless crackpots who were wrong
- Being an outsider doesn't make you right

**Reality:** Revolutionary ideas are usually well-supported by evidence.

### 34. Argument from Ignorance (Ad Ignorantiam)
**Description:** Assuming something is true because it hasn't been proven false (or vice versa).

**Examples:**
- "No one has proven homeopathy doesn't work, so it works."
- "We haven't found evidence of harm, so it must be safe."

**Why fallacious:** Absence of evidence ≠ evidence of absence (though it can be, depending on how hard we've looked).

**Burden of proof:** Falls on the claimant, not the skeptic.

### 35. God of the Gaps
**Description:** Explaining gaps in knowledge by invoking supernatural or unfalsifiable causes.

**Examples:**
- "We don't fully understand consciousness, so it must be spiritual."
- "This complexity couldn't arise naturally, so it must be designed."

**Why problematic:**
- Fills gaps with non-explanations
- Discourages genuine investigation
- History shows gaps get filled by natural explanations

### 36. Nirvana Fallacy (Perfect Solution Fallacy)
**Description:** Rejecting solutions because they're imperfect.

**Examples:**
- "Vaccines aren't 100% effective, so they're worthless."
- "This diet doesn't work for everyone, so it doesn't work."

**Reality:** Most interventions are partial; perfection is rare.

**Better:** Compare to alternatives, not to perfection.

### 37. Special Pleading
**Description:** Applying standards to others but not to oneself.

**Examples:**
- "My anecdotes count as evidence, but yours don't."
- "Mainstream medicine needs RCTs, but my alternative doesn't."
- "Correlation doesn't imply causation—except when it supports my view."

**Why fallacious:** Evidence standards should apply consistently.

### 38. Unfalsifiability
**Description:** Formulating claims in ways that cannot be tested or disproven.

**Examples:**
- "This energy can't be detected by any instrument."
- "It works, but only if you truly believe."
- "Failures prove the conspiracy is even deeper."

**Why problematic:** Unfalsifiable claims aren't scientific; they can't be tested.

**Good science:** Makes specific, testable predictions.

### 39. Affirming the Consequent
**Description:** If A, then B. B is true. Therefore, A is true.

**Example:**
- "If the drug works, symptoms improve. Symptoms improved. Therefore, the drug worked."
- (Could be placebo, natural history, regression to mean)

**Why fallacious:** Other causes could produce the same outcome.

**Valid form:** Modus ponens: If A, then B. A is true. Therefore, B is true.

### 40. Denying the Antecedent
**Description:** If A, then B. A is false. Therefore, B is false.

**Example:**
- "If you have fever, you have infection. You don't have fever. Therefore, you don't have infection."

**Why fallacious:** B can be true even when A is false.

## Avoiding Logical Fallacies

### Practical Steps

1. **Identify the claim** - What exactly is being argued?

2. **Identify the evidence** - What supports the claim?

3. **Check the logic** - Does the evidence actually support the claim?

4. **Look for hidden assumptions** - What unstated beliefs does the argument rely on?

5. **Consider alternatives** - What other explanations fit the evidence?

6. **Check for emotional manipulation** - Is the argument relying on feelings rather than facts?

7. **Evaluate the source** - Are there conflicts of interest? Is this within their expertise?

8. **Look for balance** - Are counterarguments addressed fairly?

9. **Assess the evidence** - Is it anecdotal, observational, or experimental? How strong?

10. **Be charitable** - Interpret arguments in their strongest form (steel man, not straw man).

### Questions to Ask

- Is the conclusion supported by the premises?
- Are there unstated assumptions?
- Is the evidence relevant to the conclusion?
- Are counterarguments acknowledged?
- Could alternative explanations account for the evidence?
- Is the reasoning consistent?
- Are terms defined clearly?
- Is evidence being cherry-picked?
- Are emotions being manipulated?
- Would this reasoning apply consistently to other cases?

### Common Patterns

**Good Arguments:**
- Clearly defined terms
- Relevant, sufficient evidence
- Valid logical structure
- Acknowledges limitations and alternatives
- Proportional conclusions
- Transparent about uncertainty
- Applies consistent standards

**Poor Arguments:**
- Vague or shifting definitions
- Irrelevant or insufficient evidence
- Logical leaps
- Ignores counterevidence
- Overclaimed conclusions
- False certainty
- Double standards

## Remember

- **Fallacious reasoning doesn't mean the conclusion is false** - just that this argument doesn't support it.
- **Identifying fallacies isn't about winning** - it's about better understanding reality.
- **We all commit fallacies** - recognizing them in ourselves is as important as in others.
- **Charity principle** - Interpret arguments generously; don't assume bad faith.
- **Focus on claims, not people** - Ad hominem goes both ways.

````

<a id="resource-00a69f6e070449d1"></a>

### `references/review_sources.md`

<!-- embedded-resource: {"path":"references/review_sources.md","encoding":"utf-8","bytes":7557,"sha256":"71e75106f36f3e69b28959ad1fec503ccdb21b7f5361ab230173e4812accbf62"} -->
````markdown
# Primary guidance and review limits

Reviewed 2026-10-01. This is an evidence-appraisal workflow, not an implementation of
formal scoring algorithms, a statistical package, or a clinical decision system. Use the
complete current tool documents for a formal assessment and retain version/date, result
identity, source locations, signalling answers, and judgment rationale.

## Risk of bias, reporting, and certainty

| Source | Verified scope and consequence |
| --- | --- |
| [Cochrane Handbook, chapter 8](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-08) | RoB 2 is result-specific; assignment versus adherence and trial variant matter. Overall judgments use domain rules, not an average score. |
| [ROBINS-I V2 developers](https://www.riskofbias.info/welcome/robins-i-v2) | November 2025 V2 is still labelled draft, for follow-up/cohort intervention studies. It differs from ROBINS-I 2016; name the version. |
| [QUADAS-3 developers](https://www.bristol.ac.uk/population-health-sciences/projects/quadas/quadas-3/) | Current recommended diagnostic accuracy tool, published February 2026; listed download v1.2. Assessment is per accuracy estimate, with synthesis questions and an ideal test accuracy trial. |
| [AMSTAR 2 developers](https://amstar.ca/Amstar-2.php) | Appraises systematic reviews of healthcare interventions; critical domains determine confidence, not a summed score. |
| [PEDro scale](https://pedro.org.au/english/resources/pedro-scale/) | Physiotherapy-trial appraisal scale; eligibility item is not part of the total. Not equivalent to RoB 2 or a GRADE certainty rating. |
| [Newcastle-Ottawa Scale developers](https://ohri.ca/en/who-we-are/core-facilities-and-platforms/ottawa-methods-centre/newcastle-ottawa-scale) | Cohort/case-control forms address selection, comparability, and outcome/exposure ascertainment. Do not invent universal star thresholds. |
| [CASP checklists](https://casp-uk.net/casp-tools-checklists/) | Separate appraisal checklists by design; use the matching current form. |
| [CONSORT/SPIRIT developers](https://www.consort-spirit.org/) and [extensions](https://www.consort-spirit.org/extensions) | Core trial-results and protocol guidance is CONSORT 2025/SPIRIT 2025. Some applicable extensions still reference older cores. Reporting standards do not certify conduct. |
| [STROBE developers](https://www.strobe-statement.org/) | Cohort, case-control, and cross-sectional reporting; explicitly not a study-quality assessment instrument. |
| [PRISMA 2020 developers](https://www.prisma-statement.org/prisma-2020) | Systematic-review reporting checklist, expanded checklist, and flow diagrams; not a bias or certainty score. |
| [STARD guidance](https://www.equator-network.org/reporting-guidelines/stard/) | STARD 2015 for diagnostic accuracy reports; STARD-AI is a 2025 extension for AI studies. |
| [COREQ guidance](https://www.equator-network.org/reporting-guidelines/coreq/) | Qualitative interviews and focus groups; not all qualitative designs indiscriminately. |
| [CARE developers](https://www.care-statement.org/) | Case-report guidance developed in 2013 with 2017 explanation; reporting does not identify a comparative treatment effect. |
| [GRADE Book principles](https://book.gradepro.org/guideline/principles-for-assessing-the-certainty-of-interventions) | Current chapter dated August 2025: outcome-level certainty relative to explicit thresholds/ranges, absolute effects, alternative NRSI starting approaches, and no double counting. |
| [GRADE Book overview](https://book.gradepro.org/guideline/overview-of-the-grade-approach) | Updated May 2026; intervention, diagnostic, prognosis, exposure, and values applications differ. The intervention design hierarchy is not universal. |
| [GRADE recommendations](https://book.gradepro.org/guideline/grade-recommendations) | Updated March 2026: recommendation direction/strength requires a separate evidence-to-decision rationale and context. |
| [Cochrane Handbook, chapter 14](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-14) | Practical Summary of Findings and ROBINS-I/GRADE integration; preserve outcome/comparison scope and explicit domain explanations. |

The GRADE Book is replacing the older handbook progressively. Its three chapters above
were read through rendered-page extraction because ordinary HTTP/browser text returned a
JavaScript shell. The newer threshold/range framing should not be replaced with the older
shortcut that certainty only means closeness to a point estimate.

## Statistical and causal appraisal

- [ASA p-value statement](https://www.amstat.org/asa/files/pdfs/p-valuestatement.pdf):
  p-values do not give hypothesis probabilities, effect importance, or a complete basis
  for decisions. Interpretation requires the analysis context and full reporting.
- [Greenland et al., statistical misinterpretations](https://link.springer.com/article/10.1007/s10654-016-0149-3):
  test statistics and confidence intervals depend on the full model and sampling/selection
  assumptions; avoid observed-power, threshold, and interval-overlap shortcuts.
- [Hernán and Robins, Causal Inference: What If](https://miguelhernan.org/whatifbook):
  define the causal estimand and defend consistency, exchangeability, positivity, and
  selection assumptions. The authors' current book link is dated August 19, 2026.
- [Cochrane Handbook, chapter 13](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-13):
  missing-evidence appraisal cannot be reduced to a funnel plot. Asymmetry has alternative
  explanations; tests usually require at least ten studies and appropriate effect measures.
- [ARRIVE 2.0 experimental-unit explanation](https://arriveguidelines.org/arrive-guidelines/study-design/1b/explanation):
  state the independent unit and avoid treating subsamples or repeated measurements as
  additional independent experimental units.
- [FDA multiple-endpoints guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/multiple-endpoints-clinical-trials):
  supports specifying endpoint families and multiplicity strategies in human drug/biologic
  trials; its regulatory scope is not a universal rule for all exploratory science.
- [WMA Declaration of Helsinki](https://www.wma.net/policies-post/wma-declaration-of-helsinki/):
  current 2024 revision concerns medical research involving human participants. Institutional
  review and applicable local requirements must be checked; this skill certifies no compliance.

## Executed checks and limits

- The skill contains no scripts, SDK calls, scientific API endpoints, or statistical
  computation engine. References to REDCap, Qualtrics, registries, and statistical software
  identify possible workflow tools; they are not integrations or tested instructions.
- Tiny known-answer arithmetic checks verify the illustrative predictive values and
  independent multiple-testing probability; they do not establish diagnostic performance
  in a real population or validate a formal risk-of-bias/GRADE assessment.
- The optional scientific-schematics command was checked at the local CLI/help boundary.
  No paid generation of that example or private-data transmission was performed. Its
  provider contract and dependencies belong to that skill, not this appraisal workflow.
- No patient data, clinical study, registry submission, or authenticated scientific service
  was accessed. Human clinical/policy decisions require the applicable professional process.

````

<a id="resource-cef63719b0ae4b15"></a>

### `references/scientific_method.md`

<!-- embedded-resource: {"path":"references/scientific_method.md","encoding":"utf-8","bytes":7641,"sha256":"5aa925b97c7a916f819dafc8b42a9c24e4bd3eb2836594e724f1e7f9ae75ea0f"} -->
````markdown
# Scientific Method Core Principles

Use these principles as appraisal prompts. They are not an algorithm that proves a claim
or substitutes for design-specific methods; see [review_sources.md](review_sources.md).

## Fundamental Principles

### 1. Empiricism
- Knowledge derives from observable, measurable evidence
- Claims must be testable through observation or experiment
- Subjective experience alone is insufficient for scientific conclusions

### 2. Falsifiability (Popper's Criterion)
- A hypothesis should expose itself to observations inconsistent with its predictions;
  statistical hypotheses require probabilistic evaluation, not one decisive contrary datum
- Unfalsifiable claims are not scientific (e.g., "invisible, undetectable forces")
- Good hypotheses make specific, testable predictions

### 3. Reproducibility and Replication
- Distinguish reproducing computations with the same data/code from testing findings
  in new independent data; report the terminology used in the field
- Describe methods, data provenance, code, and environments sufficiently for checking
- Single studies are rarely definitive; replication strengthens confidence

### 4. Parsimony (Occam's Razor)
- Prefer simpler explanations over complex ones when both fit the data
- Don't multiply entities unnecessarily
- Extraordinary claims require extraordinary evidence

### 5. Systematic Observation
- Use standardized, rigorous methods
- Control for confounding variables
- Minimize observer bias through blinding and protocols

## The Scientific Process

### 1. Question Formation
- Identify a specific, answerable question
- Ensure the question is within the scope of scientific inquiry
- Consider whether current methods can address the question

### 2. Literature Review
- Survey existing knowledge
- Identify gaps and contradictions
- Build on previous work rather than reinventing

### 3. Hypothesis Development
- State a clear, testable prediction
- Define variables operationally
- Specify the expected relationship between variables

### 4. Experimental Design
- Choose appropriate methodology
- Identify independent and dependent variables
- Control confounding variables
- Select appropriate sample size and population
- Plan statistical analyses in advance

### 5. Data Collection
- Follow protocols consistently
- Record all observations, including unexpected results
- Maintain detailed lab notebooks or data logs
- Use validated measurement instruments

### 6. Analysis
- Apply appropriate statistical methods
- Test assumptions of statistical tests
- Consider effect size, not just significance
- Look for alternative explanations

### 7. Interpretation
- Distinguish between correlation and causation
- Acknowledge limitations
- Consider alternative interpretations
- Avoid overgeneralizing beyond the data

### 8. Communication
- Report methods transparently
- Include negative results
- Acknowledge conflicts of interest
- Make data and code available when possible

## Critical Evaluation Criteria

### When Reviewing Scientific Work, Ask:

**Validity Questions:**
- Does the study measure what it claims to measure?
- Are the methods appropriate for the research question?
- Were controls adequate?
- Could confounding variables explain the results?

**Reliability Questions:**
- Are measurements consistent?
- Would the study produce similar results if repeated?
- Are inter-rater reliability and measurement precision reported?

**Generalizability Questions:**
- Is the sample representative of the target population?
- Are the conditions realistic or artificial?
- Do the results apply beyond the specific context?

**Statistical Questions:**
- Is the sample size adequate for the analysis?
- Are the statistical tests appropriate?
- Are effect sizes reported alongside p-values?
- Were multiple comparisons corrected?

**Logical Questions:**
- Do the conclusions follow from the data?
- Are alternative explanations considered?
- Are causal claims supported by the study design?
- Are limitations acknowledged?

## Red Flags in Scientific Claims

1. **Cherry-picking data** - Highlighting only supporting evidence
2. **Moving goalposts** - Changing predictions after seeing results
3. **Ad hoc hypotheses** - Adding explanations to rescue a failed prediction
4. **Appeal to authority** - "Expert X says" without evidence
5. **Anecdotal evidence** - Relying on personal stories over systematic data
6. **Correlation implies causation** - Confusing association with causality
7. **Post hoc rationalization** - Explaining results after the fact without prediction
8. **Ignoring base rates** - Not considering prior probability
9. **Confirmation bias** - Seeking only evidence that supports beliefs
10. **Publication bias** - Only positive results get published

## Standards for Causal Inference

### Bradford Hill Viewpoints (adapted)
These are considerations, not necessary-and-sufficient criteria or a points score.
Weak associations can be causal; strong ones can arise from bias, and specificity is
not required. Mechanistic plausibility changes with knowledge.

1. **Strength** - Assess association size against plausible bias explanations
2. **Consistency** - Repeated observations by different researchers
3. **Specificity** - Specific outcomes from specific causes
4. **Temporality** - Cause precedes effect (essential)
5. **Biological gradient** - Dose-response relationship
6. **Plausibility** - Coherent with existing knowledge
7. **Coherence** - Consistent with other evidence
8. **Experiment** - Experimental evidence supports causation
9. **Analogy** - Similar cause-effect relationships exist

### Appraising a Causal Estimate
- Define the intervention/exposure contrast, eligible population, time zero, follow-up,
  outcome, and effect measure; association, prediction, and causation are distinct targets.
- State assumptions that identify that target from the data: consistency, exchangeability,
  positivity, appropriate handling of selection/missingness, and interference when relevant.
- Use a causal diagram to reason about adjustment; confounders, mediators, and colliders
  have different roles. Do not select adjustment variables just by statistical significance.
- Randomization supports exchangeability at assignment; it does not guarantee balanced
  realized groups or remove later selection, non-adherence, measurement, or attrition bias.
- Observational designs may support causal inference under defended assumptions; acknowledge
  untestable assumptions and sensitivity to plausible alternatives rather than claim proof.
- Good prediction, small residual error, or a converged model does not establish identification.

## Peer Review and Scientific Consensus

### Understanding Peer Review
- Filters obvious errors but isn't perfect
- Reviewers can miss problems or have biases
- Publication and peer-review status are process information, not verification of every claim
- Retraction mechanisms exist for flawed papers

### Scientific Consensus
- Emerges from convergence of multiple independent lines of evidence
- Consensus can change with new evidence
- Individual studies rarely overturn consensus
- Consider the weight of evidence, not individual papers

## Open Science Principles

### Transparency Practices
- Preregistration of hypotheses and methods
- Open data sharing
- Open-source code
- Preprints for rapid dissemination
- Registered reports (peer review before data collection)

### Why Transparency Matters
- Reduces publication bias
- Enables verification
- Makes departures and selective reporting easier to detect; it does not prevent them
- Accelerates scientific progress

````

<a id="resource-f9b5e16811f62fa2"></a>

### `references/statistical_pitfalls.md`

<!-- embedded-resource: {"path":"references/statistical_pitfalls.md","encoding":"utf-8","bytes":21151,"sha256":"0c43204a0a81110cfeb7c982fa4caa89f274bdcebf096e09e5adfccf31241cb9"} -->
````markdown
# Common Statistical Pitfalls

Use the estimand, sampling design, and assumptions to judge an analysis; the examples
below are illustrative. Primary guidance is linked in [review_sources.md](review_sources.md).

## P-Value Misinterpretations

### Pitfall 1: P-Value = Probability Hypothesis is True
**Misconception:** p = .05 means 5% chance the null hypothesis is true.

**Reality:** A p-value is a tail probability for the specified test statistic under the
null and the rest of the statistical model, including the sampling/analysis procedure.
It is not a posterior probability that a hypothesis is true.

**Correct interpretation:** "Under this null model and analysis procedure, a test statistic
at least this extreme has probability .05." Selection or unaccounted optional stopping
can invalidate this calibration.

### Pitfall 2: Non-Significant = No Effect
**Misconception:** p > .05 proves there's no effect.

**Reality:** Absence of evidence ≠ evidence of absence. Non-significant results may indicate:
- Insufficient statistical power
- True effect too small to detect
- High variability
- Small sample size

**Better approach:**
- Report confidence intervals
- Compare the interval with effects of practical importance; do not calculate power
  from the observed effect to explain this result
- Consider equivalence testing with scientifically justified, prespecified bounds

### Pitfall 3: Significant = Important
**Misconception:** Statistical significance means practical importance.

**Reality:** With large samples, effects too small to matter for the decision can become
"significant." Judge magnitude against a justified practical threshold.

**Better approach:**
- Report effect sizes
- Consider practical significance
- Use confidence intervals

### Pitfall 4: P = .049 vs. P = .051
**Misconception:** These are meaningfully different because one crosses the .05 threshold.

**Reality:** These represent nearly identical evidence. The .05 threshold is arbitrary.

**Better approach:**
- Interpret p-values continuously as model-compatibility summaries, not stand-alone evidence scores
- Report exact p-values
- Consider context and prior evidence

### Pitfall 5: One-Tailed Tests Without Justification
**Misconception:** One-tailed tests are free extra power.

**Reality:** A one-sided test addresses a directional hypothesis; the opposite direction
need not be impossible. Choosing the tail after seeing data invalidates the nominal error rate.

**When appropriate:** Prespecify a directional decision and error criterion (for example,
a justified non-inferiority margin). Still report estimates, uncertainty, and possible harm.

## Multiple Comparisons Problems

### Pitfall 6: Multiple Testing Without Correction
**Problem:** For 20 independent tests of true nulls at alpha .05, the probability of at
least one false rejection is `1 - 0.95**20 = 0.6415` (about 64%). Dependence changes this value.

**Examples:**
- Testing many outcomes
- Testing many subgroups
- Conducting multiple interim analyses
- Testing at multiple time points

**Solutions:**
- Bonferroni correction (divide α by number of tests)
- False Discovery Rate (FDR) control
- Prespecify primary outcome
- Treat exploratory analyses as hypothesis-generating

Define the hypothesis family and error target first. FWER limits the probability of any
false rejection; FDR limits the expected false-discovery proportion (zero when there are
no discoveries). Neither is the probability that a particular discovery is false. A named
primary outcome does not resolve multiplicity across doses, time points, interim looks,
subgroups, or data-selected analysis choices.

### Pitfall 7: Subgroup Analysis Fishing
**Problem:** Testing many subgroups until finding significance.

**Why problematic:**
- Inflates false positive rate
- Often reported without disclosure
- A significant result in women and a non-significant result in men does not establish
  a difference between groups; estimate and test the interaction directly

**Solutions:**
- Prespecify subgroups
- Use interaction tests, not separate tests
- Require replication
- Correct for multiple comparisons

### Pitfall 8: Outcome Switching
**Problem:** Analyzing many outcomes, reporting only significant ones.

**Detection signs:**
- Secondary outcomes emphasized
- Incomplete outcome reporting
- Discrepancy between registration and publication

**Solutions:**
- Preregister all outcomes
- Report all planned outcomes
- Distinguish primary from secondary

## Sample Size and Power Issues

### Pitfall 9: Underpowered Studies
**Problem:** Small samples have low probability of detecting true effects.

**Consequences:**
- High false negative rate
- Among selected significant findings, the false-discovery fraction depends on power,
  prior prevalence of real effects, bias, and multiplicity; low power alone does not
  increase a correctly calibrated test's Type I error above its alpha
- Overestimated effect sizes (when significant)

**Solutions:**
- Conduct a priori power analysis
- Justify power or precision targets for the decision; 80-90% are conventions, not guarantees
- Use a meaningful effect and plausible variance; assess uncertainty in small pilot estimates

### Pitfall 10: Post-Hoc Power Analysis
**Problem:** Calculating "observed power" using the observed effect and the same test is
circular and uninformative. This does not prohibit design sensitivity calculations at an
independently justified effect size.

**Why useless:**
- Non-significant results always have low "post-hoc power"
- It recapitulates the p-value without new information

**Better approach:**
- Calculate confidence intervals
- Plan replication with adequate sample
- Conduct prospective power analysis for future studies

### Pitfall 11: Small Sample Fallacy
**Problem:** Trusting results from very small samples.

**Issues:**
- High sampling variability
- Outliers have large influence
- Distributional approximations may be unreliable; small n alone is not an assumption violation
- Confidence intervals very wide

**Guidelines:**
- There is no universal n = 30 validity threshold; count independent units and inspect precision
- Check assumptions carefully
- Choose methods for the estimand and design; non-parametric methods also have assumptions
- Replicate findings

## Effect Size Misunderstandings

### Pitfall 12: Ignoring Effect Size
**Problem:** Focusing only on significance, not magnitude.

**Why problematic:**
- Significance ≠ importance
- Can't compare across studies
- Doesn't inform practical decisions

**Solutions:**
- Always report effect sizes
- Report effects in interpretable original units or absolute risks; add standardized
  measures (Cohen's d, r, η²) when they answer the comparison of interest
- Interpret using field conventions
- Consider minimum clinically important difference

### Pitfall 13: Misinterpreting Standardized Effect Sizes
**Problem:** Treating Cohen's d = 0.5 as "medium" without context.

**Reality:**
- Field-specific norms vary
- Some fields have larger typical effects
- Real-world importance depends on context

**Better approach:**
- Compare to effects in same domain
- Consider practical implications
- Look at raw effect sizes too

### Pitfall 14: Confusing Explained Variance with Importance
**Problem:** "Only explains 5% of variance" = unimportant.

**Reality:**
- A small explained-variance fraction can still matter for an important outcome
- Complex phenomena have many small contributors
- Predictive accuracy ≠ causal importance

**Consideration:** Context matters more than percentage alone.

## Correlation and Causation

### Pitfall 15: Correlation Implies Causation
**Problem:** Inferring causation from correlation.

**Alternative explanations:**
- Reverse causation (B causes A, not A causes B)
- Confounding (C causes both A and B)
- Coincidence
- Selection bias

**Causal appraisal:** Specify the intervention/exposure contrast, population, and outcome.
Assess temporality, exchangeability/confounding, positivity, consistency, selection, and
measurement assumptions. Observational causal inference is possible under defensible
assumptions; randomization does not repair missing outcomes or post-randomization selection.

### Pitfall 16: Ecological Fallacy
**Problem:** Inferring individual-level relationships from group-level data.

**Example:** Countries with more chocolate consumption have more Nobel laureates doesn't mean eating chocolate makes you win Nobels.

**Why problematic:** Group-level correlations may not hold at individual level.

### Pitfall 17: Simpson's Paradox
**Problem:** Trend appears in groups but reverses when combined (or vice versa).

**Example:** Treatment appears worse overall but better in every subgroup.

**Cause:** Different group weights can reverse marginal and conditional associations.
The stratifying variable is not automatically a confounder; it may be a mediator or collider.

**Solution:** Choose adjustment from the causal question and temporal structure, not
from whichever stratification gives the preferred answer.

## Regression and Modeling Pitfalls

### Pitfall 18: Overfitting
**Problem:** Model fits sample data well but doesn't generalize.

**Causes:**
- Too many predictors relative to sample size
- Fitting noise rather than signal
- No cross-validation

**Solutions:**
- Use cross-validation with all learned preprocessing and tuning inside training folds
- Penalized regression (LASSO, ridge)
- Independent test set
- Simpler models

### Pitfall 19: Extrapolation Beyond Data Range
**Problem:** Predicting outside the range of observed data.

**Why dangerous:**
- Relationships may not hold outside observed range
- Increased uncertainty not reflected in predictions

**Solution:** Label extrapolation, justify transport/model assumptions, and assess
sensitivity. In-range predictions can also fail under population or measurement shifts.

### Pitfall 20: Ignoring Model Assumptions
**Problem:** Using statistical tests without checking assumptions.

**Common violations:**
- Incorrect distributional assumptions for the relevant errors/conditional outcomes;
  not all parametric models require normally distributed raw data
- Heteroscedasticity (unequal variances)
- Non-independence
- Linearity
- Rank deficiency or unstable coefficient estimation; some predictor correlation is allowed

**Solutions:**
- Check assumptions with diagnostics
- Use robust methods
- Transform data
- Use appropriate non-parametric alternatives

### Pitfall 21: Treating Non-Significant Covariates as Eliminating Confounding
**Problem:** "We controlled for X and it wasn't significant, so it's not a confounder."

**Reality:** Non-significant covariates can still be important confounders. Significance ≠ confounding.

**Solution:** Prespecify an appropriate adjustment set from causal knowledge; do not
select confounders by p-values or automatically adjust for mediators/colliders.

### Pitfall 22: Collinearity Masking Effects
**Problem:** When predictors are highly correlated, true effects may appear non-significant.

**Manifestations:**
- Large standard errors
- Unstable coefficients
- Sign changes when adding/removing variables

**Detection:**
- Variance Inflation Factors (VIF)
- Correlation matrices

**Solutions:**
- Remove redundant predictors
- Combine correlated variables
- Use regularization methods

Regularization may stabilize prediction but does not make a non-identifiable effect
identified by the data. Check design rank, parameter symmetries, profiles/sensitivity,
and dependence on constraints or priors. Good fit and convergence are insufficient.

## Specific Test Misuses

### Pitfall 23: Uncontrolled Pairwise Comparisons
**Problem:** Treating many unadjusted pairwise tests as one confirmatory analysis.

**Correct approach:** Prespecify contrasts and an appropriate familywise or other error
strategy. An omnibus ANOVA is useful for its own question but is not a universal prerequisite
for planned contrasts, and a significant omnibus test does not authorize all unadjusted pairs.

### Pitfall 24: Pearson Correlation for Non-Linear Relationships
**Problem:** Using Pearson's r for curved relationships.

**Why misleading:** r measures linear relationships only.

**Solutions:**
- Check scatterplots first
- Use Spearman's ρ for monotonic relationships
- Consider polynomial or non-linear models

### Pitfall 25: Chi-Square with Small Expected Frequencies
**Problem:** Relying on an asymptotic chi-square approximation with sparse expected counts.
The often-used count-of-five rule is a heuristic, not a universal validity boundary.

**Solutions:**
- Fisher's exact test
- Combine categories only for a prespecified substantive reason, not to obtain significance
- Increase sample size

### Pitfall 26: Paired vs. Independent Tests
**Problem:** Using independent samples test for paired data (or vice versa).

**Why wrong:**
- Ignoring real dependence can misestimate uncertainty in either direction
- Inventing pairs changes the estimand and may discard data or distort uncertainty

**Solution:** Match test to design.

## Confidence Interval Misinterpretations

### Pitfall 27: 95% CI = 95% Probability True Value Inside
**Misconception:** "95% chance the true value is in this interval."

**Reality:** For a correctly calibrated frequentist 95% interval procedure under its
assumptions, 95% of intervals across repetitions cover the fixed parameter. An individual
interval does not assign a 95% posterior probability to that parameter.

**Better reporting:** Give the estimate, interval, confidence level, assumptions, and
whether the interval excludes effects important to the scientific decision.

### Pitfall 28: Overlapping CIs = No Difference
**Problem:** Assuming overlapping confidence intervals mean no significant difference.

**Reality:** Overlapping CIs are less stringent than difference tests. Two CIs can overlap while the difference between groups is significant.

**Guideline:** Estimate the contrast and its interval directly, accounting for covariance.
Neither overlap heuristic substitutes for that calculation.

### Pitfall 29: Ignoring CI Width
**Problem:** Focusing only on whether CI includes zero, not precision.

**Why important:** Wide CIs indicate high uncertainty. "Significant" effects with huge CIs are less convincing.

**Consider:** Both significance and precision.

## Bayesian vs. Frequentist Confusions

### Pitfall 30: Mixing Bayesian and Frequentist Interpretations
**Problem:** Making Bayesian statements from frequentist analyses.

**Examples:**
- "Probability hypothesis is true" (Bayesian) from p-value (frequentist)
- "Evidence for no meaningful effect" from a non-significant test alone; frequentist
  equivalence tests can address prespecified bounds, not prove an exact point null

**Solution:**
- Be clear about framework
- Use Bayesian methods for Bayesian questions
- For Bayes factors, specify competing models and priors and examine prior sensitivity

### Pitfall 31: Ignoring Prior Probability
**Problem:** Treating all hypotheses as equally likely initially.

**Reality:** Extraordinary claims need extraordinary evidence. Prior plausibility matters.

**Consider:**
- Plausibility given existing knowledge
- Mechanism plausibility
- Base rates

## Data Transformation Issues

### Pitfall 32: Dichotomizing Continuous Variables
**Problem:** Splitting continuous variables at arbitrary cutoffs.

**Consequences:**
- Loss of information and power
- Arbitrary distinctions
- Discarding individual differences

**Exceptions:** Clinically meaningful cutoffs with strong justification.

**Better:** Model the continuous relationship, including nonlinear terms when justified;
adding arbitrary categories still loses information.

### Pitfall 33: Trying Multiple Transformations
**Problem:** Testing many transformations until finding significance.

**Why problematic:** Inflates Type I error, is a form of p-hacking.

**Better approach:**
- Prespecify transformations
- Use theory-driven transformations
- Correct for multiple testing if exploring

## Missing Data Problems

### Pitfall 34: Listwise Deletion by Default
**Problem:** Automatically deleting all cases with any missing data.

**Consequences:**
- Reduced power
- Potential bias if data not missing completely at random (MCAR)

**Better approaches:**
- Multiple imputation
- Maximum likelihood methods
- Analyze missingness patterns

### Pitfall 35: Ignoring Missing Data Mechanisms
**Problem:** Not considering why data are missing.

**Types:**
- MCAR: missingness independent of observed and unobserved data; deletion can lose precision
- MAR: conditional on the observed variables used, missingness is independent of missing
  values; imputation/likelihood methods still require correctly specified, compatible models
- MNAR: residual dependence on missing values; examine plausible sensitivity scenarios

**Solution:** Record reasons, timing, and assumptions. Observed missingness patterns cannot
establish MAR versus MNAR. Pool imputation uncertainty; single mean imputation is not a fix.

## Publication and Reporting Issues

### Pitfall 36: Selective Reporting
**Problem:** Only reporting significant results or favorable analyses.

**Consequences:**
- Literature appears more consistent than reality
- Meta-analyses biased
- Wasted research effort

**Solutions:**
- Preregistration
- Report all analyses
- Use reporting guidelines (CONSORT, PRISMA, etc.)

### Pitfall 37: Rounding to p < .05
**Problem:** Reporting exact p-values selectively (e.g., p = .049 but p < .05 for .051).

**Why problematic:** Obscures values near threshold, enables p-hacking detection evasion.

**Better:** Always report exact p-values.

### Pitfall 38: No Data Sharing
**Problem:** Not making data available for verification or reanalysis.

**Consequences:**
- Can't verify results
- Some independent checks or individual-participant-data analyses may be impossible;
  published aggregate estimates can still support an appropriate meta-analysis
- Hinders scientific progress

**Best practice:** Share data unless privacy concerns prohibit.

## Cross-Validation and Generalization

### Pitfall 39: No Cross-Validation
**Problem:** Testing model on same data used to build it.

**Consequence:** Overly optimistic performance estimates.

**Solutions:**
- Split data (train/test)
- K-fold cross-validation
- Independent validation sample

### Pitfall 40: Data Leakage
**Problem:** Information from test set leaking into training.

**Examples:**
- Normalizing before splitting
- Feature selection on full dataset
- Including temporal information

**Consequence:** Inflated performance metrics.

**Prevention:** Fit learned preprocessing only on the training portion of each fold; tune
within that boundary and reserve an untouched evaluation set. Split by independent subject,
site, batch, or time as the deployment question requires; technical replicates must not leak.

## Meta-Analysis Pitfalls

### Pitfall 41: Apples and Oranges
**Problem:** Combining studies with different designs, populations, or measures.

**Balance:** Need homogeneity but also comprehensiveness.

**Solutions:**
- Clear inclusion criteria
- Subgroup analyses
- Meta-regression for moderators

### Pitfall 42: Ignoring Publication Bias
**Problem:** Published studies overrepresent significant results.

**Consequences:** Overestimated effects in meta-analyses.

**Assessment:** Compare protocols/registries and reported outcomes; seek eligible unpublished
results. Funnel asymmetry indicates small-study effects, not necessarily publication bias.
Asymmetry tests generally need at least ten studies with varying precision and a method
appropriate to the effect measure; a negative test cannot exclude missing evidence.

**Sensitivity analysis:** Trim-and-fill, selection models, PET-PEESE, and p-curve have
different assumptions and targets. Do not describe adjusted estimates as recovered truth
or treat fail-safe N as a reliability certificate.

### Pitfall 43: Pseudoreplication and Changing Denominators
Repeated measurements, cells from one donor, or wells from one culture are not automatically
independent biological replicates. Identify assignment and sampling units; use an appropriate
hierarchical/repeated-measures analysis or justified aggregation. Report independent-unit n
separately from measurement count. A mean of group percentages differs from the pooled
numerator/denominator when group sizes differ; state weighting, evaluable counts, and exclusions.

## General Best Practices

1. **Preregister studies** - Distinguish confirmatory from exploratory
2. **Report transparently** - All analyses, not just significant ones
3. **Check assumptions** - Don't blindly apply tests
4. **Use appropriate tests** - Match test to data and design
5. **Report effect sizes** - Not just p-values
6. **Consider practical significance** - Not just statistical
7. **Replicate findings** - One study is rarely definitive
8. **Share data and code** - Enable verification
9. **Use confidence intervals** - Show uncertainty
10. **Think causally carefully** - Most research is correlational

````
