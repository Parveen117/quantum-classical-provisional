# Model-adequacy gate: independent confirmation of materially wrong quantum models

This is the next experiment after the archived finite-shot comparison. It addresses
the failure of committing when the true state lies outside the finite eight-phase
hypothesis catalogue. It is **not** physical QPU execution, a general out-of-distribution
detector, an exact proof of family membership, a quantum speed advantage, or an
assertion of autonomous intelligence. All data here are newly seeded simulated ideal
Bernoulli measurements using the existing native exact observable signatures.

## Protocol and independent validation

Use exact probabilities of outcome +1 for the two Pauli expectations all-X and Y0X,
replayed from the existing eight-phase native certificate at 2 and 2,056 sites.
The source certificate's signatures agree across both widths; do not count them as
independent populations. The fixed fresh seed is 2026122001. The predeclared
populations are 512 trials per each in-family phase (4,096), 256 per each midpoint
off-grid phase (2,048), 2,048 fully dephased trials, and 256 per phase shifted by
one eighth of a grid step (2,048 near-grid trials). No fitting or threshold
adjustment after measuring these newly simulated outcomes. This is a retrospective
simulation protocol defined in source code, not independently preregistered work.

Every policy receives common random streams and the same maximum 256-copy
budget:

- Prior relational confidence policy: discovery alone, allowed all 256 copies;
  stop on a singleton or a conflicting empty set. This is the previously frozen
  method (fresh outcomes, no independent confirmation).
- Relational confidence discovery (max 64) + independent validation (fixed 96
  copies per observable, 192 total) of the discovered singleton.
- Balanced confidence discovery (max 64) + identical independent validation.
- Conventional balanced maximum-likelihood discovery (64) + identical validation.

If discovery does not provide a candidate, abstain and do not spend reserve
copies. Once a candidate is selected, it is frozen; no repair, retest or candidate
selection on validation observations. All validation trials are independent of
discovery under the declared ideal IID-copy law. The same validation outcomes
are shared across policy comparisons. Equal maximum budget does not imply equal
actual cost; this conservative gate spends more copies and sacrifices coverage.

## Equivalence rule and exact certificate

Define a practical measurement-space tolerance tau=1/8 in the Bernoulli
probability of +1 per observable. Declare a material discrepancy for a candidate
if at least one true outcome probability differs from its model value by more
than tau. A declaration of material consistency must reject both one-sided
nulls p <= p_model - tau and p >= p_model + tau for each observable, using
independent validation observations. Impossible alternatives outside [0,1]
are omitted. This is an intersection-union equivalence test, not an acceptance
based merely on failure to reject the point model.

For validation count n=96 and success count k, bound upper tail at
p_model - tau by alpha=1/20 and lower tail at p_model + tau by alpha=1/20.
Use outward rational square-root enclosures from the existing native signature
calculator; the upper probability endpoint maximizes upper tails and the
lower endpoint maximizes lower tails. Integer cross multiplication of binomial
weights verifies each cutoff. For a fixed false candidate with any material
discrepancy, the probability of satisfying every equivalence inequality is
at most alpha: acceptance requires passing the one relevant one-sided rejection
against that material discrepancy. Conditioning on any discovery-selected
candidate leaves the validation stream independent, hence the probability of
a materially wrong **admission** is at most alpha over the entire selection
and validation process. This is not an error bound conditional on admission.
It requires the stated model of IID ideal-copy outcomes and independent samples;
arbitrary correlated noise, drift or source mismatch is not covered.

The declared midpoint phase alternatives are materially distinct from every
catalogue state. In the 2-dimensional probability plane their squared Euclidean
distance to the closest catalogue state is sin²(pi/16). Since
cos²(pi/8)=(2+sqrt(2))/4 < 7/8 < (15/16)²,
sin²(pi/16)>1/32=2*tau². Both coordinates being within tau would imply squared
distance <=2*tau², contradiction. Completely dephased alternatives have squared
distance 1/4 > 2*tau². The exact inequality checks are recorded in the certificate.
Near-grid alternatives may lie within the tolerance box; accepting them is
not prevented by the guarantee.

## Executed results

All comparisons use the same fresh trial population and maximum 256-copy
budget and include every simulated row. No-validation continues the existing
policy across its available discovery cap.

| Policy | Exact in-family label admitted/correct (4,096) | Wrong in-family label | Far off-grid admissions (2,048) | Dephased admissions (2,048) | Near-grid admissions (2,048) | Mean copies in-family |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prior relational, no confirmation | 4,085 | 11 | 2,035 | 1,588 | 2,046 | 39.98 |
| Relational + independent gate | 2,521 | 0 | 1 | 0 | 872 | 211.65 |
| Balanced confidence + independent gate | 2,521 | 0 | 1 | 0 | 870 | 212.60 |
| Balanced MLE + independent gate | 2,700 | 0 | 1 | 0 | 948 | 256.00 |

This materially reduces wrong model admissions under the specified far-mismatch
simulations from 3,623/4,096 to 1/4,096. In-family admission coverage drops from
100% to 61.55%; 1,575 cases now abstain (394 unresolved discovery, 1,181
validation refusals), and average copy use rises from 39.98 to 211.65.
All 2,521 admitted in-family cases are correct in the seeded experiment, not
proof of zero population error. Conventional balanced confidence with the
identical equivalence gate performs almost identically; the gate is based on
standard statistical equivalence-test mathematics, not a uniquely superior
algorithm. The 872 near-grid admissions are evidence against treating the gate
as exact family membership. An approximate consistent model may still be
literally false, and unmodeled states can match chosen observables.

The substantive architectural change is a decision to seek new independent
evidence and withhold commitment if the available candidate has not demonstrated
an adequate fit, rather than forcing a conclusion. Further work must define
model-adequacy standards on independently generated real data and physical
measurement records, characterize correlated noise, and compare equal expected
cost or equal admission coverage rather than only equal maximum budgets.

## Replay

From the quantum repository root (Python 3.12, package installed):

```sh
python3.12 -m native_relational_qc.model_adequacy_quantum_experiment native_relational_qc/relational_quantum_result.json --native-replay --verify native_relational_qc/model_adequacy_quantum_result.json
python3.12 -m unittest -v native_relational_qc.model_adequacy_quantum_tests
```

The certificate binds source and script digests, seeds, counts, tolerance,
exact independent cutoffs and native backend replay; full replay reconstructs
simulation counts and rejects merely rehashed falsified outputs. All raw
streams are reproducibly regenerated, not committed. The previous exact
phase and finite-shot evidence is unchanged.
