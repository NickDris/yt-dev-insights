# Tools and models

Named tools, models, MCP servers, harnesses and products, and what practitioners think of each. One entry per tool (id: tool-<name>).

## Harnesses and models

### harness-over-model · claim — The harness matters more than the model
The harness supplies the tools, the prompting and the memory layer, and executes tool calls, so it changes results a lot. In one experiment (spec plus up-front behavioural tests as feedback), the same top frontier model succeeded in one harness and failed in another. Which harness wins keeps changing: Claude Code at one point, Codex for implementation work later. Models also differ in "personality": some follow instructions closely, others fill in gaps you left. The industry conversation moved from models to harnesses during 2025–26.
Sources: W1uG25of2t0 @06:46 @06:57 @08:04 @37:36

### dont-standardize-on-one-harness · practice — Avoid locking a team or organization to a single harness or model; keep experimenting
Engineers want to systematize, and organizations want to pick a product and run with it for five years, but releases change the picture every few months. Evidence comparing harnesses says one tool won't keep you at the edge. If you're stuck with one (say, a company-wide GitHub Copilot mandate), find the tasks it's actually good at, such as PR descriptions or debugging, and use it for those. The playing field is level now: small teams can experiment as well as big companies.
Sources: W1uG25of2t0 @08:04 @08:38 @36:54 @38:09 @30:03

### gate-the-expensive-model · practice — Make the most expensive model opt-in by request rather than the default for everyone
In large organizations, people use the biggest model for everything. Some teams ban the top model (Claude Fable at the time) by default, standardize on the next tier (Opus), and grant temporary access to Fable for a specific justified task.
When: organizations paying per token at scale.
Sources: vKT59uoByXc @11:32 @12:09

### cross-provider-orchestration · practice — Let one provider's model orchestrate another provider's models as subagents when the mix suits the task
HumanLayer mixes models: Fable orchestrating OpenAI subagents, the reverse, or Opus throughout, depending on the task. To have Claude orchestrate OpenAI models today, tell it to call the Codex CLI. They're building harness support because the pattern works well.
Sources: vKT59uoByXc @36:44 @37:21

## Specific tools

### tool-semgrep · tool — Semgrep: pattern-based static rules that turn your code-review preferences into agent feedback
Lets you write rules for specific code constructs, beyond regex, and fail the build with a message. Recommended as the first guardrail to try. Usage: → #corrections-become-guardrails.
Sources: W1uG25of2t0 @11:38 @39:16

### tool-ralph-loop · tool — Ralph loop and `/goal`: keep an agent iterating until a condition is met
A Ralph loop reruns the agent repeatedly, with feedback as input on each iteration. Claude Code and Codex now ship a `/goal` command that appears functionally equivalent. Usage: → #guardrail-feedback-loop.
Sources: W1uG25of2t0 @10:23 @11:06

### tool-slopcodebench · tool — SlopCodeBench: a benchmark of how well models maintain a codebase across successive feature checkpoints
Coding benchmarks come in families. SWE-bench is a single small PR from a real repo, graded by held-out tests. Marathon benchmarks rebuild a whole product (4–400-hour tasks). Cognition's style adds a judge model that checks codebase conventions. All of them give the whole problem up front. SlopCodeBench instead builds greenfield and then adds features over 3–10 checkpoints, which is closer to real work. It's slow and expensive to run, so few labs report it. It's one benchmark from one academic lab, partly sponsored by HumanLayer. Findings: → #agents-degrade-codebases.
Sources: vKT59uoByXc @01:16 @01:49 @02:56 @04:39

### tool-improve-codebase-architecture · tool — "Improve codebase architecture" skill (Matt Pocock): an agent-led refactoring pass
Proposes architectural refactors to a codebase. Useful, sometimes enough to say "just do the first three". Its value comes mostly from a human steering which refactors to take (→ #maintainability-needs-human-review).
Sources: vKT59uoByXc @25:45

### tool-grill-me · tool — Grill-me / teach-me skills: make the agent interrogate you, or teach you, instead of building
Used to sharpen product specs (→ #grounded-product-specs) and to learn a new domain before building (→ #learn-before-delegating).
Sources: vKT59uoByXc @14:56, mkN4uRZYPfs @15:56

### tool-humanlayer · tool — HumanLayer: a collaboration layer for agentic engineering in large teams
Dex Horthy's company. It packages research → design → plan workflows, artifacts and agent sessions for teams of 100+ engineers, aiming to "raise the floor" so a staff engineer's way of working can be shared with the whole team. Planned features include voice-call transcripts as task artifacts. The speaker is selling it.
Sources: vKT59uoByXc @06:36 @15:30 @31:48 @32:27
