# bank-support-agent

A customer support agent for a bank. It chats with a customer, finds the right
procedure in the bank's documents, and uses the bank's tools to solve the request.

The bank is fictional. It is called Rho-Bank and comes from a public benchmark (see https://github.com/sierra-research/tau2-bench), and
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

## Run task 004

One task (`task_004`), run against the `bm25` retrieval config:

```bash
cd bench
bash scripts/fetch_tau2_data.sh   # fetches tau2's data/ folder once (~860MB, gitignored)
export ANTHROPIC_API_KEY=...      # for the agent (anthropic:claude-sonnet-5-5 by default)
export OPENAI_API_KEY=...         # for tau2's user simulator and grading
uv run bank-bench
```

This saves the conversation and grading result to
`bench/.tau2-data/simulations/task_004_bm25/results.json`. Pass any `tau2 run` flag to
override a default, e.g. `uv run bank-bench --task-ids task_004 task_012`.

## What comes next

1. Finish one task from start to end.
2. Run more tasks, and publish the score, the cost and the reasons for failures.
3. Release a first version that people can run and chat with.

## License

MIT. See [LICENSE](LICENSE).
