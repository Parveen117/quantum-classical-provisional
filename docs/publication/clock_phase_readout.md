# One phase reading on a classical computer

How much work does the calculator need to produce one phase reading? For a clock whose cycle length is already known, `nrqc phase-shot` follows one possible reading, one bit at a time. At 12 bits it visits 12 bit positions and stores the resulting word. The command accepts the four- and six-position teaching clocks. It reports which clock it was given.

```bash
python -m pip install .
nrqc phase-shot six --bits 8 --shots 1 --seed 7
```

This example returns `01010101`. Repeating the command with the same seed reproduces the reading. With multiple shots the command returns counts for the words actually observed. The clock starts in one position, so its phase components have equal weights. For each shot the simulator chooses a component, applies the feedback from the bits already read and draws the next bit. The conditional probabilities use binary64 arithmetic. The semiclassical Fourier readout is an established construction. [Griffiths and Niu, 1996](https://doi.org/10.1103/PhysRevLett.76.3228)

## What the arithmetic circuit demonstrated

For an independent check, the calculator's existing Shor circuit received only a small modulus, base 2 and four bits of precision. Across the readings, its existing scoring rule recovered **3 × 5 for 15** and **3 × 7 for 21**. The ideal chances that one reading yields the factors were **75.00%** and **29.80%**, respectively, using the repository's `convergents_and_doubles` rule. These are sums of exact outcome probabilities. The new clock command takes the cycle length from its preset. Discovering an unknown cycle still belongs to the arithmetic computation. [Exact circuit](../../native_relational_qc/RECORD_PHASE.md)

We also ran the exact circuit for 21 at three precisions, without supplying the period. The work register occupied at most six basis values on any one branch. The number of distinct final readings with nonzero probability grew from 16 to 4,096. Construction and execution times below exclude conversion of the final probabilities for comparison.

| Phase bits | Nonzero final readings | Intermediate branch points | Elapsed time on this computer |
| ---: | ---: | ---: | ---: |
| 4 | 16 | 15 | 0.383 s |
| 8 | 256 | 255 | 1.065 s |
| 12 | 4,096 | 4,095 | 56.953 s |

## How we checked the readout

The audit generated an independent Fourier distribution from each clock's successive positions. At 4, 8 and 12 bits, all **8,736** probabilities agreed with the distribution implied by the bit sampler to within **8.4 × 10⁻¹⁷**. The audit also compared all 16 outcomes of each four-bit arithmetic circuit to its clock.

The following timings apply to **one reading of the known six-position clock**. They are medians of five batches of 256 draws on one x86-64 Linux machine. Times exclude imports, command startup and output formatting. The table methods use NumPy's fast Fourier transform to build a cumulative probability table.

| Phase bits | Draw bit by bit | Rebuild table and draw | Draw from a saved table | Size of saved table |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 1.502 µs | 47.206 µs | 0.559 µs | 128 bytes |
| 8 | 3.299 µs | 76.432 µs | 0.565 µs | 2 KiB |
| 12 | 6.377 µs | 584.256 µs | 0.576 µs | 32 KiB |

The bit-by-bit method needs no table. A saved table gave the fastest repeated draws here. At 12 bits, a separate warm draw peaked at 216 additional traced bytes for the bit sampler and 268,224 for rebuilding the table. These allocations exclude pre-existing objects and untraced native memory. Total process memory and end-to-end CLI latency were outside this measurement.

## What one reading can tell us

Imagine someone picks one clock by a fair coin toss and hands you just its phase reading. Both clocks can produce a reading at zero or halfway around the dial. Even a reader using the best possible decision rule sometimes guesses the wrong clock.

| Phase bits | Smallest possible chance of choosing the wrong clock |
| ---: | ---: |
| 4 | 18.7500% |
| 8 | 16.6748% |
| 12 | 16.6667% |

For equal prior probabilities, the minimum error is half the sum, over all readings, of the smaller of the two clock probabilities. Each shared phase, zero and one half, carries weight at least one sixth in each ideal clock. Together these guarantee an error floor of one sixth even as phase precision increases. This measures clock identification from one reading. The factoring probabilities above answer a different question.

## Reproduce the measurements

From a checkout with NumPy and the calculator installed, run the following command. The full arithmetic-circuit profile is included in the audit.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=. python benchmarks/phase_shot_audit.py --out clock-audit.json
```

[Raw measurements and source hashes](../../benchmarks/records/clock_phase_readout_20261202.json) · [Audit script](../../benchmarks/phase_shot_audit.py) · [Regression tests](../../tests/test_native_phase_shot.py)
