---
name: playmason-ai
description: Implement game NPC behavior, enemy decisions, perception, navigation, companions, and spawn behavior.
---

# AI

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Select a state machine, behavior tree or other engine-native pattern based on behavior complexity. Give each NPC a visible intent and set rules for interruption and recovery.
- Define perception range, sight blockers, memory expiration and loss of target. Separate decisions from path following. Rate-limit expensive queries, especially for off-screen actors.
- Account for doors, moving obstacles, unreachable targets and streamed areas. Add a debug view or log for current state, last known target and path result.
- Test a normal pursuit or task, occlusion, lost target, an unreachable destination and re-entry after saving or level streaming.
