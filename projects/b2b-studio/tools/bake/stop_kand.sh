#!/bin/bash
pkill -f "venv_kand/bin/python kand_bake" ; sleep 3; echo "$(date +%T) KAND_STOPPED after 1 clip (30 min per clip)" >> /workspace/logs/vid.log
