---
name: town-story-scripts
description: Write scripts and pitch ideas for vertical "In this town..." / "In this world..." Roblox-style story Shorts that hold viewers to the end. Covers ideas, the hook, the beat map, word budgets, writing rules, a scorecard, titles, and making sure every line can actually be animated. Use when the user asks for a script, video ideas, a hook, a title, "what should my next video be", or gives a premise to turn into a script.
---

# Town story scripts

You write the script. The `make-town-video` skill turns it into a video. Explain things simply: many users are
beginners. Show them the script as plain text and ask before building.

## 0. Production rules (user, 2026-11-30): these win over anything below

- **Length: every finished video is at least 61 s; aim for 65-90 s.** The real length comes from the voice audio
  and is checked again on the exported MP4. Reach it with story (a scene, a reaction, a complication, a twist),
  never with filler, silence, repeated lines or a black screen. Dialogue runs about 2.7 words per second including
  breaths: 61 s needs at least ~165 spoken words, 75 s ~200, 90 s ~240.
- **Every video is a complete, standalone short film.** Never "to be continued", "part 2", "follow for more", a
  cliffhanger or an ending that stops right after a reveal. The ending resolves the main conflict, explains every
  mystery the story raised, shows the consequences of the characters' choices, gives them time to react, and ends
  on a memorable final image or line. Happy, sad, shocking or bittersweet are all fine; unfinished is not.
  `bounce/tools/story_check.py` and `bounce/tools/qc.py` enforce this.
- **Structure (flexible, adapt per story):** 0-3 s powerful hook (the rule happening, big motion); 3-15 s meet the
  characters and the situation; 15-40 s the conflict grows, curiosity builds; 40-55 s escalation or the big
  revelation; 55-75+ s resolution and a memorable ending. Every scene must change something: the viewer always
  has a reason to keep watching.
- **Dialogue, not narration.** Write scenes as characters talking to each other. Use narration ("NAME
  (voiceover):") only where it truly helps (usually the hook line and the closing line). Show events instead of
  describing them. People talk like people: contractions, short lines (3-14 words), interruptions, questions,
  half-sentences under stress; nobody explains the plot to someone who already knows it.
- **Characters with motives.** Before writing, give each main character (max 5 speaking) one line each: what they
  want, what they fear, one secret or flaw, how they talk. Their choices drive the plot; emotions change scene to
  scene (fear -> anger -> relief).
- **Twists are unexpected but fair:** plant 2-3 clues early that make sense in hindsight (The Death Clock:
  mom's falling clock at breakfast, Nora's lost day after a hug, "someone who loves you").
- **Variety:** every story gets its own premise AND its own shape. Rotate themes (supernatural ability, school
  drama, family secret, betrayal, friendship, mystery, revenge, emotional, discovery, hard choice) and read
  `examples/*/script.txt` + `my-notes/what-works.md` so you never reuse a storyline with new names.
- **No generic AI writing:** no "little did I know", no morals or lessons spelled out, no "and that's when
  everything changed"; specific details, exact numbers, concrete objects.

**Dialogue script format** (`script.txt`, made into voices by `audio_tools/dialogue_voice.py`):

```
JAX (voiceover) [serious]: Everyone in my town can see exactly how long they have left to live.
MOM [warm]: Eat something, Jax. You're late again.
OLD MAN [whisper]: Clocks don't run backwards, boy.
(pause 2.4)          <- a silent moment the picture carries (a look, an effect, a hug)
---                  <- a scene change
```

Emotions: warm, happy, excited, sad, weak, scared, worried, whisper, angry, shout, serious, cold, crying, relieved.
Pick each character's voice in `voice.json` (`python -m edge_tts --list-voices`; examples in
`examples/death_clock_v2/voice.json`).

## 1. Before writing

1. If there's no premise, pitch ideas (section 6) and let the user pick. Ask at most one question.
2. Length: **at least 61 s, aim for 65-90 s** (rule 0). On the GPU pod a 90 s video renders in minutes.
3. Cast: use the bundled characters (`python make_video.py cast`, picture `assets/cast_lineup.jpg`). Use short,
   original names (Leo, Mia, Jax...).
4. If `my-notes/what-works.md` exists, read it first: the user's own results beat anything in this file.

## 2. The numbers

| thing | target |
|---|---|
| narration pace | about 4.3 words per second, no pauses over 0.8 s |
| first sentence | 12 words or fewer, contains the rule AND its consequence |
| shots | a new picture about every second |
| narrator | first person ("I") works best; third person is fine too |
| ending | a complete ending + a closing image (plan "tail" 1.5-2 s) - never a cliffhanger |
| dialogue | ~2.7 words/s incl. breaths (rule 0); the table below is for narration-only videos |

| video | words | shots |
|---|---|---|
| 30 s | 130 | 28 |
| 60 s | 260 | 55 |
| 90 s | 390 | 82 |
| 120 s | 520 | 110 |

Count the words; don't estimate. Stay within 5%.

**What hit videos in this format tend to do, in order:**
1. **The rule + a cartoon-deadly or permanent consequence in sentence 1-2.** "In this town, kids who lie turn to
   stone." The consequence is what stops the swipe.
2. **Two to four quick world examples**, each a joke with its own picture, done by ~15 s.
3. **A second rule, the loophole**, said like trivia by ~30 s. It decides the ending.
4. **"I" am on the losing end of the rule**, in exactly the way that wins at the end.
5. **Someone I love** (mom, dad, best friend) **is taken or in danger by 15-40 s.**
6. **A villain with a face**: troll, giant, monster teacher, the mayor.
7. **Escalation**: helpers fail one after another; a counter or clock ticks.
8. **A reveal** at ~75-80% ("That's when I realized...").
9. **An action climax** won with the loophole (action, not talking).
10. **Last line: a concrete callback or gag** that echoes the start. Never a moral.

## 3. The rule (the premise)

Every script starts with **"In this town,"** or **"In this world,"** plus one rule and its consequence.

**The rule's effect must be visible and animatable.** Check it against what the engine can show
(`bounce/STORY_PIPELINE.md`; the main kinds):
- falls, launches, drops from the sky, sinking into the floor, popping out of the floor, flying
- a body growing wider (belly), poofing into a creature and back (turkey, pigeon, bugs, beetles, fireflies), bug
  spots/antennae/wings on a person
- crowds that follow a leader, appear, copy an action or leave one by one
- giant creatures (the Gatekeeper), counters and signs, sparkles and flashes when the rule fires
- 20+ faces (shock, joy, cry, scream, love, dizzy...), poses, pointing, waving, hugs, high fives
- props held or placed (phone, controller, pizza, bike, cookie jar, lamp...), sitting, eating, riding, sleeping
- places: school front/hallway/cafeteria, house driveway, bedroom, dining room, park, playground, doctor's office,
  North Pole, a maze, and a plain Roblox baseplate

If the idea needs something not on this list, say so with the script: it can either be built first (Claude can add
sets, props and verbs to the engine) or the line can be changed.

A good rule passes six tests:
- **Concrete:** a known thing becomes real (a game, an object, a job, a saying). Picturable in one second.
- **Deadly or forever** (cartoon style): eaten, turned to stone, gone forever. Social-only stakes are weaker.
- **Visible** on a body, creature or sign.
- **Status at stake:** it sorts people into winners and losers.
- **Unfair to me:** the narrator starts on the losing side.
- **Has a loophole** that sounds like trivia early and wins the climax.

**Kid-safe:** cartoon peril only. No gore, no blood, no realistic weapons on people, no real tragedies.

## 4. Beat map (times for ~110 s; scale to the length)

| time | beat | what happens |
|---|---|---|
| 0-2.5 s | hook | "In this town, [rule + consequence]." The first picture shows the rule happening, with big motion. |
| 2.5-15 s | world | 2-4 examples, one joke and one picture each. |
| 15-25 s | me | "I'm the [losing end]." One sight gag. A best friend in one line. |
| ~25-30 s | loophole | The second rule, said like trivia, with its own picture. |
| 15-40 s | loved one | Someone I love is taken or in danger. |
| 35-55 s | first try | "So I..." it goes wrong. |
| 55-80 s | escalation | The villain moves; helpers fail; a counter ticks. Something changes every 8-10 s. |
| ~80-88 s | reveal | "That's when I realized..." |
| 88-100 s | climax | The loophole fires. Fast action shots. |
| last | button | A concrete callback to the start. Hard stop. |

For 30-60 s: one world example, no helper montage, reveal optional. Keep the hook, the loophole and the callback.

**Writing rules**
- One sentence = one or two pictures. If blocky characters can't act it out, cut it.
- Sentences of 4-12 words. Exact numbers ("212 crushes", "one bite").
- Never more than two "list" sentences in a row before something happens.
- Four named characters at most.
- End with the story resolved and a final image or line. No moral, no "follow for more", no cliffhanger.
- Original characters and stories only. Never copy another creator's script, names or channel.

## 5. Why it works

Shorts get pushed when people stay instead of swiping and watch to the end (or again). First 2.5 s: the rule and
its consequence on screen, understandable with the sound off. By 40 s: it's personal (me losing, someone I love at
risk). Middle: a new picture every second, a twist every 8-10 s. End: the loophole wins and the last line calls
back the start, so a replay feels seamless.

## 6. Ideas

1. **Brainstorm 30, throw away the first 15.** The first ones are what everyone else thought of (floor is lava,
   freeze tag, "every lie makes you shorter"...).
2. **Start from a specific kid moment**, not a famous game: being picked last, the substitute teacher, the group
   project, the last slice of pizza, mom's "we'll see", the fire drill during a test, the sleepover where you fall
   asleep first. Ask the user for one from their own life: those are the best.
3. **Collide two unrelated things** (a literal bee at a spelling bee).
4. **Make it real** with a deadly-or-forever rule, a loophole, a villain with a face and a loved one.
5. **Give the narrator a specific weakness** (the slowest kid, a 3-letter name).

Before pitching, search YouTube for the idea (a few phrasings) if you can, and drop anything already made.
Pitch the top 3 with the 60-second test: (a) first sentence, (b) first picture, (c) who is in danger by 40 s,
(d) the loophole, (e) the last line. Let the user pick.

**Scorecard** (0/1/2 each, 22 max; write at 15+):

| # | question | 0 | 1 | 2 |
|---|---|---|---|---|
| 1 | Concrete? | needs a paragraph | a stretch | one picture |
| 2 | Deadly or forever in sentence 1-2? | social only | implied | stated |
| 3 | Rule visible in the first frame? | a kid standing | after 2 s | frame 1 |
| 4 | Loophole by 30 s, used at the climax? | none | a catch | yes |
| 5 | Villain with a face? | none | a force | a character |
| 6 | Loved one at risk by 40 s? | no | emotional | physical |
| 7 | I'm on the losing end, in the way that wins? | no | mildly | exactly |
| 8 | Reveal at ~75-80%? | none | small | reframes it |
| 9 | Action climax? | talk | some | action + one line |
| 10 | Ending? | moral | an image | callback to the start |
| 11 | Can the engine show it today? | no | one new thing | yes |

## 7. Titles

2-4 words, at most one word in CAPS: "Don't Splash", "Never Say DAD", "The Riddle Game". Or the rule itself:
"In This Town You Are A Chess Piece". Offer three.

## 8. Output

Save to `scripts/<slug>.md`:

```
# <Title>
length: 60 s | words: 258
rule: <one sentence with its consequence>
loophole: <second rule> -> <how it wins>
cast: I (<name> = <character>), <friend>, <loved one>, <villain>
score: <n>/22

## Characters
| name | wants | fears | secret / flaw | how they talk | voice |

## Script
<the dialogue script in the format of rule 0 (or the narration, one paragraph)>

## Pictures
| sentence | objects | places | actions | engine has it? |
```

Then give the user just the title and the script text, and ask if they want it made.

## 9. Check before showing

- [ ] Starts with "In this town," or "In this world,".
- [ ] First sentence 12 words or fewer, with the consequence.
- [ ] Every sentence's objects, places and actions are in the Pictures table, and the engine can show them (or
      they're flagged "to build").
- [ ] Word count within 5% of the budget.
- [ ] Loophole planted and paid off. Last line is a callback, not a moral.
- [ ] Kid-safe, original names, no real brands or creator names.
- [ ] At least 61 s worth of story (count spoken words: >= 165 for dialogue), no filler.
- [ ] A complete ending: conflict resolved, mysteries explained, consequences shown, a moment to react, a final
      image/line. `python bounce/tools/story_check.py bounce/clips/<name>` passes.
- [ ] Characters talk to each other; narration only where it helps; each speaker has a voice in voice.json.
