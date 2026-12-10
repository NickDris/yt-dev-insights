# Harness and guardrails

The machinery around the agent that shapes and checks its output: hooks, loops, linters and static rules, feedback messages, CI. The tests themselves go in engineering/testing-and-verification.

## Guardrails as automated review

### guardrail-feedback-loop · workflow — Run deterministic checks when the agent stops and feed failures back until they pass
Engineer the environment so you don't have to be the human relaying routine feedback. Give the feedback as close as possible to where the code is generated, on the developer's machine rather than in CI after the PR.
1. A stop hook (the harness fires an event when the agent finishes) runs a shell script: formatter, linters, Semgrep rules (→ #semgrep-preference-rules), architecture tests (→ #architecture-unit-tests), behavioural tests.
2. Write each failure message as an instruction to the agent ("X is forbidden here; do Y instead"), the prompt you'd otherwise type yourself.
3. A Ralph loop or `/goal` (Codex, Claude Code) keeps the agent fixing until everything passes.
4. Add a rule whenever the same correction comes up twice (→ #review-comments-become-rules).
Models are surprisingly good at correcting themselves once they're told exactly what's wrong.
Sources: W1uG25of2t0 @05:12 @05:50 @10:06 @11:06

### semgrep-preference-rules · practice — Encode your code-review preferences as custom Semgrep rules
Semgrep matches code constructs, not just text, so it can enforce taste: "no default parameter values in Python signatures" (a big source of review and debugging pain), or "never swallow errors; always propagate them". Each rule fails with a message saying it's against policy and what to do instead. Good first experiment: take one comment you keep making in PRs and turn it into a rule.
Sources: W1uG25of2t0 @11:38 @12:15 @39:16

### review-comments-become-rules · practice — Whenever you catch yourself correcting the same thing twice, turn it into a guardrail rule
Sources of rules: your own questions to the agent ("why did you do it that way?"), teammates' PR feedback, and odd system diagrams. Over time the environment tightens toward your preferences. Keep per-language template projects preloaded with the guardrails you've collected. Have the AI generate the rules: a small check is far less likely to come out wrong than a feature. → #mine-session-logs
Sources: W1uG25of2t0 @12:15 @12:53 @26:24 @31:24 @35:42

### mine-session-logs · workflow — Mine your agent session logs for repeated corrections and turn them into static checks
Ask the agent to analyze your session history (e.g. under ~/.claude) for patterns where you kept reminding it of the same thing. Turn each pattern into a deterministic check. It's quick to package as a skill.
Sources: W1uG25of2t0 @36:17 @36:54

### start-with-guardrails · heuristic — To start agentic engineering in a team, start with static checks, run them locally if the team resists, and measure the difference
Step one: a formatter, a linter, and a few Semgrep rules for the best practices (or anti-patterns) the agent can find in your codebase. If the team pushes back, run the guardrails only on your own code, on your machine. Compare working with and without them. Once you see you're babysitting the agent less, you won't go back.
When: existing production codebases and teams.
Sources: W1uG25of2t0 @34:23 @35:05 @35:42

### horizontal-vs-vertical-scaling · mental-model — Scale AI engineering vertically (teams building their own agent environments), not only horizontally (automating existing steps)
Horizontal: bolt AI onto the existing process, e.g. Copilot auto-review on every PR. Companies do this, but rarely show it improves quality. Vertical: a small specialized team builds and refines a custom environment that makes its agents ship the product the way the team intends.
Sources: W1uG25of2t0 @02:55 @03:15

### visible-subagents · practice — Make subagent handoffs visible, e.g. by spawning each subagent in its own terminal
Built-in subagents give you no insight into what agents tell each other. When the handoffs are visible, you can see the models start to drift at the very first task handoff. Watching agent-to-agent communication was a major source of learning about orchestration.
Sources: W1uG25of2t0 @32:42 @33:15
