# Episode 002 reference (comedy) — measurements

Measured 2026-11-30 from the user's Episode 002 reference video (Google Drive, a Roblox "likes = money" comedy
story Short, 576x1024, 30 fps, 90.4 s incl. a 4 s TikTok end screen) with FFmpeg / numpy: scene-cut detection, one
frame from the middle of every shot, caption crops, caption-change counting, loudness, pitch. A production
benchmark only: its story, frames and audio are not used or stored in the project (someone else's work).

## Numbers

| what | reference | Episode 002 |
|---|---|---|
| story length | 86.4 s (+ 4 s TikTok end card) | 86.0 s, no end card / watermark |
| shots | 51, average 1.77 s, median 1.60 s, longest 4.1 s, shortest 0.73 s | a cut every ~1.5-2.5 s, nothing over 3 s |
| narration | ~250 caption words in 86 s = **2.9-3.0 words/s**, median word 0.20 s; 45 pauses > 0.45 s | 248 words, 3.0 w/s, comedic pauses |
| narrator pitch | median F0 ~250 Hz (young, energetic male) | Fish "roblox rant" ~229 Hz (-1.6 semitones) |
| loudness | -19.6 LUFS integrated, LRA 3.9 LU | -14 LUFS (platform level), TP < -1 dB |

## Look

- **World:** bright saturated daytime (sky-blue gradient, green hills, palm trees, glossy pastel buildings: a
  mall, a bank, a gym), warm sunset, and night scenes in deep purple with string lights and a party; detailed
  streets with crossings, fences, cars and lots of extras.
- **Money graphics (the key look):** gold coins with an embossed "$", "+$1" texts popping up beside the character,
  big yellow money totals ("$3", "$9", "$38,000", "$0") with a dark outline floating over heads, a bank board
  "$1,000,000".
- **Captions:** ONE big word at a time in its own case ("Someone", "golden", "Zero"), rounded heavy font, golden
  yellow (~#FEEC43) with a very thick black outline and a soft shadow, centred at ~61 % of the height, word box up to
  the full width, a bouncy pop-in (0.86 -> 1.09 -> 1.0 over ~3 frames).
- **Camera:** close-ups from slightly below, medium shots, over-the-shoulder, aerial establishing shots of the
  town, push-ins; a cut on almost every new idea.
- **Characters / acting:** classic blocky Roblox avatars with big expressive cartoon faces (huge eyes, open
  smiles, frowns), one hero in the same orange hoodie in every shot, reaction close-ups after every punchline.
- **Comedy timing:** short punch sentences after a pause ("Zero.", "Plan two."), visual payoff on the punch word,
  numbers on screen for every money fact.

## Voice identification

No public Fish Audio model is marked `licensed` (the commercially licensed voice flag) among the "roblox" narrator
voices (searched: roblox, roblox story, story narrator; compared sample pitch and long-term spectrum). The closest
by pitch were "Roblox" d11d4c36 (-0.8 st) and our "roblox rant" (-1.6 st); none is a confirmed match and none is
licensed, so Episode 002 keeps the approved narrator "roblox rant" (5355e61fa47849b4bac5a3417837eb58).
