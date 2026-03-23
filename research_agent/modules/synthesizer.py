import json
from typing import List, Dict
from research_agent.models import Paper
from research_agent.modules.llm_client import call_llm

SYNTHESIS_PROMPT = """You are a research analyst. Given the following extracted insights from multiple papers, 
identify patterns and synthesize findings.

Insights:
{insights}

Return ONLY valid JSON with these keys:
{{
  "common_methods": ["list of frequently used methods/approaches"],
  "popular_datasets": ["list of commonly used datasets"],
  "trending_approaches": ["list of emerging or trending techniques"]
}}"""


def synthesize(papers: List[Paper]) -> Dict:
    """Aggregate insights across papers and identify patterns."""
    insights_text = "\n\n".join(
        f"Paper: {p.title}\n"
        f"Method: {p.extracted_insights.get('method', 'N/A')}\n"
        f"Dataset: {p.extracted_insights.get('dataset', 'N/A')}\n"
        f"Results: {p.extracted_insights.get('results', 'N/A')}"
        for p in papers if p.extracted_insights
    )[:4000]

    try:
        response = call_llm(SYNTHESIS_PROMPT.format(insights=insights_text))
        start = response.find("{")
        end = response.rfind("}") + 1
        if start != -1 and end > start:
            return json.loads(response[start:end])
    except Exception as e:
        print(f"[Synthesizer] Failed: {e}")

    return {"common_methods": [], "popular_datasets": [], "trending_approaches": []}
