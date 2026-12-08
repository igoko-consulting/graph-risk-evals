# Ship or hold: the Phase 4 gate

[in review]

> **Decision: HOLD**, until the author's review is done. Recommended on 2026-11-22 and brought up to date on 2026-12-08; the decision is the author's.

The form follows the ship-hold memo in the AI Evals course (`igoko-consulting/ai-evals`, 06-culture), under the rules in [gate-policy.md](gate-policy.md). "Ship" here means the author signs off Phase 4 and the write-up loses its `[in review]` markers. The results are already public.

## The answer

Hold the Phase 4 sign-off until the author has edited every item marked `[in review]` and a clean-clone rerun has reproduced the results at the current code, because the interpretation around the numbers is not yet the author's, and the last reproduction predates later changes to the pipeline. The other blocking item, scoring the evidence-chain sample, closed on 2026-12-08.

## The arguments

1. **The numbers are ready; the words are not.** Every result passed Gate 1 and Gate 2, and the last clean-clone rerun reproduced every non-timing figure within the stated tolerance (commit `8970cd1`). The pipeline has changed since, including the red line 4 guards in the arms' selection code, so a rerun from commit `b59fcc4` is under way. The prose that interprets the numbers is marked `[in review]`, and the README tells readers so.
2. **The evidence chains are checked for truth, and a sample is now scored for usefulness.** Every fact in them was recomputed in SQL and none disagreed. Whether a chain is true and sufficient is checked by rule; whether it is actionable is a judgement, scored on a seeded sample by the author, two models and a peer who saw no other scorer's answers. The author's answers were finalised after the models' replies had been seen, so the pairs with the peer are the independent ones (`change_log.md`, 2026-12-08). Agreement is raw and on a small sample, so it suggests whether the chains would serve an investigator and does not demonstrate it ([judge-calibration.md](judge-calibration.md)).
3. **Holding costs little.** This is a learning project with no user waiting on a release. The results are public and reproduce; what the hold delays is the claim that the write-up is final.

## Next step: decision needed

The author, in this order:
1. Edit or accept each `[in review]` item, including the pages added on 2026-11-22.
2. Done on 2026-12-08: the evidence-chain sample was scored by the author, two models and a peer, and `make review` was run from a clean tree.
3. Run a clean-clone check that leaves the tree unchanged. Under way from commit `b59fcc4`.
4. Sign off Phase 4, or record in `change_log.md` why not.

## Evidence

| Check | Status | Source |
|---|---|---|
| Gate 1, pre-registration | Passed for every result | Provenance in each `results/*.json` |
| Gate 2, leakage | Passed; nothing dropped | `results/leakage-tests.json` |
| Clean-clone reproduction | Every non-timing figure reproduced within tolerance at `8970cd1`; a rerun from `b59fcc4` is under way | Commit `8970cd1` |
| Evidence-chain facts | All recomputed in SQL; none disagreed | README, Evidence chains |
| Evidence-chain usefulness | Scored by the author, two models and a peer; raw agreement on a small sample, so it suggests and does not demonstrate | `results/evidence-chain-review.json` |
| Independence of the author's answers | Not independent of the models' replies; recorded as a correction | `change_log.md`, correction of 2026-12-08 |
| Author's edit of the write-up | Open | Items marked `[in review]` |

**Closed on 2026-12-08:** the Kaggle route ran from a fresh clone, and the publisher's copy matched the checksums pinned from the mirror (`04-the-data/NOTES.md`). The evidence-chain sample was scored, and checked against the README's claims about the chains, which say only that the review suggests they would serve an investigator; that check found no contradiction.

## Risk if shipped now

A reader would take draft interpretation as the author's considered view, and results produced by code that has changed since the last reproduction would be presented as reproduced. Neither changes a number; both would weaken the honesty the repository rests on. The evidence chains are no longer presented on their facts alone: the scored review and its limits sit beside them.

## What would change the decision

Both blocking items closed and a clean-clone check that leaves the tree unchanged: ship. A failed reproduction, or a scored sample that contradicts a published claim, keeps it held and is recorded in `change_log.md`.
