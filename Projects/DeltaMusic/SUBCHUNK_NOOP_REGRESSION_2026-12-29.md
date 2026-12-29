# DeltaMusic — Subchunk no-op regression confirmation (2026-12-29)

## Verified result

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

## Next step

Before any mutation test or integration, inspect the current exact source of `scripts/subchunk_editor.py` and relevant test harnesses. Then run/extend isolated tests for Palette insertion and deduplication, packed-index remapping, bit-width growth, bits=0-to-nonzero transition, and preservation of all untouched coordinates and raw Palette NBT. Do not write to the original LevelDB, overwrite verified candidate worlds, or modify existing test artifacts.
