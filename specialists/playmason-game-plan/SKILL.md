---
name: playmason-game-plan
description: Turn a rough game idea into a reviewed game design, scope, milestone plan, and acceptance criteria.
---

# Game plan

For a multi-system project, read the installed sibling file `../playmason/pipeline.md`. Encode dependencies and owners in the shared plan, run the plan check, and include estimated travel time and resident assets when the world budget applies.

Use the approved design if one exists. For a new project or a major direction change, read the sibling `../playmason/SKILL.md` and follow its interview and review flow. If it is unavailable, ask only for the decisions that affect the design, then review a playable first milestone and the full intended scope with the user.

- Define the first minute, the repeated player loop, the intended ending or session length, and requirements outside the scope.
- Break the game into milestones with concrete content counts, dependencies, playable entry points and pass criteria. Preserve the full target. Use a small playable section to expose unknowns such as multiplayer synchronization or terrain streaming early.
- Select applicable specialists using the installed sibling file `../playmason/specialists.md`. Name them at the relevant milestone and specify their handoffs. For example, combat defines the attack windows, animation aligns the poses, and VFX reads the confirmed hit event.
- Present the plan and resolve tradeoffs before substantial implementation. When the user approves a build workflow, follow the core PlayMason activation steps. For a plan-only request, deliver the plan and keep activation optional.
