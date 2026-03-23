from typing import List
from pymongo import MongoClient, UpdateOne
from research_agent.models import Paper
from research_agent import config

_client = None
_db = None


def _get_collection():
    global _client, _db
    if _client is None:
        _client = MongoClient(config.MONGO_URI)
        _db = _client[config.MONGO_DB]
    return _db["papers"]


def upsert_papers(papers: List[Paper]) -> None:
    """Upsert papers into MongoDB using paper_id as unique key."""
    if not papers:
        return
    col = _get_collection()
    col.create_index("paper_id", unique=True)
    col.create_index("doi", sparse=True)

    ops = [
        UpdateOne(
            {"paper_id": p.paper_id},
            {"$set": {
                "paper_id": p.paper_id,
                "title": p.title,
                "abstract": p.abstract,
                "authors": p.authors,
                "year": p.year,
                "url": p.url,
                "doi": p.doi,
                "source": p.source,
                "embedding": p.embedding,
                "extracted_insights": p.extracted_insights,
                "tags": p.tags,
                "relevance_score": p.relevance_score,
            }},
            upsert=True,
        )
        for p in papers
    ]
    result = col.bulk_write(ops)
    print(f"[Storage] Upserted {result.upserted_count} new, modified {result.modified_count} existing papers")
