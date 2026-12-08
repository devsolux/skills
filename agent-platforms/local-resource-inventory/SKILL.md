---
name: local-resource-inventory
description: Measures CPU, memory, disk, and container limits for a local workload. Use before a resource-sensitive
  build, import, batch, or model run.
license: MIT
allowed-tools: file_read shell_exec
metadata:
  display-name: Get Available Resources
  category: agent-platforms
  updated: '2026-12-08'
  color: '#1D4ED8'
  relations: ''
  alp:
    version: 1.0.0
    author: Devsolux
    tags:
    - agent-platforms
    - devops
    - analytics
    required_capabilities:
    - code:execute
    - file:read
---

# Get Available Resources

## Inputs

Supply the workload, input size, working directory, and any budget or concurrency limit.

## Workflow

1. Use `shell_exec` to inspect available disk, architecture, process limits, and memory with built-in host commands for the current OS. Check the target volume and distinguish host totals from actual container quotas.
2. Estimate peak memory and scratch bytes from a small representative input when authorized. Include concurrent workers, intermediate files, and variation in input size.
3. Choose worker count and batch size under the tighter available limit. Identify what measurement would change the recommendation.

## Output and checks

Return measured resources, estimated peak, proposed limits, and observable stop or resize signals. Redact host identifiers and unrelated paths.

## Optional resources

The workflow above is self-contained. For additional detail or a template, use `file_read` with an absolute path under the installed skill directory. For Git-source imports, it is the ALP config directory followed by skills/github/local-resource-inventory.

- [Resource semantics](references/resource_semantics.md)
- [Snapshot schema](references/snapshot_schema.md)
- [Sources](references/sources.md)
