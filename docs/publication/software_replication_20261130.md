# Three software experiments with NRQC v1.2.0

On 30 November 2026 we ran the released calculator on a classical computer. The parity experiment used 7,168 simulated measurements across seven configurations. The Sanskrit vowel and order-finding experiments compared complete probability distributions. The OSF registration covers a separate future physical IBM Quantum job. This record contains no device measurements or hardware job ID. [Raw results](../../benchmarks/records/software_replication_20261130.json) · [Replay script](../../benchmarks/software_replication.py) · [OSF registration](https://doi.org/10.17605/OSF.IO/QMZ6V)

## How often did the parity decoder return both bits correctly?

For each supplied check in the order `00, 01, 10, 11`, the expected answer was respectively `00, 11, 10, 01`. We ran 256 shots per check. Qiskit Aer simulated the two-wire circuit using the gate and readout noise it derives from two IBM backend snapshots dated 26 February 2025. Both layouts mapped the logical wires to indices 0 and 1. The archived observations describe the two models on these wires.

| Calibration model | Correct shots for the four checks | Correct overall | Lowest of the four | Checks with a unique correct winner |
| --- | --- | ---: | ---: | ---: |
| Marrakesh | 252, 252, 253, 246 | 1,003/1,024 (97.95%) | 246/256 (96.09%) | 4/4 |
| Fez | 246, 236, 247, 235 | 964/1,024 (94.14%) | 235/256 (91.80%) | 4/4 |

We then used ideal gates and flipped each measured bit independently with probability *p*. Both bits survive with probability (1 − *p*)². Each row is one seeded sample of 1,024 shots.

| Per-bit flip chance | Expected fraction correct | Observed correct shots | Checks with a unique correct winner |
| ---: | ---: | ---: | ---: |
| 0% | 100% | 1,024/1,024 | 4/4 |
| 10% | 81% | 817/1,024 | 4/4 |
| 25% | 56.25% | 575/1,024 | 4/4 |
| 50% | 25% | 256/1,024 | 2/4 |
| 100% | 0% | 0/1,024 | 0/4 |

With a 50% flip chance, all four answers are equally likely. Two checks happened to have the predicted answer as the unique winner, so the four-check criterion failed. At 100% every observed two-bit word was the complement of the correct answer. The JSON includes all counts, including zeros, along with seeds, layouts and calibration file hashes.

## Which vowel pairs could produce a given sandhi form?

We checked the 16 ordered pairs from *i, ī, u, ū* against a hand-listed table. For each of the six resulting forms we ran one Grover iteration and checked every candidate probability with an independent Qiskit statevector of the exported circuit. All 96 probabilities agreed to within 1.12 × 10⁻¹⁵.

| Requested form | Valid pairs per form | Chance of a valid pair with a uniform guess | Chance after one search iteration |
| --- | ---: | ---: | ---: |
| ī, ū | 4 of 16 | 25% | 100% |
| vi, vī, yu, yū | 2 of 16 | 12.5% | 78.125% |

For example, *u + i* and *ū + i* can both produce *vi*. The 78.125% is the combined probability of recovering either valid pair in this four-vowel model.

## Can the calculator recover the factors of 35?

We gave the calculator the modulus 35, base 2 and eight bits of phase precision. It evaluated all 256 possible readings with an arithmetic circuit, without supplying the factors or period. An independent NumPy Fourier transform of the modular-power sequence agreed with each reading's probability to within 4.81 × 10⁻¹⁵. Both decoding methods recovered **5 and 7**.

| How each reading was decoded | Ideal probability that one reading yields the factors |
| --- | ---: |
| Try continued-fraction convergents | 29.2343% |
| Also try twice each candidate denominator | 45.4235% |

These are probability weights summed over the exact distribution. The experiment measures accuracy on this small input. It supplies no timing comparison with classical factoring.

## Reproduce the archived record

The machine-readable record lists the package versions and simulator seeds. The originating run used Python 3.12.14 and the released wheel with SHA-256 `b7f6c6b0a4020d953b47f32eae3ea5255d87b27b904f20552962400571dd78b1`. From the repository checkout and a clean Python 3.12 environment, install that wheel and the versions used for sampling.

```bash
python -m pip install https://github.com/Parveen117/quantum-classical-provisional/releases/download/v1.2.0/native_relational_qc-1.2.0-py3-none-any.whl#sha256=b7f6c6b0a4020d953b47f32eae3ea5255d87b27b904f20552962400571dd78b1 numpy==2.3.5 qiskit==2.6.2 qiskit-aer==0.18.4 qiskit-ibm-runtime==0.52.1
OMP_NUM_THREADS=1 QISKIT_PARALLEL=FALSE python -I benchmarks/software_replication.py --out replay.json
```

The repository test also replays these experiments in the CI environment that includes IBM Runtime and Qiskit Aer. Replaying with the same seeds checks reproducibility. It does not increase the experimental shot count. [Archived software](https://doi.org/10.5281/zenodo.24624377) · [Replay test](../../tests/test_software_replication.py)
