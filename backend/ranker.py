import re
from datetime import datetime,timezone
from backend.models import ResearchResult
import math

def ranked_results(query: str, articles: list[ResearchResult]) -> list[ResearchResult]:
    for article in articles:
        stored_relevance = calculate_relevance(query,article.title)
        stored_recency = calculate_recency(article.published_at)

       
        weighted_score = calculate_weighted_score(stored_relevance, stored_recency)
        article.score = weighted_score
     
         # sort articles by score in descending order
    ranked_articles = sorted(articles, key=lambda article: article.score, reverse=True) 

    return ranked_articles

def tokenize(text: str) -> set[str]:
    lower_cased_text = text.lower()
    tokens = re.findall(r"[a-z0-9]+[+#]*", lower_cased_text) # token pattern: match alphanumeric characters and optional trailing '#' or '+'
    result = set(tokens)
    return result


def calculate_relevance(query: str, title: str) -> float:
    tokenized_query = tokenize(query)
    
     # guard check to avoid division by zero
    if len(tokenized_query) == 0:
         return 0.0 
    
    tokenized_title = tokenize(title)

    common_tokens = tokenized_query & tokenized_title
   
    matches = len(common_tokens)
   
    relevance_score = (matches / len(tokenized_query) * 100) 
    return relevance_score 


SECONDS_PER_DAY = 86400

def calculate_recency(published_at: datetime | None, half_life: int = 365) -> float:

    if half_life <= 0:
        raise ValueError("Half-life must be a positive integer.")
    
    if published_at is None:
       return 0.0
    
    current_time = datetime.now(timezone.utc)
    
    if published_at > current_time:
        return 100.0
    
   
    days_ago = current_time - published_at
    elapsed_seconds = days_ago.total_seconds()

    fraction_days = elapsed_seconds / SECONDS_PER_DAY 
   

     # calculate the recency score using exponential decay formula
    recency_score = 100 * 0.5 ** (fraction_days / half_life)
    return recency_score

def calculate_weighted_score(relevance_score: float, recency_score: float, relevance_weight: float = 0.7, recency_weight: float = 0.3) -> float:

  if not (0.0 <= relevance_weight <= 1.0 and 0.0 <= recency_weight <= 1.0 ):
    raise ValueError("Recency weight and Relevance weight must be between 0 and 1.")

  # guard check to ensure the sum of weights equals 1
  if not math.isclose(recency_weight + relevance_weight, 1):
      raise ValueError("Sum of both weights must equal exactly to 1")
  
  score = (recency_score * recency_weight ) + (relevance_score * relevance_weight)
  return score




