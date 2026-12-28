# DeltaMusic TODO

- [x] Parse Bedrock sample world by merging SSTable and active WAL; extract note-block pitches and instrument support blocks.
- [x] Establish note-block pitch table 0–24.
- [x] Parse MIDI Program Change and inspect track ranges.
- [x] Map all 328 MIDI events without transposition: track 0 Harp/dirt, track 1 Guitar/light_blue_wool.
- [x] Generate instrument-aware trigger schedule: 328 triggers, 248 steps, max concurrency 4; Harp 262, Guitar 66.
- [ ] Verify Harp/Guitar timbres in Bedrock 26.51.
- [ ] Inspect existing writer and prototype scripts before implementing the new corridor builder.
- [ ] Implement four parallel lanes with dynamic per-step assignment (not fixed instrument per lane).
- [ ] Place note blocks and their correct instrument support blocks for active slots.
- [ ] Use `minecraft:quartz_block` placeholders for empty slots.
- [ ] Add one continuous quartz-block foundation beneath the entire structure.
- [ ] Add three-block-high quartz side walls along both sides.
- [ ] Generate a separate prototype world; do not overwrite the verified repeater test world.
- [ ] Implement and test short-pulse generation and pulse reset/retrigger behavior.
- [ ] Test simultaneous four-note triggering and independent lane isolation.
- [ ] Verify foundation, placeholders, and walls do not interfere with note-block timbres.
- [ ] Build the full pure-redstone MIDI map while preserving 56.8879 seconds, then verify complete playback in Bedrock 26.51.
