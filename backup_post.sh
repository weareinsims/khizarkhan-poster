#!/bin/zsh
# Mac backup for the GitHub schedule: runs 10 minutes after each slot (launchd) and posts only if GitHub didn't.
# ig_post.py's 3-hour rule makes it a no-op when the slot already went out.
cd "$(dirname "$0")" || exit 1
kind=$1
git pull -q --rebase || exit 1
.tools/venv/bin/python ig_post.py next --kind "$kind" --go | tee -a post_log.txt
git add queue.json post_log.txt
git diff --cached --quiet || { git commit -qm "posted (Mac backup)" && git push -q; }
