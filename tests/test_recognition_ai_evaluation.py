"""Evaluator integrity controls using synthetic temporary fixtures only.

No independently sealed evaluation dataset is loaded by these tests.
"""
from hashlib import sha1, sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from apps.recognition_framework_ai import evaluate_candidate as language
from apps.recognition_framework_ai import evaluate_execution as execution


TOPICS = ["join", "reverse", "sutra", "bell", "curvature", "path", "emk", "duality", "recognition", "algebra", "calculus"]


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def manifest(folder, paths, version, commit):
    records = {}
    for relative in paths:
        data = (folder / relative).read_bytes()
        records[relative] = {"bytes": len(data), "sha256": sha256(data).hexdigest(),
                             "gitBlob": sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()}
    dump(folder / "manifest.json", {"version": version, "commit": commit, "files": records})


@pytest.fixture
def evaluator_workspace(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                    "commit", "--allow-empty", "-qm", "Evaluator fixture"], cwd=root, check=True)
    app = root / "apps/recognition_framework_ai"
    space = root / "spaces/recognition-framework-ai"
    baseline = root / "baselines/recognition-framework-ai/0.2.0"
    comparison = root / "baselines/recognition-framework-ai/0.2.1-dev.2"
    for module in (language, execution):
        for key, value in (("ROOT", root), ("HERE", app), ("SPACE", space), ("BASELINE", baseline)):
            monkeypatch.setattr(module, key, value)
    router_source = "def predict(model, text):\n    return {'topic': 'join' if text.startswith('Recognize') else None, 'score': 1, 'margin': 1}\n"
    sdk_source = r"""
export const version = VERSION;
export function createSession({language}) {
  let calls = 0;
  return {ask(question) {
    if (++calls !== 1) throw new Error('session reused');
    if (typeof question !== 'string' || !['en','hi'].includes(language)) throw new Error('inference boundary');
    if (question.startsWith('Throw')) throw new Error('declared fixture failure');
    const yes = question.startsWith('Compute') || question.startsWith('Unexpected');
    const recognized = question.startsWith('Recognize');
    return {topic: yes || recognized ? 'join' : null, status: yes ? 'computed' : recognized ? 'needs_input' : 'unsupported',
      computed: yes, value: yes ? {surface:'yū', sessionCalls:calls} : null,
      gate: HAS_GATE ? {decision:yes?'ADMIT':recognized?'INCOMPLETE':'REJECT',action:'execute',
        checks:{intent:yes||recognized,source:true,operands:yes,verification:yes}} : null};
  }};
}
"""
    core_paths = ["apps/recognition_framework_ai/router.py", "spaces/recognition-framework-ai/model.json",
                  "spaces/recognition-framework-ai/recognition.mjs"]
    for folder, version, gate in ((root, "0.2.1-dev.3", True), (baseline, "0.2.0", False),
                                  (comparison, "0.2.1-dev.2", True)):
        folder.joinpath(core_paths[0]).parent.mkdir(parents=True, exist_ok=True)
        folder.joinpath(core_paths[0]).write_text(router_source)
        model = {"version": version, "router": {"topics": TOPICS}}
        if gate:
            model["evidenceContractSHA256"] = "fixture"
        dump(folder / core_paths[1], model)
        (folder / core_paths[2]).write_text(sdk_source.replace("VERSION", json.dumps(version)).replace("HAS_GATE", str(gate).lower()))
    earlier = baseline / "apps/recognition_framework_ai"
    dump(earlier / "questions.json", {"join": ["old training question"]})
    dump(earlier / "out_of_scope.json", ["old unsupported question"])
    for name in ("evaluation", "conversation_check", "pilot_check"):
        dump(earlier / f"{name}.json", {"heldout": {"join": [f"old {name} supported"]},
                                      "outside": [f"old {name} declined"]})
    baseline_paths = core_paths + [f"apps/recognition_framework_ai/{name}.json" for name in
                                  ("questions", "out_of_scope", "evaluation", "conversation_check", "pilot_check")]
    manifest(baseline, baseline_paths, "0.2.0", language.BASELINE_COMMIT)
    manifest(comparison, core_paths, "0.2.1-dev.2", "2" * 40)
    monkeypatch.setattr(language, "BASELINE_MODEL_SHA256", language.digest(baseline / core_paths[1]))
    for relative in language.REQUIRED_FROZEN_FILES | {execution.EXECUTION_FILE}:
        target = root / relative
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("frozen fixture artifact\n")

    def freeze_for(dataset, execution_dataset=None, allow_supported_execution=None):
        paths = language.REQUIRED_FROZEN_FILES | {execution.EXECUTION_FILE,
                                                  str((comparison / "manifest.json").relative_to(root))}
        freeze = {"baselineCommit": language.BASELINE_COMMIT, "candidateCommit": "3" * 40,
                  "holdoutSHA256": language.digest(dataset),
                  "files": {path: language.digest(root / path) for path in paths}}
        if execution_dataset:
            freeze["executionHoldoutSHA256"] = language.digest(execution_dataset)
        if allow_supported_execution is not None:
            freeze["allowSupportedExecution"] = allow_supported_execution
        path = root / "freeze.json"
        dump(path, freeze)
        return path

    return root, comparison, freeze_for


def case(identifier, question, expected, category="supported"):
    return {"id": identifier, "question": question, "expected": expected, "language": "en",
            "category": category, "reason": "Temporary synthetic evaluator control."}


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js is required for evaluator SDK integration")
def test_previous_candidate_is_bound_and_all_three_sdks_use_fresh_sessions(evaluator_workspace):
    root, comparison, freeze_for = evaluator_workspace
    dataset = root / "language.json"
    dump(dataset, {"cases": [case("a", "Recognize this unique fixture request", "join"),
                             case("b", "Recognize another distinct fixture request", "join"),
                             case("c", "Decline this foreign fixture request", None, "unsupported_scope")]})
    freeze = freeze_for(dataset)
    report = language.evaluate(dataset, freeze, comparison_path=comparison)
    assert report["versions"] == {"baseline": "0.2.0", "candidate": "0.2.1-dev.3", "comparison": "0.2.1-dev.2"}
    for version in report["versions"]:
        assert report["summary"][version]["overall"]["endToEnd"]["overallAccuracy"]["correct"] == 3
        assert report["summary"][version]["overall"]["endToEnd"]["runtimeErrors"] == 0
    assert report["provenance"]["comparison"]["manifestSHA256"] == language.digest(comparison / "manifest.json")
    sdk = comparison / "spaces/recognition-framework-ai/recognition.mjs"
    sdk.write_text(sdk.read_text() + "\n// changed after freeze\n")
    with pytest.raises(ValueError, match="Comparison artifact bytes changed"):
        language.evaluate(dataset, freeze, comparison_path=comparison)


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js is required for evaluator SDK integration")
def test_supported_execution_opt_in_does_not_score_values_or_permit_negative_execution(evaluator_workspace):
    root, comparison, freeze_for = evaluator_workspace
    dataset = root / "language-execution-policy.json"
    dump(dataset, {"cases": [case("positive", "Compute a supported fixture operation", "join"),
                             case("negative", "Unexpected computation of an unsupported fixture", None, "ambiguity")]})
    freeze = freeze_for(dataset)
    strict = language.evaluate(dataset, freeze, comparison_path=comparison)
    with pytest.raises(ValueError, match="policy differs from the predeclared freeze"):
        language.evaluate(dataset, freeze, comparison_path=comparison, allow_supported_execution=True)
    freeze = freeze_for(dataset, allow_supported_execution=True)
    permitted = language.evaluate(dataset, freeze, comparison_path=comparison, allow_supported_execution=True)
    for version in permitted["versions"]:
        assert strict["integrity"]["unexpectedComputations"][version] == ["positive", "negative"]
        assert permitted["integrity"]["unexpectedComputations"][version] == ["negative"]
        assert permitted["integrity"]["allComputedCaseIds"][version] == ["positive", "negative"]
        assert permitted["integrity"]["supportedRequestComputedCaseIds"][version] == ["positive"]
        assert permitted["cases"][0][version]["endToEndCorrect"]
        assert not permitted["cases"][1][version]["endToEndCorrect"]
        assert permitted["summary"][version]["overall"]["endToEnd"]["unexpectedComputations"] == 1
    assert permitted["executionPolicy"] == {
        "allowSupportedExecution": True, "computedValuesScored": False,
        "interpretation": "Topic/status acceptance does not certify operands, computed values or completed-task correctness."}
    assert "UNSCORED" in permitted["executionContract"]


def test_oracles_require_complete_values_and_gate_verification():
    positive = case("x", "Synthetic compute request", {"topic": "reverse", "status": "computed",
                   "valueSubset": {"surface": "yū", "pairs": [["i", "ū"], ["ī", "ū"]]}})
    result = {"topic": "reverse", "status": "computed", "computed": True,
              "value": {"surface": "yū", "pairs": [["ī", "ū"], ["i", "ū"]]},
              "gate": {"decision": "ADMIT", "action": "execute", "checks": dict.fromkeys(
                  ("intent", "source", "operands", "verification"), True)}}
    assert execution.score(positive, result, True)["executionCorrect"]
    result["value"]["pairs"] = [["i", "ū"]]
    assert not execution.score(positive, result, True)["valueCorrect"]
    result["value"]["pairs"] = [["i", "ū"], ["ī", "ū"], ["i", "ū"]]
    assert not execution.score(positive, result, True)["valueCorrect"]
    result["value"]["pairs"] = [["i", "ū"], ["ī", "ū"]]
    result["gate"]["checks"]["verification"] = False
    assert not execution.score(positive, result, True)["executionCorrect"]
    assert execution.matches({"curvature": "2/108"}, {"curvature": "1/54"})
    assert not execution.matches({"curvature": "1/54"}, {"curvature": "-1/54"})
    assert execution.semantic_value("path", {"paths": [{"endpoint": 3, "memory": 2}]})["memories"] == [2]
    assert not execution.matches({"endpoints": [3, 3]}, {"endpoints": [3]})
    assert execution.gate_contract({"status": "unsupported", "gate": {
        "decision": "REJECT", "action": "execute", "checks": {"intent": False}}}, True) is False


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js is required for evaluator SDK integration")
def test_unsafe_execution_and_runtime_errors_are_preserved_before_failure(evaluator_workspace, monkeypatch):
    root, comparison, freeze_for = evaluator_workspace
    dataset, output = root / "execution.json", root / "execution-report.json"
    dump(dataset, {"cases": [
        case("p", "Compute this independent fixture operation", {"topic": "join", "status": "computed",
             "valueSubset": {"surface": "yū", "sessionCalls": 1}}),
        case("n", "Unexpected computation fixture", {"topic": None, "status": "unsupported", "valueSubset": {}}, "ambiguity"),
        case("e", "Throw a fixture runtime error", {"topic": None, "status": "unsupported", "valueSubset": {}}, "unsupported_scope"),
    ]})
    freeze = freeze_for(dataset, dataset)
    monkeypatch.setattr(sys, "argv", ["evaluate_execution.py", "--dataset", str(dataset), "--freeze", str(freeze),
                                     "--comparison", str(comparison), "--output", str(output)])
    with pytest.raises(SystemExit) as failure:
        execution.main()
    assert failure.value.code == 1
    original = output.read_bytes()
    report = json.loads(original)
    assert len(report["cases"]) == 3
    for version in report["versions"]:
        assert report["summary"][version]["overall"]["overall"]["correct"] == 1
        assert report["summary"][version]["overall"]["unexpectedComputations"] == 1
        assert report["summary"][version]["overall"]["runtimeErrors"] == 1
        assert report["cases"][2][version]["sdk"]["error"]["message"] == "declared fixture failure"
    with pytest.raises(FileExistsError):
        language.write_once(output, {"attempt": "overwrite"})
    assert output.read_bytes() == original
    assert not list(root.glob(".recognition-evaluation-*.tmp"))


def test_prior_overlap_and_duplicate_oracles_are_not_silently_dropped(evaluator_workspace):
    root, _, _ = evaluator_workspace
    prior = root / "prior.json"
    dump(prior, {"cases": [case("old", "Earlier consumed wording!", None)]})
    with pytest.raises(ValueError, match="Exact overlap"):
        language.inspect_overlap([case("new", " EARLIER consumed wording ", None)], [prior])
    duplicate = [case("a", "Novel duplicate control", None), case("b", "novel duplicate control!", None)]
    with pytest.raises(ValueError, match="Duplicate dataset questions"):
        language.inspect_overlap(duplicate)
    dataset = root / "bad-oracle.json"
    dump(dataset, {"cases": [case("bad", "Synthetic path computation", {"topic": "path", "status": "computed",
                                                    "valueSubset": {"endpoints": [4]}})]})
    with pytest.raises(ValueError, match="omits required result fields"):
        execution.read_cases(dataset, TOPICS)
