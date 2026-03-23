from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


@dataclass
class Paper:
    paper_id: str
    title: str
    abstract: str
    authors: List[str]
    year: Optional[int]
    url: str
    doi: Optional[str] = None
    source: Optional[str] = None
    embedding: List[float] = field(default_factory=list)
    extracted_insights: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    relevance_score: float = 0.0


@dataclass
class ResearchReport:
    query: str
    top_papers: List[Paper]
    trends: Dict[str, Any]
    gaps: List[str]
