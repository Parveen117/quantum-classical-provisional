"""Regenerate the assistant and verify the packaged browser model."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
from zipfile import ZipFile

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_regenerate_assistant():
    subprocess.run(
        [sys.executable, "apps/recognition_framework_ai/build.py", "--check"],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT), "OPENBLAS_NUM_THREADS": "1"}, check=True,
    )


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js required to execute the browser inference engine")
def test_assistant_inference():
    subprocess.run(["node", "tests/framework_ai_browser.cjs"], cwd=ROOT, check=True)


def test_portable_model_matches_frozen_results(tmp_path):
    from apps.recognition_framework_ai.export_model import export
    from apps.recognition_framework_ai.router import predict

    dest = tmp_path / "model.zip"
    spoken = export(dest)
    with ZipFile(dest) as archive:
        assert json.loads(archive.read("conversation-evaluation.json")) == spoken
        assert archive.read("model.json") == (ROOT / "spaces/recognition-framework-ai/model.json").read_bytes()
        assert archive.read("recognition.mjs") == (ROOT / "spaces/recognition-framework-ai/recognition.mjs").read_bytes()
        pilot = json.loads(archive.read("pilot-evaluation.json"))
        weights = json.loads(archive.read("model.json"))["router"]
        assert (weights["supportedTrainingCount"], weights["outsideTrainingCount"]) == (264, 44)
        assert predict(weights, "Bell pair ke gates kaun se hain")["topic"] == "bell"
    assert (spoken["inDomain"], spoken["correct"], spoken["inDomainAbstained"]) == (22, 22, 0)
    assert (spoken["outside"], spoken["outsideAbstained"]) == (8, 8)
    # This published pilot is a development regression after its failure analysis.
    # Unseen generalization is measured separately after the candidate is frozen.
    assert (pilot["inDomain"], pilot["correct"], pilot["inDomainAbstained"]) == (44, 44, 0)
    assert (pilot["outside"], pilot["outsideAbstained"]) == (22, 22)
