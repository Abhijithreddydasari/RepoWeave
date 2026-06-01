import { useEffect, useMemo, useState } from "react";

import ControlsBar from "./components/ControlsBar";
import GraphView from "./components/GraphView";
import NodePanel from "./components/NodePanel";
import { analyzeRepository, fetchNode } from "./services/api";
import type { GraphFilters, GraphResponse, NodeDetail, RepoNode } from "./types/graph";
import "./styles.css";

const initialFilters: GraphFilters = {
  nodeType: "all",
  depth: 2,
  direction: "both",
};

function buildVisibleNodeIds(graph: GraphResponse, filters: GraphFilters, selectedNodeId: string | null): Set<string> {
  const allowedTypes = filters.nodeType === "all" ? null : new Set([filters.nodeType]);
  const filterByType = (node: RepoNode) => !allowedTypes || allowedTypes.has(node.type);

  if (!selectedNodeId) {
    return new Set(graph.nodes.filter(filterByType).map((node) => node.id));
  }

  const adjacency = new Map<string, Set<string>>();

  for (const node of graph.nodes) {
    adjacency.set(node.id, new Set());
  }

  for (const edge of graph.edges) {
    if (filters.direction === "both" || filters.direction === "outgoing") {
      adjacency.get(edge.source)?.add(edge.target);
    }
    if (filters.direction === "both" || filters.direction === "incoming") {
      adjacency.get(edge.target)?.add(edge.source);
    }
  }

  const visited = new Set<string>();
  const queue: Array<{ id: string; depth: number }> = [{ id: selectedNodeId, depth: 0 }];

  while (queue.length > 0) {
    const current = queue.shift();
    if (!current || visited.has(current.id) || current.depth > filters.depth) {
      continue;
    }
    visited.add(current.id);
    for (const next of adjacency.get(current.id) ?? []) {
      queue.push({ id: next, depth: current.depth + 1 });
    }
  }

  if (!allowedTypes) {
    return visited;
  }

  return new Set(
    [...visited].filter((nodeId) => {
      const node = graph.nodes.find((item) => item.id === nodeId);
      return node ? filterByType(node) : false;
    }),
  );
}

export default function App() {
  const [repoUrl, setRepoUrl] = useState("https://github.com/octocat/Hello-World");
  const [graph, setGraph] = useState<GraphResponse | null>(null);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [selectedNode, setSelectedNode] = useState<NodeDetail | null>(null);
  const [filters, setFilters] = useState<GraphFilters>(initialFilters);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleAnalyze(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsLoading(true);
    setError(null);

    try {
      const response = await analyzeRepository(repoUrl);
      setGraph(response);
      setFilters(initialFilters);
      setSelectedNode(null);
      setSelectedNodeId(null);
    } catch (caughtError) {
      setGraph(null);
      setSelectedNode(null);
      setSelectedNodeId(null);
      setError(caughtError instanceof Error ? caughtError.message : "Analysis failed");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    if (!selectedNodeId) {
      setSelectedNode(null);
      return;
    }

    const cachedNode = graph?.nodes.find((node) => node.id === selectedNodeId) ?? null;
    if (cachedNode) {
      setSelectedNode(cachedNode);
    }

    void fetchNode(selectedNodeId)
      .then((node) => setSelectedNode(node))
      .catch(() => {
        if (cachedNode) {
          setSelectedNode(cachedNode);
        }
      });
  }, [graph, selectedNodeId]);

  const visibleGraph = useMemo(() => {
    if (!graph) {
      return null;
    }
    const visibleIds = buildVisibleNodeIds(graph, filters, selectedNodeId);
    const nodes = graph.nodes.filter((node) => visibleIds.has(node.id));
    const edges = graph.edges.filter((edge) => visibleIds.has(edge.source) && visibleIds.has(edge.target));
    return { nodes, edges };
  }, [filters, graph, selectedNodeId]);

  const selectedNodeName = selectedNodeId ? graph?.nodes.find((node) => node.id === selectedNodeId)?.name ?? selectedNodeId : null;

  return (
    <main className="app-shell">
      <section className="hero">
        <p className="eyebrow">Repository understanding MVP</p>
        <h1>Code Atlas</h1>
        <p className="hero-copy">Paste a public GitHub repo, map the codebase, and follow the dependency graph to the files that matter first.</p>
      </section>

      <section className="workspace">
        <div className="main-column">
          <form className="analyze-form" onSubmit={handleAnalyze}>
            <label htmlFor="repo-url">GitHub repo URL</label>
            <input
              id="repo-url"
              aria-label="GitHub repo URL"
              value={repoUrl}
              onChange={(event) => setRepoUrl(event.target.value)}
              placeholder="https://github.com/owner/repo"
            />
            <button type="submit" disabled={isLoading}>
              {isLoading ? "Analyzing..." : "Analyze repo"}
            </button>
          </form>

          <ControlsBar filters={filters} onFiltersChange={setFilters} />

          {error ? <p className="status error">{error}</p> : null}

          {!graph && !error ? (
            <section className="empty-state">
              <h2>Ready to map a repository</h2>
              <p>Code Atlas will infer modules, dependency edges, entrypoints, and a suggested reading path once analysis completes.</p>
            </section>
          ) : null}

          {graph && visibleGraph ? (
            <>
              <section className="graph-summary">
                <div>
                  <h2>{graph.repo.name}</h2>
                  <p>{graph.counts.nodes} nodes</p>
                </div>
                <div>
                  <p>{graph.counts.edges} edges</p>
                  <p>Showing {visibleGraph.nodes.length} of {graph.nodes.length} nodes</p>
                </div>
              </section>

              <GraphView
                nodes={visibleGraph.nodes}
                edges={visibleGraph.edges}
                selectedNodeId={selectedNodeId}
                onSelectNode={setSelectedNodeId}
              />
            </>
          ) : null}
        </div>

        <div className="side-column">
          {selectedNodeName ? (
            <div className="focus-toolbar">
              <p className="selected-label">Focused node: {selectedNodeName}</p>
              <button type="button" onClick={() => setSelectedNodeId(null)}>
                Show all
              </button>
            </div>
          ) : null}
          <NodePanel node={selectedNode} />
        </div>
      </section>
    </main>
  );
}
