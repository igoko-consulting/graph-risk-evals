"""Gate 2's decision rule, tested on its own.

Full runs exercise the gate on real features, but a change that weakened the rule would still pass them whenever the
real features happen not to move. That is how the gate once came to drop a moved feature and pass, against the PRD.
These tests pin the rule: any movement beyond the tolerance under the future-edge or label-shuffle test fails the gate;
only the own-label flip is remedied by dropping the feature.
"""
import numpy as np
import pytest

from leakage_gate import TOLERANCE, gate_decision, max_diff

# The PRD's two tests, named here rather than imported, so a gate that stopped checking one of them fails these tests.
SCOPING_TESTS = ("future_edge_max_change_earlier_steps", "label_shuffle_max_change")
OWN = "own_label_flip_max_change"


def still(**own) -> dict:
    """A feature that moved under no test, with an own-label change where one is given."""
    return {**{t: 0.0 for t in SCOPING_TESTS}, **({OWN: own["own"]} if "own" in own else {})}


def test_nothing_moved_passes():
    decision = gate_decision({"in_degree": still(), "neighbour_mean": still(own=0.0)}, True, True)
    assert decision == {"dropped_features": [], "features_failing_future_edge_or_label_shuffle": [], "gate_passed": True}


@pytest.mark.parametrize("test", SCOPING_TESTS)
def test_movement_at_the_tolerance_passes(test):
    assert gate_decision({"f": {**still(), test: TOLERANCE}}, True, True)["gate_passed"]


def test_the_tolerance_is_the_one_gate_2_was_built_with():
    """Set in code with Gate 2 (0fb842e), not in the pre-registration, so loosening it must be a recorded decision."""
    assert TOLERANCE == 1e-12


@pytest.mark.parametrize("test", SCOPING_TESTS)
@pytest.mark.parametrize("moved", [TOLERANCE * 2, 0.5, np.inf])
def test_any_movement_beyond_the_tolerance_fails_and_is_not_dropped(test, moved):
    decision = gate_decision({"f": {**still(), test: moved}, "g": still()}, True, True)
    assert not decision["gate_passed"]
    assert decision["features_failing_future_edge_or_label_shuffle"] == ["f"]
    assert decision["dropped_features"] == []


def test_an_own_label_move_is_dropped_and_the_gate_still_passes():
    decision = gate_decision({"neighbour_mean": still(own=0.1), "neighbour_max": still(own=0.0)}, True, True)
    assert decision["gate_passed"]
    assert decision["dropped_features"] == ["neighbour_mean"]


def test_a_feature_failing_a_scoping_test_is_failed_even_if_it_also_moved_under_the_own_label_flip():
    decision = gate_decision({"f": {**still(own=0.1), SCOPING_TESTS[0]: 0.1}}, True, True)
    assert not decision["gate_passed"]
    assert decision["dropped_features"] == []


def test_tests_that_tested_nothing_fail_the_gate():
    assert not gate_decision({"f": still()}, False, True)["gate_passed"]


def test_arm_d_moving_fails_the_gate():
    assert not gate_decision({"f": still()}, True, False)["gate_passed"]


def test_a_change_that_cannot_be_measured_counts_as_movement():
    everywhere = np.ones(3, dtype=bool)
    assert max_diff(np.array([1.0, np.nan, 3.0]), np.array([1.0, 2.0, 3.0]), everywhere) == np.inf
    assert max_diff(np.array([1.0, np.nan, 3.0]), np.array([1.0, np.nan, 3.0]), everywhere) == 0.0
    assert max_diff(np.array([1.0, 2.0, 3.0]), np.array([1.0, 2.5, 9.0]), np.array([True, True, False])) == 0.5


def test_an_infinite_value_cannot_hide_a_move_elsewhere():
    """Found on 2026-12-09 by writing these tests: inf - inf is NaN, and NaN never exceeds the tolerance."""
    everywhere = np.ones(2, dtype=bool)
    assert max_diff(np.array([np.inf, 1.0]), np.array([np.inf, 1.5]), everywhere) == 0.5
    assert max_diff(np.array([np.inf, 1.0]), np.array([np.inf, 1.0]), everywhere) == 0.0
    assert max_diff(np.array([np.inf, 1.0]), np.array([-np.inf, 1.0]), everywhere) == np.inf
    moved = {"f": {"future_edge_max_change_earlier_steps": max_diff(np.array([np.inf, 1.0]), np.array([np.inf, 1.5]),
                                                                    everywhere),
                   "label_shuffle_max_change": 0.0}}
    assert not gate_decision(moved, True, True)["gate_passed"]
