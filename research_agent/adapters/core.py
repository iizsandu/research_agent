from typing import List
from research_agent.adapters.base import BaseSourceAdapter
from research_agent.models import Paper
from research_agent import config


class CoreAdapter(BaseSourceAdapter):
    BASE_URL = "https://api.core.ac.uk/v3/search/works"
    # CORE free tier: 10 req/min = 1 req/6s
    request_delay: float = 6.0

    def search(self, query: str, max_results: int = 20) -> List[Paper]:
        papers = []
        if not config.CORE_API_KEY:
            print("[CORE] No API key set, skipping.")
            return papers
        try:
            resp = self._get_with_retry(
                self.BASE_URL,
                params={"q": query, "limit": max_results},
                headers={"Authorization": f"Bearer {config.CORE_API_KEY}"},
            )
            for item in resp.json().get("results", []):
                abstract = item.get("abstract") or ""
                if not abstract:
                    continue
                papers.append(Paper(
                    paper_id=f"core_{item.get('id', '')}",
                    title=item.get("title", ""),
                    abstract=abstract,
                    authors=[a.get("name", "") for a in item.get("authors", [])],
                    year=item.get("yearPublished"),
                    url=item.get("downloadUrl") or item.get("sourceFulltextUrls", [""])[0],
                    doi=item.get("doi"),
                    source="core",
                ))
        except Exception as e:
            err_str = str(e)
            if "500" in err_str or "Server Error" in err_str:
                print(f"[CORE] Server overloaded (500), skipping this query.")
            else:
                print(f"[CORE] Error: {e}")
        return papers
