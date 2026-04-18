from pydantic import BaseModel, HttpUrl

from app.models.edge import RepoEdge
from app.models.node import RepoNode


class RepoMetadata(BaseModel):
    name: str
    url: HttpUrl | str


class AnalyzeRequest(BaseModel):
    repo_url: HttpUrl | str


class GraphResponse(BaseModel):
    repo: RepoMetadata
    nodes: list[RepoNode]
    edges: list[RepoEdge]
    entrypoints: list[str]
    counts: dict[str, int]

    @property
    def repo_name(self) -> str:
        return self.repo.name
