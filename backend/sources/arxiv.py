import httpx
import logging
import xml.etree.ElementTree as ET
from backend.models import ResearchResult
from datetime import datetime, UTC



ARXIV_SEARCH_URL = "https://export.arxiv.org/api/query"

logger = logging.getLogger(__name__) # recieve or create a logger

# helper to format user's query for accurate search & date filtering
def build_search_query(query:str) -> str:
   split_query_list = []
   
   split_query = query.split()

   for word in split_query:
       split_query_list.append(f"all:{word}")
      
 
   joined_queries = " AND ".join(split_query_list)
      
# seperate keywords from the date condition with parenthesis
   return f"({joined_queries})"

async def search_arxiv(query: str, limit: int, cutoff_date: datetime | None = None):

    search_parameters = {
        "search_query": build_search_query(query),
        "start": 0,
        "max_results": limit
    }

   # format cutoff date if given
    if cutoff_date is not None: 
      current_date = datetime.now(UTC)
      formatted_cutoff_date = cutoff_date.strftime("%Y%m%d%H%M")
      formatted_current_date = current_date.strftime("%Y%m%d%H%M")

      search_parameters["search_query"] += f" AND submittedDate:[{formatted_cutoff_date} TO {formatted_current_date}]"

    print(search_parameters)
      
    try:
     async with httpx.AsyncClient() as client:
        response = await client.get(
          ARXIV_SEARCH_URL,
          params=search_parameters,
          timeout=15.0
      )
        response.raise_for_status()

    except httpx.TimeoutException:
           logger.warning("arXiv request timed out")
           return []

    except httpx.HTTPStatusError as error:
        logger.error("arXiv HTTP error: %s", error.response.status_code)
        return []

    except httpx.HTTPError as error:
           logger.error("arXiv request failed: %s", error)
           return []

   # Define the XML namespaces used in the response
    namespaces = {
        "atom": "http://www.w3.org/2005/Atom",
    }

    try:
        # Parse the XML response and extract the paper title
         root = ET.fromstring(response.text) # parse the XML response

    except ET.ParseError as error:
         logger.error("Invalid arXiv XML: %s", error)
         return []
    
    entries = root.findall("atom:entry", namespaces) # find all entries in the XML response

    results = []
    
    for entry in entries:
      
     # URL extraction
     id_element = entry.find("atom:id", namespaces)
     paper_url = None
    
     if id_element is not None and id_element.text:
        paper_url = id_element.text.strip()

     if not paper_url:
         continue
            

     # title extraction
     title_element = entry.find("atom:title", namespaces)
     title = "No title"
     
     if title_element is not None and title_element.text:
        cleaned_title = title_element.text.strip() 

        if cleaned_title:
          title = cleaned_title 
        
     
     
    # Author(s) extraction
     author_elements = entry.findall("atom:author", namespaces)
     authors = []

     for author in author_elements:
        name = None
        name_element = author.find("atom:name", namespaces)

        if name_element is not None and name_element.text:
            name = name_element.text.strip() #  change xml into string and strip whitespace from the author's name

        if name:       
             authors.append(name)

     if not authors:
         authors = ["Unknown"]

   

     # extract the published date
     published_element = entry.find("atom:published", namespaces)
     published_date = None

     if published_element is not None and published_element.text:
        cleaned_date = published_element.text.strip()

        if cleaned_date:
           published_date = cleaned_date
           published_date = datetime.fromisoformat(published_date.replace("Z", "+00:00")) # convert str to datetime object
           
     else:
           print("No Date")


 # adds the paper to the results list
     paper = ResearchResult(
      title=title,
       authors=authors,
       url=paper_url,
       source="arxiv",
       published_at=published_date,
       points=None,
        score=0
    )
     results.append(paper)
    

    return results


if __name__ == "__main__":
    print(build_search_query("python"))
    print(build_search_query("machine learning"))
    print(build_search_query("AI agents security"))
    print(build_search_query("machine   learning"))
    print(build_search_query("  python  "))