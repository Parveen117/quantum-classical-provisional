# Relational Quantum Calculator — finite phase recognition

**Status:** executable ideal-model experiment, not physical hardware evidence.
Source: existing native calculator at
[quantum-classical-provisional@e278fc308757299840240f05cc1013ccdff899c6](https://github.com/Parveen117/quantum-classical-provisional/tree/e278fc308757299840240f05cc1013ccdff899c6).
The adapter calls its public `native_relational_qc.calculator.calculate()`
and validates the normalized request hash. It retains the native circuit,
request and answer hashes, and checks every exact coefficient against an
independent analytic reference. No quantum SDK, statevector construction,
hardware submission or backend substitution is involved in this adapter.

## What is relational about the calculator?

A conventional ideal circuit evaluator returns a requested expectation.
This companion layer asks a different question: **does the selected
expectation distinguish the hypotheses needed for the present claim?**
It retains the compatible candidates rather than silently selecting one,
then requests an observation that separates the unresolved alternatives.

The declared candidate family is the eight ideal states

```text
|GHZ_j> = (|0...0> + exp(i j pi/4)|1...1>)/sqrt(2), j in {0,...,7}.
```

Each circuit uses one Hadamard, the full adjacent CX chain and the specified
T/Tdg power on q0. The declared query pool comprises five exact Pauli
expectations: X on all sites, Y on q0 and X elsewhere, Y on q1 and X
elsewhere, local Z0 and endpoint ZZ. The respective exact expectations are
cos(j pi/4), sin(j pi/4), sin(j pi/4), 0 and 1. The analytic identities follow
from the two GHZ amplitudes and Pauli action; the code verifies them using
NRQC's exact Clifford+T backend rather than merely reporting trigonometry.

In the declared family, the observation map induces a partition of
candidate states. The coarser projection to a selected subset of
observations is explicit; the full candidate signature retains the
distinctions. In RKF terms, the readout is a cut and the unresolved
distinctions remain as residue. This is a finite classical adapter of the
recognition principle, not a construction of the universal lambda carrier.

## Verified results

| Metric | 2 sites | 2056 sites |
|---|---:|---:|
| Candidate circuits executed | 8 | 8 |
| Exact expectations matched analytic reference | 40/40 | 40/40 |
| Classes under Z0 + endpoint ZZ | 1 | 1 |
| Classes under all-X only | 5 | 5 |
| Classes under all-X and one complementary YX | 8 | 8 |
| Minimum nonadaptive observation count (declared pool) | 2 | 2 |
| Fixed two-query count across the eight synthetic phase cases | 16 | 16 |
| Adaptive count, beginning with all-X | 14 | 14 |

The exhaustive subset certificate proves that no single member of this
five-observable pool separates all eight candidates. There are two minimum
sets: X-all + Y0X, and X-all + Y1X. Starting with X-all leaves two isolated
phases and three unresolved pairs. The adaptive planner requests a second
observation only for the six ambiguous phases. This gives an exact count
of 14 rather than 16 ideal expectation requests over the equally weighted
finite family, or 12.5% fewer requests. It is a conditional planning count,
**not** measured speed, hardware shot savings or quantum advantage. The
certificate generator actually computes all five expected observables for
each candidate before planning, so it executes 80 exact scalar evaluations
over both widths.

| Evidence on the pi/4 case | Compatible phase indices | Claim j=1 |
|---|---|---|
| Z0=0, endpoint ZZ=1 | all eight | neither |
| all-X=sqrt(2)/2 | 1 and 7 | neither |
| plus Y0X=sqrt(2)/2 | 1 | support only |
| all-X=1 and Y0X=1 | none | conflict |

For the resolved case, the competing j=7 claim is refuted within the
declared family. A single impossible joint signature triggers conflict
without allowing every claim to become vacuously true. This is a
Catuṣkoṭi-inspired *admission* policy: support only, refute only, neither or
conflict. Conflict is joint incompatibility with the declared model, not
evidence that a physical proposition and its negation are both true.
The adaptive policy chooses the observation minimizing the largest
remaining candidate class, with a fixed ordering for ties. Its certificate
records every partition and decision.

## Reproduce

From this repository, or with its root on PYTHONPATH, under Python 3.12:

```sh
python3.12 -m pip install .
python3.12 native_relational_qc/relational_quantum_calculator.py --out /tmp/relational_quantum_result.json
python3.12 native_relational_qc/relational_quantum_calculator.py --verify native_relational_qc/relational_quantum_result.json
(cd native_relational_qc && python3.12 -m unittest -v relational_quantum_test)
```

The certificate includes exact Q(sqrt(2)) rational pairs, native
normalized request/circuit hashes, full observation partitions and
decision traces. Verification checks both the content hash and full
native deterministic replay; digest recomputation alone cannot validate
an altered result. The digest excludes non-deterministic timing.
Nine targeted tests pass under Python 3.12.16, and full archived result
replay passes.

## Boundaries

The underlying GHZ family, T/Tdg phase controls and ideal exact Pauli
expectation evaluation already existed in NRQC (see
[LARGE_REGISTER.md](https://github.com/Parveen117/quantum-classical-provisional/blob/e278fc308757299840240f05cc1013ccdff899c6/native_relational_qc/LARGE_REGISTER.md)).
The new result is the finite hypothesis partition, minimum observation
set, explicit next-query policy, claim admission and verification record
built on that native backend. Exact expectations are not individual
random outcomes; hardware needs independently prepared copies, shot
counts, calibrated uncertainty, model adequacy and pre-registered
decision thresholds. The family excludes arbitrary states and general
circuits. No state-identification guarantee outside the declared eight
candidates, unrestricted 2056-qubit simulation, physical qubits, quantum
speedup, complexity advantage or self-learning capability is asserted.

**Next gate:** a prospective experiment with uncertainty intervals and
an out-of-family rejection test on calibrated data, compared against
fixed measurement schedules on equal shot budgets.
