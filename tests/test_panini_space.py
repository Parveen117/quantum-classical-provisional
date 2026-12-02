"""Replay the published model and static Space with the native calculator."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_retrain_and_regenerate_standalone_space():
    subprocess.run(
        [sys.executable, "apps/panini_quantum_ai/build.py", "--check"],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT)}, check=True,
    )


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js required for the browser engine replay")
def test_space_browser_matches_exact_circuit():
    subprocess.run(["node", "tests/panini_space_browser.cjs"], cwd=ROOT, check=True)
