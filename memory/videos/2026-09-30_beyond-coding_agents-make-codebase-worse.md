---
id: vKT59uoByXc
url: https://www.youtube.com/watch?v=vKT59uoByXc
title: "Why Coding Agents Keep Making Your Codebase Worse"
channel: Beyond Coding
speakers: [Dex Horthy (CEO, HumanLayer), Patrick Akil (host)]
published: 2026-09-30
captions: manual
processed: 2026-12-10
---

# Why Coding Agents Keep Making Your Codebase Worse

## TL;DR
SlopCodeBench gives evidence that models degrade codebases over successive changes, so don't count on a future model to clean up today's slop. Deterministic tools and demo videos verify correctness but not maintainability, which still needs human taste. Horthy describes his team's real mix: about 50–60% one-shot small changes, about 10% overnight janitor PRs, and about 30% shipped through a research → design → plan process with checkpoints. He argues for 2–4x gains and limited parallelism over the hype.

## Contributed
- New: #agents-degrade-codebases, #dont-mortgage-the-codebase, #maintainability-needs-human-review, #read-before-review, #checkpoint-large-work, #one-shot-small-changes, #research-design-plan, #grounded-product-specs, #janitor-bots, #limit-work-in-progress, #background-agents-small-vs-big, #realistic-productivity, #build-taste-deliberately, #gate-the-expensive-model, #cross-provider-orchestration, #tool-slopcodebench, #tool-improve-codebase-architecture, #tool-humanlayer
- Merged into: #specs-are-shared-understanding, #review-the-design-not-just-the-diff, #keep-changes-reviewable, #you-own-what-you-merge, #throw-away-and-retry, #collaborate-with-people-not-just-agents, #tool-grill-me
- Contested: #maintainability-needs-human-review vs #replace-review-with-guardrails; #checkpoint-large-work vs #huge-scaffolded-runs

## Critical read
The workflow percentages come from his own team's practice, and HumanLayer sells this workflow to enterprises, so read the "teams of 100+" claims as a vendor speaking. The SlopCodeBench results are real but come from one academic benchmark that HumanLayer partly sponsors. Most anecdotes (the 30k-line PRs, executive posturing) are second-hand. The case against the hype and against heavy parallelism is reasoned rather than measured; he calls for a study himself. Captions garble names: "Gabe or Lansky" is most likely Gabe Orlanski, "Astra/Astro" is an unidentified model, "fable" is presumably Claude Fable, and "soul" is a model reached via the Codex CLI, so probably OpenAI's, name uncertain. "Dario"/"AMP" probably refers to the Amp team; uncertain.
