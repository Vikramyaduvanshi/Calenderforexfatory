# pip install ddgs openai langchain-core
import asyncio
import os
from datetime import date

from ddgs import DDGS  # new package name (duckduckgo_search is deprecated)
from langchain_core.tools import tool
from openai import OpenAI

groq_key = os.getenv("GROQ_API_KEY")

client = OpenAI(
    api_key=groq_key,
    base_url="https://api.groq.com/openai/v1",
)


# ---------- Search ----------

def _ddg_search(query: str, num_of_results: int = 5, timelimit: str | None = "m") -> str:
    """Plain sync search function (DDGS is a blocking library)."""
    try:
        results = list(
            DDGS().text(
                query,
                max_results=num_of_results,
                region="in-en",
                timelimit=timelimit,
            )
        )

        if not results:
            return f"No results found for query: {query}"

        formatted = [f"Search results for '{query}':\n"]
        for i, r in enumerate(results, 1):
            formatted.append(
                f"{i}. **{r.get('title', 'No title')}**\n"
                f"{r.get('body', 'No description')}\n"
                f"{r.get('href', 'No URL')}\n"
            )
        return "\n".join(formatted)

    except Exception as e:
        return f"Search error: {str(e)}"


@tool
def web_search(query: str, num_of_results: int = 5) -> str:
    """
    Search DuckDuckGo.

    Args:
        query: Search query string.
        num_of_results: Number of results to return (default=5).

    Returns:
        Formatted search results with title, description and URL.
    """
    return _ddg_search(query, num_of_results)


async def getebsearch(query: str, num_of_results: int = 5) -> str:
    # Run the blocking search in a thread so it does not block the event loop
    res = await asyncio.to_thread(_ddg_search, query, num_of_results, "m")

    # Fallback: nothing in the last month -> retry with no time limit
    if res.startswith("No results found"):
        print("no result with timelimit, retrying without it")
        res = await asyncio.to_thread(_ddg_search, query, num_of_results, None)

    return res


# ---------- LLM analysis ----------

async def company_snapshot(company: str, language: str) -> dict:
    system_prompt = f"""
The data below was fetched from the internet for {company} and may contain junk, duplicates, outdated items and unrelated companies. Ignore the junk and explain the relevant, recent information about {company} clearly to a retail investor.

- Use ONLY the given data; add no numbers or facts of your own, and quote numbers, dates and ratings exactly. If something is missing, say it was not found.
- There is no live price: quote a snippet's price only with its own date, never as the current price. Report each source's target separately (a range only if the data states one), and if sources disagree, say so. Skip old quarters or fiscal years.
- Reply must be in {language} (a must), ONE paragraph, plain text only. Today is {date.today():%d %B %Y}.
""".strip()

    targets = await getebsearch(f"{company} share price target analyst", num_of_results=8)

    finalres = f"TARGETS SEARCH:\n{targets}"

    # The OpenAI client is sync, so run it in a thread
    res = await asyncio.to_thread(
        client.chat.completions.create,
        model="openai/gpt-oss-120b",
        temperature=0.2,
        max_tokens=1000,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": finalres
                + "\n\nRemember: ONE paragraph, plain text, use only the data above.",
            },
        ],
    )

    analysed = (res.choices[0].message.content or "").strip()
    return {
        "original": finalres,
        "analysed": analysed + "\n\nYeh sirf jaankari hai, investment advice nahi.",
    }