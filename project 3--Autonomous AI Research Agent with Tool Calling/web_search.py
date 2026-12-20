"""Tool 1: real-time web search using DuckDuckGo (via the `ddgs` package)."""

from ddgs import DDGS
from langchain_core.tools import tool

import config


def search_web(query: str, max_results: int | None = None) -> str:
    """Run a DuckDuckGo search and return formatted text. Never raises."""
    query = (query or "").strip()
    if not query:
        return "Error: the search query was empty."

    limit = max_results or config.MAX_SEARCH_RESULTS
    try:
        results = list(DDGS().text(query, max_results=limit))
    except Exception as exc:  # network errors, rate limits, library errors
        return f"Error: web search failed ({type(exc).__name__}: {exc}). Try again later."

    if not results:
        return f"No results found for '{query}'. Try rephrasing the query."

    lines = [f"Found {len(results)} results for '{query}'."]
    for i, item in enumerate(results, start=1):
        title = item.get("title", "No title")
        snippet = item.get("body", "No description")
        url = item.get("href", "No URL")
        lines.append(f"\n[{i}] {title}\n    {snippet}\n    Source: {url}")
    return "\n".join(lines)


@tool("web_search")
def web_search_tool(query: str) -> str:
    """Search the internet for current, real-time information.

    Use this for recent news, latest developments, versions, or facts that may
    have changed recently. Input is a natural-language search query. Returns
    result titles, snippets and source URLs.
    """
    return search_web(query)
