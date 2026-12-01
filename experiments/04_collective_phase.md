# 04 · Identical pair tests, different three-photon counts

**Question.** Can two preparations give the same three pairwise interference visibilities and still produce different probabilities when three photons meet? Menssen and colleagues demonstrated the collective phase behind this effect. This proposal asks the lab and CELEXTRIX to predict a calibrated, blinded replication. [Original experiment and derivation](https://arxiv.org/abs/1609.09804)

## What to look for

A *tritter* is an optical splitter with three inputs and three outputs. Send one photon into each input. Label an event **111** when each output receives one photon. Prepare two sets of photons with the same magnitude of internal-state overlap for each pair. Timing and polarization are two possible controls. The following numbers assume pure internal states, one photon per input, a balanced Fourier tritter and lossless readout.

| Preparation | Three overlap magnitudes | Pairwise HOM visibilities on balanced two-port tests | Collective phase | Probability of 111 |
| --- | --- | --- | --- | --- |
| A | 1/2, 1/2, 1/2 | 1/4, 1/4, 1/4 | 0 | 7/36 ≈ 19.44% |
| B | 1/2, 1/2, 1/2 | 1/4, 1/4, 1/4 | π | 1/12 ≈ 8.33% |

The ratio is 7/3. The three pairwise HOM measurements see squared overlap magnitudes. The triple coincidence also depends on the phase around a loop of three internal-state overlaps. For $g_{ij}=\langle u_i\!\mid\!u_j\rangle$, write $r_{ij}=|g_{ij}|$ and $\Phi=\arg(g_{12}g_{23}g_{31})$. The ideal prediction is

$$P_{111}=\frac{2-r_{12}^2-r_{23}^2-r_{31}^2+4r_{12}r_{23}r_{31}\cos\Phi}{9}.$$

Substituting 1/2 for every magnitude gives $(2-3/4\pm1/2)/9$. Two realizable reference Gram matrices have unit diagonal, $g_{12}=g_{23}=1/2$ and $g_{31}=+1/2$ or $-1/2$, with conjugate entries in the reverse direction. The positive case has rank three, so polarization alone in a single two-dimensional mode cannot implement both examples. Changing the arbitrary global phase of one photon also leaves the loop product unchanged. [Supplement and experimental setting](https://arxiv.org/pdf/1609.09804)

## How the host can test it

1. Calibrate the tritter transfer matrix and characterize the two preparations, including an independent phase-sensitive reference for the loop. A pair-only fit cannot supply the sign. Freeze the optical predictions for the actual device, including loss, distinguishability, extra photons and readout.
2. Measure the three pair visibilities in randomized, interleaved blocks. Agree on an equivalence margin and collect enough data to resolve it. Each A–B interval must lie within that margin before describing the pairs as matched.
3. Hide the preparation labels from the scorer. Register the two predicted rates and their ordering, then acquire triple counts on fresh blocks. Report 111 counts per independently defined eligible input opportunity, with heralds, live time and losses. If only conditional detected rates are observable, report that denominator and compare it with a model conditioned the same way.
4. Unblind and report the rate difference, uncertainty and agreement with the calibrated prediction. Changed pair overlaps or unresolved drift confound the isolation of the collective phase. Matched pair controls and a precise triple result outside the frozen interval challenge the apparatus model. Too few triples leave the question open.

**Implementation status.** The existing dual-rail engine handles its specified fusion and distinguishability controls. The formula above is an independently published reference for this experiment. The proposed blinded tritter acquisition and calibrated partial-overlap predictor need their own implementation and validation. [Current few-photon engine](../phase_seam_foundation/dual_rail.py)

[All experiments](README.md) · [Run record](RUN_RECORD.md)
