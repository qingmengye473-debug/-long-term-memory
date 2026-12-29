# DeltaMusic integration preparation checkpoint — 2026-12-29

## Scope of this update
This checkpoint records the source/data inspection completed in the current ChatGPT session. It does **not** claim that the integrated test map, redstone circuits, or final music corridor have been built or tested.

## Confirmed project state
- Original user-provided `红石样板.zip` remains the authoritative template; its original LevelDB must stay read-only.
- The 64-Chunk extension (new Chunk X=12..43, Z=-1/0) and Bedrock 1.26.51 in-game loading were already verified by the user. Do not repeat those tests.
- The separate verified baseline candidate and previous test worlds must not be overwritten.
- Current source-of-truth records are `output/template_scan_world_records.jsonl` (merged records), `output/palette_raw_inventory.json`, and the existing MIDI trigger schedule.

## Source inspection completed in this session
User supplied the actual source/output for:
1. `scripts/subchunk_encoder.py`
   - `decode_subchunk` / `decode_layer` parse version-9 Subchunks and little-endian palette NBT.
   - Its `encode_layer` / `encode_subchunk` are a no-op raw-byte reassembly path. They do not encode mutated indices or palettes.
2. `scripts/subchunk_editor.py`
   - Exposes exact NBT identity, raw NBT serialization, palette find/insert, index mutation, palette reorder/remap, bit-width selection, packed-index generation, and mutation-capable layer/Subchunk encoding.
   - Integration must decode with `subchunk_encoder.decode_subchunk` and encode edits with `subchunk_editor.encode_subchunk`; do not confuse the two same-named encode functions.
3. `scripts/test_music_entity_batch.py`
   - `patch_entity` changes only Music entity x/y/z/note fields after checking their types.
   - Existing top-level test uses 43 original Music entities + 40 unrelated entities across 7 records, then adds 8 entities for the original 8 target chunks. It verifies 91 total entities (51 Music + 40 unrelated) and preserves the 7 original records byte-for-byte.
   - This test harness only covers the 8 original chunks; it is not yet a general full-corridor entity builder. Do not import this test module directly because its test logic executes at module scope.
4. `scripts/test_mixed_music_blocks.py`
   - Loads exact block NBT definitions from `palette_raw_inventory.json` using name + states + version.
   - Edits one real Chunk (8,-1), Subchunk Y=0, at four positions; verifies all 4096 decoded block identities, unchanged non-target positions, and original raw Palette entries.
   - It is a small fixture, not a corridor-scale build script. Do not import its top-level test body directly.
5. `output/redstone_trigger_schedule_instruments.json`
   - Root fields: `timing_resolution`, `game_ticks_per_step`, `duration_seconds`, `source_event_count`, `trigger_count`, `merged_event_count`, `triggers`.
   - Values observed: resolution 0.1 s; 2 game ticks/step; duration 56.8879 s; 328 source events and 328 triggers; 0 merged events.
   - Each trigger includes step, game_tick, instrument, support_block, note_block_value, pitch, tracks, source_events, and sources. The correct array field is `triggers`, not `events`.
6. `output/palette_raw_inventory.json`
   - Root fields: `format`, `definition_count`, `definitions`.
   - 143 exact definitions, 49 unique block names. Same-name blocks can have multiple states, so matching must use name + states + version.
   - All 20 inspected target definitions had exactly one match at version 18168865: air, light_blue_wool, cherry_planks, stone_bricks, yellow_concrete_powder, sea_lantern, soul_sand, pumpkin, emerald_block, iron_block, hay_block, glowstone, waxed_copper, clay, packed_ice, bone_block, gold_block, dirt, quartz_block, noteblock.
   - Preserve non-empty states: pumpkin cardinal_direction=north; hay_block and bone_block deprecated=0,pillar_axis=y; quartz_block pillar_axis=y.
   - Air, dirt, and noteblock have inventory source counts from both template_original and repeater_test, but each has a template_original source as well.
7. `scripts/` inventory was inspected. Legacy `build_redstone_test.py` and `build_redstone_repeater_test.py` must not be treated as authoritative new build entry points; they use old data/assumptions and are not approved for direct reuse. The generic LevelDB writer remains reserved for a fresh, nonexistent staging destination after all in-memory checks pass.

## Current next action
The immediate pending read-only inspection is the actual content/structure of `output/template_components_v2.jsonl` (158 special-component records) to identify reusable redstone reference structures. No output from that command has yet been supplied in this session, so do not claim its contents are known.

## Required next engineering stage
- Design one independent comprehensive test world with modules in a single straight X-axis corridor, same orientation/elevation, clear spacing and labels, in this order:
  1. 17 actual instrument timbres + intentional air comparison position
  2. note pitch 0–24
  3. short pulse
  4. repeated retrigger
  5. four-track concurrency
  6. track isolation
  7. quartz placeholder/foundation/three-block-high side-wall geometry
  8. complete MIDI playback
- User explicitly confirmed the air comparison slot is intentional.
- Do not omit any module and do not build the final music corridor before the comprehensive test world passes in Bedrock 1.26.51.
- Build the combined test map in a separate output; do not alter the original sample DB, verified candidate map, or old test worlds.
- Before any LevelDB write, complete an in-memory integration harness combining block Subchunk edits and Block Entity records. Verify every intended coordinate, every untouched coordinate, all original Block Entity bytes, chunk ownership, key/tag structure, unique sorted keys, and all unaffected records byte-for-byte.
- Use `subchunk_encoder.decode_subchunk` for decoding and `subchunk_editor.encode_subchunk` for modified encoding. Run regression tests and edited decode/encode/decode checks.
- Only after the complete record audit passes, write to a new nonexistent staging DB using `scripts/world_writer_generic`, verify every Key/Value after reopen, package to a new filename, and test in Bedrock.
- Do not claim redstone timing/circuit behavior until actually tested in Bedrock. The comprehensive test must include pulse/retrigger/concurrency/isolation.
- The final music corridor target remains X=128..692, Z=-4..4, with four dynamically allocated parallel note lanes; Y=0 quartz foundation, Y=1 instrument support or quartz placeholder, Y=2 note blocks, Y=3 clear, and three-block-high quartz side walls. No white concrete.
- The source MIDI currently has 328 note events, 248 onset steps, 56.8879 s duration; max concurrency 4. Preserve simultaneous events and dynamically assign them across four lanes; do not permanently bind lanes to instruments.

## Safety / workflow constraints
- Termux commands should be short and step-by-step to avoid app closure.
- Read actual files before making code changes; do not infer unseen formats.
- Do not repeat already passed 64-Chunk or baseline candidate Bedrock tests.
- Do not report background progress. Report only verified results.


## 2026-12-29 — Special-component inventory distribution
User supplied the full count/state summary for all 158 records in `output/template_components_v2.jsonl`:
- noteblock 43
- redstone_wire 26, with `redstone_signal` values covering 0–15 (signal 0 appears 11 times; each value 1–15 appears once)
- unpowered_repeater 16, exactly four cardinal directions × `repeater_delay` 0–3
- piston 12 and sticky_piston 12, each covering six facing directions twice
- redstone_block 6; observer 6 (six facing directions, powered_bit=0)
- dropper 6 and dispenser 6 (six facing directions, triggered_bit=0)
- piston_arm_collision 6; sticky_piston_arm_collision 6
- tripwire_hook 4; redstone_torch 3; unlit_redstone_torch 2; unpowered_comparator 2; daylight_detector 1; daylight_detector_inverted 1.
Total = 158.

Interpretation limit: this inventory proves component types and stored states, but does not prove connectivity or operating sequence. Spatial reconstruction is still required before reusing any structure. The 43 noteblocks agree numerically with the 43 original Music block entities already parsed. The redstone dust samples provide a complete 0–15 signal-state set, and the repeater samples provide all four delays in all four cardinal directions; these are useful reference data, not yet verified circuit modules.

Next required read-only step: inspect all 158 records grouped by Y/Z and sorted X (with coordinates and states) to reconstruct spatial adjacency. Do not build from counts alone.


## 2026-12-29 — Component spatial bounds
User supplied coordinate distribution for the 158 special-component records:
- Bounds: X 0..50, Y -1..5, Z -19..4.
- By Y: -1:1, 0:111, 1:21, 2:2, 3:19, 4:2, 5:2.
- By Z: -19:4, -17:11, -15:2, -13:26, -12:1, -11:2, -9:1, -8:1, -7:12, -5:12, -4:2, -3:29, -2:2, -1:13, 1:3, 2:15, 4:22.
Spatial interpretation remains provisional: Z=-13 count 26 agrees with the 26-pitch noteblock display row; Z=-17/-19/-15 total 17 agrees with the 17 instrument sample positions. Z=-7 and -5 each have 12 components and warrant coordinate-level inspection; do not infer their exact function from counts. Next inspect component records grouped by Z, with exact coordinates, names, and states.


## 2026-12-29 — Full coordinate-level component listing reviewed
User supplied the complete coordinate/name/state listing for all 158 component records. Spatial clusters now have direct coordinate evidence:
- Note-block pitch row: Z=-13, Y=0, X=0,2,...,50 (26 blocks).
- Instrument sample rows: Z=-19 (X=0,2,4,6), Z=-17 (X=0..20 step2), Z=-15 (X=0,2), all Y=1; total 17 blocks.
- Repeater display rows: Z=-7,-5,-3,-1, X=0,2,4,6 at Y=0. Each row has cardinal_direction south,north,west,east respectively, with repeater_delay 0..3. This is a state demonstration matrix, not evidence of a connected timing circuit.
- Piston/dropper/dispenser state display rows also occupy Z=-7,-5,-3,-1, mostly Y=0, with multiple facing_direction samples. Piston orientation demonstration at X=25 and sticky piston at X=31 spans Z=-5..-1 and Y=1..5, including arm collision records and redstone blocks; requires full block-neighborhood inspection to infer its exact demonstration mechanism.
- Comparator samples at (8,0,-3) and (8,0,-1), east-facing, differing only in output_subtract_bit 0/1.
- Redstone signal strength row: Z=4,Y=0,X=2..17 has signal 15 down to 0; X=18..20 remain 0. A torch at (0,0,4), redstone block at (1,0,4), and an unlit torch at (1,1,4) are also present.
- Torch/wire/detector/observer area: Z=1 and Z=2, with wire at Z=1/2, wall torch at (1,0,2), detector at (10,0,2), inverted detector at (12,0,2), observers X=14,16,18,20,22,24 at Z=2 covering six directions, and torches at (0,1,2)/(0,3,2).
- Tripwire hooks around X=22..23 and Z=-12..-8/-7 are present; inspect their neighboring ordinary blocks before classifying the demonstration.

This coordinate listing confirms the template contains several separate teaching/display samples (pitch, instrument, repeater delay/orientation, piston orientation, signal strength, observers/detectors), not one continuous circuit. Exact connectivity still requires neighborhood reconstruction including ordinary blocks, not just the special-component JSONL. No circuit behavior has been claimed as verified.


## 2026-12-29 — Consolidated music-test map requirement and script audit

**USER REQUIREMENT — ONE MAP ONLY:** All remaining redstone/music validations must be built into one independent comprehensive Bedrock 26.51 test world, not split across multiple maps. Arrange modules in one straight X-axis test corridor, with consistent orientation and elevation, clear spacing, and labels. The user explicitly wants one importable world containing every test module.

Required modules, in order:
1. 17 actual instrument timbres plus the intentional air comparison position.
2. All note-block pitch values 0–24.
3. Short-pulse triggering.
4. Repeated retriggering under continuous/rapid operation.
5. Four-lane simultaneous concurrency.
6. Isolation between adjacent lanes (no crosstalk).
7. Quartz structure: placeholders, continuous foundation, and three-block-high side walls.
8. Full MIDI playback.

**INSPECTED — four foundational scripts (user supplied complete source):**
- `scripts/test_palette_mutation_synthetic.py`: synthetic-only checks for exact palette identity, old-index remapping after palette reorder, deduplicated palette insertion, target-only replacement, 4096-index packing/unpacking, and palette bit-width capacity boundaries. It ends with `RESULT: PASS`; this is a serialization/editor test, not an in-game instrument or redstone test.
- `scripts/test_subchunk_editor_real.py`: selects a real Subchunk layer lacking the exact quartz definition, changes one index to quartz through `subchunk_editor`, encodes/decodes, and verifies the other 4095 block identities remain unchanged. Single-position editor proof, not a map builder.
- `scripts/test_subchunk_editor_regression.py`: selects real layers covering bit widths 0–6, inserts or reuses quartz, verifies all 4096 block identities, then reverses the full palette and verifies semantic identity again. Regression coverage for palette mutation, not music behavior.
- `scripts/test_subchunk_editor_roundtrip.py`: decodes and re-encodes all 1555 original Subchunk records and requires byte-identical output; reports 1555 tested and zero failures. No-op serialization regression only.

These four tests establish useful low-level block-editing/serialization foundations. They do **not** establish timbre correctness, pitch correctness, redstone pulse/retrigger behavior, four-lane operation, isolation, or full MIDI playback. They do not build the combined test world.

**SCRIPT INVENTORY — music/redstone-related filenames reported by the user:**
`build_redstone_repeater_test.py`, `build_redstone_test.py`, `build_trigger_schedule.py`, `build_trigger_schedule_instruments.py`, `compare_sst_records_note_test.py`, `compare_sst_records_redstone_repeater_test.py`, `compare_sst_records_redstone_test.py`, `convert_sst_note_test.py`, `convert_sst_redstone_repeater_test.py`, `convert_sst_redstone_test.py`, `inspect_manifest_note_test.py`, `inspect_manifest_redstone.py`, `inspect_manifest_redstone_repeater_test.py`, `inspect_template_note_details.py`, `inspect_template_note_support.py`, `inspect_test_area.py`, `midi_parser_instruments.py`, `note_block_mapping.py`, `patch_note_test.py`, `prepare_midi_schedule_instruments.py`, `prepare_note_test.py`, `prepare_redstone_repeater_test.py`, `prepare_redstone_test.py`, `probe_note_indices.py`, `test_block_entity_roundtrip.py`, `test_cross_chunk_batch.py`, `test_mixed_music_blocks.py`, `test_music_entity_batch.py`, `verify_note_test.py`, `verify_redstone_test.py`, `verify_sst_blocks_note_test.py`, `verify_sst_blocks_redstone_repeater_test.py`, `verify_sst_blocks_redstone_test.py`, plus dedicated legacy writer sources/binaries.

**SAFETY / REUSE LIMIT:** The old `prepare_note_test.py`, `build_redstone_test.py`, and `build_redstone_repeater_test.py` are legacy flows tied to old map/record assumptions and must not be run or reused unchanged as the current comprehensive-map builder. The four editor tests above are safe evidence of low-level capability, but not build entry points. Existing `test_mixed_music_blocks.py` and `test_music_entity_batch.py` have already been source-reviewed and are small top-level test harnesses; do not import their test bodies directly.

**NEXT READ-ONLY INSPECTION:** Inspect the actual source of `inspect_template_note_support.py`, `inspect_template_note_details.py`, `probe_note_indices.py`, `patch_note_test.py`, `verify_note_test.py`, and `prepare_note_test.py` to determine whether any pitch/timbre extraction or NBT patching helpers can be safely reused. Do not execute legacy builders. After that, design one new comprehensive-map builder and one complete audit path; all modules must land in the same independent map. No comprehensive map has been generated yet, and none of the remaining in-game music tests has been completed.

The user's preferred workflow remains short, one-command-at-a-time Termux instructions. Preserve the original sample DB read-only and never overwrite the verified candidate or prior test worlds. Focus on redstone music; piston-display analysis is explicitly paused.
