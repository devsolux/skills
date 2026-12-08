---
name: mcp-builder
description: Builds and reviews MCP servers for ALP integrations. Use for tool schemas, resources, transports,
  and protocol compatibility verification.
license: MIT
allowed-tools: apply_patch call_tool file_read find_tools shell_exec
metadata:
  display-name: MCP Builder
  category: specialized
  updated: '2026-12-08'
  color: '#4F46E5'
  relations: backend-architect, developer-tooling-engineer, skill-authoring
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - specialized
    - ai
    - engineering
    required_capabilities:
    - code:execute
    - file:read
    - file:write
    - tool:invoke
---

# MCP Builder

## Inputs

Supply participant systems, intended operations, transport, permission boundaries, and expected MCP client behavior.

## Workflow

1. Use `file_read` to inspect the existing server and configuration. Define schemas and explicit read or write boundaries, error behavior, timeouts and secret handling.
2. Use `apply_patch` for requested implementation. Use `shell_exec` to run local fixture tests for discovery, validated arguments, cancellation and authorization.
3. When an MCP server is connected, use `find_tools` and `call_tool` for an authorized smoke test. Use a local test client or fixture if no connector is available.

## Output and checks

Return server or design, tool contract and transport checks, and integration evidence from the intended client where possible.
