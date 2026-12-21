# Recognition quantum calculator: sustained self-learning

**Objective:** learn a portable relationship between complementary Pauli readouts and their later measurement outcomes, so the calculator can refine estimates from experience rather than commit permanently to an ideal model. This continues [cross-domain transfer](CROSS_DOMAIN_TRANSFER.md); it is a new learner, not a claim that the earlier donor ranking or a physical quantum circuit was trained.

## Predeclared two-hour campaign

The [protocol](extended_learning_manifest.json) records a 7,200-second measured training budget, 600-second checkpoints, disjoint seeds, evidence sizes and comparators. Python 3.12 and NumPy 2.3.5 are pinned. The training generator calls the actual native calculator at width 3 for all eight GHZ phase states; its two complementary X/Y readouts are converted to certified 32-bit probability thresholds using the previous campaign's exact enclosure. All five returned signatures are independently checked for each invocation.

Each new training batch contains 32,768 episodes at one of six alternating per-axis evidence sizes (4, 8, 16, 32, 64, 128). The simulator chooses a hidden phase and a common contrast from 16 declared levels, then draws two count pairs: evidence and 32 later outcomes per axis. **The learner updates only from counts, not hidden phase, contrast or generating probabilities.** The in-family development stream never updates the model or selects a checkpoint. It records the evolution of learning independently of the unseen test.

The sufficient statistics record the number of observations and two subsequent success-count sums in each (n,kx,ky) cell. The recognition learner pools the eight signed permutations (axis exchange and complement) of those observations. Complement changes success counts s to m-s and k to n-k; axis exchange swaps the two observations and both forecasts. The pooled counts are computed from the same records as the matched classical unpooled table. Both use the same Jeffreys smoothing and prior weight per original observation. This is symmetry-aware classical statistical learning applied to exact quantum-model readouts; its benefit must be measured, not assumed.

The trainer uses fresh deterministic batch seeds throughout the measured wall-clock interval. Every checkpoint stores cumulative batch counts, elapsed time, model SHA-256 and the frozen development metrics. The latest model and checkpoint record are saved atomically. Actual time and batch count are measured, not extrapolated. Time includes checkpoint operations. The full deterministic replay reproduces each checkpoint by batch count, not elapsed wall time.

## Unseen problem suite (no updating after freeze)

After the final state is hashed, the runner calls the native calculator at 17, 257 and 2,056 sites, with eight hidden phase alternatives each. The latter width was exercised in earlier work, but all three are held out from this campaign's training. Width is never an estimator input; matching marginal signatures do not constitute independent physical devices.

Each of five evaluation scenarios is scored on 4,096 new episodes per evidence size per width:

- Ideal contrast (control: this family is familiar).
- Odd symmetric contrasts withheld from all training.
- Unequal X/Y contrast combinations withheld from training.
- Affine asymmetric readout bias, absent from training.
- Mixtures of distinct GHZ phase preparations, absent from training; convex combinations of exact native marginal thresholds are used.

These are explicit synthetic readout/mixture models, not measured hardware noise. All estimators see exactly the same evidence count pair and the same later simulated outcomes. In total the frozen evaluation has 368,640 episodes and 23,592,960 later simulated bits. It tests out-of-training-regime generalization, not arbitrary quantum problems. A short implementation smoke replay was performed before long training, with a distinct pinned smoke seed. The final evaluation seed has not been executed during development, and no final scores are used for training, selection or tuning. This is a reproducible held-out simulation, not a secret third-party benchmark.

Classical controls: empirical frequency, Jeffreys estimation, exact ideal-phase-family Bayesian posterior mean, Bayesian posterior mean under the known uniform training phase/contrast mixture, and a matched unpooled empirical conditional learner with identical training observations. The relation learner has no hidden state or probability access. Scores are per-bit Brier loss (lower is better), and squared error versus the quantized simulator probability is supplementary; both are retained as integer numerators/denominators. Binary binomial samples, the 32-bit probability quantization, and 10^-6 forecast quantization are part of the declared computational experiment.

## Run and verify

```sh
python3.12 -m pip install numpy==2.3.5
python3.12 -m unittest -v native_relational_qc.test_extended_learning
python3.12 -m native_relational_qc.extended_learning train --out /tmp/nrqc-sustained
python3.12 -m native_relational_qc.extended_learning verify --out /tmp/nrqc-sustained
# Regenerate every training batch and checkpoint, plus final evaluation.
python3.12 -m native_relational_qc.extended_learning verify --out /tmp/nrqc-sustained --full
```

The quick verifier checks the exact model digest, count invariants, dependency hashes, native signatures and all frozen evaluation scores. Full replay also regenerates every training batch and development checkpoint; it requires comparable CPU time. Wall-clock timing is runtime metadata, not an algebraic proof. The workflow independently replays frozen evaluation before publishing, retains model and certificate, and refuses to publish smoke mode in the sustained-results section. The source pins and result table make a weaker or negative comparison just as reproducible as a gain.

The repository's bounded push-triggered training workflow trains for two hours on a CPU runner and publishes only after verification. No QPU, hardware calibration, speedup claim, or production deployment is involved. If the run fails or cannot publish, the README remains explicit that the sustained result is pending.
