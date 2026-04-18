export type NodeType = "entrypoint" | "module" | "utility" | "config" | "test";

export interface RepoNode {
  id: string;
  name: string;
  path: string;
  type: NodeType;
  summary: string;
  importance_score: number;
  depends_on: string[];
  used_by: string[];
  read_next: string[];
  is_entrypoint: boolean;
}

export interface RepoEdge {
  source: string;
  target: string;
  type: "dependency";
}

export interface GraphResponse {
  repo: {
    name: string;
    url: string;
  };
  nodes: RepoNode[];
  edges: RepoEdge[];
  entrypoints: string[];
  counts: {
    nodes: number;
    edges: number;
  };
}

export type NodeDetail = RepoNode;

export interface GraphFilters {
  nodeType: "all" | NodeType;
  depth: number;
  direction: "both" | "incoming" | "outgoing";
}
