from pydantic import BaseModel, Field


class RepoNode(BaseModel):
    id: str
    name: str
    path: str
    type: str
    summary: str
    importance_score: float = Field(ge=0)
    depends_on: list[str]
    used_by: list[str]
    read_next: list[str]
    is_entrypoint: bool = False


class NodeDetail(RepoNode):
    pass
