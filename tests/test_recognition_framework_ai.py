"""Regenerate the assistant and verify the packaged browser model."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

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
