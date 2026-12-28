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


- **VERIFIED** — `红石样板.zip` / world `红石方块示范` was parsed; latest visible DB has 1,445 subchunks and 30 block identifiers.
- **VERIFIED** — Unpowered repeater palette includes four directions × delays 0–3; redstone wire includes signal 0–15; observer has 9 observed state combinations. See BLOCK_DATA.md.
- **CORRECTION / OPEN ISSUE** — User confirms the same `红石方块示范` world contains the note-block pitch/instrument display and supplied a screenshot showing rows of note blocks over varied support blocks (player position `(5,14,-25)`). The previous parser did not locate the corresponding data; treat that as a parser/coverage problem, not as evidence the display is absent. Need reprocess the full world database and all relevant subchunks/BlockEntities. Exact pitch values, coordinates, and support-block mapping remain pending.

## MIDI source and schedule
- **VERIFIED** — Original MIDI has 328 note events, 324 distinct triggers after deduplication, 248 onset time steps, duration 56.8879 seconds.
- **VERIFIED** — Timing grid is 0.1 seconds (2 game ticks per step); maximum simultaneous distinct pitches is 4.
- **VERIFIED** — Track 0: 262 triggers, maximum 2 simultaneous notes. Track 1: 66 triggers, maximum 3 simultaneous notes; track 1 was shifted +12 semitones.
- **VERIFIED** — Mapped note-block values span 4–24.

## Working rules
- Pure redstone only for the final music map: no command-block/script playback.
- Redstone dust must not directly connect to note blocks; use a repeater facing the note block.
- Do not infer repeater facing from the state name: in the tested Bedrock 26.51 palette, state east physically outputs west.
- Preserve the original 56.89-second song duration; do not slow it merely to simplify wiring.
- Do not overwrite previously verified maps.
- Do not announce completion until the full generated world has been tested in Bedrock 26.51 and expected music playback has been verified.
