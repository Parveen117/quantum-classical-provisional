# A record an independent lab can replay

Use one copy per experiment. The first table is filled before opening the blind test data. Link the resulting dated file or registration and its hash from the eventual report. Keep calibration, prediction and evaluation datasets separately identifiable.

| Before acquisition | What to write down |
| --- | --- |
| Question and target | Experiment number, device/wavelength, target observable, controls and physical conditions needed for the claim. |
| Prediction | Repository commit, code or equation, ideal number, calibrated expected range, inputs and uncertainty. Timestamp the prediction before acquisition. For a cross-experiment prediction, freeze it after the first measurement and before the second. |
| Device and calibration | Host/operator, run ID, splitter/source/detector identities or cloud backend, reference settings, basis/sign/bit order, firmware, sensor calibration and pre-run checks. |
| Blinding and baseline | Who controls the labels, allowed information per method, randomization, settings reserved for final scoring and when labels will be opened. |
| Counting and exposure | What makes an eligible attempt, coincidence window, number of attempts or acquisition time, target precision from a separate pilot, stopping rule, and how shams, missed and extra clicks are handled. |
| Decision | Primary score, direction, pass margin, uncertainty method, significance or coverage if used, and rule for failed controls. Document any secondary scores. |

Keep time-tagged raw events or provider counts, category totals and live time. For a photon run, show attempts, valid heralds, the required joint detections and accepted events per unit time. Record zero-, one- and multi-click classes as appropriate. Publish the fraction of all eligible attempts as well as the fraction within selected events. Track sensor and ambient temperatures and cooling state for thermal claims. Agree with the host on data access and release.

For example, if 1,000 eligible attempts give 200 heralds, 40 complete readouts and 36 correct labels, report all three numbers. Accuracy on the complete readouts is 36/40 = 90%. Correct decoded events per eligible attempt are 36/1,000 = 3.6%. These are illustrative counts.

After unblinding, report raw observations, confidence intervals, control results, missing blocks, deviations from the registered plan and the exact score calculation. New fits prompted by these data generate predictions for a future dataset. For probabilities from the same acquisition block or for drift across blocks, choose an uncertainty method that respects that dependence.

| Outcome | What to say |
| --- | --- |
| Agrees within the registered margin and controls pass | Name the operation, measured device, acquisition conditions and interval. |
| Precise disagreement with working controls | Give the signed discrepancy and the assumptions it challenges. |
| Too few events, missing calibration or uninformative control | State which question remains unresolved and which measurement is missing. |

The calculator already has a [model acquisition and intake format](../native_relational_qc/MODEL_EXPERIMENT.md) and a [campaign record](../native_relational_qc/EXPERIMENT_CAMPAIGN.md) for supported circuit plans. Additional optical timestamps, temperature traces and device-specific files belong with the host run record. [All experiments](README.md)
