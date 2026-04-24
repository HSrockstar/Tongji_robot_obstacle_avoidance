function sleep(delay) {
  return new Promise((resolve) => {
    window.setTimeout(resolve, delay);
  });
}

function isSamePosition(left, right) {
  return left[0] === right[0] && left[1] === right[1];
}

export async function playSearchAnimation({
  visitedOrder,
  path,
  start,
  delay,
  markVisited,
  markPath,
  isLatestAnimation,
}) {
  for (const position of visitedOrder) {
    if (!isLatestAnimation()) {
      return false;
    }

    markVisited(position);

    if (!isSamePosition(position, start)) {
      await sleep(delay);
    }
  }

  for (const position of path) {
    if (!isLatestAnimation()) {
      return false;
    }

    markPath(position);

    if (!isSamePosition(position, start)) {
      await sleep(delay);
    }
  }

  return true;
}
