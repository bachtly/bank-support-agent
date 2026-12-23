"""Registers our agent factory with tau2's global registry.

No plugin/entry-point discovery exists in tau2; agents register by being
imported into registry.py, or externally by calling
`registry.register_agent_factory` before `tau2.cli.main()` builds its
argparser, since `--agent`'s choices are read from the registry at parse
time. So: `import tau2_adapter.register` must run before `tau2.cli.main()`.
"""

from tau2.registry import registry

from tau2_adapter.agent import create_bank_agent

AGENT_NAME = "bank_agent"


def register() -> None:
    if registry.get_agent_factory(AGENT_NAME) is None:
        registry.register_agent_factory(create_bank_agent, AGENT_NAME)


register()
