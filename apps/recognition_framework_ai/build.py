"""Train the framework question router and export its executable browser Space."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re

from apps.panini_quantum_ai import build as sandhi_space
from apps.recognition_framework_ai import router
from native_relational_qc import self_learning
from native_relational_qc.circuit_synthesis import synthesize
from native_relational_qc.learning_tasks import curvature_case


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "spaces/recognition-framework-ai"
SOURCES = {
    "qc": "https://github.com/Parveen117/quantum-classical-provisional/blob/128ef3b63cd52069ae7c32670a177f0276d424e1/",
    "rk": "https://github.com/Parveen117/Recognition-Kernel-Framework/blob/7f185fadde6901097883baab507f7cbb273774ce/",
    "pub": "https://github.com/Parveen117/Publications/blob/60abe9d7085be83759f733afa32981115aebd1cf/",
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def pack(data):
    return json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def native_experts():
    published = sandhi_space.SPACE.read_text(encoding="utf-8")
    sandhi = json.loads(published.split(sandhi_space.MODEL_TAG, 1)[1].split("</script>", 1)[0])
    self_learning.load_packet(sandhi["model"]["checkpoint"])
    bell = {}
    for sign in (1, -1):
        goal = read(ROOT / "native_relational_qc/calculator_examples/bell_goal.json")
        goal["stabilizers"][0]["eigenvalue"] = sign
        result = synthesize(goal)
        if result["status"] != "verified":
            raise ValueError("Bell state synthesis failed exact verification")
        bell[str(sign)] = [[name, *wires] for name, wires in result["calculator_request"]["operations"]]

    model = read(ROOT / "native_relational_qc/learning/structure_model.json")
    phases = self_learning.load_packet(model)
    evaluator = self_learning.Evaluator(entanglers=model["entanglers"], compiler="fused")
    response = {}
    for u in range(-7, 8):
        for v in range(-7, 8):
            if not u or not v:
                continue
            example, source = curvature_case(u, v)
            actual = Fraction(source["curvature"])
            if actual != Fraction(u * v, 324) or example.features != (16 + 2 * u, 16 + 2 * v):
                raise ValueError("The response model differs from the declared calibration.")
            probability = evaluator.probability(example.features, phases)
            response[f"{u},{v}"] = {"curvature": str(actual), "p": round(complex(probability).real, 12)}
    return {"sandhi": sandhi, "bell": bell, "curvature": {"model": model, "reference": response}}


def build():
    questions = read(HERE / "questions.json")
    heldout = read(HERE / "evaluation.json")
    training_text = {text.casefold().strip() for group in questions.values() for text in group}
    test_text = {text.casefold().strip() for group in heldout["heldout"].values() for text in group}
    test_text.update(text.casefold().strip() for text in heldout["outside"])
    if training_text & test_text or set(questions) != set(heldout["heldout"]):
        raise ValueError("Training and evaluation splits do not meet the published protocol.")
    fitted = router.train(questions)
    scores = router.evaluate(fitted, heldout)
    conversation = router.evaluate(fitted, read(HERE / "conversation_check.json"))
    operators = native_experts()
    cards = read(HERE / "cards.json")
    if set(cards) != set(questions):
        raise ValueError("Every trained outcome requires a source card.")
    for card in cards.values():
        repo, rel = card.pop("ref").split(":", 1)
        card["source"] = SOURCES[repo] + rel
    cards["emk"]["also"] = SOURCES["pub"] + "papers/emk-ugd-algebra/README.md"
    cards["curvature"]["also"] = SOURCES["qc"] + "native_relational_qc/learning_tasks.py"
    for key in ("algebra", "calculus"):
        cards[key]["also"] = SOURCES["rk"] + f"theorum/morphic_{key}/main.tex"
    bundle = {
        "schema": "recognition-framework-ai-v1", "router": fitted,
        "sandhiModel": operators["sandhi"]["model"]["checkpoint"],
        "curvatureModel": operators["curvature"]["model"], "sourcePins": SOURCES,
    }
    assets = {
        "MODEL": pack(bundle),
        "EVIDENCE": pack({"cards": cards, "operators": operators, "evaluation": scores, "conversation": conversation}),
        "CORPUS": sandhi_space.read_catalogue(None),
        "QUANTUM": (sandhi_space.HERE / "engine.js").read_text(encoding="utf-8"),
        "ASSISTANT": (HERE / "assistant.js").read_text(encoding="utf-8"),
        "INTERFACE": (HERE / "ui.js").read_text(encoding="utf-8"),
        "STYLE": (HERE / "style.css").read_text(encoding="utf-8"),
    }
    template = (HERE / "page.html").read_text(encoding="utf-8")
    pattern = re.compile(r"<!-- EMBED:(\w+) -->")
    if sorted(pattern.findall(template)) != sorted(assets):
        raise ValueError("Standalone document slots do not match the model assets.")
    if any("</script" in v.lower() for v in assets.values()):
        raise ValueError("An embedded resource contains an HTML script terminator.")
    html = pattern.sub(lambda m: assets[m[1]], template)
    return {"index.html": html, "model.json": pack(bundle) + "\n",
            "evaluation.json": json.dumps(scores, ensure_ascii=False, indent=2) + "\n",
            "conversation-evaluation.json": json.dumps(conversation, ensure_ascii=False, indent=2) + "\n"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    opts = parser.parse_args()
    for name, text in build().items():
        payload = text.encode("utf-8")
        if opts.check:
            if (OUT / name).read_bytes() != payload:
                parser.exit(1, f"Rebuild differs for {name}\n")
        else:
            (OUT / name).write_bytes(payload)
        print(name, len(payload), hashlib.sha256(payload).hexdigest())
