# Video stock on the Mumbai server vs. what is on bigdogma.tech (2026-12-22)

Method: every video file (mp4/webm/mov/m4v/mkv) under /opt, /root, /home, /srv, /var/www, /data, /mnt on the server. Hard links collapsed by inode, then a content
fingerprint (size + first/last 64 KB) to find byte-identical files. "On the site" = identical to a file inside /opt/stacks/bigdogma-site/site. Read-only; nothing moved or deleted.
Full list of everything not byte-identical to a site file: `VIDEO_STOCK_NOT_ON_SITE_2026-12-22.csv` (2,451 files).

| | files |
|---|---|
| Video paths found | 10,683 (the 7,369 under ai-studio-pitch are mostly hard-linked copies of the same clips per prospect page) |
| Distinct files after dedupe | 3,622 (23.8 GB) |
| Byte-identical to something on the site | 1,171 (3.6 GB) |
| Not identical to any site file | 2,451 (20.2 GB) |
| ...of which same filename as a site film (re-encode / other bitrate) | 308 |
| ...of which name never appears on the site | 2,143 (includes shot-level clips `*_sN_h/v`, watermarked copies in /opt/h3/marked, per-prospect copies in ai-studio-pitch, backups and rejects) |

Largest "not on the site" collections (distinct files): /opt/h3/marked 411 (watermarked copies of the H3 parts), ai-studio-pitch 751 (per-prospect pitch pages), bd_masters/showcase_20261207 220,
/opt/h3/BIG_DOGMA_H3_part1 126, part3 117, part5_new_contact 88, part4 48, showcase_20261205 79, showcase_o1_20261206 78, leads10 60, web_hold 69 / web_unmarked 42, japan_films 24, foton_v2_r1 22,
sector_films_w3 16, bakeoff_20261205 14.

## Winery videos
On the site now: cf_wine_1_social, cf_wine_2_story, cf_wine_3_commercial, cf_wine_4_commercial, cf_wine_5_explainer, cf_wine_6_story (+ 3 short "hunt" cuts for Slop Hunt), gallery loops x_wine_x1 and x_wine_x2.
In stock, not on the site:
- sector_wine_H3 (the H3 sector film): films 16:9 and 9:16, feed 1:1 and 4:5, pitch 16:9 and 9:16 (/opt/h3/BIG_DOGMA_H3_part1/...), plus pitch versions in part5_new_contact, plus watermarked copies of all of them in /opt/h3/marked.
- cf_wine_3_commercial and cf_wine_4_commercial: higher-bitrate masters in /opt/bd_masters/catfilms_v3 (7.3 and 5.2 MB; the site has 6.5 and 4.6 MB encodes).
- /opt/h3/web_hold/_site/sector_wine.mp4 (10.3 MB, 2 copies) and one differing per-prospect sector_wine_film.mp4 in ai-studio-pitch/site/lQJvR6-OjLuI8AXl.

## Wine-adjacent finished films (usable for a winery or wine-tourism pitch), not on the site
whisky, perfume, yacht, hotel (showcase 20261205 and showcase_o1_20261206 "cut/" 16:9 + 9:16 each; 8 + 8 films), food and real estate (sec11 final, v11/web, H3 sector_food / sector_real_estate in 6 formats),
cf_beverages_4_explainer_xx (/opt/bd_work/cardtest). The `*_sN_h/v` files are single shots, not finished films.

## Slop flags (checked 2026-12-23)
Two sources, matched to the stock by file name (not by content):
1. Slop Hunt player finds (offers.db, per film, no personal data read): 7 finds on 5 films, from one account: cf_agro_7_explainer, cf_expo_stand_5_story, cf_fitness_7_explainer, cf_horeca_5_commercial, cf_store_fitout_2_social. No winery film. 0 misses, 0 AI-referee targets.
2. The studio's own AI video QA of 5-6 Dec (/opt/bd_work/vqa/qa_summary.json, 379 flagged rows, all grade D or F): winery rows: sector_wine F (severity 2: hands blend into crate/grapes; fingers merge with glass stem; action rerender), cf_wine_4_commercial F (action rerender),
   cf_wine_5_explainer F (ghost double image of hands and stave in a crossfade), cf_wine_6_story F (hands holding shears and grapes fused). cf_wine_1, 2, 3 have no D/F row. sector_wine_H3 (not on the site) and x_wine_x1/x2 were never graded.
   The Slop Hunt catalogue (hunt_films.json) also holds the original defective versions of cf_wine_1, 3, 4, 5 and sector_wine (films/hunt/).

## Ranked lists for clean-up (built 2026-12-23, nothing deleted)
Sizes count real copies only (hard links counted once). Columns: status, QA grade/action/defect (matched by file name), MB per copy, path count, real copies, MB on disk, MB reclaimable by de-duplication.
- `VIDEO_RANK_DUPLICATES_2026-12-23.csv`: 367 videos with more than one real copy, 2.21 GB reclaimable (mostly the Dongfeng films duplicated in two pitch folders).
- `VIDEO_RANK_GRADE_F_NEVER_ON_SITE_2026-12-23.csv`: 227 films graded F, never on bigdogma.tech, 2.40 GB (200 "rerender", 27 "trim"). About 2 GB of it is under `/opt/stacks/ai-studio-pitch`, where old links may still use the files.
- `VIDEO_RANK_GRADE_F_RENAMED_SITE_2026-12-23.csv`: 214 films that share a name with a site film (re-encodes), 0.73 GB. The grade belongs to the site film, so check before removing.
- Excluded: 177 Slop Hunt originals (0.96 GB), which the game needs.

## De-duplication done (2026-12-23)
30 identical Dongfeng pitch films (checked byte for byte) were merged into hard links across the pitch folders OxP3uZTb98rdN6jr/CegvDyepwY9S_SVi and Db8BWFqb61qUsaV0/86Am30u5AEc41QYR. 902 MB freed (free space 336 MB -> 1.3 GB). Record with checksums: /opt/bd_work/dedupe_dongfeng_20261223.tsv on the Mumbai server. The pitch container still serves the files (HTTP 200).

## QA of the stock winery films (finished 2026-12-23)
`tools/vqa/vqa_wine.py` graded six films that are in stock but not on the site: `sector_wine_H3` (16:9 and 9:16), the `cf_wine_3` and `cf_wine_4` masters, the older `sector_wine` (web_hold) and the per-prospect `sector_wine_film`. Result for all six: no defect confirmed at any timestamp, grade D. **Correction 2026-12-23: do not read this as "clean".** The check could not fail (default grade, weak judge) and it did not cover cf_wine_1-6; see QA_POSTMORTEM_cf_wine_6_2026-12-23.md. cf_wine_5 and cf_wine_6 are retired. The D is the grading rule's default for films that carry no completed critique (no shot prompts exist for these), not a defect finding. Read it as "nothing found by the frame checks", not as "approved".
