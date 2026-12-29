# DeltaMusic TODO

- [x] Parse the exact original sample map supplied by the user; preserve its identity and original structures.
- [x] Parse sample-world SSTable and active WAL; merge records without modifying the original database.
- [x] Extract Subchunk palette NBT entries for all 1555 Subchunks.
- [x] Decode packed block-state indices and recover actual component coordinates across the sample map.
- [x] Verify 43 note blocks, 16 unpowered repeaters, and global redstone-component counts with zero decode errors.
- [x] Verify all 43 support-block positions directly below the note blocks.
- [x] Determine sample world chunk bounds: 311 chunks, X -9..11, Z -10..8, Subchunk Y -4..0.
- [x] Parse all 7 Block Entity records; extract 83 concatenated NBT entities, including all 43 Music entities; verify all 43 Music coordinates match the 43 note blocks.
- [x] Inspect note-block block-state palette entries and support-block states; confirm all 43 note blocks have empty states and pitch is stored in Music NBT.
- [ ] Determine actual Bedrock 26.51 instrument/timbre for each relevant support block using in-game tests or reliable evidence.
- [ ] Analyze the complete original sample-map component layout and choose a music corridor location that preserves every existing structure.
- [x] Establish note-block pitch table 0–24.
- [x] Parse MIDI Program Change and inspect track ranges.
- [x] Map all 328 MIDI events without transposition: track 0 Harp/dirt, track 1 Guitar/light_blue_wool.
- [x] Generate instrument-aware trigger schedule: 328 triggers, 248 steps, max concurrency 4; Harp 262, Guitar 66.
- [ ] Verify Harp/Guitar timbres in Bedrock 26.51.
- [ ] Inspect existing writer and prototype scripts before implementing the new corridor builder.
- [ ] Implement four parallel lanes with dynamic per-step assignment (not fixed instrument per lane).
- [ ] Place note blocks and their correct instrument support blocks for active slots.
- [ ] Use `minecraft:quartz_block` placeholders for empty slots.
- [ ] Add one continuous quartz-block foundation beneath the entire structure.
- [ ] Add three-block-high quartz side walls along both sides.
- [ ] Generate a separate prototype world based on the original supplied sample map; do not overwrite the original sample map or verified repeater test world.
- [ ] Implement and test short-pulse generation and pulse reset/retrigger behavior.
- [ ] Test simultaneous four-note triggering and independent lane isolation.
- [ ] Verify foundation, placeholders, and walls do not interfere with note-block timbres.
- [ ] Build the full pure-redstone MIDI map while preserving 56.8879 seconds, then verify complete playback in Bedrock 26.51.

## Script review and comprehensive test-map planning (2026-12-29)
- [x] Confirm original sample DB file inventory: 000005.ldb (67 KB), 000006.log (1.1 MB), CURRENT (16 B), MANIFEST-000004 (93 B).
- [x] Capture the complete current scripts directory inventory for implementation review.
- [x] Inspect `test_subchunk_roundtrip.py` source and record its limitations.
- [ ] Inspect `decode_blocks_v3.py`, `inspect_template_note_details.py`, and `build_redstone_repeater_test.py` source before coding.
- [ ] Adapt/create a read-only byte-for-byte Subchunk round-trip validator that uses `output/template_scan_world_records.jsonl` (not legacy `output/world_records.jsonl`).
- [ ] Design a safe multi-Subchunk/multi-chunk block-state editor that preserves unrelated palette entries, block entities, and all non-target records.
- [ ] Build one separate straight-line comprehensive test map (prefer X-axis) containing 18 support-block timbre tests, pitches 0–24, short-pulse, continuous-retrigger, four-lane concurrency, lane isolation, quartz structure, and complete MIDI playback.
- [ ] Keep the original sample DB and existing verified repeater-test map unchanged; do not report completion until the new map passes structural checks and in-game verification.

- [x] Inspect `decode_blocks_v3.py` and record its coordinate-decoding behavior and limitations.
- [ ] Inspect `inspect_template_note_details.py` and `build_redstone_repeater_test.py` source before coding.

- [x] Inspect `inspect_template_note_details.py` and record its coordinate-join behavior and writer limitations.
- [ ] Inspect `build_redstone_repeater_test.py` source before coding.
- [ ] Design explicit multi-layer Subchunk handling and synchronized Music Block Entity creation/update/removal in the new editor.

- [x] Inspect `build_redstone_repeater_test.py`; document its single-Subchunk assumptions and unsafe NBT-template assumption.
- [ ] Inspect `world_writer_redstone_repeater_test.cpp` implementation and verify its input/output isolation and DB validation behavior.
- [ ] Design generalized multi-chunk/multi-Subchunk, multi-layer palette editing and safe Music Block Entity serialization before implementing the integrated test corridor.

- [x] Inspect `world_writer_redstone_repeater_test.cpp`; document its DB creation, reopen/count verification, and hardening requirements.
- [ ] Inspect `convert_sst_redstone_repeater_test.py` and remaining packaging steps before designing the end-to-end builder.
- [ ] Harden future DB writer: unique staging output, strict input framing/EOF, exact key/value verification or digest, safe failure cleanup, no overwrite of existing outputs.

- [x] Inspect `convert_sst_redstone_repeater_test.py`; document Metaindex stale-handle risk, output-validation gap, and single-SST limitation.
- [ ] Inspect the remaining packaging/manifest/world metadata scripts (or list relevant files) to understand the complete importable-world pipeline.
- [ ] Verify converted SST against target Bedrock reader, inspect Metaindex, validate output blocks and Footer, and implement manifest handling before integrated build.

- [x] Inspect `inspect_manifest_redstone_repeater_test.py`; record VersionEdit fields, missing MIDDLE/LAST support, and wrong legacy template path.
- [ ] Obtain actual Manifest inspection output for the compatibility scratch DB and separately inspect original sample Manifest using a read-only parser with complete fragment handling.
- [ ] Confirm world-root metadata and ZIP packaging procedure; no dedicated packaging script was visible in the scripts inventory.

- [x] Capture and interpret old template and scratch compatibility Manifest output; confirm scratch DB has one L0 SST #5 (942,355 bytes).
- [ ] Inspect original sample Manifest at `work/template_original/uyaqKonPSFc=/db/MANIFEST-000004` read-only and establish actual SST/log file inventory.

- [x] Inspect original sample Manifest and verify CURRENT, Manifest, SST, and LOG file sizes/references; confirm LastSequence 3641 and SST #5 size 68,404 bytes.
- [x] Confirm original LOG sequence continuity (3642–4481), 130 physical records with valid CRCs, and 3,296 merged live records.
- [ ] Inspect exact JSONL schema of `output/template_scan_world_records.jsonl`; document key/value encoding and Subchunk storage-layer representation.
- [ ] Implement a read-only baseline validator for all 3,296 records before creating the generalized Subchunk editor.


## 2026-12-29 — Subchunk v9 and palette decoding
- [x] Confirm v9 Subchunk field order on original sample: version, storage-layer count, signed Subchunk-Y byte, then storage-layer header.
- [x] Run corrected read-only header/bounds inspector across all 1,555 Subchunks; zero errors.
- [x] Implement little-endian Bedrock NBT palette-entry parsing with exact byte-boundary validation.
- [x] Verify parsed palette entry count and end offset for every Subchunk storage layer.
- [ ] Implement and pass a no-op byte-for-byte Subchunk round-trip against output/template_scan_world_records.jsonl before any editing.
- **Verified counts:** Y=-4: 311 records, bits 1/count 2; Y=-3 and -2: 311 each, bits 0/count 10; Y=-1: 308 records count 3 and 3 records count 4 at bits 2; Y=0: 26 records bits 1/count 2, 276 bits 2/count 3, remainder bits 2–6/count 4–63.
- **Preservation:** The original sample DB remains read-only. No generalized editor or integrated test map has been built.


## 2026-12-29 — Full Subchunk decoding and cross-checks
- [x] Decode all 1,555 Subchunks into block coordinates; 6,369,280 positions, zero errors.
- [x] Compare all 158 component coordinates/names/states/layers against the full decoded output; zero missing.
- [x] Match all 43 note-block coordinates against the full decoded output; zero mismatches.
- [x] Independently verify all 26 dirt support positions against complete Subchunk palette data; 26/26, zero mismatches and zero parse errors.
- [x] Confirm the earlier 26 dirt “mismatches” were caused by the special-block export filtering terrain blocks; do not use that filtered export to validate dirt supports.
- [ ] **CURRENT NEXT STEP:** Implement a read-only no-op byte-for-byte round-trip validator for all 1,555 Subchunk values in `output/template_scan_world_records.jsonl`; require 1,555/1,555 exact byte matches and zero parse errors before any editing.


## 2026-12-29 — No-op serialization validation complete; LevelDB writer test next
- [x] Audit merged records: 3,296 records, 3,296 unique keys, zero anomalies; SHA-256 `ccab08583b78529bccc36abe15e3dc7e8b1a012658e205035f8e58f41b6a9250`.
- [x] Verify all 1,555 Subchunk values with byte-for-byte parse/re-encode round-trip; failures 0.
- [x] Verify all 7 tag-0x31 Block Entity values with byte-for-byte little-endian NBT round-trip; 83 entities total, including 43 Music entities; 8,953 bytes; failures 0.
- [ ] Implement isolated LevelDB writer test for all 3,296 merged live records.
- [ ] Close and reopen the new DB; compare every key and value exactly, not only record count.
- [ ] Validate strict input framing/EOF, DB iterator status, and staging-output isolation; never overwrite an existing DB or any original/test world.

## 2026-12-29 — Independent LevelDB rebuild and SST integrity
- [x] Export all 3,296 merged live records to a framed binary input stream; confirm unique keys and bytewise key ordering.
- [x] Write all 3,296 records into a new isolated LevelDB database; close/reopen and compare every Key and Value byte-for-byte (3,296/3,296).
- [x] Validate the new MANIFEST: both log-record CRCs, Comparator, sequence/file metadata, and exact SST file size.
- [x] Validate SST Footer Magic and Metaindex/Index block-handle bounds.
- [x] Validate masked CRC32C for Metaindex, Index, and all 254 indexed DataBlocks (256 blocks total); all compression types are 0.
- [ ] Parse Index restart array and separator keys; verify complete, unique, one-to-one coverage of all 254 DataBlocks and monotonic key bounds.
- [ ] Parse every DataBlock entry/restart array; reconcile total record count, key ordering, and first/last keys with all 3,296 source records.
- [ ] Test the rebuilt DB with Minecraft Bedrock 26.51's native reader through a separately packaged test world; do not infer compatibility from generic LevelDB checks.
- [ ] Package a separate `.mcworld` based on the exact original sample map and verify import/open in game. Keep the original sample DB read-only and preserve the existing repeater test world.


## 2026-12-29 — SST internal verification completed
- [x] Parse all 254 SST Index entries and DataBlocks; verify unique one-to-one references.
- [x] Validate the legal empty Metaindex Block representation.
- [x] Validate DataBlock physical continuity, Restart arrays, and entry boundaries.
- [x] Validate Index separator-key relations and monotonic cross-block key ranges.
- [x] Parse all 3,296 LevelDB Internal Keys; verify Value Type=1 and strictly increasing sequence 1–3,296.
- [x] Compare all 3,296 user Keys and Values byte-for-byte with output/template_scan_world_records.jsonl.
- [ ] Inspect original sample world-root metadata and determine the exact packaging/import procedure.
- [ ] Build a separate world copy with the verified rebuilt DB; preserve original sample DB and existing repeater-test world unchanged.
- [ ] Test native Bedrock 26.51 open/import; do not claim compatibility until confirmed in game.


## 2026-12-29 — Verified schedule schema, superflat site scan, and process rule
- [x] Inspect the actual top-level schema of `output/redstone_trigger_schedule_instruments.json`; confirm the event array is `triggers` (328 entries), not `events`.
- [x] Record actual schedule metadata: 0.1-second resolution, 2 game ticks per step, 56.8879-second duration, 328 source events/triggers, 0 merged events.
- [x] Summarize original sample Subchunk inventory: 311 chunks, X -9..11, Z -10..8, Subchunk Y -4..0; 1,555 layers and observed bit widths 0..6.
- [x] Check eastern candidate area for indexed special redstone components; none were listed in X chunks 8..11.
- [x] Decode actual terrain palette indices for X=128..191, Z=-4..4, Y=0..5 using the inspected decoder; confirm all target positions exist, Y=0 has 561 snow layers + 15 air, Y=1..5 are air.
- [ ] Derive exact complete-MIDI step range and track/collision layout from `data["triggers"]`; do not assume the 64-block proposal is long enough.
- [ ] Approve exact full corridor coordinates and calculate any new chunks/Subchunks required before editing.
- [ ] Implement a generalized multi-chunk/multi-Subchunk editor only after inspecting and testing its exact input/output behavior.

### Mandatory working rule from user
- Do not guess. Inspect the real file/script/output first; use actual field names and observed formats. If uncertain, run a read-only probe and ask/clarify rather than inventing structure or coordinates.
- Keep verified facts separate from proposals and unverified assumptions. Do not claim a proposed site/layout has been built or validated.


## 待办补充：支撑方块定义
- [x] 从原始样板43个音符盒位置提取下方支撑方块名称和states，43/43通过。
- [ ] 基于真实名称和states构建通用Palette定义；不将air算作有效音色。
- [ ] 逐一在Bedrock 26.51实机试听确认支撑方块音色。

## 2026-12-29 — Palette inventory and editor preparation
- [x] Scan original sample Palette entries for the required redstone/structure block names and exact states.
- [x] Identify missing original-sample definitions: lever and powered repeater.
- [x] Extract lever and powered-repeater definitions from the separate in-game-verified repeater test world.
- [ ] Create a deduplicated exact block-name + states inventory with provenance labels (template_original / repeater_test) and validation level.
- [ ] Mark absent state combinations as missing/unverified; never infer or synthesize variants from neighboring directions/delays.
- [ ] Unit-test Palette lookup/insertion and packed-index remapping in isolated synthetic Subchunk fixtures before editing any world records.
- [ ] Extend tests to bits=0 and variable bit widths, palette growth across bit-width boundaries, multi-layer Subchunks, multiple chunks, and preservation of unrelated palette entries/Block Entities.


## 2026-12-29 — Record census and Palette merger
- [x] Confirm both JSONL schemas: key, seq, tag, value; key/value are hex strings.
- [x] Census key-length and suffix groups in original sample and separate repeater-test records.
- [ ] Implement read-only Subchunk-only Palette extraction with explicit source provenance; exclude Block Entity and unrelated metadata records.
- [ ] Merge exact (block name, states) entries while retaining source and evidence level.
- [ ] Add synthetic Subchunk tests before any world editing.


## 2026-12-29 — Confirm tag-based Subchunk filter
- [x] Census actual tag field alongside key length and suffix for both JSONL datasets.
- [x] Confirm Subchunk record family: tag 47 (0x2f), 10-byte keys.
- [x] Confirm Block Entity family: tag 49 (0x31), 9-byte keys.
- [ ] Implement read-only Subchunk Palette extraction using tag 47 + 10-byte key, with payload validation and source provenance.


## 2026-12-29 — Music NBT clone validation
- [x] Re-scan all seven original-sample Block Entity records and parse all 83 concatenated NBT compounds.
- [x] Confirm entity ID distribution: Music 43, DaylightDetector 2, Comparator 2, PistonArm 24, Dropper 6, Dispenser 6.
- [x] Confirm Music entity schema: fields BlockEntityVersion, id, note, x, y, z; entity type is `id == "Music"`, not a top-level Music field.
- [ ] Extract one Music compound's exact raw byte span and clone it without re-encoding.
- [ ] Patch only note/x/y/z in the clone; reparse and verify field types, values, and preservation of all untouched bytes.
- [ ] Generalize safe multi-chunk Block Entity updates only after the isolated raw-clone test passes; preserve all 40 unrelated entities and prevent duplicate Music entities.

## 2026-12-29 — NBT and Subchunk editor next steps
- [x] Scan all 7 original Block Entity records and confirm 83 entities and exact ID distribution: Music 43, DaylightDetector 2, Comparator 2, PistonArm 24, Dropper 6, Dispenser 6.
- [x] Verify raw 73-byte Music NBT cloning; patch x/y/z/note; confirm only target payload bytes change and all other bytes remain identical.
- [x] Verify Block Entity chunk ownership for all 83 entities; zero coordinate mismatches.
- [x] Verify all 8 target corridor chunks (X=8..11, Z=-1..0) lack existing Block Entity records; simulate unique new tag-0x31 keys without DB writes.
- [x] Inspect target Y=0 Subchunk palettes and exact snow-layer states/indices for all 8 chunks.
- [x] Verify corridor ground: Y=-1 is 576 grass blocks; Y=0 is 490 snow_layer height=0, 71 snow_layer height=1, 15 air.
- [ ] Implement a standalone synthetic Subchunk encoder; preserve exact palette block states and NBT, support palette insertion/remapping and correct bit-width growth, and retain all storage layers.
- [ ] Test encoder for bits=0, palette sizes at bit-width boundaries, palette_type=0, and explicit rejection of unsupported runtime palette_type=1.
- [ ] Verify no-op encode/decode byte identity, then synthetic edit/decode correctness, without touching any world database.
- [ ] Generalize Block Entity record creation and LevelDB writer only after Subchunk encoder tests pass; preserve original 83 entities and all unrelated world records.
- [ ] Build corridor only in a fresh isolated copy after structural validators pass; preserve original sample DB, verified candidate map, and existing test worlds.



## 2026-12-29 — Raw Palette inventory and encoder implementation
- [x] Correct bits=0 handling in raw Palette inventory extraction; implicit Palette count is 1 and no count field is present.
- [x] Extract raw Palette inventory from original and repeater-test Subchunks: 1,555 + 1,165 Subchunks/Layers; 143 unique definitions; preserve raw NBT hex and source provenance.
- [x] Inspect actual inventory schema and confirm required quartz_block, noteblock, dirt, and light_blue_wool definitions; quartz_block state is `pillar_axis=y`; observed version 18168865.
- [x] Inspect `decode_template_subchunk_blocks.py`, `test_subchunk_roundtrip.py`, and `build_redstone_repeater_test.py`; record their capabilities and limitations.
- [x] Confirm coordinate index formula `i=lx*256+lz*16+ly`; old builder formula is only the local-Y=0 special case.
- [ ] Implement a new independent Subchunk encoder/editor; do not alter existing validated scripts.
- [ ] Preserve original raw Palette NBT bytes; use exact `(name, states, version)` identity and retain provenance.
- [ ] Test no-op byte-for-byte roundtrip on isolated fixtures.
- [ ] Test block replacement, Palette insertion/remapping, and automatic packed-index bit-width growth.
- [ ] Test bits=0, palette bit-width boundaries, all 4096 indices, and multiple storage layers.
- [ ] Validate edited Subchunks by decoding and comparing every intended and untouched coordinate.
- [ ] Only after isolated encoder tests pass, adapt a copied record set and continue toward the separate comprehensive test map. Keep original sample DB, verified candidate world, and prior test worlds unchanged.

## 2026-12-29 — Subchunk encoder no-op roundtrip complete
- [x] Create independent `scripts/subchunk_encoder.py` and test harness `scripts/test_subchunk_encoder_roundtrip.py`.
- [x] Pass Python syntax checks for both scripts.
- [x] Correct Subchunk-key filter after inspecting actual schema: 10-byte tag-0x2f keys end in `2f00`; tag byte is `key[-2]`.
- [x] Run full no-op decode/re-encode against `output/template_scan_world_records.jsonl`: 1,555 tested, 0 failures, exact byte identity, RESULT PASS.
- [ ] Inspect actual `subchunk_encoder.py` source and confirm supported data model/edge-case handling before adding mutation functionality.
- [ ] Add isolated synthetic tests for Palette insertion and exact identity `(name, states, version)`.
- [ ] Implement packed-index remapping and automatic bit-width growth; test bits=0 and palette-size boundaries.
- [ ] Test all 4096 indices, multi-layer Subchunks, and preservation of untouched raw Palette NBT bytes.
- [ ] Decode edited synthetic Subchunks and verify every changed and unchanged coordinate.
- [ ] Only after isolated mutation tests pass, edit a copied record set and continue toward the independent comprehensive test map. Keep original DB, verified candidate, and prior test worlds unchanged.


## 2026-12-29 — Palette encoder source review
- [x] Inspect the actual `subchunk_encoder.py` source after no-op roundtrip passed.
- [x] Record that the decoder preserves original raw Palette NBT entries and packed data, while the encoder currently only concatenates original bytes.
- [ ] Add exact `(name, states, version)` Palette identity lookup/insertion.
- [ ] Add packed-index remapping and automatic bit-width growth without changing the no-op path.
- [ ] Test bits=0, palette-size boundaries, all 4096 indices, multiple layers, and raw NBT preservation using isolated synthetic fixtures.
- [ ] Decode edited fixtures and verify all intended and untouched coordinates before touching copied world records.


## 2026-12-29 — Palette identity and bit-packing validation
- [x] Probe actual Palette file structure: root fields name (String), states (Compound), version (Int); confirm raw entry byte span example is 85 bytes.
- [x] Census exact (name, states, version) identities across original Subchunks: 137 unique definitions; distinguish snow_layer height states and preserve quartz_block pillar_axis=y.
- [x] Measure original bit-width/Palette-size distribution across 1,555 layers, including real 3-, 5-, and 6-bit cases.
- [x] Test 4096-index pack/unpack for widths 1–6 with random data.
- [x] Test all-zero, all-maximum, alternating, and first/last-index boundary patterns for widths 1–6.
- [x] Audit Palette count against bit-width capacity: zero violations.
- [ ] Create independent in-memory synthetic Palette insertion/remapping tests around counts 1, 2, 3, 4, 5, 7, 8, 9 and additional width boundaries.
- [ ] Verify remapping preserves every old block identity and changes only explicitly targeted indices.
- [ ] Verify width remains unchanged when capacity suffices and expands only when necessary; test bits=0 to first insertion.
- [ ] Decode edited synthetic layers and compare all 4096 indices and exact Palette identities.
- [ ] Keep the existing no-op encoder behavior and all original/verified world artifacts unchanged until synthetic tests pass.

## 2026-12-29 — Palette mutation tests completed; production integration next
- [x] Probe real Palette NBT schema and confirm exact identity fields/types: name String, states Compound, version Int.
- [x] Count exact `(name, states, version)` definitions in original Subchunks: 137; distinguish snow-layer state variants.
- [x] Record actual original bit-width and Palette-size distributions; audit capacity violations (0).
- [x] Test 4096-index random pack/unpack for bits 1–6.
- [x] Test zero/max/alternating/first-last boundary patterns for bits 1–6.
- [x] Test synthetic Palette insertion/deduplication, reverse remapping, target-only replacement, width boundaries through 65 entries, and width-preservation policy.
- [x] Test real `nbtlib.File` deep-copy and little-endian serialization; existing raw entry reserialized byte-identically; construct and parse a new quartz-block Palette entry.
- [x] Test in-memory edit of a real original-sample Subchunk: 1→2 bits, 2→3 Palette entries, one changed index, all other indices/raw NBT/other layers preserved.
- [x] Test higher real-layer growth: 2→3, 3→4, 4→5, and 5→6 bits, with multiple changed indices and decode verification.
- [x] Test full reverse Palette order and 4096-index remapping after explicitly repacking the packed data.
- [ ] Inspect the complete current `scripts/subchunk_encoder.py` and relevant tests again before implementation.
- [ ] Implement mutation-capable layer/subchunk encoding in a separate module or separate explicit function; retain the current no-op encoder path unchanged.
- [ ] Add tests for `bits=0` transitions, exact palette counts, index bounds, malformed/unsupported palette types, and multiple storage layers.
- [ ] Run 1,555/1,555 original Subchunk no-op byte-identity regression after integration.
- [ ] Run edited Subchunk encode/decode verification, comparing every intended and untouched coordinate and exact raw NBT preservation.
- [ ] Only after encoder regression passes, adapt a copied record set; original sample DB, verified candidate map, and prior test worlds remain read-only/untouched.


## 2026-12-29 — Music Block Entity batch generation passed
- [x] Inspect the actual generated-record structure and confirm each `generated[key]` value is a list of complete NBT byte strings.
- [x] Correct the validation loop to parse each generated entity separately; retain concatenation only when forming the LevelDB value.
- [x] Verify all 8 generated Music NBT compounds are 73 bytes, have Compound root tag 0x0a, and contain the intended x/y/z/note values.
- [x] Verify all 8 destination Chunk keys (X=8..11, Z=-1..0) are unique and have no pre-existing Block Entity record.
- [x] Verify original 7 Block Entity records remain byte-for-byte unchanged: 83 original entities (43 Music + 40 unrelated).
- [x] Verify in-memory merged result: 91 entities total (51 Music + 40 unrelated), 8 newly generated Music entities; `RESULT: PASS`.
- [ ] Inspect the current source and interfaces of `subchunk_editor.py`, `test_mixed_music_blocks.py`, and `test_music_entity_batch.py` before integration; do not infer their APIs.
- [ ] Build a fresh in-memory integration harness using a copied record dictionary: apply the verified quartz foundation and mixed support/note-block edits, then merge the 8 Music NBT records.
- [ ] Independently decode the integrated Subchunks and verify every intended coordinate plus all untouched coordinates; verify every Block Entity record and preserve all original unrelated entities.
- [ ] Audit integrated record keys/counts and compare all untouched records byte-for-byte before attempting any LevelDB write.
- [ ] Only after the combined record-set tests pass, write a fresh isolated LevelDB staging database and verify every key/value after reopen; never overwrite the original DB, verified candidate map, or existing test worlds.


## 2026-12-29 — Integration interface inspection
- [x] Inventory declared functions and line counts for the editor and two existing test scripts.
- [ ] Read the exact source of the editor mutation/encoding functions, mixed-block fixture loader and test body, and Music NBT helper/generation logic.
- [ ] Refactor reusable pure helpers into import-safe modules or a new integration harness without triggering test code on import.
- [ ] Build and validate a fresh in-memory integration test; no LevelDB write until every check passes.


## 2026-12-29 — 64-Chunk batch record generation

- [x] Inspect actual 9-byte metadata key and 10-byte Subchunk key formats for template Chunk (11,0).
- [x] Confirm metadata tags 0x2b, 0x2c, 0x35, 0x3f, 0x40 and Subchunk Y=-4..0.
- [x] Build 64 new Chunk columns at X=12..43, Z=-1/0 in a separate binary record set.
- [x] Reuse the four validated lower Subchunks and metadata values; encode flat Y=0 snow surface.
- [x] Verify 256 snow-layer blocks and 3,840 air blocks in each generated surface Subchunk.
- [x] Verify original 3,296 records remain byte-for-byte unchanged.
- [x] Verify 640 added records, 3,936 total records, unique keys, strict ordering, and binary readback; user reported RESULT PASS.
- [ ] Write `work/template_64_chunk_db` with `scripts/world_writer_generic` and verify all 3,936 records after reopen.
- [ ] Clone the verified candidate into a fresh 64-Chunk test world, replace only the clone DB, audit and package.
- [ ] Import into Bedrock 1.26.51 and test representative new chunks across the full range before proceeding to the long music corridor.



## 2026-12-29 — Integration source/data inspection checkpoint
- [x] Read actual `subchunk_encoder.py` and distinguish its raw no-op encode path from mutation-capable editor encoding.
- [x] Read actual `subchunk_editor.py` mutation and packed-index encoding implementation.
- [x] Read complete Music entity batch helper/generation code; document that it covers only the original 8 chunks and must not be reused as a full-corridor builder without adaptation.
- [x] Read the mixed music block fixture; document its four-position / one-Subchunk scope.
- [x] Inspect MIDI trigger schedule root schema and sample triggers: 328 triggers, 0 merges, top-level field `triggers`.
- [x] Inspect palette inventory schema: 143 definitions, 49 unique block names; exact-match 20 target block definitions by name + states + version 18168865.
- [x] Inventory scripts and flag legacy redstone build scripts as non-authoritative for the new integrated map.
- [ ] Inspect the actual 158-record `output/template_components_v2.jsonl` and identify real reusable redstone structures.
- [ ] Design/build the independent comprehensive X-axis test corridor with all 8 required modules, including intentional air comparison slot.
- [ ] Complete in-memory integration of Subchunk edits + Music Block Entity records and full preservation/coordinate/key audits before any LevelDB write.
- [ ] Write only to a fresh staging DB after all audits; reopen and compare every Key/Value; package under a new filename.
- [ ] Import comprehensive test map into Bedrock 1.26.51 and verify pulse, retrigger, concurrency, isolation, and complete MIDI playback.
- [ ] Only after comprehensive test passes, build the formal four-lane music corridor.

