import unittest

import numpy as np
from spectrum import FS, METHODS, Estimator, N, frame


class ToneTests(unittest.TestCase):
    def test_bin_center(self):
        tone = np.sin(2 * np.pi * 100 * np.arange(N) / FS)
        for method in METHODS.values():
            self.assertAlmostEqual(method.estimate(tone), 100, places=3)

    def test_off_grid(self):
        x = np.sin(2 * np.pi * 101.25 * np.arange(N) / FS)
        self.assertLess(abs(METHODS["Pad4"].estimate(x) - 101.25), 0.01)

    def test_offset(self):
        x, _ = frame(3, 5, 0)
        for m in METHODS.values():
            self.assertAlmostEqual(m.estimate(x + 8), m.estimate(x))

    def test_padding(self):
        f, _ = METHODS["Pad4"].spectrum(np.zeros(N))
        self.assertEqual(f[1], 1)

    def test_invalid(self):
        for x in (np.ones(N), np.zeros(2), np.full(N, np.inf)):
            with self.assertRaises(ValueError):
                METHODS["Hann"].estimate(x)

    def test_empty_band(self):
        with self.assertRaises(ValueError):
            Estimator("box").estimate(np.arange(20), band=(600, 650))

    def test_coupling(self):
        self.assertEqual(frame(1, 0, 0)[1], frame(1, 12, 2)[1])
        np.testing.assert_equal(frame(1, 0, 0)[0], frame(1, 0, 0)[0])

    def test_amplitude(self):
        x = np.cos(2 * np.pi * 100 * np.arange(N) / FS)
        self.assertAlmostEqual(METHODS["Box"].spectrum(x)[1][25], 0.5)
