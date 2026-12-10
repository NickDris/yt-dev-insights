# Architecture and maintainability

Codebase structure, modularity, technical debt and how code quality holds up over time. Testing goes in testing-and-verification; review process in code-review-and-ownership.

## How agent code ages

### agents-degrade-codebases · claim — Coding agents make a codebase worse over time when they extend it feature by feature
Most benchmarks hand the model the whole problem up front: SWE-bench (one small PR, pass the tests), marathon "rebuild Excel" tasks, and judge-scored convention checks. SlopCodeBench (a University of Wisconsin lab) is different. The model builds something greenfield, then has to add feature after feature over 3–10 checkpoints without knowing what's coming. Failing tests trend upward for every model. Top scores were about 15% (GPT-5.5 Codex) and about 16.5% (a newer model). Labs seem to be climbing other hills, such as computer use, rather than maintainability, and that last 10% may be as hard as the first 90%. Caveat: it's one benchmark from one lab, slow and expensive to run, and not widely adopted.
Sources: vKT59uoByXc @00:54 @03:28 @04:39

### dont-mortgage-the-codebase · anti-pattern — Avoid accepting sloppy agent code on the bet that a future model will clean it up
"It'll be the next model's problem" was the line in the Claude 3.5/3.7 era, and the next models didn't solve maintainability. You can't predict when they will. Keep the codebase maintainable now. → #agents-degrade-codebases
Sources: vKT59uoByXc @05:23 @27:00

### code-is-context · mental-model — Code quality matters even if no human reads the code, because the code is the agent's context
Sloppy, vibe-coded code eventually confuses the agent itself. Enforce code that is easy to understand for the AI as well as for humans. Simple, easy-to-change code is still what keeps a codebase sustainable.
Sources: W1uG25of2t0 @12:53 @13:29

### strict-module-boundaries · practice — Keep clear module boundaries and interfaces the agent may not change; mess inside a module is then tolerable
Agents tend to create odd cross-module connections that a human never would. Clear boundaries and fixed interfaces contain the damage, and keep the mess isolated behind abstractions. Enforce the boundaries mechanically (→ #architecture-unit-tests).
Sources: W1uG25of2t0 @13:29 @14:40

### architecture-before-implementation · practice — Design the architecture yourself (services, modules, functions) before the agent implements anything, and encode it as rules
Models can't yet do the architecture well on their own. First pin down exactly what you're building. Then sketch the system: the services, the modules inside each, and the functions each module needs. That's everything except the implementation, and it can then be enforced as rules. It's also the main defence against cognitive debt: you lose the ability to reason about a codebase when you no longer understand how its components talk to each other.
Sources: W1uG25of2t0 @15:16 @16:23
