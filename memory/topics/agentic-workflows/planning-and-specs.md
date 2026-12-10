# Planning and specs

What happens before the agent writes code: research, specs, design docs, scaffolding and confirming shared understanding.

## Specs and design docs

### specs-are-shared-understanding · mental-model — Treat a spec as a document of shared understanding, not as code the agent will follow exactly
There's no amount of planning that lets you one-shot a big feature. Even a detailed spec leaves room for interpretation, and the agent starts drifting within minutes. Polish the spec until it works and then switch models, and it stops working. The code is the source of truth, not the spec or plan. Specs still matter: they give humans clarity, they're part of product discovery, and they're what you later check the code against ("did we build this, and by our coding principles?"). For steering the agent, fine-grained behavioural tests do more (→ #behavioural-tests-before-code). Every team ends up with its own meaning of "spec" vs "plan" vs "design doc", which is fine.
Sources: W1uG25of2t0 @07:21 @27:34 @28:39, vKT59uoByXc @08:37 @09:49

### research-design-plan · workflow — For work too big to one-shot, zoom in through research, design and plan, eliminating failure modes at each altitude
The aim is not a perfect plan but to cut off as many bad solutions as possible: a one-pager at 25,000ft removes maybe half, a 10,000ft design removes most of the rest. The result needs 0–10% rework instead of the 25–75% typical of one-shotting a large PR. HumanLayer's version (called RPI, later CRISPY, later QRSPI) covers about 30% of what they ship:
1. Turn the request into research questions, then have a *separate* session that doesn't know the ticket research the codebase. On a large codebase this takes 10–20 minutes; let it run async rather than steering it interactively, because then it has 90–99% of the context it needs.
2. For a large or ambiguous change, write a product requirements doc first.
3. Write a technical design doc that separates where you're going (end state) from how you get there. Customize the template per team (e.g. four questions that must be answered at the top).
4. If it's large, write a third doc that orders the work into checkpoints (→ #checkpoint-large-work), or stacked PRs. If it's small but context-heavy, skip this and implement the design.
5. Implement with subagents, then read the code (→ #read-before-review).
At every step you can throw the output away and go back up a level (→ #throw-away-and-retry).
Sources: vKT59uoByXc @08:37 @09:14 @10:22 @35:18 @36:05 @42:40

### grounded-product-specs · workflow — Generate product specs from a short prompt plus automated research across the real codebase, then grill the author
AI-written PM documents tend to be ten-page slop detached from how the systems actually work. What works instead: a technical-enough product person (repos checked out, or a GitHub MCP) gives a two-sentence prompt. A pipeline finds the handful of repos out of hundreds that matter, pulls that context together, then interrogates the person grill-me style. What problem are we solving? How will we measure success, and when do we kill it? Should it work like this or like that? Add skills that keep the output concise, visual and written for humans.
When: larger organizations with many repos.
Sources: vKT59uoByXc @13:42 @14:17 @14:56

## Before the first run

### scaffold-before-agents · workflow — Hand-scaffold the structure, names, types and boundaries before letting an agent implement
Agents brute-force exactly what you ask for right now and ignore how it fits the rest of the application or where it will go next (→ #agents-degrade-codebases). Scaffolding gives them the shape and the priorities. One architect's version takes 20–60 minutes, deeper than he'd advise most people to go:
1. Decide up front what you don't want the agent deciding: the architecture, which services and modules talk to each other, deployment target and storage.
2. Create the folder structure and the projects/crates/packages, with their names.
3. Put a markdown file in each project or folder explaining its boundaries and responsibilities, plus a quick diagram of where functionality lives and how dependencies flow.
4. Write the core files and signatures yourself, especially the central types. Specify exactly what a compiler's token holds (file, line and column span), or the agent invents something you can't reason over.
5. Add examples of the desired behaviour (e.g. sample programs in the language you're compiling).
Then encode as much of the scaffold as rules (→ #architecture-tests). Without scaffolding, projects slow down after a month or two: you stop recognizing your own app, and things like a deploy script silently get abandoned for new ones. The scaffold also becomes what you check output against (→ #throw-away-and-retry, #mutation-testing).
Sources: mkN4uRZYPfs @11:54 @13:33 @17:38 @39:25 @41:46 @1:12:05 @1:12:43, W1uG25of2t0 @15:50

### discover-before-specifying · practice — Explore and prototype with the agent before you commit to a spec or scaffold
Doing the hard work up front needs discovery first. Talk an idea through with an AI for an hour, follow tangents, vibe-code a throwaway prototype or two to learn what good looks like, then fix the spec. Build small proofs of concept of a scaffold and ask the agent whether it would solve the problem. If you build something twice, step back between attempts and decide what to focus on next time. That's the old "build it three or four times" rhythm, compressed.
Sources: W1uG25of2t0 @17:33 @19:18 @20:00, mkN4uRZYPfs @17:04 @37:25 @38:06

### confirm-understanding-first · practice — Make the agent state its understanding of the task, and don't let it start work until it clearly has it
Ask "tell me what your understanding is of what we're trying to do" before any complex task. It shows what the model understood versus what you said, and how different models fill gaps differently. A stricter version: the main agent only converses until it is more than 90% confident it understands, as scored by a small local model running in the background (e.g. Gemma). Only then may it spawn subagents to do the work (→ #conversational-main-agent).
Sources: W1uG25of2t0 @32:02, mkN4uRZYPfs @1:00:16 @1:02:45
