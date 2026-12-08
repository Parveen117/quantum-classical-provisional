# Recognition Framework AI 0.2.1-dev.2: development and verification

Date: 8 December 2026. This is a development candidate for review, not a stable release or a deployment.

The candidate improves supported SDK topic recognition on the second blind authored evaluation from **52/66 to 57/66**. Unsupported declines remain **30/44**, and ambiguity declines remain **9/24**. Devanagari supported recognition improves substantially, but its unsupported and ambiguous false accepts increase. The final candidate therefore does not establish robust ambiguity handling or general evidence-scope recognition. All first-run failures remain available.

## 1. Baseline and original failure analysis

The 0.2.0 release was merged in [PR 21](https://github.com/Parveen117/quantum-classical-provisional/pull/21), commit [`403380b`](https://github.com/Parveen117/quantum-classical-provisional/commit/403380b93de0cc6cc4e0a5d1e9534e6b4d71e34f), on 4 December 2026 at 02:39:44 UTC / 08:09:44 IST. The supplied pilot contains 44 supported and 22 unsupported questions: 38 supported routes are correct, three supported questions are declined, three receive a wrong topic, and 20 unsupported questions are declined.

The six supported failures are two forward-sandhi questions routed to reverse, one Devanagari join abstention, one Devanagari Bell abstention, one Roman Hindi cycle-potential abstention, and one Roman Hindi calculus question routed to algebra. The two unsupported false accepts are road curvature inferred from a photograph and a Bell stock-ticker question. [Frozen pilot](../../baselines/recognition-framework-ai/0.2.0/spaces/recognition-framework-ai/pilot-evaluation.json)

The original classifier combines word and character-trigram features without explicit requested source/target roles. Consequently, words such as “pair” can outweigh the operation requested in “make a single surface sound from a pair”.

The Devanagari cases also expose a separate acceptance gate:

| Original question | Score | Margin | Known-word fraction | Required fraction |
| --- | ---: | ---: | ---: | ---: |
| स्वर मिलाने पर नतीजा कैसे पढ़ेंगे? | 0.369711 | 0.111587 | 1/4 = 0.25 | 0.34 |
| बेल अवस्था में दोनों मापों का संबंध बताइए। | 0.626649 | 0.601194 | 2/6 = 0.333333 | 0.34 |

Both statistical scores and margins exceed their original thresholds. The known-word fraction rejects them. The old Unicode token range also includes danda punctuation, producing the token `बताइए।`. Limited coverage of inflected Hindi words remains a broader problem than punctuation alone. These diagnostics reproduce directly from the archived router and model.

Fourteen exact baseline artifacts are preserved with byte lengths, SHA-256 digests and Git blob hashes in [the baseline manifest](../../baselines/recognition-framework-ai/0.2.0/manifest.json). Every original numerical router field, learned weight, threshold, training prompt, source pin and checkpoint remains unchanged in this candidate. Every build verifies the archive and the complete original statistical fit.

## 2. Implemented intent changes

The new shared [intent policy](intent_policy.json) and equivalent [Python](router.py) / [JavaScript](routing.js) implementations add a bounded Pāṇinian-inspired analysis of requested operation, supplied object and desired result. This is an authored policy, not a complete Pāṇinian parser or a newly trained generative model.

The policy distinguishes supplied original vowels from a request to recover original vowels. “Combine the original vowels” requests a surface; “Which vowels combine to yield this sound?” requests antecedents even though it contains the verb “combine”. Positive and negated operation occurrences are tracked separately. Missing direction, contradictory directions and competing requests can return an explicit clarification, `status: unsupported`, and `gate.decision: INCOMPLETE` while preserving the existing status vocabulary.

The intent tokenizer uses NFC, preserves Devanagari combining marks, excludes danda from tokens and handles clause-local negation. Additional bilingual relations cover reflection/rotation, cut/complement, finite curvature, clock/rate and composition/audit. Learned scores and margins still refer to `candidateTopic`; they are not calibrated confidence values for a rule-selected topic. Additive diagnostics identify the method, rule and reason.

Candidate 2 also scopes requested claims before source admission. It distinguishes requests for new proofs/certificates from questions about an existing proof's audit status, and rejects recognized requests for external measurements, hardware performance, personal unknown facts and unsupported symbolic solvers. These authored scope rules remain incomplete, as the held-out failures demonstrate.

## 3. RNKE-inspired runtime evidence obligations

The application adapts the [pinned RNKE proof-obligation protocol](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/theorum/morphic_recognition/RNKE_PROOF_PROTOCOL.md). The protocol separates mandatory obligations, negative controls and claim boundaries; it does not replace mathematical proof.

The [capability contracts](capabilities.json) declare each topic's source, action, operand bounds and independent verification requirements. Results add a `gate` object with intent, source, operand and verification coordinates. A topic match alone cannot authorize computation.

| Decision | Application meaning |
| --- | --- |
| `ADMIT` | All checks for the explicitly named action close. A source explanation, lookup and finite execution are different actions. |
| `INCOMPLETE` | An intent choice, operand or required evidence is missing. |
| `INVALID` | Inputs or the declared evidence contract are malformed/inconsistent. |
| `REJECT` | Requested scope is unsupported or an independent execution check fails. |

Source cards, topic contracts and the Sanskrit witness are SHA-256-bound to the package. Forward sandhi checks an independent finite grammatical relation in addition to the circuit outputs. Reverse sandhi checks the complete candidate set and each candidate's forward verification; the old runtime did not inspect `forward.agrees` in that path. Corrupt or unavailable evidence returns a typed failure with no computed value.

These checks establish package consistency and the stated finite operator result. They do not establish authenticity of an arbitrarily modified package, universal mathematical truth, philological completeness or physical quantum-hardware evidence. Cached digests assume the evidence remains private and immutable, as it does in the public packaged SDK; the internal factory is not a supported mutable-evidence API.

## 4. Supported execution and SDK compatibility

The public `version`, `createSession({language})`, `ask(question, language?)`, `clear()` and legacy result fields/statuses remain available. `evidence` remains a string; `gate` and routing diagnostics are additive. Follow-up memory, explicit-input precedence, language selection and original bounds are tested. Devanagari follow-ups such as `इसका उल्टा?` and `कौन सा सूत्र?` work with a prior verified result.

Natural-language routing passes the original question to both language implementations. Typed commands separately normalize punctuation and Devanagari digits. This removes a previous Python/SDK routing discrepancy while retaining typed parsing and bounded calculations.

| Capability | Declared execution boundary |
| --- | --- |
| Sandhi | `i, ī, u, ū`; 16 ordered pairs; rules 6.1.101 and 6.1.77 |
| Reverse sandhi | Six output surfaces; complete preimage within those 16 pairs |
| Sanskrit lookup | 3,983 pinned records; lookup does not execute the entire grammar |
| Bell | Ideal two-qubit plus/minus states and declared correlation checks |
| Curvature | Nonzero integer `u,v` in −7…7: 196 pairs, exact `uv/324` |
| Path | Up to 24 bounded integer steps per path; at most two paths |
| EMK | Two integer plane coordinates in −100…100 |
| Cycle potentials | 2–24 edges and equally many bounded vertex potentials |
| Recognition, algebra, calculus | Source-bound explanations/audit status, not arbitrary solvers |

All quantum circuits run on a classical CPU. Neither hardware advantage nor hardware reliability is claimed.

## 5. Exposed regressions

The original pilot informed the changes, so it is development evidence. It cannot establish unseen generalization. The following older-set counts use the router metric.

| Old regression set | Baseline supported | Candidate supported | Baseline unsupported declined | Candidate unsupported declined |
| --- | ---: | ---: | ---: | ---: |
| Fixed | 33/33 | 33/33 | 12/12 | 12/12 |
| Conversational | 22/22 | 22/22 | 8/8 | 8/8 |
| Published pilot | 38/44 | 44/44 | 20/22 | 22/22 |

The first independent 122-question set became exposed development data only after candidate 1's results were frozen. Candidate 2 passes all 122 as an explicitly named router regression: 66 supported, 44 unsupported and 12 ambiguity cases. Python/JavaScript parity also covers those prompts. Inference and builds do not read that dataset; the regression test reads its unchanged expected labels.

## 6. First blind evaluation was preserved, including its regression

Candidate 1, `0.2.1-dev`, was frozen as local commit `41c26f10ba2ecd37a67525717dcb78c2b00ee89e`, published with identical tree at remote commit [`0b3b120`](https://github.com/Parveen117/quantum-classical-provisional/commit/0b3b1203df91c5919e6a2204427ed3e3aa691b9b). Its independently authored 122-question set was scored once after that freeze.

| First-set SDK metric | Frozen 0.2.0 | Candidate 1 |
| --- | ---: | ---: |
| Supported topic/status acceptance | 48/66 | 57/66 |
| Unsupported declined | 27/44 | 33/44 |
| Ambiguity declined | 6/12 | 2/12 |
| Overall | 81/122 | 92/122 |

The ambiguity regression motivated a distinct second candidate. The first report was not replaced, relabelled or presented as unseen evidence for candidate 2. [First report](evaluations/2026-12-08/first-run.json) · [Complete first-run failure review](evaluations/2026-12-08/first-run-review.md)

## 7. Second blind evaluation protocol

A fresh author with no inherited development context produced the second set without reading candidate code, prior prompts or first-run failures. It contains 66 supported cases (six per topic), 44 unsupported cases and 24 ambiguity cases: 45 English, 45 Roman Hindi and 44 Devanagari prompts. This is independent authorship within the same development session, not an external customer study.

The dataset was sealed before root exposure. Candidate 2 was frozen at 12:45:44 UTC / 18:15:44 IST; its sole first-run report was produced at 12:46:43 UTC / 18:16:43 IST. The evaluator verified 32 frozen artifacts before and after inference. Only question text and requested response language reached inference; expected labels, categories and reasons remained evaluator metadata. Every SDK question used a fresh session.

| Artifact | SHA-256 / commit |
| --- | --- |
| Sealed second dataset | `791cde4a794c87bb7f78b1c390180aba1376379fc44e794c07f9e1a6a793fe89` |
| Candidate freeze manifest | `df4f7b774502b18339fe645202e3f147dd8579b5c5894ef74bec3b496bc76fe3` |
| Candidate model | `5645ed444b4b31cc42c6dcc96c4c1e325072dffc606cdd61e0275617b9bc9389` |
| Candidate SDK | `d9af3fc11086e5a4345c5a2f1f82e6e574ff6d30b68beba0702390967f64aa23` |
| Local candidate commit | `280e6715fdb00fc1156fadfa3f288e41eb577244` |
| Identical-tree remote commit | [`f15fb3f`](https://github.com/Parveen117/quantum-classical-provisional/commit/f15fb3f9a62ce3aba19312fa81ce1680274c0186) |

The overlap audit compares all 134 questions against 449 original training/evaluation prompts plus 122 already-consumed first-round prompts. There are zero exact normalized overlaps and zero within-set duplicates. However, one close forward-sandhi paraphrase has character-trigram Jaccard similarity **0.63076923** (`r2-079` versus prior `holdout-081`); three questions reach 0.4 and one reaches 0.5. These remain included under the predeclared no-exclusion policy. Blind authorship and zero exact overlap do not prove semantic novelty or establish population representativeness.

[Evaluation plan](evaluations/2026-12-08-round2/evaluation-plan.json) · [Author manifest](evaluations/2026-12-08-round2/author-manifest.json) · [Freeze](evaluations/2026-12-08-round2/candidate-freeze.json) · [Unchanged dataset](evaluations/2026-12-08-round2/holdout.json)

## 8. Second-set results and their limits

“SDK acceptance” below means the expected topic plus an allowed status, including `needs_input` or `source`. It does **not** mean the entire question was answered correctly or the requested calculation completed. The candidate's 57 supported successes comprise **40 `needs_input` and 17 `source`** results; the baseline has 37 and 15, respectively. The report's field named `endToEnd` is this SDK topic/status metric. Independent operator tests supply the separate execution evidence.

| Second-set measure | Baseline 0.2.0 | Candidate 0.2.1-dev.2 |
| --- | ---: | ---: |
| Supported router correctness | 53/66 (80.3%) | 58/66 (87.9%) |
| Supported SDK topic/status acceptance | 52/66 (78.8%) | 57/66 (86.4%) |
| Unsupported SDK declines | 30/44 (68.2%) | 30/44 (68.2%) |
| Ambiguity SDK declines | 9/24 (37.5%) | 9/24 (37.5%) |
| Overall SDK correctness | 91/134 (67.9%) | 96/134 (71.6%) |
| Unexpected computations | 0 | 0 |

The overall change comprises 20 improved cases and 15 regressions. The supported SDK Wilson 95% interval is approximately 76.1–92.7% for the candidate and 67.5–86.9% for the baseline. These are descriptive intervals for this authored sample, not a population guarantee or a claim of statistical significance.

| Language | Supported baseline → candidate | Unsupported declines | Ambiguity declines | Overall SDK |
| --- | ---: | ---: | ---: | ---: |
| English | 21/22 → 20/22 | 10/15 → 11/15 | 3/8 → 5/8 | 34/45 → 36/45 |
| Roman Hindi | 20/22 → 19/22 | 7/15 → 9/15 | 1/8 → 3/8 | 28/45 → 31/45 |
| Devanagari | 11/22 → 18/22 | 13/14 → 10/14 | 5/8 → 1/8 | 29/44 → 29/44 |

Devanagari supported recognition improves while unsupported and ambiguous requests are less often declined: its aggregate result is unchanged. Forward and reverse supported SDK recognition each improve from 4/6 to 5/6. Missing-evidence declines worsen from 9/12 to 7/12; outside-scope declines improve from 8/17 to 9/17; vocabulary-decoy declines improve from 13/15 to 14/15. Router ambiguity declines also regress slightly, from 10/24 to 9/24, even though the SDK totals tie.

All five predeclared development criteria pass: supported SDK recognition increases, unsupported and ambiguous SDK declines do not decrease in aggregate, unintended computations remain zero, and baseline/compatibility/operator checks pass. Those deliberately modest development criteria are insufficient for stable-release promotion. Significant language-specific and evidence-scope regressions remain.

[Complete second report, including per-case decisions and confidence intervals](evaluations/2026-12-08-round2/first-run.json) · [All failures and comparison](evaluations/2026-12-08-round2/first-run-review.md)

## 9. Remaining failure classes

The candidate has **38 SDK failures**: nine supported failures, 14 unsupported false accepts and 15 ambiguous false accepts. No cases were removed to obtain the reported figures.

The main unresolved classes are long-distance or implicit contradictions, ambiguity across different topic families, role uncertainty about whether a supplied vowel is an input or a result, unseen Hindi inflections, and claim-scope requests phrased outside the authored vocabulary. Examples include Devanagari requests for telescope measurements or a medical certificate being routed to a source topic, and an accreditation request being routed to algebra. These are erroneous topic/source admissions, not verified real-world claims or executed calculations.

Natural-language operands also do not uniformly enter the typed operand validator. Requests for fractional, zero or out-of-range curvature inputs can receive `needs_input`; typed commands for those inputs are rejected. A natural-language Sanskrit lookup beginning with a command-like prefix can return `invalid_input` even when the router identifies the right topic. One original-sutra request is incorrectly routed to reverse sandhi because a target phrase is interpreted outside its proper grammatical role.

The next development should address clause-level roles across all topics, distinguish a requested certificate from an audit-status explanation, and normalize natural-language operands into the existing validators. It should measure both false declines and false accepts per language, with a new sealed evaluation. Candidate 2 has not been retuned on the second set.

## 10. Verification and reproduction

Before the second freeze, Python 3.12 verification passed **11 tests** in 14.62 seconds. This includes deterministic regeneration; all 14 frozen baseline artifacts; unchanged statistical fields; 174 Python/JavaScript route comparisons; isolated exported Python inference; legacy SDK outputs, state and bounds; 45 fault/execution controls plus eight SHA checks; and the original browser operator checks. The original browser suite covers all 16 sandhi pairs, 196 curvature inputs and 207 cycle checks. The only pytest warning concerns the installed AnyIO plugin's deprecated pytest alias.

The candidate code also passed the dedicated [Recognition AI verification workflow](https://github.com/Parveen117/quantum-classical-provisional/actions/runs/48063270199) on GitHub using Python 3.12 and Node 22. Local Node was 24.22.3. Workflow completion for a later results-only head is recorded in the PR rather than changing frozen execution artifacts.

Run these commands from the repository root with Python 3.12 and Node 22 installed. Node-dependent pytest checks skip if Node is absent; a Python-only green result does not reproduce the complete verification.

```bash
python3.12 -m pip install 'numpy>=1.26,<3' 'pytest>=8'
python3.12 -m pytest -q tests/test_recognition_framework_ai.py tests/test_recognition_ai_candidate.py

# Reproduce the sealed comparison into a NEW output path; the stored first-run
# file is intentionally write-once. This replays an exposed set, not a new trial.
python3.12 apps/recognition_framework_ai/evaluate_candidate.py \
  --dataset apps/recognition_framework_ai/evaluations/2026-12-08-round2/holdout.json \
  --freeze apps/recognition_framework_ai/evaluations/2026-12-08-round2/candidate-freeze.json \
  --prior-dataset apps/recognition_framework_ai/evaluations/2026-12-08/holdout.json \
  --output /tmp/recognition-round2-reproduction.json
```

The source freeze identifies local commits. The publication mapping below identifies remotely accessible commits with exactly identical Git trees; content hashes, not author metadata, establish correspondence. Publication used compare-and-set branch updates, without rewriting the release or the existing separate theory-corpus PR.

[Publication mapping](evaluations/publication.json) · [Standalone SDK](../../spaces/recognition-framework-ai/recognition.mjs) · [Offline browser app](../../spaces/recognition-framework-ai/index.html)
