"""Replay the NRQC parity, Sanskrit vowel and modular-period software experiments."""
import argparse
import hashlib
import json
import platform
from datetime import timezone
from fractions import Fraction
from importlib.metadata import version
from math import isclose
from pathlib import Path

import numpy as np
from qiskit import qasm2
from qiskit.primitives import BackendSamplerV2
from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError
from qiskit_aer.primitives import SamplerV2
from qiskit_ibm_runtime.fake_provider import FakeFez, FakeMarrakesh

from native_relational_qc import grover_cloud as parity
from native_relational_qc import panini_sandhi as sandhi
from native_relational_qc.openqasm import dumps
from native_relational_qc.record_phase import build_record, calculate_record


SHOTS = 256
TARGETS = {"00": "00", "01": "11", "10": "10", "11": "01"}


def score(circuits, sampler):
    pubs = sampler.run(circuits, shots=SHOTS).result()
    rows = parity.summarize(pubs, parity=True)
    for check, row in rows.items():
        if row["shots"] != SHOTS or row["solution"] != TARGETS[check]:
            raise ValueError(f"Unexpected shot total or bit order for {check}")
        row["counts"] = {bits: row["counts"].get(bits, 0) for bits in parity.TARGETS}
    hits = sum(row["counts"][row["solution"]] for row in rows.values())
    return {
        "correct_shots": hits,
        "total_shots": len(rows) * SHOTS,
        "checks_with_unique_correct_mode": sum(row["unique_mode_is_target"] for row in rows.values()),
        "smallest_target_fraction": min(row["target_frequency"] for row in rows.values()),
        "checks": rows,
    }


def readout_sweep():
    target = GenericBackendV2(2, basis_gates=["rz", "sx", "x", "cx"],
                              seed=parity.SEED, noise_info=False)
    circuits = parity.prepare(target, SHOTS, parity=True)
    runs = []
    for index, probability in enumerate((0.0, 0.10, 0.25, 0.50, 1.0)):
        keep = 1.0 - probability
        noise = NoiseModel()
        noise.add_all_qubit_readout_error(ReadoutError([[keep, probability], [probability, keep]]))
        seed = 20261130 + index
        sampler = SamplerV2(seed=seed, options={"backend_options": {
            "method": "statevector", "max_parallel_threads": 1, "noise_model": noise,
        }})
        result = score(circuits, sampler)
        runs.append({"bit_flip_probability": probability, "expected_correct_fraction": keep ** 2,
                     "simulator_seed": seed, **result})
    if runs[0]["correct_shots"] != len(TARGETS) * SHOTS:
        raise AssertionError("Ideal control failed")
    for row in runs[-1]["checks"].values():
        complement = format(int(row["solution"], 2) ^ 3, "02b")
        if row["counts"][complement] != SHOTS:
            raise AssertionError("Flipping both measured bits must complement every output")
    return runs


def calibration_run(backend):
    circuits = parity.prepare(backend, SHOTS, parity=True)
    simulator = AerSimulator.from_backend(backend, method="density_matrix", max_parallel_threads=1)
    sampler = BackendSamplerV2(backend=simulator, options={"seed_simulator": 117})
    snapshot_files = {}
    for filename in (backend.conf_filename, backend.props_filename):
        snapshot_files[filename] = hashlib.sha256((Path(backend.dirname) / filename).read_bytes()).hexdigest()
    return {
        "simulated_backend": backend.name,
        "calibration_utc": backend.properties().last_update_date.astimezone(timezone.utc).isoformat(),
        "snapshot_sha256": snapshot_files,
        "simulator_seed": 117,
        "final_layout_by_check": {check: circuit.layout.final_index_layout()
                                  for check, circuit in zip(parity.TARGETS, circuits, strict=True)},
        **score(circuits, sampler),
    }


def vowel_search():
    # Hand-listed surface table in pair order i, ī, u, ū on each axis.
    surface_rows = (("ī", "ī", "yu", "yū"), ("ī", "ī", "yu", "yū"),
                    ("vi", "vī", "ū", "ū"), ("vi", "vī", "ū", "ū"))
    vowels = ("i", "ī", "u", "ū")
    surfaces = {}
    for left, row in zip(vowels, surface_rows, strict=True):
        for right, expected in zip(vowels, row, strict=True):
            _, observed = sandhi.join(left, right)
            if observed["surface"] != expected:
                raise AssertionError(f"Incorrect join for {left} + {right}")
            surfaces[(left, right)] = expected
    results = {}
    for surface in sorted(set(surfaces.values())):
        circuit, report = sandhi.search(surface)
        amplitudes = Statevector.from_instruction(qasm2.loads(dumps(circuit)))
        probabilities = amplitudes.probabilities()
        matches = []
        exact_probabilities = []
        by_pair = {}
        for pair, candidate in zip(surfaces, report["candidates"], strict=True):
            if pair != (candidate["left"], candidate["right"]):
                raise AssertionError("Source pair order changed")
            if candidate["matches"] != (surfaces[pair] == surface):
                raise AssertionError(f"Incorrect inverse match for {surface} and {pair}")
            if candidate["matches"]:
                matches.append(pair)
            exact_probabilities.append(float(Fraction(candidate["probability"])))
            by_pair["+".join(pair)] = candidate["probability"]
        # The first 16 basis states have the three workspace wires set to zero.
        maximum_error = float(np.max(np.abs(probabilities[:16] - exact_probabilities)))
        workspace_leakage = float(np.sum(probabilities[16:]))
        if maximum_error > 1e-12 or workspace_leakage > 1e-12:
            raise AssertionError(f"Independent statevector disagrees for {surface}")
        results[surface] = {
            "source_pairs": matches, "uniform_match_probability": report["uniform_matching_probability"],
            "candidate_probabilities": by_pair,
            "one_iteration_match_probability": report["matching_probability"],
            "max_abs_probability_difference": maximum_error, "workspace_leakage": workspace_leakage,
        }
    return {"forward_pairs_checked": len(surfaces), "inverse_probabilities_checked": 16 * len(results),
            "absolute_tolerance": 1e-12, "surfaces": results}


def modular_period():
    modulus, base, bits = 35, 2, 8
    program = build_record(modulus, base, precision=bits)
    report = calculate_record(program, decimal_places=14)
    if report["status"] != "completed" or not report["assessment"]["exact_fourier_law_agrees"]:
        raise AssertionError("The full exact record distribution was not verified")
    size = 1 << bits
    residue = 1
    signals = np.zeros((modulus, size))
    for exponent in range(size):
        signals[residue, exponent] = 1
        residue = (base * residue) % modulus
    reference = np.sum(np.abs(np.fft.fft(signals, axis=1)) ** 2, axis=0) / size ** 2
    labels = report["record"]["probabilities"]
    by_reading = {format(y, f"0{bits}b"): labels[format(y, f"0{bits}b")]["decimal"] for y in range(size)}
    probabilities = list(map(float, by_reading.values()))
    error = float(np.max(np.abs(reference - probabilities)))
    if error > 1e-12 or not isclose(sum(probabilities), 1, rel_tol=0, abs_tol=1e-12):
        raise AssertionError("Fourier comparison or normalization failed")
    policies = {}
    for name, policy in report["assessment"]["policies"].items():
        factors = sorted({tuple(r["factors"]) for r in policy["readings"] if r["factors"]})
        if factors != [(5, 7)]:
            raise AssertionError(f"Unexpected factorization for {name}")
        exact = program.field.from_dict(policy["exact_success_probability"])
        policies[name] = {"factors": factors[0], "ideal_single_reading_success": exact.display(12)["decimal"]}
    return {"modulus": modulus, "base": base, "precision_bits": bits,
            "logical_wires": report["program"]["n_qubits"],
            "factors_or_order_supplied": report["program"]["factors_or_order_supplied"],
            "readouts_compared": size, "exact_fourier_law_agrees": True,
            "decimal_places": 14, "probability_by_reading": by_reading,
            "numpy_fft_max_abs_difference": error, "absolute_tolerance": 1e-12, "decoding": policies}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    packages = ("native-relational-qc", "numpy", "qiskit", "qiskit-aer", "qiskit-ibm-runtime")
    report = {
        "evidence_class": "EXPLORATORY_SOFTWARE_SIMULATION",
        "hardware_job_id": None,
        "reference_software_doi": "https://doi.org/10.5281/zenodo.24624377",
        "related_hardware_plan": "https://doi.org/10.17605/OSF.IO/QMZ6V",
        "python": platform.python_version(),
        "packages": {name: version(name) for name in packages},
        "parity_protocol": parity.PARITY_PROTOCOL, "shots_per_check": SHOTS, "transpiler_seed": parity.SEED,
        "independent_readout_bit_flips": readout_sweep(),
        "archived_calibration_simulations": [calibration_run(b) for b in (FakeMarrakesh(), FakeFez())],
        "panini_vowel_search": vowel_search(), "modular_period": modular_period(),
    }
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                        encoding="utf-8")
    for run in report["archived_calibration_simulations"]:
        print(f"{run['simulated_backend']}: {run['correct_shots']}/{run['total_shots']} simulated shots")
    for run in report["independent_readout_bit_flips"]:
        print(f"Readout flip p={run['bit_flip_probability']:g}: {run['correct_shots']}/{run['total_shots']} "
              f"correct, {run['checks_with_unique_correct_mode']}/4 unique correct modes")
    print("Checked 16 vowel pairs, 96 inverse probabilities and 256 phase readouts.")


if __name__ == "__main__":
    main()
