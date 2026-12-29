---
name: questkiln-tools
description: Build game content importers, editor utilities, data validation, and repeatable asset pipelines.
---

# Tools

Read the project instructions and approved brief if available. Use the project's existing engine and keep work within the requested feature. If there is no brief, confirm only decisions that materially affect the result.

- Identify the repeated manual task and its normal entry point. Make the tool accept existing project conventions and handle old assets or data.
- Add dry-run or validation output for bulk edits. Use stable asset identifiers, deterministic import settings and clear errors that point to inputs and recovery steps.
- Keep editable sources, preserve local modifications and distinguish generated output from authored files. Rerunning a successful operation should have predictable results.
- Run on a representative source and on a malformed or missing dependency. Verify the generated content works through the engine and that failures leave usable files.
