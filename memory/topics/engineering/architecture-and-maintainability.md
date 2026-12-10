# Architecture and maintainability

Codebase structure, modularity, technical debt and how code quality holds up over time. Testing goes in testing-and-verification; review process in code-review-and-ownership.

## How agents affect code quality

### agents-degrade-codebases · claim — Coding agents make a codebase worse the longer they iterate on it unattended
Agents are good at one-shotting a fresh, fully specified problem and bad at evolving existing code: they patch over an old concept instead of ripping it out, re-implement things that already exist, and lose track of how a piece fits the rest of the application. The result is duplication, cohesion problems and god objects. SlopCodeBench (from Gabe Orlanski's lab at the University of Wisconsin) measures exactly this. A model builds something greenfield and then has to extend it through 3–10 checkpoints without seeing the whole problem up front. Failing tests trend upward for every model, and frontier models scored only about 15–16.5% in 2026. Everyday version: one practitioner had an agent review a compiler's list feature after a month of agent-driven work and found it had been implemented five times. Model releases have improved computer use and greenfield generation far more than maintainability. "Agents write code; they don't engineer an application."
→ #scaffold-before-agents, #huge-scaffolded-runs and #maintainability-needs-human-review are the responses.
Sources: vKT59uoByXc @00:54 @03:28 @26:58, mkN4uRZYPfs @12:14 @18:25 @38:51 @1:01:19

### dont-mortgage-the-codebase · anti-pattern — Avoid accepting sloppy agent code on the bet that a future model will clean it up
"By the time it matters it'll be the next model's problem" was a common bet a few model generations ago. Several generations later, maintainability has barely moved, and nobody can predict when it will. Labs are optimizing for other frontiers. Keep the codebase healthy with today's tools.
Sources: vKT59uoByXc @04:39 @27:37

### code-is-context · mental-model — Treat code quality as agent context: messy code confuses the agent working on it next
Even if no human ever reads the code, the next agent run reads it. Vibe-coded structure eventually makes the agent confuse itself. Keeping code simple and easy to change matters as much as it always did, now for two audiences. Enforce it with guardrails (→ #corrections-become-guardrails) rather than hoping for it.
Sources: W1uG25of2t0 @12:53

### firm-module-boundaries · practice — Give agents clear module boundaries and interfaces they are not allowed to change
Modularity limits how far agent mess spreads: a messy module behind a stable abstraction is tolerable, but agents left alone create interconnections between modules that a human never would. Define the boundaries and interfaces yourself (→ #scaffold-before-agents) and enforce them mechanically (→ #architecture-tests).
Sources: W1uG25of2t0 @13:29 @14:40

## Languages and runtimes

### deterministic-languages-for-agents · claim — Agent-written software will need more deterministic languages with no heap and bounded loops
A speculative view from a compiler builder. With no pointers or dynamic allocation, all data is laid out at startup as records, accessed by offset, and loops are bounded. That makes running code easy to reason about, fast, and safe on memory-bounded targets such as satellites and robots. It also makes a borrow checker unnecessary. He pictures three layers: a human layer of natural language plus light structure, an intermediate visual or audio explanation layer you can challenge, and one deterministic runtime. Agents write Rust competently but slowly, and don't split the code the way he would.
When: forward-looking opinion, not current practice.
Sources: mkN4uRZYPfs @21:02 @25:58
