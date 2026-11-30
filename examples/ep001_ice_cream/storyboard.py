"""DanBloxStory Episode 001 "Never Buy Ice Cream After Sunset": the storyboard, one entry per narration sentence.

    python examples/ep001_ice_cream/storyboard.py        -> bounce/clips/ep001_ice_cream/STORYBOARD.md (timecodes
                                                            from the real Fish narration in timings.json)

Each entry: section, place (set + light), who, what happens (the action that matches the sentence), camera, sound
effects (separate layers: melody / sfx / ambience; the narration and the signature soundtrack are always on).
Rules from the brief + REFERENCE_BENCHMARK.md: a cut every 1.5-2 s (no shot over 3 s), every sentence shown by an
action or a readable sign/prop, the past (20 years ago) in a warm faded "flashback" grade, the present in full
colour, the monster only in pieces until the transformation (driver's hands, hat brim, a drawing, a silhouette),
the changing melody kept as the mystery until "every missing child became another part of its melody".
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

S = "street"          # Maple street: two rows of houses, lawns, fences, streetlights, parked cars
B = []


def add(section, place, who, action, camera, sfx=""):
    B.append(dict(section=section, place=place, who=who, action=action, camera=camera, sfx=sfx))


# --- A. the rule (present day, sunset) ---------------------------------------------------------------- hook
add("A. The rule", "street, sunset (present)", "kids, a mom, the truck (far)",
    "HOOK: a kid sprints toward a distant ice cream truck at sunset; his mom grabs him and pulls him back",
    "low tracking run behind the kid, whip to the mom", "melody far away, running steps, mom gasp, ambience suburb")
add("A. The rule", "street, sun touching the roofs", "kids with cones",
    "a rusty sign NO ICE CREAM AFTER SUNSET; kids drop their cones in the trash and hurry inside as the sun sets",
    "push in on the sign, cut to kids", "sign creak, door slam")
add("A. The rule", "street -> 20 YEARS AGO", "-",
    "an old newspaper blows across the empty street and lands face up: dated twenty years ago; the picture warms "
    "into the faded flashback look", "follow the paper, land on it", "wind, newspaper rustle, clock ticking starts")
# --- B. the truck (20 years ago, flashback grade) -----------------------------------------------------------
add("B. The truck", "street, day (past)", "kids on bikes, the truck",
    "the ice cream truck rolls slowly into the neighborhood; kids on bikes stop and stare",
    "wide, the truck enters from far down the street", "truck engine, melody (version 1), bikes")
add("B. The truck", "street, day (past)", "neighbours",
    "neighbours whisper across fences and shrug; the truck has no company name, just ICE CREAM",
    "two-shot of gossiping neighbours, insert on the blank truck side", "murmurs")
add("B. The truck", "street, night (past)", "the truck",
    "a clock strikes 11:00 PM; the truck glides down the dark street, headlights on, speaker playing",
    "insert clock, then tracking beside the truck", "clock chime, melody, engine")
add("B. The truck", "street, evening (past)", "kids queue, the driver's hands",
    "a hand-painted sign FREE ICE CREAM; kids line up; gloved hands pass cones out of the window",
    "insert sign, over-the-shoulder from the queue (the driver's face stays in shadow)", "kids laughing")
add("B. The truck", "street, evening (past)", "parents",
    "parents smile and wave thank you at the truck", "medium on the parents", "")
# --- C. Oliver --------------------------------------------------------------------------------------------
add("C. Oliver", "Oliver's room, night (past)", "Oliver",
    "Oliver at his window, lit by the truck's glow outside; cut: his bed is empty, the curtain blowing",
    "behind Oliver at the window, then the empty bed", "melody muffled, wind")
add("C. Oliver", "outside Oliver's window, morning (past)", "Oliver's mom and dad",
    "his parents find an unfinished cone melting on the grass under the open window", "insert on the cone, mom's shock",
    "mom gasp")
add("C. Oliver", "town, day (past)", "police, search party, a dog",
    "police cars with lights on, officers with flashlights searching yards and the park; MISSING: OLIVER posters",
    "aerial of the search, then poster on a lamp post", "sirens, police radio, dog bark")
add("C. Oliver", "town, day (past)", "-",
    "three days pass (day-night flicker); a second MISSING poster is stapled next to Oliver's",
    "the poster wall, staple", "staple, clock ticking")
add("C. Oliver", "town, day (past)", "-", "a third poster slaps onto the wall", "snap zoom", "impact")
add("C. Oliver", "police station, night (past)", "Officer (the investigator)",
    "an officer at a desk full of files and a cassette recorder looks up at a corkboard of posters and red string",
    "slow push in on the officer", "radio, clock ticking")
add("C. Oliver", "police station, night (past)", "Officer",
    "he plays the recordings: three versions of the melody, each one different; he matches each to a poster",
    "insert recorder, insert posters, his worried face", "melody versions 1, 2, 3 from the recorder")
# --- D. the raid ------------------------------------------------------------------------------------------
add("D. The raid", "street, night (past)", "police officers, the truck",
    "police cars screech in and surround the parked truck, lights flashing", "aerial circling, then low wide",
    "sirens, tyres, car doors")
add("D. The raid", "the truck's cab, night", "an officer",
    "an officer yanks the driver's door open: the seat is empty", "over the officer's shoulder into the empty cab",
    "door open")
add("D. The raid", "the truck, night", "-",
    "the engine still idles: exhaust puffs, dashboard lights, keys swinging", "inserts", "engine idle")
add("D. The raid", "the truck's freezer, night", "officers",
    "the freezer in the back starts shaking; frost spreads; officers step back", "close on the freezer lid rattling",
    "freezer rattle, heartbeat")
add("D. The raid", "the truck's freezer, night", "officers",
    "an officer leans his ear to the freezer and recoils", "close-up of his face", "children crying (muffled)")
add("D. The raid", "street, night", "officers",
    "the streetlights go out one by one down the street, toward the camera; only flashlight beams remain",
    "wide down the street", "electrical buzz, clunk clunk clunk, silence")
add("D. The raid", "street, night", "officers",
    "the lights flicker back on: the truck is gone; frost marks and tyre tracks on the road", "reveal wide",
    "lights buzz on, wind")
# --- E. Emma ----------------------------------------------------------------------------------------------
add("E. Emma", "road into town, foggy dawn (past)", "Emma",
    "a little girl walks alone out of the fog along the empty road", "long lens, she walks toward camera",
    "footsteps, wind")
add("E. Emma", "road, dawn", "Emma", "close-up of Emma: blank stare, frost in her hair", "close-up", "")
add("E. Emma", "police station, day (past)", "Emma, her parents, an officer",
    "Emma sits silent; adults try to talk to her; the window light moves through several days", "static wide, time lapse",
    "clock ticking")
add("E. Emma", "police station, day", "Emma, officer", "the officer kneels beside her; Emma slowly turns her head",
    "over-the-shoulder on Emma", "heartbeat")
add("E. Emma", "police station, day", "Emma",
    "Emma slides her crayon drawing across the table: a tall figure with long arms and a huge smile",
    "insert on the drawing (first hint of the monster)", "paper slide, low drone")
# --- F. the rule --------------------------------------------------------------------------------------------
add("F. The rule", "town hall steps, morning (past)", "the mayor, residents, a news camera",
    "the mayor at a podium speaks into microphones to a crowd", "low angle on the mayor, then the crowd",
    "crowd murmur, microphone feedback")
add("F. The rule", "town hall", "the mayor",
    "a banner unrolls behind him: NO ICE CREAM AFTER SUNSET", "insert banner", "banner unroll")
add("F. The rule", "around town, day (past)", "workers",
    "warning signs hammered into lawns, on lamp posts, at the park gate", "quick montage", "hammering")
add("F. The rule", "houses, night (past)", "parents",
    "parents lock doors and pull curtains; house lights go out one by one", "inserts on locks, wide street",
    "locks clicking, door slams")
add("F. The rule", "street, sunset -> 20 years pass", "-",
    "time-lapse of the same street; the warning sign rusts; the faded flashback colour returns to full colour",
    "locked-off time-lapse", "clock ticking fast, whoosh")
add("F. The rule", "street, sunset (present)", "Jake",
    "Jake rides his bike past the rusty sign and smirks at it", "tracking beside Jake", "bike, melody stops")
# --- G. Jake ------------------------------------------------------------------------------------------------
add("G. Jake", "Jake's bedroom, night (present)", "Jake",
    "Jake in bed, eyes open; the bedside clock flips to 11:00 PM; a faint melody", "close on Jake, insert clock",
    "melody far away, clock flip")
add("G. Jake", "Jake's bedroom, night", "Jake",
    "Jake at the window: the ice cream truck under a streetlight, waiting", "over Jake's shoulder through the window",
    "melody")
add("G. Jake", "Jake's bedroom, night", "Jake",
    "Jake looks at an old newspaper clipping pinned on his wall, then rolls his eyes", "insert clipping, Jake's face",
    "newspaper rustle")
add("G. Jake", "Jake's bedroom -> front door", "Jake",
    "Jake grabs a five-dollar bill from his piggy bank and sneaks out the front door", "inserts: bill, door, sneaking feet",
    "coin rattle, stairs creak, door")
add("G. Jake", "street, night (present)", "Jake, the truck",
    "Jake walks across the dark street toward the glowing truck; fog", "tracking behind Jake",
    "footsteps, melody louder, engine idle")
add("G. Jake", "the truck, night", "the driver, Jake",
    "the driver in the window; flash insert of the old newspaper photo: the same face", "match cut driver <-> newspaper",
    "newspaper rustle, stinger")
add("G. Jake", "the truck, night", "the driver",
    "close on the driver: not a day older", "close-up", "")
add("G. Jake", "the truck, night", "the driver, Jake", "the driver smiles down at Jake", "low angle from Jake",
    "melody stops")
add("G. Jake", "the truck, night", "the driver",
    "the driver leans out of the window: Hello, Jake (the line under the narrator)", "close-up, slow push",
    "heartbeat starts")
add("G. Jake", "the truck, night", "Jake", "Jake frozen, sweat drop, pupils shrink", "extreme close-up",
    "heartbeat")
add("G. Jake", "the truck, night", "Jake", "Jake thinks back: he never said his name", "close-up", "heavy breathing")
add("G. Jake", "the truck, night", "Jake", "Jake's eyes move to the menu board", "Jake's face, then tilt to the menu",
    "")
add("G. Jake", "the menu, night", "-",
    "the menu board: not flavours but children's names", "insert, slow push", "low drone")
add("G. Jake", "the menu", "-", "OLIVER at the very top", "extreme close-up", "")
add("G. Jake", "the menu", "-", "JAKE fading in, letter by letter, at the bottom", "extreme close-up",
    "scratching sound per letter")
add("G. Jake", "the truck's freezer", "Jake", "KNOCK: the freezer lid jumps", "close on the freezer",
    "three knocks")
add("G. Jake", "the truck's freezer", "Jake", "Jake leans closer to the frosted freezer", "close-up", "")
add("G. Jake", "the truck's freezer", "-",
    "a small handprint presses into the frost from inside", "insert", "child's whisper")
# monster: gradual, one change per sentence; full body only on the last one
add("G. Transformation", "the truck, night", "the driver",
    "the driver's smile stretches wider and wider across his face", "close-up, slow push",
    "stretching creak, low growl")
add("G. Transformation", "the truck, night", "the driver",
    "his arms slide out of the window, longer and longer, toward Jake", "low angle past Jake",
    "bone cracks, growl")
add("G. Transformation", "the truck, night", "the driver", "his eyes turn glowing white", "extreme close-up on the eyes",
    "electric hum, growl")
add("G. Transformation", "street, night", "the monster",
    "the full monster rises out of the truck under a flickering streetlight: tall, long arms, glowing eyes, the smile",
    "very low angle, then wide", "roar, transformation whoosh, impact")
# --- H. escape -------------------------------------------------------------------------------------------
add("H. Escape", "street, night", "Jake, the monster (shadow)",
    "the five-dollar bill flutters to the ground; Jake sprints home", "insert bill, tracking run",
    "money flutter, running steps, breathing")
add("H. Escape", "Jake's house, night", "Jake",
    "door slammed and locked, windows shut, Jake dives under his bed", "fast inserts, camera under the bed",
    "door slam, locks, window, breathing")
add("H. Escape", "under Jake's bed", "Jake", "silence: the melody outside stops", "close on Jake under the bed",
    "melody cuts out, silence")
add("H. Escape", "under Jake's bed", "Jake", "Jake breathes out, relieved", "close-up", "exhale")
add("H. Escape", "Jake's bedroom", "Jake",
    "from under the bed: a faint sound above, from the pillow", "camera rises from Jake to the pillow", "")
add("H. Escape", "Jake's bedroom", "-", "close on the pillow: the melody plays underneath it", "slow push to the pillow",
    "muffled melody")
# --- I. morning --------------------------------------------------------------------------------------------
add("I. Morning", "Jake's bedroom, morning", "Jake's mom",
    "his mom opens the door: the room is empty, the window open, the curtain blowing", "from the doorway",
    "door, wind, birds")
add("I. Morning", "Jake's bedroom, morning", "Jake's mom",
    "an unfinished ice cream cone melting on the pillow; mom's hands over her mouth", "insert cone, mom's face",
    "mom gasp")
# --- J. revelation ------------------------------------------------------------------------------------------
add("J. Revelation", "street, night (present)", "the truck",
    "the truck rolls back down the street under the streetlights", "wide", "engine, melody")
add("J. Revelation", "street, night", "neighbours at windows",
    "neighbours peek through their blinds as the melody passes", "inserts of windows", "melody with a new voice")
add("J. Revelation", "Jake's house, night", "Jake's mom",
    "Jake's mom at the window, a MISSING: JAKE poster on the lamp post", "close-up, insert poster",
    "Jake's voice in the melody")
add("J. Revelation", "street, night", "townspeople, the old officer",
    "residents gather with flashlights; the officer, now grey-haired, looks at the posters", "wide, then close-up",
    "murmurs")
add("J. Revelation", "the truck", "-", "the FREE ICE CREAM sign flickers and goes dark", "insert", "buzz, click")
add("J. Revelation", "the menu", "-", "the menu board, now with JAKE at the bottom", "insert", "low drone")
add("J. Revelation", "the truck's speaker", "-",
    "glowing music notes drift out of the speaker; each one holds a faint face of a missing child (no gore)",
    "slow push on the speaker", "melody with all the voices")
add("J. Revelation", "edge of town, night", "police, the mayor (old)",
    "police roadblocks with barriers and flashing lights at the town sign", "aerial", "sirens far, radio")
add("J. Revelation", "edge of town, night", "-", "an empty road beyond the barriers; frost tyre tracks lead away",
    "low wide", "wind")
# --- K. ending ----------------------------------------------------------------------------------------------
add("K. Ending", "a different neighborhood, night", "the truck",
    "aerial over a different neighborhood (other colours, other houses): the truck's lights crawl along a street",
    "aerial", "melody far away")
add("K. Ending", "a house window, night", "a kid (silhouette)", "push in on one lit window", "slow push",
    "melody nearer")
add("K. Ending", "the street, night", "the truck",
    "the truck stops right outside, its speaker facing the window", "from inside the room, past the curtain",
    "melody stops, engine idle")
add("K. Ending", "the window", "the monster",
    "the monster's glowing eyes and smile appear at the window -> hard cut to black", "close-up, then black",
    "final horror impact")


def main():
    clip = os.path.join(ROOT, "bounce", "clips", "ep001_ice_cream")
    tm = json.load(open(os.path.join(clip, "timings.json")))
    lines = tm["lines"]
    if len(lines) != len(B):
        sys.exit("the storyboard has %d entries, the narration %d lines" % (len(B), len(lines)))
    out = ["# Episode 001: Never Buy Ice Cream After Sunset: storyboard",
           "",
           "Timecodes from the real Fish narration (%.1f s of voice, %d sentences). Narration and the signature soundtrack "
           "run the whole time; the effects column is the extra sound layers." % (tm["duration"], len(lines)), ""]
    sec = None
    for i, (ln, b) in enumerate(zip(lines, B)):
        if b["section"] != sec:
            sec = b["section"]
            out += ["", "## " + sec, "", "| # | time | narration | place | on screen | camera | sound effects |",
                    "|---|---|---|---|---|---|---|"]
        out.append("| %d | %.1f-%.1f | %s | %s | %s | %s | %s |" % (i + 1, ln["t0"], ln["t1"], ln["text"], b["place"],
                                                               b["action"], b["camera"], b["sfx"] or "-"))
    path = os.path.join(clip, "STORYBOARD.md")
    open(path, "w", encoding="utf8").write("\n".join(out) + "\n")
    print("storyboard ->", path)


if __name__ == "__main__":
    main()
