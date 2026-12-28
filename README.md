# Persistent Shared AI Memory

This repository stores durable, categorized project context and working preferences for future AI conversations.

## How to use

1. Start with [INDEX.md](INDEX.md).
2. Open the relevant project's `CURRENT_STATUS.md` and `CONTINUE.md` before continuing work.
3. Treat facts marked **VERIFIED** as confirmed; **HYPOTHESIS** as unconfirmed; **UNKNOWN** as unresolved.
4. Update the relevant document when a decision, test result, or project state changes. Keep experiment history rather than silently overwriting important findings.

## Structure

- `INDEX.md` — entry point and document map
- `Global/` — durable workflow preferences
- `Persona/` — assistant persona configuration
- `Projects/DeltaMusic/` — Minecraft Bedrock MIDI/redstone map project
- `Projects/DeltaAI/` — Delta AI Android app project
- `Projects/OtherProjects/` — future projects

This repository is an external memory store. It does not automatically load itself into every new conversation; the relevant documents must be retrieved when continuing work.
