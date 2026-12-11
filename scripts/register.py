#!/usr/bin/env python3
"""Outline, search, de-duplicate and lint the knowledge base in memory/topics/.

Usage:
    python3 -I register.py <memory-dir>                  # outline: area / topic / sub-theme / entries
    python3 -I register.py <memory-dir> --grep review    # entries whose id or statement mentions a word
    python3 -I register.py <memory-dir> --kind workflow  # filter by kind (repeatable)
    python3 -I register.py <memory-dir> --similar        # likely duplicate entries, most similar first
    python3 -I register.py <memory-dir> --map            # regenerate MAP.md, graph.json and graph.html
    python3 -I register.py <memory-dir> --lint           # check format, cross-references and graph freshness

Queries (add --full to print each entry's body and sources):
    python3 -I register.py <memory-dir> --search "code review"     # ranked full-text search
    python3 -I register.py <memory-dir> --related <id> [--depth 2] # linked, contesting and co-sourced entries
    python3 -I register.py <memory-dir> --path <id> <id>           # how two entries connect
    python3 -I register.py <memory-dir> --contested                # every disagreement and what it hinges on
    python3 -I register.py <memory-dir> --video <videoID>          # what one video contributed

Entry format in topics/<area>/<topic>.md:
    ### <id> · <kind> [· ⚖️] — <statement>
    <body>
    Sources: <videoID>[ @mm:ss][, <videoID>...]
"""
import argparse
import collections
import datetime
import glob
import hashlib
import json
import math
import itertools
import os
import re
import sys

KINDS = {"practice", "anti-pattern", "heuristic", "workflow", "mental-model", "tool", "claim"}
HEADING = re.compile(r"^### (?P<id>[a-z0-9][a-z0-9-]*) · (?P<kind>[a-z-]+)(?P<contested> · ⚖️)? — (?P<statement>.+)$")
SOURCES = re.compile(r"^Sources: (.+)$")
VIDEO = re.compile(r"(?<![A-Za-z0-9_-])([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])")  # IDs may start with "-"
ENTRY_REF = re.compile(r"(?<![\w#&])#([a-z0-9][a-z0-9-]*)")
CONTESTS = re.compile(r"^Contests: #([a-z0-9][a-z0-9-]*)\s*(?:—\s*(.*))?$")
TIMESTAMP = re.compile(r"@((?:\d+:)?\d{1,2}:\d{2})")
AREAS = ["engineering", "agentic-workflows", "ecosystem"]
STOP = set("""a an the and or of to in on for with without by from into than then as at is are be been being it its this
that these those your you their they them do does don't not no only more most less any all each every when if so
but before after over under about via per can should must will just one two""".split())


def topic_files(memory):
    return sorted(glob.glob(os.path.join(memory, "topics", "**", "*.md"), recursive=True))


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def line_refs(line):
    """Entry ids referenced with → in a line, e.g. '→ #a, #b and #c'."""
    return [r for seg in line.split("→")[1:] for r in ENTRY_REF.findall(seg)]


def parse(memory):
    entries, problems = [], []
    for path in topic_files(memory):
        rel = os.path.relpath(path, os.path.join(memory, "topics"))[:-3]
        subtheme, current = None, None
        lines = strip_comments(open(path, encoding="utf-8").read()).split("\n")
        for lineno, line in enumerate(lines, 1):
            where = f"topics/{rel}.md:{lineno}"
            if line.startswith("## "):
                subtheme, current = line[3:].strip(), None
            elif line.startswith("### "):
                m = HEADING.match(line)
                if not m:
                    problems.append(f"{where}: heading doesn't match '### <id> · <kind> [· ⚖️] — <statement>': {line[:90]}")
                    current = None
                    continue
                current = dict(m.groupdict(), contested=bool(m["contested"]), topic=rel, subtheme=subtheme,
                               where=where, body=[], videos=[], timestamps={}, contests=[],
                               reasons={}, refs=[], when="")
                entries.append(current)
            elif current is not None:
                s = SOURCES.match(line)
                if s:
                    for chunk in s.group(1).split(","):
                        vids = VIDEO.findall(chunk.split("@")[0])
                        if vids:
                            current["videos"].append(vids[0])
                            current["timestamps"].setdefault(vids[0], []).extend(TIMESTAMP.findall(chunk))
                    continue
                current["body"].append(line)
                c = CONTESTS.match(line)
                if c:
                    current["contests"].append(c[1])
                    current["reasons"][c[1]] = (c[2] or "").strip()
                elif line.startswith("When: "):
                    current["when"] = line[6:].strip()
                else:
                    current["refs"] += line_refs(line)
    return entries, problems


def words(e):
    text = (e["id"].replace("-", " ") + " " + e["statement"]).lower()
    return {w for w in re.findall(r"[a-z0-9]+", text) if w not in STOP and len(w) > 2}


def similar(entries, threshold):
    pairs = []
    for a, b in itertools.combinations(entries, 2):
        wa, wb = words(a), words(b)
        if not wa or not wb:
            continue
        score = len(wa & wb) / len(wa | wb)
        if score >= threshold:
            pairs.append((score, a, b))
    return sorted(pairs, key=lambda p: -p[0])


def outline(entries):
    out, last_topic, last_sub = [], None, None
    for e in entries:
        if e["topic"] != last_topic:
            out.append(f"\n## {e['topic']}")
            last_topic, last_sub = e["topic"], None
        if e["subtheme"] != last_sub and e["subtheme"]:
            out.append(f"### {e['subtheme']}")
            last_sub = e["subtheme"]
        flag = " ⚖️" if e["contested"] else ""
        out.append(f"- `#{e['id']}` *{e['kind']}*{flag} — {e['statement']}")
    return "\n".join(out).lstrip("\n")


def lint(memory, entries, problems):
    by_id = {}
    for e in entries:
        if e["id"] in by_id:
            problems.append(f"{e['where']}: duplicate id #{e['id']} (also {by_id[e['id']]['where']})")
        by_id.setdefault(e["id"], e)
        if e["kind"] not in KINDS:
            problems.append(f"{e['where']}: unknown kind '{e['kind']}' (use one of {', '.join(sorted(KINDS))})")
        if not e["videos"]:
            problems.append(f"{e['where']}: #{e['id']} has no 'Sources: <videoID>' line")
        if e["contested"] and not e["contests"]:
            problems.append(f"{e['where']}: #{e['id']} is marked ⚖️ but has no 'Contests: #id' line")
        if "/" not in e["topic"]:
            problems.append(f"{e['where']}: topic file should sit in an area folder (topics/<area>/<topic>.md)")

    index_path = os.path.join(memory, "INDEX.md")
    indexed = set()
    if os.path.exists(index_path):
        indexed = set(re.findall(r"^\| ([A-Za-z0-9_-]{11}) \|", open(index_path, encoding="utf-8").read(), re.M))
    for e in entries:
        for v in e["videos"]:
            if indexed and v not in indexed:
                problems.append(f"{e['where']}: source {v} is not in INDEX.md")

    for path in topic_files(memory) + sorted(glob.glob(os.path.join(memory, "videos", "*.md"))):
        rel = os.path.relpath(path, memory)
        for lineno, line in enumerate(strip_comments(open(path, encoding="utf-8").read()).split("\n"), 1):
            c = CONTESTS.match(line)
            for ref in ([c[1]] if c else []) + line_refs(line):
                if ref not in by_id:
                    problems.append(f"{rel}:{lineno}: #{ref} points to no topic entry")

    for e in entries:
        for other in e["contests"]:
            if other in by_id and e["id"] not in by_id[other]["contests"]:
                problems.append(f"{e['where']}: #{e['id']} contests #{other}, but #{other} has no 'Contests: #{e['id']}' line")

    graph_path = os.path.join(memory, "graph.json")
    if entries and not os.path.exists(graph_path):
        problems.append("graph.json is missing: run register.py --map")
    elif os.path.exists(graph_path):
        try:
            stored = json.load(open(graph_path, encoding="utf-8")).get("source_hash")
        except ValueError:
            stored = None
        if stored != source_hash(memory):
            problems.append("graph.json/graph.html are stale (topic files or INDEX.md changed): run register.py --map")
    return problems


# ---------------------------------------------------------------- graph

def source_hash(memory):
    """Fingerprint of everything graph.json is derived from."""
    h = hashlib.sha256()
    for path in topic_files(memory) + [os.path.join(memory, "INDEX.md")]:
        if os.path.exists(path):
            h.update(os.path.relpath(path, memory).encode())
            h.update(open(path, "rb").read())
    return h.hexdigest()


def parse_index(memory):
    """Video rows of INDEX.md: | ID | Date | Channel | Speakers | [Title](url) | [note](path) | Gist |"""
    videos = {}
    path = os.path.join(memory, "INDEX.md")
    if not os.path.exists(path):
        return videos
    for line in open(path, encoding="utf-8"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 7 or not re.fullmatch(r"[A-Za-z0-9_-]{11}", cells[0]):
            continue
        title = re.match(r"\[(.*)\]\((.*)\)", cells[4])
        note = re.match(r"\[.*\]\((.*)\)", cells[5])
        videos[cells[0]] = {
            "id": cells[0], "date": cells[1], "channel": cells[2], "speakers": cells[3],
            "title": title[1] if title else cells[4],
            "url": title[2] if title else f"https://www.youtube.com/watch?v={cells[0]}",
            "note": note[1] if note else "", "gist": " | ".join(cells[6:]),
        }
    return videos


def body_text(e):
    """Body without the When:/Contests: lines, which the graph stores separately."""
    lines = [l for l in e["body"] if not l.startswith(("When: ", "Contests: "))]
    return "\n".join(lines).strip()


def to_seconds(ts):
    secs = 0
    for part in ts.split(":"):
        secs = secs * 60 + int(part)
    return secs


def build_graph(memory, entries):
    ids = {e["id"] for e in entries}
    videos = parse_index(memory)
    nodes, edges, seen_contests = [], [], set()
    for e in entries:
        nodes.append({
            "id": e["id"], "type": "entry", "kind": e["kind"], "statement": e["statement"],
            "area": e["topic"].split("/")[0], "topic": e["topic"], "subtheme": e["subtheme"],
            "contested": e["contested"], "body": body_text(e), "when": e["when"],
            "sources": [{"video": v, "timestamps": [{"label": t, "seconds": to_seconds(t)}
                                                    for t in e["timestamps"].get(v, [])]}
                        for v in dict.fromkeys(e["videos"])],
        })
        for r in dict.fromkeys(e["refs"]):
            if r in ids and r != e["id"]:
                edges.append({"type": "refs", "source": e["id"], "target": r})
        for other in e["contests"]:
            pair = tuple(sorted((e["id"], other)))
            if other in ids and pair not in seen_contests:
                seen_contests.add(pair)
                reason = e["reasons"].get(other) or next(
                    (x["reasons"].get(e["id"], "") for x in entries if x["id"] == other), "")
                edges.append({"type": "contests", "source": pair[0], "target": pair[1], "reason": reason})
        for v in dict.fromkeys(e["videos"]):
            edges.append({"type": "source", "source": e["id"], "target": "video:" + v})
    for v in sorted({v for e in entries for v in e["videos"]}):
        meta = videos.get(v, {"id": v, "title": v, "url": f"https://www.youtube.com/watch?v={v}"})
        nodes.append(dict(meta, id="video:" + v, video_id=v, type="video"))
    return {"generated": datetime.date.today().isoformat(), "source_hash": source_hash(memory),
            "areas": AREAS, "nodes": nodes, "edges": edges}


def write_graph(memory, graph):
    with open(os.path.join(memory, "graph.json"), "w", encoding="utf-8") as f:
        json.dump(graph, f, ensure_ascii=False, indent=1)
    template = os.path.join(os.path.dirname(os.path.abspath(__file__)), "graph_template.html")
    data = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")
    html = open(template, encoding="utf-8").read().replace("/*__GRAPH_DATA__*/null", data)
    with open(os.path.join(memory, "graph.html"), "w", encoding="utf-8") as f:
        f.write(html)


# ---------------------------------------------------------------- queries

def tokens(text):
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP or len(w) < 2:
            continue
        for suffix in ("ing", "ed", "es", "s"):
            if len(w) > len(suffix) + 3 and w.endswith(suffix) and not w.endswith("ss"):
                w = w[: -len(suffix)]
                break
        out.append(w)
    return out


def search(entries, query):
    """BM25 over id + statement (weighted x3) + body."""
    docs = [tokens(" ".join([e["id"].replace("-", " "), e["statement"]] * 3 + e["body"])) for e in entries]
    avg = sum(map(len, docs)) / max(len(docs), 1)
    df = collections.Counter(t for d in docs for t in set(d))
    q = set(tokens(query))
    scored = []
    for e, d in zip(entries, docs):
        tf = collections.Counter(d)
        score = sum(math.log(1 + (len(docs) - df[t] + 0.5) / (df[t] + 0.5))
                    * tf[t] * 2.2 / (tf[t] + 1.2 * (0.25 + 0.75 * len(d) / avg))
                    for t in q if tf[t])
        if score > 0:
            scored.append((score, e))
    return sorted(scored, key=lambda p: -p[0])


def adjacency(entries):
    """Undirected entry graph over refs and contests: id -> {neighbour: label}."""
    adj = collections.defaultdict(dict)
    ids = {e["id"] for e in entries}
    for e in entries:
        for r in e["refs"]:
            if r in ids and r != e["id"]:
                adj[e["id"]].setdefault(r, "refers to")
                adj[r].setdefault(e["id"], "referred to by")
        for c in e["contests"]:
            if c in ids:
                adj[e["id"]][c] = "contests"
                adj[c][e["id"]] = "contests"
    return adj


def show(e, full=False, prefix="- ", note=""):
    flag = " ⚖️" if e["contested"] else ""
    lines = [f"{prefix}`#{e['id']}` *{e['kind']}*{flag} ({e['topic']}) — {e['statement']}{note}"]
    if full:
        body = "\n".join(e["body"]).strip()
        lines += ["    " + l for l in body.split("\n") if l.strip()]
        srcs = ", ".join(v + "".join(" @" + t for t in e["timestamps"].get(v, []))
                         for v in dict.fromkeys(e["videos"]))
        lines.append(f"    Sources: {srcs}")
    return "\n".join(lines)


def related(entries, root, depth, full):
    by_id = {e["id"]: e for e in entries}
    if root not in by_id:
        sys.exit(f"no entry #{root}; try --search")
    adj = adjacency(entries)
    e = by_id[root]
    out = [show(e, full, prefix="")]
    dist, via, frontier = {root: 0}, {}, [root]
    for d in range(1, depth + 1):
        nxt = []
        for node in frontier:
            for nb in adj[node]:
                if nb not in dist:
                    dist[nb], via[nb] = d, node
                    nxt.append(nb)
        frontier = nxt
    for d in range(1, depth + 1):
        layer = [n for n in dist if dist[n] == d]
        if not layer:
            continue
        out.append(f"\n## {'Directly linked' if d == 1 else f'{d} steps away'}")
        for n in layer:
            label = adj[via[n]][n]
            if label == "contests":
                reason = by_id[via[n]]["reasons"].get(n) or by_id[n]["reasons"].get(via[n], "")
                label += f": {reason}" if reason else ""
            hop = f" via #{via[n]}" if d > 1 else ""
            out.append(show(by_id[n], full, note=f"  [{label}{hop}]"))
    mine = set(e["videos"])
    co = sorted(((len(mine & set(x["videos"])), x) for x in entries if x["id"] not in dist),
                key=lambda p: -p[0])
    co = [(n, x) for n, x in co if n >= 2][:5]
    if co:
        out.append("\n## Also drawn from the same videos")
        out += [show(x, False, note=f"  [{n} shared sources]") for n, x in co]
    return "\n".join(out)


def path(entries, a, b):
    """Shortest chain of refs/contests between two entries; via shared videos only if there is none."""
    by_id = {e["id"]: e for e in entries}
    for x in (a, b):
        if x not in by_id:
            sys.exit(f"no entry #{x}; try --search")
    adj = adjacency(entries)
    with_videos = collections.defaultdict(dict, {k: dict(v) for k, v in adj.items()})
    for e in entries:
        for v in e["videos"]:
            with_videos[e["id"]]["video:" + v] = "source"
            with_videos["video:" + v][e["id"]] = "source"
    for graph in (adj, with_videos):
        prev, queue = {a: None}, collections.deque([a])
        while queue and b not in prev:
            node = queue.popleft()
            for nb in graph[node]:
                if nb not in prev:
                    prev[nb] = node
                    queue.append(nb)
        if b not in prev:
            continue
        chain, node = [], b
        while node is not None:
            chain.append(node)
            node = prev[node]
        chain.reverse()
        out = []
        for i, node in enumerate(chain):
            if node.startswith("video:"):
                out.append(f"  └ both from video {node[6:]}")
            else:
                if i and not chain[i - 1].startswith("video:"):
                    out.append(f"  └ {graph[chain[i - 1]][node]}")
                out.append(show(by_id[node], prefix=""))
        return "\n".join(out)
    return f"no connection between #{a} and #{b}"


def contested(entries):
    by_id = {e["id"]: e for e in entries}
    out, seen = [], set()
    for e in entries:
        for other in e["contests"]:
            pair = tuple(sorted((e["id"], other)))
            if pair in seen or other not in by_id:
                continue
            seen.add(pair)
            reason = e["reasons"].get(other) or by_id[other]["reasons"].get(e["id"], "")
            out.append(f"⚖️  Hinges on: {reason or '(no reason given)'}")
            out.append(show(e, prefix="   "))
            out.append(show(by_id[other], prefix="   ") + "\n")
    return "\n".join(out) or "no contested entries"


def video_report(memory, entries, vid, full):
    meta = parse_index(memory).get(vid)
    rows = [e for e in entries if vid in e["videos"]]
    if not meta and not rows:
        sys.exit(f"video {vid} is not in INDEX.md or any Sources: line")
    out = []
    if meta:
        out.append(f"{meta['title']} — {meta['channel']}, {meta['speakers']} ({meta['date']})\n{meta['url']}\n{meta['gist']}\n")
    only = [e for e in rows if set(e["videos"]) == {vid}]
    shared = [e for e in rows if set(e["videos"]) != {vid}]
    if only:
        out.append(f"## Only from this video ({len(only)})")
        out += [show(e, full) for e in only]
    if shared:
        out.append(f"\n## Shared with other videos ({len(shared)})")
        out += [show(e, full, note=f"  [also: {', '.join(v for v in e['videos'] if v != vid)}]") for e in shared]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("memory", help="path to the memory/ directory")
    ap.add_argument("--kind", action="append", help="only these kinds")
    ap.add_argument("--grep", help="substring filter on id, statement or body")
    ap.add_argument("--similar", action="store_true", help="list likely duplicate entry pairs")
    ap.add_argument("--threshold", type=float, default=0.2, help="similarity cut-off for --similar (0-1)")
    ap.add_argument("--map", action="store_true", help="write MAP.md, graph.json and graph.html")
    ap.add_argument("--lint", action="store_true")
    ap.add_argument("--search", help="ranked full-text search")
    ap.add_argument("--related", metavar="ID", help="entries linked to, contesting or co-sourced with ID")
    ap.add_argument("--depth", type=int, default=1, help="hops for --related (default 1)")
    ap.add_argument("--path", nargs=2, metavar="ID", help="how two entries connect")
    ap.add_argument("--contested", action="store_true", help="list every disagreement")
    ap.add_argument("--video", metavar="VIDEO_ID", help="what one video contributed")
    ap.add_argument("--full", action="store_true", help="print bodies and sources too")
    args = ap.parse_args()

    entries, problems = parse(args.memory)

    if args.lint:
        problems = lint(args.memory, entries, problems)
        for p in problems:
            print(p)
        print(f"{len(entries)} entries, {len(problems)} problem(s)", file=sys.stderr)
        sys.exit(1 if problems else 0)

    if args.similar:
        for score, a, b in similar(entries, args.threshold):
            print(f"{score:.2f}  #{a['id']} ({a['topic']})  <->  #{b['id']} ({b['topic']})")
            print(f"      {a['statement']}\n      {b['statement']}")
        return

    if args.map:
        with open(os.path.join(args.memory, "MAP.md"), "w", encoding="utf-8") as f:
            f.write("# Knowledge map\n\nGenerated by `scripts/register.py --map`; don't edit by hand. "
                    f"{len(entries)} entries.\n\n{outline(entries)}\n")
        graph = build_graph(args.memory, entries)
        write_graph(args.memory, graph)
        print(f"wrote MAP.md, graph.json, graph.html ({len(entries)} entries, {len(graph['edges'])} edges)")
        return

    if args.related:
        print(related(entries, args.related.lstrip("#"), max(args.depth, 1), args.full))
        return
    if args.path:
        print(path(entries, *(x.lstrip("#") for x in args.path)))
        return
    if args.contested:
        print(contested(entries))
        return
    if args.video:
        print(video_report(args.memory, entries, args.video, args.full))
        return
    if args.search:
        hits = [(s, e) for s, e in search(entries, args.search) if not args.kind or e["kind"] in args.kind]
        print("\n".join(show(e, args.full, note=f"  [{s:.1f}]") for s, e in hits[:15]) or "no matches")
        return

    rows = [e for e in entries
            if (not args.kind or e["kind"] in args.kind)
            and (not args.grep or args.grep.lower() in " ".join([e["id"], e["statement"], *e["body"]]).lower())]
    print(outline(rows))


if __name__ == "__main__":
    main()
