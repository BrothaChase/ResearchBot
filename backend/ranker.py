import re
from datetime import datetime,timezone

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
   
    percentage = (matches / len(tokenized_query) * 100) 
    return percentage 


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
