# pip install ddgs yfinance langchain-core
from ddgs import DDGS            # purani library ho to: from duckduckgo_search import DDGS
from langchain_core.tools import tool
import yfinance as yf


import re
import time
from datetime import date

from openai import OpenAI


import os

groq_key= os.getenv("GROQ_API_KEY")

client= OpenAI(
    api_key =groq_key,
    base_url = "https://api.groq.com/openai/v1"
)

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

def getebsearch(s: str) -> str:
    res=web_search.invoke({"query": s})
    if "No results found" in res:
        res= web_search.invoke(s)
        print("no result in if")
    return res    








def company_snapshot(company: str, language: str) -> dict:
    system_prompt = f"""
The data below was fetched from the internet for {company} and may contain junk, duplicates, outdated items and unrelated companies. Ignore the junk and explain the relevant, recent information about {company} clearly to a retail investor.

- Use ONLY the given data; add no numbers or facts of your own, and quote numbers, dates and ratings exactly. If something is missing, say it was not found.
- There is no live price: quote a snippet's price only with its own date, never as the current price. Report each source's target separately (a range only if the data states one), and if sources disagree, say so. Skip old quarters or fiscal years.
- 
Reply must in {language} (a must), ONE paragraph , plain text only. Today is {date.today():%d %B %Y}.
""".strip()

    targets = getebsearch(f"{company} NSE share price analyses financial price target")
   

    finalres = f"TARGETS SEARCH:\n{targets}"
    res = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        temperature=0.2,
        max_tokens=1000,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": finalres + "\n\nRemember: ONE paragraph, plain text, use only the data above."},
        ],
    )
    analysed = (res.choices[0].message.content or "").strip()
    return {"original": finalres, "analysed": analysed + "\n\nYeh sirf jaankari hai, investment advice nahi."}
  