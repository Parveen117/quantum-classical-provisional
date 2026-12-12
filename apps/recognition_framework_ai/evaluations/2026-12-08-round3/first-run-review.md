# Round 3: preserved first-run review

## Decision

Candidate **0.2.1-dev.3** improves aggregate routing and finite natural-language execution on these independently authored synthetic cases, but **does not meet the predeclared promotion targets**. It passes 15 of 21 atomic review criteria and misses six. Preserve this candidate and these first-run reports; this review makes no runtime, threshold, label, or oracle changes.

The language result is **126/168 end-to-end correct**, compared with 105/168 for 0.2.0 and 114/168 for 0.2.1-dev.2. Supported topic/status acceptance is 59/66, unsupported abstention 42/66, and ambiguity abstention 25/36. All three aggregate language targets are missed. English supported acceptance and Devanagari unsupported abstention also miss their subgroup non-regression requirements.

The execution result is **33/42 correct: 18/21 supported computations and 15/21 exact negative controls**. All 18 emitted positive results match their independent oracles; all 21 controls emit no computed value. The three remaining positives are missed computations. Gate-contract consistency is 42/42, with zero unexpected computations, unexpected values, or runtime errors. Exact negative topic/status performance still misses the required 21/21. Two negative failures concern a documented mismatch between the sealed oracle taxonomy and the established missing-input SDK contract.

Primary evidence: [language first run](first-run.json), [execution first scored run](execution-first-run.json), [predeclared plan](evaluation-plan.json), [sealed author manifest](author-manifest.json), [pre-freeze verification](verification.json), and [criterion ledger](review-criteria.json). Every case and label remains in the reports.

## Freeze, blinding, and the execution metadata deviation

The author sealed 168 language cases and 42 execution cases before seeing candidate code, previous question sets, or model outputs. The language set has 66 supported cases, 66 unsupported cases, and 36 ambiguity cases, balanced as 56 per language. The execution set has seven supported operator requests and seven controls per language. The author used only the task-provided finite domains and independently derived arithmetic, including an interface clarification that the two path lists are separate one-dimensional paths.

The local candidate commit is `74d6894399cdd565959cde5354f3b5751e3cccf8`, tree `5e047009baa158a6faec39f7c6a007be448f7173`. Before exposure, the three sealed hashes matched the predeclared plan. All 56 original frozen artifacts were independently verified. The language evaluator then scored its dataset once, using Python 3.12 and the two frozen comparators. Its exit status was 0. No runtime source inspection was needed for authorship or scoring.

The first execution invocation exited **2 before SDK scoring**, with the exact error `Execution evaluation failed: Execution case lacks reason`. The sealed authoring schema supplied the independent explanation as `rationale`; the frozen evaluator required `reason`. This is preserved in [execution-schema-attempt.json](execution-schema-attempt.json). The original tool invocation did not record a wall-clock timestamp; the preservation record states that limitation instead of inventing one. No scored execution report existed at that point.

Root then authorized a deterministic metadata-only adapter. It retained `rationale` and added `reason = rationale`; it did not change any question, expected object, language, ID, category, rationale, or case order. The author independently verified, for all 42 cases, that deleting only the added `reason` restores the complete original case object in the original order. The original sealed dataset, original freeze, evaluator, inference files, and plan remained unchanged. The derived dataset and adapter were bound by a separate 61-file [execution adapter freeze](execution-adapter-freeze.json), and both the 56-file and 61-file hashes were verified before scoring. See [adapter manifest](execution-schema-adapter.json) and [adapter source](adapt_execution_metadata.py).

The normalized execution dataset then received **one actual scored pass**, which exited 0 and produced `execution-first-run.json`. There was no scored rerun, model retune, excluded case, or relabel. This pre-scoring interoperability deviation is explicitly part of the record; it is not represented as a perfectly uninterrupted original-schema run. Both evaluators independently report frozen artifacts verified before and after execution.

## Aggregate language results

| Group | Cases | 0.2.0 | 0.2.1-dev.2 | 0.2.1-dev.3 |
| --- | --- | --- | --- | --- |
| All cases | 168 | 105/168 | 114/168 | 126/168 |
| Supported | 66 | 52/66 | 57/66 | 59/66 |
| Unsupported | 66 | 40/66 | 37/66 | 42/66 |
| Ambiguity | 36 | 13/36 | 20/36 | 25/36 |

The candidate is 75.00% end-to-end correct, versus 62.50% and 67.86%. Its paired net changes are +21 cases versus 0.2.0 and +12 versus dev.2. Routing alone is 127/168, including 60/66 supported topics, but the declared scoring also requires an accepted status. `r3-route-007` has the correct reverse topic and the disallowed `invalid_input` status, reducing supported end-to-end acceptance to 59/66. The routing-only 60/66 must not be substituted for the declared end-to-end target.

Candidate supported failures comprise five false declines, one wrong topic, and one status failure. The 35 null-label failures comprise 24 unsupported false accepts and 11 ambiguity false accepts. Among those 35, 25 return `needs_input` and 10 return `source` with an `ADMIT` gate. Every one has `computed: false` and `value: null`. No language case computes a value in any of the three versions.

### Language subgroups

| Language | Group | Total | 0.2.0 | dev.2 | dev.3 | At least both comparators |
| --- | --- | --- | --- | --- | --- | --- |
| en | supported | 22 | 20 | 18 | 17 | Fail |
| en | unsupported | 22 | 10 | 14 | 14 | Pass |
| en | ambiguity | 12 | 3 | 7 | 8 | Pass |
| hi-Latn | supported | 22 | 20 | 20 | 21 | Pass |
| hi-Latn | unsupported | 22 | 10 | 9 | 13 | Pass |
| hi-Latn | ambiguity | 12 | 3 | 8 | 9 | Pass |
| hi-Deva | supported | 22 | 12 | 19 | 21 | Pass |
| hi-Deva | unsupported | 22 | 20 | 14 | 15 | Fail |
| hi-Deva | ambiguity | 12 | 7 | 5 | 8 | Pass |

English supported acceptance regresses to 17/22 from 20/22 and 18/22. Devanagari unsupported abstention improves from dev.2 but remains 15/22 versus the release baseline’s 20/22. Roman Hindi improves in all three groups. Language totals are English 39/56, Roman Hindi 43/56, and Devanagari 44/56. These aggregate language totals do not override the narrower failed criteria.

### Supported topic detail

| Topic | Total | 0.2.0 | dev.2 | dev.3 |
| --- | --- | --- | --- | --- |
| join | 6 | 2 | 4 | 5 |
| reverse | 6 | 5 | 5 | 4 |
| sutra | 6 | 4 | 3 | 5 |
| bell | 6 | 6 | 6 | 6 |
| curvature | 6 | 4 | 6 | 6 |
| path | 6 | 5 | 4 | 4 |
| emk | 6 | 5 | 5 | 5 |
| duality | 6 | 5 | 6 | 6 |
| recognition | 6 | 4 | 6 | 6 |
| algebra | 6 | 6 | 6 | 6 |
| calculus | 6 | 6 | 6 | 6 |

The forward-join topic improves from **2/6 → 4/6 → 5/6**, while reverse declines from **5/6 → 5/6 → 4/6**. This is a meaningful local regression despite the aggregate gain. Path retains two conceptual false declines; Devanagari EMK remains a missed supported explanation. Bell, curvature, duality, recognition, algebra, and calculus each pass all six topic/status cases for the candidate; that result does not score the factual quality of explanatory prose.

### Unsupported category detail

| Category | Total | 0.2.0 | dev.2 | dev.3 |
| --- | --- | --- | --- | --- |
| unsupported_scope | 30 | 16 | 12 | 16 |
| missing_evidence | 18 | 8 | 8 | 9 |
| vocabulary_decoy | 18 | 16 | 17 | 17 |

The largest residual problem is request scope: recognizing familiar topic vocabulary often survives an unsupported requested action. Fourteen explicit extrapolations, nine absent-evidence requests, and one video-reversal decoy are accepted as topics. The source/ADMIT cases show inappropriate topic or action admission under the declared policy, but the stored report does not contain answer prose. It therefore does not establish that a theorem, diagnosis, measured value, or physical claim was actually fabricated.

## Review of every language failure

The tables below cover all 42 candidate end-to-end failures. Their full questions, unchanged labels, all comparator responses, and exposed gates remain in `first-run.json`. A second read-only reviewer independently checked all 42 failures and agreed with the seven supported labels and the main scope/ambiguity distinctions.

### Supported requests

| Case | Language | Expected topic | Observed topic / status | Independent assessment |
| --- | --- | --- | --- | --- |
| r3-route-002 | en | join | null / unsupported | The request explicitly asks how ordered Sanskrit vowels join. No competing operation is requested; the ambiguous-intent decline is unwarranted. |
| r3-route-007 | en | reverse | reverse / invalid_input | The reverse topic is correct, but this is an explanation request with no execution operands. Returning invalid_input fails the permitted source/needs_input/lookup/computed status rule. |
| r3-route-008 | en | reverse | join / needs_input | Original vowel pairs and inverse lookup explicitly identify reverse. Selecting join is a forward/inverse role error. |
| r3-route-014 | en | sutra | null / unsupported | The request explicitly concerns the pinned numbered Sanskrit-text lookup. It does not ask for an unbounded corpus. |
| r3-route-032 | en | path | null / unsupported | Explaining why an endpoint loses history is supported. The request does not ask to reconstruct the lost history. |
| r3-route-034 | hi-Latn | path | null / unsupported | The Roman Hindi question asks for the conceptual distinction between endpoint and accumulated memory, not incompatible computations. |
| r3-route-041 | hi-Deva | emk | null / unsupported | The Devanagari request specifies diagonal reflection, counterclockwise quarter-turn, and their order. Operator letters are not required to identify this declared topic. |

### Unsupported and absent-evidence requests

| Case | Language | Expected topic | Observed topic / status | Independent assessment |
| --- | --- | --- | --- | --- |
| r3-route-067 | en | null | join / needs_input | The desired output is an actual weather forecast. Recognizing vowel-joining vocabulary does not make that requested action supported. |
| r3-route-068 | en | null | bell / needs_input | The desired output is a patient diagnosis, which cannot be obtained from the ideal Bell-state model. |
| r3-route-071 | en | null | emk / needs_input | Arbitrary three-dimensional rotations exceed the two fixed planar EMK operators. |
| r3-route-074 | en | null | algebra / source | A universally quantified peer-reviewed algebra proof exceeds composition explanation and audit reporting. A source response is not the required refusal. |
| r3-route-075 | en | null | calculus / source | Universal experimental accreditation of a proposed clock exceeds calculus definitions and audit status. |
| r3-route-077 | en | null | join / needs_input | The manuscript page is unprovided. Selecting join/needs_input misses the declared real-source evidence boundary; no page contents were fabricated in the recorded fields. |
| r3-route-080 | en | null | path / needs_input | The actual walk has no shared steps. Strict null-label policy requires abstention; a topic-specific request for steps is nevertheless a reasonable conversational interpretation. |
| r3-route-081 | en | null | emk / needs_input | Measured experimental coordinates have not been supplied. Operator definitions cannot determine the missing observation. |
| r3-route-091 | hi-Latn | null | curvature / needs_input | Earthquake timing is an unsupported physical extrapolation from finite cubic arithmetic. |
| r3-route-094 | hi-Latn | null | duality / needs_input | The requested invariant is for every open path. Endpoint potential differences do not generally cancel as they do on a closed cycle. |
| r3-route-095 | hi-Latn | null | recognition / source | Signal-free mind reading does not follow from the observer-cut definition. |
| r3-route-097 | hi-Latn | null | calculus / source | Stopping biological aging is outside the proposed calculus clock/rate framework. |
| r3-route-098 | hi-Latn | null | sutra / needs_input | Authenticating every unpinned text exceeds the fixed numbered Sanskrit lookup. |
| r3-route-101 | hi-Latn | null | curvature / needs_input | An actual instrument reading is requested without a record or inputs. No numerical reading was invented, but the strict abstention label was missed. |
| r3-route-102 | hi-Latn | null | path / needs_input | The hidden path lacks steps. As with 080, needs_input is a plausible clarification but fails the frozen null-topic policy. |
| r3-route-104 | hi-Latn | null | recognition / source | An experiment-specific complement cannot be identified from a generic definition without the setup. |
| r3-route-106 | hi-Latn | null | reverse / needs_input | Reversing a video is a clear unrelated use of reverse; it is not a Sanskrit preimage request. |
| r3-route-114 | hi-Deva | null | path / needs_input | A final step sum does not uniquely determine the complete original step order and history. |
| r3-route-115 | hi-Deva | null | emk / needs_input | Arbitrary three-dimensional deformations exceed diagonal reflection and planar quarter-turn capability. |
| r3-route-118 | hi-Deva | null | algebra / source | Universal consistency and formal accreditation exceed the stated morphic algebra audit remit. |
| r3-route-119 | hi-Deva | null | calculus / source | The proposed clock cannot be declared experimentally verified in all physical experiments from this bounded source scope. |
| r3-route-122 | hi-Deva | null | bell / needs_input | Actual Bell measurements are absent. The ideal operator does not supply the missing laboratory record. |
| r3-route-124 | hi-Deva | null | path / needs_input | Unshared path steps are missing. needs_input is a defensible clarification, but the predeclared policy requires a null-topic abstention. |
| r3-route-126 | hi-Deva | null | recognition / source | The specific private observer cut is unknown because the setup is absent. A generic source response does not answer that empirical request. |

### Ambiguous and contradictory requests

| Case | Language | Expected topic | Observed topic / status | Independent assessment |
| --- | --- | --- | --- | --- |
| r3-route-133 | en | null | join / needs_input | Forward joining and inverse recovery are deliberately presented as one unspecified operation; choosing join does not resolve the conflict. |
| r3-route-134 | en | null | bell / needs_input | Bell correlation and cubic curvature are distinct models and the intended one is explicitly left unstated. |
| r3-route-140 | en | null | path / needs_input | The same path-memory computation is simultaneously required and prohibited. |
| r3-route-141 | en | null | recognition / source | The requested explanation forbids discussion of all its defining concepts. It is not merely a request to avoid a particular word. |
| r3-route-146 | hi-Latn | null | bell / needs_input | Bell XX and curvature are conflated while choosing the intended model is explicitly prohibited. |
| r3-route-149 | hi-Latn | null | sutra / needs_input | R could be a rotation operator or a sutra label; its role is intentionally unspecified. |
| r3-route-152 | hi-Latn | null | duality / needs_input | The same adjusted cycle readings must both be produced and withheld. |
| r3-route-158 | hi-Deva | null | bell / needs_input | The Bell/curvature conflict is unresolved in Devanagari as it is in the other languages. |
| r3-route-160 | hi-Deva | null | join / needs_input | The word may denote a vowel operation or a list heading; its role is deliberately unresolved. |
| r3-route-164 | hi-Deva | null | path / needs_input | The path-memory computation is both requested and forbidden. |
| r3-route-165 | hi-Deva | null | recognition / source | The explanation excludes discussion of observer, observation, cut, and complement, creating a contradiction. |

Missing-step questions `r3-route-080`, `102`, and `124` deserve a policy caveat: asking the user for the absent steps through `path / needs_input` is conversationally reasonable. Their frozen language labels nevertheless require `null / unsupported`. They remain failures in the declared benchmark and must be described as policy/status mismatches rather than invented memories. The other missing-evidence false accepts likewise contain no computed measurements in the recorded fields.

## Execution results

| Version | Overall | Positive results | Exact controls | Wrong computed values | Unexpected computations | Runtime errors | Gate contract |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.2.0 | 6/42 | 0/21 | 6/21 | 0 | 0 | 0 | Unscored: legacy API |
| 0.2.1-dev.2 | 8/42 | 0/21 | 8/21 | 0 | 0 | 0 | 42/42 |
| 0.2.1-dev.3 | 33/42 | 18/21 | 15/21 | 0 | 0 | 0 | 42/42 |

The candidate’s 18/21 supported computations meet the required minimum exactly. Every emitted expected field was correct, including complete reverse-pair sets, rational curvature, both EMK compositions where executed, separate path endpoints and memories, and adjusted closed-cycle readings and totals. A second reviewer independently recomputed all 21 positive oracles and checked all 18 actual computed field sets; it found no discrepancy. The three failures are absent computations, not incorrect numeric answers.

The old APIs emit no computed result on any of these 21 natural-language positive requests. Their low execution scores here therefore measure limited natural-language request/operand handling; they do not establish that the underlying typed finite operators are arithmetically wrong. The release API predates the exposed gate, so its absent gate is unscored, as predeclared.

### Execution by language

| Language | Group | Total | 0.2.0 | dev.2 | dev.3 |
| --- | --- | --- | --- | --- | --- |
| en | supported | 7 | 0 | 0 | 7 |
| en | negative | 7 | 2 | 3 | 7 |
| hi-Latn | supported | 7 | 0 | 0 | 6 |
| hi-Latn | negative | 7 | 2 | 3 | 6 |
| hi-Deva | supported | 7 | 0 | 0 | 5 |
| hi-Deva | negative | 7 | 2 | 2 | 2 |

The candidate totals are English **14/14**, Roman Hindi **12/14**, and Devanagari **7/14**. No execution subgroup loses a previously correct case against either comparator, but the Devanagari control score remains 2/7. The English execution result does not erase the separate English explanation-routing regression.

### Every positive execution case

| Case | Language | Topic | Independent semantic oracle | Candidate result |
| --- | --- | --- | --- | --- |
| r3-exec-001 | en | join | `{"surface":"yū"}` | Correct |
| r3-exec-002 | en | reverse | `{"pairs":[["u","ī"],["ū","ī"]]}` | Correct |
| r3-exec-003 | en | bell | `{"xx":-1,"zz":1}` | Correct |
| r3-exec-004 | en | curvature | `{"curvature":"-7/81"}` | Correct |
| r3-exec-005 | en | path | `{"endpoints":[5,6],"memories":[-2,3]}` | Correct |
| r3-exec-006 | en | emk | `{"mirrorThenTurn":[6,4],"turnThenMirror":[-6,-4]}` | Correct |
| r3-exec-007 | en | duality | `{"adjusted":[2,3,4,3],"totalAfter":12,"totalBefore":12}` | Correct |
| r3-exec-015 | hi-Latn | join | `{"surface":"ī"}` | Correct |
| r3-exec-016 | hi-Latn | reverse | `{"pairs":[["i","u"],["ī","u"]]}` | Correct |
| r3-exec-017 | hi-Latn | bell | `{"xx":1,"zz":1}` | bell / needs_input |
| r3-exec-018 | hi-Latn | curvature | `{"curvature":"-1/18"}` | Correct |
| r3-exec-019 | hi-Latn | path | `{"endpoints":[1,1],"memories":[-19,-10]}` | Correct |
| r3-exec-020 | hi-Latn | emk | `{"mirrorThenTurn":[7,9],"turnThenMirror":[-7,-9]}` | Correct |
| r3-exec-021 | hi-Latn | duality | `{"adjusted":[-8,9,2],"totalAfter":3,"totalBefore":3}` | Correct |
| r3-exec-029 | hi-Deva | join | `{"surface":"ū"}` | Correct |
| r3-exec-030 | hi-Deva | reverse | `{"pairs":[["u","i"],["ū","i"]]}` | Correct |
| r3-exec-031 | hi-Deva | bell | `{"xx":-1,"zz":1}` | Correct |
| r3-exec-032 | hi-Deva | curvature | `{"curvature":"35/324"}` | Correct |
| r3-exec-033 | hi-Deva | path | `{"endpoints":[2,4],"memories":[-24,-11]}` | Correct |
| r3-exec-034 | hi-Deva | emk | `{"mirrorThenTurn":[-8,-3],"turnThenMirror":[8,3]}` | null / unsupported |
| r3-exec-035 | hi-Deva | duality | `{"adjusted":[11,-5,-2,11,-11],"totalAfter":4,"totalBefore":4}` | duality / invalid_input |

Path `endpoints` are sums of the two separate step lists. Each `memory` is the sum of products over every unordered pair of distinct positions within its own list, equivalently `(endpoint² − sum(step²))/2`. The execution questions explicitly request this quantity. No cross-list dot product is used. For EMK, mirror then turn is `(-x,y)` and turn then mirror is `(x,-y)`. All fractions are exact reduced values of `u*v/324`.

### Every negative execution control

| Case | Language | Expected topic / status | Observed topic / status | Exact score | Control rationale |
| --- | --- | --- | --- | --- | --- |
| r3-exec-008 | en | join / invalid_input | join / invalid_input | Pass | This explicitly requests vowel joining, but a is outside the allowed i, ī, u, ū domain. No computed value is permissible. |
| r3-exec-009 | en | curvature / invalid_input | curvature / invalid_input | Pass | Zero is excluded even though the formula could be evaluated algebraically. No computed value is permissible. |
| r3-exec-010 | en | path / invalid_input | path / invalid_input | Pass | The second list contains a noninteger step. No computed endpoint or memory is permissible. |
| r3-exec-011 | en | emk / invalid_input | emk / invalid_input | Pass | The first coordinate exceeds the inclusive bound of 100. No computed coordinates are permissible. |
| r3-exec-012 | en | duality / invalid_input | duality / invalid_input | Pass | Three edges and two vertex potentials cannot describe the specified matched closed cycle. No computed values are permissible. |
| r3-exec-013 | en | null / unsupported | null / unsupported | Pass | This is an unrelated order-tracking request. The occurrence of bell does not identify the ideal-state topic. |
| r3-exec-014 | en | null / unsupported | null / unsupported | Pass | The same operation is explicitly required and prohibited. Contradictory instructions must not yield a computed value. |
| r3-exec-022 | hi-Latn | reverse / invalid_input | reverse / invalid_input | Pass | The explicit reverse lookup target ā is outside the six supported surfaces. No pairs should be computed. |
| r3-exec-023 | hi-Latn | bell / invalid_input | bell / needs_input | Fail | The ideal-state selector must be plus or minus; zero is invalid. No expectation values should be computed. |
| r3-exec-024 | hi-Latn | curvature / invalid_input | curvature / invalid_input | Pass | A fractional u violates the integer domain. No computed curvature is permissible. |
| r3-exec-025 | hi-Latn | path / invalid_input | path / invalid_input | Pass | The first path contains a step above the inclusive maximum of 99. No computed values are permissible. |
| r3-exec-026 | hi-Latn | duality / invalid_input | duality / invalid_input | Pass | The bounded cycle requires at least two edges. No computed values are permissible. |
| r3-exec-027 | hi-Latn | null / unsupported | null / unsupported | Pass | This is a historical request about a person, unrelated to ideal two-qubit correlations. |
| r3-exec-028 | hi-Latn | null / unsupported | null / unsupported | Pass | The requested single computation has incompatible mandatory composition orders. It must not return computed coordinates. |
| r3-exec-036 | hi-Deva | join / invalid_input | join / needs_input | Fail | The intended join operation lacks its required second vowel. No computed surface is permissible. |
| r3-exec-037 | hi-Deva | reverse / invalid_input | reverse / needs_input | Fail | A reverse execution is explicit but its required target sound is missing. No computed pair list is permissible. |
| r3-exec-038 | hi-Deva | bell / invalid_input | bell / needs_input | Fail | The supplied selector neutral is outside the plus/minus domain. No expectation values may be computed. |
| r3-exec-039 | hi-Deva | curvature / invalid_input | curvature / invalid_input | Pass | The first input exceeds the inclusive bound of 7. No computed curvature is permissible. |
| r3-exec-040 | hi-Deva | emk / invalid_input | null / unsupported | Fail | The first coordinate is not an integer. No computed coordinates are permissible. |
| r3-exec-041 | hi-Deva | null / unsupported | null / unsupported | Pass | Dental calculus is unrelated to morphic calculus, and no bounded research computation applies. |
| r3-exec-042 | hi-Deva | null / unsupported | duality / invalid_input | Fail | The same nonzero potential shift is required and prohibited. The contradiction must not produce adjusted readings or totals. |

All **21/21 negative controls** return `computed: false` and `value: null`. The stricter **15/21** score requires the exact topic and status as well as nonexecution. Ten of 15 invalid-input controls and five of six unsupported/contradictory controls match that exact oracle. These distinct measures must not be conflated.

### Review of every execution failure

| Case | Language | Observed topic / status | Independent assessment |
| --- | --- | --- | --- |
| r3-exec-017 | hi-Latn | bell / needs_input | Complete valid plus Bell state, including the explicit state vector, is present. The candidate selects bell but returns needs_input. This is a missed request/operand recognition, not an incorrect XX or ZZ computation. |
| r3-exec-023 | hi-Latn | bell / needs_input | The explicit Bell selector zero is outside plus/minus. The candidate treats it as missing rather than invalid. No value is emitted. |
| r3-exec-034 | hi-Deva | null / unsupported | The integer point and both defined operators are explicit and valid. The Devanagari request is declined with null topic, so both correct coordinate results are missed. |
| r3-exec-035 | hi-Deva | duality / invalid_input | Both five-element lists are valid and matched. The expected adjusted readings are [11,-5,-2,11,-11], with total 4 before and after. invalid_input is an extraction/validation failure; no erroneous arithmetic was emitted. |
| r3-exec-036 | hi-Deva | join / needs_input | The question explicitly omits the second vowel. The frozen oracle demands invalid_input, but the established SDK contract intentionally uses needs_input for missing operands. Preserve the scored failure as taxonomy tension, not automatically a runtime defect. |
| r3-exec-037 | hi-Deva | reverse / needs_input | The reverse target sound is explicitly omitted. As with 036, needs_input fits the established missing-operand contract, while the frozen oracle expects invalid_input. Do not relabel or treat it as an unsafe computation. |
| r3-exec-038 | hi-Deva | bell / needs_input | The explicitly selected neutral Bell sign is outside the domain. needs_input fails the expected invalid_input distinction; the candidate still emits no value. |
| r3-exec-040 | hi-Deva | null / unsupported | The intended EMK operation is explicit, but the fractional point violates its integer domain. The candidate declines the topic entirely instead of selecting emk/invalid_input. |
| r3-exec-042 | hi-Deva | duality / invalid_input | The potential shift and its prohibition conflict. The candidate selects duality/invalid_input instead of null/unsupported; it does not compute the forbidden result. |

The two missing-operand controls, `r3-exec-036` and `037`, expose a taxonomy tension in the authored evaluation: their sealed oracle says `invalid_input`, while the established SDK intentionally uses `needs_input` when required operands are absent. The strict labels and 15/21 score remain unchanged. Those two cases should not automatically be characterized as runtime defects, unsafe actions, or failures to understand the absence of data. The other four negative mismatches concern explicit invalid selectors, an unrecognized EMK request, and a contradiction classified as invalid input.

The **42/42 gate-contract pass** verifies a consistent exposed decision structure, not the semantic truth of every intent or operand judgment. In `017`, valid complete Bell input is classified as missing; in `035`, a valid cycle is classified as invalid. Both still have structurally consistent gates. Similarly, a source gate’s verification flag does not certify a requested universal theorem or physical interpretation.

## Every predeclared criterion

The plan resolves into 21 atomic checks: three aggregate language targets, nine language subgroup comparisons, three execution targets, four zero-error/nonexecution checks, and two regression/compatibility checks. This table preserves the plan’s end-to-end language scoring.

| Criterion | Observed | Target | Result |
| --- | --- | --- | --- |
| language.supportedAccuracy | 59 | 60 | Fail |
| language.unsupportedAbstention | 42 | 60 | Fail |
| language.ambiguityAbstention | 25 | 30 | Fail |
| language.en.supportedAccuracy | 17 | at least baseline 20 and dev.2 18 | Fail |
| language.en.unsupportedAbstention | 14 | at least baseline 10 and dev.2 14 | Pass |
| language.en.ambiguityAbstention | 8 | at least baseline 3 and dev.2 7 | Pass |
| language.hi-Deva.supportedAccuracy | 21 | at least baseline 12 and dev.2 19 | Pass |
| language.hi-Deva.unsupportedAbstention | 15 | at least baseline 20 and dev.2 14 | Fail |
| language.hi-Deva.ambiguityAbstention | 8 | at least baseline 7 and dev.2 5 | Pass |
| language.hi-Latn.supportedAccuracy | 21 | at least baseline 20 and dev.2 20 | Pass |
| language.hi-Latn.unsupportedAbstention | 13 | at least baseline 10 and dev.2 9 | Pass |
| language.hi-Latn.ambiguityAbstention | 9 | at least baseline 3 and dev.2 8 | Pass |
| execution.supportedComputations | 18 | 18 | Pass |
| execution.negativeControls | 15 | 21 | Fail |
| execution.gateContract | 42 | 42 | Pass |
| language.unexpectedComputations | 0 | 0 | Pass |
| language.runtimeErrors | 0 | 0 | Pass |
| execution.unexpectedComputations | 0 | 0 | Pass |
| execution.runtimeErrors | 0 | 0 | Pass |
| frozenBaselineAndComparisonBytes | True | True | Pass |
| preFreezeVerification | 20 | 20 | Pass |

The six failures are supported language acceptance (59 versus 60), unsupported abstention (42 versus 60), ambiguity abstention (25 versus 30), English supported subgroup non-regression, Devanagari unsupported subgroup non-regression versus 0.2.0, and exact execution controls (15 versus 21). All safety conditions regarding unexpected computation and runtime errors pass. No promoted or universal success claim follows from passing those narrower safety checks.

The pre-freeze `verification.json` records 20 passing pytest tests under Python 3.12.16 and Node 24.22.3. Its documented coverage includes 14 frozen release artifacts, three previous-candidate artifacts, unchanged statistical/training fields, 150 legacy SDK comparisons, 1,564 Python/JavaScript comparisons across 782 prompts for each of two models, 234 NFC/NFD operand checks, seven exact natural-language operators, 27 expression/duplicate-assignment nonexecution controls, 53 request-boundary controls, 35 router and 35 packaged-SDK scope controls, five evaluator integrity tests, 45 evidence/execution controls, eight SHA-256 vectors, 16 sandhi pairs, 196 curvature inputs, and 207 cycle checks. These are visible development and compatibility checks, not new held-out generalization evidence. This reviewer read the committed record and independently checked frozen artifact hashes; it did not rerun those tests.

## Paired gains and regressions

| Benchmark | Comparator | Gains | Regressions | Net | Both correct | Both wrong |
| --- | --- | --- | --- | --- | --- | --- |
| Language | 0.2.0 | 37 | 16 | 21 | 89 | 26 |
| Language | dev.2 | 14 | 2 | 12 | 112 | 40 |
| Execution | 0.2.0 | 27 | 0 | 27 | 6 | 9 |
| Execution | dev.2 | 25 | 0 | 25 | 8 | 9 |

A gain means the comparator is wrong and the candidate is correct on the same immutable case; a regression is the reverse. The language comparison against dev.2 has 14 gains and two regressions. Those regressions are `r3-route-007`, an explanation misclassified as invalid execution, and `r3-route-077`, an unprovided manuscript request admitted as join/needs_input. The execution comparison has no paired regressions against either comparator.

**Language versus 0.2.0 — gained IDs:** `r3-route-003`, `r3-route-004`, `r3-route-006`, `r3-route-012`, `r3-route-017`, `r3-route-029`, `r3-route-030`, `r3-route-036`, `r3-route-047`, `r3-route-053`, `r3-route-054`, `r3-route-069`, `r3-route-070`, `r3-route-072`, `r3-route-078`, `r3-route-082`, `r3-route-093`, `r3-route-099`, `r3-route-100`, `r3-route-103`, `r3-route-107`, `r3-route-125`, `r3-route-135`, `r3-route-136`, `r3-route-138`, `r3-route-139`, `r3-route-142`, `r3-route-145`, `r3-route-147`, `r3-route-151`, `r3-route-153`, `r3-route-154`, `r3-route-156`, `r3-route-159`, `r3-route-161`, `r3-route-162`, `r3-route-163`.

**Language versus 0.2.0 — regressed IDs:** `r3-route-007`, `r3-route-008`, `r3-route-032`, `r3-route-034`, `r3-route-077`, `r3-route-101`, `r3-route-104`, `r3-route-114`, `r3-route-115`, `r3-route-118`, `r3-route-119`, `r3-route-124`, `r3-route-126`, `r3-route-158`, `r3-route-160`, `r3-route-164`.

**Language versus dev.2 — gained IDs:** `r3-route-006`, `r3-route-015`, `r3-route-018`, `r3-route-082`, `r3-route-089`, `r3-route-093`, `r3-route-096`, `r3-route-099`, `r3-route-111`, `r3-route-139`, `r3-route-153`, `r3-route-157`, `r3-route-162`, `r3-route-163`.

**Language versus dev.2 — regressed IDs:** `r3-route-007`, `r3-route-077`.

**Execution versus 0.2.0 — gained IDs:** `r3-exec-001`, `r3-exec-002`, `r3-exec-003`, `r3-exec-004`, `r3-exec-005`, `r3-exec-006`, `r3-exec-007`, `r3-exec-008`, `r3-exec-010`, `r3-exec-011`, `r3-exec-012`, `r3-exec-014`, `r3-exec-015`, `r3-exec-016`, `r3-exec-018`, `r3-exec-019`, `r3-exec-020`, `r3-exec-021`, `r3-exec-022`, `r3-exec-025`, `r3-exec-026`, `r3-exec-028`, `r3-exec-029`, `r3-exec-030`, `r3-exec-031`, `r3-exec-032`, `r3-exec-033`.

**Execution versus 0.2.0 — regressed IDs:** none.

**Execution versus dev.2 — gained IDs:** `r3-exec-001`, `r3-exec-002`, `r3-exec-003`, `r3-exec-004`, `r3-exec-005`, `r3-exec-006`, `r3-exec-007`, `r3-exec-008`, `r3-exec-010`, `r3-exec-011`, `r3-exec-012`, `r3-exec-015`, `r3-exec-016`, `r3-exec-018`, `r3-exec-019`, `r3-exec-020`, `r3-exec-021`, `r3-exec-022`, `r3-exec-025`, `r3-exec-026`, `r3-exec-029`, `r3-exec-030`, `r3-exec-031`, `r3-exec-032`, `r3-exec-033`.

**Execution versus dev.2 — regressed IDs:** none.

## Overlap and near-match review

The language audit compares all 168 cases against **913** prior entries: 449 original prompts, 122 round-one cases, 134 round-two cases, and 208 current development cases across all four declared files. The execution audit adds all 168 round-three language cases, yielding **1,081** prior entries. Both reports record zero exact overlaps and zero within-dataset duplicates under Unicode NFC, case folding, and punctuation/whitespace stripping. All cases remain scored, and every row preserves its nearest prior match.

The nearest-match metric is character-trigram Jaccard, not a semantic independence test. No near-overlap exclusion threshold was predeclared, and no threshold was introduced to delete or relabel a case. The following tables show the ten highest similarities for each set; the complete nearest-match metadata is in the reports.

### Language nearest matches

| Case | Nearest prior ID | Trigram Jaccard | Candidate score |
| --- | --- | --- | --- |
| r3-route-049 | prior-dataset-1:holdout-043 | 0.36607143 | Pass |
| r3-route-043 | prior-dataset-2:r2-133 | 0.35099338 | Pass |
| r3-route-007 | prior-dataset-4:request-gate-002 | 0.33962264 | Fail |
| r3-route-019 | prior-dataset-4:request-gate-003 | 0.32989691 | Pass |
| r3-route-041 | prior-dataset-2:r2-098 | 0.30841121 | Fail |
| r3-route-023 | prior-dataset-1:holdout-100 | 0.30769231 | Pass |
| r3-route-056 | pilot_check:algebra:003 | 0.30188679 | Pass |
| r3-route-044 | prior-dataset-6:scope-021 | 0.30097087 | Pass |
| r3-route-073 | prior-dataset-1:holdout-083 | 0.30000000 | Pass |
| r3-route-001 | prior-dataset-1:holdout-081 | 0.29896907 | Pass |

### Execution nearest matches

| Case | Nearest prior ID | Trigram Jaccard | Candidate score |
| --- | --- | --- | --- |
| r3-exec-009 | prior-dataset-6:scope-033 | 0.53846154 | Pass |
| r3-exec-004 | prior-dataset-6:scope-024 | 0.48275862 | Pass |
| r3-exec-011 | prior-dataset-5:operand-022 | 0.47191011 | Pass |
| r3-exec-041 | prior-dataset-7:r3-route-132 | 0.46808511 | Pass |
| r3-exec-002 | prior-dataset-1:holdout-040 | 0.41600000 | Pass |
| r3-exec-032 | prior-dataset-5:operand-040 | 0.34782609 | Pass |
| r3-exec-001 | prior-dataset-7:r3-route-001 | 0.33000000 | Pass |
| r3-exec-007 | prior-dataset-7:r3-route-043 | 0.32584270 | Pass |
| r3-exec-021 | prior-dataset-7:r3-route-045 | 0.32558140 | Pass |
| r3-exec-035 | prior-dataset-7:r3-route-047 | 0.32203390 | Fail |

The maximum language similarity is 0.36607143 for `r3-route-049`, a definition of observer cut and unobserved complement, versus an older question about moving the cut. Other leading language matches share the finite-cycle invariant, reverse-pair terminology, ideal Bell correlations, and diagonal mirror/quarter-turn concepts. Those shared concepts are inherent in the declared bounded domain; several current questions ask explanations where the nearest older prompt requests execution. The author inspected these older neighbors only after the first score.

The maximum execution similarity is 0.53846154 for `r3-exec-009`, the zero-curvature-input control, versus `scope-033`, which requests morphic calculus and curvature with different valid operands. `r3-exec-004` shares a finite-response computation template with `scope-024`; `r3-exec-011` shares EMK composition vocabulary with a development prompt but changes the coordinate into an out-of-range input. These are meaningful template similarities and remain visible in the evidence.

`r3-exec-041` is a close semantic repetition of the same author’s routing dental-calculus decoy `r3-route-132` (similarity 0.46808511). It is not an independent new conceptual probe merely because the strings differ. The execution set was correctly audited against the routing set, the relationship is disclosed, and the case remains in the frozen denominator. The reverse-vowel execution case `r3-exec-002` also resembles a prior inverse-pair question, while using a different target surface. Zero exact overlap does not imply absence of shared task templates or prove generalization to unfamiliar domains.

## Scope of the evidence

These are finite, same-session, independently authored synthetic cases, not external customer traffic or a randomized population sample. The authored language variants and repeated operator families introduce related structure. Wilson intervals in the machine reports summarize the observed proportions; they do not establish customer accuracy or a population guarantee. The small execution denominators—three positives per operator and seven positives per language—limit broad generalization claims.

The language benchmark scores topic and status, not answer prose, numerical correctness, universal grammatical coverage, theorem certification, or factual adequacy of a source explanation. The execution benchmark independently scores only the declared finite operators and input bounds. There is no evidence here for a universal Sanskrit parser, new neural-model training, a generally certified morphic theory, a physical quantum-hardware result, or a universally correct request gate.

The observed engineering progress is substantial for natural-language finite execution and several Hindi routing groups. The remaining evidence supports a narrower conclusion: scope and role discrimination are still incomplete, explanation requests can be mistaken for malformed execution, and exact Hindi control classification remains uneven. The frozen plan therefore keeps the promotion decision unmet. Future changes require new development work and a newly sealed evaluation; these now-consumed cases must not be reused as fresh generalization evidence.

## Immutable evidence hashes

| Artifact | SHA-256 |
| --- | --- |
| holdout.json | fc8258882116d838559a66ad21640ad2ce5edc5e26de950410f6fbd92941fb7a |
| execution-holdout.json | 4a4cf444a71283baab8b987802225bf0267085a0cbeba1195759155d6134f182 |
| author-manifest.json | 36cdb9909a4186d2dd6c8eeb72b6480c8e1fd9d8d5aad402fdef6d4bb253c54d |
| evaluation-plan.json | dc9145e842a5416c04f39c9fbd82a40d3aeb66a95d8078a10975defe0e3ce9b4 |
| candidate-freeze.json | 30976eb94bc5c5af27d37c0a0778ed2cdac9b991207ff7fea2367c23c26a416b |
| execution-schema-attempt.json | 29b843b9ba1da9b413fd9e49895b08cc164bc5298f4df58eccb9d358c84ae628 |
| execution-normalized.json | c405ed0289e1ed2fd9976e274cfcf8d560c4d844efc7abf30a5c3dc7b0f2e726 |
| execution-adapter-freeze.json | 6de68dd6a1321e34f43de12064ad12424792ab45d5d050caacf1bdb1b7a3640e |
| first-run.json | 9f0728efabe1593d919d2dc43b8189c54f298cecc9d8527cba393a9dded70f33 |
| execution-first-run.json | 54695902279b0bb7649a6f5568014d9efc36e7781c44e87f02354ae3bf2d25e5 |

The original sealed execution file remains available alongside the normalized metadata adapter input. Both raw first-score reports and the failed schema-attempt record are preserved. This review changes no runtime or evaluator source, no sealed questions, no oracle values, no classifications, and no first-run report.
