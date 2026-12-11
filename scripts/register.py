#!/usr/bin/env python3
"""Outline, search, de-duplicate and lint the knowledge base in memory/topics/.

Usage:
    python3 -I register.py <memory-dir>                  # outline: area / topic / sub-theme / entries
    python3 -I register.py <memory-dir> --grep review    # entries whose id or statement mentions a word
    python3 -I register.py <memory-dir> --kind workflow  # filter by kind (repeatable)
    python3 -I register.py <memory-dir> --similar        # likely duplicate entries, most similar first
    python3 -I register.py <memory-dir> --map            # regenerate MAP.md, graph.json and graph.html
    python3 -I register.py <memory-dir> --lint           # check format, cross-references and graph freshness
    python3 -I register.py <memory-dir> --snapshot       # record the current state before an ingest
    python3 -I register.py <memory-dir> --changes --open # write changes.html: what changed since --snapshot
    python3 -I register.py <memory-dir> --plan-lint <videoID>  # check staging/<videoID>.md before merging it

Queries (add --full to print each entry's body and sources):
    python3 -I register.py <memory-dir> --search "code review"     # ranked full-text search
    python3 -I register.py <memory-dir> --related <id> [--depth 2] # linked, contesting and co-sourced entries
    python3 -I register.py <memory-dir> --path <id> <id>           # how two entries connect
    python3 -I register.py <memory-dir> --contested                # every disagreement and what it hinges on
    python3 -I register.py <memory-dir> --video <videoID>          # what one video contributed

Entry format in topics/<area>/<topic>.md:
    ### <id> · <kind> [· ⚖️] — <statement>
    <body>
    Aliases: #<merged-away-id>[, #<id>...]   # only on an entry that absorbed duplicates
    Sources: <videoID>[ @mm:ss][, <videoID>...]
"""
import argparse
import collections
import datetime
import difflib
import glob
import hashlib
import json
import math
import itertools
import os
import re
import sys
import webbrowser

KINDS = {"practice", "anti-pattern", "heuristic", "workflow", "mental-model", "tool", "claim"}
HEADING = re.compile(r"^### (?P<id>[a-z0-9][a-z0-9-]*) · (?P<kind>[a-z-]+)(?P<contested> · ⚖️)? — (?P<statement>.+)$")
SOURCES = re.compile(r"^Sources: (.+)$")
VIDEO = re.compile(r"(?<![A-Za-z0-9_-])([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])")  # IDs may start with "-"
ENTRY_REF = re.compile(r"(?<![\w#&])#([a-z0-9][a-z0-9-]*)")
ALIASES = re.compile(r"^Aliases: (#[a-z0-9][a-z0-9-]*(?:, #[a-z0-9][a-z0-9-]*)*)$")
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
                               reasons={}, refs=[], when="", aliases=[])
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
                if line.startswith("Aliases:"):
                    a = ALIASES.match(line)
                    if a:
                        current["aliases"] += ENTRY_REF.findall(a[1])
                    else:
                        problems.append(f"{where}: aliases line doesn't match 'Aliases: #id[, #id...]': {line[:90]}")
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

    merged_into = {}
    for e in entries:
        for a in e["aliases"]:
            if a in by_id:
                problems.append(f"{e['where']}: alias #{a} is a live entry id (an alias is the id of an entry merged away)")
            elif a in merged_into:
                problems.append(f"{e['where']}: alias #{a} is also claimed by #{merged_into[a]}")
            merged_into.setdefault(a, e["id"])

    for path in topic_files(memory) + sorted(glob.glob(os.path.join(memory, "videos", "*.md"))):
        rel = os.path.relpath(path, memory)
        in_topics = rel.startswith("topics" + os.sep)
        for lineno, line in enumerate(strip_comments(open(path, encoding="utf-8").read()).split("\n"), 1):
            c = CONTESTS.match(line)
            for ref in ([c[1]] if c else []) + line_refs(line):
                if ref in by_id:
                    continue
                if ref not in merged_into:
                    problems.append(f"{rel}:{lineno}: #{ref} points to no topic entry")
                elif in_topics:  # video notes may keep a merged-away id; topic files point at the live entry
                    problems.append(f"{rel}:{lineno}: #{ref} was merged into #{merged_into[ref]}; point to that instead")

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
            "contested": e["contested"], "body": body_text(e), "when": e["when"], "aliases": e["aliases"],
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


# ---------------------------------------------------------------- changes

SNAPSHOT = ".snapshot.json"
STALE_SNAPSHOT = datetime.timedelta(hours=6)  # older than one ingest usually takes


def state(memory, entries):
    """What --changes compares: entries, disagreements, indexed videos and topic files."""
    by_id = {e["id"]: e for e in entries}
    contests = {}
    for e in entries:
        for other in e["contests"]:
            if other in by_id:
                pair = "|".join(sorted((e["id"], other)))
                contests.setdefault(pair, e["reasons"].get(other) or by_id[other]["reasons"].get(e["id"], ""))
    return {
        "taken": datetime.datetime.now().isoformat(timespec="minutes"),
        "entries": {e["id"]: {"kind": e["kind"], "statement": e["statement"], "topic": e["topic"],
                              "area": e["topic"].split("/")[0], "contested": e["contested"],
                              "body": body_text(e), "when": e["when"],
                              "videos": list(dict.fromkeys(e["videos"])), "aliases": e["aliases"]}
                    for e in entries},
        "contests": contests,
        "videos": parse_index(memory),
        "topics": [os.path.relpath(p, os.path.join(memory, "topics"))[:-3] for p in topic_files(memory)],
    }


def word_diff(old, new):
    """[op, text] segments; op is '=', '+' or '-'."""
    a, b = re.split(r"(\s+)", old), re.split(r"(\s+)", new)
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            out.append(["=", "".join(a[i1:i2])])
        if op in ("delete", "replace"):
            out.append(["-", "".join(a[i1:i2])])
        if op in ("insert", "replace"):
            out.append(["+", "".join(b[j1:j2])])
    return out


def build_changes(before, now, highlights, skipped):
    old, new = before["entries"], now["entries"]

    merged_into = {a: i for i, e in new.items() for a in e.get("aliases", [])}
    absorbed = [dict(old[i], id=i, into=merged_into[i]) for i in old if i not in new and i in merged_into]
    removed = [dict(old[i], id=i) for i in old if i not in new and i not in merged_into]

    def card(i):
        return dict(new[i], id=i, absorbed=[a["id"] for a in absorbed if a["into"] == i])

    added = [card(i) for i in new if i not in old]
    merged, edited, moved = [], [], []
    for i, n in new.items():
        o = old.get(i)
        if o is None:
            continue
        if o["topic"] != n["topic"]:
            moved.append({"id": i, "statement": n["statement"], "area": n["area"], "from": o["topic"], "to": n["topic"]})
        tags = []
        new_sources = [v for v in n["videos"] if v not in o["videos"]]  # shown as "+ <videoID>" pills, not a tag
        if o["statement"] != n["statement"]:
            tags.append("heading sharpened")
        if o["body"] != n["body"] or o["when"] != n["when"]:
            tags.append("body updated")
        if o["kind"] != n["kind"]:
            tags.append(f"was {o['kind']}")
        if n["contested"] and not o["contested"]:
            tags.append("now contested")
        entry = card(i)
        tags += [f"absorbed #{a}" for a in entry["absorbed"]]
        if tags or new_sources:
            change = dict(entry, tags=tags, new_sources=new_sources,
                          statement_diff=word_diff(o["statement"], n["statement"]),
                          body_diff=word_diff(o["body"], n["body"]))
            # Merged means a new source or an absorbed duplicate reinforced the entry; anything else is an edit
            # (wording, a repointed link).
            if new_sources or entry["absorbed"]:
                merged.append(change)
            else:
                edited.append(change)
    contests = []
    for pair, reason in now["contests"].items():
        if pair not in before["contests"]:
            a, b = pair.split("|")
            contests.append({"a": card(a), "b": card(b), "reason": reason})
    videos = []
    for vid, meta in now["videos"].items():
        if vid in before["videos"]:
            continue
        videos.append(dict(meta, new=sum(vid in e["videos"] for e in added),
                           merged=sum(vid in e["new_sources"] for e in merged)))
    touched = ({e["topic"] for e in added + merged + edited + removed + absorbed}
               | {m[k] for m in moved for k in ("from", "to")})
    topics = [{"topic": t, "new": sum(e["topic"] == t for e in added),
               "merged": sum(e["topic"] == t for e in merged), "edited": sum(e["topic"] == t for e in edited),
               "moved_in": sum(m["to"] == t for m in moved), "moved_out": sum(m["from"] == t for m in moved),
               "removed": sum(e["topic"] == t for e in removed + absorbed),
               "created": t not in before["topics"]} for t in sorted(touched)]
    picks = [card(h) for h in highlights if h in new]
    # Aliases recorded before this batch that no longer resolve: their holder was merged away without passing them on.
    lost = [a for e in old.values() for a in e.get("aliases", []) if a not in new and a not in merged_into]
    return {
        "generated": now["taken"], "since": before.get("taken"), "areas": AREAS,
        "videos": videos, "skipped": skipped, "highlights": picks, "added": added, "merged": merged, "edited": edited,
        "moved": moved, "removed": removed, "absorbed": absorbed, "lost_aliases": lost,
        "contests": contests, "topics": topics,
        "total_entries": len(new), "total_videos": len(now["videos"]),
    }


def write_changes(memory, data):
    template = os.path.join(os.path.dirname(os.path.abspath(__file__)), "changes_template.html")
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = open(template, encoding="utf-8").read().replace("/*__CHANGES_DATA__*/null", payload)
    out = os.path.abspath(os.path.join(memory, "changes.html"))
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    return out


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


# ---------------------------------------------------------------- merge plans

PLAN_FIELD = re.compile(r"^(Claim|Quote|Evidence|Scope|Stake|Nearest|Action|Why|Contests|Agree|Hinge): ?(.*)$")
PLAN_QUOTE = re.compile(r"^@((?:\d+:)?\d{1,2}:\d{2})\s+[\"“](.+)[\"”]$")
PLAN_ACTION = re.compile(r"^(?:new (?P<topic>\S+)|merge #(?P<merge>[a-z0-9][a-z0-9-]*)|(?P<bare>park|drop))$")
PARAGRAPH = re.compile(r"^\[((?:\d+:)?\d{1,2}:\d{2})\]\(")
EVIDENCE = ("measured", "experience", "anecdote", "second-hand", "speculation")
QUOTE_SLACK = 90  # seconds a quote's timestamp may sit from the start of the paragraph that holds it
QUOTE_FORMAT = '@mm:ss "verbatim words"'
CONTEST_FIELDS = {"Agree": "what both sides accept", "Hinge": "what the difference comes down to"}


def normalize(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def parse_plan(path):
    """Candidates of a merge plan: '## <id>' blocks of 'Field: value' lines (Quote may repeat)."""
    candidates, problems, current = [], [], None
    for lineno, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
        if line.startswith("## "):
            current = {"id": line[3:].strip(), "line": lineno, "Quote": []}
            candidates.append(current)
        elif current is not None:
            m = PLAN_FIELD.match(line)
            if not m:
                continue
            field, value = m[1], m[2].strip()
            if field == "Quote":
                current["Quote"].append((lineno, value))
            elif field in current:
                problems.append(f"line {lineno}: ## {current['id']} has a second {field}: line")
            else:
                current[field] = value
    return candidates, problems


def transcript_paragraphs(path):
    """[(start_seconds, normalized_text)] for each timestamped paragraph."""
    paras = []
    for line in open(path, encoding="utf-8"):
        m = PARAGRAPH.match(line)
        if m:
            paras.append((to_seconds(m[1]), normalize(line[m.end():].split(")", 1)[-1])))
    return paras


def clock(secs):
    h, m, s = secs // 3600, secs // 60 % 60, secs % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def quote_problem(paras, ts, text):
    """Why a quote doesn't check out against the transcript, or None if it does."""
    words = normalize(text)
    if len(words.split()) < 4:
        return "is under four words; quote enough to show what was said"
    starts = []
    for i, (start, para) in enumerate(paras):
        nxt = paras[i + 1][1] if i + 1 < len(paras) else ""
        if words in para or (words in para + " " + nxt and words not in nxt):
            starts.append(start)
    if not starts:
        return "isn't in the transcript (quote it verbatim; '...' can't bridge a gap)"
    if all(abs(start - to_seconds(ts)) > QUOTE_SLACK for start in starts):
        found = ", ".join(clock(s) for s in starts)
        return f"is in the transcript, but at {found}, not @{ts}"
    return None


def plan_lint(memory, entries, vid):
    path = os.path.join(memory, "staging", f"{vid}.md")
    if not os.path.exists(path):
        sys.exit(f"no merge plan at {os.path.relpath(path, memory)}")
    transcript = os.path.join(memory, "transcripts", f"{vid}.md")
    paras = transcript_paragraphs(transcript) if os.path.exists(transcript) else None
    candidates, problems = parse_plan(path)
    if paras is None:
        problems.append(f"no transcript at transcripts/{vid}.md, so quotes can't be checked")
    live = {e["id"] for e in entries}
    aliases = {a: e["id"] for e in entries for a in e["aliases"]}
    indexed = set(parse_index(memory))
    seen = set()

    def check_live(ref, what, where):
        if ref not in live:
            hint = f"; it was merged into #{aliases[ref]}" if ref in aliases else ""
            problems.append(f"{where}: {what} #{ref} is not a live entry{hint}")

    for c in candidates:
        where = f"line {c['line']} ## {c['id']}"
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", c["id"]):
            problems.append(f"{where}: the candidate id should be kebab-case")
        if c["id"] in seen:
            problems.append(f"{where}: duplicate candidate id")
        seen.add(c["id"])
        for field in ("Claim", "Evidence", "Action", "Why"):
            if not c.get(field):
                problems.append(f"{where}: missing {field}:")
        if not c["Quote"]:
            problems.append(f"{where}: needs at least one Quote: {QUOTE_FORMAT}")
        for lineno, value in c["Quote"]:
            q = PLAN_QUOTE.match(value)
            if not q:
                problems.append(f"line {lineno}: quote should read {QUOTE_FORMAT}")
            elif paras is not None:
                why = quote_problem(paras, q[1], q[2])
                if why:
                    problems.append(f"line {lineno}: the quote {why}")

        evidence = c.get("Evidence", "")
        grade = re.split(r"[\s:(]", evidence, maxsplit=1)[0]
        if evidence and grade not in EVIDENCE:
            problems.append(f"{where}: Evidence should start with one of {', '.join(EVIDENCE)}")

        action = PLAN_ACTION.match(c.get("Action", ""))
        if not action:
            kind = None
            if c.get("Action"):
                problems.append(f"{where}: Action should be 'new <area>/<topic>', 'merge #id', 'park' or 'drop'")
        elif action["topic"]:
            kind = "new"
        elif action["merge"]:
            kind = "merge"
        else:
            kind = action["bare"]
        c["kind"] = kind
        filed = kind in ("new", "merge")  # the actions that write to topic files

        if kind == "new":
            topic = action["topic"].removesuffix(".md")
            if topic.split("/")[0] not in AREAS or topic.count("/") != 1:
                problems.append(f"{where}: new entries go in <area>/<topic> with area one of {', '.join(AREAS)}")
            if c["id"] in live or c["id"] in aliases:
                problems.append(f"{where}: #{c['id']} is already taken; merge into it or pick another id")
            if not c.get("Nearest"):
                problems.append(f"{where}: a new entry needs Nearest: the closest existing entries you ruled out "
                                f"(or 'none' if the search found nothing close)")
        if kind == "merge":
            check_live(action["merge"], "merge target", where)
        if c.get("Nearest") and c["Nearest"].lower() != "none":
            for ref in ENTRY_REF.findall(c["Nearest"]):
                check_live(ref, "nearest entry", where)

        if filed and grade == "speculation":
            problems.append(f"{where}: speculation doesn't go into topic files; park it, or split out the part "
                            f"that is practice or evidence")
        if filed and grade == "second-hand":
            for ref in VIDEO.findall(evidence):
                if ref in indexed:
                    problems.append(f"{where}: this retells {ref}, which is already in memory; drop it, "
                                    f"or check {ref}'s own entries say it")

        if c.get("Contests"):
            target = ENTRY_REF.findall(c["Contests"])
            if len(target) != 1:
                problems.append(f"{where}: Contests: should name one entry, '#id'")
            else:
                check_live(target[0], "contested entry", where)
            if not filed:
                problems.append(f"{where}: only a new or merged candidate can contest an entry")
            for field, meaning in CONTEST_FIELDS.items():
                if not c.get(field):
                    problems.append(f"{where}: a contest needs {field}: {meaning}")
        elif c.get("Agree") or c.get("Hinge"):
            problems.append(f"{where}: Agree:/Hinge: only belong on a candidate with Contests:")

    counts = collections.Counter(c.get("kind") or "unreadable" for c in candidates)
    summary = ", ".join(f"{n} {k}" for k, n in sorted(counts.items())) or "none"
    return problems, f"{len(candidates)} candidate(s): {summary}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("memory", help="path to the memory/ directory")
    ap.add_argument("--kind", action="append", help="only these kinds")
    ap.add_argument("--grep", help="substring filter on id, statement or body")
    ap.add_argument("--similar", action="store_true", help="list likely duplicate entry pairs")
    ap.add_argument("--threshold", type=float, default=0.2, help="similarity cut-off for --similar (0-1)")
    ap.add_argument("--map", action="store_true", help="write MAP.md, graph.json and graph.html")
    ap.add_argument("--lint", action="store_true")
    ap.add_argument("--snapshot", action="store_true", help=f"record the current state in {SNAPSHOT} for --changes")
    ap.add_argument("--changes", action="store_true", help="write changes.html: what changed since --snapshot")
    ap.add_argument("--highlight", action="append", default=[], metavar="ID",
                    help="with --changes: an entry worth acting on (repeatable, in order)")
    ap.add_argument("--skipped", action="append", default=[], metavar="TEXT",
                    help="with --changes: a video left out and why, e.g. 'abc123def45: already in memory'")
    ap.add_argument("--open", action="store_true", help="with --changes: open changes.html in the browser")
    ap.add_argument("--search", help="ranked full-text search")
    ap.add_argument("--related", metavar="ID", help="entries linked to, contesting or co-sourced with ID")
    ap.add_argument("--depth", type=int, default=1, help="hops for --related (default 1)")
    ap.add_argument("--path", nargs=2, metavar="ID", help="how two entries connect")
    ap.add_argument("--contested", action="store_true", help="list every disagreement")
    ap.add_argument("--video", metavar="VIDEO_ID", help="what one video contributed")
    ap.add_argument("--full", action="store_true", help="print bodies and sources too")
    ap.add_argument("--plan-lint", metavar="VIDEO_ID", help="check memory/staging/<VIDEO_ID>.md before merging it")
    args = ap.parse_args()

    entries, problems = parse(args.memory)

    if args.lint:
        problems = lint(args.memory, entries, problems)
        for p in problems:
            print(p)
        print(f"{len(entries)} entries, {len(problems)} problem(s)", file=sys.stderr)
        sys.exit(1 if problems else 0)

    if args.plan_lint:
        problems, summary = plan_lint(args.memory, entries, args.plan_lint)
        for p in problems:
            print(p)
        print(f"{summary}; {len(problems)} problem(s)", file=sys.stderr)
        sys.exit(1 if problems else 0)

    if args.snapshot:
        with open(os.path.join(args.memory, SNAPSHOT), "w", encoding="utf-8") as f:
            json.dump(state(args.memory, entries), f, ensure_ascii=False)
        print(f"snapshot of {len(entries)} entries written to {SNAPSHOT}")
        return

    if args.changes:
        snap = os.path.join(args.memory, SNAPSHOT)
        if os.path.exists(snap):
            before = json.load(open(snap, encoding="utf-8"))
            age = datetime.datetime.now() - datetime.datetime.fromisoformat(before["taken"])
            print(f"comparing against the snapshot from {before['taken']}")
            if age > STALE_SNAPSHOT:
                print(f"the snapshot is {age.days}d {age.seconds // 3600}h old; if it wasn't taken at the start of "
                      f"this ingest, the page also shows earlier changes", file=sys.stderr)
        else:
            print(f"no {SNAPSHOT}: everything counts as new (run --snapshot before the next ingest)", file=sys.stderr)
            before = {"taken": None, "entries": {}, "contests": {}, "videos": {}, "topics": []}
        now = state(args.memory, entries)
        highlights = [h.lstrip("#") for h in args.highlight]
        unknown = [h for h in highlights if h not in now["entries"]]
        if unknown:
            print(f"--highlight: no entry {', '.join('#' + h for h in unknown)}", file=sys.stderr)
        data = build_changes(before, now, highlights, args.skipped)
        out = write_changes(args.memory, data)
        print(f"wrote {out}: {len(data['videos'])} video(s) added, {len(data['added'])} new, "
              f"{len(data['merged'])} merged into, {len(data['edited'])} edited, {len(data['moved'])} moved, "
              f"{len(data['absorbed'])} merged away, {len(data['removed'])} removed, "
              f"{len(data['contests'])} new disagreement(s)")
        for e in data["removed"]:
            print(f"#{e['id']} was removed and no entry lists it in Aliases:; if it was merged, "
                  f"add 'Aliases: #{e['id']}' to the entry it went into and rerun", file=sys.stderr)
        for a in data["lost_aliases"]:
            print(f"alias #{a} no longer resolves: its entry was merged away without passing it on; "
                  f"add it to the Aliases: line of the entry that absorbed it and rerun", file=sys.stderr)
        if args.open:
            webbrowser.open("file://" + out)
        return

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
