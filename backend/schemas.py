"""FastAPI 请求与响应模型。"""

from __future__ import annotations

from pydantic import BaseModel, Field


class MapResponse(BaseModel):
    rows: int
    cols: int
    start: list[int]
    goal: list[int]
    obstacles: list[list[int]]
    grid: list[list[int]]


class SearchRequest(BaseModel):
    algorithm: str = Field(..., description="算法名称，目前支持 bfs 和 astar")
    rows: int
    cols: int
    start: list[int]
    goal: list[int]
    obstacles: list[list[int]]


class SearchMetrics(BaseModel):
    path_length: int
    visited_count: int
    runtime: float


class SearchResponse(BaseModel):
    success: bool
    algorithm: str
    message: str
    path: list[list[int]]
    visited_order: list[list[int]]
    metrics: SearchMetrics
