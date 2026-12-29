# DeltaMusic — Subchunk no-op and mutation regression confirmation (2026-12-29)

## Verified no-op result

The user ran the repository's existing test harness:

```bash
python scripts/test_subchunk_editor_roundtrip.py
```

Output:

- Subchunk tests: 1,555
- Layer total: 1,555
- Multi-layer Subchunks: 0
- Bit-width distribution: `{0: 622, 1: 337, 2: 588, 3: 3, 4: 2, 5: 1, 6: 2}`
- Failures: 0
- `RESULT: PASS`

The harness imports the actual `decode_subchunk` from `subchunk_encoder.py` and `encode_subchunk` from `subchunk_editor.py`, reads `output/template_scan_world_records.jsonl`, rebuilds each Subchunk in memory, and compares the result byte-for-byte with the original value. It contains no file-writing operations.

## Confirmed bits=0 behavior

Inspection of the actual `scripts/subchunk_encoder.py` source (lines 14–47) confirms:

- When `bits == 0`: `indices = [0] * 4096`, `count = 1`, `packed = b""`, `count_raw = b""`.
- The 4-byte Palette count is read only inside the `bits > 0` branch.
- Therefore the current decoder does not have the previously suspected unconditional-count-read bug.
- `scripts/subchunk_editor.py` imports `decode_subchunk` from `subchunk_encoder`; no V2 module is needed for this issue.
- Do not change these existing files solely to address bits=0.

An independent corrected in-memory parser/encoder test also passed 1,555/1,555 byte-identical round trips, including all 622 bits=0 layers.

## Verified real mutation regression

The user ran `python scripts/test_subchunk_editor_regression.py` against real source Subchunks. All seven bit widths passed:

| Old bits | New bits | Palette count | Result |
|---:|---:|---:|---|
| 0 | 1 | 1→2 | PASS |
| 1 | 2 | 2→3 | PASS |
| 2 | 2 | 3→4 | PASS |
| 3 | 3 | 7→8 | PASS |
| 4 | 4 | 15→16 | PASS |
| 5 | 5 | 28→28 (reuse) | PASS |
| 6 | 6 | 63→63 (reuse) | PASS |

The test inserts or reuses the real quartz block definition, encodes and decodes, then verifies semantic identity at all 4,096 positions. It also reverses the full Palette order and verifies all 4,096 positions again. Failures: 0; `RESULT: PASS`.

The user also ran `python scripts/test_subchunk_editor_real.py`:

- Selected real Subchunk key: `00000000000000002ffc`
- Layer 0, old bits 1 → new bits 2
- Inserted quartz block at index 0, Palette index 2
- Encoded length: 644 → 1,232 bytes
- All 4,095 untouched positions retained their original block semantics
- `RESULT: PASS`

## Cross-Chunk foundation batch test — source inspected, execution pending

The user supplied the complete source of `scripts/test_cross_chunk_batch.py`. Source inspection confirms it is an in-memory test and has no file-writing calls.

It:
- Reads `output/palette_raw_inventory.json` and `output/template_scan_world_records.jsonl`.
- Uses the real quartz definition: `minecraft:quartz_block`, states `{"pillar_axis":"y"}`, version `18168865`.
- Selects exactly eight existing Y=0 Subchunks for Chunk X=8..11 and Z=-1/0.
- Checks all eight chunks exist, each Subchunk has one layer, and palette type is standard (0).
- Applies 576 target edits for world X=128..191, Z=-4..4, Y=0, using local index `lx * 256 + lz * 16`.
- Encodes and decodes each edited Subchunk in memory.
- Verifies all 576 target positions resolve to the quartz identity.
- Verifies all other 31,? positions remain semantically unchanged. Exact expected count is `8 * 4096 - 576 = 32,192`.
- Verifies each new raw Palette-entry list retains the original entries as an unchanged prefix.
- Asserts 576 modified positions and 32,192 untouched positions, for 32,768 total checked positions.

Important: the user has only shown the test source; they have NOT run it yet. Do not mark this cross-Chunk test as passed until the user executes `python scripts/test_cross_chunk_batch.py` and provides a successful result.

## Next step

Ask the user to run:

```bash
cd ~/DeltaMusic
python scripts/test_cross_chunk_batch.py
```

Review the actual output before marking the 8-Chunk / 576-block foundation mutation test as PASS.

Do not write to the original LevelDB, overwrite verified candidate worlds, or modify existing test artifacts.