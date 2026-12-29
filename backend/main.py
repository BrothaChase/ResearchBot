import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.models import SearchRequest
from backend.sources.arxiv import search_arxiv
from backend.sources.hackernews import search_hackernews
from backend.ranker import ranked_results
from backend.deduplicator import deduplicate_results
from backend.datefilter import calculate_cutoff_range
import asyncio

# logging configuration for the entire application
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

# concurrently search both sources and return results
@app.post("/search")
async def search(request: SearchRequest):
    cutoff_range = calculate_cutoff_range(request.date_range)
    
    coroutines = []

    if "hackernews" in request.sources:
        hn_coroutine = search_hackernews(request.query, request.limit, cutoff_range)
        coroutines.append(hn_coroutine)

    if "arxiv" in request.sources:
       arxiv_coroutine = search_arxiv(request.query, request.limit, cutoff_range)
       coroutines.append(arxiv_coroutine)
   
    search_results = await asyncio.gather(*coroutines)
        
    combined_lists = []
     
    for source in search_results:
           combined_lists.extend(source)


    unique_list = deduplicate_results(combined_lists)
    ranked_list = ranked_results(request.query,unique_list)
    
    return {
        "query": request.query,
        "limit": request.limit,
        "results": ranked_list,
  
    }


