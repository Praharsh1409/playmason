---
name: playmason-save
description: Implement game saves, checkpoints, settings persistence and save-format migrations.
---

# Save

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Inventory persistent state separately from transient runtime state. Use stable IDs and an explicit format version. Decide checkpoint timing and failure recovery.
- Write a complete save to staging and replace the previous save only after success, using the platform or engine storage conventions. Validate loaded data and retain recoverable backups where appropriate.
- Preserve old saves through migrations and account for missing or renamed content, corrupt data and failed writes. Avoid saving intermediate rewards or transfers that cannot be safely replayed.
- Test fresh play, restart, old-format load, interrupted save and corrupt input. Verify progression, inventory, location and settings through the game entry point.
