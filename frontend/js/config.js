export const API_BASE_URL = "http://127.0.0.1:8000";

export const UI_MODES = {
  obstacle: "obstacle",
  start: "start",
  goal: "goal",
};

export const RESULT_PLACEHOLDER = {
  status: "等待开始",
  algorithm: "-",
  pathLength: "-",
  visitedCount: "-",
  runtime: "-",
};

export const SPEED_LABELS = [
  { threshold: 25, label: "较慢" },
  { threshold: 70, label: "中等" },
  { threshold: 100, label: "较快" },
];
