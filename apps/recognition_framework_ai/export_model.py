"""Package the frozen model, Python inference, and evaluations for the Hugging Face Model Hub."""
import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
SPACE = HERE.parents[1] / "spaces/recognition-framework-ai"


def export(destination):
    files = {
        "README.md": (HERE / "MODEL_CARD.md").read_bytes(),
        "model.json": (SPACE / "model.json").read_bytes(),
        "router.py": (HERE / "router.py").read_bytes(),
        "intent_policy.json": (HERE / "intent_policy.json").read_bytes(),
        "capabilities.json": (HERE / "capabilities.json").read_bytes(),
        "baseline-manifest.json": (HERE.parents[1] / "baselines/recognition-framework-ai/0.2.0/manifest.json").read_bytes(),
        "evaluation.json": (SPACE / "evaluation.json").read_bytes(),
        "conversation-evaluation.json": (SPACE / "conversation-evaluation.json").read_bytes(),
        "pilot-evaluation.json": (SPACE / "pilot-evaluation.json").read_bytes(),
        "recognition.mjs": (SPACE / "recognition.mjs").read_bytes(),
    }
    with ZipFile(destination, "w") as archive:
        for name, data in files.items():
            member = ZipInfo(name)
            member.external_attr = 0o100644 << 16
            archive.writestr(member, data, compress_type=ZIP_DEFLATED)
    return json.loads(files["conversation-evaluation.json"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    report = export(parser.parse_args().destination)
    print(f"Conversation check: {report['correct']}/{report['inDomain']} correct in scope; "
          f"{report['outsideAbstained']}/{report['outside']} declined outside scope.")
