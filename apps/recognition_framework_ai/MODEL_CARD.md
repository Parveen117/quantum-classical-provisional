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

# Recognition Framework AI 0.3.0

A local, bilingual assistant for Pāṇini grammar, morphic mathematics and bounded quantum-circuit calculations. Its question classifier selects one of 11 research topics or declines the question. The runtime can retrieve a cited passage, ask for missing operands, or return a checked calculation with its source. The output language can be English or Hinglish. Training includes Roman Hindi and Devanagari. [Browser app and source](https://github.com/Parveen117/quantum-classical-provisional/tree/master/spaces/recognition-framework-ai)

The 0.3.0 assistant adds a separate offline term-weighted index of 724 passages from 18 selected public maths and physics source files. It provides commit-pinned excerpts and reviewed source-status answers covering zero as cut, physics routes, gravity validation, spacetime, RH, Yang–Mills and the atom-interferometer audit. The existing classifier weights were not retrained for this release; the corpus index is built from repository text at startup. This is not a generative model trained on every repository, and it cannot establish new mathematics or physical validation. [Corpus snapshot](https://github.com/Parveen117/quantum-classical-provisional/blob/master/spaces/recognition-framework-ai/theory-corpus.json) · [Source manifest](https://github.com/Parveen117/quantum-classical-provisional/blob/master/apps/recognition_framework_ai/theory_sources.json)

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

For Python topic classification, keep `model.json` and the accompanying `router.py` in one directory. Use Python 3.11 or later with NumPy. The score is the highest supported-topic score. The margin compares it with the strongest competing topic or the learned rejection score. These scores are uncalibrated.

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

## Evaluation

Both versions were scored on the same prompts. A correct count measures topic selection. The outside column counts questions on which the classifier declined to select a topic. All sets are project-authored. The two earlier sets informed development. The pilot set was committed separately before the new training inputs and weights were frozen. No prompt appears in more than one split.

| Question set | Old correct | 0.2.0 correct | Old outside declined | 0.2.0 outside declined |
| --- | ---: | ---: | ---: | ---: |
| Earlier fixed examples | 33/33 | 33/33 | 12/12 | 12/12 |
| Earlier conversational examples | 12/22 | 22/22 | 8/8 | 8/8 |
| Newly reserved pilot questions | 22/44 | 38/44 | 22/22 | 20/22 |

On the new pilot set, three supported questions were routed to the wrong topic and three were declined. A mountain-road question and a stock-ticker question were incorrectly proposed as supported topics. Both produced input guidance without executing a calculation. A source suggestion can still be irrelevant. For a customer pilot, measure completion of actual tasks and track wrongly suggested topics alongside the rate of unnecessary refusals. Customer accuracy and hardware speedup have not been established. [Pilot questions frozen before training](https://github.com/Parveen117/quantum-classical-provisional/blob/cc8d954f736bf9dc6dfa37a22eb1b74f8f9bab62/apps/recognition_framework_ai/pilot_check.json) · [Pilot decisions](pilot-evaluation.json) · [Earlier fixed](evaluation.json) · [Earlier conversational](conversation-evaluation.json)

The Sanskrit edition has 3,983 searchable records. The executable sandhi domain is two rules across 16 vowel pairs. The finite curvature predictor accepts 196 nonzero integer pairs. The closed-loop operator verifies the finite potential-difference identity on directed cycles. Scope and sources accompany the results. [Edition and attribution](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/research/panini_grammar/SOURCES.md) · [Project notice](https://github.com/Parveen117/quantum-classical-provisional/blob/128ef3b63cd52069ae7c32670a177f0276d424e1/PATENT_NOTICE.md)
