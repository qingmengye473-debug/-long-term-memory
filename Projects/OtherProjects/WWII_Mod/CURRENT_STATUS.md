# WWII Mod — Current Status

Last updated: 2027-01-01

## Goal
Research and modify the first-generation Android game **Strategy & Tactics: World War II** (HeroCraft, package `com.herocraft.game.ww2`, version 1.2.38 / versionCode 10238).

Primary goals:
1. Unlock all campaigns.
2. Investigate a manually operated floating overlay for changing in-game resources.

Work only on copies. Preserve the original APK and backups. Do not claim a modification works until it has been built and tested.

## Environment and baseline
- Device: Redmi Note 13 Pro, HyperOS, Android 16, ARM64.
- Work directory: `~/WWII_Mod` in Termux.
- Original APK SHA-256: `256fa4f307aedf69c2836c9e4becb0c207f59c6eac2b35c18996eabc215187d6`.
- APK working copy and original were byte-identical when checked; `unzip -t` passed.
- Game uses Marmalade / s3e; Java `Main` is only a thin HCApplication subclass.
- JADX output exists at `analysis/jadx/`; prior run reported 162 errors but produced substantial usable source. Do not rerun without reason.
- Apktool output: `analysis/apktool/`.
- Verified backup snapshot exists under `游戏修改器/`; its SHA-256 manifest previously passed. Recalculate after modifying snapshot contents.

## XE3U payload
- Source: `analysis/apktool/assets/WWII_aarch64.s3e`.
- Extracted payload: `analysis/s3e_extract/WWII_aarch64`.
- 7-Zip extraction succeeded; extracted file is about 9.9 MiB and starts with `XE3U`.
- Header values already checked:
  - version `0x42800`
  - fixup offset `0x16AD`, size `0x1FCC8`
  - code offset `0x21375`
  - code file size `0x9C1970`
  - code memory size `0xA5DEC4`
  - signature offset `0x9E2CE5`
  - signature size `0x8C`
  - base address `0x4A000000`
  - extended header size `0x0C`
  - data offset `0x97C000`
- File size: `0x9E2E01`.
- Code image file range is `[0x21375, 0x9E2CE5)`; BSS extends from code_file_size to code_mem_size.
- The extended-header `data_offset=0x97C000` divides text and data within the loaded image. It is an image-relative boundary, not a file offset.

## Critical correction: Fixup Type 4
Previous local parsing treated each six-byte Type 4 record as `<HI` (a 16-bit type plus a 32-bit offset). That interpretation is now considered **incorrect**.

Independent Marmalade XE3U references describe Type 2/3/4 records as three 16-bit fields:
```
uint16 offset_high
uint16 offset_low
uint16 import_index
```
The effective image-relative offset is:
`(offset_high << 16) | offset_low`.

This explains the observed first record bytes `9b 00 08 78 00 00` as:
- offset high = `0x009B`
- offset low = `0x7808`
- import index = `0`
- effective target offset = `0x009B7808`

The apparent constant `0x009B` is therefore likely the high half of the target offset, **not a fixup type**. This interpretation is strongly supported by the matching XE3U loader references, but still needs direct validation against all 362 records and this payload's 351-entry import table.

Consequences:
- Earlier reported Type 4 offsets such as `0x7808`, `0x17810`, `0x90A000`, and `0x15EA698` were composite values produced by the wrong `<HI` interpretation; they are not valid target offsets.
- The apparent `0x10008` stride was caused by combining an increasing import index with a low 16-bit target offset.
- Earlier claims that Type 4 offsets exceeded the image memory range are invalid.
- Earlier comparisons between those incorrectly decoded offsets and Type 1 relocation offsets (including the three apparent matches) must be discarded.
- Byte inspections at `CODE + old_offset` were performed at the wrong locations and must not be used as evidence about Type 4 targets.

## Fixup blocks
- Type 0 starts at `0x16AD`; size field `0x1668` includes its 8-byte block header. The symbol count is stored as a 16-bit value at payload start; a fresh exact parse is required. Previous 355-name output may have crossed the block boundary and is not trusted.
- Type 1 starts at `0x2D15`; count 30,574; payload is 32-bit image-relative relocation offsets. The section size matches `12 + count*4`. Runtime semantics should be confirmed against the references and target loader.
- Type 2 starts at `0x20AD9`; size `0x10`; count appears zero.
- Type 4 starts at `0x20AE9`; size `0x88C`; count 362; six-byte records. Decode as `<HHH`, not `<HI`.
- Type 3 has not been identified in this payload.

## Other verified reverse-engineering leads
- The payload contains strings/symbols for `s3eSecureStoragePut/Get`, `LocalProfileImpl`, `YCProfile`, campaign/level systems, `ResourceManager`, `OpenResources`, `PutByResourcesTask`, `TAChangeResourceAmount`, and `TCMinResourcesQuantity`.
- `TAChangeResourceAmount` has a candidate RTTI record at image+ `0x997188`; its candidate vtable address point is image+ `0x998570`.
- Its execution path reads a selected numeric object's current value, adds a delta, and calls a setter; the actual object's relationship to player campaign resources remains unproven.
- No campaign-unlock patch, resource editor, overlay, or modified APK has been implemented or verified.

## External technical references
- XE3U format/runtime analysis: https://github.com/LuisFellp/sims3port/blob/main/docs/s3e-format.md
- Independent loader implementation: https://github.com/PKpro4/VectorVita/blob/main/source/s3e_loader.c
- S3E parser/modding utilities: https://github.com/knot126/Marmalade-Modding/blob/trunk/dump_s3e.py

## Workflow constraints
- Never overwrite the original APK or raw extracted inputs.
- Work on derived copies and preserve backups.
- Distinguish VERIFIED / HYPOTHESIS / UNKNOWN.
- Generic Marmalade APIs are not proof of game-specific save routines.
- Android overlay permission alone does not grant access to another app's private files or process memory.
