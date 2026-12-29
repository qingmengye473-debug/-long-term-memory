# DeltaMusic — Subchunk Key Coordinate Correction (2026-12-29)

## VERIFIED BY USER OUTPUT

The 10-byte Bedrock Subchunk key layout is:

| Bytes | Meaning |
|---|---|
| 0..3 | Chunk X, little-endian signed int32 |
| 4..7 | Chunk Z, little-endian signed int32 |
| 8 | Fixed Subchunk key marker `0x2f` |
| 9 | Signed int8 Subchunk Y |

The previous interpretation was wrong: the final key byte is **not** a record-type suffix. Values `0xfc`, `0xfd`, `0xfe`, and `0xff` in byte 9 encode Subchunk Y values -4, -3, -2, and -1. Subchunk Y=0 is key suffix `2f00`.

The Subchunk Value stores its signed Subchunk Y in byte 2. Always cross-check `value[2]` against `key[9]`.

The user's decoder source confirms:
- It filters `len(key) == 10 and key[8] == 0x2f`.
- It reads `sy = struct.unpack_from("b", data, 2)[0]`.
- It reads Chunk X/Z from `struct.unpack_from("<ii", key, 0)`.

## Target corridor verification

Target chunks: X=8..11, Z=-1..0 (8 chunks total), target Subchunk Y=0.

All 8 target records were found and passed `key[9] == 0` and `value[2] == 0`:
- (8,0): 1252 bytes
- (8,-1): 1252 bytes
- (9,0): 1252 bytes
- (9,-1): 1252 bytes
- (10,0): 1252 bytes
- (10,-1): 655 bytes
- (11,0): 1252 bytes
- (11,-1): 1252 bytes

Seven records are 1252 bytes; Chunk (10,-1) is 655 bytes, consistent with its previously verified 1-bit / 2-entry palette versus the other seven 2-bit / 3-entry palettes. This length difference is not itself an error.

## Correction to prior notes

Do not describe `0xfc`..`0xff` as four Subchunk record types. They are Subchunk Y values encoded in the final key byte. Do not filter target Y=0 by `key[-1] in {0xfc,0xfd,0xfe,0xff}`; filter `len(key)==10`, `key[8]==0x2f`, and `key[9]==0`.

## Next work

Continue with an isolated in-memory record-set integration/auditor based on `output/template_scan_world_records.jsonl`. Preserve all non-target records byte-for-byte; edit only confirmed target Subchunks and corresponding Block Entity chunks. Before editing, inspect actual script/data structures. Never write to the original sample DB or overwrite the verified candidate map or prior test worlds.
