"""Re-cut a horizontal (black-bar) TikTok into a full-screen vertical Reel.

  .tools/venv/bin/python edit.py videos/<file>.mp4 "HOOK TEXT" [--x 0.5] [--out edits/name.mp4]

What it does:
- finds the camera strip between the black bars and fills the screen with it: a blurred copy behind,
  the strip itself in front, full width (TikTok only gives out 540p/720p, so zooming further goes soft)
- cuts the silence before the first word and after the last
- big hook text at the top from frame 1, and new word-by-word captions from the audio
--zoom crops in more (1 = whole strip; default: as far as the source allows, about 1.9x upscale at most). --x moves that crop left/right (0 = left edge, 1 = right edge).
--strip top,height overrides the camera area.
--wide posts it as a plain horizontal video instead: just the camera picture, no blur, zoom or hook, plain white subtitles.
"""
import argparse, json, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FF, PROBE = os.path.join(HERE, ".tools/bin/ffmpeg"), os.path.join(HERE, ".tools/bin/ffprobe")
FONT_DIR = os.path.join(HERE, ".tools/fonts")
W, H = 1080, 1920
SQ_Y = 470                  # top of the picture area (a 1080 square); keeps clear of IG's caption area at the bottom


def probe(path):
    s = json.loads(subprocess.run([PROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height:format=duration", "-of", "json", path], capture_output=True, text=True).stdout)
    return s["streams"][0]["width"], s["streams"][0]["height"], float(s["format"]["duration"])


def camera_strip(path, w, h, dur):
    """Rows that hold the camera picture: not black across most of several frames."""
    rows = []
    for t in (dur * .3, dur * .5, dur * .7):
        raw = subprocess.run([FF, "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                             capture_output=True).stdout
        a = np.frombuffer(raw, np.uint8).reshape(h, w)
        rows.append((a > 30).mean(1) > .6)          # text in the bars is thin, so most of the row stays black
    lit = np.where(np.logical_and.reduce(rows))[0]
    top, bot = int(lit.min()), int(lit.max())
    top, bot = top + 2, bot - 2                     # stay inside any soft edge
    return top - top % 2, (bot - top) - (bot - top) % 2


def words(path):
    from faster_whisper import WhisperModel
    pcm = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(np.frombuffer(pcm, np.int16).astype(np.float32) / 32768, word_timestamps=True, vad_filter=True)
    return [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]


def ass_time(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02}:{t % 60:05.2f}"


def plain_captions(ws, t0, pw, ph):
    """ASS file for --wide: plain white phrases, the way people subtitle a horizontal talking video."""
    chunks, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) == 6 or w[2][-1:] in ".,?!":
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    lines = []
    for i, c in enumerate(chunks):
        nxt = chunks[i + 1][0][0] if i + 1 < len(chunks) else c[-1][1] + .4
        txt = " ".join(x[2] for x in c).rstrip(",.")
        if i == 0 or chunks[i - 1][-1][2][-1:] in ".?!":     # capital only where a sentence starts
            txt = txt[:1].upper() + txt[1:]
        lines.append(f"Dialogue: 0,{ass_time(c[0][0] - t0)},{ass_time(min(nxt, c[-1][1] + .6) - t0)},Cap,,0,0,0,,{txt}")
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {pw}
PlayResY: {ph}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial,34,&H00FFFFFF,&H00FFFFFF,&H50000000,&H96000000,0,0,0,0,100,100,0.5,0,1,1,1.5,2,80,80,46,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(lines) + "\n"


def captions(ws, t0, hook):
    """ASS file: the hook pinned at the top, then 1-3 word chunks; the word being said is yellow."""
    chunks, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) == 3 or w[2][-1:] in ".,?!":
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    end = ws[-1][1] - t0 + .4
    lines = [f"Dialogue: 1,{ass_time(0)},{ass_time(end)},Hook,,0,0,0,,{hook}"]
    for c in chunks:
        for i, (s, e, _) in enumerate(c):
            nxt = c[i + 1][0] if i + 1 < len(c) else e
            txt = " ".join(("{\\c&H00E5FF&}" + x[2].upper() + "{\\c&HFFFFFF&}") if j == i else x[2].upper() for j, x in enumerate(c))
            lines.append(f"Dialogue: 0,{ass_time(s - t0)},{ass_time(max(nxt, e) - t0)},Cap,,0,0,0,,{txt}")
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hook,Anton,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,3,8,60,60,95,1
Style: Cap,Anton,124,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,2,60,60,{H - SQ_Y - W + 130},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("hook")
    ap.add_argument("--x", type=float, default=.5)
    ap.add_argument("--zoom", type=float)
    ap.add_argument("--out")
    ap.add_argument("--strip", help="top,height of the camera picture when auto-detect gets fooled by big text")
    ap.add_argument("--wide", action="store_true")
    a = ap.parse_args()
    w, h, dur = probe(a.src)
    top, sh = map(int, a.strip.split(",")) if a.strip else camera_strip(a.src, w, h, dur)
    ws = words(a.src)
    t0, t1 = max(0, ws[0][0] - .12), min(dur, ws[-1][1] + .4)
    out = a.out or os.path.join(HERE, "edits", os.path.basename(a.src))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    ass = out.rsplit(".", 1)[0] + ".ass"
    if a.wide:      # the camera picture as it is, scaled to 1080 wide (Instagram shows it that size anyway)
        fh = round(W * sh / w / 2) * 2
        open(ass, "w").write(plain_captions(ws, t0, W, fh))
        graph = (f"[0:v]crop={w}:{sh}:0:{top},hqdn3d=1.5:1.5:3:3,scale={W}:{fh}:flags=lanczos,unsharp=5:5:0.4,"
                 f"subtitles='{ass}':fontsdir='{FONT_DIR}'[v]")
    else:
        open(ass, "w").write(captions(ws, t0, a.hook.upper().replace("\n", "\\N")))
    zoom = a.zoom or max(1, 1.9 * w / W)        # past ~1.9x, TikTok's 540p/720p copies turn to mush
    cw, ch = int(w / zoom) // 2 * 2, int(sh / zoom) // 2 * 2
    cx, cy = int(np.clip(a.x * w - cw / 2, 0, w - cw)), top + (sh - ch) // 2
    fh = round(W * ch / cw / 2) * 2
    graph = graph if a.wide else (f"[0:v]split[a][b];"
             f"[a]crop={w}:{sh}:0:{top},scale=-2:{H},crop={W}:{H},gblur=sigma=40,eq=brightness=-0.25[bg];"
             f"[b]crop={cw}:{ch}:{cx}:{cy},hqdn3d=1.5:1.5:3:3,scale={W}:{fh}:flags=lanczos,unsharp=5:5:0.5[fg];"
             f"[bg][fg]overlay=0:{SQ_Y + (W - fh) // 2},subtitles='{ass}':fontsdir='{FONT_DIR}'[v]")
    subprocess.run([FF, "-v", "error", "-y", "-ss", str(t0), "-to", str(t1), "-i", a.src, "-filter_complex", graph,
                    "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
    os.remove(ass)
    print(out, f"{t1 - t0:.1f}s (was {dur:.1f}s)")


if __name__ == "__main__":
    main()
