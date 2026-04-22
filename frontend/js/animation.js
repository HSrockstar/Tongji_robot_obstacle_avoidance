function sleep(delay) {
  return new Promise((resolve) => {
    window.setTimeout(resolve, delay);
  });
}

function shouldSkip(position, start, goal) {
  return (
    (position[0] === start[0] && position[1] === start[1]) ||
    (position[0] === goal[0] && position[1] === goal[1])
  );
}

export async function playSearchAnimation({
  visitedOrder,
  path,
  start,
  goal,
  delay,
  markVisited,
  markPath,
  isLatestAnimation,
}) {
  for (const position of visitedOrder) {
    if (!isLatestAnimation()) {
      return false;
    }

    if (!shouldSkip(position, start, goal)) {
      markVisited(position);
      await sleep(delay);
    }
  }

  for (const position of path) {
    if (!isLatestAnimation()) {
      return false;
    }

    if (!shouldSkip(position, start, goal)) {
      markPath(position);
      await sleep(delay);
    }
  }

  return true;
}
