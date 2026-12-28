# DeltaMusic Experiment Log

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
