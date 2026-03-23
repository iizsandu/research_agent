from typing import List, Dict
from research_agent.models import Paper, ResearchReport


def generate_report(report: ResearchReport) -> str:
    lines = []
    lines.append(f"# Research Intelligence Report")
    lines.append(f"**Query:** {report.query}\n")

    # Top papers
    lines.append("## Top Papers\n")
    for i, p in enumerate(report.top_papers, 1):
        authors = ", ".join(p.authors[:3]) + (" et al." if len(p.authors) > 3 else "")
        lines.append(f"{i}. **{p.title}** ({p.year or 'N/A'}) — {authors}")
        lines.append(f"   Score: {p.relevance_score:.3f} | Source: {p.source} | [Link]({p.url})\n")

    # Structured summaries
    lines.append("## Structured Summaries\n")
    for p in report.top_papers:
        ins = p.extracted_insights
        if not ins:
            continue
        lines.append(f"### {p.title}")
        lines.append(f"- **Problem:** {ins.get('problem', 'N/A')}")
        lines.append(f"- **Method:** {ins.get('method', 'N/A')}")
        lines.append(f"- **Dataset:** {ins.get('dataset', 'N/A')}")
        lines.append(f"- **Results:** {ins.get('results', 'N/A')}")
        lines.append(f"- **Limitations:** {ins.get('limitations', 'N/A')}\n")

    # Comparative table
    lines.append("## Comparative Table\n")
    lines.append("| Paper | Method | Dataset | Limitation |")
    lines.append("|-------|--------|---------|------------|")
    for p in report.top_papers:
        ins = p.extracted_insights
        title = p.title[:50] + "..." if len(p.title) > 50 else p.title
        method = ins.get("method", "N/A")[:60] if ins else "N/A"
        dataset = ins.get("dataset", "N/A")[:40] if ins else "N/A"
        limitation = ins.get("limitations", "N/A")[:60] if ins else "N/A"
        lines.append(f"| {title} | {method} | {dataset} | {limitation} |")

    # Trends
    lines.append("\n## Trends\n")
    trends = report.trends
    if trends.get("common_methods"):
        lines.append("**Common Methods:**")
        for m in trends["common_methods"]:
            lines.append(f"- {m}")
    if trends.get("popular_datasets"):
        lines.append("\n**Popular Datasets:**")
        for d in trends["popular_datasets"]:
            lines.append(f"- {d}")
    if trends.get("trending_approaches"):
        lines.append("\n**Trending Approaches:**")
        for t in trends["trending_approaches"]:
            lines.append(f"- {t}")

    # Research gaps
    lines.append("\n## Research Gaps\n")
    for gap in report.gaps:
        lines.append(f"- {gap}")

    return "\n".join(lines)
