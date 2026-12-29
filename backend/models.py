from pydantic import BaseModel, Field
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

class SearchRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True) # strip whitespace from string fields

    query: str = Field(min_length= 1, max_length = 200)
    limit: int = Field(default= 10, ge= 1, le= 50)
    sources: set[Literal["hackernews", "arxiv"]] = Field(min_length=1, default_factory=lambda: {"hackernews", "arxiv" }) # default to all supported sources
    date_range: Literal["any","day","week","month","year"] = "any" # default to "any" date_range if none selected

class ResearchResult(BaseModel):
    title: str
    authors: list[str]
    url: str
    source: str
    published_at: datetime | None = None
    points: int | None = None
    score: float = 0.0
    