# Repo Weave

Repo Weave is an MVP for interactive repository understanding. It accepts a GitHub repository URL, analyzes Python and JavaScript/TypeScript modules, and renders a dependency graph with summaries, entrypoint hints, and node-level reading suggestions.

## Structure

- `backend/` FastAPI API for repo ingestion, analysis, and node detail lookup
- `frontend/` Vite + React UI with graph exploration and node detail panel

## Backend

```bash
cd backend
python -m uvicorn app.main:app --reload
```

Core endpoints:

- `GET /health`
- `POST /analyze`
- `GET /node/{id}`

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Set `VITE_API_BASE_URL` if the API is not running on `http://localhost:8000`.

## Notes

- Supported languages: **Python** and **JS/TS**
- Analysis is **synchronous** and stored **in memory**
- Summaries are **heuristic** now, with a **pluggable backend seam** for future LLM enrichment
- Future builds can add search, clustering, async jobs, focus mode, richer parsing, and path highlighting
