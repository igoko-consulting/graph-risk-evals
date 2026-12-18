# Pre-registration, Phase 5a: drift detection

**Committed before any detector code or detection result exists. Tagged `prereg-phase5-v1`. Never edited.**

The pipeline hashes this file and refuses to write a Phase 5a result unless the hash matches the tagged commit. `prereg-v1` and `01-the-bet/pre-registration.md` are unchanged and are still checked for every result, Phase 5a's included.

**Date committed:** 2026-12-18
**Author:** Martin Cook. Drafted by a build session from the author's brief; the author approved this text before it was tagged.
**Specification:** `prds/prd-v3.md` v3.0, requirement 22

---

## What is being tested

Whether a detector that needs no labels would have noticed the regime shift at step 43, how soon, and at what cost in false alarms during the stable period before it.

Labels arrive late in production, so a detector that waits for them notices degradation after the damage is done. The trigger here is built on unlabelled signal only. Label rate is computed as a secondary check and never triggers.

---

## What is already known, so this is not a blind test

- **The shift point.** The dataset's paper places it at step 43, and `prereg-v1` fixed the post-shift period as steps 43 to 49 before any result.
- **What the shift did to the arms.** Precision at k per step for every arm is in `results/` and the README.
- **The label-rate signal's inputs.** Illicit and licit counts per step are in `results/class-balance-by-time-step.json` and charted in the README. The labelled check is therefore not blind at all.

**Not yet computed.** No code in this repository had compared feature, score or degree distributions across time steps before this file was tagged. Per-node degrees exist as Arm B features; they had never been summarised by step.

What this pre-registration still protects: the signals, windows, thresholds, combining rule and success criteria are fixed here, before the detector computes anything, and are not changed afterwards.

---

## Definitions

| Term | Definition |
|---|---|
| **Shift step** | 43, as fixed by `prereg-v1` |
| **Reference window** | Validation steps 30 to 34, pooled. Out of sample for every arm's scores, because final models are trained on steps 1 to 29 |
| **Stable comparison steps** | Steps 35 to 42, eight steps, each compared on its own with the reference window |
| **Shift comparison steps** | Steps 43 to 49, seven steps, each compared on its own with the reference window |
| **Population** | Every node in the step, labelled or not, for the unlabelled signals. Labelled nodes only for label rate |
| **Scores** | Each node's score is the mean of its five seed scores, as in the arm evaluations |
| **A firing** | A signal's statistic at one comparison step meets or exceeds its threshold. Each step is judged on its own; there is no persistence rule |

---

## Signals and thresholds

**Unlabelled signals.** These may trigger.

| Signal | Statistic at each comparison step | Fires when | Why this threshold |
|---|---|---|---|
| **F**, local features | Population stability index of each of the 93 local features (Arm A's set, time step excluded). Ten bins with edges at the reference window's deciles, merged where equal; bin shares floored at 0.0001. The statistic is the share of the 93 features whose index is at least 0.25 | Share ≥ 0.25 | 0.25 is the conventional line for a significant shift in one variable. Requiring a quarter of the features stops one or two volatile features firing the signal alone |
| **S_A**, Arm A's scores | Two-sample Kolmogorov–Smirnov statistic D between the reference window's scores and the step's scores | D ≥ 0.10 | A round effect size, chosen here in advance. It is not a published standard. A significance test would fire on trivial changes at this dataset's node counts per step |
| **S_B**, Arm B's scores | As S_A, on Arm B's scores | D ≥ 0.10 | As S_A |
| **T**, graph topology | Kolmogorov–Smirnov D on each node's total degree, in-degree plus out-degree, as computed by `graph/queries/in-degree.cypher` and `out-degree.cypher`. Mean degree per step is reported beside it and does not fire | D ≥ 0.10 | The same rule as the score signals, so the families are judged alike |

**Labelled signal.** Secondary confirmation only. It never triggers and is never part of the combined rule.

| Signal | Statistic at each comparison step | Fires when | Why this threshold |
|---|---|---|---|
| **L**, label rate | Illicit share among the step's labelled nodes, against the reference window's, as a two-proportion z statistic | \|z\| ≥ 3 | A three-sigma control limit |

**Combining rule.** The detector for a deployed arm X, A or B, uses three families: F, S_X and T. It fires at a step when **at least two of the three** fire at that step. Arm A's and Arm B's scores are never counted as two families, because Arm B contains Arm A's features. Arm D's scores are not monitored.

**No tuning stage.** Every threshold above is fixed. Calibrating them on the validation steps was considered and rejected, because those steps are the reference window and cannot also show what an unchanged step looks like. No threshold is selected on test steps.

---

## How the detector is evaluated

- **Detection lag.** The first shift comparison step at which a signal, or a combined rule, fires, minus 43. A lag of 0 means it fired at step 43. If it does not fire in steps 43 to 49, it is reported as not detected in the seven post-shift steps.
- **False-alarm rate.** The number of stable comparison steps on which it fires, divided by eight. One false alarm is 12.5 percentage points, so the count is always reported beside the rate.
- **Read together.** A signal that fires at every step has a lag of 0 and a false-alarm rate of 100%, and is useless. Every table and chart that shows one number shows the other.

**Statistics.**

- **One event.** There is one shift, so each lag is one observed count from one event. It is reported as that, not as an estimate of lag on other shifts.
- **Stability interval.** 1,000 resamples of nodes within each time step, stratified by time step, seed 20261119, as in the arm evaluations. The reference window is resampled too, and every statistic, bin edge and firing is recomputed in each resample. The 2.5th and 97.5th percentiles of each lag and each false-alarm rate are reported as the stability of this one event under resampling of its nodes. They are not intervals for other shifts or other data. Degrees are computed once on the full graph; resampling nodes does not rebuild the graph.
- **Paired comparisons.** On the same resamples, for lag and for false-alarm rate: each arm's combined rule minus each of its three signals; S_B minus S_A; and each combined rule minus L. A difference is claimed only when its 95% interval excludes zero. L has no label delay in this dataset, which flatters it against the unlabelled signals; the write-up says so beside the comparison.
- **Not detected.** In a paired difference, a lag that is not detected counts as 7, one past the last post-shift step, and the result is flagged as censored.
- **Zero is not a test for a single number.** For a lag or a false-alarm rate on its own, an interval that includes zero means nothing: zero is the ideal for both. The noise-band rule applies to differences only.

---

## Success criteria

Judged on the observed values, for each arm's combined rule separately. The detector succeeds for an arm only if **both** hold:

1. **Detection lag of at most 2 steps:** it fires by step 45.
2. **At most one false alarm in the eight stable steps:** a false-alarm rate of at most 12.5%.

If only one holds, the detector fails for that arm, and the write-up says which criterion failed. The stability interval is reported beside each criterion; where it crosses a bar, the result is called fragile.

**Why these bars.** Reasoning from practice, uncited. A detector that has fired by the third post-shift step acts well before most labels for those steps would arrive in production. More than one false alarm in eight steps would teach a team to ignore it.

---

## What I expect

The score signals fire first, within two steps of the shift, and the feature block fires later or not at all, because the shift changed the behaviour of the illicit minority more than the population as a whole. If the feature block fires first, or no unlabelled signal fires before label rate does, I was wrong, and the README says so.

---

## What would stop the result being published

- **No reproduction, no result.** The detection result comes from the same clean-clone run that regenerates every Phase 4 result. If that run does not reproduce them, the detection result is not published until the difference is explained.
- **No change after the run.** No signal, window, threshold or rule here is changed once the detector has run. If a signal proves useless, that is the finding. A revised detector would need a new pre-registration and tag, and could not be called a test, because the one event would already have been seen.

---

## What this cannot establish

- **Other shifts.** A lag on one event says nothing about lag on other shifts.
- **Gradual drift.** The step-43 shift was abrupt. Slow drift is untested.
- **Payments.** This is a cryptocurrency transaction graph, not payments data.
- **Label delay.** Labels in this dataset are not delayed. The delay that motivates the design is argued, not modelled.
- **Better thresholds.** Thresholds are fixed by convention and judgement, not fitted to this data. A tuned detector might do better or worse.
