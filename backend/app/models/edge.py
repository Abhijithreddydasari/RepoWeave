from pydantic import BaseModel


class RepoEdge(BaseModel):
    source: str
    target: str
    type: str = "dependency"
