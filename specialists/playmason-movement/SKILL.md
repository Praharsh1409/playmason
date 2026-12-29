---
name: playmason-movement
description: Implement player locomotion, platforming, traversal, vehicle controls, and gameplay cameras.
---

# Movement

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Set speed, acceleration, braking, slopes, snapping, air control and collision dimensions by feel and by route timings. Specify input buffer or coyote time for precision jumps only if it suits the game.
- Choose which system owns movement. Reconcile physics or root motion with animation. Keep camera look independent where useful and handle obstruction, recentering and motion comfort.
- Build a test route with ramps, stairs, corners, narrow passages and traversal transitions that the game uses.
- Test keyboard or controller as applicable, different frame rates, repeated reversals, steep surfaces and checkpoints. Look for tunneling, sliding, camera clipping and lost input.
