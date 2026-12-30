# DeltaMusic — Adaptive MIDI Engine Source Audit (2026-12-30)

## Purpose
Continue the plan for a reusable, adaptive MIDI-to-Bedrock-map pipeline for Minecraft Bedrock 1.26.51. This is a source-review checkpoint only: no project scripts or map artifacts were modified in this review.

## User workflow preference
- Do not ask the user to paste source code, summaries, or data already reviewed in this or prior sessions.
- Prefer short Termux commands and compact summaries; avoid dumping entire large JSON files.
- Keep the existing verified comprehensive test map and legacy builder unchanged.
- User has explicitly said the temporary quartz side wall is not important because it will be redesigned/removed during later visual polish. Do not spend time on it unless it affects redstone function, data integrity, or construction safety.

## Existing MIDI processing scripts reviewed from the user's Termux source

### `scripts/midi_parser.py`
- Uses mido and a global tempo map to convert note events to seconds.
- Pairs note-on/note-off by (channel, pitch) using FIFO queues per track.
- Emits note events with track/channel/pitch/velocity/start/end tick/start seconds/duration.
- Does not preserve CC64 sustain pedal, Program Change, or other non-note controller events.
- FIFO pairing and cross-track/channel edge cases need explicit validation.

### `scripts/midi_parser_instruments.py`
- Builds a global timeline of non-meta events sorted by tick, track, and event index.
- Tracks Program Change by channel and assigns program to note events.
- Uses active-note queues keyed by (channel, pitch), potentially pairing same-channel/same-pitch notes across tracks.
- Does not preserve the complete controller stream (including CC64) in its output.
- Type 2 MIDI's independent track timelines are not specially handled.

### `scripts/prepare_midi_schedule.py`
- Reads `output/midi_events.json`.
- Hardcodes a +12 semitone transposition for track 1.
- Quantizes to a 0.1-second grid with `floor(start*10+0.5)`.
- Uses note value = pitch - 54 and game_tick = step * 2.
- Not a general adaptive mapping.

### `scripts/prepare_midi_schedule_instruments.py`
- Uses fixed track assignments: track 0 Harp/base MIDI 54/dirt; track 1 Guitar/base MIDI 42/light_blue_wool.
- Requires note value 0..24; out-of-range events cause errors.
- Uses fixed 0.1-second grid and game_tick = step * 2.
- Track-index-based, not automatic instrument selection.

### `scripts/build_trigger_schedule.py`
- Groups by (redstone_step, mapped_pitch); same-step/same-pitch events are merged into one trigger.

### `scripts/build_trigger_schedule_instruments.py`
- Groups by (redstone_step, instrument, support_block, note_block_value).
- Same-step/same-instrument/same-support/same-note events are merged into one trigger.
- Neither trigger builder models physical lane cooldown/conflicts or complete circuit concurrency constraints.

## Existing comprehensive builder reviewed in full
Source: `scripts/build_combined_comprehensive_test.py` (608 lines, user pasted complete source in this review).

Fixed input paths:
- `work/music_comprehensive_test_stage1_records.bin`
- `output/palette_raw_inventory.json`
- `work/combined_comprehensive_test_layout_v1.json`
- `work/redstone_trigger_schedule_instruments.json`
- `work/four_lane_timing_plan_preliminary.json`

Fixed assumptions:
- Layout schema must be `deltamusic_combined_comprehensive_test_layout_v1`.
- Requires exactly 25 pitch tests (0..24).
- Requires exactly 4 playback lanes.
- Schedule and layout event multisets must match exactly on (step, instrument, support_block, note value, pitch).
- Total schedule triggers must equal exactly 328.
- Timing plan must contain exactly 4 lanes, each with 82 events and 81 segments.
- Each segment's repeater delay list must sum exactly to its delta_steps.
- Builder consumes precomputed layout lane coordinates; it does not dynamically lay out arbitrary schedules.

Safety mechanisms that should be retained in any new builder:
- Reads records and plans edits in memory before writing.
- Rejects existing output paths.
- Checks target Subchunks exist and baseline block names match scanned terrain.
- Rejects coordinate collisions.
- Restricts changes to declared Subchunk and Block Entity keys.
- Re-decodes edited Subchunks and verifies all non-target cells and secondary layers remain unchanged.
- Preserves original Block Entity bytes as a prefix and preserves non-Music entities.
- Verifies every new Music entity's exact coordinate and note value and checks entity counts.
- Re-parses packed records and checks count, unique keys, and strict ordering.
- `--check-only` runs the full in-memory structural preflight without writing.
- Report distinguishes structural build, LevelDB round-trip, MCWORLD packaging, and in-game verification.

The user later confirmed that the comprehensive test map built from this workflow was successfully written to a fresh LevelDB, packaged, imported into Bedrock 1.26.51, and entered successfully. The pitch 0..24, pulse/retrigger, four-lane fanout, and full test-song playback were also user-confirmed. Do not repeat those tests.

## Compact JSON structure summaries supplied by the user

### `work/combined_comprehensive_test_layout_v1.json`
- schema: `deltamusic_combined_comprehensive_test_layout_v1`
- status at time of file: `LAYOUT_DERIVED_AND_COUNT_VERIFIED_NOT_BUILT_NOT_IN_GAME_VERIFIED`
- map assumption: Minecraft Bedrock 1.26.51 superflat world, user-confirmed
- references:
  - timing plan: `Projects/DeltaMusic/uploads/four_lane_timing_plan_preliminary.json`, blob SHA `9a1cd644b991b8282f22eeebc701a2fbebaf41a8`
  - schedule: `Projects/DeltaMusic/uploads/redstone_trigger_schedule_instruments.json`, blob SHA `9737d1a25abb3055417069a78137d50100d51b6b`
  - spatial candidate: `Projects/DeltaMusic/uploads/four_lane_spatial_layout_candidate.json`, blob SHA `55d37a339c3b8c7c32774d8abed0a61b4a578774`
- preserves Stage1 existing 18-instrument test area at X=132..217, Z=0 and the origin region.
- modules: `pitch_0_24`, `pulse_retrigger`, `four_lane_playback`, `four_lane_fanout`, `retained_stage1_instrument_test`.
- additional sections: constraints, validation_gaps, surface_finish, quartz_foundation, quartz_side_wall, omitted_side_wall.
- This status describes that source layout file's historical state, not the later successful build/game verification.

### `work/four_lane_timing_plan_preliminary.json`
- schema: `deltamusic_four_lane_schedule_plan_v1`
- historical status: `PRELIMINARY_TIMING_PLAN_NOT_IN_GAME_VERIFIED`
- source schedule blob SHA: `9737d1a25abb3055417069a78137d50100d51b6b`
- source_event_count=328; trigger_count=328; duration_seconds=56.8879
- timing_resolution=0.1 seconds; game_ticks_per_step=2
- allocation: 4 lanes, strategy `chronological_onset_group_round_robin_with_event_count_balance`
- simultaneous events are separated across lanes.
- construction pattern: `repeater -> note_block_or_quartz -> repeater -> note_block_or_quartz`
- event node: note_block; non-event intermediate node: quartz_block
- repeater delay unit: redstone_ticks; supported range 1..4
- gap encoding splits each delta_steps into the minimum number of 1..4 redstone-tick repeater delays whose sum equals delta_steps.
- 4 lanes; each has 82 events and 81 segments; first_step=0, last_step=560.
- Per lane: repeater_count_between_events=167; intermediate_quartz_nodes=86.
- The timing plan contains a caveat about the assumed relation between schedule steps and redstone ticks; preserve this as an explicit assumption requiring physical interpretation, not an automatically proven timing fact.

## Current target MIDI
The active source MIDI is `愿戴荣光坠入天渊.mid`, SHA-256 `4a4b0e4aa71a69450f55299e1aedb21bccd2242d6d4a9630d0deb3d5d812abea`, size 17,764 bytes. It is already present in the GitHub repository at `Projects/DeltaMusic/midi/愿戴荣光坠入天渊.mid`; do not ask the user to upload or copy it again.

## Required design direction
Create a new independent adaptive pipeline; do not overwrite or casually refactor the legacy scripts or verified builder:
1. Full-fidelity MIDI analyzer that preserves source event IDs and all event classes (notes, tempo, Program Change, CC64 and other controllers, etc.).
2. Capability report that identifies what the pure-redstone/note-block output can and cannot express.
3. Adaptive planner for note mapping, timing quantization, lane count, simultaneous events, lane conflicts, and unsupported features.
4. Schedule exporter that preserves all source-event provenance while providing compatibility fields required by the existing layout/builder model where appropriate.
5. Dynamic spatial layout planner; current builder's four-lane/328-event assumptions cannot simply be reused as-is.
6. Independent adaptive world builder that retains the existing in-memory preflight and byte-preservation validation principles.

Suggested isolated outputs:
- `output/adaptive/analysis_report.json`
- `output/adaptive/capability_report.json`
- `output/adaptive/planning_report.json`
- `output/adaptive/schedule.json`
- `output/adaptive/layout.json`
- `work/adaptive/records.bin`
- `work/adaptive/build_report.json`

## Immediate next step
Continue read-only inspection of the actual layout and timing source data, but do not ask the user to paste full JSON dumps. The layout summary identifies `four_lane_spatial_layout_candidate.json` as its source; inspect that source and the timing-plan/schedule files in compact form (or fetch the exact referenced GitHub files). Determine:
- how event positions and lane coordinates are represented,
- how repeater delays are translated into physical repeater states and blocks,
- how lane isolation and spacing are represented,
- whether any script or only a hand-authored JSON created the layout.
Then design a dynamic layout schema and a compact analyzer prototype. Preserve the old builder and all verified artifacts.

## Critical limitation
Do not claim pure vanilla Bedrock redstone note blocks can perfectly reproduce arbitrary MIDI. Explicitly report timing quantization, note-block pitch range, timbre mapping, velocity, sustain pedal, overlaps, and any unrepresentable controller data. Never silently drop, transpose, fold octaves, merge, or quantize source events without recording the transformation and its error. Preserve the original MIDI unchanged.


## Additional source-data inspection — spatial candidate and layout lineage (2026-12-30)

Fetched the exact GitHub source files referenced by the user's layout JSON:
- `uploads/four_lane_spatial_layout_candidate.json`, blob SHA `55d37a339c3b8c7c32774d8abed0a61b4a578774`
- `uploads/four_lane_timing_plan_preliminary.json`, blob SHA `9a1cd644b991b8282f22eeebc701a2fbebaf41a8`
- `uploads/redstone_trigger_schedule_instruments.json`, blob SHA `9737d1a25abb3055417069a78137d50100d51b6b`
- `uploads/combined_comprehensive_test_layout_v1.json`, blob SHA `4efdd659d081b76cc057f928a5aec1d3c62ab3f0`

### Spatial candidate facts
- schema: `deltamusic_four_lane_spatial_layout_candidate_v1`
- status: `COORDINATE_PLAN_ONLY_NOT_BUILT_NOT_IN_GAME_VERIFIED`
- inspected X region 250..703; lane Z rows -15, -11, -7, -3.
- Placement: first event X=600, progresses toward -X; note Y=0, support Y=-1.
- Repeaters face east and output toward -X; repeater state mapping is `state = redstone_ticks - 1`.
- Event node: `minecraft:noteblock`; non-event relay node: initially unlit `minecraft:redstone_lamp`; candidate explicitly says no quartz in signal path.
- Event note blocks use each event's schedule.support_block directly below.
- Candidate totals: 328 events, 673 repeaters, 349 intermediate lamps, 1,350 physical positions. Delay histogram: 1 redstone tick=4; 2=56; 3=322; 4=291.
- Four lanes each contain 82 events. Lane repeater counts: 167, 166, 170, 170. Intermediate lamp counts: 86, 85, 89, 89. Last event X: 266, 268, 260, 260 respectively.
- Each lane has one candidate start-input repeater at X=601. Its status in the candidate is `UNVERIFIED_START_INJECTION_AND_FANOUT`; lane candidate delays are 1,1,1,3, matching initial lane steps 0,0,0,2 only as a relative offset if all four receive the same source pulse. This specific timing offset should not be called verified merely because the later general four-way fanout test passed.
- Physical-count identity: 328 event nodes + 673 repeaters + 349 lamps = 1,350 positions.
- For each inter-event segment with N repeaters, the candidate inserts N-1 relay lamps. Event-to-event X distance is 2N. Total relay count is therefore sum(repeater counts) - total inter-event segments = 673 - (328 - 4) = 349. This is directly consistent with the coordinate examples.
- Lane 3/4 first event streams and end steps differ from lane 1/2; lane 3/4 last step is 564, lane 1/2 last step is 560.

### Timing-plan / spatial-plan discrepancy
- The preliminary timing plan describes `intermediate_quartz_nodes` as the non-event intermediate node.
- The spatial candidate and actual combined layout instead use `intermediate_lamps` / `lamps` with `minecraft:redstone_lamp`.
- The reviewed combined Builder places `lane["lamps"]` as redstone lamps at Y=0. Thus the spatial/combined layout is the concrete block-placement representation; the timing plan's quartz label is an earlier/abstract description and must not be blindly used by a new builder.
- The candidate's repeater delay encoding uses values 1..4 redstone ticks and state = delay - 1. The source file says one schedule step corresponds to one redstone tick based on game_ticks_per_step=2; retain this as an assumption that must be validated against the tested pulse/circuit behavior.

### Lineage
- Local source grep found only the combined Builder as a consumer of the four-lane layout/timing fields; no generator for the spatial candidate or timing-plan JSON was found among the user's `scripts/*.py` files.
- GitHub code searches for `intermediate_lamp_count`, `four_lane_spatial_layout_candidate`, and `repeater_delays_redstone_ticks` returned no matching source files. Therefore the original layout-generation implementation is not currently identified; do not assume a reusable generator exists.
- The spatial candidate and timing plan are for the previous 328-trigger / 56.8879-second song, not the current MIDI `愿戴荣光坠入天渊.mid`.

### Dynamic layout algorithm that can be derived from this candidate (design hypothesis, not yet implemented)
1. Allocate every onset group across distinct lanes so no lane receives two events at the same scheduled step; lane count must be at least the maximum number of simultaneous scheduled onsets. Add further constraints if the physical circuit requires them.
2. Sort each lane by scheduled step. For each consecutive pair, let `delta_steps` be the positive step difference.
3. Split `delta_steps` into the minimum number N of repeater delays in [1,4], distributed as evenly as possible, with exact sum = `delta_steps`.
4. Insert N repeaters and N-1 unlit redstone-lamp relay nodes between the two note blocks.
5. Map repeater delay d to palette state d-1; keep each event note block's support block directly underneath.
6. Calculate physical lane length from the actual node sequence, not from event count alone; the previous candidate uses 2N X blocks per inter-event segment.
7. Generate lane Z coordinates and inspect actual world terrain/available Subchunks before placement; the old four rows cannot be assumed to exist for a larger lane count.
8. Preserve source event IDs and report every quantization, mapping, unsupported feature, or merge; do not silently discard source MIDI data.

This algorithm is a design inference from the old JSON, not yet code-reviewed or game-verified for arbitrary MIDI.


## Active MIDI read-only analysis — `愿戴荣光坠入天渊.mid` (2026-12-30)

The original file was read directly from the uploaded source at `/mnt/data/愿戴荣光坠入天渊.mid`; SHA-256 verified as `4a4b0e4aa71a69450f55299e1aedb21bccd2242d6d4a9630d0deb3d5d812abea` (17,764 bytes). No file was modified.

### File/event structure
- MIDI Type 1; 384 ticks per beat; 2 tracks.
- Track 0 contains one tempo event (500,000 μs/beat = 120 BPM), one time signature, and end-of-track.
- Track 1 contains 5,178 `note_on` messages (2,589 positive-velocity note-ons plus 2,589 velocity-zero note-offs) and 344 control-change messages.
- All musical/controller events are on MIDI channel 0.
- 2,589 note-on events were paired with note-offs; unmatched note-ons=0; unmatched note-offs=0.
- No Program Change events exist. The MIDI file does not explicitly identify instrument/timbre.
- All 344 control changes are CC64 sustain-pedal events: 172 values=127 (pedal down), 172 values=0 (pedal up).
- Last note-off occurs at 247.5 seconds; last controller event occurs at 257.938802 seconds; full MIDI file length is 257.940104 seconds. Do not truncate the file to the last note-off; pedal/controller tail remains part of the source timeline.

### Musical data
- 2,589 paired notes.
- Pitch range 25..99; 57 unique pitches.
- Velocity range 26..101.
- Note duration range approximately 0.005208..6.005208 seconds; median duration approximately 0.545573 seconds.
- Median interval between sorted note-onsets approximately 0.052083 seconds.
- Maximum simultaneous note-ons at the same exact MIDI tick: 3.
- Maximum overlapping note intervals: 19.
- For the old fixed note-block mapping base MIDI 54 / values 0..24 (MIDI pitches 54..78), 1,485 notes are in range and 1,104 are outside (668 below, 436 above). This mapping would cover only about 57.36% of this file; it must not be used as if it preserves the full pitch range.

### Candidate 0.1-second schedule analysis
Using the legacy rounding rule `step = floor(start_seconds / 0.1 + 0.5)`:
- 1,352 distinct onset steps.
- 650 steps contain more than one onset.
- 702 steps contain exactly one onset.
- 1,887 notes fall in steps with collisions.
- Bucket-size histogram: 1 onset=702 steps; 2=300; 3=185; 4=105; 5=48; 6=12.
- Maximum scheduled onsets in one 0.1-second step: 6. This is a lower bound of 6 independent event lanes if every event at the same scheduled step must play separately and each lane carries only one event per step.
- No same-pitch duplicates occur within a single quantized 0.1-second step (zero same-pitch excess under this analysis).
- Maximum absolute rounding error approximately 0.05 seconds; mean absolute error approximately 0.024846 seconds; 95th percentile approximately 0.046875 seconds.
- 0.05-second and finer mathematical grids still show a maximum bucket concurrency of 6, but the reviewed repeater-chain design's minimum repeater delay is one redstone tick and assumes 0.1 seconds per step. Do not claim those finer grids are realizable by the current repeater-only topology without a separately tested circuit design.

### Implications for the adaptive engine
1. The old 4-lane / 328-trigger spatial candidate is not suitable for this MIDI. At a 0.1-second repeater grid, the observed maximum onset bucket is 6, so at least 6 lanes are needed to avoid merging simultaneous scheduled events under a one-event-per-lane-per-step model.
2. The old inspected terrain candidate only covers four Z rows (-15,-11,-7,-3); any 6-lane-or-more map requires a fresh terrain/Subchunk inspection before assigning additional lane rows.
3. The old fixed 54..78 note mapping cannot preserve 1,104 of the 2,589 notes. A capability report must flag the full 25..99 pitch range and 57 distinct pitches before any mapping decision.
4. Since the MIDI has no Program Change, timbre selection cannot be recovered from the file's event data. Do not invent instrument assignments.
5. CC64 sustain pedal is a material part of the MIDI: 344 pedal events, including the final controller tail. The pure note-block trigger model has no corresponding pedal/note-off semantics; preserve these events in the analysis/provenance and explicitly report them as unsupported by the current redstone note-block model.
6. Preserve the 257.940104-second full source timeline, not merely the 247.5-second last note-off time.
7. These are read-only analysis results, not a generated adaptive schedule or an in-game-verified six-lane plan.


## First adaptive analyzer implementation (2026-12-30)

Added `Projects/DeltaMusic/scripts/midi_analyzer_adaptive.py` (GitHub commit `0f562736b62a63129c282da4deb6acbe7f6eb8e5`). This is an independent, read-only analyzer; it does not edit the MIDI, map pitches, quantize events into a schedule, or generate a world.

Outputs:
- `source_events.jsonl`: every raw MIDI event, including meta events, with stable event ID `tNN:eNNNNNN`, track/index, original delta ticks, absolute tick, meta flag, original message fields, and absolute seconds.
- `notes.jsonl`: paired note events with source note-on and note-off event IDs, track/channel/pitch/velocity, start/end ticks and seconds, duration.
- `analysis_report.json`: tempo map, track/event counts, pairing integrity, pitch/velocity/duration range, Program Changes, controller counts/values, overlap/concurrency, and quantization candidate statistics.

Tested in the model's Python environment against the exact original MIDI SHA-256 `4a4b0e4aa71a69450f55299e1aedb21bccd2242d6d4a9630d0deb3d5d812abea`:
- `py_compile` passed.
- Analyzer output: 5,526 raw events (5,522 non-meta); 2,589 paired notes; unmatched note-ons=0; unmatched note-offs=0.
- Output ledgers: 5,526 raw-event JSONL lines and 2,589 note JSONL lines.
- MIDI Type 1, 2 tracks, TPB 384, full duration 257.940104 s.
- Pitch 25..99 / 57 unique; velocity 26..101.
- Program Changes=0; Control Changes=344, all CC64 (172 pedal-down=127, 172 pedal-up=0).
- Candidate grids 0.1/0.05/0.025/0.02 s all showed max onset concurrency 6; at 0.1 s, 650 collision steps and mean absolute quantization error 0.024846 s.
- The script refuses to overwrite an existing output directory and writes only new analysis files.

**Important:** this script has been tested here against the original uploaded MIDI, but has not yet been run by the user in Termux. Its output on the user's device remains pending. Do not claim Termux validation until the user runs it and returns the concise console summary.


## Adaptive capability and preliminary lane feasibility (2026-12-30)

Added `scripts/midi_capability_planner.py` (initial commit `cb752d28f5a12c402cddf8aa97803aef9416525b`, balanced allocator refinement commit `1a2cdcc5b8a9f29974819ee099c864b8a5bb1abf`; current blob `058a7006332eccef4d310284777af7519befa50d`). This is a separate read-only stage consuming the analyzer's `analysis_report.json` and `notes.jsonl`. It produces `capability_report.json` and `lane_feasibility_0p1s.json`; it does not generate a final trigger schedule, edit MIDI, or build a world.

### Source-grounded pitch capability
Using the project's extracted Bedrock note-block catalog:
- Bass / didgeridoo: MIDI 30..54.
- Guitar: 42..66.
- Harp/default, bit, iron xylophone, banjo, pling, and the sampled waxed-copper trumpet: 54..78.
- Flute / cow bell: 66..90.
- Bell / chime / xylophone: 78..102.
- Bass drum, snare, hi-hat are untuned percussion and cannot represent exact melodic pitch.
- The union of catalogued pitched instruments is MIDI 30..102.
- The active MIDI's 2,589 notes include exactly 2,584 within that union and 5 below it: pitch 25 (2 notes), 27 (1), 29 (2). No pitches exceed 102.
- The old harp-only 54..78 range covers 1,485 notes and excludes 1,104.
- Exact-pitch coverage for the 2,584 notes requires switching support-block instrument ranges across notes; this changes timbre. The source MIDI contains zero Program Change messages, so it does not specify a deliberate instrument program. The planner therefore lists options rather than silently selecting a timbre.
- Optional +12 semitone folding would bring the five low notes into range but changes octave; it must remain an explicit lossy option and is not applied.

### Timing / lanes
Independent recomputation from the original MIDI confirms at 0.1-second nearest-grid quantization:
- 1,352 distinct schedule steps.
- Maximum 6 notes in one step.
- 650 steps contain collisions; 1,887 notes fall in collision steps.
- Mean absolute quantization error 0.024846 s; maximum is approximately 0.05 s.
- A balanced interval partition using six lanes yields event counts 432, 432, 432, 431, 431, 431; every lane has minimum separation of one schedule step.
- 0.05/0.025/0.02-second grids have similar or lower mathematical quantization error but are below the known 0.1-second minimum repeater-delay assumption and are not compatible with the verified repeater-chain model.
- Six lanes are a mathematical minimum under this 0.1-second one-event-per-lane-per-step model, not yet a physically validated six-lane circuit. The user's prior four-way fanout test does not prove six-way fanout. Long-chain timing drift and start injection still require an end-to-end timing test.

### Known non-representable MIDI properties
Plain note-block playback does not reproduce per-note MIDI velocity/dynamics, CC64 sustain pedal behavior (344 CC64 events in this file), or arbitrary MIDI note durations. These must be reported, not silently discarded.

### Next action
The new planner has been committed but has not yet been run in the user's Termux. Download it and run against the existing analyzer output directory; then inspect only its compact console summary. No final schedule or map is authorized until the pitch/timbre policy, five low notes, six-lane physical design, and timing assumptions are reviewed.
