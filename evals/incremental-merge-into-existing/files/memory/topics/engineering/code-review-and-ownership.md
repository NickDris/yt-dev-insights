# Code review and ownership

How code gets reviewed and who owns what ships, including review bottlenecks, PR size and design-doc review.

## The review bottleneck

### review-is-the-bottleneck · claim — With agents generating most of the code, human code review is now the bottleneck, and it burns out senior engineers
Code used to arrive no faster than people could review it. Now generation is ten times faster or more, so the pressure moves downstream to review, and seniors end up reviewing by hand all day. The side effect is cognitive debt: people stop understanding their own codebase because they have no time, or no wish, to read everything the agents produced. Google said publicly in 2026 that it doesn't yet know how to solve this. Automating the existing process (an AI reviewer on every PR) is the common response, but nobody shows it improves quality (→ #horizontal-vs-vertical-scaling). The levers that do help: shift what humans review (→ #review-design-not-just-code), automate the routine feedback (→ #guardrail-feedback-loop), tier review by risk (→ #risk-tiered-review), and use AI to point humans at where to look (→ #ai-triage-for-human-review).
Sources: W1uG25of2t0 @00:36 @04:37 @25:17

### drop-mandatory-review · practice · ⚖️ — Treat "no human code review" as the goal, and get there by moving human judgment into guardrails and upfront design
Removing review only works once the review work has been replaced. First come the cheap wins: deterministic guardrails that run fast and feed the agent (→ #guardrail-feedback-loop). Then the human effort moves to architecture and to validating the specification before any code exists, rather than reading code afterwards. Behaviour gets pinned down in tests (→ #behavioural-tests-as-feedback). Some teams that use spec-driven development now review only the spec. Teams that don't require PRs at all depend on an ownership culture (→ #author-owns-what-ships). A team at AMP was cited as dropping PRs entirely, and was more productive without the "PR fatigue". Run it as an experiment, not a mandate. Even with no gate, people can still ask for a review when they want one.
When: you have strong guardrails and tests in place. The models aren't yet good enough for a fully human-free loop.
Contests: #humans-review-maintainability — whether deterministic guardrails can encode enough taste to replace a human checking maintainability.
Sources: W1uG25of2t0 @04:37 @24:08 @25:49, vKT59uoByXc @21:34

### humans-review-maintainability · heuristic · ⚖️ — Keep a human reviewing for maintainability, because screenshots, videos and linters only prove correctness
Code gets read for two reasons: is it correct, and is it maintainable (team alignment is a third). Agent-produced screenshots or videos of a working feature answer the first and say nothing about the second. Deterministic linters, such as cyclomatic-complexity limits, do block whole categories of slop and are worth running. Even so, no prompt or deterministic tool has yet been shown to drive maintainability against the model's tendency to write unmaintainable code. An experienced human does that, using taste built from being burned by bad patterns (→ #taste-comes-from-scars). Refactoring skills help, but only with a human steering them (→ #tool-improve-codebase-architecture).
Contests: #drop-mandatory-review — Horthy has never seen tooling replace the human on maintainability; Buetow aims to encode human preferences into guardrails until review isn't needed. It comes down to how much taste can be made into rules, and how long the codebase has to live.
Sources: vKT59uoByXc @24:20 @25:15

### risk-tiered-review · practice — Tier review by risk: require senior human review for critical systems and let low-risk code through on automated checks
After AI-generated code caused outages and lost revenue, Amazon began requiring senior-engineer review before merge or deploy for certain critical parts of its systems. Expect this to become normal policy: define which code is critical ("don't let the agent YOLO the billing system") and put the scarce human review there.
Sources: W1uG25of2t0 @01:57 @23:36

### ai-triage-for-human-review · practice — Have a specialized AI reviewer scan every change first, and use its findings to decide where a human needs to look
Set up an agent to look for violations of your chosen architecture, run it over all the code changes, and treat what it finds as the starting point for human review. Human attention is the scarce part. The question becomes "where do I have to look, and where don't I?"
Sources: W1uG25of2t0 @24:44

## Ownership

### read-before-review · practice — Read your agent's code yourself before asking anyone to review it
House rule at HumanLayer: don't send anyone code for review that you haven't read yourself, and don't make a colleague be the first human to read agent slop. Expect to rewrite a large share of it (sometimes 50%), or to throw it all out and go back to the design when you can see the reviewer will never approve it (→ #throw-away-and-retry). Sometimes it's fine as it is. Any of those outcomes is cheaper than the reviewer finding the problems.
When: any team with code review.
Sources: vKT59uoByXc @37:21

### author-owns-what-ships · practice — The author alone owns the code they merge; a reviewer's approval doesn't share the blame
"The reviewer approved it too, so we're both guilty" is the wrong culture. Whoever pushes the change owns it, including when someone finds a problem later. Culture beats process: a team can have no enforced PR requirement and still never merge unreviewed slop, because people take responsibility. This matters more with agents, because pushing slop has become so easy. → #avoid-cognitive-surrender
Sources: vKT59uoByXc @21:34 @22:07

## What humans review now

### review-design-not-just-code · practice — Get human review on the design doc before the code exists; that's where correction is cheapest
It's faster for a senior to reject an approach in a one- or two-page design doc than in a finished PR ("this whole architecture is wrong", "this should be a separate table"). Get feedback as early as you can, because fixing things before merge is easier than fixing bugs in production. Don't make design review a mandatory gate. Make it the obvious incentive: the author sends the doc because it saves them a rewrite. A spec is a document of shared understanding, not code. Reviewers check that it says what to build. The code stays the source of truth and the tests pin down behaviour (→ #behavioural-tests-as-feedback). Design-doc review is also where mentoring happens now (→ #review-comments-that-teach).
Sources: vKT59uoByXc @23:15 @29:54, W1uG25of2t0 @24:08 @26:58 @28:39

### review-comments-that-teach · practice — Write review comments that make the author investigate rather than handing them the fix
The worst review comment is "this is wrong, I rewrote it for you": the author learns nothing. Good comments probe: why did you do it this way, how do we do this elsewhere, go look at that pattern. With agents there's a new failure mode. Authors paste the comments into their agent without understanding the code, so the reviewer ends up doing all the thinking and might as well have used their own agent. A counter-move (Mitchell Hashimoto on Ghostty): say only that something is wrong, "ask your Claude why", and make the author do the homework. Design docs work like prompts, so commenting on them teaches people to prompt better (→ #review-design-not-just-code).
Sources: vKT59uoByXc @27:37 @28:46 @29:54
