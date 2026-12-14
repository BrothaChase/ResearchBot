import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.models import SearchRequest
from backend.sources.arxiv import search_arxiv
from backend.sources.hackernews import search_hackernews

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)

app = FastAPI()
# allows the frontend to be served from the backend on any device if cloned
frontend_directory = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=frontend_directory), name="static")

@app.get("/")
def root():
    return FileResponse(frontend_directory / "index.html")


@app.get("/about")
def about():
    return {
        "sources": ["Hacker News", "arXiv"],
        "name": "Research bot",
        "version": "Test:1.0.0",
        "description": "Daily dose of research from various sources.",
    }


@app.post("/search")
def search(request: SearchRequest):
    hn_results = search_hackernews(request.query, request.limit)
    arxiv_results = search_arxiv(request.query, request.limit)

    return {
        "query": request.query,
        "limit": request.limit,
        "results": hn_results + arxiv_results,
    }
