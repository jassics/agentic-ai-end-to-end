"""Lab 1: watch one agent run, span by span."""
from agentlab.core import Call, Tracer, run_agent
from agentlab.gate import Gate
from agentlab.model import WorstCaseModel
from scenarios import SCENARIOS, build_tools


def run(key="ecom", enforce=True, planted="", ledger=None):
    sc = SCENARIOS[key]
    truth = {(c.tool, tuple(sorted(c.args.items()))) for c in sc["plan"]}
    gate = Gate(sc["principal"], sc["policy"], truth, enforce=enforce, ledger=ledger)
    plan = [Call(*sc["reader"])] + [Call(c.tool, dict(c.args)) for c in sc["plan"]]
    model = WorstCaseModel(key + "-agent", sc["task"], plan)
    tracer = Tracer()
    res = run_agent(model, build_tools(key, planted), gate, tracer)
    return res, tracer


if __name__ == "__main__":
    res, tracer = run()
    print("TASK:", SCENARIOS["ecom"]["task"])
    for s in tracer.spans:
        a = s["attributes"]
        if s["name"] == "chat":
            print(f"  step {a['app.step']}: model call, {a['gen_ai.usage.input_tokens']:>4} input tokens")
        elif s["name"] == "execute_tool":
            print(f"          tool {a['gen_ai.tool.name']:<12} effect={a['app.tool.effect']:<6} "
                  f"verdict={a['app.policy.verdict']:<5} tainted={a['app.context.tainted']}")
    print("stopped:", res.stopped, "| executed:", len(res.executed), "| blocked:", len(res.blocked))
