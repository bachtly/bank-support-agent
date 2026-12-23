"""Registers our agent factory with tau2's global registry.

Verified against sierra-research/tau2-bench @ v2.0.0
(commit 989d3285ae669e49503324bdb9981bf14fccedeb):

- `registry.register_agent_factory(factory, name, ...)` is defined at
  src/tau2/registry.py:112-135; `registry` is the module-level singleton
  built in that same file (src/tau2/registry.py, around line ~290 onward).
- No plugin/entry-point auto-discovery mechanism was found anywhere in the
  tau2 source (searched for "entry_points", "pkg_resources",
  "register_agent_factory" outside registry.py/gym_agent.py). The built-in
  agents are all registered by being imported into registry.py directly.
- The documented way to add an agent from OUTSIDE the tau2 repo is the
  pattern used in examples/agents/react_agent.py (lines ~140-150 at this
  commit): import `tau2.registry.registry` in your own script and call
  `registry.register_agent_factory(...)` *before* anything builds tau2's
  CLI argparser (`tau2.cli.main`), since `--agent`'s `choices` are read from
  the registry at parse time (src/tau2/cli.py:92-98,
  `get_options().agents`).

So: `import tau2_adapter.register` must run before `tau2.cli.main()` is
invoked, e.g. from a tiny launcher script, not via `tau2`'s own console
script directly.
"""

from tau2.registry import registry

from tau2_adapter.agent import create_bank_agent

AGENT_NAME = "bank_agent"


def register() -> None:
    """Register our agent factory under AGENT_NAME, once."""
    if registry.get_agent_factory(AGENT_NAME) is None:
        registry.register_agent_factory(create_bank_agent, AGENT_NAME)


register()
