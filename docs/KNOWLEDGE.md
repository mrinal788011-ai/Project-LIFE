# LIFE Knowledge and Development Protocol

## Knowledge boundaries
Separate innate mechanisms, taught curriculum, experiential observations and independently inferred knowledge. Maintain provenance per record: source (teacher, observation, peer, inference), prerequisites, evidence, confidence, timestamp and revision history. Peer-transmitted teacher knowledge remains teacher-derived. Distinguish facts supplied by the simulator from agent discoveries.

## Education parameters
Configure curriculum allowlist, maximum teacher demonstrations, teacher steps, hint budget, subject depth, competence threshold, evaluation seeds and held-out tasks. Teacher input becomes zero during independence; no automatic external retrieval. Initial pilot: 200 demonstrations per agent maximum, 5000 guided steps maximum, 80% competence on held-out basic tasks before release; if threshold fails, report failure rather than silently extend budget. These are provisional experimental settings, not measured optima.

## Independent learning
Use bounded exploration, prediction-error reduction, learning progress, memory revision and peer exchange. Track teacher-derived versus independently acquired validated skills, transfer, retention, mistakes and resource usage. Do not enforce a fixed percentage of knowledge by deleting discoveries: proportions are evaluation targets, not meaningful universal units of intelligence. Compare several curriculum budgets and no-teacher baseline with matched compute and seeds.

## Knowledge representation
Begin with small structured concepts and action affordances grounded in the simulated world, not a pretrained LLM or encyclopedic dump. Expand curriculum incrementally to arithmetic, communication, physical reasoning and experimental methods. Keep a separate optional reference library with explicit access policies and provenance; accessing a reference is not independent discovery.

## Resource and safety boundaries
Two agents, CPU-first, capped memory and training steps, checkpoints, pause and stop. No host access, external network access or unrestricted source modification by agents. Initial specifications are unimplemented and require empirical validation.
