"""
JARVIS Web Search — Uses DuckDuckGo for free, no-API-key web search.
"""

from duckduckgo_search import DDGS


def search(query: str, max_results: int = 3) -> str:
    """
    Search the web using DuckDuckGo and return a brief summary.
    
    Args:
        query: The search query string.
        max_results: Number of results to fetch (default 3).
    
    Returns:
        A brief summary string of the top results.
    """
    if not query or not query.strip():
        return "No search query provided, sir."

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))

        if not results:
            return f"No results found for '{query}', sir."

        # Build a concise summary from the top results
        summaries = []
        for i, r in enumerate(results, 1):
            title = r.get("title", "No title")
            body = r.get("body", "")
            # Truncate body to keep it brief
            if len(body) > 80:
                body = body[:80].rsplit(" ", 1)[0] + "..."
            summaries.append(f"{i}. {title}: {body}")

        return " ".join(summaries)

    except Exception as e:
        error_msg = str(e).lower()
        if "connect" in error_msg or "network" in error_msg or "timeout" in error_msg:
            return "I'm offline, sir. Can't search right now."
        print(f"[SEARCH] ✗ Error: {e}")
        return f"Search failed, sir. {str(e)[:50]}"


# ─── Quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    print("Testing JARVIS Search...")
    result = search("Python programming language")
    print(f"Results: {result}")
