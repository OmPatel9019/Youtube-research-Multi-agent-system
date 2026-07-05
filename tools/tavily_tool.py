import os
from langchain.tools import tool
from tavily import TavilyClient
from utils.parser import format_search_results
from utils.logger import get_logger

logger = get_logger(__name__)

_tavily_client = None


def get_tavily_client() -> TavilyClient:
    global _tavily_client
    if _tavily_client is None:
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise ValueError("TAVILY_API_KEY not set in environment")
        _tavily_client = TavilyClient(api_key=api_key)
    return _tavily_client


@tool("tavily_search", return_direct=False)
def tavily_search_tool(query: str) -> str:
    """
    Search the web for current, factual information on a topic using Tavily.
    Use this for finding recent news, statistics, trending topics, or general
    research on a subject before writing a YouTube script.
    Input should be a clear, specific search query string.
    """
    try:
        client = get_tavily_client()
        logger.info(f"Tavily search: {query}")
        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=6,
            include_answer=True,
        )
        results = response.get("results", [])
        answer = response.get("answer", "")

        output = ""
        if answer:
            output += f"Quick Answer: {answer}\n\n"
        output += "Search Results:\n" + format_search_results(results)
        return output
    except Exception as e:
        logger.error(f"Tavily search failed: {e}")
        return f"Search failed with error: {str(e)}"
