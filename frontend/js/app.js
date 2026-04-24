import { playSearchAnimation } from "./animation.js";
import { fetchMap, fetchScenes, runSearch } from "./api.js";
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
} from "./grid.js?v=20260424-label-fit";

const elements = {
  sceneSelect: document.querySelector("#scene-select"),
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
  trainingSummary: document.querySelector("#training-summary"),
  trainingEpisodes: document.querySelector("#training-episodes"),
  trainingSuccessEpisodes: document.querySelector("#training-success-episodes"),
  trainingSuccessRate: document.querySelector("#training-success-rate"),
  trainingFinalReturn: document.querySelector("#training-final-return"),
  trainingBestReturn: document.querySelector("#training-best-return"),
  trainingEpsilonFinal: document.querySelector("#training-epsilon-final"),
};

const state = {
  scenes: [],
  currentSceneId: "basic",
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

function getNodeDetail(searchResult, position) {
  return searchResult.node_details?.[coordinateKey(position)] ?? null;
}

function getDetailKey(algorithm) {
  if (algorithm === "astar" || algorithm === "astar_apf") {
    return "f_score";
  }

  if (algorithm === "dijkstra") {
    return "cost";
  }

  return null;
}

function getCellRenderOptions(searchResult, position) {
  return {
    nodeDetail: getNodeDetail(searchResult, position),
    detailKey: getDetailKey(searchResult.algorithm),
  };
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
  elements.sceneSelect.disabled = disabled;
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
  hideTrainingSummary();
}

function formatPercent(value) {
  return `${(value * 100).toFixed(1)}%`;
}

function formatTrainingNumber(value) {
  return Number.isInteger(value) ? String(value) : value.toFixed(3);
}

function hideTrainingSummary() {
  elements.trainingSummary.hidden = true;
}

function updateTrainingSummary(trainingSummary) {
  if (!trainingSummary) {
    hideTrainingSummary();
    return;
  }

  elements.trainingEpisodes.textContent = String(trainingSummary.episodes);
  elements.trainingSuccessEpisodes.textContent = String(
    trainingSummary.success_episodes,
  );
  elements.trainingSuccessRate.textContent = formatPercent(
    trainingSummary.success_rate,
  );
  elements.trainingFinalReturn.textContent = formatTrainingNumber(
    trainingSummary.final_return,
  );
  elements.trainingBestReturn.textContent = formatTrainingNumber(
    trainingSummary.best_return,
  );
  elements.trainingEpsilonFinal.textContent = formatTrainingNumber(
    trainingSummary.epsilon_final,
  );
  elements.trainingSummary.hidden = false;
}

function updateResultPanel(result) {
  elements.resultStatus.textContent = result.message;
  elements.resultAlgorithm.textContent = result.algorithm.toUpperCase();
  elements.resultPathLength.textContent = String(result.metrics.path_length);
  elements.resultVisitedCount.textContent = String(result.metrics.visited_count);
  elements.resultRuntime.textContent = `${(result.metrics.runtime * 1000).toFixed(3)} ms`;
  updateTrainingSummary(result.training_summary);
}

function setErrorResult(message) {
  elements.resultStatus.textContent = message;
  elements.resultAlgorithm.textContent = "-";
  elements.resultPathLength.textContent = "-";
  elements.resultVisitedCount.textContent = "-";
  elements.resultRuntime.textContent = "-";
  hideTrainingSummary();
}

function getSpeedLabel(value) {
  const numericValue = Number(value);
  const matched = SPEED_LABELS.find((item) => numericValue <= item.threshold);
  return matched ? matched.label : SPEED_LABELS[SPEED_LABELS.length - 1].label;
}

function updateSpeedLabel() {
  elements.speedValue.textContent = getSpeedLabel(elements.speedRange.value);
}

function renderSceneOptions(scenes) {
  elements.sceneSelect.innerHTML = "";

  scenes.forEach((scene) => {
    const option = document.createElement("option");
    option.value = scene.id;
    option.textContent = `${scene.name}（${scene.rows}×${scene.cols}）`;
    option.title = scene.description;
    elements.sceneSelect.appendChild(option);
  });
}

async function loadScene(sceneId) {
  const mapState = await fetchMap(sceneId);
  state.currentSceneId = sceneId;
  state.defaultMapState = cloneMapState(mapState);
  state.currentMapState = cloneMapState(mapState);
  elements.sceneSelect.value = sceneId;
  clearSearchTrace();
  resetResultPanel();
  setMode(UI_MODES.obstacle);
  renderCurrentGrid();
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
      delay: getAnimationDelay(),
      markVisited: (position) =>
        markVisited(elements.grid, position, getCellRenderOptions(result, position)),
      markPath: (position) =>
        markPath(elements.grid, position, getCellRenderOptions(result, position)),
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

async function handleSceneChange() {
  if (state.isAnimating) {
    elements.sceneSelect.value = state.currentSceneId;
    return;
  }

  const nextSceneId = elements.sceneSelect.value;
  try {
    await loadScene(nextSceneId);
  } catch (error) {
    elements.sceneSelect.value = state.currentSceneId;
    setErrorResult(error.message || "场景地图加载失败，请检查后端服务。");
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
    const scenes = await fetchScenes();
    state.scenes = scenes;
    renderSceneOptions(scenes);
    await loadScene(state.currentSceneId);
  } catch (error) {
    setErrorResult(error.message || "默认地图加载失败，请先启动后端服务。");
  }
}

elements.sceneSelect.addEventListener("change", handleSceneChange);
elements.modeObstacleButton.addEventListener("click", () => setMode(UI_MODES.obstacle));
elements.modeStartButton.addEventListener("click", () => setMode(UI_MODES.start));
elements.modeGoalButton.addEventListener("click", () => setMode(UI_MODES.goal));
elements.speedRange.addEventListener("input", updateSpeedLabel);
elements.searchButton.addEventListener("click", handleSearch);
elements.resetButton.addEventListener("click", handleReset);

initialize();
