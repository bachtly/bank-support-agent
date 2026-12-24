import json
from pathlib import Path

from tau2_adapter.run import build_argv

SPLITS = json.loads((Path(__file__).parents[1] / "splits.json").read_text())


def _values(argv, flag):
    start = len(argv) - argv[::-1].index(flag)
    end = start
    while end < len(argv) and not argv[end].startswith("--"):
        end += 1
    return argv[start:end]


def test_split_selects_task_ids_and_timestamps_save_to():
    argv = build_argv(["--split", "dev10"])
    assert _values(argv, "--task-ids") == SPLITS["dev10"]
    [save_to] = _values(argv, "--save-to")
    assert save_to.startswith("dev10_bm25_")


def test_overrides_keep_defaults_and_come_last():
    argv = build_argv(["--task-ids", "task_012"])
    assert _values(argv, "--task-ids") == ["task_012"]
    assert _values(argv, "--domain") == ["banking_knowledge"]


def test_other_subcommands_pass_through():
    assert build_argv(["view"]) == ["view"]


def test_splits_are_disjoint_and_sized():
    dev, holdout, broken = (set(SPLITS[k]) for k in ("dev", "holdout", "broken"))
    assert (len(dev), len(holdout), len(broken)) == (30, 61, 6)
    assert len(dev | holdout | broken) == 97
    assert SPLITS["dev10"] == SPLITS["dev"][:10]
