# Third-party notes

## Base

- `ai-moive-studio` / AICON fork, Apache-2.0 according to root `LICENSE` and README.
- Upstream inspected at commit `28b011b` before Project Adam Step 2 UI reskin work.

## Project Adam changes in this branch

- UI-only Project Adam Director Pro reskin.
- No backend adapter, worker, queue, Firebase, ComfyUI, credentials, or deployment integration.

## Reference-only materials

- TapNow-style premium creator UI: design direction only; no GPL code/CSS/assets copied.
- Infinite-canvas products: behavior direction only; no AGPL code/CSS/assets copied.

## Hard guardrails

- Do not import GPL/AGPL source, bundles, static assets, CSS, or token files into this Apache base.
- Do not add external reference repos as submodules or merge unrelated history.
- Keep future integration work in a separate branch after UI reskin review.
