# Architecture

Put the styles and game code in one HTML file that opens without a build step. Order the script by state, simulation, rendering and input. Set the viewport to `width=device-width, initial-scale=1`. Keep zoom available for text-heavy games.

Keep assets inline. If the game imports Three.js from a CDN, tell the creator it needs a network connection. For offline play, bundle the dependency in the file or use browser APIs.

## 3D import map

For 3D games, pin a single Three.js ES module URL in an `importmap` so the page never loads two copies:

```html
<script type="importmap">
{ "imports": { "three": "https://cdn.jsdelivr.net/npm/three@0.184.0/build/three.module.js" } }
</script>
```

## Core rules

- **Single state object:** keep all mutable game state in one module-scoped `G` object with a `reset()` function. Keep state off `window.*` so Node tests can import the logic headlessly.
- **Deterministic tick and seeded RNG:** advance physics and outcomes in a pure tick function driven by a seeded PRNG (never `Math.random()`) and a clamped frame delta (`dt`).
- **Stable integration:** sub-step fast forces, soften singularities, and clamp velocities so values stay finite and players or bots can't exploit physics blow-ups.
- **Named phases and clean transitions:** drive camera and UI state from a phase string (`deploy`, `work`, `flee`), compute pointer rays from the active camera rig, and dispose Three.js geometries, materials, and textures on teardown.
- **Flat typed arrays only at scale:** use typed arrays and instanced draw calls when simulating thousands of particles, and plain objects for a handful of characters.

## Simulation details

Use kinematics for motion, rates for aggregate statistics and individual rules for each actor in a crowd. Explain what the model simplifies in a comment at the top of the script.

Use Web Audio for optional sound effects. If the game saves progress, version the save format and handle `localStorage` errors with `try/catch`.
