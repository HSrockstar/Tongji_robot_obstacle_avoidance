# 机器人避障寻径基础版 Web 项目

这是一个用于课程实验展示的前后端分离小型项目。后端使用 FastAPI 提供地图与搜索接口，前端使用原生 HTML、CSS、JavaScript 展示 BFS 和 A* 的搜索过程、最终路径以及地图编辑功能。

## 项目结构

```text
robot_obstacle_avoidance/
├─ backend/
│  ├─ algorithms/
│  │  ├─ astar.py
│  │  ├─ bfs.py
│  │  └─ common.py
│  ├─ default_map.py
│  ├─ grid_map.py
│  ├─ main.py
│  └─ schemas.py
├─ frontend/
│  ├─ js/
│  │  ├─ animation.js
│  │  ├─ api.js
│  │  ├─ app.js
│  │  ├─ config.js
│  │  └─ grid.js
│  ├─ index.html
│  └─ style.css
├─ tests/
│  ├─ test_algorithms.py
│  ├─ test_api.py
│  └─ test_grid_map.py
└─ requirements.txt
```

## 功能说明

- 默认地图为 10x10 栅格，障碍布局近似实验示意图中的 U 型结构。
- 支持 BFS 与 A* 搜索。
- 前端可播放搜索访问顺序与最终路径。
- 支持前端点击网格编辑障碍物、设置起点、设置终点。
- 搜索请求始终提交当前前端地图状态，便于后续扩展更多算法。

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
  "algorithm": "bfs",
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
  "algorithm": "bfs",
  "message": "搜索成功，已找到可行路径。",
  "path": [[2, 4], [3, 4], [4, 4]],
  "visited_order": [[2, 4], [3, 4], [2, 3]],
  "metrics": {
    "path_length": 22,
    "visited_count": 63,
    "runtime": 0.0012
  }
}
```

说明：

- `path_length` 表示移动步数，即 `len(path) - 1`。
- 当无路径时，`success` 为 `false`，`path` 为空列表，但仍会返回真实访问节点数和运行时间。

## 运行测试

在项目根目录执行：

```powershell
pytest
```

## 后续扩展建议

- 在 `backend/algorithms/` 下新增 `dijkstra.py`、`apf_astar.py`、`q_learning.py`。
- 在 `backend/main.py` 的算法注册表中追加映射即可接入新算法。
- 前端控制区与结果区已经拆分，后续只需补充算法选项与指标展示字段。
