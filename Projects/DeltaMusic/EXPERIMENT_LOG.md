# DeltaMusic Experiment Log

## 2026-12-28 — Uploaded redstone sample archive audit
- **CORRECTED** — First pass missed note blocks because it inspected the SSTable without replaying the active WAL. Reprocessed the re-uploaded archive by parsing `000005.ldb` and then applying all `000006.log` WriteBatch operations by sequence number.
- **VERIFIED** — SST has 3,641 records (seq 1–3641); WAL has 130 physical fragments combined into 98 logical batches and 840 operations (seq 3642–4481). Latest view contains 1,555 subchunk keys; 6 note-block subchunks and 43 Music BlockEntities were found.
- **VERIFIED** — Extracted 26 pitch-row note blocks at y=0,z=-13 and 17 instrument samples at y=1. Exact coordinates, NBT notes and support block IDs are in `uploads/note_block_reference_world/NOTE_BLOCK_CATALOG.md`.
- **ANOMALY** — Pitch row note values are not a perfect 0–24 sequence: 17 and 22 absent; 10 and 21 duplicated. Preserve actual values; ask user to confirm the physical display before correcting.
- **VERIFIED** — Instrument support blocks include light_blue_wool, cherry_planks, dirt/air default, stone_bricks, yellow_concrete_powder, sea_lantern, soul_sand, pumpkin, emerald_block, iron_block, hay_block, glowstone, waxed_copper, clay, packed_ice, bone_block and gold_block.

## 2026-12-28 — Uploaded redstone sample archive audit
- **VERIFIED** — Inspected user-uploaded `红石样板.zip`; world name is `红石方块示范`.
- **VERIFIED** — Parsed the Bedrock LevelDB SSTable (raw-deflate compression type 4), decoded subchunk palettes and accounted for LevelDB internal sequence numbers.
- **VERIFIED** — Latest visible database has 1,445 subchunk records and 30 unique block identifiers.
- **VERIFIED** — Unpowered repeater palette covers four cardinal_direction states × delay 0–3 (16 combinations); redstone_wire covers signal 0–15 (16 combinations).
- **VERIFIED** — Observer palette has 9 observed facing/powered combinations; see BLOCK_DATA.md for the exact list and other block states.
- **CORRECTION / OPEN ISSUE** — User clarified and showed a screenshot that the note-block pitch/instrument array is in the SAME `红石方块示范` world (player position shown as `(5,14,-25)`). Screenshot visibly contains rows of note blocks placed above varied support blocks. Therefore the earlier parser result (no noteblocks in extracted subchunks) is incomplete or incorrect; it must not be treated as proof that the world has no note-block array. Revisit SST record versions, chunk/subchunk coverage, and block-entity extraction. Exact positions and pitch values remain unextracted.
- **WEB RESEARCH** — Confirmed note-block instrument is selected by the block directly underneath; the current instrument list includes the classic 16 sounds plus copper-family trumpet variants in the 26.x line. See BLOCK_DATA.md for mapping and pitch-range notes.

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
