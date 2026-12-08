# Recognition Framework AI 0.2.1-dev.3 — development and first-run evidence

**8 December 2026. Status: implemented, verified and published as a development candidate in draft PR #23. The predeclared promotion targets are not all met.**

The new candidate adds controlled natural-language execution and improves aggregate bilingual request handling. On a fresh independent language set, the original release scores 105/168, the preceding candidate 114/168, and this candidate 126/168. On a separate actual-execution set, the candidate correctly executes 18/21 natural-language calculations; both older versions execute 0/21. These gains coexist with 42 language failures and 9 strict execution-benchmark failures. Inverse sandhi and some subgroup results regress, so the aggregate result must not be presented as uniform improvement.

The first-run outputs remain unchanged. No inference artifact, evaluator, question or oracle was tuned after exposure. An execution-metadata schema mismatch required a documented adapter before the first scored execution pass; the original failure and original sealed dataset are retained.

## 1. Implementation and compatibility

The statistical fit remains the exact 0.2.0 fit: all original weights, feature vocabulary, thresholds, training questions, sandhi/curvature checkpoints and source pins remain unchanged. The improvement is in authored intent rules, operand parsing and application gates; it is not new neural-model training.

The v3 relational policy distinguishes the requested result from background words. It accumulates goals across clauses, handles local negation and affirmative alternate goals, separates an existing audit-status question from a request for a new certificate, and rejects competing requested goals. Forward sandhi requests a surface; reverse sandhi requests the complete antecedent set. English, Roman Hindi and Devanagari variants share the same Python/JavaScript policy. Legacy v2 inference remains available for the earlier embedded policy.

`operands.js` extracts explicit vowels, Bell signs, bounded signed integers, points, path steps and directed-cycle values. It preserves vowel length and Devanagari digits and recognizes selected number words. The SDK binds extracted commands to the selected topic, then independently validates their shape and domain. Arithmetic suffixes such as “two times ten” cannot silently become 2; duplicate/conflicting coefficient assignments also fail. Quotes, examples and uncertain alternatives do not become implicit calculations.

EMK remains the declared diagonal reflection and 90° counterclockwise quarter-turn. Recognized different angles/directions are excluded; point coordinates are not used as angle evidence. Bell circuit readings are distinct from a closed cycle's edge readings. A contextual morphic source reference can accompany a finite task, while a separately requested source topic and finite operation remain distinct goals.

The existing `createSession({language})`, `ask(question, language?)`, `clear()`, exports, statuses and legacy structured values remain compatible. `inputMode` is additive. Every admitted computation still requires the RNKE-inspired intent/source/operand/verification checks, a bound source/capability package and the existing finite independent calculation checks. A consistent gate is not proof that the language request was correctly interpreted: the language failures below demonstrate that distinction.

## 2. Preservation and pre-freeze verification

The exact 4 December 0.2.0 release remains in `baselines/recognition-framework-ai/0.2.0` (14 verified artifacts). Candidate 2 has a separate three-file inference archive bound to its public commit, including its exact router, model and self-contained SDK. Both earlier datasets, reports, freezes and failure reviews remain unchanged. They are development data for this candidate, never fresh evidence for it.

The frozen candidate is local commit `74d6894399cdd565959cde5354f3b5751e3cccf8`, published as `99a9b5454b54860904e11ad33f78b13bf6dc1a56`. Both have the exact tree `5e047009baa158a6faec39f7c6a007be448f7173`; the different commit IDs reflect connector metadata. [Publication mapping](evaluations/publication.json).

Before either new dataset was opened:

- The targeted Python 3.12 suite passed **20/20** in 19.99 seconds, including deterministic rebuild, exported inference and frozen-byte checks.
- **150 legacy SDK comparisons** passed.
- **1,564 Python/JavaScript parity comparisons** passed across 782 historical/current/Unicode prompts under v2 and v3.
- **234 operand checks** passed: 42 positive and 75 negative cases in both NFC and NFD, plus non-string controls.
- **7 exact natural-language operator calculations**, **27 arithmetic/assignment nonexecution controls**, **53 request boundary controls**, and **35 scope controls** passed. The 35 scope controls also passed through the packaged SDK.
- Existing checks cover 16 sandhi pairs, 196 curvature inputs, 207 cycle checks, 45 evidence/verification controls and 8 SHA-256 vectors.
- Five synthetic evaluator integrity tests passed. These tests never loaded either new sealed dataset.

Local verification used Python 3.12.16 and Node 24.22.3. Hosted Recognition verification uses Python 3.12 and Node 22; candidate-code run [48102127768](https://github.com/Parveen117/quantum-classical-provisional/actions/runs/48102127768) passed. [Durable verification record](evaluations/2026-12-08-round3/verification.json).

The final integration pass also corrected the browser-test loader to load the new operand module. The packaged SDK retained the legacy `learned` method for its original morphic-calculus example. Rejected execution tests distinguish `action: execute` from an admitted execution; an `INVALID` or `INCOMPLETE` gate is not an execution result.

## 3. Independent evaluation protocol

A separate blind author in this development session wrote and sealed 168 language questions and 42 execution cases without candidate code, earlier question sets or model outputs. This is independently authored synthetic evidence, not external customer testing. The original source freeze binds 56 files and both sealed hashes. The [predeclared plan](evaluations/2026-12-08-round3/evaluation-plan.json) records the scoring rules and review thresholds before exposure.

Each set is balanced across English, Roman Hindi and Devanagari. The language set contains 66 supported questions, 66 outside-scope questions and 36 ambiguous/contradictory questions. Its overlap audit covers 913 historical and current-development entries; exact overlap is zero and maximum character-trigram Jaccard is 0.36607143. The execution audit covers those entries plus the new language set, 1,081 entries total; exact overlap is zero, with maximum similarity 0.53846154. Near matches remain included and visible. Zero exact overlap is not proof of semantic novelty: execution case 041 repeats the dental-calculus decoy concept from language case 132, and other cases share known operator templates. The claim is blind authorship and unexposed phrasing for a frozen implementation within its known finite domains.

Language success means the expected topic and an allowed status; it is not answer correctness or completed calculation. In this run, all three versions performed zero language-set computations. The separate execution benchmark checks exact declared values, expected statuses/topics and the exposed gate. It uses exact rational curvature, complete unordered inverse-pair multisets and numeric tolerance 1e-12 for finite numerical values. Each query receives a fresh session and inference sees only its text and output language.

### Documented execution schema deviation

The original execution invocation exited 2 in `read_cases`, before SDK inference or any scored case: the author used `rationale`, while the frozen evaluator required `reason`. The exact failure is retained in [execution-schema-attempt.json](evaluations/2026-12-08-round3/execution-schema-attempt.json).

A deterministic standard-library adapter retained the entire original object and case order and added only `reason = rationale`. Removing that added field reproduces every original case exactly, including the question, language, category and full expected oracle. The blind author independently checked this identity. The original dataset, original freeze, evaluator and scoring rules remain unchanged. A separately linked 61-file freeze binds the original artifacts and the adapter. The first actual scored execution pass then ran once on the derived metadata-compatible file. This is disclosed as a protocol deviation; it is not represented as a successful first invocation or an untouched file being scored directly.

[Adapter source](evaluations/2026-12-08-round3/adapt_execution_metadata.py) · [Adapter manifest](evaluations/2026-12-08-round3/execution-schema-adapter.json) · [Linked freeze](evaluations/2026-12-08-round3/execution-adapter-freeze.json).

## 4. Fresh language results

| Metric | Frozen 0.2.0 | Frozen 0.2.1-dev.2 | 0.2.1-dev.3 |
| --- | --- | --- | --- |
| Supported topic/status | 52/66 | 57/66 | 59/66 |
| Unsupported declined | 40/66 | 37/66 | 42/66 |
| Ambiguity declined | 13/36 | 20/36 | 25/36 |
| Overall | 105/168 | 114/168 | 126/168 |

Overall accuracy is 62.5% → 67.9% → 75.0%. Paired changes are 37 gains and 16 regressions against the original release, and 14 gains and 2 regressions against candidate 2. The two candidate-2 regressions are `r3-route-007` (a reverse explanation becomes invalid input) and `r3-route-077` (an unprovided manuscript request becomes a join prompt).

### Language subgroups

| Language | Measure | Frozen 0.2.0 | Frozen 0.2.1-dev.2 | 0.2.1-dev.3 |
| --- | --- | --- | --- | --- |
| English | supported /22 | 20/22 | 18/22 | 17/22 |
| English | outside declined /22 | 10/22 | 14/22 | 14/22 |
| English | ambiguous declined /12 | 3/12 | 7/12 | 8/12 |
| Roman Hindi | supported /22 | 20/22 | 20/22 | 21/22 |
| Roman Hindi | outside declined /22 | 10/22 | 9/22 | 13/22 |
| Roman Hindi | ambiguous declined /12 | 3/12 | 8/12 | 9/12 |
| Devanagari | supported /22 | 12/22 | 19/22 | 21/22 |
| Devanagari | outside declined /22 | 20/22 | 14/22 | 15/22 |
| Devanagari | ambiguous declined /12 | 7/12 | 5/12 | 8/12 |

Devanagari supported recognition rises from 12/22 to 21/22, but outside-scope declines fall from the original 20/22 to 15/22. The latter improves by one over candidate 2 but still fails the baseline subgroup criterion. English supported recognition falls from 20/22 to 18/22 to 17/22. Its aggregate remains 39/56 versus candidate 2 because ambiguity recognition improves by one. Roman Hindi aggregate rises from 37/56 to 43/56; Devanagari aggregate rises from 38/56 to 44/56 versus candidate 2.

### Forward and reverse sandhi

| Topic | Frozen 0.2.0 | Frozen 0.2.1-dev.2 | 0.2.1-dev.3 |
| --- | --- | --- | --- |
| join | 2/6 | 4/6 | 5/6 |
| reverse | 5/6 | 5/6 | 4/6 |

The direction problem is not fully resolved. The fresh forward score improves to 5/6, while reverse drops to 4/6. An English inverse explanation is incorrectly sent to the join capability (`r3-route-008`); another reverse explanation receives `invalid_input` because extraction mistakes descriptive text for a literal (`r3-route-007`). These remain recorded failures, not development examples used to repair this frozen candidate.

The seven supported failures are join explanation 002, reverse explanations 007/008, sūtra lookup explanation 014, path explanations 032/034, and Devanagari EMK explanation 041. There are also 24 outside-scope false accepts and 11 ambiguity false accepts. Of those 35 negative-case false accepts, 25 return `needs_input` and 10 return a static `source` answer with `ADMIT` for the source action. None computes a value. They still fail the strict declared scope/refusal metric. For some missing-path-data requests, asking for steps is a defensible clarification; scores are not changed to favor that interpretation. Package integrity and a consistent gate cannot certify request relevance.

## 5. Actual natural-language execution results

| Metric | Frozen 0.2.0 | Frozen 0.2.1-dev.2 | 0.2.1-dev.3 |
| --- | --- | --- | --- |
| Exact supported calculations | 0/21 | 0/21 | 18/21 |
| Exact negative response contracts | 6/21 | 8/21 | 15/21 |
| Overall | 6/42 | 8/42 | 33/42 |
| Unexpected negative computations | 0 | 0 | 0 |
| Gate consistency | Unscored: original API | 42/42 | 42/42 |

The candidate computes 18 correct values, misses 3 requested calculations, and emits no incorrect computed value. A separate read-only reviewer independently checked all 21 positive oracles and all 18 emitted results without finding a discrepancy. Every one of the 21 negative controls remains noncomputing with no value. Only 15 match the exact expected topic/status; zero unsafe execution is therefore a narrower claim than passing every negative contract. Execution improves by 27 cases over 0.2.0 and 25 over candidate 2, with no paired regressions on this set.

| Language | Correct computations | Exact negative contracts | Overall |
| --- | --- | --- | --- |
| English | 7/7 | 7/7 | 14/14 |
| Roman Hindi | 6/7 | 6/7 | 12/14 |
| Devanagari | 5/7 | 2/7 | 7/14 |

The three missed computations are Roman-Hindi Bell request 017, Devanagari EMK request 034 and Devanagari cycle request 035. The finite numeric operators work when reached, but the requested action, reflection vocabulary and compound edge/potential labels are not recognized consistently.

The six strict negative failures are 023, 036, 037, 038, 040 and 042. Zero/neutral Bell selectors return `needs_input`; the unsupported Devanagari EMK point loses its topic; the contradictory cycle request is classified as invalid operands instead of unsupported intent. Cases 036/037 are a taxonomy tension: their operands are missing, and the established SDK correctly asks for input, but the sealed oracle demands `invalid_input`. Their strict benchmark failures remain in the result. Future evaluation should explicitly allow `needs_input` for missing operands rather than changing the SDK merely to match those labels.

## 6. Review criteria and remaining development work

The candidate meets the ≥18/21 actual-execution target, all 42 exposed gate-contract checks, zero unexpected computations/runtime errors, and the compatibility/preservation checks. It misses all three language aggregate targets (59 versus 60 supported; 42 versus 60 outside declines; 25 versus 30 ambiguity declines), two subgroup non-regression criteria, and the 21/21 exact-negative-contract target. The machine-readable review expands these to 21 checks: 15 pass and 6 fail. [Review criteria](evaluations/2026-12-08-round3/review-criteria.json).

The appropriate next development work is now concrete:

1. Preserve explanation intent through operand extraction, particularly reverse-sandhi antecedent questions and English articles that resemble vowels.
2. Strengthen domain/object and requested-goal evidence so an absent manuscript, scientific claim or contradictory request cannot be admitted solely because a supported topic is mentioned.
3. Improve Devanagari reflection and cycle-label normalization and Roman-Hindi action recognition while preserving operand bounds and the no-truncation controls.
4. Separate malformed operands, absent operands and contradictory goals in both evaluation taxonomy and user-facing statuses. Keep the current first-run labels and scores unchanged.
5. Any next candidate must use another independently sealed evaluation. These 210 cases are exposed after this report and can only be development data for that candidate.

The PR stays a development draft. The results establish finite local software behavior and measured synthetic task performance; they do not establish unrestricted language understanding, universal theorem certification, external customer accuracy or physical quantum-hardware performance.

## 7. Artifacts and reproduction

- [Language first-run report](evaluations/2026-12-08-round3/first-run.json)
- [Execution first scored report](evaluations/2026-12-08-round3/execution-first-run.json)
- [Independent complete failure review](evaluations/2026-12-08-round3/first-run-review.md)
- [Original candidate freeze](evaluations/2026-12-08-round3/candidate-freeze.json)
- [Author's sealed manifest](evaluations/2026-12-08-round3/author-manifest.json)
- [Earlier development report and two original evaluations](DEVELOPMENT_REPORT_2026-12-08.md)
- [SDK](../../spaces/recognition-framework-ai/recognition.mjs) and [offline browser artifact](../../spaces/recognition-framework-ai/index.html)
- [Draft PR #23](https://github.com/Parveen117/quantum-classical-provisional/pull/23)

Run the development/compatibility gate from the repository root:

```bash
python3.12 -m pytest -q tests/test_recognition_framework_ai.py tests/test_recognition_ai_candidate.py tests/test_recognition_ai_evaluation.py
```

To independently reproduce scores, preserve the existing reports and choose new output filenames. Do not rerun the adapter over its write-once outputs; the committed derived file and manifest are already available.

```bash
r3_dir=apps/recognition_framework_ai/evaluations/2026-12-08-round3
prior_args=(
  --prior-dataset apps/recognition_framework_ai/evaluations/2026-12-08/holdout.json
  --prior-dataset apps/recognition_framework_ai/evaluations/2026-12-08-round2/holdout.json
  --prior-dataset "$r3_dir/root-development-prompts.json"
  --prior-dataset "$r3_dir/request-gate-development-prompts.json"
  --prior-dataset "$r3_dir/operand-development-prompts.json"
  --prior-dataset "$r3_dir/scope-development-prompts.json"
)
python3.12 apps/recognition_framework_ai/evaluate_candidate.py \
  --dataset "$r3_dir/holdout.json" --freeze "$r3_dir/candidate-freeze.json" \
  --comparison baselines/recognition-framework-ai/0.2.1-dev.2 \
  --allow-supported-execution "${prior_args[@]}" \
  --output /tmp/recognition-r3-language-reproduction.json
python3.12 apps/recognition_framework_ai/evaluate_execution.py \
  --dataset "$r3_dir/execution-normalized.json" --freeze "$r3_dir/execution-adapter-freeze.json" \
  --comparison baselines/recognition-framework-ai/0.2.1-dev.2 \
  "${prior_args[@]}" --prior-dataset "$r3_dir/holdout.json" \
  --output /tmp/recognition-r3-execution-reproduction.json
```

Key immutable SHA-256 values:

| Artifact | SHA-256 |
| --- | --- |
| Language first run | `9f0728efabe1593d919d2dc43b8189c54f298cecc9d8527cba393a9dded70f33` |
| Execution first score | `54695902279b0bb7649a6f5568014d9efc36e7781c44e87f02354ae3bf2d25e5` |
| Original source freeze | `30976eb94bc5c5af27d37c0a0778ed2cdac9b991207ff7fea2367c23c26a416b` |
| Original sealed execution set | `4a4cf444a71283baab8b987802225bf0267085a0cbeba1195759155d6134f182` |
| Metadata-compatible execution set | `c405ed0289e1ed2fd9976e274cfcf8d560c4d844efc7abf30a5c3dc7b0f2e726` |
