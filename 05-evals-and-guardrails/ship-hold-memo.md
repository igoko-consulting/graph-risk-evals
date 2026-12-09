# Ship or hold: the Phase 4 gate

> **Recommendation: SHIP.** Recommended as a hold on 2026-11-22, and changed to ship on 2026-12-09 once the last hold cleared; the decision is the author's.

The form follows the ship-hold memo in the AI Evals course (`igoko-consulting/ai-evals`, 06-culture), under the rules in [gate-policy.md](gate-policy.md). "Ship" here means the author signs off Phase 4 and the write-up loses its `[in review]` markers. The results are already public.

## The answer

Sign off Phase 4. Every item marked `[in review]` was edited or accepted by 2026-12-09, so the interpretation around the numbers is now the author's. The evidence-chain sample was scored on 2026-12-08. A clean-clone rerun at `b59fcc4` reproduced the results on 2026-12-09; a fix to Gate 2 the same day changed code that writes a result, so under the rule below a run from the fixed commit (`eabac4d`) had to reproduce them too. It did: every non-timing figure matched exactly.

## The arguments

1. **The words are the author's, and the results reproduce from the current code.** Every result passed Gate 1 and Gate 2, and a clean-clone rerun at commit `b59fcc4` reproduced every non-timing figure within the stated tolerance. The code changes before it, including the red line 4 guards in the arms' selection code, moved no result. Gate 2's first unit tests then found a latent hole in its difference measure, which no current feature can trigger; the fix is in, and a clean-clone run from it matched every non-timing figure exactly. The README's findings, and every page that interprets them, were accepted on 2026-12-09.
2. **The evidence chains are checked for truth, and a sample is now scored for usefulness.** Every fact in them was recomputed in SQL and none disagreed. Whether a chain is true and sufficient is checked by rule; whether it is actionable is a judgement, scored on a seeded sample by the author, two models and a peer who saw no other scorer's answers. The author's answers were finalised after the models' replies had been seen, so the pairs with the peer are the independent ones (`change_log.md`, 2026-12-08). Agreement is reported raw and corrected for chance, on a small sample, so it suggests whether the chains would serve an investigator and does not demonstrate it ([judge-calibration.md](judge-calibration.md)).
3. **Nothing is left for a hold to wait on.** This is a learning project with no user waiting on a release, so holding was cheap while a check was outstanding. None is now.

## Next step: decision needed

The author, in this order:
1. Done on 2026-12-09: every `[in review]` item edited or accepted, including the pages added on 2026-11-22.
2. Done on 2026-12-08: the evidence-chain sample was scored by the author, two models and a peer, and `make review` was run from a clean tree.
3. Done on 2026-12-09: a clean clone at commit `b59fcc4` ran `make all`, and only timings, figures derived from them and floating-point noise changed. The commit that fixed Gate 2's difference measure (`eabac4d`) then changed code that writes a result.
4. Done on 2026-12-09: a clean clone at `eabac4d` ran `make all`, and compared with the committed results only timings and figures derived from them changed.
5. Sign off Phase 4, or record in `change_log.md` why not.

## Evidence

| Check | Status | Source |
|---|---|---|
| Gate 1, pre-registration | Passed for every result | Provenance in each `results/*.json` |
| Gate 2, leakage | Passed; nothing dropped | `results/leakage-tests.json` |
| Clean-clone reproduction | Every non-timing figure reproduced within tolerance at `b59fcc4`, and exactly from the Gate 2 fix (`eabac4d`) | `change_log.md`, 2026-12-09 |
| Evidence-chain facts | All recomputed in SQL; none disagreed | README, Evidence chains |
| Evidence-chain usefulness | Scored by the author, two models and a peer; raw and chance-corrected agreement on a small sample, so it suggests and does not demonstrate | `results/evidence-chain-review.json` |
| Independence of the author's answers | Not independent of the models' replies; recorded as a correction | `change_log.md`, correction of 2026-12-08 |
| Author's edit of the write-up | Closed on 2026-12-09: every `[in review]` item edited or accepted, the last being the margin notes once their production estimates were the author's | `change_log.md`, 2026-12-09 |

**Closed on 2026-12-08:** the Kaggle route ran from a fresh clone, and the publisher's copy matched the checksums pinned from the mirror (`04-the-data/NOTES.md`). The evidence-chain sample was scored, and checked against the README's claims about the chains, which say only that the review suggests they would serve an investigator; that check found no contradiction.

**2026-12-09:** the clean-clone rerun at `b59fcc4` closed, then reopened when the Gate 2 fix changed code that writes a result. The run from the fix closed it again the same day.

## Risk if shipped now

The results on display come from the current code and reproduce from a clean clone. The limits that remain, a small scored sample for the evidence chains and an Arm D search that may have been too narrow, are stated beside their claims; shipping makes the write-up final, it does not remove them.

## What would change the decision

Every `[in review]` item edited or accepted, and no code that writes a result changed since the clean-clone rerun at `eabac4d`: ship. A failed reproduction after such a change, or a scored sample that contradicts a published claim, keeps it held and is recorded in `change_log.md`.
