from typing import List
from research_agent.adapters.base import BaseSourceAdapter
from research_agent.models import Paper


class SemanticScholarAdapter(BaseSourceAdapter):
    BASE_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
    FIELDS = "paperId,title,abstract,authors,year,externalIds,openAccessPdf"
    # Unauthenticated: 100 req/5min = ~1 req/3s to be safe
    request_delay: float = 1.5

    def search(self, query: str, max_results: int = 20) -> List[Paper]:
        papers = []
        try:
            resp = self._get_with_retry(
                self.BASE_URL,
                params={"query": query, "limit": max_results, "fields": self.FIELDS},
            )
            for item in resp.json().get("data", []):
                abstract = item.get("abstract") or ""
                if not abstract:
                    continue
                pdf_url = ""
                if item.get("openAccessPdf"):
                    pdf_url = item["openAccessPdf"].get("url", "")
                papers.append(Paper(
                    paper_id=f"ss_{item['paperId']}",
                    title=item.get("title", ""),
                    abstract=abstract,
                    authors=[a["name"] for a in item.get("authors", [])],
                    year=item.get("year"),
                    url=pdf_url or f"https://www.semanticscholar.org/paper/{item['paperId']}",
                    doi=item.get("externalIds", {}).get("DOI"),
                    source="semantic_scholar",
                ))
        except Exception as e:
            print(f"[SemanticScholar] Error: {e}")
        return papers
