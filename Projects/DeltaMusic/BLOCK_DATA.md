# Bedrock 26.51 Block / Palette Data

All entries below are preserved from user-provided project observations or directly inspected world data. Palette indices are context-dependent; re-check the target world's palette before relying on any index.

## Previously verified palette entries

| Palette index | Block identifier | Direction | repeater_delay | Confidence |
|---:|---|---|---:|---|
| 4 | `minecraft:powered_repeater` | south | 0 | **VERIFIED** (user-provided observation) |
| 5 | `minecraft:powered_repeater` | south | 1 | **VERIFIED** (user-provided observation) |
| 6 | `minecraft:powered_repeater` | south | 2 | **VERIFIED** (user-provided observation) |
| 9 | `minecraft:unpowered_repeater` | east | 0 | **VERIFIED** (user-provided observation) |
| 14 | `minecraft:powered_repeater` | east | UNKNOWN | **PARTIAL** (direction and identifier known; delay not preserved here) |

## 2026-12-28 — Uploaded redstone sample archive audit

Source: user upload `红石样板.zip`, world name `红石方块示范`, Bedrock LevelDB SST file `db/000005.ldb`.

- **VERIFIED** — Parsed the SSTable, including internal LevelDB sequence numbers; deduplicated to the latest visible record for each key.
- **VERIFIED** — Latest visible database contains 1,445 subchunk records.
- **VERIFIED** — Extracted 30 unique block identifiers from the current subchunk palettes.
- **VERIFIED** — Palette states include 16 unpowered-repeater combinations: four `minecraft:cardinal_direction` values (`east`, `west`, `north`, `south`) × `repeater_delay` 0–3.
- **VERIFIED** — Redstone wire has all 16 `redstone_signal` values, 0–15.
- **VERIFIED** — Observer palette has 9 observed combinations:
  - facing `down`, powered_bit 0/1
  - facing `east`, powered_bit 0/1
  - facing `north`, powered_bit 0/1
  - facing `south`, powered_bit 0
  - facing `up`, powered_bit 0
  - facing `west`, powered_bit 0
- **VERIFIED** — Redstone torch states observed: `top`, `west`; unlit redstone torch: `top`.
- **VERIFIED** — Daylight detector signal states 0 and 15; inverted daylight detector signal state 0.
- **VERIFIED** — Dropper and dispenser each expose facing_direction 0–5 with triggered_bit 0.
- **VERIFIED** — Piston and sticky piston each expose facing_direction 0–5.
- **VERIFIED** — Rail state variants observed:
  - ordinary rail: rail_direction 0, 1, 3, 6, 7, 8, 9
  - golden rail: directions 0, 1, 3 with rail_data_bit 0/1
  - detector rail: directions 0, 1, 3 with rail_data_bit 0
  - activator rail: directions 0, 1, 3 with rail_data_bit 0/1
- **VERIFIED** — Other observed redstone-related identifiers include redstone_block, redstone_lamp, lit_redstone_lamp, unpowered_comparator, trip_wire, and tripwire_hook.
- **PARSER DISCREPANCY — NOT RESOLVED** — The user confirms the note-block pitch/instrument array is in the same `红石方块示范` world and supplied a screenshot showing rows of note blocks over different support blocks at player position `(5,14,-25)`. The earlier SST/subchunk extraction found no current `minecraft:noteblock` palette or note-block BlockEntity in the records it examined. Do NOT conclude the world lacks note blocks. Likely causes include incomplete region/subchunk coverage, wrong record-version selection, or an extraction/parser limitation. Reinspect the full archive/database and all relevant subchunks before drawing conclusions. The screenshot confirms the display exists but does not expose exact block coordinates or NBT note values.

## Note-block instrument reference (Bedrock; web-researched 2026-12-28)

**Archive extraction correction:** The user's uploaded `红石样板.zip` does contain the note-block pitch and instrument arrays. The previous false negative came from inspecting only `000005.ldb` and not merging newer writes in `000006.log`. Exact coordinates, pitches, support block IDs, and sample positions are in [`uploads/note_block_reference_world/NOTE_BLOCK_CATALOG.md`](uploads/note_block_reference_world/NOTE_BLOCK_CATALOG.md). The pitch row has 26 blocks and observed duplicate/missing values (10 and 21 duplicated; 17 and 22 absent), so preserve the extracted values rather than normalizing.



The block directly underneath a note block selects its instrument. These mappings are general game reference, not observations from the uploaded archive.

| Supporting block under note block | Instrument |
|---|---|
| Wood-family blocks | Bass / string bass |
| Sand, gravel, concrete powder | Snare drum |
| Glass, sea lantern | Clicks / hi-hat |
| Stone-family blocks, quartz, bricks, netherrack, obsidian, etc. | Bass drum |
| Gold block | Bell / glockenspiel |
| Clay (also honeycomb block in Bedrock) | Flute |
| Packed ice | Chime |
| Wool | Guitar |
| Bone block | Xylophone |
| Iron block | Iron xylophone / vibraphone |
| Soul sand | Cow bell |
| Pumpkin | Didgeridoo |
| Emerald block | Bit / synth |
| Hay bale | Banjo |
| Glowstone | Pling / electric piano |
| Copper and its variants | Trumpet family; oxidation changes the variant |
| Other blocks, including dirt | Harp / piano default |

Pitch facts:
- **VERIFIED by web reference** — A note block has 25 pitch positions (0–24), advancing one semitone per tuning interaction and looping after position 24.
- Standard harp/pling range: F♯3–F♯5.
- Bass and didgeridoo are two octaves below standard; guitar one octave below; flute one octave above; bell, chime, and xylophone two octaves above.
- Copper-family note-block instruments are a newer addition in the 26.x line; standard, exposed, weathered, and oxidized copper produce different trumpet-family timbres. Check the exact 26.51 build in-game before assigning precise tuning behavior to these new sounds.
- A mob head above a note block can override the block-underneath instrument and play a mob sound; pitch is ignored for these head sounds.

## Important cautions

- Palette indices are context-dependent; do not assume an index is universal across worlds or palette layouts.
- Do not fill missing state values by interpolation.
- Preserve exact block identifiers and state names when inspecting new data.
- For the confirmed test circuit, `minecraft:cardinal_direction=east` on the repeater means the actual output faces west (the state direction is opposite the output direction in the user's Bedrock 26.51 test).
