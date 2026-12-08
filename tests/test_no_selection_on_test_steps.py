"""Red line 4: no threshold, hyperparameter or operating point is selected on test steps.

Each behavioural test makes the same selection twice, the second time with every test-step label flipped. A selection
that read a test step would change; one that reads only training and validation steps cannot.
"""
import ast
from pathlib import Path

import duckdb
import numpy as np
import pytest

import arm_d
import compute_k
import tuning
from features import Frame, selection_masks
from protocol import PERIODS

FIRST_TEST_STEP = PERIODS["pre_shift_test"][0]
BUILD = Path(__file__).resolve().parents[1] / "00-build"


def frame_with_signal() -> Frame:
    rng = np.random.default_rng(0)
    steps = np.repeat(np.arange(1, 50), 12)
    n = len(steps)
    labels = rng.choice([1, 0, -1], size=n, p=[0.3, 0.5, 0.2])
    local = rng.normal(size=(n, 4))
    local[:, 0] += 1.5 * (labels == 1)
    return Frame(np.arange(n), steps, labels, local, np.zeros((n, 1)))


def with_test_labels_flipped(frame: Frame) -> Frame:
    labels = frame.labels.copy()
    test = (frame.steps >= FIRST_TEST_STEP) & (labels != -1)
    labels[test] = 1 - labels[test]
    return frame.with_labels(labels)


def store(test_label: str) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute("CREATE TABLE nodes AS SELECT i AS node_id, i // 3 + 1 AS time_step FROM range(0, 147) t(i)")
    con.execute("CREATE TABLE labels AS SELECT node_id, CASE WHEN time_step >= ? THEN ? "
                "WHEN node_id % 3 = 0 THEN 'illicit' ELSE 'licit' END AS label FROM nodes", [FIRST_TEST_STEP, test_label])
    return con


def test_k_reads_only_training_and_validation_steps():
    counts = compute_k.illicit_per_step(store("licit"))
    assert counts == compute_k.illicit_per_step(store("illicit"))
    assert set(counts) == set(range(1, FIRST_TEST_STEP))


def test_selection_masks_hold_no_test_step():
    train, validation = selection_masks(frame_with_signal())
    steps = frame_with_signal().steps
    assert set(steps[train]) == set(range(1, PERIODS["training"][1] + 1))
    assert set(steps[validation]) == set(range(PERIODS["validation"][0], FIRST_TEST_STEP))


def test_selection_masks_refuse_a_validation_period_that_reaches_a_test_step(monkeypatch):
    monkeypatch.setitem(PERIODS, "validation", (30, FIRST_TEST_STEP))
    with pytest.raises(SystemExit, match="red line 4"):
        selection_masks(frame_with_signal())


def test_tree_arm_tuning_ignores_test_step_labels(monkeypatch):
    configs = tuning.sample_configs(0)[:3]
    monkeypatch.setattr(tuning, "sample_configs", lambda seed: configs)

    def select(frame):
        train, validation = selection_masks(frame)
        config, trials = tuning.tune(frame.local, frame.labels, train, validation, seed=0)
        return config, [t["validation_average_precision"] for t in trials]

    frame = frame_with_signal()
    assert select(frame) == select(with_test_labels_flipped(frame))


def test_arm_d_tuning_ignores_test_step_labels():
    frame = frame_with_signal()
    same_step = np.flatnonzero(frame.steps[:-1] == frame.steps[1:])
    graph = arm_d.build_graph(frame, frame.node_ids[same_step], frame.node_ids[same_step + 1])
    config = {"hidden": 8, "learning_rate": 0.01, "dropout": 0.0, "weight_decay": 1e-5, "epochs": 5,
              "class_weight": "balanced"}

    def validation_scores(frame):
        train, validation = selection_masks(frame)
        return arm_d.fit_predict(config, 0, graph, frame.labels, train, validation)

    assert np.array_equal(validation_scores(frame), validation_scores(with_test_labels_flipped(frame)))


def test_every_search_takes_its_masks_from_selection_masks():
    """The behavioural tests cover selection_masks and the search; this ties every runner that searches to them."""
    runners = []
    for path in sorted(BUILD.glob("*.py")):
        tree = ast.parse(path.read_text())
        imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module == "tuning" for a in n.names}
        if not imported & {"tune", "search"}:
            continue
        runners.append(path.name)
        calls = [n.func for n in ast.walk(tree) if isinstance(n, ast.Call)]
        assert any(isinstance(f, ast.Name) and f.id == "selection_masks" for f in calls), path.name
        assert not any(isinstance(f, ast.Attribute) and f.attr == "mask" for f in calls), path.name
    assert runners == ["run_arm_d.py", "run_arms.py", "run_label_budgets.py"]
