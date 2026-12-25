#!/usr/bin/env python3
"""Sound plan for the Vasilisa film: 8 music cues, 21 spoken lines, effects per shot. Writes plan.json and plan.html.   plan.py [film.mp4]   (film: for the small pictures)"""
import base64, json, os, subprocess, sys
R = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); J = json.load(open(f"{R}/render/jobs.json")); t = 0; SH = {}
for c in J["clips"]: d = round(c["cut"] * 24) / 24; SH[c["id"]] = [round(t, 2), d]; t += d
WHO = {"N": "Storyteller", "M": "Mother", "S": "Stepmother", "V": "Vasilisa", "B": "Baba Yaga", "T": "The tsar"}
# start, end of the room for it, who, Macedonian, English, how it sits on the picture
LINES = [
 (.9, 6.5, "N", "Си беше еднаш, во снежна Русија, девојче по име Василиса.", "Once, in snowy Russia, there was a girl named Vasilisa.", "Over the sledge; ends before the mother's face"),
 (7.0, 10.7, "N", "Мајка ѝ, на умирање, ѝ подари кукла.", "Her dying mother gave her a doll.", "As the doll changes hands"),
 (11.2, 16.4, "M", "Кога ќе ти биде тешко… зборувај со неа.", "When times are hard… talk to her.", "A whisper. Her eyes are closed and her lips still, so we hear it as a thought"),
 (20.6, 27.5, "N", "Татко ѝ се прежени. Новата жена донесе две ќерки и ниту еден топол збор.", "Her father remarried. The new wife brought two daughters and not one warm word.", "The three arrive"),
 (28.0, 31.0, "N", "Целата работа падна на Василиса.", "All the work fell on Vasilisa.", "Over the walk with the load"),
 (33.7, 39.9, "N", "А кога таткото замина на пат, се преселија крај темната шума.", "And when the father left on a journey, they moved beside the dark forest.", "Farewell, then the cottage"),
 (40.8, 44.2, "N", "Таму живееше Баба Јага.", "Baba Yaga lived there.", "Slowly, then a long pause"),
 (47.8, 53.0, "N", "Една ноќ, маќеата намерно го згасна огнот.", "One night the stepmother put out the fire on purpose.", "Ends just as the fire dies"),
 (54.6, 57.8, "S", "Оди во шумата. Донеси оган!", "Go into the forest. Bring fire!", "On the pointing arm; her face is small in the picture"),
 (61.6, 67.2, "N", "Василиса тргна сама… само со куклата.", "Vasilisa set out alone… with only the doll.", "First steps under the trees"),
 (70.6, 74.0, "N", "Куќа на кокошкини нозе.", "A house on chicken legs.", "After the hut has creaked, not before"),
 (91.4, 94.2, "V", "Бабо… дојдов за оган.", "Grandmother… I came for fire.", "Her hands cover her mouth: the lips do not matter"),
 (94.5, 96.9, "B", "Прво работи. Потоа оган.", "First work. Then fire.", "Starts as the finger rises"),
 (97.4, 103.4, "N", "Метеше, готвеше, требеше зрно. А ноќе куклата ѝ помагаше.", "She swept, cooked, sorted grain. And at night the doll helped her.", "Sweeping, then the glowing grain"),
 (107.6, 110.3, "N", "Сè беше сторено.", "Everything was done.", "On her tired smile"),
 (117.6, 120.4, "B", "Земи го твојот оган.", "Take your fire.", "Her back is to us"),
 (124.8, 127.4, "N", "Дома ја чекаа.", "They were waiting at home.", "Dry and short; the calm before the light"),
 (139.0, 146.0, "N", "Во големиот град ја прибра една стара шивачка.", "In the great city an old seamstress took her in.", "City, then the bow"),
 (146.9, 152.3, "N", "Со игла и злато, Василиса извезе птица.", "With needle and gold, Vasilisa embroidered a bird.", "Ends on the golden bird"),
 (158.5, 159.9, "T", "Кој го извезе ова?", "Who made this?", "His mouth opens in wonder just here"),
 (165.6, 171.6, "N", "Така Василиса стана царица. А куклата… секогаш беше со неа.", "So Vasilisa became tsaritsa. And the doll… was always with her.", "Couple, then the glowing doll")]
CUES = [
 ("S01", "S06", "Lullaby and loss", "Solo cello and gusli (the old Russian zither), with a tiny celesta: this is the doll's tune, five notes, heard here first. Slow, A minor.", "At 0:16 the melody stops halfway. The empty house has only wind and one held note.",
  "Harness bells and hooves in snow; wind behind glass; a slow bell far away; cloth and breath in the sickroom"),
 ("S07", "S14", "The cold house", "Plucked strings and a dry bassoon, polite and unfriendly. No warmth, no celesta.", "At 0:40 the plucking thins out to a low drone when the forest is named.",
  "Heavy door, three pairs of shoes on wood; yoke and buckets creak; fire crackles; sledge leaves; crows"),
 ("S15", "S21", "The fire goes out", "A low bowed drone and breathing woodwind, almost no melody. The celesta returns at 1:07 when the doll glows.", "At 0:51 all music stops as the fire dies: water on embers, hiss, dark.",
  "Hiss and smoke; door slams; footsteps on frozen leaves; branches crack left and right; an owl; a soft shimmer for the doll"),
 ("S22", "S28", "The hut on chicken legs", "Contrabassoon, wooden knocks, a badly tuned fiddle. Crooked and slow, closer to a grin than a scream.", "At 1:20 silence. Three knocks. The door creaks open and only then the music returns.",
  "Huge wood creaking as the legs shift; claws in soil; heartbeat; bones rattle in wind; three knocks; long door creak"),
 ("S29", "S36", "Work and the gift", "A sly little dance on domra and balalaika that gets quicker as the work gets done. Glass tones for the skull.", "At 1:53 the dance breaks off for the skull's eyes.",
  "Cauldron bubbling; broom strokes; grain pouring; chest lid and iron lock; a rising glass tone as the eyes light"),
 ("S37", "S41", "She brings the fire", "A slow pulse and low men's choir that climbs for ten seconds, then the full orchestra on the light. Running strings after.", "At 2:11 the hit lands on the flash. Then one second of nothing before she runs.",
  "Staff on frozen ground; fire hum in the skull; the burst of light; three gasps, no screams; running feet, breath, branches"),
 ("S42", "S45", "Gold thread", "The doll's tune again, now on a warm violin with strings, in a major key for the first time.", "It rises until the golden bird fills the picture.",
  "City bells and swallows; wooden shutters; needle through cloth, thread pulled; candle flame"),
 ("S46", "S50", "The tsar and the wedding", "Quiet hall, then the full theme with choir and bells. The last notes belong to the celesta alone.", "At 2:44 the choir opens as the camera comes down to the couple. The tune ends under our logo.",
  "Footsteps in a stone hall; cloth unfolds; soft applause and bells; petals; the doll's shimmer")]
ids = list(SH); lines = [dict(start=a, end=b, who=w, mk=m, en=e, place=p, rate=round(len(m) / 13, 1)) for a, b, w, m, e, p in LINES]
cues = [dict(name=n, first=a, last=z, start=SH[a][0], end=round(SH[z][0] + SH[z][1], 2), music=m, turn=q, effects=x, shots=ids[ids.index(a):ids.index(z) + 1]) for a, z, n, m, q, x in CUES]
json.dump(dict(shots=SH, cues=cues, lines=lines), open(f"{R}/sound/plan.json", "w"), ensure_ascii=False, indent=1)
for l in lines:
    if l["rate"] > l["end"] - l["start"]: print("TOO LONG", l["mk"])
for a, b in zip(lines, lines[1:]):
    if b["start"] < a["end"] - .01: print("OVERLAP", b["mk"])
talk = sum(l["rate"] for l in lines); print("lines", len(lines), "speech s", round(talk, 1), "share", round(talk / t * 100), "% characters", sum(len(l["mk"]) for l in lines), "film", round(t, 1))
if len(sys.argv) > 1:
    pic = {}
    for s, (a, d) in SH.items():
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a + d * .55), "-i", sys.argv[1], "-frames:v", "1", "-vf", "scale=256:-2", "-q:v", "6", "-f", "mjpeg", "-"], capture_output=True, check=True).stdout; pic[s] = "data:image/jpeg;base64," + base64.b64encode(b).decode()
    h = open(f"{R}/sound/page.html").read().replace("/*DATA*/", "const D=" + json.dumps(dict(shots=SH, cues=cues, lines=lines, who=WHO, len=round(t, 1)), ensure_ascii=False) + ",P=" + json.dumps(pic) + ";")
    open(f"{R}/sound/plan.html", "w").write(h); print("page KB", len(h) // 1024)
