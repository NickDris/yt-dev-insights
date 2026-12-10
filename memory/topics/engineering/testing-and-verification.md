# Testing and verification

Tests, TDD, behavioural and architecture tests, benchmarks and evals as ways of knowing code is right. Wiring checks into the agent's loop goes in ecosystem/harness-and-guardrails.

## Tests as the agent's specification

### behavioural-tests-before-code · practice — Generate behavioural tests from the spec before any implementation, and use their failures as the agent's feedback
A detailed spec alone didn't work: the agent drifted from it within minutes wherever there was room for interpretation. A full suite of behavioural tests written up front, with the spec only as the starting prompt and test failures fed back automatically (→ #guardrail-feedback-loop), was the first time one practitioner saw TDD's promise work: the tests define the software well enough to rebuild it. Generating tests is reliable because each test is a small piece of code, so the chance the model gets one wrong is far lower than for "build me a microservice". Fine-grained behavioural specification beats detailed prose specs (→ #specs-are-shared-understanding).
Whether it worked depended on the harness, even with the same frontier model (→ #harness-over-model).
Sources: W1uG25of2t0 @07:21 @26:24 @28:39 @29:21

### test-every-bug · practice — Turn every bug you fix into a test; with agents there's no reason left to skip tests
Writing tests used to cost time. Now you describe the behaviour and generate the test, so capture as much behaviour and functionality in tests as you can. Each one becomes part of the automatic feedback that lets humans step out of line-by-line review.
Sources: W1uG25of2t0 @25:49

### architecture-tests · practice — Enforce module dependency rules with architecture unit tests, and add one whenever the agent wires modules in a way you'd forbid
Architecture tests only inspect the dependencies between modules, so they run in milliseconds. Example rule: the UI must never access the database directly, only through the business-logic layer. Have the agent draw your system's dependency diagram. Every connection that enrages you becomes a new architecture test. Wire them into the stop hook with your other guardrails (→ #guardrail-feedback-loop).
Sources: W1uG25of2t0 @14:00

### mutation-testing · practice — Add mutation testing on top of agent-written unit tests
Unit tests are fallible, and an agent can write tests that pass without pinning down behaviour. Mutation testing checks whether the tests actually catch changes to the code. It is very heavy on CPU, so budget for it. A related idea: static analysis that starts from your original scaffold and measures how much of it is still standing (→ #scaffold-before-agents).
Sources: mkN4uRZYPfs @1:09:51 @1:10:37
