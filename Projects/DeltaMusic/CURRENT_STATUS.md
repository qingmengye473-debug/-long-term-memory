# DeltaMusic Current Status

## Goal
Generate a Minecraft Bedrock 26.51 world/map that plays MIDI music through a pure-redstone construction workflow.

## Environment
- **VERIFIED** — Target game version: Minecraft Bedrock 26.51.
- **VERIFIED** — Development/testing is performed on Android using Termux.

## Confirmed redstone baseline
- **VERIFIED IN GAME BY USER** — `output/DeltaMusic_Redstone_Repeater_Test.mcworld` imports and works.
- Lever (13,0,10) → redstone wire (12,0,10)/(12,0,11) → repeaters (11,0,10)/(11,0,11) → note blocks (10,0,10)/(10,0,11).
- Repeater state `minecraft:cardinal_direction=east` outputs west in the user's Bedrock 26.51 test.
- Two note blocks at note values 4 and 16 both sound correctly when powered.
- **LIMITATION** — Sustained-power triggering only; short pulses and complete MIDI playback remain unverified.

## MIDI and schedule
- **VERIFIED** — Original MIDI: 328 events, 248 onset time steps, duration 56.8879 seconds.
- **VERIFIED** — Timing grid: 0.1 seconds / 2 game ticks per step; max simultaneous triggers: 4.
- **VERIFIED** — Track 0: 262 notes, MIDI 58–78, assigned fixed Harp mapping, base 54, support `minecraft:dirt`, note values 4–24.
- **VERIFIED** — Track 1: 66 notes, MIDI 46–66, assigned fixed Guitar mapping, base 42, support `minecraft:light_blue_wool`, note values 4–24.
- **VERIFIED** — No transposition; original pitches preserved.
- **VERIFIED BY USER** — Instrument-aware schedule: 328 events → 328 triggers, 0 merged duplicates, 248 time steps, max concurrency 4. Distribution: 192 steps with 1 trigger, 40 with 2, 8 with 3, 8 with 4. Instrument totals: Harp 262, Guitar 66.
- **LIMITATION** — Mapping and schedule generation are validated; actual Harp/Guitar timbres, pulse circuitry, and full playback remain unverified in game.

## User-provided original sample map and LevelDB decoding (2026-12-29)
- **IDENTITY — IMPORTANT USER CONFIRMATION** — The archive `红石样板.zip` currently being analyzed is the exact same map/world the user provided earlier. It is not a replacement sample, a newly generated test world, or the separate repeater test world. Always treat it as the user's original supplied sample map.
- **PRESERVATION** — Preserve the supplied original map and its existing redstone structures. Analyze it read-only; any integrated music map must be saved as a separate new world/file. Do not confuse it with `DeltaMusic_Redstone_Repeater_Test.mcworld`.
- **VERIFIED** — Original uploaded archive copied to `input/template_original.zip`; ZIP integrity passed. Extracted original world under `work/template_original/uyaqKonPSFc=/`, database at `db/`.
- **PRESERVATION** — Original extracted database is read-only. Do not open it with LevelDB tools or write to it. All parsing uses separate scan copies and Python byte readers.
- **VERIFIED — ORIGINAL DB INVENTORY** — The original `db/` contains exactly `000005.ldb` (67 KB), `000006.log` (1.1 MB), `CURRENT` (16 bytes), and `MANIFEST-000004` (93 bytes), as confirmed by the user on 2026-12-29.
- **VERIFIED** — Manual SSTable parse: 12 data blocks, 3641 records, no parse errors; key tags include 0x2f Subchunk and 0x31 Block Entity.
- **VERIFIED** — Manual WAL/log parse: 130 physical records, all CRCs valid; 98 logical WriteBatches, 737 Put operations, 103 Deletes; sequence range 3642–4481; no structural errors.
- **VERIFIED** — SST + log merge output: `output/template_scan_world_records.jsonl`; 3641 SST records + 840 log operations → 3296 live keys, including 1555 Subchunk records and 7 Block Entity records.
- **VERIFIED** — Palette extraction output: `output/template_scan_palette_blocks.jsonl`; 1555 Subchunks parsed, 47 distinct block names counted by palette entries, zero errors.
- **IMPORTANT FORMAT DETAIL** — Each merged world record contains raw LevelDB fields such as `key`, `seq`, `tag`, and hex `value`, not decoded block names. Searching it directly for a `name` field is invalid.
- **VERIFIED** — New global coordinate scan script `scripts/find_template_components_v2.py` decoded packed palette indices from all Subchunks and wrote `output/template_components_v2.jsonl`. Result: 158 matching component blocks, 0 parse errors.
- **VERIFIED** — Global component counts include 43 actual note blocks, 26 redstone wires, 16 unpowered repeaters, 12 pistons, 12 sticky pistons, 6 redstone blocks, 6 observers, 6 droppers, 6 dispensers, and other components.
- **VERIFIED** — All 16 unpowered repeater coordinates recovered. The 12 previously known coordinates match exactly; four additional repeaters are at (0,0,-7), (2,0,-7), (4,0,-7), (6,0,-7).
- **VERIFIED** — Reconstructed coordinate order per Subchunk index matches the previously used decoder: local X = i // 256, local Y = i % 16, local Z = (i // 16) % 16; world coordinates use chunk X/Z and subchunk Y.
- **VERIFIED** — All 43 note blocks were found and all 43 support-block positions directly below them were decoded successfully by `scripts/inspect_template_note_support.py`.
- **VERIFIED** — Support blocks: 26 `minecraft:dirt`; one each of `minecraft:clay`, `minecraft:air`, `minecraft:packed_ice`, `minecraft:stone_bricks`, `minecraft:bone_block`, `minecraft:yellow_concrete_powder`, `minecraft:gold_block`, `minecraft:sea_lantern`, `minecraft:soul_sand`, `minecraft:pumpkin`, `minecraft:emerald_block`, `minecraft:iron_block`, `minecraft:light_blue_wool`, `minecraft:cherry_planks`, `minecraft:hay_block`, `minecraft:glowstone`, and `minecraft:waxed_copper`.
- **VERIFIED** — Note block rows: 26 at Y=0, Z=-13, X=0..50 step 2; 4 at Y=1, Z=-19, X=0..6 step 2; 11 at Y=1, Z=-17, X=0..20 step 2; 2 at Y=1, Z=-15, X=0..2 step 2.
- **VERIFIED — BLOCK ENTITY EXTRACTION** — `scripts/inspect_template_block_entities.py` parsed all 7 tag-0x31 Block Entity records as concatenated little-endian NBT compounds: 83 total entities, including 43 `Music` entities. All 43 Music coordinates match the 43 note-block coordinates exactly.
- **VERIFIED** — The 26-note row at Y=0, Z=-13 has saved note values 0–24 across its note blocks (including repeated 21); the other 17 note blocks in rows Z=-19, -17, and -15 all have note value 0.
- **VERIFIED** — The remaining 40 Block Entities are non-Music entities (DaylightDetector, Comparator, PistonArm, Dropper, Dispenser, etc.); preserve them when cloning/editing the map.
- **NEXT** — Inspect note-block block-state palette entries and the support-block state IDs, then correlate them with the Music NBT pitch values. Do not infer instrument/timbre solely from block names.
- **NEXT** — Analyze the complete original sample-map component layout and choose a music corridor location that preserves every existing structure.
- **IMPORTANT** — Do not use the earlier invalid component scan that searched raw merged records for `name`; the valid coordinate-level result is `template_components_v2.jsonl`.

## Four-lane quartz music corridor design (selected; implementation pending)
- Four parallel trigger lanes; dynamically assign each time-step's events to available lanes. Do not permanently bind lanes to instruments.
- At a slot with a note, place its note block and corresponding instrument support block directly underneath.
- Empty slots use `minecraft:quartz_block` placeholders.
- Add one continuous quartz-block foundation layer below the complete structure for a uniform underside.
- Add a three-block-high quartz side wall along both sides of the full corridor.
- Quartz blocks are placeholders/foundation/walls only; never replace the correct instrument support block directly under an active note block.
- Build the new prototype as a separate output; never overwrite the verified repeater test world or the original user-provided sample map.
- **NOT YET BUILT OR VERIFIED** — No corridor or pulse test world has been generated yet.

## Working rules
- Final music map must use pure redstone only; no command-block/script playback.
- Redstone dust must not directly connect to note blocks; use a repeater facing the note block.
- In the tested Bedrock 26.51 palette, repeater state east physically outputs west.
- Preserve the original 56.8879-second duration.
- Do not claim full playback success until tested in Bedrock 26.51.

- **VERIFIED — COMPLETE NOTE-BLOCK DETAIL JOIN (2026-12-29)** — User ran `scripts/inspect_template_note_details.py`; all 43 note blocks, all 43 support positions, and all 43 Music NBT note values joined successfully (43/43 for each; no missing coordinates).
- **VERIFIED** — All 43 note-block palette entries are `minecraft:noteblock` with empty `states: {}`. Pitch is stored separately in the corresponding Music Block Entity NBT `note` field, not in the note-block palette states.
- **VERIFIED** — All 43 support block palette entries and states were captured. 26 supports are dirt; the other 17 are one each of clay, packed ice, bone block, gold block, air, stone bricks, yellow concrete powder, sea lantern, soul sand, pumpkin, emerald block, iron block, hay block, glowstone, waxed copper, light blue wool, and cherry planks.
- **VERIFIED** — Non-empty support states observed: bone block `deprecated=0, pillar_axis=y`; pumpkin `minecraft:cardinal_direction=north`; hay block `deprecated=0, pillar_axis=y`. All other listed supports, including dirt and light blue wool, have empty states. Preserve these exact states when cloning.
- **NEXT** — Determine actual Bedrock 26.51 instrument/timbre for the support blocks by reliable in-game tests or direct evidence. Do not infer instrument solely from block names. The sample's 43 support positions are a useful test palette; note-block states themselves carry no pitch information.

## Script review findings (2026-12-29)
- User supplied the full `~/DeltaMusic/scripts/` listing. Relevant candidates include `test_subchunk_roundtrip.py`, `decode_blocks_v3.py`, `find_template_components_v2.py`, `inspect_template_note_details.py`, and `build_redstone_repeater_test.py`.
- **INSPECTED — `test_subchunk_roundtrip.py`** — It reads `output/world_records.jsonl` (legacy data, not the current original-sample merge), filters tag 0x2f Subchunk records, decodes packed block indices, repacks them, round-trips little-endian NBT palette compounds with nbtlib, and checks byte-for-byte equality. It is a serialization round-trip check only; it does not edit blocks, add palette entries, resolve world coordinates, or handle multi-Subchunk placement.
- **REUSE LIMIT** — Do not treat its current run/source as validation of the original supplied map. If reused, change only a copied test harness to read `output/template_scan_world_records.jsonl`; never write to the original DB. The script can inform the encoder/decoder tests but is not a map builder.
- **NEXT** — Inspect `decode_blocks_v3.py`, `inspect_template_note_details.py`, and `build_redstone_repeater_test.py` before implementing a new multi-Subchunk editor.
- **NOT YET BUILT** — No comprehensive-map generator or comprehensive test world has been created.

## 2026-12-29 — Original DB inventory and builder-script inventory
- User confirmed the exact original sample database directory `work/template_original/uyaqKonPSFc=/db/` contains only `000005.ldb` (67 KB), `000006.log` (1.1 MB), `CURRENT` (16 bytes), and `MANIFEST-000004` (93 bytes). Preserve this original DB read-only; never run LevelDB readers/writers against it.
- User provided the complete `scripts/` directory listing. Relevant existing candidates include `test_subchunk_roundtrip.py`, `decode_blocks_v3.py`, `inspect_template_note_details.py`, `build_redstone_repeater_test.py`, the dedicated repeater-test writer and SST converter, plus the instrument-aware MIDI schedule scripts.
- The old repeater builder reads `output/world_records.jsonl` and only patches one fixed Subchunk; it must not be reused unchanged. The prior repeater test writer/converter use dedicated output paths and must not overwrite their validated artifacts.
- **NEXT INSPECTION** — Read and compare the existing Subchunk round-trip, block decoder, original-sample note-detail, and repeater-builder scripts before designing a multi-Subchunk/multi-chunk builder. No comprehensive-map generator has been created yet.
- **USER DESIGN CONFIRMATION** — Consolidate all remaining validation modules into one independent comprehensive test map, laid out in a straight line (preferably along X, uniform orientation/height, clear spacing and labels): 18 support-block timbres, note pitches 0–24, short pulse, continuous retrigger, four-lane concurrency, lane isolation, quartz structure, and full MIDI playback. This is a plan, not a completed build.

- **INSPECTED — `decode_blocks_v3.py` (2026-12-29)** — It reads the legacy `output/world_records.jsonl`, parses Subchunk keys and signed Subchunk Y, decodes each 4096-entry storage layer and its NBT palette, and exports selected block names with world coordinates. Its coordinate order (X fastest, then Y, then Z) matches the coordinate mapping already independently verified on the original sample.
- **REUSE LIMIT** — This is a read-only target-block exporter, not a Subchunk editor or map builder. It does not insert/remap palette entries, modify packed indices, write changed Subchunks, handle newly occupied chunks, or update Block Entity records. Its source path is legacy and must be redirected to the merged original-sample records in any copied adaptation.

- **INSPECTED — `inspect_template_note_details.py` (2026-12-29)** — It reads the current merged `template_scan_world_records.jsonl` and coordinate list from `template_components_v2.jsonl`; extracts palette name/state for each note block and its support position; parses concatenated tag-0x31 little-endian NBT compounds; indexes `id=Music` entities by x/y/z; and joins note value, note-block state, and support-block state by world coordinate.
- **REUSE LIMIT / REVIEW ITEM** — This is an inspection/join script, not a writer. It iterates all storage layers and assigns block data by coordinate without retaining the layer in the result, so before adapting it for edits we must explicitly account for Bedrock multi-layer storage and avoid accidental overwrites. It also does not validate palette indices before lookup or rewrite the Block Entity record.
- **EDITOR REQUIREMENT** — Any new note block must receive a matching Music Block Entity with correct x/y/z and note value. Moving/removing a note block requires corresponding Music NBT update/removal. Preserve all unrelated Block Entities, including the 40 non-Music entities found in the sample.

- **INSPECTED — `build_redstone_repeater_test.py` (2026-12-29)** — This is a single-Subchunk editor prototype. It reads legacy `output/world_records.jsonl` (not the current original-template merged records), hardcodes one Subchunk key, one Block Entity key, one layer, 4-bit palette indices, and fixed X/Z positions in chunk (0,0), Y=0. It reuses existing palette entries, rewrites packed indices, and appends two coordinate/pitch-patched NBT compounds.
- **DO NOT REUSE AS-IS** — It cannot handle multiple chunks/Subchunks, multiple storage layers, variable palette bit widths, palette insertion/remapping, or arbitrary world coordinates. It assumes each required block state already has exactly one palette match. It also assumes a single tag-0x31 record and blindly uses the first compound as the Music template without checking `id == Music`; it does not check for existing entities at target coordinates or deduplicate them. New editor must source `output/template_scan_world_records.jsonl`, select a confirmed Music template by ID, preserve all existing entities, and update/append Music NBT safely.
- The byte-level packing approach is useful only after generalizing the coordinate-to-index mapping, layer handling, palette width recalculation, and Block Entity record serialization. The source and output paths must remain isolated from the original sample and prior verified test worlds.

- **INSPECTED — `world_writer_redstone_repeater_test.cpp` (2026-12-29)** — Reads a custom binary stream of little-endian uint32 key/value lengths followed by raw key/value bytes; writes records to a LevelDB DB at a hardcoded isolated test path with `create_if_missing=true`, `error_if_exists=true`, and no compression; closes and reopens the DB, iterates all keys, and verifies iterator status plus record count.
- **REUSE LIMITS / HARDENING** — Count-only verification does not prove key/value equality. Add strict EOF/trailing-byte detection and reject partial length headers; verify every key/value after reopen (or compare a deterministic digest over sorted key/value pairs). A mid-run failure leaves a partial DB directory that blocks reruns because `error_if_exists=true`; use a unique fresh staging path and publish/rename only after successful validation, never delete an existing destination blindly. Check all LevelDB status results and close resources safely on every error path.
- The writer's isolated output path and refusal to overwrite are good patterns, but its current hardcoded paths and input filename are test-specific and must be parameterized for the integrated build.

- **INSPECTED — `convert_sst_redstone_repeater_test.py` (2026-12-29)** — Converts one hardcoded SST file: validates source block masked CRC32C, decompresses DataBlocks (types 0/4), recompresses DataBlocks as type 4, rebuilds the Index with recalculated block offsets, copies Metaindex bytes unmodified as an uncompressed block, writes a new Footer, and pads output to the original file length. Output is isolated from the source.
- **CRITICAL REVIEW** — The Metaindex is copied unchanged. If it contains filter or other block handles with old offsets, those references become stale after DataBlocks are relocated; inspect/parse Metaindex and either rebuild referenced blocks/handles or safely omit unsupported optional metadata with format compatibility proven. The script validates source CRCs but does not reopen and validate the output Footer, Index, every block CRC/decompression, or logical contents. It handles only one SST and does not reconcile a multi-SST Manifest. Padding between the last block and Footer also needs reader compatibility validation. The conversion must be treated as a tested compatibility workaround, not a general LevelDB SST converter.
- **NEXT VALIDATION** — Inspect Metaindex contents in the known successful scratch SST and test the converted SST with the target Bedrock/LevelDB reader; add full output round-trip checks and multi-file Manifest handling before production use. The pasted terminal output appears to join `make_block(new_index,True)` and `index_off=len(new)` on one line; confirm the actual file has a newline and is syntactically valid before reuse.

- **SCRIPT INVENTORY REVIEW (2026-12-29)** — User listed the complete `~/DeltaMusic/scripts/` directory. Existing helpers include multiple `inspect_manifest_*`, `verify_sst_blocks_*`, and `compare_sst_records_*` scripts for prior tests, plus template extraction/inspection scripts. No clearly named `.mcworld`/ZIP packaging script is present in the listing; packaging may have been manual or embedded in shell steps and must be confirmed. Next inspect `inspect_manifest_redstone_repeater_test.py` and identify root-level world metadata/packaging steps. Do not assume absence of a script proves no packaging procedure exists.

- **INSPECTED — `inspect_manifest_redstone_repeater_test.py` (2026-12-29)** — Parses LevelDB log-framed Manifest records, validates masked CRC32C, and decodes VersionEdit tags for Comparator, LogNumber, NextFileNumber, LastSequence, PrevLogNumber, CompactPointer, DeletedFile, and NewFile (level/number/size/key bounds).
- **LIMITATIONS** — It handles record types FULL (1) and FIRST (2), but not MIDDLE (3) or LAST (4); fragmented Manifest records may therefore be misparsed. Its paths are hardcoded to `work/template/db/MANIFEST-000004` and `work/compat_redstone_repeater_test/db/MANIFEST-000004`. `work/template` is an older test world, not the confirmed original sample at `work/template_original/uyaqKonPSFc=/db`; do not treat its Manifest as original-template metadata. The current original sample has `MANIFEST-000004`, but this script does not inspect it.
- **NEXT** — Run the script only to capture the old compatibility-test Manifest output if needed, then separately adapt a read-only parser to inspect the original sample Manifest and implement all four log fragment types before relying on it. Keep all source DB files read-only.

- **MANIFEST OUTPUT VERIFIED (2026-12-29)** — User ran `inspect_manifest_redstone_repeater_test.py`. Legacy `work/template/db/MANIFEST-000004`: 93 bytes, two FULL records with valid CRCs; Comparator=BytewiseComparator, LogNumber=6, PrevLogNumber=0, NextFileNumber=7, LastSequence=2798, one L0 SST #5 size 42,366 bytes. `work/compat_redstone_repeater_test/db/MANIFEST-000004`: 93 bytes, two FULL records with valid CRCs; same comparator/log/next file metadata, LastSequence=2517, one L0 SST #5 size 942,355 bytes. This confirms the scratch compatibility DB uses a single SST #5, matching the narrow SST converter's test assumptions; it does NOT imply the original sample DB is single-SST.
- Next inspect the confirmed original sample's `work/template_original/uyaqKonPSFc=/db/MANIFEST-000004` separately, read-only, before deciding how many SST files the production builder must handle.

- **ORIGINAL SAMPLE MANIFEST AND FILE INVENTORY VERIFIED (2026-12-29)** — User read the confirmed original sample Manifest and verified its referenced files. `CURRENT` (16 bytes) points to `MANIFEST-000004` (93 bytes); Manifest has BytewiseComparator, LogNumber 6, PrevLogNumber 0, NextFileNumber 7, LastSequence 3641, one Level-0 SST #5 of 68,404 bytes. `000005.ldb` exists at exactly 68,404 bytes; `000006.log` exists at 1,074,920 bytes. The manually parsed LOG has 130 physical records, all CRC-valid, 98 logical WriteBatches, 737 puts, 103 deletes, Sequence 3642–4481. Merged original SST+LOG yielded 3,296 live records. Original source DB remains read-only.
- **NEXT IMPLEMENTATION STEP** — Before coding the generalized editor, inspect the exact JSONL schema of `output/template_scan_world_records.jsonl` and confirm Subchunk key/value representation, then implement a read-only byte-for-byte baseline validator and a separate multi-layer Subchunk editing core.


## 2026-12-29 — Subchunk v9 header validation and palette-byte sampling
- **VERIFIED BY USER** — The corrected v4 read-only header inspector processed all 1,555 Subchunk records from output/template_scan_world_records.jsonl with zero parse/bounds errors.
- Confirmed v9 layout used by this sample: version byte, storage-layer count, signed Subchunk-Y byte, then each storage layer header and packed indices (if any), followed by palette count encoded as VarInt. For Y=-4, the raw prefix is 09 01 fc 02: v9, one layer, Y=-4, layer header 0x02.
- Verified distribution: Y=-4: 311 records, 1 bit, 128 packed words, palette count 2; Y=-3: 311 records, 0 bits, 0 words, palette count 10; Y=-2: 311 records, 0 bits, 0 words, palette count 10; Y=-1: 308 records with 2 bits/palette count 3, plus 3 records with 2 bits/palette count 4; Y=0: 26 records with 1 bit/count 2, 276 with 2 bits/count 3, and remaining records with widths 2–6 and palette counts 4–63.
- **IMPORTANT CORRECTION** — The earlier v3 inspector incorrectly treated the byte after the layer count as the layer header and therefore misread the signed Subchunk-Y byte. v4 correctly accounts for the signed Y byte. The v4 inspector is a header/bounds probe, not a full palette decoder or writer.
- **USER-PROVIDED BYTE SAMPLE** — For key 00000000000000002f00 (Y=0), the sample reported bits=5, palette count 28, and 2,387 bytes after the count; the first palette bytes were 00 00 00 0a 00 00 08 04 00 6e 61 6d 65.... For key 00000000000000002ffd (Y=-3), bits=0, palette count 10, 51 bytes remained; the first palette bytes were 00 00 08 04 00 6e 61 6d 65 0f 00 6d 69 6e 65 63 72 61 66 74 3a 73 74 6f 6e 65....
- **SAMPLING CAVEAT** — The user's sample loop encountered Y=0 first, then Y=-3 and stopped. These are one sample per selected Y, not an exhaustive sample of all palette entries. The sampling snippet reads the palette count as a single byte; it happened to show 28 and 10, but the general parser must use VarInt as in v4.
- **NEXT** — Implement a correct little-endian Bedrock NBT palette-entry parser, establish exact entry boundaries/count agreement for all layers, and then perform a no-op byte-for-byte round-trip against the merged scan records. Do not write to the original DB; no Subchunk editing or world generation has begun.


## 2026-12-29 — Full Subchunk block decode and coordinate cross-validation
- **VERIFIED BY USER** — `scripts/decode_template_subchunk_blocks.py` decoded all 1,555 Subchunk records from `output/template_scan_world_records.jsonl`: 0 errors, exactly 6,369,280 block positions (1,555 × 4,096).
- Actual decoded block counts include: stone 4,697,344; air 1,195,132; dirt 238,914; bedrock 79,616; grass_block 79,549; snow_layer 78,515; noteblock 43; redstone_wire 26; unpowered_repeater 16; piston 12; sticky_piston 12; quartz_block 8; plus the remaining redstone/utility components.
- **VERIFIED** — All 158 component records from `template_components_v2.jsonl` matched the full decoder's coordinate/name/state/layer records: 0 missing.
- **VERIFIED** — All 43 note-block coordinates in `template_note_details.jsonl` matched decoded `minecraft:noteblock` blocks: 0 mismatches.
- **FILTER CAVEAT** — `template_decoded_special_blocks.jsonl` intentionally excludes terrain names, including `minecraft:dirt`. It therefore cannot be used alone to validate dirt support positions; the earlier 26 reported support mismatches were false alarms caused by this export filter, not missing blocks.
- **VERIFIED BY USER — DIRT SUPPORT SPECIAL CHECK** — A dedicated read-only verifier reused the proven `take()`, `string()`, `payload()`, `root()`, and `parse_layer()` implementation from `decode_template_subchunk_blocks.py` and checked all 26 dirt supports against the full merged Subchunk records. Result: 26 targets, 26 read, 0 name mismatches, 0 parse errors; PASS.
- Together with the earlier complete note-detail join, all 43 note blocks, all 43 Music NBT coordinates/pitches, and all 43 support positions are accounted for. The 26 dirt positions are explicitly confirmed.
- **NEXT — CURRENT ACTIVE TASK** — Implement a no-op byte-for-byte Subchunk round-trip validator for all 1,555 Subchunk values in `output/template_scan_world_records.jsonl`: decode each v9 storage layer, preserve exact palette NBT bytes and packed-index semantics, re-encode without changes, and compare output bytes with the original value. Target: 1,555/1,555 exact matches, zero errors.
- **PRESERVATION** — The original sample DB remains read-only. Work only on merged JSONL scan records and isolated scratch/output paths. Do not overwrite the original sample, `DeltaMusic_Redstone_Repeater_Test.mcworld`, or any validated artifact.


## 2026-12-29 — Block Entity byte-for-byte round-trip passed
- **VERIFIED** — User ran `scripts/test_block_entity_roundtrip.py` against `output/template_scan_world_records.jsonl`.
- The seven tag-0x31 records have 9-byte keys (not 10-byte keys); the test filter was corrected accordingly.
- **PASS** — 7/7 Block Entity records parsed; 83 concatenated little-endian NBT entities found, including 43 `Music` entities.
- **PASS** — All 8,953 value bytes were reserialized and compared byte-for-byte; failures = 0.
- Combined with the earlier Subchunk result, all 1,555 Subchunk values and all 7 Block Entity values now pass exact no-op round-trip validation.
- **VERIFIED** — Full merged-record audit: 3,296 records, 3,296 unique keys, zero anomalies; content SHA-256: `ccab08583b78529bccc36abe15e3dc7e8b1a012658e205035f8e58f41b6a9250`.
- **NEXT** — Begin an isolated LevelDB writer/reopen test using the 3,296 merged records. Verify exact key/value equality after reopening, strict input EOF/framing, and safe staging/output isolation. Do not touch the original sample DB or overwrite existing test worlds.

## 2026-12-29 — Independent LevelDB rebuild and SST physical-integrity verification
- **VERIFIED BY USER** — Exported the 3,296 merged live records from `output/template_scan_world_records.jsonl` to an isolated binary input stream (`work/template_leveldb_records.bin`): 3,296 unique keys, 1,265,955 bytes. Input keys were confirmed to be in LevelDB bytewise order with zero adjacent inversions.
- **VERIFIED BY USER** — A dedicated C++ LevelDB 1.23 writer created the new database at `work/template_leveldb_roundtrip/db/`, refusing to overwrite an existing DB. It wrote 3,296 records, closed and reopened the DB, then compared every key and value byte-for-byte: 3,296/3,296 passed.
- **VERIFIED — MANIFEST** — `MANIFEST-000004` is 93 bytes with two log records; both masked CRC32C checks passed. Decoded VersionEdit: Comparator `leveldb.BytewiseComparator`, LogNumber=6, PrevLogNumber=0, NextFileNumber=7, LastSequence=3296, NewFile level 0 / number 5 / size 1,264,034 bytes. The registered SST size matches the actual `000005.ldb` size exactly.
- **VERIFIED — SST FOOTER** — SST size 1,264,034 bytes; Footer Magic `57fb808b247547db` is correct. Footer Metaindex handle is offset 1,256,489 / size 8; Index handle is offset 1,256,502 / size 7,479. Both handles end within the data region, and the Index block ends exactly at the Footer start.
- **VERIFIED — SST BLOCK CRCs** — Metaindex and Index blocks passed masked CRC32C. Index yielded 254 DataBlock handles; all 254 blocks passed CRC32C. All 256 checked blocks (Metaindex + Index + 254 DataBlocks) use compression type 0 (uncompressed). No CRC failures or out-of-range block handles were reported.
- **SCOPE LIMIT — IMPORTANT** — These checks establish exact logical record round-trip through the independent LevelDB writer and physical SST block checksum/bounds integrity. They do not yet prove that Minecraft Bedrock's native reader accepts this rebuilt DB, that every Index key separator/entry is semantically correct, or that a packaged `.mcworld` imports successfully.
- **PRESERVATION** — The rebuilt DB is isolated under `work/template_leveldb_roundtrip/db/`. The exact user-provided original sample DB remains strictly read-only and untouched. The earlier verified repeater-test world remains separate.
- **NEXT** — Validate Index entry/restart-array structure and its complete one-to-one coverage of all 254 data blocks; parse each DataBlock's internal entries and reconcile total records/order/bounds with the 3,296 source key/value records. Then proceed to a separate `.mcworld` package and Bedrock 26.51 import test.


## 2026-12-29 — SST internal entry and index verification complete
- **VERIFIED** — Dedicated read-only verifier: scripts/verify_template_sst_entries.py; input SST work/template_leveldb_roundtrip/db/000005.ldb; source records output/template_scan_world_records.jsonl.
- **VERIFIED** — Parsed 254 Index entries, each pointing to one unique DataBlock; all 254 DataBlocks were parsed successfully. Metaindex is a valid empty Block (zero entries).
- **VERIFIED** — Physical DataBlocks are contiguous from file offset 0 through the Metaindex boundary, with no gaps or overlaps.
- **VERIFIED** — Restart arrays and entry boundaries passed validation; Index separator keys satisfy the checked relation to each DataBlock's maximum key and the next block's first key.
- **VERIFIED** — All 3,296 SST entries were parsed as LevelDB Internal Keys: original user key plus the 8-byte sequence/type trailer. Every Value Type is 1; sequence numbers strictly increase from 1 through 3,296.
- **VERIFIED** — All 3,296 user keys and values match the source JSONL byte-for-byte; final sequence 3,296 agrees with MANIFEST LastSequence.
- **CURRENT LIMITATION** — These checks establish internal consistency of the rebuilt generic LevelDB SST, not native Minecraft Bedrock acceptance or successful .mcworld import.
- **NEXT** — Inspect original sample world-root metadata and packaging requirements. Build only in a separate copy using the verified rebuilt DB; preserve the exact original sample archive and DB read-only.


## 2026-12-29 — Comprehensive corridor site inspection and verified schedule schema
- **USER CONFIRMED — PROCESS RULE** — Do not guess file structures, JSON field names, script arguments, coordinate layouts, or format details. Inspect the actual file/script/output first, then write commands against the observed structure. Clearly separate verified facts from assumptions; use read-only probes when uncertain.
- **VERIFIED — SCHEDULE JSON SCHEMA** — `output/redstone_trigger_schedule_instruments.json` is a top-level object with fields `timing_resolution`, `game_ticks_per_step`, `duration_seconds`, `source_event_count`, `trigger_count`, `merged_event_count`, and `triggers`. The event list is `data["triggers"]`, not `data["events"]`. It contains 328 entries. Each trigger includes `step`, `game_tick`, `instrument`, `support_block`, `note_block_value`, `pitch`, `tracks`, `source_events`, and `sources`. The earlier empty-event result came from guessing the wrong field and did not indicate a broken schedule.
- **VERIFIED — SCHEDULE METADATA** — Timing resolution 0.1 seconds; 2 game ticks per step; duration 56.8879 seconds; source event count 328; trigger count 328; merged event count 0.
- **VERIFIED — SAMPLE WORLD EXTENTS** — Original sample contains 311 chunks, chunk X -9..11 and Z -10..8, with Subchunk Y -4..0. All 1,555 Subchunks parsed successfully. Palette storage-layer bit-width histogram: 0:622, 1:337, 2:588, 3:3, 4:2, 5:1, 6:2.
- **VERIFIED — EASTERN CORRIDOR AREA** — The inspected existing chunks X=8..11 contain no entries in `template_components_v2.jsonl` (no previously identified special redstone components there). This does not mean the terrain is empty.
- **VERIFIED — FLAT TERRAIN** — In the inspected eastern area, Y=-4 bedrock, Y=-3..-1 stone, Y=0 grass block with snow layer on most positions, and Y>=1 air. For the tested rectangle X=128..191, Z=-4..4, Subchunk Y=0..5 records were present (8/8 relevant chunk/Subchunk-Y combinations in the check); Y=0 had 561 snow-layer and 15 air positions across 576 positions; Y=1..5 were all air. This is consistent with the user's superflat sample world.
- **PLANNING ONLY — NOT BUILT** — A straight X-axis corridor in the eastern area was discussed, but its final length and exact coordinates are not yet approved. Do not start editing or assume the 64-block proposal is sufficient for the full 56.8879-second MIDI. The complete MIDI module needs a length derived from the actual trigger schedule's minimum/maximum `step` values, using `data["triggers"]`.
- **PRESERVATION** — Original sample DB, verified Bedrock candidate, and all earlier test worlds remain read-only/untouched. All next editing must use a new isolated copy and generalized multi-chunk/multi-Subchunk logic.


## 2026-12-29：支撑方块状态核验
- 原始样板43个音符盒支撑位置全部成功读取，缺失0，PASS。
- 唯一支撑方块类型18种：有效非空气方块17种，其中 dirt 26个，另16种各1个；另有1个 air 支撑位置，不计入有效音色。
- 已确认特殊状态：bone_block `{deprecated:0,pillar_axis:"y"}`；hay_block `{deprecated:0,pillar_axis:"y"}`；pumpkin `{minecraft:cardinal_direction:"north"}`；其余已列支撑块状态为空字典。
- 该结果可作为新地图Palette方块定义参考；实际音色仍需Bedrock实机试听确认。

## 2026-12-29 — Palette definitions cross-checked against the verified repeater test
- **VERIFIED — ORIGINAL SAMPLE PALETTE** — The user's read-only scan of the original sample palette found reusable entries for quartz block (pillar_axis=y), note block (empty states), redstone block, redstone torches, unlit redstone torch, comparator variants, observer variants, piston/sticky-piston directions, dirt, light-blue wool, bone block, hay block, and pumpkin. Original sample redstone-wire entries cover signal strengths 0–15. Original sample unpowered repeater entries include delays 0–3 for cardinal directions east, north, and south, plus west delays 0–3.
- **VERIFIED — REPEATER TEST PALETTE** — The user extracted actual entries from output/world_records_redstone_repeater_test.jsonl, the separate Bedrock 26.51 in-game-verified repeater test: minecraft:lever with lever_direction=up_east_west and open_bit=0/1; minecraft:powered_repeater with cardinal direction south and delays 0/1/2, plus east delay 0; minecraft:unpowered_repeater east delay 0; minecraft:noteblock with empty states; and minecraft:redstone_wire signal 0, 14, and 15.
- **SOURCE / VALIDATION LABELS REQUIRED** — Keep each palette entry's provenance (template_original or repeater_test) in the generated definition inventory. The repeater test map is known to work in Bedrock 26.51, but that does not mean every extracted state combination has been individually tested. Do not claim unobserved combinations exist or are valid; mark missing combinations as unavailable/unverified rather than synthesizing them.
- **NEXT** — Build a merged, deduplicated, source-tagged block-state definition inventory from the two observed palettes. Then create isolated unit tests for the generalized Subchunk editor; do not modify the original DB, candidate world, or prior test worlds.


## 2026-12-29 — Record-key classification and Palette provenance
- **VERIFIED** — Both `output/template_scan_world_records.jsonl` and `output/world_records_redstone_repeater_test.jsonl` use JSON fields `key`, `seq`, `tag`, and `value`; `key` and `value` are hex strings.
- **VERIFIED** — Original merged records: key-length/tag-suffix groups include 10-byte Subchunk keys ending in 0x00 and 0xfc–0xff (311 records per listed suffix); 9-byte Block Entity keys ending 0x31 (7 records); plus other world metadata, 12-byte digp records, and additional key families. Do not classify records by key length alone; decode the actual key/tag format.
- **VERIFIED** — Repeater-test record set has corresponding 10-byte Subchunk groups with 233 records per listed suffix and 2 Block Entity records ending 0x31, plus additional metadata/actor-prefix records. It is a separate test world, not a complete clone of the original sample.
- **RULE** — Palette inventory extraction must filter true Subchunk records using the confirmed Bedrock key/tag structure and preserve each source separately; never merge all records indiscriminately.
- **NEXT** — Build a read-only, provenance-aware Palette inventory merger; then test generalized Subchunk editing only on synthetic isolated fixtures.


## 2026-12-29 — Confirmed Bedrock record tag census
- **VERIFIED** — JSONL records expose `tag` as well as `key`, `seq`, and `value`; the previous key-family census is now grounded by actual tags.
- Original sample: Subchunk records are tag 47 (0x2f), 10-byte keys, 311 records for each of suffixes 0x00, 0xfc, 0xfd, 0xfe, 0xff = 1555 total. Block Entity records are tag 49 (0x31), 9-byte keys = 7 records.
- Repeater test: Subchunk records are tag 47, 10-byte keys, 233 per listed suffix = 1165 total. Block Entity records are tag 49, 9-byte keys = 2 records.
- Other records have distinct tags and must not enter Subchunk Palette parsing. Use tag==47 plus 10-byte key as the initial Subchunk filter, then validate key structure and decode payload.


## 2026-12-29 — Music Block Entity identity and NBT clone preparation
- **VERIFIED** — Re-parsed all 7 original-sample tag-0x31 Block Entity records from `output/template_scan_world_records.jsonl` using the already validated little-endian NBT root parser; 83 concatenated entities were parsed successfully.
- **VERIFIED ENTITY-ID DISTRIBUTION** — `Music`: 43; `DaylightDetector`: 2; `Comparator`: 2; `PistonArm`: 24; `Dropper`: 6; `Dispenser`: 6.
- **VERIFIED MUSIC NBT SCHEMA** — Music entities have top-level fields `BlockEntityVersion`, `id`, `note`, `x`, `y`, `z`; `id` is the string `"Music"`. Example decoded entity: `{'BlockEntityVersion': 0, 'id': 'Music', 'note': 0, 'x': 10, 'y': 1, 'z': -17}`.
- **CORRECTION** — A prior probe checked `obj.get("Music")` and returned None because Music is the value of the `id` field, not a top-level field. This was a query mistake; it does not contradict the 43 confirmed Music entities or their coordinate match with the 43 note blocks.
- **NEXT — NOT YET TESTED** — Extract the raw byte span of one actual `id == "Music"` compound from the merged records, clone it, patch only `note/x/y/z`, then parse the clone and verify field types/values and byte preservation of all untouched fields. Do this in memory or an isolated output only; do not open or modify the original sample DB.
- **NEXT** — After the raw-clone test passes, generalize Block Entity serialization across all affected chunks, preserving all unrelated entities and avoiding duplicate Music entities at target coordinates.

## 2026-12-29 — Music NBT clone, target-chunk, and corridor terrain verification
- **VERIFIED** — All seven original tag-0x31 Block Entity records were scanned as concatenated little-endian NBT compounds: 83 entities total. IDs: Music 43, DaylightDetector 2, Comparator 2, PistonArm 24, Dropper 6, Dispenser 6.
- **VERIFIED** — Music entity schema is `BlockEntityVersion`, `id`, `note`, `x`, `y`, `z`; `Music` is the value of `id`. A Music compound is 73 bytes. Cloning one compound and patching x/y/z/note produced the expected values; exactly 7 bytes changed, zero non-target bytes changed, and length remained 73 bytes.
- **VERIFIED** — Original Block Entity records map to seven chunks; all 83 entity coordinates match their record chunk. Each record contains concatenated entities for one chunk.
- **VERIFIED** — Target corridor Chunk X=8..11, Z=-1..0 has no existing tag-0x31 records (8/8 absent). An in-memory simulation generated eight unique keys using `struct.pack("<iiB", cx, cz, 0x31)`; no collision with original keys, each contained a valid cloned Music NBT. No DB was written.
- **VERIFIED** — Target Subchunks at Y=0 all have one storage layer and palette_type=0. Seven use bits=2 and palette count 3; Chunk(10,-1) uses bits=1 and palette count 2. Palette entries distinguish snow_layer height=0 and height=1; same block name with different states must remain distinct.
- **VERIFIED TERRAIN** — In X=128..191, Z=-4..4: Y=-1 is 576 grass_block; Y=0 is 490 snow_layer height=0, 71 snow_layer height=1, 15 air. Planned layout: quartz foundation Y=0 replacing only existing Y=0 snow/air; support/placeholder Y=1; note block Y=2; clearance Y=3. Preserve grass_block at Y=-1.
- **NOT IMPLEMENTED** — `parse_layer` only decodes indices/palette and does not encode edits or expand palettes. Existing no-op roundtrip test does not implement palette insertion/bit-width growth. Existing template LevelDB writer is hardcoded to 3296 records and must be generalized safely before new keys are written.
- **NEXT** — Build an isolated synthetic Subchunk encoder test; retain exact block states, raw NBT palette encoding or byte-identical serialization, repack indices correctly, support palette growth and bit-width boundaries, and preserve additional storage layers. Keep original sample DB, verified candidate map, and previous test worlds immutable.


## 2026-12-29 — Palette raw inventory and Subchunk encoder preparation
- **VERIFIED** — Corrected `scripts/extract_palette_raw_inventory.py` to handle bits=0 correctly: when bits=0, palette count is implicitly 1 and no four-byte count field follows. The corrected script completed with `RESULT: PASS`: original sample 1,555 Subchunks/1,555 Layers; separate repeater test 1,165 Subchunks/1,165 Layers; 143 unique definitions; output `output/palette_raw_inventory.json`.
- **VERIFIED INVENTORY SCHEMA** — Top-level fields are `format`, `definition_count`, `definitions`. Each definition has `name`, `states`, `version`, `raw_nbt_hex`, `sources`. There are 143 definitions. Use exact identity `(name, states, version)`; retain raw NBT bytes from `raw_nbt_hex` instead of assuming reserialization is byte-identical.
- **VERIFIED REQUIRED DEFINITIONS** — `minecraft:quartz_block` exists with state `pillar_axis=y`; `minecraft:noteblock`, `minecraft:dirt`, and `minecraft:light_blue_wool` exist with empty states. All observed definitions are version 18168865. Redstone definitions also include 16 redstone_wire signal states, 16 unpowered repeater variants, 4 powered repeater variants, and 2 lever variants; provenance remains attached and must not be mistaken for in-game validation of every variant.
- **INSPECTED — `decode_template_subchunk_blocks.py`** — Functions: `take`, `string`, `payload`, `root`, `parse_layer`. It decodes v9 storage layers, 4096 indices, and little-endian NBT palettes; supports bits=0 and ordinary palette_type=0; explicitly rejects runtime palette_type=1. It returns parsed palette dictionaries, not raw NBT byte spans.
- **INSPECTED — `test_subchunk_roundtrip.py`** — Re-packs packed indices and uses nbtlib to parse/write little-endian palette compounds. Existing no-op roundtrip was previously verified across 1,555 original Subchunks with byte-for-byte equality. This does not validate edits, Palette insertion, width growth, or preservation of arbitrary raw NBT variants during new serialization.
- **INSPECTED — `build_redstone_repeater_test.py`** — A dedicated prototype only: legacy input `output/world_records.jsonl`, one hardcoded Subchunk key, one layer, fixed 4-bit palette, local Y=0 coordinates, existing Palette lookup only, plus two appended Music NBT compounds. It is not suitable unchanged for the original map or corridor.
- **VERIFIED COORDINATE RELATION** — General packed index formula is `i = lx*256 + lz*16 + ly`; the old builder's `i=x*256+z*16` is the local-Y=0 special case. World coordinates use chunk X/Z and signed Subchunk Y.
- **NEXT** — Implement a new independent general Subchunk encoder/editor. First test no-op byte identity, then block replacement, Palette insertion, bit-width growth, 4096-index roundtrip, and multiple storage layers on isolated synthetic data. Preserve original Palette NBT bytes where possible. Do not modify the original DB, overwrite the verified candidate, or overwrite prior test worlds.

## 2026-12-29 — General Subchunk encoder no-op roundtrip passed
- **VERIFIED** — New independent encoder module: `scripts/subchunk_encoder.py`.
- **VERIFIED** — Test harness: `scripts/test_subchunk_encoder_roundtrip.py`, reading `output/template_scan_world_records.jsonl`.
- **VERIFIED BY USER** — Full test: 1,555 Subchunk records tested, 0 failures, exact byte-for-byte equality for every decoded/re-encoded value; `RESULT: PASS`.
- **CORRECTION** — Subchunk tag byte 0x2f is the penultimate byte of the 10-byte key (e.g. key suffix `2f00`), not the final byte. An initial incorrect filter yielded 0 tests; corrected filter produced the verified 1,555/1,555 result.
- **SCOPE LIMIT** — This only validates no-op decode/encode. Palette insertion, block-index editing/remapping, bit-width growth, synthetic edit correctness, and multi-layer mutation tests are not yet validated.
- **NEXT** — Build isolated synthetic tests for palette insertion/remapping and packed-index bit-width growth, including bits=0 and width boundaries. Do not edit world records until those pass; preserve original DB and all verified worlds.


## 2026-12-29 — Palette encoder source review
- [x] Inspect actual `scripts/subchunk_encoder.py` after the 1,555/1,555 no-op roundtrip pass.
- [x] Confirm current decoder retains raw header, packed bytes, count bytes, raw Palette NBT entries, decoded indices, parsed Palette objects, and Subchunk prefix/layer structure.
- [x] Confirm current encoder is intentionally no-op only: `encode_layer` concatenates the preserved raw byte segments; no Palette insertion, index mutation, or bit-width growth is implemented yet.
- [ ] Before mutation support, validate the encoder's exact Palette NBT identity representation and ensure raw NBT preservation for newly added entries.
- [ ] Implement mutation in a separate layer function: exact `(name, states, version)` lookup/insertion, index remapping, and packed-width recalculation; do not alter no-op behavior.
- [ ] Add isolated synthetic tests for palette sizes around packing-width boundaries, bits=0, all 4096 indices, and multi-layer Subchunks. Do not write to any world DB until these pass.


## 2026-12-29 — Palette identity and packed-width validation
- **VERIFIED BY USER** — Actual nbtlib.File Palette entry root fields are name (String), states (Compound), and version (Int). Example: minecraft:snow_layer, states {covered_bit: Byte(0), height: Int(0)}, version 18168865; raw NBT entry length 85 bytes.
- **VERIFIED** — Exact identity (name, states, version) distinguishes the two snow_layer height states and retains quartz_block state pillar_axis=y. A scan of the 1,555 original Subchunks found 137 unique exact definitions.
- **VERIFIED BY USER** — Original storage-layer bit-width distribution: bits 0:622, 1:337, 2:588, 3:3, 4:2, 5:1, 6:2. Palette-size distribution: (0,1):622; (1,2):337; (2,3):584; (2,4):4; (3,5):1; (3,7):2; (4,13):1; (4,15):1; (5,28):1; (6,48):1; (6,63):1.
- **VERIFIED BY USER** — Independent in-memory packed-index tests for bit widths 1–6 passed random 4096-index roundtrips and boundary patterns (all-zero, all-maximum, alternating, and first/last positions).
- **VERIFIED BY USER** — Capacity audit across original Subchunks found zero Palette-count capacity violations and no records flagged as obviously over-wide by the audit.
- **DESIGN RULE, NOT YET IMPLEMENTED** — For a new Palette count N, candidate width is 0 when N=1, otherwise ceil(log2(N)); preserve the existing width when it still fits, and grow only when required. This rule still needs synthetic mutation/Bedrock compatibility validation.
- **NEXT** — Start an independent in-memory synthetic Palette insertion/remapping test covering counts around width boundaries. Do not modify the no-op encoder path, original map/database, verified candidate map, or prior test worlds until synthetic tests pass.
 

## 2026-12-29 — Palette mutation proof-of-concept validation
- **VERIFIED** — Exact Palette identity is `(name, states, version)`; real original-sample scan found 137 unique definitions. `snow_layer` height=0/1 remain distinct; `quartz_block` retains `pillar_axis=y`.
- **VERIFIED** — Original 1,555-layer bit-width distribution: bits 0:622, 1:337, 2:588, 3:3, 4:2, 5:1, 6:2. No Palette capacity violations.
- **VERIFIED** — In-memory pack/unpack for 4096 indices passed random and boundary-pattern tests for widths 1–6.
- **VERIFIED** — Synthetic Palette insertion, exact deduplication, remapping, target-only replacement, width selection, and pack/unpack across Palette counts 1–65 passed.
- **VERIFIED** — Real `nbtlib.File` deep-copy and little-endian serialize/parse passed. A real 85-byte Palette entry reserialized byte-identically; a new `minecraft:quartz_block` entry (`pillar_axis=y`, version 18168865) serialized to 76 bytes and reparsed correctly.
- **VERIFIED — REAL SUBCHUNK IN-MEMORY EDIT** — A real 1-bit/2-entry layer was extended to 2-bit/3 entries using an existing real `snow_layer` definition. Index 0 changed; other 4095 indices, old raw NBT entries, and other storage layers were preserved; encode/decode verification passed.
- **VERIFIED — MULTI-WIDTH GROWTH** — 2→3 bits (3→5 entries), 3→4 (7→9), 4→5 (15→17), and 5→6 (28→33) passed with multiple changed positions including boundaries; unchanged indices and old raw NBT entries were preserved.
- **VERIFIED — PALETTE REORDER** — Full reverse-order Palette permutation plus 4096-index remapping and repacking passed; block identity at every index remained semantically unchanged and raw NBT entries were preserved.
- **IMPORTANT LIMITATION** — `scripts/subchunk_encoder.py` is still the original no-op encoder: `encode_layer` concatenates preserved raw bytes and does not repack modified indices. Mutation logic has only been demonstrated in separate in-memory test code; it has NOT yet been integrated into the production encoder.
- **NEXT** — Inspect current complete `subchunk_encoder.py` and related tests, then implement mutation support in a separate module or explicitly preserved new path. Keep no-op encoding unchanged. Run all 1,555 original Subchunks through no-op regression and edited fixtures through decode/encode/decode verification. Do not touch original LevelDB or world files.


## 2026-12-29 — Music Block Entity batch generation validated
- **VERIFIED BY USER** — Fixed `scripts/test_music_entity_batch.py` validation loop: `generated[key]` is a list of complete NBT byte strings, so each entity must be parsed individually; the merged LevelDB value is separately formed with `b"".join(entities)`.
- **VERIFIED BY USER** — Original 7 Block Entity records remain byte-for-byte unchanged: 83 entities total (43 Music + 40 unrelated entities).
- **VERIFIED BY USER** — Generated 8 new Music entities, one for each target Chunk in X=8..11, Z=-1..0. Each entity is 73 bytes, starts with little-endian Compound root tag 0x0a, and its x/y/z/note fields and Chunk ownership passed validation.
- **VERIFIED BY USER** — Final in-memory merged count: 91 entities (51 Music + 40 unrelated); 8 target chunks; original records preserved; `RESULT: PASS`.
- **SCOPE LIMIT** — This test validates NBT cloning, patching, grouping, and in-memory record merge only. It does not yet combine edited Subchunks with Block Entity records in a full copied world, write a LevelDB database, package a map, or test the generated entities in Bedrock.
- **NEXT** — Inspect the actual current editor/test scripts and define an isolated integration harness that applies the verified Y=0 quartz foundation and Y=1/Y=2 mixed music blocks to a copied record set, then merges the 8 Music records. Validate intended and untouched block coordinates, all Block Entity records, and record counts before any LevelDB write. Never modify the original DB or overwrite the verified candidate map.


## 2026-12-29 — Integration interface inventory
- **VERIFIED BY USER OUTPUT** — `scripts/subchunk_editor.py` is 196 lines and exposes: `_tag_identity`, `identity`, `serialize_entry`, `find_or_insert`, `set_block`, `reorder_palette`, `choose_bits`, `pack_indices`, `encode_layer`, and `encode_subchunk`.
- **VERIFIED BY USER OUTPUT** — `scripts/test_mixed_music_blocks.py` is 130 lines and exposes only the top-level function `load_block`; its test logic is not exposed as a reusable function.
- **VERIFIED BY USER OUTPUT** — `scripts/test_music_entity_batch.py` is 176 lines and exposes `nbt_string`, `skip`, `entity_end`, `patch_entity`, and `parse_entity`; the batch-generation logic remains top-level.
- **NEXT** — Read the exact relevant source sections before designing the integration harness. Do not import either test script directly because its top-level test logic may execute. Keep the next stage in-memory and isolated.


## 2026-12-29 — 64-Chunk batch record generation passed

- **VERIFIED BY USER OUTPUT** — New script: `scripts/build_64_chunk_records.py`; output: `work/template_64_chunk_records.bin`.
- **VERIFIED** — Original merged JSONL and `work/template_leveldb_records.bin` cross-check exactly: 3,296 records.
- **VERIFIED** — Template Chunk (11,0) contains exactly 10 records: metadata tags `0x2b`, `0x2c`, `0x35`, `0x3f`, `0x40` (9-byte keys), plus five Subchunks `0x2f` at signed Y=-4,-3,-2,-1,0 (10-byte keys).
- **VERIFIED** — New target range is Chunk X=12..43 and Z=-1/0: 64 previously absent Chunk columns, 640 new records (10 per Chunk).
- **VERIFIED** — Each new Chunk reuses the four validated lower Subchunks Y=-4..-1 and metadata values from template Chunk (11,0). Y=0 is encoded as a flat snow surface: 256 snow_layer height=0 blocks at local Y=0 and 3,840 air blocks at Y=1..15.
- **VERIFIED** — New surface encode/decode audit passed; original 3,296 records are preserved byte-for-byte; final records are unique and strictly sorted.
- **VERIFIED BY USER OUTPUT** — Final total 3,936 records; output file size 1,518,627 bytes; `RESULT: PASS`.
- **SCOPE LIMIT** — This is only a verified sorted binary record set. The new LevelDB database, copied world package, and Bedrock 1.26.51 loading of all 64 new Chunks have NOT yet been tested.
- **NEXT** — Use `scripts/world_writer_generic work/template_64_chunk_records.bin work/template_64_chunk_db` (only after confirming the destination does not exist); validate its full Key/Value reopen comparison. Then clone `work/template_bedrock_candidate` into a fresh `work/template_64_chunk_test`, replace only that clone's DB, audit and package to `work/output/DeltaMusic_64_Chunk_Test.mcworld`. Never modify the original sample DB, verified candidate, single-chunk test, or prior packages.



## 2026-12-29 — Latest session: source/data inspection checkpoint

See `INTEGRATION_PREPARATION_2026-12-29.md` for the full record. User supplied actual source/output confirming: (1) `subchunk_encoder.encode_subchunk` is raw no-op reassembly, while edits must use `subchunk_editor.encode_subchunk`; (2) Music entity test preserves 7 original records and adds 8 Music entities only for the original 8 chunks, so it is not a full-corridor builder; (3) mixed-block test covers only four positions in one real Subchunk; (4) MIDI schedule has 328 triggers, 0 merges, and uses root field `triggers`; (5) palette inventory contains 143 definitions / 49 names, and the 20 inspected target blocks each have one exact state/version match. No files or maps were modified in the user's Termux session during these inspections. Comprehensive test map and redstone pulse/retrigger/concurrency/isolation behavior remain unbuilt/unverified. Next action: inspect the 158-record `output/template_components_v2.jsonl` output (still pending user execution).


## Adaptive MIDI engine update — 2026-12-30

- First full-fidelity analyzer is committed and passed the user's Termux run. See `ADAPTIVE_ENGINE_SOURCE_AUDIT_2026-12-30.md`.
- Second read-only capability/lane planner is committed at `scripts/midi_capability_planner.py` (blob `058a7006332eccef4d310284777af7519befa50d`); user-side execution pending.
- For the active 2,589-note MIDI, catalogued pitched note-block instruments cover 2,584 notes exactly across MIDI 30..102; five notes (25×2, 27×1, 29×2) are below the catalogued range. Harp-only range covers 1,485 notes.
- 0.1-second grid has maximum six events per step; a balanced six-lane mathematical allocation is possible with 431/432 events per lane and at least one step between events on each lane.
- Six-lane physical fanout, long-chain timing accuracy, pitch/timbre policy, and handling of the five low notes remain unverified. Do not generate the final schedule/world yet.

## 2026-12-31 — Native crash and chunk-boundary tracing checkpoint

- **Crash remains unresolved:** Bedrock 1.26.51 repeatedly exits at loading progress 5.9/23 with native SIGSEGV (status 11). No Minecraft-specific tombstone/native stack was recovered. Do not infer that 5.9/23 identifies a particular chunk or file.
- **No-foundation candidate still crashes:** work/music_song_no_foundation_records.bin is 5,355 records / 2,559,337 bytes; SHA-256 00998b9d39d14e361630fffc3063f358855da7c69dc040cd908ec474d7e8c42bf. The packaged no-foundation world also crashes at the same progress. Do not overwrite production artifacts.
- **Center Chunk (0,-1) was deeply validated:** five SubChunks at Y=-4..0; 39 Block Entities (25 Music, 12 PistonArm, 2 Comparator); all 25 Music entities match 25 note-block blocks one-to-one. Its edge scan found 23 redstone/mechanical blocks.
- **Six cross-boundary adjacencies at Y=3 were confirmed:** west-side neighbor repeaters at (-1,3,-13), (-1,3,-9), (-1,3,-5) adjoin center redstone_lamp/noteblock/redstone_lamp at X=0. East-side center repeaters at (15,3,-13), (15,3,-9), (15,3,-5) adjoin note_block/note_block/redstone_lamp at X=16. All six repeaters have cardinal_direction=east; delays west 1,3,1 and east 1,2,0. Adjacency alone does not prove signal direction/dependency.
- **Neighbor chunks are not empty terrain:** (-1,-1) has 5 SubChunks, no Block Entity records, 16,731 non-air blocks including quartz 34, repeaters 24, note blocks 14, lamps 10. (1,-1) has 5 SubChunks, no Block Entity records, 16,746 non-air blocks including quartz 36, repeaters 24, note blocks 22, lamps 10, droppers 6, dispensers 6, pistons 6, piston-arm collision 5, sticky pistons 5, redstone blocks 4, tripwire hooks/wire and rails.
- **Second-ring edge scan found 38 redstone/mechanical boundary blocks.** West neighbor (-1,-1) has boundary structure at X=-16 (quartz/lamp/noteblock) and X=-1 (quartz/repeaters). East neighbor (1,-1) has boundary structure at X=16 (note blocks, droppers, wool/quartz/lamp) and X=31 (quartz, repeaters, sticky pistons, redstone block and piston-arm collision). This proves structures extend to the outer boundaries of both neighbor chunks; further chunk tracing is required before defining a minimal test-map footprint.
- **Next:** inspect outer neighbors (-2,-1) and (2,-1) and their corresponding border blocks; also trace north/south neighbors for the involved chunks. Keep all work read-only. Do not crop/build the diagnostic world until the structure footprint and necessary global/world records are understood.
- **Environment rule:** every Termux command for this project must start with `cd ~/DeltaMusic || exit 1`; ~/DeltaAI is unrelated. Existing writer scripts/world_writer_generic has already been verified against the GitHub source; always use a brand-new output database path because the writer refuses existing destinations.
