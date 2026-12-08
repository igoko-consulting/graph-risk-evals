# 05-evals-and-guardrails: eval stack, red lines, review queue

## Evidence-chain review

The rubric, from the PRD: is the reason true, sufficient, and actionable by an investigator.

- **Score in the sheet.** `make all` writes `data/store/runs/evidence-chain-review.csv`, a seeded sample of 30 chains from Arm B's pre-shift queue. Answer `true`, `sufficient` and `actionable` with y or n, all three or none, and add a note where it helps.
- **Then run `make review`.** It saves the scores to [`evidence-chain-scores.csv`](evidence-chain-scores.csv) and recounts them into `results/evidence-chain-review.json`, which the README reads. Commit both.
- **Why the scores are kept apart from the chains.** The chains name transactions, and the dataset's licence rules out publishing per-transaction outputs. Each score is saved against a SHA-256 of the chain it judges, so a rerun refills the sheet. A chain that changes cannot inherit a score given to a different one: the run halts instead.
- **Notes are published.** A note holding what looks like a transaction ID is refused.
- **A blank sheet row keeps a saved score.** To withdraw one, edit the saved file.
- **Two blind second scorers.** `make review` also writes `data/store/runs/evidence-chain-review-blind.csv`, which holds only the chain text. GPT-6 and Claude Sonnet 5.5 each score that sheet with the same rubric and definitions, plus a background paragraph on k (the prompt is in [`PROMPTS.md`](../PROMPTS.md)), in a fresh chat, without seeing the author's answers, and reply with columns `row,true,sufficient,actionable,note`. Save each reply as `data/store/runs/evidence-chain-review-gpt-6.csv` or `evidence-chain-review-claude-sonnet-5-5.csv`; the next `make review` checks it, saves it to [`evidence-chain-scores-gpt-6.csv`](evidence-chain-scores-gpt-6.csv) or [`evidence-chain-scores-claude-sonnet-5-5.csv`](evidence-chain-scores-claude-sonnet-5-5.csv), and counts how often each pair of scorers agrees.
