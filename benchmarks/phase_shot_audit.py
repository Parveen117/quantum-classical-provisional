"""Verify and time one reading of the two known clocks. Run from the repo root."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import platform
from random import Random
from statistics import median
from time import perf_counter
from timeit import Timer
import tracemalloc

import numpy as np

from native_relational_qc import phase_shot
from native_relational_qc.compact import ResourceLimit
from native_relational_qc.record_phase import assess_record, build_record, run_record


ROOT = Path(__file__).resolve().parents[1]
DRAWS = 256
REPEATS = 5
TOLERANCE = 1e-12


def fft_law(ticks, bits):
    """Trace out the clock label after Fourier transforming each indicator path."""
    size = 1 << bits
    positions = np.arange(size) % ticks
    probabilities = np.zeros(size)
    for position in range(ticks):
        amplitude = np.fft.fft(positions == position) / size
        probabilities += abs(amplitude) ** 2
    return probabilities


def conditioned_law(ticks, bits):
    """Enumerate the bit sampler's implied law for verification only."""
    probabilities = np.zeros(1 << bits)
    for component in range(ticks):
        masses = [1.0 / ticks]
        for level in range(bits):
            next_masses = [0.0] * (2 * len(masses))
            for prefix, mass in enumerate(masses):
                p_zero = phase_shot._zero_probability(ticks, component, bits, level, prefix)
                next_masses[prefix] = mass * p_zero
                next_masses[prefix + len(masses)] = mass * (1.0 - p_zero)
            masses = next_masses
        probabilities += masses
    return probabilities


def cdf(ticks, bits):
    cumulative = np.cumsum(fft_law(ticks, bits))
    cumulative /= cumulative[-1]
    return cumulative


def measure(draw):
    draw()  # Warm imports and numeric dispatch before timing.
    times = [elapsed / DRAWS for elapsed in Timer(draw).repeat(repeat=REPEATS, number=DRAWS)]
    tracemalloc.start()
    try:
        draw()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return dict(median_us_per_draw=round(1e6 * median(times), 3),
                trial_us_per_draw=[round(t * 1e6, 3) for t in times],
                incremental_peak_traced_bytes_one_draw=peak)


def single_reading_limit(bits):
    """Best possible error for deciding which of the two clocks gave one reading."""
    size = 1 << bits
    # At the three audited widths, size is 4 modulo 12. Only the four
    # quarter-turn readings have positive mass in both laws.
    exact = Fraction(1, 6) + Fraction(16, 3 * size**2)
    fourier_overlap = float(np.minimum(fft_law(4, bits), fft_law(6, bits)).sum() / 2)
    if abs(fourier_overlap - float(exact)) > TOLERANCE:
        raise AssertionError("equal-prior error disagrees with the exact overlap")
    return dict(phase_bits=bits, equal_prior_minimum_error=str(exact),
                fourier_minimum_error=fourier_overlap)


def profile_fixed_circuit(bits):
    """Measure the existing N=21 teaching circuit without supplying its period."""
    start = perf_counter()
    program = build_record(21, 2, precision=bits)
    try:
        law, budget = run_record(program)
    except ResourceLimit as error:
        return dict(phase_bits=bits, status="resource_limit", reason=str(error),
                    elapsed_seconds=round(perf_counter() - start, 4))
    elapsed = perf_counter() - start
    reference = fft_law(6, bits)
    if set(law) != set(range(len(reference))):
        raise AssertionError("incomplete fixed-circuit readout")
    discrepancy = max(abs(complex(value).real - reference[y]) for y, value in law.items())
    if discrepancy > TOLERANCE:
        raise AssertionError("exact N=21 reference disagrees with the six-tick Fourier law")
    return dict(phase_bits=bits, status="completed", elapsed_seconds=round(elapsed, 4),
                output_bins=len(law), max_abs_error_vs_clock=float(discrepancy),
                internal_nodes=budget.stats["nodes"], nonzero_leaves=budget.stats["leaves"],
                largest_work_basis_support=budget.stats["peak_support"])


def audit_case(clock, bits):
    ticks = phase_shot.CLOCKS[clock]
    reference = fft_law(ticks, bits)
    implied = conditioned_law(ticks, bits)
    error = float(np.max(abs(implied - reference)))
    if error > TOLERANCE or abs(implied.sum() - 1) > TOLERANCE:
        raise AssertionError("conditional readout disagrees with the independent clock Fourier law")
    row = dict(clock=clock, phase_bits=bits, bins_checked=len(reference),
               max_abs_bin_error=error, normalization_error=float(abs(implied.sum() - 1)))
    if bits == 4:
        modulus = {"four": 15, "six": 21}[clock]
        program = build_record(modulus, 2, precision=bits)
        law, _ = run_record(program)
        row["public_circuit_modulus"] = modulus
        row["max_abs_error_vs_exact_circuit"] = max(
            abs(implied[y] - complex(p).real) for y, p in law.items())
        if row["max_abs_error_vs_exact_circuit"] > TOLERANCE:
            raise AssertionError("conditional readout disagrees with the exact modular circuit")
        score = assess_record(program, law)["policies"]["convergents_and_doubles"]
        successes = [reading for reading in score["readings"]
                     if reading["status"] == "factored" and law[reading["reading"]]]
        pairs = {tuple(reading["factors"]) for reading in successes}
        expected_pair = (3, 5) if clock == "four" else (3, 7)
        if pairs != {expected_pair}:
            raise AssertionError("existing four-bit reference circuit failed its teaching example")
        success_weight = sum((law[reading["reading"]] for reading in successes), program.field())
        row["existing_exact_circuit"] = dict(
            base=2, phase_bits=bits, scoring_policy="convergents_and_doubles",
            recovered_pair=list(expected_pair),
            ideal_single_reading_success=float(complex(success_weight).real))

    table = cdf(ticks, bits)
    row["cached_cdf_bytes"] = table.nbytes
    single_rng, rebuild_rng, cached_rng = (Random(20261202) for _ in range(3))
    row["single_path"] = measure(lambda: phase_shot._draw(ticks, bits, single_rng))
    row["rebuild_fft_cdf"] = measure(
        lambda: cdf(ticks, bits).searchsorted(rebuild_rng.random(), side="right"))
    row["cached_fft_cdf"] = measure(
        lambda: table.searchsorted(cached_rng.random(), side="right"))
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    files = ("native_relational_qc/phase_shot.py", "benchmarks/phase_shot_audit.py")
    report = dict(schema="nrqc-clock-phase-shot-audit-v1", evidence_class="LOCAL_IDEAL_SIMULATION",
                  python=platform.python_version(), numpy=np.__version__, architecture=platform.machine(),
                  operating_system=platform.system(), benchmark_seed=20261202,
                  draws_per_trial=DRAWS, timing_trials=REPEATS, absolute_tolerance=TOLERANCE,
                  precision="binary64; four-bit modular reference computed in the exact field",
                  memory_scope="incremental peak traced during one warm draw, excludes retained CDF and untraced native memory",
                  source_sha256={path: sha256((ROOT / path).read_bytes()).hexdigest() for path in files},
                  one_reading_limits=[single_reading_limit(bits) for bits in phase_shot.PRECISIONS],
                  cases=[audit_case(clock, bits) for clock in phase_shot.CLOCKS for bits in phase_shot.PRECISIONS],
                  fixed_circuit_profile=dict(modulus=21, base=2, period_supplied=False,
                                             rows=[profile_fixed_circuit(bits) for bits in phase_shot.PRECISIONS]))
    content = json.dumps(report, indent=2, allow_nan=False) + "\n"
    if args.out:
        args.out.write_text(content, encoding="utf-8")
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
