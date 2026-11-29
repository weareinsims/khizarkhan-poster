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

## Auto-posting (3 a day: 11 am, 4 pm, 8 pm)
- Start:  `cp com.thekhizkhan.igpost.plist ~/Library/LaunchAgents/ && launchctl load ~/Library/LaunchAgents/com.thekhizkhan.igpost.plist`
- Stop:   `launchctl unload ~/Library/LaunchAgents/com.thekhizkhan.igpost.plist`
- Each run posts the next unposted video in `queue.json` and writes the link to `post_log.txt`. The Mac has to be on (a missed slot runs when it wakes).
- `captions.py` holds the captions in posting order; edit there and re-run it. Photo slideshows are marked `skip` (post those by hand with music).

## Status (2026-11-29)
- First Reel posted 3:46 PM: https://www.instagram.com/reel/DgVuCIITh8W/ — 21 left in queue, Mac schedule ON (11/4/8, 3-hour gap rule).
- 9 photo slideshows marked skip: repost by hand in the IG app with music.
- **Paused:** GitHub Actions move. Repo committed locally, remote = github.com/wearesims/khizkhan-poster; push failed "repository not found" (repo missing or push key lacks access to it). Before resuming, sync queue.json, then unload the Mac schedule.
