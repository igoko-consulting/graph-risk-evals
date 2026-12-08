"""Fills the two rule-based checks, true and sufficient, in the author's evidence-chain review sheet.

Both follow from the chain text under the definitions in evidence_review.py, so the author judges only actionable.
Cells already filled, the actionable column and the chain text are left as they are.
"""
import csv
import os
import re

from evidence_review import SHEET_COLUMNS
from paths import REVIEW_SHEET, ROOT
from protocol import require

DEGREES = re.compile(r"It has (\d+) incoming and (\d+) outgoing same-step links, and (\d+) transactions within two hops\.")
FIRST_LINK = re.compile(r"Strongest link: it (pays|receives from) ")
HOP = re.compile(r"(?:pays|receives from) \d+, (?:in the top (\d+) of its step|ranked (\d+) in its step) "
                 r"by Arm A's model \(score ([\d.]+)\)")
KNOWN_BAD = re.compile(r"illicit|known bad|label", re.IGNORECASE)
NOTES = {"true": "T: contradiction", "sufficient": "S: no hop in top k"}


def check_sufficient(chain: str) -> str:
    return "y" if "in the top" in chain else "n"


def check_true(chain: str) -> str | None:
    """None when the chain does not match the template, so the author judges it by hand."""
    degrees = DEGREES.search(chain)
    if degrees is None:
        return None
    incoming, outgoing = int(degrees[1]), int(degrees[2])
    first = FIRST_LINK.search(chain)
    hops = [(bool(top), int(top or ranked), float(score)) for top, ranked, score in HOP.findall(chain)]

    def outranks(a, b) -> bool:
        return (a[0] and not b[0]) or (not a[0] and not b[0] and a[1] < b[1])

    consistent = (
        int(degrees[3]) >= max(incoming, outgoing)
        and (first is None or (outgoing if first[1] == "pays" else incoming) >= 1)
        and all(a[2] >= b[2] for a in hops for b in hops if outranks(a, b))
        and not KNOWN_BAD.search(chain)
    )
    return "y" if consistent else "n"


def prefill(rows: list[dict]) -> tuple[int, int]:
    filled = unmatched = 0
    for r in rows:
        answers = {"true": check_true(r["chain"]), "sufficient": check_sufficient(r["chain"])}
        if answers["true"] is None:
            unmatched += 1
            continue
        changed = False
        for criterion, answer in answers.items():
            if r[criterion].strip():
                continue
            r[criterion], changed = answer, True
            if answer == "n" and NOTES[criterion] not in r["note"]:
                r["note"] = "; ".join(x for x in (r["note"].strip(), NOTES[criterion]) if x)
        filled += changed
    return filled, unmatched


def main() -> None:
    require(REVIEW_SHEET.is_file(), f"{REVIEW_SHEET.relative_to(ROOT)} is missing; run `make all` first")
    with open(REVIEW_SHEET, newline="") as f:
        reader = csv.DictReader(f)
        require(tuple(reader.fieldnames or ()) == SHEET_COLUMNS, f"{REVIEW_SHEET.name} has unexpected columns")
        rows = list(reader)
    chains = [r["chain"] for r in rows]
    filled, unmatched = prefill(rows)
    staged = REVIEW_SHEET.with_suffix(".tmp")
    with open(staged, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SHEET_COLUMNS)
        w.writeheader()
        w.writerows(rows)
    with open(staged, newline="") as f:
        require([r["chain"] for r in csv.DictReader(f)] == chains, "the chain text would change; the sheet is untouched")
    os.replace(staged, REVIEW_SHEET)
    print(f"prefill: true and sufficient filled in {filled} of {len(rows)} rows; "
          f"{unmatched} did not match the chain template and are left for the author")


if __name__ == "__main__":
    main()
