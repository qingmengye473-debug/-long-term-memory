#!/usr/bin/env python3
"""Create a coordinate-only six-lane layout candidate from song_schedule.json.

No world/database files are read or written. The input pulse source is an
interface coordinate only; fanout and startup timing remain unverified.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path

EXPECTED_SHA = "4a4b0e4aa71a69450f55299e1aedb21bccd2242d6d4a9630d0deb3d5d812abea"
FIRST_EVENT_X = 600
LANE_Z_START = -25
LANE_Z_SPACING = 4
EVENT_Y = 0
SUPPORT_Y = -1
REPEATER_ORIENTATION = "east-facing; output toward -X (inherited from prior spatial candidate)"


def encode_delays(total):
    if total < 1:
        raise ValueError(f"Invalid positive delay required, got {total}")
    values = []
    left = int(total)
    while left:
        v = min(4, left)
        values.append(v)
        left -= v
    return values


def add_block(blocks, occupied, kind, block_name, x, y, z, **extra):
    key = (x, y, z)
    if key in occupied:
        raise ValueError(f"Coordinate collision at {key}: {occupied[key]} vs {kind}")
    occupied[key] = kind
    row = {"kind": kind, "block": block_name, "x": x, "y": y, "z": z}
    row.update(extra)
    blocks.append(row)


def main():
    ap = argparse.ArgumentParser(description="Plan six-lane song layout coordinates only.")
    ap.add_argument("schedule", type=Path)
    args = ap.parse_args()
    schedule_path = args.schedule.expanduser().resolve()
    schedule = json.loads(schedule_path.read_text(encoding="utf-8"))
    if schedule.get("schema") != "deltamusic_song_specific_schedule_v1":
        raise SystemExit("Unexpected schedule schema.")
    source = schedule["song"]
    if source.get("sha256") != EXPECTED_SHA:
        raise SystemExit("Unexpected source MIDI SHA-256.")
    if schedule.get("lane_count") != 6 or schedule.get("note_count") != 2589:
        raise SystemExit("Expected this song's 2,589-event / six-lane schedule.")

    events = schedule["events"]
    if len(events) != 2589 or len({e["trigger_id"] for e in events}) != len(events):
        raise SystemExit("Event count/trigger IDs are invalid.")
    by_id = {e["trigger_id"]: e for e in events}
    lanes = schedule["lanes"]
    if len(lanes) != 6:
        raise SystemExit("Expected exactly six lane definitions.")

    blocks = []
    occupied = {}
    lane_reports = []
    event_ids_seen = []
    for lane_index, lane in enumerate(lanes):
        lane_no = int(lane["lane"])
        if lane_no != lane_index + 1:
            raise SystemExit("Lane numbers must be ordered 1..6.")
        z = LANE_Z_START + lane_index * LANE_Z_SPACING
        lane_events = [by_id[x] for x in lane["events"]]
        if len(lane_events) != int(lane["event_count"]):
            raise SystemExit(f"Lane {lane_no}: event count mismatch.")
        if any(int(e["lane"]) != lane_no for e in lane_events):
            raise SystemExit(f"Lane {lane_no}: event assigned to wrong lane.")
        steps = [int(e["schedule_step"]) for e in lane_events]
        if any(b <= a for a, b in zip(steps, steps[1:])):
            raise SystemExit(f"Lane {lane_no}: events are not strictly increasing.")
        if not lane_events:
            raise SystemExit(f"Lane {lane_no} is empty.")

        # Place event nodes from east to west. Every inter-event segment has
        # N repeaters and N-1 relay lamps, spanning 2N blocks.
        x = FIRST_EVENT_X
        event_coords = []
        repeater_count = 0
        relay_count = 0
        for i, event in enumerate(lane_events):
            add_block(blocks, occupied, "note_block", "minecraft:noteblock",
                      x, EVENT_Y, z, trigger_id=event["trigger_id"],
                      note_block_value=int(event["note_block_value"]),
                      support_block=event["support_block"],
                      mapped_pitch=int(event["mapped_pitch"]),
                      original_pitch=int(event["original_pitch"]))
            add_block(blocks, occupied, "support_block", event["support_block"],
                      x, SUPPORT_Y, z, trigger_id=event["trigger_id"])
            event_coords.append({"trigger_id": event["trigger_id"], "x": x, "y": EVENT_Y, "z": z})
            event_ids_seen.append(event["trigger_id"])
            if i == len(lane_events) - 1:
                continue
            segment = lane["segments"][i]
            if segment["from_trigger_id"] != event["trigger_id"] or segment["to_trigger_id"] != lane_events[i+1]["trigger_id"]:
                raise SystemExit(f"Lane {lane_no}: segment/event ordering mismatch.")
            delays = [int(v) for v in segment["repeater_delays_redstone_ticks"]]
            delta = int(segment["delta_steps"])
            if not delays or any(not 1 <= d <= 4 for d in delays) or sum(delays) != delta:
                raise SystemExit(f"Lane {lane_no}: invalid repeater encoding.")
            if len(delays) != int(segment["repeater_count"]):
                raise SystemExit(f"Lane {lane_no}: repeater count mismatch.")
            for j, delay in enumerate(delays):
                rx = x - (2*j + 1)
                add_block(blocks, occupied, "repeater", "minecraft:unpowered_repeater",
                          rx, EVENT_Y, z, delay_redstone_ticks=delay,
                          repeater_state=delay-1, orientation=REPEATER_ORIENTATION,
                          segment_from=segment["from_trigger_id"],
                          segment_to=segment["to_trigger_id"])
                repeater_count += 1
                if j < len(delays)-1:
                    lx = x - (2*j + 2)
                    add_block(blocks, occupied, "relay_lamp", "minecraft:redstone_lamp",
                              lx, EVENT_Y, z, initial_state="unlit",
                              segment_from=segment["from_trigger_id"],
                              segment_to=segment["to_trigger_id"])
                    relay_count += 1
            x -= 2 * len(delays)
            if x != event_coords[-1]["x"] - 2*len(delays):
                raise AssertionError("Segment coordinate progression failed.")
            if x != FIRST_EVENT_X - 2*sum(
                len([int(v) for v in s["repeater_delays_redstone_ticks"]])
                for s in lane["segments"][:i+1]
            ):
                raise AssertionError("Cumulative X coordinate mismatch.")

        # Startup chain delays the common time-zero input until this lane's
        # first scheduled event. It is a candidate interface, not a proven circuit.
        startup_steps = int(lane["startup_delay_steps"])
        startup_delays = encode_delays(startup_steps)
        first_x = event_coords[0]["x"]
        for j, delay in enumerate(startup_delays):
            rx = first_x + 2*len(startup_delays) - (2*j + 1)
            add_block(blocks, occupied, "startup_repeater", "minecraft:unpowered_repeater",
                      rx, EVENT_Y, z, delay_redstone_ticks=delay,
                      repeater_state=delay-1, orientation=REPEATER_ORIENTATION,
                      lane=lane_no, startup_for_step=startup_steps)
            if j < len(startup_delays)-1:
                lx = first_x + 2*len(startup_delays) - (2*j + 2)
                add_block(blocks, occupied, "startup_relay_lamp", "minecraft:redstone_lamp",
                          lx, EVENT_Y, z, initial_state="unlit", lane=lane_no)
        input_x = first_x + 2*len(startup_delays)
        lane_reports.append({
            "lane": lane_no,
            "z": z,
            "event_count": len(lane_events),
            "first_step": steps[0],
            "last_step": steps[-1],
            "first_event": event_coords[0],
            "last_event": event_coords[-1],
            "startup_delay_steps": startup_steps,
            "startup_repeater_delays_redstone_ticks": startup_delays,
            "startup_repeater_count": len(startup_delays),
            "startup_relay_count": max(0, len(startup_delays)-1),
            "input_port_coordinate": {"x": input_x, "y": EVENT_Y, "z": z},
            "inter_event_repeater_count": repeater_count,
            "inter_event_relay_count": relay_count,
            "event_coordinates": event_coords,
        })

    if len(event_ids_seen) != len(events) or len(set(event_ids_seen)) != len(events) or set(event_ids_seen) != set(by_id):
        raise SystemExit("Layout does not contain every source trigger exactly once.")

    counts = collections.Counter(x["kind"] for x in blocks)
    expected_inter_repeaters = sum(int(x["inter_event_repeater_count"]) for x in lanes)
    expected_inter_relays = sum(int(x["inter_event_relay_count"]) for x in lanes)
    actual_inter_repeaters = sum(x["inter_event_repeater_count"] for x in lane_reports)
    actual_inter_relays = sum(x["inter_event_relay_count"] for x in lane_reports)
    startup_repeaters = counts["startup_repeater"]
    startup_relays = counts["startup_relay_lamp"]
    if actual_inter_repeaters != expected_inter_repeaters or actual_inter_relays != expected_inter_relays:
        raise SystemExit("Inter-event physical counts do not match schedule.")

    xs = [b["x"] for b in blocks]
    zs = [b["z"] for b in blocks]
    ys = [b["y"] for b in blocks]
    layout = {
        "schema": "deltamusic_song_specific_six_lane_layout_v1",
        "status": "COORDINATE_CANDIDATE_ONLY_NOT_WORLD_BUILT_OR_IN_GAME_VERIFIED",
        "source_schedule": str(schedule_path.name),
        "source_midi": source,
        "coordinate_system": {
            "first_event_x": FIRST_EVENT_X,
            "event_order": "east-to-west; X decreases",
            "lane_z_start": LANE_Z_START,
            "lane_z_spacing": LANE_Z_SPACING,
            "event_y": EVENT_Y,
            "support_y": SUPPORT_Y,
            "repeater_orientation": REPEATER_ORIENTATION,
            "repeater_state_mapping": "state = redstone_ticks - 1",
            "relay_block": "minecraft:redstone_lamp, initially unlit",
            "note_block_support": "per-event support block from schedule",
        },
        "startup_design": {
            "common_input_assumption": "One synchronized pulse is presented at each lane input port at global schedule step 0.",
            "method": "Per-lane repeater chain whose summed delays equal that lane's first event step.",
            "warning": "Input pulse source, six-way synchronization, repeater orientation/state, and startup propagation are not physically verified by this coordinate plan.",
        },
        "lanes": lane_reports,
        "blocks": blocks,
        "counts": {
            "note_blocks": counts["note_block"],
            "support_blocks": counts["support_block"],
            "inter_event_repeaters": actual_inter_repeaters,
            "inter_event_relay_lamps": actual_inter_relays,
            "startup_repeaters": startup_repeaters,
            "startup_relay_lamps": startup_relays,
            "total_repeaters": counts["repeater"] + startup_repeaters,
            "total_relay_lamps": counts["relay_lamp"] + startup_relays,
            "total_block_positions": len(blocks),
            "unique_coordinates": len(occupied),
        },
        "bounds_including_support_blocks": {
            "min_x": min(xs), "max_x": max(xs),
            "min_y": min(ys), "max_y": max(ys),
            "min_z": min(zs), "max_z": max(zs),
        },
        "integrity": {
            "scheduled_events": len(events),
            "placed_note_blocks": counts["note_block"],
            "placed_support_blocks": counts["support_block"],
            "every_trigger_once": len(event_ids_seen) == len(set(event_ids_seen)) == len(events),
            "coordinate_collision_free": len(occupied) == len(blocks),
            "all_note_values_0_to_24": all(0 <= int(e["note_block_value"]) <= 24 for e in events),
            "all_repeaters_delay_1_to_4": all(1 <= int(b.get("delay_redstone_ticks", 1)) <= 4 for b in blocks if "repeater" in b["kind"]),
            "all_segment_delays_match": all(sum(int(v) for v in s["repeater_delays_redstone_ticks"]) == int(s["delta_steps"]) for l in lanes for s in l["segments"]),
        },
        "not_yet_verified": [
            "The 6 input ports must receive a synchronized common pulse.",
            "Startup chains must be tested for exact first-note timing (steps 16, 21, 27).",
            "Repeater state/orientation and lamp relay behavior must be confirmed in Bedrock 1.26.51.",
            "Full 257.94-second cumulative timing drift must be measured.",
            "The coordinate plan has not been merged into LevelDB or packaged as MCWORLD.",
        ],
    }
    checks = layout["integrity"]
    if not all(checks.values()):
        raise SystemExit("Layout validation failed: " + json.dumps(checks, ensure_ascii=False))
    output = schedule_path.parent / "song_layout_candidate.json"
    if output.exists():
        raise SystemExit(f"Refusing to overwrite existing file: {output}")
    output.write_text(json.dumps(layout, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SONG LAYOUT CANDIDATE PASS (coordinate-only; no world changes)")
    print("Events:", counts["note_block"], "| support blocks:", counts["support_block"])
    print("Inter-event repeaters/relays:", actual_inter_repeaters, "/", actual_inter_relays)
    print("Startup repeaters/relays:", startup_repeaters, "/", startup_relays)
    print("Total planned block positions:", len(blocks), "| unique:", len(occupied))
    print("Bounds:", layout["bounds_including_support_blocks"])
    print("Lane startup:", {str(x["lane"]): x["startup_repeater_delays_redstone_ticks"] for x in lane_reports})
    print("Checks:", checks)
    print("Output:", output)
    print("No LevelDB, world, or MCWORLD files modified.")


if __name__ == "__main__":
    main()
