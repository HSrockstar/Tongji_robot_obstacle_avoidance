from fastapi.testclient import TestClient

from backend.default_map import get_default_map_config
from backend.main import app


client = TestClient(app)


def test_get_default_map():
    response = client.get("/api/map")

    assert response.status_code == 200
    data = response.json()
    assert data["rows"] == 10
    assert data["cols"] == 10
    assert data["start"] == [2, 4]
    assert data["goal"] == [4, 8]
    assert "grid" in data


def test_post_search_with_valid_bfs_request():
    payload = get_default_map_config() | {"algorithm": "bfs"}

    response = client.post("/api/search", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["algorithm"] == "bfs"
    assert data["path"][0] == payload["start"]
    assert data["path"][-1] == payload["goal"]


def test_post_search_rejects_invalid_algorithm():
    payload = get_default_map_config() | {"algorithm": "dfs"}

    response = client.post("/api/search", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "不支持的算法类型，仅支持 bfs 和 astar。"


def test_post_search_rejects_out_of_bounds_coordinate():
    payload = get_default_map_config() | {"algorithm": "astar", "goal": [10, 10]}

    response = client.post("/api/search", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "起点或终点超出地图范围。"


def test_post_search_rejects_same_start_and_goal():
    payload = get_default_map_config() | {"algorithm": "astar", "goal": [2, 4]}

    response = client.post("/api/search", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "起点和终点不能重合。"
