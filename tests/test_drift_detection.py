"""The Phase 5a detector's firing rule, tested on its own.

The full run judges the detector on one real event, so a change that loosened a threshold or the combining rule could
still pass it, or pass more easily. These tests pin every constant to the text of the tagged pre-registration, which
Gate 1 stops anyone editing, and pin the rule's behaviour at each boundary.
"""
import numpy as np
import pytest
from scipy.stats import ks_2samp

import drift_detection as dd
from evaluate_arms import BOOTSTRAP_SEED, RESAMPLES
from paths import ROOT
from prereg_gate import PHASE_5_PATH

PREREG = (ROOT / PHASE_5_PATH).read_text()


@pytest.mark.parametrize("text", [
    "Validation steps 30 to 34, pooled",
    "Steps 35 to 42, eight steps",
    "Steps 43 to 49, seven steps",
    "Ten bins with edges at the reference window's deciles",
    "bin shares floored at 0.0001",
    "whose index is at least 0.25 | Share ≥ 0.25",
    "| D ≥ 0.10 |",
    "| \\|z\\| ≥ 3 |",
    "It fires at a step when **at least two of the three** fire at that step",
    "1,000 resamples of nodes within each time step, stratified by time step, seed 20261119",
    "a lag that is not detected counts as 7",
    "**Detection lag of at most 2 steps:** it fires by step 45.",
    "**At most one false alarm in the eight stable steps:**",
])
def test_the_preregistration_states_the_rule_the_code_applies(text):
    assert text in PREREG


def test_constants_are_the_preregistered_ones():
    assert (dd.REFERENCE, dd.STABLE, dd.SHIFT, dd.SHIFT_STEP) == ((30, 34), (35, 42), (43, 49), 43)
    assert (dd.PSI_BINS, dd.PSI_FLOOR, dd.PSI_FEATURE_LINE, dd.PSI_SHARE_FIRES) == (10, 1e-4, 0.25, 0.25)
    assert (dd.KS_FIRES, dd.LABEL_Z_FIRES, dd.FAMILIES_TO_AGREE) == (0.10, 3.0, 2)
    assert (dd.MAX_LAG, dd.MAX_FALSE_ALARMS, dd.NOT_DETECTED) == (2, 1, 7)
    assert (dd.RESAMPLES, dd.BOOTSTRAP_SEED) == (1000, 20261119)


def test_the_bootstrap_is_the_arm_evaluations_protocol():
    assert (dd.RESAMPLES, dd.BOOTSTRAP_SEED) == (RESAMPLES, BOOTSTRAP_SEED)


def test_label_rate_never_triggers_and_arm_scores_never_count_twice():
    assert dd.COMBINED == {"A": ("F", "S_A", "T"), "B": ("F", "S_B", "T")}
    for families in dd.COMBINED.values():
        assert "L" not in families
        assert not {"S_A", "S_B"} <= set(families)


@pytest.mark.parametrize("signal,threshold", [("F", 0.25), ("S_A", 0.10), ("S_B", 0.10), ("T", 0.10)])
def test_an_unlabelled_signal_fires_at_its_threshold_and_not_below(signal, threshold):
    assert dd.fires(signal, threshold)
    assert not dd.fires(signal, np.nextafter(threshold, 0))


@pytest.mark.parametrize("z,expected", [(3.0, True), (-3.0, True), (2.999, False), (-2.999, False), (0.0, False)])
def test_label_rate_fires_on_either_side(z, expected):
    assert dd.fires("L", z) is expected


@pytest.mark.parametrize("families", [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)])
def test_the_combined_rule_needs_two_of_three(families):
    assert dd.combined_fires(families) is (sum(families) >= 2)


def test_the_combined_rule_refuses_other_than_three_families():
    with pytest.raises(SystemExit):
        dd.combined_fires([True, True])


def firing(*steps_that_fire) -> dict:
    return {step: step in steps_that_fire for step in dd.COMPARISON_STEPS}


@pytest.mark.parametrize("steps,lag", [((43,), 0), ((45, 46), 2), ((49,), 6), ((35, 44), 1), ((35, 42), None), ((), None)])
def test_detection_lag_counts_from_the_shift(steps, lag):
    assert dd.detection_lag(firing(*steps)) == lag


def test_false_alarms_count_only_the_stable_steps():
    f = firing(35, 38, 42, 43, 44)
    assert dd.false_alarms(f) == 3
    assert dd.false_alarm_rate(f) == 3 / 8


def test_a_signal_that_always_fires_has_no_lag_and_is_useless():
    f = firing(*dd.COMPARISON_STEPS)
    assert dd.detection_lag(f) == 0
    assert dd.false_alarm_rate(f) == 1.0
    assert not dd.succeeds(dd.detection_lag(f), dd.false_alarms(f))


@pytest.mark.parametrize("lag,alarms,ok", [(0, 0, True), (2, 1, True), (3, 0, False), (2, 2, False), (None, 0, False)])
def test_success_needs_both_criteria(lag, alarms, ok):
    assert dd.succeeds(lag, alarms) is ok


def test_not_detected_counts_as_seven_in_differences():
    assert dd.censored(None) == 7
    assert dd.censored(4) == 4


@pytest.mark.parametrize("ci,bar,fragile", [
    ({"low": 1, "high": 3}, 2, True), ({"low": 2, "high": 2}, 2, False), ({"low": 0, "high": 2}, 2, False),
    ({"low": 3, "high": 7}, 2, False),
])
def test_an_interval_is_fragile_only_when_it_has_values_on_both_sides_of_the_bar(ci, bar, fragile):
    assert dd.crosses(ci, bar) is fragile


def test_identical_distributions_have_zero_psi_and_a_shifted_one_does_not():
    rng = np.random.default_rng(0)
    ref = rng.normal(size=(5000, 3))
    edges = dd.decile_edges(ref)
    assert np.allclose(dd.psi(dd.bin_shares(ref, edges), dd.bin_shares(ref, edges)), 0)
    moved = ref + np.array([0.0, 0.5, 2.0])
    values = dd.psi(dd.bin_shares(ref, edges), dd.bin_shares(moved, edges))
    assert values[0] == pytest.approx(0) and 0 < values[1] < values[2]


def test_a_constant_feature_has_zero_psi_despite_equal_edges():
    ref = np.zeros((100, 1))
    edges = dd.decile_edges(ref)
    assert dd.psi(dd.bin_shares(ref, edges), dd.bin_shares(np.zeros((40, 1)), edges))[0] == 0


def test_the_feature_statistic_is_the_share_at_or_above_the_line():
    assert dd.feature_statistic(np.array([0.25, 0.2499, 1.0, 0.0])) == 0.5


def test_ks_matches_scipy():
    rng = np.random.default_rng(1)
    a, b = rng.normal(size=2000), rng.normal(0.1, 1.2, size=700)
    assert dd.ks_statistic(np.sort(a), b) == pytest.approx(ks_2samp(a, b).statistic)
    ties_a, ties_b = rng.integers(0, 5, size=300).astype(float), rng.integers(0, 7, size=200).astype(float)
    assert dd.ks_statistic(np.sort(ties_a), ties_b) == pytest.approx(ks_2samp(ties_a, ties_b).statistic)


def test_label_rate_z_sign_and_a_degenerate_reference():
    assert dd.label_rate_z(100, 1000, 30, 1000) < 0
    assert dd.label_rate_z(100, 1000, 300, 1000) > 0
    assert dd.label_rate_z(0, 1000, 0, 500) == 0.0


def test_the_prediction_is_judged_by_rule():
    def sig(**lags):
        return {n: {"detection_lag": lags.get(n)} for n in dd.UNLABELLED + dd.LABELLED}
    assert dd.prediction(sig(S_B=1, F=3, L=2))["outcome"] == "held"
    assert dd.prediction(sig(S_B=1, F=3, L=0))["outcome"] == "wrong"
    assert dd.prediction(sig(S_B=2, F=0, L=0))["outcome"] == "wrong"
    assert dd.prediction(sig(L=1))["outcome"] == "wrong"
    assert dd.prediction(sig(S_A=4, F=5, L=6))["outcome"] == "neither held nor refuted"
