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

The user requests concise, step-by-step Termux instructions and no repeated progress updates before a verifiable result. Do not guess unseen file structures or claim background work between chats.
