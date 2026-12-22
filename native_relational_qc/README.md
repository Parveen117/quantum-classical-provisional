# Native Relational Quantum Calculator

An exact, bounded circuit calculator with rational coefficients, certified
outward decimal enclosures and explicit resource limits. The integrated tree
includes the flat field, full-register and record-conditioned phase estimation,
jet learner, active observer, and photonic model calculations. These are local
ideal-model computations; structured wide registers do not establish general
2056-qubit simulation or a quantum speed advantage.

**[Which gate order did a Bell pair experience?](BELL_MEMORY.md)** H then S and S then H have the same local readings and the same ZZ expectation. XZ distinguishes them. The exact simulator identifies 24 ideal Clifford actions in six fixed settings or at most five adaptive settings. A conventional adaptive scan ties the 3.5-setting mean. [Theory citations and scope](BELL_MEMORY.md#where-the-framework-enters) · [Replay certificate](bell_memory_certificate.json).

## Observation completion and phase recognition

The [relational phase-recognition experiment](RELATIONAL_QUANTUM_CALCULATOR.md) calls the existing exact backend and certifies minimal observation sets for a declared eight-phase GHZ family, with all 80 expectations matching the analytic reference at widths 2 and 2,056. It refuses unresolved phase claims. Use `python3.12 native_relational_qc/relational_quantum_calculator.py --verify native_relational_qc/relational_quantum_result.json` from the repository root after installing the package. This does not claim physical qubits, arbitrary-wide simulation or hardware performance.

The [finite-shot comparison](relational_quantum_comparison_methodology.md) evaluates matched measurement policies under exact in-family confidence bounds and deliberately tests states outside the declared family. It records severe model-mismatch failure; no physical or unrestricted performance claim follows.

## Install and run

Python 3.12 is tested in CI both with and without Qiskit; Python 3.11 is also supported.
The installed core depends only on NumPy.

```bash
python3.12 -m venv .venv
. .venv/bin/activate
pip install .                  # NumPy-only core
pip install '.[qiskit]'       # optional offline Qiskit adapters
nrqc check native_relational_qc/calculator_examples/bell.json
nrqc calculate native_relational_qc/calculator_examples/bell.json
nrqc certify --out certification.json
nrqc observer-cycle --cycles 3
nrqc synthesize native_relational_qc/calculator_examples/bell_goal.json
nrqc learn-structure --task curvature --out structure-fit.json
nrqc predict native_relational_qc/learning/structure_model.json --features 5 17 --view first_layer --device native_relational_qc/calculator_examples/three_wire_line.json --out model-run.json
nrqc verify-prediction model-run.json
```

For development: `pip install -e '.[test]'` and `python -m pytest -q`.
Use `.[test,qiskit]` for adapter tests, `.[benchmark]` for Aer MPS and Stim,
and `.[cad]` for the optional layout checks. Current test results belong to
CI/test logs, rather than a manually maintained test count.

## Four-item search on IBM Quantum

Run `nrqc grover-cloud ideal` to evaluate the four possible marked items with
the existing native circuit evaluator. Each oracle flips the phase of one basis
state. One diffusion step concentrates the ideal output on that state. Bitstrings
are printed as q1 q0. The oracle encodes the answer, as in a query benchmark.

For a decoding problem, use `nrqc grover-cloud ideal --parity`. The input is a
pair of checks `(x1 XOR x0, x0)`. The oracle computes the first check reversibly
with CX, compares the pair with the observed syndrome, and uncomputes before
diffusion. For example, syndrome `01` selects error mask `11`. The classical
inverse is used only to score measured outcomes. This is a small reversible
parity problem with an elementary classical solution.

Install `pip install '.[ibm]'` and configure an IBM Quantum Runtime account in
the execution environment for a physical run. Select an accessible QPU in your
instance. The submission below consumes 256 shots for each of four circuits
(1,024 total). Account plan and available QPU time apply.

```bash
nrqc grover-cloud ideal
nrqc grover-cloud submit --parity --backend YOUR_QPU --shots 256
nrqc grover-cloud collect YOUR_JOB_ID
```

Submission compiles the existing native circuits to the selected target and
returns the job ID immediately. Collection can be retried using that ID. It
checks the returned circuit metadata, label order and shot totals, then reports
raw counts, observed marked-item frequencies and whether the target was the
unique mode in each case. A uniform two-bit guess succeeds with probability 1/4.
This experiment measures end-to-end search and readout on small known oracles.

## Pāṇini vowel junctions on a quantum circuit

Which pair of vowels could have produced the written sound **ī**? On the declared
unaccented, continuous-speech domain, **i + i**, **i + ī**, **ī + i** and **ī + ī**
all produce ī. The calculator can join a supplied pair or search the 16 original
pairs for a given surface. The commands accept IAST and Devanāgarī.

~~~bash
nrqc panini-sandhi join ī i
nrqc panini-sandhi search ई
nrqc panini-sandhi search yu --qasm sandhi.qasm
~~~

| Left vowel | Right i | Right ī | Right u | Right ū |
|---|---|---|---|---|
| i | ī | ī | yu | yū |
| ī | ī | ī | yu | yū |
| u | vi | vī | ū | ū |
| ū | vi | vī | ū | ū |

This is a circuit implementation of a restricted part of two grammatical rules.
With vowels of the same family, 6.1.101 supplies the single long vowel.
With different families, 6.1.77 changes the left vowel to its corresponding
glide and retains the right vowel. The framework's T80 supplies the long-vowel
extension of the earlier T58 examples. Accent, word-specific exceptions and
other vowel families are outside this input alphabet. [Pinned rule text](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/research/panini_grammar/SUTRAPATHA.tsv) · [T80 rule construction](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/theorum/80_paninian_instruction_format_theorem.md) · [University of Hyderabad sandhi tables](https://sanskrit.uohyd.ac.in/IOE-2024/Sandhi.pdf)

The existing Boolean compiler builds a **seven-qubit reversible join** using
three CX and two CCX gates. The four input bits retain the original left and
right vowels. The three output bits receive the surface code by XOR, so the
circuit is reversible even when several pairs print identically. In high-to-low
order, the input bits are left family, left length, right family, right length
(family i = 0, u = 1). On a zero output, the codes for ī, ū, vi, vī, yu and yū
are respectively 000, 010, 100, 101, 110 and 111. Applying the inverse restores
any previous output and preserves relative quantum phases. [Reversible compiler](REVERSIBLE_LOGIC.md)

Reverse search starts with equal amplitudes for the 16 source pairs. It computes
the surface, flips the sign on the requested surface, reverses the join and
applies one Grover diffusion step to the source register. All three temporary
surface bits return to zero. For four matching pairs the usual one-step
probability $\sin^2(3\arcsin\sqrt{4/16})$ is 1. For two matches it is
$25/32$. The report lists every input pair and its exact probability.

| Requested surface | Matching inputs | Uniform starting probability | After one iteration |
|---|---:|---:|---:|
| ī or ū | 4 each | 1/4 | 1 |
| vi, vī, yu or yū | 2 each | 1/8 | 25/32 |

These are local ideal-circuit probabilities. A measured source pair is one
possible origin of a supplied surface. The four-by-four table also solves the
classical task directly. OpenQASM export writes the actual unmeasured gates,
with q0 as the least significant input bit.

## Backend capabilities

[Goal-directed circuit construction](CIRCUIT_SYNTHESIS.md) uses a bounded
Pāṇini-inspired rule application to build a 1–4-qubit state-preparation
circuit from independent Pauli stabilizers. It respects the admitted gate
alphabet and directed coupling map, reuses proof-traced gate reductions,
and verifies the target through the existing exact calculator. The output
includes an executable calculator request and the circuit derivation.

[Phase and structure training](STRUCTURE_LEARNING.md) extends the existing
four-qubit classifier to a declared family of CX words. It trains native phase
parameters on the same training split, retains exact readout eligibility steps,
and selects by training loss followed by declared gate costs. The reproducible
comparison freezes selection before held-out evaluation and reports raw-phase,
fused-phase and searched-topology inference costs separately.

[Saved-model execution](MODEL_RUNTIME.md) maps a checkpoint to a declared
directed device profile, routes its CX gates, and emits an exact OpenQASM
program plus a runnable calculator request. Active-register basis checks,
prediction replay and a source-pinned deployment audit cover the handoff.
[Finalization](FINALIZATION.md) records the software and measured-device work.

[Repeated source cycles](OBSERVER_CYCLE.md) applies RKF SP1 to the existing
rotation-and-preparation channel. `nrqc observer-cycle` derives its affine
block, computes exact repeated states, and distinguishes source return,
detector return, moving-frame coordinates and retained protocol counts.
The source has a physical fixed point; this application does not claim an
unbounded clock in a qubit. Sanskrit attribution and the proof link are in
the application note.

Generated by `nrqc check --table`. `nrqc check INPUT.json` reports acceptance,
unsupported gate names, rejection reasons, and the resource caps for each backend.
Acceptance is static; it does not predict runtime resource growth. The calculator
requires an explicit backend and never silently substitutes one.

| Backend | Width | Gates | Queries | Options | Default limits | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `factored` | 1..256 | id x y z h s sdg t tdg sx sxdg r k rk; adjacent cx cz ch cs ct swap | probability expectation distribution geometry | simplify, contraction (integer sparse reuse streaming) | max_bond 256, max_coefficients 1e6 | default backend; nonadjacent two-site gates and ccx are rejected |
| `observer` | 1..256 | id x y z h s sdg t tdg sx sxdg r k rk; cx cz ch cs ct swap ccx (any sites) | probability expectation distribution geometry | simplify | max_terms 1e5 | term growth bounds depth; see STRESS_BENCHMARK.md |
| `stabilizer` | 1..2056 (declared bound) | id x y z h s sdg sx sxdg r k rk cx cz swap | probability expectation distribution geometry | simplify | max_generators 2056 | Clifford only; t, tdg, ch, cs, ct, ccx rejected |
| `clifford_t` | 1..2056 (declared bound) | id x y z h s sdg sx sxdg r k rk cx cz swap t tdg | probability expectation distribution geometry | simplify | max_terms 1e5 | ch, cs, ct, ccx rejected |
| `clifford_frame` | 1..2056 (declared bound) | id x y z h s sdg sx sxdg r k rk cx cz swap t tdg | probability expectation distribution geometry | simplify | max_generators 2056, max_branches 4096, max_pairs 1e6 | no initial 2^k projector enumeration |
| `jya_frame` | 1..2056 (declared bound) | id x y z h s sdg sx sxdg r k rk cx cz swap t tdg | probability expectation distribution geometry | simplify | max_generators 2056, max_branches 4096, max_pairs 1e6 | same alphabet and limits as clifford_frame |
| `cyclotomic` | 1..256 | id x y z h s sdg t tdg sx sxdg r k rk; cx cz ch cs ct swap ccx; p16 p16dg cp16 cp16dg | probability expectation distribution (1..8 wires) | none (simplify and contraction rejected) | max_branches 4096 | geometry not implemented |
| `cyclotomic32` | 1..256 | id x y z h s sdg t tdg sx sxdg r k rk; cx cz ch cs ct swap ccx; p16 p32 and dg/cp forms | probability expectation distribution (1..8 wires) | none | max_branches 4096 | geometry not implemented |
| `cyclotomic64` | 1..256 | id x y z h s sdg t tdg sx sxdg r k rk; cx cz ch cs ct swap ccx; p16 p32 p64 and dg/cp forms | probability expectation distribution (1..8 wires) | none | max_branches 4096 | geometry not implemented |
| `cyclotomic_pow2` | 1..256 | id x y z h s sdg t tdg sx sxdg r k rk; cx cz ch cs ct swap ccx; pK pKdg cpK cpKdg for every power of two 2<=K<=4096 | probability expectation distribution (1..12 wires, up to 4096 scalar evaluations) | readout_workers 1..8 | max_branches 4096 (ceiling 1048576), 1e6 declared gates | supersedes cyclotomic, cyclotomic32, cyclotomic64; geometry not implemented |
| `observer32` | 1..256 | id x y z h s sdg t tdg sx sxdg r k rk; cx cz ch cs ct swap ccx; p16 p32 and dg/cp forms | probability expectation distribution (1..8 wires) | none | max_terms 4096 | geometry not implemented |

Every backend supports at most 32 queries per request. The flat backend admits
4096 scalar outputs per batch; the other backends admit 256. Common defaults
are 10,000,000 work units and 4096 coefficient bits; the respective ceilings
are 1,000,000,000 and 8192. The JSON input ceiling is 64 MiB. The phase backend
shares preparation and its work budget across the entire query batch. A
resource failure discards that whole batch; no truncated approximation is returned.

The flat backend's `max_branches` can be explicitly raised to 1,048,576. This
allows larger full-register 12-bit phase-estimation paths; support, work, wall
time and memory still bound feasible inputs. Defaults remain conservative.
The N=141, base 2, 12-bit full-register workload is
[qualified in two local runs](BENCHMARKS.md#full-register-12-bit-runtime-qualification)
at 160.1 s and 190.2 s under a 300 s deadline, with all 4,096 exact bins checked.
`readout_workers: 2` through `8` evaluates independent queries concurrently,
sharing immutable amplitudes and a synchronized batch work budget. Output order
is preserved. Threads may cost more than they save on small or Python-heavy
queries; they do not guarantee speedup. There is no hard total-RSS guard.

The retired `cyclotomic`, `cyclotomic32` and `cyclotomic64` Python modules are
compatibility views over `cyclotomic_pow2`, not separate product engines. They
retain historical constructors, coefficient bases and saved-ledger JSON. Their
backend names, gate alphabets and width limits remain valid. Photonic modules
import the canonical flat field directly. Sparse/dense products use exact
integer arithmetic, including an overflow-checked Python-integer fallback.

## Exact phases and interoperability

`pK`, `pKdg`, `cpK`, `cpKdg` use an exact power-of-two K up to 4096.
`compact_qiskit.to_qiskit` maps them to PhaseGate(±2π/K) or its controlled form;
`from_qiskit` accepts the same canonical numerical representation without a
rounding tolerance. Qiskit's floating-point angles alone do not prove symbolic
exactness. Use `openqasm.loads`/`dumps` to retain exact rational multiples of pi.

RZ import retains the scalar phase through an exact decomposition; it is never
silently substituted by P. Its half-angle must fit the same field cap, so RZ
requires a denominator at most 2048 in units of 2π. Non-dyadic, arbitrary decimal,
unbound and unsupported angles are rejected. See [phase transport](PHASE_INTEROP.md).

## Delta OGMT order-recognition test

The [retained Delta OGMT audit](DELTA_OGMT_ORDER_TEST.md) runs the proposed
ABAB/AABB task through the exact calculator with single-memory, parallel-memory,
double-triangle, edge-removal and reset controls. A separate 16-angle observer
scan retains every comparison, including where the full topology loses.
These are explicitly declared coherent circuit encodings, not calibrated
transistor or thermal models. Raw inputs/results and independent local Qiskit
checks are retained with hashes; no quantum hardware service is called.

The [frozen held-out tuning study](DELTA_OGMT_HELDOUT.md) extends the task to
12-event sequences with equal search budgets and 64 readouts per decision.
The full topology fails its declared advantage criterion; all comparisons,
candidate scores and unseen-input results are retained.

The [moving-observer experiment](MOVING_OBSERVER.md) separately tests common
rotation, relative motion, the time-dependent frame connection and feedback
from retained measurement records to both signal and observer. It establishes
finite circuit identities and output probabilities, with explicit controls
against confusing a reference change with a physical interaction.

The [record-controlled phase tracker](OBSERVER_TRACKING.md) makes that observer
operational: `nrqc observer-track --records 0101` returns the next analyzer
angle from a frozen six-probe policy. Its retained finite-model comparison
reduces mean circular phase error by about 14.75% against the searched rotating
schedule at the same readout budget, with per-case losses and noise/drift
stress results retained. This is a modeled tracking gain, not hardware or
general computational-speedup qualification.

The [joint contrast/phase tracker](OBSERVER_STATE.md) adds a declared source
channel that changes radius as well as phase. The `nrqc observer-state` command
returns both coordinates after six recorded bits. Its retained comparison reduces
joint prediction error by 7.73% against the searched schedule; changing the
old tracker's angles adds 1.06% beyond giving it the same joint decoder.
Randomized-readout losses, radial-metric tradeoffs and extra analyzer changes
remain visible. Exact affine transport and Coriolis identity checks keep
coordinate motion distinct from the chosen qubit dynamics.

## Ledger certification

`nrqc certify cluster` retains the collaborator’s separate corrected-path
cluster witness, and `nrqc certify noise` re-derives the Theorem N readout
response table (the coefficient A = 5/2 behind the rounded 2.8w bound) on the
same 64 circuits. See [cluster certificate](CERTIFY.md). `nrqc certify` (or
`nrqc certify ledger`) runs the four model-number checks below.

`nrqc certify` recomputes fusion success, environment-traced Bell weights, ideal
ZX purification and the classifier's source-noise bound. It returns exact values,
outward enclosures, source hashes and negative controls. `--claims claims.json`
checks supplied rational targets and returns a failing exit code on mismatch.
The 2.8w figure is rounded at one operating point: the exact first-order term
is (5/2)w plus the retained higher-order remainder. These results do not grant
laboratory qualification or promote conditional source sectors into supplied photons.

## Acquisition of saved-model results

Use `nrqc experiment-plan` to freeze a model's measured circuit, then
`nrqc observe-model` and `nrqc verify-observation` to validate recorded raw counts
and replay an exact marginal comparison. See [MODEL_EXPERIMENT.md](MODEL_EXPERIMENT.md)
for acquisition bindings, bit order, calibration validity and synthetic examples.
Freeze repeated acquisitions with `nrqc campaign-plan`, then use
`nrqc campaign-report` and `nrqc verify-campaign-report` for complete accounting
of successful, failed and missing runs. See [EXPERIMENT_CAMPAIGN.md](EXPERIMENT_CAMPAIGN.md).
The [controller handoff](CONTROLLER_HANDOFF.md) specifies the remaining measured-device boundary.
Use `nrqc loss-plan`, `nrqc import-loss-events` and `nrqc verify-loss-observation`
for explicit retained herald/rejection events. [LOSS_ACQUISITION.md](LOSS_ACQUISITION.md)
describes the conditional instrument reference and separate yield/readout gates.
`nrqc loss-campaign-plan` and `nrqc loss-campaign-report` extend that accounting
to [fixed repeated-loss campaigns](LOSS_CAMPAIGN.md), including failed and missing runs.

## Evidence and limits

- [Retained Aer MPS / Stim comparisons, including losses](BENCHMARKS.md)
- [JSON requests and resource semantics](CALCULATOR.md)
- [Record-conditioned phase estimation](RECORD_PHASE.md) and [Shor limits](SHOR.md)
- [Jet readings](JET_READINGS.md), [second layer](JET_READINGS_2.md), [active observer](SELF_LEARNING.md)
- [Photonic route and assumptions](../phase_seam_foundation/README.md)
- [Earlier development notes](HISTORY.md), preserved as historical claims

Author: Monty.
