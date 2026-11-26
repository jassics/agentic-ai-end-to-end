"""Lab 5: compounding failure, safe retries, and capacity under token limits."""
import random


def chain(p, n, retries=0, detect=0.9):
    """Success of n steps when a verifier catches a failed step with prob. detect."""
    q = 1 - p
    caught = q * detect
    step = p * sum(caught ** r for r in range(retries + 1))
    return step ** n


def payments(n, idempotent, seed=7, lost_reply=0.05):
    """The write succeeds but the reply is lost, so the agent retries."""
    rng, ledger, keys = random.Random(seed), 0, set()
    for task in range(n):
        for attempt in range(3):
            if not (idempotent and task in keys):
                ledger += 1
                keys.add(task)
            if rng.random() > lost_reply:
                break
    return ledger - n


def capacity(tpm_limit, tokens_per_task, tasks_per_min, seconds_per_task):
    need = tokens_per_task * tasks_per_min
    return need, need / tpm_limit, tpm_limit / tokens_per_task, tasks_per_min * seconds_per_task / 60


def main():
    print("1) End-to-end success = per-step success ^ steps")
    print(f"{'per step':>9}" + "".join(f"{n:>9} st" for n in (3, 10, 20, 50)))
    for p in (0.90, 0.95, 0.99, 0.999):
        print(f"{p:>9.1%}" + "".join(f"{chain(p, n):>12.1%}" for n in (3, 10, 20, 50)))
    print("\n2) Add a step verifier (catches 90% of bad steps) and 2 retries")
    for p in (0.90, 0.95, 0.99):
        print(f"per step {p:.0%}, 20 steps: {chain(p, 20):.1%} -> {chain(p, 20, retries=2):.1%}")
    print("\n3) 10,000 payments, 5% of replies lost, up to 3 attempts")
    print(f"duplicate payments without idempotency key: {payments(10_000, False)}")
    print(f"duplicate payments with idempotency key   : {payments(10_000, True)}")
    print("\n4) Capacity: limit 4,000,000 tokens/min, 90 s per task")
    for label, tpt in (("naive 20-turn task", 750_000), ("optimised task", 150_000)):
        need, util, max_rate, inflight = capacity(4_000_000, tpt, 20, 90)
        print(f"{label:<20} demand {need:>11,} tok/min = {util:>5.0%} of limit | "
              f"max {max_rate:>5.1f} tasks/min | {inflight:.0f} tasks in flight at 20/min")


if __name__ == "__main__":
    main()
