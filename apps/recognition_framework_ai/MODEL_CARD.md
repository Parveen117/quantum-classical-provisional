---
language:
- en
- hi
pipeline_tag: text-classification
tags:
- quantum-machine-learning
- symbolic-reasoning
- numpy
---

# Recognition Framework AI 0.2.1-dev.3 development candidate

A local, bilingual assistant for Pāṇini grammar, morphic mathematics and bounded quantum-circuit calculations. Its question classifier selects one of 11 research topics or declines the question. The runtime can retrieve a cited passage, ask for missing operands, or return a checked calculation with its source. The output language can be English or Hinglish. Training includes Roman Hindi and Devanagari. [Browser app and source](https://github.com/Parveen117/quantum-classical-provisional/tree/master/spaces/recognition-framework-ai)

## Use the trained model

The standalone JavaScript module contains the weights, operators and searchable Sanskrit text. It has no runtime dependencies or remote inference calls. Import it into a browser or Node.js application and give each conversation its own session.

```js
import { createSession } from "./recognition.mjs";
const tutor = createSession({ language: "hi" });
tutor.ask("i + ū");
console.log(tutor.ask("iska ulta?").value.pairs);
// [["i", "ū"], ["ī", "ū"]]
tutor.clear();
```

For Python topic classification, keep `model.json` and the accompanying `router.py` in one directory. Use Python 3.11 or later with NumPy; this candidate is verified on Python 3.12. The score and margin still describe the unchanged statistical `candidateTopic`, including when a relational intent rule selects a different final `topic`. These scores are uncalibrated. The portable model embeds its policy; inference does not read training or evaluation files.

```python
import json
from pathlib import Path
from router import predict

weights = json.loads(Path("model.json").read_text(encoding="utf-8"))
print(predict(weights["router"], "Bell pair ke gates kaun se hain")["topic"])
# bell
```

## What the model learned

Training used 264 supported questions, 24 per topic, and 44 rejection examples. All 308 were authored for this project. A ridge classifier uses 3,117 word and character-trigram features, inverse document frequencies and normalized feature vectors. The output includes 11 topic vectors and one rejection vector. Acceptance also depends on the score, the margin and the fraction of recognized words. The earlier four-qubit sandhi and curvature checkpoints supply the quantum predictions. Their circuits run on a classical CPU. Grammar lookup and algebraic operators use the published definitions directly. [Frozen training code and questions](https://github.com/Parveen117/quantum-classical-provisional/tree/0f2920e1616442f879e8a28b1849ed41258b0d26/apps/recognition_framework_ai)

This candidate retains every existing statistical model field, training prompt and numerical threshold. It adds an authored Pāṇinian-inspired policy that distinguishes a requested surface from requested antecedents, assigns polarity to requested operations, distinguishes descriptive combination from a request to combine, and rejects missing/contradictory directions. Request-scope rules distinguish proof-status questions from requests for new proofs, and block empirical/personal conclusions that the packaged evidence cannot establish. The Devanagari intent tokenizer preserves vowel marks and excludes danda punctuation. It is not a complete language parser or a new generative model.

Candidate 3 evaluates requested goals across clauses, so a negated operation can be excluded while an affirmative alternate operation remains available. It recognizes a bounded set of English, Roman Hindi and Devanagari inflections and input/output roles. A request for an existing certification status is distinct from a request to produce a new certificate. Scope and unresolved goal conflicts are checked before natural-language operands are extracted.

The new `operands.js` module extracts explicit finite vowels, signed numbers, points, path steps and cycle inputs from controlled natural-language requests. It preserves vowel length, supports Devanagari digits and selected number words, and declines quoted commands, examples, uncertain alternatives and missing operands. Extracted commands are bound to the selected topic and validated again by the SDK before an operator can run. This adds no new mathematical operator or numeric domain. `inputMode` records `natural`, `typed`, `memory` or `topic`; the existing SDK fields and method conventions remain available.

## RNKE-inspired application gate

The SDK preserves `createSession({language})`, `ask(question, language?)`, `clear()`, legacy result fields and statuses. It adds `gate` with separate intent, source, operand and verification checks. `ADMIT` is scoped to a source explanation, lookup or execution; `INCOMPLETE` represents missing evidence/operands, `INVALID` malformed or inconsistent inputs/evidence, and `REJECT` unsupported scope or failed independent verification. Missing operands never trigger an implicit calculation.

The source cards and capability contracts are SHA-256-bound to the model. Join and lookup bind the Sanskrit witness too. Forward and reverse sandhi additionally check an independent finite grammar relation, preserving all possible antecedents. Hashes attest consistency against the declared package, not truth of source prose or authenticity of a modified package. Cached digests assume the private packaged evidence remains immutable; the internal factory is not a public mutable-evidence API. The gate adapts the [pinned RNKE proof-obligation protocol](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/theorum/morphic_recognition/RNKE_PROOF_PROTOCOL.md); it is not formal theorem certification or hardware validation.

[Full development report, both blind runs, all regressions and reproduction steps](DEVELOPMENT_REPORT_2026-12-08.md).

## Evaluation

Candidate 1 (`0.2.1-dev`) was frozen before its independent 122-question first run. SDK supported routing improved from 48/66 to 57/66 and unsupported declines from 27/44 to 33/44, but ambiguity declines fell from 6/12 to 2/12. Its complete report and failures remain immutable in `evaluations/2026-12-08`. Those 122 prompts became development data for candidate 2; both earlier independent sets are now development data for candidate 3. A fresh independently sealed 134-question set measured candidate 2 against all 571 earlier prompts for overlap. SDK supported routing rose from 52/66 to 57/66; unsupported declines stayed at 30/44 and ambiguity declines stayed at 9/24. Devanagari supported routing improved from 11/22 to 18/22, but its unsupported declines fell from 13/14 to 10/14 and ambiguity declines from 5/8 to 1/8. Its aggregate correctness stayed at 29/44. Those first-run results and all failures remain unchanged. Candidate 3 adds clause-level requested-goal selection, conservative natural-language operand extraction and an independently sealed actual-execution benchmark; its fresh results are recorded separately in round 3.

The exact 0.2.0 release artifacts and their byte hashes are preserved under `baselines/recognition-framework-ai/0.2.0` at the repository root. The published pilot informed this development; its results below are regression evidence. All three older sets are synthetic project-authored examples.

| Published regression | Frozen 0.2.0 correct | Candidate correct | Frozen outside declined | Candidate outside declined |
| --- | ---: | ---: | ---: | ---: |
| Earlier fixed examples | 33/33 | 33/33 | 12/12 | 12/12 |
| Earlier conversational examples | 22/22 | 22/22 | 8/8 | 8/8 |
| Published pilot questions | 38/44 | 44/44 | 20/22 | 22/22 |

Each new bilingual evaluation was independently authored without viewing candidate code or earlier questions, sealed before scoring, and first run only after inference artifacts were frozen. Round 2 has zero exact overlaps but includes one close sandhi paraphrase (character-trigram similarity 0.6308). SDK scoring measures topic/status acceptance, including missing-input prompts, rather than full answer correctness. The complete results, source hashes, dataset hash, overlap audit and limitations are recorded in `apps/recognition_framework_ai/evaluations/`. Training and builds never load that set. Once opened, it is no longer unseen for future development. Report its first-run failures without retuning this candidate on them. Independent authorship here means a separate blind evaluation author in the same development session, not an external customer study.

Round 3 predeclares a fresh 168-question language evaluation and a separate 42-case natural-language execution evaluation. The latter checks exact independently authored values for 21 supported computations and the exact response contract for 21 invalid or unsupported controls. Both compare the original 0.2.0 release, the archived candidate 2, and candidate 3. The [predeclared plan](evaluations/2026-12-08-round3/evaluation-plan.json) records dataset hashes, subgroup criteria, scoring and the rule against changing the frozen candidate after exposure. A computation on a supported language question can satisfy topic/status scoring, but its value is unscored there; only the execution benchmark evaluates the declared calculation values.


### Candidate 3 first-run results

| Measure | Frozen 0.2.0 | Frozen candidate 2 | Candidate 3 |
| --- | ---: | ---: | ---: |
| Language supported topic/status | 52/66 | 57/66 | 59/66 |
| Unsupported questions declined | 40/66 | 37/66 | 42/66 |
| Ambiguity declined | 13/36 | 20/36 | 25/36 |
| Language overall | 105/168 | 114/168 | 126/168 |
| Exact natural-language calculations | 0/21 | 0/21 | 18/21 |
| Exact invalid/unsupported execution responses | 6/21 | 8/21 | 15/21 |
| Execution overall | 6/42 | 8/42 | 33/42 |

The candidate emits no incorrect computed value, no computation on a negative control and no runtime error in these runs. All 21 execution controls remain noncomputing; six fail their exact expected topic/status. Two of those six demand `invalid_input` for missing operands, while the established SDK returns `needs_input`; scores and labels remain unchanged.

Subgroup tradeoffs remain material. Devanagari supported recognition rises 12/22 → 19/22 → 21/22, but its unsupported declines are 20/22 → 14/22 → 15/22. English supported recognition falls 20/22 → 18/22 → 17/22. Forward sandhi is 2/6 → 4/6 → 5/6; reverse is 5/6 → 5/6 → 4/6. The candidate misses the predeclared language aggregate, some subgroup and exact-negative-response targets, so it remains a development candidate.

The language audit has zero exact overlap against 913 historical/current development entries (maximum trigram Jaccard 0.3661); execution has zero exact overlap against 1,081 entries (maximum 0.5385). No frozen inference code or evaluator changed after exposure. The execution invocation initially stopped before scoring because author metadata used `rationale` and the evaluator expected `reason`. A documented metadata-only adapter added the alias while preserving every original field and oracle, then the first actual scoring pass ran once. Original data, the failed attempt, linked hashes and every failure remain available.

[Full candidate 3 report, protocol deviation and failures](DEVELOPMENT_REPORT_2026-12-08_ROUND3.md) · [First-run language report](evaluations/2026-12-08-round3/first-run.json) · [First scored execution report](evaluations/2026-12-08-round3/execution-first-run.json).

A source suggestion can still be irrelevant. For a customer pilot, measure completion of actual tasks and track wrongly suggested topics alongside unnecessary refusals. Customer accuracy and hardware speedup are not established by these finite software tests. [Pilot questions](https://github.com/Parveen117/quantum-classical-provisional/blob/cc8d954f736bf9dc6dfa37a22eb1b74f8f9bab62/apps/recognition_framework_ai/pilot_check.json) · [Candidate pilot decisions](pilot-evaluation.json) · [Earlier fixed](evaluation.json) · [Earlier conversational](conversation-evaluation.json)

The Sanskrit edition has 3,983 searchable records. The executable sandhi domain is two rules across 16 vowel pairs. The finite curvature predictor accepts 196 nonzero integer pairs. The closed-loop operator verifies the finite potential-difference identity on directed cycles. Scope and sources accompany the results. [Edition and attribution](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/research/panini_grammar/SOURCES.md) · [Project notice](https://github.com/Parveen117/quantum-classical-provisional/blob/128ef3b63cd52069ae7c32670a177f0276d424e1/PATENT_NOTICE.md)
