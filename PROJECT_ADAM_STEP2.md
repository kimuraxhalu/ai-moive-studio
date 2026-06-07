# Project Adam Director Pro — Step 2 UI Reskin

This fork is based on `869413421/ai-moive-studio` / AICON and keeps the original Apache-2.0 product base.

## Step 2 scope

- Fork/base: Vue 3 + Vite + Element Plus frontend remains intact.
- Added `frontend/src/views/DirectorPro.vue` as the visible Project Adam Director Pro shell.
- Added `frontend/src/constants/projectAdamDirectorPro.js` with UI-only schema v2 / asset library / ComfyUI error-parser placeholder data.
- Root route now opens `/director-pro` for review without requiring backend login.
- Sidebar branding and primary navigation are reskinned to Project Adam naming.
- This is UI-only: no ComfyUI, Firebase, worker, queue, credential, or backend integration work was added.

## Clean-room notes

- No GPL/AGPL source, CSS, assets, bundles, or design-token files were copied.
- TapNow / infinite-canvas remain reference-only inputs for product direction.
- Integration tasks must be done in a later branch after this UI reskin is reviewed.

## Local verification

```bash
cd frontend
npm run build
npm run dev -- --host 127.0.0.1 --port 3002
npm run smoke:director-pro
# open http://127.0.0.1:3002/director-pro
```
