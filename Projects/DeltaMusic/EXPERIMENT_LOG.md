# DeltaMusic Experiment Log

## 2026-12-28 — Instrument-aware trigger schedule generated successfully
- **VERIFIED BY USER** — Ran `build_trigger_schedule_instruments.py` and generated `output/redstone_trigger_schedule_instruments.json`.
- 328 source MIDI events → 328 triggers; 0 duplicates merged.
- 248 distinct time steps; maximum simultaneous triggers = 4.
- Distribution: 192 steps with 1 trigger, 40 with 2, 8 with 3, 8 with 4.
- Instrument totals: Harp 262; Guitar 66.
- **SCOPE LIMIT** — Schedule generation and concurrency statistics only; pulse circuitry and in-game playback are not verified.

## 2026-12-28 — Four-lane quartz music corridor design selected
- **USER DECISION** — Four parallel trigger lanes; dynamically allocate simultaneous events to lanes at each time step. Lanes are not permanently assigned to instruments.
- **USER DECISION** — Active slot: note block with its correct instrument support block directly below. Empty slot: `minecraft:quartz_block` placeholder.
- **USER DECISION** — Add one continuous quartz-block foundation layer under the complete structure for a uniform underside.
- **USER DECISION** — Add three-block-high quartz walls along both sides of the full corridor.
- **CONSTRAINT** — Quartz placeholders/foundation/walls must not replace the instrument support block directly beneath active note blocks.
- **PRESERVATION** — Keep the verified repeater test world unchanged; create a separate prototype output.
- **NEXT** — Inspect existing world-writer interfaces and prototype scripts, then implement a separate four-lane corridor/pulse prototype.
- **NOT YET BUILT OR VERIFIED** — No corridor prototype or pulse circuit has been generated or tested yet.
