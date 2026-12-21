# CineBox (vendored)
Source: https://github.com/zubair-trabzada/CineBox  (MIT, see LICENSE)
Pinned commit: bb80db7b275ed7f5f622f526dc035b6ccc195ebc (18 Dec 2026)
Reviewed 21 Dec 2026: local C++17 software renderer; pipes frames to a local ffmpeg; no network access, no secrets; output paths are
whitelisted. Left out on purpose: install.sh (downloads upstream main), examples/*.mp4 (20 MB), docs images, START-HERE.html.
Studio use: see .claude/skills/cinebox-previz/SKILL.md. To update, review the upstream diff first and bump the commit here.
