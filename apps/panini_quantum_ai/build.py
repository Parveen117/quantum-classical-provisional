"""Build the standalone Hugging Face Space from NRQC and a pinned sūtra witness."""

import argparse
import hashlib
import json
from pathlib import Path
import re

from native_relational_qc import panini_sandhi as sandhi
from native_relational_qc import self_learning as learning


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPACE = ROOT / "spaces/panini-quantum-ai/index.html"
CHECKPOINT = ROOT / "native_relational_qc/learning/xor_bits_model.json"
CATALOGUE_SHA = "70dfdfe6ba433b6e211f0f01b078c1b6d13a1ad0938e06fd5789298a04583634"
CATALOGUE_TAG = '<script id="sutra-data" type="text/plain">'
MODEL_TAG = '<script id="native-programs" type="application/json">'


def gates(circuit):
    return [[name, *wires] for name, wires in circuit.operations]


def native_programs():
    baseline = json.loads(CHECKPOINT.read_text(encoding="utf-8"))
    baseline_weights = learning.load_packet(baseline)
    training = []
    training_pairs = []
    for left_family, left in enumerate(("i", "u")):
        for right_family, right in enumerate(("i", "u")):
            label = sandhi.join(left, right)[1]["rule"]
            training.append(learning.Example(
                f"sandhi_{left}_{right}", (32 * left_family, 32 * right_family),
                int(label == "6.1.77"), "xor_bits",
            ))
            training_pairs.append([left, right, label])
    fit = learning.fit(training, view="xor_bits")
    checkpoint = fit["model"]
    weights = learning.load_packet(checkpoint)
    evaluator = learning.Evaluator()
    classifiers = {}
    for left in range(2):
        for right in range(2):
            features = (32 * left, 32 * right)
            score = evaluator.probability(features, weights)
            if score not in (learning.FIELD(0), learning.FIELD(1)):
                raise ValueError("Expected a deterministic native score on this binary input.")
            classifiers[f"{left}{right}"] = {
                "gates": gates(learning.circuit(features, weights)),
                "pOne": int(score == learning.FIELD(1)),
            }
    joins = [sandhi.join(*pair)[1] for pair in sandhi.PAIRS]
    searches = {}
    for surface in sandhi.SURFACE_CODES:
        circuit, result = sandhi.search(surface)
        searches[surface] = {
            "gates": gates(circuit),
            "probabilities": [row["probability"] for row in result["candidates"]],
            "matchingProbability": result["matching_probability"],
        }
    return {
        "vowels": sandhi.VOWELS,
        "scripts": {roman: deva for deva, roman in sandhi.DEVANAGARI.items()},
        "surfaceCodes": sandhi.SURFACE_CODES,
        "model": {
            "checkpoint": checkpoint,
            "classifiers": classifiers,
            "training": {
                "pairs": training_pairs,
                "brierLoss": fit["loss"]["decimal"],
                "seeds": fit["optimizer"]["seeds"],
                "circuitExecutions": fit["resources"]["circuit_executions"],
                "baselineFingerprint": baseline["fingerprint"],
                "samePhasesAsBaseline": weights == baseline_weights,
            },
        },
        "join": {"gates": gates(sandhi.sandhi_oracle().circuit), "reference": joins},
        "searches": searches,
    }


def read_catalogue(path):
    if path:
        data = path.read_bytes()
    elif SPACE.exists():
        text = SPACE.read_bytes().decode("utf-8")
        data = text.split(CATALOGUE_TAG, 1)[1].split("</script>", 1)[0].encode("utf-8")
    else:
        raise ValueError("Supply the pinned SUTRAPATHA.tsv with --catalogue for the first build.")
    if hashlib.sha256(data).hexdigest() != CATALOGUE_SHA:
        raise ValueError("Catalogue bytes differ from the published witness.")
    return data.decode("utf-8")


def render(catalogue, programs):
    embedded = json.dumps(programs, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    assets = {
        "STYLE": (HERE / "style.css").read_text(encoding="utf-8"),
        "ENGINE": (HERE / "engine.js").read_text(encoding="utf-8"),
        "INTERFACE": (HERE / "app.js").read_text(encoding="utf-8"),
        "CATALOGUE": catalogue,
        "PROGRAMS": embedded,
    }
    if any("</script" in assets[key].lower() for key in ("ENGINE", "INTERFACE", "CATALOGUE", "PROGRAMS")):
        raise ValueError("Embedded content contains an HTML script terminator.")
    template = (HERE / "page.html").read_text(encoding="utf-8")
    tokens = re.compile(r"<!-- EMBED:(\w+) -->")
    if sorted(tokens.findall(template)) != sorted(assets):
        raise ValueError("Template slots do not match the expected assets.")
    return tokens.sub(lambda match: assets[match.group(1)], template).encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogue", type=Path, help="pinned SUTRAPATHA.tsv; defaults to the verified copy in the Space")
    parser.add_argument("--check", action="store_true", help="compare with the committed standalone HTML")
    args = parser.parse_args()
    programs = native_programs()
    html = render(read_catalogue(args.catalogue), programs)
    model = (json.dumps(programs["model"]["checkpoint"], indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    for path, content in ((SPACE, html), (SPACE.with_name("model.json"), model)):
        if args.check:
            if content != path.read_bytes():
                parser.exit(1, f"The published {path.name} differs from a fresh build.\n")
        else:
            path.write_bytes(content)
        print(f"{path.name} {len(content)} bytes  SHA-256 {hashlib.sha256(content).hexdigest()}")


if __name__ == "__main__":
    main()
