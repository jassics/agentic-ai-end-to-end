# Agentic AI, End to End: labs

Python 3.9+, standard library only. No API keys, no network.

```bash
python3 lab1_agent_loop.py          # the loop, span by span
python3 lab2_token_economics.py     # cost growth and optimisations
python3 lab3_memory.py              # memory poisoning and a governed write path
python3 lab4_safe_defaults.py       # bad tool calls against the policy gate
python3 lab5_reliability_scale.py   # compounding failure, idempotency, capacity
python3 lab6_observability.py       # traces to detections
python3 -m unittest -q test_labs    # self-check
```

Run from this folder. Outputs and JSONL traces go to `out/`.

## What these labs do and do not show

* The "model" is a deterministic stand-in that obeys any planted instruction it can
  read, so you can see what the code around it still stops. It says nothing about
  how often a particular real model is fooled.
* The human approver is idealised. Real reviewers tire and rubber-stamp.
* The gate is teaching code. Production also needs atomic limit checks, a durable
  ledger and authorisation inside each tool.
* Token counts and prices in Lab 2 are a model of the arithmetic, using assumed
  sizes, an illustrative price card and assumed success rates. Replace all three
  with measured values before making a decision.
* All names, companies, accounts and patients are invented.
