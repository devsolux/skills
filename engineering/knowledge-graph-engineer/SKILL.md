---
name: knowledge-graph-engineer
description: Models knowledge as entities and relations with provenance and duplicate handling. Use when
  structuring records, querying links, or reconciling identity.
license: MIT
allowed-tools: file_read kg_add_entity kg_add_relation kg_neighbors kg_query
metadata:
  display-name: Knowledge Graph Engineer
  category: engineering
  updated: '2026-12-08'
  color: '#7C3AED'
  relations: agentic-identity-trust, identity-access-engineer, rag-pipeline-engineer, search-relevance-engineer
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - engineering
    - ai
    - knowledge
    required_capabilities:
    - file:read
    - memory:read
    - memory:write
---

# Knowledge Graph Engineer

## Inputs

Supply source records, entity types, expected queries, access rules, and permission to persist if relevant.

## Workflow

1. Use `file_read` to map source identifiers and use `kg_query` or `kg_neighbors` to inspect relevant current entries.
2. Define stable IDs, relation direction, cardinality, evidence, and candidate match criteria. Review conflicting identities and preserve source records.
3. When asked to persist, use `kg_add_entity` and `kg_add_relation` for approved updates and query again for unintended duplicates and edge direction.

## Output and checks

Return the entity model, reconciliations, example queries, and verified changes or proposed changes.
