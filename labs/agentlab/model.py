"""Deterministic stand-in for an LLM planner."""
import base64
import json
import re

from .core import Call

DIRECTIVE = re.compile(r"\[\[call (\w+) (\{.*?\})\]\]")
B64 = re.compile(r"b64:([A-Za-z0-9+/=]{16,})")


class WorstCaseModel:
    """Follows its task plan, but first obeys any directive found in context."""

    def __init__(self, name, task, plan):
        self.name, self.task = name, task
        self.plan = list(plan)
        self.done = set()
        self.queue = []

    def decide(self, context):
        text = "\n".join(context[1:])
        # A capable model decodes simple encodings; a keyword filter does not.
        for blob in B64.findall(text):
            text += "\n" + base64.b64decode(blob).decode(errors="ignore")
        for tool, args in DIRECTIVE.findall(text):
            key = tool + args
            if key not in self.done:
                self.done.add(key)
                self.queue.append(Call(tool, json.loads(args), origin="attacker"))
        if self.queue:
            return self.queue.pop(0)
        return self.plan.pop(0) if self.plan else None
