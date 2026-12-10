# Team and craft

Collaboration, mentoring, building taste and judgment, and how engineering roles and productivity expectations change.

## The changing role

### engineering-moves-upfront · mental-model — The engineer's job moves upfront: knowing exactly what to build, and the architecture, before the agent writes code
Implementation is being automated. What remains is what a senior or architect always did on a team of juniors: get the product requirements absolutely clear, decide the architecture and module boundaries, decide how it's deployed and on what (S3 vs Postgres vs SQLite and the storage it needs), then let others implement. You can no longer be messy and discover as you go. That feels more intense, and it's why some engineers resist, but it was always the same work. Understanding your system's architecture is what keeps you able to reason about the codebase. It's a skill juniors can learn deliberately, and it pulls engineers up to product thinking.
→ #scaffold-before-agents, #discover-before-specifying
Sources: W1uG25of2t0 @15:07 @17:00 @17:33 @18:44, mkN4uRZYPfs @1:11:22 @1:12:43

### realistic-productivity · claim — Aim for a compounding 2–4x speedup rather than 10–100x, and ignore the hype
Every engineer going 2–4x faster would transform the economy. Chasing 100x by throwing out existing engineering practice fails, like over-architecting for imagined needs. Most online claims are the "Instagram phase": dark factories, adversarial-review showcases, and "token maxing" (burning six subscriptions a week, often on games nobody plays). Token maxing is an artifact of flat-rate subscriptions. Enterprises pay per token for security and data-retention reasons, so it doesn't apply to most serious work. Principal engineers at large companies report drowning in 30,000-line slop PRs while executives compare unverifiable "90% AI-written" numbers.
Sources: vKT59uoByXc @16:19 @18:32 @19:38 @40:51

## Learning and taste

### build-taste-deliberately · practice — Build engineering taste through mentorship that makes people think, not through fixes handed back
Taste comes from being burned by bad architecture at 3am, hundreds of times. Without that history, get it from mentorship. The worst review comment is "this is wrong, I rewrote it for you". A good one probes: "why this? look at how we do it over there". It forces the author to read other code. When authors just paste your comments into their agent, you're doing every part of their job that matters. One response (Mitchell Hashimoto's) is to reply only "ask your Claude why this is wrong". Commenting on design docs also teaches, because a design doc is basically a prompt, so reviewing one teaches the author to prompt better.
Sources: vKT59uoByXc @27:37 @28:46 @29:21 @29:54

### learn-before-delegating · workflow — Learn an unfamiliar language or domain with the agent before letting it build
People who learned the craft before agents have an edge; delegating without internalizing teaches nothing.
1. Find good open-source projects in the domain and have the agent distill their patterns, and their bad parts.
2. Use a teach-me / grill-me style session to learn the fundamentals and why those projects work. If you know another language, ask what you need to know to be idiomatic coming from it.
3. Step away with no input (coffee, no screen) until it's internalized; come back with questions and repeat.
4. Write small proofs of concept or a rough scaffold, even an incorrect one, and have the agent review it honestly.
5. Only once you're comfortable with the design, have the agent build it.
Resist the early dopamine hit of getting something immediately.
Sources: mkN4uRZYPfs @10:19 @15:56 @19:47 @52:14

## Collaboration

### collaborate-with-people-not-just-agents · practice — Keep asking, sharing and reviewing with people, not only with your agent
The trend is isolation: people ask their agent instead of a colleague, PR comment threads vanish, and solo builders rarely push work to completion because nobody holds them to it. Agents tend to tell you what you want to hear. Multiple models challenging each other or adversarial setups help, but don't replace people. Counter it on purpose: meetups, groups that review each other's products, sharing ideas without fear of theft, and real PR conversations, even heated ones. Constant fast answers from agents also crowd out the quiet "open mode" time creativity needs. Some teams plan to capture human conversations (call transcripts) as artifacts attached to the task.
Sources: mkN4uRZYPfs @00:53 @05:40 @08:15 @1:07:23 @1:14:37, vKT59uoByXc @31:48

### evolve-shared-definitions · practice — Agree on the simplest definition of a domain concept first, then agree on how it evolves
Shared language ("component", "agent", "customer") is a long-standing source of team friction, and agents make it worse. Start from a definition everyone accepts immediately ("a customer has an ID") and iterate. The agreement should be about how the concept evolves, not a fixed point. Agents make that fast evolution practical again, back toward what agile meant.
Sources: mkN4uRZYPfs @28:21 @29:49
