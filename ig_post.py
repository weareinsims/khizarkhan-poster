"""Post videos from queue.json to Instagram (@khizkhan_) as Reels, through the official Instagram API.

  .tools/venv/bin/python ig_post.py check               # is the token working, which account is it
  .tools/venv/bin/python ig_post.py next                # dry run: show the next video and caption
  .tools/venv/bin/python ig_post.py next --go           # really post the next one
  .tools/venv/bin/python ig_post.py next 3 --go         # post the next 3 (one at a time)
  .tools/venv/bin/python ig_post.py next --kind photo --go   # the next photo post (slideshow.py makes those)
  .tools/venv/bin/python ig_post.py file clip.mp4 --caption "..." --go

Nothing is posted without --go. Needs IG_ACCESS_TOKEN and IG_USER_ID in .env (see README.md).
Instagram allows about 50 API posts per 24 hours; one a day looks better anyway.
"""
import json, os, sys, time
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
QUEUE = os.path.join(HERE, "queue.json")
API = "v23.0"
MIN_GAP = 3 * 3600          # never two posts of the same kind within 3 hours, so each one gets its run


def env():
    # GitHub Actions passes these as secrets; on the Mac they come from .env
    vals = {k: os.environ[k] for k in ("IG_ACCESS_TOKEN", "IG_USER_ID") if os.environ.get(k)}
    path = os.path.join(HERE, ".env")
    if os.path.exists(path):
        for line in open(path):
            if "=" in line and not line.startswith("#"):
                k, v = line.strip().split("=", 1)
                vals[k] = v
    if not vals.get("IG_ACCESS_TOKEN"):
        sys.exit("No IG_ACCESS_TOKEN in .env yet. See README.md, step 3.")
    return vals


E = {}


def graph():
    # Instagram Login tokens start with IG; Facebook Login (page-linked) tokens start with EA
    return f"https://graph.{'instagram' if E['IG_ACCESS_TOKEN'].startswith('IG') else 'facebook'}.com/{API}"


def call(method, path, **params):
    r = requests.request(method, f"{graph()}/{path}", params={**params, "access_token": E["IG_ACCESS_TOKEN"]}, timeout=60)
    data = r.json()
    if "error" in data:
        sys.exit(f"Instagram said: {data['error'].get('message')}")
    return data


def check():
    uid = E.get("IG_USER_ID")
    if not uid:   # system-user tokens (EA...) list their Instagram accounts here; Instagram Login tokens are the account
        uid = (call("GET", "me/assigned_instagram_accounts")["data"][0]["id"] if E["IG_ACCESS_TOKEN"].startswith("EA")
               else call("GET", "me", fields="user_id")["user_id"])
        print(f"Add this line to .env:  IG_USER_ID={uid}")
    me = call("GET", uid, fields="id,username,media_count")
    quota = call("GET", f"{uid}/content_publishing_limit", fields="quota_usage,config")["data"][0]
    print(f"Token works: @{me['username']} ({me['media_count']} posts). "
          f"API posts used today: {quota['quota_usage']}/{quota['config']['quota_total']}")


def post(path, caption):
    size = os.path.getsize(path)
    box = call("POST", f"{E['IG_USER_ID']}/media", media_type="REELS", upload_type="resumable",
               caption=caption, share_to_feed="true")
    with open(path, "rb") as f:
        up = requests.post(box.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{API}/{box['id']}",
                           headers={"Authorization": f"OAuth {E['IG_ACCESS_TOKEN']}", "offset": "0", "file_size": str(size)},
                           data=f, timeout=600)
    if not up.ok:
        sys.exit(f"Upload failed: {up.text[:300]}")
    for _ in range(60):                      # Instagram processes the video before it can go live
        status = call("GET", box["id"], fields="status_code,status").get("status_code")
        if status == "FINISHED":
            break
        if status == "ERROR":
            sys.exit(f"Instagram couldn't process {path}: {call('GET', box['id'], fields='status')}")
        time.sleep(10)
    else:
        sys.exit("Still processing after 10 minutes; try again later.")
    done = call("POST", f"{E['IG_USER_ID']}/media_publish", creation_id=box["id"])
    link = call("GET", done["id"], fields="permalink").get("permalink")
    print("Posted:", link)
    return link


def main():
    args = sys.argv[1:]
    go, force = "--go" in args, "--force" in args     # --force: post even if the last one was under 3 hours ago
    kind = args.pop(args.index("--kind") + 1) if "--kind" in args else "video"   # videos and photo posts run on their own schedules
    args = [a for a in args if a not in ("--go", "--force", "--kind")]
    if not args:
        sys.exit(__doc__)
    E.update(env())
    if args[0] == "check":
        return check()
    if not E.get("IG_USER_ID"):
        sys.exit("No IG_USER_ID in .env yet. Run: ig_post.py check")

    if args[0] == "file":
        cap = args[args.index("--caption") + 1] if "--caption" in args else ""
        print(f"{args[1]}\n---\n{cap}\n---")
        return post(args[1], cap) if go else print("Dry run. Add --go to post.")

    if args[0] == "next":
        if os.path.exists(os.path.join(HERE, "PAUSED")):    # delete the PAUSED file to start posting again
            return print(time.strftime("%Y-%m-%d %H:%M"), "paused, nothing posted")
        n = int(args[1]) if len(args) > 1 else 1
        queue = json.load(open(QUEUE))
        mine = [q for q in queue if q.get("kind", "video") == kind]
        todo = [q for q in mine if not q["posted"] and not q.get("skip")][:n]
        if not todo:
            return print(time.strftime("%Y-%m-%d %H:%M"), f"nothing left to post ({kind})")
        # posts made by hand (--force) are extras: they never push a scheduled slot back
        last = max((q.get("posted_at") or 0 for q in mine if not q.get("manual")), default=0)
        if go and n == 1 and not force and time.time() - last < MIN_GAP:   # a late scheduled run right after the one before
            return print(time.strftime("%Y-%m-%d %H:%M"), f"skipped: last {kind} post was under 3 hours ago")
        for q in todo:
            print(f"{q['file']}  ({q.get('views') or '?'} views on TikTok)\n---\n{q['caption']}\n---")
            if not go:
                continue
            q["posted"] = post(os.path.join(HERE, q["file"]), q["caption"])
            q["posted_at"] = time.time()
            q["manual"] = force or None
            json.dump(queue, open(QUEUE, "w"), indent=2, ensure_ascii=False)
        if not go:
            print("Dry run. Add --go to post.")


if __name__ == "__main__":
    main()
