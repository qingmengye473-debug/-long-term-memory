#!/usr/bin/env python3
"""Build a song-specific, provenance-preserving DeltaMusic schedule.

This is not a generic adaptive engine and does not edit the source MIDI or world.
"""
import argparse
import collections
import hashlib
import json
import math
from pathlib import Path

GRID = 0.1
GAME_TICKS_PER_STEP = 2
EXPECTED_SHA = "4a4b0e4aa71a69450f55299e1aedb21bccd2242d6d4a9630d0deb3d5d812abea"

# Contiguous pitch bands keep the chosen timbre deterministic while covering
# the adjusted range. The MIDI has no Program Change, so this is a project
# mapping policy, not recovered source instrumentation.
BANDS = [
    (30, 41, "bass", "minecraft:cherry_planks", 30),
    (42, 53, "guitar", "minecraft:light_blue_wool", 42),
    (54, 77, "harp", "minecraft:dirt", 54),
    (78, 89, "flute", "minecraft:clay", 66),
    (90, 102, "bell", "minecraft:gold_block", 78),
]
OCTAVE_FIX = {25: 37, 27: 39, 29: 41}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path):
    rows = []
    with path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except Exception as exc:
                    raise ValueError(f"Invalid JSONL {path}:{line_no}: {exc}")
    return rows


def encode_delays(delta):
    """Minimum repeater count; each repeater encodes 1..4 redstone ticks."""
    if delta < 1:
        raise ValueError(f"Non-positive lane gap: {delta}")
    result = []
    remaining = int(delta)
    while remaining:
        value = min(4, remaining)
        result.append(value)
        remaining -= value
    if sum(result) != delta or any(not 1 <= x <= 4 for x in result):
        raise AssertionError("Repeater delay encoding failed")
    return result


def map_pitch(original):
    mapped = OCTAVE_FIX.get(original, original)
    for low, high, instrument, support, base in BANDS:
        if low <= mapped <= high:
            return {
                "original_pitch": original,
                "mapped_pitch": mapped,
                "transposition_semitones": mapped - original,
                "instrument": instrument,
                "support_block": support,
                "note_block_value": mapped - base,
                "instrument_midi_range": [low, high],
            }
    raise ValueError(f"No instrument mapping for source pitch {original}, mapped {mapped}")


def main():
    ap = argparse.ArgumentParser(description="Build the dedicated schedule for the current song.")
    ap.add_argument("analysis_dir", type=Path)
    args = ap.parse_args()
    root = args.analysis_dir.expanduser().resolve()
    analysis = read_json(root / "analysis_report.json")
    capability = read_json(root / "capability_report.json")
    lane_report = read_json(root / "lane_feasibility_0p1s.json")
    notes = read_jsonl(root / "notes.jsonl")

    sha = analysis["source"]["sha256"]
    if sha != EXPECTED_SHA or capability["source"]["sha256"] != sha or lane_report["source"]["sha256"] != sha:
        raise SystemExit("Source SHA mismatch across analysis/capability/lane reports.")
    if len(notes) != 2589 or int(analysis["notes"]["paired_count"]) != len(notes):
        raise SystemExit(f"Unexpected note count: {len(notes)}")
    if len({n["note_id"] for n in notes}) != len(notes):
        raise SystemExit("Duplicate source note_id; refusing to schedule.")
    if lane_report["grid_seconds"] != GRID or not lane_report["allocation_valid"]:
        raise SystemExit("Expected a valid 0.1-second lane allocation.")
    if lane_report["lane_count"] != 6:
        raise SystemExit(f"Expected six lanes, got {lane_report['lane_count']}")

    lane_by_id = {x["note_id"]: int(x["lane"]) for x in lane_report["event_assignments"]}
    if len(lane_by_id) != len(notes) or set(lane_by_id) != {n["note_id"] for n in notes}:
        raise SystemExit("Lane assignments do not exactly cover the source note ledger.")

    events = []
    transposed = collections.Counter()
    instrument_counts = collections.Counter()
    for n in notes:
        original = int(n["pitch"])
        mapped = map_pitch(original)
        if mapped["transposition_semitones"]:
            transposed[original] += 1
        instrument_counts[mapped["instrument"]] += 1
        step = math.floor(float(n["start_seconds"]) / GRID + 0.5)
        lane = lane_by_id[n["note_id"]]
        events.append({
            "trigger_id": f"trigger:{n['note_id']}",
            "note_id": n["note_id"],
            "source_start_event_id": n["start_event_id"],
            "source_end_event_id": n["end_event_id"],
            "source_track": int(n["track"]),
            "source_channel": int(n["channel"]),
            "source_event_index": int(n["event_index"]),
            "source_start_seconds": float(n["start_seconds"]),
            "source_end_seconds": float(n["end_seconds"]),
            "source_duration_seconds": float(n["duration_seconds"]),
            "velocity": int(n["velocity"]),
            **mapped,
            "schedule_step": step,
            "game_tick_assumption": step * GAME_TICKS_PER_STEP,
            "scheduled_seconds": round(step * GRID, 9),
            "signed_timing_error_seconds": round(step * GRID - float(n["start_seconds"]), 9),
            "lane": lane,
        })

    events.sort(key=lambda e: (e["schedule_step"], e["lane"], e["source_start_seconds"], e["note_id"]))
    lanes = []
    for lane_no in range(1, 7):
        lane_events = [e for e in events if e["lane"] == lane_no]
        steps = [e["schedule_step"] for e in lane_events]
        if any(b <= a for a, b in zip(steps, steps[1:])):
            raise SystemExit(f"Lane {lane_no} has same-step or reversed events.")
        segments = []
        for left, right in zip(lane_events, lane_events[1:]):
            delta = right["schedule_step"] - left["schedule_step"]
            delays = encode_delays(delta)
            segments.append({
                "from_trigger_id": left["trigger_id"],
                "to_trigger_id": right["trigger_id"],
                "delta_steps": delta,
                "repeater_delays_redstone_ticks": delays,
                "repeater_count": len(delays),
                "relay_count": max(0, len(delays) - 1),
            })
        lanes.append({
            "lane": lane_no,
            "event_count": len(lane_events),
            "first_step": steps[0] if steps else None,
            "last_step": steps[-1] if steps else None,
            "startup_delay_steps": steps[0] if steps else None,
            "minimum_step_gap": min((b-a for a,b in zip(steps,steps[1:])), default=None),
            "events": [e["trigger_id"] for e in lane_events],
            "segments": segments,
            "inter_event_repeater_count": sum(s["repeater_count"] for s in segments),
            "inter_event_relay_count": sum(s["relay_count"] for s in segments),
        })

    all_steps = [e["schedule_step"] for e in events]
    timing_errors = [abs(e["signed_timing_error_seconds"]) for e in events]
    schedule = {
        "schema": "deltamusic_song_specific_schedule_v1",
        "status": "SONG_SCHEDULE_GENERATED_REQUIRES_LAYOUT_AND_PHYSICAL_VALIDATION",
        "song": analysis["source"],
        "grid_seconds": GRID,
        "game_ticks_per_step_assumption": GAME_TICKS_PER_STEP,
        "rounding_rule": "floor(start_seconds / 0.1 + 0.5)",
        "note_count": len(events),
        "lane_count": len(lanes),
        "transposition_policy": {
            "allowed_by_user": True,
            "scope": "Only source pitches below MIDI 30 are raised by exactly one octave.",
            "counts_by_original_pitch": {str(k): transposed[k] for k in sorted(transposed)},
            "all_other_notes_unchanged": True,
        },
        "timbre_policy": {
            "basis": "Fixed contiguous pitch bands; source MIDI has no Program Change events.",
            "bands": [{"range":[a,b],"instrument":name,"support_block":block,"note_value_base":base}
                      for a,b,name,block,base in BANDS],
            "warning": "Timbre is a deterministic project choice, not an instrument recovered from the MIDI."
        },
        "events": events,
        "lanes": lanes,
        "limitations": [
            "0.1-second onset quantization changes event timing; per-event signed errors are retained.",
            "MIDI velocity is retained as metadata but is not reproduced as note-block loudness.",
            "CC64 sustain pedal is not reproduced as MIDI sustain behavior.",
            "MIDI note duration is retained as metadata but note blocks do not provide controllable held notes.",
            "The six-lane allocation is mathematical; six-way physical fanout and long-chain timing still require in-game verification.",
            "Each lane's startup_delay_steps is explicit; startup injection must be designed and tested for these offsets."
        ],
        "integrity": {
            "source_note_count": len(notes),
            "scheduled_note_count": len(events),
            "unique_source_note_ids": len({e["note_id"] for e in events}),
            "notes_dropped": False,
            "same_step_events_merged": False,
            "source_midi_modified": False,
        }
    }
    planning = {
        "schema": "deltamusic_song_specific_planning_report_v1",
        "status": "PASS_SCHEDULE_ONLY_LAYOUT_NOT_GENERATED",
        "source_sha256": sha,
        "duration_seconds": analysis["midi"]["full_duration_seconds"],
        "source_notes": len(notes),
        "scheduled_events": len(events),
        "grid_seconds": GRID,
        "distinct_steps": len(set(all_steps)),
        "max_events_in_one_step": max(collections.Counter(all_steps).values()),
        "lane_count": len(lanes),
        "lane_event_counts": {str(x["lane"]): x["event_count"] for x in lanes},
        "instrument_event_counts": dict(sorted(instrument_counts.items())),
        "transposed_event_counts": {str(k): transposed[k] for k in sorted(transposed)},
        "max_abs_timing_error_seconds": max(timing_errors, default=0.0),
        "mean_abs_timing_error_seconds": sum(timing_errors)/len(timing_errors) if timing_errors else 0.0,
        "total_inter_event_repeaters": sum(x["inter_event_repeater_count"] for x in lanes),
        "total_inter_event_relays": sum(x["inter_event_relay_count"] for x in lanes),
        "startup_offsets_by_lane": {str(x["lane"]): x["startup_delay_steps"] for x in lanes},
        "checks": {
            "all_source_notes_scheduled_once": len(events) == len(notes) == len({e["note_id"] for e in events}),
            "all_pitches_mapped": all(0 <= e["note_block_value"] <= 24 for e in events),
            "all_lane_gaps_positive": all(x["minimum_step_gap"] is None or x["minimum_step_gap"] >= 1 for x in lanes),
            "no_same_step_lane_collisions": all(len(x["events"]) == len(set(x["events"])) for x in lanes),
            "all_repeater_segments_sum_to_delta": all(sum(s["repeater_delays_redstone_ticks"]) == s["delta_steps"] for x in lanes for s in x["segments"]),
            "source_sha_matches": sha == EXPECTED_SHA,
        },
        "not_yet_verified": [
            "Physical six-way start fanout and per-lane startup offsets.",
            "Cumulative timing drift over the full 257.94-second song.",
            "Actual Bedrock placement, note-block entity data, and full-song in-game playback."
        ]
    }
    if not all(planning["checks"].values()):
        raise SystemExit("Schedule validation failed: " + json.dumps(planning["checks"], ensure_ascii=False))
    schedule_path = root / "song_schedule.json"
    report_path = root / "song_planning_report.json"
    if schedule_path.exists() or report_path.exists():
        raise SystemExit("Refusing to overwrite existing song schedule/report.")
    schedule_path.write_text(json.dumps(schedule, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report_path.write_text(json.dumps(planning, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SONG-SPECIFIC SCHEDULE PASS")
    print("Source SHA-256:", sha)
    print("Events:", len(events), "| lanes:", len(lanes), "| grid:", GRID, "s")
    print("Transposed:", dict(transposed), "| instruments:", dict(instrument_counts))
    print("Timing error max/mean:", f"{planning['max_abs_timing_error_seconds']:.6f}s",
          f"/ {planning['mean_abs_timing_error_seconds']:.6f}s")
    print("Repeaters:", planning["total_inter_event_repeaters"],
          "| relay nodes:", planning["total_inter_event_relays"])
    print("Startup offsets:", planning["startup_offsets_by_lane"])
    print("Checks:", planning["checks"])
    print("Outputs:", schedule_path.name, ",", report_path.name)
    print("No MIDI/world files modified; no map generated.")


if __name__ == "__main__":
    main()
