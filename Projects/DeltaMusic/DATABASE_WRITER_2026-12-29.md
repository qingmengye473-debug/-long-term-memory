# DeltaMusic — Generic LevelDB Writer Milestone (2026-12-29)

## Verified environment
- Termux target is Android AArch64.
- Clang 21.1.8 is installed.
- LevelDB header exists at `$PREFIX/include/leveldb/db.h`.
- Shared library exists at `$PREFIX/lib/libleveldb.so`.
- Existing writer ELF declares `libleveldb.so`, `libc++_shared.so`, `libdl.so`, `libm.so`, and `libc.so`.

## New generic writer
- Added `scripts/world_writer_generic.cpp` and compiled `scripts/world_writer_generic` using:
  `clang++ -std=c++17 -O2 scripts/world_writer_generic.cpp -o scripts/world_writer_generic -lleveldb`
- Program usage: `world_writer_generic <records.bin> <new_database_path>`.
- It checks input file existence, non-empty records, record length bounds, strict bytewise key ordering/uniqueness, and truncated input; refuses an existing output path.
- It writes records to a new LevelDB, closes it, reopens it, and compares every key/value plus iterator completion/status.

## Verified roundtrip
Command:
```sh
cd ~/DeltaMusic
mkdir -p work/template_leveldb_generic_test
scripts/world_writer_generic work/template_leveldb_records.bin work/template_leveldb_generic_test/db
```
User-observed output:
- Input records: 3296
- Input validation: PASS
- Written records: 3296
- Exact key/value comparisons: 3296
- Final: `PASS：全部Key和Value逐字节一致`

Generated DB inventory:
- `000005.ldb` ~1.3 MB
- `000006.log` 0 bytes
- `CURRENT` 16 bytes
- `LOCK` 0 bytes
- `LOG` 313 bytes
- `LOG.old` 169 bytes
- `MANIFEST-000004` 93 bytes

## Comparison with the in-game verified candidate DB
Compared `work/template_leveldb_generic_test/db` against `work/template_bedrock_candidate/db`:
- SST SHA256 on both sides: `414ecc174da71a6eafe08a6dc101c0b223dc1e369c56310845069a719513b3a1`
- MANIFEST SHA256 on both sides: `f6d78afe47210c2302943f8a1240db5b0da30771217efd9c23a325568f519ae5`
- `cmp` on both CURRENT files returned no difference.
This establishes byte-identical core DB files for the unchanged 3296-record sample dataset. It does NOT yet prove that arbitrary modified datasets or generated music worlds are Bedrock-compatible.

## Next task
Design an isolated record-set builder/auditor based on `output/template_scan_world_records.jsonl`:
1. Preserve every original record outside the intended target Subchunks and target Block Entity chunks byte-for-byte.
2. Modify only the confirmed corridor at X=128..191, Z=-4..4, Y=0..2, retaining Y=-1 grass blocks.
3. Add a Music Block Entity for every placed note block; preserve all 83 original entities and all 40 non-Music entities.
4. Audit duplicate keys, strict key ordering, record tags, chunk ownership, Subchunk decode/re-encode, and before/after record hashes.
5. Only after in-memory integration and audits pass, export a new binary record set and write to a fresh LevelDB path. Never overwrite the original sample DB, the in-game verified candidate, or any prior test world.

## Non-negotiable safety
- Never guess data structures, JSON fields, coordinates, or binary formats; inspect actual files/scripts first.
- Original sample DB is read-only.
- All outputs must use fresh isolated paths and refuse overwrite.
- Do not claim game compatibility or full MIDI playback until tested in Bedrock 26.51.
