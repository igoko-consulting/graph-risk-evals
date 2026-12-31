"""Writes the generated blocks of README.md from results/.

The Phase 2 wording and the decision rules were written before any arm had run. Three pieces of Phase 3
wording were added after the Phase 3 headline was seen, to state it accurately rather than to change it:
the by-construction note on H1, the pair intervals behind H3, and finding_phase3. After the label-budget curve
was seen, H4's evidence gained the per-budget differences, its sign convention and the D minus A comparison
the protocol said would be reported alongside, and the H4 limitation gained A's precision at both ends.
The Phase 4 evidence-chain and engine wording was written after a local smoke run whose numbers were
discarded; its one conditional sentence depends on the share of the queue Arm A also queues. The queue-volume block
and the runtime line were written after their results were published; they state no outcome. Outcomes are computed in
evaluate_phase3.py and are not touched here. The Phase 2 finding, rendered only before Phase 3 results exist, is marked
[in review]; the author reviewed and accepted the rest on 2026-12-09, and the Phase 5a drift
block on 2026-12-28.

Hand-written prose quotes figures through value spans, filled here from results/ like the blocks. The spans and the
generated leakage sentence were added after an audit, with every result already published; they state no outcome.
After the same audit, protocol settings that generated text had typed in (feature count, resamples, shift step,
hypothesis bars, label budgets, queue sizes, label steps) are read from results/, the Phase 3 ranking is labelled as
one of point estimates, the published comparison is cited, and the results notes state the seed-by-seed spread.
After a cold-reader review, with every result published: the answer block leads the README; the decision rules moved
into matrix_applies unchanged, so the answer and the matrix read the same rules; tables mark separable differences in
bold; post-shift cost, true positives, unlabelled shares and engine ratios are shown where a reader needs them; and
the H1, H4 and evidence wording was reworded. None of it states or changes an outcome.
After the author's review on 2026-12-09: the matrix caption says where its rows come from, the Phase 3 finding gives
the post-shift intervals and Arm D's tuning edge, and the post-shift fall says which differences are separable.
None of it states or changes an outcome.
The evidence-chain paragraph's Cohen's kappa was added the same day, after the scores were read, because raw
agreement made one scorer look informative; it states no arm's outcome.
The junctions diagram replaced a hand-drawn image of the plan on 2026-12-11, with every result published. It marks the
branch taken by outcomes computed in evaluate_arms.py, evaluate_phase3.py and evaluate_label_budgets.py, and decides
none. If the kill criterion fires, it stops at the next junction, which the pre-registration leaves to the author.
"""
import functools
import math
import re

from paths import ENGINE_DOC, MARGIN_NOTES, README, RESULTS
from results_io import read_result

VALUE = re.compile(r"<!-- value:([a-z0-9-]+) -->.*?<!-- end value -->", re.DOTALL)
VALUE_NAMES = (
    "analyst-cost", "analyst-cost-low", "analyst-cost-high", "analyst-cost-basis", "compute-price",
    "trials-per-seed", "seeds", "arm-a-features", "aggregate-features", "resamples", "queue-smallest", "queue-largest",
    "runtime-target-minutes", "k-first-step", "k-last-step", "shift-step", "k", "engine-ratio-min", "engine-ratio-max",
    "graph-query-features",
)
PRIOR_WORK = "Weber et al., 2019"
# Landis and Koch (1977): kappa of 0.20 or below is "slight" agreement. A published band, not one fitted to this sample.
SLIGHT_AGREEMENT = 0.20
RULE_OR_JUDGEMENT = ("Whether a chain is true and reaches the queue line is checked by rule; whether it is actionable by "
                     "an investigator is a judgement.")


@functools.cache
def recorded() -> dict:
    """Protocol settings quoted in generated text, read from results/ rather than typed here."""
    periods = read_result("day-one-checks")["data"]["periods"]
    return {
        "shift_step": periods["post_shift_test"][0],
        "known_labels": (periods["training"][0], periods["validation"][1]),
        "arm_a_features": read_result("arm-a-tuning")["data"]["feature_count"],
    }


def arm_label(arm: str) -> str:
    return {"A": f"A, {recorded()['arm_a_features']} local features", "B": "B, plus graph features",
            "D": "D, GraphSAGE on local features"}[arm]


def budget_label(key: str) -> str:
    return f"{int(key)}%"


def pct(x: float) -> str:
    return f"{x:.1%}"


def signed(x: float) -> str:
    return f"{x * 100:+.1f} pts"


def with_ci(value: float, ci: dict) -> str:
    return f"{pct(value)} ({pct(ci['low'])} to {pct(ci['high'])})"


def diff_with_ci(c: dict) -> str:
    ci = c["interval_95"]
    return f"{signed(c['difference'])} ({signed(ci['low'])} to {signed(ci['high'])}), {c['verdict']}"


def results_block(ev: dict) -> str:
    m, ci, cmp = ev["metrics"], ev["intervals"], ev["comparisons_b_minus_a"]
    pre, post = "pre_shift_test", "post_shift_test"
    rows = [
        "| Arm | Precision at k, pre-shift | Precision at k, post-shift | PR-AUC, pre-shift | PR-AUC, post-shift | Cost per true positive |",
        "|---|---|---|---|---|---|",
    ]
    for arm, label in (("A", arm_label("A")), ("B", arm_label("B"))):
        rows.append(
            f"| {label} | {with_ci(m[arm][pre]['precision_at_k_pooled'], ci[pre][arm]['p_at_k'])} "
            f"| {with_ci(m[arm][post]['precision_at_k_pooled'], ci[post][arm]['p_at_k'])} "
            f"| {with_ci(m[arm][pre]['average_precision_pooled'], ci[pre][arm]['ap_pooled'])} "
            f"| {with_ci(m[arm][post]['average_precision_pooled'], ci[post][arm]['ap_pooled'])} | Phase 3 |"
        )
    rows.append(
        f"| B minus A | {diff_with_ci(cmp[pre]['p_at_k'])} | {diff_with_ci(cmp[post]['p_at_k'])} "
        f"| {diff_with_ci(cmp[pre]['ap_pooled'])} | {diff_with_ci(cmp[post]['ap_pooled'])} | |"
    )
    d = "Not built: the kill criterion fired" if ev["kill_criterion"]["fires"] else "Phase 3"
    rows.append(f"| D, GraphSAGE | {d} | | | | |")
    notes = [
        "",
        f"k = {ev['k']} alerts per time step (`results/k.json`). PR-AUC is average precision pooled over labelled "
        f"transactions in the period. Brackets are 95% paired bootstrap intervals, {ev['bootstrap']['resamples']:,} "
        "resamples stratified by time step. A difference is called only when its interval excludes zero. Labelled transactions only; unlabelled is "
        "not licit. Source: `results/evaluation-arms-a-b.json`.",
        "",
        "![Precision at k by test step](site/charts/precision-at-k-arms-a-b.svg)",
        "",
        finding(ev),
    ]
    return "\n".join(rows + notes)


def finding(ev: dict) -> str:
    cmp, m, h3 = ev["comparisons_b_minus_a"], ev["metrics"], ev["h3_relative_fall_in_average_precision"]
    pre, post = cmp["pre_shift_test"]["p_at_k"], cmp["post_shift_test"]["p_at_k"]
    k = ev["k"]
    if ev["kill_criterion"]["fires"]:
        headline = (
            f"Adding graph features did not lift precision at k outside the noise band before the regime shift: "
            f"B minus A was {diff_with_ci(pre)}. As pre-registered, Arm D is not built. On this data, the graph "
            f"features added no lift that this test can detect at a {k}-alert queue. That is not proof that no "
            "relational signal exists; it is the absence of a measurable gain over a tuned local-feature model."
        )
        if pre["interval_95"]["high"] < 0:
            headline = (
                f"Adding graph features lowered precision at k before the regime shift: B minus A was "
                f"{diff_with_ci(pre)}. As pre-registered, Arm D is not built."
            )
    else:
        headline = (
            f"Adding graph features lifted precision at k before the regime shift: B minus A was {diff_with_ci(pre)}. "
            "Arm D is built in Phase 3 to test whether learned message passing adds more than hand-built graph features."
        )
    shift = (
        f"After the shift at step {recorded()['shift_step']}, precision at k was "
        f"{pct(m['A']['post_shift_test']['precision_at_k_pooled'])} for A and {pct(m['B']['post_shift_test']['precision_at_k_pooled'])} for B; B minus A {diff_with_ci(post)}. "
        f"There are fewer illicit labels than alerts after the shift, so no model could exceed "
        f"{pct(m['A']['post_shift_test']['precision_at_k_ceiling'])} there (before the shift the ceiling is "
        f"{pct(m['A']['pre_shift_test']['precision_at_k_ceiling'])}). "
        f"Mean per-step PR-AUC fell by {pct(h3['A']['relative_fall'])} for A and {pct(h3['B']['relative_fall'])} for B "
        "from the pre-shift to the post-shift period. H3 is assessed across all arms in Phase 3."
    )
    limits = (
        "This is one Bitcoin transaction graph with anonymised features. It says nothing directly about account-level "
        "payments graphs. The post-shift period has few illicit labels, which caps precision at k there."
    )
    return f"**Phase 2 finding.** [in review] {headline} {shift} {limits}"


def replace_block(text: str, name: str, content: str) -> str:
    pattern = re.compile(
        rf"(<!-- generated:{name} [^\n]*-->\n).*?(\n<!-- end generated:{name} -->)", re.DOTALL
    )
    if not pattern.search(text):
        raise SystemExit(f"README.md has no generated:{name} block")
    return pattern.sub(lambda mt: mt.group(1) + content + mt.group(2), text)


def sentence(s: str) -> str:
    return s[:1].upper() + s[1:]


def share_text(x: float) -> str:
    return "less than 0.1%" if x < 0.001 else f"at most {pct(x)}"


def euro(x) -> str:
    return "n/a" if x is None else f"€{x:,.0f}" if x >= 100 else f"€{x:,.2f}"


def cost_cell(cost: dict, arm: str, period: str) -> str:
    c = cost["by_arm"][arm][period]["cost_per_true_positive_eur"]
    return f"{euro(c['central'])} ({euro(c['low'])} to {euro(c['high'])})"


def outside(ci: dict) -> bool:
    return ci["low"] > 0 or ci["high"] < 0


def diff_cell(c: dict) -> str:
    """Table form: bold marks a difference whose interval excludes zero, stated once under the table."""
    ci, d = c["interval_95"], signed(c["difference"])
    return f"{f'**{d}**' if outside(ci) else d} ({signed(ci['low'])} to {signed(ci['high'])})"


def joined(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


MATRIX = (
    ("comparable", "Tabular performs comparably to graph features", "Do not introduce graph complexity"),
    ("economics", "Graph features improve detection economics", "Invest in graph-derived features, not graph models"),
    ("gnn", "The GNN adds material value beyond graph features", "Investigate whether the operational burden is justified"),
    ("similar", "All arms perform similarly", "Do not invest further on the basis of this dataset"),
)


def matrix_applies(ev: dict, cost: dict) -> dict:
    """The decision rules, written before Arm D ran. Only their presentation has changed since."""
    pre = "pre_shift_test"
    ba, db, da = (ev["comparisons"][p][pre]["p_at_k"] for p in ("B minus A", "D minus B", "D minus A"))
    c = {arm: cost["by_arm"][arm][pre]["cost_per_true_positive_eur"]["central"] for arm in ("A", "B")}
    b_beats_a = ba["interval_95"]["low"] > 0
    cheaper_b = c["B"] is not None and c["A"] is not None and c["B"] < c["A"]
    h2_rejected = ev["hypotheses"]["H2"]["outcome"].startswith("rejected")
    return {
        "comparable": not b_beats_a,
        "economics": b_beats_a and cheaper_b and not h2_rejected,
        "gnn": h2_rejected,
        "similar": all(x["interval_95"]["low"] <= 0 <= x["interval_95"]["high"] for x in (ba, db, da)),
    }


def build_cost_sentence(build: dict | None, found: dict, alerts: int) -> str:
    days = (build or {}).get("production_days_modelled", {})
    if not (days.get("A") and days.get("B")):
        return ""
    span = lambda d: f"{d['low']:g} to {d['high']:g}"
    return (f" The rule behind that decision leaves out the cost of building. The author's modelled estimate is {span(days['B'])} "
            f"engineer-days for graph features, against {span(days['A'])} for the tabular model, and the return here was "
            f"{found['B'] - found['A']:,} more illicit transactions in {alerts:,} alerts. Whether that pays back is not tested.")


def answer_block(ev: dict, cost: dict, build: dict | None) -> str:
    pre, post = "pre_shift_test", "post_shift_test"
    m, cmp = ev["metrics"], ev["comparisons"]
    ba, db = cmp["B minus A"][pre]["p_at_k"], cmp["D minus B"][pre]["p_at_k"]
    found = {a: cost["by_arm"][a][pre]["true_positives"] for a in ("A", "B", "D")}
    alerts = cost["by_arm"]["A"][pre]["alerts"]
    ci = lambda c: f"{signed(c['difference'])} ({signed(c['interval_95']['low'])} to {signed(c['interval_95']['high'])})"
    if outside(ba["interval_95"]):
        lift = (f"Before the regime shift, adding graph features to a tuned tabular model "
                f"{'raised' if ba['difference'] > 0 else 'lowered'} precision at k by {ci(ba)}: {found['B']:,} illicit "
                f"transactions found in {alerts:,} alerts, against {found['A']:,} without them.")
    else:
        lift = (f"Before the regime shift, adding graph features to a tuned tabular model made no difference this test "
                f"can detect: B minus A was {ci(ba)}, within the noise band.")
    place = "below" if db["interval_95"]["high"] < 0 else "above" if db["interval_95"]["low"] > 0 else "level with"
    gnn = f"The graph neural network ranked {place} the graph features, at {ci(db)}."
    p_pre = {a: m[a][pre]["precision_at_k_pooled"] for a in ("A", "B", "D")}
    p_post = {a: m[a][post]["precision_at_k_pooled"] for a in ("A", "B", "D")}
    moved = "fell" if all(p_post[a] < p_pre[a] for a in p_pre) else "was"
    shift = (f"After the shift, every arm's precision at k {moved} to between {pct(min(p_post.values()))} and "
             f"{pct(max(p_post.values()))}, where the few illicit labels left cap it at {pct(m['A'][post]['precision_at_k_ceiling'])}.")
    by_precision = sorted(p_pre, key=lambda a: -p_pre[a])
    cpt = {a: cost["by_arm"][a][pre]["cost_per_true_positive_eur"]["central"] for a in ("A", "B", "D")}
    same_order = by_precision == sorted(cpt, key=lambda a: cpt[a])
    cost_line = ("Modelled cost per true positive ranks the arms in the same order as precision at k, because every arm "
                 "works the same number of alerts." if same_order else
                 "Modelled cost per true positive: " + ", ".join(f"{a} {euro(cpt[a])}" for a in ("A", "B", "D")) + ".")
    applies = matrix_applies(ev, cost)
    decisions = [d for key, _, d in MATRIX if applies[key]]
    decision = ("Decision, for this Bitcoin dataset only: " + "; ".join(d[:1].lower() + d[1:] for d in decisions) + "."
                if decisions else "None of the decisions written in advance applies.")
    building = build_cost_sentence(build, found, alerts) if found["B"] > found["A"] and applies["economics"] else ""
    return (f"{lift} {gnn} {shift} {cost_line}\n\n**{decision}**{building} Costs are modelled, not measured. Nothing here "
            "transfers to payments without the account-level data this dataset lacks. Sources: "
            "`results/evaluation-phase-3.json`, `results/cost-per-true-positive.json`"
            + (", `results/build-days.json`." if building else "."))


def h1_by_construction(h1: dict) -> bool:
    """(B - A) / (max(B, D) - A) is exactly 1 whenever B >= D, so an interval of [1, 1] means B beat D in every resample."""
    ci = h1["interval_95"]
    return ci is not None and ci["low"] == 1.0 and ci["high"] == 1.0


def seeds_at_search_edge(tuning: dict) -> int:
    """Seeds whose chosen learning rate (log scale) or epoch count lies in the top tenth of the span their own trials
    covered: the check behind the change_log entry of 2026-11-19 that kept Arm D's search space fixed."""
    count = 0
    for seed in tuning["per_seed"]:
        for key, scale in (("learning_rate", math.log), ("epochs", float)):
            tried = [scale(t["config"][key]) for t in seed["trials"]]
            lo, hi = min(tried), max(tried)
            if hi > lo and (scale(seed["best_config"][key]) - lo) / (hi - lo) >= 0.9:
                count += 1
                break
    return count


def illicit_share(period: dict) -> float:
    return sum(s["illicit"] for s in period["per_step"]) / sum(s["labelled"] for s in period["per_step"])


def post_shift_caveat(ev: dict, budget: dict | None) -> str:
    post, m = "post_shift_test", ev["metrics"]
    found = {a: {s["time_step"]: s["true_positives_at_k"] for s in m[a][post]["per_step"]} for a in ("A", "B")}
    gain = {t: found["B"][t] - found["A"][t] for t in found["A"]}
    total = sum(gain.values())
    if total <= 0:
        return ""
    top = sorted(sorted(gain, key=lambda t: -gain[t])[:2])
    seeds = [b[post]["precision_at_k_pooled"] - a[post]["precision_at_k_pooled"]
             for a, b in zip(ev["per_seed"]["A"], ev["per_seed"]["B"])]
    u = {a: m[a][post]["unlabelled_share_of_top_k_all_nodes"] for a in ("A", "B")}
    text = (f"- **B's gain after the shift is less certain than its interval suggests.** B found {total} more illicit "
            f"transactions than A, and {sum(gain[t] for t in top)} of them came from steps {top[0]} and {top[1]}. Seed by "
            f"seed, the gain ran from {signed(min(seeds))} to {signed(max(seeds))}. On mean per-step PR-AUC, B minus A was "
            f"{diff_with_ci(ev['comparisons']['B minus A'][post]['ap_mean'])}. Ranked over every transaction, unlabelled "
            f"ones would fill {pct(u['A'])} of A's queue and {pct(u['B'])} of B's.")
    if budget:
        lo = min(budget["curve"])
        at = {a: budget["curve"][lo][post][a]["precision_at_k_pooled"] for a in ("A", "B")}
        text += f" With {int(lo)}% of the training labels, the gain was {signed(at['B'] - at['A'])}."
    return text


def finding_phase3(ev: dict, tuning_d: dict | None) -> str:
    m, cmp, k = ev["metrics"], ev["comparisons"], ev["k"]
    pre, post = "pre_shift_test", "post_shift_test"
    p = {a: m[a][pre]["precision_at_k_pooled"] for a in ("A", "B", "D")}
    ranked = sorted(p, key=lambda a: -p[a])
    ba, db, da = (cmp[name][pre]["p_at_k"] for name in ("B minus A", "D minus B", "D minus A"))
    parts = [
        f"Before the regime shift, on point estimates, the arms ranked {ranked[0]}, then {ranked[1]}, then {ranked[2]} "
        "on precision at k. "
        f"B minus A was {diff_with_ci(ba)}; D minus B {diff_with_ci(db)}; D minus A {diff_with_ci(da)}. "
        f"No arm could exceed {pct(m['A'][pre]['precision_at_k_ceiling'])}, because some steps hold fewer illicit labels "
        "than the queue has places."
    ]
    if da["interval_95"]["high"] < 0:
        parts.append(
            "Given A's local features plus the transaction graph, the GNN still ranked below A. "
            f"That matches the direction of the published comparison ({PRIOR_WORK})."
        )
    q = {a: m[a][post]["precision_at_k_pooled"] for a in ("A", "B", "D")}
    parts.append(
        f"After the shift at step {recorded()['shift_step']}, precision at k was {pct(q['A'])} for A, {pct(q['B'])} for B "
        f"and {pct(q['D'])} for D, "
        f"against a ceiling of {pct(m['A'][post]['precision_at_k_ceiling'])} set by the number of illicit labels. "
        f"The illicit share of labelled transactions fell from {pct(illicit_share(m['A'][pre]))} to "
        f"{pct(illicit_share(m['A'][post]))}; the dataset's paper ({PRIOR_WORK}) puts the shift down to a dark market closing. "
        "B minus A was "
        + "; ".join(f"{'' if i == 0 else name + ' '}{diff_with_ci(cmp[name][post]['p_at_k'])}"
                    for i, name in enumerate(("B minus A", "D minus B", "D minus A"))) + "."
    )
    edge = seeds_at_search_edge(tuning_d) if tuning_d else 0
    parts.append(
        "This is one Bitcoin transaction graph with anonymised features. It says nothing directly about account-level "
        "payments graphs. Arm D's search space was fixed before any result and was not widened afterwards"
        + (f", although in {edge} of {len(tuning_d['per_seed'])} seeds the chosen learning rate or number of epochs "
           "sat in the top tenth of the values tried, so a wider search might narrow the gap." if edge else ".")
    )
    return "**Phase 3 finding.** " + " ".join(parts)


def results_block_phase3(ev: dict, cost: dict, budget: dict | None) -> str:
    m, ci, cmp = ev["metrics"], ev["intervals"], ev["comparisons"]
    pre, post = "pre_shift_test", "post_shift_test"
    rows = [
        "| Arm | Precision at k, pre-shift | Precision at k, post-shift | PR-AUC, pre-shift | PR-AUC, post-shift "
        "| Cost per true positive, pre-shift | Cost per true positive, post-shift |",
        "|---|---|---|---|---|---|---|",
    ]
    for arm in ("A", "B", "D"):
        rows.append(
            f"| {arm_label(arm)} | {with_ci(m[arm][pre]['precision_at_k_pooled'], ci[pre][arm]['p_at_k'])} "
            f"| {with_ci(m[arm][post]['precision_at_k_pooled'], ci[post][arm]['p_at_k'])} "
            f"| {with_ci(m[arm][pre]['average_precision_pooled'], ci[pre][arm]['ap_pooled'])} "
            f"| {with_ci(m[arm][post]['average_precision_pooled'], ci[post][arm]['ap_pooled'])} "
            f"| {cost_cell(cost, arm, pre)} | {cost_cell(cost, arm, post)} |"
        )
    for pair in ("B minus A", "D minus B", "D minus A"):
        c = cmp[pair]
        rows.append(f"| {pair} | {diff_cell(c[pre]['p_at_k'])} | {diff_cell(c[post]['p_at_k'])} "
                    f"| {diff_cell(c[pre]['ap_pooled'])} | {diff_cell(c[post]['ap_pooled'])} | | |")
    a = cost["assumptions"]["analyst_cost_per_alert_eur"]
    seeds = ev["per_seed"]
    by_seed = [b[pre]["precision_at_k_pooled"] - a_[pre]["precision_at_k_pooled"] for a_, b in zip(seeds["A"], seeds["B"])]
    u = {x: m[x][pre]["unlabelled_share_of_top_k_all_nodes"] for x in ("A", "B", "D")}
    notes = [
        "",
        f"- **Reading the table.** k = {ev['k']} alerts per time step (`results/k.json`). PR-AUC is average precision "
        f"pooled over labelled transactions in the period. Brackets on metrics are 95% paired bootstrap intervals, "
        f"{ev['bootstrap']['resamples']:,} resamples stratified by time step. A difference in **bold** is outside the "
        "noise band: its interval excludes zero. The others are not separable.",
        f"- **Labelled transactions only.** Unlabelled transactions are left out, not counted as licit. Ranked over every "
        f"transaction in a step, unlabelled ones would fill {pct(u['A'])} of A's top {ev['k']} before the shift, "
        f"{pct(u['B'])} of B's and {pct(u['D'])} of D's. Precision at k describes only the labelled rest of the queue.",
        f"- **What the intervals leave out.** Each arm's scores are the mean of its {len(seeds['A'])} seeds' models, each "
        "tuned on its own; a deployment would run one model. The intervals hold those scores fixed and treat "
        "transactions within a step as independent, so they leave out retraining with other seeds and may be too "
        "narrow where linked transactions move together. Seed by seed, B minus A on pre-shift precision at k ran from "
        f"{signed(min(by_seed))} to {signed(max(by_seed))}.",
        *filter(None, [post_shift_caveat(ev, budget)]),
        f"- **Cost is modelled, not measured.** Analyst cost of {money(a['central'])} per alert, plus measured tuning time "
        f"priced at {money(cost['assumptions']['compute_eur_per_vcpu_hour'])} per vCPU-hour. The bracket is the "
        f"analyst-cost range of {money(a['low'])} to {money(a['high'])}, not a confidence interval.",
        "",
        "Sources: `results/evaluation-phase-3.json`, `results/cost-per-true-positive.json`.",
        "",
        "![Precision at k by test step, all arms](site/charts/precision-at-k-all-arms.svg)",
    ]
    return "\n".join(rows + notes)


def hypotheses_block(ev: dict, budget: dict | None) -> str:
    h = ev["hypotheses"]
    h1, h2, h3 = h["H1"], h["H2"], h["H3"]
    ap = {a: ev["metrics"][a]["pre_shift_test"]["average_precision_pooled"] for a in ("A", "B", "D")}
    h1_ev = ("Undefined" if h1["interval_95"] is None else
             f"{h1['point']:.2f} ({h1['interval_95']['low']:.2f} to {h1['interval_95']['high']:.2f})")
    h1_ev = (f"Share of lift, PR-AUC pre-shift: {h1_ev}. Supported only if the whole interval is at or above half, "
             "as pre-registered.")
    h1_outcome = sentence(h1["outcome"])
    if h1_by_construction(h1):
        h1_outcome += ", but trivially"
        h1_ev = (f"Share of lift, PR-AUC pre-shift: {h1['point']:.0f} in every resample, because B beat D each time, so "
                 "all the available lift was B's own.")
        if ap["D"] < ap["A"]:
            h1_ev += (f" D's PR-AUC was also below A's ({pct(ap['D'])} against {pct(ap['A'])}): the GNN added no lift "
                      "for graph features to capture.")
        h1_ev += " The rule needs the whole interval at or above half."
    pairs = "; ".join(
        f"{name} {signed(v['difference'])} ({signed(v['interval_95']['low'])} to {signed(v['interval_95']['high'])}), "
        + ("outside" if outside(v["interval_95"]) else "within") + " the noise band"
        for name, v in h3["pairs"].items()
    )
    h3_ev = ("Relative fall in mean per-step PR-AUC: " + "; ".join(f"{a} fell {pct(v)}" for a, v in h3["relative_fall"].items())
             + f". Differences in fall, positive where the more complex arm fell more: {pairs}. "
             "Supported needs all three above zero.")
    rows = [
        "| Hypothesis | Outcome | Evidence |",
        "|---|---|---|",
        f"| **H1.** Graph-derived features capture the majority of available lift | {h1_outcome} | {h1_ev} |",
        f"| **H2.** The GNN does not justify its cost | {sentence(h2['outcome'])} "
        f"| D minus B, precision at k pre-shift: {diff_with_ci(ev['comparisons']['D minus B']['pre_shift_test']['p_at_k'])}. "
        f"{sentence(h2['definition'])}. |",
        f"| **H3.** Simpler arms degrade less after the regime shift | {sentence(h3['outcome'])} "
        f"| {h3_ev} |",
    ]
    if budget:
        h4 = budget["H4"]
        b, d = h4["B minus A"], h4["D minus A, reported alongside"]
        lo, hi = min(budget["curve"]), max(budget["curve"])
        pre_lo, pre_hi = budget["curve"][lo]["pre_shift_test"], budget["curve"][hi]["pre_shift_test"]
        h4_ev = (f"B minus A, precision at k pre-shift: at {budget_label(lo)} of training labels, "
                 f"{diff_with_ci(pre_lo['B minus A'])}; at {budget_label(hi)}, {diff_with_ci(pre_hi['B minus A'])}. "
                 f"Change from {budget_label(hi)} to {budget_label(lo)}, positive if the advantage "
                 f"widened: {signed(b['widening'])} ({signed(b['interval_95']['low'])} to {signed(b['interval_95']['high'])}), "
                 + ("outside" if outside(b["interval_95"]) else "within") + " the noise band. ")
        d_ci = f"{signed(d['widening'])} ({signed(d['interval_95']['low'])} to {signed(d['interval_95']['high'])})"
        if d["interval_95"]["high"] < 0:
            h4_ev += f"Alongside: the GNN fell further behind A as labels shrank, by {d_ci}, outside the noise band"
        elif d["interval_95"]["low"] > 0:
            h4_ev += f"Alongside: the GNN closed on A as labels shrank, by {d_ci}, outside the noise band"
        else:
            h4_ev += f"Alongside, D minus A changed by {d_ci}, within the noise band"
        rows.append(
            f"| **H4.** The graph-feature advantage widens as labels get scarcer | {sentence(h4['outcome'])} | {h4_ev}. |"
        )
    else:
        rows.append("| **H4.** The graph-feature advantage widens as labels get scarcer | Pending | Label-budget curve still running |")
    rows += ["", "Outcomes follow the rules fixed in `change_log.md` before Arm D or any label budget ran. Source: "
             "`results/evaluation-phase-3.json`" + (", `results/label-budget-curve.json`." if budget else ".")]
    if budget:
        rows += ["", "![Label-budget curve](site/charts/label-budget-curve.svg)"]
    return "\n".join(rows)


def decision_block(ev: dict, cost: dict) -> str:
    cmp = ev["comparisons"]
    pre = "pre_shift_test"
    pairs = ("B minus A", "D minus B", "D minus A")
    ba, db = cmp["B minus A"][pre]["p_at_k"], cmp["D minus B"][pre]["p_at_k"]
    c = {arm: cost["by_arm"][arm][pre]["cost_per_true_positive_eur"]["central"] for arm in ("A", "B")}
    found = {arm: cost["by_arm"][arm][pre]["true_positives"] for arm in ("A", "B")}
    alerts = cost["by_arm"]["A"][pre]["alerts"]
    applies = matrix_applies(ev, cost)
    separable = [p for p in pairs if outside(cmp[p][pre]["p_at_k"]["interval_95"])]
    yes = lambda flag: "**Yes**" if flag else "No"
    evidence = {
        "comparable": f"B minus A, precision at k pre-shift: {diff_with_ci(ba)}",
        "economics": (f"B beats A outside the noise band: {'yes' if ba['interval_95']['low'] > 0 else 'no'}. Before the "
                      f"shift, B found {found['B']:,} illicit transactions in {alerts:,} alerts, against A's "
                      f"{found['A']:,}. Modelled cost per true positive: A {euro(c['A'])}, B {euro(c['B'])}"),
        "gnn": f"D minus B: {diff_with_ci(db)}. H2 {ev['hypotheses']['H2']['outcome']}",
        "similar": ("Yes: every pairwise interval on pre-shift precision at k includes zero" if applies["similar"] else
                    f"No: {joined(separable)} {'is' if len(separable) == 1 else 'are'} outside the noise band"),
    }
    rows = [
        "| Finding | Product decision | Applies here | Evidence |",
        "|---|---|---|---|",
        *[f"| {finding} | {decision} | {yes(applies[key])} | {evidence[key]} |" for key, finding, decision in MATRIX],
        "",
        "_Which row applies is decided by code from `results/`, using rules written before "
        "Arm D ran. They weigh the cost of working alerts, not the cost of building an arm, which is estimated in "
        "[`03-the-margin/NOTES.md`](03-the-margin/NOTES.md). The findings and decisions are adapted from GPT-6's review of the PRD (`PROMPTS.md`), adopted "
        "with the matrix in `docs/prd-review.md`; they are about this dataset and do not transfer to payments without "
        "the account-level data this dataset lacks._",
    ]
    return "\n".join(rows)


def leakage_sentence(gate: dict) -> str:
    dropped = gate["dropped_features"]
    # Floating-point noise below the tolerance varies between identical runs, so an exact-zero claim would not reproduce.
    moved = f"moved by more than {gate['tolerance']:g}"
    tests = "the future-edge, label-shuffle or own-label tests"
    if not dropped:
        return f"No feature {moved} under {tests} (`results/leakage-tests.json`)."
    names = ", ".join(f"`{n}`" for n in dropped)
    return (f"{names} moved for training transactions whose own labels were flipped, and "
            f"{'was' if len(dropped) == 1 else 'were'} dropped from Arm B, as pre-registered. No other feature {moved} "
            "(`results/leakage-tests.json`).")


def fall_separability(h3: dict) -> str:
    """Pair differences are positive where the first-named arm fell more, as evaluate_phase3.py defines them."""
    pairs = h3["pairs"]
    named = [f"{x if v['difference'] > 0 else y}'s fall beyond {y if v['difference'] > 0 else x}'s"
             for p, v in pairs.items() if outside(v["interval_95"]) for x, y in [p.split(" minus ")]]
    if not named:
        return "No difference between the arms' falls is outside the noise band (H3)."
    if len(named) == len(pairs):
        return "Every difference between the arms' falls is outside the noise band (H3)."
    return (f"Only {joined(named)} {'is' if len(named) == 1 else 'are'} outside the noise band; the other differences "
            "are not separable (H3).")


def limitations_block(ev: dict, cost: dict, budget: dict | None, gate: dict) -> str:
    cmp, h = ev["comparisons"], ev["hypotheses"]
    pre = "pre_shift_test"
    ba, db, da = (cmp[name][pre]["p_at_k"] for name in ("B minus A", "D minus B", "D minus A"))
    share = max(cost["by_arm"][a][pre]["compute_share_of_cost"] for a in ("A", "B", "D"))
    demonstrated = [
        f"On this dataset, before the regime shift, adding graph features to a tuned local-feature model changed "
        f"precision at k by {diff_with_ci(ba)}.",
        f"A two-layer GraphSAGE on the same local features, against graph features: D minus B {diff_with_ci(db)}. "
        f"Against the local-feature model alone: D minus A {diff_with_ci(da)}.",
        f"After the regime shift at step {recorded()['shift_step']}, mean per-step PR-AUC fell by "
        + ", ".join(f"{pct(v)} for {a}" for a, v in h["H3"]["relative_fall"].items()) + ". " + fall_separability(h["H3"]),
        leakage_sentence(gate),
    ]
    suggested = [
        f"H1, whether hand-built graph features capture most of the available lift: {h['H1']['outcome']}"
        + (", but only by construction, because B beat D in every resample. It says nothing about how much a "
           "stronger GNN might add." if h1_by_construction(h["H1"]) else "."),
        f"Compute is {share_text(share)} of modelled cost per true positive for every arm. Analyst time dominates, "
        "so alert quality matters more than compute. Neither term includes the cost of building an arm.",
    ]
    if budget:
        lo, hi = min(budget["curve"]), max(budget["curve"])
        a_lo = budget["curve"][lo]["pre_shift_test"]["A"]["precision_at_k_pooled"]
        a_hi = budget["curve"][hi]["pre_shift_test"]["A"]["precision_at_k_pooled"]
        suggested.append(f"H4, whether the graph-feature advantage widens as labels get scarcer: {budget['H4']['outcome']}. "
                         "Validation labels were kept in full at every budget, so small-budget results are somewhat optimistic. "
                         f"A's precision at k was {pct(a_lo)} at {budget_label(lo)} of training labels and {pct(a_hi)} "
                         f"at {budget_label(hi)}.")
    return ("**What this demonstrates.**\n\n" + "\n".join(f"- {x}" for x in demonstrated)
            + "\n\n**What this suggests.**\n\n" + "\n".join(f"- {x}" for x in suggested))


def evidence_block(e: dict, review: dict | None) -> str:
    k = e["k"]
    pre = e["by_period"]["pre_shift_test"]
    cols = (pre["all_flagged"], pre["flagged_illicit"], pre["flagged_licit"])
    share = lambda x: "n/a" if x is None else pct(x)
    rows = [
        "| Before the shift | All queued | Queued and illicit | Queued and licit |",
        "|---|---|---|---|",
        "| Transactions queued by Arm B | " + " | ".join(str(c["flagged"]) for c in cols) + " |",
        "| With a chain: at least one same-step link | " + " | ".join(share(c["with_chain"]) for c in cols) + " |",
        "| With a two-hop chain | " + " | ".join(share(c["with_two_hop_chain"]) for c in cols) + " |",
        "| Highest-scoring neighbour also in Arm A's queue for its step | "
        + " | ".join(share(c["strongest_link_in_stage_one_top_k"]) for c in cols) + " |",
        "| Also queued by Arm A, without graph features | " + " | ".join(share(c["also_queued_by_arm_a"]) for c in cols) + " |",
        "| Median transactions within two hops | " + " | ".join(f"{c['median_two_hop_size']:.0f}" for c in cols) + " |",
    ]
    t, known, d = e["truth_check"], e["links_to_a_known_label"]["count"], e["arm_d"]
    a_share = cols[0]["also_queued_by_arm_a"]
    known_steps = "steps {} to {}".format(*recorded()["known_labels"])
    notes = [
        f"Every chain is built with `graph/queries/`, and all {t['facts_checked']:,} "
        f"facts in them were recomputed in SQL from the columnar store; "
        + ("none disagreed. " if t["facts_false"] == 0 else f"{t['facts_false']} disagreed. ")
        + (f"{pct(a_share)} of the queue would have been queued by Arm A without any graph feature, so for most queued "
           "transactions the chain is context rather than the reason they were queued. " if a_share > 0.5 else "")
        + "A chain can never cite a counterparty whose label was known at scoring time: edges never cross time steps, "
        + (f"and there are no links from a queued transaction to {known_steps}. " if known == 0 else
           f"and {known} links reach {known_steps}. ")
        + "On payments data the strongest evidence is often a link to a confirmed bad account; this dataset cannot show one.",
        "",
        f"**Arm D cannot produce a chain.** Across the {d['flagged']:,} transactions Arm D queued in both periods, its "
        f"score depends on a median of {d['receptive_field_median_transactions']:.0f} transactions within two hops, "
        "through learned weights. The traversal can list them but not say which mattered, "
        "and a post-hoc explainer would add an approximation, not a fact about the graph.",
        "",
        review_note(e, review),
    ]
    return "\n".join(rows + [""] + notes)


def review_note(e: dict, r: dict | None) -> str:
    if r is None:
        return (f"{RULE_OR_JUDGEMENT} A seeded sample of {e['review']['sample']} "
                "is drawn for the author to score. Source: `results/evidence-chains.json`.")
    where = (f"{RULE_OR_JUDGEMENT} A seeded sample of {r['sample']} chains "
             f"from the pre-shift queue is scored by the author in `{r['sheet']}`, outside git because the chains name "
             f"transactions; the scores are saved without them in [`{r['scores_file']}`]({r['scores_file']}). ")
    source = "Source: `results/evidence-chain-review.json`."
    limit = "so this suggests whether the chains would serve an investigator; it does not demonstrate it. "
    second = r.get("second_scorers")
    pairs = [p for p in r["agreement"] if p["chains_scored_by_both"]] if second else []
    if r["scored"] == 0 and not pairs:
        return where + "Not yet scored. " + source
    text = where
    if r["scored"]:
        yes = r["answered_yes"]
        so_far = f"{r['scored']} of {r['sample']} scored so far" if r["scored"] < r["sample"] else f"All {r['sample']} scored"
        text += (f"{so_far}: {yes['actionable']} actionable, the one judgement; on the two checks, {yes['true']} true "
                 f"and {yes['sufficient']} sufficient; {r['yes_to_all_three']} all three. {r.get('author_protocol', '')} ")
    else:
        text += "The author's answers are not yet in. "
    if not pairs:
        return text + f"One scorer and a small sample, {limit}" + source
    names = {"author": "the author", "peer": "the peer", **{s: m["who"] for s, m in second["by_model"].items()}}
    text += f"{second['who']}, scored the same chains blind: {second['protocol']} "
    peer = r.get("peer")
    if peer and peer["scored"]:
        text += f"{peer['who']}, {peer['protocol']} "
    text += ("On actionable, the one judgement, the same answer came from " + joined(
        [f"{names[a]} and {names[b]} on {p['same_answer']['actionable']} of {p['chains_scored_by_both']}"
         for p in pairs for a, b in [p["between"]]]) + ". ")
    if any(p.get("independent") is False for p in pairs):
        text += f"{r['independence']} "
    yes_counts = {"author": (r["answered_yes"]["actionable"], r["scored"]),
                  **{s: (m["answered_yes"]["actionable"], m["scored"]) for s, m in second["by_model"].items()}}
    if peer and peer["scored"]:
        yes_counts["peer"] = (peer["answered_yes"]["actionable"], peer["scored"])
    kappas = [(a, b, cohen_kappa(p, yes_counts.get(a), yes_counts.get(b))) for p in pairs for a, b in [p["between"]]]
    corrected = all(k is not None for _, _, k in kappas)
    if corrected:
        text += ("Corrected for chance with Cohen's kappa, where 0 is what chance alone would give and 1 is full "
                 "agreement, actionable agreement was " + joined([f"{k:.2f} for {names[a]} and {names[b]}"
                                                                  for a, b, k in kappas]) + ". ")
        for s in yes_counts:
            mine = [k for a, b, k in kappas if s in (a, b)]
            if mine and max(mine) <= SLIGHT_AGREEMENT:
                text += (f"Every pair with {names[s]} is at or below {SLIGHT_AGREEMENT:.2f}, slight agreement on Landis "
                         f"and Koch's scale: {names[s]} answered yes to actionable on {yes_counts[s][0]} of "
                         f"{yes_counts[s][1]} chains, so its raw agreement with the others is close to what chance "
                         "would give. ")
    checks = [p for p in pairs if p["between"][0] == "author"]
    if checks:
        text += ("On true and sufficient, which the chain template decides, " + joined(
            [f"{names[p['between'][1]]} matched the author on {p['same_answer']['true']} and "
             f"{p['same_answer']['sufficient']} of {p['chains_scored_by_both']}" for p in checks]) + ". ")
        if "Claude" in r.get("author_protocol", "") and any("Claude" in m["who"] for m in second["by_model"].values()):
            text += ("The author's draft and one second scorer are both Claude models, so agreement between them may "
                     "reflect a shared model family as much as shared judgement. ")
    if corrected:
        return text + f"Kappa on so few chains is imprecise and is given here without an interval, {limit}" + source
    return text + f"Raw agreement, not corrected for chance, on a small sample, {limit}" + source


def cohen_kappa(pair: dict, a: tuple | None, b: tuple | None) -> float | None:
    """Actionable agreement corrected for chance, from each scorer's yes count and the pair's same-answer count. Exact for
    yes/no answers only when both scorers scored exactly the pair's chains, so it is left out otherwise."""
    n = pair["chains_scored_by_both"]
    if not (a and b and n and a[1] == n == b[1]):
        return None
    pa, pb = a[0] / n, b[0] / n
    chance = pa * pb + (1 - pa) * (1 - pb)
    return None if chance == 1 else (pair["same_answer"]["actionable"] / n - chance) / (1 - chance)


def runtime_block(rt: dict) -> str:
    m = rt["machine"]
    return (f"The last clean-clone run of `make all` took {rt['elapsed_seconds'] / 3600:.1f} hours on an {m['cpu']} with "
            f"{m['performance_cores']} performance cores, against the specification's target of "
            f"{rt['specification_target_minutes']} minutes. The target gave way to full tuning: every arm is tuned in "
            "full at every label budget, and that stage dominates. The figure includes install and download, which "
            "depend on the network. Source: `results/pipeline-runtime.json`.")


QUEUE_TABLE_SIZES = (50, 200, 500)


def queue_block(ev: dict) -> str:
    k = ev["k"]
    periods = (("pre_shift_test", "Before the shift"), ("post_shift_test", "After the shift"))
    below, above = [q for q in QUEUE_TABLE_SIZES if q < k], [q for q in QUEUE_TABLE_SIZES if q > k]
    grid = [r["queue_per_step"] for r in ev["metrics"]["A"]["pre_shift_test"]["queue_curve"]]
    rows = [
        "| Arm, period | " + " | ".join([f"{q} per step" for q in below] + [f"k = {k} per step, pre-committed"]
                                       + [f"{q} per step" for q in above]) + " |",
        "|---" * (len(below) + len(above) + 2) + "|",
    ]
    volumes = []
    for period, label in periods:
        steps = len(ev["metrics"]["A"][period]["per_step"])
        volumes.append(f"{k * steps:,} alerts {label.lower()} ({steps} steps)")
        for arm in ("A", "B", "D"):
            m = ev["metrics"][arm][period]
            curve = {r["queue_per_step"]: r for r in m["queue_curve"]}
            cell = lambda p, r: f"{pct(p)} / {pct(r)}"
            at = {q: cell(curve[q]["precision"], curve[q]["recall"]) for q in QUEUE_TABLE_SIZES}
            rows.append(f"| {arm}, {label.lower()} | " + " | ".join(
                [at[q] for q in below] + [cell(m["precision_at_k_pooled"], m["recall_at_k_pooled"])] + [at[q] for q in above])
                + " |")
    notes = [
        "",
        "Each cell is precision / recall, pooled over the period, from seed-averaged scores. "
        f"At the pre-committed k = {k} per step the queue holds {' and '.join(volumes)}.",
        "",
        "**What this does not establish.** Which arm is better at any queue size other than k: the curve has no "
        f"intervals, and arms are compared only at k = {k}, on paired resamples (H2 to H4 above). Nor does it choose a "
        "queue size: k was fixed from the training and validation steps before any test step was read. The other sizes "
        "are round numbers for reading the table, picked after the curve was published, and decide nothing. Labelled "
        "transactions only; unlabelled is not licit. "
        f"Every {grid[1] - grid[0]} alerts from {min(grid)} to {max(grid)} is in `results/evaluation-phase-3.json`.",
        "",
        "![Precision and recall across queue sizes](site/charts/queue-volume-across-operating-points.svg)",
    ]
    return "\n".join(rows + notes)


WORKLOAD_NAMES = {"degree": "Degree", "two_hop": "Two-hop size", "neighbour_scores": "Neighbour scores",
                  "pagerank": "PageRank"}


def engine_block(e: dict) -> str:
    w, cfg, m, g = e["workloads"], e["configuration"], e["machine"], e["graph"]
    rows = [
        "| Workload | What it does | LadybugDB, median (first run) | DuckDB, median (first run) | LadybugDB time ÷ DuckDB time | Largest output difference |",
        "|---|---|---|---|---|---|",
    ]
    for name, x in w.items():
        s = x["seconds"]
        rows.append(
            f"| {WORKLOAD_NAMES.get(name, name)} | {x['description']} "
            f"| {s['ladybug']['median_of_repeats']:.2f}s ({s['ladybug']['first_run']:.2f}s) "
            f"| {s['duckdb']['median_of_repeats']:.2f}s ({s['duckdb']['first_run']:.2f}s) "
            f"| {x['ratio_ladybug_to_duckdb']:.1f} | {x['max_difference_between_engines']:.1g} |"
        )
    engines = cfg["engines"]
    memory = f"{int(m['memory_bytes']) / 2**30:.0f} GB" if m.get("memory_bytes") else "memory not recorded"
    ratios = {name: x["ratio_ladybug_to_duckdb"] for name, x in w.items()}
    widest = [WORKLOAD_NAMES.get(n, n) for n in sorted(ratios, key=lambda n: -ratios[n])[:2]]
    if min(ratios.values()) > 1:
        learnt = (f"**What it showed.** On every workload here the columnar store was faster, by {min(ratios.values()):.1f} "
                  f"to {max(ratios.values()):.1f} times, with the widest gaps on {widest[0]} and {widest[1].lower()}.")
    elif max(ratios.values()) < 1:
        learnt = (f"**What it showed.** On every workload here the graph store was faster, by "
                  f"{1 / max(ratios.values()):.1f} to {1 / min(ratios.values()):.1f} times.")
    else:
        learnt = "**What it showed.** Neither engine was faster on every workload; the ratio column gives each."
    notes = [
        "",
        learnt,
        "",
        f"{g['nodes']:,} transactions, {g['edges']:,} edges, {g['time_steps']} time steps. {engines['ladybug']['name']} "
        f"{engines['ladybug']['version']}; {engines['duckdb']['name']} {engines['duckdb']['version']}. "
        f"{cfg['threads']} threads in both, {cfg['repeats']} repeats after a first run, engine order alternated between "
        f"repeats. {cfg['storage']}. {cfg['result_format']}. Machine: {m['cpu']}, {m['performance_cores']} performance "
        f"cores, {memory}, {m['platform']}, Python {m['python']}.",
        "",
        "**Confounds.**",
        "",
        *[f"- {c}" for c in e["confounds"]],
        "",
        f"**What this does not establish.** {e['does_not_establish']}",
        "",
        "Source: `results/engine-comparison.json`.",
    ]
    return "\n".join(rows + notes)


def money(x: float) -> str:
    return f"€{x:,.0f}" if x == int(x) else f"€{x:,.2f}"


def build_days_block(d: dict) -> str:
    lab, production = d["lab_minutes"], d["production_days_modelled"]
    rows = ["| Arm | Lab build time, minutes (estimated from git) | Production estimate, engineer-days (modelled) | Basis |",
            "|---|---|---|---|"]
    for arm, m in lab.items():
        p = production[arm]
        if p is None:
            span, basis = "Not yet recorded", ""
        else:
            span = f"{p['low']:g}" if p["low"] == p["high"] else f"{p['low']:g} to {p['high']:g}"
            basis = p["basis"]
        rows.append(f"| {arm} | About {m['estimate']:.0f}, at most {m['upper_bound']:.0f} | {span} | {basis} |")
    return "\n".join(rows + [
        "",
        f"**How lab time is estimated.** {d['lab_method']} History up to commit `{d['lab_history_end']}`.",
        "",
        f"**What it does not show.** {d['lab_caveat']} Neither column is an input to cost per true positive.",
        "",
        "Source: `results/build-days.json`.",
    ])


def is_result(name: str) -> bool:
    return (RESULTS / f"{name}.json").is_file()


def prose_values() -> dict:
    v = {}
    if is_result("cost-per-true-positive"):
        a = read_result("cost-per-true-positive")["data"]["assumptions"]
        analyst = a["analyst_cost_per_alert_eur"]
        v |= {"analyst-cost": money(analyst["central"]), "analyst-cost-low": money(analyst["low"]),
              "analyst-cost-high": money(analyst["high"]), "analyst-cost-basis": a["basis"],
              "compute-price": money(a["compute_eur_per_vcpu_hour"])}
    if all(is_result(f"arm-{arm}-tuning") for arm in "abd"):
        tuning = [read_result(f"arm-{arm}-tuning")["data"] for arm in "abd"]
        trials, seeds = {t["trials_per_seed"] for t in tuning}, {len(t["seeds"]) for t in tuning}
        if len(trials) != 1 or len(seeds) != 1:
            raise SystemExit("Arms A, B and D were not tuned with the same trials and seeds, as the README says they were")
        v |= {"trials-per-seed": str(trials.pop()), "seeds": str(seeds.pop()),
              "arm-a-features": str(tuning[0]["feature_count"])}
    if is_result("day-one-checks"):
        checks = read_result("day-one-checks")["data"]
        v |= {"aggregate-features": str(checks["feature_groups_used"]["aggregate"]),
              "shift-step": str(checks["periods"]["post_shift_test"][0])}
        if is_result("arm-a-tuning") and is_result("arm-b-tuning"):
            v["graph-query-features"] = str(read_result("arm-b-tuning")["data"]["feature_count"] - sum(checks["feature_groups_used"].values()))
    if is_result("k"):
        k = read_result("k")["data"]
        first, last = k["steps"]
        v |= {"k": str(k["k"]), "k-first-step": str(first), "k-last-step": str(last)}
    if is_result("engine-comparison"):
        ratios = [x["ratio_ladybug_to_duckdb"] for x in read_result("engine-comparison")["data"]["workloads"].values()]
        v |= {"engine-ratio-min": f"{min(ratios):.1f}", "engine-ratio-max": f"{max(ratios):.1f}"}
    if is_result("evaluation-phase-3"):
        ev = read_result("evaluation-phase-3")["data"]
        sizes = [r["queue_per_step"] for r in ev["metrics"]["A"]["pre_shift_test"]["queue_curve"]]
        v |= {"resamples": f"{ev['bootstrap']['resamples']:,}", "queue-smallest": str(min(sizes)),
              "queue-largest": str(max(sizes))}
    if is_result("pipeline-runtime"):
        v["runtime-target-minutes"] = str(read_result("pipeline-runtime")["data"]["specification_target_minutes"])
    return v


def fill_values(text: str, values: dict, doc: str) -> str:
    """A span whose source result does not exist yet keeps its last generated value."""
    def fill(m: re.Match) -> str:
        name = m.group(1)
        if name not in VALUE_NAMES:
            raise SystemExit(f"{doc} asks for an unknown value {name!r}")
        return f"<!-- value:{name} -->{values[name]}<!-- end value -->" if name in values else m.group(0)
    return VALUE.sub(fill, text)


JUNCTION_NODES = {
    "P1": ("phase", '["Phase 1, foundations<br/>loader, cross-step<br/>edge check, thin slice,<br/>versions pinned,<br/>pre-registration tagged"]'),
    "J1": ("decision", '{"Slice working at the<br/>end of session one?"}'),
    "F1": ("stop", '["Ship a method write-up<br/>the ladder and the protocol<br/>stand without the experiment"]'),
    "P2": ("phase", '["Phase 2, the ladder<br/>Arm A, local features only;<br/>Arm B, graph features;<br/>leakage tests, seeds,<br/>bootstrap"]'),
    "J2": ("decision", '{"Does B beat A<br/>outside the noise band?"}'),
    "P3": ("phase", '["Phase 3<br/>the expensive rung<br/>Arm D, label-budget curve,<br/>cost per true positive"]'),
    "J3": ("decision", '{"Does D beat B by the<br/>pre-registered margin, its<br/>interval excluding zero?"}'),
    "J4": ("decision", '{"Does B\'s advantage<br/>widen as labels<br/>get scarcer?"}'),
    "F3N": ("finding", '["Publish: graph ML does not<br/>earn its cost here<br/>the prediction held"]'),
    "F3Y": ("finding", '["Publish: graph ML earns<br/>its cost here<br/>the prediction was wrong,<br/>and what changed it"]'),
    "F4": ("finding", '["Either way, a finding<br/>how each arm behaves<br/>as labels get scarcer"]'),
    "J5": ("decision", '{"Are all arms inside<br/>the noise band?"}'),
    "F5N": ("finding", '["Publish: relational signal<br/>already sits in the local<br/>features; Arm D not built"]'),
    "F5Y": ("stop", '["Publish: the comparison<br/>is underpowered; say what<br/>data would separate them"]'),
    "P4": ("phase", '["Phase 4, the argument<br/>decision matrix, charts,<br/>evidence chains,<br/>governance, decision log,<br/>engine comparison"]'),
    "P5A": ("phase", '["Phase 5a, monitoring<br/>drift detector on<br/>unlabelled signals,<br/>second pre-registration,<br/>results explorer"]'),
    "J6": ("decision", '{"Does each combined rule<br/>meet both pre-registered<br/>criteria?"}'),
    "F6": ("finding", '["Either way, a finding<br/>lag and false alarms<br/>read together, on<br/>one known shift"]'),
    "P5": ("planned", '["Phase 5, planned<br/>actor-level dataset,<br/>heterogeneous graph"]'),
}
JUNCTION_STYLES = (
    "classDef phase fill:#1f4e79,stroke:#1f4e79,color:#ffffff",
    "classDef decision fill:#f3f4f6,stroke:#4a4f55,stroke-width:2px,color:#1d1d1f",
    "classDef finding fill:#2e7d4f,stroke:#2e7d4f,color:#ffffff",
    "classDef stop fill:#9a6a14,stroke:#9a6a14,color:#ffffff",
    "classDef off fill:#ffffff,stroke:#b0b4b9,stroke-dasharray:4 3,color:#7a8088",
    "classDef planned fill:#ffffff,stroke:#1f4e79,stroke-dasharray:4 3,color:#1f4e79",
)


DRIFT_NAMES = {"F": "local features", "S_A": "Arm A's scores", "S_B": "Arm B's scores", "T": "node degree",
               "L": "label rate", "combined_A": "Arm A's combined rule", "combined_B": "Arm B's combined rule"}
DRIFT_ROWS = (("F", "Local features, stability index"), ("S_A", "Arm A's scores, Kolmogorov-Smirnov"),
              ("S_B", "Arm B's scores, Kolmogorov-Smirnov"), ("T", "Node degree, Kolmogorov-Smirnov"),
              ("L", "Label rate, labelled check only"))
DRIFT_CRITERIA = {"detection_lag_at_most_2_steps": "lag", "at_most_1_false_alarm_in_8_stable_steps": "false alarms"}


def steps_text(x: float) -> str:
    n = f"{x:.1f}".removesuffix(".0")
    return f"{n} step" if n == "1" else f"{n} steps"


def drift_lag_cell(s: dict, w: dict) -> str:
    if not s["detected"]:
        return f"not detected by step {w['shift'][1]}"
    return f"{steps_text(s['detection_lag'])}, at step {w['shift_step'] + s['detection_lag']}"


def drift_lag_range(s: dict, w: dict) -> str:
    ci, last = s["stability"]["detection_lag"], w["shift"][1] - w["shift_step"] + 1
    bound = lambda x: "not detected" if x >= last else steps_text(x)
    return span(bound(ci["low"]), bound(ci["high"]))


def span(low: str, high: str) -> str:
    return low if low == high else f"{low} to {high}"


def drift_alarm_cell(s: dict) -> str:
    return f"{s['false_alarms']} of {s['stable_steps']} ({pct(s['false_alarm_rate'])})"


def drift_row(label: str, s: dict, w: dict) -> str:
    ci = s["stability"]["false_alarm_rate"]
    return (f"| {label} | {drift_lag_cell(s, w)} | {drift_lag_range(s, w)} | {drift_alarm_cell(s)} "
            f"| {span(pct(ci['low']), pct(ci['high']))} |")


def drift_label(d: dict) -> str:
    return ", ".join(f"{arm}: {'yes' if c['success']['succeeds'] else 'no'}" for arm, c in d["combined"].items())


def drift_verdict(text: str) -> str:
    code, _, rest = text.partition(" ")
    return f"{DRIFT_NAMES[code]} {rest}" if code in DRIFT_NAMES else text


def drift_pair(name: str) -> str:
    first, second = name.split(" minus ")
    return f"{DRIFT_NAMES[first]} minus {DRIFT_NAMES[second]}"


def drift_success(arm: str, c: dict) -> str:
    sc = c["success"]
    failed = [DRIFT_CRITERIA[k] for k in sc["failed_criteria"]]
    fragile = [DRIFT_CRITERIA[k] for k in DRIFT_CRITERIA if sc[k]["fragile"]]
    outcome = "meets both pre-registered criteria" if sc["succeeds"] else f"fails on {joined(failed)}"
    note = f"; the result on {joined(fragile)} is fragile, because its stability range crosses the bar" if fragile else ""
    return f"Arm {arm}'s combined rule ({', '.join(DRIFT_NAMES[f] for f in c['families'])}) {outcome}{note}."


def drift_prediction_reason(p: dict, shift_step: int, censored_as: int) -> str:
    """Which clause of the stated expectation decided it, since its first half can hold while a refutation applies."""
    if p["outcome"] != "wrong":
        return ""
    lag = p["lags_with_not_detected_as_7"]
    reasons = []
    if p["feature_block_fired_first"]:
        reasons.append("the feature block fired first")
    if p["no_unlabelled_signal_before_label_rate"]:
        if lag["L"] >= censored_as:
            reasons.append(f"no signal fired by step {shift_step + censored_as - 1}")
        else:
            first = min(v for name, v in lag.items() if name != "L")
            when = "at the same step" if first == lag["L"] else "after it"
            reasons.append(f"label rate fired at step {shift_step + lag['L']} and the earliest unlabelled signal "
                           f"fired {when}, not before")
    held = (" The first half held: a score signal fired within two steps of the shift, and before the feature "
            "block.") if p["score_signals_fired_first_within_2_steps"] else ""
    return f" It was wrong because {' and '.join(reasons)}.{held}"


def drift_caveats(d: dict) -> str:
    """Says so when a signal that fired at the shift was already firing, or moved further, in the stable steps."""
    w, sig, points = d["windows"], d["signals"], []
    shift_step, (first, last) = w["shift_step"], w["stable"]
    at = {name: {r["step"]: r for r in s["per_step"]} for name, s in sig.items()}
    alarms = {name: [t for t in range(first, last + 1) if rows[t]["fires"]] for name, rows in at.items()}
    if at["L"][shift_step]["fires"] and alarms["L"]:
        run = 0
        while run < len(alarms["L"]) and at["L"][last - run]["fires"]:
            run += 1
        lead = f", including every step from {last - run + 1} to {last}" if run > 1 else ""
        points.append(f"Label rate fired at step {shift_step}, but it also fired at {len(alarms['L'])} of the "
                      f"{sig['L']['stable_steps']} stable steps{lead}, so it is weak evidence that label rate noticed "
                      "the shift.")
    for name in ("S_A", "S_B"):
        here = at[name][shift_step]
        larger = [t for t in alarms[name] if at[name][t]["statistic"] > here["statistic"]]
        if here["fires"] and larger:
            seen = joined([f"{at[name][t]['statistic']:.3f} at step {t}" for t in larger])
            points.append(f"{DRIFT_NAMES[name]} differed from the validation steps by {here['statistic']:.3f} at step {shift_step}, but by {seen}, "
                          "before the shift, so that alarm does not stand out from its false alarms.")
    return f"**Read that verdict with care.** {' '.join(points)} The pre-registered verdict is unchanged." if points else ""


def drift_block(d: dict) -> str:
    w, sig, comb = d["windows"], d["signals"], d["combined"]
    stable, shift = w["stable"], w["shift"]
    rows = [
        f"| Signal | Detection lag after step {w['shift_step']} | Lag, stability range | False alarms, steps {stable[0]} "
        f"to {stable[1]} | False-alarm rate, stability range |",
        "|---|---|---|---|---|",
    ]
    rows += [drift_row(label, sig[name], w) for name, label in DRIFT_ROWS]
    rows += [drift_row(f"**Combined rule, Arm {arm}**", c, w) for arm, c in comb.items()]
    censored_as = d["rules"]["not_detected_in_differences"]
    called = [f"{drift_pair(name)}: lag {signed_steps(c['detection_lag'], censored_as)}, "
              f"{drift_verdict(c['detection_lag']['verdict'])}"
              for name, c in d["paired_differences"].items() if c["detection_lag"]["verdict"] != "within the noise band"]
    called += [f"{drift_pair(name)}: false-alarm rate {signed(c['false_alarm_rate']['difference'])} "
               f"({signed(c['false_alarm_rate']['interval_95']['low'])} to "
               f"{signed(c['false_alarm_rate']['interval_95']['high'])}), {drift_verdict(c['false_alarm_rate']['verdict'])}"
               for name, c in d["paired_differences"].items() if c["false_alarm_rate"]["verdict"] != "within the noise band"]
    pairs = len(d["paired_differences"])
    p = d["prediction"]
    prediction = {"held": "held", "wrong": "was wrong", "neither held nor refuted": "neither held nor was refuted"}[p["outcome"]]
    b = d["bootstrap"]
    notes = [
        "",
        f"Each combined rule {d['rules']['combined']}. "
        + " ".join(drift_success(arm, c) for arm, c in comb.items()),
        "",
        "**Read together.** A signal that fires at every step has no lag at all and raises an alarm at every stable "
        "step, and is useless, so neither column means anything alone. Each lag is one observed count from one event. The stability "
        f"ranges come from {b['resamples']:,} resamples of the transactions within each step, the reference window "
        "included: they show how much the result moves when the transactions are resampled, not how the detector would "
        "do on another shift. Intervals call differences only, because zero is the ideal for a lag or a false-alarm "
        "rate on its own.",
        "",
        (f"**Differences outside the noise band**, of {pairs} pre-registered pairs, each on the same resamples: "
         + "; ".join(called) + ". Every other difference is within the noise band." if called else
         f"**No difference is outside the noise band**, across {pairs} pre-registered pairs on the same resamples."),
        "",
        f"**The pre-registered expectation {prediction}.** It read: \"{p['stated']}\""
        + drift_prediction_reason(p, w["shift_step"], censored_as),
        *(["", caveats] if (caveats := drift_caveats(d)) else []),
        "",
        "**What this does not establish.** How the detector would do on another shift, or on gradual drift; the shift at "
        f"step {w['shift_step']} was abrupt, and the shift point, the arms' collapse and the label counts per step were "
        "known before the detector was pre-registered. Label rate has no delay in this dataset, which flatters it against "
        "the unlabelled signals. The thresholds are fixed by convention and judgement, not fitted, so a tuned detector "
        "might do better or worse. This is a cryptocurrency transaction graph, not payments data. "
        "Source: `results/drift-detection.json`.",
    ]
    return "\n".join(rows + notes)


def signed_steps(c: dict, censored_as: int) -> str:
    ci = c["interval_95"]
    note = f", a not-detected lag counted as {censored_as}" if c["censored"] else ""
    return f"{c['difference']:+d} steps ({ci['low']:+.1f} to {ci['high']:+.1f}{note})"


def junctions_block(ab: dict | None, ev3: dict | None, budget: dict | None, drift: dict | None = None) -> str:
    """The pre-registered junctions as Mermaid, the branch each result took drawn heavy. Reads outcomes; decides none."""
    h4 = budget["H4"]["outcome"].replace('"', "'") if budget else None
    edges = [("P1", "J1", None), ("J1", "F1", "no"), ("J1", "P2", "yes"), ("P2", "J2", None),
             ("J2", "P3", "yes"), ("J2", "J5", "no"), ("P3", "J3", None), ("P3", "J4", None),
             ("J3", "F3N", "no"), ("J3", "F3Y", "yes"), ("J4", "F4", h4),
             ("J5", "F5N", "no"), ("J5", "F5Y", "yes"),
             ("F3N", "P4", None), ("F3Y", "P4", None), ("F4", "P4", None), ("F5N", "P4", None), ("F5Y", "P4", None),
             ("P4", "P5A", None), ("P5A", "J6", None), ("J6", "F6", drift_label(drift) if drift else None)]
    taken = set()
    if drift:
        taken |= {("P4", "P5A"), ("P5A", "J6"), ("J6", "F6")}
    if ab:
        taken |= {("P1", "J1"), ("J1", "P2"), ("P2", "J2")}
        if ab["kill_criterion"]["fires"]:
            taken.add(("J2", "J5"))
        else:
            taken.add(("J2", "P3"))
            if ev3:
                finding = "F3Y" if ev3["hypotheses"]["H2"]["outcome"].startswith("rejected") else "F3N"
                taken |= {("P3", "J3"), ("J3", finding), (finding, "P4")}
            if budget:
                taken |= {("P3", "J4"), ("J4", "F4"), ("F4", "P4")}
    on_path = {node for edge in taken for node in edge}
    lines = ["```mermaid", "flowchart TB"]
    lines += [f"    {node}{shape}" for node, (_, shape) in JUNCTION_NODES.items()]
    lines += [f"    {a} -->{f'|\"{label}\"|' if label else ''} {b}" for a, b, label in edges]
    lines.append("    F6 -.-> P5")
    lines += [f"    {style}" for style in JUNCTION_STYLES]
    for node, (kind, _) in JUNCTION_NODES.items():
        lines.append(f"    class {node} {kind if node in on_path or kind == 'planned' else 'off'}")
    lines.append("    linkStyle default stroke:#b0b4b9,stroke-width:1px")
    heavy = [str(i) for i, (a, b, _) in enumerate(edges) if (a, b) in taken]
    if heavy:
        lines.append(f"    linkStyle {','.join(heavy)} stroke:#1d1d1f,stroke-width:3px")
    lines.append("```")
    return "\n".join(lines)


def main() -> None:
    values = prose_values()
    text = fill_values(README.read_text(), values, "README.md")
    drift = read_result("drift-detection")["data"] if is_result("drift-detection") else None
    text = replace_block(text, "junctions", junctions_block(
        read_result("evaluation-arms-a-b")["data"] if (RESULTS / "evaluation-arms-a-b.json").is_file() else None,
        read_result("evaluation-phase-3")["data"] if (RESULTS / "evaluation-phase-3.json").is_file() else None,
        read_result("label-budget-curve")["data"] if (RESULTS / "label-budget-curve.json").is_file() else None,
        drift))
    if drift:
        text = replace_block(text, "drift", drift_block(drift))
    if (RESULTS / "evidence-chains.json").is_file():
        review = read_result("evidence-chain-review")["data"] if (RESULTS / "evidence-chain-review.json").is_file() else None
        text = replace_block(text, "evidence-chains", evidence_block(read_result("evidence-chains")["data"], review))
    if (RESULTS / "engine-comparison.json").is_file() and ENGINE_DOC.is_file():
        ENGINE_DOC.write_text(replace_block(ENGINE_DOC.read_text(), "engine-comparison",
                                            engine_block(read_result("engine-comparison")["data"])))
    phase3 = (RESULTS / "evaluation-phase-3.json").is_file() and (RESULTS / "cost-per-true-positive.json").is_file()
    if phase3:
        ev = read_result("evaluation-phase-3")["data"]
        cost = read_result("cost-per-true-positive")["data"]
        budget = read_result("label-budget-curve")["data"] if (RESULTS / "label-budget-curve.json").is_file() else None
        tuning_d = read_result("arm-d-tuning")["data"] if (RESULTS / "arm-d-tuning.json").is_file() else None
        text = replace_block(text, "results", results_block_phase3(ev, cost, budget) + "\n\n" + finding_phase3(ev, tuning_d))
        text = replace_block(text, "hypotheses", hypotheses_block(ev, budget))
        text = replace_block(text, "queue-volume", queue_block(ev))
        text = replace_block(text, "decision-matrix", decision_block(ev, cost))
        text = replace_block(text, "answer", answer_block(ev, cost, read_result("build-days")["data"] if is_result("build-days") else None))
        text = replace_block(text, "limitations", limitations_block(ev, cost, budget, read_result("leakage-tests")["data"]))
    elif (RESULTS / "evaluation-arms-a-b.json").is_file():
        text = replace_block(text, "results", results_block(read_result("evaluation-arms-a-b")["data"]))
    if (RESULTS / "pipeline-runtime.json").is_file():
        text = replace_block(text, "runtime", runtime_block(read_result("pipeline-runtime")["data"]))
    README.write_text(text)
    margin = fill_values(MARGIN_NOTES.read_text(), values, "03-the-margin/NOTES.md")
    if is_result("build-days"):
        margin = replace_block(margin, "build-days", build_days_block(read_result("build-days")["data"]))
    MARGIN_NOTES.write_text(margin)
    print("README.md generated blocks and quoted values updated")


if __name__ == "__main__":
    main()
