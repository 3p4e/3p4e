# Stage 6 — feedback loop (METHODOLOGY.md §2 Stage 6)

Every 2 weeks, pull **counts only** from the server (no personal data in the repo):
e-mails sent, opens, page views and replies **per sector, per country, per tier**.

## How
1. On the outreach machine, count from the scratchpad + Hostinger stats: sent.log lines per key prefix,
   Hostinger Mail API open/click stats per message, pitch-page views from the site analytics (per token/sector).
2. Fill `feedback.json` (structure: `country -> sector -> {sent, opens, page_views, replies}`; tier optional).
3. Run `python3 feedback.py` — it prints per-sector reply rates and the two rule flags:
   - **DROP**: 0 replies after 40+ sends in that sector
   - **DOUBLE**: reply rate above 5%
   and the re-weighted **"Our proof" score (0–3)** to carry into the next market screen (Stage 1, criterion 5).
4. Commit the updated feedback.json + the printed report (counts only — never addresses).

## Privacy
Counts only. No e-mail addresses, no names, no tokens in this folder (build_index.py's personal-data
guard applies to dossiers; the same discipline applies here by hand).
