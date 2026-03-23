import json
from typing import List
from research_agent.modules.llm_client import call_llm

PROMPT = """You are a research assistant. Given a user query, generate 4-6 semantically 
diverse search queries to maximize recall of relevant academic papers.

User query: "{query}"

Return a JSON array of strings only. No explanation.
Example: ["query 1", "query 2", "query 3"]"""


def expand_query(query: str) -> List[str]:
    """Use LLM to generate expanded query variants."""
    try:
        response = call_llm(PROMPT.format(query=query))
        # Extract JSON array from response
        start = response.find("[")
        end = response.rfind("]") + 1
        if start != -1 and end > start:
            variants = json.loads(response[start:end])
            return [query] + [v for v in variants if v != query]
    except Exception as e:
        print(f"[QueryExpander] LLM expansion failed: {e}, using original query.")
    return [query]
