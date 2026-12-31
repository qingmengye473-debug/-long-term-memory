# DeltaMusic Chunk Boundary Trace — 2026-12-31

## Purpose
Investigate the Minecraft Bedrock 1.26.51 native crash at loading progress 5.9/23 by tracing actual redstone/mechanical structures before making any minimal diagnostic world. All inspections below were read-only.

## Center Chunk (0,-1)
- Five SubChunks exist at signed Y=-4,-3,-2,-1,0.
- Block Entity value length 4,259 bytes parses into 39 complete entities: 25 Music, 12 PistonArm, 2 Comparator.
- The 25 Music entities match 25 noteblock blocks one-to-one; no duplicates, missing blocks, or out-of-range note values.
- 23 redstone/mechanical blocks occur on the center chunk boundary.

## Six confirmed cross-boundary adjacencies at Y=3
| Center/neighbor coordinates | Blocks | Repeater state |
|---|---|---|
| (-1,3,-13) => (0,3,-13) | repeater => redstone_lamp | east, delay 1 |
| (-1,3,-9) => (0,3,-9) | repeater => noteblock | east, delay 3 |
| (-1,3,-5) => (0,3,-5) | repeater => redstone_lamp | east, delay 1 |
| (15,3,-13) => (16,3,-13) | repeater => noteblock | east, delay 1 |
| (15,3,-9) => (16,3,-9) | repeater => noteblock | east, delay 2 |
| (15,3,-5) => (16,3,-5) | repeater => redstone_lamp | east, delay 0 |

Adjacency is established; signal direction and functional dependency are not yet proven.

## Immediate neighbor chunks
Both (-1,-1) and (1,-1) contain exactly five SubChunk records and no Block Entity records.

### Chunk (-1,-1)
- 16,731 non-air blocks.
- stone 15,104; dirt 776; bedrock 256; grass_block 256; snow_layer 251.
- quartz_block 34; unpowered_repeater 24; noteblock 14; redstone_lamp 10; clay 4; cherry_planks 1; light_blue_wool 1.
- Boundary structures: (-16,2,-13) quartz; (-16,2,-9) quartz; (-16,3,-13) redstone_lamp; (-16,3,-9) redstone_lamp; (-16,3,-5) noteblock; (-1,2,-13/-9/-5) quartz; (-1,3,-13/-9/-5) repeaters.

### Chunk (1,-1)
- 16,746 non-air blocks.
- stone 15,104; dirt 800; bedrock 256; grass_block 232; snow_layer 210.
- quartz_block 36; unpowered_repeater 24; noteblock 22; redstone_lamp 10; dropper 6; dispenser 6; piston 6; piston_arm_collision 5; sticky_piston 5; light_blue_wool 4; redstone_block 4; tripwire_hook 4; sticky_piston_arm_collision 4; activator_rail 2; golden_rail 2; trip_wire 2; cherry_planks 1; clay 1.
- Boundary structures: (16,0,-13) noteblock; (16,0,-7/-5/-3/-1) dropper; (16,2,-13) light_blue_wool; (16,2,-5) quartz; (16,3,-13/-9) noteblock; (16,3,-5) redstone_lamp; (18,0,-1) and (20,0,-1) dispenser; (25,3,-1) piston_arm_collision; at X=31: quartz at Y=2,Z=-13/-9/-5; sticky_piston at (31,2,-3); repeaters at (31,3,-13/-9/-5); sticky pistons at (31,3,-4/-2); redstone_block (31,3,-3); sticky_piston_arm_collision at (31,3,-1); sticky_piston (31,4,-3); sticky_piston_arm_collision (31,5,-3).

## Conclusion
- A one-chunk crop around (0,-1) is not justified: both immediate neighbors contain substantial song/mechanical structures.
- The east neighbor (1,-1) has a dense mechanical assembly at its east boundary X=31. The west neighbor (-1,-1) also has structure at X=-16.
- The current footprint is not yet known. These structures may continue into further chunks.
- Do not delete or crop records based on this evidence alone. Do not modify production records, LevelDBs, world directories, or packages.

## Next read-only work
1. Inspect outer neighbors (-2,-1) and (2,-1), if present; check matching boundary positions and relevant block types.
2. Trace north/south neighbors around the center and the two immediate neighbors: (0,-2),(0,0),(-1,-2),(-1,0),(1,-2),(1,0).
3. Continue outward only where redstone/mechanical structures reach a chunk boundary.
4. Define the minimal diagnostic footprint only after the connected structure boundary and required world/global records are understood.

## Crash context
Bedrock 1.26.51 repeatedly crashes at loading progress 5.9/23 with native SIGSEGV (status 11). No Minecraft-specific tombstone/native stack was recovered. Do not assign 5.9/23 to a specific chunk or file without evidence.

## Termux safety
Every project command must begin with `cd ~/DeltaMusic || exit 1`. `~/DeltaAI` is a separate project. Use read-only scripts during tracing. When later testing a new LevelDB, use `scripts/world_writer_generic` only with a brand-new output path; never overwrite an existing DB or production artifact.