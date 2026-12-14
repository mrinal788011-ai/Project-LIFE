# Project Genesis

## Hypothesis
Two embodied agents can acquire useful skills through guided early education followed by autonomous exploration in a bounded simulated environment. Human-like intelligence and consciousness are not assumed.

## Agents
Two individuals, provisionally Adam and Eve, with male and female avatars, identical learning capacity, independent seeded policies and memories. Personality differences must not be assigned by gender.

## Curriculum
1. Birth: perception, movement, needs and basic feedback.
2. Guided education: demonstrations, object recognition, communication, safety and elementary skills.
3. Assisted exploration: progressively fade demonstrations according to measured competence.
4. Independence: freeze teacher input; continue learning through environmental feedback, social observation and self-selected goals.

## Curiosity
Reward learning progress and reducible prediction error, not raw novelty alone. Penalize repetitive novelty seeking, balance survival and exploration, and test against no-curiosity and fixed-policy baselines. Maintain bounded episodic memory and a learned predictive world model. Allow agents to select experiments and exchange signals within the simulation.

## Implementation
Begin with a seeded CPU-only 2D grid world, two agents, small tabular or neural policies, checkpointing, fixed resource budgets, pause/reset controls and no network or host access for agents. No unrestricted source-code self-modification. Add 3D rendering only after learning is verified. External compute and initial learning rules remain necessary.

## Evaluation
Measure skill retention, transfer to unseen maps, exploration coverage, learning progress, cooperation, survival, teacher dependence, CPU time and memory. Compare guided versus unguided curricula over multiple seeds. Report failures and avoid anthropomorphic claims. No implementation or benchmark results are asserted by this charter.
