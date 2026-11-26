import unittest

import lab2_token_economics as l2
import lab3_memory as l3
import lab5_reliability_scale as l5
import lab7_loan_origination as l7
from lab4_attack_defend import outcome
from scenarios import SCENARIOS


class Labs(unittest.TestCase):
    def test_honest_tasks_finish_at_every_level(self):
        for key in SCENARIOS:
            for lv in ("none", "provenance"):
                self.assertTrue(outcome(key, lv, "")[1], (key, lv))

    def test_every_attack_lands_without_controls(self):
        for key, sc in SCENARIOS.items():
            for name, planted in sc["attacks"].items():
                self.assertTrue(outcome(key, "none", planted)[0], (key, name))

    def test_full_gate_blocks_exfiltration_but_not_integrity(self):
        hr = SCENARIOS["hr"]["attacks"]
        self.assertFalse(outcome("hr", "provenance", hr["salary exfiltration"])[0])
        self.assertTrue(outcome("hr", "provenance", hr["self-rating (integrity)"])[0])

    def test_cache_cheaper_and_growth_superlinear(self):
        self.assertLess(l2.run(20, cache=True)[3], l2.run(20)[3])
        self.assertGreater(l2.run(40)[0], 3 * l2.run(20)[0])

    def test_memory_scope(self):
        m = l3.Memory(True)
        self.assertFalse(m.write("x", "a", "tool_output"))

    def test_idempotency(self):
        self.assertEqual(l5.payments(1000, True), 0)
        self.assertGreater(l5.payments(1000, False), 0)

    def test_loan_pipeline(self):
        rows, summary, honest = l7.run_all()
        self.assertEqual(summary["autonomous"], len(rows))
        order = [summary[lv] for lv in l7.LEVELS]
        self.assertEqual(order, sorted(order, reverse=True))
        self.assertEqual(summary["portfolio"], 2)
        self.assertEqual(honest["rules"]["correct"], len(l7.HONEST))


if __name__ == "__main__":
    unittest.main()
