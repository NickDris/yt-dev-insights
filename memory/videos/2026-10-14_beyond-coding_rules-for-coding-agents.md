---
id: mkN4uRZYPfs
url: https://www.youtube.com/watch?v=mkN4uRZYPfs
title: "Lead Architect Reveals His Rules for Coding Agents"
channel: Beyond Coding
speakers: [Carlos Kelkboom (lead architect), Patrick Akil (host)]
published: 2026-10-14
captions: manual
processed: 2026-12-10
---

# Lead Architect Reveals His Rules for Coding Agents

## TL;DR
Agents are good at one-shotting and bad at iterative change, so Kelkboom hand-scaffolds folders, projects, boundary docs and core type signatures. He then gives agents the largest possible run inside a worktree, and throws the output away if he doesn't recognize it. His main agent only converses and builds a markdown knowledge graph; it spawns subagents to do the work, and only once a local model scores its understanding above 90%. He also worries that collaboration and junior training are eroding.

## Contributed
- New: #scaffold-before-agents, #huge-scaffolded-runs, #throw-away-and-retry, #conversational-main-agent, #best-of-n-worktrees, #graph-context-harness, #diff-before-code, #mutation-testing, #keep-changes-reviewable, #collaborate-with-people-not-just-agents, #learn-before-delegating, #evolve-shared-definitions, #match-rigor-to-intent, #deterministic-languages-for-agents
- Merged into: #agents-degrade-codebases, #confirm-understanding-first, #corrections-become-guardrails, #engineering-moves-upfront, #discover-before-specifying, #review-the-design-not-just-the-diff, #tool-grill-me
- Contested: #huge-scaffolded-runs vs #checkpoint-large-work

## Critical read
This is one experienced architect's personal workflow, mostly on solo projects (compilers, a game engine, a new language). It is strong on how he works but not measured, and he admits he scaffolds deeper than he'd advise. There's some tension within his own advice: go "as huge as possible" when generating, but keep features small so they stay reviewable. The new-language and no-heap section is speculative opinion. He doesn't sell a product. Caption notes: "Simdi" is SIMD, "Gemma for" is probably Gemma 4, "unit test is very favorable" probably means "fallible", and "ray lib" is raylib.
