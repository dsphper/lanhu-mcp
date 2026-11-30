"""Design identity: image_id outranks names; duplicate names are not the first hit."""

import pytest

import lanhu_mcp_server as server
from lanhu_mcp_server import _latest_version_json, _resolve_target_designs


def _board(design_id, name, index):
    return {"id": design_id, "name": name, "index": index}


HOME_A = _board("id-a", "首页", 1)
HOME_B = _board("id-b", "首页", 2)
LOGIN = _board("id-c", "登录页", 3)
BOARDS = [HOME_A, HOME_B, LOGIN]


def test_image_id_wins_over_conflicting_name():
    result = _resolve_target_designs(BOARDS, names="首页", image_id="id-c")
    assert result["status"] == "ok"
    assert result["designs"] == [LOGIN]
    assert "image_id" in result["warning"]
    assert "首页" in result["warning"]


def test_image_id_alone_selects_the_linked_board():
    result = _resolve_target_designs(BOARDS, names=None, image_id="id-b")
    assert result["status"] == "ok"
    assert result["designs"] == [HOME_B]
    assert "warning" not in result


def test_matching_name_and_image_id_has_no_warning():
    result = _resolve_target_designs(BOARDS, names="登录页", image_id="id-c")
    assert result["status"] == "ok"
    assert result["designs"] == [LOGIN]
    assert "warning" not in result


def test_duplicate_name_is_ambiguous_without_image_id():
    result = _resolve_target_designs(BOARDS, names="首页")
    assert result["status"] == "ambiguous"
    assert [item["id"] for item in result["candidates"]] == ["id-a", "id-b"]


def test_unique_index_still_selects_one_duplicate_name():
    result = _resolve_target_designs(BOARDS, names="2")
    assert result["status"] == "ok"
    assert result["designs"] == [HOME_B]


def test_unique_substring_allowed_when_requested():
    result = _resolve_target_designs(BOARDS, names="登录", allow_substring=True)
    assert result["status"] == "ok"
    assert result["designs"] == [LOGIN]


def test_ambiguous_substring_is_not_the_first_hit():
    result = _resolve_target_designs(BOARDS, names="页", allow_substring=True)
    assert result["status"] == "ambiguous"
    assert len(result["candidates"]) == 3


def test_all_returns_every_board():
    result = _resolve_target_designs(BOARDS, names="all", allow_all=True)
    assert result["designs"] == BOARDS


def test_missing_json_url_is_a_clear_error():
    with pytest.raises(ValueError, match="json_url"):
        _latest_version_json({"versions": [{"version_info": "v1"}]})


def test_empty_versions_is_a_clear_error():
    with pytest.raises(ValueError, match="version data is missing"):
        _latest_version_json({"versions": []})


STAGE_URL = "https://lanhuapp.com/web/#/item/project/stage?pid=proj-1&tid=team-1"
DETAIL_URL = (
    "https://lanhuapp.com/web/#/item/project/detailDetach"
    "?pid=proj-1&image_id=id-c&tid=team-1"
)


@pytest.mark.asyncio
async def test_slices_tool_image_id_wins_and_duplicate_name_is_ambiguous(monkeypatch):
    async def fake_list(extractor, url, include_sector_paths=False):
        return {
            "status": "success",
            "designs": [
                {"id": "id-a", "name": "首页", "index": 1},
                {"id": "id-b", "name": "首页", "index": 2},
                {"id": "id-c", "name": "登录页", "index": 3},
            ],
        }

    async def fake_slices(self, image_id, team_id=None, project_id=None, include_metadata=True, kind="exported_asset"):
        return {"design_id": image_id, "total_slices": 0, "slices": [], "kind": kind}

    class DummyStore:
        def __init__(self, project_id):
            pass

        def record_collaborator(self, *args, **kwargs):
            return None

    monkeypatch.setattr(server, "_get_designs_internal", fake_list)
    monkeypatch.setattr(server.LanhuExtractor, "get_design_slices_info", fake_slices)
    monkeypatch.setattr(server, "MessageStore", DummyStore)

    tool = getattr(server.lanhu_get_design_slices, "fn", server.lanhu_get_design_slices)
    won = await tool(url=DETAIL_URL, design_name="首页")
    assert won["status"] == "success"
    assert won["design_id"] == "id-c"
    assert "ignored name" in won["warning"]

    ambiguous = await tool(url=STAGE_URL, design_name="首页")
    assert ambiguous["status"] == "ambiguous"
    assert [item["id"] for item in ambiguous["candidates"]] == ["id-a", "id-b"]
