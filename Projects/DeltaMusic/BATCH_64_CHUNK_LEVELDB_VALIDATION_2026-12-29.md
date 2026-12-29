# DeltaMusic — 64-Chunk LevelDB write validation (2026-12-29)

## Completed and verified by the user

- Generated `work/template_64_chunk_records.bin` with `scripts/build_64_chunk_records.py`.
- Original merged world records: 3,296.
- New chunk columns: 64, covering Chunk X=12..43 and Z=-1,0.
- Added records: 640 (10 per chunk: five Subchunks at Y=-4..0 and five metadata records with tags 0x2b, 0x2c, 0x35, 0x3f, 0x40).
- Combined record count: 3,936.
- Generated surface Subchunk: 256 ordinary snow-layer blocks at local Y=0 and 3,840 air blocks at Y=1..15.
- Four lower Subchunks reused from the validated template.
- Original 3,296 key/value records preserved byte-for-byte.
- Record uniqueness, strict ordering, surface encode/decode, and binary readback all passed.
- Binary record file size: 1,518,627 bytes.
- Ran `scripts/world_writer_generic work/template_64_chunk_records.bin work/template_64_chunk_db`.
- Writer output: input records 3,936; input validation PASS; written records 3,936; exact key/value readback matches 3,936/3,936; final PASS.

## Next steps

1. Clone the already Bedrock-validated base world `work/template_bedrock_candidate` into a new independent directory `work/template_64_chunk_test`; refuse to overwrite if it exists.
2. Replace only the clone's database with `work/template_64_chunk_db`, keeping a backup of the clone's original DB. Do not include the backup in the packaged world.
3. Audit world metadata and database files, package a separate `work/output/DeltaMusic_64_Chunk_Test.mcworld`, and verify ZIP integrity and file contents.
4. User imports the package into Minecraft Bedrock 1.26.51 and checks representative new chunks across X=12..43 and both Z rows.
5. Do not proceed to the long MIDI corridor until the 64-chunk region has been confirmed in-game.

## Preservation constraints

- Never modify the original user-provided sample map/database.
- Never overwrite `work/template_bedrock_candidate`, `work/template_single_chunk_test`, existing verified packages, or other test artifacts.
- All further work must use fresh independent paths and inspect actual files before modifying them.
- The 64-chunk world has passed generic LevelDB write/readback, but native Bedrock loading of this 64-chunk extension is not yet verified.
