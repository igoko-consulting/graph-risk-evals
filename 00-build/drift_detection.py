"""Phase 5a: a drift detector triggered by unlabelled signals, evaluated against the one known shift.

Every constant here is fixed by 01-the-bet/pre-registration-phase-5.md, tagged prereg-phase5-v1. Not tunable.
tests/test_drift_detection.py pins each one, and the firing rule, against that file.
"""
import duckdb
import numpy as np

from features import ILLICIT, UNKNOWN, arm_a, load_frame
from leakage_gate import STRUCTURAL_CACHE
from paths import COLUMNAR_STORE, RESULTS, ROOT, RUNS
from prereg_gate import PHASE_5_PATH, PHASE_5_TAG
from protocol import PERIODS, require, require_k_first
from results_io import _git_state, leakage_gate_status, read_result, write_result
from tuning import SEEDS

REFERENCE = PERIODS["validation"]
STABLE = PERIODS["pre_shift_test"]
SHIFT = PERIODS["post_shift_test"]
SHIFT_STEP = SHIFT[0]
STABLE_STEPS = tuple(range(STABLE[0], STABLE[1] + 1))
SHIFT_STEPS = tuple(range(SHIFT[0], SHIFT[1] + 1))
COMPARISON_STEPS = STABLE_STEPS + SHIFT_STEPS

PSI_BINS = 10
PSI_FLOOR = 1e-4
PSI_FEATURE_LINE = 0.25
PSI_SHARE_FIRES = 0.25
KS_FIRES = 0.10
LABEL_Z_FIRES = 3.0
FAMILIES_TO_AGREE = 2
MAX_LAG = 2
MAX_FALSE_ALARMS = 1
NOT_DETECTED = len(SHIFT_STEPS)
RESAMPLES = 1000
BOOTSTRAP_SEED = 20261119

UNLABELLED = ("F", "S_A", "S_B", "T")
LABELLED = ("L",)
THRESHOLDS = {"F": PSI_SHARE_FIRES, "S_A": KS_FIRES, "S_B": KS_FIRES, "T": KS_FIRES, "L": LABEL_Z_FIRES}
COMBINED = {"A": ("F", "S_A", "T"), "B": ("F", "S_B", "T")}
SIGNAL_NAMES = {
    "F": "Local features: share of the 93 local features with a population stability index of at least 0.25",
    "S_A": "Arm A's scores: Kolmogorov-Smirnov D against the reference window",
    "S_B": "Arm B's scores: Kolmogorov-Smirnov D against the reference window",
    "T": "Graph topology: Kolmogorov-Smirnov D on each node's total degree",
    "L": "Label rate: two-proportion z on the illicit share among labelled nodes",
}
PAIRS = (
    ("combined_A", "F"), ("combined_A", "S_A"), ("combined_A", "T"),
    ("combined_B", "F"), ("combined_B", "S_B"), ("combined_B", "T"),
    ("S_B", "S_A"), ("combined_A", "L"), ("combined_B", "L"),
)


def decile_edges(reference: np.ndarray) -> np.ndarray:
    """Inner bin edges at the reference deciles, one column per feature. Equal edges leave a bin empty on both sides,
    which floors to the same share and adds nothing, so they are merged in effect."""
    return np.quantile(reference, np.linspace(0, 1, PSI_BINS + 1)[1:-1], axis=0)


def bin_shares(values: np.ndarray, edges: np.ndarray) -> np.ndarray:
    """Share of rows per bin and feature, floored; bin i holds values above edge i-1 and at most edge i."""
    rows, features = values.shape
    bins = (values[:, None, :] > edges[None, :, :]).sum(axis=1)
    flat = (bins + PSI_BINS * np.arange(features)[None, :]).ravel()
    counts = np.bincount(flat, minlength=features * PSI_BINS).reshape(features, PSI_BINS)
    return np.maximum(counts / rows, PSI_FLOOR)


def psi(reference_shares: np.ndarray, current_shares: np.ndarray) -> np.ndarray:
    return ((current_shares - reference_shares) * np.log(current_shares / reference_shares)).sum(axis=1)


def feature_statistic(psi_values: np.ndarray) -> float:
    return float(np.mean(psi_values >= PSI_FEATURE_LINE))


def ks_statistic(reference_sorted: np.ndarray, current: np.ndarray) -> float:
    """Two-sample Kolmogorov-Smirnov D, as scipy.stats.ks_2samp computes it; the reference is sorted once per sample."""
    current = np.sort(current)
    grid = np.concatenate([reference_sorted, current])
    gap = (np.searchsorted(reference_sorted, grid, side="right") / len(reference_sorted)
           - np.searchsorted(current, grid, side="right") / len(current))
    return float(np.abs(gap).max())


def label_rate_z(reference_illicit: int, reference_labelled: int, illicit: int, labelled: int) -> float:
    pooled = (reference_illicit + illicit) / (reference_labelled + labelled)
    se = np.sqrt(pooled * (1 - pooled) * (1 / reference_labelled + 1 / labelled))
    return 0.0 if se == 0 else float((illicit / labelled - reference_illicit / reference_labelled) / se)


def fires(signal: str, statistic: float) -> bool:
    value = abs(statistic) if signal == "L" else statistic
    return bool(value >= THRESHOLDS[signal])


def combined_fires(family_firings) -> bool:
    family_firings = list(family_firings)
    require(len(family_firings) == 3, "the combined rule judges exactly three families")
    return sum(bool(f) for f in family_firings) >= FAMILIES_TO_AGREE


def detection_lag(firing: dict) -> int | None:
    for step in SHIFT_STEPS:
        if firing[step]:
            return step - SHIFT_STEP
    return None


def censored(lag: int | None) -> int:
    return NOT_DETECTED if lag is None else lag


def false_alarms(firing: dict) -> int:
    return sum(bool(firing[step]) for step in STABLE_STEPS)


def false_alarm_rate(firing: dict) -> float:
    return false_alarms(firing) / len(STABLE_STEPS)


def succeeds(lag: int | None, alarms: int) -> bool:
    return lag is not None and lag <= MAX_LAG and alarms <= MAX_FALSE_ALARMS


def measure(local, score_a, score_b, degree, labels, index: dict) -> dict:
    """Each signal's statistic at each comparison step, against the pooled reference window, for one sample of nodes."""
    ref = np.concatenate([index[s] for s in range(REFERENCE[0], REFERENCE[1] + 1)])
    edges = decile_edges(local[ref])
    ref_shares = bin_shares(local[ref], edges)
    distributions = {"S_A": score_a, "S_B": score_b, "T": degree}
    ref_sorted = {name: np.sort(values[ref]) for name, values in distributions.items()}
    ref_labels = labels[ref]
    ref_illicit, ref_labelled = int((ref_labels == ILLICIT).sum()), int((ref_labels != UNKNOWN).sum())
    out = {name: {} for name in UNLABELLED + LABELLED}
    for step in COMPARISON_STEPS:
        idx = index[step]
        out["F"][step] = feature_statistic(psi(ref_shares, bin_shares(local[idx], edges)))
        for name, values in distributions.items():
            out[name][step] = ks_statistic(ref_sorted[name], values[idx])
        step_labels = labels[idx]
        out["L"][step] = label_rate_z(ref_illicit, ref_labelled,
                                      int((step_labels == ILLICIT).sum()), int((step_labels != UNKNOWN).sum()))
    return out


def firings(statistics: dict) -> dict:
    out = {name: {step: fires(name, value) for step, value in by_step.items()} for name, by_step in statistics.items()}
    for arm, families in COMBINED.items():
        out[f"combined_{arm}"] = {step: combined_fires(out[f][step] for f in families) for step in COMPARISON_STEPS}
    return out


def interval(values) -> dict:
    v = np.asarray(values, dtype=float)
    return {"low": float(np.percentile(v, 2.5)), "high": float(np.percentile(v, 97.5)), "resamples": int(len(v))}


def crosses(ci: dict, bar: float) -> bool:
    return ci["low"] <= bar < ci["high"]


def verdict(ci: dict, first: str, second: str, better: str) -> str:
    if ci["high"] < 0:
        return f"{first} {better}, outside the noise band"
    if ci["low"] > 0:
        return f"{second} {better}, outside the noise band"
    return "within the noise band"


def summary(name: str, observed: dict, draws: list, statistics: dict | None) -> dict:
    lag = detection_lag(observed[name])
    lags = [censored(detection_lag(d[name])) for d in draws]
    per_step = []
    for step in COMPARISON_STEPS:
        entry = {"step": step, "fires": observed[name][step]}
        if statistics is not None:
            entry["statistic"] = statistics[name][step]
        else:
            arm = name.removeprefix("combined_")
            entry["families_firing"] = sum(observed[f][step] for f in COMBINED[arm])
        per_step.append(entry)
    return {
        "per_step": per_step,
        "detected": lag is not None,
        "detection_lag": lag,
        "false_alarms": false_alarms(observed[name]),
        "stable_steps": len(STABLE_STEPS),
        "false_alarm_rate": false_alarm_rate(observed[name]),
        "stability": {
            "detection_lag": {**interval(lags), "not_detected_share": float(np.mean(np.array(lags) == NOT_DETECTED))},
            "false_alarm_rate": interval([false_alarm_rate(d[name]) for d in draws]),
        },
    }


def success(s: dict) -> dict:
    lag_met = s["detected"] and s["detection_lag"] <= MAX_LAG
    alarms_met = s["false_alarms"] <= MAX_FALSE_ALARMS
    criteria = {
        "detection_lag_at_most_2_steps": {
            "met": lag_met, "fragile": crosses(s["stability"]["detection_lag"], MAX_LAG)},
        "at_most_1_false_alarm_in_8_stable_steps": {
            "met": alarms_met, "fragile": crosses(s["stability"]["false_alarm_rate"], MAX_FALSE_ALARMS / len(STABLE_STEPS))},
    }
    require(succeeds(s["detection_lag"], s["false_alarms"]) == (lag_met and alarms_met), "success rule disagrees")
    return {**criteria, "succeeds": lag_met and alarms_met,
            "failed_criteria": [k for k, v in criteria.items() if not v["met"]]}


def compare(first: str, second: str, observed: dict, draws: list) -> dict:
    lag_first, lag_second = detection_lag(observed[first]), detection_lag(observed[second])
    lag_diffs = [censored(detection_lag(d[first])) - censored(detection_lag(d[second])) for d in draws]
    censored_share = float(np.mean([detection_lag(d[first]) is None or detection_lag(d[second]) is None for d in draws]))
    rate_diffs = [false_alarm_rate(d[first]) - false_alarm_rate(d[second]) for d in draws]
    lag_ci, rate_ci = interval(lag_diffs), interval(rate_diffs)
    return {
        "detection_lag": {
            "difference": censored(lag_first) - censored(lag_second),
            "censored": lag_first is None or lag_second is None,
            "censored_share_of_resamples": censored_share,
            "interval_95": lag_ci,
            "verdict": verdict(lag_ci, first, second, "fires earlier"),
        },
        "false_alarm_rate": {
            "difference": false_alarm_rate(observed[first]) - false_alarm_rate(observed[second]),
            "interval_95": rate_ci,
            "verdict": verdict(rate_ci, first, second, "raises fewer false alarms"),
        },
    }


def prediction(signals: dict) -> dict:
    """The pre-registration's 'What I expect', judged by rule so the README's wording comes from the result."""
    lag = {name: censored(signals[name]["detection_lag"]) for name in UNLABELLED + LABELLED}
    scores_first = min(lag["S_A"], lag["S_B"])
    feature_first = lag["F"] < scores_first
    none_before_label_rate = not any(lag[u] < lag["L"] for u in UNLABELLED)
    held = scores_first <= MAX_LAG and lag["F"] > scores_first
    return {
        "stated": "The score signals fire first, within two steps of the shift, and the feature block fires later or "
                  "not at all. Wrong if the feature block fires first, or no unlabelled signal fires before label rate does.",
        "lags_with_not_detected_as_7": lag,
        "score_signals_fired_first_within_2_steps": held,
        "feature_block_fired_first": feature_first,
        "no_unlabelled_signal_before_label_rate": none_before_label_rate,
        "outcome": "wrong" if feature_first or none_before_label_rate else "held" if held else "neither held nor refuted",
    }


def evaluate(local, score_a, score_b, degree, labels, index: dict, resamples: int = RESAMPLES) -> dict:
    statistics = measure(local, score_a, score_b, degree, labels, index)
    observed = firings(statistics)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    draws = []
    for _ in range(resamples):
        sampled = {s: rng.choice(idx, size=len(idx), replace=True) for s, idx in index.items()}
        draws.append(firings(measure(local, score_a, score_b, degree, labels, sampled)))

    signals = {name: {"name": SIGNAL_NAMES[name], "threshold": THRESHOLDS[name],
                      "role": "unlabelled: may trigger" if name in UNLABELLED else "labelled: secondary check, never triggers",
                      **summary(name, observed, draws, statistics)}
               for name in UNLABELLED + LABELLED}
    combined = {}
    for arm, families in COMBINED.items():
        s = summary(f"combined_{arm}", observed, draws, None)
        combined[arm] = {"families": list(families), **s, "success": success(s)}
    reference_nodes = sum(len(index[s]) for s in range(REFERENCE[0], REFERENCE[1] + 1))
    return {
        "description": "Phase 5a. A drift detector triggered by unlabelled signals, evaluated on detection lag and "
                       "false alarms against the known shift at step 43. Lag and false alarms are read together: a "
                       "signal that fires at every step has a lag of 0 and a false-alarm rate of 100%, and is useless.",
        "preregistration": {"path": PHASE_5_PATH, "tag": PHASE_5_TAG},
        "windows": {"reference": list(REFERENCE), "stable": list(STABLE), "shift": list(SHIFT), "shift_step": SHIFT_STEP},
        "reference_window_nodes": reference_nodes,
        "rules": {
            "thresholds": THRESHOLDS,
            "feature_psi": {"bins": PSI_BINS, "edges": "reference window deciles", "share_floor": PSI_FLOOR,
                            "feature_line": PSI_FEATURE_LINE, "fires_at_share": PSI_SHARE_FIRES},
            "combined": f"fires when at least {FAMILIES_TO_AGREE} of its three families fire at the same step; "
                        "label rate is never part of it",
            "success": f"detection lag of at most {MAX_LAG} steps and at most {MAX_FALSE_ALARMS} false alarm in "
                       f"{len(STABLE_STEPS)} stable steps, both on observed values",
            "not_detected_in_differences": NOT_DETECTED,
        },
        "scores": "Each node's score is the mean of its five seed scores. Signals F, S_A, S_B and T use every node in "
                  "the step, labelled or not; L uses labelled nodes only.",
        "bootstrap": {"resamples": resamples, "seed": BOOTSTRAP_SEED, "stratified_by": "time step", "paired": True,
                      "resampled": "every node within each step, the reference window included",
                      "reads_as": "stability of this one event under resampling of its nodes; not an interval for "
                                  "other shifts or other data"},
        "signals": signals,
        "combined": combined,
        "paired_differences": {f"{a} minus {b}": compare(a, b, observed, draws) for a, b in PAIRS},
        "prediction": prediction(signals),
        "mean_degree_per_step": [{"step": s, "mean_degree": float(degree[index[s]].mean())} for s in sorted(index)],
        "label_rate_note": "Labels in this dataset carry no delay, which flatters label rate against the unlabelled "
                           "signals. In production it would arrive later than shown.",
        "cannot_establish": [
            "Lag on other shifts: this is one event.",
            "Gradual drift: the step-43 shift was abrupt.",
            "Payments: this is a cryptocurrency transaction graph, not payments data.",
            "Label delay: argued, not modelled.",
            "Better thresholds: fixed by convention and judgement, not fitted to this data.",
        ],
    }


def main() -> None:
    require_k_first()
    leakage_gate_status(ROOT, RESULTS)
    head = _git_state(ROOT)["commit"]
    for name in ("arm-a-tuning", "arm-b-tuning"):
        require(read_result(name)["provenance"]["git"]["commit"] == head,
                f"results/{name}.json is from another commit, so the saved scores may be too; rerun the arms")
    with duckdb.connect(str(COLUMNAR_STORE), read_only=True) as con:
        frame = load_frame(con)
    local, _ = arm_a(frame)
    require(not np.isnan(local).any(), "a local feature is missing for some node")
    run = np.load(RUNS / "scores.npz")
    require(np.array_equal(run["node_ids"], frame.node_ids), "the saved scores cover different nodes")
    require(run["A"].shape[0] == len(SEEDS) and run["B"].shape[0] == len(SEEDS), "the saved scores lack a seed")
    cache = np.load(STRUCTURAL_CACHE)
    require(np.array_equal(cache["node_ids"], frame.node_ids), "the structural feature cache covers different nodes")
    degree = cache["in_degree"] + cache["out_degree"]
    index = {s: np.flatnonzero(frame.steps == s) for s in range(REFERENCE[0], SHIFT[1] + 1)}
    data = evaluate(local, run["A"].mean(axis=0), run["B"].mean(axis=0), degree, frame.labels, index)
    write_result("drift-detection", data, uses_model_features=True, phase_5=True)
    for arm, c in data["combined"].items():
        lag = c["detection_lag"] if c["detected"] else "not detected"
        print(f"combined rule, Arm {arm}: lag {lag}, false alarms {c['false_alarms']} of {c['stable_steps']}, "
              f"{'succeeds' if c['success']['succeeds'] else 'fails'}")


if __name__ == "__main__":
    main()
