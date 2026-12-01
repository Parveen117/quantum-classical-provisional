# 05 · Test our fabricated 810 nm chip across temperature

**Question.** When the CELEXTRIX silicon nitride circuit is fabricated, does it implement the promised optical transfer under specified thermal conditions? The source, chip and detector can operate at different temperatures. Each needs its own measurement.

## From a drawing to a device

The repository contains a geometry-checked 1550 nm layout and scaled starting dimensions for 810 nm. The film thickness does not scale with the wavelength. Before fabrication, a foundry must check its actual material stack, optical modes, splitter balance, bend loss, coupling and design rules. Agree on test structures for separating fibre-coupling loss from on-chip loss. Record the mask revision, die and package identity. Until a named die exists, independent trials on a host's splitter describe the host apparatus. [Original layout](../phase_seam_foundation/PHOTONIC_LAYOUT.md) · [810 nm starting geometry and outstanding design checks](../phase_seam_foundation/CORE_RETARGET_810.md)

## Physical measurements

1. Characterize the packaged die at a reference temperature with calibrated light. Map drive settings to phase, measure insertion loss and splitter imbalance, and fix the preparation/readout calibration. A bright-light result is an optical transfer measurement. Single-photon operation additionally needs the source statistics in [02](02_source_and_interference.md).
2. Use the [sweep plan](../phase_seam_foundation/temperature/sweep_plan_si_spad_810.json) and record actual device configuration, calibrated sensors and uncertainties. The repo grader calls for at least three chip temperatures spanning at least 20 K. A 20 K span is also a 20 °C temperature difference. Use validated operating limits for the actual apparatus.
3. At each stabilized point run the 106 settings with a fresh calibration, then with the original reference-temperature calibration. Apply the deliberate offset control and recheck the two-photon interference point. Keep drift, dark counts, rejected/missing events and loss alongside the output probabilities.
4. Predeclare a TVD tolerance. To pass calibrated logical transfer, each calibrated upper bound must be within tolerance and each deliberately miscalibrated lower bound above it. A control that cannot reveal a known fault leaves the test insensitive. Assess the original-calibration runs separately to learn how much correction the temperature change needed. [Exact grading rules](../phase_seam_foundation/temperature_sweep.py)

## What three different results would mean

| Possible wording after a run | Evidence needed |
| --- | --- |
| “This operation worked on this die at the recorded temperatures.” | Identified die, independently measured output counts and loss, passing controls and declared uncertainty. |
| “Every measured subsystem stayed above the protocol's room-band floor.” | Logs for the chip, source and detector sensor throughout the run. The current floor is 15 °C. The protocol permits and records heating above the band. |
| “This implementation operated without sub-ambient cooling.” | Compare each relevant subsystem against the actual ambient trace with sensor uncertainties and log cooling equipment, setpoints and operating state. A detector actively cooled to 18 °C in a 25 °C room can pass the 15 °C floor. |

A temperature claim covers the tested optical operation and measured device. A room-temperature enclosure cannot establish the temperature of a detector inside it. A successful two-path device would still need additional sources, fusion resources and loss measurements to support a larger processor. [Thermal model and evidence contract](../phase_seam_foundation/TEMPERATURE_SWEEP.md) · [Current audit record](../phase_seam_foundation/temperature/qualification.json)

[All experiments](README.md) · [Run record](RUN_RECORD.md)
