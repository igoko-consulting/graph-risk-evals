"""The author's scores for the evidence-chain review sample, kept in git without the chains.

The chains name transactions, and the dataset's licence rules out publishing per-transaction outputs, so
the sheet the author reads and scores stays in data/store/runs/. Each score is saved to
05-evals-and-guardrails/evidence-chain-scores.csv against a SHA-256 of the chain it judges, so a later run
refills the sheet, and a chain that changes cannot inherit a score given to a different one.

Two second scorers, language models, score the same chains from a sheet that holds only the chain text, so neither
sees the author's answers. A peer, a person who has seen no scorer's answers, fills in that same sheet by hand. Each
reply is saved the same way, and the result counts how often each pair of scorers agrees, and whether the pair is
independent.
"""
import csv
import hashlib
import re
from itertools import combinations

from paths import (REVIEW_REPLIES, REVIEW_REPLY_PEER, REVIEW_SCORES, REVIEW_SCORES_MODELS, REVIEW_SCORES_PEER,
                   REVIEW_SHEET, REVIEW_SHEET_BLIND, ROOT, SECOND_SCORER_SLUGS)
from protocol import require
from results_io import write_result

CRITERIA = ("true", "sufficient", "actionable")
ANSWERS = {"y": "y", "yes": "y", "n": "n", "no": "n", "": ""}
SHEET_COLUMNS = ("node_id", "chain", *CRITERIA, "note")
SCORE_COLUMNS = ("chain_sha256", *CRITERIA, "note")
BLIND_COLUMNS = ("chain", *CRITERIA, "note")
REPLY_COLUMNS = ("row", *CRITERIA, "note")
RUBRIC = "Is the reason true, sufficient, and actionable by an investigator. Each criterion answered y or n."
# Fixed by the author on 2026-12-08, before either scorer scored a chain. Changing them would change what a saved
# score means, so a change needs a dated change_log entry and every chain rescored.
DEFINITIONS = {
    "true": "y if every fact in the chain is consistent with the rest of it and no claim goes beyond what the graph "
            "shows; n if any fact contradicts another or the chain implies a counterparty is known bad.",
    "sufficient": "y if the first-hop neighbour is in the top k of its step by Arm A's model, or, if it is not, the "
                  "second-hop neighbour is; one hop is enough when the first is; n if no cited neighbour is queue-grade "
                  "by Arm A, which means the chain does not reach the queue line, not that the neighbour is low risk.",
    "actionable": "y if an investigator would pull the named counterparty as their next step, because it stands out "
                  "among the transaction's links and so saves them time; n if the named counterparty is one of so many "
                  "links that pulling it first is no better than pulling any other, or the chain gives no reason to look "
                  "beyond the flagged transaction itself. If unsure, score n.",
}
# The chain template (evidence_chains.sentence) decides true and sufficient, so agreement on them shows only that both
# scorers read the template alike; actionable is the one criterion that measures judgement.
KIND = {"true": "rule-based check", "sufficient": "rule-based check", "actionable": "judgement"}
HEADLINE = "actionable"
SECOND_SCORERS = {"gpt-6": "GPT-6", "claude-sonnet-5-5": "Claude Sonnet 5.5"}
SECOND_SCORER = ("Two language models, GPT-6 and Claude Sonnet 5.5, given the same rubric and definitions, plus a "
                 "background paragraph on k")
BLIND_PROTOCOL = ("each scored a sheet holding only the chain text, in a fresh chat with memory off, so neither saw the "
                  "author's answers or the other model's.")
AUTHOR_PROTOCOL = ("True and sufficient were filled by rule from the chain text. Actionable was drafted by Claude Opus 5.5 "
                   "from the same prompt and blind sheet as the two models, then finalised by the author after both "
                   "models' replies had been seen; the author changed some drafted answers, and how many was not recorded.")
PEER = "A peer, a person who had seen no scorer's answers"
PEER_PROTOCOL = ("filled in the same blind sheet by hand, from the same definitions and background paragraph, with the "
                 "output instructions written for a person.")
# Whose answers each scorer had seen before fixing their own. The author saw both models' replies first
# (change_log.md, correction of 2026-12-08); the models and the peer saw none.
SAW_ANSWERS_OF = {"author": set(SECOND_SCORERS)}
INDEPENDENCE = ("A pair is independent when neither scorer saw the other's answers before fixing their own. The author's "
                "actionable answers were finalised after both models' replies had been seen, so the author's agreement "
                "with either model is not independent.")
require(tuple(SECOND_SCORERS) == SECOND_SCORER_SLUGS, "second scorers in evidence_review.py and paths.py differ")


def fingerprint(chain: str) -> str:
    return hashlib.sha256(chain.encode()).hexdigest()


def read_csv(path) -> list[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def read_saved(scores=REVIEW_SCORES) -> dict[str, dict]:
    return {r["chain_sha256"]: r for r in read_csv(scores)} if scores.is_file() else {}


def parse_row(r: dict, chain: str, where: str) -> dict:
    answers = {}
    for c in CRITERIA:
        raw = r.get(c) or ""
        require(raw.strip().lower() in ANSWERS, f"{where}: {c} is {raw!r}; use y, n or leave it blank")
        answers[c] = ANSWERS[raw.strip().lower()]
    require(sum(map(bool, answers.values())) in (0, len(CRITERIA)), f"{where}: answer all three criteria or none")
    note = (r.get("note") or "").strip()
    require(not re.search(r"\d{5,}", note), f"{where}: the note holds what looks like a transaction ID, and notes are published")
    return {"chain_sha256": fingerprint(chain), **answers, "note": note}


def scores_from_sheet(sheet=REVIEW_SHEET) -> list[dict]:
    return [parse_row(r, r["chain"], f"{sheet.name} line {line}") for line, r in enumerate(read_csv(sheet), start=2)]


def scores_from_reply(reply, chains: list[str]) -> list[dict]:
    """A second scorer's reply holds row numbers, not chains: row n judges the blind sheet's nth chain."""
    with open(reply, newline="") as f:
        reader = csv.DictReader(f)
        require(tuple(reader.fieldnames or ()) == REPLY_COLUMNS, f"{reply.name} must have the columns {', '.join(REPLY_COLUMNS)}")
        rows = list(reader)
    require([r["row"].strip() for r in rows] == [str(n) for n in range(1, len(chains) + 1)],
            f"{reply.name} must number its rows 1 to {len(chains)}, in the blind sheet's order")
    return [parse_row(r, chain, f"{reply.name} row {r['row']}") for r, chain in zip(rows, chains)]


def scored(row: dict) -> bool:
    return any(row[c] for c in CRITERIA) or bool(row["note"])


def refuse_stale(saved: dict, current: set, scores=REVIEW_SCORES) -> None:
    stale = [h for h, r in saved.items() if h not in current and scored(r)]
    if stale:
        require(False, f"{len(stale)} saved scores in {scores.relative_to(ROOT)} judge chains that are no "
                           "longer in the review sample, so they cannot be carried over. Move the file aside and score "
                           "the new sample.")


def sync(sheet=REVIEW_SHEET, scores=REVIEW_SCORES) -> list[dict]:
    """Save the sheet's scores in sheet order. A blank sheet row keeps a score already saved for that chain."""
    return save(scores_from_sheet(sheet), scores)


def save(rows: list[dict], scores) -> list[dict]:
    saved = read_saved(scores)
    rows = [r if scored(r) else saved.get(r["chain_sha256"], r) for r in rows]
    refuse_stale(saved, {r["chain_sha256"] for r in rows}, scores)
    with open(scores, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SCORE_COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rows


def write_sheet(sample: list[tuple[int, str]], sheet=REVIEW_SHEET, scores=REVIEW_SCORES) -> None:
    """Called by evidence_chains: saves any scores in the old sheet, then writes the new one refilled from them."""
    if sheet.is_file():
        sync(sheet, scores)
    saved = read_saved(scores)
    refuse_stale(saved, {fingerprint(chain) for _, chain in sample}, scores)
    sheet.parent.mkdir(parents=True, exist_ok=True)
    with open(sheet, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(SHEET_COLUMNS)
        for node_id, chain in sample:
            s = saved.get(fingerprint(chain), {})
            w.writerow([node_id, chain, *(s.get(c, "") for c in CRITERIA), s.get("note", "")])
    if sheet == REVIEW_SHEET:
        write_blind_sheet([chain for _, chain in sample])


def write_blind_sheet(chains: list[str], sheet=REVIEW_SHEET_BLIND) -> None:
    """The second scorers' sheet: the chain text only, never any scorer's answers. Each replies by row number."""
    current = {fingerprint(chain) for chain in chains}
    for scores in (*REVIEW_SCORES_MODELS.values(), REVIEW_SCORES_PEER):
        refuse_stale(read_saved(scores), current, scores)
    sheet.parent.mkdir(parents=True, exist_ok=True)
    with open(sheet, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(BLIND_COLUMNS)
        for chain in chains:
            w.writerow([chain, *("" for _ in CRITERIA), ""])


def unscored(chains: list[str]) -> list[dict]:
    return [{"chain_sha256": fingerprint(chain), **{c: "" for c in CRITERIA}, "note": ""} for chain in chains]


def second_scores(slug: str, chains: list[str]) -> list[dict]:
    """Imports the scorer's reply if one is in data/store/runs/; otherwise keeps its saved scores."""
    reply = REVIEW_REPLIES[slug]
    rows = scores_from_reply(reply, chains) if reply.is_file() else unscored(chains)
    return save(rows, REVIEW_SCORES_MODELS[slug])


def scores_from_filled_sheet(reply, chains: list[str]) -> list[dict]:
    """The peer returns the blind sheet itself, filled in, so each row must still hold its chain, unchanged."""
    with open(reply, newline="", encoding="utf-8-sig") as f:  # a spreadsheet's "CSV UTF-8" export adds a byte-order mark
        reader = csv.DictReader(f)
        require(tuple(reader.fieldnames or ()) == BLIND_COLUMNS, f"{reply.name} must have the columns {', '.join(BLIND_COLUMNS)}")
        rows = list(reader)
    require(len(rows) == len(chains), f"{reply.name} has {len(rows)} rows; the blind sheet has {len(chains)}")
    for n, (r, chain) in enumerate(zip(rows, chains), start=1):
        require(r["chain"] == chain, f"{reply.name} row {n}: the chain text differs from the blind sheet's. Copy the answer "
                                     "columns into a fresh copy of the blind sheet rather than accept an edited chain")
    return [parse_row(r, chain, f"{reply.name} row {n}") for n, (r, chain) in enumerate(zip(rows, chains), start=1)]


def peer_scores(chains: list[str]) -> list[dict]:
    rows = scores_from_filled_sheet(REVIEW_REPLY_PEER, chains) if REVIEW_REPLY_PEER.is_file() else unscored(chains)
    return save(rows, REVIEW_SCORES_PEER)


def independent(a: str, b: str) -> bool:
    return b not in SAW_ANSWERS_OF.get(a, ()) and a not in SAW_ANSWERS_OF.get(b, ())


def counts(rows: list[dict]) -> dict:
    done = [r for r in rows if r["true"]]
    return {"scored": len(done), "answered_yes": {c: sum(r[c] == "y" for r in done) for c in CRITERIA},
            "yes_to_all_three": sum(all(r[c] == "y" for c in CRITERIA) for r in done)}


def agreement(first: list[dict], second: list[dict]) -> dict:
    other = {r["chain_sha256"]: r for r in second if r["true"]}
    both = [(r, other[r["chain_sha256"]]) for r in first if r["true"] and r["chain_sha256"] in other]
    return {"chains_scored_by_both": len(both), "same_answer": {c: sum(a[c] == b[c] for a, b in both) for c in CRITERIA}}


def main() -> None:
    require(REVIEW_SHEET.is_file(), f"{REVIEW_SHEET.relative_to(ROOT)} is missing; run `make all` first")
    rows = sync()
    if not REVIEW_SHEET_BLIND.is_file():
        write_blind_sheet([r["chain"] for r in read_csv(REVIEW_SHEET)])
    chains = [r["chain"] for r in read_csv(REVIEW_SHEET_BLIND)]
    require(sorted(map(fingerprint, chains)) == sorted(r["chain_sha256"] for r in rows),
            "the blind sheet holds different chains from the author's sheet; rerun `make all`")
    scorers = {"author": rows, **{slug: second_scores(slug, chains) for slug in SECOND_SCORERS}, "peer": peer_scores(chains)}
    pairs = ([("author", slug) for slug in SECOND_SCORERS] + [("author", "peer")] + list(combinations(SECOND_SCORERS, 2))
             + [(slug, "peer") for slug in SECOND_SCORERS])
    mine = counts(rows)
    write_result("evidence-chain-review", {
        "sample": len(rows),
        **mine,
        "rubric": RUBRIC,
        "criteria": {c: {"kind": KIND[c], "definition": DEFINITIONS[c]} for c in CRITERIA},
        "headline_criterion": HEADLINE,
        "scorer": "The author.",
        "author_protocol": AUTHOR_PROTOCOL,
        "second_scorers": {
            "who": SECOND_SCORER, "protocol": BLIND_PROTOCOL, "sheet": str(REVIEW_SHEET_BLIND.relative_to(ROOT)),
            "by_model": {slug: {"who": name, **counts(scorers[slug]),
                                "scores_file": str(REVIEW_SCORES_MODELS[slug].relative_to(ROOT))}
                         for slug, name in SECOND_SCORERS.items()},
        },
        "peer": {"who": PEER, "protocol": PEER_PROTOCOL, "sheet": str(REVIEW_SHEET_BLIND.relative_to(ROOT)),
                 **counts(scorers["peer"]), "scores_file": str(REVIEW_SCORES_PEER.relative_to(ROOT))},
        "independence": INDEPENDENCE,
        "agreement": [{"between": [a, b], "independent": independent(a, b), **agreement(scorers[a], scorers[b])}
                      for a, b in pairs],
        "drawn_from": "A seeded sample of Arm B's pre-shift queue, as recorded in results/evidence-chains.json.",
        "scores_file": str(REVIEW_SCORES.relative_to(ROOT)),
        "sheet": str(REVIEW_SHEET.relative_to(ROOT)),
    })
    print(f"evidence-chain review: author {mine['scored']} of {len(rows)} scored; "
          + ", ".join(f"{SECOND_SCORERS[s]} {counts(scorers[s])['scored']}" for s in SECOND_SCORERS)
          + f", peer {counts(scorers['peer'])['scored']}"
          + f"; scores saved under {REVIEW_SCORES.parent.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
