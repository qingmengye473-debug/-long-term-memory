# Continue — WWII Mod

Read `CURRENT_STATUS.md` first.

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
