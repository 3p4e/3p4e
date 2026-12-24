# bigdogma.tech v4 (preview, noindex)

Single-file, no build step. Serve the folder and open `index.html`:

    python3 -m http.server 8044   # then http://localhost:8044/

- Scroll moment: the scrollbar plays a winery concept film (frame sequence, `frames/d` landscape, `frames/m` portrait).
- Also: sector reel, self-drawing process path, packages, fitted wordmark. EN / МК toggle.
- Built from the Scrolltide AI Studio skill (patterns: engine, film, reel, drawn, type, reveals). Lenis is vendored in `lenis.min.js`.
- Frames come from `films/cf_wine_3_commercial.mp4` on the live site (cut at 22.6 s, before that film's own end card).
- Prices are not shown on this page; the packages link to the v3 price configurator.

## Languages (8, matching v3)
mk (default), en, sq, sr (Latin), hr, sl, bg, zh. Picked from `?lang=`, then the shared `bd_lang` key, then `bd4-lang`, then mk.
en and mk copy is inline in `index.html`; the other six live in `i18n4.js`. The six were written for this page and
need a native-speaker pass before launch (package names Squire/Herald/Knight/Baron/Emperor stay Latin, as in v3).
Fonts: Inter, Instrument Serif and JetBrains Mono carry latin-ext (and Inter/Mono Cyrillic) via `unicode-range`.
Instrument Serif has no Cyrillic, so mk/bg headlines use an upright Source Serif 4 fallback. zh uses system CJK fonts.
