# Bedrock 26.51 Block / Palette Data

All entries below are preserved from user-provided project observations. Confirm again against the target world's palette before relying on them in a production generator.

| Palette index | Block identifier | Direction | repeater_delay | Confidence |
|---:|---|---|---:|---|
| 4 | `minecraft:powered_repeater` | south | 0 | **VERIFIED** (user-provided observation) |
| 5 | `minecraft:powered_repeater` | south | 1 | **VERIFIED** (user-provided observation) |
| 6 | `minecraft:powered_repeater` | south | 2 | **VERIFIED** (user-provided observation) |
| 9 | `minecraft:unpowered_repeater` | east | 0 | **VERIFIED** (user-provided observation) |
| 14 | `minecraft:powered_repeater` | east | UNKNOWN | **PARTIAL** (direction and identifier known; delay not preserved here) |

## Important cautions
- Palette indices are context-dependent; do not assume an index is universal across worlds or palette layouts.
- Do not fill missing state values by interpolation.
- Preserve the exact block identifier and state names when inspecting new data.
