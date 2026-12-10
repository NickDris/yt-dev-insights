# Testing and verification

Tests, TDD, behavioural and architecture tests, benchmarks and evals as ways of knowing code is right. Wiring checks into the agent's loop goes in ecosystem/harness-and-guardrails.

## Tests as agent feedback

### behavioural-tests-as-feedback · workflow — Generate behavioural tests from the spec before any code, and use their failures as the agent's feedback
1. Write the specification and use it as the starting prompt.
2. Generate the full suite of behavioural tests up front, TDD-style.
3. Let the agent implement, with test failures fed back automatically (→ #guardrail-feedback-loop).
In Buetow's experiment, spec-driven development alone failed: within minutes the agent drifted wherever the spec left room for interpretation, and re-tuning the spec broke when he switched models. Adding the behavioural tests as feedback made it work, but only in some harnesses (→ #harness-over-model). A fine-grained behavioural specification matters more than a polished prose spec. It's the TDD idea that if you keep the tests you can rebuild the software.
Sources: W1uG25of2t0 @07:21 @09:14 @28:39 @29:21

### test-every-behaviour-and-bug · practice — Write a test for every behaviour you care about and every bug you fix; generating them costs almost nothing now
There's no longer a reason to skip tests: have the agent generate them from the behaviour you want. A small, focused piece of code like a test is far less likely to be generated wrong than a whole service. Tests are also a step toward removing humans from review (→ #drop-mandatory-review).
Sources: W1uG25of2t0 @25:49 @26:24

### architecture-unit-tests · practice — Enforce module dependencies with architecture unit tests
Architecture tests (ArchUnit-style, available in many languages) only check which modules depend on which, so they run in milliseconds. Use them to forbid things like the UI calling the database directly instead of going through the business layer. When a diagram of an agent-built system shows connections that make you angry, turn each one into a new architecture test. → #strict-module-boundaries
Sources: W1uG25of2t0 @14:07 @14:40
