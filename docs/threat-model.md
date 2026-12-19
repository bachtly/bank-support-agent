# Threat model

> **Status: the agent is not built yet.** This covers the planned first version,
> which runs only against the fictional bank in
> [τ²-bench](https://github.com/sierra-research/tau2-bench).

## What the agent can touch

- **Reads:** customer messages, the bank's documents, and customer records returned by
  tools.
- **Changes:** customer and account records in the test database. This includes email
  addresses, cards, disputes, credits, transfers between accounts, and opening or
  closing accounts.
- **Cannot touch:** real money, real customers or a real bank.

## What could go wrong

| Risk | Example | What limits it in the first version |
|---|---|---|
| Identity check skipped | A customer gives only a name and email, then pushes for a change | The policy asks for two matching details, such as date of birth and phone number. The model has to follow it. |
| Private details shared | The agent reads out the address on file to someone it has not verified | The policy forbids it. The model has to follow it. |
| Wrong or unauthorised change | The agent credits an account when the procedure does not allow it | Some tools must be unlocked by name before use. This does not check that the change is allowed. |
| Instructions hidden in text | A customer message, record or document tells the agent to ignore the policy | Nothing specific yet. The documents and records come from the benchmark, so customer messages are the main way in. |
| Endless or costly conversation | A customer keeps the agent going in circles | A limit on conversation length and on model spend, both to be set when the agent is built. |

## The main gap

Most of these limits depend on the model doing what the policy says. The benchmark's
tools do not check identity themselves: the tool that changes an email works whether or
not the customer was verified.

The planned fix, after the first version works, is a check in code that blocks an account
change when the required proof is missing.
