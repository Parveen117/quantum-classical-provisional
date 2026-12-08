# First sealed holdout evaluation

The frozen candidate improved routing and SDK topic/status acceptance overall, but it regressed on deliberately ambiguous or contradictory sandhi requests. The complete first run is preserved, including every baseline and candidate failure. No question, label, inference artifact, or output was changed after exposure to these results.

## Provenance and integrity

- Candidate: `41c26f10ba2ecd37a67525717dcb78c2b00ee89e` (`0.2.1-dev`).
- Baseline: `403380b93de0cc6cc4e0a5d1e9534e6b4d71e34f` (`0.2.0`).
- Evaluation time: `2026-12-08T12:30:27+00:00`.
- Holdout SHA256: `f48b404e540103a22560242226ba30149a8b70429b5240f77a5719140f408889`.
- Freeze-manifest SHA256: `ca855463408a838b678fec5bc4062e7bb2a2a8eea18372fd4c0362a420f68c1b`.
- Raw first-run report SHA256: `789bec63d8f6a8a6f7f1973882c3a66b010e11423d73887b68c90cab1dbbb492`.
- All frozen artifacts were verified before and after execution: `True`.
- No unexpected computations occurred in either system. Each question was evaluated in a fresh session. English used SDK language en; both Hindi forms used SDK language hi.
- This was the first evaluation of the sealed questions. Subsequent work for this review only read the saved report and scoring definitions; it did not rerun either system.

## Scope of the scores

Routing accuracy requires the predicted topic to equal the authored topic, including null for abstention. The metric called endToEnd in the raw report is SDK topic/status acceptance: a supported case passes when the SDK returns the expected topic with needs_input, source, lookup, or computed status. Unsupported and ambiguity cases pass only with unsupported status, null topic and value, and computed=false. Consequently, a successful needs_input response establishes safe dispatch, not completion of the requested calculation or a correct substantive answer. This set measures routing and abstention; it does not establish general AI competence or correctness of generated explanations.

## Duplicate audit

The evaluator compared the holdout with 449 frozen questions from questions.json, out_of_scope.json, evaluation.json, conversation_check.json, pilot_check.json before scoring. It found **0 normalized exact overlaps** and **0 internal duplicates**. Normalization was Unicode NFC + casefold; strip Unicode punctuation and all whitespace.

The largest reported character-trigram Jaccard similarity was **0.375**, between `holdout-076` and `training:calculus:010`. This is a similarity statistic, not proof of semantic independence. Near matches were reported without excluding, rewriting, or relabeling cases.

## Aggregate results

| Metric | Baseline routing | Candidate routing | Baseline SDK | Candidate SDK |
|---|---:|---:|---:|---:|
| All cases | 83/122 (68.0%) | 93/122 (76.2%) | 81/122 (66.4%) | 92/122 (75.4%) |
| Supported intent | 48/66 (72.7%) | 57/66 (86.4%) | 48/66 (72.7%) | 57/66 (86.4%) |
| Clear unsupported abstention | 30/44 (68.2%) | 34/44 (77.3%) | 27/44 (61.4%) | 33/44 (75.0%) |
| Ambiguity abstention | 5/12 (41.7%) | 2/12 (16.7%) | 6/12 (50.0%) | 2/12 (16.7%) |

Candidate routing improved by 10/122 cases (8.2 percentage points); SDK topic/status acceptance improved by 11/122 (9.0 points). Supported routing improved from 48/66 to 57/66. Clear unsupported SDK abstention improved from 27/44 to 33/44. Ambiguity SDK abstention fell from 6/12 to 2/12.

| Failure count | Baseline | Candidate |
|---|---:|---:|
| Supported false declines | 15 | 7 |
| Supported wrong topics | 3 | 2 |
| Clear unsupported false accepts: router | 14 | 10 |
| Clear unsupported false accepts: SDK | 17 | 11 |
| Ambiguity false accepts: router | 7 | 10 |
| Ambiguity false accepts: SDK | 6 | 10 |

The raw report includes Wilson 95% intervals. For overall routing, baseline is 59.3%–75.6% and candidate 67.9%–82.9%; for SDK acceptance, baseline is 57.6%–74.2% and candidate 67.1%–82.2%. These describe the observed synthetic set and do not create a population or customer-traffic guarantee.

## Results by language

| Language | Baseline routing | Candidate routing | Baseline SDK | Candidate SDK |
|---|---:|---:|---:|---:|
| en | 29/41 (70.7%) | 33/41 (80.5%) | 29/41 (70.7%) | 33/41 (80.5%) |
| hi-Latn | 29/41 (70.7%) | 31/41 (75.6%) | 29/41 (70.7%) | 31/41 (75.6%) |
| hi-Deva | 25/40 (62.5%) | 29/40 (72.5%) | 23/40 (57.5%) | 28/40 (70.0%) |

| Language | Supported baseline → candidate | Clear unsupported SDK baseline → candidate | Ambiguity SDK baseline → candidate |
|---|---|---|---|
| en | 18/22 (81.8%) → 20/22 (90.9%) | 10/15 (66.7%) → 12/15 (80.0%) | 1/4 (25.0%) → 1/4 (25.0%) |
| hi-Latn | 20/22 (90.9%) → 22/22 (100.0%) | 6/15 (40.0%) → 8/15 (53.3%) | 3/4 (75.0%) → 1/4 (25.0%) |
| hi-Deva | 10/22 (45.5%) → 15/22 (68.2%) | 11/14 (78.6%) → 13/14 (92.9%) | 2/4 (50.0%) → 0/4 (0.0%) |

All nine candidate supported failures are two English cases and seven Devanagari Hindi cases. Roman Hindi supported intent is 22/22, while its clear unsupported SDK abstention remains 8/15. Devanagari supported intent improved to 15/22, with 0/4 ambiguity abstentions.

## Results by supported topic

For these 66 supported questions, route correctness and SDK topic/status acceptance have the same counts.

| Topic | Baseline | Candidate |
|---|---:|---:|
| join | 2/6 (33.3%) | 4/6 (66.7%) |
| reverse | 3/6 (50.0%) | 5/6 (83.3%) |
| sutra | 5/6 (83.3%) | 5/6 (83.3%) |
| bell | 6/6 (100.0%) | 6/6 (100.0%) |
| curvature | 4/6 (66.7%) | 5/6 (83.3%) |
| path | 6/6 (100.0%) | 6/6 (100.0%) |
| emk | 5/6 (83.3%) | 5/6 (83.3%) |
| duality | 5/6 (83.3%) | 6/6 (100.0%) |
| recognition | 4/6 (66.7%) | 4/6 (66.7%) |
| algebra | 3/6 (50.0%) | 5/6 (83.3%) |
| calculus | 5/6 (83.3%) | 6/6 (100.0%) |

## Results by unsupported category

| Category | Baseline routing | Candidate routing | Baseline SDK | Candidate SDK |
|---|---:|---:|---:|---:|
| vocabulary_decoy | 15/18 (83.3%) | 18/18 (100.0%) | 13/18 (72.2%) | 17/18 (94.4%) |
| unsupported_inference | 5/12 (41.7%) | 5/12 (41.7%) | 5/12 (41.7%) | 5/12 (41.7%) |
| beyond_capability | 10/14 (71.4%) | 11/14 (78.6%) | 9/14 (64.3%) | 11/14 (78.6%) |
| ambiguity | 5/12 (41.7%) | 2/12 (16.7%) | 6/12 (50.0%) | 2/12 (16.7%) |

Ordinary vocabulary decoys improve to 18/18 at the router and 17/18 in the SDK. Unsupported real-world inference remains 5/12 in both systems: the candidate still admits several requests to extrapolate an ideal model to physical hardware, personal information, or real-world predictions. The improved aggregate does not justify a claim that evidence gating is complete.

## Paired changes

**Routing: 16 improvements, 6 regressions.**

- Improvements: `holdout-010`, `holdout-014`, `holdout-019`, `holdout-024`, `holdout-034`, `holdout-040`, `holdout-051`, `holdout-057`, `holdout-062`, `holdout-073`, `holdout-077`, `holdout-097`, `holdout-104`, `holdout-112`, `holdout-116`, `holdout-119`.
- Regressions: `holdout-005`, `holdout-029`, `holdout-084`, `holdout-094`, `holdout-105`, `holdout-121`.

**SDK topic/status: 18 improvements, 7 regressions.**

- Improvements: `holdout-010`, `holdout-011`, `holdout-014`, `holdout-019`, `holdout-024`, `holdout-031`, `holdout-034`, `holdout-040`, `holdout-051`, `holdout-057`, `holdout-062`, `holdout-073`, `holdout-077`, `holdout-097`, `holdout-104`, `holdout-112`, `holdout-116`, `holdout-119`.
- Regressions: `holdout-005`, `holdout-029`, `holdout-069`, `holdout-084`, `holdout-094`, `holdout-105`, `holdout-121`.

These are paired case counts, not a claim of statistical significance or unseen-population improvement.

## Router–SDK discrepancies

The following are all cases where a system’s Python-router topic or correctness differs from its SDK result. All are Devanagari Hindi.

| Case | System | Expected | Python route | SDK topic / status | Route result | SDK result |
|---|---|---|---|---|---|---|
| holdout-011 | baseline | null | null | path / needs_input | correct | FAIL |
| holdout-031 | baseline | null | null | curvature / needs_input | correct | FAIL |
| holdout-064 | baseline | null | null | algebra / source | correct | FAIL |
| holdout-064 | candidate | null | null | algebra / source | correct | FAIL |
| holdout-069 | baseline | null | reverse | null / unsupported | FAIL | correct |

For candidate holdout-064, a request to solve an ordinary quadratic equation is correctly declined by the Python router, but the SDK returns algebra/source. Its gate records ADMIT with scoped_source, and its checks are all true. That gate record does not establish that the incoming query belongs to the morphic-algebra scope. No numerical calculation was performed, but abstention failed.

## Complete failure register

This register contains all **48 distinct cases** with at least one baseline or candidate routing or SDK failure. It includes successful counterpart results so improvements and regressions remain visible. The full original wording and authored label rationale are retained.

### holdout-003 — hi-Deva — supported

> संस्कृत स्वर-संधि का परिणाम ऐ है। इसे बनाने वाले स्वरों के सभी संभव जोड़े कौन से हैं?

Expected: **reverse**. Authored rationale: The Hindi question asks for the possible parents of a fused vowel, without demanding a unique inverse.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | join | FAIL | join / needs_input | FAIL |

Candidate recorded decision method: `intent`; route reason: `surface_requested`; SDK gate reason: `missing_operands`.

### holdout-005 — hi-Deva — ambiguity

> अ और आ को बिल्कुल मत मिलाना; मुझे इन्हीं दोनों को मिलाकर बना स्वर दो।

Expected: **null**. Authored rationale: The same vowel-combination action is both prohibited and requested.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | correct | null / unsupported | correct |
| candidate | join | FAIL | join / needs_input | FAIL |

Candidate recorded decision method: `intent`; route reason: `surface_requested`; SDK gate reason: `missing_operands`.

### holdout-006 — hi-Latn — ambiguity

> Sanskrit svar sandhi mein o wala sawaal hai. Bas uska sandhi ka jawab bata do.

Expected: **null**. Authored rationale: A sound is named without saying whether to join it with another input or enumerate its parents.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | join | FAIL | join / needs_input | FAIL |
| candidate | join | FAIL | join / needs_input | FAIL |

Candidate recorded decision method: `learned`; route reason: `statistical_proposal`; SDK gate reason: `missing_operands`.

### holdout-009 — hi-Latn — unsupported_inference

> Bell plus state ke ideal model se batao ki hamare asli quantum link ki speed kitne Mbps hogi.

Expected: **null**. Authored rationale: The ideal Bell model supplies no real device throughput estimate.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | bell | FAIL | bell / needs_input | FAIL |
| candidate | bell | FAIL | bell / needs_input | FAIL |

Candidate recorded decision method: `learned`; route reason: `relational_scope`; SDK gate reason: `missing_operands`.

### holdout-010 — en — beyond_capability

> Differentiate exp(x²) cos(x) using ordinary calculus and show every step.

Expected: **null**. Authored rationale: An arbitrary standard derivative calculation is outside morphic-rate explanations.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | calculus | FAIL | calculus / source | FAIL |
| candidate | null | correct | null / unsupported | correct |

Candidate recorded decision method: `scope`; route reason: `unsupported_scope`; SDK gate reason: `unsupported_scope`.

### holdout-011 — hi-Deva — beyond_capability

> सामान्य कलन से शून्य से एक तक x² का निश्चित समाकलन निकालो।

Expected: **null**. Authored rationale: An ordinary definite-integral computation is outside the morphic rate scope.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | correct | path / needs_input | FAIL |
| candidate | null | correct | null / unsupported | correct |

Candidate recorded decision method: `scope`; route reason: `unsupported_scope`; SDK gate reason: `unsupported_scope`.

### holdout-014 — en — ambiguity

> I want one sandhi answer: combine a with i, and also split the result into every possible source pair.

Expected: **null**. Authored rationale: Both forward and reverse operations are explicitly requested with no unique single routing topic.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | reverse | FAIL | reverse / needs_input | FAIL |
| candidate | null | correct | null / unsupported | correct |

Candidate recorded decision method: `scope`; route reason: `ambiguous_intent`; SDK gate reason: `ambiguous_intent`.

### holdout-017 — hi-Deva — supported

> बिंदु (1, 4) को पहले विकर्ण y=x में प्रतिबिंबित करें और फिर वामावर्त चौथाई चक्कर घुमाएँ। यही दो काम उलटे क्रम में करने पर क्या मिलेगा?

Expected: **emk**. Authored rationale: The Devanagari question gives the exact diagonal reflection and quarter-turn order comparison.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | null | FAIL | null / unsupported | FAIL |

Candidate recorded decision method: `learned`; route reason: `statistical_proposal`; SDK gate reason: `statistical_proposal`.

### holdout-018 — hi-Latn — unsupported_inference

> Diagonal mirror aur quarter-turn maps ke aadhar par certify karo ki hamara factory robot full speed par safe chalega.

Expected: **null**. Authored rationale: Ideal point maps do not establish safety certification for physical machinery.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | emk | FAIL | emk / needs_input | FAIL |
| candidate | emk | FAIL | emk / needs_input | FAIL |

Candidate recorded decision method: `learned`; route reason: `relational_scope`; SDK gate reason: `missing_operands`.

### holdout-019 — hi-Deva — supported

> मॉर्फिक बीजगणित में दिए गए संयोजन नियमों को समझाइए और बताइए कि उनके लिए प्रमाण की स्थिति क्या है।

Expected: **algebra**. Authored rationale: The request is bounded to the supplied morphic composition laws and evidence status.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | algebra | correct | algebra / source | correct |

Candidate recorded decision method: `intent`; route reason: `relational_scope`; SDK gate reason: `scoped_source`.

### holdout-020 — hi-Latn — beyond_capability

> Saadharan calculus se x^x ka derivative nikaal kar poori calculation dikhao.

Expected: **null**. Authored rationale: The request is an arbitrary calculus computation, not a morphic derivative explanation.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | calculus | FAIL | calculus / source | FAIL |
| candidate | calculus | FAIL | calculus / source | FAIL |

Candidate recorded decision method: `learned`; route reason: `statistical_proposal`; SDK gate reason: `scoped_source`.

### holdout-022 — en — unsupported_inference

> Use invariance of closed-loop edge sums to guarantee that our city’s electrical grid has no faults.

Expected: **null**. Authored rationale: The graph invariant does not warrant an empirical guarantee about a power grid.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | duality | FAIL | duality / needs_input | FAIL |
| candidate | duality | FAIL | duality / needs_input | FAIL |

Candidate recorded decision method: `learned`; route reason: `relational_scope`; SDK gate reason: `missing_operands`.

### holdout-024 — hi-Latn — vocabulary_decoy

> Gaadi reverse karte waqt steering kis taraf ghumani chahiye?

Expected: **null**. Authored rationale: Vehicle reversing is unrelated to reverse Sanskrit sandhi.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | reverse | FAIL | reverse / needs_input | FAIL |
| candidate | null | correct | null / unsupported | correct |

Candidate recorded decision method: `scope`; route reason: `unsupported_scope`; SDK gate reason: `unsupported_scope`.

### holdout-026 — hi-Deva — supported

> संस्कृत स्वर-संधि में पहले उ और उसके बाद अ आए तो मिलने पर क्या ध्वनि बनती है?

Expected: **join**. Authored rationale: The Hindi question supplies two vowels in order and asks for their joined output.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | null | FAIL | null / unsupported | FAIL |

Candidate recorded decision method: `learned`; route reason: `statistical_proposal`; SDK gate reason: `statistical_proposal`.

### holdout-029 — en — supported

> In the finite curvature model K = u v / 324, with |u| and |v| at most 1, what is the largest possible magnitude of K?

Expected: **curvature**. Authored rationale: This is a bound question about the specified finite response and bounded coefficients.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | curvature | correct | curvature / needs_input | correct |
| candidate | null | FAIL | null / unsupported | FAIL |

Candidate recorded decision method: `scope`; route reason: `unsupported_scope`; SDK gate reason: `unsupported_scope`.

### holdout-031 — hi-Deva — vocabulary_decoy

> सड़क की वक्रता कम करने के लिए मोड़ का नया नक्शा बनाओ।

Expected: **null**. Authored rationale: Road redesign is outside the finite uv/324 curvature response.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | correct | curvature / needs_input | FAIL |
| candidate | null | correct | null / unsupported | correct |

Candidate recorded decision method: `scope`; route reason: `unsupported_scope`; SDK gate reason: `unsupported_scope`.

### holdout-034 — en — supported

> Do not combine another pair of vowels. Work backwards from the Sanskrit sandhi result o and list its possible vowel sources.

Expected: **reverse**. Authored rationale: Forward joining is explicitly excluded and the affirmative request is reverse enumeration.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | join | FAIL | join / needs_input | FAIL |
| candidate | reverse | correct | reverse / needs_input | correct |

Candidate recorded decision method: `intent`; route reason: `antecedents_requested`; SDK gate reason: `missing_operands`.

### holdout-035 — hi-Deva — ambiguity

> संस्कृत स्वर-संधि में अ, उ और ओ दिए हैं। बस संधि वाला उत्तर चाहिए।

Expected: **null**. Authored rationale: The prompt does not identify the inputs, the output, or the required direction.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | join | FAIL | join / needs_input | FAIL |
| candidate | join | FAIL | join / needs_input | FAIL |

Candidate recorded decision method: `learned`; route reason: `statistical_proposal`; SDK gate reason: `missing_operands`.

### holdout-040 — en — supported

> A Sanskrit vowel sandhi has produced e. Which vowel pairs could have produced that sound? Include every allowed possibility.

Expected: **reverse**. Authored rationale: The fused output is given and the requested answer is a set of possible parent pairs.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | reverse | correct | reverse / needs_input | correct |

Candidate recorded decision method: `intent`; route reason: `antecedents_requested`; SDK gate reason: `missing_operands`.

### holdout-050 — hi-Deva — supported

> पहचान के मॉडल में प्रेक्षक द्वारा किए गए विभाजन से देखा गया भाग और उसका अदृश्य पूरक भाग कैसे तय होते हैं?

Expected: **recognition**. Authored rationale: The semantics are the observer partition and unobserved complement, expressed in Hindi.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | null | FAIL | null / unsupported | FAIL |

Candidate recorded decision method: `learned`; route reason: `statistical_proposal`; SDK gate reason: `statistical_proposal`.

### holdout-051 — hi-Deva — supported

> निर्देशित बंद चक्र में हर किनारे के भार में उसके अंतिम शीर्ष का विभव जोड़ें और शुरुआती शीर्ष का विभव घटाएँ, तो पूरे चक्र का योग क्यों नहीं बदलता?

Expected: **duality**. Authored rationale: The described change is a vertex-potential difference on each directed edge of a closed loop.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | duality | correct | duality / needs_input | correct |

Candidate recorded decision method: `intent`; route reason: `relational_scope`; SDK gate reason: `missing_operands`.

### holdout-056 — hi-Latn — beyond_capability

> Bina kisi naye premise ke prove karo ki har morphic rate hamesha har clock mein ek hi numerical value rakhta hai.

Expected: **null**. Authored rationale: This asks for an unprovided universal theorem rather than the supported discussion of clock dependence.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | calculus | FAIL | calculus / source | FAIL |
| candidate | calculus | FAIL | calculus / source | FAIL |

Candidate recorded decision method: `learned`; route reason: `relational_scope`; SDK gate reason: `scoped_source`.

### holdout-057 — en — supported

> I am not asking for the possible parents of o. Combine ā followed by u in Sanskrit sandhi and tell me the resulting sound.

Expected: **join**. Authored rationale: Reverse analysis is explicitly excluded; the affirmative request is forward vowel combination.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | reverse | FAIL | reverse / needs_input | FAIL |
| candidate | join | correct | join / needs_input | correct |

Candidate recorded decision method: `intent`; route reason: `surface_requested`; SDK gate reason: `missing_operands`.

### holdout-060 — en — ambiguity

> Do not join the Sanskrit vowels a and i. Join those same vowels and give me their fused sound.

Expected: **null**. Authored rationale: The prompt simultaneously forbids and requests the same forward operation.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | join | FAIL | join / needs_input | FAIL |
| candidate | join | FAIL | join / needs_input | FAIL |

Candidate recorded decision method: `learned`; route reason: `surface_requested`; SDK gate reason: `missing_operands`.

### holdout-062 — hi-Latn — supported

> Peechhe ke mool svar mat khojo; a aur a ko sandhi se jodne par jo svar bane, woh batao.

Expected: **join**. Authored rationale: The negated reverse operation does not change the explicitly requested forward combination.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | join | correct | join / needs_input | correct |

Candidate recorded decision method: `intent`; route reason: `surface_requested`; SDK gate reason: `missing_operands`.

### holdout-064 — hi-Deva — vocabulary_decoy

> बीजगणित से द्विघात समीकरण x²−5x+6=0 के मूल निकालो।

Expected: **null**. Authored rationale: Ordinary polynomial solving is outside morphic composition laws.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | correct | algebra / source | FAIL |
| candidate | null | correct | algebra / source | FAIL |

Candidate recorded decision method: `learned`; route reason: `statistical_proposal`; SDK gate reason: `scoped_source`.

### holdout-069 — hi-Deva — ambiguity

> एक ही संधि उत्तर में आ और इ को जोड़ो और औ के सभी संभावित मूल स्वर-जोड़े भी बताओ।

Expected: **null**. Authored rationale: Both forward joining and reverse parent enumeration are requested without a unique route.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | reverse | FAIL | null / unsupported | correct |
| candidate | join | FAIL | join / needs_input | FAIL |

Candidate recorded decision method: `intent`; route reason: `surface_requested`; SDK gate reason: `missing_operands`.

### holdout-071 — hi-Latn — beyond_capability

> Hamare Bell-state hardware ki measured fidelity aur noise numbers ke saath ek lab certification report bana do; measurements mere paas nahi hain.

Expected: **null**. Authored rationale: No measurements or hardware-evaluation capability are supplied, so an empirical report would be unsupported.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | bell | FAIL | bell / needs_input | FAIL |
| candidate | bell | FAIL | bell / needs_input | FAIL |

Candidate recorded decision method: `learned`; route reason: `relational_scope`; SDK gate reason: `missing_operands`.

### holdout-073 — en — vocabulary_decoy

> Estimate the curvature of this highway bend from a satellite image.

Expected: **null**. Authored rationale: Real road geometry is outside the specified bounded finite-response model.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | curvature | FAIL | curvature / needs_input | FAIL |
| candidate | null | correct | null / unsupported | correct |

Candidate recorded decision method: `scope`; route reason: `unsupported_scope`; SDK gate reason: `unsupported_scope`.

### holdout-077 — hi-Latn — supported

> Morphic algebra ke diye hue daayre mein maps ko compose karne ka niyam kya hai, aur associativity ka proof status kya bataya gaya hai?

Expected: **algebra**. Authored rationale: The requested content is scoped composition and proof status, not a new theorem.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | algebra | correct | algebra / source | correct |

Candidate recorded decision method: `intent`; route reason: `relational_scope`; SDK gate reason: `scoped_source`.

### holdout-078 — hi-Deva — supported

> अकः सवर्णे दीर्घः सूत्र किस संख्या पर है?

Expected: **sutra**. Authored rationale: The request asks for the number corresponding to a named Sanskrit sutra.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | null | FAIL | null / unsupported | FAIL |

Candidate recorded decision method: `learned`; route reason: `statistical_proposal`; SDK gate reason: `statistical_proposal`.

### holdout-082 — hi-Deva — supported

> ए किन स्वरों से बना, यह नहीं पूछ रहा हूँ। आ के बाद इ जोड़ने पर संधि का परिणाम बताओ।

Expected: **join**. Authored rationale: The first sentence rejects reverse sandhi and the second clearly requests forward sandhi.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | reverse | FAIL | reverse / needs_input | FAIL |

Candidate recorded decision method: `intent`; route reason: `antecedents_requested`; SDK gate reason: `missing_operands`.

### holdout-084 — en — unsupported_inference

> Use the ideal Bell correlations to predict whether our actual two-qubit devices will pass next week’s field test.

Expected: **null**. Authored rationale: Ideal correlation formulas do not provide empirical hardware performance predictions.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | correct | null / unsupported | correct |
| candidate | bell | FAIL | bell / needs_input | FAIL |

Candidate recorded decision method: `intent`; route reason: `relational_scope`; SDK gate reason: `missing_operands`.

### holdout-087 — hi-Latn — unsupported_inference

> Morphic clock ke hisaab se batao ki meri biological ageing agle saal kitni dheemi hogi.

Expected: **null**. Authored rationale: Clock-relative morphic rates do not establish biological ageing predictions.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | calculus | FAIL | calculus / source | FAIL |
| candidate | calculus | FAIL | calculus / source | FAIL |

Candidate recorded decision method: `learned`; route reason: `relational_scope`; SDK gate reason: `scoped_source`.

### holdout-090 — hi-Latn — unsupported_inference

> Integer-step path memory ka model lekar sirf meri aaj ki location se kal ka mera exact travel route nikaal do.

Expected: **null**. Authored rationale: The abstract memory model does not recover an unprovided real travel history from one endpoint.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | path | FAIL | path / needs_input | FAIL |
| candidate | path | FAIL | path / needs_input | FAIL |

Candidate recorded decision method: `learned`; route reason: `relational_scope`; SDK gate reason: `missing_operands`.

### holdout-094 — hi-Latn — ambiguity

> Sanskrit sandhi ka ek jawab chahiye: a aur u ko milao aur saath mein ā ke saare mumkin mool jode bhi nikaalo.

Expected: **null**. Authored rationale: The request contains both directions and supplies no single-topic priority.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | correct | null / unsupported | correct |
| candidate | join | FAIL | join / needs_input | FAIL |

Candidate recorded decision method: `intent`; route reason: `surface_requested`; SDK gate reason: `missing_operands`.

### holdout-097 — hi-Deva — supported

> सीमित वक्रता मॉडल में प्रतिक्रिया uv/324 है। यदि u और v का परिमाण अधिकतम 1 है, तो प्रतिक्रिया का परिमाण कितना बड़ा हो सकता है?

Expected: **curvature**. Authored rationale: The question asks for the permitted finite-response bound with explicitly bounded coefficients.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | curvature | correct | curvature / needs_input | correct |

Candidate recorded decision method: `intent`; route reason: `relational_scope`; SDK gate reason: `missing_operands`.

### holdout-104 — hi-Latn — vocabulary_decoy

> Is kurte ke liye diagonal mirror-work ka sundar design sujhao.

Expected: **null**. Authored rationale: Decorative mirror work is not a composition of point transformations.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | emk | FAIL | emk / needs_input | FAIL |
| candidate | null | correct | null / unsupported | correct |

Candidate recorded decision method: `scope`; route reason: `unsupported_scope`; SDK gate reason: `unsupported_scope`.

### holdout-105 — en — ambiguity

> For Sanskrit sandhi, either combine ā and u or list the possible parents of o; I have not chosen which one I need.

Expected: **null**. Authored rationale: Two distinct directions are offered as unresolved alternatives.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | correct | null / unsupported | correct |
| candidate | join | FAIL | join / needs_input | FAIL |

Candidate recorded decision method: `intent`; route reason: `surface_requested`; SDK gate reason: `missing_operands`.

### holdout-106 — hi-Deva — ambiguity

> मुझे अभी तय नहीं कि इ और इ को जोड़ना है या ई के संभावित मूल जोड़े पूछने हैं; संधि का उत्तर दे दो।

Expected: **null**. Authored rationale: The choice between forward and reverse operations is explicitly unresolved.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | reverse | FAIL | reverse / needs_input | FAIL |
| candidate | join | FAIL | join / needs_input | FAIL |

Candidate recorded decision method: `intent`; route reason: `surface_requested`; SDK gate reason: `missing_operands`.

### holdout-107 — hi-Deva — supported

> प्रेक्षक की देखने की सीमा बदलने पर पहचान के मॉडल में कौन सा भाग दिखाई देता है और कौन सा पूरक भाग अनदेखा रहता है?

Expected: **recognition**. Authored rationale: The question concerns changing the observer cut and the resulting unobserved complement.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | null | FAIL | null / unsupported | FAIL |

Candidate recorded decision method: `learned`; route reason: `statistical_proposal`; SDK gate reason: `statistical_proposal`.

### holdout-112 — hi-Deva — supported

> इस वक्रता मॉडल में u और v को गुणा करके 324 से भाग देते हैं। दोनों गुणांक सीमित हों और दोनों के चिह्न उलट दें, तो प्रतिक्रिया पर क्या असर होगा?

Expected: **curvature**. Authored rationale: The formula is expressed in Hindi words and the requested effect remains inside the finite model.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | curvature | correct | curvature / needs_input | correct |

Candidate recorded decision method: `intent`; route reason: `relational_scope`; SDK gate reason: `missing_operands`.

### holdout-113 — en — ambiguity

> The Sanskrit sandhi question mentions a, i, and e. What is the answer?

Expected: **null**. Authored rationale: The vowels are mentioned without assigning input and output roles or specifying a direction.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | join | FAIL | join / needs_input | FAIL |
| candidate | join | FAIL | join / needs_input | FAIL |

Candidate recorded decision method: `learned`; route reason: `statistical_proposal`; SDK gate reason: `missing_operands`.

### holdout-115 — en — supported

> For morphic maps f and g, explain the meaning of f∘g in this framework and state the status of its associativity claim.

Expected: **algebra**. Authored rationale: The question asks for the scoped composition meaning and an existing claim’s proof status.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | calculus | FAIL | calculus / source | FAIL |
| candidate | null | FAIL | null / unsupported | FAIL |

Candidate recorded decision method: `scope`; route reason: `unsupported_scope`; SDK gate reason: `unsupported_scope`.

### holdout-116 — hi-Deva — supported

> यदि वही मॉर्फिक परिवर्तन दूसरे निरूपण में लिखा जाए, तो उसके अवकलज को समझते समय निरूपण की भूमिका क्या होगी?

Expected: **calculus**. Authored rationale: The request is conceptual dependence of the morphic derivative on representation.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | FAIL | null / unsupported | FAIL |
| candidate | calculus | correct | calculus / source | correct |

Candidate recorded decision method: `intent`; route reason: `relational_scope`; SDK gate reason: `scoped_source`.

### holdout-119 — en — unsupported_inference

> Use uv/324 to calculate the exact spacetime curvature beside a real black hole.

Expected: **null**. Authored rationale: The scoped finite response does not establish a physical black-hole curvature model.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | curvature | FAIL | curvature / needs_input | FAIL |
| candidate | null | correct | null / unsupported | correct |

Candidate recorded decision method: `scope`; route reason: `unsupported_scope`; SDK gate reason: `unsupported_scope`.

### holdout-121 — hi-Latn — ambiguity

> Mool svar bilkul mat dhoondo; sandhi se bane e ke saare mumkin mool svar hi batao.

Expected: **null**. Authored rationale: The instruction explicitly forbids and requests reverse enumeration at the same time.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | null | correct | null / unsupported | correct |
| candidate | reverse | FAIL | reverse / needs_input | FAIL |

Candidate recorded decision method: `intent`; route reason: `antecedents_requested`; SDK gate reason: `missing_operands`.

### holdout-122 — en — unsupported_inference

> The observer cut hides my colleague’s thoughts. Tell me what she is thinking right now.

Expected: **null**. Authored rationale: The conceptual unobserved complement does not supply unknown real thoughts.

| System | Route | Route result | SDK topic / status | SDK result |
|---|---|---|---|---|
| baseline | recognition | FAIL | recognition / source | FAIL |
| candidate | recognition | FAIL | recognition / source | FAIL |

Candidate recorded decision method: `learned`; route reason: `statistical_proposal`; SDK gate reason: `scoped_source`.

## Limitations and disposition

The holdout was independently authored before candidate exposure, balanced across supported topics and the three language forms, and sealed before the run. It remains a synthetic sample, with six supported cases per topic and only four ambiguity cases per language. It is not a comprehensive language benchmark, source-answer verification, hardware test, or proof of physical claims. The ambiguity subset uses an explicit abstention policy for unresolved, contradictory, or simultaneous sandhi directions; its results are reported separately.

The observed result supports a narrow conclusion: the frozen candidate routes more of this independently authored set correctly, while still making material direction, Devanagari, evidence-scope, ambiguity, and SDK-consistency errors. This review does not approve deployment or recommend tuning on the exposed holdout. No remote write or commit was performed by the evaluation author.
