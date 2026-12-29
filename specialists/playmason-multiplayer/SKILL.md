---
name: playmason-multiplayer
description: Implement game multiplayer sessions, replication, matchmaking, and cooperative or competitive play flows.
---

# Multiplayer

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Define host or server authority, ownership, replicated state, prediction needs and join-in-progress behavior. Reuse engine networking and established authentication libraries where required.
- Treat client commands as intents. Validate permissions, ranges and state at the authority before gameplay effects. Keep local presentation distinct from confirmed state.
- Handle disconnect, reconnect, duplicate messages, late join and session teardown. Test replication with two independent clients and use safe network simulation for latency or loss where supported.
- Verify game outcomes agree across peers. Record the tested topology, available network conditions and any paths that require a real deployment.
