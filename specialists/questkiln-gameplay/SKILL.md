---
name: questkiln-gameplay
description: Implement game rules, player actions, objectives, failure and recovery, and repeatable gameplay loops.
---

# Gameplay

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Express the loop as inputs, state changes, feedback, reward or failure, and a route back into play. Pick one complete scenario as a baseline.
- Keep input intent, rule resolution and presentation distinct enough that keyboard, AI and tests can use the same rules. Define who owns timers, resource spending and interactions.
- Handle repeated inputs, simultaneous objectives, pause, death, restart and loaded state. Implement objectives through the normal game entry point.
- Play two consecutive loops. Check that completing, abandoning and restarting an objective leave consistent state and usable feedback.
