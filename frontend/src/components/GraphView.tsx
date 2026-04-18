import { Background, Controls, MiniMap, ReactFlow, type Edge, type Node } from "@xyflow/react";
import "@xyflow/react/dist/style.css";

import type { RepoEdge, RepoNode } from "../types/graph";

interface GraphViewProps {
  nodes: RepoNode[];
  edges: RepoEdge[];
  selectedNodeId: string | null;
  onSelectNode: (nodeId: string) => void;
}

const colorMap: Record<string, string> = {
  entrypoint: "#1d4ed8",
  module: "#0f766e",
  utility: "#7c3aed",
  config: "#b45309",
  test: "#be123c",
};

function toFlowNodes(nodes: RepoNode[], selectedNodeId: string | null): Node[] {
  return nodes.map((node, index) => ({
    id: node.id,
    position: {
      x: 80 + (index % 4) * 240,
      y: 60 + Math.floor(index / 4) * 170,
    },
    data: {
      label: (
        <div className="graph-node-label">
          <strong>{node.name}</strong>
          <span>{node.type}</span>
        </div>
      ),
    },
    style: {
      width: 150 + Math.min(node.importance_score, 10) * 8,
      borderRadius: 18,
      border: node.id === selectedNodeId ? "3px solid #111827" : "2px solid transparent",
      background: node.is_entrypoint ? "#dbeafe" : "#f8fafc",
      color: "#0f172a",
      boxShadow: `0 10px 30px ${colorMap[node.type]}22`,
      outline: `2px solid ${colorMap[node.type]}`,
      padding: 12,
    },
  }));
}

function toFlowEdges(edges: RepoEdge[]): Edge[] {
  return edges.map((edge) => ({
    id: `${edge.source}-${edge.target}`,
    source: edge.source,
    target: edge.target,
    animated: false,
    style: { stroke: "#64748b", strokeWidth: 1.5 },
  }));
}

export default function GraphView({ nodes, edges, selectedNodeId, onSelectNode }: GraphViewProps) {
  return (
    <div className="graph-shell">
      <div className="graph-list" aria-label="Graph node list">
        {nodes.map((node) => (
          <button
            key={node.id}
            type="button"
            className={node.id === selectedNodeId ? "node-chip selected" : "node-chip"}
            onClick={() => onSelectNode(node.id)}
          >
            {node.name}
          </button>
        ))}
      </div>

      <div className="graph-canvas">
        <ReactFlow
          fitView
          nodes={toFlowNodes(nodes, selectedNodeId)}
          edges={toFlowEdges(edges)}
          onNodeClick={(_, node) => onSelectNode(node.id)}
        >
          <MiniMap zoomable pannable />
          <Controls />
          <Background gap={18} color="#e2e8f0" />
        </ReactFlow>
      </div>
    </div>
  );
}
