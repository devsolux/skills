---
name: research-arbor
description: "Applies Arbor Hypothesis Tree Refinement to research artifacts with repeatable evaluators, including model training, agent harnesses, data synthesis and benchmark optimization. Uses persistent hypotheses, isolated experiments, evidence propagation and held-out candidate comparison for multi-experiment research runs. Includes a standard-library state manager and guidance for the RUC-NLPIR Arbor CLI."
relations: "research-hypogenic, research-hypothesis-generation, research-scientific-critical-thinking"
metadata:
  category: "research"
  display-name: "Arbor — Autonomous Optimization via Hypothesis Tree Refinement"
  source-file: "research/research-arbor.md"
  updated: "2026-10-20"
  color: "#A21CAF"
  vibe: "Applies Arbor Hypothesis Tree Refinement to research artifacts with repeatable evaluators, including model training, agent harnesses, data synthesis and benchmark optimization."
---

# Arbor — Autonomous Optimization via Hypothesis Tree Refinement

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize research-arbor --output /tmp/research-arbor-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## Overview

This skill runs an **Autonomous Optimization (AO)** loop: starting from an existing artifact and a measurable objective, improve it through many rounds of experiment and evaluation — without step-by-step human supervision, while checking for overfitting to the development signal. It's the right tool when the bottleneck isn't writing one good change, but *organizing dozens of trials* so that lessons accumulate instead of evaporating.

It implements **Hypothesis Tree Refinement (HTR)** from *Arbor* (Jin et al., 2026). The key idea: keep the research state in a persistent **hypothesis tree** rather than in conversation history. Each node binds a hypothesis, the distilled insight it produced, and a pointer to the artifact version that realizes it. You play the long-lived **coordinator** that owns this tree and decides where to search; short-lived **executor** subagents test one hypothesis each in isolated git worktrees and report back. A **held-out merge gate** admits a change only when it improves on a *test* evaluator executors do not optimize against. This is what turns trial-and-error into cumulative, auditable research.

Use the `scripts/tree.py` state manager for all the bookkeeping (creating nodes, writing evidence, propagating insights, pruning, the merge gate, the Observe projection). It records scores and decisions; it does **not** run evaluators, create worktrees, verify Git refs, or merge Git branches. Only the coordinator writes shared state, serially; executors return evidence. The helper has no multi-writer locking. Its JSON schema is separate from upstream Arbor checkpoints.

## When to use this skill

Reach for Arbor when the task is **iterative improvement of a concrete artifact under an evaluator**:
- Model training: optimizer/architecture/recipe changes to lower loss or hit a target in fewer steps.
- Harness/agent engineering: raising pass rate or accuracy of an agent loop, search harness, or tool-use scaffold.
- Data synthesis: improving a generation/filtering pipeline judged by downstream model behavior.
- Benchmark optimization: MLE-bench / Kaggle-style "improve the submission" tasks.
- Prompt/system optimization where you can score outputs automatically.

The distinguishing signals: there's an **artifact you can modify**, an **objective**, a way to **score** candidates, and you expect to run **many experiments**. If the user only wants a single fix or a one-shot answer, this is overkill — just do the work directly. If they want open-ended ideation with no evaluator, use `hypothesis-generation` or `scientific-brainstorming` instead.

## The AO setup — pin this down first

Before any experiments, establish the task tuple `(M_0, O, E_dev, E_test)`. Record the resolved setup, using the user's existing instructions; clarify only missing decisions:

- **M_0 — initial material**: the artifact to improve (a repo, a script, a config, a prompt). Make sure it's under git and currently runs.
- **O — objective**: the natural-language goal and the metric *direction* (maximize accuracy? minimize loss/steps?).
- **E_dev — development evaluator**: a command you can run freely during search to score a candidate. Fast, repeatable.
- **E_test — held-out test evaluator**: a *separate* evaluation protocol (held-out examples or predeclared independent seeds) used only at the merge gate. It must not be used as a search oracle — that's the whole point.

Freeze the evaluator, dataset split, and metric before search, and record their
versions with each score. Repeated merge decisions on the same held-out set can
still adapt the search to that set; a fresh worktree prevents file contamination,
not statistical leakage. Keep a final untouched evaluation set for the final claim,
or disclose that the reported result was selected using repeated gate feedback.

If the user hasn't given you a clean dev/test split, **construct one and say so**. The dev/test separation is the mechanism that catches overfitting: a candidate that wins on dev but not on test isn't a success, it's a warning that you're exploiting the feedback signal. A larger run on the same examples is not an independent holdout. If no defensible holdout exists, label results as development-only.

Set `ARBOR_TREE` to the absolute path of this skill's `scripts/tree.py`, then work from the experiment project directory. The following commands illustrate one run; evaluator commands, scores and refs must be replaced with actual measured evidence. Initialize the run:

```bash
python "$ARBOR_TREE" init \
  --objective "Improve BrowseComp answer accuracy on the search harness" \
  --dev-eval "python eval.py --split dev --n 50" \
  --test-eval "python eval.py --split test --n 300" \
  --material "." --metric-direction max --branching 3 --max-depth 2 --budget 12
```

Evaluate `M_0` on the fixed gate protocol before search and record its commit and score:

```bash
python "$ARBOR_TREE" baseline --test-score 45.33 --branch-ref "baseline-commit"
```

The coordinator is responsible for freezing protocols and evaluating the baseline; these are procedural steps, not automated checks. The baseline command only records evidence supplied by the coordinator, once. `merge` refuses an unscored baseline and non-finite scores. Existing runs with no incumbent need this step; start a new run if the baseline/evaluator changes. Keep raw evaluator output, seeds, split IDs and evaluator version alongside `.arbor/`.

`--branching` is how many sibling hypotheses you propose per parent; `--max-depth 2` keeps directions at depth 1 and concrete interventions at depth 2 (the paper's default); `--budget` is the number of coordinator cycles. Start small (10–20 cycles). These helper settings are advisory: branching is recorded, depth overruns warn, and the cycle counter can exceed the budget. The coordinator must enforce the agreed stopping limits.

## The coordinator loop

You run repeated cycles of six steps. This is the heart of HTR; do not collapse it into ad-hoc editing. Run `python "$ARBOR_TREE" cycle` once per cycle to track the budget.

### 1. Observe
Begin every cycle by re-grounding in the tree, not in your memory of the conversation:

```bash
python "$ARBOR_TREE" observe
```

This prints the objective, global insights, the active frontier (selectable hypotheses), executed nodes with their evidence, pruned lessons (negative constraints), and the current best artifact. Treating the tree as the source of truth is what keeps you coherent over a long run, after context compression has thrown away the details.

### 2. Ideate
Pick a promising parent and propose a few child hypotheses under it. **Condition on the tree's evidence** — this is the difference between Arbor and random search:
- Validated insights are assumptions you can build on.
- Pruned nodes are dead ends to avoid.
- A "half-right" result is a *starting point for a sharper hypothesis*, not a reason to abandon the direction.

Each hypothesis should be a **falsifiable claim about how changing the artifact will move the metric**, not a vague intention. Depth-1 nodes are broad directions ("the search harness loses correct answers it already retrieved"); depth-2 nodes are concrete, executable interventions ("run K=5 independent rollouts and aggregate by evidence dossier instead of majority vote").

```bash
python "$ARBOR_TREE" add-node --parent n0 --hypothesis "Verification, not retrieval, is the bottleneck: candidates are found but discarded"
python "$ARBOR_TREE" add-node --parent n1 --hypothesis "Aggregate independent rollouts by evidence dossier to recover minority answers"
python "$ARBOR_TREE" add-node --parent n1 --hypothesis "Search-augment the judge to verify discarded candidates"
```

### 3. Select
Choose which pending leaves to run next. **Selection is not pure score-maximization** — pick a hypothesis because it has strong prior evidence, because it would resolve an ambiguity its siblings exposed, or because its failure would clarify an important assumption. Frontier control under delayed feedback rewards informative experiments, not just promising ones.

### 4. Dispatch
Run each selected hypothesis as an **executor subagent in an isolated worktree** (use the host's supported isolation facility, or create distinct worktrees with `git worktree add`). Isolation matters: parallel experiments must not clobber each other or the current best, and exploratory changes stay quarantined until they pass the merge gate.

Dispatch siblings **in parallel** (through the host's available subagent tools) when they're independent — comparative evidence within one direction is exactly what makes later pruning and abstraction possible.

Give each executor a tight, **hypothesis-bound** brief. See `references/executor-brief.md` for the full template. The contract that makes HTR work: **the executor may not change the hypothesis when the metric stalls.** It repairs its own code and reruns, but `h_n` is fixed — otherwise the returned score is no longer evidence about the assigned node and the tree's semantics break. The executor returns exactly four things:
- **dev_score** — a finite dev evaluator result (for selection), or null for an execution failure;
- **result** — a factual summary of what happened;
- **insight** — the distilled, reusable lesson (*why* the result supports, weakens, or bounds the hypothesis);
- **branch_ref** — the git branch/commit/worktree path holding the artifact.

Mark a node `running` before dispatch (`tree.py set-status --node n2 --status running`) so the Observe projection stays accurate.

### 5. Backpropagate
When an executor returns, write its report into the node, then **abstract the lesson upward**:

```bash
python "$ARBOR_TREE" set-evidence --node n2 --dev-score 70.0 \
  --result "K=5 dossier aggregation recovers answers in minority rollouts" \
  --insight "Correct answers often appear in a minority of rollouts; aggregation beats majority vote" \
  --branch-ref "wt/n2"

python "$ARBOR_TREE" propagate --node n2 \
  --insight "Candidate coverage, not verification, limits this direction" --to-root
```

This is the step that makes the tree more than a log. A leaf-level observation ("data-interface mismatch") should become a direction-level constraint and, if it generalizes, a global prior that shapes future ideation. **Insight propagation was critical in the reported ablation** — in the paper's MLE-Bench Lite ablation with Claude Opus 4.6, a tree *without* insight feedback scored even lower than a flat experiment queue with no tree at all (54.5% vs. 63.6% any-medal, against 81.8% for the full system). Hierarchy alone isn't enough: the semantic memory is what matters. So spend real thought on the abstraction; don't just copy the leaf insight upward verbatim.

### 6. Decide
Decide what to do with the new evidence: keep expanding a direction, prune a falsified subtree, or attempt to merge a candidate.

- **Prune** dead ends, recording *why* — the reason becomes a negative constraint:
  ```bash
  python "$ARBOR_TREE" prune --node n3 --reason "search-augmented judge overfits dev questions; no test transfer"
  ```
- **Merge gate** — promote a candidate to the new best **only if it improves on `E_test`**. Run the test evaluator on the exact candidate commit in a *fresh* worktree to prevent uncommitted development artifacts from affecting the result, then:
  ```bash
  python "$ARBOR_TREE" merge --node n2 --test-score 67.67 --branch-ref "wt/n2"
  ```
  A passing command changes bookkeeping only; it does not verify evaluator output or the supplied artifact ref. Preserve the verified candidate on a named branch, and perform any authorized Git promotion separately; re-evaluate the resulting commit if integrating it changes the artifact. The helper compares strict improvement, without a noise model or significance threshold, so agree on repetitions and the acceptance rule before search.

  If the gate rejects it, that's informative: a high-dev / low-test candidate is evidence the direction may be exploiting the dev signal rather than producing a transferable improvement. Record that lesson; don't quietly promote it anyway.

Repeat until the budget is spent, the frontier is exhausted, or progress has clearly stalled.

## Finishing the run

When you stop, produce a short report (see `references/report-template.md`) covering:
- the final best artifact, its test score, and its delta over `M_0`;
- the tree (`python "$ARBOR_TREE" status`) as the audit trail of what was tried;
- the main hypothesis shifts — how task understanding deepened across the run (early nodes test broad mechanisms; later nodes find their limits; ancestor insights compress these into the constraints behind the final design);
- merged vs. explored: many nodes improve dev, far fewer pass the test gate — report that gap honestly rather than overstating dev wins.

Always leave `M_best` as a real, runnable artifact on a named branch, and tell the user how to check it out.

## Principles that make this work (not rote rules)

These come from the paper's analysis; understanding *why* matters more than following them mechanically.

- **The tree is the memory; conversation is not.** Over a long horizon your context gets compressed. Re-Observe each cycle so decisions rest on durable evidence, not a lossy summary.
- **Structured search, not more sampling.** Arbor's gains come from how the budget is *organized* — maintaining competing hypotheses, comparing siblings, carrying lessons forward — not from spending more tokens. Don't fan out aimlessly; each experiment should be conditioned on what the tree already knows.
- **Dev guides, test admits.** Use dev feedback freely to steer exploration, but never let a dev win into the final artifact without test confirmation. The dev/test disagreement is itself a signal worth reading.
- **Executors are hypothesis-bound.** Local engineering flexibility (edit, debug, rerun) is fine; silently changing the hypothesis to chase a better number is not — it destroys the meaning of the evidence.
- **Failures are constraints, not noise.** A falsified hypothesis tells you what the solution must avoid. Pruned-with-a-reason is more valuable than pruned-and-forgotten.

## Verification scope

The bundled helper is tested with synthetic score/branch records; no paper benchmarks or paid autonomous runs were reproduced. The upstream package and CLI were reviewed against `arbor-agent 0.1.4` and source commit `7cdaf1fa6d779b3d5e340052357bf3fe55dfed93`. See the upstream reference for exact current command/configuration boundaries.

## Reference files

- `references/htr-methodology.md` — deeper explanation of HTR, the node structure, the six steps, and the paper's empirical lessons (ablations, transfer, cost). Read when you want the rationale behind a design choice.
- `references/executor-brief.md` — the template for the brief you hand each executor subagent.
- `references/report-template.md` — the final-report structure.
- `references/arbor-upstream.md` — how to install and run the standalone `arbor` CLI from RUC-NLPIR/Arbor instead of orchestrating it natively, and when to prefer each.


## Runtime notes

### Environment and dependencies

Requires Python 3.10+ for the bundled state manager and Git for experiment worktrees. The optional arbor-agent CLI needs a separate installation; autonomous model calls need provider credentials and network access.

### Declared tool interfaces

`Read Write Edit Bash Agent`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "arbor-agent 0.1.4"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/arbor-upstream.md`](#resource-8b7cc92786f4c8ac)
- [`references/executor-brief.md`](#resource-91294e70f992dd97)
- [`references/htr-methodology.md`](#resource-c4f7c032cef3d4f5)
- [`references/report-template.md`](#resource-a93b31a056841660)
- [`scripts/tree.py`](#resource-ba71d5918de41e0c)

<a id="resource-8b7cc92786f4c8ac"></a>

### `references/arbor-upstream.md`

<!-- embedded-resource: {"path":"references/arbor-upstream.md","encoding":"utf-8","bytes":5860,"sha256":"dd9d477f57b0d64d6d7f722af53c2083cb0b30f8032162400203135b0bd701c8"} -->
````markdown
# Running the upstream Arbor CLI

This skill's bundled `tree.py` is a standard-library bookkeeping helper driven
by the current host agent. The separate upstream runtime supplies its own
coordinator, executors, checkpoints, dashboard and Git/evaluation tools.
Their state files are **not interchangeable**.

Reviewed on 2026-09-30 against [arbor-agent 0.1.4](https://pypi.org/project/arbor-agent/0.1.4/)
and [upstream commit 7cdaf1fa](https://github.com/RUC-NLPIR/Arbor/tree/7cdaf1fa6d779b3d5e340052357bf3fe55dfed93).
The Python distribution is `arbor-agent`; `arbor` on PyPI is an unrelated
neuroscience simulator. Both use the import name `arbor`, so keep them in
separate environments.

## Install

Python 3.10+ and Git are required. The built-in alphaXiv search dependency
requires Python 3.12+, so use 3.12+ when that feature is needed. The native
runtime requires model access; the bundled helper requires no provider key.

```bash
uv tool install arbor-agent==0.1.4
arbor version
arbor doctor
```

The equivalent isolated verification command is
`uv run --isolated --no-project --with arbor-agent==0.1.4 arbor version`.
For source development, clone [RUC-NLPIR/Arbor](https://github.com/RUC-NLPIR/Arbor),
record the commit, and install it into a dedicated virtual environment.

`doctor` checks local installation, Git and credential/config presence. It does
not authenticate a key or probe model availability; even a missing-key warning
can accompany exit code 0. See its [implementation](https://github.com/RUC-NLPIR/Arbor/blob/7cdaf1fa6d779b3d5e340052357bf3fe55dfed93/src/cli/commands/doctor_cmd.py).

## Configure a native run

```bash
arbor setup
```

This writes `~/.arbor/config.yaml`. Current setup choices include `auto`,
`openai-responses`, `openai-chat` and `anthropic`; `auto` may probe an endpoint
and make a model request. Use the provider's configured environment credential
(such as `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`) or the setup flow, without
committing credentials. Compatibility with a proxy depends on its supported
protocol; a base URL alone does not establish Responses/tool support.

The upstream prose configuration guide still lists legacy names such as
`openai` and `litellm`. For this release, prefer the current
[setup implementation](https://github.com/RUC-NLPIR/Arbor/blob/7cdaf1fa6d779b3d5e340052357bf3fe55dfed93/src/cli/commands/setup_cmd.py)
and [example configuration](https://github.com/RUC-NLPIR/Arbor/blob/7cdaf1fa6d779b3d5e340052357bf3fe55dfed93/examples/research_config.example.yaml).
No provider endpoint was exercised during this skill review.

Prepare a clean Git project with a runnable evaluator and explicit development,
gate and final-assessment protocols. A small project `research_config.yaml`
can use the following shape (parsed locally with 0.1.4; the actual experiment
and evaluator are supplied through intake):

```yaml
max_cycles: 3
executor_max_turns: 10
ui:
  interaction_mode: review
```

`max_cycles` limits completed/skipped/failed experiments in the upstream CLI;
it is different from the bundled helper's coordinator-cycle counter.
`--max-turns` caps coordinator turns, while `executor_max_turns` controls an
executor. Do not interpret `merge_threshold: 5.0` as an enforced 5% held-out
gain: the current config describes it as an LLM guideline, and the paper's
Table 6 describes a development-gain threshold for invoking the gate.
Verify the actual candidate/baseline gate evidence before reporting admission.

```bash
arbor --cwd ./benchmark --config ./research_config.yaml --max-cycles 3
```

This starts intake and can launch a real, paid research run after the native
runtime's contract flow; it is **not** a dry run. Set evaluator, protected
files, metric direction, resource limits and Git destination in the contract.
The runtime keeps per-experiment worktrees and a per-run trunk. Promotion of
that trunk into the project's main branch is a separate Git operation.

## Commands and outputs

| Command | Contract |
|---|---|
| `arbor` / `arbor run` | Begin intake and a native research session |
| `arbor setup` | Configure model/provider access |
| `arbor doctor` | Local diagnostics; not an authenticated service test |
| `arbor version` | Print the installed distribution version |
| `arbor report <session> --cwd <project>` | Rebuild `REPORT.md` from a path or session name |
| `arbor replay --demo --html --out demo.html` | Export a bundled recorded run without calling a model |
| `arbor install` | Install upstream's separate `arbor-*` skill suite |
| `arbor mcp` | Run keyless deterministic tools; needs the `arbor-agent[mcp]` extra |
| `arbor web <session>` | Serve a read-only session monitor |

Default native outputs are under `<project>/.arbor/sessions/<run_name>/`:
`REPORT.md`, `events.jsonl`, checkpoint/tree data, and a redacted resolved
configuration at `.coordinator/config_snapshot.yaml`. See the
[output documentation](https://github.com/RUC-NLPIR/Arbor/blob/7cdaf1fa6d779b3d5e340052357bf3fe55dfed93/docs/outputs-and-resume.md).
A report can render from incomplete or empty session data; its existence is
not evidence that any experiment succeeded.

Upstream also offers a keyless host integration (`arbor install` plus optional
`arbor mcp`) that uses the host agent's model rather than making its own model
calls. Installing that suite changes the host's skill inventory; it is optional
and does not replace this collection's helper automatically.

## Verification boundaries

The isolated installed release passed command help/version checks, parsed the
configuration above, rendered a synthetic partial report, and exported the
bundled replay to HTML. Model setup, autonomous experiment dispatch, live
provider requests, MCP registration and runtime Git merges were source-reviewed
only, not executed. This skill does not claim reproduction of the paper.

````

<a id="resource-91294e70f992dd97"></a>

### `references/executor-brief.md`

<!-- embedded-resource: {"path":"references/executor-brief.md","encoding":"utf-8","bytes":3224,"sha256":"eb84693b720cf6755cdf588975b41f225c472ddbad0be4428e823be590c5dc4f"} -->
````markdown
# Executor brief template

Each executor is a short-lived subagent that tests **one** hypothesis in an
isolated git worktree and returns structured evidence. Use the host's supported
subagent/worktree facility, or create a distinct
worktree with `git worktree add`. Dispatch independent siblings in parallel
when resources permit. Only the coordinator writes the shared tree.

Fill in the bracketed parts. Keep the brief tight: the executor needs the
hypothesis, the context that lets it implement well, and a crisp contract for
what to return — nothing more.

---

```
You are an Arbor executor. Test ONE hypothesis in an isolated git worktree and
return structured evidence. Do not change the hypothesis — your job is to give
the coordinator clean evidence about THIS claim, even if it turns out false.

HYPOTHESIS (h_n):
  [the falsifiable claim, e.g. "Aggregating K=5 independent rollouts by an
   evidence dossier recovers correct answers that majority vote discards."]

CURRENT BEST ARTIFACT (M_best):
  [path or git ref of the current best, e.g. branch `arbor/best` — start from this]

RELEVANT INSIGHTS FROM THE TREE (assume these; build on them, don't re-litigate):
  [ancestor + sibling insights, e.g. "Verification is not the bottleneck;
   candidate coverage is. Search-augmented judging overfits dev questions."]

OBJECTIVE & METRIC:
  [O and direction, e.g. "Maximize BrowseComp answer accuracy."]

DEVELOPMENT EVALUATOR (E_dev) — run this to score your candidate:
  [exact command, e.g. `python eval.py --split dev --n 50`]

WHAT TO DO:
  1. Create/confirm an isolated worktree from M_best so you don't touch other
     experiments or the current best.
  2. Implement the MINIMAL change that realizes the hypothesis. You may edit,
     debug, and rerun freely to get a working implementation — but keep the
     change bound to this hypothesis. If the metric stalls, fix YOUR code; do
     not pivot to a different idea.
  3. Run E_dev and record the score. Use the predeclared repetitions if it is
     noisy. Preserve the exact command,
     evaluator/data versions, seeds and raw output; report execution failure
     without inventing a numeric score.
  4. Commit the artifact on a clearly named branch.

RETURN EXACTLY THIS (your final message IS the data the coordinator reads):
  - dev_score: <finite number from E_dev, or null for execution failure>
  - result:    <1-3 sentences of factual outcome — what the change did>
  - insight:   <the reusable lesson: WHY this result supports / weakens /
               bounds the hypothesis. This is the most valuable output —
               make it a constraint future experiments can use, not a restatement
               of the score.>
  - branch_ref: <git branch/commit/worktree path holding the artifact>

Do NOT run the held-out test evaluator — that is the coordinator's merge gate.
```

---

After the executor returns, the coordinator records it with:

```bash
python "$ARBOR_TREE" set-evidence --node <id> \
  --dev-score <n> --result "..." --insight "..." --branch-ref "<ref>"
```

Omit `--dev-score` when evaluation failed; preserve the failure and log path in
`--result`. Then abstract the lesson upward with `tree.py propagate`.

````

<a id="resource-c4f7c032cef3d4f5"></a>

### `references/htr-methodology.md`

<!-- embedded-resource: {"path":"references/htr-methodology.md","encoding":"utf-8","bytes":11061,"sha256":"9cc02ce21b7ae3ef3ae49fd1f3542a608c0700e1b2dcaa01ea6ed443f10d3f92"} -->
````markdown
# Hypothesis Tree Refinement (HTR) — methodology and evidence

Background reference for the `arbor` skill. Source: *Toward Generalist
Autonomous Research via Hypothesis-Tree Refinement* (Jin et al., 2026,
[arXiv:2606.11926](https://arxiv.org/abs/2606.11926);
[code](https://github.com/RUC-NLPIR/Arbor)). Reviewed against v1, the current
paper version on 2026-09-30. Read this when you want
the reasoning behind a design choice in the main loop.

## The problem: Autonomous Optimization (AO)

AO is the operational core of autonomous research. An agent starts from an
initial artifact and a research objective, then improves the artifact through
experimental feedback **without step-level human supervision**. Formally a task
is a tuple `P = (M_0, O, E_dev, E_test)`:

- `M_0` — mutable initial material (usually a codebase + its data).
- `O` — objective: what "better" means, as a metric direction over the
  artifact's output.
- `E_dev` — development evaluator the agent may use freely during search.
- `E_test` — held-out test evaluator. Same objective, different evidence.

The goal is to return `M* = argmax over candidates of S_test(M')`, subject to
the constraint that hypotheses and implementation decisions are made **without
using `E_test` as an exploration oracle**. A candidate that exploits dev-split
idiosyncrasies may raise `S_dev` but is not a successful AO solution unless the
gain also transfers to `S_test`.

Why this is hard: feedback is delayed, experiments are expensive, and failed
attempts contain information that should guide later search. If an agent treats
each trial as an independent local attempt, it loses the structure of the
research process — what was tried, what evidence came back, how each result
reshapes the space of future hypotheses.

## The three design requirements

HTR is built to satisfy three requirements that ordinary agentic tool use does
not:

1. **Branching with coherence.** Multiple competing hypotheses can be plausible
   at once, so exploration must branch — but unrestricted branching degenerates
   into an unstructured log. The frontier must keep competing directions
   organized, comparable, and actionable.
2. **Global strategy with local execution.** Strategic decisions depend on
   evidence across the whole run; implementing one hypothesis is short-horizon
   code editing. Separate the two so low-level traces don't obscure the global
   state, and outcomes stay attributable to the hypotheses that produced them.
3. **Exploration with held-out admission.** Dev feedback guides search;
   artifact-level progress is admitted only when it transfers beyond that
   feedback. The system must distinguish exploratory dev improvement from
   verified test improvement.

## The hypothesis tree as research state

A rooted tree `T = (V, E)`. Each node is a research unit `n = <h_n, iota_n, mu_n>`:

- **Hypothesis `h_n`** — a verifiable/falsifiable claim about how changing the
  material improves the objective. Granularity tracks depth: nodes near the root
  are broad directions; deeper nodes are concrete interventions an executor can
  implement and evaluate. This organizes exploration as progressive refinement
  rather than a flat sequence of independent trials.
- **Insight `iota_n`** — the reusable interpretation of evidence. For an
  executed leaf: what was tried, what happened, and *why* the result supports,
  weakens, or constrains the hypothesis. For an internal node: an abstraction
  over its children's insights — the current understanding of that direction.
  It is **not** an execution transcript; it is compact semantic memory for later
  ideation and selection.
- **Metadata `mu_n`** — connects the semantic hypothesis to executable evidence:
  node status, dev score, factual result, implementation reference (git branch
  or commit), optional background. The material itself is **not** duplicated in
  the tree — only references to external artifact states produced in isolated
  worktrees. This keeps the state compact while every hypothesis stays grounded
  in a verifiable implementation.

Internal nodes hold abstract directions and accumulated lessons; leaves hold
candidate interventions to dispatch. After a leaf executes, its score, result,
artifact ref, and insight are written back, and the insight is propagated upward
along the path to the root. Through this abstraction, local outcomes become
direction-level lessons and eventually a compact global understanding.

The tree therefore plays three roles at once: a **search frontier** (which
directions are active/validated/pruned), a **long-term memory** (reusable
evidence from successes *and* failures), and an **auditable record** (each
artifact change linked to the hypothesis and evidence that motivated it).

## The coordinator–executor split

- A persistent **coordinator** owns the shared tree and decides where to expand,
  which evidence to trust, what to prune, and when to merge. It sees the whole
  frontier but does not perform every low-level implementation step.
- Short-lived **executors** are invoked to test one hypothesis each. An executor
  gets `h_n`, relevant ancestor insights, and the current best artifact; it
  creates an isolated git worktree, implements the minimal change `h_n` requires,
  evaluates on `E_dev`, repairs its own broken/inactive code, and returns
  structured evidence.

The boundary is the point: exploratory code changes stay isolated until they
pass the merge gate, and the tree records only decision-relevant evidence
(scores, factual outcomes, artifact refs, distilled insights) rather than a raw
log of tool calls. This is how transient execution traces become persistent
research state.

### Executors are hypothesis-bound (and why)

An executor's local loop may involve many edits and reruns, but it stays bound
to the assigned hypothesis: `h_n` is fixed. If an executor were allowed to
change the hypothesis when the metric stalls, the returned score would no longer
be evidence about the assigned node, and ancestor insights built from it would
become impossible to interpret. Keeping executors hypothesis-bound preserves the
semantic meaning of every tree update while still allowing local engineering
flexibility.

## The six-step cycle (Algorithm 1, HTR)

Each coordinator cycle is a controlled mutation of the tree through a narrow
interface:

1. **Observe** — re-ground in a structured projection of the tree (frontier,
   root/global insights, ancestor insights, current best). Makes the tree the
   authoritative state after context compression, instead of relying on lossy
   conversation history.
2. **Ideate** — under a chosen parent, propose `k` child hypotheses, each a
   refinement/alternative/correction. Ideation is conditioned on tree evidence:
   validated insights are assumptions to build on, pruned nodes are negative
   constraints, recent reports suggest what's feasible or under-tested.
3. **Select** — choose pending nodes to execute. Balance expected utility
   against the evidence already accumulated around ancestors and siblings. A
   node may be selected because it has strong prior evidence, because its
   siblings exposed an unresolved ambiguity, or because its failure would
   clarify an important assumption. Selection is frontier control under partial,
   delayed feedback — not raw score maximization.
4. **Dispatch** — selected hypotheses go to independent executors in fresh
   worktrees. Parallel sibling execution yields comparative evidence within one
   direction, which feeds later pruning and abstraction.
5. **Backpropagate** — write each executor's evidence into its leaf, then update
   insights along the path to the root. The propagated signal is not just a
   scalar: it includes causal attributions, applicability conditions, and
   reusable lessons. A leaf-level data-interface mismatch can become a
   direction-level constraint and then a global prior.
6. **Decide** — continue expanding a direction, prune a falsified subtree, or
   attempt a merge. Promotion is guarded by the **held-out merge gate**: the
   candidate is evaluated on `E_test` in a fresh worktree and merged into
   `M_best` only if it improves under `O`. This separates exploratory success on
   `E_dev` from verified artifact-level progress.

## Empirical lessons (use these to prioritize effort)

From the paper's experiments across six AO tasks (model training, harness
engineering, data synthesis) plus MLE-Bench Lite:

- **Insight feedback is the dominant component.** Ablating insight propagation
  while *keeping* the tree caused a larger drop than removing the tree entirely
  (on MLE-Bench Lite with Claude Opus 4.6: full 81.82% any-medal vs. 54.54% w/o insight feedback vs.
  63.64% w/o tree). Hierarchy alone is not enough — a tree without propagated
  lessons organizes experiments syntactically but provides no semantic memory.
  **Invest your judgment in the abstraction at Backpropagate**, not just in
  generating more hypotheses.
- **Structured search, not a bigger budget.** Arbor used a comparable token
  budget to single-trajectory baselines (~20–43M tokens) yet got larger held-out
  gains. The win is in how the budget is *organized*: maintaining competing
  hypotheses, isolated execution, comparison, and an updated frontier.
- **The dev/test split exposes overfitting.** Across tasks, many nodes improved
  dev but only a subset passed the test gate. On Terminal-Bench, the highest-dev
  candidate was *not* the best on test. Always report the merged-vs-explored gap
  honestly; a high-dev/low-test result is evidence of feedback exploitation.
- **Refinement deepens task understanding.** Early nodes test whether a broad
  mechanism holds; later nodes localize where it stops working; ancestor
  insights compress these into the constraints the final design must satisfy.
  Successful proposals are usually *evidence-conditioned* responses to earlier
  failures, not fresh guesses.
- **Lessons transfer.** A harness optimized only on one task's dev feedback
  improved unrelated held-out tasks, indicating HTR discovers generally useful
  design changes rather than fitting the source benchmark — in the reported experiment. This does not establish that the gate is
  sufficient for generalization on arbitrary tasks.
- **What HTR does *not* fix.** Arbor is strongest at a sequence of concrete
  refinements once a runnable solution exists. It is weaker when progress
  requires a genuinely new high-level formulation only weakly connected to the
  current tree — that still leans on good human task design (the choice of
  `M_0`, evaluator, metric, and interface).

## Interpretation boundary

Repeated gate scores are selection feedback. Worktree isolation prevents file
contamination but does not make an adaptively queried holdout independent.
Reserve a separate final assessment, or disclose repeated-gate selection.
The bundled helper implements bookkeeping, not upstream runtime enforcement;
its strict score comparison is not a significance test.

````

<a id="resource-a93b31a056841660"></a>

### `references/report-template.md`

<!-- embedded-resource: {"path":"references/report-template.md","encoding":"utf-8","bytes":1816,"sha256":"9075875e03c82dba2c6a7357476c8f096312e896975c09755f1259fddd2c711a"} -->
````markdown
# Final report template

Produce this when the run ends (budget spent, frontier exhausted, or progress
stalled). The point is an honest, auditable account — not a victory lap. Keep it
concise and grounded in the tree.

```markdown
# Arbor run report: [objective]

## Result
- **Best artifact**: [git branch/ref of M_best, e.g. `arbor/best`]
- **Gate score**: [score of M_best] vs. initial [score of M_0] → delta [Δ]
- **Final untouched evaluation**: [score/protocol, or explicitly not performed]
- **Evidence**: [commit, evaluator/data versions, seeds, repetitions, raw logs]
- **How to check it out**: `git checkout [ref]`
- One-line summary of the change that won.

## What was tried (audit trail)
[Paste `python "$ARBOR_TREE" status` — the tree shows every direction,
which were pruned, which merged, with dev/test scores.]

## How understanding evolved
2-4 bullets tracing the main hypothesis shifts: which early nodes tested broad
mechanisms, what they confirmed or ruled out, and how that reshaped later
hypotheses. The story should explain *why* the final design looks the way it
does — i.e. the constraints the run discovered.

## Dev vs. test (overfitting check)
- Nodes that improved **dev**: [count]
- Nodes that passed the **test merge gate**: [count]
- Comment on the gap: were there high-dev / low-test candidates? What did
  rejecting them tell you? How many gate queries were made, and was the
  same holdout reused for selection? An honest gap here is more trustworthy than a clean
  "everything worked".

## Open directions
What you'd explore with more budget, and any direction that seemed to need a
new high-level formulation rather than further refinement (HTR's known weak
spot — flag it for the human).
```

Always leave `M_best` as a real, runnable artifact on a named git branch.

````

<a id="resource-ba71d5918de41e0c"></a>

### `scripts/tree.py`

<!-- embedded-resource: {"path":"scripts/tree.py","encoding":"utf-8","bytes":24457,"sha256":"100045de01ba20c5fa60785701444a000f57499b6dbe2715cabef6d76d6b8c1d"} -->
````python
#!/usr/bin/env python3
"""
tree.py -- persistent hypothesis-tree state manager for Arbor-style
Hypothesis Tree Refinement (HTR).

The hypothesis tree is the durable research state for an Autonomous
Optimization (AO) run. This script owns the *mechanical* parts of that state
-- creating nodes, writing back evidence, propagating insights up the tree,
pruning falsified branches, recording the held-out merge gate, and rendering
an "Observe" projection -- so the coordinator (you, the model) can spend its
judgment on what the evidence *means* rather than on bookkeeping.

Division of labor:
  - This script keeps the state consistent and auditable. It never decides
    which hypothesis to try or whether one is good.
  - The coordinator reads the projection (`observe`), forms hypotheses,
    interprets executor reports, and calls the mutating commands to record
    those decisions.

State lives in `.arbor/` under the run directory (default: current dir):
  .arbor/tree.json   -- the hypothesis tree (nodes, edges, evidence, insights)
  .arbor/run.json    -- run-level config: objective, evaluators, budget, M_best

Node fields mirror the paper's research unit  n = <h, iota, mu>:
  hypothesis  (h)    -- the falsifiable claim this node tests
  insight     (iota) -- distilled, reusable lesson (filled after execution)
  metadata    (mu)   -- status, dev_score, test_score, result, branch_ref, depth

Run `python tree.py --help` or `python tree.py <command> --help`.
"""

import argparse
import json
import math
import sys
import time
from pathlib import Path

# ----------------------------------------------------------------------------
# Storage helpers
# ----------------------------------------------------------------------------

VALID_STATUS = {"pending", "running", "executed", "merged", "pruned", "root"}


def _finite_score(value):
    """Reject failed-evaluation sentinels instead of persisting invalid scores."""
    score = float(value)
    if not math.isfinite(score):
        raise argparse.ArgumentTypeError("score must be finite (not NaN or infinity)")
    return score


def _dir(run_dir):
    return Path(run_dir) / ".arbor"


def _tree_path(run_dir):
    return _dir(run_dir) / "tree.json"


def _run_path(run_dir):
    return _dir(run_dir) / "run.json"


def _load(path, what):
    if not path.exists():
        sys.exit(
            f"error: no {what} found at {path}. Run `tree.py init` first "
            f"(from the run directory, or pass --run-dir)."
        )
    with open(path) as f:
        return json.load(f)


def _save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)
    tmp.replace(path)


def _load_tree(run_dir):
    return _load(_tree_path(run_dir), "hypothesis tree")


def _load_run(run_dir):
    return _load(_run_path(run_dir), "run config")


def _next_id(tree):
    n = tree.get("_counter", 0) + 1
    tree["_counter"] = n
    return f"n{n}"


def _id_sort_key(node_id):
    """Order generated ids numerically, then any manually assigned ids by name."""
    if isinstance(node_id, str) and node_id.startswith("n") and node_id[1:].isdecimal():
        return (0, int(node_id[1:]), node_id)
    return (1, 0, str(node_id))


def _node(tree, node_id):
    node = tree["nodes"].get(node_id)
    if node is None:
        sys.exit(f"error: no node with id '{node_id}'. Run `tree.py status` to list nodes.")
    return node


def _children(tree, node_id):
    return [nid for nid, n in tree["nodes"].items() if n.get("parent") == node_id]


def _ancestors(tree, node_id):
    """Path from node up to (and including) root, nearest first."""
    path = []
    cur = tree["nodes"][node_id].get("parent")
    while cur is not None:
        path.append(cur)
        cur = tree["nodes"][cur].get("parent")
    return path


def _depth(tree, node_id):
    return len(_ancestors(tree, node_id))


def _stamp(node):
    node["updated_at"] = int(time.time())


# ----------------------------------------------------------------------------
# Commands
# ----------------------------------------------------------------------------


def cmd_init(args):
    d = _dir(args.run_dir)
    if _tree_path(args.run_dir).exists() and not args.force:
        sys.exit(
            f"error: a tree already exists at {_tree_path(args.run_dir)}. "
            f"Use --force to overwrite (this erases the current run)."
        )
    root = {
        "id": "n0",
        "parent": None,
        "depth": 0,
        "status": "root",
        "hypothesis": args.objective,
        "insight": "",  # global insights accumulate here via backpropagation
        "metadata": {"dev_score": None, "test_score": None, "result": "", "branch_ref": None},
        "created_at": int(time.time()),
        "updated_at": int(time.time()),
    }
    tree = {"_counter": 0, "root": "n0", "nodes": {"n0": root}}
    run = {
        "objective": args.objective,
        "metric_direction": args.metric_direction,
        "dev_eval": args.dev_eval,
        "test_eval": args.test_eval,
        "material": args.material,
        "branching": args.branching,
        "max_depth": args.max_depth,
        "budget_cycles": args.budget,
        "cycles_used": 0,
        "best_node": None,           # node id of current M_best
        "best_test_score": None,     # held-out score of M_best
        "best_branch_ref": None,     # git ref / path of M_best artifact
        "created_at": int(time.time()),
    }
    _save(_tree_path(args.run_dir), tree)
    _save(_run_path(args.run_dir), run)
    print(f"Initialized Arbor run in {d}")
    print(f"  objective       : {args.objective}")
    print(f"  metric direction: {args.metric_direction} (higher-is-better after orienting)")
    print(f"  dev evaluator   : {args.dev_eval}")
    print(f"  test evaluator  : {args.test_eval}")
    print(f"  budget          : {args.budget} cycles, branching {args.branching}, max depth {args.max_depth}")
    print("\nNext: `tree.py observe` to read the state, then add direction nodes under n0.")


def cmd_add_node(args):
    tree = _load_tree(args.run_dir)
    parent = _node(tree, args.parent)
    run = _load_run(args.run_dir)
    nid = _next_id(tree)
    depth = _depth(tree, args.parent) + 1
    if depth > run["max_depth"]:
        print(
            f"warning: node depth {depth} exceeds max_depth {run['max_depth']}. "
            f"Deep nodes should be concrete, executable interventions.",
            file=sys.stderr,
        )
    node = {
        "id": nid,
        "parent": args.parent,
        "depth": depth,
        "status": "pending",
        "hypothesis": args.hypothesis,
        "insight": "",
        "metadata": {"dev_score": None, "test_score": None, "result": "", "branch_ref": None},
        "created_at": int(time.time()),
        "updated_at": int(time.time()),
    }
    tree["nodes"][nid] = node
    _save(_tree_path(args.run_dir), tree)
    kind = "direction" if depth == 1 else "intervention"
    print(f"Added {kind} node {nid} (depth {depth}) under {args.parent}: {args.hypothesis}")


def cmd_baseline(args):
    """Record the evaluated initial artifact once, before any merge decisions."""
    tree = _load_tree(args.run_dir)
    run = _load_run(args.run_dir)
    if run["best_test_score"] is not None or run["best_node"] is not None:
        sys.exit("error: a baseline or best artifact is already recorded; start a new run to change the baseline.")
    root = _node(tree, tree["root"])
    root["metadata"]["test_score"] = args.test_score
    root["metadata"]["branch_ref"] = args.branch_ref
    run["best_node"] = tree["root"]
    run["best_test_score"] = args.test_score
    run["best_branch_ref"] = args.branch_ref
    _stamp(root)
    _save(_tree_path(args.run_dir), tree)
    _save(_run_path(args.run_dir), run)
    print(f"Recorded baseline {tree['root']}: test={args.test_score}, ref={args.branch_ref}")


def cmd_set_status(args):
    tree = _load_tree(args.run_dir)
    node = _node(tree, args.node)
    if args.status not in VALID_STATUS:
        sys.exit(f"error: status must be one of {sorted(VALID_STATUS)}")
    node["status"] = args.status
    _stamp(node)
    _save(_tree_path(args.run_dir), tree)
    print(f"{args.node} -> status={args.status}")


def cmd_set_evidence(args):
    """Write an executor's report back into its node (the Backpropagate step,
    leaf part). Insight propagation upward is a separate, deliberate call."""
    tree = _load_tree(args.run_dir)
    node = _node(tree, args.node)
    if args.status is not None and args.status not in VALID_STATUS:
        sys.exit(f"error: status must be one of {sorted(VALID_STATUS)}")
    meta = node["metadata"]
    if args.dev_score is not None:
        meta["dev_score"] = args.dev_score
    if args.result is not None:
        meta["result"] = args.result
    if args.branch_ref is not None:
        meta["branch_ref"] = args.branch_ref
    if args.insight is not None:
        node["insight"] = args.insight
    node["status"] = args.status or "executed"
    _stamp(node)
    _save(_tree_path(args.run_dir), tree)
    print(f"Wrote evidence to {args.node}: dev_score={meta['dev_score']} status={node['status']}")
    if node["insight"]:
        print(f"  insight: {node['insight']}")
    anc = _ancestors(tree, args.node)
    if anc:
        print(
            "\nReminder: abstract this leaf insight upward. Decide what direction-level "
            f"lesson it implies for ancestors {anc} and record it with "
            f"`tree.py propagate --node {args.node} --insight \"...\"` (and update n0 "
            "global insights if it generalizes)."
        )


def cmd_propagate(args):
    """Backpropagate a distilled, direction-level lesson up the ancestor path.

    The coordinator decides the abstracted wording; this appends it to the
    chosen ancestor(s) so later ideation is conditioned on it. By default it
    updates the immediate parent; --to-root also updates global insights."""
    tree = _load_tree(args.run_dir)
    _node(tree, args.node)  # validate
    targets = _ancestors(tree, args.node)
    if not targets:
        sys.exit("error: node has no ancestors (is it the root?).")
    if not args.to_root:
        targets = targets[:1]  # immediate parent only
    for tid in targets:
        anc = tree["nodes"][tid]
        existing = anc.get("insight", "")
        line = f"[from {args.node}] {args.insight}"
        anc["insight"] = (existing + "\n" + line).strip() if existing else line
        _stamp(anc)
    _save(_tree_path(args.run_dir), tree)
    print(f"Propagated insight from {args.node} to ancestors {targets}")


def cmd_prune(args):
    """Mark a node (and its subtree) pruned. Pruned hypotheses become negative
    constraints -- record *why* so future ideation avoids the dead end."""
    tree = _load_tree(args.run_dir)
    _node(tree, args.node)
    stack = [args.node]
    pruned = []
    while stack:
        cur = stack.pop()
        node = tree["nodes"][cur]
        if node["status"] in ("merged", "root"):
            continue
        node["status"] = "pruned"
        if cur == args.node and args.reason:
            node["metadata"]["prune_reason"] = args.reason
        _stamp(node)
        pruned.append(cur)
        stack.extend(_children(tree, cur))
    _save(_tree_path(args.run_dir), tree)
    print(f"Pruned {pruned}" + (f" -- reason: {args.reason}" if args.reason else ""))


def cmd_merge(args):
    """Record a held-out merge gate decision. Only call this AFTER evaluating
    the candidate on the TEST evaluator in a fresh worktree. Admitting a
    candidate that only improved dev defeats the purpose of the split."""
    tree = _load_tree(args.run_dir)
    run = _load_run(args.run_dir)
    node = _node(tree, args.node)

    direction = run["metric_direction"]
    prev = run["best_test_score"]
    if prev is None:
        sys.exit("error: evaluate the initial artifact and run `tree.py baseline` before merging candidates.")
    if not math.isfinite(prev):
        sys.exit("error: stored best score is not finite; restore a valid scored run before merging.")
    if args.node == tree["root"]:
        sys.exit("error: merge a candidate node; the root stores the initial baseline.")

    improves = args.test_score > prev if direction == "max" else args.test_score < prev
    node["metadata"]["test_score"] = args.test_score
    if args.branch_ref is not None:
        node["metadata"]["branch_ref"] = args.branch_ref
    if improves:
        node["status"] = "merged"
        run["best_node"] = args.node
        run["best_test_score"] = args.test_score
        run["best_branch_ref"] = args.branch_ref or node["metadata"].get("branch_ref")
        _stamp(node)
        _save(_tree_path(args.run_dir), tree)
        _save(_run_path(args.run_dir), run)
        print(
            f"MERGE GATE PASSED: {args.node} test={args.test_score} "
            f"beats previous best={prev}. M_best is now {args.node} "
            f"(ref: {run['best_branch_ref']})."
        )
    else:
        _stamp(node)
        _save(_tree_path(args.run_dir), tree)
        print(
            f"MERGE GATE REJECTED: {args.node} test={args.test_score} does not beat "
            f"best={prev} (direction={direction}). This is informative, not a failure: "
            "a high-dev / low-test gap means the candidate may be exploiting the dev "
            "signal. Record that lesson and keep M_best unchanged."
        )


def cmd_cycle(args):
    """Increment the cycle counter (call once per Observe->Decide pass)."""
    run = _load_run(args.run_dir)
    run["cycles_used"] += 1
    _save(_run_path(args.run_dir), run)
    left = run["budget_cycles"] - run["cycles_used"]
    print(f"Cycle {run['cycles_used']}/{run['budget_cycles']} ({left} remaining).")
    if left <= 0:
        print("Budget exhausted -- finish the run: do a final merge-gate check and report.")


# ----------------------------------------------------------------------------
# Read-only projections
# ----------------------------------------------------------------------------


def _fmt_score(node, run):
    s = node["metadata"].get("dev_score")
    t = node["metadata"].get("test_score")
    bits = []
    if s is not None:
        bits.append(f"dev={s}")
    if t is not None:
        bits.append(f"test={t}")
    return (" [" + " ".join(bits) + "]") if bits else ""


def cmd_observe(args):
    """The Observe step: a compact projection the coordinator re-grounds on at
    the start of each cycle, so decisions come from the tree rather than from a
    lossy conversation history."""
    tree = _load_tree(args.run_dir)
    run = _load_run(args.run_dir)
    nodes = tree["nodes"]
    root = nodes[tree["root"]]

    print("=" * 72)
    print("OBSERVE -- current research state")
    print("=" * 72)
    print(f"Objective       : {run['objective']}")
    print(f"Metric direction: {run['metric_direction']}")
    print(f"Dev evaluator   : {run['dev_eval']}")
    print(f"Test evaluator  : {run['test_eval']}")
    print(
        f"Budget          : cycle {run['cycles_used']}/{run['budget_cycles']}, "
        f"branching {run['branching']}, max depth {run['max_depth']}"
    )
    print(
        f"Current best    : "
        + (
            f"{run['best_node']} (test={run['best_test_score']}, ref={run['best_branch_ref']})"
            if run["best_node"]
            else "none yet -- M_best is the initial material"
        )
    )

    print("\n-- Global insights (root) --")
    print(root["insight"].strip() if root["insight"].strip() else "  (none yet)")

    # Active frontier = pending/running leaves
    frontier = [
        n
        for n in nodes.values()
        if n["status"] in ("pending", "running") and not _children(tree, n["id"])
    ]
    print("\n-- Active frontier (selectable hypotheses) --")
    if not frontier:
        print("  (empty -- ideate new children under a promising node)")
    for n in sorted(frontier, key=lambda x: _id_sort_key(x["id"])):
        anc = _ancestors(tree, n["id"])
        anc_ins = " | ".join(
            nodes[a]["insight"].replace("\n", " ")[:80] for a in anc if nodes[a]["insight"].strip()
        )
        print(f"  {n['id']} (depth {n['depth']}, {n['status']}): {n['hypothesis']}")
        if anc_ins:
            print(f"      ancestor insights: {anc_ins}")

    # Validated / executed leaves with evidence
    executed = [n for n in nodes.values() if n["status"] in ("executed", "merged")]
    print("\n-- Executed / merged nodes (evidence) --")
    if not executed:
        print("  (none yet)")
    for n in sorted(executed, key=lambda x: _id_sort_key(x["id"])):
        print(f"  {n['id']} [{n['status']}]{_fmt_score(n, run)}: {n['hypothesis']}")
        if n["insight"].strip():
            print(f"      insight: {n['insight'].splitlines()[0][:120]}")

    # Pruned lessons (negative constraints)
    pruned = [n for n in nodes.values() if n["status"] == "pruned"]
    print("\n-- Pruned lessons (negative constraints -- avoid these) --")
    if not pruned:
        print("  (none yet)")
    for n in sorted(pruned, key=lambda x: _id_sort_key(x["id"])):
        reason = n["metadata"].get("prune_reason", "")
        print(f"  {n['id']}: {n['hypothesis']}" + (f" -- {reason}" if reason else ""))

    print("\n" + "=" * 72)
    print(
        "Next: Ideate children under a promising node, Select one or more frontier\n"
        "leaves, Dispatch each to an executor subagent in an isolated worktree."
    )


def cmd_status(args):
    """ASCII tree render -- useful for reports and quick scans."""
    tree = _load_tree(args.run_dir)
    run = _load_run(args.run_dir)
    nodes = tree["nodes"]

    symbol = {
        "root": "*",
        "pending": "o",
        "running": "~",
        "executed": "=",
        "merged": "V",
        "pruned": "x",
    }

    def render(nid, prefix=""):
        n = nodes[nid]
        sym = symbol.get(n["status"], "?")
        best = " <== M_best" if nid == run["best_node"] else ""
        print(f"{prefix}[{sym}] {nid} {n['hypothesis'][:70]}{_fmt_score(n, run)}{best}")
        kids = sorted(_children(tree, nid), key=_id_sort_key)
        for i, c in enumerate(kids):
            render(c, prefix + "    ")

    print(f"Run: {run['objective']}")
    print(f"Cycle {run['cycles_used']}/{run['budget_cycles']}  |  legend: * root  o pending  ~ running  = executed  V merged  x pruned\n")
    render(tree["root"])


def cmd_validate(args):
    """Check invariants -- catch a corrupted or inconsistent tree early."""
    tree = _load_tree(args.run_dir)
    run = _load_run(args.run_dir)
    nodes = tree["nodes"]
    problems = []
    if tree["root"] not in nodes:
        problems.append("root id not present in nodes")
    for nid, n in nodes.items():
        p = n.get("parent")
        if p is not None and p not in nodes:
            problems.append(f"{nid}: parent {p} missing")
        if n["status"] not in VALID_STATUS:
            problems.append(f"{nid}: invalid status {n['status']}")
    if run["best_node"] and run["best_node"] not in nodes:
        problems.append(f"best_node {run['best_node']} missing")
    merged = [nid for nid, n in nodes.items() if n["status"] == "merged"]
    if run["best_node"] and run["best_node"] not in merged and run["best_node"] != tree["root"]:
        problems.append(f"best_node {run['best_node']} is not marked merged")
    if problems:
        print("INVALID:")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)
    print(f"OK -- {len(nodes)} nodes, root={tree['root']}, best={run['best_node']}")


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------


def build_parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run-dir", default=".", help="Run directory holding .arbor/ (default: current dir)")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("init", help="Initialize a new AO run / hypothesis tree")
    s.add_argument("--objective", required=True, help="Natural-language research objective (root hypothesis)")
    s.add_argument("--dev-eval", required=True, help="Command/description of the development evaluator")
    s.add_argument("--test-eval", required=True, help="Command/description of the held-out test evaluator")
    s.add_argument("--material", default="", help="Path/ref to the initial artifact M_0")
    s.add_argument("--metric-direction", choices=["max", "min"], default="max", help="Is higher or lower the better score?")
    s.add_argument("--branching", type=int, default=3, help="Max children proposed per parent (k)")
    s.add_argument("--max-depth", type=int, default=2, help="Max tree depth (directions at 1, interventions at 2+)")
    s.add_argument("--budget", type=int, default=20, help="Coordinator cycle budget B")
    s.add_argument("--force", action="store_true", help="Overwrite an existing run")
    s.set_defaults(func=cmd_init)

    s = sub.add_parser("baseline", help="Record the initial artifact's held-out score before candidate merges")
    s.add_argument("--test-score", type=_finite_score, required=True)
    s.add_argument("--branch-ref", required=True, help="Immutable git commit or named branch of M_0")
    s.set_defaults(func=cmd_baseline)

    s = sub.add_parser("observe", help="Print the research-state projection (start of each cycle)")
    s.set_defaults(func=cmd_observe)

    s = sub.add_parser("add-node", help="Add a pending child hypothesis under a parent (Ideate)")
    s.add_argument("--parent", required=True, help="Parent node id (n0 for a new research direction)")
    s.add_argument("--hypothesis", required=True, help="Falsifiable claim this node tests")
    s.set_defaults(func=cmd_add_node)

    s = sub.add_parser("set-status", help="Set a node's status manually")
    s.add_argument("--node", required=True)
    s.add_argument("--status", required=True, help=f"One of {sorted(VALID_STATUS)}")
    s.set_defaults(func=cmd_set_status)

    s = sub.add_parser("set-evidence", help="Write an executor report into its node (Backpropagate, leaf)")
    s.add_argument("--node", required=True)
    s.add_argument("--dev-score", type=_finite_score, default=None, help="Dev evaluator score returned by the executor")
    s.add_argument("--result", default=None, help="Factual result summary")
    s.add_argument("--insight", default=None, help="Distilled, reusable lesson from this experiment")
    s.add_argument("--branch-ref", default=None, help="Git branch/commit/worktree path of the artifact")
    s.add_argument("--status", default=None, help=f"Override status (default: executed), one of {sorted(VALID_STATUS)}")
    s.set_defaults(func=cmd_set_evidence)

    s = sub.add_parser("propagate", help="Abstract a leaf insight up to ancestors (Backpropagate, upward)")
    s.add_argument("--node", required=True, help="The leaf the lesson came from")
    s.add_argument("--insight", required=True, help="Direction-level abstraction of the lesson")
    s.add_argument("--to-root", action="store_true", help="Also record as a global insight on the root")
    s.set_defaults(func=cmd_propagate)

    s = sub.add_parser("prune", help="Prune a falsified node and its subtree (Decide)")
    s.add_argument("--node", required=True)
    s.add_argument("--reason", default="", help="Why this direction is a dead end (becomes a negative constraint)")
    s.set_defaults(func=cmd_prune)

    s = sub.add_parser("merge", help="Record a held-out merge gate decision (Decide)")
    s.add_argument("--node", required=True)
    s.add_argument("--test-score", type=_finite_score, required=True, help="Score on the TEST evaluator in a fresh worktree")
    s.add_argument("--branch-ref", default=None, help="Artifact ref to promote if it passes")
    s.set_defaults(func=cmd_merge)

    s = sub.add_parser("cycle", help="Increment the coordinator cycle counter")
    s.set_defaults(func=cmd_cycle)

    s = sub.add_parser("status", help="Render the tree as ASCII (for reports)")
    s.set_defaults(func=cmd_status)

    s = sub.add_parser("validate", help="Check tree invariants")
    s.set_defaults(func=cmd_validate)

    return p


def main():
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

````
