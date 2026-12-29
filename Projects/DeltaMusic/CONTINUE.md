# Continue DeltaMusic Work

When resuming this project:

1. Confirm the target remains Bedrock 26.51.
2. Read `CURRENT_STATUS.md`, `BLOCK_DATA.md`, `EXPERIMENT_LOG.md`, `SCRIPTS.md`, and `TODO.md` before making project changes.
3. Read `DATABASE_WRITER_2026-12-29.md` for the latest verified LevelDB writer milestone and exact comparison hashes.
4. Retrieve the latest project files/scripts and the most recent user-run output before editing.
5. Re-verify palette/block-state assumptions against actual world data. Never infer missing state values from neighboring palette indices.
6. **Current next task — music-test source audit:** inspect the actual source of `inspect_template_note_support.py`, `inspect_template_note_details.py`, `probe_note_indices.py`, `patch_note_test.py`, `verify_note_test.py`, and `prepare_note_test.py`. Do not execute legacy builders. Then design one new independent comprehensive Bedrock 26.51 test map containing every music/redstone test module in one straight X-axis corridor; do not split tests across maps.
7. Required modules in that one map: 17 actual timbres + intentional air comparison; pitches 0–24; short pulse; repeated retrigger; four-lane concurrency; lane isolation; quartz placeholders/foundation/three-block-high walls; full MIDI playback.
8. Do not reuse `prepare_note_test.py`, `build_redstone_test.py`, or `build_redstone_repeater_test.py` unchanged: they are legacy flows tied to old map/record assumptions. The four editor/roundtrip scripts reviewed on 2026-12-29 prove only low-level palette editing/serialization, not music behavior or comprehensive map generation.
9. Build and audit all modules in memory first, preserving every non-target record byte-for-byte. Only after all checks pass, write to a new nonexistent staging path with the generic writer, package to a new filename, and test in Bedrock.
10. Keep the original sample DB read-only, and never overwrite the verified candidate map or any prior test world.
11. Test generated output in Bedrock 26.51. Distinguish successful file generation from in-game compatibility and full MIDI playback.
12. Update relevant memory documents with commands, exact outputs, and confidence labels.

## Latest correction — Subchunk key format (2026-12-29)

Read `SUBCHUNK_KEY_CORRECTION_2026-12-29.md` before parsing or editing Subchunk records. The 10-byte key is:
- bytes 0..3: signed little-endian Chunk X
- bytes 4..7: signed little-endian Chunk Z
- byte 8: fixed marker `0x2f`
- byte 9: signed Subchunk Y

The final byte is Subchunk Y, **not** a record type. The Value byte 2 stores the same signed Subchunk Y and must match Key byte 9. For target Y=0, require `len(key)==10`, `key[8]==0x2f`, and `key[9]==0`. The eight target chunks (X=8..11, Z=-1..0) all passed KeyY=0 / ValueY=0 verification. Do not reuse the earlier mistaken interpretation of suffixes 0xFC..0xFF as four record types.

The user requests concise, step-by-step Termux instructions and no repeated progress updates before a verifiable result. Do not guess unseen file structures or claim background work between chats.


## 2026-12-29 — JSONL tag field semantics confirmed

**VERIFIED BY USER OUTPUT** — Inspected representative rows in `output/template_scan_world_records.jsonl`. Every row has fields `key`, `seq`, `tag`, `value`. Examples:
- 9-byte key ending in `2b`: `key[8]=0x2b`, `key[-1]=0x2b`, `tag=43`.
- 10-byte Subchunk key ending in `2f00`, `2ffc`, `2ffd`, or `2ffe`: `key[8]=0x2f`, `tag=47`; the last byte varies because it is signed Subchunk Y.
- 9-byte Block Entity key ending in `31`: `key[8]=0x31`, `tag=49`.

**VERIFIED BY SOURCE REVIEW** — `scripts/merge_template_scan_records.py` sets `tag = b[8] if len(b) >= 9 else -1`. Thus JSONL `tag` is the record-type marker at Key byte 8, not the final Key byte. The merge script's tag assignment and its Subchunk-Y sample extraction from `b[9:10]` are consistent with the confirmed key format.

**CONFIRMED SCRIPT REVIEW** — `validate_template_baseline.py` contains a comparison `key[-1] != tag`; this is invalid for 10-byte Subchunk keys because `key[-1]` is signed Subchunk Y while `tag` is marker `0x2f`. The complete script has not yet been re-read in this session, and no script has been modified. Next action: inspect `sed -n '1,220p' scripts/validate_template_baseline.py`, then determine the smallest safe correction from the actual full code and its tag-field purpose.

**RULE** — For Subchunk keys, validate `len(key)==10`, `key[8]==0x2f`, and decode signed Subchunk Y from `key[9]`; cross-check it against Value byte 2. For 9-byte Block Entity keys, validate `len(key)==9` and `key[8]==0x31`. Do not compare `key[-1]` to JSONL `tag` for Subchunk records, and do not change correct `key[8]` classification logic in other scripts without inspecting their exact purpose and input schema.


## 2026-12-29 — Latest continuation point: 64-Chunk records generated

The user ran `scripts/build_64_chunk_records.py` and reported:
```
原始记录交叉核对：PASS
模板Chunk十条记录：PASS
新地表编码与回读：PASS
原始记录: 3296
新增Chunk: 64
新增记录: 640
新地表雪层: 256
新地表空气: 3840
地下四层复用：PASS
原始记录逐字节保留：PASS
记录排序与唯一性：PASS
最终记录: 3936
输出大小: 1518627
RESULT: PASS
```

- Record binary: `work/template_64_chunk_records.bin` (1,518,627 bytes).
- Builder: `scripts/build_64_chunk_records.py`.
- Added chunks: X=12..43, Z=-1/0; 64 chunks, 10 records each.
- Original 3,296 records remain byte-for-byte unchanged.
- New Y=0 surface: 256 snow_layer height=0 blocks at local Y=0, 3,840 air blocks above; lower four subchunks and five metadata values reused from validated template Chunk (11,0).
- This is **not yet** a LevelDB or Bedrock validation.

**Immediate next step:** confirm `work/template_64_chunk_db` does not exist, then run the generic writer against the record binary and verify all 3,936 Key/Value pairs after database reopen. Next clone the verified baseline candidate into a new test directory and package only after full audit. Do not overwrite any existing candidate or test artifact.



## 2026-12-29 — Integration preparation checkpoint

Read `INTEGRATION_PREPARATION_2026-12-29.md` for the exact source/data findings from the latest session. In brief: the no-op encoder and mutation-capable editor have been distinguished; Music entity helper scope and limitations are documented; trigger schedule uses top-level `triggers` (328 events); palette inventory has 143 definitions / 49 names, with 20 target definitions uniquely matched at version 18168865. The next pending read-only action is inspection of `output/template_components_v2.jsonl`; no redstone circuit behavior or comprehensive test map has yet been verified.


## Latest continuation override — comprehensive test map copy verified (2026-12-29)

Read `COMPREHENSIVE_TEST_MAP_CHECKPOINT_2026-12-29.md` first. The user has now created `work/music_comprehensive_test` as a byte-for-byte directory copy of `work/template_64_chunk_test`; `diff -qr` returned no differences and `COPY PASS`. Do not recreate or overwrite it. The original-template JSONL count (1,555 Subchunks / 311 chunks) is not the expanded copy's inventory; the expanded baseline has the previously verified 72-chunk corridor region. The mandatory circuit rule is that each note block is driven from a repeater's output side. The next action is a read-only inventory of `work/music_comprehensive_test/db` to establish its actual chunk/Subchunk bounds, then dimension all eight modules before editing. No comprehensive test blocks or new circuits have been built yet.


## Latest correction — do not optimize for space (2026-12-29)

The 64-Chunk extension is already complete and Bedrock 1.26.51 verified. The independent copy `work/music_comprehensive_test` already exists and passed byte-for-byte `diff -qr` verification. Layout calculations are only to establish exact module footprints and coordinates, not to save space. Use generous spacing; do not compress modules, shorten MIDI timing, or omit tests. If the independent working copy needs more room, extend it further along X. Keep all modules in one straight corridor in one map. Mandatory: every note block is driven by a repeater output. Next action remains read-only inspection of the actual working-copy DB, then spacious layout planning. Do not repeat the already-passed 64-Chunk extension or import tests.
