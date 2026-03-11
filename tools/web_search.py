"""
Web search tool for performing web searches.

This tool uses a simple search API to find information on the web.
"""

from typing import List, Dict, Any
from agent import tool


@tool(
    name="web_search",
    description="Performs web searches and returns structured results with titles and URLs",
    parameters={
        "query": {
            "type": "string",
            "description": "The search query to execute",
            "required": True
        },
        "max_results": {
            "type": "number",
            "description": "Maximum number of results to return (default: 5)",
            "required": False,
            "default": 5
        }
    }
)
def web_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """
    Perform a web search and return structured results.
    
    Args:
        query: The search query string
        max_results: Maximum number of results to return (default: 5)
        
    Returns:
        List of search results, each containing:
        - title: The title of the result
        - url: The URL of the result
        - snippet: A brief description or snippet
        
    Note:
        This is a mock implementation for demonstration purposes.
        In a real implementation, this would use a search API like
        Google Custom Search, Bing Search API, or DuckDuckGo.
    """
    # Mock implementation - in production, this would call a real search API
    # For now, return mock results based on the query
    
    results = []
    for i in range(min(int(max_results), 10)):  # Cap at 10 results
        results.append({
            "title": f"Search result {i+1} for '{query}'",
            "url": f"https://example.com/result{i+1}?q={query.replace(' ', '+')}",
            "snippet": f"This is a mock search result snippet for query: {query}"
        })
    
    return results
