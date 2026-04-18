from app.analyzer.parser import ParsedRepository
from app.analyzer.summarizer import HeuristicSummarizer
from app.models.edge import RepoEdge
from app.models.graph import GraphResponse, RepoMetadata
from app.models.node import RepoNode


class GraphBuilder:
    def __init__(self, summarizer: HeuristicSummarizer) -> None:
        self.summarizer = summarizer

    def build(self, parsed: ParsedRepository, repo_name: str, repo_url: str = "https://github.com/example/example") -> GraphResponse:
        incoming: dict[str, set[str]] = {path: set() for path in parsed.files}
        edges: list[RepoEdge] = []

        for path, parsed_file in parsed.files.items():
            for dependency in sorted(parsed_file.imports):
                if dependency not in parsed.files:
                    continue
                incoming[dependency].add(path)
                edges.append(RepoEdge(source=path, target=dependency))

        nodes: list[RepoNode] = []
        for path, parsed_file in parsed.files.items():
            summary_result = self.summarizer.summarize(parsed_file)
            depends_on = sorted(dep for dep in parsed_file.imports if dep in parsed.files)
            used_by = sorted(incoming[path])
            importance = round(len(depends_on) * 1.0 + len(used_by) * 1.5 + (2.0 if summary_result.is_entrypoint else 0.0), 2)
            read_next = self._read_next(depends_on, used_by, path)
            nodes.append(
                RepoNode(
                    id=path,
                    name=path.rsplit("/", 1)[-1],
                    path=path,
                    type=summary_result.role,
                    summary=summary_result.summary,
                    importance_score=importance,
                    depends_on=depends_on,
                    used_by=used_by,
                    read_next=read_next,
                    is_entrypoint=summary_result.is_entrypoint,
                )
            )

        nodes.sort(key=lambda node: (-node.importance_score, node.id))
        return GraphResponse(
            repo=RepoMetadata(name=repo_name, url=repo_url),
            nodes=nodes,
            edges=edges,
            entrypoints=[node.id for node in nodes if node.is_entrypoint],
            counts={"nodes": len(nodes), "edges": len(edges)},
        )

    def _read_next(self, depends_on: list[str], used_by: list[str], current_path: str) -> list[str]:
        suggestions = [path for path in depends_on + used_by if path != current_path]
        seen: set[str] = set()
        ordered: list[str] = []
        for suggestion in suggestions:
            if suggestion not in seen:
                seen.add(suggestion)
                ordered.append(suggestion)
        return ordered[:3]
