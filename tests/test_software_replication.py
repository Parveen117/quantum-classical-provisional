"""Replay the archived experiment through the same entry point a reader uses."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_reproduce_software_record(tmp_path):
    pytest.importorskip("qiskit_aer")
    pytest.importorskip("qiskit_ibm_runtime")

    output = tmp_path / "replay.json"
    subprocess.run(
        [sys.executable, str(ROOT / "benchmarks/software_replication.py"), "--out", str(output)],
        check=True,
        env={**os.environ, "OMP_NUM_THREADS": "1", "QISKIT_PARALLEL": "FALSE"},
    )
    replay = json.loads(output.read_text(encoding="utf-8"))
    archive = ROOT / "benchmarks/records/software_replication_20261130.json"
    reference = json.loads(archive.read_text(encoding="utf-8"))
    assert replay["hardware_job_id"] is None
    assert replay["evidence_class"] == reference["evidence_class"]

    # Shot-by-shot histograms can change between SDK releases. Exact arithmetic
    # and the deterministic readout controls still have to reproduce.
    sampler_packages = ("qiskit", "qiskit-aer", "qiskit-ibm-runtime")
    same_sampler = all(replay["packages"][p] == reference["packages"][p] for p in sampler_packages)
    for section in ("independent_readout_bit_flips", "archived_calibration_simulations"):
        for current, saved in zip(replay[section], reference[section], strict=True):
            assert current["total_shots"] == 1024
            assert set(current["checks"]) == set(saved["checks"])
            if same_sampler:
                assert current["checks"] == saved["checks"]

    for surface, saved in reference["panini_vowel_search"]["surfaces"].items():
        current = replay["panini_vowel_search"]["surfaces"][surface]
        assert current["candidate_probabilities"] == saved["candidate_probabilities"]
        assert current["one_iteration_match_probability"] == saved["one_iteration_match_probability"]
    assert replay["modular_period"]["probability_by_reading"] == reference["modular_period"]["probability_by_reading"]
    assert replay["modular_period"]["decoding"] == reference["modular_period"]["decoding"]
