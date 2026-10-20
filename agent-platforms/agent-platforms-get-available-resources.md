---
name: agent-platforms-get-available-resources
description: "Detects host inventory and effective CPU, memory, disk, scheduler, container, and accelerator limits when a user asks for resource-aware planning or before a clearly resource-sensitive local workload. Produces a redacted JSON snapshot and conservative planning helpers without stress tests or assuming visible host hardware is usable."
relations: "agent-platforms-modal, bioinformatics-dnanexus-integration, bioinformatics-latchbio-integration, bioinformatics-nextflow, data-science-optimize-for-gpu, machine-learning-pytorch-lightning"
metadata:
  category: "agent-platforms"
  display-name: "Get Available Resources"
  source-file: "agent-platforms/agent-platforms-get-available-resources.md"
  updated: "2026-10-20"
  color: "#1D4ED8"
  vibe: "Detects host inventory and effective CPU, memory, disk, scheduler, container, and accelerator limits when a user asks for resource-aware planning or before a clearly resource-sensitive local workload."
---

# Get Available Resources

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize agent-platforms-get-available-resources --output /tmp/agent-platforms-get-available-resources-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Build a conservative picture of resources available to the **current process**.
Keep host inventory, process affinity, cgroup/container limits, scheduler
allocation, and accelerator runtime usability separate.

## Safety contract

Follow these rules:

- Run detection when the user requests it or a specific workload needs resource
  planning. Do not persist a fingerprint for every scientific task.
- Use stdout by default. Persist only when the user chooses an explicit generic
  local filename.
- Do not run stress tests, benchmarks, large allocations, write probes, device
  resets, driver installation, or clock/power changes.
- Do not dump the environment. Read only the named Slurm and accelerator
  variables implemented by the detector.
- Do not report hostnames, absolute paths, cgroup paths, job IDs, device UUIDs,
  PCI addresses, or raw visibility-variable values.
- Treat a missing observation as unknown. Never convert unknown to unlimited.
- Never infer that a visible host CPU, memory pool, or GPU is usable inside a
  scheduler allocation or container.

The bundled detector uses only fixed executable/argument tuples, no shell,
short timeouts, bounded stdout/stderr, and partial-failure warnings.

## Quick start

Run from this skill directory.

### Ephemeral stdout snapshot

```bash
python scripts/detect_resources.py
```

The command emits only JSON to stdout. Redirect it only when ordinary shell
permissions are acceptable.

### Explicit private file

```bash
python scripts/detect_resources.py --output resource-snapshot.json
```

Explicit output is restricted to one `.json` filename in the current
directory, uses mode 0600 on POSIX, rejects symlinks and path traversal, and
refuses overwrite unless `--force` is supplied. Forced output also rejects
hard links and non-regular files. Windows privacy additionally depends on the
directory ACL.

### Optional psutil enhancement

The standard-library detector works without installation. For broader
cross-platform physical-core, affinity, available-memory, swap, and disk
coverage:

```bash
uv run --no-project --with "psutil==7.2.2" python scripts/detect_resources.py
```

The import is lazy. Failure to import psutil becomes a warning, not a fatal
error.

### Skip management-tool probes

```bash
python scripts/detect_resources.py --skip-accelerators
```

Use this when accelerator discovery latency is undesirable. The detector still
summarizes the presence and state of allowlisted visibility variables without
returning their values.

## Required interpretation

### CPU

Read these as different facts:

- `cpu.host.logical`: system-visible scheduling units.
- `cpu.host.physical`: physical topology, or null; never inferred from logical
  count.
- `cpu.process.affinity_logical`: current affinity-set size when supported.
- `cpu.cgroup_v2.cpuset_logical`: effective cgroup cpuset size.
- `cpu.cgroup_v2.quota_cores`: finite `cpu.max` capacity, possibly fractional.
- `scheduler.allocation.cpu_per_process`: bounded Slurm per-task
  interpretation when scope is clear.
- `cpu.effective.capacity_cores`: minimum positive observed constraint.
- `cpu.effective.worker_ceiling`: conservative floor for CPU process workers.

A quota of 1.5 is CPU-time capacity, not 1.5 physical cores. Affinity and
cpusets constrain placement; quota constrains bandwidth.

### Memory

Keep these separate:

- host total/available memory;
- current cgroup usage, hard `memory.max`, and remaining hierarchical capacity;
- `memory.high`, which is a pressure/throttle boundary rather than a hard cap;
- scheduler memory allocation and its scope; and
- conservative effective hard limit and available estimate.

On Apple silicon, `memory.model` is `unified_cpu_gpu`. Do not add integrated GPU
memory to RAM or describe it as separate VRAM.

### Accelerators

Each device is a backend **candidate**:

- NVIDIA GPU → CUDA candidate;
- AMD GPU → ROCm candidate;
- Apple integrated GPU → Metal candidate.

Management-query visibility does not establish:

1. scheduler/container permission;
2. device-node access;
3. driver/runtime compatibility;
4. framework package compatibility; or
5. operator/data-type support.

Therefore `runtime_usable_devices` remains null and each device says
`runtime_compatibility: not_tested`. Visibility/allocation counts constrain
the observed management records, not the number of framework devices. MIG and AMD partition enumeration can differ.
AMD `reported_total_bytes` is a device-reported memory pool; its relationship
to host RAM is not established, so it is never added to the RAM budget.

### Disk

`capacity_bytes`, filesystem `free_bytes`, user-available blocks, and a
non-writing permission check are distinct. Filesystem or project quotas can
still be stricter. The absolute working path is always redacted.

The disk snapshot covers the working filesystem only, matching
[psutil's path-specific semantics](https://psutil.readthedocs.io/stable/index.html#psutil.disk_usage).
If scratch, caches, and final outputs use different filesystems, inspect each
from its target directory and label the reports by role. Budget temporary and
final copies that coexist; free space on the input filesystem does not establish
space on the output filesystem.

### Scheduler and container

Slurm variables describe allocation scope, but enforcement depends on site
configuration such as task affinity or cgroups. Prefer affinity and cgroup
observations as enforcement evidence.

Container markers identify context; cgroup controls identify limits. A
container with no finite cgroup value can still see host inventory, and a
non-root cgroup is not automatically labeled a container.

See [`references/resource_semantics.md`](#resource-093a17f0f259dfc8) for
the detailed platform rules.

## Plan a workload

The planner consumes a validated snapshot and performs no work:

```bash
python scripts/plan_workload.py resource-snapshot.json \
  --workload cpu \
  --tasks 100 \
  --memory-per-worker-mib 2048
```

Optional controls:

- `--workers N`: explicit upper bound.
- `--reserve-memory-mib N`: memory kept outside the worker budget.
- `--workload cpu|mixed|io`: selects a bounded worker heuristic.
- `--accelerator none|any|cuda|rocm|metal`: requests a candidate backend
  decision without claiming usability.
- `--output plan.json`: explicit private local output; stdout is default.

A known memory budget that cannot fit one worker returns zero workers and
`recommendation.status: insufficient_memory`; do not launch that plan. Unknown
CPU or available memory produces `review_required`. Positive counts are
provisional estimates, not reservations.

For CPU or mixed work, use `suggested_workers` and
`threads_per_worker` together. Process workers multiplied by BLAS/OpenMP native
threads can oversubscribe an allocation.

The I/O plan permits bounded oversubscription (maximum 32) but labels it a
heuristic. Benchmark only the real representative workload and stay within
scheduler/container limits.

## Validate or diff snapshots

Validate:

```bash
python scripts/snapshot_tools.py validate resource-snapshot.json
```

Diff resource state while ignoring `observed_at`:

```bash
python scripts/snapshot_tools.py diff before.json after.json
```

Use `--include-volatile` to include the timestamp. Inputs must be regular,
non-symlink JSON files no larger than 1 MiB. Diffs are bounded.

The schema and null/zero meanings are documented in
[`references/snapshot_schema.md`](#resource-48592fdee7d56fd1).

## Optional accelerator diagnostic plan

Generate a plan without executing any diagnostic:

```bash
python scripts/accelerator_diagnostics.py resource-snapshot.json \
  --backend auto
```

The result contains fixed, read-only management query argument lists and
separate gates for visibility, permission, and runtime compatibility. Run a
framework's official availability check only in the exact environment that
will execute the workload. Do not install or mutate drivers automatically.

## Partial failures and provenance

One failed probe must not erase successful observations. Inspect:

- `completeness`;
- sorted `warnings` with stable codes;
- sorted `provenance` source/status records; and
- null fields.

Subprocess stderr and raw exception text are not copied into the snapshot
because they can contain identifiers or paths.

## Platform notes

- **Linux:** reads only bounded `/proc` and cgroup v2 files. Ancestor CPU and
  memory limits visible through the cgroup2 mount are considered. Hidden
  ancestors and cgroup v1 limits are not measured; unreadable v2 membership is
  reported as unknown rather than substituted with the mount root.
- **macOS:** uses fixed `sysctl` keys and a bounded
  `system_profiler SPDisplaysDataType -json` query. Apple silicon memory is
  unified.
- **Windows:** optional psutil improves physical-core, affinity, available
  memory, and swap observations. Processor-group scope can make host and
  process counts differ.
- **Slurm:** reads an allowlist of allocation variables. It never emits job,
  node, submit-host, GPU-ID, or path values.
- **NVIDIA/AMD:** management CLIs are optional. Absence is normal; timeout,
  truncation, parse failure, and runtime uncertainty remain explicit.

## Bundled files

- `scripts/detect_resources.py` — redacted snapshot collector.
- `scripts/plan_workload.py` — deterministic worker/memory planner.
- `scripts/snapshot_tools.py` — schema validator and bounded structural diff.
- `scripts/accelerator_diagnostics.py` — non-executing read-only diagnostic
  plan.
- `tests/get-available-resources/` in the repository root — network-free
  Linux, macOS, Windows, cgroup, Slurm, and accelerator cases.
- `references/resource_semantics.md` — interpretation and platform details.
- `references/snapshot_schema.md` — schema 1.1 contract.
- `references/sources.md` — dated official-source ledger.

Official documentation and source were refreshed on **2026-10-01**; consult
[`references/sources.md`](#resource-d7a433b4d70f9913) before changing semantics or
dependency pins.


## Runtime notes

### Environment and dependencies

Python 3.11+ on Linux, macOS, or Windows; standard library by default, optional psutil 7.2.2; accelerator management CLIs are optional read-only probes.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/resource_semantics.md`](#resource-093a17f0f259dfc8)
- [`references/snapshot_schema.md`](#resource-48592fdee7d56fd1)
- [`references/sources.md`](#resource-d7a433b4d70f9913)
- [`scripts/_common.py`](#resource-a02d6b3415f71a0e)
- [`scripts/accelerator_diagnostics.py`](#resource-fec57d437d2bcbe0)
- [`scripts/detect_resources.py`](#resource-8e82b12f299881d3)
- [`scripts/plan_workload.py`](#resource-7999581bd6d187e6)
- [`scripts/snapshot_tools.py`](#resource-15ce2821d5d32857)

<a id="resource-093a17f0f259dfc8"></a>

### `references/resource_semantics.md`

<!-- embedded-resource: {"path":"references/resource_semantics.md","encoding":"utf-8","bytes":11198,"sha256":"cb31d9340e5c7da72aac1728448de61e90ff9c6022735ab90976457f6d4dbd7c"} -->
````markdown
# Resource Semantics

Research and behavior cut-off: **2026-10-01**. See
[`sources.md`](sources.md) for the official documentation used.

## Core rule: inventory is not entitlement

Never treat a host-wide count as a promise that the current process can use it.
Interpret usable resources as the intersection of independently observed
constraints:

1. host inventory;
2. process affinity or processor-group scope;
3. cgroup/container constraints;
4. scheduler allocation;
5. accelerator visibility and device permissions; and
6. application runtime compatibility.

Missing evidence means **unknown**, not unlimited. Scheduler variables can
describe an allocation without proving that affinity or cgroup enforcement is
enabled. Conversely, a cgroup or affinity mask can be stricter than the
scheduler request.

## CPU

### Physical and logical CPUs

- A logical CPU is an operating-system scheduling unit. Simultaneous
  multithreading can expose multiple logical CPUs on one physical core.
- A physical-core count describes topology, not the number of independent
  workers the process may start.
- `psutil.cpu_count(logical=True)`, macOS `hw.logicalcpu`, and POSIX
  `SC_NPROCESSORS_ONLN` provide host/system inventory. They can exceed the
  CPUs usable by the process. `os.cpu_count()` is a fallback: Python 3.13+
  `-X cpu_count` or `PYTHON_CPU_COUNT` overrides both Python CPU-count APIs.
  The detector prefers independent inventory and keeps Python process count
  as a separate planning input.
- `os.process_cpu_count()` (Python 3.13+) is process-aware. On supported
  platforms, affinity APIs provide a more explicit process constraint.
- On Windows systems with multiple processor groups, a system-wide logical
  count and one process/thread group's usable count can differ. Windows 11
  and Server 2022 default affinity spans groups; do not assume every modern
  Windows process is capped at 64 logical CPUs.

The detector reports host logical and physical counts separately. It never
derives physical cores from a logical count.

### Affinity, cpusets, and quotas

- Process affinity limits the logical CPUs on which a process may execute.
- Linux `cpuset.cpus.effective` reports CPUs actually granted after parent
  constraints. The requested `cpuset.cpus` can differ.
- `/proc/self/status` exposes `Cpus_allowed_list`, but the detector prefers
  affinity APIs and cgroup effective cpusets.
- cgroup v2 `cpu.max` is `$MAX $PERIOD`. `max` means no local bandwidth limit.
  A finite ratio is CPU-time capacity, possibly fractional; it is not a core
  topology count.
- Parent cgroups also constrain children, so the detector takes the most
  restrictive finite visible ancestor quota. Membership is resolved through
  `/proc/self/mountinfo` cgroup2 root/mountpoint fields. A namespace or delegated
  mount may hide stronger ancestors. Missing files are not evidence of
  unlimited capacity; cgroup v1 is outside the collector's implemented scope.

For a `cpu.max` ratio of 1.5, the snapshot reports
`capacity_cores: 1.5` and a conservative CPU-bound worker ceiling of 1. A
workload may choose more threads for latency hiding, but it should expect
throttling and must not describe those threads as 1.5 physical cores.

### Python worker pools

- Current Python `multiprocessing.Pool` and `ProcessPoolExecutor` defaults use
  `os.process_cpu_count()` when available.
- Python 3.14 no longer uses `fork` as the default start method on any platform.
  Code that depends on a particular start method must request it deliberately.
- Process workers do not make each worker's native-library threads disappear.
  BLAS/OpenMP threads multiplied by process workers commonly oversubscribe an
  allocation.
- Windows `ProcessPoolExecutor` has a documented maximum of 61 workers.

Use the workload planner's worker and threads-per-worker values as conservative
ceilings, then benchmark a real representative workload. Do not run a synthetic
stress test merely to discover capacity.

## Memory

### Host and effective memory

- `psutil.virtual_memory().total` and `.available` describe system-visible
  memory, not necessarily the process limit.
- Linux `/proc/meminfo` `MemAvailable` is the standard-library fallback for a
  host-availability estimate.
- cgroup v2 `memory.current` is current cgroup usage.
- `memory.high` is a throttle/reclaim pressure boundary. Exceeding it does not
  itself invoke the cgroup OOM killer, and the value can be breached.
- `memory.max` is the hard cgroup limit. If usage cannot be reduced at that
  boundary, the cgroup OOM killer can run.
- Parent memory limits are hierarchical. Shared ancestor usage can reduce what
  remains for a child, so effective remaining memory is the minimum finite
  `limit - current` observed through the ancestor chain.
- Slurm memory variables describe requested/allocated memory, but strict
  enforcement depends on site configuration.

The detector keeps host total/available values, cgroup values, scheduler values,
and the conservative effective values distinct. A point-in-time "available"
value can change immediately and is not a reservation.

### macOS unified memory

On Apple silicon, CPU and integrated GPU share unified memory. Do not add a
fictional GPU VRAM amount to system RAM. The snapshot marks the memory model as
`unified_cpu_gpu` and leaves dedicated GPU memory null. Metal framework support
and model/operator support still require application-specific checks.

## Accelerators

Accelerator usability has separate layers:

1. **Hardware or management visibility** — a management query returns a device.
2. **Allocation visibility** — scheduler and named visibility variables permit
   a device or a subset.
3. **Device permission** — the process/container can open the required device
   interfaces.
4. **Driver/runtime compatibility** — driver, CUDA/ROCm/Metal runtime, and
   framework versions are compatible.
5. **Workload compatibility** — the requested operation and data type are
   implemented on that backend.

`nvidia-smi` success confirms NVIDIA management visibility only. It does not
prove that CUDA libraries exist or are compatible. NVIDIA documents driver and
runtime compatibility as a separate requirement.

AMD SMI or ROCm SMI success likewise does not prove HIP/ROCm runtime usability.
New deployments should prefer `amd-smi`; `rocm-smi` is retained as a read-only
fallback. The fixed AMD query selects `--asic --vram`, avoiding unrelated
static fields. Current JSON nests VRAM size as `{value, unit}`; legacy ROCm SMI
uses a flat byte field. AMD SMI labels binary MiB values `MB`, confirmed in its
source conversion. The detector exposes this as `reported_total_bytes` and
leaves dedicated memory null because APU/shared-memory topology is unresolved.
On Linux, AMD recommends `ROCR_VISIBLE_DEVICES`; on Windows it recommends
`HIP_VISIBLE_DEVICES`.

An Apple integrated GPU is a Metal candidate, not a CUDA GPU. AMD SMI records
are ROCm candidates; macOS display records are Metal candidates regardless of
hardware vendor. Neural engines, TPUs, FPGAs, and other accelerators
must also remain distinct from CUDA devices if another inventory source adds
them.

The detector reads only these accelerator variable names and redacts their
values:

- `NVIDIA_VISIBLE_DEVICES`
- `CUDA_VISIBLE_DEVICES`
- `ROCR_VISIBLE_DEVICES`
- `HIP_VISIBLE_DEVICES`

Counts derived from those values are only upper bounds. Environment variables
are not a security boundary and can be reset by an application; device
namespace/cgroup controls are stronger isolation.

Management counts describe records in a particular query. A physical NVIDIA
GPU can expose several MIG devices, and AMD partition modes can also change
runtime enumeration. Use the workload framework in its actual allocation to
count usable devices; do not infer it from these candidate counts.

## Slurm and other schedulers

The detector allowlists named Slurm variables and never dumps the environment.
It records field names, parsed bounded counts, and memory quantities, but not
job IDs, GPU UUIDs, node names, submit hosts, or paths.

Important scopes:

- `SLURM_CPUS_PER_TASK`: requested CPUs per task; suitable as a per-process
  upper bound for one task process.
- `SLURM_CPUS_ON_NODE`: CPUs allocated to the current batch step on the node;
  it can be shared among tasks.
- `SLURM_JOB_CPUS_PER_NODE`: a per-node allocation list, not a process count.
- `SLURM_TASKS_PER_NODE`: compressed counts such as `1(x2),4`; resolve the
  current entry with `SLURM_NODEID`. Without that index, only a uniform list
  is interpretable. Never substitute the first node's task count. The node ID
  itself is not emitted. Requested `SLURM_NTASKS_PER_NODE` is a fallback only
  when the allocation list is absent. Step overrides and heterogeneous job
  components still require application/site-specific interpretation.
- `SLURM_MEM_PER_CPU`: memory per allocated CPU. It becomes a per-task bound
  only when CPUs per task is known.
- `SLURM_MEM_PER_NODE`: shared per-node memory upper bound.
- `SLURM_GPUS_PER_TASK`: requested GPUs per task.
- `SLURM_GPUS_ON_NODE`: GPUs allocated to the batch step on the node.

Slurm CPU confinement requires site configuration such as task affinity or
`task/cgroup` with core constraints. Memory requests are not strictly enforced
unless the site enables an enforcement mechanism. Use affinity and cgroup
observations as enforcement evidence; do not trust visible node inventory.

For other schedulers, use their documented allocation API or variables and the
same rule: allocation metadata and kernel enforcement are different facts.
Do not guess from generic environment names.

## Containers and OCI

Docker containers have no CPU or memory limit by default. When configured,
Docker maps CPU and memory flags to cgroup controls. OCI runtime configuration
also defines CPU, memory, and device constraints.

Inside a container:

- host inventory may remain visible;
- a CPU quota can be smaller than the visible CPU set;
- a cpuset can be smaller than the quota's apparent capacity;
- cgroup memory can be smaller than host RAM;
- GPU management tools can see a different set from the application runtime;
  and
- mounted-volume capacity can differ from writable quota.

Always report observed cgroup controls and uncertainty. A container marker
without a finite cgroup value does not imply a finite limit.

## Disk

Capacity, free blocks, user-writable blocks, path permission, filesystem quota,
and actual ability to complete a write are different:

- capacity is the filesystem's total size;
- POSIX `f_bfree` includes blocks reserved from an unprivileged user;
- `shutil.disk_usage().free` uses `f_bavail` on POSIX, so the detector reads
  `statvfs` to keep filesystem free and user-available values separate;
- POSIX `f_bavail` estimates blocks available to the current user;
- `os.access(..., os.W_OK)` is a non-writing permission check, not proof that a
  future write will succeed;
- project/user quotas and remote storage policies can be stricter than block
  counts.

The detector does not create a probe file. It redacts the absolute working path
and labels the scope as the working filesystem.

````

<a id="resource-48592fdee7d56fd1"></a>

### `references/snapshot_schema.md`

<!-- embedded-resource: {"path":"references/snapshot_schema.md","encoding":"utf-8","bytes":6580,"sha256":"789dde9d5d1ce0225a5a205b0d300f4d9c7442bbe687ff26a7819d5349687fd8"} -->
````markdown
# Snapshot Schema 1.1

The detector emits one JSON object with sorted keys. Values vary by observation,
but field names and meanings are stable for schema `1.1`.

## Top-level contract

- `schema_version`: `"1.1"`.
- `snapshot_kind`: `"effective_resource_snapshot"`.
- `observed_at`: UTC observation time.
- `completeness`: `complete`, `complete_with_informational_notes`, or
  `partial`.
- `platform`: OS family, architecture, and Python version. Hostname is omitted.
- `privacy`: explicit redaction flags.
- `cpu`, `memory`, `disk`, `accelerators`: resource observations.
- `cgroup_v2`, `container`, `scheduler`: execution-context observations.
- `warnings`: bounded sorted warning records.
- `provenance`: bounded sorted source/status records.

Null means unavailable, not zero and not unlimited. Zero is used only when a
source explicitly establishes zero (for example, a named accelerator visibility
variable that hides all devices).

## CPU

`cpu.host`:

- `logical`: system-visible logical CPUs.
- `physical`: system-visible physical cores, or null. This value is not
  converted into an effective process count.

`cpu.process`:

- `affinity_logical`: size of the current affinity set when supported.
- `python_available_logical`: `os.process_cpu_count()` when supported.

`cpu.cgroup_v2`:

- `cpuset_logical`: count from `cpuset.cpus.effective`.
- `quota_cores`: most restrictive finite ancestor `cpu.max` ratio. This may be
  fractional.

`cpu.effective`:

- `capacity_cores`: minimum positive host/process/cgroup/scheduler capacity.
- `worker_ceiling`: conservative bounded floor for CPU process workers.
- `limiting_sources`: sources tied at that minimum.

The effective value is intentionally not called a physical-core count.

## Memory

`memory.host` preserves system-visible `total_bytes` and `available_bytes`.

`memory.cgroup_v2` preserves current-cgroup usage and hierarchical effective
limits:

- `current_bytes`
- `available_bytes`
- `high_bytes`
- `max_bytes`

`memory.effective`:

- `hard_limit_bytes`: minimum of finite host total, cgroup hard limit, and
  interpretable scheduler allocation.
- `available_bytes`: minimum of host available, hierarchical cgroup remaining,
  and scheduler upper bound.
- `pressure_threshold_bytes`: cgroup `memory.high`; it is not relabeled as a
  hard limit.
- `hard_limit_sources` and `available_limiting_sources`: tied minimum sources.

`memory.model` is `unified_cpu_gpu` on Apple silicon and `system_ram`
otherwise. Unified GPU memory is not added again as dedicated VRAM.

## Disk

- `capacity_bytes`: total working-filesystem capacity.
- `free_bytes`: filesystem free blocks.
- `user_available_bytes`: user-available blocks where the OS exposes them.
- `writable`: result of a non-writing access check.
- `writability_check`: makes clear that no write probe occurred.
- `scope`: `working_filesystem_path_redacted`.

None of these values proves that a filesystem or project quota permits a write
of the same size.

## Accelerators

`accelerators.devices` contains management-visible or explicitly
platform-inferred candidates:

- `vendor`: hardware vendor (`nvidia`, `amd`, `apple`, `intel`, or `unknown`).
  macOS display discovery retains the actual vendor while offering Metal as
  a backend candidate.
- `device_class`: keeps integrated and discrete GPU concepts distinct.
- `backend_candidate`: `cuda`, `rocm`, or `metal`.
- `management_query`: visibility evidence.
- `device_permission`: `not_tested`; a query does not prove device-node access.
- `runtime_compatibility`: `not_tested` in detector output.
- `memory.model`: dedicated, unified, device-reported pool, or unknown.
  AMD records use `reported_total_bytes`; `dedicated_total_bytes` stays null
  because a management query does not resolve shared-memory topology.
- `local_index`: local query index; stable UUIDs and PCI addresses are omitted.

`candidate_counts` is a query count, not a usable-device count.
`candidate_upper_bounds` conservatively intersects query count with parsed
visibility/allocation counts when available. These bounds concern management
records, not MIG/partition/runtime-device enumeration. `runtime_usable_devices` remains
null because no framework runtime is loaded.

`visibility_environment` includes only four allowlisted variable names. Raw
values are never emitted.

## Scheduler and cgroup

`scheduler.fields_read` lists allowlisted Slurm names that were present.
`scheduler.allocation` contains parsed bounded values and scopes.
`scheduler.enforcement` remains `unknown`; variables alone do not prove
confinement.

`cgroup_v2.scope` says only `root`, `non_root`, `unknown`, or `not_applicable`.
The cgroup path is not emitted. Scope is relative to the visible cgroup2 mount;
hidden ancestors and cgroup v1 constraints are outside this observation.
Unreadable or invalid membership keeps scope unknown.

`container.detected` requires a known marker. A `cgroup_limit` can appear as
evidence without asserting that the process is in a container.

## Warnings and provenance

Warnings use:

```json
{
  "code": "STABLE_MACHINE_CODE",
  "component": "cpu",
  "message": "Human-readable, sanitized explanation.",
  "severity": "info"
}
```

Probe exception text, stderr, paths, hostnames, device UUIDs, and broad
environment content are excluded.

Provenance uses:

```json
{
  "component": "cpu.process.affinity_logical",
  "source": "os.sched_getaffinity",
  "status": "ok"
}
```

Possible status values include `ok`, `unavailable`, `absent`, `skipped`,
`not_found`, `timeout`, `truncated`, `error`, and `parse_error`.

## Validation and diff

Validate:

```bash
python scripts/snapshot_tools.py validate resource-snapshot.json
```

Diff while ignoring `observed_at`:

```bash
python scripts/snapshot_tools.py diff before.json after.json
```

Use `--include-volatile` only when timestamp changes matter. Diff output is
bounded to 512 changes.

All helper inputs are regular, non-symlink JSON files no larger than 1 MiB.
Output defaults to stdout. Explicit file output is restricted to a `.json`
filename in the current directory, refuses overwrite unless `--force` is used,
and is opened with mode 0600 on POSIX. Windows privacy also depends on directory
ACLs. Forced output refuses non-regular files and hard links.

The planner retains schema version 1.1 and adds `recommendation.status`. A
known budget that cannot fit one worker yields `insufficient_memory`, zero
workers, and zero threads; no job should be launched. `review_required` means
CPU capacity or available RAM is unknown. `provisional` is still an estimate.

````

<a id="resource-d7a433b4d70f9913"></a>

### `references/sources.md`

<!-- embedded-resource: {"path":"references/sources.md","encoding":"utf-8","bytes":8350,"sha256":"4499cd3a7bbeb56ba1d00d9688450128b4eba541c8dc7683cc92a654632d1af7"} -->
````markdown
# Official Sources and Verification

Reviewed **2026-10-01**. This ledger covers all bundled commands, parsers,
planning assumptions, and reference guidance. Living documentation is not a
claim that every host, driver, or scheduler configuration was exercised.

## Python and psutil

- [psutil 7.2.2 reference](https://psutil.readthedocs.io/stable/index.html) and
  [release source](https://github.com/giampaolo/psutil/tree/release-7.2.2) verify
  `cpu_count(logical=...)`, `Process.cpu_affinity()`, `virtual_memory()`,
  `swap_memory()`, disk semantics, and `psutil.Error` failures. The optional
  tested package remains **7.2.2**, matching the current
  [PyPI release metadata](https://pypi.org/pypi/psutil/json). Development/latest
  documentation can describe a newer version; it does not change this pin.
- [Python os reference](https://docs.python.org/3/library/os.html) verifies
  CPU affinity, `statvfs`, `sysconf`, and CPU-count overrides introduced in
  Python 3.13. The calling-thread/process count is not a cgroup quota detector.
- [CPython 3.14.8 shutil source](https://github.com/python/cpython/blob/v3.14.8/Lib/shutil.py)
  confirms POSIX `disk_usage().free` uses `f_bavail`, not `f_bfree`. Both are
  read separately by the detector when available.
- [Python 3.14.8 concurrent.futures documentation source](https://github.com/python/cpython/blob/v3.14.8/Doc/library/concurrent.futures.rst)
  confirms process-aware defaults, the Windows ProcessPoolExecutor ceiling
  of 61, and the changed process start method.
- [Python 3.14.8 multiprocessing documentation source](https://github.com/python/cpython/blob/v3.14.8/Doc/library/multiprocessing.rst)
  confirms the forkserver/spawn defaults and `os.process_cpu_count()` pool
  default. These are executor-specific constraints; the generic planner does
  not launch an executor or promise that every worker count fits every API.

## Linux, containers, and disk

- [Kernel procfs documentation](https://docs.kernel.org/filesystems/proc.html)
  verifies `MemAvailable`, CPU topology/affinity fields, and the mountinfo
  root/mountpoint fields used to locate a cgroup2 mount.
- [Kernel cgroup v2 documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html)
  verifies `cpu.max`, `cpuset.cpus.effective`, `memory.current`, `memory.high`,
  `memory.max`, hierarchical limits, and namespace-relative membership.
  Hidden ancestors cannot be measured from a restricted mount. `memory.high`
  remains a pressure boundary; remaining capacity is not a reservation.
- [Docker resource constraints](https://docs.docker.com/engine/containers/resource_constraints/)
  verifies default unconstrained configuration, quota/period, cpusets, memory,
  and why host-visible swap is not necessarily container-usable swap.
- [OCI Runtime Specification 1.3.0 Linux configuration](https://github.com/opencontainers/runtime-spec/blob/v1.3.0/config-linux.md)
  verifies CPU/memory/device controls independently of container markers.

## NVIDIA

- [nvidia-smi manual](https://docs.nvidia.com/deploy/nvidia-smi/index.html)
  verifies selective `--query-gpu` and `--format=csv,noheader,nounits` queries,
  unsupported `N/A` values, unstable indices, and output compatibility limits.
  The detector requests index/name/memory/driver/compute capability and retries
  without compute capability on a command error. No NVIDIA hardware was
  available for a driver-specific `--help-query-gpu` check in this review.
- [Container Toolkit configuration](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/docker-specialized.html)
  verifies `NVIDIA_VISIBLE_DEVICES` and driver-capability semantics. These are
  container-start configuration inputs; their presence in a running process
  does not prove kernel device isolation.
- [CUDA visibility](https://docs.nvidia.com/deploy/topics/topic_5_2_1.html) and
  [CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/latest/why-cuda-compatibility.html)
  distinguish application enumeration from management visibility and runtime
  compatibility.
- [MIG device enumeration](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/mig-device-names.html)
  explains why physical management GPU counts are not framework-device counts.

## AMD

- [AMD SMI CLI reference](https://rocm.docs.amd.com/projects/amdsmi/en/latest/how-to/amdsmi-cli-tool.html)
  currently identifies **27.0.0**. It verifies `static --asic --vram --json`,
  unavailable fields, and APU/partition differences. The narrower query avoids
  collecting every static field, including unrelated board and topology data.
- [AMD SMI command source](https://github.com/ROCm/amdsmi/blob/a044536b8d690a9ae5962a93e7596d9eec2030b7/amdsmi_cli/amdsmi_commands.py)
  verifies nested JSON `vram.size: {value, unit}`.
  [The matching C++ implementation](https://github.com/ROCm/amdsmi/blob/a044536b8d690a9ae5962a93e7596d9eec2030b7/src/amd_smi/amd_smi.cc)
  divides byte totals by 1024 squared despite labeling the result `MB`.
  The parser preserves that binary conversion. This pinned source check does
  not establish every installed AMD SMI release's output shape.
- [ROCm SMI CLI reference](https://rocm.docs.amd.com/projects/rocm_smi_lib/en/latest/how-to/use-python.html)
  and [official CLI source](https://github.com/ROCm/rocm_smi_lib/blob/master/python_smi_tools/rocm_smi.py)
  verify the retained `--showproductname --showmeminfo vram --json` fallback
  and flat byte-valued memory fields.
- [ROCm environment variables](https://rocm.docs.amd.com/en/latest/reference/environment-variables/index.html)
  verifies visibility-variable scopes and recommends `ROCR_VISIBLE_DEVICES`
  on Linux and `HIP_VISIBLE_DEVICES` on Windows. The detector does not claim
  to cover every isolation variable or runtime. The old separate GPU-isolation
  URL was inaccessible; the current environment reference and container
  documentation support the bounded guidance retained here.

## Apple, Windows, and Slurm

- [Apple system capabilities](https://developer.apple.com/documentation/kernel/1387446-sysctlbyname/determining_system_capabilities)
  was read through its official documentation JSON representation; it verifies
  `hw.logicalcpu`/`hw.physicalcpu` and performance-level semantics.
  [Archived sysctl manual](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man3/sysctl.3.html)
  cross-checks memory reporting.
- [Apple DTS system_profiler discussion](https://developer.apple.com/forums/thread/688443)
  explains integrated/SoC memory interpretation. The fixed `sysctl -n` and
  `system_profiler SPDisplaysDataType -json` probes were executed locally on
  macOS during this review. Intel/AMD display-vendor handling is synthetic,
  and no Metal framework workload was executed.
- [Windows processor groups](https://learn.microsoft.com/en-us/windows/win32/procthread/processor-groups),
  [GetLogicalProcessorInformation](https://learn.microsoft.com/en-us/windows/win32/api/sysinfoapi/nf-sysinfoapi-getlogicalprocessorinformation),
  and [GetLogicalProcessorInformationEx](https://learn.microsoft.com/en-us/windows/win32/api/sysinfoapi/nf-sysinfoapi-getlogicalprocessorinformationex)
  distinguish topology, group-limited observations, and Windows 11/Server 2022
  defaults spanning groups. Windows behavior was covered by mocks only.
- [Slurm sbatch](https://slurm.schedmd.com/sbatch.html),
  [srun](https://slurm.schedmd.com/srun.html), and
  [CPU management](https://slurm.schedmd.com/cpu_management.html) verify every
  allowlisted allocation variable, compressed task lists, the current
  `SLURM_NODEID` index, memory units/scope, and site-dependent enforcement.
  Scheduler tests are synthetic; no Slurm allocation or accounting call was
  executed. Job/step and heterogeneous-component scope must still be checked
  in the workload's actual environment.

## Verification boundary

The network-free suite exercises Linux cgroup hierarchy/delegated mounts,
Slurm heterogeneous node counts, macOS/Windows probes, legacy/current AMD
parsers, NVIDIA CSV, malformed snapshots, private output, and infeasible
memory plans. All four CLI helpers were exercised on redacted local snapshots.
No stress tests, large allocations, write-capacity probes, device changes,
framework accelerator execution, or scheduler submissions were performed.

````

<a id="resource-a02d6b3415f71a0e"></a>

### `scripts/_common.py`

<!-- embedded-resource: {"path":"scripts/_common.py","encoding":"utf-8","bytes":6566,"sha256":"264d5ccb04790164d2c5ae53fa8b470704d2094fd17f687304ede14ba45aa1a5"} -->
````python
#!/usr/bin/env python3
"""Shared, dependency-free safety and JSON helpers."""

from __future__ import annotations

import argparse
import json
import math
import os
import stat
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.1"
MAX_SNAPSHOT_BYTES = 1_048_576
MAX_WORKERS = 1_024
MAX_TASKS = 1_000_000_000
MAX_BYTES = 1 << 63


class ResourceToolError(ValueError):
    """A concise, user-safe CLI error."""


def json_text(value: Any) -> str:
    """Serialize deterministic, standards-compliant JSON."""
    try:
        return (
            json.dumps(
                value,
                allow_nan=False,
                ensure_ascii=False,
                indent=2,
                sort_keys=True,
            )
            + "\n"
        )
    except (RecursionError, TypeError, ValueError) as exc:
        raise ResourceToolError("result is not valid JSON data") from exc


def _safe_output_path(raw: str) -> Path:
    """Restrict writes to one explicit JSON filename in the current directory."""
    if not raw or len(raw) > 255:
        raise ResourceToolError("output must be a short JSON filename")
    candidate = Path(raw)
    if candidate.is_absolute() or candidate.drive or len(candidate.parts) != 1:
        raise ResourceToolError(
            "output must be a filename in the current directory, not a path"
        )
    if candidate.name in {".", ".."} or candidate.suffix.lower() != ".json":
        raise ResourceToolError("output filename must end in .json")
    return Path.cwd() / candidate.name


def emit_json(value: Any, output: str | None = None, *, force: bool = False) -> None:
    """Write JSON to stdout or an explicit private local file."""
    payload = json_text(value)
    if output is None:
        sys.stdout.write(payload)
        return

    destination = _safe_output_path(output)
    try:
        if destination.is_symlink():
            raise ResourceToolError("refusing to write through a symbolic link")
        flags = os.O_WRONLY | os.O_CREAT
        if not force:
            flags |= os.O_EXCL
        flags |= getattr(os, "O_NONBLOCK", 0)
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        descriptor = os.open(destination, flags, 0o600)
        try:
            info = os.fstat(descriptor)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ResourceToolError("output must be a regular file without hard links")
            if force:
                os.ftruncate(descriptor, 0)
            if hasattr(os, "fchmod"):
                os.fchmod(descriptor, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                descriptor = -1
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
        finally:
            if descriptor >= 0:
                os.close(descriptor)
    except FileExistsError as exc:
        raise ResourceToolError(
            f"{destination.name} already exists; use --force to replace it"
        ) from exc
    except OSError as exc:
        raise ResourceToolError(
            f"could not write the requested output file ({exc.__class__.__name__})"
        ) from exc


def read_json_file(raw: str) -> dict[str, Any]:
    """Read one bounded regular JSON file without following symlinks."""
    path = Path(raw)
    try:
        if path.is_symlink():
            raise ResourceToolError("refusing to read a symbolic link")
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        with os.fdopen(os.open(path, flags), "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise ResourceToolError("snapshot input must be a regular file")
            if info.st_size > MAX_SNAPSHOT_BYTES:
                raise ResourceToolError(f"snapshot input exceeds {MAX_SNAPSHOT_BYTES} bytes")
            payload = stream.read(MAX_SNAPSHOT_BYTES + 1)
        if len(payload) > MAX_SNAPSHOT_BYTES:
            raise ResourceToolError(
                f"snapshot input exceeds {MAX_SNAPSHOT_BYTES} bytes"
            )
    except ResourceToolError:
        raise
    except OSError as exc:
        raise ResourceToolError(
            f"could not read snapshot ({exc.__class__.__name__})"
        ) from exc
    try:
        parsed = json.loads(payload)
    except (RecursionError, UnicodeDecodeError, ValueError) as exc:
        raise ResourceToolError("snapshot is not valid UTF-8 JSON") from exc
    if not isinstance(parsed, dict):
        raise ResourceToolError("snapshot JSON root must be an object")
    return parsed


def bounded_int(
    value: Any,
    *,
    minimum: int = 0,
    maximum: int = MAX_BYTES,
) -> int | None:
    """Return a bounded integer without accepting booleans or floats."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int) and minimum <= value <= maximum:
        return value
    return None


def bounded_number(
    value: Any,
    *,
    minimum: float = 0.0,
    maximum: float = float(MAX_BYTES),
) -> float | None:
    """Return a finite bounded number without accepting booleans."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        number = float(value)
    except OverflowError:
        return None
    if not math.isfinite(number) or not minimum <= number <= maximum:
        return None
    return number


def argparse_positive_int(
    value: str,
    *,
    maximum: int = MAX_TASKS,
) -> int:
    """Argparse converter for bounded positive integers."""
    try:
        parsed = int(value, 10)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer") from exc
    if not 1 <= parsed <= maximum:
        raise argparse.ArgumentTypeError(f"must be between 1 and {maximum}")
    return parsed


def argparse_nonnegative_int(
    value: str,
    *,
    maximum: int = MAX_BYTES,
) -> int:
    """Argparse converter for bounded nonnegative integers."""
    try:
        parsed = int(value, 10)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer") from exc
    if not 0 <= parsed <= maximum:
        raise argparse.ArgumentTypeError(f"must be between 0 and {maximum}")
    return parsed


def cli_error(parser: argparse.ArgumentParser, exc: Exception) -> int:
    """Print one safe CLI error without a traceback."""
    parser.exit(2, f"{parser.prog}: error: {exc}\n")
    return 2

````

<a id="resource-fec57d437d2bcbe0"></a>

### `scripts/accelerator_diagnostics.py`

<!-- embedded-resource: {"path":"scripts/accelerator_diagnostics.py","encoding":"utf-8","bytes":4643,"sha256":"0635a80fb128dbef7297b887ad4173f260193272e3b25ff43f14f9dad8f0f377"} -->
````python
#!/usr/bin/env python3
"""Generate, but never execute, a read-only accelerator diagnostic plan."""

from __future__ import annotations

import argparse
from typing import Any, Mapping, Sequence

from _common import (
    SCHEMA_VERSION,
    ResourceToolError,
    cli_error,
    emit_json,
    read_json_file,
)
from snapshot_tools import validate_snapshot

FIXED_COMMANDS: dict[str, list[list[str]]] = {
    "cuda": [
        [
            "nvidia-smi",
            "--query-gpu=index,name,memory.total,memory.free,driver_version,compute_cap",
            "--format=csv,noheader,nounits",
        ]
    ],
    "metal": [["system_profiler", "SPDisplaysDataType", "-json"]],
    "rocm": [
        ["amd-smi", "static", "--asic", "--vram", "--json"],
        [
            "rocm-smi",
            "--showproductname",
            "--showmeminfo",
            "vram",
            "--json",
        ],
    ],
}


def build_diagnostic_plan(
    snapshot: Mapping[str, Any],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Return fixed read-only probes and interpretation gates."""
    validation = validate_snapshot(snapshot)
    if not validation["valid"]:
        raise ResourceToolError("snapshot does not satisfy schema 1.1")
    if backend not in {"auto", "cuda", "metal", "rocm"}:
        raise ResourceToolError("backend must be auto, cuda, metal, or rocm")

    counts = snapshot["accelerators"].get("candidate_counts", {})
    if backend == "auto":
        selected = [
            candidate
            for candidate in ("cuda", "rocm", "metal")
            if isinstance(counts.get(candidate), int) and counts[candidate] > 0
        ]
    else:
        selected = [backend]

    checks: list[dict[str, Any]] = []
    for candidate in selected:
        checks.append(
            {
                "backend": candidate,
                "commands": FIXED_COMMANDS[candidate],
                "management_visibility_gate": (
                    "A successful query confirms only management-tool visibility."
                ),
                "permission_gate": (
                    "Verify the allocation/container exposes the intended device; "
                    "do not broaden device permissions automatically."
                ),
                "runtime_gate": (
                    "Run the target framework's documented availability check in "
                    "the exact environment and verify driver/runtime compatibility."
                ),
            }
        )

    if not selected:
        status = "no_management_visible_candidate"
    elif any(
        snapshot["accelerators"]
        .get("candidate_upper_bounds", {})
        .get(candidate)
        == 0
        for candidate in selected
    ):
        status = "visibility_or_allocation_restriction_present"
    else:
        status = "manual_runtime_validation_required"
    return {
        "checks": checks,
        "execution": "not_performed",
        "kind": "accelerator_diagnostic_plan",
        "prohibited_actions": [
            "driver installation or mutation",
            "device reset, clock, power, or persistence changes",
            "stress tests or large allocations",
            "broad environment dumps",
        ],
        "schema_version": SCHEMA_VERSION,
        "selected_backends": selected,
        "status": status,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Produce a read-only accelerator diagnostic plan; run nothing"
    )
    parser.add_argument("snapshot", help="validated snapshot JSON file")
    parser.add_argument(
        "--backend",
        choices=("auto", "cuda", "rocm", "metal"),
        default="auto",
        help="backend to plan; default: auto from snapshot candidates",
    )
    parser.add_argument(
        "--output",
        metavar="FILE.json",
        help="write a private local JSON file instead of stdout",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="replace an existing explicit output file",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.force and not args.output:
        parser.error("--force requires --output")
    try:
        report = build_diagnostic_plan(
            read_json_file(args.snapshot),
            backend=args.backend,
        )
        emit_json(report, args.output, force=args.force)
    except ResourceToolError as exc:
        return cli_error(parser, exc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-8e82b12f299881d3"></a>

### `scripts/detect_resources.py`

<!-- embedded-resource: {"path":"scripts/detect_resources.py","encoding":"utf-8","bytes":66122,"sha256":"91eed1feaabe1f254c1d2a0775295ed95eea710b9d3e5127b6a13310f49c49d4"} -->
````python
#!/usr/bin/env python3
"""Collect a conservative, privacy-preserving resource snapshot.

The script performs only bounded, read-only probes. It never stress-tests the
machine, allocates a large buffer, changes affinity, or changes accelerator
state. JSON is written to stdout unless a private local filename is explicitly
requested.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import importlib
import io
import json
import math
import os
import platform
import re
import shutil
import subprocess
import threading
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Mapping, Sequence

from _common import (
    MAX_BYTES,
    SCHEMA_VERSION,
    ResourceToolError,
    cli_error,
    emit_json,
)

MAX_PROBE_OUTPUT = 65_536
MAX_KERNEL_TEXT = 524_288
MAX_CGROUP_LEVELS = 64
MAX_CPU_ID = 1_048_575
MAX_DEVICES = 256
MIB = 1024**2
GIB = 1024**3
_AUTO = object()

NVIDIA_QUERY = (
    "nvidia-smi",
    "--query-gpu=index,name,memory.total,memory.free,driver_version,compute_cap",
    "--format=csv,noheader,nounits",
)
NVIDIA_QUERY_FALLBACK = (
    "nvidia-smi",
    "--query-gpu=index,name,memory.total,memory.free,driver_version",
    "--format=csv,noheader,nounits",
)
AMD_SMI_QUERY = ("amd-smi", "static", "--asic", "--vram", "--json")
ROCM_SMI_QUERY = (
    "rocm-smi",
    "--showproductname",
    "--showmeminfo",
    "vram",
    "--json",
)
APPLE_DISPLAY_QUERY = ("system_profiler", "SPDisplaysDataType", "-json")
APPLE_SYSCTL_QUERY = (
    "sysctl",
    "-n",
    "hw.logicalcpu",
    "hw.physicalcpu",
    "hw.memsize",
    "machdep.cpu.brand_string",
)

ACCELERATOR_ENV_KEYS = (
    "CUDA_VISIBLE_DEVICES",
    "HIP_VISIBLE_DEVICES",
    "NVIDIA_VISIBLE_DEVICES",
    "ROCR_VISIBLE_DEVICES",
)
SLURM_ENV_KEYS = (
    "SLURM_JOB_ID",
    "SLURM_JOBID",
    "SLURM_CPUS_ON_NODE",
    "SLURM_CPUS_PER_TASK",
    "SLURM_JOB_CPUS_PER_NODE",
    "SLURM_MEM_PER_CPU",
    "SLURM_MEM_PER_NODE",
    "SLURM_NTASKS",
    "SLURM_NTASKS_PER_NODE",
    "SLURM_TASKS_PER_NODE",
    "SLURM_NODEID",
    "SLURM_GPUS",
    "SLURM_GPUS_ON_NODE",
    "SLURM_GPUS_PER_TASK",
    "SLURM_JOB_GPUS",
    "SLURM_STEP_GPUS",
)


def _warning(
    warnings: list[dict[str, str]],
    code: str,
    component: str,
    message: str,
    *,
    severity: str = "warning",
) -> None:
    warnings.append(
        {
            "code": code,
            "component": component,
            "message": message,
            "severity": severity,
        }
    )


def _provenance(
    records: list[dict[str, str]],
    component: str,
    source: str,
    status: str,
) -> None:
    records.append(
        {"component": component, "source": source, "status": status}
    )


def _safe_text(value: Any, maximum: int = 128) -> str | None:
    if not isinstance(value, (str, int, float)):
        return None
    rendered = " ".join(str(value).split())
    rendered = "".join(character for character in rendered if character.isprintable())
    return rendered[:maximum] or None


def _read_bounded_text(path: Path, maximum: int = MAX_KERNEL_TEXT) -> str:
    with path.open("rb") as stream:
        payload = stream.read(maximum + 1)
    if len(payload) > maximum:
        raise ValueError("bounded text input exceeded")
    return payload.decode("utf-8", errors="replace")


def _try_read(
    read_text: Callable[[Path], str],
    path: Path,
) -> str | None:
    try:
        return read_text(path)
    except (OSError, ValueError, UnicodeError):
        return None


def _bounded_nonnegative(value: str | int | None) -> int | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        parsed = int(str(value).strip(), 10)
    except (TypeError, ValueError):
        return None
    return parsed if 0 <= parsed <= MAX_BYTES else None


def parse_cpu_list(value: str) -> int | None:
    """Count CPUs in a Linux range list without expanding it."""
    if not isinstance(value, str) or not value.strip() or len(value) > 4096:
        return None
    intervals: list[tuple[int, int]] = []
    for token in value.strip().split(","):
        token = token.strip()
        match = re.fullmatch(r"(\d+)(?:-(\d+))?", token)
        if not match:
            return None
        start = int(match.group(1))
        end = int(match.group(2) or start)
        if start > end or end > MAX_CPU_ID:
            return None
        intervals.append((start, end))
    intervals.sort()
    total = 0
    current_start, current_end = intervals[0]
    for start, end in intervals[1:]:
        if start <= current_end + 1:
            current_end = max(current_end, end)
        else:
            total += current_end - current_start + 1
            current_start, current_end = start, end
    total += current_end - current_start + 1
    return total if total <= MAX_CPU_ID + 1 else None


def _parse_cpu_max(value: str) -> float | None:
    fields = value.strip().split()
    if len(fields) != 2 or fields[0] == "max":
        return None
    quota = _bounded_nonnegative(fields[0])
    period = _bounded_nonnegative(fields[1])
    if quota is None or period in (None, 0) or quota == 0:
        return None
    capacity = quota / period
    if not math.isfinite(capacity) or capacity <= 0:
        return None
    return round(capacity, 6)


def _run_bounded_command(
    argv: Sequence[str],
    *,
    timeout: float = 4.0,
    maximum: int = MAX_PROBE_OUTPUT,
) -> dict[str, Any]:
    """Run a fixed argv with bounded stdout/stderr and no shell."""
    if not isinstance(argv, tuple) or not argv or not all(
        isinstance(item, str) and item for item in argv
    ):
        raise ValueError("internal command must be a fixed nonempty tuple")
    try:
        process = subprocess.Popen(
            list(argv),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=False,
        )
    except FileNotFoundError:
        return {"status": "not_found", "stdout": "", "stderr": ""}
    except OSError:
        return {"status": "start_error", "stdout": "", "stderr": ""}

    buffers = {"stdout": bytearray(), "stderr": bytearray()}
    truncated = threading.Event()

    def drain(name: str, stream: Any) -> None:
        try:
            while True:
                chunk = stream.read(4096)
                if not chunk:
                    break
                remaining = maximum - len(buffers[name])
                if remaining > 0:
                    buffers[name].extend(chunk[:remaining])
                if len(chunk) > remaining:
                    truncated.set()
                    try:
                        process.kill()
                    except OSError:
                        pass
        finally:
            try:
                stream.close()
            except OSError:
                pass

    threads = [
        threading.Thread(
            target=drain,
            args=("stdout", process.stdout),
            daemon=True,
        ),
        threading.Thread(
            target=drain,
            args=("stderr", process.stderr),
            daemon=True,
        ),
    ]
    for thread in threads:
        thread.start()

    timed_out = False
    try:
        return_code = process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            process.kill()
        except OSError:
            pass
        return_code = process.wait()
    for thread in threads:
        thread.join(timeout=1.0)

    status = "ok" if return_code == 0 else "error"
    if timed_out:
        status = "timeout"
    elif truncated.is_set():
        status = "truncated"
    return {
        "returncode": return_code,
        "status": status,
        "stderr": buffers["stderr"].decode("utf-8", errors="replace"),
        "stdout": buffers["stdout"].decode("utf-8", errors="replace"),
    }


def _load_psutil(
    warnings: list[dict[str, str]],
    provenance: list[dict[str, str]],
) -> Any | None:
    try:
        module = importlib.import_module("psutil")
    except (ImportError, OSError):
        _warning(
            warnings,
            "PSUTIL_UNAVAILABLE",
            "inventory",
            "Optional psutil is unavailable; standard-library fallbacks were used.",
            severity="info",
        )
        _provenance(provenance, "inventory.psutil", "optional_import", "unavailable")
        return None
    _provenance(provenance, "inventory.psutil", "optional_import", "ok")
    return module


def _linux_physical_cores(
    read_text: Callable[[Path], str],
) -> int | None:
    payload = _try_read(read_text, Path("/proc/cpuinfo"))
    if not payload:
        return None
    pairs: set[tuple[str, str]] = set()
    for block in payload.split("\n\n"):
        fields: dict[str, str] = {}
        for line in block.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                fields[key.strip().lower()] = value.strip()
        if "physical id" in fields and "core id" in fields:
            pairs.add((fields["physical id"], fields["core id"]))
    count = len(pairs)
    return count if 0 < count <= MAX_CPU_ID + 1 else None


def _mac_sysctl_values(
    run_command: Callable[..., dict[str, Any]],
    warnings: list[dict[str, str]],
    provenance: list[dict[str, str]],
) -> dict[str, Any]:
    result = run_command(APPLE_SYSCTL_QUERY, timeout=2.0)
    if result["status"] != "ok":
        _warning(
            warnings,
            "APPLE_SYSCTL_UNAVAILABLE",
            "platform",
            "Apple sysctl inventory was unavailable; other sources were retained.",
            severity="info",
        )
        _provenance(provenance, "platform.apple_sysctl", "sysctl", result["status"])
        return {}
    lines = result["stdout"].splitlines()
    if len(lines) < 4:
        _warning(
            warnings,
            "APPLE_SYSCTL_PARSE_FAILED",
            "platform",
            "Apple sysctl returned an unexpected bounded response.",
        )
        _provenance(provenance, "platform.apple_sysctl", "sysctl", "parse_error")
        return {}
    _provenance(provenance, "platform.apple_sysctl", "sysctl", "ok")
    return {
        "logical": _bounded_nonnegative(lines[0]),
        "physical": _bounded_nonnegative(lines[1]),
        "memory": _bounded_nonnegative(lines[2]),
        "brand": _safe_text(lines[3]),
    }


def _detect_cpu_inventory(
    *,
    system: str,
    psutil_module: Any | None,
    mac_sysctl: Mapping[str, Any],
    read_text: Callable[[Path], str],
    warnings: list[dict[str, str]],
    provenance: list[dict[str, str]],
) -> dict[str, int | None]:
    host_logical = None
    logical_source = "os.cpu_count"
    if psutil_module is not None:
        try:
            host_logical = psutil_module.cpu_count(logical=True)
            logical_source = "psutil.cpu_count"
        except (AttributeError, OSError, RuntimeError, ValueError,
                getattr(psutil_module, "Error", OSError)):
            pass
    if host_logical is None and system == "Darwin":
        host_logical = mac_sysctl.get("logical")
        logical_source = "sysctl"
    if host_logical is None:
        try:
            candidate = os.sysconf("SC_NPROCESSORS_ONLN")
            if candidate > 0:
                host_logical = candidate
                logical_source = "os.sysconf"
        except (AttributeError, OSError, ValueError):
            pass
    if host_logical is None:
        host_logical = os.cpu_count()
        logical_source = "os.cpu_count"
        _warning(warnings, "PYTHON_CPU_COUNT_FALLBACK", "cpu",
                 "Host CPU fallback can reflect Python's configured CPU-count override.",
                 severity="info")
    if (
        not isinstance(host_logical, int)
        or isinstance(host_logical, bool)
        or not 1 <= host_logical <= MAX_CPU_ID + 1
    ):
        host_logical = None
        _warning(
            warnings,
            "HOST_LOGICAL_CPU_UNKNOWN",
            "cpu",
            "Host logical CPU count could not be determined.",
        )
        _provenance(provenance, "cpu.host.logical", logical_source, "unavailable")
    else:
        _provenance(provenance, "cpu.host.logical", logical_source, "ok")

    host_physical: int | None = None
    if psutil_module is not None:
        try:
            candidate = psutil_module.cpu_count(logical=False)
            if (
                isinstance(candidate, int)
                and not isinstance(candidate, bool)
                and 0 < candidate <= MAX_CPU_ID + 1
            ):
                host_physical = candidate
                _provenance(
                    provenance, "cpu.host.physical", "psutil.cpu_count", "ok"
                )
        except (AttributeError, OSError, RuntimeError, ValueError,
                getattr(psutil_module, "Error", OSError)):
            pass
    if host_physical is None and system == "Darwin":
        candidate = mac_sysctl.get("physical")
        if isinstance(candidate, int) and 0 < candidate <= MAX_CPU_ID + 1:
            host_physical = candidate
            _provenance(provenance, "cpu.host.physical", "sysctl", "ok")
    if host_physical is None and system == "Linux":
        host_physical = _linux_physical_cores(read_text)
        if host_physical is not None:
            _provenance(provenance, "cpu.host.physical", "proc_cpuinfo", "ok")
    if host_physical is None:
        _warning(
            warnings,
            "HOST_PHYSICAL_CPU_UNKNOWN",
            "cpu",
            "Physical core count is unknown and was not inferred from logical CPUs.",
            severity="info",
        )
        _provenance(provenance, "cpu.host.physical", "platform_fallbacks", "unavailable")
    return {"logical": host_logical, "physical": host_physical}


def _detect_process_cpu_count(
    *,
    psutil_module: Any | None,
    warnings: list[dict[str, str]],
    provenance: list[dict[str, str]],
) -> dict[str, int | None]:
    affinity_count: int | None = None
    affinity_source: str | None = None
    get_affinity = getattr(os, "sched_getaffinity", None)
    if callable(get_affinity):
        try:
            affinity = get_affinity(0)
            if affinity and len(affinity) <= MAX_CPU_ID + 1:
                affinity_count = len(affinity)
                affinity_source = "os.sched_getaffinity"
        except (OSError, TypeError, ValueError):
            pass
    if affinity_count is None and psutil_module is not None:
        try:
            affinity = psutil_module.Process().cpu_affinity()
            if affinity and len(affinity) <= MAX_CPU_ID + 1:
                affinity_count = len(affinity)
                affinity_source = "psutil.Process.cpu_affinity"
        except (AttributeError, OSError, RuntimeError, ValueError,
                getattr(psutil_module, "Error", OSError)):
            pass
    if affinity_count is not None:
        _provenance(provenance, "cpu.process.affinity_logical", affinity_source or "", "ok")
    else:
        _provenance(
            provenance, "cpu.process.affinity_logical", "affinity_apis", "unavailable"
        )

    process_count: int | None = None
    process_cpu_count = getattr(os, "process_cpu_count", None)
    if callable(process_cpu_count):
        try:
            candidate = process_cpu_count()
            if (
                isinstance(candidate, int)
                and not isinstance(candidate, bool)
                and 0 < candidate <= MAX_CPU_ID + 1
            ):
                process_count = candidate
                _provenance(
                    provenance,
                    "cpu.process.python_available_logical",
                    "os.process_cpu_count",
                    "ok",
                )
        except (OSError, ValueError):
            pass
    if affinity_count is None and process_count is None:
        _warning(
            warnings,
            "PROCESS_CPU_SCOPE_UNKNOWN",
            "cpu",
            "No process-aware CPU count API was available.",
            severity="info",
        )
    return {
        "affinity_logical": affinity_count,
        "python_available_logical": process_count,
    }


def _cgroup_relative_path(payload: str) -> tuple[str, ...] | None:
    for line in payload.splitlines():
        fields = line.split(":", 2)
        if len(fields) == 3 and fields[0] == "0" and fields[1] == "":
            raw = PurePosixPath(fields[2])
            if not raw.is_absolute():
                return None
            parts = tuple(part for part in raw.parts if part not in {"/", ""})
            if any(part in {".", ".."} for part in parts):
                return None
            return parts
    return None


def _resolve_cgroup_mount(
    payload: str, parts: tuple[str, ...]
) -> tuple[Path, tuple[str, ...]] | None:
    """Map namespace membership through a cgroup2 mount's root and mountpoint."""
    matches = []
    for line in payload.splitlines():
        fields = line.split()
        try:
            separator = fields.index("-")
        except ValueError:
            continue
        if len(fields) <= separator + 1 or fields[separator + 1] != "cgroup2" or separator < 6:
            continue
        decoded = [re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), field)
                   for field in fields[3:5]]
        mount_root, mountpoint = map(PurePosixPath, decoded)
        if any(not p.is_absolute() or ".." in p.parts for p in (mount_root, mountpoint)):
            continue
        prefix = mount_root.parts[1:]
        if parts[:len(prefix)] == prefix:
            matches.append((len(prefix), Path(str(mountpoint)), parts[len(prefix):]))
    if not matches:
        return None
    # A broader visible mount retains ancestors that a nested bind mount hides.
    _, mountpoint, relative = min(matches, key=lambda item: item[0])
    return mountpoint, relative


def detect_cgroup_v2(
    *,
    read_text: Callable[[Path], str] = _read_bounded_text,
    root: Path = Path("/sys/fs/cgroup"),
    proc_self_cgroup: Path = Path("/proc/self/cgroup"),
    proc_self_mountinfo: Path = Path("/proc/self/mountinfo"),
    warnings: list[dict[str, str]] | None = None,
    provenance: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Read current and ancestor cgroup v2 limits without exposing paths."""
    warning_records = warnings if warnings is not None else []
    provenance_records = provenance if provenance is not None else []
    membership = _try_read(read_text, proc_self_cgroup)
    parts = _cgroup_relative_path(membership or "")
    mountinfo = _try_read(read_text, proc_self_mountinfo)
    if parts is not None and mountinfo is not None:
        resolved = _resolve_cgroup_mount(mountinfo, parts)
        if resolved is not None:
            root, parts = resolved
        else:
            parts = None
    empty = {
        "detected": False, "cpu_quota_cores": None, "cpuset_logical": None,
        "memory_available_bytes": None, "memory_current_bytes": None,
        "memory_high_bytes": None, "memory_max_bytes": None, "scope": "unknown",
    }
    if _try_read(read_text, root / "cgroup.controllers") is None:
        _provenance(
            provenance_records, "cgroup_v2", "cgroup.controllers", "unavailable"
        )
        _warning(warning_records, "CGROUP_V2_UNAVAILABLE", "cgroup",
                 "cgroup v2 limits are unavailable; cgroup v1 and hidden limits are not measured.")
        return empty

    if parts is None:
        _warning(
            warning_records,
            "CGROUP_MEMBERSHIP_UNKNOWN",
            "cgroup",
            "cgroup v2 was detected but current membership could not be parsed.",
        )
        return {**empty, "detected": True}
    current = root.joinpath(*parts)
    if _try_read(read_text, current / "cgroup.controllers") is None:
        _warning(warning_records, "CGROUP_CURRENT_UNAVAILABLE", "cgroup",
                 "Current cgroup could not be read; visible root limits were not substituted.")
        return {**empty, "detected": True}
    chain: list[Path] = []
    cursor = current
    for _ in range(MAX_CGROUP_LEVELS):
        chain.append(cursor)
        if cursor == root:
            break
        parent = cursor.parent
        if parent == cursor or (parent != root and root not in parent.parents):
            break
        cursor = parent
    else:
        _warning(
            warning_records,
            "CGROUP_DEPTH_BOUNDED",
            "cgroup",
            "cgroup ancestor traversal reached its safety bound.",
        )

    quota_candidates: list[float] = []
    memory_max_candidates: list[int] = []
    memory_high_candidates: list[int] = []
    memory_available_candidates: list[int] = []
    current_memory: int | None = None

    for index, directory in enumerate(chain):
        cpu_max_text = _try_read(read_text, directory / "cpu.max")
        if cpu_max_text is not None:
            quota = _parse_cpu_max(cpu_max_text)
            if quota is not None:
                quota_candidates.append(quota)
            elif not re.fullmatch(r"max\s+[1-9][0-9]*", cpu_max_text.strip()):
                _warning(warning_records, "CGROUP_CPU_MAX_INVALID", "cgroup",
                         "A cgroup CPU quota could not be interpreted.")

        memory_max_text = _try_read(read_text, directory / "memory.max")
        memory_current_text = _try_read(read_text, directory / "memory.current")
        memory_high_text = _try_read(read_text, directory / "memory.high")
        memory_current = _bounded_nonnegative(memory_current_text)
        if index == 0:
            current_memory = memory_current
        memory_max = (
            None
            if memory_max_text is None or memory_max_text.strip() == "max"
            else _bounded_nonnegative(memory_max_text)
        )
        memory_high = (
            None
            if memory_high_text is None or memory_high_text.strip() == "max"
            else _bounded_nonnegative(memory_high_text)
        )
        if memory_max is not None:
            memory_max_candidates.append(memory_max)
            if memory_current is not None:
                memory_available_candidates.append(max(0, memory_max - memory_current))
        if memory_high is not None:
            memory_high_candidates.append(memory_high)
        for text, parsed in ((memory_max_text, memory_max), (memory_high_text, memory_high)):
            if text is not None and text.strip() != "max" and parsed is None:
                _warning(warning_records, "CGROUP_MEMORY_LIMIT_INVALID", "cgroup",
                         "A cgroup memory boundary could not be interpreted.")
        if memory_max is not None and memory_current is None:
            _warning(warning_records, "CGROUP_MEMORY_USAGE_UNKNOWN", "cgroup",
                     "A finite memory limit has unknown usage; remaining memory is only an upper bound.")

    cpuset_text = _try_read(read_text, current / "cpuset.cpus.effective")
    cpuset_count = parse_cpu_list(cpuset_text) if cpuset_text else None
    if cpuset_text and cpuset_count is None:
        _warning(
            warning_records,
            "CGROUP_CPUSET_PARSE_FAILED",
            "cgroup",
            "cpuset.cpus.effective had an unexpected bounded value.",
        )

    _provenance(provenance_records, "cgroup_v2", "procfs_and_cgroupfs", "ok")
    return {
        "detected": True,
        "cpu_quota_cores": min(quota_candidates) if quota_candidates else None,
        "cpuset_logical": cpuset_count,
        "memory_available_bytes": (
            min(memory_available_candidates)
            if memory_available_candidates
            else None
        ),
        "memory_current_bytes": current_memory,
        "memory_high_bytes": (
            min(memory_high_candidates) if memory_high_candidates else None
        ),
        "memory_max_bytes": (
            min(memory_max_candidates) if memory_max_candidates else None
        ),
        "scope": "non_root" if parts else "root",
    }


def _parse_slurm_count(value: str | None) -> int | None:
    if value is None or not 0 < len(value) <= 128:
        return None
    stripped = value.strip()
    if stripped.isdigit():
        count = int(stripped)
        return count if 0 <= count <= 1_000_000 else None
    match = re.fullmatch(r"(?:[A-Za-z0-9_.+-]+:)+(\d+)", stripped)
    if match:
        count = int(match.group(1))
        return count if count <= 1_000_000 else None
    return None


def _parse_slurm_memory(value: str | None) -> int | None:
    if value is None or not 0 < len(value) <= 128:
        return None
    match = re.fullmatch(r"\s*(\d+)\s*([KkMmGgTt]?)\s*", value)
    if not match:
        return None
    amount = int(match.group(1))
    if amount == 0:
        return None
    suffix = match.group(2).upper()
    multiplier = {"K": 1024, "M": MIB, "G": GIB, "T": 1024**4, "": MIB}[suffix]
    result = amount * multiplier
    return result if result <= MAX_BYTES else None


def _parse_first_repeated_count(value: str | None) -> int | None:
    return _parse_node_count(value, 0)


def _parse_node_count(value: str | None, node_index: int | None) -> int | None:
    """Resolve compressed Slurm node counts without expanding the list."""
    if value is None or not value or len(value) > 4096:
        return None
    groups = []
    for token in value.split(","):
        match = re.fullmatch(r"\s*(\d+)(?:\(x(\d+)\))?\s*", token)
        if not match:
            return None
        count, repeats = int(match.group(1)), int(match.group(2) or 1)
        if count > 1_000_000 or not 1 <= repeats <= 1_000_000:
            return None
        groups.append((count, repeats))
    if node_index is None:
        counts = {count for count, _ in groups}
        return next(iter(counts)) if len(counts) == 1 else None
    for count, repeats in groups:
        if node_index < repeats:
            return count
        node_index -= repeats
    return None


def detect_scheduler(
    environ: Mapping[str, str],
    *,
    warnings: list[dict[str, str]] | None = None,
    provenance: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Interpret only an allowlist of Slurm allocation variables."""
    warning_records = warnings if warnings is not None else []
    provenance_records = provenance if provenance is not None else []
    present = {
        key: environ[key]
        for key in SLURM_ENV_KEYS
        if key in environ and isinstance(environ[key], str)
    }
    detected = bool(present)
    if not detected:
        _provenance(provenance_records, "scheduler", "named_slurm_environment", "absent")
        return {
            "allocation": {
                "cpu_per_process": None,
                "cpus_on_node": None,
                "gpus_per_process": None,
                "gpus_on_node": None,
                "memory_effective_bytes": None,
                "memory_scope": None,
                "tasks": None,
            },
            "detected": False,
            "enforcement": "not_applicable",
            "fields_read": [],
            "kind": None,
        }

    cpus_per_task = _parse_slurm_count(present.get("SLURM_CPUS_PER_TASK"))
    cpus_on_node = _parse_slurm_count(present.get("SLURM_CPUS_ON_NODE"))
    tasks = _parse_slurm_count(present.get("SLURM_NTASKS"))
    node_index = _parse_slurm_count(present.get("SLURM_NODEID"))
    tasks_per_node = _parse_node_count(present.get("SLURM_TASKS_PER_NODE"), node_index)
    if "SLURM_TASKS_PER_NODE" not in present:
        tasks_per_node = _parse_slurm_count(present.get("SLURM_NTASKS_PER_NODE"))
    first_job_cpus = _parse_first_repeated_count(
        present.get("SLURM_JOB_CPUS_PER_NODE")
    )
    cpu_per_process = cpus_per_task
    if cpu_per_process is None and cpus_on_node is not None and tasks_per_node == 1:
        cpu_per_process = cpus_on_node

    memory_per_cpu = _parse_slurm_memory(present.get("SLURM_MEM_PER_CPU"))
    memory_per_node = _parse_slurm_memory(present.get("SLURM_MEM_PER_NODE"))
    memory_effective: int | None = None
    memory_scope: str | None = None
    if memory_per_cpu is not None and cpu_per_process is not None:
        memory_effective = min(MAX_BYTES, memory_per_cpu * cpu_per_process)
        memory_scope = "per_task_from_per_cpu"
    elif memory_per_node is not None:
        memory_effective = memory_per_node
        memory_scope = "shared_per_node"
        if tasks_per_node is None or tasks_per_node > 1:
            _warning(
                warning_records,
                "SLURM_MEMORY_SHARED",
                "scheduler",
                "Slurm per-node memory is shared; it is only an upper bound for this process.",
                severity="info",
            )

    gpus_per_task = _parse_slurm_count(present.get("SLURM_GPUS_PER_TASK"))
    gpus_on_node = _parse_slurm_count(present.get("SLURM_GPUS_ON_NODE"))
    requested_gpus = _parse_slurm_count(present.get("SLURM_GPUS"))

    _warning(
        warning_records,
        "SLURM_ENFORCEMENT_UNKNOWN",
        "scheduler",
        "Allocation variables do not prove task affinity or cgroup enforcement.",
        severity="info",
    )
    if cpus_per_task is None and cpus_on_node is not None and tasks_per_node != 1:
        _warning(
            warning_records,
            "SLURM_CPU_SCOPE_SHARED",
            "scheduler",
            "Node CPU allocation was not treated as a per-process limit.",
            severity="info",
        )
    _provenance(provenance_records, "scheduler", "named_slurm_environment", "ok")
    return {
        "allocation": {
            "cpu_per_process": cpu_per_process,
            "cpus_on_node": cpus_on_node,
            "first_job_cpus_per_node": first_job_cpus,
            "gpus_per_process": gpus_per_task,
            "gpus_on_node": gpus_on_node,
            "gpus_requested": requested_gpus,
            "memory_effective_bytes": memory_effective,
            "memory_scope": memory_scope,
            "tasks": tasks,
            "tasks_per_node": tasks_per_node,
        },
        "detected": True,
        "enforcement": "unknown",
        "fields_read": sorted(present),
        "kind": "slurm",
    }


def _effective_cpu(
    host: Mapping[str, int | None],
    process: Mapping[str, int | None],
    cgroup: Mapping[str, Any],
    scheduler: Mapping[str, Any],
) -> dict[str, Any]:
    candidates: list[tuple[str, float]] = []
    for source, value in (
        ("host_logical", host.get("logical")),
        ("process_affinity", process.get("affinity_logical")),
        ("python_process_count", process.get("python_available_logical")),
        ("cgroup_cpuset", cgroup.get("cpuset_logical")),
        ("cgroup_quota", cgroup.get("cpu_quota_cores")),
        (
            "scheduler_per_process",
            scheduler.get("allocation", {}).get("cpu_per_process"),
        ),
    ):
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0:
            candidates.append((source, float(value)))
    if not candidates:
        return {
            "capacity_cores": None,
            "limiting_sources": [],
            "worker_ceiling": 1,
        }
    capacity = min(value for _, value in candidates)
    limiting = sorted(
        source for source, value in candidates if abs(value - capacity) < 1e-9
    )
    return {
        "capacity_cores": round(capacity, 6),
        "limiting_sources": limiting,
        "worker_ceiling": max(1, min(1024, math.floor(capacity))),
    }


def _parse_linux_meminfo(payload: str) -> dict[str, int | None]:
    values: dict[str, int] = {}
    for line in payload.splitlines():
        match = re.fullmatch(r"([A-Za-z_()]+):\s+(\d+)\s+kB", line.strip())
        if match:
            values[match.group(1)] = int(match.group(2)) * 1024
    return {
        "available": values.get("MemAvailable"),
        "swap_free": values.get("SwapFree"),
        "swap_total": values.get("SwapTotal"),
        "total": values.get("MemTotal"),
    }


def _detect_memory(
    *,
    system: str,
    machine: str,
    psutil_module: Any | None,
    mac_sysctl: Mapping[str, Any],
    cgroup: Mapping[str, Any],
    scheduler: Mapping[str, Any],
    read_text: Callable[[Path], str],
    warnings: list[dict[str, str]],
    provenance: list[dict[str, str]],
) -> dict[str, Any]:
    host_total: int | None = None
    host_available: int | None = None
    swap_total: int | None = None
    swap_free: int | None = None
    if psutil_module is not None:
        try:
            memory = psutil_module.virtual_memory()
            host_total = _bounded_nonnegative(memory.total)
            host_available = _bounded_nonnegative(memory.available)
            _provenance(provenance, "memory.host", "psutil.virtual_memory", "ok")
        except (AttributeError, OSError, RuntimeError, ValueError,
                getattr(psutil_module, "Error", OSError)):
            pass
        try:
            swap = psutil_module.swap_memory()
            swap_total = _bounded_nonnegative(swap.total)
            swap_free = _bounded_nonnegative(swap.free)
            _provenance(provenance, "memory.swap", "psutil.swap_memory", "ok")
        except (AttributeError, OSError, RuntimeError, ValueError,
                getattr(psutil_module, "Error", OSError)):
            pass

    if system == "Linux" and (host_total is None or host_available is None):
        payload = _try_read(read_text, Path("/proc/meminfo"))
        if payload:
            parsed = _parse_linux_meminfo(payload)
            host_total = host_total or parsed["total"]
            host_available = (
                host_available
                if host_available is not None
                else parsed["available"]
            )
            swap_total = swap_total if swap_total is not None else parsed["swap_total"]
            swap_free = swap_free if swap_free is not None else parsed["swap_free"]
            _provenance(provenance, "memory.host", "proc_meminfo", "ok")
    if system == "Darwin" and host_total is None:
        candidate = mac_sysctl.get("memory")
        if isinstance(candidate, int) and candidate > 0:
            host_total = candidate
            _provenance(provenance, "memory.host.total", "sysctl", "ok")
    if host_total is None:
        try:
            pages = os.sysconf("SC_PHYS_PAGES")
            page_size = os.sysconf("SC_PAGE_SIZE")
            candidate = pages * page_size
            if 0 < candidate <= MAX_BYTES:
                host_total = candidate
                _provenance(provenance, "memory.host.total", "os.sysconf", "ok")
        except (AttributeError, OSError, TypeError, ValueError):
            pass

    if host_total is None:
        _warning(
            warnings,
            "HOST_MEMORY_TOTAL_UNKNOWN",
            "memory",
            "Host memory total could not be determined.",
        )
    if host_available is None:
        _warning(
            warnings,
            "HOST_MEMORY_AVAILABLE_UNKNOWN",
            "memory",
            "Host available memory could not be determined without an allocation probe.",
            severity="info",
        )

    limit_candidates: list[tuple[str, int]] = []
    available_candidates: list[tuple[str, int]] = []
    for source, value in (
        ("host_total", host_total),
        ("cgroup_memory_max", cgroup.get("memory_max_bytes")),
        (
            "scheduler_memory",
            scheduler.get("allocation", {}).get("memory_effective_bytes"),
        ),
    ):
        if isinstance(value, int) and value >= 0:
            limit_candidates.append((source, value))
    for source, value in (
        ("host_available", host_available),
        ("cgroup_memory_remaining", cgroup.get("memory_available_bytes")),
        (
            "scheduler_memory_upper_bound",
            scheduler.get("allocation", {}).get("memory_effective_bytes"),
        ),
    ):
        if isinstance(value, int) and value >= 0:
            available_candidates.append((source, value))

    effective_limit = (
        min(value for _, value in limit_candidates) if limit_candidates else None
    )
    effective_available = (
        min(value for _, value in available_candidates)
        if available_candidates
        else None
    )
    if (
        effective_limit is not None
        and effective_available is not None
        and effective_available > effective_limit
    ):
        effective_available = effective_limit
    limiting_sources = (
        sorted(
            source
            for source, value in limit_candidates
            if value == effective_limit
        )
        if effective_limit is not None
        else []
    )
    available_sources = (
        sorted(
            source
            for source, value in available_candidates
            if value == effective_available
        )
        if effective_available is not None
        else []
    )
    unified = system == "Darwin" and (
        machine.lower() in {"arm64", "aarch64"}
        or str(mac_sysctl.get("brand", "")).startswith("Apple ")
    )
    return {
        "cgroup_v2": {
            "available_bytes": cgroup.get("memory_available_bytes"),
            "current_bytes": cgroup.get("memory_current_bytes"),
            "high_bytes": cgroup.get("memory_high_bytes"),
            "max_bytes": cgroup.get("memory_max_bytes"),
        },
        "effective": {
            "available_bytes": effective_available,
            "available_limiting_sources": available_sources,
            "hard_limit_bytes": effective_limit,
            "hard_limit_sources": limiting_sources,
            "pressure_threshold_bytes": cgroup.get("memory_high_bytes"),
        },
        "host": {
            "available_bytes": host_available,
            "total_bytes": host_total,
        },
        "model": "unified_cpu_gpu" if unified else "system_ram",
        "swap": {"free_bytes": swap_free, "total_bytes": swap_total},
    }


def _detect_disk(
    warnings: list[dict[str, str]],
    provenance: list[dict[str, str]],
) -> dict[str, Any]:
    try:
        usage = shutil.disk_usage(Path.cwd())
        total = _bounded_nonnegative(usage.total)
        free = _bounded_nonnegative(usage.free)
        if total is None or free is None or free > total:
            raise ValueError("invalid bounded disk values")
        _provenance(provenance, "disk", "shutil.disk_usage", "ok")
    except (OSError, ValueError):
        _warning(
            warnings,
            "DISK_CAPACITY_UNKNOWN",
            "disk",
            "Working filesystem capacity could not be read.",
        )
        _provenance(provenance, "disk", "shutil.disk_usage", "unavailable")
        return {
            "capacity_bytes": None,
            "free_bytes": None,
            "scope": "working_filesystem_path_redacted",
            "user_available_bytes": None,
            "writable": None,
            "writability_check": "not_performed",
        }

    user_available = free
    if hasattr(os, "statvfs"):
        try:
            statvfs = os.statvfs(Path.cwd())
            candidate = _bounded_nonnegative(
                statvfs.f_bavail * statvfs.f_frsize
            )
            filesystem_free = _bounded_nonnegative(statvfs.f_bfree * statvfs.f_frsize)
            if filesystem_free is not None and filesystem_free <= total:
                free = filesystem_free
            if candidate is not None:
                user_available = candidate
                _provenance(
                    provenance, "disk.user_available", "os.statvfs", "ok"
                )
        except (AttributeError, OSError, TypeError, ValueError):
            pass
    writable = os.access(Path.cwd(), os.W_OK)
    if not writable:
        _warning(
            warnings,
            "WORKING_DIRECTORY_NOT_WRITABLE",
            "disk",
            "The working directory failed the non-writing access check.",
        )
    return {
        "capacity_bytes": total,
        "free_bytes": free,
        "scope": "working_filesystem_path_redacted",
        "user_available_bytes": max(0, min(free, user_available)),
        "writable": bool(writable),
        "writability_check": "os_access_only_no_write_probe",
    }


def _mib_to_bytes(value: str) -> int | None:
    try:
        amount = float(value)
    except ValueError:
        return None
    if not math.isfinite(amount) or not 0 <= amount <= MAX_BYTES / MIB:
        return None
    result = round(amount * MIB)
    return result if result <= MAX_BYTES else None


def parse_nvidia_csv(payload: str) -> list[dict[str, Any]]:
    devices: list[dict[str, Any]] = []
    try:
        rows = csv.reader(io.StringIO(payload))
        for row in rows:
            if len(row) not in {5, 6}:
                continue
            index = _bounded_nonnegative(row[0])
            if index is None or index > 4096:
                continue
            devices.append(
                {
                    "backend_candidate": "cuda",
                    "compute_capability": (
                        _safe_text(row[5], 16) if len(row) == 6 else None
                    ),
                    "device_class": "gpu",
                    "device_permission": "not_tested",
                    "driver_version": _safe_text(row[4], 64),
                    "local_index": index,
                    "management_query": "visible",
                    "memory": {
                        "dedicated_free_bytes": _mib_to_bytes(row[3].strip()),
                        "dedicated_total_bytes": _mib_to_bytes(row[2].strip()),
                        "model": "dedicated",
                    },
                    "name": _safe_text(row[1]) or "NVIDIA GPU",
                    "runtime_compatibility": "not_tested",
                    "vendor": "nvidia",
                }
            )
    except csv.Error:
        return []
    return sorted(devices, key=lambda item: item["local_index"])


def _recursive_scalar(
    value: Any,
    accepted_keys: set[str],
) -> tuple[str, Any] | None:
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = re.sub(r"[^a-z0-9]+", "_", str(key).lower()).strip("_")
            if normalized in accepted_keys and isinstance(child, (str, int, float)):
                return normalized, child
        for child in value.values():
            found = _recursive_scalar(child, accepted_keys)
            if found is not None:
                return found
    elif isinstance(value, list):
        for child in value:
            found = _recursive_scalar(child, accepted_keys)
            if found is not None:
                return found
    return None


def _amd_entries(data: Any) -> list[tuple[int, dict[str, Any]]]:
    entries: list[tuple[int, dict[str, Any]]] = []
    if isinstance(data, list):
        for index, item in enumerate(data):
            if isinstance(item, dict) and (
                "gpu" in {str(key).lower() for key in item}
                or "asic" in {str(key).lower() for key in item}
            ):
                gpu_value = next(
                    (
                        value
                        for key, value in item.items()
                        if str(key).lower() == "gpu"
                    ),
                    index,
                )
                gpu_index = _bounded_nonnegative(gpu_value)
                entries.append((gpu_index if gpu_index is not None else index, item))
    elif isinstance(data, dict):
        for key, item in data.items():
            normalized = re.sub(
                r"[^a-z0-9]+", "_", str(key).lower()
            ).strip("_")
            if normalized in {"gpu_data", "gpu_devices", "gpus"}:
                entries.extend(_amd_entries(item))
        for key, item in data.items():
            match = re.fullmatch(r"(?:card|gpu)\s*(\d+)", str(key), re.IGNORECASE)
            if match and isinstance(item, dict):
                entries.append((int(match.group(1)), item))
        if not entries and "gpu" in {str(key).lower() for key in data}:
            gpu_value = next(
                value for key, value in data.items() if str(key).lower() == "gpu"
            )
            if not isinstance(gpu_value, (dict, list)):
                gpu_index = _bounded_nonnegative(gpu_value)
                entries.append((gpu_index or 0, data))
    deduplicated: dict[int, dict[str, Any]] = {}
    for index, entry in entries:
        deduplicated.setdefault(index, entry)
    return sorted(deduplicated.items())


def _amd_memory_bytes(entry: Mapping[str, Any], *, in_vram: bool = False) -> int | None:
    for key, value in entry.items():
        normalized = re.sub(r"[^a-z0-9]+", "_", str(key).lower()).strip("_")
        if (
            ("vram" in normalized or in_vram)
            and ("total" in normalized or "size" in normalized)
        ):
            # AMD SMI JSON uses SIZE: {value: ..., unit: MB}; legacy ROCm
            # SMI reports a flat "VRAM Total Memory (B)" integer string.
            if isinstance(value, dict):
                fields = {str(key).lower(): item for key, item in value.items()}
                raw = fields.get("value")
                unit_context = str(fields.get("unit", "")).lower()
            else:
                raw = value
                unit_context = f"{normalized} {str(value).lower()}"
            match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(?:[A-Za-z]+)?\s*", str(raw))
            if not match:
                continue
            amount = float(match.group(1))
            if not math.isfinite(amount):
                continue
            if "gib" in unit_context or "gb" in unit_context:
                multiplier = GIB
            elif "mib" in unit_context or "mb" in unit_context:
                multiplier = MIB
            elif "byte" in unit_context or unit_context == "b" or normalized.endswith("_b"):
                multiplier = 1
            else:
                continue
            if amount > MAX_BYTES / multiplier:
                continue
            result = round(amount * multiplier)
            if 0 <= result <= MAX_BYTES:
                return result
        if isinstance(value, dict):
            nested = _amd_memory_bytes(value, in_vram=in_vram or normalized == "vram")
            if nested is not None:
                return nested
    return None


def parse_amd_json(payload: str) -> list[dict[str, Any]]:
    try:
        data = json.loads(payload)
        entries = _amd_entries(data)
    except (json.JSONDecodeError, RecursionError):
        return []
    devices: list[dict[str, Any]] = []
    name_keys = {
        "asic_market_name",
        "card_model",
        "card_series",
        "market_name",
        "product_name",
    }
    for index, entry in entries:
        try:
            found = _recursive_scalar(entry, name_keys)
            total_memory = _amd_memory_bytes(entry)
        except RecursionError:
            continue
        name = _safe_text(found[1]) if found else None
        devices.append(
            {
                "backend_candidate": "rocm",
                "compute_capability": None,
                "device_class": "gpu",
                "device_permission": "not_tested",
                "driver_version": None,
                "local_index": index,
                "management_query": "visible",
                "memory": {
                    "dedicated_free_bytes": None,
                    "dedicated_total_bytes": None,
                    "reported_total_bytes": total_memory,
                    "model": "device_reported_pool",
                },
                "name": name or "AMD GPU",
                "runtime_compatibility": "not_tested",
                "vendor": "amd",
            }
        )
    return sorted(devices, key=lambda item: item["local_index"])


def parse_apple_profiler_json(
    payload: str,
    *,
    machine: str,
) -> list[dict[str, Any]]:
    try:
        data = json.loads(payload)
    except (json.JSONDecodeError, RecursionError):
        return []
    entries = data.get("SPDisplaysDataType") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        return []
    devices: list[dict[str, Any]] = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            continue
        name = _safe_text(entry.get("sppci_model") or entry.get("_name"))
        vendor_text = f"{entry.get('spdisplays_vendor', '')} {name or ''}".lower()
        vendor = next((item for item in ("apple", "amd", "nvidia", "intel")
                       if item in vendor_text), "unknown")
        unified = vendor == "apple" and (
            machine.lower() in {"arm64", "aarch64"} or (name or "").startswith("Apple M")
        )
        core_value = (
            entry.get("sppci_cores")
            or entry.get("spdisplays_gpu_cores")
            or entry.get("_spdisplays_gpu_cores")
        )
        devices.append(
            {
                "backend_candidate": "metal",
                "compute_capability": None,
                "device_class": "integrated_gpu" if unified else "gpu",
                "device_permission": "not_tested",
                "driver_version": None,
                "gpu_cores": _bounded_nonnegative(core_value),
                "local_index": index,
                "management_query": "visible",
                "memory": {
                    "dedicated_free_bytes": None,
                    "dedicated_total_bytes": None,
                    "model": "unified" if unified else "unknown",
                },
                "name": name or "Apple display accelerator",
                "runtime_compatibility": "not_tested",
                "vendor": vendor,
            }
        )
    return devices


def _visibility_summary(environ: Mapping[str, str]) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    for key in ACCELERATOR_ENV_KEYS:
        if key not in environ:
            summary[key] = {
                "entry_count": None,
                "set": False,
                "state": "unset",
                "value_redacted": True,
            }
            continue
        raw = environ[key] if isinstance(environ[key], str) else ""
        if len(raw) > 4096:
            summary[key] = {
                "entry_count": None,
                "set": True,
                "state": "invalid_or_oversized",
                "value_redacted": True,
            }
            continue
        stripped = raw.strip()
        lowered = stripped.lower()
        if lowered in {"", "-1", "none", "void"}:
            state, count = "none", 0
        elif lowered == "all":
            state, count = "all", None
        else:
            entries = {
                item.strip() for item in stripped.split(",") if item.strip()
            }
            state = "restricted" if entries else "none"
            count = min(len(entries), 4096)
        summary[key] = {
            "entry_count": count,
            "set": True,
            "state": state,
            "value_redacted": True,
        }
    return summary


def _accelerator_upper_bounds(
    devices: Sequence[Mapping[str, Any]],
    visibility: Mapping[str, Mapping[str, Any]],
    scheduler: Mapping[str, Any],
) -> dict[str, int | None]:
    result: dict[str, int | None] = {}
    scheduler_count = scheduler.get("allocation", {}).get("gpus_per_process")
    if scheduler_count is None:
        scheduler_count = scheduler.get("allocation", {}).get("gpus_on_node")
    environment_keys = {
        "cuda": ("CUDA_VISIBLE_DEVICES", "NVIDIA_VISIBLE_DEVICES"),
        "rocm": ("ROCR_VISIBLE_DEVICES", "HIP_VISIBLE_DEVICES", "CUDA_VISIBLE_DEVICES"),
        "metal": (),
    }
    for backend, keys in environment_keys.items():
        query_count = sum(
            1 for device in devices if device.get("backend_candidate") == backend
        )
        if query_count == 0:
            result[backend] = None
            continue
        limits = [query_count]
        if isinstance(scheduler_count, int):
            limits.append(scheduler_count)
        for key in keys:
            item = visibility.get(key, {})
            if item.get("state") == "none":
                limits.append(0)
            elif (
                item.get("state") == "restricted"
                and isinstance(item.get("entry_count"), int)
            ):
                limits.append(item["entry_count"])
        result[backend] = min(limits)
    return result


def _record_probe_failure(
    result: Mapping[str, Any],
    *,
    code: str,
    component: str,
    tool: str,
    warnings: list[dict[str, str]],
    provenance: list[dict[str, str]],
) -> None:
    status = str(result.get("status", "error"))
    _provenance(provenance, component, tool, status)
    if status != "not_found":
        _warning(
            warnings,
            code,
            component,
            f"{tool} read-only query did not complete successfully ({status}).",
            severity="info" if status in {"start_error", "error"} else "warning",
        )


def _detect_accelerators(
    *,
    system: str,
    machine: str,
    environ: Mapping[str, str],
    scheduler: Mapping[str, Any],
    run_command: Callable[..., dict[str, Any]],
    warnings: list[dict[str, str]],
    provenance: list[dict[str, str]],
) -> dict[str, Any]:
    devices: list[dict[str, Any]] = []

    nvidia = run_command(NVIDIA_QUERY, timeout=4.0)
    nvidia_devices = parse_nvidia_csv(nvidia.get("stdout", "")) if nvidia["status"] == "ok" else []
    if nvidia["status"] == "error":
        fallback = run_command(NVIDIA_QUERY_FALLBACK, timeout=4.0)
        if fallback["status"] == "ok":
            nvidia = fallback
            nvidia_devices = parse_nvidia_csv(fallback.get("stdout", ""))
    if nvidia["status"] == "ok":
        _provenance(provenance, "accelerators.nvidia", "nvidia-smi", "ok")
        if nvidia.get("stdout", "").strip() and not nvidia_devices:
            _warning(
                warnings,
                "NVIDIA_OUTPUT_PARSE_FAILED",
                "accelerators",
                "nvidia-smi returned an unexpected bounded CSV response.",
            )
    else:
        _record_probe_failure(
            nvidia,
            code="NVIDIA_QUERY_FAILED",
            component="accelerators.nvidia",
            tool="nvidia-smi",
            warnings=warnings,
            provenance=provenance,
        )
    devices.extend(nvidia_devices)

    amd = run_command(AMD_SMI_QUERY, timeout=4.0)
    amd_devices = parse_amd_json(amd.get("stdout", "")) if amd["status"] == "ok" else []
    amd_tool = "amd-smi"
    if not amd_devices and amd["status"] in {"not_found", "error", "start_error"}:
        amd = run_command(ROCM_SMI_QUERY, timeout=4.0)
        amd_tool = "rocm-smi"
        amd_devices = parse_amd_json(amd.get("stdout", "")) if amd["status"] == "ok" else []
    if amd["status"] == "ok":
        _provenance(provenance, "accelerators.amd", amd_tool, "ok")
        if amd.get("stdout", "").strip() and not amd_devices:
            _warning(
                warnings,
                "AMD_OUTPUT_PARSE_FAILED",
                "accelerators",
                f"{amd_tool} returned an unexpected bounded JSON response.",
            )
    else:
        _record_probe_failure(
            amd,
            code="AMD_QUERY_FAILED",
            component="accelerators.amd",
            tool=amd_tool,
            warnings=warnings,
            provenance=provenance,
        )
    devices.extend(amd_devices)

    if system == "Darwin":
        apple = run_command(APPLE_DISPLAY_QUERY, timeout=5.0)
        apple_devices = (
            parse_apple_profiler_json(apple.get("stdout", ""), machine=machine)
            if apple["status"] == "ok"
            else []
        )
        if apple["status"] == "ok":
            _provenance(
                provenance, "accelerators.apple", "system_profiler", "ok"
            )
        else:
            _record_probe_failure(
                apple,
                code="APPLE_ACCELERATOR_QUERY_FAILED",
                component="accelerators.apple",
                tool="system_profiler",
                warnings=warnings,
                provenance=provenance,
            )
        if (
            not apple_devices
            and machine.lower() in {"arm64", "aarch64"}
        ):
            apple_devices = [
                {
                    "backend_candidate": "metal",
                    "compute_capability": None,
                    "device_class": "integrated_gpu",
                    "device_permission": "not_tested",
                    "driver_version": None,
                    "gpu_cores": None,
                    "local_index": 0,
                    "management_query": "inferred_from_apple_silicon_platform",
                    "memory": {
                        "dedicated_free_bytes": None,
                        "dedicated_total_bytes": None,
                        "model": "unified",
                    },
                    "name": "Apple silicon integrated GPU",
                    "runtime_compatibility": "not_tested",
                    "vendor": "apple",
                }
            ]
        devices.extend(apple_devices)

    devices.sort(
        key=lambda item: (
            str(item.get("backend_candidate")),
            int(item.get("local_index", 0)),
            str(item.get("name")),
        )
    )
    if len(devices) > MAX_DEVICES:
        devices = devices[:MAX_DEVICES]
        _warning(
            warnings,
            "ACCELERATOR_DEVICE_LIST_BOUNDED",
            "accelerators",
            f"Accelerator output was limited to {MAX_DEVICES} devices.",
        )
    visibility = _visibility_summary(environ)
    if devices:
        _warning(
            warnings,
            "ACCELERATOR_RUNTIME_NOT_TESTED",
            "accelerators",
            "Management visibility does not prove permission or framework/runtime compatibility.",
            severity="info",
        )
    counts = {
        backend: sum(
            1 for device in devices if device.get("backend_candidate") == backend
        )
        for backend in ("cuda", "metal", "rocm")
    }
    return {
        "candidate_counts": counts,
        "candidate_upper_bounds": _accelerator_upper_bounds(
            devices, visibility, scheduler
        ),
        "devices": devices,
        "runtime_usable_devices": None,
        "visibility_environment": visibility,
    }


def _container_context(
    *,
    cgroup: Mapping[str, Any],
    exists: Callable[[Path], bool] = Path.exists,
) -> dict[str, Any]:
    evidence: list[str] = []
    for marker, label in (
        (Path("/.dockerenv"), "docker_marker"),
        (Path("/run/.containerenv"), "containerenv_marker"),
    ):
        try:
            if exists(marker):
                evidence.append(label)
        except OSError:
            pass
    if cgroup.get("detected") and any(
        cgroup.get(key) is not None
        for key in ("cpu_quota_cores", "cpuset_logical", "memory_max_bytes")
    ):
        evidence.append("cgroup_limit")
    return {
        "detected": bool(
            {"docker_marker", "containerenv_marker"}.intersection(evidence)
        ),
        "evidence": sorted(evidence),
        "runtime": (
            "docker_or_compatible"
            if "docker_marker" in evidence
            else "oci_compatible"
            if "containerenv_marker" in evidence
            else None
        ),
    }


def _observed_at() -> str:
    return (
        dt.datetime.now(dt.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def collect_snapshot(
    *,
    skip_accelerators: bool = False,
    observed_at: str | None = None,
    environ: Mapping[str, str] | None = None,
    psutil_module: Any = _AUTO,
    read_text: Callable[[Path], str] = _read_bounded_text,
    run_command: Callable[..., dict[str, Any]] = _run_bounded_command,
) -> dict[str, Any]:
    """Collect one snapshot; individual probe failures remain warnings."""
    warnings: list[dict[str, str]] = []
    provenance: list[dict[str, str]] = []
    environment = os.environ if environ is None else environ
    system = _safe_text(platform.system(), 64) or "Unknown"
    machine = _safe_text(platform.machine(), 64) or "unknown"

    if psutil_module is _AUTO:
        psutil_module = _load_psutil(warnings, provenance)
    elif psutil_module is None:
        _provenance(provenance, "inventory.psutil", "injected", "unavailable")

    mac_sysctl: dict[str, Any] = {}
    if system == "Darwin":
        mac_sysctl = _mac_sysctl_values(run_command, warnings, provenance)
    host_cpu = _detect_cpu_inventory(
        system=system,
        psutil_module=psutil_module,
        mac_sysctl=mac_sysctl,
        read_text=read_text,
        warnings=warnings,
        provenance=provenance,
    )
    process_cpu = _detect_process_cpu_count(
        psutil_module=psutil_module,
        warnings=warnings,
        provenance=provenance,
    )
    cgroup = (
        detect_cgroup_v2(
            read_text=read_text,
            warnings=warnings,
            provenance=provenance,
        )
        if system == "Linux"
        else {
            "detected": False,
            "cpu_quota_cores": None,
            "cpuset_logical": None,
            "memory_available_bytes": None,
            "memory_current_bytes": None,
            "memory_high_bytes": None,
            "memory_max_bytes": None,
            "scope": "not_applicable",
        }
    )
    scheduler = detect_scheduler(
        environment,
        warnings=warnings,
        provenance=provenance,
    )
    cpu = {
        "cgroup_v2": {
            "cpuset_logical": cgroup.get("cpuset_logical"),
            "quota_cores": cgroup.get("cpu_quota_cores"),
        },
        "effective": _effective_cpu(host_cpu, process_cpu, cgroup, scheduler),
        "host": host_cpu,
        "process": process_cpu,
    }
    memory = _detect_memory(
        system=system,
        machine=machine,
        psutil_module=psutil_module,
        mac_sysctl=mac_sysctl,
        cgroup=cgroup,
        scheduler=scheduler,
        read_text=read_text,
        warnings=warnings,
        provenance=provenance,
    )
    if skip_accelerators:
        accelerators = {
            "candidate_counts": {"cuda": 0, "metal": 0, "rocm": 0},
            "candidate_upper_bounds": {
                "cuda": None,
                "metal": None,
                "rocm": None,
            },
            "devices": [],
            "runtime_usable_devices": None,
            "visibility_environment": _visibility_summary(environment),
        }
        _provenance(provenance, "accelerators", "user_option", "skipped")
    else:
        accelerators = _detect_accelerators(
            system=system,
            machine=machine,
            environ=environment,
            scheduler=scheduler,
            run_command=run_command,
            warnings=warnings,
            provenance=provenance,
        )

    disk = _detect_disk(warnings, provenance)
    warnings.sort(
        key=lambda item: (
            item["component"],
            item["code"],
            item["message"],
        )
    )
    provenance.sort(
        key=lambda item: (item["component"], item["source"], item["status"])
    )
    completeness = (
        "partial"
        if any(item["severity"] == "warning" for item in warnings)
        else "complete_with_informational_notes"
        if warnings
        else "complete"
    )
    return {
        "accelerators": accelerators,
        "cgroup_v2": {
            "detected": cgroup.get("detected"),
            "scope": cgroup.get("scope"),
        },
        "completeness": completeness,
        "container": _container_context(cgroup=cgroup),
        "cpu": cpu,
        "disk": disk,
        "memory": memory,
        "observed_at": observed_at or _observed_at(),
        "platform": {
            "machine": machine,
            "python_version": _safe_text(platform.python_version(), 64) or "unknown",
            "system": system,
        },
        "privacy": {
            "absolute_paths_included": False,
            "environment_values_included": False,
            "hostnames_included": False,
            "identifiers_redacted_by_default": True,
        },
        "provenance": provenance,
        "scheduler": scheduler,
        "schema_version": SCHEMA_VERSION,
        "snapshot_kind": "effective_resource_snapshot",
        "warnings": warnings,
    }


def detect_all_resources(output_path: str | None = None) -> dict[str, Any]:
    """Compatibility API: collect a snapshot and optionally write it safely."""
    snapshot = collect_snapshot()
    if output_path is not None:
        emit_json(snapshot, output_path)
    return snapshot


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Report host inventory and effective process limits as deterministic JSON"
        )
    )
    parser.add_argument(
        "--output",
        metavar="FILE.json",
        help=(
            "write a private JSON file in the current directory; default: stdout"
        ),
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="replace an existing explicit output file",
    )
    parser.add_argument(
        "--skip-accelerators",
        action="store_true",
        help="skip bounded accelerator management queries",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.force and not args.output:
        parser.error("--force requires --output")
    try:
        snapshot = collect_snapshot(skip_accelerators=args.skip_accelerators)
        emit_json(snapshot, args.output, force=args.force)
    except ResourceToolError as exc:
        return cli_error(parser, exc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-7999581bd6d187e6"></a>

### `scripts/plan_workload.py`

<!-- embedded-resource: {"path":"scripts/plan_workload.py","encoding":"utf-8","bytes":11150,"sha256":"b89cfefe02422814b1b7df2942e1d4bafec24159c38b2765b869944bbe3a1a92"} -->
````python
#!/usr/bin/env python3
"""Build a conservative worker and memory plan from a validated snapshot."""

from __future__ import annotations

import argparse
import math
from typing import Any, Mapping, Sequence

from _common import (
    MAX_BYTES,
    MAX_TASKS,
    MAX_WORKERS,
    SCHEMA_VERSION,
    ResourceToolError,
    argparse_nonnegative_int,
    argparse_positive_int,
    bounded_number,
    cli_error,
    emit_json,
    read_json_file,
)
from snapshot_tools import validate_snapshot

MIB = 1024**2


def _optional_number(value: Any) -> float | None:
    return bounded_number(value, maximum=float(MAX_BYTES))


def _accelerator_decision(
    snapshot: Mapping[str, Any],
    requested: str,
) -> dict[str, Any]:
    if requested == "none":
        return {
            "candidate_count_upper_bound": 0,
            "requested": "none",
            "status": "not_requested",
        }
    accelerators = snapshot["accelerators"]
    bounds = accelerators.get("candidate_upper_bounds", {})
    counts = accelerators.get("candidate_counts", {})
    if requested == "any":
        candidates = [
            value
            for backend, value in bounds.items()
            if backend in {"cuda", "metal", "rocm"} and isinstance(value, int)
        ]
        query_count = sum(
            value
            for backend, value in counts.items()
            if backend in {"cuda", "metal", "rocm"} and isinstance(value, int)
        )
        upper_bound = sum(candidates) if candidates else None
    else:
        query_count = counts.get(requested, 0)
        upper_bound = bounds.get(requested)
    if not query_count:
        status = "no_management_visible_candidate"
    elif upper_bound == 0:
        status = "restricted_by_allocation_or_visibility"
    else:
        status = "diagnostic_required"
    return {
        "candidate_count_upper_bound": upper_bound,
        "management_query_count": query_count,
        "requested": requested,
        "status": status,
        "usability": "not_verified",
    }


def build_plan(
    snapshot: Mapping[str, Any],
    *,
    workload: str = "cpu",
    task_count: int | None = None,
    requested_workers: int | None = None,
    memory_per_worker_mib: int | None = None,
    reserve_memory_mib: int | None = None,
    accelerator: str = "none",
) -> dict[str, Any]:
    """Return a bounded deterministic plan without executing work."""
    validation = validate_snapshot(snapshot)
    if not validation["valid"]:
        raise ResourceToolError("snapshot does not satisfy schema 1.1")
    if workload not in {"cpu", "io", "mixed"}:
        raise ResourceToolError("workload must be cpu, io, or mixed")
    if accelerator not in {"none", "any", "cuda", "metal", "rocm"}:
        raise ResourceToolError(
            "accelerator must be none, any, cuda, metal, or rocm"
        )
    for label, value, maximum in (
        ("task_count", task_count, MAX_TASKS),
        ("requested_workers", requested_workers, MAX_WORKERS),
        ("memory_per_worker_mib", memory_per_worker_mib, 1_048_576),
    ):
        if value is not None and (
            isinstance(value, bool)
            or not isinstance(value, int)
            or not 1 <= value <= maximum
        ):
            raise ResourceToolError(f"{label} is outside its safe range")
    if reserve_memory_mib is not None and (
        isinstance(reserve_memory_mib, bool)
        or not isinstance(reserve_memory_mib, int)
        or not 0 <= reserve_memory_mib <= 1_048_576
    ):
        raise ResourceToolError("reserve_memory_mib is outside its safe range")

    effective_cpu = snapshot["cpu"]["effective"]
    cpu_capacity = _optional_number(effective_cpu.get("capacity_cores"))
    cpu_ceiling = effective_cpu.get("worker_ceiling", 1)
    if not isinstance(cpu_ceiling, int):
        cpu_ceiling = 1
    cpu_ceiling = max(1, min(MAX_WORKERS, cpu_ceiling))
    if cpu_capacity is not None:
        cpu_ceiling = min(cpu_ceiling, max(1, math.floor(cpu_capacity)))
    if workload == "io":
        workload_ceiling = min(MAX_WORKERS, 32, max(2, cpu_ceiling * 2))
    else:
        workload_ceiling = cpu_ceiling

    available_memory = _optional_number(
        snapshot["memory"]["effective"].get("available_bytes")
    )
    if reserve_memory_mib is None and available_memory is not None:
        reserve_bytes = min(
            int(available_memory * 0.5),
            max(256 * MIB, int(available_memory * 0.1)),
        )
    elif reserve_memory_mib is not None:
        reserve_bytes = reserve_memory_mib * MIB
    else:
        reserve_bytes = None

    memory_ceiling: int | None = None
    planner_warnings: list[dict[str, str]] = []
    if memory_per_worker_mib is not None:
        per_worker_bytes = memory_per_worker_mib * MIB
        if available_memory is None or reserve_bytes is None:
            memory_ceiling = 1
            planner_warnings.append(
                {
                    "code": "MEMORY_UNKNOWN",
                    "message": (
                        "Memory per worker was supplied but effective available "
                        "memory is unknown; one worker is recommended."
                    ),
                }
            )
        else:
            usable = max(0, int(available_memory) - reserve_bytes)
            memory_ceiling = min(MAX_WORKERS, usable // per_worker_bytes)
            if usable < per_worker_bytes:
                planner_warnings.append(
                    {
                        "code": "MEMORY_REQUIREMENT_EXCEEDS_BUDGET",
                        "message": (
                            "No worker fits the post-reserve memory budget; "
                            "reduce the requirement or use out-of-core processing."
                        ),
                    }
                )

    ceilings: list[tuple[str, int]] = [("workload_cpu", workload_ceiling)]
    if memory_ceiling is not None:
        ceilings.append(("memory", memory_ceiling))
    if task_count is not None:
        ceilings.append(("tasks", min(task_count, MAX_WORKERS)))
    if requested_workers is not None:
        ceilings.append(("user_request", requested_workers))
    suggested = min(value for _, value in ceilings)
    binding = sorted(source for source, value in ceilings if value == suggested)

    if workload == "io":
        planner_warnings.append(
            {
                "code": "IO_OVERSUBSCRIPTION_HEURISTIC",
                "message": (
                    "The I/O worker count is a bounded heuristic; benchmark the "
                    "real workload without exceeding allocations."
                ),
            }
        )
    if snapshot["scheduler"].get("detected"):
        planner_warnings.append(
            {
                "code": "SCHEDULER_SCOPE",
                "message": (
                    "Remain inside the scheduler allocation even when host "
                    "inventory is larger."
                ),
            }
        )
    if cpu_capacity is None:
        planner_warnings.append(
            {
                "code": "CPU_CAPACITY_UNKNOWN",
                "message": "Effective CPU capacity is unknown; the plan remains conservative.",
            }
        )

    threads_per_worker = 1 if suggested else 0
    if suggested and workload in {"cpu", "mixed"} and cpu_capacity is not None:
        threads_per_worker = max(1, math.floor(cpu_capacity / suggested))
    planner_warnings.sort(key=lambda item: (item["code"], item["message"]))
    return {
        "accelerator": _accelerator_decision(snapshot, accelerator),
        "inputs": {
            "accelerator": accelerator,
            "memory_per_worker_bytes": (
                memory_per_worker_mib * MIB
                if memory_per_worker_mib is not None
                else None
            ),
            "requested_workers": requested_workers,
            "reserve_memory_bytes": reserve_bytes,
            "task_count": task_count,
            "workload": workload,
        },
        "kind": "workload_plan",
        "limits": {
            "cpu_capacity_cores": cpu_capacity,
            "cpu_worker_ceiling": cpu_ceiling,
            "memory_worker_ceiling": memory_ceiling,
            "workload_worker_ceiling": workload_ceiling,
        },
        "recommendation": {
            "binding_limits": binding,
            "status": (
                "insufficient_memory" if not suggested else
                "review_required" if cpu_capacity is None or available_memory is None else
                "provisional"
            ),
            "suggested_workers": suggested,
            "threads_per_worker": threads_per_worker,
        },
        "schema_version": SCHEMA_VERSION,
        "warnings": planner_warnings,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Plan bounded workers and memory from a resource snapshot"
    )
    parser.add_argument("snapshot", help="validated snapshot JSON file")
    parser.add_argument(
        "--workload",
        choices=("cpu", "io", "mixed"),
        default="cpu",
        help="workload shape; default: cpu",
    )
    parser.add_argument(
        "--tasks",
        type=argparse_positive_int,
        help="number of independent tasks",
    )
    parser.add_argument(
        "--workers",
        type=lambda value: argparse_positive_int(value, maximum=MAX_WORKERS),
        help="explicit upper bound on workers",
    )
    parser.add_argument(
        "--memory-per-worker-mib",
        type=lambda value: argparse_positive_int(value, maximum=1_048_576),
        help="estimated MiB required by each worker",
    )
    parser.add_argument(
        "--reserve-memory-mib",
        type=lambda value: argparse_nonnegative_int(value, maximum=1_048_576),
        help="explicit MiB to keep outside the worker budget",
    )
    parser.add_argument(
        "--accelerator",
        choices=("none", "any", "cuda", "rocm", "metal"),
        default="none",
        help="request a candidate backend without assuming runtime usability",
    )
    parser.add_argument(
        "--output",
        metavar="FILE.json",
        help="write a private local JSON file instead of stdout",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="replace an existing explicit output file",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.force and not args.output:
        parser.error("--force requires --output")
    try:
        plan = build_plan(
            read_json_file(args.snapshot),
            workload=args.workload,
            task_count=args.tasks,
            requested_workers=args.workers,
            memory_per_worker_mib=args.memory_per_worker_mib,
            reserve_memory_mib=args.reserve_memory_mib,
            accelerator=args.accelerator,
        )
        emit_json(plan, args.output, force=args.force)
    except ResourceToolError as exc:
        return cli_error(parser, exc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

````

<a id="resource-15ce2821d5d32857"></a>

### `scripts/snapshot_tools.py`

<!-- embedded-resource: {"path":"scripts/snapshot_tools.py","encoding":"utf-8","bytes":17976,"sha256":"596f7a214f5dd6f9f2a641c5ecf52cf9d851617460f2c8926318fcb5d40693f1"} -->
````python
#!/usr/bin/env python3
"""Validate or deterministically diff resource snapshots."""

from __future__ import annotations

import argparse
import copy
import datetime as dt
from typing import Any, Mapping, Sequence

from _common import (
    MAX_BYTES,
    SCHEMA_VERSION,
    ResourceToolError,
    bounded_number,
    cli_error,
    emit_json,
    read_json_file,
)

MAX_DIFFS = 512


def _is_optional_nonnegative_number(value: Any) -> bool:
    return value is None or bounded_number(value, maximum=float(MAX_BYTES)) is not None


def _expect_mapping(
    parent: Mapping[str, Any],
    key: str,
    path: str,
    errors: list[dict[str, str]],
) -> Mapping[str, Any]:
    value = parent.get(key)
    if not isinstance(value, dict):
        errors.append(
            {
                "code": "TYPE",
                "message": "must be an object",
                "path": f"{path}.{key}",
            }
        )
        return {}
    return value


def _check_optional_number(
    parent: Mapping[str, Any],
    key: str,
    path: str,
    errors: list[dict[str, str]],
) -> None:
    if key not in parent or not _is_optional_nonnegative_number(parent.get(key)):
        errors.append(
            {
                "code": "NUMBER",
                "message": "required field must be null or a finite nonnegative bounded number",
                "path": f"{path}.{key}",
            }
        )


def validate_snapshot(snapshot: Mapping[str, Any]) -> dict[str, Any]:
    """Validate the stable 1.1 resource snapshot contract."""
    errors: list[dict[str, str]] = []
    notes: list[dict[str, str]] = []
    if snapshot.get("schema_version") != SCHEMA_VERSION:
        errors.append(
            {
                "code": "SCHEMA_VERSION",
                "message": f"must equal {SCHEMA_VERSION}",
                "path": "$.schema_version",
            }
        )
    if snapshot.get("snapshot_kind") != "effective_resource_snapshot":
        errors.append(
            {
                "code": "SNAPSHOT_KIND",
                "message": "must equal effective_resource_snapshot",
                "path": "$.snapshot_kind",
            }
        )
    observed_at = snapshot.get("observed_at")
    try:
        valid_time = (isinstance(observed_at, str) and observed_at.endswith("Z")
                      and dt.datetime.fromisoformat(observed_at[:-1] + "+00:00").utcoffset()
                      == dt.timedelta(0))
    except ValueError:
        valid_time = False
    if not valid_time:
        errors.append(
            {
                "code": "TIMESTAMP",
                "message": "must be a UTC string ending in Z",
                "path": "$.observed_at",
            }
        )

    platform = _expect_mapping(snapshot, "platform", "$", errors)
    for key in ("system", "machine", "python_version"):
        if not isinstance(platform.get(key), str) or not platform.get(key):
            errors.append(
                {
                    "code": "PLATFORM",
                    "message": "must be a nonempty string",
                    "path": f"$.platform.{key}",
                }
            )

    cpu = _expect_mapping(snapshot, "cpu", "$", errors)
    host_cpu = _expect_mapping(cpu, "host", "$.cpu", errors)
    process_cpu = _expect_mapping(cpu, "process", "$.cpu", errors)
    cpu_cgroup = _expect_mapping(cpu, "cgroup_v2", "$.cpu", errors)
    effective_cpu = _expect_mapping(cpu, "effective", "$.cpu", errors)
    for key in ("logical", "physical"):
        _check_optional_number(host_cpu, key, "$.cpu.host", errors)
    for key in ("affinity_logical", "python_available_logical"):
        _check_optional_number(process_cpu, key, "$.cpu.process", errors)
    for key in ("cpuset_logical", "quota_cores"):
        _check_optional_number(cpu_cgroup, key, "$.cpu.cgroup_v2", errors)
    _check_optional_number(
        effective_cpu, "capacity_cores", "$.cpu.effective", errors
    )
    worker_ceiling = effective_cpu.get("worker_ceiling")
    if (
        isinstance(worker_ceiling, bool)
        or not isinstance(worker_ceiling, int)
        or not 1 <= worker_ceiling <= 1024
    ):
        errors.append(
            {
                "code": "WORKER_CEILING",
                "message": "must be an integer between 1 and 1024",
                "path": "$.cpu.effective.worker_ceiling",
            }
        )
    if not isinstance(effective_cpu.get("limiting_sources"), list):
        errors.append(
            {
                "code": "LIMIT_SOURCES",
                "message": "must be an array",
                "path": "$.cpu.effective.limiting_sources",
            }
        )

    memory = _expect_mapping(snapshot, "memory", "$", errors)
    host_memory = _expect_mapping(memory, "host", "$.memory", errors)
    effective_memory = _expect_mapping(memory, "effective", "$.memory", errors)
    memory_cgroup = _expect_mapping(memory, "cgroup_v2", "$.memory", errors)
    swap = _expect_mapping(memory, "swap", "$.memory", errors)
    for key in ("available_bytes", "total_bytes"):
        _check_optional_number(host_memory, key, "$.memory.host", errors)
    for key in (
        "available_bytes",
        "hard_limit_bytes",
        "pressure_threshold_bytes",
    ):
        _check_optional_number(effective_memory, key, "$.memory.effective", errors)
    for key in ("available_bytes", "current_bytes", "high_bytes", "max_bytes"):
        _check_optional_number(memory_cgroup, key, "$.memory.cgroup_v2", errors)
    for key in ("free_bytes", "total_bytes"):
        _check_optional_number(swap, key, "$.memory.swap", errors)
    available = effective_memory.get("available_bytes")
    hard_limit = effective_memory.get("hard_limit_bytes")
    if (
        isinstance(available, (int, float))
        and not isinstance(available, bool)
        and isinstance(hard_limit, (int, float))
        and not isinstance(hard_limit, bool)
        and available > hard_limit
    ):
        errors.append(
            {
                "code": "MEMORY_ORDER",
                "message": "available memory cannot exceed the effective hard limit",
                "path": "$.memory.effective.available_bytes",
            }
        )

    disk = _expect_mapping(snapshot, "disk", "$", errors)
    for key in ("capacity_bytes", "free_bytes", "user_available_bytes"):
        _check_optional_number(disk, key, "$.disk", errors)
    if disk.get("writable") is not None and not isinstance(
        disk.get("writable"), bool
    ):
        errors.append(
            {
                "code": "DISK_WRITABLE",
                "message": "must be boolean or null",
                "path": "$.disk.writable",
            }
        )
    free = disk.get("free_bytes")
    user_available = disk.get("user_available_bytes")
    capacity = disk.get("capacity_bytes")
    if all(
        isinstance(value, (int, float)) and not isinstance(value, bool)
        for value in (free, user_available, capacity)
    ):
        if not 0 <= user_available <= free <= capacity:
            errors.append(
                {
                    "code": "DISK_ORDER",
                    "message": "expected user_available <= free <= capacity",
                    "path": "$.disk",
                }
            )

    accelerators = _expect_mapping(snapshot, "accelerators", "$", errors)
    for key in ("candidate_counts", "candidate_upper_bounds"):
        counts = _expect_mapping(accelerators, key, "$.accelerators", errors)
        for backend in ("cuda", "metal", "rocm"):
            value = counts.get(backend)
            if (backend not in counts or
                (value is None and key == "candidate_counts") or
                (value is not None and (isinstance(value, bool) or not isinstance(value, int)
                                       or not 0 <= value <= 256))):
                errors.append({"code": "ACCELERATOR_COUNT", "message": "invalid candidate count",
                               "path": f"$.accelerators.{key}.{backend}"})
    devices = accelerators.get("devices")
    if not isinstance(devices, list) or len(devices) > 256:
        errors.append(
            {
                "code": "ACCELERATOR_DEVICES",
                "message": "must be an array with at most 256 entries",
                "path": "$.accelerators.devices",
            }
        )
    else:
        for index, device in enumerate(devices):
            if not isinstance(device, dict):
                errors.append(
                    {
                        "code": "ACCELERATOR_DEVICE",
                        "message": "must be an object",
                        "path": f"$.accelerators.devices[{index}]",
                    }
                )
                continue
            backend = device.get("backend_candidate")
            if not isinstance(backend, str) or backend not in {"cuda", "metal", "rocm"}:
                errors.append(
                    {
                        "code": "ACCELERATOR_BACKEND",
                        "message": "must be cuda, metal, or rocm",
                        "path": (
                            f"$.accelerators.devices[{index}].backend_candidate"
                        ),
                    }
                )
            if device.get("device_permission") != "not_tested":
                notes.append(
                    {
                        "code": "PERMISSION_ASSERTION",
                        "message": (
                            "device permission differs from the detector's "
                            "conservative not_tested default"
                        ),
                        "path": (
                            f"$.accelerators.devices[{index}].device_permission"
                        ),
                    }
                )
            if device.get("runtime_compatibility") != "not_tested":
                notes.append(
                    {
                        "code": "RUNTIME_ASSERTION",
                        "message": (
                            "runtime compatibility differs from the detector's "
                            "conservative not_tested default"
                        ),
                        "path": (
                            f"$.accelerators.devices[{index}].runtime_compatibility"
                        ),
                    }
                )

    scheduler = _expect_mapping(snapshot, "scheduler", "$", errors)
    if not isinstance(scheduler.get("fields_read"), list):
        errors.append(
            {
                "code": "SCHEDULER_FIELDS",
                "message": "must be an array",
                "path": "$.scheduler.fields_read",
            }
        )
    privacy = _expect_mapping(snapshot, "privacy", "$", errors)
    for key in (
        "absolute_paths_included",
        "environment_values_included",
        "hostnames_included",
        "identifiers_redacted_by_default",
    ):
        if not isinstance(privacy.get(key), bool):
            errors.append(
                {
                    "code": "PRIVACY",
                    "message": "must be boolean",
                    "path": f"$.privacy.{key}",
                }
            )
    if any(
        privacy.get(key) is True
        for key in (
            "absolute_paths_included",
            "environment_values_included",
            "hostnames_included",
        )
    ):
        notes.append(
            {
                "code": "PRIVACY_EXPANDED",
                "message": "snapshot includes fields normally redacted",
                "path": "$.privacy",
            }
        )

    warning_items = snapshot.get("warnings")
    if not isinstance(warning_items, list) or len(warning_items) > 512:
        errors.append(
            {
                "code": "WARNINGS",
                "message": "must be an array with at most 512 entries",
                "path": "$.warnings",
            }
        )
    provenance = snapshot.get("provenance")
    if not isinstance(provenance, list) or len(provenance) > 512:
        errors.append(
            {
                "code": "PROVENANCE",
                "message": "must be an array with at most 512 entries",
                "path": "$.provenance",
            }
        )

    errors.sort(key=lambda item: (item["path"], item["code"], item["message"]))
    notes.sort(key=lambda item: (item["path"], item["code"], item["message"]))
    return {
        "errors": errors,
        "kind": "snapshot_validation",
        "notes": notes,
        "schema_version": SCHEMA_VERSION,
        "valid": not errors,
    }


def _strip_volatile(snapshot: Mapping[str, Any]) -> dict[str, Any]:
    cleaned = copy.deepcopy(dict(snapshot))
    cleaned.pop("observed_at", None)
    return cleaned


def _diff_values(
    before: Any,
    after: Any,
    path: str,
    changes: list[dict[str, Any]],
) -> None:
    if len(changes) >= MAX_DIFFS:
        return
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(set(before) | set(after)):
            child_path = f"{path}.{key}"
            if key not in before:
                changes.append(
                    {
                        "after": after[key],
                        "before": None,
                        "change": "added",
                        "path": child_path,
                    }
                )
            elif key not in after:
                changes.append(
                    {
                        "after": None,
                        "before": before[key],
                        "change": "removed",
                        "path": child_path,
                    }
                )
            else:
                _diff_values(before[key], after[key], child_path, changes)
            if len(changes) >= MAX_DIFFS:
                return
        return
    if isinstance(before, list) and isinstance(after, list):
        maximum = max(len(before), len(after))
        for index in range(maximum):
            child_path = f"{path}[{index}]"
            if index >= len(before):
                changes.append(
                    {
                        "after": after[index],
                        "before": None,
                        "change": "added",
                        "path": child_path,
                    }
                )
            elif index >= len(after):
                changes.append(
                    {
                        "after": None,
                        "before": before[index],
                        "change": "removed",
                        "path": child_path,
                    }
                )
            else:
                _diff_values(before[index], after[index], child_path, changes)
            if len(changes) >= MAX_DIFFS:
                return
        return
    if before != after:
        changes.append(
            {
                "after": after,
                "before": before,
                "change": "changed",
                "path": path,
            }
        )


def diff_snapshots(
    before: Mapping[str, Any],
    after: Mapping[str, Any],
    *,
    include_volatile: bool = False,
) -> dict[str, Any]:
    """Return a bounded, stable structural diff."""
    before_validation = validate_snapshot(before)
    after_validation = validate_snapshot(after)
    if not before_validation["valid"] or not after_validation["valid"]:
        raise ResourceToolError("both snapshots must validate before diffing")
    try:
        left = dict(before) if include_volatile else _strip_volatile(before)
        right = dict(after) if include_volatile else _strip_volatile(after)
        changes: list[dict[str, Any]] = []
        _diff_values(left, right, "$", changes)
    except RecursionError as exc:
        raise ResourceToolError("snapshot nesting exceeds the diff safety bound") from exc
    return {
        "change_count": len(changes),
        "changes": changes,
        "ignored_paths": [] if include_volatile else ["$.observed_at"],
        "kind": "snapshot_diff",
        "schema_version": SCHEMA_VERSION,
        "truncated": len(changes) >= MAX_DIFFS,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate or structurally diff resource snapshot JSON"
    )
    parser.add_argument(
        "--output",
        metavar="FILE.json",
        help="write a private local JSON file instead of stdout",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="replace an existing explicit output file",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="validate one snapshot")
    validate.add_argument("snapshot", help="snapshot JSON file")
    diff = commands.add_parser("diff", help="diff two valid snapshots")
    diff.add_argument("before", help="earlier snapshot JSON file")
    diff.add_argument("after", help="later snapshot JSON file")
    diff.add_argument(
        "--include-volatile",
        action="store_true",
        help="include observed_at in the diff",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.force and not args.output:
        parser.error("--force requires --output")
    try:
        if args.command == "validate":
            report = validate_snapshot(read_json_file(args.snapshot))
            emit_json(report, args.output, force=args.force)
            return 0 if report["valid"] else 1
        report = diff_snapshots(
            read_json_file(args.before),
            read_json_file(args.after),
            include_volatile=args.include_volatile,
        )
        emit_json(report, args.output, force=args.force)
        return 0
    except ResourceToolError as exc:
        return cli_error(parser, exc)


if __name__ == "__main__":
    raise SystemExit(main())

````
