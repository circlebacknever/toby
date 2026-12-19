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

Use placeholder art to show how the simulation changes over time. Check that the surprising behavior appears. If the player has controls, verify that each one affects the simulation.

Use the relevant references as you build each part. Run the checks in `references/calibration-and-testing.md` for the kind of game you made. After each pass, report what changed and what still needs adjustment.

## References

Open the guide for the part you're building or testing.

- Use `references/gameplay.md` to connect player choices to outcomes, check collisions against what players see and adjust difficulty.
- Use `references/comedy-and-narrative.md` for satire, storylines, news updates and endings.
- Use `references/architecture.md` to organize the HTML file and make the simulation repeatable, even when the time between frames varies.
- Use `references/cross-device.md` to fit controls on a phone and keep the animation smooth.
- Use `references/visual-identity.md` for colors, motion and the look of 2D and 3D scenes.
- Use `references/calibration-and-testing.md` to run `scripts/check-single-html.mjs`, check the simulation over long runs and measure win rates where they apply.
