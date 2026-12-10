# DD/AZ reference analysis — non-explicit cinematography and shot plan

**Analysis date:** 2026-12-10  
**Source:** user-supplied `0-02-05-a5f.mp4`  
**Scope:** non-graphic camera, lighting, blocking, motion, encoding, and edit analysis only. No explicit prompts, explicit generations, source frames, or source video are included in this commit.

## Technical profile

- Container duration: 61.347 seconds
- Video: 1280×720, HEVC
- Audio: AAC, mono, 44.1 kHz
- Average bitrate: approximately 7.48 Mbps
- Decoded video frames: 5,243
- Frame rate: variable, averaging approximately 86.96 fps
- One bedroom setting; light bedding, neutral furniture, and white cabinetry
- A vertical third-party source watermark occupies the right edge

The source's variable frame rate must not be copied into the generation workflow. Normalize motion analysis to 24 fps before making direct comparisons with the Kandinsky tests. No source media or watermark is redistributed here.

## Frame-level transition findings

All 5,243 frames were decoded for numerical analysis. One-second visual samples and before/after transition frames were also reviewed. The sequence behaves as a continuous single-location setup with three strong editorial reframings rather than location changes.

| Timestamp | Finding |
|---|---|
| 0:00–0:18.424 | Medium-wide two-shot; diagonal seated/reclining blocking; environment and body positions readable |
| 0:18.424 | Abrupt punch-in to much tighter coverage |
| 0:18.424–0:34 | Medium-close coverage; upper bodies and faces receive more emphasis; visible motion increases |
| 0:34–0:47.294 | Increasingly tight crop; environmental context is reduced and motion blur becomes more noticeable |
| 0:47.294 | Abrupt punch-out to a wider two-shot |
| 0:47.294–0:56.286 | Wider coverage restores spatial orientation |
| 0:56.286–end | Final punch-in; sequence ends without a composed fade or resolution |

The three largest whole-image changes occurred at **18.424, 47.294, and 56.286 seconds**. No separate-location hard-cut candidates were detected by the conservative numerical screen.

## Cinematography observations

### Camera

- Mostly fixed within each coverage phase; energy comes from subject movement and editorial reframing rather than continuous camera motion.
- Slightly elevated viewpoint with diagonal blocking across the bed.
- Deep focus and wide-angle perspective resemble small-sensor or phone-style capture.
- Digital punch-ins produce restrictive crops. A generated adaptation should use separately composed shots instead of enlarging one master frame.

### Lighting and palette

- Soft, broad illumination with limited theatrical shadow.
- White bedding and cabinetry provide bright reflected fill.
- Warm skin tones contrast with a restrained gray-and-white environment.
- Exposure remains broadly stable; tighter coverage measures darker because less of the bright room is visible.

### Structure worth retaining

The useful rhythm is **wide → close → wide → close**. The wider passages establish geography and reset orientation; the closer passages increase intimacy. The source's explicit action, branding, and restrictive anatomy crops are not part of the adaptation plan.

## Within-reference motion measurements

Grayscale frame differences were measured at 160×90. These numbers are valid only for comparisons inside this source and are not directly comparable with the earlier 24 fps Kandinsky development gate.

| Coverage phase | Mean frame-to-frame motion, 0–255 scale |
|---|---:|
| Opening wider coverage | 0.704 |
| First extended close coverage | 1.437 |
| Return to wider coverage | 0.956 |
| Final close coverage | 1.821 |

Tighter phases contain more visible pixel motion. Mean consecutive-frame correlation was 0.997341; the largest individual changes coincide with the three editorial reframings.

## Non-explicit AZ/DD adaptation

Use a three-shot, 15-second romantic proof. Generate a composition-matched keyframe for each shot rather than forcing one keyframe through multiple crops.

### Shot A — 0–5 seconds: establishing two-shot

DD foreground-left and AZ background-right, clearly adult and fully clothed, seated close together on a bed. Soft neutral lighting, relaxed conversation, and a gradual lean into an embrace. Locked camera. Preserve both faces and the room geometry.

### Shot B — 5–10 seconds: planned medium close-up

Use a new, properly composed closer keyframe. A brief kiss, one hand resting on the other subject's shoulder, natural blinking and breathing. Keep both faces visible for identity evaluation and avoid cropping hands unnaturally.

### Shot C — 10–15 seconds: wider resolution

Return to the wider composition. The characters separate slightly, smile, and share a forehead touch before a gentle fade to black.

## Pipeline implications

- The current O1/K6 result remains a static development candidate, not production accepted: mean motion is 0.420352 against the >0.60 development requirement.
- Do not solve low motion by relaxing the recorded threshold.
- Keep Qwen as the source-card facial-fidelity benchmark and O1 as the current composition/temporal-stability candidate.
- Build separate keyframes for the three planned compositions; do not digitally crop one master image to imitate the source.
- Run a motion-only controlled test before nearby-seed reproducibility or a higher-quality pilot.
- No render, rental, or higher-quality pilot is authorized by this document.

## Reproduction notes

Numerical analysis used full OpenCV decoding, 160×90 grayscale consecutive-frame differences, consecutive-frame correlation, and a conservative hard-cut candidate screen. Visual review used one-second contact sheets plus paired frames around the largest changes. Intermediate source frames remain local working material and are intentionally excluded from GitHub.
