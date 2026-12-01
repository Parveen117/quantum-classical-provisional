import json
from contextlib import redirect_stdout
from io import StringIO
from unittest import TestCase
from unittest.mock import Mock

import numpy as np

from benchmarks.phase_shot_audit import conditioned_law, fft_law, single_reading_limit
from native_relational_qc.__main__ import main
from native_relational_qc.phase_shot import _draw, _zero_probability, sample_clock
from native_relational_qc.record_phase import build_record, run_record


class ClockPhaseShotTests(TestCase):
    def test_all_supported_widths_match_fourier_and_one_reading_overlap(self):
        for bits, expected in ((4, "3/16"), (8, "683/4096"), (12, "174763/1048576")):
            for ticks in (4, 6):
                with self.subTest(bits=bits, ticks=ticks):
                    actual = conditioned_law(ticks, bits)
                    np.testing.assert_allclose(actual, fft_law(ticks, bits), rtol=0, atol=1e-12)
                    self.assertAlmostEqual(float(actual.sum()), 1.0, places=12)
            self.assertEqual(single_reading_limit(bits)["equal_prior_minimum_error"], expected)

    def test_four_tick_modes_are_exactly_on_the_grid(self):
        for bits in (4, 8, 12):
            for component in range(4):
                for threshold in (0.0, 0.5, 1.0 - 2.0**-53):
                    rng = Mock()
                    rng.randrange.return_value = component
                    rng.random.return_value = threshold
                    self.assertEqual(_draw(4, bits, rng), component * (1 << bits) // 4)

    def test_off_grid_component_has_the_correct_phase_sign_and_feedback(self):
        bits = 4
        size = 1 << bits
        spectrum = np.fft.fft(np.exp(2j * np.pi * np.arange(size) / 6))
        expected = (np.abs(spectrum) / size) ** 2
        for reading in range(size):
            prefix = 0
            mass = 1.0
            for level in range(bits):
                p_zero = _zero_probability(6, 1, bits, level, prefix)
                bit = (reading >> level) & 1
                mass *= 1.0 - p_zero if bit else p_zero
                prefix |= bit << level
            self.assertAlmostEqual(mass, expected[reading], places=12)

    def test_seeded_counts_match_the_small_exact_record_circuits(self):
        for clock, modulus in (("four", 15), ("six", 21)):
            exact, _ = run_record(build_record(modulus, 2, precision=4))
            report = sample_clock(clock, bits=4, shots=4096, seed=23)
            counts = report["counts"]
            self.assertEqual(sum(counts.values()), 4096)
            for reading, value in exact.items():
                key = format(reading, "04b")
                if not value:
                    self.assertNotIn(key, counts)
                frequency = counts.get(key, 0) / 4096
                self.assertLess(abs(frequency - complex(value).real), 0.03)

    def test_normal_command_and_seed_replay(self):
        buffer = StringIO()
        with redirect_stdout(buffer):
            self.assertEqual(main(["phase-shot", "six", "--bits", "8", "--seed", "7"]), 0)
        report = json.loads(buffer.getvalue())
        self.assertEqual(report, sample_clock("six", bits=8, seed=7))
        self.assertEqual(report["given_cycle_length"], 6)
        self.assertEqual(report["shots"], 1)
        (record, count), = report["counts"].items()
        self.assertEqual((len(record), count), (8, 1))

    def test_invalid_inputs_fail_before_sampling(self):
        for arguments in ({"clock": "other"}, {"bits": 8.0}, {"bits": 9}, {"shots": 0},
                          {"shots": 4097}, {"shots": True}, {"seed": False}):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                sample_clock(**({"clock": "four"} | arguments))
