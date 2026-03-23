from research_agent.adapters.semantic_scholar import SemanticScholarAdapter
from research_agent.adapters.arxiv import ArxivAdapter
from research_agent.adapters.openalex import OpenAlexAdapter
from research_agent.adapters.core import CoreAdapter
from research_agent.adapters.google_scholar import GoogleScholarAdapter

ADAPTER_MAP = {
    "semantic_scholar": SemanticScholarAdapter,
    "arxiv": ArxivAdapter,
    "openalex": OpenAlexAdapter,
    "core": CoreAdapter,
    "google_scholar": GoogleScholarAdapter,
}
