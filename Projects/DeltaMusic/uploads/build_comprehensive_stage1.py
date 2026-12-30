import io, json, struct, sys
from pathlib import Path
import nbtlib
from subchunk_encoder import decode_subchunk
from subchunk_editor import set_block, encode_subchunk

ROOT = Path.home() / "DeltaMusic"
SOURCE = ROOT / "work/template_64_chunk_records.bin"
INVENTORY = ROOT / "output/palette_raw_inventory.json"
OUTPUT = ROOT / "work/music_comprehensive_test_stage1_records.bin"
REPORT = ROOT / "work/music_comprehensive_test_stage1_report.json"

if not SOURCE.exists() or not INVENTORY.exists():
    sys.exit("ERROR: 找不到输入文件，未作任何修改")
if OUTPUT.exists() or REPORT.exists():
    sys.exit("ERROR: 输出文件已存在，为避免覆盖而停止")

def read_records(path):
    data = path.read_bytes()
    pos, records = 0, {}
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("记录头不完整")
        kl, vl = struct.unpack_from("<II", data, pos)
        pos += 8
        key, value = data[pos:pos+kl], data[pos+kl:pos+kl+vl]
        if len(key) != kl or len(value) != vl:
            raise ValueError("记录内容不完整")
        pos += kl + vl
        if key in records:
            raise ValueError("发现重复Key: " + key.hex())
        records[key] = value
    return records

def pack_records(records):
    keys = sorted(records)
    out = bytearray()
    for key in keys:
        value = records[key]
        out += struct.pack("<II", len(key), len(value))
        out += key + value
    return bytes(out)

def skip_payload(data, pos, typ):
    def u16(p): return struct.unpack_from("<H", data, p)[0]
    def i32(p): return struct.unpack_from("<i", data, p)[0]
    if typ == 1: return pos + 1
    if typ == 2: return pos + 2
    if typ == 3: return pos + 4
    if typ == 4: return pos + 8
    if typ == 5: return pos + 4
    if typ == 6: return pos + 8
    if typ == 7:
        n = i32(pos); return pos + 4 + n
    if typ == 8:
        n = u16(pos); return pos + 2 + n
    if typ == 9:
        subtype = data[pos]
        n = i32(pos + 1)
        p = pos + 5
        for _ in range(n):
            p = skip_payload(data, p, subtype)
        return p
    if typ == 10:
        p = pos
        while True:
            t = data[p]
            p += 1
            if t == 0: return p
            n = u16(p)
            p += 2 + n
            p = skip_payload(data, p, t)
    if typ == 11:
        n = i32(pos); return pos + 4 + n * 4
    if typ == 12:
        n = i32(pos); return pos + 4 + n * 8
    raise ValueError("未知NBT Tag类型: " + str(typ))

def entity_end(raw, start=0):
    if raw[start] != 10:
        raise ValueError("实体根标签不是Compound")
    n = struct.unpack_from("<H", raw, start+1)[0]
    p = start + 3 + n
    return skip_payload(raw, p, 10)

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
        name = bytes(b[p+2:p+2+n]).decode("utf-8")
        p += 2 + n
        if name in ("x", "y", "z", "note"):
            expected = 3 if name in ("x", "y", "z") else 1
            if typ != expected:
                raise ValueError("Music字段类型异常: " + name)
            value = {"x":x, "y":y, "z":z, "note":note}[name]
            if typ == 3:
                struct.pack_into("<i", b, p, value)
            else:
                struct.pack_into("<b", b, p, value)
            found.add(name)
        p = skip_payload(b, p, typ)
    if found != {"x", "y", "z", "note"}:
        raise ValueError("Music实体缺少必要字段")
    return bytes(b)

# 读取并检查基线记录
original = read_records(SOURCE)
records = dict(original)
print("基线记录:", len(original))

# 从真实NBT定义构造方块条目
inventory = json.loads(INVENTORY.read_text())
definitions = inventory["definitions"]

def get_block(name, states):
    matches = [
        e for e in definitions
        if e["name"] == "minecraft:" + name
        and e["states"] == states
        and int(e["version"]) == 18168865
    ]
    if len(matches) != 1:
        raise ValueError(f"方块定义匹配数量异常: {name} {states}: {len(matches)}")
    raw = bytes.fromhex(matches[0]["raw_nbt_hex"])
    return nbtlib.File.parse(io.BytesIO(raw), byteorder="little")

blocks = {
    "air": get_block("air", {}),
    "noteblock": get_block("noteblock", {}),
    "light_blue_wool": get_block("light_blue_wool", {}),
    "cherry_planks": get_block("cherry_planks", {}),
    "dirt": get_block("dirt", {}),
    "stone_bricks": get_block("stone_bricks", {}),
    "yellow_concrete_powder": get_block("yellow_concrete_powder", {}),
    "sea_lantern": get_block("sea_lantern", {}),
    "soul_sand": get_block("soul_sand", {}),
    "pumpkin": get_block("pumpkin", {"minecraft:cardinal_direction": nbtlib.String("north")}),
    "emerald_block": get_block("emerald_block", {}),
    "iron_block": get_block("iron_block", {}),
    "hay_block": get_block("hay_block", {
        "deprecated": nbtlib.Byte(0), "pillar_axis": nbtlib.String("y")}),
    "glowstone": get_block("glowstone", {}),
    "waxed_copper": get_block("waxed_copper", {}),
    "clay": get_block("clay", {}),
    "packed_ice": get_block("packed_ice", {}),
    "bone_block": get_block("bone_block", {
        "deprecated": nbtlib.Byte(0), "pillar_axis": nbtlib.String("y")}),
    "gold_block": get_block("gold_block", {}),
    "repeater": get_block("unpowered_repeater", {
        "minecraft:cardinal_direction": nbtlib.String("east"),
        "repeater_delay": nbtlib.Int(0)}),
    "wire": get_block("redstone_wire", {"redstone_signal": nbtlib.Int(0)}),
    "lever": get_block("lever", {
        "lever_direction": nbtlib.String("up_east_west"),
        "open_bit": nbtlib.Byte(0)}),
}

# 每个目标Subchunk只解码一次
edited = {}

def put_block(x, y, z, block):
    cx, cz = x // 16, z // 16
    sy = y // 16
    key = struct.pack("<iiBb", cx, cz, 0x2f, sy)
    if key not in records:
        raise ValueError("缺少目标Subchunk: " + key.hex())
    if key not in edited:
        edited[key] = decode_subchunk(records[key])
    sub = edited[key]
    if not sub["layers"]:
        raise ValueError("Subchunk没有方块层: " + key.hex())
    lx, lz, ly = x % 16, z % 16, y - sy * 16
    index = lx * 256 + lz * 16 + ly
    set_block(sub["layers"][0], index, block)

# 17种音色 + air对照
tests = [
    ("light_blue_wool", "Guitar"),
    ("cherry_planks", "Bass"),
    ("dirt", "Harp"),
    ("stone_bricks", "Bass drum"),
    ("yellow_concrete_powder", "Snare"),
    ("sea_lantern", "Hi-hat"),
    ("soul_sand", "Cow bell"),
    ("pumpkin", "Didgeridoo"),
    ("emerald_block", "Bit"),
    ("iron_block", "Iron xylophone"),
    ("hay_block", "Banjo"),
    ("glowstone", "Pling"),
    ("waxed_copper", "Trumpet"),
    ("clay", "Flute"),
    ("packed_ice", "Chime"),
    ("bone_block", "Xylophone"),
    ("gold_block", "Bell"),
    ("air", "Air control"),
]

positions = []
for i, (support, label) in enumerate(tests):
    x = 132 + i * 5
    put_block(x, -1, 0, blocks[support])
    put_block(x, 0, 0, blocks["noteblock"])
    put_block(x+1, 0, 0, blocks["repeater"])
    put_block(x+2, 0, 0, blocks["wire"])
    put_block(x+3, 0, 0, blocks["lever"])
    positions.append({"x":x, "y":0, "z":0,
                      "support":support, "instrument":label})

for key, sub in edited.items():
    records[key] = encode_subchunk(sub)

# 找到原有Music实体模板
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
    raise ValueError("找不到原有Music实体模板")

# 按Chunk追加18个音符盒实体
added_entities = 0
for item in positions:
    x, y, z = item["x"], item["y"], item["z"]
    cx, cz = x // 16, z // 16
    bekey = struct.pack("<iiB", cx, cz, 0x31)
    entity = patch_music(template, x, y, z, 0)
    be_values[bekey] = be_values.get(bekey, b"") + entity
    added_entities += 1

for key, value in be_values.items():
    records[key] = value

# 确认所有新增键唯一且记录可排序
packed = pack_records(records)
check = read_records_from_bytes = None
# 再读回刚生成的二进制，验证记录数量与顺序
pos, count, previous = 0, 0, None
while pos < len(packed):
    kl, vl = struct.unpack_from("<II", packed, pos)
    pos += 8
    key = packed[pos:pos+kl]
    pos += kl + vl
    if previous is not None and key <= previous:
        raise ValueError("输出Key排序或唯一性验证失败")
    previous = key
    count += 1
if count != len(records):
    raise ValueError("输出记录数量不一致")

# 验证18个实体坐标与音符值
verified = 0
for item in positions:
    key = struct.pack("<iiB", item["x"]//16, 0, 0x31)
    value = records[key]
    p = 0
    while p < len(value):
        end = entity_end(value, p)
        ent = nbtlib.File.parse(io.BytesIO(value[p:end]), byteorder="little")
        if (str(ent.get("id", "")) == "Music"
            and int(ent["x"]) == item["x"]
            and int(ent["y"]) == 0
            and int(ent["z"]) == 0
            and int(ent["note"]) == 0):
            verified += 1
        p = end
if verified != 18:
    raise ValueError(f"新增Music实体验证失败: {verified}/18")

OUTPUT.write_bytes(packed)
REPORT.write_text(json.dumps({
    "source": str(SOURCE),
    "output": str(OUTPUT),
    "original_records": len(original),
    "output_records": len(records),
    "edited_subchunks": len(edited),
    "new_music_entities": added_entities,
    "verified_music_entities": verified,
    "positions": positions,
    "result": "PASS"
}, ensure_ascii=False, indent=2))

print("构建结果: PASS")
print("修改Subchunk:", len(edited))
print("新增Music实体:", added_entities)
print("实体坐标验证:", f"{verified}/18")
print("输出记录:", len(records))
print("记录文件:", OUTPUT)
print("报告文件:", REPORT)
