# youtube-to-agent (vendored)
Source: https://github.com/JensHeitmann/youtube-to-agent (MIT, see LICENSE.upstream)
Pinned commit: 218d3c788366429883a6947d6b716c2170026769 (v1.0.1, 9 Dec 2026)
Reviewed 21-22 Dec 2026: local pipeline (yt-dlp, ffmpeg, optional Whisper), no API key, network only to YouTube, PyPI, GitHub, Hugging Face (speech model);
setup writes to ~/.yt2agent, no sudo. Not used: upstream install.sh (global install of main) and `yt2agent setup --bootstrap-uv` (curl | sh).
Update only after reviewing the upstream diff and bumping the commit here.
