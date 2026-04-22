"""搜索算法公共函数。"""

from __future__ import annotations

from dataclasses import dataclass

from backend.grid_map import Coordinate, to_coordinate_list


@dataclass
class SearchResult:
    success: bool
    path: list[Coordinate]
    visited_order: list[Coordinate]
    metrics: dict[str, int | float]
    message: str


def reconstruct_path(
    parent: dict[Coordinate, Coordinate],
    start: Coordinate,
    goal: Coordinate,
) -> list[Coordinate]:
    """根据父节点映射回溯路径。"""
    if goal == start:
        return [start]

    if goal not in parent:
        return []

    path = [goal]
    current = goal

    while current != start:
        current = parent[current]
        path.append(current)

    path.reverse()
    return path


def manhattan_distance(current: Coordinate, goal: Coordinate) -> int:
    """计算曼哈顿距离。"""
    return abs(current[0] - goal[0]) + abs(current[1] - goal[1])


def build_metrics(
    path: list[Coordinate],
    visited_order: list[Coordinate],
    runtime: float,
) -> dict[str, int | float]:
    """统一构造指标信息。"""
    return {
        "path_length": max(len(path) - 1, 0),
        "visited_count": len(visited_order),
        "runtime": runtime,
    }


def coordinates_to_lists(points: list[Coordinate]) -> list[list[int]]:
    """将内部路径坐标转换为接口输出格式。"""
    return [to_coordinate_list(point) for point in points]
