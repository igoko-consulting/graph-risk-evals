from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
STORE = DATA / "store"
RESULTS = ROOT / "results"
QUERIES = ROOT / "graph" / "queries"
CHARTS = ROOT / "site" / "charts"
DATA_NOTES = ROOT / "04-the-data" / "NOTES.md"
README = ROOT / "README.md"
ENGINE_DOC = ROOT / "docs" / "engine-comparison.md"
MARGIN_NOTES = ROOT / "03-the-margin" / "NOTES.md"
GENERATED_DOCS = (README, ENGINE_DOC, DATA_NOTES, MARGIN_NOTES)

DATASET = "elliptic"
COLUMNAR_STORE = STORE / f"{DATASET}.duckdb"
GRAPH_STORE = STORE / f"{DATASET}.lbug"
RUNS = STORE / "runs"
REVIEW_SHEET = RUNS / "evidence-chain-review.csv"
REVIEW_SHEET_BLIND = RUNS / "evidence-chain-review-blind.csv"
REVIEW_SCORES = ROOT / "05-evals-and-guardrails" / "evidence-chain-scores.csv"
SECOND_SCORER_SLUGS = ("gpt-6", "claude-sonnet-5-5")
REVIEW_SCORES_MODELS = {s: ROOT / "05-evals-and-guardrails" / f"evidence-chain-scores-{s}.csv" for s in SECOND_SCORER_SLUGS}
REVIEW_REPLIES = {s: RUNS / f"evidence-chain-review-{s}.csv" for s in SECOND_SCORER_SLUGS}
REVIEW_SCORES_PEER = ROOT / "05-evals-and-guardrails" / "evidence-chain-scores-peer.csv"
REVIEW_REPLY_PEER = RUNS / "evidence-chain-review-peer.csv"
BUILD_DAYS = ROOT / "03-the-margin" / "build-days.csv"
