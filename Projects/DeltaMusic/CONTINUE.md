# Continue DeltaMusic Work

When resuming this project:

1. Confirm the target remains Bedrock 26.51.
2. Read `CURRENT_STATUS.md`, `BLOCK_DATA.md`, `EXPERIMENT_LOG.md`, `SCRIPTS.md`, and `TODO.md` before making project changes.
3. Read `DATABASE_WRITER_2026-12-29.md` for the latest verified LevelDB writer milestone and exact comparison hashes.
4. Retrieve the latest project files/scripts and the most recent user-run output before editing.
5. Re-verify palette/block-state assumptions against actual world data. Never infer missing state values from neighboring palette indices.
6. Next implementation task: build an isolated in-memory record-set integration/auditor from `output/template_scan_world_records.jsonl`. Preserve all non-target records byte-for-byte; edit only the confirmed corridor Subchunks and corresponding Block Entity chunks; create a Music entity for every placed note block; audit keys, tags, chunk ownership, and before/after hashes.
7. Only after in-memory integration and audits pass, export a fresh binary record set and use `scripts/world_writer_generic` with a new, nonexistent output path.
8. Keep the original sample DB read-only, and never overwrite the verified candidate map or any prior test world.
9. Test generated output in Bedrock 26.51. Distinguish successful file generation from in-game compatibility and full MIDI playback.
10. Update relevant memory documents with commands, exact outputs, and confidence labels.

## Latest correction — Subchunk key format (2026-12-29)

Read `SUBCHUNK_KEY_CORRECTION_2026-12-29.md` before parsing or editing Subchunk records. The 10-byte key is:
- bytes 0..3: signed little-endian Chunk X
- bytes 4..7: signed little-endian Chunk Z
- byte 8: fixed marker `0x2f`
- byte 9: signed Subchunk Y

The final byte is Subchunk Y, **not** a record type. The Value byte 2 stores the same signed Subchunk Y and must match Key byte 9. For target Y=0, require `len(key)==10`, `key[8]==0x2f`, and `key[9]==0`. The eight target chunks (X=8..11, Z=-1..0) all passed KeyY=0 / ValueY=0 verification. Do not reuse the earlier mistaken interpretation of suffixes 0xFC..0xFF as four record types.

The user requests concise, step-by-step Termux instructions and no repeated progress updates before a verifiable result. Do not guess unseen file structures or claim background work between chats.
