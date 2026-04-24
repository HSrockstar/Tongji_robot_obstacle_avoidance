"""Dijkstra 搜索算法。"""

from __future__ import annotations

import heapq
from time import perf_counter

from backend.algorithms.common import (
    NodeTraceDetail,
    SearchResult,
    build_metrics,
    reconstruct_path,
)
from backend.grid_map import GridMap


def dijkstra_search(grid_map: GridMap) -> SearchResult:
    """使用 Dijkstra 搜索最短路径。"""
    start_time = perf_counter()

    open_heap: list[tuple[int, int, tuple[int, int]]] = []
    order = 0
    heapq.heappush(open_heap, (0, order, grid_map.start))

    parent: dict[tuple[int, int], tuple[int, int]] = {}
    distance = {grid_map.start: 0}
    node_details = {grid_map.start: NodeTraceDetail(cost=0)}
    closed: set[tuple[int, int]] = set()
    visited_order: list[tuple[int, int]] = []
    success = False

    while open_heap:
        current_cost, _, current = heapq.heappop(open_heap)

        if current in closed:
            continue

        closed.add(current)
        visited_order.append(current)

        if current == grid_map.goal:
            success = True
            break

        for neighbor in grid_map.neighbors(current):
            if neighbor in closed:
                continue

            tentative_cost = current_cost + 1
            if tentative_cost >= distance.get(neighbor, float("inf")):
                continue

            parent[neighbor] = current
            distance[neighbor] = tentative_cost
            node_details[neighbor] = NodeTraceDetail(
                parent=current,
                cost=tentative_cost,
            )
            order += 1
            heapq.heappush(open_heap, (tentative_cost, order, neighbor))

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
