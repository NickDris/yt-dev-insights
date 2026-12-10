# Tools and models

Named tools, models, MCP servers, harnesses and products, and what practitioners think of each. One entry per tool (id: tool-<name>).

## Harnesses

### harness-over-model · claim — The harness matters more than the model
The harness supplies the tools, prompting, memory and tool execution. In Buetow's TDD experiment, the same top frontier model succeeded in one harness and failed in another. The best harness keeps changing: Claude Code at one point, Codex for implementation later.
Sources: W1uG25of2t0 @06:46 @06:57 @08:04

### dont-standardize-on-one-harness · heuristic — Don't lock your org to a single harness or model; keep experimenting, and if you're stuck with one, use it for what it's good at
Tools change too fast for five-year standardization, and models have different "personalities": some follow instructions closely, others fill gaps when context is missing. If your org mandates one harness, work out what it's good at (PR descriptions, debugging) and use it for that.
Sources: W1uG25of2t0 @08:04 @08:38 @36:54 @38:09

## Cost and access

### gate-expensive-models · practice — In large orgs, make the most expensive model opt-in, with temporary access granted on request
Teams default to the biggest model for everything. Some companies ban it by default: make the work run on the cheaper frontier model, and let people request time-limited access for specific tasks with a justification.
When: hundreds or thousands of engineers.
Sources: vKT59uoByXc @11:32 @12:09

### subscription-maxing-is-not-the-goal · claim — Using up subscription token quotas isn't a measure of engineering output; enterprises pay per token anyway
"I burned through six Codex subscriptions in a week" usually means games nobody plays. Enterprises, even 15-engineer ones, are on per-token plans for security and data-retention reasons. Subscription-maxing culture comes from how independent builders get access to models, and is likely to fade.
Sources: vKT59uoByXc @19:05 @40:51 @41:27

### cross-provider-subagents · practice — Mix providers between orchestrator and subagents when it fits the task
HumanLayer varies the orchestrator and subagent models by task, including across providers. To get an Anthropic orchestrator driving OpenAI subagents today, tell it to call the Codex CLI.
Sources: vKT59uoByXc @36:44 @37:21
