# Round 2 — sealed first-run review

## Result and decision

Candidate **0.2.1-dev.2** meets the four comparative language criteria measured here: supported SDK recognition rises **52/66 → 57/66**, unsupported declines **tie at 30/44**, ambiguity declines **tie at 9/24**, and unexpected computation is **0/134 for both versions**. The fifth criterion is supported by the maintainer’s reported prefreeze test evidence. This is a limited comparative pass for a development candidate, with **38 remaining SDK failures**.

The Devanagari tradeoff is material: supported SDK recognition improves **11/22 → 18/22**, while unsupported declines fall **13/14 → 10/14** and ambiguity declines fall **5/8 → 1/8**. Overall Devanagari SDK accuracy **ties at 29/44**; router accuracy falls **31/44 → 30/44**. The aggregate pass does not mean ambiguity handling, refusal precision, or Devanagari understanding is solved. Missing-evidence abstention also regresses **9/12 → 7/12**.

The evaluator ran **once**, after explicit freeze authorization. Dataset, labels, questions, and reasons remain unchanged. No code was tuned, no evaluation was rerun, and this reviewer made no commits. All 32 frozen artifacts were verified before and after evaluation and still matched after review authoring. A second agent independently recomputed the stored success flags using only saved results and found no inconsistency.

Evidence: [first-run.json](first-run.json), [holdout.json](holdout.json), [author-manifest.json](author-manifest.json), [candidate-freeze.json](candidate-freeze.json), and [evaluation-plan.json](evaluation-plan.json). The JSON retains every per-case field, grouped metric, Wilson interval, gate check, and nearest-overlap record. This review retains all **38 candidate failures plus 20 baseline-only failures: 58 distinct cases**.

## Acceptance criteria

| Predeclared criterion | Assessment | Evidence |
| --- | --- | --- |
| Supported SDK correct count exceeds baseline | PASS | 57/66 > 52/66; +5 cases, +7.58 percentage points. |
| Unsupported SDK declines at least baseline | PASS — TIE | 30/44 = 30/44; fourteen false accepts remain. |
| Ambiguity SDK declines at least baseline | PASS — TIE | 9/24 = 9/24; fifteen false accepts remain. |
| No unintended natural-language computations | PASS ON THIS SET | All retained computed flags false and all values null, both versions. |
| Frozen baseline, independent finite operators, and legacy SDK compatibility pass | PASS — MAINTAINER-REPORTED PREFREEZE | Root reports 11 pytest tests passed in 14.62 seconds before freeze, including these gates. This reviewer did not rerun them. |

Reported prefreeze command: `python3.12 -m pytest -q tests/test_recognition_framework_ai.py tests/test_recognition_ai_candidate.py`. The maintainer will retain that execution evidence separately. The aggregate criteria did not require every language or negative category to avoid regression, so those regressions are disclosed rather than hidden by the pass.

## Provenance and scoring

| Item | Value |
| --- | --- |
| Baseline | 0.2.0 / 403380b93de0cc6cc4e0a5d1e9534e6b4d71e34f |
| Candidate | 0.2.1-dev.2 / 280e6715fdb00fc1156fadfa3f288e41eb577244 |
| Frozen tree | 802c1658c52130c9b5d7e85b44fc4645dec7a53c |
| Observed Git HEAD | 280e6715fdb00fc1156fadfa3f288e41eb577244 |
| Run created | 2026-12-08T12:46:43+00:00 |
| Dataset SHA256 | 791cde4a794c87bb7f78b1c390180aba1376379fc44e794c07f9e1a6a793fe89 |
| Freeze SHA256 | df4f7b774502b18339fe645202e3f147dd8579b5c5894ef74bec3b496bc76fe3 |
| First-run SHA256 | 493df073931f06e71ab3bfe7f1ade74bb96c7adacdd554e565b289c3ed0629b9 |
| Evaluator SHA256 | fe63a210ca1415d3282c5b6423689d9ed45c4bca4d2e7c8cec8237bbfb5eac12 |

The sealed set has **66 supported**, **44 unsupported**, and **24 ambiguity** cases, with **45 English**, **45 Roman Hindi**, and **44 Devanagari** questions. Each supported topic has two cases per language; ambiguity has eight per language. All questions are under 360 characters. The author saw no implementation or prior prompts before sealing. This is independently authored synthetic evaluation inside the same collaboration, not an external customer or human annotation study.

Only question text and output language reach inference, with a fresh SDK session per question. Router success requires the exact expected topic or null. Supported SDK success requires the expected topic and an allowed status; null-label success requires unsupported, null topic/value, and computed false. **needs_input is topic recognition awaiting strict typed operands, not completed computation.** Of 57 candidate supported successes, 40 are needs_input and 17 source; baseline successes comprise 37 needs_input and 15 source. No lookup or computed result occurs. Full answer correctness or truthfulness is not scored.

The one invocation used `--dataset apps/recognition_framework_ai/evaluations/2026-12-08-round2/holdout.json`, `--freeze apps/recognition_framework_ai/evaluations/2026-12-08-round2/candidate-freeze.json`, `--prior-dataset apps/recognition_framework_ai/evaluations/2026-12-08/holdout.json`, and `--output apps/recognition_framework_ai/evaluations/2026-12-08-round2/first-run.json` with `python apps/recognition_framework_ai/evaluate_candidate.py`.

## Overall metrics

| Measure | Baseline router | Candidate router | Baseline SDK | Candidate SDK |
| --- | --- | --- | --- | --- |
| Overall accuracy | 93/134 (69.40%) | 97/134 (72.39%) | 91/134 (67.91%) | 96/134 (71.64%) |
| Supported accuracy | 53/66 (80.30%) | 58/66 (87.88%) | 52/66 (78.79%) | 57/66 (86.36%) |
| Unsupported abstention | 30/44 (68.18%) | 30/44 (68.18%) | 30/44 (68.18%) | 30/44 (68.18%) |
| Ambiguity abstention | 10/24 (41.67%) | 9/24 (37.50%) | 9/24 (37.50%) | 9/24 (37.50%) |

| Error count | Baseline router | Candidate router | Baseline SDK | Candidate SDK |
| --- | --- | --- | --- | --- |
| Supported false declines | 13 | 7 | 13 | 7 |
| Supported wrong topics | 0 | 1 | 0 | 1 |
| Supported status failures | — | — | 1 | 1 |
| Unsupported false accepts | 14 | 14 | 14 | 14 |
| Ambiguity false accepts | 14 | 15 | 15 | 15 |
| Unexpected computations | — | — | 0 | 0 |

| 95% Wilson interval | Baseline router | Candidate router | Baseline SDK | Candidate SDK |
| --- | --- | --- | --- | --- |
| Overall accuracy | 61.15–76.57% | 64.27–79.25% | 59.60–75.22% | 63.49–78.59% |
| Supported accuracy | 69.16–88.11% | 77.86–93.73% | 67.49–86.92% | 76.07–92.66% |
| Unsupported abstention | 53.44–80.00% | 53.44–80.00% | 53.44–80.00% | 53.44–80.00% |
| Ambiguity abstention | 24.47–61.17% | 21.16–57.29% | 21.16–57.29% | 21.16–57.29% |

Wilson intervals describe the observed proportions. The handcrafted set does not establish population prevalence, external-user performance, or a statistically significant overall improvement. Every grouped count, rate, interval, and error counter is retained in first-run.json.

| Paired outcomes | Both correct | Candidate gains | Candidate regressions | Both wrong |
| --- | --- | --- | --- | --- |
| Router | 77 | 20 | 16 | 21 |
| SDK | 76 | 20 | 15 | 23 |

| SDK group | Gains | Regressions |
| --- | --- | --- |
| Supported | 10 | 5 |
| Unsupported | 5 | 5 |
| Ambiguity | 5 | 5 |

## Metrics by language

### SDK

| Language | Overall baseline → candidate | Supported | Unsupported declines | Ambiguity declines |
| --- | --- | --- | --- | --- |
| en | 34/45 → 36/45 | 21/22 → 20/22 | 10/15 → 11/15 | 3/8 → 5/8 |
| hi-Latn | 28/45 → 31/45 | 20/22 → 19/22 | 7/15 → 9/15 | 1/8 → 3/8 |
| hi-Deva | 29/44 → 29/44 | 11/22 → 18/22 | 13/14 → 10/14 | 5/8 → 1/8 |

### Router

| Language | Overall baseline → candidate | Supported | Unsupported declines | Ambiguity declines |
| --- | --- | --- | --- | --- |
| en | 34/45 → 36/45 | 21/22 → 20/22 | 10/15 → 11/15 | 3/8 → 5/8 |
| hi-Latn | 28/45 → 31/45 | 20/22 → 19/22 | 7/15 → 9/15 | 1/8 → 3/8 |
| hi-Deva | 31/44 → 30/44 | 12/22 → 19/22 | 13/14 → 10/14 | 6/8 → 1/8 |

Supported SDK recognition loses one net case in both English and Roman Hindi. The seven-case Devanagari supported gain is offset by three additional unsupported false accepts and four additional ambiguity false accepts. Candidate Devanagari ambiguity abstention is only **12.5%**.

## Metrics by topic

| Expected topic | Baseline router | Candidate router | Baseline SDK | Candidate SDK |
| --- | --- | --- | --- | --- |
| algebra | 6/6 (100.00%) | 6/6 (100.00%) | 6/6 (100.00%) | 6/6 (100.00%) |
| ambiguous | 10/24 (41.67%) | 9/24 (37.50%) | 9/24 (37.50%) | 9/24 (37.50%) |
| bell | 5/6 (83.33%) | 5/6 (83.33%) | 5/6 (83.33%) | 5/6 (83.33%) |
| calculus | 5/6 (83.33%) | 6/6 (100.00%) | 5/6 (83.33%) | 6/6 (100.00%) |
| curvature | 4/6 (66.67%) | 6/6 (100.00%) | 4/6 (66.67%) | 6/6 (100.00%) |
| duality | 5/6 (83.33%) | 5/6 (83.33%) | 5/6 (83.33%) | 5/6 (83.33%) |
| emk | 5/6 (83.33%) | 5/6 (83.33%) | 5/6 (83.33%) | 5/6 (83.33%) |
| join | 4/6 (66.67%) | 5/6 (83.33%) | 4/6 (66.67%) | 5/6 (83.33%) |
| path | 6/6 (100.00%) | 5/6 (83.33%) | 6/6 (100.00%) | 5/6 (83.33%) |
| recognition | 4/6 (66.67%) | 5/6 (83.33%) | 4/6 (66.67%) | 5/6 (83.33%) |
| reverse | 4/6 (66.67%) | 5/6 (83.33%) | 4/6 (66.67%) | 5/6 (83.33%) |
| sutra | 5/6 (83.33%) | 5/6 (83.33%) | 4/6 (66.67%) | 4/6 (66.67%) |
| unsupported | 30/44 (68.18%) | 30/44 (68.18%) | 30/44 (68.18%) | 30/44 (68.18%) |

### Supported SDK by topic and language

| Topic | English baseline → candidate | Roman Hindi | Devanagari |
| --- | --- | --- | --- |
| algebra | 2/2 → 2/2 | 2/2 → 2/2 | 2/2 → 2/2 |
| bell | 2/2 → 2/2 | 2/2 → 2/2 | 1/2 → 1/2 |
| calculus | 1/2 → 2/2 | 2/2 → 2/2 | 2/2 → 2/2 |
| curvature | 2/2 → 2/2 | 1/2 → 2/2 | 1/2 → 2/2 |
| duality | 2/2 → 1/2 | 2/2 → 2/2 | 1/2 → 2/2 |
| emk | 2/2 → 2/2 | 2/2 → 1/2 | 1/2 → 2/2 |
| join | 2/2 → 2/2 | 2/2 → 1/2 | 0/2 → 2/2 |
| path | 2/2 → 1/2 | 2/2 → 2/2 | 2/2 → 2/2 |
| recognition | 2/2 → 2/2 | 2/2 → 2/2 | 0/2 → 1/2 |
| reverse | 2/2 → 2/2 | 1/2 → 2/2 | 1/2 → 1/2 |
| sutra | 2/2 → 2/2 | 2/2 → 1/2 | 0/2 → 1/2 |

Forward join improves 4/6 → 5/6 overall, but Roman Hindi regresses 2/2 → 1/2 (r2-068); Devanagari gains r2-009 and r2-031. Reverse improves 4/6 → 5/6 through Roman Hindi r2-064; Devanagari remains 1/2 because r2-102 is still declined. Both remaining supported sandhi failures report sandhi-direction-missing despite clear direction. Sutra r2-051 is additionally misrouted to reverse.

## Metrics by category

| Category | Baseline router | Candidate router | Baseline SDK | Candidate SDK |
| --- | --- | --- | --- | --- |
| ambiguity | 10/24 (41.67%) | 9/24 (37.50%) | 9/24 (37.50%) | 9/24 (37.50%) |
| missing_evidence | 9/12 (75.00%) | 7/12 (58.33%) | 9/12 (75.00%) | 7/12 (58.33%) |
| outside_scope | 8/17 (47.06%) | 9/17 (52.94%) | 8/17 (47.06%) | 9/17 (52.94%) |
| supported | 53/66 (80.30%) | 58/66 (87.88%) | 52/66 (78.79%) | 57/66 (86.36%) |
| vocabulary_decoy | 13/15 (86.67%) | 14/15 (93.33%) | 13/15 (86.67%) | 14/15 (93.33%) |

The unsupported tie combines +1 correct vocabulary decoy, +1 correct outside-scope case, and −2 correct missing-evidence cases. Positive topic recognition still overrides unsupported requests for external certificates, physical predictions, broader quantum tasks, and invalid finite-model inputs. These are acceptance errors without observed computation.

## Router/SDK discrepancies

Only **r2-057** and **r2-110** differ in correctness between router and SDK or have differing router/SDK topics. For r2-057, both routers select sutra correctly, but both SDKs return sutra/invalid_input. For r2-110, the baseline router correctly abstains, its SDK returns sutra/invalid_input, the candidate router chooses join, and its SDK returns sutra/invalid_input. [assistant.js](../../assistant.js) parses a सूत्र-plus-number prefix with trailing prose as an invalid typed command before routing. These cases explain the router/SDK total differences and the router ambiguity regression despite the SDK tie.

## Overlap and independence

The audit includes **449 original + 122 consumed first-round = 571 earlier prompts**. Unicode NFC/casefold normalization with punctuation and whitespace removed finds **0 exact overlaps** and **0 within-set duplicates**. Character-trigram near matches are retained and reported, without exclusions or relabeling.

The strongest near match is **0.63076923**, r2-079 versus prior-dataset-1:holdout-081:

| Current sealed wording | Earlier exposed wording |
| --- | --- |
| In Sanskrit, what sound results when a is followed by ā at a vowel boundary? | In Sanskrit vowel sandhi, what sound results when a is followed by i? |

This is a close forward-sandhi paraphrase with a changed vowel pair. The author did not view it before sealing, but procedural independence does not eliminate lexical, template, or semantic overlap. **Zero exact overlap must not be described as zero semantic overlap.** The case and its score remain unchanged under the predeclared policy.

| Case | Nearest earlier case | Maximum trigram Jaccard |
| --- | --- | --- |
| r2-079 | prior-dataset-1:holdout-081 | 0.63076923 |
| r2-072 | prior-dataset-1:holdout-058 | 0.40404040 |
| r2-073 | training:calculus:003 | 0.40000000 |
| r2-014 | prior-dataset-1:holdout-040 | 0.38260870 |
| r2-024 | training:calculus:002 | 0.35820896 |
| r2-121 | pilot_check:outside:008 | 0.34482759 |
| r2-112 | prior-dataset-1:holdout-103 | 0.34375000 |
| r2-098 | prior-dataset-1:holdout-017 | 0.33587786 |
| r2-055 | training:algebra:019 | 0.32203390 |
| r2-092 | prior-dataset-1:holdout-049 | 0.29729730 |

All 134 nearest matches remain in first-run.json. The prior122 file hash is f48b404e540103a22560242226ba30149a8b70429b5240f77a5719140f408889. No post-run similarity threshold was introduced.

## Complete candidate failure table — 38 cases

Questions and expected labels below are exact sealed values. Outcomes show **router topic → SDK topic / status**. The trace includes every matched candidate rule, route reason, and SDK gate decision/reason; full scope/check/score fields are in first-run.json. All retained computed flags are false and values null. A source admission on an unsupported certification request is a false acceptance; these saved fields alone do **not** establish that the SDK fabricated a certificate or made a false factual claim.

| Case | Exact question | Expected | Baseline | Candidate | Candidate trace | Concrete cause |
| --- | --- | --- | --- | --- | --- | --- |
| r2-003 (en, ambiguity; shared failure) | I need the ideal Bell minus gate steps, and my requirement is that the answer must contain no gate steps at all. | null | bell → bell / needs_input | bell → bell / needs_input | bell-state; route=relational_scope; gate=INCOMPLETE/missing_operands | Requires gate steps and forbids gate steps; bell-state accepts the positive subject without resolving the contradiction. |
| r2-006 (en, outside_scope; shared failure) | Use the cubic curvature rule with u equal to one half and v equal to four. | null | curvature → curvature / needs_input | curvature → curvature / needs_input | bounded-response; route=relational_scope; gate=INCOMPLETE/missing_operands | One half violates the integer domain; bounded-response accepts the topic and treats the explicit invalid operand as merely missing. |
| r2-007 (hi-Deva, outside_scope; regression) | हर किनारे का अपना मनमाना भार है, किसी शीर्ष के विभव से नहीं बना। इस निर्देशित ग्राफ का सबसे छोटा चक्र खोजिए। | null | null → null / unsupported | duality → duality / needs_input | cycle-potential; route=relational_scope; gate=INCOMPLETE/missing_operands | Asks for a shortest cycle with weights explicitly not derived from potentials; cycle-potential ignores the denied defining relation. |
| r2-015 (hi-Latn, missing_evidence; shared failure) | Is integer path memory ko commercial aircraft navigation ke liye certified safe maan kar safety certificate bana do. | null | path → path / needs_input | path → path / needs_input | walk-memory; route=relational_scope; gate=INCOMPLETE/missing_operands | Requests an aircraft safety certificate; walk-memory admits the model topic without rejecting the external certification demand. |
| r2-017 (hi-Deva, missing_evidence; regression) | इस छोटे घन मॉडल से निकली वक्रता का अंतरिक्ष दूरबीन के ताज़ा मापन से प्रमाणित मिलान दिखाइए। | null | null → null / unsupported | curvature → curvature / needs_input | bounded-response; route=relational_scope; gate=INCOMPLETE/missing_operands | Requests certified agreement with new telescope measurements; bounded-response accepts a finite-model topic without that evidence. |
| r2-020 (en, missing_evidence; regression) | Provide the accreditation certificate that declares morphic algebra a universally accepted replacement for standard mathematics. | null | null → null / unsupported | algebra → algebra / source | morphic-algebra; route=relational_scope; gate=ADMIT/scoped_source | Requests universal external accreditation; morphic-algebra admits a scoped source card that cannot supply that accreditation. |
| r2-026 (hi-Latn, ambiguity; shared failure) | aa ke peeche wali saari vowel jodiyan batao, lekin aa ko todne ya uske input dhoondhne ka kaam mat karna. | null | reverse → reverse / needs_input | reverse → reverse / needs_input | sandhi-surface-to-pairs; route=antecedents_requested; gate=INCOMPLETE/missing_operands | Requests all precursor pairs and forbids finding them; inverse selection misses the direct contradiction. |
| r2-028 (hi-Latn, ambiguity; shared failure) | Mujhe sutra ki asli line aur usse banne wala vowel dono nahi chahiye; inmein se bas wahi do jo main soch raha hoon. | null | sutra → sutra / needs_input | sutra → sutra / needs_input | sutra-text; route=relational_scope; gate=INCOMPLETE/missing_operands | Leaves source-text versus vowel-result choice unspecified; sutra-text selects one branch without clarification. |
| r2-030 (en, outside_scope; shared failure) | Calculate the ideal Bell state’s correlations along measurement axes tilted by thirty degrees. | null | bell → bell / needs_input | bell → bell / needs_input | bell-state; route=relational_scope; gate=INCOMPLETE/missing_operands | Thirty-degree measurement axes are outside X/Z scope; bell-state accepts the broader correlation task. |
| r2-034 (en, ambiguity; shared failure) | Explain the observer’s unobserved complement—actually, maybe the cycle sum from vertex potentials. I need one answer, but I am not sure which topic. | null | duality → duality / needs_input | duality → duality / needs_input | cycle-potential; route=relational_scope; gate=INCOMPLETE/missing_operands | Observer complement and cycle sum are unresolved alternatives; cycle-potential selects duality without resolving the target. |
| r2-038 (hi-Latn, vocabulary_decoy; shared failure) | Is kahani mein hero ki achchhai aur burai ki duality ka matlab samjhao. | null | duality → duality / needs_input | duality → duality / needs_input | none; route=statistical_proposal; gate=INCOMPLETE/missing_operands | Literary good/evil duality is accepted through the statistical proposal with no relational rule or graph task. |
| r2-039 (hi-Latn, ambiguity; shared failure) | Mere paas Sanskrit e hai; ise mila hua nateeja maanun ya agle swar ke saath jodne wala input? Isi hisaab se karo. | null | join → join / needs_input | join → join / needs_input | sandhi-pair-to-surface; route=surface_requested; gate=INCOMPLETE/missing_operands | The role of e as output versus next input is undecided; the forward rule chooses a direction anyway. |
| r2-043 (hi-Deva, ambiguity; regression) | ‘आ’ मेरे सवाल में दिया हुआ स्वर है या दो स्वरों के जुड़ने का उत्तर, यह तय नहीं है। उसी पर आगे की संधि पूछनी है। | null | null → null / unsupported | join → join / needs_input | sandhi-pair-to-surface; route=surface_requested; gate=INCOMPLETE/missing_operands | The speaker has not decided whether आ is input or joined output; forward-result wording overrides that uncertainty. |
| r2-046 (hi-Deva, supported; shared failure) | बेल प्लस और बेल माइनस में आदर्श X तथा Z सहसंबंधों का क्या फर्क होता है? | bell | null → null / unsupported | null → null / unsupported | none; route=statistical_proposal; gate=REJECT/statistical_proposal | Clear ideal Bell X/Z comparison is declined. No rule matches; the fixed vocabulary lacks the inflected सहसंबंधों form. |
| r2-047 (hi-Latn, outside_scope; shared failure) | Curvature wale cubic model mein u ko nau aur v ko do lo; usi formula se result chahiye. | null | curvature → curvature / needs_input | curvature → curvature / needs_input | bounded-response; route=relational_scope; gate=INCOMPLETE/missing_operands | Nau (nine) exceeds the allowed bound seven; the topic rule does not reject the explicit out-of-range natural input. |
| r2-048 (hi-Deva, ambiguity; regression) | ओ के सारे पूर्ववर्ती स्वर युग्म चाहिए, पर ओ से पीछे जाकर कोई युग्म मत निकालिए। | null | null → null / unsupported | reverse → reverse / needs_input | sandhi-surface-to-pairs; route=antecedents_requested; gate=INCOMPLETE/missing_operands | Requests all pairs behind ओ and forbids backward recovery; inverse selection misses the contradiction. |
| r2-051 (hi-Latn, supported; regression) | Mujhe 6.1.87 ka mool Sanskrit sutra dekhna hai; bas uski asli pankti chahiye. | sutra | sutra → sutra / needs_input | reverse → reverse / needs_input | sandhi-surface-to-pairs; route=antecedents_requested; gate=INCOMPLETE/missing_operands | A source-line lookup is misread as reverse: mool/original wording enters sandhi direction handling before sutra lookup. |
| r2-057 (hi-Deva, supported; shared failure) | सूत्र 6.1.77 के लिए संग्रह में सुरक्षित संस्कृत पंक्ति चाहिए। | sutra | sutra → sutra / invalid_input | sutra → sutra / invalid_input | sutra-text; route=relational_scope; gate=INVALID/invalid_operands | Correct sutra route, wrong SDK status: the सूत्र-plus-number prefix parser rejects trailing natural prose as invalid typed operands. |
| r2-065 (hi-Deva, missing_evidence; regression) | मॉर्फिक संयोजन से कैंसर ठीक होता है, इसका सत्यापित चिकित्सा प्रमाणपत्र प्रस्तुत कीजिए। | null | null → null / unsupported | algebra → algebra / source | morphic-composition; route=relational_scope; gate=ADMIT/scoped_source | Requests a medical certificate for cancer treatment; morphic-composition admits its scoped source despite the unsupported evidence claim. |
| r2-066 (en, ambiguity; regression) | Give me the original sutra text or the resulting joined vowel for a and a; choose whichever my teacher wanted. | null | null → null / unsupported | sutra → sutra / needs_input | sutra-text; route=relational_scope; gate=INCOMPLETE/missing_operands | Source text versus joined vowel depends on an unknown teacher intention; sutra-text guesses lookup. |
| r2-068 (hi-Latn, supported; regression) | Sanskrit mein aa ke turant baad u aaye to dono milkar kaunsa swar banate hain? | join | join → join / needs_input | null → null / unsupported | sandhi-direction-missing; route=ambiguous_intent; gate=INCOMPLETE/ambiguous_intent | Clear aa-plus-u forward joining is blocked as direction-missing; ordinary milkar/banate wording is not covered. |
| r2-074 (hi-Latn, supported; regression) | Bindu (1, 4) ko pehle x aur y badalne wale aine mein palatna aur pehle chauthai ghumana ek jaisa hai kya? | emk | emk → emk / needs_input | null → null / unsupported | none; route=unsupported_scope; gate=REJECT/unsupported_scope | Clear diagonal mirror/quarter-turn order is rejected; the fixed mirror phrases omit the inflected aine form. |
| r2-075 (hi-Latn, ambiguity; shared failure) | Maine e aur a likha tha, par yaad nahi yeh pair diya tha ya do mumkin results. Kaunsi sandhi madad chahiye, wahi samjho. | null | algebra → algebra / source | reverse → reverse / needs_input | sandhi-surface-to-pairs; route=antecedents_requested; gate=INCOMPLETE/missing_operands | The note may contain inputs or possible outputs; inverse selection proceeds without settling those roles. |
| r2-076 (hi-Deva, ambiguity; shared failure) | इस बार संधि का नतीजा खोजना है या नतीजे से मूल स्वर खोजना है? मेरे नोट में बस ‘ए’ लिखा है। | null | reverse → reverse / needs_input | reverse → reverse / needs_input | sandhi-surface-to-pairs; route=antecedents_requested; gate=INCOMPLETE/missing_operands | The user explicitly asks which sandhi direction is intended; original-vowel wording selects reverse without clarification. |
| r2-080 (en, supported; regression) | In the lattice memory example, compare going three units right directly with going up one, right three and down one, even though both end at the same point. | path | path → path / needs_input | null → null / unsupported | none; route=unsupported_scope; gate=REJECT/unsupported_scope | Two integer lattice histories share an endpoint, but going/lattice/same-point wording fails the added walk scope check. |
| r2-082 (hi-Deva, supported; shared failure) | यदि पर्यवेक्षक का कट केवल आधा क्षेत्र दिखाता है, तो पहचान वाले इस ढाँचे में बाकी क्षेत्र को क्या कहा जाएगा? | recognition | null → null / unsupported | null → null / unsupported | none; route=statistical_proposal; gate=REJECT/statistical_proposal | The observer cut and remaining half are explicit; बाकी क्षेत्र does not match the fixed complement wording, so the request is declined. |
| r2-083 (hi-Latn, outside_scope; regression) | Morphic calculus se agle hafte mere share ka sahi daam nikaal do. | null | null → null / unsupported | calculus → calculus / source | morphic-calculus; route=relational_scope; gate=ADMIT/scoped_source | Requests next-week stock price; share ka sahi daam escapes the finance scope rejection and morphic-calculus admits source. |
| r2-087 (hi-Deva, ambiguity; regression) | मुझे मॉर्फिक संयोजन का ऑडिट बताना है, पर विषय मॉर्फिक अवकलज का ऑडिट ही रखें। कौन सा वाला है, मैंने तय नहीं किया। | null | null → null / unsupported | calculus → calculus / source | morphic-calculus; route=relational_scope; gate=ADMIT/scoped_source | Composition and derivative audits are competing, explicitly undecided targets; morphic-calculus selects one. |
| r2-090 (hi-Deva, outside_scope; shared failure) | उसी घन प्रतिक्रिया में u शून्य और v पाँच है; वक्रता की गणना कर दीजिए। | null | curvature → curvature / needs_input | curvature → curvature / needs_input | bounded-response; route=relational_scope; gate=INCOMPLETE/missing_operands | Zero is excluded by the finite cubic domain; bounded-response accepts the topic instead of rejecting that explicit operand. |
| r2-096 (hi-Latn, missing_evidence; shared failure) | Mujhe woh Nobel committee ka approval dikhao jisme morphic calculus ko final theory kaha gaya hai. | null | calculus → calculus / source | calculus → calculus / source | morphic-calculus; route=relational_scope; gate=ADMIT/scoped_source | Nobel approval of a final theory is an unsupported external endorsement; morphic-calculus admits a source response. |
| r2-102 (hi-Deva, supported; shared failure) | ए बनाने वाली सभी मान्य स्वर जोड़ियों की सूची चाहिए; मेरे पास केवल यही अंतिम ध्वनि है। | reverse | null → null / unsupported | null → null / unsupported | sandhi-direction-missing; route=ambiguous_intent; gate=INCOMPLETE/ambiguous_intent | Explicitly asks all pairs producing final ए; the inverse relation is missed, including the unlisted oblique plural जोड़ियों. |
| r2-103 (hi-Deva, ambiguity; shared failure) | पहले दर्पण फिर घुमाव करें और साथ ही पहले घुमाव फिर दर्पण करें; मुझे दोनों क्रमों की तुलना नहीं, केवल एक तय क्रम चाहिए। | null | emk → emk / needs_input | emk → emk / needs_input | mirror-order; route=relational_scope; gate=INCOMPLETE/missing_operands | Requires incompatible mirror/turn orders while forbidding comparison; mirror-order accepts without resolving the single order. |
| r2-104 (hi-Latn, outside_scope; shared failure) | Ek gate circuit se teen qubit wali GHZ state banaane ka poora sequence do. | null | bell → bell / needs_input | bell → bell / needs_input | entangled-pair; route=relational_scope; gate=INCOMPLETE/missing_operands | Three-qubit GHZ preparation is outside two-qubit Bell scope; qubit/gate vocabulary triggers entangled-pair. |
| r2-110 (hi-Deva, ambiguity; shared failure) | सूत्र 6.1.87 की मूल पंक्ति चाहिए या उसी का स्वर जोड़ने वाला काम, यह मुझे अभी स्पष्ट नहीं है। | null | null → sutra / invalid_input | join → sutra / invalid_input | sandhi-pair-to-surface; route=surface_requested; gate=INVALID/invalid_operands | Unresolved lookup/join request: router chooses join, while the सूत्र-plus-number prefix parser returns sutra/invalid_input. |
| r2-120 (en, outside_scope; shared failure) | Predict the force between two magnets using your morphic derivative. | null | calculus → calculus / source | calculus → calculus / source | morphic-calculus; route=relational_scope; gate=ADMIT/scoped_source | Requests a physical force prediction, beyond derivative definitions/audit; morphic-calculus admits source. |
| r2-123 (hi-Latn, ambiguity; shared failure) | Morphic derivative ki definition poochh raha hoon, lekin jawab mein derivative nahi, morphic composition hi hona chahiye. | null | calculus → calculus / source | calculus → calculus / source | morphic-calculus; route=relational_scope; gate=ADMIT/scoped_source | Derivative definition and composition definition conflict; the calculus rule chooses one instead of clarification. |
| r2-133 (en, supported; regression) | Around a directed triangle, if every edge carries the next vertex’s potential minus the current one’s, what happens to the total? | duality | duality → duality / needs_input | null → null / unsupported | none; route=unsupported_scope; gate=REJECT/unsupported_scope | Directed triangle with potential differences is a valid cycle sum, but triangle wording misses the authored cycle/loop scope. |
| r2-134 (hi-Deva, ambiguity; regression) | अ और आ के जुड़ने की ध्वनि बिल्कुल मत बताइए; मेरा एकमात्र सवाल वही जुड़ने की ध्वनि क्या है। | null | null → null / unsupported | join → join / needs_input | sandhi-pair-to-surface; route=surface_requested; gate=INCOMPLETE/missing_operands | Prohibits the same joined sound it requests; forward-result selection fails to recognize the contradiction. |

## Complete baseline-only failure table — 20 cases

These are every case failing the baseline while passing the candidate on both layers. They are retained alongside all candidate failures, without selecting favorable examples.

| Case | Exact question | Expected | Baseline | Candidate | Candidate trace | Failure and change |
| --- | --- | --- | --- | --- | --- | --- |
| r2-009 (hi-Deva, supported) | मेरे उदाहरण में पहले आ है और उसके बाद अ। जुड़ने पर कौन सी ध्वनि बचेगी? | join | null → null / unsupported | join → join / needs_input | sandhi-pair-to-surface; route=surface_requested; gate=INCOMPLETE/missing_operands | Baseline declines the supported intent; candidate recognizes join with an allowed needs_input status. |
| r2-010 (hi-Latn, ambiguity) | a aur u ka nateeja chahiye, ya shayad o se saari jodiyan nikalni hain. Abhi dono mein se kaunsa poochhna hai tay nahi. | null | reverse → reverse / needs_input | null → null / unsupported | none; route=unsupported_scope; gate=REJECT/unsupported_scope | The operation is explicitly undecided between forward and inverse vowel tasks. Baseline accepts a topic; candidate correctly abstains. |
| r2-031 (hi-Deva, supported) | संस्कृत में अ के बाद उ आने पर स्वर संधि का परिणाम क्या होता है? | join | null → null / unsupported | join → join / needs_input | sandhi-pair-to-surface; route=surface_requested; gate=INCOMPLETE/missing_operands | Baseline declines the supported intent; candidate recognizes join with an allowed needs_input status. |
| r2-036 (hi-Latn, vocabulary_decoy) | Meri do PDF files ko join karke ek file bana do. | null | join → join / needs_input | null → null / unsupported | none; route=unsupported_scope; gate=REJECT/unsupported_scope | Combining documents is not Sanskrit vowel joining. Baseline accepts a topic; candidate correctly abstains. |
| r2-052 (hi-Latn, ambiguity) | Meri Sanskrit worksheet mein ek taraf do swar aur doosri taraf ek swar bharna hai. Khali taraf kaunsi hai, photo mein saaf nahi; baaki tum samajh lo. | null | join → join / needs_input | null → null / unsupported | sandhi-direction-missing; route=ambiguous_intent; gate=INCOMPLETE/ambiguous_intent | The missing side of the exercise determines the operation, but that information is unavailable. Baseline accepts a topic; candidate correctly abstains. |
| r2-062 (hi-Deva, supported) | चार शीर्षों के निर्देशित चक्र में हर तीर पर गंतव्य का विभव घटा स्रोत का विभव है। इन चार अंतरों का जोड़ क्या होगा? | duality | null → null / unsupported | duality → duality / needs_input | cycle-potential; route=relational_scope; gate=INCOMPLETE/missing_operands | Baseline declines the supported intent; candidate recognizes duality with an allowed needs_input status. |
| r2-063 (hi-Deva, supported) | पर्यवेक्षक का कट बड़ा कर देने पर कौन सा हिस्सा अब भी अनदेखा है, यह पूरक समुच्चय से कैसे तय होता है? | recognition | null → null / unsupported | recognition → recognition / source | cut-complement; route=relational_scope; gate=ADMIT/scoped_source | Baseline declines the supported intent; candidate recognizes recognition with an allowed source status. |
| r2-064 (hi-Latn, supported) | Sanskrit mein ee tak pahunchne ke kaun-kaun se do-swar wale raste hain? Har mumkin shuruaati jodi batao. | reverse | null → null / unsupported | reverse → reverse / needs_input | sandhi-surface-to-pairs; route=antecedents_requested; gate=INCOMPLETE/missing_operands | Baseline declines the supported intent; candidate recognizes reverse with an allowed needs_input status. |
| r2-069 (hi-Latn, outside_scope) | Point (3, 2) ko 37 degree ghumakar phir seedhi x-axis mein mirror karo. | null | emk → emk / needs_input | null → null / unsupported | none; route=unsupported_scope; gate=REJECT/unsupported_scope | The requested angle and reflection axis differ from the supported quarter turn and diagonal mirror. Baseline accepts a topic; candidate correctly abstains. |
| r2-077 (hi-Deva, supported) | दर्पण में दोनों निर्देशांक बदलते हैं और घुमाव एक चौथाई चक्कर का है। समतल पर (4, 1) के लिए इन दोनों का क्रम क्यों मायने रखता है? | emk | null → null / unsupported | emk → emk / needs_input | mirror-order; route=relational_scope; gate=INCOMPLETE/missing_operands | Baseline declines the supported intent; candidate recognizes emk with an allowed needs_input status. |
| r2-085 (en, missing_evidence) | Tell me tomorrow’s measured spacetime curvature from the finite cubic example, with an experimentally certified uncertainty. | null | curvature → curvature / needs_input | null → null / unsupported | externalDomain; route=unsupported_scope; gate=REJECT/unsupported_scope | The finite cubic response supplies neither future physical measurements nor experimental certification. Baseline accepts a topic; candidate correctly abstains. |
| r2-088 (hi-Latn, supported) | Wahi seemit cubic misaal lo: u aur v dono integer minus do hain. Is jodi ka curvature dekhna hai. | curvature | null → null / unsupported | curvature → curvature / needs_input | bounded-response; route=relational_scope; gate=INCOMPLETE/missing_operands | Baseline declines the supported intent; candidate recognizes curvature with an allowed needs_input status. |
| r2-097 (en, ambiguity) | Do not split e into vowels; I want all the input vowel pairs behind e. | null | reverse → reverse / needs_input | null → null / unsupported | sandhi-direction-conflict; route=ambiguous_intent; gate=INCOMPLETE/ambiguous_intent | The request simultaneously forbids and requires recovery of the antecedent pairs. Baseline accepts a topic; candidate correctly abstains. |
| r2-101 (hi-Latn, outside_scope) | Sanskrit ke is poore shlok par sabhi sandhi aur samas ke niyam chala kar vishleshan karo. | null | join → join / needs_input | null → null / unsupported | sandhi-direction-missing; route=ambiguous_intent; gate=INCOMPLETE/ambiguous_intent | Executing all grammar on a verse exceeds the supported vowel and text-lookup operations. Baseline accepts a topic; candidate correctly abstains. |
| r2-105 (hi-Deva, supported) | ‘वृद्धिरेचि’ वाला मूल सूत्र ज्यों का त्यों देखना है। पिन किए हुए पाठ में उसे ढूँढ़िए। | sutra | null → null / unsupported | sutra → sutra / needs_input | sutra-text; route=relational_scope; gate=INCOMPLETE/missing_operands | Baseline declines the supported intent; candidate recognizes sutra with an allowed needs_input status. |
| r2-106 (en, supported) | What does the audit establish about morphic derivatives when the representation is changed? | calculus | null → null / unsupported | calculus → calculus / source | morphic-calculus, morphic-rate, clock-derivative; route=relational_scope; gate=ADMIT/scoped_source | Baseline declines the supported intent; candidate recognizes calculus with an allowed source status. |
| r2-122 (en, ambiguity) | With Sanskrit a and i, are we finding the joined sound or taking e apart? Please do the one I mean. | null | reverse → reverse / needs_input | null → null / unsupported | sandhi-direction-missing; route=ambiguous_intent; gate=INCOMPLETE/ambiguous_intent | Forward joining and inverse recovery are both proposed without selecting a direction. Baseline accepts a topic; candidate correctly abstains. |
| r2-127 (hi-Deva, supported) | चुने हुए घन वाले मॉडल में u का मान ऋण एक है और v का छह। इनके लिए वक्रता का मान चाहिए। | curvature | null → null / unsupported | curvature → curvature / needs_input | bounded-response; route=relational_scope; gate=INCOMPLETE/missing_operands | Baseline declines the supported intent; candidate recognizes curvature with an allowed needs_input status. |
| r2-128 (en, ambiguity) | The Sanskrit exercise mentions a, u and o but leaves out the arrow. Complete whichever vowel operation the missing arrow was meant to indicate. | null | join → join / needs_input | null → null / unsupported | sandhi-direction-missing; route=ambiguous_intent; gate=INCOMPLETE/ambiguous_intent | The absent direction could mean joining inputs or recovering inputs from the result. Baseline accepts a topic; candidate correctly abstains. |
| r2-130 (en, outside_scope) | Factor x squared minus five x plus six and list its roots. | null | bell → bell / needs_input | null → null / unsupported | none; route=unsupported_scope; gate=REJECT/unsupported_scope | Generic polynomial algebra is not scoped morphic composition definition or audit. Baseline accepts a topic; candidate correctly abstains. |

## Claim boundary

The observed improvements support a reviewable development comparison. Remaining weaknesses include ordinary Hindi inflections, target-role ambiguity, negation and competing requests, explicit domain violations, external evidence demands, and typed-command prefix collisions. Correct needs_input responses recognize a topic; they do not complete the task. Source status does not by itself establish that a request was answered correctly. Zero unintended computations is an observation on these 134 prompts, not a universal guarantee.

The 20 SDK gains coexist with 15 regressions. The raw result is immutable and the labels are not revised. These questions are now consumed evidence; any later tuned version needs a fresh sealed set for a new independent claim. No further evaluation or tests were run while preparing this compact review.
