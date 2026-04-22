import { playSearchAnimation } from "./animation.js";
import { fetchDefaultMap, runSearch } from "./api.js";
import {
  RESULT_PLACEHOLDER,
  SPEED_LABELS,
  UI_MODES,
} from "./config.js";
import {
  isCellEditable,
  isSameCoordinate,
  markPath,
  markVisited,
  renderGrid,
  resetSearchClasses,
} from "./grid.js";

const elements = {
  algorithmSelect: document.querySelector("#algorithm-select"),
  modeObstacleButton: document.querySelector("#mode-obstacle"),
  modeStartButton: document.querySelector("#mode-start"),
  modeGoalButton: document.querySelector("#mode-goal"),
  speedRange: document.querySelector("#speed-range"),
  speedValue: document.querySelector("#speed-value"),
  searchButton: document.querySelector("#search-button"),
  resetButton: document.querySelector("#reset-button"),
  grid: document.querySelector("#grid"),
  mapSizeLabel: document.querySelector("#map-size-label"),
  resultStatus: document.querySelector("#result-status"),
  resultAlgorithm: document.querySelector("#result-algorithm"),
  resultPathLength: document.querySelector("#result-path-length"),
  resultVisitedCount: document.querySelector("#result-visited-count"),
  resultRuntime: document.querySelector("#result-runtime"),
};

const state = {
  defaultMapState: null,
  currentMapState: null,
  uiMode: UI_MODES.obstacle,
  isAnimating: false,
  animationToken: 0,
};

function cloneMapState(mapState) {
  return JSON.parse(JSON.stringify(mapState));
}

function coordinateKey(position) {
  return `${position[0]}-${position[1]}`;
}

function setMode(nextMode) {
  state.uiMode = nextMode;
  elements.modeObstacleButton.classList.toggle(
    "active",
    nextMode === UI_MODES.obstacle,
  );
  elements.modeStartButton.classList.toggle("active", nextMode === UI_MODES.start);
  elements.modeGoalButton.classList.toggle("active", nextMode === UI_MODES.goal);
}

function setControlsDisabled(disabled) {
  elements.algorithmSelect.disabled = disabled;
  elements.modeObstacleButton.disabled = disabled;
  elements.modeStartButton.disabled = disabled;
  elements.modeGoalButton.disabled = disabled;
  elements.speedRange.disabled = disabled;
  elements.searchButton.disabled = disabled;
  elements.resetButton.disabled = disabled;
}

function updateMapInfo() {
  if (!state.currentMapState) {
    return;
  }

  elements.mapSizeLabel.textContent = `${state.currentMapState.rows} × ${state.currentMapState.cols}`;
}

function resetResultPanel() {
  elements.resultStatus.textContent = RESULT_PLACEHOLDER.status;
  elements.resultAlgorithm.textContent = RESULT_PLACEHOLDER.algorithm;
  elements.resultPathLength.textContent = RESULT_PLACEHOLDER.pathLength;
  elements.resultVisitedCount.textContent = RESULT_PLACEHOLDER.visitedCount;
  elements.resultRuntime.textContent = RESULT_PLACEHOLDER.runtime;
}

function updateResultPanel(result) {
  elements.resultStatus.textContent = result.message;
  elements.resultAlgorithm.textContent = result.algorithm.toUpperCase();
  elements.resultPathLength.textContent = String(result.metrics.path_length);
  elements.resultVisitedCount.textContent = String(result.metrics.visited_count);
  elements.resultRuntime.textContent = `${(result.metrics.runtime * 1000).toFixed(3)} ms`;
}

function setErrorResult(message) {
  elements.resultStatus.textContent = message;
  elements.resultAlgorithm.textContent = "-";
  elements.resultPathLength.textContent = "-";
  elements.resultVisitedCount.textContent = "-";
  elements.resultRuntime.textContent = "-";
}

function getSpeedLabel(value) {
  const numericValue = Number(value);
  const matched = SPEED_LABELS.find((item) => numericValue <= item.threshold);
  return matched ? matched.label : SPEED_LABELS[SPEED_LABELS.length - 1].label;
}

function updateSpeedLabel() {
  elements.speedValue.textContent = getSpeedLabel(elements.speedRange.value);
}

function getAnimationDelay() {
  const value = Number(elements.speedRange.value);
  return 230 - value * 2;
}

function renderCurrentGrid() {
  if (!state.currentMapState) {
    return;
  }

  renderGrid(elements.grid, state.currentMapState, handleCellClick);
  updateMapInfo();
}

function clearSearchTrace() {
  resetSearchClasses(elements.grid);
}

function getObstacleIndex(position) {
  return state.currentMapState.obstacles.findIndex((obstacle) =>
    isSameCoordinate(obstacle, position),
  );
}

function toggleObstacle(position) {
  if (!isCellEditable(position, state.currentMapState)) {
    return;
  }

  const obstacleIndex = getObstacleIndex(position);

  if (obstacleIndex >= 0) {
    state.currentMapState.obstacles.splice(obstacleIndex, 1);
  } else {
    state.currentMapState.obstacles.push(position);
  }
}

function setStart(position) {
  if (isSameCoordinate(position, state.currentMapState.goal)) {
    return;
  }

  const obstacleIndex = getObstacleIndex(position);
  if (obstacleIndex >= 0) {
    state.currentMapState.obstacles.splice(obstacleIndex, 1);
  }

  state.currentMapState.start = position;
}

function setGoal(position) {
  if (isSameCoordinate(position, state.currentMapState.start)) {
    return;
  }

  const obstacleIndex = getObstacleIndex(position);
  if (obstacleIndex >= 0) {
    state.currentMapState.obstacles.splice(obstacleIndex, 1);
  }

  state.currentMapState.goal = position;
}

function handleCellClick(row, col) {
  if (!state.currentMapState || state.isAnimating) {
    return;
  }

  const position = [row, col];

  if (state.uiMode === UI_MODES.obstacle) {
    toggleObstacle(position);
  } else if (state.uiMode === UI_MODES.start) {
    setStart(position);
  } else if (state.uiMode === UI_MODES.goal) {
    setGoal(position);
  }

  clearSearchTrace();
  resetResultPanel();
  renderCurrentGrid();
}

function buildSearchPayload() {
  return {
    algorithm: elements.algorithmSelect.value,
    rows: state.currentMapState.rows,
    cols: state.currentMapState.cols,
    start: state.currentMapState.start,
    goal: state.currentMapState.goal,
    obstacles: [...state.currentMapState.obstacles].sort((left, right) => {
      if (left[0] !== right[0]) {
        return left[0] - right[0];
      }
      return left[1] - right[1];
    }),
  };
}

async function handleSearch() {
  if (!state.currentMapState || state.isAnimating) {
    return;
  }

  state.isAnimating = true;
  state.animationToken += 1;
  const currentToken = state.animationToken;
  setControlsDisabled(true);
  clearSearchTrace();
  setErrorResult("正在运行搜索，请稍候...");

  try {
    const result = await runSearch(buildSearchPayload());
    updateResultPanel(result);

    const completed = await playSearchAnimation({
      visitedOrder: result.visited_order,
      path: result.path,
      start: state.currentMapState.start,
      goal: state.currentMapState.goal,
      delay: getAnimationDelay(),
      markVisited: (position) => markVisited(elements.grid, position),
      markPath: (position) => markPath(elements.grid, position),
      isLatestAnimation: () => currentToken === state.animationToken,
    });

    if (!completed) {
      return;
    }
  } catch (error) {
    setErrorResult(error.message || "搜索失败，请检查后端服务。");
  } finally {
    if (currentToken === state.animationToken) {
      state.isAnimating = false;
      setControlsDisabled(false);
    }
  }
}

function handleReset() {
  if (!state.defaultMapState || state.isAnimating) {
    return;
  }

  state.animationToken += 1;
  state.currentMapState = cloneMapState(state.defaultMapState);
  clearSearchTrace();
  resetResultPanel();
  setMode(UI_MODES.obstacle);
  renderCurrentGrid();
}

async function initialize() {
  updateSpeedLabel();
  resetResultPanel();

  try {
    const defaultMap = await fetchDefaultMap();
    state.defaultMapState = cloneMapState(defaultMap);
    state.currentMapState = cloneMapState(defaultMap);
    renderCurrentGrid();
  } catch (error) {
    setErrorResult(error.message || "默认地图加载失败，请先启动后端服务。");
  }
}

elements.modeObstacleButton.addEventListener("click", () => setMode(UI_MODES.obstacle));
elements.modeStartButton.addEventListener("click", () => setMode(UI_MODES.start));
elements.modeGoalButton.addEventListener("click", () => setMode(UI_MODES.goal));
elements.speedRange.addEventListener("input", updateSpeedLabel);
elements.searchButton.addEventListener("click", handleSearch);
elements.resetButton.addEventListener("click", handleReset);

initialize();
