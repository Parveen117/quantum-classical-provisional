# Relational computing: finite-shot quantum decision comparison

## Scope and evidence

An extension of the exact native phase-recognition experiment. The task is to
identify one of eight declared ideal GHZ states with phase j*pi/4, j=0,...,7,
using copies prepared in the same state. The calculator's two phase-sensitive
Pauli observables are all-X and Y0X. For a measurement with outcomes +/-1, the
probability of +1 is (1 + expectation)/2. The native calculator archive
`relational_quantum_result.json` contains exact Q(sqrt(2)) expectations for
structured registers of width two and 2056. Both widths' signatures agree.
The archived 80 scalar values are verified by actual native backend replay
from `quantum-classical-provisional` source revision
[e278fc3](https://github.com/Parveen117/quantum-classical-provisional/tree/e278fc308757299840240f05cc1013ccdff899c6).
These trials are **seeded ideal Bernoulli measurement simulations from those
exact distributions**. No physical QPU, experimental data, statevector
simulation of arbitrary 2056-qubit states, measured wall-time or quantum
speedup is asserted. The equal model signatures give one trial population,
not duplicated independently across widths.

## Matched comparison

All four policies have the identical candidate family, assumptions, allowed
measurements, maximum shot budgets (32, 64, 128, 256), and batches of eight
fresh ideal copies. Common random streams: each trial pre-generates one
independent Bernoulli sequence per measurement; each method consumes its
prefix, which makes a paired comparison without access to unused samples.
The data generation uses the true phase only to sample outcomes and score
results; neither measurement-policy function sees the true phase. There
are 1,024 trials per phase (8,192 total), seed 2261220. No fitting or
test-set hyperparameter optimization. This is retrospective simulation
with declared code and seed, not independently preregistered research.

- **Balanced MLE:** ordinary fixed equal allocation to the two measurements,
  maximum-likelihood phase label at each cap (ties broken by phase index).
  This standard strong estimator cannot abstain and consumes the full budget.
- **Balanced confidence:** ordinary fixed alternating batches, with the same
  conservative candidate-set decision rule as adaptive methods; stops when
  a singleton or empty set is obtained.
- **Bayesian information gain + confidence:** conventional sequential
  design, uniform phase prior, chooses the measurement maximizing expected
  single-copy posterior information gain; uses identical candidate-set gate.
- **Relational completion + confidence:** uses exact equality classes of
  surviving targets in the archived observation table, chooses the measurement
  minimizing largest class, then prefers fewer previous shots, then declared
  query order. Same gate. This is a bounded rule-selection adapter, not
  an assertion of superiority to all optimized experimental design.

The gate retains all hypotheses not rejected at any previous checkpoint,
admits a singleton, abstains on a larger set, and reports model conflict
on an empty set. A singleton means the sole remaining declared phase, not
that the true physical state is known or lies in the declared family.

## Exact conditional probability certificate

For each candidate true in the model, per-observable observations follow
Bernoulli probability p. For every allowable per-observable count n = 8,
16,...,256 and success count k, reject via two exact binomial tails. The
probabilities have rational coefficients a + b sqrt(2); the rational
enclosure 1414213562373095/10^15 < sqrt(2) <
1414213562373096/10^15 is checked by squaring integers. Choose the smaller
enclosure endpoint for lower-tail probabilities and the larger endpoint
for upper tails, conservative by monotonic binomial ordering.

Each rejection tail is certified <= (1/20)/(2*2*32) = 1/2560 by exact
integer binomial weights and cross-multiplication. Consequently a union
bound over 128 tests gives at most 0.05 probability of ever excluding the
true phase, conditional on the true model being in the declared family
and the independent-copy probability law. This also bounds wrong singleton
admissions or empty sets under those conditions, unconditionally over
possible stopping paths. It does **not** guarantee the error rate
conditional on admission, nor correctness for unknown or noisy physical
states. The presampled-stream construction justifies covering all possible
prefix checkpoints despite adaptive selection. The certificate stores the
cutoff-table hash and validates by re-executing exact cutoff computation
and seeded simulation. Native replay is a further explicit run option.

## Results: 8,192 in-family trials

All counts refer to same maximum 128-copy budget unless otherwise stated;
the remaining budget is not consumed after a confidence-policy commitment.

| Policy | Admitted | Correct | Wrong | Conflict | Missing (unresolved) | Mean copies |
|---|---:|---:|---:|---:|---:|---:|
| Balanced MLE (forced labels) | 8192 | 8192 | 0 | 0 | 0 | 128.000 |
| Balanced + confidence | 8190 | 8179 | 11 | 2 | 0 | 41.181 |
| Bayesian info gain + confidence | 8190 | 8184 | 6 | 2 | 0 | 46.474 |
| Relational + confidence | 8190 | 8179 | 11 | 2 | 0 | 40.192 |

Relational completion spent 2.40% fewer copies than the same gate with
balanced measurement and 13.52% fewer than the same gate with this
Bayesian design, but had 5 extra wrong labels relative to the Bayesian
comparison. Forced fixed-budget MLE was entirely correct on this finite
simulation sample at 128 copies, so claims of accuracy superiority would
be false. At cap 32, relational confidence admitted 4200/8192 (4198
correct, 2 wrong, 2 conflicts, 3990 unresolved) versus balanced-confidence
3678/8192 (3676 correct) and Bayesian-confidence 3241/8192 (3239 correct).
At cap 64, relational and balanced both admitted 7343/8192 (7340 correct),
Bayesian admitted 7092/8192 (7086 correct). The result archive contains
integer counts and copy sums at all four caps. No significance estimates
or real-world hardware savings inferred.

## Critical negative control: outside the declared state family

Two separately simulated model-mismatch populations: 2,048 ideal GHZ
phase states halfway between the eight declared phase hypotheses
(256 trials for each of eight phases), and 2,048 completely dephased
samples with both phase-sensitive expectations zero. They are not used
to fit or modify the policies. Here an in-family admission is a wrong
family assignment; these regimes have no phase label in the model.

| Policy at cap 256 | Off-grid in-family admissions | Off-grid conflict | Dephased in-family admissions | Dephased conflict |
|---|---:|---:|---:|---:|
| Balanced MLE | 2048 | 0 | 2048 | 0 |
| Balanced + confidence | 2023 | 25 | 1519 | 529 |
| Bayesian info gain + confidence | 2014 | 34 | 1467 | 581 |
| Relational + confidence | 2036 | 12 | 1562 | 486 |

No unresolved cases at cap 256 in either mismatch population for these
policies. This is a serious limitation, not a success: early singleton
selection usually assigns a phase when none is in the declared state
family. Exact in-family confidence does not certify model adequacy.
Futures: predefine a separate held-out model adequacy/uncertainty criterion,
use independent calibrated validation copies and allow continuous or
out-of-family hypotheses. Do not tune this test or report the 5% bound
as covering model mismatch.

## Reproduce (Python 3.12)

Run from the directory containing these files and the previously committed
native `relational_quantum_calculator.py` and `relational_quantum_result.json`.
If the exact native backend is installed from the pinned source:

```sh
python3.12 relational_quantum_comparison_finite_shot.py relational_quantum_result.json --native-replay --out replay_finite_shot.json
python3.12 relational_quantum_comparison_finite_shot.py relational_quantum_result.json --native-replay --verify relational_quantum_comparison_result.json
python3.12 -m unittest -v relational_quantum_comparison_tests
```

The standard-library tests check exact rational cutoff boundary arithmetic,
union bound, deterministic controls, selection of a genuinely separating
observable, matched copy budgets and replay/tampering. The full archived
record binds actual source hashes, checkpoint cutoff hashes, counts and
seed; changing a result and recomputing its content hash is not enough
to pass deterministic re-execution. Six targeted controls pass locally.
