---
title: Recognition Framework AI
emoji: 🔬
colorFrom: green
colorTo: indigo
sdk: static
app_file: index.html
short_description: Bilingual assistant for framework maths and quantum circuits
tags:
  - quantum-machine-learning
  - sanskrit
  - symbolic-reasoning
---

# Recognition Framework AI

Ask questions in English or Hinglish about the Recognition Kernel Framework. The assistant can execute small quantum and algebraic calculations, retrieve Sanskrit primary text, or explain a documented result. It keeps the immediately preceding sandhi result for follow-ups. All inference and calculations run on the device opening the app.

| Try | What it does |
| --- | --- |
| `path 1,2 vs 3` | Evaluates the MR-03 integer cocycle. Both endpoints are 3. Their retained memories are 2 and 0. |
| `i + ū`, then `iska ulta?` | Predicts the sandhi rule, checks the reversible join, then simulates the source-pair search for the remembered sound. |
| `Bell minus banao` | Executes a circuit built from the requested stabilizers and checks its X and Z correlations. |
| `u=-3 v=5` | Computes the value of the finite cubic-response curvature and the four-qubit model's probability of a negative sign. |
| `EMK point (2,1)` | Evaluates the seam mirror and counterclockwise quarter-turn in both orders. |
| `sutra 6.1.77` | Returns the original Sanskrit row with a line link into the 3,983-record edition. |
| `Morphic calculus kya hai?` | Retrieves a source-backed explanation with its reported verification scope. |

## What was trained

The new bilingual router is a supervised linear model trained from scratch on 88 project-authored questions in 11 topics. It uses word and character-trigram features, training-set inverse document frequencies, L2 normalization and ridge regression with regularization 0.35. The downloadable artifact contains the vocabulary, normalization, weights, decision thresholds, source revisions and two small quantum-model checkpoints. Parameter inference uses the weights. Explicitly typed operands and contextual follow-ups have separate routes.

The sandhi expert was fitted with the calculator's phase trainer on four short-vowel examples labelled by its grammar circuit. Its 12 remaining length variants repeat the four family combinations. The cubic-response expert uses the previously trained native four-qubit topology checkpoint. The published evaluation includes all 196 permitted pairs of nonzero integers from −7 through 7 in the response-model checks. Both kinds of quantum inference are ideal classical simulations.

The operator layer is restricted by the input domain of each calculation. In particular, the MR-03 example updates memory with the integer cocycle and compares the result against an independent closed form. The EMK calculation uses the declared plane representation. English and Hinglish explanations are authored and tied to specific research records. Free-form generation, language-wide Sanskrit coverage and hardware speedup are outside this model's evaluation.

## Evaluation and reproduction

On the fixed, project-authored evaluation, the learned router selected the expected topic for **33/33 held-out questions** and declined **12/12 unrelated questions**. These cases were evaluated through the classifier alone. Typed shortcuts do not contribute to the counts. The test set is small, shares the training topics and supplies no independent estimate of general conversational accuracy. [Evaluation cases](evaluation.json) · [Portable model](model.json)

On an additional conversational check written after the weights were frozen, the router recognized **12/22 in-scope questions**, declined the other ten, and declined **8/8 out-of-scope questions**. [Conversational cases and decisions](conversation-evaluation.json)

From a checkout of the calculator, run the following commands. A fresh build retrains the router, checks the pinned catalogue and both Bell targets, evaluates the native response model, and compares the shipped files with the new outputs.

```bash
python -m pip install .
OPENBLAS_NUM_THREADS=1 PYTHONPATH=. python apps/recognition_framework_ai/build.py --check
node tests/framework_ai_browser.cjs
PYTHONPATH=. python apps/recognition_framework_ai/export_model.py recognition-framework-model.zip
```

## Research sources

The Sanskrit root text comes from the pinned electronic witness of Nīleśh Bodas / ashtadhyayi.com. Its 3,983 records are searchable. The two implemented grammatical rule applications have a narrower domain. [Edition and attribution](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/research/panini_grammar/SOURCES.md)

The model records the calculator, Recognition Kernel and Publications revisions. Each answer links to its own source. [Native calculator](https://github.com/Parveen117/quantum-classical-provisional/tree/128ef3b63cd52069ae7c32670a177f0276d424e1) · [Morphic path memory](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/theorum/morphic_recognition/03_cocycle_lifted_path_recognition.md) · [EMK geometry](https://github.com/Parveen117/Publications/blob/60abe9d7085be83759f733afa32981115aebd1cf/papers/emk-recognition-geometry/README.md) · [Repository notice](https://github.com/Parveen117/quantum-classical-provisional/blob/128ef3b63cd52069ae7c32670a177f0276d424e1/PATENT_NOTICE.md)
