# pip install ddgs yfinance langchain-core
from ddgs import DDGS            # purani library ho to: from duckduckgo_search import DDGS
from langchain_core.tools import tool
import yfinance as yf
from typing import TypedDict,Annotated
from langgraph.graph import StateGraph,START,END
class State(TypedDict):
    company_name:str
    symbol:str
    news:str
    target:str
    final:Annotated



def web_search(query: str, num_of_results: int = 5) -> str:
    """Search the web (DuckDuckGo). Returns title, description and URL."""
    try:
        results = list(
            DDGS().text(
                query=query,
                max_results=num_of_results,
                region="in-en",
                timelimit="m",
            )
        )
        if not results:
            return f"No results found for query: {query}"

        out = [f"Search results for '{query}':\n"]
        for i, r in enumerate(results, 1):
            out.append(
                f"{i}. **{r.get('title', 'No title')}**\n"
                f"{r.get('body', 'No description')}\n"
                f"{r.get('href', 'No URL')}\n"
            )
        return "\n".join(out)
    except Exception as e:
        return f"Search error: {e}"


def getebsearch(s: str) -> str:
    return web_search.invoke({"query": s})


def get_price_data(nse_symbol: str) -> dict:
    """Live-ish price + analyst targets (agar available ho). nse_symbol jaise 'RELIANCE'."""
    t = yf.Ticker(nse_symbol.upper() + ".NS")
    data = {"symbol": nse_symbol.upper()}
    try:
        h = t.history(period="5d")
        if not h.empty:
            data["last_close"] = round(float(h["Close"].iloc[-1]), 2)
            data["last_date"] = str(h.index[-1].date())
    except Exception as e:
        data["price_error"] = str(e)
    try:
        info = t.info
        data["target_mean"] = info.get("targetMeanPrice")
        data["target_high"] = info.get("targetHighPrice")
        data["target_low"] = info.get("targetLowPrice")
        data["analyst_count"] = info.get("numberOfAnalystOpinions")
    except Exception:
        pass
    return data



def company_snapshot(company: str, nse_symbol: str) -> str:
    price = get_price_data(nse_symbol)
    targets = getebsearch(f"{company} NSE share price target analyst")
    news = getebsearch(f"{company} latest news results")
    return f"PRICE DATA:\n{price}\n\nTARGETS SEARCH:\n{targets}\n\nNEWS SEARCH:\n{news}"