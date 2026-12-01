# 03 · Three photons reveal a hidden detector label

**Question.** Can an independent lab recover which detector signalled a successful fusion by jointly measuring the three surviving photons? Can a separate two-photon measurement predict the strength of that joint signal?

## What the calculator predicts

Start with **two independently prepared, characterized Bell pairs**. A Bell pair is two photons prepared in a shared quantum state. Encode a bit on two possible paths per photon. Bring the specified paths from the two pairs together on a balanced coupler and detect its output. In the lossless model, exactly one detected photon signals successful fusion. This happens on half of all attempts, one quarter for each herald detector. Three photons then survive. The branch labels and sign convention below come from the [exact fusion audit](../phase_seam_foundation/dual_rail/qualification.json) and [model derivation](../phase_seam_foundation/DUAL_RAIL.md).

| Herald kept secret by the host | State of the three survivors | Ideal Y, X, X readouts |
| --- | --- | --- |
| A, mode 4 | $(\lvert000\rangle+i\lvert111\rangle)/\sqrt2$ | 000, 011, 101 or 110. The number of ones is even. |
| B, mode 3 | $(\lvert000\rangle-i\lvert111\rangle)/\sqrt2$ | 001, 010, 100 or 111. The number of ones is odd. |

X and Y are analyzer settings that mix the two paths with different reference phases. In each setting, record eigenvalue +1 as bit 0 and −1 as bit 1. Each listed triple has ideal probability 1/4 **conditional on its herald**. Any one bit is 50/50. Any two have four equally likely outcomes in these settings. More generally, removing any photon gives the same reduced state in both branches. The relative sign is accessible in a joint measurement.

## Two measurements on independent records

**Blind label test.** Register bit order, analyzer signs, time windows, accepted event classes, scoring and detector-label mapping during calibration. The host stores the actual herald labels separately. Decode even as A and odd as B before unblinding. Report the two-by-two confusion table, per-branch accuracy, uncertainty, accepted events and total attempts. Equal branch weighting gives a 50% chance-level comparison even if one detector clicks more often. Shuffle labels in acquisition blocks as a control. Turning a table of already recorded bits into a corrected result is an offline operation. A claim of real-time feed-forward requires a timed physical phase correction.

**Entanglement check.** Classical bits can also obey an even/odd rule. Use independently assigned analyzer settings to measure fidelity to each branch's target state. One explicit estimator for sign $s=+1$ (A) or $-1$ (B) is

$$F_s=\frac{P_{000}+P_{111}}{2}+\frac{s}{8}
  \big(\langle YXX\rangle+\langle XYX\rangle+\langle XXY\rangle-\langle YYY\rangle\big).$$

The two populations come from Z,Z,Z measurements. Each correlation is the average product of three ±1 readings in its named basis. The ideal value is 1 for the matching branch. Our proposed entanglement endpoint is a **one-sided 95% lower confidence bound above 1/2**, with simultaneous coverage if claiming both branches. Under trusted qubit analyzers this rules out biseparable states in the accepted three-qubit sample. Report the physical assumptions and postselection alongside that statement. [Fusion precedent](https://doi.org/10.1103/PhysRevLett.95.010501) · [GHZ entanglement witnesses](https://doi.org/10.1103/PhysRevLett.94.060501)

## Does the first experiment predict the next one?

The model mixes two ideal cases. In one, the interfering photons are indistinguishable and the phase-corrected XXX correlation is +1. In the fully distinguishable control it is 0. Both cases have ideal fusion success 1/2. If the indistinguishable fraction is $V$, the weighted conditional correlation is $\langle XXX\rangle_{\rm corrected}=V$. For example, a separately measured visibility of 0.90 would predict +0.90 under this model. This is a correlation on a scale from −1 to +1, separate from 90% accuracy, 90% success or 90% fidelity.

Use the independently measured visibility from [02](02_source_and_interference.md). Freeze the predicted interval, the treatment of loss, distinguishability and multi-pair errors, and an agreement margin before collecting the comparison data. Measure the branch-corrected XXX on fresh trials. Compare **measured correlation minus predicted visibility** with zero, propagating both uncertainties. Agreement requires the interval for the difference to lie inside the agreed margin. An adequately precise difference outside the margin challenges this transfer model for that setup.

**What can fool the test?** A lost photon can imitate a valid herald and a dark click can fill a missing channel. Record how the host distinguishes one photon from two, or how its coincidence and output-occupancy rules bound that ambiguity. Save unsuccessful and ambiguous attempts, dark rates, background and rate of fourfold events (herald plus three outputs). A low fourfold rate can make the result inconclusive. Archive both branch signs even if one branch is weak. [Photon-loss accounting](../phase_seam_foundation/LOSS_LEDGER.md) · [Corrections for multi-pair events](../phase_seam_foundation/SOURCE_DISTILLATION.md)

[All experiments](README.md) · [Run record](RUN_RECORD.md)
