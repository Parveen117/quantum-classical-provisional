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

# Recognition Framework AI

Recognition Framework AI is a small research assistant for the Recognition Kernel Framework. Its learned question classifier routes English and Hinglish questions to 11 topics. The downloadable model contains the classifier weights, two four-qubit phase-model checkpoints, and the source revisions. The assistant runs Pāṇini vowel sandhi, checks morphic path memory, computes EMK operation order, and simulates selected quantum circuits on a CPU. [Executable assistant and source](https://github.com/Parveen117/quantum-classical-provisional/tree/1d4453c6bebacfb99b45823801d48af0593c0a59/spaces/recognition-framework-ai)

## Run the question classifier

Download `router.py` and `model.json` into the same directory. Use Python 3.11 or later with NumPy installed. A prediction returns a topic, the highest model score and its lead over the next topic. A null topic means that the classifier declined to route the question. Scores are uncalibrated.

```python
import json
from pathlib import Path
from router import predict

weights = json.loads(Path("model.json").read_text(encoding="utf-8"))
print(predict(weights["router"], "Bell pair ke gates kaun se hain")["topic"])
# bell
```

The browser assistant also accepts typed operands. Ask `path 1,2 vs 3` to see why the endpoint is 3 for both paths while the retained memories are 2 and 0. Ask `i + ū` and follow with `iska ulta?` to explore which pairs yield the previous result. Each answer links to its calculation or manuscript.

## Training and model contents

The question router was fitted from scratch on 88 project-authored examples, eight per topic. It uses word and character-trigram features, inverse document frequencies, and ridge regression. Its 11 weight vectors apply to 1,134 features. Its acceptance rule considers the score, separation from the next topic, and how many input words were seen in training. The sandhi phase model was fitted on four short-vowel pairs with labels from the reversible grammar circuit. The curvature phase model comes from the calculator's earlier training. The others are explicit calculations or sourced explanatory text. [Training prompts, trainer and evidence cards](https://github.com/Parveen117/quantum-classical-provisional/tree/1d4453c6bebacfb99b45823801d48af0593c0a59/apps/recognition_framework_ai)

## Evaluation

Both checks below evaluate the classifier alone. Typed commands and conversations with remembered inputs are separate application features. All prompts are published. Both samples were authored within this project.

| Question set | In-scope topics correct | In-scope declined | Off-topic questions declined |
| --- | ---: | ---: | ---: |
| Fixed held-out set with wording close to the training topics | 33 / 33 | 0 | 12 / 12 |
| Additional conversational questions written after the weights were published | 12 / 22 | 10 | 8 / 8 |

The second check exposed sensitivity to phrasing. The frozen model could identify a question about two journeys sharing an endpoint in English. It declined a colloquial Hindi question about remembering two routes to the same place. No weight or threshold was changed for this check. [Fixed cases](evaluation.json) · [Conversational cases and individual decisions](conversation-evaluation.json)

The Sanskrit index contains 3,983 searchable root-text records. The executable sandhi slice covers two rules and 16 vowel pairs. The quantum circuits in this release are ideal simulations. The two small language tests do not establish general conversational accuracy, hardware performance or quantum advantage. The training and evaluation cover selected research topics and commands.

## Source and rights

The repository records the source of each mathematical operator and its scope. The Sanskrit index in the companion app credits the electronic root text prepared by Nīleśh Bodas / ashtadhyayi.com. [Edition](https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/research/panini_grammar/SOURCES.md) · [Project patent notice](https://github.com/Parveen117/quantum-classical-provisional/blob/128ef3b63cd52069ae7c32670a177f0276d424e1/PATENT_NOTICE.md)
