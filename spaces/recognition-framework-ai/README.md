---
title: Recognition Framework AI
emoji: 🔬
colorFrom: green
colorTo: indigo
sdk: static
app_file: index.html
short_description: Maths and physics assistant with cited sources
tags:
  - quantum-machine-learning
  - sanskrit
  - symbolic-reasoning
---

# Recognition Framework AI 0.3.0

Run a local research tutor for Pāṇini, morphic mathematics, physics proposals and quantum circuits. Learners can ask in English or Hinglish, examine a commit-pinned source and try a related calculation. The browser demo and embeddable JavaScript use the same model and operators. Each integrator controls their own session data.

## Maths and physics reading layer

The 0.3.0 release adds an offline reading index built from **18 selected public files in four project repositories**, split into 724 source passages. It covers zero as a connected measurement-cut reference, morphic algebra and calculus, the quantum measurement interface, emergent geometry proposals, gravity experiment obligations and explicitly open mathematical gates. Each returned source points to an exact Git revision and line. The most consequential status questions have reviewed, source-specific answers; broader questions show a matching passage as an excerpt. The project does not ingest private repositories.

Try `zero as cut kya hai in maths?`, `Zero as cut se physics theory kaise banti hai?`, `Has quantum gravity been experimentally validated?` or `What remains open in RH positivity?`. An indexed excerpt is a repository claim, not an independent proof or physical measurement. If no source fits, the assistant declines instead of inventing a theory.

The original 11-topic classifier and its weights remain unchanged. The added corpus builds a local term-weighted search index; **this release is not a generative-model fine-tune on all repositories**. [Pinned source manifest](https://github.com/Parveen117/quantum-classical-provisional/blob/c9619c24235ec862f399ff5f4014231a52f5a618/apps/recognition_framework_ai/theory_sources.json) · [Searchable corpus](theory-corpus.json).

| Try | Result |
| --- | --- |
| `i + ū`, then `iska ulta?`, then `which rule?` | Derive yū, recover its two possible pairs, and open the original sūtra. |
| `response curvature for two coefficients`, then `-3,5` | Supply the missing inputs on a second turn and obtain the exact finite response −5/108. |
| `loop 4,-1,2 \| 3,0,5` | Apply vertex-potential offsets to the three directed edges. The adjusted readings are 1, 4, 0 and the total stays 5. |
| `path 1,2 vs 3` | Both routes reach 3. The integer cocycle stores memories of 2 and 0. |
| `Bell minus banao` | Synthesize and simulate a two-qubit Bell circuit. Its XX correlation is −1 and ZZ is +1. |
| `EMK point (2,1)` | Compare the mirror and quarter-turn in both orders. |
| `sutra 6.1.77` | Read the Sanskrit record with its source line. |

## Embed in a lab or learning app

Download [recognition.mjs](recognition.mjs). The single ES module works in a modern browser or Node.js with no runtime dependencies. The standalone [index.html](index.html) can also be downloaded and opened offline.

```js
import { version, createSession } from "./recognition.mjs";
const lab = createSession({ language: "en" });
const result = lab.ask("loop 4,-1,2 | 3,0,5");
console.log(version, result.status, result.value.adjusted); // 0.3.0 computed [1, 4, 0]
lab.clear();
```

Create one session per user conversation. `ask(question, language?)` accepts up to 360 characters. Languages are `hi` (Hinglish) and `en`. A result includes `status`, `topic`, `text`, `detail`, `source`, `computed` and `value`. Source explanations, suggested topics and missing-input prompts can contain prose. Read the status before consuming a structured value.

| Status | Meaning |
| --- | --- |
| `computed` | A supported operator executed with explicit operands. The structured result is in `value`. |
| `lookup` / `not_found` | The pinned text search returned records or reported an empty result. |
| `source` | A research topic matched, with an explanation and a source link. |
| `needs_input` | The suggested operator needs operands. The user may supply them on the next turn. |
| `invalid_input` | The request or operands failed validation. |
| `unsupported` | The assistant declined the question. |

The `source` status now also covers the pinned maths and physics reading index. `method: "source-card"` identifies a reviewed status answer and `method: "indexed"` identifies an excerpt selected by search. Both link to the underlying manuscript. Neither indicates physical validation.

History for follow-ups lives in the session only. `clear()` resets that state. Explicit inputs take precedence over pending questions. Numeric inputs use bounded integers. The loop accepts 2–24 edges and equally many vertex potentials from −99 to 99. The last edge returns to the first vertex. The returned total stays fixed when an edge gains the difference of its endpoint potentials. The guarantee applies to this specific transformation.

## Training and pilot evidence

The router was trained on 264 supported and 44 outside examples. The original fixed evaluation was 33/33 for both versions. On the earlier conversational set, correct routes improved from 12/22 to 22/22. On 44 newly reserved questions, the first release got 22 correct and this one got 38 correct, with three wrong topics and three abstentions. Outside the supported topics the first model declined 22/22 and this one declined 20/22 on the same new set. These are project-authored tests. Customer testing is the next source of evidence. [Frozen pilot set](https://github.com/Parveen117/quantum-classical-provisional/blob/cc8d954f736bf9dc6dfa37a22eb1b74f8f9bab62/apps/recognition_framework_ai/pilot_check.json) · [Individual pilot decisions](pilot-evaluation.json) · [Portable weights](model.json)

The question classifier uses word and character-trigram features and ridge regression. The circuit layer uses the native calculator's existing four-qubit sandhi and curvature checkpoints. The 7-qubit join and exact algebraic checks retain their original limits. The quantum results are ideal CPU simulations.

## Reproduce

From a calculator checkout, run the following commands. The benchmark measures warm, single-session operations on the local CPU. It reports individual p50 and p95 timings and the SDK size.

```bash
python -m pip install .
python apps/recognition_framework_ai/build_theory_corpus.py --check \
  --checkout Parveen117/Recognition-Kernel-Framework=../Recognition-Kernel-Framework \
  --checkout Parveen117/Publications=../Publications \
  --checkout Parveen117/Quantum-Classical-public=../Quantum-Classical-public \
  --checkout Parveen117/quantum-classical-provisional=.
OPENBLAS_NUM_THREADS=1 PYTHONPATH=. python apps/recognition_framework_ai/build.py --check
node tests/framework_ai_browser.cjs
node apps/recognition_framework_ai/benchmark.mjs
PYTHONPATH=. python apps/recognition_framework_ai/export_model.py recognition-framework-model.zip
```

## Research sources


The Sanskrit root text comes from the pinned electronic witness of Nīleśh Bodas / ashtadhyayi.com. Its 3,983 records are searchable. The two implemented grammatical rule applications have a narrower domain. [Edition and attribution](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/research/panini_grammar/SOURCES.md)

The model records the calculator, Recognition Kernel and Publications revisions. Each answer links to its own source. [Native calculator](https://github.com/Parveen117/quantum-classical-provisional/tree/128ef3b63cd52069ae7c32670a177f0276d424e1) · [Morphic path memory](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/theorum/morphic_recognition/03_cocycle_lifted_path_recognition.md) · [EMK geometry](https://github.com/Parveen117/Publications/blob/60abe9d7085be83759f733afa32981115aebd1cf/papers/emk-recognition-geometry/README.md) · [Repository notice](https://github.com/Parveen117/quantum-classical-provisional/blob/128ef3b63cd52069ae7c32670a177f0276d424e1/PATENT_NOTICE.md)
