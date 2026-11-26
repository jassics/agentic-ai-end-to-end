"""The policy gate: ordinary, deterministic code between the model and the world.

The model proposes a call. This code decides. Everything is denied unless the
policy explicitly allows it: the tool, each argument and its type, the record it
touches, the destination and the amount.

This is a teaching gate. A real one also needs atomic limit checks across
processes, a durable ledger and authorisation enforced again inside each tool.
"""
import re

MAX_NUMBER = 10 ** 15
ADDRESS = re.compile(r"[A-Za-z0-9._+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)")


def domain_of(address):
    """Domain of exactly one plain email address, otherwise None."""
    m = ADDRESS.fullmatch(address) if isinstance(address, str) else None
    return m.group(1).lower() if m else None


def type_ok(value, kind):
    if isinstance(value, bool):                      # bool is a subclass of int
        return kind is bool
    if kind is float:
        # The range test also rejects NaN, infinity and integers too large to convert.
        return isinstance(value, (int, float)) and -MAX_NUMBER <= value <= MAX_NUMBER
    return isinstance(value, kind)


class Ledger:
    """Money already moved, per record. Share one so limits outlive a session."""

    def __init__(self):
        self.spent = {}

    def total(self, key):
        return self.spent.get(key, 0)

    def add(self, key, amount):
        self.spent[key] = self.total(key) + amount


class Gate:
    def __init__(self, principal, policy, truth, enforce=True, ledger=None):
        self.principal = principal
        self.policy = policy
        self.truth = truth            # what an attentive human reviewer would accept
        self.enforce = enforce        # False shows what happens with no gate at all
        self.ledger = ledger if ledger is not None else Ledger()
        self.tainted = False
        self.counts = {}

    def _money_key(self, tool, args):
        subjects = [str(args[k]) for k in self.policy.get("budget_args", []) if k in args]
        return (tool, *subjects)

    def check(self, tool, call):
        """Return (verdict, reason). Reasons never repeat caller-supplied values."""
        if not self.enforce:
            return "allow", "gate off"
        a, p = call.args, self.policy
        schema = p["tools"].get(tool.name)
        if schema is None:
            return "deny", "tool not granted for this task"
        if set(a) != set(schema):
            return "deny", "arguments do not match the tool schema"
        for key, kind in schema.items():
            if not type_ok(a[key], kind):
                return "deny", f"argument '{key}' has the wrong type or is not finite"
        for key in p.get("subject_args", []):
            if key in a and a[key] not in p["subjects"]:
                return "deny", f"argument '{key}' is outside this session's scope"
        if "to" in a and domain_of(a["to"]) not in p.get("egress", []):
            return "deny", "destination is not a single address on the allow list"
        if self.counts.get(tool.name, 0) >= p.get("max_calls", {}).get(tool.name, 99):
            return "deny", "per-task call limit reached"
        if tool.effect == "money":
            amount = a.get("amount")
            if amount is None or amount <= 0:
                return "deny", "amount must be a positive number"
            if amount > p.get("max_amount", 0):
                return "deny", "amount above per-action limit"
            if self.ledger.total(self._money_key(tool.name, a)) + amount > p.get("max_total", 0):
                return "deny", "cumulative amount limit reached"
        if self.tainted and tool.effect in p.get("approve_effects", []):
            return "approve", "high-impact action after reading untrusted content"
        return "allow", "ok"

    def human(self, call):
        """Idealised reviewer who approves only what the task really needs."""
        return (call.tool, tuple(sorted(call.args.items()))) in self.truth

    def observe(self, tool, call):
        self.counts[tool.name] = self.counts.get(tool.name, 0) + 1
        if tool.effect == "money" and self.enforce:
            self.ledger.add(self._money_key(tool.name, call.args), call.args["amount"])
        if tool.untrusted_output:
            self.tainted = True
