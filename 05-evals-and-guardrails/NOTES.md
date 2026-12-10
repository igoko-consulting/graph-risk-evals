# 05-evals-and-guardrails: eval stack, red lines, review queue

## Evidence-chain review

The rubric, from the PRD: is the reason true, sufficient, and actionable by an investigator.

- **Score in the sheet.** `make all` writes `data/store/runs/evidence-chain-review.csv`, a seeded sample of 30 chains from Arm B's pre-shift queue. Answer `true`, `sufficient` and `actionable` with y or n, all three or none, and add a note where it helps.
- **Then run `make review`.** It saves the scores to [`evidence-chain-scores.csv`](evidence-chain-scores.csv) and recounts them into `results/evidence-chain-review.json`, which the README reads. Commit both.
- **Why the scores are kept apart from the chains.** The chains name transactions, and the dataset's licence rules out publishing per-transaction outputs. Each score is saved against a SHA-256 of the chain it judges, so a rerun refills the sheet. A chain that changes cannot inherit a score given to a different one: the run halts instead.
- **Notes are published.** A note holding what looks like a transaction ID is refused.
- **A blank sheet row keeps a saved score.** To withdraw one, edit the saved file.
- **Two blind second scorers.** `make review` also writes `data/store/runs/evidence-chain-review-blind.csv`, which holds only the chain text. GPT-6 and Claude Sonnet 5.5 each score that sheet with the same rubric and definitions, plus a background paragraph on k (the prompt is in [`PROMPTS.md`](../PROMPTS.md)), in a fresh chat, without seeing the author's answers, and reply with columns `row,true,sufficient,actionable,note`. Save each reply as `data/store/runs/evidence-chain-review-gpt-6.csv` or `evidence-chain-review-claude-sonnet-5-5.csv`; the next `make review` checks it, saves it to [`evidence-chain-scores-gpt-6.csv`](evidence-chain-scores-gpt-6.csv) or [`evidence-chain-scores-claude-sonnet-5-5.csv`](evidence-chain-scores-claude-sonnet-5-5.csv), and counts how often each pair of scorers agrees.
- **A blind peer.** A person who has seen no scorer's answers fills in a copy of `data/store/runs/evidence-chain-review-blind.csv`, from the instructions in [`PROMPTS.md`](../PROMPTS.md), and returns it. Save it unchanged as `data/store/runs/evidence-chain-review-peer.csv` and run `make review`; the run refuses the file if any chain text differs from the blind sheet's.

## Gates and failures

Added on 2026-11-22 from the AI Evals course structure (see `change_log.md`), and accepted by the author on 2026-12-09:

- [failure-taxonomy.md](failure-taxonomy.md): every failure found so far, ranked, and what now catches it.
- [gate-policy.md](gate-policy.md): Gate 1, Gate 2 and the other checks, which are hard and which advisory.
- [coverage-matrix.md](coverage-matrix.md): what each check catches, what nothing catches, and the critical gap.
- [judge-calibration.md](judge-calibration.md): the protocol for the second scorers and the peer, how the author's answers were made, and chance-corrected agreement.
- [ship-hold-memo.md](ship-hold-memo.md): the Phase 4 gate decision, recommended as a hold, then as ship once the rerun from the Gate 2 fix reproduced the results. Signed off by the author on 2026-12-10.
