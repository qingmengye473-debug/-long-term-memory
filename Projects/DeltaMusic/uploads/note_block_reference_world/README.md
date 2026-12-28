# Note-block reference world upload

Upload the original Minecraft Bedrock world archive here.

Preferred file:
- The complete original `.mcworld` or `.zip` archive for the existing world named `红石方块示范`.
- Do not extract or re-compress individual database files; preserve the complete archive, especially the full `db/` directory.
- If GitHub's web upload rejects a large archive, use Git LFS or send the archive through the ChatGPT conversation instead.

Purpose:
- Reinspect all LevelDB records and sequence versions.
- Find every note-block subchunk and BlockEntity.
- Extract each note block's coordinates, pitch value, and supporting block/instrument.
- Build the Bedrock 26.51 note-block pitch/instrument reference table.

The screenshot supplied by the user shows the note-block array in this same world near player position `(5, 14, -25)`. The earlier parser did not find it; that is an unresolved extraction issue, not proof that the blocks are absent.
