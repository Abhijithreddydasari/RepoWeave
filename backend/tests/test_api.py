from fastapi.testclient import TestClient

from app.main import app
from app.models.graph import GraphResponse, RepoMetadata
from app.models.node import NodeDetail, RepoNode
from app.models.edge import RepoEdge


def test_health_endpoint_returns_ok() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_and_get_node_endpoints(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    sample_graph = GraphResponse(
        repo=RepoMetadata(name="demo", url="https://github.com/octocat/Hello-World"),
        nodes=[
            RepoNode(
                id="app.py",
                name="app.py",
                path="app.py",
                type="entrypoint",
                summary="Application entrypoint.",
                importance_score=5.0,
                depends_on=["utils.py"],
                used_by=[],
                read_next=["utils.py"],
                is_entrypoint=True,
            ),
            RepoNode(
                id="utils.py",
                name="utils.py",
                path="utils.py",
                type="utility",
                summary="Utility helpers.",
                importance_score=3.0,
                depends_on=[],
                used_by=["app.py"],
                read_next=["app.py"],
                is_entrypoint=False,
            ),
        ],
        edges=[RepoEdge(source="app.py", target="utils.py", type="dependency")],
        entrypoints=["app.py"],
        counts={"nodes": 2, "edges": 1},
    )

    from app.api import routes

    monkeypatch.setattr(routes.analyzer_service, "analyze", lambda repo_url: sample_graph)
    monkeypatch.setattr(
        routes.analysis_store,
        "get_node",
        lambda node_id: NodeDetail(**sample_graph.nodes[0].model_dump()),
    )

    client = TestClient(app)

    analyze_response = client.post(
        "/analyze",
        json={"repo_url": "https://github.com/octocat/Hello-World"},
    )
    node_response = client.get("/node/app.py")

    assert analyze_response.status_code == 200
    assert analyze_response.json()["entrypoints"] == ["app.py"]
    assert node_response.status_code == 200
    assert node_response.json()["id"] == "app.py"
