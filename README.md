# graph-risk-evals

**When does a graph earn its cost in fraud and AML detection?**

A pre-registered, reproducible lab comparing a clean tabular baseline, graph-derived features and a graph neural network on a published transaction graph. Each is measured on detection lift at a fixed alert budget and on cost per true positive.

## The answer

<!-- generated:answer by 00-build/render_readme.py from results/; do not edit by hand -->
Before the regime shift, adding graph features to a tuned tabular model raised precision at k by +1.8 pts (+0.6 pts to +3.2 pts): 630 illicit transactions found in 816 alerts, against 615 without them. The graph neural network ranked below the graph features, at -13.2 pts (-15.6 pts to -10.2 pts). After the shift, every arm's precision at k fell to between 4.2% and 10.9%, where the few illicit labels left cap it at 23.7%. Modelled cost per true positive ranks the arms in the same order as precision at k, because every arm works the same number of alerts.

**Decision, for this Bitcoin dataset only: invest in graph-derived features, not graph models.** The rule behind that decision leaves out the cost of building. The author's modelled estimate is 120 to 180 engineer-days for graph features, against 30 to 36 for the tabular model, and the return here was 15 more illicit transactions in 816 alerts. Whether that pays back is not tested. Costs are modelled, not measured. Nothing here transfers to payments without the account-level data this dataset lacks. Sources: `results/evaluation-phase-3.json`, `results/cost-per-true-positive.json`, `results/build-days.json`.
<!-- end generated:answer -->

> **Status.** Phases 1 to 4 are built and have run end to end from a clean clone. The author reviewed and accepted every item marked [in review] by 2026-12-09; a clean-clone rerun from the Gate 2 fix reproduced the results the same day, and the author signed off Phase 4 on 2026-12-10. Phase 5a, monitoring, was built, run from a clean clone on 2026-12-18 and accepted by the author on 2026-12-28. Corrections made on 2026-12-31, after an independent model review, are listed in [`change_log.md`](change_log.md) and were accepted by the author the same day. Every result on this page, and every count, setting and assumption the pipeline uses, is read from `results/` and written by code, including those quoted in prose.

---

## How to read this repo

If you have five minutes:

1. **[What kind of project this is](#what-kind-of-project-this-is):** the scope, the time box and what they rule out.
2. **[The decision matrix](#the-decision-matrix):** what the result means for a product decision.
3. **[Key decisions and their reasoning](#key-decisions-and-their-reasoning):** the calls that shape the result, what else was considered, and what each one costs.
4. **[Limitations](#limitations):** what this demonstrates, what it suggests, and what it cannot establish.

If you want to check the work:

5. **[`01-the-bet/pre-registration.md`](01-the-bet/pre-registration.md):** the hypotheses, committed before any result and hash-enforced by the pipeline. Phase 5a's drift detector has its own, [`01-the-bet/pre-registration-phase-5.md`](01-the-bet/pre-registration-phase-5.md), tagged separately.
6. **[`prds/prd-v3.md`](prds/prd-v3.md):** the specification. It is v2 plus Phase 5a, monitoring; [`prds/prd-v2.md`](prds/prd-v2.md) is kept unchanged. [`docs/prd-review.md`](docs/prd-review.md) records two independent model reviews of v1, what was acted on and what was not.
7. **[`change_log.md`](change_log.md):** every decision made during the build, dated, including the few made after a result was seen and why.
8. **[Running it](#running-it):** one command on a clean clone.

---

## What kind of project this is

- **A learning project, run as a two-day discovery sprint.** Built on 19 and 20 November 2026, to answer one product question with evidence and to gain working knowledge of graph stores, traversal queries and graph neural network evaluation. The time box set the scope. It did not set the answer.
- **Discovery, not delivery.** The output is a decision and the evidence behind it, not a detection system. There is no serving layer, no deployment and no claim of production readiness.
- **One public dataset.** The Elliptic Bitcoin transaction graph: transactions as nodes, anonymised features, and most transactions unlabelled. It is not payments data. Nothing here should be read as a claim about payments without the account-level data this dataset lacks.
- **What the time box left out, on purpose.** An unsupervised arm, graph algorithms beyond Arm B's features, the interactive threshold explorer, a second dataset, continuous integration and adversarial tests. Each is deferred in the roadmap, not ruled out. See [Phase 5](#planned-extension-phase-5).
- **What it kept, despite the time box.** Pre-registration, leakage tests and equal tuning for every arm. Dropping any of them would have been quicker, and would have left a result nobody could trust. The price was runtime: the full protocol takes hours rather than the <!-- value:runtime-target-minutes -->30<!-- end value --> minutes the specification targeted.
- **Drafts are marked.** Text was marked [in review] until the author had checked it against the code and `results/`; every such item from Phases 1 to 4 was edited or accepted by 2026-12-09 (`change_log.md`). Phase 5a's drift section and results explorer, drafted on 2026-12-18, were accepted on 2026-12-28, with two caveats added beside the drift verdict.

---

## The question

Organised fraud lives in the relationships between accounts, so evidence relevant to one entity may sit with its neighbours. Graph methods exist to exploit that. They are also expensive to operate, hungry for labels that arrive late and rarely, and harder to explain to an investigator or a regulator than the methods they replace.

This is not a test of whether graphs can find rings. They can. It is a test of whether the lift justifies the cost, against a baseline tuned as hard as the graph model.

**Why it matters commercially.** In cross-border payments the margin kept per transaction is thin, and it is being compressed deliberately to win volume. Fraud losses, analyst time spent on false positives and the compute running detection all draw on that same slice. Of the costs this lab can model, analyst time dominates. Losses prevented are not modelled, because the dataset carries no transaction values. A detection capability has to pay for itself in alerts an investigator can work, not in compute.

**What this does not claim.** Transaction-level monitoring is not incapable of catching organised fraud. A well-engineered tabular model captures relational signal indirectly. That is exactly what Arm A against Arm B measures.

---

## The escalation ladder

The organising argument. Each rung is climbed only once the one below has been measured and plateaued.

| Rung | Method | In this lab |
|---|---|---|
| 1 | Rules and thresholds | Context only |
| 2 | Local features in a tuned tabular model | **Arm A** |
| 3 | Graph-derived features added to that model | **Arm B** |
| 4 | Graph algorithms proper | Deferred |
| 5 | Graph neural networks | **Arm D** |

Arm C, unsupervised community detection, was deferred, so the arm letters skip it. Rung 4 was deferred to fit the time box, so Arm D tests rung 5 directly against rung 3.

---

## The decision matrix

Each row pairs a possible finding with the product decision it would support. The rule for which row applies was written before Arm D ran, and code applies it to `results/`.

<!-- generated:decision-matrix by 00-build/render_readme.py from results/; do not edit by hand -->
| Finding | Product decision | Applies here | Evidence |
|---|---|---|---|
| Tabular performs comparably to graph features | Do not introduce graph complexity | No | B minus A, precision at k pre-shift: +1.8 pts (+0.6 pts to +3.2 pts), B higher, outside the noise band |
| Graph features improve detection economics | Invest in graph-derived features, not graph models | **Yes** | B beats A outside the noise band: yes. Before the shift, B found 630 illicit transactions in 816 alerts, against A's 615. Modelled cost per true positive: A €33.17, B €32.38 |
| The GNN adds material value beyond graph features | Investigate whether the operational burden is justified | No | D minus B: -13.2 pts (-15.6 pts to -10.2 pts), B higher, outside the noise band. H2 stands: the GNN does not clear the bar |
| All arms perform similarly | Do not invest further on the basis of this dataset | No | No: B minus A, D minus B and D minus A are outside the noise band |

_Which row applies is decided by code from `results/`, using rules written before Arm D ran. They weigh the cost of working alerts, not the cost of building an arm, which is estimated in [`03-the-margin/NOTES.md`](03-the-margin/NOTES.md). The findings and decisions are adapted from GPT-6's review of the PRD (`PROMPTS.md`), adopted with the matrix in `docs/prd-review.md`; they are about this dataset and do not transfer to payments without the account-level data this dataset lacks._
<!-- end generated:decision-matrix -->

---

## Key decisions and their reasoning

The calls that most shape the result. Each states why it was made, what it costs and what else was considered, so that it can be questioned. Dated entries are in [`change_log.md`](change_log.md); the reasoning behind the specification is in the PRD and its review.

### Product

- **Measure at a fixed alert budget, not at a threshold.** An operations team works a queue of fixed size, so precision at the top of that queue decides whether a model pays its way. k, <!-- value:k -->102<!-- end value --> alerts per step, is the mean number of illicit labels per step over steps <!-- value:k-first-step -->1<!-- end value --> to <!-- value:k-last-step -->34<!-- end value -->, the training and validation steps, computed before any test step is read (`results/k.json`). *Cost:* one operating point can flatter or penalise an arm, so the [queue-size chart](#queue-size-and-the-operating-point) shows every size from <!-- value:queue-smallest -->10<!-- end value --> to <!-- value:queue-largest -->500<!-- end value --> per step. *Considered:* a fixed top share of all scored transactions, which is defensible but arbitrary.
- **Cost per true positive, with analyst time as the main term.** A model is paid for in alerts an investigator can work, not in compute. *Cost:* the figure is modelled, not measured. It rests on an assumed <!-- value:analyst-cost -->€25<!-- end value --> per alert, published with a range of <!-- value:analyst-cost-low -->€12.50<!-- end value --> to <!-- value:analyst-cost-high -->€37.50<!-- end value -->. Because every arm works the same number of alerts, cost per true positive moves with precision at k; what it adds is the unit a budget holder uses, and how much compute contributes. Like precision at k, it counts labelled transactions only. *Considered:* list prices for compute and tooling, which would dominate a figure where they matter least.
- **A decision for every outcome.** The decision matrix has a row for each possible finding, including "do not invest further". *Cost:* it removes the option of telling a flattering story afterwards, which is the point.

### Method

- **A baseline that is genuinely graph-free.** Arm A uses the <!-- value:arm-a-features -->93<!-- end value --> local features only. The dataset's other <!-- value:aggregate-features -->72<!-- end value --> features are neighbour aggregates, which already carry graph information, and the time-step column is excluded so the model cannot key on when a transaction happened. *Why:* a baseline that already holds neighbour aggregates hides part of what a graph adds. The dataset's own paper (Weber et al., 2019) also scores local features alone beside all features, and finds the extra ones help, so the split is not new; what this lab adds is measuring it at a fixed alert budget with intervals. *Cost:* Arm A is weaker than published baselines, so its figures do not compare directly with theirs. The pre-registration, the PRD and its diagrams count the time-step column among the local features; Arm A excludes it ([`change_log.md`](change_log.md), 2026-11-19).
- **Hypotheses committed and hash-enforced before any result.** The pipeline refuses to write a result if `01-the-bet/pre-registration.md` differs from its tag. *Why:* it turns a promise into a mechanism a reviewer can check. *Cost:* any wording changed after a result has to be logged as such, and is.
- **Equal tuning for every arm.** The same search method and trial budget for A, B and D: random search, <!-- value:trials-per-seed -->40<!-- end value --> trials for each of <!-- value:seeds -->5<!-- end value --> seeds, average precision on validation steps as the objective, thresholds and hyperparameters chosen on validation steps only. D's search space necessarily differs from the trees', and its compute is recorded. *Why:* a weak baseline is the most common way a graph model is made to look good. *Cost:* hours of runtime on a laptop.
- **Leakage tests as a gate.** Three tests run before any arm is tuned: a future edge, a shuffle of test labels, and a flip of a node's own training label. *Why:* Arm B's neighbour-score features are the obvious route for labels to leak in. *Cost:* minutes of runtime. Any feature that moves under the future-edge or label-shuffle test fails the gate, and no model result is written. A neighbour-score feature that moves only for transactions whose own labels were flipped is dropped, the one remedy the pre-registration allows. *What it leaves out:* the tests ran on one reference configuration with every training label. They check query scoping, which should not depend on tuning, but the tuned models and smaller label budgets were not re-tested.
- **A difference is called only outside the noise band.** Paired bootstrap, <!-- value:resamples -->1,000<!-- end value --> resamples stratified by time step. A difference whose interval includes zero is reported as not separable. *Cost:* several hypotheses end as "not separable", which is less satisfying to read and more honest. *What it leaves out:* retraining with other seeds, and dependence between linked transactions, so the interval may be too narrow; the notes under the results give the seed-by-seed spread.
- **Before and after the regime shift reported separately.** The dataset's own paper found every model degraded sharply after step <!-- value:shift-step -->43<!-- end value -->. Pooling the two periods would hide that.
- **One graph neural network, fixed in advance.** A two-layer GraphSAGE, inductive, with its search space set before any result and the same trial budget as the tree models. Its search space was not widened after its result was seen. *Why:* widening it then would let the result choose the protocol. *Cost:* a different architecture might do better. The limitations say so.

### Engineering

- **Arm B's graph features are queries in an embedded graph store.** Cypher queries in [`graph/queries/`](graph/queries/), run in LadybugDB, rather than calls to a Python graph library. *Why:* working knowledge of graph query languages is a stated aim of the lab, and the queries become an artefact a reader can inspect. *Cost:* speed. The same workloads ran <!-- value:engine-ratio-min -->2.4<!-- end value --> to <!-- value:engine-ratio-max -->42.4<!-- end value --> times faster in a columnar store, as the [engine comparison](docs/engine-comparison.md) records.
- **The engine comparison was kept against review advice.** Both reviews recommended cutting it, because at this size it mostly times start-up and caching. *Why kept:* the learning was worth more to the author than the risk. The specification limits it to half a day, and it states its confounds beside its table.
- **Gradient-boosted trees from scikit-learn.** One fewer dependency to pin and reproduce than a dedicated boosting library. LightGBM and XGBoost also need a system library a stock Mac lacks, so scikit-learn's version runs from a clean clone with nothing installed by hand. *Cost:* the less common choice in practice, and possibly some speed; no claim is made about accuracy either way.
- **Static, reproducible, one command.** Pinned versions, laptop CPU, no server. Datasets are fetched by script and never committed, and only aggregates are published, because the dataset's licence (CC BY-NC-ND 4.0) limits copies to non-commercial use and forbids sharing adapted material. *Cost:* no interactive threshold explorer. The static [results explorer](https://igoko-consulting.github.io/graph-risk-evals/explorer.html) shows `results/` and sets no threshold. It is published on GitHub Pages because GitHub shows `site/explorer.html` as source, so a visitor could not see the charts without a clone. Static hosting of a page that makes no network calls keeps the no-server rule; the workflow that publishes it runs no pipeline, fetches no data and needs no key, so the published page is the one `make test` checked before the commit.
- **Every number generated.** Tables, charts and the numbers in prose are written by code from `results/`, and each result records the commit and data that produced it. *Why:* it removes transcription errors and makes every figure traceable. *Cost:* prose is written around numbers it cannot see in advance, so the author reviewed each generated paragraph against `results/` before accepting it.
- **Deliberately not built.** An unsupervised community-detection arm, because on small disjoint per-step graphs scored against incomplete labels it gives a noisy result that does not serve the question. Language-model explanation summaries, because they add a second evaluation problem, faithfulness; deterministic evidence chains can be checked fact by fact.

---

## Experiment junctions

The pre-registered decision tree, with the branch each result took drawn heavy and in colour. Branches not taken are grey. The junctions are the plan's; which branch was taken is read from `results/` by code, not drawn by hand.

<!-- generated:junctions by 00-build/render_readme.py from results/; do not edit by hand -->
```mermaid
flowchart TB
    P1["Phase 1, foundations<br/>loader, cross-step<br/>edge check, thin slice,<br/>versions pinned,<br/>pre-registration tagged"]
    J1{"Slice working at the<br/>end of session one?"}
    F1["Ship a method write-up<br/>the ladder and the protocol<br/>stand without the experiment"]
    P2["Phase 2, the ladder<br/>Arm A, local features only;<br/>Arm B, graph features;<br/>leakage tests, seeds,<br/>bootstrap"]
    J2{"Does B beat A<br/>outside the noise band?"}
    P3["Phase 3<br/>the expensive rung<br/>Arm D, label-budget curve,<br/>cost per true positive"]
    J3{"Does D beat B by the<br/>pre-registered margin, its<br/>interval excluding zero?"}
    J4{"Does B's advantage<br/>widen as labels<br/>get scarcer?"}
    F3N["Publish: graph ML does not<br/>earn its cost here<br/>the prediction held"]
    F3Y["Publish: graph ML earns<br/>its cost here<br/>the prediction was wrong,<br/>and what changed it"]
    F4["Either way, a finding<br/>how each arm behaves<br/>as labels get scarcer"]
    J5{"Are all arms inside<br/>the noise band?"}
    F5N["Publish: relational signal<br/>already sits in the local<br/>features; Arm D not built"]
    F5Y["Publish: the comparison<br/>is underpowered; say what<br/>data would separate them"]
    P4["Phase 4, the argument<br/>decision matrix, charts,<br/>evidence chains,<br/>governance, decision log,<br/>engine comparison"]
    P5A["Phase 5a, monitoring<br/>drift detector on<br/>unlabelled signals,<br/>second pre-registration,<br/>results explorer"]
    J6{"Does each combined rule<br/>meet both pre-registered<br/>criteria?"}
    F6["Either way, a finding<br/>lag and false alarms<br/>read together, on<br/>one known shift"]
    P5["Phase 5, planned<br/>actor-level dataset,<br/>heterogeneous graph"]
    P1 --> J1
    J1 -->|"no"| F1
    J1 -->|"yes"| P2
    P2 --> J2
    J2 -->|"yes"| P3
    J2 -->|"no"| J5
    P3 --> J3
    P3 --> J4
    J3 -->|"no"| F3N
    J3 -->|"yes"| F3Y
    J4 -->|"not separable"| F4
    J5 -->|"no"| F5N
    J5 -->|"yes"| F5Y
    F3N --> P4
    F3Y --> P4
    F4 --> P4
    F5N --> P4
    F5Y --> P4
    P4 --> P5A
    P5A --> J6
    J6 -->|"A: no, B: no"| F6
    F6 -.-> P5
    classDef phase fill:#1f4e79,stroke:#1f4e79,color:#ffffff
    classDef decision fill:#f3f4f6,stroke:#4a4f55,stroke-width:2px,color:#1d1d1f
    classDef finding fill:#2e7d4f,stroke:#2e7d4f,color:#ffffff
    classDef stop fill:#9a6a14,stroke:#9a6a14,color:#ffffff
    classDef off fill:#ffffff,stroke:#b0b4b9,stroke-dasharray:4 3,color:#7a8088
    classDef planned fill:#ffffff,stroke:#1f4e79,stroke-dasharray:4 3,color:#1f4e79
    class P1 phase
    class J1 decision
    class F1 off
    class P2 phase
    class J2 decision
    class P3 phase
    class J3 decision
    class J4 decision
    class F3N finding
    class F3Y off
    class F4 finding
    class J5 off
    class F5N off
    class F5Y off
    class P4 phase
    class P5A phase
    class J6 decision
    class F6 finding
    class P5 planned
    linkStyle default stroke:#b0b4b9,stroke-width:1px
    linkStyle 0,2,3,4,6,7,8,10,13,15,18,19,20 stroke:#1d1d1f,stroke-width:3px
```
<!-- end generated:junctions -->

Every path terminates in a publishable finding, including the two that stop the experiment early. That is what pre-registration buys. The early stops are applied by reading the result: the Phase 2 kill criterion is computed and published in `results/evaluation-arms-a-b.json`, and the pipeline does not halt on it by itself. The diagram carries no thresholds; they are in the pre-registration, which is hashed and tagged. The [PRD's image](prds/prd-v2.md#experiment-junctions) keeps the plan as drawn.

## Architecture

The pipeline as built, drawn from the code. The [PRD's diagram](prds/prd-v2.md#architecture) is the plan; where the two differ is listed below the table.

```mermaid
flowchart TB
    P1["Author<br/>tags the pre-registration<br/>before any result"]
    DS[("Elliptic dataset<br/>fetched, never committed")]
    LD["loaders/<br/>checksums and<br/>schema contract"]
    COL[("Columnar store, DuckDB<br/>labels, features, edges")]
    GS[("Graph store, LadybugDB<br/>one graph per time step")]
    G1{{"Gate 1<br/>pre-registration hash<br/>matches its tag"}}

    P1 -->|"tagged file"| G1
    DS -->|"raw CSV files"| LD
    LD -->|"validated tables"| COL
    COL -->|"edges within a time step"| GS

    subgraph ARMS["Arms, one tuning contract"]
        A["Arm A, boosted trees<br/>local features only;<br/>no time step,<br/>no graph store"]
        B["Arm B, boosted trees<br/>Arm A's features, the<br/>dataset's aggregates,<br/>and graph features"]
        D["Arm D, GraphSAGE<br/>local features and<br/>same-step edges"]
    end

    COL -->|"local features"| A
    COL -->|"local and aggregate<br/>features"| B
    COL -->|"local features<br/>and edges"| D
    A -->|"stage-one scores"| GS
    GS -->|"structural features,<br/>neighbour scores,<br/>by Cypher query"| B

    G2{{"Gate 2, leakage tests<br/>future edge, label shuffle,<br/>own-label flip"}}
    GS -->|"graph features<br/>under test"| G2

    EV["Evaluation<br/>precision at k,<br/>paired bootstrap,<br/>before and after<br/>the shift"]
    EC["Evidence chains<br/>a reason for each<br/>queued transaction,<br/>by graph query; every<br/>fact rechecked in SQL"]
    P2["Author scores a<br/>chain sample; two<br/>models and a peer<br/>score it blind"]
    ARMS -->|"test-step scores"| EV
    B -->|"queued transactions"| EC
    GS -->|"links and paths"| EC
    EC -->|"blind review sheet"| P2

    W["Result writer<br/>refuses unless Gate 1<br/>passes, and Gate 2 for<br/>any result built<br/>on features"]
    G1 -->|"pass or halt"| W
    G2 -->|"pass or halt"| W
    EV -->|"metrics with intervals"| W
    EC -->|"chain aggregates"| W
    P2 -->|"scores"| W

    RES[("results/<br/>JSON, each with<br/>its commit, data<br/>and gate status")]
    PUB["Renderers<br/>charts and the<br/>generated blocks"]
    P4["Author<br/>reviews generated text,<br/>signs off each phase"]
    W -->|"one file per result"| RES
    RES -->|"every published number"| PUB
    PUB -->|"draft text and charts"| P4

    classDef code fill:#e4eefa,stroke:#3d6fb0,color:#1d1d1f
    classDef model fill:#eee8fb,stroke:#6f52b8,color:#1d1d1f
    classDef person fill:#fdebd8,stroke:#b8661a,color:#1d1d1f
    classDef store fill:#edf0f2,stroke:#5f6b73,color:#1d1d1f
    classDef gate fill:#fbe3e1,stroke:#a8322d,color:#1d1d1f
    class LD,EV,EC,W,PUB code
    class A,B,D model
    class P1,P2,P4 person
    class DS,COL,GS,RES store
    class G1,G2 gate
    style ARMS fill:#f6f7f9,stroke:#c8c8cc,color:#1d1d1f
```

Blue boxes are code, purple are models, orange are the author's judgement, grey are stores and red are gates. Each arrow names what moves along it.

Two gates can halt the pipeline, and both are enforced where results are written. **Gate 1** compares the pre-registration's hash with its tag on every write to `results/`; a Phase 5a result also needs its own pre-registration to match its own tag. **Gate 2** runs the three leakage tests described under [Method](#method) before any arm is tuned, and a result built on model features is refused unless the gate passed at the same commit, on the same data. Any movement under the future-edge or label-shuffle test halts the build. Results in `results/leakage-tests.json`.

| Part | What it does | Why it is built this way | Code |
|---|---|---|---|
| Loader | Fetches the dataset, verifies its checksums and enforces a schema contract | Data is never committed, under its licence, and a second dataset plugs in here without a rebuild | [`loaders/`](loaders/) |
| Stores | A columnar store holds labels, features and edges; a graph store holds one graph per time step | Each engine does the query shape it suits, and both are files, so nothing is served | [`build_graph_store.py`](00-build/build_graph_store.py) |
| Arm A | Gradient-boosted trees on the local features | Graph-free by construction: code asserts no time step and nothing from the graph store | [`features.py`](00-build/features.py) |
| Arm B | Arm A's inputs, plus the dataset's aggregates and graph features, including neighbours' scores from Arm A's tuned model | Tests what graph features add on top of a strong tabular model, the cheaper rung | [`graph/queries/`](graph/queries/), [`run_arms.py`](00-build/run_arms.py) |
| Arm D | GraphSAGE on the local features and the edges within each time step | The expensive rung, tuned under the same contract so it is neither helped nor handicapped | [`arm_d.py`](00-build/arm_d.py) |
| Tuning contract | The same search method, trial budget and seeds for every arm; settings and thresholds chosen on validation steps only | A weak baseline is the usual way a graph model is made to look good | [`tuning.py`](00-build/tuning.py) |
| Evaluation | Precision at k with paired bootstrap intervals, before and after the shift; queue sizes, label budgets and modelled cost | One protocol for every arm, and no difference called inside the noise | [`evaluate_arms.py`](00-build/evaluate_arms.py), [`evaluate_phase3.py`](00-build/evaluate_phase3.py) |
| Evidence chains | A structural reason for each transaction Arm B queues, from graph queries, with every fact rechecked in SQL | A score an investigator cannot check is hard to act on | [`evidence_chains.py`](00-build/evidence_chains.py) |
| Drift detector | Compares each step's unlabelled signals with the validation steps, and reports when each one fires | Every arm collapsed at the shift and nothing watched for it; labels arrive too late to raise the alarm | [`drift_detection.py`](00-build/drift_detection.py) |
| Engine comparison | Times Arm B's workloads in both stores | Records what the graph store costs, rather than assuming it | [`engine_comparison.py`](00-build/engine_comparison.py), [`graph/sql/`](graph/sql/) |
| Result writer | Writes JSON with its commit, data and gate status, or refuses | Every published number traces to one run | [`results_io.py`](00-build/results_io.py) |
| Renderers | Write the charts, the README's generated blocks and the results explorer from `results/` | No number is typed by hand | [`render_charts.py`](00-build/render_charts.py), [`render_readme.py`](00-build/render_readme.py), [`render_explorer.py`](00-build/render_explorer.py) |
| The author | Tags the pre-registration, scores the chain sample, gives production estimates, reviews generated text and signs off each phase | Judgement stays with a named person; code checks facts, not usefulness | [`01-the-bet/`](01-the-bet/), [`05-evals-and-guardrails/`](05-evals-and-guardrails/), [`03-the-margin/`](03-the-margin/) |

**Where the PRD's diagram differs from the build.** The PRD is versioned, so its diagram stays as the plan.

- **Arm A** takes the <!-- value:arm-a-features -->93<!-- end value --> local features. The diagram's count includes the time-step column, which Arm A excludes ([`change_log.md`](change_log.md), 2026-11-19).
- **Arm B** is drawn with graph features only. It also takes Arm A's features and the dataset's <!-- value:aggregate-features -->72<!-- end value --> aggregates, as the PRD's own arm table specifies, and its neighbour scores come from Arm A's tuned model.
- **Arm D** is drawn as fed by Arm B's features. It takes the local features and the edges within each time step, and no graph features.
- **Gate 2** is drawn with two tests. A third, the own-label flip, was added before any arm ran.
- **The gates** are drawn once, before tuning. In code they are checked on every result write.
- **The site** is drawn with the decision matrix and evidence chains. It holds the charts and the results explorer; the decision matrix and the evidence chains are in this README.
- **Not drawn:** evidence chains, the engine comparison and the author's judgement steps. The diagram above leaves out Phase 5a's drift detector and the results explorer, which are in the table.

---

## Results

Every figure below is written by code from `results/`.

<!-- generated:results by 00-build/render_readme.py from results/; do not edit by hand -->
| Arm | Precision at k, pre-shift | Precision at k, post-shift | PR-AUC, pre-shift | PR-AUC, post-shift | Cost per true positive, pre-shift | Cost per true positive, post-shift |
|---|---|---|---|---|---|---|
| A, 93 local features | 75.4% (71.4% to 78.2%) | 4.9% (3.4% to 6.7%) | 90.3% (88.8% to 91.7%) | 3.4% (2.7% to 4.6%) | €33.17 (€16.59 to €49.76) | €510 (€255 to €765) |
| B, plus graph features | 77.2% (73.3% to 80.3%) | 10.9% (8.7% to 13.2%) | 92.0% (90.6% to 93.4%) | 5.1% (4.3% to 6.5%) | €32.38 (€16.19 to €48.57) | €229 (€114 to €343) |
| D, GraphSAGE on local features | 64.0% (60.3% to 67.2%) | 4.2% (2.5% to 5.7%) | 79.9% (77.3% to 82.2%) | 2.8% (2.3% to 3.5%) | €39.08 (€19.54 to €58.62) | €595 (€298 to €893) |
| B minus A | **+1.8 pts** (+0.6 pts to +3.2 pts) | **+6.0 pts** (+4.2 pts to +7.7 pts) | **+1.7 pts** (+1.2 pts to +2.2 pts) | **+1.8 pts** (+1.3 pts to +2.3 pts) | | |
| D minus B | **-13.2 pts** (-15.6 pts to -10.2 pts) | **-6.7 pts** (-9.2 pts to -4.6 pts) | **-12.1 pts** (-14.1 pts to -10.1 pts) | **-2.3 pts** (-3.3 pts to -1.8 pts) | | |
| D minus A | **-11.4 pts** (-13.5 pts to -8.6 pts) | -0.7 pts (-2.8 pts to +1.0 pts) | **-10.3 pts** (-12.3 pts to -8.4 pts) | **-0.5 pts** (-1.5 pts to -0.2 pts) | | |

- **Reading the table.** k = 102 alerts per time step (`results/k.json`). PR-AUC is average precision pooled over labelled transactions in the period. Brackets on metrics are 95% paired bootstrap intervals, 1,000 resamples stratified by time step. A difference in **bold** is outside the noise band: its interval excludes zero. The others are not separable.
- **Labelled transactions only.** Unlabelled transactions are left out, not counted as licit. Ranked over every transaction in a step, unlabelled ones would fill 48.5% of A's top 102 before the shift, 49.4% of B's and 77.8% of D's. Precision at k describes only the labelled rest of the queue.
- **What the intervals leave out.** Each arm's scores are the mean of its 5 seeds' models, each tuned on its own; a deployment would run one model. The intervals hold those scores fixed and treat transactions within a step as independent, so they leave out retraining with other seeds and may be too narrow where linked transactions move together. Seed by seed, B minus A on pre-shift precision at k ran from +1.5 pts to +2.6 pts.
- **B's gain after the shift is less certain than its interval suggests.** B found 43 more illicit transactions than A, and 32 of them came from steps 48 and 49. Seed by seed, the gain ran from +2.0 pts to +6.6 pts. On mean per-step PR-AUC, B minus A was +3.5 pts (-2.2 pts to +6.9 pts), within the noise band. Ranked over every transaction, unlabelled ones would fill 97.8% of A's queue and 98.2% of B's. With 5% of the training labels, the gain was +0.0 pts.
- **Cost is modelled, not measured.** Analyst cost of €25 per alert, plus measured tuning time priced at €0.05 per vCPU-hour. The bracket is the analyst-cost range of €12.50 to €37.50, not a confidence interval.

Sources: `results/evaluation-phase-3.json`, `results/cost-per-true-positive.json`.

![Precision at k by test step, all arms](site/charts/precision-at-k-all-arms.svg)

**Phase 3 finding.** Before the regime shift, on point estimates, the arms ranked B, then A, then D on precision at k. B minus A was +1.8 pts (+0.6 pts to +3.2 pts), B higher, outside the noise band; D minus B -13.2 pts (-15.6 pts to -10.2 pts), B higher, outside the noise band; D minus A -11.4 pts (-13.5 pts to -8.6 pts), A higher, outside the noise band. No arm could exceed 81.4%, because some steps hold fewer illicit labels than the queue has places. Given A's local features plus the transaction graph, the GNN still ranked below A. That matches the direction of the published comparison (Weber et al., 2019). After the shift at step 43, precision at k was 4.9% for A, 10.9% for B and 4.2% for D, against a ceiling of 23.7% set by the number of illicit labels. The illicit share of labelled transactions fell from 9.2% to 2.5%; the dataset's paper (Weber et al., 2019) puts the shift down to a dark market closing. B minus A was +6.0 pts (+4.2 pts to +7.7 pts), B higher, outside the noise band; D minus B -6.7 pts (-9.2 pts to -4.6 pts), B higher, outside the noise band; D minus A -0.7 pts (-2.8 pts to +1.0 pts), within the noise band. This is one Bitcoin transaction graph with anonymised features. It says nothing directly about account-level payments graphs. Arm D's search space was fixed before any result and was not widened afterwards, although in 3 of 5 seeds the chosen learning rate or number of epochs sat in the top tenth of the values tried, so a wider search might narrow the gap.
<!-- end generated:results -->

### Hypotheses

<!-- generated:hypotheses by 00-build/render_readme.py from results/; do not edit by hand -->
| Hypothesis | Outcome | Evidence |
|---|---|---|
| **H1.** Graph-derived features capture the majority of available lift | Supported, but trivially | Share of lift, PR-AUC pre-shift: 1 in every resample, because B beat D each time, so all the available lift was B's own. D's PR-AUC was also below A's (79.9% against 90.3%): the GNN added no lift for graph features to capture. The rule needs the whole interval at or above half. |
| **H2.** The GNN does not justify its cost | Stands: the GNN does not clear the bar | D minus B, precision at k pre-shift: -13.2 pts (-15.6 pts to -10.2 pts), B higher, outside the noise band. Rejected only if D - B, precision at k pooled pre-shift, is at least 5 points and its 95% interval excludes zero. |
| **H3.** Simpler arms degrade less after the regime shift | Not separable | Relative fall in mean per-step PR-AUC: A fell 89.0%; B fell 85.5%; D fell 92.6%. Differences in fall, positive where the more complex arm fell more: B minus A -3.5 pts (-7.3 pts to +2.8 pts), within the noise band; D minus B +7.1 pts (+3.6 pts to +16.8 pts), outside the noise band; D minus A +3.6 pts (-1.5 pts to +15.4 pts), within the noise band. Supported needs all three above zero. |
| **H4.** The graph-feature advantage widens as labels get scarcer | Not separable | B minus A, precision at k pre-shift: at 5% of training labels, +1.1 pts (-0.1 pts to +1.6 pts), within the noise band; at 100%, +1.8 pts (+0.6 pts to +3.2 pts), B higher, outside the noise band. Change from 100% to 5%, positive if the advantage widened: -0.7 pts (-2.9 pts to +0.2 pts), within the noise band. Alongside: the GNN fell further behind A as labels shrank, by -3.6 pts (-6.0 pts to -1.3 pts), outside the noise band. |

Outcomes follow the rules fixed in `change_log.md` before Arm D or any label budget ran. Source: `results/evaluation-phase-3.json`, `results/label-budget-curve.json`.

![Label-budget curve](site/charts/label-budget-curve.svg)
<!-- end generated:hypotheses -->

### Queue size and the operating point

The headline uses one queue size, k. This shows precision and recall either side of it, so that the result does not rest on the choice of k.

<!-- generated:queue-volume by 00-build/render_readme.py from results/; do not edit by hand -->
| Arm, period | 50 per step | k = 102 per step, pre-committed | 200 per step | 500 per step |
|---|---|---|---|---|
| A, before the shift | 90.5% / 39.6% | 75.4% / 67.3% | 50.3% / 88.1% | 21.9% / 95.6% |
| B, before the shift | 91.2% / 39.9% | 77.2% / 68.9% | 50.9% / 89.2% | 22.0% / 96.3% |
| D, before the shift | 81.2% / 35.6% | 64.0% / 57.1% | 47.2% / 82.7% | 21.6% / 94.3% |
| A, after the shift | 3.1% / 6.5% | 4.9% / 20.7% | 6.8% / 56.2% | 4.4% / 91.7% |
| B, after the shift | 8.6% / 17.8% | 10.9% / 46.2% | 9.2% / 76.3% | 4.4% / 90.5% |
| D, after the shift | 3.7% / 7.7% | 4.2% / 17.8% | 4.2% / 34.9% | 4.3% / 88.8% |

Each cell is precision / recall, pooled over the period, from seed-averaged scores. At the pre-committed k = 102 per step the queue holds 816 alerts before the shift (8 steps) and 714 alerts after the shift (7 steps).

**What this does not establish.** Which arm is better at any queue size other than k: the curve has no intervals, and arms are compared only at k = 102, on paired resamples (H2 to H4 above). Nor does it choose a queue size: k was fixed from the training and validation steps before any test step was read. The other sizes are round numbers for reading the table, picked after the curve was published, and decide nothing. Labelled transactions only; unlabelled is not licit. Every 10 alerts from 10 to 500 is in `results/evaluation-phase-3.json`.

![Precision and recall across queue sizes](site/charts/queue-volume-across-operating-points.svg)
<!-- end generated:queue-volume -->

### Evidence chains

For each transaction Arm B queues, the graph store builds a structural reason an investigator could check: its links, its two-hop neighbourhood, and the path to its highest-scoring neighbour. Only aggregates are published, because the dataset's licence rules out per-transaction outputs.

<!-- generated:evidence-chains by 00-build/render_readme.py from results/; do not edit by hand -->
| Before the shift | All queued | Queued and illicit | Queued and licit |
|---|---|---|---|
| Transactions queued by Arm B | 816 | 630 | 186 |
| With a chain: at least one same-step link | 100.0% | 100.0% | 100.0% |
| With a two-hop chain | 86.5% | 89.7% | 75.8% |
| Highest-scoring neighbour also in Arm A's queue for its step | 4.5% | 4.6% | 4.3% |
| Also queued by Arm A, without graph features | 83.1% | 93.2% | 48.9% |
| Median transactions within two hops | 9 | 10 | 7 |

Every chain is built with `graph/queries/`, and all 8,950 facts in them were recomputed in SQL from the columnar store; none disagreed. 83.1% of the queue would have been queued by Arm A without any graph feature, so for most queued transactions the chain is context rather than the reason they were queued. A chain can never cite a counterparty whose label was known at scoring time: edges never cross time steps, and there are no links from a queued transaction to steps 1 to 34. On payments data the strongest evidence is often a link to a confirmed bad account; this dataset cannot show one.

**Arm D cannot produce a chain.** Across the 1,530 transactions Arm D queued in both periods, its score depends on a median of 5 transactions within two hops, through learned weights. The traversal can list them but not say which mattered, and a post-hoc explainer would add an approximation, not a fact about the graph.

Whether a chain is true and reaches the queue line is checked by rule; whether it is actionable by an investigator is a judgement. A seeded sample of 30 chains from the pre-shift queue is scored by the author in `data/store/runs/evidence-chain-review.csv`, outside git because the chains name transactions; the scores are saved without them in [`05-evals-and-guardrails/evidence-chain-scores.csv`](05-evals-and-guardrails/evidence-chain-scores.csv). All 30 scored: 18 actionable, the one judgement; on the two checks, 30 true and 13 sufficient; 13 all three. True and sufficient were filled by rule from the chain text. Actionable was drafted by Claude Opus 5.5 from the same prompt and blind sheet as the two models, then finalised by the author after both models' replies had been seen; the author changed some drafted answers, and how many was not recorded. Two language models, GPT-6 and Claude Sonnet 5.5, given the same rubric and definitions, plus a background paragraph on k, scored the same chains blind: each scored a sheet holding only the chain text, in a fresh chat with memory off, so neither saw the author's answers or the other model's. A peer, a person who had seen no scorer's answers, filled in the same blind sheet by hand, from the same definitions and background paragraph, with the output instructions written for a person. On actionable, the one judgement, the same answer came from the author and GPT-6 on 17 of 30, the author and Claude Sonnet 5.5 on 25 of 30, the author and the peer on 29 of 30, GPT-6 and Claude Sonnet 5.5 on 14 of 30, GPT-6 and the peer on 18 of 30 and Claude Sonnet 5.5 and the peer on 26 of 30. A pair is independent when neither scorer saw the other's answers before fixing their own. The author's actionable answers were finalised after both models' replies had been seen, so the author's agreement with either model is not independent. Corrected for chance with Cohen's kappa, where 0 is what chance alone would give and 1 is full agreement, actionable agreement was -0.03 for the author and GPT-6, 0.68 for the author and Claude Sonnet 5.5, 0.93 for the author and the peer, 0.04 for GPT-6 and Claude Sonnet 5.5, 0.10 for GPT-6 and the peer and 0.74 for Claude Sonnet 5.5 and the peer. Every pair with GPT-6 is at or below 0.20, slight agreement on Landis and Koch's scale: GPT-6 answered yes to actionable on 27 of 30 chains, so its raw agreement with the others is close to what chance would give. On true and sufficient, which the chain template decides, GPT-6 matched the author on 30 and 30 of 30, Claude Sonnet 5.5 matched the author on 30 and 30 of 30 and the peer matched the author on 30 and 30 of 30. The author's draft and one second scorer are both Claude models, so agreement between them may reflect a shared model family as much as shared judgement. Kappa on so few chains is imprecise and is given here without an interval, so this suggests whether the chains would serve an investigator; it does not demonstrate it. Source: `results/evidence-chain-review.json`.
<!-- end generated:evidence-chains -->

### Drift detection, Phase 5a

Every arm collapsed after the shift, and nothing watched for it. Phase 5a adds a detector that needs no labels, because in production labels arrive too late to raise the alarm. It compares each step's local features, each arm's scores and each transaction's degree with the validation steps, and treats label rate as a check, never a trigger. The signals, windows, thresholds, combining rule and success criteria were fixed in [`01-the-bet/pre-registration-phase-5.md`](01-the-bet/pre-registration-phase-5.md), tagged `prereg-phase5-v1`, before any detector code existed.

<!-- generated:drift by 00-build/render_readme.py from results/; do not edit by hand -->
| Signal | Detection lag after step 43 | Lag, stability range | False alarms, steps 35 to 42 | False-alarm rate, stability range |
|---|---|---|---|---|
| Local features, stability index | not detected by step 49 | not detected | 1 of 8 (12.5%) | 12.5% to 25.0% |
| Arm A's scores, Kolmogorov-Smirnov | 6 steps, at step 49 | 2 steps to not detected | 3 of 8 (37.5%) | 37.5% to 62.5% |
| Arm B's scores, Kolmogorov-Smirnov | 0 steps, at step 43 | 0 steps | 3 of 8 (37.5%) | 37.5% to 50.0% |
| Node degree, Kolmogorov-Smirnov | 3 steps, at step 46 | 0 steps to not detected | 0 of 8 (0.0%) | 0.0% |
| Label rate, labelled check only | 0 steps, at step 43 | 0 steps | 6 of 8 (75.0%) | 75.0% to 87.5% |
| **Combined rule, Arm A** | not detected by step 49 | 3 steps to not detected | 1 of 8 (12.5%) | 12.5% to 25.0% |
| **Combined rule, Arm B** | not detected by step 49 | 0 steps to not detected | 1 of 8 (12.5%) | 12.5% to 25.0% |

Each combined rule fires when at least 2 of its three families fire at the same step; label rate is never part of it. Arm A's combined rule (local features, Arm A's scores, node degree) fails on lag; the result on false alarms is fragile, because its stability range crosses the bar. Arm B's combined rule (local features, Arm B's scores, node degree) fails on lag; the result on lag and false alarms is fragile, because its stability range crosses the bar.

**Read together.** A signal that fires at every step has no lag at all and raises an alarm at every stable step, and is useless, so neither column means anything alone. Each lag is one observed count from one event. The stability ranges come from 1,000 resamples of the transactions within each step, the reference window included: they show how much the result moves when the transactions are resampled, not how the detector would do on another shift. Intervals call differences only, because zero is the ideal for a lag or a false-alarm rate on its own.

**Differences outside the noise band**, of 9 pre-registered pairs, each on the same resamples: Arm B's scores minus Arm A's scores: lag -6 steps (-7.0 to -2.0), Arm B's scores fires earlier, outside the noise band; Arm A's combined rule minus label rate: lag +7 steps (+3.0 to +7.0, a not-detected lag counted as 7), label rate fires earlier, outside the noise band; Arm A's combined rule minus Arm A's scores: false-alarm rate -25.0 pts (-50.0 pts to -12.5 pts), Arm A's combined rule raises fewer false alarms, outside the noise band; Arm A's combined rule minus node degree: false-alarm rate +12.5 pts (+12.5 pts to +25.0 pts), node degree raises fewer false alarms, outside the noise band; Arm B's combined rule minus Arm B's scores: false-alarm rate -25.0 pts (-37.5 pts to -12.5 pts), Arm B's combined rule raises fewer false alarms, outside the noise band; Arm B's combined rule minus node degree: false-alarm rate +12.5 pts (+12.5 pts to +25.0 pts), node degree raises fewer false alarms, outside the noise band; Arm A's combined rule minus label rate: false-alarm rate -62.5 pts (-75.0 pts to -50.0 pts), Arm A's combined rule raises fewer false alarms, outside the noise band; Arm B's combined rule minus label rate: false-alarm rate -62.5 pts (-75.0 pts to -50.0 pts), Arm B's combined rule raises fewer false alarms, outside the noise band. Every other difference is within the noise band.

**The pre-registered expectation was wrong.** It read: "The score signals fire first, within two steps of the shift, and the feature block fires later or not at all. Wrong if the feature block fires first, or no unlabelled signal fires before label rate does." It was wrong because label rate fired at step 43 and the earliest unlabelled signal fired at the same step, not before. The first half held: a score signal fired within two steps of the shift, and before the feature block.

**Read that verdict with care.** Label rate fired at step 43, but it also fired at 6 of the 8 stable steps, including every step from 39 to 42, so it is weak evidence that label rate noticed the shift. Arm B's scores differed from the validation steps by 0.159 at step 43, but by 0.209 at step 37 and 0.170 at step 39, before the shift, so that alarm does not stand out from its false alarms. The pre-registered verdict is unchanged.

**What this does not establish.** How the detector would do on another shift, or on gradual drift; the shift at step 43 was abrupt, and the shift point, the arms' collapse and the label counts per step were known before the detector was pre-registered. Label rate has no delay in this dataset, which flatters it against the unlabelled signals. The thresholds are fixed by convention and judgement, not fitted, so a tuned detector might do better or worse. This is a cryptocurrency transaction graph, not payments data. Source: `results/drift-detection.json`.
<!-- end generated:drift -->

---

## Deliverables at a glance

| # | Deliverable | Phase | Status | File |
|---|---|---|---|---|
| 1 | Pre-registration, tagged and hash-enforced | 1 | Done | [`01-the-bet/pre-registration.md`](01-the-bet/pre-registration.md) |
| 2 | Loader and schema contract | 1 | Done | `loaders/` |
| 3 | Thin end-to-end slice | 1 | Done | `00-build/` |
| 4 | Arm A, <!-- value:arm-a-features -->93<!-- end value --> local features, time step excluded | 2 | Done | `00-build/` |
| 5 | Arm B, traversal queries | 2 | Done | [`graph/queries/`](graph/queries/) |
| 6 | Leakage tests | 2 | Done | `00-build/leakage_gate.py`, `tests/` |
| 7 | Arm D, GraphSAGE | 3 | Done | `00-build/` |
| 8 | Label-budget curve | 3 | Done | `results/` |
| 9 | Cost per true positive | 3 | Done, modelled; build days accepted, with the author's production estimates | `03-the-margin/` |
| 10 | Decision matrix | 4 | Done, generated; accepted on 2026-12-09 | this README |
| 11 | Evidence chains | 4 | Done; review sample scored | `results/evidence-chains.json` |
| 12 | Entity resolution note | 4 | Accepted | [`docs/entity-resolution.md`](docs/entity-resolution.md) |
| 13 | Governance and sovereignty note | 4 | Accepted | [`06-governance/governance-and-sovereignty.md`](06-governance/governance-and-sovereignty.md) |
| 14 | Decision log | 4 | Accepted | [`07-decision-log/decision-log.md`](07-decision-log/decision-log.md) |
| 15 | Engine comparison appendix | 4 | Done | [`docs/engine-comparison.md`](docs/engine-comparison.md) |
| 16 | Static charts | 4 | Done | [`site/charts/`](site/charts/) |
| 17 | Failure taxonomy, gate policy and coverage matrix | All | Accepted | [`05-evals-and-guardrails/`](05-evals-and-guardrails/) |
| 18 | Judge calibration for the evidence-chain review | 4 | Accepted; scored by the author, two models and a peer, with chance-corrected agreement | [`05-evals-and-guardrails/judge-calibration.md`](05-evals-and-guardrails/judge-calibration.md) |
| 19 | Phase 4 ship-or-hold memo | 4 | Accepted; Phase 4 signed off by the author on 2026-12-10, after the rerun from the Gate 2 fix reproduced the results | [`05-evals-and-guardrails/ship-hold-memo.md`](05-evals-and-guardrails/ship-hold-memo.md) |
| 20 | Business case, kill criteria and OKRs | All | Accepted | [`02-the-decision/`](02-the-decision/) |
| 21 | Team charter | All | Accepted | [`docs/team-charter.md`](docs/team-charter.md) |
| 22 | Readers, positioning and messaging, as an exercise | After 4 | Accepted | [`08-go-to-market/`](08-go-to-market/) |
| 23 | Phase 5a pre-registration, tagged and hash-enforced | 5a | Done; tagged `prereg-phase5-v1` before any detector code existed | [`01-the-bet/pre-registration-phase-5.md`](01-the-bet/pre-registration-phase-5.md) |
| 24 | Drift detector and its evaluation | 5a | Done; result under [Drift detection](#drift-detection-phase-5a) | `00-build/drift_detection.py`, `results/drift-detection.json` |
| 25 | Static results explorer | 5a | Done; one self-contained page with `results/` embedded unchanged, published on GitHub Pages | [the explorer](https://igoko-consulting.github.io/graph-risk-evals/explorer.html); source [`site/explorer.html`](site/explorer.html) |

---

## Limitations

Separated deliberately into three categories.

<!-- generated:limitations by 00-build/render_readme.py from results/; do not edit by hand -->
**What this demonstrates.**

- On this dataset, before the regime shift, adding graph features to a tuned local-feature model changed precision at k by +1.8 pts (+0.6 pts to +3.2 pts), B higher, outside the noise band.
- A two-layer GraphSAGE on the same local features, against graph features: D minus B -13.2 pts (-15.6 pts to -10.2 pts), B higher, outside the noise band. Against the local-feature model alone: D minus A -11.4 pts (-13.5 pts to -8.6 pts), A higher, outside the noise band.
- After the regime shift at step 43, mean per-step PR-AUC fell by 89.0% for A, 85.5% for B, 92.6% for D. Only D's fall beyond B's is outside the noise band; the other differences are not separable (H3).
- No feature moved by more than 1e-12 under the future-edge, label-shuffle or own-label tests (`results/leakage-tests.json`).

**What this suggests.**

- H1, whether hand-built graph features capture most of the available lift: supported, but only by construction, because B beat D in every resample. It says nothing about how much a stronger GNN might add.
- Compute is less than 0.1% of modelled cost per true positive for every arm. Analyst time dominates, so alert quality matters more than compute. Neither term includes the cost of building an arm.
- H4, whether the graph-feature advantage widens as labels get scarcer: not separable. Validation labels were kept in full at every budget, so small-budget results are somewhat optimistic. A's precision at k was 75.6% at 5% of training labels and 75.4% at 100%.
<!-- end generated:limitations -->

**What this cannot establish.**

- **Anything about payments.** The nodes are cryptocurrency transactions with anonymised features. There are no accounts, devices, addresses or opening dates. Shared-attribute degree, beneficiary fan-in and cluster formation speed, which a payments fraud system would use, cannot be computed here.
- **Anything about real-time performance.** The dataset is static and small. Ingest throughput, concurrency and freshness are not testable and no claim is made about them.
- **Production economics at scale.** The cost model is modelled, not measured, and dominated by an assumed analyst cost per alert with a stated sensitivity range.
- **Generalisation from one dataset.** One graph, one regime shift, one label distribution.
- **How the drift detector would do on another shift.** It is evaluated on the one known shift, which was abrupt, and which was known, with its effect on every arm, before the detector was pre-registered.
- **Whether a different GNN would close the gap.** Arm D is one architecture with one search space, fixed before any result and given the same trial count as the tree models. A deeper model, other aggregators or the <!-- value:aggregate-features -->72<!-- end value --> aggregate features as input are not tested.
- **What the graph store itself contributed.** Arm B adds the dataset's <!-- value:aggregate-features -->72<!-- end value --> supplied aggregates as well as <!-- value:graph-query-features -->8<!-- end value --> features from graph queries, and no run separates the two. The same workloads gave the same outputs in the columnar store, <!-- value:engine-ratio-min -->2.4<!-- end value --> to <!-- value:engine-ratio-max -->42.4<!-- end value --> times faster ([engine comparison](docs/engine-comparison.md)), so nothing here shows that a graph store is needed.
- **That the Phase 5a pre-registration came first.** It was tagged before any detector code existed, but the tag reached GitHub on 2026-12-29, after the result, so the order rests on this repository's own history.
- **What a longer project would test.** This was a two-day discovery sprint. A second dataset, other model families, adversarial behaviour and the unsupervised arm are untested, and the [Phase 5 plan](#planned-extension-phase-5) names what would come next.
- **Whether the evidence chains help an investigator.** Their facts are checked by code, and whether a chain is true and reaches the queue line is checked by rule. Whether it is actionable by an investigator is a judgement. The review sample is scored by the author, two models and a peer; the author's answers were drafted by a model and finalised after both models' replies had been seen, so the author's agreement with the models is not independent. Their agreement on actionable is under Evidence chains, raw and on a small sample, so it suggests at most.

**Prior work.** The headline comparison on this dataset has been published: Weber, M. et al. (2019), *Anti-Money Laundering in Bitcoin: Experimenting with Graph Convolutional Networks for Financial Forensics*, KDD Workshop on Anomaly Detection in Finance. A random forest on the full feature set outperformed a two-layer graph convolutional network, and performance collapsed after the regime shift. The same paper scores local features alone beside all features and finds that the neighbour aggregates help, so neither comparison is new here. Lorenz, J. et al. (2020), *Machine learning methods to detect money laundering in the Bitcoin blockchain in the presence of label scarcity* (arXiv 2005.14635), had already studied scarce labels on this dataset, with active learning. This lab adds a fixed alert budget, a paired bootstrap interval beside every difference, modelled cost per true positive, the same documented tuning protocol for every arm, and leakage tests that gate the results.

---

## Other graph use cases, deliberately not built

Named so the scope is visible rather than implied.

| Use case | Why not here |
|---|---|
| Entity resolution and Customer 360 | The layer beneath every fraud graph. Not demonstrable on this data, which has no entities to resolve. See [`docs/entity-resolution.md`](docs/entity-resolution.md) |
| Knowledge graphs and GraphRAG | Different architecture, different problem |
| Recommendation engines | A legitimate graph use case, off-topic here |
| Multi-tier supply chain | Same, and a different domain |
| Cybersecurity and dependency mapping | Same |
| Access control reachability | Same |

---

## A production reference design, not built here

Where graph signals would sit in a payments risk stack, and why each part is there. It is a design, not a result: it is not any company's system, and nothing in it is tested on payments data here. It shows what the lab's offline pieces would plug into.

_Reasoning from practice, drafted by a build session on 2026-12-11 and accepted by the author on 2026-12-29. Revised on 2026-12-31 after an independent model review: labels now feed the graph features, confirmed merges reach the graph store, and the decision service can decline or stop a payment on its own. The author accepted the revision the same day. It is not a finding from this dataset, and it cites no source._

![A reference graph risk design for payments: sources, identity resolution, a time-versioned graph store, graph features and models, an evaluation harness, and the decision, case and label loop](docs/img/reference-graph-risk-design.svg)

Colours show the kind of work: rule-based code, a model, a person deciding, or a store. Every arrow names the data that moves, and the italic line in each box says why it is there.

**What the lab built of it, offline, on a cryptocurrency graph.**

- **4, the graph store:** one graph per time step, rather than a store that versions each link.
- **5, rung 3 graph features:** structural features and neighbours' scores, as traversal queries in [`graph/queries/`](graph/queries/). The design's device and beneficiary features need data this dataset does not have. Hop distance to a confirmed bad actor was removed in review, because here it could only read labels from the step it scored ([`docs/prd-review.md`](docs/prd-review.md)).
- **6, graph models:** a GNN only, Arm D. Graph algorithms proper, rung 4, were deferred.
- **7, the evaluation harness:** time-aware splits, leakage tests that gate every result built on features, precision at a fixed alert budget and modelled cost per true positive, reported before and after the regime shift. Drift monitoring is built offline, as [Phase 5a](#drift-detection-phase-5a): a detector on unlabelled signals, evaluated against the one known shift.
- **Everything else is design only.** There is no identity resolution, since the data has no entities to resolve ([`docs/entity-resolution.md`](docs/entity-resolution.md)), and no feature store, decision service, off switch, case management, audit log or label loop. The [evidence chains](#evidence-chains) are the kind of evidence case management would show; the case tool itself is not built.

**The design choices, and the case against each.**

- **Time is a first-class dimension (1, 4, 5, 8, 14).** Every record, link, feature and label carries when it became known, so a backtest sees the world live scoring will. That matters most where confirmed labels feed a graph feature, such as hop distance to a bad actor. *Case against:* versioning costs storage and query time, and a team under pressure will want the latest state only.
- **Cheapest rung first (5, 6).** Rule-based graph features go in before graph algorithms or GNNs. Each is a fact an investigator can check, and together they set the bar a GNN must beat, which is the comparison this lab runs on one dataset. *Case against:* hand-built features miss patterns nobody has named yet. That is a GNN's real case, and it needs labels that may not exist.
- **Graph outputs are features, not decisions (6, 8, 9).** Scores feed the risk models other teams already own, so there is one decision point and one explanation path. *Case against:* the graph work's impact is harder to attribute, so the harness has to measure lift inside those models.
- **The threshold belongs to the business (10).** The decision service applies an operating point set by risk appetite and review capacity, so queue size is a dial changed without retraining. Clear-cut fraud is declined without waiting for a person, and a possible sanctions match stops the payment until a person clears it, whatever the score. *Case against:* one more service to run, and added latency; and an automatic decline has no investigator to catch a mistake, so a customer needs a way to challenge it.
- **People own what is hard to undo (3, 11, 12).** Risky merges, account blocks, freezes and regulatory reports go to a named person, who sees facts rather than a bare score. A merge is stored so that it can be reversed, but the harm done to a customer in the meantime cannot. *Case against:* review caps throughput, which is why capacity sets the operating point.
- **Evaluation gates every release (7, 14).** Time-aware backtests, leakage tests and lift at review capacity, not AUC alone. *Case against:* labels arrive late and are biased towards what was already caught, so a small random review sample is needed to see what the system misses.

**Decisions it leaves open.**

- **Batch or real-time graph updates.** Real time catches fast-forming rings at payment time, but costs more and is harder to keep correct as of each moment. Batch for cases is the cheaper start.
- **A graph store or graph features in a warehouse.** A graph store makes multi-hop queries natural; a warehouse keeps one platform. On this lab's small graph the columnar store was faster on every workload, by <!-- value:engine-ratio-min -->2.4<!-- end value --> to <!-- value:engine-ratio-max -->42.4<!-- end value --> times ([engine comparison](docs/engine-comparison.md)), so the case for a graph store rests on easier queries, not speed.
- **One graph or one per region.** Data residency rules may stop joins across jurisdictions, which is where cross-border rings live.
- **How much to spend on unbiased labels.** A random review sample costs analyst hours that catch nothing directly, but without it nobody can measure what the system misses.

---

## Planned extension, Phase 5

**Phase 5a, monitoring, comes first.** [PRD v3](prds/prd-v3.md) puts a drift detector and a static results explorer ahead of the actor-level extension, because the largest open gap was that nothing watched for the regime shift. The detector is under [Drift detection](#drift-detection-phase-5a).

An actor-level extension of the same dataset adds wallet-address nodes with their own features, plus real address-to-address, address-to-transaction and transaction-to-address edge sets. That gives **entity nodes rather than transaction nodes**, actor-to-actor edges, the shape a mule network takes in payments, here between Bitcoin wallet addresses, and a genuinely heterogeneous graph.

Datasets sit behind a loader interface from the first commit, so this is additive rather than a rebuild. Three things to settle before adopting it: the compute budget at a far larger edge count, overlap between its added structural features and those computed here, and the prior work already published on it. Its size is set out in the [PRD](prds/prd-v3.md); this page quotes only figures from `results/`.

---

## Running it

```bash
make all
```

One command on a clean clone. Pinned versions, laptop CPU. Datasets are fetched by script and never committed. Needs [uv](https://docs.astral.sh/uv/) or Python 3.13; see `00-build/NOTES.md`.

To rebuild only the results explorer from `results/`, without the data or the full run:

```bash
make explorer
```

Open `site/explorer.html` from a clone in any browser; it needs no server and loads nothing from the network. The same page, as `make explorer` builds it and as committed, is published at [igoko-consulting.github.io/graph-risk-evals/explorer.html](https://igoko-consulting.github.io/graph-risk-evals/explorer.html); it makes no network calls when viewed. `.github/workflows/publish-explorer.yml` publishes `site/` on each push to `main` that changes it, and does nothing else.

<!-- generated:runtime by 00-build/render_readme.py from results/; do not edit by hand -->
The last clean-clone run of `make all` took 7.9 hours on an Apple M3 Pro with 6 performance cores, against the specification's target of 30 minutes. The target gave way to full tuning: every arm is tuned in full at every label budget, and that stage dominates. The figure includes install and download, which depend on the network. Source: `results/pipeline-runtime.json`.
<!-- end generated:runtime -->

---

## Repo structure

```
00-build/                 pipeline: loaders, features, arms, evaluation
01-the-bet/               pre-registrations, hypotheses, kill criteria
02-the-decision/          the ladder, build-vs-buy, business case, OKRs
03-the-margin/            cost model, assumptions, sensitivity
04-the-data/              dataset notes, labels, leakage tests
05-evals-and-guardrails/  eval stack, gates, failure taxonomy, review queue
06-governance/            controls, data protection, sovereignty
07-decision-log/          anonymised production decisions, mapped to rungs
08-go-to-market/          readers, positioning and messaging, as an exercise
graph/queries/            traversal queries for Arm B features
graph/sql/                the same workloads in SQL, for the engine comparison
results/                  JSON. every result on this page comes from here
site/charts/              static charts, written by code from results/
site/explorer.html        results explorer: one page, results/ embedded unchanged
site/index.html           sends the GitHub Pages root address to explorer.html
.github/workflows/        publishes site/ to GitHub Pages; runs no pipeline and no checks
prds/                     versioned PRDs, never overwritten
docs/                     review disposition, team charter, notes, diagrams
```

---

## Related work in this portfolio

Conventions, eval structure, strategy framing and roadmap format are carried across rather than reinvented: [`ai-evals`](https://github.com/igoko-consulting/ai-evals), [`my-AI-product-strategy`](https://github.com/igoko-consulting/my-AI-product-strategy), [`juno-pm`](https://github.com/igoko-consulting/juno-pm), [`pm-os-agent`](https://github.com/igoko-consulting/pm-os-agent), [`product-leadership`](https://github.com/igoko-consulting/product-leadership), [`roamly-gtm-strategy`](https://github.com/igoko-consulting/roamly-gtm-strategy).

---

## Appendix: critical user journeys

The journeys the specification was written for, with their priority. Each is also scored with RICE in the [PRD](prds/prd-v3.md#critical-user-journeys). The scores are the author's own estimates, with no second scorer, so they stay there rather than on this page, which quotes only figures from `results/`. In a team they would be scored with engineering and analytics present.

| ID | Theme | User story | Priority |
|---|---|---|---|
| 1 | Honesty | As a reviewer, I want the hypothesis tagged and hash-enforced before results, so that I can trust it was not written backwards | Must |
| 2 | Comparability | As an engineer, I want a baseline that excludes neighbour aggregates, so that graph lift is actually isolated | Must |
| 3 | Evidence | As an engineer, I want confidence intervals on every difference, so that small gaps are not reported as wins | Must |
| 4 | Economics | As a product leader, I want cost per true positive, so that performance is never reported alone | Must |
| 5 | Labels | As a fraud lead, I want to see how each arm behaves as labels get scarcer, because that is my actual condition | Must |
| 6 | Method | As a practitioner, I want the ladder stated and each rung measured, so that I can reuse the decision rule | Must |
| 7 | Decision | As a product leader, I want a matrix mapping finding to decision, so that the result tells me what to do | Must |
| 8 | Explainability | As an investigator, I want a structural reason per flag, so that I can act on it or dismiss it | Should |
| 9 | Durability | As a reviewer, I want to clone and run it in one command, so that I can verify rather than trust | Should |
| 10 | Honesty | As a reader, I want demonstrated, suggested and unestablished separated, so that I know what the result supports | Must |
| 11 | Governance | As a compliance lead, I want data handling and sovereignty addressed, so that I can see the design anticipated them | Should |

---

MIT licensed. Datasets are not redistributed; see `04-the-data/` for sources and terms.
