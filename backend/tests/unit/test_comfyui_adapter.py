import base64

import httpx
import pytest

from src.core.exceptions import BusinessLogicError
from src.services.comfyui_adapter import ComfyUIAdapter


def _mock_transport() -> httpx.MockTransport:
    image_bytes = b"\x89PNG\r\n\x1a\nmock-image"

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/system_stats":
            return httpx.Response(200, json={"devices": [{"name": "RTX 3090"}]})
        if request.url.path == "/prompt":
            payload = request.read()
            assert b"fudomon tiger frame" in payload
            return httpx.Response(200, json={"prompt_id": "prompt-1"})
        if request.url.path == "/history/prompt-1":
            return httpx.Response(
                200,
                json={
                    "prompt-1": {
                        "outputs": {
                            "9": {
                                "images": [
                                    {
                                        "filename": "ComfyUI_00001_.png",
                                        "subfolder": "",
                                        "type": "output",
                                    }
                                ]
                            }
                        }
                    }
                },
            )
        if request.url.path == "/view":
            return httpx.Response(200, content=image_bytes, headers={"content-type": "image/png"})
        return httpx.Response(404)

    return httpx.MockTransport(handler)


@pytest.mark.asyncio
async def test_comfyui_adapter_replaces_prompt_and_collects_images() -> None:
    workflow = {
        "6": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": "{prompt}"},
            "_meta": {"title": "Positive Prompt"},
        },
        "7": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": "negative, low quality"},
            "_meta": {"title": "Negative Prompt"},
        },
    }
    adapter = ComfyUIAdapter(transport=_mock_transport())

    result = await adapter.generate_image(
        prompt="fudomon tiger frame",
        workflow=workflow,
        client_id="test-client",
        poll_interval_seconds=0,
        timeout_seconds=1,
    )

    assert result.prompt_id == "prompt-1"
    assert result.images[0].filename == "ComfyUI_00001_.png"
    assert result.images[0].content_type == "image/png"
    assert result.images[0].data.startswith(base64.b64decode("iVBORw0KGgo="))
    assert workflow["6"]["inputs"]["text"] == "{prompt}"


@pytest.mark.asyncio
async def test_comfyui_adapter_reports_system_stats() -> None:
    adapter = ComfyUIAdapter(transport=_mock_transport())

    stats = await adapter.system_stats()

    assert stats["devices"][0]["name"] == "RTX 3090"


def test_comfyui_adapter_rejects_remote_base_url_by_default() -> None:
    with pytest.raises(BusinessLogicError):
        ComfyUIAdapter(base_url="https://gpu.example.com")
