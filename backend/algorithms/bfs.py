"""BFS 搜索算法。"""

from __future__ import annotations

from collections import deque
from time import perf_counter

from backend.algorithms.common import (
    NodeTraceDetail,
    SearchResult,
    build_metrics,
    reconstruct_path,
)
from backend.grid_map import GridMap


def bfs_search(grid_map: GridMap) -> SearchResult:
    """使用 BFS 搜索最短路径。"""
    start_time = perf_counter()

    queue: deque[tuple[int, int]] = deque([grid_map.start])
    discovered = {grid_map.start}
    parent: dict[tuple[int, int], tuple[int, int]] = {}
    visited_order: list[tuple[int, int]] = []
    node_details = {grid_map.start: NodeTraceDetail()}
    success = False

    while queue:
        current = queue.popleft()
        visited_order.append(current)

        if current == grid_map.goal:
            success = True
            break

        for neighbor in grid_map.neighbors(current):
            if neighbor in discovered:
                continue

            discovered.add(neighbor)
            parent[neighbor] = current
            node_details[neighbor] = NodeTraceDetail(parent=current)
            queue.append(neighbor)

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
