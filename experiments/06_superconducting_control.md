# 06 · Check the parity rule on a superconducting processor

**Question.** Can a separate gate-based implementation reproduce the sign of a three-qubit parity correlation? A cloud processor gives a useful independent check of the preparation, phase convention and readout software while the optical lab is being arranged.

## Proposed control

1. Prepare three qubits in 000. Apply a Hadamard to the first and use it as the control of two controlled-NOT gates onto the others. This gives $(\lvert000\rangle+\lvert111\rangle)/\sqrt2$. Apply S or its inverse to one qubit, giving the relative phase $+i$ or $-i$. These are programmed labels, one for each preparation.
2. Measure the first qubit in Y and the other two in X. In the usual circuit convention, apply S-dagger followed by H before a Z readout for Y, and H before a Z readout for X. Freeze qubit mapping, bit order and sign conventions. Check both preparations on an ideal simulator before requesting a device run.
3. Interleave both labels with equal planned shots. Keep the hardware ID, job ID, transpiled circuits, timestamp, all counts, failures and the label key. Decode raw bit strings while the labels are hidden. Report conditional parity by label, a label-shuffle control, and uncertainty. Keep any readout mitigation alongside the raw result. An opposite sign with adequate statistics challenges the circuit/mapping prediction. Unresolved data are inconclusive.

**Expected outcome.** With ideal gates the +i preparation gives even parity and the −i preparation gives odd parity. Any two bits are uniformly distributed in the chosen bases. A real device can lose contrast. A proposed device endpoint is a lower confidence bound above 1/2 for the predicted parity in each branch, with joint coverage agreed before the run. A successful superconducting run validates this circuit implementation under its measured conditions. Optical interference, physical photon loss, herald production and room-temperature operation need optical measurements.

**What already ran.** The committed IBM Marrakesh evidence concerns another question. In four error-injection/control cases, the expected error signature was the unique most frequent result in each set of 4,096 measurements. A third programme is the existing two-bit decoder replication. Each has different predictions and scores. [Marrakesh hardware record](../qec_error_control_lab/hardware_evidence/da2raps3jnrc73ae9n80_hardware_certificate.json) · [Two-bit decoder protocol](../docs/publication/parity_replication_plan.md) · [Matching optical parity experiment](03_three_photon_fusion.md)

[All experiments](README.md) · [Run record](RUN_RECORD.md)
