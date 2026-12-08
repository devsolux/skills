---
name: markdown-mermaid-writing
description: Writes or revises Markdown documentation and Mermaid diagrams for workflows, architecture,
  relationships and plans. Use when a diagram should stay editable.
license: MIT
allowed-tools: file_read file_write shell_exec
metadata:
  display-name: Markdown and Mermaid Writing
  category: science-communication
  updated: '2026-12-08'
  color: '#0F766E'
  relations: technical-writer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - science-communication
    - docs
    - architecture
    required_capabilities:
    - code:execute
    - file:read
    - file:write
    prerequisites:
    - Mermaid CLI
---

# Markdown and Mermaid Writing

## Inputs

Supply audience, target renderer, facts or schema, and expected diagram behavior.

## Workflow

1. Use `file_read` for source and existing docs. Choose the simplest diagram whose nodes, edges or states express the user's question.
2. Label interfaces and state changes consistently. Use plain text fallbacks for environments that cannot render and avoid vendor-specific syntax unless the target supports it.
3. Use `file_write` for requested drafts. When local rendering tools are available, use `shell_exec` to verify syntax and inspect labels and ordering.

## Output and checks

Deliver the Markdown source, rendered result when requested and feasible, and verification of meaningful transitions or relationships.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/markdown-mermaid-writing.

- [Example research report](assets/examples/example-research-report.md)
- [Current rendering](references/current-rendering.md)
- [Class](references/diagrams/class.md)
- [Er](references/diagrams/er.md)
- [Flowchart](references/diagrams/flowchart.md)
- [Gantt](references/diagrams/gantt.md)
- [Sequence](references/diagrams/sequence.md)
- [State](references/diagrams/state.md)
- [Timeline](references/diagrams/timeline.md)
- [Mermaid style guide](references/mermaid_style_guide.md)
