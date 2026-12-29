# Production decisions

## Large worlds

Draw the critical path and optional loops as connected landmarks. Budget encounter count from travel time and desired quiet intervals. Build one dense region and an adjacent region first. Cross the boundary on foot, at maximum vehicle speed and after loading a save. Measure streaming stalls, peak memory, visible gaps and duplicated actors. Derive preload distance from top speed times measured load latency plus margin. Keep quest state and persistent object IDs independent of loaded cells.

In Unreal, inspect World Partition, streaming sources, HLODs and data layers before adding custom streaming. In Godot, stage region scenes with threaded resource loading and budget instantiation across frames. Keep distant geometry cheap. Test navigation across seams and resolve unloaded quest targets by stable ID. Expand to the approved map size using distinct silhouettes, traversal choices and authored encounters. Verify every route and ending against the brief.

## Realism

Choose a reference shot and lock scale, camera height, field of view and exposure. Inspect the installed asset library and reuse suitable licensed material. Keep editable high-poly sources. For hero assets inspect silhouette, bevels, UV seams, texel density, roughness variation and contact shadows. Bake detail onto optimized meshes or profile compatible virtualized geometry. Check collision separately. Inspect close, medium and far views under grazing light and while moving.

For characters fit the retarget pose, align root orientation and stride length, and choose one owner for movement. Blend acceleration, braking, pivots and landing recovery. Test foot contact on stairs and slopes, hand alignment on props, and camera clipping in tight spaces. Check slow playback and normal play with abrupt reversals. For breakable objects author interior faces, fracture clusters, collision and sleeping debris. Stress several simultaneous breaks.

Separate a 7680 × 4320 still, an 8192 × 8192 texture and live gameplay resolution. Confirm which the user wants. Preview composition at low resolution, render requested stills at native dimensions and inspect a full-scale crop. Track texture memory and mip behavior. Report any upscaling.

## Evidence

Use a repeatable route through the busiest scene. Record platform, settings, run duration, median and 95th percentile frame times and memory where available. At 60 fps the frame budget is about 16.7 ms. Compare the same route after a fix. Inspect gameplay captures for visual defects and listen for abrupt audio loops. Distinguish measured results from targets.
