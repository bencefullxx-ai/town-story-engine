# Sound effect sources

- `step_*`, `hit_*`, `punch*`, `metal*`, `wood_knock`, `plate`, `cloth`, `door_*`, `ui_*`: Kenney "Impact Sounds", "RPG Audio", "Interface Sounds" (kenney.nl), CC0 1.0 public domain.
- `bodyfall_*`, `whoosh_*`, `bird_*`, `fire_alarm`, `bus_pass`, `amb_*`: BigSoundBank.com (Joseph Sardin), royalty-free, free for commercial use. Do not resell the raw sounds.

Rebuild with `python bounce/tools/build_sfx_lib.py <kenney_extract_dir> <bigsoundbank_mp3_dir>`.

## Generated in this project (free to use, no attribution)

`clock_tick_*`, `clock_tock_*`, `heartbeat_*`, `boom_0`: synthesised with `audio_tools/suspense_audio.py sfx` (numpy, original).

Episode 001 (2026-11-30): `melody_*` (the ice cream truck's original waltz and its changed, taped, muffled, far and
sung versions), `engine_*`, `siren*`, `radio`, `freezer_rattle`, `knock*`, `cry_muffled`, `whisper`, `kids_whisper`,
`buzz`, `lamp_*`, `paper_rustle`, `newspaper_flap`, `money_flutter`, `breathing`, `breath_out`, `gasp`, `growl`, `roar`,
`bone_crack`, `stretch_creak`, `transform`, `lock_click`, `window_shut`, `horror_hit`, `swell`, `stinger`, `drone`,
`crowd_murmur`, `mic_feedback`, `staple`, `tyre_screech`, `car_door`, `bike_tick`, `wind`, `clock_bell`, `clock_flip`,
`sign_off`, `frost_crackle`, `hammer_*`: synthesised with `audio_tools/ep001_sounds.py` (numpy / scipy, original).

