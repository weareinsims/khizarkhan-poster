"""Turn a TikTok photo post into a Reel: its photos, one after another, over the post's original sound.

  .tools/venv/bin/python slideshow.py            # every folder in photos/ (photos/<tiktok id>/*.jpg)
  .tools/venv/bin/python slideshow.py <id>       # just one

Photos play in filename order, SECS each, on a blurred copy of themselves so any shape fills 9:16.
The sound is the one tiktok_pull.py saved for that post (videos/<date>_<id>.mp3/.m4a).
Writes edits/photos_<id>.mp4 and puts it in queue.json for the photo schedule (ig_post.py next --kind photo).
"""
import glob, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FF = os.path.join(HERE, ".tools/bin/ffmpeg")
QUEUE = os.path.join(HERE, "queue.json")
W, H = 1080, 1920
SECS = 2.5                  # per photo; long enough to read any text on it
MIN_LEN = 7                 # a single photo still gets a few seconds of the sound


def render(pics, audio, out):
    n = len(pics)
    total = max(n * SECS, MIN_LEN)
    each = total / n
    inputs, parts = [], []
    for i, p in enumerate(pics):
        inputs += ["-loop", "1", "-t", f"{each:.3f}", "-i", p]
        parts.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,eq=brightness=-0.25[b{i}];"
                     f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos[f{i}];"
                     f"[b{i}][f{i}]overlay=(W-w)/2:(H-h)/2,setsar=1,fps=30,format=yuv420p[v{i}];")
    graph = "".join(parts) + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v];" \
            f"[{n}:a]atrim=0:{total:.3f},afade=t=out:st={max(0, total - 1):.3f}:d=1[a]"
    subprocess.run([FF, "-v", "error", "-y", *inputs, "-i", audio, "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
                    "-t", f"{total:.3f}", "-movflags", "+faststart", out], check=True, stdin=subprocess.DEVNULL)
    return total


def main():
    queue = json.load(open(QUEUE))
    ids = sys.argv[1:] or sorted(os.listdir(os.path.join(HERE, "photos")))
    for vid in ids:
        q = next((q for q in queue if q["id"] == vid), None)
        pics = sorted(p for p in glob.glob(os.path.join(HERE, "photos", vid, "*")) if p.lower().endswith((".jpg", ".jpeg", ".png", ".heic", ".webp")))
        if not q or not pics:
            print("skipped", vid, "(not in queue.json)" if not q else "(no photos)")
            continue
        audio = os.path.join(HERE, q.get("original") or q["file"])
        out = os.path.join(HERE, "edits", f"photos_{vid}.mp4")
        secs = render(pics, audio, out)
        q.update(kind="photo", original=os.path.relpath(audio, HERE), file=os.path.relpath(out, HERE))
        q.pop("skip", None)
        print(f"{q['file']}  {len(pics)} photos, {secs:.1f}s")
    json.dump(queue, open(QUEUE, "w"), indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
