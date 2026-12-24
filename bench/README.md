# bench

Runs τ²-bench `banking_knowledge` against the agent. Run from this folder.

```bash
bash scripts/fetch_tau2_data.sh   # once
export ANTHROPIC_API_KEY=... OPENAI_API_KEY=...
uv run bank-bench --split dev10 --agent-llm anthropic:claude-haiku-5-5
```

- `--split`: `dev10`, `dev`, `holdout` (see `splits.json`); without it, `task_004` only.
- Any `tau2 run` flag overrides the default, e.g. `--task-ids task_004 task_012`.
- Results: `$TAU2_DATA_DIR/simulations/<name>_bm25_<timestamp>/results.json`.
- Tune on `dev`, keep `holdout` untouched until the final score.
- Agent cost comes from the price list bundled with `genai-prices`. It is `null`
  for models that list doesn't have.
