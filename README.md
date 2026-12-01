# thekhizkhan: TikTok → Instagram

TikTok **@thekhizkhan** → Instagram **@khizkhan_**. No videos downloaded yet; this folder is just the tools.

## Files
- `tiktok_pull.py` downloads TikToks without the watermark into `videos/` and adds them to `queue.json` (caption cleaned for IG: #fyp, #foryou etc. removed).
- `ig_post.py` posts from `queue.json` as Reels through the official Instagram API. Dry run unless you add `--go`.
- `.env` holds the Instagram token (private, chmod 600). Never paste it in chat.
- `.tools/` holds yt-dlp and ffmpeg.

Run everything from this folder with `.tools/venv/bin/python`.

## Setup (once)
1. **Instagram:** switch @khizkhan_ to a Creator or Business account (Settings → Account type and tools → Switch to professional account).
2. **Meta app:** at developers.facebook.com → My Apps → Create app → use case "Manage messaging & content on Instagram" → API setup with Instagram login → add @khizkhan_ as a tester and accept it in the IG app → Generate token (needs `instagram_business_content_publish`).
3. **Save the token** by pasting it into this hidden prompt in Terminal:
   `read -rs "K?Paste IG token: " && printf 'IG_ACCESS_TOKEN=%s\n' "$K" >> ~/Desktop/thekhizkhan/.env && unset K && echo saved`
4. `.tools/venv/bin/python ig_post.py check` confirms the token and prints the `IG_USER_ID` line to add to `.env`.

## Everyday use
    .tools/venv/bin/python tiktok_pull.py --list                 # see what's on TikTok
    .tools/venv/bin/python tiktok_pull.py --limit 10             # download the newest 10
    .tools/venv/bin/python ig_post.py next                       # preview the next post
    .tools/venv/bin/python ig_post.py next --go                  # post it

Edit any caption in `queue.json` before posting. The saved token is a system-user token (never expires), linked to @khizkhan_ (IG_USER_ID 17841437225639089). Instagram allows 100 API posts per 24 h.

## Auto-posting (videos 11:07 am, 4:07 pm, 8:07 pm; photo posts 1:30 pm, 6:07 pm)
- Start:  `cp com.thekhizkhan.igpost.plist ~/Library/LaunchAgents/ && launchctl load ~/Library/LaunchAgents/com.thekhizkhan.igpost.plist`
- Stop:   `launchctl unload ~/Library/LaunchAgents/com.thekhizkhan.igpost.plist`
- Each run posts the next unposted video in `queue.json` and writes the link to `post_log.txt`. The Mac has to be on (a missed slot runs when it wakes).
- `captions.py` holds the captions in posting order; edit there and re-run it. Photo posts: photos in `photos/NN.jpg`; `slideshow.py` holds their order, sound and captions, and renders each into a 7-second Reel (slow push-in over one of the TikTok photo posts' sounds) in `edits/photo_NN.mp4`. They post on their own schedule (`ig_post.py next --kind photo`).

## Status (end of 2026-11-29)
- **Mac backup** (since 2026-11-30, GitHub's schedule stopped firing): launchd agents `com.thekhizkhan.backup.HHMM` run `backup_post.sh` 10 minutes after each slot (11:17 video, 1:40 photo, 4:17 video, 6:17 photo, 8:17 video). They post only if GitHub didn't (3-hour rule), then push. Needs the Mac on or it catches up on wake. Log: `.tools/backup.log`.
- Posting runs on **GitHub Actions**: private repo weareinsims/khizarkhan-poster, secrets IG_USER_ID + IG_ACCESS_TOKEN. 11:07 AM / 4:07 PM / 8:07 PM Toronto (cron in UTC; shift an hour in March). The Mac schedule is removed.
- Actions → Post to Instagram → Run workflow posts the next one straight away.
- Posted so far: 3 Reels (looks, getting lean, same place as last year). 18 left, about Dec 5.
- The 13 horizontal clips post as full-screen re-cuts from `edits/` (made by `edit.py`, hooks in `hooks.json`).
- 19 photo posts (AirDropped from the phone 2026-11-30; TikTok's photo files can't be fetched from here) go out at 1:30 PM and 6:07 PM, about 10 days. The 9 TikTok photo-post entries are skipped; only their sound is used.
- Before changing queue.json here: `git pull`, edit, commit, `git push`.
- Later: new video ideas/scripts (looks/attraction follow-ups, "talk to a stranger daily" series), add newer TikToks when the queue runs low.
