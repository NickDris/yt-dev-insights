# Execution and task sizing

How big a chunk to hand an agent, when to one-shot vs checkpoint, when to throw work away, and staying in the loop while it runs.

## Sizing the work

### one-shot-small-changes · heuristic — If a change is under a couple of hundred lines, skip planning and one-shot it
Not one-shot to perfection: prompt it, test it, send a couple more prompts. At HumanLayer this covers 50–60% of work. Larger or context-heavy work goes through planning (→ #research-design-plan).
Sources: vKT59uoByXc @33:40

### huge-scaffolded-runs · practice · ⚖️ — Give agents the largest possible chunk per run, but only inside a hand-built scaffold
Agents seem trained for one-shot generation rather than iterative change, so minimize the iterative edits they make (→ #agents-degrade-codebases). Go as huge as possible, a whole feature set and runs of up to 12 hours with subagents. This only works after deep scaffolding (→ #scaffold-before-agents) and confirmed shared understanding (→ #confirm-understanding-first). Peek into the worktree after an hour or two, and abort early if it's going wrong (→ #throw-away-and-retry).
When: solo or small-team work where you design the scaffold yourself.
Contests: #checkpoint-large-work — whether the human steps in during implementation or only before it, and whether big agent output can be reviewed at all.
Sources: mkN4uRZYPfs @1:00:49 @1:01:19 @1:02:45 @1:04:27

### checkpoint-large-work · practice · ⚖️ — Break large agent work into checkpoints and verify each before the agent continues
It's much easier to ship 10,000 lines if you check them every thousand. Get each slice to 90%, fix the 10%, move on. Debugging 10,000 broken lines at the end means a huge surface area and more mental effort. Plan the order and how you'll verify each step, possibly as stacked PRs with the first mergeable piece identified. "I don't want to wake up to 10,000 lines of code."
Contests: #huge-scaffolded-runs — whether the human steps in during implementation or only before it, and whether big agent output can be reviewed at all.
Sources: vKT59uoByXc @36:05 @36:44 @38:35

### match-rigor-to-intent · heuristic — Decide whether a project is for fun, learning, experiment or product, then decide how much to scaffold and read the code
If the goal is fun, or a quick outcome such as a prototype or a game-making harness for friends, a 100% vibe-coded app is fine: don't look at the code, throw it away and try again. If you'll go long and deep on it, or it has to become a product, put in the scaffold and review effort. Unclear intent is why it's now so easy to start many projects and finish none. Keeping projects at several rigor levels side by side (pure vibe, TDD with guardrails, multi-service) is also a good way to compare methods.
Sources: mkN4uRZYPfs @05:06 @39:56 @40:33, W1uG25of2t0 @30:44

## When output is wrong

### throw-away-and-retry · workflow — If you don't recognize or understand agent output, throw it away and retry from a fresh context
Code is cheap, so iterate fast and throw away often. People underestimate this option.
1. Do all work in a git worktree so discarding is free.
2. Scan the output for recognition rather than doing a full review: is everything you expected there, following your scaffold? If not, it has left the scaffold and will bite you later.
3. Revert, close the agent, and start a fresh context: "previously this and this went wrong; how do we make sure it doesn't happen?"
4. Find what you got wrong, usually ideas clashing in the scaffold or the conversation. Fix it there, and harden it into a script or stricter scaffold if you can (→ #corrections-become-guardrails).
5. Retry. Usually the second attempt works, occasionally the third.
Throwing away also applies one level up: on reading the code, sometimes the right move is back to the design (→ #read-before-review, #research-design-plan).
Sources: mkN4uRZYPfs @40:33 @1:03:17 @1:04:27 @1:05:01, vKT59uoByXc @37:58 @38:30
