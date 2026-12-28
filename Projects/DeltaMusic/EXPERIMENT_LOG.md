# DeltaMusic Experiment Log

## 2026-12-28 — Instrument-aware event mapping script passed
- **VERIFIED** — User successfully ran `prepare_midi_schedule_instruments.py` and generated `output/mapped_events_instruments.json`.
- **VERIFIED** — All 328 source note events mapped without errors. Track 0: 262 Harp events, MIDI pitches 58–78, note-block values 4–24, support block `minecraft:dirt`. Track 1: 66 Guitar events, MIDI pitches 46–66, note-block values 4–24, support block `minecraft:light_blue_wool`.
- **VERIFIED** — No pitch transposition was applied; the old track-1 +12 semitone behavior is removed in this new schedule.
- **VERIFIED** — 248 redstone time steps; 0.1-second grid, 2 game ticks per step; maximum absolute timing error 0.0445 seconds, mean absolute error 0.0247 seconds; source duration retained at 56.8879 seconds.
- **SCOPE LIMIT** — This validates event-to-note mapping and timing quantization only. It does not verify actual instrument timbre in-game, pulse generation, trigger grouping, or full song playback.
- **NEXT** — Update the trigger schedule builder to read the mapped instrument/support/note fields and group by time and physical note-block identity. Preserve simultaneous notes and do not merge same-pitch events across different instruments.


## 2026-12-28 — MIDI track range analysis and instrument assignment
- **VERIFIED** — User ran `midi_parser_instruments.py` successfully. Output: 2 tracks, 328 notes, global pitch range 46–78, duration 56.8879 seconds.
- **VERIFIED** — Both tracks use MIDI channel 0 and Program Change 0 (zero-based General MIDI: Acoustic Grand Piano).
- **VERIFIED** — Track 0 has 262 notes, pitch range 58–78 (A#3–F#5), span 20 semitones.
- **VERIFIED** — Track 1 has 66 notes, pitch range 46–66 (A#2–F#4), span 20 semitones.
- **ASSIGNMENT SELECTED** — Use one fixed Harp-range timbre for track 0 (base MIDI 54; note values 4–24; dirt/default Harp support) and one fixed Guitar timbre for track 1 (base MIDI 42; note values 4–24; light_blue_wool support). These ranges cover all original pitches without transposition.
- **IMPORTANT** — Do not carry forward the legacy +12 semitone transposition of track 1. Preserve original MIDI pitch values.
- **NEXT** — Implement a new instrument-aware schedule script that reads `midi_events_instruments.json`, assigns the fixed per-track instruments, calculates note-block note values and support block IDs, and keeps the existing 0.1-second timing grid unchanged. Then update trigger grouping to include instrument identity.
- **NOT VERIFIED IN GAME** — The proposed Harp/Guitar track assignment is based on note-block pitch ranges and extracted support-block samples. Actual timbre playback and generated-map behavior still require in-game verification.

## 2026-12-28 — MIDI parser and mapping pipeline audit
- User supplied the complete current source of `midi_parser.py`, `prepare_midi_schedule.py`, `build_trigger_schedule.py`, and `note_block_mapping.py`.
- **CONFIRMED** — MIDI parser captures note timing, pitch, velocity, track and channel, but does not capture Program Change messages. Thus original MIDI instrument intent is currently lost.
- **CONFIRMED** — Schedule preparation adds 12 semitones to every note on track 1 and assumes every instrument has base MIDI pitch 54 via `note_block_value = pitch - 54`.
- **CONFIRMED** — Trigger schedule also hardcodes `pitch - 54`; it therefore cannot yet schedule different note-block instrument ranges correctly.
- **VERIFIED HELPER TEST** — The corrected standalone mapping helper reports MIDI 46–66 as Guitar and 67–78 as Harp when Guitar is preferred, with matching MIDI note names and no octave mismatch. This is a Python mapping test only; in-game instrument playback has not been tested.
- **NEXT** — Add per-channel Program Change tracking to MIDI parsing, assign a consistent instrument per track/channel based on its complete pitch range, carry support-block IDs into mapped events, then update trigger grouping. Do not alter already verified map files.

## 2026-12-28 — Uploaded redstone sample archive audit
- **CORRECTED** — First pass missed note blocks because it inspected the SSTable without replaying the active WAL. Reprocessed the re-uploaded archive by parsing `000005.ldb` and then applying all `000006.log` WriteBatch operations by sequence number.
- **VERIFIED** — SST has 3,641 records (seq 1–3641); WAL has 130 physical fragments combined into 98 logical batches and 840 operations (seq 3642–4481). Latest view contains 1,555 subchunk keys; 6 note-block subchunks and 43 Music BlockEntities were found.
- **VERIFIED** — Extracted 26 pitch-row note blocks at y=0,z=-13 and 17 instrument samples at y=1. Exact coordinates, NBT notes and support block IDs are in `uploads/note_block_reference_world/NOTE_BLOCK_CATALOG.md`.
- **ANOMALY** — Pitch row note values are not a perfect 0–24 sequence: 17 and 22 absent; 10 and 21 duplicated. Preserve actual values; canonical MIDI mapping is separately documented in the note-block catalog.
- **VERIFIED** — Instrument support blocks include light_blue_wool, cherry_planks, dirt/air default, stone_bricks, yellow_concrete_powder, sea_lantern, soul_sand, pumpkin, emerald_block, iron_block, hay_block, glowstone, waxed_copper, clay, packed_ice, bone_block and gold_block.

## 2026-12-28 — Repeater circuit successfully tested in Bedrock 26.51
- **VERIFIED IN GAME BY USER** — Imported `DeltaMusic_Redstone_Repeater_Test.mcworld` and confirmed lever power reaches two correctly oriented repeaters and triggers two note blocks at different pitches.
- Layout: lever (13,0,10); redstone wire (12,0,10) and (12,0,11); unpowered repeaters (11,0,10) and (11,0,11), state direction east (actual output west); note blocks (10,0,10), note=4 and (10,0,11), note=16.
- **VERIFIED** — Database preparation and write: 2,517 records; writer reread validation passed.
- **VERIFIED** — SST conversion preserved file length 942,355 bytes; CRC validation passed for all blocks; converted records compared completely identical.
- **VERIFIED** — Manifest: CRCs valid, LastSequence 2517, level-0 file number 5 size 942355.
- **VERIFIED** — Packaged `output/DeltaMusic_Redstone_Repeater_Test.mcworld`; ZIP integrity test passed; copied to phone Download folder.
- **IMPORTANT** — This validates sustained lever power and repeater-to-note-block direction, not yet short-pulse generation, MIDI timing, or complete playback.

## 2026-12-28 — Memory repository initialized
- **VERIFIED** — Created this external memory structure from the project facts available in the current conversation context.
- **LIMITATION** — This is not a complete reconstruction of all earlier experiments. Retrieve the original project conversations/files before treating this log as a complete history.

## 2026-12-28 — Instrument-aware trigger schedule generated successfully
- **VERIFIED BY USER** — Ran build_trigger_schedule_instruments.py and generated output/redstone_trigger_schedule_instruments.json.
- **VERIFIED** — 328 MIDI source events produced 328 redstone triggers; 0 duplicate triggers were merged.
- **VERIFIED** — 248 distinct time steps; maximum simultaneous note-block triggers = 4.
- **VERIFIED** — Simultaneous trigger distribution: 1 trigger at 192 steps, 2 at 40 steps, 3 at 8 steps, and 4 at 8 steps.
- **VERIFIED** — Instrument counts: Harp 262, Guitar 66.
- **SCOPE LIMIT** — This validates trigger schedule generation and concurrency statistics only. It does not verify pulse circuitry or in-game playback.

## 2026-12-28 — Four-lane quartz music corridor design selected
- **USER DECISION** — Use four parallel trigger lanes because the schedule's maximum concurrency is four. Assign events dynamically to lanes per time step; lane identity is not permanently tied to Harp or Guitar.
- **USER DECISION** — For a time slot containing a note, place the note block with its correct instrument support block directly underneath. Empty slots use minecraft:quartz_block placeholders.
- **USER DECISION** — Add a continuous quartz-block foundation layer below the whole structure for a uniform underside.
- **USER DECISION** — Build a three-block-high quartz wall along both sides of the full corridor.
- **CONSTRAINT** — Quartz placeholder/foundation/wall blocks must not replace the instrument support block directly beneath an active note block.
- **NEXT** — Implement this as a separate prototype, preserving the already verified repeater test world; then test short pulses, four-way chords, and retriggering in Bedrock 26.51.
- **NOT YET BUILT OR VERIFIED** — No new corridor/prototype world has been generated yet.
