import xml.etree.ElementTree as ET
from typing import List
from research_agent.adapters.base import BaseSourceAdapter
from research_agent.models import Paper

NS = "http://www.w3.org/2005/Atom"


class ArxivAdapter(BaseSourceAdapter):
    BASE_URL = "http://export.arxiv.org/api/query"

    def search(self, query: str, max_results: int = 20) -> List[Paper]:
        papers = []
        try:
            resp = self._get_with_retry(
                self.BASE_URL,
                params={"search_query": f"all:{query}", "max_results": max_results},
            )
            root = ET.fromstring(resp.text)
            for entry in root.findall(f"{{{NS}}}entry"):
                arxiv_id = entry.find(f"{{{NS}}}id").text.strip()
                title = entry.find(f"{{{NS}}}title").text.strip()
                abstract = entry.find(f"{{{NS}}}summary").text.strip()
                authors = [
                    a.find(f"{{{NS}}}name").text
                    for a in entry.findall(f"{{{NS}}}author")
                ]
                published = entry.find(f"{{{NS}}}published").text[:4]
                doi_el = entry.find("{http://arxiv.org/schemas/atom}doi")
                doi = doi_el.text if doi_el is not None else None
                papers.append(Paper(
                    paper_id=f"arxiv_{arxiv_id.split('/')[-1]}",
                    title=title,
                    abstract=abstract,
                    authors=authors,
                    year=int(published),
                    url=arxiv_id,
                    doi=doi,
                    source="arxiv",
                ))
        except Exception as e:
            print(f"[arXiv] Error: {e}")
        return papers
