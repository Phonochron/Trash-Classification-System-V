import unittest

import numpy as np

from scripts.evaluate_calibration import metrics, probabilities


class CalibrationTests(unittest.TestCase):
    def test_metrics_with_uniform_predictions(self):
        logits = np.zeros((2, 6))
        labels = np.array([0, 1])
        result = metrics(logits, labels, 1.0)
        np.testing.assert_allclose(probabilities(logits, 1.0).sum(axis=1), 1)
        self.assertEqual(result["samples"], 2)
        self.assertEqual(result["accuracy"], 0.5)
        self.assertAlmostEqual(result["nll"], np.log(6))
        self.assertAlmostEqual(result["ece_10_bins"], 0.5 - 1 / 6)
        self.assertEqual(result["wrong_above_90_percent"], 0)


if __name__ == "__main__":
    unittest.main()
