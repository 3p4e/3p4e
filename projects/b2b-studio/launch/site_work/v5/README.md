# v5: live at https://bigdogma.tech/ (root) · assets in /v5/

What changed from v4: the scroll-scrubbed winery film is gone. A fixed background layer plays every light clip the studio has
(73 gallery loops + 50 intro clips + hero = 124), shuffled, crossfading, independent of scrolling (pause / next controls,
paused on hidden tab, reduced motion and Save-Data start paused). New sections: film gallery (139 films, 37 sector chips, lightbox),
How it's made (6 image→video pairs, 7 stage-by-stage build-ups), packages (the live offer configurator: prices and form come from the
studio's catalogue), FAQ. Deliver / reel / route / contact stay.

Build: `python3 assemble.py` (index.html from index_v4_base.html + app5.js), `python3 make_home.py` (home.html = site root index.html).
Data: `python3 build_data.py <classic.html> <i18n.js> <media_ls.txt>` -> data/ (catalogue + per-language strings, taken from the live classic page).
Unreviewed by native speakers: the new strings in i18n5.js (all languages) and mk. Film titles/FAQ/package text are the studio's own existing text
(film titles in sq/sr/hr/sl/bg/zh are English in the studio's own i18n.js).
