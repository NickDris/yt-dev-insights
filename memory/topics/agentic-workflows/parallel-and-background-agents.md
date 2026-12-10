# Parallel and background agents

Running several agents at once, worktrees, best-of-N, subagent orchestration, and agents that run unattended (overnight, ticket-to-PR).

## How much to parallelize

### limit-work-in-progress · heuristic — Run fewer things in parallel and always know your one most important thing
End-to-end throughput is higher with less in flight, as always in engineering. Planning ten things, running them overnight and spending the morning reviewing leaves half of them stuck days later. Keep one most important task. When it unblocks, drop whatever you're doing, even mid-prompt. Everything else just fills the wait. Async waits are fine when they buy quality (a 15–20 minute research run). Rapid context switching is not. "Parallelize like poker, not a slot machine": one hand at a time, with focus.
Sources: vKT59uoByXc @38:35 @39:07 @42:40 @43:22

### stay-in-one-context-while-waiting · practice — While an agent works, switch to related work on the same project, not to another project
Agent-heavy work causes real burnout: constant stimuli, and context switches every time an agent takes 20 minutes. Discipline helps. Treat the harness and guardrails as a second project alongside the product and alternate between the two, or open another session on the same codebase to interrogate it. Hard switches between projects end with asking the agent "what did we do in the last half hour?"
Sources: W1uG25of2t0 @20:26 @21:11 @21:50

## Orchestration patterns

### conversational-main-agent · practice — Keep your main agent conversation-only and let it spawn subagents for all file changes
An agent that can edit files tends to turn every question into "should I implement that in your project?", which makes it useless for thinking. Configure the main agent in an "open mode" that never touches code or the machine. It only discusses, teaches you, and learns from you, writing what it learns back to the knowledge store (→ #graph-context-harness). Once it's confident it understands (→ #confirm-understanding-first), it spawns subagents to do the work. You can still run several such main loops in parallel.
Sources: mkN4uRZYPfs @57:49 @58:25 @59:01 @59:42

### best-of-n-worktrees · workflow — Run several agents on the same task in separate worktrees and have another agent merge the best parts
1. Create three branches or worktrees.
2. Let three agents implement the same task independently.
3. Ask a fourth agent to compare what they did and merge only the good parts.
You go wide cheaply and keep the lessons from every variant.
Sources: mkN4uRZYPfs @41:11

### observe-subagent-handoffs · practice — Make subagent handoffs visible so you can see where the work drifts
Built-in subagents give zero introspection into what the orchestrator tells them. Have the agent spawn subagents in separate terminals (or log the handoffs) so you can read the messages. Drift often starts right at the first handoff, and watching agents talk to each other teaches a lot about orchestrating them.
Sources: W1uG25of2t0 @32:42 @33:15

## Unattended agents

### janitor-bots · workflow — Run small overnight "janitor" agents that move the codebase toward a declared end state
A control loop like a thermostat: declare what should be true of the codebase, and each night agents open small PRs that move it closer. Examples: refactors, fixing a React Doctor rule, migrating endpoints from the old framework to the new one. About 10% of HumanLayer's merged PRs come from these.
1. Keep each PR tiny. Big ones never get merged.
2. Have a handful of PR types, each with its own label.
3. Allow at most one open PR per label. If yesterday's is unmerged, that type doesn't run tonight (Kanban-style WIP limit, and it avoids fixing the same thing twice).
Hill-climbing on well-defined goals suits overnight work. Feature work mostly doesn't (→ #limit-work-in-progress).
Sources: vKT59uoByXc @33:40 @34:14 @34:56 @38:35

### background-agents-small-vs-big · claim — Ticket-to-PR background agents are easy for small changes; the hard, valuable problem is collaborating on big ones
Slack-to-PR or ticket-to-PR agents for copy changes and small fixes are a hack-week project (Ramp and Brex have published theirs). For bigger work, the agent's PR comes back partly wrong and is hard to fix after the fact. The value is in aligning before it builds. Large enterprises, with years of history, hundreds of repos and complex dev environments, hit much more friction with cloud agents than monorepo teams do. Remote agents are still where things are heading, for collaboration and for closing the laptop.
Sources: vKT59uoByXc @05:49 @06:36 @07:15
