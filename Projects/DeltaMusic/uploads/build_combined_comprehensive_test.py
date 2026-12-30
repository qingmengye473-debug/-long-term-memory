#!/usr/bin/env python3
import hashlib
import io
import json
import struct
import sys
from collections import Counter
from pathlib import Path

# Allow imports from the sibling scripts directory when run from any cwd.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import nbtlib
from subchunk_encoder import decode_subchunk
from subchunk_editor import set_block, encode_subchunk, identity

ROOT = Path.home() / "DeltaMusic"
SOURCE = ROOT / "work/music_comprehensive_test_stage1_records.bin"
INVENTORY = ROOT / "output/palette_raw_inventory.json"
LAYOUT = ROOT / "work/combined_comprehensive_test_layout_v1.json"
SCHEDULE = ROOT / "work/redstone_trigger_schedule_instruments.json"
TIMING_PLAN = ROOT / "work/four_lane_timing_plan_preliminary.json"
OUTPUT = ROOT / "work/music_combined_comprehensive_test_records.bin"
REPORT = ROOT / "work/music_combined_comprehensive_test_report.json"

SUPERFLAT_ASSUMPTION = "Minecraft Bedrock 1.26.51 superflat world, user-confirmed"
VERSION = 18168865

def fail(message):
    raise ValueError(message)

def read_records(path):
    data = path.read_bytes()
    pos = 0
    records = {}
    while pos < len(data):
        if pos + 8 > len(data):
            fail("record header truncated")
        kl, vl = struct.unpack_from("<II", data, pos)
        pos += 8
        if kl == 0 or kl > 1024 * 1024 or vl > 64 * 1024 * 1024:
            fail("record length invalid")
        key = data[pos:pos + kl]
        value = data[pos + kl:pos + kl + vl]
        if len(key) != kl or len(value) != vl:
            fail("record body truncated")
        pos += kl + vl
        if key in records:
            fail("duplicate record key: " + key.hex())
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
    def u16(p): return struct.unpack_from("<H", data, p)[0]
    def i32(p): return struct.unpack_from("<i", data, p)[0]
    if typ == 1: return pos + 1
    if typ == 2: return pos + 2
    if typ == 3: return pos + 4
    if typ == 4: return pos + 8
    if typ == 5: return pos + 4
    if typ == 6: return pos + 8
    if typ == 7:
        n = i32(pos)
        if n < 0: fail("negative NBT byte-array length")
        return pos + 4 + n
    if typ == 8:
        n = u16(pos)
        return pos + 2 + n
    if typ == 9:
        subtype = data[pos]
        n = i32(pos + 1)
        if n < 0: fail("negative NBT list length")
        p = pos + 5
        for _ in range(n):
            p = skip_payload(data, p, subtype)
        return p
    if typ == 10:
        p = pos
        while True:
            if p >= len(data): fail("unterminated NBT compound")
            t = data[p]
            p += 1
            if t == 0: return p
            n = u16(p)
            p += 2 + n
            p = skip_payload(data, p, t)
    if typ == 11:
        n = i32(pos)
        if n < 0: fail("negative NBT int-array length")
        return pos + 4 + n * 4
    if typ == 12:
        n = i32(pos)
        if n < 0: fail("negative NBT long-array length")
        return pos + 4 + n * 8
    fail("unknown NBT tag type " + str(typ))

def entity_end(raw, start=0):
    if start >= len(raw) or raw[start] != 10:
        fail("Block Entity root is not Compound")
    n = struct.unpack_from("<H", raw, start + 1)[0]
    p = start + 3 + n
    end = skip_payload(raw, p, 10)
    if end > len(raw): fail("Block Entity exceeds record")
    return end

def patch_music(raw, x, y, z, note):
    b = bytearray(raw)
    p = 3 + struct.unpack_from("<H", b, 1)[0]
    found = set()
    while True:
        if p >= len(b): fail("truncated Music NBT")
        typ = b[p]
        p += 1
        if typ == 0: break
        n = struct.unpack_from("<H", b, p)[0]
        name = bytes(b[p + 2:p + 2 + n]).decode("utf-8")
        p += 2 + n
        if name in ("x", "y", "z", "note"):
            expected = 3 if name in ("x", "y", "z") else 1
            if typ != expected: fail("Music field type mismatch: " + name)
            value = {"x": x, "y": y, "z": z, "note": note}[name]
            if typ == 3: struct.pack_into("<i", b, p, value)
            else: struct.pack_into("<b", b, p, value)
            found.add(name)
        p = skip_payload(b, p, typ)
    if found != {"x", "y", "z", "note"}:
        fail("Music template missing x/y/z/note")
    return bytes(b)

def key_subchunk(x, y, z):
    return struct.pack("<iiBb", x // 16, z // 16, 0x2f, y // 16)

def key_block_entities(x, z):
    return struct.pack("<iiB", x // 16, z // 16, 0x31)

def load_inventory(path):
    inv = json.loads(path.read_text())
    defs = inv["definitions"]
    cache = {}
    def get(name, states):
        key = (name, json.dumps(states, sort_keys=True))
        if key in cache: return cache[key]
        matches = [
            d for d in defs
            if d["name"] == name
            and d["states"] == states
            and int(d["version"]) == VERSION
        ]
        if len(matches) != 1:
            fail(f"palette definition count != 1: {name} {states}: {len(matches)}")
        raw = bytes.fromhex(matches[0]["raw_nbt_hex"])
        block = nbtlib.File.parse(io.BytesIO(raw), byteorder="little")
        cache[key] = block
        return block
    return get

def main():
    for path in (SOURCE, INVENTORY, LAYOUT, SCHEDULE, TIMING_PLAN):
        if not path.is_file(): fail("missing input file: " + str(path))
    for path in (OUTPUT, REPORT):
        if path.exists(): fail("refusing to overwrite existing output: " + str(path))

    layout = json.loads(LAYOUT.read_text())
    schedule = json.loads(SCHEDULE.read_text())
    timing = json.loads(TIMING_PLAN.read_text())

    if layout.get("schema") != "deltamusic_combined_comprehensive_test_layout_v1":
        fail("unexpected layout schema")
    if layout.get("map_assumption") != SUPERFLAT_ASSUMPTION:
        fail("superflat assumption missing or changed")
    if len(layout["modules"]["pitch_0_24"]["tests"]) != 25:
        fail("pitch module must contain exactly 25 tests")
    if len(layout["modules"]["four_lane_playback"]["lanes"]) != 4:
        fail("four playback lanes required")

    original = read_records(SOURCE)
    records = dict(original)
    print("Source records:", len(original))

    get_block = load_inventory(INVENTORY)
    blocks = {}
    blocks["noteblock"] = get_block("minecraft:noteblock", {})
    blocks["dirt"] = get_block("minecraft:dirt", {})
    blocks["stone"] = get_block("minecraft:stone", {})
    blocks["redstone_lamp"] = get_block("minecraft:redstone_lamp", {})
    blocks["quartz"] = get_block("minecraft:quartz_block", {"pillar_axis": nbtlib.String("y")})
    blocks["observer"] = get_block("minecraft:observer", {
        "minecraft:facing_direction": nbtlib.String("east"),
        "powered_bit": nbtlib.Byte(0)
    })
    blocks["wire"] = get_block("minecraft:redstone_wire", {"redstone_signal": nbtlib.Int(0)})
    blocks["lever"] = get_block("minecraft:lever", {
        "lever_direction": nbtlib.String("up_east_west"),
        "open_bit": nbtlib.Byte(0)
    })
    blocks["repeaters"] = {
        state: get_block("minecraft:unpowered_repeater", {
            "minecraft:cardinal_direction": nbtlib.String("east"),
            "repeater_delay": nbtlib.Int(state)
        }) for state in range(4)
    }
    support_names = set()
    for lane in layout["modules"]["four_lane_playback"]["lanes"]:
        support_names.update(e["support_block"] for e in lane["events"])
    for name in support_names:
        short = name.removeprefix("minecraft:")
        blocks["support:" + name] = get_block(name, {})
    blocks["support:minecraft:dirt"] = get_block("minecraft:dirt", {})

    # Decode original Subchunks once and validate every target against the scanned terrain.
    original_subs = {}
    edited_subs = {}
    def original_sub(key):
        if key not in original:
            fail("missing target Subchunk: " + key.hex())
        if key not in original_subs:
            original_subs[key] = decode_subchunk(original[key])
        return original_subs[key]

    def original_name(x, y, z):
        key = key_subchunk(x, y, z)
        sub = original_sub(key)
        if not sub["layers"]: fail("target Subchunk has no block layer")
        idx = (x % 16) * 256 + (z % 16) * 16 + (y % 16)
        layer = sub["layers"][0]
        entry = layer["palette"][layer["indices"][idx]]
        return str(entry["name"])

    # Planned coordinate map: each coordinate may be assigned exactly once.
    targets = {}
    def plan(x, y, z, block, expected_name, label):
        coord = (int(x), int(y), int(z))
        if coord in targets:
            fail("coordinate collision: " + str(coord) + " / " + label + " vs " + targets[coord]["label"])
        targets[coord] = {
            "block": block,
            "expected": expected_name,
            "label": label
        }

    # Continuous quartz foundation. The user scan found exactly 341*15 dirt blocks.
    for x in range(260, 601):
        for z in range(-16, -1):
            plan(x, -2, z, blocks["quartz"], "minecraft:dirt", "quartz_foundation")

    # One three-block-high quartz side wall. Z=-17 is deliberately omitted:
    # its Subchunk records are missing in the user's scan.
    for x in range(355, 601):
        for y in (1, 2, 3):
            plan(x, y, -1, blocks["quartz"], "minecraft:air", "quartz_side_wall_z_minus_1")

    pitch = layout["modules"]["pitch_0_24"]
    pitch_coords = []
    for item in pitch["tests"]:
        x, y, z = item["x"], item["y"], item["z"]
        if item["pitch_value"] != item["music_entity_note"] or not 0 <= item["music_entity_note"] <= 24:
            fail("pitch value mismatch/out of range")
        plan(x, -1, z, blocks["support:minecraft:dirt"], "minecraft:grass_block", "pitch_support")
        plan(x, y, z, blocks["noteblock"], "minecraft:snow_layer", "pitch_note")
        plan(item["repeater"]["x"], y, z,
             blocks["repeaters"][item["repeater"]["delay_state"]],
             "minecraft:snow_layer", "pitch_repeater")
        plan(item["wire"]["x"], y, z, blocks["wire"], "minecraft:snow_layer", "pitch_wire")
        plan(item["lever"]["x"], y, z, blocks["lever"], "minecraft:snow_layer", "pitch_lever")
        pitch_coords.append((x, y, z, item["music_entity_note"], "pitch"))

    pulse = layout["modules"]["pulse_retrigger"]
    for x in range(pulse["support"]["x_min"], pulse["support"]["x_max"] + 1):
        plan(x, -1, pulse["z"], blocks["support:minecraft:dirt"],
             "minecraft:grass_block", "pulse_support")
    plan(pulse["observer"]["x"], pulse["y"], pulse["z"], blocks["observer"],
         "minecraft:snow_layer", "pulse_observer")
    plan(pulse["trigger"]["x"], pulse["y"], pulse["z"], blocks["stone"],
         "minecraft:snow_layer", "pulse_trigger")
    pulse_coords = []
    for node in pulse["nodes"]:
        if node["type"] == "noteblock":
            plan(node["x"], node["y"], node["z"], blocks["noteblock"],
                 "minecraft:snow_layer", "pulse_note")
            pulse_coords.append((node["x"], node["y"], node["z"], node["note"], "pulse"))
        elif node["type"] == "redstone_lamp":
            plan(node["x"], node["y"], node["z"], blocks["redstone_lamp"],
                 "minecraft:snow_layer", "pulse_unlit_lamp")
        else:
            fail("unknown pulse node type: " + str(node["type"]))
    for repeater in pulse["repeaters"]:
        plan(repeater["x"], repeater["y"], repeater["z"],
             blocks["repeaters"][repeater["delay_state"]],
             "minecraft:snow_layer", "pulse_repeater")

    playback = layout["modules"]["four_lane_playback"]
    lane_coords = []
    for lane in playback["lanes"]:
        for event in lane["events"]:
            support = event["support_block"]
            if "support:" + support not in blocks:
                fail("missing support palette block: " + support)
            plan(event["x"], -1, event["z"], blocks["support:" + support],
                 "minecraft:grass_block", "lane_support")
            plan(event["x"], event["y"], event["z"], blocks["noteblock"],
                 "minecraft:snow_layer", "lane_note")
            lane_coords.append((event["x"], event["y"], event["z"], event["note"], "lane"))
        for repeater in lane["repeaters"]:
            plan(repeater["x"], repeater["y"], repeater["z"],
                 blocks["repeaters"][repeater["delay_state"]],
                 "minecraft:snow_layer", "lane_repeater")
        for lamp in lane["lamps"]:
            plan(lamp["x"], 0, lamp["z"], blocks["redstone_lamp"],
                 "minecraft:snow_layer", "lane_unlit_lamp")

    fanout = layout["modules"]["four_lane_fanout"]
    observer = fanout["trigger"]["observer"]
    trigger = fanout["trigger"]["break_block"]
    wire = fanout["trigger"]["observer_output_wire"]
    plan(observer["x"], observer["y"], observer["z"], blocks["observer"],
         "minecraft:snow_layer", "fanout_observer")
    plan(trigger["x"], trigger["y"], trigger["z"], blocks["stone"],
         "minecraft:snow_layer", "fanout_trigger")
    plan(wire["x"], wire["y"], wire["z"], blocks["wire"],
         "minecraft:snow_layer", "fanout_output_wire")
    for item in fanout["common_bus"]["wire_positions"]:
        if (item["x"], item["y"], item["z"]) == (wire["x"], wire["y"], wire["z"]):
            continue
        plan(item["x"], item["y"], item["z"], blocks["wire"],
             "minecraft:snow_layer", "fanout_bus_wire")
    for branch in fanout["branches"]:
        endpoint = branch["endpoint"]
        plan(endpoint["x"], endpoint["y"], endpoint["z"], blocks["wire"],
             "minecraft:snow_layer", "fanout_branch_wire")
        start_repeater = branch["input_repeater"]
        plan(start_repeater["x"], start_repeater["y"], start_repeater["z"],
             blocks["repeaters"][start_repeater["delay_state"]],
             "minecraft:snow_layer", "fanout_lane_start_repeater")

    # Verify source terrain and ensure every requested target Subchunk exists before editing.
    print("Planned block placements:", len(targets))
    baseline_counts = Counter()
    for (x, y, z), item in targets.items():
        key = key_subchunk(x, y, z)
        if key not in original:
            fail("target Subchunk missing before edit: " + key.hex() + " at " + str((x,y,z)))
        actual = original_name(x, y, z)
        if actual != item["expected"]:
            fail(f"baseline mismatch at {(x,y,z)}: expected {item['expected']}, found {actual}")
        baseline_counts[item["expected"]] += 1

    # Schedule/manifest integrity: exact multiset of all 328 note events.
    expected_events = Counter()
    for t in schedule["triggers"]:
        expected_events[(t["step"], t["instrument"], t["support_block"],
                         t["note_block_value"], t["pitch"])] += 1
    actual_events = Counter()
    for lane in playback["lanes"]:
        for e in lane["events"]:
            actual_events[(e["step"], e["instrument"], e["support_block"],
                           e["note"], e["pitch"])] += 1
    if expected_events != actual_events:
        fail("lane events do not exactly match source trigger schedule")
    if sum(expected_events.values()) != 328:
        fail("source trigger count is not 328")

    # Recheck timing-plan repeater segment sums.
    timing_lanes = timing["lanes"]
    if len(timing_lanes) != 4:
        fail("timing plan does not contain four lanes")
    for lane in timing_lanes:
        if len(lane["events"]) != 82 or len(lane["segments"]) != 81:
            fail("unexpected timing-plan lane event/segment count")
        for i, segment in enumerate(lane["segments"]):
            if sum(segment["repeater_delays_redstone_ticks"]) != segment["delta_steps"]:
                fail("repeater delay sum mismatch in timing plan")

    # Prepare edited Subchunks in memory only.
    for (x, y, z), item in targets.items():
        key = key_subchunk(x, y, z)
        if key not in edited_subs:
            edited_subs[key] = decode_subchunk(original[key])
        sub = edited_subs[key]
        if not sub["layers"]: fail("target Subchunk has no block layer")
        idx = (x % 16) * 256 + (z % 16) * 16 + (y % 16)
        set_block(sub["layers"][0], idx, item["block"])

    # Locate a real Music entity template and preserve all existing Block Entity bytes.
    be_original = {k: v for k, v in original.items() if len(k) == 9 and k[-1] == 0x31}
    be_values = dict(be_original)
    template = None
    existing_music_coords = set()
    original_non_music_count = 0
    original_music_count = 0
    for key, value in be_original.items():
        p = 0
        while p < len(value):
            end = entity_end(value, p)
            raw = value[p:end]
            ent = nbtlib.File.parse(io.BytesIO(raw), byteorder="little")
            if str(ent.get("id", "")) == "Music":
                original_music_count += 1
                existing_music_coords.add((int(ent["x"]), int(ent["y"]), int(ent["z"])))
                if template is None: template = raw
            else:
                original_non_music_count += 1
            p = end
    if template is None: fail("no existing Music entity template found")

    music_targets = pitch_coords + pulse_coords + lane_coords
    target_coord_set = set()
    for x, y, z, note, label in music_targets:
        coord = (x, y, z)
        if coord in target_coord_set: fail("duplicate new Music entity target: " + str(coord))
        target_coord_set.add(coord)
        if coord in existing_music_coords:
            fail("Music entity already exists at target coordinate: " + str(coord))
        if not 0 <= int(note) <= 24:
            fail("Music note value outside 0..24 at " + str(coord))
        bekey = key_block_entities(x, z)
        be_values[bekey] = be_values.get(bekey, b"") + patch_music(template, x, y, z, int(note))

    # Encode all edited Subchunks and merge Block Entity records.
    for key, sub in edited_subs.items():
        records[key] = encode_subchunk(sub)
    for key, value in be_values.items():
        if key not in be_original or value != be_original[key]:
            records[key] = value

    # Validate that only declared Subchunks and Block Entity keys changed.
    allowed_changed = set(edited_subs) | {
        key for key in be_values if be_values.get(key) != be_original.get(key)
    }
    for key, value in original.items():
        if key not in allowed_changed and records.get(key) != value:
            fail("unintended original record changed: " + key.hex())
    for key in records:
        if key not in original and (len(key) != 9 or key[-1] != 0x31):
            fail("unexpected new non-Block-Entity record: " + key.hex())
    for key in be_original:
        if key in allowed_changed and not records[key].startswith(be_original[key]):
            fail("existing Block Entity bytes were not preserved: " + key.hex())

    # Decode/encode round-trip, and verify every non-target cell in edited layer 0 is unchanged.
    targets_by_key = {}
    for x, y, z in targets:
        targets_by_key.setdefault(key_subchunk(x, y, z), set()).add(
            (x % 16) * 256 + (z % 16) * 16 + (y % 16)
        )
    for key, edited in edited_subs.items():
        decoded = decode_subchunk(records[key])
        if len(decoded["layers"]) != len(original_sub(key)["layers"]):
            fail("Subchunk layer count changed")
        target_indices = targets_by_key[key]
        old_layer = original_sub(key)["layers"][0]
        new_layer = decoded["layers"][0]
        for i in range(4096):
            if i in target_indices: continue
            old_entry = old_layer["palette"][old_layer["indices"][i]]
            new_entry = new_layer["palette"][new_layer["indices"][i]]
            if identity(old_entry) != identity(new_entry):
                fail("non-target block changed in Subchunk " + key.hex() + " index " + str(i))
        for layer_index in range(1, len(decoded["layers"])):
            old_layer = original_sub(key)["layers"][layer_index]
            new_layer = decoded["layers"][layer_index]
            if len(old_layer["indices"]) != len(new_layer["indices"]):
                fail("secondary layer size mismatch")
            for i in range(4096):
                a = old_layer["palette"][old_layer["indices"][i]]
                b = new_layer["palette"][new_layer["indices"][i]]
                if identity(a) != identity(b):
                    fail("secondary layer changed in " + key.hex())
    # Verify placed block names after serialization.
    for (x, y, z), item in targets.items():
        sub = decode_subchunk(records[key_subchunk(x, y, z)])
        idx = (x % 16) * 256 + (z % 16) * 16 + (y % 16)
        entry = sub["layers"][0]["palette"][sub["layers"][0]["indices"][idx]]
        if identity(entry) != identity(item["block"]):
            fail("serialized target block/state mismatch at " + str((x,y,z)))

    # Verify exact Music entity coordinate/note set after appending.
    found_new = {}
    final_music_count = 0
    final_non_music_count = 0
    for key, value in records.items():
        if len(key) != 9 or key[-1] != 0x31: continue
        p = 0
        while p < len(value):
            end = entity_end(value, p)
            ent = nbtlib.File.parse(io.BytesIO(value[p:end]), byteorder="little")
            if str(ent.get("id", "")) == "Music":
                final_music_count += 1
                coord = (int(ent["x"]), int(ent["y"]), int(ent["z"]))
                if coord in target_coord_set:
                    if coord in found_new: fail("duplicate new Music entity at " + str(coord))
                    found_new[coord] = int(ent["note"])
            else:
                final_non_music_count += 1
            p = end
    expected_new = {(x, y, z): int(note) for x, y, z, note, _ in music_targets}
    if found_new != expected_new:
        fail("new Music entity coordinate/note validation mismatch")
    if final_music_count != original_music_count + len(music_targets):
        fail("Music entity total count mismatch")
    if final_non_music_count != original_non_music_count:
        fail("non-Music Block Entity count changed")

    packed = pack_records(records)
    # Strictly parse packed output again and confirm record count and ordering.
    check = read_records_from_bytes(packed)
    if len(check) != len(records): fail("packed record count mismatch")
    if list(check) != sorted(check): fail("packed record ordering mismatch")

    # A full in-memory structural preflight; do not create or modify any files.
    if "--check-only" in sys.argv[1:]:
        print("PREFLIGHT PASS (no files written)")
        print("Edited Subchunks:", len(edited_subs))
        print("Placed blocks:", len(targets))
        print("New Music entities:", len(music_targets))
        print("Preserved existing Music:", original_music_count)
        print("Preserved non-Music Block Entities:", original_non_music_count)
        print("Records:", len(original), "->", len(records))
        return

    # No output is written until all structural checks above have passed.
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(packed)
    report = {
        "result": "PASS",
        "status": "STRUCTURAL_BUILD_ONLY_NOT_IN_GAME_VERIFIED",
        "source": str(SOURCE),
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "output": str(OUTPUT),
        "output_sha256": hashlib.sha256(packed).hexdigest(),
        "map_assumption": SUPERFLAT_ASSUMPTION,
        "original_records": len(original),
        "output_records": len(records),
        "edited_subchunks": len(edited_subs),
        "changed_block_entity_records": len(allowed_changed - set(edited_subs)),
        "new_music_entities": len(music_targets),
        "verified_new_music_entities": len(found_new),
        "preserved_original_music_entities": original_music_count,
        "preserved_non_music_entities": original_non_music_count,
        "placed_blocks": len(targets),
        "quartz_foundation_blocks": 341 * 15,
        "quartz_side_wall_blocks": 246 * 3,
        "pitch_tests": len(pitch_coords),
        "pulse_notes": len(pulse_coords),
        "four_lane_notes": len(lane_coords),
        "four_lane_totals": playback["totals"],
        "baseline_counts": dict(baseline_counts),
        "changed_subchunk_keys": [k.hex() for k in sorted(edited_subs)],
        "changed_block_entity_keys": [k.hex() for k in sorted(allowed_changed - set(edited_subs))],
        "validation": {
            "target_subchunks_exist": True,
            "baseline_blocks_match_user_scans": True,
            "coordinate_collisions": False,
            "schedule_event_multiset_exact": True,
            "timing_segment_delay_sums": True,
            "non_target_blocks_in_edited_subchunks_preserved": True,
            "secondary_subchunk_layers_preserved": True,
            "original_records_outside_declared_keys_preserved": True,
            "original_block_entity_bytes_preserved_as_prefix": True,
            "new_music_coordinates_and_notes_exact": True,
            "leveldb_roundtrip": "NOT_YET_RUN",
            "mcworld_package": "NOT_YET_CREATED",
            "bedrock_in_game": "NOT_YET_VERIFIED"
        },
        "next": "Run the generic LevelDB writer to a fresh DB path, package from a fresh Stage1 world copy, then import this single consolidated map for in-game tests."
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print("BUILD PASS")
    print("Edited Subchunks:", len(edited_subs))
    print("Placed blocks:", len(targets))
    print("New Music entities:", len(music_targets))
    print("Preserved existing Music:", original_music_count)
    print("Preserved non-Music Block Entities:", original_non_music_count)
    print("Records:", len(original), "->", len(records))
    print("Output:", OUTPUT)
    print("Report:", REPORT)

def read_records_from_bytes(data):
    pos = 0
    records = {}
    previous = None
    while pos < len(data):
        if pos + 8 > len(data): fail("packed record header truncated")
        kl, vl = struct.unpack_from("<II", data, pos)
        pos += 8
        key = data[pos:pos + kl]
        value = data[pos + kl:pos + kl + vl]
        if len(key) != kl or len(value) != vl: fail("packed record truncated")
        pos += kl + vl
        if previous is not None and key <= previous: fail("packed keys not strictly ordered")
        previous = key
        if key in records: fail("duplicate packed key")
        records[key] = value
    return records

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("BUILD ABORTED:", type(exc).__name__, str(exc))
        sys.exit(1)
