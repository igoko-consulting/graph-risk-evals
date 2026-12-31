# Team charter

Who builds this lab, who decides what, and what the author has signed off. The form follows the team charter in the Product Leadership course (`igoko-consulting/product-leadership`, 03-team-charter). Here the team is one author and the Claude Code sessions that build under the author's rules. Written on 2026-11-22 from the record.

**Why it sits in `docs/`.** It governs every phase rather than one module, and it sits beside the build prompts it refers to. `00-build/` holds the pipeline and its running notes, so a charter there would read as part of the code.

## 1. What we own

- **We own:** the experiment as the PRD specifies it, its code, its results and the write-up, on one public dataset (`prds/prd-v2.md`).
- **Out of scope:** a detection product, any claim about payments data, and anything in the PRD's non-goals. Phase 5a, monitoring, is built; the rest of Phase 5 is deferred, not owned yet.
- **Joint calls:** none. There is one decision-maker. Reviewers raise findings; the author decides what is acted on.

## 2. Roles

| Role | Who | Decides | Does not decide |
|---|---|---|---|
| Author | The repository owner | Scope; sign-off at each phase gate; interpretation; removing `[in review]`; the production-experience content (governance note, decision log); the evidence-chain scores | |
| Build sessions | Claude Code sessions working under [`CLAUDE.md`](../CLAUDE.md). Session 0 set up the repository from [`claude-code-prompt-session0.md`](claude-code-prompt-session0.md); session 1 built the thin slice from [`claude-code-prompt.md`](claude-code-prompt.md). No prompt is committed for later phases | How to implement the PRD within the red lines | Anything that would change a result, a red line or the pre-registration: they stop and ask |
| Reviewers | Two models reviewing PRD v1 ([`prd-review.md`](prd-review.md)); an independent read-only audit; a cold-reader review; personal reviewers, family and colleagues (owner input, 2026-11-22) | Nothing: they raise findings | Whether a finding is acted on |
| Second scorers | GPT-6 and Claude Sonnet 5.5, scoring the evidence-chain sample from a blind sheet; a peer, scoring the same sheet by hand without seeing any other answers | Nothing: their scores are reported beside the author's | |

## 3. How we decide

- **The written record wins over memory.** PRD v2 over v1; the red lines in `CLAUDE.md` over any instruction; `results/` over prose.
- **A red line stops the work.** The session reports what it found, what it blocks and the options (`CLAUDE.md`, When to stop and ask).
- **The author's decision is recorded** as a dated entry in `change_log.md`, or in `docs/prd-review.md` for review findings.

## 4. Sign-offs on record

Decisions the record attributes to the author. Each was made before the result it could affect, unless the entry says otherwise.

| Date | Decision | Record |
|---|---|---|
| 2026-11-19 | Arm A uses the local features left once the time step is excluded; confirmed before the data was loaded | `change_log.md`, session 1 |
| 2026-11-19 | scikit-learn's histogram gradient boosting chosen, before any arm was built | `change_log.md`, session 1 |
| 2026-11-19 | The tuning protocol applies to every arm, A, B and D | `change_log.md`, session 1, errata |
| 2026-11-19 | The integer rule for k, chosen after the mean was known and before any arm was built | `change_log.md`, session 1 |
| 2026-11-19 | The tuning contract, metrics and kill-criterion metric, agreed before any model was trained | `change_log.md`, protocol entry |
| 2026-11-20 | No bootstrap bands on the queue-size chart; both periods shown | `change_log.md`, queue-size chart and the write-up |
| 2026-11-20 | README restructured for a cold reader (PRD v2.5, requirement 21) | `change_log.md`, queue-size chart and the write-up |
| 2026-11-20 | Gate 2 tightened to the PRD's rule | `change_log.md`, Gate 2 entry |
| 2026-11-22 | Objective, project kill criterion, readers in order and reviewers, for the course-structure pages | `change_log.md`, course-structure entry |
| 2026-12-08 | Definitions for the three evidence-chain questions, written before any chain was scored | `change_log.md`, evidence-chain definitions |
| 2026-12-08 | The author's evidence-chain scores. Actionable was drafted with Claude Opus 5.5 and finalised after both models' replies had been seen, so not before the second scores | `change_log.md`, two blind second scorers, and its correction |
| 2026-12-09 | The ship rule restated, so that a timing change cannot fail it | `change_log.md`, the ship rule restated |
| 2026-12-09 | PRD v2.5 kept in place, as a recorded exception | `change_log.md`, PRD v2.5 kept in place |
| 2026-12-09 | Chance-corrected agreement added to the evidence-chain review, after the scores had been read | `change_log.md`, chance-corrected agreement |
| 2026-12-09 | Gate 2's untested decision rule named as the next critical gap; the hole its tests found fixed, and the pipeline rerun rather than the hole recorded as latent | `change_log.md`, Gate 2's decision rule tested |
| 2026-12-09 | The production estimates the coding assistant had suggested replaced with the author's own | `change_log.md`, production estimates replaced |
| 2026-12-09 | Pages accepted and their `[in review]` markers removed: the README's findings, every evals page, the business case, the OKRs, the go-to-market pages, and the engine comparison, entity resolution note and this charter, the governance note, the decision log and the margin notes | `change_log.md`, 2026-12-09 entries |
| 2026-12-10 | The Phase 4 gate, after the clean-clone rerun from the Gate 2 fix reproduced the results ([ship-hold-memo](../05-evals-and-guardrails/ship-hold-memo.md)) | `change_log.md`, Phase 4 signed off |
| 2026-12-10 | The PRD's tone, flagged in review ("theatre", and self-praise of the governance note), accepted as written rather than revised in a new PRD version | `change_log.md`, the PRD's tone accepted |
| 2026-12-28 | The Phase 5a drift section accepted, with two caveats added beside its verdict | `change_log.md`, the drift section accepted |
| 2026-12-28 | The results explorer accepted | `change_log.md`, the results explorer accepted |
| 2026-12-29 | The production reference design accepted | `change_log.md`, the production reference design accepted |
| 2026-12-31 | The corrections made after an independent model review accepted, the revised reference design included | `change_log.md`, corrections after an independent review |

**Not yet signed off:** nothing is outstanding.

## 5. Stakeholders and updates

There are no stakeholders in the commercial sense: no sponsor, no budget holder, no team. Reviews were personal, by family and colleagues, named here by role (owner input, 2026-11-22). No stakeholder updates were written, so the course's stakeholder message has no counterpart here, and none is invented.
