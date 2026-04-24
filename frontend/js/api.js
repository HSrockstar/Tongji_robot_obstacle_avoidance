import { API_BASE_URL } from "./config.js";

async function parseResponse(response) {
  const data = await response.json();

  if (!response.ok) {
    const message = data.detail || "请求失败，请检查后端服务。";
    throw new Error(message);
  }

  return data;
}

export async function fetchScenes() {
  const response = await fetch(`${API_BASE_URL}/api/scenes`);
  return parseResponse(response);
}

export async function fetchMap(sceneId = "basic") {
  const params = new URLSearchParams({ scene_id: sceneId });
  const response = await fetch(`${API_BASE_URL}/api/map?${params.toString()}`);
  return parseResponse(response);
}

export async function runSearch(payload) {
  const response = await fetch(`${API_BASE_URL}/api/search`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  return parseResponse(response);
}
