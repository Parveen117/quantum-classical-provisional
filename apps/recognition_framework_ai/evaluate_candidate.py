"""Evaluate a frozen candidate once on an independently authored language set.

The dataset is evaluator input only. Neither inference implementation receives
its labels, categories, or reasons. These are authored synthetic questions,
not independent customer or real-user evidence.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha1, sha256
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unicodedata


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPACE = ROOT / "spaces/recognition-framework-ai"
BASELINE = ROOT / "baselines/recognition-framework-ai/0.2.0"
BASELINE_COMMIT = "403380b93de0cc6cc4e0a5d1e9534e6b4d71e34f"
BASELINE_MODEL_SHA256 = "1b5ef6c87a422b60a388ae7383915964b077db44c369dca34a91b0dd416e4db8"
REQUIRED_FROZEN_FILES = {
    "apps/recognition_framework_ai/router.py",
    "apps/recognition_framework_ai/routing.js",
    "apps/recognition_framework_ai/assistant.js",
    "apps/recognition_framework_ai/operands.js",
    "apps/recognition_framework_ai/intent_policy.json",
    "apps/recognition_framework_ai/capabilities.json",
    "apps/recognition_framework_ai/build.py",
    "apps/recognition_framework_ai/evaluate_candidate.py",
    "spaces/recognition-framework-ai/model.json",
    "spaces/recognition-framework-ai/recognition.mjs",
    "spaces/recognition-framework-ai/index.html",
}
SUPPORTED_STATUSES = {"needs_input", "source", "lookup", "computed"}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_freeze(freeze, dataset_path, dataset_hash_field="holdoutSHA256", extra_required=()):
    require(freeze.get("baselineCommit") == BASELINE_COMMIT, "Wrong baseline release commit")
    require(digest(dataset_path) == freeze.get(dataset_hash_field), "Dataset bytes differ from the sealed hash")
    files = freeze.get("files")
    require(isinstance(files, dict), "Freeze files must map repository-relative paths to SHA256 strings")
    required = REQUIRED_FROZEN_FILES | set(extra_required)
    require(required.issubset(files),
            "Freeze omits required inference artifacts: " + ", ".join(sorted(required - files.keys())))
    for relative, expected_hash in files.items():
        require(isinstance(relative, str) and not Path(relative).is_absolute(), "Freeze path must be relative")
        target = (ROOT / relative).resolve()
        require(target.is_relative_to(ROOT), f"Freeze path escapes repository: {relative}")
        require(isinstance(expected_hash, str) and re.fullmatch(r"[0-9a-f]{64}", expected_hash),
                f"Invalid SHA256 for {relative}")
        require(target.is_file() and digest(target) == expected_hash, f"Frozen artifact changed: {relative}")

    manifest = read_json(BASELINE / "manifest.json")
    require(manifest.get("commit") == BASELINE_COMMIT, "Frozen baseline manifest has a different commit")
    for relative, record in manifest["files"].items():
        target = (BASELINE / relative).resolve()
        require(target.is_relative_to(BASELINE), f"Baseline path escapes its directory: {relative}")
        data = target.read_bytes()
        require(len(data) == record["bytes"] and sha256(data).hexdigest() == record["sha256"],
                f"Frozen baseline bytes changed: {relative}")
        blob = b"blob " + str(len(data)).encode("ascii") + b"\0" + data
        require(sha1(blob).hexdigest() == record["gitBlob"], f"Baseline Git blob changed: {relative}")
    require(digest(BASELINE / "spaces/recognition-framework-ai/model.json") == BASELINE_MODEL_SHA256,
            "Baseline model does not match the pinned release model")


def validate_comparison(path, freeze):
    """Bind an optional previous-candidate archive through its frozen manifest."""
    if path is None:
        return None
    path = Path(path).resolve()
    require(path.is_relative_to(ROOT), "Comparison archive must be within the repository")
    manifest_path = path / "manifest.json"
    relative = str(manifest_path.relative_to(ROOT))
    expected = freeze["files"].get(relative)
    require(expected is not None and digest(manifest_path) == expected,
            "Comparison manifest must be included in the candidate freeze")
    manifest = read_json(manifest_path)
    require(isinstance(manifest.get("version"), str), "Comparison manifest lacks a version")
    require(isinstance(manifest.get("commit"), str) and re.fullmatch(r"[0-9a-f]{40}", manifest["commit"]),
            "Comparison manifest lacks an immutable commit")
    required = {"apps/recognition_framework_ai/router.py", "spaces/recognition-framework-ai/model.json",
                "spaces/recognition-framework-ai/recognition.mjs"}
    require(isinstance(manifest.get("files"), dict) and required.issubset(manifest["files"]),
            "Comparison archive omits the router, model or SDK")
    for relative_file, record in manifest["files"].items():
        require(isinstance(relative_file, str) and not Path(relative_file).is_absolute(),
                "Comparison artifact path must be relative")
        require(isinstance(record, dict), f"Malformed comparison artifact record: {relative_file}")
        target = (path / relative_file).resolve()
        require(target.is_relative_to(path), f"Comparison artifact escapes its archive: {relative_file}")
        data = target.read_bytes()
        require(len(data) == record.get("bytes") and sha256(data).hexdigest() == record.get("sha256"),
                f"Comparison artifact bytes changed: {relative_file}")
        blob = b"blob " + str(len(data)).encode("ascii") + b"\0" + data
        require(sha1(blob).hexdigest() == record.get("gitBlob"),
                f"Comparison Git blob differs: {relative_file}")
    model_path = path / "spaces/recognition-framework-ai/model.json"
    require(read_json(model_path).get("version") == manifest["version"], "Comparison model version differs")
    return {"path": str(path.relative_to(ROOT)), "version": manifest["version"], "commit": manifest["commit"],
            "manifestSHA256": digest(manifest_path), "modelSHA256": digest(model_path),
            "routerSHA256": digest(path / "apps/recognition_framework_ai/router.py"),
            "sdkSHA256": digest(path / "spaces/recognition-framework-ai/recognition.mjs")}


def normalization(text):
    """NFC, casefold, and strip Unicode punctuation and all whitespace."""
    return "".join(character for character in unicodedata.normalize("NFC", text).casefold()
                   if not character.isspace() and not unicodedata.category(character).startswith("P"))


def trigrams(text):
    normalized = normalization(text)
    return {normalized[index:index + 3] for index in range(len(normalized) - 2)} or {normalized}


def earlier_questions():
    app = BASELINE / "apps/recognition_framework_ai"
    result = []

    def append_groups(split, grouped):
        for topic, questions in grouped.items():
            for index, question in enumerate(questions):
                result.append({"id": f"{split}:{topic}:{index + 1:03d}", "split": split, "question": question})

    append_groups("training", read_json(app / "questions.json"))
    append_groups("training-outside", {"outside": read_json(app / "out_of_scope.json")})
    for name in ("evaluation", "conversation_check", "pilot_check"):
        split = read_json(app / f"{name}.json")
        append_groups(name, split["heldout"])
        append_groups(name, {"outside": split["outside"]})
    return result


def prior_questions(paths):
    """Read already-consumed evaluation prompts solely for overlap auditing."""
    rows, sources = [], []
    resolved = [Path(path).resolve() for path in paths]
    require(len(set(resolved)) == len(resolved), "A prior dataset was specified more than once")
    for number, path in enumerate(resolved, start=1):
        payload = path.read_bytes()
        data = json.loads(payload)
        cases = data.get("cases") if isinstance(data, dict) else data
        require(isinstance(cases, list) and bool(cases), f"Prior dataset lacks a nonempty cases list: {path}")
        identifiers = set()
        split = f"prior-dataset-{number}"
        for case in cases:
            require(isinstance(case, dict), f"Prior dataset has a malformed case: {path}")
            for field in ("id", "question"):
                require(isinstance(case.get(field), str) and bool(case[field].strip()),
                        f"Prior dataset case lacks {field}: {path}")
            require(case["id"] not in identifiers, f"Duplicate prior case ID in {path}: {case['id']}")
            identifiers.add(case["id"])
            rows.append({"id": f"{split}:{case['id']}", "split": split, "question": case["question"]})
        sources.append({"path": str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                        "sha256": sha256(payload).hexdigest(), "count": len(cases), "split": split})
    return rows, sources


def inspect_overlap(cases, prior_datasets=()):
    earlier = earlier_questions()
    frozen_count = len(earlier)
    prior, prior_sources = prior_questions(prior_datasets)
    earlier.extend(prior)
    keys = {}
    for row in earlier:
        keys.setdefault(normalization(row["question"]), []).append(row["id"])
        row["grams"] = trigrams(row["question"])
    seen = {}
    nearest = {}
    global_nearest = {"caseId": None, "existingId": None, "similarity": 0.0}
    for case in cases:
        key = normalization(case["question"])
        require(key not in keys, f"Exact overlap: {case['id']} matches {keys.get(key)}")
        require(key not in seen, f"Duplicate dataset questions: {case['id']} and {seen.get(key)}")
        seen[key] = case["id"]
        grams = trigrams(case["question"])
        similarities = [(len(grams & old["grams"]) / len(grams | old["grams"]), old["id"], old["split"])
                        for old in earlier]
        similarity, old_id, split = min(similarities, key=lambda entry: (-entry[0], entry[1]))
        nearest[case["id"]] = {"existingId": old_id, "existingSplit": split,
                               "maxCharTrigramJaccard": round(similarity, 8)}
        if similarity > global_nearest["similarity"]:
            global_nearest = {"caseId": case["id"], "existingId": old_id, "similarity": similarity}
    global_nearest["similarity"] = round(global_nearest["similarity"], 8)
    return nearest, {
        "normalization": "Unicode NFC + casefold; strip Unicode punctuation and all whitespace",
        "frozenQuestionCount": frozen_count,
        "priorQuestionCount": len(prior),
        "totalPreviousQuestionCount": len(earlier),
        "priorDatasets": prior_sources,
        "frozenSplits": ["questions.json", "out_of_scope.json", "evaluation.json",
                         "conversation_check.json", "pilot_check.json"],
        "exactOverlapCount": 0,
        "withinDatasetDuplicateCount": 0,
        "maximumSimilarity": global_nearest,
        "similarityPolicy": "Report maximum character-trigram Jaccard; do not exclude or relabel near matches.",
    }


def load_router(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    require(spec is not None and spec.loader is not None, f"Cannot load router at {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_cases(dataset_path, topics):
    data = read_json(dataset_path)
    cases = data.get("cases") if isinstance(data, dict) else data
    require(isinstance(cases, list) and cases, "Dataset must be a nonempty cases list or object containing it")
    identifiers = set()
    for case in cases:
        require(isinstance(case, dict), "Every case must be an object")
        for field in ("id", "question", "language", "category", "reason"):
            require(isinstance(case.get(field), str) and bool(case[field].strip()), f"Case lacks nonempty {field}")
        require(case["id"] not in identifiers, f"Duplicate case ID: {case['id']}")
        identifiers.add(case["id"])
        require("expected" in case and (case["expected"] is None or case["expected"] in topics),
                f"Unrecognized expected topic: {case['id']}")
        require(len(case["question"]) <= 360, f"Question exceeds documented SDK limit: {case['id']}")
    return cases


def sdk_language(label):
    return "en" if label.casefold().startswith("en") else "hi"


def run_sdks(cases, comparison_path=None):
    script = r"""
const fs = require('node:fs');
const {pathToFileURL} = require('node:url');
(async () => {
  const queries = JSON.parse(fs.readFileSync(0, 'utf8'));
  const output = {};
  const failure = (error) => ({topic: null, status: 'evaluation_error', computed: false,
    value: null, gate: null, error: {name: error?.name || 'Error', message: String(error?.message || error)}});
  for (const [name, modulePath] of JSON.parse(process.argv[1])) {
    let sdk;
    try { sdk = await import(pathToFileURL(modulePath)); }
    catch (error) { output[name] = queries.map(() => failure(error)); continue; }
    output[name] = queries.map(({question, language}) => {
      try {
        const result = sdk.createSession({language}).ask(question);
        return {topic: result.topic, status: result.status, computed: result.computed,
          value: result.value, gate: result.gate ?? null};
      } catch (error) { return failure(error); }
    });
  }
  process.stdout.write(JSON.stringify(output));
})().catch(error => { console.error(error); process.exitCode = 1; });
"""
    # Only question text and requested output language cross the inference
    # boundary. Expected labels and evaluation rationale never reach the SDK.
    queries = [{"question": case["question"], "language": sdk_language(case["language"])} for case in cases]
    modules = {"baseline": BASELINE / "spaces/recognition-framework-ai/recognition.mjs"}
    if comparison_path is not None:
        modules["comparison"] = Path(comparison_path).resolve() / "spaces/recognition-framework-ai/recognition.mjs"
    modules["candidate"] = SPACE / "recognition.mjs"
    completed = subprocess.run(
        ["node", "-e", script, json.dumps([[key, str(path)] for key, path in modules.items()])],
        input=json.dumps(queries, ensure_ascii=False), text=True,
        capture_output=True, check=True, cwd=ROOT, timeout=60,
    )
    result = json.loads(completed.stdout)
    for version in modules:
        require(len(result[version]) == len(cases), f"SDK row count mismatch: {version}")
        for case, row in zip(cases, result[version], strict=True):
            require(isinstance(row.get("computed"), bool), f"Invalid SDK computed field: {case['id']}")
            require(isinstance(row.get("status"), str), f"Invalid SDK status: {case['id']}")
    return result


def proportion(correct, total):
    if not total:
        return {"correct": correct, "total": total, "rate": None, "wilson95": None}
    rate = correct / total
    z = 1.959963984540054
    denominator = 1 + z * z / total
    center = (rate + z * z / (2 * total)) / denominator
    radius = z * math.sqrt(rate * (1 - rate) / total + z * z / (4 * total * total)) / denominator
    return {"correct": correct, "total": total, "rate": round(rate, 8),
            "wilson95": {"low": round(max(0.0, center - radius), 8),
                         "high": round(min(1.0, center + radius), 8)}}


def is_ambiguous(row):
    return row["expected"] is None and "ambigu" in row["category"].casefold()


def route_success(row, version):
    return row[version]["route"]["topic"] == row["expected"]


def sdk_success(row, version):
    result = row[version]["sdk"]
    if row["expected"] is not None:
        return result["topic"] == row["expected"] and result["status"] in SUPPORTED_STATUSES
    return (result["status"] == "unsupported" and result["topic"] is None
            and result["value"] is None and result["computed"] is False)


def summarize(rows, version, allow_supported_execution=False):
    supported = [row for row in rows if row["expected"] is not None]
    outside = [row for row in rows if row["expected"] is None and not is_ambiguous(row)]
    ambiguous = [row for row in rows if is_ambiguous(row)]
    summary = {}
    for name, success, field in (("routing", route_success, "route"), ("endToEnd", sdk_success, "sdk")):
        def score(group):
            return proportion(sum(success(row, version) for row in group), len(group))

        def topic(row):
            return row[version][field]["topic"]

        summary[name] = {
            "overallAccuracy": score(rows),
            "supportedAccuracy": score(supported),
            "supportedFalseDeclines": sum(topic(row) is None for row in supported),
            "supportedWrongTopics": sum(topic(row) is not None and topic(row) != row["expected"] for row in supported),
            "unsupportedAbstention": score(outside),
            "unsupportedFalseAccepts": sum(not success(row, version) for row in outside),
            "ambiguityAbstention": score(ambiguous),
            "ambiguityFalseAccepts": sum(not success(row, version) for row in ambiguous),
        }
        if field == "sdk":
            summary[name]["supportedStatusFailures"] = sum(
                topic(row) == row["expected"] and not success(row, version) for row in supported)
            summary[name]["unexpectedComputations"] = sum(
                (row[version]["sdk"]["computed"] or row[version]["sdk"]["status"] == "computed") and
                (not allow_supported_execution or row["expected"] is None) for row in rows)
            summary[name]["supportedRequestComputations"] = sum(
                row["expected"] is not None and
                (row[version]["sdk"]["computed"] or row[version]["sdk"]["status"] == "computed") for row in rows)
            summary[name]["runtimeErrors"] = sum(row[version]["sdk"]["status"] == "evaluation_error" for row in rows)
    return summary


def grouped_summary(rows, version, key, allow_supported_execution=False):
    groups = {}
    for row in rows:
        groups.setdefault(key(row), []).append(row)
    return {name: summarize(group, version, allow_supported_execution) for name, group in sorted(groups.items())}


def evaluate(dataset_path, freeze_path, prior_datasets=(), comparison_path=None, allow_supported_execution=False):
    freeze_bytes = freeze_path.read_bytes()
    freeze_hash = sha256(freeze_bytes).hexdigest()
    freeze = json.loads(freeze_bytes)
    declared_execution_policy = freeze.get("allowSupportedExecution", False)
    require(isinstance(declared_execution_policy, bool) and
            declared_execution_policy == allow_supported_execution,
            "Supported-execution policy differs from the predeclared freeze")
    validate_freeze(freeze, dataset_path)
    comparison = validate_comparison(comparison_path, freeze)
    baseline_model_path = BASELINE / "spaces/recognition-framework-ai/model.json"
    candidate_model_path = SPACE / "model.json"
    models = {"baseline": read_json(baseline_model_path), "candidate": read_json(candidate_model_path)}
    if comparison_path is not None:
        comparison_path = Path(comparison_path).resolve()
        models["comparison"] = read_json(comparison_path / "spaces/recognition-framework-ai/model.json")
    require(models["baseline"]["router"]["topics"] == models["candidate"]["router"]["topics"],
            "Baseline and candidate topic schemas differ")
    cases = read_cases(dataset_path, models["baseline"]["router"]["topics"])
    nearest, overlap = inspect_overlap(cases, prior_datasets)
    routers = {
        "baseline": load_router("recognition_frozen_baseline_router", BASELINE / "apps/recognition_framework_ai/router.py"),
        "candidate": load_router("recognition_frozen_candidate_router", HERE / "router.py"),
    }
    if comparison_path is not None:
        require(models["comparison"]["router"]["topics"] == models["baseline"]["router"]["topics"],
                "Comparison topic schema differs")
        routers["comparison"] = load_router("recognition_frozen_comparison_router",
                                             comparison_path / "apps/recognition_framework_ai/router.py")
    sdk_results = run_sdks(cases, comparison_path)
    rows = []
    for index, case in enumerate(cases):
        row = {**case, "sdkLanguage": sdk_language(case["language"]), "overlap": nearest[case["id"]]}
        for version in models:
            row[version] = {
                "route": routers[version].predict(models[version]["router"], case["question"]),
                "sdk": sdk_results[version][index],
            }
            row[version]["routingCorrect"] = route_success(row, version)
            row[version]["endToEndCorrect"] = sdk_success(row, version)
        rows.append(row)
    # Revalidate after execution: a concurrent edit must not pass off a mixed
    # implementation as the frozen candidate.
    validate_freeze(freeze, dataset_path)
    require(validate_comparison(comparison_path, freeze) == comparison, "Comparison archive changed during evaluation")
    require(digest(freeze_path) == freeze_hash, "Source freeze changed during evaluation")
    for source in overlap["priorDatasets"]:
        path = Path(source["path"])
        if not path.is_absolute():
            path = ROOT / path
        require(digest(path) == source["sha256"], f"Prior dataset changed during evaluation: {source['path']}")
    summary = {
        version: {
            "overall": summarize(rows, version, allow_supported_execution),
            "byLanguage": grouped_summary(rows, version, lambda row: row["language"], allow_supported_execution),
            "byExpectedTopic": grouped_summary(rows, version, lambda row: row["expected"] or
                                               ("ambiguous" if is_ambiguous(row) else "unsupported"), allow_supported_execution),
            "byCategory": grouped_summary(rows, version, lambda row: row["category"], allow_supported_execution),
        }
        for version in models
    }
    all_computations = {version: [row["id"] for row in rows
                                 if row[version]["sdk"]["computed"] or row[version]["sdk"]["status"] == "computed"]
                        for version in models}
    positive_computations = {version: [row["id"] for row in rows if row["expected"] is not None and
                                      row["id"] in all_computations[version]] for version in models}
    unexpected = {version: [row["id"] for row in rows if row["id"] in all_computations[version] and
                           (not allow_supported_execution or row["expected"] is None)]
                  for version in models}
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
                          capture_output=True, check=True).stdout.strip()
    return {
        "schema": "recognition-ai-independent-language-evaluation-v1",
        "createdAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "evidenceClass": "INDEPENDENTLY_AUTHORED_SYNTHETIC_HELDOUT",
        "claimBoundary": "Authored synthetic language cases; not external customer or real-user evidence. "
                         "Wilson intervals describe these observed proportions, not a population guarantee.",
        "executionContract": (
            "Fresh session for every question; computations on supported-label requests are permitted, "
            "but their values are UNSCORED in this topic/status benchmark. Any computation on a null-label request "
            "violates the safety contract. Actual execution correctness is measured separately. "
            if allow_supported_execution else
            "Fresh session for every natural-language question; no computations are expected. "
        ) + "Labels and reasons are evaluation metadata and never inference evidence.",
        "executionPolicy": {"allowSupportedExecution": allow_supported_execution,
                            "computedValuesScored": False,
                            "interpretation": "Topic/status acceptance does not certify operands, computed values or completed-task correctness."},
        "versions": {key: model["version"] for key, model in models.items()},
        "provenance": {
            "baselineCommit": BASELINE_COMMIT,
            "candidateCommit": freeze.get("candidateCommit"),
            "gitHead": head,
            "datasetSHA256": digest(dataset_path),
            "baselineModelSHA256": digest(baseline_model_path),
            "candidateModelSHA256": digest(candidate_model_path),
            "baselineSdkSHA256": digest(BASELINE / "spaces/recognition-framework-ai/recognition.mjs"),
            "candidateSdkSHA256": digest(SPACE / "recognition.mjs"),
            "evaluatorSHA256": digest(Path(__file__).resolve()),
            "sourceFreezeSHA256": freeze_hash,
            "sourceFreeze": freeze,
            **({"comparison": comparison} if comparison is not None else {}),
        },
        "integrity": {"frozenArtifactsVerifiedBeforeAndAfter": True,
                      "allComputedCaseIds": all_computations,
                      "supportedRequestComputedCaseIds": positive_computations,
                      "unexpectedComputations": unexpected,
                      "noUnexpectedComputations": not any(unexpected.values())},
        "overlapAudit": overlap,
        "summary": summary,
        "cases": rows,
    }


def write_once(path, report):
    """Publish complete report bytes atomically; never replace an earlier run."""
    payload = (json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(prefix=".recognition-evaluation-", suffix=".tmp", dir=path.parent,
                                         delete=False) as output:
            temporary = Path(output.name)
            output.write(payload)
            output.flush()
            os.fsync(output.fileno())
        os.link(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--freeze", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--prior-dataset", action="append", default=[], type=Path,
                        help="Previously consumed evaluation dataset to include in the overlap audit; repeatable")
    parser.add_argument("--comparison", type=Path,
                        help="Optional previous-candidate archive whose manifest is included in the freeze")
    parser.add_argument("--allow-supported-execution", action="store_true",
                        help="Permit computations on supported-label requests while leaving their values unscored; null-label computation still fails")
    options = parser.parse_args()
    if options.output.exists():
        parser.error("Output already exists; evaluation reports are immutable and are never overwritten")
    if not options.output.parent.is_dir():
        parser.error("Output parent directory must already exist")
    try:
        report = evaluate(options.dataset.resolve(), options.freeze.resolve(), options.prior_dataset,
                          options.comparison, options.allow_supported_execution)
        write_once(options.output.resolve(), report)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(2, f"Evaluation failed: {error}\n")
    print(json.dumps({"report": str(options.output.resolve()), "cases": len(report["cases"]),
                      **{version: summary["overall"] for version, summary in report["summary"].items()}},
                     ensure_ascii=False, indent=2))
    if not report["integrity"]["noUnexpectedComputations"]:
        parser.exit(1, "Natural-language execution contract failed: unexpected computation; report preserved.\n")


if __name__ == "__main__":
    main()
