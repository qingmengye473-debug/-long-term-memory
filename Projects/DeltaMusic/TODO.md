# DeltaMusic TODO

- [x] Reinspect the SAME `红石方块示范` world archive by merging SSTable records with the active WAL; extract all currently visible note-block BlockEntities, pitches and support blocks.
- [ ] In-game verify the anomalous air-supported sample at (0,1,-17) and the waxed-copper trumpet sample.
- [ ] Verify exact copper-family timbres/ranges for Bedrock 26.51 before using them for automatic MIDI instrument selection.
- [x] Extract note-block pitch values and support block IDs from the sample world; see `uploads/note_block_reference_world/NOTE_BLOCK_CATALOG.md`.
- [x] Establish the standard note-block pitch table for note values 0–24; physical sample row still has missing/duplicated values.
- [x] Add a separate `midi_parser_instruments.py` that records per-channel Program Change and attaches program numbers to note events.
- [x] Inspect source MIDI track/channel instrument data: both tracks use channel 0, Program 0 (Acoustic Grand Piano).
- [x] Inspect each MIDI track's full pitch range: track 0 = 58–78; track 1 = 46–66.
- [x] Determine fixed range-covering note-block timbres: track 0 = Harp (base 54; dirt/default support), track 1 = Guitar (base 42; light_blue_wool support). Both use note values 4–24 and preserve original pitches.
- [x] Implement and run `prepare_midi_schedule_instruments.py`; all 328 events map successfully, preserving original pitches and removing the legacy +12 shift.
- [ ] Add instrument definitions with verified support block IDs, base MIDI pitches, and note-value range 0–24.
- [ ] Update `build_trigger_schedule.py` to group triggers by time and physical note-block identity, not by the old Harp-only `pitch - 54` assumption.
- [x] Validate mapping coverage for every MIDI event: 328/328 mapped, no out-of-range notes. Timing summary: 248 steps; max error 0.0445 s; mean absolute error 0.0247 s.
- [ ] Verify Harp/Guitar support-block timbres in-game; current support IDs are schedule choices, not yet full-playback verification.
- [ ] Design and in-game test a short-pulse generator.
- [ ] Design and test multi-note chord triggering with independent parallel branches.
- [ ] Design the MIDI time scheduler while preserving the original 56.8879-second duration.
- [ ] Generate a full pure-redstone MIDI map and test complete playback in Bedrock 26.51.
- [ ] Retrieve the latest source/scripts and update exact script paths and reproducible commands.

- [x] Validate the new instrument-aware trigger schedule: 328 source events → 328 triggers, 0 merged duplicates, 248 time steps, maximum 4 simultaneous triggers; 66 Guitar and 262 Harp triggers.
- [ ] Design four parallel trigger lanes, with events dynamically assigned to lanes at each time step; do not permanently bind lanes to instruments.
- [ ] Implement quartz placeholders (minecraft:quartz_block) for empty note slots; active slots must retain their note block and correct instrument support block.
- [ ] Add one continuous quartz-block foundation layer beneath the structure.
- [ ] Add three-block-high quartz side walls along both sides of the music corridor.
- [ ] Generate a separate prototype world for the four-lane pulse/corridor design; never overwrite the verified repeater test world.
- [ ] In Bedrock 26.51, verify pulse isolation, four-way simultaneous triggering, reset/retrigger behavior, and that foundation/walls/placeholders do not interfere with active note-block timbres.
