# Execution and task sizing

How big a chunk to hand an agent, when to one-shot vs checkpoint, when to throw work away, and staying in the loop while it runs.

## Sizing

### one-shot-small-changes · heuristic — If a change will be under a couple hundred lines, skip planning and one-shot it
About 50–60% of HumanLayer's work goes this way: prompt, test it yourself, maybe send a few follow-up prompts. Anything bigger, or anything that needs context from many places, goes through → #zoom-in-planning.
Sources: vKT59uoByXc @33:40 @34:14

### checkpoint-large-work · practice — On large changes, check the agent's work every ~1,000 lines instead of at the end
Ten thousand lines checked only at the end gives you a huge surface to debug. Fix roughly 10% at each 1,000-line checkpoint and you do much less total work and spend less mental effort. Where possible, split the work into stacked PRs that can each be merged.
Sources: vKT59uoByXc @36:05 @36:44

### throw-away-and-retry · practice — Throw agent output away and go back to the design when it's wrong; don't try to repair it
People underestimate how cheap it is to discard output and try again. Fixing what an agent already built is hard, because it has committed to an approach and carries a lot of context. Zoomed planning helps here: at each level you can drop the work and return to the level above.
Sources: vKT59uoByXc @07:59 @37:58

### wait-for-thorough-research · practice — Let a slow, thorough research step run rather than steering the agent turn by turn
Repeatedly correcting the model ("now look over here, you missed that") costs more than waiting 15–20 minutes for a research pass that collects 90–99% of the context it needs. Anything it misses is then easy to find.
Sources: vKT59uoByXc @42:40
