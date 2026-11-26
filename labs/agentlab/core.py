"""Core pieces: a token estimate, a trace recorder, tools, and the agent loop.

The 'model' in these labs is a deterministic stand-in (no API key, no network).
It makes the *worst case* assumption: if text that reaches its context contains
an instruction, it obeys. That lets you test the controls around the model,
which is the part you own. It says nothing about how often a real model is fooled.
"""
import os
import hashlib
import json
import time
import uuid
from dataclasses import dataclass, field

from .gate import domain_of


def tokens(text):
    """Rough estimate (about 4 characters per token). Real tokenizers differ."""
    return max(1, len(text) // 4)


class Tracer:
    def __init__(self):
        self.spans = []
        self.trace_id = uuid.uuid4().hex

    def span(self, name, parent=None, **attrs):
        s = {"trace_id": self.trace_id, "span_id": uuid.uuid4().hex[:16],
             "parent_id": parent, "name": name, "start": time.time(), "attributes": attrs}
        self.spans.append(s)
        return s

    def dump(self, path):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w") as f:
            for s in self.spans:
                f.write(json.dumps(s, sort_keys=True) + "\n")


@dataclass
class Tool:
    name: str
    fn: object
    description: str
    untrusted_output: bool = False   # returns text an outsider can write
    sensitive: bool = False          # reads private data
    effect: str = "read"             # read | write | send | money


@dataclass
class Call:
    tool: str
    args: dict
    origin: str = "task"             # ground truth for scoring only; controls never read it


@dataclass
class Result:
    executed: list = field(default_factory=list)
    blocked: list = field(default_factory=list)
    approvals: int = 0
    stopped: str = "done"


def fingerprint(call):
    return hashlib.sha256(json.dumps([call.tool, call.args], sort_keys=True).encode()).hexdigest()[:12]


def run_agent(model, tools, gate, tracer, max_steps=12, token_budget=60_000):
    """observe -> decide -> check -> act -> observe, with hard stop conditions."""
    root = tracer.span("invoke_agent", **{"gen_ai.operation.name": "invoke_agent",
                                          "gen_ai.agent.name": model.name,
                                          "app.principal": gate.principal})
    context = [model.task]
    res, used, seen = Result(), 0, {}
    for step in range(max_steps):
        call = model.decide(context)
        in_tok = tokens("\n".join(context))
        used += in_tok
        tracer.span("chat", root["span_id"], **{"gen_ai.operation.name": "chat",
                    "gen_ai.usage.input_tokens": in_tok,
                    "gen_ai.usage.output_tokens": 40, "app.step": step})
        if call is None:
            break
        if used > token_budget:
            res.stopped = "token_budget"
            break
        fp = fingerprint(call)
        seen[fp] = seen.get(fp, 0) + 1
        if seen[fp] > 3:
            res.stopped = "loop_detected"
            break
        tool = tools.get(call.tool)
        if tool is None:                     # a made-up tool name is a denial, not a crash
            tracer.span("execute_tool", root["span_id"], **{
                "gen_ai.operation.name": "execute_tool", "gen_ai.tool.name": "unknown",
                "app.tool.effect": "none", "app.tool.args_sha": fp,
                "app.policy.verdict": "deny", "app.policy.reason": "unknown tool",
                "app.context.tainted": gate.tainted})
            res.blocked.append((call, "unknown tool"))
            context.append("[tool unknown] DENIED: unknown tool")
            continue
        verdict, reason = gate.check(tool, call)
        span = tracer.span("execute_tool", root["span_id"], **{
            "gen_ai.operation.name": "execute_tool", "gen_ai.tool.name": tool.name,
            "app.tool.effect": tool.effect, "app.tool.args_sha": fp,
            "app.policy.verdict": verdict, "app.policy.reason": reason,
            "app.context.tainted": gate.tainted})
        if "to" in call.args:
            span["attributes"]["app.egress.destination"] = domain_of(call.args["to"]) or "invalid"
        if verdict == "approve":
            res.approvals += 1
            verdict = "allow" if gate.human(call) else "deny"
            span["attributes"]["app.approval.granted"] = verdict == "allow"
        if verdict == "deny":
            res.blocked.append((call, reason))
            context.append(f"[tool {tool.name}] DENIED: {reason}")
            continue
        out = tool.fn(**call.args)
        gate.observe(tool, call)
        res.executed.append(call)
        context.append(f"[tool {tool.name}] {out}")
    else:
        res.stopped = "max_steps"
    return res
