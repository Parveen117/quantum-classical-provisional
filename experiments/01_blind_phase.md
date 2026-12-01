# 01 · Find and correct a hidden optical phase fault

**Question.** Can the calculator select a revealing measurement, estimate a hidden relative phase and improve the next operation on a host's interferometer? This is the first experiment to request. A host can begin with classical light on a two-path interferometer before a CELEXTRIX chip exists. A single-photon follow-up needs a characterized source.

## What the two settings do

The operation exchanges two optical paths. The intended exchange and an exchange with an extra quarter-cycle phase send an input to the same output port. Counting endpoint arrivals alone gives the same answer. The extra phase matters when that output later interferes with another path.

Prepare equal amplitudes on a test path and a bypass reference, then recombine them. Under the ideal balanced model, one analyzer has $p_+(\phi)=(1+\cos\phi)/2$. At zero analyzer offset the intended exchange gives 1 and the quarter-cycle fault gives 1/2. A randomized phase can also give 1/2 at that setting. Read a second quadrature to resolve the sign and use the full phase scan to distinguish a coherent shift from lost contrast. For real optics the lab supplies the measured balance, contrast and reference phase.

## How to run a fair blind comparison

1. The host calibrates the input, splitter, reference and readout. Agree on the range of phase faults, the instrument's normal phase-stepping calibration, the stopping rule and a held-out set of settings that neither method can use during fitting.
2. An operator privately randomizes the sign and size of injected shifts and includes zero-shift trials. Give both methods equivalent independent trials, the same information, and equal **total probe budget**, including calibration. Interleave trials to reduce drift bias. For a bright-light pilot, match flux and exposure or metered energy and report that unit explicitly.
3. Freeze each method's permitted probing and correction rule. Record which measurements it requested, its estimated shift, and the physical correction actually applied. The public observer adapter can check measurement sufficiency. A host-specific controller, actuator calibration and fit are needed for an automated repair.
4. Take fresh readings on the reserved settings after correction. Preserve the raw before/after counts and sham trials. The operator opens the fault key only after the score and the two methods' outputs have been saved.

**How to decide.** One practical primary score is mean held-out total variation distance (TVD) between measured and target probabilities. TVD is half the sum of absolute probability differences and ranges from 0 to 1. Register a minimum useful improvement, a maximum sham false-alarm rate and the uncertainty method. Report improvement over the standard method on matched runs with an interval. A lower error on the data used for the fit does not establish a repair. If the interval includes no improvement, report that outcome.

**Scale of the first device test.** The existing exchange protocol has 80 input/angle settings, 24 reference-assisted settings and two guard controls, for a total of 106. A two-path pilot establishes only the tested unit. The larger protocol covers the designed exchange core once the input and readout paths exist. The public observer audit tests a local model. Its optional device decoder needs separately supplied pinned source and calibrated uncertainty inputs. [Observer adapter](../phase_seam_foundation/PHOTONIC_OBSERVER.md) · [Exchange protocol](../phase_seam_foundation/PHOTONIC_EXCHANGE.md) · [106 settings](../phase_seam_foundation/photonic_exchange_protocol.json)

[All experiments](README.md) · [Run record](RUN_RECORD.md)
