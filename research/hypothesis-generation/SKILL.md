---
name: hypothesis-generation
description: Turns observations into falsifiable hypotheses and distinguishes rival explanations. Use
  for structured ideation, research planning, and testable follow-ups.
license: MIT
allowed-tools: file_read
metadata:
  display-name: Scientific Hypothesis Generation
  category: research
  updated: '2026-12-08'
  color: '#A21CAF'
  relations: decision-perspectives, evidence-appraisal, experimental-design, hypothesis-tree-refinement,
    scenario-analysis, statistical-analysis
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - research
    - statistics
    - analytics
    required_capabilities:
    - file:read
---

# Scientific Hypothesis Generation

## Inputs

Supply observations, source quality, practical constraints, and a decision each test could affect.

## Workflow

1. Use `file_read` for supplied evidence and distinguish observation, prior knowledge, and speculation. Propose independent candidate explanations before ranking them.
2. For each candidate specify a directional prediction, measurement, plausible rival, discriminating observation, and expected result that would lower confidence.
3. Rank tests by information gain, feasibility and risk. Define what evidence would change the next decision and keep disconfirming cases in scope.

## Output and checks

Return a hypothesis and prediction matrix with evidence, rivals, falsification conditions, and prioritized tests.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/hypothesis-generation.

- [Evidence ledger template](assets/evidence_ledger_template.csv)
- [Prediction rival matrix template](assets/prediction_rival_matrix_template.csv)
- [Brainstorming methods](references/brainstorming_methods.md)
- [Causal inference and claims](references/causal_inference_and_claims.md)
- [Idea evaluation](references/idea_evaluation.md)
