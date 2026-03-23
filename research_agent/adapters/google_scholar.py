from typing import List
from research_agent.adapters.base import BaseSourceAdapter
from research_agent.models import Paper
from research_agent import config
import requests


class GoogleScholarAdapter(BaseSourceAdapter):
    BASE_URL = "https://serpapi.com/search"

    def search(self, query: str, max_results: int = 20) -> List[Paper]:
        papers = []
        if not config.SERPAPI_KEY:
            print("[GoogleScholar] No SerpAPI key set, skipping.")
            return papers
        try:
            resp = self._get_with_retry(
                self.BASE_URL,
                params={
                    "engine": "google_scholar",
                    "q": query,
                    "num": max_results,
                    "api_key": config.SERPAPI_KEY,
                },
            )
            for item in resp.json().get("organic_results", []):
                snippet = item.get("snippet") or ""
                papers.append(Paper(
                    paper_id=f"gs_{item.get('result_id', '')}",
                    title=item.get("title", ""),
                    abstract=snippet,
                    authors=[
                        a.get("name", "")
                        for a in item.get("publication_info", {}).get("authors", [])
                    ],
                    year=None,
                    url=item.get("link", ""),
                    doi=None,
                    source="google_scholar",
                ))
        except Exception as e:
            print(f"[GoogleScholar] Error: {e}")
        return papers
