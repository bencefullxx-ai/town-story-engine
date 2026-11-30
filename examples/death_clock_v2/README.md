# The Death Clock (complete story, ~87 s)

Everyone sees how long they have left; Jax's clock counts UP. His mother's clock is falling, his best friend loses
a day when she hugs him, the class calls him a thief. An old man explains: someone who loves you is feeding your
clock. The twist: his mother has been giving him her time since he was born with ten minutes. He gives it back,
they split it, his friend's day returns, and his clock finally counts down like everyone else's.

| file | what |
|---|---|
| `script.txt` | the dialogue script (`NAME [emotion]: words`), five voices |
| `voice.json` | each character's voice (free Microsoft voices) |
| `make_plan.py` | the staging, computed from the real dialogue timings -> `plan.json` |

Make it again (each line is one command):

```
python make_video.py new death_clock_v2 --script examples/death_clock_v2/script.txt
cp examples/death_clock_v2/voice.json bounce/clips/death_clock_v2/
python make_video.py voice death_clock_v2          # five voices + word timings (about 85 s)
python examples/death_clock_v2/make_plan.py        # staging from those timings
python make_video.py produce death_clock_v2        # checks, music, GPU render, QC, backup, pod stopped
```
