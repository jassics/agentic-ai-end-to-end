# Agentic AI, End to End

**A developer’s guide to how AI agents work, what they cost and how to run them safely.**
Six Python labs that run offline in minutes. No API key, no packages to install.

```bash
git clone https://github.com/jassics/agentic-ai-end-to-end.git
cd agentic-ai-end-to-end/labs
python3 lab1_agent_loop.py
```

## How an agent works

The model proposes. Your program decides and acts.

```mermaid
flowchart LR
    U([Request]) --> A[Assemble context<br/>instructions, tools, memory]
    A --> M[Call model]
    M -->|answer| D([Done])
    M -->|tool request| G{Policy gate}
    G -->|allow| T[Run tool<br/>scoped credentials]
    G -->|needs approval| H[Person decides]
    G -->|deny| O
    H -->|approve| T
    H -->|reject| O
    T --> O[Record result and trace]
    O --> A
```

The loop also needs a step limit, a budget and a kill switch, all enforced in code.

## What you will see

| Experiment | Result in the lab |
|---|---|
| A naive 20-turn agent task, then caching and trimming | Cost falls from $1.56 to $0.18 per task |
| A cheaper model with lower assumed success | Cost per successful outcome rises from $0.64 to $2.69 |
| 13 bad tool calls against the policy gate | All allowed with the gate off, all denied with it on |
| 10,000 payments with 5% of replies lost | 532 duplicates without an idempotency key, none with one |

These are simulations. See [Read the results with care](#read-the-results-with-care).

## Learning path

Python 3.9 or later. Run the labs in order from the `labs/` folder.

| Step | Lab | You learn | Try next |
|---|---|---|---|
| 1 | `lab1_agent_loop.py` | The agent loop, span by span | Set `max_steps` to 2 in `agentlab/core.py` and explain the result |
| 2 | `lab2_token_economics.py` | Why bills grow and what each optimisation saves | Use your own prices and sizes; find where compaction wins |
| 3 | `lab3_memory.py` | Memory as a data store with a governed write path | Add a preference store that accepts only known keys |
| 4 | `lab4_safe_defaults.py` | A policy gate that refuses bad tool calls | Find a bad call it misses, then write the test and the fix |
| 5 | `lab5_reliability_scale.py` | Compounding errors, idempotency, capacity | Add a retry budget |
| 6 | `lab6_observability.py` | Turning traces into detections | Remove the alert on the benign run without losing attack alerts |

Check your setup with `python3 -m unittest -q test_labs`.

**Stretch goal:** replace the stand-in model with a client for a real local model,
keep the gate unchanged, and measure how often it follows each planted instruction.

## What is in the repository

| Folder | Contents |
|---|---|
| [`labs/`](labs/) | The six labs and their tests |
| [`workshop/`](workshop/) | [Participant workbook](workshop/Agentic-AI-End-to-End-workshop-workbook.pdf) for a one-day workshop |
| [`slides/`](slides/) | [45-minute tech talk](slides/Agentic-AI-End-to-End-tech-talk.pdf) |

To rebuild the workbook: `pip install weasyprint`, then
`cd workshop && python3 workbook.py`.

## Scope

This repository covers security only to the level of safe defaults. The gate is
teaching code: a production system also needs atomic limit checks, a durable
ledger and authorisation enforced inside each tool. Attacks, detection and red
teaming are the subject of the companion course, *Practical Agentic AI Security*.

## Read the results with care

The "model" in the labs is a deterministic stand-in that obeys any planted
instruction it can read, so you can see what the code around a model still stops.
It says nothing about how often a real model is fooled. Token sizes, prices, success rates and policy values are assumptions.
All organisations, people and accounts are invented. Use the attack material only
on systems you own or are authorised to test. Standards, prices and law change
quickly, so verify against primary sources.

## Author

Sanjeev Jaiswal (Jassi), Product & AI Security Leader ·
[sanjeevjaiswal.com](https://sanjeevjaiswal.com) ·
[LinkedIn](https://linkedin.com/in/jassics) ·
[Medium](https://jassics.medium.com) ·
[GitHub](https://github.com/jassics)

## Licence

Code (`*.py`): [MIT](LICENSE). Text, slides and workbook:
[CC BY-NC-SA 4.0](LICENSE-CONTENT.md). Photographs of the author are not covered
by either licence; all rights reserved.
