#!/bin/bash
cd /workspace; export PATH=/venv/main/bin:$PATH
python3 title_ltx.py flfix ice vout > flfix/log 2>&1; touch flfix/DONE
