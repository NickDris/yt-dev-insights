# Planning and specs

What happens before the agent writes code: research, specs, design docs, scaffolding and confirming shared understanding.

## Zoom-in planning

### zoom-in-planning · workflow — Plan big features by zooming in (research, then design, then a structure plan) so each level removes failure modes before any code
You'll never one-shot a big feature, and no five-hour planning meeting produces a perfect plan. The goal is to cut the agent's possible bad solutions at each altitude, so rework ends up at 0–10% instead of the 25–75% common with one-shotting.
1. Research: have the agent research the codebase for the request (in a large codebase this takes 10–20 minutes). Then let a separate session, which doesn't know the ticket, work from that research.
2. If the request is ambiguous and large, write product requirements first.
3. Design doc: the end state, meaning where we're going rather than how. Let each team customize the template (e.g. required questions at the top). There's no universal definition of spec vs plan.
4. For large work, add a structure/plan doc: the order of changes, how each step will be checked, and possibly a stacked-PR breakdown (→ #checkpoint-large-work). Skip it for medium work.
5. Implement, with subagents where useful.
At any level you can throw the work out and go back up a level (→ #throw-away-and-retry). The code stays the source of truth, not the plan. Get the design doc reviewed (→ #review-design-not-just-code).
When: changes too large to one-shot (→ #one-shot-small-changes).
Sources: vKT59uoByXc @08:13 @09:14 @09:49 @35:18 @36:05

### ask-for-agents-understanding · practice — Before a complex task, ask the agent to explain what it understands you're trying to do
"Tell me your understanding of what we are trying to do" shows the gap between what you meant and what the model understood. It also shows how different models interpret instructions differently.
Sources: W1uG25of2t0 @32:02

### grill-pipeline-for-pm-specs · workflow — Give product people a pipeline that researches the repos and grills them, instead of letting them generate long AI specs
Unguided, a PM prompting AI produces a ten-page document that is detached from how the code actually works, and the team can't stand reading it.
1. The PM, with repos checked out or a GitHub MCP, types a two-sentence request.
2. The agent researches across all repos and pulls the relevant handful into one context.
3. It interrogates the PM, grill-me style: what problem are we solving, how will we measure success or know to abandon it, should it work this way or that way.
4. Steer the output with skills: concise, visual, written for humans.
This raises the floor for teams that have no opinion yet on how to write specs with AI.
When: larger orgs, many repos.
Sources: vKT59uoByXc @13:42 @14:17 @14:56
