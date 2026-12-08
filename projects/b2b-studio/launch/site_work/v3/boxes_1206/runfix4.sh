#!/bin/bash
cd /workspace; export PATH=/venv/main/bin:$PATH
python3 title_ltx.py flfix3 ice vout > flfix3/log 2>&1; touch flfix3/DONE
