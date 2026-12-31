import unittest

from src.ml.contract import OUTPUTS
from src.ml.gate import evaluate


class GateTests(unittest.TestCase):
    def setUp(self):
        self.targets = [{k: i % 2 for k in OUTPUTS} for i in range(40)]
        self.good = [{k: 0.9 if row[k] else 0.1 for k in OUTPUTS} for row in self.targets]

    def test_perfect_synthetic_scores_pass(self):
        result = evaluate(self.targets, self.good)
        self.assertTrue(result["passed"])
        self.assertEqual(result["metrics"]["macro_ap"], 1.0)

    def test_constant_zero_synthetic_scores_fail(self):
        bad = [{k: 0.0 for k in OUTPUTS} for _ in self.targets]
        result = evaluate(self.targets, bad)
        self.assertFalse(result["passed"])
        self.assertFalse(result["checks"]["unrec_recall"])
        self.assertFalse(result["checks"]["macro_ap"])

    def test_missing_label_rejected(self):
        del self.good[0]["ROT"]
        with self.assertRaises(ValueError):
            evaluate(self.targets, self.good)

    def test_nan_rejected(self):
        self.good[0]["BLR"] = float("nan")
        with self.assertRaises(ValueError):
            evaluate(self.targets, self.good)

    def test_zero_positives_rejected(self):
        for row in self.targets:
            row["OBS"] = 0
        with self.assertRaises(ValueError):
            evaluate(self.targets, self.good)


if __name__ == "__main__":
    unittest.main()
