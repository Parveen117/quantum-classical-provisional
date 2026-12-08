"""Preserve sealed questions/oracles; add the evaluator's explanation alias.

The original first invocation stopped in metadata validation before any SDK
inference. This deterministic adapter does not import or change an evaluator,
model, scoring rule, question, expected value, or original explanation.
"""
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ORIGINAL_SHA256 = "4a4cf444a71283baab8b987802225bf0267085a0cbeba1195759155d6134f182"


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def main():
    source = HERE / "execution-holdout.json"
    destination = HERE / "execution-normalized.json"
    manifest_path = HERE / "execution-schema-adapter.json"
    original = source.read_bytes()
    assert sha256(original).hexdigest() == ORIGINAL_SHA256
    assert not destination.exists() and not manifest_path.exists(), "Adapter outputs are write-once"
    data = json.loads(original)
    assert len(data["cases"]) == 42
    result = {**data, "cases": []}
    for case in data["cases"]:
        assert "reason" not in case
        assert isinstance(case.get("rationale"), str) and case["rationale"].strip()
        adapted = {**case, "reason": case["rationale"]}
        assert {key: value for key, value in adapted.items() if key != "reason"} == case
        result["cases"].append(adapted)
    restored = {**result, "cases": [{key: value for key, value in case.items() if key != "reason"}
                                     for case in result["cases"]]}
    assert restored == data
    encoded = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    manifest = {
        "schema": "recognition-ai-metadata-only-schema-adapter-v1",
        "originalFile": source.name,
        "originalSHA256": ORIGINAL_SHA256,
        "derivedFile": destination.name,
        "derivedSHA256": sha256(encoded).hexdigest(),
        "adapterFile": Path(__file__).name,
        "adapterSHA256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "cases": len(data["cases"]),
        "operation": "Retain every original field and case order; add reason equal to the original rationale.",
        "originalAndRestoredCanonicalSHA256": sha256(canonical(data)).hexdigest(),
        "allOriginalFieldsAndCaseOrderPreserved": True,
        "questionsLanguagesCategoriesAndExpectedOraclesUnchanged": True,
        "inferenceAndScoringChanges": False,
        "protocolDeviation": "One original invocation stopped before scoring because the sealed author used rationale. "
                             "The first scored run uses this metadata-compatible derivative and a linked freeze. "
                             "The original sealed file, original source freeze, evaluator and scoring rules remain unchanged.",
    }
    with destination.open("xb") as handle:
        handle.write(encoded)
    with manifest_path.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    assert source.read_bytes() == original
    print(json.dumps({"derivedSHA256": manifest["derivedSHA256"], "cases": manifest["cases"],
                      "allOriginalFieldsAndCaseOrderPreserved": True}))


if __name__ == "__main__":
    main()
