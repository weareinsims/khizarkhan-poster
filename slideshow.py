"""Turn the TikTok photo posts into Reels: one photo, a slow push-in, and one of the TikTok sounds underneath.

  .tools/venv/bin/python slideshow.py          # render any that aren't in edits/ yet, and put them in queue.json

Photos live in photos/NN.jpg (saved from the TikTok app; TikTok won't hand them out otherwise).
The sounds are the TikTok photo posts' own audio that tiktok_pull.py saved (videos/<date>_<id>.mp3/.m4a), picked by mood.
They go out on their own schedule: ig_post.py next --kind photo (1:30 pm and 6:07 pm).
"""
import glob, json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
FF = os.path.join(HERE, ".tools/bin/ffmpeg")
QUEUE = os.path.join(HERE, "queue.json")
W, H, FPS = 1080, 1920, 30
SECS = 7                    # enough to read the text twice, short enough to loop

SOUNDS = {                  # TikTok photo post id -> what's on it
    "hype": "7677739054758251797",       # "Y'all better listen"
    "calm1": "7678156485100080405",
    "calm2": "7678172688409578773",
    "calm3": "7678183352138026260",
    "calm4": "7679295421897854228",
    "dare": "7681115798986984725",       # "Don't you dare"
    "nov13": "7707490585296325895",
    "coming": "7708200220852505864",     # "I'm coming for ya" (the 9K-view post)
    "calm5": "7710464750416596242",
}

POSTS = [  # (photo, sound, caption) in posting order: funny and deep take turns
    ("16", "coming", "Someone explain how it's already the end of the year 😭\n\n"
     "Blink once and it's November. Blink twice and it's 2027.\n\n"
     "What month did you lose track? 👇\n\n#relatable #timeflies #endofyear #funny #mood"),
    ("17", "hype", "Our generation got the worst timing on everything 💀\n\n"
     "Study time: COVID. Adult time: wars. Job time: AI. Marriage time: peak divorce rate.\n\n"
     "Tag someone who's living this 👇\n\n#genz #millennials #relatable #relatablememes #adulting"),
    ("02", "calm1", "Your value doesn't drop because someone can't see it.\n\n"
     "Not everyone is meant to understand you. That's their limit, not yours.\n\n"
     "Send this to someone who needs the reminder 🤍\n\n#selfworth #selflovejourney #healingjourney #mensmindset #knowyourworth"),
    ("07", "dare", "If your mother doesn't rage bait you, is she really your mother? 😂\n\n"
     "Every mum has a black belt in this.\n\n"
     "Tag your mum or send this to your siblings 👇\n\n#desimom #momlife #relatable #relatablememes #siblings"),
    ("18", "nov13", "Dating at 27 is a different game 😭\n\n"
     "You might meet someone with 3 kids. Or someone who just got a bed frame.\n\n"
     "Which one are you? 👇\n\n#datingadvice #singlelife #datinglife #relationshipadvice #relatable"),
    ("03", "calm2", "The fastest way to kill your dream? Ask everyone what they think of it.\n\n"
     "Most people can only see what they'd do. Build it quietly.\n\n"
     "Save this for when you need it 📌\n\n#movesinsilence #selfbelief #thatgirl #mensmindset #dreams"),
    ("05", "calm3", "Giving life advice, then adding \"idk tho\" just in case 😭\n\n"
     "Legally I am not responsible for what happens next.\n\n"
     "Tag the friend you do this to 👇\n\n#lifeadvice #relatable #besties #relatablememes #friends"),
    ("11", "calm4", "Don't go too deep. Overthinking creates problems that never existed.\n\n"
     "Half the stuff stressing you out only lives in your head.\n\n"
     "Save this for the next 2 AM spiral 📌\n\n#overthinking #healingjourney #protectyourpeace #mensmentalhealth #peace"),
    ("01", "calm5", "Thought I was posting too much… then I remembered I'm the CEO of this account 😌\n\n"
     "Post what you want, when you want.\n\n"
     "Who else needed permission? 👇\n\n#confidence #relatable #contentcreator #relatablememes #mensmindset"),
    ("14", "calm1", "\"A mind filled with negativity will find darkness even in the brightest places.\"\n\n"
     "Fix the lens before you blame the view.\n\n"
     "Send this to someone with a good heart 🤍\n\n#positivity #protectyourpeace #healingjourney #mensmindset #quotes"),
    ("13", "coming", "How do I make this my alarm sound? ⏰\n\n"
     "Nothing gets me out of bed faster.\n\n"
     "Would this wake you up? 👇\n\n#morningmotivation #relatable #relatablememes #alarm #mensmotivation"),
    ("04", "calm2", "Stop regretting your past mistakes. They made you, you.\n\n"
     "Regret is energy you'll never get back. Learn and move.\n\n"
     "Save this 📌\n\n#noregrets #healingjourney #selfgrowth #mensmindset #lifelessons"),
    ("08", "calm4", "Chase everything you want except love and death.\n\n"
     "They'll both find you when it's time.\n\n"
     "Agree? 👇\n\n#love #relationshipadvice #hopelessromantic #mensmindset #deepthoughts"),
    ("12", "calm3", "\"The myth is that there isn't enough time. There is plenty of time. There isn't enough focus.\"\n\n"
     "You win by putting your attention on better things.\n\n"
     "What's stealing your focus? 👇\n\n#focus #thatgirl #productivity #mensmindset #discipline"),
    ("10", "nov13", "Not every day you'll feel like yourself. Don't let it define you.\n\n"
     "Tomorrow will be better.\n\n"
     "Send this to someone having one of those days 🤍\n\n#mentalhealth #healingjourney #youarenotalone #mensmentalhealth #badday"),
    ("15", "calm5", "\"In fighting the difficulties, the inmost strength of the heart is developed.\" (Vincent van Gogh)\n\n"
     "Life gets harder as you grow. So do you.\n\n"
     "Save this for a hard week 📌\n\n#quotes #vangogh #healingjourney #mensmindset #resilience"),
    ("09", "dare", "\"Do not take life too seriously. You will never get out of it alive.\" (Elbert Hubbard)\n\n"
     "Laugh more. None of us are getting out of here anyway.\n\n"
     "Tag someone who takes life too seriously 👇\n\n#quotes #enjoylife #softlife #mensmindset #perspective"),
    ("06", "hype", "At a certain age you just accept it: you either got it or you don't. No need to cope.\n\n"
     "Be honest about where you are, then go to work.\n\n"
     "Agree? 👇\n\n#realtalk #selfawareness #selfworth #mensmindset #truth"),
    ("19", "calm2", "All good things must come to an end. 🌙\n\n"
     "Enjoy them while they're here.\n\n"
     "What's something you miss? 👇\n\n#nostalgia #hopelessromantic #deepthoughts #moments #mood"),
]


def sound_file(tid):
    return glob.glob(os.path.join(HERE, "videos", f"*_{tid}.*"))[0]


def render(pic, audio, out):
    n = SECS * FPS
    graph = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,eq=brightness=-0.25[b];"
             f"[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos[f];"
             # slow push-in so it plays like a video, not a still
             f"[b][f]overlay=(W-w)/2:(H-h)/2,scale={W * 2}:{H * 2},"
             f"zoompan=z='1+0.05*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS},format=yuv420p[v];"
             f"[1:a]atrim=0:{SECS},afade=t=in:d=0.3,afade=t=out:st={SECS - 1}:d=1[a]")
    subprocess.run([FF, "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", str(SECS), "-i", pic, "-i", audio,
                    "-filter_complex", graph, "-map", "[v]", "-map", "[a]", "-frames:v", str(n),
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", out], check=True, stdin=subprocess.DEVNULL)


def main():
    queue = json.load(open(QUEUE))
    have = {q["id"]: q for q in queue}
    for num, sound, caption in POSTS:
        pid, out = f"photo_{num}", os.path.join("edits", f"photo_{num}.mp4")
        if not os.path.exists(os.path.join(HERE, out)):
            render(os.path.join(HERE, "photos", f"{num}.jpg"), sound_file(SOUNDS[sound]), os.path.join(HERE, out))
            print("rendered", out)
        q = have.get(pid) or {"id": pid, "posted": None}
        if pid not in have:
            queue.append(q)
        q.update(kind="photo", file=out, caption=caption, sound=SOUNDS[sound])
    # the 9 TikTok photo posts themselves only gave us their sound
    for q in queue:
        if q.get("kind") == "photo" and not q["id"].startswith("photo_"):
            q["skip"] = "sound only; used under the photo_ posts"
    order = {f"photo_{num}": i for i, (num, _, _) in enumerate(POSTS)}
    photos = sorted((q for q in queue if q["id"] in order), key=lambda q: order[q["id"]])
    queue = [q for q in queue if q["id"] not in order] + photos
    json.dump(queue, open(QUEUE, "w"), indent=2, ensure_ascii=False)
    print(len(photos), "photo posts in queue.json")


if __name__ == "__main__":
    main()
