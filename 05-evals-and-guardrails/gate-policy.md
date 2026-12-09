# Gate policy

What blocks a result, a phase or a publication in this repository, and who can override it. The structure follows the CI gate policy in the AI Evals course (`igoko-consulting/ai-evals`, 04-eval-gates). There is no continuous integration here (deferred in the PRD), so "hard" means the code halts the run, not that a pull request is blocked. Written on 2026-11-22 from the code in `00-build/` and the record; checked against the code and updated on 2026-12-08 and 2026-12-09.

## Gates and their last result

| Check | Method | Gate | Fails when | Last result |
|---|---|---|---|---|
| Unit tests | `make test`, which `make all` runs before anything else | Hard | Any test fails | Passed on 2026-12-09 |
| Gate 1, the pre-registration | `00-build/prereg_gate.py`: SHA-256 of `01-the-bet/pre-registration.md` against the same file in the commit tagged `prereg-v1`, run by `results_io.write_result` before every write to `results/` | Hard | The hashes differ; the tag is missing or not annotated; the file is missing | Every result file records the tag commit and the hash it matched |
| Data checksums and load contract | `loaders/elliptic.py` checks the three CSV files against pinned SHA-256 values, whichever source they came from; `loaders/contract.py` checks the tables, the feature groups and the counts against the PRD | Hard | A checksum differs; a feature group holds an identifier or the time step; a count or label share is outside the PRD's tolerance | Passed on 2026-12-08: the Kaggle copy matched every pinned checksum (`change_log.md`, 2026-12-08, the Kaggle route confirmed) |
| Gate 2, leakage | `00-build/leakage_gate.py` runs the future-edge, label-shuffle and own-label tests; `results_io.py` refuses any feature-derived result unless the gate passed at the current commit, on the same data; `tests/test_leakage_gate_decision.py` pins the decision rule | Hard | Any feature moves beyond the tolerance under the future-edge or label-shuffle test; Arm D's reference scores move; the shuffle changed no label, so tested nothing; the gate ran at another commit or on other data | Passed; nothing dropped (`results/leakage-tests.json`) |
| Own-label flip | Part of Gate 2 | Remedy, not a halt | A two-stage score aggregate moves under this test alone: it is dropped, as the pre-registration allows | Nothing dropped |
| Arm A's features (red line 3) | `features.arm_a` checks the feature set before Arm A is trained | Hard | Arm A has other than the 93 local features; the time step is among them; any column is a copy of the time step | Passed: Arm A trained, and the halt would have stopped it otherwise (`results/arm-a-tuning.json`) |
| No selection on test steps | Every search takes its masks from `selection_masks` in `features.py`, and k its steps from `compute_k.py`; each halts if a selection would reach a test step (red line 4) | Hard | A selection would reach a test step; `tests/test_no_selection_on_test_steps.py` fails if a selection changes when every test-step label is flipped | Tests pass; no breach recorded |
| No win inside the noise band | Generated wording in `render_readme.py` calls a difference only when its interval excludes zero (red line 6) | Hard for generated text; review for hand-written text | A hand-written sentence calls such a difference a win | None found by the audit |
| Equal tuning claimed | The renderer checks trial and seed counts before saying the arms were tuned equally | Hard for generated text | The counts differ | Counts equal (`change_log.md`, 2026-11-20 audit fixes) |
| Evidence-chain review inputs | `evidence_review.py` reads each scorer's answers before anything is written | Hard | Rows are out of order or missing; an answer is not y or n; a chain has some criteria answered and not all three; a note holds what looks like a transaction ID; a filled sheet's chain text differs from the blind sheet's; saved scores judge chains no longer in the sample | Passed for all four scorers (`results/evidence-chain-review.json`). A misaligned peer reply had no chain text to check, so it was caught by hand from the rule-based column instead (`change_log.md`, 2026-12-08, the peer's scores) |
| Phase 2 kill criterion | `evaluate_arms.py` writes `kill_criterion` to `results/evaluation-arms-a-b.json` | Advisory: reported, not enforced by the pipeline | The interval on Arm B minus Arm A does not lie wholly above zero | Did not fire, so Arm D was built (`change_log.md`, 2026-11-19 Phase 2 result) |
| Results from a clean tree | `results_io` records in each result whether the code had uncommitted changes | Advisory: recorded, not enforced | A result is written while the code differs from its commit | All 18 results record a clean tree; 17 come from the clean-clone run from the Gate 2 fix (`eabac4d`) |
| Reproduction | `make all` on a clean clone, at each phase gate and before a published update | Publication gate, run by hand | Any non-timing figure differs beyond the stated tolerance | Reproduced twice on 2026-12-09: at commit `b59fcc4`, where only timings, figures derived from them and floating-point noise changed, and from the Gate 2 fix (`eabac4d`), where only timings and figures derived from them changed (`change_log.md`, 2026-12-09) |

## Which checks are hard, and why

- **Gate 1 and Gate 2 have no override path.** They are the repository's central claim: a result written after the hypotheses moved, or on leaky features, would be worthless however good it looked. The only way past Gate 1 is a new pre-registration, committed on its own and tagged; a tagged commit is never amended (`CLAUDE.md`, Commits).
- **Generated wording is hard because it cannot be argued with mid-build.** The rule is applied by code before anyone has seen the number.

## Which are advisory, and why that is safe

- **The Phase 2 kill criterion.** Building Arm D is a decision, and the criterion's outcome is written to `results/` before Arm D runs, so a reader can check it was honoured. What is missed: nothing stops a future session building Arm D after the criterion fires, other than the written rule.
- **Results from a clean tree.** Each result records its commit and whether the code had uncommitted changes, so a dirty result can be found after the fact. Enforcing it would make every development run commit first. What is missed: a result from uncommitted code can still be written, and only a reader checking provenance would see it.
- **Hand-written text.** Red lines 5 to 7 bind prose outside the generated blocks, and only review checks it. The audit found faults of exactly this kind, which is why this stays a known gap rather than a solved one.

## Who decides

- **The author** signs off each phase, removes `[in review]` markers and decides interpretation.
- **A build session** stops and asks when a red line blocks the work, the data differs from the PRD, a kill criterion fires, an open question blocks implementation, or an assumption would change a result (`CLAUDE.md`, When to stop and ask).
- **Changes to a rule** are recorded as dated entries in `change_log.md` with their reason, as when Gate 2 was tightened at the author's request on 2026-11-20.

The Phase 4 decision under this policy is in [ship-hold-memo.md](ship-hold-memo.md).
