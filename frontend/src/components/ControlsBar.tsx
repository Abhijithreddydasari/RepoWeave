import type { GraphFilters, NodeType } from "../types/graph";

interface ControlsBarProps {
  filters: GraphFilters;
  onFiltersChange: (filters: GraphFilters) => void;
}

const nodeTypes: Array<GraphFilters["nodeType"]> = ["all", "entrypoint", "module", "utility", "config", "test"];

export default function ControlsBar({ filters, onFiltersChange }: ControlsBarProps) {
  return (
    <section className="controls-bar">
      <label>
        Node type
        <select
          aria-label="Node type"
          value={filters.nodeType}
          onChange={(event) =>
            onFiltersChange({
              ...filters,
              nodeType: event.target.value as GraphFilters["nodeType"],
            })
          }
        >
          {nodeTypes.map((nodeType) => (
            <option key={nodeType} value={nodeType}>
              {nodeType}
            </option>
          ))}
        </select>
      </label>

      <label>
        Graph depth
        <input
          aria-label="Graph depth"
          type="range"
          min="1"
          max="4"
          value={filters.depth}
          onChange={(event) =>
            onFiltersChange({
              ...filters,
              depth: Number(event.target.value),
            })
          }
        />
        <span>{filters.depth}</span>
      </label>

      <label>
        Direction
        <select
          aria-label="Dependency direction"
          value={filters.direction}
          onChange={(event) =>
            onFiltersChange({
              ...filters,
              direction: event.target.value as GraphFilters["direction"],
            })
          }
        >
          <option value="both">both</option>
          <option value="incoming">incoming</option>
          <option value="outgoing">outgoing</option>
        </select>
      </label>
    </section>
  );
}
