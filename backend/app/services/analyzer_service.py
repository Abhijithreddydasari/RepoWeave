from __future__ import annotations

import tempfile
from pathlib import Path

from app.analyzer.graph_builder import GraphBuilder
from app.analyzer.parser import RepositoryParser
from app.analyzer.summarizer import HeuristicSummarizer
from app.models.graph import GraphResponse
from app.services.analysis_store import AnalysisStore
from app.services.repo_loader import RepoLoader


class AnalyzerService:
    def __init__(
        self,
        repo_loader: RepoLoader | None = None,
        analysis_store: AnalysisStore | None = None,
    ) -> None:
        self.repo_loader = repo_loader or RepoLoader()
        self.analysis_store = analysis_store or AnalysisStore()
        self.graph_builder = GraphBuilder(HeuristicSummarizer())

    def analyze(self, repo_url: str) -> GraphResponse:
        normalized_url = self.repo_loader.validate_github_url(repo_url)
        with tempfile.TemporaryDirectory(prefix="code-atlas-") as tmp_dir:
            clone_dir = Path(tmp_dir) / "repo"
            repo_path = self.repo_loader.clone_repo(normalized_url, clone_dir)
            parsed = RepositoryParser(repo_path).parse()
            graph = self.graph_builder.build(
                parsed,
                repo_name=repo_path.name,
                repo_url=normalized_url,
            )
        self.analysis_store.set_graph(graph)
        return graph
