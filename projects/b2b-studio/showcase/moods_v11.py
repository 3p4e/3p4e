# 21 v11 sector film moods — ACE-Step generation for the bigdogma.tech studio gallery.
# One mood per film: <sector>_a (brand story) and <sector>_b (product/craft).
# Schema matches moods_showcase.MOODS2: {caption, bpm, key}. All instrumental, broadcast mix.

MOODS_V11 = {
 # furniture — warm craft, wood, hands, atelier
 "furniture_a": {"caption": "warm acoustic folk, soft felt piano, brushed drums, gentle acoustic guitar arpeggio, craftsmanship and warmth, sunlit workshop, broadcast quality mix, instrumental", "bpm": 88, "key": "C major"},
 "furniture_b": {"caption": "minimalist ambient, soft mallet percussion, warm pads, slow evolving textures, quiet luxury and precision, gallery space, broadcast quality mix, instrumental", "bpm": 76, "key": "A major"},
 # autodealer — showroom shine, first drive
 "autodealer_a": {"caption": "modern pop electronic, punchy synth bass, bright plucked lead, confident groove, showroom lights and chrome, broadcast quality mix, instrumental", "bpm": 108, "key": "G major"},
 "autodealer_b": {"caption": "driving rock electronic, energetic drums, distorted guitar riffs, open road freedom, first drive exhilaration, broadcast quality mix, instrumental", "bpm": 124, "key": "E minor"},
 # hospital — care, trust, calm
 "hospital_a": {"caption": "gentle cinematic piano, soft strings swell, warm hopeful melody, care and reassurance, morning light in a calm ward, broadcast quality mix, instrumental", "bpm": 84, "key": "D major"},
 "hospital_b": {"caption": "clean ambient electronic, soft pulse, airy pads, precise and modern, advanced medical technology, broadcast quality mix, instrumental", "bpm": 96, "key": "F major"},
 # university — aspiration, knowledge, future
 "university_a": {"caption": "uplifting cinematic orchestral, rising strings, french horn, piano motif, aspiration and discovery, campus at golden hour, broadcast quality mix, instrumental", "bpm": 100, "key": "Bb major"},
 "university_b": {"caption": "indie pop electronic, bright synth plucks, claps, optimistic drive, students and ideas in motion, broadcast quality mix, instrumental", "bpm": 112, "key": "C major"},
 # pharma — science, precision, hope
 "pharma_a": {"caption": "ambient corporate electronic, clean piano motif, soft strings, precise and hopeful, laboratory to life, broadcast quality mix, instrumental", "bpm": 92, "key": "A major"},
 "pharma_b": {"caption": "modern minimal pulse, marimba pattern, warm bass, steady confidence, research and results, broadcast quality mix, instrumental", "bpm": 104, "key": "E minor"},
 # food — warmth, craft, appetite
 "food_a": {"caption": "warm acoustic, nylon guitar, light percussion, kitchen warmth and craft, fresh ingredients on a wooden table, broadcast quality mix, instrumental", "bpm": 92, "key": "G major"},
 "food_b": {"caption": "playful funk pop, groovy bass, crisp drums, bright brass stabs, flavor and energy, bustling restaurant, broadcast quality mix, instrumental", "bpm": 116, "key": "Bb major"},
 # industry — power, precision, scale
 "industry_a": {"caption": "epic industrial cinematic, heavy percussion, driving strings, metallic hits, power and scale, factory floor at full capacity, broadcast quality mix, instrumental", "bpm": 120, "key": "D minor"},
 "industry_b": {"caption": "precision electronic, pulsing synth, tight drums, modern manufacturing rhythm, engineered excellence, broadcast quality mix, instrumental", "bpm": 110, "key": "E minor"},
 # construction — building, progress, strength
 "construction_a": {"caption": "driving cinematic, pounding drums, rising strings, steel and concrete energy, skyline rising, broadcast quality mix, instrumental", "bpm": 118, "key": "C minor"},
 "construction_b": {"caption": "steady rhythmic electronic, deep kick, warm pads, methodical progress, blueprint to building, broadcast quality mix, instrumental", "bpm": 100, "key": "G minor"},
 # realestate — home, light, aspiration
 "realestate_a": {"caption": "warm cinematic pop, piano and strings, uplifting build, home and belonging, sunlight through large windows, broadcast quality mix, instrumental", "bpm": 98, "key": "D major"},
 "realestate_b": {"caption": "smooth modern electronic, soft four-on-the-floor, airy synth, premium and calm, architectural elegance, broadcast quality mix, instrumental", "bpm": 106, "key": "A major"},
 # alpine — mountain, freshness, purity
 "alpine_a": {"caption": "expansive cinematic orchestral, soaring strings, alpine horn, wide mountain vistas, crisp air and freedom, broadcast quality mix, instrumental", "bpm": 94, "key": "F major"},
 "alpine_b": {"caption": "fresh indie electronic, bright plucks, light percussion, crisp and clean, mountain spring water, broadcast quality mix, instrumental", "bpm": 108, "key": "C major"},
 # retail — energy, commerce, style
 "retail_b": {"caption": "upbeat fashion pop, catchy synth hook, tight drums, stylish and modern, shop window lights, broadcast quality mix, instrumental", "bpm": 118, "key": "G major"},
}

if __name__ == "__main__":
    print(len(MOODS_V11), "v11 sector film moods")
    for k in MOODS_V11: print(" ", k, MOODS_V11[k]["bpm"], MOODS_V11[k]["key"])
