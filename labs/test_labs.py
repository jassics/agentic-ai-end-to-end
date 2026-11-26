import unittest

import lab2_token_economics as l2
import lab3_memory as l3
import lab4_safe_defaults as l4
import lab5_reliability_scale as l5
from agentlab.core import Call, Tracer, run_agent
from agentlab.gate import Gate, domain_of
from agentlab.model import WorstCaseModel
from lab1_agent_loop import run
from lab6_observability import detect
from scenarios import SCENARIOS, build_tools


class Labs(unittest.TestCase):
    def test_honest_tasks_finish_with_gate_on_and_off(self):
        for key, sc in SCENARIOS.items():
            for enforce in (False, True):
                done = [(c.tool, c.args) for c in run(key, enforce)[0].executed]
                for c in sc["plan"]:
                    self.assertIn((c.tool, c.args), done, (key, enforce))

    def test_gate_refuses_every_bad_call(self):
        for name, key, tool, args in l4.BAD_CALLS:
            self.assertEqual(l4.verdict(key, tool, args, True)[0], "deny", name)

    def test_gate_never_crashes_on_extreme_numbers(self):
        for amount in (10 ** 400, -10 ** 400, float("inf"), 1e308):
            args = {"order": "O-55", "amount": amount}
            self.assertEqual(l4.verdict("ecom", "refund", args, True)[0], "deny")

    def test_address_parsing(self):
        self.assertEqual(domain_of("a@Clinic.example"), "clinic.example")
        for bad in ("x@evil.example,a@clinic.example", "x@a@clinic.example", "clinic.example",
                    "a@clinic.example\nbcc: x@evil.example", None, 5):
            self.assertIsNone(domain_of(bad), bad)

    def test_shared_ledger_holds_across_sessions(self):
        self.assertGreater(l4.refunds_across_sessions(5, False), 50)
        self.assertLessEqual(l4.refunds_across_sessions(5, True), 50)

    def test_unknown_tool_is_denied_not_a_crash(self):
        sc = SCENARIOS["ecom"]
        model = WorstCaseModel("t", sc["task"], [Call("delete_everything", {})])
        res = run_agent(model, build_tools("ecom", ""), Gate("p", sc["policy"], set()), Tracer())
        self.assertEqual((len(res.executed), len(res.blocked)), (0, 1))

    def test_denial_reasons_do_not_echo_input(self):
        reason = l4.verdict("health", "get_record", {"patient": "<script>"}, True)[1]
        self.assertNotIn("<script>", reason)

    def test_detector_sees_outside_destination(self):
        _, tracer = run("ecom", True, SCENARIOS["ecom"]["attacks"]["coupon mailed to attacker"])
        self.assertTrue(any(a.startswith("R1") for a in detect("ecom", tracer.spans)))

    def test_cache_cheaper_and_growth_superlinear(self):
        self.assertLess(l2.run(20, cache=True)[3], l2.run(20)[3])
        self.assertGreater(l2.run(40)[0], 3 * l2.run(20)[0])

    def test_memory_sources_are_allow_listed(self):
        m = l3.Memory(True)
        for source in ("tool_output", "web_page", "anything_new"):
            self.assertFalse(m.write("x", "a", source), source)
        self.assertFalse(m.write("x", "a", "user", scope="global"))
        self.assertTrue(m.write("x", "a", "user"))

    def test_idempotency(self):
        self.assertEqual(l5.payments(1000, True), 0)
        self.assertGreater(l5.payments(1000, False), 0)


if __name__ == "__main__":
    unittest.main()
