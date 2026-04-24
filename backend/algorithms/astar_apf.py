"""A* 与人工势场结合法。"""

from __future__ import annotations

import heapq
from time import perf_counter

from backend.algorithms.common import (
    NodeTraceDetail,
    SearchResult,
    build_metrics,
    manhattan_distance,
    reconstruct_path,
)
from backend.grid_map import Coordinate, GridMap


ATTRACTIVE_WEIGHT = 1.0
REPULSIVE_WEIGHT = 4.0
REPULSIVE_RANGE = 3


def calculate_potential(position: Coordinate, grid_map: GridMap) -> float:
    """计算当前位置的人工势场值。"""
    attractive = ATTRACTIVE_WEIGHT * manhattan_distance(position, grid_map.goal)
    repulsive = 0.0

    for obstacle in grid_map.obstacles:
        distance = manhattan_distance(position, obstacle)
        if distance == 0 or distance > REPULSIVE_RANGE:
            continue

        repulsive += REPULSIVE_WEIGHT * (
            1 / distance - 1 / REPULSIVE_RANGE
        ) ** 2

    return attractive + repulsive


def astar_apf_search(grid_map: GridMap) -> SearchResult:
    """使用 A* 主排序和人工势场次排序搜索路径。"""
    start_time = perf_counter()

    open_heap: list[tuple[int, float, int, int, Coordinate]] = []
    order = 0
    start_h = manhattan_distance(grid_map.start, grid_map.goal)
    heapq.heappush(
        open_heap,
        (
            start_h,
            calculate_potential(grid_map.start, grid_map),
            start_h,
            order,
            grid_map.start,
        ),
    )

    parent: dict[Coordinate, Coordinate] = {}
    g_score = {grid_map.start: 0}
    node_details = {grid_map.start: NodeTraceDetail(f_score=start_h)}
    closed: set[Coordinate] = set()
    visited_order: list[Coordinate] = []
    success = False

    while open_heap:
        _, _, _, _, current = heapq.heappop(open_heap)

        if current in closed:
            continue

        closed.add(current)
        visited_order.append(current)

        if current == grid_map.goal:
            success = True
            break

        current_g = g_score[current]

        for neighbor in grid_map.neighbors(current):
            if neighbor in closed:
                continue

            tentative_g = current_g + 1
            if tentative_g >= g_score.get(neighbor, float("inf")):
                continue

            parent[neighbor] = current
            g_score[neighbor] = tentative_g
            heuristic = manhattan_distance(neighbor, grid_map.goal)
            base_f = tentative_g + heuristic
            node_details[neighbor] = NodeTraceDetail(
                parent=current,
                f_score=base_f,
            )
            order += 1
            heapq.heappush(
                open_heap,
                (
                    base_f,
                    calculate_potential(neighbor, grid_map),
                    heuristic,
                    order,
                    neighbor,
                ),
            )

    path = reconstruct_path(parent, grid_map.start, grid_map.goal) if success else []
    runtime = perf_counter() - start_time
    message = "搜索成功，已找到可行路径。" if success else "未找到可行路径。"

    return SearchResult(
        success=success,
        path=path,
        visited_order=visited_order,
        node_details=node_details,
        metrics=build_metrics(path, visited_order, runtime),
        message=message,
    )
