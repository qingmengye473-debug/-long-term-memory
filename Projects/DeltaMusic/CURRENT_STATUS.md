# DeltaMusic Current Status

## Goal
Generate a Minecraft Bedrock 26.51 world/map that plays MIDI music through a pure-redstone construction workflow.

## Environment
- **VERIFIED** — Target game version: Minecraft Bedrock 26.51.
- **VERIFIED** — Development/testing is performed on Android using Termux.
- **VERIFIED** — The user is investigating Bedrock world database/palette data, block states, redstone circuits, note-block pitches, and instrument timbres.

## Confirmed redstone baseline
- **VERIFIED IN GAME BY USER** — `output/DeltaMusic_Redstone_Repeater_Test.mcworld` imports and works.
- Lever (13,0,10) → redstone wire (12,0,10)/(12,0,11) → repeaters (11,0,10)/(11,0,11) → note blocks (10,0,10)/(10,0,11).
- Repeater state `minecraft:cardinal_direction=east` outputs west in the user's Bedrock 26.51 test.
- The two note blocks at note values 4 and 16 both sound correctly when powered.
- **LIMITATION** — This proves sustained-power triggering only; short pulse, timing chain, chord scheduling, and complete MIDI playback remain unverified.

## Uploaded redstone sample audit
- **CORRECTED / VERIFIED** — The same `红石方块示范` world does contain the note-block arrays. Root cause of earlier miss: `db/000006.log` (1,074,920 bytes) was not merged with `000005.ldb`. After replaying 98 logical WAL batches (840 operations, seq 3642–4481) over the SST (seq 1–3641), the latest view reveals 6 note-block subchunks and 43 Music BlockEntities: 26 pitch-row blocks and 17 instrument samples. Full extracted catalog: [`uploads/note_block_reference_world/NOTE_BLOCK_CATALOG.md`](uploads/note_block_reference_world/NOTE_BLOCK_CATALOG.md).
- Pitch row is at z=-13, y=0, supports are dirt; instrument row at y=1 uses 17 different support samples. Pitch calibration anomaly: note values 17 and 22 missing; 10 and 21 duplicated.
- **VERIFIED** — `红石样板.zip` / world `红石方块示范` was parsed; latest visible DB has 1,555 subchunk keys and 43 Music BlockEntities.
- **VERIFIED** — Unpowered repeater palette includes four directions × delays 0–3; redstone wire includes signal 0–15; observer has 9 observed state combinations. See BLOCK_DATA.md.
- **OPEN ISSUE** — In-game verification is still needed for the anomalous air-supported sample at (0,1,-17) and waxed-copper trumpet sample.

## MIDI source and schedule
- **VERIFIED** — Original MIDI has 328 note events, 324 distinct triggers after deduplication, 248 onset time steps, duration 56.8879 seconds.
- **VERIFIED** — Timing grid is 0.1 seconds (2 game ticks per step); maximum simultaneous distinct pitches is 4.
- **VERIFIED** — Track 0: 262 triggers, maximum 2 simultaneous notes. Track 1: 66 triggers, maximum 3 simultaneous notes; the previous schedule applied a +12 semitone shift to track 1. This shift is legacy behavior and must not be assumed musically correct.
- **VERIFIED** — Timing grid and deduplication preparation exist, but instrument-aware note-block mapping is not yet integrated into the trigger schedule.

## 2026-12-28 — MIDI script audit
- User provided the current full contents of `midi_parser.py`, `prepare_midi_schedule.py`, `build_trigger_schedule.py`, and `note_block_mapping.py`.
- **CONFIRMED GAP** — `midi_parser.py` records track, channel, pitch, velocity, start tick, end tick, start time and duration, but does not capture MIDI Program Change/instrument assignments.
- **CONFIRMED GAP** — `prepare_midi_schedule.py` hardcodes +12 semitones for track 1 and calculates note-block value as `pitch - 54`, which assumes Harp's base pitch for every note.
- **CONFIRMED GAP** — `build_trigger_schedule.py` repeats the same hardcoded `pitch - 54` calculation and does not carry instrument/support-block identity into each trigger.
- **VERIFIED TEST** — The standalone mapping module was corrected to calculate actual MIDI note names with octave-aware MIDI numbering. User's test output correctly maps MIDI 46–66 to Guitar and 67–78 to Harp when Guitar is preferred. This validates the helper calculation only, not in-game timbre or complete playback.
- **NEXT DESIGN** — Track/channel-level instrument assignment should inspect all pitches in each part, honor MIDI Program Change where practical, select one instrument whose 0–24 note range covers the entire part, and attach the support block ID and note-block value to every event. Avoid per-note instrument switching and do not blindly retain the old +12 track shift.

## Working rules
- Pure redstone only for the final music map: no command-block/script playback.
- Redstone dust must not directly connect to note blocks; use a repeater facing the note block.
- Do not infer repeater facing from the state name: in the tested Bedrock 26.51 palette, state east physically outputs west.
- Preserve the original 56.89-second song duration; do not slow it merely to simplify wiring.
- Do not overwrite previously verified maps.
- Do not announce completion until the full generated world has been tested in Bedrock 26.51 and expected music playback has been verified.
