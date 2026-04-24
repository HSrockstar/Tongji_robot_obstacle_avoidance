# 机器人避障寻路基础题 Web 项目

这是一个用于课程实验展示的前后端分离小型项目。后端使用 FastAPI 提供地图与搜索接口，前端使用原生 HTML、CSS、JavaScript 展示 BFS、Dijkstra、A*、A* + 人工势场和 Q-learning 的搜索过程、最终路径以及地图编辑功能。

## 项目结构

```text
robot_obstacle_avoidance/
├── backend/
│   ├── algorithms/
│   │   ├── astar.py
│   │   ├── astar_apf.py
│   │   ├── bfs.py
│   │   ├── common.py
│   │   ├── dijkstra.py
│   │   └── q_learning.py
│   ├── default_map.py
│   ├── grid_map.py
│   ├── main.py
│   └── schemas.py
├── frontend/
│   ├── js/
│   │   ├── animation.js
│   │   ├── api.js
│   │   ├── app.js
│   │   ├── config.js
│   │   └── grid.js
│   ├── index.html
│   └── style.css
├── tests/
│   ├── test_algorithms.py
│   ├── test_api.py
│   └── test_grid_map.py
└── requirements.txt
```

## 功能说明

- 默认地图为 10x10 栅格，障碍布局接近实验示意图中的 U 型结构。
- 支持 BFS、Dijkstra、A*、A* + 人工势场和 Q-learning 搜索。
- 前端可播放搜索访问顺序与最终路径。
- 支持前端点击网格编辑障碍物、设置起点、设置终点。
- A* 与 A* + 人工势场节点会显示 `f_score`，Dijkstra 节点会显示累计 `cost`。
- A* + 人工势场的请求值为 `astar_apf`，以 A* 的 `g+h` 作为主排序，以目标引力和障碍斥力构成的势场值作为同代价节点的优先级引导。
- Q-learning 的请求值为 `q_learning`，每次搜索都会基于当前地图即时训练，并在结果区展示训练轮数、成功轮数、成功率和回报信息。
- 搜索请求始终提交当前前端地图状态，便于后续继续扩展更多算法。

## 运行方式

### 1. 创建虚拟环境并安装依赖

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 启动 FastAPI 后端

在项目根目录执行：

```powershell
uvicorn backend.main:app --reload
```

默认后端地址为：

```text
http://127.0.0.1:8000
```

### 3. 启动前端静态页面

打开另一个终端，在项目根目录执行：

```powershell
cd frontend
python -m http.server 5500
```

然后在浏览器访问：

```text
http://127.0.0.1:5500
```

## 前后端联调说明

- 前端默认请求 `http://127.0.0.1:8000`。
- 后端已开启 CORS，本地静态服务可直接访问。
- 页面加载时会自动请求 `GET /api/map` 获取默认地图。
- 点击“开始搜索”时会将当前地图状态提交到 `POST /api/search`。

## 接口说明

### GET /api/map

返回默认地图：

```json
{
  "rows": 10,
  "cols": 10,
  "start": [2, 4],
  "goal": [4, 8],
  "obstacles": [[1, 1], [1, 2]],
  "grid": []
}
```

### POST /api/search

请求示例：

```json
{
  "algorithm": "dijkstra",
  "rows": 10,
  "cols": 10,
  "start": [2, 4],
  "goal": [4, 8],
  "obstacles": [[1, 1], [1, 2], [1, 3]]
}
```

返回示例：

```json
{
  "success": true,
  "algorithm": "dijkstra",
  "message": "搜索成功，已找到可行路径。",
  "path": [[2, 4], [3, 4], [4, 4]],
  "visited_order": [[2, 4], [3, 4], [2, 3]],
  "node_details": {
    "2-4": { "parent": null, "f_score": null, "cost": 0 },
    "3-4": { "parent": [2, 4], "f_score": null, "cost": 1 }
  },
  "metrics": {
    "path_length": 22,
    "visited_count": 63,
    "runtime": 0.0012
  },
  "training_summary": null
}
```

说明：

- `path_length` 表示移动步数，即 `len(path) - 1`。
- `node_details.parent` 用于前端绘制回溯箭头。
- A* 与 A* + 人工势场会在 `node_details.f_score` 中返回节点总代价估计。
- Dijkstra 会在 `node_details.cost` 中返回起点到当前节点的累计代价。
- Q-learning 会额外返回 `training_summary`，包含 `episodes`、`success_episodes`、`success_rate`、`final_return`、`best_return` 和 `epsilon_final`。
- 当无路径时，`success` 为 `false`，`path` 为空列表，但仍会返回真实访问节点数和运行时间。

Q-learning 响应中的训练摘要示例：

```json
{
  "training_summary": {
    "episodes": 3000,
    "success_episodes": 2100,
    "success_rate": 0.7,
    "final_return": 83.0,
    "best_return": 90.0,
    "epsilon_final": 0.05
  }
}
```

## 运行测试

在项目根目录执行：

```powershell
python -m pytest tests
```

说明：仓库根目录下存在 `pytest-cache-files-*` 目录，直接运行 `pytest` 或 `python -m pytest` 可能触发额外收集错误，验收时请显式指定 `tests` 目录。

## 后续扩展建议

- 在 `backend/algorithms/` 下继续新增 `jps.py` 等算法实现。
- 在 `backend/main.py` 的算法注册表中追加映射即可接入新算法。
- 前端控制区与结果区已经拆分，后续只需补充算法选项与指标展示字段。
