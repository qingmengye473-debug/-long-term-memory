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

## 2027-01-02 — LocalProfileImpl, YCProfilePropertiesManager, and accessor-chain update

### LocalProfileImpl
- RTTI name VA 0x4A8054E0; RTTI record file offset 0x9CBCED; parent RTTI 0x4A99AE60 = DObject.
- Vtable address point 0x4A9AA9A0.
- Constructor 0x4A546BD8 has unique direct caller 0x4A49CF5C.
- Owner constructor 0x4A49CE04–0x4A49D194 attaches LocalProfileImpl at +0xB8 using shared_ptr-like helper 0x4A0021BC. Members +0x90/+0x98/+0xA0/+0xB0 also receive objects; semantic roles unknown.
- Vtable methods 0x4A5468A8 and 0x4A546A3C release shared_ptr-like members and reset vptr; cleanup/destructor-like, not save read/write.
- Owner constructor builds a string resembling //update.herocraft.com/jaa/. Function 0x4A3E697C was followed up and is a string/buffer construction/copy helper; no proof of URL consumption or save I/O.

### YCProfilePropertiesManager
- RTTI name VA 0x4A8055B0; RTTI record file offset 0x9CBD9D; parent RTTI 0x4A9AA9F0 = PropertiesManager.
- Vtable address point 0x4A9AABC0. Inspected methods perform generic property-map/container operations and shared-pointer handling; no direct file I/O identified.

### YCProfile helpers
- 0x4A49B580 and 0x4A49B78C release members +0x20/+0x28, reset vptr to PromotionInfo vtable 0x4A99E240, process flags, and call cleanup helpers. Destructor/cleanup-like.
- 0x4A3DF05C releases/clears member +0x10.
- 0x4A3E6254 manipulates object flags/counts; no persistence evidence.
- 0x4A3E629C is a generic indexed handle-table lookup with generation/validity checks.
- 0x4A6F1B50 and 0x4A6F1B54 branch to allocator/deallocator-looking helpers 0x4A6F8B48 and 0x4A6F8B2C; exact semantics unconfirmed.
- 0x4A3DE56C accesses global 0x4A9C4BB0; appears lazy-init/synchronization-related, exact semantics unknown.
- 0x4A3DBB30 uses global tables and integer operations; caller 0x4A49B978 passes [x19+0x88]. No profile/save relation established.
- 0x4A3DE870 appears generic object/buffer initialization and cleanup.

### Latest user-provided disassembly: 0x4A547AA0
- Saves input x0 in x20.
- Dereferences second argument and increments pointee reference count, consistent with shared_ptr-like wrapper.
- Passes [x20+0x30] to 0x4A3E2DE8; wraps returned pointer in a temporary shared_ptr-like object via 0x4A3E1C74.
- Calls 0x4A546FF4 with this object, the derived shared object, and output temporary in x8.
- Calls 0x4A48F95C on output temporary with argument 0 and returns its integer result.
- Interpretation is only an accessor/lookup hypothesis. Not proven to read profile properties or persistent save.
- Next disassembly targets: 0x4A546FF4 (0x180 bytes), 0x4A48F95C (0x180), 0x4A3E2DE8 (0x100), 0x4A3E1C74 (0x100), 0x4A49A738 (0x80).

### Online/persistence and resource leads
- String GGUISettingsScreen::isServerSaveExistsResult exists = <%d>, errorCode = <%d> is a server-save-exists callback/log string; not proof of server-stored single-player progress.
- Online/social actions include SubNetworkSet::submitProgress, deleteProgress, getProgress_Action, syncAchievementsProgress, YourCraft_GetProfileInfo_Action, and YourCraft_UpdateProfileInfo_Action. Their relation to offline campaign state is unresolved.
- s3eFileRead/Write/Open/CheckExists and s3eSecureStoragePut/Get imports exist; no game-specific save path identified.
- SQLite strings exist; no proof SQLite is used for local progress.
- Config strings near image+0x7FC110 include _PP13145_ and [pltf] [prod] [port] [prov] [ver] [country], with no proven save relation.
- TAChangeResourceAmount execution at 0x38B19C reads target ID +0x1C, calls virtual getter +0xF8, adds delta +0x24, then calls virtual setter +0x108. The concrete object type and whether it is player resources remain unknown.
- Shader cache 0x4A458904–0x4A458960 and resource-group loaders 0x4A77A8E4/0x4A77A9B8 were excluded from save-path investigation.

No campaign unlock/resource patch, overlay, or modified APK has been implemented or tested.


## 2027-01-02 — Capstone disassembly: accessor/container chain

### Environment verified
- In Termux, `analysis/s3e_extract/WWII_aarch64` exists.
- `llvm-objdump` is installed at `/data/data/com.termux/files/usr/bin/llvm-objdump`.
- Python Capstone 5.0.7 is installed and successfully decoded the target AArch64 functions.

### User-provided disassembly findings
- `0x4A546FF4` reads `this+0x38`, passes it to `0x4A3E2DE8`, wraps the returned pointer using `0x4A3E1C74`, and calls `0x4A546E10`; it then updates an output shared_ptr-like holder. This is not independently proven to be a save read.
- `0x4A546E10` reads `this+0x40`, calls `0x4A3FAEF0`, wraps the returned pointer, then calls `0x4A3E1580` and stores the result in its output holder.
- `0x4A3E1C74` stores a pointer and increments its reference count: shared_ptr-like copy helper.
- `0x4A3E1580` initializes a compact object with fields including length at +0x1C and buffer at +0x20, then copies length/data from another object. Exact semantic type unknown.
- `0x4A3FAEF0` obtains integer values from virtual slot +0x40 on two objects, uses a divisor/count at `this+0x38` and an index array at `this+0x30` to select a bucket, walks entries in a table at `this+0x20` with stride 0x20, compares a key through virtual slot +0x48, and on match returns entry +0x10. This strongly suggests a bucketed keyed lookup, but the concrete container and business meaning are unconfirmed.
- `0x4A3DCB20` reads a compact object's length via `0x4A3E3E54`, checks type/element values through `0x4A3E392C`, and calls `0x4A3DC708` with 10 or 16 depending on branch. The values 0x30 and 0x78 are not yet mapped to business-level types.
- `0x4A3E3E54` is simply `ldr w0, [x0,#0x1c]; ret`.
- `0x4A3DC708` appears to perform a nontrivial parse/convert operation on the compact buffer, but only its first 0x100 bytes have been inspected; semantics remain unknown.
- `0x4A49A738` begins with shared_ptr-like release/destruction. The function beginning at `0x4A49A770` is separate and accesses `this+0x80`.

### Current interpretation
- VERIFIED: call/argument flow and the low-level data-structure operations listed above.
- STRONG HYPOTHESIS: `0x4A3FAEF0` is a hash/bucket-style key lookup.
- UNKNOWN: whether this lookup is the YCProfile property path, whether it relates to campaign unlocks, and whether any object in this chain reaches persistent storage.
- No binary patch has been made.

### Next investigation
1. Inspect the complete `0x4A3DC708` function and its callers to identify the buffer format/parser.
2. Inspect callers and concrete object constructors for `0x4A3FAEF0`; identify the table and key/value object types.
3. Trace the objects passed through `0x4A546E10` and `0x4A546FF4` back to their owning class and determine whether it is YCProfile, a generic property manager, or an unrelated container.
4. Keep campaign-unlock and persistence conclusions separate until a verified state field and read/write path are found.
