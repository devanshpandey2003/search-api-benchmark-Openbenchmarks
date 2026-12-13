"""Search APIs under test. Each returns a ranked list of {url, title, text}."""
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()  # reads .env in the folder you run from

TOP_K = 5


def post(url, headers, body, retries=4):
    """POST with backoff on rate limits, server errors and network errors.
    Returns (json, seconds taken by the successful attempt)."""
    for attempt in range(retries):
        try:
            start = time.perf_counter()
            r = requests.post(url, headers=headers, json=body, timeout=90)
            elapsed = time.perf_counter() - start
            if r.status_code != 429 and r.status_code < 500:
                r.raise_for_status()
                return r.json(), elapsed
            error = f"HTTP {r.status_code}"
        except (requests.ConnectionError, requests.Timeout) as exc:
            error = str(exc)
        if attempt < retries - 1:
            time.sleep(2 ** attempt)
    raise RuntimeError(f"{url} failed after {retries} tries: {error}")


def tavily(query):
    data, secs = post(
        "https://api.tavily.com/search",
        {"Authorization": f"Bearer {os.environ['TAVILY_API_KEY']}"},
        {"query": query, "max_results": TOP_K, "search_depth": "basic"},
    )
    return [{"url": x["url"], "title": x.get("title"), "text": x.get("content") or ""}
            for x in data["results"]], secs


def firecrawl(query):
    data, secs = post(
        "https://api.firecrawl.dev/v2/search",
        {"Authorization": f"Bearer {os.environ['FIRECRAWL_API_KEY']}"},
        {"query": query, "limit": TOP_K},
    )
    return [{"url": x["url"], "title": x.get("title"), "text": x.get("description") or ""}
            for x in data["data"].get("web", [])], secs


def parallel(query):
    data, secs = post(
        "https://api.parallel.ai/v1/search",
        {"x-api-key": os.environ["PARALLEL_API_KEY"]},
        {"objective": query, "search_queries": [query[:200]]},
    )
    return [{"url": x["url"], "title": x.get("title"), "text": "\n".join(x.get("excerpts") or [])}
            for x in data["results"][:TOP_K]], secs


TOOLS = {"tavily": tavily, "firecrawl": firecrawl, "parallel": parallel}
KEYS = {"tavily": "TAVILY_API_KEY", "firecrawl": "FIRECRAWL_API_KEY", "parallel": "PARALLEL_API_KEY"}
