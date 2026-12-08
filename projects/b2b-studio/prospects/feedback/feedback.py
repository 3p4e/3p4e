#!/usr/bin/env python3
"""Stage 6 feedback loop: read feedback.json, print per-sector reply rates, rule flags and the
re-weighted "Our proof" score (0-3) for the next market screen.

Rules (METHODOLOGY §2 Stage 6):
  DROP   : 0 replies after 40+ sends in that sector
  DOUBLE : reply rate above 5%
Our proof score: 3 if rate > 5% | 2 if rate > 2% | 1 if replies > 0 | 0 if no replies yet
                 (forced 0 with DROP flag when sent >= 40 and replies == 0)
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent

def main():
    data = json.loads((ROOT / "feedback.json").read_text())
    print(f"{'country':8s} {'sector':12s} {'sent':>5s} {'opens':>6s} {'views':>6s} {'replies':>8s} {'rate':>7s}  flags / Our-proof")
    any_data = False
    for country, sectors in data.items():
        if country.startswith("_"):
            continue
        for sector, c in sectors.items():
            sent, replies = c.get("sent", 0), c.get("replies", 0)
            rate = (replies / sent * 100) if sent else 0.0
            flags = []
            if sent >= 40 and replies == 0:
                flags.append("DROP")
            if sent and rate > 5:
                flags.append("DOUBLE")
            proof = 3 if rate > 5 else 2 if rate > 2 else 1 if replies > 0 else 0
            if sent >= 40 and replies == 0:
                proof = 0
            if sent:
                any_data = True
            print(f"{country:8s} {sector:12s} {sent:>5d} {c.get('opens',0):>6d} {c.get('page_views',0):>6d} "
                  f"{replies:>8d} {rate:>6.1f}%  {' '.join(flags) or '-':12s} proof={proof}")
    if not any_data:
        print("\nNo sends recorded yet — baseline state (BE pilot not yet sent).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
