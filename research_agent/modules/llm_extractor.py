import json
from typing import Dict, List
from research_agent.modules.llm_client import call_llm

EXTRACTION_PROMPT = """You are a research paper analyst. Extract structured information from the text below.

Paper text:
\"\"\"
{text}
\"\"\"

Return ONLY valid JSON with these exact keys:
{{
  "problem": "the core problem being addressed",
  "method": "the methodology or approach used",
  "dataset": "datasets used for evaluation",
  "results": "key findings and results",
  "limitations": "stated limitations or weaknesses"
}}"""


def extract_insights(paper_id: str, chunks: List[str]) -> Dict:
    """Extract structured insights from paper chunks using LLM."""
    # Use first 2 chunks to stay within token limits
    text = "\n\n".join(chunks[:2])[:3000]
    try:
        response = call_llm(EXTRACTION_PROMPT.format(text=text))
        start = response.find("{")
        end = response.rfind("}") + 1
        if start != -1 and end > start:
            return json.loads(response[start:end])
    except Exception as e:
        print(f"[LLMExtractor] Failed for {paper_id}: {e}")
    return {
        "problem": "", "method": "", "dataset": "",
        "results": "", "limitations": ""
    }
