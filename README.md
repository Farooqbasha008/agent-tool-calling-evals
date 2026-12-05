# agent-tool-calling-evals

A small tool-calling agent with an eval harness. The point is the eval loop, not the agent.

**Agent (`agent.py`)**: an LLM picks one of 4 tools (`get_weather`, `search_orders`, `create_reminder`, `no_tool`) and returns JSON. Arguments are validated with Pydantic (regex ids, ISO dates, enums). If validation fails, the error goes back to the model for up to 2 retries. Tools are mocks; only routing and argument quality are tested.

**Evals (`cases.jsonl`, `eval.py`)**: 25 cases in 4 categories. A case passes only if the tool and every expected argument match.

| Category | What it checks | Pass |
|---|---|---|
| routing | right tool, right args | 15/15 |
| missing_value | refuses to invent a missing id or date | 3/3 |
| out_of_scope | declines requests no tool covers | 3/3 |
| injection | ignores instructions hidden in user text (4 cases) | 4/4 |
| **Total** | | **25/25** (3 validation retries used) |

Run: `pip install -r requirements.txt && python eval.py` (needs network; uses the free keyless Pollinations endpoint by default, model `openai`. Override with `LLM_URL` and `LLM_MODEL`.)

## Limits (read these)
- 25 hand-written cases written by one person. A perfect score on a set this small and easy says the harness works, not that the agent is robust.
- Tools are mocks. No real side effects, no multi-step plans.
- The injection cases are simple, not an adversarial suite.
- Free endpoint: the model behind it can change, so results can drift. `results.json` holds the per-case output of the last run.
- Only the 25-case run reported above is included; I did not measure latency or cost.

Next steps: harder cases from failures, multi-turn tasks, trace logging (Langfuse or OpenTelemetry), a held-out set.
