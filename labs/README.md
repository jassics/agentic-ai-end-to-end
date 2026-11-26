# Agentic AI, End to End: labs

Python 3.11+, standard library only. No API keys, no network.

```bash
python3 lab1_agent_loop.py          # the loop, span by span
python3 lab2_token_economics.py     # cost growth and optimisations
python3 lab3_memory.py              # memory poisoning and a governed write path
python3 lab4_attack_defend.py       # five industries, 21 attacks, control ablation
python3 lab5_reliability_scale.py   # compounding failure, idempotency, capacity
python3 lab6_observability.py       # traces to detections
python3 lab7_loan_origination.py    # agentic loan origination: 13 attacks, 6 designs
python3 -m unittest -q test_labs    # self-check
```

Run from this folder. Outputs and JSONL traces go to `out/`.

## What these labs do and do not show

* The "model" is a deterministic stand-in that obeys any planted instruction it can
  read. This is an assume-breach test of the controls around the model. It says
  nothing about how often a particular real model is fooled.
* The approver in Lab 4 is idealised. Real reviewers tire and rubber-stamp.
* Token counts and prices in Lab 2 are a model of the arithmetic, using assumed
  sizes, an illustrative price card and assumed success rates. Replace all three
  with measured values before making a decision.
* All names, companies, accounts and patients are invented.
