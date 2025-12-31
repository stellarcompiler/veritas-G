import json
from crewai_tools import tool
from serpapi import GoogleSearch
from veritas.config import Config, logger

@tool("serp_search_tool")
def serp_search_tool(query: str) -> str:
    """
    Search Google for the given query and return the top 5 results from both 
    'Top Stories' (news) and 'Organic Results'.
    Returns a JSON string containing a list of objects with 'title', 'link', 'source', and 'snippet'.
    """
    if not query:
        return json.dumps([])

    logger.info(f"Searching SERP for: {query}")
    
    try:
        params = {
            "engine": "google",
            "q": query,
            "api_key": Config.SERPAPI_API_KEY,
            "num": 4
        }
        
        search = GoogleSearch(params)
        results = search.get_dict()
        
        cleaned_results = []

        # 1. Extract Top Stories (News/Trending)
        top_stories = results.get("top_stories", [])
        for result in top_stories[:2]:
            cleaned_results.append({
                "category": "top_story",
                "title": result.get("title"),
                "link": result.get("link"),
                "source": result.get("source"),
                "snippet": result.get("date", "")
            })

        # 2. Extract Organic Results
        organic_results = results.get("organic_results", [])
        for result in organic_results[:2]:
            cleaned_results.append({
                "category": "organic",
                "title": result.get("title"),
                "link": result.get("link"),
                "source": "Google Search",
                "snippet": result.get("snippet")
            })
            
        logger.info(f"Found {len(cleaned_results)} total results.")
        return json.dumps(cleaned_results, indent=2)

    except Exception as e:
        logger.error(f"SERP Search failed: {e}")
        return json.dumps({"error": str(e)})