# Handover: finish the music-only rule on all films (25 Dec 2026)
Owner's rule: `CLAUDE.md`, film rule 3, and `VIDEO_STANDARD_PRACTICE.md` section 0b. This document has no film names or paths, because the repository is public.

## State (read-only scan of the web server, nothing changed)
| Place | Different sound tracks | Clear speech (3 s or more) | Possible speech (0.5 to 3 s) | Only volume dips |
|---|---|---|---|---|
| Studio site | 334 | 0 | 22 | 155 |
| Pitch pages | 346 | 0 | 23 | 97 |
| Download host | 15 | 5 | 0 | 4 |
| Pitch backup folder (not public) | 24 | 24 | 0 | 0 |
| Masters | 172 | 114 | 6 | 7 |
| Work folders | 173 | 33 | 9 | 33 |
532 tracks need a fix or a listen; 52 of them were found in a page. Copies share a track, and each track is counted once, at its most public place.
Not checked: YouTube, email attachments, other machines, listening by a person.

**Why the dips are there:** on 3 Dec the voice was cut out of the mix and the old music kept. That music had been turned down under the voice. The full rebuild of 24 Dec used a new bed: only 2 of its 98 tracks show a dip.

## Lists
- Every film with place, problem and times: the owner's private page (link in the owner's chat).
- Full paths: server `/opt/bd_work/private/sound_audit_20261225/paths.csv` (id, problem, area, copies, path). Pitch paths are private links: never copy them here.

## Work order
1. The 52 films found in a page. 2. Other public files. 3. Stored files.
Per film: back up; one new steady bed over the full length, picture stream copied; `tools/audio_audit.py` shows no speech and no dips; `tools/qa_gate.py check --stage publish` passes on the exact file; replace every copy; check the live link.
Method and scripts: `tools/rebuild_20261224/`. Do not use `remove_speech.py` or `music_only.py`.

## Ask the owner first
- Which music bed: the source and licence of the bed used on 24 Dec are not documented. Our own ACE-Step beds (`music/`) are the safer choice.
- Foton: kept its Macedonian speech by the owner's decision of 4 Dec. Does the new rule end that?
- Masters: make music versions beside them, or overwrite the voiced originals? Overwriting cannot be undone.
