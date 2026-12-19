# Calibration and testing

Check the script and simulation in every build. Test win rates only when players can win or lose.

## Simulation checks

1. Mark the start and end of the simulation code (`G`, `reset`, `step` and the seeded random generator). Run it 10,000 times in Node without a browser.
2. After each edit, run `node <this skill's folder>/scripts/check-single-html.mjs <file>`. It checks inline syntax, pinned imports and literal element IDs. Check computed IDs in the browser.
3. Use `Number.isFinite` on positions, velocities and scores. Check quantities that should stay constant and compare each change in balance with the formula.
4. If the game has phases, check that obsolete controls disappear at each transition. Exercise every ending statistic and reach the final step of each storyline.

For an open-ended simulation, find the range of settings where the system stays active and the intended behavior appears. For a simulation without controls, check the progression from its starting state.

## Win rates

For games with a win condition, run each bot in several batches of at least 150 games. Report win rates per round and for the full game.

- **Random bot:** finishes near 0% win rate.
- **Human-grade bot** (with realistic reaction delay and release jitter): finishes inside the target band (typically 10–20%).
- **Superhuman bot:** finishes well above the human band.

If random and human play give similar results, check whether the player's choices affect the outcome. Fix the gameplay first (`references/gameplay.md`), then tune the numbers.
