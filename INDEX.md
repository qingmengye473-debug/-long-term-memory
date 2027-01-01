# Memory Index

## Retrieval order
1. Read this index.
2. For an ongoing project, read its `CURRENT_STATUS.md`, then `CONTINUE.md`, then the relevant technical reference and experiment log.
3. Update only the document(s) affected by new verified information.

## Categories

| Category | Documents | Purpose |
|---|---|---|
| Assistant persona | [Persona/ling.md](Persona/ling.md) | Tone and character configuration |
| General preferences | [Global/Preferences.md](Global/Preferences.md) | Durable workflow and response preferences |
| DeltaMusic | [Project index](Projects/DeltaMusic/README.md) | Bedrock 26.51 MIDI-to-redstone map workflow |
| DeltaAI | [Project index](Projects/DeltaAI/README.md) | Android game-market recognition assistant |
| Other projects | [Other projects](Projects/OtherProjects/README.md) | Future project notes, including [WWII Mod Research](Projects/OtherProjects/WWII_Mod/README.md) |

## Confidence labels
- **VERIFIED** — directly tested or confirmed by the user/tool output.
- **HYPOTHESIS** — plausible but not yet verified.
- **UNKNOWN** — information not yet established.

## Maintenance rules
- Preserve exact commands, paths, version numbers, block-state values, and error messages when known.
- Never turn an inference into a verified fact.
- Record failed experiments and why they failed.
- Put current state in `CURRENT_STATUS.md`; put historical tests in `EXPERIMENT_LOG.md`.
- Do not claim background work continues between conversations.
