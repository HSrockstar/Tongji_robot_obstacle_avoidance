"""FastAPI 后端入口。"""

from __future__ import annotations

from collections.abc import Callable

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.algorithms.astar import astar_search
from backend.algorithms.bfs import bfs_search
from backend.algorithms.common import SearchResult, coordinates_to_lists
from backend.default_map import get_default_map_config
from backend.grid_map import GridMap
from backend.schemas import MapResponse, SearchMetrics, SearchRequest, SearchResponse


AlgorithmHandler = Callable[[GridMap], SearchResult]


app = FastAPI(title="机器人避障寻径演示 API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALGORITHMS: dict[str, AlgorithmHandler] = {
    "bfs": bfs_search,
    "astar": astar_search,
}


def create_grid_map(
    rows: int,
    cols: int,
    obstacles: list[list[int]],
    start: list[int],
    goal: list[int],
) -> GridMap:
    """创建并校验栅格地图。"""
    try:
        return GridMap(
            rows=rows,
            cols=cols,
            obstacles_input=obstacles,
            start_input=start,
            goal_input=goal,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def build_search_response(
    algorithm: str,
    result: SearchResult,
) -> SearchResponse:
    """统一组装搜索接口响应。"""
    return SearchResponse(
        success=result.success,
        algorithm=algorithm,
        message=result.message,
        path=coordinates_to_lists(result.path),
        visited_order=coordinates_to_lists(result.visited_order),
        metrics=SearchMetrics(**result.metrics),
    )


@app.get("/api/map", response_model=MapResponse)
def get_default_map() -> MapResponse:
    """返回默认地图。"""
    config = get_default_map_config()
    grid_map = create_grid_map(
        rows=config["rows"],
        cols=config["cols"],
        obstacles=config["obstacles"],
        start=config["start"],
        goal=config["goal"],
    )

    return MapResponse(
        rows=grid_map.rows,
        cols=grid_map.cols,
        start=config["start"],
        goal=config["goal"],
        obstacles=grid_map.obstacle_lists(),
        grid=grid_map.to_grid(),
    )


@app.post("/api/search", response_model=SearchResponse)
def run_search(request: SearchRequest) -> SearchResponse:
    """运行指定搜索算法。"""
    algorithm = request.algorithm.lower()
    handler = ALGORITHMS.get(algorithm)

    if handler is None:
        raise HTTPException(status_code=400, detail="不支持的算法类型，仅支持 bfs 和 astar。")

    grid_map = create_grid_map(
        rows=request.rows,
        cols=request.cols,
        obstacles=request.obstacles,
        start=request.start,
        goal=request.goal,
    )
    result = handler(grid_map)
    return build_search_response(algorithm, result)
