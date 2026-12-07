#!/bin/bash
cd /workspace; export PATH=/venv/main/bin:$PATH
python3 title_ltx.py flfix2 ice vout > flfix2/log 2>&1; touch flfix2/DONE
