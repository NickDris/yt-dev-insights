# Memory templates

Starting shapes. Keep the entry heading and `Sources:` line exact, because `scripts/register.py` parses them. Everything else is free-form.

**Kinds:** `practice` (do this) · `anti-pattern` (avoid this) · `heuristic` (if/then decision rule) · `workflow` (a step-by-step way of working) · `mental-model` (a way of thinking about it) · `tool` (a named tool, model, MCP or product) · `claim` (an empirical assertion or prediction).

## memory/topics/<area>/<topic>.md

```markdown
# <Topic title>

<One sentence: what belongs in this file and what doesn't (point to the neighbouring file for that).>

## <Sub-theme>

### read-before-review · practice — Read your agent's code yourself before asking anyone to review it
Reviewers shouldn't be the first human to read agent output. Expect to rewrite part of it, or throw it out and go back to the design; that's cheaper than a reviewer finding it.
When: any team with code review.
Sources: vKT59uoByXc @37:21

### huge-scaffolded-runs · practice · ⚖️ — Give agents the largest possible chunk per run, but only inside a hand-built scaffold
Agents one-shot well and change existing code badly, so minimize the iterative edits they make. This only works after deep scaffolding (folders, signatures, core types, module docs) and confirmed shared understanding.
When: solo or small-team greenfield work.
Contests: #checkpoint-large-work — whether the human steps in during implementation or only before it.
Sources: mkN4uRZYPfs @1:01:19

### guardrail-feedback-loop · workflow — Run deterministic checks when the agent stops and feed failures back until they pass
1. Stop hook runs a script: formatter, linters, Semgrep rules, architecture tests, behavioural tests.
2. Each failure message is written as an instruction to the agent ("X is forbidden here; do Y instead").
3. A Ralph loop or `/goal` keeps the agent fixing until everything passes.
4. A rule gets added whenever the same correction comes up twice (see → #review-comments-become-rules).
Sources: W1uG25of2t0 @05:22 @09:10
```

Entry rules:
- The heading is the idea, stated so it could be pasted into a CLAUDE.md as-is: practices and heuristics in the imperative, anti-patterns as "Avoid X", claims as an assertion.
- The body is the distilled knowledge: how, why, and the caveats, in a few sentences or numbered steps. It doesn't narrate who said what. When a new source adds something, fold it into the body.
- `When:` only if the idea's scope matters (team size, greenfield/brownfield, project lifespan).
- `Contests: #id — <what the disagreement hinges on>` on both sides of a disagreement, with `· ⚖️` in both headings.
- `Sources:` lists the video IDs the entry came from. A timestamp is optional; add one when it helps someone find the passage.
- Reference another entry with `→ #id` rather than restating it.
- `Aliases: #old-id[, #older-id]` on an entry that absorbed duplicates, just above `Sources:`. It lists the IDs merged into it, including any the absorbed entry already carried, so old links still resolve. A merged-away ID is never reused.

## memory/videos/<date>_<channel>_<slug>.md

A source record, not a second copy of the knowledge.

```markdown
---
id: vKT59uoByXc
url: https://www.youtube.com/watch?v=vKT59uoByXc
title: "Why Coding Agents Keep Making Your Codebase Worse"
channel: Beyond Coding
speakers: [Dex Horthy (HumanLayer), Patrick Akil (host)]
published: 2026-09-30
captions: manual        # manual | auto
processed: 2026-12-09
---

# <Title>

## TL;DR
2–4 sentences: the core argument.

## Contributed
- New: #read-before-review, #checkpoint-large-work, #janitor-bots
- Merged into: #agents-degrade-codebases, #throw-away-and-retry
- Contested: #huge-scaffolded-runs (via #checkpoint-large-work)

## Critical read
How far to trust it: evidence behind the claims (measured, sustained experience or anecdote), where it applies, conflicts of interest (e.g. the speaker sells the tool), caption uncertainties.
```

## memory/INDEX.md

```markdown
# Video index

Ledger of every processed video. The video ID is the dedupe key.

| ID | Date | Channel | Speakers | Title | Note | Gist |
|---|---|---|---|---|---|---|
| vKT59uoByXc | 2026-09-30 | Beyond Coding | Dex Horthy | [Why Coding Agents Keep Making Your Codebase Worse](https://www.youtube.com/watch?v=vKT59uoByXc) | [note](videos/2026-09-30_beyond-coding_agents-make-codebase-worse.md) | One-line gist |
```

## memory/sources.md

```markdown
# Sources

## Channels
- **Beyond Coding** (host: Patrick Akil): long-form practitioner interviews.

## Speakers
- **Dex Horthy**: CEO, HumanLayer. Credible on: context engineering, enterprise rollout. Interests: sells an agent collaboration product.
```
