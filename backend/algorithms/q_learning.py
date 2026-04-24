"""Q-learning 迷宫寻路算法。"""

from __future__ import annotations

import random
from time import perf_counter

from backend.algorithms.common import (
    NodeTraceDetail,
    SearchResult,
    build_metrics,
    manhattan_distance,
)
from backend.grid_map import Coordinate, GridMap


ACTIONS: tuple[tuple[int, int], ...] = ((-1, 0), (1, 0), (0, -1), (0, 1))
ALPHA = 0.1
GAMMA = 0.9
EPSILON_START = 0.3
EPSILON_END = 0.05
RANDOM_SEED = 42
GOAL_REWARD = 100.0
MOVE_REWARD = -1.0
INVALID_REWARD = -10.0
REPEAT_PENALTY = -2.0


def get_states(grid_map: GridMap) -> list[Coordinate]:
    """获取所有可行走状态。"""
    return [
        (row, col)
        for row in range(grid_map.rows)
        for col in range(grid_map.cols)
        if grid_map.is_walkable((row, col))
    ]


def get_next_state(
    grid_map: GridMap,
    state: Coordinate,
    action_index: int,
) -> tuple[Coordinate, bool]:
    """执行动作并返回下一个状态以及该动作是否合法。"""
    delta_row, delta_col = ACTIONS[action_index]
    next_state = (state[0] + delta_row, state[1] + delta_col)

    if not grid_map.is_walkable(next_state):
        return state, False

    return next_state, True


def choose_action(
    q_table: dict[Coordinate, list[float]],
    state: Coordinate,
    epsilon: float,
    rng: random.Random,
) -> int:
    """按 epsilon-greedy 策略选择动作。"""
    if rng.random() < epsilon:
        return rng.randrange(len(ACTIONS))

    max_q = max(q_table[state])
    best_actions = [
        index for index, value in enumerate(q_table[state]) if value == max_q
    ]
    return rng.choice(best_actions)


def get_epsilon(episode: int, total_episodes: int) -> float:
    """线性衰减探索率。"""
    if total_episodes <= 1:
        return EPSILON_END

    progress = episode / (total_episodes - 1)
    return EPSILON_START + (EPSILON_END - EPSILON_START) * progress


def get_reward(
    grid_map: GridMap,
    current: Coordinate,
    next_state: Coordinate,
    is_valid: bool,
    episode_visited: set[Coordinate],
) -> float:
    """计算一步转移奖励。"""
    if not is_valid:
        return INVALID_REWARD

    if next_state == grid_map.goal:
        return GOAL_REWARD

    reward = MOVE_REWARD
    if next_state == current or next_state in episode_visited:
        reward += REPEAT_PENALTY

    return reward


def select_policy_action(
    q_table: dict[Coordinate, list[float]],
    grid_map: GridMap,
    state: Coordinate,
) -> int:
    """按学到的 Q 值选择最终策略动作。"""
    ranked_actions = []

    for action_index, q_value in enumerate(q_table[state]):
        next_state, is_valid = get_next_state(grid_map, state, action_index)
        if not is_valid:
            continue

        ranked_actions.append(
            (
                -q_value,
                manhattan_distance(next_state, grid_map.goal),
                action_index,
            ),
        )

    if not ranked_actions:
        return 0

    ranked_actions.sort()
    return ranked_actions[0][2]


def extract_path(
    q_table: dict[Coordinate, list[float]],
    grid_map: GridMap,
    max_steps: int,
) -> tuple[bool, list[Coordinate], dict[Coordinate, Coordinate]]:
    """根据 Q 表从起点贪心回放路径。"""
    path = [grid_map.start]
    parent: dict[Coordinate, Coordinate] = {}
    visited = {grid_map.start}
    current = grid_map.start

    for _ in range(max_steps):
        if current == grid_map.goal:
            return True, path, parent

        action_index = select_policy_action(q_table, grid_map, current)
        next_state, is_valid = get_next_state(grid_map, current, action_index)

        if not is_valid or next_state in visited:
            return False, path, parent

        parent[next_state] = current
        path.append(next_state)
        visited.add(next_state)
        current = next_state

    return current == grid_map.goal, path, parent


def build_node_details(
    path: list[Coordinate],
    parent: dict[Coordinate, Coordinate],
) -> dict[Coordinate, NodeTraceDetail]:
    """构造最终策略路径的节点详情。"""
    return {
        point: NodeTraceDetail(parent=parent.get(point))
        for point in path
    }


def q_learning_search(grid_map: GridMap) -> SearchResult:
    """通过请求内 Q-learning 训练并回放迷宫路径。"""
    start_time = perf_counter()

    states = get_states(grid_map)
    q_table = {state: [0.0 for _ in ACTIONS] for state in states}
    episodes = max(800, grid_map.rows * grid_map.cols * 30)
    max_steps = grid_map.rows * grid_map.cols * 4
    rng = random.Random(RANDOM_SEED)
    success_episodes = 0
    final_return = 0.0
    best_return = float("-inf")
    epsilon_final = EPSILON_END

    for episode in range(episodes):
        current = grid_map.start
        episode_visited = {current}
        total_return = 0.0
        epsilon = get_epsilon(episode, episodes)
        epsilon_final = epsilon

        for _ in range(max_steps):
            action_index = choose_action(q_table, current, epsilon, rng)
            next_state, is_valid = get_next_state(grid_map, current, action_index)
            reward = get_reward(
                grid_map,
                current,
                next_state,
                is_valid,
                episode_visited,
            )
            old_q = q_table[current][action_index]
            next_best_q = max(q_table[next_state])
            q_table[current][action_index] = old_q + ALPHA * (
                reward + GAMMA * next_best_q - old_q
            )
            total_return += reward

            if next_state == grid_map.goal:
                success_episodes += 1
                break

            current = next_state
            episode_visited.add(current)

        final_return = total_return
        best_return = max(best_return, total_return)

    success, replay_path, parent = extract_path(q_table, grid_map, max_steps)
    path = replay_path if success else []
    visited_order = replay_path
    node_details = build_node_details(replay_path, parent)
    runtime = perf_counter() - start_time
    training_summary = {
        "episodes": episodes,
        "success_episodes": success_episodes,
        "success_rate": success_episodes / episodes,
        "final_return": round(final_return, 3),
        "best_return": round(best_return, 3),
        "epsilon_final": round(epsilon_final, 3),
    }
    message = "搜索成功，已找到可行路径。" if success else "未找到可行路径。"

    return SearchResult(
        success=success,
        path=path,
        visited_order=visited_order,
        node_details=node_details,
        metrics=build_metrics(path, visited_order, runtime),
        message=message,
        training_summary=training_summary,
    )
