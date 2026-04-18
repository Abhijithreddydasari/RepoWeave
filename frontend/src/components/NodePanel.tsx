import type { NodeDetail } from "../types/graph";

interface NodePanelProps {
  node: NodeDetail | null;
}

function renderList(items: string[]) {
  if (items.length === 0) {
    return <p className="muted">None</p>;
  }
  return (
    <ul>
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

export default function NodePanel({ node }: NodePanelProps) {
  if (!node) {
    return (
      <aside className="node-panel empty">
        <h2>Node details</h2>
        <p className="muted">Select a module in the graph to inspect its role, dependencies, and suggested reading order.</p>
      </aside>
    );
  }

  return (
    <aside className="node-panel">
      <h2>{node.name}</h2>
      <p className="muted">{node.path}</p>
      <p>{node.summary}</p>

      <dl className="node-metadata">
        <div>
          <dt>Role</dt>
          <dd>{node.type}</dd>
        </div>
        <div>
          <dt>Importance</dt>
          <dd>{node.importance_score}</dd>
        </div>
      </dl>

      <section>
        <h3>Depends on</h3>
        {renderList(node.depends_on)}
      </section>

      <section>
        <h3>Used by</h3>
        {renderList(node.used_by)}
      </section>

      <section>
        <h3>Read next</h3>
        {renderList(node.read_next)}
      </section>
    </aside>
  );
}
