"""A* 搜索算法。"""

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
from backend.grid_map import GridMap


def astar_search(grid_map: GridMap) -> SearchResult:
    """使用 A* 搜索最短路径。"""
    start_time = perf_counter()

    open_heap: list[tuple[int, int, int, tuple[int, int]]] = []
    order = 0
    start_h = manhattan_distance(grid_map.start, grid_map.goal)
    heapq.heappush(open_heap, (start_h, start_h, order, grid_map.start))

    parent: dict[tuple[int, int], tuple[int, int]] = {}
    g_score = {grid_map.start: 0}
    node_details = {grid_map.start: NodeTraceDetail(f_score=start_h)}
    closed: set[tuple[int, int]] = set()
    visited_order: list[tuple[int, int]] = []
    success = False

    while open_heap:
        _, _, _, current = heapq.heappop(open_heap)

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
            node_details[neighbor] = NodeTraceDetail(
                parent=current,
                f_score=tentative_g + heuristic,
            )
            order += 1
            heapq.heappush(
                open_heap,
                (tentative_g + heuristic, heuristic, order, neighbor),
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
