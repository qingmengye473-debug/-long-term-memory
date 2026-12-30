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

## Latest continuation override — Stage 1 timbre module verified in Bedrock (2026-12-30)

The user successfully built and imported `work/output/DeltaMusic_Comprehensive_Stage1.mcworld` into Minecraft Bedrock 26.51.

**Verified build results from user-run Termux output:**
- `scripts/build_comprehensive_stage1.py` read the verified 3,936-record 64-chunk baseline.
- Edited 12 Subchunks and added 18 Music Block Entities.
- All 18 Music entity coordinates and note=0 values validated.
- Output record count: 3,942.
- Generic LevelDB writer wrote 3,942 records and reopened the DB; all 3,942 Key/Value pairs matched byte-for-byte.
- `DeltaMusic_Comprehensive_Stage1.mcworld` packaged with 13 files; ZIP integrity passed; size 1,612,701 bytes.

**VERIFIED IN GAME BY USER — all 18 timbre positions were heard and confirmed:**
- X=132 light_blue_wool — Guitar
- X=137 cherry_planks — Bass
- X=142 dirt — Harp
- X=147 stone_bricks — Bass Drum
- X=152 yellow_concrete_powder — Snare
- X=157 sea_lantern — Hi-hat
- X=162 soul_sand — Cow Bell
- X=167 pumpkin — Didgeridoo
- X=172 emerald_block — Bit
- X=177 iron_block — Iron Xylophone
- X=182 hay_block — Banjo
- X=187 glowstone — Pling
- X=192 waxed_copper — Trumpet
- X=197 clay — Flute
- X=202 packed_ice — Chime
- X=207 bone_block — Xylophone (user described the sound as wooden-fish-drum-like)
- X=212 gold_block — Bell
- X=217 air comparison — default Harp; user confirmed it sounds the same as dirt-supported Harp.

All 18/18 timbre tests passed in Bedrock 26.51. Do not repeat this module or ask the user to retest it.

**Important scope distinction:** this confirms timbres and that the user could trigger each note block via its lever/repeater/wire setup. It does NOT yet establish short-pulse reliability, fast repeated retrigger, lane isolation, four-note concurrency, long-duration stability, or complete MIDI playback.

**Next task:** continue in the same one-map corridor by extending the already imported Stage 1 world, preserving the 18 verified timbre tests. Plan and build the remaining modules together in one comprehensive map:
1. Pitch values 0–24.
2. Short-pulse behavior.
3. Repeated retrigger.
4. Four-lane simultaneous concurrency.
5. Lane isolation / no crosstalk.
6. Quartz placeholders, continuous foundation, and three-block-high side walls.
7. Full MIDI playback using all 328 triggers, 248 onset steps, 565 timeline steps, 56.8879 seconds, with four-lane dynamic allocation and no merging or timeline compression.

Keep all tests in one straight X-axis corridor with generous spacing, clear labels, consistent orientation/elevation. Every note block must be driven from a repeater output side; never use dust directly to trigger a note block. Extend the independent Stage 1 world further along X if needed; do not compress the layout to save space.

**Preservation:** do not modify `work/template_64_chunk_test`, `work/music_comprehensive_test`, the original sample DB, or any previous test artifacts. Use a fresh staging directory and new output filename for the integrated follow-up map. Do not run legacy builders unchanged. Build and audit records in memory before writing a new LevelDB. Distinguish structural checks, successful packaging, and actual in-game behavior.

The new Stage 1 report and full build details are recorded in `COMPREHENSIVE_TEST_MAP_STAGE1_VERIFIED_2026-12-30.md`.


## 2026-12-30 — Stage 1 builder and 64-chunk extension source reviewed

SOURCE REVIEWED FROM USER-PASTED TERMUX OUTPUT: `scripts/build_comprehensive_stage1.py` and `scripts/build_64_chunk_records.py`.

Stage 1 builder facts:
- Reads `work/template_64_chunk_records.bin` (3,936 records), plus `output/palette_raw_inventory.json`.
- Uses `decode_subchunk`, `subchunk_editor.set_block`, and `subchunk_editor.encode_subchunk` for palette-aware block edits.
- Resolves exact block NBT definitions by name, states, and version 18168865.
- Locates existing Music Block Entity NBT and patches only x/y/z/note before appending entities to the matching 9-byte Block Entity key.
- Checks sorted unique record keys and validates all 18 added Music entities before writing the 3,942-record output.
- It is a Stage-1-specific builder: fixed 18 positions at X=132+5*i, support at Y=-1, note block and controls at Y=0, Z=0. It is not a general corridor or MIDI builder.

64-chunk extension builder facts:
- Reads the 3,296-record original merged JSONL and cross-checks it byte-for-byte against `work/template_leveldb_records.bin`.
- Uses template Chunk (11,0), requiring five metadata records and Subchunks sy=-4..0.
- Creates 64 chunks X=12..43, Z=-1/0, with 10 records per chunk (five Subchunks and five metadata records), total 640 new records.
- Y=0 Subchunk is rebuilt as a snow-layer surface at local Y=0 with air above; lower four Subchunks and metadata are reused from the template.
- Preserves all original records byte-for-byte, checks uniqueness/sorted order, and writes via exclusive temp-file creation before rename.
- This script establishes the 64-chunk world-data extension only; it does not construct redstone circuits, Music entities, or the remaining test modules.

NEXT IMPLEMENTATION RULES: Build the integrated follow-up from the verified Stage 1 records, not from the 64-chunk baseline, so the 18 verified timbre structures remain present. Extend the record set with fresh chunks along +X as required; never overwrite existing records. Reuse Stage 1's exact block-definition lookup, palette-aware Subchunk edit, Music entity patching, and strict output validation patterns. Preserve all non-target records byte-for-byte. The integrated builder must separately validate every test module, all Music entity coordinates/notes, trigger repeater orientation/output relationship, and complete MIDI trigger count/timing before writing a fresh records binary and new world DB.

The user has now supplied the complete source of both builders in this session. Do not ask them to paste these two scripts again. Before writing the integrated builder, inspect the actual current `subchunk_editor.py`, the palette inventory definitions relevant to all planned blocks, the actual MIDI trigger schedule data and existing redstone-layout evidence. No unseen circuit topology or block-state encoding should be assumed.


## 2026-12-30 — Subchunk editor source reviewed

**SOURCE REVIEWED FROM USER-PASTED TERMUX OUTPUT:** `scripts/subchunk_editor.py`.

Verified implementation details:
- Palette identity compares block name, recursively normalized NBT states, and version.
- `find_or_insert` keeps palette entries and raw NBT entries aligned and deduplicates exact identities.
- `set_block` validates the 0..4095 block index and updates the decoded layer's palette index.
- Palette reordering remaps all indices and keeps raw entries aligned.
- Encoder chooses a sufficient bit width, packs 4096 indices into little-endian 32-bit words, and serializes the original/raw palette NBT entries.
- `encode_layer` explicitly rejects `palette_type != 0` (Runtime Palette unsupported); integrated builder must preflight every target Subchunk and stop before writing if any target layer is unsupported.
- `encode_subchunk` preserves the 3-byte prefix and verifies layer count consistency.

No edits to this editor were made. Its reviewed source is suitable for the planned palette-aware modifications subject to the Runtime Palette preflight and round-trip validation. Next inspect only the actual MIDI schedule and existing redstone-layout evidence needed to determine timing, pitches, and repeater/wire topology; do not ask for already-reviewed builder/editor sources again.


## 2026-12-30 — repeater trigger confirmed in game; MIDI schedule sample rechecked

**VERIFIED BY USER IN GAME:** The existing repeater test circuit was manually triggered and the note blocks sounded correctly. The circuit uses lever -> redstone wire -> unpowered repeater (state `minecraft:cardinal_direction=east`, `repeater_delay=0`) -> note block. The Stage 1 builder uses the same east-facing repeater state at X+1, wire at X+2, and lever at X+3 relative to the note block at X. This confirms basic sustained-power triggering through the repeater output in Bedrock 26.51. It does not establish short-pulse reliability, rapid retrigger behavior, concurrency, isolation, or complete MIDI playback.

**MIDI schedule sample rechecked from user-run Termux output:** `output/redstone_trigger_schedule_instruments.json` has top-level `triggers`; trigger_count=328. Sample records expose `step`, `game_tick`, `instrument`, `support_block`, `note_block_value`, `pitch`, `tracks`, `source_events`, and `sources`. Multiple distinct triggers may share one step (the first step=0 contains three different notes); do not merge them.

**Next source-audit gate before integrated builder:** inspect the actual current source of `inspect_template_note_support.py`, `inspect_template_note_details.py`, `probe_note_indices.py`, `patch_note_test.py`, `verify_note_test.py`, and `prepare_note_test.py`. Do not execute legacy builders. Then design/build the new Stage 2 map from the verified Stage 1 records, preserving its 18 timbre modules and all previous artifacts. The user prefers the fewest necessary Termux checks; ask for these source contents in a compact, staged way and do not repeat already-passed tests.


## 2026-12-30 — legacy note-test scripts reviewed

User supplied the complete source of six legacy note-test scripts:
- `inspect_template_note_support.py` and `inspect_template_note_details.py` are read-only decoders/inspectors for the original merged sample records; their coordinate decoding corroborates the known X/Y/Z index mapping and Music NBT lookup. The latter writes a derived JSONL report.
- `probe_note_indices.py` reads legacy `output/world_records.jsonl`, not the current Stage 1 baseline or current merged original-template dataset.
- `patch_note_test.py` and `verify_note_test.py` operate on legacy `world_records.jsonl` / `world_records_note_test.jsonl` Block Entity records and a fixed six-coordinate test. They do not edit Subchunks or build a general pitch test.
- **DO NOT RUN `prepare_note_test.py`**: it uses destructive `shutil.rmtree` on fixed `work/compat_note_test` and its `db` path before copying the old `work/template`; it is a legacy test-prep script and unsafe/irrelevant for Stage 2.
- None of these scripts is suitable as the Stage 2 builder. Reuse only the reviewed current Stage 1 builder/editor logic and current palette inventory/schedule. Keep all legacy outputs and validated artifacts untouched.

The user has supplied the last requested note-script source batch. Do not request these sources again or ask them to rerun old note tests. Proceed with a new independent Stage 2 design/build script based on verified Stage 1 records. Before writing world records, explicitly solve and validate the pure-redstone timing/pulse distribution topology for 565 steps at 2 game ticks per step; the existing lever/repeater test proves only manual sustained triggering, not an automatic sequencer. Keep one integrated world, preserve the 18 Stage 1 timbre modules, and keep code/DB/package/in-game verification claims separate.


## 2026-12-30 — Straight-line railway layout confirmed

The user explicitly chose a **single straight X-axis layout** rather than a folded/serpentine timing chain. The user will build the railway independently; do not include railway construction in the world builder or spend time designing its blocks. Keep the redstone/test corridor straight, with consistent height and orientation, and generous spacing. Do not fold the delay line to save space.

The verified Stage 1 timbre modules at X=132..217 remain preserved. Any Stage 2 output must extend from the verified Stage 1 records into fresh chunks/files, without overwriting prior artifacts.

**Important design gate:** a straight 565-step repeater chain is still only a proposed topology, not a verified circuit. Do not claim it works merely because palette entries exist. Before generating the full MIDI circuit, solve and validate how each timing step both advances the next repeater and triggers up to four note lanes without introducing variable delay, side-locking adjacent repeaters, or crosstalk. Every note block must be powered from a repeater output path. Keep the 565 steps at 2 game ticks each, all 328 triggers, 248 onset steps, no event merging, and the original 56.8879-second duration.

Do not repeat the already-passed 18/18 timbre test, 64-chunk extension, Subchunk encoder roundtrip, or Stage 1 DB writer checks. Next work is a precise straight-line timing/output topology design and a minimal new in-map validation module; only after that topology is proven should the Stage 2 integrated builder generate the full corridor. The user prefers few Termux checks and wants only necessary requests for new evidence.


## 2026-12-30 — Straight-line timing topology hypothesis (not yet verified)

The proposed layout is a **travelling pulse on a straight repeater spine**, not a continuously running clock and not a folded chain:

- One minimum-delay repeater per timeline step, arranged end-to-end along X. Each stage represents one 0.1-second / 2-game-tick step.
- A stage output also branches sideways to only the event-specific output repeater(s) for that step. There are 328 event outputs total and no more than four at one step.
- Each event output repeater independently drives its note block from its output side. The branch must not add delay to the main spine; all event branches should have identical added delay so relative timing remains uniform.
- A step with no events has no note-output branch. Different events at the same step remain separate; never merge notes.

This is a **design hypothesis only**. It depends on Bedrock 26.51 preserving a 2-game-tick pulse through each minimum-delay repeater stage and reliably forwarding it to the next stage while also powering a branch. It must first be tested with a small observer-triggered source and a short straight chain (for example 3–4 minimum-delay repeaters), plus one and then multiple event-output branches. Verify exact pulse width, rising-edge timing, whether the next stage receives every pulse, branch-induced interference, and note-block triggering. Do not generate the 565-stage line until this passes.

Direction: user previously verified that repeater state minecraft:cardinal_direction=east, delay=0, physically outputs west in their test arrangement. A west-facing state is a candidate for +X progression, but do not assume it until a new small in-game orientation check confirms it. Keep all repeaters in one orientation and avoid adjacent side-locking arrangements.

The user's railway is external to the redstone builder; the user will construct it. Keep the redstone timing spine straight along X and allow the railway to run parallel. Preserve the existing Stage 1 18/18 timbre modules and all previous artifacts. No additional Termux checks should be requested unless they are essential to validate this new topology.


## 2026-12-30 — Preliminary four-lane MIDI timing plan created

- User confirmed node selection is driven by the music: use a note block where an event occurs and quartz block for a non-event relay/placeholder position; do not force alternating note block/quartz.
- Standard physical sequence remains the user's in-game-tested pattern: repeater -> note block or quartz -> repeater -> note block or quartz.
- Read the uploaded source schedule from `Projects/DeltaMusic/uploads/redstone_trigger_schedule_instruments.json` (129,676 bytes; blob SHA `9737d1a25abb3055417069a78137d50100d51b6b`).
- Parsed all 328 triggers: 248 distinct onset steps, step range 0–564, duration 56.8879 seconds, 0 merged events, maximum concurrency 4. Concurrency histogram: 192 onset steps with 1 event, 40 with 2, 8 with 3, 8 with 4.
- Created `Projects/DeltaMusic/uploads/four_lane_timing_plan_preliminary.json` (commit `5165942066ac872da4663fd770e2fefeaf6a98e5`). A preliminary balanced assignment places 82 events on each of four lanes and separates all simultaneous events across lanes.
- Per-lane event span and inter-event repeater planning (each schedule step treated as one redstone tick, since 2 game ticks/step):
  - Lane 1: step 0–560, 167 repeaters between events, 86 intermediate quartz nodes.
  - Lane 2: step 0–560, 166 repeaters between events, 85 intermediate quartz nodes.
  - Lane 3: step 0–564, 170 repeaters between events, 89 intermediate quartz nodes.
  - Lane 4: step 2–564, 170 repeaters between events, 89 intermediate quartz nodes.
- Delay values are split into the minimum number of repeater segments with each delay in 1..4 and sum exactly to the target step gap. This is a mathematical schedule, not proof of Bedrock physical timing.
- Important unresolved physical checks: startup injection for lanes whose first note is at step 0 vs step 2; how one start pulse fans out to four lanes; exact block coordinates/orientation; whether the long chains preserve the intended timing; and cumulative drift during the full 56.8879-second sequence.
- Do not overwrite or rebuild Stage 1. Stage 1's 18/18 instrument verification remains complete.
- The preliminary plan is not a Stage 2 world and must not be described as in-game verified. The actual Stage 2 builder still requires the local Stage 1 records bin and the reviewed builder/source files, which are not currently present in this GitHub memory repository.


## 2026-12-30 — Stage 2 pulse-propagation test builder prepared (not yet run)

- User successfully pushed the remaining Stage 1 dependencies and report in commit `419c553`. Remote reads verified `subchunk_encoder.py`, `palette_raw_inventory.json`, and `music_comprehensive_test_stage1_report.json`, alongside the Stage 1 builder/editor, generic LevelDB writer, MIDI schedule, and preliminary four-lane plan.
- Source review confirmed the division of responsibility: `subchunk_encoder.py` decodes Subchunks and its own encoder is raw no-op reassembly; `subchunk_editor.py` performs Palette/index mutation and edited Subchunk encoding. Stage 2 must use `subchunk_editor.encode_subchunk` for modifications.
- Stage 1 remains immutable. New test builder is `uploads/build_stage2_pulse_test.py` (latest source commit `6d0c51bb6b322d32e79fe89d58eb2ade3d591fa5`). It reads `work/music_comprehensive_test_stage1_records.bin`, uses the real Palette inventory, and writes only new outputs `work/music_stage2_pulse_test_records.bin` and `work/music_stage2_pulse_test_report.json`. It refuses to overwrite either output.
- Candidate isolated test corridor is at Z=4, X=238..247, Y=0, with dirt supports at Y=-1. Proposed chain from east to west: observer (246,0,4; facing east), user-breakable stone trigger (247,0,4), repeater at X=245, note block at 244, repeater at 243, quartz at 242, repeater at 241, note block at 240, repeater at 239, quartz at 238. All repeaters use the already tested east state / delay 0. The two note blocks have cloned Music entities at note=0.
- This is a **candidate physical test only**, not a selected final topology. It tests whether a block-change-triggered observer pulse can enter the user's repeater -> note/quartz -> repeater chain and survive four minimum-delay repeater stages. The observer orientation/output relationship, pulse propagation, node relay behavior, and note sounds remain unverified in-game. It does not test 565-step cumulative timing or four-lane fan-out.
- Next: user pulls the new builder into `~/DeltaMusic/scripts/`, runs it once, and shares the complete output/report. Then write the generated records to a brand-new LevelDB, package a separate copy of the Stage 1 world, and let the user test by breaking the stone trigger block at (247,0,4). Do not modify Stage 1 records, DB, package, 64-chunk template, or original sample. Do not repeat the 18/18 timbre test.

## 2026-12-30 — Stage 2 pulse-test LevelDB written and backup verified

**VERIFIED FROM USER-RUN TERMUX OUTPUT:**
- Stage 2 records binary: `work/music_stage2_pulse_test_records.bin`, 3,943 records; its builder previously passed with 4 edited Subchunks, 20 target blocks verified, and 2/2 Music entities verified.
- New Stage 2 database: `work/music_stage2_pulse_test/db`.
- Generic writer output: input records 3,943; input validation PASS; written records 3,943; exact Key/Value comparisons after reopen 3,943; final `PASS`.
- Independent Stage 2 world directory: `work/music_stage2_pulse_test`, cloned from the verified Stage 1 world framework before replacing only the cloned DB.
- Stage 1 DB backup: `work/music_stage2_stage1_db_backup`.
- User ran `diff -qr work/music_comprehensive_test_stage1/db work/music_stage2_stage1_db_backup`; it produced no differences and exit code 0. Thus the copied backup is byte-for-byte identical to Stage 1 DB.
- Stage 1 source DB and Stage 1 package remain preserved.
- Stage 2 DB directory is about 1.5 MB and contains the new LevelDB files. World metadata files (`level.dat`, `level.dat_old`, `levelname.txt`, pack manifests, and icon) are present.

**SCOPE:** This confirms records build, LevelDB write/readback, and backup integrity only. It does NOT prove package integrity or in-game pulse propagation.

**Immediate next step:** package the Stage 2 directory as a new independent file `work/output/DeltaMusic_Stage2_Pulse_Test.mcworld`, preserving the same archive-root layout as the verified Stage 1 package. Verify ZIP integrity and archive contents, then have the user import it into Bedrock 26.51 and test by breaking the stone trigger block at (247,0,4). Do not overwrite Stage 1 or claim pulse success before in-game observation.


## 2026-12-30 — Stage2 pulse result and one-map consolidation requirement

**VERIFIED BY USER IN BEDROCK 26.51:** The user imported `DeltaMusic_Stage2_Pulse_Test.mcworld`. In the Stage2 pulse test, they changed only the two quartz relay nodes to redstone lamps, leaving all other blocks and coordinates unchanged; the pulse line then operated normally. Record this as a result for this exact tested layout only. Do not generalize that quartz blocks can never conduct redstone. The current candidate Builder still places quartz at X=242 and X=238; it must not be reused unchanged. Inspect the exact redstone-lamp block state(s) and update the new consolidated builder to use the empirically successful lamp node. The palette inventory includes both `minecraft:redstone_lamp` and `minecraft:lit_redstone_lamp`; do not assume which NBT state should be authored without checking the actual tested block state / palette representation.

**USER REQUIREMENT — ONE FINAL TEST WORLD / ONE GAME SESSION:** All remaining unverified music/redstone tests must be built into one independent comprehensive map, opened once for the user's next in-game test session. Do not create another separate pulse-only, pitch-only, retrigger-only, or concurrency-only world. Consolidate the remaining modules in one spacious straight X-axis corridor with labels and generous gaps. Preserve the already-passed Stage1 timbre module as evidence; do not ask the user to repeat its 18/18 timbre audition. Include remaining tests: pitches 0–24, short-pulse propagation, repeated retrigger, four-lane concurrency, lane isolation/no crosstalk, quartz placeholders/foundation/three-block-high side walls (test these as a dedicated material/structure module rather than assuming quartz is a signal relay), and the complete 328-trigger / 56.8879-second MIDI playback. Keep every note block driven from a repeater output side. Preserve the user's one-shot moving-pulse / straight corridor preference and do not invent a redstone-dust fan-out design.

**CURRENT STAGE2 PACKAGE STATUS:** `work/output/DeltaMusic_Stage2_Pulse_Test.mcworld` was generated and passed ZIP integrity / root layout checks; the user copied it to Download and imported it. Its original quartz-node behavior was corrected manually in-game by replacing quartz with redstone lamps. This package is now a diagnostic artifact, not the final consolidated test map. Do not ask the user to import it again.

**NEXT REQUIRED READ-ONLY AUDIT BEFORE BUILDING:** The exact legacy source files named in the project notes (`inspect_template_note_support.py`, `inspect_template_note_details.py`, `probe_note_indices.py`, `patch_note_test.py`, `verify_note_test.py`, and `prepare_note_test.py`) are not present in the current GitHub uploads directory listing; inspect the user's actual Termux copies before using or adapting them. Also inspect the current independent working-copy DB inventory and its actual chunk/subchunk bounds. Do not run legacy builders. Then design one new builder from the verified Stage1 records, combining every remaining test module in one output. Preserve all prior worlds and records; new records, DB, staging world, and MCWORLD must use fresh paths. Distinguish structural checks, DB round-trip, ZIP checks, and user in-game results.

## 2026-12-30 — Quartz relay rule clarified after reference check

- User's Bedrock 26.51 in-game observation remains decisive for this exact circuit layout: replacing only the two quartz relay nodes with redstone lamps made the pulse line operate normally. Therefore, **do not use quartz blocks as relay nodes anywhere in the final MIDI signal path**. The 349 quartz placeholders in the preliminary four-lane plan are invalid for implementation and must be replaced with a relay structure that is actually validated in-game.
- Technical wording must remain precise: a web reference check did **not** support the universal claim that quartz blocks cannot conduct redstone. The Chinese Minecraft Wiki quartz-block entry labels quartz block as a redstone conductor; Bedrock Wiki explains that powered conductors can pass power to adjacent components and uses concrete as an example. This general property does not override the user's observed failure in the specific Stage2 layout.
- Keep quartz only for non-signal structural/visual uses (foundation, walls, decoration), or a separately labelled material test. Do not let any powered signal depend on a quartz block.
- The redstone-lamp relay is empirically successful only in the tested two-node Stage2 arrangement. Before scaling it to hundreds of relay positions, inspect the exact lamp palette/state in the user's saved world if available and design the consolidated map so the full long-chain timing is tested once. Do not assume the lit/unlit palette entry or long-chain behavior without evidence.
- References checked: Chinese Minecraft Wiki quartz-block entry (lists “红石导体：是”); Bedrock Wiki “Redstone Components” (conductors pass power to adjacent components when powered; lines 382–395 in the opened reference).

## 2026-12-30 — Four-lane schedule audit and Bedrock repeater state mapping

- Fetched and compared the full preliminary four-lane plan against the full source MIDI trigger schedule. Exact event multiset comparison passed: 328 source triggers, 328 allocated lane events, zero missing, zero extra/duplicate mismatches. Do not redo lane allocation.
- The allocation contains 82 events per lane, 248 distinct onset steps, and 56 onset steps with simultaneous events across 2–4 lanes. No lane has same-step collisions.
- Every segment's repeater delay sum exactly equals its `delta_steps`. Per-lane total delays: lane 1 = 560 steps (first event 0, last 560); lane 2 = 560 (0–560); lane 3 = 564 (0–564); lane 4 = 562 after its first event at step 2 (2–564). Overall schedule remains 328 events / 56.8879 seconds / final step 564.
- All 673 repeaters in the preliminary between-event segments have delay ticks distributed as: 1 tick × 4, 2 ticks × 56, 3 ticks × 322, 4 ticks × 291.
- Critical Bedrock block-state mapping confirmed from Minecraft Wiki: `repeater_delay` is the redstone-tick delay minus 1. Thus requested 1/2/3/4 redstone ticks must be encoded as block state values 0/1/2/3 respectively. Stage1's existing `repeater_delay=0` means the minimum 1 redstone-tick delay, not zero delay. Source: https://minecraft.wiki/w/Repeater (Bedrock Edition block states).
- This mapping is a code/data fact, not an in-game timing verification. Final builder must encode each delay as `ticks - 1`, preserve the correct direction state, and still verify actual timing in Bedrock 26.51.
- Lane startup remains unresolved: lanes 1–3 have first events at step 0; lane 4 begins at step 2. A single-start, four-way fan-out and lane-4 offset must be laid out and tested in the one final comprehensive world. Do not assume the observer + redstone-dust branch design; do not claim fan-out verified.
- User confirmed final relay choice: place unlit `minecraft:redstone_lamp` only (`minecraft:lit_redstone_lamp` excluded); never use quartz in signal relay paths. The old 349 quartz placeholders are all to be replaced with unlit redstone lamps.
- Stage1 records audit: 3942 records; 375 chunks; chunk X range -9..43, chunk Z range -10..8, subchunk Y -4..0; 1875 subchunk records. New builder must not overwrite existing records. Important: selecting X >= 704 (chunk X >= 44) avoids overlap with the current Stage1 chunk-X range, but those chunks do not yet exist in the baseline. A builder cannot merely call the existing Stage1 `put_block` helper there: it requires existing Subchunk keys. New-chunk creation/extension must be solved explicitly or a verified empty area within existing chunks selected.
- Four-lane path cell totals using the current alternation (82 note events + repeaters + one unlit lamp per gap between repeaters): lane 1 = 335, lane 2 = 333, lane 3 = 341, lane 4 = 341 cells. This is geometry arithmetic, not proof of signal propagation.
- Do not build/package yet. Next design tasks: inspect available chunk topology and safe empty regions, define startup fan-out/turn geometry, map the 328 event coordinates and lamp relay coordinates, and write a fresh builder with strict no-overwrite checks. Final tests remain consolidated into one world/import/session.



## 2026-12-30 — Four-lane spatial coordinate candidate created

The user confirmed the working map is **superflat** and asked that this assumption be checked at the start of every future map-space analysis/build. Do not repeatedly ask the user to prove it; use it as the project baseline unless the map changes.

User-run read-only inspection of Stage 1 records confirmed four candidate rows:
- Z=-15, -11, -7, -3.
- For X=250..703, Y=1..4 contain zero non-air blocks on all four rows.
- At Y=-1 the inspected rows are grass substrate throughout this range; prior exceptions at the full scan range were only near X=2..22.
- At Y=0, the target range X=250..703 has no reported old structures; the previously observed exceptions are in the old sample/test area near X=0..190. Surface is mainly snow layer/air.
- The four rows are therefore suitable spatial candidates without disturbing the old Stage 1 tests.

Created `uploads/four_lane_spatial_layout_candidate.json` (commit 4235ad97cca3681dae255044bb876f533a56655a). It is a coordinate plan only, not a builder and not an in-game-verified circuit:
- All lanes begin with their first event note block at X=600 and progress toward -X.
- Lane rows: L1 Z=-15, L2 Z=-11, L3 Z=-7, L4 Z=-3.
- Event note blocks at Y=0, schedule-defined support blocks at Y=-1.
- Non-event relay nodes are `minecraft:redstone_lamp`, initially unlit; no quartz relay nodes in the signal path.
- Repeater facing candidate: east, output toward -X, based on the user's Stage 2 in-game pulse direction.
- Repeater delay state mapping: state = redstone_ticks - 1.
- Exact footprints:
  - L1 X=266..600: 82 event notes, 167 repeaters, 86 unlit lamp relays, 335 occupied positions.
  - L2 X=268..600: 82 event notes, 166 repeaters, 85 lamp relays, 333 positions.
  - L3 X=260..600: 82 event notes, 170 repeaters, 89 lamp relays, 341 positions.
  - L4 X=260..600: 82 event notes, 170 repeaters, 89 lamp relays, 341 positions.
- Total: 328 event notes, 673 repeaters, 349 lamp relays, 1,350 lane positions. Repeater-delay distribution remains 1 tick ×4, 2 ×56, 3 ×322, 4 ×291.
- Candidate start-input repeaters at X=601 are not included in lane counts. Proposed delays [1,1,1,3] ticks would preserve lane first-step offsets [0,0,0,2] only if all four receive the same source pulse simultaneously.
- **Unresolved and must not be presented as verified:** single-pulse source, fan-out to four lane inputs, pulse width/propagation, first-event calibration, and full-length cumulative timing. The start-input repeater/fan-out topology is deliberately marked unverified in the JSON.
- Do not build the 565-step spine hypothesis. The current coordinate candidate follows the verified 4-lane event-gap timing plan; test its pulse behavior and branch/fan-out in the same combined map before claiming MIDI playback works.
- Preserve all Stage 1 verified tests and all old artifacts. The user's railway remains external and is not part of the builder.


## 2026-12-30 — Single-observer four-lane fan-out geometry candidate

Updated `uploads/four_lane_spatial_layout_candidate.json` in commit 9c169a807e0a7cedbaa23fb0925cf309db4a70b1. This remains a coordinate/design candidate, not a builder or in-game verification.

Candidate fan-out:
- One observer at (611,0,-9), facing east, powered_bit=0; it watches one breakable stone trigger at (612,0,-9) and outputs toward -X.
- Observer output is adjacent to a redstone dust trunk at (610,0,-9).
- Common trunk: redstone wire at X=610, Y=0, Z=-15..-3.
- Four branch rows at Z=-15,-11,-7,-3; each has redstone wire X=602..609, Y=0.
- Each branch endpoint (602,0,Z) feeds the east-facing start repeater at (601,0,Z), which outputs toward -X into first event note block at (600,0,Z).
- Lane 1/2/3 start repeater delay: 1 redstone tick (state 0); Lane 4: 3 redstone ticks (state 2), intended to preserve the two-step initial offset.
- All dust should be encoded as `minecraft:redstone_wire` with initial `redstone_signal=0`; observer initial state is facing_direction=east, powered_bit=0; trigger block is stone. These definitions exist in the exact Bedrock 1.26.51 palette inventory.
- Candidate dust path lengths from observer output dust to endpoints: outer lanes 14, inner lanes 10. Assuming source dust power 15 and one strength lost per dust step, theoretical endpoint strength is 1 on outer lanes and 5 on inner lanes. This is only a static estimate.
- Critical risks: pulse transfer from observer into dust, dust propagation/update timing, whether the 14-step outer branches receive the short observer pulse, relative arrival skew, and whether all four start repeaters trigger exactly once. No game verification yet.
- Do not claim fan-out works until tested. Do not generate the full playback map as final until pulse/fan-out behavior is validated or the user explicitly accepts a one-shot integrated trial in the combined map.
- The user requires one combined test map and one import; if adding the fan-out test, integrate it into that final comprehensive map rather than producing a separate test world.


## 2026-12-30 — Combined-map test-region clearance and shortened fan-out candidate

User-run read-only inspection against `music_comprehensive_test_stage1_records.bin` confirmed all target cells clear in the confirmed superflat world:
- Pitch test strip: Z=0, X=230..354; Y=-1 grass_block, Y=0 snow_layer, Y=1..4 air; no unexpected or missing cells.
- Pulse/retrigger strip: Z=4, X=225..255; Y=-1 grass_block, Y=0 snow_layer, Y=1..4 air; no unexpected or missing cells.
- Startup center: Z=-9, X=602..612; Y=-1 grass_block, Y=0 snow_layer, Y=1..4 air; no unexpected or missing cells.
- Additional fan-out geometry inspection confirmed X=603, Z=-15..-3, plus observer/trigger positions (604,0,-9) and (605,0,-9), have grass substrate at Y=-1, snow layer at Y=0 and air at Y=1. The four lane rows already had clear inspected footprints through X=250..703, including branch endpoints at X=602.

The prior long fan-out candidate (observer X=611, trunk X=610, 10–14 dust steps) is superseded by a shorter geometry candidate:
- Observer (604,0,-9), facing east, output toward -X; breakable stone trigger (605,0,-9).
- Observer output dust at (603,0,-9); common dust trunk X=603, Z=-15..-3.
- Four one-cell branch endpoints at (602,0,Z) for Z=-15,-11,-7,-3; each feeds the east-facing lane input repeater at X=601. First note blocks remain X=600.
- Each endpoint is seven dust steps from the source dust by the static Manhattan-path estimate; assuming source dust strength 15, theoretical remaining strength is 8. This is only a static estimate, not Bedrock simulation or in-game verification.
- Lane input repeater delays remain 1,1,1,3 redstone ticks (states 0,0,0,2).
- User inspected the central trunk, observer and trigger terrain and confirmed all inspected cells have no unexpected blocks or missing Subchunks. Branch endpoint X=602 lies within the previously cleared lane strips.

Status remains geometry candidate only. Still unverified: observer pulse transfer into dust, seven-step branch pulse survival, actual branch update/arrival skew, all four start repeaters firing exactly once, lane-4 two-step offset, and full-length cumulative timing. The shortened fan-out is to be tested only inside the single consolidated comprehensive map; do not make a separate test world or claim it works before in-game validation.


## 2026-12-30 — Consolidated comprehensive-map layout manifest derived

Created `uploads/combined_comprehensive_test_layout_v1.json` (commit 6dd8b5dc429f47d0477e1ff4b610717a9dcacaa0). This is a deterministic coordinate manifest, not a builder or game verification.

The manifest derives all four lane event coordinates directly from the existing 4-lane timing plan and confirms each segment delay sum equals its schedule delta. It independently reconstructs:
- 328 event note blocks (82 per lane), 673 repeaters, 349 unlit redstone-lamp relays, 1,350 lane cells.
- Lane endpoints: L1 X=600..266 at Z=-15; L2 X=600..268 at Z=-11; L3 X=600..260 at Z=-7; L4 X=600..260 at Z=-3.
- Repeater delay state = redstone ticks - 1; all lanes face east/output -X.
- Pitch test: 25 independent harp note blocks, note values 0..24, at X=230+5*i, Z=0; each uses the already-tested Stage1 pattern of note block, east-facing repeater, redstone wire, and lever at 5-block spacing.
- Pulse/retrigger test: observer (246,0,4), stone trigger (247,0,4), repeaters X=245,243,241,239, note blocks X=244 and 240, unlit lamp relays X=242 and 238; dirt supports X=238..247 at Y=-1. This reuses the known Stage2 test topology but replaces quartz relays with unlit lamps.
- Shortened four-lane fan-out uses the inspected positions already recorded in the spatial candidate: observer (604,0,-9), trigger (605,0,-9), trunk X=603, branches X=602, lane input repeaters X=601.
- Existing Stage1 18-instrument sample area X=132..217,Z=0 is retained unchanged and is not to be rebuilt/retested.

A coordinate collision check across the new pitch, pulse, fan-out and four-lane structures passed (unique occupied Y=0/Y=-1 coordinates). The manifest status is layout-derived/count-verified only. The builder still needs strict target-footprint, Subchunk-key, palette-definition, Music Block Entity, source-record preservation and output round-trip checks. Do not call this built or in-game verified. Remaining in-game validation includes pulse/retrigger, fan-out, concurrency/isolation, all 328 playback events and cumulative timing.


## 2026-12-30 — Terrain finish scan and first consolidated builder draft

User-run read-only scan results:
- Continuous floor candidate Y=-2, X=260..600, Z=-16..-2: exactly 5,115 cells, all `minecraft:dirt`, no missing Subchunks or unexpected blocks. This is the intended quartz foundation footprint.
- Side wall candidate Z=-1, X=355..600: Y=-1 grass_block, Y=0 snow_layer, Y=1..3 air, all 246 cells per level present and expected. The intended three-block-high quartz wall is only Y=1..3, 738 blocks total.
- Opposite wall candidate Z=-17, X=355..600: all 246 cells were missing at every inspected Y=-1..3. Do not write there or generate missing Subchunks. Only the Z=-1 wall is planned.

Updated `uploads/combined_comprehensive_test_layout_v1.json` with `surface_finish` terrain scan evidence (layout commit 68e0e057fb1c44159c1b79a6baef7a7610cc3f23).

Created `uploads/build_combined_comprehensive_test.py` (latest commit 0381650e0419bb3bbec8c1b471b26de5cb1f9b99). It is a fresh builder draft based on Stage1 records and the combined manifest. It plans the quartz foundation/wall, 25 pitch positions, Stage2-derived pulse/retrigger module using unlit lamps, all 328 lane events/673 repeaters/349 unlit lamps, fan-out observer/bus/branches and four lane-start repeaters. It includes baseline terrain checks, coordinate collision rejection, exact schedule-event multiset comparison, timing-segment delay checks, Music entity cloning/coordinate/note validation, preservation checks for original Block Entity bytes and all non-target records, Subchunk decode/re-encode checks, and refuses pre-existing outputs.

Important status: builder source has been authored and reviewed for coordinate/source schema, but it has NOT yet been executed against the user's local files. It is not yet syntax/runtime verified, no records.bin has been generated, no new LevelDB or mcworld exists, and no new map has been imported. Before user execution, continue code review and static validation. Do not claim build PASS or game verification.


Builder draft follow-up review (2026-12-30):
- Latest builder commit: `60eee46e0df36ebaa087951fe038dcee7e2e1778`.
- Fixed event support palette lookup to use the `support:<block-name>` cache key.
- Added all four lane-start input repeaters from the fan-out branch records; these were missing from the first draft.
- Tightened serialized target block validation to compare full palette identity (name, states, version), not only the block name.
- Reviewed source/schema references and all planned target footprints. Still not executed on the user's Termux files; Python syntax/runtime and full build remain pending. Next safe step is download builder + three JSON inputs into fresh local paths and run `python -m py_compile` only. Do not execute the builder until syntax check is clean and the user is ready.


## Latest continuation override — adaptive MIDI engine audit (2026-12-30)

Read `ADAPTIVE_ENGINE_SOURCE_AUDIT_2026-12-30.md` before continuing. This is the latest source-review checkpoint for the adaptive MIDI-to-Bedrock pipeline. It records the reviewed MIDI parser/scheduler scripts, the complete 608-line combined Builder and its safety invariants, compact summaries of the old layout/timing JSON, and the exact spatial candidate/timing/schedule findings fetched from GitHub.

Important: the old four-lane candidate is for 328 triggers / 56.8879 seconds and is not the active new MIDI. The spatial plan uses note blocks + east-facing repeaters (output -X) + unlit redstone-lamp relay nodes; the preliminary timing JSON's quartz relay wording is inconsistent with the concrete spatial/combined layout. The old Builder remains fixed at four lanes, 328 triggers, 82 events per lane, and 81 segments per lane. Do not modify it or verified maps.

Next: continue with a read-only adaptive analysis of the current original MIDI `midi/愿戴荣光坠入天渊.mid`. Calculate quantized onset collision/concurrency under candidate timing resolutions and report note-range/timbre/controller limitations before writing any new scheduler or map builder. Use compact outputs and do not ask the user to repeat already supplied scripts or JSON summaries.


## Latest continuation override — active MIDI analysis complete (2026-12-30)

Read `ADAPTIVE_ENGINE_SOURCE_AUDIT_2026-12-30.md`. The current original MIDI has now been analyzed read-only. Key results: 2,589 paired notes; pitch 25..99 (57 unique); velocity 26..101; 344 CC64 pedal events; no Program Change; one 120 BPM tempo; full file length 257.940104 s (last note-off 247.5 s, controller tail to 257.938802 s). Under the old 0.1 s rounding rule there are 1,352 onset steps, maximum 6 events in one step, 650 colliding steps, and 1,887 events in collision steps. Thus a one-event-per-lane-per-step design needs at least 6 lanes at 0.1 s resolution. Old fixed 54..78 mapping covers 1,485 notes and leaves 1,104 outside. This is analysis only, not a generated schedule or verified build.

Next: implement a standalone read-only adaptive analyzer/report first, retaining all original note and controller events with stable IDs. Do not yet map pitches, choose timbres, quantize events into a final schedule, or build a map. The next analyzer must report exact source-event counts, timing, note pairing integrity, pedal/program/tempo data, concurrency at candidate grids, and unsupported note-block capabilities. Keep old scripts and verified maps untouched.


## Latest continuation override — adaptive analyzer added (2026-12-30)

A new independent read-only analyzer is now committed at `Projects/DeltaMusic/scripts/midi_analyzer_adaptive.py`. Read `ADAPTIVE_ENGINE_SOURCE_AUDIT_2026-12-30.md` for full source audit, spatial-layout derivation, active MIDI analysis, and analyzer test results. The analyzer passed syntax and functional tests here against the exact MIDI SHA, but the user has not yet run it in Termux.

Next action: have the user download/copy this single script into `~/DeltaMusic/scripts/` and run it against `~/DeltaMusic/midi/愿戴荣光坠入天渊.mid`. It should create a new `output/adaptive/<name>_<sha>/` directory containing `source_events.jsonl`, `notes.jsonl`, and `analysis_report.json`. Do not overwrite any existing output. After confirming the Termux output matches, proceed to capability report and adaptive planning; do not generate a schedule or map yet.


## 2026-12-30 — Termux analyzer validation passed

The user ran `midi_analyzer_adaptive.py` on the phone successfully after syntax compilation. Exact source SHA matched; 5,526 raw events, 2,589 paired notes, zero unmatched note-ons/offs. Type 1, 2 tracks, 257.940104 s, pitch 25..99 / 57 unique, CC64=344, Program Changes=0. Candidate grids 0.1/0.05/0.025/0.02 s all have maximum six onsets per step; collision steps respectively 650/596/545/535. Mean absolute timing errors respectively 0.024846/0.012613/0.006270/0.004988 s. Output lives at `output/adaptive/愿戴荣光坠入天渊_4a4b0e4a/`. See `ADAPTIVE_ENGINE_SOURCE_AUDIT_2026-12-30.md` for exact validation record.

Next: inspect the generated report/ledgers as needed, then implement a separate read-only capability and adaptive-planning stage. Do not map or drop out-of-range notes, quantize final timing, or generate a map until the plan and all limitations are reviewed.


## Latest continuation — capability planner added (2026-12-30)

New script: `Projects/DeltaMusic/scripts/midi_capability_planner.py`, current blob `058a7006332eccef4d310284777af7519befa50d`. It consumes the analyzer output directory and emits a read-only capability report plus a balanced preliminary lane feasibility file. It does not emit a final schedule or map. The source-grounded pitch coverage and timing/lane conclusions are recorded in `ADAPTIVE_ENGINE_SOURCE_AUDIT_2026-12-30.md`.

Next user action: download the planner into `~/DeltaMusic/scripts/` and run it on `~/DeltaMusic/output/adaptive/愿戴荣光坠入天渊_4a4b0e4a`. Expected console summary should report 2,584 exact-pitch events, 5 unsupported low notes (25×2, 27×1, 29×2), six lanes, balanced lane counts near 431/432, and valid minimum one-step lane spacing. User-side run is pending; do not claim Termux validation until confirmed.
