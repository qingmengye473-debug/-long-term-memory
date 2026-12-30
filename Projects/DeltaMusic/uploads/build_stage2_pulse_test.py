import io
import json
import struct
import sys
from pathlib import Path

import nbtlib
from subchunk_encoder import decode_subchunk
from subchunk_editor import set_block, encode_subchunk, identity

ROOT = Path.home() / "DeltaMusic"
SOURCE = ROOT / "work/music_comprehensive_test_stage1_records.bin"
INVENTORY = ROOT / "output/palette_raw_inventory.json"
OUTPUT = ROOT / "work/music_stage2_pulse_test_records.bin"
REPORT = ROOT / "work/music_stage2_pulse_test_report.json"

# Candidate topology for an isolated in-game pulse-propagation test.
# Observer detects a block change to its EAST; its output is expected WEST.
# All repeaters face EAST (the user's previously tested state), outputting WEST.
Z = 4
Y = 0
OBSERVER_X = 246
TRIGGER_X = 247
REPEATER_XS = [245, 243, 241, 239]
NODE_BLOCKS = [
    (244, "noteblock"),
    (242, "quartz"),
    (240, "noteblock"),
    (238, "quartz"),
]
SUPPORT_XS = list(range(238, 248))

if not SOURCE.is_file() or not INVENTORY.is_file():
    sys.exit("ERROR: Stage1 records or Palette inventory missing; no files changed")
if OUTPUT.exists() or REPORT.exists():
    sys.exit("ERROR: Stage2 output already exists; refusing to overwrite")

def read_records(path):
    data = path.read_bytes()
    pos = 0
    records = {}
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("Record header truncated")
        kl, vl = struct.unpack_from("<II", data, pos)
        pos += 8
        if kl == 0 or pos + kl + vl > len(data):
            raise ValueError("Record length invalid or truncated")
        key = data[pos:pos + kl]
        pos += kl
        value = data[pos:pos + vl]
        pos += vl
        if key in records:
            raise ValueError("Duplicate input key: " + key.hex())
        records[key] = value
    return records

def pack_records(records):
    out = bytearray()
    for key in sorted(records):
        value = records[key]
        out += struct.pack("<II", len(key), len(value))
        out += key + value
    return bytes(out)

def skip_payload(data, pos, typ):
    def u16(p):
        return struct.unpack_from("<H", data, p)[0]
    def i32(p):
        return struct.unpack_from("<i", data, p)[0]
    if typ == 1: return pos + 1
    if typ == 2: return pos + 2
    if typ == 3: return pos + 4
    if typ == 4: return pos + 8
    if typ == 5: return pos + 4
    if typ == 6: return pos + 8
    if typ == 7:
        n = i32(pos)
        if n < 0: raise ValueError("Negative NBT byte-array length")
        return pos + 4 + n
    if typ == 8:
        n = u16(pos)
        return pos + 2 + n
    if typ == 9:
        subtype = data[pos]
        n = i32(pos + 1)
        if n < 0: raise ValueError("Negative NBT list length")
        p = pos + 5
        for _ in range(n):
            p = skip_payload(data, p, subtype)
        return p
    if typ == 10:
        p = pos
        while True:
            t = data[p]
            p += 1
            if t == 0:
                return p
            n = u16(p)
            p += 2 + n
            p = skip_payload(data, p, t)
    if typ == 11:
        n = i32(pos)
        if n < 0: raise ValueError("Negative NBT int-array length")
        return pos + 4 + n * 4
    if typ == 12:
        n = i32(pos)
        if n < 0: raise ValueError("Negative NBT long-array length")
        return pos + 4 + n * 8
    raise ValueError("Unknown NBT tag type: " + str(typ))

def entity_end(raw, start=0):
    if raw[start] != 10:
        raise ValueError("Block Entity root is not Compound")
    name_len = struct.unpack_from("<H", raw, start + 1)[0]
    return skip_payload(raw, start + 3 + name_len, 10)

def patch_music(raw, x, y, z, note):
    b = bytearray(raw)
    p = 3 + struct.unpack_from("<H", b, 1)[0]
    found = set()
    while True:
        typ = b[p]
        p += 1
        if typ == 0:
            break
        n = struct.unpack_from("<H", b, p)[0]
        name = bytes(b[p + 2:p + 2 + n]).decode("utf-8")
        p += 2 + n
        if name in ("x", "y", "z", "note"):
            expected = 3 if name in ("x", "y", "z") else 1
            if typ != expected:
                raise ValueError("Unexpected Music field type: " + name)
            value = {"x": x, "y": y, "z": z, "note": note}[name]
            if typ == 3:
                struct.pack_into("<i", b, p, value)
            else:
                struct.pack_into("<b", b, p, value)
            found.add(name)
        p = skip_payload(b, p, typ)
    if found != {"x", "y", "z", "note"}:
        raise ValueError("Music template lacks required fields")
    return bytes(b)

original = read_records(SOURCE)
if len(original) != 3942:
    raise ValueError("Unexpected Stage1 record count: " + str(len(original)))
records = dict(original)
inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
definitions = inventory["definitions"]

def get_block(name, states):
    full_name = "minecraft:" + name
    matches = [
        item for item in definitions
        if item["name"] == full_name
        and item["states"] == states
        and int(item["version"]) == 18168865
    ]
    if len(matches) != 1:
        raise ValueError(
            "Block definition match count != 1: "
            + full_name + " " + repr(states) + " count=" + str(len(matches))
        )
    raw = bytes.fromhex(matches[0]["raw_nbt_hex"])
    return nbtlib.File.parse(io.BytesIO(raw), byteorder="little")

blocks = {
    "dirt": get_block("dirt", {}),
    "stone": get_block("stone", {}),
    "noteblock": get_block("noteblock", {}),
    "quartz": get_block("quartz_block", {
        "pillar_axis": nbtlib.String("y")
    }),
    "repeater": get_block("unpowered_repeater", {
        "minecraft:cardinal_direction": nbtlib.String("east"),
        "repeater_delay": nbtlib.Int(0)
    }),
    "observer": get_block("observer", {
        "minecraft:facing_direction": nbtlib.String("east"),
        "powered_bit": nbtlib.Byte(0)
    }),
}

edited = {}

def put_block(x, y, z, block):
    cx, cz = x // 16, z // 16
    sy = y // 16
    key = struct.pack("<iiBb", cx, cz, 0x2f, sy)
    if key not in records:
        raise ValueError("Missing target Subchunk: " + key.hex())
    if key not in edited:
        edited[key] = decode_subchunk(records[key])
    sub = edited[key]
    if not sub["layers"]:
        raise ValueError("Target Subchunk has no storage layer")
    lx, lz, ly = x % 16, z % 16, y - sy * 16
    index = lx * 256 + lz * 16 + ly
    set_block(sub["layers"][0], index, block)

# Replace only the ten support positions under the new test corridor.
for x in SUPPORT_XS:
    put_block(x, -1, Z, blocks["dirt"])

# Candidate one-shot trigger and four-stage repeater chain, progressing toward -X.
put_block(OBSERVER_X, Y, Z, blocks["observer"])
put_block(TRIGGER_X, Y, Z, blocks["stone"])
for x in REPEATER_XS:
    put_block(x, Y, Z, blocks["repeater"])
for x, kind in NODE_BLOCKS:
    put_block(x, Y, Z, blocks[kind])

for key, sub in edited.items():
    records[key] = encode_subchunk(sub)

# Locate an original Music entity to clone without changing unrelated fields.
template = None
be_values = {}
for key, value in records.items():
    if len(key) == 9 and key[-1] == 0x31:
        be_values[key] = value
        p = 0
        while p < len(value):
            end = entity_end(value, p)
            raw = value[p:end]
            ent = nbtlib.File.parse(io.BytesIO(raw), byteorder="little")
            if str(ent.get("id", "")) == "Music" and template is None:
                template = raw
            p = end
if template is None:
    raise ValueError("No existing Music Block Entity template found")

note_positions = [(244, 0, Z), (240, 0, Z)]
for x, y, z in note_positions:
    bekey = struct.pack("<iiB", x // 16, z // 16, 0x31)
    be_values[bekey] = be_values.get(bekey, b"") + patch_music(
        template, x, y, z, 0
    )

for key, value in be_values.items():
    records[key] = value

# Decode edited Subchunks again and verify every target block identity.
expected = []
for x in SUPPORT_XS:
    expected.append((x, -1, Z, blocks["dirt"]))
expected.extend([
    (OBSERVER_X, Y, Z, blocks["observer"]),
    (TRIGGER_X, Y, Z, blocks["stone"]),
])
for x in REPEATER_XS:
    expected.append((x, Y, Z, blocks["repeater"]))
for x, kind in NODE_BLOCKS:
    expected.append((x, Y, Z, blocks[kind]))

for x, y, z, block in expected:
    cx, cz, sy = x // 16, z // 16, y // 16
    key = struct.pack("<iiBb", cx, cz, 0x2f, sy)
    sub = decode_subchunk(records[key])
    lx, lz, ly = x % 16, z % 16, y - sy * 16
    index = lx * 256 + lz * 16 + ly
    actual = sub["layers"][0]["palette"][sub["layers"][0]["indices"][index]]
    if identity(actual) != identity(block):
        raise ValueError("Block verification failed at " + repr((x, y, z)))

verified_entities = 0
for x, y, z in note_positions:
    key = struct.pack("<iiB", x // 16, z // 16, 0x31)
    value = records[key]
    p = 0
    while p < len(value):
        end = entity_end(value, p)
        ent = nbtlib.File.parse(io.BytesIO(value[p:end]), byteorder="little")
        if (str(ent.get("id", "")) == "Music"
            and int(ent["x"]) == x
            and int(ent["y"]) == y
            and int(ent["z"]) == z
            and int(ent["note"]) == 0):
            verified_entities += 1
        p = end
if verified_entities != 2:
    raise ValueError("Music entity verification failed: " + str(verified_entities) + "/2")

# All records outside the intended Subchunk and Block Entity keys must be unchanged.
allowed_changed = set(edited)
target_be_key = struct.pack("<iiB", note_positions[0][0] // 16, Z // 16, 0x31)
allowed_changed.add(target_be_key)
for key, value in original.items():
    if key not in allowed_changed and records.get(key) != value:
        raise ValueError("Unexpected modification to original record: " + key.hex())

packed = pack_records(records)
# Parse the packed output again and verify strict key order, uniqueness and count.
pos = 0
previous = None
count = 0
while pos < len(packed):
    if pos + 8 > len(packed):
        raise ValueError("Output record header truncated")
    kl, vl = struct.unpack_from("<II", packed, pos)
    pos += 8
    key = packed[pos:pos + kl]
    pos += kl + vl
    if len(key) != kl or pos > len(packed):
        raise ValueError("Output record truncated")
    if previous is not None and key <= previous:
        raise ValueError("Output keys not strictly sorted")
    previous = key
    count += 1
if count != len(records):
    raise ValueError("Output record count mismatch")

OUTPUT.write_bytes(packed)
REPORT.write_text(json.dumps({
    "result": "PASS",
    "stage": "STAGE2_PULSE_PROPAGATION_CANDIDATE",
    "source": str(SOURCE),
    "output": str(OUTPUT),
    "original_records": len(original),
    "output_records": len(records),
    "edited_subchunks": len(edited),
    "verified_target_blocks": len(expected),
    "new_music_entities": verified_entities,
    "test_coordinates": {
        "z": Z,
        "observer": [OBSERVER_X, Y, Z],
        "break_to_trigger_block": [TRIGGER_X, Y, Z],
        "repeaters": [[x, Y, Z] for x in REPEATER_XS],
        "nodes": [
            {"x": x, "y": Y, "z": Z, "type": kind}
            for x, kind in NODE_BLOCKS
        ],
        "support_y": -1
    },
    "unverified_assumptions": [
        "Observer facing east detects a block change at +X and emits toward -X.",
        "The observer pulse survives the four-stage minimum-delay repeater chain.",
        "The quartz and note-block relay nodes each pass power to the next repeater.",
        "This test does not validate long-chain cumulative timing or four-lane fan-out."
    ]
}, ensure_ascii=False, indent=2), encoding="utf-8")

print("STAGE2 PULSE TEST RECORD BUILD: PASS")
print("Original records:", len(original))
print("Output records:", len(records))
print("Edited Subchunks:", len(edited))
print("Verified target blocks:", len(expected))
print("Verified Music entities:", str(verified_entities) + "/2")
print("Records:", OUTPUT)
print("Report:", REPORT)
