# Harness and guardrails

The machinery around the agent that shapes and checks its output: hooks, loops, linters and static rules, feedback messages, CI. The tests themselves go in engineering/testing-and-verification.

## Feedback loops

### guardrail-feedback-loop · workflow — Run deterministic checks when the agent stops and feed failures back until they pass
The goal is an environment that corrects the agent so you don't have to be the human in the loop for common mistakes. Put the feedback as close as possible to where code is generated: on the developer's machine, not in GitHub after the PR.
1. A stop hook (fired when the agent finishes) runs a script: formatter, linters, security checks, Semgrep rules, architecture tests (→ #architecture-tests), behavioural tests (→ #behavioural-tests-before-code).
2. Write each failure message as the instruction you'd have typed: "X is forbidden here; do Y instead." Models are surprisingly good at self-correcting once told precisely what they did wrong.
3. A Ralph loop or a `/goal` command in Claude Code or Codex keeps the agent working until everything passes.
4. Add a rule whenever the same correction comes up twice (→ #corrections-become-guardrails).
Sources: W1uG25of2t0 @05:12 @05:50 @06:23 @10:06 @10:23 @11:06

### corrections-become-guardrails · practice — Turn any correction you make more than once into a deterministic rule the agent must pass
Over time this shapes the environment toward your preferences. Try to move every recurring failure from non-deterministic ("I told it again") to deterministic: a script, a static rule, or a harder scaffold. Where the corrections come from:
- Interrogating the agent about its code instead of reading it ("why did you do it that way?"). Each nonsense answer becomes a rule.
- Human PR feedback from your team.
- Mining your session logs (e.g. `~/.claude` conversation history) for things you repeatedly had to remind the agent of. A skill to do this takes about 15 minutes to write.
- Asking the AI which anti-patterns exist in the codebase, then writing a check that flags them.
Semgrep is the flexible workhorse: pattern rules such as "no default parameter values in Python signatures" (a big source of later debugging pain) or "never swallow errors; always propagate". Having the AI generate the rules is fine, because each rule is small and unlikely to be wrong.
Sources: W1uG25of2t0 @11:38 @12:15 @26:24 @34:23 @36:17 @39:16, mkN4uRZYPfs @1:05:34

## Adoption

### start-with-static-guardrails · workflow — Start agentic engineering on an existing codebase by adding static guardrails, and measure the difference
1. Make sure there's a code formatter and a linter.
2. Ask the AI which anti-patterns the codebase has, and write a few Semgrep rules for them. Start by encoding one or two things you'd normally say in PR review.
3. If the team resists, run the guardrails only locally, on code you wrote (a small script can scope checks to your files).
4. Compare working with and without them. Once you see you're babysitting the model less, you won't go back.
5. Keep a repository of default project setups per language, preloaded with the guardrails that proved useful.
Sources: W1uG25of2t0 @31:24 @34:23 @35:05 @39:16

### vertical-not-horizontal · mental-model — Scale AI engineering vertically: let small teams build custom environments for their agents, rather than bolting AI onto the old process
Horizontal scaling automates the existing pipeline, e.g. "Copilot auto-reviews every PR". It's common, but nobody shows that it improves quality. Vertical scaling lets a small, specialized team build its own tooling and agent environment for its product, refined to how it wants software built rather than applied from a blueprint. The stack: model → agent harness → the environment the harness operates in.
Sources: W1uG25of2t0 @02:55 @03:55
