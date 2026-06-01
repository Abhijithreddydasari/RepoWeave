import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import App from "./App";

vi.mock("./components/GraphView", () => ({
  default: ({
    nodes,
    onSelectNode,
  }: {
    nodes: Array<{ id: string; name: string }>;
    onSelectNode: (nodeId: string) => void;
  }) => (
    <div>
      {nodes.map((node) => (
        <button key={node.id} type="button" onClick={() => onSelectNode(node.id)}>
          {node.name}
        </button>
      ))}
    </div>
  ),
}));

const sampleGraph = {
  repo: { name: "demo", url: "https://github.com/octocat/demo" },
  nodes: [
    {
      id: "app.py",
      name: "app.py",
      path: "app.py",
      type: "entrypoint",
      summary: "Likely application entrypoint.",
      importance_score: 5,
      depends_on: ["utils.py"],
      used_by: [],
      read_next: ["utils.py"],
      is_entrypoint: true,
    },
    {
      id: "utils.py",
      name: "utils.py",
      path: "utils.py",
      type: "utility",
      summary: "Utility helpers.",
      importance_score: 3,
      depends_on: [],
      used_by: ["app.py"],
      read_next: ["app.py"],
      is_entrypoint: false,
    },
  ],
  edges: [{ source: "app.py", target: "utils.py", type: "dependency" }],
  entrypoints: ["app.py"],
  counts: { nodes: 2, edges: 1 },
};

const disconnectedGraph = {
  repo: { name: "wide-demo", url: "https://github.com/octocat/wide-demo" },
  nodes: [
    sampleGraph.nodes[0],
    {
      ...sampleGraph.nodes[1],
      id: "feature.py",
      name: "feature.py",
      path: "feature.py",
      used_by: [],
    },
    {
      ...sampleGraph.nodes[1],
      id: "helpers.py",
      name: "helpers.py",
      path: "helpers.py",
      used_by: [],
    },
  ],
  edges: [],
  entrypoints: ["app.py"],
  counts: { nodes: 3, edges: 0 },
};

describe("App", () => {
  it("submits a repo url and shows the graph summary", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(
        new Response(JSON.stringify(sampleGraph), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify(sampleGraph.nodes[0]), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    fireEvent.change(screen.getByLabelText(/github repo url/i), {
      target: { value: "https://github.com/octocat/demo" },
    });
    fireEvent.click(screen.getByRole("button", { name: /analyze repo/i }));

    await screen.findByRole("heading", { name: "demo" });
    expect(screen.getByText(/^2 nodes$/i)).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/analyze$/),
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("shows every analyzed node before the user focuses a selected node", async () => {
    const fetchMock = vi.fn().mockResolvedValueOnce(
      new Response(JSON.stringify(disconnectedGraph), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    fireEvent.change(screen.getByLabelText(/github repo url/i), {
      target: { value: "https://github.com/octocat/wide-demo" },
    });
    fireEvent.click(screen.getByRole("button", { name: /analyze repo/i }));

    await screen.findByRole("heading", { name: "wide-demo" });
    expect(screen.getByText(/showing 3 of 3 nodes/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /feature\.py/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /helpers\.py/i })).toBeInTheDocument();
  });

  it("opens node details when a node card is selected", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(
        new Response(JSON.stringify(sampleGraph), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify(sampleGraph.nodes[0]), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify(sampleGraph.nodes[0]), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    fireEvent.change(screen.getByLabelText(/github repo url/i), {
      target: { value: "https://github.com/octocat/demo" },
    });
    fireEvent.click(screen.getByRole("button", { name: /analyze repo/i }));
    await screen.findByRole("heading", { name: "demo" });

    fireEvent.click(screen.getByRole("button", { name: /app\.py/i }));

    await screen.findByRole("heading", { name: "app.py" });
    expect(screen.getByText(/likely application entrypoint/i)).toBeInTheDocument();
    expect(screen.getByText(/read next/i)).toBeInTheDocument();
  });

  it("returns from focused node view to the full graph", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(
        new Response(JSON.stringify(disconnectedGraph), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify(disconnectedGraph.nodes[0]), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    fireEvent.change(screen.getByLabelText(/github repo url/i), {
      target: { value: "https://github.com/octocat/wide-demo" },
    });
    fireEvent.click(screen.getByRole("button", { name: /analyze repo/i }));
    await screen.findByRole("heading", { name: "wide-demo" });

    fireEvent.click(screen.getByRole("button", { name: /app\.py/i }));
    await screen.findByText(/showing 1 of 3 nodes/i);

    fireEvent.click(screen.getByRole("button", { name: /show all/i }));

    await screen.findByText(/showing 3 of 3 nodes/i);
    expect(screen.getByRole("button", { name: /feature\.py/i })).toBeInTheDocument();
  });

  it("updates visible nodes when filters change", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(
        new Response(JSON.stringify(sampleGraph), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify(sampleGraph.nodes[0]), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        }),
      );
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    fireEvent.change(screen.getByLabelText(/github repo url/i), {
      target: { value: "https://github.com/octocat/demo" },
    });
    fireEvent.click(screen.getByRole("button", { name: /analyze repo/i }));
    await screen.findByRole("heading", { name: "demo" });

    fireEvent.change(screen.getByLabelText(/node type/i), {
      target: { value: "utility" },
    });

    await waitFor(() => {
      expect(screen.getByText(/showing 1 of 2 nodes/i)).toBeInTheDocument();
    });
  });

  it("shows an error state when analysis fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ detail: "boom" }), {
          status: 500,
          headers: { "Content-Type": "application/json" },
        }),
      ),
    );

    render(<App />);

    fireEvent.change(screen.getByLabelText(/github repo url/i), {
      target: { value: "https://github.com/octocat/demo" },
    });
    fireEvent.click(screen.getByRole("button", { name: /analyze repo/i }));

    await screen.findByText(/boom/i);
  });
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
