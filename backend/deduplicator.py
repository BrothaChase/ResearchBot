from backend.models import ResearchResult

def deduplicate_results(articles: list[ResearchResult]) -> list[ResearchResult]:
    tracked_urls = set()
    unique_articles = []

    for article in articles:
     article_url = article.url

     if article_url in tracked_urls:
      continue
     
     tracked_urls.add(article_url)
     unique_articles.append(article)

    return unique_articles
