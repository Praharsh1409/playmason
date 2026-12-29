# Last Light

> Make a short, playable mountain rescue. Let me find a climber, reload a checkpoint and bring them home.

## Vision
Explore Echo Ridge on foot. Aim for a short, readable, stylized 3D scene with snow, warm trail flags and a visible shelter. This reference mission demonstrates PlayMason's production workflow in a small area.

## Gameplay
Follow the trail with W and S. Move sideways with A and D. Press E at the orange relay on the right, then help the blue climber on the left. The camera turns toward home. Walk forward, keeping both hikers together, and press E at the shelter. R restores the latest checkpoint from disk. E restarts after success. Esc exits.

## World
Cross two adjacent forest cells near the relay at 32 m. The trail bends over 64 m of forward progress each way. Its curved centerline is about 138.5 m round trip. At 7 m/s, allow about 20 seconds of uninterrupted walking plus interactions. The 24 m overlap on each approach covers a nominal 100 ms generation delay and 4 m margin.

## Quality
Check the red ranger and cyan climber remain distinguishable, lateral prompts match the camera, snow preserves visibility, and the objective updates after reload. Aim for a 95th percentile frame time below 16.67 ms at 1280 × 720 on the test laptop. Check the two crossings for stalls longer than 50 ms.

## Implementation
Godot 4.5.1, compatibility renderer, Windows x64. Original low-poly meshes generated with Blender and procedural nonmusical effects. See [the shared plan](last-light.plan.json) for ownership, budgets and tests.

## Milestones
1. Generate models and two terrain cells. Walk up to the relay on the right.
2. Find and escort the climber. Load a saved escort after moving away from the pickup.
3. Package the game and verify the full route including rescue completion and restart.

## Acceptance
A fresh packaged run must reject an early interaction, activate the relay, find the climber, restore the escort, finish and restart. Save four screenshots, inspect them and report frame times on the same route. Automated runs use an isolated save slot.
