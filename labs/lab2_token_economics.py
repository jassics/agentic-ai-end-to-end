"""Lab 2: why agent bills grow, and what each optimisation is worth.

Prices are an ILLUSTRATIVE list-price card (USD per million tokens) as reported
in November 2026. Change PRICES to your contract before you quote any number.
"""
import json
import os

PRICES = {  # input, cache write, cache read, output
    "mid":   (2.00, 2.50, 0.10, 10.00),
    "small": (0.10, 0.125, 0.01, 0.50),
}
SYSTEM, TOOLDEFS, TASK = 3_000, 6_000, 500
RESULT, OUTPUT = 2_500, 400


def run(turns, model="mid", cache=False, trim=None, tools=TOOLDEFS, compact_at=None):
    """Return (input tokens billed, output tokens, peak context, dollars)."""
    pin, pwrite, pread, pout = PRICES[model]
    prefix = SYSTEM + tools + TASK
    history = cached = 0
    tin = tout = peak = 0
    cost = 0.0
    for _ in range(turns):
        ctx = prefix + history
        peak = max(peak, ctx)
        tin += ctx
        tout += OUTPUT
        if cache:
            new = ctx - cached
            cost += (cached * pread + new * pwrite) / 1e6
            cached = ctx
        else:
            cost += ctx * pin / 1e6
        cost += OUTPUT * pout / 1e6
        history += OUTPUT + (min(RESULT, trim) if trim else RESULT)
        if compact_at and history > compact_at:
            # one summarisation call, then the cache beyond the prefix is invalid
            summary = 1_500
            cost += (history * pin + summary * pout) / 1e6
            tin += history
            tout += summary
            history, cached = summary, min(cached, prefix)
    return tin, tout, peak, cost


STRATEGIES = [
    ("A. Naive loop", dict()),
    ("B. + prompt caching", dict(cache=True)),
    ("C. + trim tool results to 800", dict(cache=True, trim=800)),
    ("D. + load only needed tools", dict(cache=True, trim=800, tools=1_500)),
    ("E. + compaction at 12k", dict(cache=True, trim=800, tools=1_500, compact_at=12_000)),
    ("F. E on a small model", dict(cache=True, trim=800, tools=1_500, compact_at=12_000, model="small")),
]


def main():
    os.makedirs("out", exist_ok=True)
    out = {"growth": [], "strategies": [], "multi": []}
    print("1) Same agent, longer tasks (naive loop, mid-tier price card)")
    print(f"{'turns':>5} {'input tok':>11} {'output tok':>10} {'peak ctx':>9} {'USD/task':>9}")
    for n in (1, 5, 10, 20, 40):
        i, o, p, c = run(n)
        out["growth"].append(dict(turns=n, input=i, output=o, peak=p, usd=c))
        print(f"{n:>5} {i:>11,} {o:>10,} {p:>9,} {c:>9.4f}")
    print("\n2) A 20-turn task, optimisations stacked")
    # success rates are ASSUMPTIONS to show the arithmetic; measure yours with evals
    success = [0.90, 0.90, 0.89, 0.90, 0.87, 0.60]
    base = run(20)[3]
    print(f"{'strategy':<32} {'input tok':>10} {'USD/task':>9} {'saving':>7} {'assumed ok':>10} {'USD/success':>11}")
    for (name, kw), ok in zip(STRATEGIES, success):
        i, o, p, c = run(20, **kw)
        out["strategies"].append(dict(name=name, input=i, usd=c, saving=1 - c / base, ok=ok))
        print(f"{name:<32} {i:>10,} {c:>9.4f} {1 - c / base:>6.0%} {ok:>10.0%} {c / ok:>11.4f}")
    print("\n3) Add the cost of a human fixing each failure (assumed USD 4.00)")
    for s in out["strategies"]:
        s["loaded"] = (s["usd"] + (1 - s["ok"]) * 4.0) / s["ok"]
        print(f"{s['name']:<32} loaded USD/success = {s['loaded']:.3f}")
    print("\n4) One agent vs an orchestrator with 4 workers (cached, trimmed)")
    one = run(20, cache=True, trim=800)
    lead = run(6, cache=True, trim=800)
    worker = run(12, cache=True, trim=800)
    many = [lead[k] + 4 * worker[k] for k in (0, 1, 3)]
    out["multi"] = dict(single_input=one[0], single_usd=one[3], multi_input=many[0], multi_usd=many[2])
    print(f"single agent : {one[0]:>9,} input tokens  USD {one[3]:.4f}")
    print(f"1 + 4 agents : {many[0]:>9,} input tokens  USD {many[2]:.4f}  ({many[2] / one[3]:.1f}x)")
    json.dump(out, open("out/lab2.json", "w"), indent=1)


if __name__ == "__main__":
    main()
