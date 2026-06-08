# FUDOMON（虎度門）功能架構 / Widgets / 後台數據流

> Scope: single-repo research + implementation baseline for `ai-moive-studio` only.  This document records the FUDOMON director-console target, the widgets already present in this repo, and the backend data flow now expected by the ComfyUI adapter scaffold.

## 1. Product position

FUDOMON（虎度門）是 Project Adam 導演台產品的正式名稱；Project Adam 只保留為 legacy programme / repo context。FUDOMON is not a generic dashboard. It is an ultra-premium infinite creative canvas for automated film direction:

- LLM Co-Director: Octo.ai-style continuous suggestions, branch planning, and safe human-confirmed operations.
- LibTV-style graph canvas: text → image → video → audio nodes with data-flow links, not a page-by-page form wizard.
- Film production workflow: script breakdown, character three-view design, storyboard/keyframes, image generation, video generation, audio/TTS/BGM, export.
- Hybrid rendering: local i9 + ComfyUI is the default high-control GPU path; cloud/RunningHub/Celery providers remain fallback for concurrency.
- Visual system: strict premium monochrome, heavy Hong Kong/Tokyo tattoo linework, tiger/板霧 motifs, tactical techwear framing, no portraits/model stock photos.

## 2. Current repo surface inspected

Frontend files found in this repo:

- `frontend/src/views/canvas/CanvasEditor.vue`
- `frontend/src/components/canvas/CanvasWorkbenchLayout.vue`
- `frontend/src/components/canvas/KonvaCanvasStage.vue`
- `frontend/src/components/canvas/CanvasNodeCard.vue`
- `frontend/src/components/canvas/CanvasLinkCreateMenu.vue`
- `frontend/src/components/canvas/CanvasLinkDragOverlay.vue`
- `frontend/src/components/canvas/CanvasConnectionActions.vue`
- `frontend/src/components/canvas/CanvasTextStudio.vue`
- `frontend/src/components/canvas/CanvasImageStudio.vue`
- `frontend/src/components/canvas/CanvasVideoStudio.vue`
- `frontend/src/components/canvas/CanvasGeneratingOverlay.vue`
- `frontend/src/components/canvas/CanvasGenerationHistoryDrawer.vue`
- `frontend/src/components/canvas/assistant/CanvasAssistant.vue` and assistant subcomponents

Backend files found in this repo:

- `backend/src/api/v1/canvas.py`
- `backend/src/api/v1/canvas_assistant.py`
- `backend/src/api/schemas/canvas.py`
- `backend/src/api/schemas/canvas_assistant.py`
- `backend/src/models/canvas.py`
- `backend/src/services/canvas.py`
- `backend/src/tasks/canvas.py`
- `backend/src/assistant/*`

## 3. Core feature modules

### 3.1 Infinite creative canvas

- Pan/zoom large creative workspace.
- Double-click / contextual menu to add nodes.
- Node categories: Text, Image, Video, Audio, Script/Storyboard extension slots.
- Connections represent data flow and references; image/text mentions are resolved into generation payloads.
- Stage state must be serializable as graph JSON: document, items, connections, generation history.

### 3.2 Text / Script node

Purpose:
- Store script, prompt, scene beat, shot notes, or Co-Director output.
- Can generate text through LLM provider or be referenced by image/video nodes.

Existing backend path:
- POST `/api/v1/canvas-items/{item_id}/generate-text`
- Celery task `canvas.generate_text`
- Service method `CanvasGenerationService.process_text_generation`

Target FUDOMON behavior:
- Script breakdown into scenes/shots.
- Parallel alternative branches from the Co-Director.
- Inline prompt tokens and @node mentions remain first-class so downstream nodes can inherit context.

### 3.3 Image node

Purpose:
- Generate keyframes, character sheets, three-view designs, scene stills, storyboard frames, props, and reference packs.

Existing backend path:
- POST `/api/v1/canvas-items/{item_id}/generate-image`
- Celery task `canvas.generate_image`
- Service method `CanvasGenerationService.process_image_generation`

New adapter path:
- If `options.execution_target` / `compute_target` / `provider` is `local_comfyui`, `comfyui`, or `i9_comfyui`, the image generation path bypasses API-key provider lookup and routes to local ComfyUI through `ComfyUIAdapter`.
- Required: `options.workflow` or `options.comfyui_workflow` as ComfyUI prompt graph JSON.
- Optional: `options.base_url`, `options.prompt_node_ids`, `options.positive_prompt_node_ids`, `options.negative_prompt_node_ids`, `options.timeout_seconds`, `options.poll_interval_seconds`.

### 3.4 Video node

Purpose:
- Convert keyframes/reference images and script text into motion clips.

Existing backend path:
- POST `/api/v1/canvas-items/{item_id}/generate-video`
- Celery task `canvas.generate_video`
- Service method `CanvasGenerationService.process_video_generation`
- Current provider path uses VectorEngine/custom video-compatible API.

Target FUDOMON behavior:
- Accept image-node references as start/end keyframes.
- Auto-fill timeline metadata such as `duration_sec`, aspect ratio, camera move, lens, speed ramp, and scene order.
- Future adapter extension: ComfyUI video workflows and RunningHub remote worker dispatch use the same `execution_target` contract.

### 3.5 Audio node

Purpose:
- TTS dialogue, narration, BGM, SFX, music stems.

Current repo has audio APIs and BGM modules, but no canvas audio node model yet. FUDOMON target is to add `audio` to canvas item types after image/video adapter path stabilizes.

### 3.6 Co-Director Assistant

Purpose:
- Ongoing creative direction, workflow planning, confirmation-gated graph mutations, and progress explanation.

Existing files:
- `backend/src/api/v1/canvas_assistant.py`
- `backend/src/assistant/service.py`
- `backend/src/assistant/agent_factory.py`
- `backend/src/assistant/tools/canvas_tools.py`
- `backend/src/assistant/tools/generation_tools.py`
- `frontend/src/components/canvas/assistant/*`

Target behavior:
- Reads current canvas graph and generation states.
- Suggests next shots, missing references, continuity fixes, and alternate branches.
- Does not mutate destructive operations without confirmation.

## 4. Widget inventory

| Widget | Current file | Role | FUDOMON target |
|---|---|---|---|
| Canvas shell | `CanvasWorkbenchLayout.vue` | Overall canvas + side panels | Hidden edge-trigger left/right panels, premium production OS layout |
| Infinite stage | `KonvaCanvasStage.vue` | Pan/zoom/node/link surface | Low-opacity tattoo/tiger/板霧 background, 120fps-feeling kinetic smoothing |
| Node card | `CanvasNodeCard.vue` | Visual wrapper for graph nodes | Armor-case shell, 1px borders, L brackets, tactical stitching, progressive disclosure |
| Link menu | `CanvasLinkCreateMenu.vue` | Create connections | Fast text/image/video/audio data-flow linking |
| Link overlay | `CanvasLinkDragOverlay.vue` | Drag-to-connect feedback | Tattoo-style bezier curves with matte-white/amber pulse, no noisy dashed blinking |
| Connection actions | `CanvasConnectionActions.vue` | Edit/delete links | Inline data-flow inspection and reroute |
| Text Studio | `CanvasTextStudio.vue` | Text prompt/script editor | Script branch, prompt token, and Co-Director handoff surface |
| Image Studio | `CanvasImageStudio.vue` | Image prompt/generation UI | Local ComfyUI default target + model/workflow selector |
| Video Studio | `CanvasVideoStudio.vue` | Video prompt/generation UI | Keyframe-to-video with duration/camera metadata |
| Generating overlay | `CanvasGeneratingOverlay.vue` | Task progress | Queue/generating/completed/failed states unified with Celery + ComfyUI status |
| History drawer | `CanvasGenerationHistoryDrawer.vue` | Generation history | Compare takes and apply selected result to node/timeline |
| Assistant | `CanvasAssistant.vue` | AI chat/co-director | Continuous branch suggestions and confirmation cards |
| Timeline | to be added/expanded | Multi-track edit surface | Bottom non-linear A-roll/B-roll/audio timeline, auto-arrange by `duration_sec` |

## 5. Backend data model

Existing SQLAlchemy canvas model:

- `CanvasDocument`: owner/title/description.
- `CanvasItem`: item type, position, size, z-index, `content_json`, `generation_config_json`, last run status/error/output.
- `CanvasConnection`: source item/handle → target item/handle.
- `CanvasItemGeneration`: generation type, request payload, result payload, status/error.

Current enum coverage:
- Item types: `text`, `image`, `video`.
- Run states: `idle`, `pending`, `processing`, `completed`, `failed`.
- Generation types: `text`, `image`, `video`.

FUDOMON extension queue:
- Add `audio` item/generation type.
- Add optional timeline metadata under node content: `duration_sec`, `track`, `scene_id`, `shot_id`, `take_id`, `in_frame`, `out_frame`, `fps`.
- Add adapter metadata in generation result payload: `execution_target`, `comfyui_prompt_id`, `worker_id`, `model_bundle`, `seed`, `workflow_hash`.

## 6. Request / event flow

### 6.1 Canvas CRUD

1. Frontend loads `/canvas-documents/{document_id}?mode=lite` for stage snapshot.
2. User drags/adds/edits nodes.
3. Frontend sends graph changes through canvas document/item/connection APIs.
4. Backend stores graph in `canvas_documents`, `canvas_items`, `canvas_connections`.

### 6.2 Text generation

1. User triggers text generation from text node.
2. Backend normalizes prompt tokens and resolved mentions.
3. `CanvasItemGeneration` is created as `pending`.
4. Celery dispatches `canvas.generate_text`.
5. Service uses configured LLM provider and writes result text to generation + node output.
6. SSE `/generate-text/stream` can stream deltas or status events.

### 6.3 Image generation through local ComfyUI

1. User triggers image generation with:
   - `options.execution_target = local_comfyui`
   - `options.workflow = <ComfyUI prompt graph>`
2. Backend normalizes request without requiring `api_key_id`.
3. `canvas.generate_image` Celery task runs.
4. `CanvasGenerationService` detects local ComfyUI options.
5. `ComfyUIAdapter`:
   - validates localhost ComfyUI URL by default,
   - injects prompt into configured prompt nodes or `{prompt}` placeholders,
   - POSTs graph to `/prompt`,
   - polls `/history/{prompt_id}`,
   - downloads output image through `/view`.
6. Backend uploads first output image into storage and writes:
   - `execution_target = local_comfyui`
   - `comfyui_prompt_id`
   - `result_image_object_key`
7. Frontend receives generation status through the existing status/SSE mechanism and renders result URL after media field resolution.

### 6.4 Cloud / provider generation

If `execution_target` is not local ComfyUI, image generation keeps the existing provider flow:

- Resolve `api_key_id`.
- Build provider through `ProviderFactory`.
- Generate image via provider SDK.
- Store remote/base64 result to object storage.

### 6.5 Video generation

Existing VectorEngine/custom path remains active. FUDOMON should reuse the same dispatch shape for future local ComfyUI video workflow support:

- `options.execution_target = local_comfyui_video` or `runninghub` later.
- `options.reference_image_urls` / `reference_image_object_keys` from linked image nodes.
- `options.duration_sec`, `fps`, `camera_motion`, `aspect_ratio` for timeline auto-layout.

## 7. Local i9 / ComfyUI adapter contract

New backend file:

- `backend/src/services/comfyui_adapter.py`

Safety and routing rules:

- Default base URL is `http://127.0.0.1:8188`.
- Remote ComfyUI URLs are rejected unless caller explicitly sets `allow_remote_comfyui`.
- No API keys or credentials are embedded.
- Workflow JSON is supplied by caller/config; backend does not import GPL/AGPL workflow code.
- Output files go through existing storage client so frontend continues using the same presigned URL resolution.

Minimal request shape:

```json
{
  "prompt_plain_text": "high-end monochrome tiger tattoo keyframe, 16:9",
  "options": {
    "execution_target": "local_comfyui",
    "workflow": { "...": "ComfyUI prompt graph" },
    "prompt_node_ids": ["6"],
    "timeout_seconds": 1800
  }
}
```

## 8. Visual system rules

- Palette: `#000000`, `#FFFFFF`, `#1C1C1E`, `#8E8E93`; matte-white emissive feedback only.
- No colored neon UI. Avoid generic cyberpunk clutter.
- Use tattoo vector texture as low-opacity material, not wallpaper.
- Use tiger / 板霧 / street-sign geometry as border, divider, node-handle, and background language.
- UI copy should say FUDOMON（虎度門） / 導演台; Project Adam only appears as legacy or programme context.

## 9. P0 implementation checkpoints

1. Keep `KonvaCanvasStage.vue`, `CanvasNodeCard.vue`, and `CanvasAssistant.vue` as the primary frontend integration points.
2. Wire Image Studio target selector to `local_comfyui` and workflow selection.
3. Show ComfyUI queue/generation state in existing `CanvasGeneratingOverlay.vue`.
4. Add timeline metadata fields to video nodes before building full editor.
5. Keep every destructive assistant action confirmation-gated.
6. Every UI change still requires screenshot evidence before QA.

## 10. Verification commands used for this baseline

- `curl http://127.0.0.1:8188/system_stats` confirmed local ComfyUI is up and sees RTX 3090.
- Backend unit tests should include `backend/tests/unit/test_comfyui_adapter.py`.
- Python syntax should be checked with `python -m py_compile` for changed backend files.
