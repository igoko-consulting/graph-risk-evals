# Change log

Dated decisions. Results live in `results/`; this file records the settings fixed before them and points to results rather than repeating them.

## 2026-11-19, session 1

**Graph store: LadybugDB 0.18.3, not Kùzu.** Kùzu was archived in October 2025 and its final release, 0.11.3, has no macOS arm64 build for Python 3.14. LadybugDB is the maintained fork, MIT licensed, with the same Cypher dialect, so queries in `graph/queries/` stay portable. 0.19.0 onwards ship macOS builds that link Homebrew's OpenSSL, which fails on a Mac without Homebrew, so 0.18.3 is pinned as the newest self-contained release. Revisit when a later release drops that dependency.

**Python 3.13.18, managed by uv.** Pinned in `.python-version`. 3.13 has wheels for every library in the planned stack. All dependency versions were released on or before 2026-11-05, at least two weeks before pinning, enforced with `uv pip compile --exclude-newer` (`make lock`).

**Data fetched from the PyTorch Geometric mirror for now.** No Kaggle token was available. SHA-256 checksums of the three CSV files are pinned in `loaders/elliptic.py`. The loader prefers Kaggle when a token exists and holds both routes to the same checksums, so the first Kaggle fetch verifies the mirror against the publisher's copy. Until then that verification is outstanding.

**Licence handling.** The dataset is CC BY-NC-ND 4.0. Data is never committed, and `results/` holds aggregate figures only, never per-node features, scores or labels. Recorded in `04-the-data/NOTES.md`.

**Arm A uses 93 features.** The PRD says Arm A uses "the 94 local features only, with the time-step column excluded". The dataset paper counts the time step among the 94 local features, and the PRD's own Phase 5 section says "93 local". Arm A therefore uses the 93 local features that remain once the time step is excluded. This clarifies the wording; it does not change any hypothesis or the intent of red line 3. Confirmed by the author before the data was loaded.

**Cross-step edges: none.** Answered on day one from the data, see `results/day-one-checks.json`. Time steps are disjoint graphs, so the leakage analysis in the PRD stands as written.

**Leakage gate status.** The future-edge and label-shuffle tests do not exist yet because no model features exist yet. `00-build/results_io.py` refuses to write any result flagged as using model features until they do. Session 1 results use labels and graph structure only.

**Library finding for Phase 2.** LightGBM 4.7.0 and XGBoost 3.4.1 install on macOS but fail to load without Homebrew's `libomp`. scikit-learn 1.9.1's histogram gradient boosting, torch 2.15.0 and torch-geometric 2.8.1 all load and run on Python 3.13 CPU with no system dependencies. **Gradient-boosted trees: scikit-learn's `HistGradientBoostingClassifier`.** Chosen by the author on 2026-11-19, before any arm was built, because a clean clone must run on a stock Mac with no system libraries installed by hand. LightGBM is the more common choice in practice; using it would mean asking every reviewer to install Homebrew first. Pinned when Phase 2 first imports it.

### Errata to the pre-registration

The pre-registration is hashed and tagged, so it cannot be corrected in place. These are recorded here before any arm has run.

1. **Specification version.** It cites `prds/prd-v2.md` v2.3. The PRD was at v2.4 when the tag was made. v2.4 added requirement traceability to the architecture table and pointed the junction diagram at the pre-registration for thresholds. No hypothesis, definition, period or kill criterion differs between the two.
2. **Tuning parity names two arms.** The protocol commitments say "Arms A and D receive the same tuning search method...". The PRD tuning contract says the protocol is identical across arms. It applies to every arm, A, B and D, as confirmed by the author on 2026-11-19.

### Integer rule for k

**k is the mean rounded to the nearest whole number, halves rounded up.** The pre-registration defines k as a mean, which is not a whole number, and a top-k queue needs one. The rule was chosen by the author after the mean was known (`results/k.json`), with no arm built, no model score produced and no test-step result seen. Rounding to nearest is the plainest reading of sizing a queue from historical case volume. `00-build/compute_k.py` applies it and writes both the mean and the integer.

## 2026-11-19, protocol fixed before any arm runs

Agreed by the author before any model was trained. The pre-registration leaves these open or unspecified; they are fixed here so none can be chosen after seeing a result.

### Tuning contract, identical for every arm

- **Search:** random search, 40 trials per seed, over one search space shared by every gradient-boosted arm. A seed fixes the sequence of candidate configurations, so Arms A and B evaluate the same 40 candidates for a given seed.
- **Space** (`HistGradientBoostingClassifier`): learning rate log-uniform 0.01 to 0.3; iterations 50 to 500; leaf nodes 15 to 127; minimum leaf size 10 to 200; L2 log-uniform 0.0001 to 10; feature subsampling 0.5 to 1.0; class weighting none or balanced. No internal early stopping.
- **Objective:** average precision on labelled nodes in validation steps 30 to 34, pooled.
- **Training window:** labelled nodes in steps 1 to 29. Final models are not refitted on validation steps.
- **Seeds:** 5 per arm. Each seed reruns the whole search, so seed spread includes tuning variance.
- **Recorded per arm:** trial count and fit time.

### Metrics

- **Precision at k:** for each test step, the 102 highest-scoring labelled nodes. Pooled over a period as true positives divided by 102 times the number of steps.
- **PR-AUC:** average precision. For H1, pooled over labelled nodes in the pre-shift period. For H3, the mean of per-step values, as pre-registered.
- **Scores:** each node's score is the mean of its 5 seed scores. Per-seed metrics are also reported.
- **Bootstrap:** 1,000 resamples of labelled nodes, drawn with replacement within each time step, paired across arms. 95% intervals are the 2.5th and 97.5th percentiles.

### Kill criterion metric

Arm D is built only if the 95% interval on Arm B minus Arm A, for precision at k pooled over pre-shift steps 35 to 42, lies wholly above zero. Post-shift results are reported but do not decide. If the criterion fires, Phase 3 continues without Arm D: label-budget curve for A and B, cost per true positive and limitations.

### Arm B structural features, and what "available at that time" means

- **Time scope.** Every graph feature for a node counts only neighbours in the node's own time step. An edge touching a later step can never change an earlier node's features. The future-edge test checks this with an injected cross-step edge.
- **In-degree and out-degree:** directed, same-step neighbours.
- **PageRank within the time step:** damping 0.85, uniform teleport over the step's nodes, dangling mass spread uniformly over the step, iterated in Cypher for exactly 100 iterations. Revised before any arm ran: the first draft stopped once no value moved by more than 1e-10, but a global stopping rule lets a change in one step alter how many iterations every other step gets, which the future-edge test would rightly flag. The final largest change is recorded in `results/leakage-tests.json`.
- **Two-hop neighbourhood size:** distinct nodes reachable within two hops ignoring direction, excluding the node itself.

### Two-stage score aggregates

- **Stage 1** is Arm A's tuned model for the same seed.
- **Training steps** are scored out of fold, over five contiguous blocks: 1 to 6, 7 to 12, 13 to 18, 19 to 24, 25 to 29. Each block is scored by a model trained on the other four, so no node is scored by a model that saw its own step. Some of those models are trained on later training steps; this touches training features only, never an evaluation step.
- **Validation and test steps** are scored by a stage-1 model trained on steps 1 to 29.
- **Aggregates:** mean and maximum of in-neighbour and out-neighbour stage-1 scores, computed in the graph store.
- **Own-label test:** flip the labels of sampled training nodes, rebuild, and assert their aggregates do not change. If this or either pre-registered leakage test fails, the feature is dropped, not adjusted.

### Leakage gate

The future-edge, label-shuffle and own-label tests run on the full data in every build, before any arm is tuned, using a fixed reference stage-one model (scikit-learn defaults, seed 0). The properties under test, neighbour scoping and the out-of-fold design, do not depend on the stage-one configuration. A test whose perturbation has no visible effect anywhere is treated as invalid and halts the build. `results_io.write_result` refuses any feature-derived result unless the gate passed at the same commit on the same data.

### Own-label test corrected before any arm ran

The first development run of the gate flipped 200 training labels drawn from all five stage-one blocks at once, and the flipped nodes' score aggregates moved. The cause was the test, not a leak. A node flipped in block 1 changes the stage-one models that score blocks 2 to 5, so a node in block 3 saw its neighbours' scores move because of other nodes' labels. The out-of-fold design intends exactly that: each block is scored using every other block's labels. It is not a node's own label reaching its own features, which is what the agreed test is meant to check. The test now flips 40 nodes within one block at a time, all five blocks in turn, so the model scoring the flipped nodes' block is untouched by the flip. No arm had been tuned or evaluated, and no performance figure existed, when this was found and changed. The development run's output was discarded; the gate result in `results/` comes from the corrected test.

### Smoke run before the official run

To exercise every code path before the long run, the full pipeline was run once with 2 trials and 2 seeds instead of 40 and 5. It printed a test-period comparison, which is unavoidable when testing the evaluation code end to end. Its output was discarded, and nothing in the protocol, features or evaluation was changed after it. The only change made afterwards was the thread count below, which affects runtime and not results.

### Thread count

`make` sets `OMP_NUM_THREADS` to the machine's performance cores. With all 12 cores, scikit-learn's fits ran several times slower on this Mac because threads placed on efficiency cores held up every iteration. Predictions from the same configuration are identical at 6 and 12 threads. The setting is recorded in each arm's tuning result.

### Reporting addition

Precision at k is reported with its ceiling for each period: the best any ranking could achieve when a step has fewer illicit labels than alerts. Added before any arm ran, after the synthetic-score check showed that several test steps, most of them post-shift, have fewer than 102 illicit labels.

### Phase 3, fixed now

- **Cost per true positive (modelled):** analyst cost €25 per alert, range €12.50 to €37.50 (±50%). This is an author assumption, about 20 minutes of first-line review at about €75 an hour fully loaded, not a sourced figure. Compute at €0.05 per vCPU-hour.
- **Arm D input:** the 93 local features only, so any relational signal D finds is learned rather than inherited from the provided aggregates.
- **Runtime:** the full tuning protocol takes priority over the 30-minute target. Measured runtime is recorded as a finding.
- **Write-up:** interpretation is drafted by Claude and marked as a draft for the author to edit. Every number in it is generated from `results/`.

## 2026-11-19, Phase 2 result

**Gate passed.** The official run was a clean clone at the commit recorded in every result file. Every leakage test passed and no feature was dropped (`results/leakage-tests.json`). Both arms were tuned under the full contract (`results/arm-a-tuning.json`, `results/arm-b-tuning.json`).

**Kill criterion did not fire.** Arm B's precision at k, pooled over the pre-shift steps, is higher than Arm A's, and the 95% interval on the difference lies wholly above zero (`results/evaluation-arms-a-b.json`, `kill_criterion`). As pre-registered, Arm D is built in Phase 3.

**Draft interpretation, for the author to edit.** The generated paragraph under Results in the README states the finding with its figures. The gain from graph features is small but clear before the shift, and larger in absolute terms after it, where both arms are far below the ceiling the labels allow. H1 and H2 need Arm D and are assessed in Phase 3.

**Presentation changes after the run, results untouched.** The Phase 2 chart gained a "best possible" line showing where steps have fewer illicit labels than alerts, and its labels were moved so they fit. One drafted README sentence claimed the post-shift intervals were wide. They are not, for precision at k, so it now says that the few post-shift labels cap precision at k. No result file was regenerated for either change.

## 2026-11-19, Phase 3 protocol, fixed before Arm D or any label budget runs

Written after the Phase 2 results for Arms A and B were known, and before any Arm D model or reduced-budget model existed. Where a rule below covers A and B, it is stated so it cannot be chosen to flatter a result already seen.

### Arm D, two-layer GraphSAGE

- **Input:** the 93 local features, standardised with the mean and standard deviation of every node in training steps 1 to 29. No labels are used for scaling.
- **Graph:** same-step edges only, used in both directions, matching Arm B's in- and out-neighbour features. Edges are filtered to the same step in code, so an injected cross-step edge cannot reach a message.
- **Architecture, fixed:** SAGEConv with mean aggregation to a hidden layer, ReLU, dropout, SAGEConv to one output. Two layers.
- **Training, inductive:** full-batch on the subgraph of training steps only. Validation and test nodes and edges are never seen in training. Loss is binary cross-entropy on labelled training nodes, optimiser Adam, no early stopping.
- **Search, same method and trial count as A and B:** random search, 40 trials per seed, 5 seeds, objective average precision on validation steps 30 to 34. Space: hidden size 32, 64 or 128; learning rate log-uniform 0.001 to 0.03; dropout 0 to 0.5; weight decay log-uniform 0.000001 to 0.001; epochs 50 to 200; class weighting none or balanced. Arm D's search space necessarily differs from the gradient-boosted space; trial count and compute are recorded so the comparison of effort is visible.
- **Leakage:** the gate also trains a reference Arm D and checks that its scores for earlier steps do not move under the injected future edges, and that no score moves when evaluation labels are shuffled.

### Label-budget curve (H4)

- **Budgets:** 5, 10, 25, 50 and 100 percent of the labelled nodes in training steps 1 to 29. The 100 percent point is the main run.
- **Sampling:** for each seed, one permutation of the training labels, stratified by class. Each budget takes the first share of it, so smaller budgets are nested inside larger ones. Every arm at a given seed and budget uses the same labels. Labels left out are treated as unknown; the nodes and edges stay in the graph.
- **Validation labels are kept in full at every budget.** In practice scarce labels would also mean a smaller validation set. This makes the curve somewhat optimistic at small budgets, and it is listed as a limitation.
- **Full protocol at each budget:** 40 trials, 5 seeds, every arm, with Arm B's stage one retrained on the reduced labels.

### Decision rules

- **H1** uses PR-AUC pooled over the pre-shift period, from seed-averaged scores: (B − A) / (max(B, D) − A). Undefined if neither B nor D beats A. Supported if the 95% bootstrap interval on the ratio lies wholly at or above 0.5. Rejected if it lies wholly below. Otherwise not separable from the threshold.
- **H2** as pre-registered: rejected only if D − B in pre-shift precision at k is at least 5 points and its 95% interval excludes zero.
- **H3:** the relative fall in mean per-step PR-AUC from the pre-shift to the post-shift period, per arm. For each pair of arms, the difference in relative fall gets a bootstrap interval. Supported if every simpler arm falls less than every more complex arm, with every pairwise interval excluding zero. Contradicted if any more complex arm falls less than a simpler one, outside the noise band. Otherwise not separable. Phase 2 already showed Arm B falling less than Arm A, recorded in `results/evaluation-arms-a-b.json`. This rule was written knowing that.
- **H4:** supported if B − A in pre-shift precision at k is larger at 5 percent than at 100 percent, with the 95% interval on that difference of differences wholly above zero. Contradicted if wholly below. Otherwise not separable. The same comparison is reported for D − A.
- **Bootstrap:** one shared set of 1,000 resamples, stratified by time step, paired across every arm and budget, drawn in the same order as Phase 2, so the A and B intervals match those already published.

### Cost per true positive, modelled

- **Analyst cost:** alerts reviewed (k per step times the steps in the period) times €25, with the range €12.50 to €37.50.
- **Compute cost:** all recorded fit time for the arm, tuning included, times the threads used, at €0.05 per vCPU-hour. Shown separately so its scale is visible.
- **Cost per true positive:** analyst plus compute cost, divided by true positives in the top k, pooled over the period. Reported for both periods.
- **Build days per arm** are an author-time cost the code cannot measure. They are recorded in `03-the-margin/NOTES.md` by the author, not generated.

### Phase 3 smoke run, before the official run

The Phase 3 stages were run once in miniature: 2 trials, 2 seeds, Arm D capped at 20 epochs, one 5 percent budget. It printed test-period comparisons including Arm D, which is unavoidable when testing the evaluation end to end. Its numbers come from models far smaller than the protocol's and were discarded. Changes made afterwards were presentation only: README wording ("gnn" casing, the compute-share sentence, and a limitations line that asserted every arm collapses after the shift, which now states the measured falls instead) and chart label layout. No protocol rule, feature, model or evaluation step changed.

## 2026-11-19, Arm D search space kept as fixed

After the Phase 3 headline was seen, Arm D's chosen learning rate or epoch count sat near the top of its range in three of five seeds (`results/arm-d-tuning.json`). The search space is kept as pre-registered in the Phase 3 protocol above. Widening it after test results are known would let the result choose the protocol. No exploratory rerun is planned. The README lists "whether a different GNN would close the gap" under what this cannot establish.

## 2026-11-20, Phase 3 result

The clean-clone build at commit `ef453b5` completed without error: the gates, every arm, the evaluation and the label-budget curve. Numbers are in `results/` and the README; none are restated here.

- **H2 stands.** The pre-registered prediction held. Arm D ranked below both A and B on pre-shift precision at k, outside the noise band in both comparisons.
- **H1 is supported only by construction.** B beat D in every resample, which makes the pre-registered ratio exactly 1. The README says so beside the outcome.
- **H3 is not separable.** D fell more than B after the shift, outside the noise band; the other two pairs are within it.
- **H4 is not separable.** The point estimate moved against the prediction, within the noise band. Reported alongside, D fell further behind A as labels shrank, outside the noise band.
- **Phase 2 results reproduced.** Every Phase 2 result regenerated identically apart from timings. PageRank's leakage-test maxima differ only at floating-point noise, far below the test tolerance.

**Provenance flag on two files.** `label-budget-curve.json` and `label-budget-tuning.json` carry `uncommitted_changes: true`. The cause is `README.md`, which the pipeline's own render step rewrote earlier in the same run, before the label budgets ran. `git status` on the clone showed no other change outside the excluded output paths, so no code differed from `ef453b5`. `README.md` is now excluded from the check, as the other pipeline outputs already were. The next clean-clone run regenerates both files with the corrected check.

**Presentation changes made after the results were seen; outcomes untouched.**
- H1 is labelled "by construction", with the reason.
- H3 shows its three pair intervals.
- The stale Phase 2 paragraph is replaced by a Phase 3 finding.
- The cost column says its bracket is the analyst-cost range, not a confidence interval.
- H4 shows the per-budget differences, the sign convention and the D minus A comparison this protocol said would be reported alongside.
- The label-budget chart notes that overlapping bands do not settle a comparison.

No result file was regenerated for any of these.

**Runtime.** The full protocol took hours on the clean clone, not the 30-minute target, as already accepted above. The run's own log is not a result file, so the figure is not quoted. A `record_runtime.py` stage now writes the measured total to `results/pipeline-runtime.json` on every `make all`.

## 2026-11-20, Phase 4 build, fixed before its official run

The Phase 3 gate passed with the clean-clone run above. Phase 4 builds the deliverables that need no production experience: evidence chains, the engine comparison appendix and a draft entity resolution note. The governance note and the decision log wait for the author.

### Evidence chains

- **Queue:** Arm B's top k labelled transactions per test step, from seed-averaged scores, as evaluated.
- **Chain:** the queued transaction's in-degree, out-degree and two-hop size, then its same-step link to the neighbour with the highest Arm A stage-one score, then that neighbour's strongest link onwards. Ties go to the lower node id. Only structure and stage-one scores are used, both known at scoring time; no label is.
- **Built in the graph store** with `graph/queries/evidence-neighbours.cypher` and the structural features Arm B already uses.
- **Truth check in code:** every degree, two-hop size and link is recomputed in SQL from the columnar store, and the stage halts on any disagreement. Sufficiency and actionability need a human; a seeded sample of 30 is written for the author to score.
- **Published as aggregates only.** The dataset's licence (CC BY-NC-ND 4.0) and `04-the-data/NOTES.md` rule out per-transaction outputs in `results/`. Full chains stay in `data/store/runs/`, which is git-ignored.
- **Arm D:** recorded as unable to produce a chain, with the size of its two-hop receptive field. No post-hoc explainer is used.
- **Stage-one scores** are now saved per seed by `run_arms.py`. For test steps they equal Arm A's scores, because stage one's last model is Arm A's tuned configuration trained on every training step; saving them makes that explicit rather than assumed.

### Engine comparison

- **Workloads:** Arm B's four, as queries. Degree and two-hop size run one query per step, neighbour-score aggregation and PageRank (100 fixed iterations) run over the whole graph.
- **Same work:** Cypher from `graph/queries/`, SQL in `graph/sql/`, outputs checked equal to within 1e-9 before any timing is kept. Neighbour scores are seeded random numbers, so no model output is involved.
- **Same conditions:** both stores file-based, built from one Parquet export, same process, same thread count, rows fetched as Python tuples in both. A first run, then 3 repeats with engine order alternated; medians reported.

### Smoke runs before the official run

Both stages were run once on local data from an earlier build. The evidence-chain smoke run printed test-period aggregates. One drafted README sentence depends on one of them: it says the chain is context rather than the reason only when more than half of Arm B's queue is also queued by Arm A. The smoke numbers were discarded. No definition above changed after either smoke run.

## 2026-11-20, Phase 4 result

A clean clone at `edc58a2` ran `make all` to completion. Every result file records that commit with no uncommitted changes, and the evidence-chain result also passed the leakage-gate check. The figures live in `results/` and the README; none is restated here.

- **Evidence chains:** every fact in every chain matched the SQL recomputation. Most of Arm B's queue is also Arm A's queue, so the README says chains are context rather than the reason, as the rule fixed before the official run required.
- **Engine comparison:** all four workloads returned matching outputs in both engines before any timing was kept.
- **Earlier results reproduced.** Every Phase 2 and Phase 3 result regenerated identically apart from timings. Modelled cost per true positive moved only in its fourth decimal place or beyond, because it includes measured tuning time; the rounded figures are unchanged.
- **Runtime** is now a result: `results/pipeline-runtime.json`.
- **First attempt lost to the network.** The dataset mirror reset the connection during the download. The run was restarted from a fresh clone at the same commit, with no code change.

**Presentation change after the results were seen; outcomes untouched.** The engine table now names its workloads "Two-hop size" and "PageRank" rather than generating "Two hop" and "Pagerank" from code names, and prints an output difference of zero as 0. `README.md` and `docs/engine-comparison.md` were re-rendered from the copied results; no result file was regenerated.

## 2026-11-20, queue-size chart and the write-up

**Queue-size chart, deliverable 16.** Precision and recall at every queue size from 10 to 500 per step, for each arm, before and after the shift. It is drawn from the queue curve already in `results/evaluation-phase-3.json`, so no result was regenerated. The curve had been published, and seen, before the chart was designed.

- **No intervals.** The published curve has point estimates only, so the chart and its table say they do not compare arms; comparisons stay at k, on paired resamples. Bootstrap bands at every queue size were considered and not added, because they need a new evaluation stage and a full clean-clone rerun of several hours. Decided by the author.
- **Both periods shown.** Showing only the pre-shift period would have left out the collapse after the shift. Decided by the author.
- **Table sizes.** The round sizes in the README table, 50, 200 and 500 per step, were picked after the curve had been seen. They are for reading and decide nothing.

**Runtime line.** The README now reports the measured runtime from `results/pipeline-runtime.json`. It is rendered again after `record_runtime.py`, so the line reports the run that produced it rather than the one before.

**Write-up, PRD v2.5, requirement 21.** At the author's request the README is restructured for a reader arriving cold: what kind of project this is, the decision matrix, then the key decisions with their reasoning, cost and alternatives, then results and limitations. It states that this is a learning project run as a two-day discovery sprint, as the author described it, and adds the critical user journeys appendix that the PRD places in the README. Two limitations are added: what a longer project would test, and that the evidence-chain review is not yet scored. Only hand-written text changed; no generated number did.

## 2026-11-20, audit fixes: the leakage gate's remedy and figures typed by hand

An independent read-only audit of the red lines, made after every result was published, found two gaps. Both are fixed in code and text. No result file was regenerated and no outcome changes.

**Gate 2 dropped more than the pre-registration allows.** Any Arm B feature that moved under a leakage test was dropped, and the gate still passed. The pre-registration allows dropping only for the two-stage score aggregates, and red line 2 says no result is written while a leakage test fails. `leakage_gate.py` now drops only a score aggregate that moves. Any structural feature that moves, or any movement in Arm D's reference scores, fails the gate and halts the build. The README had said no result is written if any test fails, which overstated the old code; it now states the rule. The published gate, run under the old rule at `edc58a2`, moved no feature and dropped nothing, so it passes the new rule too.

**Figures typed by hand.** The README quoted the analyst-cost assumption, feature counts, trials, seeds, resamples, queue sizes and the runtime target in hand-written prose, and `03-the-margin/NOTES.md` repeated the cost assumptions. They now sit in value spans that `render_readme.py` fills from `results/`, so they cannot drift from the run. The renderer refuses to say the arms were tuned equally if their trial or seed counts differ. The leakage line under the README's limitations is now generated from `results/leakage-tests.json`. Figures with no source in `results/` were removed rather than typed: the unsourced payments-margin figure, the Phase 5 dataset size, which stays in the PRD, and the user-journey RICE scores, which are the author's estimates and also stay in the PRD. The README's status line now says what is generated. `03-the-margin/NOTES.md` joins the pipeline outputs that do not count as uncommitted code, now listed once in `paths.py`.

## 2026-11-20, audit follow-up: disclosures, citation and caveats

The audit's lower-severity findings. Wording, generated text and checks only; no result file was regenerated and no outcome changes.

**The evidence-chain sentence was written knowing the real share.** The Phase 4 entry on smoke runs says their numbers were discarded. They were, but the evidence-chain smoke run used scores from an earlier full build, which regenerate identically, so the share it printed was the share later published. The "more than half" condition on that README sentence was written knowing it would hold. The sentence describes the published share and decides nothing, but the earlier entry understated what was known when it was written.

**Prior work cited.** The README and the generated Phase 3 finding now cite the published comparison (Weber et al., 2019). The finding had said the comparison was cited in the pre-registration; the pre-registration describes it without a citation, and it cannot be edited without breaking its hash.

**k described correctly.** The README said k was the mean per training step, and the queue-size notes said k was fixed from training steps. It is computed over the training and validation steps, as `results/k.json` and the pre-registration say.

**Caveats beside the claims.** The README now states, next to each claim: the bootstrap holds each arm's scores fixed and treats transactions within a step as independent, so it leaves out seed-to-seed variation and may be too narrow; each arm's scores are the mean of its seeds' models, which a deployment would not run; cost per true positive counts labelled transactions only; the leakage tests use one reference model on every training label; and the Phase 2 kill criterion is reported, not enforced by the pipeline. The notes under the results gain the seed-by-seed range of B minus A. That range was added after every result was published and decides nothing.

**Settings typed into generated text.** Arm A's feature count, the resamples, the shift step, the H2 bar, the label budgets shown, the queue grid and the steps with known labels are now read from `results/` rather than typed in `render_readme.py`. The H1 evidence no longer types its threshold; it says a majority is needed, as the hypothesis states. The Phase 3 ranking sentence now says it ranks point estimates. No generated number changed.

**Checks that survive `python -O`.** Bare `assert` statements in `00-build/` are now `require()` calls, which Python does not strip, and the two module-level checks in `loaders/elliptic.py` now raise the loader's `ContractError`.

**PRD v2.5 was written in place.** It went into `prds/prd-v2.md` (f55b090) rather than a new file. Versions v2 to v2.4 were drafted before the repository existed and first committed together; v2.5 is the first change to the file after it was committed, and git keeps v2.4 at `0511c14`. Moving v2.5 to its own file would change which file `CLAUDE.md` names as the working specification, so it is left for the author to decide.

## 2026-11-20, Gate 2 tightened to the PRD's rule

The audit fix above let a score aggregate that moved under any of the three leakage tests be dropped. The PRD's Gate 2 row says a failure of either the future-edge or the label-shuffle test fails the build, and red line 2 says no result is written while either fails. The pre-registration's remedy, dropping rather than adjusting, covers the two-stage aggregation leak, which is what the own-label flip tests. At the author's request, `leakage_gate.py` now fails the gate if any feature moves under the future-edge or label-shuffle test, and drops a score aggregate only if it moves under the own-label flip alone. The published gate moved no feature under any test, so it passes this rule as well; no result was regenerated and no outcome changes.

## 2026-11-20, review of the audit follow-up

A line-by-line review of the follow-up above found four small faults. All are fixed; no result was regenerated and no published figure changes.

- **H1's rule restated.** The README said H1 needs "a majority". The rule is that the whole interval lies at or above half, so exactly half counts and a majority on the point estimate alone does not. The text now says so.
- **H1 and H2 bars built from their constants.** `evaluate_phase3.py` typed "0.5" and "5 points" into its outcome and definition text, apart from the constants its decisions use. The text is now built from those constants. It comes out word for word as published, so the results still match the code.
- **Queue table divider.** The divider row counted every table size, so the table would have broken if k ever equalled one of them. It now counts the columns shown. With k at 102 the table is unchanged.
- **Dropped-feature sentence.** It would have said a feature's "own training labels" were flipped. The labels belong to the transactions, and it now says so. It shows only if a feature is dropped, which has not happened.
- **Leakage-test limits restated.** The README said the tests use a reference model "trained on every training label". Training steps are scored out of fold, so the README now says the tests run one reference configuration at the full training-label budget. The same line had the own-label wording above, and now matches it.

## 2026-11-20, write-up revised after a cold-reader review

An independent read-only review, made as a hiring manager and then a technical reviewer would read the repository, found the method clear but the answer late: it first appeared in the decision matrix, well down the page. These are presentation changes, made after every result was published. No result file was regenerated, no decision rule changed and no outcome changes.

**The answer leads.** A generated block under the title states the pre-shift lift from graph features with its interval, the illicit transactions found against alerts, where the GNN ranked, the post-shift fall, and the decision row that applies, all from `results/`. It reads the same rules as the decision matrix: they moved into one function, `matrix_applies`, unchanged. The status block follows it and says the investment decision partly depends on build days, which the author has still to record.

**Figures shown where a reader needs them.** Each was already in `results/`, and none decides anything: true positives against alerts in the answer and the matrix; post-shift cost per true positive as a reported column beside the pre-registered pre-shift one; each arm's unlabelled share of its queue, moved from the Phase 3 finding into the notes under the results table; the engine comparison's range of speed ratios, in its appendix and beside the graph-store decision; and k's value where k is first defined.

**Tables and wording.** Separable differences are in bold, with the rule stated once, instead of the same verdict in every cell. H1 reads as supported but trivially. H4's alongside comparison no longer borrows "contradicted". The decision matrix's last row says which pairs are outside the noise band. The evidence-chain row names Arm A's queue, and the Arm D sentence says which queue its median comes from.

**Hand-written text.** The commercial case says losses prevented are not modelled, because the dataset carries no transaction values. The ladder explains why there is no Arm C and why rung 4 is skipped. The 93 local features are reconciled with the 94 in the pre-registration, the PRD and the diagrams. "The same random search" now says D's search space differs. Keeping Arm D's search space after its result is listed as a decision. The scikit-learn reason adds the system library that LightGBM and XGBoost need. The leakage and interval caveats are shortened to one clause each, with the detail in the results notes. The three payments features are named, the mule-network sentence no longer reads as a payments claim, and the journeys' priorities are spelt out. `docs/entity-resolution.md` no longer says k came from a cost per error.

**Left for the author.** The review also flagged tone in the PRD ("theatre", and self-praise of the governance note), which is versioned and not edited here, and the draft marker under the decision matrix, which is the author's to remove.

## 2026-11-21, a committed home for the evidence-chain scores

The review sample's sheet lives in `data/store/runs/`, which is git-ignored and rewritten by every run, so scores entered there would be lost and the README could not report them. The sheet stays there, because its chains name transactions and the dataset's licence rules out publishing per-transaction outputs. The author's answers are now saved to `05-evals-and-guardrails/evidence-chain-scores.csv` against a SHA-256 of each chain, without the chain itself, and notes that look like transaction IDs are refused.

`make review` saves the scores and counts them into `results/evidence-chain-review.json`, from which the README's sentence is generated; it also runs as a stage after the evidence chains. A rerun refills the sheet from the saved scores. If a chain changes, the scores given to it are not carried over: the run halts and says so. The counts write no model feature values, so they pass Gate 1 only. No result or outcome changes; the sample is not yet scored.

## 2026-11-22, draft markers renamed

Text waiting for the author's edit is now marked `[in review]` instead of "draft for the author to edit", so every item left to review is found with one search. The deliverables table says "In review" for the same items. Wording only: no result, number or definition changed, and the entry above that mentions the old marker is left as written.

## 2026-11-22, course-structure additions

The author's other projects share a structure drawn from the Product School courses they took. Three of those courses (AI Evals, Product Leadership and Go-to-market) were added to that structure after this lab was specified, so their artefacts are added here, each in the folder that already owns its topic, with nothing renumbered and one new folder. Each follows the matching course artefact's structure and is written from this repository's record, citing where each claim comes from. Prose only: no code, result, test or published figure changes, and every new file is marked `[in review]`.

- `05-evals-and-guardrails/`: a failure taxonomy, ranked; the gate policy as built; a coverage matrix, whose critical gap is that red line 4 has no failing test; a judge-calibration protocol for the blind second scorer, awaiting scores; and the Phase 4 ship-or-hold memo, which recommends holding the gate until the author's review is done.
- `02-the-decision/`: a business case with the project and pre-registered kill criteria, and OKRs with an outcome roadmap, written after the build and labelled as such.
- `docs/team-charter.md`: roles, decision rights, the build sessions, and the author's sign-offs on record. It records that no stakeholder updates exist.
- `08-go-to-market/`: an applied exercise on readers, positioning and messaging, with channels, sequence and metrics marked proposed. It positions the findings, not the author, following the PRD review's point that naming a hiring audience reads as marketing. Pricing is not applicable.
- `README.md`: the repo tree and new rows in the deliverables table, hand-written, with no figures.

The author gave the objective (learning), the project kill criterion (scope, a working version demonstrating learning, within the time frame), the readers in order and the reviewers, by role, on 2026-11-22.

## 2026-12-08, evidence-chain definitions fixed before scoring

The rubric's three questions came from the PRD without definitions. The author wrote one per criterion before either scorer had scored a chain. They are in `00-build/evidence_review.py` and recorded in `results/evidence-chain-review.json`, so both scorers apply the same words.

A check of the first draft against the chain template (`00-build/evidence_chains.py`) found the template decides two of the three answers, so scoring them would show only that a scorer can read it:

- **True is a rule-based check.** The template never mentions labels, and every fact is generated by code and checked against SQL. Every chain is expected to score y; it stays as a sanity check.
- **Sufficient is a rule-based check.** The answer follows from whether the chain says "in the top k of its step" or "ranked r". The line is the top k because k is pre-registered; a score cut-off would have been chosen after reading test-step chains, which red line 4 rules out. A "n" means the chain does not reach the queue line, not that the neighbour is low risk, because the top k is queue capacity, not a risk threshold.
- **Actionable is the one human judgement.** It asks whether an investigator would pull the named counterparty first, with doubtful cases scored n, because a doubtful lead costs investigator time. It has no numeric cut-off, which would turn it back into a lookup. Its agreement is the headline figure; it is expected to agree less often than the two checks.

The README's sentence on the review now says which criteria are checked by rule and which needs a human. No number changed; the sample is not yet scored.

## 2026-12-08, red line 4 now has a failing test

The coverage matrix (`05-evals-and-guardrails/coverage-matrix.md`) named this the critical gap: red line 4, no selection on test steps, held by design but had no test, so a later change that read a test step during tuning would have passed every check.

- **One place for the masks.** Every hyperparameter search (Arms A, B and D, and the label-budget runs) now takes its training and validation masks from `selection_masks` in `00-build/features.py`, which halts if either reaches a test step. `compute_k.py` halts the same way if k's steps would.
- **The test.** `tests/test_no_selection_on_test_steps.py` makes each selection twice, the second time with every test-step label flipped, and fails if anything changes: k's per-step counts, the tree arms' trial scores and chosen configuration, and Arm D's validation scores. A further test fails if a script that searches builds its own masks.
- **Checked by breaking it.** Five deliberate breaks were each caught: k counting test steps, a validation mask reaching a test step, the tree search scoring on test labels, Arm D weighting classes from all labels, and a search script building its own masks.
- **What it does not cover.** The tests use small synthetic data, not the store. The source check covers scripts that import the shared search; a selection written outside it would need a test of its own.
- **No result should change.** The masks select the same nodes as before; the next clean-clone run checks this.

## 2026-12-08, the two checks filled by rule

True and Sufficient filled by rule from the chain text, before the author scored Actionable. `00-build/prefill_checks.py` applies the definitions fixed earlier the same day:

- **Sufficient:** y if the chain says "in the top", else n with the note "S: no hop in top k".
- **True:** y unless one of these fails, else n with the note "T: contradiction": the first link's direction has a matching link count ("pays" needs an outgoing link, "receives from" an incoming one); the two-hop count is at least the larger of the two link counts; a better-ranked neighbour never shows a lower score; and the chain makes no claim that a counterparty is known bad or illicit.

The script fills only empty cells, never changes the chain text, and leaves a chain that does not match the template for the author; all 30 matched. The author's answers on these two columns are therefore the rule's, so agreement on them shows only that the second scorer reads the template the same way. Actionable remains the one judgement.

## 2026-12-08, the Kaggle route confirmed

A fresh clone with no data ran the fetch step of `make data` (`00-build/fetch_data.py`) with `GRE_DATA_SOURCE=kaggle`. All three files matched the SHA-256 checksums pinned from the mirror, and the load contract passed. The mirror therefore serves the same bytes as the publisher's Kaggle copy, which closes the open item in `04-the-data/NOTES.md`. No result changes: every result was computed on these bytes. Where a Kaggle key is present, a fresh `make data` now fetches from Kaggle.

## 2026-12-08, two blind second scorers

The single model planned as the second scorer is replaced by two, GPT-6 and Claude Sonnet 5.5, so agreement can be read between models as well as against the author.

- **How they scored.** The second scorers ran in fresh chats with memory off: GPT-6 in a temporary chat, Claude Sonnet 5.5 in an incognito chat. Each was sent the same prompt, word for word: the three definitions, the note codes, an instruction to use only the attached blind sheet, which holds only the chain text, and a background paragraph on k that the author's sheet did not have in that form (that "in the top k" means queue-grade, and that the top k is queue capacity, not a risk threshold). Recorded as the same rubric and definitions, plus a background paragraph on k; the full prompt and both replies are in `PROMPTS.md`. Each replied with one row per chain, numbered in the blind sheet's order.
- **How the replies are kept.** `make review` reads each reply from `data/store/runs/`, checks it (rows numbered 1 to 30, y or n answers, all three or none, no transaction IDs in notes), and saves it against each chain's fingerprint in `05-evals-and-guardrails/evidence-chain-scores-gpt-6.csv` and `evidence-chain-scores-claude-sonnet-5-5.csv`. The single-model file is removed.
- **What is reported.** Agreement per criterion for the author against each model and for the two models against each other, with actionable as the headline. It is raw agreement, not corrected for chance.
- **The author's answers.** The author's Actionable answers were drafted with Claude Opus 5.5, in a separate chat using the same three definitions, and reviewed by the author; True and Sufficient were filled by rule (entry above). The author's Actionable answers were fixed before the author saw either model's reply, so neither reply could anchor them. (Not so: see the correction below.) The author's draft and Claude Sonnet 5.5 share a model family, so agreement between them may reflect that as much as shared judgement.

## 2026-12-08, correction: the author's answers came after the models' replies

The entry above says the author's Actionable answers were fixed before the author saw either model's reply. That is wrong. The author had both replies before the answers were final: Claude Opus 5.5's draft was finalised in its chat after the replies had been seen, and the file record shows the answers written to the author's sheet seven minutes after both replies were saved. The author changed some of the drafted answers in that chat. How many was not recorded, and the draft was not kept, so the number cannot be counted.

- **Which figures this weakens.** Agreement between the author and either model is not independent, because the replies could have anchored the author's answers. Each pair in `results/evidence-chain-review.json` now records whether it is independent, meaning neither scorer saw the other's answers before fixing their own; the README says which are not. GPT-6 and Claude Sonnet 5.5 were blind to each other and to the author, so their pair stands.
- **What is relabelled.** Actionable's kind is now "judgement", not "human judgement", and the README no longer says it needs a human: the author's answers on it were drafted by a model. The author's protocol, the protocol page and `PROMPTS.md` now say how and when the answers were made.
- **What does not change.** No score or count. Actionable stays the headline criterion, as fixed above; the headline is not moved to the models' pair, which would be choosing a figure after seeing it. The arms' comparison does not use these scores.
- **A peer as an independent scorer.** A person who has seen no scorer's answers fills in the blind sheet by hand, from the same definitions and background paragraph; the instructions, written for a person, are in `PROMPTS.md`. `make review` reads the filled sheet from `data/store/runs/evidence-chain-review-peer.csv`, refuses it if any chain text has changed, and saves it against each chain's fingerprint in `05-evals-and-guardrails/evidence-chain-scores-peer.csv`. Its pairs with the author and with each model are independent. If no peer's sheet comes back, the review is reported without one.

## 2026-12-08, the peer's scores

A peer, a person who had seen no scorer's answers, scored all 30 chains from the message in `PROMPTS.md`, so the review now has one independent human scorer.

- **How the answers arrived.** As pasted columns in the blind sheet's row order, not as the filled file, so the run's chain-text check could not catch a misplaced row. The sufficient column did instead: it is y exactly when a chain says "in the top", and in the first version, from row 17, each answer matched the chain below. One row had been lost in rows 13 to 17. The peer found the skipped chain, scored it and re-sent the answers; the corrected version matches the chain text on sufficient in all 30 rows. Both versions are described and the corrected one is reproduced in `PROMPTS.md`.
- **How they are kept.** Copied into a fresh copy of the blind sheet as `data/store/runs/evidence-chain-review-peer.csv`, and saved by `make review` against each chain's fingerprint in `05-evals-and-guardrails/evidence-chain-scores-peer.csv`.
- **What is reported.** Agreement for the peer against the author and against each model, all independent pairs. The figures are in `results/evidence-chain-review.json` and the README, not here.

## 2026-12-09, clean-clone rerun at the current code

A clean clone at `b59fcc4`, the last commit to change pipeline code, ran `make all` to completion, fetching the data from Kaggle. Every result file records that commit with no uncommitted changes. The figures live in `results/` and the README; none is restated here.

- **Every non-timing figure reproduced.** Each result was compared field by field with the one committed at `b59fcc4`, ignoring provenance. Sixteen of those were written at `68c1dae` on 2026-11-21, so the comparison covers every code change since, including the red line 4 guards (2026-12-08 entries). Apart from timings, only three kinds of figure moved: the modelled cost per true positive, whose compute part is measured tuning time, so the totals moved from the sixth significant figure; the engine comparison's speed ratios, which are timings; and two maxima at floating-point noise, one in the engines' agreement check and one in a leakage test, the latter far below its tolerance.
- **The first full run on the publisher's copy.** The Kaggle files matched the pinned checksums, so the run used the same bytes as every earlier one.
- **Copied into this tree, apart from the evidence-chain review.** The other 17 results now come from this run, so each records the current pipeline code; the README and the generated notes were regenerated from them, which updated the runtime, the engine ratios and the data source line. The clone's evidence-chain review predates the peer's scores, so the review written at `5f5b091` stays. Decided by the author.

## 2026-12-09, README findings: review edits

The author's review of the four generated paragraphs marked `[in review]` in the README checked every figure against `results/` and found none wrong. Three changes to wording, made in `00-build/render_readme.py`; no result changes.

- **Where the matrix rows come from.** The caption said the product decisions were the PRD's. PRD v2 asks for a decision matrix but lists no rows; the four findings and decisions are adapted from GPT-6's reply in the cross-model review (`PROMPTS.md`), adopted with the matrix in `docs/prd-review.md`.
- **Arm D's tuning edge, beside the claim.** The Phase 3 finding said the search space was not widened, but not why widening was considered. It now counts the seeds whose chosen learning rate (log scale) or epoch count sits in the top tenth of the span their own trials covered, from `results/arm-d-tuning.json`. The top-tenth rule was written now, after the values were known; it reproduces the count recorded by judgement on 2026-11-19, and it changes no result.
- **Separability beside the figures.** The Phase 3 finding now gives each post-shift difference with its interval, and the post-shift fall in "What this demonstrates" says which differences between the arms are outside the noise band (H3), so neither list reads as a ranking the intervals do not support.
- **Accepted.** The author read the edited paragraphs and accepted all four, so their `[in review]` markers are removed. The Phase 2 finding keeps its marker: it is rendered only before Phase 3 results exist and is not in the README.

## 2026-12-09, the ship rule restated

The ship-hold memo's rule read "both blocking items closed and a clean-clone check that leaves the tree unchanged". One blocking item remains, and no run leaves the tree unchanged, because timings always move. At the author's decision it now reads: every `[in review]` item edited or accepted, and no code that writes a result changed since the clean-clone rerun at `b59fcc4`. A change that only rewrites text, such as the README renderer's on 2026-12-09, does not call for another run; a change to an arm, a gate or the evaluation does. A failed reproduction after such a change, or a scored sample that contradicts a published claim, still keeps the gate held. The author then accepted the memo and the gate policy, so their `[in review]` markers are removed.

## 2026-12-09, PRD v2.5 kept in place

PRD v2.5 was written into `prds/prd-v2.md` on 2026-11-20 (`f55b090`), against "PRDs are versioned, never overwritten". The author accepts this as a recorded exception rather than splitting the file. v2.4 is intact in git at `f55b090^`, the PRD has not changed since, and a split would mean repointing `CLAUDE.md` and every reference to the working specification. The rule stands: any later change to the PRD goes into a new file.

The author then accepted the failure taxonomy, updated with the six failures found since 2026-11-22, so its `[in review]` marker is removed.

## 2026-12-09, chance-corrected agreement in the evidence-chain review

The judge-calibration page warned that raw agreement "will look high even if the model answers without reading". Reviewing the page showed it had: GPT-6 answered yes to actionable on most chains, so its raw agreement with every other scorer is about what chance would give. At the author's decision, the README's paragraph now reports Cohen's kappa for each pair on actionable, beside the raw counts.

- **Computed from `results/`.** `render_readme.py` derives kappa from each scorer's yes count and the pair's same-answer count, which `results/evidence-chain-review.json` already holds. It is exact for yes/no answers when both scorers scored the same chains, and is left out otherwise. `evidence_review.py` is unchanged, so no result changes and, under the ship rule, no rerun is needed.
- **One named band.** A scorer whose every pair is at or below 0.20 is named as slight agreement on Landis and Koch's published scale, which was not fitted to this sample.
- **Added after the scores were read.** The page had planned kappa as a possible change; it was made because the warning came true. It changes no score, count or headline criterion. On 30 chains kappa is imprecise and has no interval, which the README says.

The author then accepted the judge-calibration page, so its `[in review]` marker is removed.

## 2026-12-09, Gate 2's decision rule tested, and a hole in it fixed

The coverage matrix's next critical gap, named by the author: Gate 2's decision rule had no unit test, so a change that weakened it again would have passed every test whenever the real features happened not to move.

- **The tests.** `tests/test_leakage_gate_decision.py` pins the rule: any movement beyond the tolerance under the future-edge or label-shuffle test fails the gate and is not dropped; only an own-label move is dropped; tests that tested nothing, or a moved Arm D, fail it; a change that cannot be measured counts as movement. The two tests are named in the test file, not imported, so a gate that stopped checking one fails. The tolerance is pinned too; it was set in code with Gate 2 (`0fb842e`), not in the pre-registration.
- **Checked by breaking it.** Eight deliberate breaks were each caught: passing despite a moved feature, dropping a moved feature, no longer checking the label shuffle, a looser tolerance, comparing against ten times the tolerance, ignoring Arm D, ignoring tests that tested nothing, and treating an unmeasurable change as none.
- **A hole found by the tests.** An infinite value at the same transaction in both runs made `max_diff` return NaN, which never exceeds the tolerance, so a real move elsewhere in that feature would have passed. It is latent: the stored structural features hold no infinite or missing value, and the score aggregates are means of probabilities. `max_diff` now counts equal values as no change before taking differences, and a test that fails without the fix pins it.
- **A rerun.** The author chose to fix the hole and rerun rather than record it as a latent gap. The fix changes code that writes a result, so under the ship rule a clean-clone run from the fixed commit must reproduce the results before Phase 4 is signed off. It was started the same evening. No result is expected to change.

The author then accepted the coverage matrix, with this gap closed, so its `[in review]` marker is removed. Every page in `05-evals-and-guardrails/` is now accepted.

## 2026-12-09, the business case and OKRs accepted

Both pages were written on 2026-11-22 and had gone stale. Edited before acceptance: the business case now says it was written after Phase 4 was built, not after Phase 4, adds the review work of 8 and 9 December and the hold, and names the peer scorer. The OKRs mark the README's two key results accepted, cite Gate 2's unit tests, give the reproduction as met at `b59fcc4` with a rerun from `eabac4d` under way, and move the evidence-chain key result from open to met with its limits. Whether the work after the two-day sprint counts against the project's time frame is left as the author's call. The author accepted both pages and their `[in review]` markers are removed.

## 2026-12-09, the go-to-market pages accepted

Checked against the PRD, `PROMPTS.md`, the README and `results/`, then edited before acceptance. Two claims went further than the record: positioning said the decision matrix was generated from the results, when only the row that applies is chosen by code and the matrix was adapted from GPT-6's review; and the strategy and notes credited "the cross-model review" with the hiring-manager point, which Claude Opus 5.5 raised and GPT-6 did not. The battlecard now lists Arm D's possibly narrow search among the lab's weaknesses, beside the decision it bears on. Messaging cites Gate 2's unit tests and the rerun from `eabac4d`. The author accepted all five pages and their `[in review]` markers are removed.

## 2026-12-09, the engine comparison, entity resolution note and team charter accepted

Edited before acceptance. The engine comparison gave its half-day time box as done, which nothing in the record measures; it now gives it as the specification's limit. The entity resolution note now says a build session drafted it on 2026-11-20 and that it is reasoning from practice, uncited, not a finding from this dataset, so accepting it is the author's endorsement of that reasoning. The team charter names all three second scorers, adds the December sign-offs with the two that came after the evidence marked as such, and drops two items from "not yet signed off" that were settled. Two entries above now record that chance-corrected agreement and the Gate 2 fix-and-rerun were the author's decisions. The author accepted all three pages and their `[in review]` markers are removed.

## 2026-12-09, the governance note accepted

Checked against the code, `results/`, the PRD and the licence's deed and legal code, then edited before acceptance. The note and the README both said the dataset's licence does not allow redistribution; CC BY-NC-ND 4.0 allows unmodified copies for non-commercial use and forbids sharing adapted material, so both now say that, as `04-the-data/NOTES.md` already did. The choice to publish only aggregates is unchanged. The hash line now covers all four evidence-chain score files. In the production half, a line saying hashed data was in practice often treated as de-identified read as an admission about past employers, so it is now stated as a common mistake. The author accepted the note and its `[in review]` marker is removed.

## 2026-12-09, the decision log accepted

Checked against the README, `results/`, the code and the safety rules: every rung, arm and repository claim matched, and the entries name only the industries `CLAUDE.md` prescribes. Two caveats were added beside the claims they qualify. Entry 7 now carries the README's note that Arm D's search may have been too narrow. The "Suggested" line now says the entries were chosen on 2026-11-22, after the Phase 3 result was known, so their match with it may partly reflect the choosing. The author accepted the log and its `[in review]` marker is removed; the OKR and messaging lines that called it in review are updated.

## 2026-12-09, production estimates replaced with the author's

The production ranges in `03-the-margin/build-days.csv`, added on 2026-11-22 (`8c33621`), were suggested by the coding assistant, which red line 5 forbids, while the margin notes and `build_days.py` called them the author's. Found in the review of the margin notes. The author has replaced them with their own estimates, each with its basis: A from omnichannel retail payments fraud work; B partly extrapolated from a columnar-store build; D extrapolated from B, with no production graph store or graph neural network experience behind it, so its range is deliberately wide. The figures and their reasoning are the author's. The wording of each basis was anonymised with Claude from the author's text, so it names an industry, not the employer, project or vendor. The unit is now stated in the margin notes. The figures are in `results/build-days.json`, not here.

- **Supersedes** the line in the 2026-11-19 Phase 3 protocol entry that build days are recorded in the margin notes by the author and not generated: they are generated from the author's CSV by `make build-days`.
- **No code changed**, so the ship rule needs no further rerun. The clean-clone run from `eabac4d` still carries the earlier ranges in its `results/build-days.json`; that difference is expected and is not a failed reproduction.

## 2026-12-09, the margin notes accepted, and the review closed

The author accepted the margin notes once their production estimates were the author's own (entry above), so the last `[in review]` marker is removed. Every item marked `[in review]` has now been edited or accepted. The ship-hold memo still recommends a hold, now for one reason: the Gate 2 fix changed code that writes a result, so the clean-clone rerun from `eabac4d` must reproduce the results before Phase 4 is signed off. The memo, the README's status lines, the business case and the team charter are updated to say so.

## 2026-12-09, clean-clone rerun from the Gate 2 fix

A clean clone at `eabac4d`, the Gate 2 fix and the last commit to change pipeline code, ran `make all` to completion, fetching the data from Kaggle. Every result file records that commit with no uncommitted changes. The figures live in `results/` and the README; none is restated here.

- **Every non-timing figure reproduced exactly.** Each result was compared field by field with the one committed at `eabac4d`, ignoring provenance. Apart from timings, only two kinds of figure moved, both derived from timings: the modelled cost per true positive, whose compute part is measured tuning time, and the engine comparison's speed ratios. No other value changed in any digit, so the floating-point noise seen in the run at `b59fcc4` did not recur. The fix moved no result, as expected.
- **Copied into this tree, apart from build days.** The other 17 results now come from this run, the evidence-chain review included: unlike the clone at `b59fcc4`, this one held the peer's scores, and its review matched the committed one in every field but provenance. The README and the engine comparison were regenerated, which updated the runtime and the engine ratios. `results/build-days.json` stays as written at `d178f7c` from the author's estimates, which the clone predates; it is the one result that records the mirror as its data source, and the data checksums are identical.

At the author's decision, the ship-hold memo now recommends ship and its rule refers to the clean-clone rerun at `eabac4d`; the rest of the rule is unchanged. Its steps are renumbered, the comparison is marked done, and its risk section now states the limits that remain rather than the missing run. README row 19, the OKRs and the evals notes say the same. Signing off Phase 4 is the author's next step.

## 2026-12-10, Phase 4 signed off

The author signed off Phase 4 on the ship-hold memo's recommendation. The rule was met: every `[in review]` item edited or accepted, and no code that writes a result changed since the clean-clone rerun at `eabac4d`, whose results are committed at `483e658`. The memo now records the decision, and the README, the OKRs, the business case, the team charter and the evals notes say so. The rule still stands for later changes: one to code that writes a result reopens the gate until a clean-clone run reproduces the results. The tone the audit flagged in the PRD is the one item the team charter still lists as not signed off. Phase 5, the actor-level extension, is not started.

## 2026-12-10, three stale lines corrected

Found while reading the repository for a summary, and corrected at the author's request. No result changes.

- **The engine comparison's time box.** The README said the comparison was timeboxed to half a day, which nothing in the record measures; the engine comparison page already gave it as the specification's limit, and the README now says the same.
- **The last [in review] reference.** The README's "every number generated" decision still said some prose was marked [in review]; it now says the author reviewed each generated paragraph before accepting it.
- **A failure missing from the taxonomy.** The production estimates written by the coding assistant (entry of 2026-12-09) are added as a weakening failure, with nothing in code yet to catch a recurrence. The pattern line now says no measured number changed, since the replaced estimates are modelled and not used in cost per true positive.

## 2026-12-10, the PRD's tone accepted

The cold-reader review of 2026-11-20 flagged tone in the PRD, "theatre" and self-praise of the governance note, and left it to the author. The author accepts it as written. The PRD is versioned and not edited in place, and a new version for tone alone would mean repointing `CLAUDE.md` and every reference to the working specification. The team charter now lists nothing as not yet signed off.

## 2026-12-11, the architecture diagram redrawn from the code

The README showed the PRD's architecture diagram, drawn on 2026-11-19 before any code. It differed from the build in six places: Arm A's feature count, Arm B's and Arm D's inputs, Gate 2's third test, where the gates are enforced, and what the site holds. It also left out the evidence chains, the engine comparison and the author's judgement steps. The README now carries a diagram drawn from the code, in Mermaid so it is text and diffs like code, with a table of what each part does and why, and the differences listed beside it. The PRD keeps its diagram as the plan, because PRDs are versioned and not edited in place. No code or result changed.

## 2026-12-11, the experiment junctions drawn from results

The README's experiment-junctions image was the PRD's plan, drawn before any result, so it could not show which branch the experiment took, and it carried a threshold, which the PRD says the diagram should not, and Arm A's planned feature count. `00-build/render_readme.py` now writes it as a Mermaid block from `results/`: the pre-registered junctions, with the branch each outcome took drawn heavy. It reads the kill criterion, H2 and H4 outcomes already computed by the evaluation stages and decides none; if the kill criterion fires, it stops at the next junction, which the pre-registration leaves to the author. The PRD keeps its image as the plan. No result changed, and the change touches only the README renderer, which writes no result.

## 2026-12-11, a production reference design added, marked as not built

The README said what the lab cannot establish about payments, but not where its offline pieces would sit in a production risk stack. It now carries a reference design for one, in `docs/img/reference-graph-risk-design.svg`, with the design choices and the case against each. It is placed after the use cases deliberately not built, and is labelled as design, not result: it says which parts the lab built on a cryptocurrency graph (the graph store, rung 3 features, a GNN and the evaluation harness), how each differs from the design, and that everything else is untested. It was drafted by a build session for the author to review, is reasoning from practice rather than a finding, and quotes no figure. No code or result changed.

## 2026-12-18, Phase 5a, monitoring: pre-registered, built and run, on a branch

The headline finding is that every arm collapsed after the shift at step 43, and nothing watched for it. Phase 5a adds a drift detector triggered by unlabelled signals, evaluated against that known shift, and then a static results explorer. The work is on the branch `phase-5a-monitoring`, at the author's decision, and is not merged or pushed until a clean-clone run has reproduced the Phase 4 results.

Four questions were settled with the author before anything was written, because each touched a red line or the specification:

- **A second pre-registration, not an edit.** Gate 1 hashes the whole of `01-the-bet/pre-registration.md` against `prereg-v1`, and that file is never edited, so appending a Phase 5 section would have refused every later result. The Phase 5a commitments are in `01-the-bet/pre-registration-phase-5.md`, committed on its own and tagged `prereg-phase5-v1`. `prereg-v1` is still checked for every result; a Phase 5a result must also match the second tag, and records both. Re-tagging or moving `prereg-v1` was rejected because it rewrites tagged history. Red line 1 in `CLAUDE.md` now says so, in wording the author approved before the tag was made.
- **PRD v3.** PRD v2's Phase 5 was the actor-level dataset first, with drift detection nowhere in it, and the author ruled in the 2026-11-20 audit follow-up that later PRD changes go into a new file. `prds/prd-v3.md` adds Phase 5a, monitoring, ahead of the actor-level extension, with requirements 22 (drift detection) and 23 (results explorer). The threshold explorer, requirement 19, stays deferred. `CLAUDE.md` now names v3 as the working specification. The author accepted v3 the same day with two wording fixes: requirement 23 now says no build tooling rather than no build step, since the page is built by a `make` stage, and the detection-lag metric now matches the pre-registration's definition, so a false alarm before the shift cannot be read as a negative lag.
- **One shift, so lag is one count.** A bootstrap over one event cannot give an interval for lag on other shifts. Each lag is reported as one observed count; a within-step bootstrap under the existing protocol is reported as the stability of that one event; intervals are used to call differences only, since zero is the ideal for a lag or a false-alarm rate on its own. False alarms are counted over the eight stable steps, with the count beside the rate. The pre-registration states that the shift point, the arms' collapse and the label counts per step were already known, so the labelled check is not blind.
- **The saved scores did not survive.** The clean clone behind the 2026-12-09 results no longer exists, and the scores left in this tree date from 2026-11-19 with two seeds. The detector reads features and scores, so Gate 2 must have passed at the same commit; it runs as a stage inside `make all`, after the arms, and a clean-clone run regenerates every result.

**What was fixed before any detector code.** The tagged file fixes the reference window (validation steps 30 to 34), the comparison steps, four unlabelled signals and their thresholds (feature stability index, Kolmogorov-Smirnov D on Arm A's and Arm B's scores, and on node degree), label rate as a check that never triggers, a combined rule that needs two of three families to agree, the success criteria and a prediction. No tuning stage: the validation steps are the reference window, so they cannot also calibrate it. `tests/test_drift_detection.py` pins every constant to the tagged text and the firing rule at each boundary; `tests/test_prereg_gate.py` covers the second tag.

**Before the run.** The stage was run once on the 2026-11-19 scores with ten resamples, to time it and to catch errors before a full run. Only its runtime and output keys were printed; no signal value was read.

**The results explorer.** `site/explorer.html` is one page with inline CSS and JavaScript and no network request. Browsers refuse `fetch()` from `file://`, so `00-build/render_explorer.py` embeds each file in `results/` unchanged, in its own JSON block with its SHA-256; the page checks each copy in the browser, and `tests/test_render_explorer.py` fails if a copy differs from its file, so `make test` catches a stale page. It is the last stage of `make all`, and `make explorer` rebuilds it from `results/` alone. The page reads values and draws them; it computes no metric. It shows precision at k per arm by step with the shift marked, each drift signal on the same step axis with its threshold, when each signal fired, the arm comparisons with their intervals, modelled cost per true positive before and after the shift, provenance for each result, and a statement of which gates each result passed, generated from that provenance. "Overlaid on the same axis" was read as the shared step axis: each signal keeps its own vertical scale in a panel aligned under precision at k, because one scale for precision and a drift statistic would invent a relationship between them.

**Two faults found by the coordinating session, fixed the same day.** The first committed page (`0c7cfa1`) was built before its last layout fixes, so labels were clipped at laptop width; the copy test passed because it compared only the embedded results. A second test now compares the whole page with a fresh build of the template. Each chart's frame now widens to its longest label, checked at 800, 1,000 and 1,200 pixels in light and dark mode. Precision at k by step no longer waits for the drift result: it draws from `results/evaluation-phase-3.json` alone, and the drift panels are added only when `results/drift-detection.json` is present and agrees on the steps.

**Published on GitHub Pages, at the author's decision.** GitHub shows `site/explorer.html` as source, so a visitor could not see the charts without a clone. `.github/workflows/publish-explorer.yml` publishes the committed `site/` folder on each push to `main` that changes it. It runs no pipeline, fetches no data and needs no key, so the page it serves is the committed build that `make test` checked. Each action is pinned to a commit hash, with the release it came from beside it; `upload-pages-artifact` is pinned to the release before its latest, which came out on 2026-12-16 and only updated dependencies. Read against `CLAUDE.md`'s technical constraints, this fits: static hosting is not a server of the repository's, no key is involved, and the page makes no network call at view time. PRD v3's "no deployment" refers to a detection system, which this is not. It is still not continuous integration: the workflow checks nothing. `site/index.html`, added at the author's request, sends the Pages root address to `explorer.html` with a meta refresh and a plain link, and carries no script and no figure; nothing in the build rewrites or removes it. Turning Pages on in the repository settings is left to the author, with the merge.

**Known edge, not fixed here.** `results_io` leaves `site/charts/` out of its uncommitted-code check but not `site/explorer.html`. A second run in the same tree, before the first run's outputs are committed, would mark its results as written from uncommitted code. A clean clone is unaffected. Fixing it changes code that writes a result, so it waits for the next clean-clone run.

**Reproduced, then the result.** The clean-clone run at `e5a9f80` reproduced every earlier result: only timings, the figures derived from them (compute cost per arm and the engine ratios) and floating-point noise changed. Every result file was copied from that run, so each now records the same commit. The drift result is under Drift detection in the README and in the explorer, generated from `results/drift-detection.json`, and is reported as it came out:

- **Neither combined rule met both pre-registered criteria.** Neither fired by the last post-shift step, so both fail on lag. Both stayed within the false-alarm bar, a result their stability ranges show is fragile; for Arm B's rule the lag result is fragile too.
- **The prediction was wrong.** Label rate fired at the shift step, and no unlabelled signal fired before it, which is one of the two ways the pre-registration said it would be wrong. Arm B's scores fired at the same step, and the first half of the prediction held, but the refutation clause was written before the run and it decides. Label rate has no delay in this dataset, which flatters it; that is a limitation beside the result, not a reason to read it differently.
- **Nothing was tuned after the result was seen.** The thresholds, windows and combining rule are as tagged, and `tests/test_drift_detection.py` pins them.
- **No decision-log row.** No production decision maps to a detector evaluated offline on one known event.

**Two wording fixes after the run, neither changing a figure.** The README and the explorer said the prediction was wrong without saying which clause decided it, which reads oddly when its first half held; both now generate that sentence from the result. The explorer's gate statement read "1 commits" once every result came from one commit; it now names the commit.

## 2026-12-28, two caveats drafted beside the drift verdict

**Why.** A check of the drift section against `results/drift-detection.json` found every figure correct, but the text left out two things the per-step values show. Label rate, whose firing at the shift decided the verdict, had been firing for most of the stable period. Arm B's scores, which fired at the same step, had moved further at two stable steps. A reader could take either as a detection.

**What changed.** The README and the explorer now say so in one generated paragraph, after the verdict. No result, threshold or verdict changed. The section is still marked `[in review]`: the author has not yet accepted it.

## 2026-12-28, the drift section accepted

The author accepted the README's drift section with the two caveats above, so its `[in review]` marker and deliverable 24's are removed. No figure, threshold or verdict changed. Deliverable 25, the results explorer, keeps its marker: this acceptance did not cover it.

## 2026-12-28, the results explorer accepted

The author accepted the results explorer, deliverable 25, so its `[in review]` marker is removed. Nothing on the page changed. No item in the README is now waiting for the author's review.

## 2026-12-29, the production reference design accepted

The author accepted the README's production reference design, added on 2026-12-11 for review, so the note above it now gives the acceptance date. Accepting it is the author's endorsement of reasoning from practice; it is still a design, not a result. No other text, figure or result changed. The entry of 2026-12-28 that said no item in the README was waiting for review was wrong: this section was, and carried no `[in review]` marker to show it.

## 2026-12-31, corrections after an independent review of the published repository

**Where they came from.** A model session that had not worked on the repository read it as a stranger would, checked the cited papers, and reported what was wrong, unsupported or missing. Each finding acted on here was then checked against `results/`, the papers or the text. No figure in the README had a wrong digit, and no result, threshold or verdict has changed.

**The error that mattered.** The README said Weber et al. (2019) "put every feature in the baseline, so it could not isolate what the graph adds". That is false. Their main results table scores a random forest, a logistic regression and a neural network on local features alone as well as on all features, and they conclude that the neighbour aggregates help. The claim came from the PRD and was repeated in the go-to-market pages, whose own note said the papers had not been re-read. The README, the battlecard, the positioning page and the go-to-market strategy are corrected, and Lorenz et al. (2020), who had already studied scarce labels on this dataset, is now cited.

**What cannot be edited, so is recorded here.**

- **The pre-registration, Prior work, and PRD v2 and v3, section 2,** list "a cleanly separated baseline" among what this lab adds. The dataset's paper had already separated local features from the rest. The hypotheses, thresholds and kill criteria do not depend on it.
- **PRD v2 and v3, section 2,** also say scarce labels were not well covered. Lorenz et al. had covered them on this dataset.
- **PRD v3's reason for Phase 5a** says the ranking before the shift "said little about which arm would hold up after it". The order of the arms was the same in both periods. What did not carry over was the level: every arm collapsed.
- **PRD v3's open questions** still show three questions as open that were answered in Phases 1 and 2.

**What the README left out, and now says.**

- **Build cost beside the decision.** "Invest in graph-derived features" follows from rules that weigh the cost of working alerts only. The answer now gives the author's modelled build estimate beside the extra transactions found, and says that whether it pays back is not tested. The rules themselves are unchanged.
- **How uncertain the gain after the shift is.** Where the extra finds came from, the spread by seed, the difference on mean per-step PR-AUC, the unlabelled share of the queue and the gain with few labels were all in `results/`, but only the pre-shift versions were on the page.
- **The ceiling before the shift,** the fall in the illicit share, and the paper's explanation of the shift.
- **What the graph store contributed.** Arm B adds supplied aggregates and graph queries together, so the gain cannot be credited to the store.
- **When the Phase 5a tag became public:** on 2026-12-29, after the result.

**The production reference design, revised.** Labels never reached the graph features, although one of them is hop distance to a confirmed bad actor. The analyst's merge decision led nowhere, and its note said a merge is hard to undo while `docs/entity-resolution.md` asks for reversible merges. The decision service could not decline a payment. The diagram and its notes now fix all three. The author accepted the earlier version on 2026-12-29, not this one.

**Pages that predated Phase 5a.** The status line, the architecture table, the stage order in `00-build/NOTES.md`, the outcome roadmap, the messaging page and the team charter now include it.

**Left for the author.** Two statements about past experience with graph databases, in `02-the-decision/business-case.md` and `03-the-margin/build-days.csv`, read as if they disagree. They are unchanged, because only the author knows which is right.

**Accepted.** The author accepted these corrections the same day, the revised reference design included, so their `[in review]` markers are removed. The statements about past experience above are still open.

## 2026-12-31, the author's experience with graph databases corrected

The author confirmed that they have evaluated a graph database, not run one in production. That settles the point left open in the entry above. `03-the-margin/build-days.csv` already said one was evaluated and that there was no production graph store; `02-the-decision/business-case.md` listed graph databases as production experience, and is corrected. The claim came from the prompt sent to the PRD reviewers, which is kept as it was sent in `docs/prd-review-prompt.md` and `PROMPTS.md`. No figure, estimate, threshold or verdict changed.

**What the evaluation was for.** The author also said what it was for, which the basis for Arm B's build estimate had wrong, so `03-the-margin/build-days.csv` is corrected, and `results/build-days.json`, the margin notes and the explorer are regenerated from it. The estimates themselves, 120 to 180 days for Arm B among them, and the lab minutes are unchanged. That result now names the public mirror as its data source, because this checkout's copy came from there; the checksums are the same as Kaggle's.

## 2027-01-01, background detail about the author cut

The author asked for background detail that the findings do not rest on to come out. No figure, estimate, threshold or verdict changed.

- **The PRD review prompt.** Two phrases about the author are removed from `docs/prd-review-prompt.md` and from its copy in `PROMPTS.md`, each marked where it stood. The prompt is therefore no longer complete as sent, although PRD v2 and v3 call it verbatim. The entry above says it is kept as it was sent; that was true until this change. Both models' replies are untouched.
- **The basis for the build estimates.** `03-the-margin/build-days.csv` now describes the past work behind the Arm A and Arm B estimates in general terms. `results/build-days.json`, the margin notes and the explorer are regenerated from it.

**What this costs.** A reader can no longer redo the arithmetic behind Arm A's estimate. It remains what it was labelled: the author's modelled estimate, not a measurement.
