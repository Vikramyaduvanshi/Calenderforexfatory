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
    return web_search.invoke({"query": s})


SUFFIXES = [(".NS", "NSE"), (".BO", "BSE")]


def _search_symbols(query: str) -> list[str]:
    """Company ke naam se Yahoo par NSE/BSE symbols dhundho (yfinance ka naya version chahiye)."""
    try:
        quotes = yf.Search(query, max_results=8).quotes
    except Exception:
        return []
    return [q["symbol"] for q in quotes if q.get("symbol", "").endswith((".NS", ".BO"))]


def get_price_data(symbol: str, company: str = "") -> dict:
    """NSE, phir BSE, phir naam se search. symbol jaise 'RELIANCE' ya BSE code '532541'."""
    sym = symbol.upper().strip()

    candidates = []
    if sym.endswith((".NS", ".BO")):
        candidates.append(sym)
    else:
        candidates += [sym + suffix for suffix, _ in SUFFIXES]
    candidates += _search_symbols(company or sym)

    seen = set()
    for cand in candidates:
        if cand in seen:
            continue
        seen.add(cand)
        try:
            t = yf.Ticker(cand)
            h = t.history(period="5d")
            if h.empty:
                continue

            data = {
                "symbol": cand,
                "exchange": "NSE" if cand.endswith(".NS") else "BSE",
                "last_close": round(float(h["Close"].iloc[-1]), 2),
                "last_date": str(h.index[-1].date()),
            }
            try:
                info = t.info
                data["matched_name"] = info.get("longName") or info.get("shortName")
                data["target_mean"] = info.get("targetMeanPrice")
                data["target_high"] = info.get("targetHighPrice")
                data["target_low"] = info.get("targetLowPrice")
                data["analyst_count"] = info.get("numberOfAnalystOpinions")
            except Exception:
                pass

            return {k: v for k, v in data.items() if v is not None}   # None wale fields model ko mat dikhao
        except Exception:
            continue

    return {
        "symbol": sym,
        "price_error": "Price not found on Yahoo for NSE/BSE. The company may be unlisted, an SME, or the symbol is wrong.",
    }





MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def search_retry(q: str, tries: int = 2) -> str:
    for _ in range(tries):
        r = getebsearch(q)
        if not r.startswith(("Search error", "No results")):
            return r
        time.sleep(2)
    return "NOT AVAILABLE (search failed)."


def clean_snippets(text: str, today: date | None = None) -> str:
    today = today or date.today()
    fy_now = (today.year + 1 if today.month >= 4 else today.year) % 100
    keep = []
    for b in re.split(r"\n(?=\d+\. \*\*)", text):
        # purane financial year ka zikr -> hatao
        fys = [int(x) for x in re.findall(r"FY\s?(\d{2})", b, flags=re.I)]
        if fys and max(fys) < fy_now:
            continue
        # "as of April 2026" jaisa 2 mahine se purana price -> hatao
        stale = False
        for mon, yr in re.findall(r"as of ([A-Za-z]{3})[a-z]*\.?\s+(\d{4})", b, flags=re.I):
            m = MONTHS.get(mon.lower())
            if m and (today.year - int(yr)) * 12 + (today.month - m) > 2:
                stale = True
        if stale:
            continue
        # stop-loss aur "traders can buy" jaise trade calls nikalo
        b = re.sub(r"stop[\s-]?loss\s*(?:Rs\.?\s*)?[\d,\.]+", "", b, flags=re.I)
        b = re.sub(r"[^.]*\b(?:traders|investors)\s+can\s+(?:buy|sell)\b[^.]*\.", "", b, flags=re.I)
        keep.append(b)
    return "\n".join(keep)


def company_snapshot(company: str, language: str) -> dict:
    system_prompt = f"""
The data below was fetched from the internet for {company} and may contain junk, duplicates, outdated items and unrelated companies. Ignore the junk and explain the relevant, recent information about {company} clearly to a retail investor.

- Use ONLY the given data; add no numbers or facts of your own, and quote numbers, dates and ratings exactly. If something is missing, say it was not found.
- There is no live price: quote a snippet's price only with its own date, never as the current price. Report each source's target separately (a range only if the data states one), and if sources disagree, say so. Skip old quarters or fiscal years.
- 
Reply must in {language} (a must), ONE paragraph , plain text only. Today is {date.today():%d %B %Y}.
""".strip()

    targets = clean_snippets(search_retry(f"{company} NSE share price analyses financial price target"))
    news = clean_snippets(search_retry(f"{company} latest news results"))

    finalres = f"TARGETS SEARCH:\n{targets}\n\nNEWS SEARCH:\n{news}"[:7000]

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
  