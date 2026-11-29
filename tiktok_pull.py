"""Pull videos from the TikTok account into videos/, without the watermark, and add them to queue.json for Instagram.

  .tools/venv/bin/python tiktok_pull.py --list               # just show what's on the account, download nothing
  .tools/venv/bin/python tiktok_pull.py --limit 10           # newest 10
  .tools/venv/bin/python tiktok_pull.py --min-views 50000    # only the ones that did well
  .tools/venv/bin/python tiktok_pull.py --url <video link>   # one video

Videos already in queue.json are skipped, so it is safe to run again later to grab new posts.
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HANDLE = "thekhizkhan"
PROFILE = f"https://www.tiktok.com/@{HANDLE}"
YTDLP = os.path.join(HERE, ".tools/venv/bin/yt-dlp")
FFMPEG = os.path.join(HERE, ".tools/bin")
VIDEOS = os.path.join(HERE, "videos")
QUEUE = os.path.join(HERE, "queue.json")
# TikTok-only tags that do nothing (or look like a repost) on Instagram
DROP_TAGS = {"fyp", "foryou", "foryoupage", "fypシ", "fypage", "tiktok", "viral", "xyzbca", "trending"}


def load_queue():
    return json.load(open(QUEUE)) if os.path.exists(QUEUE) else []


def ig_caption(text):
    tags = [t for t in re.findall(r"#(\S+)", text or "") if t.lower() not in DROP_TAGS]
    body = re.sub(r"#\S+", "", text or "").strip()
    return (body + ("\n\n" + " ".join("#" + t for t in tags) if tags else "")).strip()[:2200]


def listing(target):
    """One line of metadata per video, newest first, without downloading."""
    out = subprocess.run([YTDLP, "--flat-playlist", "-J", target], capture_output=True, text=True)
    if out.returncode:
        sys.exit(out.stderr.strip()[-600:])
    data = json.loads(out.stdout)
    return [e for e in data.get("entries") or [data] if e]   # TikTok sometimes returns blank rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--min-views", type=int, default=0)
    ap.add_argument("--url")
    a = ap.parse_args()

    entries = listing(a.url or PROFILE)
    if a.min_views:
        entries = [e for e in entries if (e.get("view_count") or 0) >= a.min_views]
    if a.limit:
        entries = entries[:a.limit]

    if a.list:
        for e in entries:
            print(f'{e.get("id")}  {e.get("view_count") or "?":>9} views  {(e.get("title") or e.get("description") or "")[:70]}')
        print(f"{len(entries)} videos")
        return

    os.makedirs(VIDEOS, exist_ok=True)
    queue = load_queue()
    have = {q["id"] for q in queue}
    for e in entries:
        vid = str(e.get("id"))
        if vid in have:
            continue
        url = f"{PROFILE}/video/{vid}"   # always the page; the listing's "url" can be a raw media link
        # TikTok's "download" format carries the watermark; prefer the plain playback file
        r = subprocess.run([YTDLP, "-f", "bv*[format_id!*=download]+ba/b[format_id!*=download]/b",
                            "--ffmpeg-location", FFMPEG, "--merge-output-format", "mp4",
                            "-o", os.path.join(VIDEOS, "%(upload_date)s_%(id)s.%(ext)s"),
                            "--print-json", "--no-simulate", "-q", url], capture_output=True, text=True)
        if r.returncode:
            print("skipped", vid, r.stderr.strip()[-200:])
            continue
        info = json.loads(r.stdout.strip().splitlines()[-1])
        queue.append({"id": vid, "file": os.path.relpath(info["_filename"].rsplit(".", 1)[0] + ".mp4", HERE),
                      "date": info.get("upload_date"), "views": info.get("view_count"),
                      "tiktok_caption": info.get("description") or info.get("title") or "",
                      "caption": ig_caption(info.get("description") or info.get("title")),
                      "posted": None})
        json.dump(queue, open(QUEUE, "w"), indent=2, ensure_ascii=False)
        print("saved", queue[-1]["file"])
    # oldest first, so Instagram gets them in the same order TikTok did
    queue.sort(key=lambda q: q.get("date") or "")
    json.dump(queue, open(QUEUE, "w"), indent=2, ensure_ascii=False)
    print(f"{len(queue)} in queue.json ({sum(not q['posted'] for q in queue)} not posted yet)")


if __name__ == "__main__":
    main()
