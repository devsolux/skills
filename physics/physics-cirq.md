---
name: physics-cirq
description: "Google quantum computing framework. Use when targeting Google Quantum AI hardware, designing noise-aware circuits, or running quantum characterization experiments. Best for Google hardware, noise modeling, and low-level circuit design. For IBM hardware use qiskit; for quantum ML with autodiff use pennylane; for physics simulations use qutip."
relations: "physics-pennylane, physics-qiskit, physics-qutip"
metadata:
  category: "physics"
  display-name: "Cirq - Quantum Computing with Python"
  source-file: "physics/physics-cirq.md"
  updated: "2026-10-20"
  color: "#1D4ED8"
  vibe: "Google quantum computing framework."
---

# Cirq - Quantum Computing with Python

## Single-file use

This file contains the complete instructions and embedded reference, code, template, and data resources. Resource paths below identify sections in this file; no separate resource files are required for reading.

Before running a helper, explicitly materialize this skill to a **new scratch directory outside the collection**, review its code and dependencies, then run commands from that directory. Materialization only writes files; it does not execute code, install packages, access the network, or grant permissions.

From the collection root:

```bash
./collection.sh materialize physics-cirq --output /tmp/physics-cirq-work
```

The destination must not already exist. Scientific test-harness references and host-native layout examples in the procedural material are contextual documentation, not shipped or executed validation suites.

Cirq is Google Quantum AI's open-source framework for designing, simulating, and running quantum circuits on quantum computers and simulators.

## When to Use This Skill

Use this skill when:
- Building, simulating, or optimizing NISQ circuits in Python
- Running jobs on Google Quantum AI processors (via `cirq-google`) or partner backends (IonQ, Azure Quantum, AQT, Pasqal)
- Modeling noise, compiling to hardware gatesets, or designing characterization experiments
- Using parameter sweeps, transformers, or the ReCirq experiment patterns

For IBM hardware use **qiskit**; for quantum ML with autodiff use **pennylane**; for physics simulations use **qutip**.

## Installation

Examples target **Cirq 1.7.0** on Python 3.11+. Keep Cirq vendor packages on the matching release; independently versioned integrations such as Azure Quantum need their own compatibility check.

```bash
uv pip install "cirq-core==1.7.0"
# Optional OpenQASM import dependency
uv pip install ply
```

For hardware integration (pin matching versions for reproducibility):
```bash
# Google Quantum Engine (requires approved GCP project access)
uv pip install "cirq-google==1.7.0"

# IonQ
uv pip install "cirq-ionq==1.7.0"

# AQT (Alpine Quantum Technologies)
uv pip install "cirq-aqt==1.7.0"

# Pasqal
uv pip install "cirq-pasqal==1.7.0"

# Azure: use a SEPARATE environment; its current extras require Cirq <1.7.
uv pip install "qdk[azure,cirq]==1.32.3" "azure-quantum==3.13.0"
```

Pin all `cirq-*` packages in an environment to the same release. The Azure
example targets its supported Cirq 1.6.1 stack separately; do not force Cirq 1.7.0
into it. Cirq 1.7.0 updates the IonQ adapter to API v0.4.

Local examples were checked with synthetic circuits. Hardware examples are
illustrative and were checked against released source and provider documentation,
without submitting cloud jobs. See [review evidence](#resource-00e67b048597c58b).

## Quick Start

### Basic Circuit

```python
import cirq
import numpy as np

# Create qubits
q0, q1 = cirq.LineQubit.range(2)

# Build circuit
circuit = cirq.Circuit(
    cirq.H(q0),              # Hadamard on q0
    cirq.CNOT(q0, q1),       # CNOT with q0 control, q1 target
    cirq.measure(q0, q1, key='result')
)

print(circuit)

# Simulate
simulator = cirq.Simulator(seed=42)
result = simulator.run(circuit, repetitions=1000)

# Display results
print(result.histogram(key='result'))
```

### Parameterized Circuit

```python
import sympy

# Define symbolic parameter
theta = sympy.Symbol('theta')

# Create parameterized circuit
circuit = cirq.Circuit(
    cirq.ry(theta)(q0),
    cirq.measure(q0, key='m')
)

# Sweep over parameter values
sweep = cirq.Linspace('theta', start=0, stop=2*np.pi, length=20)
results = simulator.run_sweep(circuit, params=sweep, repetitions=1000)

# Process results
for params, result in zip(sweep, results):
    theta_val = params['theta']
    counts = result.histogram(key='m')
    print(f"θ={theta_val:.2f}: {counts}")
```

## Core Capabilities

### Circuit Building
For comprehensive information about building quantum circuits, including qubits, gates, operations, custom gates, and circuit patterns, see:
- **[references/building.md](#resource-469b7288c8a657db)** - Complete guide to circuit construction

Common topics:
- Qubit types (GridQubit, LineQubit, NamedQubit)
- Single and two-qubit gates
- Parameterized gates and operations
- Custom gate decomposition
- Circuit organization with moments
- Standard circuit patterns (Bell states, GHZ, QFT)
- Import/export (OpenQASM, JSON)
- Working with qudits and observables

### Simulation
For detailed information about simulating quantum circuits, including exact simulation, noisy simulation, parameter sweeps, and the Quantum Virtual Machine, see:
- **[references/simulation.md](#resource-f1376b2fb8b364f8)** - Complete guide to quantum simulation

Common topics:
- Exact simulation (state vector, density matrix)
- Sampling and measurements
- Parameter sweeps (single and multiple parameters)
- Noisy simulation
- State histograms and visualization
- Quantum Virtual Machine (QVM)
- Expectation values and observables
- Performance optimization

### Circuit Transformation
For information about optimizing, compiling, and manipulating quantum circuits, see:
- **[references/transformation.md](#resource-7899df4191d963ba)** - Complete guide to circuit transformations

Common topics:
- Transformer framework
- Gate decomposition
- Circuit optimization (merge gates, eject Z gates, drop negligible operations)
- Circuit compilation for hardware
- Qubit routing and SWAP insertion
- Custom transformers
- Transformation pipelines

### Hardware Integration
For information about running circuits on real quantum hardware from various providers, see:
- **[references/hardware.md](#resource-a049d36bd1f840e3)** - Complete guide to hardware integration

Supported providers:
- **Google Quantum AI** (`cirq-google`) — assigned processors via Quantum Engine; discover IDs from your approved project. Bundled virtual processor names are not proof of live access.
- **IonQ** (`cirq-ionq`) — trapped-ion QPUs and simulators
- **Azure Quantum** (`qdk[azure,cirq]`) — discover Cirq-compatible targets in your workspace, in its separate supported environment
- **AQT** (`cirq-aqt`) — Alpine Quantum Technologies
- **Pasqal** (`cirq-pasqal`) — local device modeling; the legacy remote sampler is not a verified current Pasqal Cloud integration

Topics include device representation, qubit selection, authentication, job management, and circuit optimization for hardware. See [Access and authentication](https://quantumai.google/cirq/google/access) for Google Cloud setup.

### Noise Modeling
For information about modeling noise, noisy simulation, characterization, and error mitigation, see:
- **[references/noise.md](#resource-40667fc69cc21829)** - Complete guide to noise modeling

Common topics:
- Noise channels (depolarizing, amplitude damping, phase damping)
- Noise models (constant, gate-specific, qubit-specific, thermal)
- Adding noise to circuits
- Readout noise
- Noise characterization (randomized benchmarking, XEB)
- Noise visualization (heatmaps)
- Error mitigation techniques

### Quantum Experiments
For information about designing experiments, parameter sweeps, data collection, and using the ReCirq framework, see:
- **[references/experiments.md](#resource-4ea534fc0645821e)** - Complete guide to quantum experiments

Common topics:
- Experiment design patterns
- Parameter sweeps and data collection
- ReCirq framework structure
- Common algorithms (VQE, QAOA, QPE)
- Data analysis and visualization
- Statistical analysis and fidelity estimation
- Parallel data collection

## Common Patterns

### Variational Algorithm Template

```python
import scipy.optimize

def variational_algorithm(ansatz, cost_function, initial_params):
    """Template for variational quantum algorithms."""

    def objective(params):
        circuit = ansatz(params)
        simulator = cirq.Simulator()
        result = simulator.simulate(circuit)
        return cost_function(result)

    # Optimize
    result = scipy.optimize.minimize(
        objective,
        initial_params,
        method='COBYLA'
    )

    return result

# Define ansatz
def my_ansatz(params):
    q = cirq.LineQubit(0)
    return cirq.Circuit(
        cirq.ry(params[0])(q),
        cirq.rz(params[1])(q)
    )

# Define cost function
def my_cost(result):
    state = result.final_state_vector
    # Single-qubit Pauli-Z expectation; invariant to global phase.
    return float(abs(state[0])**2 - abs(state[1])**2)

# Run optimization
result = variational_algorithm(my_ansatz, my_cost, [0.0, 0.0])
```

### Hardware Execution Template

Illustrative: requires provider credentials, assigned processor IDs, and current
provider target names. The local simulation examples do not validate QPU access.

```python
import cirq

def run_on_hardware(circuit, sampler, device, repetitions=1000):
    """Submit an already routed/compiled circuit to an explicitly chosen sampler."""
    device.validate_circuit(circuit)
    return sampler.run(circuit, repetitions=repetitions)
```

Configure a provider-specific sampler using [hardware.md](#resource-a049d36bd1f840e3).
Select the target explicitly; compilation does not itself route disconnected
qubits or guarantee hardware access.

### Noise Study Template

```python
def noise_comparison_study(circuit, noise_levels):
    """Compare circuit performance at different noise levels."""

    results = {}

    for noise_level in noise_levels:
        # Create noisy circuit
        noisy_circuit = circuit.with_noise(cirq.depolarize(p=noise_level))

        # Simulate
        simulator = cirq.DensityMatrixSimulator()
        result = simulator.run(noisy_circuit, repetitions=1000)

        # Analyze
        results[noise_level] = {
            'histogram': result.histogram(key='result'),
            'dominant_state': max(
                result.histogram(key='result').items(),
                key=lambda x: x[1]
            )
        }

    return results

# Run study on a Bell circuit with the measurement key expected above.
q0, q1 = cirq.LineQubit.range(2)
circuit = cirq.Circuit(cirq.H(q0), cirq.CNOT(q0, q1),
                       cirq.measure(q0, q1, key="result"))
noise_levels = [0.0, 0.001, 0.01, 0.05, 0.1]
results = noise_comparison_study(circuit, noise_levels)
```

## Best Practices

1. **Circuit Design**
   - Use appropriate qubit types for your topology
   - Keep circuits modular and reusable
   - Label measurements with descriptive keys
   - Validate circuits against device constraints before execution

2. **Simulation**
   - Use state vector simulation for pure states (more efficient)
   - Use density matrix simulation only when needed (mixed states, noise)
   - Leverage parameter sweeps instead of individual runs
   - Monitor memory usage for large systems (2^n grows quickly)

3. **Hardware Execution**
   - Always test on simulators first
   - Select best qubits using calibration data
   - Optimize circuits for target hardware gateset
   - Validate any mitigation against held-out calibration and uncertainty
   - Store expensive hardware results immediately

4. **Circuit Optimization**
   - Start with high-level built-in transformers
   - Chain multiple optimizations in sequence
   - Track depth and gate count reduction
   - Validate correctness after transformation

5. **Noise Modeling**
   - Use realistic noise models from calibration data
   - State which gate, idle, decoherence, and readout effects the model includes
   - Characterize before mitigating
   - Keep circuits shallow to minimize noise accumulation

6. **Experiments**
   - Structure experiments with clear separation (data generation, collection, analysis)
   - Use ReCirq patterns for reproducibility
   - Save intermediate results frequently
   - Parallelize independent tasks
   - Document thoroughly with metadata

## Additional Resources

- **Official Documentation**: https://quantumai.google/cirq
- **API Reference**: https://quantumai.google/reference/python/cirq
- **Tutorials**: https://quantumai.google/cirq/tutorials
- **Examples**: https://github.com/quantumlib/Cirq/tree/main/examples
- **Version policy**: https://quantumai.google/cirq/dev/versions
- **ReCirq**: https://github.com/quantumlib/ReCirq

## Common Issues

**Circuit too deep for hardware:**
- Use circuit optimization transformers to reduce depth
- See `transformation.md` for optimization techniques

**Memory issues with simulation:**
- For suitable channels, use state-vector trajectories and average enough independent runs; a single trajectory is not the mixed-state density matrix
- Reduce number of qubits or use stabilizer simulator for Clifford circuits

**Device validation errors:**
- Check qubit connectivity with device.metadata.nx_graph
- Decompose gates to device-native gateset
- See `hardware.md` for device-specific compilation

**Noisy simulation too slow:**
- Density matrix simulation is O(2^2n) - consider reducing qubits
- Use noise models selectively on critical operations only
- See `simulation.md` for performance optimization


## Runtime notes

### Environment and dependencies

Requires Python 3.11+ and Cirq 1.7.0 for local examples. Cloud execution requires provider credentials, network access, and assigned targets. Azure uses a separate Cirq 1.6.1 environment.

### Declared tool interfaces

`Read Write Edit Bash`

These interface names are informational, not an authorization grant. Enforce tool permissions, write/network approvals, secrets access, and consequential-action controls in the host.

<a id="embedded-resources"></a>

## Embedded resources

Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata supports integrity checks and explicit scratch-directory materialization. Edit resource contents only deliberately; then use `reseal` and inspect the diff.

- [`references/building.md`](#resource-469b7288c8a657db)
- [`references/experiments.md`](#resource-4ea534fc0645821e)
- [`references/hardware.md`](#resource-a049d36bd1f840e3)
- [`references/noise.md`](#resource-40667fc69cc21829)
- [`references/review.md`](#resource-00e67b048597c58b)
- [`references/simulation.md`](#resource-f1376b2fb8b364f8)
- [`references/transformation.md`](#resource-7899df4191d963ba)

<a id="resource-469b7288c8a657db"></a>

### `references/building.md`

<!-- embedded-resource: {"path":"references/building.md","encoding":"utf-8","bytes":7231,"sha256":"74171648fe77d9e917f0ce8883575439b0a8bcd4f35e59996e4dd176c1c521e4"} -->
````markdown
# Building Quantum Circuits

This guide covers circuit construction in Cirq 1.7.0. The code blocks build on
the imports and qubits introduced earlier; the complete sequence is locally tested.

## Basic Circuit Construction

### Creating Circuits

```python
import cirq
import numpy as np

# Create a circuit
circuit = cirq.Circuit()

# Create qubits
q0 = cirq.GridQubit(0, 0)
q1 = cirq.GridQubit(0, 1)
q2 = cirq.LineQubit(0)

# Add gates to circuit
circuit.append([
    cirq.H(q0),
    cirq.CNOT(q0, q1),
    cirq.measure(q0, q1, key='result')
])
```

### Qubit Types

**GridQubit**: 2D grid topology for hardware-like layouts
```python
qubits = cirq.GridQubit.square(2)  # 2x2 grid
qubit = cirq.GridQubit(row=0, col=1)
```

**LineQubit**: 1D linear topology
```python
qubits = cirq.LineQubit.range(5)  # 5 qubits in a line
qubit = cirq.LineQubit(3)
```

**NamedQubit**: Custom-named qubits
```python
qubit = cirq.NamedQubit('my_qubit')
```

## Common Gates and Operations

### Single-Qubit Gates

```python
# Pauli gates
cirq.X(qubit)  # NOT gate
cirq.Y(qubit)
cirq.Z(qubit)

# Hadamard
cirq.H(qubit)

# Rotation angles are radians; XPowGate/YPowGate/ZPowGate exponents are half-turns.
angle = np.pi / 4  # requires import numpy as np
cirq.rx(angle)(qubit)  # Rotation around X-axis
cirq.ry(angle)(qubit)  # Rotation around Y-axis
cirq.rz(angle)(qubit)  # Rotation around Z-axis

# Phase gates
cirq.S(qubit)  # √Z gate
cirq.T(qubit)  # ⁴√Z gate
```

### Two-Qubit Gates

```python
# CNOT (Controlled-NOT)
control, target = q0, q1
cirq.CNOT(control, target)
cirq.CX(control, target)  # Alias

# CZ (Controlled-Z)
cirq.CZ(q0, q1)

# SWAP
cirq.SWAP(q0, q1)

# iSWAP
cirq.ISWAP(q0, q1)

# Controlled rotations
cirq.CZPowGate(exponent=0.5)(q0, q1)
```

### Measurement Operations

```python
# Measure single qubit
cirq.measure(qubit, key='m')

# Measure multiple qubits
cirq.measure(q0, q1, q2, key='result')

# Measure all qubits in circuit
circuit.append(cirq.measure(*qubits, key='final'))
```

## Advanced Circuit Construction

### Parameterized Gates

```python
import sympy

# Create symbolic parameters
theta = sympy.Symbol('theta')
phi = sympy.Symbol('phi')

# Use in gates
circuit = cirq.Circuit(
    cirq.rx(theta)(q0),
    cirq.ry(phi)(q1),
    cirq.CNOT(q0, q1)
)

# Resolve parameters later
resolved = cirq.resolve_parameters(circuit, {'theta': 0.5, 'phi': 1.2})
```

### Custom Gates via Unitaries

```python
import numpy as np

# Define unitary matrix
unitary = np.array([
    [1, 0, 0, 0],
    [0, 1, 0, 0],
    [0, 0, 0, 1],
    [0, 0, 1, 0]
], dtype=complex)
assert np.allclose(unitary.conj().T @ unitary, np.eye(4))

# Create gate from unitary
gate = cirq.MatrixGate(unitary)
operation = gate(q0, q1)
```

### Gate Decomposition

```python
# Define custom gate with decomposition
class MyGate(cirq.Gate):
    def _num_qubits_(self):
        return 1

    def _decompose_(self, qubits):
        q = qubits[0]
        return [cirq.H(q), cirq.T(q), cirq.H(q)]

    def _circuit_diagram_info_(self, args):
        return 'MyGate'

# Use the custom gate
my_gate = MyGate()
circuit.append(my_gate(q0))
```

## Circuit Organization

### Moments

Circuits are organized into moments (parallel operations):

```python
# Explicit moment construction
circuit = cirq.Circuit(
    cirq.Moment([cirq.H(q0), cirq.H(q1)]),
    cirq.Moment([cirq.CNOT(q0, q1)]),
    cirq.Moment([cirq.measure(q0, key='m0'), cirq.measure(q1, key='m1')])
)

# Access moments
for i, moment in enumerate(circuit):
    print(f"Moment {i}: {moment}")
```

### Circuit Operations

```python
# Concatenate circuits
circuit1 = cirq.Circuit(cirq.H(q0))
circuit2 = cirq.Circuit(cirq.CNOT(q0, q1))
circuit3 = circuit1 + circuit2

# Insert operations
index, operation = 0, cirq.X(q0)
circuit.insert(index, operation)

# Append with strategy
operations = [cirq.X(q1)]
circuit.append(operations, strategy=cirq.InsertStrategy.NEW_THEN_INLINE)
```

## Circuit Patterns

### Bell State Preparation

```python
def bell_state_circuit():
    q0, q1 = cirq.LineQubit.range(2)
    return cirq.Circuit(
        cirq.H(q0),
        cirq.CNOT(q0, q1)
    )
```

### GHZ State

```python
def ghz_circuit(qubits):
    circuit = cirq.Circuit()
    circuit.append(cirq.H(qubits[0]))
    for i in range(len(qubits) - 1):
        circuit.append(cirq.CNOT(qubits[i], qubits[i+1]))
    return circuit
```

### Quantum Fourier Transform

```python
def qft_circuit(qubits):
    circuit = cirq.Circuit()
    for i, q in enumerate(qubits):
        circuit.append(cirq.H(q))
        for j in range(i + 1, len(qubits)):
            circuit.append(cirq.CZPowGate(exponent=1/2**(j-i))(qubits[j], q))

    # Reverse qubit order
    for i in range(len(qubits) // 2):
        circuit.append(cirq.SWAP(qubits[i], qubits[len(qubits) - i - 1]))

    return circuit
```

## Circuit Import/Export

### OpenQASM

The import parser requires `ply` (`uv pip install ply`). Export/import supports
only representable gates; arbitrary custom gates may need decomposition. The
following uses OpenQASM 2; Cirq 1.7 also has expanded QASM 3 support.

```python
# Export to QASM
qasm_str = circuit.to_qasm()

# Import from QASM
from cirq.contrib.qasm_import import circuit_from_qasm
circuit = circuit_from_qasm(qasm_str)
```

### Circuit JSON

```python
import json

# Serialize
json_str = cirq.to_json(circuit)

# Deserialize
circuit = cirq.read_json(json_text=json_str)
```

## Working with Qudits

Qudits are higher-dimensional quantum systems (qutrits, ququarts, etc.):

```python
# Create qutrit (3-level system)
qutrit = cirq.LineQid(0, dimension=3)

# Custom qutrit gate
class QutritXGate(cirq.Gate):
    def _qid_shape_(self):
        return (3,)

    def _unitary_(self):
        return np.array([
            [0, 0, 1],
            [1, 0, 0],
            [0, 1, 0]
        ])

gate = QutritXGate()
circuit = cirq.Circuit(gate(qutrit))
```

## Observables

Create observables from Pauli operators:

```python
# Single Pauli observable
obs = cirq.Z(q0)

# Pauli string
obs = cirq.X(q0) * cirq.Y(q1) * cirq.Z(q2)

# Linear combination
from cirq import PauliSum
obs = 0.5 * cirq.X(q0) + 0.3 * cirq.Z(q1)
```

## Best Practices

1. **Use appropriate qubit types**: GridQubit for hardware-like topologies, LineQubit for 1D problems
2. **Keep circuits modular**: Build reusable circuit functions
3. **Use symbolic parameters**: For parameter sweeps and optimization
4. **Label measurements clearly**: Use descriptive keys for measurement results
5. **Document custom gates**: Include circuit diagram information for visualization

## Ordering and validation

Pass an explicit `qubit_order` to simulation/unitary calculations and build the
observable qubit map from that same list. `measure(q0, q1)` packs histogram
integers big-endian: q0 is the most significant bit. Keep raw measurement columns
in this argument order. `GridQubit` coordinates alone do not enforce connectivity;
validate against a device after routing and compilation.

Official references: [circuits](https://quantumai.google/cirq/build/circuits),
[qubits](https://quantumai.google/cirq/build/qubits),
[MatrixGate](https://quantumai.google/reference/python/cirq/MatrixGate),
[QFT](https://quantumai.google/reference/python/cirq/qft).

````

<a id="resource-4ea534fc0645821e"></a>

### `references/experiments.md`

<!-- embedded-resource: {"path":"references/experiments.md","encoding":"utf-8","bytes":10275,"sha256":"c5f90d9de156ea93c32eff191b1bb526bf282c7ec6cc53e723bc722778b0e538"} -->
````markdown
# Running quantum experiments

These examples target Cirq 1.7.0 and small local circuits. Keep circuit generation,
execution, and analysis separate. Record the question, observable, units, qubit
order, seed, shot count, package version, parameters, and calibration provenance
before interpreting an optimizer or benchmark result.

## Sweeps and reproducible data collection

```python
import cirq
import numpy as np
import sympy
import scipy.optimize
import networkx as nx

q0, q1 = qubits = list(cirq.LineQubit.range(2))
theta, phi = sympy.symbols("theta phi")
circuit = cirq.Circuit(
    cirq.ry(theta)(q0), cirq.rx(phi)(q1), cirq.CNOT(q0, q1),
    cirq.measure(*qubits, key="result"),
)
sweep = cirq.Product(cirq.Linspace("theta", 0, np.pi, 3),
                     cirq.Linspace("phi", 0, np.pi, 3))
sampler = cirq.Simulator(seed=42)
results = sampler.run_sweep(circuit, params=sweep, repetitions=100)
# Cirq JSON preserves result measurement arrays and ParamResolvers.
archive = cirq.to_json({"circuit": circuit, "results": results,
                        "qubit_order": qubits, "cirq_version": cirq.__version__})
restored = cirq.read_json(json_text=archive)
assert len(restored["results"]) == 9
```

Write the archive to a chosen output path after the experiment; retain raw data
alongside summaries. CSV cells containing a printed Counter are not a robust
lossless result format. For shot estimates include binomial/multinomial sampling
uncertainty and independent repeats when drift or optimizer noise matters.

## VQE with explicit observable ordering

A local state-vector expectation is exact up to numerical precision and does not
include finite-shot or hardware error. This is a **toy Pauli Hamiltonian**, not
an H2 electronic-structure calculation or a UCC chemistry ansatz.

```python
def toy_ansatz(params, qubits):
    return cirq.Circuit(cirq.ry(params[0])(qubits[0]),
                        cirq.ry(params[1])(qubits[1]),
                        cirq.CNOT(qubits[0], qubits[1]))

def vqe_experiment(hamiltonian, ansatz_func, initial_params, qubit_order):
    simulator = cirq.Simulator(dtype=np.complex128)
    history = []
    def objective(params):
        preparation = ansatz_func(params)
        if preparation.has_measurements():
            raise ValueError("VQE expectation requires a measurement-free ansatz")
        energy = simulator.simulate_expectation_values(
            preparation, observables=[hamiltonian], qubit_order=qubit_order
        )[0]
        energy = float(np.real(energy))
        history.append({"params": np.array(params, copy=True), "energy": energy})
        return energy
    optimum = scipy.optimize.minimize(
        objective, initial_params, method="COBYLA", options={"maxiter": 100}
    )
    return optimum, history

hamiltonian = cirq.Z(q0) + cirq.Z(q1) + cirq.Z(q0)*cirq.Z(q1)
optimum, history = vqe_experiment(
    hamiltonian, lambda params: toy_ansatz(params, qubits), [0.2, 0.3], qubits
)
exact_ground = np.linalg.eigvalsh(hamiltonian.matrix(qubits=qubits)).min()
assert optimum.fun >= exact_ground - 1e-8
print(optimum.fun, optimum.success, optimum.message)
```

Use the optimizer's `x` and `fun`, not the last history entry, as its returned
optimum. Inspect convergence and multiple starts. For a manually evaluated
`expectation_from_state_vector`, construct `qubit_map` from exactly the
`qubit_order` passed to simulation; `circuit.all_qubits()` is a set. The variational
bound only holds for a valid state and the intended Hamiltonian, not arbitrary
mitigated estimates or an incorrect qubit map.

## QAOA for unweighted MaxCut

Use `C = sum_edges (I-Z_i Z_j)/2` and the convention
`exp(-i gamma C)` followed by `exp(-i beta sum X)`, with angles in **radians**.
Cirq's `ZZPowGate` exponent is a half-turn parameter, so its exponent here is
`-gamma/pi` (up to global phase). Record this sign/unit convention with results.

```python
def qaoa_circuit(graph, params, p_layers, *, measure=True):
    if graph.is_directed() or graph.is_multigraph() or nx.number_of_selfloops(graph):
        raise ValueError("Expected a simple undirected graph without self-loops")
    if p_layers < 1 or len(params) != 2*p_layers:
        raise ValueError("Expected gamma then beta for each layer")
    nodes = list(graph.nodes())
    qubits = list(cirq.LineQubit.range(len(nodes)))
    node_qubit = dict(zip(nodes, qubits))
    circuit = cirq.Circuit(cirq.H.on_each(*qubits))
    for layer in range(p_layers):
        gamma, beta = params[layer], params[p_layers+layer]
        circuit.append(cirq.ZZPowGate(exponent=-gamma/np.pi)(node_qubit[u], node_qubit[v])
                       for u, v in graph.edges())
        circuit.append(cirq.rx(2*beta).on_each(*qubits))
    if measure:
        circuit.append(cirq.measure(*qubits, key="result"))
    return circuit, nodes, qubits

def mean_maxcut(result, graph, nodes):
    columns = {node: i for i, node in enumerate(nodes)}
    bits = result.measurements["result"]
    if bits.shape[1] != len(nodes) or len(bits) == 0:
        raise ValueError("Measurement dimensions do not match the graph")
    cut_per_shot = np.zeros(len(bits))
    for u, v in graph.edges():
        cut_per_shot += bits[:, columns[u]] != bits[:, columns[v]]
    return float(np.mean(cut_per_shot))

graph = nx.Graph([("left", "center"), ("center", "right")])
qaoa, nodes, order = qaoa_circuit(graph, [0.4, 0.2], p_layers=1)
qaoa_result = cirq.Simulator(seed=42).run(qaoa, repetitions=1000)
cut = mean_maxcut(qaoa_result, graph, nodes)
assert 0 <= cut <= graph.number_of_edges()
```

Raw measurement columns avoid accidentally reversing big-endian histogram bits.
Node labels need not be consecutive integers. The example treats every edge as
weight 1; implement both weighted cost evolution and weighted scoring if weights
are scientifically relevant. For optimization minimize `-mean_maxcut(...)` and
validate the chosen parameters on independent shots. A noisy optimizer result
alone does not establish superiority over a classical baseline.

## Quantum phase estimation

This example accepts a one-qubit unitary gate and a one-qubit eigenstate
preparation. Counting qubits are ordered most-significant first; the measured
integer k estimates the eigenphase as `k / 2**n` for eigenvalue `exp(2*pi*i*phase)`.

```python
def qpe_circuit(unitary, eigenstate_prep, n_counting_qubits):
    if n_counting_qubits < 1 or cirq.num_qubits(unitary) != 1 or not cirq.has_unitary(unitary):
        raise ValueError("Expected a one-qubit unitary and positive counting width")
    counting = list(cirq.LineQubit.range(n_counting_qubits))
    target = cirq.LineQubit(n_counting_qubits)
    circuit = cirq.Circuit(eigenstate_prep(target), cirq.H.on_each(*counting))
    for i, control in enumerate(counting):
        power = 2**(n_counting_qubits-1-i)
        circuit.append((unitary**power).on(target).controlled_by(control))
    circuit.append(cirq.qft(*counting, inverse=True))
    circuit.append(cirq.measure(*counting, key="phase"))
    return circuit

phase_circuit = qpe_circuit(cirq.ZPowGate(exponent=0.75), cirq.X, 3)
phase_result = cirq.Simulator(seed=42).run(phase_circuit, repetitions=100)
assert phase_result.histogram(key="phase") == {3: 100}  # phase = 3/8
```

If the input is a superposition of eigenstates, outcomes follow their weights;
nonrepresentable phases spread across nearby bins. Test these cases before using
phase estimation on a scientific Hamiltonian. The short example does not supply
Hamiltonian simulation or arbitrary multi-qubit controlled powers.

## Expectation values and fidelity

```python
def calculate_expectation_value(circuit, observable, simulator, qubit_order):
    if not circuit.are_all_measurements_terminal():
        raise ValueError("Cannot remove mid-circuit measurements for this observable")
    preparation = cirq.drop_terminal_measurements(circuit)
    return float(np.real(simulator.simulate_expectation_values(
        preparation, observables=[observable], qubit_order=qubit_order
    )[0]))

def classical_distribution_fidelity(counts1, counts2):
    total1, total2 = sum(counts1.values()), sum(counts2.values())
    if total1 <= 0 or total2 <= 0:
        raise ValueError("Expected nonempty histograms")
    states = set(counts1) | set(counts2)
    return float(sum(np.sqrt(counts1.get(s, 0)/total1 * counts2.get(s, 0)/total2)
                     for s in states)**2)

bell_plus = np.array([1, 0, 0, 1]) / np.sqrt(2)
bell_minus = np.array([1, 0, 0, -1]) / np.sqrt(2)
assert np.isclose(cirq.fidelity(bell_plus, bell_minus), 0)
assert classical_distribution_fidelity({0: 50, 3: 50}, {0: 50, 3: 50}) == 1
```

Identical measurement histograms in one basis do not establish state fidelity or
process fidelity. Quantum state/process estimation needs sufficient measurement
settings and assumptions. The example above has orthogonal states but identical
computational-basis histograms. Plot convergence with evaluation index, and
landscapes with axes matching the parameter-array shape and units.

## ReCirq and parallel execution

[ReCirq](https://github.com/quantumlib/ReCirq) is a collection of research
applications/experiments, not a universal base class with a mandated project
layout. Pick the relevant upstream experiment and inspect its own dependencies
and data schemas; no ReCirq package environment was executed in this review.

A useful project layout separates task descriptions (immutable parameters and
seeds), circuit generation, execution, persisted results, and analysis. On macOS
or other spawn-based multiprocessing environments, put worker functions at module
scope and call pools under `if __name__ == "__main__":`. Give each worker its own
simulator and distinct reproducible seed; do not copy a seeded sampler into every
worker and count duplicated random streams as independent experiments. Hardware
clients require provider-specific concurrency limits and durable job tracking.

Sources: [parameter sweeps](https://quantumai.google/cirq/simulate/params),
[expectation values](https://quantumai.google/reference/python/cirq/Simulator),
[QFT](https://quantumai.google/reference/python/cirq/qft),
[quantum fidelity](https://quantumai.google/reference/python/cirq/fidelity),
[ReCirq repository](https://github.com/quantumlib/ReCirq).

````

<a id="resource-a049d36bd1f840e3"></a>

### `references/hardware.md`

<!-- embedded-resource: {"path":"references/hardware.md","encoding":"utf-8","bytes":12974,"sha256":"34a05865707bedaa1b63e14b052f190d1a1d57ea588db2d0698487bec7bc66b1"} -->
````markdown
# Hardware integration

Reviewed against Cirq 1.7.0 and current provider documentation on 2026-09-30.
Cloud snippets are **illustrative, not authenticated end-to-end tests**. They may
submit chargeable work, including remote simulators. Use a specifically selected
provider, assigned target, and shot budget. Local validation is demonstrated
separately and does not establish credentials or hardware availability.

## Device preparation and calibration

A `cirq.Circuit` does not accept `device=`. Choose physical qubits, compile to the
advertised target gateset, then validate. Sorted adjacent entries in a qubit list
need not be physically connected. This helper uses one actual device edge:

```python
import cirq
import cirq_google as cg
import numpy as np
import networkx as nx

def prepare_google_bell(device):
    a, b = next(iter(device.metadata.nx_graph.edges))
    circuit = cirq.Circuit(
        cirq.H(a), cirq.CNOT(a, b), cirq.measure(a, b, key="result")
    )
    target = device.metadata.compilation_target_gatesets[0]
    compiled = cirq.optimize_for_target_gateset(circuit, gateset=target)
    device.validate_circuit(compiled)
    return compiled

# Local topology/compiler check, no remote execution.
local_device = cg.engine.create_device_from_processor_id("willow_pink")
local_circuit = prepare_google_bell(local_device)
local_result = cirq.Simulator(seed=42).run(local_circuit, repetitions=100)
```

For larger logical circuits, use `cirq.RouteCQC(device.metadata.nx_graph)` and
preserve the returned initial and final permutations before compiling. See
[transformation.md](transformation.md). A connected set is not necessarily a path
or a grid; route to its actual induced graph.

```python
def select_connected_qubits(device, n_qubits):
    if n_qubits < 1:
        raise ValueError("Expected a positive qubit count")
    graph = device.metadata.nx_graph.to_undirected()
    for component in nx.connected_components(graph):
        if len(component) >= n_qubits:
            # A BFS prefix is connected, unlike an arbitrary node-list slice.
            root = min(component)
            return list(nx.bfs_tree(graph.subgraph(component), root))[:n_qubits]
    raise ValueError("No sufficiently large connected component")

def single_qubit_errors(calibration, metric="single_qubit_rb_average_error_per_gate"):
    if metric not in calibration:
        raise KeyError(f"Missing calibration metric: {metric}")
    # Metric -> {(qubit,): [value]}, not qubit -> metric -> value.
    return {qs[0]: float(values[0]) for qs, values in calibration[metric].items()
            if len(qs) == 1 and len(values) == 1 and np.isfinite(values[0])}
```

Use real available metric names and units. Lowest single-qubit error alone does
not select a good connected subgraph; include two-qubit errors and readout, and
record calibration timestamp. Missing metrics are missing data, not zero error.

## Google Quantum Engine

Requires a project and user approved for Quantum Computing Service, the
`quantum.googleapis.com` API enabled, appropriate IAM roles, and Application
Default Credentials. This uses Google's generated Quantum Engine client and
its resource names, not hand-built REST paths.

```bash
gcloud auth application-default login
# Set GOOGLE_CLOUD_PROJECT and GOOGLE_QUANTUM_PROCESSOR to assigned values.
```

Illustrative authenticated workflow:

```python
import os
import cirq_google as cg

engine = cg.Engine(project_id=os.environ["GOOGLE_CLOUD_PROJECT"])
print([p.processor_id for p in engine.list_processors()])
processor_id = os.environ["GOOGLE_QUANTUM_PROCESSOR"]
processor = engine.get_processor(processor_id)
device = processor.get_device()
circuit = prepare_google_bell(device)
sampler = engine.get_sampler(processor_id=processor_id)
# Submission; requires approved access and an intentional shot budget.
result = sampler.run(circuit, repetitions=100)
```

Do not default to `weber`, `willow`, or a bundled QVM processor name for cloud
submission. For an offline hardware-like workflow use the
[QVM example](simulation.md). Engine processor/program/job objects have distinct
interfaces; use provider job objects if you need durable job IDs and resumption,
not the generic `Sampler.run` result as if it were a job.

## IonQ API v0.4

`cirq-ionq==1.7.0` defaults to `https://api.ionq.co/v0.4` and reads `IONQ_API_KEY`.
The SDK sends `Authorization: apiKey ...`; do not substitute Bearer auth. A
configured `IONQ_REMOTE_HOST` overrides the default, so confirm its intended
host without printing credentials.

Illustrative submission:

```python
import os
import cirq_ionq as ionq

q0, q1 = cirq.LineQubit.range(2)
circuit = cirq.Circuit(cirq.H(q0), cirq.CNOT(q0, q1), cirq.measure(q0, q1, key="result"))
service = ionq.Service(api_version="v0.4")
# Set an available concrete backend from the IonQ console/API; "simulator" is remote.
target = os.environ["IONQ_TARGET"]
job = service.create_job(circuit, repetitions=100, target=target)
print(job.job_id(), job.status())
provider_result = job.results(timeout_seconds=300, polling_seconds=2)
result = provider_result.to_cirq_result()  # single-circuit job
```

Use `service.run(circuit, repetitions=100, target=target)` when only a Cirq result
is needed. The SDK's `target` argument becomes v0.4 `backend` in `POST /jobs`;
`repetitions` becomes `shots`, and the payload includes `type`, `input`, and
measurement metadata. `Job.results` polls `GET /jobs/{id}` and downloads
`/jobs/{id}/results/probabilities` (aggregated route for batch jobs). Simulator
probabilities may be sampled locally by the adapter; record this when interpreting
returned counts. `wait_until_complete()` is not a Cirq IonQ Job method.

Current v0.4 provider docs use `GET /backends` and backend-specific
`/backends/{backend}/characterizations/{characterization}`. The released
`Service.get_current_calibration()` still requests `/calibrations/current`, a
legacy path not listed in the current v0.4 contract. **Do not rely on that helper**
for current characterization; use the provider's documented backend/characterization
workflow. A successful SDK import does not verify that legacy endpoint. Discover
actual backend IDs rather than assuming the generic `qpu` alias is available.

The job list (`GET /jobs`) paginates using `limit` and a `next` cursor; stop when
response `next` is null. Do not apply job pagination assumptions to `/backends`. This guide submits a selected backend and does not implement custom
list pagination or assume an SDK helper repairs a changed service contract.

## Azure Quantum: separate supported environment

Current Microsoft guidance uses `qdk.azure.cirq.AzureQuantumService`. The released
QDK 1.32.3 and azure-quantum 3.13.0 Cirq extras require `cirq-core>=1.6.1,<1.7`
and `cirq-ionq>=1.6.1,<1.7`. Keep this environment separate from Cirq 1.7.0.

```bash
uv venv .venv-azure-cirq --python 3.13
uv pip install --python .venv-azure-cirq/bin/python "qdk[azure,cirq]==1.32.3" "azure-quantum==3.13.0"
```

Illustrative authenticated setup/submission:

```python
import os
from qdk.azure import Workspace
from qdk.azure.cirq import AzureQuantumService

workspace = Workspace(
    resource_id=os.environ["AZURE_QUANTUM_RESOURCE_ID"],
    location=os.environ["AZURE_QUANTUM_LOCATION"],
)
service = AzureQuantumService(workspace)
print([target.name for target in service.targets()])
job = service.create_job(
    program=circuit, repetitions=100, target=os.environ["AZURE_QUANTUM_TARGET"]
)
print(job.status())
provider_result = job.results()
```

Authenticate to the workspace with an Azure-supported credential flow. The
`program` keyword is required by this adapter; `circuit=` is not its run/create
argument. Discover compatible targets rather than hardcoding retired Honeywell
names. Workspace endpoints, identity tokens, storage, and provider conversion are
handled by the Azure SDK. Results may be provider-native; inspect their type
before using Cirq histogram methods. Released source/signatures and isolated imports were checked; no Azure job was
submitted in this review.

## AQT: Arnica workspace/resource API

Cirq 1.7.0 `AQTSampler` requires `workspace`, `resource`, and `access_token`.
Its base is `https://arnica.aqt.eu/api/v1/`, not `gateway.aqt.eu`. It uses Bearer
credentials, `GET /workspaces`, `POST /submit/{workspace}/{resource}`, and
`GET /result/{job_id}`. The current public OpenAPI returns the workspace list
without a pagination parameter. The SDK parses `job.job_id`, polls
`response.status` for `finished`/`error`, then reads `response.result["0"]` as shot
bit arrays. Select device versus simulator at construction, not `run(target=...)`.

Entirely local smoke example:

```python
import cirq_aqt
from cirq_aqt.aqt_device import get_aqt_device

device, qubits = get_aqt_device(2)
aqt_circuit = cirq.Circuit(cirq.XX(*qubits)**0.5)
device.validate_circuit(aqt_circuit)
aqt_local = cirq_aqt.AQTSamplerLocalSimulator(simulate_ideal=True)
aqt_result = aqt_local.run(aqt_circuit, repetitions=100)
print(aqt_result.histogram(key="m"))
```

The adapter implicitly measures every qubit at the end with key `m`; it supports
at most one explicit terminal measurement. Compile gates to the AQT gateset before
submission; arbitrary H/CNOT circuits are not directly native.

Illustrative authenticated setup (construction itself does not submit):

```python
import os
workspaces = cirq_aqt.AQTSampler.fetch_resources(os.environ["AQT_TOKEN"])
sampler = cirq_aqt.AQTSampler(
    workspace=os.environ["AQT_WORKSPACE"], resource=os.environ["AQT_RESOURCE"],
    access_token=os.environ["AQT_TOKEN"],
)
# sampler.run(aqt_circuit, repetitions=100) submits remote work.
```

The released adapter's requests and result-poll loop have no finite timeout.
The current API also returns `cancelled`, which this loop does not treat as
terminal. Use bounded external job supervision for actual remote runs and persist
job information; do not describe the adapter as having a configurable timeout.

## Pasqal: local device modeling; legacy remote adapter limitation

```python
import cirq_pasqal

qubits = [cirq.NamedQubit("a"), cirq.NamedQubit("b")]
device = cirq_pasqal.PasqalDevice(qubits=qubits)
pasqal_circuit = cirq.Circuit(cirq.X(qubits[0]), cirq.measure(*qubits, key="result"))
device.validate_circuit(pasqal_circuit)
pasqal_result = cirq.Simulator(seed=42).run(pasqal_circuit, repetitions=100)
```

The released `PasqalSampler` implements an old contract:
`POST {remote_host}/simulate/no-noise/submit` with Cirq JSON, raw Authorization and
Repetitions headers, a text task ID, then `GET /get-result/{id}` returning Cirq
JSON. Its requests explicitly disable TLS verification and its poll loop has no
timeout. Current Cirq provider documentation describes this API as private and
virtual-device-only. Current Pasqal Cloud SDK documentation uses a different
project/token-provider and batch/job contract. There is **no verified mapping**
from this adapter to `https://api.pasqal.cloud`; do not invent that endpoint or
send a cloud token to the legacy adapter. Use local modeling here and obtain a
currently supported integration from Pasqal for cloud execution.

## Data handling and batching

Persist target, circuit, parameters, qubit/measurement order, versions, shot count,
calibration provenance, durable job ID, and raw result. Generic `run_batch` returns
a list per circuit and a result per resolver; it need not submit as one provider
job. `run_async` returns an awaitable, not a concurrent Future with `.result()`.
Avoid unbounded concurrent submission and nested retries after an uncertain
submission response.

Readout mitigation requires measured calibration probabilities and uncertainty.
See [noise.md](noise.md); a placeholder function that returns uncorrected samples
must not be called an implemented mitigation routine.

## Official sources

- [Google access](https://quantumai.google/cirq/google/access) and [Engine](https://quantumai.google/reference/python/cirq_google/Engine)
- [Cirq 1.7.0 release](https://github.com/quantumlib/Cirq/releases/tag/v1.7.0)
- [IonQ create-job contract](https://docs.ionq.com/api-reference/v0.4/jobs/create-job), [backends](https://docs.ionq.com/api-reference/v0.4/backends/get-backends), [characterization](https://docs.ionq.com/api-reference/v0.4/backends/get-a-characterization)
- [Azure current quickstart](https://learn.microsoft.com/en-us/azure/quantum/quickstart-microsoft-cirq), [QDK metadata](https://pypi.org/pypi/qdk/1.32.3/json), [Azure metadata](https://pypi.org/pypi/azure-quantum/3.13.0/json)
- [AQT public OpenAPI](https://arnica.aqt.eu/api/v1/openapi.json) and [released adapter](https://github.com/quantumlib/Cirq/blob/v1.7.0/cirq-aqt/cirq_aqt/aqt_sampler.py)
- [Pasqal Cirq sampler](https://quantumai.google/cirq/hardware/pasqal/sampler), [released source](https://github.com/quantumlib/Cirq/blob/v1.7.0/cirq-pasqal/cirq_pasqal/pasqal_sampler.py), [current Cloud SDK](https://docs.pasqal.com/cloud/pasqal-cloud/api/sdk/)

````

<a id="resource-40667fc69cc21829"></a>

### `references/noise.md`

<!-- embedded-resource: {"path":"references/noise.md","encoding":"utf-8","bytes":10583,"sha256":"3ac62117f56980e3741d76c204dd44893b1ae5c524de0b593486a827d166a4d2"} -->
````markdown
# Noise modeling and mitigation

Examples target Cirq 1.7.0 and small local systems. Noise assumptions are part of
the scientific model: specify gate durations, idle evolution, readout, qubit
order, and calibration date. A phenomenological channel is not a complete
hardware characterization.

## Channels and their parameters

```python
import cirq
import numpy as np
from scipy.optimize import curve_fit

q = cirq.LineQubit(0)
simulator = cirq.DensityMatrixSimulator(dtype=np.complex128, seed=42)
channels = [
    cirq.depolarize(p=0.01),
    cirq.amplitude_damp(gamma=0.1),
    cirq.phase_damp(gamma=0.1),
    cirq.bit_flip(p=0.01),
    cirq.phase_flip(p=0.01),
    cirq.generalized_amplitude_damp(p=0.8, gamma=0.2),
]
for channel in channels:
    rho = simulator.simulate(cirq.Circuit(cirq.H(q), channel(q))).final_density_matrix
    assert np.isclose(np.trace(rho), 1)
    assert np.linalg.eigvalsh(rho).min() >= -1e-10
```

- `depolarize(p)` applies a nonidentity Pauli with total probability p; p is not
  directly the average gate infidelity. With `n_qubits=2` it is a joint channel,
  different from independent one-qubit channels on the pair.
- `amplitude_damp(gamma)` decays |1> to |0> with probability gamma.
- `phase_damp(gamma)` multiplies off-diagonal entries by `sqrt(1-gamma)`.
- `generalized_amplitude_damp(p, gamma)` has decay probability `p*gamma` and
  excitation probability `(1-p)*gamma`; p weights the relaxation branch.
- `cirq.reset(q)` resets to |0>. To prepare |1>, reset and then apply X.

## Gate-specific and qubit-specific noise

```python
class GateNoise(cirq.NoiseModel):
    def noisy_operation(self, op):
        if cirq.is_measurement(op):
            return op  # model readout separately
        n = len(op.qubits)
        if n in (1, 2) and cirq.has_unitary(op):
            p = 0.001 if n == 1 else 0.01
            return [op, cirq.depolarize(p, n_qubits=n).on(*op.qubits)]
        return op

class QubitSpecificNoise(cirq.NoiseModel):
    def __init__(self, qubit_noise_map):
        self.qubit_noise_map = qubit_noise_map

    def noisy_operation(self, op):
        if cirq.is_measurement(op):
            return op
        return [op, [self.qubit_noise_map[q](q) for q in op.qubits
                     if q in self.qubit_noise_map]]

circuit = cirq.Circuit(cirq.H(q), cirq.measure(q, key="result"))
noisy_circuit = circuit.with_noise(GateNoise())
result = simulator.run(noisy_circuit, repetitions=1000)
```

`with_noise` handles the returned operation tree and time ordering. Do not collect
an operation and its following noise on the same qubit into one `Moment` (overlap
is invalid). Gate-based models above omit idle-qubit noise. A constant model
`cirq.ConstantQubitNoiseModel(cirq.depolarize(0.01))` instead adds a layer to every
system qubit after every nonvirtual moment, including measurement moments.

## Relaxation with T1 and T2

For zero-temperature Markovian relaxation, `1/Tphi = 1/T2 - 1/(2*T1)` and the
phase-damping parameter is `1-exp(-2*t/Tphi)`. Using `1-exp(-t/T2)` as phase damping
in addition to amplitude damping double counts relaxation and gives the wrong
coherence decay. The following fixed-duration model is deliberately local to each
operation; a scheduled hardware model must also account for idle intervals.

```python
class ThermalNoise(cirq.NoiseModel):
    def __init__(self, T1, T2, gate_time):
        values = np.asarray([T1, T2, gate_time], dtype=float)
        if not np.all(np.isfinite(values)) or T1 <= 0 or T2 <= 0 or gate_time < 0:
            raise ValueError("Use finite positive T1/T2 and nonnegative duration")
        if T2 > 2*T1:
            raise ValueError("This relaxation model requires T2 <= 2*T1")
        self.gamma_amp = -np.expm1(-gate_time/T1)
        inverse_Tphi = max(0.0, 1/T2 - 1/(2*T1))
        self.gamma_phase = -np.expm1(-2*gate_time*inverse_Tphi)

    def noisy_operation(self, op):
        if cirq.is_measurement(op):
            return op
        return [op, [
            [cirq.amplitude_damp(self.gamma_amp)(q), cirq.phase_damp(self.gamma_phase)(q)]
            for q in op.qubits
        ]]

thermal = ThermalNoise(T1=50e-6, T2=30e-6, gate_time=25e-9)
thermal_circuit = cirq.Circuit(cirq.I(q)).with_noise(thermal)
plus = np.array([1, 1], dtype=complex) / np.sqrt(2)
thermal_rho = simulator.simulate(thermal_circuit, initial_state=plus).final_density_matrix
np.testing.assert_allclose(thermal_rho[0, 1], 0.5*np.exp(-25e-9/30e-6), atol=1e-12)
```

## Asymmetric classical readout errors

Cirq's confusion matrix has **rows = true state, columns = recorded state**.
Do not average asymmetric errors into one bit-flip probability.

```python
p1_given_0, p0_given_1 = 0.01, 0.20
confusion = np.array([[1-p1_given_0, p1_given_0], [p0_given_1, 1-p0_given_1]])
measurement = cirq.measure(q, key="result", confusion_map={(0,): confusion})
readout_result = cirq.Simulator(seed=42).run(
    cirq.Circuit(cirq.X(q), measurement), repetitions=2000
)
```

The tuple `(0,)` selects a position within the measurement, not the numerical
coordinate of a qubit. For column probability vectors, observed = confusion.T @
true. Correlated readout needs a joint matrix, and full n-qubit calibration scales
as `2**n` prepared states.

```python
def mitigate_readout_probabilities(measured_probs, confusion):
    measured_probs = np.asarray(measured_probs, dtype=float)
    confusion = np.asarray(confusion, dtype=float)
    if confusion.shape != (len(measured_probs), len(measured_probs)):
        raise ValueError("Confusion matrix and outcome vector dimensions differ")
    if (not np.all(np.isfinite(confusion)) or np.any(confusion < 0)
            or not np.allclose(confusion.sum(axis=1), 1)):
        raise ValueError("Expected a row-stochastic confusion matrix")
    if (not np.all(np.isfinite(measured_probs)) or np.any(measured_probs < 0)
            or not np.isclose(measured_probs.sum(), 1)):
        raise ValueError("Expected normalized measured probabilities")
    if np.linalg.cond(confusion) > 1e8:
        raise ValueError("Readout correction is ill-conditioned")
    # May contain negative entries from shot noise; retain as quasi-probabilities.
    return np.linalg.solve(confusion.T, measured_probs)

true_probs = np.array([0.25, 0.75])
corrected = mitigate_readout_probabilities(confusion.T @ true_probs, confusion)
np.testing.assert_allclose(corrected, true_probs)
```

Do not silently clip negatives, round to integer counts, or discard mass. Report
uncertainty from both experimental and calibration shots; use a constrained fit
if physical probabilities are required, explicitly reporting its assumptions.

## Benchmarking

Use an actual Clifford sequence followed by its inverse for randomized
benchmarking. Random Pauli/H/S gates without inversion are not an RB experiment.
Cirq supplies a single-qubit RB workflow:

```python
rb = cirq.experiments.single_qubit_rb(
    cirq.Simulator(seed=42), q,
    parameters=cirq.experiments.RBParameters(
        num_clifford_range=[2, 4, 8, 16], num_circuits=3, repetitions=100,
    ),
    rng_or_seed=42,
)
print(rb.data)
```

This ideal smoke example checks survival, not a reliable hardware error estimate.
For real RB, sample enough independent Clifford sequences at multiple lengths,
fit `A*p**m+B`, and report uncertainty and the gate/Clifford convention. Avoid
extracting a fit from an all-one ideal curve.

For linear XEB, the estimator is `D * mean(p_ideal(observed_bitstrings)) - 1`.
It is not the logarithmic cross-entropy formula. Use Cirq's implementation:

```python
q0, q1 = cirq.LineQubit.range(2)
ideal = cirq.Circuit(cirq.ry(0.4)(q0), cirq.rx(0.8)(q1), cirq.CZ(q0, q1))
samples = cirq.Simulator(seed=42).run(
    ideal + cirq.Circuit(cirq.measure(q0, q1, key="result")), repetitions=100
)
bitstrings = [cirq.big_endian_bits_to_int(row) for row in samples.measurements["result"]]
xeb = cirq.experiments.xeb_fidelity(ideal, bitstrings, qubit_order=[q0, q1])
```

The tiny example is an API smoke test, not a suitable random-circuit ensemble
for interpreting XEB as circuit fidelity. Finite-sample estimates need not stay
in [0,1]. Preserve ideal circuit and measured qubit ordering.

## Zero-noise extrapolation and cancellation

For a simulation study, vary a specified noise parameter while keeping the ideal
circuit and observable fixed. Hardware ZNE instead needs a justified way to
scale physical noise, such as characterized gate folding. A fit can amplify
statistical/model error and does not prove error mitigation worked.

```python
def extrapolate_exponential(noise_levels, expectation_values):
    x, y = np.asarray(noise_levels, float), np.asarray(expectation_values, float)
    if x.ndim != 1 or y.shape != x.shape or len(np.unique(x)) < 4:
        raise ValueError("Need at least four distinct noise levels and matched values")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)) or np.any(x < 0):
        raise ValueError("Expected finite nonnegative levels and finite expectations")
    def model(x, a, b, c):
        return a*np.exp(-b*x) + c
    fit, covariance = curve_fit(model, x, y, p0=[0.8, 1.0, 0.0], maxfev=10000)
    return float(model(0.0, *fit)), fit, covariance
```

The zero-noise value is **a+c**, not the asymptote c. Compare fit families, hold
out noise levels, and propagate measurement uncertainty. Probabilistic error
cancellation needs a characterized implementable noisy operation basis and
quasi-probability sampling weights; it cannot be implemented by an unspecified
scalar inverse error rate.

## Google noise and plots

Use `cirq_google.engine.load_device_noise_properties(processor_id)` for bundled
median data, then `NoiseModelFromGoogleNoiseProperties`. See the fully local QVM
in [simulation.md](simulation.md). Live `get_device_specification()` supplies
constraints, not noise properties. Calibration maps use metric names as keys,
then qubit tuples to lists of values; inspect metric names/units before plotting.

For GridQubit heatmaps, missing calibration values should be NaN/masked, never
zero error. Keep calibration date, gate definition, and units in the figure.

Sources: [channels and measurements](https://quantumai.google/cirq/noise/representing_noise),
[phase damping](https://quantumai.google/reference/python/cirq/PhaseDampingChannel),
[RB](https://github.com/quantumlib/Cirq/blob/v1.7.0/cirq-core/cirq/experiments/qubit_characterizations.py),
[XEB](https://github.com/quantumlib/Cirq/blob/v1.7.0/cirq-core/cirq/experiments/fidelity_estimation.py),
[Google QVM](https://quantumai.google/cirq/simulate/quantum_virtual_machine).

````

<a id="resource-00e67b048597c58b"></a>

### `references/review.md`

<!-- embedded-resource: {"path":"references/review.md","encoding":"utf-8","bytes":5979,"sha256":"a8822f8f8afd52d1b4b661c5b66f38f1f1fcd74b49812b1890424165286b46d7"} -->
````markdown
# Cirq review evidence

Reviewed 2026-09-30. Local target: Cirq and its vendor packages **1.7.0** on
Python 3.13. The official release adds IonQ v0.4 support and retains Python 3.11+
compatibility. Azure is checked separately with **qdk 1.32.3**, **azure-quantum
3.13.0**, and their required **Cirq 1.6.1** stack.

## Executed locally

The repository suite at `tests/cirq/test_examples.py` executes the main Python
examples and all local reference examples, with these scientific checks:

- Bell state amplitudes, measurement support, density matrices, reduced states,
  parameter Product/Zip sweeps, noisy ensembles, and Clifford simulation.
- Matrix-gate unitarity, QASM/JSON parsing, QFT equivalence for 2-4 qubits, and
  qutrit cyclic evolution.
- Custom H decomposition, CZ compilation of independent random 4x4 unitaries,
  routing with final permutations, and local Google device validation.
- T1 population and T2 coherence decay, invalid relaxation inputs, asymmetric
  readout-matrix orientation, singular calibration rejection, and ZNE intercept.
- Current `single_qubit_rb`/`RBParameters`, linear XEB API, VQE against exact
  diagonalization, reversed observable ordering, MaxCut angle/sign/node mapping,
  and all eight exactly representable three-bit QPE phases.
- Two-qubit Willow QVM using bundled median noise, AQT's offline ideal simulator,
  and a local Pasqal NamedQubit device. No QPU or remote simulator jobs.

The isolated Azure environment was imported and signatures were inspected:
`qdk.azure.Workspace`, `qdk.azure.cirq.AzureQuantumService`, `create_job(program=...)`,
and `run(program=...)`; a local Cirq 1.6.1 Bell circuit passed. No workspace was
accessed and no Azure job was submitted. Installation compatibility and Python
signatures do not establish live authentication or service behavior.

## Provider contract findings

| Provider | Evidence and limit |
| --- | --- |
| Google | Current access/IAM/project documentation and 1.7.0 Engine source reviewed; local QVM/device compilation executed. Actual project membership, assigned processor, live calibration, and jobs untested. |
| IonQ | Current v0.4 job/backend/characterization/result documentation plus installed 1.7.0 client source checked. `target` maps to `backend`; apiKey auth, job polling and probability result routes confirmed in source. Old calibration helper still uses `/calibrations/current`, absent from current v0.4 documentation; removed as a recommended workflow. No authenticated request made. |
| AQT | Live public OpenAPI **1.1.1** and 1.7.0 adapter source agree on Arnica workspace/resource submission, Bearer auth, and result polling. Offline ideal sampler executed. Released HTTP/polling code has no finite timeout and does not terminate on the current API's `cancelled` state. No authenticated workspace/result request or job. |
| Azure | Current Microsoft quickstart, both released distributions' dependency metadata and source, and isolated import/signature check. Current Cirq extra requires `<1.7`; separate environment documented. Targets/auth/results untested against a workspace. |
| Pasqal | Released sampler source and current official provider/Cloud SDK documentation checked. Legacy raw-Authorization/Cirq-JSON simulator routes are not a verified current Cloud contract; TLS verification is disabled in that adapter. Removed guessed cloud host and remote execution recipe; local device validated only. |

ReCirq's current repository was reviewed for its role as a collection of
research experiments; no ReCirq experiment dependency stack or research dataset
was installed. Toy VQE, QAOA and XEB examples are scoped as API/numerical checks,
not validated chemistry, optimization advantage, or hardware-fidelity claims.

## Official sources

- [Cirq 1.7.0 release](https://github.com/quantumlib/Cirq/releases/tag/v1.7.0)
- [Cirq release metadata](https://pypi.org/pypi/cirq/1.7.0/json)
- [Simulation](https://quantumai.google/cirq/simulate/simulation), [sweeps](https://quantumai.google/cirq/simulate/params), [partial trace](https://quantumai.google/reference/python/cirq/partial_trace)
- [Transformers](https://quantumai.google/cirq/transform/transformers), [RouteCQC](https://quantumai.google/reference/python/cirq/RouteCQC), [MatrixGate](https://quantumai.google/reference/python/cirq/MatrixGate)
- [Noise representation](https://quantumai.google/cirq/noise/representing_noise), [phase damping](https://quantumai.google/reference/python/cirq/PhaseDampingChannel)
- [Released RB implementation](https://github.com/quantumlib/Cirq/blob/v1.7.0/cirq-core/cirq/experiments/qubit_characterizations.py), [released fidelity estimators](https://github.com/quantumlib/Cirq/blob/v1.7.0/cirq-core/cirq/experiments/fidelity_estimation.py)
- [Google QVM](https://quantumai.google/cirq/simulate/quantum_virtual_machine), [access](https://quantumai.google/cirq/google/access)
- [IonQ create job](https://docs.ionq.com/api-reference/v0.4/jobs/create-job), [list jobs](https://docs.ionq.com/api-reference/v0.4/jobs/get-jobs), [result formats](https://docs.ionq.com/api-reference/v0.4/schemas/results-formats), [backends](https://docs.ionq.com/api-reference/v0.4/backends/get-backends), [characterization](https://docs.ionq.com/api-reference/v0.4/backends/get-a-characterization)
- [AQT OpenAPI](https://arnica.aqt.eu/api/v1/openapi.json), [released adapter](https://github.com/quantumlib/Cirq/blob/v1.7.0/cirq-aqt/cirq_aqt/aqt_sampler.py)
- [Azure quickstart](https://learn.microsoft.com/en-us/azure/quantum/quickstart-microsoft-cirq), [QDK metadata](https://pypi.org/pypi/qdk/1.32.3/json), [Azure metadata](https://pypi.org/pypi/azure-quantum/3.13.0/json)
- [Pasqal legacy sampler](https://quantumai.google/cirq/hardware/pasqal/sampler), [released adapter](https://github.com/quantumlib/Cirq/blob/v1.7.0/cirq-pasqal/cirq_pasqal/pasqal_sampler.py), [current Cloud SDK](https://docs.pasqal.com/cloud/pasqal-cloud/api/sdk/)
- [ReCirq](https://github.com/quantumlib/ReCirq)

````

<a id="resource-f1376b2fb8b364f8"></a>

### `references/simulation.md`

<!-- embedded-resource: {"path":"references/simulation.md","encoding":"utf-8","bytes":7504,"sha256":"70a3ab8f6fc192f2f883e26a27d9248b60a04eae30a852527aebe9040eed7ef8"} -->
````markdown
# Simulation in Cirq

These examples target Cirq 1.7.0. Run the blocks in order. Local simulations need
no provider credentials. Keep preparation circuits separate from measurement
circuits so a sampled collapse is not mistaken for an unmeasured final state.

## State vectors, density matrices, and samples

```python
import cirq
import numpy as np
import sympy

qubits = list(cirq.LineQubit.range(2))
q0, q1 = qubits
preparation = cirq.Circuit(cirq.H(q0), cirq.CNOT(q0, q1))
measured = preparation + cirq.Circuit(cirq.measure(*qubits, key="result"))
simulator = cirq.Simulator(seed=42, dtype=np.complex128)

state = simulator.simulate(preparation, qubit_order=qubits).final_state_vector
np.testing.assert_allclose(np.abs(state)**2, [0.5, 0, 0, 0.5])
result = simulator.run(measured, repetitions=1000)
print(result.histogram(key="result"))  # only 0 (00) and 3 (11)
assert result.measurements["result"].shape == (1000, 2)

density_sim = cirq.DensityMatrixSimulator(dtype=np.complex128, seed=42)
rho = density_sim.simulate(preparation, qubit_order=qubits).final_density_matrix
np.testing.assert_allclose(rho, np.outer(state, state.conj()))
```

`run` returns sampled measurement data. `simulate` returns the final quantum state;
if the circuit contains measurements, it simulates their collapse. To obtain an
ensemble state after unobserved measurements, use `cirq.dephase_measurements`
and a density matrix simulator (classical feedback requires separate handling).
Histogram integers are big-endian in the measurement's qubit argument order.

## Expectation values and reduced states

```python
observable = cirq.Z(q0) * cirq.Z(q1)
expectation = simulator.simulate_expectation_values(
    preparation, observables=[observable], qubit_order=qubits
)[0]
assert np.isclose(expectation, 1)

# Reduced state of q0 from a pure state, in the explicit order above.
reduced = cirq.density_matrix_from_state_vector(state, indices=[0], qid_shape=(2, 2))
np.testing.assert_allclose(reduced, np.eye(2) / 2)

# partial_trace expects a tensor with one ket and one bra axis per subsystem.
reduced_from_rho = cirq.partial_trace(rho.reshape(2, 2, 2, 2), keep_indices=[0])
np.testing.assert_allclose(reduced_from_rho, reduced)
```

Only drop **terminal** measurements when computing pre-measurement observables.
Removing mid-circuit measurements changes the computation. A `Simulator` result
has `final_state_vector`, whereas a `DensityMatrixSimulator` result has
`final_density_matrix`; do not mix these result interfaces.

## Parameter sweeps

```python
theta, phi = sympy.symbols("theta phi")
parameterized = cirq.Circuit(
    cirq.ry(theta)(q0), cirq.rx(phi)(q1),
    cirq.measure(q0, q1, key="result"),
)
product_sweep = cirq.Product(
    cirq.Linspace("theta", 0, np.pi, 3),
    cirq.Linspace("phi", 0, 2*np.pi, 4),
)
results = simulator.run_sweep(parameterized, params=product_sweep, repetitions=100)
assert len(results) == 12
paired_sweep = cirq.Zip(
    cirq.Linspace("theta", 0, np.pi, 3),
    cirq.Linspace("phi", 0, 2*np.pi, 3),
)
paired_results = simulator.run_sweep(parameterized, params=paired_sweep, repetitions=100)
assert len(paired_results) == 3
```

Sampling requires measurements. For measurement-free circuits use `simulate_sweep`
or `simulate_expectation_values_sweep`. Product sweeps evaluate every combination;
Zip sweeps pair values and stop at the shortest constituent sweep.

## Noisy simulation

```python
noisy = preparation.with_noise(cirq.depolarize(p=0.01))
noisy_rho = density_sim.simulate(noisy, qubit_order=qubits).final_density_matrix
assert np.isclose(np.trace(noisy_rho), 1)
assert np.linalg.eigvalsh(noisy_rho).min() >= -1e-10
noisy_samples = density_sim.run(
    noisy + cirq.Circuit(cirq.measure(*qubits, key="result")), repetitions=1000
)
```

`with_noise(channel)` inserts a constant noise layer on **all system qubits after
each moment**, including idle qubits and measurement moments. It is a toy model,
not automatically a calibrated gate-duration model. See [noise.md](noise.md) for
gate-specific, relaxation, and asymmetric readout examples.

`cirq.Simulator` can sample noisy trajectories for supported channels. Each
trajectory has a pure state; averaging many trajectories approximates the mixed
state. `DensityMatrixSimulator` propagates the ensemble density matrix directly.
The measurement sampling still has finite-shot uncertainty in both cases.

## Moment steps and initial states

```python
for index, step in enumerate(simulator.simulate_moment_steps(preparation, qubit_order=qubits)):
    print(index, step.state_vector())

bell_initial_state = np.array([1, 0, 0, 1], dtype=complex) / np.sqrt(2)
initial_result = simulator.simulate(
    cirq.Circuit(cirq.I.on_each(*qubits)),
    initial_state=bell_initial_state, qubit_order=qubits,
)
np.testing.assert_allclose(initial_result.final_state_vector, bell_initial_state)
```

## Local Google Quantum Virtual Machine

The released package bundles historical/median calibration data. A QVM emulates
those data, not the currently assigned live processor. No Google Cloud project,
credentials, or hardware submission is needed here. Only simulate the two qubits
used by the circuit; do not initialize the entire device density matrix.

```python
import cirq_google as cg

available = cg.engine.list_virtual_processors()
processor_id = "willow_pink"  # present in Cirq 1.7.0; inspect available before changing
assert processor_id in available
virtual_engine = cg.engine.create_default_noisy_quantum_virtual_machine(
    processor_id, simulator_class=cirq.DensityMatrixSimulator, seed=42,
)
device = virtual_engine.get_processor(processor_id).get_device()
a, b = next(iter(device.metadata.nx_graph.edges))
virtual_circuit = cirq.Circuit(
    cirq.H(a), cirq.CNOT(a, b), cirq.measure(a, b, key="result")
)
compiled = cirq.optimize_for_target_gateset(
    virtual_circuit, gateset=device.metadata.compilation_target_gatesets[0]
)
device.validate_circuit(compiled)
virtual_result = virtual_engine.get_sampler(processor_id).run(compiled, repetitions=100)
```

For direct use of the bundled noise properties:
`cg.engine.load_device_noise_properties(processor_id)` returns the object needed
by `cg.NoiseModelFromGoogleNoiseProperties`. An Engine `DeviceSpecification`
protobuf is **not** a `GoogleNoiseProperties` object. For live calibration, the
conversion also needs valid gate durations; consult the processor-specific noise
documentation before substituting historical values.

## Resource choice and visualization

A dense n-qubit state vector stores `2**n` complex numbers; a density matrix stores
`4**n`. Multiply by `np.dtype(dtype).itemsize` for the array alone, then allow for
scratch memory. Do not promise a qubit limit without checking the machine and
simulator. For Clifford-only circuits use `cirq.CliffordSimulator`:

```python
clifford_result = cirq.CliffordSimulator(seed=42).run(measured, repetitions=100)
assert set(clifford_result.histogram(key="result")) <= {0, 3}
```

Plot state probabilities as `np.abs(state)**2`, or sampled histogram counts,
labeling which quantity is shown. Preserve the qubit order in axis labels and
record seeds, dtype, shot count, package version, and noise parameters.

Sources: [simulation](https://quantumai.google/cirq/simulate/simulation),
[QVM](https://quantumai.google/cirq/simulate/quantum_virtual_machine),
[partial trace](https://quantumai.google/reference/python/cirq/partial_trace),
[noise representation](https://quantumai.google/cirq/noise/representing_noise).

````

<a id="resource-7899df4191d963ba"></a>

### `references/transformation.md`

<!-- embedded-resource: {"path":"references/transformation.md","encoding":"utf-8","bytes":6239,"sha256":"6255d29e6f7c8d62f3e9027004b94e9eb490b1c9cc44f06e8c0a7f4f54b5605f"} -->
````markdown
# Circuit transformations

Target: Cirq 1.7.0. The examples below use small unitary circuits so equivalence
can be checked exactly. For measurement/feed-forward circuits, validate outcome
semantics separately; a unitary comparison does not apply.

## Compile and simplify

```python
import cirq
import numpy as np
import networkx as nx

qubits = list(cirq.LineQubit.range(3))
q0, q1, q2 = qubits
circuit = cirq.Circuit(cirq.H(q0), cirq.CNOT(q0, q2), cirq.T(q1))
compiled = cirq.optimize_for_target_gateset(circuit, gateset=cirq.CZTargetGateset())
cirq.testing.assert_allclose_up_to_global_phase(
    cirq.unitary(circuit), cirq.unitary(compiled), atol=1e-7
)

@cirq.transformer
def optimization_pipeline(circuit, *, context=None):
    circuit = cirq.merge_single_qubit_gates_to_phxz(circuit, context=context)
    circuit = cirq.drop_negligible_operations(circuit, context=context, atol=1e-8)
    circuit = cirq.eject_z(circuit, context=context)
    return cirq.drop_empty_moments(circuit, context=context)

optimized = optimization_pipeline(circuit)
cirq.testing.assert_allclose_up_to_global_phase(
    cirq.unitary(circuit), cirq.unitary(optimized), atol=1e-7
)
print("Moments:", len(circuit), "->", len(optimized))
```

Compilation to a gateset does not ensure device connectivity. A validation
`Gateset` is not necessarily a `CompilationTargetGateset`; choose a compiler
explicitly, or use the device's advertised `compilation_target_gatesets`. Preserve
routing maps, then compile and call `device.validate_circuit`.

Dropping tiny rotations is approximate and its error accumulates; set a tolerance
appropriate to the full circuit, not just an individual gate. Gate count and
moment count are useful diagnostics, not a substitute for calibrated duration.

## Custom transformers that preserve the circuit

Do not delete arbitrary Z gates or replace H with Ry(pi/2) alone. The latter needs
a Z first: matrix multiplication gives Ry(pi/2) Z = H.

```python
@cirq.transformer(add_deep_support=True)
class HToZRy:
    def __call__(self, circuit, *, context=None):
        def map_op(op, _):
            # Only untagged exact H; fractional H powers and controls are unchanged.
            if op.gate == cirq.H and not op.tags:
                q = op.qubits[0]
                return [cirq.Z(q), cirq.ry(np.pi / 2)(q)]
            return op

        ignored = () if context is None else context.tags_to_ignore
        return cirq.map_operations_and_unroll(circuit, map_op, tags_to_ignore=ignored)

transformed = HToZRy()(circuit)
cirq.testing.assert_allclose_up_to_global_phase(
    cirq.unitary(circuit), cirq.unitary(transformed), atol=1e-7
)
```

## Analytical two-qubit compilation

Use the public matrix compiler rather than manually reconstructing KAK
interaction angles. The input is a 4x4 two-qubit unitary, not a 2x2 matrix.

```python
def compile_two_qubit_unitary(unitary, qubits):
    if len(qubits) != 2 or np.shape(unitary) != (4, 4):
        raise ValueError("Expected two qubits and a 4x4 unitary")
    return cirq.Circuit(cirq.two_qubit_matrix_to_cz_operations(
        qubits[0], qubits[1], unitary, allow_partial_czs=False
    ))

matrix = cirq.unitary(cirq.FSimGate(theta=0.31, phi=0.17))
decomposed = compile_two_qubit_unitary(matrix, [q0, q1])
cirq.testing.assert_allclose_up_to_global_phase(matrix, cirq.unitary(decomposed), atol=1e-7)
```

For custom decomposable gates implement `_decompose_`; confirm the resulting
unitary against an independent target matrix (for example `cirq.CCNOT`).
`cirq.decompose` returns operations; wrap them in `cirq.Circuit` when needed.

## Routing and final qubit permutations

```python
graph = nx.path_graph(qubits)
router = cirq.RouteCQC(graph)
routed, initial_map, final_swap_map = router.route_circuit(circuit)
cirq.testing.assert_circuits_have_same_unitary_given_final_permutation(
    routed, circuit.transform_qubits(initial_map), final_swap_map
)
assert all(len(op.qubits) < 2 or graph.has_edge(*op.qubits)
           for op in routed.all_operations())
```

`initial_map` maps logical inputs to physical qubits; `final_swap_map` records the
final physical permutation. The final position of logical `q` is
`final_swap_map[initial_map[q]]`. Preserve this when adding readout after routing
or comparing states. If readout was already part of the routed circuit, its
measurement keys/order travel with it; do not blindly permute results again.

RouteCQC requires multi-qubit operations to have been decomposed to at most two
qubits (including nested circuit operations as documented). For directed graphs,
also check the final native gate directions. Manually inserting SWAPs without
updating subsequent operations changes the algorithm.

## Measurement transformations

- `cirq.drop_terminal_measurements(circuit)` removes eligible terminal
  measurements, to inspect the pre-measurement state.
- `cirq.dephase_measurements(circuit)` replaces measurements with dephasing
  channels for ensemble density-matrix calculations. It does not align or move
  measurements and does not produce readout samples.
- Classical controls need `cirq.defer_measurements` before dephasing; deferral
  introduces ancillas, which changes memory requirements and output support.

Never remove operations merely because they are after a measurement. Reset,
feed-forward, and repeated measurements can be essential parts of the algorithm.

## Google device example, entirely local

```python
import cirq_google as cg

device = cg.Sycamore
routed, initial_map, final_swap_map = cirq.RouteCQC(
    device.metadata.nx_graph
).route_circuit(circuit)
compiled_for_device = cirq.optimize_for_target_gateset(
    routed, gateset=cg.SycamoreTargetGateset()
)
device.validate_circuit(compiled_for_device)
```

The bundled Sycamore model is useful for local topology checks; it does not
establish access or describe every currently assigned Google processor.

Sources: [transformers](https://quantumai.google/cirq/transform/transformers),
[RouteCQC](https://quantumai.google/reference/python/cirq/RouteCQC),
[two-qubit compilation](https://quantumai.google/reference/python/cirq/two_qubit_matrix_to_cz_operations),
[dephasing measurements](https://quantumai.google/reference/python/cirq/dephase_measurements).

````
