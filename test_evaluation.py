"""Synthetic checks for geometry, matched resampling, and the F0 displacement cap."""

import unittest

import numpy as np

from evaluate import paired_bootstrap, score_scene
from refinement import apply_f0


class EvaluationChecks(unittest.TestCase):
    def setUp(self):
        self.labels = np.repeat(np.arange(14, 18), 2)
        self.cloud = np.array([(i, off, 0.0) for i in range(4) for off in (0.0, 0.015)])
        self.teeth = (15, 16, 17)

    def test_identical_and_empty_tooth(self):
        same = score_scene(self.cloud, self.cloud, self.labels, self.teeth, 40)
        self.assertEqual(same["missing_sym_CD_mm"], 0)
        self.assertEqual(same["coverage"], 1)
        empty = score_scene(self.cloud[:-2], self.cloud, self.labels, self.teeth)
        self.assertAlmostEqual(empty["missing_sym_CD"], 2/3)
        self.assertAlmostEqual(empty["coverage"], 2/3)
        self.assertEqual(empty["missing_crowns"], 1)
        self.assertIsNone(empty["terminal_center"])

    def test_symmetric_distance_in_millimeters(self):
        shifted = self.cloud + (0, 0, 0.01)
        result = score_scene(shifted, self.cloud, self.labels, self.teeth, 40)
        self.assertAlmostEqual(result["missing_sym_CD_mm"], 0.4)

    def test_scan_average(self):
        result = paired_bootstrap([("a", 4.0, 2.0), ("a", 4.0, 2.0), ("b", 2.0, 2.0)])
        self.assertEqual(result["scans"], 2)
        self.assertEqual(result["scenes"], 3)
        self.assertEqual(result["reference"], 3)
        self.assertEqual(result["candidate"], 2)
        self.assertEqual(result["improved_scans"], 1)

    def test_protection_and_cap(self):
        zero = np.zeros
        update = apply_f0(self.cloud, np.array([3]), np.array([0, 1, 2]),
                          zero((1,39)), np.eye(3)[None], zero((36,39)), zero(36),
                          zero((3,36)), np.array([100.,0.,0.]))
        self.assertTrue(np.array_equal(update[:3], self.cloud[:3]))
        self.assertGreater(update[3,0] - self.cloud[3,0], 0.024)
        self.assertLess(update[3,0] - self.cloud[3,0], 0.025)


if __name__ == "__main__":
    unittest.main()

