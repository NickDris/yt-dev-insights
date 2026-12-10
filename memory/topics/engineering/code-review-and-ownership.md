# Code review and ownership

How code gets reviewed and who owns what ships, including review bottlenecks, PR size and design-doc review.

## The review bottleneck

### review-is-the-bottleneck · claim — Code review has become the bottleneck now that agents generate code faster than people can review it
The old process worked because code arrived no faster than humans could review it. With roughly 10x more code (Google reported 50% AI-written code in 2025 and was pushing for 75%), review blocks and burns out senior engineers. Cognitive debt grows as people stop understanding their own codebase. Big companies publish their productivity gains but rarely say how they handle this.
Sources: W1uG25of2t0 @00:36 @04:37 @25:17

### risk-tiered-review · practice — Require stricter, senior review for critical systems and lighter review elsewhere
After outages and revenue loss from AI-generated code, Amazon introduced policies requiring senior-engineer review for certain systems before merge or deploy. Expect this to become normal: write down which code may be "YOLO'd" and which (billing, say) may not.
Sources: W1uG25of2t0 @01:57 @23:36

### replace-review-with-guardrails · heuristic · ⚖️ — Move line-by-line review into deterministic guardrails, and put human review on the spec and architecture
"Stop doing code reviews" as a serious goal. Every check a reviewer would apply mechanically becomes a cheap, deterministic guardrail the agent must pass (→ #guardrail-feedback-loop, #corrections-become-guardrails). Human attention moves to validating architecture and specs up front (→ #review-the-design-not-just-the-diff). For what's left, a specialized review agent scans the changes for violations of your architecture and shows the human where to look. Automating the existing PR process ("Copilot reviews every PR") is not the same thing: it scales the old process without evidence it improves quality (→ #vertical-not-horizontal).
Contests: #maintainability-needs-human-review — whether deterministic checks plus an up-front spec can stand in for human judgement on maintainability, or only on correctness.
Sources: W1uG25of2t0 @02:55 @04:37 @24:08 @25:49

### maintainability-needs-human-review · heuristic · ⚖️ — Keep a human reviewing for maintainability: screenshots, videos and linters only prove correctness
Code gets read for two reasons: to check it's correct and to check it's maintainable. Agent demos (screenshots, videos of the feature) and deterministic tools cover correctness. Linters such as cyclomatic-complexity limits block large categories of slop. But no prompt or deterministic tool has yet been shown to drive maintainability without a human in the loop. Refactoring skills help when a human steers them ("no, refactor it this way"). Taste comes from years of being burned (→ #build-taste-deliberately), and models don't have it yet.
Contests: #replace-review-with-guardrails — whether deterministic checks plus an up-front spec can stand in for human judgement on maintainability, or only on correctness.
Sources: vKT59uoByXc @24:20 @25:15 @25:45

## Before and during review

### read-before-review · practice — Read your agent's code yourself before asking anyone to review it
Reviewers shouldn't be the first human to read agent output: "don't just make me read your agent slop." On your own read, expect to rewrite a good part of it, or to throw it out and go back to the design (→ #throw-away-and-retry). That's cheaper than a reviewer finding the problems. Sometimes it's perfect.
When: any team with code review.
Sources: vKT59uoByXc @37:21

### review-the-design-not-just-the-diff · practice — Get review on the design doc or spec before the code, and show reviewers the upfront work behind a PR
Feedback is cheapest early. Architecture objections ("this should not be a separate table") arrive much faster on a one- or two-page design doc than on a finished PR, and it's easier to fix things before merge than after. Make design-doc review something authors *want* rather than a mandatory gate. Teams using spec-driven frameworks review mainly the specification, with checks that the code follows it. When code is cheap, reviewers want to see the expensive part: the upfront thinking and the agent conversation behind the change, plus where new complexity landed rather than every line.
Sources: vKT59uoByXc @23:15, W1uG25of2t0 @24:08 @26:58, mkN4uRZYPfs @1:06:42 @1:09:15

### keep-changes-reviewable · practice — Have agents write less code per change so humans can still review it
If the volume of code is why review and collaboration are collapsing ("LGTM" with no comments), ask the agent to write less: keep features small and add review steps, as you would in a normal iterative cycle with people. Changes too big to validate afterwards also stop you learning from what was done. Automated PRs especially need to be small: "if the PR is too big, it never gets merged" (→ #janitor-bots).
Sources: mkN4uRZYPfs @1:07:23 @1:08:05, vKT59uoByXc @34:14

### you-own-what-you-merge · practice — Treat yourself as the sole owner of whatever you push, whoever reviewed it or wrote it
"The reviewer approved it too, so we're both guilty" is wrong: the author owns it, including bugs found later. Culture beats process. Dropping mandatory pull requests (as Amp reportedly did, pushing straight to main) only works in a team whose culture already forbids pushing slop. If you try it, keep optional review for when you want it. The opposite failure is "cognitive surrender": letting the agent take the wheel so that failures are the agent's fault. Accountability stays with the person.
Sources: vKT59uoByXc @21:31 @22:07, W1uG25of2t0 @22:26
