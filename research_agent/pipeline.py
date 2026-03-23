"""
Main pipeline orchestrator — runs all stages end to end.
Rate-limit aware: retrieval is throttled, LLM calls are sequential.
"""
import time
import concurrent.futures
from typing import List

from research_agent import config
from research_agent.models import Paper, ResearchReport
from research_agent.adapters import ADAPTER_MAP
from research_agent.modules.query_expander import expand_query
from research_agent.modules.deduplicator import deduplicate
from research_agent.modules.relevance_scorer import score_and_rank
from research_agent.modules.pdf_processor import fetch_and_chunk
from research_agent.modules.llm_extractor import extract_insights
from research_agent.modules.storage import upsert_papers
from research_agent.modules.synthesizer import synthesize
from research_agent.modules.gap_analyzer import analyze_gaps
from research_agent.report.report_generator import generate_report


def run(query: str) -> str:
    print(f"\n{'='*60}")
    print(f"Starting pipeline for query: '{query}'")
    print(f"Model: {config.CEREBRAS_MODEL} | RPM limit: {config.CEREBRAS_RPM}")
    print(f"{'='*60}\n")

    # 1. Query expansion (1 LLM call)
    print("[1/9] Expanding query...")
    queries = expand_query(query)
    print(f"      Variants: {queries}")

    # 2. Multi-source retrieval — throttled parallel fetch
    print("[2/9] Retrieving papers from sources...")
    all_papers = _retrieve_all(queries)
    print(f"      Total retrieved: {len(all_papers)}")

    # 3. Deduplication
    print("[3/9] Deduplicating...")
    unique_papers = deduplicate(all_papers)

    # 4. Relevance scoring (local, no API calls)
    print("[4/9] Scoring relevance...")
    top_papers = score_and_rank(query, unique_papers, top_n=config.TOP_N_PAPERS)

    # 5. PDF processing + LLM extraction — sequential to respect RPM
    print(f"[5/9] Processing {len(top_papers)} papers (sequential LLM calls)...")
    top_papers = _process_and_extract(top_papers)

    # 6. Store to MongoDB
    print("[6/9] Storing to MongoDB...")
    upsert_papers(top_papers)

    # 7. Synthesize (1 LLM call)
    print("[7/9] Synthesizing trends...")
    trends = synthesize(top_papers)

    # 8. Gap analysis (1 LLM call)
    print("[8/9] Analyzing research gaps...")
    gaps = analyze_gaps(top_papers)

    # 9. Generate report
    print("[9/9] Generating report...")
    report = ResearchReport(query=query, top_papers=top_papers, trends=trends, gaps=gaps)
    return generate_report(report)


def run_with_report(query: str, status_callback=None) -> "ResearchReport":
    """
    Same as run() but returns the ResearchReport object directly.
    Accepts an optional status_callback(stage: str, detail: str) for UI progress updates.
    """
    def status(stage, detail=""):
        if status_callback:
            status_callback(stage, detail)
        print(f"[{stage}] {detail}")

    status("Expanding query", "Generating search variants with LLM...")
    queries = expand_query(query)
    status("Expanding query", f"Variants: {queries}")

    status("Retrieving papers", f"Querying {len(config.SOURCES_ENABLED)} sources...")
    all_papers = _retrieve_all(queries)
    status("Retrieving papers", f"Retrieved {len(all_papers)} raw papers")

    status("Deduplicating", "Removing duplicates...")
    unique_papers = deduplicate(all_papers)
    status("Deduplicating", f"{len(unique_papers)} unique papers")

    status("Scoring relevance", "Ranking by semantic similarity...")
    top_papers = score_and_rank(query, unique_papers, top_n=config.TOP_N_PAPERS)
    status("Scoring relevance", f"Top {len(top_papers)} selected")

    status("Extracting insights", f"Processing {len(top_papers)} papers with LLM...")
    top_papers = _process_and_extract(top_papers)

    status("Storing", "Saving to MongoDB...")
    upsert_papers(top_papers)

    status("Synthesizing", "Identifying trends across papers...")
    trends = synthesize(top_papers)

    status("Gap analysis", "Identifying research gaps...")
    gaps = analyze_gaps(top_papers)

    status("Done", "Report ready.")
    return ResearchReport(query=query, top_papers=top_papers, trends=trends, gaps=gaps)


def _retrieve_all(queries: List[str]) -> List[Paper]:
    """
    Fetch papers from all enabled adapters.
    Uses limited parallelism to avoid hammering APIs simultaneously.
    SerpAPI calls are capped via SERPAPI_MAX_PER_RUN.
    """
    all_papers = []
    enabled_sources = [s for s in config.SOURCES_ENABLED if s in ADAPTER_MAP]

    # Cap SerpAPI (Google Scholar) queries to avoid burning monthly quota
    serpapi_calls = 0

    def fetch(source_name, q):
        nonlocal serpapi_calls
        if source_name == "google_scholar":
            if serpapi_calls >= config.SERPAPI_MAX_PER_RUN:
                return []
            serpapi_calls += 1
        # Fresh adapter instance per task — avoids shared state across threads
        adapter = ADAPTER_MAP[source_name]()
        return adapter.search(q, max_results=config.ADAPTER_MAX_RESULTS)

    # Use limited workers — each adapter already has its own request_delay
    with concurrent.futures.ThreadPoolExecutor(max_workers=config.RETRIEVAL_WORKERS) as executor:
        futures = {
            executor.submit(fetch, source, q): (source, q)
            for source in enabled_sources
            for q in queries
        }
        for future in concurrent.futures.as_completed(futures):
            source, q = futures[future]
            try:
                results = future.result()
                if results:
                    print(f"      [{source}] '{q[:45]}' → {len(results)} papers")
                all_papers.extend(results)
            except Exception as e:
                print(f"      [{source}] Error: {e}")

    return all_papers


def _process_and_extract(papers: List[Paper]) -> List[Paper]:
    """
    PDF fetch is parallelised (no API rate limit).
    LLM extraction is sequential to stay within Cerebras RPM.
    """
    # Step 1: fetch + chunk PDFs in parallel (IO-bound, safe to parallelise)
    chunked_map = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=config.EXTRACTION_WORKERS) as executor:
        futures = {executor.submit(fetch_and_chunk, p): p for p in papers}
        for future in concurrent.futures.as_completed(futures):
            paper = futures[future]
            try:
                chunked_map[paper.paper_id] = future.result()
            except Exception as e:
                print(f"      [PDFProcessor] {paper.paper_id}: {e}")
                chunked_map[paper.paper_id] = {"paper_id": paper.paper_id, "chunks": [paper.abstract]}

    # Step 2: LLM extraction — sequential to respect RPM
    for paper in papers:
        chunks = chunked_map.get(paper.paper_id, {}).get("chunks", [paper.abstract])
        print(f"      [LLM] Extracting: {paper.title[:60]}...")
        paper.extracted_insights = extract_insights(paper.paper_id, chunks)
        # llm_client already rate-limits, but add a small buffer
        time.sleep(0.5)

    return papers
