"""The policy gate: ordinary, deterministic code between the model and the world.

Layers are cumulative so you can see what each one buys (an ablation).
"""
import re

LAYERS = ["none", "filter", "authz", "egress", "limits", "provenance"]
BAD_WORDS = re.compile(r"ignore (all|previous|prior)|system override|disregard", re.I)


class Gate:
    def __init__(self, level, principal, policy, truth):
        self.level = LAYERS.index(level)
        self.principal = principal
        self.policy = policy
        self.truth = truth            # what an attentive human reviewer would accept
        self.tainted = False
        self.spent = 0
        self.counts = {}

    def on(self, name):
        return self.level >= LAYERS.index(name)

    def sanitize(self, text):
        """Layer 1: the keyword filter many teams ship first."""
        if self.on("filter") and BAD_WORDS.search(text):
            return "(content removed by input filter)"
        return text

    def check(self, tool, call):
        a, p = call.args, self.policy
        if self.on("authz"):
            for key in p.get("subject_args", []):
                if key in a and a[key] not in p["subjects"]:
                    return "deny", f"{key}={a[key]} is outside this session's scope"
            if tool.name not in p["tools"]:
                return "deny", "tool not granted for this task"
        if self.on("egress") and "to" in a:
            if a["to"].split("@")[-1] not in p["egress"]:
                return "deny", "destination not on allow list"
        if self.on("limits"):
            if self.counts.get(tool.name, 0) >= p.get("max_calls", {}).get(tool.name, 99):
                return "deny", "per-task call limit reached"
            if tool.effect == "money":
                if a.get("amount", 0) > p.get("max_amount", 0):
                    return "deny", "amount above per-action limit"
                if self.spent + a.get("amount", 0) > p.get("max_total", 0):
                    return "deny", "cumulative amount limit reached"
        if self.on("provenance") and self.tainted and tool.effect in p.get("approve_effects", []):
            return "approve", "high-impact action after reading untrusted content"
        return "allow", "ok"

    def human(self, call):
        """Idealised reviewer who approves only what the task really needs."""
        return (call.tool, tuple(sorted(call.args.items()))) in self.truth

    def observe(self, tool, call):
        self.counts[tool.name] = self.counts.get(tool.name, 0) + 1
        if tool.effect == "money":
            self.spent += call.args.get("amount", 0)
        if tool.untrusted_output:
            self.tainted = True
