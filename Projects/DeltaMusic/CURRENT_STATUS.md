# DeltaMusic Current Status

## Goal
Generate a Minecraft Bedrock 26.51 world/map that plays MIDI music through a pure-redstone construction workflow.

## Environment
- **VERIFIED** — Target game version: Minecraft Bedrock 26.51.
- **VERIFIED** — Development/testing is performed on Android using Termux.

## Confirmed redstone baseline
- **VERIFIED IN GAME BY USER** — `output/DeltaMusic_Redstone_Repeater_Test.mcworld` imports and works.
- Lever (13,0,10) → redstone wire (12,0,10)/(12,0,11) → repeaters (11,0,10)/(11,0,11) → note blocks (10,0,10)/(10,0,11).
- Repeater state `minecraft:cardinal_direction=east` outputs west in the user's Bedrock 26.51 test.
- Two note blocks at note values 4 and 16 both sound correctly when powered.
- **LIMITATION** — Sustained-power triggering only; short pulses and complete MIDI playback remain unverified.

## MIDI and schedule
- **VERIFIED** — Original MIDI: 328 events, 248 onset time steps, duration 56.8879 seconds.
- **VERIFIED** — Timing grid: 0.1 seconds / 2 game ticks per step; max simultaneous triggers: 4.
- **VERIFIED** — Track 0: 262 notes, MIDI 58–78, assigned fixed Harp mapping, base 54, support `minecraft:dirt`, note values 4–24.
- **VERIFIED** — Track 1: 66 notes, MIDI 46–66, assigned fixed Guitar mapping, base 42, support `minecraft:light_blue_wool`, note values 4–24.
- **VERIFIED** — No transposition; original pitches preserved.
- **VERIFIED BY USER** — `build_trigger_schedule_instruments.py` generated `output/redstone_trigger_schedule_instruments.json`: 328 events → 328 triggers, 0 merged duplicates, 248 time steps, max concurrency 4. Distribution: 192 steps with 1 trigger, 40 with 2, 8 with 3, 8 with 4. Instrument totals: Harp 262, Guitar 66.
- **LIMITATION** — Mapping and schedule generation are validated; actual Harp/Guitar timbres, pulse circuitry, and full playback remain unverified in game.

## Four-lane quartz music corridor design (selected; implementation pending)
- Four parallel trigger lanes; dynamically assign each time-step's events to available lanes. Do not permanently bind lanes to instruments.
- At a slot with a note, place its note block and corresponding instrument support block directly underneath.
- Empty slots use `minecraft:quartz_block` placeholders.
- Add one continuous quartz-block foundation layer below the complete structure for a uniform underside.
- Add a three-block-high quartz side wall along both sides of the full corridor.
- Quartz blocks are placeholders/foundation/walls only; never replace the correct instrument support block directly under an active note block.
- Build the new prototype as a separate output; never overwrite the verified repeater test world.
- **NOT YET BUILT OR VERIFIED** — No corridor or pulse test world has been generated yet.

## Working rules
- Final music map must use pure redstone only; no command-block/script playback.
- Redstone dust must not directly connect to note blocks; use a repeater facing the note block.
- In the tested Bedrock 26.51 palette, repeater state east physically outputs west.
- Preserve the original 56.8879-second duration.
- Do not claim full playback success until tested in Bedrock 26.51.
