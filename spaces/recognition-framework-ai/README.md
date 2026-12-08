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

# Recognition Framework AI 0.2.1-dev.3 development candidate

This candidate adds Pāṇinian-inspired relational intent rules and an RNKE-inspired application evidence gate. It keeps the 0.2.0 classifier weights, thresholds, training questions, finite operators and public SDK signatures. The exact 4 December release is preserved in [the frozen baseline](../../baselines/recognition-framework-ai/0.2.0/manifest.json).

Candidate 3 adds clause-level requested-goal selection and controlled natural-language operands. Once scope and direction are established, explicit values can execute the existing seven finite operators directly. Every extracted command must match the selected topic, pass the numeric/domain checks and satisfy the evidence gate. The previous candidate is also preserved as an [exact inference archive](../../baselines/recognition-framework-ai/0.2.1-dev.2/manifest.json).

Forward sandhi requests ask for a surface from two vowels; reverse requests ask for the set of possible antecedent pairs. Source/target roles, local negation and script-aware phrase boundaries are checked separately from the statistical topic proposal. Missing direction, contradictory requests and simultaneous forward/reverse requests produce an explicit clarification with an `INCOMPLETE` gate. Source explanations are scoped before admission; hardware certification, unknown personal facts and new proofs require evidence this package does not provide. These are bounded authored intent rules, not a complete Pāṇinian parser. English, Roman Hindi and Devanagari input are supported within the declared capabilities.

Run a local research tutor for Pāṇini, morphic mathematics and quantum circuits. Learners can ask in English or Hinglish, examine a source and try a related calculation. The browser demo and embeddable JavaScript use the same model and operators. Each integrator controls their own session data.

| Try | Result |
| --- | --- |
| `i + ū`, then `iska ulta?`, then `which rule?` | Derive yū, recover its two possible pairs, and open the original sūtra. |
| `response curvature for two coefficients`, then `-3,5` | Supply the missing inputs on a second turn and obtain the exact finite response −5/108. |
| `loop 4,-1,2 \| 3,0,5` | Apply vertex-potential offsets to the three directed edges. The adjusted readings are 1, 4, 0 and the total stays 5. |
| `path 1,2 vs 3` | Both routes reach 3. The integer cocycle stores memories of 2 and 0. |
| `Bell minus banao` | Synthesize and simulate a two-qubit Bell circuit. Its XX correlation is −1 and ZZ is +1. |
| `EMK point (2,1)` | Compare the mirror and quarter-turn in both orders. |
| `sutra 6.1.77` | Read the Sanskrit record with its source line. |

Natural-language requests can supply the same operands. For example, `Please combine the Sanskrit vowels i and ū in that order.` returns `yū`; `Calculate the finite cubic curvature when u is minus two and v equals five.` returns the exact fraction `-5/162`. Devanagari digits, vowel length and a bounded set of Hindi number words are preserved. A sentence that only explains notation, quotes a command or leaves alternatives unresolved does not provide an execution request.

## Embed in a lab or learning app

Download [recognition.mjs](recognition.mjs). The single ES module works in a modern browser or Node.js with no runtime dependencies. The standalone [index.html](index.html) can also be downloaded and opened offline.

```js
import { version, createSession } from "./recognition.mjs";
const lab = createSession({ language: "en" });
const result = lab.ask("loop 4,-1,2 | 3,0,5");
console.log(version, result.status, result.value.adjusted); // 0.2.1-dev.3 computed [1, 4, 0]
lab.clear();
```

Create one session per user conversation. `ask(question, language?)` accepts up to 360 characters. Languages are `hi` (Hinglish) and `en`. A result includes `status`, `topic`, `text`, `detail`, `source`, `computed` and `value`. Source explanations, suggested topics and missing-input prompts can contain prose. Read the status before consuming a structured value.

Candidate 3 also reports `inputMode` (`natural`, `typed`, `memory` or `topic`) for admitted topics. Existing signatures, methods, statuses and structured calculation values retain their meanings. Natural-language support is a controlled operand grammar, not unrestricted extraction from arbitrary prose.

| Status | Meaning |
| --- | --- |
| `computed` | A supported operator executed with explicit operands. The structured result is in `value`. |
| `lookup` / `not_found` | The pinned text search returned records or reported an empty result. |
| `source` | A research topic matched, with an explanation and a source link. |
| `needs_input` | The suggested operator needs operands. The user may supply them on the next turn. |
| `invalid_input` | The request or operands failed validation. |
| `unsupported` | The assistant declined the question. |

History for follow-ups lives in the session only. `clear()` resets that state. Explicit inputs take precedence over pending questions. Numeric inputs use bounded integers. The loop accepts 2–24 edges and equally many vertex potentials from −99 to 99. The last edge returns to the first vertex. The returned total stays fixed when an edge gains the difference of its endpoint potentials. The guarantee applies to this specific transformation.

### Evidence gate

Every result adds `gate` with `decision`, `action`, `scope`, `checks` and `reason`. Existing fields and statuses retain their meanings. `ADMIT` applies only to the stated action (`source`, `lookup` or `execute`); a source explanation does not execute a calculation or prove a manuscript claim. Missing operands/evidence give `INCOMPLETE`; an unsupported scope or failed independent calculation gives `REJECT`; malformed inputs or mismatched evidence give `INVALID`. A computed result requires all execution checks to pass.

Source cards, capability contracts and the Sanskrit witness are bound to the packaged model by SHA-256. These checks establish byte consistency against the declared package, not authenticity of an arbitrary modified package, philological correctness, formal theorem verification or physical hardware evidence. Source pins remain immutable commit URLs. Digest caching assumes the evidence objects remain private and immutable, as they are in the packaged SDK; the internal factory is not a public mutable-evidence API. Reverse sandhi verifies every candidate using both the forward circuit checks and the independent two-rule relation.

```js
const lab = createSession({ language: "en" });
console.log(lab.ask("स्वरों को जोड़ने पर कौन सी ध्वनि बनेगी?").topic); // join
console.log(lab.ask("ई + ऊ").gate.decision); // ADMIT
console.log(lab.ask("इसका उल्टा?").value.pairs); // [["i", "ū"], ["ī", "ū"]]
```

## Training and pilot evidence

Candidate 1 (`0.2.1-dev`) was frozen before its independent 122-question first run. SDK supported routing improved from 48/66 to 57/66 and unsupported declines from 27/44 to 33/44, but ambiguity declines fell from 6/12 to 2/12. Its complete report and failures remain immutable in `evaluations/2026-12-08`. Those 122 prompts became development data for candidate 2; both earlier independent sets are now development data for candidate 3. A fresh independently sealed 134-question set measured candidate 2 against all 571 earlier prompts for overlap. SDK supported routing rose from 52/66 to 57/66; unsupported declines stayed at 30/44 and ambiguity declines stayed at 9/24. Devanagari supported routing improved from 11/22 to 18/22, but its unsupported declines fell from 13/14 to 10/14 and ambiguity declines from 5/8 to 1/8. Its aggregate correctness stayed at 29/44. Those first-run results and all failures remain unchanged. Candidate 3 adds clause-level requested-goal selection, conservative natural-language operand extraction and an independently sealed actual-execution benchmark; its fresh results are recorded separately in round 3.

The router was trained on 264 supported and 44 outside examples. The statistical fit is unchanged. The published pilot informed this candidate's failure analysis and is now a development regression, not unseen evidence.

| Published regression | Frozen 0.2.0 supported | Candidate supported | Frozen outside declined | Candidate outside declined |
| --- | ---: | ---: | ---: | ---: |
| Fixed | 33/33 | 33/33 | 12/12 | 12/12 |
| Conversation | 22/22 | 22/22 | 8/8 | 8/8 |
| Pilot | 38/44 | 44/44 | 20/22 | 22/22 |

The first two independently authored evaluation sets were sealed before their respective candidate scoring. Questions, frozen candidate hashes and complete first-run results are recorded separately under `apps/recognition_framework_ai/evaluations/`. There were zero exact overlaps in round 2, but one close sandhi paraphrase had character-trigram similarity 0.6308; it remains included. SDK scoring measures topic/status acceptance, including missing-input prompts, rather than full answer correctness. Neither training nor the build reads that evaluation. These are synthetic project evaluations; customer testing remains separate. [Frozen pilot questions](https://github.com/Parveen117/quantum-classical-provisional/blob/cc8d954f736bf9dc6dfa37a22eb1b74f8f9bab62/apps/recognition_framework_ai/pilot_check.json) · [Candidate pilot decisions](pilot-evaluation.json) · [Portable model](model.json)

Round 3 uses a newly sealed 168-question language evaluation and a separate 42-case actual-execution evaluation, balanced across English, Roman Hindi and Devanagari. The latter scores exact finite outputs and invalid/unsupported response contracts. Both compare this candidate with the frozen release and archived candidate 2. All 705 earlier prompts are development/overlap data for this round. The [predeclared evaluation plan](../../apps/recognition_framework_ai/evaluations/2026-12-08-round3/evaluation-plan.json) distinguishes topic/status acceptance from correct executed values and records subgroup targets before either set is opened.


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

[Full candidate 3 report, protocol deviation and failures](../../apps/recognition_framework_ai/DEVELOPMENT_REPORT_2026-12-08_ROUND3.md) · [First-run language report](../../apps/recognition_framework_ai/evaluations/2026-12-08-round3/first-run.json) · [First scored execution report](../../apps/recognition_framework_ai/evaluations/2026-12-08-round3/execution-first-run.json).

The question classifier uses word and character-trigram features and ridge regression. The circuit layer uses the native calculator's existing four-qubit sandhi and curvature checkpoints. The 7-qubit join and exact algebraic checks retain their original limits. The quantum results are ideal CPU simulations.

[Full development report, both blind runs, all regressions and reproduction steps](../../apps/recognition_framework_ai/DEVELOPMENT_REPORT_2026-12-08.md).

## Reproduce

From a calculator checkout, run the following commands. The benchmark measures warm, single-session operations on the local CPU. It reports individual p50 and p95 timings and the SDK size.

```bash
python -m pip install .
OPENBLAS_NUM_THREADS=1 PYTHONPATH=. python apps/recognition_framework_ai/build.py --check
node tests/framework_ai_browser.cjs
python -m pytest -q tests/test_recognition_framework_ai.py tests/test_recognition_ai_candidate.py tests/test_recognition_ai_evaluation.py
node apps/recognition_framework_ai/benchmark.mjs
PYTHONPATH=. python apps/recognition_framework_ai/export_model.py recognition-framework-model.zip
```

## Research sources


The Sanskrit root text comes from the pinned electronic witness of Nīleśh Bodas / ashtadhyayi.com. Its 3,983 records are searchable. The two implemented grammatical rule applications have a narrower domain. [Edition and attribution](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/research/panini_grammar/SOURCES.md)

The model records the calculator, Recognition Kernel and Publications revisions. Each answer links to its own source. [Native calculator](https://github.com/Parveen117/quantum-classical-provisional/tree/128ef3b63cd52069ae7c32670a177f0276d424e1) · [Morphic path memory](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/theorum/morphic_recognition/03_cocycle_lifted_path_recognition.md) · [EMK geometry](https://github.com/Parveen117/Publications/blob/60abe9d7085be83759f733afa32981115aebd1cf/papers/emk-recognition-geometry/README.md) · [Repository notice](https://github.com/Parveen117/quantum-classical-provisional/blob/128ef3b63cd52069ae7c32670a177f0276d424e1/PATENT_NOTICE.md)
