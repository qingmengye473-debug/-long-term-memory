#!/usr/bin/env python3
"""Read-only capability and lane-feasibility planner for DeltaMusic."""
import argparse
import collections
import hashlib
import json
import math
from pathlib import Path

# Ranges are MIDI note numbers, cross-checked against the project's extracted
# Bedrock 1.26.51 note-block reference catalog. No block/world data is modified.
INSTRUMENTS = [
    {"name":"bass","support_block":"minecraft:cherry_planks","midi_range":[30,54],"note_value_base":30},
    {"name":"didgeridoo","support_block":"minecraft:pumpkin","midi_range":[30,54],"note_value_base":30},
    {"name":"guitar","support_block":"minecraft:light_blue_wool","midi_range":[42,66],"note_value_base":42},
    {"name":"harp","support_block":"minecraft:dirt","midi_range":[54,78],"note_value_base":54},
    {"name":"bit","support_block":"minecraft:emerald_block","midi_range":[54,78],"note_value_base":54},
    {"name":"iron_xylophone","support_block":"minecraft:iron_block","midi_range":[54,78],"note_value_base":54},
    {"name":"banjo","support_block":"minecraft:hay_block","midi_range":[54,78],"note_value_base":54},
    {"name":"pling","support_block":"minecraft:glowstone","midi_range":[54,78],"note_value_base":54},
    {"name":"trumpet_sample","support_block":"minecraft:waxed_copper","midi_range":[54,78],"note_value_base":54,
     "caveat":"Copper-family exact behavior should be rechecked on the target 1.26.51 build."},
    {"name":"flute","support_block":"minecraft:clay","midi_range":[66,90],"note_value_base":66},
    {"name":"cow_bell","support_block":"minecraft:soul_sand","midi_range":[66,90],"note_value_base":66},
    {"name":"bell","support_block":"minecraft:gold_block","midi_range":[78,102],"note_value_base":78},
    {"name":"chime","support_block":"minecraft:packed_ice","midi_range":[78,102],"note_value_base":78},
    {"name":"xylophone","support_block":"minecraft:bone_block","midi_range":[78,102],"note_value_base":78},
]
UNTUNED = [
    {"name":"bass_drum","support_block":"minecraft:stone_bricks"},
    {"name":"snare","support_block":"minecraft:yellow_concrete_powder"},
    {"name":"hi_hat","support_block":"minecraft:sea_lantern"},
]

def read_jsonl(path):
    rows=[]
    with path.open(encoding="utf-8") as f:
        for line_no,line in enumerate(f,1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except Exception as exc:
                raise ValueError(f"Invalid JSONL at {path}:{line_no}: {exc}")
    return rows

def grid_metrics(notes, resolution):
    buckets=collections.defaultdict(list)
    errors=[]
    for n in notes:
        step=math.floor(float(n["start_seconds"])/resolution+0.5)
        buckets[step].append(n)
        errors.append(step*resolution-float(n["start_seconds"]))
    counts=[len(v) for v in buckets.values()]
    return {
        "resolution_seconds":resolution,
        "rounding":"nearest, ties upward (floor(t/resolution + 0.5))",
        "distinct_steps":len(buckets),
        "max_events_in_one_step":max(counts,default=0),
        "collision_steps":sum(c>1 for c in counts),
        "events_in_collision_steps":sum(c for c in counts if c>1),
        "max_abs_error_seconds":max((abs(x) for x in errors),default=0.0),
        "mean_abs_error_seconds":sum(abs(x) for x in errors)/len(errors) if errors else 0.0,
    }

def assign_lanes(notes, resolution, game_ticks_per_step):
    # Minimum lane count is the maximum number of events in any quantized
    # step. Balance counts while ensuring each lane has >=1 step between hits.
    ordered=sorted(notes,key=lambda n:(math.floor(float(n["start_seconds"])/resolution+0.5),
                                       float(n["start_seconds"]),int(n["track"]),int(n["event_index"])))
    bucket_counts=collections.Counter(
        math.floor(float(n["start_seconds"])/resolution+0.5) for n in ordered)
    lane_count=max(bucket_counts.values(),default=0)
    lane_rows=[[] for _ in range(lane_count)]
    last_step=[-1]*lane_count
    assignments=[]
    for n in ordered:
        step=math.floor(float(n["start_seconds"])/resolution+0.5)
        eligible=[i for i,last in enumerate(last_step) if last < step]
        if not eligible:
            raise ValueError(f"Lane allocation conflict at schedule step {step}")
        lane=min(eligible,key=lambda i:(len(lane_rows[i]),i))
        row={
            "note_id":n["note_id"],
            "start_event_id":n["start_event_id"],
            "end_event_id":n["end_event_id"],
            "track":n["track"],
            "channel":n["channel"],
            "pitch":n["pitch"],
            "velocity":n["velocity"],
            "source_start_seconds":n["start_seconds"],
            "schedule_step":step,
            "scheduled_seconds":round(step*resolution,9),
            "signed_timing_error_seconds":round(step*resolution-float(n["start_seconds"]),9),
            "lane":lane+1,
        }
        lane_rows[lane].append(row)
        last_step[lane]=step
        assignments.append(row)
    lane_summary=[]
    for i,events in enumerate(lane_rows,1):
        steps=[e["schedule_step"] for e in events]
        gaps=[b-a for a,b in zip(steps,steps[1:])]
        lane_summary.append({
            "lane":i,"event_count":len(events),
            "first_step":steps[0] if steps else None,
            "last_step":steps[-1] if steps else None,
            "minimum_step_gap":min(gaps) if gaps else None,
            "all_events_strictly_ordered":all(b>a for a,b in zip(steps,steps[1:])),
        })
    return assignments,lane_summary

def main():
    ap=argparse.ArgumentParser(description="Read-only MIDI capability and lane feasibility report")
    ap.add_argument("analysis_dir",type=Path)
    ap.add_argument("--grid",type=float,default=0.1)
    args=ap.parse_args()
    root=args.analysis_dir.expanduser().resolve()
    report_path=root/"analysis_report.json"
    notes_path=root/"notes.jsonl"
    if not report_path.is_file() or not notes_path.is_file():
        raise SystemExit("Required analysis_report.json and notes.jsonl are missing.")
    report=json.loads(report_path.read_text(encoding="utf-8"))
    notes=read_jsonl(notes_path)
    source=report["source"]
    if len(notes)!=int(report["notes"]["paired_count"]):
        raise SystemExit("Note ledger count does not match analysis report.")
    ids=[n["note_id"] for n in notes]
    if len(ids)!=len(set(ids)):
        raise SystemExit("Duplicate note_id found; refusing to plan.")
    if any(n.get("pitch") is None or n.get("start_seconds") is None for n in notes):
        raise SystemExit("A note ledger row is missing pitch/start time.")

    pitch_counts=collections.Counter(int(n["pitch"]) for n in notes)
    options={}
    for pitch in sorted(pitch_counts):
        options[str(pitch)]=[
            {"instrument":i["name"],"support_block":i["support_block"],
             "note_block_value":pitch-i["note_value_base"]}
            for i in INSTRUMENTS if i["midi_range"][0] <= pitch <= i["midi_range"][1]
        ]
    exact_events=sum(pitch_counts[p] for p in pitch_counts if options[str(p)])
    unsupported={str(p):c for p,c in sorted(pitch_counts.items()) if not options[str(p)]}
    harp_events=sum(c for p,c in pitch_counts.items() if 54<=p<=78)
    harp_out=sum(c for p,c in pitch_counts.items() if not 54<=p<=78)

    grid=grid_metrics(notes,args.grid)
    assignments,lanes=assign_lanes(notes,args.grid,2)
    lane_count=len(lanes)
    allocation_ok=(lane_count==grid["max_events_in_one_step"] and
                   all(x["all_events_strictly_ordered"] and
                       (x["minimum_step_gap"] is None or x["minimum_step_gap"]>=1)
                       for x in lanes))
    if args.grid < 0.1-1e-9:
        physical_status="NOT_COMPATIBLE_WITH_VERIFIED_REPEATER_MINIMUM"
        physical_reason="Candidate step is shorter than one redstone tick (0.1 s / 2 game ticks); repeater-chain playback cannot preserve this spacing."
    elif abs(args.grid-0.1)<1e-9:
        physical_status="CANDIDATE_BASELINE_REQUIRES_END_TO_END_TIMING_TEST"
        physical_reason="0.1 s aligns with the known minimum repeater delay; long-chain drift, startup injection, and six-way fanout still need timing verification."
    else:
        physical_status="UNVERIFIED_GRID"
        physical_reason="No physical calibration is recorded for this grid."
    output_cap={
      "schema":"deltamusic_capability_report_v1",
      "status":"ANALYSIS_ONLY_NO_FINAL_MAPPING_OR_WORLD_GENERATED",
      "source":source,
      "midi":{"type":report["midi"]["type"],"tracks":report["midi"]["track_count"],
              "duration_seconds":report["midi"]["full_duration_seconds"],
              "paired_notes":len(notes),"pitch_range":report["notes"]["pitch_range"],
              "unique_pitches":report["notes"]["unique_pitch_count"],
              "program_changes":report["program_changes"]["count"],
              "cc64_events":report["control_changes"]["cc64_sustain_pedal_count"]},
      "note_block_capability":{
        "canonical_note_values":[0,24],
        "semitones_per_step":1,
        "instrument_ranges":INSTRUMENTS,
        "untuned_percussion":UNTUNED,
        "union_pitched_midi_range":[30,102],
        "exact_pitch_events_with_at_least_one_catalogued_instrument":exact_events,
        "exact_pitch_events_without_catalogued_instrument":len(notes)-exact_events,
        "unsupported_pitch_event_counts":unsupported,
        "per_pitch_instrument_options":options,
        "harp_only_events_in_range":harp_events,
        "harp_only_events_out_of_range":harp_out,
        "tradeoff":"Switching support blocks per note can preserve MIDI pitch for covered notes, but changes note-block timbre. The MIDI has no Program Change events, so the file does not specify a deliberate instrument assignment.",
        "optional_octave_fold_for_unsupported":"The five notes below MIDI 30 could be shifted up one octave as a lossy fallback; this is not applied or recommended automatically."
      },
      "timing_capability":{
        "selected_candidate_grid_seconds":args.grid,
        "grid_metrics":grid,
        "minimum_repeater_delay_redstone_ticks":1,
        "assumed_seconds_per_redstone_tick":0.1,
        "assumed_game_ticks_per_schedule_step":2,
        "physical_status":physical_status,
        "physical_reason":physical_reason,
        "other_grid_candidates":[grid_metrics(notes,x) for x in (0.05,0.025,0.02)],
      },
      "not_represented_by_plain_note_blocks":[
        "MIDI velocity/dynamics (26..101 here) is not represented as per-note loudness.",
        "CC64 sustain pedal (344 controller events here) is not represented as MIDI sustain behavior.",
        "MIDI note duration is not reproduced as a controllable held note; note-block playback uses its game sound envelope.",
        "The MIDI contains no Program Change events; a desired timbre cannot be recovered from an explicit program assignment."
      ],
      "integrity":{"note_count_matches_analysis":True,"note_ids_unique":True,
                   "source_midi_modified":False,"notes_dropped":False}
    }
    output_lane={
      "schema":"deltamusic_lane_feasibility_v1",
      "status":"PRELIMINARY_LANE_ALLOCATION_NOT_A_FINAL_REDSTONE_SCHEDULE",
      "source":source,
      "grid_seconds":args.grid,
      "game_ticks_per_step_assumption":2,
      "lane_count":lane_count,
      "allocation_algorithm":"stable chronological interval partitioning; one event occupies one lane for one schedule step; lane reusable on next step",
      "allocation_valid":allocation_ok,
      "lane_summaries":lanes,
      "event_assignments":assignments,
      "physical_status":physical_status,
      "physical_reason":physical_reason,
      "note":"This proves only that the quantized event list can be partitioned into lanes under the stated 0.1-second minimum-spacing model. It does not validate circuit wiring, startup fanout, sound overlap, or cumulative timing."
    }
    out1=root/"capability_report.json"
    out2=root/f"lane_feasibility_{str(args.grid).replace('.','p')}s.json"
    if out1.exists() or out2.exists():
        raise SystemExit("Refusing to overwrite an existing capability/lane report.")
    out1.write_text(json.dumps(output_cap,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    out2.write_text(json.dumps(output_lane,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("CAPABILITY ANALYSIS PASS (no source changes)")
    print("Source SHA-256:",source["sha256"])
    print("Notes:",len(notes),"| exact-pitch coverage:",exact_events,"| unsupported:",len(notes)-exact_events,unsupported)
    print("Harp-only:",harp_events,"in range /",harp_out,"out of range")
    print("Grid:",args.grid,"s | max events/step:",grid["max_events_in_one_step"],
          "| lanes allocated:",lane_count,"| allocation valid:",allocation_ok)
    print("Physical status:",physical_status)
    print("Outputs:",out1.name,",",out2.name)

if __name__=="__main__":
    main()
