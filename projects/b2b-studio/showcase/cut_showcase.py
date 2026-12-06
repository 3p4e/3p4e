#!/usr/bin/env python3
"""Showcase edit (1 Dec 2026): 16:9 (1920x1080) and 9:16 (1080x1920) cuts from the reviewed clips (picks/trims in
RENDER_REVIEW_2026-12-01.md), 0.4 s crossfades, AI label from frame 1, end card, ACE-Step music bed (fade in/out), -14 LUFS.
usage: cut_showcase.py <clip dir (film/<id>.mp4)> <music dir (<film>_t<n>.wav)> <refs dir (film/<key>.png)> <out dir> [films]"""
import os, sys, subprocess
CL, MU, RF, OUT = sys.argv[1:5]; ONLY = set(sys.argv[5:]); T = f"{OUT}/tmp"; os.makedirs(T, exist_ok=True)
FONT = os.environ.get("FONTS", "/tmp/claude-0/-home-user-3p4e/50442171-da10-52d9-9948-b5cc07f6bc8a/scratchpad/brand/fonts")
F = lambda w: f"{FONT}/Oswald-{w}.ttf"
XF, SEG = 0.4, 4.6   # hard cuts between shots, 0.4 s fade into the end card only (test 2 Dec: dissolves ghosted two cars)
# (clip id, start s, length s or None = SEG); ("photo", key, s) = official product photo, slow push
EDL = {
 "shipbottle": dict(brand=None, title="Ship in a Bottle", take=1,
    h=[("s1_h_c2",), ("s2_h_c2",), ("s3_h_c1",), ("s4_h", 0, 2.6), ("s5_h",)],
    v=[("s1_v",), ("s2_v",), ("s3_v", 0, 2.2), ("s4_v",), ("s5_v",)]),
 "smokva": dict(brand="Smokva Bay", title="The Fig Opens", take=1,
    h=[("s1_h_c2",), ("s2_h_c2",), ("s3_h",), ("s4_h", 0, 2.4), ("s5_h",)],
    v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v", 0, 2.4), ("s5_v",)]),
 "quick": dict(brand="Quick Sigorta", title="Old Toy, New Shine", take=1,
    h=[("s1_h_c2",), ("s2_h",), ("s3_h",), ("s4_h",), ("s5_h",)],
    v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),
 "riviera": dict(brand="Riviera", title="Drawn by Water", take=2,
    h=[("s1_h_c2",), ("s2_h_c1",), ("s3_h",), ("s4_h",), ("s5_h",)],
    v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),
 "dyness": dict(brand="Dyness", title="The City Inside the Battery", take=1,
    h=[("s1_h_c2",), ("s2_h",), ("s3_h_c2",), ("s4_h",), ("s5_h",)],
    v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),
 "clonakilty": dict(brand="Clonakilty Distillery", title="A Storm in a Glass", take=1,
    h=[("s1_h_c2",), ("s2_h_c2",), ("s3_h", 0, 2.6), ("s4_h",), ("s5_h", 0, 1.6), ("photo", "bottle", 3.2)],
    v=[("s1_v", 0, 3.0), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v", 0, 1.6), ("photo", "bottle", 3.2)]),
 "eldrive": dict(brand="Eldrive", title="Rivers of Light", take=1,
    h=[("s1_h_c2",), ("s2_h",), ("s3_h",), ("s4_h",), ("s5_h",)],
    v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),
 "swissarabian": dict(brand="Swiss Arabian", title="Scent You Can See", take=2,
    h=[("s1_h_c2",), ("s2_h_c2", 0, 3.4), ("s3_h", 0, 2.6), ("s4_h",), ("s5_h",)],
    v=[("s1_v", 0, 1.6), ("s2_v",), ("s3_v", 0, 2.6), ("s4_v",), ("s5_v",)]),
}

# v2 remakes (owner 2 Dec: photoreal, premium; the first versions were too childish). Picks are set after the clip review.
# _r2 review 4 Dec 17:20 (orig vs re-render strips): r2 used where clearly better -- amrut_a s2_h, amrut_c s3_h, fountainepajot_a s2_h,
# nishane_b s3_v, numarine_b s4_v, pearl_a s1_h (first 3 s), sec_ebike s1_v. r2 rejected -- fountainepajot_a s2_v (a splash appears; orig kept at 2.0 s),
# nishane_b s3_h (a flame on the cap; orig kept at 2.0 s), sec_chocolate s4_v and sec_tech s1_v (same defect again; orig cut short before it).
# _r2 review box B 4 Dec 19:15: r2 used for evn_a s5_v and evn_b s4_v (first 3.5 s). The other 13 re-renders were not clearly better
# (atara_a/b: same geometry drift; chargego_a s3_v: ghosting; chargego_b/c, evn_a s2, evn_b s3_v/s4_h, evn_c: same as the originals),
# so the originals stay with their existing trims.
EDL.update({
 "quick2": dict(brand="Quick Sigorta", title="Second Shine", take=1,
    h=[("s1_h",), ("s2_h_c2",), ("s3_h_c2",), ("s4_h",), ("s5_h",)], v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),
 "dyness2": dict(brand="Dyness", title="Lights Stay On", take=1,
    h=[("s1_h", 0, 3.0), ("s2_h",), ("s3_h_c2",), ("s4_h_c1",), ("s5_h",)], v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),
 "smokva2": dict(brand="Smokva Bay", title="Morning in the Bay", take=1,
    h=[("s1_h",), ("s2_h_c2",), ("s3_h_c2",), ("s4_h",), ("s5_h",)], v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),
 "onedrop": dict(brand=None, title="One Drop", take=1,
    h=[("s1_h",), ("s2_h_c1",), ("s3_h_c1",), ("s4_h",), ("s5_h",)], v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),
})

# v3 (three films per company) + flexible-LED films 4-5: hero (dev) shot = "_c1" unless a pick says otherwise; picks/trims from the clip review
def _v3(brand, title, dev, pick=None, trim=None):   # NB: trim applies to the 16:9 list only; a 9:16 trim needs an explicit v=[...]
    pick, trim = pick or {}, trim or {}
    h = []
    for i in range(1, 6):
        cid = f"s{i}_h" + (("_c" + str(pick.get(i, 1))) if i == dev else "")
        h.append((cid, 0, trim[i]) if i in trim else (cid,))
    return dict(brand=brand, title=title, take=1, h=h, v=[(f"s{i}_v",) for i in range(1, 6)])
EDL.update({
 "riviera_b": _v3("Riviera", "Golden Hour Lines", 3, trim={4: 3.0}), "riviera_c": _v3("Riviera", "Into the Cove", 2, trim={3: 2.0}),
 "clonakilty_b": _v3("Clonakilty Distillery", "From Barley to Bottle", 3, pick={3: 2}, trim={4: 2.0}),
 "clonakilty_c": _v3("Clonakilty Distillery", "Atlantic Light", 1, pick={1: 2}),
 "eldrive_b": _v3("Eldrive", "Charged at Dawn", 2, pick={2: 2}), "eldrive_c": _v3("Eldrive", "Four Seasons", 2, pick={2: 2}, trim={5: 2.5}),
 # Oud: s3_h a second rose grows in -> 1.8 s; s1_v the sticks rearrange -> 2.0 s; s5 bottle has no label / turns into a box -> official photo
 "swissarabian_b": dict(brand="Swiss Arabian", title="Oud", take=1,
    h=[("s1_h",), ("s2_h_c1",), ("s3_h", 0, 1.8), ("s4_h",), ("photo", "bottle", 3.0)],
    v=[("s1_v", 0, 2.0), ("s2_v",), ("s3_v",), ("s4_v",), ("photo", "bottle", 3.0)]),
 "swissarabian_c": _v3("Swiss Arabian", "Marine", 2),
 "dyness_b": _v3("Dyness", "Quiet Power", 2, trim={1: 2.5, 4: 2.0}), "dyness_c": _v3("Dyness", "Through the Storm", 2, pick={2: 2}),
 "quick_b": _v3("Quick Sigorta", "Rain Check", 2, pick={2: 2}, trim={5: 3.0}), "quick_c": _v3("Quick Sigorta", "Every Mile", 2, pick={2: 2}, trim={4: 3.0}),
 "smokva_b": _v3("Smokva Bay", "Stone and Sea", 2, pick={2: 2}), "smokva_c": _v3("Smokva Bay", "Slow Days", 3, pick={3: 2}),
 # Light in Motion: hero c1 (c2 background turns grey); s4_v a jellyfish spills past the window frame at the end -> 3.0 s
 "flexled_d": dict(_v3(None, "Light in Motion", 1), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v", 0, 3.0), ("s5_v",)]),
 # Shape of Light: hero c1; s5 the camera pushes into the billboard until the building is lost -> h 3.0 / v 2.5; s2_v the grid dissolves -> 3.0
 "flexled_e": dict(_v3(None, "Shape of Light", 2, trim={5: 3.0}), v=[("s1_v",), ("s2_v", 0, 3.0), ("s3_v",), ("s4_v",), ("s5_v", 0, 2.5)]),
 # First Light: s5_v the leaf jumps from the left to the right of the bottle -> 2.6 s
 "sec_cosmetics": dict(_v3(None, 'First Light', 3), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v", 0, 2.6)]),
 # The Kitchen at Seven: s1 the island's marble pattern morphs after ~2.5 s; s4 the drawer front changes as it closes
 "sec_furniture": dict(_v3(None, 'The Kitchen at Seven', 5, trim={1: 2.4, 4: 3.0}), v=[("s1_v", 0, 2.4), ("s2_v",), ("s3_v",), ("s4_v", 0, 2.6), ("s5_v",)]),
 "sec_water": _v3(None, 'Source', 1),
 # Steam: s1_v the pool changes shape as the camera rises -> 2.4 s; s5_h the pull-back reveals a new tree -> 3.5 s
 "sec_spa": dict(_v3(None, 'Steam', 1, trim={5: 3.5}), v=[("s1_v", 0, 2.4), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),
 # The Clinic: hero c2 (c1 the doors multiply); s1 the doors/walls morph as the camera reaches them -> h 2.8 / v 2.2;
 # s4 the instruments tangle and the tray bends -> h 3.0 / v 2.0
 "sec_clinic": dict(_v3(None, 'The Clinic', 1, pick={1: 2}, trim={1: 2.8, 4: 3.0}), v=[("s1_v", 0, 2.2), ("s2_v",), ("s3_v",), ("s4_v", 0, 2.0), ("s5_v",)]),
 # Quiet Winter: s1 the facade shifts close up -> 3.5 s; s3 the dog's head and body re-form -> 2.6 s; s4_v objects appear on the wall -> 2.4 s;
 # s5 a new canopy grows on the house during the orbit -> h 3.0 / v 2.6
 "sec_heatpump": dict(_v3(None, 'Quiet Winter', 1, trim={1: 3.5, 3: 2.6, 5: 3.0}), v=[("s1_v", 0, 3.5), ("s2_v",), ("s3_v", 0, 2.6), ("s4_v", 0, 2.4), ("s5_v", 0, 2.6)]),
 # Morning in the City: hero c1 (c2 the skyline re-forms); s2_h an extra armchair appears -> 3.0 s
 "sec_bank": _v3(None, 'Morning in the City', 1, trim={2: 3.0}),
 "sec_education": _v3(None, 'First Day', 1),
 "sec_jewellery": dict(_v3(None, 'Fine Light', 1, trim={5: 3.0}), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v", 0, 3.0)]),
 "sec_industrial": dict(_v3(None, 'Made Here', 1, trim={3: 2.5}), v=[("s1_v",), ("s2_v",), ("s3_v", 0, 2.5), ("s4_v",), ("s5_v",)]),   # s3_v the robot arm grows an extra segment in the second half
 "sec_tech": dict(_v3(None, 'Small Wonders', 1, pick={1: 2}), v=[("s1_v", 0, 1.5), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),   # s1_h c1 the speaker swells into a glowing box; s1_v the speaker turns into a lamp -> _r2 re-render
 "sec_ebike": dict(_v3(None, 'City in Motion', 1, pick={1: 1}), v=[("s1_v_r2",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),   # s1_v double-exposure ghost of the bike mid-shot -> _r2 re-render
 "sec_it": _v3(None, 'Signal', 1),
 "sec_logistics": dict(_v3(None, 'On Time', 1, trim={5: 3.0}), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v", 0, 3.0)]),   # s5 the truck cab changes shape as it turns to camera
 "sec_fashion": dict(_v3(None, 'Thread', 1, trim={3: 2.5}), v=[("s1_v",), ("s2_v", 0, 2.5), ("s3_v", 0, 2.5), ("s4_v",), ("s5_v",)]),   # s3 the thread spools multiply into round rolls; s2_v a head grows on the headless form
 "sec_tiles": _v3(None, 'Stone, Water, Light', 1),
 "sec_coffee": _v3(None, 'From Cherry to Cup', 1),
 "sec_chocolate": dict(_v3(None, 'Slow Gold', 1, trim={3: 2.5}), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v", 0, 1.4), ("s5_v",)]),   # s3_h a broken piece jumps and glows orange in the second half; s4_v the box doubles into a ghost -> _r2 re-render
 "sec_pet": _v3(None, 'Real Ingredients, Real Joy', 1, trim={2: 2.0}),   # s2_h the salmon fillet doubles into a ghost mid-shot (9:16 steak is clean); hero c1 (c2 the dog's ears morph)
 "sec_outdoor": dict(_v3(None, 'The Outdoor Room', 1, pick={1: 2}), v=[("s1_v",), ("s2_v", 0, 2.5), ("s3_v",), ("s4_v",), ("s5_v",)]),   # s1_h c1 the terrace turns into a lounge interior; s2_v the pool reshapes and new buildings grow
 "sec_paint": dict(_v3(None, 'Colour Moves In', 1), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v", 0, 2.5)]),   # s5_v a red tiled roof grows on the flat-roofed house
 "sec_origin": _v3(None, 'Origin', 1),
 "sec_agri": _v3(None, 'The Season', 1),
 "sec_gear": dict(_v3(None, 'Into the Wild', 1, trim={2: 1.2, 4: 2.0}), v=[("s1_v",), ("s2_v", 0, 1.2), ("s3_v",), ("s4_v", 0, 2.0), ("s5_v",)]),   # s2 the ski turns into a board and the boot loses it (only the first second holds); s4 the backpack sprouts a second pack
 "sec_packaging": _v3(None, 'Made to Hold', 1, trim={4: 2.5}),   # s4_h the stacked boxes double into a ghost in the second half (9:16 is clean)
 "sec_yacht": dict(_v3(None, 'Open Water', 1, pick={1: 2}, trim={2: 3.2, 3: 2.5}), v=[("s1_v",), ("s2_v", 0, 2.5), ("s3_v", 0, 3.0), ("s4_v",), ("s5_v",)]),   # O1 re-render 6 Dec: s1_h c2 (c1 smears/ghosts the wake after 4 s); s2_h sofa reshapes after ~3.3 s; s3_h rail smears after ~2.5 s; s2_v table reshapes after ~2.5 s; s3_v rail posts shift after ~3 s; s4, s5 clean
 "sec_whisky": dict(_v3(None, 'Patience', 1, pick={1: 2}, trim={2: 2.5, 5: 3.2}), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v", 0, 3.0), ("s5_v",)]),   # O1 re-render 6 Dec: s1_h c2 (steadier light beam); s2_h the second still vanishes after ~2.6 s; s5_h decanter push-in kept to 3.2 s; s4_v the barley smears after ~3 s; s3 (glass only, clear ice) and the rest clean
 "sec_evcharge": dict(_v3(None, 'Charged', 1, trim={3: 3.2}), v=[("s1_v",), ("s2_v", 0, 4.0), ("s3_v",), ("s4_v", 0, 3.5), ("s5_v", 0, 2.5)]),   # O1 re-render 6 Dec: no badge/plate/text in any clip; s1_h c1 (c2 nearly static); s3_h connector blurs after ~3.3 s; s2_v car softens at the end; s4_v a parked car shifts after ~3.6 s; s5_v panel rows stretch after ~2.6 s
 "sec_hotel": dict(_v3(None, 'Stay', 1, trim={2: 2.0, 3: 2.5, 5: 3.5}), v=[("s1_v",), ("s2_v", 0, 2.5), ("s3_v", 0, 3.0), ("s4_v",), ("s5_v", 0, 3.0)]),   # O1 re-render 6 Dec: s2_h the camera flies to the balcony and the room loses its bed after ~2 s; s3_h the pool reshapes after ~2.6 s; s5_h kept to 3.5 s; s2_v a curtain billows over the frame after ~2.6 s; s3_v the pool reshapes after ~3 s; s5_v palms smear after ~3 s; s1, s4 clean
 "sec_perfume": _v3(None, 'Essence', 1),   # O1 re-render 6 Dec: all clips clean; s1_h c1 (c2 swells the bottle rounder after ~2 s); the bottle and its smooth round cap match in s1 and s5 (s5 is a Qwen edit of the approved s1 keyframe); the s5 highlight is a facet catching light, checked at full size
 "sec_insurance": dict(_v3(None, 'Covered', 1, trim={1: 2.5, 2: 2.5}), v=[("s1_v", 0, 2.5), ("s2_v",), ("s3_v",), ("s4_v", 0, 2.0), ("s5_v", 0, 3.5)]),   # O1 re-render 6 Dec: s1 the house reshapes as the camera turns (both takes, both formats) after ~2.6 s; s2_h the parked car pivots after ~2.6 s; s4_v tulips and shelves change after ~2 s; s5_v the camera passes the boat; s3, s4_h, s5_h, s2_v clean
 "dongfeng_a": _v3('Dongfeng', 'Shine GS · After Dark', 2), "dongfeng_b": _v3('Dongfeng', 'Mage PHEV · Quiet Power', 2),
 "dongfeng_c": dict(_v3('Dongfeng', 'Huge · Roads of Macedonia', 2), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v", 0, 3.5)]),   # s5_v the roof distorts as the camera sweeps past in the last second
 "dongfeng_d": _v3('Dongfeng', 'Vigo · Weekend Wild', 2),
 "dongfeng_e": dict(_v3('Dongfeng', 'Box · City Play', 2), v=[("s1_v",), ("s2_v",), ("s3_v", 0, 2.5), ("s4_v",), ("s5_v",)]),   # hero c1 (c2 motion-blurs into a smear); s3_v the car turns into a different hatchback
 "dongfeng_f": dict(_v3('Dongfeng', 'Mage · Alpine Light', 2, pick={2: 2}), v=[("s1_v",), ("s2_v", 0, 3.0), ("s3_v",), ("s4_v",), ("s5_v", 0, 3.5)]),   # hero c2 (c1 turns side-on and the body reshapes); s2_v/s5_v the body drifts as the camera closes in
 "dongfeng_g": _v3('Dongfeng', 'Shine · Coastal Lines', 2),
 "dongfeng_h": _v3('Dongfeng', 'Shine Max · Business Class', 2, trim={5: 2.5}),   # hero c1 (c2 smears); s5_h the sedan drives out of frame and vanishes in the second half
 "dongfeng_i": _v3('Dongfeng', '007 · Electric Silhouette', 2),
 "dongfeng_j": _v3('Dongfeng', '008 · Family Horizon', 2, trim={5: 3.0}),   # s5_h the push-in ends with the car filling the frame
 "dongfeng_k": dict(_v3('Dongfeng', 'Voyah Courage · Bold Terrain', 2, pick={2: 2}, trim={5: 3.5}), v=[("s1_v",), ("s2_v", 0, 2.5), ("s3_v", 0, 3.0), ("s4_v",), ("s5_v", 0, 3.5)]),   # hero c2 (c1 the storm sky jumps to clear); s2_v/s3_v the sky and terrain switch mid-shot; s5 the push-in fills the frame
 # branded concept films (3 Dec 2026): picks and trims after review
 "domes_a": _v3('Domes Resorts', 'Still Water', 2, pick={2: 2}),   # c2 reveals the coastline
 "domes_b": dict(_v3('Domes Resorts', 'Aegean Day', 4, pick={4: 2}, trim={2: 2.0, 5: 3.0}), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v",)]),   # s2 one towel becomes two; s5 the doors multiply
 "domes_c": dict(_v3('Domes Resorts', 'Blue Hour', 4, pick={4: 2}, trim={3: 2.5}), v=[("s1_v",), ("s2_v",), ("s3_v", 0, 2.5), ("s4_v",), ("s5_v",)]),   # s3 the lanterns vanish
 "pearl_a": dict(_v3('Pearl Yachts', 'Pearl Hour', 3), h=[("s1_h_r2", 0, 3.0), ("s2_h",), ("s3_h_c1",), ("s4_h",), ("s5_h",)]),   # s1 a second yacht appears
 "pearl_b": _v3('Pearl Yachts', 'Open Water', 1, trim={4: 3.0}),   # s4 another yacht appears ahead
 "pearl_c": dict(_v3('Pearl Yachts', 'After Dark', 3), v=[("s1_v",), ("s2_v",), ("s3_v", 0, 2.8), ("s4_v",), ("s5_v",)]),   # hero c1 (c2 yacht swings round); s3_v top-down yacht turns side-on
 "numarine_a": _v3('Numarine', 'Effortless Exploration', 1),
 "numarine_b": dict(_v3('Numarine', 'Warm Waters', 3, trim={4: 3.0}), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v_r2",), ("s5_v",)]),   # s4 deck pool spills / turns into the bow
 "numarine_c": dict(_v3('Numarine', 'Built to Go Far', 4), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v", 0, 3.0), ("s5_v",)]),   # hero c1 (c2 yacht spins); s4_v yacht turns
 "amrut_a": dict(brand='Amrut Distilleries', title='Tropical Maturation', take=1,   # s2_h the drop on the barrel head morphs -> 2.0; s5 label lettering garbled -> official photo
    h=[("s1_h",), ("s2_h_r2",), ("s3_h_c1",), ("s4_h",), ("photo", "bottle", 3.0)], v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("photo", "bottle", 3.0)]),
 "amrut_b": dict(brand='Amrut Distilleries', title='Two Barleys', take=1,   # hero c2 (c1 smoke curls into a hoop); s5 label lettering garbled -> official photo
    h=[("s1_h",), ("s2_h",), ("s3_h",), ("s4_h_c2",), ("photo", "bottle", 3.0)], v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("photo", "bottle", 3.0)]),
 "amrut_c": dict(_v3('Amrut Distilleries', 'Amber Night', 2), h=[("s1_h",), ("s2_h_c1",), ("s3_h_r2",), ("s4_h",), ("s5_h",)], v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v", 0, 2.5), ("s5_v",)]),   # s3_h a third cinnamon stick appears; s4_v label lettering forms
 "nishane_a": dict(brand='Nishane', title='Shadow Play', take=1,   # s5 the bottle base turns faceted / cap changes -> official photo
    h=[("s1_h",), ("s2_h_c1",), ("s3_h",), ("s4_h",), ("photo", "bottle", 3.0)], v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("photo", "bottle", 3.0)]),
 "nishane_b": dict(brand='Nishane', title='City of Two Shores', take=1,   # s3 the cap splits open -> 2.0 s; s5 the cap splits in two -> official photo
    h=[("s1_h_c1",), ("s2_h",), ("s3_h", 0, 2.0), ("s4_h",), ("photo", "bottle", 3.0)], v=[("s1_v",), ("s2_v",), ("s3_v_r2",), ("s4_v",), ("photo", "bottle", 3.0)]),
 "nishane_c": dict(_v3('Nishane', 'Hacivat Notes', 4), v=[("s1_v", 0, 2.5), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v", 0, 2.5)]),   # s1_v the pineapple slice turns into a half; s5_v the cap splits into a crown
 "zunder_a": _v3('Zunder', 'Ultra-Fast', 4, pick={4: 2}),   # c1 the charger smears
 "zunder_b": _v3('Zunder', 'Sun Roads', 2, trim={3: 2.2}),   # s3 a road sign appears
 "zunder_c": dict(_v3('Zunder', 'Night Stop', 2, trim={2: 2.2}), v=[("s1_v",), ("s2_v", 0, 2.2), ("s3_v",), ("s4_v",), ("s5_v",)]),   # s2 the canopies warp
 "evn_a": dict(_v3('EVN Македонија', 'Across the Country', 3, pick={3: 2}, trim={2: 2.5}), v=[("s1_v",), ("s2_v", 0, 2.5), ("s3_v",), ("s4_v",), ("s5_v_r2",)]),   # s2/s5 the charger reshapes; s5_v r2 holds its shape (19:15 review)
 "evn_b": dict(_v3('EVN Македонија', 'Energy. Life. Future.', 3, pick={3: 2}, trim={4: 2.5}), v=[("s1_v",), ("s2_v",), ("s3_v", 0, 2.0), ("s4_v_r2", 0, 3.5), ("s5_v",)]),   # s3/s4 the column changes material, car merges; s4_v r2 no ghost car (19:15 review)
 "evn_c": dict(_v3('EVN Македонија', 'EVN Green', 1, trim={3: 2.5}), v=[("s1_v",), ("s2_v",), ("s3_v", 0, 2.5), ("s4_v",), ("s5_v",)]),   # s3 the cabinet splits open
 "maktur_a": _v3('Македонијатурист', 'Nature & Resort', 2),
 "maktur_b": dict(_v3('Македонијатурист', 'City Evening', 2), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v", 0, 2.5), ("s5_v",)]),   # hero c1 (c2 windows change); s4_v bar dissolves
 "maktur_c": _v3('Македонијатурист', 'The Stay', 1, trim={3: 2.5}),   # s3_h nightstand and pillows morph as the camera turns
 "chargego_a": dict(_v3('Charge&GO', 'Plains', 3, pick={3: 2}), v=[("s1_v",), ("s2_v",), ("s3_v", 0, 2.5), ("s4_v",), ("photo", "charger", 3.0)]),   # hero c2; s3_v/s5_v garbled screen lettering
 "chargego_b": dict(_v3('Charge&GO', 'Sun to Car', 2, pick={2: 2}, trim={5: 2.5}), v=[("s1_v",), ("s2_v",), ("s3_v", 0, 3.0), ("s4_v",), ("s5_v",)]),   # hero c2 (c1 panels blow out); s5_h canopy grows into one roof; s3_v roof frame changes
 "chargego_c": dict(_v3('Charge&GO', 'Every Day', 1, trim={2: 2.5}), v=[("s1_v",), ("s2_v", 0, 2.0), ("s3_v",), ("s4_v",), ("s5_v",)]),   # hero c1 (c2 car drives into the lens); s2 charger face dissolves
 "atara_a": dict(_v3('Atara Development', 'Haia', 2, trim={5: 3.0}), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v", 0, 3.0), ("s5_v", 0, 2.5)]),   # s5 villa geometry shifts as the camera turns; s4_v wall pattern changes
 "atara_b": dict(_v3('Atara Development', 'Isola', 3, trim={1: 2.5, 5: 3.0}), v=[("s1_v", 0, 2.0), ("s2_v",), ("s3_v", 0, 2.5), ("s4_v",), ("s5_v", 0, 2.5)]),   # villa geometry reshapes as the camera pushes in (s1, s3_v, s5)
 "atara_c": dict(_v3('Atara Development', 'On the Waterfront', 2, pick={2: 1}, trim={4: 3.0}), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v", 0, 3.0), ("s5_v",)]),
 "fairline_a": _v3('Fairline Yachts', 'First Light Run', 3, pick={3: 2}),   # hero c2 (c1 yacht swings round)
 "fountainepajot_a": dict(_v3('Fountaine Pajot', 'First Morning Aboard', 3, pick={3: 2}), h=[("s1_h",), ("s2_h_r2",), ("s3_h_c2",), ("s4_h",), ("s5_h",)], v=[("s1_v",), ("s2_v", 0, 2.0), ("s3_v",), ("s4_v",), ("s5_v",)]),   # hero c2; s2 cushions jump around the trampoline
 "galeon_a": dict(_v3('Galeon Yachts', 'Flagship at Dawn', 3), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v", 0, 3.0)]),   # s5_v the flybridge reshapes as the camera nears
 "absolute_a": dict(_v3('Absolute Yachts', 'A Deeper Experience', 3, trim={5: 3.0}), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v", 0, 3.0)]),   # s5 extra decks grow on the flybridge
 "gulfcraft_a": _v3('Gulf Craft', 'Arabian Gulf Morning', 2),
 "omniyat_a": dict(_v3('OMNIYAT', 'Waterfront Silence', 2, trim={5: 2.5}), v=[("s1_v",), ("s2_v",), ("s3_v",), ("s4_v",), ("s5_v", 0, 2.5)]),
 "andermatt_a": dict(_v3('Andermatt Swiss Alps', 'Four Seasons in the Valley', 3), v=[("s1_v", 0, 4.0), ("s2_v",), ("s3_v",), ("s4_v", 0, 3.5), ("s5_v",)]),   # s1_v the lake turns into a rock field in the last second; s4_v the pool and window frame melt at the end
 "lanserhof_a": _v3('Lanserhof', 'Marbella, from 2027', 3),
 "carpathian_a": dict(_v3('Carpathian Single Malt', 'Whisky of the Wild', 1, trim={2: 2.5}),   # s2 the labels came out as plain colour blocks and fill the frame in the push-in -> 2.5; s5 unlabelled bottles -> official photo
    h=[("s1_h_c1",), ("s2_h", 0, 2.5), ("s3_h",), ("s4_h",), ("photo", "bottles", 3.0)], v=[("s1_v",), ("s2_v", 0, 2.5), ("s3_v",), ("s4_v",), ("photo", "bottles", 3.0)]),
 "mammotion_a": _v3('Mammotion', 'Perfect Lines', 3),
})
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "24"]
def run(a): subprocess.run(a, check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def esc(t): return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%").replace(",", "\\,")
def card(fid, e, W, H, out, d=3.6):
    """End card (owner 5 Dec 2026): the stacked lockup (BD mark + BIG / DOGMA / AI STUDIO | MK, brand/make_lockup.py) fades in on the
    studio black; concept line for brand films below it; AI disclosure at the bottom. Lockup PNGs: brand/lockup_card_h.png (16:9) and
    lockup_card_v.png (9:16, mark above the text), looked up next to this script or in ../brand."""
    v = H > W; s = 1.5 if v else 1.0
    lk = next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), n) for n in
              (f"lockup_card_{'v' if v else 'h'}.png", f"../brand/lockup_card_{'v' if v else 'h'}.png")) if os.path.exists(p))
    lw = 600 if v else 1000; ly = int(H * (0.30 if v else 0.30))
    L = []
    if e["brand"]: L += [(F(400), f"Concept film · not commissioned by {e['brand']}", 30, "0xd0d0d0", int(H * (0.78 if v else 0.74)), 0.6)]
    L += [(F(400), "AI-generated video", int(24 * s), "0x9a9a9a", H - int(90 * s), 0.4)]
    vf = ",".join(f"drawtext=fontfile={fn}:text='{esc(t)}':fontsize={z}:fontcolor={c}:x=(w-tw)/2:y={y}:alpha='min(1,max(0,(t-{a})/0.35))'" for fn, t, z, c, y, a in L)
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0b0d:s={W}x{H}:r=24:d={d}", "-loop", "1", "-t", str(d), "-i", lk,
         "-filter_complex", f"[1:v]scale={lw}:-1:flags=lanczos,format=rgba,fade=t=in:st=0.15:d=0.6:alpha=1[lk];[0:v][lk]overlay=(W-w)/2:{ly}:shortest=1,{vf},fade=t=in:st=0:d=0.3",
         "-an", "-t", str(d)] + ENC + [out])
for fid, e in EDL.items():
    if ONLY and fid not in ONLY: continue
    for ar, (W, H) in (("16x9", (1920, 1080)), ("9x16", (1080, 1920))):
        fin = f"{OUT}/{fid}_{ar}.mp4"
        if os.path.exists(fin): continue
        geo = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
        silent = f"{T}/{fid}_{ar}_v.mp4"
        if not os.path.exists(silent):
          parts, lens = [], []
          for k, it in enumerate(e["h" if ar == "16x9" else "v"]):
              p = f"{T}/{fid}_{ar}_{k}.mp4"
              if it[0] == "photo":
                  d = it[2]; src = f"{T}/{fid}_{it[1]}_trim.png"   # official product photo (white background), trimmed to the product
                  from PIL import Image, ImageOps
                  im = Image.open(f"{RF}/{fid}/{it[1]}.png").convert("RGB"); bb = ImageOps.invert(im).point(lambda v: 255 if v > 12 else 0).getbbox()
                  pad = int(0.04 * max(im.size)); im.crop((max(0, bb[0]-pad), max(0, bb[1]-pad), min(im.width, bb[2]+pad), min(im.height, bb[3]+pad))).save(src)
                  bg = f"color=c=white:s={W}x{H}:r=24:d={d}"   # official photos are on white: white field
                  run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", bg, "-loop", "1", "-t", str(d), "-i", src, "-filter_complex",
                       f"[1:v]scale=-2:{int(H*0.86)}:flags=lanczos,format=rgba[p];[0:v][p]overlay=(W-w)/2:(H-h)/2:shortest=1,fade=t=in:st=0:d=0.4", "-an", "-t", str(d)] + ENC + [p])
              else:
                  st = it[1] if len(it) > 1 else 0.0; d = it[2] if len(it) > 2 else SEG
                  run(["ffmpeg", "-v", "error", "-y", "-ss", str(st), "-t", str(d), "-i", f"{CL}/{fid}/{fid}_{it[0]}.mp4", "-vf", geo, "-an"] + ENC + [p])
              parts.append(p); lens.append(dur(p))
          c = f"{T}/{fid}_{ar}_card.mp4"; card(fid, e, W, H, c); parts.append(c); lens.append(dur(c))
          ins = sum([["-i", p] for p in parts], []); n = len(parts) - 1   # shots: hard cuts (concat); card: 0.4 s fade
          off = sum(lens[:-1]) - XF
          fc = "".join(f"[{k}:v]" for k in range(n)) + f"concat=n={n}:v=1:a=0,fps=24,settb=1/24[body];[{n}:v]fps=24,settb=1/24[card];[body][card]xfade=transition=fade:duration={XF}:offset={off:.3f}[xc];"
          last = "[xc]"
          s = 1.5 if H > W else 1.0   # AI label from frame 1 (top-left, small) over the picture, not over the end card
          lab = f"drawtext=fontfile={F(400)}:text='AI-generated':fontsize={int(22*s)}:fontcolor=white@0.75:x={int(28*s)}:y={int(24*s)}:enable='lt(t,{off:.2f})'"
          run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", fc + f"{last}{lab}[o]", "-map", "[o]", "-an"] + ENC + [silent])
        if os.environ.get("VIDEO_ONLY"): print("PICTURE", silent, flush=True); continue
        tot = dur(silent); mus = f"{MU}/{fid}_t{e['take']}.wav"
        run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", mus, "-filter_complex",
             f"[1:a]atrim=0:{tot:.3f},afade=t=in:st=0:d=0.6,afade=t=out:st={tot-2.2:.3f}:d=2.2,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", fin])
        print("OK", fin, f"{tot:.1f}s", flush=True)
