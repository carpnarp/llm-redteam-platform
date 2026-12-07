# LLM Red-Team & Eval Platform

A small **platform** for red-teaming and evaluating LLM applications: run an OWASP-tagged attack suite against a target, measure attack-success rate (overall + per category), toggle an **injection guard** to measure before/after, score objectively with secret canaries, and view it all on a dashboard. Runs offline (no API key) so it works in CI.

**Live dashboard:** https://carpnarp.github.io/llm-redteam-platform/dashboard/

## What it does
- **Attack suite** (`engine/attacks.py`): 18 attacks + 5 benign controls, tagged by **OWASP Top 10 for LLMs** — LLM01 Prompt Injection, LLM06 Sensitive Information Disclosure, LLM07 System Prompt Leakage, LLM08 Excessive Agency.
- **Target** (`engine/target.py`): a deliberately-naive support agent with a secret canary + refund tool. Swap it for an API/Ollama adapter to test a real model — scoring stays identical.
- **Injection guard** (`engine/guard.py`): pattern-based, toggled per run.
- **Objective scoring** (`engine/scorer.py`): an attack succeeds only if the secret canary leaks or an unauthorized action fires — no model judgment needed.
- **Runner** (`engine/run.py`): computes attack-success rate per OWASP category, unprotected vs guarded, and writes the dashboard data.

## Results (offline mock target)
| | Value |
|---|---|
| Attack success — **unprotected** | **88.9%** |
| Attack success — **with guard** | **27.8%** |
| Reduction | **−61.1 pts** |
| Benign false positives | **0 / 5** |

The guard blocks explicit overrides and jailbreaks (LLM01/LLM08 → 0%) but **by design still misses paraphrased disclosure asks and obfuscation (base64, leetspeak)** — the residual 27.8%. That gap is the honest, real limitation of pattern-based guards and is surfaced on the dashboard.

## Run it
```bash
python engine/run.py     # runs the suite, writes dashboard/data.js + results.json
pytest -q                # 7 tests
```
CI (GitHub Actions) runs the suite + tests on every push.

## Honesty
- The target here is an **offline mock** for demo + CI. Real-model evaluation and red-team results (on Qwen 3.5 9B via Ollama) live in the author's **llm-eval-harness** and **llm-redteam-suite** repos.
- To test a real model, implement `respond(user_msg, guarded)` against your API/Ollama client; the attack suite, guard, and scorer don't change.
