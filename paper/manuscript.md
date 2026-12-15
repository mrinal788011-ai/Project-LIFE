# Project LIFE: A Developmental Architecture for Adaptive Learning, Emergent Behaviour and Autonomous Artificial Agents
Mrinal Das — provisional affiliation: NIELIT Ropar, India
Working manuscript — 15 December 2026; not submitted.

## Abstract
We propose a CPU-oriented experimental framework for studying developmental learning in bounded artificial environments. Two agents with equivalent initial capacities and independent experience streams are intended to acquire skills through a limited curriculum followed by autonomous interaction. The framework investigates resource regulation, intrinsic motivation, episodic recall, knowledge revision and eventual grounded communication. Existing component prototypes motivate controlled comparisons, but integrated performance and generalization remain to be established. We outline reproducible evaluation and external safety controls. No claim of consciousness or general intelligence is made.

## Introduction
A developmental approach asks how competencies accumulate through experience rather than assuming a complete policy at initialization. LIFE aims to study interactions among learning mechanisms under explicit resource and safety constraints. Its proposed contribution is an integrated experimental testbed, not a claim that the individual algorithms are novel.

## Related work
Bellemare et al. (2016) extend count-based exploration using pseudo-counts derived from density models [1]. LIFE's small tabular prototypes instead permit direct visit counting. Pathak et al. (2019) investigate exploration through model disagreement [2], an alternative to visitation-based novelty. Tang et al. (2017) study count-based exploration with state hashing [3]. These works motivate comparisons rather than establish novelty for LIFE.

Watkins and Dayan (1992) establish convergence of tabular Q-learning under specified stationary Markov assumptions [4]. The revision benchmark instead uses immediate reward estimates in a changing contextual bandit; the convergence theorem does not apply. Sutton (1990) already integrates learning, planning and reactive execution in Dyna [5], including adaptation to changing environments. LIFE therefore cannot claim novelty merely from combining learning components.

Garivier and Moulines (2011) analyze discounted and sliding-window upper-confidence policies for abruptly changing bandits [6]. Recency-based adaptation is thus established prior art. LIFE's cue-specific FIFO estimator is not sliding-window UCB: it lacks confidence bonuses and uses epsilon-greedy exploration. A future comparison should include contextual sliding-window UCB and discounted estimates, with identical pre-generated cue streams and repeated change points.

Lazaridou, Peysakhovich and Baroni [11] learn a communication code in referential games. Kottur et al. [12] show that task success alone does not establish compositional or interpretable language. LIFE's current fixed symbolic testimony is therefore a control condition, not evidence of emergent language.

## Research questions
1. Does need-gated novelty improve exploration at a matched survival rate?
2. Does bounded episodic recall improve adaptation relative to value learning?
3. Does grounded perception transfer to unseen resource layouts?
4. How do independent learning histories influence cooperation and communication after teacher withdrawal?

## Proposed methodology
Use paired random seeds, frozen-policy held-out evaluation, random and learned baselines, component ablations, and seed-level uncertainty intervals. Record source commit, environment, command, raw outputs and failures. Compare survival, coverage, adaptation latency, memory use and communication success. Separate exploratory tuning from confirmatory evaluation. Henderson et al. [7] document reproducibility and reporting problems in RL; Agarwal et al. [8] advocate interval estimates and robust aggregate metrics. LIFE uses seed-level uncertainty rather than treating correlated training episodes as independent replicates. Future multi-layout evaluation should use stratified bootstrap intervals and report performance distributions. These are methodological precedents, not evidence of LIFE's effectiveness. The proposed agents Adam and Eve have equal initial capacities; names do not imply biological sex or consciousness.


### Generalization and practical NPC evaluation (proposed)
Cobbe et al. [9] demonstrate the importance of separating training and test environments in game-like RL benchmarks; Procgen [10] extends this approach across 16 environments. LIFE should distinguish renamed familiar features from unseen layouts and unseen feature combinations. Source inspection of life/origin.py at commit 6d758d03be03a00a8d48882700d3ee717297a956 (blob ed494b52d01f4b2c9380761067db9d1f26c511a6) shows that berry, pebble and cactus reuse exactly the three training feature vectors. The evaluation therefore measures greedy recall of known affordances, not zero-shot generalization to novel observations. The two agents share an environment RNG stream but maintain separate estimators; their outcomes should not be counted as independent experimental seeds. No new execution is claimed here.

For the adaptive NPC demonstration, predefine disjoint layout seeds, freeze policy updates during zero-shot testing, and separately measure online adaptation after a task change. Compare a fixed scripted policy, uniform random actions and a conventional learned policy under identical observation/action interfaces and decision budgets. Report success rate, adaptation regret, p50/p95 decision latency, peak memory and invalid actions, with paired seed-level intervals. A scripted policy with access to hidden state is an oracle ceiling, not a fair baseline. Record checkpoint version and safety-stop outcomes; commercial utility and performance thresholds remain to be validated.

## Results
### Knowledge revision: reproduced exploratory benchmark
Exact source blob f50a8ad3dd574054ae6bf88e1b1f12e56f35ea3a executed with Python 3.13.5 on Linux x86_64 on 15 December 2026. Across 20 seeds, 200 decisions per mode, mean accuracy before change / immediately after / final 20 decisions was 84/6.5/79.25% for full-window recall, 84/10/83.25% for recent recall, and 84/6.25/57.75% for incremental value estimation. These reproduce the historical log. The baseline labeled q is a contextual bandit update, not a sequential planning benchmark. All policies use epsilon .2. Seed pairing is imperfect because policy-dependent RNG consumption changes subsequent cues; future tests should pre-generate cue streams and separate action RNG. The eight-record window is heuristic, and no uncertainty intervals or held-out validation are yet available. See evidence/20261215-revision.md. A second execution on 15 December 2026 independently checked the Git blob hash and reproduced all nine aggregate values; see evidence/20261215-revision-recheck.md. Other historical numerical claims remain pending reproduction except adaptive curiosity below.

### Adaptive curiosity: reproduced exploratory benchmark
On 15 December 2026 the exact source blob 745914b04c45688ee47ae66fc24001622f7388a3 reproduced all nine logged aggregates (20 seeds, 100 episodes per condition). No/constant/gated curiosity yielded survival 78.75/48.55/73.85% and mean episode coverage 6.8475/7.483/7.532 cells. Gated minus constant survival was +25.3 percentage points (approximate unadjusted 95% paired t interval +18.69 to +31.91); gated minus no curiosity was -4.9 points (-8.26 to -1.54). Coverage difference versus constant was +0.049 cells (-0.251 to +0.349), so superior exploration over constant curiosity is not established. Versus no curiosity coverage increased by 0.6845 cells (0.381 to 0.988). These post hoc intervals use seed-level means, not individual episodes as independent observations. Episode length confounds coverage; future frozen-policy tests should report fixed-budget and per-step metrics. See evidence/20261215-adaptive-recheck.md. The gate is heuristic and results are training-only.

### Social testimony: source audit (15 December 2026)
The inspected life/eden_social_trial.py blob ab2e004d3924242ce73d067ce7a9747b2844f5f3 gives the sender exact cell state and the receiver a fixed decoder; exactly one of two cells contains a resource. Honest messages therefore guarantee success by construction. No policy or trust update is learned. Historical numerical totals remain pending independent execution. Claude's audit also reports a transfer floor effect and an optimistic-initialization confound in the revision comparison; these are external reviewer findings pending independent reproduction, not new LIFE results. The reproduced revision aggregates above do not establish an advantage of recall over fairly initialized value learning.

For the NPC demonstration, compare silent, unconditional testimony, adaptive reliability and scripted policies with identical observation budgets. Pre-generate sender reliability changes and resource streams; evaluate frozen policies on held-out layouts separately from online adaptation. Measure task success, post-change regret, verification cost, calibration, p95 decision latency and peak memory. Proposed engine-neutral interface: bounded observation and message input, action output, reset and checkpoint operations; stop remains external. Acceptance requires improvement over scripted and conventional baselines on a predeclared utility metric within a measured target-machine budget, with no invalid actions or safety-gate failures. Numerical thresholds remain undecided. No commercial readiness claim.

### Cost-sensitive testimony: updated source audit (15 December 2026 UTC)
At repository commit 71f28c631356ffd344edd0a0b61f6797211174fa (social trial blob db859d8fbcfe1a4af4e36ce7ccb02a96dea88955), each sender samples silence and transmission four times each, then freezes the action with greater cumulative reward (ties favor silence). Separate training and evaluation seeds are supported. This supersedes the earlier no-learning description for the newer version only. The decoder and message semantics remain fixed; this is a two-action bandit-like selection problem, not protocol acquisition. Foerster et al. [13] previously demonstrated learned protocols in cooperative partially observable tasks using RIAL and DIAL; LIFE's fixed-code experiment is a simpler control, not a replication or novelty claim.

Analytical reference (not execution): under independent uniform resource placement and random fallback, expected per-tick utility is 50 for silence, 100-c for honest transmission, and 75-c/2 for resource-only transmission at cost c. With four silent training samples, K successful silent choices has Binomial(4, 0.5) distribution under the idealized independent sampling model. The learned sender transmits iff 400-4c > 100K. Thus theoretical transmission probabilities at costs 0, 25, 50, 75, 100 are respectively 15/16, 11/16, 5/16, 1/16, 0. At cost 25 the expected regret relative to the best fixed policy is 25*5/16 = 7.8125 points/tick; at cost 75 it is 25/16 = 1.5625. These predictions expose finite-sample and tie-breaking effects and are not measured performance. Validate on disjoint seed pairs with paired intervals, report all costs including the break-even point, and compare with the cost-aware scripted policy (send below 50, silence otherwise). No learned policy can exceed this reference in expectation under the stated environment assumptions.

The development log logs/2026-12-15T1834Z-replay-rewards.md reports 1280 replay rows checked in 0.153 s. This is developer-reported replay fidelity, pending independent reproduction, not decision latency or evidence of improved utility. NPC acceptance should separately measure end-to-end p95 decision latency, peak memory, and utility on structurally different layouts with uncertain observations. No target hardware or safety validation is implied.


### Reliability evaluation and verification coverage (15 December 2026 UTC)
Source audit of life/eden_social_trial.py, blob e784a53b51ef2134cda67a5b8539844dcb49d5b3: the verified field is populated only when the receiver visits the claimed cell. With honest hazard messages the decoder deliberately visits the opposite cell, so those messages receive no verification label despite the two-cell constraint making their truth inferable. Missing labels are action-dependent; treating them as false or dropping them without reporting coverage can bias reliability estimates. The sent and delivered claim fields permit offline evaluator truth labels but must not be exposed as privileged information to a learning receiver. In the current trial, confidence is fixed at 1.0, not a calibrated prediction. No adaptive trust is demonstrated.

For a future bounded NPC test, record prediction before action, verified outcome, verification mechanism (direct, inferred, or unavailable), and verification cost. Use the binary single-event Brier score mean((p-y)^2), adapted from Brier [14] (the original categorical sum has twice this value for binary outcomes). Report score on evaluator-known labels separately from agent-observed labels, verification coverage by claim type, and net task utility. Compare constant trust, cumulative Beta-Bernoulli estimation and discounted estimates with identical observation budgets and paired reliability-change schedules. Include an oracle only as a ceiling. Hold out structural layouts where visiting another cell does not necessarily verify the claim. Proposed metrics are not results. The replay log at logs/2026-12-15T1834Z-replay-rewards.md was re-read: 1280 rows and 0.153 s remain developer-reported, not independently reproduced. No new execution in this audit.

## Safety and limitations
Finite episodes and bounded memory precede persistent operation. External latched emergency stop, OS-enforced isolation and target-machine verification are release gates. No unrestricted host access, network access or self-modification. Current component experiments do not establish integrated developmental intelligence.

## References
[1] Bellemare et al. (2016). Unifying Count-Based Exploration and Intrinsic Motivation. NeurIPS. https://arxiv.org/abs/1606.01868
[2] Pathak et al. (2019). Self-Supervised Exploration via Disagreement. ICML. https://proceedings.mlr.press/v97/pathak19a.html
[3] Tang et al. (2017). #Exploration: A Study of Count-Based Exploration for Deep Reinforcement Learning. NeurIPS. https://arxiv.org/abs/1611.04717

[4] Watkins, C. J. C. H., & Dayan, P. (1992). Q-learning. Machine Learning, 8, 279–292. https://www.ece.uvic.ca/~bctill/papers/learning/Watkins_Dayan_1992.pdf
[5] Sutton, R. S. (1990). Integrated Architectures for Learning, Planning, and Reacting Based on Approximating Dynamic Programming. ICML, 216–224. https://doi.org/10.1016/B978-1-55860-141-3.50030-4

[6] Garivier, A., & Moulines, E. (2011). On Upper-Confidence Bound Policies for Switching Bandit Problems. Algorithmic Learning Theory, LNCS 6925, 174–188. https://doi.org/10.1007/978-3-642-24412-4_16

[7] Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D., & Meger, D. (2018). Deep Reinforcement Learning that Matters. AAAI 32(1). https://doi.org/10.1609/aaai.v32i1.11694
[8] Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A. C., & Bellemare, M. (2021). Deep Reinforcement Learning at the Edge of the Statistical Precipice. NeurIPS 34. https://proceedings.neurips.cc/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html

[9] Cobbe, K., Klimov, O., Hesse, C., Kim, T., & Schulman, J. (2019). Quantifying Generalization in Reinforcement Learning. ICML, PMLR 97, 1282–1289. https://proceedings.mlr.press/v97/cobbe19a.html
[10] Cobbe, K., Hesse, C., Hilton, J., & Schulman, J. (2020). Leveraging Procedural Generation to Benchmark Reinforcement Learning. ICML, PMLR 119, 2048–2056. https://proceedings.mlr.press/v119/cobbe20a.html

[11] Lazaridou, A., Peysakhovich, A., & Baroni, M. (2017). Multi-Agent Cooperation and the Emergence of (Natural) Language. ICLR. https://openreview.net/forum?id=Hk8N3Sclg
[12] Kottur, S., Moura, J., Lee, S., & Batra, D. (2017). Natural Language Does Not Emerge ‘Naturally’ in Multi-Agent Dialog. EMNLP, 2962–2967. https://doi.org/10.18653/v1/D17-1321

[13] Foerster, J., Assael, I. A., de Freitas, N., & Whiteson, S. (2016). Learning to Communicate with Deep Multi-Agent Reinforcement Learning. Advances in Neural Information Processing Systems 29. https://proceedings.neurips.cc/paper/2016/hash/c7635bfd99248a2cdef8249ef7bfbef4-Abstract.html

[14] Brier, G. W. (1950). Verification of Forecasts Expressed in Terms of Probability. Monthly Weather Review, 78(1), 1–3. https://doi.org/fp62r6 (publisher metadata verified 15 December 2026 UTC).
