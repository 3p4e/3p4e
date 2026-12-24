# Tools and skills: options we may use (research notes, 21 Dec 2026)

Status of everything below: researched from public docs and registries only. Nothing is installed or tested here.
Skill descriptions come from registry and mirror pages, not from reading each SKILL.md, so open the upstream file
before installing. No private data, addresses or secrets in this file.

## A. Video and motion tools

### OpenCut (open-source video editor, MIT)
- Repo: https://github.com/OpenCut-app/OpenCut  (many forks exist; treat this one as canonical)
- What it is: browser-based editor (timeline, multi-track, preview, in-browser MP4 export). A rewrite with a Rust core
  is in progress; tracking issue https://github.com/OpenCut-app/OpenCut/issues/811 lists an Editor API, plugins,
  an MCP server for AI agents and headless batch rendering as PLANNED, not shipped.
- Scope for us: manual touch-ups of finished films by a person (trim, crossfade fix after slop review).
- Not in scope: automated splicing (ffmpeg and catfilms/splice_shots.py stay), generation (LTX, HiDream stay).
- Purpose if adopted: a human editing room. Revisit when headless mode and the MCP server ship; then test whether an
  agent can replace some splice scripts. Test plan: load one live MP4, trim 1 s, crossfade, export, compare duration.

### Reanimate (Haskell, SVG-based animation)
- Repo: https://github.com/Lemmih/reanimate ; docs https://hackage.haskell.org/package/reanimate
- What it is: animations written as Haskell code; frames are SVG, rasterised (Inkscape, rsvg-convert or browser) and
  encoded with ffmpeg. Needs Haskell and LaTeX tooling; marked experimental.
- Scope for us: vector title cards, animated logo, diagram or maths explainers.
- Not in scope: editing or compositing AI-generated footage.
- Purpose if adopted: deterministic branded end cards. Weak fit: our stack is Python and ffmpeg, and Remotion or
  HyperFrames cover the same need with web tools. Default decision: do not adopt; use Remotion or HyperFrames first.

## B. Writing and prompting skills (Claude skills)

How to read the scope lines: "use for" is where it earns its place in this project; "guardrails" are our standing rules.

### Grill Me
- Source: Matt Pocock's skills collection (MIT) and many mirrors, e.g. https://www.skills.sh/alirezarezvani/claude-skills/grill-me
- What it does: interviews you one question at a time through the decision tree of a plan until both sides agree.
  Asks, does not draft. Upstream sets manual invocation only ("grill me").
- Use for: plan gates before spending money or sending mail, e.g. the car render (provider, settings, pull and
  destroy steps), a new outreach wave, a pricing change.
- Guardrails: it only asks; any approval still has to come from the owner. Record the answers in a handover doc.

### Humanizer
- Source: https://github.com/blader/humanizer (MIT; 35 patterns from Wikipedia's "Signs of AI writing"; forks exist)
- What it does: finds and rewrites AI-sounding patterns in text; can calibrate to a writing sample.
- Use for: polishing outreach emails and pitch-page copy so they read naturally; comparing before and after.
- Guardrails: facts, prices and the opt-out line must not change (check against offer/catalog.py after any rewrite).
  Our films stay labelled as AI-generated (EU AI Act Article 50 line in emails). Humanizing text must not hide that.
  Review a sample per language; it is tuned for English.

### STE (Simplified Technical English, ASD-STE100)
- Standard: https://asd-ste100.org (free; Issue 9, Jan 2025). Community skill versions are paraphrases, e.g. the
  Hermes "simple-english" skill (53 rules) and a Claude output-style gist. Full compliance needs the official dictionary.
- What it is: controlled English: one meaning per word, short active sentences, simple tenses.
- Use for: runbooks, handover docs, the Modal and render checklists, and emails to recipients whose first language is
  not English (Balkans, Türkiye, Caucasus, Asia). Clear short sentences also translate better.
- Guardrails: use as a style guide, not a certification claim. Verify rule wording against the official text.

### Prompt Master
- Source: https://github.com/nidhinjs/prompt-master (MIT; profiles for 30+ AI tools incl. image and video)
- What it does: writes or repairs a prompt for a named target tool; activates only when asked.
- Use for: drafting and tightening keyframe and clip prompts (LTX, HiDream-O1, Higgsfield models), and LLM prompts for
  the QA audits.
- Guardrails: our rules still win: positive wording only (describe what we want, no negative lists), premium and
  non-slop look. Confirm it has profiles for our exact models before relying on it; test on 5 shots against current prompts.

### Copywriting (coreyhaines31/marketingskills)
- Source: https://github.com/coreyhaines31/marketingskills (install: npx skills add coreyhaines31/marketingskills --skill copywriting)
- What it does: writes or rewrites marketing page copy (clarity over cleverness, benefits over features), reads a
  product-marketing context file first, and self-checks against an "AI tells" list. A separate copy-editing skill
  handles line edits.
- Use for: pitch-page headlines and sections, offer wording, studio site pages.
- Guardrails: create the context file first (studio line "BIG DOGMA · AI STUDIO | MK", offer, pilot prices from
  offer/catalog.py, sectors). Never invent claims, clients or numbers. Facts come from the catalogue and the
  recipient's own site.

## A2. Added 21 Dec (video tutorials)
See PREVIZ_AND_REVIEW_WORKFLOW_2026-12-21.md: adopted items (free three.js previz, independent verifier, per-second notes) and parked options (HyperFrames, Earshot, Cineabox, WAN 2.2 trial).

## C. Suggested order of trial (small, reversible)
1. STE on one runbook (car render) and compare readability. No install needed beyond a style note.
2. Humanizer plus Copywriting on two existing email drafts; diff the result; keep only changes that pass the fact check.
3. Prompt Master on 5 car-clip prompts; render only after owner approval of spend.
4. Grill Me before the next paid GPU render and the next outreach wave.
5. OpenCut and Reanimate: park; recheck OpenCut's tracking issue quarterly.

Install notes: skills go in .claude/skills/<name>/SKILL.md (project) or ~/.claude/skills (user). Review each SKILL.md
before enabling; treat it as third-party instructions.
