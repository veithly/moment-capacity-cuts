import itertools
import random
import unittest
from dataclasses import replace
from moment_capacity import Spectrum, verify


class MomentTests(unittest.TestCase):
    def test_exhaustive(self):
        rng = random.Random(8741)
        for _ in range(600):
            values = [rng.randrange(-12, 13) for _ in range(rng.randrange(7))]
            obj = Spectrum(values)
            cap, count = rng.randrange(4), rng.randrange(9)
            possible = [
                sum(v*m for v, m in zip(set(values), counts))
                for counts in itertools.product(range(cap+1), repeat=len(set(values)))
                if sum(counts) == count
            ]
            for total in range(-48, 49, 4):
                cert = obj.cut(count, total, cap)
                self.assertEqual(cert is None,
                                 bool(possible) and min(possible) <= total <= max(possible))
                if cert is not None:
                    self.assertTrue(verify(values, count, total, cap, cert))
                    self.assertFalse(verify(values, count, total, cap,
                                            replace(cert, limit=cert.limit+1)))

    def test_no_existence_claim(self):
        self.assertIsNone(Spectrum([2, 4]).cut(1, 3, 1))
        self.assertEqual(Spectrum([2, 4]).least_uncut(1, 3), 1)

    def test_zero(self):
        self.assertEqual(Spectrum([]).least_uncut(0, 0), 0)
        self.assertIsNone(Spectrum([]).least_uncut(1, 0))
        self.assertIsNone(Spectrum([]).least_uncut(0, -2))

    def test_large(self):
        z = 10**500
        self.assertEqual(Spectrum([z]).least_uncut(z, z*z), z)
        self.assertIsNone(Spectrum([z]).least_uncut(z, z*z-1))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Spectrum([3]).cut(-1, 2, 0)
        with self.assertRaises(TypeError):
            Spectrum([3.0])
