# Third-party skills installed 21 Dec 2026 (owner request: five trending skills)

All five were located by web search, cloned to a scratch folder, and reviewed before install: SKILL.md frontmatter read,
scripts grepped for install hooks, network calls, credential reads and shell pipes. No install hooks or exfiltration
patterns found. The reviews are targeted, not a full audit of every file (Visualize is 139 MB). All are MIT unless noted.

| Skill | Upstream | Pinned commit | Where | Notes |
|---|---|---|---|---|
| antialgorithm | github.com/mankidev/antialgorithm | c40b602 | .claude/skills/antialgorithm | Pushes away from the first, average creative pick. States that CLAUDE.md rules win. |
| scrolltide-ai-studio | github.com/scrolltide/ai-studio-skill | c8f31ea | .claude/skills/scrolltide-ai-studio | Scroll-driven sites, 9 templates; screenshot checks need Playwright + Chromium. A paid library exists behind a separate MCP (not configured). |
| visualize | github.com/Aaryan1524/Visualize | b4811cf | .claude/skills/visualize (git-ignored, run tools/install_skills.sh) | Standalone HTML 3D/2D explainers. Needs Node 24+ and Chrome. Voice-over scripts call local tools (execFileSync). 139 MB. |
| cartoon-3d-short + captions | github.com/fahniazz/claude-shorts-skills | e744eb1 | .claude/skills/cartoon-3d-short, .claude/skills/captions | three.js + Remotion, no AI video model. Optional ElevenLabs voice script reads a key only if you set one. |
| sprite-stacking | github.com/danielwh2/sprite-stacking | d375859 | .claude/skills/sprite-stacking | Four views to a rotatable pixel-art stack. Turntable only; the "drive it" part is not in the skill. |

## Choices to know about
- "Claude Shorts" is ambiguous. agricidaniel/claude-shorts clips long videos; fahniazz/claude-shorts-skills makes 3D
  cartoon shorts with no AI video generation, which matches the description, so that one was installed.
- Not installed from the Shorts pack: minecraft-story and minecraft-shorts. minecraft-story can register a PreToolUse hook
  and is not relevant to the studio.
- Nothing has been run yet. First real use happens on an owner-approved task.
- To update a pin, re-clone, re-read SKILL.md and the scripts, then change the commit.

## Added later on 21 Dec: cinebox-previz
CineBox vendored in tools/cinebox (pinned bb80db7, MIT, reviewed). Skill: .claude/skills/cinebox-previz/SKILL.md. See PREVIZ_AND_REVIEW_WORKFLOW_2026-12-21.md.

## Added 22 Dec: youtube-to-agent
JensHeitmann/youtube-to-agent vendored in .claude/skills/youtube-to-agent (pinned 218d3c7, v1.0.1, MIT, reviewed). Tool home ~/.yt2agent (yt-dlp, no Whisper by default;
`yt2agent setup --whisper none`, rerun `yt2agent doctor` in a new container). Not used: upstream install.sh and --bootstrap-uv (curl | sh). Auto-use row in CLAUDE.md.
Work folders go to yt2agent-work/ (git-ignored); never commit transcripts.
Tested 22 Dec: setup and doctor pass; fetching from this cloud container is blocked by YouTube (bot_check, sign-in). Works on a normal machine or with owner-approved cookies (YT2AGENT_COOKIES_FROM_BROWSER); not set up here.
