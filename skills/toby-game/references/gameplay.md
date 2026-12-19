# Gameplay

In a sandbox, make the patterns visible as the simulation runs. If the user can change a setting, show its effect promptly.

## Player controls

- Explain the core action in one line, such as “Drag to aim, release to shoot.” Make each control affect the game.
- Show risks such as aim wobble or a goalkeeper's lean before the player commits. Lock the trajectory on release. Don't use a hidden coin flip to decide the result.
- For collisions, calculate motion with velocity, gravity and drag as appropriate. Test contact where objects appear on screen each frame.
- In real-time games, keep the world moving and respond to input immediately. In idle or manager games, let a fallible computer player take skipped turns.


## Difficulty and progression

- **Set difficulty with structure first.** If a player must win every independent round, the win probabilities multiply (`0.62^6 ≈ 6%`), so add checkpoints, best-of-N rounds, or story retries before tuning raw numbers.
- **Require skill to win.** Add obstacles, plateaus that require a tactical shift, and diminishing returns on repeated moves so a single strategy or random clicking doesn't win automatically (`references/calibration-and-testing.md`).
- **Share the rules with the opponent.** Let an opponent read the same game state and buy from the same upgrade list on a predictable schedule.
