"""Prompt wording corrected 1 and 2 Jan 2027; take 2701 used the older text, see git history.
New Year film, test A: 2026 is destroyed and 2027 forms out of the same blast, one 10 s take, invented woman (no real person). Uses ComfyUI/input/nye.jpg if it is there, else text only."""
import json, os
from magi import W
N, W4 = '"2026"', '"2027"'
def text(pic): return json.dumps({"global_caption": {
    "core_caption": f"An elegant woman walks calmly towards the camera at night while fire reaches four giant concrete numbers {N} far behind her, the numbers crack, burst apart from inside and collapse, and out of the same fireball the burning numbers {W4} form in the sky behind her.",
    "format_and_structure": "10-second live-action shot from a big-budget action film, one continuous take, chronological.",
    "narrative_and_emotional_design": "She leaves the old year behind, eyes ahead: calm confidence in front, enormous destruction behind, then the new year is born from the fire.",
    "visual_design": "Realistic live-action night cinematography at 25 frames per second, real fire and heavy black smoke, true physical debris, warm firelight from behind on her hair and shoulders, soft cool light on her face, natural skin, wet reflecting asphalt, deep focus.",
    "audio_design": "Footsteps, fire and one deep boom only.",
    "continuity_requirements": ["The same woman with the same face, long black satin gown and red sash through the whole clip, always seen from the front, complete body and natural walk.", "She stays far in front of the fire; the flames stay behind her.", f"Before the blast the four numbers read {N}; after it the four burning numbers read {W4} in the same place and size.", "One continuous take, camera gliding slowly backwards in front of her at her walking speed."]},
  "reference_bank": [{"id": "woman", "appearance_or_design": "an invented elegant woman in her thirties with a fuller figure, long dark wavy hair, closed-lip confident smile, long black satin gown, red sash at the waist"},
    {"id": "old_year", "appearance_or_design": f"four separate solid concrete numbers {N}, each as tall as a house, standing in a row about 40 metres behind her, readable above her"},
    {"id": "new_year", "appearance_or_design": f"four separate numbers {W4} made of bright dense golden flame, as tall as the old ones, clean and readable"}] + ([{"id": "first_frame", "appearance_or_design": "The woman walking towards the camera with the four intact numbers behind her."}] if pic else []),
  "shot_timeline": [{"time": t, "action_and_physics": a, "background_motion": b, "camera": "Wide shot, full body, camera glides slowly backwards in front of her, the numbers stay fully in frame above her."} for t, a, b in [
    ("0.0-2.5", "She walks straight towards the camera with long, natural, confident steps, hips and shoulders moving, the satin swinging around her legs. Far behind her the numbers stand dark and unlit while a low flame runs along a thin line of petrol on the asphalt and reaches the foot of the numbers.", "The flame climbs quickly up all four concrete numbers from the ground."),
    ("2.5-4.5", "One huge blast of fire bursts from inside the numbers. All four concrete numbers crack and break into pieces at the same moment and collapse to the ground completely. She keeps walking, face and chest towards us, her hair and gown pushed forward by the pressure wave.", "Chunks of concrete fly outward and fall far behind her, a great fireball rises, black smoke rolls up."),
    ("4.5-7.5", f"The rising fireball slows, turns inward and gathers. The same flames draw themselves into four giant standing numbers: 2, 0, 2, 7. She keeps walking calmly, face and chest towards us.", "Fire streams flow together out of the fireball into the shapes of the numbers, smoke clears away around them."),
    ("7.5-10.0", f"The numbers {W4} stand complete, burning steadily and brightly behind her. She comes closer to the camera and smiles with closed lips.", "Glowing embers drift slowly upward, the wet asphalt reflects the golden numbers.")]],
  "audio_event_timeline": [], "visible_text": [N + " in concrete until the blast at 2.5 s", W4 + " in fire from 7.0 s to the end"],
  "generation_requirements": ["Fire, smoke and debris follow real physics.", "The new numbers grow out of the same fireball in the same place."]}, ensure_ascii=False)
def change(g):
    pic = os.path.exists(W + "/ComfyUI/input/nye.jpg"); g["2"]["inputs"]["text"] = text(pic)
    if not pic: del g["21"], g["2"]["inputs"]["image"], g["2"]["inputs"]["vae"]
    print("NYE from", "the picture" if pic else "text only", flush=True); return g
