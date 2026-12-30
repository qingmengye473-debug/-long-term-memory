# DeltaMusic — comprehensive test map Stage 1 verified (2026-12-30)

## Build and packaging — VERIFIED FROM USER-RUN TERMUX OUTPUT

- Source records: `work/template_64_chunk_records.bin`, 3,936 records.
- Builder: `scripts/build_comprehensive_stage1.py`.
- Modified Subchunks: 12.
- Added Music Block Entities: 18.
- Entity coordinate and note=0 validation: 18/18.
- Resulting record count: 3,942.
- Output records: `work/music_comprehensive_test_stage1_records.bin`.
- Report: `work/music_comprehensive_test_stage1_report.json`.
- New independent world directory: `work/music_comprehensive_test_stage1`.
- Generic writer: `scripts/world_writer_generic "$BIN" "$STAGE/db"`.
- Database writer output: 3,942 records read, 3,942 written, 3,942 Key/Value pairs matched byte-for-byte after reopening; PASS.
- Packaged world: `work/output/DeltaMusic_Comprehensive_Stage1.mcworld`.
- Package contains 13 files, size 1,612,701 bytes; ZIP integrity PASS.
- User imported the world into Minecraft Bedrock 26.51 and saw all 18 test positions.

## In-game timbre verification — VERIFIED BY USER

All 18/18 positions were individually triggered and heard by the user. Every timbre matched the expected instrument:

| X | Support | Expected / observed |
|---:|---|---|
| 132 | light_blue_wool | Guitar |
| 137 | cherry_planks | Bass |
| 142 | dirt | Harp |
| 147 | stone_bricks | Bass Drum |
| 152 | yellow_concrete_powder | Snare |
| 157 | sea_lantern | Hi-hat |
| 162 | soul_sand | Cow Bell |
| 167 | pumpkin | Didgeridoo |
| 172 | emerald_block | Bit |
| 177 | iron_block | Iron Xylophone |
| 182 | hay_block | Banjo |
| 187 | glowstone | Pling |
| 192 | waxed_copper | Trumpet |
| 197 | clay | Flute |
| 202 | packed_ice | Chime |
| 207 | bone_block | Xylophone (user described as a wooden-fish-drum-like sound) |
| 212 | gold_block | Bell |
| 217 | air | Default Harp; confirmed same timbre as dirt-supported Harp |

The layout places the note block at Y=0, support at Y=-1, and all test positions at Z=0. Each position has its own lever, redstone wire, and repeater; the note block is triggered by the repeater output. The user's observations confirm successful audible triggering of each position.

## What this does and does not prove

**Proven:** Stage 1 world imports; 18 test structures are present; all 17 actual instrument timbres and the intentional air comparison sound as expected in Bedrock 26.51.

**Not yet proven:** short-pulse reliability, rapid repeated retrigger, four-lane concurrency, lane isolation/no crosstalk, long-duration stability, quartz placeholder/foundation/wall behavior, and full MIDI playback.

## Remaining modules to integrate into the same map

1. Pitch values 0–24.
2. Short-pulse test.
3. Repeated-retrigger test.
4. Four-lane simultaneous concurrency.
5. Adjacent-lane isolation / no crosstalk.
6. Quartz placeholders, continuous foundation, and three-block-high side walls.
7. Full MIDI playback: 328 triggers, 248 onset steps, 565 timeline steps, 56.8879 seconds, four-lane dynamic allocation. Do not merge distinct notes or compress timing.

Keep one straight X-axis corridor, generous module spacing, consistent orientation/elevation, and clear labels. Every note block must be triggered by the output side of a repeater; dust must not directly trigger a note block. Extend the independent Stage 1 map along X if required.

## Preservation and next-step rules

- Preserve the original sample DB, `work/template_64_chunk_test`, `work/music_comprehensive_test`, and the imported Stage 1 package.
- Build from the Stage 1 records in memory; audit all edited Subchunks and Block Entity records before writing.
- Use a new nonexistent staging directory and a new package filename.
- Do not use legacy builders unchanged.
- Report structural build, DB round-trip, package integrity, and in-game behavior as separate confidence levels.
