
## 2026-12-29 — Manifest output captured
- User ran the legacy Manifest inspector.
- Old `work/template/db/MANIFEST-000004`: 93 bytes; two FULL records, both CRC-valid; BytewiseComparator; LogNumber 6; PrevLogNumber 0; NextFileNumber 7; LastSequence 2798; one L0 SST #5, size 42,366 bytes.
- Scratch `work/compat_redstone_repeater_test/db/MANIFEST-000004`: 93 bytes; two FULL records, both CRC-valid; BytewiseComparator; LogNumber 6; PrevLogNumber 0; NextFileNumber 7; LastSequence 2517; one L0 SST #5, size 942,355 bytes.
- The scratch DB's one-SST layout matches the assumptions of `convert_sst_redstone_repeater_test.py`. Do not generalize this to the original sample database; inspect its Manifest independently.

## 2026-12-29 — Manifest inspection script reviewed
- User pasted `inspect_manifest_redstone_repeater_test.py`.
- It validates Manifest log-record masked CRC32C and parses VersionEdit tags: Comparator, LogNumber, NextFileNumber, LastSequence, PrevLogNumber, CompactPointer, DeletedFile, and NewFile (level, file number, size, smallest/largest keys).
- It only handles FULL (type 1) and FIRST (type 2) log records, omitting MIDDLE (3) and LAST (4); fragmented records are not safely reconstructed.
- Hardcoded source paths are `work/template/db/MANIFEST-000004` and `work/compat_redstone_repeater_test/db/MANIFEST-000004`. `work/template` is the older Dec 24 test world, not the confirmed original sample `work/template_original/uyaqKonPSFc=/db/`. The script therefore does not inspect the original sample Manifest.
- Next inspect the compatibility-test output separately if useful, and build a read-only parser for the original sample Manifest with all FULL/FIRST/MIDDLE/LAST handling. Never open the original sample DB with a mutating LevelDB writer.

## 2026-12-29 — SST conversion script reviewed
- User pasted `scripts/convert_sst_redstone_repeater_test.py`.
- It handles one hardcoded `000005.ldb`: reads Footer handles, verifies block masked CRC32C, decompresses DataBlocks of types 0/4, rebuilds DataBlocks as type 4, reconstructs Index entries with new offsets, copies Metaindex contents unchanged into an uncompressed block, writes a new Footer, and pads the output to the original file length.
- Reusable concepts: CRC32C/masked CRC implementation, block decoding, rebuilding Index handles after relocation, isolated output path.
- Critical risk: unchanged Metaindex may contain filter/other block handles pointing at old offsets. Parse and rebuild those references or prove the metadata is absent/unsupported and target-reader compatible.
- Validation gap: it checks source blocks but does not reopen the output and validate Footer, Index, all block CRCs/decompression, or logical contents. Padding before Footer requires compatibility testing. It supports one SST only and does not update/reconcile a multi-SST Manifest. Treat as a narrow compatibility conversion, not a general SST converter.
- The pasted display appears to concatenate the Index block assignment and `index_off` assignment; verify actual file line breaks/syntax before reuse.

## 2026-12-29 — LevelDB writer reviewed
- User pasted `scripts/world_writer_redstone_repeater_test.cpp`.
- Input format: repeated little-endian uint32 key length, uint32 value length, then raw key and value bytes.
- It creates a LevelDB database at a hardcoded isolated test path using `create_if_missing=true`, `error_if_exists=true`, and `kNoCompression`; writes each record with `Put`; closes and reopens; iterates keys; and checks iterator status and total record count.
- Positive patterns: refuses to overwrite an existing DB, bounds key/value lengths, checks short reads and Put errors, and performs a reopen/readability check.
- Limitations: count-only verification does not prove exact key/value preservation; no strict EOF/trailing-byte or partial-header check; failures can leave a partial output directory that blocks reruns; paths are hardcoded; error cleanup is not fully RAII-safe.
- New writer should use a unique staging directory, validate exact key/value content (or a deterministic sorted digest) after reopen, reject malformed/trailing input, and only promote the staged DB after all checks pass. Never blindly delete an existing destination or touch the original sample DB.

## 2026-12-29 — Single-Subchunk editor prototype reviewed
- User pasted `scripts/build_redstone_repeater_test.py`.
- It reads legacy `output/world_records.jsonl`, edits one hardcoded Subchunk key and one hardcoded Block Entity key, assumes one storage layer and 4-bit palette indices, and places blocks only at fixed X/Z positions in chunk (0,0), Y=0.
- It reuses existing palette entries, rewrites the 4096 packed palette indices, and appends two patched NBT compounds to the Block Entity record.
- Reusable concept: edit palette indices and serialize the Subchunk while preserving unrelated bytes; clone a Music NBT compound and patch x/y/z/note.
- Critical limitations: wrong source dataset for current sample; no multi-chunk or multi-Subchunk support; no multi-layer support; fixed 4-bit palette width; no palette insertion/remapping; fixed coordinate mapping; assumes exactly one matching palette entry per block state; assumes one Block Entity record; blindly treats the first compound as a Music template without checking `id == Music`; does not check/deduplicate existing Music entities at destination coordinates.
- New editor must use `output/template_scan_world_records.jsonl`, select a verified `id=Music` template, preserve all existing Block Entities, and safely update/append/remove Music entities as needed. Original sample DB remains read-only.

## 2026-12-29 — Note block/support/Music NBT join script reviewed
- User pasted `scripts/inspect_template_note_details.py`.
- The script uses `template_components_v2.jsonl` to collect note-block world coordinates, then reads the current merged `template_scan_world_records.jsonl` to extract palette block names/states at each note coordinate and one block below.
- It separately parses all tag-0x31 values as concatenated little-endian NBT compounds, indexes `id=Music` entities by x/y/z, and joins each note block with its Music `note` value and support block.
- This provides the data model needed for editing: note block palette state, support block palette state, and Music NBT pitch are separate pieces and must be kept synchronized by coordinate.
- **IMPORTANT EDITOR REQUIREMENT** — When creating a note block, create a matching Music Block Entity with correct x/y/z and `note`. When moving/removing a note block, update/remove its Music entity too. Preserve unrelated Block Entities (40 non-Music entities were found in the original sample).
- **REVIEW ITEM** — The script loops across all storage layers but stores results by coordinate without retaining layer identity; assess Bedrock multi-layer storage semantics before reusing this logic in a writer. Add palette-index bounds checks in the new implementation.
- **SCOPE LIMIT** — Inspection/join only; it does not write Subchunks or Block Entity records.

## 2026-12-29 — Block coordinate decoder reviewed
- User pasted `scripts/decode_blocks_v3.py`.
- It parses LevelDB tag-0x2f Subchunk records, extracts signed Subchunk Y and chunk X/Z from the key, decodes packed palette indices for each storage layer, parses little-endian NBT palette entries, and exports selected redstone/note-block positions as world coordinates.
- Its local coordinate mapping is `lx=i//256`, `ly=i%16`, `lz=(i//16)%16`; this matches the coordinate order already verified against the original sample map.
- **LIMITATIONS:** It reads legacy `output/world_records.jsonl`; it only exports selected blocks and does not edit Subchunks, add/remap palette entries, repack modified indices, create chunks, or update Block Entity NBT. Use as a coordinate-decoding reference only; do not use unchanged as the integrated map builder.
- **NEXT:** Inspect `inspect_template_note_details.py` and `build_redstone_repeater_test.py` before designing the new editor.
# DeltaMusic Experiment Log

## 2026-12-29 — Subchunk byte-for-byte round-trip script reviewed
- User pasted the complete source of `scripts/test_subchunk_roundtrip.py`.
- The script reads `output/world_records.jsonl`, filters LevelDB tag `0x2f`, begins Subchunk payload parsing at byte offset 3, unpacks each storage layer's packed palette indices, repacks the indices, and round-trips little-endian NBT palette entries using `nbtlib`.
- It checks the reconstructed Subchunk payload against the original bytes and reports byte-for-byte mismatches/exceptions.
- **IMPORTANT SOURCE LIMITATION** — Its input is the legacy `output/world_records.jsonl`, not the current merged original-sample record set `output/template_scan_world_records.jsonl`. A pass on the old file would not validate the current original sample map.
- **SCOPE LIMITATION** — It tests serialization round-trip only. It does not implement world-coordinate lookup, palette insertion/remapping, block placement, cross-Subchunk edits, Block Entity relocation, or a complete map build.
- **REUSE ASSESSMENT** — Useful as a reference for packed-index and little-endian NBT serialization checks, but do not use it unchanged as the comprehensive-map generator. If adapting it, operate on copied JSONL/output data and explicitly test against the current merged records. Never open or modify the original LevelDB database.
- User also supplied the full scripts directory listing. Next code to inspect: `decode_blocks_v3.py`, `inspect_template_note_details.py`, and `build_redstone_repeater_test.py`.

## 2026-12-29 — Original sample map database and script inventory
- User confirmed the original DB directory contains `000005.ldb` (67 KB), `000006.log` (1.1 MB), `CURRENT` (16 B), and `MANIFEST-000004` (93 B).
- User pasted the complete listing of `~/DeltaMusic/scripts/`; key candidates include Subchunk round-trip/decoder, template component and note-detail scanners, old one-Subchunk repeater builder, and separate LevelDB writer/SST converter artifacts.
- Existing `build_redstone_repeater_test.py` is a legacy single-Subchunk patcher that reads `output/world_records.jsonl`; do not reuse it unchanged for the comprehensive map or point it at the original DB.
- Planned next step is source inspection before designing a fresh multi-Subchunk/multi-chunk builder. No comprehensive test map has been built.

## 2026-12-29 — Complete Block Entity extraction from the original supplied sample map
- User ran `scripts/inspect_template_block_entities.py` successfully against `output/template_scan_world_records.jsonl`.
- The 7 tag-0x31 records contain 83 concatenated little-endian NBT entities in total.
- Exactly 43 entities have `id=Music`; their coordinates match all 43 note-block coordinates exactly.
- The remaining 40 entities are other types, including DaylightDetector, Comparator, PistonArm, Dropper, and Dispenser. Preserve these when cloning/editing the map.
- Music note values: the row at Y=0, Z=-13 stores values from 0 through 24 (with some repeated values); the 17 note blocks across rows Z=-19, -17, and -15 all store note value 0.
- This verifies that the sample map stores note-block pitch and coordinates in the Music Block Entity NBT. It does not yet establish the instrument/timbre mapping.
- **NEXT:** Inspect note-block block-state palette entries and support-block state IDs, then correlate them with the Music NBT note values.

## 2026-12-29 — Original supplied sample map identity and coordinate-level component scan
- **USER CONFIRMATION — MAP IDENTITY:** The `红石样板.zip` currently under analysis is the exact same map/world the user provided earlier. It is not a substitute sample or a newly generated test world. Future integration must use this original supplied map as the base, preserve its structures, and save the result as a separate world.
- Original uploaded archive copied to `input/template_original.zip`; ZIP integrity passed. Original world extracted to `work/template_original/uyaqKonPSFc=/`.
- Original database remains read-only. All parsing uses a separate scan copy and Python byte readers; do not open or write the original DB with LevelDB tools.
- Manual SSTable parse: 12 data blocks, 3641 records, no errors; important tags include 0x2f Subchunk and 0x31 Block Entity.
- Manual WAL parse: 130 physical records, CRC valid for all 130; 98 logical WriteBatches, 737 Put operations, 103 Deletes; sequence range 3642–4481; no structural anomalies.
- Merged SST + WAL: 3296 live keys, including 1555 Subchunk records and 7 Block Entity records.
- Extracted palette output `output/template_scan_palette_blocks.jsonl`: 1555 Subchunks parsed, 47 distinct block names counted by palette-entry occurrence, zero errors.
- World bounds: 311 chunks; chunk X -9..11, chunk Z -10..8; Subchunk Y -4..0. World-coordinate bounding box is X -144..191, Z -160..143, but chunks may be sparse inside it.
- **VERIFIED COORDINATE DECODER:** Inspected `scripts/inspect_template_scan_layout.py`; local coordinates are X = i // 256, Y = i % 16, Z = (i // 16) % 16. This agrees with the known local redstone test coordinates.
- **VERIFIED GLOBAL COMPONENT SCAN:** New script `scripts/find_template_components_v2.py` decoded packed palette indices and wrote `output/template_components_v2.jsonl`. It found 158 targeted component blocks with zero parse errors.
- Actual component counts include 43 note blocks, 26 redstone wires, 16 unpowered repeaters, 12 pistons, 12 sticky pistons, 6 redstone blocks, 6 observers, 6 droppers, 6 dispensers, and other components.
- All 16 unpowered repeater coordinates were recovered. The 12 previously known coordinates match exactly; four additional repeaters are at (0,0,-7), (2,0,-7), (4,0,-7), and (6,0,-7).
- **VERIFIED SUPPORT SCAN:** `scripts/inspect_template_note_support.py` found all 43 support positions directly beneath the 43 note blocks.
- Support distribution: 26 `minecraft:dirt`; one each of `minecraft:clay`, `minecraft:air`, `minecraft:packed_ice`, `minecraft:stone_bricks`, `minecraft:bone_block`, `minecraft:yellow_concrete_powder`, `minecraft:gold_block`, `minecraft:sea_lantern`, `minecraft:soul_sand`, `minecraft:pumpkin`, `minecraft:emerald_block`, `minecraft:iron_block`, `minecraft:light_blue_wool`, `minecraft:cherry_planks`, `minecraft:hay_block`, `minecraft:glowstone`, and `minecraft:waxed_copper`.
- Note block rows: 26 at Y=0, Z=-13, X=0..50 step 2; 4 at Y=1, Z=-19, X=0..6 step 2; 11 at Y=1, Z=-17, X=0..20 step 2; 2 at Y=1, Z=-15, X=0..2 step 2.
- **PRESERVATION:** Keep original supplied map untouched. Any integrated music map must be a separate output based on this exact map. Do not confuse it with the separate repeater test world.

## 2026-12-28 — Instrument-aware trigger schedule generated successfully
- **VERIFIED BY USER** — Ran `build_trigger_schedule_instruments.py` and generated `output/redstone_trigger_schedule_instruments.json`.
- 328 source MIDI events → 328 triggers; 0 duplicates merged.
- 248 distinct time steps; maximum simultaneous triggers = 4.
- Distribution: 192 steps with 1 trigger, 40 with 2, 8 with 3, 8 with 4.
- Instrument totals: Harp 262; Guitar 66.
- **SCOPE LIMIT** — Schedule generation and concurrency statistics only; pulse circuitry and in-game playback are not verified.

## 2026-12-28 — Four-lane quartz music corridor design selected
- **USER DECISION** — Four parallel trigger lanes; dynamically allocate simultaneous events to lanes at each time step. Lanes are not permanently assigned to instruments.
- **USER DECISION** — Active slot: note block with its correct instrument support block directly below. Empty slot: `minecraft:quartz_block` placeholder.
- **USER DECISION** — Add one continuous quartz-block foundation layer under the complete structure for a uniform underside.
- **USER DECISION** — Add three-block-high quartz walls along both sides of the full corridor.
- **CONSTRAINT** — Quartz placeholders/foundation/walls must not replace the instrument support block directly beneath active note blocks.
- **PRESERVATION** — Keep the original user-provided sample map and the verified repeater test world unchanged; create a separate prototype output based on the original sample map.
- **NOT YET BUILT OR VERIFIED** — No corridor prototype or pulse circuit has been generated or tested yet.

## 2026-12-29 — Full note-block, support-block, and Music NBT join
- User ran `scripts/inspect_template_note_details.py` successfully against the merged read-only scan records.
- Result: 43 note-block coordinates, 43 note-block palette entries, 43 support blocks directly below, and 43 Music NBT note values all found; no missing matches.
- Every note-block palette entry is `minecraft:noteblock` with empty states. The pitch is stored in the Music Block Entity NBT `note` field.
- Captured full support palette name and states. Distribution: 26 dirt; one each of clay, packed ice, bone block, gold block, air, stone bricks, yellow concrete powder, sea lantern, soul sand, pumpkin, emerald block, iron block, hay block, glowstone, waxed copper, light blue wool, and cherry planks.
- Non-empty support states: bone block has `deprecated=0, pillar_axis=y`; pumpkin has `minecraft:cardinal_direction=north`; hay block has `deprecated=0, pillar_axis=y`. Other supports have empty states.
- **CONCLUSION** — The note block's palette state does not encode pitch in this sample. Preserve Music NBT pitch and all support-block states independently when editing the world.
- **NEXT** — Establish each support block's actual note-block instrument in Bedrock 26.51; do not assume the mapping from names alone.

## 2026-12-29 — Original sample Manifest and DB inventory verified
- User read original `work/template_original/uyaqKonPSFc=/db/MANIFEST-000004` directly as bytes (93 bytes). Decoded VersionEdit: BytewiseComparator; LogNumber=6; PrevLogNumber=0; NextFileNumber=7; LastSequence=3641; one Level-0 SST #5, size 68,404 bytes.
- User verified exact file inventory: CURRENT 16 bytes -> MANIFEST-000004; Manifest 93 bytes; 000005.ldb 68,404 bytes; 000006.log 1,074,920 bytes.
- Original LOG parser results: 130 physical records, all CRC-valid; 98 logical WriteBatches; 737 puts; 103 deletes; sequence 3642–4481. Merging original SST and LOG produced 3,296 live records. Source DB remains untouched/read-only.
- The original sample uses one SST plus one LOG, but its production rebuild must be based on the 3,296 merged live records, not the old scratch DB or the stale scan copy.
- Next: inspect JSONL record schema and implement read-only baseline validation before any generalized Subchunk mutation.


## 2026-12-29 — Subchunk v9 header and raw palette sample
- User ran the v4 read-only Subchunk header inspector against the merged original-sample records. All 1,555 Subchunk records passed; parse/bounds errors = 0.
- Corrected v9 field order for this dataset: version, storage-layer count, signed Subchunk-Y byte, then layer header, packed words, and VarInt palette count. Raw Y=-4 prefix: 09 01 fc 02.
- Per-Y results: Y=-4: 311 records, bits=1, 128 words, palette count 2; Y=-3: 311, bits=0, zero words, palette count 10; Y=-2: 311, bits=0, zero words, palette count 10; Y=-1: 308 with bits=2/count 3 and 3 with bits=2/count 4; Y=0: 26 with bits=1/count 2, 276 with bits=2/count 3, and remaining records with bits 2–6/count 4–63.
- Earlier v1/v2 probing incorrectly treated the v9 signed Subchunk-Y byte as the layer header; v3 still had an incomplete header assumption. v4 fixed the offset and passed all records. v4 only validates headers/bounds; it does not decode palette NBT.
- User sampled palette bytes: Y=0 key 00000000000000002f00, bits=5, count=28, 2,387 bytes remain; prefix 00 00 00 0a 00 00 08 04 00 6e 61 6d 65.... Y=-3 key 00000000000000002ffd, bits=0, count=10, 51 bytes remain; prefix 00 00 08 04 00 6e 61 6d 65 0f 00 6d 69 6e 65 63 72 61 66 74 3a 73 74 6f 6e 65....
- Sampling caveat: the user's loop printed Y=0 first and then Y=-3 before breaking, so these are individual examples, not exhaustive palette coverage. That snippet read count as one byte; general code must use VarInt.
- **NEXT** — Parse each palette entry using the correct Bedrock little-endian NBT structure, validate exact entry boundaries and palette counts across every storage layer, then perform a no-op byte-for-byte Subchunk round-trip on the merged scan data. Original DB remains read-only; no edits or map build have started.


## 2026-12-29 — Full block decode, component match, and support-position verification
- User ran `scripts/decode_template_subchunk_blocks.py` against the merged original-sample records. All 1,555 Subchunks decoded successfully, 0 errors, total positions 6,369,280.
- Actual block totals: stone 4,697,344; air 1,195,132; dirt 238,914; bedrock 79,616; grass_block 79,549; snow_layer 78,515; note blocks 43; redstone wire 26; unpowered repeaters 16; pistons 12; sticky pistons 12; quartz blocks 8; remaining components as shown by the user's terminal output.
- Exact coordinate/name/state/layer comparison: all 158 records from `template_components_v2.jsonl` were found in the full decoded records; 0 missing.
- Note-block coordinate comparison: all 43 Music NBT note-detail coordinates matched a decoded `minecraft:noteblock`; 0 mismatches.
- Initial support comparison incorrectly used the special-block export, which filters out terrain blocks including dirt. The 26 dirt supports were consequently absent from that filtered file; this was not evidence of missing blocks.
- A follow-up verifier was built by reusing the exact NBT and palette parsing functions from the already successful full decoder. It read the merged JSONL only and checked the 26 expected dirt positions. User result: target 26, read 26, name mismatches 0, parse errors 0, PASS.
- **CURRENT RESULT** — Component positions 158/158, note-block coordinates 43/43, and dirt support positions 26/26 have all passed. The complete note-detail join already verified all 43 note values and support entries.
- **NEXT** — Start the no-op byte-for-byte Subchunk round-trip test across all 1,555 Subchunks. Preserve raw palette-entry bytes (or prove canonical re-encoding is byte-identical), packed words, layer headers, and all trailing boundaries. Do not mutate any world data. Only after exact round-trip success should a generalized editor be designed.
- Original sample LevelDB remains strictly read-only; all tests use `output/template_scan_world_records.jsonl` and isolated scripts/results.


## 2026-12-29 — Block Entity NBT exact round-trip
- Test script: `scripts/test_block_entity_roundtrip.py`.
- Source: `output/template_scan_world_records.jsonl`; original database was not opened or modified.
- Initial test selected zero records because it incorrectly required 10-byte keys. Inspection showed all seven tag-0x31 Block Entity keys are 9 bytes, ending in byte `0x31`; the filter was corrected to length 9.
- Final user-run result: 7 records, 83 NBT entities, 43 Music entities, 8,953 value bytes, 0 failures.
- Each concatenated little-endian NBT compound was parsed and reserialized; the complete reconstructed value matched the original bytes exactly for every record.
- **PASS** — Block Entity round-trip 7/7. Together with Subchunk round-trip 1,555/1,555, the two major structured record families pass no-op byte identity checks.
- Next experiment: write all 3,296 merged live key/value records into a brand-new isolated LevelDB, close/reopen it, and compare every key and value exactly. Preserve strict isolation and never point a LevelDB writer at the original sample DB.

## 2026-12-29 — Isolated LevelDB writer, MANIFEST, and complete SST block CRC verification

### Binary export and writer round-trip
- Source: `output/template_scan_world_records.jsonl`; original sample DB was not opened or modified.
- Export script: `scripts/export_template_leveldb_records.py`.
- Binary stream: `work/template_leveldb_records.bin`; framing is little-endian uint32 key length + uint32 value length + key bytes + value bytes.
- Export result: 3,296 records, 3,296 unique keys, 1,265,955 bytes.
- Source records were confirmed sorted by LevelDB bytewise key order; adjacent inversions = 0.
- Dedicated writer: `scripts/world_writer_template_roundtrip.cpp`; executable: `scripts/world_writer_template_roundtrip`.
- New isolated DB: `work/template_leveldb_roundtrip/db/`. Writer creates parent directories, refuses to overwrite an existing DB, writes all records, closes and reopens it, and compares each key/value pair.
- User-run result: “写入记录数: 3296；逐条比对成功: 3296；PASS：3296条Key和Value逐字节一致”.
- SST file `000005.ldb`: 1,264,034 bytes. `CURRENT` points to `MANIFEST-000004`; active `000006.log` is empty after flush. SST tail contains the expected LevelDB Table Footer Magic `57fb808b247547db`.

### MANIFEST validation
- Dedicated copied inspector: `scripts/inspect_manifest_roundtrip.py`; it was created from the existing inspector and points only at the isolated round-trip DB.
- User-run result: MANIFEST 93 bytes; two log records, both CRC=True.
- Decoded values: `leveldb.BytewiseComparator`; LogNumber=6; PrevLogNumber=0; NextFileNumber=7; LastSequence=3296; NewFile level 0, file number 5, size 1,264,034 bytes.
- The NewFile size equals the actual SST file size exactly.

### SST Footer and block integrity
- Footer inspection confirmed the 8-byte Magic `57fb808b247547db`.
- Metaindex handle: offset 1,256,489, payload size 8, block end 1,256,502.
- Index handle: offset 1,256,502, payload size 7,479, block end 1,263,986, exactly the Footer start.
- A read-only Python verifier parsed the Footer handles, checked block boundaries and masked CRC32C, then parsed the Index block to obtain DataBlock handles.
- User-run result: Metaindex CRC OK; Index CRC OK; 254 DataBlocks discovered; every DataBlock[0..253] CRC OK. Every block compression type was 0 (uncompressed). Final output: “PASS：Metaindex、Index 和全部数据块 CRC32C 校验通过”.
- Total physical blocks checksum-verified: 256 (1 Metaindex + 1 Index + 254 DataBlocks).

### Interpretation and remaining risks
- **PASS** — Logical DB write/reopen/key-value equality, MANIFEST CRC and metadata, SST Footer Magic/handle bounds, and all SST block checksums.
- **NOT YET PROVEN** — Correct semantic ordering/content of every Index separator and restart array; parsing all internal DataBlock entries and reconciling their count/order/bounds to the 3,296 source records; acceptance by Minecraft Bedrock's native LevelDB reader; successful `.mcworld` packaging/import.
- All operations used the separate rebuilt DB. Original sample DB remains read-only.


## 2026-12-29 — SST Index, DataBlock entries, and source reconciliation

- **Verifier:** scripts/verify_template_sst_entries.py.
- **SST:** work/template_leveldb_roundtrip/db/000005.ldb.
- **Source:** output/template_scan_world_records.jsonl.
- Initial run flagged the Metaindex as malformed because the verifier rejected the valid empty LevelDB Block representation (8 bytes: restart offset 0 and restart count 1). The verifier was corrected to accept this canonical empty-block form; no database bytes were changed.
- A subsequent comparison initially failed because SST keys are LevelDB Internal Keys, not user keys. Diagnostic showed the first SST key was 17 bytes: the 9-byte source key followed by an 8-byte trailer; removing the trailer yielded an exact user-key match and the Value already matched.
- The verifier was updated to decode the 8-byte trailer and validate sequence/type rather than treating Internal Keys as raw user keys.
- **Final user-run result:** Index entries 254; DataBlocks 254; Metaindex entries 0 (valid empty block); SST records 3,296; source records 3,296.
- **PASS:** Restart arrays, entry boundaries, physical DataBlock continuity, Index separator relations, Internal Key format, Value Type=1 for all records, strictly increasing sequence 1–3,296, and byte-for-byte user Key/Value equality for all 3,296 records.
- Final sequence 3,296 matches MANIFEST LastSequence.
- **Interpretation:** The rebuilt SST is internally consistent and reconciles exactly to the merged source records. This is not yet proof of Minecraft Bedrock native LevelDB compatibility or .mcworld import.
- **NEXT:** Inspect original world-root metadata and packaging; construct an isolated copy and test it in Bedrock 26.51. Keep original sample DB read-only.


## 2026-12-29 — Comprehensive corridor area scan and schedule-schema correction

### Process constraint explicitly reiterated by user
- User asked that the findings and working rule be remembered, specifically: stop guessing. In DeltaMusic work, inspect actual file/script contents and actual command output before assuming JSON structure, field names, arguments, coordinate layouts, or storage details.
- If uncertain, use a read-only inspection command first. Never turn an assumption into a verified statement. Preserve the distinction between confirmed results and proposed layout.

### Schedule JSON inspection
- A first ad-hoc script incorrectly guessed that the event array was named `events`; it returned an empty list and raised `min() arg is an empty sequence`. This was a script mistake, not a schedule-generation failure.
- User inspected the actual JSON. Top-level type is dict; exact keys:
  - `timing_resolution`: 0.1
  - `game_ticks_per_step`: 2
  - `duration_seconds`: 56.8879
  - `source_event_count`: 328
  - `trigger_count`: 328
  - `merged_event_count`: 0
  - `triggers`: list of 328 trigger objects
- First trigger observed: `step=0`, `game_tick=0`, `instrument="guitar"`, `support_block="minecraft:light_blue_wool"`, `note_block_value=4`, `pitch=46`, `tracks=[1]`, `source_events=1`, and a `sources` list containing the source track/start/duration/velocity.
- Correct access path for later analysis is `data["triggers"]`. The exact trigger fields include `step`, `game_tick`, `instrument`, `support_block`, `note_block_value`, `pitch`, `tracks`, `source_events`, and `sources`.
- Next schedule-length check must compute min/max from `data["triggers"]`; do not guess another list key.

### Superflat eastern area scan
- Existing Subchunk inventory summary: 311 chunks, chunk X -9..11, chunk Z -10..8; Subchunk Y distribution -4:311, -3:311, -2:311, -1:311, 0:311. Palette bit-width counts across layers: 0:622, 1:337, 2:588, 3:3, 4:2, 5:1, 6:2. Total storage layers: 1,555.
- Component-coordinate scan over X chunk 8..11 returned no special-component entries in `template_components_v2.jsonl`. This is only absence of indexed special components, not proof of empty terrain.
- An attempted query against `template_scan_palette_blocks.jsonl` returned no east-side coordinates because that file contains palette entries/counts, not world-coordinate records. Do not use it as a coordinate map.
- The actual decoder `scripts/decode_template_subchunk_blocks.py` was inspected. It filters terrain blocks (`air`, `stone`, `dirt`, `grass_block`, `bedrock`, `snow_layer`) from its special-block output, explaining why that output cannot independently show complete terrain.
- A read-only probe reused the decoder's actual `parse_layer` implementation and decoded all palette indices for the selected eastern rectangle:
  - X=128..191, Z=-4..4, Y=0..5.
  - All 8 relevant Chunk/Subchunk-Y=0 combinations were present; no missing target coordinates.
  - At Y=0 across 576 positions: 561 `minecraft:snow_layer`, 15 `minecraft:air`.
  - At each Y=1..5: 576 `minecraft:air`.
  - Highest non-air block Y range reported as -1..0 in the broader east-side scan.
  - Block distribution in the east-side chunk subset was dominated by stone, air, dirt, bedrock, grass_block, and snow_layer, consistent with the user's superflat world.
- Proposed corridor coordinates (X=128..191, centered near Z=0) were only an initial planning idea. Do not treat them as final or build yet: 64 blocks may be insufficient for the complete MIDI sequence. First derive the exact step range from the actual `triggers` array, then plan all eight modules and any required new chunks.

### Preservation and next action
- No world records or databases were modified during these inspections.
- Keep original sample DB, verified candidate world, and prior test worlds untouched.
- Next: read the schedule using the verified `triggers` field and calculate exact minimum/maximum step, distinct step count, and simultaneous event counts. Then plan the full straight corridor length before implementing a generalized editor.


## 2026-12-29：43个音符盒支撑方块状态提取
- 使用已验证Subchunk解码函数，按43个音符盒坐标定位其下方方块。
- 目标支撑位置43，成功读取43，缺失0，PASS。
- 统计：air 1、dirt 26；bone_block、cherry_planks、clay、emerald_block、glowstone、gold_block、hay_block、iron_block、light_blue_wool、packed_ice、pumpkin、sea_lantern、soul_sand、stone_bricks、waxed_copper、yellow_concrete_powder各1。
- 状态：bone_block/hay_block均为`deprecated=0,pillar_axis=y`；pumpkin为`minecraft:cardinal_direction=north`；其他列出的方块均为`{}`。
- 注意：air支撑位置不属于有效旋律音色；唯一支撑方块名称共18种，含air。

## 2026-12-29 — Original and repeater-test Palette definition inventory

### Original sample palette scan (read-only)
- User ran a read-only scan over output/template_scan_world_records.jsonl, reusing the actual Subchunk parser, and listed target block names plus exact states.
- Reusable original-sample definitions observed:
  - minecraft:bone_block: deprecated=0, pillar_axis=y.
  - minecraft:dirt: empty states.
  - minecraft:hay_block: deprecated=0, pillar_axis=y.
  - minecraft:light_blue_wool: empty states.
  - minecraft:noteblock: empty states.
  - minecraft:observer: facing directions down/east/north/south/up/west with observed powered_bit variants; not every direction × powered_bit combination is present.
  - minecraft:piston and minecraft:sticky_piston: facing_direction=0..5.
  - minecraft:pumpkin: minecraft:cardinal_direction=north.
  - minecraft:quartz_block: pillar_axis=y.
  - minecraft:redstone_block: empty states.
  - minecraft:redstone_torch: torch_facing_direction=top and west.
  - minecraft:redstone_wire: redstone_signal=0..15.
  - minecraft:unlit_redstone_torch: torch_facing_direction=top.
  - minecraft:unpowered_comparator: cardinal_direction east with output_lit_bit=0 and output_subtract_bit=0/1.
  - minecraft:unpowered_repeater: delays 0..3 for cardinal directions east, north, south, and west.
- Target definitions missing from the original sample palette scan were minecraft:lever and minecraft:powered_repeater.

### Separate previously in-game-verified repeater test palette
- User extracted the actual Palette entries from output/world_records_redstone_repeater_test.jsonl.
- Observed minecraft:lever: lever_direction=up_east_west, open_bit=0 and open_bit=1.
- Observed minecraft:powered_repeater: cardinal_direction south with repeater_delay 0, 1, and 2; cardinal_direction east with delay 0.
- Also observed minecraft:noteblock with empty states; minecraft:redstone_wire with signal 0, 14, and 15; and minecraft:unpowered_repeater east delay 0.
- Provenance matters: these entries came from the separate repeater test world, not the original sample map. The test world was confirmed by the user to import and operate in Bedrock 26.51 (lever powers repeaters and both note blocks sound). However, extracted Palette presence is not proof that every state combination was separately tested. In particular, do not generalize the powered-repeater variants to all directions or delays.

### Engineering decision
- Merge the two sources into a deduplicated inventory keyed by exact block name + exact states, while retaining all source labels and validation levels.
- Do not synthesize missing block states or assume that a state observed in one direction implies equivalent states in other directions.
- Next: implement a read-only inventory merger and unit-test the generalized Subchunk editor against synthetic isolated records; do not touch original sample DB or existing verified outputs.


## 2026-12-29 — Record-key census and source separation
- User ran a key census over both JSONL record sets. Both use fields `key`, `seq`, `tag`, `value`; key/value are hex-encoded.
- Original sample: 10-byte keys ending 0x00, 0xfc, 0xfd, 0xfe, 0xff occur in 311-record groups; 9-byte keys ending 0x31 occur 7 times (Block Entity records); other 9/11/12/13/18/28-byte key families are world metadata or other record types.
- Separate repeater test: corresponding 10-byte Subchunk groups contain 233 records each; 9-byte keys ending 0x31 occur twice; extra actor-prefix and scheduler metadata records are present.
- The first JSONL row in each file was a 9-byte key ending 0x2b, not a Subchunk. Do not infer record type from the first row or key length alone.
- The two datasets have different Subchunk counts and are not interchangeable world snapshots. Palette extraction must parse only actual Subchunk records and attach provenance labels.


## 2026-12-29 — Actual tag field confirms Subchunk filtering
- User ran a full (tag, key length, final key byte) census on both record JSONL files.
- Original sample: tag 47 / 10-byte keys: 311 records each for suffix 0x00, 0xfc, 0xfd, 0xfe, 0xff (1555 total). tag 49 / 9-byte keys: 7 Block Entity records.
- Repeater test: tag 47 / 10-byte keys: 233 records per same suffix groups (1165 total). tag 49 / 9-byte keys: 2 Block Entity records.
- Other world record tags are separate and excluded from Palette inventory. Confirmed initial filter: tag == 47 and key length == 10, followed by payload/key validation.
- The test dataset remains a separate partial test world; do not merge its world records into the original sample.


## 2026-12-29 — Correct identification of Music Block Entity NBT schema
- A first probe examined only the first entity in the first Block Entity record; it was a `DaylightDetector`, so `Music` was not present.
- A subsequent probe attempted to check a top-level `Music` key and reported zero matches. That test was invalid because the entity type is stored in the `id` field.
- The corrected read-only scan iterated every compound in all seven tag-0x31 records in `output/template_scan_world_records.jsonl`.
- Result: 83 entities total. ID counts: `Music` 43, `DaylightDetector` 2, `Comparator` 2, `PistonArm` 24, `Dropper` 6, `Dispenser` 6.
- The 43 Music compounds expose fields `BlockEntityVersion`, `id`, `note`, `x`, `y`, `z`; sample: `{'BlockEntityVersion': 0, 'id': 'Music', 'note': 0, 'x': 10, 'y': 1, 'z': -17}`.
- Interpretation: `Music` is the string value of `id`, not a top-level field. The failed `obj.get("Music")` check was a probe bug, not evidence that Music entities were absent.
- Next experiment: identify the raw byte boundaries of a Music compound, clone its raw bytes, patch only the note and coordinates, and reparse the result to verify all untouched fields and encoding remain intact. Keep this test isolated and leave the original sample DB read-only.

## 2026-12-29 — Music NBT raw-clone and target Block Entity chunk validation
- Corrected read-only probe scanned all concatenated compounds in all seven tag-0x31 records. Distribution: 43 `id=Music`, 2 DaylightDetector, 2 Comparator, 24 PistonArm, 6 Dropper, 6 Dispenser (83 total). Music fields: BlockEntityVersion, id, note, x, y, z.
- A raw Music compound was extracted by its exact NBT boundary (73 bytes). In-memory clone patched x=200, y=2, z=0, note=12. Reparse verified every field and type; 7 bytes changed, all inside x/y/z/note payload regions; zero non-target byte changes; output length stayed 73 bytes. **PASS**.
- Chunk grouping check: seven Block Entity records correspond to chunks (0,-2), (0,-1), (0,0), (1,-2), (1,-1), (2,-1), (3,-1). Entity totals by chunk: 12, 24, 2, 3, 31, 9, 2; all entity x/z coordinates map back to the owning chunk; zero mismatches. Records store multiple concatenated NBT compounds per chunk.
- Target corridor chunks X=8..11, Z=-1..0: all 8 have no existing tag-0x31 records. In-memory simulation created one cloned Music compound per target chunk, using key bytes `struct.pack("<iiB", cx, cz, 0x31)`. All keys unique, no collisions with source records, and all NBT coordinate/chunk checks passed. No files or DB were modified.

## 2026-12-29 — Target Subchunk and terrain details for corridor encoder
- Read-only parse of target Subchunk-Y=0 for all eight chunks: one layer each, palette_type=0. Seven chunks have bits=2/palette size 3; Chunk(10,-1) has bits=1/palette size 2. All indices are in range and payload end offsets match exactly.
- Exact palette entries in the seven 3-entry chunks: snow_layer `{covered_bit:0,height:0}`, air `{}`, snow_layer `{covered_bit:0,height:1}`. The 2-entry chunk has the first two entries only. Snow-layer states are distinct palette definitions despite sharing the same name.
- Index distributions were captured per chunk; no palette or Subchunk data has been modified.
- Full corridor rectangle X=128..191, Z=-4..4: Y=-1 contains 576 grass_block positions. Y=0 contains 490 snow_layer height=0, 71 snow_layer height=1, and 15 air positions. This corrects the earlier provisional interpretation that grass_block might be at Y=0.
- Proposed vertical layout (not yet built): Y=0 continuous quartz foundation, replacing only Y=0 snow/air; Y=1 support block or quartz placeholder; Y=2 note block; Y=3 clearance. Preserve all Y=-1 grass blocks.
- Existing `parse_layer` returns 4096 indices, parsed palette entries, and end offset; it rejects runtime palette_type=1. Existing `test_subchunk_roundtrip.py` is a no-op repack test, not an editor; it reads legacy `output/world_records.jsonl`. Existing `world_writer_template_roundtrip.cpp` expects exactly 3296 records and is not ready for added keys.
- **NEXT EXPERIMENT** — Implement an isolated synthetic Subchunk encoder and tests for exact NBT palette serialization, palette insertion/remapping, packed-index bit-width changes, bits=0, multiple layers, and preservation of unrelated entries. Do not edit original records or write a world until synthetic tests pass.


## 2026-12-29 — Raw Palette inventory and encoder source inspection
- The first run of `scripts/extract_palette_raw_inventory.py` failed with `Palette数量异常: 134217738`. Root cause: the script incorrectly read a four-byte Palette count after a bits=0 storage header. In Bedrock Subchunk v9, bits=0 implies one Palette entry and has no count field. User applied the guarded correction; the rerun passed.
- Corrected inventory extraction result: original sample 1,555 Subchunks / 1,555 Layers; separate repeater-test dataset 1,165 Subchunks / 1,165 Layers; 143 unique definitions; output `output/palette_raw_inventory.json`; `RESULT: PASS`.
- Inventory JSON schema was inspected: top-level `format`, `definition_count`, `definitions`; definition fields `name`, `states`, `version`, `raw_nbt_hex`, `sources`. Two sample definitions were printed. Exact identity must include name, full states, and version; provenance must be retained. Raw NBT hex is available for byte-preserving encoding.
- Target definitions were checked by exact name: dirt (1), lever (2), light_blue_wool (1), noteblock (1), powered_repeater (4), quartz_block (1), redstone_wire (16), unpowered_repeater (16). Quartz block's observed state is `pillar_axis=y`. All shown definitions have version 18168865. These are inventory observations, not proof that every state variant was individually tested in-game.
- Read `decode_template_subchunk_blocks.py`: `take`, `string`, `payload`, `root`, `parse_layer`; v9 layer parsing returns 4096 indices, parsed palette list, and end position. It handles bits=0 (implicit count 1), ordinary palette_type=0, and rejects runtime palette_type=1. It does not retain raw NBT spans in the returned palette.
- Read `test_subchunk_roundtrip.py`: it decodes and repacks indices, parses each little-endian NBT palette compound with nbtlib, serializes it again, and checks byte equality. It is a no-op roundtrip harness, not an editor or Palette expander.
- Read `build_redstone_repeater_test.py`: it hardcodes legacy input `output/world_records.jsonl`, Subchunk key `00000000000000002f00`, Block Entity key `000000000000000031`, a single layer, fixed 4-bit indices (mask 15), local Y=0 placement, and only existing palette lookup. It repacks indices and appends two patched Music compounds. Do not reuse as-is for the original map.
- Coordinate mapping cross-check: decoder uses `lx=i//256`, `ly=i%16`, `lz=(i//16)%16`; equivalent combined formula is `i=lx*256+lz*16+ly`. Builder's `i=x*256+z*16` is the ly=0 case only.
- Next: implement a separate general encoder/editor and test in isolation: no-op byte identity, block edits, Palette insertion, bit-width boundary growth, 4096 index packing/unpacking, bits=0, and multi-layer preservation. No world DB or verified artifact has been modified.

## 2026-12-29 — New Subchunk encoder no-op roundtrip
- Created `scripts/subchunk_encoder.py` and `scripts/test_subchunk_encoder_roundtrip.py` as a separate implementation; existing validated scripts were not changed.
- Both files passed `python -m py_compile` with no output.
- Initial test returned 0 records because the filter incorrectly checked `key[-1] == 0x2f`. Inspection of actual JSONL records showed keys such as `00000000000000002f00`; the 0x2f tag byte is at `key[-2]`.
- Corrected the filter to `key[-2] == 0x2f` and reran against `output/template_scan_world_records.jsonl`.
- **User-reported result:** tested 1,555 Subchunks; failures 0; `RESULT: PASS`. This establishes exact byte identity for the current no-op decode/re-encode path only.
- No map database or verified world artifact was edited by this test.
- Next: inspect the actual encoder source and design synthetic, isolated mutation tests for Palette insertion, index remapping, packed-width expansion, bits=0, boundary sizes, and multiple layers. Do not assume mutation support exists merely because no-op roundtrip passes.


## 2026-12-29 — Palette encoder source review
The user pasted the current `scripts/subchunk_encoder.py` source. It has `decode_layer`, `decode_subchunk`, `encode_layer`, `encode_subchunk`, and coordinate conversion helpers. `decode_layer` stores decoded 4096 indices, parsed NBT Palette objects, and exact raw header/packed/count/entry bytes. `encode_layer` currently reconstructs only by concatenating those original raw byte segments. Therefore the 1,555/1,555 byte-identical test validates no-op roundtrip only; mutation, Palette insertion/remapping, and bit-width growth remain unimplemented. Next work must preserve the no-op path and add isolated mutation helpers with exact block identity `(name, states, version)`, then test packing boundaries, bits=0, all indices, and multiple layers before any map writes.


## 2026-12-29 — Palette NBT identity and packed-index tests
- User ran a read-only probe of the actual first parsed Palette object from the encoder. It is an nbtlib.File with root keys exactly name, states, version; types are String, Compound, Int. Example snow_layer entry: states covered_bit=Byte(0), height=Int(0), version 18168865; raw entry size 85 bytes.
- User ran a full original-sample Palette identity census using (str(name), json.dumps(states.unpack(), sort_keys=True), int(version)): 137 unique exact definitions. The two snow_layer height states are separate; quartz_block state is pillar_axis=y.
- User measured bit widths over all 1,555 Subchunks: 0:622, 1:337, 2:588, 3:3, 4:2, 5:1, 6:2. Palette size pairs: (0,1):622, (1,2):337, (2,3):584, (2,4):4, (3,5):1, (3,7):2, (4,13):1, (4,15):1, (5,28):1, (6,48):1, (6,63):1.
- User tested standalone pack/unpack for 4096 indices at every width 1–6; all random roundtrips passed. A second test passed all-zero, all-maximum, alternating, and boundary-only patterns at each width.
- User's capacity audit across the original sample reported zero Palette-count capacity violations and no records in its could-use-narrower-width category.
- Interpretation: existing evidence supports a candidate minimum width of 0 for one Palette entry, otherwise ceil(log2(entry_count)); retain the current width when sufficient and expand only when needed. This is a design candidate, not yet a validated Bedrock mutation rule.
- No source files, Subchunk records, databases, or world artifacts were modified in these tests.
- Next isolated experiment: implement/test exact Palette lookup/insertion, old-index remapping, and width growth using synthetic in-memory data only. Preserve the current byte-identical no-op encoder path.

## 2026-12-29 — Palette mutation and real Subchunk in-memory experiments

### Exact Palette identity and source inventory
- Probed the actual `nbtlib.File` root fields: `name` (String), `states` (Compound), `version` (Int); example raw NBT entry length 85 bytes.
- Counted 137 unique exact `(name, states, version)` definitions across original sample Subchunks. `snow_layer` with height 0 and height 1 are distinct; `quartz_block` uses `pillar_axis=y`; version 18168865.
- Original 1,555-layer bit-width distribution: 0:622, 1:337, 2:588, 3:3, 4:2, 5:1, 6:2. Palette size distribution: (0,1):622, (1,2):337, (2,3):584, (2,4):4, (3,5):1, (3,7):2, (4,13):1, (4,15):1, (5,28):1, (6,48):1, (6,63):1. Capacity violations: 0.
- Candidate minimum width is 0 for one Palette entry, otherwise `(count-1).bit_length()`. Preserve the old width when it still has sufficient capacity; expand only when required. This is a tested policy proposal, not yet a game-compatibility guarantee for every width.

### Packing and synthetic mutation tests
- 4096-index pack/unpack passed for bits 1–6 using random values.
- Boundary patterns (all zero, all maximum, alternating, first/last positions) passed for bits 1–6.
- Synthetic tests passed: reverse Palette remapping; exact identity insertion/deduplication; target-only index replacement; Palette counts 1,2,3,4,5,7,8,9,15,16,17,31,32,33,63,64,65; preserve existing width when capacity suffices.
- Real NBT deep-copy and little-endian serialize/parse passed. A real 85-byte entry reserialized with exact byte identity (0 differing bytes). Constructed `minecraft:quartz_block` (`states.pillar_axis=String("y")`, version Int(18168865)) serialized to 76 bytes and reparsed successfully.

### Real Subchunk mutation experiments
- A real original-sample layer with bits=1 and 2 Palette entries was copied in memory, extended to 3 entries, expanded to bits=2, and index 0 changed to the new entry. Other 4095 indices remained unchanged; old raw NBT entries and all other layers remained unchanged; encoded Subchunk decoded back correctly. Encoded value length: 1241 bytes.
- Higher growth tests passed: 2→3 bits with 3→5 entries (1944 bytes); 3→4 bits with 7→9 entries (2704 bytes); 4→5 bits with 15→17 entries (3890 bytes); 5→6 bits with 28→33 entries (5964 bytes). Each test changed six positions (including first, last, and middle positions), preserved all other indices and old raw NBT entries, and decoded successfully.
- Palette reverse-order test initially failed because the existing `encode_subchunk` is a no-op concatenator and does not repack changed `indices`. Diagnostic confirmed Palette order and raw NBT were correct but packed bytes remained unchanged. After explicitly repacking `raw_packed`, reverse order, 4096-index round-trip, block identity semantics, and raw NBT preservation all passed.
- **Conclusion** — Mutation algorithms have passed isolated in-memory tests, but are not yet integrated into `scripts/subchunk_encoder.py`; the existing no-op encoder must remain unchanged until a separate mutation path is implemented and regression-tested.


## 2026-12-29 — Music Block Entity batch generation test passed
- Ran `scripts/test_music_entity_batch.py`; first run exposed a test-loop bug, not corrupt NBT: `generated[key]` stores a list of complete 73-byte entity records, while the failed loop passed the list itself to `entity_end()`.
- Read the actual script around lines 138–148 and corrected only the “check new records and entities” loop to iterate each `raw` entity bytes object and call `parse_entity(raw)`. The merge step remains `result[key] = b"".join(entities)`.
- Re-ran the test successfully. Output: original entities 83; original Music 43; unrelated entities 40; new Music 8; target chunks 8; final entities 91; final Music 51; final unrelated entities 40; original 7 records byte-identical PASS; new coordinates/Chunk ownership PASS; note fields PASS; `RESULT: PASS`.
- Read-only inspection showed all 8 generated keys are unique tag-0x31 keys for Chunk X=8..11, Z=-1..0. Each generated entity is 73 bytes and begins with root tag byte 0x0a.
- No original DB, candidate world, or prior test world was written or modified.
- **Next experiment:** inspect the current `subchunk_editor.py`, `test_mixed_music_blocks.py`, and `test_music_entity_batch.py` source/interfaces, then design a fresh in-memory integration test that combines Subchunk block edits and Music Block Entity additions against a copied record dictionary. Do not write LevelDB until the combined record set passes independent structural and preservation checks.


## 2026-12-29 — Integration script interface inventory
- User inspected function declarations and line counts:
  - `subchunk_editor.py` (196 lines): `_tag_identity`, `identity`, `serialize_entry`, `find_or_insert`, `set_block`, `reorder_palette`, `choose_bits`, `pack_indices`, `encode_layer`, `encode_subchunk`.
  - `test_mixed_music_blocks.py` (130 lines): only declared function is `load_block`; test body is top-level.
  - `test_music_entity_batch.py` (176 lines): declared functions are `nbt_string`, `skip`, `entity_end`, `patch_entity`, `parse_entity`; generation/test body is top-level.
- Integration design must use the reusable editor module and extract or refactor pure helper functions only after reading actual source. Avoid importing test scripts directly until top-level execution behavior is handled.
- No files or databases were modified during this inventory.
