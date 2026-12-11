#!/usr/bin/env python3
"""Fetch a YouTube video's subtitles with yt-dlp and turn them into a clean,
timestamped markdown transcript.

Usage:
    python3 -I fetch_transcript.py <url-or-id> [--out-dir DIR] [--lang en] [--chunk 30]

Writes <out-dir>/<video_id>.md (transcript with a metadata header) and prints a
JSON summary (id, title, channel, upload_date, duration, url, transcript_path,
caption_type, word_count) to stdout.

Manual subtitles are preferred over auto-generated captions, and original-language
auto captions over machine-translated ones. Only the chosen track is downloaded.
Auto captions use YouTube's "rolling" format, where every line is repeated across
cues; those repeats are removed here.
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import tempfile

TIMESTAMP = re.compile(r"(\d+):(\d{2}):(\d{2})\.(\d{3})\s+-->")
TAG = re.compile(r"<[^>]+>")


def video_id(url_or_id):
    m = re.search(r"(?:v=|youtu\.be/|shorts/|live/|embed/)([A-Za-z0-9_-]{11})", url_or_id)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", url_or_id):
        return url_or_id
    sys.exit(f"Could not find a video id in: {url_or_id}")


def yt_dlp(vid, workdir, *args):
    cmd = ["yt-dlp", "--skip-download", "--no-warnings", "--quiet", *args,
           "-o", os.path.join(workdir, "%(id)s.%(ext)s"),
           f"https://www.youtube.com/watch?v={vid}"]
    return subprocess.run(cmd, capture_output=True, text=True)


def fetch_info(vid, workdir):
    r = yt_dlp(vid, workdir, "--write-info-json")
    info_path = os.path.join(workdir, f"{vid}.info.json")
    if not os.path.exists(info_path):
        sys.exit(f"yt-dlp failed for {vid}:\n{r.stderr.strip()}")
    with open(info_path) as f:
        return json.load(f)


def choose_track(info, lang):
    """Return (track, caption_type) for exactly one subtitle track.

    Prefer human-made subtitles, then the original-language auto captions
    (`<lang>-orig`). A plain auto `<lang>` track is a machine translation when
    YouTube thinks the video is in another language; those are heavily
    rate-limited (HTTP 429), so it is only the last resort.
    """
    def matches(tracks):
        keys = [k for k in (tracks or {}) if k == lang or k.startswith(lang + "-")]
        return sorted(keys, key=lambda k: (k != lang, k))

    manual = matches(info.get("subtitles"))
    if manual:
        return manual[0], "manual"
    auto = info.get("automatic_captions") or {}
    for key in (f"{lang}-orig", lang):
        if key in auto:
            return key, "auto"
    return None, None


def download_track(vid, track, caption_type, workdir):
    flag = "--write-subs" if caption_type == "manual" else "--write-auto-subs"
    r = yt_dlp(vid, workdir, flag, "--sub-langs", track, "--sub-format", "vtt")
    path = os.path.join(workdir, f"{vid}.{track}.vtt")
    if not os.path.exists(path):
        sys.exit(f"yt-dlp could not download the '{track}' subtitles for {vid}:\n{r.stderr.strip()}")
    return path


def parse_vtt(path):
    """Yield (seconds, line) with rolling-caption duplicates removed."""
    with open(path, encoding="utf-8") as f:
        blocks = f.read().split("\n\n")
    last = None
    for block in blocks:
        lines = block.strip().splitlines()
        start = None
        for i, line in enumerate(lines):
            m = TIMESTAMP.match(line)
            if m:
                h, mi, s, _ = map(int, m.groups())
                start = h * 3600 + mi * 60 + s
                lines = lines[i + 1:]
                break
        if start is None:
            continue
        for line in lines:
            text = html.unescape(TAG.sub("", line)).strip()
            if not text or text == last:
                continue
            last = text
            yield start, text


def fmt(seconds):
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def build_paragraphs(cues, chunk):
    paragraphs, current, start = [], [], None
    for sec, text in cues:
        if start is None:
            start = sec
        current.append(text)
        if sec - start >= chunk and re.search(r"[.?!]$", text):
            paragraphs.append((start, " ".join(current)))
            current, start = [], None
    if current:
        paragraphs.append((start, " ".join(current)))
    return paragraphs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--chunk", type=int, default=30, help="seconds per paragraph")
    args = ap.parse_args()

    vid = video_id(args.url)
    os.makedirs(args.out_dir, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f"yt-{vid}-") as workdir:
        info = fetch_info(vid, workdir)
        track, caption_type = choose_track(info, args.lang)
        if not track:
            sys.exit(f"No '{args.lang}' subtitles available for {vid}. Try --lang with another language code.")
        sub = download_track(vid, track, caption_type, workdir)
        paragraphs = build_paragraphs(parse_vtt(sub), args.chunk)

    url = f"https://www.youtube.com/watch?v={vid}"
    d = info.get("upload_date") or ""
    upload_date = f"{d[:4]}-{d[4:6]}-{d[6:]}" if len(d) == 8 else d
    meta = {
        "id": vid,
        "title": info.get("title"),
        "channel": info.get("channel") or info.get("uploader"),
        "upload_date": upload_date,
        "duration": fmt(int(info.get("duration") or 0)),
        "url": url,
        "caption_type": caption_type,
    }
    body = "\n\n".join(f"[{fmt(s)}]({url}&t={s}s) {text}" for s, text in paragraphs)
    meta["word_count"] = len(body.split())

    out = os.path.join(args.out_dir, f"{vid}.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# {meta['title']}\n\n")
        for k in ("channel", "upload_date", "duration", "url", "caption_type"):
            f.write(f"- **{k}**: {meta[k]}\n")
        desc = (info.get("description") or "").strip()
        if desc:
            f.write("\n## Video description\n\n" + desc[:2000] + "\n")
        f.write(f"\n## Transcript\n\n{body}\n")
    meta["transcript_path"] = os.path.abspath(out)
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
