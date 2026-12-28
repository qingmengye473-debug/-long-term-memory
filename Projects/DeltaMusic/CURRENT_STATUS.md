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
- **VERIFIED** — Original MIDI contains 2 tracks and both use channel 0, Program Change 0 (zero-based General MIDI: Acoustic Grand Piano).
- **VERIFIED** — Track 0 has 262 notes, pitch range 58–78 (A#3–F#5), span 20 semitones.
- **VERIFIED** — Track 1 has 66 notes, pitch range 46–66 (A#2–F#4), span 20 semitones.
- **INSTRUMENT ASSIGNMENT DESIGN** — Track 0 can use one fixed Harp-range note-block timbre (base MIDI 54, note values 4–24) supported by dirt/default Harp. Track 1 can use one fixed Guitar timbre (base MIDI 42, note values 4–24) supported by light_blue_wool. Both cover their complete original pitch ranges without transposition or per-note timbre switching.
- **IMPORTANT** — The prior +12 semitone shift for track 1 is legacy behavior and should be removed in the new instrument-aware schedule. Preserve original MIDI pitches.
- **VERIFIED** — A separate `midi_parser_instruments.py` was added and successfully run. It outputs `output/midi_events_instruments.json`, recording Program Change per channel and attaching the active program to note events. It found 328 notes, 2 tracks, pitch range 46–78 and duration 56.8879 seconds.
- **VERIFIED HELPER TEST** — Corrected `note_block_mapping.py` calculates MIDI note names with octave-aware numbering. User's test showed MIDI 46–66 mapped to Guitar and 67–78 to Harp when Guitar is preferred. This is a helper test, not in-game timbre validation.
- **VERIFIED SCRIPT RUN** — New `prepare_midi_schedule_instruments.py` successfully read `midi_events_instruments.json` and wrote `output/mapped_events_instruments.json`: all 328 events mapped; track 0 Harp = 262 events, MIDI 58–78, note values 4–24, support `minecraft:dirt`; track 1 Guitar = 66 events, MIDI 46–66, note values 4–24, support `minecraft:light_blue_wool`. No transposition was applied.
- **VERIFIED TIMING SUMMARY** — 248 redstone steps at 0.1 seconds / 2 game ticks per step; maximum absolute quantization error 0.0445 seconds and mean absolute error 0.0247 seconds; original duration remains 56.8879 seconds.
- **NOT YET IMPLEMENTED** — Trigger schedule must now consume `mapped_events_instruments.json` and group by time plus instrument/support-block/note identity. The legacy `build_trigger_schedule.py` still uses the old Harp-only `pitch - 54` assumption.
- **NOT YET VERIFIED IN GAME** — The mapped JSON is validated, but the Harp/Guitar support-block timbres and complete playback have not yet been tested in Bedrock.

## Working rules
- Pure redstone only for the final music map: no command-block/script playback.
- Redstone dust must not directly connect to note blocks; use a repeater facing the note block.
- Do not infer repeater facing from the state name: in the tested Bedrock 26.51 palette, state east physically outputs west.
- Preserve the original 56.89-second song duration; do not slow it merely to simplify wiring.
- Do not overwrite previously verified maps.
- Do not announce completion until the full generated world has been tested in Bedrock 26.51 and expected music playback has been verified.

## Four-lane music corridor design (selected; implementation pending)
- **USER-SELECTED DESIGN** — Build four parallel note lanes, matching the maximum of four simultaneous note triggers in the validated schedule. These are parallel trigger channels; events should be dynamically assigned to available lanes per time step, not permanently bind a lane to one instrument.
- **USER-SELECTED DESIGN** — At a time slot with a note, place a note block and its corresponding instrument support block directly below it. At an empty slot, use quartz block (minecraft:quartz_block) as the placeholder.
- **USER-SELECTED DESIGN** — Add one continuous quartz-block foundation layer below the entire structure so the underside looks uniform.
- **USER-SELECTED DESIGN** — Add a three-block-high quartz side wall along each side of the full music corridor.
- **MATERIAL RULE** — Quartz blocks are placeholders/foundation/walls only; do not put quartz directly under an active note block, because the active note's assigned instrument support block must remain directly below it.
- **PRESERVATION** — Do not overwrite the already verified repeater test world. Build the new pulse/corridor prototype as a separate output.
- **IMPLEMENTATION STATUS** — Design recorded; no corridor or pulse test world has been generated or verified yet.
