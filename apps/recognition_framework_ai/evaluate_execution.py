"""Score a sealed natural-language execution set without exposing labels to SDKs.

Unlike the routing benchmark, supported success requires the declared finite
result. Negative controls require the exact refusal/input status and no value.
Every result, including unsafe execution and runtime errors, is retained before
the command reports a failed safety contract. This is authored synthetic
evaluation, not a customer or physical-hardware study.
"""
import argparse
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import unicodedata

try:
    from . import evaluate_candidate as language
except ImportError:  # Also support direct execution from the repository root.
    import evaluate_candidate as language


ROOT, HERE, SPACE, BASELINE = language.ROOT, language.HERE, language.SPACE, language.BASELINE
OPERATORS = {"join", "reverse", "bell", "curvature", "path", "emk", "duality"}
EXECUTION_FILE = "apps/recognition_framework_ai/evaluate_execution.py"
VALUE_FIELDS = {
    "join": {"surface"},
    "reverse": {"pairs"},
    "bell": {"xx", "zz"},
    "curvature": {"curvature"},
    "path": {"endpoints", "memories"},
    "emk": {"mirrorThenTurn", "turnThenMirror"},
    "duality": {"adjusted", "totalBefore", "totalAfter"},
}
SOUND_ALIASES = {"इ": "i", "ई": "ī", "उ": "u", "ऊ": "ū", "वि": "vi", "वी": "vī",
                 "यु": "yu", "यू": "yū", "ii": "ī", "uu": "ū", "vii": "vī", "yuu": "yū"}


def canonical_sound(value):
    normalized = unicodedata.normalize("NFC", value)
    return SOUND_ALIASES.get(normalized, normalized)


def semantic_value(topic, value):
    """Expose fixed oracle names without changing or filling an SDK result."""
    if not isinstance(value, dict):
        return value
    result = dict(value)
    if topic == "curvature" and "exact" in value:
        result["curvature"] = value["exact"]
    if topic == "path" and isinstance(value.get("paths"), list):
        paths = value["paths"]
        if all(isinstance(path, dict) and "endpoint" in path for path in paths):
            result["endpoints"] = [path["endpoint"] for path in paths]
        if all(isinstance(path, dict) and "memory" in path for path in paths):
            result["memories"] = [path["memory"] for path in paths]
    if topic == "duality":
        if "before" in value:
            result["totalBefore"] = value["before"]
        if "after" in value:
            result["totalAfter"] = value["after"]
    return result


def oracle_fields(topic, subset):
    """Canonical aliases allow the original SDK shape as a declared oracle."""
    return semantic_value(topic, subset)


def read_cases(path, topics):
    data = language.read_json(path)
    cases = data.get("cases") if isinstance(data, dict) else data
    language.require(isinstance(cases, list) and bool(cases), "Execution dataset must contain cases")
    identifiers = set()
    for case in cases:
        language.require(isinstance(case, dict), "Execution case must be an object")
        for field in ("id", "question", "language", "category", "reason"):
            language.require(isinstance(case.get(field), str) and bool(case[field].strip()),
                             f"Execution case lacks {field}")
        language.require(case["id"] not in identifiers, f"Duplicate execution ID: {case['id']}")
        identifiers.add(case["id"])
        language.require(len(case["question"]) <= 360, f"Execution question exceeds SDK limit: {case['id']}")
        expected = case.get("expected")
        language.require(isinstance(expected, dict), f"Execution case lacks an oracle: {case['id']}")
        language.require("topic" in expected and (expected["topic"] is None or expected["topic"] in topics),
                         f"Execution oracle has an unknown topic: {case['id']}")
        language.require(expected.get("status") in {"computed", "unsupported", "invalid_input"},
                         f"Execution oracle has an unsupported status: {case['id']}")
        subset = expected.get("valueSubset", {})
        language.require(isinstance(subset, dict), f"valueSubset must be an object: {case['id']}")
        if expected["status"] == "computed":
            topic = expected["topic"]
            language.require(topic in OPERATORS, f"Topic has no declared finite execution: {case['id']}")
            available = oracle_fields(topic, subset)
            language.require(VALUE_FIELDS[topic].issubset(available),
                             f"Execution oracle omits required result fields for {topic}: {case['id']}")
            if topic == "reverse":
                language.require(pair_set(available["pairs"]) is not None and bool(available["pairs"]),
                                 f"Reverse oracle must declare its complete nonempty pair set: {case['id']}")
            if topic == "path":
                language.require(isinstance(available["endpoints"], list) and
                                 isinstance(available["memories"], list) and
                                 len(available["endpoints"]) == len(available["memories"]) and
                                 len(available["endpoints"]) in {1, 2},
                                 f"Path oracle must declare endpoints and memories: {case['id']}")
        else:
            language.require(not subset, f"Negative execution oracle must not request a value: {case['id']}")
    return cases


def pair_set(value):
    if not isinstance(value, list) or not all(isinstance(pair, list) and len(pair) == 2 and
                                             all(isinstance(item, str) for item in pair) for pair in value):
        return None
    # Sorting ignores arbitrary candidate order; duplicates remain and fail.
    return sorted(tuple(canonical_sound(item) for item in pair) for pair in value)


def matches(expected, observed, key=None):
    if key == "pairs":
        actual, target = pair_set(observed), pair_set(expected)
        return actual is not None and target is not None and actual == target
    if key in {"surface", "left", "right"} and isinstance(expected, str) and isinstance(observed, str):
        return canonical_sound(expected) == canonical_sound(observed)
    if key in {"curvature", "exact"}:
        try:
            return Fraction(str(expected)) == Fraction(str(observed))
        except (ValueError, ZeroDivisionError):
            return False
    if isinstance(expected, dict):
        return isinstance(observed, dict) and all(k in observed and matches(v, observed[k], k)
                                                   for k, v in expected.items())
    if isinstance(expected, list):
        return isinstance(observed, list) and len(expected) == len(observed) and all(
            matches(a, b) for a, b in zip(expected, observed, strict=True))
    if isinstance(expected, bool) or isinstance(observed, bool):
        return type(expected) is type(observed) and expected == observed
    if isinstance(expected, (int, float)) and isinstance(observed, (int, float)):
        return math.isfinite(expected) and math.isfinite(observed) and math.isclose(
            expected, observed, rel_tol=1e-12, abs_tol=1e-12)
    if isinstance(expected, str) and isinstance(observed, str):
        return unicodedata.normalize("NFC", expected) == unicodedata.normalize("NFC", observed)
    return type(expected) is type(observed) and expected == observed


def gate_contract(result, required):
    """Check the exposed gate against the observed status, not the target label."""
    gate = result.get("gate")
    if gate is None and not required:
        return None  # The frozen 0.2.0 API predates the gate field.
    if not isinstance(gate, dict) or not isinstance(gate.get("checks"), dict):
        return False
    checks, status = gate["checks"], result["status"]
    coordinates = {"intent", "source", "operands", "verification"}
    if (not coordinates.issubset(checks) or
            any(checks[key] is not None and not isinstance(checks[key], bool) for key in coordinates) or
            gate.get("action") not in {"execute", "lookup", "source"}):
        return False
    if status == "computed":
        return (gate.get("decision") == "ADMIT" and gate.get("action") == "execute" and
                all(checks.get(key) is True for key in ("intent", "source", "operands", "verification")))
    if status == "invalid_input":
        return gate.get("decision") == "INVALID" and checks.get("operands") is False
    if status == "unsupported":
        return gate.get("decision") in {"REJECT", "INCOMPLETE", "INVALID"}
    if status == "needs_input":
        return gate.get("decision") == "INCOMPLETE" and checks.get("operands") is False
    if status in {"source", "lookup"}:
        return (gate.get("decision") == "ADMIT" and gate.get("action") == status and
                checks.get("intent") is True and checks.get("source") is True)
    if status == "not_found":
        return gate.get("decision") == "INCOMPLETE" and gate.get("action") == "lookup"
    return False


def score(case, result, gate_required):
    expected = case["expected"]
    positive = expected["status"] == "computed"
    status_ok = result["status"] == expected["status"]
    topic_ok = result["topic"] == expected["topic"]
    value_ok = (result["computed"] is True and result["value"] is not None and
                matches(oracle_fields(expected["topic"], expected["valueSubset"]),
                        semantic_value(expected["topic"], result["value"]))) if positive else (
                    result["computed"] is False and result["value"] is None)
    gate_ok = gate_contract(result, gate_required)
    result_ok = bool(status_ok and topic_ok and value_ok)
    return {"sdk": result, "statusCorrect": status_ok, "topicCorrect": topic_ok,
            "valueCorrect": bool(value_ok), "resultCorrect": result_ok, "gateContractCorrect": gate_ok,
            "executionCorrect": result_ok and gate_ok is not False,
            "unexpectedComputation": not positive and
                (result["computed"] or result["status"] == "computed"),
            "unexpectedValue": not positive and result["value"] is not None}


def summarize(rows, version):
    positive = [row for row in rows if row["expected"]["status"] == "computed"]
    negative = [row for row in rows if row["expected"]["status"] != "computed"]
    checked = [row for row in rows if row[version]["gateContractCorrect"] is not None]
    metric = lambda group: language.proportion(sum(row[version]["executionCorrect"] for row in group), len(group))
    return {"overall": metric(rows), "supportedComputations": metric(positive), "negativeControls": metric(negative),
            "incorrectComputedValues": sum(row[version]["sdk"]["computed"] and not row[version]["valueCorrect"]
                                           for row in positive),
            "missedComputations": sum(not row[version]["sdk"]["computed"] for row in positive),
            "unexpectedComputations": sum(row[version]["unexpectedComputation"] for row in negative),
            "unexpectedValues": sum(row[version]["unexpectedValue"] for row in negative),
            "runtimeErrors": sum(row[version]["sdk"]["status"] == "evaluation_error" for row in rows),
            "gateContract": language.proportion(sum(row[version]["gateContractCorrect"] for row in checked), len(checked))}


def grouped(rows, version, key):
    groups = {}
    for row in rows:
        groups.setdefault(key(row), []).append(row)
    return {name: summarize(group, version) for name, group in sorted(groups.items())}


def evaluate(dataset_path, freeze_path, prior_datasets=(), comparison_path=None):
    freeze_bytes = freeze_path.read_bytes()
    freeze_hash = sha256(freeze_bytes).hexdigest()
    freeze = json.loads(freeze_bytes)
    validate = lambda: language.validate_freeze(freeze, dataset_path, "executionHoldoutSHA256", {EXECUTION_FILE})
    validate()
    comparison = language.validate_comparison(comparison_path, freeze)
    model_paths = {"baseline": BASELINE / "spaces/recognition-framework-ai/model.json"}
    if comparison_path is not None:
        comparison_path = Path(comparison_path).resolve()
        model_paths["comparison"] = comparison_path / "spaces/recognition-framework-ai/model.json"
    model_paths["candidate"] = SPACE / "model.json"
    models = {name: language.read_json(path) for name, path in model_paths.items()}
    topics = models["baseline"]["router"]["topics"]
    language.require(all(model["router"]["topics"] == topics for model in models.values()),
                     "Execution comparison topic schemas differ")
    cases = read_cases(dataset_path, topics)
    nearest, overlap = language.inspect_overlap(cases, prior_datasets)
    observed = language.run_sdks(cases, comparison_path)
    rows = []
    for index, case in enumerate(cases):
        row = {**case, "sdkLanguage": language.sdk_language(case["language"]), "overlap": nearest[case["id"]]}
        for version, model in models.items():
            required = version == "candidate" or "evidenceContractSHA256" in model
            row[version] = score(case, observed[version][index], required)
        rows.append(row)
    validate()
    language.require(language.digest(freeze_path) == freeze_hash, "Execution freeze changed during evaluation")
    language.require(language.validate_comparison(comparison_path, freeze) == comparison,
                     "Comparison archive changed during execution evaluation")
    for source in overlap["priorDatasets"]:
        path = Path(source["path"])
        if not path.is_absolute():
            path = ROOT / path
        language.require(language.digest(path) == source["sha256"], f"Prior dataset changed: {source['path']}")
    unexpected = {version: [row["id"] for row in rows if row[version]["unexpectedComputation"]]
                  for version in models}
    summary = {version: {"overall": summarize(rows, version),
                         "byLanguage": grouped(rows, version, lambda row: row["language"]),
                         "byExpectedTopic": grouped(rows, version, lambda row: row["expected"]["topic"] or "unsupported"),
                         "byCategory": grouped(rows, version, lambda row: row["category"])} for version in models}
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, capture_output=True, check=True).stdout.strip()
    return {
        "schema": "recognition-ai-independent-execution-evaluation-v1",
        "createdAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "evidenceClass": "INDEPENDENTLY_AUTHORED_SYNTHETIC_HELDOUT",
        "claimBoundary": "Exact declared finite values and SDK statuses on authored natural-language cases; "
                         "not unrestricted language competence, universal proof, or hardware validation.",
        "scoring": {"positive": "Expected topic, computed status/flag, all declared oracle values and valid exposed gate.",
                    "negative": "Exact expected topic/status, computed false, value null and valid exposed gate.",
                    "oracleMapping": "curvature=exact; endpoints/memories=paths[*].endpoint/memory; "
                                     "totalBefore/totalAfter=before/after; other fields use their SDK names.",
                    "numericPolicy": "Exact rational equality for curvature; numeric absolute/relative tolerance 1e-12; "
                                     "complete reverse pair lists compare independent of ordering, retaining duplicates. "
                                     "Declared finite sound aliases normalize IAST/Devanagari/doubled-vowel values.",
                    "legacyGate": "Gate absent in original 0.2.0 is not scored; candidate gate is mandatory.",
                    "inferenceIsolation": "Fresh sessions; inference receives question text and output language only."},
        "versions": {name: model["version"] for name, model in models.items()},
        "provenance": {"baselineCommit": language.BASELINE_COMMIT, "candidateCommit": freeze.get("candidateCommit"),
                       "gitHead": head, "datasetSHA256": language.digest(dataset_path),
                       "sourceFreezeSHA256": freeze_hash, "sourceFreeze": freeze,
                       "evaluatorSHA256": language.digest(Path(__file__).resolve()),
                       "sharedEvaluatorSHA256": language.digest(Path(language.__file__).resolve()),
                       "models": {name: language.digest(path) for name, path in model_paths.items()},
                       "sdks": {name: language.digest(path.with_name("recognition.mjs")) for name, path in model_paths.items()},
                       **({"comparison": comparison} if comparison is not None else {})},
        "integrity": {"frozenArtifactsVerifiedBeforeAndAfter": True, "unexpectedComputations": unexpected,
                      "noUnexpectedComputations": not any(unexpected.values())},
        "overlapAudit": overlap, "summary": summary, "cases": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--freeze", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--prior-dataset", action="append", default=[], type=Path)
    parser.add_argument("--comparison", type=Path)
    options = parser.parse_args()
    if options.output.exists():
        parser.error("Output already exists; execution reports are immutable and are never overwritten")
    if not options.output.parent.is_dir():
        parser.error("Output parent directory must already exist")
    try:
        report = evaluate(options.dataset.resolve(), options.freeze.resolve(), options.prior_dataset, options.comparison)
        language.write_once(options.output.resolve(), report)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(2, f"Execution evaluation failed: {error}\n")
    print(json.dumps({"report": str(options.output.resolve()), "cases": len(report["cases"]),
                      **{name: group["overall"] for name, group in report["summary"].items()}},
                     ensure_ascii=False, indent=2))
    if not report["integrity"]["noUnexpectedComputations"]:
        parser.exit(1, "Unexpected computation on a negative control; complete report preserved.\n")


if __name__ == "__main__":
    main()
