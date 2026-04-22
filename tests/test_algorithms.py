from backend.algorithms.astar import astar_search
from backend.algorithms.bfs import bfs_search
from backend.default_map import get_default_map_config
from backend.grid_map import GridMap


def create_default_grid_map() -> GridMap:
    config = get_default_map_config()
    return GridMap(
        rows=config["rows"],
        cols=config["cols"],
        obstacles_input=config["obstacles"],
        start_input=config["start"],
        goal_input=config["goal"],
    )


def test_bfs_finds_path_on_default_map():
    grid_map = create_default_grid_map()

    result = bfs_search(grid_map)

    assert result.success is True
    assert result.path[0] == grid_map.start
    assert result.path[-1] == grid_map.goal
    assert result.metrics["path_length"] > 0
    assert result.metrics["visited_count"] >= len(result.path)


def test_astar_finds_same_shortest_path_length_as_bfs():
    grid_map = create_default_grid_map()

    bfs_result = bfs_search(grid_map)
    astar_result = astar_search(grid_map)

    assert astar_result.success is True
    assert astar_result.path[0] == grid_map.start
    assert astar_result.path[-1] == grid_map.goal
    assert astar_result.metrics["path_length"] == bfs_result.metrics["path_length"]
    assert astar_result.metrics["visited_count"] <= bfs_result.metrics["visited_count"]


def test_blocked_goal_returns_failure():
    grid_map = GridMap(
        rows=5,
        cols=5,
        obstacles_input=[[1, 2], [2, 1], [2, 3], [3, 2]],
        start_input=[0, 0],
        goal_input=[2, 2],
    )

    bfs_result = bfs_search(grid_map)
    astar_result = astar_search(grid_map)

    assert bfs_result.success is False
    assert bfs_result.path == []
    assert astar_result.success is False
    assert astar_result.path == []
