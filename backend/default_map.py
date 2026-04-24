"""默认演示地图与内置测试场景配置。"""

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


class SceneSummary(TypedDict):
    id: str
    name: str
    description: str
    rows: int
    cols: int


class SceneConfig(MapConfig):
    id: str
    name: str
    description: str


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


def build_snake_corridor_obstacles() -> CoordinateLists:
    """生成蛇形长走廊高难度场景障碍。"""
    obstacle_set: set[tuple[int, int]] = set()
    gap_by_row = {2: 12, 4: 1, 6: 12, 8: 1, 10: 12, 12: 1}

    for row, gap_col in gap_by_row.items():
        for col in range(14):
            if col != gap_col:
                obstacle_set.add((row, col))

    return [[row, col] for row, col in sorted(obstacle_set)]


def build_double_bottleneck_obstacles() -> CoordinateLists:
    """生成双瓶颈房间高难度场景障碍。"""
    obstacle_set: set[tuple[int, int]] = set()
    gates = {4: {2, 13}, 8: {5, 10}, 12: {3, 14}}

    for col, gap_rows in gates.items():
        for row in range(16):
            if row not in gap_rows:
                obstacle_set.add((row, col))

    for col in range(1, 15):
        if col not in {2, 9, 13}:
            obstacle_set.add((6, col))

    for col in range(1, 15):
        if col not in {5, 11}:
            obstacle_set.add((11, col))

    for row in range(1, 5):
        obstacle_set.add((row, 2))

    for row in range(8, 11):
        obstacle_set.add((row, 14))

    for col in range(6, 8):
        obstacle_set.add((2, col))

    return [[row, col] for row, col in sorted(obstacle_set)]


def build_multi_room_maze_obstacles() -> CoordinateLists:
    """生成多房间迷宫高难度场景障碍。"""
    obstacle_set: set[tuple[int, int]] = set()
    horizontal_gaps = {
        2: {1, 14},
        5: {4, 11},
        8: {2, 15},
        11: {6, 13},
        14: {3, 16},
    }
    vertical_gaps = {
        4: {0, 3, 4, 9, 10, 15, 17},
        9: {1, 6, 7, 12, 13, 16},
        13: {0, 4, 5, 10, 11, 15, 17},
    }

    for row, gaps in horizontal_gaps.items():
        for col in range(1, 17):
            if col not in gaps:
                obstacle_set.add((row, col))

    for col, gaps in vertical_gaps.items():
        for row in range(18):
            if row not in gaps:
                obstacle_set.add((row, col))

    for row in range(3, 5):
        obstacle_set.add((row, 7))

    for row in range(9, 11):
        obstacle_set.add((row, 2))

    for col in range(10, 13):
        obstacle_set.add((16, col))

    return [[row, col] for row, col in sorted(obstacle_set)]


def get_scene_configs() -> dict[str, SceneConfig]:
    """返回所有内置场景配置。"""
    scenes: list[SceneConfig] = [
        {
            "id": "basic",
            "name": "基础 U 型场景",
            "description": "10×10 基础地图，障碍物接近 U 型结构。",
            "rows": 10,
            "cols": 10,
            "start": [2, 4],
            "goal": [4, 8],
            "obstacles": build_default_obstacles(),
        },
        {
            "id": "snake_corridor",
            "name": "蛇形长走廊",
            "description": "14×14 高难度地图，路径较长且拐点密集。",
            "rows": 14,
            "cols": 14,
            "start": [0, 0],
            "goal": [13, 13],
            "obstacles": build_snake_corridor_obstacles(),
        },
        {
            "id": "double_bottleneck",
            "name": "双瓶颈房间",
            "description": "16×16 高难度地图，包含多个窄门洞和绕行区域。",
            "rows": 16,
            "cols": 16,
            "start": [0, 0],
            "goal": [15, 15],
            "obstacles": build_double_bottleneck_obstacles(),
        },
        {
            "id": "multi_room_maze",
            "name": "多房间迷宫",
            "description": "18×18 综合复杂地图，包含交叉墙体和局部死胡同。",
            "rows": 18,
            "cols": 18,
            "start": [0, 0],
            "goal": [17, 17],
            "obstacles": build_multi_room_maze_obstacles(),
        },
    ]
    return {scene["id"]: scene for scene in scenes}


def get_scene_summaries() -> list[SceneSummary]:
    """返回前端场景选择列表所需的摘要信息。"""
    return [
        {
            "id": scene["id"],
            "name": scene["name"],
            "description": scene["description"],
            "rows": scene["rows"],
            "cols": scene["cols"],
        }
        for scene in get_scene_configs().values()
    ]


def get_map_config(scene_id: str = "basic") -> MapConfig:
    """按场景 ID 返回地图参数。"""
    scene = get_scene_configs()[scene_id]
    return {
        "rows": scene["rows"],
        "cols": scene["cols"],
        "start": scene["start"],
        "goal": scene["goal"],
        "obstacles": scene["obstacles"],
    }


def get_default_map_config() -> MapConfig:
    """返回默认基础地图参数，兼容既有调用。"""
    return get_map_config("basic")
