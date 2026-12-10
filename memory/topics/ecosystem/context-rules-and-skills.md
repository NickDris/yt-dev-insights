# Context, rules and skills

What the agent knows and how it's told: CLAUDE.md/AGENTS.md, rules files, skills, context-window management, memory and knowledge systems.

## Knowledge and memory systems

### graph-context-harness · workflow — Give the agent a distributed graph of markdown notes that it explores by progressive disclosure and reranking
Context keeps resetting, but stuffing it makes the agent worse and more expensive. One architect designs his harness like a social network:
1. Nodes are markdown files, each with a one-line summary in its front matter and pointers deeper: a folder, a file path, a commit hash or a URL.
2. Find candidate nodes with a combined vector index and keyword search over the front matter.
3. Rerank how well each fits the task. Optionally ask the human "is this the information you're looking for?"
4. Follow the pointers deeper, down to the commit trail and finally the code (→ #diff-before-code).
5. Write what you learn in conversation back into the graph, so the next session can retrieve it (→ #conversational-main-agent).
Keep it as plain files rather than a graph database, so it stays distributed. Expect to redesign this every time a new model comes out.
Sources: mkN4uRZYPfs @53:53 @54:44 @55:27 @56:35 @57:10

### diff-before-code · practice — Have the agent read the relevant commit diffs before the full source files
Looking at how the code changed first "warms up" the context and works better than going straight into the files. Treat it as the last step of progressive disclosure: summaries, then the commit trail, then full code.
Sources: mkN4uRZYPfs @55:27
