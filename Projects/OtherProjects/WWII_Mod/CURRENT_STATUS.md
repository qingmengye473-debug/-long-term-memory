# WWII Mod — Current Status

Last updated: 2027-01-02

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

## 2027-01-02 — YCProfile RTTI and vtable identification

### Verified from user-provided terminal output
- Vtable address point 0x4A99E300 has Itanium ABI prefix: vtable[-2] = 0 (offset-to-top), vtable[-1] = 0x4A99E1F8 (typeinfo pointer).
- RTTI object 0x4A99E1F8 contains type_info vptr 0x4A9B9840, name pointer 0x4A7FB790 -> N3com9herocraft3sdk9YCProfileE, and parent RTTI 0x4A99AE60 (DObject). Thus 0x4A99E300 is confirmed as the YCProfile vtable address point.
- Vtable address point 0x4A99E2A0 has vtable[-2] = 0 and vtable[-1] = 0x4A99E210.
- RTTI object 0x4A99E210 contains type_info vptr 0x4A9B9840, name pointer 0x4A7FB7B0 -> N3com9herocraft3sdk9YCProfile15DelegateAdapterE, and parent RTTI 0x4A99AE60 (DObject). Thus 0x4A99E2A0 is confirmed as the YCProfile::DelegateAdapter vtable address point.
- Both YCProfile and YCProfile::DelegateAdapter directly inherit DObject; neither is a subclass of the other.
- Relevant YCProfile vtable entries include 0x4A49B580 and 0x4A49B78C. DelegateAdapter entries include 0x4A49AA54 and 0x4A49AA90. Their semantics are not yet established.
- Searching the extracted image for the literal 8-byte value 0x4A99E300 returned zero hits. This does not prove the vtable is unreferenced: ARM64 code may materialize its address through ADRP+ADD or ADRP+LDR sequences.
- Pointer scans around 0x4A99E300, 0x4A99E2A0, and 0x4A99E1F8 confirmed the local RTTI/vtable cluster but did not identify a code reference or constructor caller.

### Interpretation limits
- This confirms C++ type identities and direct DObject parent relationships only.
- It does not establish that YCProfile stores single-player campaign progress, unlock state, or local save data.
- The relationship between YCProfile, LocalProfileImpl, and YCProfilePropertiesManager remains to be traced.

## 2027-01-02 — Expanded YCProfile / LocalProfileImpl investigation

### LocalProfileImpl
- RTTI name VA 0x4A8054E0; RTTI record file offset 0x9CBCED; parent RTTI 0x4A99AE60 = DObject.
- Vtable address point 0x4A9AA9A0. Slots [5] 0x4A5468A8 and [6] 0x4A546A3C release shared_ptr-like members and reset vptr; cleanup/destructor-like, not demonstrated save read/write.
- Constructor 0x4A546BD8 has a unique direct caller at 0x4A49CF5C.
- Owner constructor spans 0x4A49CE04–0x4A49D194. It attaches LocalProfileImpl at member +0xB8 using shared_ptr-like helper 0x4A0021BC. Members +0x90, +0x98, +0xA0, +0xB0 also receive objects; semantic roles unknown.
- The owner constructor builds a string resembling //update.herocraft.com/jaa/ and passes a constructed object to 0x4A3E697C. Follow-up analysis established 0x4A3E697C is a string/buffer construction/copy helper, not proof of URL consumption or save I/O.
- A member vtable is initialized to 0x4A99E300 (YCProfile); a nearby object/vtable value 0x4A99E2A0 is YCProfile::DelegateAdapter. This supports an association in the containing object, not a save-manager conclusion.

### YCProfilePropertiesManager
- RTTI name VA 0x4A8055B0; RTTI record file offset 0x9CBD9D; parent RTTI 0x4A9AA9F0 = PropertiesManager.
- Vtable address point 0x4A9AABC0. Inspected methods perform generic property-map/container operations and shared-pointer handling. No direct file I/O was found in the inspected methods.
- Do not conflate YCProfilePropertiesManager with YCProfile or LocalProfileImpl; ownership and runtime data flow remain unresolved.

### YCProfile vtable functions and helpers
- YCProfile vtable 0x4A99E300 includes 0x4A49B580, 0x4A49B78C, 0x4A49AD38, and methods around 0x4A49A658–0x4A49A6C0.
- 0x4A49B580 and 0x4A49B78C release shared_ptr-like members at +0x20/+0x28, reset vptr to PromotionInfo vtable 0x4A99E240, process flags, and call cleanup helpers. Destructor/cleanup-like, not evidence of persistence.
- 0x4A3DF05C releases/clears object member +0x10. 0x4A3E6254 manipulates object bitfields/counts according to flags at +0x0C. Neither showed file I/O.
- 0x4A3E629C is a generic indexed handle/table lookup with generation/validity checks; not a save reader.
- 0x4A6F1B50 branches to 0x4A6F8B48 and 0x4A6F1B54 to 0x4A6F8B2C; likely allocation/deallocation plumbing, exact names unconfirmed.
- 0x4A3DE56C accesses global 0x4A9C4BB0 and appears lazy-init/synchronization-related; semantics unknown.
- 0x4A3DBB30 uses global tables and integer operations; caller 0x4A49B978 passes a value from [x19+0x88]. Profile/save relationship unproven.
- 0x4A3DE870 appears to be generic object/buffer initialization and cleanup, not demonstrated save handling.

### Latest unresolved call chain: 0x4A547AA0
User-provided disassembly shows:
1. Input object x0 is saved in x20.
2. Second argument is dereferenced and its pointee reference count incremented, consistent with a shared_ptr-like wrapper.
3. Member [x20+0x30] is passed to 0x4A3E2DE8; the return value is wrapped in a temporary shared_ptr-like object via 0x4A3E1C74.
4. 0x4A546FF4 is called with x0=this, x1 pointing to the derived shared object, and x8 pointing to an output temporary.
5. 0x4A48F95C is called on that output temporary with argument 0; its integer return value is returned.
This is an accessor/lookup hypothesis only. It is NOT proven to read a profile property or persistent save.
Immediate functions to inspect: 0x4A546FF4, 0x4A48F95C, 0x4A3E2DE8, 0x4A3E1C74, and 0x4A49A738.

### Persistence evidence and limits
- Imports include s3eFileRead, s3eFileWrite, s3eFileCheckExists, s3eFileOpen, s3eSecureStoragePut, and s3eSecureStorageGet. Presence alone does not identify game-specific save paths.
- String GGUISettingsScreen::isServerSaveExistsResult exists = <%d>, errorCode = <%d> proves a server-save-exists callback/log string exists, not that single-player campaign progress is stored remotely.
- SubNetworkSet actions include submitProgress, deleteProgress, getProgress_Action, syncAchievementsProgress, YourCraft_GetProfileInfo_Action, and YourCraft_UpdateProfileInfo_Action. These indicate online/social profile APIs, not necessarily campaign-save persistence.
- SQLite-related strings exist, but no proof that SQLite stores local player progress.
- Config strings around image+0x7FC110 include _PP13145_ and [pltf] [prod] [port] [prov] [ver] [country]; no demonstrated link to campaign saves.
- Shader cache routines 0x4A458904–0x4A458960 and resource-group loaders 0x4A77A8E4/0x4A77A9B8 were excluded as unrelated to player saves.

### Resource modification lead
- RTTI includes hoi::tutorial::TAChangeResourceAmount.
- Candidate execution function at 0x38B19C reads a target object ID from target +0x1C, looks up the object in a manager collection, calls a virtual getter at vtable +0xF8, adds delta at +0x24, then calls virtual setter at +0x108. A boolean getter at +0xC0 controls a notification path.
- This proves a generic tutorial action changes a selected numeric object. It does NOT prove that object is the player's campaign resource balance. Follow the manager lookup and identify the concrete target type.

### Current conclusions
- VERIFIED: class identities and several generic property/lifetime operations.
- HYPOTHESIS: 0x4A547AA0 is an object/property lookup accessor chain.
- UNKNOWN: which object stores local campaign unlocks, whether YCProfile participates in offline persistence, where campaign resource values live, and the actual save file/key.
- No patch, overlay, or modified APK has been built or tested.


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
