# bank-support-agent

A customer support agent for a bank. It chats with a customer, finds the right
procedure in the bank's documents, and uses the bank's tools to solve the request.

> **Status: not built yet.** This repo has no agent code or results so far.
> This page describes what is being built.

The bank is fictional. It is called Rho-Bank and comes from a public benchmark, and
its customers and accounts are made up. Do not use this agent with a real bank or
real customer data.

## What the agent does

In each conversation, the agent should:

1. Understand what the customer wants.
2. Check who they are before it looks at or changes their account.
3. Search the bank's documents for the procedure that applies.
4. Follow it, using tools to read records or make a change.
5. Say no when the procedure does not allow the request, and offer a human agent
   when it cannot help.

Typical requests are changing an email address, disputing a card payment, replacing a
card, and opening or closing an account.

For example, a customer wants to change the email on their account but cannot prove who
they are. The right result is a transfer to a human, with the email unchanged. This is
the first task the agent will be built to handle.

## What it is tested on

The test is **τ-Knowledge**, the banking part of
[τ²-bench](https://github.com/sierra-research/tau2-bench), where it is called
`banking_knowledge`. It gives the agent what a new employee would get:

- a short customer service policy
- about 700 bank documents to search
- tools to look up customers, change accounts and transfer to a human. Some tools are
  only mentioned in the documents, so the agent has to find them first.

There are 97 tasks. In each one, another AI model plays the customer. Most tasks
are graded on whether the bank's records end up correct, and a few on whether the agent
took the right action.

It is a hard test. In the
[τ-Knowledge paper](https://arxiv.org/abs/2603.04370) (March 2026), the best setup
solved only about a quarter of the tasks on a single try. Newer models score higher, and
the grading has been corrected since. Results for this agent will be added here
once there are some, including the failures.

## What could go wrong

The agent reads text from strangers and can change accounts, so the main risks are a
customer talking their way past the identity check, the agent sharing private details,
and the agent making the wrong change.
[The threat model](docs/threat-model.md) covers these risks and what limits them.

## What comes next

1. Finish one task from start to end.
2. Run more tasks, and publish the score, the cost and the reasons for failures.
3. Release a first version that people can run and chat with.

## Project layout

```
pyproject.toml              # product dependencies (LangChain v1 / LangGraph only)
langgraph.json               # LangGraph app entry point
src/bank_agent/               # the agent itself
  graph.py                     # builds the LangChain v1 agent
  context.py                   # model config, read from the environment
  prompts/                      # the agent's own wrapper prompt
  tools/                         # bank tools (empty; the benchmark supplies these for now)
  retrieval/                     # document search (empty; the benchmark supplies this for now)
  middleware/                    # future guardrails (empty)
bench/                       # the τ²-bench harness, a separate project that
                              # depends on bank-agent (see bench/pyproject.toml)
  src/tau2_adapter/              # converts tau2 tools/messages to LangChain
    agent.py
    register.py                   # registers the agent under tau2's name
evals/                        # offline eval sets and analysis
tests/unit/                   # unit tests for bank_agent
runs/                          # saved conversations and grader results (gitignored)
```

## Run task 004

**Not yet working** — the tau2<->LangChain adapter in `bench/src/tau2_adapter/agent.py`
isn't implemented yet, so this command will fail until that's done. The benchmark
harness lives in its own project under `bench/`, with its own environment:

```
cd bench
uv sync
uv run python -c "
import tau2_adapter.register  # registers bank_agent before tau2's CLI reads its choices
from tau2.cli import main
import sys
sys.argv = [
    'tau2', 'run',
    '--domain', 'banking_knowledge',
    '--agent', 'bank_agent',
    '--retrieval-config', 'bm25',
    '--task-ids', 'task_004',
    '--save-to', 'task_004_run',
]
main()
"
```

Results and the saved conversation go to `data/simulations/task_004_run/results.json`
(tau2's own save location; see `src/tau2/cli.py` in sierra-research/tau2-bench v2.0.0).

## License

MIT. See [LICENSE](LICENSE).
