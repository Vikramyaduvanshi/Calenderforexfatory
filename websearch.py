
from ddgs import DDGS
from langchain_core.tools import tool



@tool
def web_search(query: str, num_of_results: int = 3) -> str:
    """
    Search DuckDuckGo.

    Args:
        query: Search query string.
        num_of_results: Number of results to return (default=10).

    Returns:
        Formatted search results with title, description and URL.
    """
    try:
        results = list(
            DDGS().text(
                query=query,
                max_results=num_of_results,
                region="us-en",
                timelimit="d",
                backend="google,bing,yahoo,brave,duckduckgo"   # or "bing", "wikipedia"
            )
        )

        if not results:
            return f"No results found for query: {query}"

        formatted_result = [f"Search results for '{query}':\n"]

        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            body = result.get("body", "No description")
            href = result.get("href", "No URL")

            formatted_result.append(
                f"{i}. **{title}**\n"
                f"{body}\n"
                f"{href}\n"
            )

        return "\n".join(formatted_result)

    except Exception as e:
        return f"Search error: {str(e)}"



def getebsearch(s:str)->str:
    res= web_search.invoke({"query": s})
    return res

