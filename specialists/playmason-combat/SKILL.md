---
name: playmason-combat
description: Design and implement fictional game combat, hit detection, damage, defenses, encounter tuning, and readable feedback.
---

# Combat

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Choose a combat loop that fits the genre. Define telegraphs, startup, active and recovery windows, dodge or guard rules, cooldowns and opportunities for counterplay. Tune with a single representative encounter first.
- Resolve a hit from one gameplay authority. Use an attack instance and per-target bookkeeping to avoid duplicate damage. Keep hurtboxes, line of sight and friendly-fire rules explicit.
- Drive animation, UI, sound and VFX from confirmed gameplay events. Preserve telegraphs without relying on color or sound alone. Test invulnerability, interrupted attacks, simultaneous hits, defeated targets and checkpoint resets.
- Play at intended frame rate with final input bindings. Report damage, reaction windows or encounter duration measured in the tested scenario.
