---
name: toby-game
description: >-
  Build an HTML simulation, toy or game in one file.
  Trigger only when the user explicitly invokes the `/toby-game` command.
  Skip general requests for games or simulations.
disable-model-invocation: true
---

# Toby Game

Build the simulation in one HTML file. Use the creator's description to identify the system and the surprising behavior they want to see. Ask only about details you still need.

## Design choices

Use the choices the creator has already made. Suggest defaults for the rest when they affect the experience. Explain each choice briefly so the creator can adjust it.

- Which physical or statistical rules need to be accurate? Which can you simplify?
- Does the player watch, manage resources or control the action directly?
- Should the simulation run indefinitely or end after a set time or event?
- Would a 2D canvas, a 3D scene or HTML cards show the action best?
- If the game needs text, how often should it appear and what tone fits?
- For satire, identify the institution or process and who's affected. Check the real procedures and forms before writing jokes.

## Build and test

Start with placeholder art. Make the simulation advance and show how its state changes. Check that the surprising behavior appears. If the player has controls, verify that each one affects the simulation.

Use the relevant references as you build each part. Run the checks in `references/calibration-and-testing.md` for the kind of game you made. After each pass, report what changed and what still needs adjustment.

## References

Read each reference before building or tuning that part of the game:

- `references/gameplay.md` covers player agency, screen-space hit testing, real kinematics, one-line instructions, and structural difficulty.
- `references/comedy-and-narrative.md` covers satire, storylines, news updates and endings.
- `references/architecture.md` covers the single-file HTML structure, pure tick resolution, seeded RNG, clamped frame deltas, and finite-value invariants.
- `references/cross-device.md` covers thumb-friendly mobile layouts, fold-away reference sheets, and frame-rate budgets.
- `references/visual-identity.md` covers the paper/ink/red palette, low-poly 3D and 2D/DOM styling, and constant subtle motion.
- `references/calibration-and-testing.md` covers `scripts/check-single-html.mjs`, invariant checks, and win rates for games with a win condition.
