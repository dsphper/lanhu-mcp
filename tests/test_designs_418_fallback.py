"""Sketch/imported projects return HTTP 418 from /api/project/images (#116)."""

import httpx
import pytest

import lanhu_mcp_server as server

DETAIL_URL = (
    "https://lanhuapp.com/web/#/item/project/detailDetach"
    "?pid=proj-1&image_id=img-1&tid=team-1"
)
STAGE_URL = "https://lanhuapp.com/web/#/item/project/stage?pid=proj-1&tid=team-1"


def _extractor(handler):
    extractor = server.LanhuExtractor.__new__(server.LanhuExtractor)
    extractor.client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return extractor


@pytest.mark.asyncio
async def test_list_418_with_image_id_falls_back_to_single_image():
    async def handle(request):
        path = request.url.path
        if path.endswith("project_sectors"):
            return httpx.Response(200, json={"code": "00000", "data": {"sectors": []}})
        if path.endswith("/images"):
            return httpx.Response(418, json={"msg": "must not leak"})
        if path.endswith("/image"):
            assert request.url.params.get("image_id") == "img-1"
            return httpx.Response(
                200,
                json={
                    "code": "00000",
                    "result": {
                        "name": "Imported board",
                        "width": 375,
                        "height": 812,
                        "url": "https://example.invalid/preview.png",
                    },
                },
            )
        raise AssertionError(path)

    extractor = _extractor(handle)
    try:
        result = await server._get_designs_internal(extractor, DETAIL_URL)
    finally:
        await extractor.client.aclose()

    assert result["status"] == "success"
    assert result["list_api_bypassed"] is True
    assert result["designs"][0]["id"] == "img-1"
    assert result["designs"][0]["name"] == "Imported board"
    assert "must not leak" not in str(result)


@pytest.mark.asyncio
async def test_list_418_without_image_id_explains_how_to_retry():
    async def handle(request):
        if request.url.path.endswith("project_sectors"):
            return httpx.Response(200, json={"code": "00000", "data": {"sectors": []}})
        if request.url.path.endswith("/images"):
            return httpx.Response(418, json={"msg": "private"})
        raise AssertionError(request.url.path)

    extractor = _extractor(handle)
    try:
        result = await server._get_designs_internal(extractor, STAGE_URL)
    finally:
        await extractor.client.aclose()

    assert result["status"] == "error"
    assert "418" in result["message"]
    assert "image_id" in result["message"]
    assert "private" not in result["message"]


@pytest.mark.asyncio
async def test_slices_tool_skips_list_when_detail_url_and_list_fails(monkeypatch):
    async def fake_list(extractor, url, include_sector_paths=False):
        return {"status": "error", "message": "HTTP 418 from design list API"}

    async def fake_slices(self, image_id, team_id=None, project_id=None, include_metadata=True, kind="exported_asset"):
        return {
            "design_id": image_id,
            "design_name": "Imported board",
            "total_slices": 0,
            "slices": [],
        }

    class DummyStore:
        def __init__(self, project_id):
            pass

        def record_collaborator(self, *args, **kwargs):
            return None

    monkeypatch.setattr(server, "_get_designs_internal", fake_list)
    monkeypatch.setattr(server.LanhuExtractor, "get_design_slices_info", fake_slices)
    monkeypatch.setattr(server, "MessageStore", DummyStore)

    tool = getattr(server.lanhu_get_design_slices, "fn", server.lanhu_get_design_slices)
    result = await tool(url=DETAIL_URL, design_name="Imported board")
    assert result["status"] == "success"
    assert result["design_id"] == "img-1"
    assert result["ai_workflow_guide"]["list_api_bypassed"] is True
