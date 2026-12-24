import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

_BENCH_DIR = Path(__file__).resolve().parents[2]
_DEFAULT_DATA_DIR = _BENCH_DIR / ".tau2-data"
_SPLITS_FILE = _BENCH_DIR / "splits.json"
_SPLIT_NAMES = ("dev10", "dev", "holdout")


def build_argv(extra: list[str]) -> list[str]:
    # A leading word is a tau2 subcommand (e.g. `view`): pass it through untouched.
    if extra and not extra[0].startswith("-") and extra[0] != "run":
        return extra
    if extra[:1] == ["run"]:
        extra = extra[1:]

    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--split", choices=_SPLIT_NAMES)
    args, overrides = parser.parse_known_args(extra)

    task_ids = ["task_004"]
    name = "task_004"
    if args.split:
        task_ids = json.loads(_SPLITS_FILE.read_text())[args.split]
        name = args.split

    # A fresh name per run, so tau2 never stops to ask about resuming.
    save_to = f"{name}_bm25_{datetime.now():%Y%m%d-%H%M%S}"
    # argparse keeps the last occurrence, so overrides go after the defaults.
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
        *task_ids,
        "--num-trials",
        "1",
        "--save-to",
        save_to,
        *overrides,
    ]


def main() -> None:
    os.environ.setdefault("TAU2_DATA_DIR", str(_DEFAULT_DATA_DIR))

    from . import register  # noqa: F401 (registers bank_agent before tau2 parses args)
    from tau2.cli import main as tau2_main

    sys.argv = [sys.argv[0], *build_argv(sys.argv[1:])]
    tau2_main()


if __name__ == "__main__":
    main()
