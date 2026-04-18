import type { GraphResponse, NodeDetail } from "../types/graph";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function parseResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const payload = (await response.json().catch(() => null)) as { detail?: string } | null;
    throw new Error(payload?.detail ?? "Request failed");
  }
  return (await response.json()) as T;
}

export async function analyzeRepository(repoUrl: string): Promise<GraphResponse> {
  const response = await fetch(`${API_BASE}/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ repo_url: repoUrl }),
  });
  return parseResponse<GraphResponse>(response);
}

export async function fetchNode(nodeId: string): Promise<NodeDetail> {
  const response = await fetch(`${API_BASE}/node/${encodeURIComponent(nodeId)}`);
  return parseResponse<NodeDetail>(response);
}
