"""Single-shot phase readout for the four- and six-position teaching clocks."""

import argparse
from collections import Counter
import json
from math import cos, pi
from random import Random

from .compact import _integer


CLOCKS = {"four": 4, "six": 6}
PRECISIONS = (4, 8, 12)
MAX_SHOTS = 4096


def _zero_probability(ticks, component, bits, level, prefix):
    """Conditional probability for bit zero, given a known clock eigenphase."""
    # The phase in turns is 2**(bits-level-1) * component/ticks
    # minus prefix/2**(level+1). Reduce it exactly before calling cosine.
    denominator = ticks << (level + 1)
    remainder = ((component << bits) - ticks * prefix) % denominator
    if remainder == 0:
        return 1.0
    if 2 * remainder == denominator:
        return 0.0
    angle = pi * (min(remainder, denominator - remainder) / denominator)
    return cos(angle) ** 2


def _draw(ticks, bits, rng):
    # A clock localized at its origin has equal weights on its known modes.
    component = rng.randrange(ticks)
    reading = 0
    for level in range(bits):
        if rng.random() >= _zero_probability(ticks, component, bits, level, reading):
            reading |= 1 << level
    return reading


def sample_clock(clock, *, bits=8, shots=1, seed=0):
    """Sample the readout one bit at a time and count only observed outcomes."""
    if not isinstance(clock, str) or clock not in CLOCKS:
        raise ValueError("choose the four- or six-position clock")
    if type(bits) is not int or bits not in PRECISIONS:
        raise ValueError("choose 4, 8, or 12 phase bits")
    _integer(shots, "shots", 1, MAX_SHOTS)
    if type(seed) is not int:
        raise ValueError("seed must be an integer")

    ticks = CLOCKS[clock]
    rng = Random(seed)
    counts = Counter(_draw(ticks, bits, rng) for _ in range(shots))
    return {
        "schema": "nrqc-clock-phase-shot-v1",
        "evidence_class": "LOCAL_IDEAL_SIMULATION",
        "clock": clock,
        "given_cycle_length": ticks,
        "phase_bits": bits,
        "shots": shots,
        "seed": seed,
        "bit_order": "least significant bit sampled first, most significant printed first",
        "arithmetic": "binary64 conditional probabilities, seeded pseudorandom draws",
        "counts": {format(value, f"0{bits}b"): counts[value] for value in sorted(counts)},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(prog="nrqc phase-shot", description=__doc__)
    parser.add_argument("clock", choices=CLOCKS, help="known teaching clock")
    parser.add_argument("--bits", type=int, choices=PRECISIONS, default=8)
    parser.add_argument("--shots", type=int, default=1, help=f"number of readings, 1–{MAX_SHOTS}")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args(argv)
    try:
        report = sample_clock(args.clock, bits=args.bits, shots=args.shots, seed=args.seed)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2, allow_nan=False))
    return 0
