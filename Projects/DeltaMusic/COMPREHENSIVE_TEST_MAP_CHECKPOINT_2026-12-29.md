# DeltaMusic — comprehensive music test map checkpoint (2026-12-29)

## Verified from the user's Termux output

- The source `work/template_64_chunk_test` exists. Its DB directory contains `000005.ldb` (~1.5 MiB), zero-byte `000006.log`, `CURRENT` (16 B), zero-byte `LOCK`, `LOG`, `LOG.old`, and `MANIFEST-000004` (93 B).
- `work/template_64_chunk_test/db_original_backup` exists and must remain untouched.
- Available filesystem space at inspection: 58 GiB.
- User created `work/music_comprehensive_test` with `cp -a work/template_64_chunk_test`. `diff -qr` returned no differences and printed `COPY PASS`; both directories were 2.9 MiB. This is now the independent working copy. The source 64-Chunk world is not to be edited.
- The merged original-template JSONL schema is `key, seq, tag, value`. A 9-byte key ending `2b` with tag 43 is a Data3D record, not a Subchunk.
- User's read-only count of `output/template_scan_world_records.jsonl`: 1,555 Subchunk records, 0 parse errors; original scan Chunk X=-9..11, Z=-10..8, Subchunk Y=-4..0, 311 chunks total; 8 chunks in original target X=8..11/Z=-1..0. **This is the original-template scan, not the expanded working copy.**
- The expanded baseline already contains the original 8 chunks plus 64 added chunks (X=12..43, Z=-1/0), i.e. 72 chunks in the expanded corridor region. User previously imported this 64-Chunk world into Bedrock 1.26.51 and confirmed it loaded correctly. Do not repeat that test.

## Fixed redstone design rule (reconfirmed by user)

Every note block in the redstone test design must be driven by the **output side of a repeater**. This is mandatory. Do not use direct redstone-dust-to-note-block triggering as the intended circuit.

## One-map test requirements

All remaining music/redstone tests must be in one independent Bedrock 26.51 world, laid out in one straight X-axis corridor with consistent orientation/elevation, clear spacing, and labels. Do not split tests across worlds.

Required modules, in order:
1. 17 actual instrument timbres + intentional air comparison.
2. Pitch values 0–24.
3. Short pulse.
4. Repeated retrigger.
5. Four-lane simultaneous concurrency.
6. Adjacent-lane isolation / no crosstalk.
7. Quartz placeholders, continuous foundation, and three-block-high side walls.
8. Full MIDI playback.

MIDI source schedule: 328 triggers, 248 onset steps, 56.8879 seconds, maximum simultaneous distinct note blocks 4. Do not assume one block per 565 timeline steps is the final physical footprint until the repeater circuit and timing layout are dimensioned.

## Next action

Read-only inventory of the actual LevelDB in `work/music_comprehensive_test/db` is required to establish its expanded chunk bounds and available Subchunk coordinates. Do not use the original-template JSONL alone to infer the copied world's bounds. Do not open the original sample DB with a LevelDB reader/writer.

After confirming the working-copy record inventory, calculate the available X-axis build area and the exact footprint of each repeater-driven test module. If the area is insufficient, extend only the independent working copy, using a fresh staging destination and byte-preservation checks. No blocks have yet been changed in the comprehensive test copy, and no new circuit behavior has been tested in-game.

## Safety and workflow

- Preserve the original sample DB, verified baseline candidate, 64-Chunk source world, DB backup, and old test artifacts.
- Do not run legacy builders unchanged.
- Use `subchunk_encoder.decode_subchunk` for decoding and `subchunk_editor.encode_subchunk` for modified Subchunk encoding.
- Build and audit all records in memory before any LevelDB write.
- Report only verified results; give the user one concise Termux command at a time.


## User clarification — use space generously; no compression target (2026-12-29)

The user corrected a mistaken implication in the prior planning note: the 64-Chunk extension is already complete and Bedrock 1.26.51 verified. Layout sizing is for exact module boundaries and coordinates only, **not** to conserve space. Do not squeeze modules, reduce inter-module gaps, shorten the MIDI timeline, or omit tests to fit the current region. Use generous clear spacing and full circuit footprints. If the working copy needs more room, extend that independent copy further along X; do not compress the design. Keep all eight modules in the same one-map straight X-axis corridor. The existing 64-Chunk extension must not be re-run as if pending.
