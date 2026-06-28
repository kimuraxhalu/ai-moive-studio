import asyncio
import copy
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional
from urllib.parse import urlencode, urlparse

import httpx

from src.core.exceptions import BusinessLogicError
from src.core.logging import get_logger

logger = get_logger(__name__)

LOCAL_COMFYUI_BASE_URL = "http://127.0.0.1:8188"
LOCALHOST_NAMES = {"127.0.0.1", "localhost", "::1"}


@dataclass(frozen=True)
class ComfyUIImageAsset:
    filename: str
    subfolder: str
    type: str
    data: bytes
    content_type: str


@dataclass(frozen=True)
class ComfyUIGenerationResult:
    prompt_id: str
    client_id: str
    history: Dict[str, Any]
    images: List[ComfyUIImageAsset]


class ComfyUIAdapter:
    """Credential-free adapter for local i9 ComfyUI HTTP API.

    The adapter deliberately accepts a caller-provided ComfyUI workflow JSON rather
    than embedding third-party workflow code in the backend. FUDOMON canvas image
    nodes can route to this adapter by passing ``options.execution_target`` as
    ``local_comfyui`` and ``options.workflow`` as a ComfyUI prompt graph.
    """

    def __init__(
        self,
        base_url: str = LOCAL_COMFYUI_BASE_URL,
        *,
        timeout_seconds: float = 60.0,
        allow_remote: bool = False,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ) -> None:
        self.base_url = self._normalize_base_url(base_url, allow_remote=allow_remote)
        self.timeout = httpx.Timeout(timeout_seconds, connect=10.0)
        self._transport = transport

    @staticmethod
    def _normalize_base_url(base_url: str, *, allow_remote: bool) -> str:
        candidate = str(base_url or LOCAL_COMFYUI_BASE_URL).strip().rstrip("/")
        parsed = urlparse(candidate)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise BusinessLogicError("ComfyUI base_url 必須是完整 http(s) URL")
        host = (parsed.hostname or "").lower()
        if not allow_remote and host not in LOCALHOST_NAMES:
            raise BusinessLogicError("ComfyUI adapter 預設只允許連接本機 i9/localhost")
        return candidate

    async def system_stats(self) -> Dict[str, Any]:
        async with self._client() as client:
            response = await client.get("/system_stats")
            response.raise_for_status()
            return response.json()

    async def queue_prompt(
        self,
        workflow: Dict[str, Any],
        *,
        client_id: Optional[str] = None,
        extra_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if not isinstance(workflow, dict) or not workflow:
            raise BusinessLogicError("ComfyUI workflow 必須是非空 JSON object")
        payload: Dict[str, Any] = {
            "prompt": workflow,
            "client_id": client_id or "fudomon-i9-adapter",
        }
        if extra_data:
            payload["extra_data"] = extra_data
        async with self._client() as client:
            response = await client.post("/prompt", json=payload)
            response.raise_for_status()
            return response.json()

    async def get_history(self, prompt_id: str) -> Dict[str, Any]:
        async with self._client() as client:
            response = await client.get(f"/history/{prompt_id}")
            response.raise_for_status()
            return response.json()

    async def wait_for_history(
        self,
        prompt_id: str,
        *,
        poll_interval_seconds: float = 1.0,
        timeout_seconds: float = 1800.0,
    ) -> Dict[str, Any]:
        elapsed = 0.0
        while elapsed <= timeout_seconds:
            history = await self.get_history(prompt_id)
            prompt_history = self._extract_prompt_history(history, prompt_id)
            if prompt_history and prompt_history.get("outputs"):
                return history
            await asyncio.sleep(poll_interval_seconds)
            elapsed += poll_interval_seconds
        raise BusinessLogicError("ComfyUI generation timeout")

    async def get_image(
        self,
        *,
        filename: str,
        subfolder: str = "",
        image_type: str = "output",
    ) -> ComfyUIImageAsset:
        query = urlencode({"filename": filename, "subfolder": subfolder, "type": image_type})
        async with self._client() as client:
            response = await client.get(f"/view?{query}")
            response.raise_for_status()
            return ComfyUIImageAsset(
                filename=filename,
                subfolder=subfolder,
                type=image_type,
                data=response.content,
                content_type=response.headers.get("content-type", "image/png"),
            )

    async def collect_output_images(self, history: Dict[str, Any], prompt_id: str) -> List[ComfyUIImageAsset]:
        prompt_history = self._extract_prompt_history(history, prompt_id)
        outputs = prompt_history.get("outputs") if isinstance(prompt_history, dict) else {}
        images: List[ComfyUIImageAsset] = []
        for image_ref in self._iter_image_refs(outputs):
            images.append(
                await self.get_image(
                    filename=str(image_ref.get("filename") or ""),
                    subfolder=str(image_ref.get("subfolder") or ""),
                    image_type=str(image_ref.get("type") or "output"),
                )
            )
        return images

    async def generate_image(
        self,
        *,
        prompt: str,
        workflow: Dict[str, Any],
        client_id: str = "fudomon-i9-adapter",
        positive_prompt_node_ids: Optional[Iterable[str]] = None,
        negative_prompt_node_ids: Optional[Iterable[str]] = None,
        poll_interval_seconds: float = 1.0,
        timeout_seconds: float = 1800.0,
    ) -> ComfyUIGenerationResult:
        prepared_workflow = self.apply_prompt_to_workflow(
            workflow,
            prompt,
            positive_prompt_node_ids=positive_prompt_node_ids,
            negative_prompt_node_ids=negative_prompt_node_ids,
        )
        queue_response = await self.queue_prompt(prepared_workflow, client_id=client_id)
        prompt_id = str(queue_response.get("prompt_id") or "").strip()
        if not prompt_id:
            raise BusinessLogicError("ComfyUI /prompt 未返回 prompt_id")
        history = await self.wait_for_history(
            prompt_id,
            poll_interval_seconds=poll_interval_seconds,
            timeout_seconds=timeout_seconds,
        )
        images = await self.collect_output_images(history, prompt_id)
        if not images:
            raise BusinessLogicError("ComfyUI history 未包含 output images")
        return ComfyUIGenerationResult(
            prompt_id=prompt_id,
            client_id=client_id,
            history=history,
            images=images,
        )

    def apply_prompt_to_workflow(
        self,
        workflow: Dict[str, Any],
        prompt: str,
        *,
        positive_prompt_node_ids: Optional[Iterable[str]] = None,
        negative_prompt_node_ids: Optional[Iterable[str]] = None,
    ) -> Dict[str, Any]:
        prepared = copy.deepcopy(workflow)
        positive_ids = {str(node_id) for node_id in positive_prompt_node_ids or []}
        negative_ids = {str(node_id) for node_id in negative_prompt_node_ids or []}
        self._replace_prompt_placeholders(prepared, prompt)

        if positive_ids:
            for node_id in positive_ids:
                node = prepared.get(node_id)
                if isinstance(node, dict):
                    node.setdefault("inputs", {})["text"] = prompt
            return prepared

        for node_id, node in prepared.items():
            if not isinstance(node, dict) or str(node_id) in negative_ids:
                continue
            inputs = node.get("inputs")
            if not isinstance(inputs, dict) or "text" not in inputs:
                continue
            title = str((node.get("_meta") or {}).get("title") or "").lower()
            class_type = str(node.get("class_type") or "").lower()
            existing = str(inputs.get("text") or "").lower()
            if "negative" in title or "negative" in existing:
                continue
            if "cliptextencode" in class_type or "prompt" in title or inputs.get("text") == "":
                inputs["text"] = prompt
                break
        return prepared

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            transport=self._transport,
        )

    def _extract_prompt_history(self, history: Dict[str, Any], prompt_id: str) -> Dict[str, Any]:
        if not isinstance(history, dict):
            return {}
        if prompt_id in history and isinstance(history[prompt_id], dict):
            return history[prompt_id]
        if history.get("prompt_id") == prompt_id:
            return history
        if "outputs" in history:
            return history
        return {}

    def _iter_image_refs(self, outputs: Any):
        if not isinstance(outputs, dict):
            return
        for output in outputs.values():
            if not isinstance(output, dict):
                continue
            for image in output.get("images") or []:
                if isinstance(image, dict) and image.get("filename"):
                    yield image

    def _replace_prompt_placeholders(self, value: Any, prompt: str) -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                if isinstance(child, str):
                    value[key] = child.replace("{{prompt}}", prompt).replace("{prompt}", prompt)
                else:
                    self._replace_prompt_placeholders(child, prompt)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                if isinstance(child, str):
                    value[index] = child.replace("{{prompt}}", prompt).replace("{prompt}", prompt)
                else:
                    self._replace_prompt_placeholders(child, prompt)
