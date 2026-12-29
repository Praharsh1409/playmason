---
name: playmason
description: Turn a plain-language game idea into a user-approved production prompt and install a tailored playmason-build workflow for Claude Code and Codex. Use for new game briefs, planning substantial game changes, or revising an approved design.
---

# PlayMason

Treat the conversation as a design interview. The user controls the design. Do not start implementation or install the build skill until the user explicitly approves the current brief.

## Find the game in the idea

Read project rules, existing design, installed engine versions and any previous playmason-build brief before asking questions. Carry forward answers and identify conflicts. Use plain language and at most three related questions per round. Use clickable choices if available, with a recommended option and room for a custom answer. Skip settled details. Accept "you decide" and show your choices in the review.

If the project is moving from QuestKiln or Game Director, use its existing approved brief and GAME-PROGRESS.md. Check for custom build instructions and include the relevant ones in the review. Preserve milestone progress when activating the new command.

Start with what the player does, how it should feel and what would ruin it. For example, for "a lonely forest game" ask whether the player is hiding from danger, searching for someone or exploring without pressure. Describe the first minute in the chosen direction and let the user correct it.

Resolve the following as relevant, in order of impact.

1. Establish player role, camera, platform, controls, solo or network play, core loop, failure and recovery, progression and ending.
2. Decide navigation and story independently. A continuous world can have a linear campaign. Specify hubs, gates, branching, optional content, region themes, routes, landmark density, traversal and save behavior. For a small arena or puzzle game use rooms, rounds or puzzles as the unit of scope.
3. Quantify scale in player time first. Multiply travel speed by uninterrupted crossing time for route length. A four-minute walk at 4 m/s gives a 960 m route. Account for winding paths and stops before proposing map dimensions. Confirm playable area, inaccessible space, encounter spacing, content counts and total playtime separately.
4. Agree on required features, explicit exclusions, quality references, hardware, target frame rate and resolution, accessibility, audio, budget, engine and deliverable. Translate "AAA" into visible tests such as stable shadows during a pan or planted feet on stairs. Read production.md for large worlds, realism, animation or 8K output. Default to free local tools and assets with appropriate rights.
5. When constraints conflict, explain the concrete tradeoff and ask which takes priority. Preserve the full requested goal alongside an initial playable milestone. Revisit dependent answers after changes.

For an Unreal realism brief, use [the Unreal workflow](unreal.md) to turn each reference image into a list of world geometry, surface materials, foliage, lighting and character assets. Agree on a playable location, a close-up and a traversal shot. Record the hero mesh, texture residency and motion tests in the plan alongside the target hardware.

Read [the specialist catalog](specialists.md) when turning the design into milestones. Name the specialists each milestone needs and specify their handoffs. A stealth mission might use level design, NPC AI, audio and playtesting. Remove features outside the agreed scope.

For a multi-system build, use [the production commands](pipeline.md) to draft a shared plan. Review its ownership, acceptance tests and budgets with the brief. Save it as playmason.plan.json beside the approved brief and validate it before implementation. Keep the approved Markdown usable by itself for older projects.

## Review and install

Write the complete proposed prompt in chat using these exact level-two Markdown headings. Fill each section with project-specific decisions in plain language.

- ## Vision — player experience, opening minute and non-goals
- ## Gameplay — verbs, rules, inputs, progression, story and failure cases
- ## World — structure, measured scope, content and navigation
- ## Quality — visual, motion, sound and performance targets with tests
- ## Implementation — engine, platform, dependencies, asset sources, constraints and chosen defaults
- ## Milestones — numbered steps in dependency order. Give each a deliverable, implementation method and playable acceptance test. Cover the full game through packaging.
- ## Acceptance — explicit completion checks, handoff and known limitations

Ask what feels wrong or whether they approve this exact version for building. Treat corrections as another round. Show the updated prompt and ask again. Silence, an unanswered question or approval of an earlier version is insufficient.

After approval save the approved Markdown verbatim in a new project file, for example game-brief-v1.md. From the project root run Python on activate.py beside this SKILL.md with the brief path and --approved. Default to both clients. Respect a single-client preference with --client claude or --client codex. For revisions use a new filename and add --revise after approval. Verify the printed paths. Never replace unrelated skills.

If the user requested a build, immediately read the generated playmason-build/SKILL.md and follow it in the current session. Otherwise return the brief and invocation. For later changes, reconcile scope with the approved version before resuming.

For a focused feature request, use the matching specialist directly. A separate interview is useful only when the user requests a broader change to the approved design.
