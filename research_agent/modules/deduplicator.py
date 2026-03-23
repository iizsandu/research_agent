from typing import List
from difflib import SequenceMatcher
from research_agent.models import Paper


def deduplicate(papers: List[Paper], title_threshold: float = 0.9) -> List[Paper]:
    """Remove duplicates using DOI (primary) and title similarity (fallback)."""
    seen_dois = set()
    seen_titles = []
    unique = []

    for paper in papers:
        # DOI-based dedup
        if paper.doi:
            doi_norm = paper.doi.lower().strip()
            if doi_norm in seen_dois:
                continue
            seen_dois.add(doi_norm)

        # Title similarity fallback
        title_norm = paper.title.lower().strip()
        is_dup = any(
            SequenceMatcher(None, title_norm, t).ratio() >= title_threshold
            for t in seen_titles
        )
        if is_dup:
            continue

        seen_titles.append(title_norm)
        unique.append(paper)

    print(f"[Deduplicator] {len(papers)} → {len(unique)} unique papers")
    return unique
