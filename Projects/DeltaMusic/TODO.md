# DeltaMusic TODO

- [x] Reinspect the SAME `红石方块示范` world archive by merging SSTable records with the active WAL; extract all currently visible note-block BlockEntities, pitches and support blocks.
- [ ] In-game verify the anomalous air-supported sample at (0,1,-17) and the waxed-copper trumpet sample.
- [ ] Verify exact copper-family timbres/ranges for Bedrock 26.51 before using them for automatic MIDI instrument selection.
- [x] Extract note-block pitch values and support block IDs from the sample world; see `uploads/note_block_reference_world/NOTE_BLOCK_CATALOG.md`.
- [x] Establish the standard note-block pitch table for note values 0–24; physical sample row still has missing/duplicated values.
- [ ] Update `midi_parser.py` to track MIDI Program Change per channel and attach the active program to each note event.
- [ ] Add instrument definitions with verified support block IDs, base MIDI pitches, and note-value range 0–24.
- [ ] Implement track/channel-level instrument assignment: inspect full pitch range, preserve a consistent timbre per part, and avoid the legacy hardcoded +12 semitone shift unless justified by source MIDI intent.
- [ ] Update `prepare_midi_schedule.py` to write instrument, support block ID, note-block value, and actual MIDI pitch into mapped events.
- [ ] Update `build_trigger_schedule.py` to group triggers by time and physical note-block identity, not by the old Harp-only `pitch - 54` assumption.
- [ ] Validate mapping coverage for every MIDI event and report any out-of-range notes before world generation.
- [ ] Design and in-game test a short-pulse generator.
- [ ] Design and test multi-note chord triggering with independent parallel branches.
- [ ] Design the MIDI time scheduler while preserving the original 56.8879-second duration.
- [ ] Generate a full pure-redstone MIDI map and test complete playback in Bedrock 26.51.
- [ ] Retrieve the latest source/scripts and update exact script paths and reproducible commands.
