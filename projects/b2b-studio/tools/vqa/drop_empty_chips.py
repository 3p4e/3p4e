#!/usr/bin/env python3
"""After hide_films.py: a category chip whose count reached 0 (every film of that category retired, 6 Dec 2026) is removed, so the
gallery never offers an empty filter. Works on data-f (#grid) and data-c (#cgrid) chips; "all" chips stay.
  drop_empty_chips.py <page.html> ...     (edits in place; back up first)"""
import re, sys
for p in sys.argv[1:]:
    h = open(p, encoding="utf-8").read(); gone = []
    def rm(m):
        gone.append(m.group(2)); return ""
    h = re.sub(r'<button type="button" class="chip"[^>]*\b(data-[fc])="((?!all")[^"]+)"[^>]*>(?:(?!</button>).)*?<b[^>]*>0</b></button>\s?', rm, h, flags=re.S)
    open(p, "w", encoding="utf-8").write(h); print(p, "removed chips:", gone)
