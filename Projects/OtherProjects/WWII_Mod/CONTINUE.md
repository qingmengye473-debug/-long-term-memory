# Continue — WWII Mod

Read `CURRENT_STATUS.md` first.

## Current focus (2027-01-02): trace YCProfile implementation

Confirmed type identities:
- YCProfile vtable address point: 0x4A99E300; RTTI object: 0x4A99E1F8; mangled name at 0x4A7FB790 is N3com9herocraft3sdk9YCProfileE; parent RTTI 0x4A99AE60 = DObject.
- YCProfile::DelegateAdapter vtable address point: 0x4A99E2A0; RTTI object: 0x4A99E210; mangled name at 0x4A7FB7B0 is N3com9herocraft3sdk9YCProfile15DelegateAdapterE; parent RTTI 0x4A99AE60 = DObject.
- Both classes directly inherit DObject. Do not describe DelegateAdapter as a subclass of YCProfile.

### Next investigation steps
1. Disassemble YCProfile vtable methods 0x4A49B580 and 0x4A49B78C; establish their semantics and follow any calls to property, file, secure-storage, or network routines.
2. Disassemble DelegateAdapter methods 0x4A49AA54 and 0x4A49AA90 for context, but prioritize YCProfile.
3. Find constructor/vtable initialization references using ARM64 ADRP+ADD/LDR-aware analysis. A literal 8-byte search for 0x4A99E300 returned zero and is not evidence of no references.
4. Trace constructor callers and member ownership. Compare with LocalProfileImpl and YCProfilePropertiesManager only when supported by call/data flow.
5. Keep the key question open: does YCProfile participate in single-player campaign progress/save persistence, or only online account/profile functionality? No evidence currently proves either.

## Secondary pending task: validate XE3U Type 4 import bindings

Continue with the existing Type 4 validation procedure below after the YCProfile method trace, unless the investigation yields a strong reason to switch priorities.

## Immediate next task: validate Type 4 import bindings

Working directory:
`cd ~/WWII_Mod`

Payload:
`analysis/s3e_extract/WWII_aarch64`

External references:
- https://github.com/LuisFellp/sims3port/blob/main/docs/s3e-format.md
- https://github.com/PKpro4/VectorVita/blob/main/source/s3e_loader.c
- https://github.com/knot126/Marmalade-Modding/blob/trunk/dump_s3e.py

### Important correction
Do **not** use the old `<HI` Type 4 parser. The matching XE3U loader references describe each Type 4 record as:
`<HHH = offset_high, offset_low, import_index>`.
Target image offset = `(offset_high << 16) | offset_low`.
The apparent `0x009B` is likely the high 16 bits of the target offset, not a record type.

### Step 1 — Parse exact Type 0 and Type 4 blocks
- Walk fixup blocks using `type:u32, size:u32`; size includes the 8-byte header.
- Type 0 payload begins with a 16-bit import count, then NUL-terminated names.
- Type 4 payload begins with a 32-bit count, followed by 6-byte `<HHH` records.
- Check all names end inside the Type 0 block.
- Check Type 4 block consumes exactly its declared payload (allow only documented trailing padding if present).
- Verify all import indices are less than the Type 0 import count.

### Step 2 — Validate target offsets
For each Type 4 record:
- target = `(hi << 16) | lo`.
- Check 4-byte alignment and `target + 4 <= code_mem_size`.
- Classify target as text if `target < data_offset`, otherwise data.
- For file-backed target slots, inspect `payload[code_offset + target : code_offset + target + 4]`.
- If target is in BSS, note it is zero-fill at load time and cannot be read from the file image.
- Do not inspect `CODE + old_pseudo_offset`.

### Step 3 — Report
Print:
- Type 0 import count and exact names.
- Type 4 record count.
- Invalid import indices / invalid offsets / unaligned offsets.
- Target range min/max and text/data/BSS counts.
- For each import name, number of Type 4 bindings and a few target offsets.
- First 20 and last 20 decoded records.
- A small sample of correctly addressed slots.

### Other investigation leads (after Type 4 is validated)
- Trace `TAChangeResourceAmount` into the actual resource object and identify whether it is campaign/player resources.
- Trace `LocalProfileImpl` / `YCProfile` and campaign progression for unlock persistence.
- Avoid repeating completed string greps unless the source file changes.

## Constraints
- Work only under `~/WWII_Mod`.
- Never overwrite original APK or raw extracted payload.
- Keep VERIFIED / HYPOTHESIS / UNKNOWN separate.
- Do not claim a patch works without build and runtime verification.
