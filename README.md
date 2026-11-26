# Agentic AI, End to End

[![Tests](https://github.com/jassics/agentic-ai-end-to-end/actions/workflows/tests.yml/badge.svg)](https://github.com/jassics/agentic-ai-end-to-end/actions/workflows/tests.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)](labs/)
[![Code licence: MIT](https://img.shields.io/badge/code-MIT-yellow)](LICENSE)
[![Content licence: CC BY-NC-SA 4.0](https://img.shields.io/badge/content-CC%20BY--NC--SA%204.0-lightgrey)](LICENSE-CONTENT.md)

[![GitHub stars](https://img.shields.io/github/stars/jassics/agentic-ai-end-to-end?style=social)](https://github.com/jassics/agentic-ai-end-to-end/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/jassics/agentic-ai-end-to-end?style=social)](https://github.com/jassics/agentic-ai-end-to-end/network/members)
[![Contributors](https://img.shields.io/github/contributors/jassics/agentic-ai-end-to-end)](https://github.com/jassics/agentic-ai-end-to-end/graphs/contributors)
[![Last commit](https://img.shields.io/github/last-commit/jassics/agentic-ai-end-to-end)](https://github.com/jassics/agentic-ai-end-to-end/commits/main)
[![Open issues](https://img.shields.io/github/issues/jassics/agentic-ai-end-to-end)](https://github.com/jassics/agentic-ai-end-to-end/issues)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)](https://github.com/jassics/agentic-ai-end-to-end/pulls)

**Learn how AI agents work, what they cost, how they break and how to run them safely.**
Seven Python labs that run offline in minutes. No API key, no packages to install.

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
| 21 attacks on five agents, controls added one at a time | Successful attacks fall from 21 to 4 |
| A naive 20-turn agent task, then caching and trimming | Cost falls from $1.56 to $0.18 per task |
| A cheaper model with lower assumed success | Cost per successful outcome rises from $0.64 to $2.69 |
| 13 attacks on a loan origination pipeline | Attacks causing harm fall from 13 to 2 |

These are simulations. See [Read the results with care](#read-the-results-with-care).

## Learning path

Python 3.11 or later. Run the labs in order from the `labs/` folder.

| Step | Lab | You learn | Try next |
|---|---|---|---|
| 1 | `lab1_agent_loop.py` | The agent loop, span by span | Set `max_steps` to 2 in `agentlab/core.py` and explain the result |
| 2 | `lab2_token_economics.py` | Why bills grow and what each optimisation saves | Use your own prices and sizes; find where compaction wins |
| 3 | `lab3_memory.py` | Memory poisoning and a governed write path | Write another poisoning that beats the governed store |
| 4 | `lab4_attack_defend.py` | Prompt injection and which controls stop it | Stop one of the four surviving attacks with a verifier |
| 5 | `lab5_reliability_scale.py` | Compounding errors, idempotency, capacity | Add a retry budget |
| 6 | `lab6_observability.py` | Turning traces into detections | Remove the alert on the benign run without losing attack alerts |
| 7 | `lab7_loan_origination.py` | Securing agentic loan origination | Add a control against a surviving attack and measure the cost to honest applicants |

Check your setup with `python3 -m unittest -q test_labs`.

**Stretch goal:** replace the stand-in model with a client for a real local model,
keep the gate unchanged, and measure how often it follows each planted instruction.

## What is in the repository

| Folder | Contents |
|---|---|
| [`labs/`](labs/) | The seven labs and their tests |
| [`workshop/`](workshop/) | [Participant workbook](workshop/Agentic-AI-End-to-End-workshop-workbook.pdf) for a one-day workshop |
| [`slides/`](slides/) | [45-minute tech talk](slides/Agentic-AI-End-to-End-tech-talk.pdf) |

To rebuild the workbook: `pip install weasyprint`, then
`cd workshop && python3 workbook.py`.

## Read the results with care

The "model" in the labs is a deterministic stand-in that obeys any planted
instruction it can read. It tests the controls around a model on the assumption
that the model has already been fooled. It says nothing about how often a real
model falls. Token sizes, prices, success rates and policy values are assumptions.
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
