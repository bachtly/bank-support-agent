"""One command to run tau2-bench's banking_knowledge task_004 against bank_agent.

Usage: ``bank-bench`` (defaults below), or ``bank-bench <tau2 'run' args>`` to
override anything (e.g. ``bank-bench --task-ids task_004 task_012``).
"""

import os
import sys
from pathlib import Path

_BENCH_DIR = Path(__file__).resolve().parents[2]
_DEFAULT_DATA_DIR = _BENCH_DIR / ".tau2-data"


def _default_argv() -> list[str]:
    return [
        "run",
        "--domain",
        "banking_knowledge",
        "--agent",
        "bank_agent",
        "--agent-llm",
        os.environ.get("BANK_AGENT_MODEL", "anthropic:claude-sonnet-5-5"),
        "--retrieval-config",
        "bm25",
        "--task-ids",
        "task_004",
        "--num-trials",
        "1",
        "--save-to",
        "task_004_bm25",
    ]


def main() -> None:
    os.environ.setdefault("TAU2_DATA_DIR", str(_DEFAULT_DATA_DIR))

    from . import register  # noqa: F401 (registers bank_agent before tau2 parses args)
    from tau2.cli import main as tau2_main

    extra = sys.argv[1:]
    sys.argv = [sys.argv[0], *(extra if extra else _default_argv())]
    tau2_main()


if __name__ == "__main__":
    main()
