# Experiments for the quantum calculator and the 810 nm photonic prototype

**Start here for the lab meeting.** We want to learn whether the CELEXTRIX calculator can tell an experimentalist which measurement will expose a hidden optical error, predict the result before the run, and help correct the error on real equipment. A second set of tests asks which properties of several photons are visible only when the photons are measured together.

**Pehli baar padh rahe ho?** [Framework ka seedha matlab, ek calculation aur panel ke sawaal](FRAMEWORK_AUR_SAWAAL.md). For an independent lab, start with the table below and the [one-page run record](RUN_RECORD.md).

## How the framework works on a bench

1. **Name the question.** An example is “did this operation put the light wave a quarter-cycle ahead of its reference?” The target is a relative phase. The two output powers alone can hide it.
2. **Specify a preparation and a measurement.** The calculator uses ordinary quantum amplitudes to predict probabilities for each available measurement. A separate observer calculation asks whether two possible states of the apparatus can give identical readings and different answers to our question.
3. **Choose a reading that can tell them apart.** Here the lab mixes the output with a known reference path. In one analyzer setting the ideal probability at the selected port is 1 for the correct operation and 1/2 for the specific quarter-cycle error. A phase scan distinguishes other alternatives. The lab fixes its predicted ranges before seeing the blind data.
4. **Count, compare and keep the discrepancy.** The lab records every attempt, including missing or extra clicks. The difference between the observed and predicted distributions is the *residue*. Before the run we declare how much difference counting noise, drift and calibration can explain. We test any correction on fresh data. An unexplained difference becomes a result to investigate.

The term *observer* refers to the preparation, measurement choices and inference made from the readings. The physical sensor is an ordinary detector. The contribution under test is selecting a useful measurement and making a checkable prediction with an explicit uncertainty budget. [Recognition state and residue](../README.md#2-what-is-recognized) · [Photonic observer mathematics](../phase_seam_foundation/PHOTONIC_OBSERVER.md)

## What we propose to run

| Experiment | What the audience will see | What exists today |
| --- | --- | --- |
| [01 · Blind optical fault and repair](01_blind_phase.md) | A host hides a phase fault. Two settings look identical in ordinary counts. The chosen reference reading exposes the fault. A fresh setting scores the repair against standard calibration. | Exact optical response and local observability checks. The blind comparison and physical correction are proposed. |
| [02 · Photon source and two-photon interference](02_source_and_interference.md) | The lab counts single photons and pairs. When two matched photons arrive together, coincidences at separate outputs dip. | Source specification, ideal interference law and grading code. A measured source and visibility are needed. |
| [03 · Three photons reveal a hidden detector label](03_three_photon_fusion.md) | Any one or two readouts hide the label. All three together reveal it in the ideal model. A second run tests whether the earlier two-photon measurement predicts the later correlation. | Exact fusion branches and a conditional visibility law. Both physical tests are proposed. |
| [04 · Same pair tests, different triple counts](04_collective_phase.md) | Every pair has the same interference visibility in two preparations. The ideal chance of getting one photon in each output changes from 8.33% to 19.44%. | Published effect and a worked reference calculation. A calibrated three-port predictor and an independent run are development work. |
| [05 · Our own 810 nm chip and its temperature](05_chip_and_temperature.md) | A fabricated device repeats the optical checks as its temperature changes. Logs show which components required cooling. | A 1550 nm layout, nominal 810 nm dimensions and a sweep protocol. Fabrication and thermal measurements are open. |
| [06 · Superconducting control on a cloud processor](06_superconducting_control.md) | A three-qubit circuit tests the same parity mathematics on another type of hardware. | The proposed control has its own scoring rule. A separate IBM error-detection run is already recorded. |

**Order and lab access.** Start 01 on a host interferometer with a reference path, a controllable phase and an independent operator. Start 02 with an optical lab that can supply coincidences and timestamps. Test 03 once two Bell pairs and adequate four-photon event rates are available. Test 04 needs a balanced three-port splitter and control over the photons' internal states. Foundry review for 05 can run alongside the bench work. The first experiments can use a partner's optics. Record the actual apparatus and wavelength. Only a measurement on the fabricated CELEXTRIX device establishes its performance. Test 06 can run independently.

## What is already on record

| Evidence | What it supports |
| --- | --- |
| [PC benchmark](../native_relational_qc/LARGE_REGISTER.md) | Selected correlations in one structured 2,056-qubit simulated GHZ+T circuit used 26.7 MiB peak worker memory. This describes a software workload. |
| [IBM Marrakesh record](../qec_error_control_lab/hardware_evidence/da2raps3jnrc73ae9n80_hardware_certificate.json) | The predicted error pattern was the unique most frequent reading in each of four cases, with 4,096 shots per case. This concerns superconducting hardware. |
| [Optical model audit](../phase_seam_foundation/dual_rail/qualification.json) and [thermal audit](../phase_seam_foundation/temperature/qualification.json) | The proofs and software checks supply ideal predictions. Both audit records report zero measured runs. No CELEXTRIX 810 nm chip measurement appears in these records. |

For other experimental programmes in this repository, see the [two-bit parity decoder hardware replication](../docs/publication/parity_replication_plan.md), the [software replication report](../docs/publication/software_replication_20261130.md), the [multi-ledger operator-memory replication](../MULTI_LEDGER_REPLICATION_PROTOCOL.md) and the [repeated acquisition format](../native_relational_qc/EXPERIMENT_CAMPAIGN.md). The two-bit decoder and the three-photon parity measurement answer different questions.
