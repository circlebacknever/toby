# Architecture

Put the styles and game code in one HTML file that opens without a build step. Order the script by state, simulation, rendering and input. Set the viewport to `width=device-width, initial-scale=1`. Keep zoom available for text-heavy games.

Keep assets inline. If the game imports Three.js from a CDN, tell the creator it needs a network connection. For offline play, bundle the dependency in the file or use browser APIs.

## 3D import map

If you load Three.js over the network, use an import map to make every import use the same version.

```html
<script type="importmap">
{ "imports": { "three": "https://cdn.jsdelivr.net/npm/three@0.184.0/build/three.module.js" } }
</script>
```

## Repeatable tests

Keep the game state in one object, `G`, inside the module. Give it a `reset()` function. Avoid storing state on `window` so tests can run in Node without a browser.

Make each simulation step a pure function. Given the same state, inputs and elapsed time, it should produce the same result.

Use a random number generator with a seed you can reuse in tests. A seed is the starting value that lets you replay the same sequence. Avoid `Math.random()` because you can't set its seed.

## Motion

Limit the elapsed time (`dt`) that a single step can cover. Otherwise a pause between frames can make an object jump past an obstacle. For fast motion, split the step into smaller intervals.

Limit velocity and keep forces finite. For example, when two objects attract each other, prevent the calculation from dividing by zero as they meet.

## Rendering

Use a phase such as `deploy`, `work` or `flee` to select the camera and controls together. For 3D picking, cast a ray from the active camera through the pointer position. Release Three.js geometries, materials and textures when the scene closes.

Use plain objects for a few characters. For thousands of particles, store values in typed arrays and draw many instances in one call.

## Simulation details

Use kinematics for motion, rates for aggregate statistics and individual rules for each actor in a crowd. Explain what the model simplifies in a comment at the top of the script.

Use Web Audio for optional sound effects. If the game saves progress, version the save format and handle `localStorage` errors with `try/catch`.
