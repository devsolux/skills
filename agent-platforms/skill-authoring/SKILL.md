---
name: skill-authoring
description: Drafts or creates a native ALP skill from a repeatable workflow. Use for explicit skill authoring
  requests and requests to turn a known sequence into a reusable procedure.
license: MIT
allowed-tools: file_write skill_manage
metadata:
  display-name: ALP Skill Authoring
  category: agent-platforms
  updated: '2026-12-08'
  color: '#1D4ED8'
  relations: developer-tooling-engineer, mcp-builder
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - agent-platforms
    - ai
    - automation
    required_capabilities:
    - file:write
    - tool:invoke
---

# ALP Skill Authoring

## Inputs

Supply the trigger, example tasks, expected output, persistence request, and representative inputs.

## Workflow

1. Use `skill_manage` to list existing agent-authored pipelines. Check supplied catalogs for an overlapping instructional skill before making a new one.
2. Separate workflows with predictable tool inputs and outputs from those that require agent judgment. For a pipeline, write ordered real tool IDs and check that later arguments refer only to available inputs or prior outputs.
3. Use `skill_manage` to create a pipeline only when asked to save it. For instructions, draft the package with `file_write` only when the user requests files, and use the registered tool names and supported frontmatter.
4. Validate trigger specificity, one normal example, one failure case, and the permissions needed by the actual operations. Inspect saved pipeline fields with `skill_manage` if created.

## Output and checks

Return the proposed name, description, workflow, and observed validation. State where a saved skill is located or provide the unsaved draft.
