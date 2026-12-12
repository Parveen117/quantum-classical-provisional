"""Development regressions and compatibility gates, NOT an unseen evaluation.

These prompts are visible to implementers. Generalization evidence belongs in
the separately frozen evaluation, which this module never reads.
"""
from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unicodedata
from zipfile import ZipFile

import pytest


ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "apps/recognition_framework_ai"
SPACE = ROOT / "spaces/recognition-framework-ai"
BASELINE = ROOT / "baselines/recognition-framework-ai/0.2.0"
RELEASE_COMMIT = "403380b93de0cc6cc4e0a5d1e9534e6b4d71e34f"
BASELINE_MODEL_SHA256 = "1b5ef6c87a422b60a388ae7383915964b077db44c369dca34a91b0dd416e4db8"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def consumed_round_one():
    """Later candidates may use this exposed set only as development data."""
    path = APP / "evaluations/2026-12-08/holdout.json"
    assert sha256(path.read_bytes()).hexdigest() == "f48b404e540103a22560242226ba30149a8b70429b5240f77a5719140f408889"
    return [(row["question"], row["expected"]) for row in read_json(path)["cases"]]


# Authored development examples: these are regression contracts, not a test set
# whose wording is concealed from the people implementing the routing policy.
DEVELOPMENT_CASES = [
    ("Combine these Sanskrit vowels into one sound.", "join"),
    ("Combine the original vowels into one Sanskrit sound.", "join"),
    ("Which vowels combine to yield this Sanskrit sound?", "reverse"),
    ("Do swaron ko jodkar nateeja bataiye.", "join"),
    ("दो स्वरों को मिलाकर कौन सी ध्वनि बनेगी?", "join"),
    ("Given the final sound, which original vowels could have produced it?", "reverse"),
    ("Bani dhwani ke mool swar dhoondhne hain.", "reverse"),
    ("इस ध्वनि का विच्छेद करके मूल स्वर बताओ।", "reverse"),
    ("Do not split the Sanskrit vowels; join them.", "join"),
    ("Do not join the vowels; recover their source pairs.", "reverse"),
    ("स्वर जोड़ो मत, मूल स्वर वापस खोजो।", "reverse"),
    ("Mool swar nahi, vowels ko jodo.", "join"),
    ("Join and split the Sanskrit vowels.", None),
    ("Recover a fused sound and join its source vowels.", None),
    ("Bell state ke XX correlation ka relation samjhao.", "bell"),
    ("बेल अवस्था के मापों का संबंध बताइए।", "bell"),
    ("A Bell pair is mentioned in my share price prediction request.", None),
    ("इन बेल अवस्थाओं का शेयर बाजार भाव बताइए।", None),
    ("Use a photograph to determine response curvature.", None),
    ("प्रतिक्रिया की वक्रता तस्वीर से निकालो।", None),
    ("No stock prediction; explain Bell state correlations.", "bell"),
    ("Morphic calculus mein kis ghadi se dar padhte hain?", "calculus"),
    ("मॉर्फिक कलन में दर किस पैमाने से पढ़ते हैं?", "calculus"),
    ("Cycle ke vertex potential badalne par total kyun same hai?", "duality"),
    ("बंद चक्र में विभव बदलने पर योग?", "duality"),
    ("unrelated zxqv nonsense", None),
]


def test_frozen_release_artifacts_match_their_recorded_bytes():
    manifest = read_json(BASELINE / "manifest.json")
    assert manifest["commit"] == RELEASE_COMMIT
    assert manifest["version"] == "0.2.0"
    assert len(manifest["files"]) == 14
    for relative, record in manifest["files"].items():
        payload = (BASELINE / relative).read_bytes()
        assert len(payload) == record["bytes"], relative
        assert sha256(payload).hexdigest() == record["sha256"], relative
        git_blob = b"blob " + str(len(payload)).encode("ascii") + b"\0" + payload
        assert sha1(git_blob).hexdigest() == record["gitBlob"], relative
    model_bytes = (BASELINE / "spaces/recognition-framework-ai/model.json").read_bytes()
    assert sha256(model_bytes).hexdigest() == BASELINE_MODEL_SHA256
    pilot = read_json(BASELINE / "spaces/recognition-framework-ai/pilot-evaluation.json")
    assert (pilot["correct"], pilot["inDomain"], pilot["inDomainAbstained"]) == (38, 44, 3)
    assert (pilot["outsideAbstained"], pilot["outside"]) == (20, 22)


def test_previous_candidate_archive_retains_exact_inference_bytes():
    folder = ROOT / "baselines/recognition-framework-ai/0.2.1-dev.2"
    manifest = read_json(folder / "manifest.json")
    assert manifest["version"] == "0.2.1-dev.2"
    assert manifest["commit"] == "f15fb3f9a62ce3aba19312fa81ce1680274c0186"
    assert len(manifest["files"]) == 3
    for relative, record in manifest["files"].items():
        payload = (folder / relative).read_bytes()
        assert len(payload) == record["bytes"]
        assert sha256(payload).hexdigest() == record["sha256"]
        assert sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload).hexdigest() == record["gitBlob"]


def test_candidate_preserves_the_complete_statistical_fit_and_training_inputs():
    baseline = read_json(BASELINE / "spaces/recognition-framework-ai/model.json")
    candidate = read_json(SPACE / "model.json")
    assert candidate["version"] == "0.2.1-dev.3"
    assert "intentPolicy" in candidate["router"]
    for field, value in baseline["router"].items():
        assert candidate["router"][field] == value, field
    for field in ("sandhiModel", "curvatureModel", "sourcePins"):
        assert candidate[field] == baseline[field], field
    for filename in ("questions.json", "out_of_scope.json", "pilot_check.json",
                     "evaluation.json", "conversation_check.json"):
        assert (APP / filename).read_bytes() == (
            BASELINE / "apps/recognition_framework_ai" / filename
        ).read_bytes(), filename


def test_development_direction_scope_and_unicode_cases():
    from apps.recognition_framework_ai.router import predict

    model = read_json(SPACE / "model.json")["router"]
    for question, expected in DEVELOPMENT_CASES:
        assert predict(model, question)["topic"] == expected, question
    for question, expected in DEVELOPMENT_CASES:
        if not any("\u0900" <= c <= "\u097f" for c in question):
            continue
        plain = question.rstrip("?.!।")
        for ending in ("", ".", "?", "।"):
            for form in ("NFC", "NFD"):
                variant = unicodedata.normalize(form, plain + ending)
                assert predict(model, variant)["topic"] == expected, (form, variant)


def test_consumed_first_round_is_a_development_regression():
    from apps.recognition_framework_ai.router import predict

    model = read_json(SPACE / "model.json")["router"]
    for question, expected in consumed_round_one():
        assert predict(model, question)["topic"] == expected, question


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js required for Python/JS parity")
def test_python_and_javascript_routes_agree_on_development_cases():
    from apps.recognition_framework_ai.router import predict

    model = read_json(SPACE / "model.json")["router"]
    questions = [question for question, _ in DEVELOPMENT_CASES + consumed_round_one()]
    questions += [unicodedata.normalize("NFD", q.rstrip("?.!।") + "।")
                  for q, _ in DEVELOPMENT_CASES]
    javascript = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const context = vm.createContext({});
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), context);
const make = vm.runInContext('RecognitionRouting.makeRouter', context);
const model = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')).router;
const questions = JSON.parse(fs.readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(questions.map(make(model))));
"""
    completed = subprocess.run(
        ["node", "-e", javascript, str(APP / "routing.js"), str(SPACE / "model.json")],
        input=json.dumps(questions, ensure_ascii=False), text=True,
        capture_output=True, check=True, cwd=ROOT,
    )
    observed = json.loads(completed.stdout)
    assert len(observed) == len(questions)
    for question, actual in zip(questions, observed, strict=True):
        expected = predict(model, question)
        for key in ("topic", "candidateTopic", "decisionMethod", "reason", "intent"):
            assert actual[key] == expected[key], (question, key)
        for key in ("score", "margin", "knownFraction"):
            assert abs(actual[key] - expected[key]) < 0.000002, (question, key)


def test_downloaded_zip_inference_is_self_contained(tmp_path):
    from apps.recognition_framework_ai.export_model import export

    destination = tmp_path / "recognition-model.zip"
    export(destination)
    extracted = tmp_path / "isolated-export"
    with ZipFile(destination) as archive:
        archive.extractall(extracted)
    # -I removes inherited PYTHONPATH/current-directory imports. Only the
    # extracted package is explicitly admitted alongside installed libraries.
    script = r"""
import json
from pathlib import Path
import sys
folder = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(folder))
import router
assert Path(router.__file__).resolve() == folder / 'router.py'
model = json.loads((folder / 'model.json').read_text(encoding='utf-8'))
assert model['version'] == '0.2.1-dev.3'
cases = json.loads(sys.argv[2])
for text, expected in cases:
    assert router.predict(model['router'], text)['topic'] == expected, text
print(json.dumps({'isolatedInference': 'passed', 'cases': len(cases)}))
"""
    portable_cases = [DEVELOPMENT_CASES[i] for i in (0, 5, 6, 13, 14, 20)]
    completed = subprocess.run(
        [sys.executable, "-I", "-c", script, str(extracted),
         json.dumps(portable_cases, ensure_ascii=False)],
        cwd=tmp_path, env={key: value for key, value in os.environ.items() if key != "PYTHONPATH"},
        text=True, capture_output=True, check=True,
    )
    assert json.loads(completed.stdout) == {"isolatedInference": "passed", "cases": 6}


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js required for SDK compatibility")
def test_legacy_sdk_contract_and_computed_values():
    subprocess.run(["node", "tests/framework_ai_compatibility.cjs"], cwd=ROOT, check=True)


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js required for evidence fault injection")
def test_evidence_gate_corruption_controls():
    subprocess.run(["node", "tests/framework_ai_evidence.cjs"], cwd=ROOT, check=True)


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js required for natural operand execution")
def test_natural_operands_and_exact_sdk_values():
    subprocess.run(["node", "tests/framework_ai_operands.cjs", "--sdk"], cwd=ROOT, check=True)


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js required for request boundary controls")
def test_request_scope_and_corrupted_operand_extraction():
    subprocess.run(["node", "tests/framework_ai_request_gates.cjs"], cwd=ROOT, check=True)


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js required for finite scope controls")
def test_quantum_emk_and_source_goal_scope():
    subprocess.run(["node", "tests/framework_ai_scope_v3.cjs"], cwd=ROOT, check=True)
