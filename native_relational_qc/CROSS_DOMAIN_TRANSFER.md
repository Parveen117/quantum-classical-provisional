# Recognition Quantum Learning — from classical events to quantum readouts

**The learning programme moves from transferable reliability across electricity regions to transferable reliability across domains.** The question is whether experience learned from measured classical events can help estimate probabilities of quantum measurement outcomes, and whether the learner can recognize when a specialized quantum model is preferable.

This is an additive stage beside the existing [native quantum calculator](RELATIONAL_QUANTUM_CALCULATOR.md), its [finite-shot comparison](relational_quantum_comparison_methodology.md), [model adequacy experiment](model_adequacy_quantum_methodology.md) and [variational learning work](SELF_LEARNING.md). It extends the [framework's cross-region transfer experiment](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/09f94fcd4a85118a9d3f7c5d36591146a5b89ae2/applications/external_benchmarks/global_challenge_pilots/TRANSFER_LEARNING.md).

## Native calculator and cross-domain evidence

The actual public calculator is invoked for eight GHZ relative phases at
**3 and 2,056 sites**, using the retained [exact observation interface](relational_quantum_calculator.py).
All 80 exact scalar expectations (five per circuit, 16 circuits) are checked
against the independent analytic signatures. Request, circuit and answer
hashes, exact coefficients and executable source pins are retained. This is
the supported structured ideal circuit family, not an arbitrary 2,056-qubit
state-vector calculation. There are no hardware jobs.

Source training uses two real archived event streams from the earlier
Recognition Kernel Framework benchmarks:

- UCI Beijing PM2.5 observations (2010–2014); the recorded concentration
  threshold of 75 supplies a binary statistical label, not a health standard.
- Seattle weather measurements (2012–2015); measured precipitation at least
  10 mm supplies a heavy-rain proxy, not an official storm warning.

Their exact archive bytes, immutable mirror commits, thresholds, source split
and deterministic sampling rules are pinned in [the protocol](cross_domain_transfer_manifest.json).
Each source calendar stratum is shuffled by its declared seed and partitioned
into disjoint blocks of 64 records. An initial evidence sample of 4, 8, 16 or
32 labels predicts the final 32 labels in the same block; unused middle
positions cannot train a second episode. Missing readings are excluded before
forming blocks and retained in source counts. This is a retrospective
statistical sampling task, not a weather forecast with verified release times.
The source contains 372 initial training episodes and 269 source-development
episodes, using 41,024 records reserved in disjoint blocks.

The common relation is a probability-reading problem: given n observed
binary outcomes and k successes, predict the success probability in a new
outcome block. This operation is meaningful for both classical binary
observations and a Pauli measurement on independently prepared ideal states.
It does not identify a weather event with a physical quantum state.

## First cross-domain transfer campaign

The source-trained learner carries dimensionless rankings of probability
estimators rather than the physical readings or event rates themselves.
For quantum evaluation, exact Pauli expectation c gives success probability
p=(1+c)/2. With the certified rational enclosure for sqrt(2), each exact
calculated p determines a unique integer 32-bit sampling threshold.
Each threshold represents the native probability with error less than
2^-32. The seeded simulated evidence and 32 later outcome bits for each
episode are disjoint; all alternatives use the same samples.

The first experiment holds the contrast at 1 (ideal) or multiplies the
expectation by 3/5 (an illustrative attenuated-contrast observation model).
The second regime is a synthetic perturbation, not a run on a noisy device.
Hidden phase, circuit width, simulated success probability and outcome labels
are removed from the predictor-facing episode; only observed n,k and the
declared length of the future outcome block enter the estimator. The quantum
Bayesian comparator knows the candidate probability family, not the hidden
phase. The correct-regime comparator also knows the contrast and is a
diagnostic specialist with additional model knowledge.

### Results across 4,096 episodes per regime

Brier loss on 32 later simulated bits per episode (lower is better):

| Predictor | Ideal | Attenuated contrast |
|---|---:|---:|
| Empirical frequency | 0.1399653 | 0.2293260 |
| Jeffreys | 0.1376876 | 0.2236279 |
| Laplace | 0.1387000 | 0.2210176 |
| Beta(2,2) | 0.1436595 | 0.2193749 |
| Beta(4,4) | 0.1547448 | 0.2202467 |
| Boundary-preserving Jeffreys | 0.1395931 | 0.2271691 |
| Fixed 1/2 | 0.2500000 | 0.2500000 |
| Static expert selected on classical source | 0.1547448 | 0.2202467 |
| Classical-source frozen global rank | 0.1436595 | 0.2193749 |
| Classical-source frozen contextual rank | 0.1529014 | 0.2202133 |
| Global learner, cold on quantum target | 0.1396220 | 0.2204030 |
| Matched contextual learner, cold on quantum target | 0.1383191 | 0.2199576 |
| **Warm cross-domain transfer** | 0.1387750 | 0.2196757 |
| Adaptive transfer/cold gate | 0.1383894 | 0.2197489 |
| Bayesian ideal phase-family specialist | **0.1364711** | 0.2261198 |
| Bayesian correct-regime specialist | **0.1364711** | **0.2184374** |

The results expose a useful structure for further learning:

- The domain-specific exact-model prior is valuable on the ideal family.
- Under attenuated contrast, the warm transfer learner reduces probability
  estimation MSE by **2.09%** relative to its matched cold contextual version
  (0.0142711 versus 0.0145756), and Brier loss by 0.13%.
- In the ideal case, the source-trained bias must be revised; even the
  improved contextual estimator does not surpass the correct quantum-family
  specialist. The gate can learn to rely on local evidence, rather than
  blindly retaining a transferred relation.

The exact Brier numerators, denominators, probability MSE against the
certified sampling thresholds, all tested estimators, first 128 and 512
episodes, and splits by evidence sizes are recorded in the
[first computational certificate](cross_domain_transfer_certificate.json).
No empirical superiority over the best classical or quantum-family
comparator is claimed from the small positive contrast-transfer result.

## Fresh-seed continuation: recognize changes in the model

The first results motivated a second explicitly exploratory experiment.
The first certificate is frozen. A separate [follow-up protocol](cross_domain_gate_manifest.json)
pins it, specifies a new independent seeded simulation stream and fixes two
matched controllers before running that stream. They share the same ideal
Bayesian, local adaptive and conventional fixed-estimator choices. The
transfer-enabled controller adds the classical-source frozen contextual
prediction and the warm contextual learner. Each selects the expert with
lowest Brier sum on the previous 64 completed episodes; both use the ideal
model until eight outcomes have been scored. No current or future outcome,
hidden phase or true contrast is supplied to either controller.

The fresh experiment tests three separate tasks: ideal contrast, constant
attenuation 3/5, and a changing-contrast stream with four consecutive segments
1 → 3/5 → 1/4 → 1. The controllers are not told when these changes occur.
The correct-regime comparator is told the simulated generating contrast.

| Fresh scenario | Episodes | Frequency | Fixed ideal prior | Local context | Matched gate without donor | Gate with donor | Correct-regime Bayesian |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ideal | 2,048 | 0.1401186 | 0.1367182 | 0.1404490 | 0.1371693 | 0.1372052 | 0.1367182 |
| Attenuated | 2,048 | 0.2304497 | 0.2269512 | 0.2203665 | 0.2202349 | 0.2202940 | 0.2190537 |
| Changing contrast | 8,192 | 0.1952376 | 0.1909783 | 0.1878619 | **0.1865337** | 0.1865446 | 0.1851605 |

On the changing-contrast stream the transfer-enabled adaptive gate gives
**2.32% lower Brier loss than the fixed ideal prior and 4.45% lower than
empirical frequency.** When the simulated contrast returns to the ideal
family, the system returns to preferring the ideal model. During the
low-contrast segment it often chooses strong shrinkage. The conventional
matched gate without the donor performs essentially the same, slightly
better on aggregate. Thus the demonstrated gain is a useful adaptive
controller result; the extra donor channel does not establish a distinct
transfer advantage in this fresh experiment.

Across both campaigns there are **20,480 simulated episodes** and **655,360
later simulated measurement bits**. Those bits are generated from declared
probabilities; they are not measured hardware shots, physical validation
or evidence of quantum computational advantage. The two widths share the
same exact marginal signatures and do not constitute independent hardware
sites. The comparison is an algorithmic demonstration of when to update,
retain, or retire a learned relationship.

## Admitted relation carrier

The carrier retains the observed count (n,k), fixed estimator labels, their
complementary probability readings, later binary outcome counts, source
identity and ordered episode history. The exact per-estimator Brier sum on m
later bits with s successes, using integer probability x at scale M=1,000,000,
is

    L(x) = s (M-x)^2 + (m-s) x^2.

The loss-midrank map (from the cross-region experiment) retains the
comparative order of experts, with ties sharing the same rank. Under
complementing all binary labels and corresponding probability readings,
L(M-x; m, m-s) = L(x; m, s); the loss rank therefore remains unchanged.
Symmetric count contexts retain n and whether evidence is at the boundary
or a declared imbalance band. The source learner retains global and
conditional exponentially updated rank scores. Source-development selection
chooses the contextual boundary mode at rate 2%, one expert; global selection
uses rate 2%, one expert. The seven candidate estimators are empirical
frequency, Jeffreys, Laplace, beta(2,2), beta(4,4), boundary-preserving
Jeffreys and 1/2.

With receiver context count n_r, the transported score blends a nonnegative
source strength w and target score T using

    R = round_even((w S_source+n_r T)/(w+n_r)).

For w=0 the receiver's local operation is recovered exactly, including the
initial no-history case. A missing local context uses the frozen donor if
transfer is enabled. The donor state is immutable; only the later target
outcomes update the separate receiving state. The additional controller
retains the competing forecasts and compares their matured losses before
choosing the next expert. These are finite, classical learning operators on a
typed probability-evidence adapter, not a universal native operator-space
construction or a new trained physical quantum circuit.

## Reproduce

Download the exact two classical source files from the pinned
[manifest](cross_domain_transfer_manifest.json). From the calculator
repository root (Python 3.12, NumPy installed for the native backend):

```sh
python3.12 -B -m unittest -v native_relational_qc.test_cross_domain_transfer
python3.12 -B -m native_relational_qc.cross_domain_transfer verify --data /absolute/path/to/archive-data
python3.12 -B -m native_relational_qc.cross_domain_gate verify --data /absolute/path/to/archive-data
```

For a fresh writable output use the respective `train` command with
`--certificate /tmp/new-transfer-certificate.json` (or new gate filename).
The original result and the successor each recompute the native signatures,
source learning states, sampled episodes and every exact score; both
certificates are pinned and content-hashed. The gate verifies its frozen
predecessor's file and donor-state digests. Seven direct Python 3.12.16 controls
pass, including exact native probability thresholds, complement invariance,
zero transfer, donor immutability, pinned source blocks, causal target mutation
and future-label blindness. [First certificate](cross_domain_transfer_certificate.json)
· [Fresh model-gate certificate](cross_domain_gate_certificate.json).

**Research direction:** continue toward a calculator that not only computes
a number, but learns which relation is trustworthy in the current observation
regime, recognizes when its previous model has ceased to fit, and keeps the
evidence to justify its next step.
