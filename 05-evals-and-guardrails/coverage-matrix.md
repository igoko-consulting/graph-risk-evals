# Coverage matrix

Which failure modes each check catches, which nothing catches yet, and what the checks cost to run. The structure follows the coverage matrix in the AI Evals course (`igoko-consulting/ai-evals`, 05-scale). The modes come from [failure-taxonomy.md](failure-taxonomy.md) and from the risks the README names as untested. Written on 2026-11-22 from the code and the record; updated on 2026-12-09 and, for Phase 5a, on 2026-12-18.

## Coverage

| Failure mode | Caught by | Coverage | Gap |
|---|---|---|---|
| Contaminated baseline | Arm A's feature list asserted in code; `tests/test_feature_contract.py` | Covered | None known |
| A changed pre-registration | Gate 1, which also checks the Phase 5a pre-registration against its own tag before a Phase 5a result is written; `tests/test_prereg_gate.py` | Covered | None known |
| Temporal leakage | Gate 2's future-edge test, every build | Partial | The tests run one reference configuration at the full training-label budget (README caveat) |
| Label-derived leakage | Gate 2's label-shuffle and own-label tests | Partial | As above |
| Selection on test steps | `selection_masks` and `compute_k.py` halt if a selection reaches a test step; `tests/test_no_selection_on_test_steps.py` | Covered | Tested on synthetic data; a selection written outside the shared search needs a test of its own |
| Noise read as a win | Bootstrap intervals; generated wording that applies red line 6 | Partial | The intervals leave out seed-to-seed variation and may be too narrow (README caveat); hand-written text relies on review |
| Results that do not reproduce | Clean-clone reruns; pinned versions; data checked against pinned checksums | Partial | Run on one machine type. The Kaggle route ran on 2026-12-08 and matched the pinned checksums, so the mirror is confirmed against the publisher's copy (`04-the-data/NOTES.md`); a full clean-clone run on the Kaggle files reproduced every non-timing figure on 2026-12-09 |
| Figures typed by hand | Value spans and generated blocks filled from `results/`; the results explorer embeds each file in `results/` unchanged, and `tests/test_render_explorer.py` fails if a copy differs | Partial | Hand-written prose outside generated blocks relies on review, and so does the explorer template's own wording |
| Wrong facts in an evidence chain | Every fact rechecked in SQL against the columnar store | Covered | None known |
| Chains that would not help an investigator | A seeded sample scored by the author, two models and a peer, with chance-corrected agreement ([judge-calibration.md](judge-calibration.md)) | Partial | 30 chains, all from Arm B's pre-shift queue; no interval on agreement; the author's answers are not independent of the models'; no working investigator scored them |
| Scorer answers out of line | The chain-text check on filled sheets; row numbering on model replies; the rule-based sufficient column as a cross-check | Partial | Answers pasted as columns skip the chain-text check; the review's input checks have no unit test |
| A judge that answers without reading | Cohen's kappa for each pair, with slight agreement named | Partial | No interval; 30 chains |
| Independence misreported | Each agreement pair records whether it is independent | Partial | The flag rests on the author's account of who saw what, set by hand in `00-build/evidence_review.py`; nothing checks it against file times |
| Claims beyond the dataset | The honesty rules in `CLAUDE.md`; caveats beside each claim; a cold-reader review | Partial | No automated check |
| Results from uncommitted code | Each result records whether the code had uncommitted changes | Partial | Recorded, not enforced: advisory in [gate-policy.md](gate-policy.md) |
| Text claiming more than the record | The author's review | Partial | Generated text is checked for numbers, not for where a claim comes from or for a missing caveat |
| Undetected regime change | The Phase 5a drift detector, `00-build/drift_detection.py`, on unlabelled signals with label rate as a check; its rules fixed in `01-the-bet/pre-registration-phase-5.md` before it ran; `tests/test_drift_detection.py` pins its firing rule to the tagged text | Partial | It failed its pre-registered criteria on the one shift it was tested on (`results/drift-detection.json`), so it does not yet catch this mode. It runs once, offline, on a past shift: nothing feeds it new steps or alerts anyone. One abrupt event, so its lag is one observation, not a rate; gradual drift is untested; labels here carry no delay, which flatters label rate |
| A detector rule tuned after the event was seen | Gate 1's Phase 5a check and the firing-rule tests above | Partial | The tests read the tagged text, but they could be edited together with the code; only review would catch that. A revised detector needs a new pre-registration and tag, and could not be called a test of this shift |
| Adversarial behaviour, cold start, camouflage | Nothing | Gap | Deferred to Phase 5 |
| Findings that do not hold on another dataset | Nothing | Gap | Deferred to Phase 5 |
| A change merged without the checks | `make test` and clean-clone checks, run by hand | Partial | No continuous integration; deferred in the PRD |

## What runs today, and what it costs

- **Every `make all`:** the unit tests first, the data checksums and load contract at fetch, Arm A's feature check before it trains, then Gate 1 before each write and Gate 2 before each feature-derived write. The tests and the gates are small beside the rest of the run.
- **Every `make all`, after the Arm A and Arm B evaluation:** the drift detector, from the scores that run has just saved. It is small beside the tuning.
- **At each phase gate and before a published update:** a clean-clone run of `make all`. This is almost the whole cost, because it tunes every arm at every label budget. Its duration is in `results/pipeline-runtime.json` and the README.
- **By hand:** review of hand-written text, the author's evidence-chain scores, and the second scorers' and peer's replies, copied in before `make review` checks them.

## Accepted gaps

- **Adversarial behaviour and a second dataset.** Deferred to Phase 5. The dataset is static, so adversarial tests would need a design of their own, and a second dataset is the Phase 5 extension. The README states both beside the claims they limit.
- **Live monitoring.** The drift detector is evaluated offline, once. A static lab has no stream to watch and no one to alert; what it adds is a pre-registered test of whether such a detector would have caught this shift, not a monitor.
- **No continuous integration.** Deferred in the PRD. The one workflow, added in Phase 5a, publishes `site/` to GitHub Pages and checks nothing. A solo lab with every run started by hand loses little from it today; the cost is that a check skipped by hand would go unnoticed.

## Critical gap

- **Closed on 2026-12-08: red line 4 now has a failing test.** When this page was written, red line 4 held by design but had no test, so a later change that read a test step during tuning would have passed every check. `tests/test_no_selection_on_test_steps.py` now makes each selection twice, the second time with every test-step label flipped, and fails if anything changes. Five deliberate breaks were each caught (`change_log.md`, 2026-12-08).
- **Closed on 2026-12-09: Gate 2's decision rule now has unit tests.** Named by the author the same day as the next critical gap: Gate 2 is the repository's central claim, the worst failure that reached shipped code was a fault in exactly this rule ([failure-taxonomy.md](failure-taxonomy.md), rank 3), and `gate_decision` in `00-build/leakage_gate.py` was exercised only by full runs. `tests/test_leakage_gate_decision.py` now pins the rule: any movement beyond the tolerance under the future-edge or label-shuffle test fails the gate and is not dropped; only an own-label move is dropped; tests that tested nothing, or a moved Arm D, fail it; and the tolerance cannot change unnoticed. Eight deliberate breaks, including both forms of the old fault, were each caught. Writing the tests also found a latent hole: an infinite value at the same transaction in both runs made the difference measure NaN, which never exceeds the tolerance, so a real move elsewhere in that feature would have passed. No current feature can be infinite. `max_diff` now counts equal values as no change before taking differences, a test pins it, and because that changed code that writes a result, a clean clone at the fixed commit ran `make all`; every non-timing figure matched exactly (`change_log.md`, 2026-12-09).
- **The next critical gap** is the author's call from the table above.
