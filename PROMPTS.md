# Prompts and model replies

Prompts given to models during this project, with the replies verbatim.

## PRD review, cross-model

Two independent reviews of `prds/prd-v1.md`, run before the repository existed. Each was a fresh chat with the prompt below and `prds/prd-v1.md` attached, and no follow-up. What was acted on, and why, is in [`docs/prd-review.md`](docs/prd-review.md).

- **Model A:** GPT-6.
- **Model B:** Claude Opus 5.5.

The prompt is copied from [`docs/prd-review-prompt.md`](docs/prd-review-prompt.md), less two phrases about the author, removed from both on 2027-01-01 where marked. The replies are as copied from each chat, unedited. Copying dropped the chat apps' headings and table formatting, so some lines run together when this page is rendered; the raw file keeps every line.

### The prompt

You are reviewing a PRD for a public, personal engineering lab. I want it challenged, not improved politely.

**Assume the premise is sound.** The author is a senior product leader with production experience in fraud and payments, graph databases and data platforms, but no graph machine learning. The repo exists to close that gap honestly and to test when graph methods stop paying for themselves. Do not spend the review questioning whether the project should exist.

**Hard constraints. A recommendation that breaks one of these is not useful.**

- One person, roughly five days of focused work [phrase removed for privacy].
- Public repository, public data only, no employer data.
- Static: no server, no hosting cost, no API keys at view time.
- Runs on a laptop CPU.
- The deliverable is an argument with evidence, not a product.

**Do two separate passes in one reply.**

**Pass 1: as a sceptical CPTO.** You are deciding whether this is worth the author's week, and whether it would change your view of them [phrase removed for privacy].

**Pass 2: as a staff engineer who runs graph and ML systems in production.** You are deciding whether the method is sound and whether the results would survive your scrutiny.

**For each pass, give me exactly this:**

1. **The five most serious problems, ranked.** For each: what is wrong, what it would cost if unaddressed, and the smallest change that fixes it. Not a list of everything that could be better.
2. **What you would cut.** Name at least two things in the PRD that should be removed or deferred, and say what the author gains by cutting them. You must name something; "nothing" is not an acceptable answer.
3. **The one claim most likely to be attacked**, and how you would attack it.
4. **What would make you reject this outright** as evidence of the author's judgement.
5. **What is already good enough and should not be touched.** Be specific, because the author will otherwise over-revise.

**Rules for your answer.**

- Rank by consequence, not by how easy the issue is to spot.
- Do not suggest anything that needs more than half a day unless it replaces something already in scope.
- Do not propose additional datasets, frameworks, infrastructure or features unless you are cutting something to pay for them.
- If the pre-registration, the kill criteria or the equal-tuning requirement are weak, say so first. They carry the repo's credibility.
- Be concrete about numbers. If an operating point, a threshold or a cost assumption is arbitrary, say what it should be instead and why.
- If you think the honest answer is that the result will be uninteresting, say that plainly and say what would make it interesting.

End with a single line: **ship as specified, ship with the changes above, or do not ship.**

---

### Model A reply: GPT-6

PRD Review: graph-risk-evals

Document reviewed: PRD v1, 19 November 2026
Review basis: The attached PRD, assessed against the stated five-day constraint and the intended purpose of a public engineering lab.

My overall assessment: the premise is strong, the product judgement is visible, but the PRD currently describes a substantially larger experiment than the author can credibly execute in five days. More importantly, several methodological decisions that determine whether the results are trustworthy remain unresolved.

There is a potentially excellent portfolio piece here. It could demonstrate something more valuable than familiarity with graph ML: the judgement to know when an expensive technical capability is warranted, when it isn’t, and how to establish that with evidence.

But the current PRD risks demonstrating the opposite: an experienced product leader who understands the commercial question but has not yet sufficiently constrained the experiment needed to answer it.

⸻

PASS 1 — Sceptical CPTO

My perspective: I’m considering whether to invest a week of this person’s time and whether the finished work would materially strengthen my assessment of them for a Principal Product Manager or equivalent senior product leadership position in regulated fintech.

1. The five most serious problems, ranked

1. The pre-registration isn’t sufficiently falsifiable

What is wrong

The document makes a good commitment to pre-registration, but the hypotheses are not yet sufficiently precise to prevent interpretation after seeing the results.

H1:

Graph-derived features added to a tuned gradient-boosted baseline will capture the majority of the available detection lift.

What constitutes the majority?

H2:

A graph neural network will not beat that arm by enough to justify its modelled cost per decision at a sub-one-percent take rate.

What constitutes enough?

The document then introduces a five-percentage-point precision improvement as the threshold for rejecting H2.

That’s an enormous improvement in a fraud detection context, and there is no rationale for selecting it.

More importantly, the five-point threshold is not necessarily aligned with the commercial value of the improvement.

H3 predicts that simpler models degrade less after a regime shift. There is no numerical definition of less.

The kill criteria also need tightening. “Within the noise band” is not operationally defined.

What it costs if unaddressed

This is the central credibility problem.

A technically competent reviewer can reasonably conclude that the author has designed hypotheses that are easy to reinterpret after observing the results.

That undermines the entire proposition of an honest public experiment.

It also weakens the strongest potential hiring signal: intellectual honesty.

Smallest change

Spend two hours resolving the pre-registration.

Define:

* H1: What percentage of the incremental lift does Arm B capture relative to Arm D?
* H2: What minimum improvement would justify the additional complexity?
* H3: What numerical difference constitutes materially lower degradation?
* Statistical uncertainty: What constitutes evidence of a meaningful difference?
* Kill criteria: What exact conditions prevent an arm from proceeding?

I would replace the arbitrary five-percentage-point threshold with a commercially interpretable minimum detectable improvement.

For example, define the improvement in terms of additional confirmed illicit entities detected within the same fixed review capacity.

If the experiment cannot support that level of precision, explicitly acknowledge it.

My verdict: Do not generate the first result until this is resolved.

⸻

2. Five days is not credible against the current scope

What is wrong

The PRD describes several distinct projects:

1. A reproducible graph ML experiment.
2. A comparative database benchmarking exercise.
3. An explainability and evidence-chain evaluation.
4. A static interactive front end.
5. A governance and regulatory documentation package.
6. A production decision log.
7. A cost-modelling exercise.

Each is reasonable independently.

Together, they are not a five-day project for someone learning graph ML.

The particularly concerning part is that the requirements classify many of these as P0.

The static front end is P1, but the query-shape comparison and evidence-chain requirements are P0.

Even the five-day estimate doesn’t appear explicitly in the PRD as a delivery constraint.

What it costs if unaddressed

The likely outcome is a collection of partially implemented experiments, weak documentation and a polished front end.

That would be worse than a smaller, completed experiment.

For a Principal PM candidate, I care about the ability to make difficult prioritisation decisions, not the ability to accumulate impressive-sounding deliverables.

Smallest change

Make the first release answer one question:

When does adding graph-derived information justify its additional operational and economic cost in financial crime detection?

Keep:

* Tuned tabular baseline.
* Graph-derived features.
* GNN comparison.
* Time-aware evaluation.
* Leakage checks.
* Modelled economics.
* A clear written conclusion.

Defer:

* Database engine benchmark.
* Interactive threshold explorer.
* Language-model-generated explanations.
* Governance documentation beyond a concise limitations and data-handling note.

The five-day constraint should be explicit in the PRD.

If an experiment takes longer than half a day and doesn’t directly strengthen the central argument, it doesn’t belong in v1.

⸻

3. The economics are not yet decision-grade

What is wrong

The PRD correctly recognises that detection lift without economics is insufficient.

However, the cost-per-decision metric is currently too weak to support the intended commercial argument.

The PRD proposes:

Modelled compute and storage per scored entity.

It also requires a sensitivity range of at least ±50%.

That is not enough.

The cost of a fraud detection decision isn’t simply infrastructure divided by the number of entities scored.

There are at least four relevant components:

* Compute and storage.
* Data preparation and graph maintenance.
* Model development and operational maintenance.
* Human investigation generated by false positives.

The last one is particularly important.

If the GNN generates more useful detections but also increases the review queue, the economics may be negative.

Conversely, if graph features improve precision at a fixed review capacity, they might create substantial value without significantly increasing infrastructure costs.

What it costs if unaddressed

The project risks producing a technically interesting comparison with an economically meaningless conclusion.

A CPTO or fraud director will ask:

“How does this change the economics of operating the detection function?”

The current PRD doesn’t adequately answer that.

Smallest change

Replace the headline metric with:

Incremental value per 1,000 reviewed decisions.

Use a transparent model with three components:

1. Additional illicit entities detected.
2. False-positive investigations avoided or introduced.
3. Incremental infrastructure and operating costs.

Make the assumptions explicit.

Do not pretend to know the actual economics of a production fraud operation from a public dataset.

Show sensitivity at low, central and high assumptions.

Importantly, distinguish measured model performance from modelled commercial value.

⸻

4. The project risks positioning the author as a graph ML enthusiast rather than a product leader

What is wrong

The PRD spends considerable space on technologies and architecture.

It has an escalation ladder, four experiment arms, a query-shape benchmark, a static front end and governance documentation.

But the actual decision rule is still underdeveloped.

The strongest statement in the PRD is:

The decision facing a product leader is not whether graphs can find rings. They can. It is whether the lift justifies the cost per decision, the label requirements and the loss of explainability.

That’s the project.

Yet the requirements don’t fully operationalise that decision.

For example, what would cause a product leader to choose:

* Tabular ML?
* Graph-derived features?
* A full graph ML architecture?

The answer should be a set of decision boundaries, not simply a ranking of four models.

What it costs if unaddressed

The project might demonstrate technical curiosity without demonstrating principal-level judgement.

For the role I’m hiring for, technical fluency is useful.

The ability to allocate investment between competing technical approaches is much more valuable.

Smallest change

Add one final decision matrix.

Finding	Product decision
Tabular performs comparably to graph features	Don’t introduce graph complexity
Graph features materially improve detection economics	Invest in graph-derived features
GNN provides additional material value	Investigate whether the additional operational burden is justified
All methods perform similarly	Don’t invest further based on this dataset

Include the evidence supporting each decision.

Make this the centrepiece of the README.

⸻

5. The dataset creates a significant credibility and transferability problem

What is wrong

The PRD is unusually honest about the dataset limitations.

That’s good.

But there is a risk that the central argument becomes:

“Graph methods work on a cryptocurrency transaction dataset.”

That isn’t necessarily interesting to a regulated payments business.

The author wants to demonstrate judgement in financial crime detection, particularly in payments and AML.

The dataset does not represent the full complexity of payment fraud.

The anonymised node features also make it difficult to establish whether the model has learned meaningful fraud behaviour or dataset-specific patterns.

What it costs if unaddressed

The work could be dismissed as an academic exercise with limited commercial relevance.

The risk is especially high if the conclusions are written as general statements about regulated fintech.

Smallest change

Don’t add another dataset to v1.

Instead, strengthen the limitations section.

Explicitly separate:

* What the experiment demonstrates.
* What it suggests.
* What it cannot establish.

In particular, distinguish cryptocurrency transaction-network detection from card fraud, account takeover, mule detection in payment systems and AML investigations.

The honest limitation is more impressive than pretending the dataset represents all these domains.

⸻

2. What I would cut

Three things.

A. The graph database versus columnar database benchmark.

This is an interesting architectural question, but it is a separate experiment.

It doesn’t directly answer whether graph-derived information improves fraud detection economics.

You risk spending valuable time benchmarking two database technologies without producing evidence that changes the main product decision.

Cut it from v1.

B. The language-model-generated explanation summaries.

The PRD proposes precomputed language-model summaries alongside evidence chains.

This introduces another model, another potential failure mode and another evaluation requirement.

It also creates unnecessary questions about how summaries are generated and validated.

The structured evidence chain is sufficient for the central argument.

Defer language-model summaries.

C. The interactive threshold explorer.

The threshold explorer is attractive, but static charts showing precision, recall and review volume across operating points would answer the same question.

The interactive interface adds implementation work without strengthening the underlying evidence.

Cut it.

What the author gains: time to make the experiment itself more rigorous.

⸻

3. The one claim most likely to be attacked

Organised fraud lives in the relationships between accounts, not in individual transactions, so per-transaction monitoring misses it by design.

This is too categorical.

It suggests that transaction-level monitoring is fundamentally incapable of identifying organised fraud.

That isn’t true.

Transaction-level models can incorporate historical aggregates, behavioural signals and other derived features that capture network effects indirectly.

Indeed, Arm A versus Arm B is intended to test precisely how much additional value graph-derived features provide.

I’d challenge the opening premise:

“If a properly engineered tabular model already captures most of the available relational signal, what exactly are we claiming graph technology adds?”

The project becomes more interesting if it acknowledges that graph representations are not automatically superior to appropriately engineered tabular features.

I’d reframe the claim as:

Organised fraud can be difficult to detect through transaction-level signals alone because relevant evidence may be distributed across connected accounts. This experiment tests whether explicitly representing those relationships adds measurable value beyond a properly tuned tabular baseline.

That’s considerably more defensible.

⸻

4. What would make me reject this outright as evidence of the author’s judgement

Three things would be disqualifying.

1. Changing the pre-registration after seeing results. Particularly if the operating point, success thresholds or hypotheses are adjusted to produce a more interesting conclusion.
2. Presenting modelled economics as measured economics. Or implying that a modelled cost per decision represents actual production operating costs.
3. Publishing a technically impressive result without acknowledging that the dataset cannot support the claimed generalisation.

There is another potential warning sign: publishing a polished interactive demonstration while the experimental methodology remains incomplete.

That would suggest the author optimises for presentation over evidence.

⸻

5. What is already good enough and should not be touched

There is quite a lot worth preserving.

The central question.

“When does a graph earn its cost?” is excellent.

It is commercially meaningful, technically interesting and appropriately constrained.

Keep it.

The commitment to publish a null result.

This is one of the strongest elements of the PRD. Don’t dilute it.

The equal-tuning principle.

The insistence that the baseline must receive comparable tuning attention is exactly right.

Don’t compromise it to save time.

The separation of production experience from experimental evidence.

The decision log and explicit statement that this is not production experience are important.

Preserve that distinction.

The static architecture.

Public data, no server, no hosting cost, no API keys at view time and laptop execution are excellent constraints.

They make the work independently verifiable.

The explicit exclusions.

No GraphRAG, no real-time claims, no production-readiness claims and no unnecessary regulatory mapping.

This is good product discipline.

The data sovereignty discussion.

This is arguably the most differentiated commercial insight in the PRD.

The tension between relational signal crossing jurisdictional boundaries and the restrictions on where data can be joined is genuinely relevant to cross-border payments.

Keep it, but don’t turn it into another major implementation workstream.

The escalation ladder.

The principle of only climbing to a more expensive method after establishing that the previous one has plateaued is exactly the right product philosophy.

Keep the organising principle.

⸻

PASS 2 — Staff Engineer, Graph and ML Systems

My perspective: I run graph and ML systems in production. I don’t care whether the README looks impressive. I care whether the experiment is technically valid, reproducible and capable of surviving scrutiny from someone who understands graph learning.

My overall assessment: the experimental design has the right instincts, but the current PRD leaves several methodological gaps that could invalidate the results.

1. The five most serious problems, ranked

1. Temporal leakage is substantially more complicated than the PRD suggests

What is wrong

The PRD says:

Training uses only time steps before the split point. An automated test fails the run if any feature draws on later data.

Good intention.

But temporal graph leakage isn’t just a matter of ensuring training rows have earlier timestamps.

Consider:

* A node exists before the training cutoff.
* It receives additional edges afterwards.
* Its degree, centrality or community membership changes.
* A graph feature is calculated using the complete graph.
* That feature is then used to score an earlier transaction.

You have leakage even though the transaction timestamp is correct.

This is particularly important for:

* Shared-attribute degree.
* Beneficiary fan-in.
* Cluster size.
* Community membership.
* Distance to confirmed bad actors.

The hop-distance feature has another issue: confirmed bad-actor labels may arrive after the transaction being scored.

Using those labels retrospectively introduces information that wasn’t available at decision time.

What it costs if unaddressed

The graph-feature arm could look substantially better than it really is.

A competent graph ML reviewer will immediately question whether graph features were constructed using information available at the time of scoring.

If the answer isn’t clear, the entire comparison becomes suspect.

Smallest change

Define a strict feature-availability contract.

For each evaluation time step:

* Construct the graph using only edges available at that time.
* Calculate features from that historical graph.
* Use only labels available by that time.
* Never allow future edges or future confirmations to influence historical features.

Add one automated test that inserts a future edge and verifies that earlier feature values do not change.

This is more valuable than several additional evaluation features.

⸻

2. Equal tuning budgets do not automatically produce a fair comparison

What is wrong

The PRD states:

Arm A is tuned with the same budget and the same search method as Arm D.

This sounds fair but isn’t necessarily fair.

A gradient-boosted tree and a GNN have fundamentally different hyperparameter spaces.

They have different sensitivities to:

* Learning rate.
* Model capacity.
* Regularisation.
* Training duration.
* Sampling.
* Neighbourhood depth.
* Embedding dimensions.
* Random initialisation.

Equal numbers of trials do not guarantee comparable optimisation.

The more fundamental issue is that the PRD hasn’t specified the tuning protocol.

Are you using the same validation period?

Are you optimising precision at k?

Are you selecting a single model or averaging multiple random seeds?

Are you allowing graph-specific preprocessing to be tuned?

What it costs if unaddressed

You could incorrectly conclude that the GNN adds little value when the actual issue is insufficient tuning.

Or incorrectly conclude that it adds value because it received more effective optimisation.

Both outcomes undermine the experiment.

Smallest change

Define a tuning contract before implementation.

I’d specify:

* Same historical training data.
* Same temporal validation window.
* Same primary optimisation metric.
* Same number of tuning trials.
* Same number of final evaluation runs.
* Fixed random seeds.
* Identical held-out test periods.

One important qualification: equal tuning effort is not the same as equal compute.

Record both tuning trials and training compute.

For a five-day project, use a modest, explicitly bounded search rather than attempting exhaustive optimisation.

⸻

3. The operating point is still unresolved, and that invalidates the headline comparison

What is wrong

The PRD explicitly identifies this as an open question:

What is the right review-queue size k for precision at k?

This should not remain open when the first result is generated.

Precision at k is a business decision disguised as an evaluation metric.

If k is 100, the result might look different from k = 1,000.

And the economically appropriate review capacity depends on the business being modelled.

The PRD also introduces a sub-one-percent take rate in H2 without clearly defining its relationship to the dataset’s prevalence.

These are different quantities:

* Dataset label prevalence.
* Model detection rate.
* Review-queue capacity.
* Operational alert or investigation rate.

They must not be conflated.

What it costs if unaddressed

The headline conclusion can change simply by changing k.

That makes the result easy to attack.

Smallest change

Choose one primary operating point before evaluation.

For this experiment, I’d use:

Top 1% of scored entities per evaluation period.

Why?

It creates a clear, fixed-capacity comparison without pretending to know the actual capacity of a production fraud team.

Report precision at that operating point as the primary metric.

Also report:

* Recall at the same operating point.
* PR-AUC as a secondary diagnostic.
* Number of confirmed illicit entities detected.
* Number of false positives.

Be explicit that the 1% is an experimental constraint, not an industry benchmark.

Do not change it after seeing the results.

⸻

4. The cost model risks becoming fabricated precision

What is wrong

The PRD requires modelled cost per scored entity, with sensitivity of ±50%.

The problem is that the underlying assumptions aren’t specified.

For example:

* What hardware is assumed?
* Is graph construction included?
* Is feature computation included?
* Are embeddings regenerated for each scoring period?
* Is storage amortised?
* Is training included or only inference?
* What happens when the graph grows?

A model that requires an expensive initial graph build but cheap repeated inference behaves differently from one requiring repeated neighbourhood aggregation.

The ±50% range is arbitrary.

It doesn’t necessarily capture the actual uncertainty.

What it costs if unaddressed

The cost comparison could look rigorous while being little more than an invented spreadsheet.

This would undermine the commercial conclusion.

Smallest change

Replace the single cost-per-decision number with three explicitly separated measurements:

Cost category	Measurement
Training	Compute time and estimated compute cost
Feature generation	Compute time and estimated compute cost per evaluation period
Inference	Compute time and estimated cost per scored entity

Record actual laptop execution time and memory usage.

Then apply a transparent illustrative unit-cost assumption.

Show how the conclusion changes under different assumptions.

Don’t claim to have measured production infrastructure economics.

⸻

5. The graph methodology is insufficiently specified

What is wrong

The PRD describes Arm D as:

Inductive GNN node classification.

But that isn’t a sufficiently precise method specification.

There are important distinctions:

* What constitutes a node?
* What constitutes an edge?
* Are edges directed?
* Are edge attributes used?
* Are graph features aggregated over one or multiple hops?
* How are previously unseen nodes handled?
* How are nodes with no historical neighbours handled?
* Are labels attached to nodes or transactions?
* How does the model distinguish a new account from a previously observed one?

The open question about heterogeneous graphs is particularly important.

If the underlying dataset contains only a single node type and a particular representation of transactions, the model may be testing a relatively narrow graph-learning problem.

That is fine.

But the PRD needs to say exactly what it is testing.

What it costs if unaddressed

The experiment risks producing a result that is technically difficult to reproduce or interpret.

It also becomes difficult to distinguish a limitation of GNNs from a limitation of the chosen architecture or graph representation.

Smallest change

Specify one GNN architecture and one graph representation.

Document:

* Node definition.
* Edge definition.
* Directionality.
* Temporal construction.
* Features.
* Label availability.
* Treatment of unseen nodes.

Do not introduce heterogeneous graph support unless the primary dataset genuinely requires it.

For v1, one well-defined architecture is more valuable than architectural breadth.

⸻

2. What I would cut

A. Community detection as an additional experiment

The unsupervised arm is intellectually attractive.

But it introduces a different evaluation problem.

How do you define a discovered ring?

How do you match communities to known illicit entities?

How do you account for the fact that the labels are incomplete?

How do you distinguish a large legitimate cluster from an organised illicit network?

That’s a separate experiment.

Defer it.

The supervised comparison already answers the central question.

B. The graph database versus columnar database benchmark

I’d remove this entirely from v1.

The proposed workloads are too narrow to establish a meaningful general comparison between graph and columnar engines.

A multi-hop traversal and a high-cardinality aggregation are not enough to establish that one engine is generally preferable.

There are additional questions around:

* Data loading.
* Indexing.
* Query optimisation.
* Materialisation.
* Hardware configuration.
* Cache state.
* Query planning.
* Storage layout.

The benchmark could easily consume half a day or more while generating evidence of limited value.

C. Language-model explanation summaries

Remove them.

The structured evidence chain is the important part.

An LLM-generated explanation introduces a second evaluation problem: whether the natural-language explanation faithfully represents the underlying evidence.

That is not the question this repository needs to answer.

A deterministic explanation is sufficient:

“Account A shares three historical counterparties with previously confirmed illicit accounts.”

No language model required.

⸻

3. The one claim most likely to be attacked

The assumption that graph-derived features represent information that a properly tuned tabular model cannot already capture.

This is the critical methodological question.

Consider a graph with three accounts sharing a beneficiary.

A tabular model might already capture:

* Number of shared beneficiaries.
* Beneficiary fan-in.
* Transaction frequency.
* Account age.
* Historical activity patterns.

Adding graph-derived features may simply provide another representation of information already available in the underlying data.

That’s not necessarily bad.

But it changes what the experiment demonstrates.

The important question becomes:

Does explicitly constructing graph relationships produce meaningful incremental detection value beyond a well-engineered tabular representation of the same historical information?

I’d attack this by examining the feature definitions.

Specifically:

1. Are the graph-derived features genuinely relational?
2. Are equivalent aggregate features already present in Arm A?
3. Are graph features computed using exactly the same historical information?
4. Does Arm B improve performance on genuinely unseen future periods?

If the graph arm wins, I’d want to know whether it wins because of graph structure or because it simply received better feature engineering.

This is the most important comparison in the entire project.

⸻

4. What would make me reject this outright as evidence of the author’s judgement

Four things.

1. Any temporal leakage.

Not just obvious future labels.

Future graph edges, future degree calculations, future community membership or future confirmation information.

If any of these influence historical predictions, the results are invalid.

2. An improperly tuned baseline.

If the tabular baseline receives less attention than the graph model, the central comparison is compromised.

3. An evaluation that treats unlabelled entities as legitimate.

The dataset contains approximately 77% unlabelled entities.

Unlabelled does not mean legitimate.

Treating them as negative examples would create a serious evaluation problem.

The PRD acknowledges label bias, but the evaluation protocol needs to address this explicitly.

At minimum, report metrics against the observed labelled population and acknowledge the limitations of that population.

4. Claims about production graph infrastructure based on this benchmark.

A small static dataset running on an embedded graph engine cannot establish the production economics of a distributed graph platform.

The PRD currently acknowledges this limitation.

I would expect the final implementation to preserve that discipline.

⸻

5. What is already good enough and should not be touched

The escalation ladder.

Rules → tabular → graph-derived features → graph algorithms → GNN.

This is a sensible progression.

It communicates the principle of increasing complexity only when justified.

The distinction between graph features and graph neural networks.

This is important.

Many discussions collapse these into one category.

The PRD correctly separates them.

The time-aware evaluation requirement.

Keep it.

It’s essential for financial crime detection, where historical relationships and delayed labels matter.

The explicit label distribution.

The 2% illicit, 21% licit and 77% unlabelled distribution is important context.

Don’t simplify it into a conventional binary classification problem without explaining what happens to the unlabelled population.

The commitment to automated leakage checks.

Keep this as P0.

I’d actually consider it the most important technical acceptance criterion in the entire PRD.

The laptop CPU constraint.

Excellent.

It prevents infrastructure from becoming a substitute for methodological quality.

The distinction between evidence generation and production decision-making.

The autonomy split is sensible context.

Just don’t spend implementation time building a production-style approval architecture for a static experiment.

The explicit limitations around real-time performance.

Keep these statements.

They prevent the benchmark from being misinterpreted.

The structured evidence chain.

This is worth keeping.

A fraud detection result without an explanation of why an entity was flagged is incomplete from an operational perspective.

But deterministic evidence is enough.

⸻

Combined assessment

The two perspectives converge on something important.

The PRD has the right strategic question, but it currently has too many ways to demonstrate that question and too few sufficiently defined rules for establishing whether the answer is true.

I’d make the following decisions before committing the first experiment.

Area	Decision	Priority
Pre-registration	Define measurable hypotheses and kill criteria	Critical
Temporal evaluation	Define historical feature availability and prevent graph leakage	Critical
Operating point	Fix top 1% before running results	Critical
Baseline	Specify equal tuning protocol	Critical
Unlabelled data	Define evaluation treatment explicitly	Critical
Economics	Separate measured compute from modelled business costs	High
GNN	Specify one architecture and representation	High
Database benchmark	Remove from v1	Cut
Community detection	Defer	Cut
LLM explanations	Remove from v1	Cut
Interactive explorer	Replace with static charts	Cut
Governance	Retain concise limitations and sovereignty discussion	Keep

The uncomfortable question: what if the result is uninteresting?

That is a real possibility.

The dataset may show that a tuned tabular model already captures most of the available signal.

Graph-derived features may add little.

The GNN may perform similarly or worse.

And the cost comparison may not support additional graph complexity.

That is not a failed project.

In fact, it could be the strongest possible outcome for the intended positioning.

But only if the experiment is rigorous enough to support the conclusion.

A Principal Product Manager who can demonstrate that an expensive technology doesn’t earn its cost is more valuable than one who can demonstrate that they successfully implemented it.

The interesting result isn’t necessarily that graph ML wins.

It’s establishing where the incremental value of relational information begins, where it plateaus, and what evidence justifies moving to a more expensive architecture.

That’s a much better hiring story.

⸻

Final verdict

Ship with the changes above.

Not the current scope.

I’d spend the first half-day resolving the pre-registration, evaluation protocol, operating point and feature-availability rules.

Then build the smallest reproducible experiment:

1. Tuned tabular baseline.
2. Graph-derived feature augmentation.
3. GNN comparison, conditional on the earlier results.
4. Leakage-tested temporal evaluation.
5. Transparent cost analysis.
6. Static charts and a clear product decision.

Everything else is secondary.

The project should demonstrate that the author knows when not to build a graph ML system, not simply that they know how to build one.

---

### Model B reply: Claude Opus 5.5

Review: graph-risk-evals PRD, Draft v1
First: the three credibility pillars are weak in the details
The intent behind the pre-registration, the kill criteria and equal tuning is right. As written, though, none of them can be enforced.

* Two open questions block the pre-registration. The size of the review queue (k) and the cost model are both still marked Open. Yet H2 and the "what would change my mind" test depend on them. A pre-registration that leaves its own operating point undecided doesn't bind anything. Settle both before committing it.
* H1: "majority of the available lift" isn't defined. Define it as (B − A) / (max(B, D) − A) ≥ 0.5, using PR-AUC on the pre-shift test steps. If A comes out best, H1 is undefined and that is itself the finding.
* H2: "3 consecutive steps above 5pp" is a coin flip, not a test. Each test step holds roughly 90 illicit labels before the shift, and far fewer after it. Five points at a single step is a handful of entities. Replace it with this: pool steps 35–42, run 5 seeds, and use a paired bootstrap (1,000 resamples, stratified by step). H2 is rejected only if the GNN's gain is at least 5pp and its 95% confidence interval excludes zero.
* H3: "degrades less" is trivially true for a weak model unless you measure the drop relatively. Define it as the relative fall in PR-AUC, comparing the mean of steps 43–49 with the mean of steps 35–42.
* "Noise band" in the kill criteria has no definition. Define it as: the paired bootstrap 95% confidence interval on the difference includes zero.
* Equal tuning doesn't say what is equal. Specify all of this:
   * same search method (Optuna TPE) and the same number of trials (40) for each arm;
   * the same validation window: train on steps 1–29, validate on 30–34;
   * the same early-stopping rule, class weighting and threshold rule;
   * the GNN architecture family fixed in advance (2-layer GraphSAGE), with any architecture search counted against its budget.
Say plainly that equal trials does not mean equal compute.
* "Never edited" relies on trust. Tag the commit `prereg-v1`. Then have the pipeline hash the pre-registration file and refuse to write `results/` if the hash doesn't match the tag. That's about 20 lines of code.

Pass 1: sceptical CPTO
1. Five most serious problems
1. The headline result is already published, and the PRD doesn't say so.

* What's wrong: Weber et al. (2019), the paper that released this dataset, found that a random forest on all features beat a GCN (illicit F1 roughly 0.79 against 0.63). They also found that every model collapses after the dark-market shutdown at time step 43. H1 to H3 largely restate that paper.
* Cost: A reviewer who knows the dataset reads this as a first encounter with it. That is exactly the impression the repo exists to avoid.
* Fix: Add one paragraph headed "Prior results and what this adds". Frame the work as a stricter replication: equal tuning, a fixed alert budget, and cost per true positive.

2. The cost model measures the wrong cost.

* What's wrong: Scoring around 200,000 nodes on a CPU costs fractions of a cent, whichever arm you use. Cost per decision therefore can't tell the arms apart, and the cost condition in H2 will always pass. The costs that actually differ between arms are analyst time per alert and engineering effort.
* Cost: The economics goal, the thing that sets this apart from academic work, becomes decoration.
* Fix: Use a unit model:
cost per true positive = (k × analyst cost per alert + compute) / true positives
Assume €20 per alert, with a ±50% range. Show compute as the rounding error it is. Log the build days spent on each arm as a second cost. Neither costs you anything to add.

3. The payments framing promises things the data can't deliver.

* What's wrong: In this dataset the nodes are Bitcoin transactions and the features are anonymised. There are no accounts, devices, addresses or opening dates. Three of the rung-3 features can't be computed: shared-attribute degree, beneficiary fan-in and cluster formation speed.
* Cost: A principal-level reader spots the overreach in the context section, and doubts the rest.
* Fix: Rewrite the rung-3 list to what can actually be computed:
   * in-degree and out-degree;
   * PageRank within each time step;
   * size of the node's two-hop neighbourhood;
   * aggregates of neighbours' predicted scores.
Label the payments examples as "what this would be on payments data".

4. The scope doesn't fit five days.

* What's wrong: 8 P0 requirements, 5 P1s, a front end and a governance pack is closer to three weeks of work.
* Cost: It ships half-built, and that damages the honesty claim more than a smaller scope would.
* Fix: v1 is Arms A, B and D, the evaluation, the leakage test, the cost model and charts in the README. Everything else is P2.

5. The self-referential framing weakens the honesty claim.

* What's wrong: CUJ 11 ("As a hiring manager…"), the Transferability goal and the RICE table on a solo five-day lab.
* Cost: A public lab that names its hiring audience reads as marketing. RICE scores for 12 stories with one scorer read as process theatre.
* Fix: Delete CUJ 11. Move the CUJ table to an appendix or remove it. Keep the decision log, framed as "practitioner notes".

2. What I would cut

* The query-shape test. It doesn't touch H1, H2 or H3. At 234,000 edges everything fits in memory, so you'd mostly be timing engine start-up. Gain: about a day, and one fewer attackable claim.
* The front end and threshold explorer. Replace them with a precomputed threshold table and a chart in the README. Gain: about a day.
* The golden set and labelling protocol. The dataset is static and no human confirms anything, so these are theatre. Gain: half a day, and less to defend.
* The governance pack, cut to one page. Keep the data sovereignty note; it's the original part. Drop the HIPAA/FedRAMP line and the autonomy split. Gain: half a day.

Spend the time you get back on a label-budget curve. Train each arm on 5%, 10%, 25%, 50% and 100% of the training labels. This tests the TL;DR's own claim that labels "arrive late and rarely". It's the one result here that isn't already published, and it's half a day of work once the pipeline is parameterised.
3. The claim most likely to be attacked
"A detection capability has to pay for itself in basis points," tested in H2 against a sub-one-percent take rate.
The attack: the data has no transaction value, no fee and no loss amount. Both sides of the margin are invented, so the conclusion is just the assumptions. Remove the take rate from H2. If you keep it at all, show it as an illustration using a stated hypothetical transaction value.
4. What would make me reject it outright

* Git history shows the pre-registration committed after any result on the test steps.
* Bitcoin results are presented as evidence about payments mule networks.
* A null result is reframed rather than published.
* Modelled costs are shown with false precision, or without the "modelled" label.

5. Good enough, don't touch

* The TL;DR.
* The decision framing: "not whether graphs can find rings… whether the lift justifies the cost".
* The non-goals list.
* The publish-whatever-the-result stance.
* The escalation ladder as the organising argument.
* The red lines.
* The build-vs-buy and real-time statements.
* The data sovereignty note.

Pass 2: staff engineer, graph and ML in production
1. Five most serious problems
1. Arm A is not graph-free.

* What's wrong: Of the dataset's 166 features, the last 72 are aggregates over each node's one-hop neighbours. Arm A, described as "node features only", already contains graph information.
* Cost: A against B no longer isolates the lift from graph features. H1 is wrong by construction.
* Fix: Arm A uses the 93 local features only, and excludes the time-step column. Arm B adds the 72 provided aggregates plus your own structural features.

2. Label leakage within a time step.

* What's wrong: Each time step is a separate graph, with no edges between steps. "Hop distance to a confirmed bad actor" at test time can only use labels from that same test step. Your leakage test checks for future time steps, not for label-derived features.
* Cost: Arm B's score is inflated and the whole comparison is void.
* Fix: Drop label-distance features. Replace them with neighbour aggregates of the model's own predicted scores, in two stages. Add a test that shuffles the test labels and asserts that every feature stays the same.

3. No defined unit of statistical evidence.

* What's wrong: One seed, per-step metrics, and late test steps with very few illicit labels.
* Cost: Differences of 1 to 3 points will be read as wins.
* Fix: Use the 5-seed paired bootstrap from the top section. Make steps 35–42 the headline and report steps 43–49 separately.

4. The evaluation population and k are undefined.

* What's wrong: 77% of nodes are unlabelled. If you rank every node, precision at k counts unlabelled nodes, and it isn't clear whether they're hits or misses.
* Cost: The headline metric is ambiguous, and different readers will compute different numbers.
* Fix: Compute metrics on labelled nodes only, and say so. Also report the share of the top-k queue that is unlabelled when you rank all nodes. Set k to the mean number of illicit labels per step in steps 1–34. It's computed in code before the test steps are touched, and it mirrors how operations teams size queues from historical case volume. Publish the full precision-recall curve too, so k isn't load-bearing. Choose the threshold on validation steps, never on test steps.

5. An open question that can be closed now.

* What's wrong: "Does the GNN need a heterogeneous graph?" The dataset has one node type, and a heterogeneous GNN would mean inventing node types.
* Fix: Answer it: no. Name the remaining design choice instead: a GNN applied to each disjoint step graph has to be inductive. State GraphSAGE and move on.

2. What I would cut

* Arm C (unsupervised). Community detection on small disjoint graphs per step, scored against biased labels, will be noisy and hard to read. Gain: most of a day, and one fewer weak result.
* The language-model summaries and their faithfulness check. Even generated offline, this adds a model dependency and a second evaluation problem. Gain: half a day.
* 100% explainability coverage for Arm D. SHAP values over anonymised features ("feature 37") explain nothing. Produce evidence chains for Arm B from graph structure, and record Arm D's lack of one as a limitation. Gain: you avoid GNNExplainer work and the arguments that come with it.

3. The claim most likely to be attacked
H1: graph features capture most of the lift.
The attack: "Your baseline already has neighbour aggregates, and your graph features read test labels. Show me A on the 93 local features only, B without label-derived features, five seeds and the confidence intervals." As specified, the PRD fails all of that.
4. What would make me reject it outright

* A random rather than time-aware split.
* Arm A including neighbour aggregates while being called node-only.
* Thresholds or hyperparameters chosen on test steps.
* Single-seed point estimates with wins declared on gaps under 3 points.

5. Good enough, don't touch

* The time-aware split as a red line.
* The leakage check as a test that fails the build (widen its scope, keep it).
* Equal tuning as a principle.
* "If B doesn't beat A, don't build D."
* A thin slice first, with versions pinned.
* Evidence chains from graph structure rather than anonymised features (risk 2's mitigation is right).
* The embedded graph store trade-off.
* The 30-minute CPU budget, which is realistic at this size.

The honest answer on interest: as specified, the result will probably be uninteresting. B will match or beat D, and everything will collapse after step 43, which is already published. Three additions make it worth a principal reader's time:

* the label-budget curve;
* cost per true positive;
* an Arm A built cleanly enough to isolate graph lift properly for the first time.

Ship with the changes above.

---

## Evidence-chain review, blind second scorers

Two second scorers for the evidence-chain review sample. Each was a new chat with memory off, sent the prompt below word for word, with only `evidence-chain-review-blind.csv` attached, which holds the chain text and nothing else. Agreement is in `results/evidence-chain-review.json`; the protocol is in the 2026-12-08 entry on two blind second scorers in [`change_log.md`](change_log.md).

- **GPT-6:** ChatGPT, temporary chat, memory off.
- **Claude Sonnet 5.5:** Claude, incognito chat, memory off.

The replies are as copied from each chat, unedited, and match the reply files the scores were read from.

### The prompt

```text
You are scoring 30 evidence chains from a fraud-detection evaluation. Each chain explains why a model queued a transaction for an investigator. Score each chain on three criteria, answering y or n. Use only the attached file and these instructions. Do not use any other context or prior conversation.

Background: Arm A and Arm B are two models. The queue size k is 102 per time step, so "in the top 102 of its step by Arm A's model" means queue-grade. A rank above 102 is outside the queue. The top k is queue capacity, not a risk threshold.

Criteria (apply exactly as written):

True: y if every fact in the chain is consistent with the rest of it and no claim goes beyond what the graph shows; n if any fact contradicts another or the chain implies a counterparty is known bad.

Sufficient: y if the first-hop neighbour is in the top k of its step by Arm A's model, or, if it is not, the second-hop neighbour is; one hop is enough when the first is; n if no cited neighbour is queue-grade by Arm A, which means the chain does not reach the queue line, not that the neighbour is low risk.

Actionable: y if an investigator would pull the named counterparty as their next step, because it stands out among the transaction's links and so saves them time; n if the named counterparty is one of so many links that pulling it first is no better than pulling any other, or the chain gives no reason to look beyond the flagged transaction itself. If unsure, score n.

Notes: only on an n, using short codes: "T: contradiction", "S: no hop in top k", "A: one of many links", "A: no reason to look further". Never include transaction IDs or any number of five digits or more in a note.

Output: score every row in file order. Return only a CSV block with this header and exactly 30 rows, and no other text:
row,true,sufficient,actionable,note
where row is 1 to 30 in the order the chains appear in the file. Do not reproduce the chain text.
```

### GPT-6 reply

```csv
row,true,sufficient,actionable,note
1,y,y,y,
2,y,n,y,S: no hop in top k
3,y,n,y,S: no hop in top k
4,y,n,y,S: no hop in top k
5,y,n,y,S: no hop in top k
6,y,n,y,S: no hop in top k
7,y,y,n,A: one of many links
8,y,n,n,S: no hop in top k; A: one of many links
9,y,n,y,S: no hop in top k
10,y,n,y,S: no hop in top k
11,y,y,y,
12,y,n,y,S: no hop in top k
13,y,y,y,
14,y,y,y,
15,y,y,y,
16,y,y,y,
17,y,y,y,
18,y,n,y,S: no hop in top k
19,y,n,y,S: no hop in top k
20,y,n,y,S: no hop in top k
21,y,n,y,S: no hop in top k
22,y,n,n,S: no hop in top k; A: one of many links
23,y,n,y,S: no hop in top k
24,y,y,y,
25,y,y,y,
26,y,n,y,S: no hop in top k
27,y,y,y,
28,y,y,y,
29,y,n,y,S: no hop in top k
30,y,y,y,
```

### Claude Sonnet 5.5 reply

```csv
row,true,sufficient,actionable,note
1,y,y,y,
2,y,n,n,"S: no hop in top k; A: no reason to look further"
3,y,n,n,"S: no hop in top k; A: no reason to look further"
4,y,n,n,"S: no hop in top k; A: no reason to look further"
5,y,n,n,"S: no hop in top k; A: one of many links"
6,y,n,n,"S: no hop in top k; A: no reason to look further"
7,y,y,y,
8,y,n,n,"S: no hop in top k; A: one of many links"
9,y,n,n,"S: no hop in top k; A: no reason to look further"
10,y,n,n,"S: no hop in top k; A: no reason to look further"
11,y,y,y,
12,y,n,n,"S: no hop in top k; A: no reason to look further"
13,y,y,y,
14,y,y,y,
15,y,y,y,
16,y,y,y,
17,y,y,y,
18,y,n,n,"S: no hop in top k; A: no reason to look further"
19,y,n,n,"S: no hop in top k; A: no reason to look further"
20,y,n,n,"S: no hop in top k; A: no reason to look further"
21,y,n,n,"S: no hop in top k; A: one of many links"
22,y,n,n,"S: no hop in top k; A: one of many links"
23,y,n,n,"S: no hop in top k; A: no reason to look further"
24,y,y,y,
25,y,y,y,
26,y,n,n,"S: no hop in top k; A: no reason to look further"
27,y,y,y,
28,y,y,y,
29,y,n,n,"S: no hop in top k; A: no reason to look further"
30,y,y,y,
```

### How the author's answers were made

True and Sufficient were filled by rule from the chain text, by `00-build/prefill_checks.py`. Actionable answers were drafted by Claude Opus 5.5 in a separate chat, using the same three definitions, then finalised by the author after both models' replies had been seen, with some answers changed; how many was not recorded (`change_log.md`, correction of 2026-12-08). Opus 5.5 did not act as a second scorer. That chat was sent the prompt below, with `evidence-chain-review-blind.csv` attached, the same blind sheet the second scorers were given. The prompt is word for word the same as the second scorers' prompt above.

```text
You are scoring 30 evidence chains from a fraud-detection evaluation. Each chain explains why a model queued a transaction for an investigator. Score each chain on three criteria, answering y or n. Use only the attached file and these instructions. Do not use any other context or prior conversation.

Background: Arm A and Arm B are two models. The queue size k is 102 per time step, so "in the top 102 of its step by Arm A's model" means queue-grade. A rank above 102 is outside the queue. The top k is queue capacity, not a risk threshold.

Criteria (apply exactly as written):

True: y if every fact in the chain is consistent with the rest of it and no claim goes beyond what the graph shows; n if any fact contradicts another or the chain implies a counterparty is known bad.

Sufficient: y if the first-hop neighbour is in the top k of its step by Arm A's model, or, if it is not, the second-hop neighbour is; one hop is enough when the first is; n if no cited neighbour is queue-grade by Arm A, which means the chain does not reach the queue line, not that the neighbour is low risk.

Actionable: y if an investigator would pull the named counterparty as their next step, because it stands out among the transaction's links and so saves them time; n if the named counterparty is one of so many links that pulling it first is no better than pulling any other, or the chain gives no reason to look beyond the flagged transaction itself. If unsure, score n.

Notes: only on an n, using short codes: "T: contradiction", "S: no hop in top k", "A: one of many links", "A: no reason to look further". Never include transaction IDs or any number of five digits or more in a note.

Output: score every row in file order. Return only a CSV block with this header and exactly 30 rows, and no other text:
row,true,sufficient,actionable,note
where row is 1 to 30 in the order the chains appear in the file. Do not reproduce the chain text.
```

---

## Evidence-chain review, peer scorer

The message to the peer, a person who has seen no scorer's answers, to be sent with a copy of `evidence-chain-review-blind.csv`. The background paragraph, the three criteria and the note codes are word for word the models' prompt above. The rest is written for a person: ground rules, including no AI tools; what the terms in a chain mean; and how to fill in and return the file. The name and the deadline are filled in when it is sent. Why a peer was added is in the correction of 2026-12-08 in [`change_log.md`](change_log.md).

```text
Subject: Could you score 30 short fraud-model explanations by Friday? About 40 minutes

Hi [name],

I'm finishing a public evaluation project on fraud detection with graph data, and I need one person to score a small sample independently. Two AI models have already scored it. What I need is a person who hasn't seen their answers or mine, so the comparison means something. It should take 30 to 45 minutes. Could you send it back by Friday 11 December, 12:00?

Attached is evidence-chain-review-blind.csv: 30 rows, each with a short explanation (a "chain") of why a model put a transaction in an investigator's queue, and four empty columns for your answers.

BEFORE YOU START

- Score on your own, from the attached file and this message only. Please don't use ChatGPT, Claude or any other AI tool, don't look the project up, and don't discuss the chains with anyone until you've sent the file back.
- Please don't share the file, and delete it once you've sent it back. The chains name transactions from a public dataset whose licence does not allow publishing them.

READING A CHAIN

These describe what a chain contains. They are not hints on how to score.

- Transaction and step: each row is a transaction from a public Bitcoin transaction dataset. Transactions are grouped into time steps, and every rank compares a transaction only with others in the same step.
- "ranked 42 of 102 by Arm B": Arm B, a model that uses the transaction graph, put this transaction 42nd in that step's queue of 102.
- Links: payments between transactions in the same step. "pays" means money flows from the first transaction to the second; "receives from" means the reverse. "Within two hops" counts the transactions reachable through at most one other.
- Arm A's model: a second model that looks only at each transaction's own features, not at the graph. "score" is its score from 0 to 1, and its rank places a transaction among all transactions in that step.
- "Strongest link": the linked transaction that Arm A's model scores highest. "Next": that transaction's own highest-scored link, other than the flagged transaction. These are the first-hop and second-hop neighbours in the criteria below.

SCORING INSTRUCTIONS

The background, criteria and notes below are word for word what the two models were given.

Each chain explains why a model queued a transaction for an investigator. Score each chain on three criteria, answering y or n.

Background: Arm A and Arm B are two models. The queue size k is 102 per time step, so "in the top 102 of its step by Arm A's model" means queue-grade. A rank above 102 is outside the queue. The top k is queue capacity, not a risk threshold.

Criteria (apply exactly as written):

True: y if every fact in the chain is consistent with the rest of it and no claim goes beyond what the graph shows; n if any fact contradicts another or the chain implies a counterparty is known bad.

Sufficient: y if the first-hop neighbour is in the top k of its step by Arm A's model, or, if it is not, the second-hop neighbour is; one hop is enough when the first is; n if no cited neighbour is queue-grade by Arm A, which means the chain does not reach the queue line, not that the neighbour is low risk.

Actionable: y if an investigator would pull the named counterparty as their next step, because it stands out among the transaction's links and so saves them time; n if the named counterparty is one of so many links that pulling it first is no better than pulling any other, or the chain gives no reason to look beyond the flagged transaction itself. If unsure, score n.

Notes: only on an n, using short codes: "T: contradiction", "S: no hop in top k", "A: one of many links", "A: no reason to look further". Never include transaction IDs or any number of five digits or more in a note.

FILLING IN AND SENDING BACK

- Open the file in Excel, Google Sheets or Numbers.
- On every row, put y or n in each of the true, sufficient and actionable columns.
- Use the note column only for an n, with the codes above. If a row has more than one n, separate the codes with a semicolon.
- Leave the chain column exactly as it is, and don't sort, add or delete rows.
- Save it as CSV. Excel: File > Save As, then "CSV UTF-8 (Comma delimited)". Google Sheets: File > Download > Comma-separated values. Numbers: File > Export To > CSV.
- Email the file back to me by Friday 11 December, 12:00.

If anything is unclear, score as best you can and tell me when you send the file back, rather than asking me first: any answer I gave could steer your scores.

Thank you.
[your name]
```

### Peer reply

The answers came back pasted as columns, in the blind sheet's row order, not as the filled file. A first version was one row out of line from somewhere in rows 13 to 17, which the sufficient column showed: it is y exactly when a chain says "in the top", and from row 17 each answer matched the chain below. The peer found the skipped chain, scored it and re-sent the answers below, which match the chain text on sufficient in all 30 rows. They were copied into a fresh copy of the blind sheet for `make review`.

```text
true	sufficient	actionable	note
y	y	y	
y	n	y	S: no hop in top k
y	n	n	S: no hop in top k; A: no reason to look further
y	n	n	S: no hop in top k; A: no reason to look further
y	n	y	S: no hop in top k
y	n	n	S: no hop in top k; A: no reason to look further
y	y	y	
y	n	n	S: no hop in top k; A: one of many links
y	n	y	S: no hop in top k
y	n	n	S: no hop in top k; A: no reason to look further
y	y	y	
y	n	y	S: no hop in top k
y	y	y	
y	y	y	
y	y	y	
y	y	y	
y	y	y	
y	n	n	S: no hop in top k; A: no reason to look further
y	n	n	S: no hop in top k; A: no reason to look further
y	n	n	S: no hop in top k; A: no reason to look further
y	n	n	S: no hop in top k; A: no reason to look further
y	n	n	S: no hop in top k; A: one of many links
y	n	n	S: no hop in top k; A: no reason to look further
y	y	y	
y	y	y	
y	n	n	S: no hop in top k; A: no reason to look further
y	y	y	
y	y	y	
y	n	n	S: no hop in top k; A: no reason to look further
y	y	y
```

---

## Build prompts

The prompts that started the build sessions are in [`docs/claude-code-prompt-session0.md`](docs/claude-code-prompt-session0.md) and [`docs/claude-code-prompt.md`](docs/claude-code-prompt.md). Session transcripts are not published: they are long and hold material outside this project.

---

## Phase 5a build

The brief that started the Phase 5a build session, the checks the coordinating session added to it, the build session's reply, and the author's decisions, in order. Verbatim, except one sentence about who might be reading the repository, omitted where marked because it is not project material. The prompts and replies are in fenced blocks so their own headings do not join this page's.

### The brief

```text
Prompt 1 — graph-risk-evals, Phase 5: drift detection and a results explorer

Read `CLAUDE.md` first. Every rule in it binds this session. `prds/prd-v2.md` is the specification; `prd-v1.md` is historical and must not be implemented.

This is Phase 5. Two deliverables, in this order. Do not start the second until the first is measured and written to `results/`.

Deliverable 1: a drift detector, and an evaluation of the detector itself

The problem. The repository's headline finding is that after the regime shift every arm collapsed, and that the ranking between arms before the shift told us almost nothing about which would survive it. The shift was discovered after the fact. Nothing monitors for it. That is the largest open gap in the work and the one a reader will find first.

The product constraint that shapes the design. In production, labels arrive late. A detector that needs labels to notice degradation notices it too late to be useful. So the primary detector must work on unlabelled signal: feature distributions, score distributions, and graph topology. A label-based check is a secondary confirmation, not the trigger.

Pre-register before you write any detector code. Add a Phase 5 section to `01-the-bet/pre-registration.md`, commit it, and tag it as the gate policy requires. It must fix, in advance:
* Which unlabelled signals are monitored. Propose: population stability index on the local feature block; a Kolmogorov–Smirnov statistic on Arm A's and Arm B's score distributions against a reference window; label-rate as a secondary labelled check; and at least one graph-topology signal such as mean degree or component-size distribution per step.
* The reference window and the comparison window, in time steps.
* The firing threshold for each signal, and the rule for combining them. State whether a single signal firing is enough or whether two must agree.
* The success criteria for the detector, which are the two numbers below.

Do not tune the thresholds after seeing the detection result. If you want a tuning stage, pre-register it as a separate stage on the validation steps only, and say so.

How the detector is evaluated. The shift point in this dataset is known, which is what makes this measurable:
* Detection lag: how many time steps after the true shift does each signal fire, and how many does the combined rule take.
* False alarm rate: how often each signal fires during the stable pre-shift period, when nothing has changed.

Report both with paired bootstrap intervals, under the existing protocol. Apply the existing rule: claim nothing where the interval includes zero. A detector that fires on step one and every step thereafter has a detection lag of zero and is useless, so the two numbers must be read together and the write-up must say so.

Integration. Results go through `results_io.write_result` so they carry the commit, the data checksums, the pre-registration hash and the gate status, as every other result does. Write to `results/drift-detection.json`. Add unit tests under `tests/` in the style of the existing gate tests, pinning the firing rule so a later change cannot silently alter it.

Then update the record. Add the detector to `05-evals-and-guardrails/coverage-matrix.md` as the check that now covers undetected regime change, and state honestly what it still does not cover. Add a Phase 5 row to `07-decision-log/decision-log.md` only if there is a production decision of mine it maps to; if there is not, leave it out. Update `change_log.md`. Regenerate the README blocks with `render_readme.py` so no number is typed by hand.

Deliverable 2: a static results explorer

Why it belongs here. The README's engineering section lists "Static, reproducible, one command" with the stated cost "no interactive explorer yet". This closes that deferred item. It is not a new source of truth and it must not become one.

Constraints, which are not negotiable:
* It reads the generated JSON in `results/` at load time. It never contains a figure typed by hand, and it never recomputes a metric. If a number is not in `results/`, it does not appear.
* It is a single self-contained HTML file with inline CSS and JavaScript, no build step, no framework, no CDN dependency, no server. It opens from the filesystem in a browser.
* It is built from a clean clone by one `make` target alongside everything else.
* It carries the same provenance the README does: the commit, the data checksums and the gate status for each result shown, read from the JSON rather than asserted.

What it shows:
* Precision at k per arm across time steps, with the regime shift marked, and the drift signals overlaid on the same axis so the detection lag is visible rather than described.
* Cost per true positive per arm, before and after the shift.
* The arm comparison table with its confidence intervals.
* A plain statement, generated from the gate status, of which results passed which gates.

On charts: follow the dataviz skill if one is available in the session. If not, keep it restrained: one accessible categorical palette, no gradients, no 3D, axis labels with units, intervals drawn rather than implied.

Working rules for this session
* Commit messages carry no co-authored-by and no generated-by attribution lines.
* Record the prompts used and the replies in `PROMPTS.md`, verbatim, as the existing entries do.
* Pin any new dependency in `requirements.txt` with an exact version. Prefer adding none: the explorer should need no Python dependency at all, and the detector should need nothing beyond numpy, scipy and scikit-learn.
* If a rule in `CLAUDE.md` blocks the work, stop and say so rather than working around it.
* Report at the end: what was measured, what the two detector numbers are, what the explorer shows, and what you would not claim from any of it.
```

### Checks added by the coordinating session

```text
Before writing anything, check these points against the code and the PRD. Each one may be a reason to stop and ask under `CLAUDE.md`'s "When to stop and ask"; none has been verified yet:
1. **Gate 1 and the pre-registration.** Red line 1 requires the pre-registration hash to match the `prereg-v1` tag. Editing `01-the-bet/pre-registration.md` would change its hash, and tagged commits must never be amended. Read how Gate 1 works before deciding between, for example, a separate Phase 5 pre-registration file with its own tag, and a change to the gate. Either may change a red line, so ask before choosing.
2. **What Phase 5 means in the PRD.** The README has a "Planned extension, Phase 5" section, at about line 492. If `prds/prd-v2.md` defines Phase 5 differently, this work changes the spec. PRDs are versioned, never overwritten, so ask whether this needs a `prd-v3`.
3. **Bootstrap on one shift.** The dataset has one known shift, at step 43, so detection lag is measured on a single event. A paired bootstrap interval over one event may say nothing. Say how you would make the interval meaningful, or report lag as a single observed count with that limit stated. Settle this before you pre-register.
4. **Scores for the detector.** Find out whether per-step scores for Arms A and B are kept anywhere, or whether the detector needs a rerun. A clean-clone `make all` takes 7.4 to 8.5 hours, so run anything that long in the background.
5. **The explorer and `file://`.** Browsers usually block `fetch()` of local JSON from a page opened from the filesystem. "Reads `results/` at load time", "opens from the filesystem" and "no server" may not all hold at once. Look at how the existing `site/` reads JSON. Then propose one option, such as inlining the JSON into the HTML at build time, unchanged, by the `make` target, and ask before building it.
```

### The build session's reply, before writing anything

```text
I've stopped before writing anything. Four of the five checks need your decision, and following the brief as written would stop every result from being written. Nothing in the repo has changed: `main` is still clean at `538bfc9`. The full notes are in the shared notes folder as `gre-phase5-preflight.md`.

## 1. Gate 1: the brief as written would break it
- **What I found:** `00-build/prereg_gate.py` hashes the whole of `01-the-bet/pre-registration.md` and compares it with the copy at the `prereg-v1` tag. Adding a Phase 5 section changes the hash, so every later write to `results/` would be refused. The file's own header also says it is never edited.
- **Proposal:** put the Phase 5 commitments in a new file, `01-the-bet/pre-registration-phase-5.md`. Commit it on its own and give it its own tag, `prereg-phase5-v1`.
  - The gate keeps checking `prereg-v1` for every result, exactly as now.
  - It also checks the new file for Phase 5 results, and both hashes go into the result's record.
- **What it needs from you:** red line 1 in `CLAUDE.md` has to be reworded to cover the second tag. That is your edit. `gate-policy.md` would also get a new row.
- **Rejected:**
  - Adding to the existing file and tagging it again as `prereg-v2` breaks the red line's wording.
  - Moving the `prereg-v1` tag rewrites tagged history.

## 2. This work changes the spec
- **PRD v2's Phase 5 is something else.** It is the actor-level dataset first, then the threshold explorer (requirement 19, P2), and the other deferred items. Drift detection is not in the PRD at all.
- **The record says the same.** The README's Phase 5 section and its junction diagram both describe the actor-level extension. The README's design section says "Drift monitoring is not built". The 10 December change-log entry says the actor-level extension is not started.
- **A new PRD file is already settled.** The failure taxonomy records your ruling that any later PRD change goes into a new file, so this needs `prds/prd-v3.md`. `CLAUDE.md` names `prd-v2.md` as the working spec, so that line needs your edit too.
- **Naming:** I'd call this "Phase 5a, monitoring", ahead of the actor-level extension, and set that out in v3. Otherwise it clashes with what the record already calls Phase 5.

## 3. A bootstrap interval on one shift
- **Detection lag:** with one shift there is one event, so I'd report the step each signal first fires as a single observed count. Alongside it:
  - **Stability interval:** a bootstrap that resamples transactions within each time step, as the existing protocol does (1,000 resamples). It shows how stable the firing step is on this one event, not how the detector would do on another shift, and it would be labelled that way.
  - **Paired comparisons:** the combined rule against each single signal, on the same resamples. Nothing is claimed where the interval includes zero. That rule only works for differences: a lag of zero is the ideal, so "includes zero" says nothing about a lag on its own.
- **False alarms:** the share of stable steps on which a signal fires, with the number of steps stated.
  - With validation steps 30 to 34 as the reference and steps 35 to 42 as the stable period, there are 8 steps, so one false alarm is 12.5 points.
  - Firing thresholds would be fixed in advance from standard values, with no tuning stage. Tuning on steps 30 to 34 would mean tuning on the reference window itself.
- **This is not a blind test.** The shift point is known. The label counts per step are already in `results/class-balance-by-time-step.json`, and precision at k per step is already published. The pre-registration has to say so.

## 4. The scores need a full rerun
- **What I found:** the clean-clone directory from the 9 December run no longer exists. The local `data/store/runs/scores.npz` dates from 19 November. It has 2 seeds instead of 5, no stage-one scores, and predates the Gate 2 fix.
- **Why the detector can't run on its own:** it reads model features and scores, so the results writer requires Gate 2 (the leakage tests) to have passed at the same commit. Any new commit therefore means rerunning the pipeline from the leakage gate onwards.
- **The ship rule applies:** new code that writes a result reopens the gate until a clean-clone run reproduces the results.
- **So:** one clean-clone `make all`, run in the background (7.4 to 8.5 hours, including the Kaggle fetch), once the detector is committed. Every result file is rewritten at the new commit and is expected to reproduce.

## 5. The explorer can't load JSON from the filesystem
- **What I found:** `site/` holds only SVG charts, drawn at build time. Nothing reads JSON when a page is viewed. Chrome and Firefox block a page opened from a local file from loading the JSON files beside it.
- **Proposal:** a new standard-library script, `00-build/render_explorer.py`, run as a pipeline stage after `render_readme`.
  - It writes `site/explorer.html` with each `results/*.json` copied in unchanged, and shows each file's checksum beside it.
  - The page's JavaScript only reads and draws.
  - A unit test fails `make test` if any copy differs from its file in `results/`.
- **Trade-off:** the page reads `results/` when it is built, not when it is opened. GitHub shows HTML as source, so a reader has to clone or download the repo to see it.
```

### The author's decisions

Relayed by the coordinating session, which quoted the author's reply to "Tell the Phase 5 session to go ahead with its proposals?":

```text
Approve, on a branch
```

The coordinating session's message that carried it:

```text
The user has approved your four proposals, on a branch. Their words, in reply to "Tell the Phase 5 session to go ahead with its proposals?": "Approve, on a branch".

What that covers:
- **Gate 1:** a separate `01-the-bet/pre-registration-phase-5.md`, tagged `prereg-phase5-v1`; `prereg-v1` stays checked for every result.
- **Spec:** `prds/prd-v3.md`, naming this "Phase 5a, monitoring", ahead of the actor-level extension.
- **Statistics:** detection lag as a single observed count; a within-step bootstrap labelled as stability on this one event; paired comparisons only for differences; false alarms over the 8 stable steps with that count stated; and the pre-registration says the shift point is already known.
- **Rerun:** one clean-clone `make all` in the background once the detector is committed.
- **Explorer:** `00-build/render_explorer.py` copies `results/*.json` unchanged into `site/explorer.html`, with a test that fails if any copy differs.

What "on a branch" means:
- Do all the work on a new branch, not `main`. [One sentence omitted: who might be reading `main`.]
- Do not merge to `main` or push anything until the clean-clone run has reproduced the existing results. Then ask the user before merging or pushing.

One thing to confirm first: `CLAUDE.md`'s red line 1 and its working-spec line still need rewording.
- Commit them on the branch as their own commit.
- Before you create the `prereg-phase5-v1` tag, show the user the exact new wording of both lines and get their OK in your session.
```

The build session then asked the author two questions directly, and the author answered both in that session:

```text
Q: Before I tag `prereg-phase5-v1` on branch `phase-5a-monitoring`: may I commit this exact new wording for two lines in CLAUDE.md (the working-spec line and red line 1)? See the preview.
A: Approve wording

Q: The Phase 5a pre-registration is drafted, uncommitted, at 01-the-bet/pre-registration-phase-5.md. Once tagged it can never be edited. May I commit and tag it as it stands? It fixes: reference steps 30-34; feature PSI (fires when a quarter of the 93 local features reach 0.25); KS D ≥ 0.10 on Arm A and Arm B scores and on node degree; label rate |z| ≥ 3 as a check only; combined rule fires when 2 of 3 families agree; success means lag ≤ 2 steps and at most 1 false alarm in 8 stable steps. Its 'What I expect' section is my draft written in your voice: scores fire first, features late or never.
A: Approve and tag
```

### PRD v3 accepted, relayed by the coordinating session

The author's words, in reply to "Accept PRD v3 with the two wording fixes?": "Accept with fixes". The coordinating session relayed the fixes:

```text
Please make these changes in `prds/prd-v3.md` on `phase-5a-monitoring`:

1. **Requirement 23:** it says "no build step" and then "Built by a `make` stage", which contradict each other. Replace "no build step, framework, CDN or server" with "no build tooling, framework, CDN or server". The brief meant no JavaScript tooling, not no `make` stage.
2. **Detection-lag row in Success metrics:** it currently reads "Time steps from the known shift at step 43 to the first step at which a drift signal, or the combined rule, fires". Make it match the pre-registration's definition: the first step from 43 onwards at which the signal or the combined rule fires, minus 43, reported as not detected if it has not fired by step 49. As written, a false alarm before the shift could be read as a negative lag.

Then:
- Remove the "[in review]" marker and its italic note, because the author has accepted v3.
- Commit this as its own commit on the branch.

This changes the PRD only, not code that writes results, so it does not affect the running clean-clone run. Merging and pushing still wait for the user.
```

### Two explorer fixes, relayed by the coordinating session

The author's words, in reply to "Send the two layout fixes to the Phase 5 session?": "Yes, send them". The coordinating session relayed them:

```text
I opened `site/explorer.html` as committed at 0c7cfa1 in a browser at about 1,211 x 908 pixels, served from a copy, in dark mode, and found two faults:

1. **Labels are cut off at laptop width.**
   - Arm comparison chart: the right-hand verdict labels are clipped at the panel edge, for example "-13.2 pts, B higher, outside the noise ban" and "-11.4 pts, A higher, outside the noise ban".
   - Cost per true positive chart: the left-hand row labels lose their first characters, for example "lus graph features, before the shift", "rm D, GraphSAGE, before the shift" and "A, local features only, after the shift".
   - You reported fixing clipped labels in both charts, so they probably still clip below the width you checked at.
   - Please make the label space follow the longest label, or wrap it, and check at 1,200 and 800 pixels wide as well as your earlier width.
2. **Precision at k is hidden along with the drift signals.**
   - "Precision at k and the drift signals, step by step" renders only "results/drift-detection.json is not in this build, so this section is empty".
   - Precision at k per arm by time step, with the shift at step 43 marked, is already in the committed results. It should draw on its own, and the aligned drift panels should be added only when `drift-detection.json` is present.
   - The empty-state note should then cover only the drift panels.

Both are page and rendering changes only. They don't touch code that writes results, so the clean-clone run is unaffected. Commit them on `phase-5a-monitoring`. Merging and pushing still wait for the user.
```

The build session's finding: the page committed at `0c7cfa1` had been built before the last layout fixes to the template, and the copy test compared only the embedded results, so it passed. Fixed in `e4e2db3`, with a test that compares the whole page with a fresh build.

### GitHub Pages, relayed by the coordinating session

The author's words, in reply to "Should the merge also publish the explorer on GitHub Pages?": "Yes, add Pages". The coordinating session relayed the request:

```text
Why: GitHub shows `site/explorer.html` as source, so a visitor can't see the charts without cloning. Pages lets the README link straight to the page.

What to prepare on `phase-5a-monitoring`, alongside the rest of the record:
- **A deploy-only workflow under `.github/workflows/`.** It publishes the committed `site/` folder to Pages on pushes to `main`.
  - It must not run the pipeline, fetch data or need the Kaggle key. The page it serves is the committed, tested build of `results/`.
  - Pin each action to an exact version, in the same spirit as `requirements.txt`.
- **A README link to the Pages URL of the explorer.** Say it is the same page `make explorer` builds, and that it makes no network calls when viewed.
- **Record the decision** in `change_log.md`, and in the README's engineering section where the explorer's trade-off is described.
- **Check `CLAUDE.md`'s technical constraints.** Static hosting of a page with no network calls should fit "Static. No server, no API keys, no network calls at view time". If you read it differently, stop and say so.

What still waits for the user:
- Turning Pages on in the repository settings (source: GitHub Actions) is a repo settings change. Do it only when the user approves the merge and push, and ask in the same request, naming the change.
- Merging and pushing still wait for the user, after the clean-clone run reproduces.
```

### A redirect for the Pages root, relayed by the coordinating session

The author's words, in reply to "Add a redirect so the Pages root address opens the explorer?": "Yes, add redirect". The coordinating session relayed the request:

```text
What to add:
- **`site/index.html`:** a minimal static page that sends the root address to `explorer.html`.
  - Use a relative `<meta http-equiv="refresh" content="0; url=explorer.html">` plus a plain link to `explorer.html`, for readers whose browser doesn't follow the refresh.
  - No script, no network calls and no figures.
- **The build:** if `make all` or `make explorer` cleans or rebuilds `site/`, make sure `index.html` survives, or have the explorer stage write it.
  - If the whole-page test or the copy test lists `site/` files, update it so the redirect page doesn't break `make test`.
- **The record:** mention it in the drafted change-log entry and the README's repo tree, and add the request to `PROMPTS.md` word for word.

This touches no code that writes results, so the clean-clone run is unaffected. Commit it on `phase-5a-monitoring`. Merging, pushing and turning Pages on still wait for the user.
```

### The build session's final report

```text
Phase 5a is finished and committed on `phase-5a-monitoring`. Nothing is merged or pushed, and Pages is not turned on. The clean-clone run at `e5a9f80` reproduced every earlier result: only timings, the figures derived from them and floating-point noise changed. The drift result and the record are in `2fa6f22` and `49cba2a`; this log is the last commit.

## What was measured
- **The question:** could a detector that needs no labels have flagged the shift at step 43, early and without false alarms? The signals, thresholds and success bars were tagged as `prereg-phase5-v1` before any detector code existed.
- **Signals:** the share of local features with a stability index of at least 0.25; Kolmogorov-Smirnov D on Arm A's scores, on Arm B's scores and on node degree; label rate as a labelled check that never triggers. Each arm's combined rule fires when two of its three families fire at the same step.
- **Read together:** detection lag after step 43, and false alarms over the eight stable steps, 35 to 42. A within-step bootstrap of 1,000 resamples gives each figure's stability; paired intervals call differences only.

## The two detector numbers
- **Arm A's combined rule:** not detected by step 49, with 1 false alarm in 8 stable steps. It fails on lag, and the false-alarm result is fragile.
- **Arm B's combined rule:** not detected by step 49, with 1 false alarm in 8. It fails on lag, and both results are fragile.
- **Neither meets both criteria** (lag of at most 2 steps, at most 1 false alarm in 8). Nothing was tuned afterwards.
- **The prediction was wrong.** Label rate fired at step 43 and no unlabelled signal fired before it, which is one of the two pre-registered ways to be wrong. Arm B's scores fired at the same step.

## What the explorer shows
- **One self-contained page**, `site/explorer.html`. All 19 result files are embedded unchanged and checked against their SHA-256 in the browser; the page computes no metric.
- **A gate statement generated from provenance:** every result was written at `e5a9f80` from a clean tree, all match `prereg-v1`, the drift result also matches `prereg-phase5-v1`, and Gate 2 passed for every result built on features.
- **The charts:** precision at k per arm by step, with the shift marked and each drift signal in an aligned panel, showing its threshold and where it fired. Also the arm comparisons with intervals, and modelled cost per true positive per arm before and after the shift, with a table behind each chart.
- **Reproducible:** `make explorer` on a fresh clone rebuilt the committed page byte for byte. The Pages workflow is ready but does nothing until Pages is on.

## What I would not claim
- **That this detector would catch another shift, or gradual drift.** It was evaluated on one abrupt shift whose timing and effect were known before the pre-registration.
- **That node degree alone is the better detector.** It fired at step 46 with no false alarms, but it is not the pre-registered rule, and picking it now would be choosing on the test steps.
- **That label rate is a good alarm.** It has no delay in this dataset, which it would have in production.
- **That the combined rules rarely raise false alarms.** That rests on one count over eight steps, and it is fragile.
- **Anything about payments data.** This is a cryptocurrency transaction graph.

## Also
- **No decision-log row:** no production decision maps to an offline detector evaluated on one event.
- **Fixed after the run, no figure changed:** the README and explorer now say which pre-registered clause made the prediction wrong, and the gate statement no longer reads "1 commits".
- **Known edge, recorded and not fixed:** `results_io`'s uncommitted-code check does not exclude `site/explorer.html`, so a second run in the same tree before committing would mark its results as written from uncommitted code. A clean clone is unaffected.
- **For the author:** the README drift block and deliverable rows 24 and 25 are marked [in review].

## Waiting for the user, in one request
- **Merge** `phase-5a-monitoring` into `main`.
- **Push** the branch, `main` and the `prereg-phase5-v1` tag to GitHub.
- **Turn on GitHub Pages** in the repository settings, with GitHub Actions as the source. Turn it on before the push to `main`, or run the workflow once by hand afterwards.
```
