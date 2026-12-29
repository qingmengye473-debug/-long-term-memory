# DeltaMusic Experiment Log

## 2026-12-29 — Sample world LevelDB and palette inspection
- Original uploaded archive copied to `input/template_original.zip`; ZIP integrity passed. Original world extracted to `work/template_original/uyaqKonPSFc=/`.
- Original database is preserved read-only. A separate scan copy was used for parsing; no LevelDB writer was run against the original database.
- Manual SSTable parse: 12 data blocks, 3641 records, no errors; important tags include 0x2f Subchunk and 0x31 Block Entity.
- Manual WAL parse: 130 physical records, CRC valid for all 130; 98 logical WriteBatches, 737 Put operations, 103 Deletes; sequence range 3642–4481; no structural anomalies.
- Merged SST + WAL: 3296 live keys, including 1555 Subchunk records and 7 Block Entity records.
- Extracted palette output `output/template_scan_palette_blocks.jsonl`: 1555 Subchunks parsed, 47 distinct block names counted by palette-entry occurrence, zero errors.
- World bounds: 311 chunks; chunk X -9..11, chunk Z -10..8; Subchunk Y -4..0. World-coordinate bounding box is X -144..191, Z -160..143, but chunks may be sparse inside it.
- Global non-air block scan previously counted 43 actual note blocks, 26 redstone wires, 16 unpowered repeaters, and 12 pistons. These are actual block counts, not palette-entry counts.
- Local coordinate export for X -4..10, Y -4..4, Z -5..12 contains 1349 block positions. The visible original redstone test arrangement is mainly at Y=0 around X=0..10 and Z=-5..4; terrain surface is around Y=-1 with snow layer at Y=0.
- **Decoder finding:** `template_scan_world_records.jsonl` stores raw merged LevelDB records (`key`, `seq`, `tag`, hex `value`), not decoded block names. Searching it for `name` returned zero and must be discarded as an invalid scan.
- **Decoder finding:** `template_scan_palette_blocks.jsonl` stores `key`, `subchunk_y`, and palette storages with `bits` and `blocks` entries (`name`, `states`). The palette list alone does not map actual block states to coordinates because the packed 4096 palette indices were skipped and not saved.
- Inspected `scripts/extract_template_scan_palettes.py`: it reads version/storage count, starts at byte offset 3, reads each storage header, skips packed words for nonzero bit widths, then parses palette NBT. It currently writes only palette entries and does not decode or export packed indices.
- **NEXT EXPERIMENT:** Modify a separate decoder script to retain packed words and unpack palette indices for each of 4096 local block positions per storage; map indices to palette entries and world coordinates. Output to a new file, leaving original DB and existing scan outputs untouched.
- **NOT YET DONE:** Exact coordinates for all 43 note blocks and redstone components have not yet been recovered from packed palette indices.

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
- **PRESERVATION** — Keep the verified repeater test world unchanged; create a separate prototype output.
- **NEXT** — Inspect existing world-writer interfaces and prototype scripts, then implement a separate four-lane corridor/pulse prototype.
- **NOT YET BUILT OR VERIFIED** — No corridor prototype or pulse circuit has been generated or tested yet.
