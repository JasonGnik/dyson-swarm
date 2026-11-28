# The missing first frame

Two releases used the same worker URL for different startup messages. In commit `2563ce7`, the story sends `{params}` to start the simulation. The preceding release, `6dd6d79`, only creates its simulation when the first message includes `type: "reset"`. Give that worker the story's message and it immediately reads `run.count` while `run` is still undefined. The page copies the worker error verbatim into the loading banner. Its draw loop waits for a snapshot that never arrives.

Serving the actual previous worker to the unmodified story reproduced the exact banner on Linux, with all four models loaded and zero triangles drawn. The browser reported the following stack.

```text
TypeError: Cannot read properties of undefined (reading 'count')
    at self.onmessage (http://localhost:8473/web/sim/worker.mjs:35:53)
```

A matching clean checkout of `2563ce7` also ran successfully. The mixed-worker result identifies a concrete cause of the reported symptom. Jason's original worker response, stack and cache contents are unavailable, so the delivery mechanism on his Mac remains unconfirmed.

## Reproduction

The baseline ran from a GitHub clone of `JasonGnik/dyson-swarm` in `/tmp` at `2563ce7e8058d207ee474faf4115bd60c57e88c1`. Python 3.13.5 served the clone root with `python3 -m http.server`. Chrome 156.0.8078.47 and Playwright Core 1.59.1 opened `http://localhost:PORT/web/sim/` at 1440 × 900 CSS pixels and DPR 2. The runs used new browser contexts and disabled the HTTP cache with CDP. The clean-start regression also reloads the page with cache bypassed.

To repeat the exact mixed-version injection, serve the original clone. Before navigation, install this Playwright route with `repo` set to the path of the clone. All remaining requests go to the original Python server.

```js
const {execFileSync}=require('node:child_process');
const previous=execFileSync('git',['-C',repo,'show','6dd6d79:web/sim/worker.mjs']);
await page.context().route('**/web/sim/worker.mjs',route=>
  route.fulfill({contentType:'text/javascript',body:previous}));
page.on('pageerror',error=>console.error(error.stack));
```

| Cold run on the original checkout | Observed result |
|---|---|
| Explicit ANGLE + SwiftShader | Four models, 8,920 stars, advancing time, rendered planet scene. Zero console errors or page exceptions. |
| Default headless, EGL, EGL with GPU sandbox disabled | Same result in all three runs. All three reported ANGLE over Vulkan SwiftShader on this host. |
| WebGL2 and accelerated 2D canvas disabled | A WebGL1 context was available. Three.js failed to initialize its WebGL2 renderer. The old page displayed the renderer error. |
| Reduced advertised limits | Reported maximum texture size reduced from 8192 to 2048, 16 vertex attributes, both `EXT_color_buffer_float` and `EXT_float_blend` withheld. The planet scene rendered with zero errors. These are API overrides on SwiftShader. |
| Delayed models, images and star catalogue, or separately delayed worker startup | No count exception. The newer regression additionally holds the first completed worker reply until the test releases it. |
| Collector GLB HTTP 404 | Chrome logged a failed resource, and the original promise chain raised an unhandled `HttpError`. The worker continued. |
| Previous worker at the shared URL | Exact reported message and stack, zero snapshots. |

The default WebGL2 context exposed 16 vertex attributes and both float extensions. WebGL2 supplies instanced drawing directly. The story caps its renderer pixel ratio at 1.25. It uses `FlightView` and the direct renderer. The legacy `Sky`, `Population.update` and bloom compositor are outside this entry point. The story creates its instanced panels and orbit position attributes synchronously. One animation callback schedules its successor, and worker ticks wait for a reply before sending another batch.

The module imports, HTML links, dynamic hardware and planet URLs, catalogue and textures resolved from the clone root. The `../collector/` runtime is local Three.js r187, with checked-in addons and Meshopt decoder. The `../../design/` links lead to checked-in documents. Comparing ignored paths in the working tree against the clone found no missing runtime asset. The Python server returned HTTP 200 and the following content types.

| Resource | Content-Type |
|---|---|
| `worker.mjs` | `text/javascript` |
| `assets/relay.glb` | `model/gltf-binary` |
| `data/parameters.json` | `application/json` |

## Changes

- The HTML requests the story entry under a versioned URL. The entry requests its compatible worker at `worker.mjs?story=1`. The preceding worker's bare cache key can no longer satisfy that request. The worker validates startup ordering and the page checks the snapshot shape before passing it to the renderer.
- The current chapter has a local still from the working exhibit while the worker starts. After the first valid snapshot and a successful draw, the live canvas takes over. If WebGL2 is unavailable or a chapter draw fails, visitors can continue through the illustrated guide. A worker failure after startup leaves the last valid state drawable. The live indicator requires a functioning worker and renderer.
- Each hardware placement starts with a small marker. A shared load replaces each marker after its scene is ready. A failed GLB keeps the marker. The star catalogue, textures and planet inset can fail independently. Shader link failures report the driver log.
- Visitors see “Some visuals are unavailable on this device”. The collapsed **For engineers** drawer and console retain the originating stack, including exceptions forwarded from inside the worker. A frame error affects the current chapter and the worker keeps advancing.

## Verification and limits

The clean-clone regression serves the literal local Git HEAD. With the fix uncommitted, that HEAD is still the original release. A separate fresh checkout received only the proposed `web/sim/` files to verify the candidate without any working-tree dependencies. The regression cases and suite results are recorded in [TESTS.md](TESTS.md).

A separate context-loss check used the WebGL loss extension after a live frame. The chapter still appeared, and restoring the context resumed the 3D scene with 271,494 rendered triangles.

The Mac hardware driver, macOS MIME database and Jason's original HTTP cache remain untested. The baseline console and exception stacks from intentional failures follow.

<details><summary>Browser diagnostics from the unmodified release</summary>

Chrome provided JavaScript stacks for script exceptions and console calls. Its HTTP 404 network entry has a URL and no JavaScript stack. The URLs below are relative to the loopback origin.

```text
THREE.WebGLRenderer: A WebGL context could not be created. Reason:  disabled by enterprise policy or commandline switch
    at error (/web/collector/vendor/three/runtime/three.core.js:6:7940)
    at ye (/web/collector/vendor/three/runtime/three.module.js:6:369032)
    at oe (/web/collector/vendor/three/runtime/three.module.js:6:363138)
    at WebGLRenderer (/web/collector/vendor/three/runtime/three.module.js:6:363659)
    at FlightView (/web/sim/flight-view.mjs:104:19)
    at open (/web/sim/main.mjs:39:14)

THREE.WebGLRenderer: A WebGL context could not be created. Reason:  disabled by enterprise policy or commandline switch
    at error (/web/collector/vendor/three/runtime/three.core.js:6:7940)
    at ye (/web/collector/vendor/three/runtime/three.module.js:6:369032)
    at oe (/web/collector/vendor/three/runtime/three.module.js:6:363138)
    at WebGLRenderer (/web/collector/vendor/three/runtime/three.module.js:6:363684)
    at FlightView (/web/sim/flight-view.mjs:104:19)
    at open (/web/sim/main.mjs:39:14)

THREE.WebGLRenderer: THREE.WebGLRenderer: Error creating WebGL context.
    at error (/web/collector/vendor/three/runtime/three.core.js:6:7940)
    at WebGLRenderer (/web/collector/vendor/three/runtime/three.module.js:6:364048)
    at FlightView (/web/sim/flight-view.mjs:104:19)
    at open (/web/sim/main.mjs:39:14)

Error: THREE.WebGLRenderer: Error creating WebGL context.
    at new WebGLRenderer (/web/collector/vendor/three/runtime/three.module.js:6:363802)
    at new FlightView (/web/sim/flight-view.mjs:104:19)
    at open (/web/sim/main.mjs:39:14)
    at (anonymous) (/web/sim/main.mjs:120:61)

HTTP 404 /web/sim/assets/collector.glb
HttpError: fetch for "/web/sim/assets/collector.glb" responded with 404: Not Found
    at /web/collector/vendor/three/runtime/three.core.js:6:317161

Uncaught TypeError: Cannot read properties of undefined (reading 'count')
    at self.onmessage (/web/sim/worker.mjs:35:53)
```

</details>
