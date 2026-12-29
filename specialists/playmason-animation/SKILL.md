---
name: playmason-animation
description: Implement character rigs, animation retargeting, locomotion blends, IK, and playable transitions.
---

# Animation

For Unreal, follow the locomotion checks in `../playmason/unreal.md`. Inspect the actual Blend Space axes, feed measured velocity and test boot contacts on the steepest playable surface.

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Inspect scale, bone axes, root orientation and retarget pose. Keep the original rig and record the source and license for motion clips.
- Align stride with gameplay speeds. Build transitions for start, stop, pivot, landing and interruption. Add foot or hand IK where contact matters. Coordinate gameplay timings with animation events while keeping one authority for critical state transitions.
- Check skinning and pose coverage at extreme angles. Test slopes, stairs, abrupt reversals and interaction with props in-game.
- Inspect normal-speed and slowed captures for foot sliding, root drift, hand contact, clipping and missing events.
