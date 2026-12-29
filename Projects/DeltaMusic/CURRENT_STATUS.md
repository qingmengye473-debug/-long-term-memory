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
- **VERIFIED BY USER** — `build_trigger_schedule_instruments.py` generated `output/redstone_trigger_schedule_instruments.json`: 328 events → 328 triggers, 0 merged duplicates, 248 time steps, max concurrency 4. Distribution: 192 steps with 1 trigger, 40 with 2, 8 with 3, 8 with 4. Instrument totals: Harp 262, Guitar 66.
- **LIMITATION** — Mapping and schedule generation are validated; actual Harp/Guitar timbres, pulse circuitry, and full playback remain unverified in game.

## Sample world inspection and LevelDB decoding (2026-12-29)
- **VERIFIED** — Original uploaded sample archive copied to `input/template_original.zip`; ZIP integrity passed. Extracted original world under `work/template_original/uyaqKonPSFc=/`, database at `db/`.
- **PRESERVATION** — Original extracted database is read-only. Do not open it with LevelDB tools or write to it. All parsing uses separate scan copies and Python byte readers.
- **VERIFIED** — Manual SSTable parse: 12 data blocks, 3641 records, no parse errors; key tags include 0x2f Subchunk and 0x31 Block Entity.
- **VERIFIED** — Manual WAL/log parse: 130 physical records, all CRCs valid; 98 logical WriteBatches, 737 Put operations, 103 Deletes; sequence range 3642–4481; no structural errors.
- **VERIFIED** — SST + log merge output: `output/template_scan_world_records.jsonl`; 3641 SST records + 840 log operations → 3296 live keys, including 1555 Subchunk records and 7 Block Entity records.
- **VERIFIED** — Palette extraction output: `output/template_scan_palette_blocks.jsonl`; 1555 Subchunks parsed, 47 distinct block names counted by palette entries, zero errors.
- **IMPORTANT FORMAT DETAIL** — Each merged world record is a LevelDB record with fields such as `key`, `seq`, `tag`, and hex `value`; it does not contain a decoded block `name`. A scan that checks `record["name"]` against this file will find zero blocks and is invalid.
- **IMPORTANT FORMAT DETAIL** — Each palette output record contains `key`, `subchunk_y`, and `palettes`; each storage palette has `bits` and `blocks`, where each block entry has `name` and `states`. This lists possible palette entries but does not preserve the 4096 packed block-state indices, so it cannot identify actual block coordinates by itself.
- **NEXT PARSING STEP** — Extend the Subchunk decoder to retain/decode packed block-state words and map each of the 4096 local positions to its palette index, then convert local positions plus chunk coordinates and subchunk Y to world coordinates. Use a new output file; do not overwrite existing scan outputs.
- **VERIFIED** — The sample world has 311 Subchunk-bearing chunks; chunk X range -9..11, chunk Z range -10..8, Subchunk Y values -4..0. Bounding world-coordinate ranges are X -144..191 and Z -160..143; this is only the bounding box and does not imply every chunk inside it exists.
- **VERIFIED** — Full-world non-air block counts include 43 actual note blocks, 26 redstone wire, 16 unpowered repeaters, 12 pistons, and other redstone components. Palette-entry counts must not be confused with actual placed-block counts.
- **VERIFIED** — A local sample-region export covers X -4..10, Y -4..4, Z -5..12 (1349 exported block coordinates). Existing test circuitry in that region is around X 0..10, Z -5..4, mostly Y=0; surface is around Y=-1 with snow layers at Y=0.
- **NOT YET VERIFIED** — Exact world coordinates of all 43 note blocks and all redstone components have not yet been decoded from the packed palette indices. The first global component scan incorrectly searched merged records for a `name` field and returned zero; discard that result.
- **SCRIPT INSPECTED** — `scripts/extract_template_scan_palettes.py` currently reads Subchunk version/storage headers, skips packed words to reach palette NBT, and writes palette entries only. It does not currently export the packed indices. Its current output must not be treated as a coordinate-level block scan.

## Four-lane quartz music corridor design (selected; implementation pending)
- Four parallel trigger lanes; dynamically assign each time-step's events to available lanes. Do not permanently bind lanes to instruments.
- At a slot with a note, place its note block and corresponding instrument support block directly underneath.
- Empty slots use `minecraft:quartz_block` placeholders.
- Add one continuous quartz-block foundation layer below the complete structure for a uniform underside.
- Add a three-block-high quartz side wall along both sides of the full corridor.
- Quartz blocks are placeholders/foundation/walls only; never replace the correct instrument support block directly under an active note block.
- Build the new prototype as a separate output; never overwrite the verified repeater test world.
- **NOT YET BUILT OR VERIFIED** — No corridor or pulse test world has been generated yet.

## Working rules
- Final music map must use pure redstone only; no command-block/script playback.
- Redstone dust must not directly connect to note blocks; use a repeater facing the note block.
- In the tested Bedrock 26.51 palette, repeater state east physically outputs west.
- Preserve the original 56.8879-second duration.
- Do not claim full playback success until tested in Bedrock 26.51.
