---
title: Pāṇini Quantum AI
emoji: 🔬
colorFrom: green
colorTo: indigo
sdk: static
app_file: index.html
short_description: Learn Sanskrit sandhi with quantum circuits and sūtra search
tags:
  - quantum-machine-learning
  - sanskrit
  - education
---

# Pāṇini Quantum AI

Select two Sanskrit vowels to see the learned rule and the joined sound. Start with **i + u → yu**. Switch to **Find source pairs** and choose **yu** to recover both **i + u** and **ī + u**. In **Sūtra index**, search by number (including Devanāgarī numerals) or by a fragment of the Sanskrit text. The app runs its gate simulations and text search in the browser. The downloaded HTML works offline.

## Model and checks

We fitted the existing four-qubit, five-angle classifier to labels produced by the Pāṇini grammar circuit. The four training pairs are the Cartesian product of short *i* and *u*. The inputs encode left and right vowel family. The model predicts the application of 6.1.101 (same-family lengthening) or 6.1.77 (glide substitution) within this four-vowel, unaccented continuous-speech domain. The 12 further pairs reuse these four family combinations with long vowels. Coverage of these variants measures consistency under length changes.

The native optimizer used its three established restarts and 712 ideal circuit evaluations. The four training pairs attained zero Brier loss. The resulting phase settings agree with the earlier parity checkpoint. A classical XOR gives the same rule choice on this domain. The downloadable model is the native calculator's JSON format. Browser inference executes the compiled gates of the frozen model and checks the seven-qubit join independently. [Model weights](model.json) · [Trainer](https://github.com/Parveen117/quantum-classical-provisional/blob/128ef3b63cd52069ae7c32670a177f0276d424e1/native_relational_qc/self_learning.py) · [Grammar circuit](https://github.com/Parveen117/quantum-classical-provisional/blob/128ef3b63cd52069ae7c32670a177f0276d424e1/native_relational_qc/panini_sandhi.py)

Reverse search runs one Grover iteration over 16 source pairs. On *yu*, the two correct pairs each have probability 25/64, giving a total of 25/32. These are ideal simulation probabilities. All six outputs and their 96 candidate probabilities are checked against the exact calculator. Hardware performance and speed advantage were outside the experiment.

## Text witness

The reference index contains 3,983 numbered records from the pinned electronic sūtrapāṭha. The two executable rules are identified separately in the interface. Credit for the electronic witness goes to **Nīleśh Bodas / ashtadhyayi.com**. Only the ancient root text and record identifiers are included. The accompanying English explanations of the two laboratory examples were written for this demo. [Edition and attribution](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/research/panini_grammar/SOURCES.md) · [Pinned root text](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/research/panini_grammar/SUTRAPATHA.tsv) · [Source publisher](https://github.com/ashtadhyayi-com/data/tree/5744762f010d677cfb43f347a42d02796cf615d6)

## Reproduce

From the calculator repository, install the core and run the following commands. The builder retrains the model from the four grammar labels, regenerates the gate programs, validates the full catalogue against its pinned SHA-256, and compares the resulting standalone HTML and model bytes. A new build can also take the original catalogue with the `--catalogue PATH` option.

```bash
python -m pip install .
PYTHONPATH=. python apps/panini_quantum_ai/build.py --check
node tests/panini_space_browser.cjs
```

The public Space needs just this README, `index.html` and `model.json`. The project uses the existing repository notices. [Calculator repository](https://github.com/Parveen117/quantum-classical-provisional) · [Patent notice](https://github.com/Parveen117/quantum-classical-provisional/blob/128ef3b63cd52069ae7c32670a177f0276d424e1/PATENT_NOTICE.md)
