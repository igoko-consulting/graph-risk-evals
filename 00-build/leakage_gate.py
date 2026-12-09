"""Gate 2. Runs before any arm is tuned, on the full data, with a fixed reference stage-one model.

The properties tested are structural (neighbour scoping and the out-of-fold design), so they hold for
any stage-one configuration, including the tuned ones used later.
"""
import time

import duckdb
import numpy as np

import arm_d
import graph_store
from features import ILLICIT, LICIT, STAGE_ONE_BLOCKS, Frame, load_frame, stage_one_scores
from paths import COLUMNAR_STORE, STORE
from tuning import REFERENCE_CONFIG, fit_predict
from protocol import require
from results_io import write_result

TOLERANCE = 1e-12
FLIPS_PER_BLOCK = 40
D_REFERENCE_CONFIG = {"hidden": 32, "learning_rate": 0.01, "dropout": 0.0, "weight_decay": 0.0,
                      "epochs": 30, "class_weight": None}
BASE_GRAPH = STORE / "features-base.lbug"
FUTURE_GRAPH = STORE / "features-future-edge.lbug"
STRUCTURAL_CACHE = STORE / "structural-features.npz"
STAGING = STORE / "staging"


def feature_values(frame: Frame, conn, structural: dict) -> tuple[dict, np.ndarray]:
    scores = stage_one_scores(
        frame, lambda train, score: fit_predict(REFERENCE_CONFIG, 0, frame.local, frame.labels, train, score)
    )
    return {**structural, **graph_store.score_aggregates(conn, frame.node_ids, scores, STAGING)}, scores


def max_diff(a: np.ndarray, b: np.ndarray, where: np.ndarray) -> float:
    x, y = a[where], b[where]
    both_nan = np.isnan(x) & np.isnan(y)
    if (np.isnan(x) != np.isnan(y)).any():
        return float("inf")
    x, y = x[~both_nan], y[~both_nan]
    # inf - inf is NaN, which never exceeds the tolerance and would hide a real move elsewhere, so equal values count
    # as no change before any difference is taken.
    with np.errstate(invalid="ignore"):
        return float(np.max(np.where(x == y, 0.0, np.abs(x - y)), initial=0.0))


SCOPING_TESTS = ("future_edge_max_change_earlier_steps", "label_shuffle_max_change")


def gate_decision(per_feature: dict, tests_valid: bool, arm_d_passed: bool) -> dict:
    """The PRD fails the build if the future-edge or label-shuffle test moves any feature. The pre-registration's one
    remedy, dropping rather than adjusting, covers the two-stage aggregation leak, which the own-label flip tests."""
    failing = sorted(n for n, r in per_feature.items() if any(r[t] > TOLERANCE for t in SCOPING_TESTS))
    dropped = sorted(n for n, r in per_feature.items()
                     if n not in failing and r.get("own_label_flip_max_change", 0.0) > TOLERANCE)
    return {
        "dropped_features": dropped,
        "features_failing_future_edge_or_label_shuffle": failing,
        "gate_passed": tests_valid and arm_d_passed and not failing,
    }


def pick_future_edges(con, frame: Frame) -> list[tuple[int, int]]:
    last, early = int(frame.steps.max()), 10
    late = frame.node_ids[frame.steps == last]
    old = frame.node_ids[frame.steps == early]
    existing = {tuple(r) for r in con.execute(
        "SELECT src, dst FROM edges WHERE src IN (SELECT node_id FROM nodes WHERE time_step = ?)", [last]).fetchall()}
    a, b = next((int(x), int(y)) for x in late[:50] for y in late[:50] if x != y and (x, y) not in existing)
    return [(a, b), (int(late[-1]), int(old[0])), (int(old[-1]), int(late[-2]))]


def check_arm_d(frame: Frame, edge_src, edge_dst, future_edges, shuffled_labels) -> dict:
    """Arm D has no engineered features, so its scores stand in for them."""
    train = frame.mask("training") & frame.labelled
    everything = np.ones(len(frame.node_ids), dtype=bool)
    extra = np.array(future_edges)
    base_graph = arm_d.build_graph(frame, edge_src, edge_dst)
    future_graph = arm_d.build_graph(frame, np.concatenate([edge_src, extra[:, 0]]), np.concatenate([edge_dst, extra[:, 1]]))
    base = arm_d.fit_predict(D_REFERENCE_CONFIG, 0, base_graph, frame.labels, train, everything)
    future = arm_d.fit_predict(D_REFERENCE_CONFIG, 0, future_graph, frame.labels, train, everything)
    shuffled = arm_d.fit_predict(D_REFERENCE_CONFIG, 0, base_graph, shuffled_labels, train, everything)
    earlier = frame.steps < frame.steps.max()
    checks = {
        "reference_config": D_REFERENCE_CONFIG,
        "future_edge_max_change_earlier_steps": max_diff(base, future, earlier),
        "future_edge_effect_visible_in_last_step": max_diff(base, future, ~earlier) > TOLERANCE,
        "label_shuffle_max_change": max_diff(base, shuffled, everything),
    }
    checks["passed"] = (checks["future_edge_max_change_earlier_steps"] <= TOLERANCE
                        and checks["label_shuffle_max_change"] <= TOLERANCE
                        and checks["future_edge_effect_visible_in_last_step"])
    return checks


def main() -> None:
    started = time.perf_counter()
    with duckdb.connect(str(COLUMNAR_STORE), read_only=True) as con:
        frame = load_frame(con)
        future_edges = pick_future_edges(con, frame)
        edge_src, edge_dst = arm_d.load_edges(con)
        base_files = graph_store.export(con, STAGING / "base")
        future_files = graph_store.export(con, STAGING / "future", future_edges)
    steps = np.unique(frame.steps)

    base_db, base = graph_store.build(BASE_GRAPH, *base_files)
    structural_started = time.perf_counter()
    structural, structural_meta = graph_store.structural_features(base, frame.node_ids, steps)
    structural_meta["structural_features_seconds"] = round(time.perf_counter() - structural_started, 1)
    np.savez(STRUCTURAL_CACHE, node_ids=frame.node_ids, **structural)
    values, base_scores = feature_values(frame, base, structural)
    names = list(values)
    results = {name: {} for name in names}

    future_db, future = graph_store.build(FUTURE_GRAPH, *future_files)
    future_structural, _ = graph_store.structural_features(future, frame.node_ids, steps)
    future_values, _ = feature_values(frame, future, future_structural)
    earlier = frame.steps < frame.steps.max()
    latest = ~earlier
    effect = {n: max_diff(values[n], future_values[n], latest) for n in names}
    for n in names:
        results[n]["future_edge_max_change_earlier_steps"] = max_diff(values[n], future_values[n], earlier)
    future_effect_visible = max(effect.values()) > TOLERANCE
    del future, future_db
    graph_store.reset(FUTURE_GRAPH)

    rng = np.random.default_rng(20261119)
    evaluation = frame.steps > 29
    shuffled = frame.labels.copy()
    shuffled[evaluation] = rng.permutation(shuffled[evaluation])
    require((shuffled != frame.labels).any(), "the label shuffle changed no label, so it tests nothing")
    shuffled_values, _ = feature_values(frame.with_labels(shuffled), base, structural)
    everywhere = np.ones(len(frame.node_ids), dtype=bool)
    for n in names:
        results[n]["label_shuffle_max_change"] = max_diff(values[n], shuffled_values[n], everywhere)

    # Flips are made one block at a time. Flipping nodes in several blocks at once moves a node's
    # aggregates through other nodes' labels, which the out-of-fold design allows by intent.
    training_labelled = frame.mask("training") & frame.labelled
    own_change = {n: 0.0 for n in graph_store.SCORE_AGGREGATES}
    flip_effect_visible, nodes_flipped = True, 0
    for first, last in STAGE_ONE_BLOCKS:
        in_block = np.flatnonzero(training_labelled & (frame.steps >= first) & (frame.steps <= last))
        flipped_idx = rng.choice(in_block, size=FLIPS_PER_BLOCK, replace=False)
        flipped = frame.labels.copy()
        flipped[flipped_idx] = np.where(flipped[flipped_idx] == ILLICIT, LICIT, ILLICIT)
        flipped_values, flipped_scores = feature_values(frame.with_labels(flipped), base, structural)
        own = np.zeros(len(frame.node_ids), dtype=bool)
        own[flipped_idx] = True
        flip_effect_visible &= float(np.max(np.abs(flipped_scores - base_scores))) > TOLERANCE
        nodes_flipped += len(flipped_idx)
        for n in own_change:
            own_change[n] = max(own_change[n], max_diff(values[n], flipped_values[n], own))
    for n, change in own_change.items():
        results[n]["own_label_flip_max_change"] = change

    arm_d_checks = check_arm_d(frame, edge_src, edge_dst, future_edges, shuffled)

    for n, r in results.items():
        r["passed"] = all(v <= TOLERANCE for v in r.values())
    tests_valid = future_effect_visible and flip_effect_visible
    decision = gate_decision(results, tests_valid, arm_d_checks["passed"])
    write_result("leakage-tests", {
        "description": "Gate 2. Every Arm B feature is recomputed under three perturbations and compared with its "
                       "unperturbed value. Any feature that moves under the future-edge or label-shuffle test, or any "
                       "movement in Arm D's reference scores, fails the gate. A score aggregate that moves only under "
                       "the own-label flip is dropped, not adjusted, as the pre-registration allows.",
        "tests": {
            "future_edge": {
                "what": "Inject edges dated to the last time step, including two that cross back to step 10. "
                        "No feature of any node in an earlier step may change.",
                "injected_edges": future_edges,
                "effect_visible_in_last_step": future_effect_visible,
            },
            "label_shuffle": {
                "what": "Permute every label in steps 30 to 49. No feature of any node may change.",
            },
            "own_label_flip": {
                "what": f"In each stage-one block in turn, flip the labels of {FLIPS_PER_BLOCK} sampled training nodes. "
                        "Their own neighbour-score aggregates may not change.",
                "nodes_flipped": nodes_flipped,
                "effect_visible_elsewhere": flip_effect_visible,
            },
        },
        "arm_d": arm_d_checks,
        "stage_one_model": {"config": REFERENCE_CONFIG, "seed": 0, "note": "fixed reference model; the gate runs before any arm is tuned"},
        "tolerance": TOLERANCE,
        "per_feature": results,
        "tests_valid": tests_valid,
        **decision,
        "pagerank": {"damping": graph_store.DAMPING, "iterations": graph_store.PAGERANK_ITERATIONS, **structural_meta},
        "seconds": round(time.perf_counter() - started, 1),
    })
    print(f"leakage gate: {'passed' if decision['gate_passed'] else 'FAILED'}; "
          f"dropped features: {decision['dropped_features'] or 'none'}")
    if not tests_valid:
        raise SystemExit("leakage tests had no visible effect, so they test nothing; halting")
    if not decision["gate_passed"]:
        reasons = []
        if decision["features_failing_future_edge_or_label_shuffle"]:
            reasons.append("features moved under the future-edge or label-shuffle test: "
                           + ", ".join(decision["features_failing_future_edge_or_label_shuffle"]))
        if not arm_d_checks["passed"]:
            reasons.append("Arm D's reference scores moved, or the future edge had no visible effect on them")
        raise SystemExit("leakage gate failed: " + "; ".join(reasons) + "; halting")


if __name__ == "__main__":
    main()
