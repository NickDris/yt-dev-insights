# Parallel and background agents

Running several agents at once, worktrees, best-of-N, subagent orchestration, and agents that run unattended (overnight, ticket-to-PR).

## How much to parallelize

### one-most-important-thing · heuristic — Parallelize little: keep one most-important task, and drop everything else the moment it's unblocked
End-to-end throughput is higher when fewer things are in flight and each gets a bit more care ("poker, not a slot machine"). Kick off two or three slow research runs at most. When the top task needs you, go back to it at once, even mid-prompt. Everything else just fills the waiting time.
Sources: vKT59uoByXc @38:35 @39:39 @42:40 @43:55

### avoid-overnight-mass-execution · anti-pattern — Avoid planning many features by day and letting agents implement them all overnight
You wake up to 10,000 lines to review, with things half-landed days later. Plan two things, run them while you watch, and land them the same day. Only narrow hill-climbing work suits overnight runs (→ #janitor-bots). Subscription limits push people toward "max my usage overnight", but most enterprises pay per token (→ #subscription-maxing-is-not-the-goal).
Sources: vKT59uoByXc @38:35 @40:17

### janitor-bots · workflow — Run small overnight "janitor" agents as control loops that move the codebase toward a desired end state
1. Define the properties you want the codebase to have, along a few dimensions (lint rules such as React Doctor, endpoint migrations, refactors).
2. Each night a bot opens a small PR per dimension. It works like a thermostat.
3. Keep every PR small enough to digest. Big PRs never get merged.
4. Kanban limit: at most one open PR per type, tracked by label. If yesterday's isn't merged, that type doesn't run tonight.
About 10% of HumanLayer's PRs come from these bots.
Sources: vKT59uoByXc @33:40 @34:14 @34:56

### background-agents-for-small-work · heuristic — Use ticket-to-PR or Slack-to-PR background agents for small changes only
A Slack-to-PR flow for copy changes and small fixes can be built in a hack week. For bigger work the agent commits to an approach that's hard to fix through PR comments, so align on the design first (→ #zoom-in-planning). Remote agents in large enterprises run into friction: many repos, complex dev environments, and the question of how the agent tests its own work.
Sources: vKT59uoByXc @05:49 @07:15

### interleave-within-one-project · practice — While an agent runs, switch to related work on the same project instead of another project, to limit burnout
Constant stimuli and context switches (an agent can take 20 minutes to reply) cause real exhaustion. Be deliberate about it. Treat the agent's environment (its guardrails) as a side project of the same codebase and work on that while you wait, or open a second session to question the agent about the codebase. If you switch to a different project, you end up asking the agent what you were doing.
Sources: W1uG25of2t0 @20:26 @21:11 @21:50
