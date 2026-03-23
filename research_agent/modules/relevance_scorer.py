from typing import List
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from research_agent.models import Paper
from research_agent import config

_model = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(config.EMBEDDING_MODEL)
    return _model


def score_and_rank(query: str, papers: List[Paper], top_n: int = None) -> List[Paper]:
    """Embed query + abstracts, rank by cosine similarity."""
    if not papers:
        return []

    model = _get_model()
    top_n = top_n or config.TOP_N_PAPERS

    texts = [p.abstract for p in papers]
    query_emb = model.encode([query])
    paper_embs = model.encode(texts, batch_size=32, show_progress_bar=False)

    scores = cosine_similarity(query_emb, paper_embs)[0]

    for paper, score, emb in zip(papers, scores, paper_embs):
        paper.relevance_score = float(score)
        paper.embedding = emb.tolist()

    ranked = sorted(papers, key=lambda p: p.relevance_score, reverse=True)
    print(f"[RelevanceScorer] Returning top {top_n} of {len(ranked)} papers")
    return ranked[:top_n]
