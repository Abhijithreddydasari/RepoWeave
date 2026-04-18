from app.models.graph import GraphResponse
from app.models.node import NodeDetail


class AnalysisStore:
    def __init__(self) -> None:
        self._graph: GraphResponse | None = None

    def set_graph(self, graph: GraphResponse) -> None:
        self._graph = graph

    def get_graph(self) -> GraphResponse | None:
        return self._graph

    def get_node(self, node_id: str) -> NodeDetail | None:
        if self._graph is None:
            return None
        for node in self._graph.nodes:
            if node.id == node_id:
                return NodeDetail(**node.model_dump())
        return None
