"""FastAPI 请求与响应模型。"""

from __future__ import annotations

from pydantic import BaseModel, Field


class SceneSummary(BaseModel):
    id: str
    name: str
    description: str
    rows: int
    cols: int


class MapResponse(BaseModel):
    rows: int
    cols: int
    start: list[int]
    goal: list[int]
    obstacles: list[list[int]]
    grid: list[list[int]]


class SearchRequest(BaseModel):
    algorithm: str = Field(
        ...,
        description="算法名称，目前支持 bfs、dijkstra、astar、astar_apf 和 q_learning",
    )
    rows: int
    cols: int
    start: list[int]
    goal: list[int]
    obstacles: list[list[int]]


class SearchMetrics(BaseModel):
    path_length: int
    visited_count: int
    runtime: float


class SearchNodeDetail(BaseModel):
    parent: list[int] | None = None
    f_score: int | None = None
    cost: int | None = None


class TrainingSummary(BaseModel):
    episodes: int
    success_episodes: int
    success_rate: float
    final_return: float
    best_return: float
    epsilon_final: float


class SearchResponse(BaseModel):
    success: bool
    algorithm: str
    message: str
    path: list[list[int]]
    visited_order: list[list[int]]
    node_details: dict[str, SearchNodeDetail]
    metrics: SearchMetrics
    training_summary: TrainingSummary | None = None
