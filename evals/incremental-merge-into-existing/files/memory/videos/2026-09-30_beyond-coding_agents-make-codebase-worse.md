---
id: vKT59uoByXc
url: https://www.youtube.com/watch?v=vKT59uoByXc
title: "Why Coding Agents Keep Making Your Codebase Worse"
channel: Beyond Coding
speakers: [Dex Horthy (HumanLayer), Patrick Akil (host)]
published: 2026-09-30
captions: manual
processed: 2026-12-09
---

# Why Coding Agents Keep Making Your Codebase Worse

## TL;DR
SlopCodeBench shows agents degrade codebases as they extend them feature by feature, and maintainability isn't improving with new models. So a human still has to guard maintainability. Horthy is skeptical that deterministic tools or demo videos can replace that. His team's workflow: one-shot small changes, small overnight janitor-bot PRs, and research → design → plan for big work. Rules: read your own code before review, own what you ship, get design docs reviewed early, and parallelize less.

## Contributed
- New: #agents-degrade-codebases, #dont-mortgage-the-codebase, #humans-review-maintainability, #read-before-review, #author-owns-what-ships, #review-design-not-just-code, #review-comments-that-teach, #taste-comes-from-scars, #aim-for-2-4x, #zoom-in-planning, #grill-pipeline-for-pm-specs, #one-shot-small-changes, #checkpoint-large-work, #throw-away-and-retry, #wait-for-thorough-research, #one-most-important-thing, #avoid-overnight-mass-execution, #janitor-bots, #background-agents-for-small-work, #tool-improve-codebase-architecture, #gate-expensive-models, #subscription-maxing-is-not-the-goal, #cross-provider-subagents
- Merged into: #drop-mandatory-review (the AMP no-PR example; ownership culture)
- Contested: #drop-mandatory-review (via #humans-review-maintainability)

## Critical read
Solid operating experience from a team that ships with agents and works with enterprises of 100+ engineers. The workflow percentages (50–60% one-shot, ~10% bots, ~30% RPI) are his own estimates. Conflict of interest: HumanLayer sells an agent-collaboration product built around this workflow (design docs, research pipelines), and he sponsors some of the SlopCodeBench research. The SlopCodeBench numbers come from a single benchmark. Caption uncertainties: model names ("Astra/Astro", "fable", "soul") are left as heard. "Dario … AMP" (the team that dropped PRs) and the benchmark author "Gabe or Lansky" are unverified. "psychometric complexity" corrected to cyclomatic complexity, "ghost" to Ghostty. "a map as a skill" may refer to a Matt Pocock skill.
