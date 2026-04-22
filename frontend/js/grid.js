function cellKey(row, col) {
  return `${row}-${col}`;
}

function coordinateKey(position) {
  return `${position[0]}-${position[1]}`;
}

function isSamePosition(left, right) {
  return left[0] === right[0] && left[1] === right[1];
}

export function renderGrid(container, mapState, onCellClick) {
  container.innerHTML = "";
  container.style.gridTemplateColumns = `repeat(${mapState.cols}, var(--cell-size))`;

  const obstacleKeys = new Set(mapState.obstacles.map(coordinateKey));

  for (let row = 0; row < mapState.rows; row += 1) {
    for (let col = 0; col < mapState.cols; col += 1) {
      const cell = document.createElement("button");
      cell.type = "button";
      cell.className = "cell";
      cell.dataset.row = String(row);
      cell.dataset.col = String(col);
      cell.dataset.key = cellKey(row, col);

      if (obstacleKeys.has(cell.dataset.key)) {
        cell.classList.add("obstacle");
      }

      if (isSamePosition([row, col], mapState.start)) {
        cell.classList.add("start");
        cell.textContent = "S";
      } else if (isSamePosition([row, col], mapState.goal)) {
        cell.classList.add("goal");
        cell.textContent = "E";
      }

      cell.addEventListener("click", () => onCellClick(row, col));
      container.appendChild(cell);
    }
  }
}

export function resetSearchClasses(container) {
  container.querySelectorAll(".cell.visited, .cell.path").forEach((cell) => {
    cell.classList.remove("visited", "path");
  });
}

export function markVisited(container, position) {
  const cell = getCellElement(container, position);
  if (cell) {
    cell.classList.add("visited");
  }
}

export function markPath(container, position) {
  const cell = getCellElement(container, position);
  if (cell) {
    cell.classList.add("path");
  }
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
