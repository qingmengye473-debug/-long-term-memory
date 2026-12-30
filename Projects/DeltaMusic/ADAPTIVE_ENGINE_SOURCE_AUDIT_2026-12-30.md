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
