from backend.default_map import get_default_map_config
from backend.grid_map import GridMap


def test_grid_map_bounds_walkable_and_neighbors():
    grid_map = GridMap(
        rows=4,
        cols=4,
        obstacles_input=[[1, 1], [2, 1]],
        start_input=[0, 0],
        goal_input=[3, 3],
    )

    assert grid_map.in_bounds((0, 0)) is True
    assert grid_map.in_bounds((4, 0)) is False
    assert grid_map.is_walkable((1, 0)) is True
    assert grid_map.is_walkable((1, 1)) is False
    assert grid_map.neighbors((1, 0)) == [(0, 0), (2, 0)]


def test_default_map_grid_encoding():
    config = get_default_map_config()
    grid_map = GridMap(
        rows=config["rows"],
        cols=config["cols"],
        obstacles_input=config["obstacles"],
        start_input=config["start"],
        goal_input=config["goal"],
    )

    grid = grid_map.to_grid()

    assert grid[config["start"][0]][config["start"][1]] == 2
    assert grid[config["goal"][0]][config["goal"][1]] == 3
    assert grid[1][1] == 1
    assert len(grid_map.obstacles) == len(config["obstacles"])
