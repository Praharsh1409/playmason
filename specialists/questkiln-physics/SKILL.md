---
name: questkiln-physics
description: Implement game collision, rigid bodies, constraints, destructible props and physics-driven interactions.
---

# Physics

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Define collision layers and query rules separately from rendering. Use simple aligned shapes where possible and set units, mass and damping for the intended interactions.
- Choose fixed-step behavior and apply fast-body collision handling where tunneling occurs. For breakable props, author interior surfaces, fracture groups and sensible debris sleep or cleanup.
- Define response to bad spawn overlap, dropped props, loading during motion and objects leaving the world.
- Test repeated contact, stacked objects, simultaneous destruction and varied frame rates. Inspect stability and measure peak cost with representative counts.
