from typing import List
from research_agent.adapters.base import BaseSourceAdapter
from research_agent.models import Paper


class OpenAlexAdapter(BaseSourceAdapter):
    BASE_URL = "https://api.openalex.org/works"

    def search(self, query: str, max_results: int = 20) -> List[Paper]:
        papers = []
        try:
            resp = self._get_with_retry(
                self.BASE_URL,
                params={
                    "search": query,
                    "per-page": max_results,
                    "select": "id,title,abstract_inverted_index,authorships,publication_year,doi,open_access",
                },
                headers={"User-Agent": "ResearchAgent/2.0 (mailto:research@agent.ai)"},
            )
            for item in resp.json().get("results", []):
                abstract = self._reconstruct_abstract(item.get("abstract_inverted_index"))
                if not abstract:
                    continue
                authors = [
                    a["author"]["display_name"]
                    for a in item.get("authorships", [])
                    if a.get("author")
                ]
                oa_url = item.get("open_access", {}).get("oa_url") or ""
                papers.append(Paper(
                    paper_id=f"oa_{item['id'].split('/')[-1]}",
                    title=item.get("title", ""),
                    abstract=abstract,
                    authors=authors,
                    year=item.get("publication_year"),
                    url=oa_url or item.get("doi", ""),
                    doi=item.get("doi"),
                    source="openalex",
                ))
        except Exception as e:
            print(f"[OpenAlex] Error: {e}")
        return papers

    def _reconstruct_abstract(self, inverted_index: dict) -> str:
        if not inverted_index:
            return ""
        words = {}
        for word, positions in inverted_index.items():
            for pos in positions:
                words[pos] = word
        return " ".join(words[i] for i in sorted(words))
