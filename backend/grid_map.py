"""离散栅格地图建模。"""

from __future__ import annotations

from dataclasses import dataclass, field


Coordinate = tuple[int, int]


def to_coordinate(point: list[int] | tuple[int, int]) -> Coordinate:
    """将外部坐标转换为内部元组形式。"""
    if len(point) != 2:
        raise ValueError("坐标必须是长度为 2 的 [row, col]。")
    return int(point[0]), int(point[1])


def to_coordinate_list(point: Coordinate) -> list[int]:
    """将内部坐标转换为可序列化列表。"""
    return [point[0], point[1]]


@dataclass
class GridMap:
    """静态离散栅格地图。"""

    rows: int
    cols: int
    obstacles_input: list[list[int]]
    start_input: list[int]
    goal_input: list[int]
    start: Coordinate = field(init=False)
    goal: Coordinate = field(init=False)
    obstacles: set[Coordinate] = field(init=False)
    grid: list[list[int]] = field(init=False)

    def __post_init__(self) -> None:
        if self.rows <= 0 or self.cols <= 0:
            raise ValueError("地图行数和列数必须为正整数。")

        self.start = to_coordinate(self.start_input)
        self.goal = to_coordinate(self.goal_input)
        self.obstacles = {to_coordinate(obstacle) for obstacle in self.obstacles_input}

        self._validate_map()
        self.grid = self._build_grid()

    def _validate_map(self) -> None:
        if self.start == self.goal:
            raise ValueError("起点和终点不能重合。")

        if not self.in_bounds(self.start) or not self.in_bounds(self.goal):
            raise ValueError("起点或终点超出地图范围。")

        for obstacle in self.obstacles:
            if not self.in_bounds(obstacle):
                raise ValueError("存在超出地图范围的障碍物坐标。")

        if self.start in self.obstacles or self.goal in self.obstacles:
            raise ValueError("起点或终点不能与障碍物重合。")

    def _build_grid(self) -> list[list[int]]:
        grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]

        for row, col in self.obstacles:
            grid[row][col] = 1

        grid[self.start[0]][self.start[1]] = 2
        grid[self.goal[0]][self.goal[1]] = 3
        return grid

    def in_bounds(self, position: Coordinate) -> bool:
        row, col = position
        return 0 <= row < self.rows and 0 <= col < self.cols

    def is_walkable(self, position: Coordinate) -> bool:
        return self.in_bounds(position) and position not in self.obstacles

    def neighbors(self, position: Coordinate) -> list[Coordinate]:
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        result: list[Coordinate] = []

        for delta_row, delta_col in directions:
            next_position = (position[0] + delta_row, position[1] + delta_col)
            if self.is_walkable(next_position):
                result.append(next_position)

        return result

    def to_grid(self) -> list[list[int]]:
        return [row[:] for row in self.grid]

    def obstacle_lists(self) -> list[list[int]]:
        return [to_coordinate_list(obstacle) for obstacle in sorted(self.obstacles)]
