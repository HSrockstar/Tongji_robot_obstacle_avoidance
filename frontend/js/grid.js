function cellKey(row, col) {
  return `${row}-${col}`;
}

function coordinateKey(position) {
  return `${position[0]}-${position[1]}`;
}

function isSamePosition(left, right) {
  return left[0] === right[0] && left[1] === right[1];
}

function createCellOverlay(cell) {
  const arrow = document.createElement("span");
  arrow.className = "cell-arrow";
  cell.appendChild(arrow);

  const marker = document.createElement("span");
  marker.className = "cell-marker";
  cell.appendChild(marker);

  const cost = document.createElement("span");
  cost.className = "cell-cost";
  cell.appendChild(cost);
}

function setCellMarker(cell, text) {
  const marker = cell.querySelector(".cell-marker");
  if (marker) {
    marker.textContent = text;
  }
}

function clearSearchDetail(cell) {
  const arrow = cell.querySelector(".cell-arrow");
  const cost = cell.querySelector(".cell-cost");

  if (arrow) {
    arrow.textContent = "";
  }

  if (cost) {
    cost.textContent = "";
  }
}

function getParentArrow(position, parent) {
  if (!parent) {
    return "";
  }

  if (parent[0] === position[0] - 1 && parent[1] === position[1]) {
    return "\u2191";
  }

  if (parent[0] === position[0] + 1 && parent[1] === position[1]) {
    return "\u2193";
  }

  if (parent[0] === position[0] && parent[1] === position[1] - 1) {
    return "\u2190";
  }

  if (parent[0] === position[0] && parent[1] === position[1] + 1) {
    return "\u2192";
  }

  return "";
}

function formatNodeDetail(nodeDetail, detailKey) {
  if (!detailKey) {
    return "";
  }

  const detailValue = nodeDetail[detailKey];
  if (!Number.isFinite(detailValue)) {
    return "";
  }

  if (detailKey === "f_score") {
    return `f=${detailValue}`;
  }

  if (detailKey === "cost") {
    return `c=${detailValue}`;
  }

  return "";
}

function applySearchDetail(cell, position, nodeDetail, detailKey) {
  if (!nodeDetail) {
    return;
  }

  const arrow = cell.querySelector(".cell-arrow");
  const cost = cell.querySelector(".cell-cost");

  if (arrow) {
    arrow.textContent = getParentArrow(position, nodeDetail.parent);
  }

  if (cost) {
    cost.textContent = formatNodeDetail(nodeDetail, detailKey);
  }
}

function updateCellState(container, position, className, options = {}) {
  const cell = getCellElement(container, position);
  if (!cell) {
    return;
  }

  cell.classList.add(className);
  applySearchDetail(
    cell,
    position,
    options.nodeDetail ?? null,
    options.detailKey ?? null,
  );
}

function readPixelVariable(element, name, fallback) {
  const rawValue = getComputedStyle(element).getPropertyValue(name).trim();
  const parsedValue = Number.parseFloat(rawValue);
  return Number.isFinite(parsedValue) ? parsedValue : fallback;
}

function updateGridSizing(container, mapState) {
  const wrapper = container.parentElement;
  const boardLimit = readPixelVariable(
    document.documentElement,
    "--grid-board-size",
    620,
  );
  const panelWidth = wrapper?.parentElement?.clientWidth || boardLimit;
  const boardSize = Math.min(boardLimit, panelWidth);
  const gridGap = readPixelVariable(container, "--grid-gap", 2);
  const gridPadding = readPixelVariable(container, "--grid-padding", 10);
  const maxDimension = Math.max(mapState.rows, mapState.cols);
  const availableSize =
    boardSize - gridPadding * 2 - gridGap * (maxDimension - 1);
  const cellSize = Math.max(12, availableSize / maxDimension);

  if (wrapper) {
    wrapper.style.width = `${boardSize}px`;
    wrapper.style.height = `${boardSize}px`;
    wrapper.style.overflow = "hidden";
  }

  container.style.width = `${boardSize}px`;
  container.style.height = `${boardSize}px`;
  container.style.setProperty("--cell-size", `${cellSize}px`);
  container.style.setProperty("--cell-radius", `${Math.max(4, cellSize * 0.18)}px`);
  container.style.setProperty("--cell-arrow-size", `${Math.max(10, cellSize * 0.46)}px`);
  container.style.setProperty("--cell-marker-size", `${Math.max(7, cellSize * 0.28)}px`);
  container.style.setProperty("--cell-detail-size", `${Math.max(6, cellSize * 0.24)}px`);
  container.style.setProperty("--cell-detail-offset", `${Math.max(1, cellSize * 0.08)}px`);
  container.style.setProperty("--cell-detail-padding-x", `${Math.max(1, cellSize * 0.05)}px`);
}

export function renderGrid(container, mapState, onCellClick) {
  container.innerHTML = "";
  updateGridSizing(container, mapState);
  container.style.gridTemplateColumns = `repeat(${mapState.cols}, var(--cell-size))`;
  container.style.gridTemplateRows = `repeat(${mapState.rows}, var(--cell-size))`;

  const obstacleKeys = new Set(mapState.obstacles.map(coordinateKey));

  for (let row = 0; row < mapState.rows; row += 1) {
    for (let col = 0; col < mapState.cols; col += 1) {
      const cell = document.createElement("button");
      cell.type = "button";
      cell.className = "cell";
      cell.dataset.row = String(row);
      cell.dataset.col = String(col);
      cell.dataset.key = cellKey(row, col);
      createCellOverlay(cell);

      if (obstacleKeys.has(cell.dataset.key)) {
        cell.classList.add("obstacle");
      }

      if (isSamePosition([row, col], mapState.start)) {
        cell.classList.add("start");
        setCellMarker(cell, "S");
      } else if (isSamePosition([row, col], mapState.goal)) {
        cell.classList.add("goal");
        setCellMarker(cell, "E");
      }

      cell.addEventListener("click", () => onCellClick(row, col));
      container.appendChild(cell);
    }
  }
}

export function resetSearchClasses(container) {
  container.querySelectorAll(".cell").forEach((cell) => {
    cell.classList.remove("visited", "path");
    clearSearchDetail(cell);
  });
}

export function markVisited(container, position, options = {}) {
  updateCellState(container, position, "visited", options);
}

export function markPath(container, position, options = {}) {
  updateCellState(container, position, "path", options);
}

export function getCellElement(container, position) {
  const key = cellKey(position[0], position[1]);
  return container.querySelector(`[data-key="${key}"]`);
}

export function isCellEditable(position, mapState) {
  return (
    !isSamePosition(position, mapState.start) &&
    !isSamePosition(position, mapState.goal)
  );
}

export function isSameCoordinate(left, right) {
  return isSamePosition(left, right);
}
