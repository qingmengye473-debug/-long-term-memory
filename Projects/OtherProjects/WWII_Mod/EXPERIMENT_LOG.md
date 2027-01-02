# Experiment Log — WWII Mod

## 2027-01-01 — Extracted payload strings investigation

### Actions
- Saved strings index from `analysis/s3e_extract/WWII_aarch64` to `analysis/s3e_extract/WWII_aarch64.strings.txt`.
- Ran focused searches for save/profile/progress, campaign/level, and resource/economy terms.
- Inspected the XE3U header and extracted candidate C++-style symbol strings.

### Results (VERIFIED from user-provided terminal output)
- Strings index contains 8,775 lines.
- Payload begins with ASCII `XE3U`.
- Relevant names include `s3eSecureStoragePut/Get`, `LocalProfileImpl`, `YCProfile`, `CampaignInfo`, `LevelLoader`, `LevelTaskProgress`, `ScenarioMapManager`, `WinLevelBattleGoal`, `OpenResources`, `PutByResourcesTask`, `ResourceManager`, `TAChangeResourceAmount`, and `TCMinResourcesQuantity`.
- These names are leads, not proof of save paths or runtime behavior.

## 2027-01-01 — XE3U Type 4 record interpretation corrected

### User-run observations
- Extracted file size: `0x9E2E01`.
- Header: code offset `0x21375`; code file size `0x9C1970`; code memory size `0xA5DEC4`; data offset `0x97C000`; base `0x4A000000`.
- Type 4 block at `0x20AE9`, size `0x88C`, count `362`; record width 6 bytes.
- Earlier script used `struct.unpack_from("<HI", ...)`, reporting a pseudo-type `0x009B` and offsets such as `0x7808`, `0x17810`, `0x90A000`, and `0x15EA698`.
- The pseudo-offset sequence showed many `0x10008` increments. Follow-up byte sampling mistakenly inspected `CODE + pseudo_offset`; those reads are not valid Type 4 target inspections.

### External references consulted
1. LuisFellp/sims3port `docs/s3e-format.md` documents XE3U fixup records:
   - Type 0: imported symbol names.
   - Type 1: internal 32-bit relocations.
   - Types 2/3/4: six-byte records with `u16 offset_high; u16 offset_low; u16 symbol_index`.
   - Type 4 writes an imported function address to the image-relative target slot.
   - Extended-header `data_offset` divides text and data; relocations use the appropriate text/data mapping.
   Source: https://github.com/LuisFellp/sims3port/blob/main/docs/s3e-format.md
2. PKpro4/VectorVita `source/s3e_loader.c` independently parses Type 4 as a six-byte record, combines the first two 16-bit words into the target offset, reads the third 16-bit word as import index, then writes the resolved import address.
   Source: https://github.com/PKpro4/VectorVita/blob/main/source/s3e_loader.c
3. knot126/Marmalade-Modding `dump_s3e.py` parses Type 2/3/4 records as high word, low word, and symbol index.
   Source: https://github.com/knot126/Marmalade-Modding/blob/trunk/dump_s3e.py

### Revised interpretation
The record bytes previously displayed as `9b 00 08 78 00 00` should be decoded as:
- `offset_high = 0x009B`
- `offset_low = 0x7808`
- `import_index = 0`
- effective image-relative target offset = `0x009B7808`

Thus `0x009B` is likely the high half of the target offset, not a record type. The earlier `<HI` parser combined the low offset and symbol index into a misleading 32-bit value. The apparent `0x10008` stride is an artifact of this incorrect parsing.

### Status
- **STRONGLY SUPPORTED, pending payload-wide validation:** Type 4 is an import-binding table with `<HHH` records.
- **NOT YET VERIFIED:** all 362 import indices are within the Type 0 import-name table; all effective offsets are valid and correctly split between text/data; actual Type 4 patch slots and import names.
- Previous Type 4 target byte samples and apparent Type 1 offset matches are invalid because they used the misdecoded offsets.
- No game binary was modified.

## Next action
Reparse Type 0 and Type 4 from raw bytes using exact block boundaries. Decode all Type 4 entries as `<HHH`, calculate `(hi << 16) | lo`, validate every import index against Type 0 count, validate every target offset against code memory size and alignment, then print a compact summary and inspect a few correctly addressed target slots.

## 2027-01-02 — YCProfile RTTI and vtable confirmation

### User-provided observations
- The vtable address point 0x4A99E300 has a zero offset-to-top at -0x10 and typeinfo pointer 0x4A99E1F8 at -0x08.
- RTTI 0x4A99E1F8 points to the mangled name at 0x4A7FB790: N3com9herocraft3sdk9YCProfileE. Its parent RTTI pointer is 0x4A99AE60 (DObject).
- The vtable address point 0x4A99E2A0 has a zero offset-to-top at -0x10 and typeinfo pointer 0x4A99E210 at -0x08.
- RTTI 0x4A99E210 points to the mangled name at 0x4A7FB7B0: N3com9herocraft3sdk9YCProfile15DelegateAdapterE. Its parent RTTI pointer is also 0x4A99AE60 (DObject).
- Therefore both classes directly inherit DObject; DelegateAdapter is not derived from YCProfile.
- YCProfile vtable includes entries 0x4A49B580 and 0x4A49B78C; DelegateAdapter vtable includes 0x4A49AA54 and 0x4A49AA90. Function meanings remain unknown.
- A literal 64-bit search for 0x4A99E300 returned no hits. This is inconclusive because ARM64 code can construct addresses using ADRP+ADD/LDR.
- A nearby pointer scan found the RTTI/vtable cluster, but no code reference or constructor caller.

### Conclusion
- VERIFIED: vtable/typeinfo identities for YCProfile and YCProfile::DelegateAdapter, plus their direct DObject parent.
- UNKNOWN: constructor/caller, object ownership, relation to LocalProfileImpl / YCProfilePropertiesManager, and whether this SDK object handles single-player saves or campaign progression.
- Do not claim the YourCraft profile path is the campaign save path without further evidence.
