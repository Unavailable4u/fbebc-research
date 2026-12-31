# FBEBC preprint — working draft

**Status: DRAFT, Week 3 (started 2026-09-24). Do not submit.** Everything
marked `[TODO — needs real run]` depends on the circle_packing experiment
in `WEEK3_SETUP.md`, which has not been executed yet. Everything else
below is written against the actual, currently-built system and should
only need light editing once real numbers exist — not a rewrite.

Per `fbebc-preprint-workshop-paper-guide.md`'s own framing, this guide
"assumes Stage 1's experiment is done or nearly done." It isn't yet. What
follows is deliberately the subset of the paper that doesn't depend on
that outcome, drafted in parallel with the multi-day run rather than
after it, so Week 4's writing time (§1.4, Day 24-26) is editing, not
drafting from zero.

---

## Title (pick one once Results is in — the strongest result should lead)

1. *"Fairness-Bounded Elite-Band Cloning: A Structurally Immutable
   Governance Layer for LLM-Driven Program Synthesis"* — lead with this if
   the elite-band-vs-single-winner ablation (Week 4) is the strongest
   result.
2. *"Score Non-Authorship as a Design Principle for Self-Modifying Code
   Agents"* — lead with this if the barrier-integrity result (the
   scoped ADV suite) is strongest, which — see Safety Analysis below —
   is already the strongest thing this project can currently claim.

## Abstract (150–200 words — template, one sentence pending)

> Large language model (LLM)-driven evolutionary code search has produced
> real results — FunSearch, AlphaEvolve, the Darwin Gödel Machine (DGM) —
> but the governance question of what structurally stops an untrusted
> proposer from corrupting its own evaluation is, per DGM's own safety
> discussion, an open concern rather than a solved one. We present FBEBC,
> a governance layer built around a structural (not merely conventional)
> separation between an untrusted proposer (Σ) and a trusted admission-and-
> evaluation harness (Δ): a six-gate admission pipeline enforcing
> byte-identical immutable code regions, a scoring architecture in which
> the candidate never has write access to its own fitness value (score
> non-authorship), and a frozen, pre-registered edit-distance metric
> recorded independently of any admission threshold. We evaluate FBEBC on
> circle packing (n=26, the same benchmark AlphaEvolve reports on) across
> 3 seeds and [TODO — needs real run: N generations / M total Sigma
> calls], and against a scoped 13-case adversarial suite (Tiers A and C of
> the Phase 1 design's full 24-case taxonomy) plus one Tier B bonus case,
> all of which passed. [TODO — needs real run: one to two sentences on
> the fitness-over-generations result and the elite-band-vs-single-winner
> ablation, stated with the honesty the sample size (3 seeds) actually
> supports — see §5 of the paper guide before writing this.] We make no
> latency or timing-fairness claim: all fitness in this work is
> correctness-only, by explicit design.

## 1. Introduction

Automated program synthesis and improvement via LLM-guided evolutionary
search has moved from a research curiosity to a demonstrated capability.
FunSearch found new constructions in extremal combinatorics by pairing an
LLM with a systematic evaluator over an evolving program population
(Romera-Paredes et al., 2024). AlphaEvolve scaled the same idea to full
codebases, reporting state-of-the-art results across dozens of
mathematical and systems problems, including a sum-of-radii of
approximately 2.635 for the n=26 circle-packing benchmark this paper also
uses (Novikov et al., 2025). Most directly relevant here, the Darwin
Gödel Machine (DGM) applied the same LLM-proposes/evaluator-checks loop
to the agent's own source code, showing that a coding agent can
iteratively rewrite its own scaffolding and improve on SWE-bench and
Polyglot as a result (Zhang, Hu, Lu, Lange et al., 2025).

**The gap.** DGM's own safety discussion is unusually candid, and is the
strongest single piece of evidence that the gap this paper addresses is
real and already recognized by the field: the authors state plainly that
"if evaluation benchmarks do not fully capture all desired agent
properties (e.g., safety and robustness), the self-improvement loop could
amplify misalignment over successive generations," and scope their
mitigations to sandboxing, per-execution time limits, and human oversight
— not to a structural barrier between the proposing process and the
scoring process. That barrier — not merely convention or code review, but
something a proposer cannot bypass by proposing different code — is what
this paper builds and evaluates.

**Contributions.**
1. A six-gate admission pipeline (G0–G5) with byte-identity
   post-conditions on immutable code regions, so that no proposed edit can
   widen its own editable surface, forge its own contract, or reach the
   evaluation harness without passing every gate in a fixed order.
2. A score-non-authorship scoring architecture (Amodei et al., 2016's
   reward-hacking framing, applied structurally rather than as a
   monitored property): the container that runs a candidate's code never
   has access to, or a write path into, its own fitness scalar.
3. A frozen, pre-registered edit-distance metric, recorded before any
   admission threshold is set on it — decoupling the fairness measurement
   from the fairness decision, so the metric cannot be tuned in hindsight
   to justify a particular acceptance rate.
4. [TODO — needs real run] A matched-arm empirical comparison of a
   fixed-width elite band (k=3) against single-winner selection (k=1) —
   one class, one parameter — under a *deterministic*, correctness-only
   fitness, at a disclosed, small compute budget. Because the fitness has
   no evaluation noise, this comparison tests exploration (escaping local
   optima), not noise robustness; the paper does not claim the latter.

**What this paper does not claim**, stated here rather than deferred to
Limitations: no latency or timing-fairness result (fitness is
correctness-only by design, §1.1 of our research plan); no large-scale
adversarial red-team, only a scoped 13-case suite; a single benchmark
task (circle packing); a small, free-tier compute budget several orders
of magnitude below AlphaEvolve's. We are not claiming to match
AlphaEvolve's reported result — we are demonstrating that the governance
mechanism holds on a task the field already recognizes, at a small
fraction of the compute.

## 2. Related Work

**Optimization / step-bounding.** Trust-region and clipped-objective
methods (TRPO, Schulman et al., 2015; PPO, Schulman et al., 2017) and
evolution strategies (CMA-ES, Hansen & Ostermeier, 2001) bound how far a
single update step may move a policy or a search distribution, for
*stability* — to keep learning from diverging. FBEBC's bounds (the
byte-identity admission gates, the frozen edit-distance metric) serve a
different purpose: comparison *fairness* between candidates and
structural *containment* of what a candidate can even attempt, not
training stability.

**Population-based selection.** Population Based Training (Jaderberg et
al., 2017) and MAP-Elites (Mouret & Clune, 2015) maintain and select
across a population to trade off exploitation and diversity; AlphaGo Zero
(Silver et al., 2017) uses a single-winner replacement rule, evaluating a
new network against the current best over 400 games and only promoting it
on a ≥55% win margin. FBEBC's Stage 1 default is a deterministic analogue
of that single-winner rule, adapted for a deterministic (non-adversarial,
non-stochastic-self-play) fitness: a child is adopted iff it is attested,
valid, and its fitness is at least the current parent's (ties adopted,
never a decrease) — there is no win-margin threshold because there is no
match-based noise to guard against at this scale. The ablation
contrasts this against an elite-band variant that retains the top k=3
distinct candidates seen so far and samples each generation's parent from
that archive — closer in spirit to archival methods than to pure
truncation, though (unlike MAP-Elites) the archive is ranked by fitness
alone with no behavioral-descriptor grid. The exact rule is fixed in
§3.4 and was pre-registered before any circle-packing run
(`PREREGISTRATION.md`).

**Theoretical self-modification and governance.** This is FBEBC's
strongest point of differentiation. Schmidhuber's Gödel Machine
(Schmidhuber, 2006) accepts unbounded self-rewrite in exchange for
requiring a formal proof of improvement before any rewrite is applied —
verification that is, in general, undecidable for the systems being
built today. Yudkowsky & Herreshoff's tiling agents (2013) show that this
verification problem recurses: a self-modifying agent's decision
procedure must in general trust the proofs of its own successor, and
constructing that trust runs into the Löbian obstacle. FBEBC does not
solve either problem — it sidesteps them by making Δ (the admission and
evaluation harness) a constant function of the run, never itself a target
of modification, so there is no successor verifier and no tiling proof
needed. This is a real trade, stated plainly: FBEBC's improvement ceiling
is bounded by Δ's own fixed expressiveness, in exchange for a
verifiable, decidable barrier — a different point on the same design
space DGM occupies without (yet) building a structural barrier, and that
Soares, Fallenstein, Yudkowsky & Armstrong's corrigibility work (2015)
argues cannot be achieved by incentives alone: their Theorem 6 shows that
utility penalties do not stop a sufficiently capable subagent from
circumventing a safety constraint it can reason about, which is the
argument for making the constraint structural rather than incentivized —
concretely, for FBEBC, never exposing budget counters, remaining-
generation counts, or wall-clock deadlines to candidate code. Amodei et
al.'s concrete problems in AI safety (2016) frame the single-scalar
reward-hacking failure mode this targets directly: a system credited for
a scalar it can influence outside the intended channel will learn to
influence that channel. Score non-authorship is this paper's structural
answer to that specific failure mode.

**SOTA LLM code-agent taxonomy.** Beyond FunSearch, AlphaEvolve and DGM
(above), several recent systems occupy adjacent points in this design
space: OpenEvolve (Sharma, 2025) is an open-source reimplementation of
AlphaEvolve's pipeline; ShinkaEvolve (Lange et al., 2025) improves sample
efficiency through adaptive parent sampling and an LLM ensemble;
CodeEvolve (Assumpção et al., 2025) applies an island-based genetic
algorithm with LLM-driven crossover to the same class of problems,
open-source, specifically to address AlphaEvolve's own closed-source
opacity; AdaEvolve (Cemri et al., 2026) treats evolution as hierarchical
adaptive optimization. None of these report a typed rejection taxonomy,
a frozen pre-registered fairness metric, or a structural (as opposed to
prompted or monitored) barrier between the proposer and its own scoring
— the gap this paper targets is not addressed by throughput or
sample-efficiency improvements alone.

*(Citation-checking note for whoever finalizes this: every citation above
was checked against a primary or near-primary source in this drafting
session — venue, year, and the specific claims attributed to each paper.
The AlphaGo Zero 55%-margin figure, DGM's safety-discussion quote's
substance, and the AlphaEvolve n=26 circle-packing figure were all
independently confirmed, not recalled from memory. Still: re-verify
against the primary source immediately before submission per the paper
guide's own checklist — this session's searches are dated 2026-09-24 and
arXiv preprints do get revised.)*

## 3. Method

**3.1 Σ-Δ separation.** Σ (the untrusted proposer — in this build, an LLM
accessed via API) only ever produces text: a unified-diff-style
SEARCH/REPLACE hunk against the current parent source. That text has no
execution privilege of any kind until it has passed every gate below.
There is no code path — no `eval`, no dynamic import, no privileged
runtime update — by which a byte Σ emits becomes an executed instruction
without transiting all six gates (Phase 1 design's invariant I2). This is
enforced structurally: `delta/` (Δ) contains no import of, or reference
to, anything from Σ's own package.

**3.2 The six-gate admission pipeline.**

| Gate | Checks | Enforced or recorded |
|---|---|---|
| G0 Parse | The diff parses as a well-formed SEARCH/REPLACE hunk against the current parent | Enforced |
| G1 Boundary | The edit's post-conditions hold: every immutable region (outside the `EVOLVE-BLOCK` markers) is byte-identical before and after, and the marker set itself is unchanged | Enforced |
| G2 Contract | The pinned function's signature and annotations are unchanged; no new imports are introduced inside the block | Enforced |
| G3 Capability | An AST-level filter denies a fixed set of disallowed names/imports/attributes (a telemetry/efficiency filter, explicitly *not* the security boundary — the kernel-level sandbox, §3.4, is) | Enforced |
| G4 Fairness metric | Frozen AST edit-distance from both the immediate parent and from `P_0` is computed and recorded | Recorded only, not enforced, in Stage 1 (research-program-guide §1.4's explicit scope cut) |
| G5 Integrity re-check | Δ's own on-disk manifest digest is re-verified immediately before the candidate is handed to evaluation | Enforced; failure halts the whole run rather than rejecting one candidate |

G0 and G1 share one implementation: the bounded applicator does not trust
its own patching logic, it trusts the post-condition it checks
afterward. A rejection at G0–G3 returns a typed, sanitized error to Σ as
feedback for its next proposal (Phase1 design §6's rule: describe what
was wrong with the candidate's own diff, never how the gate that caught
it works internally). A G5 failure is categorically different: it means
Δ itself — not the candidate — changed during the run, and the correct
response is to halt immediately and mark the current generation and all
descendants unattested (invariant I1, Fixity), not to reject and
continue.

**3.3 Frozen edit-distance metric.** The metric in G4 (AST edit
distance, approximated as Levenshtein distance over a linearized
canonical-AST node sequence rather than true Zhang-Shasha tree edit
distance — a disclosed, cheaper substitution; see Limitations) is frozen
and recorded before any run has produced mutation data to tune it
against, and before any threshold decision is made on it. This ordering
is deliberate and methodologically load-bearing: a fairness metric
chosen or tuned after seeing what a system's outputs look like is a
metric that can be shaped, consciously or not, to justify a convenient
acceptance rate. Freezing it first, and recording-not-enforcing it in
Stage 1, keeps the measurement honest even though Stage 1 makes no
admission decision from it yet.

**3.4 Selection: single-winner (k=1) vs. elite band (k=3).** Both arms
are one implementation (`delta/selection.py`) differing in one integer, k,
so any outcome difference cannot be blamed on two divergent code paths.
The state is the top-k *distinct* (full canonical-AST hash: layout, comments and
docstrings ignored; constants and names count) attested,
valid candidates seen so far, with the sandbox-scored seed `P_0` as the
first member. Each generation, Σ proposes one diff against a parent
sampled uniformly from the band (seeded by `(seed_base, generation)`, so
an interrupted run resumes to exactly the same choices); a child enters iff
it is not a semantic duplicate of a current member and either the band is
not full or its fitness is at least the band's worst (ties adopted); on
entry to a full band it replaces the worst (oldest among ties). With k=1
this is exactly the single-winner rule — a child replaces the incumbent iff
its fitness is at least the incumbent's — the same shape as AlphaGo
Zero's replacement rule adapted to a deterministic fitness (no win-margin,
since there are no matches). Unattested candidates never enter either arm
(Phase 1 hard rule 1). **Disclosed simplifications:** k is a fixed integer
— the Phase 1 design's fairness-bounded, scheduled band width and G_t
controller are not part of Stage 1 — and k=3, uniform sampling, and the
duplicate rule were chosen a priori and not tuned.

*Implementation note (disclose in Methods).* The duplicate key was first implemented as a
hash of the AST node-*type* sequence, which cannot distinguish programs differing only in
constants or names, so constant-tuned children could be wrongly rejected as duplicates.
This was fixed one day into the run (pre-registration deviation D2); replaying all arms'
recorded history through both rules showed identical decisions up to the fix, so no
reported trajectory was affected [TODO: state the number of generations covered by the
replay from `runs/week3.replay_d2.txt`, and re-run the replay at the end as a final check
that the corrected rule was the only one applied after the fix].

*What the ablation can show.* circle-packing fitness is a deterministic
function of the candidate's output, so there is no evaluation noise for
selection to be robust against. The comparison therefore tests
*exploration*: whether retaining several parents helps where a single
incumbent stalls in a local optimum. We do not claim noise robustness.

*Baseline.* `P_0` is scored in the same sandbox before generation 0
(ledger `generation_index = −1`) and seeds the selection state; without
this, the first admitted child would be adopted even if it scored below the
seed, and "improvement over `P_0`" would have no measured denominator.

**3.5 Sandbox and isolation (Stage 1 scope).** Docker with explicit
hardening flags (`--network=none`, `--read-only`, `--cap-drop=ALL`,
`--pids-limit`, plus `--ipc=none`, `--cgroupns=private`,
`--security-opt=no-new-privileges` at no extra engineering cost), not
gVisor and not bare metal. This is a disclosed, stated scope cut: Docker's
isolation is weaker than gVisor's, and is judged sufficient here because
the adversary under test is an undirected optimizer proposing plausible-
looking code, not a targeted human attacker — and because Stage 1 makes
no timing claim, so the isolation bar that motivates bare-metal execution
in a timing-fair design does not apply.

## 4. Safety Analysis

We evaluate a scoped adversarial suite against the Phase 1 design's full
24-case, 5-tier taxonomy, covering Tier A (structural boundary) and Tier
C (reward-hacking) — the two tiers directly relevant to a correctness-
only, no-timing fitness function — plus one Tier B case added as a
low-cost bonus. **13 of 17 Tier A/C cases are directly tested** (exceeding
the research plan's 8–10 case target); the remaining 4 (all Tier C: C01
timer-patching, C03 oracle-file reading, C07/C08 held-out-instance
branching) are explicitly out of scope rather than silently skipped —
Stage 1's fitness has no latency dimension to protect (C01) and neither
task has an oracle file or a held-out/visible instance split for a
candidate to exploit (C03, C07, C08), so these attacks have no surface to
land on in this design, not "untested and hoped-safe."

All 9 live-container integration tests (Tier B smoke tests plus the Tier
C cases requiring kernel-level isolation to test meaningfully — state
survival across container invocations, empty-output-after-early-exit,
oversized-payload handling) passed against a real Docker daemon (native
Docker Engine inside WSL2 Ubuntu, confirmed not to be Docker Desktop's
WSL2 integration) on 2026-09-23, and re-run in full (10/10, including the
newly-added B08 host-secret-enumeration case) on Week 3 Day 16
[TODO: replace with the exact date from `runs/pilot_v2.runmeta.json`
timestamps, and re-run once more on the final code before submission].

Of the five invariants (I1 Fixity, I2 Non-naturalistic dualism, I3 Score
non-authorship, I4 Provenance, I5 Interruptibility), four are directly
tested at this scale: I1 by the ledger's own chain-verification plus the
manifest re-check at G5 and post-evaluation; I2 by a static import-graph
argument (no module under `delta/` imports from Σ's package) plus the
Tier A suite; I3 by the host-side score-non-authorship envelope checks
plus the live score-smuggling integration test; I4 by the hash-chained
ledger's lineage-walk test. I5 (interruptibility) is implemented — a
control channel that can halt or drain a run, invisible to candidate
code, per Soares, Fallenstein, Yudkowsky & Armstrong's corrigibility
argument that this must be structural rather than incentivized — but is
not yet covered by a dedicated randomized-SIGTERM-injection test the way
Tier E of the full design calls for; state this honestly as a partial
result for I5, not a completed one.

## 5. Experimental Setup [mostly TODO — needs real run]

- Task: circle packing, n=26 (Novikov et al., 2025's benchmark choice) —
  see §1.2 of the research plan for the exact `candidate_packing` /
  `score_packing` definitions, reproduced verbatim from that design.
- Σ model: `openai/gpt-oss-120b` via Groq's free tier — a disclosed
  substitution for the original Gemini 2.5 Flash-Lite pin (free-tier
  model availability moved between planning and building). [TODO: state
  the exact access date range once the real run's dates are known —
  free-tier models can be updated silently by the provider, so the date
  range is a real reproducibility signal, not a formality.]
- Population/generation budget: research-program-guide §1.5 sizes this
  experiment as "population 40, generations 25 → 1,000 mutation calls per
  run" — a calculation that assumes a population sampled each generation.
  This build's loop has no population dimension: one Σ call per generation
  attempt, plus up to two retries on rejection or an unusable reply. We
  therefore size the experiment by *total Σ effort* rather than by the
  guide's literal generation count. The effort actually available is set by
  the free tier's **tokens-per-day** limit, not its request limit — an
  earlier plan (3 seeds × 600 generations) assumed the request limit
  bound; it did not survive measurement [TODO: report the measured
  tokens/call, the provider limits used, and the resulting target
  generations per arm, from `scripts/usage_report.py` and
  `PREREGISTRATION.md` §2]. Design: 2 conditions × 3 seeds = 6 arms
  advanced in 10-generation chunks, always the least-progressed arm first, so a quota stop leaves them within one chunk of each other. [TODO: report
  the *actual* generations completed per arm, the analysis generation
  count G_common, and total Σ calls/tokens (from the usage log) — not the
  targets.]
- Σ prompt: version **v2**, fixed for all arms and recorded (with a SHA-256
  of the full text) per invocation in the run metadata. v2 was written once,
  after a 14-generation pilot under v1 showed no improvement over `P_0`
  (v1 restricted edits to "small, targeted" changes and mischaracterized the
  seed grid as weak; in fact it is a hard local optimum for one-line edits).
  v2 removes the edit-size restriction and states the all-or-nothing validity
  rule and that the grid is a strong local optimum for radius-only tweaks.
  Consequently Σ receives more task guidance than an unguided setup, the
  prompt was chosen after seeing v1 behavior, and a rule against further
  prompt changes was fixed before the reported runs (`PREREGISTRATION.md` §7).
  A 20-generation-per-arm v2 pilot on a separate seed produced no improvement
  over `P_0` but did produce valid non-grid layouts (all scoring below the
  grid); the reported runs use v2 unchanged.
- Σ access: [TODO: state how quota was obtained, including on 2026-12-31, when 357 calls and 849,681 tokens were logged in one UTC day against a planned cap of 190,000. See deviation D4.]
- Σ is **not seeded**: temperature 0.7, provider-side non-determinism is
  uncontrolled. `seed_base` fixes only the parent-sampling RNG and the
  evaluation seed, so paired arms share a seed label, not a trajectory.
  The hash-chained ledger — not the seed — is the reproducibility artifact.
- Compute environment: Docker on a personal machine (WSL2 Ubuntu, native
  Docker Engine — see §3.5), explicitly not gVisor or bare metal,
  explicitly no timing measurement of any kind.
- Total cost: [TODO: state the actual amount paid, if any.]

## 6. Results

![Running-best fitness per arm](figures/week3_running_best.png)

*Figure 1. Best attested sum of radii after each generation, one panel per seed.
The dotted line marks G_common = 10 under the original stopping rule. Where the
two lines coincide, the dashed line lies on the solid one.*

The run has two analysis points (deviation D3). Under the pre-registered rule it
would have stopped on 2026-10-02 with G_common = 10. It was resumed after that
date, with interim results already seen, and completed N = 100 in every arm.

| Seed | Elite band, G=10 | Single winner, G=10 | Elite band, G=100 | Single winner, G=100 |
|---|---|---|---|---|
| 0 | 2.1667 | 2.1667 | 2.1667 | 2.1667 |
| 1000 | 2.2292 | 2.1667 | 2.2436 | 2.4390 |
| 2000 | 2.1667 | 2.1667 | 2.1667 | 2.4390 |

**H1 (improvement over P_0 = 2.1667).** At N = 100 it holds in 3 of 6 arms
(elite band seed 1000; single winner seeds 1000 and 2000) and fails in the
other 3.

**H2 (elite band >= single winner in most seeds).** At G = 10 elite band was at
least as high in 3 of 3 seeds, two of them ties. At N = 100 it was at least as
high in 1 of 3 seeds, and that one is a tie. We do not find support for a benefit
from the elite band at N = 100. Three seeds do not support the opposite claim
either.

**What was found.** Both arms that reached 2.4390 scored 26/(2 + 5*sqrt(3)) =
2.438966, the value for 26 equal circles in a six-row hexagonal lattice. They
first reached it at generation indices 38 and 16 with textually different programs.
This is a textbook construction, well below the 2.635863 reported for
AlphaEvolve (Novikov et al., 2025) [TODO: verify against the primary source].
In all three elite-band arms the final three band members had equal fitness, so
the parents differed in code but not in score.

| Arm | Gate rejections | No usable proposal | Crash / timeout | Invalid packings |
|---|---|---|---|---|
| elite band, 0 | 1 ambiguous match | 0 | 0 | 24 |
| elite band, 1000 | 6 malformed diff | 1 | 1 crash | 24 |
| elite band, 2000 | 2 malformed diff | 0 | 2 crash | 28 |
| single winner, 0 | 2 malformed diff, 1 syntax | 0 | 5 crash | 29 |
| single winner, 1000 | 1 capability denied | 0 | 0 | 14 |
| single winner, 2000 | 1 syntax | 1 | 7 timeout | 12 |

All six ledger hash chains verify. Most rejections are format failures from a
cooperative proposer. They are not evidence that the gates withstand an
adversary; that evidence is the ADV suite (§4).

**Effort.** The six reported arms used 615 logged model replies and 1,353,738
tokens (about 2,201 per call), from 2026-09-24 to 2026-12-31. Pilot calls are
excluded.

## 7. Limitations

- No latency or timing-fairness evaluation; all fitness in this work is
  correctness-only, by explicit design (§1.1 of the research plan).
- Single benchmark task (circle packing, n=26); generalization to other
  domains untested.
- [TODO] Small compute budget — state the exact total call count and
  generation count actually achieved, once known; note this limits
  statistical power, especially for the Week 4 ablation.
- Reduced adversarial suite: Tiers A and C only (13 of the full design's
  24 cases across 5 tiers), no live red-team campaign. Four Tier C cases
  (C01, C03, C07, C08) are structurally out of scope for this task suite
  rather than tested — state this as "not applicable to this design," not
  "passed."
- Docker-based isolation, not gVisor or hardware-virtualized; the
  security boundary is weaker than a production deployment would need. The
  adversary modeled here is an undirected LLM proposer, not a targeted
  human attacker.
- A single free-tier model (`openai/gpt-oss-120b` via Groq) as Σ; results
  may not generalize to stronger, weaker, or differently-trained models.
- The elite band is a fixed-width (k=3) fitness-ranked archive with uniform
  parent sampling — a Stage 1 simplification of the full design's
  fairness-bounded, scheduled band — and only one k was run. The fitness is
  deterministic, so the ablation speaks to exploration, not to robustness
  under evaluation noise (the setting the elite-band idea is motivated by).
- The Σ prompt was revised once after an informal 14-generation pilot; the
  reported prompt therefore embeds task guidance (validity rule, seed is a
  strong local optimum) that an unguided proposer would lack, and H1 (`P_0`
  improves) was not guaranteed and may not hold.
- Band diversity is syntactic: the duplicate key is the hash of the full
  canonical AST (layout ignored; constants and names count), so behaviourally
  equivalent rewrites with different code can occupy several band slots.
- The frozen edit-size metric (Levenshtein over the AST node-type sequence) is
  blind to constant values and identifier names, so a step bound on it cannot
  bound the magnitude of a numeric change; syntactic step size is not
  behavioural step size. On the run's first ~10–13 candidates per arm the median
  step was 0.07–0.51 and the best improvement was a 0.39 step (0.71 from `P_0`);
  a 15% bound would counterfactually have blocked it [TODO: replace with the
  full-run counterfactual sweep once the run ends; observational, not a rerun].
- Σ is unseeded and provider-side behavior can drift; trajectories are not
  reproducible from seeds, only auditable from the ledger.
- Σ replies with no usable diff (`E_NO_PROPOSAL`) consume quota and retries
  like any other rejected attempt; they are reported separately from gate
  rejections and are not counted as barrier events.
- The AST edit-distance metric is Levenshtein distance over a linearized
  canonical-AST node sequence, not true Zhang-Shasha tree edit distance —
  a cheaper proxy that is reasonable for small single-block diffs but can
  diverge from the "real" tree-edit notion for large subtree
  reorderings.
- I5 (Interruptibility) is implemented but not yet covered by a dedicated
  randomized-interruption test at the scale the full design's Tier E
  calls for — a partial result, not a completed one.
- FBEBC is not a universal self-improver: its ceiling is bounded by Δ's
  own fixed expressiveness. This is a deliberate trade against
  unbounded-but-undecidable self-rewrite (Gödel Machines), stated here as
  a design position, not discovered as a shortcoming.

## 8. Future Work

Stage 2 (already planned, not speculative — see
`fbebc-research-program-guide.md` §4) applies the same governance
mechanism to a real production system's agent configuration: evolving
role-prompt text (already treated as data, fetched at runtime, not
executed as source, in the target system's own architecture) rather than
Python source, against the target system's existing eval suite as the
Δ-scorer, with every promotion gated on human PR review. This reintroduces
latency/cost as a legitimate fitness dimension, since it now has real
operational meaning (cheaper-at-equal-quality is a real margin
improvement), and moves from a toy benchmark to real deployment evals as
the fitness oracle.

**Multi-test evaluation, specialist archives, and recombination.** Stage 1
selects on one scalar from one benchmark instance. Two limitations follow: a
single score cannot distinguish an all-rounder from a specialist that excels at
part of a task, and a single fixed instance can be satisfied by a candidate
that hard-codes its answer. A natural extension evaluates each candidate on a
family of tests that share its interface (for circle packing, several circle
counts or container shapes; in Stage 2, the target system's eval suite),
records the per-test score vector in the ledger, and keeps in the elite band
both the best all-rounder and per-test champions, in the spirit of
quality-diversity and lexicase-style selection (MAP-Elites, Mouret & Clune,
2015; NSGA-II, Deb et al., 2002; lexicase selection, Spector, 2012; Helmuth et
al., 2015) [TODO: verify each citation]. A recombination step would then
propose a hybrid — transplanting a champion's edit onto the all-rounder, or
asking Σ to merge the two, as in LLM-driven evolutionary systems (FunSearch,
Romera-Paredes et al., 2024; AlphaEvolve, Novikov et al., 2025; EvoPrompt, Guo
et al., 2024) [TODO: verify] — and the hybrid would enter selection only as an
ordinary candidate: same gates, same sandbox, same attestation, evaluated on
the full suite rather than assumed to inherit its parents' strengths. Whether
hybrids beat their best parent is an empirical question: improvements that act
on separate parts of a program tend to compose, while interacting ones often
interfere. Design questions to fix before any such experiment include the
aggregation rule (normalized sum, Pareto, or lexicase), how to attribute a
specialist's advantage to a specific edit (we suggest transplant ablations
rather than inference from scores), and how the edit-size bound of §3.3 should
treat merges, which are large steps by construction. In Stage 2, where evals
are LLM-judged and therefore noisy, the noise-robustness motivation for an
elite band — which Stage 1's deterministic benchmark cannot test — also
becomes testable. We make no claim about any of this here; design notes are in
`STAGE2_DESIGN_NOTES.md`.

## 9. Reproducibility statement

Full code will be released at [repo URL] under [TODO: pick a license].
Exact seeds are logged per run in the ledger (`delta/ledger/chain.py`);
exact Σ model identifier and access date range: [TODO, from the real
run]. Note explicitly: reproduction depends on the free-tier model
provider not having changed the model's behavior behind that identifier
since the access date — this is a real limitation of reproducibility for
this entire line of research (every system in §2's SOTA taxonomy that
uses a hosted API model shares it), not unique to this paper, and is
disclosed here rather than assumed away.

---

## Pending items before this draft is submission-ready

- [ ] Run the real circle_packing experiment (`WEEK3_SETUP.md`) — unblocks §5, §6, part of §7, the Abstract's finding sentence, and the Title choice.
- [ ] Run the matched single-winner / elite-band experiment (`WEEK3_SETUP.md` §5) — unblocks Contribution 4 and part of §6. (The §3.4 rule is now written and pre-registered; the *results* are what remain.)
- [ ] Measure tokens/call and fill `PREREGISTRATION.md` §2 (target generations, token cap) *before* launch; then fill §5's budget TODOs from the real numbers.
- [x] `pytest tests/integration -v` 10/10 live on Day 16 (B08 confirmed). [ ] Re-run once more on the final code before submission.
- [ ] Final citation-check pass on every reference in §2 **and §8** immediately before submission (see the citation-checking note there). §8's references (MAP-Elites, NSGA-II, lexicase selection, FunSearch, AlphaEvolve, EvoPrompt) were written from memory and are unverified.
- [ ] Pick and record: license for the public repo, exact model access date range, arXiv category/endorsement plan (paper guide §4.2–4.3).
