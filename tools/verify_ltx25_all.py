#!/usr/bin/env python3
"""Verify all 87 LTX-2.5 package clips against the package gates."""
import json, subprocess, sys
from pathlib import Path

PKG = Path('/a0/usr/uploads/abra_ltx25_pkg/ABRACADABRA_LTX25_PACKAGE')
K = PKG / 'keyframes'
VDIR = Path('/a0/usr/projects/vast/media/abracadabra_render/ltx25_package')

MAP = {
    'bg_day': ('start_bg_day_1280x704.png'