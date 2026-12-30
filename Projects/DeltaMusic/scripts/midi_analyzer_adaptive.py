#!/usr/bin/env python3
"""Read-only full-fidelity MIDI analyzer for DeltaMusic (no mapping/scheduling)."""
import argparse, collections, hashlib, json, math, statistics, sys
from bisect import bisect_right
from pathlib import Path
import mido


def make_clock(events, tpb):
    # events: (absolute_tick, track, index, tempo); last tempo at same tick wins
    by_tick = {}
    for tick, track, index, tempo in sorted(events):
        by_tick[tick] = tempo
    if 0 not in by_tick:
        by_tick = {0: 500000, **by_tick}
    segments, sec, prev, tempo = [], 0.0, 0, 500000
    for tick, new_tempo in sorted(by_tick.items()):
        sec += (tick - prev) * tempo / (tpb * 1_000_000)
        tempo, prev = new_tempo, tick
        segments.append((tick, sec, tempo))
    ticks = [x[0] for x in segments]
    def seconds(tick):
        i = bisect_right(ticks, tick) - 1
        base_tick, base_sec, bpm = segments[max(i, 0)]
        return base_sec + (tick - base_tick) * bpm / (tpb * 1_000_000)
    return seconds, [{"tick":t,"seconds_at_tick":s,"tempo_us_per_beat":v} for t,s,v in segments]


def pct(values, p):
    if not values: return None
    a=sorted(values); x=(len(a)-1)*p; lo=int(x); hi=math.ceil(x)
    return a[lo] if lo==hi else a[lo]*(hi-x)+a[hi]*(x-lo)


def grid_report(notes, resolution):
    groups=collections.defaultdict(list); errors=[]
    for n in notes:
        step=math.floor(n["start_seconds"]/resolution+0.5)
        groups[step].append(n); errors.append(abs(step*resolution-n["start_seconds"]))
    sizes=[len(v) for v in groups.values()]
    same_pitch=sum(max(0,c-1) for g in groups.values() for c in collections.Counter(n["pitch"] for n in g).values())
    return {"resolution_seconds":resolution,"rounding_rule":"floor(start_seconds / resolution_seconds + 0.5)",
            "distinct_onset_steps":len(groups),"max_onsets_per_step":max(sizes,default=0),
            "steps_with_collisions":sum(x>1 for x in sizes),"onsets_in_collision_steps":sum(x for x in sizes if x>1),
            "single_onset_steps":sum(x==1 for x in sizes),
            "bucket_size_histogram":{str(k):v for k,v in sorted(collections.Counter(sizes).items())},
            "same_pitch_excess_within_step":same_pitch,"max_absolute_quantization_error_seconds":max(errors,default=0),
            "mean_absolute_quantization_error_seconds":statistics.mean(errors) if errors else 0,
            "p95_absolute_quantization_error_seconds":pct(errors,.95)}


def main():
    ap=argparse.ArgumentParser(description="Read-only MIDI analysis; does not transform the source")
    ap.add_argument("midi",type=Path); ap.add_argument("--out-dir",type=Path,default=None)
    a=ap.parse_args(); src=a.midi.expanduser().resolve()
    if not src.is_file(): raise SystemExit(f"MIDI not found: {src}")
    data=src.read_bytes(); sha=hashlib.sha256(data).hexdigest(); mid=mido.MidiFile(src)
    raw=[]; track_info=[]; tempos=collections.defaultdict(list); end_ticks=[]
    for ti,tr in enumerate(mid.tracks):
        tick=0; counts=collections.Counter()
        for ix,msg in enumerate(tr):
            dt=int(msg.time); tick+=dt; counts[msg.type]+=1
            row={"event_id":f"t{ti:02d}:e{ix:06d}","track":ti,"event_index":ix,
                 "delta_ticks":dt,"absolute_tick":tick,"is_meta":bool(msg.is_meta),"message":msg.dict()}
            raw.append(row)
            if msg.is_meta and msg.type=="set_tempo": tempos[ti].append((tick,ti,ix,int(msg.tempo)))
        end_ticks.append(tick); track_info.append({"track":ti,"event_count":len(tr),"end_tick":tick,"message_counts":dict(counts)})
    if mid.type==2:
        clocks={ti:make_clock(tempos[ti],mid.ticks_per_beat) for ti in range(len(mid.tracks))}
        for e in raw: e["time_seconds"]=clocks[e["track"]][0](e["absolute_tick"])
        duration=max((clocks[ti][0](end_ticks[ti]) for ti in clocks),default=0)
        tempo_report={"mode":"independent_per_track_type_2","tracks":{str(t):c[1] for t,c in clocks.items()}}
    else:
        clock,segments=make_clock([x for v in tempos.values() for x in v],mid.ticks_per_beat)
        for e in raw: e["time_seconds"]=clock(e["absolute_tick"])
        duration=max((clock(t) for t in end_ticks),default=0)
        tempo_report={"mode":"shared_type_0_or_1_timeline","segments":segments}
    timeline=sorted(raw,key=lambda e:(e["absolute_tick"],e["track"],e["event_index"]))
    active=collections.defaultdict(collections.deque); notes=[]; unmatched_on=[]; unmatched_off=[]
    programs=[]; controls=[]; pos_on=off_msgs=0
    for e in timeline:
        m=e["message"]; typ=m["type"]; ti=e["track"]; tick=e["absolute_tick"]; sec=e["time_seconds"]
        if typ=="program_change": programs.append({"event_id":e["event_id"],"track":ti,"time_seconds":sec,"channel":m["channel"],"program":m["program"]})
        if typ=="control_change": controls.append({"event_id":e["event_id"],"track":ti,"time_seconds":sec,"channel":m["channel"],"control":m["control"],"value":m["value"]})
        key=(ti if mid.type==2 else None,m.get("channel",0),m.get("note",-1))
        if typ=="note_on" and m["velocity"]>0:
            pos_on+=1; active[key].append({"start_event_id":e["event_id"],"track":ti,"event_index":e["event_index"],
                "channel":m["channel"],"pitch":m["note"],"velocity":m["velocity"],"start_tick":tick,"start_seconds":sec})
        elif typ=="note_off" or (typ=="note_on" and m.get("velocity",0)==0):
            off_msgs+=1
            if active[key]:
                s=active[key].popleft(); notes.append({"note_id":s["start_event_id"],**s,"end_event_id":e["event_id"],
                    "end_track":ti,"end_tick":tick,"end_seconds":sec,"duration_seconds":sec-s["start_seconds"]})
            else: unmatched_off.append(e["event_id"])
    for q in active.values():
        while q:
            s=q.popleft(); unmatched_on.append(s["start_event_id"])
    notes.sort(key=lambda n:(n["start_tick"],n["track"],n["event_index"]))
    pitches=[n["pitch"] for n in notes]; velocities=[n["velocity"] for n in notes]; durations=[n["duration_seconds"] for n in notes]
    starts=sorted(n["start_seconds"] for n in notes); intervals=[b-x for x,b in zip(starts,starts[1:])]
    exact=collections.Counter(n["start_tick"] for n in notes)
    spans=sorted([(n["start_seconds"],1) for n in notes]+[(n["end_seconds"],-1) for n in notes],key=lambda x:(x[0],x[1]))
    cur=max_overlap=0
    for _,v in spans: cur+=v; max_overlap=max(max_overlap,cur)
    cc_count=collections.Counter(str(c["control"]) for c in controls); cc_vals=collections.defaultdict(collections.Counter)
    for c in controls: cc_vals[str(c["control"])][str(c["value"])]+=1
    grids=[grid_report(notes,r) for r in (.1,.05,.025,.02)]
    report={"schema":"deltamusic_adaptive_midi_analysis_v1","status":"READ_ONLY_ANALYSIS_NO_MAPPING_OR_SCHEDULE_GENERATED",
      "source":{"path":str(src),"file_name":src.name,"size_bytes":len(data),"sha256":sha},
      "midi":{"type":mid.type,"ticks_per_beat":mid.ticks_per_beat,"track_count":len(mid.tracks),"full_duration_seconds":duration,"tempo_map":tempo_report},
      "tracks":track_info,"raw_events":{"total":len(raw),"non_meta":sum(not e["is_meta"] for e in raw),
        "message_type_counts":dict(collections.Counter(e["message"]["type"] for e in raw))},
      "notes":{"paired_count":len(notes),"positive_note_on_messages":pos_on,"note_off_messages_including_velocity_zero_note_on":off_msgs,
        "unmatched_note_ons":len(unmatched_on),"unmatched_note_offs":len(unmatched_off),
        "pitch_range":[min(pitches),max(pitches)] if pitches else None,"unique_pitch_count":len(set(pitches)),
        "velocity_range":[min(velocities),max(velocities)] if velocities else None,
        "duration_min_seconds":min(durations) if durations else None,"duration_median_seconds":statistics.median(durations) if durations else None,
        "duration_max_seconds":max(durations) if durations else None,"last_note_off_seconds":max((n["end_seconds"] for n in notes),default=None),
        "max_onsets_at_same_exact_tick":max(exact.values(),default=0),"max_overlapping_note_intervals":max_overlap,
        "onset_interval_min_seconds":min(intervals) if intervals else None,"onset_interval_median_seconds":statistics.median(intervals) if intervals else None,
        "onset_interval_p95_seconds":pct(intervals,.95)},
      "program_changes":{"count":len(programs),"events":programs},
      "control_changes":{"count":len(controls),"by_controller":dict(cc_count),"values_by_controller":{k:dict(v) for k,v in cc_vals.items()},"cc64_sustain_pedal_count":cc_count.get("64",0)},
      "quantization_candidates":grids,
      "legacy_mapping_54_to_78":{"pitch_range":[54,78],"notes_in_range":sum(54<=p<=78 for p in pitches),
        "notes_out_of_range":sum(p<54 or p>78 for p in pitches),"warning":"Diagnostic only; no mapping applied."},
      "integrity":{"all_note_ons_paired":not unmatched_on and not unmatched_off,"source_midi_modified":False}}
    out=a.out_dir.expanduser().resolve() if a.out_dir else src.parent.parent/"output"/"adaptive"/f"{src.stem}_{sha[:8]}"
    if out.exists(): raise SystemExit(f"Refusing to overwrite existing output directory: {out}")
    out.parent.mkdir(parents=True,exist_ok=True); out.mkdir()
    with (out/"source_events.jsonl").open("w",encoding="utf-8") as f:
        for e in raw: f.write(json.dumps(e,ensure_ascii=False,separators=(",",":"))+"\n")
    with (out/"notes.jsonl").open("w",encoding="utf-8") as f:
        for n in notes: f.write(json.dumps(n,ensure_ascii=False,separators=(",",":"))+"\n")
    (out/"analysis_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("ADAPTIVE MIDI ANALYSIS PASS (read-only)")
    print("SHA-256:",sha,"| MIDI:",mid.type,"| tracks:",len(mid.tracks),"| duration:",f"{duration:.6f}s")
    print("Raw events:",len(raw),"| paired notes:",len(notes),"| unmatched on/off:",len(unmatched_on),len(unmatched_off))
    print("Pitch:",report["notes"]["pitch_range"],"| unique:",report["notes"]["unique_pitch_count"],"| CC64:",cc_count.get("64",0),"| Program Changes:",len(programs))
    for g in grids: print(f"Grid {g['resolution_seconds']:.3f}s: max={g['max_onsets_per_step']}, collision steps={g['steps_with_collisions']}, mean abs error={g['mean_absolute_quantization_error_seconds']:.6f}s")
    print("Output:",out,"| no mapping/schedule applied")

if __name__=="__main__": main()
