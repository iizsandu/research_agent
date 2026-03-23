import json
from typing import List
from research_agent.models import Paper
from research_agent.modules.llm_client import call_llm

GAP_PROMPT = """You are a research analyst identifying gaps in the literature.

Given these research summaries:
{summaries}

Answer these questions:
1. What are the common limitations across these papers?
2. What problems remain unsolved?
3. What improvements are needed for real-world deployment?

Return ONLY a valid JSON array of gap strings:
["gap 1", "gap 2", "gap 3", ...]"""


def analyze_gaps(papers: List[Paper]) -> List[str]:
    """Identify research gaps from extracted paper insights."""
    summaries = "\n\n".join(
        f"- Title: {p.title}\n"
        f"  Problem: {p.extracted_insights.get('problem', 'N/A')}\n"
        f"  Limitations: {p.extracted_insights.get('limitations', 'N/A')}"
        for p in papers if p.extracted_insights
    )[:4000]

    try:
        response = call_llm(GAP_PROMPT.format(summaries=summaries))
        start = response.find("[")
        end = response.rfind("]") + 1
        if start != -1 and end > start:
            return json.loads(response[start:end])
    except Exception as e:
        print(f"[GapAnalyzer] Failed: {e}")

    return []
