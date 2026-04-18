from fastapi import APIRouter, HTTPException

from app.models.graph import AnalyzeRequest, GraphResponse
from app.models.node import NodeDetail
from app.services.analysis_store import AnalysisStore
from app.services.analyzer_service import AnalyzerService
from app.services.repo_loader import RepoCloneError

router = APIRouter()
analysis_store = AnalysisStore()
analyzer_service = AnalyzerService(analysis_store=analysis_store)


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/analyze", response_model=GraphResponse)
def analyze_repo(payload: AnalyzeRequest) -> GraphResponse:
    try:
        graph = analyzer_service.analyze(str(payload.repo_url))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RepoCloneError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    analysis_store.set_graph(graph)
    return graph


@router.get("/node/{node_id}", response_model=NodeDetail)
def get_node(node_id: str) -> NodeDetail:
    node = analysis_store.get_node(node_id)
    if node is None:
        raise HTTPException(status_code=404, detail="Node not found.")
    return node
