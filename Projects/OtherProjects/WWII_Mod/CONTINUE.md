# Continue — WWII Mod

Read CURRENT_STATUS.md and EXPERIMENT_LOG.md first.

## Immediate task — resolve 0x4A547AA0 call chain

The latest user-provided disassembly shows a shared_ptr-like lookup/accessor sequence. It is not yet proven to be a profile property read or save operation.

Run from Termux:
```bash
cd ~/WWII_Mod
python - <<'PY'
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN

d = open("analysis/s3e_extract/WWII_aarch64", "rb").read()
BASE, CODE = 0x4A000000, 0x21375
md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)

for va, size in [
    (0x4A546FF4, 0x180),
    (0x4A48F95C, 0x180),
    (0x4A3E2DE8, 0x100),
    (0x4A3E1C74, 0x100),
    (0x4A49A738, 0x80),
]:
    off = CODE + va - BASE
    print(f"\\n===== {va:#x} =====")
    for i in md.disasm(d[off:off+size], va):
        print(f"{i.address:08X}: {i.mnemonic:8} {i.op_str}")
PY
```

Track x0/x1/x8 and object offsets. Determine whether 0x4A546FF4 is a map/property lookup, what 0x4A48F95C does to the output temporary, and why it receives argument 0. Inspect callers before assigning semantics. Do not call it a save read unless the chain reaches a concrete persistence backend or verified save key/path.

## Campaign unlock investigation
1. Trace CampaignInfo, LevelLoader, LevelTaskProgress, Profile, and campaign-selection UI event handlers.
2. Identify the exact locked/unlocked state field and owner.
3. Trace reads/writes to determine whether state is local, online, or derived from mission prerequisites.
4. Only then design a minimal offline patch and verify in-game.

## Resource editor investigation
1. Continue from TAChangeResourceAmount execution at 0x38B19C.
2. Trace manager collection lookup using target ID at +0x1C.
3. Identify the concrete object whose virtual getter (+0xF8) and setter (+0x108) are called.
4. Determine whether it represents campaign/player resources or tutorial/task variables.
5. Android overlay permission alone does not grant another app's private storage or process-memory access.

## Confirmed facts
- YCProfile vtable address point 0x4A99E300; RTTI 0x4A99E1F8; name N3com9herocraft3sdk9YCProfileE; parent DObject.
- YCProfile::DelegateAdapter vtable address point 0x4A99E2A0; RTTI 0x4A99E210; name N3com9herocraft3sdk9YCProfile15DelegateAdapterE; parent DObject. It is not a subclass of YCProfile.
- LocalProfileImpl vtable 0x4A9AA9A0; constructor 0x4A546BD8; unique direct caller 0x4A49CF5C; owner constructor 0x4A49CE04–0x4A49D194 attaches it at +0xB8.
- YCProfilePropertiesManager vtable 0x4A9AABC0; parent RTTI PropertiesManager; inspected methods are generic property-container operations, no direct file I/O found.
- 0x4A49B580 and 0x4A49B78C are cleanup/destructor-like.
- 0x4A3E629C is a generic indexed handle-table lookup.
- 0x4A3E697C is a string/buffer construction helper, not proof of URL use.
- s3e file/secure-storage imports and online profile/progress actions do not identify the offline campaign save path.
- TAChangeResourceAmount at 0x38B19C is a generic numeric-target update lead; concrete target remains unknown.

## Secondary task — XE3U Type 4 validation
Old <HI parser is wrong. Parse six-byte records as <HHH: offset_high, offset_low, import_index. Target = (offset_high << 16) | offset_low. Validate all 362 records against Type 0 import table and code memory range. See EXPERIMENT_LOG.md for details. Do not reuse old pseudo-offsets or old target-byte samples.

## Constraints
- Work only under ~/WWII_Mod; do not confuse it with ~/DeltaMusic or ~/DeltaAI.
- Never overwrite original APK or raw extracted payload.
- Do not rerun already-passed checks without reason.
- Keep VERIFIED / HYPOTHESIS / UNKNOWN separate.
- Do not report GitHub sync unless a real commit succeeds and remote read-back confirms it.
- No campaign unlock patch, resource editor, overlay, or modified APK has been implemented or verified yet.


## 2027-01-02 update — next reverse-engineering step

Termux Capstone 5.0.7 successfully decoded the latest targets. Prioritize:
1. Disassemble the complete `0x4A3DC708` function and inspect its callers; it receives a compact length+buffer object and mode/limit values 10 or 16.
2. Inspect callers and constructors of `0x4A3FAEF0`. Current instructions show bucket selection using `this+0x30` and `this+0x38`, 0x20-byte entries under `this+0x20`, key comparison via virtual slot +0x48, and a matched value returned from entry +0x10. Hash/bucket lookup is a strong hypothesis, not a confirmed business meaning.
3. Trace the owner class for `this+0x38` and `this+0x40` in `0x4A546FF4` / `0x4A546E10`.
4. Do not classify this as YCProfile, campaign progress, or persistence until concrete callers/types and state flow prove it.

Verified environment: extracted payload exists at `analysis/s3e_extract/WWII_aarch64`; Termux has Capstone 5.0.7 and llvm-objdump.
