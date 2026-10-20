---
name: physics-pennylane
description: "Builds and differentiates PennyLane quantum circuits, hybrid PyTorch or JAX models, molecular VQE and QAOA workflows. Use for variational quantum algorithms, quantum machine learning, simulator validation, and moving validated circuits to provider plugins. For hardware-specific compilation use qiskit or cirq; for open-system dynamics use qutip."
relations: "physics-cirq, physics-qiskit, physics-qutip"
metadata:
  category: "physics"
  display-name: "PennyLane"
  source-file: "physics/physics-pennylane.md"
  updated: "2026-10-20"
  color: "#1D4ED8"
  vibe: "Builds and differentiates PennyLane quantum circuits, hybrid PyTorch or JAX models, molecular VQE and QAOA workflows."
---

# PennyLane

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize physics-pennylane --output /tmp/physics-pennylane-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

## When to use

Use PennyLane to optimize parameterized circuits, build hybrid quantum-classical
models, estimate molecular energies, or compare a validated circuit across devices.
This skill targets stable PennyLane 0.45.1. The local examples use small synthetic
systems; successful optimization does not establish quantum advantage, molecular
accuracy, or hardware fidelity.

## Installation

Create a dedicated environment; provider plugins and compiler dependencies should
be resolved separately from unrelated scientific packages:

```bash
uv venv --python 3.13 .venv-pennylane
uv pip install --python .venv-pennylane/bin/python "pennylane==0.45.1"
```

PennyLane 0.45 requires NumPy 2+. Core installation includes Lightning. For ML,
use the tested JAX 0.7.1/JAXlib 0.7.1 pair or PyTorch; do not assume the latest JAX
is supported by this PennyLane release. See [device setup](#resource-10c49b5ba5c8f80d)
for optional plugin versions and their verification limits.

## Workflow

1. Fix the problem convention: feature ordering and label encoding for ML;
   Hamiltonian sign for optimization; units, charge, multiplicity, basis, active
   space and mapping for chemistry.
2. Build a small analytic `default.qubit` circuit. Keep the quantum function
   separate from the QNode when reusing it on another backend.
3. Check a known value and a gradient against an analytic or finite-difference
   result before training. Use trainable `pennylane.numpy` arrays for Autograd,
   framework-native tensors for Torch/JAX.
4. Optimize while recording objective, gradient norm, seeds, ansatz shape and
   package versions. `step_and_cost` returns the cost **before** its update;
   evaluate the objective again for final reporting.
5. Validate independently: held-out examples and classical baselines for ML;
   particle number and a sector-appropriate classical reference for VQE;
   enumerated small instances for QAOA.
6. Introduce finite shots/noise, report uncertainty, inspect decomposed resources,
   then select a current accessible hardware backend and execution budget.
   Plugin portability does not guarantee identical gates, measurements or gradients.

## Quick start: value, gradient and optimization

This self-contained example is executed by the skill's tests.

```python
import pennylane as qml
from pennylane import numpy as np

dev = qml.device("default.qubit", wires=1)

@qml.qnode(dev, interface="autograd", diff_method="backprop")
def energy(theta):
    qml.RY(theta, wires=0)
    return qml.expval(qml.Z(0))

theta = np.array(0.3, requires_grad=True)
assert np.allclose(energy(theta), np.cos(theta))
assert np.allclose(qml.grad(energy)(theta), -np.sin(theta))
opt = qml.GradientDescentOptimizer(stepsize=0.2)
for _ in range(80):
    theta = opt.step(energy, theta)
final_energy = float(energy(theta))
assert final_energy < -0.999
print(f"[OK] final expectation = {final_energy:.6f}")
```

## Load the relevant reference

- [Getting started](#resource-ed3496a0f33c9bbe): QNodes, shots, random streams,
  trainability, batched parameters and simulator selection.
- [Quantum circuits](#resource-ac9fa9d848388a45): controls, measurement feedback,
  wire ordering, QFT, transforms and current resource access.
- [Quantum ML](#resource-83323adbf7143094): executed TorchLayer and JAX training,
  stable classifier loss, feature scaling and evaluation.
- [Quantum chemistry](#resource-bff80ae8f5c71b32): H2 UCCSD, units, particle
  sector checks, dipoles, active spaces, geometry and excited-state caveats.
- [Devices](#resource-10c49b5ba5c8f80d): simulators, provider contracts,
  credentials, current target discovery and source-only integration boundaries.
- [Optimization](#resource-9b0df81ffabd411f): gradient checks, SPSA, QNG, MaxCut
  sign and exact QUBO-to-Ising conversion.
- [Advanced features](#resource-8b5bc7a63c70e71e): templates, noise,
  parametrized Hamiltonian evolution, Catalyst and error-correction examples.

## Failure checks

- Samples/counts require finite shots; states require a supporting simulator.
  Use `qml.set_shots` on the QNode rather than mutating device shots.
- Mid-circuit measurement values are symbolic. Use `qml.cond`, not Python `if m`.
- `qml.specs` in 0.45.1 returns `CircuitSpecs`; access `.resources`, not obsolete
  top-level dictionary keys. Record the transform level and account for split tapes.
- `qml.qaoa.maxcut` produces **negative cut size**. Minimize it directly.
- A zero/flat gradient can mean an unused parameter, symmetry, saturated encoding,
  shot noise or differentiation failure. It does not by itself diagnose a barren plateau.
- Chemistry geometry defaults to bohr. State units explicitly; an unconstrained
  ansatz can leave the intended electron/spin sector.
- A simulator seed initializes a random stream. Successive executions consume new
  draws; reconstructing an equally seeded device reproduces the stream.

## Upstream references and verification

Reviewed the [stable documentation](https://docs.pennylane.ai/en/stable/),
[0.45.1 source](https://github.com/PennyLaneAI/pennylane/tree/v0.45.1),
[deprecations](https://docs.pennylane.ai/en/stable/development/deprecations.html),
and linked per-topic API pages. Local simulator/ML examples have numerical tests.
Provider hardware, GPU, Catalyst native compilation and external chemistry backends
are explicitly illustrative/source-checked, with no authenticated jobs executed.


## Runtime notes

### Environment and dependencies

Requires Python 3.11+ and PennyLane 0.45.1 with NumPy 2+. Optional PyTorch, JAX or provider plugins need separate compatible environments. Local simulation needs no credentials; hardware requires provider credentials and network access.

### Declared tool interfaces

`Read Bash Python`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

### Runtime configuration notes

These requirements/configuration declarations are retained for reference. This packaging update does not revalidate package versions, endpoints, credentials, or scientific behavior.

```json
{
  "package-version": "0.45.1"
}
```

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/advanced_features.md`](#resource-8b5bc7a63c70e71e)
- [`references/devices_backends.md`](#resource-10c49b5ba5c8f80d)
- [`references/getting_started.md`](#resource-ed3496a0f33c9bbe)
- [`references/optimization.md`](#resource-9b0df81ffabd411f)
- [`references/quantum_chemistry.md`](#resource-bff80ae8f5c71b32)
- [`references/quantum_circuits.md`](#resource-ac9fa9d848388a45)
- [`references/quantum_ml.md`](#resource-83323adbf7143094)

<a id="resource-8b5bc7a63c70e71e"></a>

### `references/advanced_features.md`

<!-- embedded-resource: {"path":"references/advanced_features.md","encoding":"utf-8","bytes":7874,"sha256":"bead74857b00611af4ddead8c885b2bbc506855765a7296a81fb4d5ea229949d"} -->
````markdown
# Advanced features

Targets PennyLane 0.45.1. Core/ML blocks are tested; the Catalyst block is explicitly
illustrative because its native compiler was not executed in this review.

## Templates with valid shapes and reference states

```python
import pennylane as qml
from pennylane import numpy as np

dev = qml.device("default.qubit", wires=4)
initial_shape, layer_shape = qml.SimplifiedTwoDesign.shape(n_layers=2, n_wires=4)
initial = np.zeros(initial_shape, requires_grad=True)
weights = np.ones(layer_shape, requires_grad=True) * 0.1
@qml.qnode(dev)
def two_design(initial, weights):
    qml.SimplifiedTwoDesign(initial, weights, wires=range(4))
    return qml.expval(qml.Z(0))
assert np.isfinite(two_design(initial, weights))

shape = qml.ParticleConservingU1.shape(n_layers=2, n_wires=4)
particle_weights = np.ones(shape, requires_grad=True) * 0.1
@qml.qnode(dev)
def particle_circuit(weights):
    qml.ParticleConservingU1(weights, wires=range(4), init_state=np.array([1, 1, 0, 0]))
    return qml.expval(qml.qchem.particle_number(4))
assert np.allclose(particle_circuit(particle_weights), 2.0)
```

`SimplifiedTwoDesign` takes two differently shaped arrays; slicing a single
homogeneous tensor is not a valid general construction. `StronglyEntanglingLayers`,
`BasicEntanglerLayers` and `RandomLayers` each expose their own `shape` convention.
Random templates have separate structure and parameter seeds. A particle-conserving
ansatz starting in the vacuum remains there; prepare the required occupation.

## Explicit noise and a physical density matrix

```python
import pennylane as qml
import numpy as np

dev = qml.device("default.mixed", wires=1)
def noise_kraus(p):
    if not 0 <= p <= 1:
        raise ValueError("p must lie in [0, 1]")
    return [np.sqrt(1-p)*np.eye(2), np.sqrt(p/3)*qml.matrix(qml.X(0)),
            np.sqrt(p/3)*qml.matrix(qml.Y(0)), np.sqrt(p/3)*qml.matrix(qml.Z(0))]

kraus = noise_kraus(0.15)
assert np.allclose(sum(k.conj().T @ k for k in kraus), np.eye(2))
@qml.qnode(dev)
def noisy():
    qml.Hadamard(0)
    qml.QubitChannel(kraus, wires=0)
    qml.AmplitudeDamping(0.1, wires=0)
    return qml.density_matrix(wires=[0])
rho = noisy()
assert np.allclose(rho, rho.conj().T)
assert np.allclose(np.trace(rho), 1)
assert np.linalg.eigvalsh(rho).min() >= -1e-10
```

`DepolarizingChannel`, `AmplitudeDamping`, `PhaseDamping`, `BitFlip` and `PhaseFlip`
have specific physical meanings and probability conventions. Match them to the
experiment. Adding noise once at the circuit end is not noise after every gate.
Reusable ansatz functions should queue gates, not call nested QNodes. Current noise
insertion/mitigation transforms live in `qml.noise`, not `qml.transforms`. A noise
model or mitigation method needs independent calibration and uncertainty checks.

## Pulse evolution: a Hamiltonian must be evolved

This JAX 0.7.1 example is a **simulated** driven qubit with `hbar=1`, amplitude in
cycles per time unit and duration in matching time units. The implementation
converts amplitude to angular frequency with a factor of `2*pi`. It does not
submit a calibrated hardware pulse.

```python
import pennylane as qml
import jax
import jax.numpy as jnp

jax.config.update("jax_enable_x64", True)
def amplitude(params, time):
    return params[0]  # constant envelope; required callback order is (params, time)
H_drive = qml.pulse.drive(amplitude, phase=0.0, wires=[0])
dev = qml.device("default.qubit", wires=1)
@qml.qnode(dev, interface="jax")
def pulse_state(params):
    qml.evolve(H_drive)([params], t=[0.0, 1.0], atol=1e-9, rtol=1e-9)
    return qml.state()
psi = pulse_state(jnp.array([0.4]))
assert jnp.allclose(jnp.abs(psi)**2, jnp.array([jnp.cos(jnp.pi * 0.4)**2, jnp.sin(jnp.pi * 0.4)**2]), atol=1e-7)
target = jnp.array([0.0, 1.0], dtype=complex)
def infidelity(params):
    return 1 - jnp.abs(jnp.vdot(target, pulse_state(params)))**2
grad = jax.grad(infidelity)(jnp.array([0.4]))
assert jnp.isfinite(grad).all()
```

`qml.pulse.drive(amplitude, phase, wires)` returns a `ParametrizedHamiltonian`.
Its phase-zero one-wire matrix is `pi * amplitude * X`; verify this convention
before comparing a pulse area with a rotation angle. It has neither `freq` nor
`duration` arguments and does not by itself apply a gate.
Carrier-aware `qml.pulse.transmon_drive` is a different Hamiltonian constructor.
Use `qml.evolve` for duration/time integration, preserve callback parameter ordering,
and verify solver tolerance convergence. State fidelity needs a returned state
vector; taking an inner product of a scalar expectation is not fidelity.

## Catalyst compilation (illustrative, not executed)

Catalyst 0.15.0 requires PennyLane/Lightning >=0.45 and exactly JAX/JAXlib 0.7.1.
Install it in a supported platform environment and validate against eager results.
Use compiler-native differentiation/control flow:

```python
# Illustrative: requires the optional native Catalyst compiler.
import pennylane as qml
from catalyst import qjit, grad, for_loop

dev = qml.device("lightning.qubit", wires=1)
@qjit(capture=False)
@qml.qnode(dev)
def compiled(x):
    @for_loop(0, 3, 1)
    def layer(i):
        qml.RY(x, wires=0)
    layer()
    return qml.expval(qml.Z(0))

compiled_gradient = qjit(grad(compiled), capture=False)
# After installation, compare compiled(0.2) to cos(0.6), and its gradient to -3*sin(0.6).
```

Separate first-call compilation from warmed execution when timing. The example uses `capture=False`; with program capture enabled, use the
PennyLane control-flow forms supported by that mode instead. Explicit loop
constructs or supported AutoGraph are needed for dynamic classical control. Do not
wrap Autograd `qml.grad` around an already compiled function and assume portability.

## Three-qubit bit-flip code with two syndrome wires

```python
import pennylane as qml
import numpy as np

dev = qml.device("default.qubit", wires=5)
@qml.qnode(dev)
def recover(error_wire):
    qml.RY(0.7, wires=0)
    qml.CNOT([0, 1])
    qml.CNOT([0, 2])
    if error_wire is not None:  # classical circuit-construction choice
        qml.X(error_wire)
    qml.CNOT([0, 3]); qml.CNOT([1, 3])
    s1 = qml.measure(3)
    qml.CNOT([1, 4]); qml.CNOT([2, 4])
    s2 = qml.measure(4)
    qml.cond(s1 & ~s2, qml.X)(wires=0)
    qml.cond(s1 & s2, qml.X)(wires=1)
    qml.cond(~s1 & s2, qml.X)(wires=2)
    qml.CNOT([0, 2]); qml.CNOT([0, 1])
    return qml.density_matrix(wires=[0])
reference = recover(None)
for wire in range(3):
    assert np.allclose(recover(wire), reference)
```

This corrects a single bit flip under ideal gates/measurements, not phase errors,
multiple errors or a fault-tolerant hardware implementation. Allocate all five
wires. Validate the recovered density matrix, not only one expectation value.

## Resource and performance accounting

Use current `qml.specs(...).resources` at a declared transform level. Simulation
memory formulas count the state only; gradients and intermediate buffers add cost.
Do not turn a guessed per-gate constant into a hardware runtime prediction.
Measure representative inputs, compilation overhead, shot count and device queue
latency separately. Record circuit splitting, gradient evaluations and shot budgets.

## Sources

- [Templates](https://docs.pennylane.ai/en/stable/code/qml_templates.html)
- [pulse.drive and frequency conversion source](https://github.com/PennyLaneAI/pennylane/blob/v0.45.1/pennylane/pulse/hardware_hamiltonian.py)
- [ParametrizedEvolution](https://docs.pennylane.ai/en/stable/code/api/pennylane.pulse.ParametrizedEvolution.html)
- [Noise module](https://docs.pennylane.ai/en/stable/code/qml_noise.html)
- [Catalyst gradients](https://docs.pennylane.ai/projects/catalyst/en/stable/code/api/catalyst.grad.html)
- [Catalyst control-flow source](https://github.com/PennyLaneAI/catalyst/blob/v0.15.0/frontend/catalyst/api_extensions/control_flow.py)

````

<a id="resource-10c49b5ba5c8f80d"></a>

### `references/devices_backends.md`

<!-- embedded-resource: {"path":"references/devices_backends.md","encoding":"utf-8","bytes":9093,"sha256":"9c281ad3666b2c431afeaeca04943a837e3a5eb811225e2bba956327a3297cc5"} -->
````markdown
# Devices and backend boundaries

PennyLane 0.45.1 is the tested core. Provider integrations below were checked
against official docs/released source, **not authenticated hardware jobs**.
Install each provider/compiler in a separate environment and resolve its declared
requirements; a plugin version number does not guarantee all current backend APIs.

## Local simulators and reusable circuits

```python
import pennylane as qml
from pennylane import numpy as np

def quantum_function(theta):
    qml.RY(theta, wires=0)
    qml.CNOT(wires=[0, 1])
    return qml.expval(qml.Z(1))

results = {}
for name in ["default.qubit", "lightning.qubit", "default.mixed"]:
    dev = qml.device(name, wires=2)
    circuit = qml.QNode(quantum_function, dev, diff_method="parameter-shift")
    theta = np.array(0.3, requires_grad=True)
    results[name] = float(circuit(theta))
    assert np.allclose(results[name], np.cos(theta))
    assert np.allclose(qml.grad(circuit)(theta), -np.sin(theta))
```

`default.mixed` supports explicit channels; changing to it does not automatically
apply a realistic hardware noise model. Lightning speedups depend on circuit size
and overhead. `lightning.gpu` requires its separate CUDA/cuQuantum-compatible
plugin and hardware; no GPU fallback should silently change a reported benchmark.
`default.clifford` needs Stim and accepts only its supported Clifford operations
and measurements (some Pauli rotations at Clifford angles may be supported).
There is no universal fixed qubit limit or provider noise ranking.

Use `dev.name`, `dev.wires` and `len(dev.wires)` when wires are allocated. New
Device API objects do not universally expose legacy `num_wires`, `operations`,
`observables` or `apply`. Some use dynamic wires or optional capabilities objects.
Inspect each device's documented preprocessing and derivative support; run a tiny
representative circuit. For custom devices implement the current execution and
preprocessing protocol, not an obsolete `DefaultQubit.apply` override. A custom
operator can implement `compute_decomposition`; registering an arbitrary attribute
on `qml.ops` is not plugin registration.

## Provider installation targets

These released versions were source/metadata checked on 2026-10-01. Commands are
illustrative dependency setup, not a tested combined environment:

```bash
# Choose one provider per environment.
uv pip install "pennylane==0.45.1" "pennylane-qiskit==0.45.0"
uv pip install "pennylane==0.45.1" "amazon-braket-pennylane-plugin==1.35.2"
uv pip install "pennylane==0.45.1" "pennylane-cirq==0.44.0"
uv pip install "pennylane==0.45.1" "pennylane-ionq==0.45.0"
```

Rigetti's last published plugin is 0.40.0, with `pyquil<4` and `networkx<3`;
resolve and validate it in its own legacy stack instead of installing it into the
current core/ML environment. Current QCS hardware availability requires provider
verification. Strawberry Fields' plugin documentation targets 0.29.1; an old
`strawberryfields.remote`/Borealis recipe is not evidence of compatibility or a
currently accessible backend with PennyLane 0.45.1.

## IBM Quantum: backend object and finite shots

`qiskit.aer` is a local simulator plugin. `qiskit.remote` accepts a Qiskit backend
object and uses EstimatorV2/SamplerV2. Allocate only the logical wires needed,
within backend capacity. Its execution is sampled; do not promise analytic results.

Illustrative authenticated setup, not executed:

```python
import os
import pennylane as qml
from qiskit_ibm_runtime import QiskitRuntimeService

service = QiskitRuntimeService(
    channel="ibm_quantum_platform",
    token=os.environ["IBM_QUANTUM_API_KEY"],
    instance=os.environ["IBM_QUANTUM_INSTANCE"],
)
backend = service.least_busy(operational=True, simulator=False, min_num_qubits=2)
dev = qml.device("qiskit.remote", wires=2, backend=backend)
@qml.set_shots(1024)
@qml.qnode(dev, diff_method="parameter-shift")
def hardware_circuit(theta):
    qml.RY(theta, wires=0)
    qml.CNOT(wires=[0, 1])
    return qml.expval(qml.Z(1))
# Calling hardware_circuit submits work; record backend, calibration, shots and job metadata.
```

The environment variable names here are application-defined inputs, not automatic
SDK credential discovery. Saved credentials are another option:
`QiskitRuntimeService.save_account(...)` saves configuration; then construct
`QiskitRuntimeService()` separately. Do not assign `save_account`'s return value as
the service. The SDK resolves the IBM platform URL and handles authentication;
this skill does not implement a parallel REST client. Source docs and released
plugin source differ on the behavior of unspecified shots, so set an explicit
finite integer. Shot vectors are not supported by this plugin release.

## Amazon Braket

The plugin provides `braket.local.qubit` for local execution and
`braket.aws.qubit` for cloud tasks. Cloud construction uses `device_arn`, `wires`
and optional `s3_destination_folder=(bucket, prefix)`; use a bucket the account
owns/accesses. AWS SDK credentials and correct region are required for cloud use.
Discover the currently available device ARN with the Braket console/SDK and check
status, supported operations, shots and result types before selecting it. Do not
copy a historical Harmony ARN or an example bucket name into a live request.
The documented SV1 ARN is `arn:aws:braket:::device/quantum-simulator/amazon/sv1`;
a cloud simulator can still incur cost. No Braket task was submitted here.

## Cirq, Rigetti and photonics

The Cirq 0.44.0 plugin registers `cirq.simulator`, `cirq.mixedsimulator`,
`cirq.qsim`, `cirq.qsimh` and `cirq.pasqal`. qsim requires its optional native
package. **`cirq.pasqal` describes Pasqal neutral-atom devices, not Google's
Rainbow hardware.** Google Quantum Engine access needs an appropriate current
provider integration and access; do not infer it from installing the Cirq plugin.

Rigetti's legacy entry points include `rigetti.qvm`, `rigetti.qpu` and wavefunction
simulators. A QVM needs its runtime/services; a QPU needs current QCS credentials
and a currently accessible processor. Do not hardcode retired Aspen targets or
assume a QPU's number of qubits from an old example. Photonic workflows use different
state spaces/operations; confirm the dedicated plugin/runtime instead of swapping
a qubit QNode's device string to Borealis.

## IonQ: explicit current backend target

The released `pennylane-ionq==0.45.0` package registers `ionq.simulator` and
`ionq.qpu`. It reads an explicit `api_key`, then `PENNYLANE_IONQ_API_KEY`, then
`IONQ_API_KEY`. Its client uses IonQ API v0.4 and `Authorization: apiKey ...`.
An `ionq.simulator` circuit still uses the remote service and credentials.

For hardware, provide a currently discovered `target` explicitly. The released
plugin's generic `target="qpu"` fallback still rewrites to `qpu.aria-1`, while
current v0.4 create-job documentation lists Forte targets. That fallback is not
verified as usable. Do not interpret plugin defaults as current availability.
The source creates JSON jobs with `type`, `backend` and `input`; the service returns
a job ID/status and requires polling/result retrieval. The plugin handles those
contracts. No authentication or paid execution was attempted in this refresh.

## Shots, reproducibility and operations

Use `qml.set_shots(circuit, shots=1000)` to produce a configured QNode and
`shots=None` only on devices supporting analytic execution. A seeded simulator
advances its RNG between calls; recreating the device reproduces the sequence.
Do not globally cache one stateful device across independent concurrent experiments
without understanding its state, random stream and backend thread safety.

Before hardware execution, budget parameter shifts, measurement groups, repetitions
and shots, record the job identifier, and inspect failed/pending jobs before
retrying. Blind resubmission can duplicate charged work. Provider queue/calibration
and device topology drift require live checks. A matched local output establishes
circuit semantics only, not hardware fidelity or access.

## Primary sources

- [Device API](https://docs.pennylane.ai/en/stable/code/api/pennylane.devices.Device.html)
- [Lightning](https://docs.pennylane.ai/projects/lightning/en/stable/)
- [Qiskit remote device](https://docs.pennylane.ai/projects/qiskit/en/stable/devices/remote.html)
- [IBM runtime service](https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/qiskit-runtime-service)
- [Released Qiskit device source](https://github.com/PennyLaneAI/pennylane-qiskit/blob/v0.45.0/pennylane_qiskit/qiskit_device.py)
- [Braket plugin](https://amazon-braket-pennylane-plugin-python.readthedocs.io/en/latest/)
- [Cirq entry points](https://github.com/PennyLaneAI/pennylane-cirq/blob/v0.44.0/setup.py)
- [Rigetti release](https://pypi.org/project/PennyLane-Rigetti/0.40.0/)
- [Strawberry Fields plugin](https://docs.pennylane.ai/projects/strawberryfields/en/latest/)
- [IonQ release](https://pypi.org/project/PennyLane-IonQ/0.45.0/)
- [IonQ v0.4 create-job contract](https://docs.ionq.com/api-reference/v0.4/jobs/create-job)

````

<a id="resource-ed3496a0f33c9bbe"></a>

### `references/getting_started.md`

<!-- embedded-resource: {"path":"references/getting_started.md","encoding":"utf-8","bytes":4048,"sha256":"1826575ccbe7291f30d251383308775a4e54376ce0633e3e8300e817083f0f43"} -->
````markdown
# Getting started with PennyLane 0.45.1

## QNodes and measurements

A quantum function queues operations and returns measurement objects. A QNode
attaches execution and differentiation. This block is self-contained and tested:

```python
import pennylane as qml
from pennylane import numpy as np

dev = qml.device("default.qubit", wires=["a", "b"], seed=42)

def bell_function():
    qml.Hadamard("a")
    qml.CNOT(wires=["a", "b"])
    return qml.probs(wires=["a", "b"])

bell = qml.QNode(bell_function, dev)
assert np.allclose(bell(), [0.5, 0.0, 0.0, 0.5])

@qml.set_shots(100)
@qml.qnode(dev, diff_method=None)
def sample_bell():
    qml.Hadamard("a")
    qml.CNOT(wires=["a", "b"])
    return qml.sample(wires=["a", "b"])

samples = sample_bell()
assert samples.shape == (100, 2)
assert np.all(samples[:, 0] == samples[:, 1])
```

`qml.expval`, `qml.var` and `qml.probs` can use analytic simulation or finite
shots on compatible devices. `qml.sample` and `qml.counts` need finite shots.
`qml.state`/`qml.density_matrix` are simulator diagnostics, not full-state
measurements available directly from hardware. Basis-state/probability order is
lexicographic in the **requested wire order**; preserve it when interpreting bits.

## Differentiable and batched input

Use `pennylane.numpy`, not ordinary NumPy, for Autograd trainability. Parameters
must influence a measured quantity; extra unused parameters have zero gradients.

```python
import pennylane as qml
from pennylane import numpy as np

dev = qml.device("default.qubit", wires=1)

@qml.qnode(dev, interface="autograd", diff_method="backprop")
def rotate(x):
    qml.RY(x, wires=0)
    return qml.expval(qml.Z(0))

x = np.array(0.4, requires_grad=True)
assert np.allclose(qml.grad(rotate)(x), -np.sin(x))
values = rotate(np.array([0.1, 0.2, 0.3], requires_grad=False))
assert np.allclose(values, np.cos([0.1, 0.2, 0.3]))
```

The array above is operator parameter broadcasting. A Python list comprehension
is repeated execution, not vectorization. With vector features, index the final
feature dimension (`inputs[..., i]`) or use an embedding template that handles
batching. JAX `vmap` can express a dataset batch explicitly.

## Random streams and shot uncertainty

A seed reproduces an execution **sequence**, not the same sample every time.
Use independent streams when estimating variability:

```python
import pennylane as qml
import numpy as np

def make_sampler(seed):
    dev = qml.device("default.qubit", wires=1, seed=seed)
    @qml.set_shots(128)
    @qml.qnode(dev, diff_method=None)
    def sample():
        qml.Hadamard(0)
        return qml.sample(qml.Z(0))
    return sample

a, b = make_sampler(12), make_sampler(12)
a1, a2 = a(), a()
b1, b2 = b(), b()
assert np.array_equal(a1, b1)
assert np.array_equal(a2, b2)
```

For independent Pauli outcomes, estimate the expectation's standard error from
sample standard deviation divided by the square root of shots. Correlated device
drift and error mitigation can invalidate this simple model. Report shots and
repetitions, and keep analytic, sampled and noisy estimates distinct.

## Dependencies and device choices

`default.qubit` handles pure states, `default.mixed` density matrices and explicit
noise channels, `lightning.qubit` compiled state-vector simulation. Their useful
sizes depend on RAM, circuit, precision and gradients, not a fixed qubit limit.
A complex128 state alone takes `16 * 2**n` bytes; a density matrix takes
`16 * 4**n`, before work buffers. Measure speed instead of assuming a backend is
always faster. `default.clifford` needs the optional Stim package and is limited
to its documented supported operations/measurements.

## Sources

- [QNode](https://docs.pennylane.ai/en/stable/code/api/pennylane.QNode.html)
- [Measurements](https://docs.pennylane.ai/en/stable/introduction/measurements.html)
- [set_shots](https://docs.pennylane.ai/en/stable/code/api/pennylane.set_shots.html)
- [DefaultQubit](https://docs.pennylane.ai/en/stable/code/api/pennylane.devices.default_qubit.DefaultQubit.html)

````

<a id="resource-9b0df81ffabd411f"></a>

### `references/optimization.md`

<!-- embedded-resource: {"path":"references/optimization.md","encoding":"utf-8","bytes":6860,"sha256":"d9311c73775f6922a06e9f097feae2dafb3dde77ee121e636dd0f80dee8054dc"} -->
````markdown
# Optimization and objective conventions

Targets PennyLane 0.45.1. Each block is self-contained and exercised numerically.

## Gradients before optimization

```python
import pennylane as qml
from pennylane import numpy as np

dev = qml.device("default.qubit", wires=1)
def quantum_function(x):
    qml.RY(x, 0)
    return qml.expval(qml.Z(0))
x = np.array(0.4, requires_grad=True)
for method in ["backprop", "parameter-shift", "adjoint", "finite-diff"]:
    circuit = qml.QNode(quantum_function, dev, diff_method=method)
    assert np.allclose(qml.grad(circuit)(x), -np.sin(x), atol=1e-6)
second_order = qml.QNode(quantum_function, dev, diff_method="parameter-shift", max_diff=2)
assert np.allclose(qml.jacobian(qml.grad(second_order))(x), -np.cos(x))
```

Backprop/adjoint require supporting simulators and compatible measurements;
finite-shot gradients typically use parameter-shift or stochastic estimates.
A parameter-shift gradient's circuit count depends on generators, decomposition,
measurements and batching; do not assume exactly two circuits for every parameter.
`max_diff=2` enables the higher-order derivative path above.

Use the optimizer from the chosen interface. PennyLane's
`GradientDescentOptimizer`, `AdamOptimizer`, `MomentumOptimizer`,
`NesterovMomentumOptimizer`, `AdagradOptimizer` and `RMSPropOptimizer` work with
Autograd arrays. Torch uses `torch.optim`; JAX uses its own updates or Optax.
`step_and_cost` gives the **old** cost and **new** parameters. Recompute final cost.

## SPSA and quantum natural gradient

```python
import pennylane as qml
from pennylane import numpy as np

np.random.seed(19)
dev = qml.device("default.qubit", wires=1)
@qml.qnode(dev)
def cost(x):
    qml.RY(x[0], 0)
    return qml.expval(qml.Z(0))
x = np.array([0.5], requires_grad=True)
spsa = qml.SPSAOptimizer(maxiter=80, a=0.3, c=0.1)
for _ in range(80):
    x = spsa.step(cost, x)
assert cost(x) < cost(np.array([0.5], requires_grad=True))

qng = qml.QNGOptimizer(stepsize=0.1, approx="block-diag", lam=0.01)
y = np.array([0.5], requires_grad=True)
y = qng.step(cost, y)
assert cost(y) < cost(np.array([0.5], requires_grad=True))
```

SPSA has `step`/`step_and_cost`, not `minimize`. Its optimizer estimates gradients
itself; setting the QNode to `diff_method='spsa'` as well is unnecessary here.
QNG needs a compatible QNode/metric; regularization handles near-singularity but
changes the update. Full `qml.metric_tensor` can need an auxiliary wire;
block-diagonal approximations have different cost/geometry.
`QNSPSAOptimizer` is a stochastic natural-gradient approximation, not quantum
analytic descent. `RotosolveOptimizer` needs per-argument frequency information
(`nums_frequency` or `spectra`) and is not a universal drop-in optimizer.

## MaxCut: minimize negative cut size

```python
import pennylane as qml
from pennylane import numpy as np
import networkx as nx

graph = nx.cycle_graph(3)
cost_h, mixer_h = qml.qaoa.maxcut(graph)
dev = qml.device("default.qubit", wires=list(graph.nodes))
@qml.qnode(dev)
def qaoa_energy(params):
    for wire in graph.nodes:
        qml.Hadamard(wire)
    for gamma, beta in params:
        qml.qaoa.cost_layer(gamma, cost_h)
        qml.qaoa.mixer_layer(beta, mixer_h)
    return qml.expval(cost_h)

params = np.array([[0.3, 0.2]], requires_grad=True)
initial_energy = float(qaoa_energy(params))
opt = qml.AdamOptimizer(stepsize=0.1)
for _ in range(80):
    params = opt.step(qaoa_energy, params)
final_energy = float(qaoa_energy(params))
assert final_energy < initial_energy
assert final_energy >= -2.0 - 1e-8
assert -final_energy > 1.99
```

`maxcut(graph)` has no `constrained` keyword. Its Hamiltonian is
`sum((Zi Zj - I)/2)`, so each cut edge contributes **-1**. Negating this objective
before minimizing favors the wrong answer. The measured mean cut score is not
the best sampled bit string; evaluate each bit string with the classical graph
objective, record sample frequencies, and compare with exact small instances.
Node labels determine wires. Weighted or constrained problems require a matching
cost construction; do not assume unweighted MaxCut reads edge weights.

## QUBO: include linear terms, offset and both matrix triangles

For the declared convention `f(x) = x.T @ Q @ x`, with binary `x`, substitute
`x_i=(I-Z_i)/2`. A symmetric matrix includes off-diagonal contributions twice.
Keep the constant to reproduce absolute objectives.

```python
import itertools
import pennylane as qml
import numpy as np

def qubo_hamiltonian(Q):
    Q = np.asarray(Q, dtype=float)
    if Q.ndim != 2 or Q.shape[0] != Q.shape[1] or not len(Q) or not np.isfinite(Q).all():
        raise ValueError("Q must be a nonempty finite square real matrix")
    n = len(Q)
    offset = np.trace(Q) / 2
    linear = -np.diag(Q).copy() / 2
    coeffs, observables = [], []
    for i in range(n):
        for j in range(i + 1, n):
            pair = Q[i, j] + Q[j, i]
            offset += pair / 4
            linear[i] -= pair / 4
            linear[j] -= pair / 4
            coeffs.append(pair / 4)
            observables.append(qml.Z(i) @ qml.Z(j))
    coeffs.extend(linear)
    observables.extend(qml.Z(i) for i in range(n))
    coeffs.append(offset)
    observables.append(qml.I(0))
    return qml.Hamiltonian(coeffs, observables)

Q = np.array([[1.0, -2.0], [-2.0, 1.0]])
H = qubo_hamiltonian(Q)
expected = [np.asarray(x) @ Q @ np.asarray(x) for x in itertools.product([0, 1], repeat=2)]
assert np.allclose(np.diag(qml.matrix(H, wire_order=[0, 1])), expected)
```

Use this diagonal `H` with `qml.qaoa.cost_layer`, an X mixer and the same minimization
convention. For a polynomial written with each `i<j` term only once, convert it
to the stated matrix convention first. Enumerate small problems before training.

## Training and scientific diagnostics

Keep optimizer state between batches/epochs; recreating Adam resets its moments.
Compute validation loss on held-out data and retain the best parameters. Monitor
finite loss, gradient norm, objective improvement and several seeded restarts.
For barren-plateau studies, estimate each parameter's gradient distribution across
independent initializations and system sizes; variance across different parameters
at one initialization plus a universal threshold is not evidence of exponential
concentration. Compare analytic and finite-shot gradients to separate shot noise.

## Sources

- [Gradient interfaces](https://docs.pennylane.ai/en/stable/introduction/interfaces.html)
- [SPSAOptimizer](https://docs.pennylane.ai/en/stable/code/api/pennylane.SPSAOptimizer.html)
- [QNGOptimizer](https://docs.pennylane.ai/en/stable/code/api/pennylane.QNGOptimizer.html)
- [RotosolveOptimizer](https://docs.pennylane.ai/en/stable/code/api/pennylane.RotosolveOptimizer.html)
- [MaxCut](https://docs.pennylane.ai/en/stable/code/api/pennylane.qaoa.cost.maxcut.html)

````

<a id="resource-bff80ae8f5c71b32"></a>

### `references/quantum_chemistry.md`

<!-- embedded-resource: {"path":"references/quantum_chemistry.md","encoding":"utf-8","bytes":7645,"sha256":"69f573797f9c1c32e293e54a796e2ba2e9d3cbe6752e5f2fe777203d2448b894"} -->
````markdown
# Quantum chemistry

Targets PennyLane 0.45.1's built-in differentiable Hartree-Fock (`method="dhf"`).
The H2 blocks below run in order and are tested. Energies are Hartree; coordinates
are explicitly bohr. These are finite-basis electronic energies including nuclear
repulsion, not thermochemical free energies.

## H2 Hamiltonian and UCCSD VQE

```python
import pennylane as qml
from pennylane import numpy as np

geometry = np.array([[0.0, 0.0, -0.66140414], [0.0, 0.0, 0.66140414]], requires_grad=False)
molecule = qml.qchem.Molecule(["H", "H"], geometry, charge=0, mult=1,
                              basis_name="sto-3g", unit="bohr")
H, n_qubits = qml.qchem.molecular_hamiltonian(molecule, method="dhf", mapping="jordan_wigner")
electrons = molecule.n_electrons
hf = qml.qchem.hf_state(electrons, n_qubits)
singles, doubles = qml.qchem.excitations(electrons, n_qubits)
s_wires, d_wires = qml.qchem.excitations_to_wires(singles, doubles)
dev = qml.device("default.qubit", wires=n_qubits)

def ansatz(params):
    qml.UCCSD(params, wires=range(n_qubits), s_wires=s_wires,
              d_wires=d_wires, init_state=hf)

@qml.qnode(dev)
def energy(params):
    ansatz(params)
    return qml.expval(H)

params = np.zeros(len(singles) + len(doubles), requires_grad=True)
hf_energy = float(energy(params))
opt = qml.AdamOptimizer(stepsize=0.1)
for _ in range(240):
    params, old_energy = opt.step_and_cost(energy, params)
final_energy = float(energy(params))
assert final_energy <= hf_energy + 1e-8
print(f"[OK] VQE electronic energy including nuclear repulsion: {final_energy:.8f} Ha")
```

`UCCSD` prepares `init_state` internally. Do not prepend a second HF state.
The electron number is nuclear charge sum **minus molecular charge**, not the
number of atoms. Active-space workflows use the **active** electron count and
spin orbitals, not the full molecule's count. Built-in DHF has element, basis and
closed-shell restrictions; use a supported external backend for open-shell work.

## Independent reference and particle-number validation

Continue the H2 block:

```python
# Jordan-Wigner occupations correspond to computational-basis bits.
N = qml.qchem.particle_number(n_qubits)
@qml.qnode(dev)
def number_moments(params):
    ansatz(params)
    return qml.expval(N), qml.var(N)
mean_n, var_n = number_moments(params)
assert np.allclose(mean_n, electrons, atol=1e-8)
assert abs(var_n) < 1e-8

# Tiny-system dense check restricted to the intended electron number.
# A larger system also needs explicit spin/symmetry sector selection.
h_matrix = qml.matrix(H, wire_order=range(n_qubits))
sector = [i for i in range(2**n_qubits) if i.bit_count() == electrons]
reference_energy = float(np.linalg.eigvalsh(h_matrix[np.ix_(sector, sector)])[0])
assert final_energy >= reference_energy - 1e-8
assert final_energy - reference_energy < 1e-5
```

Convergence of an optimizer is not proof of reaching the ground state. A generic
RY/CNOT ansatz need not conserve particle number or spin. Compare energy against
a classical calculation using the same geometry, basis, frozen core, active space,
charge, multiplicity and mapping. The global minimum across all Fock sectors need
not be the molecular state of interest. Dense diagonalization scales exponentially.

## Dipole observables

Continue the same H2 calculation, with fixed molecular parameters:

```python
# dipole_moment returns a function; call it to obtain x/y/z observables.
dipoles = qml.qchem.dipole_moment(molecule, mapping="jordan_wigner")()
@qml.qnode(dev)
def dipole_vector(params):
    ansatz(params)
    return tuple(qml.expval(op) for op in dipoles)
mu_au = np.asarray(dipole_vector(params))
assert np.linalg.norm(mu_au) < 1e-6  # neutral, centrosymmetric H2
mu_debye = mu_au * 2.541746473
```

The dipole above includes electronic and nuclear terms in atomic units (`e a0`).
Keep the vector, origin and unit, not only its magnitude. Charged-system dipoles
are origin dependent. Differentiable molecule parameters must also be supplied to
the returned dipole function. `dipole_of` is a separate external-backend API and
must not be substituted with an assumed identical signature.

## Units, active spaces and mappings

`Molecule(..., unit="angstrom")` converts Angstrom input; its default is bohr.
`qml.qchem.read_structure` reads XYZ coordinates and returns geometry in bohr;
record that conversion once. The returned coordinates are flat; reshape to
`(-1, 3)` for `Molecule`. The reader also writes `structure.xyz` to its
`outpath`, so use a dedicated output directory. Do not relabel a bohr distance axis as Angstrom.
Use `(n_atoms, 3)` coordinates; flatten/unflatten explicitly if a classical
optimizer requires a one-dimensional optimization variable.

`molecular_hamiltonian(molecule, active_electrons=..., active_orbitals=...)` takes
**spatial** active orbitals; the qubit/spin-orbital count is twice that for the
untapered encodings. Document frozen/core orbitals and validate orbital selection
across changing geometries. Supported mappings include `jordan_wigner`, `parity`
and `bravyi_kitaev`. `qml.jordan_wigner` and `qml.bravyi_kitaev` map fermionic
operators; the latter is not imported from `pennylane.qchem`. Change state
preparation/observables consistently with the mapping; do not reuse JW occupation
bit counting with a BK or parity state. Use `H.terms()` for coefficients/operators.

For basis changes, validate supported elements/functions and convergence against
a larger basis. Optional `method="pyscf"` needs PySCF; `method="openfermion"` needs
OpenFermion-PySCF. Those backends and basis-set-exchange downloads were not executed
in this refresh. `Molecule`/`molecular_hamiltonian` are not generic JIT-safe functions.

## Geometry, reactions and excited states

Geometry optimization and dissociation curves require a converged inner electronic
problem at **every** geometry. Warm-start ansatz parameters when appropriate, track
state/active-space continuity, and verify forces against finite differences at
matched convergence thresholds. Unconverged inner solves can make numerical forces
meaningless. Report the actual distance units and all convergence tolerances.
Separated hydrogen atoms are open shell; do not pass neutral H with singlet DHF.

Reaction energies need balanced stoichiometry, appropriate charge/spin and a common
energy convention. Zero-point, thermal, solvation and standard-state corrections
are separate; a difference of VQE electronic energies is not a free energy.

For quantum subspace expansion, form both `Hij=<phi_i|H|phi_j>` and
`Sij=<phi_i|phi_j>`. Remove near-linear dependencies using overlap eigenvalues,
then solve `H c = E S c`; diagonalizing `H` alone is valid only in an orthonormal
basis. Use `qml.matrix(H, wire_order=...)` for tiny simulator checks, not operator
`H @ statevector`. Complex matrix elements must retain complex dtype. Validate
Hermiticity, overlap rank and residuals. SSVQE uses one shared unitary on distinct
orthogonal reference states with ordered weights; independently optimized states
plus an overlap penalty is a different algorithm. These advanced workflows are
scientific guidance, not executed end-to-end examples.

## Sources

- [Molecule](https://docs.pennylane.ai/en/stable/code/api/pennylane.qchem.Molecule.html)
- [molecular_hamiltonian](https://docs.pennylane.ai/en/stable/code/api/pennylane.qchem.molecular_hamiltonian.html)
- [UCCSD](https://docs.pennylane.ai/en/stable/code/api/pennylane.UCCSD.html)
- [dipole_moment](https://docs.pennylane.ai/en/stable/code/api/pennylane.qchem.dipole_moment.html)
- [Chemistry API](https://docs.pennylane.ai/en/stable/code/qml_qchem.html)

````

<a id="resource-ac9fa9d848388a45"></a>

### `references/quantum_circuits.md`

<!-- embedded-resource: {"path":"references/quantum_circuits.md","encoding":"utf-8","bytes":5064,"sha256":"c4e6e7b8cefcb8c09a871f206c9951e12e21b2e873447ac4f187424b8a998a93"} -->
````markdown
# Quantum circuits

Examples target PennyLane 0.45.1. Each Python block is self-contained and tested.

## Gates, controls and wire labels

`RX`, `RY`, `RZ` take angles in radians. `Rot(phi, theta, omega, wires=...)`
and `U3(theta, phi, delta, wires=...)` have different conventions; inspect their
matrices before substituting. `CNOT`, `CZ`, `SWAP`, `CRX`, `CRY`, `CRZ`,
`IsingXX`, `IsingYY`, `IsingZZ`, `Toffoli` and `MultiRZ` use ordered wire lists.
For a multi-controlled X, `wires` contains all controls followed by the target;
`control_wires=` is not the current constructor.

```python
import pennylane as qml
import numpy as np

dev = qml.device("default.qubit", wires=["a", "b", "target"])
@qml.qnode(dev)
def controlled():
    qml.BasisState(np.array([1, 1, 0]), wires=["a", "b", "target"])
    qml.MultiControlledX(wires=["a", "b", "target"])
    return qml.probs(wires=["a", "b", "target"])
assert np.argmax(controlled()) == 7

def layer(weights, wires):
    for angle, wire in zip(weights, wires, strict=True):
        qml.RY(angle, wires=wire)
    for a, b in zip(wires[:-1], wires[1:]):
        qml.CNOT(wires=[a, b])

@qml.qnode(dev)
def negative_control():
    qml.ctrl(qml.X, control="a", control_values=[0])(wires="target")
    return qml.expval(qml.Z("target"))
assert np.allclose(negative_control(), -1)
```

Do not construct neighbors using `wire + 1`: labels need not be consecutive
integers. Basis encodings require binary entries; amplitude preparation requires
`2**n` amplitudes with nonzero finite norm. `qml.AmplitudeEmbedding(...,
normalize=True)` normalizes amplitudes, but does not make arbitrary feature
preprocessing differentiable.

## Measurement feedback

```python
import pennylane as qml
import numpy as np

dev = qml.device("default.qubit", wires=3)  # one auxiliary wire for deferred measurement
@qml.qnode(dev)
def adaptive():
    qml.Hadamard(0)
    bit = qml.measure(0)
    qml.cond(bit, qml.X)(wires=1)
    return qml.expval(qml.Z(0) @ qml.Z(1))
assert np.allclose(adaptive(), 1.0)
```

A measurement value is symbolic during circuit construction. Use `qml.cond`
(and bitwise `&`, `|`, `~` for combinations), not ordinary `if bit` or `while bit`.
Native one-shot execution, deferred measurements and tree traversal have different
resource costs/support. Check device, shot and differentiation compatibility.
Ordinary Python loops unroll during construction; compiled dynamic loops require
Catalyst's supported control flow. Reset/postselection changes the state and the
effective accepted shot count; report the acceptance rate.

## QFT and inverse

Use the library transform rather than a partial hand-written controlled-RZ
circuit: controlled phase and final wire reversal matter.

```python
import pennylane as qml
import numpy as np

wires = [0, 1, 2]
U = qml.matrix(qml.QFT(wires=wires), wire_order=wires)
indices = np.arange(8)
expected = np.exp(2j * np.pi * np.outer(indices, indices) / 8) / np.sqrt(8)
assert np.allclose(U, expected)
Uinv = qml.matrix(qml.adjoint(qml.QFT)(wires=wires), wire_order=wires)
assert np.allclose(Uinv @ U, np.eye(8))
```

## Inspect and transform

```python
import pennylane as qml
import numpy as np

dev = qml.device("default.qubit", wires=2)
@qml.qnode(dev)
def circuit(x):
    qml.Hadamard(0)
    qml.Hadamard(0)
    qml.RY(x, 0)
    qml.CNOT([0, 1])
    return qml.expval(qml.Z(1))

optimized = qml.transforms.cancel_inverses(circuit)
assert np.allclose(optimized(0.2), circuit(0.2))
print(qml.draw(optimized)(0.2))
spec = qml.specs(optimized, level="device")(0.2)
resources = spec.resources
assert resources.num_gates == 2
assert resources.depth == 2
print(resources.gate_types)

with qml.tape.QuantumTape() as tape:
    qml.Rot(0.1, 0.2, 0.3, wires=0)
    qml.expval(qml.Z(0))
tapes, postprocess = qml.transforms.decompose(tape, gate_set={qml.RZ, qml.RY})
results = qml.execute(tapes, dev)
assert np.allclose(postprocess(results), np.cos(0.2))
```

A tape transform returns `(tapes, postprocessing_fn)`, not a single tape.
`commute_controlled` moves compatible gates through controlled operations; it does
not move measurements to the end. `merge_rotations` combines compatible rotations.
Compare outputs before/after transforms, and record the `qml.specs` level. In
0.45.1 the result is `CircuitSpecs`, with a `SpecsResources` object under
`.resources`; splitting transforms can make `.resources` a list. Dictionary
lookups such as `specs['depth']` and legacy `num_trainable_params` do not apply.
`qml.draw_mpl` additionally needs Matplotlib and returns `(figure, axes)`.

## Sources

- [Operations](https://docs.pennylane.ai/en/stable/code/qml.html)
- [MultiControlledX](https://docs.pennylane.ai/en/stable/code/api/pennylane.MultiControlledX.html)
- [Dynamic circuits](https://docs.pennylane.ai/en/stable/introduction/dynamic_quantum_circuits.html)
- [QFT](https://docs.pennylane.ai/en/stable/code/api/pennylane.QFT.html)
- [Transforms](https://docs.pennylane.ai/en/stable/code/qml_transforms.html)
- [specs](https://docs.pennylane.ai/en/stable/code/api/pennylane.specs.html)

````

<a id="resource-83323adbf7143094"></a>

### `references/quantum_ml.md`

<!-- embedded-resource: {"path":"references/quantum_ml.md","encoding":"utf-8","bytes":6647,"sha256":"cd1b55544b305b6772e701083dda55d43145e22e77b61ba1c9f1b5b741374e6c"} -->
````markdown
# Quantum machine learning

PennyLane 0.45.1 integrates with Autograd, PyTorch and JAX. TensorFlow maintenance
ended in 0.44 and KerasLayer was removed. The examples below exercise small local
models, not a claim of generalization or advantage over classical methods.

## TorchLayer: correct batch shapes and end-to-end gradients

Tested with PyTorch 2.14.1. The QNode has an `inputs` argument; all other arguments
are trainable weights with entries in `weight_shapes`. Avoid unrestricted `*args`
or `**kwargs`. `AngleEmbedding` handles the leading batch dimension.

```python
import pennylane as qml
import torch

torch.manual_seed(7)
dev = qml.device("default.qubit", wires=2)
@qml.qnode(dev, interface="torch", diff_method="backprop")
def qnode(inputs, weights):
    qml.AngleEmbedding(inputs, wires=[0, 1], rotation="Y")
    qml.StronglyEntanglingLayers(weights, wires=[0, 1])
    return [qml.expval(qml.Z(i)) for i in range(2)]

layer = qml.qnn.TorchLayer(qnode, {"weights": (2, 2, 3)})
model = torch.nn.Sequential(torch.nn.Linear(4, 2), layer, torch.nn.Linear(2, 2)).double()
X = torch.tensor([[0.2, 0.1, 0.4, -0.2], [-0.3, 0.2, -0.1, 0.4],
                  [0.5, 0.3, 0.0, -0.2], [-0.2, -0.3, 0.3, 0.5]], dtype=torch.float64)
y = torch.tensor([0, 1, 0, 1], dtype=torch.long)
optimizer = torch.optim.Adam(model.parameters(), lr=0.02)
optimizer.zero_grad()
logits = model(X)
assert logits.shape == (4, 2)
loss = torch.nn.functional.cross_entropy(logits, y)
loss.backward()
assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters())
optimizer.step()
```

A manual QNode can promote input float32 to float64; align a custom surrounding
network's dtype. Do not convert trainable outputs through ordinary NumPy or
`torch.tensor(existing_tensor)`, which detaches gradients. Use `torch.stack` when
combining tensor results. Save model state plus circuit/weight-shape configuration.

## JAX: explicit dataset vectorization

Use the PennyLane-tested JAX/JAXlib 0.7.1 pair in a separate environment. JAX's latest
release is not a compatibility claim for PennyLane. Use explicit precision and
batch only the sample axis:

```python
import pennylane as qml
import jax
import jax.numpy as jnp

jax.config.update("jax_enable_x64", True)
dev = qml.device("default.qubit", wires=2)
@qml.qnode(dev, interface="jax", diff_method="backprop")
def prediction(x, weights):
    qml.AngleEmbedding(x, wires=[0, 1], rotation="Y")
    qml.RY(weights[0], 0)
    qml.RY(weights[1], 1)
    qml.CNOT([0, 1])
    return qml.expval(qml.Z(1))

predict_batch = jax.vmap(prediction, in_axes=(0, None))
@jax.jit
def loss_fn(weights, X, y):
    return jnp.mean((predict_batch(X, weights) - y)**2)

X = jnp.array([[0.1, 0.3], [0.2, -0.4], [-0.3, 0.5]])
y = jnp.array([1.0, -1.0, 1.0])
weights = jnp.array([0.1, 0.2])
value, grad = jax.value_and_grad(loss_fn)(weights, X, y)
assert jnp.isfinite(value) and jnp.isfinite(grad).all()
assert predict_batch(X, weights).shape == (3,)
weights = weights - 0.05 * grad
assert loss_fn(weights, X, y) < value
```

Finite-shot JAX workflows additionally need explicit PRNG keys, split for new
random draws. Validate the specific JIT, differentiation, measurement and device
combination; not all combinations support vector-valued Jacobians. Catalyst's
compiled quantum workflow is distinct from wrapping a simulator loss in `jax.jit`.

## Autograd classifier and stable loss

```python
import pennylane as qml
from pennylane import numpy as np

dev = qml.device("default.qubit", wires=2)
@qml.qnode(dev)
def classifier(x, weights):
    qml.AngleEmbedding(x, wires=[0, 1], rotation="Y")
    qml.StronglyEntanglingLayers(weights, wires=[0, 1])
    return qml.expval(qml.Z(0))

def binary_loss(weights, X, y):
    # Here P(y=1) = (1 + <Z>)/2 is an explicit label convention.
    z = np.stack([classifier(x, weights) for x in X])
    probability = np.clip((1 + z) / 2, 1e-8, 1 - 1e-8)
    return -np.mean(y * np.log(probability) + (1 - y) * np.log1p(-probability))

X = np.array([[0.1, 0.2], [0.9, -0.8]], requires_grad=False)
y = np.array([1.0, 0.0], requires_grad=False)
weights = np.array([[[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]], requires_grad=True)
grad = qml.grad(binary_loss)(weights, X, y)
assert grad.shape == weights.shape and np.isfinite(grad).all()
```

For labels defined as the probability of the measured `|1>` outcome, instead use
`(1 - <Z>)/2`. Keep the convention consistent in training and scoring. Clipping
avoids logarithms of zero but saturates gradients at the boundary. A multiclass
model should return the promised number of logits/probabilities on allocated wires;
three observables cannot use an only-two-wire device.

## Encodings and model evaluation

- Angle embedding needs at most one feature per allocated wire; scale using training
  data only. Angular periodicity can alias features.
- Amplitude embedding needs a nonzero finite vector of size at most `2**n` with
  declared padding/normalization. State preparation can be expensive and feature
  differentiation is generally limited by its classical preprocessing.
- Basis embedding accepts binary vectors. IQP embedding includes feature-product
  phases; use the documented template when claiming that encoding.
- `ApproxTimeEvolution(H, time, n)` is a Trotter approximation; noncommuting terms
  need convergence checks. Specify the Hamiltonian and approximation order/steps.
- QCNN pooling must actually remove measured wires from later active-wire sets;
  allocating eight wires and measuring/discarding different indices is a different
  architecture. Recurrent models may return classical expectations as hidden state;
  distinguish that from persistent quantum memory.
- For transfer learning, encode the input before frozen layers, freeze the intended
  parameters in the native framework, and match layer shapes. Fit preprocessing on
  training data and compare with the same classical feature extractor and head.

Record split/group leakage controls, seed repetitions, shots, hyperparameter budget,
classical baselines and confidence intervals. A synthetic training loss decrease
is a gradient smoke test, not predictive validation or quantum advantage.

## Sources

- [TorchLayer](https://docs.pennylane.ai/en/stable/code/api/pennylane.qnn.TorchLayer.html)
- [Torch interface](https://docs.pennylane.ai/en/stable/introduction/interfaces/torch.html)
- [JAX interface](https://docs.pennylane.ai/en/stable/introduction/interfaces/jax.html)
- [Tested upstream dependencies](https://github.com/PennyLaneAI/pennylane/blob/v0.45.1/pyproject.toml)
- [Templates](https://docs.pennylane.ai/en/stable/introduction/templates.html)

````
