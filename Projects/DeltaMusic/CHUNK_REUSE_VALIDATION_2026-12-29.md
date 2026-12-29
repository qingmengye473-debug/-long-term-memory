# DeltaMusic — Cross-Chunk Subchunk Reuse Validation

Date: 2026-12-29

## Verified result

A read-only test over the eight existing template chunks (X=8..11, Z=-1/0) confirmed that each of the four lower Subchunk layers has exactly one byte representation across all eight chunks:

- Y=-4: 644 bytes, SHA256 prefix `7ec775470e7c1177`
- Y=-3: 56 bytes, SHA256 prefix `0d8698b508a2bf7d`
- Y=-2: 56 bytes, SHA256 prefix `a5391dc143c38c67`
- Y=-1: 1193 bytes, SHA256 prefix `4fe1d8ffbd878ccb`

Result: PASS for all four layers.

## Implications and limits

These four byte-identical layers are candidates for reuse when constructing new chunks. This does not yet prove that newly created chunks using them will be accepted correctly by Minecraft Bedrock 1.26.51; complete chunk records and in-game behavior still require validation.

The surface Subchunk at Y=0 is not uniform across the existing chunks and must not be blindly copied.

## Existing chunk metadata

For the eight existing chunks, the following records were found byte-identical:

- Tag 0x2b Data3D: 556 bytes
- Tag 0x2c Chunk Version: 1 byte, value `2a`
- Tag 0x35 BiomeState: 5 bytes, value `01000c0002`
- Tag 0x3f MetaDataHash: 8 bytes, value `65264c41ace4a986`
- Tag 0x40 BlendingData: 2 bytes, value `000a`

The global key `LevelChunkMetaDataDictionary` exists once; its value is 795 bytes and starts with a little-endian count of 2.

## Safety constraints

- Keep the original template database read-only.
- Do not overwrite the verified candidate world or previous repeater test worlds.
- Build any new chunk experiment in a separate candidate copy.
- Validate generated records and database round-trips before importing into Bedrock.
