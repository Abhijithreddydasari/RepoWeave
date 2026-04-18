from app.analyzer.graph_builder import GraphBuilder
from app.analyzer.parser import ParsedFile, ParsedRepository
from app.analyzer.summarizer import HeuristicSummarizer


def test_graph_builder_creates_enriched_graph() -> None:
    parsed = ParsedRepository(
        files={
            "app.py": ParsedFile(
                path="app.py",
                imports={"utils.py"},
                functions=["main"],
                classes=[],
            ),
            "utils.py": ParsedFile(
                path="utils.py",
                imports=set(),
                functions=["format_name"],
                classes=[],
            ),
            "tests/test_utils.py": ParsedFile(
                path="tests/test_utils.py",
                imports={"utils.py"},
                functions=["test_format_name"],
                classes=[],
            ),
        }
    )

    graph = GraphBuilder(HeuristicSummarizer()).build(parsed, repo_name="demo")

    assert graph.repo_name == "demo"
    assert {node.id for node in graph.nodes} == {"app.py", "utils.py", "tests/test_utils.py"}
    assert ("app.py", "utils.py") in {(edge.source, edge.target) for edge in graph.edges}

    app_node = next(node for node in graph.nodes if node.id == "app.py")
    utils_node = next(node for node in graph.nodes if node.id == "utils.py")
    test_node = next(node for node in graph.nodes if node.id == "tests/test_utils.py")

    assert app_node.type == "entrypoint"
    assert app_node.is_entrypoint is True
    assert utils_node.used_by == ["app.py", "tests/test_utils.py"]
    assert test_node.type == "test"
    assert app_node.importance_score > test_node.importance_score
    assert app_node.read_next
