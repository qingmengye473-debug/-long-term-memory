# Bedrock 26.51 Note-Block Reference Extracted from 红石方块示范

Source archive: user-uploaded `红石样板.zip` (218,299 bytes), world folder `uyaqKonPSFc=`, world name confirmed by the user as `红石方块示范`.
Screenshot supplied by user shows the same world at player position `(5, 14, -25)` and visibly contains the note-block pitch/instrument arrays.

## Critical parser correction

The earlier inspection looked at `db/000005.ldb` but did not merge the newer active write-ahead log `db/000006.log` (1,074,920 bytes). That was why the note-blocks were missed.
- SSTable: 68,404 bytes; 3,641 internal records, sequence 1–3641.
- WAL: 130 physical log fragments combined into 98 logical WriteBatch records; 840 operations, sequence 3642–4481.
- Merging latest visible records by LevelDB sequence revealed 1,555 latest subchunk keys; successfully decoded the relevant note-block subchunks and found 6 subchunks with `minecraft:noteblock`.
- The latest visible block-entity records contain 43 `id="Music"` note-block entities.
- These 43 entities divide into 26 pitch-display note blocks and 17 instrument samples.
- **Do not inspect only the SSTable again. Always replay/merge `000006.log` after the SST records and choose the highest sequence number per key.** This is the root cause of the earlier false negative.

## Pitch test row

All 26 Music block entities are at y=0, z=-13; their supporting block at y=-1 is `minecraft:dirt`, so these use the default harp/piano timbre. The note value is stored in the Music BlockEntity NBT field `note`.

| x | y | z | note |
|---:|---:|---:|---:|
| 0 | 0 | -13 | 0 |
| 2 | 0 | -13 | 1 |
| 4 | 0 | -13 | 2 |
| 6 | 0 | -13 | 3 |
| 8 | 0 | -13 | 4 |
| 10 | 0 | -13 | 5 |
| 12 | 0 | -13 | 6 |
| 14 | 0 | -13 | 7 |
| 16 | 0 | -13 | 8 |
| 18 | 0 | -13 | 9 |
| 20 | 0 | -13 | 10 |
| 22 | 0 | -13 | 10 |
| 24 | 0 | -13 | 11 |
| 26 | 0 | -13 | 12 |
| 28 | 0 | -13 | 13 |
| 30 | 0 | -13 | 14 |
| 32 | 0 | -13 | 15 |
| 34 | 0 | -13 | 16 |
| 36 | 0 | -13 | 18 |
| 38 | 0 | -13 | 19 |
| 40 | 0 | -13 | 20 |
| 42 | 0 | -13 | 21 |
| 44 | 0 | -13 | 21 |
| 46 | 0 | -13 | 21 |
| 48 | 0 | -13 | 23 |
| 50 | 0 | -13 | 24 |

**Observed discrepancy:** this row contains 26 note blocks, but the note values are not a clean 0–24 sequence: 17 and 22 are absent; 10 and 21 are duplicated. Do not silently normalize these values. The user may have left duplicate settings or the test row may include an extra block; confirm in-game before using it as a calibration fixture.

## Instrument sample row

All sample note blocks have `note=0` and are at y=1. Their supporting block is directly below at y=0. Exact extracted coordinates and identifiers:

| Note block (x,y,z) | Supporting block | Instrument | Pitch range / notes |
|---|---|---|---|
| (0,1,-15) | `minecraft:light_blue_wool` | Guitar | F♯2–F♯4 |
| (2,1,-15) | `minecraft:cherry_planks` | Bass / string bass | F♯1–F♯3 |
| (0,1,-17) | air | Harp / piano default (unusual floating sample; verify in-game) | F♯3–F♯5 |
| (2,1,-17) | `minecraft:stone_bricks` | Bass drum | Untuned percussion |
| (4,1,-17) | `minecraft:yellow_concrete_powder` | Snare | Untuned percussion |
| (6,1,-17) | `minecraft:sea_lantern` | Hi-hat / clicks | Untuned percussion |
| (8,1,-17) | `minecraft:soul_sand` | Cow bell | F♯4–F♯6 |
| (10,1,-17) | `minecraft:pumpkin` | Didgeridoo | F♯1–F♯3 |
| (12,1,-17) | `minecraft:emerald_block` | Bit / synth | F♯3–F♯5 |
| (14,1,-17) | `minecraft:iron_block` | Iron xylophone / vibraphone | F♯3–F♯5 |
| (16,1,-17) | `minecraft:hay_block` | Banjo | F♯3–F♯5 |
| (18,1,-17) | `minecraft:glowstone` | Pling / electric piano | F♯3–F♯5 |
| (20,1,-17) | `minecraft:waxed_copper` | Trumpet (normal copper family) | F♯3–F♯5 |
| (0,1,-19) | `minecraft:clay` | Flute | F♯4–F♯6 |
| (2,1,-19) | `minecraft:packed_ice` | Chime | F♯5–F♯7 |
| (4,1,-19) | `minecraft:bone_block` | Xylophone | F♯5–F♯7 |
| (6,1,-19) | `minecraft:gold_block` | Bell / glockenspiel | F♯5–F♯7 |

The archive therefore contains 16 classic instruments plus the copper-family trumpet sample, with default harp shown as well. This is 17 distinct sample positions (including the default sample).

## Pitch semantics

- Bedrock note-block Music BlockEntity `note` values observed here are integers 0–24.
- Each step is one semitone; value 0 = F♯, value 24 = F♯ two octaves higher.
- Standard harp/pling/iron-xylophone/bit/banjo range: F♯3–F♯5.
- Bass and didgeridoo: F♯1–F♯3.
- Guitar: F♯2–F♯4.
- Flute and cow bell: F♯4–F♯6.
- Bell, chime, xylophone: F♯5–F♯7.
- Bass drum, snare, hi-hat are untuned percussion.
- Copper family added in the 26.x release line; oxidation stages change timbre, and weathered/oxidized variants shift lower. The sample in this archive is `minecraft:waxed_copper`, not an oxidized variant.


## Canonical pitch lookup for MIDI conversion (web-verified)

The user's physical display row has a few mis-set/duplicated samples, but this does not block MIDI conversion: use the canonical Bedrock note-block pitch mapping below, independently of the imperfect display row. The note value is 0–24, one semitone per step:

| note | Pitch | note | Pitch | note | Pitch |
|---:|---|---:|---|---:|---|
| 0 | F♯3 | 9 | D♯4 | 18 | C5 |
| 1 | G3 | 10 | E4 | 19 | C♯5 |
| 2 | G♯3 | 11 | F4 | 20 | D5 |
| 3 | A3 | 12 | F♯4 | 21 | D♯5 |
| 4 | A♯3 | 13 | G4 | 22 | E5 |
| 5 | B3 | 14 | G♯4 | 23 | F5 |
| 6 | C4 | 15 | A4 | 24 | F♯5 |
| 7 | C♯4 | 16 | A♯4 | | |
| 8 | D4 | 17 | B4 | | |

This mapping is supported by Minecraft Wiki's 25-pitch table: default range F♯3–F♯5, semitone increments, 24 semitones total. Source: https://minecraft.wiki/w/Note_Block

**Important distinction:** the above is the canonical note-value lookup for the converter; it does not alter the archive-extracted physical row data. The physical display row still has duplicated note=10 and note=21 values and lacks note=17 and note=22. User says this is likely a counting/placement mistake and authorizes filling missing values from the canonical reference. Do not claim the in-world blocks themselves have been edited or corrected.

## Evidence / confidence

- Coordinates, `note` values, supporting block IDs and palette states above are directly extracted from the uploaded Bedrock LevelDB and BlockEntity NBT; treat these as **archive-extracted**.
- Instrument names and pitch ranges are cross-checked against the Minecraft Wiki note-block reference and Bedrock documentation. References: https://minecraft.wiki/w/Note_Block and https://learn.microsoft.com/en-us/minecraft/creator/reference/content/blockreference/examples/blockcomponents/minecraftblock_instrument_sound
- The support block `air` under (0,1,-17) is anomalous; preserve the extracted value and verify the sample in-game rather than assuming a normal placement.
