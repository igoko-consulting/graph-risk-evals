# Ship or hold: the Phase 4 gate

> **Decision: HOLD**, until the author's review is done. Recommended on 2026-11-22 and brought up to date on 2026-12-09; the decision is the author's.

The form follows the ship-hold memo in the AI Evals course (`igoko-consulting/ai-evals`, 06-culture), under the rules in [gate-policy.md](gate-policy.md). "Ship" here means the author signs off Phase 4 and the write-up loses its `[in review]` markers. The results are already public.

## The answer

Hold the Phase 4 sign-off until the author has edited every item marked `[in review]`, because the interpretation around the numbers is not yet the author's. The evidence-chain sample was scored on 2026-12-08. A clean-clone rerun at `b59fcc4` reproduced the results on 2026-12-09; a fix to Gate 2 the same day changed code that writes a result, so under the rule below a rerun from the fixed commit must reproduce them too, and it is under way.

## The arguments

1. **The numbers are ready; the words are not.** Every result passed Gate 1 and Gate 2, and a clean-clone rerun at commit `b59fcc4` reproduced every non-timing figure within the stated tolerance. The code changes before it, including the red line 4 guards in the arms' selection code, moved no result. Gate 2's first unit tests then found a latent hole in its difference measure, which no current feature can trigger; the fix is in, and the rerun from it is under way. The README's findings were accepted on 2026-12-09; the pages that interpret them further are still marked `[in review]`, and the README tells readers so.
2. **The evidence chains are checked for truth, and a sample is now scored for usefulness.** Every fact in them was recomputed in SQL and none disagreed. Whether a chain is true and sufficient is checked by rule; whether it is actionable is a judgement, scored on a seeded sample by the author, two models and a peer who saw no other scorer's answers. The author's answers were finalised after the models' replies had been seen, so the pairs with the peer are the independent ones (`change_log.md`, 2026-12-08). Agreement is raw and on a small sample, so it suggests whether the chains would serve an investigator and does not demonstrate it ([judge-calibration.md](judge-calibration.md)).
3. **Holding costs little.** This is a learning project with no user waiting on a release. The results are public and reproduce; what the hold delays is the claim that the write-up is final.

## Next step: decision needed

The author, in this order:
1. Edit or accept each `[in review]` item, including the pages added on 2026-11-22.
2. Done on 2026-12-08: the evidence-chain sample was scored by the author, two models and a peer, and `make review` was run from a clean tree.
3. Done on 2026-12-09: a clean clone at commit `b59fcc4` ran `make all`, and only timings, figures derived from them and floating-point noise changed. A rerun from the commit that fixed Gate 2's difference measure is under way.
4. Sign off Phase 4, or record in `change_log.md` why not.

## Evidence

| Check | Status | Source |
|---|---|---|
| Gate 1, pre-registration | Passed for every result | Provenance in each `results/*.json` |
| Gate 2, leakage | Passed; nothing dropped | `results/leakage-tests.json` |
| Clean-clone reproduction | Every non-timing figure reproduced within tolerance at `b59fcc4`; a rerun from the Gate 2 fix is under way | `change_log.md`, 2026-12-09 |
| Evidence-chain facts | All recomputed in SQL; none disagreed | README, Evidence chains |
| Evidence-chain usefulness | Scored by the author, two models and a peer; raw agreement on a small sample, so it suggests and does not demonstrate | `results/evidence-chain-review.json` |
| Independence of the author's answers | Not independent of the models' replies; recorded as a correction | `change_log.md`, correction of 2026-12-08 |
| Author's edit of the write-up | Open: accepted on 2026-12-09, the README's four findings, this memo, the gate policy, the failure taxonomy, the judge calibration, the coverage matrix, the business case, the OKRs, the five go-to-market pages, the engine comparison, the entity resolution note, the team charter, the governance note and the decision log; the other page-level items remain | Items marked `[in review]`; `change_log.md`, 2026-12-09 |

**Closed on 2026-12-08:** the Kaggle route ran from a fresh clone, and the publisher's copy matched the checksums pinned from the mirror (`04-the-data/NOTES.md`). The evidence-chain sample was scored, and checked against the README's claims about the chains, which say only that the review suggests they would serve an investigator; that check found no contradiction.

**2026-12-09:** the clean-clone rerun at `b59fcc4` closed, then reopened when the Gate 2 fix changed code that writes a result.

## Risk if shipped now

A reader would take draft interpretation as the author's considered view. That changes no number, but it would weaken the honesty the repository rests on. The evidence chains are no longer presented on their facts alone: the scored review and its limits sit beside them.

## What would change the decision

Every `[in review]` item edited or accepted, and no code that writes a result changed since the clean-clone rerun at `b59fcc4`: ship. A failed reproduction after such a change, or a scored sample that contradicts a published claim, keeps it held and is recorded in `change_log.md`.
