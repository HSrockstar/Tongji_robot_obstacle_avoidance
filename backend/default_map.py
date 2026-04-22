"""默认演示地图配置。"""

from __future__ import annotations

from typing import TypedDict


CoordinateList = list[int]
CoordinateLists = list[CoordinateList]


class MapConfig(TypedDict):
    rows: int
    cols: int
    start: CoordinateList
    goal: CoordinateList
    obstacles: CoordinateLists


def build_default_obstacles() -> CoordinateLists:
    """生成与实验示意图接近的 U 型障碍。"""
    obstacle_set: set[tuple[int, int]] = set()

    for col in range(1, 6):
        obstacle_set.add((1, col))

    for row in range(1, 4):
        obstacle_set.add((row, 1))

    for row in range(1, 8):
        obstacle_set.add((row, 5))

    for col in range(1, 6):
        obstacle_set.add((7, col))

    return [[row, col] for row, col in sorted(obstacle_set)]


def get_default_map_config() -> MapConfig:
    """返回默认演示地图参数。"""
    return {
        "rows": 10,
        "cols": 10,
        "start": [2, 4],
        "goal": [4, 8],
        "obstacles": build_default_obstacles(),
    }
